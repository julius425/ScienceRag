#!/usr/bin/env bash
set -euo pipefail

uv run python manage.py migrate --noinput
uv run python manage.py collectstatic --noinput
uv run python manage.py ensure_qdrant_collection

exec "$@"
