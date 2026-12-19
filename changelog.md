# Changelog

All notable changes to this project are documented in this file.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased] — consolidation planned

Documented in [roadmap.md](roadmap.md) §1–2; **no code changed** during the
documentation restoration. Summary of the planned items:

- Remove committed PyInstaller artifacts (`build/`, `dist/` — ~47 MB).
- Consolidate the five single-file app variants into one UI generation.
- Fix `main.py`'s import of the nonexistent `ui.main_window`.
- Re-point `tests/test_complete_integration.py` at the canonical `core/`
  package.
- Add LICENSE; add CI (bandit + tests); reconcile `requirements.txt`.

## [3.0.0] — 2026-12-18 (initial implementation, as committed)

### Added — data layer (`core/`, canonical)
- `models.py`: `Project` (validation, progress clamping + full
  `ProgressHistoryEntry` history, auto-completion at 100%, sub-task-derived
  progress, time totals, dependencies, recurrence fields, template fields,
  `MAX_ACTIVE_PROJECTS = 5`), `SubTask` (priority/toggle/timestamps),
  `TimeEntry`, `Note`, `Tag`, `ProgressHistoryEntry`, `ProjectStatus`/
  `RecurringPattern` enums.
- `storage.py`: `DataStore` v2.0 — atomic writes (tmp + replace), debounced
  autosave (2 s, threading.Timer + lock), version history (10 backups),
  restore with pre-restore backup, corrupt-data recovery from backups,
  metadata aggregation, CSV/JSON export.
- `settings.py`: `SettingsManager` over QSettings — defaults + validation
  covering appearance (theme, glassmorphism, animations), progress behavior,
  sorting/filtering, HUD overlay, tray/startup, notifications, backup.

### Added — UI modules (as committed)
- `command_palette.py`, `keyboard_shortcuts.py`, `focus_mode.py`,
  `drag_drop_reordering.py`, `context_menus.py`, `hud_overlay.py` (+ `ui/`
  variants), `enhanced_notifications.py`, `ui/notifications.py`,
  `glassmorphism_effects.py`, `skeleton_loading.py`, `statistics_dashboard.py`,
  `heatmap_calendar.py`, `progress_analytics.py`, `charts_integration.py`,
  `project_templates.py`, `profile_manager.py`, `onboarding_tutorial.py`,
  `rich_text_editor.py`, `system_tray_manager.py`, `ui/system_tray.py`,
  `ui/project_card.py`.
- Single-file app variants: `project_tracker.py`,
  `project_tracker_enhanced.py`, `project_tracker_complete.py`,
  `project_tracker_final.py`, `project_tracker_complete_integrated.py`.
- `main.py` entrypoint (**broken import** — references `ui.main_window`,
  absent from the tree).
- Tests: `tests/test_complete_integration.py` (unittest, imports the legacy
  variants).
- Packaging: `build.bat`, `build.sh`, `project_tracker.spec`,
  `requirements.txt`, `requirements-prod.txt`, `run_tests.sh/bat`.
- Security: `.bandit` configuration (MEDIUM/MEDIUM).
- Community files: PR template, dependabot config, SECURITY/CONTRIBUTING
  guides, multiple status/integration docs.
- Committed build artifacts (`build/`, `dist/ProjectTracker.exe`) — flagged
  for removal ([roadmap.md](roadmap.md) §1.1).
- Stray runtime data: `all_projects.json`.

[3.0.0]: https://github.com/Arvind826688/ProjectTracker/releases/tag/v3.0.0
