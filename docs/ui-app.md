# UI App

The local UI app is a dependency-free dashboard for the MVP workflow.

Start it from the repository root:

```powershell
python -m ui_app.server
```

Then open:

```text
http://127.0.0.1:8765
```

The UI can:

- list scenario definitions from `scenarios/`
- upload a code-generation workbook from `template_codegen/template.xlsx` format
- generate positive and negative scenario JSON files under `scenarios/generated/` from valid workbook rows
- generate repositories under `generated-repos/` from those generated scenario files
- run generated repository self-tests and inspect command-level evidence
- discover `taxonomy-gate*.html` reports from `reports/testable/<scenario-id>/`
- run validation and render `reports/validation-report.md`
- download the validation report as `reports/validation-report.xlsx`

The default testable.cc report folder is:

```text
reports/testable
```

For each scenario, place the corresponding testable.cc HTML report under:

```text
reports/testable/<scenario-id>/taxonomy-gate*.html
```


## Code Generation Upload

`Generate Code` now opens an `.xlsx` file picker. Select a workbook that follows:

```text
template_codegen/template.xlsx
```

The uploaded file is saved to:

```text
uploads/codegen/latest-template.xlsx
```

Template validation is implemented. The upload checks required headers, column order, at least one metric row, blank required row values, and duplicate `L5 Metric` values.

Row-to-scenario generation is implemented. Each valid metric row creates one positive and one negative scenario JSON file under `scenarios/generated/`, then generates matching repositories under `generated-repos/`.





## Self-Test Evidence

After `Self-Test Repos`, the UI shows one evidence card per generated repository. Each card includes:

- repository path
- final self-test status
- command names
- exact command arguments
- exit codes
- durations
- stdout or stderr preview

This proves the generated repositories compile and their included tests run before they are used as `testable.cc` inputs.
