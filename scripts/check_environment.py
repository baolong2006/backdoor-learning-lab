"""Check BA-24 imports, research utilities, and the available PyTorch device."""
import io
import json
import platform
import sys

import matplotlib
import numpy as np
import pandas as pd
import PIL
from PIL import Image
import pytest
import torch
import torchvision
from torchvision.transforms import functional as TF
import yaml


def main():
    if sys.version_info[:2] != (3, 11):
        raise RuntimeError('Use the project Python 3.11 virtual environment')
    if sys.prefix == sys.base_prefix:
        raise RuntimeError('Run this check inside the project virtual environment')

    frame = pd.DataFrame({'count': np.array([1, 2], dtype=np.int64)})
    dataframe_sum = int(frame['count'].sum())
    if dataframe_sum != 3:
        raise RuntimeError('NumPy/pandas calculation failed')

    config = yaml.safe_load('device: cpu\nclasses: 43\n')
    if config != {'device': 'cpu', 'classes': 43}:
        raise RuntimeError('PyYAML safe_load failed')

    matplotlib.use('Agg')
    from matplotlib import pyplot as plt

    with io.BytesIO() as buffer:
        figure, axes = plt.subplots()
        try:
            axes.plot([0, 1], [0, 1])
            figure.savefig(buffer, format='png')
        finally:
            plt.close(figure)
        if not buffer.getvalue().startswith(b'\x89PNG\r\n\x1a\n'):
            raise RuntimeError('Matplotlib PNG rendering failed')

    image_tensor = TF.to_tensor(Image.new('RGB', (8, 8), color=(64, 128, 192)))
    if tuple(image_tensor.shape) != (3, 8, 8) or not torch.isfinite(image_tensor).all():
        raise RuntimeError('Pillow/torchvision tensor conversion failed')

    cuda_available = torch.cuda.is_available()
    device = torch.device('cuda' if cuda_available else 'cpu')
    tensor_sum = torch.tensor([1.0, 2.0], device=device).sum().item()
    if tensor_sum != 3.0:
        raise RuntimeError('PyTorch tensor calculation failed')

    result = {
        'status': 'PASS',
        'python': platform.python_version(),
        'platform': platform.system(),
        'virtual_environment': sys.prefix != sys.base_prefix,
        'packages': {
            'torch': torch.__version__, 'torchvision': torchvision.__version__,
            'numpy': np.__version__, 'pandas': pd.__version__,
            'matplotlib': matplotlib.__version__, 'PyYAML': yaml.__version__,
            'pytest': pytest.__version__, 'Pillow': PIL.__version__,
        },
        'device': {
            'selected': str(device), 'cuda_available': cuda_available,
            'torch_cuda_build': torch.version.cuda,
        },
        'checks': {
            'numpy_pandas_sum': dataframe_sum, 'yaml_classes': config['classes'],
            'matplotlib_backend': matplotlib.get_backend(), 'png_render': True,
            'image_tensor_shape': list(image_tensor.shape), 'torch_tensor_sum': tensor_sum,
        },
    }
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
