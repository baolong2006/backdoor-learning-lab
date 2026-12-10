import csv
import json
import tempfile
import unittest
from pathlib import Path

from scripts.e2_aggregate import summarize


class E2AggregateTests(unittest.TestCase):
    def make_run(self, root, name, ratio, seed, *, commit='abc', swap=False):
        path = root / name
        path.mkdir()
        meta = {'run_id': name, 'git_commit': commit, 'config': {'seed': seed, 'poison_fraction': ratio, 'target': 0, 'patch_size': 4}}
        (path / 'metadata.json').write_text(json.dumps(meta))
        samples = [{'label': 1}, {'label': 1}, {'label': 0}, {'label': 1}]
        manifests = {'train': {'sha256': 'train', 'samples': samples}, 'test': {'sha256': 'test'}}
        (path / 'dataset-manifests.json').write_text(json.dumps(manifests))
        splits = {'train': [0, 1], 'validation': [2], 'defense': [3]}
        if swap:
            splits = {'train': [0, 3], 'validation': [2], 'defense': [1]}
        poison = splits['train'][:round(2 * ratio)]
        (path / 'splits.json').write_text(json.dumps({'splits': splits, 'poison_indices': poison}))
        with (path / 'metrics.csv').open('w', newline='') as handle:
            writer = csv.DictWriter(handle, fieldnames=['model', 'ca', 'ca_correct', 'ca_n', 'asr', 'asr_success', 'asr_n'])
            writer.writeheader()
            for model in ('clean', 'attack', 'defense'):
                writer.writerow({'model': model, 'ca': .5, 'ca_correct': 1, 'ca_n': 2, 'asr': .25, 'asr_success': 1, 'asr_n': 4})
        return path

    def test_paired_and_incompatible_runs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            a = self.make_run(root, 'a', 0, 42)
            b = self.make_run(root, 'b', .5, 42)
            self.assertEqual(len(summarize([a, b])), 6)
            with self.assertRaisesRegex(ValueError, 'at least two'):
                summarize([a])
            wrong_seed = self.make_run(root, 'c', .5, 123)
            with self.assertRaisesRegex(ValueError, 'same seeds'):
                summarize([a, wrong_seed])
            wrong_commit = self.make_run(root, 'd', .5, 42, commit='other')
            with self.assertRaisesRegex(ValueError, 'incompatible commit'):
                summarize([a, wrong_commit])
            wrong_split = self.make_run(root, 'e', .5, 42, swap=True)
            with self.assertRaisesRegex(ValueError, 'incompatible split'):
                summarize([a, wrong_split])


if __name__ == '__main__':
    unittest.main()
