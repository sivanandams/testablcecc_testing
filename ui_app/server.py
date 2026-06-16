from __future__ import annotations

import json
import mimetypes
import sys
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlparse

PROJECT_ROOT = Path(__file__).resolve().parents[1]
STATIC_ROOT = Path(__file__).resolve().parent / "static"
UPLOAD_ROOT = PROJECT_ROOT / "uploads" / "codegen"

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from engine.generator import discover_scenarios, generate_repo, validate_scenarios
from engine.models import load_scenario
from testing_platform.codegen_template import generate_scenarios_from_codegen_template, validate_codegen_template
from testing_platform.report_discovery import discover_reports
from testing_platform.report_excel import CONTENT_TYPE as XLSX_CONTENT_TYPE, render_validation_report_xlsx
from testing_platform.report_renderer import render_validation_report
from testing_platform.runner import run_validation
from testing_platform.self_test import self_test_generated_repos


DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8765


class UiRequestHandler(BaseHTTPRequestHandler):
    server_version = "TestableTestingUI/0.1"

    def do_GET(self) -> None:  # noqa: N802 - stdlib handler API
        parsed = urlparse(self.path)
        if parsed.path == "/api/status":
            self._send_json(build_status())
            return

        if parsed.path == "/api/scenarios":
            self._send_json({"scenarios": list_scenarios()})
            return

        if parsed.path == "/api/report":
            report_path = PROJECT_ROOT / "reports" / "validation-report.md"
            content = report_path.read_text(encoding="utf-8") if report_path.exists() else ""
            self._send_json({"exists": report_path.exists(), "path": str(report_path), "content": content})
            return

        if parsed.path == "/api/report.xlsx":
            summary_path = PROJECT_ROOT / "reports" / "validation-summary.json"
            xlsx_path = PROJECT_ROOT / "reports" / "validation-report.xlsx"
            if not summary_path.exists():
                self._send_json({"error": "Validation summary not found. Run Validate & Render first."}, status=404)
                return
            render_validation_report_xlsx(summary_path, xlsx_path)
            self._send_file(
                xlsx_path,
                XLSX_CONTENT_TYPE,
                attachment_name="testable-validation-report.xlsx",
            )
            return
        self._serve_static(parsed.path)

    def do_POST(self) -> None:  # noqa: N802 - stdlib handler API
        parsed = urlparse(self.path)
        try:
            if parsed.path == "/api/upload-codegen-template":
                self._send_json(self._handle_codegen_upload())
                return

            payload = self._read_json_body()

            if parsed.path == "/api/generate":
                self._send_json(action_generate())
                return

            if parsed.path == "/api/self-test":
                self._send_json(action_self_test())
                return

            if parsed.path == "/api/discover":
                reports_root = _project_path(payload.get("reportsRoot") or "reports/testable")
                self._send_json(action_discover(reports_root))
                return

            if parsed.path == "/api/validate":
                reports_root_value = payload.get("reportsRoot")
                reports_root = _project_path(reports_root_value) if reports_root_value else None
                self._send_json(action_validate(reports_root=reports_root, generate=False))
                return

            self._send_json({"error": f"Unknown endpoint: {parsed.path}"}, status=404)
        except Exception as exc:  # noqa: BLE001 - UI should return readable API failures.
            self._send_json(
                {"error": str(exc), "trace": traceback.format_exc(limit=8)},
                status=500,
            )

    def _handle_codegen_upload(self) -> dict[str, Any]:
        content_type = self.headers.get("Content-Type", "")
        if "multipart/form-data" not in content_type:
            raise ValueError("Upload must use multipart/form-data.")

        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0:
            raise ValueError("No file was uploaded.")

        filename, content = _extract_multipart_file(
            body=self.rfile.read(length),
            content_type=content_type,
            field_name="templateFile",
        )
        if not filename.lower().endswith(".xlsx"):
            raise ValueError("Upload must be an .xlsx file.")

        UPLOAD_ROOT.mkdir(parents=True, exist_ok=True)
        output_path = UPLOAD_ROOT / "latest-template.xlsx"
        output_path.write_bytes(content)
        validation = validate_codegen_template(output_path, PROJECT_ROOT / "template_codegen" / "template.xlsx")
        generated_scenarios: list[Path] = []
        generated_repos: list[Path] = []
        if validation.valid:
            generated_scenarios = generate_scenarios_from_codegen_template(
                uploaded_path=output_path,
                output_root=PROJECT_ROOT / "scenarios" / "generated",
                template_path=PROJECT_ROOT / "template_codegen" / "template.xlsx",
            )
            for scenario_path in generated_scenarios:
                generated_repos.append(generate_repo(scenario_path, PROJECT_ROOT / "generated-repos"))
        return {
            "ok": validation.valid,
            "filename": filename,
            "sizeBytes": len(content),
            "savedPath": str(output_path),
            "validation": validation.to_dict(),
            "generatedScenarioCount": len(generated_scenarios),
            "generatedScenarios": [str(path) for path in generated_scenarios],
            "generatedRepoCount": len(generated_repos),
            "generatedRepos": [str(path) for path in generated_repos],
            "status": build_status(),
        }

    def log_message(self, format: str, *args: Any) -> None:
        print(f"{self.address_string()} - {format % args}")

    def _read_json_body(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0"))
        if length == 0:
            return {}
        raw = self.rfile.read(length).decode("utf-8")
        return json.loads(raw) if raw.strip() else {}

    def _send_json(self, payload: dict[str, Any], status: int = 200) -> None:
        encoded = json.dumps(payload, indent=2, sort_keys=True).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)


    def _send_file(self, path: Path, content_type: str, attachment_name: str | None = None) -> None:
        content = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(content)))
        if attachment_name:
            self.send_header("Content-Disposition", f'attachment; filename="{attachment_name}"')
        self.end_headers()
        self.wfile.write(content)

    def _serve_static(self, request_path: str) -> None:
        if request_path in {"", "/"}:
            request_path = "/index.html"

        relative_path = unquote(request_path.lstrip("/"))
        static_path = (STATIC_ROOT / relative_path).resolve()
        static_root = STATIC_ROOT.resolve()
        if not static_path.is_file() or static_root not in static_path.parents:
            self.send_error(404, "Not found")
            return

        content_type = mimetypes.guess_type(static_path.name)[0] or "application/octet-stream"
        content = static_path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)


def build_status() -> dict[str, Any]:
    scenario_paths = discover_scenarios(PROJECT_ROOT / "scenarios")
    generated_root = PROJECT_ROOT / "generated-repos"
    reports_root = PROJECT_ROOT / "reports"
    report_map_path = reports_root / "report-map.json"
    summary_path = reports_root / "validation-summary.json"
    markdown_report_path = reports_root / "validation-report.md"

    generated_count = 0
    if generated_root.exists():
        generated_count = len([path for path in generated_root.iterdir() if path.is_dir()])

    mapped_reports = 0
    if report_map_path.exists():
        mapped_reports = len(json.loads(report_map_path.read_text(encoding="utf-8")))

    uploaded_template_path = UPLOAD_ROOT / "latest-template.xlsx"
    codegen_template_validation = (
        validate_codegen_template(uploaded_template_path, PROJECT_ROOT / "template_codegen" / "template.xlsx").to_dict()
        if uploaded_template_path.exists()
        else None
    )

    return {
        "projectRoot": str(PROJECT_ROOT),
        "scenarioCount": len(scenario_paths),
        "generatedRepoCount": generated_count,
        "mappedReportCount": mapped_reports,
        "scenarioValidationErrors": validate_scenarios(PROJECT_ROOT / "scenarios"),
        "summary": _safe_json(summary_path),
        "paths": {
            "generatedRoot": str(generated_root),
            "reportsRoot": str(reports_root),
            "reportMap": str(report_map_path),
            "validationSummary": str(summary_path),
            "validationReport": str(markdown_report_path),
            "uploadedCodegenTemplate": str(UPLOAD_ROOT / "latest-template.xlsx"),
        },
        "uploadedCodegenTemplateExists": (UPLOAD_ROOT / "latest-template.xlsx").exists(),
    }


def list_scenarios() -> list[dict[str, Any]]:
    scenarios: list[dict[str, Any]] = []
    for scenario_path in discover_scenarios(PROJECT_ROOT / "scenarios"):
        scenario = load_scenario(scenario_path)
        scenarios.append(
            {
                "id": scenario.id,
                "title": scenario.title,
                "language": scenario.language,
                "tags": scenario.tags,
                "classification": _first_classification(scenario.metric_targets),
                "path": str(scenario_path),
                "generatedPath": str(PROJECT_ROOT / "generated-repos" / scenario.output_dir_name),
            }
        )
    return scenarios


def action_generate() -> dict[str, Any]:
    generated = []
    for scenario_path in discover_scenarios(PROJECT_ROOT / "scenarios"):
        output_path = generate_repo(scenario_path, PROJECT_ROOT / "generated-repos")
        generated.append(str(output_path))
    return {"ok": True, "generatedCount": len(generated), "generated": generated, "status": build_status()}


def action_self_test() -> dict[str, Any]:
    reports = self_test_generated_repos(
        generated_root=PROJECT_ROOT / "generated-repos",
        output_root=PROJECT_ROOT / "reports" / "self-tests",
    )
    passed = sum(1 for report in reports if report.passed)
    return {
        "ok": len(reports) == passed,
        "total": len(reports),
        "passed": passed,
        "failed": len(reports) - passed,
        "reports": [report.to_dict() for report in reports],
        "status": build_status(),
    }


def action_discover(reports_root: Path) -> dict[str, Any]:
    report_map_path = PROJECT_ROOT / "reports" / "report-map.json"
    if not reports_root.exists():
        reports_root.mkdir(parents=True, exist_ok=True)
        report_map_path.parent.mkdir(parents=True, exist_ok=True)
        report_map_path.write_text("{}\n", encoding="utf-8")
        return {"ok": True, "mappedReportCount": 0, "reportMap": {}, "status": build_status()}

    report_map = discover_reports(reports_root, report_map_path)
    return {"ok": True, "mappedReportCount": len(report_map), "reportMap": report_map, "status": build_status()}


def action_validate(reports_root: Path | None, generate: bool) -> dict[str, Any]:
    output_path = PROJECT_ROOT / "reports" / "validation-summary.json"
    markdown_path = PROJECT_ROOT / "reports" / "validation-report.md"
    report_map_path = PROJECT_ROOT / "reports" / "report-map.json"

    if reports_root and not reports_root.exists():
        reports_root.mkdir(parents=True, exist_ok=True)
        report_map_path.parent.mkdir(parents=True, exist_ok=True)
        report_map_path.write_text("{}\n", encoding="utf-8")
    elif reports_root:
        discover_reports(reports_root, report_map_path)

    report = run_validation(
        scenarios_root=PROJECT_ROOT / "scenarios",
        generated_root=PROJECT_ROOT / "generated-repos",
        reports_root=PROJECT_ROOT / "reports",
        report_map_path=report_map_path if report_map_path.exists() else None,
        generate=generate,
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(report.to_json() + "\n", encoding="utf-8")
    render_validation_report(output_path, markdown_path)

    return {
        "ok": report.status == "PASS",
        "report": report.to_dict(),
        "summaryPath": str(output_path),
        "markdownPath": str(markdown_path),
        "status": build_status(),
    }



def _extract_multipart_file(body: bytes, content_type: str, field_name: str) -> tuple[str, bytes]:
    boundary_marker = "boundary="
    if boundary_marker not in content_type:
        raise ValueError("Upload boundary was not found.")

    boundary = content_type.split(boundary_marker, 1)[1].strip().strip('"')
    delimiter = b"--" + boundary.encode("utf-8")
    expected_name = f'name="{field_name}"'

    for part in body.split(delimiter):
        if b"Content-Disposition" not in part or b"\r\n\r\n" not in part:
            continue
        header_blob, content = part.split(b"\r\n\r\n", 1)
        headers = header_blob.decode("utf-8", errors="replace")
        if expected_name not in headers:
            continue
        filename = _header_value(headers, "filename")
        if not filename:
            raise ValueError("Uploaded file name was not found.")
        content = content.removesuffix(b"\r\n")
        content = content.removesuffix(b"--")
        content = content.removesuffix(b"\r\n")
        if not content:
            raise ValueError("Uploaded file is empty.")
        return filename, content

    raise ValueError("Expected file field was not found in upload.")


def _header_value(headers: str, key: str) -> str:
    token = f'{key}="'
    if token not in headers:
        return ""
    return headers.split(token, 1)[1].split('"', 1)[0]
def _project_path(value: str) -> Path:
    path = Path(value)
    if path.is_absolute():
        return path
    return PROJECT_ROOT / path


def _safe_json(path: Path) -> dict[str, Any] | None:
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def _first_classification(metric_targets: list[dict[str, Any]]) -> str:
    if not metric_targets:
        return ""
    return str(metric_targets[0].get("classification", ""))


def run(host: str = DEFAULT_HOST, port: int = DEFAULT_PORT) -> None:
    server = ThreadingHTTPServer((host, port), UiRequestHandler)
    print(f"Serving testable.cc testing UI at http://{host}:{port}")
    print(f"Project root: {PROJECT_ROOT}")
    server.serve_forever()


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Run the local testable.cc testing UI.")
    parser.add_argument("--host", default=DEFAULT_HOST)
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    args = parser.parse_args()
    run(host=args.host, port=args.port)






