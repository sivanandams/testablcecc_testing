# Generated Repository Self-Test

## Purpose

Generated repositories must be valid before they are used to test `testable.cc`.

The self-test checks generated repositories independently of `testable.cc`.

## Commands

Self-test one generated repo:

```powershell
python -m testing_platform self-test --repo generated-repos\whitebox.python.low_complexity --output reports\self-tests\whitebox.python.low_complexity\self-test.json
```

Self-test all generated repos:

```powershell
python -m testing_platform self-test --generated-root generated-repos
```

## Python Checks

For Python repositories, the self-test runs:

```powershell
python -m compileall src tests
python -m pytest -q
```

## Output

The self-test JSON includes:

- repo path
- language
- overall status
- command name
- command arguments
- exit code
- duration
- stdout
- stderr

## Runner Integration

`python -m testing_platform run-validation` runs the self-test for every generated repo before comparing reports.

If a generated repo fails self-test, that scenario is marked as `FAIL` and report comparison is skipped for that scenario.

