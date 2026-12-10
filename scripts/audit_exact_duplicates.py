"""Audit exact decoded RGB duplicates between recorded GTSRB splits."""
import hashlib
import json
from collections import defaultdict
from pathlib import Path
from PIL import Image
from torchvision.datasets import GTSRB
from src.experiment import dataset_manifest

train = GTSRB('data', split='train', download=True)
test = GTSRB('data', split='test', download=True)
# Include dimensions; only exact decoded RGB matches, no claim on near duplicates.
def digest(path):
    with Image.open(path) as img:
        img = img.convert('RGB')
        return hashlib.sha256(str(img.size).encode() + b':' + img.tobytes()).hexdigest()
train_hash = [digest(p) for p, _ in train._samples]
test_hash = [digest(p) for p, _ in test._samples]
for seed in (42, 123, 2026):
    root = next((Path('input') / str(seed)).glob('*/metadata.json')).parent
    manifest = json.loads((root / 'dataset-manifests.json').read_text())
    splits = json.loads((root / 'splits.json').read_text())['splits']
    for name, base in [('train', train), ('test', test)]:
        current = dataset_manifest(base)
        if current['sha256'] != manifest[name]['sha256']:
            raise RuntimeError(f'{seed}: {name} manifest order or labels differ')
    sets = {name: {train_hash[i] for i in idx} for name, idx in splits.items()}
    sets['test'] = set(test_hash)
    print(f'SEED {seed}', flush=True)
    names = ['train', 'validation', 'defense', 'test']
    for i, a in enumerate(names):
        for b in names[i+1:]:
            overlap = sets[a] & sets[b]
            print(f'{a}/{b}: {len(overlap)} distinct exact RGB image hashes', flush=True)
print('Exact decoded RGB equality only; near-duplicates and same real-world sign not detected.', flush=True)
