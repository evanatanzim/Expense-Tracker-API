import secrets
import pytest
from fastapi.testclient import TestClient
from main import create_app


@pytest.fixture
def client(tmp_path):
    app = create_app(f'sqlite:///{tmp_path / "test.db"}', secrets.token_hex(32))
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def headers(client):
    return register_and_login(client, 'alice')


def register_and_login(client, username):
    password = 'example-password-123'
    response = client.post('/auth/register', json={
        'username': username, 'email': f'{username}@example.com', 'password': password
    })
    assert response.status_code == 201
    assert 'hashed_password' not in response.json()
    response = client.post('/auth/login', data={'username': username, 'password': password})
    assert response.status_code == 200
    return {'Authorization': 'Bearer ' + response.json()['access_token']}
