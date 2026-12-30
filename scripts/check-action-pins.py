"""Check literal uses references in the repository's conventional workflow YAML layout."""

import re
import sys
from pathlib import Path

USES = re.compile(r"^\s*(?:-\s+)?uses:\s*(.*?)\s*$")
SHA = re.compile(r"[^@\s]+@[0-9a-f]{40}")


def violations(path: Path) -> list[str]:
    errors = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        match = USES.match(line)
        if not match:
            continue
        reference = re.split(r"\s+#", match.group(1), maxsplit=1)[0].strip("'\" ")
        if reference.startswith("./") or SHA.fullmatch(reference):
            continue
        errors.append(f"{path}:{number}: remote uses must reference a full commit SHA: {reference}")
    return errors


def main() -> int:
    paths = [Path(arg) for arg in sys.argv[1:]]
    if not paths:
        paths = sorted(
            path
            for directory in (Path(".github/workflows"), Path("examples/callers"))
            for pattern in ("*.yml", "*.yaml")
            for path in directory.glob(pattern)
        )
    if not paths:
        print("No workflow files found", file=sys.stderr)
        return 1
    errors = [error for path in paths for error in violations(path)]
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"Checked immutable uses references in {len(paths)} files.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
