"""Exercise the real fine-tuning pipeline on a tiny synthetic image dataset."""
import contextlib
import csv
import io
import json
import math
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image
import torch

from src import experiment


class SyntheticGTSRB:
    def __init__(self, root, split, training_active):
        self.split = split
        self.training_active = training_active
        if split == 'train':
            self._samples = [(root / 'train' / f'{label:05d}' / f'{track:05d}_00000.ppm', label)
                             for label in range(2) for track in range(5)]
        else:
            self._samples = [(root / 'test' / f'{index:05d}.ppm', index % 2) for index in range(4)]

    def __len__(self):
        return len(self._samples)

    def __getitem__(self, index):
        if self.split == 'test' and self.training_active():
            raise AssertionError('test image accessed during training or validation')
        label = self._samples[index][1]
        return Image.new('RGB', (32, 32), ('black', 'white')[label]), label


class FineTuningPipelineTests(unittest.TestCase):
    def test_defense_loads_attack_uses_clean_subset_and_roundtrips(self):
        self._check_pipeline()

    def test_configured_patience_only_reaches_defense_and_is_logged(self):
        self._check_pipeline(defense_patience=1)

    def _check_pipeline(self, defense_patience=None):
        real_train, real_load, real_accuracy = experiment.train, torch.load, experiment.accuracy
        previous_threads = torch.get_num_threads()
        torch.set_num_threads(1)
        self.addCleanup(torch.set_num_threads, previous_threads)
        training = False
        calls = []
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            datasets = {name: SyntheticGTSRB(root, name, lambda: training) for name in ('train', 'test')}
            config = {'data_dir': str(root / 'data'), 'seed': 42, 'validation_fraction': .2,
                      'defense_fraction': .2, 'poison_fraction': .5, 'target': 0, 'patch_size': 4,
                      'batch_size': 2, 'epochs': 1, 'lr': .001, 'defense_epochs': 1, 'defense_lr': .0001}
            if defense_patience is not None:
                config['defense_patience'] = defense_patience
            config_path = root / 'config.json'
            config_path.write_text(json.dumps(config), encoding='utf8')
            output = root / 'outputs'
            evaluations, evaluation_loaders = [], {}

            def train_and_check(model, loader, validation, cfg, device, epochs, lr, patience=None):
                nonlocal training
                phase = ('clean', 'attack', 'defense')[len(calls)]
                self.assertIs(loader.dataset.base, datasets['train'])
                self.assertIs(validation.dataset.base, datasets['train'])
                self.assertEqual(patience, config.get('defense_patience') if phase == 'defense' else None)
                initial = {key: value.detach().clone() for key, value in model.state_dict().items()}
                if phase == 'defense':
                    run_dir = next(output.iterdir())
                    saved_attack = real_load(run_dir / 'attack.pt', map_location='cpu', weights_only=True)
                    for key in initial:
                        torch.testing.assert_close(initial[key], saved_attack[key], rtol=0, atol=0)
                    splits = json.loads((run_dir / 'splits.json').read_text(encoding='utf8'))['splits']
                    self.assertEqual(loader.dataset.indices, splits['defense'])
                    self.assertEqual(loader.dataset.mode, 'clean')
                    self.assertFalse(loader.dataset.poison_indices)
                    self.assertFalse(validation.dataset.poison_indices)
                    self.assertEqual(validation.dataset.indices, splits['validation'])
                    self.assertFalse(set(splits['defense']) & set(splits['train']))
                    self.assertFalse(set(splits['defense']) & set(splits['validation']))
                    self.assertEqual((epochs, lr), (config['defense_epochs'], config['defense_lr']))
                training = True
                try:
                    history = real_train(model, loader, validation, cfg, device, epochs, lr, patience=patience)
                finally:
                    training = False
                final = {key: value.detach().clone() for key, value in model.state_dict().items()}
                calls.append({'phase': phase, 'initial': initial, 'final': final})
                return history

            def accuracy_and_check(model, loader, device, target=None):
                if loader.dataset.base is not datasets['test']:
                    self.assertTrue(training)
                    self.assertIs(loader.dataset.base, datasets['train'])
                    self.assertIsNone(target, 'checkpoint selection must use clean validation accuracy')
                    self.assertFalse(loader.dataset.poison_indices)
                    run_dir = next(output.iterdir())
                    splits = json.loads((run_dir / 'splits.json').read_text(encoding='utf8'))['splits']
                    self.assertEqual(loader.dataset.indices, splits['validation'])
                    return real_accuracy(model, loader, device, target)
                self.assertFalse(training, 'final evaluation must follow training and validation')
                mode = loader.dataset.mode
                self.assertIn(mode, ('clean', 'triggered'))
                expected_target = config['target'] if mode == 'triggered' else None
                self.assertEqual(target, expected_target)
                expected_indices = [index for index, (_, label) in enumerate(datasets['test']._samples)
                                    if mode == 'clean' or label != config['target']]
                self.assertEqual(loader.dataset.indices, expected_indices)
                if mode in evaluation_loaders:
                    self.assertIs(loader, evaluation_loaders[mode], 'all models must share each test loader')
                else:
                    evaluation_loaders[mode] = loader
                result = real_accuracy(model, loader, device, target)
                self.assertEqual(result['denominator'], len(expected_indices))
                evaluations.append({'phase': calls[-1]['phase'], 'mode': mode, 'target': target, 'result': result})
                return result

            arguments = ['experiment', '--config', str(config_path), '--output', str(output)]
            with patch('sys.argv', arguments), \
                    patch.object(experiment, 'GTSRB', side_effect=lambda root, split, download: datasets[split]), \
                    patch.object(torch.cuda, 'is_available', return_value=False), \
                    patch.object(torch, 'load', wraps=real_load) as load_checkpoint, \
                    patch.object(experiment, 'train', side_effect=train_and_check), \
                    patch.object(experiment, 'accuracy', side_effect=accuracy_and_check), \
                    contextlib.redirect_stdout(io.StringIO()):
                experiment.main()

            self.assertEqual([call['phase'] for call in calls], ['clean', 'attack', 'defense'])
            self.assertEqual([(row['phase'], row['mode']) for row in evaluations],
                             [(phase, mode) for phase in ('clean', 'attack', 'defense')
                              for mode in ('clean', 'triggered')])
            attack_loads = [call for call in load_checkpoint.call_args_list if Path(call.args[0]).name == 'attack.pt']
            self.assertTrue(attack_loads, 'defense must read its saved parent checkpoint')
            self.assertTrue(all(call.kwargs.get('weights_only') is True for call in attack_loads))
            defense = calls[-1]
            self.assertTrue(any(not torch.equal(defense['initial'][key], defense['final'][key])
                                for key in defense['initial']), 'fine-tuning must update parameters')
            run_dir = next(output.iterdir())
            metadata = json.loads((run_dir / 'metadata.json').read_text(encoding='utf8'))
            self.assertEqual(metadata['run_id'], run_dir.name)
            for key, value in config.items():
                self.assertEqual(metadata['config'][key], value)
            history = json.loads((run_dir / 'defense-history.json').read_text(encoding='utf8'))
            self.assertEqual(len(history), config['defense_epochs'])
            self.assertTrue(all(math.isfinite(row['loss']) and math.isfinite(row['validation_ca']) for row in history))
            restored = experiment.CNN().cpu().eval()
            restored.load_state_dict(real_load(run_dir / 'defense.pt', map_location='cpu', weights_only=True), strict=True)
            for key, value in restored.state_dict().items():
                torch.testing.assert_close(value, defense['final'][key], rtol=0, atol=0)
            with torch.inference_mode():
                logits = restored(torch.zeros(2, 3, 32, 32))
            self.assertEqual(tuple(logits.shape), (2, 43))
            self.assertTrue(torch.isfinite(logits).all())
            self.assertEqual(metadata['config'].get('defense_patience'), defense_patience)
            with (run_dir / 'metrics.csv').open(encoding='utf8', newline='') as handle:
                metrics = list(csv.DictReader(handle))
            self.assertEqual([row['model'] for row in metrics], ['clean', 'attack', 'defense'])
            for row in metrics:
                for metric, mode, numerator, denominator in (
                        ('ca', 'clean', 'ca_correct', 'ca_n'), ('asr', 'triggered', 'asr_success', 'asr_n')):
                    measured = next(item['result'] for item in evaluations
                                    if item['phase'] == row['model'] and item['mode'] == mode)
                    self.assertEqual(int(row[numerator]), measured['numerator'])
                    self.assertEqual(int(row[denominator]), measured['denominator'])
                    self.assertEqual(float(row[metric]), measured['value'])


if __name__ == '__main__':
    unittest.main()

