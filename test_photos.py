"""Approximate visual references, used only in tests. Coordinates are in source pixels."""
import unittest
import numpy as np
from photo_lab import analyze, peaks, isolate, read_photo

# Manual box corners for 8 panes and 18 keys. Rounded keys have no single exact vertex.
WINDOWS = [(105,280,230,411),(308,281,433,410),(512,280,638,411),(718,280,842,410),
           (106,424,230,568),(309,421,433,561),(512,424,638,567),(717,424,842,568)]
KEYS = [(x,y,x+105,y+105) for y in [162,285,407] for x in [13,136,259,382]]
KEYS += [(x,529,x+105,634) for x in (13,136,259)]
KEYS += [(381,529,486,755),(13,652,240,756),(259,652,363,756)]


def vertices(boxes):
    return [(x,y) for l,t,r,b in boxes for x in (l,r) for y in (t,b)]


class TestPhotographs(unittest.TestCase):
    def test_locations_at_20_percent(self):
        refs = {'windows': vertices(WINDOWS), 'keypad': vertices(KEYS),
                'blackboard': [(80,87),(857,86),(852,410),(90,414)]}
        for name, reference in refs.items():
            with self.subTest(photo=name):
                info, _, _ = analyze(name, 20)
                self.assertEqual(info['regions']*4, len(reference))
                points = np.array(info['focused'])
                self.assertEqual(len(points), len(reference))
                distances = np.linalg.norm(points[:, None, :] - np.array(reference), axis=2)
                self.assertLessEqual(distances.min(axis=1).max(), 12)
                self.assertEqual(len(set(distances.argmin(axis=1))), len(reference))

    def test_blank_and_shifted_scene(self):
        for name in ('windows', 'blackboard', 'keypad'):
            _, count = isolate(np.zeros((500, 500, 3), dtype=np.uint8), name)
            self.assertEqual(count, 0)
        self.assertEqual(len(peaks(np.zeros((50,50), dtype=np.uint8), 20)), 0)
        rgb = read_photo('blackboard')
        altered = np.roll(rgb, 10, axis=1)
        a = peaks(isolate(rgb, 'blackboard')[0],20)
        b = peaks(isolate(altered, 'blackboard')[0],20)
        np.testing.assert_allclose(b, a + [10, 0], atol=1)

    def test_threshold_and_unknown_scene(self):
        for name in ('windows','blackboard','keypad'):
            self.assertEqual(analyze(name,100)[0]['focused'], [])
        with self.assertRaises(KeyError):
            read_photo('../other')
        with self.assertRaises(ValueError):
            peaks(np.zeros((50,50)), 0)
