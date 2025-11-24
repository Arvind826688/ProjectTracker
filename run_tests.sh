#!/bin/bash
# Project Tracker - Test Runner
# Runs comprehensive test suite and generates report

echo "=========================================="
echo "  Project Tracker v3.0 - Test Suite"
echo "=========================================="
echo ""

# Check Python version
echo "Checking Python version..."
python3 --version || python --version
echo ""

# Check dependencies
echo "Checking dependencies..."
if python3 -c "import PySide6" 2>/dev/null || python -c "import PySide6" 2>/dev/null; then
    echo "✅ PySide6 installed"
else
    echo "❌ PySide6 not found. Installing..."
    pip install PySide6
fi
echo ""

# Run tests
echo "Running test suite..."
echo "=========================================="
echo ""

if [ -f "tests/test_complete_integration.py" ]; then
    python3 tests/test_complete_integration.py || python tests/test_complete_integration.py
else
    echo "❌ Test file not found: tests/test_complete_integration.py"
    exit 1
fi

echo ""
echo "=========================================="
echo "  Test execution complete!"
echo "=========================================="
