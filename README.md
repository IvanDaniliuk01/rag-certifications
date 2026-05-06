# Prueba técnica — RAG sobre PDF (microservicios)

Agente que responde preguntas sobre certificaciones a partir de un PDF, implementado como un sistema de **microservicios dockerizados** con **arquitectura hexagonal** en cada servicio Python.

- **Vector DB:** Qdrant (imagen oficial)
- **LLM:** Ollama local (`qwen2.5:7b-instruct` por defecto)
- **Embeddings:** `intfloat/multilingual-e5-small` (open source, multilingüe)
- **Frontend:** Vite + React + TypeScript (chat con historial en `localStorage`)

## Entregables de la consigna

| Entregable | Ubicación |
| --- | --- |
| Notebook con la función `answer(pregunta) -> respuesta` | [`notebooks/rag_demo.ipynb`](notebooks/rag_demo.ipynb) |
| Documento breve de diseño | [`docs/informe.md`](docs/informe.md) |
| Video explicativo | (lo graba el autor por separado) |

## Estructura

```
prueba-tecnica-daniliuk-ivan/
├── docs/
│   └── AWS-ML.pdf                # PDF de ejemplo (entrada del RAG)
├── services/
│   ├── embedding-service/        # FastAPI + sentence-transformers (hex)
│   ├── ingestion-service/        # PDF → chunks → embed → Qdrant (hex)
│   ├── rag-service/              # API pública: pregunta → respuesta + citas (hex)
│   └── web-ui/                   # frontend React + TS (chat con localStorage)
├── notebooks/
│   └── rag_demo.ipynb            # demo de la función answer() (entregable)
├── scripts/
│   └── bootstrap_ollama.sh       # `ollama pull` post-up
├── docker-compose.yml
├── .env.example
└── README.md
```

## Requisitos

- Docker + Docker Compose
- ~4 GB libres en disco (modelo Ollama + cache de Hugging Face)
- (Opcional) Python 3.11+ y `httpx` si querés correr el notebook fuera de un contenedor

## Paso 1 — Crear el archivo `.env` (OBLIGATORIO)

> ⚠ **Antes de levantar nada**, copiá el template a `.env`. Todas las variables (modelos, colecciones, top-k, CORS, frontend URL) se leen desde ahí. Si falta `.env` o le falta alguna variable, `docker compose up` y el script de bootstrap **abortan con un mensaje claro indicando cuál falta** — no hay valores por defecto silenciosos.

```bash
cp .env.example .env
```

Si querés cambiar el modelo de Ollama, la dimensión de embeddings o cualquier otra cosa, editá `.env` antes de seguir.

## Paso 2 — Levantar el stack

```bash
docker compose up -d --build
./scripts/bootstrap_ollama.sh        # descarga el modelo en Ollama (1ª vez ~2 GB; lee .env)
```

La primera vez, `embedding-service` también descarga el modelo de Hugging Face (~118 MB). Lo verás en sus logs.

## Healthchecks

```bash
curl http://localhost:6333/healthz                 # qdrant
curl http://localhost:11434/api/tags               # ollama
curl http://localhost:8001/health                  # embedding-service
curl http://localhost:8002/health                  # ingestion-service
curl http://localhost:8003/health                  # rag-service
```

## Ingesta del PDF

El directorio `docs/` está montado como `/data` (read-only) en el `ingestion-service`:

```bash
curl -X POST http://localhost:8002/ingest/path \
  -H "Content-Type: application/json" \
  -d '{"path": "/docs/AWS-ML.pdf"}'
```

Respuesta esperada: `{"chunks": <N>, "collection": "certifications", "source": "AWS-ML.pdf"}`. La operación es idempotente (IDs `uuid5` deterministas).

## Hacer preguntas

### Por API

```bash
curl -X POST http://localhost:8003/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "¿Cuál es la puntuación mínima para aprobar?"}'
```

### Por web

Abrir `http://localhost:8080` en el browser. El chat persiste el historial en `localStorage` y lo envía en cada request al `rag-service`.

### Por notebook

```bash
pip install httpx jupyterlab
jupyter lab notebooks/rag_demo.ipynb
```

## Variables de entorno

Todas las variables se leen de `.env` (obligatorio). El template está en `.env.example`. `docker-compose.yml` usa la sintaxis `${VAR:?...}`, así que **falla al levantar si alguna no está definida** — no hay valores por defecto silenciosos.

| Variable | Default en `.env.example` | Descripción |

| --- | --- | --- |
| `EMBEDDING_MODEL` | `intfloat/multilingual-e5-small` | Modelo de sentence-transformers. |
| `EMBED_DIM` | `384` | Dim del modelo (debe coincidir con `EMBEDDING_MODEL`). |
| `OLLAMA_MODEL` | `qwen2.5:7b-instruct` | Modelo de Ollama. |
| `QDRANT_COLLECTION` | `certifications` | Nombre de la colección en Qdrant. |
| `CHUNK_SIZE` / `CHUNK_OVERLAP` | `350` / `120` | Configuración del splitter. |
| `TOP_K` | `8` | Cantidad de chunks recuperados por pregunta. |
| `CORS_ALLOW_ORIGINS` | `http://localhost:8080` | Orígenes permitidos por el `rag-service`. |
| `VITE_RAG_URL` | `http://localhost:8003` | URL del `rag-service` que el frontend consume (build-time). |

## Notas

- **Tiempo de respuesta**: con `qwen2.5:7b` en CPU, una pregunta tarda 30-60 s (si querés algo más rápido a costa de calidad, cambiá `OLLAMA_MODEL` a `qwen2.5:3b-instruct` en `.env`). Si tenés GPU NVIDIA y querés acelerar, el repo de Ollama documenta el flag `--gpus=all` en `docker run` (habría que adaptarlo en `docker-compose.yml`).
- **Calidad de respuestas**: la consigna explícita "no se va a evaluar la calidad de las respuestas". Acá lo que se valida es el pipeline (PDF → chunks → embeddings → Qdrant → retrieve → LLM).
- **Cambiar de LLM**: cambiar Ollama por Anthropic / OpenAI / Bedrock requiere solo escribir un nuevo adapter de `LlmPort` y cablearlo en `bootstrap.py`. El caso de uso (`AnswerQuestionUseCase`) no se modifica.

## Tear-down

```bash
docker compose down -v   # -v borra volúmenes (modelos descargados, datos de Qdrant)
```
