"""Aggregate finished runs, preserving individual measurements and run provenance."""
import argparse
import csv
import json
import statistics
from collections import defaultdict
from pathlib import Path


def aggregate(paths):
    grouped = defaultdict(list)
    per_run = []
    seen = set()
    reference = None
    for path in paths:
        metadata = json.loads((path / 'metadata.json').read_text(encoding='utf8'))
        config = {k: v for k, v in metadata['config'].items() if k not in ('seed', 'data_dir', 'download')}
        fingerprint = (metadata['git_commit'], config)
        if reference is None:
            reference = fingerprint
        elif fingerprint != reference:
            raise ValueError(f'incompatible commit or configuration in {path}')
        run_id = metadata['run_id']
        if run_id in seen:
            raise ValueError(f'duplicate run ID: {run_id}')
        seen.add(run_id)
        with (path / 'metrics.csv').open(newline='', encoding='utf8') as f:
            rows = list(csv.DictReader(f))
        if {row['model'] for row in rows} != {'clean', 'attack', 'defense'} or len(rows) != 3:
            raise ValueError(f'incomplete or duplicate model rows in {path}')
        per_run.append((run_id, metadata['config'].get('seed'), rows))
        for row in rows:
            for metric in ('ca', 'asr'):
                value = float(row[metric])
                if not 0 <= value <= 1:
                    raise ValueError(f'invalid {metric} in {path}')
                grouped[(row['model'], metric)].append((run_id, value))
    lines = ['# Tổng hợp kết quả', '', 'Các giá trị dưới đây được tạo từ output; xem metadata từng run để kiểm tra cấu hình và commit.', '', '| Mô hình | Metric | n | Trung bình | Độ lệch chuẩn mẫu | Run IDs |', '| --- | --- | ---: | ---: | ---: | --- |']
    for (model, metric), values in sorted(grouped.items()):
        nums = [v for _, v in values]
        deviation = f'{statistics.stdev(nums):.4f}' if len(nums) > 1 else 'chưa xác định'
        lines.append(f'| {model} | {metric.upper()} | {len(nums)} | {statistics.mean(nums):.4f} | {deviation} | {", ".join(r for r, _ in values)} |')
    lines.extend(['', '## Từng run', '', '| Run ID | Seed | Mô hình | CA | ASR |', '| --- | ---: | --- | ---: | ---: |'])
    for run_id, seed, rows in per_run:
        for row in rows:
            lines.append(f"| {run_id} | {seed} | {row['model']} | {float(row['ca']):.4f} | {float(row['asr']):.4f} |")
    lines.extend(['', 'Các seed ở đây có thể sử dụng tập chia khác nhau; độ lệch chuẩn phản ánh cả thay đổi split và khởi tạo. So sánh có tính mô tả, không bảo đảm khả năng khái quát.', ''])
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('run_dirs', nargs='+', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.write_text(aggregate(args.run_dirs), encoding='utf8')


if __name__ == '__main__':
    main()
