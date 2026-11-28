# tests/conftest.py
import os
import sys
import types

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:                       # test tidak butuh koneksi nyata; stub jika library belum terpasang
    import supabase  # noqa: F401
except ImportError:
    stub = types.ModuleType('supabase')
    stub.create_client = lambda *a, **k: None
    sys.modules['supabase'] = stub

import pytest
from app import create_app
from tests.fake_db import FakeDB


@pytest.fixture
def db():
    return FakeDB()


@pytest.fixture
def client(db):
    app = create_app(db)
    app.config.update(TESTING=True, SECRET_KEY='test')
    return app.test_client()


@pytest.fixture
def login(client):
    client.post('/login', data={'email': 'admin@nikahkita.id', 'password': 'rahasia'})
    return client
