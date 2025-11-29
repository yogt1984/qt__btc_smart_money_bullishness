"""
Feature engineering for smart money bullishness indicator
Extracts 30+ features from Bitfinex shorts and BTC price data
"""
import pandas as pd
import numpy as np
from typing import Dict, List
import logging

logger = logging.getLogger(__name__)


class FeatureEngineer:
    """Engineers features from shorts and price data"""
    
    def __init__(self, config: Dict):
        self.config = config
        
    def create_all_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Create all features from raw data
        Input df should have columns: 'price', 'shorts'
        """
        logger.info("Creating features from raw data...")
        
        result_df = df.copy()
        
        # Ensure we have required columns
        if 'price' not in result_df.columns or 'shorts' not in result_df.columns:
            raise ValueError("DataFrame must have 'price' and 'shorts' columns")
        
        # A. Level & Normalization Features
        result_df = self._add_level_features(result_df)
        
        # B. Flow / Change Features
        result_df = self._add_flow_features(result_df)
        
        # C. Volatility & Stability Features
        result_df = self._add_volatility_features(result_df)
        
        # D. Divergence vs Price Features
        result_df = self._add_divergence_features(result_df)
        
        # E. Extreme / Event Features
        result_df = self._add_extreme_features(result_df)
        
        # F. Temporal Features
        result_df = self._add_temporal_features(result_df)
        
        # Remove rows with NaN (from rolling windows)
        result_df = result_df.dropna()
        
        logger.info(f"Created {len(result_df.columns)} total columns ({len(result_df.columns) - len(df.columns)} new features)")
        
        return result_df
    
    def _add_level_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """A. Level & Normalization Features"""
        shorts = df['shorts']
        
        # Z-scores
        for window in self.config.get('z_score_windows', [14, 60, 180]):
            ma = shorts.rolling(window).mean()
            std = shorts.rolling(window).std()
            df[f'shorts_z_{window}'] = (shorts - ma) / (std + 1e-8)
        
        # Percentile rank
        for window in [60, 180]:
            def calc_percentile(x):
                if len(x) < 2:
                    return np.nan
                return (x.iloc[-1] <= x).sum() / len(x)
            df[f'shorts_pct_{window}'] = shorts.rolling(window).apply(calc_percentile, raw=False)
        
        # Distance to historical extremes
        max_365 = shorts.rolling(365).max()
        min_365 = shorts.rolling(365).min()
        df['dist_to_max_365'] = (shorts - max_365) / (max_365 + 1e-8)
        df['dist_to_min_365'] = (shorts - min_365) / (max_365 + 1e-8)
        
        # Relative to MA
        for window in self.config.get('ma_windows', [14, 30, 60, 180]):
            ma = shorts.rolling(window).mean()
            df[f'shorts_rel_ma_{window}'] = shorts / (ma + 1e-8) - 1
        
        # Log scale
        df['log_shorts'] = np.log(shorts + 1)
        
        return df
    
    def _add_flow_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """B. Flow / Change Features"""
        shorts = df['shorts']
        
        # Day-over-day change
        df['shorts_chg_1'] = shorts.pct_change(1)
        df['shorts_chg_1_abs'] = df['shorts_chg_1'].abs()
        
        # Rate of change over multiple windows
        for window in self.config.get('roc_windows', [1, 3, 7, 14, 30]):
            df[f'shorts_roc_{window}'] = shorts.pct_change(window)
        
        # Acceleration (second derivative)
        df['shorts_acc_1'] = df['shorts_chg_1'].diff(1)
        df['shorts_acc_7'] = df['shorts_roc_7'] - df['shorts_roc_14']
        
        # Cumulative change
        df['shorts_cum_7'] = shorts.pct_change(7)
        df['shorts_cum_30'] = shorts.pct_change(30)
        
        return df
    
    def _add_volatility_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """C. Volatility & Stability Features"""
        shorts = df['shorts']
        shorts_chg = shorts.pct_change(1)
        
        # Volatility of changes
        for window in self.config.get('volatility_windows', [7, 30]):
            df[f'shorts_vol_{window}'] = shorts_chg.rolling(window).std()
            ma = shorts.rolling(window).mean()
            df[f'shorts_vol_rel_{window}'] = df[f'shorts_vol_{window}'] / (ma + 1e-8)
        
        # Direction persistence (streak)
        df['shorts_chg_sign'] = np.sign(shorts_chg)
        
        # Calculate streak
        streak = []
        current_streak = 0
        current_sign = 0
        
        for sign in df['shorts_chg_sign']:
            if np.isnan(sign):
                streak.append(np.nan)
                continue
            
            if sign == 0 or sign != current_sign:
                current_streak = 1 if sign != 0 else 0
                current_sign = sign
            else:
                current_streak += 1 if current_sign > 0 else -1
            
            streak.append(current_streak)
        
        df['shorts_streak_signed'] = streak
        
        return df
    
    def _add_divergence_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """D. Divergence vs Price Features"""
        price = df['price']
        shorts = df['shorts']
        
        # Price changes
        price_chg = price.pct_change(1)
        shorts_chg = shorts.pct_change(1)
        
        # Sign alignment
        df['sign_price_chg'] = np.sign(price_chg)
        df['sign_shorts_chg'] = np.sign(shorts_chg)
        df['div_sign_1'] = df['sign_price_chg'] * df['sign_shorts_chg']
        
        # Correlation between price and shorts changes
        corr_window = self.config.get('correlation_window', 30)
        df[f'corr_price_shorts_{corr_window}'] = price_chg.rolling(corr_window).corr(shorts_chg)
        
        # Fading behavior indicators
        df['fade_up'] = ((price_chg > 0) & (shorts_chg > 0)).astype(int)
        df['fade_down'] = ((price_chg < 0) & (shorts_chg < 0)).astype(int)
        df[f'fade_up_freq_{corr_window}'] = df['fade_up'].rolling(corr_window).mean()
        df[f'fade_down_freq_{corr_window}'] = df['fade_down'].rolling(corr_window).mean()
        
        # Divergence magnitude
        price_cum_7 = price.pct_change(7)
        shorts_cum_7 = shorts.pct_change(7)
        df['div_7'] = price_cum_7 * (-shorts_cum_7)
        
        # Price trend
        fast = self.config.get('price_ema_fast', 10)
        slow = self.config.get('price_ema_slow', 50)
        ema_fast = price.ewm(span=fast, adjust=False).mean()
        ema_slow = price.ewm(span=slow, adjust=False).mean()
        df['price_trend'] = ema_fast - ema_slow
        df['trend_sign'] = np.sign(df['price_trend'])
        
        # Shorts Z-score in trend context
        if 'shorts_z_60' in df.columns:
            df['shorts_z_in_trend'] = df['shorts_z_60'] * df['trend_sign']
        
        return df
    
    def _add_extreme_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """E. Extreme / Event Features"""
        threshold = self.config.get('extreme_z_threshold', 2.0)
        
        if 'shorts_z_180' in df.columns:
            # Extreme flags
            df['is_extreme_hi'] = (df['shorts_z_180'] > threshold).astype(int)
            df['is_extreme_lo'] = (df['shorts_z_180'] < -threshold).astype(int)
            df['is_extreme_any'] = (df['is_extreme_hi'] | df['is_extreme_lo']).astype(int)
        
        # Time since last extreme
        if 'is_extreme_hi' in df.columns:
            df['bars_since_extreme_hi'] = df.groupby(
                (df['is_extreme_hi'] != df['is_extreme_hi'].shift()).cumsum()
            ).cumcount()
            df['bars_since_extreme_lo'] = df.groupby(
                (df['is_extreme_lo'] != df['is_extreme_lo'].shift()).cumsum()
            ).cumcount()
        
        # Local max/min
        window = self.config.get('local_extreme_window', 7)
        shorts = df['shorts']
        rolling_max = shorts.rolling(window, center=True).max()
        rolling_min = shorts.rolling(window, center=True).min()
        df['is_local_max'] = (shorts >= rolling_max).astype(int)
        df['is_local_min'] = (shorts <= rolling_min).astype(int)
        
        # Short-squeeze pressure index
        if all(col in df.columns for col in ['shorts_z_60', 'shorts_roc_7', 'trend_sign']):
            df['squeeze_pressure'] = (
                1.0 * (df['shorts_z_60'] > 2.0) +
                0.5 * (df['shorts_roc_7'] > 0.1) +
                0.5 * (df['trend_sign'] > 0)
            )
        
        return df
    
    def _add_temporal_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """F. Temporal / Calendar Features"""
        if not isinstance(df.index, pd.DatetimeIndex):
            return df
        
        # Hour of day (cyclic)
        hour = df.index.hour
        df['sin_hour'] = np.sin(2 * np.pi * hour / 24)
        df['cos_hour'] = np.cos(2 * np.pi * hour / 24)
        
        # Day of week (cyclic)
        dow = df.index.dayofweek
        df['sin_dow'] = np.sin(2 * np.pi * dow / 7)
        df['cos_dow'] = np.cos(2 * np.pi * dow / 7)
        
        return df
    
    def get_feature_names(self, exclude_base: bool = True) -> List[str]:
        """
        Get list of feature names (excluding base columns if requested)
        """
        base_cols = ['price', 'shorts', 'volume'] if exclude_base else []
        
        # This would ideally be computed from a sample, but for now we return expected names
        feature_names = [
            # Level features
            'shorts_z_14', 'shorts_z_60', 'shorts_z_180',
            'shorts_pct_60', 'shorts_pct_180',
            'dist_to_max_365', 'dist_to_min_365',
            'shorts_rel_ma_14', 'shorts_rel_ma_30', 'shorts_rel_ma_60', 'shorts_rel_ma_180',
            'log_shorts',
            # Flow features
            'shorts_chg_1', 'shorts_chg_1_abs',
            'shorts_roc_1', 'shorts_roc_3', 'shorts_roc_7', 'shorts_roc_14', 'shorts_roc_30',
            'shorts_acc_1', 'shorts_acc_7',
            'shorts_cum_7', 'shorts_cum_30',
            # Volatility features
            'shorts_vol_7', 'shorts_vol_30',
            'shorts_vol_rel_7', 'shorts_vol_rel_30',
            'shorts_streak_signed',
            # Divergence features
            'sign_price_chg', 'sign_shorts_chg', 'div_sign_1',
            'corr_price_shorts_30',
            'fade_up', 'fade_down', 'fade_up_freq_30', 'fade_down_freq_30',
            'div_7',
            'price_trend', 'trend_sign', 'shorts_z_in_trend',
            # Extreme features
            'is_extreme_hi', 'is_extreme_lo', 'is_extreme_any',
            'bars_since_extreme_hi', 'bars_since_extreme_lo',
            'is_local_max', 'is_local_min',
            'squeeze_pressure',
            # Temporal features
            'sin_hour', 'cos_hour', 'sin_dow', 'cos_dow',
        ]
        
        return [f for f in feature_names if f not in base_cols]

