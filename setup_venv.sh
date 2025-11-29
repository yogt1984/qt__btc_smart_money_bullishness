#!/bin/bash
# Helper script to install python3-venv and setup the project

set -e

echo "╔════════════════════════════════════════════════════════════╗"
echo "║  BTC Smart Money Bullishness - Venv Setup Helper          ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

# Check if python3-venv is installed
if python3 -c "import ensurepip" 2>/dev/null; then
    echo "✓ python3-venv appears to be available"
    VENV_AVAILABLE=true
else
    echo "✗ python3-venv is not available"
    VENV_AVAILABLE=false
fi

# Check if the package is installed via apt
if dpkg -l | grep -q python3-venv; then
    echo "✓ python3-venv package is installed"
    PACKAGE_INSTALLED=true
else
    echo "✗ python3-venv package is not installed"
    PACKAGE_INSTALLED=false
fi

echo ""

if [ "$VENV_AVAILABLE" = "false" ] || [ "$PACKAGE_INSTALLED" = "false" ]; then
    echo "Installing python3-venv package..."
    echo ""
    echo "This requires sudo privileges. You'll be prompted for your password."
    echo ""
    
    sudo apt update
    sudo apt install -y python3-venv
    
    echo ""
    echo "✓ python3-venv installed successfully!"
    echo ""
fi

# Clean up any broken venv
if [ -d "qt__btc_smart_money_bullishness" ]; then
    echo "Cleaning up existing virtual environment..."
    rm -rf qt__btc_smart_money_bullishness
    echo "✓ Cleaned up"
    echo ""
fi

# Verify venv works
echo "Testing virtual environment creation..."
if python3 -m venv test_venv 2>&1 | grep -q "ensurepip"; then
    echo "✗ Still having issues with venv creation"
    rm -rf test_venv
    exit 1
else
    if [ -f "test_venv/bin/pip" ] || [ -f "test_venv/Scripts/pip.exe" ]; then
        echo "✓ Virtual environment creation works!"
        rm -rf test_venv
    else
        echo "✗ Virtual environment created but pip is missing"
        rm -rf test_venv
        exit 1
    fi
fi

echo ""
echo "╔════════════════════════════════════════════════════════════╗"
echo "║  Setup Complete! Now running make setup...                ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

# Run make setup
make setup

echo ""
echo "╔════════════════════════════════════════════════════════════╗"
echo "║  ✓✓✓ All Done! ✓✓✓                                        ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""
echo "You can now run:"
echo "  make run       - Start continuous indicator"
echo "  make notebook  - Launch Jupyter notebook"
echo "  make test      - Run tests"

