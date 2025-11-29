# Default target - show help when just typing 'make'
.DEFAULT_GOAL := help

# Colors for output
BLUE := \033[0;34m
GREEN := \033[0;32m
YELLOW := \033[0;33m
RED := \033[0;31m
NC := \033[0m # No Color

.PHONY: help install install-dev setup run train backtest walk-forward clean test check setup-venv refresh-data view-logs view-results status

help: ## Show this help message
	@echo "$(BLUE)╔════════════════════════════════════════════════════════════╗$(NC)"
	@echo "$(BLUE)║  BTC Smart Money Bullishness Indicator                    ║$(NC)"
	@echo "$(BLUE)╚════════════════════════════════════════════════════════════╝$(NC)"
	@echo ""
	@echo "$(GREEN)Setup & Installation:$(NC)"
	@echo "  $(YELLOW)make setup$(NC)          - Full setup (create venv + install deps)"
	@echo "  $(YELLOW)make install$(NC)        - Install dependencies"
	@echo "  $(YELLOW)make install-dev$(NC)    - Install with development dependencies"
	@echo "  $(YELLOW)make check$(NC)          - Check project structure and imports"
	@echo ""
	@echo "$(GREEN)Main Commands:$(NC)"
	@echo "  $(YELLOW)make run$(NC)            - Run continuous training loop (recommended)"
	@echo "  $(YELLOW)make train$(NC)          - Train model once and save"
	@echo "  $(YELLOW)make backtest$(NC)       - Run single backtest"
	@echo "  $(YELLOW)make walk-forward$(NC)   - Run walk-forward validation backtest"
	@echo ""
	@echo "$(GREEN)Data Management:$(NC)"
	@echo "  $(YELLOW)make refresh-data$(NC)   - Force refresh data from exchanges"
	@echo ""
	@echo "$(GREEN)Utilities:$(NC)"
	@echo "  $(YELLOW)make view-logs$(NC)      - View application logs (tail -f)"
	@echo "  $(YELLOW)make view-results$(NC)   - View latest results files"
	@echo "  $(YELLOW)make status$(NC)         - Check system status"
	@echo "  $(YELLOW)make test$(NC)           - Run tests"
	@echo "  $(YELLOW)make clean$(NC)          - Clean generated files"
	@echo "  $(YELLOW)make clean-all$(NC)      - Clean everything (including data)"
	@echo ""
	@echo "$(GREEN)Quick Start:$(NC)"
	@echo "  1. $(YELLOW)make setup$(NC)       # First time setup"
	@echo "  2. $(YELLOW)make run$(NC)         # Start continuous indicator"
	@echo ""
	@echo "$(GREEN)For more details, see:$(NC)"
	@echo "  - README.md"
	@echo "  - QUICKSTART.md"
	@echo "  - ARCHITECTURE.md"

setup-venv: ## Create virtual environment (optional but recommended)
	@echo "$(BLUE)Creating virtual environment...$(NC)"
	@python3 -m venv venv || python -m venv venv
	@echo "$(GREEN)Virtual environment created!$(NC)"
	@echo "$(YELLOW)Activate it with: source venv/bin/activate (Linux/Mac) or venv\\Scripts\\activate (Windows)$(NC)"

install: ## Install dependencies
	@echo "$(BLUE)Installing dependencies...$(NC)"
	@pip install -r requirements.txt
	@echo "$(GREEN)Dependencies installed!$(NC)"

install-dev: ## Install with development dependencies
	@echo "$(BLUE)Installing dependencies (including dev)...$(NC)"
	@pip install -r requirements.txt
	@pip install pytest black flake8 mypy || echo "$(YELLOW)Some dev dependencies may not be available$(NC)"
	@echo "$(GREEN)Development dependencies installed!$(NC)"

setup: setup-venv install ## Full setup: create venv and install dependencies
	@echo ""
	@echo "$(GREEN)✓ Setup complete!$(NC)"
	@echo "$(YELLOW)Remember to activate the virtual environment: source venv/bin/activate$(NC)"

check: ## Check project structure and imports
	@echo "$(BLUE)Checking project structure...$(NC)"
	@python test_structure.py

run: ## Run continuous training loop (main command)
	@echo "$(BLUE)Starting continuous indicator loop...$(NC)"
	@echo "$(YELLOW)Press Ctrl+C to stop$(NC)"
	@python main.py --mode continuous

train: ## Train model once
	@echo "$(BLUE)Training model...$(NC)"
	@python main.py --mode train
	@echo "$(GREEN)Training complete! Check results/ directory$(NC)"

backtest: ## Run single backtest
	@echo "$(BLUE)Running backtest...$(NC)"
	@python main.py --mode backtest
	@echo "$(GREEN)Backtest complete! Check results/ directory$(NC)"

walk-forward: ## Run walk-forward validation backtest
	@echo "$(BLUE)Running walk-forward backtest (this may take a while)...$(NC)"
	@python main.py --mode walk-forward
	@echo "$(GREEN)Walk-forward backtest complete! Check results/ directory$(NC)"

refresh-data: ## Force refresh data from exchanges
	@echo "$(BLUE)Refreshing data from exchanges...$(NC)"
	@python -c "from src.data.fetcher import DataFetcher; from config import RAW_DATA_DIR, DATA_LOOKBACK_DAYS; f = DataFetcher(RAW_DATA_DIR, DATA_LOOKBACK_DAYS); f.get_combined_data(force_refresh=True); print('Data refreshed!')"
	@echo "$(GREEN)Data refresh complete!$(NC)"

view-logs: ## View application logs
	@if [ -f smart_money.log ]; then \
		echo "$(BLUE)Showing last 50 lines of logs (Ctrl+C to exit, 'tail -f' for live)...$(NC)"; \
		tail -n 50 smart_money.log; \
		echo ""; \
		echo "$(YELLOW)For live updates, run: tail -f smart_money.log$(NC)"; \
	else \
		echo "$(YELLOW)No log file found yet. Run the application first.$(NC)"; \
	fi

view-results: ## View latest results files
	@echo "$(BLUE)Latest results:$(NC)"
	@echo ""
	@if [ -f results/smartmoney_opinion.csv ]; then \
		echo "$(GREEN)Smart Money Opinion (last 5 rows):$(NC)"; \
		tail -n 5 results/smartmoney_opinion.csv || echo "$(YELLOW)Could not display$(NC)"; \
		echo ""; \
	fi
	@if [ -f results/backtest_metrics.txt ]; then \
		echo "$(GREEN)Backtest Metrics:$(NC)"; \
		cat results/backtest_metrics.txt; \
		echo ""; \
	fi
	@echo "$(YELLOW)All results files in results/ directory:$(NC)"
	@ls -lh results/ 2>/dev/null | tail -n 10 || echo "$(YELLOW)No results files yet$(NC)"

status: ## Check system status
	@echo "$(BLUE)System Status:$(NC)"
	@echo ""
	@echo "$(GREEN)Python version:$(NC)"
	@python --version 2>&1 || echo "$(RED)Python not found!$(NC)"
	@echo ""
	@echo "$(GREEN)Installed packages:$(NC)"
	@pip list 2>/dev/null | grep -E "(pandas|numpy|scikit-learn|ccxt)" || echo "$(YELLOW)Run 'make install' first$(NC)"
	@echo ""
	@echo "$(GREEN)Data files:$(NC)"
	@ls -lh data/raw/*.pkl 2>/dev/null | wc -l | xargs -I {} echo "  {} cached data files" || echo "  No cached data files"
	@echo ""
	@echo "$(GREEN)Model files:$(NC)"
	@ls -lh models/*.pkl 2>/dev/null | wc -l | xargs -I {} echo "  {} model files" || echo "  No model files"
	@echo ""
	@echo "$(GREEN)Results files:$(NC)"
	@ls -lh results/* 2>/dev/null | wc -l | xargs -I {} echo "  {} result files" || echo "  No result files"
	@echo ""
	@if [ -f smart_money.log ]; then \
		echo "$(GREEN)Log file:$(NC)"; \
		ls -lh smart_money.log; \
		echo ""; \
	fi

test: ## Run tests
	@echo "$(BLUE)Running tests...$(NC)"
	@python test_structure.py
	@echo ""
	@if [ -d tests ]; then \
		python -m pytest tests/ -v || echo "$(YELLOW)Some tests may have failed$(NC)"; \
	else \
		echo "$(YELLOW)No tests/ directory found. Structure test passed!$(NC)"; \
	fi

clean: ## Clean generated files (keeps data)
	@echo "$(BLUE)Cleaning generated files...$(NC)"
	@rm -rf models/*.pkl 2>/dev/null || true
	@rm -rf results/*.csv results/*.png results/*.txt 2>/dev/null || true
	@rm -f smart_money.log 2>/dev/null || true
	@echo "$(GREEN)Clean complete! (data files preserved)$(NC)"

clean-all: ## Clean everything including cached data
	@echo "$(BLUE)Cleaning all files (including data)...$(NC)"
	@rm -rf data/raw/*.pkl 2>/dev/null || true
	@rm -rf models/*.pkl 2>/dev/null || true
	@rm -rf results/*.csv results/*.png results/*.txt 2>/dev/null || true
	@rm -f smart_money.log 2>/dev/null || true
	@echo "$(GREEN)Deep clean complete!$(NC)"

