import pytest
from app.core.database import initialise_database
from app.repositories.story_repository import StoryRepository
from app.repositories.scene_repository import SceneRepository
from app.repositories.branch_repository import BranchRepository
from app.services.narrative_context_service import NarrativeContextService, BranchNotFoundError
from app.services.narrative_prompt_builder import NarrativePromptBuilder


@pytest.fixture
def setup(tmp_path):
    path = tmp_path / 'context.db'
    initialise_database(path)
    stories = StoryRepository(path)
    story = stories.create_story('Mystery', 'Mystery', 'London')['id']
    other = stories.create_story('Other', 'Fantasy', 'Forest')['id']
    scenes = SceneRepository(path)
    branches = BranchRepository(path)
    scenes.create_scene(story, 'Shared', 'Shared opening')
    a = branches.create_branch(story, 'Escape', 1)['id']
    b = branches.create_branch(story, 'Investigate', 1)['id']
    branches.create_scene(story, a, 'Passage', 'Escape-only clue')
    branches.create_scene(story, b, 'Letters', 'Investigation-only clue')
    scenes.create_scene(story, 'Main', 'Main-only clue')
    return NarrativeContextService(path), branches, story, other, a, b


def test_default_main(setup):
    service, _, story, _, _, _ = setup
    context = service.build_context(story, 'Continue')
    assert context.branch_id is None
    assert [s.title for s in context.approved_scenes] == ['Shared', 'Main']


def test_branch_isolation(setup):
    service, _, story, _, a, b = setup
    for branch, title in [(a, 'Passage'), (b, 'Letters')]:
        context = service.build_context(story, 'Continue', branch_id=branch)
        assert context.branch_id == branch
        assert [s.title for s in context.approved_scenes] == ['Shared', title]


def test_invalid_branch(setup):
    service, _, story, _, _, _ = setup
    with pytest.raises(BranchNotFoundError):
        service.build_context(story, 'Continue', branch_id=999)


def test_cross_story_branch(setup):
    service, _, _, other, a, _ = setup
    with pytest.raises(BranchNotFoundError):
        service.build_context(other, 'Continue', branch_id=a)


def test_nested_history(setup):
    service, repo, story, _, a, _ = setup
    child = repo.create_branch(story, 'Nested', 2, a)['id']
    repo.create_scene(story, a, 'Parent later', 'Not inherited')
    repo.create_scene(story, child, 'Child', 'Child clue')
    context = service.build_context(story, 'Continue', branch_id=child)
    assert [s.title for s in context.approved_scenes] == ['Shared', 'Passage', 'Child']


def test_branch_scene_limit(setup):
    service, repo, story, _, a, _ = setup
    for i in range(11):
        repo.create_scene(story, a, f'Extra {i}', 'Short scene')
    context = service.build_context(story, 'Continue', branch_id=a)
    assert len(context.approved_scenes) == 10
    assert context.omitted_scene_count == 3
    assert context.approved_scenes[0].scene_number == 4


def test_branch_character_budget(setup):
    service, repo, story, _, a, _ = setup
    for i in range(2):
        repo.create_scene(story, a, f'Long {i}', 'x' * 16000)
    context = service.build_context(story, 'Continue', branch_id=a)
    assert len(context.approved_scenes) == 1
    assert context.omitted_scene_count == 3


def test_prompt_isolation(setup):
    service, _, story, _, a, _ = setup
    prompt = NarrativePromptBuilder().build_prompt(service.build_context(story, 'Continue', branch_id=a))
    assert 'Escape-only clue' in prompt
    assert 'Investigation-only clue' not in prompt
    assert 'Main-only clue' not in prompt
    assert 'Shared opening' in prompt
