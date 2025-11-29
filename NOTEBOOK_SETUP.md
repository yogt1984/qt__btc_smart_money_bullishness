# Jupyter Notebook Setup Guide

## Overview

A Jupyter notebook is provided to visualize the BTC price and smart money bullishness indicator side-by-side.

## Files

- **`notebooks/plot_indicator.ipynb`** - Main visualization notebook

## Quick Start

### 1. Setup Virtual Environment (if not done)

The virtual environment is now named after the repository to avoid dependency conflicts:

```bash
make setup
```

This creates a virtual environment called `qt__btc_smart_money_bullishness/`

### 2. Setup Jupyter Kernel

Register the virtual environment as a Jupyter kernel:

```bash
make setup-kernel
```

### 3. Launch Notebook

```bash
make notebook
```

Or manually:
```bash
source qt__btc_smart_money_bullishness/bin/activate
jupyter notebook notebooks/plot_indicator.ipynb
```

## Notebook Features

The notebook provides:

1. **Dual Plot View**: 
   - BTC/USD Price over time (top panel)
   - Smart Money Bullishness Indicator (0-100) with thresholds (bottom panel)

2. **Combined Plot**: 
   - Both price and indicator on same chart with dual y-axis

3. **Statistics**:
   - Price statistics (min, max, mean, current)
   - Opinion statistics
   - Signal distribution (bullish/neutral/bearish percentages)

4. **Current Status**:
   - Latest date and price
   - Current opinion score
   - Trading signal (🟢 BULLISH / 🟡 NEUTRAL / 🔴 BEARISH)

## Requirements

The notebook requires:
- Jupyter (`jupyter>=1.0.0`)
- ipykernel (`ipykernel>=6.0.0`)
- All project dependencies

These are automatically installed when you run `make install`.

## Data Sources

The notebook can load data from two sources:

1. **From results file** (if already generated):
   - `results/smartmoney_opinion.csv`

2. **Generate on-the-fly** (if results don't exist):
   - Fetches data from exchanges
   - Creates features
   - Trains model
   - Generates predictions

## Virtual Environment Naming

The virtual environment is named `qt__btc_smart_money_bullishness/` (matching the repository name) to:
- Avoid conflicts with other projects
- Make it easy to identify which project the environment belongs to
- Follow best practices for project isolation

## Troubleshooting

### "Kernel not found" error

Run `make setup-kernel` to register the kernel, then restart Jupyter.

### "Module not found" errors

Make sure you:
1. Activated the virtual environment: `source qt__btc_smart_money_bullishness/bin/activate`
2. Selected the correct kernel in Jupyter (should show "Python (qt__btc_smart_money_bullishness)")

### Data not loading

If you get "Results file not found", either:
- Run `make train` to generate indicator values first, or
- Let the notebook generate them automatically (it will do this if the file doesn't exist)

## Manual Kernel Setup

If you prefer to set up the kernel manually:

```bash
source qt__btc_smart_money_bullishness/bin/activate
python -m ipykernel install --user --name=qt__btc_smart_money_bullishness --display-name="Python (qt__btc_smart_money_bullishness)"
```

## Notes

- The virtual environment is in `.gitignore` so it won't be committed
- Jupyter checkpoints are also ignored (`.ipynb_checkpoints/`)
- The notebook automatically detects the project root and imports modules correctly

