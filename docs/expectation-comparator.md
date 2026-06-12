# Expectation Comparator

## Purpose

The comparator checks whether a `taxonomy-gate*.html` report matches the expectations for a generated scenario.

It is the second Testing Platform component after the parser.

## Inputs

The comparator needs:

1. A generated repository expectation manifest:

```text
generated-repos\<scenario-id>\TESTABLE_EXPECTATIONS.json
```

2. Either:

- a raw `taxonomy-gate*.html` report, or
- a parsed report JSON created by `python -m testing_platform parse-report`

## Compare Raw HTML

```powershell
python -m testing_platform compare --expectations generated-repos\whitebox.python.low_complexity\TESTABLE_EXPECTATIONS.json --html C:\path\to\taxonomy-gate.html --output reports\comparison.json
```

## Compare Parsed JSON

```powershell
python -m testing_platform compare --expectations generated-repos\whitebox.python.low_complexity\TESTABLE_EXPECTATIONS.json --parsed-report reports\parsed-report.json --output reports\comparison.json
```

## Checks

The comparator currently checks:

- expected taxonomy sections are present
- expected classifications are present
- actual `Result` values are in the allowed set
- actual `Coverage` percentages are within expected ranges

## Exit Codes

```text
0 = all checks passed
1 = one or more checks failed
```

## Output Shape

```json
{
  "scenario_id": "whitebox.python.low_complexity",
  "title": "Python low-complexity maintainable module",
  "status": "PASS",
  "checks": [
    {
      "name": "section:Control Flow Testing",
      "status": "PASS",
      "expected": "Control Flow Testing",
      "actual": ["Control Flow Testing"],
      "message": "Section 'Control Flow Testing' found."
    }
  ]
}
```

## Current Limitations

- It compares section, classification, result, and coverage expectations only.
- It does not yet compare overall `white_box_score_range` because the current HTML sample does not expose a single stable scenario-level score field.
- It uses exact classification names.

