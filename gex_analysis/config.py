# gex_analysis/config.py

# Default parameters and thresholds for the GEX analysis and trading strategies.

# 3.2 Contract scaling
LOT_SIZE = 50  # Default for NIFTY, can be changed. BankNIFTY=15
RISK_FREE_RATE = 0.0  # Assumed to be close to zero for simplicity

# 3.4 GEX-Zero (pin level)
GEX_ZERO_GRID_RANGE_PCT = 2.0  # ±2% around current spot
GEX_ZERO_GRID_STEP_PCT = 0.1   # 0.1% steps

# 4) Regimes & Signals
# Rolling percentiles (60 trading days)
GEX_NORM_P70 = 70
GEX_NORM_P30 = 30
RV15_P50 = 50
RV15_P60 = 60
IV_RANK_40 = 40
IV_RANK_30 = 30
IV_RANK_70 = 70
VOLUME_Z_SCORE_2 = 2.0
VOLUME_Z_SCORE_1_5 = 1.5

# Pin proximity score
PIN_PROXIMITY_THRESHOLD = 0.0030  # 0.30%

# Drift bias (direction filter)
# Coefficients for Vanna and Charm. Not specified, so set to 1.0 as a starting point.
VANNA_DRIFT_ALPHA = 1.0
CHARM_DRIFT_BETA = 1.0

# 5) Trade Templates (precise entries/exits)
# A) Pin Condor
CONDOR_EXPECTED_MOVE_TIMEFRAME_MINS = 90
CONDOR_SHORT_WING_FACTOR = 0.9
CONDOR_LONG_WING_FACTOR = 1.8
CONDOR_TARGET_CREDIT_FACTOR = 0.8
CONDOR_TP_PERCENT = 0.5  # 40-60%, using 50%
CONDOR_SL_BREACH_FACTOR = 0.25

# B) Breakout Straddle/Strangle
BREAKOUT_BAND_ATR_MULTIPLIER = 0.15
BREAKOUT_ATR_PERIOD = 14

# C) Vanna-Charm Drift
V_C_DEBIT_TARGET_FACTOR = 1.25 # 1.0-1.5x, using 1.25x

# 6) Sizing & Risk
PER_TRADE_RISK_PCT = 1.0  # 0.5-1.5%, using 1.0%
DAILY_MAX_LOSS_FACTOR = 2.0
SLIPPAGE_WATCHDOG_FACTOR = 1.5
DATA_STALENESS_THRESHOLD_S = 15

# 9) Default Thresholds from summary
# Time stops
TIME_STOP_MR_MINS = 15
TIME_STOP_BO_MINS = 45 # 30-45m, using 45m
TIME_STOP_DRIFT_MINS = 90 # 60-120m, using 90m

# Flatten time
FLATTEN_TIME_IST = "15:20"
