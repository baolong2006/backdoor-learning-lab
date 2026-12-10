"""Create a labelled synthetic clean/trigger comparison, without changing GTSRB."""
from pathlib import Path
from PIL import Image, ImageDraw
from torchvision.transforms import functional as TF
from src.experiment import Images


class Synthetic:
    def __getitem__(self, index):
        return Image.new('RGB', (32, 32), (60, 95, 145)), 1


def main():
    base = Synthetic()
    cfg = {'patch_size': 4, 'target': 0}
    clean, clean_label = Images(base, [0], cfg)[0]
    poisoned, poison_label = Images(base, [0], cfg, poison_indices=[0])[0]
    canvas = Image.new('RGB', (340, 210), 'white')
    draw = ImageDraw.Draw(canvas)
    for x, title, tensor in [(10, f'Clean label {clean_label}', clean),
                             (180, f'Poison label {poison_label}', poisoned)]:
        draw.text((x, 8), title, fill='black')
        canvas.paste(TF.to_pil_image(tensor).resize((150, 150), Image.Resampling.NEAREST), (x, 32))
    draw.text((10, 190), 'Synthetic example, not GTSRB', fill='black')
    path = Path('outputs/poison-comparison.png')
    path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(path)
    print(path)


if __name__ == '__main__':
    main()
