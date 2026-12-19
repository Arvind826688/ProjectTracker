# Spec — Data (spec-data)

The persistence format, backup/versioning system, and settings store.

## 1. Storage location (`DataStore`)

| Path | Contents |
|---|---|
| `~/.project_tracker/projects_data.json` | the live store (v2.0 envelope) |
| `~/.project_tracker/history/version_YYYYMMDD_HHMMSS.json` | version history (10 kept) |
| `~/.project_tracker/backups/` + `before_restore_*.json` | pre-restore snapshots |

Directories are created at construction.

## 2. Store envelope

```json
{
  "version": "2.0",
  "last_saved": "2026-12-19T10:00:00",
  "projects": [ { ...Project.to_dict()... } ],
  "metadata": {
    "total_projects": 12,
    "active_projects": 5,
    "completed_projects": 3
  }
}
```

- `metadata` is recomputed on every save (active = 0 < progress < 100).
- Version mismatch (older data) loads with an informational message — no
  migration yet ([spec-errors.md](spec-errors.md) §5).

## 3. Project serialization (`Project.to_dict`)

Core fields: `id` (uuid4), `name` (validated, stripped, ≤200),
`description` (≤5000), `category`, `tags[]` (name/color/id),
`progress` (0–100), `progress_history[]` (timestamp/old/new/note),
`created_at`, `updated_at`, `completed_at`, `deadline`, `paused`,
`archived`, `order_index`, `sub_tasks[]`, `time_entries[]`, `notes[]`,
`dependencies[]` (project ids), `recurring_pattern`/`recurring_interval`,
`is_template`/`template_category`.

## 4. Write pipeline (the safety core)

```
save_projects(projects, debounce=True)
  └─ threading.Timer(2s) ──▶ _immediate_save
        ├─ _create_version_backup()      (copy current → history/, prune >10)
        ├─ write projects_data.json.tmp  (utf-8, indent=2, ensure_ascii=False)
        └─ tmp.replace(filepath)         (atomic)
```

- **Debouncing**: 2 s after the last change; the pending timer is cancelled
  and rescheduled (`threading.Timer` + `threading.Lock`).
- **Atomicity**: temp file + `Path.replace` — a crash mid-write can't corrupt
  the live store.
- **History**: the pre-save snapshot goes to `history/` before each write.
- `save_projects(…, debounce=False)` forces an immediate save (exit paths).

## 5. Load & recovery pipeline

```
load_projects()
  ├─ file missing → []
  ├─ JSON ok → version check (informational) → [Project.from_dict]
  ├─ JSONDecodeError → _restore_from_latest_backup()
  └─ other error     → _restore_from_latest_backup()

_restore_from_latest_backup()
  └─ newest history/ file → parse → projects (or [] with a message)
```

**Nothing is silently lost**: corrupt data triggers a restore from the most
recent version snapshot, and the corrupted file remains in history for manual
salvage.

## 6. Restore semantics

`restore_version(filename)`:
1. Snapshot the current live store to `backups/before_restore_<ts>.json`.
2. Copy the chosen version over the live store.
3. Returns bool; failures logged.

`get_version_history()` lists filename/path/size/modified for the UI.

## 7. Settings store (`SettingsManager` over QSettings)

Defaults cover: appearance (theme dark/light/auto, glassmorphism,
animations, celebration), progress (step size, auto-calculate, prediction),
sorting (updated/alphabetical/progress/deadline/created), default category,
archived visibility, compact view, HUD (enabled, opacity, position,
always-on-top, click-through), system (auto-start, minimize/close to tray,
start minimized), notifications (enabled, sound, on-completion, on-deadline).

QSettings persists per-OS (registry on Windows, ini on Linux) —
[spec-backend.md](spec-backend.md) §7.

## 8. Export formats

`DataStore` includes CSV/JSON export helpers (traced in `core/storage.py`) —
export targets are operator-chosen paths.

## 9. Retention

- Version history: max 10 (oldest pruned on save).
- Pre-restore backups: unbounded (operator-managed).

## 10. Multi-generation caveat

The legacy single-file variants each carry their **own** storage code with
different file layouts (`all_projects.json` at the root is one such artifact).
Only `core/storage.py`'s v2.0 envelope is canonical going forward —
[roadmap.md](roadmap.md) §1 removes the rest.
