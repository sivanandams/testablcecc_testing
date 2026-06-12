from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class GeneratedFile:
    path: str
    content: str


@dataclass(frozen=True)
class Scenario:
    id: str
    title: str
    language: str
    description: str
    repo_style: str
    tags: list[str]
    metric_targets: list[dict[str, Any]]
    expected_score_model: dict[str, Any]
    expected_signals: dict[str, Any]
    report_expectations: dict[str, Any]
    files: list[GeneratedFile]

    @property
    def output_dir_name(self) -> str:
        return self.id.replace(":", "_").replace("/", "_")


def load_scenario(path: Path) -> Scenario:
    import json

    raw = json.loads(path.read_text(encoding="utf-8"))
    return Scenario(
        id=raw["id"],
        title=raw["title"],
        language=raw["language"],
        description=raw["description"],
        repo_style=raw.get("repo_style", "mini_repo"),
        tags=list(raw.get("tags", [])),
        metric_targets=list(raw.get("metric_targets", [])),
        expected_score_model=dict(raw.get("expected_score_model", {})),
        expected_signals=dict(raw["expected_signals"]),
        report_expectations=dict(raw.get("report_expectations", {})),
        files=[
            GeneratedFile(path=item["path"], content=item["content"])
            for item in raw["files"]
        ],
    )
