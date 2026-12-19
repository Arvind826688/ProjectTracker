# Glossary

Terms as used in this project's documentation.

## Domain (canonical `core/`)

**Project** — the aggregate root: validated name/description, progress +
history, category, tags, deadlines, dependency ids, recurrence fields,
template fields, sub-tasks/time/notes.

**Progress history** — `ProgressHistoryEntry` audit trail
(timestamp/old/new/note) appended on every progress change.

**SubTask** — a togglable item with priority (0 normal / 1 high / 2
critical) and completion timestamps.

**TimeEntry / Note / Tag** — supporting records inside a project.

**ProjectStatus / RecurringPattern** — status and recurrence enums.

**MAX_ACTIVE_PROJECTS** — the 5-active-project class constant (focus
guard).

**Progress auto-calculate** — derived progress from completed sub-tasks.

## Storage

**DataStore** — `core/storage.py`'s persistence engine (v2.0 envelope).

**Atomic write** — tmp file + `Path.replace` so no torn writes can occur.

**Debounced save** — 2 s quiet-period autosave via `threading.Timer`.

**Version history** — pre-save snapshots in `history/version_*.json`
(10 kept) enabling rollback.

**Pre-restore backup** — `backups/before_restore_*.json` created before a
restore overwrites the live store.

**Corrupt-data recovery** — automatic restore from the latest version
snapshot when the live JSON fails to parse.

**SettingsManager** — QSettings-backed config with defaults + validation.

**Store envelope** — `{version, last_saved, projects[], metadata{}}`.

## Legacy & consolidation

**Single-file variants** — `project_tracker.py` and siblings: self-contained
older app generations (one per iteration), non-canonical.

**Legacy storage** — the variants' own simpler persistence (superseded).

**Canonical package** — `core/` (models/storage/settings), the
consolidation target.

**Consolidation** — roadmap §1: one UI generation, fixed `main.py`,
re-pointed tests, artifacts removed.

**Build artifacts** — committed `build/`/`dist/` PyInstaller outputs
(~47 MB); scheduled for removal.

**Stray data** — `all_projects.json` runtime export in the root.

## UI modules

**Command palette** — fuzzy launcher for actions.

**Focus mode** — distraction-free single-project view.

**HUD overlay** — always-on-top progress display (opacity/position/
click-through).

**Heatmap calendar / statistics dashboard / progress analytics / charts
integration** — the analytics surfaces.

**Glassmorphism** — acrylic-style visual effect toggle.

**Skeleton loading** — placeholder loading UI.

**Onboarding tutorial / profile manager / project templates** — workflow
aids.

## Process

**Bandit** — Python security linter; `.bandit` config (MEDIUM/MEDIUM).

**PyInstaller** — the bundler behind `build.bat`/`build.sh`/`.spec`.

**QSettings** — Qt's per-OS settings store.

**ADR** — architecture decision record ([decisions.md](decisions.md)).