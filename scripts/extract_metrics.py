"""Extract and validate metrics from GitHub Actions artifact ZIPs."""
import argparse
import csv
import hashlib
import io
import json
import math
from pathlib import Path
from zipfile import ZipFile


def verified_test_protocol(archive, directory, metadata):
    """Check the recorded test list and derive the CA/non-target ASR counts."""
    if not metadata['git_commit']:
        raise ValueError('checkpoint verification requires a recorded commit')
    try:
        manifest = json.loads(archive.read(directory + '/dataset-manifests.json'))['test']
    except KeyError as error:
        raise ValueError('checkpoint verification requires a test dataset manifest') from error
    raw = json.dumps(manifest['samples'], sort_keys=True, separators=(',', ':')).encode('utf8')
    if hashlib.sha256(raw).hexdigest() != manifest['sha256']:
        raise ValueError('test manifest hash mismatch')
    target = metadata['config']['target']
    labels = [sample['label'] for sample in manifest['samples']]
    if type(target) is not int or not 0 <= target < 43:
        raise ValueError('invalid target label')
    if any(type(label) is not int or not 0 <= label < 43 for label in labels):
        raise ValueError('invalid test manifest label')
    counts = {'ca': len(labels), 'asr': sum(label != target for label in labels)}
    for metric, field in [('ca', 'test_count'), ('asr', 'non_target_test_count')]:
        if counts[metric] <= 0 or metadata.get(field) != counts[metric]:
            raise ValueError(f'{field} does not match the test manifest')
    return counts, manifest['sha256']


def extract(paths, *, verify_checkpoints=False):
    rows = []
    seen = set()
    reference = None
    test_reference = None
    for path in paths:
        with ZipFile(path) as z:
            metadata_files = [n for n in z.namelist() if n.endswith('/metadata.json')]
            if len(metadata_files) != 1:
                raise ValueError(f'{path}: expected one metadata file')
            directory = metadata_files[0].rsplit('/', 1)[0]
            meta = json.loads(z.read(metadata_files[0]))
            config = {k: v for k, v in meta['config'].items() if k not in ('seed', 'data_dir', 'download')}
            fingerprint = (meta['git_commit'], config)
            if reference is None:
                reference = fingerprint
            elif fingerprint != reference:
                raise ValueError(f'{path}: commit or configuration mismatch')
            if meta['run_id'] in seen:
                raise ValueError(f'{path}: duplicate run ID')
            seen.add(meta['run_id'])
            expected_counts = {'ca': meta.get('test_count'), 'asr': meta.get('non_target_test_count')}
            test_hash = None
            if verify_checkpoints:
                expected_counts, test_hash = verified_test_protocol(z, directory, meta)
                if test_reference is not None and test_reference != test_hash:
                    raise ValueError(f'{path}: test dataset manifest mismatch between runs')
                test_reference = test_hash
            metrics = list(csv.DictReader(io.StringIO(z.read(directory + '/metrics.csv').decode('utf-8'))))
            if len(metrics) != 3 or {r['model'] for r in metrics} != {'clean', 'attack', 'defense'}:
                raise ValueError(f'{path}: incomplete models')
            for row in metrics:
                for metric, numerator, denominator in [('ca', 'ca_correct', 'ca_n'), ('asr', 'asr_success', 'asr_n')]:
                    n, d = int(row[numerator]), int(row[denominator])
                    value = float(row[metric])
                    if d <= 0 or n < 0 or n > d or not math.isfinite(value) or not 0 <= value <= 1 or abs(value - n / d) > 1e-12:
                        raise ValueError(f'{path}: inconsistent {metric}')
                    if expected_counts[metric] is not None and d != expected_counts[metric]:
                        raise ValueError(f'{path}: {metric} denominator does not match the test protocol')
                record = {'seed': meta['config']['seed'], 'run_id': meta['run_id']}
                if verify_checkpoints:
                    record['commit'] = meta['git_commit']
                fields = ('model', 'ca', 'ca_correct', 'ca_n', 'asr', 'asr_success', 'asr_n')
                record.update({key: row[key] for key in fields})
                if verify_checkpoints:
                    checkpoint = f"{row['model']}.pt"
                    try:
                        checkpoint_bytes = z.read(directory + '/' + checkpoint)
                    except KeyError as error:
                        raise ValueError(f'{path}: missing checkpoint {checkpoint}') from error
                    if not checkpoint_bytes:
                        raise ValueError(f'{path}: empty checkpoint {checkpoint}')
                    record.update({'checkpoint': f"{meta['run_id']}/{checkpoint}",
                                   'checkpoint_sha256': hashlib.sha256(checkpoint_bytes).hexdigest(),
                                   'test_manifest_sha256': test_hash,
                                   'target': meta['config']['target'],
                                   'patch_size': meta['config']['patch_size'],
                                   'poison_fraction': meta['config']['poison_fraction']})
                rows.append(record)
    return rows


def main():
    p = argparse.ArgumentParser()
    p.add_argument('artifacts', nargs='+', type=Path)
    p.add_argument('--output', required=True, type=Path)
    p.add_argument('--verify-checkpoints', action='store_true',
                   help='Verify test manifest/counts and include checkpoint hashes; requires modern run artifacts')
    args = p.parse_args()
    rows = extract(args.artifacts, verify_checkpoints=args.verify_checkpoints)
    with args.output.open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


if __name__ == '__main__':
    main()
