#!/bin/bash
# Project Tracker - Automated Build Script (Linux/macOS)
# This script builds a standalone executable using PyInstaller

set -e  # Exit on error

echo "==========================================================="
echo "  Project Tracker - Automated Build Script"
echo "==========================================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}Error: Python 3 is not installed${NC}"
    exit 1
fi

echo -e "${GREEN}✓${NC} Python found: $(python3 --version)"

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo -e "${RED}Error: pip3 is not installed${NC}"
    exit 1
fi

echo -e "${GREEN}✓${NC} pip found"

# Install dependencies
echo ""
echo -e "${YELLOW}Installing dependencies...${NC}"
pip3 install -q --upgrade pip
pip3 install -q -r requirements-prod.txt 2>/dev/null || pip3 install -q -r requirements.txt
pip3 install -q pyinstaller

echo -e "${GREEN}✓${NC} Dependencies installed"

# Clean previous builds
echo ""
echo -e "${YELLOW}Cleaning previous builds...${NC}"
rm -rf build/ dist/ *.spec

echo -e "${GREEN}✓${NC} Cleaned"

# Determine platform
PLATFORM=$(uname -s)
echo ""
echo "Building for platform: $PLATFORM"

# Build executable
echo ""
echo -e "${YELLOW}Building executable...${NC}"
echo "This may take a few minutes..."
echo ""

if [ "$PLATFORM" = "Darwin" ]; then
    # macOS build
    pyinstaller --clean --noconfirm \
        --onefile \
        --windowed \
        --name="ProjectTracker" \
        --icon=assets/icon.icns \
        --osx-bundle-identifier=com.venomunicorn.projecttracker \
        --add-data="focus_mode.py:." \
        --add-data="hud_overlay.py:." \
        --add-data="heatmap_calendar.py:." \
        --add-data="glassmorphism_effects.py:." \
        --add-data="profile_manager.py:." \
        --add-data="system_tray_manager.py:." \
        --hidden-import="PySide6.QtCore" \
        --hidden-import="PySide6.QtWidgets" \
        --hidden-import="PySide6.QtGui" \
        project_tracker_enhanced.py
else
    # Linux build
    pyinstaller --clean --noconfirm \
        --onefile \
        --name="ProjectTracker" \
        --add-data="focus_mode.py:." \
        --add-data="hud_overlay.py:." \
        --add-data="heatmap_calendar.py:." \
        --add-data="glassmorphism_effects.py:." \
        --add-data="profile_manager.py:." \
        --add-data="system_tray_manager.py:." \
        --hidden-import="PySide6.QtCore" \
        --hidden-import="PySide6.QtWidgets" \
        --hidden-import="PySide6.QtGui" \
        project_tracker_enhanced.py
fi

# Check if build succeeded
if [ -f "dist/ProjectTracker" ] || [ -d "dist/ProjectTracker.app" ]; then
    echo ""
    echo -e "${GREEN}===========================================================${NC}"
    echo -e "${GREEN}  BUILD SUCCESSFUL!${NC}"
    echo -e "${GREEN}===========================================================${NC}"
    echo ""
    
    if [ -d "dist/ProjectTracker.app" ]; then
        echo "Executable location: dist/ProjectTracker.app"
        echo "File size: $(du -h dist/ProjectTracker.app | cut -f1)"
        echo ""
        echo "To run: open dist/ProjectTracker.app"
    else
        echo "Executable location: dist/ProjectTracker"
        echo "File size: $(du -h dist/ProjectTracker | cut -f1)"
        echo ""
        echo "To run: ./dist/ProjectTracker"
        
        # Make executable
        chmod +x dist/ProjectTracker
    fi
    
    echo ""
    echo -e "${YELLOW}Optional next steps:${NC}"
    echo "  1. Test the executable"
    echo "  2. Create installer (see BUILD_GUIDE.md)"
    echo "  3. Distribute via GitHub Releases"
    echo ""
else
    echo ""
    echo -e "${RED}===========================================================${NC}"
    echo -e "${RED}  BUILD FAILED${NC}"
    echo -e "${RED}===========================================================${NC}"
    echo ""
    echo "Check the error messages above for details."
    echo ""
    exit 1
fi

# Cleanup temporary files
echo -e "${YELLOW}Cleaning up temporary files...${NC}"
rm -rf build/

echo -e "${GREEN}✓${NC} Done!"
echo ""