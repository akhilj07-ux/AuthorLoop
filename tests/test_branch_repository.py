import pytest
from app.core.database import initialise_database
from app.repositories.story_repository import StoryRepository
from app.repositories.scene_repository import SceneRepository
from app.repositories.branch_repository import BranchRepository


@pytest.fixture
def setup(tmp_path):
    path = tmp_path / 'branches.db'
    initialise_database(path)
    stories = StoryRepository(path)
    story = stories.create_story('Mystery', 'Mystery', 'London')['id']
    other = stories.create_story('Other', 'Fantasy', 'Forest')['id']
    scenes = SceneRepository(path)
    for i in range(1, 5):
        scenes.create_scene(story, f'Main {i}', f'Main content {i}')
    return BranchRepository(path), scenes, story, other


def test_create_and_retrieve(setup):
    repo, _, story, other = setup
    branch = repo.create_branch(story, 'Escape', 4)
    assert repo.get_branch(story, branch['id']) == branch
    assert repo.list_branches(story) == [branch]
    assert repo.get_branch(other, branch['id']) is None


def test_invalid_fork(setup):
    repo, _, story, _ = setup
    with pytest.raises(ValueError):
        repo.create_branch(story, 'Invalid', 5)


def test_duplicate_name(setup):
    repo, _, story, _ = setup
    repo.create_branch(story, 'Escape', 4)
    with pytest.raises(ValueError):
        repo.create_branch(story, ' escape ', 4)


def test_cross_story_parent(setup):
    repo, _, story, other = setup
    branch = repo.create_branch(story, 'Escape', 4)
    with pytest.raises(ValueError):
        repo.create_branch(other, 'Invalid', 0, branch['id'])


def test_parallel_paths(setup):
    repo, scenes, story, _ = setup
    a = repo.create_branch(story, 'Escape', 4)['id']
    b = repo.create_branch(story, 'Investigate', 4)['id']
    assert repo.create_scene(story, a, 'Escape', 'Door opens')['scene_number'] == 5
    assert repo.create_scene(story, b, 'Investigate', 'Find map')['scene_number'] == 5
    scenes.create_scene(story, 'Main 5', 'Main continuation')
    assert [s['title'] for s in repo.list_scenes(story, a)] == ['Main 1', 'Main 2', 'Main 3', 'Main 4', 'Escape']
    assert repo.list_scenes(story, b)[-1]['title'] == 'Investigate'
    assert repo.list_scenes(story)[-1]['title'] == 'Main 5'


def test_nested_branch(setup):
    repo, _, story, _ = setup
    a = repo.create_branch(story, 'Escape', 4)['id']
    repo.create_scene(story, a, 'Escape', 'Door opens')
    b = repo.create_branch(story, 'Nested', 5, a)['id']
    repo.create_scene(story, a, 'Parent only', 'Walk away')
    assert repo.create_scene(story, b, 'Child only', 'Return')['scene_number'] == 6
    assert [s['title'] for s in repo.list_scenes(story, b)][-2:] == ['Escape', 'Child only']


def test_earlier_fork(setup):
    repo, _, story, _ = setup
    a = repo.create_branch(story, 'Earlier', 2)['id']
    assert repo.create_scene(story, a, 'Alternative', 'New clue')['scene_number'] == 3
    assert len(repo.list_scenes(story, a)) == 3


def test_zero_fork(setup):
    repo, _, story, _ = setup
    a = repo.create_branch(story, 'Restart', 0)['id']
    assert repo.list_scenes(story, a) == []
    assert repo.create_scene(story, a, 'Opening', 'New opening')['scene_number'] == 1


def test_persistence(setup):
    repo, _, story, _ = setup
    a = repo.create_branch(story, 'Escape', 4)['id']
    repo.create_scene(story, a, 'Escape', 'Door opens')
    initialise_database(repo.database_path)
    assert BranchRepository(repo.database_path).list_scenes(story, a)[-1]['title'] == 'Escape'


def test_cross_story_write(setup):
    repo, _, story, other = setup
    a = repo.create_branch(story, 'Escape', 4)['id']
    with pytest.raises(ValueError):
        repo.create_scene(other, a, 'Invalid', 'Wrong story')
