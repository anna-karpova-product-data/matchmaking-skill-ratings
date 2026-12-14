import unittest
from queue_simulation import Player,Policy,simulate,arrivals,compare
class Tests(unittest.TestCase):
    def test_region_and_pairing(self):
        ps=[Player(1,0,0,0,0),Player(2,0,1,0,0),Player(3,1,0,.1,.1)]
        rows=simulate(ps,Policy(.2,2));d={r['id']:r for r in rows}
        self.assertEqual(d[1]['opponent'],3);self.assertTrue(d[2]['bot']);self.assertEqual(len(rows),3)
    def test_gap_and_bot_wait(self):
        ps=[Player(1,0,0,0,0),Player(2,0,0,2,2)];rows=simulate(ps,Policy(.2,2))
        self.assertTrue(all(r['bot'] and r['wait']==2 for r in rows))
    def test_reproducible(self):self.assertEqual(arrivals(4),arrivals(4))
    def test_invalid(self):
        with self.assertRaises(ValueError):Policy(-1,2)
        with self.assertRaises(ValueError):compare(1)
if __name__=='__main__':unittest.main()
