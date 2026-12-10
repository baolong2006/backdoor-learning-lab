"""Record predictions from saved 4×4 checkpoints on five test images."""
import json
from pathlib import Path
import torch
from torchvision.datasets import GTSRB
from src.experiment import CNN, Images, dataset_manifest

run = next(Path("input").glob("*/metadata.json")).parent
metadata = json.loads((run / "metadata.json").read_text(encoding="utf8"))
manifest = json.loads((run / "dataset-manifests.json").read_text(encoding="utf8"))
cfg = metadata["config"]
expected_run = "20261210T065349.442604Z-seed42"
expected_commit = "07e22b2015b84e7c1f17ca7aebe4e9eb6e0bdce0"
if metadata["run_id"] != expected_run or metadata["git_commit"] != expected_commit:
    raise ValueError("Unexpected checkpoint provenance")
if cfg["patch_size"] != 4 or cfg["target"] != 0:
    raise ValueError("Unexpected trigger configuration")
data = GTSRB("data", split="test", download=True)
if dataset_manifest(data)["sha256"] != manifest["test"]["sha256"]:
    raise ValueError("Test dataset path/label order differs from recorded manifest")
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
