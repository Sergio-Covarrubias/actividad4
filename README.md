# MovieStream — modelo documental y demo web

Proyecto académico que modela el dominio **MovieStream** (basado en el ERD relacional de Oracle en `ddl.sql`) en **MongoDB**, puebla datos de prueba y expone una **API REST con FastAPI** consumida por un **frontend mínimo** (HTML, CSS y JavaScript) para listar, crear, editar y eliminar documentos en colecciones clave.

## Captura de pantalla

Vista de la interfaz con la pestaña **Películas**: listado con datos de prueba, filtros por título y género, y acciones de edición y borrado.

![MovieStream: listado de películas con datos de prueba](image.png)

## Qué incluye

- **MODEL.md**: modelo documental (embeber vs referenciar, colecciones, consultas fáciles/difíciles) y respuestas sobre la API/UI (antes en `ANSWERS.md`; ese archivo solo redirige a `MODEL.md`).
- **backend/**: API FastAPI + Motor, CORS con `FRONTEND_URL`, CRUD de **géneros** y **películas** (con géneros y reparto por referencia).
- **backend/seed.py**: borra y vuelve a crear las colecciones con datos coherentes (≥22 películas, 5 géneros, 10 actores, 15 clientes, actividades y ventas).
- **frontend/**: interfaz estática para CRUD en géneros y películas; `config.js` con la URL del API.
- **GitHub Action**: despliegue del contenido de `frontend/` a la rama `gh-pages` (raíz del sitio).

## Stack y por qué

| Pieza | Elección | Motivo |
|-------|-----------|--------|
| Base de datos | MongoDB (Atlas o local) | Actividad orientada a modelo documental; JSON anidado natural para metadatos de película. |
| Driver / async | Motor + FastAPI | Misma corrutina async en rutas y acceso a MongoDB sin bloquear el event loop. |
| API | FastAPI | Contratos claros con Pydantic, documentación OpenAPI automática en `/docs`. |
| Frontend | HTML/CSS/JS sin framework | Requisito de simplicidad y despliegue directo en GitHub Pages. |
| Hosting API | Render (recomendado) | Servicio gratuito adecuado para FastAPI con variable `PORT`. |
| Hosting UI | GitHub Pages | Estático; el Action publica `frontend/` en `gh-pages`. |

## Cómo correrlo desde cero

### 1. MongoDB

Crea un clúster en **MongoDB Atlas** (o usa MongoDB local). Obtén una cadena `DATABASE_URL` tipo:

`mongodb+srv://USUARIO:PASSWORD@HOST/nombre_base?retryWrites=true&w=majority`

El **nombre de la base** debe ir en la ruta (`/nombre_base` antes de `?`), o bien define `MONGODB_DB` en `.env`.

### 2. Backend

```powershell
cd backend
copy .env.example .env
# Edita .env: DATABASE_URL, FRONTEND_URL (origen desde el que abrirás el HTML, p. ej. http://127.0.0.1:5500), ENV=development
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python seed.py
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

**Conexión Atlas / TLS:** el código usa `ServerApi('1')` y el bundle de CA de `certifi` ([`app/mongo_tls.py`](backend/app/mongo_tls.py)). En `requirements.txt` van `pymongo` (compatible con Motor), `dnspython` (necesario para URIs `mongodb+srv://`, equivalente práctico a lo que Atlas documenta como `pymongo[srv]` en versiones anteriores) y `certifi`. Si sigue apareciendo `TLSV1_ALERT_INTERNAL_ERROR`, suele deberse a red con inspección TLS (proxy, antivirus, VPN corporativa) o a un Python/OpenSSL muy antiguo; prueba otra red o actualiza Python y vuelve a ejecutar `pip install -r requirements.txt`.

- Salud: [http://127.0.0.1:8000/api/health](http://127.0.0.1:8000/api/health)
- OpenAPI: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

### 3. Frontend

1. En `frontend/config.js`, deja `window.API_BASE_URL` apuntando al backend (por defecto `http://127.0.0.1:8000`).
2. Abre `frontend/index.html` con un servidor estático (por ejemplo **Live Server** en VS Code) para evitar problemas de CORS con `file://`. El origen debe coincidir con **`FRONTEND_URL`** del backend (mismo esquema, host y puerto).

### 4. Deploy (resumen)

**Render (backend)**

- Root directory: `backend`
- Build: `pip install -r requirements.txt`
- Start: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- Variables de entorno: `DATABASE_URL`, `FRONTEND_URL` (URL pública de tu GitHub Pages, p. ej. `https://usuario.github.io`), `ENV=production`

**GitHub Pages (frontend)**

- En el repositorio: **Settings → Pages → Branch `gh-pages` / root** (la Action crea/actualiza esa rama).
- Tras el primer deploy, edita en el repo (o localmente y vuelve a desplegar) `frontend/config.js` para poner la URL **https** de tu API en Render en `window.API_BASE_URL`.

## Estructura del repositorio

```
actividad4/
├── backend/
│   ├── app/           # FastAPI (main, routers, schemas)
│   ├── seed.py
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── index.html
│   ├── app.js
│   ├── styles.css
│   └── config.js
├── .github/workflows/deploy-frontend.yml
├── ddl.sql
├── image.png          # captura para el README
├── MODEL.md          # incluye respuestas de consigna (API / UI)
├── ANSWERS.md        # redirección a MODEL.md
└── README.md
```

## Licencia / uso

Uso educativo; los datos son ficticios.
