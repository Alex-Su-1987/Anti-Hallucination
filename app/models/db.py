from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any, Iterable

from app.config import DB_PATH, ensure_directories


def get_connection() -> sqlite3.Connection:
    """获取 SQLite 连接（打开时自动初始化数据库结构）。"""
    ensure_directories()
    first_time = not Path(DB_PATH).exists()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    if first_time:
        initialize_schema(conn)
    return conn


def initialize_schema(conn: sqlite3.Connection) -> None:
    """创建基础表结构（幂等执行）。"""
    cursor = conn.cursor()

    cursor.executescript(
        """
        PRAGMA foreign_keys = ON;

        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            description TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS versions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER NOT NULL,
            parent_id INTEGER,
            title TEXT NOT NULL,
            notes TEXT,
            metadata_json TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE,
            FOREIGN KEY (parent_id) REFERENCES versions(id) ON DELETE SET NULL
        );

        CREATE TABLE IF NOT EXISTS branches (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            head_version_id INTEGER NOT NULL,
            UNIQUE (project_id, name),
            FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE,
            FOREIGN KEY (head_version_id) REFERENCES versions(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS resources (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER NOT NULL,
            version_id INTEGER NOT NULL,
            kind TEXT NOT NULL,
            uri TEXT NOT NULL,
            display_name TEXT NOT NULL,
            mime_type TEXT,
            extension TEXT,
            size_bytes INTEGER,
            metadata_json TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE,
            FOREIGN KEY (version_id) REFERENCES versions(id) ON DELETE CASCADE
        );
        """
    )

    conn.commit()


def execute(
    conn: sqlite3.Connection, sql: str, params: Iterable[Any] | None = None
) -> sqlite3.Cursor:
    """执行写入类 SQL 并返回 cursor。"""
    cur = conn.cursor()
    cur.execute(sql, tuple(params or ()))
    conn.commit()
    return cur


def query_all(
    conn: sqlite3.Connection, sql: str, params: Iterable[Any] | None = None
) -> list[sqlite3.Row]:
    """执行查询并返回所有结果。"""
    cur = conn.cursor()
    cur.execute(sql, tuple(params or ()))
    return list(cur.fetchall())


def query_one(
    conn: sqlite3.Connection, sql: str, params: Iterable[Any] | None = None
) -> sqlite3.Row | None:
    """执行查询并返回单条结果。"""
    cur = conn.cursor()
    cur.execute(sql, tuple(params or ()))
    return cur.fetchone()

