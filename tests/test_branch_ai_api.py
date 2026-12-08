from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.models.ai_response import AIResponse
from app.services.gemini_service import GeminiService


@pytest.fixture
def setup(tmp_path, monkeypatch):
    ai = Mock(spec=GeminiService)
    monkeypatch.setattr('app.services.narrative_generation_service.GeminiService', lambda: ai)
    monkeypatch.setattr('app.services.ai_consistency_service.GeminiService', lambda: ai)
    with TestClient(create_app(tmp_path / 'test.db')) as client:
        def story(title):
            return client.post('/stories', json={'title': title, 'genre': 'Mystery', 'setting': 'London'}).json()['story']['id']
        sid = story('First')
        other = story('Second')
        def scene(url, marker):
            assert client.post(url, json={'title': marker, 'content': marker}).status_code == 201
        base = f'/stories/{sid}'
        scene(base + '/scenes', 'SHARED_MARKER')
        def branch(story_id, name, fork):
            response = client.post(f'/stories/{story_id}/branches', json={'name': name, 'fork_scene_number': fork})
            assert response.status_code == 201
            return response.json()['id']
        escape = branch(sid, 'Escape', 1)
        investigation = branch(sid, 'Investigation', 1)
        foreign = branch(other, 'Foreign', 0)
        scene(base + '/scenes', 'MAIN_MARKER')
        scene(base + f'/branches/{escape}/scenes', 'ESCAPE_MARKER')
        scene(base + f'/branches/{investigation}/scenes', 'INVESTIGATION_MARKER')
        yield client, ai, base, {'main': None, 'escape': escape, 'investigation': investigation, 'foreign': foreign, 'missing': 999999}


def request(client, base, operation, branch_id):
    if operation == 'memory':
        return client.get(base + '/memory', params={} if branch_id is None else {'branch_id': branch_id})
    bodies = {
        'generate': {'author_instructions': 'Continue'},
        'revise': {'original_content': 'Draft text', 'author_feedback': 'Improve suspense'},
        'assess': {'narrative': 'Draft text'},
    }
    body = bodies[operation]
    if branch_id is not None:
        body['branch_id'] = branch_id
    return client.post(base + '/' + operation, json=body)


@pytest.mark.parametrize('operation', ['generate', 'revise', 'assess', 'memory'])
@pytest.mark.parametrize('path', ['main', 'escape', 'investigation'])
def test_selected_path(setup, operation, path):
    client, ai, base, ids = setup
    ai.generate.return_value = AIResponse(provider='gemini', model='test', duration_seconds=0.1, content='{"issues": []}' if operation == 'assess' else 'Draft text')
    response = request(client, base, operation, ids[path])
    assert response.status_code == 200, response.text
    if operation == 'memory':
        assert response.json()['branch_id'] == ids[path]
        assert response.json()['total_scenes'] == 2
        assert response.json()['included_scenes'][-1]['title'] == path.upper() + '_MARKER'
        ai.generate.assert_not_called()
    else:
        ai.generate.assert_called_once()
        prompt = ai.generate.call_args.args[0]
        assert 'SHARED_MARKER' in prompt
        for candidate in ['main', 'escape', 'investigation']:
            assert (candidate.upper() + '_MARKER' in prompt) == (candidate == path)


@pytest.mark.parametrize('operation', ['generate', 'revise', 'assess', 'memory'])
@pytest.mark.parametrize('path', ['foreign', 'missing', 'zero'])
def test_invalid_path(setup, operation, path):
    client, ai, base, ids = setup
    response = request(client, base, operation, 0 if path == 'zero' else ids[path])
    assert response.status_code == (422 if path == 'zero' else 404), response.text
    ai.generate.assert_not_called()
