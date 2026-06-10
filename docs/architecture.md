# Architecture

## Goal

The purpose of this project is to test whether `testable.cc` produces correct production launch confidence scores for controlled input repositories.

`testable.cc` already exists. This project builds the surrounding validation system.

## Flow

```mermaid
flowchart LR
  A["Code Generation Engine"] --> B["Generated Test Repositories"]
  B --> C["testable.cc"]
  C --> D["Testing Platform"]
  D --> E["Score Validation Report"]
```

## Phase 1: Code Generation Engine

The engine generates small repositories where the expected White Box signals are known in advance.

Each scenario defines:

- language and framework
- generated files
- metric intent
- expected scoring signals
- validation notes

The generated repository also includes a `TESTABLE_EXPECTATIONS.json` manifest so the later Testing Platform can compare `testable.cc` output against the intended behavior.

## Phase 2: Testing Platform

The platform will:

1. Discover scenarios.
2. Generate or refresh repos.
3. Run `testable.cc` against each generated repo.
4. Parse the `testable.cc` output.
5. Compare actual results with the scenario expectations.
6. Produce pass/fail reports and score drift history.

## White Box Metric Families

The first scenarios are aligned to the White Box sheet categories:

- structural/cyclomatic complexity
- branch and condition coverage needs
- path coverage
- maintainability impact
- dead code and unreachable branches
- API robustness
- test complexity and detectability
- runtime cognitive load

