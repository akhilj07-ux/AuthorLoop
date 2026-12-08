
from pathlib import Path
from contextlib import closing

from app.core.database import (DATABASE_PATH,get_connection,)


class StoryRepository:
    """Manage story storage and retrieval."""

    def __init__(self, database_path: Path = DATABASE_PATH,):
        self.database_path = database_path

    def create_story(self, title: str, genre: str, setting: str,) -> dict:
        """Insert a new story into the database."""

        with closing(get_connection(self.database_path)) as connection:

            with connection:
                cursor = connection.execute(
                    """
                    INSERT INTO stories (
                        title,
                        genre,
                        setting
                    )
                    VALUES (?, ?, ?)
                    """,
                    (title, genre, setting),
                )

                story_id = cursor.lastrowid

                row = connection.execute(
                    """
                    SELECT
                        id,
                        title,
                        genre,
                        setting,
                        created_at
                    FROM stories
                    WHERE id = ?
                    """,
                    (story_id,),
                ).fetchone()

                return dict(row)

    def get_story(self, title: str,) -> dict | None:
        """Retrieve a story by its title."""

        with closing(
            get_connection(self.database_path)
        ) as connection:

            row = connection.execute(
                """
                SELECT
                    id,
                    title,
                    genre,
                    setting,
                    created_at
                FROM stories
                WHERE title = ?
                """,
                (title,),
            ).fetchone()

            if row is None:
                return None

            return dict(row)

    def list_stories(self) -> list[dict]:
        """Retrieve all stored stories."""

        with closing(get_connection(self.database_path)) as connection:

            rows = connection.execute(
                """
                SELECT
                    id,
                    title,
                    genre,
                    setting,
                    created_at
                FROM stories
                ORDER BY id DESC
                """
            ).fetchall()

            return [dict(row) for row in rows]

    def get_story_by_id(self, story_id: int,) -> dict | None:
        """Retrieve a story using its numerical ID."""

        with closing(get_connection(self.database_path)) as connection:

            row = connection.execute(
                """
                SELECT
                    id,
                    title,
                    genre,
                    setting,
                    created_at
                FROM stories
                WHERE id = ?
                """,
                (story_id,),
            ).fetchone()

            if row is None:
                return None

            return dict(row)
