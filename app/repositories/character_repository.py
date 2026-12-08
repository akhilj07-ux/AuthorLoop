
from pathlib    import Path
from contextlib import closing

from app.core.database import (DATABASE_PATH,get_connection,)

from app.models.character import Character


class CharacterRepository:
    """Manage character storage and retrieval."""

    def __init__(self,database_path: Path = DATABASE_PATH,):
        self.database_path = database_path

    def create_character(self, story_id: int, character: Character,) -> dict:
        """Create a character within a story."""

        with closing(get_connection(self.database_path)) as connection:

            with connection:

                cursor = connection.execute(
                    """
                    INSERT INTO characters (
                        story_id,
                        name,
                        occupation,
                        personality,
                        background,
                        motivation,
                        secret
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        story_id,
                        character.name,
                        character.occupation,
                        character.personality,
                        character.background,
                        character.motivation,
                        character.secret,
                    ),
                )

                character_id = cursor.lastrowid

                row = connection.execute(
                    """
                    SELECT *
                    FROM characters
                    WHERE id = ?
                    """,
                    (character_id,),
                ).fetchone()

                return dict(row)

    def get_character(
        self,
        story_id: int,
        character_id: int,
    ) -> dict | None:
        """Retrieve a character within a story."""

        with closing(
            get_connection(self.database_path)
        ) as connection:

            row = connection.execute(
                """
                SELECT *
                FROM characters
                WHERE story_id = ?
                    AND id = ?
                """,
                (story_id, character_id),
            ).fetchone()

            if row is None:
                return None

            return dict(row)

    def list_characters(
        self,
        story_id: int,
    ) -> list[dict]:
        """Retrieve all characters within a story."""

        with closing(
            get_connection(self.database_path)
        ) as connection:

            rows = connection.execute(
                """
                SELECT *
                FROM characters
                WHERE story_id = ?
                ORDER BY id ASC
                """,
                (story_id,),
            ).fetchall()

            return [dict(row) for row in rows]
