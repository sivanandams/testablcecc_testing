from __future__ import annotations

import json
import subprocess
import sys
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class CommandResult:
    name: str
    command: list[str]
    exit_code: int
    duration_seconds: float
    stdout: str
    stderr: str

    @property
    def passed(self) -> bool:
        return self.exit_code == 0


@dataclass
class SelfTestReport:
    repo_path: str
    language: str
    status: str
    checks: list[CommandResult] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return self.status == "PASS"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), indent=2, sort_keys=True)


def self_test_repo(repo_path: Path, language: str | None = None, timeout_seconds: int = 60) -> SelfTestReport:
    detected_language = language or _detect_language(repo_path)
    checks: list[CommandResult] = []

    if detected_language != "python":
        return SelfTestReport(
            repo_path=str(repo_path),
            language=detected_language,
            status="SKIP",
            checks=[],
        )

    checks.append(
        _run_command(
            name="python_compileall",
            command=[sys.executable, "-m", "compileall", "src", "tests"],
            cwd=repo_path,
            timeout_seconds=timeout_seconds,
        )
    )

    if (repo_path / "tests").exists():
        checks.append(
            _run_command(
                name="pytest",
                command=[sys.executable, "-m", "pytest", "-q"],
                cwd=repo_path,
                timeout_seconds=timeout_seconds,
            )
        )

    status = "PASS" if checks and all(check.passed for check in checks) else "FAIL"
    return SelfTestReport(
        repo_path=str(repo_path),
        language=detected_language,
        status=status,
        checks=checks,
    )


def self_test_generated_repos(
    generated_root: Path = Path("generated-repos"),
    output_root: Path = Path("reports/self-tests"),
    timeout_seconds: int = 60,
) -> list[SelfTestReport]:
    reports: list[SelfTestReport] = []
    for repo_path in sorted(path for path in generated_root.iterdir() if path.is_dir()):
        report = self_test_repo(repo_path, timeout_seconds=timeout_seconds)
        reports.append(report)
        output_path = output_root / repo_path.name / "self-test.json"
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(report.to_json() + "\n", encoding="utf-8")
    return reports


def _detect_language(repo_path: Path) -> str:
    if (repo_path / "pyproject.toml").exists() or any(repo_path.rglob("*.py")):
        return "python"
    return "unknown"


def _run_command(
    name: str,
    command: list[str],
    cwd: Path,
    timeout_seconds: int,
) -> CommandResult:
    start = time.monotonic()
    try:
        completed = subprocess.run(
            command,
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
            check=False,
        )
        duration = time.monotonic() - start
        return CommandResult(
            name=name,
            command=command,
            exit_code=completed.returncode,
            duration_seconds=round(duration, 3),
            stdout=completed.stdout,
            stderr=completed.stderr,
        )
    except subprocess.TimeoutExpired as exc:
        duration = time.monotonic() - start
        return CommandResult(
            name=name,
            command=command,
            exit_code=124,
            duration_seconds=round(duration, 3),
            stdout=exc.stdout or "",
            stderr=(exc.stderr or "") + f"\nCommand timed out after {timeout_seconds} seconds.",
        )

