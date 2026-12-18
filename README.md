# Project Tracker

A desktop project management and productivity analytics application built with Python and PySide6 (Qt for Python).

**Status:** Available (PySide6 desktop application with PyInstaller build scripts)

## Key Capabilities (Verified in Source)

- **Core Project Management** (`core/models.py`, `core/storage.py`, `core/settings.py`): Project models, JSON persistence, and settings management.
- **Productivity & Focus Tools** (`command_palette.py`, `focus_mode.py`, `keyboard_shortcuts.py`, `drag_drop_reordering.py`, `context_menus.py`): Command palette, focus mode, keyboard shortcuts, and drag-and-drop reordering.
- **Analytics & Visualization** (`progress_analytics.py`, `charts_integration.py`, `heatmap_calendar.py`): Progress analytics, charts, and heatmap calendar.
- **UI & System Integration** (`glassmorphism_effects.py`, `hud_overlay.py`, `enhanced_notifications.py`, `profile_manager.py`, `onboarding_tutorial.py`): Glassmorphism styling, HUD overlay, notifications, and onboarding.

## Architecture

```mermaid
flowchart TD
    Main["main.py (QApplication)"] --> UI["Main Window & Modules (CommandPalette, FocusMode, HUD, Heatmap)"]
    UI --> Core["core/ (models.py, storage.py, settings.py)"]
    UI --> Analytics["progress_analytics.py & charts_integration.py"]
```

## Documentation

- [BUILD_GUIDE.md](BUILD_GUIDE.md)
- [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)
- [INTEGRATION_GUIDE.md](INTEGRATION_GUIDE.md)
- [PRODUCTION_STATUS.md](PRODUCTION_STATUS.md)

## Quick Start

```bash
pip install PySide6
python main.py
```

### Build Executable
Use `build.bat` (Windows) or `build.sh` (Linux/macOS).

## Tech Stack
- Python 3.8+, PySide6 (Qt for Python), PyInstaller (`build.bat`, `build.sh`).

## License
No license file is currently present in this repository.