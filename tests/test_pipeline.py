import unittest
from src.pipeline import load_data, wilson, group_stats
class TestAnalytics(unittest.TestCase):
    def test_input(self):
        df,q=load_data()
        self.assertEqual(q['source_rows'],10000)
        self.assertEqual(q['valid_rows'],10000)
        self.assertTrue((df.distance_mi>0).all())
        self.assertTrue(df.flight_id.is_unique)
    def test_kpi(self):
        df,_=load_data()
        self.assertEqual(int(df.delayed.sum()),int((df.delay_min>=15).sum()))
        self.assertEqual(int(df.positive_min.sum()),int(df.delay_min.clip(lower=0).sum()))
        g=group_stats(df,['month'])
        self.assertEqual(int(g.flights.sum()),len(df))
        self.assertEqual(int(g.delayed.sum()),int(df.delayed.sum()))
    def test_wilson(self):
        lo,hi=wilson(50,100)
        self.assertAlmostEqual(lo,40.38,places=1)
        self.assertAlmostEqual(hi,59.62,places=1)
        self.assertEqual(wilson(0,0),(None,None))
if __name__=='__main__':unittest.main()
