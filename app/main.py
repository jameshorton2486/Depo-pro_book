"""CLI entrypoint for legal_transcription_book."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

from app.config import ensure_runtime_dirs
from app.module_loader import load_module
from app.structured_logging import log_event


book_loader = load_module("book_loader", ROOT / "io" / "book_loader.py")
exporter = load_module("exporter", ROOT / "io" / "exporter.py")


def run_draft(chapter: str) -> None:
    from agents.draft_agent import DraftAgent

    log_event("draft_command", "started", chapter_id=chapter)
    chapter_text = book_loader.read_chapter(chapter) if book_loader.chapter_path(chapter).exists() else ""
    result = DraftAgent().run(chapter_id=chapter, chapter_seed_text=chapter_text)
    book_loader.write_chapter(chapter, result)
    log_event("draft_command", "completed", chapter_id=chapter, details={"chars": len(result)})
    print(f"Draft complete for chapter {chapter}: {book_loader.chapter_path(chapter)}")


def run_verify(chapter: str) -> None:
    from agents.verify_agent import VerifyAgent

    log_event("verify_command", "started", chapter_id=chapter)
    chapter_text = book_loader.read_chapter(chapter)
    report = VerifyAgent().run(chapter_id=chapter, chapter_text=chapter_text)
    log_event("verify_command", "completed", chapter_id=chapter, details={"chars": len(report)})
    print(report)


def run_refine(chapter: str) -> None:
    from agents.refine_agent import RefineAgent
    from agents.verify_agent import VerifyAgent

    log_event("refine_command", "started", chapter_id=chapter)
    chapter_text = book_loader.read_chapter(chapter)
    verify_report = VerifyAgent().run(chapter_id=chapter, chapter_text=chapter_text)
    refined = RefineAgent().run(chapter_id=chapter, chapter_text=chapter_text, verification_report=verify_report)
    if "## REFINED_CHAPTER" in refined:
        chapter_text = refined.split("## REFINED_CHAPTER", maxsplit=1)[1].strip()
    else:
        chapter_text = refined
    book_loader.write_chapter(chapter, chapter_text)
    log_event("refine_command", "completed", chapter_id=chapter, details={"chars": len(chapter_text)})
    print(f"Refine complete for chapter {chapter}: {book_loader.chapter_path(chapter)}")


def run_full(chapter: str) -> None:
    from pipeline.chapter_pipeline import ChapterPipeline

    log_event("run_command", "started", chapter_id=chapter)
    result = ChapterPipeline().run(chapter)
    log_event("run_command", "completed", chapter_id=chapter)
    print(f"Pipeline complete for chapter {chapter}.")
    print("\nVerification summary:\n")
    print(result.verification_report)
    print("\nConsistency summary:\n")
    print(result.consistency_report)
    print("\nLegal accuracy summary:\n")
    print(result.legal_accuracy_report)


def run_audit() -> None:
    log_event("audit_command", "started")
    audit_script = ROOT / "tools" / "repo_audit.py"
    proc = subprocess.run([sys.executable, str(audit_script)], capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        log_event("audit_command", "failed", details={"stderr": proc.stderr.strip()})
        raise RuntimeError(proc.stderr.strip() or "Audit failed")
    log_event("audit_command", "completed")
    print(proc.stdout)


def run_export(chapter: str, fmt: str) -> None:
    log_event("export_command", "started", chapter_id=chapter, details={"format": fmt})
    if fmt == "markdown":
        out = exporter.export_markdown(chapter)
    elif fmt == "pdf":
        out = exporter.export_pdf(chapter)
    else:
        raise ValueError(f"Unsupported format: {fmt}")
    log_event("export_command", "completed", chapter_id=chapter, details={"format": fmt, "path": str(out)})
    print(f"Exported {fmt} to {out}")


def run_consistency() -> None:
    from agents.consistency_agent import ConsistencyAgent

    log_event("consistency_command", "started")
    chapters = book_loader.load_all_chapters()
    report = ConsistencyAgent().run(chapters)
    log_event("consistency_command", "completed", details={"chars": len(report)})
    print(report)


def run_legal_accuracy(chapter: str) -> None:
    from agents.legal_accuracy_agent import LegalAccuracyAgent

    log_event("legal_accuracy_command", "started", chapter_id=chapter)
    chapter_text = book_loader.read_chapter(chapter)
    report = LegalAccuracyAgent().run(chapter, chapter_text)
    log_event("legal_accuracy_command", "completed", chapter_id=chapter, details={"chars": len(report)})
    print(report)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="legal_transcription_book", description="AI editorial pipeline for legal transcription book development")
    subparsers = parser.add_subparsers(dest="command", required=True)

    draft = subparsers.add_parser("draft", help="Generate chapter draft")
    draft.add_argument("--chapter", required=True, help="Chapter number, e.g., 01")

    verify = subparsers.add_parser("verify", help="Verify chapter claims with web search")
    verify.add_argument("--chapter", required=True, help="Chapter number, e.g., 01")

    refine = subparsers.add_parser("refine", help="Refine chapter style and format")
    refine.add_argument("--chapter", required=True, help="Chapter number, e.g., 01")

    run = subparsers.add_parser("run", help="Run full 3-stage pipeline")
    run.add_argument("--chapter", required=True, help="Chapter number, e.g., 01")

    subparsers.add_parser("audit", help="Run repository audit")

    export = subparsers.add_parser("export", help="Export chapter output")
    export.add_argument("--chapter", required=True, help="Chapter number, e.g., 01")
    export.add_argument("--format", choices=["markdown", "pdf"], required=True)

    consistency = subparsers.add_parser("consistency", help="Run terminology consistency checks")
    consistency.add_argument("--all", action="store_true", help="Ignored flag; present for CLI ergonomics")

    legal = subparsers.add_parser("legal_accuracy", help="Run legal accuracy checks")
    legal.add_argument("--chapter", required=True, help="Chapter number, e.g., 01")

    return parser


def main() -> None:
    ensure_runtime_dirs()
    parser = build_parser()
    args = parser.parse_args()

    try:
        if args.command == "draft":
            run_draft(args.chapter)
        elif args.command == "verify":
            run_verify(args.chapter)
        elif args.command == "refine":
            run_refine(args.chapter)
        elif args.command == "run":
            run_full(args.chapter)
        elif args.command == "audit":
            run_audit()
        elif args.command == "export":
            run_export(args.chapter, args.format)
        elif args.command == "consistency":
            run_consistency()
        elif args.command == "legal_accuracy":
            run_legal_accuracy(args.chapter)
        else:
            parser.error(f"Unknown command: {args.command}")
    except Exception as exc:
        log_event("cli_command", "failed", details={"error": str(exc), "command": getattr(args, "command", "unknown")})
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
