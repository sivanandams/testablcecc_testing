# White Box Scenario Backlog

## Purpose

The White Box sheet has 100+ testing type and technique rows. We will not block the MVP on full coverage.

This backlog keeps pending expansion organized.

## Current MVP Coverage

Implemented Python scenario families:

- Structural / cyclomatic complexity
- Cognitive complexity / maintainability
- API robustness and input validation
- Code duplication
- Lint and rule violations
- Statement coverage
- Data flow all-defs/all-uses
- Mutation testing

## Pending Queue

### P1: Remaining White Box Catalog

- Extract all White Box rows into `taxonomy/whitebox_metrics.json`.
- Create `taxonomy/whitebox_coverage_matrix.json`.
- Add a CLI command to report coverage progress.

### P2: Code Churn / Development Process

- Create scenarios that simulate changed files or commit metadata.
- May require generated git history.

### P3: Dependency Risk / SCA

- Create safe and vulnerable dependency manifests.
- Decide which package ecosystems to support first.

### P4: CI/CD and Reporting Rows

- Create scenarios for pipeline gate pass/fail, report completeness, configuration handling.

### P5: Security White-Box Expansion

- Add more SAST patterns beyond the current API/input-validation coverage.

### P6: More Languages

- JavaScript / TypeScript
- Java
- Other languages later

## Rule

Each new scenario should declare:

- positive or negative intent
- exact metric targets
- derivation
- raw measurement formula
- expected threshold
- normalisation formula
- report expectations

