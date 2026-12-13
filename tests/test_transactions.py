import pytest
from conftest import register_and_login

sample = {'title': 'Lunch', 'amount': 150, 'type': 'expense', 'category': 'Food', 'date': '2026-08-01'}


def create(client, headers, **changes):
    response = client.post('/transactions', json={**sample, **changes}, headers=headers)
    assert response.status_code == 201
    return response.json()


def test_create_transaction(client, headers):
    row = create(client, headers)
    assert row['title'] == 'Lunch'
    assert row['amount'] == 150
    assert row['owner_id'] > 0


def test_get_transactions(client, headers):
    row = create(client, headers)
    other = register_and_login(client, 'bob')
    create(client, other)
    assert client.get('/transactions', headers=headers).json() == [row]


def test_get_specific_transaction(client, headers):
    row = create(client, headers)
    response = client.get(f"/transactions/{row['id']}", headers=headers)
    assert response.status_code == 200
    assert response.json() == row
    assert client.get('/transactions/99999', headers=headers).status_code == 404


def test_update_transaction(client, headers):
    row = create(client, headers)
    updated = {'title': 'Salary', 'amount': 200, 'type': 'income', 'category': 'Work', 'date': '2026-08-02'}
    response = client.put(f"/transactions/{row['id']}", json=updated, headers=headers)
    assert response.status_code == 200
    expected = {**updated, 'id': row['id'], 'owner_id': row['owner_id']}
    assert response.json() == expected
    assert client.get(f"/transactions/{row['id']}", headers=headers).json() == expected


def test_delete_transaction(client, headers):
    row = create(client, headers)
    path = f"/transactions/{row['id']}"
    response = client.delete(path, headers=headers)
    assert response.status_code == 200
    assert response.json()['message']
    assert client.get(path, headers=headers).status_code == 404
    assert client.delete(path, headers=headers).status_code == 404


def test_filter(client, headers):
    row = create(client, headers)
    create(client, headers, amount=50)
    create(client, headers, amount=600)
    create(client, headers, type='income')
    create(client, headers, category='Travel')
    other = register_and_login(client, 'bob')
    create(client, other)
    response = client.get('/transactions/filter', params={
        'type': 'expense', 'category': 'Food', 'minimum_amount': 100, 'maximum_amount': 500
    }, headers=headers)
    assert response.status_code == 200
    assert response.json() == [row]
    assert client.get('/transactions/filter?minimum_amount=500&maximum_amount=100', headers=headers).status_code == 422


def test_other_users_transaction(client, headers):
    row = create(client, headers)
    other = register_and_login(client, 'bob')
    path = f"/transactions/{row['id']}"
    assert client.get(path, headers=other).status_code == 404
    assert client.put(path, json=sample, headers=other).status_code == 404
    assert client.delete(path, headers=other).status_code == 404
    assert client.get(path, headers=headers).status_code == 200


@pytest.mark.parametrize('changes', [{'amount': 0}, {'amount': -10}, {'type': 'other'}, {'owner_id': 2}])
def test_invalid_transaction(client, headers, changes):
    response = client.post('/transactions', json={**sample, **changes}, headers=headers)
    assert response.status_code == 422
    row = create(client, headers)
    assert client.put(f"/transactions/{row['id']}", json={**sample, **changes}, headers=headers).status_code == 422


def test_authentication_required(client):
    for method, path in [('GET', '/transactions'), ('GET', '/transactions/filter'), ('GET', '/transactions/1'), ('POST', '/transactions'), ('PUT', '/transactions/1'), ('DELETE', '/transactions/1')]:
        kwargs = {'json': sample} if method in ('POST', 'PUT') else {}
        assert client.request(method, path, **kwargs).status_code == 401
    assert client.get('/transactions', headers={'Authorization': 'Bearer invalid'}).status_code == 401
