import unittest
from pathlib import Path
from seam_review import compare, load


class SeamTest(unittest.TestCase):
    def setUp(self):
        self.d = load(Path(__file__).resolve().parents[1]/'samples/seam.json')

    def test_seam_only(self):
        result = compare(self.d)
        self.assertEqual((result['checked'], result['flagged']), (2,1))
        self.assertEqual(result['rows'][0]['delta']['hips'], 0.25)

    def test_boundary(self):
        self.d['max_delta'] = 0.25
        self.assertEqual(compare(self.d)['flagged'], 0)

    def test_missing_bone(self):
        self.d['upper'][0]['weights'] = {'hips':1}
        self.assertEqual(compare(self.d)['rows'][0]['delta']['spine'], 0.25)

    def test_bad_pairs(self):
        for pairs in ([], [[7,999]], [[7,32],[7,32]], [[True,32]]):
            self.d['pairs'] = pairs
            with self.assertRaises(ValueError):
                compare(self.d)

    def test_invalid_sum(self):
        self.d['upper'][0]['weights'] = {'hips':0.2}
        with self.assertRaises(ValueError):
            compare(self.d)
