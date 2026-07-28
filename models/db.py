"""models/db.py - Conexión a base de datos (SQLite en desarrollo, MySQL en producción)."""

import sqlite3
from flask import g, current_app
from werkzeug.security import generate_password_hash

class _CursableCursor:
    """Wrapper que añade context manager a cursores sqlite3 (Python 3.14+)."""
    def __init__(self, cur):
        self._cur = cur
    def __getattr__(self, name):
        return getattr(self._cur, name)
    def __enter__(self):
        return self._cur
    def __exit__(self, *args):
        self._cur.close()


class _SQLiteConn:
    """Wrapper de conexión SQLite que devuelve cursores con context manager."""
    def __init__(self, path):
        self._conn = sqlite3.connect(path)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA foreign_keys = ON")

    def cursor(self):
        return _CursableCursor(self._conn.cursor())

    def commit(self):
        self._conn.commit()

    def close(self):
        self._conn.close()

    def execute(self, sql, params=None):
        if params:
            return self._conn.execute(sql, params)
        return self._conn.execute(sql)

    def __getattr__(self, name):
        return getattr(self._conn, name)


def _sqlite_conn(path):
    return _SQLiteConn(path)


def get_db():
    if 'db' not in g:
        cfg = current_app.config
        if cfg.get('DB_TYPE') == 'sqlite':
            g.db = _sqlite_conn(cfg['SQLITE_DB'])
        else:
            g.db = _create_mysql_conn(cfg)
    return g.db


def _create_mysql_conn(cfg):
    """Crea conexión MySQL con cursor compatible (? -> %s)."""
    import pymysql
    import pymysql.cursors

    conn = pymysql.connect(
        host=cfg['MYSQL_HOST'],
        user=cfg['MYSQL_USER'],
        password=cfg['MYSQL_PASSWORD'],
        database=cfg['MYSQL_DB'],
        port=cfg['MYSQL_PORT'],
        charset=cfg['MYSQL_CHARSET'],
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=True,
    )

    class _CompatCursor(pymysql.cursors.DictCursor):
        def execute(self, query, args=None):
            if args is not None and '?' in query:
                query = query.replace('?', '%s')
            return super().execute(query, args)

        def executemany(self, query, args):
            if '?' in query:
                query = query.replace('?', '%s')
            return super().executemany(query, args)

    conn.cursorclass = _CompatCursor
    return conn


def close_db(exception=None):
    db = g.pop('db', None)
    if db is not None:
        db.close()


def _dict_from_row(row):
    """Convierte una fila (sqlite3.Row o dict de pymysql) a dict."""
    if row is None:
        return None
    if isinstance(row, dict):
        return row
    return dict(row)


def init_db():
    cfg = current_app.config

    if cfg.get('DB_TYPE') == 'sqlite':
        _init_sqlite()
    else:
        _init_mysql()


def _init_sqlite():
    cfg = current_app.config
    db = sqlite3.connect(cfg['SQLITE_DB'])
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    cur = db.cursor()

    cur.executescript("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre          TEXT NOT NULL,
            apellido        TEXT NOT NULL,
            email           TEXT NOT NULL UNIQUE,
            password        TEXT NOT NULL,
            rol             TEXT NOT NULL DEFAULT 'usuario',
            telefono        TEXT DEFAULT '',
            bio             TEXT DEFAULT '',
            fecha_registro  DATETIME DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS destinos (
            id                INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre            TEXT NOT NULL,
            municipio         TEXT NOT NULL,
            categoria         TEXT NOT NULL,
            imagen_url        TEXT DEFAULT '',
            descripcion_corta TEXT DEFAULT '',
            descripcion       TEXT DEFAULT '',
            mejor_epoca       TEXT DEFAULT '',
            actividades       TEXT DEFAULT '',
            accesos           TEXT DEFAULT '',
            activo            INTEGER DEFAULT 1,
            fecha_creacion    DATETIME DEFAULT CURRENT_TIMESTAMP
        );
    """)

    cur.execute("SELECT id FROM usuarios WHERE email = ?", ('admin@choco.com',))
    if not cur.fetchone():
        cur.execute(
            "INSERT INTO usuarios (nombre, apellido, email, password, rol) "
            "VALUES (?, ?, ?, ?, ?)",
            ('Admin', 'Chocó', 'admin@choco.com',
             generate_password_hash('Admin123'), 'administrador'))

    cur.execute("SELECT COUNT(*) as c FROM destinos")
    row = _dict_from_row(cur.fetchone())
    if row and row['c'] == 0:
        _seed_destinos_sqlite(cur)

    db.commit()
    cur.close()
    db.close()


def _seed_destinos_sqlite(cur):
    destinos = [
        ("Nuquí", "Nuquí", "Playa",
         "/static/img/nuqui.jpg",
         "Playas vírgenes, aguas termales y ballenas jorobadas.",
         "Nuquí es un municipio ubicado en la costa Pacífica del Chocó, "
         "conocido por sus playas vírgenes, aguas termales y avistamiento "
         "de ballenas jorobadas entre julio y octubre.",
         "Julio a octubre (ballenas). Todo el año (surf).",
         "Surf, Buceo, Ballenas, Aguas termales",
         "Avión desde Medellín"),

        ("Bahía Solano", "Bahía Solano", "Aventura",
         "/static/img/Bahia solano.avif",
         "Pesca deportiva de clase mundial y buceo.",
         "Bahía Solano es uno de los destinos de pesca deportiva más "
         "importantes de Sudamérica.",
         "Todo el año. Pesca de diciembre a abril.",
         "Pesca deportiva, Buceo, Snorkel",
         "Avión desde Medellín"),

        ("Ensenada de Utría", "Nuquí", "Naturaleza",
         "/static/img/parque-nacional-natural-ensenada-de-utria-.jpg",
         "Santuario de ballenas y delfines. Parque Nacional.",
         "La Ensenada de Utría es un parque nacional natural que funciona "
         "como santuario de ballenas y delfines.",
         "Julio a octubre (ballenas). Todo el año (ecoturismo).",
         "Ballenas, Delfines, Kayak, Senderismo",
         "Avión hasta Nuquí + lancha"),

        ("Río Atrato", "Quibdó", "Río",
         "/static/img/rio-atrato.jpg",
         "El río más caudaloso del departamento.",
         "El Río Atrato es la arteria fluvial del Chocó y uno de los ríos "
         "más caudalosos de América.",
         "Todo el año.",
         "Navegación, Pesca, Cultura afrocolombiana",
         "Fluvial desde Quibdó"),

        ("Selva del Chocó", "Istmina", "Naturaleza",
         "/static/img/selva del choco.jpg",
         "Biodiversidad sin igual. Avistamiento de aves.",
         "El bosque tropical del Chocó es una de las regiones más "
         "biodiversas del planeta.",
         "Todo el año.",
         "Avistamiento de aves, Trekking, Fotografía",
         "Terrestre desde Quibdó"),
    ]

    cur.executemany(
        "INSERT INTO destinos "
        "(nombre, municipio, categoria, imagen_url, descripcion_corta, "
        "descripcion, mejor_epoca, actividades, accesos) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        destinos)


def _init_mysql():
    import pymysql
    import pymysql.cursors

    cfg = current_app.config
    db = pymysql.connect(
        host=cfg['MYSQL_HOST'],
        user=cfg['MYSQL_USER'],
        password=cfg['MYSQL_PASSWORD'],
        port=cfg['MYSQL_PORT'],
        charset=cfg['MYSQL_CHARSET'],
        cursorclass=pymysql.cursors.DictCursor,
    )
    cur = db.cursor()

    cur.execute(
        f"CREATE DATABASE IF NOT EXISTS `{cfg['MYSQL_DB']}` "
        f"DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci"
    )
    cur.execute(f"USE `{cfg['MYSQL_DB']}`")

    cur.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id              INT AUTO_INCREMENT PRIMARY KEY,
            nombre          VARCHAR(100) NOT NULL,
            apellido        VARCHAR(100) NOT NULL,
            email           VARCHAR(150) NOT NULL UNIQUE,
            password        VARCHAR(255) NOT NULL,
            rol             VARCHAR(20) NOT NULL DEFAULT 'usuario',
            telefono        VARCHAR(50) DEFAULT '',
            bio             TEXT DEFAULT '',
            fecha_registro  DATETIME DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS destinos (
            id                INT AUTO_INCREMENT PRIMARY KEY,
            nombre            VARCHAR(150) NOT NULL,
            municipio         VARCHAR(100) NOT NULL,
            categoria         VARCHAR(80) NOT NULL,
            imagen_url        VARCHAR(500) DEFAULT '',
            descripcion_corta VARCHAR(300) DEFAULT '',
            descripcion       TEXT DEFAULT '',
            mejor_epoca       VARCHAR(200) DEFAULT '',
            actividades       VARCHAR(300) DEFAULT '',
            accesos           VARCHAR(200) DEFAULT '',
            activo            TINYINT(1) DEFAULT 1,
            fecha_creacion    DATETIME DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """)

    cur.execute("SELECT id FROM usuarios WHERE email = %s", ('admin@choco.com',))
    if not cur.fetchone():
        cur.execute(
            "INSERT INTO usuarios (nombre, apellido, email, password, rol) "
            "VALUES (%s, %s, %s, %s, %s)",
            ('Admin', 'Chocó', 'admin@choco.com',
             generate_password_hash('Admin123'), 'administrador'))

    cur.execute("SELECT COUNT(*) as c FROM destinos")
    row = cur.fetchone()
    if row and row['c'] == 0:
        _seed_destinos_mysql(cur)

    db.commit()
    cur.close()
    db.close()


def _seed_destinos_mysql(cur):
    destinos = [
        ("Nuquí", "Nuquí", "Playa",
         "/static/img/nuqui.jpg",
         "Playas vírgenes, aguas termales y ballenas jorobadas.",
         "Nuquí es un municipio ubicado en la costa Pacífica del Chocó, "
         "conocido por sus playas vírgenes, aguas termales y avistamiento "
         "de ballenas jorobadas entre julio y octubre.",
         "Julio a octubre (ballenas). Todo el año (surf).",
         "Surf, Buceo, Ballenas, Aguas termales",
         "Avión desde Medellín"),

        ("Bahía Solano", "Bahía Solano", "Aventura",
         "/static/img/Bahia solano.avif",
         "Pesca deportiva de clase mundial y buceo.",
         "Bahía Solano es uno de los destinos de pesca deportiva más "
         "importantes de Sudamérica.",
         "Todo el año. Pesca de diciembre a abril.",
         "Pesca deportiva, Buceo, Snorkel",
         "Avión desde Medellín"),

        ("Ensenada de Utría", "Nuquí", "Naturaleza",
         "/static/img/parque-nacional-natural-ensenada-de-utria-.jpg",
         "Santuario de ballenas y delfines. Parque Nacional.",
         "La Ensenada de Utría es un parque nacional natural que funciona "
         "como santuario de ballenas y delfines.",
         "Julio a octubre (ballenas). Todo el año (ecoturismo).",
         "Ballenas, Delfines, Kayak, Senderismo",
         "Avión hasta Nuquí + lancha"),

        ("Río Atrato", "Quibdó", "Río",
         "/static/img/rio-atrato.jpg",
         "El río más caudaloso del departamento.",
         "El Río Atrato es la arteria fluvial del Chocó y uno de los ríos "
         "más caudalosos de América.",
         "Todo el año.",
         "Navegación, Pesca, Cultura afrocolombiana",
         "Fluvial desde Quibdó"),

        ("Selva del Chocó", "Istmina", "Naturaleza",
         "/static/img/selva del choco.jpg",
         "Biodiversidad sin igual. Avistamiento de aves.",
         "El bosque tropical del Chocó es una de las regiones más "
         "biodiversas del planeta.",
         "Todo el año.",
         "Avistamiento de aves, Trekking, Fotografía",
         "Terrestre desde Quibdó"),
    ]

    cur.executemany(
        "INSERT INTO destinos "
        "(nombre, municipio, categoria, imagen_url, descripcion_corta, "
        "descripcion, mejor_epoca, actividades, accesos) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
        destinos)
