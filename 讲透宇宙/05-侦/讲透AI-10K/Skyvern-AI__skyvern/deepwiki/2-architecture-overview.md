<!-- source: DeepWiki mcp.deepwiki.com · repo Skyvern-AI/skyvern · page 2 Architecture Overview · fetched 2026-11-19 -->

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skyvern-frontend/src/components/GlobalNotificationListener.tsx](skyvern-frontend/src/components/GlobalNotificationListener.tsx)
- [skyvern-frontend/src/components/LLMSetupBanner.tsx](skyvern-frontend/src/components/LLMSetupBanner.tsx)
- [skyvern-frontend/src/hooks/useCustomLLMs.ts](skyvern-frontend/src/hooks/useCustomLLMs.ts)
- [skyvern-frontend/src/hooks/useLLMDiagnostics.ts](skyvern-frontend/src/hooks/useLLMDiagnostics.ts)
- [skyvern-frontend/src/hooks/useVerificationCodeAlert.ts](skyvern-frontend/src/hooks/useVerificationCodeAlert.ts)
- [skyvern-frontend/src/routes/root/RootLayout.tsx](skyvern-frontend/src/routes/root/RootLayout.tsx)
- [skyvern-frontend/src/routes/settings/Settings.tsx](skyvern-frontend/src/routes/settings/Settings.tsx)
- [skyvern/config.py](skyvern/config.py)
- [skyvern/forge/api_app.py](skyvern/forge/api_app.py)
- [skyvern/forge/forge_app.py](skyvern/forge/forge_app.py)
- [skyvern/forge/log_redaction.py](skyvern/forge/log_redaction.py)
- [skyvern/forge/request_logging.py](skyvern/forge/request_logging.py)
- [skyvern/forge/sdk/api/llm/api_handler_factory.py](skyvern/forge/sdk/api/llm/api_handler_factory.py)
- [skyvern/forge/sdk/api/llm/config_registry.py](skyvern/forge/sdk/api/llm/config_registry.py)
- [skyvern/forge/sdk/api/llm/models.py](skyvern/forge/sdk/api/llm/models.py)
- [skyvern/forge/sdk/copilot/llm_config.py](skyvern/forge/sdk/copilot/llm_config.py)
- [skyvern/forge/sdk/copilot/tracing_setup.py](skyvern/forge/sdk/copilot/tracing_setup.py)
- [skyvern/forge/sdk/forge_log.py](skyvern/forge/sdk/forge_log.py)
- [skyvern/forge/sdk/routes/internal_llms.py](skyvern/forge/sdk/routes/internal_llms.py)
- [skyvern/forge/sdk/services/oauth_consent.py](skyvern/forge/sdk/services/oauth_consent.py)
- [skyvern/schemas/llm.py](skyvern/schemas/llm.py)
- [skyvern/schemas/proxy_pinning.py](skyvern/schemas/proxy_pinning.py)
- [skyvern/webeye/cdp_download_interceptor.py](skyvern/webeye/cdp_download_interceptor.py)
- [skyvern/webeye/skycdp/facade/page.py](skyvern/webeye/skycdp/facade/page.py)
- [tests/unit/forge/sdk/routes/streaming/test_vnc_routed_url.py](tests/unit/forge/sdk/routes/streaming/test_vnc_routed_url.py)
- [tests/unit/forge/sdk/routes/test_routes_package.py](tests/unit/forge/sdk/routes/test_routes_package.py)
- [tests/unit/helpers.py](tests/unit/helpers.py)
- [tests/unit/services/test_get_workflow_run_response_passthrough.py](tests/unit/services/test_get_workflow_run_response_passthrough.py)
- [tests/unit/test_api_handler_factory.py](tests/unit/test_api_handler_factory.py)
- [tests/unit/test_cdp_download_interceptor.py](tests/unit/test_cdp_download_interceptor.py)
- [tests/unit/test_copilot_tracing_setup.py](tests/unit/test_copilot_tracing_setup.py)
- [tests/unit/test_forge_log_foreign_tracebacks.py](tests/unit/test_forge_log_foreign_tracebacks.py)
- [tests/unit/test_forge_log_redaction.py](tests/unit/test_forge_log_redaction.py)
- [tests/unit/test_forge_log_reserved_keys.py](tests/unit/test_forge_log_reserved_keys.py)
- [tests/unit/test_forge_log_sampling.py](tests/unit/test_forge_log_sampling.py)
- [tests/unit/test_forge_log_stdlib_extra.py](tests/unit/test_forge_log_stdlib_extra.py)
- [tests/unit/test_forge_log_uvicorn_levels.py](tests/unit/test_forge_log_uvicorn_levels.py)
- [tests/unit/test_hydrate_action_resilience.py](tests/unit/test_hydrate_action_resilience.py)
- [tests/unit/test_internal_llms.py](tests/unit/test_internal_llms.py)
- [tests/unit/test_proxy_url_custom.py](tests/unit/test_proxy_url_custom.py)
- [tests/unit/test_request_logging.py](tests/unit/test_request_logging.py)
- [tests/unit/test_workflow_browser_profile_id.py](tests/unit/test_workflow_browser_profile_id.py)
- [tests/unit/test_workflow_copilot_llm_config.py](tests/unit/test_workflow_copilot_llm_config.py)
- [tests/unit/test_workflow_run_parameter_batching.py](tests/unit/test_workflow_run_parameter_batching.py)

</details>



This document provides a comprehensive view of Skyvern's system architecture, detailing how the frontend, API layer, core backend systems, browser automation stack, LLM integration, and data persistence layers interact to enable AI-powered browser automation. For detailed information about specific execution flows, see [Core Automation Engine](#3), [LLM Integration](#4), or [Workflow System](#5).

## System Overview

Skyvern is organized into six major architectural layers that work together to provide end-to-end browser automation capabilities. The system supports three execution paradigms: (1) Agent-based execution where AI makes decisions in real-time (`ForgeAgent`), (2) Script-based execution using cached generated code (`ScriptService`), and (3) TaskV2 execution with iterative planning (`TaskV2Service`).

### Overall System Architecture Diagram

```mermaid
graph TB
    subgraph "User Interfaces"
        CLI["CLI Commands<br/>skyvern.cli"]
        WebUI["Web UI<br/>React Frontend"]
        API_Client["API Clients<br/>Python/TypeScript SDK"]
    end
    
    subgraph "API Layer"
        FastAPI["FastAPI Server<br/>api_app.py"]
        OpenAPI["OpenAPI Spec<br/>custom_openapi"]
        Routes["Routes<br/>routers.py"]
    end
    
    subgraph "Core Execution Engine"
        WorkflowService["Workflow Service<br/>WorkflowService"]
        TaskService["Task Service<br/>TaskV1/V2"]
        ForgeAgent["Forge Agent<br/>ForgeAgent"]
        ScriptService["Script Service<br/>ScriptSkyvernPage"]
    end
    
    subgraph "Browser Automation"
        BrowserManager["Browser Manager<br/>RealBrowserManager"]
        ActionHandler["Action Handler<br/>ActionHandler"]
        WebScraper["Web Scraper<br/>domUtils.js"]
        CDP["CDP Interceptor<br/>CDPDownloadInterceptor"]
    end
    
    subgraph "AI/LLM Layer"
        LLMFactory["LLM API Factory<br/>LLMAPIHandlerFactory"]
        LLMRegistry["LLM Config Registry<br/>LLMConfigRegistry"]
        PromptEngine["Prompt Engine<br/>Jinja2 templates"]
    end
    
    subgraph "Data Layer"
        Database[("PostgreSQL/SQLite<br/>AgentDB")]
        Storage["Artifact Storage<br/>ArtifactManager"]
        Cache["Script Cache<br/>BaseCache"]
    end
    
    subgraph "Configuration"
        Settings["Settings Singleton<br/>Settings"]
        EnvVars[".env Files"]
    end
    
    CLI --> FastAPI
    WebUI --> FastAPI
    API_Client --> FastAPI
    
    FastAPI --> Routes
    Routes --> WorkflowService
    Routes --> TaskService
    
    WorkflowService --> ForgeAgent
    TaskService --> ForgeAgent
    
    ForgeAgent --> ActionHandler
    ActionHandler --> BrowserManager
    ActionHandler --> WebScraper
    ActionHandler --> LLMFactory
    
    LLMFactory --> LLMRegistry
    LLMFactory --> PromptEngine
    
    WorkflowService --> Database
    TaskService --> Database
    
    ForgeAgent --> Storage
    BrowserManager --> CDP
    
    Settings --> EnvVars
    LLMRegistry --> Settings
```

This diagram shows the complete Skyvern architecture with its major components and their relationships.

**Sources:** [skyvern/forge/api_app.py:149-164](), [skyvern/forge/forge_app.py:65-120](), [skyvern/forge/agent.py:159-258](), [skyvern/forge/sdk/api/llm/api_handler_factory.py:165-176](), [skyvern/forge/sdk/api/llm/config_registry.py:73-85](), [skyvern/config.py:82-153](), [skyvern/webeye/cdp_download_interceptor.py:19-45]()

## Backend Service and Initialization

The backend is built on FastAPI and initialized through a structured factory pattern. The `ForgeApp` class acts as a central container for all shared services, including the database client, browser manager, and LLM handlers.

For details, see [Backend Service and Application Initialization](#2.1).

### Application Initialization Flow

```mermaid
sequenceDiagram
    participant CLI as "CLI / Entrypoint"
    participant API as "api_app.py"
    participant Forge as "forge_app.py"
    participant Init as "forge_app_initializer.py"
    participant DB as "AgentDB / Alembic"
    
    CLI->>API: Start Server
    API->>Forge: create_forge_app()
    Forge->>Forge: Initialize SettingsManager
    Forge->>DB: Initialize AgentDB
    API->>Init: start_forge_app()
    Init->>DB: Run Migrations (Alembic)
    Init->>Init: ensure_local_api_key()
    Init->>Forge: load_custom_llm_configs_from_database()
    API->>API: Register Routers
```

**Sources:** [skyvern/forge/api_app.py:36-66](), [skyvern/forge/forge_app.py:123-150](), [skyvern/forge/forge_app_initializer.py:1-50](), [skyvern/forge/sdk/services/local_org_auth_token_service.py:50-55]()

## Database Layer and Migrations

Skyvern uses SQLAlchemy for ORM and Alembic for database migrations. It supports both PostgreSQL for production and SQLite for local development. The `AgentDB` client serves as the primary interface for data persistence, wrapping the repository pattern.

For details, see [Database Layer and Migrations](#2.2).

### Persistence Architecture

| Component | Responsibility | Key File |
|-----------|----------------|----------|
| **AgentDB** | Main database client and session manager | [skyvern/forge/sdk/db/agent_db.py]() |
| **SQLAlchemy Models** | Declarative schema definitions (Tasks, Workflows, Artifacts) | [skyvern/forge/sdk/db/models.py]() |
| **Alembic** | Version-controlled schema migrations | [alembic/env.py]() |
| **Settings** | Database connection string configuration | [skyvern/config.py:21-34]() |

**Sources:** [skyvern/forge/sdk/db/agent_db.py:1-50](), [skyvern/config.py:21-34](), [skyvern/forge/api_app.py:33-35]()

## LLM Layer

The LLM layer is provider-agnostic, utilizing `litellm` to route requests to various models including OpenAI, Anthropic, Gemini, and Azure. The `LLMConfigRegistry` manages model-specific settings like vision support and reasoning budgets.

For details, see [LLM Integration](#4).

### LLM Component Mapping

```mermaid
graph LR
    subgraph "Code Entity Space"
        Registry["LLMConfigRegistry"]
        Handler["LLMAPIHandler"]
        Factory["LLMAPIHandlerFactory"]
    end
    
    subgraph "Natural Language / System Space"
        Provider["LLM Provider (OpenAI/Anthropic)"]
        Router["LiteLLM Router"]
        Cost["Cost Tracking"]
    end
    
    Registry --> Provider
    Factory --> Handler
    Handler --> Router
    Handler --> Cost
```

**Sources:** [skyvern/forge/sdk/api/llm/config_registry.py:73-85](), [skyvern/forge/sdk/api/llm/api_handler_factory.py:165-200](), [skyvern/forge/sdk/api/llm/api_handler.py:1-30]()

## Browser Engine

The browser engine manages Playwright instances and provides high-level abstractions for web interaction. A key component is the `CDPDownloadInterceptor`, which handles file downloads by intercepting the Chrome DevTools Protocol (CDP) to bypass limitations in remote browser environments.

For details, see [Browser Management](#3.5).

### Browser Interaction Stack

| Layer | Component | Function |
|-------|-----------|----------|
| **Management** | `RealBrowserManager` | Lifecycle of browser contexts and pages |
| **Interception** | `CDPDownloadInterceptor` | Intercepts Fetch events for downloads and proxy auth |
| **Scraping** | `domUtils.js` | Browser-side DOM analysis and interactability checks |
| **Persistence** | `PersistentSessionsManager` | Manages long-lived browser profiles and cookies |

**Sources:** [skyvern/webeye/browser_manager.py:1-50](), [skyvern/webeye/cdp_download_interceptor.py:19-45](), [skyvern/webeye/scraper/domUtils.js:1-100]()

---

