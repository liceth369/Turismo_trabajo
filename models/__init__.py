"""
models/__init__.py - Inicialización del módulo de modelos.
Expone las clases de modelo para uso externo.
"""

from .usuario import Usuario
from .destino import Destino
from .db import get_db, init_db

__all__ = ['Usuario', 'Destino', 'get_db', 'init_db']
