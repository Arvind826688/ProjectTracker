# Research Log

Sources consulted and findings applied during the documentation restoration
(2026-12-19). Format: what was researched → what was learned → where it
landed.

## R1 — Repo-state facts (verified, not assumed)

**Sources:**
- The repository API: tree (~60 files), metadata (`license: null`, default
  branch `master`), run history (Dependabot graph updates only — no CI
  workflow).

**Findings applied:**
- **The defining finding of this restoration:** the repo's 47 MB size is
  almost entirely **committed PyInstaller build artifacts** (`build/` PYZ/
  PKG/TOCs ≈ 50 MB, `dist/ProjectTracker.exe` ≈ 46 MB). The docs make
  artifact removal the top roadmap item ([roadmap.md](roadmap.md) §1.1).
- **Five single-file app generations** coexist (`project_tracker.py`,
  `_enhanced.py`, `_complete.py`, `_final.py`, `_complete_integrated.py`);
  `core/` is the clean canonical package; `tests/` imports the legacy
  variants. Documented as the architecture status table in
  [plan.md](plan.md) §3.
- **`main.py` imports `ui.main_window` which is not in the tree** — the app
  cannot start via its own entrypoint; roadmap §1.3.
- Run history: only `pip in /.` Dependabot graph updates — no CI has ever
  run. The bandit config `.bandit` exists but is unwired
  ([spec-ci.md](spec-ci.md) §1).

## R2 — PySide6/Qt6 testing & packaging practices

**Sources:**
- Qt/PySide6 ecosystem knowledge applied: widget tests need a display;
  `QT_QPA_PLATFORM=offscreen` enables headless runs; PyInstaller outputs are
  build products.

**Findings applied:**
- The CI plan keeps GUI out (bandit + core data-layer tests only), with the
  offscreen-platform option documented for any future UI tests
  ([spec-ci.md](spec-ci.md) §2).
- Packaging scripts (`build.bat`/`build.sh`/`.spec`) are validators for the
  PyInstaller flow; the outputs they produce belong in Releases, not git
  ([spec-delivery.md](spec-delivery.md) §2).

## R3 — Storage-correctness review (in-source)

**Sources:**
- `core/storage.py` (314 lines) read in full.

**Findings applied:**
- The canonical store is genuinely production-shaped: atomic writes (tmp +
  `Path.replace`), 2 s debounced saves with `threading.Timer` + lock, 10-entry
  version history, pre-restore backups, corrupt-data recovery. Documented as
  the data-safety story in [spec-data.md](spec-data.md) §4–6 and
  [spec-engine.md](spec-engine.md) §3.
- Legacy variants have simpler (non-atomic) storage — flagged as
  superseded ([spec-errors.md](spec-errors.md) §5–6).

## R4 — OSS/GDPR framing for a local desktop app

**Sources:**
- [TermsFeed – Will GDPR affect open-source projects?](https://www.termsfeed.com/blog/gdpr-open-source/)
- [GDPR.eu – privacy notice guidelines](https://gdpr.eu/privacy-notice/)

**Findings applied:**
- Zero-network + local storage ⇒ users are controller/processor; the policy
  documents the exact files and erasure path
  ([privacy-policy.md](privacy-policy.md) §3, §7).

## R5 — Version/baseline decision

**Sources:**
- The repo's own status docs (`FINAL_STATUS.md`, `run_tests.sh` banner) claim
  "v3.0" while no tags exist.

**Findings applied:**
- The changelog adopts **v3.0.0 as the baseline tag name** for the committed
  state, matching the app's self-description — recorded in
  [decisions.md](decisions.md) ADR-PT-4 ([spec-delivery.md](spec-delivery.md) §6).

## Accuracy checks performed during restoration

- Verified `Project.update_progress` clamping/history/completion semantics
  against `core/models.py` before documenting.
- Verified the write pipeline (debounce → snapshot → tmp → replace) and the
  recovery path against `core/storage.py`.
- Verified `main.py`'s import of the absent `ui.main_window` (and the test
  suite's `sys.path` + legacy imports) before calling them out as the repo's
  state — these are the honest basis of the consolidation plan.
- The binary fetches in the fetch script failed with `transform: short
  source buffer` (partial binary reads) — the build artifacts were skipped
  for content but catalogued by size/path from the tree.

## Open questions raised (tracked, not decided)

1. LICENSE selection (MIT suggested to match the org) — roadmap §2.1.
2. Which single-file variant becomes the consolidated UI generation
   (tests target `_enhanced` + `_final`) — ADR-PT-2 options.
3. Whether to rewrite history to purge the committed 47 MB (vs. forward fix)
   — roadmap §1.1 note.
4. Optional-dependency reconciliation (pandas/matplotlib/markdown) — roadmap
   §2.3.