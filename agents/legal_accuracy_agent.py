"""Legal accuracy checks for transcript standards and citation format."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import List

from agents.common import read_prompt, write_log


@dataclass(slots=True)
class LegalFinding:
    check: str
    severity: str
    detail: str


class LegalAccuracyAgent:
    def __init__(self) -> None:
        self.prompt = read_prompt("legal_accuracy_prompt.md")
        self.citation_pattern = re.compile(
            r"\*?[A-Z][\w\.'-]+\s+v\.\s+[A-Z][\w\.'-]+\*?,\s+\d+\s+[A-Za-z\.]+\s+\d+\s+\((?:[A-Za-z\.\s]+\s+)?\d{4}\)",
            flags=re.MULTILINE,
        )

    def run(self, chapter_id: str, chapter_text: str) -> str:
        findings: List[LegalFinding] = []

        if "??" in chapter_text or "!!" in chapter_text:
            findings.append(LegalFinding("punctuation_liability", "FLAG", "Found high-risk punctuation patterns (?? or !!)."))

        if "[inaudible]" not in chapter_text.lower() and "inaudible" in chapter_text.lower():
            findings.append(
                LegalFinding(
                    "verbatim_reporting",
                    "FLAG",
                    "Mentioned inaudible content without bracketed notation '[inaudible]'.",
                )
            )

        if "Q:" in chapter_text and "A:" not in chapter_text:
            findings.append(
                LegalFinding(
                    "deposition_format",
                    "FAIL",
                    "Detected Q: markers without corresponding A: markers.",
                )
            )

        citations = self.citation_pattern.findall(chapter_text)
        if " v. " in chapter_text and not citations:
            findings.append(
                LegalFinding(
                    "citation_format",
                    "FAIL",
                    "Detected potential case citation text not matching required legal citation pattern.",
                )
            )

        if not findings:
            report = (
                f"# Legal Accuracy Report: Chapter {chapter_id}\n\n"
                "Verdict: PASS\n\n"
                "All automated checks passed: punctuation liability, verbatim standards, transcript formatting, and case citation structure."
            )
        else:
            lines = [f"# Legal Accuracy Report: Chapter {chapter_id}", "", "Verdict: ISSUES FOUND", "", "## Findings"]
            for item in findings:
                lines.append(f"- [{item.severity}] {item.check}: {item.detail}")
            report = "\n".join(lines)

        write_log(f"legal_accuracy_chapter_{chapter_id}", report)
        return report
