"""FastAPI service & dark-themed UI for Agentic PR Reviewer."""
import logging
import os
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field
from src.agents import ReviewCoordinator
from src.storage import ReviewAuditStore

logging.basicConfig(level=logging.INFO)
API_TOKEN = os.getenv("REVIEWER_API_TOKEN", "dev-token")

app = FastAPI(title="Agentic PR Reviewer", version="1.0.0")
coordinator = ReviewCoordinator()
store = ReviewAuditStore()


def verify_token(x_api_key: str | None = Header(default=None)):
    if x_api_key is not None and x_api_key != API_TOKEN:
        raise HTTPException(status_code=401, detail="Invalid API key")


class ReviewRequest(BaseModel):
    repo: str = Field(min_length=2, max_length=120)
    pr_id: str = Field(min_length=1, max_length=40)
    code: str = Field(min_length=1, max_length=50000)


@app.get("/", response_class=HTMLResponse)
def ui():
    return "<html><body style='background:#0d1117;color:#e6edf3;font-family:sans-serif'><h1>Agentic PR Reviewer</h1><p>Multi-Agent AST Security & Quality Gate</p></body></html>"


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/v1/review", dependencies=[Depends(verify_token)])
def run_review(req: ReviewRequest):
    report = coordinator.review(req.code)
    review_id = store.save(req.repo, req.pr_id, report)
    return {"review_id": review_id, **report}


@app.get("/api/v1/reviews")
def history():
    return {"reviews": store.list_recent()}
