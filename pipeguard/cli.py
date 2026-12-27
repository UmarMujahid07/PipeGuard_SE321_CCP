"""Command-line interface for PipeGuard."""
import argparse
import json
import sys
from pathlib import Path
from .errors import PipeGuardError
from .service import analyze


def _render(result) -> dict:
    return {
        "pipeline": result.pipeline.name,
        "valid": result.valid,
        "stages": [
            {"name": stage.name, "commands": list(stage.commands),
             "dependencies": list(stage.dependencies), "target": stage.target}
            for stage in result.pipeline.stages
        ],
        "issues": list(result.issues),
    }


def main() -> int:
    """Run the CLI; return 0 for valid input, 1 for policy errors, 2 for input errors."""
    parser = argparse.ArgumentParser(
        prog="pipeg uard".replace(" ", ""),
        description="Parse and validate a local PipeGuard CI/CD policy file."
    )
    parser.add_argument("file", nargs="?", help="Path to a .pipeguard source file")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON")
    args = parser.parse_args()

    if args.file:
        try:
            source = Path(args.file).read_text(encoding="utf-8")
        except OSError as exc:
            print(f"File error: {exc}", file=sys.stderr)
            return 2
    else:
        print("Paste PipeGuard DSL. Finish input with Ctrl-D (Linux/macOS) or Ctrl-Z then Enter (Windows):")
        try:
            source = sys.stdin.read()
        except OSError as exc:
            print(f"Input error: {exc}", file=sys.stderr)
            return 2

    try:
        result = analyze(source)
    except PipeGuardError as exc:
        print(f"Input rejected: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(_render(result), indent=2))
    else:
        print(f"Pipeline: {result.pipeline.name}")
        print(f"Stages: {len(result.pipeline.stages)}")
        for stage in result.pipeline.stages:
            print(f"  - {stage.name}: {len(stage.commands)} command(s)"
                  f"{', target=' + stage.target if stage.target else ''}")
        if result.valid:
            print("RESULT: VALID — no policy violations found.")
        else:
            print("RESULT: INVALID")
            for issue in result.issues:
                print(f"  [ERROR] {issue}")
    return 0 if result.valid else 1


if __name__ == "__main__":
    raise SystemExit(main())
