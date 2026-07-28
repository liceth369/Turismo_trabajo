"""
routes/main.py - Rutas públicas y panel de usuario.
Maneja: página de inicio, panel de exploración,
favoritos (API) y perfil de usuario.
"""

from flask import (
    Blueprint, render_template, request,
    redirect, url_for, flash, session, jsonify, make_response
)
from flask_login import login_required, current_user

from models.usuario import Usuario
from models.destino import Destino

main_bp = Blueprint('main', __name__)


# ──────────────────────────────────────
#  Página de inicio
# ──────────────────────────────────────

@main_bp.route('/')
def index():
    """Página pública de inicio. Muestra destinos destacados."""
    if current_user.is_authenticated:
        if current_user.is_admin:
            return redirect(url_for('admin.admin_panel'))
        return redirect(url_for('main.panel'))

    destinos = Destino.get_all(only_active=True)
    resp = make_response(render_template('index.html', destinos=destinos))
    resp.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    resp.headers['Pragma'] = 'no-cache'
    resp.headers['Expires'] = '0'
    return resp


# ──────────────────────────────────────
#  Panel de usuario
# ──────────────────────────────────────

@main_bp.route('/panel')
@login_required
def panel():
    """Panel principal del usuario: explorador, favoritos, galería y perfil."""
    destinos = Destino.get_all(only_active=True)
    municipios = Destino.get_municipios()
    categorias = Destino.get_categorias()
    favoritos = session.get('favoritos', [])
    return render_template('user_panel.html',
                           destinos=destinos,
                           municipios=municipios,
                           categorias=categorias,
                           favoritos=favoritos)


# ──────────────────────────────────────
#  API de Favoritos (AJAX)
# ──────────────────────────────────────

@main_bp.route('/api/favoritos', methods=['POST'])
@login_required
def toggle_favorito():
    """Agrega o elimina un destino de la lista de favoritos."""
    data = request.get_json()
    destino_id = data.get('destino_id')

    if destino_id is None:
        return jsonify({'error': 'ID inválido'}), 400

    favoritos = session.get('favoritos', [])

    if destino_id in favoritos:
        favoritos.remove(destino_id)
        action = 'removed'
    else:
        favoritos.append(destino_id)
        action = 'added'

    session['favoritos'] = favoritos
    return jsonify({'action': action, 'favoritos': favoritos})


# ──────────────────────────────────────
#  Perfil de usuario
# ──────────────────────────────────────

@main_bp.route('/perfil', methods=['POST'])
@login_required
def perfil():
    """Actualiza los datos del perfil del usuario actual."""
    nombre = request.form.get('nombre', '').strip()
    apellido = request.form.get('apellido', '').strip()
    email = request.form.get('email', '').strip().lower()
    telefono = request.form.get('telefono', '').strip()
    bio = request.form.get('bio', '').strip()
    current_password = request.form.get('current_password', '')
    new_password = request.form.get('new_password', '')
    new_password2 = request.form.get('new_password2', '')

    errors = []
    errors.extend(Usuario.validate_nombre(nombre, 'Nombre'))
    errors.extend(Usuario.validate_nombre(apellido, 'Apellido'))
    errors.extend(Usuario.validate_email(email))

    if not errors and Usuario.email_exists(email, exclude_id=current_user.id):
        errors.append('Este correo ya está en uso.')

    if new_password:
        if not current_password:
            errors.append('Debes ingresar tu contraseña actual.')
        else:
            user = Usuario.get_by_id(current_user.id)
            from werkzeug.security import check_password_hash
            if not check_password_hash(user._password_hash, current_password):
                errors.append('Contraseña actual incorrecta.')
            else:
                errors.extend(Usuario.validate_password(new_password))
                if new_password != new_password2:
                    errors.append('Las nuevas contraseñas no coinciden.')

    if errors:
        for e in errors:
            flash({'type': 'error', 'message': e})
        return redirect(url_for('main.panel', tab='perfil'))

    current_user.nombre = nombre
    current_user.apellido = apellido
    current_user.email = email
    current_user.telefono = telefono
    current_user.bio = bio
    current_user.save()

    if new_password and current_password:
        current_user.change_password(new_password)

    flash({'type': 'success', 'message': 'Perfil actualizado exitosamente.'})
    return redirect(url_for('main.panel', tab='perfil'))
