"""JavaScript and TypeScript static security & quality analyzer."""

import re
from typing import List
from src.agents import ReviewFinding


class JSTSReviewAgent:
    """Detects common JS/TS security & maintainability anti-patterns."""
    NAME = "JSTSReviewAgent"

    RULES = [
        ("HIGH", re.compile(r"\beval\s*\("), "Avoid `eval()` in JavaScript/TypeScript."),
        ("HIGH", re.compile(r"dangerouslySetInnerHTML|\.innerHTML\s*="), "Potential XSS sink via raw HTML injection."),
        ("CRITICAL", re.compile(r"(api_key|secret|token|password)\s*[:=]\s*['\"][^'\"]{6,}['\"]", re.I), "Potential hardcoded credential in JS/TS."),
        ("LOW", re.compile(r"\bconsole\.log\s*\("), "Remove debug `console.log()` statements before merging."),
    ]

    def analyze(self, code: str) -> List[ReviewFinding]:
        findings: List[ReviewFinding] = []
        for idx, line in enumerate(code.splitlines(), 1):
            for sev, pattern, msg in self.RULES:
                if pattern.search(line):
                    findings.append(ReviewFinding(self.NAME, sev, idx, msg))
        return findings
