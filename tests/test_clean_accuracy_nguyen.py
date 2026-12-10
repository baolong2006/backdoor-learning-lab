import unittest
import torch
from src.experiment import accuracy


class LogitModel(torch.nn.Module):
    def forward(self, x):
        return x


class CleanAccuracyTest(unittest.TestCase):
    def test_known_logits_across_batches(self):
        model = LogitModel()
        model.train()
        batches = [(torch.tensor([[1., 3.], [2., 0.]]), torch.tensor([1, 1])),
                   (torch.tensor([[0., 4.]]), torch.tensor([1]))]
        result = accuracy(model, batches, 'cpu')
        self.assertEqual(result, {'value': 2 / 3, 'numerator': 2, 'denominator': 3})
        self.assertFalse(model.training)

    def test_empty_loader_rejected(self):
        with self.assertRaisesRegex(ValueError, 'empty evaluation set'):
            accuracy(LogitModel(), [], 'cpu')


if __name__ == '__main__':
    unittest.main()
