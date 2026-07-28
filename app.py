"""
app.py - Punto de entrada de la aplicación Flask.
Implementa el patrón Application Factory con:
  - Flask-Login para gestión de sesión
  - Blueprints para modularidad
  - Manejo de errores 404 y 500
  - Inicialización de base de datos

Ejecutar:  python app.py
"""

import os
from flask import Flask, render_template
from flask_login import LoginManager

from config import config_by_name
from models.usuario import Usuario
from models.db import init_db, close_db


def create_app(config_name=None):
    """
    Factory principal de la aplicación Flask.
    Configura, inicializa y retorna la app lista para ejecutar.
    """
    # ── Nombre de configuración por defecto ──
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')

    # ── Crear instancia de Flask ──
    app = Flask(__name__)
    app.config.from_object(config_by_name[config_name])

    # ── Asegurar que existe la carpeta de uploads ──
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    # ── Configurar Flask-Login ──
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Debes iniciar sesión para acceder.'
    login_manager.login_message_category = 'warning'

    @login_manager.user_loader
    def load_user(user_id):
        """Callback de Flask-Login: carga el usuario por su ID."""
        return Usuario.get_by_id(int(user_id))

    # ── Registrar Blueprints ──
    from routes import register_blueprints
    register_blueprints(app)

    # ── Registrar cierre de base de datos ──
    app.teardown_appcontext(close_db)

    # ── Inicializar base de datos ──
    with app.app_context():
        init_db()

    # ── Registrar manejadores de errores ──
    _register_error_handlers(app)

    # ── Cache headers para evitar que el navegador cachee páginas autenticadas ──
    _register_cache_headers(app)

    # ── Context processor global ──
    _register_context_processors(app)

    return app


def _register_error_handlers(app):
    """Registra los manejadores de errores HTTP personalizados."""

    @app.errorhandler(404)
    def pagina_no_encontrada(error):
        """Página personalizada para errores 404 (No encontrado)."""
        return render_template('errors/404.html'), 404

    @app.errorhandler(500)
    def error_servidor(error):
        """Página personalizada para errores 500 (Error interno)."""
        return render_template('errors/500.html'), 500


def _register_cache_headers(app):
    """Evita que el navegador cachee páginas autenticadas."""

    @app.after_request
    def add_cache_headers(resp):
        from flask_login import current_user
        if current_user.is_authenticated:
            resp.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
            resp.headers['Pragma'] = 'no-cache'
            resp.headers['Expires'] = '0'
        return resp


def _register_context_processors(app):
    """Registra procesadores de contexto globales para las plantillas."""

    @app.context_processor
    def inject_globals():
        """Inyecta variables globales en todas las plantillas."""
        MESES = {
            1: 'Enero', 2: 'Febrero', 3: 'Marzo', 4: 'Abril',
            5: 'Mayo', 6: 'Junio', 7: 'Julio', 8: 'Agosto',
            9: 'Septiembre', 10: 'Octubre', 11: 'Noviembre',
            12: 'Diciembre'
        }
        from datetime import datetime
        now = datetime.now()
        return {
            'today': f'{now.day} de {MESES[now.month]} {now.year}',
            'app_name': 'Chocó Turismo',
        }


# ──────────────────────────────────────
#  Punto de ejecución
# ──────────────────────────────────────

app = create_app()

if __name__ == '__main__':
    app.run(debug=True, port=5000)
