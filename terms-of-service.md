# Terms of Service

**Effective date:** 2026-12-19 · **Project:** ProjectTracker · **Maintainer:**
Arvind826688 (UnnatSystems)

These terms govern use of the ProjectTracker **source code, documentation,
and repository services** (issues, PRs, CI). By cloning, running, or
contributing, you agree to them. **The repository currently carries no
LICENSE file** — until one is added (roadmap §2.1), default copyright terms
apply: all rights reserved by the author, with the author's implicit
permission for personal/educational use of the code as published.

## 1. What this software is (and is not)

A **local desktop project manager**: projects with progress/history, sub-
tasks, time tracking, notes, analytics — stored unencrypted in your home
directory. It is not: a collaborative platform, a secure archive, or a
synced service.

## 2. Data responsibility

Your project data is stored **unencrypted** under your home directory and is
protected only by your OS account. Backups/version history are built in
([spec-data.md](spec-data.md) §4–6) but are not a substitute for your own
backups of important content.

## 3. Acceptable use (repository services)

- Be civil; no harassment, hate, or abuse ([GitHub Community Guidelines](https://docs.github.com/en/site-policy/github-terms/github-community-guidelines) as baseline).
- No spam, advertising, or off-topic flooding; no malicious payloads; no CI
  abuse.
- **Do not attach real project data** (names, notes, clients) to issues or
  PRs — synthetic examples only.
- Do not re-commit build artifacts after the cleanup lands
  ([roadmap.md](roadmap.md) §1.1).

The maintainer may remove content or restrict repository features for
violations.

## 4. Contributions

- Welcome within the documented scope ([plan.md](plan.md) §2) — the
  consolidation plan ([roadmap.md](roadmap.md) §1) is the priority path;
  check [decisions.md](decisions.md) before architectural choices.
- Contribution licensing awaits the LICENSE decision (§1) — by opening a PR
  you agree your contribution will be licensed under whatever license the
  maintainer selects.
- Conventions: [commits.md](commits.md); data-layer changes need tests in the
  same change ([spec-ci.md](spec-ci.md) §3); security-relevant changes run
  bandit locally (§7 of the start guide).

## 5. Warranty and liability

Provided **"AS IS", WITHOUT WARRANTY OF ANY KIND** (and without a license
grant beyond the implicit personal-use permission noted in §1 until the
LICENSE lands); the authors are **not liable** for any claim or damages —
including data loss (mitigated by the built-in versioning/backup recovery but
not guaranteed) and the accuracy of progress analytics.

## 6. Availability

Best-effort, zero-SLA personal project. Tags/releases proposed via
[decisions.md](decisions.md) ADR-PT-4.

## 7. Third-party services

- **GitHub** hosts the project under [GitHub's Terms](https://docs.github.com/en/site-policy/github-terms/github-terms-of-service).
- The software contacts **no third-party services** at runtime
  ([privacy-policy.md](privacy-policy.md) §2).

## 8. Changes to these terms

Changes land as commits to this file with a new effective date and a
[changelog.md](changelog.md) note. Continued use of repository services after
a change constitutes acceptance.

## 9. Contact

Open an issue at https://github.com/Arvind826688/ProjectTracker/issues.
