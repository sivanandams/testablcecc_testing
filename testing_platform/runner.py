from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from engine.generator import DEFAULT_OUTPUT_DIR, discover_scenarios, generate_repo

from .comparator import ComparisonReport, compare_expectations
from .self_test import self_test_repo
from .taxonomy_parser import parse_taxonomy_report


@dataclass
class ScenarioRunResult:
    scenario_id: str
    generated_repo: str
    expectations_path: str
    self_test_path: str | None
    self_test_status: str | None
    report_input: str | None
    parsed_report_path: str | None
    comparison_path: str | None
    status: str
    message: str


@dataclass
class ValidationRunReport:
    status: str
    total: int
    passed: int
    failed: int
    skipped: int
    results: list[ScenarioRunResult] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), indent=2, sort_keys=True)


def run_validation(
    scenarios_root: Path = Path("scenarios"),
    generated_root: Path = DEFAULT_OUTPUT_DIR,
    reports_root: Path = Path("reports"),
    report_map_path: Path | None = None,
    generate: bool = True,
) -> ValidationRunReport:
    report_map = _load_report_map(report_map_path)
    results: list[ScenarioRunResult] = []

    for scenario_path in discover_scenarios(scenarios_root):
        scenario_id = _read_scenario_id(scenario_path)
        generated_repo = generate_repo(scenario_path, generated_root) if generate else generated_root / scenario_id
        expectations_path = generated_repo / "TESTABLE_EXPECTATIONS.json"

        if not expectations_path.exists():
            results.append(
                ScenarioRunResult(
                    scenario_id=scenario_id,
                    generated_repo=str(generated_repo),
                    expectations_path=str(expectations_path),
                    self_test_path=None,
                    self_test_status=None,
                    report_input=None,
                    parsed_report_path=None,
                    comparison_path=None,
                    status="SKIP",
                    message="Expectations manifest not found.",
                )
            )
            continue

        scenario_reports_dir = reports_root / scenario_id
        scenario_reports_dir.mkdir(parents=True, exist_ok=True)

        self_test_report = self_test_repo(generated_repo)
        self_test_path = scenario_reports_dir / "self-test.json"
        self_test_path.write_text(self_test_report.to_json() + "\n", encoding="utf-8")

        if not self_test_report.passed:
            results.append(
                ScenarioRunResult(
                    scenario_id=scenario_id,
                    generated_repo=str(generated_repo),
                    expectations_path=str(expectations_path),
                    self_test_path=str(self_test_path),
                    self_test_status=self_test_report.status,
                    report_input=None,
                    parsed_report_path=None,
                    comparison_path=None,
                    status="FAIL",
                    message="Generated repository self-test failed.",
                )
            )
            continue

        mapped_report = report_map.get(scenario_id)
        if not mapped_report:
            results.append(
                ScenarioRunResult(
                    scenario_id=scenario_id,
                    generated_repo=str(generated_repo),
                    expectations_path=str(expectations_path),
                    self_test_path=str(self_test_path),
                    self_test_status=self_test_report.status,
                    report_input=None,
                    parsed_report_path=None,
                    comparison_path=None,
                    status="SKIP",
                    message="No report mapped for this scenario.",
                )
            )
            continue

        report_input = Path(mapped_report)

        try:
            parsed_report_path, comparison = _compare_mapped_report(
                expectations_path=expectations_path,
                report_input=report_input,
                output_dir=scenario_reports_dir,
            )
        except Exception as exc:  # noqa: BLE001 - report runner should capture scenario failures.
            results.append(
                ScenarioRunResult(
                    scenario_id=scenario_id,
                    generated_repo=str(generated_repo),
                    expectations_path=str(expectations_path),
                    self_test_path=str(self_test_path),
                    self_test_status=self_test_report.status,
                    report_input=str(report_input),
                    parsed_report_path=None,
                    comparison_path=None,
                    status="FAIL",
                    message=f"Comparison failed: {exc}",
                )
            )
            continue

        comparison_path = scenario_reports_dir / "comparison.json"
        comparison_path.write_text(comparison.to_json() + "\n", encoding="utf-8")

        results.append(
            ScenarioRunResult(
                scenario_id=scenario_id,
                generated_repo=str(generated_repo),
                expectations_path=str(expectations_path),
                self_test_path=str(self_test_path),
                self_test_status=self_test_report.status,
                report_input=str(report_input),
                parsed_report_path=str(parsed_report_path) if parsed_report_path else None,
                comparison_path=str(comparison_path),
                status=comparison.status,
                message="Comparison complete.",
            )
        )

    passed = sum(1 for result in results if result.status == "PASS")
    failed = sum(1 for result in results if result.status == "FAIL")
    skipped = sum(1 for result in results if result.status == "SKIP")
    status = "PASS" if failed == 0 and skipped == 0 else "FAIL"

    return ValidationRunReport(
        status=status,
        total=len(results),
        passed=passed,
        failed=failed,
        skipped=skipped,
        results=results,
    )


def _compare_mapped_report(
    expectations_path: Path,
    report_input: Path,
    output_dir: Path,
) -> tuple[Path | None, ComparisonReport]:
    suffix = report_input.suffix.lower()
    if suffix in {".html", ".htm"}:
        parsed = parse_taxonomy_report(report_input)
        parsed_report_path = output_dir / "parsed-report.json"
        parsed_report_path.write_text(parsed.to_json() + "\n", encoding="utf-8")
        comparison = compare_expectations(
            expectations_path=expectations_path,
            parsed_report_path=parsed_report_path,
        )
        return parsed_report_path, comparison

    comparison = compare_expectations(
        expectations_path=expectations_path,
        parsed_report_path=report_input,
    )
    return report_input, comparison


def _load_report_map(path: Path | None) -> dict[str, str]:
    if not path:
        return {}
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError("Report map must be a JSON object of scenario id to report path.")
    return {str(key): str(value) for key, value in raw.items()}


def _read_scenario_id(path: Path) -> str:
    raw = json.loads(path.read_text(encoding="utf-8"))
    return raw["id"]
