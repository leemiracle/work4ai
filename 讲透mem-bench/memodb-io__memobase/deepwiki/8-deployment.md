<!-- source: DeepWiki mcp.deepwiki.com · repo memodb-io/memobase · page 8 Deployment · fetched 2026-11-18 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yaml](.github/workflows/publish.yaml)
- [setup.py](setup.py)
- [src/server/.env.example](src/server/.env.example)
- [src/server/api/.python-version](src/server/api/.python-version)
- [src/server/api/Dockerfile](src/server/api/Dockerfile)
- [src/server/api/config.yaml.example](src/server/api/config.yaml.example)
- [src/server/api/example_config/ollama_embedding/config.yaml](src/server/api/example_config/ollama_embedding/config.yaml)
- [src/server/api/memobase_server/controllers/user.py](src/server/api/memobase_server/controllers/user.py)
- [src/server/api/memobase_server/llms/embeddings/__init__.py](src/server/api/memobase_server/llms/embeddings/__init__.py)
- [src/server/api/memobase_server/llms/embeddings/lmstudio_embedding.py](src/server/api/memobase_server/llms/embeddings/lmstudio_embedding.py)
- [src/server/api/memobase_server/llms/embeddings/ollama_embedding.py](src/server/api/memobase_server/llms/embeddings/ollama_embedding.py)
- [src/server/api/memobase_server/llms/embeddings/utils.py](src/server/api/memobase_server/llms/embeddings/utils.py)
- [src/server/api/tests/test_controller.py](src/server/api/tests/test_controller.py)
- [src/server/docker-compose.yml](src/server/docker-compose.yml)
- [src/server/readme.md](src/server/readme.md)

</details>



This page provides an overview of deploying Memobase in production and development environments. It covers system prerequisites, deployment architecture, configuration requirements, and the startup validation process. For detailed instructions on specific deployment methods, see [Docker Deployment](#8.1). For comprehensive configuration options, see [Configuration Guide](#8.2). For database setup details, see [Database Setup and Migrations](#8.3). For embedding service configuration, see [Embedding Service Configuration](#8.4).

## Overview

Memobase is a FastAPI-based server application that requires several external dependencies and can be deployed in multiple configurations. The deployment process involves setting up the core application, configuring external services, initializing the database, and validating the system on startup.

## Deployment Architecture

```mermaid
graph TB
    subgraph "Deployment_Environment"
        CONFIG_FILE["config.yaml<br/>(Memory, LLM, Embedding)"]
        ENV_FILE[".env<br/>(Service settings)"]
    end
    
    subgraph "Memobase_Core"
        FASTAPI["FastAPI Application<br/>src/server/api/api.py"]
        STARTUP["Startup Validation<br/>check_embedding_sanity<br/>init_redis_pool"]
    end
    
    subgraph "Required_Infrastructure"
        POSTGRES["PostgreSQL<br/>pgvector/pgvector:pg17"]
        REDIS["Redis<br/>redis:7.4"]
    end
    
    subgraph "External_Services"
        LLM_SERVICE["LLM API<br/>OpenAI-Compatible"]
        EMBED_SERVICE["Embedding API<br/>OpenAI, Jina, Ollama, LMStudio"]
    end
    
    CONFIG_FILE --> FASTAPI
    ENV_FILE --> FASTAPI
    
    FASTAPI --> STARTUP
    
    STARTUP --> POSTGRES
    STARTUP --> REDIS
    
    FASTAPI --> POSTGRES
    FASTAPI --> REDIS
    FASTAPI --> LLM_SERVICE
    FASTAPI --> EMBED_SERVICE
```

**Sources:** [src/server/readme.md:18-67](), [src/server/docker-compose.yml:1-60](), [src/server/api/memobase_server/llms/embeddings/__init__.py:22-37]()

## Prerequisites

### System Requirements

| Component | Requirement | Notes |
|-----------|-------------|-------|
| **Python** | 3.12 | Specified in `.python-version` and Dockerfile [src/server/api/.python-version:1-1](), [src/server/api/Dockerfile:1-1]() |
| **Docker** | Latest | Required for `docker-compose` deployment [src/server/readme.md:50-51]() |
| **PostgreSQL** | 17 with pgvector | Stores users, profiles, events with vector embeddings [src/server/docker-compose.yml:4-4]() |
| **Redis** | 7.4 | Used for caching and background job queues [src/server/docker-compose.yml:23-23]() |

**Sources:** [src/server/api/.python-version:1-1](), [src/server/api/Dockerfile:1-1](), [src/server/docker-compose.yml:4-23]()

### External Service Requirements

Memobase requires at least one LLM API for processing memory data. The embedding API is optional but required for event search functionality.

**LLM API (Required):**
- OpenAI-compatible API endpoint.
- Can be OpenAI, vLLM, Ollama, etc. [src/server/readme.md:31-31]()
- Configured via `llm_api_key` and `llm_base_url` (or env `MEMOBASE_LLM_API_KEY`). [src/server/readme.md:31-31]()

**Embedding API (Optional):**
- Required only if `enable_event_embedding: true` in `config.yaml`. [src/server/readme.md:32-32]()
- Supported providers: `openai`, `jina`, `ollama`, `lmstudio`. [src/server/api/memobase_server/llms/embeddings/__init__.py:16-16]()
- Configured via `embedding_provider` in `config.yaml`. [src/server/api/memobase_server/llms/embeddings/__init__.py:17-19]()

**Sources:** [src/server/readme.md:29-32](), [src/server/api/memobase_server/llms/embeddings/__init__.py:16-19]()

## Deployment Options

### Docker Compose (Recommended)

The simplest deployment method using Docker Compose, which includes PostgreSQL and Redis:

```bash
cd src/server
cp .env.example .env
cp ./api/config.yaml.example ./api/config.yaml
# Edit .env and config.yaml with your settings
docker-compose build && docker-compose up
```

**Sources:** [src/server/readme.md:50-63](), [src/server/docker-compose.yml:1-60]()

### Standalone Docker Container

Deploy only the Memobase core when you have existing PostgreSQL and Redis infrastructure:

```bash
docker pull ghcr.io/memodb-io/memobase:latest
docker run --env-file env.list \
  -v ./api/config.yaml:/app/config.yaml \
  -p 8019:8000 \
  ghcr.io/memodb-io/memobase:main
```

**Sources:** [src/server/readme.md:69-84]()

### Development Deployment

For local development with hot-reload:

```bash
# Start infrastructure
sh script/up-dev.sh

# In a new terminal
cd ./api
uv sync
uv run pytest  # Verify setup
uv run -m fastapi dev --port 8019
```

**Sources:** [src/server/readme.md:88-96]()

## Configuration System

Memobase uses a dual configuration system where environment variables can override `config.yaml` settings.

```mermaid
graph LR
    YAML["config.yaml<br/>Memory & AI settings"]
    ENV[".env file<br/>Service settings"]
    OVERRIDE["Environment Variables<br/>MEMOBASE_* prefix"]
    
    CONFIG["CONFIG Object<br/>memobase_server.env.CONFIG"]
    
    YAML --> CONFIG
    ENV --> CONFIG
    OVERRIDE --> CONFIG
    
    CONFIG --> APP["Application Runtime"]
```

### config.yaml

Contains memory processing, LLM, and embedding configurations:
- LLM settings: `llm_api_key`, `llm_base_url`, `best_llm_model`. [src/server/readme.md:25-25]()
- Embedding settings: `embedding_provider`, `embedding_api_key`, `embedding_model`, `embedding_dim`. [src/server/readme.md:26-26]()
- Memory settings: `max_pre_profile_token_size`, `additional_user_profiles`. [src/server/readme.md:27-27]()

**Sources:** [src/server/readme.md:20-27]()

### Environment Variables

Service-level configuration in `.env`:
- `DATABASE_URL` and `REDIS_URL`. [src/server/docker-compose.yml:41-42]()
- `ACCESS_TOKEN` and `PROJECT_ID`. [src/server/docker-compose.yml:43-44]()

All `config.yaml` settings can be overridden with environment variables prefixed with `MEMOBASE_`:
- `MEMOBASE_LLM_API_KEY`
- `MEMOBASE_LLM_BASE_URL`

**Sources:** [src/server/readme.md:44-46](), [src/server/.env.example:1-19]()

## Database Requirements

### PostgreSQL with pgvector

Memobase requires PostgreSQL with the `pgvector` extension (image `pgvector/pgvector:pg17`) for vector similarity search on event embeddings. [src/server/docker-compose.yml:4-4]()

**Database Migrations:**

Memobase uses `alembic` for database migrations. To migrate your current DB to the latest schema:

```bash
pip install alembic
cd api
# Modify alembic.ini with your sqlalchemy.url
alembic upgrade head
```

**Sources:** [src/server/readme.md:100-118](), [src/server/docker-compose.yml:4-4]()

## Embedding Service Configuration

Memobase supports multiple embedding providers through a factory pattern defined in `src/server/api/memobase_server/llms/embeddings/__init__.py`. [src/server/api/memobase_server/llms/embeddings/__init__.py:16-16]()

### Supported Providers

| Provider | Factory Function | Client Instance |
|----------|------------------|-----------------|
| `openai` | `openai_embedding` | `get_openai_async_client_instance` |
| `jina` | `jina_embedding` | `get_jina_async_client_instance` |
| `lmstudio` | `lmstudio_embedding` | `get_lmstudio_async_client_instance` |
| `ollama` | `ollama_embedding` | `get_ollama_async_client_instance` |

**Sources:** [src/server/api/memobase_server/llms/embeddings/__init__.py:16-16](), [src/server/api/memobase_server/llms/embeddings/utils.py:11-46]()

## Startup Validation

Memobase performs comprehensive sanity checks during startup to validate the deployment configuration.

### Embedding Sanity Check

The `check_embedding_sanity` function performs the following:
1. Checks if `CONFIG.enable_event_embedding` is true. [src/server/api/memobase_server/llms/embeddings/__init__.py:23-23]()
2. Calls `get_embedding` with a test string "Hello, world!". [src/server/api/memobase_server/llms/embeddings/__init__.py:26-26]()
3. Validates that the returned `embedding_dim` matches `CONFIG.embedding_dim`. [src/server/api/memobase_server/llms/embeddings/__init__.py:33-36]()

**Sources:** [src/server/api/memobase_server/llms/embeddings/__init__.py:22-37]()

### Example Configuration Files

Memobase provides several example configurations for different use cases in `src/server/api/example_config`:

| Configuration | Purpose |
|---------------|---------|
| `profile_for_assistant` | General-purpose AI assistant memory |
| `profile_for_education` | Education-focused profile structure |
| `profile_for_companion` | Companion chatbot memory |
| `event_tag` | Temporal attribute tracking |
| `jina_embedding` | Jina AI embedding configuration |
| `ollama_embedding` | Local Ollama embedding setup |

**Sources:** [src/server/readme.md:34-41]()

## Next Steps

- For Docker-based deployment instructions, see [Docker Deployment](#8.1)
- For complete configuration reference, see [Configuration Guide](#8.2)
- For database setup and schema details, see [Database Setup and Migrations](#8.3)
- For embedding provider setup, see [Embedding Service Configuration](#8.4)

---

