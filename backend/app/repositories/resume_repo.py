from typing import Any
from uuid import UUID

from psycopg import Connection


def list_by_user(conn: Connection, user_id: UUID) -> list[dict[str, Any]]:
    return conn.execute(
        """
        SELECT id, user_id, title, created_at
        FROM resumes
        WHERE user_id = %s
        ORDER BY created_at DESC
        """,
        (user_id,),
    ).fetchall()


def create(
    conn: Connection,
    user_id: UUID,
    title: str,
    extracted_text: str | None,
) -> dict[str, Any]:
    row = conn.execute(
        """
        INSERT INTO resumes (user_id, title, extracted_text)
        VALUES (%s, %s, %s)
        RETURNING id, user_id, title, extracted_text, created_at
        """,
        (user_id, title, extracted_text),
    ).fetchone()
    conn.commit()
    return row  # type: ignore[return-value]


def delete(conn: Connection, user_id: UUID, resume_id: UUID) -> bool:
    result = conn.execute(
        "DELETE FROM resumes WHERE id = %s AND user_id = %s",
        (resume_id, user_id),
    )
    conn.commit()
    return result.rowcount > 0