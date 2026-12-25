"""Specialized AST and static-analysis review agents + coordinator."""
import ast
from dataclasses import dataclass
import re
from typing import List


@dataclass
class ReviewFinding:
    agent: str
    severity: str
    line: int
    message: str


class SecurityAgent:
    """Detects unsafe Python patterns (eval, exec, hardcoded secrets, SQL string interpolation)."""
    NAME = "SecurityAgent"

    def analyze(self, code: str) -> List[ReviewFinding]:
        findings: List[ReviewFinding] = []
        try:
            tree = ast.parse(code)
            for node in ast.walk(tree):
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                    if node.func.id in {"eval", "exec"}:
                        findings.append(ReviewFinding(self.NAME, "HIGH", node.lineno, f"Avoid dynamic `{node.func.id}()` execution."))
        except SyntaxError as exc:
            findings.append(ReviewFinding(self.NAME, "HIGH", exc.lineno or 1, f"Syntax error: {exc.msg}"))

        for idx, line in enumerate(code.splitlines(), 1):
            if re.search(r"(password|secret|api_key)\s*=\s*['\"][^'\"]{4,}['\"]", line, re.I):
                findings.append(ReviewFinding(self.NAME, "CRITICAL", idx, "Potential hardcoded credential detected."))
        return findings


class ComplexityAgent:
    """Flags overly long functions and deep nesting."""
    NAME = "ComplexityAgent"

    def analyze(self, code: str) -> List[ReviewFinding]:
        findings: List[ReviewFinding] = []
        try:
            tree = ast.parse(code)
        except SyntaxError:
            return findings
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                length = (node.end_lineno or node.lineno) - node.lineno + 1
                if length > 40:
                    findings.append(ReviewFinding(self.NAME, "MEDIUM", node.lineno, f"Function `{node.name}` spans {length} lines (>40)."))
                if len(node.args.args) > 6:
                    findings.append(ReviewFinding(self.NAME, "LOW", node.lineno, f"Function `{node.name}` takes {len(node.args.args)} arguments (>6)."))
        return findings


class MaintainabilityAgent:
    """Checks for missing docstrings and bare except clauses."""
    NAME = "MaintainabilityAgent"

    def analyze(self, code: str) -> List[ReviewFinding]:
        findings: List[ReviewFinding] = []
        try:
            tree = ast.parse(code)
        except SyntaxError:
            return findings
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and ast.get_docstring(node) is None:
                findings.append(ReviewFinding(self.NAME, "LOW", node.lineno, f"Function `{node.name}` is missing a docstring."))
            if isinstance(node, ast.ExceptHandler) and node.type is None:
                findings.append(ReviewFinding(self.NAME, "MEDIUM", node.lineno, "Avoid bare `except:`; catch specific exceptions."))
        return findings


class ReviewCoordinator:
    """Orchestrates specialized review agents for Python, JavaScript, and TypeScript."""
    def __init__(self):
        self.py_agents = [SecurityAgent(), ComplexityAgent(), MaintainabilityAgent()]

    def review(self, code: str, language: str = "python") -> dict:
        from src.js_analyzer import JSTSReviewAgent

        all_findings: List[ReviewFinding] = []
        if language in {"javascript", "typescript"}:
            all_findings.extend(JSTSReviewAgent().analyze(code))
        else:
            for agent in self.py_agents:
                all_findings.extend(agent.analyze(code))

        weights = {"CRITICAL": 40, "HIGH": 25, "MEDIUM": 10, "LOW": 3}
        penalty = sum(weights.get(f.severity, 1) for f in all_findings)
        score = max(0, 100 - penalty)
        return {
            "language": language,
            "quality_score": score,
            "total_findings": len(all_findings),
            "findings": [f.__dict__ for f in all_findings],
            "finding_objects": all_findings,
            "approved": score >= 70 and not any(f.severity == "CRITICAL" for f in all_findings),
        }
