from models import User
from security import verify_password


def test_register_and_login(client):
    data = {'username': 'student', 'email': 'student@example.com', 'password': 'sample-password'}
    response = client.post('/auth/register', json=data)
    assert response.status_code == 201
    assert set(response.json()) == {'id', 'username', 'email'}
    with client.app.state.session_factory() as db:
        user = db.get(User, response.json()['id'])
        assert user.hashed_password != data['password']
        assert verify_password(data['password'], user.hashed_password)
    assert client.post('/auth/register', json=data).status_code == 409
    assert client.post('/auth/login', data={'username': 'student', 'password': 'wrong-password'}).status_code == 401
    response = client.post('/auth/login', data={'username': 'student', 'password': data['password']})
    assert response.status_code == 200
    assert response.json()['token_type'] == 'bearer'
    assert client.get('/transactions', headers={'Authorization': 'Bearer ' + response.json()['access_token']}).status_code == 200


def test_invalid_registration(client):
    response = client.post('/auth/register', json={'username': 'student', 'email': 'invalid', 'password': '123'})
    assert response.status_code == 422
