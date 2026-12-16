<!-- source: DeepWiki mcp.deepwiki.com · repo unclecode/crawl4ai · page 9 Docker Deployment · fetched 2026-11-13 -->

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/docker/api.py](deploy/docker/api.py)
- [deploy/docker/auth.py](deploy/docker/auth.py)
- [deploy/docker/config.yml](deploy/docker/config.yml)
- [deploy/docker/job.py](deploy/docker/job.py)
- [deploy/docker/requirements.txt](deploy/docker/requirements.txt)
- [deploy/docker/schemas.py](deploy/docker/schemas.py)
- [deploy/docker/server.py](deploy/docker/server.py)
- [deploy/docker/supervisord.conf](deploy/docker/supervisord.conf)
- [deploy/docker/tests/test_security_2026_04_b2.py](deploy/docker/tests/test_security_2026_04_b2.py)
- [deploy/docker/utils.py](deploy/docker/utils.py)
- [deploy/docker/webhook.py](deploy/docker/webhook.py)
- [docker-compose.yml](docker-compose.yml)

</details>



Docker Deployment provides a production-ready, self-contained server for Crawl4AI with a FastAPI REST API, browser pool management, job queuing, and real-time monitoring. This deployment mode packages the entire crawling infrastructure into a containerized service that exposes HTTP endpoints for crawling, markdown generation, LLM extraction, and media capture.

**Scope**: This document covers the Docker container architecture, API server implementation, deployment procedures, and operational features. For browser management internals, see [Browser Pool and Lifecycle](#3.1). For content processing strategies, see [Content Processing Pipeline](#4). For crawler configuration details, see [Configuration System](#2.3).

## Container Architecture

The Docker deployment runs as a single container managed by `supervisord`, which coordinates multiple processes and services. The architecture separates concerns between the API layer, browser management, job processing, and monitoring.

Title: Docker Container Process and Routing Architecture
```mermaid
graph TB
    subgraph Container["Container: unclecode/crawl4ai"]
        subgraph ProcessManager["supervisord"]
            Supervisor["supervisord<br/>deploy/docker/supervisord.conf"]
        end
        
        subgraph ApplicationLayer["Application Layer"]
            FastAPI["FastAPI App<br/>server.py:app<br/>Port 11235"]
            Redis["Redis Server<br/>localhost:6379"]
        end
        
        subgraph APIRoutes["API Routes"]
            CrawlRoute["/crawl<br/>server.py:609"]
            StreamRoute["/crawl/stream<br/>server.py:652"]
            JobRoute["/crawl/job<br/>job.py"]
            MDRoute["/md<br/>server.py:320"]
            LLMRoute["/llm/*<br/>server.py:511"]
            HTMLRoute["/html<br/>server.py:345"]
            ScreenshotRoute["/screenshot<br/>server.py:376"]
            PDFRoute["/pdf<br/>server.py:411"]
            JSRoute["/execute_js<br/>server.py:444"]
            MCPRoutes["/mcp/sse<br/>/mcp/ws<br/>mcp_bridge.py"]
        end
        
        subgraph CoreLogic["Core Logic Modules"]
            APIModule["api.py<br/>handle_crawl_request<br/>handle_stream_crawl_request<br/>handle_markdown_request"]
            CrawlerPool["crawler_pool.py<br/>get_crawler<br/>close_all<br/>janitor"]
            WebhookService["webhook.py<br/>WebhookDeliveryService"]
            EgressBroker["egress_broker.py<br/>enforce_egress<br/>resolve_and_pin"]
        end
        
        subgraph BackgroundTasks["Background Tasks"]
            Janitor["Janitor Task<br/>crawler_pool.janitor<br/>Browser cleanup"]
            ArtifactJanitor["Artifact Janitor<br/>server.py:173<br/>File cleanup"]
            WorkQueue["WorkQueue<br/>work_queue.py<br/>Background jobs"]
        end
        
        subgraph Config["Configuration"]
            ConfigYML["config.yml<br/>deploy/docker/config.yml"]
        end
    end
    
    subgraph External["External Clients"]
        HTTPClient["HTTP Clients<br/>REST API calls"]
        Playground["Playground UI<br/>:11235/playground"]
        Dashboard["Monitor Dashboard<br/>:11235/dashboard"]
    end
    
    Supervisor --> FastAPI
    Supervisor --> Redis
    
    FastAPI --> CrawlRoute
    FastAPI --> StreamRoute
    FastAPI --> JobRoute
    FastAPI --> MDRoute
    FastAPI --> LLMRoute
    FastAPI --> HTMLRoute
    FastAPI --> ScreenshotRoute
    FastAPI --> PDFRoute
    FastAPI --> JSRoute
    FastAPI --> MCPRoutes
    
    CrawlRoute --> APIModule
    StreamRoute --> APIModule
    JobRoute --> APIModule
    MDRoute --> APIModule
    LLMRoute --> APIModule
    
    APIModule --> CrawlerPool
    APIModule --> EgressBroker
    
    JobRoute --> Redis
    JobRoute --> WebhookService
    
    FastAPI --> Janitor
    FastAPI --> ArtifactJanitor
    FastAPI --> WorkQueue
    
    ConfigYML -.-> FastAPI
    
    HTTPClient --> FastAPI
    Playground --> FastAPI
    Dashboard --> FastAPI
```
Sources: [deploy/docker/server.py:1-206](), [deploy/docker/api.py:1-159](), [deploy/docker/config.yml:1-133](), [deploy/docker/supervisord.conf:1-32]()

## Process Management with supervisord

The container uses `supervisord` to manage the FastAPI application server and Redis instance. The supervisor configuration ensures both services start automatically and restart on failure.

| Component | Process | Managed By | Purpose |
|-----------|---------|------------|---------|
| FastAPI Application | `gunicorn server:app` | supervisord | HTTP API server on port 11235 using UvicornWorker [deploy/docker/supervisord.conf:23-23]() |
| Redis Server | `redis-server` | supervisord | Job queue and task state storage [deploy/docker/supervisord.conf:9-9]() |
| Janitor Task | `asyncio.create_task(janitor())` | FastAPI lifespan | Browser pool cleanup [deploy/docker/server.py:192-192]() |
| Artifact Janitor | `asyncio.create_task(_artifact_janitor())` | FastAPI lifespan | Sandboxed artifact store cleanup [deploy/docker/server.py:173-173]() |

The FastAPI application uses an async lifespan context manager ([deploy/docker/server.py:161-206]()) that initializes the sandboxed artifact store, starts the localhost pinning forward-proxy via `PinningProxy` ([deploy/docker/server.py:178-179]()), and initializes the bounded background job queue ([deploy/docker/server.py:182-187]()).

Sources: [deploy/docker/server.py:161-206](), [deploy/docker/supervisord.conf:1-32]()

## API Server Implementation

The FastAPI server implements the REST API with middleware for security, rate limiting, and observability. It uses a global semaphore `GLOBAL_SEM` to cap the number of concurrent pages ([deploy/docker/server.py:86-87]()).

Title: API Request Handling and Security Middleware
```mermaid
graph TB
    subgraph Middleware["Middleware Stack"]
        AuthGate["AuthGateMiddleware<br/>auth_gate.py"]
        HTTPS["HTTPSRedirectMiddleware<br/>server.py:61"]
        TrustedHost["TrustedHostMiddleware<br/>server.py:62"]
        RateLimit["SlowAPI Limiter<br/>server.py:71"]
        Prometheus["Prometheus Metrics<br/>server.py:73"]
    end
    
    subgraph Routes["Route Handlers"]
        PublicEndpoints["Public Endpoints"]
        JobEndpoints["Job Queue Endpoints"]
        MCPEndpoints["MCP Protocol"]
        StaticRoutes["Static Content"]
    end
    
    subgraph PublicEndpoints["Public Endpoints"]
        Crawl["/crawl<br/>POST"]
        Stream["/crawl/stream<br/>POST"]
        Markdown["/md<br/>POST"]
        HTML["/html<br/>POST"]
        Screenshot["/screenshot<br/>POST"]
        PDF["/pdf<br/>POST"]
        LLM["/llm/{url:path}<br/>GET"]
    end
    
    subgraph AuthSystem["Authentication"]
        TokenEndpoint["/token<br/>POST"]
        JWTDecode["decode_token<br/>auth.py:101"]
        SecretKey["resolve_secret_key<br/>auth.py:42"]
    end
    
    Request["HTTP Request"] --> Middleware
    Middleware --> Routes
    
    Routes --> PublicEndpoints
    Routes --> JobEndpoints
    Routes --> MCPEndpoints
    Routes --> StaticRoutes
    
    AuthGate --> JWTDecode
    JWTDecode --> SecretKey
```
Sources: [deploy/docker/server.py:61-73](), [deploy/docker/auth.py:1-133](), [deploy/docker/config.yml:55-71]()

## Request Processing Flow

The API server delegates request handling to specialized functions that orchestrate browser management, crawling, and result generation. A critical security feature is the global page cap implemented via `capped_arun` which wraps `AsyncWebCrawler.arun` with `GLOBAL_SEM` ([deploy/docker/server.py:153-156]()). Egress hardening is applied to the default browser config to protect against DNS-rebinding and SSRF ([deploy/docker/server.py:122-136]()).

Sources: [deploy/docker/server.py:86-87](), [deploy/docker/server.py:153-156](), [deploy/docker/api.py:119-192]()

## Job Queue System with Webhooks

The job queue system uses Redis for task state storage and supports webhook notifications for asynchronous job completion. Background jobs are submitted to a bounded work queue with per-principal quotas ([deploy/docker/api.py:34-53]()).

Title: Asynchronous Job Lifecycle and Webhook Notification
```mermaid
graph TB
    subgraph JobSubmission["Job Submission"]
        SubmitReq["POST /crawl/job<br/>job.py:114"]
        EnqueueJob["_enqueue_job<br/>api.py:34"]
        StoreTask["Redis HSET task:{id}<br/>api.py:113"]
    end
    
    subgraph BackgroundExecution["Background Execution"]
        WorkQueue["WorkQueue.submit<br/>work_queue.py"]
        RunnerFunc["process_llm_extraction<br/>api.py:194"]
        CallCrawl["crawler.arun()"]
    end
    
    subgraph WebhookSystem["Webhook System"]
        WebhookSvc["WebhookDeliveryService<br/>webhook.py"]
        SendWebhook["send_webhook<br/>webhook.py:98"]
    end
    
    subgraph RedisStorage["Redis Storage"]
        TaskHash["task:{task_id}<br/>TTL: task_ttl_seconds"]
    end
    
    SubmitReq --> EnqueueJob
    EnqueueJob --> WorkQueue
    WorkQueue --> RunnerFunc
    RunnerFunc --> StoreTask
    
    RunnerFunc --> CallCrawl
    CallCrawl --> WebhookSvc
    WebhookSvc --> SendWebhook
    
    StoreTask --> TaskHash
```
Sources: [deploy/docker/api.py:34-53](), [deploy/docker/api.py:104-117](), [deploy/docker/api.py:194-213](), [deploy/docker/config.yml:24-34](), [deploy/docker/job.py:68-150]()

## Configuration System

The configuration system uses `config.yml` for server settings with environment variable overrides for sensitive values and specific overrides for `LLM_PROVIDER` and `REDIS_TASK_TTL` ([deploy/docker/utils.py:130-150]()).

| Section | Key Settings | Default | Override Via |
|---------|-------------|---------|--------------|
| app | host, port | 127.0.0.1:11235 | config.yml [deploy/docker/config.yml:8-9]() |
| llm | provider | openai/gpt-4o-mini | `LLM_PROVIDER` env [deploy/docker/utils.py:130-133]() |
| redis | task_ttl_seconds | 3600 | `REDIS_TASK_TTL` env [deploy/docker/utils.py:142-149]() |
| security | jwt_enabled | false | config.yml [deploy/docker/config.yml:62]() |
| crawler | max_pages | 40 | config.yml [deploy/docker/config.yml:85]() |
| webhooks | enabled | true | config.yml [deploy/docker/config.yml:124]() |

Sources: [deploy/docker/config.yml:1-133](), [deploy/docker/utils.py:114-150]()

## API Endpoints Reference

The server exposes multiple endpoint categories for crawling, extraction, and management.

| Category | Endpoint | Method | Purpose |
|----------|----------|--------|---------|
| **Crawling** | `/crawl` | POST | Synchronous multi-URL crawl |
| | `/crawl/stream` | POST | Streaming crawl with NDJSON |
| | `/crawl/job` | POST | Async job submission [deploy/docker/job.py:114]() |
| **Extraction** | `/md` | POST | Markdown generation with filtering |
| | `/html` | POST | Preprocessed HTML extraction |
| | `/llm` | GET | LLM Q&A over content [deploy/docker/api.py:119]() |
| | `/llm/job` | POST | Async LLM extraction job [deploy/docker/job.py:68]() |
| **Media** | `/screenshot` | POST | Full-page PNG screenshot |
| | `/pdf` | POST | PDF document generation |
| **MCP** | `/mcp/sse` | GET | MCP via Server-Sent Events |
| | `/mcp/ws` | WS | MCP via WebSocket |

Sources: [deploy/docker/server.py:1-206](), [deploy/docker/api.py:119-192](), [deploy/docker/job.py:1-150]()

## Authentication System

Authentication is handled by `AuthGateMiddleware` which runs as the outermost ASGI layer. The system supports JWT (HS256) and a static API token ([deploy/docker/auth.py:1-19]()). Production deployments require a strong `SECRET_KEY` of at least 32 characters ([deploy/docker/auth.py:58-62]()).

Sources: [deploy/docker/auth.py:1-133](), [deploy/docker/config.yml:55-71](), [deploy/docker/server.py:104-110]()

## Child Pages
- [Docker Setup](#9.1) — Detailed installation and environment configuration via `config.yml` and `.llm.env`.
- [API Endpoints](#9.2) — Complete reference for all REST endpoints including `/crawl`, `/md`, and `/screenshot`.
- [Job Queue and Webhooks](#9.3) — Async processing via `/crawl/job` and notification delivery through `WebhookDeliveryService`.
- [Docker LLM Configuration](#9.4) — Provider setup, `LLM_PROVIDER` overrides, and per-request `LLMConfig`.
- [Docker Hooks System](#9.5) — Declarative hooks in the Docker API and security model.
- [Model Context Protocol](#9.6) — MCP integration for AI assistants via SSE and WebSocket transports.
- [Authentication and Security](#9.7) — JWT implementation, `SECRET_KEY` management, and production hardening.

---

