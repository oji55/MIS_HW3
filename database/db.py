"""Database layer: connections and schema bootstrap.

Local development uses SQLite. Containers use PostgreSQL via DATABASE_URL.
"""

import os
import sqlite3
from pathlib import Path

DATABASE_URL = os.getenv("DATABASE_URL", "").strip()
DB_PATH = Path(__file__).resolve().parent / "todo.db"
SQLITE_SCHEMA = Path(__file__).resolve().parent / "schema.sql"
POSTGRES_SCHEMA = Path(__file__).resolve().parent / "schema_postgres.sql"


def is_postgres():
    return bool(DATABASE_URL)


def get_connection():
    if is_postgres():
        import psycopg2
        from psycopg2.extras import RealDictCursor

        return psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def adapt(sql):
    return sql.replace("?", "%s") if is_postgres() else sql


def execute(connection, sql, params=()):
    if is_postgres():
        cursor = connection.cursor()
        cursor.execute(adapt(sql), params)
        return cursor
    return connection.execute(adapt(sql), params)


def init_db():
    schema = POSTGRES_SCHEMA if is_postgres() else SQLITE_SCHEMA
    statements = schema.read_text(encoding="utf-8")
    with get_connection() as connection:
        if is_postgres():
            with connection.cursor() as cursor:
                cursor.execute(statements)
        else:
            connection.executescript(statements)
