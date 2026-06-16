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
- Include positive and negative White Box scenarios for complexity, API robustness, code duplication, lint/rule violations, statement coverage gaps, data flow gaps, and mutation weakness.
- Store generated repositories locally under `generated-repos/`.

## Quick Start

```powershell
python -m engine validate
python -m engine generate --scenario scenarios/whitebox/python_low_complexity.json
python -m engine generate-all
python -m engine list-scenarios
python -m testing_platform self-test --generated-root generated-repos
python -m testing_platform parse-report --html C:\path\to\taxonomy-gate.html
python -m testing_platform compare --expectations generated-repos\whitebox.python.low_complexity\TESTABLE_EXPECTATIONS.json --html C:\path\to\taxonomy-gate.html
python -m testing_platform discover-reports --reports-root reports\testable --output reports\report-map.json
python -m testing_platform run-validation --testable-reports-root reports\testable --output reports\validation-summary.json --render-report reports\validation-report.md
python -m testing_platform render-report --summary reports\validation-summary.json --output reports\validation-report.md
```

Generated repos are intentionally ignored by git.

## Local UI

```powershell
python -m ui_app.server
```

Open `http://127.0.0.1:8765` to generate repos, run self-tests, discover `taxonomy-gate` reports, validate results, and view the rendered report.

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

## Key Docs

- `docs/code-generation-engine-spec.md`
- `docs/user-manual.md`
- `docs/mvp-status.md`
- `docs/testable-output-contract.md`
- `docs/testing-platform-parser.md`
- `docs/expectation-comparator.md`
- `docs/validation-runner.md`
- `docs/report-discovery.md`
- `docs/ui-app.md`
- `docs/generated-repo-self-test.md`
- `docs/validation-report.md`
- `docs/whitebox-taxonomy-summary.md`
- `docs/whitebox-scenario-backlog.md`
