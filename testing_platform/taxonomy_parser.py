from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass, field
from html.parser import HTMLParser
from pathlib import Path
from typing import Any


@dataclass
class ReportRow:
    classification: str
    value: str
    execution_status: str
    result: str
    coverage: int | None
    evidence: list[str] = field(default_factory=list)


@dataclass
class ReportTable:
    section: str
    technique: str
    rows: list[ReportRow]


@dataclass
class TaxonomyReport:
    title: str
    metadata: dict[str, str]
    tables: list[ReportTable]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), indent=2, sort_keys=True)


class _TaxonomyHtmlParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.stack: list[str] = []
        self.current_text: list[str] = []
        self.title = ""
        self.current_section = ""
        self.current_technique = ""
        self.tables: list[dict[str, Any]] = []
        self.current_table: list[list[str]] | None = None
        self.current_row: list[str] | None = None
        self.current_cell: list[str] | None = None
        self.in_cell = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.stack.append(tag)
        if tag in {"title", "h1", "h2", "h3"}:
            self.current_text = []
        elif tag == "table":
            self.current_table = []
        elif tag == "tr" and self.current_table is not None:
            self.current_row = []
        elif tag in {"th", "td"} and self.current_row is not None:
            self.current_cell = []
            self.in_cell = True

    def handle_data(self, data: str) -> None:
        if not self.stack:
            return
        tag = self.stack[-1]
        if tag in {"title", "h1", "h2", "h3"}:
            self.current_text.append(data)
        if self.in_cell and self.current_cell is not None:
            self.current_cell.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self.title = _compact_text("".join(self.current_text))
        elif tag == "h2":
            self.current_section = _compact_text("".join(self.current_text))
        elif tag == "h3":
            self.current_technique = _compact_text("".join(self.current_text))
        elif tag in {"th", "td"} and self.current_cell is not None:
            self.current_row.append(_compact_text(" ".join(self.current_cell)))
            self.current_cell = None
            self.in_cell = False
        elif tag == "tr" and self.current_row is not None:
            self.current_table.append(self.current_row)
            self.current_row = None
        elif tag == "table" and self.current_table is not None:
            self.tables.append(
                {
                    "section": self.current_section,
                    "technique": self.current_technique,
                    "rows": self.current_table,
                }
            )
            self.current_table = None

        if self.stack:
            self.stack.pop()


def parse_taxonomy_report(path: Path) -> TaxonomyReport:
    parser = _TaxonomyHtmlParser()
    parser.feed(path.read_text(encoding="utf-8", errors="replace"))

    metadata: dict[str, str] = {}
    tables: list[ReportTable] = []

    for table in parser.tables:
        rows = table["rows"]
        if not rows:
            continue

        header = rows[0]
        if _is_metadata_table(rows):
            metadata.update(_parse_metadata_table(rows))
            continue

        if header[:5] != ["Classification", "Value", "Execution status", "Result", "Coverage"]:
            continue

        parsed_rows = [_parse_metric_row(row) for row in rows[1:] if row]
        tables.append(
            ReportTable(
                section=table["section"],
                technique=table["technique"],
                rows=parsed_rows,
            )
        )

    return TaxonomyReport(title=parser.title, metadata=metadata, tables=tables)


def _is_metadata_table(rows: list[list[str]]) -> bool:
    return bool(rows and len(rows[0]) == 2 and rows[0][0] == "Run ID")


def _parse_metadata_table(rows: list[list[str]]) -> dict[str, str]:
    return {row[0]: row[1] for row in rows if len(row) >= 2}


def _parse_metric_row(row: list[str]) -> ReportRow:
    padded = row + [""] * max(0, 5 - len(row))
    classification_cell, value, execution_status, result, coverage_text = padded[:5]
    classification, evidence = _split_classification_and_evidence(classification_cell)

    return ReportRow(
        classification=classification,
        value=value,
        execution_status=execution_status,
        result=result,
        coverage=_parse_percent(coverage_text),
        evidence=evidence,
    )


def _split_classification_and_evidence(cell: str) -> tuple[str, list[str]]:
    if "Evidence not available for this classification." in cell:
        classification = cell.replace("Evidence not available for this classification.", "").strip()
        return classification, []

    match = re.search(r"(.+?)([A-Za-z0-9_.\\/\-]+\.py\b.*)", cell)
    if not match:
        return cell.strip(), []

    classification = match.group(1).strip()
    evidence_text = match.group(2).strip()
    evidence = [item.strip() for item in re.split(r"(?=[A-Za-z0-9_.\\/\-]+\.py\b)", evidence_text) if item.strip()]
    return classification, evidence


def _parse_percent(value: str) -> int | None:
    match = re.search(r"(-?\d+)\s*%", value)
    if not match:
        return None
    return int(match.group(1))


def _compact_text(value: str) -> str:
    return " ".join(value.split())

