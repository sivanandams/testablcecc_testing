from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from .taxonomy_parser import TaxonomyReport, parse_taxonomy_report


@dataclass
class CheckResult:
    name: str
    status: str
    expected: Any
    actual: Any
    message: str


@dataclass
class ComparisonReport:
    scenario_id: str
    title: str
    status: str
    checks: list[CheckResult] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return self.status == "PASS"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), indent=2, sort_keys=True)


def compare_expectations(
    expectations_path: Path,
    parsed_report_path: Path | None = None,
    html_report_path: Path | None = None,
) -> ComparisonReport:
    expectations = json.loads(expectations_path.read_text(encoding="utf-8"))

    if parsed_report_path:
        report_dict = json.loads(parsed_report_path.read_text(encoding="utf-8"))
    elif html_report_path:
        report_dict = parse_taxonomy_report(html_report_path).to_dict()
    else:
        raise ValueError("Either parsed_report_path or html_report_path is required.")

    checks: list[CheckResult] = []
    expected_report = expectations.get("report_expectations", {})
    expected_sections = expected_report.get("sections", [])
    expected_classifications = expected_report.get("classifications", {})

    actual_sections = _actual_sections(report_dict)
    for section in expected_sections:
        checks.append(
            _check(
                name=f"section:{section}",
                passed=section in actual_sections,
                expected=section,
                actual=sorted(actual_sections),
                pass_message=f"Section '{section}' found.",
                fail_message=f"Section '{section}' was not found in report.",
            )
        )

    actual_rows = _index_rows_by_classification(report_dict)
    for classification, expectation in expected_classifications.items():
        rows = actual_rows.get(classification, [])
        checks.append(
            _check(
                name=f"classification:{classification}:exists",
                passed=bool(rows),
                expected=classification,
                actual=[row.get("classification") for row in rows],
                pass_message=f"Classification '{classification}' found.",
                fail_message=f"Classification '{classification}' was not found in report.",
            )
        )

        if not rows:
            continue

        allowed_results = expectation.get("result", [])
        if allowed_results:
            actual_results = [row.get("result") for row in rows]
            checks.append(
                _check(
                    name=f"classification:{classification}:result",
                    passed=any(result in allowed_results for result in actual_results),
                    expected=allowed_results,
                    actual=actual_results,
                    pass_message=f"Classification '{classification}' has an allowed result.",
                    fail_message=f"Classification '{classification}' result was outside the allowed set.",
                )
            )

        coverage_range = expectation.get("coverage_range")
        if coverage_range:
            actual_coverages = [
                row.get("coverage")
                for row in rows
                if isinstance(row.get("coverage"), int | float)
            ]
            checks.append(
                _check(
                    name=f"classification:{classification}:coverage",
                    passed=any(_within_range(value, coverage_range) for value in actual_coverages),
                    expected=coverage_range,
                    actual=actual_coverages,
                    pass_message=f"Classification '{classification}' coverage is within range.",
                    fail_message=f"Classification '{classification}' coverage was outside expected range.",
                )
            )

    status = "PASS" if all(check.status == "PASS" for check in checks) else "FAIL"
    return ComparisonReport(
        scenario_id=expectations.get("scenario_id", ""),
        title=expectations.get("title", ""),
        status=status,
        checks=checks,
    )


def _actual_sections(report: dict[str, Any]) -> set[str]:
    return {
        table.get("section", "")
        for table in report.get("tables", [])
        if table.get("section")
    }


def _index_rows_by_classification(report: dict[str, Any]) -> dict[str, list[dict[str, Any]]]:
    indexed: dict[str, list[dict[str, Any]]] = {}
    for table in report.get("tables", []):
        for row in table.get("rows", []):
            classification = row.get("classification", "")
            if not classification:
                continue
            enriched = dict(row)
            enriched["section"] = table.get("section", "")
            enriched["technique"] = table.get("technique", "")
            indexed.setdefault(classification, []).append(enriched)
    return indexed


def _within_range(value: int | float, coverage_range: list[int | float]) -> bool:
    if len(coverage_range) != 2:
        return False
    lower, upper = coverage_range
    return lower <= value <= upper


def _check(
    name: str,
    passed: bool,
    expected: Any,
    actual: Any,
    pass_message: str,
    fail_message: str,
) -> CheckResult:
    return CheckResult(
        name=name,
        status="PASS" if passed else "FAIL",
        expected=expected,
        actual=actual,
        message=pass_message if passed else fail_message,
    )

