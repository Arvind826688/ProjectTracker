# Spec — i18n (spec-i18n)

Localization posture.

## 1. Current state (and why)

- **UI language:** English only — PySide6 widget labels, storage messages.
- **No Qt translation infrastructure** — no `.ts`/`.qm` files, no tr()
  usage. Qt's linguistic system (Linguist) is the migration path if ever
  needed ([decisions.md](decisions.md) ADR-PT-5).

## 2. What is already locale-safe

| Aspect | State |
|---|---|
| Storage | UTF-8 explicit (`open(..., encoding='utf-8')`), `ensure_ascii=False` — non-ASCII project data round-trips |
| Dates | ISO strings (`isoformat()`) — locale-neutral storage; display formatting is presentation-layer |
| Numbers | progress as ints; totals via arithmetic — no locale parsing |
| Sorting | Python `sorted` (codepoint) — deterministic |
| QSettings | OS-managed storage of primitive values |
| Paths | `Path.home()`-relative — no hardcoded localized paths |

## 3. Boundaries (documented, accepted)

- Progress logs and storage messages use emoji + English (`✓ Data saved…`).
- The legacy variants hardcode category defaults ("General", "Work").
- No RTL handling — desktop QLayout flows handle it if content requires.

## 4. Rules for contributors

1. Keep storage UTF-8 explicit; never rely on OS defaults.
2. Dates: `isoformat()` for storage; format for display only at render.
3. New user-facing strings in Qt widgets should use `tr()` from the start if
   localization is plausible (cheap now, expensive later).
4. Don't move file paths into locale-dependent constructions.

## 5. Revisit triggers

Open an ADR before localizing if: a distribution to non-English users is
planned, or the HUD/notifications grow prose-heavy. Estimated shape: Qt
Linguist `.ts` files + `self.tr()` across the UI modules — a MINOR release
([spec-delivery.md](spec-delivery.md) §6).
