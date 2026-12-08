
import sqlite3

from pathlib import Path
from contextlib import closing

from app.core.database import (
    DATABASE_PATH,
    get_connection,
)


class SceneRepository:

    def __init__(
        self,
        database_path: Path = DATABASE_PATH,
    ):
        self.database_path = database_path

    def create_scene(
        self,
        story_id: int,
        title: str,
        content: str,
        version: int = 1,
    ) -> dict:

        title = title.strip()
        content = content.strip()

        if not title:
            raise ValueError("Scene title cannot be empty.")

        if not content:
            raise ValueError("Scene content cannot be empty.")

        if version < 1:
            raise ValueError("Version must be greater than zero.")

        with closing(
            get_connection(self.database_path)
        ) as connection:

            with connection:

                connection.execute("BEGIN IMMEDIATE")

                story = connection.execute(
                    """
                    SELECT id
                    FROM stories
                    WHERE id = ?
                    """,
                    (story_id,),
                ).fetchone()

                if story is None:
                    raise ValueError("Story does not exist.")

                next_scene_number = connection.execute(
                    """
                    SELECT COALESCE(MAX(scene_number), 0) + 1
                    FROM scenes
                    WHERE story_id = ?
                    """,
                    (story_id,),
                ).fetchone()[0]

                cursor = connection.execute(
                    """
                    INSERT INTO scenes (
                        story_id,
                        scene_number,
                        title,
                        content,
                        version
                    )
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        story_id,
                        next_scene_number,
                        title,
                        content,
                        version,
                    ),
                )

                scene = connection.execute(
                    """
                    SELECT *
                    FROM scenes
                    WHERE id = ?
                    """,
                    (cursor.lastrowid,),
                ).fetchone()

                return dict(scene)

    def list_scenes(
        self,
        story_id: int,
    ) -> list[dict]:

        with closing(
            get_connection(self.database_path)
        ) as connection:

            scenes = connection.execute(
                """
                SELECT *
                FROM scenes
                WHERE story_id = ?
                ORDER BY scene_number ASC
                """,
                (story_id,),
            ).fetchall()

            return [dict(scene) for scene in scenes]

    def get_scene(
        self,
        story_id: int,
        scene_id: int,
    ) -> dict | None:

        with closing(
            get_connection(self.database_path)
        ) as connection:

            scene = connection.execute(
                """
                SELECT *
                FROM scenes
                WHERE story_id = ?
                  AND id = ?
                """,
                (
                    story_id,
                    scene_id,
                ),
            ).fetchone()

            return dict(scene) if scene else None
