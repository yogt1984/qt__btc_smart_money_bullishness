# Fix Virtual Environment Setup

## Problem

The virtual environment was created but is missing pip because `python3-venv` package is not installed.

## Solution Options

### Option 1: Install python3-venv (Recommended for system Python)

```bash
sudo apt install python3-venv
```

Then remove the broken venv and recreate:

```bash
rm -rf qt__btc_smart_money_bullishness
make setup
```

### Option 2: Use Conda (Recommended if you already use Conda)

Since you're using conda, you can use it instead:

```bash
# Create conda environment
conda create -n qt__btc_smart_money_bullishness python=3.10 -y

# Activate it
conda activate qt__btc_smart_money_bullishness

# Install dependencies
make install
```

Or use the existing base environment:

```bash
# Make sure you're in base conda env
conda activate base

# Install dependencies
pip install -r requirements.txt
```

### Option 3: Clean up and retry after installing python3-venv

```bash
# Remove broken venv
rm -rf qt__btc_smart_money_bullishness

# Install python3-venv
sudo apt install python3-venv

# Recreate venv
make setup
```

## Quick Fix Command

Run this to clean up and get instructions:

```bash
rm -rf qt__btc_smart_money_bullishness && make
```

