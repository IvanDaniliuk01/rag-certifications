#!/usr/bin/env bash
# Descarga el modelo de Ollama dentro del contenedor.
# Toma OLLAMA_MODEL del archivo .env (igual que docker-compose).
# Si .env no existe, aborta con instrucciones.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
ENV_FILE="$PROJECT_ROOT/.env"

if [[ ! -f "$ENV_FILE" ]]; then
  echo "[bootstrap] ERROR: no se encontró $ENV_FILE" >&2
  echo "[bootstrap] Creá el archivo con: cp .env.example .env" >&2
  exit 1
fi

# Carga las variables del .env (mismo comportamiento que docker compose).
set -a
# shellcheck disable=SC1090
source "$ENV_FILE"
set +a

: "${OLLAMA_MODEL:?Falta OLLAMA_MODEL en .env}"
CONTAINER="${OLLAMA_CONTAINER:-rag_ollama}"

echo "[bootstrap] Esperando a que Ollama responda..."
for _ in $(seq 1 30); do
  if docker exec "$CONTAINER" ollama list >/dev/null 2>&1; then
    break
  fi
  sleep 2
done

echo "[bootstrap] Pull del modelo: $OLLAMA_MODEL"
docker exec "$CONTAINER" ollama pull "$OLLAMA_MODEL"

echo "[bootstrap] Modelos disponibles:"
docker exec "$CONTAINER" ollama list
