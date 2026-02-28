from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional

from app.models.db import get_connection, execute, query_all


@dataclass
class Project:
    id: int
    name: str
    description: Optional[str]
    created_at: str
    updated_at: str


class ProjectService:
    """项目管理：创建 / 列出 / 删除。"""

    @staticmethod
    def list_projects() -> List[Project]:
        conn = get_connection()
        rows = query_all(conn, "SELECT * FROM projects ORDER BY created_at DESC")
        return [
            Project(
                id=row["id"],
                name=row["name"],
                description=row["description"],
                created_at=row["created_at"],
                updated_at=row["updated_at"],
            )
            for row in rows
        ]

    @staticmethod
    def create_project(name: str, description: str | None = None) -> Project:
        now = datetime.utcnow().isoformat()
        conn = get_connection()
        cur = execute(
            conn,
            """
            INSERT INTO projects (name, description, created_at, updated_at)
            VALUES (?, ?, ?, ?)
            """,
            (name, description, now, now),
        )
        project_id = cur.lastrowid
        return Project(
            id=project_id,
            name=name,
            description=description,
            created_at=now,
            updated_at=now,
        )

    @staticmethod
    def delete_project(project_id: int) -> None:
        conn = get_connection()
        execute(conn, "DELETE FROM projects WHERE id = ?", (project_id,))

