# Code Generation Engine Spec

## Scope

The engine generates realistic Python mini repositories that act as controlled test fixtures for `testable.cc`.

It does not test customer code. It creates known-good and known-bad repositories so we can validate whether `testable.cc` produces the expected White Box score behavior.

## Scenario Model

Each scenario file defines:

- repository style: currently `mini_repo`
- target language: currently `python`
- White Box metric targets from the XLSX taxonomy
- derivation, raw measurement formula, threshold, and 0-100 normalisation for each targeted metric
- expected score model using ranges and labels
- expected metric-level signals
- expected report behavior for the future `taxonomy-gate` HTML parser
- files to write into the generated repository

## Expected Score Model

Use ranges and qualitative labels, not exact scores.

Example:

```json
{
  "white_box_score_range": [75, 100],
  "expected_label": "good",
  "confidence": "high"
}
```

This makes the validation robust while `testable.cc` formulas, thresholds, and weighting evolve.

## Positive and Negative Controls

Positive-control repos should be:

- simple
- deterministic
- maintainable
- well tested
- low duplication
- low lint risk
- low branch/path risk

Negative-control repos should intentionally include one or more known problems:

- branch explosion
- nested conditionals
- partial test coverage
- unreachable logic
- missing boundary checks
- weak input validation
- unused or dead data
- duplicated logic

## Metric Target Contract

Every `metric_targets` item must include the calculation contract from the White Box sheet:

```json
{
  "testing_type": "Control Flow Testing",
  "technique": "Branch Coverage",
  "classification": "Decision Outcome Verification",
  "metric": "Branch Coverage %",
  "derivation": "Branch Coverage % = percent_branches_covered",
  "raw_measurement_formula": "Branch Coverage % = (Branches Hit / Total Branches) * 100",
  "expected_value_threshold": ">= 70% branch coverage",
  "normalisation_formula": "Score = Branch Coverage % [gate at 70%]",
  "execution_frequency": "Every Commit / PR",
  "intent": "positive_control"
}
```

The engine uses these fields to design positive and negative fixtures. The later Testing Platform will use the same fields to decide whether a `taxonomy-gate` report passes the scenario expectation.

## Future Engine Layers

1. Scenario loader.
2. Template renderer.
3. Repository writer.
4. Manifest writer.
5. Optional local quality probes.
6. Optional Git publisher.

For now, scenario JSON contains explicit files. Later, scenarios can be generated from reusable templates.
