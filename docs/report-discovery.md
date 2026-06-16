# Report Discovery

## Purpose

`discover-reports` builds a report map from real `testable.cc` HTML outputs.

This avoids manually writing `reports/report-map.json`.

## Required Folder Layout

Save `testable.cc` reports like this:

```text
reports/testable/
  whitebox.python.low_complexity/
    taxonomy-gate-abc.html
  whitebox.python.high_complexity/
    taxonomy-gate-def.html
```

The folder name must match the scenario id.

## Command

```powershell
python -m testing_platform discover-reports --reports-root reports\testable --output reports\report-map.json
```

## Output

```json
{
  "whitebox.python.low_complexity": "reports/testable/whitebox.python.low_complexity/taxonomy-gate-abc.html",
  "whitebox.python.high_complexity": "reports/testable/whitebox.python.high_complexity/taxonomy-gate-def.html"
}
```

If multiple `taxonomy-gate*.html` files exist in the same scenario folder, the newest one is selected.

## Combined Validation

`run-validation` can call discovery automatically:

```powershell
python -m testing_platform run-validation --testable-reports-root reports\testable --output reports\validation-summary.json --render-report reports\validation-report.md
```
