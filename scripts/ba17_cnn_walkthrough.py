"""Trace one synthetic RGB image through the project's untrained CNN."""
import platform

from PIL import Image
import torch
import torchvision
from torchvision.transforms import functional as TF

from src.experiment import CNN


def main():
    torch.manual_seed(42)
    torch.set_num_threads(1)
    model = CNN().cpu().eval()
    image = Image.new('RGB', (48, 24), color=(64, 128, 192))
    tensor = TF.to_tensor(TF.resize(image, [32, 32]))
    batch = tensor.unsqueeze(0)

    print('BA-17: RGB -> CNN -> logits -> softmax -> class index')
    print('Synthetic solid-color image; random weights; no accuracy claim.')
    print(f'Python={platform.python_version()}, torch={torch.__version__}, '
          f'torchvision={torchvision.__version__}, device=cpu, seed=42')
    print(f'PIL image: mode={image.mode}, size(width,height)={image.size}')
    print(f'Image tensor (C,H,W): {tuple(tensor.shape)}, dtype={tensor.dtype}')
    print('First pixel RGB [0,1]: ' + ', '.join(f'{v:.6f}' for v in tensor[:, 0, 0].tolist()))
    print(f'Batch (N,C,H,W): {tuple(batch.shape)}')

    with torch.inference_mode():
        features = batch
        for index, layer in enumerate(model.features):
            features = layer(features)
            print(f'features[{index}] {type(layer).__name__}: {tuple(features.shape)}')
        flattened = features.flatten(1)
        print(f'Flatten: {tuple(flattened.shape)}')
        logits = model.classifier(flattened)
        torch.testing.assert_close(logits, model(batch))
        probabilities = torch.softmax(logits, dim=1)

        if tuple(logits.shape) != (1, 43) or not torch.isfinite(logits).all():
            raise RuntimeError('Expected 43 finite logits for one image')
        torch.testing.assert_close(probabilities.sum(dim=1), torch.ones(1))
        torch.testing.assert_close(logits.argmax(dim=1), probabilities.argmax(dim=1))

        print(f'Logits (N,classes): {tuple(logits.shape)}')
        print(f'Softmax sum per image: {probabilities.sum(dim=1).item():.6f}')
        print(f'Predicted class index (untrained): {logits.argmax(dim=1).item()}')

        example_logits = torch.tensor([[2.0, 1.0, 0.1]])
        example_probabilities = torch.softmax(example_logits, dim=1)
        print('Separate three-class example (not the 43-class CNN):')
        print('  logits: ' + ', '.join(f'{v:.6f}' for v in example_logits[0].tolist()))
        print('  softmax: ' + ', '.join(f'{v:.6f}' for v in example_probabilities[0].tolist()))
        print(f'  predicted index: {example_logits.argmax(dim=1).item()}')

    print('PASS: traced layers match CNN.forward; finite logits; softmax sums to 1; argmax unchanged.')


if __name__ == '__main__':
    main()
