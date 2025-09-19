# gex_analysis/main.py

from . import data_handler, calculations, regime, trading_strategies, config

def run_analysis():
    """
    Runs the full GEX analysis pipeline and prints the results.
    """
    # 1. Market State Simulation
    # In a real application, this data would come from a live feed.
    market_state = {
        "S": 22530.0,
        "days_to_expiry": 7,
        "gex_norm_percentile": 85,  # High positive GEX -> MR
        "iv_rank": 35,
        "rv15_percentile": 40,
        "vol_z": 0.5,
        "is_event_near": False,
        "iv_atm": 0.20,
        "prior_30m_high": 22550.0,
        "prior_30m_low": 22510.0,
        "atr14": 15.0,
        "delta_iv_15m": -0.001, # IV falling
        "trend_5m_ema": "neutral"
    }

    print("--- Market State ---")
    print(f"Spot Price (S): {market_state['S']:.2f}")
    print(f"GEX Norm Percentile: {market_state['gex_norm_percentile']}")
    print(f"IV Rank: {market_state['iv_rank']}")
    print("-" * 20, "\n")

    # 2. Get Options Data
    options_df = data_handler.generate_sample_options_chain(
        S=market_state["S"],
        days_to_expiry=market_state["days_to_expiry"]
    )

    # 3. Perform Calculations
    df_with_greeks = calculations.calculate_greeks(options_df, market_state["S"])
    total_gex = calculations.gex_total(df_with_greeks, market_state["S"])
    gex_pin = calculations.gex_zero(options_df, market_state["S"])
    vanna_exp, charm_exp = calculations.calculate_vanna_charm(options_df, market_state["S"])

    print("--- Core Calculations ---")
    print(f"Total GEX: {total_gex:,.0f}")
    print(f"GEX-Zero Pin: {gex_pin:.2f}")
    print(f"Vanna Exposure: {vanna_exp:,.0f}")
    print(f"Charm Exposure: {charm_exp:,.0f}")
    print("-" * 20, "\n")

    # 4. Detect Regime
    current_regime = regime.detect_regime(
        gex_norm_percentile=market_state["gex_norm_percentile"],
        iv_rank=market_state["iv_rank"],
        rv15_percentile=market_state["rv15_percentile"],
        vol_z=market_state["vol_z"],
        is_event_near=market_state["is_event_near"]
    )
    print("--- Regime Detection ---")
    print(f"Detected Regime: {current_regime}")
    print("-" * 20, "\n")

    # 5. Check for Trade Signals
    print("--- Trade Signals ---")
    trade_idea_condor = trading_strategies.pin_condor_strategy(
        regime=current_regime,
        S=market_state["S"],
        pin_price=gex_pin,
        iv_rank=market_state["iv_rank"],
        iv_atm=market_state["iv_atm"],
        is_event_near=market_state["is_event_near"]
    )

    trade_idea_breakout = trading_strategies.breakout_straddle_strategy(
        regime=current_regime,
        S=market_state["S"],
        gex_norm_percentile=market_state["gex_norm_percentile"],
        iv_rank=market_state["iv_rank"],
        prior_30m_high=market_state["prior_30m_high"],
        prior_30m_low=market_state["prior_30m_low"],
        atr14=market_state["atr14"],
        vol_z=market_state["vol_z"]
    )

    trade_idea_drift = trading_strategies.vanna_charm_drift_strategy(
        days_to_expiry=market_state["days_to_expiry"],
        vanna_exposure=vanna_exp,
        charm_exposure=charm_exp,
        delta_iv_15m=market_state["delta_iv_15m"],
        trend_5m_ema=market_state["trend_5m_ema"]
    )

    if trade_idea_condor:
        print("Pin Condor Idea:", trade_idea_condor)
    if trade_idea_breakout:
        print("Breakout Idea:", trade_idea_breakout)
    if trade_idea_drift:
        print("Drift Idea:", trade_idea_drift)

    if not any([trade_idea_condor, trade_idea_breakout, trade_idea_drift]):
        print("No high-probability trade signals detected at this time.")
    print("-" * 20, "\n")


if __name__ == "__main__":
    run_analysis()
