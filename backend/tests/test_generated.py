import uuid
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient

from app.main import app

BASE = '/api/product'


@pytest.fixture(scope='module')
def client():
    with TestClient(app) as test_client:
        yield test_client


def _payload(**overrides):
    data = {
        'product_name': f'Laptop {uuid.uuid4().hex[:8]}',
        'price': '1299.9900',
        'stock': 15,
        'active': True,
    }
    data.update(overrides)
    return data


def test_crud_roundtrip(client):
    created_id = None
    try:
        payload = _payload(product_name='  Desktop PC  ')
        response = client.post(BASE, json=payload)
        assert response.status_code == 201, response.text
        created = response.json()
        created_id = created['id']
        assert isinstance(created_id, int)
        assert created['product_name'] == 'Desktop PC'
        assert Decimal(str(created['price'])) == Decimal('1299.99')
        assert created['stock'] == 15
        assert created['active'] is True

        response = client.get(f'{BASE}/{created_id}')
        assert response.status_code == 200
        assert response.json()['id'] == created_id

        response = client.get(BASE)
        assert response.status_code == 200
        assert any(item['id'] == created_id for item in response.json())

        update = _payload(product_name='Gaming PC', price='2500.5000', stock=3, active=False)
        response = client.put(f'{BASE}/{created_id}', json=update)
        assert response.status_code == 200, response.text
        updated = response.json()
        assert updated['id'] == created_id
        assert updated['product_name'] == 'Gaming PC'
        assert Decimal(str(updated['price'])) == Decimal('2500.5')
        assert updated['stock'] == 3
        assert updated['active'] is False

        response = client.delete(f'{BASE}/{created_id}')
        assert response.status_code == 204
        assert response.content == b''

        response = client.get(f'{BASE}/{created_id}')
        assert response.status_code == 404
        created_id = None
    finally:
        if created_id is not None:
            client.delete(f'{BASE}/{created_id}')


def test_not_found(client):
    missing = 2147483000
    assert client.get(f'{BASE}/{missing}').status_code == 404
    assert client.put(f'{BASE}/{missing}', json=_payload()).status_code == 404
    assert client.delete(f'{BASE}/{missing}').status_code == 404


@pytest.mark.parametrize(
    'payload',
    [
        {k: v for k, v in _payload().items() if k != 'active'},
        _payload(active=None),
        _payload(product_name='   '),
        _payload(product_name='x' * 256),
        _payload(price='1.12345'),
        _payload(price='123456789012345.0000'),
        _payload(stock=2147483648),
        _payload(extra_field='nope'),
    ],
)
def test_validation_errors(client, payload):
    response = client.post(BASE, json=payload)
    assert response.status_code == 422


def test_put_requires_full_payload(client):
    created_id = None
    try:
        response = client.post(BASE, json=_payload())
        assert response.status_code == 201
        created_id = response.json()['id']
        response = client.put(f'{BASE}/{created_id}', json={'stock': 1})
        assert response.status_code == 422
    finally:
        if created_id is not None:
            client.delete(f'{BASE}/{created_id}')
