"""Configuración de pytest con SQLite para pruebas."""

import sys
import os
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@pytest.fixture
def app():
    os.environ['FLASK_ENV'] = 'testing'

    from app import create_app

    db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'test_turismo.db')
    if os.path.exists(db_path):
        os.remove(db_path)

    app = create_app('testing')
    app.config.update({
        'TESTING': True,
        'WTF_CSRF_ENABLED': False,
        'SERVER_NAME': 'localhost',
    })

    with app.app_context():
        yield app


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def mock_usuario_row():
    return {
        'id': 1,
        'nombre': 'Test',
        'apellido': 'User',
        'email': 'test@example.com',
        'rol': 'usuario',
        'telefono': '123456789',
        'bio': 'Test bio',
    }


@pytest.fixture
def mock_admin_row():
    return {
        'id': 2,
        'nombre': 'Admin',
        'apellido': 'Chocó',
        'email': 'admin@choco.com',
        'rol': 'administrador',
    }
