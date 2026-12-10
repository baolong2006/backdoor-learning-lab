"""Record predictions from saved 4×4 checkpoints on five test images."""
import csv
from pathlib import Path
import torch
from torchvision.datasets import GTSRB
from src.experiment import CNN, Images

run = next(Path("input").glob("*/metadata.json")).parent
cfg = {"patch_size": 4, "target": 0}
data = GTSRB("data", split="test", download=True)
indices = [i for i, (_, y) in enumerate(data._samples) if int(y) != cfg["target"]][:5]
models = {}
for name in ("clean", "attack"):
    model = CNN()
    model.load_state_dict(torch.load(run / f"{name}.pt", map_location="cpu", weights_only=True))
    model.eval()
    models[name] = model
print("run_id,index,original_label,clean_model_clean,clean_model_triggered,attack_model_clean,attack_model_triggered")
with torch.no_grad():
    clean = Images(data, indices, cfg)
    triggered = Images(data, indices, cfg, mode="triggered")
    for pos, index in enumerate(indices):
        x, label = clean[pos]
        tx, original = triggered[pos]
        assert original == label and label != cfg["target"]
        pred = [int(models[name](v.unsqueeze(0)).argmax(1)) for name in ("clean", "attack") for v in (x, tx)]
        print(",".join(map(str, [run.name, index, label] + pred)))
