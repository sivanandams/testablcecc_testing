from __future__ import annotations

import argparse
from pathlib import Path

from .generator import (
    DEFAULT_OUTPUT_DIR,
    discover_scenarios,
    generate_repo,
    summarize_scenario,
    validate_scenarios,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m engine",
        description="Generate controlled repositories for testable.cc validation.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    list_parser = subparsers.add_parser("list-scenarios", help="List scenario files.")
    list_parser.add_argument("--root", type=Path, default=Path("scenarios"))

    generate_parser = subparsers.add_parser("generate", help="Generate one scenario.")
    generate_parser.add_argument("--scenario", type=Path, required=True)
    generate_parser.add_argument("--output-root", type=Path, default=DEFAULT_OUTPUT_DIR)

    generate_all_parser = subparsers.add_parser(
        "generate-all", help="Generate every scenario under a root."
    )
    generate_all_parser.add_argument("--root", type=Path, default=Path("scenarios"))
    generate_all_parser.add_argument("--output-root", type=Path, default=DEFAULT_OUTPUT_DIR)

    validate_parser = subparsers.add_parser("validate", help="Validate scenario files.")
    validate_parser.add_argument("--root", type=Path, default=Path("scenarios"))

    return parser


def main() -> None:
    args = build_parser().parse_args()

    if args.command == "list-scenarios":
        for scenario_path in discover_scenarios(args.root):
            print(f"{scenario_path}: {summarize_scenario(scenario_path)}")
        return

    if args.command == "generate":
        target = generate_repo(args.scenario, args.output_root)
        print(f"Generated {target}")
        return

    if args.command == "generate-all":
        for scenario_path in discover_scenarios(args.root):
            target = generate_repo(scenario_path, args.output_root)
            print(f"Generated {target}")
        return

    if args.command == "validate":
        errors = validate_scenarios(args.root)
        if errors:
            for error in errors:
                print(error)
            raise SystemExit(1)
        print("All scenarios are valid.")
        return


if __name__ == "__main__":
    main()
