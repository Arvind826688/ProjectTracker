# ProjectTracker — Project Plan

**ProjectTracker** — a desktop project management and productivity analytics
application built with Python and PySide6 (Qt for Python).

> Status: **Implemented, in consolidation** — the `core/` package (models,
> storage, settings) is clean and production-shaped; the repo also carries
> five near-duplicate single-file variants, committed build artifacts, and a
> broken `main.py` import. This plan states the honest architecture status
> and the consolidation path ([roadmap.md](roadmap.md) §1). See
> [decisions.md](decisions.md) and [commits.md](commits.md).

---

## 1. Objectives

1. **Manage projects on the desktop**: projects with progress, deadlines,
   categories, tags, sub-tasks, time tracking, and notes — offline, private,
   fast.
2. **Analytics that motivate**: progress analytics, charts, heatmap calendar,
   statistics dashboard.
3. **Stay out of the way**: command palette, keyboard shortcuts, focus mode,
   HUD overlay, system tray, drag-and-drop.

## 2. Scope

### In scope
- `core/` — the canonical package: `models.py` (Project, SubTask, TimeEntry,
  Note, Tag, progress history, validation), `storage.py` (DataStore with
  atomic writes, debounced saves, version history, backups, CSV/JSON export),
  `settings.py` (SettingsManager over QSettings with defaults/validation).
- UI modules: command palette, focus mode, keyboard shortcuts, drag-drop
  reordering, context menus, HUD overlay, notifications, project cards,
  glassmorphism effects, skeleton loading, statistics dashboard, heatmap
  calendar, onboarding, profiles, templates, rich-text editor, system tray.
- PyInstaller packaging (`build.bat`/`build.sh`, `.spec`).

### Out of scope (explicitly)
- **Cloud sync / multi-user** — local desktop app.
- **Mobile clients.**
- **Plugin system** (module structure invites one; not designed).
- **Migration of the legacy single-file variants** beyond the consolidation
  plan ([roadmap.md](roadmap.md) §1).

## 3. Architecture status (honest assessment)

This repository contains **multiple generations of the app** side by side:

| Artifact | State | Role |
|---|---|---|
| `core/` package | ✅ Clean, production-shaped | Canonical data layer (models/storage/settings) |
| `main.py` | ⚠️ Broken import | Entrypoint references `ui.main_window`, which is **not in the tree** |
| `project_tracker.py` | Legacy single-file app (1,074 lines) | Self-contained older generation |
| `project_tracker_enhanced.py` | Legacy variant (80 KB) | Has its own Project/DataStore/SettingsManager |
| `project_tracker_complete.py` / `_final.py` / `_complete_integrated.py` | Legacy variants | Iterations of the same app |
| `tests/test_complete_integration.py` | Real test suite (551 lines, unittest) | Imports from `_enhanced`/`_final` variants |
| `build/`, `dist/` | ❌ Committed PyInstaller artifacts | ~47 MB of the repo (EXE, PYZ, TOCs) |

The plan ([roadmap.md](roadmap.md) §1) consolidates: keep `core/` as the data
layer, adopt one UI generation, fix `main.py`, and remove artifacts.

## 4. Functional requirements (as implemented in `core/` + canonical UI modules)

| # | Requirement | Status | Verified by |
|---|---|---|---|
| FR-1 | Project model with validation (name required, ≤200 chars; description ≤5000) | Implemented (traced) | `core/models.py::Project.__init__` |
| FR-2 | Progress updates clamped 0–100 with full history | Implemented (traced) | `Project.update_progress` |
| FR-3 | Auto-completion at 100% (completed_at set/cleared) | Implemented (traced) | same |
| FR-4 | Progress auto-calculation from sub-tasks | Implemented (traced) | `calculate_progress_from_subtasks` |
| FR-5 | Sub-tasks (priority, toggle, timestamps), time entries, notes, tags | Implemented (traced) | dataclasses in `core/models.py` |
| FR-6 | Dependencies between projects (id list) | Implemented (traced) | `Project.dependencies` |
| FR-7 | Recurring projects (pattern + interval) | Implemented (traced) | `Project.recurring_pattern` |
| FR-8 | Templates (`is_template`, category) | Implemented (traced) | `Project` template fields |
| FR-9 | Atomic writes + debounced autosave (2 s) | Implemented (traced) | `core/storage.py` |
| FR-10 | Version history (10 backups) + restore with pre-restore backup | Implemented (traced) | `DataStore._create_version_backup`, `restore_version` |
| FR-11 | Recovery from corrupt data via latest backup | Implemented (traced) | `_restore_from_latest_backup` |
| FR-12 | Settings over QSettings with defaults + validation | Implemented (traced) | `core/settings.py::SettingsManager` |
| FR-13 | CSV/JSON export | Implemented (traced) | `core/storage.py` exports |
| FR-14 | MAX_ACTIVE_PROJECTS = 5 constraint | Implemented (traced) | class constant |

## 5. Non-functional requirements

| # | Requirement | Approach |
|---|---|---|
| NFR-1 | Data safety | atomic writes (tmp + replace), version history, backup restore |
| NFR-2 | UI responsiveness | debounced saves (2 s), background-safe storage |
| NFR-3 | Security scanning | bandit config present (`.bandit`, MEDIUM/MEDIUM) |
| NFR-4 | Cross-platform packaging | PyInstaller via build.bat/build.sh |

## 6. Architecture at a glance

```mermaid
flowchart TD
    Main["main.py (QApplication)"] --> UI["Main Window & Modules (CommandPalette, FocusMode, HUD, Heatmap)"]
    UI --> Core["core/ (models.py, storage.py, settings.py)"]
    UI --> Analytics["progress_analytics.py & charts_integration.py"]
    Core --> Store[("~/.project_tracker/projects_data.json + history/ + backups/")]
```

Details: [spec-engine.md](spec-engine.md) (models & storage engine), [spec-backend.md](spec-backend.md)
(surfaces), [spec-data.md](spec-data.md) (persistence format).

## 7. Milestones

| Milestone | Status |
|---|---|
| M1 — `core/` package (models, storage, settings) | Implemented (traced) |
| M2 — UI modules (palette, focus, HUD, heatmap, notifications, tray, onboarding) | Implemented (traced) |
| M3 — Tests (`tests/test_complete_integration.py`, unittest) | Implemented (traced; imports legacy variants) |
| M4 — Packaging scripts + bandit config | Implemented (traced) |
| M5 — **Consolidation**: single UI generation, fix `main.py`, remove legacy variants | **Planned** — [roadmap.md](roadmap.md) §1 |
| M6 — **Artifact cleanup**: remove `build/`/`dist/` from git | **Planned** — [roadmap.md](roadmap.md) §1.4 |
| M7 — LICENSE | **Planned** — [roadmap.md](roadmap.md) §3 |
| M8 — CI (bandit + core tests, no GUI) | **Planned** — [roadmap.md](roadmap.md) §2 |

## 8. Risks & mitigations

| Risk | Mitigation |
|---|---|
| Five variants confuse contributors | docs name `core/` as canonical; consolidation is roadmap §1 |
| `main.py` broken import blocks running the app | roadmap §1.3 (point it at the consolidated UI) |
| 47 MB artifact bloat | roadmap §1.4 (git rm + gitignore + releases) |
| Storage corruption | `DataStore` already has backup-restore recovery (traced) |
| No LICENSE | roadmap §3 |
