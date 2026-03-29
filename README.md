# 🛒 Flask POS REST API

API RESTful de Punto de Venta construida con Flask, SQLAlchemy, PostgreSQL y autenticación JWT.

## 🏗️ Stack Tecnológico

| Herramienta | Rol |
|---|---|
| Flask | Framework web |
| Flask-RESTful | Recursos REST |
| Flask-SQLAlchemy | ORM |
| Flask-Migrate | Migraciones (Alembic) |
| Flask-JWT-Extended | Autenticación JWT |
| PostgreSQL | Base de datos |
| python-dotenv | Variables de entorno |

## 📁 Estructura del Proyecto

```
flask-pos-api/
├── app/
│   ├── __init__.py          # Application factory
│   ├── config.py            # Configuraciones por entorno
│   ├── extensions.py        # db singleton
│   ├── models/
│   │   ├── usuario.py
│   │   ├── productos.py
│   │   └── ventas.py
│   └── resources/
│       ├── auth_resource.py
│       ├── productos_resource.py
│       └── ventas_resource.py
├── migrations/              # Generado por Flask-Migrate
├── .env.example
├── .gitignore
├── requirements.txt
└── run.py
```

## 🚀 Instalación y Ejecución

### 1. Clonar y configurar entorno

```bash
git clone https://github.com/tu-usuario/flask-pos-api.git
cd flask-pos-api

python -m venv venv
source venv/bin/activate        # Linux/macOS
# venv\Scripts\activate         # Windows

pip install -r requirements.txt
```

### 2. Configurar variables de entorno

```bash
cp .env.example .env
# Edita .env con tus credenciales reales
```

### 3. Crear base de datos y migrar

```bash
# Asegúrate de que PostgreSQL esté corriendo y la DB exista
createdb mini_pos_v2

python -m flask db init     # Solo la primera vez
python -m flask db migrate -m "Initial migration"
python -m flask db upgrade
```

### 4. Ejecutar

```bash
python run.py
# API disponible en http://localhost:5000
```

## 🔐 Endpoints

### Auth (público)

| Método | Ruta | Descripción |
|---|---|---|
| POST | `/auth/register` | Registrar usuario |
| POST | `/auth/login` | Obtener JWT |

### Productos (requiere JWT)

| Método | Ruta | Rol requerido |
|---|---|---|
| GET | `/productos` | vendedor / admin |
| GET | `/productos/<id>` | vendedor / admin |
| POST | `/productos` | admin |
| PUT | `/productos/<id>` | admin |
| DELETE | `/productos/<id>` | admin |

### Ventas (requiere JWT)

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/ventas` | Admin: todas. Vendedor: las propias |
| POST | `/ventas` | Registrar venta |
| GET | `/ventas/<id>` | Detalle de venta |

## 💡 Lógica de Negocio en Ventas

Al registrar una venta (`POST /ventas`) el sistema aplica automáticamente:

- ✅ **Validación de stock** — rechaza si no hay suficiente inventario
- 📸 **Precio histórico** — guarda el precio al momento de la venta
- 📦 **Descuento por volumen** automático:
  - cantidad ≥ 10 → 5 % de descuento
  - cantidad ≥ 20 → 10 % de descuento
  - cantidad ≥ 50 → 15 % de descuento
- 🔄 **Decremento atómico de stock**

### Ejemplo request

```json
POST /ventas
Authorization: Bearer <token>

{
  "producto_id": 1,
  "cantidad": 15
}
```

### Ejemplo response

```json
{
  "message": "Venta registrada exitosamente",
  "descuento_aplicado": "5%",
  "venta": {
    "id": 3,
    "producto": "Coca Cola",
    "cantidad": 15,
    "precio_unitario": 10.50,
    "subtotal": 157.50,
    "descuento": 7.88,
    "total": 149.62
  }
}
```

## 🔑 Flujo de Autenticación

```bash
# 1. Registrar usuario admin
curl -X POST http://localhost:5000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","email":"admin@pos.com","password":"secret123","rol":"admin"}'

# 2. Login → obtienes el token
curl -X POST http://localhost:5000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"secret123"}'

# 3. Usar el token en rutas protegidas
curl http://localhost:5000/productos \
  -H "Authorization: Bearer <access_token>"
```

## 👥 Roles

| Rol | Permisos |
|---|---|
| `admin` | CRUD completo en productos, ver todas las ventas |
| `vendedor` | Listar productos, registrar y ver sus propias ventas |
