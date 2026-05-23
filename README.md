# 🍽️ Sazón Perú — Chatbot de Restaurantes

Chatbot especializado en los **mejores restaurantes del Perú**, catalogados por plato principal y con direcciones reales obtenidas en tiempo real via **Gemini 2.5 Flash + Google Search**.

## Stack

| Capa | Tecnología |
|---|---|
| Frontend | Streamlit |
| IA | Gemini 2.5 Flash + Google Search Grounding |
| Base de datos | PostgreSQL (historial de chat) |
| Caché | Redis (respuestas por 6 horas) |
| Deploy | Railway |

## Estructura del proyecto

```
├── app.py              # Interfaz Streamlit
├── gemini_client.py    # Cliente Gemini con búsqueda web
├── db.py               # PostgreSQL (historial)
├── cache.py            # Redis (caché de respuestas)
├── Dockerfile          # Para Railway
├── railway.json        # Configuración de deploy
├── docker-compose.yml  # Para desarrollo local
├── requirements.txt
└── .env.example
```

## Desarrollo local

```bash
# 1. Clonar y entrar al proyecto
git clone https://github.com/tu-usuario/restaurantes-peru
cd restaurantes-peru

# 2. Crear archivo de entorno
cp .env.example .env
# Editar .env y poner tu GEMINI_API_KEY

# 3. Levantar con Docker Compose
docker compose up --build

# 4. Abrir http://localhost:8501
```

## Deploy en Railway

### Paso 1 — Crear proyecto

1. Ve a [railway.app](https://railway.app) → **New Project**
2. Selecciona **Deploy from GitHub repo**
3. Conecta este repositorio

### Paso 2 — Agregar servicios de base de datos

En tu proyecto Railway, haz clic en **+ Add Service**:

- **PostgreSQL** → Add → Railway inyecta `DATABASE_URL` automáticamente
- **Redis** → Add → Railway inyecta `REDIS_URL` automáticamente

### Paso 3 — Variables de entorno

En tu servicio de la app (no en PostgreSQL ni Redis), ve a **Variables** y agrega:

```
GEMINI_API_KEY = tu_api_key_de_google_ai_studio
```

`DATABASE_URL` y `REDIS_URL` se conectan automáticamente desde los servicios de Railway.

### Paso 4 — Deploy

Railway detecta el `Dockerfile` y hace el build automáticamente al hacer push a `main`.

## Obtener GEMINI_API_KEY

1. Ve a [aistudio.google.com](https://aistudio.google.com)
2. Crea un proyecto y genera una API Key
3. Asegúrate de tener habilitada la **Grounded Search** (está incluida en Gemini 2.5 Flash)

## Funcionalidades

- 🔍 Búsqueda en tiempo real de restaurantes vía Google Search
- 📍 Direcciones completas (calle, distrito, ciudad)
- 🗂️ Categorías por plato: ceviche, lomo saltado, pollo a la brasa, fusión, etc.
- 🏙️ Filtro por ciudad (Lima, Cusco, Arequipa, y más)
- 💾 Historial persistente en PostgreSQL
- ⚡ Caché Redis de 6 horas para respuestas repetidas
- 🎨 UI estilizada con tema gastronómico peruano
