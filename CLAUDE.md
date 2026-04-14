# Claude Code — Project Rules for scienceRAG

## Project Overview

Production-grade RAG system for scientific papers on "LLM for Raman Spectroscopy Analysis".
Built with Django + Django Ninja, domain-driven architecture.

## Architecture

```
src/
  core/           — shared kernel: base models, exceptions, value objects, interfaces
  papers/         — domain: paper ingestion, chunking, MongoDB storage
  embeddings/     — domain: embedding generation (OpenAI abstraction)
  retrieval/      — domain: Qdrant vector search
  rag/            — domain: RAG pipeline, LLM abstraction, query handling
  users/          — domain: auth, API keys
  api/            — Django Ninja routers, assembled from domain schemas
config/           — Django settings split by environment
```

## Mandatory Rules

### Code Style
- Python 3.14, ruff for linting/formatting, mypy for type checking
- No `# type: ignore` without an explanatory comment
- No bare `except:` — always catch specific exceptions
- f-strings only, no `.format()` or `%`
- All public functions/methods must have type annotations
- No stray print() — use structlog
- Line length: 88 (ruff default)

### Django
- Use Django Ninja for all API endpoints — no DRF
- Schema = Pydantic model in `schemas.py` per domain
- Business logic lives in `services.py`, not in views/endpoints
- Django ORM for PostgreSQL, MongoEngine/Motor for MongoDB
- Never put business logic in serializers or models

### Domain Architecture
- Each domain package: `models.py`, `services.py`, `schemas.py`, `repositories.py`, `tasks.py` (if async needed)
- Domains must not import from each other directly — use interfaces from `core/`
- `api/` assembles routers from domain schemas/services

### LLM / Embeddings
- All LLM calls go through `rag/llm/providers/` with a common `BaseLLMProvider` interface
- All embedding calls go through `embeddings/providers/` with a common `BaseEmbeddingProvider` interface
- Provider is selected via `LLM_PROVIDER` and `EMBEDDING_PROVIDER` env vars
- Never hardcode model names — read from settings

### Environment & Secrets
- `.env.local`, `.env.staging`, `.env.prod` — never commit any `.env.*` with real secrets
- Use `django-environ` or `pydantic-settings` for config loading
- All secrets via environment variables only

### Docker
- `docker-compose.local.yml` — includes hot-reload, debug tools, no resource limits
- `docker-compose.staging.yml` — mirrors prod, with staging secrets
- `docker-compose.prod.yml` — hardened, resource limits, health checks
- Use official `ghcr.io/astral-sh/uv` base image pattern from uv docs

### Testing
- Unit tests in `tests/unit/` mirroring domain structure
- Integration tests in `tests/integration/`
- Use `pytest` + `pytest-django`
- Mock external services (OpenAI, Qdrant, MongoDB) in unit tests
- `conftest.py` per test directory for fixtures
- Minimum coverage target: 80%

### Git / Pre-commit
- Pre-commit hooks: ruff (lint+format), mypy, pytest (fast unit tests only)
- Commit messages: `type(scope): message` — feat, fix, refactor, test, docs, chore
- No direct commits to `main` or `develop` — use feature branches

### When Modifying This Project
1. Read the relevant domain's `services.py` and `repositories.py` before changing anything
2. Run `uv run pytest tests/unit/` before proposing changes
3. Check that new endpoints are registered in `api/router.py`
4. After adding a new provider, add it to the provider factory and document in `.env.example`
5. Any new env variable must be added to `.env.example` with a description comment
6. New Celery tasks must have `bind=True` and retry logic
7. MongoDB document models live in `papers/documents.py` (MongoEngine)

### What NOT to Do
- Do not add extra comments explaining obvious code
- Do not add `TODO` comments — create a ticket instead
- Do not duplicate logic between `services.py` and `tasks.py`
- Do not use `Model.objects.all()` without pagination in API endpoints
- Do not store embeddings in PostgreSQL — Qdrant only
- Do not call LLM providers directly from endpoints — always via service layer
- Do not create new files for one-time scripts — use management commands

## Key Files Reference

| File | Purpose |
|------|---------|
| `src/core/interfaces.py` | Base interfaces for LLM/embedding providers |
| `src/core/exceptions.py` | Domain exceptions hierarchy |
| `src/rag/services.py` | Main RAG pipeline orchestration |
| `src/papers/services.py` | Paper ingestion and chunking |
| `src/embeddings/services.py` | Embedding generation |
| `src/retrieval/services.py` | Qdrant search |
| `config/settings/base.py` | Base Django settings |
| `api/router.py` | Top-level API router assembly |

## Running Locally

```bash
cp .env.example .env.local
docker compose -f docker-compose.local.yml up -d
uv run python manage.py migrate
uv run python manage.py createsuperuser
uv run python manage.py runserver
```

## Running Tests

```bash
uv run pytest tests/unit/ -v
uv run pytest tests/integration/ -v --reuse-db
uv run pytest --cov=src --cov-report=term-missing
```