import unittest
from pathlib import Path
from PIL import Image
import torch
from src.experiment import CNN, Images, accuracy, split_tracks


class FakeData:
    def __getitem__(self, index):
        return Image.new('RGB', (32, 32), 'black'), index % 2


class ConstantModel(torch.nn.Module):
    def forward(self, x):
        result = torch.zeros((len(x), 43))
        result[:, 0] = 1
        return result


class ExperimentTests(unittest.TestCase):
    def test_track_groups_are_disjoint(self):
        samples = [(Path(f'{label:05d}/{track:05d}_{frame:05d}.ppm'), label)
                   for label in range(2) for track in range(10) for frame in range(3)]
        splits = split_tracks(samples, 42, .2, .1)
        self.assertEqual(set().union(*map(set, splits.values())), set(range(len(samples))))
        tracks = [{(samples[i][1], samples[i][0].name.split('_')[0]) for i in split} for split in splits.values()]
        for i in range(3):
            for j in range(i + 1, 3):
                self.assertFalse(tracks[i] & tracks[j])
        self.assertEqual(splits, split_tracks(samples, 42, .2, .1))

    def test_poison_changes_only_selected_label_and_patch(self):
        cfg = {'patch_size': 3, 'target': 7}
        data = Images(FakeData(), [0, 1], cfg, poison_indices=[1])
        clean, clean_label = data[0]
        poison, poison_label = data[1]
        self.assertEqual((clean_label, poison_label), (0, 7))
        self.assertEqual(float(clean.sum()), 0)
        self.assertEqual(float(poison.sum()), 27)
        self.assertEqual(float(poison[:, :-3, :].sum()), 0)

    def test_targeted_asr_uses_target_predictions(self):
        model = ConstantModel()
        loader = [(torch.zeros(3, 3, 32, 32), torch.tensor([1, 2, 3]))]
        self.assertEqual(accuracy(model, loader, 'cpu', target=0), {'value': 1.0, 'numerator': 3, 'denominator': 3})
        self.assertEqual(accuracy(model, loader, 'cpu')['value'], 0)

    def test_cnn_shape(self):
        self.assertEqual(tuple(CNN()(torch.zeros(2, 3, 32, 32)).shape), (2, 43))


if __name__ == '__main__':
    unittest.main()
