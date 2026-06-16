# MVP Validation Runner

## Purpose

The validation runner ties together the current MVP components:

1. Generate scenario repositories.
2. Self-test generated repositories.
3. Locate existing `taxonomy-gate` reports or parsed report JSON files.
4. Parse raw HTML reports when needed.
5. Compare reports against `TESTABLE_EXPECTATIONS.json`.
6. Write one validation summary.

The runner does not yet invoke `testable.cc` directly. That will be added after the exact `testable.cc` command is available.

## Report Map

Until `testable.cc` invocation is automated, provide a report map JSON file.

Example:

```json
{
  "whitebox.python.low_complexity": "reports/whitebox.python.low_complexity/taxonomy-gate.html"
}
```

The value can point to:

- raw `taxonomy-gate*.html`
- parsed report JSON from `python -m testing_platform parse-report`

## Discover Reports

The platform can build the report map automatically when reports are saved with this folder layout:

```text
reports/testable/
  <scenario-id>/
    taxonomy-gate-<run-id>.html
```

Command:

```powershell
python -m testing_platform discover-reports --reports-root reports\testable --output reports\report-map.json
```

If a scenario folder contains multiple `taxonomy-gate*.html` files, the newest file is used.

## Command

```powershell
python -m testing_platform run-validation --report-map testing_platform\fixtures\report-map.sample.json --output reports\validation-summary.json
```

Recommended command when real `testable.cc` reports are saved under `reports\testable`:

```powershell
python -m testing_platform run-validation --testable-reports-root reports\testable --output reports\validation-summary.json --render-report reports\validation-report.md
```

Use `--no-generate` if generated repositories already exist and should not be recreated:

```powershell
python -m testing_platform run-validation --no-generate --report-map reports\report-map.json
```

## Output

The runner writes a summary like:

```json
{
  "status": "FAIL",
  "total": 3,
  "passed": 1,
  "failed": 0,
  "skipped": 2,
  "results": [
    {
      "scenario_id": "whitebox.python.low_complexity",
      "self_test_status": "PASS",
      "status": "PASS",
      "message": "Comparison complete."
    }
  ]
}
```

The overall status is `PASS` only when all scenarios pass and none are skipped.

## Current Limitations

- Does not invoke `testable.cc`.
- Requires a report map for available reports.
- Produces JSON summary only. A human-friendly Markdown/HTML report can be added later.
