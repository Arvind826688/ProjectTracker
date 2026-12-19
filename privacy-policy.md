# Privacy Policy

**Effective date:** 2026-12-19 · **Project:** ProjectTracker · **Maintainer:**
Arvind826688 (UnnatSystems)

## 1. Scope

This policy covers the ProjectTracker **software** (source, docs, CI) and its
**repository** on GitHub. The software is a local desktop app — everything
stays on your machine.

## 2. The short version

ProjectTracker has **no network code at runtime**. Your projects, notes, time
entries, and history live in `~/.project_tracker/` on your machine, plus
QSettings values in your OS's settings store. There are **no accounts, no
telemetry, no analytics, no crash reporting, and no uploads** — ever.

## 3. Data the software processes (all local)

| Data | Where | Lifetime |
|---|---|---|
| Projects (names, descriptions, categories, tags, deadlines) | `~/.project_tracker/projects_data.json` | until deleted |
| Sub-tasks, time entries, notes | inside each project record | same |
| Progress history | per-project + `history/version_*.json` snapshots (10 kept) | pruned by retention |
| Pre-restore backups | `backups/before_restore_*.json` | operator-managed |
| App settings | QSettings (OS settings store) | until reset |
| Nothing else | — | — |

**Content sensitivity:** project names/notes can reveal work patterns and
personal information. They're stored unencrypted under your user profile's
ACL with no exfiltration path — protect your home directory as you would for
any notes app.

## 4. What the software does NOT do

- No network connections at runtime (verified: no network clients in `core/`).
- No telemetry, analytics, or crash reporting.
- No registry writes beyond QSettings' standard OS storage.
- No background services or autostart unless you enable them in settings.

## 5. The LLM-adjacent disclosure (n/a here)

Unlike some tools in this org, ProjectTracker sends **nothing** to any LLM or
cloud API — there is no integration surface. If one were ever proposed, it
would require a plan revision, an ADR, and a fresh review of this policy
(first).

## 6. Data the project's infrastructure processes (GitHub)

Repository interactions are governed by [GitHub's Privacy Statement](https://docs.github.com/en/site-policy/privacy-policies/github-privacy-statement).
The planned CI runs bandit + tests on public source with mocked/local data —
no user data exists in the repository (runtime data is gitignored-scale and
`all_projects.json` is a flagged stray artifact), and no secrets are used.

**Please don't attach real project data to issues** — synthetic examples only.

## 7. Your rights

- **App data:** you are the controller and processor — inspect (open the
  JSON), export (built-in CSV/JSON export), rectify (edit in-app), erase
  (delete `~/.project_tracker/`).
- **Repository data:** for personal data in commits/issues you authored,
  open an issue and the maintainer will assist via GitHub's processes.
- The project performs no processing of personal data on behalf of its users
  ([research-log.md](research-log.md) R4 records the OSS-GDPR analysis).

## 8. Children

General-audience desktop utility; no personal data is collected from anyone
by the project itself.

## 9. Changes

Material changes land as commits to this file with a new effective date and
a [changelog.md](changelog.md) note. Any feature adding network, sync, or
accounts (all out of scope — [plan.md](plan.md) §2) requires a plan revision,
an ADR, and a fresh review of this policy first.

## 10. Contact

Open an issue at https://github.com/Arvind826688/ProjectTracker/issues.
