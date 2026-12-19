# Decisions (Architecture Decision Records)

Significant decisions with lasting consequences, newest last. Format:
context → decision → consequences → status. Verified against the code before
recording.

---

## ADR-PT-1: `core/` as the canonical data layer

- **Status:** Accepted (restoration finding; reaffirmed 2026-12-19)
- **Context:** Five single-file generations each carry their own models/
  storage; `core/` is a clean, production-shaped package (validation,
  atomic writes, versioning, recovery) used by none of the entrypoints.
- **Decision:** `core/` (models/storage/settings) is canonical. The
  consolidation plan ([roadmap.md](roadmap.md) §1) moves one UI generation
  onto it and retires the legacy variants' data code.
- **Consequences:** (+) A single data contract to test ([spec-ci.md](spec-ci.md)
  §3) and harden. (−) No shipped entrypoint consumes it yet — consolidation
  must land before users benefit.
- **Related:** [plan.md](plan.md) §3 status table.

## ADR-PT-2: Consolidate five variants to one UI generation (PROPOSED)

- **Status:** Proposed (2026-12-19, documentation pass)
- **Context:** `project_tracker.py`, `_enhanced.py`, `_complete.py`,
  `_final.py`, `_complete_integrated.py` are overlapping implementations;
  tests import `_enhanced` + `_final` (the richest surface).
- **Proposal:** Adopt the `_enhanced`/`_final` feature set as the surviving
  UI generation, move its UI classes into `ui/`, delete the remaining
  variants, re-point `tests/` at `core/`, fix `main.py` (§1.3).
- **Consequences:** (+) One app to maintain; tests against canonical code.
  (−) Feature-by-feature diff required to avoid regression during the move.
- **Decision needed from:** repo owner. No action taken in this docs pass.

## ADR-PT-3: Print-based storage reporting (the silent-fallback trade-off)

- **Status:** Accepted (initial design; trade-off documented)
- **Context:** DataStore reports corruption/recovery via `print()`, and
  automatic recovery happens without a GUI dialog.
- **Decision:** Keep print reporting + automatic restore; document that GUI
  users won't see recovery events; surface-in-UI is a candidate.
- **Consequences:** (+) App always boots with best-effort data. (−)
  Silent-ish data recovery in the GUI. The recovery model itself (version
  snapshot restore, pre-restore backups) is the actual safety story
  ([spec-errors.md](spec-errors.md) §2–3).

## ADR-PT-4: Baseline the changelog at v3.0.0 (PROPOSED)

- **Status:** Proposed (2026-12-19, documentation pass)
- **Context:** The repo's own docs claim "v3.0" (run banner, FINAL_STATUS.md)
  while no tags exist; compare links need a baseline.
- **Proposal:** Tag the committed state `v3.0.0` (matching its
  self-description) and govern forward with SemVer
  ([spec-delivery.md](spec-delivery.md) §6).
- **Consequences:** (+) Versioning starts from the app's own claim; compare
  links resolve. (−) The "3.0" claim predates consolidation — the tag is a
  baseline, not a quality statement.
- **Decision needed from:** repo owner. No action taken in this docs pass.

## ADR-PT-5: English-only, no Qt translation infrastructure

- **Status:** Accepted (2026-12-19, documentation pass)
- **Context:** Qt's Linguist system exists; the app's strings are English and
  few.
- **Decision:** English-only; contributors use `tr()` for new strings to
  keep a future localization cheap ([spec-i18n.md](spec-i18n.md) §4).
- **Consequences:** (+) No `.ts`/`.qm` plumbing. (−) Localization later is a
  MINOR.
- **Related:** ADR-PT-1 keeps locale handling out of `core/`.

## ADR-PT-6: No encrypted-at-rest layer

- **Status:** Accepted (initial design; reaffirmed)
- **Context:** Projects/notes store unencrypted in `~/.project_tracker/`.
- **Decision:** Rely on OS account ACLs; document the exposure
  ([security.md](security.md) §4).
- **Consequences:** (+) No key management, no encryption UX. (−)
  Disk-level exposure if the account is compromised; encrypted-at-rest is a
  plan revision if ever required.