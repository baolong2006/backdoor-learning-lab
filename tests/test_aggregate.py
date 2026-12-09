import json
import tempfile
import unittest
from pathlib import Path
from scripts.aggregate import aggregate


class AggregateTests(unittest.TestCase):
    def test_aggregates_and_refuses_duplicate_ids(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            dirs = []
            for i in range(2):
                path = root / str(i)
                path.mkdir()
                (path / 'metadata.json').write_text(json.dumps({'run_id': f'run{i}', 'git_commit': 'abc', 'config': {'seed': i, 'epochs': 20}}))
                (path / 'metrics.csv').write_text('model,ca,asr\nclean,0.9,0.1\nattack,0.8,0.9\ndefense,0.7,0.2\n')
                dirs.append(path)
            report = aggregate(dirs)
            self.assertIn('| attack | ASR | 2 | 0.9000 | 0.0000 |', report)
            with self.assertRaises(ValueError):
                aggregate([dirs[0], dirs[0]])


if __name__ == '__main__':
    unittest.main()
