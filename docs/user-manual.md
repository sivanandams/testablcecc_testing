# User Manual

## Purpose

This project is used to test whether `testable.cc` produces correct White Box scoring behavior.

`testable.cc` is the application under test. This repository generates controlled Python mini repositories with known positive and negative code-quality characteristics. Those generated repositories are then scanned by `testable.cc`, and the resulting `taxonomy-gate*.html` report is compared against the expected behavior declared by each scenario.

## Target User Workflow

The intended finished product is an app-based workflow:

1. Test user logs in to this validation app.
2. User selects a code language, such as Python, JavaScript, Java, or another supported language.
3. User selects code generation.
4. The Code Generation Engine creates positive and negative test repositories for the selected language.
5. The generated code is uploaded to a source control repository such as GitHub, GitLab, or Bitbucket.
6. User runs `testable.cc` by linking it to the generated repository.
7. `testable.cc` generates a `taxonomy-gate*.html` report.
8. This validation app imports or receives the report.
9. The Testing Platform parses the report.
10. The comparator validates actual `testable.cc` output against the expected scenario contract.
11. The app produces a final test report showing whether `testable.cc` behaved correctly.

Target flow:

```text
Login
-> select language
-> generate code
-> upload generated repo
-> run testable.cc against generated repo
-> collect taxonomy-gate report
-> parse report
-> compare against expectations
-> produce validation report
```

## Current MVP Scope

The current implementation supports:

- Python mini repository generation.
- White Box positive and negative scenarios.
- Scenario validation.
- Generation of `TESTABLE_EXPECTATIONS.json` inside each generated repository.
- Self-testing generated Python repositories before `testable.cc` validation.
- Parsing a saved `taxonomy-gate*.html` report into normalized JSON.
- Comparing parsed or raw `taxonomy-gate*.html` reports against scenario expectations.
- Manual execution of `testable.cc` against generated repositories.

The current implementation has both CLI commands and a local MVP browser UI. Login, language selection, repository upload, and direct `testable.cc` handoff are not implemented yet.

## Prerequisites

Install or have access to:

- Python 3.10 or newer.
- `testable.cc`.
- This repository cloned locally.

From a terminal:

```powershell
cd C:\path\to\testablcecc_testing
```

## Repository Layout

```text
engine/
  Code Generation Engine implementation.

scenarios/
  Scenario blueprints. These are not the generated repos themselves.

generated-repos/
  Local generated repositories. These are used as input to testable.cc.
  This folder is ignored by git and can be recreated any time.

schemas/
  JSON schema for scenario definitions.

docs/
  Project documentation.
```

## Important Concept

`scenarios/` contains blueprints.

`generated-repos/` contains the actual generated Python code repositories that should be passed into `testable.cc`.

Flow:

```text
scenario JSON -> Code Generation Engine -> generated mini repo -> testable.cc -> taxonomy-gate HTML report
```

In the final app, `generated mini repo` will be pushed to a real source control provider before `testable.cc` scans it.

## Step 1: List Available Scenarios

Optional UI path:

```powershell
python -m ui_app.server
```

Open:

```text
http://127.0.0.1:8765
```

The UI lists the current scenario queue and lets you run the same MVP workflow from the browser.

CLI path:

Run:

```powershell
python -m engine list-scenarios
```

Current scenarios:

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

Current language support:

```text
Python only
```

Planned language support:

```text
Python
JavaScript / TypeScript
Java
Other languages later
```

## Step 2: Validate Scenario Definitions

Run:

```powershell
python -m engine validate
```

Expected output:

```text
All scenarios are valid.
```

This checks whether every scenario contains the required fields:

- metric target
- derivation
- raw measurement formula
- expected value or threshold
- normalisation formula
- execution frequency
- expected score model
- report expectations
- generated files

## Step 3: Generate Test Repositories

Generate all scenarios:

```powershell
python -m engine generate-all
```

Generate one scenario:

```powershell
python -m engine generate --scenario scenarios/whitebox/python_low_complexity.json
```

Generated repositories are created under:

```text
generated-repos/
```

Example:

```text
generated-repos/
  whitebox.python.low_complexity/
  whitebox.python.high_complexity/
  whitebox.python.api_robustness_gap/
```

## Step 4: Inspect a Generated Repository

Each generated repository contains:

- source code
- tests
- project metadata
- `TESTABLE_EXPECTATIONS.json`

Example:

```powershell
Get-Content generated-repos\whitebox.python.low_complexity\TESTABLE_EXPECTATIONS.json
```

`TESTABLE_EXPECTATIONS.json` is the contract that says what `testable.cc` should broadly report for that repo.

It includes:

- scenario id
- language
- target White Box metric rows
- derivation
- raw formula
- threshold
- normalisation formula
- positive or negative intent
- expected report sections
- expected result labels and coverage ranges

## Step 5: Self-Test Generated Repositories

Before sending generated code to `testable.cc`, run the generated repository self-test.

Self-test one generated repository:

```powershell
python -m testing_platform self-test --repo generated-repos\whitebox.python.low_complexity --output reports\self-tests\whitebox.python.low_complexity\self-test.json
```

Self-test all generated repositories:

```powershell
python -m testing_platform self-test --generated-root generated-repos
```

For Python repositories, the self-test runs:

- `python -m compileall src tests`
- `python -m pytest -q`

The self-test writes JSON containing each command, exit code, duration, stdout, and stderr.

## Step 6: Run testable.cc Manually

Use the generated repo as input to `testable.cc`.

The exact command depends on how `testable.cc` is installed and invoked in your environment.

Placeholder command:

```powershell
testable.cc scan --repo generated-repos\whitebox.python.low_complexity --output reports
```

Expected output from `testable.cc`:

```text
taxonomy-gate-<run-id>.html
```

Repeat for each generated repository.

In the finished app workflow, this step changes:

1. The generated repository is uploaded to GitHub, GitLab, or Bitbucket.
2. The user links that repository inside `testable.cc`.
3. `testable.cc` scans the linked repository.
4. The resulting `taxonomy-gate*.html` report is made available to this validation app.

## Step 7: Compare the Report Manually

Open the generated `taxonomy-gate*.html` report and compare it with the generated repository manifest:

```text
generated-repos\<scenario-id>\TESTABLE_EXPECTATIONS.json
```

For a positive-control scenario, `testable.cc` should generally produce passing or high-range results for the targeted classifications.

For a negative-control scenario, `testable.cc` should generally produce warning or failing results for the targeted classifications.

## Step 8: Parse a taxonomy-gate HTML Report

After `testable.cc` creates a report, parse it into JSON:

```powershell
python -m testing_platform parse-report --html C:\path\to\taxonomy-gate-<run-id>.html --output reports\parsed-report.json
```

To print JSON directly to the terminal:

```powershell
python -m testing_platform parse-report --html C:\path\to\taxonomy-gate-<run-id>.html
```

The normalized JSON includes:

- report title
- run metadata
- taxonomy sections
- techniques
- classifications
- values
- execution status
- result labels
- coverage percentages
- evidence references where available

## Step 9: Compare a Report Against Expectations

Compare a raw HTML report directly:

```powershell
python -m testing_platform compare --expectations generated-repos\whitebox.python.low_complexity\TESTABLE_EXPECTATIONS.json --html C:\path\to\taxonomy-gate-<run-id>.html --output reports\comparison.json
```

Or compare a previously parsed report:

```powershell
python -m testing_platform compare --expectations generated-repos\whitebox.python.low_complexity\TESTABLE_EXPECTATIONS.json --parsed-report reports\parsed-report.json --output reports\comparison.json
```

The comparator checks:

- expected sections exist
- expected classifications exist
- actual result labels are in the allowed set
- actual coverage percentages are inside expected ranges

The command exits with:

- `0` when all checks pass
- `1` when any check fails

## Step 10: Run MVP Validation Summary

Use a report map to connect scenario ids to existing reports.

Recommended folder layout for real `testable.cc` reports:

```text
reports/testable/
  whitebox.python.low_complexity/
    taxonomy-gate-abc.html
  whitebox.python.high_complexity/
    taxonomy-gate-def.html
```

Build the report map automatically:

```powershell
python -m testing_platform discover-reports --reports-root reports\testable --output reports\report-map.json
```

The generated map looks like:

```json
{
  "whitebox.python.low_complexity": "reports/whitebox.python.low_complexity/taxonomy-gate.html"
}
```

Run:

```powershell
python -m testing_platform run-validation --report-map reports\report-map.json --output reports\validation-summary.json
```

Recommended combined command:

```powershell
python -m testing_platform run-validation --testable-reports-root reports\testable --output reports\validation-summary.json --render-report reports\validation-report.md
```

The runner generates scenario repositories, runs generated-repo self-tests, parses mapped reports when needed, runs the comparator, and writes one summary JSON.

This is the CLI equivalent of the future app's final validation-report step.

UI path:

1. Start `python -m ui_app.server`.
2. Open `http://127.0.0.1:8765`.
3. Confirm the report folder is `reports/testable`.
4. Select `Discover Reports`.
5. Select `Validate & Render`.

The UI updates the scenario counts, mapped report count, final status, and rendered report preview.

## Step 11: Render a Simple Validation Report

Render the JSON validation summary into a simple Markdown report:

```powershell
python -m testing_platform render-report --summary reports\validation-summary.json --output reports\validation-report.md
```

If you used `--render-report` with `run-validation`, this step is already done.

The report shows:

- generated code path
- expected result
- actual `testable.cc` result from the parsed report
- final pass/fail summary

From the UI, use `Download Excel` in the Validation Report card to download the same report as an `.xlsx` workbook.

## Scenario Meanings

### whitebox.python.low_complexity

Positive control.

This scenario should score well for:

- structural simplicity
- branch coverage
- maintainability
- low technical debt

### whitebox.python.high_complexity

Negative control.

This scenario is intentionally branch-heavy and partially tested. It should expose:

- high complexity
- path coverage gaps
- human cognitive load
- unreachable or dead logic

### whitebox.python.api_robustness_gap

Negative control.

This scenario intentionally has incomplete input validation and weak boundary handling. It should expose:

- input validation risk
- exception path gaps
- null and boundary flow risk

### whitebox.python.duplication_clean

Positive control.

This scenario centralizes shared validation logic and should score well for:

- structural cleanliness
- low duplication
- low synchronization risk
- maintainability

### whitebox.python.duplication_copy_paste

Negative control.

This scenario intentionally repeats similar validation and tax calculation logic across modules. It should expose:

- duplicated business rules
- redundancy localization
- multi-point failure probability
- synchronization and maintainability risk

### whitebox.python.lint_clean

Positive control.

This scenario uses clear names, simple functions, and no intentional unused variables. It should score well for:

- lint violation density
- unused variable detection
- naming convention validation
- complexity rule detection

### whitebox.python.lint_violations

Negative control.

This scenario intentionally includes unused variables, weak naming, and nested/long control flow. It should expose:

- rule violation density
- unused variable risk
- naming convention issues
- complexity threshold breaches
- aggregated hotfile risk

### whitebox.python.statement_coverage_complete

Positive control.

This scenario has focused tests that exercise the production statements. It should score well for:

- unit testing support
- coverage gap analysis
- statement coverage percentage

### whitebox.python.statement_coverage_gap

Negative control.

This scenario intentionally leaves multiple production functions and statements unexecuted by tests. It should expose:

- dead code or unexecuted logic
- statement coverage gaps
- low test completeness
- partial basic logic validation

### whitebox.python.data_flow_safe

Positive control.

This scenario exercises definitions and uses with safe null/boundary handling. It should score well for:

- all-defs coverage
- all-uses verification
- null and boundary flow safety

### whitebox.python.data_flow_gap

Negative control.

This scenario intentionally includes unused definitions, partial data-use testing, and an unguarded nullable flow. It should expose:

- dead data
- partial use coverage gaps
- unsafe null/boundary data flow

### whitebox.python.mutation_strong

Positive control.

This scenario uses precise boundary and semantic assertions. It should score well for:

- logic error sensitivity
- test rigor
- boundary mutant detection

### whitebox.python.mutation_weak

Negative control.

This scenario executes code but uses broad assertions that allow many logic changes to survive. It should expose:

- weak assertion strength
- likely surviving mutants
- boundary mutant weakness

## Current Manual Acceptance Check

For each scenario:

1. Generate the repo.
2. Run the generated repo self-test.
3. Run `testable.cc`.
4. Confirm a `taxonomy-gate*.html` file is produced.
5. Check relevant sections exist in the report.
6. Check targeted classifications show expected result labels and score ranges.
7. Parse the report into JSON for easier inspection.
8. Run the comparator against the scenario expectations.
9. Run the validation summary command when multiple scenarios have reports.
10. Render the simple validation report.

## Future Automated Flow

After the Testing Platform is implemented, the intended command will look like:

```powershell
python -m platform_runner run-all --testable-command "<testable.cc command>"
```

The platform will:

1. Generate all repos.
2. Self-test generated repos.
3. Upload generated repos to the configured source control provider.
4. Wait for the user or automation to run `testable.cc` against each generated repo.
5. Collect or import the `taxonomy-gate*.html` report.
6. Discover reports with `discover-reports`.
7. Parse the `taxonomy-gate*.html` report using the existing parser.
8. Compare actual results to `TESTABLE_EXPECTATIONS.json` using the existing comparator.
9. Produce an MVP validation report using `render-report`.

## Product Features Still Needed

To match the target user workflow, the app still needs:

- login/authentication
- language selection UI
- scenario selection UI
- richer code generation controls in the app
- GitHub/GitLab/Bitbucket repository publishing
- source control credentials and permissions model
- testable.cc report import or retrieval flow
- final human-readable validation report screen

