"""Check Python function lengths across maintained source and tests."""

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIMIT = 60


def main() -> int:
    files = [ROOT / "app.py"]
    for directory in ("backend", "modules", "utils", "config", "tests", "scripts"):
        files.extend((ROOT / directory).rglob("*.py"))
    errors = []
    for path in files:
        tree = ast.parse(path.read_text(encoding="utf-8-sig"))
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                length = node.end_lineno - node.lineno + 1
                if length > LIMIT:
                    errors.append(f"{path.relative_to(ROOT)}:{node.lineno} {node.name} ({length})")
    print("\n".join(errors) if errors else "Python function lengths OK.")
    return bool(errors)


if __name__ == "__main__":
    raise SystemExit(main())
