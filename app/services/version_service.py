from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional

from app.models.db import get_connection, execute, query_all


@dataclass
class Version:
    id: int
    project_id: int
    parent_id: Optional[int]
    title: str
    notes: Optional[str]
    metadata_json: Optional[str]
    created_at: str


@dataclass
class Branch:
    id: int
    project_id: int
    name: str
    head_version_id: int


class VersionService:
    """版本与分支管理。"""

    @staticmethod
    def list_versions(project_id: int) -> List[Version]:
        conn = get_connection()
        rows = query_all(
            conn,
            "SELECT * FROM versions WHERE project_id = ? ORDER BY created_at ASC",
            (project_id,),
        )
        return [
            Version(
                id=row["id"],
                project_id=row["project_id"],
                parent_id=row["parent_id"],
                title=row["title"],
                notes=row["notes"],
                metadata_json=row["metadata_json"],
                created_at=row["created_at"],
            )
            for row in rows
        ]

    @staticmethod
    def create_root_version(
        project_id: int, title: str, notes: str | None = None, metadata_json: str | None = None
    ) -> Version:
        return VersionService._create_version(
            project_id=project_id,
            parent_id=None,
            title=title,
            notes=notes,
            metadata_json=metadata_json,
        )

    @staticmethod
    def create_child_version(
        project_id: int,
        parent_id: int,
        title: str,
        notes: str | None = None,
        metadata_json: str | None = None,
    ) -> Version:
        return VersionService._create_version(
            project_id=project_id,
            parent_id=parent_id,
            title=title,
            notes=notes,
            metadata_json=metadata_json,
        )

    @staticmethod
    def _create_version(
        project_id: int,
        parent_id: int | None,
        title: str,
        notes: str | None,
        metadata_json: str | None,
    ) -> Version:
        now = datetime.utcnow().isoformat()
        conn = get_connection()
        cur = execute(
            conn,
            """
            INSERT INTO versions (project_id, parent_id, title, notes, metadata_json, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (project_id, parent_id, title, notes, metadata_json, now),
        )
        version_id = cur.lastrowid
        return Version(
            id=version_id,
            project_id=project_id,
            parent_id=parent_id,
            title=title,
            notes=notes,
            metadata_json=metadata_json,
            created_at=now,
        )

    @staticmethod
    def list_branches(project_id: int) -> List[Branch]:
        conn = get_connection()
        rows = query_all(
            conn,
            "SELECT * FROM branches WHERE project_id = ? ORDER BY name ASC",
            (project_id,),
        )
        return [
            Branch(
                id=row["id"],
                project_id=row["project_id"],
                name=row["name"],
                head_version_id=row["head_version_id"],
            )
            for row in rows
        ]

    @staticmethod
    def create_branch(project_id: int, name: str, start_version_id: int) -> Branch:
        conn = get_connection()
        cur = execute(
            conn,
            """
            INSERT INTO branches (project_id, name, head_version_id)
            VALUES (?, ?, ?)
            """,
            (project_id, name, start_version_id),
        )
        branch_id = cur.lastrowid
        return Branch(
            id=branch_id,
            project_id=project_id,
            name=name,
            head_version_id=start_version_id,
        )

    @staticmethod
    def move_branch_head(branch_id: int, new_head_version_id: int) -> None:
        conn = get_connection()
        execute(
            conn,
            "UPDATE branches SET head_version_id = ? WHERE id = ?",
            (new_head_version_id, branch_id),
        )

    @staticmethod
    def delete_version_if_leaf(version_id: int) -> bool:
        """
        仅当该版本没有任何子版本时才删除。
        返回 True 表示已删除，False 表示因存在子节点未删除。
        """
        conn = get_connection()
        # 检查是否有子版本
        rows = query_all(
            conn,
            "SELECT COUNT(1) AS cnt FROM versions WHERE parent_id = ?",
            (version_id,),
        )
        if rows and rows[0]["cnt"] > 0:
            return False
        execute(conn, "DELETE FROM versions WHERE id = ?", (version_id,))
        return True

    @staticmethod
    def update_version_details(
        version_id: int, notes: str | None, metadata_json: str | None
    ) -> None:
        """更新版本的备注与 metadata_json。"""
        conn = get_connection()
        execute(
            conn,
            "UPDATE versions SET notes = ?, metadata_json = ? WHERE id = ?",
            (notes, metadata_json, version_id),
        )

