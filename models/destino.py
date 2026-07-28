"""
models/destino.py - Modelo de datos para la tabla 'destinos'.
Conecta a MySQL turismo_choco.
"""

from .db import get_db


class Destino:
    """Modelo de destino turístico."""

    def __init__(self, id, nombre, municipio, categoria,
                 imagen_url='', descripcion_corta='',
                 descripcion='', mejor_epoca='',
                 actividades='', accesos='',
                 activo=1, fecha_creacion=None):
        self.id = id
        self.nombre = nombre
        self.municipio = municipio
        self.categoria = categoria
        self.imagen_url = imagen_url
        self.descripcion_corta = descripcion_corta
        self.descripcion = descripcion
        self.mejor_epoca = mejor_epoca
        self.actividades = actividades
        self.accesos = accesos
        self.activo = bool(activo)
        self.fecha_creacion = fecha_creacion

    # ── CRUD ──
    @staticmethod
    def get_by_id(dest_id):
        db = get_db()
        with db.cursor() as cur:
            cur.execute("SELECT * FROM destinos WHERE id = ?", (dest_id,))
            row = cur.fetchone()
        return Destino._from_row(row) if row else None

    @staticmethod
    def get_all(only_active=False):
        db = get_db()
        with db.cursor() as cur:
            if only_active:
                cur.execute("SELECT * FROM destinos WHERE activo=1 ORDER BY nombre")
            else:
                cur.execute("SELECT * FROM destinos ORDER BY id DESC")
            rows = cur.fetchall()
        return [Destino._from_row(r) for r in rows]

    @staticmethod
    def create(nombre, municipio, categoria, imagen_url='',
               descripcion_corta='', descripcion='',
               mejor_epoca='', actividades='', accesos=''):
        db = get_db()
        with db.cursor() as cur:
            cur.execute(
                "INSERT INTO destinos "
                "(nombre, municipio, categoria, imagen_url, descripcion_corta, "
                "descripcion, mejor_epoca, actividades, accesos) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (nombre.strip(), municipio.strip(), categoria.strip(),
                 imagen_url.strip(), descripcion_corta.strip(),
                 descripcion.strip(), mejor_epoca.strip(),
                 actividades.strip(), accesos.strip()))
            dest_id = cur.lastrowid
        db.commit()
        return dest_id

    def save(self):
        db = get_db()
        with db.cursor() as cur:
            cur.execute(
                "UPDATE destinos SET nombre=?, municipio=?, categoria=?, "
                "imagen_url=?, descripcion_corta=?, descripcion=?, "
                "mejor_epoca=?, actividades=?, accesos=?, activo=? "
                "WHERE id=?",
                (self.nombre, self.municipio, self.categoria,
                 self.imagen_url, self.descripcion_corta,
                 self.descripcion, self.mejor_epoca,
                 self.actividades, self.accesos,
                 int(self.activo), self.id))
        db.commit()

    def toggle_activo(self):
        self.activo = not self.activo
        db = get_db()
        with db.cursor() as cur:
            cur.execute(
                "UPDATE destinos SET activo=? WHERE id=?",
                (int(self.activo), self.id))
        db.commit()

    def delete(self):
        db = get_db()
        with db.cursor() as cur:
            cur.execute("DELETE FROM destinos WHERE id=?", (self.id,))
        db.commit()

    # ── Consultas ──
    @staticmethod
    def count(only_active=False):
        db = get_db()
        with db.cursor() as cur:
            if only_active:
                cur.execute("SELECT COUNT(*) as c FROM destinos WHERE activo=1")
            else:
                cur.execute("SELECT COUNT(*) as c FROM destinos")
            return cur.fetchone()['c']

    @staticmethod
    def get_municipios():
        db = get_db()
        with db.cursor() as cur:
            cur.execute(
                "SELECT DISTINCT municipio FROM destinos WHERE activo=1 "
                "ORDER BY municipio")
            rows = cur.fetchall()
        return [r['municipio'] for r in rows]

    @staticmethod
    def get_categorias():
        db = get_db()
        with db.cursor() as cur:
            cur.execute(
                "SELECT DISTINCT categoria FROM destinos WHERE activo=1 "
                "ORDER BY categoria")
            rows = cur.fetchall()
        return [r['categoria'] for r in rows]

    @staticmethod
    def _from_row(row):
        if not isinstance(row, dict):
            row = dict(row)
        fecha = row.get('fecha_creacion')
        if isinstance(fecha, str):
            from datetime import datetime
            try:
                fecha = datetime.strptime(fecha, '%Y-%m-%d %H:%M:%S')
            except ValueError:
                pass
        return Destino(
            id=row['id'],
            nombre=row['nombre'],
            municipio=row['municipio'],
            categoria=row['categoria'],
            imagen_url=row.get('imagen_url') or '',
            descripcion_corta=row.get('descripcion_corta') or '',
            descripcion=row.get('descripcion') or '',
            mejor_epoca=row.get('mejor_epoca') or '',
            actividades=row.get('actividades') or '',
            accesos=row.get('accesos') or '',
            activo=row.get('activo', 1),
            fecha_creacion=fecha)

    @staticmethod
    def validate(data):
        errors = []
        if not data.get('nombre', '').strip():
            errors.append('El nombre es obligatorio.')
        if not data.get('municipio', '').strip():
            errors.append('El municipio es obligatorio.')
        if not data.get('categoria', '').strip():
            errors.append('La categoría es obligatoria.')
        return errors

    def __repr__(self):
        return f'<Destino {self.nombre} ({self.municipio})>'

    @property
    def imagen(self):
        return self.imagen_url or ''

    @property
    def imagen_grande(self):
        return self.imagen_url or ''
