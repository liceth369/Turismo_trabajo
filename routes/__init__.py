"""
routes/__init__.py - Inicialización del módulo de rutas.
Registra los Blueprints en la aplicación.
"""


def register_blueprints(app):
    """
    Registra todos los Blueprints en la aplicación Flask.
    Separados por módulos: auth, main, admin.
    """
    from .auth import auth_bp
    from .main import main_bp
    from .admin import admin_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(admin_bp)
