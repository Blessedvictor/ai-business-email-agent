import sqlite3
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path


class AgentStateManager:
    def __init__(self, db_path="data/agent_state.db"):
        self.db_path = db_path

        Path(db_path).parent.mkdir(parents=True, exist_ok=True)

        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS agent_runs (
                    run_id TEXT PRIMARY KEY,
                    objective TEXT NOT NULL,
                    status TEXT NOT NULL,
                    current_task TEXT,
                    current_step TEXT,
                    completed_actions TEXT NOT NULL,
                    failed_actions TEXT NOT NULL,
                    pending_approvals TEXT NOT NULL,
                    execution_history TEXT NOT NULL,
                    can_resume INTEGER NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            """)

    def create_run(self, objective):
        run_id = str(uuid.uuid4())
        now = datetime.now(timezone.utc).isoformat()

        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                INSERT INTO agent_runs (
                    run_id, objective, status, current_task,
                    current_step, completed_actions, failed_actions,
                    pending_approvals, execution_history, can_resume,
                    created_at, updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                run_id,
                objective,
                "created",
                None,
                None,
                "[]",
                "[]",
                "[]",
                "[]",
                1,
                now,
                now
            ))

        return self.get_run(run_id)

    def get_run(self, run_id):
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            row = conn.execute(
                "SELECT * FROM agent_runs WHERE run_id = ?",
                (run_id,)
            ).fetchone()

        if row is None:
            return None

        state = dict(row)

        for field in [
            "completed_actions",
            "failed_actions",
            "pending_approvals",
            "execution_history"
        ]:
            state[field] = json.loads(state[field])

        state["can_resume"] = bool(state["can_resume"])

        return state

    def update_run(self, run_id, **updates):
        allowed_fields = {
            "status",
            "current_task",
            "current_step",
            "completed_actions",
            "failed_actions",
            "pending_approvals",
            "execution_history",
            "can_resume"
        }

        invalid = set(updates) - allowed_fields
        if invalid:
            raise ValueError(f"Invalid state fields: {invalid}")

        if not updates:
            return self.get_run(run_id)

        for field in [
            "completed_actions",
            "failed_actions",
            "pending_approvals",
            "execution_history"
        ]:
            if field in updates:
                updates[field] = json.dumps(updates[field])

        if "can_resume" in updates:
            updates["can_resume"] = int(updates["can_resume"])

        updates["updated_at"] = datetime.now(
            timezone.utc
        ).isoformat()

        assignments = ", ".join(
            f"{field} = ?" for field in updates
        )

        values = list(updates.values()) + [run_id]

        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                f"""
                UPDATE agent_runs
                SET {assignments}
                WHERE run_id = ?
                """,
                values
            )

            if cursor.rowcount == 0:
                raise ValueError("Agent run not found")

        return self.get_run(run_id)

    def add_event(self, run_id, event):
        state = self.get_run(run_id)

        if state is None:
            raise ValueError("Agent run not found")

        history = state["execution_history"]
        history.append({
            "event": event,
            "timestamp": datetime.now(timezone.utc).isoformat()
        })

        return self.update_run(
            run_id,
            execution_history=history
        )

    def list_runs(self, limit=20):
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute("""
                SELECT run_id, objective, status,
                       created_at, updated_at
                FROM agent_runs
                ORDER BY created_at DESC
                LIMIT ?
            """, (limit,)).fetchall()

        return [dict(row) for row in rows]
