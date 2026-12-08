from contextlib import closing
from pathlib import Path

from app.core.database import DATABASE_PATH, get_connection


class BranchRepository:
    """Manage alternative paths; None represents the original main path."""

    def __init__(self, database_path: Path = DATABASE_PATH):
        self.database_path = database_path

    @staticmethod
    def _require_story(connection, story_id):
        if connection.execute('SELECT id FROM stories WHERE id = ?', (story_id,)).fetchone() is None:
            raise ValueError('Story does not exist.')

    @staticmethod
    def _require_branch(connection, story_id, branch_id):
        row = connection.execute('SELECT * FROM branches WHERE story_id = ? AND id = ?', (story_id, branch_id)).fetchone()
        if row is None:
            raise ValueError('Branch does not exist in this story.')
        return dict(row)

    def _history(self, connection, story_id, branch_id):
        # Walk ancestry iteratively, guarding against corrupted cycles.
        ancestry = []
        visited = set()
        while branch_id is not None:
            if branch_id in visited:
                raise ValueError('Circular branch ancestry.')
            visited.add(branch_id)
            branch = self._require_branch(connection, story_id, branch_id)
            ancestry.append(branch)
            branch_id = branch['parent_branch_id']
        history = [dict(row) for row in connection.execute(
            'SELECT * FROM scenes WHERE story_id = ? ORDER BY scene_number', (story_id,))]
        for branch in reversed(ancestry):
            fork = branch['fork_scene_number']
            if fork and not any(scene['scene_number'] == fork for scene in history):
                raise ValueError('Branch fork scene is missing.')
            history = [scene for scene in history if scene['scene_number'] <= fork]
            history.extend(dict(row) for row in connection.execute(
                'SELECT * FROM branch_scenes WHERE story_id = ? AND branch_id = ? ORDER BY scene_number',
                (story_id, branch['id'])))
        return history

    def create_branch(self, story_id: int, name: str, fork_scene_number: int, parent_branch_id: int | None = None) -> dict:
        name = name.strip()
        if not name or name.casefold() == 'main':
            raise ValueError('Choose a non-empty branch name other than Main.')
        if fork_scene_number < 0:
            raise ValueError('Fork scene cannot be negative.')
        with closing(get_connection(self.database_path)) as connection, connection:
            connection.execute('BEGIN IMMEDIATE')
            self._require_story(connection, story_id)
            history = self._history(connection, story_id, parent_branch_id)
            if fork_scene_number and not any(scene['scene_number'] == fork_scene_number for scene in history):
                raise ValueError('Fork scene does not exist in the parent path.')
            if connection.execute('SELECT id FROM branches WHERE story_id = ? AND name = ?', (story_id, name)).fetchone():
                raise ValueError('Branch name already exists.')
            cursor = connection.execute('INSERT INTO branches (story_id, name, parent_branch_id, fork_scene_number) VALUES (?, ?, ?, ?)',
                                        (story_id, name, parent_branch_id, fork_scene_number))
            return self._require_branch(connection, story_id, cursor.lastrowid)

    def list_branches(self, story_id: int) -> list[dict]:
        with closing(get_connection(self.database_path)) as connection:
            self._require_story(connection, story_id)
            return [dict(row) for row in connection.execute('SELECT * FROM branches WHERE story_id = ? ORDER BY id', (story_id,))]

    def get_branch(self, story_id: int, branch_id: int) -> dict | None:
        with closing(get_connection(self.database_path)) as connection:
            row = connection.execute('SELECT * FROM branches WHERE story_id = ? AND id = ?', (story_id, branch_id)).fetchone()
            return dict(row) if row else None

    def list_scenes(self, story_id: int, branch_id: int | None = None) -> list[dict]:
        with closing(get_connection(self.database_path)) as connection, connection:
            connection.execute('BEGIN')
            self._require_story(connection, story_id)
            return self._history(connection, story_id, branch_id)

    def create_scene(self, story_id: int, branch_id: int, title: str, content: str, version: int = 1) -> dict:
        title, content = title.strip(), content.strip()
        if not title or not content or version < 1:
            raise ValueError('Scene requires a title, content and positive version.')
        with closing(get_connection(self.database_path)) as connection, connection:
            connection.execute('BEGIN IMMEDIATE')
            self._require_branch(connection, story_id, branch_id)
            history = self._history(connection, story_id, branch_id)
            number = max((scene['scene_number'] for scene in history), default=0) + 1
            cursor = connection.execute('INSERT INTO branch_scenes (story_id, branch_id, scene_number, title, content, version) VALUES (?, ?, ?, ?, ?, ?)',
                                        (story_id, branch_id, number, title, content, version))
            return dict(connection.execute('SELECT * FROM branch_scenes WHERE id = ?', (cursor.lastrowid,)).fetchone())
