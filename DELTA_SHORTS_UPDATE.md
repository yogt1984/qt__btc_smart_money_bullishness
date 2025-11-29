# Delta Shorts Primary Indicator Update

## Overview

The algorithm has been updated to **primarily use delta shorts (daily change in shorts) as the main predictor** for bullishness, instead of future price returns.

## Key Changes

### 1. Primary Predictor: Delta Shorts

- **Delta Shorts** = Daily change in Bitfinex shorts (absolute change, not percentage)
- **Spike in delta shorts** (large increase) → **Negative for bullishness** (lower score)
- **Decrease in delta shorts** → **Positive for bullishness** (higher score)
- **Normalized to 0-100** based on recent distribution (rolling window)

### 2. Indicator Calculation

The new `DeltaShortsIndicator` class:

1. **Calculates daily delta shorts**: `delta = shorts[t] - shorts[t-1]`
2. **Smooths over a couple of days** (default: 3 days) to reduce noise
3. **Normalizes using rolling percentile** (default: 60 days lookback)
4. **Inverts the mapping**: Lower delta → Higher bullishness, Higher delta → Lower bullishness

### 3. Normalization Logic

- Uses rolling window (60 days default) to calculate percentile rank
- Current delta shorts is compared to recent distribution
- **Lower delta values** → Higher percentile rank when inverted → **Higher bullishness**
- **Higher delta values** → Lower percentile rank when inverted → **Lower bullishness**
- Result is always **0-100** (clipped and filled)

### 4. Model Training Updates

- Model trainer now uses **delta shorts indicator as primary target**
- Delta shorts related features are **prioritized** in feature selection
- Features containing 'delta', 'chg', 'roc', 'change', 'short' are given priority
- Falls back to future return approach if delta shorts is disabled

## Configuration

In `config.py`:

```python
TRAINING_CONFIG = {
    "use_delta_shorts_primary": True,  # Use delta shorts as primary predictor
    "delta_lookback_days": 60,         # Days for normalization window
    "delta_smoothing_days": 3,         # Days to smooth delta shorts
    # ... other settings
}
```

## Files Created/Modified

1. **`src/indicator/delta_shorts_indicator.py`** - New indicator class
   - `DeltaShortsIndicator` - Calculates bullishness from delta shorts
   - `calculate_delta_shorts()` - Daily change calculation
   - `smooth_delta()` - Smoothing over N days
   - `calculate_indicator()` - Main indicator (0-100)

2. **`src/model/trainer.py`** - Updated model trainer
   - Uses delta shorts indicator as primary target
   - Prioritizes delta shorts features
   - Automatically adds delta shorts features to dataframe

3. **`config.py`** - Added delta shorts configuration

## Usage

The system automatically uses delta shorts primary mode when `use_delta_shorts_primary=True`. No code changes needed in main scripts - everything works transparently.

```python
from src.indicator.delta_shorts_indicator import DeltaShortsIndicator

# Create indicator
indicator = DeltaShortsIndicator(lookback_days=60, smoothing_days=3)

# Calculate bullishness
bullishness = indicator.calculate_indicator(df, shorts_col='shorts')

# Or get detailed features
df_with_features = indicator.calculate_with_features(df)
# Adds: delta_shorts, smoothed_delta, bullishness columns
```

## Algorithm Summary

```
1. Calculate daily delta shorts: shorts[t] - shorts[t-1]
2. Smooth over 3 days (rolling mean)
3. For each day:
   - Get recent 60-day window of smoothed deltas
   - Calculate percentile rank of current delta
   - Invert: percentile → (100 - percentile)
   - Result: 0-100 bullishness score
4. Normalize and clip to ensure 0-100 range
```

## Example

- **Delta shorts spike** (+1000 BTC increase) → Lower percentile rank → **Lower bullishness** (~20-30)
- **Delta shorts decrease** (-500 BTC decrease) → Higher percentile rank → **Higher bullishness** (~70-80)
- **Normal delta** (small change) → Middle percentile rank → **Neutral** (~50)

## Benefits

1. **More responsive** - Reacts quickly to changes in shorts positioning
2. **Direct relationship** - Delta shorts directly indicates smart money sentiment
3. **Normalized** - Always 0-100, easy to interpret
4. **Configurable** - Adjustable lookback and smoothing windows
5. **Primary focus** - Delta shorts is the main signal, other features refine it

