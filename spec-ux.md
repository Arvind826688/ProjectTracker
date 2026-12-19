# Spec — UX (spec-ux)

The desktop experience: modules, interaction patterns, and feedback.

## 1. Product shape

A **keyboard-first desktop project manager**: projects in a sortable list,
a command palette over everything, focus mode for deep work, HUD overlay for
glanceable progress, and rich per-project detail (sub-tasks, time, notes,
tags).

## 2. Feature modules (traced)

| Module | UX |
|---|---|
| `command_palette.py` | fuzzy launcher for actions/navigation |
| `keyboard_shortcuts.py` | global key handling (power users) |
| `focus_mode.py` | distraction-free single-project view |
| `drag_drop_reordering.py` | reorder projects/steps by dragging |
| `context_menus.py` | right-click actions |
| `hud_overlay.py` (+ `ui/`) | always-on-top progress HUD (opacity/position/click-through configurable) |
| `enhanced_notifications.py`, `ui/notifications.py` | toasts for completion/deadlines |
| `glassmorphism_effects.py` | acrylic-style styling |
| `skeleton_loading.py` | loading placeholders |
| `statistics_dashboard.py`, `heatmap_calendar.py`, `progress_analytics.py`, `charts_integration.py` | analytics surfaces |
| `project_templates.py`, `profile_manager.py` | templates and profiles |
| `onboarding_tutorial.py` | first-run walkthrough |
| `rich_text_editor.py` | notes editing |
| `system_tray_manager.py`, `ui/system_tray.py` | tray presence (close/minimize to tray) |

## 3. Project lifecycle UX

| Action | Behavior |
|---|---|
| Create | name validated (non-empty ≤200); starts at 0%, "General" category |
| Update progress | clamped; history entry appended; auto-completes at 100% |
| Sub-tasks | add/toggle/remove; auto-derived progress option |
| Time tracking | entries with duration/note/category; totals in minutes/hours |
| Deadline | stored ISO; notifications on deadline (setting-gated) |
| Archive/pause | flags, not deletion |
| Sort | updated/alphabetical/progress/deadline/created (setting) |

## 4. Feedback principles

1. **Safety is visible** — every save prints ✓ with time; restores announce
   the version used.
2. **History, not undo** — progress changes are audited (`progress_history`);
   storage versions provide rollback.
3. **Recovery is automatic** — corrupt data restores from the latest backup
   with a message; the broken file stays in history.
4. **Max-active guard** — `MAX_ACTIVE_PROJECTS = 5` keeps focus finite.

## 5. UX anti-goals (scope)

No cloud, no collaboration, no mobile companion, no themes beyond
dark/light/auto + glassmorphism toggle, no plugin UI. Scope in
[plan.md](plan.md) §2.
