"""Repository audit tool for legal_transcription_book.

Outputs a Markdown report with:
- full project file inventory with line counts
- empty file detection
- placeholder-only file detection
- Python AST inventory (classes/functions)
- missing import detection
"""

from __future__ import annotations

import ast
import importlib.util
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterable

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

REPORT_PATH = ROOT / "repo_audit_report.md"
IGNORE_DIRS = {
    ".git",
    ".venv",
    "__pycache__",
    ".idea",
    ".chroma",
}
PLACEHOLDER_TOKENS = {
    "todo",
    "tbd",
    "placeholder",
    "lorem ipsum",
    "coming soon",
    "add content here",
    "fixme",
    "xxx",
}


def declared_requirement_modules() -> set[str]:
    """Return top-level module names inferred from requirements.txt."""
    req_file = ROOT / "requirements.txt"
    if not req_file.exists():
        return set()

    modules: set[str] = set()
    for raw in req_file.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        package = line.split(";", maxsplit=1)[0]
        package = package.split("[", maxsplit=1)[0]
        for sep in ("==", ">=", "<=", "~=", ">", "<"):
            package = package.split(sep, maxsplit=1)[0]
        package = package.strip().lower()
        if not package:
            continue
        if package == "google-genai":
            modules.add("google")
            continue
        modules.add(package.replace("-", "_"))
    return modules


DECLARED_MODULES = declared_requirement_modules()


@dataclass(slots=True)
class PythonAnalysis:
    path: Path
    classes: list[str]
    functions: list[str]
    missing_imports: list[str]
    parse_error: str | None = None


@dataclass(slots=True)
class FileEntry:
    path: Path
    line_count: int
    is_empty: bool
    placeholder_only: bool


def iter_project_files(root: Path) -> Iterable[Path]:
    """Yield files in the project tree while skipping non-project directories."""
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        rel_parts = set(path.relative_to(root).parts)
        if rel_parts & IGNORE_DIRS:
            continue
        yield path


def read_text_safely(path: Path) -> str | None:
    """Return text if file is UTF-8 decodable; otherwise None."""
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return None


def count_lines(path: Path, text: str | None) -> int:
    if text is not None:
        return len(text.splitlines())
    raw = path.read_bytes()
    return raw.count(b"\n") + (1 if raw else 0)


def is_placeholder_only(text: str) -> bool:
    cleaned = " ".join(text.strip().lower().split())
    if not cleaned:
        return False
    if any(token in cleaned for token in PLACEHOLDER_TOKENS):
        tokens = cleaned.split()
        return len(tokens) <= 120
    return False


def collect_file_entries() -> list[FileEntry]:
    entries: list[FileEntry] = []
    for path in iter_project_files(ROOT):
        text = read_text_safely(path)
        line_count = count_lines(path, text)
        is_empty = line_count == 0 or (text is not None and not text.strip())
        placeholder_only = bool(text and is_placeholder_only(text))
        entries.append(
            FileEntry(
                path=path,
                line_count=line_count,
                is_empty=is_empty,
                placeholder_only=placeholder_only,
            )
        )
    return entries


def is_import_resolved(module: str | None) -> bool:
    if not module:
        return True
    top_level = module.split(".")[0]

    local_py = ROOT / f"{top_level}.py"
    local_pkg = ROOT / top_level / "__init__.py"
    if local_py.exists() or local_pkg.exists():
        return True

    if top_level in DECLARED_MODULES:
        return True

    return importlib.util.find_spec(top_level) is not None


def resolve_relative_import(importer_path: Path, module: str | None, level: int) -> bool:
    base = importer_path.parent
    for _ in range(max(level - 1, 0)):
        base = base.parent

    if module:
        target = base.joinpath(*module.split("."))
    else:
        target = base

    if target.with_suffix(".py").exists():
        return True
    if (target / "__init__.py").exists():
        return True
    return target.exists()


def analyze_python_file(path: Path) -> PythonAnalysis:
    source = path.read_text(encoding="utf-8")
    try:
        tree = ast.parse(source, filename=str(path))
    except SyntaxError as exc:
        return PythonAnalysis(
            path=path,
            classes=[],
            functions=[],
            missing_imports=[],
            parse_error=f"{exc.msg} at line {exc.lineno}",
        )

    classes: list[str] = []
    functions: list[str] = []
    missing_imports: list[str] = []

    class DefinitionVisitor(ast.NodeVisitor):
        def __init__(self) -> None:
            self.stack: list[str] = []

        def visit_ClassDef(self, node: ast.ClassDef) -> None:
            qual = ".".join(self.stack + [node.name])
            classes.append(f"{qual} (line {node.lineno})")
            self.stack.append(node.name)
            self.generic_visit(node)
            self.stack.pop()

        def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
            qual = ".".join(self.stack + [node.name])
            functions.append(f"{qual} (line {node.lineno})")
            self.stack.append(node.name)
            self.generic_visit(node)
            self.stack.pop()

        def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
            qual = ".".join(self.stack + [node.name])
            functions.append(f"{qual} (line {node.lineno})")
            self.stack.append(node.name)
            self.generic_visit(node)
            self.stack.pop()

    DefinitionVisitor().visit(tree)

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if not is_import_resolved(alias.name):
                    missing_imports.append(f"import {alias.name}")
        elif isinstance(node, ast.ImportFrom):
            if node.level > 0:
                if not resolve_relative_import(path, node.module, node.level):
                    module_name = f"{'.' * node.level}{node.module or ''}"
                    missing_imports.append(f"from {module_name} import ...")
            else:
                if not is_import_resolved(node.module):
                    missing_imports.append(f"from {node.module} import ...")

    return PythonAnalysis(
        path=path,
        classes=sorted(set(classes)),
        functions=sorted(set(functions)),
        missing_imports=sorted(set(missing_imports)),
    )


def analyze_python_files(files: list[FileEntry]) -> list[PythonAnalysis]:
    analyses: list[PythonAnalysis] = []
    for entry in files:
        if entry.path.suffix == ".py":
            analyses.append(analyze_python_file(entry.path))
    return analyses


def render_report(files: list[FileEntry], py_analyses: list[PythonAnalysis]) -> str:
    timestamp = datetime.now().isoformat(timespec="seconds")
    empty_files = [f for f in files if f.is_empty]
    placeholder_files = [f for f in files if f.placeholder_only]
    missing_imports = [a for a in py_analyses if a.missing_imports]
    parse_errors = [a for a in py_analyses if a.parse_error]

    lines: list[str] = [
        "# Repository Audit Report",
        "",
        f"Generated: {timestamp}",
        f"Root: `{ROOT}`",
        "",
        "## Summary",
        f"- Total files scanned: {len(files)}",
        f"- Python files parsed: {len(py_analyses)}",
        f"- Empty files: {len(empty_files)}",
        f"- Placeholder-only files: {len(placeholder_files)}",
        f"- Python files with missing imports: {len(missing_imports)}",
        f"- Python parse errors: {len(parse_errors)}",
        "",
        "## File Inventory (Line Counts)",
        "| File | Lines | Empty | Placeholder-Only |",
        "|---|---:|:---:|:---:|",
    ]

    for entry in sorted(files, key=lambda f: f.path.relative_to(ROOT).as_posix()):
        rel = entry.path.relative_to(ROOT).as_posix()
        lines.append(f"| `{rel}` | {entry.line_count} | {'yes' if entry.is_empty else 'no'} | {'yes' if entry.placeholder_only else 'no'} |")

    lines.extend(["", "## Python AST Inventory"])
    for analysis in sorted(py_analyses, key=lambda a: a.path.relative_to(ROOT).as_posix()):
        rel = analysis.path.relative_to(ROOT).as_posix()
        lines.append("")
        lines.append(f"### `{rel}`")
        if analysis.parse_error:
            lines.append(f"- Parse error: {analysis.parse_error}")
            continue

        lines.append("- Classes:")
        if analysis.classes:
            lines.extend([f"  - {name}" for name in analysis.classes])
        else:
            lines.append("  - (none)")

        lines.append("- Functions:")
        if analysis.functions:
            lines.extend([f"  - {name}" for name in analysis.functions])
        else:
            lines.append("  - (none)")

        lines.append("- Missing imports:")
        if analysis.missing_imports:
            lines.extend([f"  - {imp}" for imp in analysis.missing_imports])
        else:
            lines.append("  - (none)")

    lines.extend(["", "## Findings"])
    if not empty_files and not placeholder_files and not missing_imports and not parse_errors:
        lines.append("- No critical repository health issues detected.")
    else:
        for entry in empty_files:
            rel = entry.path.relative_to(ROOT).as_posix()
            lines.append(f"- Empty file: `{rel}`")
        for entry in placeholder_files:
            rel = entry.path.relative_to(ROOT).as_posix()
            lines.append(f"- Placeholder-only file: `{rel}`")
        for analysis in missing_imports:
            rel = analysis.path.relative_to(ROOT).as_posix()
            imports = ", ".join(analysis.missing_imports)
            lines.append(f"- Missing imports in `{rel}`: {imports}")
        for analysis in parse_errors:
            rel = analysis.path.relative_to(ROOT).as_posix()
            lines.append(f"- Parse error in `{rel}`: {analysis.parse_error}")

    return "\n".join(lines) + "\n"


def run_audit() -> Path:
    files = collect_file_entries()
    py_analyses = analyze_python_files(files)
    report = render_report(files, py_analyses)
    REPORT_PATH.write_text(report, encoding="utf-8")
    return REPORT_PATH


def main() -> None:
    report_path = run_audit()
    print(f"Repository audit complete: {report_path}")


if __name__ == "__main__":
    main()
