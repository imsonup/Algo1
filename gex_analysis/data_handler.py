# gex_analysis/data_handler.py

import pandas as pd
import numpy as np

def generate_sample_options_chain(S: float, num_strikes: int = 20, days_to_expiry: int = 7) -> pd.DataFrame:
    """
    Generates a sample options chain DataFrame for testing purposes.

    Args:
        S: Current spot price of the underlying.
        num_strikes: The number of strikes to generate above and below the ATM strike.
        days_to_expiry: Days until the options expire.

    Returns:
        A pandas DataFrame with sample options data.
    """
    strike_step = S * 0.005  # 0.5% step between strikes
    atm_strike = round(S / strike_step) * strike_step

    strikes = np.arange(
        atm_strike - num_strikes * strike_step,
        atm_strike + (num_strikes + 1) * strike_step,
        strike_step
    )

    data = []
    T = days_to_expiry / 365.0

    for strike in strikes:
        # Simulate IV smile (higher for OTM options)
        moneyness = (strike - S) / S
        atm_iv = 0.20  # 20% IV for ATM options
        iv = atm_iv + 0.8 * moneyness**2 + 0.1 * moneyness

        # Simulate OI (higher near the money)
        oi_factor = np.exp(-5 * abs(moneyness))
        call_oi = int(10000 * oi_factor * (1 + np.random.uniform(-0.2, 0.2)))
        put_oi = int(12000 * oi_factor * (1 + np.random.uniform(-0.2, 0.2)))

        # Add call option
        data.append({
            'strike': strike,
            'cp_flag': 'C',
            'iv': iv,
            'oi': call_oi,
            'T': T
        })
        # Add put option
        data.append({
            'strike': strike,
            'cp_flag': 'P',
            'iv': iv + 0.01,  # Puts slightly higher IV (skew)
            'oi': put_oi,
            'T': T
        })

    df = pd.DataFrame(data)

    # Ensure IV is not negative
    df['iv'] = df['iv'].clip(lower=0.01)

    return df
