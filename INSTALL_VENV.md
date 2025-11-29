# Install python3-venv - Quick Guide

## Problem
The `python3-venv` package is not installed, which is required to create Python virtual environments with pip.

## Solution: Run This Command

Simply run:

```bash
./setup_venv.sh
```

This script will:
1. Check if python3-venv is installed
2. Install it if needed (requires sudo)
3. Clean up any broken venv
4. Test that venv works
5. Run `make setup` to complete the installation

## Manual Installation (Alternative)

If you prefer to do it manually:

```bash
# Install python3-venv
sudo apt install python3-venv

# Clean up broken venv (if exists)
rm -rf qt__btc_smart_money_bullishness

# Setup project
make setup
```

## After Installation

Once installed, you can use all make commands:

```bash
make          # Check setup
make run      # Start continuous indicator
make notebook # Launch Jupyter notebook
make test     # Run tests
```

