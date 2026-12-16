<!-- source: DeepWiki mcp.deepwiki.com · repo RhythmicWave/NovelForge · page 3 Backend · fetched 2026-11-12 -->

# Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/router.py
- backend/app/bootstrap/card_types.py
- backend/app/core/__init__.py
- backend/app/core/config.py
- backend/app/core/startup.py
- backend/app/db/models.py
- backend/app/schemas/wizard.py
- backend/app/services/kg_provider.py
- backend/main.py

</details>



This page covers the FastAPI backend application for NovelForge: its entry point, startup lifecycle, middleware stack, configuration system, and the top-level API router structure. For details on individual endpoint groups, see:
- Data models: [Data Models](#3.1)
- Cards and card-type endpoints: [Cards API](#3.2)
- Project endpoints: [Projects API](#3.3)
- Relation graph endpoints: [Relation Graph API](#3.4)
- AI generation endpoints: [AI System](#4)
- Workflow system: [Workflow System](#7)

---

## Entry Point

The backend starts from [backend/main.py]() and is run via `uvicorn`:

```
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

`main.py` is responsible for:
1. Loading environment variables from `.env` files before any imports.
2. Creating the `FastAPI` application instance.
3. Registering middleware.
4. Mounting the API router under the configured prefix.

The `.env` lookup order is: the executable's directory (if frozen/packaged), the `backend/` source directory, then the working directory. See [backend/main.py:4-19]().

---

## Startup Lifecycle

The application uses FastAPI's `lifespan` context manager ([backend/main.py:32-49]()) to coordinate startup and shutdown. The `startup()` function in `app.core.startup` drives five sequential phases:

**Startup sequence — `startup()` in [backend/app/core/startup.py:97-123]()**

```mermaid
flowchart TD
    A["uvicorn starts main:app"] --> B["lifespan() entered"]
    B --> C["startup()"]
    C --> D["init_database()\nSQLModel.metadata.create_all(engine)"]
    D --> E["init_application_data()\ndiscover_and_run_initializers(session)"]
    E --> F["register_event_handlers()\ndiscover_event_handlers()"]
    F --> G["register_workflow_nodes()\ndiscover_workflow_nodes()"]
    G --> H["cleanup_zombie_runs()\nmark running→failed"]
    H --> I["cleanup_expired_runs(session)\nin lifespan body"]
    I --> J["yield — app serves requests"]
    J --> K["shutdown()"]
```

Sources: [backend/main.py:32-49](), [backend/app/core/startup.py:97-134]()

### Phase Details

| Phase | Function | Effect |
|---|---|---|
| 1 | `init_database()` | Calls `SQLModel.metadata.create_all(engine)` to create any missing tables |
| 2 | `init_application_data()` | Runs all `@initializer`-decorated functions (e.g., `create_default_card_types`) in `order` sequence |
| 3 | `register_event_handlers()` | Imports `app.services` and calls `discover_event_handlers()` to register `@on_event` handlers |
| 4 | `register_workflow_nodes()` | Calls `discover_workflow_nodes()` to register `@register_node`-decorated workflow node classes |
| 5 | `cleanup_zombie_runs()` | Queries `WorkflowRun` records with `status="running"` and flips them to `"failed"` |
| 6 | `cleanup_expired_runs()` | Called in the `lifespan` body; purges runs that exceed their retention policy |

Sources: [backend/app/core/startup.py:15-95](), [backend/main.py:37-46]()

---

## Bootstrap Initializers

Application data is seeded by functions decorated with `@initializer(name=..., order=...)` from `app.bootstrap.registry`. They are discovered and executed in ascending `order` during `init_application_data()`.

The most significant built-in initializer is `create_default_card_types` (order 20) in [backend/app/bootstrap/card_types.py:138-372](), which:
- Creates all built-in `CardType` records (e.g., `章节正文`, `角色卡`, `世界观设定`).
- Derives `json_schema` from Pydantic response models via `model_json_schema()`.
- Sets default `ai_params` (prompt name, temperature, token limits).
- Applies Chinese-language title localization to schema field metadata.

---

## Configuration System

All runtime settings are grouped into typed `pydantic_settings.BaseSettings` subclasses, assembled into a single `Settings` object.

**Configuration class hierarchy — [backend/app/core/config.py]()**

```mermaid
classDiagram
    class Settings {
        +database: DatabaseSettings
        +kg: KnowledgeGraphSettings
        +neo4j: Neo4jSettings
        +ai: AISettings
        +bootstrap: BootstrapSettings
        +workflow: WorkflowSettings
        +app: AppSettings
    }
    class DatabaseSettings {
        +db_path: Optional[str]
        +echo: bool
        +get_database_url() str
    }
    class KnowledgeGraphSettings {
        +provider: str
    }
    class Neo4jSettings {
        +uri: str
        +user: str
        +password: str
        +get_uri() str
        +get_user() str
        +get_password() str
    }
    class AISettings {
        +max_tool_call_retries: int
    }
    class BootstrapSettings {
        +overwrite: bool
        +should_overwrite: bool
    }
    class WorkflowSettings {
        +retention_persistent_days: int
    }
    class AppSettings {
        +app_name: str
        +app_version: str
        +debug: bool
        +api_prefix: str
        +cors_origins: str
        +get_cors_origins_list() list
    }
    Settings --> DatabaseSettings
    Settings --> KnowledgeGraphSettings
    Settings --> Neo4jSettings
    Settings --> AISettings
    Settings --> BootstrapSettings
    Settings --> WorkflowSettings
    Settings --> AppSettings
```

The global singleton `settings = Settings()` is imported throughout the codebase from `app.core.config` (re-exported by `app.core`).

Key environment variables:

| Env Var | Settings Field | Default | Purpose |
|---|---|---|---|
| `NOVELFORGE_DB_PATH` | `database.db_path` | Auto-resolved | Override SQLite file path |
| `DB_ECHO` | `database.echo` | `False` | Log SQL statements |
| `KNOWLEDGE_GRAPH_PROVIDER` | `kg.provider` | `"sqlmodel"` | `"sqlmodel"` or `"neo4j"` |
| `NEO4J_URI` | `neo4j.uri` | `neo4j://127.0.0.1:7687` | Neo4j connection URI |
| `BOOTSTRAP_OVERWRITE` | `bootstrap.overwrite` | `True` | Re-seed built-in data on startup |
| `API_PREFIX` | `app.api_prefix` | `"/api"` | URL prefix for all API routes |
| `CORS_ORIGINS` | `app.cors_origins` | `"*"` | Comma-separated allowed origins |
| `MAX_TOOL_CALL_RETRIES` | `ai.max_tool_call_retries` | `3` | LLM tool-call retry limit |
| `WORKFLOW_RETENTION_PERSISTENT_DAYS` | `workflow.retention_persistent_days` | `30` | Days to keep persistent workflow runs |

Sources: [backend/app/core/config.py:14-212]()

---

## Middleware Stack

Two middleware layers are registered in [backend/main.py:62-73](), applied in reverse registration order (innermost first at request time):

```mermaid
flowchart LR
    Client --> CORS["CORSMiddleware\nallow_origins from settings\nexpose_headers: X-Workflows-Started"]
    CORS --> WH["WorkflowHeaderMiddleware\napp.core.middleware.workflow\nInjects X-Workflows-Started header"]
    WH --> Router["api_router\nprefix: /api"]
```

1. **`WorkflowHeaderMiddleware`** — Injects the `X-Workflows-Started` response header listing workflow run IDs triggered during a request. Registered before `CORSMiddleware` so that the header is visible to CORS processing.
2. **`CORSMiddleware`** — Standard FastAPI/Starlette middleware; origins derived from `settings.app.get_cors_origins_list()`. Exposes `X-Workflows-Started` to browser clients.

Sources: [backend/main.py:61-76]()

---

## API Router

All routes are mounted on a single `api_router` (`APIRouter`) in [backend/app/api/router.py]() and included in the app at `settings.app.api_prefix` (default `/api`).

**Sub-router registration — [backend/app/api/router.py]()**

```mermaid
flowchart TD
    App["FastAPI app\nprefix: /api"] --> R["api_router\nAPIRouter"]
    R --> P["projects.router\n/api/projects\ntag: projects"]
    R --> L["llm_configs.router\n/api/llm-configs\ntag: llm-configs"]
    R --> AI["ai.router\n/api/ai\ntag: ai"]
    R --> AS["assistant_ep.router\n/api/ai\ntag: assistant"]
    R --> WA["workflow_agent_ep.router\n(no prefix)\ntag: workflow-agent"]
    R --> PR["prompts.router\n/api/prompts\ntag: prompts"]
    R --> CA["cards.router\n/api (no prefix)\ntag: cards"]
    R --> CO["context_ep.router\n/api/context\ntag: context"]
    R --> ME["memory_ep.router\n/api/memory\ntag: memory"]
    R --> RG["relation_graph_ep.router\n/api/relation-graph\ntag: relation-graph"]
    R --> FO["foreshadow_ep.router\n/api/foreshadow\ntag: foreshadow"]
    R --> KN["knowledge_ep.router\n/api/knowledge\ntag: knowledge"]
    R --> WF["workflows_ep.router\n(no prefix)\ntag: workflows"]
```

Sources: [backend/app/api/router.py:1-29]()

### Sub-router Summary

| Router module | URL prefix | Tag | Primary responsibility |
|---|---|---|---|
| `endpoints.projects` | `/api/projects` | `projects` | Project CRUD and template selection |
| `endpoints.llm_configs` | `/api/llm-configs` | `llm-configs` | LLM provider configuration |
| `endpoints.ai` | `/api/ai` | `ai` | Content generation, streaming |
| `endpoints.assistant` | `/api/ai` | `assistant` | Inspiration assistant chat |
| `endpoints.workflow_agent` | `/api` (none) | `workflow-agent` | Workflow code generation from NL |
| `endpoints.prompts` | `/api/prompts` | `prompts` | Prompt template CRUD |
| `endpoints.cards` | `/api` (none) | `cards` | Card and card-type CRUD |
| `endpoints.context` | `/api/context` | `context` | Context assembly for AI |
| `endpoints.memory` | `/api/memory` | `memory` | Memory / dynamic info endpoints |
| `endpoints.relation_graph` | `/api/relation-graph` | `relation-graph` | Knowledge graph upsert/query |
| `endpoints.foreshadow` | `/api/foreshadow` | `foreshadow` | Foreshadow item management |
| `endpoints.knowledge` | `/api/knowledge` | `knowledge` | Knowledge base CRUD |
| `endpoints.workflows` | `/api` (none) | `workflows` | Workflow and run management |

The interactive OpenAPI docs are available at `/docs` and `/redoc` when the server is running.

---

## Database

The backend uses **SQLite** (default) via **SQLModel** (a SQLAlchemy + Pydantic integration). The database file is placed next to the executable when packaged, or in `backend/novelforge.db` during development. The path can be overridden with `NOVELFORGE_DB_PATH`.

The `KNOWLEDGE_GRAPH_PROVIDER` setting selects between two `KnowledgeGraphProvider` implementations:

| Value | Class | Storage |
|---|---|---|
| `"sqlmodel"` (default) | `SQLModelKGProvider` | `KGRelation` table in the SQLite database |
| `"neo4j"` | `Neo4jKGProvider` | External Neo4j instance via `NEO4J_URI` |

Both implementations satisfy the `KnowledgeGraphProvider` `Protocol` defined in [backend/app/services/kg_provider.py:171-223]().

For the full list of database models (`Project`, `Card`, `CardType`, `Workflow`, `WorkflowRun`, `NodeExecutionState`, `KGRelation`, etc.), see [Data Models](#3.1).

Sources: [backend/app/core/config.py:14-52](), [backend/app/services/kg_provider.py:171-237](), [backend/app/db/models.py:1-323]()

---

