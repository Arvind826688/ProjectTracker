# Spec — Getting Started (spec-start)

Running the app honestly (it has a known broken entrypoint), then the data
locations, then contributing.

## 1. Prerequisites

| Requirement | Version | Notes |
|---|---|---|
| Python | 3.8+ | per README |
| PySide6 | ≥6.2 | `pip install PySide6` |
| Optional | pandas, matplotlib, markdown | used by charts/statistics modules (commented out in requirements) |
| OS | Windows/Linux/macOS | PySide6 is cross-platform; packaging scripts cover Windows + Linux/macOS |

## 2. The honest running instructions

**`python main.py` currently fails** — it imports `ui.main_window`, which is
not in the tree ([roadmap.md](roadmap.md) §1.3 fixes this). Until the
consolidation lands, the runnable generations are the single-file variants:

```bash
python project_tracker.py                    # self-contained older app
python project_tracker_enhanced.py           # richest variant (tests target this)
python project_tracker_final.py              # final-iteration variant
```

Each is a complete PySide6 application. `core/` is the canonical data layer
shared as the consolidation target ([plan.md](plan.md) §3).

## 3. Data locations

| Path | Contents |
|---|---|
| `~/.project_tracker/projects_data.json` | projects (DataStore v2.0) |
| `~/.project_tracker/history/version_*.json` | version history (10 kept) |
| `~/.project_tracker/backups/` | pre-restore backups |
| QSettings store | SettingsManager values (registry/ini per OS) |

## 4. Data safety (already built in)

- Saves are **atomic** (tmp + replace) and **debounced** (2 s after last
  change).
- Every save snapshots the previous file into `history/` (10 kept).
- Corrupt data on load triggers **restore from the latest backup**.
- `restore_version(filename)` rollbacks with a pre-restore backup.

## 5. Run the tests

```bash
bash run_tests.sh      # installs PySide6 if missing, runs tests/test_complete_integration.py
# or directly:
python -m unittest tests.test_complete_integration -v
```

The suite (unittest) covers the legacy variants' models/storage/settings —
roadmap §1.4 re-targets it at `core/`.

## 6. Build an executable

```bash
build.bat     # Windows
build.sh      # Linux/macOS
```

PyInstaller (`project_tracker.spec`) — **do not commit the `build/`/`dist/`
outputs** (that's roadmap §1.1; they're currently in the tree).

## 7. Security scanning

```bash
pip install bandit
bandit -c .bandit -r .
```

The `.bandit` config (MEDIUM confidence/severity, excludes tests/build/dist)
ships with the repo — roadmap §2.2 wires it into CI.

## 8. Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: ui` on `python main.py` | known broken import (roadmap §1.3) | run a single-file variant until consolidation |
| `ERROR: PySide6 not installed` | deps missing | `pip install PySide6` |
| "Loading data from version X" | storage version mismatch (v1 data vs v2.0 store) | informational; data still loads |
| Data "disappeared" | corrupt file auto-restored from a backup | check `history/` and `backups/` — nothing is silently lost |
| Large repo clone | committed build artifacts | roadmap §1.1 removes them |

## 9. Contributor quick-path

1. Read [plan.md](plan.md) §3 (architecture status) — the five variants are
   legacy; `core/` is canonical.
2. Take a [roadmap.md](roadmap.md) §1 consolidation item (highest value) or
   §3 features.
3. Follow [commits.md](commits.md); data-layer changes need tests
   ([spec-ci.md](spec-ci.md) §5).
4. Security-sensitive changes: run bandit locally (§7).
