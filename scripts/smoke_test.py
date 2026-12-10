"""Run a single synthetic CPU training batch without GTSRB downloads."""
import torch
from src.experiment import CNN


def main():
    torch.manual_seed(42)
    model = CNN().cpu()
    inputs = torch.rand(4, 3, 32, 32)
    labels = torch.tensor([0, 1, 2, 42])
    optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)
    optimizer.zero_grad()
    logits = model(inputs)
    assert logits.shape == (4, 43)
    loss = torch.nn.functional.cross_entropy(logits, labels)
    if not torch.isfinite(loss):
        raise RuntimeError('non-finite loss')
    loss.backward()
    optimizer.step()
    print(f'CPU smoke: input={tuple(inputs.shape)}, logits={tuple(logits.shape)}, loss={loss.item():.6f}')


if __name__ == '__main__':
    main()
