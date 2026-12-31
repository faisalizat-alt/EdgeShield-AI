import unittest
from build import build, sample
import numpy as np

class TestModel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = build()['rows']

    def test_reference(self):
        for seed, count in [(11,192),(22,96)]:
            x,y = sample(seed,count)
            self.assertFalse(y.any())
            self.assertTrue(np.isfinite(x).all())

    def test_windows(self):
        self.assertEqual(len({(r['id'],r['t']) for r in self.rows}),1440)
        self.assertTrue(all(0 <= r['rank'] <= 100 for r in self.rows))
        self.assertEqual(sum(1 <= r['y'] <= 3 for r in self.rows),110)

    def test_rules(self):
        for r in self.rows:
            self.assertEqual(r['rule'],any(x>=t for x,t in zip(r['x'],[90,150,8,3])))

    def test_overlap(self):
        model = {i for i,r in enumerate(self.rows) if r['rank']>=98}
        rules = {i for i,r in enumerate(self.rows) if r['rule']}
        self.assertEqual((len(model),len(rules),len(model & rules)),(104,56,32))
