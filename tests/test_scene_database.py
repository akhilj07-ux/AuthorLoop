
import sqlite3
from contextlib import closing

import pytest

from app.core.database import (
    get_connection,
    initialise_database,
)


@pytest.fixture
def scene_database(tmp_path):
    database_path = tmp_path / "test_scenes.db"

    initialise_database(database_path)

    with closing(get_connection(database_path)) as connection:
        with connection:
            connection.execute(
                """
                INSERT INTO stories (title, genre, setting)
                VALUES (?, ?, ?)
                """,
                (
                    "The Hidden Letter",
                    "Mystery",
                    "Victorian London",
                ),
            )

    return database_path


def insert_scene(
    connection,
    story_id=1,
    scene_number=1,
    title="The Midnight Letter",
    content="Alex discovered a mysterious envelope.",
    version=1,
):
    return connection.execute(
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
            scene_number,
            title,
            content,
            version,
        ),
    )


def test_scenes_table_exists(scene_database):
    with closing(get_connection(scene_database)) as connection:
        table = connection.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
              AND name = 'scenes'
            """
        ).fetchone()

        assert table is not None


def test_insert_scene(scene_database):
    with closing(get_connection(scene_database)) as connection:
        with connection:
            insert_scene(connection)

        scene = connection.execute(
            "SELECT * FROM scenes"
        ).fetchone()

        assert scene["story_id"] == 1
        assert scene["scene_number"] == 1
        assert scene["title"] == "The Midnight Letter"
        assert scene["version"] == 1
        assert scene["created_at"] is not None


def test_duplicate_scene_number_rejected(scene_database):
    with closing(get_connection(scene_database)) as connection:
        with connection:
            insert_scene(connection)

        with pytest.raises(sqlite3.IntegrityError):
            with connection:
                insert_scene(connection)


def test_invalid_story_rejected(scene_database):
    with closing(get_connection(scene_database)) as connection:
        with pytest.raises(sqlite3.IntegrityError):
            with connection:
                insert_scene(connection, story_id=999)


def test_invalid_scene_number_rejected(scene_database):
    with closing(get_connection(scene_database)) as connection:
        with pytest.raises(sqlite3.IntegrityError):
            with connection:
                insert_scene(connection, scene_number=0)


def test_invalid_version_rejected(scene_database):
    with closing(get_connection(scene_database)) as connection:
        with pytest.raises(sqlite3.IntegrityError):
            with connection:
                insert_scene(connection, version=0)


def test_empty_content_rejected(scene_database):
    with closing(get_connection(scene_database)) as connection:
        with pytest.raises(sqlite3.IntegrityError):
            with connection:
                insert_scene(connection, content="   ")


def test_scene_persistence(scene_database):
    with closing(get_connection(scene_database)) as connection:
        with connection:
            insert_scene(connection)

    initialise_database(scene_database)

    with closing(get_connection(scene_database)) as connection:
        scene = connection.execute(
            "SELECT * FROM scenes"
        ).fetchone()

        assert scene is not None
        assert scene["title"] == "The Midnight Letter"


def test_story_deletion_removes_scenes(scene_database):
    with closing(get_connection(scene_database)) as connection:
        with connection:
            insert_scene(connection)

        with connection:
            connection.execute(
                "DELETE FROM stories WHERE id = ?",
                (1,),
            )

        count = connection.execute(
            "SELECT COUNT(*) FROM scenes"
        ).fetchone()[0]

        assert count == 0
