#!/bin/bash
# Quick setup and run script

set -e

echo "=== Agent Identity Benchmark Setup ==="

# Check Python
python3 --version || { echo "Python 3 required"; exit 1; }

# Install deps
echo "Installing dependencies..."
pip3 install -r requirements.txt

# Check config
if grep -q "REPLACE_WITH_YOUR_KEY" config.yaml; then
    echo "⚠️  Please edit config.yaml and add your OpenRouter API key!"
    exit 1
fi

# Create results dir
mkdir -p results

# Run
echo "Running benchmark..."
python3 runner.py --config config.yaml --scenarios scenarios.yaml --output results/

echo "✅ Done. Check results/ directory."
