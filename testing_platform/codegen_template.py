from __future__ import annotations

import json
import re
import xml.etree.ElementTree as ET
import zipfile
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any


TEMPLATE_PATH = Path("template_codegen/template.xlsx")
REQUIRED_HEADERS = [
    "L1 Strategy",
    "L2 Testing Type",
    "L3 Technique",
    "L4 Classification",
    "L5 Metric",
    "What Does The Metric Measure?",
    "Derivation",
    "Raw Measurement Formula",
    "Expected Value / Threshold",
    "Normalisation Formula (0-100)",
    "Execution Frequency",
]


@dataclass
class CodegenTemplateValidation:
    valid: bool
    uploaded_path: str
    template_path: str
    row_count: int
    metric_count: int
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    headers: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class WorkbookRows:
    sheet_name: str
    rows: list[list[str]]


def validate_codegen_template(uploaded_path: Path, template_path: Path = TEMPLATE_PATH) -> CodegenTemplateValidation:
    errors: list[str] = []
    warnings: list[str] = []

    if not uploaded_path.exists():
        return CodegenTemplateValidation(
            valid=False,
            uploaded_path=str(uploaded_path),
            template_path=str(template_path),
            row_count=0,
            metric_count=0,
            errors=[f"Uploaded workbook not found: {uploaded_path}"],
        )

    if not template_path.exists():
        return CodegenTemplateValidation(
            valid=False,
            uploaded_path=str(uploaded_path),
            template_path=str(template_path),
            row_count=0,
            metric_count=0,
            errors=[f"Template workbook not found: {template_path}"],
        )

    try:
        uploaded = read_first_sheet_rows(uploaded_path)
        template = read_first_sheet_rows(template_path)
    except Exception as exc:  # noqa: BLE001 - validation should return user-readable errors.
        return CodegenTemplateValidation(
            valid=False,
            uploaded_path=str(uploaded_path),
            template_path=str(template_path),
            row_count=0,
            metric_count=0,
            errors=[f"Could not read workbook: {exc}"],
        )

    uploaded_header_row_index, uploaded_header_row = _find_header_row(uploaded.rows)
    _template_header_row_index, template_header_row = _find_header_row(template.rows)
    uploaded_headers = _normalize_headers(uploaded_header_row)
    template_headers = _normalize_headers(template_header_row) or [_normalize_header(header) for header in REQUIRED_HEADERS]
    expected_headers = template_headers

    errors.extend(_header_errors(uploaded_headers, expected_headers))

    header_index = {header: index for index, header in enumerate(uploaded_headers)}
    data_rows = [
        row
        for row in uploaded.rows[uploaded_header_row_index + 1 :]
        if any(cell.strip() for cell in row)
    ]
    if not data_rows:
        errors.append("Workbook must contain at least one metric row below the header.")

    metric_values: dict[str, int] = {}
    metric_count = 0
    for index, row in enumerate(data_rows):
        offset = uploaded_header_row_index + 2 + index
        padded = _pad_row(row, len(uploaded_headers))
        row_errors = _required_value_errors(padded, header_index, expected_headers, offset)
        errors.extend(row_errors)

        metric = _value_for_header(padded, header_index, "L5 Metric")
        if metric:
            metric_count += 1
            key = _metric_key(metric)
            if key in metric_values:
                errors.append(
                    f"Duplicate metric '{metric}' found in rows {metric_values[key]} and {offset}."
                )
            else:
                metric_values[key] = offset

    if len(data_rows) > metric_count:
        warnings.append("Some data rows do not have an L5 Metric value.")

    return CodegenTemplateValidation(
        valid=not errors,
        uploaded_path=str(uploaded_path),
        template_path=str(template_path),
        row_count=len(data_rows),
        metric_count=metric_count,
        errors=errors,
        warnings=warnings,
        headers=uploaded_headers,
    )



def generate_scenarios_from_codegen_template(
    uploaded_path: Path,
    output_root: Path = Path("scenarios/generated"),
    template_path: Path = TEMPLATE_PATH,
    language: str = "python",
) -> list[Path]:
    validation = validate_codegen_template(uploaded_path, template_path)
    if not validation.valid:
        raise ValueError("Cannot generate scenarios from an invalid codegen template.")

    metric_rows = read_metric_rows(uploaded_path, template_path)
    if output_root.exists():
        for existing in output_root.glob("*.json"):
            existing.unlink()
    output_root.mkdir(parents=True, exist_ok=True)

    written: list[Path] = []
    for metric_row in metric_rows:
        for intent in ("positive_control", "negative_control"):
            scenario = _scenario_from_metric_row(metric_row, intent=intent, language=language)
            output_path = output_root / f"{scenario['id'].replace('.', '_')}.json"
            output_path.write_text(json.dumps(scenario, indent=2, sort_keys=True) + "\n", encoding="utf-8")
            written.append(output_path)
    return written


def read_metric_rows(uploaded_path: Path, template_path: Path = TEMPLATE_PATH) -> list[dict[str, str]]:
    validation = validate_codegen_template(uploaded_path, template_path)
    if not validation.valid:
        raise ValueError("Cannot read metric rows from an invalid codegen template.")

    workbook = read_first_sheet_rows(uploaded_path)
    header_row_index, header_row = _find_header_row(workbook.rows)
    headers = _normalize_headers(header_row)
    rows: list[dict[str, str]] = []
    for raw_row in workbook.rows[header_row_index + 1 :]:
        if not any(cell.strip() for cell in raw_row):
            continue
        padded = _pad_row(raw_row, len(headers))
        rows.append({header: padded[index].strip() for index, header in enumerate(headers)})
    return rows


def _scenario_from_metric_row(metric_row: dict[str, str], intent: str, language: str) -> dict[str, Any]:
    metric_name = metric_row["L5 Metric"]
    slug = _slug(metric_name)
    is_positive = intent == "positive_control"
    suffix = "positive" if is_positive else "negative"
    scenario_id = f"generated.{language}.{slug}.{suffix}"
    classification = metric_row["L4 Classification"]
    testing_type = metric_row["L2 Testing Type"]

    return {
        "id": scenario_id,
        "title": f"{metric_name} {suffix} scenario",
        "language": language,
        "description": (
            f"Generated {suffix} control scenario for {metric_name}. "
            f"Source classification: {classification}."
        ),
        "repo_style": "mini_repo",
        "tags": ["generated", "whitebox", suffix, _slug(testing_type)],
        "metric_targets": [
            {
                "testing_type": testing_type,
                "technique": metric_row["L3 Technique"],
                "classification": classification,
                "metric": metric_name,
                "derivation": metric_row["Derivation"],
                "raw_measurement_formula": metric_row["Raw Measurement Formula"],
                "expected_value_threshold": metric_row["Expected Value / Threshold"],
                "normalisation_formula": metric_row["Normalisation Formula (0-100)"],
                "execution_frequency": metric_row["Execution Frequency"],
                "intent": intent,
            }
        ],
        "expected_score_model": _expected_score_model(is_positive),
        "expected_signals": _expected_signals(metric_name, is_positive),
        "report_expectations": {
            "sections": [testing_type],
            "classifications": {
                classification: {
                    "result": ["PASS", "WARN"] if is_positive else ["WARN", "FAIL"],
                    "coverage_range": [70, 100] if is_positive else [0, 69],
                }
            },
        },
        "files": _python_fixture_files(slug, metric_name, is_positive),
    }


def _expected_score_model(is_positive: bool) -> dict[str, Any]:
    return {
        "white_box_score_range": [70, 100] if is_positive else [0, 69],
        "expected_label": "good" if is_positive else "needs_attention",
        "confidence": "medium",
    }


def _expected_signals(metric_name: str, is_positive: bool) -> dict[str, Any]:
    return {
        "metric": metric_name,
        "control": "positive" if is_positive else "negative",
        "test_detectability": "high" if is_positive else "low",
        "maintainability": "high" if is_positive else "low",
        "risk": "low" if is_positive else "high",
    }


def _python_fixture_files(slug: str, metric_name: str, is_positive: bool) -> list[dict[str, str]]:
    readme = (
        f"# {metric_name} {'Positive' if is_positive else 'Negative'} Scenario\n\n"
        "Generated from uploaded codegen template data.\n"
    )
    source = _positive_python_source() if is_positive else _negative_python_source()
    tests = _positive_python_tests() if is_positive else _negative_python_tests()
    return [
        {"path": "README.md", "content": readme},
        {
            "path": "pyproject.toml",
            "content": (
                "[project]\n"
                f"name = \"{slug}-scenario\"\n"
                "version = \"0.1.0\"\n"
                "requires-python = \">=3.10\"\n\n"
                "[tool.pytest.ini_options]\n"
                "pythonpath = [\"src\"]\n"
            ),
        },
        {"path": "src/metric_fixture.py", "content": source},
        {"path": "tests/test_metric_fixture.py", "content": tests},
    ]


def _positive_python_source() -> str:
    return """def normalize_score(value: float, maximum: float) -> float:
    if maximum <= 0:
        raise ValueError("maximum must be positive")
    if value < 0:
        raise ValueError("value must be non-negative")
    return round(min(value / maximum, 1.0) * 100, 2)


def quality_label(score: float) -> str:
    if score >= 85:
        return "strong"
    if score >= 70:
        return "acceptable"
    return "needs_attention"
"""


def _positive_python_tests() -> str:
    return """import pytest

from metric_fixture import normalize_score, quality_label


def test_normalize_score_caps_at_one_hundred():
    assert normalize_score(120, 100) == 100


def test_normalize_score_calculates_percentage():
    assert normalize_score(42, 100) == 42


def test_normalize_score_rejects_invalid_maximum():
    with pytest.raises(ValueError, match="maximum"):
        normalize_score(1, 0)


def test_quality_label_boundaries():
    assert quality_label(90) == "strong"
    assert quality_label(75) == "acceptable"
    assert quality_label(10) == "needs_attention"
"""


def _negative_python_source() -> str:
    return """def normalize_score(value, maximum):
    temporary_debug_value = value
    if maximum == 0:
        return 0
    if value > maximum:
        return 100
    if value < 0:
        return 0
    return int((value / maximum) * 100)


def quality_label(score):
    if score > 90:
        return "strong"
    if score > 60:
        return "acceptable"
    if score > 30:
        return "weak"
    return "weak"
"""


def _negative_python_tests() -> str:
    return """from metric_fixture import normalize_score, quality_label


def test_normalize_score_smoke_path():
    assert normalize_score(50, 100) >= 0


def test_quality_label_returns_text():
    assert isinstance(quality_label(75), str)
"""


def _slug(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "_", value.strip().lower())
    return slug.strip("_") or "metric"

def read_first_sheet_rows(path: Path) -> WorkbookRows:
    with zipfile.ZipFile(path) as workbook:
        shared_strings = _read_shared_strings(workbook)
        sheet_name, sheet_path = _first_sheet(workbook)
        root = ET.fromstring(workbook.read(sheet_path))
        namespace = {"main": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
        rows: list[list[str]] = []
        for row in root.findall("main:sheetData/main:row", namespace):
            values_by_column: dict[int, str] = {}
            for cell in row.findall("main:c", namespace):
                column_index = _column_index(cell.attrib.get("r", "A1"))
                values_by_column[column_index] = _cell_value(cell, shared_strings, namespace)
            if values_by_column:
                max_column = max(values_by_column)
                rows.append([values_by_column.get(index, "") for index in range(1, max_column + 1)])
            else:
                rows.append([])
    return WorkbookRows(sheet_name=sheet_name, rows=rows)



def _find_header_row(rows: list[list[str]]) -> tuple[int, list[str]]:
    normalized_required = {_normalize_header(header) for header in REQUIRED_HEADERS}
    for index, row in enumerate(rows):
        normalized = _normalize_headers(row)
        if len(normalized_required.intersection(normalized)) >= 5:
            return index, row
    return 0, rows[0] if rows else []

def _read_shared_strings(workbook: zipfile.ZipFile) -> list[str]:
    if "xl/sharedStrings.xml" not in workbook.namelist():
        return []
    namespace = {"main": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    root = ET.fromstring(workbook.read("xl/sharedStrings.xml"))
    values = []
    for item in root.findall("main:si", namespace):
        values.append("".join(text.text or "" for text in item.findall(".//main:t", namespace)))
    return values


def _first_sheet(workbook: zipfile.ZipFile) -> tuple[str, str]:
    main_ns = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
    rel_ns = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
    package_ns = {"rel": "http://schemas.openxmlformats.org/package/2006/relationships"}

    workbook_root = ET.fromstring(workbook.read("xl/workbook.xml"))
    sheet = workbook_root.find(f"{{{main_ns}}}sheets/{{{main_ns}}}sheet")
    if sheet is None:
        raise ValueError("Workbook does not contain a worksheet.")

    rel_id = sheet.attrib[f"{{{rel_ns}}}id"]
    sheet_name = sheet.attrib.get("name", "Sheet1")
    rels_root = ET.fromstring(workbook.read("xl/_rels/workbook.xml.rels"))
    for relationship in rels_root.findall("rel:Relationship", package_ns):
        if relationship.attrib.get("Id") == rel_id:
            target = relationship.attrib["Target"].lstrip("/")
            if not target.startswith("xl/"):
                target = "xl/" + target
            return sheet_name, target
    raise ValueError("Workbook worksheet relationship was not found.")


def _cell_value(cell: ET.Element, shared_strings: list[str], namespace: dict[str, str]) -> str:
    cell_type = cell.attrib.get("t")
    if cell_type == "inlineStr":
        return "".join(text.text or "" for text in cell.findall(".//main:t", namespace)).strip()

    value_node = cell.find("main:v", namespace)
    if value_node is None or value_node.text is None:
        return ""

    value = value_node.text
    if cell_type == "s":
        return shared_strings[int(value)].strip()
    return value.strip()


def _column_index(cell_ref: str) -> int:
    match = re.match(r"([A-Z]+)", cell_ref.upper())
    if not match:
        return 1
    index = 0
    for char in match.group(1):
        index = index * 26 + (ord(char) - ord("A") + 1)
    return index


def _normalize_headers(headers: list[str]) -> list[str]:
    return [_normalize_header(header) for header in headers]


def _normalize_header(header: str) -> str:
    return str(header).strip().replace("–", "-").replace("—", "-")


def _header_errors(uploaded_headers: list[str], expected_headers: list[str]) -> list[str]:
    errors: list[str] = []
    missing = [header for header in expected_headers if header not in uploaded_headers]
    unexpected = [header for header in uploaded_headers if header and header not in expected_headers]

    if missing:
        errors.append("Missing required columns: " + ", ".join(missing))
    if unexpected:
        errors.append("Unexpected columns found: " + ", ".join(unexpected))

    expected_prefix = expected_headers[: len(uploaded_headers)]
    if not missing and uploaded_headers[: len(expected_headers)] != expected_headers:
        errors.append("Column order must match template_codegen/template.xlsx.")
    elif uploaded_headers and expected_prefix and uploaded_headers != expected_prefix and len(uploaded_headers) < len(expected_headers):
        errors.append("Uploaded workbook has fewer columns than the template.")

    return errors


def _required_value_errors(
    row: list[str],
    header_index: dict[str, int],
    required_headers: list[str],
    row_number: int,
) -> list[str]:
    errors = []
    for header in required_headers:
        value = _value_for_header(row, header_index, header)
        if not value:
            errors.append(f"Row {row_number} is missing '{header}'.")
    return errors


def _value_for_header(row: list[str], header_index: dict[str, int], header: str) -> str:
    index = header_index.get(header)
    if index is None or index >= len(row):
        return ""
    return row[index].strip()


def _pad_row(row: list[str], length: int) -> list[str]:
    return row + [""] * max(0, length - len(row))


def _metric_key(metric: str) -> str:
    return re.sub(r"\s+", " ", metric.strip().lower())


