"""Repository layer: the only backend module that executes SQL."""

from datetime import datetime

from database.db import execute, get_connection, is_postgres


def _flag(value):
    return bool(value) if is_postgres() else int(value)


def _to_dict(row):
    created_at = row["created_at"]
    if isinstance(created_at, datetime):
        created_at = created_at.strftime("%Y-%m-%d %H:%M:%S")
    return {
        "id": row["id"],
        "title": row["title"],
        "completed": bool(row["completed"]),
        "created_at": created_at,
    }


def get_all_tasks():
    with get_connection() as connection:
        cursor = execute(
            connection,
            "SELECT id, title, completed, created_at FROM tasks ORDER BY id DESC",
        )
        rows = cursor.fetchall()
    return [_to_dict(row) for row in rows]


def get_task(task_id):
    with get_connection() as connection:
        cursor = execute(
            connection,
            "SELECT id, title, completed, created_at FROM tasks WHERE id = ?",
            (task_id,),
        )
        row = cursor.fetchone()
    return _to_dict(row) if row else None


def create_task(title):
    with get_connection() as connection:
        if is_postgres():
            cursor = execute(
                connection,
                "INSERT INTO tasks (title) VALUES (?) RETURNING id",
                (title,),
            )
            task_id = cursor.fetchone()["id"]
        else:
            cursor = execute(connection, "INSERT INTO tasks (title) VALUES (?)", (title,))
            task_id = cursor.lastrowid
    return get_task(task_id)


def update_task(task_id, title, completed):
    with get_connection() as connection:
        execute(
            connection,
            "UPDATE tasks SET title = ?, completed = ? WHERE id = ?",
            (title, _flag(completed), task_id),
        )
    return get_task(task_id)


def set_completed(task_id, completed):
    with get_connection() as connection:
        execute(
            connection,
            "UPDATE tasks SET completed = ? WHERE id = ?",
            (_flag(completed), task_id),
        )
    return get_task(task_id)


def delete_task(task_id):
    with get_connection() as connection:
        cursor = execute(connection, "DELETE FROM tasks WHERE id = ?", (task_id,))
    return cursor.rowcount > 0
