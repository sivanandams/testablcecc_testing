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
        "tags": scenario.tags,
        "expected_signals": scenario.expected_signals,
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

