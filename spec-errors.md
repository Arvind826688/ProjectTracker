# Spec — Errors (spec-errors)

Error handling: the storage recovery model, validation contracts, and
failure semantics.

## 1. Error taxonomy (data layer — canonical)

| Kind | Trigger | Handling |
|---|---|---|
| Validation | empty/oversized project name, oversized description, empty sub-task | `ValueError` at the model boundary |
| Storage JSON decode | corrupt `projects_data.json` | `print` + **restore from latest backup** |
| Storage other I/O | disk/permission errors | print + restore-from-backup |
| Version mismatch | older data version | informational message; load proceeds |
| Backup failures | history copy/prune errors | warning print; save continues |
| Restore failures | missing version file, copy error | printed; bool return |

## 2. The recovery model (the standout feature)

Corrupt data never halts the app:

```
load fails → restore latest version snapshot → app continues
           → the corrupt file remains in history/ for salvage
           → next save snapshots it again (pre-restore backups protect restores)
```

Combined with atomic writes (crash-safe) and 10-deep version history, data
loss requires simultaneous failure of the live file **and** all snapshots.

## 3. Silent-fallback trade-off (documented)

`DataStore` reports via `print()` rather than exceptions — recovery is
automatic and logged, but a GUI user never sees a dialog. Documented as the
accepted trade-off; surfacing recovery events in the UI is a candidate
([decisions.md](decisions.md) ADR-PT-3).

## 4. Validation contracts (model boundary)

| Guard | Rule |
|---|---|
| Project name | non-empty, stripped, ≤200 chars |
| Project description | ≤5000 chars |
| Sub-task name | non-empty, stripped |
| Progress | clamped 0–100 on every update |
| Active projects | `MAX_ACTIVE_PROJECTS = 5` class constant |

Validation raises `ValueError` at the model boundary — callers (UI) decide
presentation.

## 5. Legacy-variant caveats

The single-file variants carry their **own** simpler error handling (plain
attributes, `to_dict` without validation in `project_tracker.py`). The
canonical contracts above describe `core/` — the legacy files are documented
as-is and scheduled for consolidation ([plan.md](plan.md) §3).

## 6. Known quirks (documented)

| Quirk | Note |
|---|---|
| `print()` instead of logging | operational messages visible only in console runs |
| `Project._generate_id` uses `hash()` (salted per-run) in the legacy variant | `core/` uses uuid4 (canonical) |
| Export quirks in legacy variants | superseded by `core/storage.py` exports |
| Non-atomic writes in legacy variants | superseded by the tmp+replace pipeline |

## 7. Message change policy

Storage messages (✓/✗ prints) are operator-visible; the recovery behavior
(restore-from-backup) is the tested contract. Changes ride with tests in the
same commit ([commits.md](commits.md) §4).
