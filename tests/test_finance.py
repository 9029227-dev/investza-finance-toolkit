import unittest
from investza_finance import cagr, sip_future_value, xirr, xnpv, portfolio_weights, weighted_return

class TestFinance(unittest.TestCase):
    def test_cagr(self):
        self.assertAlmostEqual(cagr(100, 121, 2), .1)
    def test_sip_zero(self):
        self.assertEqual(sip_future_value(1000, 0, 12), 12000)
    def test_sip_timing(self):
        self.assertAlmostEqual(sip_future_value(1000, .12, 1, beginning=True), 1000 * 1.12**(1/12))
    def test_xirr(self):
        flows = [('2025-01-01', -100), ('2026-01-01', 110)]
        self.assertAlmostEqual(xirr(flows), .1)
        self.assertAlmostEqual(xnpv(.1, flows), 0)
    def test_xirr_negative(self):
        self.assertAlmostEqual(xirr([('2025-01-01', -100), ('2026-01-01', 80)]), -.2)
    def test_xirr_reject_multiple_sign_changes(self):
        with self.assertRaises(ValueError):
            xirr([('2024-01-01', -100), ('2025-01-01', 200), ('2026-01-01', -90)])
    def test_weights(self):
        self.assertEqual(portfolio_weights([75, 25]), [.75, .25])
        self.assertAlmostEqual(weighted_return([75, 25], [.1, -.1]), .05)
    def test_invalid(self):
        for fn, args in [(cagr, (0, 100, 1)), (portfolio_weights, ([0,0],)), (sip_future_value, (1,-1,12))]:
            with self.assertRaises(ValueError): fn(*args)
