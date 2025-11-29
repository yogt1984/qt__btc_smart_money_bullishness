# Default target - check setup when just typing 'make'
.DEFAULT_GOAL := check-setup

# Colors for output
BLUE := \033[0;34m
GREEN := \033[0;32m
YELLOW := \033[0;33m
RED := \033[0;31m
NC := \033[0m # No Color

# Virtual environment name (matches repo name to avoid conflicts)
VENV_NAME := qt__btc_smart_money_bullishness

# Detect OS and set appropriate paths
UNAME_S := $(shell uname -s)
ifeq ($(UNAME_S),Linux)
    VENV_BIN := $(VENV_NAME)/bin
    PYTHON := python3
endif
ifeq ($(UNAME_S),Darwin)
    VENV_BIN := $(VENV_NAME)/bin
    PYTHON := python3
endif
ifeq ($(OS),Windows_NT)
    VENV_BIN := $(VENV_NAME)/Scripts
    PYTHON := python
endif

# Default to Linux/Mac if not detected
VENV_BIN ?= $(VENV_NAME)/bin
PYTHON ?= python3

# Check if venv exists
VENV_EXISTS := $(shell test -d $(VENV_NAME) && echo "yes" || echo "no")
VENV_PYTHON := $(VENV_BIN)/python
VENV_PIP := $(VENV_BIN)/pip

.PHONY: help install install-dev setup run train backtest walk-forward clean test check setup-venv refresh-data view-logs view-results status notebook setup-kernel check-setup ensure-venv ensure-deps

check-setup: ## Check if all setup is OK (default target)
	@echo "$(BLUE)╔════════════════════════════════════════════════════════════╗$(NC)"
	@echo "$(BLUE)║  BTC Smart Money Bullishness Indicator - Setup Check      ║$(NC)"
	@echo "$(BLUE)╚════════════════════════════════════════════════════════════╝$(NC)"
	@echo ""
	@$(MAKE) ensure-venv
	@$(MAKE) ensure-deps
	@echo ""
	@echo "$(GREEN)✓ Setup check complete!$(NC)"
	@echo ""
	@echo "$(YELLOW)Quick commands:$(NC)"
	@echo "  $(YELLOW)make run$(NC)       - Start continuous indicator"
	@echo "  $(YELLOW)make notebook$(NC)  - Launch Jupyter notebook"
	@echo "  $(YELLOW)make test$(NC)      - Run tests"
	@echo "  $(YELLOW)make help$(NC)      - Show all commands"

ensure-venv: ## Ensure virtual environment exists (auto-creates if needed)
	@if [ "$(VENV_EXISTS)" = "yes" ]; then \
		if [ ! -f "$(VENV_PYTHON)" ]; then \
			echo "$(RED)✗ Virtual environment directory exists but is incomplete.$(NC)"; \
			echo "$(YELLOW)Removing broken venv...$(NC)"; \
			rm -rf $(VENV_NAME); \
			VENV_EXISTS="no"; \
		elif [ ! -f "$(VENV_PIP)" ]; then \
			echo "$(RED)✗ Virtual environment exists but pip is missing.$(NC)"; \
			echo "$(YELLOW)This usually means python3-venv package is not installed.$(NC)"; \
			echo "$(YELLOW)Removing incomplete venv...$(NC)"; \
			rm -rf $(VENV_NAME); \
			VENV_EXISTS="no"; \
		fi; \
	fi
	@if [ "$(VENV_EXISTS)" != "yes" ]; then \
		echo "$(YELLOW)Virtual environment '$(VENV_NAME)' not found. Creating...$(NC)"; \
		if ! $(PYTHON) -m venv $(VENV_NAME) 2>&1 | grep -v "ensurepip"; then \
			VENV_ERROR=$$?; \
			if [ -f "$(VENV_PIP)" ]; then \
				VENV_ERROR=0; \
			fi; \
			if [ $$VENV_ERROR -ne 0 ]; then \
				echo ""; \
				echo "$(RED)✗ Virtual environment creation had issues!$(NC)"; \
			fi; \
		fi; \
		if [ ! -f "$(VENV_PYTHON)" ]; then \
			echo ""; \
			echo "$(RED)✗ Virtual environment creation failed!$(NC)"; \
			echo ""; \
			echo "$(YELLOW)This usually means python3-venv is not installed.$(NC)"; \
			echo ""; \
			echo "$(YELLOW)To fix this:$(NC)"; \
			echo "  $(BLUE)sudo apt install python3-venv$(NC)"; \
			echo ""; \
			echo "$(YELLOW)Or use conda (if available):$(NC)"; \
			echo "  $(BLUE)conda create -n $(VENV_NAME) python=3.10 -y$(NC)"; \
			echo "  $(BLUE)conda activate $(VENV_NAME)$(NC)"; \
			echo "  $(BLUE)make install$(NC)"; \
			echo ""; \
			exit 1; \
		fi; \
		if [ ! -f "$(VENV_PIP)" ]; then \
			echo ""; \
			echo "$(RED)✗ Virtual environment created but pip is missing!$(NC)"; \
			echo "$(YELLOW)This means python3-venv package is not installed.$(NC)"; \
			echo ""; \
			echo "$(YELLOW)Please install it:$(NC)"; \
			echo "  $(BLUE)sudo apt install python3-venv$(NC)"; \
			echo ""; \
			echo "$(YELLOW)Then remove the broken venv and try again:$(NC)"; \
			echo "  $(BLUE)rm -rf $(VENV_NAME)$(NC)"; \
			echo "  $(BLUE)make setup$(NC)"; \
			echo ""; \
			exit 1; \
		fi; \
		echo "$(GREEN)✓ Virtual environment created!$(NC)"; \
	else \
		echo "$(GREEN)✓ Virtual environment '$(VENV_NAME)' exists$(NC)"; \
	fi

ensure-deps: ensure-venv ## Ensure dependencies are installed
	@if [ ! -f "$(VENV_PYTHON)" ]; then \
		echo "$(RED)✗ Virtual environment is not properly set up$(NC)"; \
		echo "$(YELLOW)Please run 'make setup' first$(NC)"; \
		exit 1; \
	fi
	@if [ ! -f "$(VENV_PIP)" ]; then \
		echo "$(RED)✗ pip not found in virtual environment$(NC)"; \
		echo "$(YELLOW)Virtual environment may be corrupted. Please remove and recreate:$(NC)"; \
		echo "$(YELLOW)  rm -rf $(VENV_NAME) && make setup$(NC)"; \
		exit 1; \
	fi
	@echo "$(BLUE)Checking dependencies...$(NC)"
	@if ! $(VENV_PYTHON) -c "import pandas, numpy, sklearn" 2>/dev/null; then \
		echo "$(YELLOW)Missing dependencies. Installing...$(NC)"; \
		if ! $(VENV_PIP) install -q -r requirements.txt 2>&1; then \
			echo ""; \
			echo "$(RED)✗ Dependency installation failed!$(NC)"; \
			echo "$(YELLOW)Please check your internet connection and try again.$(NC)"; \
			exit 1; \
		fi; \
		echo "$(GREEN)✓ Dependencies installed!$(NC)"; \
	else \
		echo "$(GREEN)✓ Dependencies are installed$(NC)"; \
	fi

help: ## Show this help message
	@echo "$(BLUE)╔════════════════════════════════════════════════════════════╗$(NC)"
	@echo "$(BLUE)║  BTC Smart Money Bullishness Indicator                    ║$(NC)"
	@echo "$(BLUE)╚════════════════════════════════════════════════════════════╝$(NC)"
	@echo ""
	@echo "$(GREEN)Setup & Installation:$(NC)"
	@echo "  $(YELLOW)make$(NC)             - Check setup (default - auto-creates venv if needed)"
	@echo "  $(YELLOW)make setup$(NC)       - Full setup (create venv + install deps)"
	@echo "  $(YELLOW)make install$(NC)     - Install dependencies"
	@echo "  $(YELLOW)make check$(NC)       - Check project structure and imports"
	@echo ""
	@echo "$(GREEN)Main Commands:$(NC)"
	@echo "  $(YELLOW)make run$(NC)         - Run continuous training loop (recommended)"
	@echo "  $(YELLOW)make train$(NC)       - Train model once and save"
	@echo "  $(YELLOW)make backtest$(NC)    - Run single backtest"
	@echo "  $(YELLOW)make walk-forward$(NC) - Run walk-forward validation backtest"
	@echo ""
	@echo "$(GREEN)Data Management:$(NC)"
	@echo "  $(YELLOW)make refresh-data$(NC) - Force refresh data from exchanges"
	@echo ""
	@echo "$(GREEN)Utilities:$(NC)"
	@echo "  $(YELLOW)make notebook$(NC)    - Launch Jupyter notebook (auto-setup)"
	@echo "  $(YELLOW)make view-logs$(NC)   - View application logs"
	@echo "  $(YELLOW)make view-results$(NC) - View latest results files"
	@echo "  $(YELLOW)make status$(NC)      - Check system status"
	@echo "  $(YELLOW)make test$(NC)        - Run tests (structure + features)"
	@echo "  $(YELLOW)make clean$(NC)       - Clean generated files"
	@echo "  $(YELLOW)make clean-all$(NC)   - Clean everything (including data)"
	@echo ""
	@echo "$(GREEN)Quick Start:$(NC)"
	@echo "  Just run: $(YELLOW)make$(NC)     # Auto-checks and sets up if needed"
	@echo "  Then:     $(YELLOW)make run$(NC) # Start continuous indicator"
	@echo ""
	@echo "$(GREEN)For more details, see:$(NC)"
	@echo "  - README.md"
	@echo "  - QUICKSTART.md"
	@echo "  - ARCHITECTURE.md"

setup-venv: ## Create virtual environment
	@echo "$(BLUE)Creating virtual environment '$(VENV_NAME)'...$(NC)"
	@$(PYTHON) -m venv $(VENV_NAME) || $(PYTHON) -m venv $(VENV_NAME)
	@echo "$(GREEN)✓ Virtual environment created!$(NC)"
	@echo "$(YELLOW)Activate it with: source $(VENV_BIN)/activate$(NC)"

install: ensure-venv ## Install dependencies
	@echo "$(BLUE)Installing dependencies...$(NC)"
	@$(VENV_PIP) install -q -r requirements.txt
	@echo "$(GREEN)✓ Dependencies installed!$(NC)"

install-dev: ensure-venv ## Install with development dependencies
	@echo "$(BLUE)Installing dependencies (including dev)...$(NC)"
	@$(VENV_PIP) install -q -r requirements.txt
	@$(VENV_PIP) install -q pytest black flake8 mypy || echo "$(YELLOW)Some dev dependencies may not be available$(NC)"
	@echo "$(GREEN)✓ Development dependencies installed!$(NC)"

setup: setup-venv install ## Full setup: create venv and install dependencies
	@echo ""
	@echo "$(GREEN)✓✓✓ Setup complete! ✓✓✓$(NC)"
	@echo "$(YELLOW)Virtual environment: $(VENV_NAME)/$(NC)"
	@echo "$(YELLOW)Activate with: source $(VENV_BIN)/activate$(NC)"

check: ensure-venv ensure-deps ## Check project structure and imports
	@echo "$(BLUE)Checking project structure...$(NC)"
	@$(VENV_PYTHON) test_structure.py

run: ensure-venv ensure-deps ## Run continuous training loop (main command)
	@echo "$(BLUE)Starting continuous indicator loop...$(NC)"
	@echo "$(YELLOW)Press Ctrl+C to stop$(NC)"
	@echo "$(YELLOW)Using virtual environment: $(VENV_NAME)/$(NC)"
	@$(VENV_PYTHON) main.py --mode continuous

train: ensure-venv ensure-deps ## Train model once
	@echo "$(BLUE)Training model...$(NC)"
	@$(VENV_PYTHON) main.py --mode train
	@echo "$(GREEN)✓ Training complete! Check results/ directory$(NC)"

backtest: ensure-venv ensure-deps ## Run single backtest
	@echo "$(BLUE)Running backtest...$(NC)"
	@$(VENV_PYTHON) main.py --mode backtest
	@echo "$(GREEN)✓ Backtest complete! Check results/ directory$(NC)"

walk-forward: ensure-venv ensure-deps ## Run walk-forward validation backtest
	@echo "$(BLUE)Running walk-forward backtest (this may take a while)...$(NC)"
	@$(VENV_PYTHON) main.py --mode walk-forward
	@echo "$(GREEN)✓ Walk-forward backtest complete! Check results/ directory$(NC)"

refresh-data: ensure-venv ensure-deps ## Force refresh data from exchanges
	@echo "$(BLUE)Refreshing data from exchanges...$(NC)"
	@$(VENV_PYTHON) -c "from src.data.fetcher import DataFetcher; from config import RAW_DATA_DIR, DATA_LOOKBACK_DAYS; f = DataFetcher(RAW_DATA_DIR, DATA_LOOKBACK_DAYS); f.get_combined_data(force_refresh=True); print('Data refreshed!')"
	@echo "$(GREEN)✓ Data refresh complete!$(NC)"

view-logs: ## View application logs
	@if [ -f smart_money.log ]; then \
		echo "$(BLUE)Showing last 50 lines of logs...$(NC)"; \
		tail -n 50 smart_money.log; \
		echo ""; \
		echo "$(YELLOW)For live updates: tail -f smart_money.log$(NC)"; \
	else \
		echo "$(YELLOW)No log file found. Run the application first.$(NC)"; \
	fi

view-results: ## View latest results files
	@echo "$(BLUE)Latest results:$(NC)"
	@echo ""
	@if [ -f results/smartmoney_opinion.csv ]; then \
		echo "$(GREEN)Smart Money Opinion (last 5 rows):$(NC)"; \
		tail -n 5 results/smartmoney_opinion.csv 2>/dev/null || echo "$(YELLOW)Could not display$(NC)"; \
		echo ""; \
	fi
	@if [ -f results/backtest_metrics.txt ]; then \
		echo "$(GREEN)Backtest Metrics:$(NC)"; \
		cat results/backtest_metrics.txt; \
		echo ""; \
	fi
	@echo "$(YELLOW)All results files:$(NC)"
	@ls -lh results/ 2>/dev/null | tail -n 10 || echo "$(YELLOW)No results files yet$(NC)"

setup-kernel: ensure-venv ensure-deps ## Setup Jupyter kernel for this project
	@echo "$(BLUE)Setting up Jupyter kernel...$(NC)"
	@if ! $(VENV_PYTHON) -c "import ipykernel" 2>/dev/null; then \
		echo "$(YELLOW)Installing ipykernel...$(NC)"; \
		$(VENV_PIP) install -q ipykernel; \
	fi
	@$(VENV_PYTHON) -m ipykernel install --user --name=$(VENV_NAME) --display-name="Python ($(VENV_NAME))" 2>/dev/null || \
		$(VENV_PYTHON) -m ipykernel install --user --name=$(VENV_NAME) --display-name="Python ($(VENV_NAME))"
	@echo "$(GREEN)✓ Jupyter kernel installed!$(NC)"
	@echo "$(YELLOW)Select 'Python ($(VENV_NAME))' as kernel when opening notebooks$(NC)"

notebook: ensure-venv ensure-deps setup-kernel ## Launch Jupyter notebook (auto-setup)
	@echo "$(BLUE)Starting Jupyter notebook...$(NC)"
	@echo "$(YELLOW)Using virtual environment: $(VENV_NAME)/$(NC)"
	@if ! $(VENV_PYTHON) -c "import jupyter" 2>/dev/null; then \
		echo "$(YELLOW)Installing Jupyter...$(NC)"; \
		$(VENV_PIP) install -q jupyter; \
	fi
	@mkdir -p notebooks
	@$(VENV_BIN)/jupyter notebook notebooks/ 2>/dev/null || \
		$(VENV_PYTHON) -m jupyter notebook notebooks/

status: ensure-venv ## Check system status
	@echo "$(BLUE)System Status:$(NC)"
	@echo ""
	@echo "$(GREEN)Virtual Environment:$(NC)"
	@if [ "$(VENV_EXISTS)" = "yes" ]; then \
		echo "  ✓ $(VENV_NAME)/ exists"; \
		$(VENV_PYTHON) --version 2>/dev/null | sed 's/^/  /' || echo "  ✗ Python not found in venv"; \
	else \
		echo "  ✗ $(VENV_NAME)/ not found"; \
	fi
	@echo ""
	@echo "$(GREEN)Python packages:$(NC)"
	@if [ "$(VENV_EXISTS)" = "yes" ]; then \
		$(VENV_PIP) list 2>/dev/null | grep -E "(pandas|numpy|scikit-learn|jupyter|ccxt)" | sed 's/^/  /' || echo "  Run 'make install'"; \
	else \
		echo "  Run 'make setup' first"; \
	fi
	@echo ""
	@echo "$(GREEN)Data files:$(NC)"
	@DATA_COUNT=$$(ls -1 data/raw/*.pkl 2>/dev/null | wc -l); \
	echo "  $$DATA_COUNT cached data files"
	@echo ""
	@echo "$(GREEN)Model files:$(NC)"
	@MODEL_COUNT=$$(ls -1 models/*.pkl 2>/dev/null | wc -l); \
	echo "  $$MODEL_COUNT model files"
	@echo ""
	@echo "$(GREEN)Results files:$(NC)"
	@RESULT_COUNT=$$(ls -1 results/* 2>/dev/null | wc -l); \
	echo "  $$RESULT_COUNT result files"

test: ensure-venv ensure-deps ## Run tests (structure + important features)
	@echo "$(BLUE)╔════════════════════════════════════════════════════════════╗$(NC)"
	@echo "$(BLUE)║  Running Tests                                            ║$(NC)"
	@echo "$(BLUE)╚════════════════════════════════════════════════════════════╝$(NC)"
	@echo ""
	@echo "$(GREEN)[1/3] Structure Test...$(NC)"
	@$(VENV_PYTHON) test_structure.py || exit 1
	@echo ""
	@echo "$(GREEN)[2/3] Import Test...$(NC)"
	@$(VENV_PYTHON) -c "from config import *; from src.data.fetcher import DataFetcher; from src.features.engineering import FeatureEngineer; from src.model.trainer import ModelTrainer; from src.backtest.engine import BacktestEngine; from src.indicator.continuous import ContinuousIndicator; print('✓ All imports successful')" || exit 1
	@echo ""
	@echo "$(GREEN)[3/3] Feature Engineering Test...$(NC)"
	@$(VENV_PYTHON) -c "import pandas as pd; import numpy as np; from src.features.engineering import FeatureEngineer; from config import FEATURE_CONFIG; df = pd.DataFrame({'price': [50000, 51000, 52000], 'shorts': [50000, 51000, 52000]}); eng = FeatureEngineer(FEATURE_CONFIG); df_features = eng.create_all_features(df); print(f'✓ Feature engineering works: {len(df_features.columns)} columns created')" || exit 1
	@echo ""
	@echo "$(GREEN)✓✓✓ All tests passed! ✓✓✓$(NC)"

clean: ## Clean generated files (keeps data and venv)
	@echo "$(BLUE)Cleaning generated files...$(NC)"
	@rm -rf models/*.pkl 2>/dev/null || true
	@rm -rf results/*.csv results/*.png results/*.txt 2>/dev/null || true
	@rm -f smart_money.log 2>/dev/null || true
	@echo "$(GREEN)✓ Clean complete! (data files and venv preserved)$(NC)"
	@echo "$(YELLOW)Note: To exit virtual environment, type 'deactivate' in your shell$(NC)"

clean-all: ## Clean everything including cached data (keeps venv)
	@echo "$(BLUE)Cleaning all files (including data)...$(NC)"
	@rm -rf data/raw/*.pkl 2>/dev/null || true
	@rm -rf models/*.pkl 2>/dev/null || true
	@rm -rf results/*.csv results/*.png results/*.txt 2>/dev/null || true
	@rm -f smart_money.log 2>/dev/null || true
	@echo "$(GREEN)✓ Deep clean complete! (venv preserved)$(NC)"
	@echo "$(YELLOW)Note: To exit virtual environment, type 'deactivate' in your shell$(NC)"

clean-venv: ## Remove virtual environment completely
	@echo "$(BLUE)Removing virtual environment...$(NC)"
	@if [ "$(VENV_EXISTS)" = "yes" ]; then \
		rm -rf $(VENV_NAME); \
		echo "$(GREEN)✓ Virtual environment removed!$(NC)"; \
		echo "$(YELLOW)Run 'make setup' to recreate it$(NC)"; \
	else \
		echo "$(YELLOW)Virtual environment '$(VENV_NAME)' doesn't exist$(NC)"; \
	fi
