# Manual técnico de Angie IA

Guía para instalar, configurar, ejecutar y probar el backend y el frontend de
Angie IA desde una copia limpia del repositorio. Los comandos se ejecutan desde
la carpeta indicada en cada paso.

Para obtener el código, clona el repositorio y entra en su raíz:

```bash
git clone https://github.com/angieleal12/Agente_inteligente-IDEAD.git
cd Agente_inteligente-IDEAD
```

## 1. Descripción general y arquitectura

Angie IA es un asistente virtual para orientar a docentes en el uso de **Tu Aula
Virtual - IDEAD**, especialmente en la configuración de foros y recursos de
archivo. El frontend React envía las consultas como JSON a la API FastAPI. El
backend obtiene de PostgreSQL las intenciones, patrones y configuración de
soporte; el clasificador TF-IDF de scikit-learn predice la intención y el
orquestador aplica el contexto de la conversación.

```mermaid
flowchart LR
    U[Docente en navegador] -->|HTTP / JSON| F[React + Vite :5173]
    F -->|/api/chat| A[FastAPI + Uvicorn :8000]
    A --> O[Orquestador e historial]
    O --> N[Clasificador TF-IDF]
    N -->|intenciones y patrones| P[(PostgreSQL 16 + pgvector)]
    A -->|consultas pendientes y soporte| P
```

En desarrollo, Vite usa `http://localhost:5173` y el backend
`http://localhost:8000`. Las rutas principales de la API son `/api/health` y
`/api/chat`. La documentación interactiva de FastAPI está disponible en
`/docs` mientras `ENTORNO` no sea `produccion`.

## 2. Requisitos previos

| Herramienta | Versión para reproducir este entorno | Observaciones |
|---|---:|---|
| Python | 3.14.4 | Versión comprobada en el entorno de trabajo. El repositorio no declara `requires-python`, así que no establece una versión mínima oficial. |
| Node.js | 22.22.1 | Versión comprobada y recomendada. Los motores de las dependencias del lockfile permiten Node 20.19.x, Node 22.13.x o posterior dentro de 22.x, o Node 24 o posterior. |
| npm | 9.2.0 | Versión comprobada; `package-lock.json` usa lockfile versión 3. |
| PostgreSQL | 16 | El servicio Docker usa `pgvector/pgvector:pg16`; incluye la extensión `vector` que crea `database/init.sql`. |
| Git | 2.53.0 | Versión comprobada. El proyecto no fija una versión mínima de Git. |
| Docker Compose | Compose v2 | Solo es necesario si se usa la alternativa Docker para PostgreSQL. |

Las versiones de Python y Git no están fijadas como requisito en un archivo de
configuración del proyecto; las indicadas son las comprobadas en este entorno.
Las dependencias Python sí están fijadas en
[`backend-agente-idead/requirements.txt`](backend-agente-idead/requirements.txt).
Las dependencias JavaScript se describen en `package.json` y se resuelven con
`package-lock.json` (Vite fijado en el lockfile: 8.3.8).

Comprueba las herramientas instaladas:

```text
python --version             # Windows; si no existe, prueba: py --version
python3 --version            # Linux/macOS
node --version
npm --version
git --version
docker compose version       # si usarás Docker
psql --version               # si instalarás PostgreSQL directamente
```

En Windows, `py -3.14 --version` permite comprobar específicamente Python 3.14.
Si se usa Docker, también se puede consultar PostgreSQL una vez iniciado el
servicio:

```bash
docker compose exec postgres_idead psql --version
```

## 3. Estructura del proyecto

```text
.
├── MANUAL_TECNICO.md
├── requirements.txt                 # Dependencias raíz; para la API usa el archivo del backend
├── backend-agente-idead/
│   ├── main.py                      # Construcción de FastAPI, CORS y rutas
│   ├── requirements.txt             # Dependencias Python fijadas
│   ├── corpus_moodle.json           # Intenciones, patrones y soporte inicial
│   ├── docker-compose.yml           # PostgreSQL 16 con pgvector
│   ├── database/
│   │   ├── init.sql                 # Extensión y esquema de la base de datos
│   │   └── migrar_json.py           # Sincroniza el corpus JSON con PostgreSQL
│   ├── api/admin.py                 # Rutas del panel administrativo
│   ├── dominio/
│   │   ├── entidades.py             # Entidades y DTO de la API
│   │   ├── historial.py             # Historial y tema de la conversación
│   │   └── puertos/                 # Interfaces de repositorios
│   ├── infraestructura/
│   │   ├── base_datos.py            # Pool de conexiones PostgreSQL
│   │   └── adaptadores/             # Repositorios PostgreSQL
│   ├── servicios/
│   │   ├── motor_nlp.py             # Clasificador TF-IDF
│   │   ├── orquestador.py           # Flujo del chat y escalamiento
│   │   ├── repositorio.py           # Lectura local del corpus JSON
│   │   └── ...                      # Autenticación, seguridad, correo y aprendizaje
│   ├── scripts/crear_admin.py       # Alta interactiva del primer administrador
│   └── test_agente.py               # Pruebas automatizadas del backend
└── frontend-agente-idead/
    ├── package.json                 # Scripts y dependencias de React/Vite
    ├── package-lock.json            # Versiones resueltas de npm
    ├── vite.config.js               # Configuración de Vite
    └── src/
        ├── App.jsx                  # Rutas del chat y del panel
        ├── api/                     # Peticiones HTTP al backend
        └── features/
            ├── chat/                # Chat, entrada, mensajes y tarjeta de soporte
            ├── admin/               # Login, recuperación y administración
            └── shared/              # Tema, logos y avatar
```

`servicios/motor_nlp.py` transforma texto en vectores TF-IDF y compara la
consulta con los patrones del corpus. `servicios/orquestador.py` coordina la
predicción, el contexto reciente y las respuestas de escalamiento.
`infraestructura/adaptadores/postgres_repositorio.py` carga intenciones y
patrones desde PostgreSQL al iniciar la API. El estado conversacional se
mantiene en memoria del proceso; no se comparte entre procesos distintos.

En el frontend, `src/features/chat/ChatPage.jsx` compone la bienvenida y la
pantalla del chat; `useChatAgente.js` mantiene el estado de mensajes y
`src/api/agenteService.js` consume la API. `TarjetaSoporte.jsx` presenta los
datos de contacto cuando el backend escala una consulta.

## 4. Configuración de PostgreSQL

### Opción recomendada: Docker Compose

1. Instala Docker Desktop (Windows/macOS) o Docker Engine y el complemento
   Docker Compose v2 (Linux).
2. Desde la raíz del repositorio, copia la plantilla del backend:

   **PowerShell**

   ```powershell
   Copy-Item backend-agente-idead/.env.example backend-agente-idead/.env
   ```

   **Linux/macOS**

   ```bash
   cp backend-agente-idead/.env.example backend-agente-idead/.env
   ```

3. Edita `backend-agente-idead/.env`. Cambia `POSTGRES_PASSWORD` y
   `JWT_SECRET_KEY` por valores locales propios. La clave JWT debe tener al
   menos 32 caracteres. Para generar una clave aleatoria:

   ```bash
   python -c "import secrets; print(secrets.token_urlsafe(48))"
   ```

   No compartas ni subas el `.env` al repositorio.
4. Inicia PostgreSQL desde la carpeta del backend:

   ```bash
   cd backend-agente-idead
   docker compose up -d postgres_idead
   docker compose ps
   ```

   Compose crea la base configurada por `POSTGRES_DB`, con el usuario y la
   contraseña definidos en el mismo `.env`. El contenedor publica PostgreSQL
   únicamente en `127.0.0.1:5432`.
5. En una base nueva, PostgreSQL ejecuta `database/init.sql` durante la primera
   inicialización del volumen. Ese script crea las tablas y configura soporte.
   El `init.sql` incluye `CREATE EXTENSION vector`, por lo que la imagen
   `pgvector/pgvector:pg16` es la opción recomendada. Los scripts de
   inicialización de Docker no se vuelven a ejecutar automáticamente sobre un
   volumen que ya existe.

### Instalación manual de PostgreSQL

Usa PostgreSQL 16 con la extensión pgvector instalada. Abre `psql` como un
usuario administrador:

```bash
psql -U postgres -h localhost -p 5432
```

En el prompt de `psql`, crea el usuario y la base de datos (sustituye el
marcador de contraseña por una clave local; no la escribas en documentación
compartida):

```sql
CREATE USER idead_admin WITH PASSWORD 'CAMBIAR_POR_UNA_CLAVE_LOCAL';
CREATE DATABASE agente_idead_db OWNER idead_admin;
```

Después de ejecutar esas sentencias en la consola `psql`, sal con `\q`.
Luego, desde `backend-agente-idead`, aplica el esquema:

```bash
psql -h localhost -p 5432 -U idead_admin -d agente_idead_db -f database/init.sql
```

Si tu usuario o base tienen otros nombres, usa los mismos valores en
`backend-agente-idead/.env`. El usuario configurado debe poder crear la
extensión pgvector y las tablas indicadas en `database/init.sql`.

### Variables de entorno del backend

`backend-agente-idead/.env.example` contiene una plantilla segura. Las variables
que consume el backend son:

| Variable | Uso | Valor local típico |
|---|---|---|
| `POSTGRES_USER` | Usuario de la base; requerido por Compose. | `idead_admin` |
| `POSTGRES_PASSWORD` | Clave de PostgreSQL; obligatoria para el backend y Compose. | Una clave local propia |
| `POSTGRES_DB` | Base de datos; requerido por Compose. | `agente_idead_db` |
| `POSTGRES_HOST` | Host visto por el backend. | `localhost` |
| `POSTGRES_PORT` | Puerto PostgreSQL. | `5432` |
| `JWT_SECRET_KEY` | Secreto para JWT; obligatorio y mínimo 32 caracteres. | Genera uno localmente |
| `JWT_EXPIRE_MINUTES` | Vigencia de tokens JWT. | `60` |
| `ENTORNO` | Controla el modo y la disponibilidad de `/docs`. | `desarrollo` |
| `ORIGENES_PERMITIDOS` | Orígenes CORS permitidos, separados por coma. | `http://localhost:5173` |
| `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD` | Envío de correo para recuperación de contraseña. | Opcional para iniciar el chat; se requiere al enviar correos |
| `GEMINI_API_KEY` | Clave para `servicios/clasificador_gemini.py`. | No se usa en el arranque normal de `main.py`, que instancia TF-IDF |

La migración se ejecuta **después** de crear el esquema y arrancar la base.
Desde `backend-agente-idead`, con el entorno virtual activado, sincroniza el
contenido de `corpus_moodle.json`:

```bash
python -m database.migrar_json
```

El script reemplaza los patrones de las intenciones existentes y sincroniza las
intenciones con el JSON; úsalo cuando quieras volver a sincronizar ese corpus.
Comprueba que la salida indique `Migración exitosa` y el número de intenciones
y patrones cargados. El script captura errores y los imprime; por ello, no te
bases únicamente en el código de salida del proceso.

## 5. Instalación y ejecución del backend

### Windows — PowerShell

```powershell
cd backend-agente-idead
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install pytest
```

Si PowerShell impide activar el entorno, permite scripts solo para la sesión
actual y vuelve a activarlo:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### Windows — CMD

```bat
cd backend-agente-idead
py -3.14 -m venv .venv
.venv\Scripts\activate.bat
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install pytest
```

### Linux/macOS

```bash
cd backend-agente-idead
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install pytest
```

Si tu comando de Python 3.14 tiene otro nombre, verifica primero su versión y
úsalo para crear el entorno. Activa el entorno virtual cada vez que abras una
nueva terminal. `pytest` se instala aparte porque no está incluido en el
`requirements.txt` del backend.

Antes de arrancar la API, asegúrate de que:

- `backend-agente-idead/.env` existe y contiene una contraseña PostgreSQL y un
  `JWT_SECRET_KEY` válido.
- PostgreSQL está activo, el esquema se inicializó y se ejecutó la migración.
- La terminal sigue ubicada en `backend-agente-idead`.

Arranca FastAPI con Uvicorn:

```bash
python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

URLs locales:

- API de salud: <http://localhost:8000/api/health>
- Documentación interactiva: <http://localhost:8000/docs>
- ReDoc: <http://localhost:8000/redoc>

`/docs` y `/redoc` se desactivan si `ENTORNO=produccion`. Para detener el
servidor, usa `Ctrl+C`.

El panel administrativo es opcional para usar el chat. Si también quieres
probarlo, crea el primer administrador desde `backend-agente-idead`, con la
base activa y el entorno virtual configurado:

```bash
python -m scripts.crear_admin
```

El script pide nombre, correo y contraseña de forma interactiva. La
configuración SMTP es necesaria únicamente cuando se envía un correo de
recuperación de contraseña.

## 6. Instalación y ejecución del frontend

Abre otra terminal; deja el backend activo. Desde la raíz del repositorio:

**PowerShell**

```powershell
cd frontend-agente-idead
Copy-Item .env.example .env
npm install
npm run dev
```

**Linux/macOS**

```bash
cd frontend-agente-idead
cp .env.example .env
npm install
npm run dev
```

`VITE_API_URL` es opcional: en desarrollo, el código usa
`http://localhost:8000/api` como valor por defecto. La plantilla
`frontend-agente-idead/.env.example` define esa misma dirección. Si el backend
usa otra URL o puerto, actualiza `VITE_API_URL` y reinicia Vite. El servidor de
desarrollo abre normalmente en <http://localhost:5173>; si ese puerto está
ocupado, Vite puede seleccionar otro.

Para validar y generar los archivos optimizados de producción:

```bash
npm run lint
npm run build
```

El resultado de producción queda en `frontend-agente-idead/dist/`. En
producción, el valor predeterminado de API es `/api`; el servidor web o proxy
que publique el frontend debe reenviar esa ruta al backend. No se configura un
proxy de producción en `vite.config.js`.

## 7. Verificación y pruebas automatizadas

Con el entorno virtual activo, ejecuta desde `backend-agente-idead`:

```bash
python -m pytest -q
```

El proyecto contiene pruebas en `test_agente.py`; no existe un script de tests
del frontend. Desde `frontend-agente-idead`, valida lint y build:

```bash
npm run lint
npm run build
```

También puedes comprobar el backend sin abrir Swagger:

```bash
curl http://localhost:8000/api/health
```

Consultas sugeridas para probar el chat en el navegador:

1. `¿Cómo configuro la calificación?` — debe contestar sobre calificaciones
   del foro.
2. `Para qué son las marcas en los foros` — debe responder sobre marcas y
   conservar el tema foro.
3. `¿Cómo subo un archivo al curso?` y luego `ajustes comunes del módulo` —
   la segunda consulta debe usar el contexto del archivo. También puedes probar
   `restricción de acceso`.
4. Envía dos consultas claramente fuera de alcance seguidas — tras el segundo
   intento debe aparecer la tarjeta con los canales de soporte.

## 8. Solución de problemas frecuentes

### Puerto ocupado

- Backend: arranca con `python -m uvicorn main:app --reload --port 8001`.
  Después configura `VITE_API_URL=http://localhost:8001/api` en el frontend y
  `ORIGENES_PERMITIDOS=http://localhost:5173` en el backend.
- Frontend: usa `npm run dev -- --port 5174` y permite ese origen en el backend:
  `ORIGENES_PERMITIDOS=http://localhost:5174`.
- PostgreSQL: el contenedor publica el puerto local `5432`; si ya lo ocupa otro
  servicio, cambia el puerto publicado en `docker-compose.yml` y ajusta
  `POSTGRES_PORT` en el backend.

Reinicia los procesos después de cambiar `.env`.

### Error de conexión a PostgreSQL

Comprueba `docker compose ps` y, desde `backend-agente-idead`,
`docker compose logs postgres_idead`. Verifica que host, puerto, usuario, clave
y base coincidan entre `.env` y PostgreSQL. Si el backend corre en el host, el
host es `localhost`; no uses el nombre del servicio Compose como host desde el
host local. Comprueba también que se ejecutaron `init.sql` y
`python -m database.migrar_json`.

### Entorno virtual no activado

Si `uvicorn`, `pytest` o una dependencia no se encuentra, activa el entorno
virtual en esa terminal y usa `python -m ...`. Para Windows, consulta la
sección de PowerShell/CMD; para Linux/macOS, usa `source .venv/bin/activate`.

### Error CORS en el navegador

El origen debe coincidir exactamente con la URL del frontend, incluyendo
protocolo y puerto (por ejemplo, `http://localhost:5173`). Establécelo en
`ORIGENES_PERMITIDOS` y reinicia Uvicorn. Si Vite cambió automáticamente a
5174, permite también ese puerto.

### `ModuleNotFoundError`

Ejecuta los comandos desde `backend-agente-idead`, activa el entorno virtual e
instala `requirements.txt`. Inicia la API desde esa misma carpeta para que
Python encuentre `main.py` y el módulo `database`. Si el error persiste,
confirma que `python` y `pip` pertenecen al entorno activo:

```bash
python --version
python -m pip --version
```

### La API inicia, pero no hay intenciones o no aparece `/docs`

Confirma que se cargó el corpus con `python -m database.migrar_json`.
`/docs` no está disponible cuando `ENTORNO=produccion`; usa `desarrollo` para
trabajo local. Si el proceso falla al importar `main`, comprueba primero las
variables obligatorias `POSTGRES_PASSWORD` y `JWT_SECRET_KEY`.
