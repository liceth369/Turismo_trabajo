# Directorio Turístico Digital - Chocó

Aplicación web Flask para el Directorio Turístico Digital del Departamento del Chocó, Colombia.

## Características

- **Explorador de destinos** con búsqueda y filtros por municipio y categoría
- **Sistema de favoritos** (en memoria de sesión)
- **Galería de imágenes** con lightbox
- **Panel de administración** con CRUD completo de destinos y usuarios
- **Autenticación** con Flask-Login y roles (administrador / usuario)
- **Diseño responsivo** con Materialize CSS
- **Loader de carga**, animaciones, scroll-to-top y toasts

## Requisitos

- Python 3.9 o superior
- pip (gestor de paquetes)

## Instalación

```bash
# 1. Clonar o descargar el proyecto
cd Turismo

# 2. Crear entorno virtual (recomendado)
python -m venv venv

# 3. Activar el entorno virtual
# Windows:
venv\Scripts\activate
# macOS / Linux:
source venv/bin/activate

# 4. Instalar dependencias
pip install -r requirements.txt
```

## Ejecución

```bash
python app.py
```

La aplicación estará disponible en: **http://localhost:5000**

## Credenciales por defecto

| Rol | Correo | Contraseña |
|-----|--------|------------|
| Administrador | admin@choco.com | Admin123 |

## Estructura del proyecto

```
Turismo/
├── app.py                  # Punto de entrada y factory
├── config.py               # Configuración (dev/prod/test)
├── requirements.txt        # Dependencias Python
├── turismo.sql             # Base de datos MySQL (phpMyAdmin)
│
├── models/                 # Modelos de datos
│   ├── db.py               # Conexión SQLite + init + seed
│   ├── usuario.py          # Modelo Usuario (Flask-Login)
│   └── destino.py          # Modelo Destino
│
├── routes/                 # Blueprints (rutas)
│   ├── auth.py             # Login, registro, logout
│   ├── main.py             # Inicio, panel, favoritos, perfil
│   └── admin.py            # Admin dashboard + CRUD
│
├── templates/              # Plantillas Jinja2
│   ├── base.html           # Base pública
│   ├── admin_base.html     # Base admin (con sidebar)
│   ├── errors/             # Páginas 404 y 500
│   └── ...                 # Otras plantillas
│
├── static/
│   ├── css/style.css       # Estilos completos
│   └── js/main.js          # JavaScript completo
│
├── database/               # SQLite (auto-generada)
└── uploads/                # Archivos subidos
```

## Base de datos MySQL (opcional)

Si deseas usar MySQL en lugar de SQLite:

1. Abrir phpMyAdmin
2. Importar el archivo `turismo.sql`
3. Modificar `config.py` y `models/db.py` para usar MySQL

## tecnologías

- **Backend:** Flask 3.x, Flask-Login, Werkzeug
- **Frontend:** Materialize CSS 1.0, JavaScript vanilla
- **Fuentes:** Poppins (Google Fonts), Material Icons
- **Base de datos:** SQLite (dev) / MySQL (producción)

## Licencia

Proyecto académico - Departamento del Chocó, 2026
