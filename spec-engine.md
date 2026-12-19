# Spec — Engine (spec-engine)

The data engine: models with validation/history, the storage lifecycle, and
settings management (`core/` — the canonical layer).

## 1. Model catalog (`core/models.py`)

| Model | Fields | Behavior |
|---|---|---|
| `Project` | id (uuid4), name (validated ≤200), description (≤5000), category, tags[], progress + `progress_history[]`, timestamps, deadline, paused, archived, order_index, sub_tasks[], time_entries[], notes[], dependencies[], recurring_pattern/interval, is_template/category | the aggregate root |
| `SubTask` | name, id, completed, created_at, completed_at, description, priority (0/1/2) | `toggle_completion()` stamps time |
| `TimeEntry` | duration_minutes, start_time, note, category | time tracking |
| `Note` | content, timestamp, author | project notes |
| `Tag` | name, color, id | categorization |
| `ProgressHistoryEntry` | timestamp, old_value, new_value, note | audit trail |
| Enums | `ProjectStatus` (upcoming/active/completed/paused/archived), `RecurringPattern` (daily/weekly/monthly/none) | classification |

All dataclasses implement `to_dict`/`from_dict` (asdict-based).

## 2. `Project` behaviors

| Method | Contract |
|---|---|
| `__init__` | name required non-empty ≤200; description ≤5000; uuid4 id; progress 0 |
| `update_progress(new, note="")` | clamps 0–100; no-op if unchanged; appends `ProgressHistoryEntry`; stamps `updated_at`; sets `completed_at` on crossing to 100, clears it when dropping below |
| `calculate_progress_from_subtasks()` | completed/total × 100 → `update_progress` (with note) |
| `get_total_time_minutes/hours` | Σ time entries |
| `add_subtask(name, priority)` | validates non-empty; appends; stamps `updated_at` |
| `remove_subtask(id)` | filters by id; bool result |
| `to_dict` / `from_dict` | full-fidelity serialization |
| Constants | `MAX_NAME_LENGTH=200`, `MAX_DESCRIPTION_LENGTH=5000`, `MAX_ACTIVE_PROJECTS=5` |

## 3. Storage engine (`core/storage.py::DataStore`)

Covered in depth in [spec-data.md](spec-data.md) §4–6 (write pipeline,
recovery, restore). The engine properties worth stating:

- **Debounced saves** (2 s) batch rapid UI edits into one disk write.
- **Version history** turns every save into a restore point — the backup
  system is the recovery model, not an afterthought.
- **Locking** (`threading.Lock`) serializes save scheduling and writing.

## 4. Settings engine (`core/settings.py::SettingsManager`)

- Defaults dict (~40 keys) covering appearance, progress behavior,
  sorting/filtering, HUD, tray/startup, notifications, backup.
- Backed by QSettings (PySide6) — optional import with a warning if PySide6
  is absent (the module stays importable for data-layer tests).
- Validation + typed getters over the defaults dict.

## 5. The legacy variants (status, not recommendation)

`project_tracker.py` (1,074 lines) and siblings are self-contained older
generations: their own `Project`, `DataStore`, UI. They're functional but
**not canonical** — [plan.md](plan.md) §3 maps the consolidation. The
committed test suite targets `_enhanced`/`_final`, which is why those two
remain the runnable generations until consolidation lands.

## 6. UI module catalog (traced)

| Module | Feature |
|---|---|
| `command_palette.py` | fuzzy command launcher |
| `keyboard_shortcuts.py` | global key handling |
| `focus_mode.py` | distraction-free view |
| `drag_drop_reordering.py` | project/step reordering |
| `context_menus.py` | right-click menus |
| `hud_overlay.py` + `ui/hud_overlay.py` | always-on-top HUD |
| `enhanced_notifications.py`, `ui/notifications.py` | toasts |
| `glassmorphism_effects.py` | acrylic/blur styling |
| `skeleton_loading.py` | loading placeholders |
| `statistics_dashboard.py`, `heatmap_calendar.py`, `progress_analytics.py`, `charts_integration.py` | analytics |
| `project_templates.py`, `profile_manager.py`, `onboarding_tutorial.py` | workflow aids |
| `rich_text_editor.py` | notes editing |
| `system_tray_manager.py`, `ui/system_tray.py` | tray |

## 7. Complexity

| Path | Cost |
|---|---|
| `update_progress` | O(1) + history append |
| save (debounced) | O(projects) serialize + O(file) copy for history |
| load + recovery | O(projects) + O(backup) on failure |
