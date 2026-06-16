from __future__ import annotations

import json
from pathlib import Path


def discover_reports(reports_root: Path, output_path: Path) -> dict[str, str]:
    report_map: dict[str, str] = {}

    if not reports_root.exists():
        raise FileNotFoundError(f"Reports root not found: {reports_root}")

    for scenario_dir in sorted(path for path in reports_root.iterdir() if path.is_dir()):
        html_report = _newest_taxonomy_report(scenario_dir)
        if html_report:
            report_map[scenario_dir.name] = str(html_report)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(report_map, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return report_map


def _newest_taxonomy_report(scenario_dir: Path) -> Path | None:
    candidates = [
        path
        for path in scenario_dir.glob("taxonomy-gate*.html")
        if path.is_file()
    ]
    if not candidates:
        return None
    return max(candidates, key=lambda path: path.stat().st_mtime)

