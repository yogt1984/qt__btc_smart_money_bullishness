# Makefile Quick Reference Guide

The Makefile simplifies interaction with the BTC Smart Money Indicator project. Just type `make` or `make help` to see all available commands.

## Quick Start

```bash
make           # Show help (lists all commands)
make setup     # First time setup
make run       # Start continuous indicator
```

## All Commands

### Setup & Installation

| Command | Description |
|---------|-------------|
| `make setup` | Full setup: creates virtual environment and installs dependencies |
| `make install` | Install dependencies from requirements.txt |
| `make install-dev` | Install with development dependencies (pytest, black, etc.) |
| `make check` | Check project structure and verify imports |

### Main Commands

| Command | Description |
|---------|-------------|
| `make run` | Run continuous training loop (recommended for production) |
| `make train` | Train model once and save to models/ |
| `make backtest` | Run single backtest on historical data |
| `make walk-forward` | Run walk-forward validation backtest |

### Data Management

| Command | Description |
|---------|-------------|
| `make refresh-data` | Force refresh data from exchanges (bypass cache) |

### Utilities

| Command | Description |
|---------|-------------|
| `make view-logs` | View application logs (last 50 lines) |
| `make view-results` | View latest results files and metrics |
| `make status` | Check system status (Python version, packages, files) |
| `make test` | Run tests (structure check + pytest if available) |
| `make clean` | Clean generated files (keeps data cache) |
| `make clean-all` | Clean everything including cached data |

## Usage Examples

### First Time Setup

```bash
# Option 1: Full setup with virtual environment
make setup

# Option 2: Just install dependencies (if venv already exists)
make install

# Verify everything is working
make check
```

### Running the Indicator

```bash
# Run continuously (main use case)
make run

# In another terminal, check status
make status

# View logs
make view-logs
```

### Development Workflow

```bash
# Train model
make train

# Test it with backtest
make backtest

# View results
make view-results

# Clean and retry
make clean
make train
```

### Monitoring

```bash
# Check system status
make status

# View latest predictions
make view-results

# Watch logs in real-time (manual)
tail -f smart_money.log
```

## Tips

1. **Always run `make check` first** if you're not sure if everything is set up correctly
2. **Use `make status`** to quickly see what's installed and what files exist
3. **The `make` command by itself** shows the help menu - very useful!
4. **Virtual environment**: The `make setup` command creates a venv. Remember to activate it:
   ```bash
   source venv/bin/activate  # Linux/Mac
   venv\Scripts\activate     # Windows
   ```

## Command Details

### `make run`
Starts the continuous training loop. This is the main production mode:
- Updates predictions daily
- Retrains weekly
- Saves checkpoints automatically
- Press Ctrl+C to stop

### `make train`
Trains the model once on all available data:
- Creates features from raw data
- Trains SVR model
- Saves model to `models/smart_money_model.pkl`
- Generates predictions and plots

### `make backtest`
Runs a single backtest:
- Splits data 70/30 (train/test)
- Trains on first 70%
- Tests on last 30%
- Generates performance metrics and equity curves

### `make walk-forward`
More realistic backtesting:
- Continuously retrains on rolling windows
- Tests on out-of-sample periods
- Shows how model adapts over time
- Takes longer but more accurate

### `make status`
Shows comprehensive system information:
- Python version
- Installed packages
- Data file count
- Model file count
- Results file count
- Log file status

## Troubleshooting

**Problem**: `make` command not found
- **Solution**: Install make: `sudo apt-get install make` (Linux) or use Homebrew on Mac

**Problem**: Commands fail with permission errors
- **Solution**: Don't use `sudo`. Use virtual environment instead: `make setup`

**Problem**: Can't see colors in output
- **Solution**: Colors are optional. The commands work fine without them. Your terminal may not support ANSI colors.

**Problem**: `make install` fails
- **Solution**: Ensure Python and pip are installed. Try: `python --version` and `pip --version`

## For More Help

- See `README.md` for project overview
- See `QUICKSTART.md` for detailed examples
- See `ARCHITECTURE.md` for system design
- Run `make help` anytime to see the command list

