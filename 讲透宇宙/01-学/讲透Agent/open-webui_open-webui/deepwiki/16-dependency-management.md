<!-- source: DeepWiki mcp.deepwiki.com · repo open-webui/open-webui · page 16 Dependency Management · fetched 2026-11-13 -->

# Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [backend/open_webui/retrieval/web/firecrawl.py](backend/open_webui/retrieval/web/firecrawl.py)
- [backend/open_webui/retrieval/web/main.py](backend/open_webui/retrieval/web/main.py)
- [backend/open_webui/retrieval/web/utils.py](backend/open_webui/retrieval/web/utils.py)
- [backend/open_webui/storage/provider.py](backend/open_webui/storage/provider.py)
- [backend/requirements-slim.txt](backend/requirements-slim.txt)
- [backend/requirements.txt](backend/requirements.txt)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [pyproject.toml](pyproject.toml)
- [src/app.css](src/app.css)
- [src/lib/components/ChangelogModal.svelte](src/lib/components/ChangelogModal.svelte)
- [src/lib/components/common/RichTextInput.svelte](src/lib/components/common/RichTextInput.svelte)
- [uv.lock](uv.lock)
- [vite.config.ts](vite.config.ts)

</details>



## Purpose and scope

This page gives a high-level map of how Open WebUI declares and packages dependencies across its Python backend and frontend. The backend’s Python requirement is `\>= 3.11, < 3.13.0a1`; its project metadata and package build configuration are in `pyproject.toml`. [pyproject.toml:1-3]()[pyproject.toml:121-122]()

For details, see [Backend Dependencies](#16.1), [Frontend Dependencies](#16.2), and [Build System and Package Management](#16.3).

Sources: [pyproject.toml:1-3]()[pyproject.toml:121-122]()

## Dependency and package map

The backend dependency declarations span web serving, authentication, database access, realtime communication, AI integrations, retrieval, storage, and tracing. The project metadata defines required and optional dependency groups, while `backend/requirements.txt` supplies a broader pinned set. [pyproject.toml:8-119]()[pyproject.toml:133-161]()[backend/requirements.txt:1-149]()

The slim requirements file describes a reduced backend install focused on external AI services, SQLite/PostgreSQL application data, pgvector, Redis, and local/S3 file storage. It omits selected database clients and storage SDKs included in the broader requirements set. [backend/requirements-slim.txt:1-3]()

### Dependency landscape

| Area | Representative code entities | Role |
|---|---|---|
| Web and realtime | `fastapi`, `uvicorn`, `python-socketio` | API and server dependencies. [backend/requirements.txt:1-8]() |
| Persistence and synchronization | `sqlalchemy[asyncio]`, `alembic`, `redis`, `pycrdt` | Database, migration, Redis, and CRDT dependencies. [backend/requirements.txt:32-41]() |
| AI and retrieval | `openai`, `anthropic`, `langchain-core`, `chromadb`, `sentence-transformers` | Provider, retrieval, vector-store, and model-related dependencies. [backend/requirements.txt:47-65]() |
| Documents and media | `pypdf`, `python-docx`, `rapidocr`, `faster-whisper` | Document, OCR, and speech-related dependencies. [backend/requirements.txt:70-99]() |
| Storage integrations | `boto3`, Azure and Google Cloud SDKs | Cloud storage dependencies; `StorageProvider` defines the file-operation abstraction. [backend/requirements.txt:106-113]()[backend/open_webui/storage/provider.py:45-60]() |
| Observability | `opentelemetry-api`, `opentelemetry-sdk`, instrumentation packages | Tracing and instrumentation dependencies. [backend/requirements.txt:137-149]() |

Sources: [backend/requirements.txt:1-149]()[backend/open_webui/storage/provider.py:45-60]()

### Dependency declarations and runtime code

The dependency declarations connect to backend code entities that consume or conditionally import integrations. For example, `backend/open_webui/storage/provider.py` uses `boto3` and guards Azure and Google Cloud imports with `USE_SLIM`. [backend/requirements.txt:106-113]()[backend/open_webui/storage/provider.py:8-10]()[backend/open_webui/storage/provider.py:33-40]()

Dependency declarations to backend entities

```mermaid
flowchart LR
    req["backend/requirements.txt"] -->|"pins"| boto["boto3"]
    req -->|"pins"| aio["aiohttp"]
    req -->|"pins"| lang["langchain-core"]
    boto -->|"imported by"| provider["backend/open_webui/storage/provider.py"]
    aio -->|"imported by"| webutils["backend/open_webui/retrieval/web/utils.py"]
    lang -->|"imports"| webutils
    provider -->|"defines"| storage["StorageProvider"]
    webutils -->|"defines"| validate["validate_url"]
```

Sources: [backend/requirements.txt:21-36]()[backend/requirements.txt:53-60]()[backend/requirements.txt:106-113]()[backend/open_webui/storage/provider.py:8-10]()[backend/open_webui/storage/provider.py:45-60]()[backend/open_webui/retrieval/web/utils.py:27-37]()[backend/open_webui/retrieval/web/utils.py:120-160]()

Slim dependency profile and conditional imports

```mermaid
flowchart LR
    slim["backend/requirements-slim.txt"] -->|"includes"| boto["boto3"]
    slim -->|"documents exclusions"| excluded["Azure/GCS storage SDKs and other database clients"]
    env["USE_SLIM"] -->|"guards imports"| provider["backend/open_webui/storage/provider.py"]
    provider -->|"always imports"| botoimport["boto3"]
    provider -->|"imports only when not slim"| cloud["Azure and Google Cloud SDKs"]
```

Sources: [backend/requirements-slim.txt:1-3]()[backend/open_webui/storage/provider.py:8-10]()[backend/open_webui/storage/provider.py:33-40]()

## Backend dependencies

Backend dependencies are pinned in `backend/requirements.txt` and represented in the project’s `pyproject.toml` metadata. Optional groups include database and retrieval-related packages, while the `all` group collects additional integrations. [backend/requirements.txt:1-149]()[pyproject.toml:8-120]()[pyproject.toml:134-164]()

The slim profile is a distinct requirements list, not simply the full list: it documents omitted SDKs and database clients, and retains selected backend capabilities such as `boto3`. For category-level details and the slim build variant, see [Backend Dependencies](#16.1). [backend/requirements-slim.txt:1-3]()

Sources: [backend/requirements.txt:1-149]()[backend/requirements-slim.txt:1-3]()[pyproject.toml:134-164]()

## Frontend dependencies

This parent page leaves the JavaScript dependency inventory and frontend library roles to [Frontend Dependencies](#16.2). The supplied dependency files here establish the Python dependency and package configuration, but do not include frontend package manifest contents. [pyproject.toml:1-3]()

Sources: [pyproject.toml:1-3]()

## Build system and package management

`pyproject.toml` defines `hatchling.build` as the Python build backend, reads the dynamic version from `package.json`, and configures wheel contents to include the generated `build` directory as `open_webui/frontend`. [pyproject.toml:166-172]()[pyproject.toml:177-183]()[pyproject.toml:186-200]()

The lockfile records a Python version range and platform-specific resolution markers. The project script exposes `open-webui` as the application entry point. For the build workflow, frontend build integration, and distribution details, see [Build System and Package Management](#16.3). [uv.lock:1-10]()[pyproject.toml:166-168]()

Packaging path from project metadata to application wheel

```mermaid
flowchart LR
    metadata["pyproject.toml"]
    buildbackend["hatchling.build"]
    version["package.json version"]
    frontend["build directory"]
    wheel["wheel target: open_webui"]
    entry["open-webui entry point"]
    metadata -->|"declares build backend"| buildbackend
    version -->|"provides dynamic version"| metadata
    frontend -->|"force-included as open_webui/frontend"| wheel
    metadata -->|"configures"| wheel
    metadata -->|"declares"| entry
```

Sources: [pyproject.toml:166-172]()[pyproject.toml:177-200]()

### Child pages

| Page | Coverage |
|---|---|
| [Backend Dependencies](#16.1) | Python dependency categories and slim build variant. |
| [Frontend Dependencies](#16.2) | Svelte, TipTap, Socket.IO, CodeMirror, xterm, and other JavaScript libraries. |
| [Build System and Package Management](#16.3) | `pyproject.toml`, Vite/SvelteKit build, Pyodide preparation, SBOM generation, and distribution. |

Sources: [pyproject.toml:166-200]()[backend/requirements.txt:1-149]()[backend/requirements-slim.txt:1-3]()[uv.lock:1-10]()

---

