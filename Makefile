# Makefile for Fraud Detection API
# Supports: Windows, macOS, Linux

# Detect OS
ifeq ($(OS),Windows_NT)
    DETECTED_OS := Windows
    PYTHON := python
    PIP := pip
    RM := del /F /Q
    RMDIR := rmdir /S /Q
    MKDIR := mkdir
    VENV_ACTIVATE := venv\Scripts\activate.bat
    VENV_BIN := venv\Scripts
    SEP := \\
else
    UNAME_S := $(shell uname -s)
    ifeq ($(UNAME_S),Linux)
        DETECTED_OS := Linux
    endif
    ifeq ($(UNAME_S),Darwin)
        DETECTED_OS := macOS
    endif
    PYTHON := python3
    PIP := pip3
    RM := rm -f
    RMDIR := rm -rf
    MKDIR := mkdir -p
    VENV_ACTIVATE := . venv/bin/activate
    VENV_BIN := venv/bin
    SEP := /
endif

# Variables
VENV_DIR := venv
MODEL_FILE := model_rf.pkl
DATA_FILE := fake_users.csv
TEST_SCRIPT := test_fraud_api.py

# Colors for output (works on Unix-like systems)
ifneq ($(DETECTED_OS),Windows)
    GREEN := \033[0;32m
    YELLOW := \033[0;33m
    RED := \033[0;31m
    NC := \033[0m # No Color
else
    GREEN :=
    YELLOW :=
    RED :=
    NC :=
endif

.PHONY: help install setup clean test run dev lint format check-env data train all docker-build docker-run docker-test

# Default target
.DEFAULT_GOAL := help

help: ## Show this help message
	@echo "==================================================================="
	@echo "Fraud Detection API - Makefile"
	@echo "Detected OS: $(DETECTED_OS)"
	@echo "==================================================================="
	@echo ""
	@echo "Available targets:"
	@echo ""
	@echo "  help                 Show this help message"
	@echo "  check-env            Check system environment"
	@echo "  install              Install dependencies"
	@echo "  setup                Full setup (venv + install + data + train)"
	@echo "  data                 Generate training data"
	@echo "  train                Train the model"
	@echo "  test                 Run tests"
	@echo "  test-quick           Run quick test"
	@echo "  run                  Run the service"
	@echo "  dev                  Run in development mode (auto-reload)"
	@echo "  clean                Clean generated files"
	@echo "  clean-all            Clean everything including venv"
	@echo "  lint                 Run linting"
	@echo "  format               Format code with black"
	@echo "  all                  Complete setup and test"
	@echo "  quick-setup          Quick setup (assumes Python already installed)"
	@echo "  verify               Verify installation"
	@echo "  info                 Show project information"
	@echo ""

check-env: ## Check system environment
	@echo "$(GREEN)Checking environment...$(NC)"
	@echo "OS: $(DETECTED_OS)"
	@echo "Python: $(shell $(PYTHON) --version 2>&1 || echo 'Not found')"
	@echo "Pip: $(shell $(PIP) --version 2>&1 || echo 'Not found')"
	@echo ""

install: ## Install dependencies
	@echo "$(GREEN)Installing dependencies...$(NC)"
	$(PIP) install -r requirements.txt
	@echo "$(GREEN)✓ Dependencies installed$(NC)"

setup: check-env ## Full setup (venv + install + data + train)
	@echo "$(GREEN)Setting up virtual environment...$(NC)"
ifeq ($(DETECTED_OS),Windows)
	$(PYTHON) -m venv $(VENV_DIR)
	@echo "$(YELLOW)Run 'venv\Scripts\activate' to activate virtual environment$(NC)"
else
	$(PYTHON) -m venv $(VENV_DIR)
	@echo "$(YELLOW)Run 'source venv/bin/activate' to activate virtual environment$(NC)"
endif
	@echo "$(GREEN)Virtual environment created$(NC)"
	@echo ""
	@echo "$(YELLOW)Next steps:$(NC)"
	@echo "1. Activate virtual environment"
	@echo "2. Run: make install"
	@echo "3. Run: make data"
	@echo "4. Run: make train"
	@echo "5. Run: make run"

data: ## Generate training data
	@echo "$(GREEN)Generating data...$(NC)"
	$(PYTHON) gen_data.py --out $(DATA_FILE) --n 8000 --seed 123
	@echo "$(GREEN)✓ Data generated: $(DATA_FILE)$(NC)"

train: ## Train the model
	@echo "$(GREEN)Training model...$(NC)"
	$(PYTHON) train.py --data $(DATA_FILE) --out $(MODEL_FILE) --n-estimators 400 --seed 7
	@echo "$(GREEN)✓ Model trained: $(MODEL_FILE)$(NC)"

test: ## Run tests
	@echo "$(GREEN)Running tests...$(NC)"
	$(PYTHON) -m pytest $(TEST_SCRIPT) -v
	@echo "$(GREEN)✓ All tests passed$(NC)"

test-quick: ## Run quick test
	@echo "$(GREEN)Running quick test...$(NC)"
	$(PYTHON) test_env.py
	@echo "$(GREEN)✓ Quick test completed$(NC)"

run: ## Run the service
	@echo "$(GREEN)Starting Fraud Detection API...$(NC)"
	@echo "API will be available at: http://localhost:8000"
	@echo "Docs at: http://localhost:8000/docs"
	$(PYTHON) service.py --port 8000

dev: ## Run in development mode (auto-reload)
	@echo "$(GREEN)Starting in development mode...$(NC)"
	$(PYTHON) service.py --port 8000 --reload

clean: ## Clean generated files
	@echo "$(YELLOW)Cleaning generated files...$(NC)"
ifeq ($(DETECTED_OS),Windows)
	-@if exist $(DATA_FILE) $(RM) $(DATA_FILE)
	-@if exist $(MODEL_FILE) $(RM) $(MODEL_FILE)
	-@if exist __pycache__ $(RMDIR) __pycache__
	-@if exist .pytest_cache $(RMDIR) .pytest_cache
	-@for /d %%i in (*.egg-info) do @$(RMDIR) %%i
else
	-$(RM) $(DATA_FILE) $(MODEL_FILE)
	-$(RMDIR) __pycache__ .pytest_cache *.egg-info
endif
	@echo "$(GREEN)✓ Cleaned$(NC)"

clean-all: clean ## Clean everything including venv
	@echo "$(YELLOW)Cleaning virtual environment...$(NC)"
ifeq ($(DETECTED_OS),Windows)
	-@if exist $(VENV_DIR) $(RMDIR) $(VENV_DIR)
else
	-$(RMDIR) $(VENV_DIR)
endif
	@echo "$(GREEN)✓ All cleaned$(NC)"

lint: ## Run linting
	@echo "$(GREEN)Running linter...$(NC)"
	$(PYTHON) -m flake8 . --exclude=venv --max-line-length=120 || echo "Install flake8: pip install flake8"

format: ## Format code with black
	@echo "$(GREEN)Formatting code...$(NC)"
	$(PYTHON) -m black . --exclude=venv || echo "Install black: pip install black"

all: setup install data train test ## Complete setup and test
	@echo ""
	@echo "$(GREEN)========================================$(NC)"
	@echo "$(GREEN)✓ Setup complete!$(NC)"
	@echo "$(GREEN)========================================$(NC)"
	@echo ""
	@echo "Run '$(GREEN)make run$(NC)' to start the service"

# Quick commands
quick-setup: install data train ## Quick setup (assumes Python already installed)
	@echo "$(GREEN)✓ Quick setup complete$(NC)"

verify: ## Verify installation
	@echo "$(GREEN)Verifying installation...$(NC)"
	@$(PYTHON) -c "import fastapi, sklearn, pandas, pytest; print('✓ All core dependencies installed')" || echo "$(RED)Missing dependencies$(NC)"
ifeq ($(DETECTED_OS),Windows)
	@if exist $(MODEL_FILE) (echo "✓ Model file exists") else (echo "⚠ Model file missing - run 'make train'")
	@if exist $(DATA_FILE) (echo "✓ Data file exists") else (echo "⚠ Data file missing - run 'make data'")
else
	@test -f $(MODEL_FILE) && echo "✓ Model file exists" || echo "⚠ Model file missing - run 'make train'"
	@test -f $(DATA_FILE) && echo "✓ Data file exists" || echo "⚠ Data file missing - run 'make data'"
endif

info: ## Show project information
	@echo "==================================================================="
	@echo "Fraud Detection API - Project Info"
	@echo "==================================================================="
	@echo "OS: $(DETECTED_OS)"
	@echo "Python: $(shell $(PYTHON) --version 2>&1)"
	@echo "Working Directory: $(shell cd)"
	@echo ""
	@echo "Files:"
ifeq ($(DETECTED_OS),Windows)
	@if exist $(MODEL_FILE) (echo "  Model: $(MODEL_FILE) [EXISTS]") else (echo "  Model: $(MODEL_FILE) [MISSING]")
	@if exist $(DATA_FILE) (echo "  Data: $(DATA_FILE) [EXISTS]") else (echo "  Data: $(DATA_FILE) [MISSING]")
	@if exist $(VENV_DIR) (echo "  Virtual Environment: [EXISTS]") else (echo "  Virtual Environment: [MISSING]")
else
	@echo "  Model: $(MODEL_FILE) $(shell test -f $(MODEL_FILE) && echo '[EXISTS]' || echo '[MISSING]')"
	@echo "  Data: $(DATA_FILE) $(shell test -f $(DATA_FILE) && echo '[EXISTS]' || echo '[MISSING]')"
	@echo ""
	@echo "Virtual Environment: $(shell test -d $(VENV_DIR) && echo '[EXISTS]' || echo '[MISSING]')"
endif
	@echo "==================================================================="


