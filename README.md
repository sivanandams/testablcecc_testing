# testablcecc_testing

Validation system for `testable.cc`.

This repository will contain two related systems:

1. **Code Generation Engine**: creates controlled synthetic repositories with known code-quality characteristics.
2. **Testing Platform**: runs those repositories through `testable.cc` and validates whether the produced scores match expectations.

The first implementation slice focuses on the Code Generation Engine for White Box scenarios.

## Current Scope

- Generate deterministic Python sample repositories.
- Describe each generated repo with a scenario JSON file.
- Encode expected metric signals such as low complexity, high complexity, branch coverage need, dead code, and maintainability risk.
- Store generated repositories locally under `generated-repos/`.

## Quick Start

```powershell
python -m engine generate --scenario scenarios/whitebox/python_low_complexity.json
python -m engine list-scenarios
```

Generated repos are intentionally ignored by git.

## Repository Layout

```text
docs/
  architecture.md
engine/
  __main__.py
  generator.py
  models.py
scenarios/
  whitebox/
schemas/
  scenario.schema.json
generated-repos/
```

