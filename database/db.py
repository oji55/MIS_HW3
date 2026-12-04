"""Database layer: owns the SQLite connection and schema initialization."""

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "todo.db"
SCHEMA_PATH = Path(__file__).resolve().parent / "schema.sql"


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    with get_connection() as connection:
        connection.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
