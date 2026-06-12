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

## Command

```powershell
python -m testing_platform run-validation --report-map testing_platform\fixtures\report-map.sample.json --output reports\validation-summary.json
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
