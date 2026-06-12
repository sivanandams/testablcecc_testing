from __future__ import annotations

import argparse
from pathlib import Path

from .comparator import compare_expectations
from .runner import run_validation
from .self_test import self_test_generated_repos, self_test_repo
from .taxonomy_parser import parse_taxonomy_report


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m testing_platform",
        description="Testing Platform utilities for testable.cc validation.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    parse_parser = subparsers.add_parser(
        "parse-report",
        help="Parse a taxonomy-gate HTML report into normalized JSON.",
    )
    parse_parser.add_argument("--html", type=Path, required=True)
    parse_parser.add_argument("--output", type=Path)

    compare_parser = subparsers.add_parser(
        "compare",
        help="Compare expected scenario behavior against a parsed or raw taxonomy report.",
    )
    compare_parser.add_argument("--expectations", type=Path, required=True)
    report_input = compare_parser.add_mutually_exclusive_group(required=True)
    report_input.add_argument("--parsed-report", type=Path)
    report_input.add_argument("--html", type=Path)
    compare_parser.add_argument("--output", type=Path)

    run_parser = subparsers.add_parser(
        "run-validation",
        help="Generate scenarios and compare mapped reports into one MVP validation report.",
    )
    run_parser.add_argument("--scenarios-root", type=Path, default=Path("scenarios"))
    run_parser.add_argument("--generated-root", type=Path, default=Path("generated-repos"))
    run_parser.add_argument("--reports-root", type=Path, default=Path("reports"))
    run_parser.add_argument("--report-map", type=Path)
    run_parser.add_argument("--output", type=Path, default=Path("reports/validation-summary.json"))
    run_parser.add_argument(
        "--no-generate",
        action="store_true",
        help="Do not regenerate repositories before validation.",
    )

    self_test_parser = subparsers.add_parser(
        "self-test",
        help="Run syntax and test checks against one generated repo or all generated repos.",
    )
    target = self_test_parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--repo", type=Path)
    target.add_argument("--generated-root", type=Path)
    self_test_parser.add_argument("--output", type=Path)
    self_test_parser.add_argument("--output-root", type=Path, default=Path("reports/self-tests"))
    self_test_parser.add_argument("--timeout-seconds", type=int, default=60)

    return parser


def main() -> None:
    args = build_parser().parse_args()

    if args.command == "parse-report":
        report = parse_taxonomy_report(args.html)
        json_output = report.to_json() + "\n"
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(json_output, encoding="utf-8")
            print(f"Wrote {args.output}")
        else:
            print(json_output, end="")
        return

    if args.command == "compare":
        comparison = compare_expectations(
            expectations_path=args.expectations,
            parsed_report_path=args.parsed_report,
            html_report_path=args.html,
        )
        json_output = comparison.to_json() + "\n"
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(json_output, encoding="utf-8")
            print(f"Wrote {args.output}")
        else:
            print(json_output, end="")
        raise SystemExit(0 if comparison.passed else 1)

    if args.command == "run-validation":
        report = run_validation(
            scenarios_root=args.scenarios_root,
            generated_root=args.generated_root,
            reports_root=args.reports_root,
            report_map_path=args.report_map,
            generate=not args.no_generate,
        )
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(report.to_json() + "\n", encoding="utf-8")
        print(f"Wrote {args.output}")
        raise SystemExit(0 if report.status == "PASS" else 1)

    if args.command == "self-test":
        if args.repo:
            report = self_test_repo(args.repo, timeout_seconds=args.timeout_seconds)
            json_output = report.to_json() + "\n"
            if args.output:
                args.output.parent.mkdir(parents=True, exist_ok=True)
                args.output.write_text(json_output, encoding="utf-8")
                print(f"Wrote {args.output}")
            else:
                print(json_output, end="")
            raise SystemExit(0 if report.passed else 1)

        reports = self_test_generated_repos(
            generated_root=args.generated_root,
            output_root=args.output_root,
            timeout_seconds=args.timeout_seconds,
        )
        failed = [report for report in reports if not report.passed]
        print(
            f"Self-tested {len(reports)} repos: "
            f"{len(reports) - len(failed)} passed, {len(failed)} failed."
        )
        raise SystemExit(0 if not failed else 1)


if __name__ == "__main__":
    main()
