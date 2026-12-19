# Spec — Visual (spec-visual)

Presentation standards: UI theming, console output, docs diagrams, naming.

## 1. UI visual contract

| Element | Spec |
|---|---|
| Framework | PySide6 (Qt 6) widgets |
| Theme | dark/light/auto via SettingsManager (`theme`, `theme_auto_switch`) |
| Effects | optional glassmorphism (`glassmorphism_effects.py`), animations + celebration toggle |
| Overlays | HUD (opacity 0.85, position, always-on-top, click-through) |
| Loading | skeleton placeholders (`skeleton_loading.py`) |
| Layout | sortable/filterable project list, compact view option |

## 2. Console/log contract (storage layer)

```
✓ Data saved successfully at 10:00:00
✗ Error saving data: <e>
✓ Restored from version: version_20261219_095500.json
Warning: Could not create version backup: <e>
Loading data from version 1.0, current version is 2.0
```

| Rule | Detail |
|---|---|
| ✓/✗ prefixes | success/failure at a glance |
| Timestamps | `%H:%M:%S` on saves |
| Print-based | operator-visible in console runs (no logger yet — documented) |

## 3. Documentation diagrams

- `flowchart TD` for architecture (main → UI → core → store), matching the
  README's original.
- Tables over prose for catalogs (models, routes, settings groups).

## 4. Naming conventions

| Kind | Convention | Examples |
|---|---|---|
| Modules | snake_case | `boundary`-free: `progress_analytics.py`, `heatmap_calendar.py` |
| Classes | PascalCase | `Project`, `DataStore`, `SettingsManager`, `SubTask` |
| Functions/methods | snake_case | `update_progress`, `restore_version` |
| Storage fields | snake_case JSON | `progress_history`, `last_saved` |
| Docs files | kebab-case | `spec-engine.md`, `play-listing.md` |

## 5. Numbers & presentation

- Progress: integers 0–100 (clamped).
- Time totals: minutes (int) and hours (float).
- Sizes/timestamps: ISO storage, `%Y-%m-%d %H:%M:%S` display in version
  history listings.

## 6. Badges (README header)

| Badge | Source |
|---|---|
| Python | static 3.8+ shield |
| Qt | PySide6 shield |
| License | TODO shield until LICENSE lands ([roadmap.md](roadmap.md) §2.1) |

## 7. Documentation voice

- Present tense, direct ("DataStore debounces…").
- The consolidation status is stated wherever variants are discussed —
  ambiguity is the biggest UX hazard in this repo.
- Statuses exactly: **Implemented (traced)**, **Implemented (CI-verified)**,
  **Planned**, **Proposed**, **Out of scope** ([plan.md](plan.md) §3).
