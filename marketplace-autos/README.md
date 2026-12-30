# 🚗 Marketplace de Autos Usados — API REST

API REST backend para un marketplace de autos usados orientado a **vendedores particulares** y **pequeños concesionarios de barrio**. Permite publicar, gestionar y vender autos de forma simple, con filtros potentes, carga de múltiples imágenes y sistema de favoritos.

> Proyecto de portfolio: backend completo, documentado con Swagger, con autenticación JWT y buenas prácticas de Django/DRF.

---

## 📋 Tabla de contenidos

- [Stack tecnológico](#-stack-tecnológico)
- [Características](#-características)
- [Estructura del proyecto](#-estructura-del-proyecto)
- [Instalación paso a paso](#-instalación-paso-a-paso)
- [Variables de entorno](#-variables-de-entorno)
- [Documentación interactiva (Swagger)](#-documentación-interactiva-swagger)
- [Endpoints principales](#-endpoints-principales)
- [Ejemplos con curl](#-ejemplos-con-curl)
- [Filtros y búsqueda](#-filtros-y-búsqueda)
- [Roles de usuario](#-roles-de-usuario)
- [Decisiones de diseño](#-decisiones-de-diseño)
- [Roadmap](#-roadmap)
- [Licencia](#-licencia)

---

## 🛠 Stack tecnológico

| Tecnología | Versión | Uso |
|---|---|---|
| Python | 3.11+ | Lenguaje base |
| Django | 5.0 | Framework web |
| Django REST Framework | 3.15 | API REST |
| djangorestframework-simplejwt | 5.3 | Autenticación JWT |
| drf-spectacular | 0.27 | Documentación OpenAPI/Swagger |
| django-filter | 24.2 | Filtros avanzados |
| Pillow | 10.3 | Manejo de imágenes |
| python-decouple | 3.8 | Variables de entorno |
| SQLite | — | Base de datos (desarrollo) |

---

## ✨ Características

### Usuarios y autenticación
- Registro de usuarios con validación de contraseña
- Login con JWT (`access` + `refresh` tokens)
- Perfil de usuario editable (nombre, teléfono, ciudad, provincia, bio)
- Roles: **Vendedor particular** / **Pequeño concesionario**
- Cambio de contraseña

### Autos
- CRUD completo de autos
- Múltiples imágenes por auto (hasta 15), con foto de portada
- Estados: `disponible`, `reservado`, `vendido`
- Ubicación por ciudad y provincia
- Fecha de publicación automática

### Funcionalidades extra
- **Filtros potentes**: marca, modelo, año (rango), precio (rango), kilometraje máximo, combustible, transmisión, ciudad, provincia, estado
- **Búsqueda por texto** (marca + modelo + descripción)
- **Ordenamiento** por precio, año, kilometraje, fecha
- Endpoint **"mis autos"** (todos los estados del usuario logueado)
- Cambio de estado dedicado (`set_status`) con reglas de negocio
- **Sistema de favoritos** con toggle idempotente
- Paginación (12 autos por página)
- Permisos: solo el dueño edita/elimina sus autos

---

## 📂 Estructura del proyecto

```
marketplace-autos/
├── manage.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
├── config/                          # Configuración del proyecto
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── apps/
│   ├── users/                       # Usuarios y autenticación
│   │   ├── models.py                # User (AbstractUser + role, phone, city...)
│   │   ├── serializers.py           # Register, Login, Profile, ChangePassword
│   │   ├── views.py                 # RegisterView, LoginView, MeView...
│   │   ├── urls.py
│   │   ├── permissions.py           # IsSelfOrReadOnly
│   │   └── admin.py
│   ├── cars/                        # Autos (modelo principal)
│   │   ├── models.py                # Car, CarImage
│   │   ├── serializers.py           # List, Detail, Write, Status, Image
│   │   ├── views.py                 # CarViewSet + acciones custom
│   │   ├── filters.py               # CarFilter (django-filter)
│   │   ├── urls.py
│   │   ├── permissions.py           # IsOwnerOrReadOnly
│   │   └── admin.py
│   └── favorites/                   # Favoritos
│       ├── models.py                # Favorite (unique_together user+car)
│       ├── serializers.py
│       ├── views.py                 # FavoriteViewSet + toggle
│       ├── urls.py
│       └── admin.py
├── media/                           # Imágenes subidas (autos)
│   └── cars/
└── static/
```

**Por qué esta estructura:**
- `config/` separado del código de negocio → facilita tests y despliegue
- Una app por dominio (`users`, `cars`, `favorites`) → responsabilidad única, escalable
- Cada app con sus propios `permissions.py`, `filters.py`, `admin.py` → cohesión alta

---

## 🚀 Instalación paso a paso

### Requisitos previos
- Python 3.11 o superior
- pip
- git (opcional, para clonar)

### 1. Clonar el repositorio

```bash
git clone https://github.com/tu-usuario/marketplace-autos.git
cd marketplace-autos
```

### 2. Crear y activar el entorno virtual

```bash
python -m venv .venv
source .venv/bin/activate        # Linux / macOS
# .venv\Scripts\activate          # Windows
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Configurar variables de entorno

```bash
cp .env.example .env
```

Editá `.env` si querés cambiar la `SECRET_KEY` o el `DEBUG`. Para desarrollo, los valores por defecto funcionan.

### 5. Aplicar migraciones

```bash
python manage.py makemigrations users cars favorites
python manage.py migrate
```

### 6. Crear superusuario (opcional, para el admin)

```bash
python manage.py createsuperuser
```

### 7. Levantar el servidor

```bash
python manage.py runserver
```

La API queda disponible en `http://localhost:8000/api/`.

### 8. Verificar que todo anda

- Swagger: http://localhost:8000/api/docs/
- Admin: http://localhost:8000/admin/
- Schema OpenAPI: http://localhost:8000/api/schema/

---

## 🔐 Variables de entorno

Copiá `.env.example` a `.env` y ajustá si es necesario:

```env
DEBUG=True
SECRET_KEY=cambia-esta-clave-en-produccion
ALLOWED_HOSTS=localhost,127.0.0.1
```

| Variable | Descripción | Default |
|---|---|---|
| `DEBUG` | Modo debug de Django | `True` |
| `SECRET_KEY` | Clave secreta de Django | `dev-secret-key-change-me` |
| `ALLOWED_HOSTS` | Hosts permitidos (separados por coma) | `localhost,127.0.0.1` |

> ⚠️ **En producción**: cambiá `SECRET_KEY`, poné `DEBUG=False`, configurá `ALLOWED_HOSTS` con tu dominio real y migrá a PostgreSQL.

---

## 📖 Documentación interactiva (Swagger)

La API está documentada automáticamente con **drf-spectacular**. Una vez levantado el servidor:

| URL | Descripción |
|---|---|
| http://localhost:8000/api/docs/ | **Swagger UI** — probá endpoints directo desde el navegador |
| http://localhost:8000/api/redoc/ | **ReDoc** — documentación en formato lectura |
| http://localhost:8000/api/schema/ | Schema OpenAPI en formato YAML/JSON |

### Cómo probar con Swagger

1. Levantá el servidor (`python manage.py runserver`).
2. Entrá a http://localhost:8000/api/docs/.
3. **Registrate** o **logueate**:
   - `POST /api/auth/register/` → creá un usuario.
   - `POST /api/auth/login/` → copiá el `access` token de la respuesta.
4. **Autorizate en Swagger**:
   - Click en el botón **"Authorize"** (arriba a la derecha).
   - Pegá el `access` token en el campo `Bearer`.
   - Click en **"Authorize"** y cerrá el modal.
5. Ahora podés ejecutar cualquier endpoint autenticado con **"Try it out"**.

---

## 🔌 Endpoints principales

### Autenticación (`/api/auth/`)

| Método | Endpoint | Auth | Descripción |
|---|---|---|---|
| POST | `/api/auth/register/` | ❌ | Registro de usuario |
| POST | `/api/auth/login/` | ❌ | Login → `access`, `refresh`, `user` |
| POST | `/api/auth/refresh/` | ❌ | Refrescar `access` token |
| GET | `/api/auth/me/` | ✅ | Perfil del usuario logueado |
| PATCH | `/api/auth/me/` | ✅ | Actualizar perfil |
| POST | `/api/auth/change-password/` | ✅ | Cambiar contraseña |

### Autos (`/api/cars/`)

| Método | Endpoint | Auth | Descripción |
|---|---|---|---|
| GET | `/api/cars/` | ❌ | Listado público (filtros, búsqueda, paginación) |
| GET | `/api/cars/{id}/` | ❌ | Detalle con imágenes y datos del vendedor |
| POST | `/api/cars/` | ✅ | Crear auto (+ imágenes en el mismo request) |
| PATCH | `/api/cars/{id}/` | ✅ dueño | Editar auto |
| DELETE | `/api/cars/{id}/` | ✅ dueño | Eliminar auto |
| GET | `/api/cars/my_cars/` | ✅ | Mis autos (todos los estados) |
| POST | `/api/cars/{id}/set_status/` | ✅ dueño | Cambiar estado (`disponible`/`reservado`/`vendido`) |
| POST | `/api/cars/{id}/add_images/` | ✅ dueño | Agregar imágenes a un auto existente |
| DELETE | `/api/cars/{id}/images/{img_id}/` | ✅ dueño | Eliminar una imagen |

### Favoritos (`/api/favorites/`)

| Método | Endpoint | Auth | Descripción |
|---|---|---|---|
| GET | `/api/favorites/` | ✅ | Mis favoritos |
| POST | `/api/favorites/toggle/` | ✅ | Agregar/quitar de favoritos |

---

## 💻 Ejemplos con curl

> Reemplazá `ACCESS_TOKEN` por el token que devuelve el login.

### Registro de usuario

```bash
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "juan",
    "email": "juan@example.com",
    "password": "MiPass123!",
    "password2": "MiPass123!",
    "role": "part",
    "city": "Rosario",
    "province": "Santa Fe",
    "phone": "+5493411234567"
  }'
```

### Login

```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username": "juan", "password": "MiPass123!"}'
```

Respuesta:

```json
{
  "access": "eyJhbGciOiJIUzI1NiIs...",
  "refresh": "eyJhbGciOiJIUzI1NiIs...",
  "user": {
    "id": 1,
    "username": "juan",
    "email": "juan@example.com",
    "role": "part",
    "role_display": "Particular",
    "city": "Rosario",
    "province": "Santa Fe"
  }
}
```

### Ver mi perfil

```bash
curl http://localhost:8000/api/auth/me/ \
  -H "Authorization: Bearer ACCESS_TOKEN"
```

### Actualizar mi perfil

```bash
curl -X PATCH http://localhost:8000/api/auth/me/ \
  -H "Authorization: Bearer ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "phone": "+5493419999999",
    "bio": "Vendo autos usados en excelente estado."
  }'
```

### Crear un auto con imágenes (multipart)

```bash
curl -X POST http://localhost:8000/api/cars/ \
  -H "Authorization: Bearer ACCESS_TOKEN" \
  -F "brand=Toyota" \
  -F "model=Corolla" \
  -F "year=2020" \
  -F "mileage=45000" \
  -F "price=15000000" \
  -F "fuel_type=nafta" \
  -F "transmission=automatica" \
  -F "color=Blanco" \
  -F "description=Único dueño, service oficial al día." \
  -F "city=Rosario" \
  -F "province=Santa Fe" \
  -F "uploaded_images=@foto1.jpg" \
  -F "uploaded_images=@foto2.jpg" \
  -F "cover_index=0"
```

### Listar autos disponibles

```bash
curl "http://localhost:8000/api/cars/"
```

### Ver detalle de un auto

```bash
curl http://localhost:8000/api/cars/1/
```

### Editar un auto (solo dueño)

```bash
curl -X PATCH http://localhost:8000/api/cars/1/ \
  -H "Authorization: Bearer ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"price": 14500000, "description": "Bajé el precio, urgente."}'
```

### Ver mis autos

```bash
curl http://localhost:8000/api/cars/my_cars/ \
  -H "Authorization: Bearer ACCESS_TOKEN"
```

### Marcar un auto como vendido

```bash
curl -X POST http://localhost:8000/api/cars/1/set_status/ \
  -H "Authorization: Bearer ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"status": "vendido"}'
```

### Agregar imágenes a un auto existente

```bash
curl -X POST http://localhost:8000/api/cars/1/add_images/ \
  -H "Authorization: Bearer ACCESS_TOKEN" \
  -F "uploaded_images=@foto3.jpg" \
  -F "uploaded_images=@foto4.jpg"
```

### Eliminar una imagen

```bash
curl -X DELETE http://localhost:8000/api/cars/1/images/5/ \
  -H "Authorization: Bearer ACCESS_TOKEN"
```

### Toggle favorito

```bash
curl -X POST http://localhost:8000/api/favorites/toggle/ \
  -H "Authorization: Bearer ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"car_id": 1}'
```

Respuesta (si lo agregó):

```json
{
  "detail": "Auto agregado a favoritos.",
  "is_favorited": true
}
```

### Ver mis favoritos

```bash
curl http://localhost:8000/api/favorites/ \
  -H "Authorization: Bearer ACCESS_TOKEN"
```

---

## 🔍 Filtros y búsqueda

El listado de autos (`GET /api/cars/`) soporta múltiples query params combinables:

### Filtros exactos / parciales

| Param | Ejemplo | Comportamiento |
|---|---|---|
| `brand` | `?brand=Toyota` | Match exacto (case-insensitive) |
| `model` | `?model=Corolla` | Contiene (case-insensitive) |
| `city` | `?city=Rosario` | Match exacto |
| `province` | `?province=Santa Fe` | Match exacto |
| `fuel_type` | `?fuel_type=diesel` | Exacto |
| `transmission` | `?transmission=automatica` | Exacto |
| `status` | `?status=reservado` | Exacto (default: `disponible`) |
| `seller` | `?seller=3` | Por ID de vendedor |

### Rangos

| Param | Ejemplo |
|---|---|
| `year_min` / `year_max` | `?year_min=2018&year_max=2022` |
| `price_min` / `price_max` | `?price_min=1000000&price_max=5000000` |
| `mileage_max` | `?mileage_max=80000` |

### Búsqueda por texto

```bash
curl "http://localhost:8000/api/cars/?search=corolla"
```

Busca en `brand`, `model` y `description`.

### Ordenamiento

```bash
curl "http://localhost:8000/api/cars/?ordering=-price"
```

Campos ordenables: `created_at`, `price`, `year`, `mileage`. Prefijo `-` para descendente.

### Ejemplo combinado

```bash
curl "http://localhost:8000/api/cars/?brand=Toyota&price_min=1000000&price_max=5000000&year_min=2018&ordering=-price&page=1"
```

### Paginación

La respuesta incluye `count`, `next`, `previous` y `results`. Tamaño de página: 12.

```bash
curl "http://localhost:8000/api/cars/?page=2"
```

---

## 👥 Roles de usuario

| Rol | Código | Descripción |
|---|---|---|
| Vendedor particular | `part` | Persona que vende su auto personal |
| Pequeño concesionario | `conc` | Dueño de un lote con varios autos |

El rol se define en el registro y se puede cambiar desde el perfil (`PATCH /api/auth/me/`). Se incluye en el JWT y en la respuesta del login para que el frontend adapte la UI.

---

## 🧠 Decisiones de diseño

- **Usuario custom desde el día uno** (`AUTH_USER_MODEL = 'users.User'`) → evita migraciones dolorosas después.
- **Tres serializers para `Car`** (list / detail / write) → listados livianos, detalle completo, escritura con validaciones.
- **Imágenes en el mismo request de creación** (`uploaded_images` como `ListField`) → el frontend no hace N llamadas.
- **`is_favorited` anotado con `Exists`** → se resuelve en una sola query, sin N+1.
- **Listado público filtra `disponible` por defecto**, pero respeta `?status=` explícito → el vendedor ve sus vendidos en `my_cars`.
- **`set_status` como acción dedicada** → reglas de negocio propias (no reabrir vendidos) fuera del `PATCH` genérico.
- **`toggle` idempotente en favoritos** → el frontend no necesita saber el estado previo.
- **Índices compuestos** en `Car` (`brand+model`, `status+city`, `price`) → filtros rápidos.
- **`select_related` / `prefetch_related`** en todas las vistas y admins → sin N+1.

---

## 🗺 Roadmap

- [ ] Migrar a PostgreSQL en producción
- [ ] Tests automatizados (auth, CRUD, permisos, filtros)
- [ ] Notificaciones por email cuando alguien consulta un auto
- [ ] Sistema de mensajería comprador-vendedor
- [ ] Integración con MercadoPago para destacar publicaciones
- [ ] Frontend (React / Next.js)
- [ ] Deploy en Railway / Render + Docker

---

## 📄 Licencia

MIT © [Tu Nombre]

---

## 🙌 Contribuciones

Este es un proyecto de portfolio. Si encontrás un bug o tenés una sugerencia, abrí un issue o mandá un PR. ¡Gracias!