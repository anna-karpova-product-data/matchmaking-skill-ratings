import unittest
from ratings import Elo,GaussianSkill
from experiment import run
class TestRatings(unittest.TestCase):
    def test_elo_winner_and_conservation(self):
        x=Elo();x.update(1,2,1);self.assertGreater(x.get(1),1500);self.assertAlmostEqual(x.get(1)+x.get(2),3000)
    def test_gaussian_symmetry_and_uncertainty(self):
        x=GaussianSkill();x.update(1,2,1);self.assertGreater(x.get(1).mu,0);self.assertAlmostEqual(x.get(1).mu,-x.get(2).mu);self.assertLess(x.get(1).sigma,1.01)
    def test_prior(self): self.assertAlmostEqual(GaussianSkill().probability(1,2),.5)
    def test_reproducibility(self): self.assertEqual(run(players=10,rounds=3),run(players=10,rounds=3))
    def test_telemetry(self):
        a=GaussianSkill();b=GaussianSkill(feature_sd=1.5);self.assertEqual(a.probability(1,2),b.probability(1,2));a.update(1,2,1,(2.,0.));b.update(1,2,1,(2.,0.));self.assertNotEqual(a.get(1).mu,b.get(1).mu)
    def test_draw_rejected(self):
        with self.assertRaises(ValueError): GaussianSkill().update(1,2,.5)
if __name__=='__main__': unittest.main()
