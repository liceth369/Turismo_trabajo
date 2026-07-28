"""
routes/admin.py - Rutas del panel de administración.
Maneja: dashboard, CRUD de destinos, gestión de usuarios.
Todas las rutas requieren rol de administrador.
"""

from datetime import datetime
from functools import wraps

from flask import (
    Blueprint, render_template, request,
    redirect, url_for, flash
)
from flask_login import login_required, current_user

from models.usuario import Usuario
from models.destino import Destino

# Blueprint de administración con prefijo /admin
admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


# ──────────────────────────────────────
#  Decorador: solo administradores
# ──────────────────────────────────────

def admin_required(f):
    """
    Protege rutas que solo pueden acceder administradores.
    Redirige al panel de usuario si no tiene permisos.
    """
    @wraps(f)
    @login_required
    def decorated(*args, **kwargs):
        if not current_user.is_admin:
            flash({'type': 'error',
                   'message': 'No tienes permisos de administrador.'})
            return redirect(url_for('main.panel'))
        return f(*args, **kwargs)
    return decorated


# ──────────────────────────────────────
#  Dashboard
# ──────────────────────────────────────

@admin_bp.route('/')
@admin_required
def admin_panel():
    """Dashboard principal con estadísticas y acceso rápido."""
    stats = {
        'usuarios': Usuario.count(),
        'destinos': Destino.count(),
        'destinos_activos': Destino.count(only_active=True),
    }
    return render_template('admin_dashboard.html',
                           stats=stats, active='inicio')


# ──────────────────────────────────────
#  CRUD Destinos
# ──────────────────────────────────────

@admin_bp.route('/destinos')
@admin_required
def destinos_lista():
    """Lista todos los destinos (activos e inactivos)."""
    destinos = Destino.get_all(only_active=False)
    return render_template('admin_destinos.html',
                           destinos=destinos, active='destinos')


@admin_bp.route('/destinos/nuevo', methods=['GET', 'POST'])
@admin_required
def destino_nuevo():
    """Formulario para crear un nuevo destino turístico."""
    if request.method == 'POST':
        data = request.form.to_dict()
        errors = Destino.validate(data)

        if errors:
            for e in errors:
                flash({'type': 'error', 'message': e})
            return render_template('destino_form.html',
                                   mode='nuevo', d=data)

        Destino.create(
            nombre=data['nombre'],
            municipio=data['municipio'],
            categoria=data['categoria'],
            imagen_url=data.get('imagen_url', ''),
            descripcion_corta=data.get('descripcion_corta', ''),
            descripcion=data.get('descripcion', ''),
            mejor_epoca=data.get('mejor_epoca', ''),
            actividades=data.get('actividades', ''),
            accesos=data.get('accesos', ''))

        flash({'type': 'success',
               'message': f'Destino "{data["nombre"]}" creado exitosamente.'})
        return redirect(url_for('admin.destinos_lista'))

    return render_template('destino_form.html', mode='nuevo',
                           d={})


@admin_bp.route('/destinos/editar/<int:dest_id>',
                methods=['GET', 'POST'])
@admin_required
def destino_editar(dest_id):
    """Formulario para editar un destino existente."""
    destino = Destino.get_by_id(dest_id)
    if not destino:
        flash({'type': 'error', 'message': 'Destino no encontrado.'})
        return redirect(url_for('admin.destinos_lista'))

    if request.method == 'POST':
        data = request.form.to_dict()
        errors = Destino.validate(data)

        if errors:
            for e in errors:
                flash({'type': 'error', 'message': e})
            data['id'] = dest_id
            return render_template('destino_form.html',
                                   mode='editar', d=data)

        destino.nombre = data['nombre']
        destino.municipio = data['municipio']
        destino.categoria = data['categoria']
        destino.imagen_url = data.get('imagen_url', '')
        destino.descripcion_corta = data.get('descripcion_corta', '')
        destino.descripcion = data.get('descripcion', '')
        destino.mejor_epoca = data.get('mejor_epoca', '')
        destino.actividades = data.get('actividades', '')
        destino.accesos = data.get('accesos', '')
        destino.activo = 'activo' in request.form
        destino.save()

        flash({'type': 'success',
               'message': f'Destino "{destino.nombre}" actualizado.'})
        return redirect(url_for('admin.destinos_lista'))

    return render_template('destino_form.html', mode='editar',
                           d=destino)


@admin_bp.route('/destinos/eliminar/<int:dest_id>',
                methods=['POST'])
@admin_required
def destino_eliminar(dest_id):
    """Elimina un destino de la base de datos."""
    destino = Destino.get_by_id(dest_id)
    if not destino:
        flash({'type': 'error', 'message': 'Destino no encontrado.'})
        return redirect(url_for('admin.destinos_lista'))

    nombre = destino.nombre
    destino.delete()
    flash({'type': 'success',
           'message': f'Destino "{nombre}" eliminado.'})
    return redirect(url_for('admin.destinos_lista'))


@admin_bp.route('/destinos/toggle/<int:dest_id>',
                methods=['POST'])
@admin_required
def destino_toggle(dest_id):
    """Activa o desactiva un destino."""
    destino = Destino.get_by_id(dest_id)
    if not destino:
        flash({'type': 'error', 'message': 'Destino no encontrado.'})
        return redirect(url_for('admin.destinos_lista'))

    destino.toggle_activo()
    estado = 'activado' if destino.activo else 'desactivado'
    flash({'type': 'success',
           'message': f'Destino "{destino.nombre}" {estado}.'})
    return redirect(url_for('admin.destinos_lista'))


# ──────────────────────────────────────
#  Gestión de Usuarios
# ──────────────────────────────────────

@admin_bp.route('/usuarios')
@admin_required
def usuarios_lista():
    """Lista todos los usuarios registrados."""
    usuarios = Usuario.get_all()
    return render_template('admin_usuarios.html',
                           usuarios=usuarios, active='usuarios')


@admin_bp.route('/usuarios/rol/<int:user_id>',
                methods=['POST'])
@admin_required
def usuario_cambiar_rol(user_id):
    """Alterna el rol de un usuario entre administrador y usuario."""
    user = Usuario.get_by_id(user_id)
    if not user:
        flash({'type': 'error', 'message': 'Usuario no encontrado.'})
        return redirect(url_for('admin.usuarios_lista'))

    if user.id == current_user.id:
        flash({'type': 'warning',
               'message': 'No puedes cambiar tu propio rol.'})
        return redirect(url_for('admin.usuarios_lista'))

    nuevo_rol = 'usuario' if user.is_admin else 'administrador'
    user.set_role(nuevo_rol)
    flash({'type': 'success',
           'message': f'Rol de {user.nombre} cambiado a {nuevo_rol}.'})
    return redirect(url_for('admin.usuarios_lista'))


@admin_bp.route('/usuarios/eliminar/<int:user_id>',
                methods=['POST'])
@admin_required
def usuario_eliminar(user_id):
    """Elimina un usuario de la base de datos."""
    user = Usuario.get_by_id(user_id)
    if not user:
        flash({'type': 'error', 'message': 'Usuario no encontrado.'})
        return redirect(url_for('admin.usuarios_lista'))

    if user.id == current_user.id:
        flash({'type': 'warning',
               'message': 'No puedes eliminarte a ti mismo.'})
        return redirect(url_for('admin.usuarios_lista'))

    nombre = user.nombre
    user.delete()
    flash({'type': 'success',
           'message': f'Usuario {nombre} eliminado.'})
    return redirect(url_for('admin.usuarios_lista'))
