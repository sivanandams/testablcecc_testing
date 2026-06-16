from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def render_validation_report(summary_path: Path, output_path: Path) -> Path:
    summary = _load_json(summary_path)

    lines = [
        "# testable.cc Validation Report",
        "",
        "## Summary",
        "",
        f"- Final status: **{summary.get('status', 'UNKNOWN')}**",
        f"- Total scenarios: {summary.get('total', 0)}",
        f"- Passed: {summary.get('passed', 0)}",
        f"- Failed: {summary.get('failed', 0)}",
        f"- Skipped: {summary.get('skipped', 0)}",
        "",
        "## Results",
        "",
        "| Scenario | Generated Code | Expected Result | Actual testable.cc Result | Final |",
        "| --- | --- | --- | --- | --- |",
    ]

    failed_sections: list[str] = []
    for result in summary.get("results", []):
        row = _build_result_row(result)
        lines.append(
            "| {scenario} | {generated_code} | {expected} | {actual} | {final} |".format(
                scenario=_escape(row["scenario"]),
                generated_code=_escape(row["generated_code"]),
                expected=_escape(row["expected"]),
                actual=_escape(row["actual"]),
                final=_escape(row["final"]),
            )
        )
        if row["failed_checks"]:
            failed_sections.append(_render_failed_checks(row["scenario"], row["failed_checks"]))

    if failed_sections:
        lines.extend(["", "## Failed Checks", ""])
        lines.extend(failed_sections)

    lines.extend(
        [
            "",
            "## Notes",
            "",
            "- Generated Code points to the generated repository used as input for `testable.cc`.",
            "- Expected Result is loaded from `TESTABLE_EXPECTATIONS.json`.",
            "- Actual Result is loaded from the parsed `taxonomy-gate` report when available.",
            "- Final is the comparator outcome for that scenario.",
            "",
        ]
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(lines), encoding="utf-8")
    return output_path


def _build_result_row(result: dict[str, Any]) -> dict[str, Any]:
    expectations = _safe_load_json(result.get("expectations_path"))
    parsed_report = _safe_load_json(result.get("parsed_report_path"))
    comparison = _safe_load_json(result.get("comparison_path"))

    return {
        "scenario": result.get("scenario_id", ""),
        "generated_code": result.get("generated_repo", ""),
        "expected": _summarize_expected(expectations),
        "actual": _summarize_actual(parsed_report, expectations),
        "final": result.get("status", "UNKNOWN"),
        "failed_checks": _failed_checks(comparison),
    }


def _summarize_expected(expectations: dict[str, Any] | None) -> str:
    if not expectations:
        return "No expectations"

    classifications = expectations.get("report_expectations", {}).get("classifications", {})
    if not classifications:
        return "No report expectations"

    parts = []
    for name, expected in list(classifications.items())[:3]:
        result = "/".join(expected.get("result", []))
        coverage = expected.get("coverage_range", [])
        coverage_text = f"{coverage[0]}-{coverage[1]}" if len(coverage) == 2 else "n/a"
        parts.append(f"{name}: {result}, coverage {coverage_text}")

    remaining = len(classifications) - len(parts)
    if remaining > 0:
        parts.append(f"+{remaining} more")
    return "<br>".join(parts)


def _summarize_actual(
    parsed_report: dict[str, Any] | None,
    expectations: dict[str, Any] | None,
) -> str:
    if not parsed_report:
        return "No parsed report"

    expected_names = set(
        (expectations or {})
        .get("report_expectations", {})
        .get("classifications", {})
        .keys()
    )
    actual_rows = []
    for table in parsed_report.get("tables", []):
        for row in table.get("rows", []):
            if not expected_names or row.get("classification") in expected_names:
                actual_rows.append(row)

    if not actual_rows:
        return "No matching actual rows"

    parts = []
    for row in actual_rows[:3]:
        coverage = row.get("coverage")
        coverage_text = f"{coverage}" if coverage is not None else "n/a"
        parts.append(f"{row.get('classification')}: {row.get('result')}, coverage {coverage_text}")

    remaining = len(actual_rows) - len(parts)
    if remaining > 0:
        parts.append(f"+{remaining} more")
    return "<br>".join(parts)


def _failed_checks(comparison: dict[str, Any] | None) -> list[dict[str, Any]]:
    if not comparison:
        return []
    return [check for check in comparison.get("checks", []) if check.get("status") != "PASS"]


def _render_failed_checks(scenario: str, checks: list[dict[str, Any]]) -> str:
    lines = [f"### {scenario}", ""]
    for check in checks:
        lines.append(f"- **{check.get('name')}**: {check.get('message')}")
        lines.append(f"  - Expected: `{check.get('expected')}`")
        lines.append(f"  - Actual: `{check.get('actual')}`")
    lines.append("")
    return "\n".join(lines)


def _safe_load_json(path_value: str | None) -> dict[str, Any] | None:
    if not path_value:
        return None
    path = Path(path_value)
    if not path.exists():
        return None
    return _load_json(path)


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _escape(value: Any) -> str:
    return str(value).replace("|", "\\|").replace("\n", "<br>")

