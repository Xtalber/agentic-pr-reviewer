# Agentic PR Reviewer

Multi-agent automated code review system with AST security, complexity, and maintainability agents, FastAPI backend, and SQLite audit history.

## Tech Stack

Python 3.11 · FastAPI · AST · SQLite · Pydantic · Docker · GitHub Actions · pytest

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
