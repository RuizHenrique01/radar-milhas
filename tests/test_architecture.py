"""
Enforces the Clean Architecture dependency rule:

    entrypoints -> infra -> application -> domain

Inner layers must never import outer layers or external frameworks.
"""
import ast
import unittest
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "src"

FORBIDDEN = {
    "domain": {"application", "infra", "entrypoints", "boto3", "botocore"},
    "application": {"infra", "entrypoints", "boto3", "botocore"},
    "infra": {"entrypoints"},
}


def imported_roots(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    roots = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            roots |= {alias.name.split(".")[0] for alias in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            roots.add(node.module.split(".")[0])
    return roots


class TestDependencyRule(unittest.TestCase):
    def test_layers_only_depend_inwards(self):
        violations = []
        for layer, forbidden in FORBIDDEN.items():
            for file in (SRC / layer).rglob("*.py"):
                bad = imported_roots(file) & forbidden
                if bad:
                    violations.append(f"{file.relative_to(SRC)} imports {sorted(bad)}")

        self.assertEqual(violations, [], "Dependency rule broken:\n" + "\n".join(violations))


if __name__ == "__main__":
    unittest.main()
