"""Reject misleading before/after CSVs and preserve checkpoint provenance."""
import csv
import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

from scripts.extract_metrics import extract


class ExtractMetricsTests(unittest.TestCase):
    def make_archive(self, root, name, *, seed=42, change=None, omit=()):
        samples = [{'path': f'test/{i:05d}.ppm', 'label': label} for i, label in enumerate((0, 1, 1, 2))]
        manifest = {'samples': samples, 'sha256': hashlib.sha256(
            json.dumps(samples, sort_keys=True, separators=(',', ':')).encode('utf8')).hexdigest()}
        metadata = {'run_id': name, 'git_commit': 'a' * 40,
                    'config': {'seed': seed, 'target': 0, 'patch_size': 4, 'poison_fraction': .1},
                    'test_count': 4, 'non_target_test_count': 3}
        rows = [{'model': model, 'ca': '.5', 'ca_correct': '2', 'ca_n': '4',
                 'asr': str(2 / 3), 'asr_success': '2', 'asr_n': '3'}
                for model in ('clean', 'attack', 'defense')]
        if change:
            change(metadata, manifest, rows)
        buffer = io.StringIO(newline='')
        writer = csv.DictWriter(buffer, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
        files = {'metadata.json': json.dumps(metadata), 'metrics.csv': buffer.getvalue(),
                 'dataset-manifests.json': json.dumps({'test': manifest})}
        # Only byte identity is checked here; these fixture bytes are not PyTorch models.
        files.update({f'{model}.pt': f'fixture-{model}'.encode('ascii') for model in ('clean', 'attack', 'defense')})
        path = root / f'{name}.zip'
        with ZipFile(path, 'w') as archive:
            for filename, value in files.items():
                if filename not in omit:
                    archive.writestr(f'{name}/{filename}', value)
        return path

    def test_verified_csv_preserves_counts_and_identifies_each_checkpoint(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = [self.make_archive(root, 'run42'), self.make_archive(root, 'run123', seed=123)]
            rows = extract(paths, verify_checkpoints=True)
            self.assertEqual(len(rows), 6)
            for row in rows:
                self.assertEqual((row['ca_n'], row['asr_n']), ('4', '3'))
                self.assertEqual(row['commit'], 'a' * 40)
                self.assertEqual(row['checkpoint'], f"{row['run_id']}/{row['model']}.pt")
                self.assertEqual(row['checkpoint_sha256'], hashlib.sha256(f"fixture-{row['model']}".encode('ascii')).hexdigest())
                self.assertEqual(row['target'], 0)
                self.assertEqual(len(row['test_manifest_sha256']), 64)

    def test_rejects_nonfinite_ca_and_asr(self):
        with tempfile.TemporaryDirectory() as tmp:
            for metric in ('ca', 'asr'):
                for value in ('nan', 'inf', '-inf'):
                    path = self.make_archive(Path(tmp), 'bad', change=lambda m, f, rows: rows[-1].update({metric: value}))
                    for verified in (False, True):
                        with self.subTest(metric=metric, value=value, verified=verified):
                            with self.assertRaisesRegex(ValueError, f'inconsistent {metric}'):
                                extract([path], verify_checkpoints=verified)

    def test_rejects_self_consistent_asr_that_includes_target_images(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.make_archive(Path(tmp), 'bad', change=lambda m, f, rows: rows[-1].update(asr='.5', asr_n='4'))
            for verified in (False, True):
                with self.subTest(verified=verified):
                    with self.assertRaisesRegex(ValueError, 'asr denominator'):
                        extract([path], verify_checkpoints=verified)

    def test_verified_mode_checks_metadata_counts_against_manifest(self):
        def alter_counts(metadata, manifest, rows):
            metadata['non_target_test_count'] = 4
            for row in rows:
                row.update(asr='.5', asr_n='4')
        with tempfile.TemporaryDirectory() as tmp:
            path = self.make_archive(Path(tmp), 'bad', change=alter_counts)
            with self.assertRaisesRegex(ValueError, 'non_target_test_count'):
                extract([path], verify_checkpoints=True)

    def test_verified_mode_requires_checkpoint_and_untampered_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self.make_archive(Path(tmp), 'missing', omit=('defense.pt',))
            with self.assertRaisesRegex(ValueError, 'missing checkpoint defense.pt'):
                extract([path], verify_checkpoints=True)
            path = self.make_archive(Path(tmp), 'tampered', change=lambda m, f, rows: f['samples'][0].update(label=1))
            with self.assertRaisesRegex(ValueError, 'test manifest hash mismatch'):
                extract([path], verify_checkpoints=True)

    def test_refuses_duplicate_runs_and_mixed_configurations(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            original = self.make_archive(root, 'run42')
            changed = self.make_archive(root, 'other', change=lambda m, f, rows: m['config'].update(patch_size=3))
            with self.assertRaisesRegex(ValueError, 'duplicate run ID'):
                extract([original, original], verify_checkpoints=True)
            with self.assertRaisesRegex(ValueError, 'configuration mismatch'):
                extract([original, changed], verify_checkpoints=True)
            def reorder_test(metadata, manifest, rows):
                manifest['samples'].reverse()
                manifest['sha256'] = hashlib.sha256(json.dumps(
                    manifest['samples'], sort_keys=True, separators=(',', ':')).encode('utf8')).hexdigest()
            other_test = self.make_archive(root, 'other-test', seed=123, change=reorder_test)
            with self.assertRaisesRegex(ValueError, 'test dataset manifest mismatch'):
                extract([original, other_test], verify_checkpoints=True)

    def test_legacy_extraction_does_not_require_new_artifact_files(self):
        def legacy_metadata(metadata, manifest, rows):
            del metadata['test_count']
            del metadata['non_target_test_count']
        with tempfile.TemporaryDirectory() as tmp:
            path = self.make_archive(Path(tmp), 'legacy', change=legacy_metadata,
                                     omit=('dataset-manifests.json', 'clean.pt', 'attack.pt', 'defense.pt'))
            rows = extract([path])
            self.assertEqual(len(rows), 3)
            self.assertNotIn('checkpoint_sha256', rows[0])
            with self.assertRaisesRegex(ValueError, 'requires a test dataset manifest'):
                extract([path], verify_checkpoints=True)


if __name__ == '__main__':
    unittest.main()
