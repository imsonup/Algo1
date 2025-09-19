# tests/test_calculations.py

import unittest
import pandas as pd
import numpy as np

# It's better to add the project root to the python path than to use relative imports in tests.
# However, for this environment, I'll use a workaround.
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from gex_analysis import calculations, data_handler

class TestCalculations(unittest.TestCase):

    def setUp(self):
        """Set up test data"""
        self.S = 22500.0
        self.options_df = data_handler.generate_sample_options_chain(self.S, days_to_expiry=7)
        self.df_with_greeks = calculations.calculate_greeks(self.options_df, self.S)

    def test_calculate_greeks(self):
        """Test the Black-Scholes greeks calculation."""
        self.assertIn('delta', self.df_with_greeks.columns)
        self.assertIn('gamma', self.df_with_greeks.columns)

        # Call deltas should be between 0 and 1
        self.assertTrue(self.df_with_greeks[self.df_with_greeks['cp_flag'] == 'C']['delta'].between(0, 1).all())

        # Put deltas should be between -1 and 0
        self.assertTrue(self.df_with_greeks[self.df_with_greeks['cp_flag'] == 'P']['delta'].between(-1, 0).all())

        # Gamma should always be positive
        self.assertTrue((self.df_with_greeks['gamma'] >= 0).all())

        # Test a deep ITM call option - delta should be close to 1
        deep_itm_call = pd.DataFrame([{
            'strike': self.S - 2000, 'cp_flag': 'C', 'iv': 0.20, 'T': 7/365.0
        }])
        greeks = calculations.calculate_greeks(deep_itm_call, self.S)
        self.assertAlmostEqual(greeks['delta'].iloc[0], 1.0, places=1)

    def test_gex_total(self):
        """Test the total GEX calculation."""
        total_gex = calculations.gex_total(self.df_with_greeks, self.S)
        self.assertIsInstance(total_gex, float)
        # Given the dealer hedging assumption, GEX should be negative
        self.assertLess(total_gex, 0)

    def test_gex_zero(self):
        """Test the GEX-Zero pin calculation."""
        pin_price = calculations.gex_zero(self.options_df, self.S)
        self.assertIsInstance(pin_price, float)
        # The pin should be reasonably close to the current spot price
        self.assertAlmostEqual(pin_price, self.S, delta=self.S * 0.05) # Within 5% of S

    def test_calculate_vanna_charm(self):
        """Test the Vanna and Charm calculation."""
        vanna, charm = calculations.calculate_vanna_charm(self.options_df, self.S)
        self.assertIsInstance(vanna, float)
        self.assertIsInstance(charm, float)

if __name__ == '__main__':
    unittest.main()
