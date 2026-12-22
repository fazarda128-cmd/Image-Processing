import unittest
import numpy as np
from lab import sample, filters, corners, decode


class LabTests(unittest.TestCase):
    def test_grid_positions(self):
        expected = {(x, y) for x in range(50, 300, 50) for y in range(50, 300, 50)}
        _, points = corners(sample('Grid'))
        self.assertEqual(len(points), 25)
        self.assertEqual(set(map(tuple, points)), expected)

    def test_constant(self):
        flat = np.full((32, 32, 3), 120, np.uint8)
        self.assertEqual(len(corners(flat)[1]), 0)
        for out in filters(flat):
            np.testing.assert_array_equal(out, flat)

    def test_threshold(self):
        img = sample('Contrast')
        self.assertEqual([len(corners(img, p)[1]) for p in (1, 10)], [8, 4])
        self.assertTrue((corners(img, 10)[1][:, 0] < 150).all())
        self.assertEqual(len(corners(filters(img)[1], 10)[1]), 8)

    def test_step(self):
        img = sample('Contrast')
        mean, sharp = filters(img)
        self.assertEqual([int(im[150, 165, 0]) for im in (img, mean, sharp)], [130, 97, 230])

    def test_presentation_measurements(self):
        from build_demo import noisy_sample, relative_peak
        original = sample('Contrast')
        values = [round(relative_peak(im), 2) for im in (original, *filters(original))]
        self.assertEqual(values, [6.25, 6.41, 36.02])
        self.assertGreater(len(corners(filters(noisy_sample())[1], 10)[1]), 8)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            filters(sample('Letters'), 4)
        with self.assertRaises(OSError):
            decode(b'bad file')


if __name__ == '__main__':
    unittest.main()
