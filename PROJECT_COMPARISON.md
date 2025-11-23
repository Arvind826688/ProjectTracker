# Project Comparison: Electron vs Python/PyQt6

## Architecture Overview

### Electron Version (master branch)
**Technology Stack:**
- Node.js + Electron
- JavaScript (ES6+)
- HTML5 + CSS3
- IPC for process communication

**Pros:**
- Web technologies (familiar to web developers)
- Rich ecosystem (npm packages)
- Cross-platform by default
- Hot reload during development
- Web-based UI rendering

**Cons:**
- Large bundle size (~150-200 MB)
- Higher memory usage (~150-300 MB)
- Requires Node.js runtime
- Slower startup time
- Chromium-based rendering overhead

### Python/PyQt6 Version (python-cpp-port branch)
**Technology Stack:**
- Python 3.10+
- PyQt6 (Qt 6 framework)
- QSS (Qt Style Sheets)
- Native Qt widgets

**Pros:**
- Smaller bundle size (~50-80 MB)
- Lower memory usage (~50-100 MB)
- Faster startup time
- Native widget rendering
- Better performance
- No Node.js dependency
- Python ecosystem access
- Optional C++ extensions for critical paths

**Cons:**
- PyQt6 licensing (GPL or commercial)
- Smaller UI component ecosystem
- Learning curve for Qt framework

## Performance Comparison

| Metric | Electron | PyQt6 |
|--------|----------|-------|
| Bundle Size | ~180 MB | ~60 MB |
| RAM Usage | ~200 MB | ~80 MB |
| Startup Time | ~2-3s | ~0.5-1s |
| CPU (Idle) | 1-2% | <0.5% |
| CPU (Active) | 3-5% | 1-2% |

## Feature Parity

Both versions implement:
- ✅ Project management (CRUD operations)
- ✅ Progress tracking with customizable steps
- ✅ Smart categorization (Upcoming/Active/Completed)
- ✅ 5 active project limit
- ✅ System tray integration
- ✅ Always-on-top overlay
- ✅ Dark/Light themes
- ✅ Glassmorphism UI
- ✅ Keyboard shortcuts
- ✅ Data backup/restore
- ✅ CSV export
- ✅ Search functionality
- ✅ Celebration animations
- ✅ Auto-save

## When to Use Which Version

### Use Electron Version If:
- You're a web developer
- You need web-based UI components
- Bundle size is not a concern
- You want easier UI customization
- You need npm ecosystem packages

### Use PyQt6 Version If:
- You want better performance
- Smaller bundle size matters
- You prefer Python
- You need native look and feel
- You're building for resource-constrained devices
- You want to add C++ performance extensions

## Migration Path

Both versions use the same data format (JSON), making it easy to switch between them.
Simply copy the `data/` directory between installations.

## Development

### Electron:
```bash
npm install
npm run dev
```

### PyQt6:
```bash
pip install -r requirements.txt
python main.py
```

## Building

### Electron:
```bash
npm run build:win  # or build:mac, build:linux
```

### PyQt6:
```bash
python build.py
```
