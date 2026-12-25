"""SQLite audit log for code review runs."""
import json
import sqlite3
from pathlib import Path


class ReviewAuditStore:
    def __init__(self, db_path: Path = Path("data/reviews.db")):
        db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(db_path), check_same_thread=False)
        self.conn.execute(
            "CREATE TABLE IF NOT EXISTS reviews (id INTEGER PRIMARY KEY, repo TEXT, pr_id TEXT, score INTEGER, approved INTEGER, report_json TEXT)"
        )
        self.conn.commit()

    def save(self, repo: str, pr_id: str, report: dict) -> int:
        cur = self.conn.execute(
            "INSERT INTO reviews (repo, pr_id, score, approved, report_json) VALUES (?, ?, ?, ?, ?)",
            (repo, pr_id, report["quality_score"], int(report["approved"]), json.dumps(report)),
        )
        self.conn.commit()
        return int(cur.lastrowid)

    def list_recent(self, limit: int = 20) -> list[dict]:
        rows = self.conn.execute("SELECT id, repo, pr_id, score, approved FROM reviews ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
        return [{"id": r[0], "repo": r[1], "pr_id": r[2], "score": r[3], "approved": bool(r[4])} for r in rows]
