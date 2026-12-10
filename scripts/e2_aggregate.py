"""Validate and summarize real poisoning-ratio runs; never generate metrics."""
import argparse
import csv
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path


def summarize(paths):
    grouped = defaultdict(dict)
    reference = None
    seen_ids = set()
    split_by_seed = {}
    manifest_reference = None
    for path in paths:
        metadata = json.loads((path / 'metadata.json').read_text(encoding='utf8'))
        config = metadata['config']
        ratio, seed = float(config['poison_fraction']), int(config['seed'])
        if not math.isfinite(ratio) or not 0 <= ratio <= 1:
            raise ValueError(f'invalid poison_fraction in {path}')
        common = {k: v for k, v in config.items() if k not in ('seed', 'poison_fraction', 'data_dir', 'download')}
        fingerprint = (metadata['git_commit'], common)
        if not metadata['git_commit']:
            raise ValueError(f'missing commit in {path}')
        if reference is None:
            reference = fingerprint
        elif fingerprint != reference:
            raise ValueError(f'incompatible commit or configuration in {path}')
        manifests = json.loads((path / 'dataset-manifests.json').read_text(encoding='utf8'))
        manifest_hashes = tuple(manifests[name]['sha256'] for name in ('train', 'test'))
        if manifest_reference is None:
            manifest_reference = manifest_hashes
        elif manifest_reference != manifest_hashes:
            raise ValueError(f'incompatible dataset manifest in {path}')
        split_data = json.loads((path / 'splits.json').read_text(encoding='utf8'))
        splits, poison = split_data['splits'], split_data['poison_indices']
        if seed in split_by_seed and split_by_seed[seed] != splits:
            raise ValueError(f'incompatible split for seed {seed} in {path}')
        split_by_seed[seed] = splits
        if len(poison) != len(set(poison)) or not set(poison).issubset(splits['train']):
            raise ValueError(f'invalid poison indices in {path}')
        if any(manifests['train']['samples'][i]['label'] == config['target'] for i in poison):
            raise ValueError(f'target-class poison sample in {path}')
        if len(poison) != min(sum(manifests['train']['samples'][i]['label'] != config['target'] for i in splits['train']), round(ratio * len(splits['train']))):
            raise ValueError(f'poison count mismatch in {path}')
        run_id = metadata['run_id']
        if run_id in seen_ids or seed in grouped[ratio]:
            raise ValueError(f'duplicate run or ratio/seed in {path}')
        seen_ids.add(run_id)
        with (path / 'metrics.csv').open(newline='', encoding='utf8') as handle:
            rows = list(csv.DictReader(handle))
        if len(rows) != 3 or {r['model'] for r in rows} != {'clean', 'attack', 'defense'}:
            raise ValueError(f'incomplete or duplicate model rows in {path}')
        for row in rows:
            for metric, num, den in [('ca', 'ca_correct', 'ca_n'), ('asr', 'asr_success', 'asr_n')]:
                n, d, value = int(row[num]), int(row[den]), float(row[metric])
                if d <= 0 or not 0 <= n <= d or not math.isfinite(value) or abs(value - n / d) > 1e-12:
                    raise ValueError(f'inconsistent {metric} in {path}')
        grouped[ratio][seed] = (run_id, {r['model']: r for r in rows})
    if len(grouped) < 2:
        raise ValueError('at least two distinct ratios are required')
    seed_sets = [set(v) for v in grouped.values()]
    if any(x != seed_sets[0] for x in seed_sets[1:]):
        raise ValueError('each ratio must have the same seeds for paired comparison')
    result = []
    for ratio, runs in sorted(grouped.items()):
        for model in ('clean', 'attack', 'defense'):
            vals = {metric: [float(rows[model][metric]) for _, rows in runs.values()] for metric in ('ca', 'asr')}
            result.append({'poison_fraction': ratio, 'model': model, 'n': len(runs),
                           'seeds': ','.join(map(str, sorted(runs))),
                           'run_ids': ','.join(runs[k][0] for k in sorted(runs)),
                           'ca_mean': statistics.mean(vals['ca']),
                           'ca_sd': statistics.stdev(vals['ca']) if len(runs) > 1 else '',
                           'asr_mean': statistics.mean(vals['asr']),
                           'asr_sd': statistics.stdev(vals['asr']) if len(runs) > 1 else ''})
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run_dirs', nargs='+', type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    rows = summarize(args.run_dirs)
    with args.output.open('w', newline='', encoding='utf8') as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


if __name__ == '__main__':
    main()
