# Roadmap

Future work for **ProjectTracker**, strictly within the declared scope: a
desktop project-management and analytics app (PySide6). The first block is
**consolidation** — the repo carries five generations of the app and committed
build artifacts; that is the honest top priority. Feature growth comes after.

Legend: 🔎 researched (see [research-log.md](research-log.md)) · 🧪 test strategy known · 📄 spec exists

## Next (v2.0.0) — consolidation (the honest top priority)

### 1.1 Remove committed build artifacts 📄
`build/` (PyInstaller TOCs, PYZ, PKG) and `dist/ProjectTracker.exe` (46 MB)
are committed — they are outputs, not sources. `git rm -r`, add `build/` and
`dist/` to `.gitignore`, attach binaries to GitHub Releases instead. This
drops the repo from ~47 MB to <2 MB.
- Maintainer action (git history rewrite optional; a forward fix suffices).

### 1.2 Adopt one UI generation 📄🧪
Five single-file variants exist (`project_tracker.py`, `_enhanced.py`,
`_complete.py`, `_final.py`, `_complete_integrated.py`). Decision per
[decisions.md](decisions.md) ADR-PT-2: keep **one** (the tests import
`_enhanced` + `_final`, so those define the richest feature set), move its
UI classes into `ui/`, delete the rest.

### 1.3 Fix `main.py` 🧪
`main.py` imports `ui.main_window.ProjectTrackerMainWindow`, which is not in
the tree — the app cannot start. After §1.2, point it at the surviving UI and
assert importability in CI.

### 1.4 Re-point tests at `core/` 🧪
`tests/test_complete_integration.py` (551 lines, unittest, 77-feature
coverage claims) imports from the legacy variants. Re-target the
model/storage tests at `core/` (the canonical implementations) and keep the
passing suite green in CI.

### 1.5 Stray data cleanup 📄
`all_projects.json` (101 KB) at the root is runtime data — move under a
`data/` dir or remove; `exhaustive-project-todo.md` merged into
[roadmap.md](roadmap.md).

## Then (v2.1.0) — hygiene

### 2.1 LICENSE 📄
No LICENSE file (`license: null`). Add MIT (org pattern) or the owner's
choice; the ToS states the default-copyright consequence meanwhile.

### 2.2 CI 🧪
Currently only Dependabot graph updates run. Add: pytest/bandit job —
`bandit -c .bandit` over the codebase (config already exists) and the
consolidated test suite. **No GUI in CI** (PySide6 needs a display; use
`QT_QPA_PLATFORM=offscreen` if UI tests are ever added).

### 2.3 requirements hygiene 📄
`requirements.txt` declares only PySide6 (pandas/matplotlib/markdown are
commented out while `charts_integration.py`/`statistics_dashboard.py` use
them). Reconcile declared vs. imported — the same class of fix as sibling
repos.

## Later (v2.2.0) — features within scope

### 3.1 Recurring projects 🧪
`recurring_pattern`/`recurring_interval` fields exist without behavior.
Define instantiation-on-completion semantics + tests.

### 3.2 Dependencies graph 🧪
`Project.dependencies` exists; surface dependency-based ordering/blocking in
the UI and validate cycles.

### 3.3 Template instantiation 📄
`is_template`/`template_category` exist; add instantiate-from-template flow.

## Explicitly out of scope (do not add without a plan revision)

Cloud sync/multi-user · mobile clients · plugin marketplace · web front end ·
non-desktop platforms.

## Release checklist (every version)

1. CI green (bandit + tests) — [spec-ci.md](spec-ci.md)
2. [changelog.md](changelog.md) updated (Keep a Changelog)
3. PyInstaller artifacts **not** committed (attached to releases instead)
4. [commits.md](commits.md) convention respected; docs cross-links intact
