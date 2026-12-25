# Agentic PR Reviewer

Multi-agent automated code review system with AST security, complexity, and maintainability agents, FastAPI backend, and SQLite audit history.

## Tech Stack

Python 3.11 · FastAPI · Python AST · JS/TS Static Analyzer · SARIF 2.1.0 · SQLite · Pydantic · Docker · GitHub Actions · pytest

## Features

- **Multi-Language Analysis:** Python AST (`SecurityAgent`, `ComplexityAgent`, `MaintainabilityAgent`) and JavaScript/TypeScript (`JSTSReviewAgent`) for XSS, `eval()`, and hardcoded credentials.
- **SARIF 2.1.0 Export:** `POST /api/v1/review/sarif` outputs standard SARIF 2.1.0 JSON compatible with GitHub Code Scanning.
- **Audit Persistence:** SQLite-backed review history (`GET /api/v1/reviews`).

## Architecture

```mermaid
flowchart LR
    Client[Client / CLI] --> API[FastAPI Layer & Auth]
    API --> Core[Core Engine / Agents]
    Core --> Store[(SQLite / Index)]
```

## Installation & Environment Variables

```bash
git clone https://github.com/Xtalber/agentic-pr-reviewer.git
cd agentic-pr-reviewer
pip install -r requirements.txt
uvicorn src.api:app --reload
```

## Testing

```bash
pytest -v
```

## Deployment (Docker)

```bash
docker build -t agentic-pr-reviewer .
docker run -p 8000:8000 agentic-pr-reviewer
```

## License

MIT License — see [LICENSE](LICENSE).
