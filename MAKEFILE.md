# Makefile Documentation

## Overview

The Makefile provides a cross-platform build and automation system for the Fraud Detection API project. It automatically detects your operating system (Windows, macOS, or Linux) and adjusts commands accordingly.

## Prerequisites

### Windows
- Install `make` for Windows
  - Option 1: Install via Chocolatey: `choco install make`
  - Option 2: Install via Scoop: `scoop install make`
  - Option 3: Use Git Bash (comes with `make`)

### macOS
- `make` is pre-installed with Xcode Command Line Tools
- If not installed: `xcode-select --install`

### Linux
- Most distributions include `make` by default
- If not: `sudo apt-get install build-essential` (Debian/Ubuntu)
- Or: `sudo yum install make` (RHEL/CentOS)

## Available Commands

### help
```bash
make help
```
Show all available commands with descriptions.

### check-env
```bash
make check-env
```
Check system environment (OS, Python version, pip version).

### install
```bash
make install
```
Install Python dependencies from `requirements.txt`.

### data
```bash
make data
```
Generate synthetic training data (8000 rows) and save to `fake_users.csv`.

### train
```bash
make train
```
Train the Random Forest model using the generated data and save to `model_rf.pkl`.

### test
```bash
make test
```
Run the full pytest test suite (24 tests).

### test-quick
```bash
make test-quick
```
Run a quick smoke test to verify basic functionality.

### run
```bash
make run
```
Start the FastAPI service on port 8000. API will be available at:
- Main: http://localhost:8000
- Docs: http://localhost:8000/docs

### dev
```bash
make dev
```
Start the service in development mode with auto-reload enabled.

### clean
```bash
make clean
```
Remove generated files:
- `fake_users.csv`
- `model_rf.pkl`
- `__pycache__` directories
- `.pytest_cache` directories

### clean-all
```bash
make clean-all
```
Remove all generated files including the virtual environment.

### quick-setup
```bash
make quick-setup
```
Quick setup assuming Python is already installed:
1. Install dependencies
2. Generate data
3. Train model

### verify
```bash
make verify
```
Verify installation status:
- Check if dependencies are installed
- Check if model file exists
- Check if data file exists

### info
```bash
make info
```
Show project information:
- Operating system
- Python version
- Working directory
- File status (model, data, venv)

### lint
```bash
make lint
```
Run flake8 linter (if installed).

### format
```bash
make format
```
Format code with black (if installed).

### all
```bash
make all
```
Complete setup and testing workflow:
1. Setup virtual environment
2. Install dependencies
3. Generate data
4. Train model
5. Run tests

## Typical Workflows

### First Time Setup
```bash
# Check your environment
make check-env

# Quick setup (install, data, train)
make quick-setup

# Verify everything is set up
make verify

# Run tests
make test
```

### Daily Development
```bash
# Start development server
make dev

# In another terminal: run tests
make test
```

### Clean and Rebuild
```bash
# Clean generated files
make clean

# Regenerate everything
make data
make train

# Verify
make test
```

### Complete Reset
```bash
# Clean everything including venv
make clean-all

# Start fresh
make quick-setup
```

## Platform-Specific Notes

### Windows
- Uses `python` and `pip` commands
- Uses `del` and `rmdir` for file operations
- Virtual environment activation: `venv\Scripts\activate.bat`

### macOS/Linux
- Uses `python3` and `pip3` commands
- Uses `rm` for file operations
- Virtual environment activation: `source venv/bin/activate`

## Troubleshooting

### "make: command not found"
**Windows:** Install make using Chocolatey, Scoop, or Git Bash  
**macOS:** Install Xcode Command Line Tools  
**Linux:** Install build-essential package

### "Python not found"
Make sure Python 3.8+ is installed and in your PATH.

Check with:
```bash
python --version  # Windows
python3 --version # macOS/Linux
```

### Tests failing
1. Make sure model is trained: `make train`
2. Make sure dependencies are installed: `make install`
3. Verify setup: `make verify`

### Port already in use
If port 8000 is in use, modify the `run` target in Makefile or use:
```bash
python service.py --port 8001
```

## Environment Variables

The Makefile respects the `MODEL_PATH` environment variable:

```bash
# Windows PowerShell
$env:MODEL_PATH="custom_model.pkl"
make run

# Windows CMD
set MODEL_PATH=custom_model.pkl
make run

# macOS/Linux
export MODEL_PATH=custom_model.pkl
make run
```

## Customization

You can customize the Makefile by editing these variables:

```makefile
MODEL_FILE := model_rf.pkl          # Model filename
DATA_FILE := fake_users.csv         # Data filename
TEST_SCRIPT := test_fraud_api.py    # Test script
VENV_DIR := venv                    # Virtual environment directory
```

## Integration with CI/CD

The Makefile can be used in CI/CD pipelines:

### GitHub Actions Example
```yaml
name: CI

on: [push, pull_request]

jobs:
  test:
    runs-on: ${{ matrix.os }}
    strategy:
      matrix:
        os: [ubuntu-latest, windows-latest, macos-latest]
    
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.12'
      - name: Setup and test
        run: |
          make quick-setup
          make test
```

## Performance Tips

1. **Use `quick-setup`** instead of `all` if you don't need a virtual environment
2. **Run `make test`** frequently during development
3. **Use `make dev`** for auto-reload during development
4. **Clean regularly** with `make clean` to remove stale files

## Summary

| Command | Description | When to Use |
|---------|-------------|-------------|
| `make help` | Show help | First time using Makefile |
| `make quick-setup` | Install, data, train | Initial setup |
| `make test` | Run tests | After changes |
| `make run` | Start service | Production mode |
| `make dev` | Start with auto-reload | Development |
| `make clean` | Remove generated files | Rebuild from scratch |
| `make verify` | Check installation | Troubleshooting |
| `make info` | Show project info | Check status |

## Support

For issues or questions:
1. Run `make check-env` to verify your environment
2. Run `make verify` to check installation
3. Run `make info` to see current status

