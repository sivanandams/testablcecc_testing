# MVP Status

## Project Goal

Build a validation system for `testable.cc`.

`testable.cc` already exists and produces production launch confidence reports for code repositories. This project builds:

1. A Code Generation Engine that creates controlled code repositories.
2. A Testing Platform that runs those repositories through `testable.cc` and validates the report output.

## Target Product Workflow

The intended finished application should work like this:

1. Test user logs in.
2. User selects the target code language, such as Python, JavaScript, Java, or another supported language.
3. User selects code generation.
4. The Code Generation Engine creates positive and negative repositories for the selected language.
5. The generated code is uploaded to a source control provider such as GitHub, GitLab, or Bitbucket.
6. User links the generated repository in `testable.cc`.
7. `testable.cc` scans the repository and generates a `taxonomy-gate*.html` report.
8. The Testing Platform imports or receives the report.
9. The parser converts the report into normalized JSON.
10. The comparator validates actual `testable.cc` output against expected scenario behavior.
11. The app produces a final test report showing whether `testable.cc` generated the correct score/report behavior.

The current implementation is the backend/CLI foundation for this workflow. It is not yet the full login-based app.

## MVP Definition

The MVP is complete when we can:

1. Define positive and negative White Box scenarios.
2. Generate realistic Python mini repositories from those scenarios.
3. Upload generated repositories to a source control provider or otherwise make them available to `testable.cc`.
4. Run `testable.cc` against each generated repository.
5. Parse the generated `taxonomy-gate*.html` report.
6. Compare actual report values against expected scenario ranges.
7. Produce a pass/fail validation report for `testable.cc`.

For the product MVP, the app should also provide a simple user flow:

- login
- language selection
- code generation action
- repository upload/publish action
- report import or retrieval action
- final validation report view

## Completed

### Repository Setup

Status: Complete

The GitHub repository has been cloned locally and initialized with the first implementation structure.

### Architecture Documentation

Status: Complete

Created:

- `docs/architecture.md`
- `docs/code-generation-engine-spec.md`
- `docs/testable-output-contract.md`
- `docs/whitebox-taxonomy-summary.md`

These documents describe the validation flow, the generator design, the expected HTML output shape, and the White Box taxonomy focus areas.

### White Box XLSX Review

Status: Complete

The `White Box` sheet from `Testable_Strategy_Metrics_Mapping_v0.3-2.xlsx` was inspected.

The scenario model now accounts for:

- `Derivation`
- `Raw Measurement Formula`
- `Expected Value / Threshold`
- `Normalisation Formula (0-100)`
- `Execution Frequency`

### taxonomy-gate HTML Review

Status: Complete

A sample `taxonomy-gate*.html` report was inspected.

Observed report structure:

- `h1`: Taxonomy gate report
- `h2`: taxonomy sections
- `h3`: techniques
- tables with columns:
  - `Classification`
  - `Value`
  - `Execution status`
  - `Result`
  - `Coverage`

Observed result labels:

- `PASS`
- `WARN`
- `FAIL`

### Scenario Schema

Status: Complete

Created and updated:

- `schemas/scenario.schema.json`

The schema now supports:

- scenario metadata
- repository style
- metric targets
- derivation
- raw formula
- threshold
- normalisation formula
- execution frequency
- expected score model
- expected metric signals
- expected report behavior
- generated files

### Code Generation Engine CLI

Status: Complete

Implemented:

- `python -m engine list-scenarios`
- `python -m engine validate`
- `python -m engine generate`
- `python -m engine generate-all`

### Python Mini Repo Generation

Status: Complete for initial MVP slice

The engine generates realistic Python mini repositories under:

```text
generated-repos/
```

Each generated repository includes:

- source code
- test code
- Python project metadata
- `README.md`
- `TESTABLE_EXPECTATIONS.json`

### Initial White Box Scenarios

Status: Complete for initial MVP slice

Implemented scenarios:

```text
whitebox.python.low_complexity
whitebox.python.high_complexity
whitebox.python.api_robustness_gap
whitebox.python.duplication_clean
whitebox.python.duplication_copy_paste
whitebox.python.lint_clean
whitebox.python.lint_violations
whitebox.python.statement_coverage_complete
whitebox.python.statement_coverage_gap
whitebox.python.data_flow_safe
whitebox.python.data_flow_gap
whitebox.python.mutation_strong
whitebox.python.mutation_weak
```

Coverage:

- positive-control low-complexity code
- negative-control high-complexity code
- negative-control API robustness gap
- positive-control low-duplication code
- negative-control copy-paste duplication risk
- positive-control lint-clean static analysis code
- negative-control lint/rule violation risk
- positive-control high statement coverage code
- negative-control statement coverage gap
- positive-control safe data-flow coverage
- negative-control data-flow gap and dead data risk
- positive-control mutation-strong assertions
- negative-control mutation-weak broad assertions

### Language Selection

Status: Partially complete

Current state:

- Scenario schema supports language as a field.
- Python scenarios exist.

Pending:

- app/UI language selector
- JavaScript/TypeScript generators
- Java generators
- language-specific templates
- language-specific scenario packs

### Scenario Validation

Status: Complete

Validation command works:

```powershell
python -m engine validate
```

Current expected result:

```text
All scenarios are valid.
```

### Generator Verification

Status: Complete

Verified commands:

```powershell
python -m engine validate
python -m engine list-scenarios
python -m engine generate-all
python -m compileall engine
```

### Generated Repository Self-Test

Status: Complete for Python MVP slice

Implemented:

- `testing_platform/self_test.py`
- `python -m testing_platform self-test`
- runner integration that writes `self-test.json` per scenario

For Python generated repositories, the self-test runs:

- `python -m compileall src tests`
- `python -m pytest -q`

Purpose:

- prove generated repos are syntactically valid
- prove included tests run
- prevent invalid generated repos from being used to judge `testable.cc`

Pending hardening:

- language-specific self-test strategies for JavaScript/TypeScript and Java
- configurable test commands per scenario
- stricter expectations for intentional failing test scenarios if we add them later

## Pending

### Exact testable.cc Run Command

Status: Pending input

Needed from product owner:

- exact command to run `testable.cc` against a local repository
- required arguments
- output folder behavior
- whether the report filename is configurable or auto-generated

Example needed:

```powershell
testable.cc scan --repo generated-repos\whitebox.python.low_complexity --output reports
```

### Testing Platform Runner

Status: Complete for current no-command MVP slice

Implemented:

- `testing_platform/runner.py`
- `python -m testing_platform run-validation`

Current behavior:

- discovers scenarios
- generates repositories
- self-tests generated repositories
- reads a scenario-to-report map
- parses raw HTML reports when needed
- compares mapped reports to expectations
- writes a consolidated validation summary

Responsibilities:

- discover scenarios
- generate repositories
- invoke `testable.cc`
- collect `taxonomy-gate*.html`
- track run status
- store outputs under a predictable folder

Still pending:

- direct `testable.cc` invocation
- automatic report discovery after `testable.cc` runs

### Source Control Upload

Status: Not started

Needed for the target product workflow.

Responsibilities:

- create generated repositories remotely
- support GitHub first, then GitLab and Bitbucket
- push generated code
- preserve scenario id and expectation manifest in the repository
- return repository URL for use in `testable.cc`
- manage provider credentials securely

Suggested first implementation:

- GitHub only
- one generated repo per scenario or one branch per scenario
- use a configurable organization/user and repository prefix

### App Login and User Interface

Status: Partially complete

Needed for the target user workflow.

Responsibilities:

- user login
- language selection
- generate-code action
- repository upload status
- report upload/import
- validation status
- final report view

Implemented:

- local browser UI served by `python -m ui_app.server`
- scenario queue view
- generate-code action
- generated repo self-test action
- report discovery action
- validation and report rendering action
- simple Markdown report preview

Pending:

- login
- language selector
- scenario picker
- source control upload status
- direct report upload widget

### testable.cc Handoff

Status: Pending input and design

The user has clarified that `testable.cc` will be run by linking it to the generated Git repository.

Pending decisions:

- whether this validation app only provides the generated repo URL
- whether this validation app can trigger `testable.cc`
- whether reports are uploaded manually, downloaded from `testable.cc`, or received through an API/webhook

### taxonomy-gate HTML Parser

Status: Complete for initial MVP slice

Implemented:

- `testing_platform/taxonomy_parser.py`
- `python -m testing_platform parse-report`

Responsibilities:

- parse run metadata
- parse sections
- parse techniques
- parse metric rows
- extract classification, value, result, coverage, and evidence
- normalize report rows into machine-readable JSON

Remaining hardening:

- improve evidence splitting for non-Python files
- add parser unit tests with stable HTML fixtures
- handle future report format changes

### Expectation Comparator

Status: Complete for initial MVP slice

Implemented:

- `testing_platform/comparator.py`
- `python -m testing_platform compare`

Responsibilities:

- load `TESTABLE_EXPECTATIONS.json`
- compare expected sections with actual sections
- compare expected classifications with actual rows
- compare allowed result labels
- compare coverage ranges
- produce pass/fail outcome per scenario

Remaining hardening:

- add unit tests with fixed parsed-report fixtures
- support score-level comparison once `testable.cc` exposes stable score fields
- improve fuzzy classification matching if report labels change

### MVP Validation Report

Status: Complete for JSON and simple Markdown report slice

Implemented by:

- `python -m testing_platform run-validation`
- `python -m testing_platform render-report`
- `python -m testing_platform run-validation --testable-reports-root ... --render-report ...`

Output should include:

- scenario id
- generated repo path
- testable report path
- pass/fail status
- missing sections
- missing classifications
- score mismatches
- coverage mismatches
- raw evidence summary

Current output includes JSON validation summary and a simple Markdown validation report.

### More White Box Scenario Coverage

Status: Deferred to backlog

Tracked in:

- `docs/whitebox-scenario-backlog.md`

### Scenario Template System

Status: Pending

Current scenarios store generated files directly inside JSON.

For scale, we should add templates so scenarios can be cleaner and reusable.

Potential structure:

```text
templates/
  python/
    fastapi_service/
    cli_app/
    package_library/
```

### Local Test Execution of Generated Repos

Status: Complete for Python MVP slice

The platform runs generated repo self-tests through:

```powershell
python -m testing_platform self-test --generated-root generated-repos
```

This confirms generated repos are syntactically and behaviorally valid before sending them to `testable.cc`.

### GitHub Push / Commit

Status: Pending user decision

Current work is local until committed and pushed.

Suggested commit:

```powershell
git add .
git commit -m "Build initial testable.cc code generation engine"
git push origin main
```

## Recommended Next Steps

1. Use the local UI to record the MVP demo.
2. Decide the first source control provider flow. Recommendation: GitHub first.
3. Implement generated-repo publishing to GitHub.
4. Decide report return flow from `testable.cc`: manual upload, file path, API, or webhook.
5. Use `docs/whitebox-scenario-backlog.md` for remaining scenario expansion after the MVP demo.

## MVP Completion Estimate

Current MVP completion:

```text
Code Generation Engine foundation: 85%
Testing Platform: 78%
End-to-end CLI MVP: 80%
Target app workflow MVP: 48%
```

The largest remaining product gaps are source control upload, app UI/login, and the report handoff from `testable.cc` back into this validation app.
