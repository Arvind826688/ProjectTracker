# Spec — Delivery (spec-delivery)

Packaging, PyInstaller, release process.

## 1. Packaging shape

| Aspect | Value |
|---|---|
| Distribution | source repository (clone & run) |
| Entry points | `main.py` (⚠️ broken import), legacy single-file variants |
| Packaging | PyInstaller via `project_tracker.spec` + `build.bat`/`build.sh` |
| Dependencies | `requirements.txt` (PySide6≥6.2; optional pandas/matplotlib/markdown commented), `requirements-prod.txt` |
| Python | 3.8+ |

## 2. PyInstaller flow

```bash
build.bat     # Windows
build.sh      # Linux/macOS
```

- `project_tracker.spec` defines the bundle; outputs land in `build/` and
  `dist/`.
- **Discipline:** outputs are not sources — [roadmap.md](roadmap.md) §1.1
  removes the currently committed ones and gitignores the dirs. Attach
  binaries to GitHub Releases instead.

## 3. Environment & secrets

No secrets, no network calls, no env vars required. All data under
`~/.project_tracker/`; settings via QSettings.

## 4. Deployment patterns

| Pattern | Fit |
|---|---|
| Laptop CLI (primary) | clone + pip install PySide6 + run a variant |
| PyInstaller EXE | `dist/ProjectTracker.exe` for no-Python machines |
| CI | planned (bandit + tests; no GUI display needed for core tests) — [spec-ci.md](spec-ci.md) |

## 5. Release process (checklist — proposed to start)

1. CI green (bandit + consolidated tests).
2. [changelog.md](changelog.md) updated with date + compare link.
3. PyInstaller build **locally**; attach the EXE to a GitHub release tagged
   `vX.Y.Z` — never commit `build/`/`dist/`.
4. Docs cross-links intact.

## 6. Versioning note

The repo's own docs claim "v3.0" in places (run_tests banner, FINAL_STATUS)
while no tags exist. The changelog adopts **v3.0.0 as the baseline tag name**
for the committed state (matching the app's self-description), with SemVer
governing from there — recorded in [decisions.md](decisions.md) ADR-PT-4.

## 7. Compatibility

- Python 3.8+ (README); PySide6 ≥6.2 (requirements).
- Optional deps (pandas/matplotlib/markdown) required by
  charts/statistics/rich-text modules when those surfaces are used — the
  declared-vs-imported gap is roadmap §2.3.

## 8. Artifacts inventory

| Artifact | Location |
|---|---|
| Canonical data layer | `core/` |
| UI modules | root + `ui/` |
| Legacy variants | 5 single-file apps |
| Tests | `tests/test_complete_integration.py` |
| Packaging | `build.bat`, `build.sh`, `project_tracker.spec` |
| Security config | `.bandit` |
| Committed artifacts | `build/`, `dist/` (to be removed) |
| Docs | this 22-file system + the pre-existing guides |

## 9. Rollback

Data rollback is built-in (version history/restore — [spec-data.md](spec-data.md)
§6). Code rollback = checkout an earlier commit.
