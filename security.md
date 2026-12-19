# Security (security.md)

Threat model for ProjectTracker — a **local desktop data store** with no
network. The data (projects, notes, time entries) is personal; the controls
that matter are local-file safety, subprocess discipline, and dependency
hygiene.

## 1. Security stance (plain statement)

The app reads/writes only `~/.project_tracker/` and QSettings; it makes no
network connections and spawns no processes at runtime (PyInstaller packaging
bundles; it doesn't fetch). Data is protected by the user's OS account ACLs.

## 2. Threat model (STRIDE-lite)

| Threat | Vector | Status |
|---|---|---|
| Spoofing | n/a (no auth/network) | n/a |
| Tampering | hand-edited/hand-crafted `projects_data.json` | **Bounded** — `Project.from_dict` re-validation at load; malformed entries raise and are surfaced |
| Repudiation | no audit trail (progress history is per-project, not security-audit) | **Accepted** |
| Information disclosure | projects/notes on disk unencrypted; no exfiltration path exists | **Accepted by design** — local tool; disk ACLs are the control |
| DoS | huge JSON, pathological histories | **Bounded** — whole-file parse; version-history pruning (10); atomic writes prevent corruption amplification |
| Elevation of privilege | none | n/a |

## 3. Implemented controls (traced in source)

| Control | Where |
|---|---|
| Atomic writes | `DataStore._immediate_save` — tmp file + `Path.replace` (no torn files) |
| Corruption recovery | automatic restore from the latest version snapshot; the corrupt file is preserved in history |
| Pre-restore backups | `restore_version` snapshots the current state before overwriting |
| Input validation | `Project.__init__`/`add_subtask` raise on empty/oversized names |
| Progress clamping | every update passes through 0–100 clamping |
| Bandit configuration | `.bandit` (MEDIUM/MEDIUM) ready for CI ([roadmap.md](roadmap.md) §2.2) |
| No subprocess at runtime | `soffice`-style helpers don't exist here; only packaging scripts invoke tools |

## 4. Data-at-rest note

Projects/notes are stored **unencrypted** in the user's home directory. For a
local personal tool this matches user expectations (like any notes app); if
encrypted-at-rest were ever required, it would be a plan revision and an ADR
([decisions.md](decisions.md)).

## 5. The committed-artifact security angle

`build/` and `dist/ProjectTracker.exe` are committed. Risks:

- **Stale binaries** — users may run an outdated EXE believing it's current.
- **Supply-chain ambiguity** — binaries built from an untracked state can't be
  reproduced from source.
- The fix is the roadmap's top item ([roadmap.md](roadmap.md) §1.1): remove
  them, gitignore the dirs, attach builds to Releases where they're tied to
  tags.

## 6. Supply chain

Dependencies: PySide6 (floored) + optional pandas/matplotlib/markdown;
Dependabot active; the planned CI adds bandit over the tree. No network deps
at runtime.

## 7. Reporting

Personal educational project — no bounty/SLA. Open an issue at
https://github.com/Arvind826688/ProjectTracker/issues; for anything you'd
rather not post publicly, say so in the issue and the maintainer will follow
up. The pre-existing `SECURITY.md`-style notes in the status docs are
informational.
