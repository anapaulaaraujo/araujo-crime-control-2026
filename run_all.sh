#!/usr/bin/env bash
# run_all.sh — Reproduce all results in Araujo & Cabral Seixas Costa (2026).
#
# Runs the Brazilian seven-phase sensitivity analysis followed by the
# cross-country generalization test in the United States and Colombia.
# Approximate runtime: 5 to 8 minutes on a standard laptop.

set -e  # exit on error

echo "================================================================"
echo "  Araujo Model (2026): Full reproduction"
echo "================================================================"

# Check Python version
PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
echo "  Python version: $PYTHON_VERSION"
echo ""

# Step 1/4: Brazilian seven-phase analysis
echo "  Step 1/4: Brazilian seven-phase sensitivity analysis..."
cd src
python3 run_analysis.py
cd ..
echo "    done."
echo ""

# Step 2/4: Brazilian figures (1 to 6)
echo "  Step 2/4: generating Brazilian figures (1 to 6)..."
cd src
python3 generate_figures.py
cd ..
echo "    done."
echo ""

# Step 3/4: Cross-country generalization (US + Colombia)
echo "  Step 3/4: cross-country generalization test (US + Colombia)..."
cd src
python3 run_analysis_international.py
cd ..
echo "    done."
echo ""

# Step 4/4: Cross-country figures (7 to 9)
echo "  Step 4/4: generating cross-country figures (7 to 9)..."
cd src
python3 generate_figures_international.py
cd ..
echo "    done."
echo ""

echo "================================================================"
echo "  Reproduction complete."
echo ""
echo "  Outputs:"
echo "    results/   ->  CSV files (Brazil + US + Colombia)"
echo "    figures/   ->  PNG and PDF figures for the paper (1 through 9)"
echo "================================================================"
