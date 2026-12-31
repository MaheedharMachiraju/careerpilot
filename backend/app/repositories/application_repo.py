from typing import Any
from uuid import UUID

from psycopg import Connection


def list_by_user(
    conn: Connection, user_id: UUID, limit: int = 20, offset: int = 0
) -> tuple[list[dict[str, Any]], int]:
    rows = conn.execute(
        """
        SELECT id, user_id, company, role, job_url, location, status,
               applied_on, follow_up_on, resume_id, job_description, notes,
               created_at, updated_at
        FROM applications
        WHERE user_id = %s
        ORDER BY created_at DESC
        LIMIT %s OFFSET %s
        """,
        (user_id, limit, offset),
    ).fetchall()

    count_row = conn.execute(
        "SELECT COUNT(*) AS total FROM applications WHERE user_id = %s",
        (user_id,),
    ).fetchone()
    total = count_row["total"] if count_row else 0
    return rows, total