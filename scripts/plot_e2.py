"""Plot measured E2 run-level CSV; error bars are sample SD across seeds."""
import argparse
import csv
import statistics
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    groups = defaultdict(dict)
    with args.input.open(newline='', encoding='utf8') as handle:
        for row in csv.DictReader(handle):
            ratio, seed, model = float(row['ratio']), int(row['seed']), row['model']
            key = (ratio, model)
            if not 0 <= ratio <= 1 or model not in ('clean', 'attack', 'defense') or seed in groups[key]:
                raise ValueError('unknown model or duplicate ratio/model/seed')
            metrics = [float(row['ca']), float(row['asr'])]
            if any(not 0 <= x <= 1 for x in metrics):
                raise ValueError('invalid CA or ASR')
            groups[key][seed] = metrics
    ratios = sorted({r for r, _ in groups})
    if len(ratios) < 2:
        raise ValueError('need at least two ratios')
    expected = set(next(iter(groups.values())))
    if len(expected) < 2 or any(set(groups[(r, m)]) != expected for r in ratios for m in ('clean', 'attack', 'defense')):
        raise ValueError('need matching seeds for each ratio and model')
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), constrained_layout=True)
    for metric, ax in enumerate(axes):
        bounds = [0.0, 100.0]
        for model, color in [('clean', '#2563eb'), ('attack', '#dc2626'), ('defense', '#15803d')]:
            values = [[100 * v[metric] for v in groups[(r, model)].values()] for r in ratios]
            means = [statistics.mean(v) for v in values]
            sds = [statistics.stdev(v) for v in values]
            bounds.extend(m - sd for m, sd in zip(means, sds))
            bounds.extend(m + sd for m, sd in zip(means, sds))
            ax.errorbar([100 * r for r in ratios], means, yerr=sds, marker='o', capsize=3,
                        label=model.capitalize(), color=color)
        ax.set_xlabel('Tỷ lệ poisoning (% train)')
        ax.set_ylabel(('CA' if metric == 0 else 'ASR') + ' (%)')
        # SD intervals can extend outside the feasible metric range; show them unclipped.
        ax.set_ylim(min(bounds) - 5, max(bounds) + 5)
        ax.set_xticks([100 * r for r in ratios])
        ax.grid(alpha=0.25)
    axes[0].legend(loc='best')
    fig.suptitle(f'GTSRB 4×4: trung bình ± SD mẫu ({len(expected)} seed)')
    fig.savefig(args.output, format='svg')
    plt.close(fig)


if __name__ == '__main__':
    main()
