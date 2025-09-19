# gex_analysis/calculations.py

import numpy as np
import pandas as pd
from scipy.stats import norm

from . import config

def calculate_greeks(df: pd.DataFrame, S: float, r: float = config.RISK_FREE_RATE) -> pd.DataFrame:
    """
    Calculates Delta and Gamma for each option in the DataFrame.

    Args:
        df: DataFrame with columns ['strike', 'cp_flag', 'iv', 'T']
            cp_flag: 'C' for call, 'P' for put
            iv: Implied Volatility
            T: Time to expiry in years
        S: Current spot price of the underlying.
        r: Risk-free interest rate.

    Returns:
        DataFrame with added 'delta' and 'gamma' columns.
    """
    df = df.copy()
    K = df['strike']
    T = df['T']
    sigma = df['iv']

    # Ensure T is not zero to avoid division by zero errors
    T = np.maximum(T, 1e-9)

    d1 = (np.log(S / K) + (r + 0.5 * sigma**2) * T) / (sigma * np.sqrt(T))
    d2 = d1 - sigma * np.sqrt(T)

    phi_d1 = norm.pdf(d1)

    df['gamma'] = phi_d1 / (S * sigma * np.sqrt(T))

    # Calculate delta based on option type
    call_delta = norm.cdf(d1)
    put_delta = norm.cdf(d1) - 1

    df['delta'] = np.where(df['cp_flag'] == 'C', call_delta, put_delta)

    return df

def gex_total(df_with_greeks: pd.DataFrame, S: float, L: int = config.LOT_SIZE) -> float:
    """
    Calculates the total Gamma Exposure (GEX).

    Args:
        df_with_greeks: DataFrame with greeks calculated, must include 'gamma' and 'oi'.
        S: Current spot price.
        L: Lot size.

    Returns:
        Total GEX value.
    """
    # GEX_i = -Gamma_i * OI_i * L * S^2
    gex = -df_with_greeks['gamma'] * df_with_greeks['oi'] * L * S**2
    return float(gex.sum())

def gex_zero(df: pd.DataFrame, S: float, L: int = config.LOT_SIZE) -> float:
    """
    Finds the spot price where GEX is zero (the "pin").

    Args:
        df: Options chain DataFrame.
        S: Current spot price.
        L: Lot size.

    Returns:
        The spot price at which GEX is minimal.
    """
    grid_range = config.GEX_ZERO_GRID_RANGE_PCT / 100
    grid_step = config.GEX_ZERO_GRID_STEP_PCT / 100

    spot_grid = np.arange(S * (1 - grid_range), S * (1 + grid_range), S * grid_step)

    gex_values = []
    for spot_candidate in spot_grid:
        df_with_greeks = calculate_greeks(df, spot_candidate)
        total_gex = gex_total(df_with_greeks, spot_candidate, L)
        gex_values.append(abs(total_gex))

    min_gex_index = np.argmin(gex_values)
    return spot_grid[min_gex_index]

def calculate_vanna_charm(df: pd.DataFrame, S: float, T_delta_days: int = 1) -> tuple[float, float]:
    """
    Calculates total Vanna and Charm exposure.

    Args:
        df: Options chain DataFrame.
        S: Current spot price.
        T_delta_days: Time decay for Charm calculation in days.

    Returns:
        A tuple containing (total_vanna_exposure, total_charm_exposure).
    """
    # Vanna: dDelta/dSigma
    epsilon = 0.01  # 1% IV shock

    df_iv_up = df.copy()
    df_iv_up['iv'] += epsilon
    df_greeks_up = calculate_greeks(df_iv_up, S)

    df_iv_down = df.copy()
    df_iv_down['iv'] -= epsilon
    df_greeks_down = calculate_greeks(df_iv_down, S)

    vanna = (df_greeks_up['delta'] - df_greeks_down['delta']) / (2 * epsilon)
    vanna_exposure = (vanna * df['oi'] * config.LOT_SIZE).sum()

    # Charm: dDelta/dT
    T_delta = T_delta_days / 365.0

    df_t_decayed = df.copy()
    df_t_decayed['T'] -= T_delta
    df_greeks_now = calculate_greeks(df, S)
    df_greeks_decayed = calculate_greeks(df_t_decayed, S)

    # Charm formula is -(dDelta/dT), so (delta_now - delta_later) / T_delta
    charm = (df_greeks_now['delta'] - df_greeks_decayed['delta']) / T_delta
    charm_exposure = (charm * df['oi'] * config.LOT_SIZE).sum()

    return float(vanna_exposure), float(charm_exposure)
