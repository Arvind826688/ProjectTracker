# Python/PyQt6 Setup Guide

## Prerequisites

### System Requirements
- **Python**: 3.10 or higher
- **OS**: Windows 10+, macOS 10.15+, or Linux (Ubuntu 20.04+)
- **RAM**: Minimum 4 GB (8 GB recommended)
- **Disk Space**: 500 MB for installation

### Installing Python

#### Windows:
1. Download from [python.org](https://python.org)
2. Run installer and check "Add Python to PATH"
3. Verify: `python --version`

#### macOS:
```bash
# Using Homebrew
brew install python@3.10
```

#### Linux (Ubuntu/Debian):
```bash
sudo apt update
sudo apt install python3.10 python3.10-venv python3-pip
```

## Installation

### 1. Clone Repository
```bash
git clone https://github.com/venomunicorn/ProjectTracker.git
cd ProjectTracker
git checkout python-cpp-port
```

### 2. Create Virtual Environment (Recommended)
```bash
# Create venv
python -m venv venv

# Activate
# Windows:
venv\Scripts\activate

# macOS/Linux:
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Run Application
```bash
python main.py
```

## Troubleshooting

### Qt platform plugin error
**Error**: `Could not find the Qt platform plugin`

**Solution**:
```bash
# Windows
set QT_PLUGIN_PATH=%VIRTUAL_ENV%\Lib\site-packages\PyQt6\Qt6\plugins

# macOS/Linux
export QT_PLUGIN_PATH=$VIRTUAL_ENV/lib/python3.10/site-packages/PyQt6/Qt6/plugins
```

### Import errors
**Error**: `ModuleNotFoundError: No module named 'PyQt6'`

**Solution**:
```bash
pip install PyQt6 --force-reinstall
```

### Permission errors (Linux)
**Error**: Permission denied

**Solution**:
```bash
chmod +x main.py
```

## Building Executable

### Install PyInstaller
```bash
pip install pyinstaller
```

### Build
```bash
python build.py
```

The executable will be in `dist/` directory.

### Platform-Specific Notes

#### Windows:
- Executable: `dist/Disciplin.exe`
- May trigger Windows Defender (false positive)
- Add to exclusions if needed

#### macOS:
- App bundle: `dist/Disciplin.app`
- May need to allow in Security & Privacy settings
- Code signing recommended for distribution

#### Linux:
- Binary: `dist/Disciplin`
- Make executable: `chmod +x dist/Disciplin`
- May need to install system dependencies:
  ```bash
  sudo apt install libxcb-xinerama0 libxcb-cursor0
  ```

## Development Setup

### IDE Recommendations
1. **PyCharm** (Professional or Community)
2. **VS Code** with Python extension
3. **Spyder** (for scientific Python developers)

### Code Style
This project follows:
- PEP 8 style guide
- Black formatter (optional)
- Type hints where applicable

### Running Tests
```bash
# Install pytest
pip install pytest pytest-qt

# Run tests
pytest tests/
```

## Performance Optimization

### 1. Use PyPy (JIT Compiler)
```bash
pypy3 -m pip install -r requirements.txt
pypy3 main.py
```

### 2. Compile with Cython
For performance-critical modules:
```bash
pip install cython
# Compile specific modules
```

### 3. Add C++ Extensions
For maximum performance, critical paths can be implemented in C++:
- Data processing
- Complex calculations
- File I/O operations

## Next Steps

1. Customize the application
2. Add your own icons
3. Modify themes
4. Extend functionality
5. Build and distribute

## Support

For issues:
1. Check existing [GitHub Issues](https://github.com/venomunicorn/ProjectTracker/issues)
2. Review troubleshooting section
3. Create new issue with details

## Resources

- [PyQt6 Documentation](https://www.riverbankcomputing.com/static/Docs/PyQt6/)
- [Qt Documentation](https://doc.qt.io/)
- [Python Documentation](https://docs.python.org/3/)
