# Play Listing — Hands-on Scenarios

Guided, self-verifying scenarios for ProjectTracker. Each play: goal,
steps, expected outcome. (No automated tests run in CI yet — Plays 2, 4, and
5 are the consolidation-era test targets; the data-layer plays work against
`core/` directly, which is the canonical package.)

## Play 1 — Run the app (the honest version)

- **Goal:** start a runnable generation.
- **Steps:** `pip install PySide6` → `python project_tracker_enhanced.py`
  (the richest runnable variant).
- **Expected:** the PySide6 window opens with the project UI. (`python
  main.py` fails — known broken import, roadmap §1.3.)
- **Covers:** [plan.md](plan.md) §3 status table.

## Play 2 — Create + progress a project (data layer)

- **Goal:** the canonical model contract without the GUI.
- **Steps:**
  ```python
  from core.models import Project
  p = Project("Learn Qt")
  p.update_progress(50)
  p.update_progress(100)
  assert p.completed_at is not None
  assert len(p.progress_history) == 2
  ```
- **Expected:** clamping, history, and auto-completion behave per
  [spec-engine.md](spec-engine.md) §2.
- **Roadmap tie-in:** the first consolidated tests ([roadmap.md](roadmap.md) §1.4).

## Play 3 — Storage safety pipeline

- **Goal:** atomicity + versioning + recovery.
- **Steps:** `DataStore()` in a temp HOME → save → corrupt the JSON → load.
- **Expected:** corrupt load prints the error and restores from
  `history/version_*.json` — nothing silently lost
  ([spec-data.md](spec-data.md) §5).
- **Mechanics:** the v2.0 write pipeline (debounce → snapshot → tmp →
  replace).

## Play 4 — Restore with pre-restore backup

- **Goal:** rollback semantics.
- **Steps:** make several progress states (each save snapshots) →
  `restore_version(older)`.
- **Expected:** the live store rolls back AND `backups/before_restore_*.json`
  preserves the pre-restore state for a second rollback.
- **Contract:** [spec-data.md](spec-data.md) §6.

## Play 5 — Sub-task auto-progress

- **Goal:** derived progress.
- **Steps:** create a project, add 2 sub-tasks, toggle 1, call
  `calculate_progress_from_subtasks()`.
- **Expected:** progress = 50 with a history note "Auto-calculated from
  sub-tasks".

## Play 6 — Validation rails

- **Goal:** the model boundary.
- **Steps:** `Project("")`, `Project("x"*201)`, `SubTask(" ")`-equivalent
  path, `update_progress(-10)` / `(150)`.
- **Expected:** `ValueError` on bad names/dimensions; progress clamps to
  0/100.

## Play 7 — Settings defaults

- **Goal:** SettingsManager contract.
- **Steps:** `SettingsManager().get('theme')` (etc.) on a clean QSettings
  store.
- **Expected:** the documented defaults dict answers
  ([spec-data.md](spec-data.md) §7).

## Play 8 — Corrupt-file recovery (GUI-era survivability)

- **Goal:** the automatic recovery UX (print-level).
- **Steps:** corrupt `~/.project_tracker/projects_data.json` → launch a
  variant.
- **Expected:** console shows the decode error + restore message; the app
  starts with the restored snapshot.

## Play 9 — Build without committing artifacts

- **Goal:** the packaging discipline.
- **Steps:** `build.sh` (or `.bat`) → confirm `dist/` exists → **do not
  commit it** (roadmap §1.1 removes the committed copies and gitignores the
  dirs).
- **Expected:** a runnable bundle; the repo stays clean.

## Play 10 — Contributor onboarding path

- **Goal:** clone → green (when CI lands) → first change.
- **Steps:**
  1. Plays 1–2. 2. Read [plan.md](plan.md) §3 (variants vs `core/`).
  3. Take a [roadmap.md](roadmap.md) §1 consolidation item (highest value:
   artifacts removal needs only git + review).
  4. Follow [commits.md](commits.md); data-layer changes run bandit + tests
     once §2.2 lands.
- **Exit:** CI green on your branch (bandit + tests per [spec-ci.md](spec-ci.md)).