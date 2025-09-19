# gex_analysis/regime.py

from . import config

def detect_regime(gex_norm_percentile: float,
                  iv_rank: float,
                  rv15_percentile: float,
                  vol_z: float,
                  is_event_near: bool = False) -> str:
    """
    Detects the market regime based on GEX, IV, RV, and volume.

    Args:
        gex_norm_percentile: The percentile of the normalized GEX.
        iv_rank: The current IV rank.
        rv15_percentile: The percentile of the 15-min realized volatility.
        vol_z: The current volume z-score.
        is_event_near: Flag for upcoming major events.

    Returns:
        A string representing the current market regime: "MR", "BO", or "NX".
    """
    if is_event_near:
        return "NX"

    # Pinned / Mean-Reversion (MR)
    is_mr = (gex_norm_percentile > config.GEX_NORM_P70 and
             iv_rank < config.IV_RANK_40 and
             rv15_percentile < config.RV15_P50)
    if is_mr:
        return "MR"

    # Volatile / Breakout (BO)
    is_bo = (gex_norm_percentile < config.GEX_NORM_P30 or
             (vol_z > config.VOLUME_Z_SCORE_2 and rv15_percentile > config.RV15_P60))
    if is_bo:
        return "BO"

    # Neutral (NX)
    return "NX"
