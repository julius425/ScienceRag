#!/usr/bin/env bash
set -euo pipefail

echo "==> Setting up ScienceRAG dev environment"

if ! command -v uv &> /dev/null; then
  echo "ERROR: uv is not installed. Install from https://docs.astral.sh/uv/"
  exit 1
fi

cp -n .env.example .env.local || echo ".env.local already exists, skipping"

uv sync --frozen --dev

uv run pre-commit install

echo "==> Starting Docker services"
docker compose -f docker-compose.local.yml up -d postgres mongo redis qdrant

echo "==> Waiting for services..."
sleep 5

echo "==> Running migrations"
uv run python manage.py migrate

echo "==> Ensuring Qdrant collection"
uv run python manage.py ensure_qdrant_collection

echo ""
echo "Done! Start dev server with:"
echo "  docker compose -f docker-compose.local.yml up"
