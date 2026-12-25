"""SARIF 2.1.0 exporter for Agentic PR Reviewer findings."""

from typing import List
from src.agents import ReviewFinding


SEVERITY_TO_SARIF_LEVEL = {
    "CRITICAL": "error",
    "HIGH": "error",
    "MEDIUM": "warning",
    "LOW": "note",
}


def to_sarif(findings: List[ReviewFinding], uri: str = "submission.py") -> dict:
    """Convert ReviewFinding objects into a SARIF 2.1.0 compliant dictionary."""
    results = []
    for f in findings:
        results.append({
            "ruleId": f"{f.agent}/{f.severity}",
            "level": SEVERITY_TO_SARIF_LEVEL.get(f.severity, "warning"),
            "message": {"text": f.message},
            "locations": [
                {
                    "physicalLocation": {
                        "artifactLocation": {"uri": uri},
                        "region": {"startLine": max(1, int(f.line))},
                    }
                }
            ],
        })

    return {
        "$schema": "https://raw.githubusercontent.com/oasis-tcs/sarif-spec/master/Schemata/sarif-schema-2.1.0.json",
        "version": "2.1.0",
        "runs": [
            {
                "tool": {
                    "driver": {
                        "name": "AgenticPRReviewer",
                        "version": "1.1.0",
                    }
                },
                "results": results,
            }
        ],
    }
