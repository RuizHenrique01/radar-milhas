"""
Enforces the import convention: every import goes at the top of the file.

Allowed before imports: the module docstring and `from __future__` imports.
Forbidden: imports inside functions, methods, classes, if/try blocks, or after any other code.
"""
import ast
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FOLDERS = ("src", "tests")


def is_docstring(node: ast.stmt) -> bool:
    return isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str)


def misplaced_imports(path: Path) -> list[int]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    top_level = set()
    for index, node in enumerate(tree.body):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            top_level.add(id(node))
            continue
        if index == 0 and is_docstring(node):
            continue
        break  # first statement that is not an import ends the import section

    return sorted(
        node.lineno
        for node in ast.walk(tree)
        if isinstance(node, (ast.Import, ast.ImportFrom)) and id(node) not in top_level
    )


class TestImportsAtTop(unittest.TestCase):
    def test_all_imports_are_at_the_top_of_the_file(self):
        violations = []
        for folder in FOLDERS:
            for file in (ROOT / folder).rglob("*.py"):
                lines = misplaced_imports(file)
                if lines:
                    violations.append(f"{file.relative_to(ROOT)}: lines {lines}")

        self.assertEqual(violations, [], "Imports must be at the top of the file:\n" + "\n".join(violations))


if __name__ == "__main__":
    unittest.main()
