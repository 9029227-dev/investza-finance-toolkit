import unittest
from io import StringIO
from investza_finance.planning import swp, stp, retirement_corpus
from investza_finance.performance import read_levels, historical_stats, benchmark_compare, portfolio_snapshot
from investza_finance.tax_math import progressive_tax, flat_gain_tax

class TestPlanning(unittest.TestCase):
    def test_swp_depletion(self):
        rows = swp(250, 100, 0, 4)
        self.assertEqual([r['paid'] for r in rows], [100,100,50,0])
        self.assertEqual(rows[-1]['shortfall'], 100)
    def test_swp_growth(self):
        self.assertAlmostEqual(swp(1000, 10, 1.01**12-1, 1)[0]['closing'], 1000)
    def test_stp_conservation(self):
        rows = stp(250, 100, 0, 0, 4)
        self.assertEqual([r['transferred'] for r in rows], [100,100,50,0])
        self.assertTrue(all(r['total']==250 for r in rows))
    def test_stp_timing(self):
        self.assertAlmostEqual(stp(100,50,0,1.01**12-1,1)[0]['target'],50)
    def test_corpus(self):
        self.assertEqual(retirement_corpus(100, 120, 24, 0, 0), 2400)
        self.assertAlmostEqual(retirement_corpus(100, 12, 1, .10, 0), 110)
    def test_invalid(self):
        with self.assertRaises(ValueError): swp(-1,10,0,2)
        with self.assertRaises(ValueError): stp(10,1,0,-1,2)

class TestPerformance(unittest.TestCase):
    def test_csv_stats(self):
        levels = read_levels(StringIO('date,level\n2025-01-01,100\n2025-06-01,80\n2026-01-01,120\n'))
        r = historical_stats(levels.items())
        self.assertAlmostEqual(r['total_return'],.2)
        self.assertAlmostEqual(r['annualized_return'],.2)
        self.assertAlmostEqual(r['max_drawdown'],-.2)
    def test_benchmark(self):
        fund = [('2025-01-01',100),('2025-06-01',110),('2026-01-01',120)]
        index = [('2025-01-01',100),('2026-01-01',110)]
        r = benchmark_compare(fund,index)
        self.assertEqual(r['common_observations'],2)
        self.assertAlmostEqual(r['excess_total_return'],.1)
    def test_duplicate(self):
        with self.assertRaises(ValueError): historical_stats([('2025-01-01',100),('2025-01-01',110)])
    def test_snapshot(self):
        r=portfolio_snapshot([('A',100,120),('B',100,80)])
        self.assertEqual(r['gain'],0)
        self.assertAlmostEqual(r['holdings'][0]['weight'],.6)

class TestTaxMath(unittest.TestCase):
    def test_brackets(self):
        self.assertAlmostEqual(progressive_tax(350,[(100,0),(200,.1),(None,.2)]),40)
    def test_flat(self):
        self.assertEqual(flat_gain_tax(200,.1,unused_exemption=100),10)
        self.assertEqual(flat_gain_tax(-100,.1),0)
    def test_invalid(self):
        with self.assertRaises(ValueError): progressive_tax(100,[(100,.1)])
        with self.assertRaises(ValueError): progressive_tax(100,[(100,.1),(50,.2),(None,.3)])
