import sqlite3
from contextlib import closing
import pytest
from app.core.database import get_connection, initialise_database


@pytest.fixture
def db(tmp_path):
    path = tmp_path / 'branches.db'
    initialise_database(path)
    with closing(get_connection(path)) as conn, conn:
        conn.execute("INSERT INTO stories(title,genre,setting) VALUES ('A','Mystery','London'),('B','Fantasy','Forest')")
        conn.execute("INSERT INTO scenes(story_id,scene_number,title,content) VALUES (1,1,'Start','A key.')")
    return path


def branch(conn, name='Escape', story=1, parent=None):
    return conn.execute('INSERT INTO branches(story_id,name,parent_branch_id,fork_scene_number) VALUES (?,?,?,1)', (story,name,parent)).lastrowid


def scene(conn, branch_id, story=1):
    conn.execute("INSERT INTO branch_scenes(story_id,branch_id,scene_number,title,content) VALUES (?,?,2,'Next','A door.')", (story,branch_id))


def test_parallel_scenes(db):
    with closing(get_connection(db)) as conn, conn:
        scene(conn, branch(conn))
        scene(conn, branch(conn,'Investigate'))
        assert conn.execute('SELECT count(*) FROM branch_scenes').fetchone()[0] == 2


def test_duplicate_branch_name(db):
    with closing(get_connection(db)) as conn, conn:
        branch(conn)
        with pytest.raises(sqlite3.IntegrityError):
            branch(conn,'escape')


def test_cross_story_parent(db):
    with closing(get_connection(db)) as conn, conn:
        parent = branch(conn)
        with pytest.raises(sqlite3.IntegrityError):
            branch(conn,'Child',2,parent)


def test_cross_story_scene(db):
    with closing(get_connection(db)) as conn, conn:
        with pytest.raises(sqlite3.IntegrityError):
            scene(conn,branch(conn),2)


def test_duplicate_branch_scene(db):
    with closing(get_connection(db)) as conn, conn:
        b = branch(conn)
        scene(conn,b)
        with pytest.raises(sqlite3.IntegrityError):
            scene(conn,b)


def test_restart_preserves_data(db):
    with closing(get_connection(db)) as conn, conn:
        scene(conn,branch(conn))
    initialise_database(db)
    with closing(get_connection(db)) as conn:
        assert conn.execute('SELECT content FROM scenes').fetchone()[0] == 'A key.'
        assert conn.execute('SELECT count(*) FROM branch_scenes').fetchone()[0] == 1


def test_story_delete_cascades(db):
    with closing(get_connection(db)) as conn, conn:
        parent = branch(conn)
        scene(conn,branch(conn,'Child',parent=parent))
        conn.execute('DELETE FROM stories WHERE id=1')
        assert conn.execute('SELECT count(*) FROM branches').fetchone()[0] == 0
        assert conn.execute('SELECT count(*) FROM branch_scenes').fetchone()[0] == 0
