# Spec — Backend Services & Interfaces (spec-backend)

Surfaces: CLI entrypoints, the storage/settings API, packaging.

## 1. Entry points (the multi-generation reality)

| Entrypoint | State | Notes |
|---|---|---|
| `python main.py` | ⚠️ broken import (`ui.main_window` absent) | roadmap §1.3 |
| `python project_tracker.py` | runnable | legacy self-contained app |
| `python project_tracker_enhanced.py` | runnable | richest variant; tests target it |
| `python project_tracker_final.py` | runnable | final-iteration variant |
| `python project_tracker_complete.py` / `_complete_integrated.py` | runnable | other variants |

All create a `QApplication`, set app/organization metadata, disable
quit-on-last-window-closed (tray), honor `start_minimized`, and enable
high-DPI attributes where available.

## 2. Storage API (library surface, `core/storage.py::DataStore`)

```python
store = DataStore(filename="projects_data.json")
store.load_projects() -> list[Project]
store.save_projects(projects, debounce=True)
store.get_version_history() -> list[dict]
store.restore_version(filename) -> bool
# CSV/JSON export helpers
```

## 3. Settings API (`core/settings.py::SettingsManager`)

```python
mgr = SettingsManager()
mgr.get(key) / mgr.set(key, value)   # defaults-backed, validated
```

~40 default keys across appearance/progress/sorting/HUD/system/notifications
([spec-data.md](spec-data.md) §7).

## 4. Models API (`core/models.py`)

Project/SubTask/TimeEntry/Note/Tag — full contracts in
[spec-engine.md](spec-engine.md) §1–2. All models are UI-independent and
unit-testable ([roadmap.md](roadmap.md) §1.4).

## 5. Packaging

| Script | Platform | Tool |
|---|---|---|
| `build.bat` | Windows | PyInstaller (`project_tracker.spec`) |
| `build.sh` | Linux/macOS | PyInstaller |
| `run_tests.sh` / `run_tests.bat` | both | unittest suite runner (installs PySide6 if missing) |

`project_tracker.spec` is the PyInstaller spec for the packaged EXE. **Build
outputs must not be committed** ([roadmap.md](roadmap.md) §1.1 — currently
they are).

## 6. Security scanning

`.bandit` config ships with the repo: excludes tests/build/dist, MEDIUM
confidence/severity. Roadmap §2.2 wires `bandit -c .bandit -r .` into CI.

## 7. Settings persistence mechanics

QSettings (PySide6) stores per-OS: Windows registry (`HKCU\Software\…`),
Linux/macOS ini files — keyed by the app/organization names set in `main.py`
("Project Tracker" / "ProjectTracker" / "projecttracker.app").

## 8. Configuration surface

| Knob | Where |
|---|---|
| Store filename | `DataStore(filename=…)` |
| Data location | `~/.project_tracker/` (constant) |
| Debounce interval | `DataStore` constant usage (2 s) |
| Backup retention | `MAX_BACKUPS = 10` |
| Input size limits | `Project.MAX_*` constants |
| UI options | SettingsManager defaults |

## 9. Observability

`print()`-based operational messages (✓/✗ prefixed) from the storage layer —
visible in console runs. The logger module pattern isn't applied in `core/`
(a candidate); bandit covers security linting.
