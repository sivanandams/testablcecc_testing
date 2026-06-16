# Validation Report

## Purpose

The validation report is the human-readable output of the Testing Platform.

It is intentionally simple for the MVP.

## Command

```powershell
python -m testing_platform render-report --summary reports\validation-summary.json --output reports\validation-report.md
```

Or render directly from validation:

```powershell
python -m testing_platform run-validation --testable-reports-root reports\testable --output reports\validation-summary.json --render-report reports\validation-report.md
```

## Report Columns

| Column | Meaning |
| --- | --- |
| Scenario | Scenario id used for validation |
| Generated Code | Generated repository path that was tested by `testable.cc` |
| Expected Result | Expected classifications, allowed result labels, and coverage ranges |
| Actual testable.cc Result | Actual result labels and coverage values parsed from `taxonomy-gate` |
| Final | Final comparator status for the scenario |

## Inputs

The renderer reads:

- `reports/validation-summary.json`
- each scenario `TESTABLE_EXPECTATIONS.json`
- parsed report JSON paths referenced by the validation summary
- comparison JSON paths referenced by the validation summary

## Output

The renderer writes:

```text
reports/validation-report.md
```

The Markdown report is suitable for MVP review and demo recording.
