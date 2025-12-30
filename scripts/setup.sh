#!/bin/bash
#
# Eve 1 Development Setup Script
#
# This script sets up your local development environment.
# Run from the repo root: ./scripts/setup.sh
#

set -e  # Exit on error

echo "=== Eve 1 Setup ==="
echo ""

# Check Python version
PYTHON_VERSION=$(python3 --version 2>&1 | cut -d' ' -f2 | cut -d'.' -f1,2)
REQUIRED_VERSION="3.11"

if [ "$(printf '%s\n' "$REQUIRED_VERSION" "$PYTHON_VERSION" | sort -V | head -n1)" != "$REQUIRED_VERSION" ]; then
    echo "Error: Python 3.11+ required, found $PYTHON_VERSION"
    exit 1
fi
echo "✓ Python $PYTHON_VERSION"

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment exists"
fi

# Activate venv
source venv/bin/activate
echo "✓ Virtual environment activated"

# Upgrade pip
pip install --upgrade pip -q
echo "✓ pip upgraded"

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt -q
echo "✓ Dependencies installed"

# Copy example env if .env doesn't exist
if [ ! -f ".env" ]; then
    cp config/example.env .env
    echo "✓ Created .env from example (edit this file!)"
else
    echo "✓ .env already exists"
fi

# Initialize database
echo "Initializing database..."
python -m src.core.db init
echo "✓ Database initialized"

# Run tests (if they exist)
if [ -f "tests/test_signal.py" ]; then
    echo "Running tests..."
    python -m pytest tests/ -q
    echo "✓ Tests passed"
else
    echo "- No tests yet"
fi

echo ""
echo "=== Setup Complete ==="
echo ""
echo "Next steps:"
echo "1. Edit .env with your Discord/Telegram/Stripe credentials"
echo "2. Run: source venv/bin/activate"
echo "3. Run: python -m src.bot.main"
echo ""
