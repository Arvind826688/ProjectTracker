# Commits — Convention & History

Commit conventions plus the verified development history grounding
[changelog.md](changelog.md).

## 1. Convention

Conventional Commits style: `type: imperative summary` (lowercase, no
trailing period, ≤72 chars). Types: `feat`, `fix`, `test`, `ci`, `docs`,
`chore`, `build`. Dependabot graph updates use their own style and are
recorded as-is.

## 2. Remote-first workflow note

Changes land via the GitHub Contents API (file-by-file commits). **This
repo's default branch is `master`** — pushes and any future CI must target
`master` ([research-log.md](research-log.md) R1).

## 3. Verified history

### v3 era — initial implementation (2026-12-18, as committed)
- `core/` package (models 420 L, storage 314 L, settings 418 L) — the
  canonical, production-shaped data layer.
- UI modules: command palette, focus mode, HUD (×2), notifications (×2),
  glassmorphism, skeleton loading, statistics/heatmap/analytics/charts,
  templates, profiles, onboarding, rich-text editor, tray (×2), project
  cards, drag-drop, context menus, keyboard shortcuts.
- Five single-file app variants (17 KB–80 KB each).
- `main.py` entrypoint with a **broken import** (`ui.main_window` absent).
- `tests/test_complete_integration.py` (551 lines, unittest) importing the
  legacy variants.
- Packaging: `build.bat`, `build.sh`, `project_tracker.spec`,
  `requirements*.txt`, `run_tests.{bat,sh}`.
- Security: `.bandit` config.
- Community/status docs: BUILD_GUIDE, DEPLOYMENT_GUIDE, INTEGRATION_GUIDE,
  INTEGRATION_COMPLETE, FINAL_STATUS, PRODUCTION_STATUS,
  exhaustive-project-todo.
- **Committed build artifacts** (`build/`, `dist/` ≈ 47 MB) + stray
  `all_projects.json`.

### CI/dependency maintenance (as of restoration)
Only Dependabot **dependency-graph** runs exist (e.g. "Graph Update: pip in
/." — [run 50291833432](https://github.com/Arvind826688/ProjectTracker/actions/runs/50291833432)) —
no test/build workflow has ever run.

### Documentation restoration (2026-12-19)
`docs:` batch adding the 22-file documentation system with README
cross-links. No CI exists to gate it — verified by run history; the push is
validated by the restoration's own checks.

## 4. Lessons encoded

1. **Committed build products are a repo disease** — ~47 MB of PyInstaller
   output hides the real codebase; the fix (git rm + ignore + Releases) is
   the top roadmap item ([roadmap.md](roadmap.md) §1.1).
2. **Parallel generations are a documentation hazard** — five variants make
   "where does the app live?" a real question; the docs answer it with the
   status table ([plan.md](plan.md) §3) and consolidation plan.
3. **A broken entrypoint says "not production"** — `main.py` can't run;
   the docs say so plainly rather than claiming the app starts.
4. **Security config without CI is decoration** — `.bandit` exists but
   never runs; the CI plan wires it first ([spec-ci.md](spec-ci.md) §2).

## 5. Pending maintainer decisions (recorded, not acted on)

- LICENSE selection — roadmap §2.1.
- Surviving UI generation choice — ADR-PT-2.
- Version-history rewrite vs. forward fix for the 47 MB — roadmap §1.1 note.
- Baseline tag v3.0.0 — ADR-PT-4.

## 6. Documentation commits

Docs land as `docs:` commits. Docs-only batches must not touch `core/`,
`ui/`, the variant apps, or tests — no CI gate exists yet, so review
discipline (file counts, traced claims) is the guard until roadmap §2.2's
bandit+tests pipeline lands.