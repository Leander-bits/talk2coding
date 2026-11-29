"""Generate the Copilot copy of AGENTS.md. Use --check for a read-only check."""

import argparse
import difflib
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "AGENTS.md"
TARGET = ROOT / ".github" / "copilot-instructions.md"
HEADER = (
    "<!-- Generated from AGENTS.md. Edit AGENTS.md to change these rules. -->\n"
    "<!-- Paths below are relative to the repository root. -->\n\n"
)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail if the rules differ. Write no files.")
    args = parser.parse_args()

    source = SOURCE.read_text(encoding="utf-8")
    if not source.strip():
        print("AGENTS.md is empty.", file=sys.stderr)
        return 1
    expected = HEADER + source.rstrip() + "\n"

    if args.check:
        actual = TARGET.read_text(encoding="utf-8") if TARGET.exists() else ""
        if actual != expected:
            print("The Copilot instructions differ from AGENTS.md.", file=sys.stderr)
            print("To sync, run python scripts/sync_instructions.py.", file=sys.stderr)
            sys.stdout.writelines(
                difflib.unified_diff(
                    actual.splitlines(keepends=True),
                    expected.splitlines(keepends=True),
                    fromfile=".github/copilot-instructions.md (current)",
                    tofile=".github/copilot-instructions.md (expected)",
                )
            )
            return 1
        print("Codex and Copilot core rules match.")
        return 0

    TARGET.parent.mkdir(parents=True, exist_ok=True)
    TARGET.write_text(expected, encoding="utf-8", newline="\n")
    print("Updated .github/copilot-instructions.md from AGENTS.md.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
