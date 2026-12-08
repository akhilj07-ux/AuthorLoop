
import sqlite3
from pathlib import Path
from contextlib import closing


# Locate the project root
BASE_DIR = Path(__file__).resolve().parents[2]

# Database file location
DATABASE_PATH = BASE_DIR / "authorloop.db"


def get_connection(database_path: Path = DATABASE_PATH,) -> sqlite3.Connection:
    """Create and return a database connection."""

    connection = sqlite3.connect(database_path)

    connection.row_factory = sqlite3.Row

    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def initialise_database(database_path: Path = DATABASE_PATH,) -> None:
    """Create the required database tables."""

    with closing( get_connection(database_path)) as connection:

        with connection:

            # Stories table
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS stories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL UNIQUE,
                    genre TEXT NOT NULL,
                    setting TEXT NOT NULL,
                    created_at TEXT NOT NULL
                        DEFAULT CURRENT_TIMESTAMP
                )
                """
            )

            # Characters table
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS characters (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    story_id INTEGER NOT NULL,
                    name TEXT NOT NULL,
                    occupation TEXT NOT NULL,
                    personality TEXT NOT NULL,
                    background TEXT NOT NULL,
                    motivation TEXT NOT NULL,
                    secret TEXT NOT NULL,
                    created_at TEXT NOT NULL
                        DEFAULT CURRENT_TIMESTAMP,

                    FOREIGN KEY (story_id)
                        REFERENCES stories(id)
                        ON DELETE CASCADE,

                    UNIQUE (story_id, name)
                )
                """
            )



            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS scenes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,

                    story_id INTEGER NOT NULL,

                    scene_number INTEGER NOT NULL
                        CHECK (scene_number > 0),

                    title TEXT NOT NULL
                        CHECK (length(trim(title)) > 0),

                    content TEXT NOT NULL
                        CHECK (length(trim(content)) > 0),

                    version INTEGER NOT NULL DEFAULT 1
                        CHECK (version > 0),

                    created_at TEXT NOT NULL
                        DEFAULT CURRENT_TIMESTAMP,

                    FOREIGN KEY (story_id)
                        REFERENCES stories(id)
                        ON DELETE CASCADE,

                    UNIQUE (story_id, scene_number)
                )
                """
            )

            # Alternative branches. NULL parent means the original main path.
            connection.execute("""
                CREATE TABLE IF NOT EXISTS branches (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    story_id INTEGER NOT NULL REFERENCES stories(id) ON DELETE CASCADE,
                    name TEXT NOT NULL COLLATE NOCASE CHECK(length(trim(name)) > 0 AND lower(trim(name)) <> 'main'),
                    parent_branch_id INTEGER,
                    fork_scene_number INTEGER NOT NULL CHECK(fork_scene_number >= 0),
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(story_id, name),
                    UNIQUE(story_id, id),
                    CHECK(parent_branch_id IS NULL OR parent_branch_id <> id),
                    FOREIGN KEY(story_id, parent_branch_id)
                        REFERENCES branches(story_id, id) ON DELETE CASCADE
                )
            """)
            connection.execute("""
                CREATE TABLE IF NOT EXISTS branch_scenes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    story_id INTEGER NOT NULL,
                    branch_id INTEGER NOT NULL,
                    scene_number INTEGER NOT NULL CHECK(scene_number > 0),
                    title TEXT NOT NULL CHECK(length(trim(title)) > 0),
                    content TEXT NOT NULL CHECK(length(trim(content)) > 0),
                    version INTEGER NOT NULL DEFAULT 1 CHECK(version > 0),
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(branch_id, scene_number),
                    FOREIGN KEY(story_id, branch_id)
                        REFERENCES branches(story_id, id) ON DELETE CASCADE
                )
            """)
