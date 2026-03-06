"""Cross-chapter terminology and banned-phrase consistency checks."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Dict, List

from agents.common import read_governance, read_prompt, write_log


@dataclass(slots=True)
class ConsistencyFinding:
    chapter_id: str
    issue: str
    severity: str


class ConsistencyAgent:
    def __init__(self) -> None:
        self.prompt = read_prompt("consistency_prompt.md")
        self.banned_phrases = [
            line.strip("- ").strip()
            for line in read_governance("banned_phrases.md").splitlines()
            if line.strip() and not line.strip().startswith("#")
        ]
        self.preferred_terms = {
            r"\bstenographer(s)?\b": "voice writer(s)",
            r"\bCSR\b": "CVR/CER",
            r"\bsteno\s+notes\b": "audio",
        }

    def run(self, chapters: Dict[str, str]) -> str:
        findings: List[ConsistencyFinding] = []
        for chapter_id, text in chapters.items():
            for pattern, replacement in self.preferred_terms.items():
                if re.search(pattern, text, flags=re.IGNORECASE):
                    findings.append(
                        ConsistencyFinding(
                            chapter_id=chapter_id,
                            issue=f"Preferred terminology violation: replace pattern '{pattern}' with '{replacement}'.",
                            severity="FLAG",
                        )
                    )
            for banned in self.banned_phrases:
                if banned and banned.lower() in text.lower():
                    findings.append(
                        ConsistencyFinding(
                            chapter_id=chapter_id,
                            issue=f"Banned phrase found: '{banned}'.",
                            severity="FAIL",
                        )
                    )

        if not findings:
            report = "# Consistency Report\n\nStatus: PASS\n\nNo terminology or banned-phrase issues found."
        else:
            lines = ["# Consistency Report", "", "Status: ISSUES FOUND", "", "## Findings"]
            for finding in findings:
                lines.append(f"- [{finding.severity}] Chapter {finding.chapter_id}: {finding.issue}")
            report = "\n".join(lines)

        write_log("consistency_report", report)
        return report
