"""
Configuration file for BTC Smart Money Bullishness Indicator
"""
import os
from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).parent
DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
MODELS_DIR = PROJECT_ROOT / "models"
RESULTS_DIR = PROJECT_ROOT / "results"

# Create directories if they don't exist
for dir_path in [DATA_DIR, RAW_DATA_DIR, PROCESSED_DATA_DIR, MODELS_DIR, RESULTS_DIR]:
    dir_path.mkdir(parents=True, exist_ok=True)

# Data fetching config
BITFINEX_SHORTS_SYMBOL = "BTCUSD:SHORTS"
BTC_PRICE_SYMBOL = "BTC/USDT"
TIMEFRAME = "1d"  # 1h, 4h, 1d
DATA_LOOKBACK_DAYS = 730  # 2 years of historical data

# Feature engineering config
FEATURE_CONFIG = {
    "z_score_windows": [14, 60, 180],
    "roc_windows": [1, 3, 7, 14, 30],
    "ma_windows": [14, 30, 60, 180],
    "price_ema_fast": 10,
    "price_ema_slow": 50,
    "volatility_windows": [7, 30],
    "correlation_window": 30,
    "extreme_z_threshold": 2.0,
    "local_extreme_window": 7,
}

# Model config
MODEL_CONFIG = {
    "type": "SVR",
    "kernel": "rbf",
    "C": 1.0,
    "epsilon": 0.1,
    "gamma": "scale",
}

# Training config
TRAINING_CONFIG = {
    "future_return_horizon": 3,  # days ahead to predict
    "train_split_ratio": 0.7,
    "min_train_samples": 180,  # minimum days required
    "scale_features": True,
    "target_clip_percentiles": (5, 95),  # clip target to reduce outliers
    # Delta shorts specific config
    "use_delta_shorts_primary": True,  # Use delta shorts as primary predictor
    "delta_lookback_days": 60,  # Days for delta shorts normalization
    "delta_smoothing_days": 3,  # Days to smooth delta shorts
}

# Walk-forward backtest config
BACKTEST_CONFIG = {
    "train_window_days": 365,  # 1 year training window
    "test_window_days": 30,    # 1 month test window
    "step_days": 7,            # roll forward weekly
    "min_train_samples": 180,
}

# Continuous loop config
CONTINUOUS_CONFIG = {
    "update_frequency_hours": 24,  # update once per day
    "retrain_frequency_days": 7,   # retrain weekly
    "save_checkpoints": True,
    "checkpoint_frequency_days": 7,
}

# Trading strategy config (for backtesting)
STRATEGY_CONFIG = {
    "long_threshold": 60,   # opinion > 60 → go long
    "flat_threshold": 40,   # opinion < 40 → go flat
    "position_size": 1.0,   # 100% of capital
    "transaction_cost": 0.001,  # 0.1% per trade
}

