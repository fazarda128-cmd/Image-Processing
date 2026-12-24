import unittest
from itertools import combinations

import numpy as np

import noise_study as study


class NoiseTests(unittest.TestCase):
    def test_reference_disks_do_not_overlap(self):
        for a, b in combinations(study.REFERENCE, 2):
            self.assertGreater(np.linalg.norm(np.subtract(a, b)), 2 * study.RADIUS)

    def test_duplicate_boundary_and_outside(self):
        result = study.match([(26, 96), (25, 95), (137, 99), (165, 101)])
        self.assertEqual(result['matched'], [[25, 95], [137, 99]])
        self.assertEqual(result['extra'], [[26, 96], [165, 101]])
        self.assertEqual(len(result['missed']), 6)
        self.assertEqual(len(study.match([])['missed']), 8)

    def test_clean_control(self):
        clean = study.noisy_sample(0)
        np.testing.assert_array_equal(clean, study.contrast())
        for name, _, result in study.evaluate(clean):
            expected = 8 if name in ('Sharpen only', 'Mean then sharpen') else 4
            self.assertEqual(len(result['matched']), expected)
            self.assertEqual(len(result['missed']), 8 - expected)
            self.assertFalse(result['extra'])

    def test_slide_example_and_trial_counts(self):
        rows = list(study.trials(12))
        self.assertEqual(len(rows), 80)
        for _, _, _, matched, extra, missed in rows:
            self.assertEqual(matched + missed, 8)
            self.assertGreaterEqual(extra, 0)
        self.assertEqual(rows[2], (12, 376, 'Sharpen only', 8, 11, 0))
        self.assertEqual(rows[3], (12, 376, 'Mean then sharpen', 8, 0, 0))


if __name__ == '__main__':
    unittest.main()
