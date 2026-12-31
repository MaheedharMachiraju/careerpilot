from typing import Any
from uuid import UUID

from psycopg import Connection


def get_stats(conn: Connection, user_id: UUID) -> dict[str, Any]:
    summary = conn.execute(
        """
        SELECT
            COUNT(*) AS total,
            COUNT(*) FILTER (
                WHERE status IN ('assessment', 'interview', 'offer')
            ) AS responses,
            COUNT(*) FILTER (WHERE status = 'interview') AS interviews,
            COUNT(*) FILTER (WHERE status = 'offer') AS offers
        FROM applications
        WHERE user_id = %s
        """,
        (user_id,),
    ).fetchone()

    status_rows = conn.execute(
        """
        SELECT status, COUNT(*) AS count
        FROM applications
        WHERE user_id = %s
        GROUP BY status
        """,
        (user_id,),
    ).fetchall()

    total = summary["total"] if summary else 0
    responses = summary["responses"] if summary else 0
    response_rate = round((responses / total) * 100, 1) if total > 0 else 0.0

    return {
        "total": total,
        "interviews": summary["interviews"] if summary else 0,
        "offers": summary["offers"] if summary else 0,
        "response_rate": response_rate,
        "by_status": {row["status"]: row["count"] for row in status_rows},
    }


def get_due_follow_ups(conn: Connection, user_id: UUID) -> list[dict[str, Any]]:
    return conn.execute(
        """
        SELECT id, company, role, status, follow_up_on
        FROM applications
        WHERE user_id = %s
          AND follow_up_on IS NOT NULL
          AND follow_up_on <= CURRENT_DATE
          AND status NOT IN ('rejected', 'withdrawn', 'offer')
        ORDER BY follow_up_on ASC
        LIMIT 20
        """,
        (user_id,),
    ).fetchall()