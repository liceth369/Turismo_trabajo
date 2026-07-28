"""
models/usuario.py - Modelo de datos para la tabla 'usuarios'.
Conecta a MySQL turismo_choco. Implementa Flask-Login (UserMixin).
"""

import re
from flask import current_app
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

from .db import get_db


class Usuario(UserMixin):
    """Modelo de usuario con Flask-Login."""

    def __init__(self, id, nombre, apellido, email, rol,
                 telefono='', bio='', fecha_registro=None):
        self.id = id
        self.nombre = nombre
        self.apellido = apellido
        self.email = email
        self.rol = rol
        self.telefono = telefono
        self.bio = bio
        self.fecha_registro = fecha_registro

    # ── Flask-Login ──
    @staticmethod
    def get_by_id(user_id):
        db = get_db()
        with db.cursor() as cur:
            cur.execute("SELECT * FROM usuarios WHERE id = ?", (user_id,))
            row = cur.fetchone()
        return Usuario._from_row(row) if row else None

    @staticmethod
    def get_by_email(email):
        db = get_db()
        with db.cursor() as cur:
            cur.execute("SELECT * FROM usuarios WHERE email = ?",
                        (email.lower().strip(),))
            row = cur.fetchone()
        return Usuario._from_row(row) if row else None

    @staticmethod
    def authenticate(email, password):
        if not email or not password:
            return None, 'Completa todos los campos.'
        user = Usuario.get_by_email(email)
        if user is None:
            return None, 'Correo o contraseña incorrectos.'
        if not check_password_hash(user._password_hash, password):
            return None, 'Correo o contraseña incorrectos.'
        return user, None

    # ── CRUD ──
    @staticmethod
    def create(nombre, apellido, email, password, rol='usuario'):
        db = get_db()
        with db.cursor() as cur:
            cur.execute(
                "INSERT INTO usuarios (nombre, apellido, email, password, rol) "
                "VALUES (?, ?, ?, ?, ?)",
                (nombre.strip(), apellido.strip(), email.lower().strip(),
                 generate_password_hash(password), rol))
        db.commit()

    def save(self):
        db = get_db()
        with db.cursor() as cur:
            cur.execute(
                "UPDATE usuarios SET nombre=?, apellido=?, email=?, "
                "telefono=?, bio=? WHERE id=?",
                (self.nombre, self.apellido, self.email,
                 self.telefono, self.bio, self.id))
        db.commit()

    def change_password(self, new_password):
        db = get_db()
        with db.cursor() as cur:
            cur.execute(
                "UPDATE usuarios SET password=? WHERE id=?",
                (generate_password_hash(new_password), self.id))
        db.commit()

    def set_role(self, new_rol):
        db = get_db()
        with db.cursor() as cur:
            cur.execute(
                "UPDATE usuarios SET rol=? WHERE id=?",
                (new_rol, self.id))
        db.commit()
        self.rol = new_rol

    def delete(self):
        db = get_db()
        with db.cursor() as cur:
            cur.execute("DELETE FROM usuarios WHERE id=?", (self.id,))
        db.commit()

    # ── Propiedades ──
    @property
    def _password_hash(self):
        db = get_db()
        with db.cursor() as cur:
            cur.execute("SELECT password FROM usuarios WHERE id=?", (self.id,))
            row = cur.fetchone()
        return row['password'] if row else ''

    @property
    def is_admin(self):
        return self.rol == 'administrador'

    # ── Consultas ──
    @staticmethod
    def get_all():
        db = get_db()
        with db.cursor() as cur:
            cur.execute("SELECT * FROM usuarios ORDER BY id DESC")
            rows = cur.fetchall()
        return [Usuario._from_row(r) for r in rows]

    @staticmethod
    def count():
        db = get_db()
        with db.cursor() as cur:
            cur.execute("SELECT COUNT(*) as c FROM usuarios")
            return cur.fetchone()['c']

    @staticmethod
    def email_exists(email, exclude_id=None):
        db = get_db()
        with db.cursor() as cur:
            if exclude_id:
                cur.execute(
                    "SELECT id FROM usuarios WHERE email=? AND id!=?",
                    (email.lower().strip(), exclude_id))
            else:
                cur.execute(
                    "SELECT id FROM usuarios WHERE email=?",
                    (email.lower().strip(),))
            return cur.fetchone() is not None

    @staticmethod
    def _from_row(row):
        if not isinstance(row, dict):
            row = dict(row)
        fecha = row.get('fecha_registro')
        if isinstance(fecha, str):
            from datetime import datetime
            try:
                fecha = datetime.strptime(fecha, '%Y-%m-%d %H:%M:%S')
            except ValueError:
                pass
        return Usuario(
            id=row['id'],
            nombre=row['nombre'],
            apellido=row['apellido'],
            email=row['email'],
            rol=row['rol'],
            telefono=row.get('telefono', '') or '',
            bio=row.get('bio', '') or '',
            fecha_registro=fecha)

    # ── Validaciones ──
    @staticmethod
    def validate_nombre(nombre, field='Nombre'):
        errors = []
        if not nombre or not nombre.strip():
            errors.append(f'{field} es obligatorio.')
        elif len(nombre.strip()) < 2:
            errors.append(f'{field} debe tener al menos 2 caracteres.')
        elif not re.match(r'^[a-zA-ZáéíóúñÁÉÍÓÚÑ\s]+$', nombre.strip()):
            errors.append(f'{field} solo puede contener letras.')
        return errors

    @staticmethod
    def validate_email(email):
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not email or not email.strip():
            return ['El correo es obligatorio.']
        if not re.match(pattern, email.strip()):
            return ['El correo no es válido.']
        return []

    @staticmethod
    def validate_password(password, prefix='Contraseña'):
        errors = []
        if len(password) < 8:
            errors.append(f'{prefix}: mínimo 8 caracteres.')
        if not re.search(r'[A-Z]', password):
            errors.append(f'{prefix}: al menos una mayúscula.')
        if not re.search(r'[a-z]', password):
            errors.append(f'{prefix}: al menos una minúscula.')
        if not re.search(r'[0-9]', password):
            errors.append(f'{prefix}: al menos un número.')
        return errors

    def __repr__(self):
        return f'<Usuario {self.email} ({self.rol})>'
