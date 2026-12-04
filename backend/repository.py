"""Repository layer: the only backend module that talks to the database."""

from database.db import get_connection


def _to_dict(row):
    return {
        "id": row["id"],
        "title": row["title"],
        "completed": bool(row["completed"]),
        "created_at": row["created_at"],
    }


def get_all_tasks():
    with get_connection() as connection:
        rows = connection.execute(
            "SELECT id, title, completed, created_at FROM tasks ORDER BY id DESC"
        ).fetchall()
    return [_to_dict(row) for row in rows]


def get_task(task_id):
    with get_connection() as connection:
        row = connection.execute(
            "SELECT id, title, completed, created_at FROM tasks WHERE id = ?",
            (task_id,),
        ).fetchone()
    return _to_dict(row) if row else None


def create_task(title):
    with get_connection() as connection:
        cursor = connection.execute("INSERT INTO tasks (title) VALUES (?)", (title,))
        task_id = cursor.lastrowid
    return get_task(task_id)


def update_task(task_id, title, completed):
    with get_connection() as connection:
        connection.execute(
            "UPDATE tasks SET title = ?, completed = ? WHERE id = ?",
            (title, int(completed), task_id),
        )
    return get_task(task_id)


def set_completed(task_id, completed):
    with get_connection() as connection:
        connection.execute(
            "UPDATE tasks SET completed = ? WHERE id = ?",
            (int(completed), task_id),
        )
    return get_task(task_id)


def delete_task(task_id):
    with get_connection() as connection:
        cursor = connection.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    return cursor.rowcount > 0
