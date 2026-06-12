# Testing Platform Parser

## Purpose

The parser converts a saved `taxonomy-gate*.html` report from `testable.cc` into normalized JSON.

This is the first Testing Platform component. It can be used independently before the full automated runner exists.

## Command

```powershell
python -m testing_platform parse-report --html C:\path\to\taxonomy-gate-<run-id>.html
```

Write the parsed result to a file:

```powershell
python -m testing_platform parse-report --html C:\path\to\taxonomy-gate-<run-id>.html --output reports\parsed-report.json
```

## Output Shape

```json
{
  "title": "Taxonomy gate report ...",
  "metadata": {
    "Run ID": "...",
    "Repo name": "...",
    "Branch name": "..."
  },
  "tables": [
    {
      "section": "Control Flow Testing",
      "technique": "Branch Coverage",
      "rows": [
        {
          "classification": "Decision Outcome Verification",
          "value": "1/100>= 80",
          "execution_status": "...",
          "result": "FAIL",
          "coverage": 1,
          "evidence": []
        }
      ]
    }
  ]
}
```

## Current Limitations

- Evidence extraction is optimized for Python file references.
- The parser assumes the current table columns from the sample report:
  - `Classification`
  - `Value`
  - `Execution status`
  - `Result`
  - `Coverage`
- The parser does not compare actual values to expectations. Use `python -m testing_platform compare` for that.
