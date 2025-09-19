# gex_analysis/trading_strategies.py

import numpy as np
from . import config

def pin_condor_strategy(regime: str, S: float, pin_price: float, iv_rank: float, iv_atm: float, is_event_near: bool) -> dict | None:
    """
    Generates a pin condor trade idea if market conditions are met.

    Args:
        regime: Current market regime ("MR", "BO", "NX").
        S: Current spot price.
        pin_price: The calculated GEX-Zero pin price.
        iv_rank: Current IV rank.
        iv_atm: ATM implied volatility.
        is_event_near: Flag for upcoming events.

    Returns:
        A dictionary with the trade details or None.
    """
    pin_prox = abs(S - pin_price) / S

    # Pre-checks
    if not (regime == "MR" and
            pin_prox < config.PIN_PROXIMITY_THRESHOLD and
            iv_rank < config.IV_RANK_40 and not
            is_event_near):
        return None

    # Calculate 90-min expected move
    em_90 = S * iv_atm * np.sqrt(config.CONDOR_EXPECTED_MOVE_TIMEFRAME_MINS / (365 * 24 * 60))

    center_strike = round(S / 50) * 50  # Snap to nearest 50 point strike

    # Short wings
    short_put_strike = center_strike - config.CONDOR_SHORT_WING_FACTOR * em_90
    short_call_strike = center_strike + config.CONDOR_SHORT_WING_FACTOR * em_90

    # Long wings (hedge)
    long_put_strike = center_strike - config.CONDOR_LONG_WING_FACTOR * em_90
    long_call_strike = center_strike + config.CONDOR_LONG_WING_FACTOR * em_90

    return {
        "strategy": "Iron Condor",
        "short_put": round(short_put_strike / 50) * 50,
        "long_put": round(long_put_strike / 50) * 50,
        "short_call": round(short_call_strike / 50) * 50,
        "long_call": round(long_call_strike / 50) * 50,
        "reason": f"MR regime, PinProx: {pin_prox:.2%}, IV Rank: {iv_rank}"
    }

def breakout_straddle_strategy(regime: str, S: float, gex_norm_percentile: float, iv_rank: float,
                               prior_30m_high: float, prior_30m_low: float, atr14: float, vol_z: float) -> dict | None:
    """
    Generates a breakout straddle/strangle trade idea.

    Args:
        regime: Current market regime.
        S: Current spot price.
        gex_norm_percentile: Percentile of normalized GEX.
        iv_rank: Current IV rank.
        prior_30m_high: High of the previous 30 minutes.
        prior_30m_low: Low of the previous 30 minutes.
        atr14: 1-minute ATR(14).
        vol_z: Volume z-score.

    Returns:
        A dictionary with the trade details or None.
    """
    # Pre-checks
    if not ((regime == "BO" or gex_norm_percentile < config.GEX_NORM_P30) and
            config.IV_RANK_30 <= iv_rank <= config.IV_RANK_70):
        return None

    # Trigger bands
    upper_band = prior_30m_high + config.BREAKOUT_BAND_ATR_MULTIPLIER * atr14
    lower_band = prior_30m_low - config.BREAKOUT_BAND_ATR_MULTIPLIER * atr14

    trade = None
    if S > upper_band and vol_z > config.VOLUME_Z_SCORE_1_5:
        trade = {"direction": "Bullish Breakout"}
    elif S < lower_band and vol_z > config.VOLUME_Z_SCORE_1_5:
        trade = {"direction": "Bearish Breakout"}
    else:
        return None

    atm_strike = round(S / 50) * 50

    if iv_rank > 60:
        # OTM Strangle
        trade["strategy"] = "Long Strangle"
        trade["buy_call_strike"] = atm_strike + 50
        trade["buy_put_strike"] = atm_strike - 50
    else:
        # ATM Straddle
        trade["strategy"] = "Long Straddle"
        trade["buy_call_strike"] = atm_strike
        trade["buy_put_strike"] = atm_strike

    trade["reason"] = f"BO regime, Price broke {upper_band if S > upper_band else lower_band:.2f} with Vol Z-score {vol_z:.2f}"
    return trade

def vanna_charm_drift_strategy(days_to_expiry: int, vanna_exposure: float, charm_exposure: float,
                               delta_iv_15m: float, trend_5m_ema: str) -> dict | None:
    """
    Generates a directional debit spread based on Vanna/Charm drift.

    Args:
        days_to_expiry: Days to option expiry.
        vanna_exposure: Total Vanna exposure.
        charm_exposure: Total Charm exposure.
        delta_iv_15m: Change in IV over the last 15 mins.
        trend_5m_ema: 5-min EMA trend ("bullish", "bearish", "neutral").

    Returns:
        A dictionary with the trade details or None.
    """
    if days_to_expiry > 2:
        return None

    drift_bias = (config.VANNA_DRIFT_ALPHA * vanna_exposure * delta_iv_15m) + (config.CHARM_DRIFT_BETA * charm_exposure)

    # Define a "strong" bias threshold (heuristic, needs tuning)
    strong_bias_threshold = 1e6 # This is a placeholder

    trade = None
    if drift_bias > strong_bias_threshold and trend_5m_ema == "bullish":
        trade = {
            "strategy": "Call Debit Spread",
            "reason": f"Strong bullish Vanna/Charm drift ({drift_bias:.2e}) with EMA confirmation."
        }
    elif drift_bias < -strong_bias_threshold and trend_5m_ema == "bearish":
        trade = {
            "strategy": "Put Debit Spread",
            "reason": f"Strong bearish Vanna/Charm drift ({drift_bias:.2e}) with EMA confirmation."
        }

    return trade
