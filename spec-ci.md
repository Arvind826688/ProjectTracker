# Spec — CI (spec-ci)

Current state (none) and the planned pipeline.

## 1. Current state

- **No workflow file.** The repo's CI history is Dependabot dependency-graph
  updates only ([pt-runs.json] evidence: "Graph Update: pip in /.").
- `.bandit` config exists but is unwired.
- A test suite exists (`tests/test_complete_integration.py`, unittest) but
  imports the legacy variants and isn't run by any automation.

## 2. Planned pipeline (roadmap §2.2, post-consolidation)

```yaml
triggers:  push → master, pull_request → master
permissions: contents: read

jobs:
  quality (python 3.10 / 3.12)
    - pip install PySide6 pytest bandit
    - bandit -c .bandit -r .       # security lint (config ships with the repo)
    - pytest tests/ -v             # consolidated suite (core/ + surviving UI logic)
```

**No GUI in CI:** PySide6 widget tests need a display — either skip UI tests
or set `QT_QPA_PLATFORM=offscreen` (documented option,
[research-log.md](research-log.md) R2).

## 3. Gate design

| Gate | Catches |
|---|---|
| bandit | security anti-patterns (the config's MEDIUM/MEDIUM bar) |
| pytest (core models/storage/settings) | data-layer regressions — the canonical code |

Both are display-free and fast; the legacy-variant UI tests stay local until
consolidation decides their fate.

## 4. Design decisions

- **No GUI automation in CI** — flaky and heavy; the data layer carries the
  invariants.
- **Bandit first** — the config exists but was never wired; it's the cheapest
  real gate.
- **Tests after consolidation** — running the suite pre-consolidation means
  testing legacy variants; the roadmap orders consolidation → CI.

## 5. Hygiene rules (once CI exists)

1. Default branch (`master`) stays green.
2. Docs-only pushes keep CI green.
3. PyInstaller outputs are never committed (release-attached instead).
4. Bandit findings are fixed or explicitly ignored in `.bandit` with a
   comment.

## 6. Extending CI (post-consolidation)

| Candidate | Value | Cost |
|---|---|---|
| `pytest --cov` | coverage on core/ | small |
| mypy on core/ | type drift catch | annotations exist partially |
| Artifact build job on tag | release EXEs without committing them | medium |
