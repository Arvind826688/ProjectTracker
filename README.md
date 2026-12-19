# README — Project Tracker

A desktop project management and productivity analytics application built
with Python and PySide6 (Qt for Python).

![Python](https://img.shields.io/badge/python-3.8%2B-blue)
![Qt](https://img.shields.io/badge/Qt-PySide6-green)
![License](https://img.shields.io/badge/license-TODO-yellow)

**Status:** Implemented, in consolidation — the `core/` data layer is clean
and production-shaped; the repo also carries legacy single-file variants and
committed build artifacts. The architecture status and consolidation plan are
stated in [plan.md](plan.md) §3 and [roadmap.md](roadmap.md) §1.

## Key Capabilities (Verified in Source)

- **Core Project Management** (`core/models.py`, `core/storage.py`,
  `core/settings.py`): validated project models (progress history,
  sub-tasks, time entries, notes, tags, dependencies, recurrence, templates),
  JSON persistence with **atomic writes, debounced autosave, version history
  (10 backups), and corrupt-data recovery**, and QSettings-based
  configuration.
- **Productivity & Focus Tools**: command palette, focus mode, keyboard
  shortcuts, drag-and-drop reordering, context menus.
- **Analytics & Visualization**: progress analytics, charts integration,
  heatmap calendar, statistics dashboard.
- **UI & System Integration**: glassmorphism styling, HUD overlay,
  enhanced notifications, profile manager, onboarding tutorial, system tray,
  skeleton loading, rich text editor.

## Architecture

```mermaid
flowchart TD
    Main["main.py (QApplication)"] --> UI["Main Window & Modules (CommandPalette, FocusMode, HUD, Heatmap)"]
    UI --> Core["core/ (models.py, storage.py, settings.py)"]
    UI --> Analytics["progress_analytics.py & charts_integration.py"]
    Core --> Store[("~/.project_tracker/ (data + history/ + backups/)")]
```

## Documentation

| Document | Purpose |
|---|---|
| [plan.md](plan.md) | Objectives, scope, architecture status, milestones |
| [roadmap.md](roadmap.md) | Consolidation plan + future work |
| [changelog.md](changelog.md) | Version history (Keep a Changelog) |
| [spec-engine.md](spec-engine.md) | Models & storage engine |
| [spec-backend.md](spec-backend.md) | Surfaces, settings, packaging |
| [spec-data.md](spec-data.md) | Persistence format & backups |
| [spec-ux.md](spec-ux.md) | UI modules & interaction |
| [spec-delivery.md](spec-delivery.md) | Packaging & release process |
| [spec-ci.md](spec-ci.md) | CI plan (bandit + tests) |
| [spec-errors.md](spec-errors.md) | Error handling & recovery |
| [spec-i18n.md](spec-i18n.md) | Localization posture |
| [spec-visual.md](spec-visual.md) | Presentation standards |
| [spec-start.md](spec-start.md) | Getting-started guide |
| [security.md](security.md) | Threat model (local desktop app) |
| [privacy-policy.md](privacy-policy.md) | Data handling & privacy |
| [terms-of-service.md](terms-of-service.md) | Usage terms |
| [research-log.md](research-log.md) | Research sources & findings |
| [glossary.md](glossary.md) | Terminology |
| [decisions.md](decisions.md) | Architecture decision records |
| [commits.md](commits.md) | Commit conventions & history |
| [play-listing.md](play-listing.md) | Hands-on scenarios |

Existing guides: [BUILD_GUIDE.md](BUILD_GUIDE.md),
[DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md),
[INTEGRATION_GUIDE.md](INTEGRATION_GUIDE.md),
[PRODUCTION_STATUS.md](PRODUCTION_STATUS.md).

## Quick Start

```bash
pip install PySide6
python main.py        # NOTE: currently broken — see roadmap §1.3
```

### Build Executable
`build.bat` (Windows) or `build.sh` (Linux/macOS) via PyInstaller.

## Tech Stack
- Python 3.8+, PySide6 (Qt for Python), PyInstaller; optional pandas,
  matplotlib, markdown.

## License
No license file is currently present — adding one is roadmap §2.1. Until
then, all rights reserved by default despite public availability.
