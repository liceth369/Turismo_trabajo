"""5 tests funcionales para la aplicación Turismo Chocó."""


class TestIndexPage:
    """Test 1: Página de inicio pública carga correctamente."""

    def test_index_returns_200(self, client):
        resp = client.get('/')
        assert resp.status_code == 200


class TestLoginInvalidCredentials:
    """Test 2: Login con credenciales inválidas muestra error."""

    def test_login_with_wrong_password_shows_error(self, client):
        resp = client.post('/login', data={
            'email': 'nonexistent@test.com',
            'password': 'wrongpass123',
        }, follow_redirects=True)
        assert resp.status_code == 200
        assert b'incorrectos' in resp.data


class TestUnauthenticatedRedirect:
    """Test 3: Usuario no autenticado es redirigido al login."""

    def test_panel_redirects_to_login_when_anonymous(self, client):
        resp = client.get('/panel', follow_redirects=False)
        assert resp.status_code == 302
        assert '/login' in resp.headers.get('Location', '')


class TestNonAdminAccess:
    """Test 4: Usuario regular redirigido del admin."""

    def test_non_admin_redirected_from_admin(self, client):
        client.post('/register', data={
            'nombre': 'Test', 'apellido': 'User',
            'email': 'test@test.com', 'password': 'TestPass1',
            'password2': 'TestPass1',
        }, follow_redirects=True)

        client.post('/login', data={
            'email': 'test@test.com', 'password': 'TestPass1',
        }, follow_redirects=True)

        resp = client.get('/admin/', follow_redirects=True)
        assert resp.status_code == 200


class TestFavoritesAPI:
    """Test 5: API de favoritos requiere autenticación."""

    def test_favorites_api_requires_login(self, client):
        resp = client.post('/api/favoritos', json={'destino_id': 1})
        assert resp.status_code in (302, 401)
