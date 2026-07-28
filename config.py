"""
config.py - Configuración de la aplicación Flask.
Conexión a MySQL: turismo_choco
"""

import os

basedir = os.path.abspath(os.path.dirname(__file__))


class Config:
    """Configuración base."""

    SECRET_KEY = os.environ.get('SECRET_KEY', 'choco-turismo-secret-key-2026')

    # MySQL
    MYSQL_HOST = os.environ.get('MYSQL_HOST', 'localhost')
    MYSQL_USER = os.environ.get('MYSQL_USER', 'root')
    MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD', '')
    MYSQL_DB = os.environ.get('MYSQL_DB', 'turismo_choco')
    MYSQL_PORT = int(os.environ.get('MYSQL_PORT', 3306))
    MYSQL_CHARSET = 'utf8mb4'

    # Carpeta de subidas
    UPLOAD_FOLDER = os.path.join(basedir, 'uploads')
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024

    # Sesiones
    SESSION_COOKIE_SECURE = False
    SESSION_COOKIE_HTTPONLY = True
    PERMANENT_SESSION_LIFETIME = 1800


class DevelopmentConfig(Config):
    DEBUG = True
    DB_TYPE = 'sqlite'
    SQLITE_DB = os.path.join(basedir, 'turismo_dev.db')


class ProductionConfig(Config):
    DEBUG = False
    SESSION_COOKIE_SECURE = True


class TestingConfig(Config):
    TESTING = True
    DB_TYPE = 'sqlite'
    SQLITE_DB = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'test_turismo.db')


config_by_name = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
}
