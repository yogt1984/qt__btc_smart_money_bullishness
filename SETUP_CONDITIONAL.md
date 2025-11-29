# Setup Instructions - Choose Your Method

## Problem

Your system is missing `python3-venv` package, which is needed to create Python virtual environments with pip.

## Solution Options

### Option 1: Install python3-venv (Standard Solution)

```bash
# Install the required package
sudo apt install python3-venv

# Clean up and recreate venv
rm -rf qt__btc_smart_money_bullishness
make setup
```

### Option 2: Use Conda (Recommended if you already use Conda)

Since you're using conda, this is the easiest option:

```bash
# Remove broken venv
rm -rf qt__btc_smart_money_bullishness

# Create conda environment
conda create -n qt__btc_smart_money_bullishness python=3.10 -y

# Activate it
conda activate qt__btc_smart_money_bullishness

# Install dependencies
pip install -r requirements.txt

# Test it
python test_structure.py
```

After this, you'll need to activate the conda environment before running commands:
```bash
conda activate qt__btc_smart_money_bullishness
make train
make notebook
# etc.
```

### Option 3: Use Base Conda Environment

Use your existing conda base environment:

```bash
# Make sure you're in base
conda activate base

# Install dependencies
pip install -r requirements.txt

# Test it
python test_structure.py
```

Then run commands normally (they'll use the base conda environment).

## Recommended: Install python3-venv

This is the standard solution and works best with the Makefile:

```bash
sudo apt install python3-venv && rm -rf qt__btc_smart_money_bullishness && make setup
```

After installation, the Makefile will work automatically!

