"""
routes/auth.py - Rutas de autenticación.
Maneja: registro, inicio de sesión, cierre de sesión.
Utiliza Flask-Login para gestión de sesión.
"""

from flask import (
    Blueprint, render_template, request,
    redirect, url_for, flash, session
)
from flask_login import login_user, logout_user, login_required, current_user

from models.usuario import Usuario

# Blueprint de autenticación
auth_bp = Blueprint('auth', __name__)


# ──────────────────────────────────────
#  Registro
# ──────────────────────────────────────

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """Muestra el formulario de registro y procesa la creación de cuenta."""
    # Si ya inició sesión, redirigir al panel
    if current_user.is_authenticated:
        return redirect(url_for('admin.admin_panel') if current_user.is_admin
                        else url_for('main.panel'))

    if request.method == 'POST':
        nombre = request.form.get('nombre', '').strip()
        apellido = request.form.get('apellido', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        password2 = request.form.get('password2', '')

        # ── Validaciones ──
        errors = []
        errors.extend(Usuario.validate_nombre(nombre, 'Nombre'))
        errors.extend(Usuario.validate_nombre(apellido, 'Apellido'))
        errors.extend(Usuario.validate_email(email))

        if not errors and Usuario.email_exists(email):
            errors.append('Este correo ya está registrado.')

        if not password:
            errors.append('La contraseña es obligatoria.')
        else:
            errors.extend(Usuario.validate_password(password))

        if password != password2:
            errors.append('Las contraseñas no coinciden.')

        # ── Errores ──
        if errors:
            for e in errors:
                flash({'type': 'error', 'message': e})
            return render_template('register.html',
                                   nombre=nombre, apellido=apellido,
                                   email=email)

        # ── Crear usuario ──
        Usuario.create(nombre, apellido, email, password)
        flash({'type': 'success',
               'message': f'¡Cuenta creada! Bienvenido(a), {nombre}.'})
        return redirect(url_for('auth.login'))

    return render_template('register.html')


# ──────────────────────────────────────
#  Inicio de sesión
# ──────────────────────────────────────

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Muestra el formulario de login y procesa la autenticación."""
    if current_user.is_authenticated:
        return redirect(url_for('admin.admin_panel') if current_user.is_admin
                        else url_for('main.panel'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        remember = request.form.get('remember') == 'on'

        user, error = Usuario.authenticate(email, password)

        if error:
            flash({'type': 'error', 'message': error})
            return render_template('login.html', email=email)

        # ── Iniciar sesión con Flask-Login ──
        login_user(user, remember=remember)
        flash({'type': 'success',
               'message': '¡Bienvenido de nuevo, ' + user.nombre + '!'})
        return redirect(url_for('admin.admin_panel') if user.is_admin
                        else url_for('main.panel'))

    return render_template('login.html')


# ──────────────────────────────────────
#  Cierre de sesión
# ──────────────────────────────────────

@auth_bp.route('/logout')
@login_required
def logout():
    """Cierra la sesión del usuario actual."""
    nombre = current_user.nombre
    logout_user()
    session.clear()
    flash({'type': 'success',
           'message': 'Has cerrado sesión correctamente.'})
    resp = redirect(url_for('main.index'))
    resp.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    resp.headers['Pragma'] = 'no-cache'
    resp.headers['Expires'] = '0'
    return resp
