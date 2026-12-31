from typing import Any
from uuid import UUID

from psycopg import Connection

COLUMNS = """
    id, user_id, company, role, job_url, location, status,
    applied_on, follow_up_on, resume_id, job_description, notes,
    created_at, updated_at
"""


def list_by_user(
    conn: Connection,
    user_id: UUID,
    status: str | None = None,
    q: str | None = None,
    limit: int = 20,
    offset: int = 0,
) -> tuple[list[dict[str, Any]], int]:
    conditions = ["user_id = %s"]
    params: list[Any] = [user_id]

    if status:
        conditions.append("status = %s")
        params.append(status)

    if q:
        conditions.append("(company ILIKE %s OR role ILIKE %s)")
        like = f"%{q}%"
        params.extend([like, like])

    where_clause = " AND ".join(conditions)

    rows = conn.execute(
        f"""
        SELECT {COLUMNS}
        FROM applications
        WHERE {where_clause}
        ORDER BY created_at DESC
        LIMIT %s OFFSET %s
        """,
        (*params, limit, offset),
    ).fetchall()

    count_row = conn.execute(
        f"SELECT COUNT(*) AS total FROM applications WHERE {where_clause}",
        tuple(params),
    ).fetchone()
    total = count_row["total"] if count_row else 0
    return rows, total


def get_by_id(
    conn: Connection, user_id: UUID, application_id: UUID
) -> dict[str, Any] | None:
    return conn.execute(
        f"SELECT {COLUMNS} FROM applications WHERE id = %s AND user_id = %s",
        (application_id, user_id),
    ).fetchone()


def create(
    conn: Connection, user_id: UUID, data: dict[str, Any]
) -> dict[str, Any]:
    row = conn.execute(
        f"""
        INSERT INTO applications (
            user_id, company, role, job_url, location, status,
            applied_on, follow_up_on, resume_id, job_description, notes
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        RETURNING {COLUMNS}
        """,
        (
            user_id,
            data["company"],
            data["role"],
            data.get("job_url"),
            data.get("location"),
            data["status"],
            data.get("applied_on"),
            data.get("follow_up_on"),
            data.get("resume_id"),
            data.get("job_description"),
            data.get("notes"),
        ),
    ).fetchone()
    conn.commit()
    return row  # type: ignore[return-value]


def update(
    conn: Connection,
    user_id: UUID,
    application_id: UUID,
    fields: dict[str, Any],
) -> dict[str, Any] | None:
    allowed = {
        "company",
        "role",
        "job_url",
        "location",
        "applied_on",
        "follow_up_on",
        "resume_id",
        "job_description",
        "notes",
    }
    updates = {k: v for k, v in fields.items() if k in allowed}
    if not updates:
        return get_by_id(conn, user_id, application_id)

    set_clause = ", ".join(f"{col} = %s" for col in updates)
    params = [*updates.values(), application_id, user_id]

    row = conn.execute(
        f"""
        UPDATE applications
        SET {set_clause}, updated_at = now()
        WHERE id = %s AND user_id = %s
        RETURNING {COLUMNS}
        """,
        tuple(params),
    ).fetchone()
    conn.commit()
    return row


def update_status(
    conn: Connection,
    user_id: UUID,
    application_id: UUID,
    status: str,
    clear_follow_up: bool = False,
) -> dict[str, Any] | None:
    if clear_follow_up:
        sql = f"""
            UPDATE applications
            SET status = %s, follow_up_on = NULL, updated_at = now()
            WHERE id = %s AND user_id = %s
            RETURNING {COLUMNS}
        """
    else:
        sql = f"""
            UPDATE applications
            SET status = %s, updated_at = now()
            WHERE id = %s AND user_id = %s
            RETURNING {COLUMNS}
        """
    row = conn.execute(sql, (status, application_id, user_id)).fetchone()
    conn.commit()
    return row


def delete(conn: Connection, user_id: UUID, application_id: UUID) -> bool:
    result = conn.execute(
        "DELETE FROM applications WHERE id = %s AND user_id = %s",
        (application_id, user_id),
    )
    conn.commit()
    return result.rowcount > 0