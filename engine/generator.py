from __future__ import annotations

import json
from pathlib import Path

from .models import Scenario, load_scenario


DEFAULT_OUTPUT_DIR = Path("generated-repos")


def discover_scenarios(root: Path = Path("scenarios")) -> list[Path]:
    return sorted(root.rglob("*.json"))


def generate_repo(scenario_path: Path, output_root: Path = DEFAULT_OUTPUT_DIR) -> Path:
    scenario = load_scenario(scenario_path)
    target = output_root / scenario.output_dir_name

    if target.exists():
        for path in sorted(target.rglob("*"), reverse=True):
            if path.is_file():
                path.unlink()
            elif path.is_dir():
                path.rmdir()
    target.mkdir(parents=True, exist_ok=True)

    for generated in scenario.files:
        file_path = target / generated.path
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(generated.content.rstrip() + "\n", encoding="utf-8")

    manifest = {
        "scenario_id": scenario.id,
        "title": scenario.title,
        "language": scenario.language,
        "description": scenario.description,
        "repo_style": scenario.repo_style,
        "tags": scenario.tags,
        "metric_targets": scenario.metric_targets,
        "expected_score_model": scenario.expected_score_model,
        "expected_signals": scenario.expected_signals,
        "report_expectations": scenario.report_expectations,
    }
    (target / "TESTABLE_EXPECTATIONS.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )

    return target


def summarize_scenario(path: Path) -> str:
    scenario = load_scenario(path)
    tags = ", ".join(scenario.tags) if scenario.tags else "no tags"
    return f"{scenario.id} | {scenario.language} | {tags} | {scenario.title}"


def validate_scenarios(root: Path = Path("scenarios")) -> list[str]:
    errors: list[str] = []
    required_top_level = {
        "id",
        "title",
        "language",
        "description",
        "repo_style",
        "metric_targets",
        "expected_score_model",
        "expected_signals",
        "report_expectations",
        "files",
    }
    required_metric_target = {
        "testing_type",
        "technique",
        "classification",
        "metric",
        "derivation",
        "raw_measurement_formula",
        "expected_value_threshold",
        "normalisation_formula",
        "execution_frequency",
        "intent",
    }

    for scenario_path in discover_scenarios(root):
        import json

        try:
            raw = json.loads(scenario_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"{scenario_path}: invalid JSON: {exc}")
            continue

        missing = sorted(required_top_level - set(raw))
        if missing:
            errors.append(f"{scenario_path}: missing top-level fields: {', '.join(missing)}")

        for index, target in enumerate(raw.get("metric_targets", []), 1):
            missing_target = sorted(required_metric_target - set(target))
            if missing_target:
                errors.append(
                    f"{scenario_path}: metric_targets[{index}] missing: "
                    + ", ".join(missing_target)
                )

        for index, file_spec in enumerate(raw.get("files", []), 1):
            if "path" not in file_spec or "content" not in file_spec:
                errors.append(f"{scenario_path}: files[{index}] must include path and content")

    return errors
