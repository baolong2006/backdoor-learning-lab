"""Validate E2 artifacts and reload each checkpoint; does not rerun GTSRB."""
import argparse
import hashlib
import json
from pathlib import Path

import torch

from scripts.e2_aggregate import summarize
from src.experiment import CNN


def validate(root, expected_commit):
    paths = sorted(p.parent for p in root.rglob('metadata.json'))
    if len(paths) != 9:
        raise ValueError(f'expected 9 runs, found {len(paths)}')
    # Also checks matching ratios/seeds, splits, recorded hashes, poisoning and metrics.
    summary = summarize(paths)
    combinations = set()
    for path in paths:
        metadata = json.loads((path / 'metadata.json').read_text(encoding='utf8'))
        cfg = metadata['config']
        key = (float(cfg['poison_fraction']), int(cfg['seed']))
        combinations.add(key)
        if metadata['git_commit'] != expected_commit:
            raise ValueError(f'unexpected commit in {path}')
        manifests = json.loads((path / 'dataset-manifests.json').read_text(encoding='utf8'))
        for name in ('train', 'test'):
            raw = json.dumps(manifests[name]['samples'], sort_keys=True, separators=(',', ':')).encode('utf8')
            if hashlib.sha256(raw).hexdigest() != manifests[name]['sha256']:
                raise ValueError(f'{name} manifest hash mismatch in {path}')
        for model in ('clean', 'attack', 'defense'):
            net = CNN().cpu().eval()
            state = torch.load(path / f'{model}.pt', map_location='cpu', weights_only=True)
            net.load_state_dict(state, strict=True)
            if any(not torch.isfinite(t).all() for t in state.values()):
                raise ValueError(f'non-finite checkpoint in {path}: {model}')
            with torch.inference_mode():
                output = net(torch.zeros(1, 3, 32, 32))
            if tuple(output.shape) != (1, 43) or not torch.isfinite(output).all():
                raise ValueError(f'invalid checkpoint inference in {path}: {model}')
            history = json.loads((path / f'{model}-history.json').read_text(encoding='utf8'))
            expected_epochs = cfg['defense_epochs'] if model == 'defense' else cfg['epochs']
            if len(history) != expected_epochs:
                raise ValueError(f'unexpected epoch count in {path}: {model}')
    expected = {(r, s) for r in (0.01, 0.05, 0.10) for s in (42, 123, 2026)}
    if combinations != expected:
        raise ValueError('unexpected ratio/seed combinations')
    return paths, summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--expected-commit', required=True)
    args = parser.parse_args()
    paths, _ = validate(args.root, args.expected_commit)
    print(f'PASS: {len(paths)} runs; 27 checkpoint reloads, hashes, counts and paired splits')
    print('Checkpoint smoke inference used synthetic zeros; no dataset was re-evaluated.')


if __name__ == '__main__':
    main()
