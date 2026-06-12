# testable.cc Output Contract

`testable.cc` produces an HTML report whose filename starts with `taxonomy-gate`.

The sample report has this structure:

- document title: `Taxonomy gate report`
- run metadata table
- one section per taxonomy area, rendered as `h2`
- one subsection per technique, rendered as `h3`
- metric tables with columns:
  - `Classification`
  - `Value`
  - `Execution status`
  - `Result`
  - `Coverage`

Observed result labels include:

- `PASS`
- `WARN`
- `FAIL`

Observed taxonomy sections relevant to White Box scenarios include:

- `Structural Analysis`
- `Readability / Maintainability`
- `Code Quality Auditing`
- `Static Code Analysis`
- `Security White-box Testing`
- `Control Flow Testing`
- `Mutation Testing`
- `Test Regression/Coverage Analysis`
- `Data Flow Testing`
- `Development Process Analysis`

## Testing Platform Implication

The Testing Platform should parse the HTML report into a normalized result model:

```json
{
  "run_id": "string",
  "repo_name": "string",
  "branch_name": "string",
  "sections": [
    {
      "section": "Control Flow Testing",
      "technique": "Branch Coverage",
      "rows": [
        {
          "classification": "Decision Outcome Verification",
          "value": "1/100>=80",
          "result": "FAIL",
          "coverage": 1,
          "evidence": []
        }
      ]
    }
  ]
}
```

For the Code Generation Engine, each generated repository includes `TESTABLE_EXPECTATIONS.json`. The later Testing Platform will compare this manifest against the parsed report.

