"""
Delta Shorts Based Bullishness Indicator
Primary predictor: Daily delta shorts (change in shorts)
- Spike in delta shorts (increase) → Negative for bullishness
- Normalized to 0-100 based on recent delta shorts distribution
"""
import pandas as pd
import numpy as np
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class DeltaShortsIndicator:
    """
    Calculates bullishness indicator based primarily on delta shorts
    
    Logic:
    - Delta shorts spike (large increase) → Lower bullishness
    - Delta shorts decrease → Higher bullishness
    - Normalized to 0-100 using rolling window statistics
    """
    
    def __init__(self, lookback_days: int = 60, smoothing_days: int = 3):
        """
        Args:
            lookback_days: Number of days to use for normalization statistics
            smoothing_days: Number of days to smooth delta shorts (default 3)
        """
        self.lookback_days = lookback_days
        self.smoothing_days = smoothing_days
        
    def calculate_delta_shorts(self, shorts: pd.Series) -> pd.Series:
        """
        Calculate daily delta shorts (change in shorts)
        
        Args:
            shorts: Series of shorts values
            
        Returns:
            Delta shorts (daily change, can be positive or negative)
        """
        # Daily change (absolute change, not percentage)
        delta_shorts = shorts.diff(1)
        
        return delta_shorts
    
    def smooth_delta(self, delta_shorts: pd.Series) -> pd.Series:
        """
        Smooth delta shorts over a few days to reduce noise
        
        Args:
            delta_shorts: Raw delta shorts series
            
        Returns:
            Smoothed delta shorts
        """
        if self.smoothing_days > 1:
            # Use rolling mean to smooth
            smoothed = delta_shorts.rolling(window=self.smoothing_days, center=False).mean()
            # Fill initial NaNs with original values
            smoothed = smoothed.fillna(delta_shorts)
            return smoothed
        return delta_shorts
    
    def calculate_indicator(
        self, 
        df: pd.DataFrame, 
        shorts_col: str = 'shorts'
    ) -> pd.Series:
        """
        Calculate bullishness indicator (0-100) based on delta shorts
        
        Primary logic:
        - Delta shorts spike (increase) → Negative for bullishness (lower score)
        - Delta shorts decrease → Positive for bullishness (higher score)
        - Normalized to 0-100 based on recent distribution
        
        Args:
            df: DataFrame with shorts data and timestamp index
            shorts_col: Column name for shorts data
            
        Returns:
            Series with bullishness indicator (0-100)
        """
        if shorts_col not in df.columns:
            raise ValueError(f"Column '{shorts_col}' not found in DataFrame")
        
        shorts = df[shorts_col]
        
        # Calculate delta shorts (daily change - absolute change)
        delta_shorts = self.calculate_delta_shorts(shorts)
        
        # Smooth delta shorts over a couple of days to reduce noise
        smoothed_delta = self.smooth_delta(delta_shorts)
        
        # Calculate bullishness using rolling percentile approach
        # Key: Higher delta (shorts increasing) = Lower bullishness
        #      Lower/negative delta (shorts decreasing) = Higher bullishness
        
        bullishness = pd.Series(index=df.index, dtype=float)
        
        for i in range(len(df)):
            if pd.isna(smoothed_delta.iloc[i]):
                bullishness.iloc[i] = 50.0  # Neutral if no data
                continue
                
            # Get recent window of smoothed deltas for normalization
            window_start = max(0, i - self.lookback_days + 1)
            recent_deltas = smoothed_delta.iloc[window_start:i+1].dropna()
            
            if len(recent_deltas) < 5:  # Need minimum data points
                bullishness.iloc[i] = 50.0  # Neutral
                continue
            
            # Current delta shorts value
            current_delta = smoothed_delta.iloc[i]
            
            # Calculate percentile rank
            # Lower delta values → Higher bullishness
            # Higher delta values → Lower bullishness
            # 
            # Percentile rank: How many values are >= current (higher deltas)
            # This means: higher rank = more extreme positive delta = lower bullishness
            # We invert this so: lower delta = higher bullishness
            
            # Count how many recent deltas are >= current (higher deltas)
            higher_count = (recent_deltas >= current_delta).sum()
            percentile_rank = (higher_count / len(recent_deltas)) * 100
            
            # Invert: Lower percentile rank (lower delta) = Higher bullishness
            # Higher percentile rank (higher delta) = Lower bullishness
            bullishness_score = 100 - percentile_rank
            
            bullishness.iloc[i] = bullishness_score
        
        # Ensure output is strictly between 0 and 100
        bullishness = bullishness.clip(0, 100)
        
        # Fill any remaining NaNs with 50 (neutral)
        bullishness = bullishness.fillna(50.0)
        
        logger.info(f"Delta shorts indicator calculated. Range: [{bullishness.min():.2f}, {bullishness.max():.2f}]")
        logger.info(f"Mean: {bullishness.mean():.2f}, Median: {bullishness.median():.2f}")
        
        return bullishness
    
    def calculate_with_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate indicator and return DataFrame with intermediate features
        
        Args:
            df: DataFrame with shorts data
            
        Returns:
            DataFrame with added columns: delta_shorts, smoothed_delta, bullishness
        """
        result_df = df.copy()
        
        shorts = df['shorts']
        
        # Calculate delta shorts
        result_df['delta_shorts'] = self.calculate_delta_shorts(shorts)
        
        # Smooth delta
        result_df['smoothed_delta'] = self.smooth_delta(result_df['delta_shorts'])
        
        # Calculate indicator
        result_df['bullishness'] = self.calculate_indicator(df)
        
        return result_df

