from __future__ import annotations

import ast
from pathlib import Path

EXPECTED_RISKS = [
    "R-01",
    "R-02",
    "R-03",
    "R-04",
    "R-05",
    "R-06",
    "R-07",
    "R-08",
    "R-09",
]


def _extract_risks(decorator: ast.expr) -> list[str]:
    if not isinstance(decorator, ast.Call):
        return []
    func = decorator.func
    is_risk_marker = (
        isinstance(func, ast.Attribute)
        and func.attr == "risk"
        and isinstance(func.value, ast.Attribute)
        and func.value.attr == "mark"
    )
    if not is_risk_marker or not decorator.args:
        return []
    arg = decorator.args[0]
    if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
        return [arg.value]
    return []


def collect_test_risks(tests_root: Path) -> dict[str, list[str]]:
    mapping: dict[str, list[str]] = {}
    for path in sorted(tests_root.rglob("test_*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith(
                "test_"):
                risks: list[str] = []
                for dec in node.decorator_list:
                    risks.extend(_extract_risks(dec))
                mapping[f"{path.as_posix()}::{node.name}"] = risks
    return mapping


def main() -> None:
    tests_root = Path("tests")
    test_risks = collect_test_risks(tests_root)

    covered: dict[str, list[str]] = {risk: [] for risk in EXPECTED_RISKS}
    orphan_tests: list[str] = []

    for test_id, risks in test_risks.items():
        if not risks:
            orphan_tests.append(test_id)
            continue
        for risk in risks:
            covered.setdefault(risk, []).append(test_id)

    print("| Risk | Tests | Status |")
    print("| --- | --- | --- | ")
    for risk in EXPECTED_RISKS:
        tests = covered.get(risk, [])
        status = "COVERED" if tests else "GAP"
        label = ", ".join(t.split("::")[-1] for t in tests) if tests else "-"
        print(f"| {risk} | {label} | {status} |")

    uncovered = [r for r in EXPECTED_RISKS if not covered.get(r)]
    print(f"\nUncovered risks: {', '.join(uncovered) if uncovered else 'none'}")
    print(f"Orphan tests ( no @pytest.mark.risk): {len(orphan_tests)}")
    for item in orphan_tests:
        print(f"  - {item}")


if __name__ == "__main__":
    main()