from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from mimetypes import guess_type
from pathlib import Path
from shutil import copy2
from typing import List, Optional

from app.config import RESOURCES_DIR
from app.models.db import get_connection, execute, query_all


@dataclass
class Resource:
    id: int
    project_id: int
    version_id: int
    kind: str
    uri: str
    display_name: str
    mime_type: Optional[str]
    extension: Optional[str]
    size_bytes: Optional[int]
    metadata_json: Optional[str]
    created_at: str


class ResourceService:
    """资源管理：负责将本地文件/URL 等挂载到某个版本下。"""

    @staticmethod
    def list_resources(version_id: int) -> List[Resource]:
        conn = get_connection()
        rows = query_all(
            conn,
            "SELECT * FROM resources WHERE version_id = ? ORDER BY created_at ASC",
            (version_id,),
        )
        return [
            Resource(
                id=row["id"],
                project_id=row["project_id"],
                version_id=row["version_id"],
                kind=row["kind"],
                uri=row["uri"],
                display_name=row["display_name"],
                mime_type=row["mime_type"],
                extension=row["extension"],
                size_bytes=row["size_bytes"],
                metadata_json=row["metadata_json"],
                created_at=row["created_at"],
            )
            for row in rows
        ]

    @staticmethod
    def list_screenshots(version_id: int) -> List[Resource]:
        conn = get_connection()
        rows = query_all(
            conn,
            """
            SELECT * FROM resources
            WHERE version_id = ? AND kind = ?
            ORDER BY created_at ASC
            """,
            (version_id, "screenshot"),
        )
        return [
            Resource(
                id=row["id"],
                project_id=row["project_id"],
                version_id=row["version_id"],
                kind=row["kind"],
                uri=row["uri"],
                display_name=row["display_name"],
                mime_type=row["mime_type"],
                extension=row["extension"],
                size_bytes=row["size_bytes"],
                metadata_json=row["metadata_json"],
                created_at=row["created_at"],
            )
            for row in rows
        ]

    @staticmethod
    def add_file_resource(
        project_id: int,
        version_id: int,
        source_path: Path,
    ) -> Resource:
        """将一个本地文件复制到资源目录并挂载到指定版本。"""
        source_path = source_path.expanduser().resolve()
        ext = source_path.suffix.lstrip(".").lower() or None
        mime_type, _ = guess_type(str(source_path))

        project_dir = RESOURCES_DIR / f"project_{project_id}"
        version_dir = project_dir / f"version_{version_id}"
        version_dir.mkdir(parents=True, exist_ok=True)

        target_path = version_dir / source_path.name
        copy2(source_path, target_path)

        size_bytes = target_path.stat().st_size
        uri = target_path.as_uri()
        display_name = source_path.name

        now = datetime.utcnow().isoformat()
        conn = get_connection()
        cur = execute(
            conn,
            """
            INSERT INTO resources (
                project_id, version_id, kind, uri, display_name,
                mime_type, extension, size_bytes, metadata_json, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                project_id,
                version_id,
                "file",
                uri,
                display_name,
                mime_type,
                ext,
                size_bytes,
                None,
                now,
            ),
        )
        resource_id = cur.lastrowid
        return Resource(
            id=resource_id,
            project_id=project_id,
            version_id=version_id,
            kind="file",
            uri=uri,
            display_name=display_name,
            mime_type=mime_type,
            extension=ext,
            size_bytes=size_bytes,
            metadata_json=None,
            created_at=now,
        )

    @staticmethod
    def add_screenshot_resource(
        project_id: int,
        version_id: int,
        source_path: Path,
    ) -> Resource:
        source_path = source_path.expanduser().resolve()
        ext = source_path.suffix.lstrip(".").lower() or None
        mime_type, _ = guess_type(str(source_path))

        project_dir = RESOURCES_DIR / f"project_{project_id}"
        version_dir = project_dir / f"version_{version_id}"
        version_dir.mkdir(parents=True, exist_ok=True)

        target_path = version_dir / source_path.name
        copy2(source_path, target_path)

        size_bytes = target_path.stat().st_size
        uri = target_path.as_uri()
        display_name = source_path.name

        now = datetime.utcnow().isoformat()
        conn = get_connection()
        cur = execute(
            conn,
            """
            INSERT INTO resources (
                project_id, version_id, kind, uri, display_name,
                mime_type, extension, size_bytes, metadata_json, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                project_id,
                version_id,
                "screenshot",
                uri,
                display_name,
                mime_type,
                ext,
                size_bytes,
                None,
                now,
            ),
        )
        resource_id = cur.lastrowid
        return Resource(
            id=resource_id,
            project_id=project_id,
            version_id=version_id,
            kind="screenshot",
            uri=uri,
            display_name=display_name,
            mime_type=mime_type,
            extension=ext,
            size_bytes=size_bytes,
            metadata_json=None,
            created_at=now,
        )

    @staticmethod
    def add_url_resource(
        project_id: int,
        version_id: int,
        url: str,
        display_name: Optional[str] = None,
    ) -> Resource:
        """将一个 URL 作为资源挂载到指定版本。"""
        display_name = display_name or url
        now = datetime.utcnow().isoformat()
        conn = get_connection()
        cur = execute(
            conn,
            """
            INSERT INTO resources (
                project_id, version_id, kind, uri, display_name,
                mime_type, extension, size_bytes, metadata_json, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                project_id,
                version_id,
                "url",
                url,
                display_name,
                None,
                None,
                None,
                None,
                now,
            ),
        )
        resource_id = cur.lastrowid
        return Resource(
            id=resource_id,
            project_id=project_id,
            version_id=version_id,
            kind="url",
            uri=url,
            display_name=display_name,
            mime_type=None,
            extension=None,
            size_bytes=None,
            metadata_json=None,
            created_at=now,
        )

