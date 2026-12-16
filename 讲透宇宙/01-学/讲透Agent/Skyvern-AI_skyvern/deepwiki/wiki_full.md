# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.env.example](.env.example)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [Dockerfile.ui](Dockerfile.ui)
- [Dockerfile.ui.dockerignore](Dockerfile.ui.dockerignore)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [alembic/README.md](alembic/README.md)
- [docker-compose.yml](docker-compose.yml)
- [docs/api-reference/openapi.json](docs/api-reference/openapi.json)
- [docs/developers/browser-automations/overview.mdx](docs/developers/browser-automations/overview.mdx)
- [docs/developers/debugging/faq.mdx](docs/developers/debugging/faq.mdx)
- [docs/developers/debugging/troubleshooting-guide.mdx](docs/developers/debugging/troubleshooting-guide.mdx)
- [docs/developers/getting-started/quickstart.mdx](docs/developers/getting-started/quickstart.mdx)
- [docs/developers/self-hosted/docker.mdx](docs/developers/self-hosted/docker.mdx)
- [docs/developers/self-hosted/kubernetes.mdx](docs/developers/self-hosted/kubernetes.mdx)
- [docs/developers/self-hosted/llm-configuration.mdx](docs/developers/self-hosted/llm-configuration.mdx)
- [docs/developers/self-hosted/overview.mdx](docs/developers/self-hosted/overview.mdx)
- [docs/integrations/local-llms.mdx](docs/integrations/local-llms.mdx)
- [docs/snippets/mcp-content.mdx](docs/snippets/mcp-content.mdx)
- [entrypoint-skyvern.sh](entrypoint-skyvern.sh)
- [entrypoint-skyvernui.sh](entrypoint-skyvernui.sh)
- [fern/openapi/skyvern_openapi.json](fern/openapi/skyvern_openapi.json)
- [nodesource-repo.gpg.key](nodesource-repo.gpg.key)
- [packages/skyvern-ui/pyproject.toml](packages/skyvern-ui/pyproject.toml)
- [pyproject.toml](pyproject.toml)
- [scripts/load_tiktoken.py](scripts/load_tiktoken.py)
- [skyvern-frontend/src/components/GlobalNotificationListener.tsx](skyvern-frontend/src/components/GlobalNotificationListener.tsx)
- [skyvern-frontend/src/components/LLMSetupBanner.tsx](skyvern-frontend/src/components/LLMSetupBanner.tsx)
- [skyvern-frontend/src/hooks/useCustomLLMs.ts](skyvern-frontend/src/hooks/useCustomLLMs.ts)
- [skyvern-frontend/src/hooks/useLLMDiagnostics.ts](skyvern-frontend/src/hooks/useLLMDiagnostics.ts)
- [skyvern-frontend/src/hooks/useVerificationCodeAlert.ts](skyvern-frontend/src/hooks/useVerificationCodeAlert.ts)
- [skyvern-frontend/src/routes/root/RootLayout.tsx](skyvern-frontend/src/routes/root/RootLayout.tsx)
- [skyvern-frontend/src/routes/settings/Settings.tsx](skyvern-frontend/src/routes/settings/Settings.tsx)
- [skyvern-ts/client/package-lock.json](skyvern-ts/client/package-lock.json)
- [skyvern-ts/client/package.json](skyvern-ts/client/package.json)
- [skyvern-ts/client/src/Client.ts](skyvern-ts/client/src/Client.ts)
- [skyvern-ts/client/src/version.ts](skyvern-ts/client/src/version.ts)
- [skyvern-ts/client/tests/wire/main.test.ts](skyvern-ts/client/tests/wire/main.test.ts)
- [skyvern/cli/doctor.py](skyvern/cli/doctor.py)
- [skyvern/client/__init__.py](skyvern/client/__init__.py)
- [skyvern/client/client.py](skyvern/client/client.py)
- [skyvern/client/core/client_wrapper.py](skyvern/client/core/client_wrapper.py)
- [skyvern/client/raw_client.py](skyvern/client/raw_client.py)
- [skyvern/client/types/__init__.py](skyvern/client/types/__init__.py)
- [skyvern/forge/api_app.py](skyvern/forge/api_app.py)
- [skyvern/forge/forge_app.py](skyvern/forge/forge_app.py)
- [skyvern/forge/sdk/copilot/llm_config.py](skyvern/forge/sdk/copilot/llm_config.py)
- [skyvern/forge/sdk/routes/internal_llms.py](skyvern/forge/sdk/routes/internal_llms.py)
- [tests/unit/test_internal_llms.py](tests/unit/test_internal_llms.py)
- [tests/unit/test_workflow_copilot_llm_config.py](tests/unit/test_workflow_copilot_llm_config.py)
- [uv.lock](uv.lock)

</details>





This document provides a comprehensive overview of Skyvern, an AI-powered browser automation system that uses Large Language Models (LLMs) and computer vision to automate browser-based workflows. This page covers the system's purpose, high-level architecture, major components, and core concepts.

**Scope**: This page introduces the overall system architecture and key concepts. For detailed information about specific subsystems, see:
- Core automation engine: [ForgeAgent and Step Execution](#3.1)
- Workflow system: [Workflow Execution Service](#5.1)
- LLM integration: [LLM Integration](#4)
- Frontend application: [Frontend Application](#7)
- Script generation: [Script Generation System](#6)

**Sources**: [README.md:1-150](), [fern/openapi/skyvern_openapi.json:1-105](), [pyproject.toml:1-160]()

## System Purpose

Skyvern automates browser-based workflows by combining AI decision-making with browser automation libraries like Playwright. Unlike traditional automation solutions that rely on brittle XPath selectors, Skyvern uses Vision LLMs to understand web pages and execute actions, making it resilient to website layout changes and capable of working on previously unseen websites [README.md:26-54]().

The system supports two execution paradigms:
1. **Agent-based execution**: AI makes real-time decisions about which actions to take.
2. **Script-based execution**: Pre-generated code executes cached workflows for faster performance [README.md:132-150]().

**Sources**: [README.md:26-150]()

## High-Level Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["CLI (skyvern.cli)"]
        WebUI["React Web UI (skyvern-frontend)"]
        PythonSDK["Python SDK (skyvern.client)"]
        TypeScriptSDK["TypeScript SDK (@skyvern/client)"]
    end
    
    subgraph "API Layer (FastAPI)"
        AgentProtocol["agent_protocol.py<br/>/v1/run/tasks<br/>/v1/run/workflows"]
        RunService["run_service.py"]
        WorkflowService["WorkflowService"]
    end
    
    subgraph "Execution Layer"
        AsyncExecutor["AsyncExecutor"]
        ForgeAgent["ForgeAgent"]
        TaskV2Executor["TaskV2 (Cruise)"]
        ScriptExecutor["Script Executor"]
    end
    
    subgraph "Core Services"
        WorkflowContextMgr["WorkflowRunContext"]
        BrowserManager["BrowserContextFactory"]
        LLMFactory["LLMAPIHandlerFactory"]
        ArtifactManager["ArtifactManager"]
    end
    
    subgraph "Data Persistence"
        Database["SQLite/PostgreSQL<br/>SQLAlchemy Models"]
        Storage["S3/Azure/Local<br/>Artifacts"]
    end
    
    CLI --> AgentProtocol
    WebUI --> AgentProtocol
    PythonSDK --> AgentProtocol
    TypeScriptSDK --> AgentProtocol
    
    AgentProtocol --> RunService
    AgentProtocol --> WorkflowService
    
    RunService --> AsyncExecutor
    WorkflowService --> AsyncExecutor
    
    AsyncExecutor --> ForgeAgent
    AsyncExecutor --> TaskV2Executor
    AsyncExecutor --> ScriptExecutor
    
    ForgeAgent --> BrowserManager
    ForgeAgent --> LLMFactory
    
    ForgeAgent --> Database
    ArtifactManager --> Storage
```

**System Architecture Layers**

| Layer | Components | Purpose |
|-------|-----------|---------|
| Entry Points | CLI, Web UI, SDKs | User-facing interfaces for submitting tasks and workflows. |
| API Layer | FastAPI routes [fern/openapi/skyvern_openapi.json:9-227](), service classes | RESTful API endpoints and business logic. |
| Execution Layer | `ForgeAgent`, `TaskV2`, `ScriptExecutor` | Orchestrates browser automation and AI decision-making. |
| Core Services | Context management, browser management, LLM integration | Shared infrastructure services. |
| Data Persistence | `SQLAlchemy`, S3/Azure | Stores metadata, artifacts, and generated code. |

**Sources**: [fern/openapi/skyvern_openapi.json:1-227](), [pyproject.toml:22-160](), [docker-compose.yml:20-150]()

## Entry Points and User Interfaces

```mermaid
graph LR
    subgraph "User Interfaces"
        CLI_Commands["CLI Commands<br/>skyvern.cli"]
        ReactApp["React App<br/>localhost:8080"]
        SDK_Python["Python SDK<br/>Skyvern()"]
        SDK_TS["TypeScript SDK<br/>@skyvern/client"]
    end
    
    subgraph "API Endpoints"
        POST_Task["/v1/run/tasks"]
        POST_Workflow["/v1/run/agents"]
        GET_Run["/v1/runs/{run_id}"]
    end
    
    CLI_Commands --> POST_Task
    ReactApp --> POST_Task
    SDK_Python --> POST_Task
    SDK_TS --> POST_Task
    
    SDK_Python -- "Uses" --> SyncClientWrapper["SyncClientWrapper"]
    SDK_TS -- "Uses" --> SkyvernClient["SkyvernClient"]
```

**Entry Point Details**

1.  **CLI**: Command-line interface for local development. Commands like `skyvern quickstart` initialize the environment and database [README.md:81-91]().
2.  **Web UI**: React-based frontend providing visual workflow editing and task monitoring [docker-compose.yml:151-177]().
3.  **Python SDK (`skyvern.client`)**: Programmatic access via `Skyvern` class. It uses `SyncClientWrapper` or `AsyncClientWrapper` to communicate with the API [skyvern/client/client.py:64-128]().
4.  **TypeScript SDK (`@skyvern/client`)**: Provides typed access to Skyvern APIs for Node.js environments [skyvern-ts/client/package.json:2-10]().

**Sources**: [skyvern/client/client.py:64-162](), [skyvern-ts/client/package.json:1-51](), [README.md:81-141](), [fern/openapi/skyvern_openapi.json:106-107]()

## Core Execution Models

Skyvern supports three distinct execution models:

### Task V1: Traditional Agent Execution
Traditional execution where the `ForgeAgent` makes decisions step-by-step. Each step involves scraping the page, calling the LLM, and executing actions.
- **Key Classes**: `TaskRunRequest`, `ForgeAgent`.
- **Sources**: [fern/openapi/skyvern_openapi.json:9-105]().

### Task V2: Deep Thinking Workflow Generation (Cruise)
Advanced execution mode where the LLM dynamically generates workflow blocks based on the current page state and user goal.
- **Key Classes**: `TaskV2`, `ThoughtType`.

### Workflow Execution: Structured Automation
Pre-defined workflows execute a sequence of blocks (Task, Code, Loop, etc.).
- **Key Classes**: `WorkflowRunRequest`, `WorkflowRunResponse`.
- **Sources**: [fern/openapi/skyvern_openapi.json:106-227]().

## Core Domain Concepts

### Hierarchy: Workflows → Blocks → Tasks → Steps → Actions

| Entity | Description |
|--------|-------------|
| **Workflow** | A template defining a sequence of logic blocks [skyvern/client/client.py:45](). |
| **WorkflowRun** | A specific execution instance of a workflow [skyvern/client/client.py:47](). |
| **Block** | An individual unit of logic within a workflow (e.g., `TaskBlock`, `CodeBlock`) [skyvern/client/types/__init__.py:12-28](). |
| **Task** | A browser automation unit triggered by a block or direct API call [skyvern/client/client.py:42](). |
| **Action** | An atomic browser operation like `ClickAction` or `InputTextAction` [skyvern/client/types/__init__.py:11-59](). |

**Sources**: [skyvern/client/client.py:13-53](), [skyvern/client/types/__init__.py:9-141]()

### Parameters and Context
The system uses a parameter system to pass data between blocks.
- **`ContextParameter`**: References data from previous blocks or global context [skyvern/client/types/__init__.py:79-95]().
- **Secret Management**: Integrates with Bitwarden, 1Password, and Azure Key Vault for secure credential handling [skyvern/client/types/__init__.py:16-44]().

**Sources**: [skyvern/client/types/__init__.py:16-105](), [docker-compose.yml:130-141]()

## Technology Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Backend** | Python 3.11+ [pyproject.toml:6](), FastAPI [pyproject.toml:43]() | API and Orchestration. |
| **Browser** | Playwright [pyproject.toml:37]() | Headless/Headful browser control. |
| **LLM** | LiteLLM [pyproject.toml:36]() | Multi-provider LLM abstraction (OpenAI, Anthropic, Gemini, etc.). |
| **Database** | SQLAlchemy [pyproject.toml:31](), PostgreSQL/SQLite | Persistence. |
| **Frontend** | React, Vite [skyvern-frontend/src/routes/root/RootLayout.tsx:1]() | User Interface. |
| **Client Gen** | Fern [skyvern/client/client.py:1]() | SDK generation from OpenAPI. |

**Sources**: [pyproject.toml:1-160](), [docker-compose.yml:1-65](), [skyvern-frontend/src/routes/root/RootLayout.tsx:1]()

## Deployment Modes

1.  **Skyvern Cloud**: Managed version with anti-bot and CAPTCHA solving [README.md:59-62]().
2.  **Local (Docker)**: Containerized setup using `docker-compose.yml` which bundles Postgres, the Skyvern API, and the UI [docker-compose.yml:1-151]().
3.  **Local (Pip)**: Direct installation via `pip install "skyvern[all]"` for local Python environments [README.md:70-89]().

**Sources**: [README.md:59-112](), [docker-compose.yml:1-180]()

---

# Page: Getting Started and Deployment

# Getting Started and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.env.example](.env.example)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CLAUDE.md](CLAUDE.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [Dockerfile.ui](Dockerfile.ui)
- [Dockerfile.ui.dockerignore](Dockerfile.ui.dockerignore)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [alembic/README.md](alembic/README.md)
- [docker-compose.yml](docker-compose.yml)
- [docs/developers/browser-automations/overview.mdx](docs/developers/browser-automations/overview.mdx)
- [docs/developers/debugging/faq.mdx](docs/developers/debugging/faq.mdx)
- [docs/developers/debugging/troubleshooting-guide.mdx](docs/developers/debugging/troubleshooting-guide.mdx)
- [docs/developers/getting-started/quickstart.mdx](docs/developers/getting-started/quickstart.mdx)
- [docs/developers/self-hosted/docker.mdx](docs/developers/self-hosted/docker.mdx)
- [docs/developers/self-hosted/kubernetes.mdx](docs/developers/self-hosted/kubernetes.mdx)
- [docs/developers/self-hosted/llm-configuration.mdx](docs/developers/self-hosted/llm-configuration.mdx)
- [docs/developers/self-hosted/overview.mdx](docs/developers/self-hosted/overview.mdx)
- [docs/integrations/local-llms.mdx](docs/integrations/local-llms.mdx)
- [docs/snippets/mcp-content.mdx](docs/snippets/mcp-content.mdx)
- [entrypoint-skyvern.sh](entrypoint-skyvern.sh)
- [entrypoint-skyvernui.sh](entrypoint-skyvernui.sh)
- [nodesource-repo.gpg.key](nodesource-repo.gpg.key)
- [scripts/load_tiktoken.py](scripts/load_tiktoken.py)
- [skyvern-frontend/src/components/GlobalNotificationListener.tsx](skyvern-frontend/src/components/GlobalNotificationListener.tsx)
- [skyvern-frontend/src/components/LLMSetupBanner.tsx](skyvern-frontend/src/components/LLMSetupBanner.tsx)
- [skyvern-frontend/src/hooks/useCustomLLMs.ts](skyvern-frontend/src/hooks/useCustomLLMs.ts)
- [skyvern-frontend/src/hooks/useLLMDiagnostics.ts](skyvern-frontend/src/hooks/useLLMDiagnostics.ts)
- [skyvern-frontend/src/hooks/useVerificationCodeAlert.ts](skyvern-frontend/src/hooks/useVerificationCodeAlert.ts)
- [skyvern-frontend/src/routes/root/RootLayout.tsx](skyvern-frontend/src/routes/root/RootLayout.tsx)
- [skyvern-frontend/src/routes/settings/Settings.tsx](skyvern-frontend/src/routes/settings/Settings.tsx)
- [skyvern/analytics.py](skyvern/analytics.py)
- [skyvern/cli/browser.py](skyvern/cli/browser.py)
- [skyvern/cli/core/result.py](skyvern/cli/core/result.py)
- [skyvern/cli/credentials.py](skyvern/cli/credentials.py)
- [skyvern/cli/database.py](skyvern/cli/database.py)
- [skyvern/cli/doctor.py](skyvern/cli/doctor.py)
- [skyvern/cli/init_command.py](skyvern/cli/init_command.py)
- [skyvern/cli/llm_setup.py](skyvern/cli/llm_setup.py)
- [skyvern/cli/mcp.py](skyvern/cli/mcp.py)
- [skyvern/cli/quickstart.py](skyvern/cli/quickstart.py)
- [skyvern/cli/run_commands.py](skyvern/cli/run_commands.py)
- [skyvern/cli/status.py](skyvern/cli/status.py)
- [skyvern/cli/tasks.py](skyvern/cli/tasks.py)
- [skyvern/cli/utils.py](skyvern/cli/utils.py)
- [skyvern/cli/workflow.py](skyvern/cli/workflow.py)
- [skyvern/forge/api_app.py](skyvern/forge/api_app.py)
- [skyvern/forge/forge_app.py](skyvern/forge/forge_app.py)
- [skyvern/forge/sdk/copilot/llm_config.py](skyvern/forge/sdk/copilot/llm_config.py)
- [skyvern/forge/sdk/routes/internal_llms.py](skyvern/forge/sdk/routes/internal_llms.py)
- [skyvern/utils/__init__.py](skyvern/utils/__init__.py)
- [tests/unit/test_cli_commands.py](tests/unit/test_cli_commands.py)
- [tests/unit/test_init_command.py](tests/unit/test_init_command.py)
- [tests/unit/test_init_mcp.py](tests/unit/test_init_mcp.py)
- [tests/unit/test_internal_llms.py](tests/unit/test_internal_llms.py)
- [tests/unit/test_quickstart_browser_install.py](tests/unit/test_quickstart_browser_install.py)
- [tests/unit/test_quickstart_server_extra.py](tests/unit/test_quickstart_server_extra.py)
- [tests/unit/test_run_commands_cleanup.py](tests/unit/test_run_commands_cleanup.py)
- [tests/unit/test_workflow_copilot_llm_config.py](tests/unit/test_workflow_copilot_llm_config.py)

</details>



Skyvern is an AI-powered browser automation system designed to replace brittle XPath-based scripts with Vision LLM reasoning. This page covers the installation, configuration, and deployment workflows for both local development and production environments.

## System Initialization and Data Flow

The initialization process bridges the gap between natural language intent and the underlying automation engine. When a user initiates Skyvern, the system configures a `ForgeApp` container [skyvern/forge/forge_app.py:65-120](), which orchestrates database connections, LLM handlers, and browser management.

### Initialization Sequence Diagram

The following diagram illustrates the flow from the CLI `quickstart` command to a running FastAPI server.

**Initialization and Startup Flow**
```mermaid
sequenceDiagram
    participant CLI as "skyvern quickstart"
    participant Init as "init_command.py"
    participant DB as "AgentDB (SQLAlchemy)"
    participant Forge as "ForgeApp"
    participant API as "FastAPI (api_app.py)"

    CLI->>Init: _ensure_playwright_chromium()
    Init->>Init: playwright install chromium
    CLI->>Init: setup_llm_providers()
    Init->>Init: update_or_add_env_var()
    CLI->>DB: start_forge_app()
    DB->>DB: Base.metadata.create_all()
    CLI->>Forge: create_forge_app()
    Forge->>Forge: register_aes_encryptor()
    CLI->>API: uvicorn.run(api_app)
    API->>API: start_cleanup_scheduler()
    API->>API: ensure_local_api_key()
```
**Sources:** [skyvern/cli/init_command.py:105-165](), [skyvern/forge/api_app.py:37-66](), [skyvern/forge/forge_app.py:123-150](), [skyvern/cli/llm_setup.py:89-120]()

## Local Installation

Skyvern supports two primary local installation methods: `pip` for Python-native environments and `Docker Compose` for containerized isolation.

### Option A: Pip Installation (Recommended)
This method installs Skyvern as a CLI tool. It requires Python 3.11-3.13 [.pre-commit-config.yaml:18-20]().

1. **Install:** `pip install "skyvern[all]"` [README.md:82]()
2. **Initialize:** `skyvern quickstart` [README.md:88]()
   - This command interactively configures LLM providers [skyvern/cli/llm_setup.py:95]() and sets up the local SQLite database at `~/.skyvern/data.db` [README.md:68]().
   - It also triggers `playwright install chromium` if the browser is missing [skyvern/cli/init_command.py:125-139]().

### Option B: Docker Compose
Docker Compose is the preferred method for production-like local testing, as it bundles a PostgreSQL instance.

| Service | Image | Role |
| :--- | :--- | :--- |
| `postgres` | `postgres:14-alpine` | Primary data store for tasks, workflows, and artifacts [docker-compose.yml:3](). |
| `skyvern` | `skyvern:latest` | The backend API and automation engine [docker-compose.yml:21](). |
| `skyvern-ui` | `skyvern-ui:latest` | React-based management dashboard [docker-compose.yml:160](). |

**Sources:** [docker-compose.yml:1-178](), [README.md:93-112]()

## Configuration and Environment Variables

Skyvern uses a `Settings` singleton to manage configuration [skyvern/forge/forge_app.py:125](). Secrets and provider settings are loaded from a `.env` file.

### Key Environment Variables
| Variable | Description | Default / Example |
| :--- | :--- | :--- |
| `DATABASE_STRING` | SQLAlchemy connection string | `postgresql+psycopg://skyvern@localhost/skyvern` [.env.example:140]() |
| `LLM_KEY` | The primary model for reasoning | `OPENAI_GPT5_5` or `ANTHROPIC_CLAUDE4.7_OPUS` [.env.example:96-105]() |
| `BROWSER_TYPE` | Headless vs Headful mode | `chromium-headful` [.env.example:119]() |
| `BROWSER_STREAMING_MODE` | Method for UI live-view | `cdp` (Chrome DevTools Protocol) or `vnc` [.env.example:6]() |

**Sources:** [.env.example:1-168](), [skyvern/cli/llm_setup.py:29-87]()

## Deployment Architectures

### Docker Deployment
The `Dockerfile` uses a multi-stage build. It first uses `uv` to resolve dependencies [Dockerfile:5-9]() and then installs Playwright system dependencies and Tesseract OCR for vision tasks [Dockerfile:20-27]().

**Backend Component Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserGoal["'Find the cheapest flight'"]
        WorkflowIntent["'Automate Geico login'"]
    end

    subgraph "Code Entity Space (Backend)"
        API["FastAPI (api_app.py)"]
        Forge["ForgeApp (forge_app.py)"]
        Agent["ForgeAgent (agent.py)"]
        DB["AgentDB (agent_db.py)"]
        LLM["LLMAPIHandler (api_handler.py)"]
    end

    UserGoal --> API
    API --> Forge
    Forge --> Agent
    Agent --> LLM
    Agent --> DB
```
**Sources:** [skyvern/forge/api_app.py:49-55](), [skyvern/forge/forge_app.py:65-120](), [skyvern/forge/sdk/api/llm/api_handler.py:20]()

### Kubernetes Deployment
Skyvern provides Helm charts (located in `k8s/charts/`) for orchestration. Key considerations for K8s:
- **Persistence:** Mount volumes for `/data/artifacts`, `/data/videos`, and `/data/browser_sessions` [docker-compose.yml:36-43]().
- **Health Checks:** The system exposes a heartbeat endpoint at `/api/v1/heartbeat` [docker-compose.yml:154]().
- **Networking:** Ensure the UI can reach the API via `VITE_API_BASE_URL` [README.md:139]().

## Diagnostics and Maintenance

### The Doctor Command
The `skyvern doctor` command (implemented in `skyvern/cli/doctor.py`) performs a suite of diagnostic checks:
1. **Environment:** Validates the presence of `.env` and required keys.
2. **Database:** Checks connectivity to the `DATABASE_STRING`.
3. **Browser:** Verifies Playwright executable paths [skyvern/cli/init_command.py:80-92]().
4. **LLM:** Tests connectivity to the configured `LLM_KEY` provider.

### Cleanup Services
The backend runs background tasks to manage disk usage:
- `start_cleanup_scheduler()`: Cleans up old task logs and database entries [skyvern/forge/api_app.py:58-65]().
- `start_temp_artifact_sweep()`: Removes expired screenshots and recordings [skyvern/forge/api_app.py:59]().

**Sources:** [skyvern/forge/api_app.py:57-66](), [skyvern/cli/run_commands.py:65-82]()

---

# Page: SDK and Third-Party Integrations

# SDK and Third-Party Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.yamlfmt](.yamlfmt)
- [bitwarden-cli-server/Dockerfile](bitwarden-cli-server/Dockerfile)
- [bitwarden-cli-server/README.md](bitwarden-cli-server/README.md)
- [bitwarden-cli-server/entrypoint.sh](bitwarden-cli-server/entrypoint.sh)
- [docs/api-reference/openapi.json](docs/api-reference/openapi.json)
- [docs/docs.json](docs/docs.json)
- [docs/integrations/cli.mdx](docs/integrations/cli.mdx)
- [docs/integrations/make.mdx](docs/integrations/make.mdx)
- [docs/integrations/n8n.mdx](docs/integrations/n8n.mdx)
- [docs/integrations/workato.mdx](docs/integrations/workato.mdx)
- [docs/integrations/zapier.mdx](docs/integrations/zapier.mdx)
- [docs/sdk-reference/complete-reference.mdx](docs/sdk-reference/complete-reference.mdx)
- [docs/sdk-reference/overview.mdx](docs/sdk-reference/overview.mdx)
- [docs/style.css](docs/style.css)
- [fern/browser-sessions/introduction.mdx](fern/browser-sessions/introduction.mdx)
- [fern/credentials/bitwarden.mdx](fern/credentials/bitwarden.mdx)
- [fern/credentials/credit-cards.mdx](fern/credentials/credit-cards.mdx)
- [fern/credentials/introduction.mdx](fern/credentials/introduction.mdx)
- [fern/credentials/passwords.mdx](fern/credentials/passwords.mdx)
- [fern/credentials/totp.mdx](fern/credentials/totp.mdx)
- [fern/docs.yml](fern/docs.yml)
- [fern/getting-started/prompting-guide.mdx](fern/getting-started/prompting-guide.mdx)
- [fern/getting-started/skyvern-in-action.mdx](fern/getting-started/skyvern-in-action.mdx)
- [fern/integrations/cli.mdx](fern/integrations/cli.mdx)
- [fern/integrations/mcp.mdx](fern/integrations/mcp.mdx)
- [fern/openapi/skyvern_openapi.json](fern/openapi/skyvern_openapi.json)
- [fern/running-tasks/advanced-features.mdx](fern/running-tasks/advanced-features.mdx)
- [packages/skyvern-ui/pyproject.toml](packages/skyvern-ui/pyproject.toml)
- [pyproject.toml](pyproject.toml)
- [skyvern-ts/client/package-lock.json](skyvern-ts/client/package-lock.json)
- [skyvern-ts/client/package.json](skyvern-ts/client/package.json)
- [skyvern-ts/client/src/Client.ts](skyvern-ts/client/src/Client.ts)
- [skyvern-ts/client/src/api/client/requests/CreateBrowserSessionRequest.ts](skyvern-ts/client/src/api/client/requests/CreateBrowserSessionRequest.ts)
- [skyvern-ts/client/src/version.ts](skyvern-ts/client/src/version.ts)
- [skyvern-ts/client/tests/wire/main.test.ts](skyvern-ts/client/tests/wire/main.test.ts)
- [skyvern/cli/mcp_commands.py](skyvern/cli/mcp_commands.py)
- [skyvern/cli/setup_commands.py](skyvern/cli/setup_commands.py)
- [skyvern/client/__init__.py](skyvern/client/__init__.py)
- [skyvern/client/client.py](skyvern/client/client.py)
- [skyvern/client/core/client_wrapper.py](skyvern/client/core/client_wrapper.py)
- [skyvern/client/raw_client.py](skyvern/client/raw_client.py)
- [skyvern/client/types/__init__.py](skyvern/client/types/__init__.py)
- [skyvern/client/types/artifact_type.py](skyvern/client/types/artifact_type.py)
- [skyvern/client/types/for_loop_block.py](skyvern/client/types/for_loop_block.py)
- [skyvern/client/types/for_loop_block_loop_blocks_item.py](skyvern/client/types/for_loop_block_loop_blocks_item.py)
- [skyvern/client/types/for_loop_block_yaml_loop_blocks_item.py](skyvern/client/types/for_loop_block_yaml_loop_blocks_item.py)
- [skyvern/client/types/validation_block_yaml.py](skyvern/client/types/validation_block_yaml.py)
- [skyvern/client/types/while_loop_block.py](skyvern/client/types/while_loop_block.py)
- [skyvern/client/types/while_loop_block_loop_blocks_item.py](skyvern/client/types/while_loop_block_loop_blocks_item.py)
- [skyvern/client/types/while_loop_block_yaml.py](skyvern/client/types/while_loop_block_yaml.py)
- [skyvern/client/types/while_loop_block_yaml_loop_blocks_item.py](skyvern/client/types/while_loop_block_yaml_loop_blocks_item.py)
- [skyvern/client/types/workflow_definition_blocks_item.py](skyvern/client/types/workflow_definition_blocks_item.py)
- [skyvern/client/types/workflow_definition_yaml_blocks_item.py](skyvern/client/types/workflow_definition_yaml_blocks_item.py)
- [tests/unit/test_mcp_commands.py](tests/unit/test_mcp_commands.py)
- [tests/unit/test_setup_commands.py](tests/unit/test_setup_commands.py)
- [uv.lock](uv.lock)

</details>



Skyvern provides a comprehensive suite of SDKs and integrations designed to bridge the gap between natural language intent and browser automation. These tools allow external consumers to programmatically trigger tasks, manage workflows, and integrate Skyvern's autonomous capabilities into existing AI ecosystems like LangChain, LlamaIndex, and various automation platforms.

## SDK Architecture and Fern Generation

Skyvern utilizes **Fern** to generate its client SDKs from an OpenAPI specification [fern/openapi/skyvern_openapi.json:1-7](). This ensures that the Python and TypeScript SDKs remain in sync with the backend API surface and provides consistent method naming across languages [fern/openapi/skyvern_openapi.json:89-90]().

### Client Structure
The SDKs are organized around a central client class that provides access to specialized sub-clients for agents, artifacts, schedules, and scripts [skyvern/client/client.py:149-151]().

| Component | Role | Code Entity |
| :--- | :--- | :--- |
| **Main Client** | Entry point for all API interactions | `Skyvern` [skyvern/client/client.py:83]() |
| **Sync Wrapper** | Handles synchronous HTTP requests via `httpx` | `SyncClientWrapper` [skyvern/client/core/client_wrapper.py:45]() |
| **Async Wrapper** | Handles asynchronous HTTP requests | `AsyncClientWrapper` [skyvern/client/core/client_wrapper.py:64]() |
| **Environment** | Configures target (Cloud vs Local) | `SkyvernEnvironment` [skyvern/client/environment.py:5]() |

### Data Flow: SDK to Backend
The following diagram illustrates how a call to `run_task` propagates through the SDK layers to the Skyvern API.

**SDK Request Propagation**
```mermaid
graph TD
    User["User Code"] -- "run_task(prompt=...)" --> SkyvernClient["Skyvern Class (client.py)"]
    SkyvernClient -- "wraps" --> Wrapper["SyncClientWrapper (client_wrapper.py)"]
    Wrapper -- "executes" --> HttpClient["HttpClient (http_client.py)"]
    HttpClient -- "POST /v1/run/tasks" --> API["Skyvern API (agent_protocol.py)"]
    
    subgraph "SDK Entity Space"
        SkyvernClient
        Wrapper
        HttpClient["HttpClient (core/http_client.py)"]
    end
    
    subgraph "Backend Space"
        API["FastAPI App (api_app.py)"]
    end
```
Sources: [skyvern/client/client.py:147-148](), [skyvern/client/core/client_wrapper.py:56-61](), [fern/openapi/skyvern_openapi.json:9-16]()

## Python SDK
The Python SDK is the primary integration point for backend engineering teams. It is distributed as the `skyvern` package and supports both synchronous and asynchronous execution modes [skyvern/client/client.py:83-133]().

### Key Methods
*   **`run_task`**: Executes a single autonomous prompt using the agent engine [skyvern/client/client.py:147-170]().
*   **`run_workflow`**: Triggers a predefined workflow by ID with specific parameters [fern/openapi/skyvern_openapi.json:113-185]().
*   **`upload_file`**: Handles artifact staging for tasks requiring file uploads [skyvern/client/client.py:64]().

Sources: [skyvern/client/client.py:83-170](), [fern/openapi/skyvern_openapi.json:9-105]()

## TypeScript SDK
The TypeScript SDK (`@skyvern/client`) provides a native interface for web applications and Node.js environments [skyvern-ts/client/package.json:2-3](). It mirrors the Python SDK functionality but is optimized for the JavaScript ecosystem [skyvern-ts/client/src/Client.ts:20-25]().

### Integration Pattern
The `SkyvernClient` class manages sub-clients for artifacts, scripts, schedules, and agents [skyvern-ts/client/src/Client.ts:45-59]().

```typescript
import { SkyvernClient } from "@skyvern/client";
const skyvern = new SkyvernClient({ apiKey: "YOUR_API_KEY" });
await skyvern.runTask({ prompt: "Find the top 3 posts on Hacker News." });
```
Sources: [skyvern-ts/client/package.json:1-50](), [skyvern-ts/client/src/Client.ts:71-81](), [fern/openapi/skyvern_openapi.json:98-101]()

## Model Context Protocol (MCP) Integration
Skyvern implements an MCP server, allowing it to be used as a tool by MCP-compatible hosts (like Claude Desktop).

*   **CLI Entrypoint**: The MCP server can be started via `skyvern mcp start` [skyvern/cli/mcp_commands.py:17-21]().
*   **Tool Exposure**: It exposes Skyvern's capabilities (running tasks and workflows) as tools that can be dynamically called by an LLM [skyvern/cli/mcp_commands.py:12-15]().

Sources: [skyvern/cli/mcp_commands.py:12-21](), [fern/integrations/mcp.mdx:1-10]()

## External Integration Patterns

Skyvern is designed to be consumed by low-code and no-code automation platforms through standardized integration patterns.

### Supported Platforms
Skyvern provides official or documented integration patterns for:
*   **Zapier**: Trigger Skyvern tasks from thousands of apps [docs/integrations/zapier.mdx:1-5]().
*   **Make.com**: Build complex visual automations with Skyvern blocks [docs/integrations/make.mdx:1-5]().
*   **n8n**: Integrate Skyvern into self-hosted workflow automations [docs/integrations/n8n.mdx:1-5]().
*   **Workato**: Enterprise-grade automation and integration [docs/integrations/workato.mdx:1-5]().

### Webhook Callbacks
For long-running tasks, Skyvern supports webhook callbacks. Consumers provide a `webhook_url` in the `TaskRunRequest` [fern/openapi/skyvern_openapi.json:58](). The backend sends a POST request to this URL upon task completion, failure, or status change [fern/openapi/skyvern_openapi.json:177]().

**Natural Language to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Intent"
        Intent["'Automate my expense report'"]
    end

    subgraph "Consumer Space"
        Zapier["Zapier / Make.com"]
        CLI["Skyvern CLI"]
        MCP["MCP Host (Claude)"]
    end

    subgraph "Skyvern Integration Layer"
        SDK["skyvern.client.Skyvern"]
        MCPServer["skyvern.cli.mcp_commands.start"]
        Webhook["Webhook Callback"]
    end

    Intent --> Zapier
    Intent --> CLI
    Intent --> MCP
    
    Zapier -- "HTTP POST" --> API["Skyvern API"]
    CLI -- "calls" --> SDK
    MCP -- "calls" --> MCPServer
    SDK -- "API Call" --> API
    MCPServer -- "calls" --> API
    API -- "notifies" --> Webhook
```
Sources: [skyvern/client/client.py:83](), [skyvern/cli/mcp_commands.py:17](), [fern/openapi/skyvern_openapi.json:9-16]()

## LLM Orchestration (LangChain & LlamaIndex)
Skyvern extends its reach into the LLM orchestration space by allowing it to act as a "Browser Tool" within an agentic loop.

*   **LangChain**: Integrates as a tool that can be used by LangChain agents to interact with the live web [docs/docs.json:49]().
*   **LlamaIndex**: Used for data retrieval where Skyvern navigates to a site, extracts data, and feeds it back into a RAG pipeline [docs/docs.json:49]().

Sources: [docs/docs.json:49](), [pyproject.toml:37]() (LiteLLM support for multi-provider routing).

---

# Page: Architecture Overview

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

# Page: Backend Service and Application Initialization

# Backend Service and Application Initialization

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
- [tests/unit/test_workflow_browser_profile_id.py](tests/unit/test_workflow_browser_profile_id.py)
- [tests/unit/test_workflow_copilot_llm_config.py](tests/unit/test_workflow_copilot_llm_config.py)
- [tests/unit/test_workflow_run_parameter_batching.py](tests/unit/test_workflow_run_parameter_batching.py)

</details>



This page details the setup and initialization of the Skyvern backend services, focusing on the FastAPI applications `api_app.py` and `forge_app.py`. It covers middleware configuration, route registration, and critical startup routines such as database migration, credential generation, and display management. The page also explains the role and implementation of the `Settings` singleton for managing application configuration.

## FastAPI Application Setup

Skyvern's backend is built using FastAPI, with two primary application entry points: `api_app.py` and `forge_app.py`.

### `api_app.py`

The `api_app.py` file is responsible for creating and configuring the main FastAPI application instance that serves the public API.

#### Application Factory

The `create_api_app` function [skyvern/forge/api_app.py:200-200]() acts as the factory for the FastAPI application. It performs the following key steps:

1.  **Middleware Configuration**:
    *   `RequestLoggingMiddleware`: Logs incoming requests and their responses [skyvern/forge/api_app.py:204-204]().
    *   `SecurityHeadersMiddleware`: Adds security-related HTTP headers like `X-Frame-Options` and `Content-Security-Policy` [skyvern/forge/api_app.py:78-97]().
    *   `CORSMiddleware`: Configures Cross-Origin Resource Sharing based on `settings.ALLOWED_ORIGINS` and `settings.ALLOWED_ORIGIN_REGEX` [skyvern/forge/api_app.py:99-107]().
    *   `RawContextMiddleware`: Provides a context for each request, including an `execution_date` generated by `ExecutionDatePlugin` [skyvern/forge/api_app.py:206-207]().
    *   `SkyvernContextMiddleware`: Manages the `SkyvernContext` for each request, which is crucial for tracing and request-scoped data [skyvern/forge/api_app.py:208-208]().

2.  **Exception Handlers**:
    *   Custom handlers for `SkyvernHTTPException` [skyvern/forge/api_app.py:210-210]() and `RequestValidationError` [skyvern/forge/api_app.py:211-211]() are registered to provide consistent error responses. The `RequestValidationError` handler sanitizes error details [skyvern/forge/api_app.py:131-140]().

3.  **Route Registration**:
    *   The application includes routers for various functionalities:
        *   `base_router`, `legacy_base_router`, `legacy_v2_router`: Core API routes [skyvern/forge/api_app.py:213-215]().
        *   `google_oauth_router`, `microsoft_oauth_router`: OAuth authentication flows [skyvern/forge/api_app.py:216-217]().
        *   `google_sheets_router`: Google Sheets integration [skyvern/forge/api_app.py:218-218]().
        *   `internal_auth`, `internal_llms`: Internal API endpoints [skyvern/forge/api_app.py:219-220]().
    *   `register_agent_route_aliases` [skyvern/forge/api_app.py:167-167]() creates `/agents` aliases for `/workflows` routes, ensuring backward compatibility while rebranding.

4.  **OpenAPI Schema Customization**:
    *   The `custom_openapi` function [skyvern/forge/api_app.py:149-165]() customizes the OpenAPI schema, adding server definitions for Cloud, Staging, and Local environments.

#### Startup and Shutdown Events

The FastAPI application leverages `lifespan` events for initialization and cleanup:

*   **Startup (`_startup_event`)**:
    *   Ensures the SQLite database directory exists if using SQLite [skyvern/forge/api_app.py:227-227]().
    *   Initializes the `ForgeApp` singleton [skyvern/forge/api_app.py:228-228]().
    *   Performs database migrations using Alembic [skyvern/forge/api_app.py:230-230]().
    *   Ensures a local organization and API key exist for local deployments [skyvern/forge/api_app.py:231-232]().
    *   Loads custom LLM configurations from the database [skyvern/forge/api_app.py:233-233]().
    *   Initializes tracing [skyvern/forge/api_app.py:234-234]().
    *   Starts cleanup and workflow schedule services [skyvern/forge/api_app.py:235-236]().
    *   Registers LLM model cost overrides [skyvern/forge/api_app.py:237-237]().
    *   Initializes the `interpretation_registry` [skyvern/forge/api_app.py:238-238]().
    *   Calls `forge_app.api_app_startup_event` if defined [skyvern/forge/api_app.py:239-239]().

*   **Shutdown (`_shutdown_event`)**:
    *   Stops cleanup and workflow schedule services [skyvern/forge/api_app.py:243-244]().
    *   Calls `forge_app.api_app_shutdown_event` if defined [skyvern/forge/api_app.py:245-245]().

```mermaid
graph TD
    A[create_api_app()] --> B{FastAPI App Instance}
    B --> C[Middleware Configuration]
    C --> C1[RequestLoggingMiddleware]
    C --> C2[SecurityHeadersMiddleware]
    C --> C3[CORSMiddleware]
    C --> C4[RawContextMiddleware]
    C --> C5[SkyvernContextMiddleware]
    B --> D[Exception Handlers]
    D --> D1[SkyvernHTTPException]
    D --> D2[RequestValidationError]
    B --> E[Route Registration]
    E --> E1[Core API Routes]
    E --> E2[OAuth Routes]
    E --> E3[Google Sheets Routes]
    E --> E4[Internal Routes]
    E --> E5[register_agent_route_aliases]
    B --> F[OpenAPI Schema Customization]
    B --> G[Lifespan Events]
    G --> G1[Startup Event]
    G1 --> G1a[Ensure SQLite Dir]
    G1 --> G1b[Initialize ForgeApp]
    G1 --> G1c[Run DB Migrations]
    G1 --> G1d[Ensure Local Org/API Key]
    G1 --> G1e[Load Custom LLM Configs]
    G1 --> G1f[Initialize Tracing]
    G1 --> G1g[Start Cleanup/Workflow Schedulers]
    G1 --> G1h[Register LLM Cost Overrides]
    G1 --> G1i[Initialize Interpretation Registry]
    G1 --> G1j[Call forge_app.api_app_startup_event]
    G --> G2[Shutdown Event]
    G2 --> G2a[Stop Cleanup/Workflow Schedulers]
    G2 --> G2b[Call forge_app.api_app_shutdown_event]
```
**Diagram: FastAPI Application Initialization Flow**
Sources: [skyvern/forge/api_app.py:1-247]()

### `forge_app.py`

The `forge_app.py` file defines the `ForgeApp` class, which acts as a central dependency injection container for various services and clients used throughout the Skyvern backend. The `create_forge_app` function [skyvern/forge/forge_app.py:123-123]() initializes this singleton.

#### `ForgeApp` Services

The `ForgeApp` class [skyvern/forge/forge_app.py:65-121]() holds instances of numerous services, including:

*   `SETTINGS_MANAGER`: The application settings singleton.
*   `DATABASE`, `REPLICA_DATABASE`: Database clients for read/write and read-only operations.
*   `STORAGE`: Artifact storage (S3, Azure Blob, GCS).
*   `CACHE`: Caching mechanism.
*   `ARTIFACT_MANAGER`: Manages artifacts.
*   `BROWSER_MANAGER`: Manages browser instances.
*   `EXPERIMENTATION_PROVIDER`: Handles experimentation features.
*   `RATE_LIMITER`: Manages API rate limits.
*   Various `LLM_API_HANDLER` instances: Specific LLM handlers for different tasks (e.g., `LLM_API_HANDLER`, `SECONDARY_LLM_API_HANDLER`, `SCRIPT_GENERATION_LLM_API_HANDLER`, `WORKFLOW_COPILOT_LLM_API_HANDLER`).
*   `OPENAI_CLIENT`, `ANTHROPIC_CLIENT`, `UI_TARS_CLIENT`, `YUTORI_CLIENT`: Specific LLM provider clients.
*   `AZURE_CLIENT_FACTORY`, `GCP_CLIENT_FACTORY`: Factories for cloud service clients.
*   `WORKFLOW_CONTEXT_MANAGER`, `WORKFLOW_SERVICE`: Workflow management services.
*   `AGENT_FUNCTION`: Agent function registry.
*   `PERSISTENT_SESSIONS_MANAGER`: Manages persistent browser sessions.
*   `BROWSER_SESSION_RECORDING_SERVICE`: Handles browser session recording.
*   Various `CREDENTIAL_VAULT_SERVICE` instances: Services for managing credentials (Skyvern, Bitwarden, Azure, GCP, Custom).
*   `scrape_exclude`: Function to exclude elements from scraping.
*   `authentication_function`, `authenticate_user_function`: Authentication callbacks.
*   `setup_api_app`, `api_app_startup_event`, `api_app_shutdown_event`: Callbacks for FastAPI app lifecycle.
*   `agent`: The core `ForgeAgent` instance.

#### Initialization Flow

The `create_forge_app` function [skyvern/forge/forge_app.py:123-123]() initializes these services based on the application `settings`:

1.  **Settings**: Retrieves the global `Settings` instance [skyvern/forge/forge_app.py:125-125]().
2.  **Database**: Initializes `AgentDB` for primary and replica databases [skyvern/forge/forge_app.py:131-136]().
3.  **Storage**: Configures `StorageFactory` based on `settings.SKYVERN_STORAGE_TYPE` (S3, Azure Blob, GCS) [skyvern/forge/forge_app.py:138-143]().
4.  **Cache**: Initializes the cache via `CacheFactory` [skyvern/forge/forge_app.py:144-144]().
5.  **Encryption**: Registers an AES encryptor if `settings.ENABLE_ENCRYPTION` is true [skyvern/forge/forge_app.py:147-149]().
6.  **Experimentation**: Sets up `BaseExperimentationProvider` or `NoOpExperimentationProvider` [skyvern/forge/forge_app.py:150-153]().
7.  **Rate Limiter**: Initializes `RateLimiter` or `NoopRateLimiter` [skyvern/forge/forge_app.py:154-157]().
8.  **LLM Clients and Handlers**: Initializes various LLM clients (OpenAI, Anthropic, Yutori) and API handlers using `LLMAPIHandlerFactory` [skyvern/forge/forge_app.py:159-209](). This includes configuring `ForgeAsyncHttpxClientWrapper` for OpenAI clients to handle redirects [skyvern/forge/forge_openai_client.py:10-10]().
9.  **Cloud Clients**: Initializes Azure and GCP client factories [skyvern/forge/forge_app.py:210-213]().
10. **Workflow Services**: Initializes `WorkflowContextManager` and `WorkflowService` [skyvern/forge/forge_app.py:214-215]().
11. **Agent Function**: Initializes `AgentFunction` [skyvern/forge/forge_app.py:216-216]().
12. **Browser Management**: Initializes `PersistentSessionsManager` and `BrowserSessionRecordingService` [skyvern/forge/forge_app.py:217-218]().
13. **Credential Vaults**: Sets up various `CredentialVaultService` implementations based on enabled features [skyvern/forge/forge_app.py:219-230]().
14. **Authentication Callbacks**: Assigns authentication functions [skyvern/forge/forge_app.py:231-233]().
15. **API App Callbacks**: Assigns FastAPI app lifecycle callbacks [skyvern/forge/forge_app.py:234-236]().
16. **Forge Agent**: Initializes the core `ForgeAgent` [skyvern/forge/forge_app.py:237-237]().

```mermaid
graph TD
    A[create_forge_app()] --> B[ForgeApp Instance]
    B --> B1[SETTINGS_MANAGER]
    B --> B2[DATABASE & REPLICA_DATABASE]
    B --> B3[STORAGE (S3, Azure, GCS)]
    B --> B4[CACHE]
    B --> B5[ARTIFACT_MANAGER]
    B --> B6[BROWSER_MANAGER]
    B --> B7[EXPERIMENTATION_PROVIDER]
    B --> B8[RATE_LIMITER]
    B --> B9[LLM_API_HANDLER (various types)]
    B --> B10[OPENAI_CLIENT, ANTHROPIC_CLIENT, etc.]
    B --> B11[AZURE_CLIENT_FACTORY, GCP_CLIENT_FACTORY]
    B --> B12[WORKFLOW_CONTEXT_MANAGER]
    B --> B13[WORKFLOW_SERVICE]
    B --> B14[AGENT_FUNCTION]
    B --> B15[PERSISTENT_SESSIONS_MANAGER]
    B --> B16[BROWSER_SESSION_RECORDING_SERVICE]
    B --> B17[CREDENTIAL_VAULT_SERVICES (Skyvern, Bitwarden, Azure, GCP, Custom)]
    B --> B18[Authentication Callbacks]
    B --> B19[API App Callbacks]
    B --> B20[ForgeAgent]
```
**Diagram: ForgeApp Initialization Flow**
Sources: [skyvern/forge/forge_app.py:123-237]()

## Settings Singleton

The `Settings` class [skyvern/config.py:82-82]() is a Pydantic `BaseSettings` subclass that manages all application configurations. It is implemented as a singleton, meaning there is only one instance of `settings` available globally [skyvern/config.py:68-70]().

### Configuration Loading

`Settings` loads configuration values from multiple sources with a defined precedence:

1.  **Environment Variables**: Values set directly in the environment.
2.  **`.env` files**: Loaded from a list of candidate `.env` files. The `_DEFAULT_ENV_FILES` tuple [skyvern/config.py:68-70]() determines the order, with later files having higher precedence. The `EnvIntent` [skyvern/config.py:58-62]() (e.g., `AUTO`, `LOCAL`, `CLOUD`) influences which `.env` files are considered.
3.  **Default Values**: Defined directly in the `Settings` class attributes [skyvern/config.py:84-500]().

### Key Configuration Categories

The `Settings` class includes a wide range of configuration options, categorized for clarity:

*   **Experimentation**: `ENABLE_EXP_ALL_TEXTUAL_ELEMENTS_INTERACTABLE` [skyvern/config.py:86-86]().
*   **Script Reviewer**: `SCRIPT_REVIEW_DAILY_CAP`, `SELF_HEAL_DAILY_CAP` [skyvern/config.py:89-90]().
*   **Modules**: `ADDITIONAL_MODULES` [skyvern/config.py:92-92]().
*   **Browser**: `BROWSER_TYPE`, `BROWSER_REMOTE_DEBUGGING_URL`, `CHROME_EXECUTABLE_PATH`, download limits (`BROWSER_DOWNLOAD_MAX_FILE_SIZE_BYTES`), action timeouts (`BROWSER_ACTION_TIMEOUT_MS`), and various other browser-related settings [skyvern/config.py:94-150]().
*   **Video/HAR/Logs**: `VIDEO_PATH`, `HAR_PATH`, `LOG_PATH`, `TEMP_PATH`, `DOWNLOAD_PATH` [skyvern/config.py:111-120]().
*   **LLM Integration**: `LLM_CONFIG_TEMPERATURE`, `LLM_CONFIG_MAX_TOKENS`, `ENABLE_OPENAI`, `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `GOOGLE_API_KEY`, `AZURE_OPENAI_API_KEY`, `LITELLM_API_KEY`, `OPENROUTER_API_KEY`, `XAI_API_KEY`, and many others for various LLM providers and their specific configurations [skyvern/config.py:152-390]().
*   **Database**: `DATABASE_STRING`, `DATABASE_REPLICA_STRING` [skyvern/config.py:392-393](). The `_default_database_string` function [skyvern/config.py:21-34]() provides a default SQLite path, and `_ensure_sqlite_dir` [skyvern/config.py:37-46]() creates the necessary directory.
*   **Storage**: `SKYVERN_STORAGE_TYPE`, `S3_BUCKET_NAME`, `AZURE_STORAGE_ACCOUNT_NAME`, `GCS_BUCKET_NAME` [skyvern/config.py:395-400]().
*   **Cache**: `CACHE_TYPE`, `REDIS_URL` [skyvern/config.py:402-403]().
*   **Security**: `ALLOWED_ORIGINS`, `ALLOWED_ORIGIN_REGEX`, `ENABLE_ENCRYPTION`, `AES_ENCRYPTION_KEY`, `LOCAL_API_KEY_EXPIRATION_SECONDS` [skyvern/config.py:405-410]().
*   **Tracing**: `ENABLE_TRACING`, `OTEL_EXPORTER_OTLP_ENDPOINT` [skyvern/config.py:412-413]().
*   **Credential Vaults**: `BITWARDEN_CLIENT_ID`, `ONE_PASSWORD_SERVICE_ACCOUNT_TOKEN`, `AZURE_TENANT_ID`, `GCP_PROJECT_ID`, `CUSTOM_CREDENTIAL_SERVICE_URL` [skyvern/config.py:415-425]().
*   **Frontend**: `FRONTEND_URL` [skyvern/config.py:427-427]().
*   **Development/Debugging**: `DEBUG_MODE`, `ENV` [skyvern/config.py:429-430]().

```mermaid
graph TD
    A[Application Start] --> B[Settings Singleton Initialization]
    B --> C{Load Configuration}
    C --> C1[Environment Variables]
    C --> C2[.env Files (Precedence based on EnvIntent)]
    C --> C3[Default Values in Settings Class]
    C --> D[Populated Settings Instance]
    D --> D1[BROWSER_TYPE]
    D --> D2[DATABASE_STRING]
    D --> D3[LLM_API_KEY]
    D --> D4[ALLOWED_ORIGINS]
    D --> D5[...]
    D --> E[ForgeApp Services]
    D --> F[FastAPI App Configuration]
```
**Diagram: Settings Singleton and Configuration Loading**
Sources: [skyvern/config.py:82-500]()

## Startup Initialization Details

Beyond the general FastAPI and ForgeApp setup, several specific initialization steps are crucial for the backend's operation.

### Database Migration

During the FastAPI application's startup, the `_startup_event` function [skyvern/forge/api_app.py:226-240]() executes database migrations. This ensures that the database schema is up-to-date with the application's models.

*   The `forge_app.DATABASE.run_migrations()` method is called [skyvern/forge/api_app.py:230-230](). This method internally uses Alembic to apply any pending migrations defined in the `alembic/versions` directory.
*   The `AgentDB` class [skyvern/forge/forge_app.py:131-131]() is responsible for managing the database connection and migration process.

### Credential Generation and Management

For local development and self-hosted instances, the backend ensures the presence of necessary authentication credentials.

*   `ensure_local_org()`: Creates a default local organization if one doesn't exist [skyvern/forge/api_app.py:231-231]().
*   `ensure_local_api_key()`: Generates or retrieves a local API key for the default organization [skyvern/forge/api_app.py:232-232](). This key is used for authentication with the backend.
*   The `regenerate_local_api_key` function [skyvern/forge/api_app.py:54-54]() can be used to create a new API key.
*   Custom LLM configurations are loaded from the database via `load_custom_llm_configs_from_database()` [skyvern/forge/api_app.py:233-233](). This allows users to define and manage their own LLM providers through the UI [skyvern-frontend/src/routes/settings/Settings.tsx:179-189]().

### Display Management

The `interpretation_registry` [skyvern/forge/api_app.py:238-238]() is initialized during startup. This registry is used by the browser recording service to manage and interpret browser events, which is critical for features like visual automation and debugging.

### LLM Configuration Registration

The `LLMConfigRegistry` [skyvern/forge/sdk/api/llm/config_registry.py:73-73]() is a central component for managing LLM configurations. During startup, `_register_model_cost_overrides()` [skyvern/forge/sdk/api/llm/config_registry.py:31-52]() is called to register specific model details, such as cost overrides for models like `xai/grok-4.5`. This ensures that LiteLLM, used for LLM routing, has accurate information for cost tracking and model capabilities.

The `LLMConfigRegistry` allows for:
*   Registering `LLMConfig` and `LLMRouterConfig` instances [skyvern/forge/sdk/api/llm/config_registry.py:93-107]().
*   Validating configurations, checking for missing environment variables [skyvern/forge/sdk/api/llm/config_registry.py:87-91]().
*   Recording and retrieving configuration issues [skyvern/forge/sdk/api/llm/config_registry.py:109-130]().
*   Registering aliases for existing LLM configurations [skyvern/forge/sdk/api/llm/config_registry.py:132-141]().
*   Dynamically synthesizing `LLMConfig` for generic models or `openrouter` models if not explicitly registered [skyvern/forge/sdk/api/llm/config_registry.py:154-179]().

Sources:
- [skyvern/forge/api_app.py:226-240]()
- [skyvern/forge/api_app.py:230-230]()
- [skyvern/forge/forge_app.py:131-131]()
- [skyvern/forge/api_app.py:231-231]()
- [skyvern/forge/api_app.py:232-232]()
- [skyvern/forge/api_app.py:54-54]()
- [skyvern/forge/api_app.py:233-233]()
- [skyvern-frontend/src/routes/settings/Settings.tsx:179-189]()
- [skyvern/forge/api_app.py:238-238]()
- [skyvern/forge/sdk/api/llm/config_registry.py:73-73]()
- [skyvern/forge/sdk/api/llm/config_registry.py:31-52]()
- [skyvern/forge/sdk/api/llm/config_registry.py:93-107]()
- [skyvern/forge/sdk/api/llm/config_registry.py:87-91]()
- [skyvern/forge/sdk/api/llm/config_registry.py:109-130]()
- [skyvern/forge/sdk/api/llm/config_registry.py:132-141]()
- [skyvern/forge/sdk/api/llm/config_registry.py:154-179]()

---

# Page: Database Layer and Migrations

# Database Layer and Migrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skyvern-frontend/src/routes/workflows/hooks/useScriptVersionCompareQuery.ts](skyvern-frontend/src/routes/workflows/hooks/useScriptVersionCompareQuery.ts)
- [skyvern-frontend/src/routes/workflows/types/scriptTypes.ts](skyvern-frontend/src/routes/workflows/types/scriptTypes.ts)
- [skyvern/forge/sdk/copilot/request_slots.py](skyvern/forge/sdk/copilot/request_slots.py)
- [skyvern/forge/sdk/db/agent_db.py](skyvern/forge/sdk/db/agent_db.py)
- [skyvern/forge/sdk/db/agent_db_test.py](skyvern/forge/sdk/db/agent_db_test.py)
- [skyvern/forge/sdk/db/repositories/artifacts.py](skyvern/forge/sdk/db/repositories/artifacts.py)
- [skyvern/forge/sdk/db/repositories/observer.py](skyvern/forge/sdk/db/repositories/observer.py)
- [skyvern/forge/sdk/db/repositories/otp.py](skyvern/forge/sdk/db/repositories/otp.py)
- [skyvern/forge/sdk/db/repositories/scripts.py](skyvern/forge/sdk/db/repositories/scripts.py)
- [skyvern/forge/sdk/db/repositories/tasks.py](skyvern/forge/sdk/db/repositories/tasks.py)
- [skyvern/forge/sdk/db/repositories/workflow_parameters.py](skyvern/forge/sdk/db/repositories/workflow_parameters.py)
- [skyvern/forge/sdk/db/repositories/workflows.py](skyvern/forge/sdk/db/repositories/workflows.py)
- [skyvern/forge/sdk/routes/scripts.py](skyvern/forge/sdk/routes/scripts.py)
- [skyvern/forge/sdk/schemas/workflow_runs.py](skyvern/forge/sdk/schemas/workflow_runs.py)
- [skyvern/forge/sdk/workflow/code_block_safety.py](skyvern/forge/sdk/workflow/code_block_safety.py)
- [skyvern/forge/sdk/workflow/status_mapping.py](skyvern/forge/sdk/workflow/status_mapping.py)
- [skyvern/schemas/scripts.py](skyvern/schemas/scripts.py)
- [skyvern/services/cached_script_deploy_service.py](skyvern/services/cached_script_deploy_service.py)
- [skyvern/services/workflow_script_service.py](skyvern/services/workflow_script_service.py)
- [tests/unit/forge/sdk/db/test_artifacts_repository.py](tests/unit/forge/sdk/db/test_artifacts_repository.py)
- [tests/unit/forge/sdk/db/test_otp_repository.py](tests/unit/forge/sdk/db/test_otp_repository.py)
- [tests/unit/forge/sdk/db/test_repositories.py](tests/unit/forge/sdk/db/test_repositories.py)
- [tests/unit/forge/sdk/db/test_tasks_repository.py](tests/unit/forge/sdk/db/test_tasks_repository.py)
- [tests/unit/forge/sdk/db/test_update_workflow_definition_fields.py](tests/unit/forge/sdk/db/test_update_workflow_definition_fields.py)
- [tests/unit/test_agent_otp_routing.py](tests/unit/test_agent_otp_routing.py)
- [tests/unit/test_cached_script_deploy_service.py](tests/unit/test_cached_script_deploy_service.py)
- [tests/unit/test_fix_static_actions_in_for_loops.py](tests/unit/test_fix_static_actions_in_for_loops.py)
- [tests/unit/test_get_scripts_query.py](tests/unit/test_get_scripts_query.py)
- [tests/unit/test_partition_cached_blocks_batching.py](tests/unit/test_partition_cached_blocks_batching.py)
- [tests/unit/test_resolve_otp_value.py](tests/unit/test_resolve_otp_value.py)
- [tests/unit/test_stale_context_guards.py](tests/unit/test_stale_context_guards.py)
- [tests/unit/test_task_run_status_sync.py](tests/unit/test_task_run_status_sync.py)
- [tests/unit/test_workflow_copilot_completion_criteria_schema.py](tests/unit/test_workflow_copilot_completion_criteria_schema.py)
- [tests/unit/test_workflow_elapsed_timeout.py](tests/unit/test_workflow_elapsed_timeout.py)
- [tests/unit/test_workflow_run_detail_template_cross_org.py](tests/unit/test_workflow_run_detail_template_cross_org.py)
- [tests/unit/test_workflow_run_minutes_gate.py](tests/unit/test_workflow_run_minutes_gate.py)
- [tests/unit/test_workflow_service_cancel.py](tests/unit/test_workflow_service_cancel.py)
- [tests/unit/workflow/test_cache_invalidation_on_param_change.py](tests/unit/workflow/test_cache_invalidation_on_param_change.py)
- [tests/unit/workflow/test_workflow_run_block_script_run_exposure.py](tests/unit/workflow/test_workflow_run_block_script_run_exposure.py)

</details>



This page details Skyvern's database architecture, focusing on its SQLAlchemy models, the `AgentDB` client, the repository pattern for data access, and the Alembic migration system. It also covers data persistence patterns and the workflow for managing database schema changes.

## Database Architecture Overview

Skyvern utilizes a relational database to store its operational data, including workflows, tasks, runs, artifacts, and various configuration settings. The database interaction is primarily managed through SQLAlchemy, an Object Relational Mapper (ORM), which allows Python objects to map to database tables.

The core components of the database layer include:
*   **SQLAlchemy Models**: Python classes that define the structure of database tables and their relationships.
*   **`AgentDB` Client**: A central client for interacting with the database, providing access to various repositories.
*   **Repository Pattern**: A design pattern that abstracts data access logic, providing a clean API for interacting with specific data entities.
*   **Alembic**: A lightweight database migration tool used to manage schema changes.

### SQLAlchemy Models

SQLAlchemy models are defined in `skyvern/forge/sdk/db/models/` and represent the schema of the database. These models inherit from a common `Base` class [skyvern/forge/sdk/db/repositories/workflow_parameters.py:25-25]() and are used by SQLAlchemy to map Python objects to database rows.

For example, the `TaskModel` [skyvern/forge/sdk/db/repositories/tasks.py:19-24]() defines the structure for storing task-related information, while `WorkflowModel` [skyvern/forge/sdk/db/repositories/workflows.py:23-37]() defines workflows.

Sources:
*   [skyvern/forge/sdk/db/repositories/workflow_parameters.py:25-25]()
*   [skyvern/forge/sdk/db/repositories/tasks.py:19-24]()
*   [skyvern/forge/sdk/db/repositories/workflows.py:23-37]()

### AgentDB Client

The `AgentDB` client, defined in `skyvern/forge/sdk/db/agent_db.py` [skyvern/forge/sdk/db/agent_db.py:19-20](), acts as the primary interface for the application to interact with the database. It encapsulates the SQLAlchemy engine and session management, and provides access to various data repositories.

The `AgentDB` class initializes an asynchronous SQLAlchemy engine (`AsyncEngine`) and a session factory (`_SessionFactory`) [skyvern/forge/sdk/db/agent_db.py:200-201](). It also instantiates all the repositories, such as `ArtifactsRepository`, `TasksRepository`, `WorkflowsRepository`, etc., making them accessible as attributes [skyvern/forge/sdk/db/agent_db.py:202-226]().

```mermaid
classDiagram
    class AgentDB {
        +AsyncEngine engine
        +_SessionFactory Session
        +ArtifactsRepository artifacts
        +BrowserSessionsRepository browser_sessions
        +CredentialFoldersRepository credential_folders
        +CredentialRepository credentials
        +DebugRepository debug
        +FoldersRepository folders
        +GoogleOAuthRepository google_oauth
        +MicrosoftOAuthRepository microsoft_oauth
        +ObserverRepository observer
        +OrganizationsRepository organizations
        +OTPRepository otp
        +SchedulesRepository schedules
        +ScriptsRepository scripts
        +SelfHealRepository self_heal
        +TagsRepository tags
        +TasksRepository tasks
        +UploadedFilesRepository uploaded_files
        +WorkflowParametersRepository workflow_parameters
        +WorkflowRunCredentialSelectionsRepository workflow_run_credential_selections
        +WorkflowRunsRepository workflow_runs
        +WorkflowsRepository workflows
        +__init__(database_url: str, debug_enabled: bool)
        +connect()
        +disconnect()
        +run_migrations()
    }

    class BaseAlchemyDB {
        #_SessionFactory Session
        #bool debug_enabled
        #Callable[[SQLAlchemyError], bool] is_retryable_error_fn
        +__init__(session_factory: _SessionFactory, debug_enabled: bool, is_retryable_error_fn: Callable[[SQLAlchemyError], bool])
    }

    class BaseRepository {
        #_SessionFactory Session
        #bool debug_enabled
        #Callable[[SQLAlchemyError], bool] is_retryable_error_fn
        +__init__(session_factory: _SessionFactory, debug_enabled: bool, is_retryable_error_fn: Callable[[SQLAlchemyError], bool])
    }

    AgentDB --|> BaseAlchemyDB
    BaseAlchemyDB <|-- BaseRepository
    AgentDB --> ArtifactsRepository : "uses"
    AgentDB --> BrowserSessionsRepository : "uses"
    AgentDB --> CredentialFoldersRepository : "uses"
    AgentDB --> CredentialRepository : "uses"
    AgentDB --> DebugRepository : "uses"
    AgentDB --> FoldersRepository : "uses"
    AgentDB --> GoogleOAuthRepository : "uses"
    AgentDB --> MicrosoftOAuthRepository : "uses"
    AgentDB --> ObserverRepository : "uses"
    AgentDB --> OrganizationsRepository : "uses"
    AgentDB --> OTPRepository : "uses"
    AgentDB --> SchedulesRepository : "uses"
    AgentDB --> ScriptsRepository : "uses"
    AgentDB --> SelfHealRepository : "uses"
    AgentDB --> TagsRepository : "uses"
    AgentDB --> TasksRepository : "uses"
    AgentDB --> UploadedFilesRepository : "uses"
    AgentDB --> WorkflowParametersRepository : "uses"
    AgentDB --> WorkflowRunCredentialSelectionsRepository : "uses"
    AgentDB --> WorkflowRunsRepository : "uses"
    AgentDB --> WorkflowsRepository : "uses"
```
Title: "AgentDB Client and Repository Relationships"

Sources:
*   [skyvern/forge/sdk/db/agent_db.py:19-20]()
*   [skyvern/forge/sdk/db/agent_db.py:200-201]()
*   [skyvern/forge/sdk/db/agent_db.py:202-226]()

### Repository Pattern

The repository pattern is extensively used in Skyvern's database layer. Each major data entity (e.g., `Task`, `Workflow`, `Script`, `Artifact`) has a corresponding repository class (e.g., `TasksRepository`, `WorkflowsRepository`, `ScriptsRepository`, `ArtifactsRepository`). These repositories inherit from `BaseRepository` [skyvern/forge/sdk/db/base_repository.py:10-11]() and provide methods for common database operations like `create`, `get`, `update`, and `delete`.

This pattern centralizes data access logic, separates it from business logic, and makes the codebase more modular and testable. For instance, `TasksRepository` [skyvern/forge/sdk/db/repositories/tasks.py:38-38]() handles all database interactions related to tasks, including creating new tasks [skyvern/forge/sdk/db/repositories/tasks.py:41-133]() and retrieving existing ones [skyvern/forge/sdk/db/repositories/tasks.py:158-167](). Similarly, `ScriptsRepository` manages script-related data [skyvern/forge/sdk/db/repositories/scripts.py:102-103]().

```mermaid
classDiagram
    direction LR
    class "Application Logic" as AppLogic
    class "AgentDB Client" as AgentDBClient
    class "TasksRepository" as TasksRepo
    class "WorkflowsRepository" as WorkflowsRepo
    class "ScriptsRepository" as ScriptsRepo
    class "ArtifactsRepository" as ArtifactsRepo
    class "SQLAlchemy ORM" as SQLAlchemyORM
    class "Database" as DB

    AppLogic --> AgentDBClient : "requests data/operations"
    AgentDBClient --> TasksRepo : "delegates task operations"
    AgentDBClient --> WorkflowsRepo : "delegates workflow operations"
    AgentDBClient --> ScriptsRepo : "delegates script operations"
    AgentDBClient --> ArtifactsRepo : "delegates artifact operations"

    TasksRepo --> SQLAlchemyORM : "uses to interact with TaskModel"
    WorkflowsRepo --> SQLAlchemyORM : "uses to interact with WorkflowModel"
    ScriptsRepo --> SQLAlchemyORM : "uses to interact with ScriptModel"
    ArtifactsRepo --> SQLAlchemyORM : "uses to interact with ArtifactModel"

    SQLAlchemyORM --> DB : "maps objects to tables"

    class TaskModel {
        +task_id: str
        +status: str
        +url: str
        +...
    }
    class WorkflowModel {
        +workflow_id: str
        +name: str
        +definition: JSON
        +...
    }
    class ScriptModel {
        +script_id: str
        +version: int
        +files: list
        +...
    }
    class ArtifactModel {
        +artifact_id: str
        +artifact_type: str
        +uri: str
        +...
    }

    SQLAlchemyORM ..> TaskModel
    SQLAlchemyORM ..> WorkflowModel
    SQLAlchemyORM ..> ScriptModel
    SQLAlchemyORM ..> ArtifactModel
```
Title: "Repository Pattern Data Flow"

Sources:
*   [skyvern/forge/sdk/db/base_repository.py:10-11]()
*   [skyvern/forge/sdk/db/repositories/tasks.py:38-38]()
*   [skyvern/forge/sdk/db/repositories/tasks.py:41-133]()
*   [skyvern/forge/sdk/db/repositories/tasks.py:158-167]()
*   [skyvern/forge/sdk/db/repositories/scripts.py:102-103]()

## Data Persistence Patterns

Skyvern employs several data persistence patterns to ensure data integrity, efficiency, and proper lifecycle management.

### Soft Deletion

Many models in Skyvern, such as `ScriptModel` [skyvern/forge/sdk/db/repositories/scripts.py:142-142]() and `WorkflowModel` [skyvern/forge/sdk/db/repositories/workflows.py:169-170](), implement soft deletion. Instead of physically removing records from the database, a `deleted_at` timestamp column is set when a record is "deleted." This allows for data recovery and maintains historical data for auditing or analysis. Queries typically filter out soft-deleted records using `filter(Model.deleted_at.is_(None))` [skyvern/forge/sdk/db/repositories/scripts.py:142-142]().

Sources:
*   [skyvern/forge/sdk/db/repositories/scripts.py:142-142]()
*   [skyvern/forge/sdk/db/repositories/workflows.py:169-170]()

### Workflow Run Blocks and Script Runs

Workflow execution details are persisted as `WorkflowRunBlock` objects [skyvern/forge/sdk/schemas/workflow_runs.py:15-79](). These blocks capture the state and output of individual steps within a workflow run. When a script is executed as part of a workflow run, the `script_run` field within `WorkflowRunBlock` can store details about that script execution [skyvern/forge/sdk/schemas/workflow_runs.py:73-76](). This allows for detailed tracing and debugging of workflow executions, especially when AI-driven fallbacks occur.

Sources:
*   [skyvern/forge/sdk/schemas/workflow_runs.py:15-79]()
*   [skyvern/forge/sdk/schemas/workflow_runs.py:73-76]()

### Script Versioning and Caching

Scripts are versioned, with each change resulting in a new `Script` version [skyvern/schemas/scripts.py:177-177](). The `ScriptsRepository` handles the creation and retrieval of different script versions [skyvern/forge/sdk/db/repositories/scripts.py:105-126]().

The system also supports caching of script blocks. `ScriptBlockModel` [skyvern/forge/sdk/db/repositories/scripts.py:19-26]() stores individual cacheable blocks of code. The `workflow_script_service` [skyvern/services/workflow_script_service.py:175-189]() can extract cached blocks from Python source code, and these blocks can be deployed and managed via the `cached_script_deploy_service` [skyvern/services/cached_script_deploy_service.py:1-1](). This caching mechanism improves performance by reusing previously generated and validated code segments.

Sources:
*   [skyvern/schemas/scripts.py:177-177]()
*   [skyvern/forge/sdk/db/repositories/scripts.py:105-126]()
*   [skyvern/forge/sdk/db/repositories/scripts.py:19-26]()
*   [skyvern/services/workflow_script_service.py:175-189]()
*   [skyvern/services/cached_script_deploy_service.py:1-1]()

### Artifact Storage

Artifacts, such as screenshots, recordings, and LLM prompts, are stored and managed through the `ArtifactsRepository` [skyvern/forge/sdk/db/repositories/artifacts.py:56-57](). The `ArtifactModel` [skyvern/forge/sdk/db/repositories/artifacts.py:14-14]() stores metadata about these artifacts, including their type, URI, and associated `task_id` or `workflow_run_id` [skyvern/forge/sdk/db/repositories/artifacts.py:90-105](). The actual artifact data is typically stored in external storage (e.g., S3, Azure Blob Storage) and referenced by the URI.

Sources:
*   [skyvern/forge/sdk/db/repositories/artifacts.py:56-57]()
*   [skyvern/forge/sdk/db/repositories/artifacts.py:14-14]()
*   [skyvern/forge/sdk/db/repositories/artifacts.py:90-105]()

## Alembic Migration System

Skyvern uses Alembic for managing database schema migrations. Alembic allows for version control of the database schema, ensuring that changes are applied consistently across different environments.

### `alembic/versions` Directory

The `alembic/versions` directory contains individual migration scripts. Each script represents a specific change to the database schema. These scripts are generated automatically by Alembic or written manually and contain `upgrade()` and `downgrade()` functions to apply and revert schema changes, respectively.

### Migration Workflow

The migration workflow typically involves the following steps:

1.  **Define Schema Changes**: Modify SQLAlchemy models to reflect desired schema changes.
2.  **Generate Migration Script**: Use Alembic to automatically generate a new migration script based on the differences between the current database schema and the updated models. This command typically looks like `alembic revision --autogenerate -m "Description of change"`.
3.  **Review and Edit Script**: Review the generated script in `alembic/versions`. It's crucial to verify that the `upgrade()` and `downgrade()` functions correctly capture the intended changes. Manual adjustments might be necessary for complex migrations or data transformations.
4.  **Apply Migrations**: Apply the pending migrations to the database using `alembic upgrade head`. This command executes all migration scripts that have not yet been applied, bringing the database schema up to the latest version.
5.  **Rollback (if necessary)**: In case of issues, migrations can be rolled back using `alembic downgrade -1` (to revert the last migration) or `alembic downgrade <revision_id>` (to revert to a specific revision).

The `AgentDB` client includes a `run_migrations()` method [skyvern/forge/sdk/db/agent_db.py:230-230]() which is called during application startup to ensure the database schema is up-to-date [skyvern/forge/sdk/agent_app.py:100-100]().

```mermaid
graph TD
    A[Developer Modifies SQLAlchemy Models] --> B{Generate Migration Script};
    B -- "alembic revision --autogenerate" --> C[Review and Edit Script in alembic/versions];
    C --> D{Apply Migrations};
    D -- "alembic upgrade head" --> E[Database Schema Updated];
    E -- "Application Startup" --> F[AgentDB.run_migrations()];
    F --> G{Database Schema is Up-to-Date};
    D -- "Optional: alembic downgrade" --> H[Rollback Schema Changes];
```
Title: "Alembic Migration Workflow"

Sources:
*   [skyvern/forge/sdk/db/agent_db.py:230-230]()
*   [skyvern/forge/sdk/agent_app.py:100-100]()

---

# Page: Core Automation Engine

# Core Automation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skyvern/constants.py](skyvern/constants.py)
- [skyvern/exceptions.py](skyvern/exceptions.py)
- [skyvern/forge/agent.py](skyvern/forge/agent.py)
- [skyvern/forge/agent_functions.py](skyvern/forge/agent_functions.py)
- [skyvern/forge/sdk/core/rate_limiter.py](skyvern/forge/sdk/core/rate_limiter.py)
- [skyvern/forge/sdk/routes/sdk.py](skyvern/forge/sdk/routes/sdk.py)
- [skyvern/webeye/actions/handler.py](skyvern/webeye/actions/handler.py)
- [skyvern/webeye/browser_artifacts.py](skyvern/webeye/browser_artifacts.py)
- [skyvern/webeye/browser_factory.py](skyvern/webeye/browser_factory.py)
- [skyvern/webeye/browser_manager.py](skyvern/webeye/browser_manager.py)
- [skyvern/webeye/browser_state.py](skyvern/webeye/browser_state.py)
- [skyvern/webeye/real_browser_manager.py](skyvern/webeye/real_browser_manager.py)
- [skyvern/webeye/real_browser_state.py](skyvern/webeye/real_browser_state.py)
- [skyvern/webeye/scraper/domUtils.js](skyvern/webeye/scraper/domUtils.js)
- [skyvern/webeye/scraper/scraper.py](skyvern/webeye/scraper/scraper.py)
- [skyvern/webeye/utils/dom.py](skyvern/webeye/utils/dom.py)
- [skyvern/webeye/utils/page.py](skyvern/webeye/utils/page.py)
- [tests/unit/test_adopted_session_blob_iframe_recovery_e2e.py](tests/unit/test_adopted_session_blob_iframe_recovery_e2e.py)
- [tests/unit/test_adopted_session_download_save.py](tests/unit/test_adopted_session_download_save.py)
- [tests/unit/test_copilot_watchdog.py](tests/unit/test_copilot_watchdog.py)
- [tests/unit/test_download_dir_rebind.py](tests/unit/test_download_dir_rebind.py)
- [tests/unit/test_download_file_action_handler.py](tests/unit/test_download_file_action_handler.py)
- [tests/unit/test_read_blob_url_bytes.py](tests/unit/test_read_blob_url_bytes.py)
- [tests/unit/test_real_browser_manager.py](tests/unit/test_real_browser_manager.py)
- [tests/unit/test_real_browser_state_reload.py](tests/unit/test_real_browser_state_reload.py)
- [tests/unit/test_remote_cdp_driver_release.py](tests/unit/test_remote_cdp_driver_release.py)
- [tests/unit/test_run_sdk_action_failures.py](tests/unit/test_run_sdk_action_failures.py)
- [tests/unit/test_workflow_run_context_eviction.py](tests/unit/test_workflow_run_context_eviction.py)

</details>



## Purpose and Scope

This document provides a high-level overview of Skyvern's core automation engine, which orchestrates end-to-end browser automation workflows. The engine integrates AI-powered agents with Playwright-based browser control to perform intelligent interactions, scraping, and navigation on web pages.

The core automation engine comprises the browser automation engine and an agent system that executes tasks step-by-step, interacting with the web via a richly modeled page element tree. It incorporates scraping, action parsing, action execution, error handling, and browser session management.

For detailed in-depth technical coverage of individual subsystems, consult the related child pages:  
- **ForgeAgent and Step Execution**: [ForgeAgent and Step Execution](#3.1)  
- **Action System**: [Action System](#3.2)  
- **Action Handler and Execution**: [Action Handler and Execution](#3.3)  
- **Web Scraping and Element Identification**: [Web Scraping and Element Identification](#3.4)  
- **Browser Management**: [Browser Management](#3.5)  

## Architecture Overview

The core automation engine is layered into five primary components, integrating with each other seamlessly to perform robust automation. The following diagram maps the high-level system names to their corresponding code entities:

### System to Code Entity Mapping
```mermaid
graph TB
    subgraph "Orchestration Layer"
        ForgeAgent["ForgeAgent<br/>(skyvern/forge/agent.py)"]
        AgentStep["agent_step()"]
        ExecuteStep["execute_step()"]
    end
    
    subgraph "Action Layer"
        ActionHandler["ActionHandler<br/>(skyvern/webeye/actions/handler.py)"]
        ParseActions["parse_actions()<br/>(skyvern/webeye/actions/parse_actions.py)"]
    end
    
    subgraph "Scraping Layer"
        ScrapeWebsite["scrape_website()<br/>(skyvern/webeye/scraper/scraper.py)"]
        ScrapedPage["ScrapedPage<br/>(skyvern/webeye/scraper/scraped_page.py)"]
        InteractableTree["get_interactable_element_tree()"]
        IncrementalScrapePage["IncrementalScrapePage"]
    end
    
    subgraph "Element Interaction Layer"
        DomUtil["DomUtil<br/>(skyvern/webeye/utils/dom.py)"]
        SkyvernElement["SkyvernElement<br/>(skyvern/webeye/utils/dom.py)"]
        SkyvernFrame["SkyvernFrame<br/>(skyvern/webeye/utils/page.py)"]
    end
    
    subgraph "Browser Layer"
        domUtilsJS["domUtils.js<br/>(skyvern/webeye/scraper/domUtils.js)"]
        PlaywrightAPI["Playwright API<br/>Page, Locator, ElementHandle"]
    end
    
    ForgeAgent --> AgentStep
    AgentStep --> ScrapeWebsite
    AgentStep --> ParseActions
    ParseActions --> ActionHandler
    ActionHandler --> DomUtil
    DomUtil --> SkyvernElement
    SkyvernElement --> SkyvernFrame
    SkyvernFrame --> domUtilsJS
    SkyvernFrame --> PlaywrightAPI
    domUtilsJS --> PlaywrightAPI
```

**Sources:** [skyvern/forge/agent.py:159-1030](), [skyvern/webeye/actions/handler.py:1-250](), [skyvern/webeye/scraper/scraper.py:150-230](), [skyvern/webeye/utils/dom.py:90-850](), [skyvern/webeye/scraper/domUtils.js:1-228]()

### Component Responsibilities

| Component                 | Responsibility                                                                                                     | Key Classes/Functions                            |
|---------------------------|-------------------------------------------------------------------------------------------------------------------|-------------------------------------------------|
| **Orchestration Layer**    | Manages the agent lifecycle, step execution, speculative planning, verification, and failure handling.            | `ForgeAgent`, `execute_step()`, `agent_step()`  |
| **Action Layer**           | Parses LLM responses into typed actions and executes them via handlers.                                           | `ActionHandler`, `parse_actions()`, action classes |
| **Scraping Layer**         | Extracts and builds rich interactable element trees and handles incremental scraping and snapshots.               | `scrape_website()`, `ScrapedPage`, `IncrementalScrapePage` |
| **Element Interaction Layer** | Provides high-level element interfaces and DOM utilities for interacting with page elements.                  | `SkyvernElement`, `DomUtil`, `SkyvernFrame`     |
| **Browser Layer**          | Provides low-level browser access, DOM inspection via JS, and Playwright browser management.                      | `domUtils.js`, Playwright APIs                   |

**Sources:** [skyvern/forge/agent.py:159-1030](), [skyvern/webeye/actions/handler.py:1-250](), [skyvern/webeye/scraper/scraper.py:150-230](), [skyvern/webeye/utils/dom.py:90-850](), [skyvern/webeye/scraper/domUtils.js:1-228]()

## Execution Flow

### Step Execution Lifecycle

The following sequence diagram illustrates the core process for executing a single automation step, bridging natural language intent to code execution:

```mermaid
sequenceDiagram
    participant Client
    participant ForgeAgent
    participant BrowserState
    participant ScrapeWebsite
    participant LLM
    participant ParseActions
    participant ActionHandler
    participant SkyvernElement
    participant Playwright
    
    Client->>ForgeAgent: execute_step(task, step)
    ForgeAgent->>BrowserState: get_or_create_for_task()
    BrowserState-->>ForgeAgent: browser_state
    
    ForgeAgent->>ScrapeWebsite: scrape_website(browser_state, url)
    ScrapeWebsite->>Playwright: execute domUtils.js scripts
    Playwright-->>ScrapeWebsite: element tree data
    ScrapeWebsite-->>ForgeAgent: ScrapedPage
    
    ForgeAgent->>ForgeAgent: agent_step(task, step, browser_state)
    ForgeAgent->>LLM: extract_actions_from_llm(scraped_page)
    LLM-->>ForgeAgent: JSON response
    
    ForgeAgent->>ParseActions: parse_actions(json_response)
    ParseActions-->>ForgeAgent: List of Action objects
    
    loop For each Action
        ForgeAgent->>ActionHandler: handle_action(action, page, scraped_page)
        ActionHandler->>SkyvernElement: create_from_incremental(element_id)
        SkyvernElement-->>ActionHandler: skyvern_element
        ActionHandler->>Playwright: perform interaction (click/fill/etc)
        Playwright-->>ActionHandler: ActionResult
        ActionHandler-->>ForgeAgent: ActionResult collected
    end
    
    ForgeAgent-->>Client: (Step, AgentStepOutput, Next Step)
```

**Sources:** [skyvern/forge/agent.py:308-706](), [skyvern/webeye/scraper/scraper.py:140-392](), [skyvern/webeye/actions/handler.py:349-622]()

### Key Phases in `ForgeAgent.execute_step()`

1. **Initialization**: Validates step execution capability and obtains a `BrowserState` via the `BrowserManager`. [skyvern/forge/agent.py:308-350]()
2. **Scraping**: Runs `domUtils.js` to identify interactable elements and constructs a `ScrapedPage`. [skyvern/webeye/scraper/scraper.py:140-230]()
3. **LLM Decision**: Prepares prompts including goals and page snapshots to call the LLM API handler. [skyvern/forge/agent.py:742-915]()
4. **Action Parsing**: Converts LLM JSON into typed `Action` objects (e.g., `ClickAction`, `InputTextAction`). [skyvern/webeye/actions/actions.py:106-270]()
5. **Action Execution**: Dispatches actions to the `ActionHandler` for physical browser interaction. [skyvern/webeye/actions/handler.py:349-622]()
6. **Post-Processing**: Checks for completion criteria and persists artifacts like screenshots and HAR logs. [skyvern/forge/agent.py:600-850]()

For details, see [ForgeAgent and Step Execution](#3.1).

## Core Components Overview

### ForgeAgent: The Agent Orchestrator
The `ForgeAgent` class is the primary orchestrator managing the agent's lifecycle. It maintains an `AsyncOperationPool` for background tasks like monitoring downloads and TOTP polling. [skyvern/forge/agent.py:159-1030]()

### Action System
Actions define atomic browser operations. The system uses a class hierarchy where `WebAction` requires an `element_id` and `DecisiveAction` indicates a terminal state. [skyvern/webeye/actions/actions.py:106-270]()
For details, see [Action System](#3.2).

### Action Handler and Execution
The `ActionHandler` maps logical actions to Playwright commands. It handles complex sequences like `InputTextAction` which might involve clearing fields or handling auto-completes. [skyvern/webeye/actions/handler.py:349-622]()
For details, see [Action Handler and Execution](#3.3).

### Web Scraping and Element Identification
The scraping subsystem extracts a detailed element tree. It uses `domUtils.js` to collect interactable elements and visible bounding rectangles. [skyvern/webeye/scraper/scraper.py:140-230]()
For details, see [Web Scraping and Element Identification](#3.4).

### Browser Management
Browser lifecycle is managed by the `BrowserManager` and `BrowserContextFactory`, supporting persistent sessions and session sharing between workflow runs. [skyvern/webeye/real_browser_manager.py:1-100]()
For details, see [Browser Management](#3.5).

## AI Integration Points

The engine leverages LLMs for decision-making beyond just action extraction:
- **Custom Selection Matching**: Resolving ambiguous dropdown options. [skyvern/webeye/actions/handler.py:1100-1300]()
- **SVG Icon Conversion**: Converting SVG shapes into textual descriptions using AI. [skyvern/forge/agent_functions.py:177-288]()
- **Format Validation**: Checking phone number and date formats before input. [skyvern/webeye/actions/handler.py:258-340]()

## Error Handling and Recovery

Skyvern uses a robust exception hierarchy to handle failures:
- **StepTerminationError**: Marks a task as failed. [skyvern/exceptions.py:50-70]()
- **ScrapingFailed**: Triggers retries of the scraping phase. [skyvern/webeye/scraper/scraper.py:18-20]()
- **MissingElement**: Handled by the `ActionHandler` to record an `ActionFailure` without necessarily crashing the task. [skyvern/webeye/actions/responses.py:124]()

**Sources:** [skyvern/forge/agent.py:707-850](), [skyvern/webeye/actions/handler.py:575-622](), [skyvern/webeye/scraper/scraper.py:140-230]()

## Performance Optimizations

- **Caching**: `domUtils.js` caches client rectangles [skyvern/webeye/scraper/domUtils.js:119-129](), and SVG shapes are cached to reduce LLM calls [skyvern/forge/agent_functions.py:154-162]().
- **Incremental Scraping**: Monitors DOM mutations for dynamic components like autocomplete. [skyvern/webeye/scraper/scraper.py:500-600]()
- **Parallelism**: Uses `AsyncOperationPool` for non-blocking monitoring tasks. [skyvern/forge/agent.py:78]()

---

# Page: ForgeAgent and Step Execution

# ForgeAgent and Step Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skyvern-frontend/src/routes/discover/DiscoverPage.tsx](skyvern-frontend/src/routes/discover/DiscoverPage.tsx)
- [skyvern/errors/errors.py](skyvern/errors/errors.py)
- [skyvern/exceptions.py](skyvern/exceptions.py)
- [skyvern/forge/agent.py](skyvern/forge/agent.py)
- [skyvern/forge/agent_functions.py](skyvern/forge/agent_functions.py)
- [skyvern/forge/failure_classifier.py](skyvern/forge/failure_classifier.py)
- [skyvern/forge/prompts/skyvern/summarize-max-retries-reason.j2](skyvern/forge/prompts/skyvern/summarize-max-retries-reason.j2)
- [skyvern/forge/prompts/skyvern/summarize-max-steps-reason.j2](skyvern/forge/prompts/skyvern/summarize-max-steps-reason.j2)
- [skyvern/forge/prompts/skyvern/surface-user-defined-errors.j2](skyvern/forge/prompts/skyvern/surface-user-defined-errors.j2)
- [skyvern/forge/sdk/api/llm/utils_test.py](skyvern/forge/sdk/api/llm/utils_test.py)
- [skyvern/forge/sdk/db/base_repository.py](skyvern/forge/sdk/db/base_repository.py)
- [skyvern/forge/sdk/db/protocols.py](skyvern/forge/sdk/db/protocols.py)
- [skyvern/forge/sdk/experimentation/providers.py](skyvern/forge/sdk/experimentation/providers.py)
- [skyvern/forge/sdk/workflow/loop_download_filter.py](skyvern/forge/sdk/workflow/loop_download_filter.py)
- [skyvern/services/action_service.py](skyvern/services/action_service.py)
- [skyvern/services/error_detection_service.py](skyvern/services/error_detection_service.py)
- [skyvern/services/webhook_delivery.py](skyvern/services/webhook_delivery.py)
- [skyvern/webeye/actions/handler.py](skyvern/webeye/actions/handler.py)
- [skyvern/webeye/actions/responses.py](skyvern/webeye/actions/responses.py)
- [skyvern/webeye/scraper/domUtils.js](skyvern/webeye/scraper/domUtils.js)
- [skyvern/webeye/scraper/scraper.py](skyvern/webeye/scraper/scraper.py)
- [skyvern/webeye/utils/dom.py](skyvern/webeye/utils/dom.py)
- [skyvern/webeye/utils/page.py](skyvern/webeye/utils/page.py)
- [tests/unit/embedded/test_embedded_boundary.py](tests/unit/embedded/test_embedded_boundary.py)
- [tests/unit/forge/sdk/db/conftest.py](tests/unit/forge/sdk/db/conftest.py)
- [tests/unit/forge/sdk/db/test_workflow_run_parameters.py](tests/unit/forge/sdk/db/test_workflow_run_parameters.py)
- [tests/unit/test_block_downloaded_file_scoping.py](tests/unit/test_block_downloaded_file_scoping.py)
- [tests/unit/test_error_detection_integration.py](tests/unit/test_error_detection_integration.py)
- [tests/unit/test_error_detection_service.py](tests/unit/test_error_detection_service.py)
- [tests/unit/test_fail_task_error_detection.py](tests/unit/test_fail_task_error_detection.py)
- [tests/unit/test_failure_classifier.py](tests/unit/test_failure_classifier.py)
- [tests/unit/test_feature_flag_data_hash_cache.py](tests/unit/test_feature_flag_data_hash_cache.py)
- [tests/unit/test_feature_flag_resolution_logging.py](tests/unit/test_feature_flag_resolution_logging.py)
- [tests/unit/test_filter_user_defined_codes.py](tests/unit/test_filter_user_defined_codes.py)
- [tests/unit/test_get_frame_text_scrape_exclude.py](tests/unit/test_get_frame_text_scrape_exclude.py)
- [tests/unit/test_iframe_support.py](tests/unit/test_iframe_support.py)
- [tests/unit/test_llm_attribution.py](tests/unit/test_llm_attribution.py)
- [tests/unit/test_scrape_frame_decision.py](tests/unit/test_scrape_frame_decision.py)
- [tests/unit/test_script_validators.py](tests/unit/test_script_validators.py)
- [tests/unit/test_taskv2_block_browser_address_propagation.py](tests/unit/test_taskv2_block_browser_address_propagation.py)
- [tests/unit/test_taskv2_block_context_preservation.py](tests/unit/test_taskv2_block_context_preservation.py)
- [tests/unit/test_taskv2_block_downloaded_files.py](tests/unit/test_taskv2_block_downloaded_files.py)
- [tests/unit/test_upload_pending_action_history.py](tests/unit/test_upload_pending_action_history.py)
- [tests/unit/test_webhook_delivery.py](tests/unit/test_webhook_delivery.py)
- [tests/unit/test_webhook_failure_reason.py](tests/unit/test_webhook_failure_reason.py)
- [tests/unit/test_workflow_webhook_delivery.py](tests/unit/test_workflow_webhook_delivery.py)
- [tests/unit/workflow/test_workflow_trigger_block.py](tests/unit/workflow/test_workflow_trigger_block.py)

</details>



## Purpose and Scope

This document describes the `ForgeAgent` class and the step execution system, which constitute the core automation engine of Skyvern. The `ForgeAgent` manages the lifecycle of task execution at the step level, orchestrating the AI-driven browser automation process. It handles scraping the webpage, generating action plans through LLM interaction, executing browser actions, verifying task completion, and managing failure and retry mechanisms.

This page focuses on the `ForgeAgent` implementation, the step execution lifecycle, task orchestration methods including speculative planning, complete verification, and failure handling. For related topics, refer to the action parsing and execution system ([Action System](#3.2), [Action Handler and Execution](#3.3)) and browser management ([Browser Management](#3.5)).

---

## ForgeAgent Overview

`ForgeAgent` is the principal class coordinating task and step execution in Skyvern. It acts as the interface between the workflow system, the browser automation subsystem, and the LLM API layer.

- It creates tasks and steps from workflow blocks.
- It initializes browser state and manages navigation.
- It invokes the LLM to generate a plan of actions.
- It parses and executes actions sequentially, updating step status.
- It verifies task completion criteria.
- It implements robust error handling and retry logic.

Below is a high-level component interaction diagram illustrating the `ForgeAgent` in context:

```mermaid
graph TB
    WS["WorkflowService<br/>execute_workflow()"]
    FA["ForgeAgent<br/>(skyvern/forge/agent.py)"]
    TSB["create_task_and_step_from_block()"]
    ES["execute_step()"]
    AS["agent_step()"]
    AH["ActionHandler<br/>handle_action()"]
    BS["BrowserState"]
    DB["AgentDB<br/>Database"]
    
    WS -->|"Creates task block"| TSB
    TSB -->|"Creates Task & Step"| DB
    TSB -->|"Returns"| FA
    WS -->|"Calls"| ES
    ES -->|"Initializes browser"| BS
    ES -->|"Executes"| AS
    AS -->|"Scrapes page"| BS
    AS -->|"Generates actions via LLM"| FA
    AS -->|"Executes each action"| AH
    AH -->|"Interacts with browser"| BS
    AS -->|"Updates step status"| DB
    ES -->|"Handles completion/failure"| FA
```

Sources: [skyvern/forge/agent.py:163-258](), [skyvern/forge/sdk/workflow/service.py:652-746]()

---

## Task and Step Model

Skyvern’s execution model hierarchically organizes automation into workflows, tasks, steps, and actions:

- **Workflow**: Defines a multi-step automation process.
- **Task**: Represents a specific automation goal within a workflow.
- **Step**: An iteration performing a scrape-plan-act cycle for a task.
- **Action**: Concrete browser interaction or command executed within a step.

### Data Model Structure

```mermaid
classDiagram
    class Task {
        +String task_id
        +String organization_id
        +TaskStatus status
        +String url
        +String navigation_goal
        +String data_extraction_goal
        +Dict navigation_payload
        +String workflow_run_id
        +Int max_steps_per_run
        +create_task()
        +update_task()
    }
    
    class Step {
        +String step_id
        +String task_id
        +StepStatus status
        +Dict output
        +Int order
        +Int retry_index
        +Bool is_last
        +Int input_token_count
        +Int output_token_count
    }
    
    class Action {
        +String action_id
        +String step_id
        +ActionType action_type
        +ActionStatus status
        +String reasoning
        +String element_id
    }
    
    class TaskStatus {
        <<enumeration>>
        created
        queued
        running
        completed
        failed
        terminated
        canceled
        timed_out
    }
    
    class StepStatus {
        <<enumeration>>
        created
        running
        completed
        failed
        canceled
    }
    
    Task "1" --> "*" Step
    Step "1" --> "*" Action
    Task --> TaskStatus
    Step --> StepStatus
```

Sources: [skyvern/forge/sdk/schemas/tasks.py:141-195](), [skyvern/forge/sdk/models.py:1-150](), [skyvern/forge/sdk/db/models.py:71-119](), [skyvern/forge/sdk/db/models.py:121-150]()

### Important Status Transitions

Steps transition through these primary statuses:

| Status    | Description                              | Possible Next States        |
|-----------|------------------------------------------|----------------------------|
| `created` | Step is created, awaiting execution      | `running`, `canceled`       |
| `running` | Currently executing                      | `completed`, `failed`, `canceled` |
| `completed`| Step finished successfully               | Terminal                   |
| `failed`  | Step execution failed                    | Terminal (may retry)       |
| `canceled`| Execution stopped by user or system      | Terminal                   |

Sources: [skyvern/forge/sdk/models.py:14-26]()

---

## Task and Step Creation

The bridge between the workflow blocks and task execution occurs when the agent creates tasks and steps from workflow blocks.

### Task Creation Sequence

```mermaid
sequenceDiagram
    participant WS as WorkflowService
    participant FA as ForgeAgent
    participant DB as AgentDB
    participant BM as BrowserManager
    
    WS->>FA: create_task_and_step_from_block(task_block)
    FA->>FA: Extract parameters from block
    FA->>FA: Get workflow_run_context values
    
    alt task_block.url is None
        FA->>BM: get_for_workflow_run()
        BM-->>FA: browser_state
        FA->>FA: Use current page URL as task_url
    else task_block.url provided
        FA->>FA: Use task_block.url
    end
    
    FA->>DB: create_task(url, navigation_goal, etc.)
    DB-->>FA: task
    FA->>DB: update_task(status=running)
    FA->>DB: create_step(task_id, order=0)
    DB-->>FA: step
    FA-->>WS: (task, step)
```

Sources: [skyvern/forge/agent.py:163-258]()

### Implementation Details

The `create_task_and_step_from_block()` method fetches parameters from the workflow block and the workflow run context. If the block does not specify a URL, it queries the current browser page URL to use as the task’s start URL.

The method then creates a `Task` record with all relevant metadata such as navigation goals, criteria, and max steps per run. The task status is updated to `running`, and the first `Step` (order 0, retry 0) is created for this task.

Key snippet illustrating task creation parameters:

```python
task = await app.DATABASE.create_task(
    url=task_url,
    task_type=task_block.task_type,
    complete_criterion=task_block.complete_criterion,
    terminate_criterion=task_block.terminate_criterion,
    navigation_goal=task_block.navigation_goal,
    data_extraction_goal=task_block.data_extraction_goal,
    navigation_payload=navigation_payload,
    max_steps_per_run=task_block.max_steps_per_run,
    # additional parameters...
)
```

Sources: [skyvern/forge/agent.py:199-226]()

---

## Step Execution Lifecycle

A task proceeds through multiple steps; each step is a cycle of scraping, planning, acting, and verifying progress.

### High-Level Step Execution Flow

```mermaid
graph TB
    Start["execute_step()"]
    Init["initialize_execution_state()"]
    PreCheck["Precondition checks"]
    AgentStep["agent_step()"]
    Scrape["scrape_website()"]
    LLMPlan["LLM generates actions"]
    ExecuteActions["Execute actions"]
    Verify["Verify task completion"]
    UpdateStatus["Update step & task status"]
    HandleResult["Handle result outcome"]
    
    Start --> PreCheck
    PreCheck -->|"Cancelled"| UpdateStatus
    PreCheck -->|"Ready"| Init
    Init --> AgentStep
    AgentStep --> Scrape
    Scrape --> LLMPlan
    LLMPlan --> ExecuteActions
    ExecuteActions --> Verify
    Verify --> UpdateStatus
    UpdateStatus --> HandleResult
    
    HandleResult -->|"Failed"| Retry["handle_failed_step()"]
    HandleResult -->|"Completed"| CompleteFlow["handle_completed_step()"]
    HandleResult -->|"Continue"| ContinueFlow["continue next step"]
    
    Retry -->|"Retries left"| Start
    Retry -->|"No retries"| Cleanup["clean_up_task()"]
    CompleteFlow -->|"Task complete"| Cleanup
    CompleteFlow -->|"More steps"| Start
```

Sources: [skyvern/forge/agent.py:308-850]()

### Execution Phases Explained

#### 1. Precondition Validation

Before starting a step:

- Confirms that the workflow run is not canceled or timed out.
- Refreshes task status from database to detect external cancellation.
- Determines maximum allowed steps and retries from organizational settings or overrides.
- Sets up tracking for files downloaded during the step.

This ensures the agent runs only if the task and workflow are valid and active.

Sources: [skyvern/forge/agent.py:378-432]()

#### 2. State Initialization

`initialize_execution_state()` performs:

- Acquiring or creating the `BrowserState` for the task's browser context.
- Obtaining the `Page` object (tab) for automation.
- Navigating to the task URL if necessary.
- Updating task and step statuses to `running`.
- Registering asynchronous operations if defined.

Sequence:

```mermaid
sequenceDiagram
    participant ES as execute_step()
    participant ISE as initialize_execution_state()
    participant BM as BrowserManager
    participant BS as BrowserState
    participant DB as Database
    
    ES->>ISE: Initialize execution state
    ISE->>DB: Mark step as running
    ISE->>DB: Mark task as running
    ISE->>BM: get_or_create_browser_state_for_task()
    BM-->>ISE: browser_state
    ISE->>BS: create_or_get_page()
    BS-->>ISE: page
    alt URL needs navigation
        ISE->>BS: Navigate to task URL
    end
    ISE-->>ES: (step, browser_state, output)
```

Sources: [skyvern/forge/agent.py:928-1084]()

#### 3. Agent Step Execution

The core method `agent_step()` drives one scrape-plan-act cycle:

```mermaid
graph TB
    AgentStep["agent_step()"]
    Scrape["scrape_website()"]
    IfEmpty["Empty page?"]
    FailStep["Mark step failed"]
    LLMCall["Generate actions via LLM"]
    ParseActions["Parse actions"]
    CheckComplete["Detect CompleteAction"]
    ExecuteActions["Execute actions"]
    UpdateStep["Update step output and status"]
    
    AgentStep --> Scrape
    Scrape --> IfEmpty
    IfEmpty -->|True| FailStep
    IfEmpty -->|False| LLMCall
    LLMCall --> ParseActions
    ParseActions --> CheckComplete
    CheckComplete -->|Complete action found| UpdateStep
    CheckComplete -->|No complete action| ExecuteActions
    ExecuteActions --> UpdateStep
```

Key operations:

- Scrape the webpage to extract DOM elements, attributes, and screenshots.
- Call the LLM to produce a JSON array of actions.
- Parse the LLM output into `Action` objects.
- Execute each action sequentially via `ActionHandler`.
- Update the step with the detailed output and determine if the step is complete.

Sources: [skyvern/forge/agent.py:1086-1382]()

#### 4. Action Execution Loop

For each action produced by the LLM, the agent executes:

```python
for action in actions:
    # 1. Handle action with ActionHandler
    result = await ActionHandler.handle_action(scraped_page, task, step, page, action)
    
    # 2. Append result to step output
    detailed_output.add_action_result(action, result)
    
    # 3. Check for decisive actions to stop early (Complete/Terminate)
    if isinstance(action, (TerminateAction, CompleteAction)):
        break
```

Actions include clicking, inputting text, uploading, navigating, waiting, etc.
The `ActionHandler.handle_action` method is responsible for executing the specific browser interaction. It returns an `ActionResult` which can be `ActionSuccess`, `ActionFailure`, or `ActionAbort`. [skyvern/webeye/actions/responses.py:8-124]()

Sources: [skyvern/forge/agent.py:1279-1321](), [skyvern/webeye/actions/handler.py:150-167]()

#### 5. Completion Verification

After action execution, the system evaluates whether the task is complete via `handle_completed_step()` which:

- Checks for execution of a `CompleteAction` satisfying the data extraction goal.
- Examines if maximum steps per run or maximum retries have been reached.
- Evaluates explicit `complete_criterion` or `terminate_criterion` defined in the task.

Completion or termination triggers task conclusion; otherwise, a new step may be scheduled.

```mermaid
graph LR
    StepCompleted["Step completed"]
    VerifyState["handle_completed_step()"]
    VerifyTask["verify_task_completion()"]
    Decision{"Complete?"}
    
    StepCompleted --> VerifyState
    VerifyState --> VerifyTask
    VerifyTask --> Decision
    Decision -->|Yes| CompleteTask["Mark task complete"]
    Decision -->|No| ScheduleNextStep["Create next step"]
    
    CompleteTask --> Cleanup["Clean up task"]
    ScheduleNextStep --> Return["Return next step for execution"]
```

Sources: [skyvern/forge/agent.py:1385-1591]()

---

## Error Handling and Retry Logic

`ForgeAgent` implements robust error management to gracefully handle failures and enforce retry policies.

### Step Failure Handling

On step failure, `handle_failed_step()` checks:

- If retry count remains under the configured maximum retries per step.
- If total steps taken are under max allowed.

If retries are permitted, a new step is created with incremented retry index; otherwise, the task is marked failed and cleaned up.

```mermaid
graph TB
    Fail["Step failure"]
    Handler["handle_failed_step()"]
    RetryCheck{"Retries left?"}
    RetryStep["Create new step with retry_index + 1"]
    FailTask["Mark task as failed"]
    
    Fail --> Handler
    Handler --> RetryCheck
    RetryCheck -->|Yes| RetryStep
    RetryCheck -->|No| FailTask
    
    RetryStep --> ReturnNextStep["Return next step"]
    FailTask --> Cleanup["Cleanup and end task"]
    Cleanup --> End["Return"]
```

Sources: [skyvern/forge/agent.py:1593-1672]()

### Retry Configuration Parameters

| Parameter            | Default or Source                      | Description                                     |
|----------------------|--------------------------------------|------------------------------------------------|
| `max_retries_per_step`| Organization setting or default 3    | Maximum retry attempts per step                  |
| `max_steps_per_run`   | Organization setting or default 10   | Maximum total steps allowed in a task execution |
| `retry_index`        | 0 when step created                   | Step attempt count within this step              |

Sources: [skyvern/forge/agent.py:1593-1625]()

### Exception Handling in Step Execution

The `execute_step()` method includes detailed exception handling to map failures to appropriate task status updates:

- `StepUnableToExecuteError`: Unable to proceed, bubble error upstream. [skyvern/exceptions.py:28]()
- `TaskAlreadyTimeout`: Task timed out externally; cleanup. [skyvern/exceptions.py:29]()
- `StepTerminationError`: Terminal failure, update task accordingly. [skyvern/exceptions.py:67]()
- `FailedToNavigateToUrl`: Navigation problem, mark step and task failed. [skyvern/exceptions.py:53]()
- `TaskAlreadyCanceled`: Task canceled externally; clean up quietly. [skyvern/exceptions.py:69]()
- `UnsupportedActionType`: Invalid action from LLM; mark failed. [skyvern/exceptions.py:72]()
- `ScrapingFailed`, `MissingBrowserStatePage`: Scraping or browser state errors, mark failed. [skyvern/exceptions.51](), [skyvern/exceptions.61]()
- Other unexpected errors: Mark task as failed with generic failure reason.

The `classify_from_failure_reason` function [skyvern/forge/failure_classifier.py:25-202]() is used to categorize the failure reason, providing more granular insights into the cause of the failure. This classification is then used to determine the appropriate user-facing message and potential retry strategies. [skyvern/forge/agent.py:79-80]()

Sources: [skyvern/forge/agent.py:707-850](), [skyvern/forge/failure_classifier.py:25-202]()

---

## Integration with Workflow System

`ForgeAgent` acts as the execution backend for workflow blocks of type task or action blocks.

### Workflow Execution Interaction

```mermaid
sequenceDiagram
    participant WS as WorkflowService
    participant Block as TaskBlock
    participant FA as ForgeAgent
    participant DB as Database
    
    WS->>WS: execute_workflow()
    loop For each workflow block
        WS->>Block: execute_safe()
        
        alt Block is TaskBlock/ActionBlock
            Block->>FA: create_task_and_step_from_block()
            FA->>DB: create Task & Step entries
            FA-->>Block: Return (task, step)
            
            loop While task not complete
                Block->>FA: execute_step()
                FA->>FA: agent_step()
                FA->>DB: update step status
                FA-->>Block: return (step, output, next_step)
                
                alt Step failed
                    Block->>FA: handle_failed_step()
                    alt Retry enabled
                        FA-->>Block: next_step (retry iteration)
                    else Max retries reached
                        FA-->>Block: None (mark failure)
                    end
                end
                
                alt Step completed
                    Block->>FA: handle_completed_step()
                    alt Task complete
                        FA-->>Block: is_complete=True
                    else More steps needed
                        FA-->>Block: next_step
                    end
                end
            end
        end
        
        Block->>WS: Return BlockResult
        WS->>DB: Update WorkflowRunBlock state
    end
```

Sources: [skyvern/forge/sdk/workflow/service.py:652-746](), [skyvern/forge/sdk/workflow/models/block.py:577-850]()

### TaskBlock Execution Summary

Within a TaskBlock execution ([skyvern/forge/sdk/workflow/models/block.py:577-850]()), the following occurs:

1. The TaskBlock uses `ForgeAgent` to create the initial task and step.
2. It executes repeated steps via `execute_step()` until task completion criteria are met or failures occur.
3. Failure handling and retry logic are invoked as needed.
4. Output parameters from step results are saved to maintain workflow context.

Sources: [skyvern/forge/sdk/workflow/models/block.py:577-850]()

---

## Step Output and Artifacts

During step execution, structured output and rich artifacts are gathered to enable debugging, auditing, and further AI processing.

### Step Output Data Model

```python
class AgentStepOutput(BaseModel):
    action_results: list[ActionResult]

class DetailedAgentStepOutput(AgentStepOutput):
    scraped_page: ScrapedPage | None
    extract_action_prompt: str | None
    llm_response: dict | Any | None
    actions: list[Action]
```

This output captures:

- The list of executed `ActionResult` objects. [skyvern/webeye/actions/responses.py:8-124]()
- The scraped DOM and page screenshot data. [skyvern/webeye/scraper/scraped_page.py:40-46]()
- The LLM prompt and response JSON.
- The structured list of parsed actions.

Sources: [skyvern/schemas/steps.py:1-49](), [skyvern/webeye/actions/actions.py:150-167]()

### Artifacts Collected

| Artifact Type       | Description                        | Created When                    |
|---------------------|----------------------------------|--------------------------------|
| `SCREENSHOT_LLM`    | Screenshots sent to the LLM      | Before calling LLM             |
| `SCREENSHOT_ACTION`  | Screenshots captured after action execution | After each action          |
| `LLM_PROMPT`        | The prompt text sent to LLM      | Before LLM call                |
| `LLM_RESPONSE`      | Raw JSON response from LLM       | After LLM call                |
| `VISIBLE_ELEMENTS_TREE` | Scraped webpage DOM tree      | After scraping page           |
| `ACTION`            | Details for each executed action  | Per executed action           |
| `HAR`               | Optional HTTP Archive of network | Optionally during step        |

These artifacts support detailed analysis and can be persisted to external storage.

Sources: [skyvern/forge/sdk/artifact/models.py:1-50](), [skyvern/forge/agent.py:1086-1382]()

---

## LLM Caller Management and Speculative Planning

For some LLM engines, such as CUA engines (Anthropic, UI-TARS), the agent keeps a stateful LLMCaller instance which holds conversation history and tool call cache.

### Caller Lifecycle Diagram

```mermaid
graph TB
    Start["execute_step()"]
    CheckEngine{"Is LLM engine<br/>a CUA type?"}
    GetCaller["LLMCallerManager.get_llm_caller(task_id, engine)"]
    CallerExists{"Caller exists?"}
    CreateCaller["Create new LLMCaller for task"]
    SetCaller["LLMCallerManager.set_llm_caller(task_id, engine, caller)"]
    UseExisting["Use existing LLMCaller"]
    AgentStep["Call agent_step(llm_caller)"]
    
    Start --> CheckEngine
    CheckEngine -->|Yes| GetCaller
    CheckEngine -->|No| AgentStep
    GetCaller --> CallerExists
    CallerExists -->|No| CreateCaller
    CallerExists -->|Yes| UseExisting
    CreateCaller --> SetCaller
    SetCaller --> AgentStep
    UseExisting --> AgentStep
```

Sources: [skyvern/forge/agent.py:469-492](), [skyvern/forge/sdk/api/llm/api_handler_factory.py:1-300]()

The `LLMCaller` instance manages:

- The conversation history with the LLM for context continuity.
- Tool call results and cached information.
- Screenshot scaling settings for prompt preparation.
- Provider-specific parameters and prompt templates.

This caller state enables speculative planning, where the agent can maintain continuity across steps, improving plan accuracy and reducing prompt tokens.

Sources: [skyvern/forge/agent.py:469-492](), [skyvern/forge/sdk/api/llm/api_handler_factory.py:1-300]()

---

## Summary

The `ForgeAgent` and step execution lifecycle constitute the core of Skyvern's AI-powered browser automation:

- **ForgeAgent** orchestrates task execution at the step level, managing browser state, task/step lifecycle, and LLM interaction.
- **Step Execution** iteratively scrapes the webpage, generates candidate actions via an LLM, executes actions, and verifies progress.
- **Task Creation** ties workflow blocks to runtime tasks, initializing steps and preparing execution context.
- **Error Handling and Retry** mechanisms ensure reliability with configurable retry counts and graceful failure.
- **Workflow Integration** enables complex automation scenarios by sequencing steps and tasks through workflow blocks.
- **Artifact and Output Management** preserves rich data for debugging and downstream processing.
- **LLM Caller Management** supports stateful multi-turn interaction for planning and speculative execution.

This architecture handles the complexity of continuously interacting with real websites using AI-driven decision-making, providing a robust foundation for web automation at scale.

---

# References and Sources

- [skyvern/forge/agent.py:1-1672]()
- [skyvern/forge/sdk/workflow/service.py:652-746]()
- [skyvern/forge/sdk/workflow/models/block.py:577-850]()
- [skyvern/forge/sdk/schemas/tasks.py:141-195]()
- [skyvern/forge/sdk/models.py:1-150]()
- [skyvern/forge/sdk/db/models.py:71-150]()
- [skyvern/schemas/steps.py:1-49]()
- [skyvern/webeye/actions/actions.py:150-167]()
- [skyvern/webeye/actions/responses.py:8-124]()
- [skyvern/forge/sdk/artifact/models.py:1-50]()
- [skyvern/forge/sdk/api/llm/api_handler_factory.py:1-300]()
- [skyvern/forge/failure_classifier.py:25-202]()
- [skyvern/exceptions.py:28-72]()

---

# Page: Action System

# Action System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skyvern/client/types/click_context.py](skyvern/client/types/click_context.py)
- [skyvern/forge/prompts/skyvern/auto-completion-choose-option.j2](skyvern/forge/prompts/skyvern/auto-completion-choose-option.j2)
- [skyvern/forge/prompts/skyvern/auto-completion-potential-answers.j2](skyvern/forge/prompts/skyvern/auto-completion-potential-answers.j2)
- [skyvern/forge/prompts/skyvern/auto-completion-tweak-value.j2](skyvern/forge/prompts/skyvern/auto-completion-tweak-value.j2)
- [skyvern/forge/prompts/skyvern/check-phone-number-format.j2](skyvern/forge/prompts/skyvern/check-phone-number-format.j2)
- [skyvern/forge/prompts/skyvern/custom-select.j2](skyvern/forge/prompts/skyvern/custom-select.j2)
- [skyvern/forge/prompts/skyvern/decisive-criterion-validate.j2](skyvern/forge/prompts/skyvern/decisive-criterion-validate.j2)
- [skyvern/forge/prompts/skyvern/extract-action-static.j2](skyvern/forge/prompts/skyvern/extract-action-static.j2)
- [skyvern/forge/prompts/skyvern/extract-action.j2](skyvern/forge/prompts/skyvern/extract-action.j2)
- [skyvern/forge/prompts/skyvern/opened-dropdown-confirm.j2](skyvern/forge/prompts/skyvern/opened-dropdown-confirm.j2)
- [skyvern/forge/prompts/skyvern/parse-input-or-select-context.j2](skyvern/forge/prompts/skyvern/parse-input-or-select-context.j2)
- [skyvern/forge/prompts/skyvern/single-click-action.j2](skyvern/forge/prompts/skyvern/single-click-action.j2)
- [skyvern/forge/prompts/skyvern/single-input-action.j2](skyvern/forge/prompts/skyvern/single-input-action.j2)
- [skyvern/forge/prompts/skyvern/single-select-action.j2](skyvern/forge/prompts/skyvern/single-select-action.j2)
- [skyvern/forge/prompts/skyvern/single-upload-action.j2](skyvern/forge/prompts/skyvern/single-upload-action.j2)
- [skyvern/forge/sdk/cache/extraction_cache.py](skyvern/forge/sdk/cache/extraction_cache.py)
- [skyvern/forge/sdk/db/polls.py](skyvern/forge/sdk/db/polls.py)
- [skyvern/schemas/steps.py](skyvern/schemas/steps.py)
- [skyvern/utils/prompt_engine.py](skyvern/utils/prompt_engine.py)
- [skyvern/webeye/actions/actions.py](skyvern/webeye/actions/actions.py)
- [skyvern/webeye/actions/models.py](skyvern/webeye/actions/models.py)
- [skyvern/webeye/actions/parse_actions.py](skyvern/webeye/actions/parse_actions.py)
- [skyvern/webeye/scraper/scraped_page.py](skyvern/webeye/scraper/scraped_page.py)
- [skyvern/webeye/transient_page_observer.py](skyvern/webeye/transient_page_observer.py)
- [tests/unit/golden_prompts/extract-action-static.control.txt](tests/unit/golden_prompts/extract-action-static.control.txt)
- [tests/unit/golden_prompts/extract-action.control.txt](tests/unit/golden_prompts/extract-action.control.txt)
- [tests/unit/test_action_error_extraction.py](tests/unit/test_action_error_extraction.py)
- [tests/unit/test_actions.py](tests/unit/test_actions.py)
- [tests/unit/test_download_action_dedup.py](tests/unit/test_download_action_dedup.py)
- [tests/unit/test_economy_tree_portal_priority.py](tests/unit/test_economy_tree_portal_priority.py)
- [tests/unit/test_extract_information_previous_info_cap.py](tests/unit/test_extract_information_previous_info_cap.py)
- [tests/unit/test_extract_information_retry_bypass.py](tests/unit/test_extract_information_retry_bypass.py)
- [tests/unit/test_extract_information_text_optout.py](tests/unit/test_extract_information_text_optout.py)
- [tests/unit/test_extraction_cache.py](tests/unit/test_extraction_cache.py)
- [tests/unit/test_load_prompt_with_elements_ceiling.py](tests/unit/test_load_prompt_with_elements_ceiling.py)
- [tests/unit/test_scoped_xhr_download_capture.py](tests/unit/test_scoped_xhr_download_capture.py)
- [tests/unit/test_transient_page_observer.py](tests/unit/test_transient_page_observer.py)

</details>



The Action System defines the typed representation of browser automation actions in Skyvern. It provides a Pydantic-based class hierarchy for representing operations like clicks, text inputs, file uploads, and task decisions. These action objects are generated by parsing responses from multiple LLM engines and consumed by the `ActionHandler` for execution.

## Purpose and Scope

This page covers:

- The `ActionType` enum and typed action classes
- Action class hierarchy and inheritance structure
- Action parsing from multi-engine LLM responses (`parse_actions()`, `parse_cua_actions()`, `parse_anthropic_actions()`, `parse_ui_tars_actions()`)
- Supporting models (`SelectOption`, `InputOrSelectContext`, `ClickContext`, `CompleteVerifyResult`)
- Action validation and polymorphic construction
- Secret parameter resolution in actions
- LLM tool call integration with actions
- Special action handling, error handling, and data extraction notes

For action execution logic, retry mechanisms, and handler implementation, see page 3.3 (Action Handler and Execution). For orchestration by the agent, see page 3.1.

---

## Action Class Hierarchy

The core class hierarchy of actions is based on Pydantic models, allowing full type validation and serialization. The diagram below shows the core classes and their relationships.

```mermaid
classDiagram
    direction TB
    
    class Action {
        <<BaseModel>>
        +ActionType action_type
        +ActionStatus status
        +str action_id
        +str organization_id
        +str task_id
        +str step_id
        +int step_order
        +int action_order
        +float confidence_float
        +str reasoning
        +str intention
        +str response
        +str element_id
        +str skyvern_element_hash
        +dict skyvern_element_data
        +str tool_call_id
        +str xpath
        +datetime created_at
        +validate(value) Action
        +get_xpath() str
    }
    
    class WebAction {
        +str element_id (required)
    }
    
    class DecisiveAction {
        +list~UserDefinedError~ errors
    }
    
    class ClickAction {
        +str file_url
        +bool download
        +int x
        +int y
        +str button
        +int repeat
        +ClickContext click_context
    }
    
    class InputTextAction {
        +str text (required)
        +bool totp_code_required
        +InputOrSelectContext input_or_select_context
    }
    
    class SelectOptionAction {
        +SelectOption option (required)
        +bool download
        +InputOrSelectContext input_or_select_context
    }
    
    class UploadFileAction {
        +str file_url (required)
        +bool is_upload_file_tag
    }
    
    class CompleteAction {
        +bool verified
        +str data_extraction_goal
        +list~UserDefinedError~ errors
    }
    
    class TerminateAction {
        +list~UserDefinedError~ errors
    }
    
    class WaitAction {
        +int seconds
    }
    
    class GotoUrlAction {
        +str url (required)
        +bool is_magic_link
    }
    
    Action <|-- WebAction
    Action <|-- DecisiveAction
    Action <|-- WaitAction
    Action <|-- ReloadPageAction
    Action <|-- ClosePageAction
    Action <|-- NullAction
    Action <|-- SolveCaptchaAction
    Action <|-- ExtractAction
    Action <|-- ScrollAction
    Action <|-- KeypressAction
    Action <|-- GotoUrlAction
    Action <|-- MoveAction
    Action <|-- DragAction
    Action <|-- VerificationCodeAction
    Action <|-- LeftMouseAction
    
    WebAction <|-- ClickAction
    WebAction <|-- InputTextAction
    WebAction <|-- UploadFileAction
    WebAction <|-- SelectOptionAction
    WebAction <|-- CheckboxAction
    WebAction <|-- DownloadFileAction
    
    DecisiveAction <|-- TerminateAction
    DecisiveAction <|-- CompleteAction
```

- The base `Action` class contains common metadata fields like identifiers, status, reasoning, and element references.
- `WebAction` is a subclass for actions targeting DOM elements requiring valid `element_id`.
- `DecisiveAction` represents terminal actions (`CompleteAction` or `TerminateAction`) that finalize task execution, possibly with error information.
- Specific subclasses implement fields and logic for action types like clicks, text input, file uploads, selection of options, waits, navigation, and advanced behaviors.

### Sources

- [skyvern/webeye/actions/actions.py:131-187]()
- [skyvern/webeye/actions/actions.py:200-206]()
- [skyvern/webeye/actions/actions.py:204-206]()

---

## Action Types and Fields

### WebAction Types

The primary web interaction actions involve DOM elements and include:

| Action Type    | Class            | Required Fields                          | Optional Fields                                  | Purpose                                  |
|----------------|------------------|----------------------------------------|-------------------------------------------------|------------------------------------------|
| `CLICK`        | `ClickAction`    | `element_id`                           | `file_url`, `download`, `x`, `y`, `button`, `repeat`, `click_context` | Click the element, optionally download or upload |
| `INPUT_TEXT`   | `InputTextAction`| `element_id`, `text`                    | `totp_code_required`, `input_or_select_context` | Input text into an element                |
| `SELECT_OPTION`| `SelectOptionAction` | `element_id`, `option`               | `download`, `input_or_select_context`           | Select an option from a dropdown          |
| `UPLOAD_FILE`  | `UploadFileAction` | `element_id`, `file_url`               | `is_upload_file_tag`                              | Upload a file to an input                  |
| `CHECKBOX`     | `CheckboxAction` | `element_id`, `is_checked`             | -                                               | Toggle checkbox state                      |
| `DOWNLOAD_FILE`| `DownloadFileAction` | `element_id`, `file_name`             | -                                               | (Deprecated) Trigger file download         |

**ClickAction** features:

- Element-based clicking using DOM `element_id`
- Coordinate-based clicking (e.g. for CUA mode) via `x`, `y`
- `repeat` for multi-clicks (double, triple)
- Supports `button` ("left", "right") specification

**InputTextAction** supports:

- `totp_code_required` flag indicating verification code input
- `input_or_select_context` for metadata like required field, search bar detection, location input, and date type

**SelectOptionAction** uses `SelectOption` model:

```python
class SelectOption(BaseModel):
    label: str | None = None  # Visible text on option
    value: str | None = None  # HTML option value attribute
    index: int | None = None  # Option position index in list
```

At least one field is expected to assist robust option matching.

Sources:

- [skyvern/webeye/actions/actions.py:218-230]()
- [skyvern/webeye/actions/actions.py:232-241]()
- [skyvern/webeye/actions/actions.py:243-257]()
- [skyvern/webeye/actions/actions.py:259-265]()
- [skyvern/webeye/actions/action_types.py:10-42]()
- [skyvern/webeye/actions/actions.py:52-59]()

### Non-Web Action Types

| Action Type    | Class            | Required Fields  | Optional Fields        | Purpose                              |
|----------------|------------------|------------------|-----------------------|------------------------------------|
| `COMPLETE`     | `CompleteAction` | None             | `verified`, `data_extraction_goal`, `errors` | Mark task success completion        |
| `TERMINATE`    | `TerminateAction`| None             | `errors`              | Terminate task with failure          |
| `WAIT`         | `WaitAction`     | None             | `seconds` (default 20)| Wait for page readiness or timeout  |
| `SOLVE_CAPTCHA`| `SolveCaptchaAction` | None           | None                  | Request user to solve captcha       |
| `RELOAD_PAGE`  | `ReloadPageAction`| None             | None                  | Refresh current page                 |
| `CLOSE_PAGE`   | `ClosePageAction`| None             | None                  | Close current browser tab            |
| `NULL_ACTION`  | `NullAction`     | None             | None                  | No-op action for placeholder         |

Sources:

- [skyvern/webeye/actions/actions.py:281-287]()
- [skyvern/webeye/actions/actions.py:289-294]()
- [skyvern/webeye/actions/actions.py:296-301]()
- [skyvern/webeye/actions/actions.py:303-307]()
- [skyvern/webeye/actions/actions.py:209-211]()
- [skyvern/webeye/actions/actions.py:214-216]()

### Computer-Use Agent (CUA) Action Types

These types are generated by coordinate and low-level input based AI agents:

| Action Type      | Class               | Required Fields                      | Purpose                           |
|------------------|---------------------|------------------------------------|---------------------------------|
| `SCROLL`         | `ScrollAction`      | `scroll_x`, `scroll_y` (pixel offsets) | Scroll page or container        |
| `KEYPRESS`       | `KeypressAction`    | `keys` (list of keys)               | Press keyboard keys              |
| `MOVE`           | `MoveAction`        | `x`, `y` (coordinates)              | Move mouse pointer               |
| `DRAG`           | `DragAction`        | `start_x`, `start_y`, `path` (coordinates list) | Drag mouse along path           |
| `LEFT_MOUSE`     | `LeftMouseAction`   | `direction` ("down" or "up")        | Mouse button press/release       |
| `GOTO_URL`       | `GotoUrlAction`     | `url`                             | Navigate browser to URL          |
| `VERIFICATION_CODE`| `VerificationCodeAction` | `verification_code`             | Submit verification code         |

These actions come from CUA engines such as the OpenAI and Anthropic CUA parsers.

Sources:

- [skyvern/webeye/actions/actions.py:309-332]()
- [skyvern/webeye/actions/parse_actions.py:260-409]()
- [skyvern/webeye/actions/parse_actions.py:412-655]()

---

## Supporting Models

### SelectOption

Model for dropdown or selection options:

```python
class SelectOption(BaseModel):
    label: str | None = None  # Visible text on option
    value: str | None = None  # HTML option value attribute
    index: int | None = None  # Option position index in list
```

At least one field is expected to assist robust option matching.

Sources:

- [skyvern/webeye/actions/actions.py:52-59]()

### InputOrSelectContext

Contextual metadata describing input/select fields to allow AI reasoning about inputs:

```python
class InputOrSelectContext(BaseModel):
    intention: str | None = None  # Purpose or intent of field
    field: str | None = None      # Field name or label
    is_required: bool | None = None  # Required flag
    is_search_bar: bool | None = None # Input acts as search bar
    is_location_input: bool | None = None # Location/address field
    is_date_related: bool | None = None   # Date input (date or datetime)
    date_format: str | None = None         # Expected format (e.g. "YYYY-MM-DD")
    is_text_captcha: bool | None = None   # Text captcha input field
```

This allows the agent to tune behavior for specific input types (autocomplete, validation, date formatting, etc.).

Sources:

- [skyvern/webeye/actions/actions.py:108-120]()

### ClickContext

Metadata supporting click decisions:

```python
class ClickContext(BaseModel):
    thought: str | None = None           # LLM rationale for click
    single_option_click: bool | None = None # True if click deterministic and cacheable
    desired_state: bool | None = None # For toggle controls, desired final state
```

`single_option_click` distinguishes certain clicks for script caching and action certainty. `desired_state` is used for level-triggered toggle intents.

Sources:

- [skyvern/webeye/actions/actions.py:123-129]()
- [skyvern/client/types/click_context.py:1-10]()

### CompleteVerifyResult

Supporting structure for verifying if a user goal is complete:

```python
class CompleteVerifyResult(BaseModel):
    status: VerificationStatus | None = None  # New tri-state status: complete, terminate, continue
    user_goal_achieved: bool = False          # Legacy flag for backward compatibility
    should_terminate: bool = False             # Legacy termination flag
    thoughts: str                             # Reasoning explanation
    page_info: str | None = None              # Page related info
```

The `VerificationStatus` enum enables clearer signaling:

- `complete`: Task is done successfully
- `terminate`: Task cannot proceed (failure)
- `continue_step`: Task requires more actions

Sources:

- [skyvern/webeye/actions/actions.py:69-106]()

### UserDefinedError

User-defined domain-specific errors can be attached to decisive actions:

```python
class UserDefinedError(BaseModel):
    error_code: str           # Code string identifying error type
    reasoning: str            # Explanation of error reasoning
    confidence_float: float   # Confidence of error detection (0.0–1.0)
```

This supports detailed failure reporting and conditional retry logic.

Sources:

- [skyvern/errors/errors.py:1-10]()

---

## Action Creation from LLM Responses

Skyvern supports multiple LLM engines producing action definitions in different formats. Parsers convert these differing outputs into concrete `Action` instances.

```mermaid
flowchart TD
    subgraph "LLM Response Formats"
        A["Skyvern JSON Response"]
        B["OpenAI CUA computer_call"]
        C["Anthropic tool_use blocks"]
        D["UI-TARS Response"]
    end
    
    subgraph "Parser Selection"
        E["parse_actions()"]
        F["parse_cua_actions()"]
        G["parse_anthropic_actions()"]
        H["parse_ui_tars_actions()"]
    end
    
    subgraph "Action Construction"
        I["parse_action() helper"]
        J["Direct Action instantiation"]
        K["Coordinate conversion"]
        L["Tool call ID assignment"]
    end
    
    subgraph "Output"
        M["List[Action] with metadata"]
        N["organization_id, task_id, step_id set"]
        O["action_order assigned"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> H
    
    E --> I
    I --> J
    
    F --> K
    F --> L
    K --> J
    
    G --> K
    G --> L
    K --> J
    
    H --> J
    
    J --> M
    M --> N
    N --> O
```

### Skyvern Engine Parser (`parse_actions`)

- Parses JSON arrays from Skyvern LLM prompts (see prompt template [`extract-action.j2`](skyvern/forge/prompts/skyvern/extract-action.j2) and [`extract-action-static.j2`](skyvern/forge/prompts/skyvern/extract-action-static.j2))
- Each action object is passed to `parse_action()` helper which:
  - Maps string `action_type` to an enum [skyvern/webeye/actions/parse_actions.py:118-129]()
  - Finds corresponding subclass [skyvern/webeye/actions/parse_actions.py:137-257]()
  - Instantiates that class with action attributes [skyvern/webeye/actions/parse_actions.py:137-257]()
  - Enriches with DOM element hashes and data from `ScrapedPage` [skyvern/webeye/actions/parse_actions.py:87-102]()
- Metadata like `organization_id`, `workflow_run_id`, `task_id`, `step_id`, `step_order`, and `action_order` are set post-parsing for tracking. [skyvern/webeye/actions/parse_actions.py:750-755]()

**Example action JSON fragment** from LLM:

```json
{
  "reasoning": "Click login button to authenticate",
  "user_detail_query": "What credentials to use for login?",
  "user_detail_answer": "Use username and password",
  "confidence_float": 0.95,
  "action_type": "CLICK",
  "id": "btn-login",
  "click_context": {
    "thought": "Only login button present",
    "single_option_click": true
  }
}
```

Sources:

- [skyvern/webeye/actions/parse_actions.py:83-186]()
- [skyvern/webeye/actions/parse_actions.py:188-257]()
- [skyvern/forge/prompts/skyvern/extract-action.j2:1-70]()
- [skyvern/forge/prompts/skyvern/extract-action-static.j2:1-70]()

### Computer Use Agent Parsers

Two coordinate-based LLM engines produce different JSON shapes for actions:

- **OpenAI CUA (`parse_cua_actions()`)**:
  - Reads `computer_call` objects from LLM response [skyvern/webeye/actions/parse_actions.py:260-409]()
  - Converts CUA low-level commands (`click`, `scroll`, `keypress`, `type`, `move`, `drag`) to Skyvern Actions (`ClickAction`, `ScrollAction`, etc.) [skyvern/webeye/actions/parse_actions.py:280-399]()
  - Extracts reasoning where present [skyvern/webeye/actions/parse_actions.py:274]()
  
- **Anthropic CUA (`parse_anthropic_actions()`)**:
  - Reads `tool_use` blocks named "computer" [skyvern/webeye/actions/parse_actions.py:412-655]()
  - Scales coordinates from screenshot size to browser viewport size [skyvern/webeye/actions/parse_actions.py:429-430]()
  - Supports specialized mouse clicks (including `double_click`, `right_click`), drag, move, keyboard events, scrolling, and verification code submission [skyvern/webeye/actions/parse_actions.py:441-645]()
  - Binds `tool_call_id` to actions for LLM feedback [skyvern/webeye/actions/parse_actions.py:436]()
  
- **UI-TARS (`parse_ui_tars_actions()`)**:
  - Parses UI-TARS-specific action formats into Skyvern Actions with appropriate metadata [skyvern/webeye/actions/parse_actions.py:658-743]()

All produce lists of typed Action objects linked with metadata such as task and step IDs.

Sources:

- [skyvern/webeye/actions/parse_actions.py:260-409]()
- [skyvern/webeye/actions/parse_actions.py:412-655]()
- [skyvern/webeye/actions/parse_actions.py:658-743]()

### Parser Comparison Table

| Parser                  | Input Format                 | Action Creation                | Element Identification        | Coordinate Handling             |
|-------------------------|-----------------------------|-------------------------------|------------------------------|-------------------------------|
| `parse_actions()`       | JSON with action_type + id  | `parse_action()` direct mapping| Uses DOM element hashes       | Not applicable (element-based)|
| `parse_cua_actions()`   | OpenAI `computer_call`s     | Converts CUA commands          | No element references (`""`)  | Pixel coordinates direct      |
| `parse_anthropic_actions()`| Anthropic `tool_use` blocks | Converts tool calls           | No element references         | Scales coords from screenshot to viewport |
| `parse_ui_tars_actions()`| UI-TARS format              | Custom parser to Skyvern Actions| Supports elements            | Elements and coords supported |

All parsers yield a list of validated `Action` objects for downstream execution.

Sources:

- [skyvern/webeye/actions/parse_actions.py:188-257]()
- [skyvern/webeye/actions/parse_actions.py:260-409]()
- [skyvern/webeye/actions/parse_actions.py:412-743]()

---

## Action Validation

The `Action.model_validate()` class method enables polymorphic validation and instantiation from plain dictionaries:

```mermaid
flowchart TD
    A["dict with 'action_type'"] --> B["Action.model_validate(value)"]
    
    B --> C{"action_type?"}
    
    C -->|"CLICK"| D["ClickAction.model_validate()"]
    C -->|"INPUT_TEXT"| E["InputTextAction.model_validate()"]
    C -->|"UPLOAD_FILE"| F["UploadFileAction.model_validate()"]
    C -->|"SELECT_OPTION"| G["SelectOptionAction.model_validate()"]
    C -->|"COMPLETE"| H["CompleteAction.model_validate()"]
    C -->|"TERMINATE"| I["TerminateAction.model_validate()"]
    C -->|"other types"| J["Other action classes"]
    
    D --> K["Typed Action instance"]
    E --> K
    F --> K
    G --> K
    H --> K
    I --> K
    J --> K
    
    K --> L["Pydantic validation applied"]
```

- Receives an untyped dictionary
- Extracts `action_type` and dispatches to corresponding subclass validation
- Returns fully typed `Action` instance with validation or raises `ValidationError`
- Ensures safe instantiation from user or LLM JSON responses

Field validation applies constraints such as required fields (`text` for input, `option` for select), optional fields with defaults, and conditional requirements.

Sources:

- [skyvern/webeye/actions/actions.py:131-187]()
- [skyvern/webeye/actions/actions.py:218-265]()
- [skyvern/webeye/actions/parse_actions.py:113-160]()
- [tests/unit/test_actions.py:88-104]()

---

## Action Validation and Error Handling

The system tracks action execution status with:

- `ActionStatus` enum: `pending`, `skipped`, `failed`, `completed` [skyvern/webeye/actions/actions.py:29-31]()
- Errors caught during handling are converted into structured `ActionFailure` results

```mermaid
flowchart TD
    A["ActionHandler.handle_action()"] --> B["check_for_invalid_web_action()"]
    B --> C{"Valid web action?"}
    C -->|No| D["ActionFailure with MissingElement"]
    C -->|Yes| E["Execute handler"]
    
    E --> F{"Handler success?"}
    F -->|Yes| G["ActionSuccess"]
    F -->|No| H["ActionFailure"]
    
    G --> I["action.status = completed"]
    H --> J["action.status = failed"]
    D --> K["action.status = failed"]
    
    L["Exception handling"] --> M["MissingElement"]
    L --> N["MultipleElementsFound"]
    L --> O["LLMProviderError"] 
    L --> P["Generic Exception"]
    
    M --> Q["ActionFailure"]
    N --> Q
    O --> Q
    P --> Q
```

Common exceptions handled:

| Exception                  | Cause                            | Result                       |
|----------------------------|---------------------------------|------------------------------|
| `MissingElement`           | Element not found in DOM         | `ActionFailure` (stop=false)  |
| `MultipleElementsFound`    | Ambiguous element query          | `ActionFailure`              |
| `LLMProviderError`         | LLM interaction failure          | `ActionFailure`              |
| `InteractWithDisabledElement` | Attempt to act on disabled element | `ActionFailure`          |

Error results can signal whether execution should continue or terminate based on the error type.

Sources:

- [skyvern/webeye/actions/actions.py:29-31]()
- [skyvern/exceptions.py:64-76]()

---

## Secret Parameter Resolution

Sensitive data such as secrets or TOTP codes require special handling before action execution.

```mermaid
flowchart TD
    A["InputTextAction.text"] --> B["get_actual_value_of_parameter_if_secret()"]
    B --> C{"Is secret parameter?"}
    
    C -->|Yes| D{"Secret type?"}
    D -->|"BitwardenConstants.TOTP"| E["Get TOTP code"]
    D -->|"OnePasswordConstants.TOTP"| F["Get 1Password TOTP"]
    D -->|"Parameter key"| G["Resolve from context"]
    
    C -->|No| H["Use original text"]
    
    E --> I["poll_otp_value()"]
    F --> I
    G --> J["Context parameter resolution"]
    
    I --> K["Return resolved value"]
    J --> K
    H --> K
```

- Checks if the `text` value references a secret or parameter key [skyvern/webeye/actions/parse_actions.py:769-770]()
- Resolves TOTP codes through polling via `poll_otp_value()` [skyvern/webeye/actions/parse_actions.py:31-32]()
- Looks up parameter context for contextual secrets
- If not secret, the original value is used unchanged

This allows dynamic secrets injection at runtime without exposing credentials in code or logs.

Sources:

- [skyvern/webeye/actions/parse_actions.py:769-770]()
- [skyvern/webeye/actions/parse_actions.py:31-32]()
- [skyvern/forge/sdk/db/polls.py:1-51]()

---

## LLM Tool Call Integration

Skyvern supports a closed feedback loop between LLM tool calls and action execution results.

```mermaid
sequenceDiagram
    participant LLM as "LLM System"
    participant AC as "Action with tool_call_id"
    participant AH as "ActionHandler"
    participant LC as "LLMCaller"
    
    LLM->>AC: Create action with tool_call_id
    AC->>AH: Execute action
    
    alt Action Success
        AH->>LC: Add tool result (success)
        Note over LC: {"type": "tool_result", "tool_use_id": "...", "content": "Tool executed successfully"}
    else Action Failure
        AH->>LC: Add tool result (failure)  
        Note over LC: {"type": "tool_result", "tool_use_id": "...", "content": "Tool execution failed"}
    end
    
    LC->>LLM: Tool call feedback
```

- The `tool_call_id` field tags actions generated from LLM tool calls [skyvern/webeye/actions/actions.py:153]()
- `ActionHandler` reports success/failure back to the `LLMCaller`
- `LLMCaller` manages lifecycle of LLM tool invocations
- This enables LLM engines (notably Anthropic CUA and UI-TARS) to adapt based on real execution results

Sources:

- [skyvern/webeye/actions/actions.py:153]()
- [skyvern/forge/sdk/api/llm/api_handler_factory.py:395-417]()

---

## Special Action Handling

### Computer-Use Agent (CUA) Actions

- Coordinate and low-level mouse/key actions are parsed by `parse_cua_actions()` from OpenAI or Anthropic tool blocks. [skyvern/webeye/actions/parse_actions.py:260-655]()
- These are converted to Skyvern `Action` subclasses with mapped fields and coordinates. [skyvern/webeye/actions/parse_actions.py:280-645]()
- If no actions are detected in CUA output, fallback logic runs to decide next step (wait, complete, terminate, verification code).

### Verification Codes and Totp

- `VerificationCodeAction` supports entering codes (2FA, MFA) automatically. [skyvern/webeye/actions/actions.py:330-332]()
- System can poll or extract codes from contextual sources linked to workflow credentials. [skyvern/webeye/actions/parse_actions.py:31-32]()

Sources:

- [skyvern/webeye/actions/parse_actions.py:260-655]()
- [skyvern/webeye/actions/actions.py:330-332]()
- [skyvern/webeye/actions/parse_actions.py:31-32]()

---

## Data Extraction

- The `CompleteAction` may include a `data_extraction_goal` string specifying what data to extract before completion. [skyvern/webeye/actions/actions.py:160]()
- Extraction uses separate LLM prompts to parse page content into structured output. [skyvern/forge/prompts/skyvern/extract-action.j2:26]()
- Enables Skyvern not just to automate button clicking/input, but also to collect meaningful structured data.

Sources:

- [skyvern/webeye/actions/actions.py:160]()
- [skyvern/forge/prompts/skyvern/extract-action.j2:26]()

---

## Error Handling

The system manages:

- Parsing validation errors (missing required fields, incorrect types) [skyvern/webeye/actions/parse_actions.py:9-10]()
- User defined errors attached to decisive actions for domain-specific error reporting [skyvern/webeye/actions/actions.py:157-159]()
- Action execution errors with robust error classes for known failure modes [skyvern/exceptions.py:1-100]()
- Retry logic integrated at the ActionHandler level

Together, these ensure stable and transparent task automation with detailed diagnostics.

Sources:

- [skyvern/webeye/actions/parse_actions.py:9-10]()
- [skyvern/webeye/actions/actions.py:157-159]()
- [skyvern/exceptions.py:1-100]()

---

## Context Management

Actions are associated with organizational and workflow context metadata for traceability.

```python
action_instance.organization_id = task.organization_id
action_instance.workflow_run_id = task.workflow_run_id
action_instance.task_id = task.task_id
action_instance.step_id = step_id
action_instance.step_order = step_order
action_instance.action_order = idx
```

This metadata facilitates logging, debugging, and linking actions to workflow execution state.

Sources:

- [skyvern/webeye/actions/parse_actions.py:750-755]()
- [skyvern/forge/sdk/core/skyvern_context.py:1-100]()

---

# Action System Bridging Diagrams

## Natural Language to Code Action Representation

```mermaid
flowchart LR
    NLP["Natural Language Goal & User Details"]
    LLM["LLM Engines:\nSkyvern LLM\nOpenAI CUA\nAnthropic CUA\nUI-TARS"]
    Prompt["Prompt Templates:\nextract-action.j2\nsingle-click-action.j2\nsingle-input-action.j2\ncustom-select.j2\nopened-dropdown-confirm.j2\n..."]
    LLMOutput["LLM JSON / Tool Use Outputs / computer_call / tool_use blocks"]
    Parser["Action Parsers:\nparse_actions()\nparse_cua_actions()\nparse_anthropic_actions()\nparse_ui_tars_actions()"]
    Actions["Typed Action Models\n(Base 'Action' and subclasses)"]
    
    NLP --> LLM
    LLM --> Prompt
    Prompt --> LLMOutput
    LLMOutput --> Parser
    Parser --> Actions
```

- User natural language goals and details are input to multiple LLM engines
- Specialized prompt templates are used for action extraction
- LLM outputs vary by engine and format
- Parsers transform these into typed `Action` models for runtime

Sources:

- [skyvern/forge/prompts/skyvern/extract-action.j2]()
- [skyvern/forge/prompts/skyvern/single-click-action.j2]()
- [skyvern/forge/prompts/skyvern/single-input-action.j2]()
- [skyvern/forge/prompts/skyvern/custom-select.j2]()
- [skyvern/forge/prompts/skyvern/opened-dropdown-confirm.j2]()
- [skyvern/webeye/actions/parse_actions.py:50-200]()

## Code Entities in Action Parsing and Execution

```mermaid
flowchart LR
    ActionInput["LLM action JSON"]
    parse_action["parse_action()"]
    ActionClass["Pydantic Action classes (ClickAction, InputTextAction, etc.)"]
    WorkflowContext["Workflow and Task Context\n(organization_id, task_id, step_id, etc.)"]
    ActionHandler["ActionHandler.handle_action()"]
    ExecutionResults["ActionResult objects\n(success/failure)"]
    LLMCaller["LLMCaller\n(tool call management)"]
    
    ActionInput --> parse_action
    parse_action --> ActionClass
    ActionClass --> WorkflowContext
    WorkflowContext --> ActionHandler
    ActionHandler --> ExecutionResults
    ExecutionResults --> LLMCaller
    LLMCaller --> ActionInput
```

- `parse_action()` converts JSON dictionaries into typed `Action` objects [skyvern/webeye/actions/parse_actions.py:80-160]()
- Workflow context metadata is applied [skyvern/webeye/actions/parse_actions.py:750-755]()
- `ActionHandler` executes these actions in the browser
- Execution results are tracked and reported back to the LLM caller system for feedback

Sources:

- [skyvern/webeye/actions/actions.py:131-187]()
- [skyvern/webeye/actions/parse_actions.py:80-160]()
- [skyvern/webeye/actions/parse_actions.py:750-755]()

---

The Action System is central to translating high-level AI instructions into concrete, typed instructions operating on web pages. It carefully bridges the natural language input space to code entities, supports multiple LLM engines and action formats, and ensures robust validation and execution tracking for reliable browser automation.

Sources:

- [skyvern/webeye/actions/actions.py]()
- [skyvern/webeye/actions/parse_actions.py]()
- [skyvern/forge/prompts/skyvern/extract-action.j2]()
- [skyvern/forge/prompts/skyvern/single-click-action.j2]()
- [skyvern/forge/prompts/skyvern/single-input-action.j2]()
- [skyvern/schemas/steps.py]()
- [skyvern/errors/errors.py]()
- [skyvern/webeye/actions/models.py]()

---

# Page: Action Handler and Execution

# Action Handler and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skyvern/core/script_generations/fuzzy_matcher.py](skyvern/core/script_generations/fuzzy_matcher.py)
- [skyvern/exceptions.py](skyvern/exceptions.py)
- [skyvern/forge/agent.py](skyvern/forge/agent.py)
- [skyvern/forge/agent_functions.py](skyvern/forge/agent_functions.py)
- [skyvern/utils/url_validators.py](skyvern/utils/url_validators.py)
- [skyvern/webeye/actions/handler.py](skyvern/webeye/actions/handler.py)
- [skyvern/webeye/navigation.py](skyvern/webeye/navigation.py)
- [skyvern/webeye/scraper/domUtils.js](skyvern/webeye/scraper/domUtils.js)
- [skyvern/webeye/scraper/scraper.py](skyvern/webeye/scraper/scraper.py)
- [skyvern/webeye/utils/dom.py](skyvern/webeye/utils/dom.py)
- [skyvern/webeye/utils/page.py](skyvern/webeye/utils/page.py)
- [tests/unit/conftest.py](tests/unit/conftest.py)
- [tests/unit/forge/test_svg_convert_cache_resilience.py](tests/unit/forge/test_svg_convert_cache_resilience.py)
- [tests/unit/test_agent_step_characterization.py](tests/unit/test_agent_step_characterization.py)
- [tests/unit/test_auto_completion_discover_fallback.py](tests/unit/test_auto_completion_discover_fallback.py)
- [tests/unit/test_auto_completion_location.py](tests/unit/test_auto_completion_location.py)
- [tests/unit/test_cc_input_digit_drop.py](tests/unit/test_cc_input_digit_drop.py)
- [tests/unit/test_chain_click_blocked_anchor_navigation.py](tests/unit/test_chain_click_blocked_anchor_navigation.py)
- [tests/unit/test_collapse_fanout_gates.py](tests/unit/test_collapse_fanout_gates.py)
- [tests/unit/test_element_engine_selection_threading.py](tests/unit/test_element_engine_selection_threading.py)
- [tests/unit/test_fuzzy_matcher_exact_or_stem.py](tests/unit/test_fuzzy_matcher_exact_or_stem.py)
- [tests/unit/test_input_secret_readback.py](tests/unit/test_input_secret_readback.py)
- [tests/unit/test_input_text_combobox_commit.py](tests/unit/test_input_text_combobox_commit.py)
- [tests/unit/test_input_text_phone_readback.py](tests/unit/test_input_text_phone_readback.py)
- [tests/unit/test_input_text_search_bar_skip.py](tests/unit/test_input_text_search_bar_skip.py)
- [tests/unit/test_input_text_tel_card_routing.py](tests/unit/test_input_text_tel_card_routing.py)
- [tests/unit/test_multi_field_totp.py](tests/unit/test_multi_field_totp.py)
- [tests/unit/test_navigation_action_handlers.py](tests/unit/test_navigation_action_handlers.py)
- [tests/unit/test_no_available_option.py](tests/unit/test_no_available_option.py)
- [tests/unit/test_normal_select_deterministic.py](tests/unit/test_normal_select_deterministic.py)
- [tests/unit/test_scraper_engine_timeout_classification.py](tests/unit/test_scraper_engine_timeout_classification.py)
- [tests/unit/test_select_shadow_match.py](tests/unit/test_select_shadow_match.py)
- [tests/unit/test_tel_input_bare_digits.py](tests/unit/test_tel_input_bare_digits.py)
- [tests/unit/test_upload_file_wait.py](tests/unit/test_upload_file_wait.py)
- [tests/unit/test_url_validators.py](tests/unit/test_url_validators.py)
- [tests/unit_tests/test_url_validators_extended.py](tests/unit_tests/test_url_validators_extended.py)
- [tests/unit_tests/webeye/test_navigation_retry.py](tests/unit_tests/webeye/test_navigation_retry.py)

</details>



This document details the `ActionHandler` system in Skyvern, which is responsible for executing parsed browser automation actions by dispatching them to type-specific handlers. It also covers coordinate-based versus element-based interactions, download and upload mechanisms, retry policies, and integration with browser state. This layer is crucial for transforming abstract actions extracted from LLM responses into concrete browser operations.

**Scope**: Focuses on the action execution lifecycle, handler registration, internal data flows, and key methods. For action extraction and parsing, see [3.2 Action System]; for element scraping and identification, see [3.4 Web Scraping and Element Identification].

Sources: [skyvern/webeye/actions/handler.py:1-623](), [skyvern/forge/agent.py:300-470](), [skyvern/webeye/utils/dom.py:39-127]()

---

## 1. ActionHandler Architecture

The `ActionHandler` class centrally manages the dispatch and execution of all action types in the system. It uses a registry pattern, separating handling logic by `ActionType`. This allows modular extensions for new actions and differentiated lifecycle hooks.

### Handler Registries

`ActionHandler` maintains three internal registries, mapping `ActionType` enums to asynchronous handler coroutines:

| Registry Name          | Purpose                            | Registration Decorator/Method         |
|-----------------------|----------------------------------|-------------------------------------|
| `_handled_action_types` | Main execution logic for action types | `register_action_type()`              |
| `_setup_action_types`   | Optional pre-action setup steps  | `register_setup_for_action_type()`    |
| `_teardown_action_types`| Optional post-action cleanup steps | `register_teardown_for_action_type()` |

All registries hold `Callable`s that accept (`Action, Page, ScrapedPage, Task, Step`) and return an asynchronous list of `ActionResult`s [skyvern/webeye/actions/handler.py:355-373]().

### Core Execution Method

The key public entry point is the classmethod `handle_action` [skyvern/webeye/actions/handler.py:389-436](). This method encompasses:

- Validation of action element references via `check_for_invalid_web_action` [skyvern/webeye/actions/handler.py:531-573]().
- Execution of optional `setup` handlers.
- Invocation of main registered handlers for the action type.
- Execution of optional `teardown` handlers.
- Status updates on the action object based on `ActionResult` type [skyvern/webeye/actions/handler.py:598-604]().
- Download file monitoring and post-processing (if applicable) [skyvern/webeye/actions/handler.py:400-417]().
- Persisting the action in the database via `service_utils.create_action` [skyvern/webeye/actions/handler.py:612]().

### Mermaid Diagram: ActionHandler Class and Dispatch

```mermaid
graph TB
    A["ActionHandler"]
    subgraph Registries ["Registries"]
        HA["_handled_action_types <br/> ActionType → Handler"]
        SA["_setup_action_types <br/> ActionType → Setup"]
        TA["_teardown_action_types <br/> ActionType → Teardown"]
    end
    A --> HA
    A --> SA
    A --> TA

    subgraph Execution ["Execution"]
        HA --> ClickHandler["handle_click_action()"]
        HA --> InputHandler["handle_input_text_action()"]
        HA --> SelectHandler["handle_select_option_action()"]
        HA --> UploadHandler["handle_upload_file_action()"]
        HA --> DownloadHandler["handle_download_file_action()"]
        HA --> CheckboxHandler["handle_checkbox_action()"]
        SA --> SetupHandlers["SetupHandlers"]
        TA --> TeardownHandlers["TeardownHandlers"]
    end

    Execution --> ActionResult["ActionResult Types"]
```

Sources: [skyvern/webeye/actions/handler.py:349-387]()

---

## 2. Handler Registration and Dispatch Flow

### Registration API

Handlers are registered statically, typically at module load, using these classmethods:

```python
@classmethod
def register_action_type(cls, action_type: ActionType, handler: Callable) -> None

@classmethod
def register_setup_for_action_type(cls, action_type: ActionType, setup_handler: Callable) -> None

@classmethod
def register_teardown_for_action_type(cls, action_type: ActionType, teardown_handler: Callable) -> None
```

Sources: [skyvern/webeye/actions/handler.py:355-373]()

### Dispatch Lifecycle Overview

When called from an agent to execute an action, the flow is:

1. **Validation**: `check_for_invalid_web_action()` validates action references, returning immediate failure if elements are missing [skyvern/webeye/actions/handler.py:531-573]().
2. **Pre-Setup Handler**: If a setup handler is registered for the action type, it runs before the main handler [skyvern/webeye/actions/handler.py:579-583]().
3. **Main Handler**: Core logic to execute the action on an element or coordinates [skyvern/webeye/actions/handler.py:586-590]().
4. **Teardown Handler**: Optional cleanup after main execution [skyvern/webeye/actions/handler.py:592-596]().
5. **Update Action Status**: Based on the last result type (`ActionSuccess`, `ActionFailure`, or `ActionAbort`) [skyvern/webeye/actions/handler.py:598-604]().
6. **Download Monitoring**: For download actions, it waits asynchronously for the download to complete via `check_downloading_files_and_wait_for_download_to_complete` [skyvern/webeye/actions/handler.py:406]().
7. **Persist Action**: Calls database persistence through the service layer [skyvern/webeye/actions/handler.py:612]().

### Mermaid Diagram: Sequence of Action Handling

```mermaid
sequenceDiagram
    participant Agent as "ForgeAgent"
    participant Handler as "ActionHandler"
    participant Validator as "check_for_invalid_web_action()"
    participant Setup as "Setup Handler"
    participant Main as "Main Handler"
    participant Teardown as "Teardown Handler"
    participant DB as "Database (service_utils)"

    Agent->>Handler: handle_action(action, page, scraped_page, task, step)

    Handler->>Validator: Validate action element presence
    alt "Invalid element"
        Validator-->>Handler: ActionFailure(MissingElement)
        Handler-->>Agent: Return failure
    end

    alt "Setup handler exists"
        Handler->>Setup: Run setup handler
        Setup-->>Handler: Setup results
    end
    
    Handler->>Main: Run main handler
    Main-->>Handler: Main results

    alt "Teardown handler exists"
        Handler->>Teardown: Run teardown handler
        Teardown-->>Handler: Teardown results
    end

    Handler->>Handler: Update action status
    alt "Download action"
        Handler->>Handler: Wait for download files
    end

    Handler->>DB: create_action(action)
    DB-->>Handler: persisted action

    Handler-->>Agent: list[ActionResult]
```

Sources: [skyvern/webeye/actions/handler.py:389-620]()

---

## 3. Coordinate vs Element Interaction

Skyvern supports two primary interaction modes for click actions in `handle_click_action` [skyvern/webeye/actions/handler.py:660]().

### 3.1 Coordinate Interaction

- If the `ClickAction` specifies pixel coordinates (`x`, `y`), the handler attempts to locate an element at that point using `evaluate_in_main_world` with a JS snippet [skyvern/webeye/actions/handler.py:674-681]().
- If the element at the point has a unique `SKYVERN_ID_ATTR`, it tries to resolve it as a `SkyvernElement` [skyvern/webeye/actions/handler.py:683-690]().
- If no navigation or unique element can be found, the handler performs a direct mouse click at the coordinate using `page.mouse.click(x, y)` [skyvern/webeye/actions/handler.py:726]().

### 3.2 Element Interaction

- Actions referencing `element_id` interact with `SkyvernElement` abstractions [skyvern/webeye/actions/handler.py:733]().
- `SkyvernElement` wraps Playwright `Locator`s and provides methods like `scroll_into_view` and `click` with built-in retry logic [skyvern/webeye/utils/dom.py:169-250]().
- Before interaction, `SkyvernElement` performs visibility and disabled-state checks [skyvern/webeye/utils/dom.py:200-210]().

### Mermaid Diagram: Click Action Branch for Coordinates vs Element

```mermaid
flowchart TD
    Start["handle_click_action()"] --> CheckCoords{"Coordinates (x,y) provided?"}
    
    CheckCoords -->|Yes| FindElementAtPoint["Find element at (x,y) via JS"]
    FindElementAtPoint --> HasUniqueId{"Element has unique SKYVERN_ID_ATTR?"}
    HasUniqueId -->|Yes| TryNavigateHref["If href, navigate"]
    TryNavigateHref --> NavSuccess{"Navigation succeeded?"}
    NavSuccess -->|Yes| ReturnSuccess1["Return ActionSuccess"]
    NavSuccess -->|No| RawClick["Raw mouse.click(x,y)"]
    HasUniqueId -->|No| RawClick
    
    RawClick --> ReturnSuccess2["Return ActionSuccess"]
    
    CheckCoords -->|No| FindElementById["Get SkyvernElement by element_id"]
    FindElementById --> ValidateElement["Check if disabled or hidden"]
    ValidateElement -->|Disabled| ReturnFailure["Return action failure"]
    ValidateElement -->|Enabled| ScrollIntoView["Scroll element into view"]
    ScrollIntoView --> ContinueWithClick["Perform Click"]
```

Sources: [skyvern/webeye/actions/handler.py:660-730](), [skyvern/webeye/utils/dom.py:93-150]()

---

## 4. Type-Specific Handlers Overview

### 4.1 Click Handler - `handle_click_action`
Supports element and coordinate clicks, multi-clicks (double/triple), and handles special cases like dropdown triggers or file upload inputs [skyvern/webeye/actions/handler.py:660-785]().

### 4.2 Input Text Handler - `handle_input_text_action`
Validates that the target is a text-compatible element (e.g., `<input>`, `<textarea>`) and handles auto-completion widgets via `handle_auto_completion` [skyvern/webeye/actions/handler.py:1380-1490]().

### 4.3 Select Option Handler - `handle_select_option_action`
Dispatches to `normal_select` for native `<select>` elements using Playwright's `select_option` API, or `custom_select` for non-native dropdowns which requires incremental scraping [skyvern/webeye/actions/handler.py:1740-1850]().

### 4.4 Upload File Handler - `handle_upload_file_action`
Downloads the target file to a temporary directory using `fetch_file_bytes` and then sets the file on the input element via `element.set_input_files()` [skyvern/webeye/actions/handler.py:2246-2355]().

Sources: [skyvern/webeye/actions/handler.py:660-2355]()

---

## 5. Retry Mechanisms and Error Handling

### 5.1 Exception Handling Policy
The `ActionHandler` catches `SkyvernException` and `LLMProviderError` during execution [skyvern/webeye/actions/handler.py:586-596](). Specific errors like `InteractWithDisabledElement` or `MissingElement` result in `ActionFailure` results.

### 5.2 Retry Strategy
Action retries are orchestrated at the `ForgeAgent` level [skyvern/forge/agent.py:607-622](). If a step fails, the agent checks `max_retries` from settings or organization configuration before terminating the task with `ReachMaxRetriesError` [skyvern/forge/agent.py:1165-1172]().

### 5.3 Action Status Updates
After execution, the `Action` object's status is updated to `completed`, `skipped` (on `ActionAbort`), or `failed` [skyvern/webeye/actions/handler.py:598-604]().

Sources: [skyvern/webeye/actions/handler.py:575-612](), [skyvern/forge/agent.py:607-622]()

---

## 6. Integration with Browser State and Element Resolution

### 6.1 SkyvernElement Abstraction
`SkyvernElement` in `skyvern/webeye/utils/dom.py` provides high-level interaction methods that handle common browser automation pitfalls:
- `click()`: Implements retry logic for driver errors and handles detachment [skyvern/webeye/utils/dom.py:349-436]().
- `fill()`: Checks for text-input compatibility and handles `FailedToClearInputField` [skyvern/webeye/utils/dom.py:557-610]().

### 6.2 DomUtils for Locators
`resolve_locator` resolves a Playwright `Locator` by walking through iframe hierarchies based on the `frame` property of an element [skyvern/webeye/utils/dom.py:111-166]().

### 6.3 Wait Configuration
Timing is controlled via `get_wait_time` and `get_or_create_wait_config`, which allow for dynamic delays between actions based on task context [skyvern/experimentation/wait_utils.py:30-85]().

Sources: [skyvern/webeye/utils/dom.py:39-166](), [skyvern/experimentation/wait_utils.py:30-85]()

---

## 7. Download Handling and Retry

### 7.1 Download Tracking Workflow
For actions triggering downloads:
1. The system resolves a run-specific download ID [skyvern/webeye/actions/handler.py:402]().
2. It waits for the download to finish via `check_downloading_files_and_wait_for_download_to_complete` [skyvern/webeye/actions/handler.py:406]().
3. It handles renaming of files that arrive with a `.crdownload` or similar suffix [skyvern/forge/sdk/api/files.py:86]().

### 7.2 Downstream Artifact and ActionResult
Completed downloads are converted into `ActionResult` artifacts and recorded in the database, allowing the workflow to access the file path in subsequent steps [skyvern/webeye/actions/handler.py:412-417]().

Sources: [skyvern/webeye/actions/handler.py:400-506](), [skyvern/forge/sdk/api/files.py:80-100]()

---

## 8. Mini-Agent Patterns in Handlers

### 8.1 Auto-Completion Input Handler
`handle_auto_completion` manages complex inputs by typing characters, waiting for incremental DOM changes, and using an LLM to select the correct suggestion from the resulting list [skyvern/webeye/actions/handler.py:1500-1650]().

### 8.2 Custom Dropdown Selection
`custom_select` handles non-native dropdowns by clicking the anchor element, performing an incremental scrape to find the menu, and using `_select_deterministic_custom_option` or LLM-based selection to interact with the correct option [skyvern/webeye/actions/handler.py:1920-2050]().

Sources: [skyvern/webeye/actions/handler.py:1500-2050]()

---

## 9. Summary: Data Flow from Natural Language to Action Execution

### Diagram 1: From Natural Language Action to Parsing to Handler Dispatch

```mermaid
graph LR
  UserNL["User/Learned Natural Language Action"]
  LLMResponse["LLM Extraction <br/>(ForgeAgent._extract_actions_v1)"]
  ParsedActions["List[Action (Click, InputText, etc)]"]
  
  ActionHandler["ActionHandler.handle_action()"]
  Handlers["Type-Specific Handlers"]
  PlaywrightAPI["Playwright Browser API"]
  
  UserNL --> LLMResponse --> ParsedActions
  ParsedActions --> ActionHandler
  ActionHandler --> Handlers
  Handlers --> PlaywrightAPI
```

### Diagram 2: ActionHandler Class Internal Registries and Flow

```mermaid
graph TB
  ActionHandlerClass["class ActionHandler"]
  Registries["_handled_action_types<br/>_setup_action_types<br/>_teardown_action_types"]
  Dispatch["handle_action() calls _handle_action()"]
  SetupHandler["Setup Handler (optional)"]
  MainHandler["Main Handler"]
  TeardownHandler["Teardown Handler (optional)"]
  DBPersist["service_utils.create_action()"]
  
  ActionHandlerClass --> Registries
  Dispatch --> SetupHandler
  Dispatch --> MainHandler
  Dispatch --> TeardownHandler
  Dispatch --> DBPersist
```

Sources: [skyvern/webeye/actions/handler.py:349-620](), [skyvern/forge/agent.py:300-470]()

---

# Page: Web Scraping and Element Identification

# Web Scraping and Element Identification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skyvern/exceptions.py](skyvern/exceptions.py)
- [skyvern/forge/agent.py](skyvern/forge/agent.py)
- [skyvern/forge/agent_functions.py](skyvern/forge/agent_functions.py)
- [skyvern/forge/prompts/skyvern/check-phone-number-format.j2](skyvern/forge/prompts/skyvern/check-phone-number-format.j2)
- [skyvern/forge/sdk/cache/extraction_cache.py](skyvern/forge/sdk/cache/extraction_cache.py)
- [skyvern/forge/sdk/routes/streaming/client_disconnect.py](skyvern/forge/sdk/routes/streaming/client_disconnect.py)
- [skyvern/forge/sdk/routes/streaming/screencast.py](skyvern/forge/sdk/routes/streaming/screencast.py)
- [skyvern/forge/sdk/routes/streaming/screenshot.py](skyvern/forge/sdk/routes/streaming/screenshot.py)
- [skyvern/utils/prompt_engine.py](skyvern/utils/prompt_engine.py)
- [skyvern/webeye/actions/handler.py](skyvern/webeye/actions/handler.py)
- [skyvern/webeye/browser_engine.py](skyvern/webeye/browser_engine.py)
- [skyvern/webeye/driver_connection.py](skyvern/webeye/driver_connection.py)
- [skyvern/webeye/scraper/domUtils.js](skyvern/webeye/scraper/domUtils.js)
- [skyvern/webeye/scraper/scraped_page.py](skyvern/webeye/scraper/scraped_page.py)
- [skyvern/webeye/scraper/scraper.py](skyvern/webeye/scraper/scraper.py)
- [skyvern/webeye/utils/dom.py](skyvern/webeye/utils/dom.py)
- [skyvern/webeye/utils/page.py](skyvern/webeye/utils/page.py)
- [tests/unit/forge/sdk/routes/streaming/test_screenshot_stream_disconnect.py](tests/unit/forge/sdk/routes/streaming/test_screenshot_stream_disconnect.py)
- [tests/unit/test_browser_context_factory_marker.py](tests/unit/test_browser_context_factory_marker.py)
- [tests/unit/test_browser_engine.py](tests/unit/test_browser_engine.py)
- [tests/unit/test_driver_connection.py](tests/unit/test_driver_connection.py)
- [tests/unit/test_extract_information_previous_info_cap.py](tests/unit/test_extract_information_previous_info_cap.py)
- [tests/unit/test_extract_information_retry_bypass.py](tests/unit/test_extract_information_retry_bypass.py)
- [tests/unit/test_extract_information_text_optout.py](tests/unit/test_extract_information_text_optout.py)
- [tests/unit/test_extraction_cache.py](tests/unit/test_extraction_cache.py)
- [tests/unit/test_load_prompt_with_elements_ceiling.py](tests/unit/test_load_prompt_with_elements_ceiling.py)
- [tests/unit_tests/test_streaming_screencast.py](tests/unit_tests/test_streaming_screencast.py)

</details>



## Purpose and Scope

This document describes Skyvern's web scraping and element identification system, which analyzes web pages to build structured representations of interactive elements that can be consumed by LLMs and executed by the action system. The scraping pipeline combines JavaScript-based DOM traversal with Python orchestration to extract element metadata, handle complex page structures (iframes, shadow DOM), convert visual elements (SVG, CSS shapes) to text descriptions, and produce indexed element trees.

For information about how scraped elements are used in action execution, see [Action Handler and Execution](). For LLM prompt construction using scraped data, see [Prompt Engineering and Templates]().

## Scraping Pipeline Architecture

The scraping system follows a multi-stage pipeline that bridges browser-side JavaScript analysis with server-side Python processing:

```mermaid
graph TB
    subgraph "Browser Context"
        Page["Playwright Page"]
        JS["domUtils.js<br/>Injected JavaScript"]
        DOM["Browser DOM"]
    end
    
    subgraph "Python Orchestration"
        SkyvernFrame["SkyvernFrame<br/>Wrapper Class"]
        Scraper["scraper.py<br/>scrape_website()"]
        Builder["ElementTreeBuilder"]
    end
    
    subgraph "Element Processing"
        RawTree["Raw Element Tree<br/>List[dict]"]
        Cleanup["cleanup_element_tree()<br/>Custom Filters"]
        SVGConvert["SVG → Text Conversion<br/>LLM-based"]
        CSSConvert["CSS Shape → Text<br/>LLM-based"]
    end
    
    subgraph "Output Structures"
        ScrapedPage["ScrapedPage<br/>Unified Container"]
        ElementDict["id_to_element_dict<br/>Element Lookup"]
        CSSDict["id_to_css_dict<br/>Selector Mapping"]
        Screenshots["screenshots: List[bytes]"]
    end
    
    Page --> SkyvernFrame
    SkyvernFrame -->|"evaluate(JS_FUNCTION_DEFS)"| JS
    JS -->|"buildTreeFromBody()"| DOM
    DOM -->|"Element Metadata"| JS
    JS --> SkyvernFrame
    
    SkyvernFrame --> Scraper
    Scraper --> Builder
    Builder --> RawTree
    
    RawTree --> Cleanup
    Cleanup --> SVGConvert
    Cleanup --> CSSConvert
    SVGConvert --> ScrapedPage
    CSSConvert --> ScrapedPage
    
    Scraper --> Screenshots
    Screenshots --> ScrapedPage
    ScrapedPage --> ElementDict
    ScrapedPage --> CSSDict
    
    style JS fill:#f9f9f9
    style ScrapedPage fill:#f9f9f9
```

Sources: [skyvern/webeye/scraper/scraper.py:140-220](), [skyvern/webeye/scraper/scraper.py:261-371](), [skyvern/webeye/utils/page.py:216-339]()

## JavaScript DOM Analysis Engine

Skyvern injects [skyvern/webeye/scraper/domUtils.js]() into every page to perform client-side element analysis. This JavaScript code provides functions that evaluate element visibility, interactability, and structure.

### Core Visibility and Interactability Logic

The JavaScript engine determines which elements are meaningful for automation:

| Function | Purpose | Key Logic |
|----------|---------|-----------|
| `isElementVisible()` | Determines if element is visible | Checks display, visibility, bounding box size, center point position |
| `isInteractable()` | Identifies actionable elements | Evaluates tag names, ARIA roles, event handlers, pointer-events |
| `getVisibleClientRect()` | Calculates visible bounds | Crops to viewport, handles floated/absolute children, caches results |
| `expectHitTarget()` | Verifies clickability | Uses `elementsFromPoint()` to check for overlapping elements |
| `isHoverPointerElement()` | Detects hover-interactive elements | Checks computed styles and hover CSS selectors |

**Element Interactability Criteria** [skyvern/webeye/scraper/domUtils.js:805-900]():

```javascript
function isInteractable(element, hoverStylesMap) {
  if (!isElementVisible(element)) return false;
  if (isHidden(element)) return false;
  if (hasWidgetRole(element)) return true;
  
  // Check pointer-events
  const elementPointerEvent = getElementComputedStyle(element)?.pointerEvents;
  if (elementPointerEvent === "none" && !element.disabled) return false;
  
  // Check interactive tags
  const tagName = element.tagName.toLowerCase();
  if (tagName === "button" || tagName === "select" || 
      tagName === "option" || tagName === "textarea") return true;
      
  // Check event handlers
  if (element.hasAttribute("onclick") || 
      element.isContentEditable || 
      element.hasAttribute("jsaction")) return true;
      
  // ... additional checks
}
```

### Element Tree Building

The JavaScript builds hierarchical element trees with metadata:

```mermaid
graph TD
    Start["buildTreeFromBody(frame_name, frame_index)"]
    CollectElements["collectInteractableElements()"]
    BuildTree["buildElementTree()"]
    AssignIDs["assignUniqueIds()"]
    
    Start --> CollectElements
    CollectElements -->|"DFS Traversal"| DOM["Document Body"]
    DOM --> BuildTree
    BuildTree -->|"For each element"| Metadata["Build Metadata Object"]
    
    Metadata --> TagName["tagName"]
    Metadata --> Attributes["attributes"]
    Metadata --> Text["text content"]
    Metadata --> Rect["bounding rect"]
    Metadata --> Interactable["interactable flag"]
    
    TagName --> AssignIDs
    Attributes --> AssignIDs
    Text --> AssignIDs
    Rect --> AssignIDs
    Interactable --> AssignIDs
    
    AssignIDs --> Output["Element Tree + Flat List"]
```

**Element Metadata Structure** [skyvern/webeye/scraper/domUtils.js:1100-1200]():

Each element in the tree contains:
- `id`: Unique identifier (SKYVERN_ID_ATTR)
- `tagName`: HTML tag name
- `attributes`: Filtered attribute dictionary (only RESERVED_ATTRIBUTES)
- `text`: Visible text content
- `rect`: Bounding box coordinates
- `interactable`: Boolean flag
- `frame`: Parent frame identifier
- `children`: Nested child elements

Sources: [skyvern/webeye/scraper/domUtils.js:1-900](), [skyvern/webeye/utils/page.py:216-345]()

## Python Scraping Orchestration

The Python layer coordinates JavaScript execution and processes results through `scrape_website()` and related functions.

### Main Scraping Entry Points

```mermaid
graph LR
    Entry["scrape_website()"]
    Retry["Retry Logic<br/>MAX_SCRAPING_RETRIES"]
    Unsafe["scrape_web_unsafe()"]
    
    GetTree["get_interactable_element_tree()"]
    Cleanup["cleanup_element_tree()"]
    Screenshots["take_split_screenshots()"]
    
    Build["build_element_dict()"]
    
    Entry --> Retry
    Retry -->|"Try"| Unsafe
    Retry -->|"Catch + Retry"| Retry
    
    Unsafe --> GetTree
    GetTree --> Cleanup
    Unsafe --> Screenshots
    
    GetTree --> Build
    Cleanup --> Build
    Screenshots --> Build
    
    Build --> Output["ScrapedPage Object"]
```

**Function Flow** [skyvern/webeye/scraper/scraper.py:140-220]():

1. `scrape_website()` - Handles retries and exceptions
2. `scrape_web_unsafe()` - Core scraping logic
3. `get_interactable_element_tree()` - Builds element tree from all frames
4. `cleanup_element_tree()` - Applies custom filters (provided by caller)
5. `build_element_dict()` - Creates lookup dictionaries and hashes

### Element Tree Extraction

The `get_interactable_element_tree()` function orchestrates multi-frame scraping:

Sources: [skyvern/webeye/scraper/scraper.py:442-476]()

```python
async def get_interactable_element_tree(
    page: Page,
    scrape_exclude: ScrapeExcludeFunc | None = None,
) -> tuple[list[dict], list[dict]]:
    # Main frame (index 0)
    skyvern_page = await SkyvernFrame.create_instance(page)
    elements, element_tree = await skyvern_page.build_tree_from_body(
        frame_name="main.frame", frame_index=0
    )
    
    # Process all child frames
    frames = await get_all_children_frames(page)
    frames = await filter_frames(frames, scrape_exclude)
    
    for frame in frames:
        frame_index = context.frame_index_map[frame]
        elements, element_tree = await add_frame_interactable_elements(
            frame, frame_index, elements, element_tree
        )
    
    return elements, element_tree
```

**Frame Handling**: Each iframe is assigned a unique index in `context.frame_index_map` [skyvern/forge/sdk/core/skyvern_context.py:99](), and its elements are merged into the main element tree with proper parent-child relationships preserved.

## Element Identification and Indexing

After extraction, elements are indexed for efficient lookup during action execution.

### Element Dictionary Construction

[skyvern/webeye/scraper/scraper.py:117-136]()

```python
def build_element_dict(
    elements: list[dict],
) -> tuple[dict[str, str], dict[str, dict], dict[str, str], 
           dict[str, str], dict[str, list[str]]]:
    
    id_to_css_dict: dict[str, str] = {}
    id_to_element_dict: dict[str, dict] = {}
    id_to_frame_dict: dict[str, str] = {}
    id_to_element_hash: dict[str, str] = {}
    hash_to_element_ids: dict[str, list[str]] = {}
    
    for element in elements:
        element_id = element.get("id", "")
        # get_interactable_element_tree marks each interactable element with a SKYVERN_ID_ATTR attribute
        id_to_css_dict[element_id] = f"[{SKYVERN_ID_ATTR}='{element_id}']"
        id_to_element_dict[element_id] = element
        id_to_frame_dict[element_id] = element["frame"]
        
        element_hash = hash_element(element)
        id_to_element_hash[element_id] = element_hash
        hash_to_element_ids[element_hash] = \
            hash_to_element_ids.get(element_hash, []) + [element_id]
    
    return (id_to_css_dict, id_to_element_dict, id_to_frame_dict, 
            id_to_element_hash, hash_to_element_ids)
```

### Element Hashing Strategy

Elements are hashed to detect duplicates and track changes [skyvern/webeye/scraper/scraper.py:95-114]():

1. **Remove transient attributes**: `id`, `rect`, `frame_index`
2. **Sort keys**: Ensure consistent JSON serialization
3. **SHA-256 hash**: Generate deterministic hash
4. **Usage**: Compare element trees across scrapes, deduplicate elements

**ScrapedPage Container** [skyvern/webeye/scraper/scraped_page.py:189-200]() (Note: The line numbers in the original content were slightly off, `ScrapedPage` definition starts at [skyvern/webeye/scraper/scraped_page.py:189]()):

The `ScrapedPage` class encapsulates all scraping outputs:

| Field | Type | Purpose |
|-------|------|---------|
| `elements` | `list[dict]` | Flat list of all elements |
| `element_tree` | `list[dict]` | Hierarchical element structure |
| `element_tree_trimmed` | `list[dict]` | Trimmed tree (less detail for LLM) |
| `id_to_css_dict` | `dict[str, str]` | Element ID → CSS selector |
| `id_to_element_dict` | `dict[str, dict]` | Element ID → full element object |
| `id_to_frame_dict` | `dict[str, str]` | Element ID → frame identifier |
| `id_to_element_hash` | `dict[str, str]` | Element ID → content hash |
| `hash_to_element_ids` | `dict[str, list[str]]` | Hash → list of element IDs |
| `screenshots` | `list[bytes]` | Page screenshots |
| `url` | `str` | Page URL |
| `html` | `str` | Raw HTML content |
| `extracted_text` | `str` | Visible text content |

Sources: [skyvern/webeye/scraper/scraper.py:117-137](), [skyvern/webeye/scraper/scraper.py:95-115]()

## SVG and CSS Shape Conversion to Text

Visual elements like SVGs and CSS shapes are opaque to LLMs. Skyvern converts these to text descriptions using secondary LLM calls.

### SVG Conversion Pipeline

```mermaid
graph TB
    Element["SVG Element in Tree"]
    Eligibility["_check_svg_eligibility()"]
    Hash["Calculate SVG Hash"]
    Cache["Check Redis Cache"]
    
    Eligible{Eligible?}
    Cached{In Cache?}
    
    Convert["LLM Conversion<br/>svg-convert prompt"]
    Retry["Retry Loop<br/>SVG_SHAPE_CONVERTION_ATTEMPTS"]
    Store["Store in Cache"]
    
    Eligible -->|"No"| Drop["Mark as Dropped"]
    Eligible -->|"Yes"| Hash
    Hash --> Cache
    Cache --> Cached
    
    Cached -->|"Yes"| Replace["Replace SVG with<br/>alt='description'"]
    Cached -->|"No"| Convert
    
    Convert --> Retry
    Retry -->|"Success"| Store
    Retry -->|"Max Retries"| Drop
    
    Store --> Replace
    
    style Convert fill:#f9f9f9
    style Cache fill:#f9f9f9
```

**SVG Eligibility Checks** [skyvern/forge/agent_functions.py:163-207]():

Before attempting conversion, the system verifies:
- Element tag is `<svg>`
- Element is visible (not `display: none`, etc.)
- Element is in viewport
- Element is not already dropped
- Element is not blocked by another element (unless interactable)

**Conversion Process** [skyvern/forge/agent_functions.py:210-289]():

```python
async def _convert_svg_to_string(
    element: Dict,
    task: Task | None = None,
    step: Step | None = None,
) -> None:
    # Remove Skyvern metadata and hash
    svg_element = _remove_skyvern_attributes(element)
    svg_html = json_to_html(svg_element)
    svg_hash = hashlib.sha256(svg_html.encode()).hexdigest()
    svg_key = _get_svg_cache_key(svg_hash)
    
    # Check cache
    svg_shape = await app.CACHE.get(svg_key)
    
    if not svg_shape:
        # Call LLM with timeout
        svg_convert_prompt = prompt_engine.load_prompt(
            "svg-convert", svg_element=svg_html
        )
        
        async with asyncio.timeout(_LLM_CALL_TIMEOUT_SECONDS):
            json_response = await app.SVG_CSS_CONVERTER_LLM_API_HANDLER(
                prompt=svg_convert_prompt, 
                step=step, 
                prompt_name="svg-convert"
            )
        
        svg_shape = json_response.get("shape", "")
        recognized = json_response.get("recognized", False)
        
        if svg_shape and recognized:
            await app.CACHE.set(svg_key, svg_shape)
    
    # Replace SVG with text description
    element["attributes"] = {"alt": svg_shape}
    del element["children"]
```

**Cache Strategy**:
- **Key**: `skyvern:svg:{sha256_hash}` [skyvern/forge/agent_functions.py:110]()
- **Value**: Text description string or `INVALID_SHAPE`
- **TTL**: Permanent for valid shapes, 1 week for invalid
- **Dropped Tracking**: In-memory map (`context.dropped_css_svg_element_map`) [skyvern/forge/sdk/core/skyvern_context.py:100]() to avoid re-processing

### CSS Shape Conversion

Similar to SVG conversion, CSS shapes (styled divs, spans, icons) are converted via screenshot analysis [skyvern/forge/agent_functions.py:291-423]():

**Eligibility** [skyvern/forge/agent_functions.py:78-107]():
- Tag is `<a>`, `<span>`, `<i>`, or `<button>`
- No children elements
- No text content
- For `<a>`: No `href` or `target` attributes

**Process**:
1. Take screenshot of element with `locator.screenshot()`
2. Send screenshot to LLM with `css-shape-convert` prompt
3. Extract text description
4. Cache with key `skyvern:shape:{sha256_hash}` [skyvern/forge/agent_functions.py:114]()

Sources: [skyvern/forge/agent_functions.py:45-423]()

## Frame and Iframe Handling

Skyvern fully supports multi-frame pages, including nested iframes and shadow DOM.

### Frame Traversal Strategy

```mermaid
graph TD
    MainPage["Main Page<br/>Frame Index 0"]
    GetFrames["get_all_children_frames()"]
    
    Frame1["Child Frame 1"]
    Frame2["Child Frame 2"]
    Frame3["Nested Frame"]
    
    AssignIndex["Assign Frame Index<br/>context.frame_index_map"]
    
    Scrape1["Scrape Frame 1"]
    Scrape2["Scrape Frame 2"]
    Scrape3["Scrape Frame 3"]
    
    Merge["Merge into Main Element Tree"]
    
    MainPage --> GetFrames
    GetFrames --> Frame1
    GetFrames --> Frame2
    Frame2 --> Frame3
    
    Frame1 --> AssignIndex
    Frame2 --> AssignIndex
    Frame3 --> AssignIndex
    
    AssignIndex --> Scrape1
    AssignIndex --> Scrape2
    AssignIndex --> Scrape3
    
    Scrape1 --> Merge
    Scrape2 --> Merge
    Scrape3 --> Merge
```

**Frame Processing** [skyvern/webeye/scraper/scraper.py:373-396]():

```python
async def get_all_children_frames(page: Page) -> list[Frame]:
    """BFS traversal to collect all frames"""
    start_index = 0
    frames = page.main_frame.child_frames
    
    while start_index < len(frames):
        frame = frames[start_index]
        start_index += 1
        frames.extend(frame.child_frames)  # Add children to queue
    
    return frames
```

**Frame Element Integration** [skyvern/webeye/scraper/scraper.py:398-440]():

Each iframe element in the tree gets its children populated:

```python
async def add_frame_interactable_elements(
    frame: Frame,
    frame_index: int,
    elements: list[dict],
    element_tree: list[dict],
) -> tuple[list[dict], list[dict]]:
    # Get iframe element's unique_id
    frame_element = await frame.frame_element()
    unique_id = await frame_element.get_attribute("unique_id")
    
    # Build tree from iframe body
    skyvern_frame = await SkyvernFrame.create_instance(frame)
    frame_elements, frame_element_tree = await skyvern_frame.build_tree_from_body(
        frame_name=unique_id, frame_index=frame_index
    )
    
    # Merge into parent tree
    for element in elements:
        if element["id"] == unique_id:
            element["children"] = frame_element_tree
    
    elements = elements + frame_elements
    return elements, element_tree
```

### Locator Resolution Across Frames

When executing actions, elements in iframes require special locator handling [skyvern/webeye/utils/dom.py:111-167]() (Note: The line numbers in the original content were slightly off, `resolve_locator` starts at [skyvern/webeye/utils/dom.py:111]()):

```python
async def resolve_locator(
    scrape_page: ScrapedPage,
    page: Page,
    frame: str,
    css: str,
    engine_selection: BrowserEngineSelection | None = None,
) -> tuple[Locator, Page | Frame]:
    iframe_path: list[str] = []

    while frame != "main.frame":
        iframe_path.append(frame)

        frame_element = scrape_page.id_to_element_dict.get(frame)
        if frame_element is None:
            raise MissingElement(element_id=frame)

        parent_frame = frame_element.get("frame")
        if not parent_frame:
            raise SkyvernException(f"element without frame: {frame_element}")

        frame = parent_frame

    current_page: Page | FrameLocator = page
    current_frame: Page | Frame = page

    while len(iframe_path) > 0:
        child_frame = iframe_path.pop()

        frame_handler = await current_frame.query_selector(f"[{SKYVERN_ID_ATTR}='{child_frame}']")
        if frame_handler is None:
            raise NoneFrameError(frame_id=child_frame)

        try:
            content_frame = await frame_handler.content_frame()
        except Exception as exc:
            if not is_engine_error(exc, engine_selection) or not is_element_detached_error(exc):
                raise
            # The iframe node detached between query_selector and content_frame (page
            # mutation). Re-query once for a fresh handle; if it is gone or detaches
            # again, classify as a missing element instead of leaking the raw error.
            frame_handler = await current_frame.query_selector(f"[{SKYVERN_ID_ATTR}='{child_frame}']")
            if frame_handler is None:
                raise MissingElement(element_id=child_frame) from exc
            try:
                content_frame = await frame_handler.content_frame()
            except Exception as retry_exc:
                if not is_engine_error(retry_exc, engine_selection) or not is_element_detached_error(retry_exc):
                    raise
                raise MissingElement(element_id=child_frame) from retry_exc
        if content_frame is None:
            raise NoneFrameError(frame_id=child_frame)
        current_frame = content_frame

        current_page = current_page.frame_locator(f"[{SKYVERN_ID_ATTR}='{child_frame}']")

    return current_page.locator(css), current_frame
```

Sources: [skyvern/webeye/scraper/scraper.py:373-476](), [skyvern/webeye/utils/dom.py:111-167]()

## Screenshot Coordination with Element Trees

Screenshots are taken in coordination with element tree building to provide visual context for LLMs.

### Split Screenshot Strategy

Skyvern captures multiple screenshots by scrolling through the page [skyvern/webeye/utils/page.py:171-214]():

```mermaid
sequenceDiagram
    participant Agent
    participant SkyvernFrame
    participant Page
    participant JS as domUtils.js
    
    Agent->>SkyvernFrame: take_split_screenshots(draw_boxes=True)
    SkyvernFrame->>SkyvernFrame: scroll_to_top()
    
    loop Until End of Page or Max Screenshots
        SkyvernFrame->>JS: buildElements(draw_boxes=True)
        JS->>Page: Draw bounding boxes on elements
        SkyvernFrame->>Page: page.screenshot()
        Page->>SkyvernFrame: Screenshot bytes
        
        SkyvernFrame->>SkyvernFrame: scroll_to_next_page()
        SkyvernFrame->>JS: Check scroll position
    end
    
    SkyvernFrame->>JS: removeBoundingBoxes()
    SkyvernFrame->>SkyvernFrame: scroll_to_top()
    SkyvernFrame->>Agent: List of screenshots
```

**Bounding Box Drawing** [skyvern/webeye/scraper/domUtils.js:1300-1400]():

The JavaScript draws colored boxes around interactable elements:
- Red boxes for clickable elements
- Blue boxes for input fields
- Green boxes for select dropdowns
- Boxes labeled with element IDs

**Scroll Overlap Management** [skyvern/webeye/utils/page.py:412-430]():

When scrolling, the system maintains overlap between screenshots for continuity:

```python
async def scroll_to_next_page(
    self, 
    draw_boxes: bool, 
    frame: str, 
    frame_index: int, 
    need_overlap: bool = True
) -> float:
    """Scroll one viewport down with optional overlap"""
    js_script = "async ([draw_boxes, frame, frame_index, need_overlap]) => \
        await scrollToNextPage(draw_boxes, frame, frame_index, need_overlap)"
    
    scroll_y_px = await self.evaluate(
        frame=self.frame,
        expression=js_script,
        arg=[draw_boxes, frame, frame_index, need_overlap],
    )
    return scroll_y_px
```

**Screenshot Merging** [skyvern/webeye/utils/page.py:216-339]():

For full-page screenshots, individual images are merged using scroll positions to remove duplicate content:

```python
def _merge_images_by_position(
    images: list[Image.Image], 
    positions: list[int]
) -> Image.Image:
    """Merge screenshots vertically using scroll positions"""
    # Calculate total height of the merged image
    merged_height = images[0].height
    for i in range(1, len(images)):
        merged_height += positions[i] - positions[i - 1]
    
    max_width = max(img.width for img in images)
    merged_img = Image.new("RGB", (max_width, merged_height))
    
    current_y = 0
    merged_img.paste(images[0], (0, current_y))
    current_y += images[0].height
    
    for i in range(1, len(images)):
        step = positions[i] - positions[i - 1]
        overlap = images[i].height - step
        
        if overlap > 0:
            cropped = images[i].crop((0, overlap, images[i].width, images[i].height))
        else:
            cropped = images[i]
        
        merged_img.paste(cropped, (0, current_y))
        current_y += cropped.height
    
    return merged_img
```

Sources: [skyvern/webeye/utils/page.py:104-329]()

## Integration with Action Execution

The scraped element trees and identifiers are consumed by the action execution system.

### Element Lookup During Actions

When executing an action, the system looks up elements using the dictionaries built during scraping [skyvern/webeye/actions/handler.py:622-638]():

```python
def check_for_invalid_web_action(
    action: actions.Action,
    page: Page,
    scraped_page: ScrapedPage,
    task: Task,
    step: Step,
) -> list[ActionResult]:
    """Validate element exists before action execution"""
    if isinstance(action, WebAction) and \
       action.element_id not in scraped_page.id_to_element_dict:
        return [ActionFailure(
            MissingElement(element_id=action.element_id), 
            stop_execution_on_failure=False
        )]
    
    return []
```

### SkyvernElement Wrapper

The `SkyvernElement` class wraps scraped elements with convenience methods [skyvern/webeye/utils/dom.py:92-670]():

**Key Methods**:

| Method | Purpose |
|--------|---------|
| `create_from_incremental()` | Create from incremental scrape |
| `get_locator()` | Get Playwright locator |
| `get_tag_name()` | Get HTML tag |
| `get_attr()` | Get element attribute (static or dynamic) |
| `is_visible()` | Check visibility |
| `is_disabled()` | Check disabled state |
| `is_readonly()` | Check readonly state |
| `is_interactable()` | Check interactability flag |
| `scroll_into_view()` | Scroll element into viewport |
| `click()` | Perform click action |

**Dynamic vs Static Attribute Retrieval** [skyvern/webeye/utils/dom.py:410-470]():

```python
async def get_attr(
    self,
    attr_name: str,
    mode: Literal["auto", "dynamic", "static"] = "auto",
) -> str | bool | None:
    """Get attribute from element
    
    - static: From scraped element dict (fast, may be stale)
    - dynamic: Query live DOM via Playwright (slow, accurate)
    - auto: Try dynamic first, fallback to static
    """
    if mode == "static" or mode == "auto":
        value = self._attributes.get(attr_name)
        if value is not None or mode == "static":
            return value
    
    if mode == "dynamic" or mode == "auto":
        try:
            return await self.locator.get_attribute(
                attr_name, 
                timeout=settings.BROWSER_ACTION_TIMEOUT_MS
            )
        except Exception:
            LOG.debug("Failed to get dynamic attribute", attr_name=attr_name)
            return self._attributes.get(attr_name)
```

### Incremental Scraping for Dynamic Content

When actions trigger new elements (dropdowns, modals), incremental scraping captures only new elements [skyvern/webeye/scraper/scraper.py:478-552]():

**IncrementalScrapePage Class**:

```python
class IncrementalScrapePage(ElementTreeBuilder):
    def __init__(self, skyvern_frame: SkyvernFrame) -> None:
        self.id_to_element_dict: dict[str, dict] = dict()
        self.id_to_css_dict: dict[str, str] = dict()
        self.elements: list[dict] = list()
        self.element_tree: list[dict] = list()
        self.skyvern_frame = skyvern_frame
    
    async def start_listen_dom_increment(
        self, element: ElementHandle | None = None
    ) -> None:
        """Start mutation observer on DOM"""
        js_script = "async (element) => await startGlobalIncrementalObserver(element)"
        await SkyvernFrame.evaluate(
            frame=self.skyvern_frame.get_frame(), 
            expression=js_script, 
            arg=element
        )
    
    async def get_incremental_element_tree(
        self,
        cleanup_element_tree: CleanupElementTreeFunc,
    ) -> list[dict]:
        """Get only newly added elements"""
        incremental_elements, incremental_tree = \
            await self.skyvern_frame.get_incremental_element_tree(
                wait_until_finished=True
            )
        
        self.id_to_css_dict, self.id_to_element_dict, _, _, _ = \
            build_element_dict(incremental_elements)
        
        # The frame object is not directly available here, assuming it's passed or accessible
        # For example, if cleanup_element_tree needs the frame, it should be passed.
        # For now, using a placeholder 'frame' variable.
        frame = self.skyvern_frame.get_frame() 
        incremental_tree = await cleanup_element_tree(
            frame, frame.url, incremental_tree
        )
        trimmed_element_tree = trim_element_tree(incremental_tree)
        
        return trimmed_element_tree
    
    async def stop_listen_dom_increment(self) -> None:
        """Stop mutation observer"""
        js_script = "async () => await stopGlobalIncrementalObserver()"
        await SkyvernFrame.evaluate(
            frame=self.skyvern_frame.get_frame(),
            expression=js_script
        )
```

**Usage in Click Handler** [skyvern/webeye/actions/handler.py:746-799]():

```python
async def handle_click_action(...) -> list[ActionResult]:
    # Start listening for DOM changes
    incremental_scraped = IncrementalScrapePage(skyvern_frame=skyvern_frame)
    await incremental_scraped.start_listen_dom_increment(
        await skyvern_element.get_element_handler()
    )
    
    # Perform click
    results = await chain_click(task, scraped_page, page, action, skyvern_element)
    
    # Get newly added elements (e.g., dropdown options)
    if sequential_click_result := await handle_sequential_click_for_dropdown(
        action=action,
        incremental_scraped=incremental_scraped,
        # ... other args
    ):
        results.append(sequential_click_result)
    
    # Stop listening
    await incremental_scraped.stop_listen_dom_increment()
    
    return results
```

Sources: [skyvern/webeye/scraper/scraper.py:478-600](), [skyvern/webeye/actions/handler.py:657-800](), [skyvern/webeye/utils/dom.py:92-670]()

## Element Tree Formats and Conversions

Scraped element trees can be output in multiple formats for different consumers.

### ElementTreeFormat Enum

[skyvern/webeye/scraper/scraped_page.py:135-138]() (Note: The line numbers in the original content were slightly off, `ElementTreeFormat` definition starts at [skyvern/webeye/scraper/scraped_page.py:135]()):
```python
class ElementTreeFormat(StrEnum):
    JSON = "json"  # deprecate JSON format soon. please use HTML format
    HTML = "html"
```

### HTML Conversion

The `json_to_html()` function converts JSON element trees to HTML strings [skyvern/webeye/scraper/scraped_page.py:63-132]() (Note: The line numbers in the original content were slightly off, `json_to_html` starts at [skyvern/webeye/scraper/scraped_page.py:63]()):

**Conversion Logic**:
1. Open tag with attributes: `<tagName attr1="value1" attr2="value2">`
2. If has text: Insert text content
3. Recursively convert children
4. Close tag: `</tagName>`

**Attribute Filtering**:
- Only `RESERVED_ATTRIBUTES` [skyvern/webeye/scraper/scraper.py:111-141]() are included (see [skyvern/webeye/scraper/scraper.py:111-141]())
- Skyvern internal attributes (like `id`) are included/excluded based on parameter `need_skyvern_attrs` [skyvern/webeye/scraper/scraped_page.py:90-96]()

### Element Tree Trimming

To reduce token usage, element trees are trimmed by removing less important fields [skyvern/webeye/scraper/scraper.py:600-650]():

```python
def trim_element_tree(element_tree: list[dict]) -> list[dict]:
    """Remove verbose fields while keeping structure"""
    trimmed = []
    for element in element_tree:
        trimmed_element = trim_element(element)
        trimmed.append(trimmed_element)
    return trimmed

def trim_element(element: dict) -> dict:
    """Keep only essential fields"""
    trimmed = {
        "id": element.get("id"),
        "tagName": element.get("tagName"),
        "attributes": element.get("attributes", {}),
    }
    
    if "text" in element:
        trimmed["text"] = element["text"]
    
    if "children" in element:
        trimmed["children"] = [
            trim_element(child) for child in element["children"]
        ]
    
    return trimmed
```

**Fields Removed in Trimming**:
- `rect`: Bounding box coordinates
- `frame`: Frame identifier
- `interactable`: Boolean flag
- Other metadata fields

### Lean and Enriched Element Trees

Skyvern supports different element tree formats to optimize for LLM context windows and specific use cases. These are controlled by feature flags in `SkyvernContext` [skyvern/forge/sdk/core/skyvern_context.py:118-120]().

**Element Tree Formats**

| Format | Description | Purpose |
|---|---|---|
| **Interactable (Default)** | Full element tree with all interactable elements and their attributes. | Provides comprehensive information for general automation tasks. |
| **Lean** | A reduced version of the interactable tree, with long `href` and `src` attributes compressed, and URL query strings stripped. | Reduces token count for LLM prompts, especially for pages with many links or images. Controlled by `enable_lean_element_tree` and `enrich_tree_mode` flags. |
| **Enriched** | Extends the interactable tree with additional attributes relevant for validation and error detection, such as `aria-describedby`, `aria-errormessage`, `validationMessage`. | Provides more context for LLMs to understand validation states and potential errors. Controlled by `enrich_tree_mode`. |
| **Economy** | A heavily pruned tree, removing secondary elements like SVGs and other non-essential details. | Used as a fallback when prompt size exceeds `DEFAULT_MAX_TOKENS` even after lean processing. |

**`_reserved_attributes_for_context()`** [skyvern/webeye/scraper/scraper.py:158-162]() (Note: The line numbers in the original content were slightly off, `_reserved_attributes_for_context` starts at [skyvern/webeye/scraper/scraper.py:158]()):
This function dynamically determines which attributes to include based on the `enrich_tree_enabled()` flag in the current `SkyvernContext`. If enriched tree is enabled, `ENRICHED_RESERVED_ATTRIBUTES` are used; otherwise, `RESERVED_ATTRIBUTES` are used.

**`load_prompt_with_elements_tracked()`** [skyvern/utils/prompt_engine.py:76-163]() (Note: The line numbers in the original content were slightly off, `load_prompt_with_elements_tracked` starts at [skyvern/utils/prompt_engine.py:76]()):
This function is responsible for building the element tree for LLM prompts. It checks the `SkyvernContext` for `lean_compress_long_href`, `lean_compress_image_src`, and `lean_strip_url_query_strings` flags to determine if a lean element tree should be built using `build_lean_elements_tree()`. If the prompt still exceeds `DEFAULT_MAX_TOKENS`, it falls back to `build_economy_elements_tree()`.

Sources: [skyvern/webeye/scraper/scraped_page.py:189-400](), [skyvern/webeye/scraper/scraper.py:600-650](), [skyvern/forge/sdk/core/skyvern_context.py:118-120](), [skyvern/webeye/scraper/scraper.py:158-162](), [skyvern/utils/prompt_engine.py:76-163]()

---

# Page: Browser Management

# Browser Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skyvern/config.py](skyvern/config.py)
- [skyvern/constants.py](skyvern/constants.py)
- [skyvern/forge/sdk/api/llm/api_handler_factory.py](skyvern/forge/sdk/api/llm/api_handler_factory.py)
- [skyvern/forge/sdk/api/llm/config_registry.py](skyvern/forge/sdk/api/llm/config_registry.py)
- [skyvern/forge/sdk/api/llm/models.py](skyvern/forge/sdk/api/llm/models.py)
- [skyvern/forge/sdk/core/rate_limiter.py](skyvern/forge/sdk/core/rate_limiter.py)
- [skyvern/forge/sdk/routes/sdk.py](skyvern/forge/sdk/routes/sdk.py)
- [skyvern/forge/sdk/routes/streaming/client_disconnect.py](skyvern/forge/sdk/routes/streaming/client_disconnect.py)
- [skyvern/forge/sdk/routes/streaming/screencast.py](skyvern/forge/sdk/routes/streaming/screencast.py)
- [skyvern/forge/sdk/routes/streaming/screenshot.py](skyvern/forge/sdk/routes/streaming/screenshot.py)
- [skyvern/forge/sdk/services/oauth_consent.py](skyvern/forge/sdk/services/oauth_consent.py)
- [skyvern/schemas/llm.py](skyvern/schemas/llm.py)
- [skyvern/webeye/browser_artifacts.py](skyvern/webeye/browser_artifacts.py)
- [skyvern/webeye/browser_engine.py](skyvern/webeye/browser_engine.py)
- [skyvern/webeye/browser_factory.py](skyvern/webeye/browser_factory.py)
- [skyvern/webeye/browser_manager.py](skyvern/webeye/browser_manager.py)
- [skyvern/webeye/browser_state.py](skyvern/webeye/browser_state.py)
- [skyvern/webeye/cdp_download_interceptor.py](skyvern/webeye/cdp_download_interceptor.py)
- [skyvern/webeye/driver_connection.py](skyvern/webeye/driver_connection.py)
- [skyvern/webeye/real_browser_manager.py](skyvern/webeye/real_browser_manager.py)
- [skyvern/webeye/real_browser_state.py](skyvern/webeye/real_browser_state.py)
- [skyvern/webeye/skycdp/facade/page.py](skyvern/webeye/skycdp/facade/page.py)
- [tests/unit/forge/sdk/routes/streaming/test_screenshot_stream_disconnect.py](tests/unit/forge/sdk/routes/streaming/test_screenshot_stream_disconnect.py)
- [tests/unit/forge/sdk/routes/streaming/test_vnc_routed_url.py](tests/unit/forge/sdk/routes/streaming/test_vnc_routed_url.py)
- [tests/unit/forge/sdk/routes/test_routes_package.py](tests/unit/forge/sdk/routes/test_routes_package.py)
- [tests/unit/helpers.py](tests/unit/helpers.py)
- [tests/unit/test_adopted_session_blob_iframe_recovery_e2e.py](tests/unit/test_adopted_session_blob_iframe_recovery_e2e.py)
- [tests/unit/test_adopted_session_download_save.py](tests/unit/test_adopted_session_download_save.py)
- [tests/unit/test_api_handler_factory.py](tests/unit/test_api_handler_factory.py)
- [tests/unit/test_browser_context_factory_marker.py](tests/unit/test_browser_context_factory_marker.py)
- [tests/unit/test_browser_engine.py](tests/unit/test_browser_engine.py)
- [tests/unit/test_cdp_download_interceptor.py](tests/unit/test_cdp_download_interceptor.py)
- [tests/unit/test_copilot_watchdog.py](tests/unit/test_copilot_watchdog.py)
- [tests/unit/test_download_dir_rebind.py](tests/unit/test_download_dir_rebind.py)
- [tests/unit/test_download_file_action_handler.py](tests/unit/test_download_file_action_handler.py)
- [tests/unit/test_driver_connection.py](tests/unit/test_driver_connection.py)
- [tests/unit/test_hydrate_action_resilience.py](tests/unit/test_hydrate_action_resilience.py)
- [tests/unit/test_read_blob_url_bytes.py](tests/unit/test_read_blob_url_bytes.py)
- [tests/unit/test_real_browser_manager.py](tests/unit/test_real_browser_manager.py)
- [tests/unit/test_real_browser_state_reload.py](tests/unit/test_real_browser_state_reload.py)
- [tests/unit/test_remote_cdp_driver_release.py](tests/unit/test_remote_cdp_driver_release.py)
- [tests/unit/test_run_sdk_action_failures.py](tests/unit/test_run_sdk_action_failures.py)
- [tests/unit/test_workflow_run_context_eviction.py](tests/unit/test_workflow_run_context_eviction.py)
- [tests/unit_tests/test_streaming_screencast.py](tests/unit_tests/test_streaming_screencast.py)

</details>





## Purpose and Scope

This document details the browser management subsystem of Skyvern, which is responsible for:

- Creating and configuring browser contexts using the `BrowserContextFactory`.
- Managing the lifecycle of browsers and context reuse.
- Supporting session sharing between workflows and tasks.
- Handling persistent browser sessions across multiple runs.
- Collecting browser artifacts such as video recordings, HAR files, and console logs.

This page covers the technical implementation, data flow, key classes and functions, and includes diagrams bridging concept to code entities.

For usage and orchestration of browsers within workflows and scripts, see the [Core Automation Engine](#3) and [Workflow System](#5). For persistent session API usage and UI integration, see the API and frontend documentation.

---

## Architecture Overview

The browser management system is layered and modular, allowing the system to flexibly:

- Create new browser contexts for isolated or shared sessions.
- Manage browser contexts keyed by task, workflow run, or script execution.
- Interface with persistent browser sessions for long-lived stateful automation.
- Collect artifacts and support debugging.

```mermaid
graph TB
    subgraph "Consumers"
        ForgeAgent["ForgeAgent"]
        WorkflowService["WorkflowService"]
        ScriptAPI["Script API"]
    end
    
    subgraph "Browser Management Layer"
        BrowserManager["BrowserManager Protocol<br/>skyvern/webeye/browser_manager.py"]
        PersistentSessions["PersistentSessionsManager Protocol<br/>skyvern/webeye/persistent_sessions_manager.py"]
        BrowserState["BrowserState (wrapper)<br/>skyvern/webeye/browser_state.py"]
    end
    
    subgraph "Browser Context Creation"
        Factory["BrowserContextFactory<br/>skyvern/webeye/browser_factory.py"]
        Creators["Creators:<br/>_create_headless_chromium<br/>_create_headful_chromium<br/>_create_cdp_connection_browser"]
    end
    
    subgraph "Browser Configuration"
        ProxySetup["setup_proxy()"]
        DownloadListener["set_download_file_listener()"]
        ConsoleLog["set_browser_console_log()"]
        BrowserPrefs["update_chromium_browser_preferences()"]
    end
    
    subgraph "Persistent Storage & DB"
        ProfileStorage["Browser Profile Storage (app.STORAGE)"]
        SessionDB["PersistentBrowserSessionModel<br/>DB: schema and persistence"]
        UserDataDir["User Data Directory"]
    end
    
    subgraph "Playwright Integration"
        Context["BrowserContext (Playwright)"]
        Browser["Browser (Playwright)"]
        Page["Page (Playwright)"]
        CDP["Chrome DevTools Protocol"]
    end
    
    ForgeAgent --> BrowserManager
    WorkflowService --> BrowserManager
    ScriptAPI --> BrowserManager
    
    BrowserManager --> Factory
    BrowserManager --> PersistentSessions
    BrowserManager --> BrowserState
    
    PersistentSessions --> SessionDB
    PersistentSessions --> Factory
    
    Factory --> Creators
    Factory --> ProxySetup
    Factory --> DownloadListener
    Factory --> ConsoleLog
    Factory --> BrowserPrefs
    
    Creators --> Context
    Creators --> ProfileStorage
    Creators --> UserDataDir
    
    Context --> Browser
    Context --> Page
    Browser --> CDP
    
    BrowserState --> Context
```

**Key components:**

| Component                  | Role                                                                    | Location                                 |
|----------------------------|-------------------------------------------------------------------------|------------------------------------------|
| `BrowserManager`           | Protocol: Manages browser lifecycle, caching, cleanup                  | `skyvern/webeye/browser_manager.py`      |
| `BrowserContextFactory`    | Factory creating configured browser contexts                            | `skyvern/webeye/browser_factory.py`      |
| `PersistentSessionsManager`| Protocol managing persistent browser sessions (long-lived)             | `skyvern/webeye/persistent_sessions_manager.py` |
| `BrowserState`             | Abstracts a Playwright context with additional state and helpers       | `skyvern/webeye/browser_state.py`        |
| Persistent browser session models    | Persistent session metadata and DB access                     | `skyvern/forge/sdk/schemas/persistent_browser_sessions.py` |

---

## Browser Context Factory

`BrowserContextFactory` provides a flexible way to instantiate browser contexts tailored to different requirements and browser types.

### Factory Registration and Creators

The factory registers and supports three main browser types at module initialization:

- `"chromium-headless"` → `_create_headless_chromium`
- `"chromium-headful"` → `_create_headful_chromium`
- `"cdp-connect"` → `_create_cdp_connection_browser`

Each creator asynchronously returns a tuple:
`(BrowserContext, BrowserArtifacts, BrowserCleanupFunc)`

```mermaid
graph LR
    Factory["BrowserContextFactory"]
    Factory -->|register_type| HeadlessCreator["_create_headless_chromium"]
    Factory -->|register_type| HeadfulCreator["_create_headful_chromium"]
    Factory -->|register_type| CDPCreator["_create_cdp_connection_browser"]

    HeadlessCreator -.-> CreatorProtocol["BrowserContextCreator Protocol (Awaitable<Tuple>)"]
    HeadfulCreator -.-> CreatorProtocol
    CDPCreator -.-> CreatorProtocol
```

The factory method `create_browser_context()` (the main entrypoint) calls the creator based on the configured browser type in `settings.BROWSER_TYPE`.

### Browser Context Creation Sequence

```mermaid
sequenceDiagram
    participant Caller
    participant Factory
    participant Creator
    participant Storage
    participant Playwright

    Caller->>Factory: create_browser_context(playwright, params)
    Factory->>Creator: Select and invoke creator function

    alt browser_profile_id exists
        Creator->>Storage: retrieve_browser_profile(org_id, profile_id)
        Storage-->>Creator: profile_dir
    else
        Creator->>Creator: make_temp_directory("skyvern_browser_")
        Creator-->>Creator: temp_dir
    end

    Creator->>Creator: update_chromium_browser_preferences(user_data_dir, download_dir)
    Creator->>Creator: build_browser_args(proxy_location, cdp_port, etc.)
    Creator->>Playwright: launch_persistent_context(**args)
    Playwright-->>Creator: browser_context

    Creator-->>Factory: (browser_context, artifacts, cleanup_func)
    Factory->>Factory: set_browser_console_log()
    Factory->>Factory: set_download_file_listener()
    Factory-->>Caller: browser_context etc.
```

Key steps in creation include:

- Retrieve or create user data directory (profile storage or temporary directory).
- Setup download directories scoped to workflow runs or scripts.
- Update Chromium browser preferences, especially for downloads.
- Build browser launch arguments including proxy, extensions, remote debugging ports, viewport, and timezone.
- Launch a persistent Chromium context or a Playwright CDP connection-based context.
- Attach listeners for downloads, browser console logs, and optionally for popup video capture.

This design abstracts the choice of browser mode and encapsulates setup complexities behind a single interface.

**Sources:** [skyvern/webeye/browser_factory.py:287-317](), [skyvern/webeye/browser_factory.py:411-473](), [skyvern/webeye/browser_factory.py:671-686]()

---

## Browser Arguments and Configuration

The factory builds comprehensive browser launch arguments to optimize automation and compatibility:

- Launch flags disable automation detection, minimize disk cache, maximize window, and enable kiosk printing.
- Remote debugging port specified for CDP features.
- Proxy support configured via settings or proxy location parameters.
- Extensions loaded from user data and additional directories.
- Video recording and HAR capture configured by date-based directories.
- Viewport size, locale, and timezone ID configured either from proxy or inputs.

```mermaid
graph TB
    ProxyLocation["proxy_location"] --> ProxyConfig["proxy config object"]
    Settings["settings args"] --> BuildArgs["Browser launch arguments"]
    ProxyConfig --> BuildArgs
    BuildArgs --> Playwright["Playwright launch_persistent_context() / connect_over_cdp()"]
```

Notable launch arguments:

- `--disable-blink-features=AutomationControlled`
- `--disk-cache-size=1` (minimal cache)
- `--start-maximized`, `--kiosk-printing`
- `--remote-debugging-port={cdp_port}`
- `--load-extension={extension_dirs}`
- Playwright `proxy` object includes `server`, `username`, `password`.
- `record_video_dir`, `record_har_path`
- `viewport` width and height, `locale`
- `timezone_id` auto-extracted from proxy if available

This setup ensures consistent, stealthy, and user-context-aligned browsing sessions.

**Sources:** [skyvern/webeye/browser_factory.py:204-264]()

---

## Browser Manager Protocol

`BrowserManager` defines the abstraction for managing browser states keyed by tasks, workflow runs, or scripts, handling browser creation, retrieval, and cleanup:

```mermaid
classDiagram
class BrowserManager {
  <<Protocol>>
  +pages: dict[str, BrowserState]
  +get_or_create_for_task(task, browser_session_id) BrowserState
  +get_or_create_for_workflow_run(workflow_run, url, browser_session_id, browser_profile_id) BrowserState
  +get_or_create_for_script(script_id, browser_session_id) BrowserState
  +cleanup_for_task(task_id, close_browser_on_completion, browser_session_id, organization_id) BrowserState
  +cleanup_for_workflow_run(workflow_run_id, task_ids, close_browser_on_completion, browser_session_id, organization_id) BrowserCleanupResult
  +evict_page(page_id) None
  +get_for_task(task_id, workflow_run_id) BrowserState
  +get_for_workflow_run(workflow_run_id, parent_workflow_run_id) BrowserState
  +get_for_script(script_id) BrowserState
  +set_video_artifact_for_task(task, artifacts) None
  +get_video_artifacts(browser_state, task_id, workflow_id, workflow_run_id) list[VideoArtifact]
  +get_har_data(browser_state, task_id, workflow_id, workflow_run_id) bytes
  +get_browser_console_log(browser_state, task_id, workflow_id, workflow_run_id) bytes
}

class BrowserState {
  +browser_context: BrowserContext
  +page: Page
  +browser_artifacts: BrowserArtifacts
  +organization_id: str
  +task_id: str
  +workflow_run_id: str
}

class BrowserArtifacts {
  +video_artifacts: list[VideoArtifact]
  +har_path: str
  +traces_dir: str
  +browser_session_dir: str
  +browser_console_log_path: str
}

BrowserManager --> BrowserState
BrowserState --> BrowserArtifacts
```

- `pages` cache maintains current browser sessions.
- Creation methods ensure that each task, workflow run, or script has an associated browser state.
- Cleanup methods handle graceful browser state disposal and artifact finalization.
- Artifact getters provide collected video recordings, HAR files, and console logs for analysis or persistence.

This protocol allows multiple implementations and supports persistent session integration.

**Sources:** [skyvern/webeye/browser_manager.py:15-91]()

---

## Persistent Browser Sessions

Persistent sessions allow retaining browser state (cookies, storage, auth) across workflows and runs, enabling long-lived automations.

### Persistent Browser Session Model

The `PersistentBrowserSession` schema (DB model) records metadata per session:

- `persistent_browser_session_id`: unique session identifier.
- `organization_id`: tenant owning the session.
- `runnable_type` and `runnable_id`: identifies the workflow or task currently occupying the session.
- `browser_address`: CDP endpoint URL.
- `status`: lifecycle status such as `created`, `running`, `retry`, `completed`, `failed`, or `timeout`.
- `timeout_minutes`: controls session expiration duration.
- `extensions`: list of installed extensions.
- `browser_type`: browser engine in use (e.g., Chrome, Edge).
- Timestamps: `started_at`, `completed_at`, `created_at`, `modified_at`, `deleted_at`.

```mermaid
graph TB
  Start([Created]) --> Running
  Running --> Retry
  Running --> Completed([Completed])
  Running --> Failed([Failed])
  Running --> Timeout([Timeout])
```

### PersistentSessionsManager Protocol

This protocol defines operations to manage persistent browser sessions:

```mermaid
classDiagram
class PersistentSessionsManager {
  <<Protocol>>
  +watch_session_pool() None
  +begin_session(browser_session_id, runnable_type, runnable_id, organization_id) None
  +get_browser_address(session_id, organization_id) str
  +get_browser_address_if_ready(session_id, organization_id, timeout, poll_interval) str | None
  +get_session_by_runnable_id(runnable_id, organization_id) PersistentBrowserSession | None
  +get_active_sessions(organization_id) list[PersistentBrowserSession]
  +get_browser_state(session_id, organization_id) BrowserState | None
  +set_browser_state(session_id, browser_state) None
  +get_session(session_id, organization_id) PersistentBrowserSession | None
  +create_session(organization_id, proxy_location, url, runnable_id, runnable_type, timeout_minutes, extensions, browser_type, is_high_priority, browser_profile_id, wait_for_startup) PersistentBrowserSession
  +occupy_browser_session(session_id, runnable_type, runnable_id, organization_id) None
  +renew_or_close_session(session_id, organization_id) PersistentBrowserSession
  +update_status(session_id, organization_id, status) PersistentBrowserSession | None
  +release_browser_session(session_id, organization_id) None
  +close_session(organization_id, browser_session_id) None
  +close_all_sessions(organization_id) None
  +cleanup_stale_sessions() None
  +close() None
}

PersistentSessionsManager --> PersistentBrowserSession
PersistentBrowserSession --> Extensions
PersistentBrowserSession --> PersistentBrowserType
```

Functions handle session lifecycle management, occupancy, renewal, cleanup, and state persistence support.

**Sources:** [skyvern/webeye/persistent_sessions_manager.py:16-130](), [skyvern/forge/sdk/schemas/persistent_browser_sessions.py:10-68]()

---

## Browser Profiles and User Data

Browser profiles are local user data directories storing cookies, cache, extensions, auth state, and preferences to preserve session state.

### Profile Management Flow

On browser context creation, the factory retrieves browser profile data from storage using organization ID and profile ID. If the profile exists, the directory is reused; otherwise, a temporary directory is created.

```mermaid
sequenceDiagram
    Creator->>Storage: retrieve_browser_profile(org_id, profile_id)
    Storage->>FileSystem: Get profile directory
    FileSystem-->>Storage: profile_dir
    Storage-->>Creator: profile_dir
    Creator->>Creator: Use profile_dir as user_data_dir
    
    alt No profile found
      Creator->>Creator: make_temp_directory("skyvern_browser_")
    end
    
    Creator->>Creator: update_chromium_browser_preferences(user_data_dir, download_dir)
    Creator->>FileSystem: Write preferences to user_data_dir/Default/Preferences
```

The function `update_chromium_browser_preferences()` rewrites the Chromium `Preferences` JSON file to set the browser's download directory and other configuration keys.

Typical user data directory structure for Chromium preserves:

- `Preferences` file (key-value JSON blob)
- `Cookies` database
- `Local Storage`, `IndexedDB`
- Installed extensions

### Default User Data Directory Handling (CDP Mode)

For the CDP connection mode (`"cdp-connect"`), the system manages a default user data directory by copying from the platform's default Chrome user folder to a safe temporary directory, ensuring a clean isolated profile. It also auto-launches Chrome with `--remote-debugging-port=9222` if needed.

Platform Chrome user data paths:

| Platform | Path                                              |
|----------|-------------------------------------------------|
| macOS    | `~/Library/Application Support/Google/Chrome`   |
| Win32    | `%LOCALAPPDATA%\Google\Chrome\User Data`         |
| Linux    | `~/.config/google-chrome`                         |

```mermaid
graph TB
    CheckPort{"Is localhost:9222 in use?"}
    CheckChrome{"Is Chrome running with --remote-debugging-port=9222?"}
    ValidateDir{"Is default user data dir valid?"}
    RemoveDir["shutil.rmtree(tmp_dir) if invalid"]
    CopyDir["shutil.copytree(platform_default_dir, tmp_dir)"]
    LaunchChrome["Launch Chrome subprocess<br/>--remote-debugging-port=9222<br/>--user-data-dir=tmp_dir"]

    CheckPort -->|No| CheckChrome
    CheckChrome -->|No| ValidateDir
    ValidateDir -->|No| RemoveDir
    RemoveDir --> CopyDir
    CopyDir --> LaunchChrome    
```

**Sources:** [skyvern/webeye/browser_factory.py:425-456](), [skyvern/webeye/browser_factory.py:541-630]()

---

## Proxy Configuration and Timezone

The browser factory configures proxy settings for the launched browser according to:

- A list of proxy URLs in `settings.HOSTED_PROXY_POOL` (comma-separated).
- URLs are validated to only allow HTTP, HTTPS, or SOCKS5 based proxies.
- One proxy URL is randomly selected at browser context creation.
- Proxy credentials parsed from URL support username and password for Playwright auth.
- The `proxy_location` parameter may provide geo and timezone info.
- If available, timezone identifier (`timezone_id`) is set in browser launch arguments to align browser time with proxy geolocation.

```python
if proxy_location:
    if tz_info := get_tzinfo_from_proxy(proxy_location=proxy_location):
        args["timezone_id"] = tz_info.key
```

This ensures scripts running within proxy regions respect local time for websites using local-time-dependent content.

**Sources:** [skyvern/webeye/browser_factory.py:256-265](), [skyvern/webeye/browser_factory.py:319-374]()

---

## Download and Console Log Listeners

### Download Listener

To handle file downloads triggered during automation, the factory sets a download listener on each page of the browser context:

```mermaid
sequenceDiagram
    BrowserContext->>Page: page.on("download")
    Page->>DownloadHandler: wait for download.path() with timeout
    alt File has extension
      DownloadHandler->>Done: proceed
    else
      DownloadHandler->>Download: use suggested_filename extension
      alt missing extension
        DownloadHandler->>URL: parse 'filename' query param
        alt missing still
          DownloadHandler->>URL: parse path extension as fallback
        end
      end
      DownloadHandler->>FileSystem: rename file with detected extension
    end
```

- The listener waits for the download file path or times out (default 10 minutes).
- If downloaded filename lacks extension, heuristics extract from URL or fallback path.
- Renames file accordingly to ensure correct extension and later handling.

This mechanism integrates with the broader artifact management infrastructure.

**Sources:** [skyvern/webeye/browser_factory.py:67-142]()

### Console Log Capture

The system captures browser console events by attaching a listener that records logs to a uniquely named file within a dated directory.

```mermaid
graph TB
    Setup["set_browser_console_log() during browser context creation"]
    Setup --> LogFile["Create log file at {LOG_PATH}/YYYY-MM-DD/UUID.log"]
    BrowserContext -->|console event| Handler["async function to format and append log line"]
    Handler --> LogFile
```

Log lines contain:

```
<TIMESTAMP_ZULU>[<log_level>] <type> <text_or_url> lineNumber=<line_number>
```

This facility aids debugging and analysis of browser runtime console output correlated with workflow or task runs.

**Sources:** [skyvern/webeye/browser_factory.py:40-65]()

---

## CDP Connection Support

The factory supports connecting to existing Chrome instances via Chrome DevTools Protocol (CDP):

```mermaid
graph TB
    ChoiceAddress{"browser_address specified?"}
    ChoiceExePath{"CHROME_EXECUTABLE_PATH set?"}
    CheckPort{"Port 9222 in use?"}
    LaunchChrome["Launch Chrome with remote-debugging-port=9222"]
    ConnectCDP["playwright.chromium.connect_over_cdp()"]
    UseContext["Use browser.contexts[0]"]
    NewContext["Create new browser context"]

    ChoiceAddress -->|Yes| ConnectCDP
    ChoiceAddress -->|No| ChoiceExePath
    ChoiceExePath -->|Yes| CheckPort
    CheckPort -->|No| LaunchChrome --> ConnectCDP
    CheckPort -->|Yes| ConnectCDP
    ChoiceExePath -->|No| ConnectCDP

    ConnectCDP --> UseContext
    ConnectCDP --> NewContext
```

- If a `browser_address` (remote debugging URL) is provided, connect directly.
- Else, if the executable path is set, ensure Chrome is started with port 9222 or start it.
- Connect via Playwright over CDP and either reuse an existing browser context or create a new incognito context.

Download interception can be enabled by sending Chrome-specific CDP commands (`Browser.setDownloadBehavior`) when supported.

This enables leveraging external Chrome instances while maintaining full control and observability.

**Sources:** [skyvern/webeye/browser_factory.py:633-668]()

---

## Browser Artifact Collection

Skyvern collects several types of browser artifacts during runs:

| Artifact               | Format          | Directory Path Example                          |
|------------------------|-----------------|------------------------------------------------|
| Video recordings       | `.webm` files   | `{VIDEO_PATH}/YYYY-MM-DD/`                       |
| Network HAR files      | `.har` files    | `{HAR_PATH}/YYYY-MM-DD/<subdir>.har`           |
| Browser console logs   | `.log` files    | `{LOG_PATH}/YYYY-MM-DD/<uuid>.log`              |
| Playwright trace files | `.zip` files    | `{TRACES_PATH}/YYYY-MM-DD/`                      |
| Screenshots            | `.png` files    | Saved under browser context directories         |
| User Data              | Various         | User data directories used by Chromium          |

The `BrowserArtifacts` data structure tracks paths and lists of artifact files like `video_artifacts`.

Artifact collection integrates with the `BrowserManager` interface to access and finalize these artifacts asynchronously for upload or inspection.

**Sources:** [skyvern/webeye/browser_factory.py:266-280](), [skyvern/webeye/browser_manager.py:65-90]()

---

## Database Persistence of Browser Sessions

The database schema includes records supporting persistent browser sessions and task-level configurations.

### PersistentBrowserSessionModel

This entity stores metadata about persistent browser sessions including:

- Session identifiers and organizational ownership.
- Current runnable type and IDs occupying the session.
- Remote `browser_address` for CDP connection.
- Status with detailed lifecycle states (`created`, `running`, `retry`, `completed`, `failed`, `timeout`).
- Duration timeouts and extensions installed.
- Browser type enumeration.
- Timestamps for activity tracking.

### TaskModel Browser Configurations

Individual tasks may specify:

- `browser_session_id` for sharing persistent browser sessions.
- `browser_address` to attach to a remote browser instance.
- `proxy_location` to route via specific proxy endpoint.
- `extra_http_headers` for custom header injection on requests.
- `download_timeout` to control file download wait periods.

### AgentDB Async Interface

AgentDB client methods support:

- Retrieval of persistent browser session by ID.
- Task-based browser session lookups.
- Creation and updating of browser sessions.
- Status updates with cost and timeout tracking.
- Filtering active, abandoned, and historical sessions with paging support.

This persistence layer enables durable browser state management beyond single runs.

**Sources:** References to AgentDB usage in [skyvern/forge/sdk/db/agent_db.py]() and persistent schema files.

---

# Summary

The Skyvern browser management system is structured around:

- **BrowserContextFactory**: Robust factory pattern to create configured browser contexts with support for various browser types and connection modes.
- **BrowserManager**: Protocol abstracts lifecycle and caching of BrowserState instances keyed to tasks, workflows, or scripts, enabling reuse and cleanup.
- **PersistentSessionsManager**: Supports long-lived sessions for stateful automation scenarios and persistent session lifecycle management.
- **Profiles and User Data**: Supports persistent browser profiles preserving user data, cookies, extensions, and preferences.
- **Proxy and Network**: Integrated proxy configuration, credentials parsing, and timezone alignment allow realistic network routing.
- **Artifact Collection**: Comprehensive capture of videos, HAR files, console logs, Playwright traces, and screenshots provide rich diagnostics.
- **Database Schema**: PersistentBrowserSessions and TaskModel fields enable cross-stage persistence and auditability.

This system underpins the flexible and durable browser automation backbone of Skyvern, facilitating reliable browser orchestration, session sharing, and artifact collection.

---

**Sources:**  
- [skyvern/webeye/browser_manager.py:1-91]()  
- [skyvern/webeye/browser_factory.py:1-686]()  
- [skyvern/webeye/persistent_sessions_manager.py:1-130]()  
- [skyvern/webeye/real_browser_manager.py:20-160]()  
- [skyvern/forge/sdk/schemas/persistent_browser_sessions.py:10-68]()  
- [skyvern/webeye/schemas.py:22-157]()  
- [skyvern/forge/sdk/routes/browser_sessions.py:30-184]()

---

# Page: LLM Integration

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skyvern/config.py](skyvern/config.py)
- [skyvern/forge/sdk/api/llm/api_handler_factory.py](skyvern/forge/sdk/api/llm/api_handler_factory.py)
- [skyvern/forge/sdk/api/llm/config_registry.py](skyvern/forge/sdk/api/llm/config_registry.py)
- [skyvern/forge/sdk/api/llm/exceptions.py](skyvern/forge/sdk/api/llm/exceptions.py)
- [skyvern/forge/sdk/api/llm/models.py](skyvern/forge/sdk/api/llm/models.py)
- [skyvern/forge/sdk/api/llm/ui_tars_llm_caller.py](skyvern/forge/sdk/api/llm/ui_tars_llm_caller.py)
- [skyvern/forge/sdk/api/llm/ui_tars_response.py](skyvern/forge/sdk/api/llm/ui_tars_response.py)
- [skyvern/forge/sdk/api/llm/utils.py](skyvern/forge/sdk/api/llm/utils.py)
- [skyvern/forge/sdk/services/oauth_consent.py](skyvern/forge/sdk/services/oauth_consent.py)
- [skyvern/schemas/llm.py](skyvern/schemas/llm.py)
- [skyvern/webeye/cdp_download_interceptor.py](skyvern/webeye/cdp_download_interceptor.py)
- [skyvern/webeye/skycdp/facade/page.py](skyvern/webeye/skycdp/facade/page.py)
- [tests/unit/forge/sdk/routes/streaming/test_vnc_routed_url.py](tests/unit/forge/sdk/routes/streaming/test_vnc_routed_url.py)
- [tests/unit/forge/sdk/routes/test_routes_package.py](tests/unit/forge/sdk/routes/test_routes_package.py)
- [tests/unit/helpers.py](tests/unit/helpers.py)
- [tests/unit/test_api_handler_factory.py](tests/unit/test_api_handler_factory.py)
- [tests/unit/test_cdp_download_interceptor.py](tests/unit/test_cdp_download_interceptor.py)
- [tests/unit/test_hydrate_action_resilience.py](tests/unit/test_hydrate_action_resilience.py)
- [tests/unit/test_llm_output_truncation.py](tests/unit/test_llm_output_truncation.py)

</details>





## Overview

Skyvern's LLM integration provides a comprehensive, multi-provider framework for interacting with large language models in a unified and extensible manner. It abstracts provider-specific details behind common asynchronous API handlers, enabling seamless switching between different LLM providers (e.g., OpenAI, Anthropic, Azure, Bedrock, Gemini) and sophisticated routing strategies.

Key system features include:

- Multi-provider support with a centralized **configuration registry**.
- A **handler factory** that produces asynchronous LLM request-callable functions.
- Integration of **vision-capable models** supporting screenshots.
- Routing with **fallbacks and load balancing** via LiteLLM's router.
- Detailed **resource tracking** for cost and token usage.
- Rich **artifact persistence** for observability and debugging.

This page offers a high-level overview of Skyvern's LLM integration architecture and usage patterns. More detailed technical information is available in these child pages:

- [Configuration and Provider Registry](#4.1)
- [API Handler Factory and Request Flow](#4.2)
- [Router Architecture and Fallback Logic](#4.3)

---

## System Architecture

LLM integration is organized in layered components that separate configuration, handler creation, message processing, and provider communication.

### Component Architecture Diagram: LLM Integration Component Layers

```mermaid
graph TB
    subgraph "Application Layer"
        ForgeAgent["ForgeAgent<br/>forge/agent.py"]
        ActionHandler["ActionHandler<br/>webeye/actions/handler.py"]
        WorkflowService["WorkflowService<br/>sdk/workflow/service.py"]
        ScriptGenerator["ScriptGenerator<br/>sdk/script/generator.py"]
    end
    
    subgraph "Handler Factory"
        LLMAPIHandlerFactory["LLMAPIHandlerFactory<br/>api_handler_factory.py"]
        get_llm_api_handler["get_llm_api_handler()"]
        get_llm_api_handler_with_router["get_llm_api_handler_with_router()"]
        get_override_llm_api_handler["get_override_llm_api_handler()"]
    end
    
    subgraph "Configuration Layer"
        LLMConfigRegistry["LLMConfigRegistry<br/>config_registry.py"]
        LLMConfig["LLMConfig"]
        LLMRouterConfig["LLMRouterConfig"]
        Settings["Settings<br/>config.py"]
    end
    
    subgraph "Message Processing"
        llm_messages_builder["llm_messages_builder()<br/>utils.py:32-153"]
        parse_api_response["parse_api_response()<br/>utils.py:169-213"]
        json_repair["json_repair.loads()"]
    end
    
    subgraph "LiteLLM Layer"
        litellm_acompletion["litellm.acompletion()"]
        litellm_Router["litellm.Router"]
        litellm_completion_cost["litellm.completion_cost()"]
    end
    
    subgraph "Provider APIs"
        OpenAI["OpenAI API"]
        Anthropic["Anthropic API"]
        Azure["Azure OpenAI"]
        Vertex["Vertex AI"]
        Bedrock["AWS Bedrock"]
        Others["Other Providers"]
    end
    
    subgraph "Observability"
        ARTIFACT_MANAGER["app.ARTIFACT_MANAGER<br/>ArtifactManager"]
        DATABASE["app.DATABASE<br/>AgentDB"]
    end
    
    ForgeAgent --> LLMAPIHandlerFactory
    ActionHandler --> LLMAPIHandlerFactory
    WorkflowService --> LLMAPIHandlerFactory
    ScriptGenerator --> LLMAPIHandlerFactory
    
    LLMAPIHandlerFactory --> get_llm_api_handler
    LLMAPIHandlerFactory --> get_llm_api_handler_with_router
    LLMAPIHandlerFactory --> get_override_llm_api_handler
    
    get_llm_api_handler --> LLMConfigRegistry
    get_llm_api_handler_with_router --> LLMConfigRegistry
    
    LLMConfigRegistry --> LLMConfig
    LLMConfigRegistry --> LLMRouterConfig
    LLMConfigRegistry --> Settings
    
    get_llm_api_handler --> llm_messages_builder
    get_llm_api_handler --> parse_api_response
    get_llm_api_handler_with_router --> llm_messages_builder
    get_llm_api_handler_with_router --> parse_api_response
    
    parse_api_response --> json_repair
    
    get_llm_api_handler --> litellm_acompletion
    get_llm_api_handler_with_router --> litellm_Router
    get_llm_api_handler --> litellm_completion_cost
    get_llm_api_handler_with_router --> litellm_completion_cost
    
    litellm_acompletion --> OpenAI
    litellm_acompletion --> Anthropic
    litellm_acompletion --> Azure
    litellm_acompletion --> Vertex
    litellm_acompletion --> Bedrock
    litellm_acompletion --> Others
    
    litellm_Router --> OpenAI
    litellm_Router --> Anthropic
    litellm_Router --> Azure
    litellm_Router --> Vertex
    litellm_Router --> Bedrock
    litellm_Router --> Others
    
    get_llm_api_handler --> ARTIFACT_MANAGER
    get_llm_api_handler --> DATABASE
    get_llm_api_handler_with_router --> ARTIFACT_MANAGER
    get_llm_api_handler_with_router --> DATABASE
```

**Layer Descriptions:**

- **Application Layer:** Core components such as `ForgeAgent`, `ActionHandler`, and the workflow service consume LLM handlers to perform tasks like action generation, selection handling, and code generation.

- **Handler Factory:** Provides factory methods to generate async LLM API handlers. Supports plain single-model handlers and more complex router-based handlers with retries and failover chains.

- **Configuration Layer:** Manages LLM provider registration and configuration via `LLMConfigRegistry`, includes environment-based settings for API keys, model names, and routing parameters.

- **Message Processing:** Utilities to build messages including handling the embedding of screenshots for vision models, and robust response parsing supporting JSON repair.

- **LiteLLM Layer:** A shared abstraction providing asynchronous completion calls, router-based model selection, and cost computation.

- **Observability:** Injects artifact creation and persists token usage and cost info to the database for monitoring and auditability.

Sources: [skyvern/forge/sdk/api/llm/api_handler_factory.py:165-824](), [skyvern/forge/sdk/api/llm/config_registry.py:14-72](), [skyvern/forge/sdk/api/llm/utils.py:18-213](), [skyvern/forge/app.py:36-75]()

---

## Handler Creation and Invocation Flow

### Sequence Diagram: Handler Function Setup and Runtime Request Flow

```mermaid
sequenceDiagram
    participant App["app.py module load"]
    participant Factory["LLMAPIHandlerFactory"]
    participant Registry["LLMConfigRegistry"]
    participant Consumer["ForgeAgent / ActionHandler"]
    participant Handler["async llm_api_handler()"]
    participant LiteLLM["litellm.acompletion()"]
    participant DB["app.DATABASE"]
    
    Note over App,Registry: Setup Phase (Module Import)
    App->>Registry: register_config() calls based on ENABLE_* flags
    Registry->>Registry: Store in internal _configs dictionary
    App->>Factory: get_llm_api_handler(settings.LLM_KEY)
    Factory->>Registry: get_config(llm_key)
    Registry-->>Factory: LLMConfig or LLMRouterConfig
    Factory->>Factory: Create async handler closure with config
    Factory-->>App: Return async LLM handler function
    App->>App: Store in global constants (e.g., LLM_API_HANDLER)
    
    Note over Consumer,DB: Request Phase (Runtime)
    Consumer->>Handler: Call handler(prompt, screenshots, step)
    Handler->>Handler: Build messages via llm_messages_builder()
    Handler->>LiteLLM: Make async LLM call (acompletion)
    LiteLLM-->>Handler: Return ModelResponse
    Handler->>Handler: Extract token usage, calculate cost
    Handler->>DB: Persist metrics (update_step/update_thought)
    Handler->>Handler: Parse API response (parse_api_response)
    Handler-->>Consumer: Return parsed dict or raw response
```

**Important Notes:**

- Handler functions are created once per configured model during module import, caching configuration lookup.  
- The async handler signature matches the `LLMAPIHandler` protocol enabling consistent invocation.  
- Runtime calls manage screenshots for vision models, token extraction, request retries, and observability.

Sources: [skyvern/forge/sdk/api/llm/api_handler_factory.py:413-817](), [skyvern/forge/app.py:36-75]()

---

## Request Lifecycle

Each LLM request follows a robust lifecycle encompassing context retrieval, prompt preparation, API invocation, response parsing, token/cost accounting, and artifact logging.

### Sequence Diagram: LLM Request Execution Lifecycle

```mermaid
sequenceDiagram
    participant Consumer["ForgeAgent / ActionHandler"]
    participant Handler["async llm_api_handler()"]
    participant Context["skyvern_context.current()"]
    participant Messages["llm_messages_builder()"]
    participant LiteLLM["litellm.acompletion()"]
    participant Provider["OpenAI / Anthropic / etc"]
    participant Parser["parse_api_response()"]
    participant Artifacts["app.ARTIFACT_MANAGER"]
    participant DB["app.DATABASE"]
    
    Consumer->>Handler: Call handler(prompt, screenshots, step)
    Handler->>Context: Retrieve SkyvernContext (for caching, href_map)
    Context-->>Handler: Context object
    
    Handler->>Artifacts: Create LLM_PROMPT artifact (raw prompt + screenshots)
    Handler->>Messages: Construct messages, encoding screenshots as base64
    Messages-->>Handler: Message list for provider
    
    Handler->>Handler: Optimize parameters (thinking budget, prompt caching)
    Handler->>Artifacts: Create LLM_REQUEST artifact (final request payload)
    
    Handler->>LiteLLM: Call litellm.acompletion() or router.acompletion()
    LiteLLM->>Provider: HTTP API call
    Provider-->>LiteLLM: JSON response
    LiteLLM-->>Handler: ModelResponse
    
    Handler->>Artifacts: Create LLM_RESPONSE artifact (raw LLM output)
    Handler->>Handler: Extract usage tokens and costs
    Handler->>DB: Persist tokens and cost to step/thought
    
    Handler->>Parser: Parse JSON response robustly (json.loads + json_repair)
    Parser-->>Handler: Parsed dictionary
    
    Handler->>Artifacts: Create LLM_RESPONSE_PARSED artifact
    Handler->>Handler: Perform href replacements in response content
    Handler->>Artifacts: Create LLM_RESPONSE_RENDERED artifact
    
    Handler->>Artifacts: Bulk create all artifacts
    Handler-->>Consumer: Return processed LLM output
```

**Lifecycle Highlights:**

- Supports embedding multiple screenshots in vision-capable messages for OpenAI and Anthropic.
- Applies configurable thinking budget optimizations for supported models.
- Injects cached system prompts for caching-enabled models.
- Robust JSON parsing includes fallback strategies to fix malformed LLM outputs.
- Artifacts cover prompt, request, raw response, parsed response, and rendered output for auditability.
- Token and cost tracking integrate with the database for performance monitoring.

Sources: [skyvern/forge/sdk/api/llm/api_handler_factory.py:413-821](), [skyvern/forge/sdk/api/llm/utils.py:18-213]()

---

## Key Integration Patterns

### Global Handler Configuration

LLM handlers for various usage scenarios are globally instantiated in [skyvern/forge/app.py:36-75]():

```python
# Primary main loop handler
LLM_API_HANDLER = LLMAPIHandlerFactory.get_llm_api_handler(settings.LLM_KEY)

# Secondary handler for simpler tasks (SVG, simple selections)
SECONDARY_LLM_API_HANDLER = LLMAPIHandlerFactory.get_llm_api_handler(
    settings.SECONDARY_LLM_KEY or settings.LLM_KEY
)

# Specialized handlers for dropdown selection, single-click, extraction, and script generation
SELECT_AGENT_LLM_API_HANDLER = (
    LLMAPIHandlerFactory.get_llm_api_handler(settings.SELECT_AGENT_LLM_KEY)
    if settings.SELECT_AGENT_LLM_KEY else SECONDARY_LLM_API_HANDLER
)

SINGLE_CLICK_AGENT_LLM_API_HANDLER = (
    LLMAPIHandlerFactory.get_llm_api_handler(settings.SINGLE_CLICK_AGENT_LLM_KEY)
    if settings.SINGLE_CLICK_AGENT_LLM_KEY else SECONDARY_LLM_API_HANDLER
)

EXTRACTION_LLM_API_HANDLER = (
    LLMAPIHandlerFactory.get_llm_api_handler(settings.EXTRACTION_LLM_KEY)
    if settings.EXTRACTION_LLM_KEY else LLM_API_HANDLER
)

SCRIPT_GENERATION_LLM_API_HANDLER = (
    LLMAPIHandlerFactory.get_llm_api_handler(settings.SCRIPT_GENERATION_LLM_KEY)
    if settings.SCRIPT_GENERATION_LLM_KEY else LLM_API_HANDLER
)
```

Consumers like `ForgeAgent` and `ActionHandler` utilize these handlers for corresponding needs, enabling a multi-tier model approach to optimize latency and cost.

### Runtime Model Override

Handlers can be overridden at runtime to switch LLM models per request, preserving other configuration and experimentation flags:

```python
handler = LLMAPIHandlerFactory.get_override_llm_api_handler(
    override_llm_key="OPENAI_GPT4O_MINI",
    default=app.LLM_API_HANDLER,
)
response = await handler(prompt, screenshots, step)
```

Commonly used in workflow prompt blocks for user-selected LLM models.

### Vision Model Support

Vision-enabled LLMs handle image inputs differently based on provider:

- **OpenAI-style:** Messages include `"type": "image_url"` with base64-encoded PNG data URLs.
- **Anthropic-style:** Messages include `"type": "image"` with base64 `source` dictionaries.

Non-vision models silently discard screenshots.

Sources: [skyvern/forge/app.py:36-75](), [skyvern/forge/sdk/api/llm/api_handler_factory.py:371-383](), [skyvern/forge/sdk/api/llm/utils.py:18-91]()

---

## Router and Fallback System

### Router Configuration

When a registered LLM key corresponds to a router configuration (`LLMRouterConfig`), handlers create a `litellm.Router` instance configured with:

- Model list and metadata (tokens per minute, requests per minute)
- Redis connection info for distributed rate limiting
- Routing strategy and retry/fallback policies

Supported routing strategies include:

- `simple-shuffle`
- `least-busy`
- `usage-based-routing` (v1 & v2)
- `latency-based-routing`

Fallback chains specify primary and fallback model groups, ensuring robust failover.

Example router setup snippet:

```python
router = litellm.Router(
    model_list=[dataclasses.asdict(m) for m in llm_config.model_list],
    redis_host=llm_config.redis_host,
    redis_port=llm_config.redis_port,
    redis_password=llm_config.redis_password,
    routing_strategy=llm_config.routing_strategy,
    fallbacks=[{llm_config.main_model_group: [llm_config.fallback_model_group]}],
    num_retries=llm_config.num_retries,
    retry_after=llm_config.retry_delay_seconds,
    disable_cooldowns=llm_config.disable_cooldowns,
    allowed_fails=llm_config.allowed_fails,
    allowed_fails_policy=llm_config.allowed_fails_policy,
    cooldown_time=llm_config.cooldown_time,
    set_verbose=llm_config.set_verbose,
    enable_pre_call_checks=True,
)
```

Sources: [skyvern/forge/sdk/api/llm/api_handler_factory.py:190-214](), [skyvern/forge/sdk/api/llm/models.py:24-37]()

---

## Cost and Token Management

### Token Extraction and Cost Attribution

After receiving the model response, the system extracts:

| Token Type         | Source Attribute                                             | Supported Models                             |
|--------------------|--------------------------------------------------------------|----------------------------------------------|
| Input Tokens       | `usage.prompt_tokens`                                         | All                                          |
| Completion Tokens  | `usage.completion_tokens`                                     | All                                          |
| Reasoning Tokens   | `usage.completion_tokens_details.reasoning_tokens`            | O-series (O1, O3, O4), Gemini 2.5/3.0         |
| Cached Tokens      | `usage.prompt_tokens_details.cached_tokens` or fallback to `usage.cache_read_input_tokens` | OpenAI with caching, Vertex/Gemini             |

The system then calculates the cost using `litellm.completion_cost()` (fallbacks to 0 on errors). These metrics are written back to the database:

```python
await app.DATABASE.update_step(
    task_id=step.task_id,
    step_id=step.step_id,
    organization_id=step.organization_id,
    incremental_cost=llm_cost,
    incremental_input_tokens=prompt_tokens,
    incremental_output_tokens=completion_tokens,
    incremental_reasoning_tokens=reasoning_tokens,
    incremental_cached_tokens=cached_tokens,
)
```

For TaskV2 thoughts:

```python
await app.DATABASE.update_thought(
    thought_id=thought.observer_thought_id,
    organization_id=thought.organization_id,
    input_token_count=prompt_tokens,
    output_token_count=completion_tokens,
    thought_cost=llm_cost,
    reasoning_token_count=reasoning_tokens,
    cached_token_count=cached_tokens,
)
```

### Token Extraction and Storage Diagram

```mermaid
graph TB
    subgraph ModelResponse["ModelResponse Object"]
      usage["response.usage"]
      prompt_tokens["prompt_tokens"]
      completion_tokens["completion_tokens"]
      completion_details["completion_tokens_details"]
      prompt_details["prompt_tokens_details"]
      cache_read_tokens["cache_read_input_tokens"]
    end

    usage --> prompt_tokens
    usage --> completion_tokens
    usage --> completion_details
    usage --> prompt_details
    usage --> cache_read_tokens

    prompt_tokens --> ExtractPrompt["Extract prompt_tokens"]
    completion_tokens --> ExtractCompletion["Extract completion_tokens"]
    completion_details --> ExtractReasoning["Extract reasoning_tokens"]
    prompt_details --> ExtractCached["Extract cached_tokens"]
    cache_read_tokens --> FallbackCached["Fallback cached_tokens if zero"]

    ExtractPrompt --> DBUpdateStep["Update DB with token counts and cost"]
    ExtractCompletion --> DBUpdateStep
    ExtractReasoning --> DBUpdateStep
    ExtractCached --> DBUpdateStep
    FallbackCached --> DBUpdateStep
    
    usage --> CostCalculation["Calculate cost with litellm.completion_cost()"]
    CostCalculation --> DBUpdateStep
```

Sources: [skyvern/forge/sdk/api/llm/api_handler_factory.py:376-429]()

---

## Optimization Features

### Thinking Budget Optimization

Handlers apply constraints on reasoning token budgets to optimize cost and performance. This is configurable and adapts to the specific model:

- **Gemini models** receive exact integer `budget_tokens` parameters.
- **Anthropic models** use `reasoning_effort` flags or structured `thinking` dicts.
- Other reasoning-capable models get budget hints via `reasoning_effort="low"`.

This optimization is applied transparently during request parameter construction.

### Prompt Caching

For OpenAI-style models and Vertex AI, static system prompts can be cached and injected automatically into messages at runtime. This reduces token usage and speeds up processing by reusing known context.

Sources: [skyvern/forge/sdk/api/llm/api_handler_factory.py:54-174](), [skyvern/forge/sdk/api/llm/api_handler_factory.py:283-314]()

---

## Related Subsections

This page is a high-level overview. In-depth documentation is available in these child pages:

- **4.1 Configuration and Provider Registry**  
  Covers registration of LLM providers via `LLMConfigRegistry`, environment variable validation, and multi-provider setup including OpenAI, Anthropic, Gemini, Azure, Bedrock.

- **4.2 API Handler Factory and Request Flow**  
  Details the `LLMAPIHandlerFactory` implementations, message formatting functions, prompt and response artifact persistence, request lifecycle, screenshot inclusion, token accounting, error handling, and parsing.

- **4.3 Router Architecture and Fallback Logic**  
  Explains `litellm.Router` configuration and routing strategies, fallback chains, rate limiting, model cooldowns, usage tracking, and router monitoring.

---

# References to Code Locations

- `LLMAPIHandlerFactory` and handlers: [skyvern/forge/sdk/api/llm/api_handler_factory.py:165-824]()
- `LLMConfigRegistry`: [skyvern/forge/sdk/api/llm/config_registry.py:14-72]()
- Configuration dataclasses `LLMConfig`, `LLMRouterConfig`: [skyvern/forge/sdk/api/llm/models.py:20-37]()
- Message and response utils: [skyvern/forge/sdk/api/llm/utils.py:18-213]()
- Global handler initialization: [skyvern/forge/app.py:36-75]()
- Error definitions: [skyvern/forge/sdk/api/llm/exceptions.py:1-79]()
- Vision screenshot formatting: [skyvern/forge/sdk/api/llm/utils.py:18-91]()

---

This completes the overview of Skyvern's LLM Integration subsystem with pointers to configuration, request handling, and routing details in child pages.

---

# Page: Configuration and Provider Registry

# Configuration and Provider Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/plans/2026-08-03-sky-13291-vendor-live-view-metadata.md](docs/plans/2026-08-03-sky-13291-vendor-live-view-metadata.md)
- [skyvern/config.py](skyvern/config.py)
- [skyvern/forge/sdk/api/llm/api_handler_factory.py](skyvern/forge/sdk/api/llm/api_handler_factory.py)
- [skyvern/forge/sdk/api/llm/config_registry.py](skyvern/forge/sdk/api/llm/config_registry.py)
- [skyvern/forge/sdk/api/llm/models.py](skyvern/forge/sdk/api/llm/models.py)
- [skyvern/forge/sdk/api/llm/vertex_cache_manager.py](skyvern/forge/sdk/api/llm/vertex_cache_manager.py)
- [skyvern/forge/sdk/experimentation/llm_prompt_config.py](skyvern/forge/sdk/experimentation/llm_prompt_config.py)
- [skyvern/forge/sdk/services/oauth_consent.py](skyvern/forge/sdk/services/oauth_consent.py)
- [skyvern/schemas/llm.py](skyvern/schemas/llm.py)
- [skyvern/webeye/cdp_download_interceptor.py](skyvern/webeye/cdp_download_interceptor.py)
- [skyvern/webeye/skycdp/facade/page.py](skyvern/webeye/skycdp/facade/page.py)
- [tests/unit/forge/sdk/routes/streaming/test_vnc_routed_url.py](tests/unit/forge/sdk/routes/streaming/test_vnc_routed_url.py)
- [tests/unit/forge/sdk/routes/test_routes_package.py](tests/unit/forge/sdk/routes/test_routes_package.py)
- [tests/unit/helpers.py](tests/unit/helpers.py)
- [tests/unit/test_api_handler_factory.py](tests/unit/test_api_handler_factory.py)
- [tests/unit/test_cdp_download_interceptor.py](tests/unit/test_cdp_download_interceptor.py)
- [tests/unit/test_hydrate_action_resilience.py](tests/unit/test_hydrate_action_resilience.py)
- [tests/unit/test_llm_prompt_config.py](tests/unit/test_llm_prompt_config.py)

</details>



This document explains how Skyvern manages LLM provider configurations, registers models, and creates API handlers for multiple providers. The system uses Pydantic settings for environment-based configuration, a central registry for model definitions, and a factory pattern for handler creation.

For information about prompt construction and template rendering, see [API Handler Factory and Request Flow](). For details on response parsing and provider-specific formats, see [Router Architecture and Fallback Logic]().

---

## Purpose and Scope

The configuration and provider registry system serves three primary functions:

1.  **Environment-based configuration** - Load provider credentials and model settings from environment variables using Pydantic `BaseSettings`
2.  **Model registration** - Maintain a central registry of available LLM models with their capabilities and parameters
3.  **Handler factory** - Create callable API handlers that abstract provider-specific implementation details

This architecture enables Skyvern to support multiple LLM providers (OpenAI, Anthropic, Azure, Gemini, Azure, Bedrock, and others) with a unified interface while allowing runtime provider selection and fallback strategies.

---

## System Architecture

**Architecture Diagram: Configuration and Provider Registry**

```mermaid
graph TB
    subgraph "Configuration Layer"
        ENV[".env Files<br/>.env, .env.staging, .env.prod"]
        SETTINGS["Settings<br/>(Pydantic BaseSettings)"]
        FLAGS["Feature Flags<br/>ENABLE_OPENAI, ENABLE_ANTHROPIC, etc."]
    end
    
    subgraph "Model Definition Layer"
        LLMCONFIG["LLMConfig<br/>(frozen dataclass)"]
        ROUTERCONFIG["LLMRouterConfig<br/>(frozen dataclass)"]
        LITELLM_PARAMS["LiteLLMParams<br/>(TypedDict)"]
    end
    
    subgraph "Registry Layer"
        REGISTRY["LLMConfigRegistry<br/>_configs: dict[str, LLMRouterConfig | LLMConfig]"]
        VALIDATION["validate_config()<br/>get_missing_env_vars()"]
    end
    
    subgraph "Factory Layer"
        FACTORY["LLMAPIHandlerFactory"]
        HANDLER_REGISTRY["_custom_handlers:<br/>dict[str, LLMAPIHandler]"]
        BUDGET_SETTINGS["_thinking_budget_settings:<br/>dict[str, int]"]
    end
    
    subgraph "Provider Registration"
        OPENAI_REG["OpenAI Models<br/>if ENABLE_OPENAI"]
        ANTHROPIC_REG["Anthropic Models<br/>if ENABLE_ANTHROPIC"]
        AZURE_REG["Azure Models<br/>if ENABLE_AZURE"]
        GEMINI_REG["Gemini Models<br/>if ENABLE_GEMINI"]
        BEDROCK_REG["Bedrock Models<br/>if ENABLE_BEDROCK"]
        XAI_REG["xAI Models<br/>if ENABLE_XAI"]
    end
    
    subgraph "Handler Creation"
        GET_HANDLER["get_llm_api_handler()"]
        WITH_ROUTER["get_llm_api_handler_with_router()"]
        LITELLM_ROUTER["litellm.Router"]
        API_HANDLER["LLMAPIHandler<br/>(Callable Protocol)"]
    end
    
    ENV --> SETTINGS
    SETTINGS --> FLAGS
    FLAGS --> REGISTRY
    
    LLMCONFIG --> REGISTRY
    ROUTERCONFIG --> REGISTRY
    LITELLM_PARAMS --> LLMCONFIG
    LITELLM_PARAMS --> ROUTERCONFIG
    
    SETTINGS --> VALIDATION
    VALIDATION --> REGISTRY
    
    FLAGS --> OPENAI_REG
    FLAGS --> ANTHROPIC_REG
    FLAGS --> AZURE_REG
    FLAGS --> GEMINI_REG
    FLAGS --> BEDROCK_REG
    FLAGS --> XAI_REG
    
    OPENAI_REG --> REGISTRY
    ANTHROPIC_REG --> REGISTRY
    AZURE_REG --> REGISTRY
    GEMINI_REG --> REGISTRY
    BEDROCK_REG --> REGISTRY
    XAI_REG --> REGISTRY
    
    REGISTRY --> FACTORY
    FACTORY --> GET_HANDLER
    FACTORY --> WITH_ROUTER
    FACTORY --> HANDLER_REGISTRY
    FACTORY --> BUDGET_SETTINGS
    
    WITH_ROUTER --> LITELLM_ROUTER
    GET_HANDLER --> API_HANDLER
    WITH_ROUTER --> API_HANDLER
```

**Sources:** [skyvern/config.py:26-516](), [skyvern/forge/sdk/api/llm/config_registry.py:14-72](), [skyvern/forge/sdk/api/llm/api_handler_factory.py:51-235](), [skyvern/forge/sdk/api/llm/models.py:1-37]()

---

## Settings Management

The `Settings` class in [skyvern/config.py:26-516]() extends Pydantic's `BaseSettings` to load configuration from environment files. It defines all provider credentials, model keys, and system parameters.

**Configuration Loading Process**

```mermaid
graph LR
    subgraph "Environment Files"
        ENV_LOCAL[".env"]
        ENV_STAGING[".env.staging"]
        ENV_PROD[".env.prod"]
    end
    
    subgraph "Pydantic BaseSettings"
        SETTINGS_CLASS["Settings<br/>model_config: SettingsConfigDict"]
        ENV_FILE_RESOLUTION["env_file=(_DEFAULT_ENV_FILES)"]
    end
    
    subgraph "Configuration Categories"
        PROVIDER_FLAGS["Provider Flags<br/>ENABLE_OPENAI<br/>ENABLE_ANTHROPIC<br/>ENABLE_AZURE<br/>etc."]
        CREDENTIALS["Credentials<br/>OPENAI_API_KEY<br/>ANTHROPIC_API_KEY<br/>AZURE_API_KEY<br/>etc."]
        MODEL_KEYS["Model Keys<br/>LLM_KEY<br/>SECONDARY_LLM_KEY<br/>EXTRACTION_LLM_KEY<br/>etc."]
        LLM_PARAMS["LLM Parameters<br/>LLM_CONFIG_MAX_TOKENS<br/>LLM_CONFIG_TEMPERATURE<br/>LLM_CONFIG_TIMEOUT<br/>etc."]
    end
    
    subgraph "Singleton Instance"
        SETTINGS_INSTANCE["settings = Settings()"]
    end
    
    ENV_LOCAL --> ENV_FILE_RESOLUTION
    ENV_STAGING --> ENV_FILE_RESOLUTION
    ENV_PROD --> ENV_FILE_RESOLUTION
    
    ENV_FILE_RESOLUTION --> SETTINGS_CLASS
    
    SETTINGS_CLASS --> PROVIDER_FLAGS
    SETTINGS_CLASS --> CREDENTIALS
    SETTINGS_CLASS --> MODEL_KEYS
    SETTINGS_CLASS --> LLM_PARAMS
    
    PROVIDER_FLAGS --> SETTINGS_INSTANCE
    CREDENTIALS --> SETTINGS_INSTANCE
    MODEL_KEYS --> SETTINGS_INSTANCE
    LLM_PARAMS --> SETTINGS_INSTANCE
```

**Sources:** [skyvern/config.py:15-135]()

### Provider Feature Flags

Feature flags control which providers are registered at module import time. Each provider has a boolean flag:

| Flag | Environment Variable | Description |
|------|---------------------|-------------|
| OpenAI | `ENABLE_OPENAI` | Register OpenAI models (GPT-4, GPT-5, O-series) |
| Anthropic | `ENABLE_ANTHROPIC` | Register Anthropic Claude models |
| Azure OpenAI | `ENABLE_AZURE` | Register Azure-hosted OpenAI models |
| AWS Bedrock | `ENABLE_BEDROCK` | Register AWS Bedrock models |
| Google Gemini | `ENABLE_GEMINI` | Register Gemini models via Google AI |
| Vertex AI | `ENABLE_VERTEX_AI` | Register Gemini models via Vertex AI |
| Ollama | `ENABLE_OLLAMA` | Register locally-hosted Ollama models |
| OpenRouter | `ENABLE_OPENROUTER` | Register OpenRouter proxy models |
| xAI | `ENABLE_XAI` | Register xAI models (Grok) |

**Sources:** [skyvern/config.py:135-161]()

### Credential Management

Each provider requires specific credentials configured via environment variables:

**OpenAI Configuration**
```python
OPENAI_API_KEY: str | None = None
```

**Anthropic Configuration**
```python
ANTHROPIC_API_KEY: str | None = None
```

**Azure OpenAI Configuration**
```python
AZURE_DEPLOYMENT: str | None = None
AZURE_API_KEY: str | None = None
AZURE_API_BASE: str | None = None
AZURE_API_VERSION: str | None = None
```

**Gemini Configuration**
```python
GEMINI_API_KEY: str | None = None
GEMINI_INCLUDE_THOUGHT: bool = False
GEMINI_THINKING_BUDGET: int | None = None
```

**xAI Configuration**
```python
XAI_API_KEY: str | None = None
XAI_API_BASE: str | None = None
XAI_REASONING_EFFORT: str | None = None
```

**Sources:** [skyvern/config.py:160-313]()

### Model Selection Keys

Skyvern allows task-specific model assignment through dedicated keys:

| Key | Purpose | Default Behavior |
|-----|---------|-----------------|
| `LLM_KEY` | Primary model for action generation | Required |
| `SECONDARY_LLM_KEY` | Cheaper model for simple tasks | Falls back to `LLM_KEY` |
| `SELECT_AGENT_LLM_KEY` | Model for select element interactions | Falls back to `LLM_KEY` |
| `EXTRACTION_LLM_KEY` | Model for data extraction | Falls back to `LLM_KEY` |
| `CHECK_USER_GOAL_LLM_KEY` | Model for goal completion checks | Falls back to `LLM_KEY` |
| `SCRIPT_GENERATION_LLM_KEY` | Model for script generation | Falls back to `LLM_KEY` |

**Sources:** [skyvern/config.py:145-161]()

---

## LLM Configuration Models

The system defines two primary configuration types using frozen dataclasses for immutability and type safety.

**Configuration Model Hierarchy**

```mermaid
graph TB
    subgraph "Base Configuration"
        BASE["LLMConfigBase<br/>(frozen dataclass)"]
        BASE_FIELDS["model_name: str<br/>required_env_vars: list[str]<br/>supports_vision: bool<br/>add_assistant_prefix: bool"]
    end
    
    subgraph "Single Model Configuration"
        LLMCONFIG["LLMConfig<br/>(frozen dataclass)"]
        LLMCONFIG_FIELDS["litellm_params: LiteLLMParams | None<br/>max_tokens: int | None<br/>max_completion_tokens: int | None<br/>temperature: float | None<br/>reasoning_effort: str | None"]
    end
    
    subgraph "Router Configuration"
        ROUTERCONFIG["LLMRouterConfig<br/>(frozen dataclass)"]
        ROUTERCONFIG_FIELDS["model_list: list[LLMRouterModelConfig]<br/>main_model_group: str<br/>fallback_model_group: str | None<br/>routing_strategy: Literal[...]<br/>redis_host/port/password<br/>num_retries: int"]
    end
    
    subgraph "LiteLLM Parameters"
        LITELLM["LiteLLMParams<br/>(TypedDict, total=False)"]
        LITELLM_FIELDS["api_key: str | None<br/>api_version: str | None<br/>api_base: str | None<br/>model_info: dict[str, Any]<br/>vertex_credentials: str | None<br/>thinking: dict[str, Any] | None"]
    end
    
    BASE --> BASE_FIELDS
    BASE --> LLMCONFIG
    BASE --> ROUTERCONFIG
    
    LLMCONFIG --> LLMCONFIG_FIELDS
    ROUTERCONFIG --> ROUTERCONFIG_FIELDS
    
    LITELLM --> LITELLM_FIELDS
    LITELLM --> LLMCONFIG_FIELDS
    LITELLM --> ROUTERCONFIG_FIELDS
```

**Sources:** [skyvern/forge/sdk/api/llm/models.py:13-37]()

### LLMConfig

`LLMConfig` represents a single model configuration with all parameters needed to invoke it via LiteLLM.

**Key Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `model_name` | `str` | LiteLLM model identifier (e.g., `"gpt-4o"`, `"anthropic/claude-3-5-sonnet-latest"`) |
| `required_env_vars` | `list[str]` | Environment variables that must be set (e.g., `["OPENAI_API_KEY"]`) |
| `supports_vision` | `bool` | Whether the model accepts image inputs |
| `add_assistant_prefix` | `bool` | Whether to prefill responses with `"{"` (Anthropic-specific) |
| `litellm_params` | `LiteLLMParams \| None` | Provider-specific parameters |
| `max_completion_tokens` | `int \| None` | Maximum output tokens |
| `temperature` | `float \| None` | Sampling temperature |
| `reasoning_effort` | `str \| None` | Reasoning effort level for o-series models |

**Example Registration:**
```python
LLMConfigRegistry.register_config(
    "OPENAI_GPT4O",
    LLMConfig(
        "gpt-4o", 
        ["OPENAI_API_KEY"], 
        supports_vision=True, 
        add_assistant_prefix=False, 
        max_completion_tokens=16384
    ),
)
```

**Sources:** [skyvern/forge/sdk/api/llm/config_registry.py:86-230]()

### LLMRouterConfig

`LLMRouterConfig` defines a router-based configuration with multiple models, fallback strategies, and load balancing.

**Key Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `model_list` | `list[LLMRouterModelConfig]` | Models available in the router pool |
| `main_model_group` | `str` | Primary model group identifier |
| `fallback_model_group` | `str \| None` | Fallback model group on failure |
| `routing_strategy` | `Literal[...]` | Strategy: `"simple-shuffle"`, `"least-busy"`, `"usage-based-routing"`, etc. |
| `redis_host/port/password` | `str \| int \| None` | Redis connection for distributed routing |
| `num_retries` | `int` | Number of retry attempts |
| `retry_delay_seconds` | `int` | Delay between retries |

**Sources:** [skyvern/schemas/llm.py:100-120]()

### LiteLLMParams

`LiteLLMParams` is a `TypedDict` that wraps provider-specific parameters passed directly to LiteLLM.

**Common Parameters:**

| Parameter | Purpose | Example |
|-----------|---------|---------|
| `api_key` | Override default API key | `settings.AZURE_GPT4O_MINI_API_KEY` |
| `api_base` | Custom API endpoint | `"https://api.openrouter.ai/v1"` |
| `api_version` | Provider API version | `"2024-02-01"` |
| `model_info` | Metadata dict for LiteLLM | `{"model_name": "azure/gpt-4o-mini"}` |
| `vertex_credentials` | JSON string for Vertex AI service account | `settings.VERTEX_AI_CREDENTIALS_JSON` |
| `thinking` | Gemini thinking budget configuration | `{"budget_tokens": 5000, "type": "enabled"}` |

**Sources:** [skyvern/schemas/llm.py:13-21]()

---

## LLMConfigRegistry

The `LLMConfigRegistry` class maintains a static dictionary of registered configurations and provides validation and retrieval methods.

**Registry Class Structure**

```mermaid
graph TB
    subgraph "LLMConfigRegistry"
        CONFIGS["_configs:<br/>dict[str, LLMRouterConfig | LLMConfig]"]
        
        REGISTER["register_config()<br/>(llm_key, config)"]
        GET_CONFIG["get_config()<br/>(llm_key)"]
        VALIDATE["validate_config()<br/>(llm_key, config)"]
        IS_ROUTER["is_router_config()<br/>(llm_key)"]
        GET_NAMES["get_model_names()"]
    end
    
    subgraph "Validation Flow"
        CHECK_DUPLICATE["Check for duplicate key"]
        CHECK_ENV["get_missing_env_vars()"]
        RAISE_ERROR["Raise MissingLLMProviderEnvVarsError"]
    end
    
    subgraph "Retrieval Flow"
        KEY_EXISTS["Key in _configs?"]
        RETURN_CONFIG["Return config"]
        FALLBACK["Create fallback LLMConfig"]
        OPENROUTER_CHECK["Key starts with 'openrouter/'?"]
        OPENROUTER_CONFIG["Return OpenRouter LLMConfig"]
        GENERIC_CONFIG["Return generic LLMConfig"]
    end
    
    REGISTER --> CHECK_DUPLICATE
    CHECK_DUPLICATE --> VALIDATE
    VALIDATE --> CHECK_ENV
    CHECK_ENV --> RAISE_ERROR
    CHECK_ENV --> CONFIGS
    
    GET_CONFIG --> KEY_EXISTS
    KEY_EXISTS -->|Yes| RETURN_CONFIG
    KEY_EXISTS -->|No| FALLBACK
    FALLBACK --> OPENROUTER_CHECK
    OPENROUTER_CHECK -->|Yes| OPENROUTER_CONFIG
    OPENROUTER_CHECK -->|No| GENERIC_CONFIG
```

**Sources:** [skyvern/forge/sdk/api/llm/config_registry.py:73-84]()

### Registration Methods

**`register_config(llm_key: str, config: LLMRouterConfig | LLMConfig) -> None`**

Registers a new model configuration after validation:

1.  Checks for duplicate keys
2.  Validates required environment variables are set
3.  Stores config in `_configs` dictionary

```python
@classmethod
def register_config(cls, llm_key: str, config: LLMRouterConfig | LLMConfig) -> None:
    if llm_key in cls._configs:
        raise DuplicateLLMConfigError(llm_key)

    try:
        cls.validate_config(llm_key, config)
    except MissingLLMProviderEnvVarsError as exc:
        if settings.ENV != "local":
            raise
        cls.record_config_issue(llm_key, config.get_missing_env_vars(), str(exc))
        return

    cls._config_issues.pop(llm_key, None)
    cls._configs[llm_key] = config
```

**Sources:** [skyvern/forge/sdk/api/llm/config_registry.py:93-107]()

### Retrieval Methods

**`get_config(llm_key: str) -> LLMRouterConfig | LLMConfig`**

Retrieves a configuration with fallback behavior for unregistered keys:

1.  Returns registered config if key exists
2.  For `openrouter/*` keys, creates OpenRouter config dynamically
3.  For other keys, creates generic config using `LLM_API_KEY` environment variable

```python
@classmethod
def get_config(cls, llm_key: str) -> LLMRouterConfig | LLMConfig:
    if issue := cls.get_config_issue(llm_key):
        raise InvalidLLMConfigError(issue.detail)

    if llm_key not in cls._configs:
        # If the key is not found in registered configs, treat it as a general model
        if not llm_key:
            raise InvalidLLMConfigError(f"LLM_KEY not set for {llm_key}")

        if llm_key.startswith("openrouter/"):
            return LLMConfig(
                llm_key,
                ["OPENROUTER_API_KEY"],
                supports_vision=settings.LLM_CONFIG_SUPPORT_VISION,
                add_assistant_prefix=settings.LLM_CONFIG_ADD_ASSISTANT_PREFIX,
                max_completion_tokens=settings.LLM_CONFIG_MAX_TOKENS,
                litellm_params=LiteLLMParams(
                    api_key=settings.OPENROUTER_API_KEY,
                    api_base=settings.OPENROUTER_API_BASE,
                    api_version=None,
                    model_info={"model_name": llm_key},
                ),
            )

        return LLMConfig(
            llm_key,  # Use the LLM_KEY as the model name
            ["LLM_API_KEY"],
            supports_vision=settings.LLM_CONFIG_SUPPORT_VISION,
            add_assistant_prefix=settings.LLM_CONFIG_ADD_ASSISTANT_PREFIX,
            max_completion_tokens=settings.LLM_CONFIG_MAX_TOKENS,
        )

    return cls._configs[llm_key]
```

**Sources:** [skyvern/forge/sdk/api/llm/config_registry.py:149-181]()

### Validation

**`validate_config(llm_key: str, config: LLMRouterConfig | LLMConfig) -> None`**

Validates that all required environment variables are set:

```python
@staticmethod
def validate_config(llm_key: str, config: LLMRouterConfig | LLMConfig) -> None:
    missing_env_vars = config.get_missing_env_vars()
    if missing_env_vars:
        raise MissingLLMProviderEnvVarsError(llm_key, missing_env_vars)
```

The `get_missing_env_vars()` method is implemented in `LLMConfigBase` and checks against `Settings` environment variables.

**Sources:** [skyvern/forge/sdk/api/llm/config_registry.py:87-91]()

---

## Provider Registration

Provider registration occurs at module import time in [skyvern/forge/sdk/api/llm/config_registry.py:74-876](). Each provider block is conditionally executed based on feature flags.

**Provider Registration Flow**

```mermaid
graph TB
    subgraph "Import Time Execution"
        MODULE_IMPORT["config_registry.py imported"]
        CHECK_FLAGS["Check settings.ENABLE_* flags"]
    end
    
    subgraph "OpenAI Registration"
        OPENAI_FLAG["if settings.ENABLE_OPENAI"]
        OPENAI_MODELS["Register GPT-4, GPT-4o, GPT-5, O-series"]
    end
    
    subgraph "Anthropic Registration"
        ANTHROPIC_FLAG["if settings.ENABLE_ANTHROPIC"]
        ANTHROPIC_MODELS["Register Claude 3, Claude 3.5, Claude 3.7, Claude 4"]
    end
    
    subgraph "Azure Registration"
        AZURE_FLAG["if settings.ENABLE_AZURE"]
        AZURE_MODELS["Register Azure OpenAI deployments"]
        AZURE_GPT4O_MINI["if settings.ENABLE_AZURE_GPT4O_MINI"]
        AZURE_O3_MINI["if settings.ENABLE_AZURE_O3_MINI"]
    end
    
    subgraph "Bedrock Registration"
        BEDROCK_FLAG["if settings.ENABLE_BEDROCK"]
        BEDROCK_MODELS["Register Claude models on Bedrock"]
    end
    
    subgraph "Gemini Registration"
        GEMINI_FLAG["if settings.ENABLE_GEMINI"]
        GEMINI_MODELS["Register Gemini 1.5, 2.0, 2.5 models"]
    end

    subgraph "xAI Registration"
        XAI_FLAG["if settings.ENABLE_XAI"]
        XAI_MODELS["Register Grok models"]
    end
    
    subgraph "Registry Storage"
        REGISTRY_DICT["LLMConfigRegistry._configs<br/>populated with models"]
    end
    
    MODULE_IMPORT --> CHECK_FLAGS
    
    CHECK_FLAGS --> OPENAI_FLAG
    OPENAI_FLAG --> OPENAI_MODELS
    OPENAI_MODELS --> REGISTRY_DICT
    
    CHECK_FLAGS --> ANTHROPIC_FLAG
    ANTHROPIC_FLAG --> ANTHROPIC_MODELS
    ANTHROPIC_MODELS --> REGISTRY_DICT
    
    CHECK_FLAGS --> AZURE_FLAG
    AZURE_FLAG --> AZURE_MODELS
    AZURE_FLAG --> AZURE_GPT4O_MINI
    AZURE_FLAG --> AZURE_O3_MINI
    AZURE_MODELS --> REGISTRY_DICT
    AZURE_GPT4O_MINI --> REGISTRY_DICT
    AZURE_O3_MINI --> REGISTRY_DICT
    
    CHECK_FLAGS --> BEDROCK_FLAG
    BEDROCK_FLAG --> BEDROCK_MODELS
    BEDROCK_MODELS --> REGISTRY_DICT
    
    CHECK_FLAGS --> GEMINI_FLAG
    GEMINI_FLAG --> GEMINI_MODELS
    GEMINI_MODELS --> REGISTRY_DICT

    CHECK_FLAGS --> XAI_FLAG
    XAI_FLAG --> XAI_MODELS
    XAI_MODELS --> REGISTRY_DICT
```

**Sources:** [skyvern/forge/sdk/api/llm/config_registry.py:74-876]()

### OpenAI Provider

When `settings.ENABLE_OPENAI` is `True`, the following models are registered with their model keys, environment var requirements, and capabilities:

| LLM Key | Model Name | Max Tokens | Notes |
|---------|------------|------------|-------|
| `OPENAI_GPT5` | `gpt-5-2025-08-07` | 128000 | Requires `temperature=1` |
| `OPENAI_GPT5_MINI` | `gpt-5-mini-2025-08-07` | 128000 | Requires `temperature=1` |
| `OPENAI_GPT5_NANO` | `gpt-5-nano-2025-08-07` | 128000 | Requires `temperature=1` |
| `OPENAI_GPT4_1` | `gpt-4.1` | 32768 | Vision support |
| `OPENAI_GPT4O` | `gpt-4o` | 16384 | Vision support |
| `OPENAI_O3_MINI` | `o3-mini` | 16384 | Reasoning model, `temperature=None` |
| `OPENAI_O4_MINI` | `o4-mini` | 100000 | Reasoning model, `temperature=None` |

Models are registered with the `LLMConfigRegistry.register_config()` method.

**Example Registration:**
```python
if settings.ENABLE_OPENAI:
    LLMConfigRegistry.register_config(
        "OPENAI_GPT4O",
        LLMConfig(
            "gpt-4o",
            ["OPENAI_API_KEY"],
            supports_vision=True,
            add_assistant_prefix=False,
            max_completion_tokens=16384,
        ),
    )
```

**Sources:** [skyvern/forge/sdk/api/llm/config_registry.py:188-230]()

### Anthropic Provider

When `settings.ENABLE_ANTHROPIC` is `True`, Claude models with vision support and assistant prefix are registered:

| LLM Key | Model Name | Max Tokens | Notes |
|---------|------------|------------|-------|
| `ANTHROPIC_CLAUDE3.5_SONNET` | `anthropic/claude-3-5-sonnet-latest` | 8192 | Vision, assistant prefix |
| `ANTHROPIC_CLAUDE3.7_SONNET` | `anthropic/claude-3-7-sonnet-latest` | 64000 | Vision, assistant prefix |
| `ANTHROPIC_CLAUDE4_OPUS` | `anthropic/claude-opus-4-20250514` | 32000 | Vision, assistant prefix |
| `ANTHROPIC_CLAUDE4_SONNET` | `anthropic/claude-sonnet-4-20250514` | 64000 | Vision, assistant prefix |
| `ANTHROPIC_CLAUDE4.5_HAIKU` | `anthropic/claude-haiku-4-5-20251001` | 64000 | Vision, assistant prefix |

**Sources:** [skyvern/forge/sdk/api/llm/config_registry.py:231-338]()

### Azure OpenAI Provider

Azure OpenAI is registered if `settings.ENABLE_AZURE` is `True`, with deployments configured independently:

-   Main deployment (`AZURE_OPENAI`) requires:
    -   `AZURE_DEPLOYMENT`
    -   `AZURE_API_KEY`
    -   `AZURE_API_BASE`
    -   `AZURE_API_VERSION`
-   Additional deployments like `AZURE_OPENAI_GPT4O_MINI`, `AZURE_OPENAI_O3_MINI` with their own flags.

Each config uses `LiteLLMParams` to specify API keys, base URLs, and versions.

**Sources:** [skyvern/forge/sdk/api/llm/config_registry.py:457-711]()

### AWS Bedrock Provider

Bedrock models wrap Anthropic Claude models running on AWS Bedrock:

| LLM Key | Model Name | Required Env Vars |
|---------|------------|------------------|
| `BEDROCK_ANTHROPIC_CLAUDE3.5_SONNET` | `bedrock/anthropic.claude-3-5-sonnet-20241022-v2:0` | `AWS_REGION` |
| `BEDROCK_ANTHROPIC_CLAUDE3.7_SONNET_INFERENCE_PROFILE` | `bedrock/us.anthropic.claude-3-7-sonnet-20250219-v1:0` | `AWS_REGION` |
| `BEDROCK_ANTHROPIC_CLAUDE4_SONNET_INFERENCE_PROFILE` | `bedrock/us.anthropic.claude-sonnet-4-20250514-v1:0` | `AWS_REGION` |

**Sources:** [skyvern/forge/sdk/api/llm/config_registry.py:339-455]()

### Gemini Provider

Gemini models support thinking budgets for cost/efficiency optimization:

| LLM Key | Model Name | Max Tokens | Thinking Support |
|---------|------------|------------|------------------|
| `GEMINI_2.5_PRO` | `gemini/gemini-2.5-pro` | 65536 | Yes |
| `GEMINI_2.5_FLASH` | `gemini/gemini-2.5-flash` | 65536 | Yes |
| `GEMINI_2.5_PRO_PREVIEW` | `gemini/gemini-2.5-pro-preview-05-06` | 65536 | Yes |

**Example with Thinking Budget:**
```python
if settings.ENABLE_GEMINI:
    LLMConfigRegistry.register_config(
        "GEMINI_2.5_PRO",
        LLMConfig(
            "gemini/gemini-2.5-pro",
            ["GEMINI_API_KEY"],
            supports_vision=True,
            add_assistant_prefix=False,
            max_completion_tokens=65536,
            litellm_params=LiteLLMParams(
                thinking={
                    "budget_tokens": settings.GEMINI_THINKING_BUDGET,
                    "type": "enabled" if settings.GEMINI_INCLUDE_THOUGHT else None,
                },
            ),
        ),
    )
```

**Sources:** [skyvern/forge/sdk/api/llm/config_registry.py:755-876]()

### xAI Provider

When `settings.ENABLE_XAI` is `True`, xAI Grok models are registered. The `_register_model_cost_overrides()` function is called to ensure LiteLLM has up-to-date cost and capability information for these models.

| LLM Key | Model Name | Max Tokens | Notes |
|---------|------------|------------|-------|
| `XAI_GROK_4_5` | `xai/grok-4.5` | 128000 | Vision, supports tool choice, web search |

**Sources:** [skyvern/forge/sdk/api/llm/config_registry.py:32-71]()

---

## LLMAPIHandlerFactory

The `LLMAPIHandlerFactory` class creates callable `LLMAPIHandler` instances from registered configurations. It supports custom handlers, thinking budget optimization, and router-based fallback strategies.

**Factory Architecture**

```mermaid
graph TB
    subgraph "Factory State"
        CUSTOM_HANDLERS["_custom_handlers:<br/>dict[str, LLMAPIHandler]"]
        THINKING_BUDGETS["_thinking_budget_settings:<br/>dict[str, int] | None"]
        CACHING_SETTINGS["_prompt_caching_settings:<br/>dict[str, bool] | None"]
    end
    
    subgraph "Handler Creation Methods"
        GET_HANDLER["get_llm_api_handler(llm_key)"]
        GET_WITH_ROUTER["get_llm_api_handler_with_router(llm_key)"]
        GET_OVERRIDE["get_override_llm_api_handler(override_key, default)"]
    end
    
    subgraph "Parameter Preparation"
        GET_PARAMS["get_api_parameters(config)"]
        APPLY_BUDGET["_apply_thinking_budget_optimization()"]
        GEMINI_THINKING["_apply_gemini_thinking_optimization()"]
        ANTHROPIC_THINKING["_apply_anthropic_thinking_optimization()"]
    end
    
    subgraph "Handler Types"
        BASIC_HANDLER["Basic LLMAPIHandler<br/>(litellm.acompletion)"]
        ROUTER_HANDLER["Router-based Handler<br/>(litellm.Router)"]
        CUSTOM_HANDLER["Custom Handler<br/>(user-registered)"]
    end
    
    subgraph "Runtime Execution"
        BUILD_MESSAGES["llm_messages_builder()"]
        CALL_LITELLM["litellm.acompletion()"]
        PARSE_RESPONSE["parse_api_response()"]
    end
    
    GET_HANDLER --> CUSTOM_HANDLERS
    CUSTOM_HANDLERS -->|Found| CUSTOM_HANDLER
    CUSTOM_HANDLERS -->|Not Found| GET_PARAMS
    
    GET_WITH_ROUTER --> GET_PARAMS
    GET_OVERRIDE --> GET_HANDLER
    
    GET_PARAMS --> APPLY_BUDGET
    APPLY_BUDGET --> GEMINI_THINKING
    APPLY_BUDGET --> ANTHROPIC_THINKING
    
    GEMINI_THINKING --> BASIC_HANDLER
    ANTHROPIC_THINKING --> BASIC_HANDLER
    GET_PARAMS --> ROUTER_HANDLER
    
    BASIC_HANDLER --> BUILD_MESSAGES
    ROUTER_HANDLER --> BUILD_MESSAGES
    CUSTOM_HANDLER --> BUILD_MESSAGES
    
    BUILD_MESSAGES --> CALL_LITELLM
    CALL_LITELLM --> PARSE_RESPONSE
```

**Sources:** [skyvern/forge/sdk/api/llm/api_handler_factory.py:51-221]()

### Basic Handler Creation

**`get_llm_api_handler(llm_key: str) -> LLMAPIHandler`**

Creates a basic handler that wraps `litellm.acompletion()`:

1.  Checks for custom registered handler in `_custom_handlers`
2.  Retrieves config from `LLMConfigRegistry`
3.  Prepares parameter dict from config and settings
4.  Applies thinking budget optimization if configured
5.  Returns async callable that:
    -   Builds prompt messages via `llm_messages_builder`
    -   Applies context caching (OpenAI, Vertex AI)
    -   Calls LiteLLM (`litellm.acompletion`) with model and params
    -   Parses JSON response with `parse_api_response`

**Sources:** [skyvern/forge/sdk/api/llm/api_handler_factory.py:775-973]()

### Router-Based Handler

**`get_llm_api_handler_with_router(llm_key: str) -> LLMAPIHandler`**

Creates a handler with fallback using LiteLLM's `Router`:

-   Retrieves `LLMRouterConfig` from registry
-   Validates config type
-   Initializes `litellm.Router` with:
    -   List of registered models
    -   Redis connection details for distributed routing
    -   Routing strategy (e.g. `"simple-shuffle"`)
    -   Retry count and delay
    -   Optional fallback model groups

The handler routes requests across multiple provider instances, enabling load balancing and fallback.

**Sources:** [skyvern/forge/sdk/api/llm/api_handler_factory.py:237-262]()

### Thinking Budget Optimization

The factory dynamically optimizes the model "thinking" budget to reduce costs:

**`_apply_thinking_budget_optimization(parameters, new_budget, llm_config, prompt_name)`**

-   Detects if the model supports reasoning via `litellm.supports_reasoning()`
-   For Gemini, sets or updates `parameters["thinking"]["budget_tokens"]` with `settings.GEMINI_THINKING_BUDGET`
-   For Anthropic, modifies `parameters["reasoning_effort"]` or `parameters["thinking"]` accordingly
-   Applies low-effort reasoning settings for other models if reasoning is supported
-   Logging and debugging support included

**Sources:** [skyvern/forge/sdk/api/llm/api_handler_factory.py:76-221]()

### Parameter Preparation

**`get_api_parameters(llm_config: LLMRouterConfig | LLMConfig) -> dict[str, Any]`**

Constructs the parameter dictionary for LiteLLM invocation:

-   Sets timeout from settings
-   Sets max tokens, max completion tokens, temperature, reasoning effort from config
-   Merges provider-specific `LiteLLMParams` if present

Used internally during handler creation.

**Sources:** [skyvern/forge/sdk/api/llm/api_handler_factory.py:975-1007]()

---

## Configuration Workflow

This diagram traces the complete flow from environment variables to LLM invocation.

**End-to-End Configuration Flow**

```mermaid
sequenceDiagram
    participant ENV as .env Files
    participant Settings as Settings (BaseSettings)
    participant Registry as LLMConfigRegistry
    participant Factory as LLMAPIHandlerFactory
    participant Agent as ForgeAgent
    participant LiteLLM as litellm.acompletion()
    participant Provider as LLM Provider API
    
    Note over ENV,Settings: 1. Configuration Loading
    ENV->>Settings: Load env vars at import time
    Settings->>Settings: Instantiate settings singleton
    
    Note over Settings,Registry: 2. Provider Registration
    Settings->>Registry: Check ENABLE_* flags
    Registry->>Registry: Register configs if flags=True
    Registry->>Registry: Validate env vars for each config
    
    Note over Agent,Factory: 3. Handler Creation
    Agent->>Factory: get_llm_api_handler(llm_key)
    Factory->>Registry: get_config(llm_key)
    Registry-->>Factory: Return LLMConfig
    Factory->>Factory: get_api_parameters(config)
    Factory->>Factory: Apply thinking budget optimization
    Factory-->>Agent: Return LLMAPIHandler
    
    Note over Agent,Provider: 4. Runtime Invocation
    Agent->>Agent: Build prompt and screenshots
    Agent->>Factory: llm_api_handler(prompt, screenshots, ...)
    Factory->>Factory: llm_messages_builder()
    Factory->>Factory: Apply context caching if available
    Factory->>LiteLLM: acompletion(model, messages, **params)
    LiteLLM->>Provider: HTTP request with credentials
    Provider-->>LiteLLM: Model response
    LiteLLM-->>Factory: ModelResponse
    Factory->>Factory: parse_api_response()
    Factory-->>Agent: Parsed dict[str, Any]
```

**Sources:** [skyvern/config.py:26-516](), [skyvern/forge/sdk/api/llm/config_registry.py:14-79](), [skyvern/forge/sdk/api/llm/api_handler_factory.py:237-558]()

### Initialization Sequence

1.  **Module Import:** When `skyvern/forge/sdk/api/llm/config_registry.py` is imported, provider registration blocks execute based on feature flags.
2.  **Settings Instantiation:** The `settings` singleton instance of `Settings` is created, loading environment variables from `.env` files and system environment.
3.  **Flag Evaluation:** Each provider's `if settings.ENABLE_*` block conditionally registers available models into `LLMConfigRegistry`.
4.  **Config Validation:** Attempts to register a config validate the presence of required environment variables; missing vars raise errors.
5.  **Registry Population:** Registered LLM model configurations populate the static `_configs` dict.

**Sources:** [skyvern/config.py:26-516](), [skyvern/forge/sdk/api/llm/config_registry.py:74-876]()

### Handler Retrieval

When the system requests an LLM API handler (e.g., via `LLMAPIHandlerFactory.get_llm_api_handler("OPENAI_GPT4O")`):

1.  The factory first checks for any custom handler in `_custom_handlers`.
2.  It retrieves the LLM config from `LLMConfigRegistry`.
3.  It calls `get_api_parameters()` to build the parameter set for the request.
4.  It applies thinking budget optimization if appropriate.
5.  It returns an async callable implementing the handler that:
    -   Builds prompt messages including optional screenshots
    -   Applies any prompt caching if configured
    -   Calls LiteLLM with model name and parameters
    -   Parses the response JSON to a dict.

**Sources:** [skyvern/forge/sdk/api/llm/api_handler_factory.py:775-973]()

### Runtime Invocation

At LLM call time:

1.  The handler builds messages from the prompt and screenshots.
2.  If prompt caching is enabled and the model supports it (e.g., OpenAI, Vertex AI), a cache ID is computed and applied.
3.  The LiteLLM client is invoked asynchronously with all parameters, including API keys and endpoints.
4.  The raw model response is parsed into a usable JSON dict.
5.  Any artifacts (prompts, responses) are persisted for auditability.
6.  Token usage and costs are logged and updated globally.

**Sources:** [skyvern/forge/sdk/api/llm/api_handler_factory.py:264-558](), [skyvern/forge/sdk/api/llm/utils.py:30-101]()

---

## Common Configuration Patterns

### Multiple Azure Deployments

Organizations often deploy multiple Azure OpenAI models with different capabilities:

```bash
# Primary deployment (GPT-4o)
ENABLE_AZURE=true
AZURE_DEPLOYMENT=gpt-4o-deployment
AZURE_API_KEY=key1
AZURE_API_BASE=https://org.openai.azure.com/
AZURE_API_VERSION=2024-02-01

# Mini deployment (GPT-4o-mini for cheap tasks)
ENABLE_AZURE_GPT4O_MINI=true
AZURE_GPT4O_MINI_DEPLOYMENT=gpt-4o-mini-deployment
AZURE_GPT4O_MINI_API_KEY=key2
AZURE_GPT4O_MINI_API_BASE=https://org-mini.openai.azure.com/
AZURE_GPT4O_MINI_API_VERSION=2024-02-01

# Then select models by task
LLM_KEY=AZURE_OPENAI  # Primary model
SECONDARY_LLM_KEY=AZURE_OPENAI_GPT4O_MINI  # Cheap model for simple tasks
```

This setup uses environment flags and keys to indicate which deployments to use across tasks.

**Sources:** [skyvern/config.py:180-231](), [skyvern/forge/sdk/api/llm/config_registry.py:470-493]()

### Multi-Provider Setup

Enable multiple providers and let Skyvern route requests:

```bash
ENABLE_OPENAI=true
OPENAI_API_KEY=sk-...

ENABLE_ANTHROPIC=true
ANTHROPIC_API_KEY=sk-ant-...

ENABLE_GEMINI=true
GEMINI_API_KEY=...

# Use OpenAI as primary, Anthropic for specific tasks
LLM_KEY=OPENAI_GPT4O
EXTRACTION_LLM_KEY=ANTHROPIC_CLAUDE3.5_SONNET
CHECK_USER_GOAL_LLM_KEY=GEMINI_2.5_FLASH
```

**Sources:** [skyvern/config.py:145-161]()

### OpenRouter for Access to Many Models

OpenRouter acts as a proxy to access many third-party models:

```bash
ENABLE_OPENROUTER=true
OPENROUTER_API_KEY=sk-or-v1-...

# Then use any OpenRouter model
LLM_KEY=openrouter/mistralai/mistral-large
# or
LLM_KEY=openrouter/anthropic/claude-3.5-sonnet
# or
LLM_KEY=openrouter/google/gemini-2.5-pro
```

The registry dynamically creates `LLMConfig` for any `openrouter/*` key without explicit registration.

**Sources:** [skyvern/forge/sdk/api/llm/config_registry.py:159-171]()

### Custom Model via OpenAI-Compatible Endpoint

Configure any OpenAI-compatible API:

```bash
ENABLE_OPENAI_COMPATIBLE=true
OPENAI_COMPATIBLE_MODEL_NAME=deepseek/deepseek-r1
OPENAI_COMPATIBLE_API_KEY=...
OPENAI_COMPATIBLE_API_BASE=https://api.together.xyz/v1
OPENAI_COMPATIBLE_SUPPORTS_VISION=false

LLM_KEY=OPENAI_COMPATIBLE
```

This allows integration with non-OpenAI LLM APIs that support the OpenAI protocol.

**Sources:** [skyvern/config.py:193-203]()

---

## Summary

The configuration and provider registry system provides a flexible, extensible architecture for multi-provider LLM integration:

| Component | Responsibility |
|-----------|----------------|
| **Settings** | Load environment variables and feature flags via Pydantic |
| **LLMConfig** | Define immutable model configurations with capabilities |
| **LLMRouterConfig** | Define router-based configs with fallback strategies |
| **LLMConfigRegistry** | Store, validate, and retrieve model configurations |
| **LLMAPIHandlerFactory** | Create callable handlers with parameter optimization |

Key design patterns:
-   **Feature flags** enable/disable providers at import time
-   **Frozen dataclasses** ensure configuration immutability
-   **Static registry** provides global access to configurations
-   **Factory pattern** abstracts handler creation logic
-   **Protocol-based handlers** enable custom implementations

This architecture allows Skyvern to support 6+ LLM providers with 50+ models while maintaining a consistent invocation interface across the codebase.

**Sources:** [skyvern/config.py:26-516](), [skyvern/forge/sdk/api/llm/config_registry.py:14-876](), [skyvern/schemas/llm.py:1-120](), [skyvern/forge/sdk/api/llm/api_handler_factory.py:51-1007]()

---

# Page: API Handler Factory and Request Flow

# API Handler Factory and Request Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skyvern/config.py](skyvern/config.py)
- [skyvern/forge/sdk/api/llm/api_handler_factory.py](skyvern/forge/sdk/api/llm/api_handler_factory.py)
- [skyvern/forge/sdk/api/llm/config_registry.py](skyvern/forge/sdk/api/llm/config_registry.py)
- [skyvern/forge/sdk/api/llm/exceptions.py](skyvern/forge/sdk/api/llm/exceptions.py)
- [skyvern/forge/sdk/api/llm/models.py](skyvern/forge/sdk/api/llm/models.py)
- [skyvern/forge/sdk/api/llm/ui_tars_llm_caller.py](skyvern/forge/sdk/api/llm/ui_tars_llm_caller.py)
- [skyvern/forge/sdk/api/llm/ui_tars_response.py](skyvern/forge/sdk/api/llm/ui_tars_response.py)
- [skyvern/forge/sdk/api/llm/utils.py](skyvern/forge/sdk/api/llm/utils.py)
- [skyvern/forge/sdk/api/real_azure.py](skyvern/forge/sdk/api/real_azure.py)
- [skyvern/forge/sdk/core/aiohttp_helper.py](skyvern/forge/sdk/core/aiohttp_helper.py)
- [skyvern/forge/sdk/services/oauth_consent.py](skyvern/forge/sdk/services/oauth_consent.py)
- [skyvern/schemas/llm.py](skyvern/schemas/llm.py)
- [skyvern/webeye/cdp_download_interceptor.py](skyvern/webeye/cdp_download_interceptor.py)
- [skyvern/webeye/skycdp/facade/page.py](skyvern/webeye/skycdp/facade/page.py)
- [tests/unit/forge/sdk/routes/streaming/test_vnc_routed_url.py](tests/unit/forge/sdk/routes/streaming/test_vnc_routed_url.py)
- [tests/unit/forge/sdk/routes/test_routes_package.py](tests/unit/forge/sdk/routes/test_routes_package.py)
- [tests/unit/helpers.py](tests/unit/helpers.py)
- [tests/unit/test_aiohttp_helper.py](tests/unit/test_aiohttp_helper.py)
- [tests/unit/test_api_handler_factory.py](tests/unit/test_api_handler_factory.py)
- [tests/unit/test_azure_credential_vault_service.py](tests/unit/test_azure_credential_vault_service.py)
- [tests/unit/test_bitwarden_credential_vault_service.py](tests/unit/test_bitwarden_credential_vault_service.py)
- [tests/unit/test_cdp_download_interceptor.py](tests/unit/test_cdp_download_interceptor.py)
- [tests/unit/test_hydrate_action_resilience.py](tests/unit/test_hydrate_action_resilience.py)
- [tests/unit/test_llm_output_truncation.py](tests/unit/test_llm_output_truncation.py)
- [tests/unit/test_real_azure.py](tests/unit/test_real_azure.py)
- [tests/unit/workflow/test_http_request_block.py](tests/unit/workflow/test_http_request_block.py)

</details>



## Purpose and Scope

This document provides a comprehensive technical overview of the LLM API handler factory and the lifecycle of LLM requests within Skyvern. It focuses on the `LLMAPIHandlerFactory` in the `skyvern.forge.sdk.api.llm.api_handler_factory` module, detailing how handlers are created, how requests flow through rendering, invocation, parameter optimization, artifact persistence, and cost tracking.

It covers:

- The Factory design pattern used for handler creation
- The full request lifecycle starting from prompt rendering, message building, parameter layering, and caching strategies
- Response parsing and error handling mechanisms
- Token extraction and cost measurement
- Artifact association, batching, and persistence strategy
- Handling of speculative steps (goal verification)
- Relevant prompt configuration and experiments

For related architectural context, see the sibling wiki pages:
- [Configuration and Provider Registry](#4.1)
- [Router Architecture and Fallback Logic](#4.3)

Sources: [skyvern/forge/sdk/api/llm/api_handler_factory.py:1-1450](), [skyvern/forge/sdk/api/llm/utils.py:1-314](), [skyvern/forge/sdk/artifact/manager.py:1-170](), [skyvern/config.py:1-160]().

---

## Factory Pattern and Handler Creation

The `LLMAPIHandlerFactory` class implements a factory pattern producing async LLM API handler functions with a unified signature. This pattern allows support for multiple LLM providers, model types, and routing configurations, abstracting away provider-specific details behind a standard interface.

### Decision Flow for Handler Creation

```mermaid
graph TD
    Caller["Caller<br/>(e.g. ForgeAgent, TaskV2Service)"]
    Caller --> FactoryCall["LLMAPIHandlerFactory.get_llm_api_handler(llm_key)"]

    FactoryCall --> ConfigLookup["LLMConfigRegistry.get_config(llm_key)"]
    ConfigLookup --> InvalidConfig["Raise InvalidLLMConfigError or fallback"]
    ConfigLookup --> ValidConfig["Valid LLMConfig or LLMRouterConfig"]

    ValidConfig --> IsRouter["Is LLMRouterConfig?"]
    IsRouter -->|Yes| RouterHandlerCall["get_llm_api_handler_with_router()"]
    IsRouter -->|No| IsOpenRouter["llm_key.startswith('openrouter/')?"]
    IsOpenRouter -->|Yes| OpenRouterHandler["LLMCaller(llm_key)"]
    IsOpenRouter -->|No| SimpleHandler["llm_api_handler()"]

    RouterHandlerCall --> ReturnHandler["Return Router API Handler"]
    OpenRouterHandler --> ReturnHandler
    SimpleHandler --> ReturnHandler
    InvalidConfig --> DummyHandler["dummy_llm_api_handler() returns empty dict"]
    DummyHandler --> ReturnHandler
```

This flow emphasizes how the factory chooses the appropriate handler based on:

- Whether the configuration is a multi-model router (`LLMRouterConfig`)
- If the `llm_key` is associated with OpenRouter models requiring a special caller (`LLMCaller`)
- Otherwise a simple single-model `llm_api_handler` is created
- If invalid config is encountered, a dummy handler that returns empty dicts is returned to avoid crashes

Sources: [skyvern/forge/sdk/api/llm/api_handler_factory.py:826-843]()

### Handler Function Signature

All generated handlers implement the `LLMAPIHandler` protocol, exposing the following async signature:

```python
async def llm_api_handler(
    prompt: str,
    prompt_name: str,
    step: Step | None = None,
    task_v2: TaskV2 | None = None,
    thought: Thought | None = None,
    ai_suggestion: AISuggestion | None = None,
    screenshots: list[bytes] | None = None,
    parameters: dict[str, Any] | None = None,
    organization_id: str | None = None,
    tools: list | None = None,
    use_message_history: bool = False,
    raw_response: bool = False,
    window_dimension: Resolution | None = None,
    force_dict: bool = True,
) -> dict[str, Any] | Any
```

- `prompt`: Fully-rendered prompt string (typically from Jinja2 templates)
- `prompt_name`: Identifier for prompt type or family (e.g., "extract-actions")
- `step`, `task_v2`, `thought`, `ai_suggestion`: Optional domain entities to associate LLM calls and artifacts with
- `screenshots`: List of raw image bytes to include as visual context
- `parameters`: Optional LLM request parameters overrides (e.g., temperature, max tokens)
- `organization_id`: Organization context for artifact scoping and permissions
- `tools`, `use_message_history`, `raw_response`: Rarely used options, mostly for advanced LLM call customization
- `window_dimension`: Resolution target for screenshot resizing and token budget
- `force_dict`: Whether to coerce parsed responses to dictionaries

Sources: [skyvern/forge/sdk/api/llm/api_handler_factory.py:847-862]()

---

## Request Lifecycle

### Complete Request Flow

```mermaid
graph TD
    Start["Handler invoked with prompt, prompt_name, step, screenshots"]
    Start --> RecordStart["start_time = time.time()"]

    RecordStart --> Params["Get LLM Parameters from config or overrides"]
    Params --> ApplyThinkingBudget{"Apply 'thinking budget' optimization?"}
    ApplyThinkingBudget -->|Yes| BudgetApplied["_apply_thinking_budget_optimization()"]
    ApplyThinkingBudget -->|No| BudgetSkipped["No thinking budget applied"]

    BudgetApplied --> Context["Get current SkyvernContext"]
    BudgetSkipped --> Context

    Context --> ShouldPersist["Should persist LLM artifacts?"]
    ShouldPersist -->|Yes| PersistPrompt["Persist LLM_PROMPT artifact"]
    ShouldPersist -->|No| SkipPersistPrompt["Skip LLM_PROMPT persistence"]

    PersistPrompt --> BuildMessages["Build LLM messages from prompt and screenshots"]
    SkipPersistPrompt --> BuildMessages

    BuildMessages --> CacheInject{"Inject cached prompt content if applicable?"}
    CacheInject -->|OpenAI| InjectOpenAISystem["Inject system message with cached_static_prompt"]
    CacheInject -->|Gemini| AttachCachedContent["Set 'cached_content' parameter"]
    CacheInject -->|Other| SkipCaching["No caching"]

    InjectOpenAISystem --> PersistRequest["Persist LLM_REQUEST artifact"]
    AttachCachedContent --> PersistRequest
    SkipCaching --> PersistRequest

    PersistRequest --> StripStaticPrompt["Strip cached static prompt from messages if needed"]
    StripStaticPrompt --> CallLLM["Invoke litellm.acompletion()"]

    CallLLM --> ErrorHandling{"Exception during LLM call?"}
    ErrorHandling -->|Empty| ParseResponse["Parse API response JSON"]
    ErrorHandling -->|APIError| RaiseRetryable["Raise LLMProviderErrorRetryableTask"]
    ErrorHandling -->|ContextWindowExceeded| RaiseContextError["Raise SkyvernContextWindowExceededError"]
    ErrorHandling -->|CancelledError| SpeculativeCheck["Is speculative step?"]
    SpeculativeCheck -->|Yes| LogCancelSpec["Debug log cancellation and re-raise"]
    SpeculativeCheck -->|No| LogCancelError["Log error and raise LLMProviderError"]

    ParseResponse --> PersistResponse["Persist LLM_RESPONSE artifact"]
    PersistResponse --> ExtractTokens["Extract token counts (prompt, completion, reasoning, cached)"]
    ExtractTokens --> CalcCost["Calculate cost with litellm.completion_cost()"]

    CalcCost --> UpdateDB["Update database with tokens and cost (step or thought)"]

    UpdateDB --> LogParsed["Persist LLM_RESPONSE_PARSED artifact"]
    LogParsed --> RenderHrefsCheck["Check for 'hashed_href_map' in response"]
    RenderHrefsCheck -->|Yes| RenderHrefs["Render hrefs in response JSON"]
    RenderHrefsCheck -->|No| SkipRender["Skip href rendering"]

    RenderHrefs --> PersistRendered["Persist LLM_RESPONSE_RENDERED artifact"]
    PersistRendered --> FinalLog["Log metrics and timing"]

    SkipRender --> FinalLog
    FinalLog --> BulkArtifactUpload["Bulk upload artifacts via ArtifactManager"]
    BulkArtifactUpload --> ReturnResult["Return parsed response dictionary"]
```

This pipeline shows the orchestration of:

- Parameter preparation and optional thinking budget parameter injection
- Message construction including screenshot processing with provider-specific formatting
- Prompt caching support that injects cached prompt blocks dynamically
- Safe LLM invocation with detailed error classification and speculative step awareness
- Structured response parsing with JSON repair and coercion
- Token counting and cost calculation using litellm
- Conditional artifact persistence to enable debugging, auditing, and cost tracking
- Bulk artifact creation and database inserts in a single atomic transaction for efficiency

Sources: [skyvern/forge/sdk/api/llm/api_handler_factory.py:847-1126]()

---

## Message Building

### Pipeline to Build LLM Messages with Screenshots

The `llm_messages_builder()` function converts rendered prompts and screenshots into the message payload expected by each LLM provider.

```mermaid
graph TD
    PromptStr["Rendered prompt string (Jinja2)"]
    Screenshots["Screenshots: list of bytes"]
    AddAssistantPrefix["add_assistant_prefix flag"]

    PromptStr --> UserMessage["User message array content"]
    UserMessage --> AppendTextBlock["Append {'type': 'text', 'text': prompt}"]

    Screenshots --> CheckScreenshots{"Screenshots provided?"}
    CheckScreenshots -->|Yes| Base64Encode["Base64 encode screenshots"]
    CheckScreenshots -->|No| MessageList["messages = [user_msg]"]

    Base64Encode --> CheckResize{"Resize screenshots if resolution provided?"}
    CheckResize -->|Yes| Resize["resize_screenshots() to target Resolution"]
    CheckResize -->|No| AddImageBlocks["Append image blocks"]

    AddImageBlocks --> ImageFormatChoice{"Provider? OpenAI or Anthropic?"}
    ImageFormatChoice -->|OpenAI| OpenAIStructure["Image block with 'type': 'image_url' and data URI"]
    ImageFormatChoice -->|Anthropic| AnthropicStructure["Image block with 'type': 'image' and base64 source"]
    OpenAIStructure --> MessageList
    AnthropicStructure --> MessageList

    MessageList --> AssistantPrefixCheck{"add_assistant_prefix?"}
    AssistantPrefixCheck -->|Yes| AppendAssistant["Append {'role': 'assistant', 'content': '{'}"]
    AssistantPrefixCheck -->|No| ReturnMessages["Return messages as list"]
    AppendAssistant --> ReturnMessages
```

- Screenshots are base64 encoded and included as image messages with provider-specific formats
- Optionally appends an assistant message prefix `{` to guide certain models to produce JSON outputs (notably Anthropic Claude models)
- Screenshot resizing downscales images to reduce token consumption and cost

Sources: [skyvern/forge/sdk/api/llm/utils.py:18-153](), [skyvern/utils/image_resizer.py:1-61]()

### Provider-Specific Image Message Formats

| Provider  | Image Message Format                                                                                 | Comments                          |
|-----------|----------------------------------------------------------------------------------------------------|----------------------------------|
| OpenAI    | ```{"type": "image_url", "image_url": {"url": "data:image/png;base64,...."}}```                      | Uses inline data URI as image URL |
| Anthropic | ```{"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": "...."}}```     | Uses explicit source object with base64 data |

Sources: [skyvern/forge/sdk/api/llm/utils.py:18-57]()

---

## Parameter Management

### Initialization from LLMConfig

The handler obtains initial parameters from the LLMConfig (or LLMRouterConfig), primarily these keys:

| Parameter             | Config Field             | Description                              |
|-----------------------|--------------------------|------------------------------------------|
| `temperature`         | `LLMConfig.temperature`  | Sampling randomness, default 0           |
| `max_tokens`          | `LLMConfig.max_tokens`   | Legacy max tokens limit (deprecated)     |
| `max_completion_tokens` | `LLMConfig.max_completion_tokens` | Modern max completion tokens limit         |
| `reasoning_effort`    | `LLMConfig.reasoning_effort` | Effort level for reasoning-capable models |
| `timeout`             | Set to default 300 sec   | LLM request timeout                      |

```python
def get_api_parameters(llm_config: LLMConfig | LLMRouterConfig) -> dict[str, Any]:
    parameters = {}
    if llm_config.temperature is not None:
        parameters["temperature"] = llm_config.temperature
    if llm_config.max_tokens is not None:
        parameters["max_tokens"] = llm_config.max_tokens
    if llm_config.max_completion_tokens is not None:
        parameters["max_completion_tokens"] = llm_config.max_completion_tokens
    if llm_config.reasoning_effort is not None:
        parameters["reasoning_effort"] = llm_config.reasoning_effort
    # Timeout is set explicitly to 300 seconds
    parameters["timeout"] = 300
    return parameters
```

Sources: [skyvern/forge/sdk/api/llm/api_handler_factory.py:1128-1146]()

### Parameter Override Hierarchy

The final active parameters used for the LLM request are computed via layered merging, with precedence:

1. Factory argument `base_parameters` (usually empty)
2. Call-time `parameters` argument overrides
3. `litellm_params` fields from `LLMConfig` or `LLMRouterConfig`
4. Final adjustments for timeout and optional thinking budget strategy

```mermaid
graph TD
    ConfigParams["LLMConfig Parameters"]
    BaseParams["base_parameters arg"]
    CallParams["parameters arg"]
    LiteParams["litellm_params from config"]

    ConfigParams --> Layer1["active_parameters = {}"]
    BaseParams --> Layer2["Update active_parameters with base_parameters"]
    Layer1 --> Layer2

    CallParams -->|provided| Layer3["Update active_parameters with parameters"]
    CallParams -->|not provided| DefaultParams["Use get_api_parameters(llm_config)"]
    DefaultParams --> Layer3

    Layer3 --> CheckLiteLLM{"litellm_params present?"}
    CheckLiteLLM -->|Yes| Layer4["Update active_parameters with litellm_params"]
    CheckLiteLLM -->|No| SetTimeout["Set timeout if missing"]
    Layer4 --> SetTimeout

    SetTimeout --> ThinkingBudget["Apply thinking budget optimization if enabled"]
```

Sources: [skyvern/forge/sdk/api/llm/api_handler_factory.py:864-889]()

### Thinking Budget Optimization

`_apply_thinking_budget_optimization()` enforces resource constraints to limit token usage for complex prompts like `extract-actions`.

Rule summary:

| Model Type                 | Parameter Modified          | Value                                     |
|----------------------------|-----------------------------|-------------------------------------------|
| `gemini`                   | `thinking.budget_tokens`     | Exact token budget                        |
| `anthropic` with `reasoning_effort` | `reasoning_effort`           | Set to "low"                              |
| `anthropic` without `reasoning_effort` | `thinking.budget_tokens`     | Exact token budget                        |
| Other reasoning models     | `reasoning_effort`           | Set to "low"                              |

The default thinking budget for the `extract-actions` prompt is 512 tokens unless overridden by experiments.

This controls how many tokens are allowed for the reasoning segment of the LLM completion call to balance cost and depth.

Sources: [skyvern/forge/sdk/api/llm/api_handler_factory.py:225-369](), [skyvern/forge/sdk/api/llm/api_handler_factory.py:54-55]()

---

## Response Parsing and Error Handling

### Parsing API Responses

`parse_api_response()` converts the raw `ModelResponse` from litellm into structured Python objects, typically dictionaries.

```mermaid
graph TD
    ModelResponse["litellm ModelResponse"]
    AssistantPrefix["add_assistant_prefix?"]
    ForceDict["force_dict option"]

    ModelResponse --> ChoiceExtract["Use first choice.message"]
    ChoiceExtract --> StripPrefix{"If assistant prefix, remove leading '{' character"}
    StripPrefix --> StripWhitespace["Strip whitespace"]
    StripWhitespace --> TryParse["Attempt json.loads()"]
    TryParse -->|Success| Parsed["Obtain parsed_data (dict or list)"]
    TryParse -->|JSONDecodeError| Repair["Attempt json_repair.repair_json()"]
    Repair -->|Success| Repaired["Use repaired JSON"]
    Repair -->|Fail| LogAndReturnRaw["Error logged; return raw string"]

    Parsed --> WrapDict{"force_dict & parsed_data is list?"}
    WrapDict -->|Yes| Wrapped["Wrap in {'response': parsed_data}"]
    WrapDict -->|No| ReturnData["Return parsed_data"]
```

Key points:

- Handles Anthropic assistant prefix insertion by removing the initial `{` to parse valid JSON
- If JSON is malformed, attempts automated JSON repair with the `json_repair` library
- Optionally coerces list responses into dictionaries if `force_dict=True`

Sources: [skyvern/forge/sdk/api/llm/utils.py:141-177]()

### LLM Error Classification

The handler traps exceptions raised during the LLM API call and reclassifies into Skyvern-specific error types:

```mermaid
graph TD
    LLMCall["litellm.acompletion() call"]

    LLMCall --> ExceptionCheck{"Exception?"}
    ExceptionCheck -->|None| Success["Return response"]
    ExceptionCheck -->|litellm.exceptions.APIError| RetryableTask["Raise LLMProviderErrorRetryableTask (retryable)"]
    ExceptionCheck -->|litellm.exceptions.ContextWindowExceededError| ContextError["Raise SkyvernContextWindowExceededError (non-retryable)"]
    ExceptionCheck -->|asyncio.CancelledError| SpeculativeCheck["Is speculative step?"]
    ExceptionCheck -->|Other Exception| GenericError["Raise LLMProviderError (non-retryable)"]

    SpeculativeCheck -->|Yes| DebugLog["Log debug cancellation and re-raise CancelledError"]
    SpeculativeCheck -->|No| ErrorLog["Log error and raise LLMProviderError"]
```

- `APIError` signals transient LLM provider issues and is flagged retryable for task retries
- `ContextWindowExceededError` occurs when the prompt is too large
- `CancelledError` in speculative steps (parallel verification) is logged as debug since expected; otherwise propagated as error
- All other exceptions raise `LLMProviderError` for generic handling

Sources: [skyvern/forge/sdk/api/llm/api_handler_factory.py:1035-1078]()

---

## Token Tracking and Cost Management

### Token Extraction from Response Usage

The system extracts token counts from the `ModelResponse.usage` attribute encompassing:

- `prompt_tokens`: Tokens in the prompt excluding cached tokens
- `completion_tokens`: Tokens generated by the model excluding reasoning tokens
- `reasoning_tokens`: Tokens used during reasoning (relevant for Claude O-series models)
- `cached_tokens`: Tokens retrieved from cache (partial prompt tokens saved)

```mermaid
graph TD
    Response["ModelResponse"]
    Response --> UsageExists{"usage attribute present?"}
    UsageExists -->|No| ZeroTokens["All zero"]
    UsageExists -->|Yes| ExtractBasic["Extract prompt_tokens, completion_tokens"]
    ExtractBasic --> ReasoningExists{"prompt_tokens_details include reasoning?"}
    ReasoningExists -->|Yes| ExtractReasoning["Extract reasoning_tokens"]
    ReasoningExists -->|No| ReasoningZero["reasoning_tokens = 0"]
    ExtractReasoning --> CachedExists{"prompt_tokens_details include cached_tokens?"}
    ReasoningZero --> CachedExists
    CachedExists -->|Yes| ExtractCached["Extract cached_tokens"]
    CachedExists -->|No| CheckVertexCache["Check usage.cache_read_input_tokens for Vertex cached tokens"]
    ExtractCached --> AllTokens["Collected all tokens"]
    CheckVertexCache -->|Yes| VertexCached["Use cache_read_input_tokens as cached_tokens"]
    CheckVertexCache -->|No| CachedZero["cached_tokens = 0"]
    VertexCached --> AllTokens
    CachedZero --> AllTokens
```

- Vertex AI uses `cache_read_input_tokens` at the top level for cached tokens instead of embedding them
- Proper token tracking enables detailed cost accounting and helps optimize expensive LLM calls

Sources: [skyvern/forge/sdk/api/llm/api_handler_factory.py:1090-1127]()

### Cost Calculation with litellm

LLM call cost is computed via `litellm.completion_cost()` which accesses a pricing database for models:

```python
try:
    llm_cost = litellm.completion_cost(completion_response=response)
except Exception as e:
    LOG.debug("Failed to calculate LLM cost", error=str(e), exc_info=True)
    llm_cost = 0
```

Pricing includes separate fees for input, output, reasoning, and discounted cache tokens.

Sources: [skyvern/forge/sdk/api/llm/api_handler_factory.py:1096-1098]()

### Database Token and Cost Updates

The step, thought, or other domain entities are updated incrementally with tokens and cost:

- Step update example:

```python
await app.DATABASE.update_step(
    task_id=step.task_id,
    step_id=step.step_id,
    organization_id=step.organization_id,
    incremental_cost=llm_cost,
    incremental_input_tokens=prompt_tokens if prompt_tokens > 0 else None,
    incremental_output_tokens=completion_tokens if completion_tokens > 0 else None,
    incremental_reasoning_tokens=reasoning_tokens if reasoning_tokens > 0 else None,
    incremental_cached_tokens=cached_tokens if cached_tokens > 0 else None,
)
```

- Thought update example for TaskV2 thought model:

```python
await app.DATABASE.update_thought(
    thought_id=thought.observer_thought_id,
    organization_id=thought.organization_id,
    input_token_count=prompt_tokens if prompt_tokens > 0 else None,
    output_token_count=completion_tokens if completion_tokens > 0 else None,
    thought_cost=llm_cost,
    reasoning_token_count=reasoning_tokens if reasoning_tokens > 0 else None,
    cached_token_count=cached_tokens if cached_tokens > 0 else None,
)
```

This incremental pattern supports multiple LLM calls per step or thought.

Sources: [skyvern/forge/sdk/api/llm/api_handler_factory.py:731-751]()

---

## Artifact Persistence

### Artifact Target Resolution and Persist Flag

Artifacts are linked to domain entities based on call context. The method `_get_artifact_targets_and_persist_flag()` yields a `should_persist_llm_artifacts` flag and dictionary of artifact targets:

```python
def _get_artifact_targets_and_persist_flag(
    step: Step | None,
    is_speculative_step: bool,
    task_v2: TaskV2 | None,
    thought: Thought | None,
    ai_suggestion: AISuggestion | None,
) -> tuple[bool, dict[str, Any]]:
    artifact_targets = {
        "step": step if not is_speculative_step else None,
        "task_v2": task_v2,
        "thought": thought,
        "ai_suggestion": ai_suggestion,
    }
    has_artifact_target = any(value is not None for value in artifact_targets.values())
    should_persist_llm_artifacts = not is_speculative_step and has_artifact_target
    return should_persist_llm_artifacts, artifact_targets
```

- `Step` entities are used for V1 workflows
- `TaskV2` and `Thought` entities are used for V2 workflows
- `AISuggestion` may be used for AI-generated suggestions linking
- Speculative steps do not persist artifacts immediately

Sources: [skyvern/forge/sdk/api/llm/api_handler_factory.py:92-108]()

### Bulk Artifact Creation Process

The handler batches all generated artifacts for a single call and flushes them together via:

```mermaid
graph TD
    HandlerStart["LLM Handler begins"]
    HandlerStart --> InitArtifacts["Initialize empty artifact list"]
    InitArtifacts --> PreparePrompt["Create LLM_PROMPT artifact"]
    PreparePrompt --> AppendPrompt["Append prompt artifact to list"]

    AppendPrompt --> PrepareRequest["Create LLM_REQUEST artifact"]
    PrepareRequest --> AppendRequest["Append request artifact"]

    AppendRequest --> CallLLM["Call LLM via litellm.acompletion()"]
    CallLLM --> PrepareResponse["Create LLM_RESPONSE artifact"]
    PrepareResponse --> AppendResponse["Append response artifact"]

    AppendResponse --> PrepareParsed["Create LLM_RESPONSE_PARSED artifact"]
    PrepareParsed --> AppendParsed["Append parsed artifact"]

    AppendParsed --> CheckRendered["Check if rendered response available"]
    CheckRendered -->|Yes| PrepareRendered["Create LLM_RESPONSE_RENDERED artifact"]
    PrepareRendered --> AppendRendered["Append rendered artifact"]
    CheckRendered -->|No| SkipRendered["Skip rendered artifact"]

    AppendRendered --> BulkCreate["ARTIFACT_MANAGER.bulk_create_artifacts(artifacts)"]
    BulkCreate --> DatabaseInsert["Artifacts saved in single database transaction"]
```

- Artifacts include prompt text, request JSON, raw response JSON, parsed and rendered JSON
- Screenshots are only attached to the `LLM_PROMPT` artifact to avoid duplication
- Batch creation optimizes database and storage calls

Sources: [skyvern/forge/sdk/api/llm/api_handler_factory.py:468-489](), [skyvern/forge/sdk/api/llm/api_handler_factory.py:817-821]()

### Artifact Types in Use

| Artifact Type            | Content Description                             | Encoding     | Purpose                     |
|--------------------------|------------------------------------------------|--------------|------------------------------|
| `LLM_PROMPT`             | Rendered prompt string (Jinja2 output)          | UTF-8 text   | Debugging and tracing       |
| `LLM_REQUEST`            | Full request message payload (JSON)              | UTF-8 JSON   | Record sent request         |
| `LLM_RESPONSE`           | Raw LLM model JSON response                       | UTF-8 JSON   | Debugging and analysis      |
| `LLM_RESPONSE_PARSED`    | Parsed and repaired JSON object                    | UTF-8 JSON   | Validated parsed response   |
| `LLM_RESPONSE_RENDERED`  | Template-rendered response (e.g. href resolved)   | UTF-8 JSON   | Final usable JSON           |
| `HASHED_HREF_MAP`        | Hash mappings for URLs in response                 | UTF-8 JSON   | Security and privacy        |

Screenshots encoded as PNG base64 are only stored once in the prompt artifact to minimize repeated binary duplication across response artifacts.

Sources: [skyvern/forge/sdk/artifact/models.py:1-100](), [skyvern/forge/sdk/api/llm/api_handler_factory.py:481-488]()

---

## Speculative Step Handling

For speculative steps (parallel goal verification branches), artifacts and DB token updates are not persisted during the LLM call. Instead metadata is captured in-memory on the `Step` instance:

```python
if step and is_speculative_step:
    step.speculative_llm_metadata = SpeculativeLLMMetadata(
        prompt=llm_prompt_value,
        llm_request_json=llm_request_json,
        llm_response_json=llm_response_json,
        parsed_response_json=parsed_response_json,
        rendered_response_json=rendered_response_json,
        llm_key=llm_key,
        model=model_used,
        duration_seconds=duration_seconds,
        input_tokens=prompt_tokens if prompt_tokens > 0 else None,
        output_tokens=completion_tokens if completion_tokens > 0 else None,
        reasoning_tokens=reasoning_tokens if reasoning_tokens > 0 else None,
        cached_tokens=cached_tokens if cached_tokens > 0 else None,
        llm_cost=llm_cost if llm_cost > 0 else None,
    )
```

This metadata is later aggregated, and only the winning branch is persisted to avoid clutter and excessive database writes.

Sources: [skyvern/forge/sdk/api/llm/api_handler_factory.py:799-814](), [skyvern/forge/sdk/models.py:173]()

---

## Prompt Configuration and Experimentation

### Environment Variables

Key relevant environment configurations (from `.env` or defaults) controlling prompts and handlers:

| Variable                         | Purpose                                   | Default / Notes                         |
|---------------------------------|-------------------------------------------|---------------------------------------|
| `LLM_KEY`                       | Default LLM model key                      | e.g., `OPENAI_GPT4O`                   |
| `SECONDARY_LLM_KEY`             | Secondary model (for SVG conversions etc) | Often empty                           |
| `PROMPT_ACTION_HISTORY_WINDOW`  | Steps of previous prompt history to include| 1 by default                         |
| `PROMPT_CACHE_WINDOW_HOURS`     | Cache validity duration for task generation| 24 hours                             |
| `LLM_CONFIG_TIMEOUT`            | LLM API call timeout                       | 300 seconds                           |
| `LLM_CONFIG_MAX_TOKENS`         | Maximum tokens per call                     | 4096 tokens                          |
| `LLM_CONFIG_TEMPERATURE`        | Sampling temperature for generation        | 0 (deterministic)                     |

Sources: [skyvern/config.py:63-166](), `.env.example` (path not shown)

### Feature Flags in Prompts

Feature flags dynamically control optional prompt sections or response fields. These flags are checked via the experimentation providers, for example:

```jinja2
{% if parse_select_feature_enabled %}
"context": {
    "field": str,
    "is_required": bool,
    "is_search_bar": bool,
    ...
}
{% endif %}
```

This mechanism allows controlled rollout of new prompt parsing features or fields without breaking existing workflows.

Sources: [skyvern/forge/prompts/skyvern/extract-action.j2:34-43](), [skyvern/forge/sdk/experimentation/providers.py:1-73]()

---

## Summary

The Skyvern LLM prompt and handler system is designed for flexibility, robustness, and observability with the following characteristics:

- **Unified Factory Interface**: Supports multiple LLM configs and multi-model routing transparently
- **Full Request Lifecycle Coverage**: From prompt rendering and parameter tuning to response parsing and token cost accounting
- **Provider-Agnostic Message Construction**: With special handling for OpenAI and Anthropic image message formats
- **Caching and Thinking Budget Control**: Optimizes token usage and controls computation budget for complex reasoning calls
- **Comprehensive Artifact Persistence**: Batched artifact creation covering prompts, requests, responses, parsed data, rendered output, and screenshots
- **Speculative Step Support**: Handles temporary metadata storage for parallel goal verifications without polluting DB
- **Experimentation and Feature Flags**: Allow gradual evolving prompt targets and parsing schema

This system forms the core bridge connecting natural language user goals and structured code-level agent workflows via LLM-powered reasoning and action dispatch.

---

# Diagrams Summary

### 1. Factory Handler Creation Flow

```mermaid
graph TD
    Caller["Caller<br/>(ForgeAgent, TaskV2Service)"]
    Caller --> FactoryCall["LLMAPIHandlerFactory.get_llm_api_handler(llm_key)"]
    FactoryCall --> ConfigLookup["LLMConfigRegistry.get_config(llm_key)"]
    ConfigLookup --> ValidConfig["Valid LLMConfig or LLMRouterConfig"] --> IsRouter["Is LLMRouterConfig?"]
    IsRouter -->|Yes| RouterHandlerCall["get_llm_api_handler_with_router()"]
    IsRouter -->|No| IsOpenRouter["llm_key.startswith('openrouter/')?"]
    IsOpenRouter -->|Yes| OpenRouterHandler["LLMCaller(llm_key)"]
    IsOpenRouter -->|No| SimpleHandler["llm_api_handler()"]
    RouterHandlerCall --> ReturnHandler["Return handler"]
    OpenRouterHandler --> ReturnHandler
    SimpleHandler --> ReturnHandler
```

### 2. Complete LLM Request Lifecycle

```mermaid
graph TD
    Start["Handler invoked"]
    --> Params["Get and merge LLM parameters"]
    --> ThinkingBudget["Apply thinking budget optimization"]
    --> Context["Get Skyvern context"]
    --> ShouldPersist["Check artifact persistence flag"]
    --> BuildMessages["Build LLM messages with screenshots"]
    --> CacheInject["Inject prompt cache if applicable"]
    --> CallLLM["Call LLM API via litellm"]
    --> ErrorHandling["Handle errors and retries"]
    --> ParseResponse["Parse and repair JSON response"]
    --> ExtractTokens["Extract token counts"]
    --> CostCalc["Calculate LLM cost"]
    --> DBUpdate["Update DB with tokens and cost"]
    --> PersistArtifacts["Persist artifacts in batch"]
    --> ReturnResponse["Return parsed response"]
```

### 3. Message Builder Pipeline

```mermaid
graph TD
    Prompt["Rendered prompt"]
    Screenshots["Screenshots[]"]
    Prompt --> UserMsg["User message with text"]
    Screenshots -->|Yes| Base64Encode["Base64 encode images"]
    Base64Encode --> ResizeCheck{"Resize screenshots?"}
    ResizeCheck -->|Yes| Resize["Resize images"]
    ResizeCheck -->|No| AppendImages["Append image blocks"]
    AppendImages --> ProviderFormat{"Provider: OpenAI or Anthropic"}
    ProviderFormat --> OpenAI["OpenAI image_url block"]
    ProviderFormat --> Anthropic["Anthropic image base64 block"]
    UserMsg --> MessagesList
    MessagesList --> AssistantPrefixCheck{"Add assistant prefix?"}
    AssistantPrefixCheck -->|Yes| AssistantPrefix["Append assistant message"]
    AssistantPrefixCheck -->|No| ReturnMessages
```

### 4. Parameter Merging Hierarchy

```mermaid
graph TD
    LLMConfigParams["LLMConfig base parameters"]
    BaseParams["Base parameters (factory arg)"]
    CallParams["Call parameters (call arg)"]
    LitellmParams["litellm_params from config"]

    LLMConfigParams --> ActiveParams["active_parameters := {}"]
    BaseParams --> UpdateBase["active_parameters.update(base_parameters)"]
    ActiveParams --> UpdateBase
    CallParams --> CheckCallParams{"parameters provided?"}
    CheckCallParams -->|Yes| UseCallParams["active_parameters.update(parameters)"]
    CheckCallParams -->|No| UseConfigParams["parameters = get_api_parameters() and update"]
    LitellmParams --> ActiveParams["active_parameters.update(litellm_params)"]
```

### 5. Response Parsing Flow

```mermaid
graph TD
    RawResponse["litellm ModelResponse"]
    FirstChoice["Extract first choice message"]
    AssistantPrefixCheck["add_assistant_prefix?"]
    RemovePrefix["Remove '{' prefix if present"]
    StripWhitespace["Strip whitespace"]
    JSONParse["Try json.loads()"]
    JSONFail["JSONDecodeError?"]
    JSONRepair["Attempt json_repair.repair_json()"]
    RepairSuccess["Repair success?"]
    LogError["Log parse failure"]
    WrapListDict["force_dict and list? Wrap with {'response': ...}"]

    RawResponse --> FirstChoice
    FirstChoice --> AssistantPrefixCheck
    AssistantPrefixCheck -->|Yes| RemovePrefix
    AssistantPrefixCheck -->|No| StripWhitespace
    RemovePrefix --> StripWhitespace
    StripWhitespace --> JSONParse
    JSONParse -->|Fail| JSONFail
    JSONFail --> JSONRepair
    JSONRepair --> RepairSuccess
    RepairSuccess -->|Yes| Parsed
    RepairSuccess -->|No| LogError
    LogError --> RawContent["Return raw string"]
    Parsed --> WrapListDict
    WrapListDict --> ReturnData["Return parsed dict"]
```

### 6. LLM Error Handling

```mermaid
graph TD
    LLMInvoke["litellm.acompletion()"]

    LLMInvoke --> ExceptionCheck{"Exception?"}
    ExceptionCheck -->|No| Success["Return response"]
    ExceptionCheck -->|APIError| Retryable["Raise LLMProviderErrorRetryableTask"]
    ExceptionCheck -->|ContextWindowExceededError| ContextErr["Raise SkyvernContextWindowExceededError"]
    ExceptionCheck -->|CancelledError| SpeculativeCheck["Is speculative step?"]
    ExceptionCheck -->|Other| GenericErr["Raise LLMProviderError"]

    SpeculativeCheck -->|Yes| DebugLog["Debug log and re-raise CancelledError"]
    SpeculativeCheck -->|No| ErrorLog["Log error and raise LLMProviderError"]
```

---

# References and Sources

- [skyvern/forge/sdk/api/llm/api_handler_factory.py:1-1450]()
- [skyvern/forge/sdk/api/llm/utils.py:1-314]()
- [skyvern/forge/sdk/artifact/manager.py:1-170]()
- [skyvern/config.py:1-160]()
- [skyvern/forge/sdk/api/llm/config_registry.py:1-200]()
- [skyvern/forge/sdk/artifact/models.py:1-100]()
- [skyvern/forge/sdk/models.py:173]()
- [skyvern/forge/sdk/experimentation/prompt_families.py:1-73]()
- [skyvern/forge/prompts/skyvern/extract-action.j2:34-43]()

---

# Page: Router Architecture and Fallback Logic

# Router Architecture and Fallback Logic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skyvern/config.py](skyvern/config.py)
- [skyvern/forge/sdk/api/llm/api_handler_factory.py](skyvern/forge/sdk/api/llm/api_handler_factory.py)
- [skyvern/forge/sdk/api/llm/config_registry.py](skyvern/forge/sdk/api/llm/config_registry.py)
- [skyvern/forge/sdk/api/llm/exceptions.py](skyvern/forge/sdk/api/llm/exceptions.py)
- [skyvern/forge/sdk/api/llm/models.py](skyvern/forge/sdk/api/llm/models.py)
- [skyvern/forge/sdk/api/llm/ui_tars_llm_caller.py](skyvern/forge/sdk/api/llm/ui_tars_llm_caller.py)
- [skyvern/forge/sdk/api/llm/ui_tars_response.py](skyvern/forge/sdk/api/llm/ui_tars_response.py)
- [skyvern/forge/sdk/api/llm/utils.py](skyvern/forge/sdk/api/llm/utils.py)
- [skyvern/forge/sdk/experimentation/providers.py](skyvern/forge/sdk/experimentation/providers.py)
- [skyvern/forge/sdk/services/oauth_consent.py](skyvern/forge/sdk/services/oauth_consent.py)
- [skyvern/forge/sdk/workflow/loop_download_filter.py](skyvern/forge/sdk/workflow/loop_download_filter.py)
- [skyvern/schemas/llm.py](skyvern/schemas/llm.py)
- [skyvern/webeye/cdp_download_interceptor.py](skyvern/webeye/cdp_download_interceptor.py)
- [skyvern/webeye/skycdp/facade/page.py](skyvern/webeye/skycdp/facade/page.py)
- [tests/unit/embedded/test_embedded_boundary.py](tests/unit/embedded/test_embedded_boundary.py)
- [tests/unit/forge/sdk/routes/streaming/test_vnc_routed_url.py](tests/unit/forge/sdk/routes/streaming/test_vnc_routed_url.py)
- [tests/unit/forge/sdk/routes/test_routes_package.py](tests/unit/forge/sdk/routes/test_routes_package.py)
- [tests/unit/helpers.py](tests/unit/helpers.py)
- [tests/unit/test_api_handler_factory.py](tests/unit/test_api_handler_factory.py)
- [tests/unit/test_block_downloaded_file_scoping.py](tests/unit/test_block_downloaded_file_scoping.py)
- [tests/unit/test_cdp_download_interceptor.py](tests/unit/test_cdp_download_interceptor.py)
- [tests/unit/test_feature_flag_data_hash_cache.py](tests/unit/test_feature_flag_data_hash_cache.py)
- [tests/unit/test_feature_flag_resolution_logging.py](tests/unit/test_feature_flag_resolution_logging.py)
- [tests/unit/test_hydrate_action_resilience.py](tests/unit/test_hydrate_action_resilience.py)
- [tests/unit/test_iframe_support.py](tests/unit/test_iframe_support.py)
- [tests/unit/test_llm_attribution.py](tests/unit/test_llm_attribution.py)
- [tests/unit/test_llm_output_truncation.py](tests/unit/test_llm_output_truncation.py)
- [tests/unit/test_script_validators.py](tests/unit/test_script_validators.py)
- [tests/unit/test_taskv2_block_browser_address_propagation.py](tests/unit/test_taskv2_block_browser_address_propagation.py)
- [tests/unit/test_taskv2_block_context_preservation.py](tests/unit/test_taskv2_block_context_preservation.py)
- [tests/unit/test_taskv2_block_downloaded_files.py](tests/unit/test_taskv2_block_downloaded_files.py)
- [tests/unit/workflow/test_workflow_trigger_block.py](tests/unit/workflow/test_workflow_trigger_block.py)

</details>



## Purpose and Scope

This page provides a detailed technical overview of the LLM routing architecture in Skyvern, focusing on the `litellm.Router` component and the fallback mechanisms it supports. It covers how requests are dispatched across multiple LLM providers, including flex routing for cost and latency optimization, mechanisms for thinking budget management, error handling and automatic retries, and cost tracking for observability. This is a critical layer for ensuring robust, efficient, and cost-effective use of large language models within the system.

---

## 1. LLM Routing via `litellm.Router`

At the core of Skyvern's LLM integration is the `litellm.Router` class, which orchestrates routing of LLM API calls to one or more candidate models/providers with fine-grained control over fallback and error handling policies.

### 1.1 Router Overview and Responsibilities

- The router accepts a request (a prompt and associated metadata) and dispatches it to one or multiple configured LLM models.
- It manages parallel or sequential fallbacks when the primary model fails or returns unsatisfactory results.
- Routes can be explicitly defined with priorities, failover strategies, allowed failure counts, and can implement cost/latency tradeoffs.
- The router also tracks and propagates metadata such as token usage, model costs, and per-request logs/spans.

This approach allows decoupling business logic from individual LLM provider peculiarities and supports dynamic multi-provider strategies.

### 1.2 Router Configuration via `LLMRouterConfig`

The routing configurations are defined as instances of `LLMRouterConfig` (or `LLMConfig` for single providers) registered in the global `LLMConfigRegistry`. Each router config specifies:

- A set of underlying LLMs (sub-models) with associated keys.
- Policies regarding allowed numbers of failures per sub-model (`AllowedFailsPolicy`).
- Parameters such as timeouts (`timeout`), temperature, and cost constraints.
- Fallback rules if certain sub-models are unavailable or return errors.

The config registry exposes helper utilities to query and manage these settings.

**Diagram: Router Configuration and Registry**

```mermaid
flowchart LR
    LLMRouterConfig[["LLMRouterConfig\n(runtime config for Router)"]]
    LLMConfigRegistry[["LLMConfigRegistry\n(manages LLMRouterConfig & LLMConfig)"]]
    Router[["litellm.Router\n(routing engine)"]]
    Router --> LLMRouterConfig
    LLMRouterConfig --> LLMConfigRegistry
```

Sources: [skyvern/forge/sdk/api/llm/config_registry.py:73-79](), [skyvern/schemas/llm.py:100-101]()

---

## 2. Router Request Flow and Fallback Mechanisms

### 2.1 Request Dispatching

When a request is made to the LLM layer, the router evaluates the configured route for the requested LLM key and submits the call to the primary underlying model. If that call succeeds, the response is returned directly.

If the primary call fails or the response is empty/invalid, the router applies fallback logic:

- It retries secondary configured LLM models in order.
- Failure counts and retries are managed respecting the route's `AllowedFailsPolicy`.
- Optionally, re-invocation with parameter adjustments occurs based on fallback rules.

This ensures resiliency against provider outages, transient failures, or quota exhaustion.

### 2.2 Flex Routing for Cost and Latency Optimization

Flex routing is a dynamic routing mode allowing the router to balance cost and latency by selectively choosing cheaper or faster tiers of the same underlying model.

- Under flex routing, a "mini" or "nano" tier model may be tried first with a shorter timeout.
- If the cheap tier fails or times out, the router escalates the request to a more powerful/flexible but costlier model.
- This mode exploits the tradeoff between latency, accuracy, and cost efficiently.

Flex routing is configured through specialized router configs registered per model variant, e.g., `OPENAI_GPT5_MINI_FLEX`.

### 2.3 Thinking Budget Optimization

The router supports the concept of a "thinking budget":

- Through environment settings and feature flags, the router can adjust how much token budget is allocated to reasoning vs. output tokens.
- It allows the agent to control how deeply the model reasons, balancing cost and response quality.
- Dynamic experimental feature flags adjust the thinking budgets per request.

### 2.4 Cost Tracking and Telemetry

The router propagates usage metadata collected from underlying calls, such as:

- Number of input (prompt) tokens
- Number of output (completion) tokens
- Image tokens and associated image cost (for vision-augmented calls)
- Total estimated monetary cost (derived from token usage and provider rates)

This metadata is emitted in spans and events for observability, logging, and cost monitoring at runtime.

**Diagram: Request Dispatch and Fallback Flow**

```mermaid
flowchart TD
    Request["LLM Request (prompt, params)"]
    Router["litellm.Router"]
    PrimaryModel["Primary LLM Model (e.g., OPENAI_GPT5)"]
    SecondaryModel["Fallback LLM Model(s) (e.g., OPENAI_GPT5_MINI)"]
    ParseResponse["Parse LLM Response"]
    Return["Return response to caller"]
    Error["Error / Invalid response?"]
    Failover["Check fallback policy"]
    Retry["Retry next model?"]

    Request --> Router
    Router --> PrimaryModel
    PrimaryModel --> ParseResponse
    ParseResponse --> Error
    Error --> Failover
    Failover -->|Yes| Router
    Failover -->|No| Return
    Router --> SecondaryModel
    SecondaryModel --> ParseResponse
    ParseResponse --> Return
```

Sources: [skyvern/forge/sdk/api/llm/api_handler_factory.py:17-18](), [skyvern/forge/sdk/api/llm/api_handler_factory.py:145-163]()

---

## 3. Core Classes and Functions

### 3.1 `litellm.Router`

- Implemented by the `litellm` library (used via `skyvern.forge.sdk.api.llm.api_handler_factory`).
- Manages routing tables, failover policies, and dispatches calls to the respective LLM API handlers.
- Supports allowed failure policies via `AllowedFailsPolicy` [litellm.types.router:17](), specifying number of permitted fails per provider.
- Coordinates asynchronous retry/fallback flows transparently.

Sources: [litellm.types.router:17]()

### 3.2 LLM API Handler Factory

- The `api_handler_factory.py` [skyvern/forge/sdk/api/llm/api_handler_factory.py:31]() constructs LLM API handlers for each provider key.
- Registers providers with the router, setting up their parameters and transport layers.
- Wraps calls to apply prompt construction, token cost tracking, error wrapping, and span instrumentation.
- Implements `_enrich_llm_span` [skyvern/forge/sdk/api/llm/api_handler_factory.py:1900-1900]() function to annotate OTEL spans with token usage, costs, and request metadata.

Sources: [skyvern/forge/sdk/api/llm/api_handler_factory.py:31](), [skyvern/forge/sdk/api/llm/api_handler_factory.py:1900-1900]()

### 3.3 Cost Calculation Utilities

- The `litellm.completion_cost()` [skyvern/forge/sdk/api/llm/api_handler_factory.py:148]() function estimates cost based on the number of tokens and provider pricing.
- Special cases for Volcengine and similar providers are handled, as they do not support standard cost metrics.
- Image tokens and costs are tracked separately when prompting with screenshots for vision-capable models.

Sources: [skyvern/forge/sdk/api/llm/api_handler_factory.py:148]()

### 3.4 Thinking Budget and Feature Flags

- Thinking budgets default to configured environment variables.
- Can be overridden dynamically by experimentation providers (feature flags).
- The router and API handlers query these flags and adjust prompt parameters accordingly.

Sources: [skyvern/forge/sdk/experimentation/providers.py:167-177]()

---

## 4. Data Flow From Natural Language to Code Entities

Below are two diagrams bridging natural language concepts to code entities in the routing and fallback logic.

### 4.1 Natural Language to Router Classes

```mermaid
flowchart TD
    NL["User or Agent LLM Request"] -->|calls| Router["litellm.Router"]
    Router -->|dispatches to| HandlerFactory["LLMAPIHandlerFactory\n(skyvern/forge/sdk/api/llm/api_handler_factory.py)"]
    HandlerFactory -->|creates| APIHandler["LLMAPIHandler\n(skyvern/forge/sdk/api/llm/api_handler.py)"]
    APIHandler -->|interfaces with| Provider["LLM Provider (OpenAI, Anthropic, etc.)"]
    Router -. fallback .-> SecondaryHandler["Fallback LLMAPIHandler"]
    Router -. cost tracking .-> CostCalc["litellm.completion_cost()"]
```

Sources: [skyvern/forge/sdk/api/llm/api_handler_factory.py:31](), [skyvern/forge/sdk/api/llm/api_handler_factory.py:148](), [skyvern/forge/sdk/api/llm/config_registry.py:73-79]()

### 4.2 Router Integration in Overall LLM Layer

```mermaid
flowchart LR
    Frontend["Frontend Workflow or Agent"] -->|invoke LLM| LLMService["Workflow LLM Service"]
    LLMService --> Router["litellm.Router (Router Architecture)"]
    Router --> APIHandlers["Multiple LLM API Handlers"]
    APIHandlers -.> Providers["OpenAI, Anthropic, Gemini, Azure, Volcengine"]
    Router -->|reports usage| Telemetry["Telemetry and Cost Tracking"]
    Router -->|fallback & retry| FallbackLogic["Fallback Mechanism"]
```

Sources: [skyvern/forge/sdk/api/llm/api_handler_factory.py:31](), [skyvern/forge/sdk/api/llm/config_registry.py:73-79]()

---

## 5. Fallback and Retry Policies

Fallbacks are managed with these strategies:

- **Allowed Fails Policy:** Specifies how many attempts and failures are permitted before returning fallback error. This is defined by `LLMAllowedFailsPolicy` [skyvern/schemas/llm.py:100-101]() within `LLMRouterConfig`.
- **Retry on Network/Timeout:** The router automatically retries calls that fail due to connection issues or timeouts, often handled by `_TRANSIENT_LLM_DEPENDENCY_ERRORS` [skyvern/forge/sdk/api/llm/api_handler_factory.py:98-103]().
- **Error Wrapping:** Failures in sub-models produce `LLMProviderErrorRetryableTask` [skyvern/forge/sdk/api/llm/exceptions.py:62-67]() exceptions allowing upstream logic to retry.
- **Fallback Priorities:** Defined via routing config, fallback models are tried in order as specified in `LLMRouterConfig.model_list` [skyvern/schemas/llm.py:110-110]().
- **Timeouts:** Per-model API call timeouts enforce budget constraints, such as `FLEX_EXECUTION_TIMEOUT_SECONDS` [skyvern/forge/sdk/api/llm/config_registry.py:16]().

This ensures robust handling of provider instability while aiming to provide a good user experience.

Sources: [skyvern/schemas/llm.py:100-101](), [skyvern/forge/sdk/api/llm/api_handler_factory.py:98-103](), [skyvern/forge/sdk/api/llm/exceptions.py:62-67](), [skyvern/schemas/llm.py:110-110](), [skyvern/forge/sdk/api/llm/config_registry.py:16]()

---

## 6. Flex Routing Details

Flex routing allows cheaper model "mini" or "nano" variants to be tried first with a short timeout (e.g., `FLEX_EXECUTION_TIMEOUT_SECONDS` [skyvern/forge/sdk/api/llm/config_registry.py:16]()). If no response arrives or an error occurs, fallback to the full GPT-5 model is triggered within a configured overall timeout (e.g., 180 seconds).

This pattern conserves monetary cost when cheaper sub-models are adequate but guarantees results if they fail or underperform.

Sources: [skyvern/forge/sdk/api/llm/config_registry.py:16]()

---

## 7. Cost and Token Usage Tracking

The system tracks and logs:

- `prompt_tokens`
- `completion_tokens`
- `reasoning_tokens`
- `cached_tokens`
- `image_tokens`
- `llm_cost`
- `image_cost`
- `image_count`

These metrics are attached as attributes on OpenTelemetry spans, as emitted by `_enrich_llm_span` [skyvern/forge/sdk/api/llm/api_handler_factory.py:1900-1900](). This enables downstream analysis of spending and LLM utilization across runs, workflows, and organizations.

Sources: [skyvern/forge/sdk/api/llm/api_handler_factory.py:1900-1900]()

---

## Summary

The Skyvern LLM routing architecture centers on the `litellm.Router` which facilitates:

- Multi-provider support with centralized routing and fallback.
- Flex routing balancing cost and latency with multi-tier models.
- Thinking budget adjustment for optimized token spending.
- Rich telemetry and token-based cost tracking.
- Robust error handling with retries and fallbacks.

This modular, extensible design supports the complex demands of AI-powered automation while controlling cost and reliability.

---

## References and Sources

- [skyvern/config.py:175-220]()
- [skyvern/forge/sdk/api/llm/api_handler_factory.py:17-18]()
- [skyvern/forge/sdk/api/llm/api_handler_factory.py:31]()
- [skyvern/forge/sdk/api/llm/api_handler_factory.py:98-103]()
- [skyvern/forge/sdk/api/llm/api_handler_factory.py:145-163]()
- [skyvern/forge/sdk/api/llm/api_handler_factory.py:148]()
- [skyvern/forge/sdk/api/llm/api_handler_factory.py:1900-1900]()
- [skyvern/forge/sdk/api/llm/config_registry.py:15-83]()
- [skyvern/forge/sdk/api/llm/config_registry.py:16]()
- [skyvern/forge/sdk/api/llm/config_registry.py:73-79]()
- [skyvern/forge/sdk/api/llm/exceptions.py:62-67]()
- [skyvern/forge/sdk/api/llm/models.py]()
- [skyvern/forge/sdk/api/llm/utils.py:150-200]()
- [skyvern/forge/sdk/experimentation/providers.py:167-177]()
- [skyvern/schemas/llm.py:100-101]()
- [skyvern/schemas/llm.py:110-110]()

---

# End of Section 4.3: Router Architecture and Fallback Logic

---

# Page: Workflow System

# Workflow System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skyvern/forge/sdk/db/id.py](skyvern/forge/sdk/db/id.py)
- [skyvern/forge/sdk/db/models.py](skyvern/forge/sdk/db/models.py)
- [skyvern/forge/sdk/db/utils.py](skyvern/forge/sdk/db/utils.py)
- [skyvern/forge/sdk/executor/async_executor.py](skyvern/forge/sdk/executor/async_executor.py)
- [skyvern/forge/sdk/routes/agent_protocol.py](skyvern/forge/sdk/routes/agent_protocol.py)
- [skyvern/forge/sdk/schemas/task_v2.py](skyvern/forge/sdk/schemas/task_v2.py)
- [skyvern/forge/sdk/schemas/tasks.py](skyvern/forge/sdk/schemas/tasks.py)
- [skyvern/forge/sdk/workflow/context_manager.py](skyvern/forge/sdk/workflow/context_manager.py)
- [skyvern/forge/sdk/workflow/models/block.py](skyvern/forge/sdk/workflow/models/block.py)
- [skyvern/forge/sdk/workflow/models/parameter.py](skyvern/forge/sdk/workflow/models/parameter.py)
- [skyvern/forge/sdk/workflow/models/workflow.py](skyvern/forge/sdk/workflow/models/workflow.py)
- [skyvern/forge/sdk/workflow/service.py](skyvern/forge/sdk/workflow/service.py)
- [skyvern/schemas/runs.py](skyvern/schemas/runs.py)
- [skyvern/services/block_service.py](skyvern/services/block_service.py)
- [skyvern/services/run_service.py](skyvern/services/run_service.py)
- [skyvern/services/task_v1_service.py](skyvern/services/task_v1_service.py)
- [skyvern/services/task_v2_service.py](skyvern/services/task_v2_service.py)
- [skyvern/services/workflow_service.py](skyvern/services/workflow_service.py)

</details>



The Workflow System in Skyvern is a core part of the platform responsible for defining, executing, and managing workflows composed of modular building blocks. These workflows orchestrate browser automation tasks driven by AI and user configurations. This section provides a high-level overview of the workflow execution architecture, key components, and their relationships, with pointers to deeper child pages.

---

## Overview

At its core, the Workflow System executes structured workflows defined by users or generated dynamically by AI. Each workflow consists of blocks representing discrete operations (e.g., navigation, extraction, conditionals) arranged in control flow patterns. Execution is managed through the central `WorkflowService`, which coordinates running blocks asynchronously, managing state, resolving parameters, and persisting execution details.

The system supports hierarchical workflows with nested loops and conditions, comprehensive parameterization, integration of credential and secret management, and both legacy and advanced task models (Task V1 and Task V2). Execution artifacts like screenshots, logs, and extracted data are stored for audit and debugging.

The system bridges the natural language world of user goals and AI plans into precise, typed code entities and runtime executions using a rich type system for blocks and parameters and a flexible database schema for persistence.

---

## High-Level Architecture

```mermaid
graph LR
    UserInput["User / AI Input (Goals, Parameters)"] --> WorkflowService["WorkflowService<br/>(skyvern/forge/sdk/workflow/service.py)"]
    WorkflowService --> AsyncExecutor["AsyncExecutor<br/>(skyvern/forge/sdk/executor/async_executor.py)"]
    AsyncExecutor --> BlockTypes["Block Type System<br/>(skyvern/forge/sdk/workflow/models/block.py)"]
    BlockTypes --> ParameterManager["Parameters & Context<br/>(skyvern/forge/sdk/workflow/context_manager.py)"]
    ParameterManager --> SecretMgmt["Secret & Credential Management<br/>(Bitwarden, 1Password, Azure Vault)"]
    AsyncExecutor --> TaskModels["Task Models:<br/>Task V1 & Task V2 (Cruise)<br/>(skyvern/services/task_v1_service.py,<br/>skyvern/services/task_v2_service.py)"]
    AsyncExecutor --> Persistence["Database Persistence<br/>(skyvern/forge/sdk/db/models.py,<br/>skyvern/forge/sdk/db/utils.py)"]
    Persistence --> Database["PostgreSQL Database"]
    
    style UserInput fill:#f9f,stroke:#333,stroke-width:1px
    style Database fill:#bbf,stroke:#333,stroke-width:1px
```

- `WorkflowService` orchestrates workflow run lifecycle, executes blocks in order, and handles retries or failure modes.
- `AsyncExecutor` performs asynchronous execution of blocks using concurrency primitives.
- `Block Types System` defines types like `TaskBlock`, `ForLoopBlock`, `ConditionalBlock`, and others that encapsulate execution logic.
- `Parameter and Context Management` resolves parameters including workflow-level, output, context, and credentials using Jinja2-based templating and secret vault integration.
- `Task Models` implement different task execution strategies: Task V1 legacy model and Task V2 (Cruise) for advanced autonomous agents.
- The `Persistence` layer stores workflow definitions, runs, block outputs, parameters, and artifacts, supporting versioning and multi-tenancy.

Sources: [skyvern/forge/sdk/workflow/service.py:1-183](), [skyvern/forge/sdk/workflow/models/block.py:1-149](), [skyvern/forge/sdk/workflow/context_manager.py:1-130](), [skyvern/services/task_v2_service.py:1-87](), [skyvern/forge/sdk/db/models.py:10-140]()

---

## Workflow Execution Service

The `WorkflowService` is the centerpiece service responsible for preparing, running, and managing workflows at runtime. It sets up workflow runs (`WorkflowRun`), creates and updates blocks within runs, handles block execution via the `AsyncExecutor`, and manages error handling and retries.

Key responsibilities include:

- Loading and validating workflow definitions.
- Initializing run context with parameters and secrets.
- Managing the main execution loop (`_execute_workflow_internal` [skyvern/forge/sdk/workflow/service.py:1000-1000]()) that dispatches blocks in sequence or control flow order.
- Interfacing with asynchronous executors to run blocks concurrently or sequentially.
- Persisting outputs, statuses, and artifacts to the database.

This service integrates deeply with context management and the block type system to resolve parameters, execute blocks, and collect results.

For detailed mechanics of workflow run setup, execution loop logic, block resolution, and orchestration, see the child page: [Workflow Execution Service](#5.1).

Sources: [skyvern/forge/sdk/workflow/service.py:1-183](), [skyvern/services/workflow_service.py:1-50]()

---

## Block Type System

Blocks are the modular execution units within workflows. The block type system defines a hierarchy of block classes embodying functionality and control flow, including but not limited to:

- `TaskBlock` [skyvern/forge/sdk/workflow/models/block.py:136-136](): Executes a single task (e.g., navigation, extraction).
- `ForLoopBlock` [skyvern/forge/sdk/workflow/models/block.py:142-142](): Repeats nested blocks over an iterable.
- `WhileLoopBlock` [skyvern/forge/sdk/workflow/models/block.py:150-150](): Loops while a condition holds.
- `ConditionalBlock` [skyvern/forge/sdk/workflow/models/block.py:139-139](): Executes branches based on condition evaluation.
- `NavigationBlock` [skyvern/forge/sdk/workflow/models/block.py:144-144](): Represents page navigations.
- `ExtractionBlock` [skyvern/forge/sdk/workflow/models/block.py:140-140](): Handles data extraction logic.
- `TextPromptBlock` [skyvern/forge/sdk/workflow/models/block.py:149-149](): For text-based prompt interactions.
- `TaskV2Block` [skyvern/forge/sdk/workflow/models/block.py:148-148](): The advanced block type supporting Task V2 model.

Each block defines its execution contract, including input parameters, outputs, and side effects. The system supports nested blocks enabling complex workflow structures.

For deep explanations of block implementations, execution patterns, and control flow blocks, see: [Block Type System](#5.2).

Sources: [skyvern/forge/sdk/workflow/models/block.py:1-149]()

---

## Parameter and Context Management

Workflow execution depends heavily on parameters that influence block behavior, outputs, and data flow. Parameters are typed and scoped, including:

- **Workflow Parameters**: Inputs provided to workflows, represented by `WorkflowParameter` [skyvern/forge/sdk/workflow/models/parameter.py:167-167]().
- **Context Parameters**: Metadata and runtime context, represented by `ContextParameter` [skyvern/forge/sdk/workflow/models/parameter.py:163-163]().
- **Credential Parameters**: Secrets resolved via integrated vaults, represented by `CredentialParameter` [skyvern/forge/sdk/workflow/models/parameter.py:164-164]() and its specialized types like `BitwardenLoginCredentialParameter` [skyvern/forge/sdk/workflow/models/parameter.py:159-159](), `OnePasswordCredentialParameter` [skyvern/forge/sdk/workflow/models/parameter.py:165-165](), and `AzureVaultCredentialParameter` [skyvern/forge/sdk/workflow/models/parameter.py:161-161]().
- **Output Parameters**: Variables produced by blocks, represented by `OutputParameter` [skyvern/forge/sdk/workflow/models/parameter.py:166-166]().

The system uses a `WorkflowRunContext` [skyvern/forge/sdk/workflow/context_manager.py:118-118]() to represent the current execution context, managing parameter values and supporting reference resolution using Jinja2 templating with strict validation via `jinja_sandbox_env` [skyvern/forge/sdk/workflow/context_manager.py:76-76]().

Secret management integrates with Bitwarden, 1Password, Azure Vault, and AWS Secrets Manager to fetch sensitive data securely. The `resolve_credential_parameter_binding` function [skyvern/forge/sdk/workflow/context_manager.py:101-105]() handles the resolution of credential IDs.

Context propagation and parameter substitution maintain execution consistency and enable dynamic parameter evaluation during runtime.

For full details on parameter types, templating, secret integration, and context lifecycle, see: [Parameter and Context Management](#5.3).

Sources: [skyvern/forge/sdk/workflow/context_manager.py:1-130](), [skyvern/forge/sdk/workflow/models/parameter.py:1-100]()

---

## Task Execution Models

Skyvern supports two primary task execution models within workflows:

- **Task V1**: The original task execution model based on the `TaskModel` [skyvern/forge/sdk/db/models.py:90-90](), `StepModel` [skyvern/forge/sdk/db/models.py:156-156](), and `ActionModel` [skyvern/forge/sdk/db/models.py:200-200](). It implements linear step execution with detailed action handlers, managed by `task_v1_service` [skyvern/services/task_v1_service.py:1-50]().

- **Task V2 (Cruise)**: A modern autonomous agent-like model implemented in `TaskV2Model` [skyvern/forge/sdk/db/models.py:219-219](). It supports multi-iteration planning, LLM-driven autonomous action planning, and complex goal achievement cycles, managed by `task_v2_service` [skyvern/services/task_v2_service.py:1-87](). The `_get_task_v2_llm_api_handler` function [skyvern/services/task_v2_service.py:137-139]() demonstrates its LLM integration.

The workflow engine integrates both task models, allowing workflows to invoke tasks using either legacy or advanced models depending on configuration and task type. The `WorkflowService` [skyvern/forge/sdk/workflow/service.py:1-183]() orchestrates the execution of `TaskBlock` [skyvern/forge/sdk/workflow/models/block.py:136-136]() and `TaskV2Block` [skyvern/forge/sdk/workflow/models/block.py:148-148]() types.

The task services handle task lifecycle, status tracking, termination, and integration with workflow block executions.

For detailed discussion of Task V1 vs Task V2, autonomous planning, and task lifecycle, see: [Task Execution Models](#5.4).

Sources: [skyvern/services/task_v1_service.py:1-50](), [skyvern/services/task_v2_service.py:1-87](), [skyvern/forge/sdk/workflow/service.py:200-350]()

---

## Database Schema and Persistence

Workflow system data persistence is implemented via SQLAlchemy ORM models connected to a PostgreSQL database. The `AgentDB` client provides an async interface for all database operations enabling transactional and safe data access.

### Key Schema Components

- `WorkflowModel` [skyvern/forge/sdk/db/models.py:270-270]() and `WorkflowRunModel` [skyvern/forge/sdk/db/models.py:300-300](): Store workflow definitions and execution runs with versioning.
- `WorkflowRunBlockModel` [skyvern/forge/sdk/db/models.py:330-330](): Stores individual block executions within workflow runs.
- `TaskModel` [skyvern/forge/sdk/db/models.py:90-90](), `StepModel` [skyvern/forge/sdk/db/models.py:156-156](), `ActionModel` [skyvern/forge/sdk/db/models.py:200-200](): Represent task executions and their steps/actions for Task V1.
- `TaskV2Model` [skyvern/forge/sdk/db/models.py:219-219](): Represents Task V2 execution data.
- `ArtifactModel` [skyvern/forge/sdk/db/models.py:350-350](): Stores references to screenshots, videos, HAR files, and other execution artifacts.
- `WorkflowParameterModel` [skyvern/forge/sdk/db/models.py:280-280]() and `WorkflowRunParameterModel` [skyvern/forge/sdk/db/models.py:310-310](): Store workflow parameter definitions and run-time parameter values.
- `OutputParameterModel` [skyvern/forge/sdk/db/models.py:290-290]() and `WorkflowRunOutputParameterModel` [skyvern/forge/sdk/db/models.py:320-320](): Store output parameter definitions and output values from runs.
- `OrganizationModel` [skyvern/forge/sdk/db/models.py:188-188]() and related auth token models support multi-tenancy and access control.

### Persistence Patterns

- All data modifications use async context managers for transactional safety.
- Conversion utilities in `skyvern/forge/sdk/db/utils.py` [skyvern/forge/sdk/db/utils.py:1-106]() translate between SQLAlchemy models and Pydantic schemas for seamless domain layer integration.
- Artifacts are linked via nullable foreign keys to various execution entities (tasks, steps, blocks).
- Workflow runs store hierarchical nested blocks, supporting loops and conditional structures.
- Versioning ensures immutability of workflow definitions while enabling updates.

### Persistence Component Diagram

```mermaid
graph TB
    AgentDB["AgentDB Client<br/>(skyvern/forge/sdk/db/client.py)"] --> AsyncSession["AsyncSession<br/>async_sessionmaker"]
    AsyncSession --> ORMModels["SQLAlchemy Models<br/>(skyvern/forge/sdk/db/models.py)"]
    ORMModels --> WorkflowModels["WorkflowModel<br/>WorkflowRunModel<br/>WorkflowRunBlockModel"]
    ORMModels --> TaskModels["TaskModel<br/>StepModel<br/>ActionModel"]
    ORMModels --> TaskV2Model["TaskV2Model"]
    ORMModels --> ParameterModels["WorkflowParameterModel<br/>WorkflowRunParameterModel<br/>OutputParameterModel"]
    ORMModels --> ArtifactModel["ArtifactModel"]
    ORMModels --> OrganizationModel["OrganizationModel"]
    AgentDB -- Converts --> SchemaModels["Pydantic Schemas<br/>(skyvern/forge/sdk/schemas/*.py)"]
    AgentDB --> Database["PostgreSQL"]
```

Sources: [skyvern/forge/sdk/db/models.py:80-148](), [skyvern/forge/sdk/db/utils.py:110-180](), [skyvern/forge/sdk/workflow/service.py:200-350]()

---

## Summary

The Workflow System brings together:

- A service layer orchestrating workflow runs and block execution.
- A sophisticated block type system enabling modular workflow construction.
- Rich parameter and context management supporting dynamic execution and credential security.
- Dual task execution models accommodating legacy and advanced autonomous agents.
- A robust persistence layer tracking workflow state, parameters, and artifacts.

For implementation details on these subsystems, visit the corresponding child pages:

- [Workflow Execution Service](#5.1)
- [Block Type System](#5.2)
- [Parameter and Context Management](#5.3)
- [Task Execution Models](#5.4)
- [Database Schema and Persistence](#5.5)

This layered modular design provides Skyvern with flexibility, scalability, and extensibility for managing complex AI-driven browser automation workflows.

---

*End of Section 5 — Workflow System*

---

# Page: Workflow Execution Service

# Workflow Execution Service (Section 5.1)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skyvern/forge/sdk/db/id.py](skyvern/forge/sdk/db/id.py)
- [skyvern/forge/sdk/db/models.py](skyvern/forge/sdk/db/models.py)
- [skyvern/forge/sdk/db/repositories/observer.py](skyvern/forge/sdk/db/repositories/observer.py)
- [skyvern/forge/sdk/db/repositories/tasks.py](skyvern/forge/sdk/db/repositories/tasks.py)
- [skyvern/forge/sdk/db/utils.py](skyvern/forge/sdk/db/utils.py)
- [skyvern/forge/sdk/executor/async_executor.py](skyvern/forge/sdk/executor/async_executor.py)
- [skyvern/forge/sdk/routes/agent_protocol.py](skyvern/forge/sdk/routes/agent_protocol.py)
- [skyvern/forge/sdk/schemas/task_v2.py](skyvern/forge/sdk/schemas/task_v2.py)
- [skyvern/forge/sdk/schemas/tasks.py](skyvern/forge/sdk/schemas/tasks.py)
- [skyvern/forge/sdk/schemas/workflow_runs.py](skyvern/forge/sdk/schemas/workflow_runs.py)
- [skyvern/forge/sdk/workflow/context_manager.py](skyvern/forge/sdk/workflow/context_manager.py)
- [skyvern/forge/sdk/workflow/exceptions.py](skyvern/forge/sdk/workflow/exceptions.py)
- [skyvern/forge/sdk/workflow/models/block.py](skyvern/forge/sdk/workflow/models/block.py)
- [skyvern/forge/sdk/workflow/models/parameter.py](skyvern/forge/sdk/workflow/models/parameter.py)
- [skyvern/forge/sdk/workflow/models/workflow.py](skyvern/forge/sdk/workflow/models/workflow.py)
- [skyvern/forge/sdk/workflow/service.py](skyvern/forge/sdk/workflow/service.py)
- [skyvern/forge/sdk/workflow/status_mapping.py](skyvern/forge/sdk/workflow/status_mapping.py)
- [skyvern/schemas/runs.py](skyvern/schemas/runs.py)
- [skyvern/services/block_service.py](skyvern/services/block_service.py)
- [skyvern/services/run_service.py](skyvern/services/run_service.py)
- [skyvern/services/task_v1_service.py](skyvern/services/task_v1_service.py)
- [skyvern/services/task_v2_service.py](skyvern/services/task_v2_service.py)
- [skyvern/services/workflow_service.py](skyvern/services/workflow_service.py)
- [skyvern/utils/templating.py](skyvern/utils/templating.py)
- [tests/unit/fixtures/copilot/wr_jinja_unrenderable_proposed_workflow.json](tests/unit/fixtures/copilot/wr_jinja_unrenderable_proposed_workflow.json)
- [tests/unit/forge/sdk/db/test_repositories.py](tests/unit/forge/sdk/db/test_repositories.py)
- [tests/unit/forge/sdk/db/test_tasks_repository.py](tests/unit/forge/sdk/db/test_tasks_repository.py)
- [tests/unit/test_code_block_preflight.py](tests/unit/test_code_block_preflight.py)
- [tests/unit/test_stale_context_guards.py](tests/unit/test_stale_context_guards.py)
- [tests/unit/test_utils_templating.py](tests/unit/test_utils_templating.py)
- [tests/unit/test_workflow_elapsed_timeout.py](tests/unit/test_workflow_elapsed_timeout.py)
- [tests/unit/test_workflow_run_detail_template_cross_org.py](tests/unit/test_workflow_run_detail_template_cross_org.py)
- [tests/unit/test_workflow_run_minutes_gate.py](tests/unit/test_workflow_run_minutes_gate.py)
- [tests/unit/test_workflow_service_cancel.py](tests/unit/test_workflow_service_cancel.py)
- [tests/unit/workflow/test_workflow_run_block_script_run_exposure.py](tests/unit/workflow/test_workflow_run_block_script_run_exposure.py)

</details>



## Purpose and Scope

This page documents the `WorkflowService` class, the central service responsible for executing workflows within the Skyvern system. It covers:

- Setup and initialization of workflow runs including parameter resolution and validation.
- The main execution loop `_execute_workflow_internal` which orchestrates sequential block execution.
- Block resolution, templating, and safe execution lifecycle.
- Use of `AsyncExecutor` for concurrent asynchronous task management.
- Core data flow linking workflow run requests, context, blocks, execution, and persistence.

This detailed technical overview includes key classes, functions, data flow diagrams, and internal execution details to aid engineers in understanding how workflows are executed from start to finish.

**Sources:** [skyvern/forge/sdk/workflow/service.py:1-880](), [skyvern/forge/sdk/workflow/context_manager.py:1-180](), [skyvern/forge/sdk/workflow/models/block.py:1800-3200](), [skyvern/forge/sdk/executor/async_executor.py:1-67]()

---

## Overview of WorkflowService

`WorkflowService` orchestrates the entire workflow run lifecycle:

- **Setup**: Validates and persists a new workflow run instance with parameters.
- **Execution orchestration**: Runs workflow blocks sequentially with support for branching and loops.
- **Concurrency and error management**: Delegates execution of blocks to `AsyncExecutor` which manages async tasks and lifecycle.
- **Integration** with browser automation, artifact management, and script caching (for speeding up repeated runs).
- **Safe execution wrapper** around blocks to handle exceptions and capture outputs.

### Key Interfaces and Collaborators

- **Database (`app.DATABASE`)** for persistence of workflow runs, blocks, and parameters.
- **WorkflowRunContextManager (`app.WORKFLOW_CONTEXT_MANAGER`)** for managing Jinja2 templating context and secrets.
- **AsyncExecutor (`app.ASYNC_EXECUTOR`)** for async concurrent execution and cancellations.
- **BrowserManager (`app.BROWSER_MANAGER`)** for managing browser sessions.

```mermaid
graph LR
    WorkflowService["WorkflowService"]
    DB["AgentDB (app.DATABASE)"]
    ContextMgr["WorkflowRunContextManager (app.WORKFLOW_CONTEXT_MANAGER)"]
    AsyncExec["AsyncExecutor (app.ASYNC_EXECUTOR)"]
    BrowserMgr["BrowserManager (app.BROWSER_MANAGER)"]

    WorkflowService -->|creates/updates persistence| DB
    WorkflowService -->|creates context for templating| ContextMgr
    WorkflowService -->|delegates block execution| AsyncExec
    WorkflowService -->|manages browser sessions| BrowserMgr
```

---

## Workflow Run Setup

The method `setup_workflow_run` is responsible for preparing a new `WorkflowRun`. It performs the following:

1. **Fetch Workflow**: Retrieves the workflow by permanent ID and target version, throwing `WorkflowNotFound` if absent.
2. **Create WorkflowRun**: Inserts an initial `WorkflowRun` record with status `created`.
3. **Parameter Resolution**:
   - Iterates over workflow parameters and incoming request data.
   - Validates all required parameters are supplied, or defaults are applied.
   - For credential parameters, verifies if referenced credential IDs exist in the organization.
   - Creates and persists `WorkflowRunParameter` entities linked to the run.
4. **Initialize Execution Context**: Builds a `WorkflowRunContext` with resolved parameters, secret masking, and inherited prompts.
5. **Failure Handling**: Any exception during setup updates the run status as `failed` with recorded failure reason.

### Workflow Run Setup Sequence Diagram

```mermaid
sequenceDiagram
    participant API as "API / Caller"
    participant WFS as "WorkflowService"
    participant DB as "AgentDB"
    participant CTX as "WorkflowRunContextManager"

    API->>WFS: setup_workflow_run(request, workflow_id, organization)
    WFS->>DB: get_workflow_by_perm_id_and_version()
    DB-->>WFS: workflow
    WFS->>DB: create WorkflowRun(status=created)
    DB-->>WFS: workflow_run
    WFS->>WFS: validate_and_resolve_parameters()
    WFS->>DB: create WorkflowRunParameters
    WFS->>CTX: initialize WorkflowRunContext
    WFS-->>API: returns initialized workflow_run
```

---

## Main Execution Loop: `_execute_workflow_internal`

The core execution loop `_execute_workflow_internal` drives the sequential running of workflow blocks:

### Key Steps

1. **Load Blocks**: Retrieves top-level blocks from workflow definition for execution.
2. **Script Execution Check**: Attempts to load a cached workflow script if present and allowed, import its compiled module to accelerate execution.
3. **Iterate Blocks**:
   - For each block, calls `block.execute_safe()`.
   - Execution is asynchronous, wrapped in a safe context that manages state persistence, errors, and outputs.
4. **Error Handling and Continuation**:
   - If a block fails and `continue_on_failure` is false, the loop stops and run is marked as failed.
   - Otherwise, continue to next block.
5. **Collect Updates**: Keeps track of `WorkflowRunBlock` changes for DB synchronization.
6. **Return final run state and updated blocks**.

### Execution Loop Flowchart

```mermaid
flowchart TD
    start["Start _execute_workflow_internal()"]
    load_blocks["Load workflow_definition blocks"]
    check_script{"workflow_script exists and should_run_script()?"}
    load_script["Load script blocks from DB and import main.py"]
    block_loop["For each block:"]
    exec_block["block.execute_safe()"]
    failed["Block failed?"]
    continue_fail{"continue_on_failure?"}
    mark_fail["Mark workflow run failed"]
    stop_loop["Break execution loop"]
    continue_loop["Continue to next block"]
    end["Return workflow_run and updated blocks"]

    start --> load_blocks
    load_blocks --> check_script
    check_script -- Yes --> load_script --> block_loop
    check_script -- No --> block_loop
    block_loop --> exec_block
    exec_block --> failed
    failed -- Yes --> continue_fail
    failed -- No --> continue_loop
    continue_fail -- Yes --> continue_loop
    continue_fail -- No --> mark_fail --> stop_loop
    stop_loop --> end
    continue_loop --> block_loop
```

---

## Block Resolution and Execution

### Block Resolution

Blocks are instances of subclasses of `Block` from the workflow model. Each block represents a logical unit such as a task, loop, navigation, extraction, or conditional block.

Execution happens by calling the block's `execute_safe()` method, which encapsulates:

- Creating and saving a `WorkflowRunBlock` record to track execution.
- Resolving all Jinja2-templated parameters via the current `WorkflowRunContext`.
- Taking pre- and post-execution artifacts such as screenshots.
- Running the block's specific `execute()` coroutine.
- Handling exceptions and recording failure information.
- Returning a `BlockResult` indicating success/failure, output values, and control flags.

### Execution Orchestration with AsyncExecutor

The `AsyncExecutor` is used by `WorkflowService` to orchestrate the asynchronous execution of blocks.

- `AsyncExecutor.run_task()` is called with the coroutine returned from `block.execute_safe()`.
- It schedules, manages, and enforces concurrency, cancellation, and retries transparently.

This layered design abstracts concurrency management away from the business logic in `WorkflowService` and blocks.

---

## Detailed Workflow Execution Data Flow

The following diagram shows the data flow from workflow run request to execution of blocks and persistence.

```mermaid
graph LR
    subgraph Setup
        Req[WorkflowRunRequest Body]
        WFDef[WorkflowDefinition]
        WFS[WorkflowService.setup_workflow_run()]
        DB[AgentDB persistence]
        WRP[WorkflowRunParameters]
        CTX[WorkflowRunContextManager init()]
    end

    subgraph Execution
        WFE[WorkflowService._execute_workflow_internal()]
        Blocks[Workflow Blocks (Block subclasses)]
        AE[AsyncExecutor]
        BS[BrowserState Manager]
        AM[Artifact Manager]
        DBBlocks[WorkflowRunBlock DB records]
        BLK_RES[BlockResult (status, output)]
    end

    Req -->|Inputs| WFS
    WFDef -->|Workflow Definition| WFS
    WFS --> DB
    WFS --> WRP
    WRP --> CTX
    CTX --> WFE
    WFE --> Blocks
    Blocks -->|execute_safe() calls| AE
    AE --> BS
    AE --> AM
    AE --> DBBlocks
    DBBlocks -.-> WFE
    AE --> BLK_RES
    BLK_RES -->|Success or Failure| WFE
```

---

## Key Classes and Methods

### WorkflowService

- **`setup_workflow_run(...)`**: Sets up a workflow run instance including parameter validation and persistence.
- **`execute_workflow(workflow_run: WorkflowRun, workflow: Workflow)`**: Entry point to asynchronously execute a workflow run.
- **`_execute_workflow_internal(...)`**: Core internal method running blocks in sequence.
- **`mark_workflow_run_as_running/completed/failed(...)`**: Manage workflow run status transitions.
- **`_determine_cache_invalidation(...)`**: Checks if cached script blocks need invalidation.

### Block (Abstract Base)

- **`execute_safe()`**: Wraps execution lifecycle, handles templating and error catching.
- **`execute()`**: Abstract coroutine implemented by subclasses with block-specific logic.

### AsyncExecutor

- Handles asynchronous scheduling and execution of block tasks.
- Manages concurrency limits, cancellations, and exceptions.

---

## Summary

`WorkflowService` is the core component in Skyvern responsible for running user-defined workflows. It manages end-to-end lifecycle from workflow run creation, parameter resolution, context setup, to executing all workflow blocks safely and asynchronously. It integrates tightly with database persistence, browser sessions, artifact recording, and concurrency orchestration through `AsyncExecutor`.

This architecture enables robust, extensible workflow execution with rich browser automation capabilities, error recovery, and advanced features like script caching.

---

# Additional Diagram: Natural Language to Code Mapping for Workflow Execution

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        NL_WorkflowRunSetup["Workflow Run Setup (User Request)"]
        NL_ExecuteWorkflow["Execute Workflow Blocks Sequentially"]
        NL_BlockExecution["Block Execution with Safety and Outputs"]
        NL_TemplateResolution["Jinja2 Template Parameter Resolution"]
    end

    subgraph "Code Entities"
        cls_WFS["WorkflowService (workflow/service.py)"]
        mthd_setup["setup_workflow_run()"]
        mthd_execute["execute_workflow()"]
        mthd_internal["_execute_workflow_internal()"]
        cls_Block["Block and subclasses (workflow/models/block.py)"]
        mthd_execute_safe["execute_safe() -> WorkflowRunBlock & BlockResult"]
        cls_ContextMgr["WorkflowRunContextManager (workflow/context_manager.py)"]
        fn_format_template["format_block_parameter_template_from_workflow_run_context()"]
        cls_AsyncExec["AsyncExecutor (executor/async_executor.py)"]
    end

    NL_WorkflowRunSetup --> cls_WFS
    NL_WorkflowRunSetup --> mthd_setup
    NL_ExecuteWorkflow --> cls_WFS
    NL_ExecuteWorkflow --> mthd_execute
    NL_ExecuteWorkflow --> mthd_internal
    NL_BlockExecution --> cls_Block
    NL_BlockExecution --> mthd_execute_safe
    NL_TemplateResolution --> cls_ContextMgr
    NL_TemplateResolution --> fn_format_template
    NL_ExecuteWorkflow --> cls_AsyncExec
```

---

# Additional Diagram: Workflow Execution Data Flow Expanded

```mermaid
graph TB
    subgraph Workflow_Run_Setup
        Req["WorkflowRunRequest (API Input)"]
        WFS_Setup["WorkflowService.setup_workflow_run()"]
        DB_WF["DB: Workflow & WorkflowRun Rows"]
        DB_Parameters["DB: WorkflowRunParameters"]
        CTX_Init["WorkflowRunContextManager.init()"]
    end

    subgraph Execution_Loop
        WFS_Exec["_execute_workflow_internal()"]
        Blocks["Workflow Block Instances"]
        AsyncExec["AsyncExecutor.run_task()"]
        Browser["BrowserManager / BrowserState"]
        Artifacts["ArtifactManager"]
        DB_WorkflowRunBlocks["DB: WorkflowRunBlock Records"]
    end

    Req --> WFS_Setup
    WFS_Setup --> DB_WF
    WFS_Setup --> DB_Parameters
    DB_Parameters --> CTX_Init
    CTX_Init --> WFS_Exec
    WFS_Exec --> Blocks
    Blocks --> AsyncExec
    AsyncExec --> Browser
    AsyncExec --> Artifacts
    AsyncExec --> DB_WorkflowRunBlocks
    DB_WorkflowRunBlocks -.-> WFS_Exec
```

---

# Sources

- `skyvern/forge/sdk/workflow/service.py:1-880`  
- `skyvern/forge/sdk/workflow/context_manager.py:1-180`  
- `skyvern/forge/sdk/workflow/models/block.py:1800-3200`  
- `skyvern/forge/sdk/executor/async_executor.py:1-200`

---

# Page: Block Type System

# Block Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [alembic/versions/2025_12_07_2027-135afee6e7bc_update_migration_script.py](alembic/versions/2025_12_07_2027-135afee6e7bc_update_migration_script.py)
- [skyvern-frontend/src/routes/browserSessions/BrowserSessionWorkflowRuns.tsx](skyvern-frontend/src/routes/browserSessions/BrowserSessionWorkflowRuns.tsx)
- [skyvern-frontend/src/routes/browserSessions/hooks/useBrowserSessionWorkflowRunsQuery.ts](skyvern-frontend/src/routes/browserSessions/hooks/useBrowserSessionWorkflowRunsQuery.ts)
- [skyvern/client/types/branch_condition.py](skyvern/client/types/branch_condition.py)
- [skyvern/client/types/branch_condition_criteria.py](skyvern/client/types/branch_condition_criteria.py)
- [skyvern/client/types/branch_condition_yaml.py](skyvern/client/types/branch_condition_yaml.py)
- [skyvern/client/types/branch_criteria_yaml.py](skyvern/client/types/branch_criteria_yaml.py)
- [skyvern/client/types/conditional_block_yaml.py](skyvern/client/types/conditional_block_yaml.py)
- [skyvern/client/types/jinja_branch_criteria.py](skyvern/client/types/jinja_branch_criteria.py)
- [skyvern/forge/prompts/skyvern/conditional-prompt-branch-evaluation.j2](skyvern/forge/prompts/skyvern/conditional-prompt-branch-evaluation.j2)
- [skyvern/forge/sdk/db/id.py](skyvern/forge/sdk/db/id.py)
- [skyvern/forge/sdk/db/models.py](skyvern/forge/sdk/db/models.py)
- [skyvern/forge/sdk/db/repositories/browser_sessions.py](skyvern/forge/sdk/db/repositories/browser_sessions.py)
- [skyvern/forge/sdk/db/utils.py](skyvern/forge/sdk/db/utils.py)
- [skyvern/forge/sdk/executor/async_executor.py](skyvern/forge/sdk/executor/async_executor.py)
- [skyvern/forge/sdk/routes/agent_protocol.py](skyvern/forge/sdk/routes/agent_protocol.py)
- [skyvern/forge/sdk/routes/browser_profiles.py](skyvern/forge/sdk/routes/browser_profiles.py)
- [skyvern/forge/sdk/routes/code_samples.py](skyvern/forge/sdk/routes/code_samples.py)
- [skyvern/forge/sdk/routes/run_blocks.py](skyvern/forge/sdk/routes/run_blocks.py)
- [skyvern/forge/sdk/schemas/browser_profiles.py](skyvern/forge/sdk/schemas/browser_profiles.py)
- [skyvern/forge/sdk/schemas/task_v2.py](skyvern/forge/sdk/schemas/task_v2.py)
- [skyvern/forge/sdk/schemas/tasks.py](skyvern/forge/sdk/schemas/tasks.py)
- [skyvern/forge/sdk/workflow/context_manager.py](skyvern/forge/sdk/workflow/context_manager.py)
- [skyvern/forge/sdk/workflow/models/block.py](skyvern/forge/sdk/workflow/models/block.py)
- [skyvern/forge/sdk/workflow/models/parameter.py](skyvern/forge/sdk/workflow/models/parameter.py)
- [skyvern/forge/sdk/workflow/models/workflow.py](skyvern/forge/sdk/workflow/models/workflow.py)
- [skyvern/forge/sdk/workflow/service.py](skyvern/forge/sdk/workflow/service.py)
- [skyvern/schemas/run_blocks.py](skyvern/schemas/run_blocks.py)
- [skyvern/schemas/runs.py](skyvern/schemas/runs.py)
- [skyvern/services/block_service.py](skyvern/services/block_service.py)
- [skyvern/services/run_service.py](skyvern/services/run_service.py)
- [skyvern/services/task_v1_service.py](skyvern/services/task_v1_service.py)
- [skyvern/services/task_v2_service.py](skyvern/services/task_v2_service.py)
- [skyvern/services/workflow_service.py](skyvern/services/workflow_service.py)
- [skyvern/webeye/browser_profile_utils.py](skyvern/webeye/browser_profile_utils.py)
- [tests/unit/forge/sdk/db/test_list_browser_profiles_ordering.py](tests/unit/forge/sdk/db/test_list_browser_profiles_ordering.py)
- [tests/unit/forge/sdk/test_create_browser_profile_from_session_route.py](tests/unit/forge/sdk/test_create_browser_profile_from_session_route.py)
- [tests/unit/forge/sdk/test_delete_browser_profile_route.py](tests/unit/forge/sdk/test_delete_browser_profile_route.py)
- [tests/unit/forge/sdk/test_list_browser_profiles_route.py](tests/unit/forge/sdk/test_list_browser_profiles_route.py)
- [tests/unit/test_browser_profile_usage.py](tests/unit/test_browser_profile_usage.py)
- [tests/unit/test_copy_browser_profile_template.py](tests/unit/test_copy_browser_profile_template.py)
- [tests/unit/workflow/test_conditional_branch_evaluation.py](tests/unit/workflow/test_conditional_branch_evaluation.py)

</details>



## Purpose and Scope

The Block Type System constitutes the fundamental abstraction for defining executable units in Skyvern workflows. Each block encapsulates a discrete operation, ranging from browser automation tasks to control flow constructs and integrations like HTTP requests or email sending. This page details the block class hierarchy, execution model, parameter templating, control flow mechanisms, and catalog of implemented block types.

Related pages:
- For overall orchestration, see [Workflow Execution Service (5.1)]().
- For parameter and context handling, see [Parameter and Context Management (5.3)]().
- For task execution models and autonomous planning, see [Task Execution Models (5.4)]().

---

## Block Class Hierarchy

### Block Type Inheritance Structure

Skyvern blocks inherit from the abstract class `Block`. The core hierarchy is as follows:

```mermaid
classDiagram
    class Block {
        <<abstract>>
        +str label
        +BlockType block_type
        +OutputParameter output_parameter
        +bool continue_on_failure
        +bool next_loop_on_failure
        +str next_block_label
        +bool disable_cache
        +dict model
        +execute() BlockResult
        +execute_safe() BlockResult
        +get_all_parameters() list[Parameter]
    }

    class BaseTaskBlock {
        +str url
        +str title
        +str navigation_goal
        +str data_extraction_goal
        +dict data_schema
        +int max_steps_per_run
        +str totp_identifier
        +execute() BlockResult
    }

    class TaskBlock {
        +TaskType.general
    }

    class TaskV2Block {
        +TaskType.taskv2
    }

    class NavigationBlock {
        +str url
        +execute() BlockResult
    }

    class ExtractionBlock {
        +str data_extraction_goal
        +dict data_schema
        +execute() BlockResult
    }

    class ActionBlock {
        +str url
        +list actions
        +execute() BlockResult
    }

    class ForLoopBlock {
        +str loop_over
        +list loop_blocks
        +int max_iterations
        +execute() BlockResult
    }

    class ConditionalBlock {
        +list branches
        +execute() BlockResult
    }

    class CodeBlock {
        +str code
        +list parameters
        +execute() BlockResult
    }

    class HttpRequestBlock {
        +str url
        +str method
        +dict headers
        +execute() BlockResult
    }

    Block <|-- BaseTaskBlock
    Block <|-- ForLoopBlock
    Block <|-- ConditionalBlock
    Block <|-- CodeBlock
    Block <|-- HttpRequestBlock
    Block <|-- NavigationBlock
    Block <|-- ExtractionBlock
    Block <|-- ActionBlock
    BaseTaskBlock <|-- TaskBlock
    BaseTaskBlock <|-- TaskV2Block
```

This hierarchy clarifies shared properties and specialized behaviors. `BaseTaskBlock` and its subclasses represent task-oriented blocks that create discrete task units for the agent to execute, while other blocks provide control flow or system-level operations.

**Sources:** [skyvern/forge/sdk/workflow/models/block.py:151-575]()

---

## Block Type Catalog

### Complete Block Type Enumeration

| Block Type | Corresponding Class | Primary Use Case | Creates Task? |
| :---------------- | :-------------------------- | :-------------------------------- | :---------------- |
| `TASK` | `TaskBlock` | Legacy V1 browser automation task | Yes (TaskV1) |
| `TaskV2` | `TaskV2Block` | Advanced V2 task with deep thinking | Yes (TaskV2) |
| `ACTION` | `ActionBlock` | Execute browser actions | Yes (TaskV1) |
| `NAVIGATION` | `NavigationBlock` | Navigate to URL and validate | Yes (TaskV1) |
| `EXTRACTION` | `ExtractionBlock` | Structured data extraction | Yes (TaskV1) |
| `LOGIN` | `LoginBlock` | Credential login | Yes (TaskV1) |
| `FILE_DOWNLOAD` | `FileDownloadBlock` | Download files | Yes (TaskV1) |
| `FOR_LOOP` | `ForLoopBlock` | Iterate collections | No |
| `CONDITIONAL` | `ConditionalBlock` | Conditional branching | No |
| `CODE` | `CodeBlock` | Execute Python code | No |
| `TEXT_PROMPT` | `TextPromptBlock` | Send prompt to LLM | No |
| `DOWNLOAD_TO_S3` | `DownloadToS3Block` | Download files to S3 | No |
| `UPLOAD_TO_S3` | `UploadToS3Block` | Upload files to S3 | No |
| `SEND_EMAIL` | `SendEmailBlock` | Send emails | No |
| `FILE_URL_PARSER` | `FileURLParserBlock` | Parse files from a URL | No |
| `WAIT` | `WaitBlock` | Wait for a duration | No |
| `VALIDATION` | `ValidationBlock` | Validate output / conditions | Yes (TaskV1) |
| `HTTP_REQUEST` | `HttpRequestBlock` | HTTP requests | No |
| `HUMAN_INTERACTION` | `HumanInteractionBlock` | Pause for human input | Yes (TaskV1) |
| `PDF_FILL` | `PdfFillBlock` | Fill PDF forms | No |
| `PDF_PARSER` | `PDFParserBlock` | Extract data from PDFs | No |
| `SPLIT_PDF` | `SplitPdfBlock` | Split PDF documents | No |
| `WHILE_LOOP` | `WhileLoopBlock` | Iterate while a condition is true | No |
| `WORKFLOW_TRIGGER` | `WorkflowTriggerBlock` | Trigger another workflow | No |

### Block Types Eligible for Script Caching

These blocks are cached during script generation to speed up workflow execution:

```python
BLOCK_TYPES_THAT_SHOULD_BE_CACHED = {
    BlockType.TASK,
    BlockType.TaskV2,
    BlockType.ACTION,
    BlockType.NAVIGATION,
    BlockType.EXTRACTION,
    BlockType.LOGIN,
    BlockType.FILE_DOWNLOAD,
    BlockType.FOR_LOOP,
}
```

**Sources:** [skyvern/schemas/workflows.py:35-65](), [skyvern/forge/sdk/workflow/models/block.py:136-152](), [skyvern/forge/sdk/workflow/service.py:123-132]()

---

## Base Block Interface

### Core Block Properties and Abstract Methods

Each block inherits from an abstract `Block` base class with the following key properties:

```mermaid
graph TB
    subgraph "Block Base Class Properties"
        label["label: str<br/>(unique block identifier)"]
        block_type["block_type: BlockType<br/>(block type discriminator)"]
        output_param["output_parameter: OutputParameter<br/>(defines output key and schema)"]
        next_label["next_block_label: str | None<br/>(sequential chaining)"]
        continue_fail["continue_on_failure: bool<br/>(error handling on failure)"]
        loop_fail["next_loop_on_failure: bool<br/>(control flow in loops)"]
        disable_cache["disable_cache: bool<br/>(cache enable/disable)"]
        model["model: dict | None<br/>(LLM override config)"]
    end

    subgraph "Abstract Methods"
        execute["execute() : BlockResult<br/>(core block execution)"]
        get_params["get_all_parameters() : list[Parameter]<br/>(template parameter enumeration)"]
    end
```

These properties enable blocks to define identity, type, output semantics, control flow links, failure modes, and optional model configuration.

**Sources:** [skyvern/forge/sdk/workflow/models/block.py:151-185]()

---

### Block Execution Wrapping with `execute_safe()`

`execute_safe()` wraps the `execute()` method and provides the following execution scaffolding:

1.  **Create WorkflowRunBlock Record:** Records block execution attempt in the database.
2.  **Browser Screenshot:** Captures a pre-execution screenshot artifact if browser context is available.
3.  **Description Generation:** Asynchronously calls an LLM prompt to produce a human-readable description.
4.  **Exception Handling:** Catches any execution exceptions, records failure state and error messages.
5.  **Output Recording:** Ensures output parameter values are recorded even on failure cases.

Sequence diagram illustrating this flow:

```mermaid
sequenceDiagram
    participant WS as WorkflowService
    participant BS as Block.execute_safe()
    participant DB as Database
    participant AM as ArtifactManager
    participant BE as Block.execute()
    
    WS->>BS: execute_safe(workflow_run_id, ...)
    BS->>DB: create WorkflowRunBlock record
    DB-->>BS: workflow_run_block_id
    
    BS->>BS: fetch browser state
    alt Browser available
        BS->>AM: take fullpage screenshot
        BS->>AM: create screenshot artifact linked to block
    end
    
    BS->>BS: async generate description via LLM
    
    BS->>BE: execute(...)
    alt Success
        BE-->>BS: BlockResult(success=True)
    else Exception
        BS->>DB: update WorkflowRunBlock status failed, failure reason
        BS-->>WS: BlockResult(success=False)
    end
    
    BS-->>WS: BlockResult
```

This design ensures reliable observability and auditable records of block execution attempts.

**Sources:** [skyvern/forge/sdk/workflow/models/block.py:479-567]()

---

## Task-Based Blocks

### BaseTaskBlock Structure and Execution Pattern

`BaseTaskBlock` is the foundation for blocks that generate browser automation tasks. It provides common properties like:

-   `url`: The starting URL
-   `title`: Task title
-   `navigation_goal`: Goal description for navigation
-   `data_extraction_goal`: Goal description for data extraction
-   `data_schema`: JSON Schema of expected data extraction result
-   `error_code_mapping`: Map of error codes to descriptions for semantic reasoning
-   `max_steps_per_run`: Limit on steps executed per invocation
-   `max_retries`: Retry attempts if task fails
-   `totp_identifier`: Identifier for TOTP-based authentication
-   Completion and termination criteria

The execution flow is:

```mermaid
graph TB
    Start["BaseTaskBlock.execute()"]
    Start --> TemplateParams["Format parameters with Jinja2 templates"]
    TemplateParams --> RetryLoop{"Retry loop (current_retry <= max_retries)"}
    
    RetryLoop -->|Yes| CreateTask["Create Task and Step from block"]
    CreateTask --> BrowserState["Acquire or create BrowserState"]
    BrowserState --> ExecuteStep["ForgeAgent.execute_step()"]
    
    ExecuteStep --> StatusCheck{"Check Task Status"}
    StatusCheck -->|Completed| Success["block_result(success=True)"]
    StatusCheck -->|Terminated| Terminated["block_result(terminated)"]
    StatusCheck -->|Failed| RetryCheck{"current_retry < max_retries?"}
    
    RetryCheck -->|Yes| RetryLoop
    RetryCheck -->|No| Failed["block_result(success=False)"]
    
    Success --> End
    Terminated --> End
    Failed --> End
```

This structure manages task lifecycle, retries, and LLM-augmented action planning.

**Sources:** [skyvern/forge/sdk/workflow/models/block.py:577-870]()

---

### Comparison: TaskBlock vs TaskV2Block

| Aspect | TaskBlock | TaskV2Block |
| :-------------------- | :------------------------------------------ | :-------------------------------------------- |
| Target Engine | `RunEngine.skyvern_v1` | `RunEngine.skyvern_v2` |
| Planning Model | Single-shot action plan | Iterative deep thinking and plan refinement |
| Task Type | Creates `Task` entity (legacy V1) | Creates `TaskV2` entity with advanced metadata|
| Workflow Generation | No sub-workflow generation | Supports dynamic workflow generation |
| Reasoning Tracking | Not preserved | Tracks `Thought` objects for analysis |
| Use Cases | Deterministic, step-based automations | Complex, multi-step navigations and logic |

TaskV2 supports a more advanced agent architecture, enabling deep thought loops and iterative execution.

**Sources:** [skyvern/forge/sdk/workflow/models/block.py:872-1155](), [skyvern/services/task_v2_service.py:223-333]()

---

## Control Flow Blocks

### ForLoopBlock

The `ForLoopBlock` facilitates iterating over a collection of values with nested block execution on each iteration.

**Key properties:**

-   `loop_over`: Jinja2 expression that evaluates to the iterable.
-   `loop_blocks`: List of blocks executed inside each iteration.
-   `max_iterations`: Safety limit of max iterations (default: 100).
-   `loop_over_parameter_name`: Optional variable name for current iteration value.

**Execution flow:**

```mermaid
sequenceDiagram
    participant FL as ForLoopBlock
    participant WC as WorkflowRunContext
    participant DB as Database
    participant LB as LoopBlocks
    
    FL->>WC: Evaluate 'loop_over' expression
    WC-->>FL: Returns list of iteration values
    
    loop For each value (indexed i)
        FL->>WC: Set metadata (current_index=i, current_item=value)
        
        loop For each block in loop_blocks
            FL->>LB: execute_safe(parent_block_id=this)
            LB-->>FL: BlockResult
            
            alt Block failed & next_loop_on_failure True
                FL->>FL: Break inner loop, continue outer loop
            else Block failed
                FL->>DB: update WorkflowRunBlock with output collected so far
                FL-->>FL: Return failure BlockResult
            end
        end
        
        FL->>FL: Append output to iteration results
    end
    
    FL->>WC: Register output parameter value with collected iteration results
    FL->>DB: Update WorkflowRunBlock with output parameter
    FL-->>FL: Return success BlockResult
```

**Loop Metadata Provided to Child Blocks in Context:**

| Variable | Type | Description |
| :-------------------------- | :---- | :---------------------------------------- |
| `current_index` | int | Zero-based index of current iteration |
| `current_item` | any | The raw iteration value |
| `current_value` | any | Alias to current item |
| `{label}.current_index` | int | Block-scoped index variable |
| `{label}.current_item` | any | Block-scoped item variable |

This contextual data enables inner blocks to dynamically reference the loop iteration state.

**Sources:** [skyvern/forge/sdk/workflow/models/block.py:2672-2906]()

---

### ConditionalBlock

The `ConditionalBlock` implements if/else branching with Jinja2 boolean expressions per branch.

**Structure:**

-   `branches`: List of branches, each with:
    -   `branch_id`: Unique identifier
    -   `condition`: Jinja2 expression (empty string implies else/default branch)
    -   `label`: Human-readable label
    -   `blocks`: Blocks to execute if condition is true

**Execution policy:**

1.  Evaluate branches sequentially.
2.  First branch with `condition == True` executes its `blocks`.
3.  If none true, else branch (empty condition) executes.
4.  If no else, block executes no blocks and succeeds.

The executed branch's metadata is persisted:
-   `executed_branch_id`
-   `executed_branch_expression`
-   `executed_branch_result`
-   `executed_branch_next_block_label`

This metadata supports traceability and debugging.

**Sources:** [skyvern/forge/sdk/workflow/models/block.py:3555-3696]()

---

## Non-Task Blocks

### CodeBlock

`CodeBlock` enables arbitrary Python code execution inside a controlled sandbox.

**Security checks:**

-   Import whitelist restricts to safe modules: `json`, `re`, `datetime`, `base64`
-   AST parsing to refuse dangerous calls and imports, e.g., file I/O, `os.system`, subprocess, network modules.
-   Code is executed with strict untrusted code safeguards.

**Templating environment:**

-   All workflow parameters and previous block outputs are accessible.
-   Special variables: `workflow_run_id`, `workflow_id`, `workflow_permanent_id`, etc.

**Secrets handling:**

-   CodeBlock is one of the few block types exposing real secret values to templates.
-   Enabled by `include_secrets_in_templates` and its inherent trusted usage.
-   Considered "safe for secrets" alongside `HttpRequestBlock`.

**Sources:** [skyvern/forge/sdk/workflow/models/block.py:3698-3910]()

---

### HttpRequestBlock

Makes configurable HTTP requests with credentials masked on output.

**Configuration includes:**

-   URL, HTTP method (GET, POST, PUT, DELETE, PATCH)
-   Headers, body content (all templated)
-   Follow redirects behavior

**Security:**

-   Output values are sanitized to mask secret values present in the workflow run context.
-   Secrets are never leaked in saved block output or logs.

**Sources:** [skyvern/forge/sdk/workflow/models/block.py:3912-4047]()

---

### TextPromptBlock

Sends a templated textual prompt to an LLM and captures structured or raw responses.

-   Supports optional JSON schema for enforced response structure.
-   Uses a secondary LLM handler by default, can override per block.
-   Enables arbitrary LLM interactions beyond task automations.

**Sources:** [skyvern/forge/sdk/workflow/models/block.py:4049-4142]()

---

## Block Execution Model

### BlockResult Data Structure

Each block's execution returns a `BlockResult` object containing:

| Field | Description |
| :-------------------- | :------------------------------------------- |
| `success` | Boolean indicating block success |
| `failure_reason` | Error message if failed, else `None` |
| `output_parameter` | Output parameter metadata for templating |
| `output_parameter_value` | Actual output data captured |
| `status` | Execution status enum (`completed`, `failed`, etc.) |
| `workflow_run_block_id` | Database ID for this block's run |

Block statuses include: `pending`, `running`, `completed`, `failed`, `terminated`, `canceled`, `timed_out`.

**Sources:** [skyvern/schemas/workflows.py:15-32](), [skyvern/forge/sdk/workflow/models/block.py:208-244]()

---

### Parameter Templating System

Blocks use Jinja2 templating in their parameters to enable dynamic, context-driven values.

**Template resolution flow:**

```mermaid
graph TB
    Param["Block Parameter Value (may contain Jinja)"]
    Param --> HasTemplate{"Contains Jinja syntax?"}
    
    HasTemplate -- No --> UseRaw["Use value as-is"]
    HasTemplate -- Yes --> LoadCtx["Load WorkflowRunContext"]
    
    LoadCtx --> BuildData["Build template data dict"]
    BuildData --> AddWFParams["Add workflow parameters"]
    AddWFParams --> AddSecretsCheck{"include_secrets_in_templates AND is_safe_block?"}
    
    AddSecretsCheck -- Yes --> AddSecrets["Add real secret values"]
    AddSecretsCheck -- No --> AddPlaceholders["Add placeholder secret IDs"]
    
    AddSecrets --> AddBlockMeta["Add block metadata and workflow vars"]
    AddPlaceholders --> AddBlockMeta
    
    AddBlockMeta --> Render["Render Jinja template"]
    Render --> StrictCheck{"Strict mode?"}
    StrictCheck -- Yes --> CheckMissingVars{"Are variables missing?"}
    CheckMissingVars -- Yes --> Error["Raise MissingJinjaVariables exception"]
    CheckMissingVars -- No --> Output["Rendered value"]
    StrictCheck -- No --> Output
```

**Safe blocks for secret injection** are only:
-   `CodeBlock`
-   `HttpRequestBlock`

All other blocks receive masked placeholders for secrets to avoid exposure in LLM prompts.

**Sources:** [skyvern/forge/sdk/workflow/models/block.py:297-408]()

---

### Database Persistence of Block Execution

Each block execution corresponds to a `WorkflowRunBlock` entity stored persistently, including:

| Field | Purpose |
| :-------------------------- | :-------------------------------------------------- |
| `workflow_run_block_id` | Unique run instance ID |
| `workflow_run_id` | Parent workflow run |
| `parent_workflow_run_block_id` | Parent block, for nested executions (loops) |
| `label` | Block label from definition |
| `block_type` | Block type discriminator |
| `status` | Execution status (e.g., completed, failed) |
| `output` | Serialized block output |
| `failure_reason` | Failure message if any |
| `continue_on_failure` | Boolean if workflow should continue on error |
| `task_id` | Linked task ID if applicable |
| `engine` | Run engine used |
| `executed_branch_id` | For ConditionalBlocks: which branch executed |

This facilitates auditing, step replays, and debugging.

**Sources:** [skyvern/forge/sdk/db/models.py:628-686](), [skyvern/forge/sdk/schemas/workflow_runs.py:15-66]()

---

## Block Registration and Instantiation

### Block Type to Class Mapping

The system utilizes Pydantic discriminated unions to deserialize blocks from JSON or YAML into typed models at runtime:

```python
BlockTypeVar = Annotated[
    Union[
        TaskBlock,
        TaskV2Block,
        ActionBlock,
        NavigationBlock,
        ExtractionBlock,
        LoginBlock,
        UploadFileBlock,
        DownloadFileBlock,
        CodeBlock,
        TextPromptBlock,
        ForLoopBlock,
        ConditionalBlock,
        FileParserBlock,
        PdfFillBlock,
        PDFParserBlock,
        SplitPdfBlock,
        WhileLoopBlock,
        WorkflowTriggerBlock,
    ],
    Field(discriminator="block_type")
]
```

The `block_type` discriminator uniquely selects the correct subclass during model parsing.

**Sources:** [skyvern/forge/sdk/workflow/models/block.py:4615-4639]()

---

### YAML Block Type Definitions

Corresponding YAML schema types exist in `skyvern/schemas/workflows.py`. These YAML schemas represent the user-facing workflow syntax and are converted to block models during creation:

```python
BLOCK_YAML_TYPES = Annotated[
    Union[
        TaskBlockYAML,
        TaskV2BlockYAML,
        NavigationBlockYAML,
        ExtractionBlockYAML,
        ForLoopBlockYAML,
        ConditionalBlockYAML,
        CodeBlockYAML,
        TextPromptBlockYAML,
        LoginBlockYAML,
        UploadFileBlockYAML,
        DownloadFileBlockYAML,
        FileParserBlockYAML,
        PdfFillBlockYAML,
        PDFParserBlockYAML,
        SplitPdfBlockYAML,
        WhileLoopBlockYAML,
        WorkflowTriggerBlockYAML,
        ActionBlockYAML,
        HttpRequestBlockYAML,
        SendEmailBlockYAML,
        WaitBlockYAML,
        ValidationBlockYAML,
        HumanInteractionBlockYAML,
        DownloadToS3BlockYAML,
        UploadToS3BlockYAML,
    ],
    Field(discriminator="block_type"),
]
```

This architecture cleanly separates input syntax parsing from internal runtime models.

**Sources:** [skyvern/schemas/workflows.py:656-679]()

---

## Integration with Workflow Execution

### Executing Blocks within the Workflow

The `WorkflowService` runs blocks in ` _execute_workflow_blocks()`, orchestrating control flow, caching, failure management, and output recording.

```mermaid
graph TB
    Start["_execute_workflow_blocks()"]
    Start --> LoadBlocks["Load blocks from workflow definition"]
    LoadBlocks --> StartMode{"Script mode or block_labels provided?"}
    
    StartMode -->|Script| LoadScript["Load script, execute blocks sequentially"]
    StartMode -->|Agent| FindStart["Determine start block label"]
    
    FindStart --> LoopBlock["While current block exists"]
    LoopBlock --> CacheCheck{"Is block in cache?"}
    
    CacheCheck -->|Yes| UseCache["Use cached BlockResult"]
    CacheCheck -->|No| RunBlock["Call block.execute_safe()"]
    
    RunBlock --> CheckSuccess{"BlockResult.success?"}
    CheckSuccess -->|Yes| RecordOutput["Record in workflow context"]
    CheckSuccess -->|No| FailureHandle{"continue_on_failure?"}
    
    FailureHandle -->|Yes| RecordOutput
    FailureHandle -->|No| FailWorkflow["Mark workflow failed, exit"]
    
    RecordOutput --> FinallyCheck{"Finally block configured?"}
    FinallyCheck -->|Yes| CacheFinally["Cache finally block for later"]
    FinallyCheck -->|No| NextBlock["Move to next_block_label"]
    
    NextBlock --> LoopBlock
    
    UseCache --> RecordOutput
    CacheFinally --> NextBlock
    FailWorkflow --> End["Exit workflow execution"]
    
    LoopBlock -->|No more blocks| RunFinally["Run finally block if any"]
    RunFinally --> End
```

This ensures blocks execute in sequence or via scripts, with caching and control flows honored.

**Sources:** [skyvern/forge/sdk/workflow/service.py:1105-1381]()

---

## Summary

The Skyvern Block Type System provides:

-   **Unified Abstraction:** Blocks encapsulate diverse workflow operations with common interface contracts.
-   **Control Flow Constructs:** Support for loops, conditionals, and branching enables non-linear workflows.
-   **Parameterization & Context:** Jinja2 templating facilitates dynamic block behavior based on runtime state.
-   **Task Execution Models:** Supports both legacy and modern task engines with iterative deep reasoning.
-   **Security:** Stringent secret masking and sandboxing for code blocks prevent leakage.
-   **Persistence:** Every block execution is durably recorded for audit and retry.
-   **Extensibility & Safety:** New block types can be added with strong type safety and execution wrappers.

This modular system enables flexible, powerful AI-assisted browser automation in Skyvern workflows.

**Sources:**
- [skyvern/forge/sdk/workflow/models/block.py]()
- [skyvern/schemas/workflows.py]()
- [skyvern/forge/sdk/workflow/service.py]()

---

# Page: Parameter and Context Management

# Parameter and Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skyvern/forge/sdk/api/aws.py](skyvern/forge/sdk/api/aws.py)
- [skyvern/forge/sdk/copilot/request_slots.py](skyvern/forge/sdk/copilot/request_slots.py)
- [skyvern/forge/sdk/db/agent_db_test.py](skyvern/forge/sdk/db/agent_db_test.py)
- [skyvern/forge/sdk/db/id.py](skyvern/forge/sdk/db/id.py)
- [skyvern/forge/sdk/db/models.py](skyvern/forge/sdk/db/models.py)
- [skyvern/forge/sdk/db/repositories/workflow_parameters.py](skyvern/forge/sdk/db/repositories/workflow_parameters.py)
- [skyvern/forge/sdk/db/utils.py](skyvern/forge/sdk/db/utils.py)
- [skyvern/forge/sdk/executor/async_executor.py](skyvern/forge/sdk/executor/async_executor.py)
- [skyvern/forge/sdk/routes/agent_protocol.py](skyvern/forge/sdk/routes/agent_protocol.py)
- [skyvern/forge/sdk/schemas/task_v2.py](skyvern/forge/sdk/schemas/task_v2.py)
- [skyvern/forge/sdk/schemas/tasks.py](skyvern/forge/sdk/schemas/tasks.py)
- [skyvern/forge/sdk/services/bitwarden.py](skyvern/forge/sdk/services/bitwarden.py)
- [skyvern/forge/sdk/workflow/context_manager.py](skyvern/forge/sdk/workflow/context_manager.py)
- [skyvern/forge/sdk/workflow/models/block.py](skyvern/forge/sdk/workflow/models/block.py)
- [skyvern/forge/sdk/workflow/models/parameter.py](skyvern/forge/sdk/workflow/models/parameter.py)
- [skyvern/forge/sdk/workflow/models/workflow.py](skyvern/forge/sdk/workflow/models/workflow.py)
- [skyvern/forge/sdk/workflow/service.py](skyvern/forge/sdk/workflow/service.py)
- [skyvern/schemas/runs.py](skyvern/schemas/runs.py)
- [skyvern/services/block_service.py](skyvern/services/block_service.py)
- [skyvern/services/run_service.py](skyvern/services/run_service.py)
- [skyvern/services/task_v1_service.py](skyvern/services/task_v1_service.py)
- [skyvern/services/task_v2_service.py](skyvern/services/task_v2_service.py)
- [skyvern/services/workflow_service.py](skyvern/services/workflow_service.py)
- [tests/unit/test_aws_client_ttl.py](tests/unit/test_aws_client_ttl.py)
- [tests/unit/test_bitwarden_login.py](tests/unit/test_bitwarden_login.py)
- [tests/unit/test_bitwarden_null_credentials.py](tests/unit/test_bitwarden_null_credentials.py)
- [tests/unit/test_exception_messages.py](tests/unit/test_exception_messages.py)
- [tests/unit/test_task_run_status_sync.py](tests/unit/test_task_run_status_sync.py)
- [tests/unit/test_workflow_copilot_completion_criteria_schema.py](tests/unit/test_workflow_copilot_completion_criteria_schema.py)
- [tests/unit/test_workflow_onepassword_errors.py](tests/unit/test_workflow_onepassword_errors.py)
- [tests/unit/workflow/test_bitwarden_email_auth_fallback.py](tests/unit/workflow/test_bitwarden_email_auth_fallback.py)

</details>





This page documents Skyvern's parameter and context management system, which enables workflow definitions to accept inputs, reference execution state, and pass data between blocks. This system is central to making workflows dynamic and reusable.

For information about workflow orchestration and block execution, see [Block Type System](#5.2). For details on database schema, see [Workflow Execution Service](#5.1).

---

## Overview

The parameter and context management system consists of three primary components:

1. **Parameter Definitions** - Type system for declaring workflow inputs, secrets, and outputs
2. **WorkflowRunContext** - Runtime state manager that tracks parameter values during execution
3. **Template Resolution** - Jinja2-based system for referencing parameters in block configurations

Parameters flow through the system as follows: workflow definitions declare parameters, workflow runs instantiate them with values, and blocks resolve templated references to parameters during execution.

**Sources:** [skyvern/forge/sdk/workflow/models/parameter.py:1-132](), [skyvern/forge/sdk/workflow/context_manager.py:1-150]()

---

## Parameter Type Hierarchy

### Parameter Types Overview

```mermaid
graph TD
    Parameter["Parameter (Abstract Base)"]
    Parameter --> WorkflowParameter["WorkflowParameter<br/>User-supplied input"]
    Parameter --> ContextParameter["ContextParameter<br/>Calculated from context"]
    Parameter --> OutputParameter["OutputParameter<br/>Block output"]
    Parameter --> SecretParams["Secret/Credential Parameters"]
    
    SecretParams --> AWSSecretParameter["AWSSecretParameter<br/>AWS Secrets Manager"]
    SecretParams --> AzureSecretParameter["AzureSecretParameter<br/>Azure Key Vault"]
    SecretParams --> BitwardenLogin["BitwardenLoginCredentialParameter<br/>Username/Password"]
    SecretParams --> BitwardenCC["BitwardenCreditCardDataParameter<br/>Credit Card Data"]
    SecretParams --> BitwardenSI["BitwardenSensitiveInformationParameter<br/>Identity Fields"]
    SecretParams --> OnePassword["OnePasswordCredentialParameter<br/>1Password Integration"]
    SecretParams --> AzureVault["AzureVaultCredentialParameter<br/>Azure Vault"]
    SecretParams --> CredParam["CredentialParameter<br/>Generic Credential"]
```

### Parameter Type Enumeration

The `ParameterType` enum defines all supported parameter types:

| Type | Enum Value | Purpose |
|------|------------|---------|
| Workflow | `workflow` | User-provided input values |
| Context | `context` | Runtime-calculated values (e.g., previous outputs) |
| Output | `output` | Block execution results |
| AWS Secret | `aws_secret` | AWS Secrets Manager integration |
| Azure Secret | `azure_secret` | Azure Key Vault integration |
| Bitwarden Login | `bitwarden_login_credential` | Username/password credentials |
| Bitwarden Sensitive Info | `bitwarden_sensitive_information` | Identity/personal information |
| Bitwarden Credit Card | `bitwarden_credit_card_data` | Payment card details |
| OnePassword | `onepassword` | 1Password vault integration |
| Azure Vault Credential | `azure_vault_credential` | Azure-specific credential vault |
| Credential | `credential` | Generic credential storage |

**Sources:** [skyvern/forge/sdk/workflow/models/parameter.py:20-63]()

### WorkflowParameter

`WorkflowParameter` represents user-supplied inputs to a workflow. These are declared in the workflow definition and must be provided (or have defaults) when creating a workflow run.

Key fields include:
- `workflow_parameter_id`: Primary key string ID
- `workflow_parameter_type`: Enum type (e.g., `WORKFLOW`, `CREDENTIAL_ID`)
- `key`: Parameter key name (string)
- `description`: Optional description
- `default_value`: Optional string default value

`WorkflowParameterType` includes:
- `WORKFLOW` — User-facing string/JSON inputs
- `CREDENTIAL_ID` — References stored credentials by ID for secret parameter types

**Sources:** [skyvern/forge/sdk/workflow/models/parameter.py:90-130](), [skyvern/forge/sdk/db/models.py:341-357]()

### ContextParameter

`ContextParameter` represents parameters whose values are calculated or retrieved dynamically from the workflow run context or environment at runtime. They do not have fixed values at run start but can reference previous block outputs or external context.

These often specify a `source` key to indicate their derivation method and provide dynamic context during block execution.

**Sources:** [skyvern/forge/sdk/workflow/models/parameter.py:135-188]()

### OutputParameter

`OutputParameter` represents parameters that capture block execution outputs. Each block's results are stored in associated output parameters keyed by the block label.

Key fields:
- `output_parameter_id`: Primary key string ID
- `key`: Parameter key name (e.g., `{block_label}_output`)
- `description`: Optional description
- `workflow_id`: Associated workflow ID

During runtime, values for these parameters are stored in `WorkflowRunOutputParameterModel` records linked to specific workflow runs.

**Sources:** [skyvern/forge/sdk/workflow/models/parameter.py:190-204](), [skyvern/forge/sdk/db/models.py:359-375]()

---

## WorkflowRunContext Architecture

### Context Manager Overview

```mermaid
graph TB
    WorkflowRunContext["WorkflowRunContext<br/>Central state manager"]
    
    WorkflowRunContext --> Parameters["parameters: dict[str, PARAMETER_TYPE]<br/>Parameter definitions"]
    WorkflowRunContext --> Values["values: dict[str, Any]<br/>Parameter values"]
    WorkflowRunContext --> Secrets["secrets: dict[str, Any]<br/>Secret values (obfuscated keys)"]
    WorkflowRunContext --> BlocksMeta["blocks_metadata: dict[str, BlockMetadata]<br/>Per-block execution data"]
    WorkflowRunContext --> AWSClient["_aws_client: AsyncAWSClient<br/>AWS integration"]
    
    Parameters --> ParamRegistration["register_*_parameter_value()<br/>Add parameters to context"]
    Values --> ValueAccess["get_value() / set_value()<br/>Access parameter data"]
    Secrets --> SecretRes["get_original_secret_value_or_none()<br/>Resolve obfuscated secrets"]
    BlocksMeta --> MetaUpdate["update_block_metadata()<br/>Track block state"]
```

The `WorkflowRunContext` class is the central orchestrator for parameter and context management. It initializes at the start of a workflow run and maintains the runtime state of all parameters, secrets, and block metadata.

It supports:

- Registration of workflow, secret, and output parameters along with their values
- Secret resolution and obfuscation (e.g., replacement with placeholder IDs)
- Accessors for parameter values with secret masking
- Context propagation of block outputs and metadata
- Integration with AWS, Bitwarden, Azure, and 1Password vaults for secret fetching

**Sources:** [skyvern/forge/sdk/workflow/context_manager.py:84-237]()

### Context Initialization Flow

```mermaid
sequenceDiagram
    participant WFS as WorkflowService
    participant WCM as WorkflowContextManager
    participant WRC as WorkflowRunContext
    participant DB as AgentDB
    participant AWS as AsyncAWSClient
    participant BW as BitwardenService
    
    WFS->>WCM: initialize_workflow_run_context()
    WCM->>DB: get_workflow_run_parameters()
    DB-->>WCM: WorkflowParameter + WorkflowRunParameter tuples
    
    WCM->>WRC: WorkflowRunContext.init()
    
    loop For each workflow parameter
        WRC->>WRC: register parameter & value
    end
    
    loop For each output parameter
        WRC->>WRC: register output parameter (no value yet)
    end
    
    loop For each secret parameter
        alt AWS Secret
            WRC->>AWS: get_secret()
            AWS-->>WRC: secret value
        else Bitwarden Login
            WRC->>BW: get_secret_value_from_url()
            BW-->>WRC: username/password/totp
        else Credential Parameter
            WRC->>DB: get_credential()
            DB-->>WRC: credential data
        end
        WRC->>WRC: Store with obfuscated key
    end
    
    WRC->>WRC: Check if secrets should be in templates
    WRC-->>WCM: Initialized context
```

**Sources:** [skyvern/forge/sdk/workflow/context_manager.py:88-155](), [skyvern/forge/sdk/workflow/service.py:584-622]()

### Key Context Methods

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `get_parameter(key)` | Retrieve parameter definition by key | `Parameter` (or subclass) |
| `get_value(key)` | Get parameter value (secret values obfuscated) | `Any` |
| `has_parameter(key)` | Check if parameter key exists | `bool` |
| `has_value(key)` | Check if value exists for key | `bool` |
| `set_value(key, value)` | Set parameter value | None |
| `update_block_metadata(label, metadata)` | Update block-specific metadata | None |
| `get_block_metadata(label)` | Retrieve block metadata dict | `BlockMetadata` |
| `get_original_secret_value_or_none(secret_id)` | Resolve obfuscated secret to cleartext | `Any` or None |

These methods allow runtime operations to access parameter values safely, update execution state, and resolve secrets when needed.

**Sources:** [skyvern/forge/sdk/workflow/context_manager.py:177-235]()

---

## Parameter Resolution Flow

### Workflow Run Parameter Creation

When a workflow run is created via the API, workflow parameters declared in the workflow definition are instantiated with values coming either from the user request or from default workflow parameter values.

```mermaid
sequenceDiagram
    participant API as REST API
    participant WFS as WorkflowService
    participant DB as AgentDB
    
    API->>WFS: setup_workflow_run(request_id, workflow_request)
    WFS->>DB: get_workflow_by_permanent_id()
    DB-->>WFS: Workflow with parameters
    
    WFS->>DB: create_workflow_run()
    DB-->>WFS: WorkflowRun
    
    WFS->>DB: get_workflow_parameters(workflow_id)
    DB-->>WFS: List[WorkflowParameter]
    
    loop For each WorkflowParameter
        alt Value in request.data
            WFS->>WFS: Use provided value
        else Default value exists
            WFS->>WFS: Use default_value
        else No value
            WFS->>WFS: Raise MissingValueForParameter
        end
        
        WFS->>DB: create_workflow_run_parameter()
        DB-->>WFS: WorkflowRunParameter
    end
```

This ensures parameters are concretely instantiated before execution.

**Sources:** [skyvern/forge/sdk/workflow/service.py:370-501](), [skyvern/forge/sdk/db/repositories/workflow_parameters.py:10-30]()

### Template Resolution in Blocks

Blocks reference parameters and outputs via Jinja2 templates. The resolution process is:

```mermaid
graph LR
    Template["Template String<br/>'Navigate to {{url}}'"]
    
    Template --> ParseJinja["jinja_sandbox_env.from_string()"]
    ParseJinja --> BuildContext["Build template_data dict"]
    
    BuildContext --> AddParams["Add parameter values"]
    BuildContext --> AddSecrets["Add secrets if enabled"]
    BuildContext --> AddBlockMeta["Add block metadata"]
    BuildContext --> AddSpecial["Add special variables:<br/>current_index, current_item,<br/>workflow_run_id, etc."]
    
    AddSpecial --> Render["template.render(template_data)"]
    Render --> Result["Resolved String<br/>'Navigate to https://example.com'"]
```

Key template variables include:

- Workflow parameters and their current values
- Outputs from previous blocks (accessible by label and `{label}_output` keys)
- Current block metadata attributes
- Loop variables in ForLoop blocks (`current_index`, `current_item`, `current_value`)
- Workflow metadata such as `workflow_title`, `workflow_id`, `workflow_permanent_id`, `workflow_run_id`
- Secret values exposed only if the `CODE_BLOCK_ENABLED` feature flag is active

The method `format_block_parameter_template_from_workflow_run_context()` implements this resolution, including error handling for missing variables.

**Sources:** [skyvern/forge/sdk/workflow/models/block.py:203-274](), [skyvern/forge/sdk/workflow/context_manager.py:208-217]()

### Reserved Parameter Keys

To avoid collisions in template variable names, the following keys are reserved and cannot be declared as workflow parameter keys:

```python
RESERVED_PARAMETER_KEYS = [
    "current_item",
    "current_value",
    "current_index",
    "workflow_title",
    "workflow_id",
    "workflow_permanent_id",
    "workflow_run_id",
]
```

**Sources:** [skyvern/forge/sdk/workflow/models/parameter.py:11-19]()

---

## Secret and Credential Management

### Secret Parameter Flow

Secrets are managed by replacing real secret values with obfuscated placeholders injected into the parameter values used in templates. At runtime, when the agent or action needs to use a secret, these placeholders are resolved back to the actual secret values.

```mermaid
graph TB
    SecretParam["Secret Parameter Definition<br/>(e.g., BitwardenLoginCredentialParameter)"]
    
    SecretParam --> Register["register_bitwarden_login_credential_parameter_value()"]
    Register --> Fetch["Fetch from Bitwarden/AWS/Azure"]
    Fetch --> Obfuscate["Generate random secret IDs<br/>placeholder_xyz123_username"]
    
    Obfuscate --> StoreSecret["secrets dict:<br/>'placeholder_xyz123_username' → 'john@example.com'"]
    Obfuscate --> StoreValue["values dict:<br/>'my_credential' → {'username': 'placeholder_xyz123_username', 'password': 'placeholder_xyz123_password'}"]
    
    StoreValue --> Template["Template: {{my_credential.username}}"]
    Template --> Resolve["Resolves to: 'placeholder_xyz123_username'"]
    
    Resolve --> NavigationPayload["Sent in navigation_payload"]
    NavigationPayload --> Agent["ForgeAgent receives placeholder"]
    Agent --> Lookup["get_original_secret_value_or_none()"]
    Lookup --> RealValue["Returns: 'john@example.com'"]
```

This abstraction ensures secret values are never directly exposed in logs, APIs, or workflow definitions.

**Sources:** [skyvern/forge/sdk/workflow/context_manager.py:270-470]()

### Credential Parameter Types and Resolution

#### AWSSecretParameter

- Integrates AWS Secrets Manager storing secrets under a key.
- Key field: `aws_key` identifies the secret.
- Secrets are fetched asynchronously via `AsyncAWSClient.get_secret()`.
- The secret JSON is parsed, placeholder IDs generated, and stored in `values` and `secrets`.

#### BitwardenLoginCredentialParameter

- Uses Bitwarden vault integration to fetch username/password credentials.
- Fields include Bitwarden client secrets as AWS secret keys for authentication, collection and item IDs for retrieving items.
- URL parameter keys can be provided to dynamically select secrets matching the URL context.
- Extracted fields include username, password, and optional TOTP secrets.
- Placeholders and secret values are managed as described above.

#### CredentialParameter (Generic Vault-Supported Credential)

- Supports generic credential references via `credential_id`.
- At runtime resolves tenant-specific credentials, may fetch from Bitwarden, 1Password, or Azure vaults.
- Unified interface abstracts vault-specific credential fetching and placeholder management.

**Sources:**  
- AWSSecretParameter: [skyvern/forge/sdk/workflow/models/parameter.py:55-72](), [skyvern/forge/sdk/workflow/context_manager.py:379-412]()  
- BitwardenLoginCredentialParameter: [skyvern/forge/sdk/workflow/models/parameter.py:87-141](), [skyvern/forge/sdk/workflow/context_manager.py:429-536]()  
- CredentialParameter: [skyvern/forge/sdk/workflow/models/parameter.py:225-237](), [skyvern/forge/sdk/workflow/context_manager.py:284-325]()

### TOTP Handling

Time-based One-Time Password (TOTP) secrets encountered in credentials are specially parsed and stored. The system:

1. Parses TOTP URI strings using `normalize_totp_config()`.
2. Stores TOTP secrets separately with marker keys such as `{placeholder_id}_totp`.
3. Marks placeholders with `"BW_TOTP"` (for Bitwarden sourced TOTP).
4. Runtime code (e.g., `ForgeAgent`) generates 6-digit TOTP codes dynamically via `generate_totp_code()`.

This avoids exposing raw TOTP secret strings in template expansions or logs.

**Sources:** [skyvern/forge/sdk/workflow/context_manager.py:314-321](), [skyvern/forge/sdk/services/credentials.py:20-45]()

---

## Database Persistence

### Parameter Models and Relationships

```mermaid
erDiagram
    WorkflowModel ||--o{ WorkflowParameterModel : "has"
    WorkflowModel ||--o{ OutputParameterModel : "has"
    WorkflowModel ||--o{ AWSSecretParameterModel : "has"
    WorkflowModel ||--o{ BitwardenLoginCredentialParameterModel : "has"
    WorkflowModel ||--o{ BitwardenSensitiveInformationParameterModel : "has"
    WorkflowModel ||--o{ BitwardenCreditCardDataParameterModel : "has"
    WorkflowModel ||--o{ OnePasswordCredentialParameterModel : "has"
    WorkflowModel ||--o{ AzureVaultCredentialParameterModel : "has"
    WorkflowModel ||--o{ CredentialParameterModel : "has"
    
    WorkflowRunModel ||--o{ WorkflowRunParameterModel : "instantiates"
    WorkflowRunModel ||--o{ WorkflowRunOutputParameterModel : "produces"
    
    WorkflowParameterModel ||--o{ WorkflowRunParameterModel : "instantiated_as"
    OutputParameterModel ||--o{ WorkflowRunOutputParameterModel : "instantiated_as"
    
    WorkflowParameterModel {
        string workflow_parameter_id PK
        string workflow_parameter_type
        string key
        string description
        string workflow_id FK
        string default_value
    }
    
    WorkflowRunParameterModel {
        string workflow_run_id PK
        string workflow_parameter_id PK
        json value
    }
    
    OutputParameterModel {
        string output_parameter_id PK
        string key
        string description
        string workflow_id FK
    }
    
    WorkflowRunOutputParameterModel {
        string workflow_run_id PK
        string output_parameter_id PK
        json value
    }
```

This diagram shows how workflow parameter models relate to workflow run instances holding concrete parameter values.

**Sources:** [skyvern/forge/sdk/db/models.py:340-486]()

### Database Operations

- **Creating Workflow Parameters**: Uses `generate_workflow_parameter_id()` to create `WorkflowParameterModel` entries.
- **Creating Workflow Run Parameters**: Uses `generate_workflow_run_id()` to instantiate run-specific parameter values linked to a workflow run.
- **Creating/Updating Output Parameters**: Output parameters' runtime values are created or updated via `generate_output_parameter_id()`.

Output parameters are typically updated by `Block.record_output_parameter_value()` after a block finishes execution.

**Sources:** [skyvern/forge/sdk/db/id.py:73](), [skyvern/forge/sdk/db/id.py:77](), [skyvern/forge/sdk/db/id.py:50](), [skyvern/forge/sdk/workflow/models/block.py:152-171]()

### Secret Parameter Storage

Secret parameters are stored in specialized tables per vault type (e.g., AWS, Bitwarden) and **not** in `WorkflowRunParameterModel`. Their values are fetched live via vault clients during `WorkflowRunContext` initialization.

Only obfuscated placeholders appear in workflow parameters' `values`, never the raw secrets.

**Sources:** [skyvern/forge/sdk/workflow/service.py:451-477](), [skyvern/forge/sdk/workflow/context_manager.py:117-141]()

---

## Template System Details

### Jinja2 Environment Configuration

Skyvern uses a secure Jinja2 sandbox environment to resolve templates safely:

- If `settings.WORKFLOW_TEMPLATING_STRICTNESS` is `"strict"`, it uses `StrictUndefined` to cause template evaluation errors on missing variables.
- Otherwise, defaults to permissive sandbox environment.

This strictness influences runtime errors raised on invalid templates during block parameter formatting.

**Sources:** [skyvern/forge/sdk/workflow/models/block.py:100-103](), [skyvern/forge/sdk/workflow/models/block.py:267-272]()

### Template Data Construction

When resolving templates, data merged into the template environment includes:

```mermaid
graph TD
    TemplateData["template_data: dict"]
    
    WRCValues["workflow_run_context.values<br/>(all parameter values)"] --> TemplateData
    Secrets["workflow_run_context.secrets<br/>(if CODE_BLOCK_ENABLED)"] --> TemplateData
    BlockMeta["workflow_run_context.get_block_metadata(label)<br/>(current block metadata)"] --> TemplateData
    BlockOutputs["Existing values with label key<br/>(previous block outputs)"] --> TemplateData
    
    TemplateData --> AddSpecial["Add special variables"]
    AddSpecial --> ForLoopVars["current_index, current_item, current_value"]
    AddSpecial --> WorkflowVars["workflow_title, workflow_id,<br/>workflow_permanent_id, workflow_run_id"]
    
    ForLoopVars --> Render["template.render(template_data)"]
    WorkflowVars --> Render
```

- All parameter values from the context are available by key.
- Secrets are made available only when `CODE_BLOCK_ENABLED` is active.
- Block metadata fields for the current block label can be referenced using dot notation.
- For loops inject `current_index`, `current_item`, and `current_value`.
- Workflow metadata fields provide static context values.

**Sources:** [skyvern/forge/sdk/workflow/models/block.py:211-265]()

### Credential Template Expansion

When `CODE_BLOCK_ENABLED` is enabled and credentials are present in templates, the system augments credential entries with "real" fields:

```python
# For example, the "my_credential" parameter with placeholders:
# {
#   "username": "placeholder_abc_username",
#   "password": "placeholder_def_password"
# }
#
# The context adds:
template_data["my_credential_real_username"] = "john@example.com"  # actual username
template_data["my_credential_real_password"] = "secretpass123"     # actual password
```

This allows code blocks to directly access real credential fields without resolving placeholders manually.

**Sources:** [skyvern/forge/sdk/workflow/models/block.py:216-235]()

### Missing Variable Detection

The utility function `get_missing_variables()` analyzes Jinja2 template ASTs to find undeclared or missing variables relative to the provided data context.

It handles nested attributes and ensures that missing variables produce comprehensible errors by raising `MissingJinjaVariables`.

**Sources:** [skyvern/utils/templating.py:10-38]()

---

## Parameter Lifecycle Summary

```mermaid
graph TB
    Define["1. Define Parameters<br/>WorkflowParameter, OutputParameter,<br/>Secret Parameters in workflow_definition"]
    
    Create["2. Create Workflow Run<br/>Instantiate WorkflowRunParameterModel<br/>with values from request or defaults"]
    
    Init["3. Initialize Context<br/>WorkflowRunContext.init()<br/>Register all parameters and fetch secrets"]
    
    Exec["4. Execute Blocks<br/>format_block_parameter_template_from_workflow_run_context()<br/>Resolve templates before block execution"]
    
    Record["5. Record Outputs<br/>Block.record_output_parameter_value()<br/>Create WorkflowRunOutputParameterModel"]
    
    Next["6. Next Block<br/>Previous outputs available as parameters<br/>Update block_metadata for references"]
    
    Define --> Create
    Create --> Init
    Init --> Exec
    Exec --> Record
    Record --> Next
    Next --> Exec
```

1. **Define**: Parameters defined in the workflow schema with distinct types: workflow inputs, secrets, output parameters.
2. **Create**: Workflow run instantiates parameters with concrete values (user input, defaults).
3. **Init**: WorkflowRunContext initializes, registers parameters, fetches secrets from vaults.
4. **Execute**: Blocks resolve parameters using Jinja2 templates against the WorkflowRunContext.
5. **Record**: Block outputs get persisted as output parameters for future reference.
6. **Next**: Next block uses previous outputs and context to continue execution.

**Sources:** [skyvern/forge/sdk/workflow/service.py:370-700](), [skyvern/forge/sdk/workflow/context_manager.py:58-155](), [skyvern/forge/sdk/workflow/models/block.py:203-274]()

---

# Summary

Skyvern's parameter and context management layer implements a sophisticated system enabling workflows to define varied parameter types—including user inputs, context-driven values, outputs, and secrets—then instantiate and manage these at runtime securely and flexibly. It relies on extensible Pydantic parameter models, a centralized `WorkflowRunContext` for state tracking and secret obfuscation, and a sandboxed Jinja2 environment to resolve parameter templates contextually during block execution. Secrets management integrates deeply with vaults such as AWS, Bitwarden, Azure, and 1Password, ensuring secure handling and runtime resolution of sensitive data.

This system underpins workflow dynamism, data flow, and secure execution in Skyvern's AI-powered browser automation platform.

**Sources:**  
- Parameter and context models: [skyvern/forge/sdk/workflow/models/parameter.py]()  
- Context manager implementation: [skyvern/forge/sdk/workflow/context_manager.py]()  
- Workflow execution service integration: [skyvern/forge/sdk/workflow/service.py]()  
- Block templating and execution: [skyvern/forge/sdk/workflow/models/block.py]()  
- Secret vault service (Bitwarden): [skyvern/forge/sdk/services/bitwarden.py]()

---

# Page: Task Execution Models

# Task Execution Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [site_fixtures/code_host/README.md](site_fixtures/code_host/README.md)
- [site_fixtures/code_host/index.html](site_fixtures/code_host/index.html)
- [skyvern-frontend/src/routes/runs/runViewTabBasePath.test.ts](skyvern-frontend/src/routes/runs/runViewTabBasePath.test.ts)
- [skyvern-frontend/src/routes/runs/runViewTabBasePath.ts](skyvern-frontend/src/routes/runs/runViewTabBasePath.ts)
- [skyvern-frontend/src/routes/runs/runViewTabsNavigation.test.tsx](skyvern-frontend/src/routes/runs/runViewTabsNavigation.test.tsx)
- [skyvern/forge/prompts/skyvern/extract-action-dynamic.j2](skyvern/forge/prompts/skyvern/extract-action-dynamic.j2)
- [skyvern/forge/prompts/skyvern/task_v2.j2](skyvern/forge/prompts/skyvern/task_v2.j2)
- [skyvern/forge/prompts/skyvern/task_v2_check_completion.j2](skyvern/forge/prompts/skyvern/task_v2_check_completion.j2)
- [skyvern/forge/prompts/skyvern/task_v2_summary.j2](skyvern/forge/prompts/skyvern/task_v2_summary.j2)
- [skyvern/forge/sdk/copilot/reached_download_target.py](skyvern/forge/sdk/copilot/reached_download_target.py)
- [skyvern/forge/sdk/db/id.py](skyvern/forge/sdk/db/id.py)
- [skyvern/forge/sdk/db/models.py](skyvern/forge/sdk/db/models.py)
- [skyvern/forge/sdk/db/utils.py](skyvern/forge/sdk/db/utils.py)
- [skyvern/forge/sdk/encrypt/bootstrap.py](skyvern/forge/sdk/encrypt/bootstrap.py)
- [skyvern/forge/sdk/executor/async_executor.py](skyvern/forge/sdk/executor/async_executor.py)
- [skyvern/forge/sdk/routes/agent_protocol.py](skyvern/forge/sdk/routes/agent_protocol.py)
- [skyvern/forge/sdk/schemas/task_v2.py](skyvern/forge/sdk/schemas/task_v2.py)
- [skyvern/forge/sdk/schemas/tasks.py](skyvern/forge/sdk/schemas/tasks.py)
- [skyvern/forge/sdk/workflow/context_manager.py](skyvern/forge/sdk/workflow/context_manager.py)
- [skyvern/forge/sdk/workflow/models/block.py](skyvern/forge/sdk/workflow/models/block.py)
- [skyvern/forge/sdk/workflow/models/parameter.py](skyvern/forge/sdk/workflow/models/parameter.py)
- [skyvern/forge/sdk/workflow/models/workflow.py](skyvern/forge/sdk/workflow/models/workflow.py)
- [skyvern/forge/sdk/workflow/service.py](skyvern/forge/sdk/workflow/service.py)
- [skyvern/forge/taskv3/engine.py](skyvern/forge/taskv3/engine.py)
- [skyvern/forge/taskv3/loop.py](skyvern/forge/taskv3/loop.py)
- [skyvern/forge/taskv3/tools.py](skyvern/forge/taskv3/tools.py)
- [skyvern/schemas/runs.py](skyvern/schemas/runs.py)
- [skyvern/services/block_service.py](skyvern/services/block_service.py)
- [skyvern/services/run_service.py](skyvern/services/run_service.py)
- [skyvern/services/task_v1_service.py](skyvern/services/task_v1_service.py)
- [skyvern/services/task_v2_service.py](skyvern/services/task_v2_service.py)
- [skyvern/services/workflow_service.py](skyvern/services/workflow_service.py)
- [skyvern/utils/prompt_truncation.py](skyvern/utils/prompt_truncation.py)
- [tests/unit/browser_extension/test_broker_server.py](tests/unit/browser_extension/test_broker_server.py)
- [tests/unit/fixtures/copilot/sky_14419_code_host_collapsed_2fa_structured.json](tests/unit/fixtures/copilot/sky_14419_code_host_collapsed_2fa_structured.json)
- [tests/unit/test_aes_fallback_decrypt.py](tests/unit/test_aes_fallback_decrypt.py)
- [tests/unit/test_copilot_code_artifact_metadata_violations.py](tests/unit/test_copilot_code_artifact_metadata_violations.py)
- [tests/unit/test_extract_action_dialog_messages_render.py](tests/unit/test_extract_action_dialog_messages_render.py)
- [tests/unit/test_extract_action_open_tabs_context.py](tests/unit/test_extract_action_open_tabs_context.py)
- [tests/unit/test_extract_actions_ceiling.py](tests/unit/test_extract_actions_ceiling.py)
- [tests/unit/test_prompt_truncation.py](tests/unit/test_prompt_truncation.py)
- [tests/unit/test_task_v2_failure_deliverable.py](tests/unit/test_task_v2_failure_deliverable.py)
- [tests/unit/test_task_v2_navigate_extracted_data.py](tests/unit/test_task_v2_navigate_extracted_data.py)
- [tests/unit/test_task_v2_summary_envelope.py](tests/unit/test_task_v2_summary_envelope.py)
- [tests/unit/test_taskv3_loop.py](tests/unit/test_taskv3_loop.py)
- [tests/unit/test_taskv3_tools.py](tests/unit/test_taskv3_tools.py)

</details>



## Purpose and Scope

This document describes the two primary task execution models in Skyvern: **Task V1** (step-by-step sequential execution) and **Task V2** (also known as *Cruise*, agentic iterative planning). It explains their core data structures, execution lifecycles, key service implementations, the autonomous planning cycle for TaskV2, and how these models integrate with the workflow system. For workflow orchestration details and database schema specifics, see sections [Workflow Execution Service](#5.1) and [Database Schema and Persistence](#5.5).

---

## Execution Model Overview

Skyvern supports two primary models for task execution that cater to distinct automation needs:

| Model      | Approach              | LLM Strategy              | Use Case                                      |
|------------|-----------------------|---------------------------|-----------------------------------------------|
| **Task V1**| Deterministic steps   | Single-shot action list    | Known workflows with fixed navigation and steps |
| **Task V2**| Agentic iterative planning (Cruise) | Dynamic block generation with goal checking | Adaptive tasks requiring exploration and replanning |

- **Task V1** calls the LLM once per step to generate an action sequence, then executes these actions sequentially with retry logic [skyvern/forge/sdk/executor/async_executor.py:67]().
- **Task V2** iteratively plans and executes workflow blocks driven by LLM-generated plans, checking for goal completion or termination after each iteration [skyvern/services/task_v2_service.py:100-110]().

---

## Task V1 Data Model

### Core Schema

The Task V1 data model is comprised of a hierarchical structure of tasks, steps, and actions. Each `TaskModel` instance manages multiple `StepModel` instances, which contain the detailed actions executed on the browser.

```mermaid
erDiagram
    "TaskModel" ||--o{ "StepModel" : "contains"
    "StepModel" ||--o{ "ActionModel" : "contains"
    "TaskModel" }o--|| "WorkflowRunModel" : "belongs_to"
    "TaskModel" ||--o{ "ArtifactModel" : "produces"
    
    "TaskModel" {
        string task_id PK
        string organization_id FK
        string workflow_run_id FK
        string status
        string url
        string navigation_goal
        string data_extraction_goal
        json navigation_payload
        json extracted_information
        string failure_reason
        int order
        int retry
        int max_steps_per_run
        datetime queued_at
        datetime started_at
        datetime finished_at
    }
    
    "StepModel" {
        string step_id PK
        string task_id FK
        string status
        int order
        int retry_index
        bool is_last
        json output
        float step_cost
        datetime finished_at
    }
```

**Key Characteristics:**
- Tasks have an upfront defined navigation and extraction goal [skyvern/forge/sdk/schemas/tasks.py:52-61]().
- Steps represent retriable chunks of execution within tasks, holding outputs and statuses [skyvern/forge/sdk/db/models.py:156-186]().
- ActionModels detail granular user interactions such as `ClickAction`, `InputTextAction`, or `UploadFileAction` [skyvern/forge/sdk/db/utils.py:74-105]().

**Sources:** [skyvern/forge/sdk/db/models.py:90-186](), [skyvern/forge/sdk/schemas/tasks.py:30-143](), [skyvern/forge/sdk/db/utils.py:74-105]()

### Status Lifecycle

Task V1 statuses follow a strict lifecycle ensuring consistency in execution. Transitions are validated to prevent illegal state jumps (e.g., `completed` to `running`) [skyvern/forge/sdk/schemas/tasks.py:11-16]().

```mermaid
stateDiagram-v2
    [*] --> created
    created --> queued : "Record creation in DB"
    created --> running : "Immediate execution"
    created --> failed : "Setup failure"
    created --> canceled : "User cancellation"
    
    queued --> running : "Executor picks task"
    queued --> failed : "Executor unavailable"
    queued --> canceled : "User cancellation"
    
    running --> completed : "All steps succeed"
    running --> failed : "Step failure with no retries"
    running --> terminated : "Termination criterion met"
    running --> timed_out : "Max steps exceeded"
    running --> canceled : "User cancellation"
    
    completed --> [*]
    failed --> [*]
    terminated --> [*]
    timed_out --> [*]
    canceled --> [*]
```

- Terminal states are defined in `TERMINAL_STATUSES` [skyvern/forge/sdk/db/models.py:82]().
- Timestamps (`queued_at`, `started_at`, `finished_at`) are populated automatically during transitions [skyvern/forge/sdk/db/models.py:135-137]().

**Sources:** [skyvern/forge/sdk/schemas/tasks.py:149-252](), [skyvern/forge/sdk/db/models.py:82-140]()

---

## Task V2 Data Model (Cruise)

### Core Schema

Task V2 (Cruise) revolves around dynamic workflows and iterative reasoning ("thoughts"). It dynamically generates a `Workflow` and `WorkflowRun` to achieve the user's prompt [skyvern/services/task_v2_service.py:64-89]().

```mermaid
erDiagram
    "TaskV2Model" ||--|| "WorkflowRunModel" : "generates"
    "TaskV2Model" ||--|| "WorkflowModel" : "generates"
    "TaskV2Model" ||--o{ "ThoughtModel" : "contains"
    "TaskV2Model" ||--o{ "ArtifactModel" : "produces"
    
    "WorkflowRunModel" ||--o{ "WorkflowRunBlockModel" : "executes"
    
    "TaskV2Model" {
        string task_v2_id PK
        string organization_id FK
        string workflow_run_id FK
        string status
        string prompt
        string url
        string summary
        json output
        datetime started_at
        datetime finished_at
    }
    
    "ThoughtModel" {
        string thought_id PK
        string task_v2_id FK
        string thought_type
        string thought_scenario
        string thought
        json output
        datetime created_at
    }
```

**Key Points:**
- `TaskV2Model` generates a transient `Workflow` and `WorkflowRun` to execute the planned actions [skyvern/services/task_v2_service.py:64]().
- Each planning iteration's LLM reasoning is recorded as a `Thought` [skyvern/forge/sdk/schemas/task_v2.py:47-50]().
- `ThoughtType` values include `metadata_inference`, `plan_iteration`, `goal_check`, and `summary` [skyvern/forge/sdk/schemas/task_v2.py:49]().

**Sources:** [skyvern/forge/sdk/db/models.py:25-83](), [skyvern/forge/sdk/schemas/task_v2.py:42-50](), [skyvern/services/task_v2_service.py:42-64]()

### Task V2 Execution Flow

Task V2 execution is managed by `task_v2_service.py`. It features a maximum iteration limit (default 50) to prevent infinite loops [skyvern/services/task_v2_service.py:105]().

```mermaid
sequenceDiagram
    participant Executor as "AsyncExecutor"
    participant Svc as "TaskV2Service"
    participant LLM as "LLMAPIHandler"
    participant WS as "WorkflowService"
    participant DB as "AgentDB"
    
    Executor->>Svc: "run_task_v2(task_v2_id)"
    
    loop "Until goal achieved OR max_iterations"
        Svc->>LLM: "Plan next blocks (ScrapedPage context)"
        LLM-->>Svc: "List of Workflow Blocks (YAML)"
        
        Svc->>DB: "Log Thought (plan_iteration)"
        
        Svc->>WS: "execute_workflow_internal(blocks)"
        WS-->>Svc: "Execution results"
        
        Svc->>LLM: "Check goal completion"
        LLM-->>Svc: "GoalCheckResult (completed/continue)"
        
        alt "Goal achieved"
            Svc->>DB: "Update status to completed"
            Note over Svc: "Break Loop"
        end
    end
    
    Svc->>LLM: "Generate final summary"
    LLM-->>Svc: "Summary string"
    Svc->>DB: "Update status and summary"
```

**Sources:** [skyvern/services/task_v2_service.py:100-113](), [skyvern/services/task_v2_service.py:160-172](), [skyvern/forge/sdk/workflow/service.py:185-189]()

---

## Autonomous Planning Cycle

Task V2 uses a structured autonomous planning system composed of "thoughts," which are discrete LLM reasoning stages.

| Thought Type | Purpose | Code Entity |
|--------------|---------|-------------|
| `metadata` | Infer URL and title from natural language prompt | `ThoughtType.metadata` |
| `plan` | Generate the next set of workflow blocks | `ThoughtType.plan` |
| `goal_check` | Evaluate if the data extraction or navigation goal is met | `ThoughtType.goal_check` |
| `summary` | Concludes execution with a summary of results | `ThoughtType.summary` |

**Sources:** [skyvern/forge/sdk/schemas/task_v2.py:49](), [skyvern/services/task_v2_service.py:143-157]()

---

## Integration with Workflow Blocks

Skyvern workflows embed tasks using specialized block types that bridge the workflow engine to the task execution services.

```mermaid
graph LR
    subgraph "Workflow Engine Space"
        TaskBlock["TaskBlock<br/>(Task V1)"]
        TaskV2Block["TaskV2Block<br/>(Task V2)"]
    end
    
    subgraph "Service Layer"
        V1Service["task_v1_service<br/>execute_task()"]
        V2Service["task_v2_service<br/>run_task_v2()"]
    end
    
    subgraph "Execution Logic"
        ForgeAgent["ForgeAgent<br/>(Step Execution Loop)"]
        CruiseLoop["Cruise Loop<br/>(Iterative Planning)"]
    end
    
    TaskBlock --> V1Service
    TaskV2Block --> V2Service
    
    V1Service --> ForgeAgent
    V2Service --> CruiseLoop
```

### Block Implementation
- **`TaskBlock`**: Inherits from `BaseTaskBlock`. It executes a Task V1 by calling `task_v1_service.execute_task()` [skyvern/forge/sdk/workflow/models/block.py:136]().
- **`TaskV2Block`**: Executes a Task V2 by calling `task_v2_service.run_task_v2()`. It maps `TaskV2Status` to workflow `BlockStatus` using the `TASKV2_TO_BLOCK_STATUS` mapping [skyvern/forge/sdk/workflow/models/block.py:148]().

**Sources:** [skyvern/forge/sdk/workflow/models/block.py:135-151](), [skyvern/services/task_v2_service.py:54-62]()

---

## Unified Task Run Tracking

Task executions are tracked via a central `TaskRunModel` to unify lifecycle management across different execution engines [skyvern/forge/sdk/db/models.py:64]().

```mermaid
erDiagram
    "TaskRunModel" {
        string task_run_id PK
        string organization_id FK
        string run_type
        string title
        string url
        string url_hash
        datetime created_at
    }
    
    "TaskRunModel" ||--o| "TaskModel" : "type=task_v1"
    "TaskRunModel" ||--o| "TaskV2Model" : "type=task_v2"
```

**Run Types:**
- `RunType.task_v1`: Standard sequential task execution [skyvern/schemas/runs.py:86]().
- `RunType.task_v2`: Agentic Cruise planning [skyvern/schemas/runs.py:87]().
- `RunType.workflow_run`: Full workflow orchestration [skyvern/schemas/runs.py:94]().

**Sources:** [skyvern/forge/sdk/db/models.py:63-65](), [skyvern/schemas/runs.py:80-95](), [skyvern/forge/sdk/db/utils.py:24-33]()

---

## Summary Comparison

| Aspect               | Task V1                             | Task V2 (Cruise)                   |
|----------------------|-----------------------------------|----------------------------------|
| **Execution Loop**   | Sequential Steps                  | Iterative Planning Thoughts      |
| **LLM Strategy**     | Single-shot action generation     | Multi-stage reasoning (Plan/Goal)|
| **Data Structure**   | `TaskModel` -> `StepModel`        | `TaskV2Model` -> `ThoughtModel`  |
| **Retry Logic**      | Step-level retry index            | Plan-level adaptive correction    |
| **Workflow Block**   | `TaskBlock`                       | `TaskV2Block`                    |

**Sources:** [skyvern/forge/sdk/db/models.py:90-186](), [skyvern/services/task_v2_service.py:100-113](), [skyvern/forge/sdk/workflow/models/block.py:135-151]()

---

# Page: Database Schema and Persistence

# Database Schema and Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skyvern-frontend/src/routes/workflows/hooks/useScriptVersionCompareQuery.ts](skyvern-frontend/src/routes/workflows/hooks/useScriptVersionCompareQuery.ts)
- [skyvern-frontend/src/routes/workflows/types/scriptTypes.ts](skyvern-frontend/src/routes/workflows/types/scriptTypes.ts)
- [skyvern/forge/sdk/db/agent_db.py](skyvern/forge/sdk/db/agent_db.py)
- [skyvern/forge/sdk/db/repositories/observer.py](skyvern/forge/sdk/db/repositories/observer.py)
- [skyvern/forge/sdk/db/repositories/scripts.py](skyvern/forge/sdk/db/repositories/scripts.py)
- [skyvern/forge/sdk/db/repositories/tasks.py](skyvern/forge/sdk/db/repositories/tasks.py)
- [skyvern/forge/sdk/db/repositories/workflows.py](skyvern/forge/sdk/db/repositories/workflows.py)
- [skyvern/forge/sdk/routes/scripts.py](skyvern/forge/sdk/routes/scripts.py)
- [skyvern/forge/sdk/schemas/workflow_runs.py](skyvern/forge/sdk/schemas/workflow_runs.py)
- [skyvern/forge/sdk/workflow/code_block_safety.py](skyvern/forge/sdk/workflow/code_block_safety.py)
- [skyvern/forge/sdk/workflow/status_mapping.py](skyvern/forge/sdk/workflow/status_mapping.py)
- [skyvern/schemas/scripts.py](skyvern/schemas/scripts.py)
- [skyvern/services/cached_script_deploy_service.py](skyvern/services/cached_script_deploy_service.py)
- [skyvern/services/workflow_script_service.py](skyvern/services/workflow_script_service.py)
- [tests/unit/forge/sdk/db/test_repositories.py](tests/unit/forge/sdk/db/test_repositories.py)
- [tests/unit/forge/sdk/db/test_tasks_repository.py](tests/unit/forge/sdk/db/test_tasks_repository.py)
- [tests/unit/forge/sdk/db/test_update_workflow_definition_fields.py](tests/unit/forge/sdk/db/test_update_workflow_definition_fields.py)
- [tests/unit/test_cached_script_deploy_service.py](tests/unit/test_cached_script_deploy_service.py)
- [tests/unit/test_fix_static_actions_in_for_loops.py](tests/unit/test_fix_static_actions_in_for_loops.py)
- [tests/unit/test_get_scripts_query.py](tests/unit/test_get_scripts_query.py)
- [tests/unit/test_partition_cached_blocks_batching.py](tests/unit/test_partition_cached_blocks_batching.py)
- [tests/unit/test_stale_context_guards.py](tests/unit/test_stale_context_guards.py)
- [tests/unit/test_workflow_elapsed_timeout.py](tests/unit/test_workflow_elapsed_timeout.py)
- [tests/unit/test_workflow_run_detail_template_cross_org.py](tests/unit/test_workflow_run_detail_template_cross_org.py)
- [tests/unit/test_workflow_run_minutes_gate.py](tests/unit/test_workflow_run_minutes_gate.py)
- [tests/unit/test_workflow_service_cancel.py](tests/unit/test_workflow_service_cancel.py)
- [tests/unit/workflow/test_cache_invalidation_on_param_change.py](tests/unit/workflow/test_cache_invalidation_on_param_change.py)
- [tests/unit/workflow/test_workflow_run_block_script_run_exposure.py](tests/unit/workflow/test_workflow_run_block_script_run_exposure.py)

</details>



This document details Skyvern's database architecture, the `AgentDB` client, SQLAlchemy repositories, and the data persistence patterns used to manage workflows, tasks, and artifacts.

---

## Overview

Skyvern uses an asynchronous persistence layer built on **SQLAlchemy 2.0** and **Alembic** for migrations. The system supports both **PostgreSQL** (production) and **SQLite** (local/embedded) dialects [skyvern/forge/sdk/db/agent_db.py:43-60]().

The architecture is divided into three layers:
1.  **Database Models**: SQLAlchemy classes defining the relational schema [skyvern/forge/sdk/db/models.py:1-1000]().
2.  **Repositories**: Specialized classes (e.g., `TasksRepository`, `WorkflowRunsRepository`) that encapsulate query logic and data transformations [skyvern/forge/sdk/db/repositories/tasks.py:37-38]().
3.  **AgentDB Client**: A unified entry point that aggregates all repositories and manages the async engine/session factory [skyvern/forge/sdk/db/agent_db.py:115-117]().

---

## Database Architecture

The schema is designed for multi-tenancy, with `OrganizationModel` as the root entity. Most entities are scoped to an organization via `organization_id` [skyvern/forge/sdk/db/models.py:148-150]().

### Entity Relationship Diagram

```mermaid
erDiagram
    "OrganizationModel" ||--o{ "WorkflowModel" : "owns"
    "OrganizationModel" ||--o{ "TaskModel" : "owns"
    "OrganizationModel" ||--o{ "WorkflowRunModel" : "owns"
    "OrganizationModel" ||--o{ "CredentialModel" : "owns"
    "OrganizationModel" ||--o{ "ScriptModel" : "owns"
    "OrganizationModel" ||--o{ "ScriptFileModel" : "owns"
    "OrganizationModel" ||--o{ "ScriptBlockModel" : "owns"
    "OrganizationModel" ||--o{ "WorkflowScriptModel" : "owns"
    "OrganizationModel" ||--o{ "ScriptFallbackEpisodeModel" : "owns"
    
    "WorkflowModel" ||--o{ "WorkflowParameterModel" : "defines"
    "WorkflowModel" ||--o{ "WorkflowScriptModel" : "has_cached_script"
    
    "WorkflowRunModel" }o--|| "WorkflowModel" : "executes"
    "WorkflowRunModel" ||--o{ "WorkflowRunBlockModel" : "tracks_steps"
    "WorkflowRunModel" ||--o{ "TaskModel" : "spawns_tasks"
    "WorkflowRunModel" ||--o| "TaskV2Model" : "drives_cruise"
    "WorkflowRunModel" ||--o{ "ScriptFallbackEpisodeModel" : "has_fallback_episodes"
    
    "TaskModel" ||--o{ "StepModel" : "contains"
    "StepModel" ||--o{ "ActionModel" : "executes"
    
    "TaskV2Model" ||--o{ "ThoughtModel" : "records_reasoning"
    
    "WorkflowRunBlockModel" ||--o{ "ArtifactModel" : "produces"
    "StepModel" ||--o{ "ArtifactModel" : "produces"

    "ScriptModel" ||--o{ "ScriptFileModel" : "has_files"
    "ScriptModel" ||--o{ "ScriptBlockModel" : "has_blocks"
    "ScriptModel" ||--o{ "WorkflowScriptModel" : "is_referenced_by"

    "ScriptFileModel" ||--o{ "ArtifactModel" : "stores_content"
    "ScriptBlockModel" ||--o{ "ScriptFileModel" : "references_file"
    "ScriptFallbackEpisodeModel" ||--o{ "ScriptModel" : "references_script"
```

**Sources:** [skyvern/forge/sdk/db/models.py:67-900]()

---

## Core Database Models

### Task and Execution Models
Skyvern supports two primary execution patterns: standard Agent tasks (V1) and Cruise/Observer tasks (V2).

#### TaskModel (Agent V1)
Represents a discrete automation goal with specific navigation and extraction targets [skyvern/forge/sdk/db/models.py:67-115]().
*   **Fields**: `navigation_goal`, `data_extraction_goal`, `extracted_information` (JSON), `status`.
*   **Hierarchy**: A `TaskModel` contains multiple `StepModel` entries [skyvern/forge/sdk/db/models.py:117-146](), each containing `ActionModel` entries [skyvern/forge/sdk/db/models.py:758-796]().

#### TaskV2Model (Cruise)
Used for dynamic, LLM-planned executions where the agent iterates on a high-level prompt [skyvern/forge/sdk/db/models.py:798-841]().
*   **ThoughtModel**: Linked to TaskV2, storing the LLM's internal reasoning, plans, and scenario analysis [skyvern/forge/sdk/db/models.py:843-872]().

### Workflow Models
Workflows are versioned templates for complex multi-step automations.

#### WorkflowRunModel
Tracks the execution lifecycle of a workflow [skyvern/forge/sdk/db/models.py:297-340]().
*   **Status**: Managed via `WorkflowRunStatus` enum (`created`, `running`, `completed`, `failed`, etc.) [skyvern/forge/sdk/workflow/models/workflow.py:50-51]().
*   **Script Integration**: Stores `script_run` metadata to track if a run used generated code or the agent fallback [skyvern/forge/sdk/db/repositories/workflow_runs.py:57-81]().

#### WorkflowRunBlockModel
Records the execution of individual blocks (Task, Loop, Conditional) within a workflow run [skyvern/forge/sdk/db/models.py:636-667]().

### Script Models
These models manage the generated Python scripts and their versions.

#### ScriptModel
Represents a versioned Python script generated from a workflow [skyvern/forge/sdk/db/models.py:874-900]().
*   **Fields**: `script_id`, `version`, `run_id` (optional, if generated from a specific run).
*   **Lifecycle**: Scripts can be `published` or `pending` [skyvern/schemas/scripts.py:35-36]().

#### ScriptFileModel
Stores metadata about individual files within a script revision [skyvern/forge/sdk/db/models.py:902-930]().
*   **Fields**: `file_path`, `content_hash`, `artifact_id` (linking to the actual file content).

#### ScriptBlockModel
Represents a cacheable block of code within a script, typically corresponding to a workflow block [skyvern/forge/sdk/db/models.py:932-958]().
*   **Fields**: `script_block_label`, `script_file_id` (references the file containing the block).

#### WorkflowScriptModel
Links a specific workflow to a script, often associated with a cache key [skyvern/forge/sdk/db/models.py:960-986]().
*   **Fields**: `workflow_permanent_id`, `cache_key`, `cache_key_value`, `script_id`, `status`.
*   **Pinning**: Can be `is_pinned` to prevent automatic updates [skyvern/schemas/scripts.py:109-110]().

#### ScriptFallbackEpisodeModel
Records instances where a generated script failed and the agent had to intervene (fallback) [skyvern/forge/sdk/db/models.py:988-1014]().
*   **Fields**: `fallback_type`, `error_message`, `agent_actions`, `fallback_succeeded`.

**Sources:** [skyvern/forge/sdk/db/models.py:67-1014](), [skyvern/forge/sdk/db/repositories/workflow_runs.py:24-33](), [skyvern/schemas/scripts.py:35-36](), [skyvern/schemas/scripts.py:109-110]()

---

## AgentDB and Repositories

The `AgentDB` client acts as a facade for various repositories, providing a clean API for the rest of the application.

### AgentDB Client Initialization
The client handles engine creation with dialect-specific optimizations (e.g., WAL mode for SQLite, connection pooling for Postgres) [skyvern/forge/sdk/db/agent_db.py:43-82]().

```mermaid
graph TD
    subgraph "AgentDB [skyvern/forge/sdk/db/agent_db.py]"
        DB["AgentDB Instance"]
        TasksRepo["TasksRepository"]
        RunsRepo["WorkflowRunsRepository"]
        WorkflowsRepo["WorkflowsRepository"]
        CredsRepo["CredentialRepository"]
        ScriptsRepo["ScriptsRepository"]
        ArtifactsRepo["ArtifactsRepository"]
    end

    subgraph "SQLAlchemy Layer"
        Session["AsyncSession"]
        Engine["AsyncEngine"]
    end

    DB --> TasksRepo
    DB --> RunsRepo
    DB --> WorkflowsRepo
    DB --> CredsRepo
    DB --> ScriptsRepo
    DB --> ArtifactsRepo
    TasksRepo --> Session
    RunsRepo --> Session
    WorkflowsRepo --> Session
    CredsRepo --> Session
    ScriptsRepo --> Session
    ArtifactsRepo --> Session
    Session --> Engine
```

**Sources:** [skyvern/forge/sdk/db/agent_db.py:115-155]()

### Repository Implementation Patterns
Repositories extend `BaseRepository` and use the `@db_operation` decorator for logging and tracing [skyvern/forge/sdk/db/repositories/tasks.py:40-41]().

#### TasksRepository
Handles task lifecycle, step creation, and action hydration.
*   `create_task`: Sanitizes input text to prevent Postgres control character errors and commits a `TaskModel` [skyvern/forge/sdk/db/repositories/tasks.py:41-125]().
*   `get_task`: Retrieves a task and converts it to a Pydantic `Task` schema [skyvern/forge/sdk/db/repositories/tasks.py:153-160]().

#### WorkflowRunsRepository
Manages workflow execution state and parameters.
*   `create_workflow_run`: Sets up the run record, linking it to a workflow version and organization [skyvern/forge/sdk/db/repositories/workflow_runs.py:146-173]().
*   `create_workflow_run_parameters`: Uses `add_all` + `flush` for batch insertion of runtime parameters [tests/unit/forge/sdk/db/test_workflow_runs_repository.py:63-102]().

#### ScriptsRepository
Manages the persistence and retrieval of generated scripts and their components.
*   `create_script`: Creates a new `ScriptModel` entry [skyvern/forge/sdk/db/repositories/scripts.py:106-125]().
*   `create_script_file`: Stores metadata for a script file, linking it to an artifact [skyvern/forge/sdk/db/repositories/scripts.py:200-220]().
*   `get_script_blocks_by_script_revision_id`: Retrieves all `ScriptBlockModel` entries for a given script revision [skyvern/forge/sdk/db/repositories/scripts.py:400-417]().
*   `upsert_workflow_script`: Handles creation or update of `WorkflowScriptModel` entries, including logic for handling pinned scripts [skyvern/forge/sdk/db/repositories/scripts.py:650-740]().

#### CredentialRepository
Manages vault-backed credentials. It stores non-sensitive metadata (e.g., `card_last4`, `username`) while the actual secrets remain in external vaults like Bitwarden or Azure [skyvern/forge/sdk/db/repositories/credentials.py:19-50]().

**Sources:** [skyvern/forge/sdk/db/repositories/tasks.py:37-160](), [skyvern/forge/sdk/db/repositories/workflow_runs.py:84-173](), [skyvern/forge/sdk/db/repositories/credentials.py:15-50](), [skyvern/forge/sdk/db/repositories/scripts.py:106-740]()

---

## Data Persistence Patterns

### ID Generation
Skyvern uses a custom ID generation scheme with semantic prefixes (e.g., `tsk_` for tasks, `wr_` for workflow runs) [skyvern/forge/sdk/db/id.py:33-81]().

| Entity | Prefix | Function |
| :--- | :--- | :--- |
| Task | `tsk` | `generate_task_id()` |
| Workflow Run | `wr` | `generate_workflow_run_id()` |
| Artifact | `a` | `generate_artifact_id()` |
| Credential | `cred` | `generate_credential_id()` |
| Script | `s` | `generate_script_id()` |
| Script Revision | `sr` | `generate_script_revision_id()` |
| Script File | `sf` | `generate_script_file_id()` |
| Script Block | `sb` | `generate_script_block_id()` |
| Workflow Script | `ws` | `generate_workflow_script_id()` |
| Script Fallback Episode | `sfe` | `generate_script_fallback_episode_id()` |

**Sources:** [skyvern/forge/sdk/db/id.py:83-255]()

### Natural Language to Code Entity Mapping
This diagram shows how user-facing concepts map to specific database models and repository functions.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Goal["'Automate my login'"]
        Step["'Click the login button'"]
        Result["'Screenshot of success'"]
        Secret["'My password'"]
        AutomationCode["'Generated Python Script'"]
        CachedBlock["'Reusable Code Block'"]
        ScriptFailure["'Script Fallback'"]
    end

    subgraph "Code Entity Space"
        Goal --> TaskModel["TaskModel [skyvern/forge/sdk/db/models.py]"]
        TaskModel -- "create_task()" --> TasksRepo["TasksRepository [skyvern/forge/sdk/db/repositories/tasks.py]"]
        
        Step --> StepModel["StepModel [skyvern/forge/sdk/db/models.py]"]
        StepModel -- "create_step()" --> TasksRepo
        
        Result --> ArtifactModel["ArtifactModel [skyvern/forge/sdk/db/models.py]"]
        ArtifactModel -- "create_artifact()" --> AgentDB["AgentDB [skyvern/forge/sdk/db/agent_db.py]"]
        
        Secret --> CredentialModel["CredentialModel [skyvern/forge/sdk/db/models.py]"]
        CredentialModel -- "create_credential()" --> CredsRepo["CredentialRepository [skyvern/forge/sdk/db/repositories/credentials.py]"]

        AutomationCode --> ScriptModel["ScriptModel [skyvern/forge/sdk/db/models.py]"]
        ScriptModel -- "create_script()" --> ScriptsRepo["ScriptsRepository [skyvern/forge/sdk/db/repositories/scripts.py]"]

        CachedBlock --> ScriptBlockModel["ScriptBlockModel [skyvern/forge/sdk/db/models.py]"]
        ScriptBlockModel -- "create_script_block()" --> ScriptsRepo

        ScriptFailure --> ScriptFallbackEpisodeModel["ScriptFallbackEpisodeModel [skyvern/forge/sdk/db/models.py]"]
        ScriptFallbackEpisodeModel -- "create_script_fallback_episode()" --> ScriptsRepo
    end
```

**Sources:** [skyvern/forge/sdk/db/models.py:67-1014](), [skyvern/forge/sdk/db/repositories/tasks.py:41-149](), [skyvern/forge/sdk/db/repositories/credentials.py:19-32](), [skyvern/forge/sdk/db/repositories/scripts.py:106-740]()

### Security Invariants
The database layer enforces a **No Raw Credential Retrieval** policy. Repositories and API routes are designed to never fetch or return decrypted secrets from the vault to the frontend or logs [skyvern/forge/sdk/routes/credentials.py:3-26]().

*   **CredentialResponse**: Pydantic models explicitly filter out sensitive fields [skyvern/forge/sdk/schemas/credentials.py:35-72]().
*   **Vault Architecture**: Decryption happens just-in-time during agent execution, never persisting plain-text secrets to the primary database.

**Sources:** [skyvern/forge/sdk/routes/credentials.py:3-26](), [skyvern/forge/sdk/schemas/credentials.py:35-72]()

---

# Page: Script Generation System

# Script Generation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skyvern-frontend/src/routes/workflows/hooks/useScriptVersionCompareQuery.ts](skyvern-frontend/src/routes/workflows/hooks/useScriptVersionCompareQuery.ts)
- [skyvern-frontend/src/routes/workflows/types/scriptTypes.ts](skyvern-frontend/src/routes/workflows/types/scriptTypes.ts)
- [skyvern/__init__.py](skyvern/__init__.py)
- [skyvern/core/script_generations/generate_script.py](skyvern/core/script_generations/generate_script.py)
- [skyvern/core/script_generations/script_skyvern_page.py](skyvern/core/script_generations/script_skyvern_page.py)
- [skyvern/core/script_generations/skyvern_page.py](skyvern/core/script_generations/skyvern_page.py)
- [skyvern/core/script_generations/transform_workflow_run.py](skyvern/core/script_generations/transform_workflow_run.py)
- [skyvern/forge/sdk/core/skyvern_context.py](skyvern/forge/sdk/core/skyvern_context.py)
- [skyvern/forge/sdk/db/CLAUDE.md](skyvern/forge/sdk/db/CLAUDE.md)
- [skyvern/forge/sdk/db/agent_db.py](skyvern/forge/sdk/db/agent_db.py)
- [skyvern/forge/sdk/db/repositories/scripts.py](skyvern/forge/sdk/db/repositories/scripts.py)
- [skyvern/forge/sdk/routes/scripts.py](skyvern/forge/sdk/routes/scripts.py)
- [skyvern/library/__init__.py](skyvern/library/__init__.py)
- [skyvern/schemas/scripts.py](skyvern/schemas/scripts.py)
- [skyvern/services/script_service.py](skyvern/services/script_service.py)
- [skyvern/services/workflow_script_service.py](skyvern/services/workflow_script_service.py)
- [tests/unit/test_browser_effect_sink_enumeration.py](tests/unit/test_browser_effect_sink_enumeration.py)
- [tests/unit/test_fix_static_actions_in_for_loops.py](tests/unit/test_fix_static_actions_in_for_loops.py)
- [tests/unit/test_get_scripts_query.py](tests/unit/test_get_scripts_query.py)
- [tests/unit/test_partition_cached_blocks_batching.py](tests/unit/test_partition_cached_blocks_batching.py)
- [tests/unit/test_script_skyvern_page.py](tests/unit/test_script_skyvern_page.py)
- [tests/unit/workflow/test_cache_invalidation_on_param_change.py](tests/unit/workflow/test_cache_invalidation_on_param_change.py)

</details>



The Script Generation System transforms successful workflow runs into cacheable Python scripts that can be executed significantly faster than AI-driven workflows on subsequent runs. This system bridges the gap between natural language workflow definitions and deterministic code execution, while maintaining the flexibility to fall back to AI-powered execution when scripts encounter unexpected page changes.

For information about workflow execution and block types, see [Block Type System](#5.2). For details on the ForgeAgent and step execution, see [ForgeAgent and Step Execution](#3.1).

---

## Purpose and Scope

The Script Generation System serves three primary functions:

1.  **Code Generation**: Converts completed workflow runs into executable Python scripts using AST-based code generation via `libcst` [skyvern/core/script_generations/generate_script.py:18-21]().
2.  **Script Execution**: Provides a runtime environment for executing generated scripts with parameter substitution and browser automation via `ScriptSkyvernPage` [skyvern/core/script_generations/script_skyvern_page.py:81-87]().
3.  **Intelligent Fallback**: Automatically switches to AI-powered execution when scripts fail due to page changes or unexpected conditions, managed by `_fallback_to_ai_run` [skyvern/services/script_service.py:759-768]().

This system enables workflows to run 5-10x faster after the first successful execution while maintaining robustness through AI fallback.

**Sources:** [skyvern/core/script_generations/generate_script.py:1-30](), [skyvern/services/script_service.py:1-70]()

---

## Architecture Overview

### High-Level Flow

```mermaid
graph TB
    WorkflowRun["WorkflowService.execute_workflow<br/>AI-Driven Execution"]
    Transform["transform_workflow_run_to_code_gen_input()<br/>CodeGenInput dataclass"]
    Generate["generate_workflow_script_python_code()<br/>libcst Module"]
    Store["build_file_tree()<br/>ScriptFile + Artifact"]
    
    Execute["execute_script()<br/>script_service.py"]
    LoadModule["importlib.util.spec_from_file_location<br/>Dynamic import"]
    SkyvernPage["ScriptSkyvernPage<br/>_decorate_call()"]
    Cache["@skyvern.cached<br/>script_run_context_manager"]
    Fallback["_fallback_to_ai_run()<br/>ForgeAgent.execute_step"]
    
    WorkflowRun -->|"On Success"| Transform
    Transform --> Generate
    Generate --> Store
    
    Store -->|"Next Run"| Execute
    Execute --> LoadModule
    LoadModule --> Cache
    Cache --> SkyvernPage
    SkyvernPage -->|"Exception"| Fallback
    Fallback --> WorkflowRun
```

**Diagram: Script Generation and Execution Flow**

**Sources:** [skyvern/services/script_service.py:313-371](), [skyvern/core/script_generations/transform_workflow_run.py:20-25](), [skyvern/core/script_generations/generate_script.py:1145-1155]()

The system operates in two phases:

**Generation Phase** (after first successful run):
1.  Workflow completes successfully with AI-powered execution.
2.  `transform_workflow_run_to_code_gen_input()` collects block definitions and executed actions [skyvern/core/script_generations/transform_workflow_run.py:20-25]().
3.  `generate_workflow_script_python_code()` uses `libcst` to build a Python AST from actions [skyvern/core/script_generations/generate_script.py:1145-1155]().
4.  Generated script files are stored in the database and S3 via `build_file_tree()` [skyvern/services/script_service.py:129-138]().

**Execution Phase** (subsequent runs):
1.  `execute_script()` loads the script from storage [skyvern/services/script_service.py:313-325]().
2.  The script runs using the `SkyvernPage` API with cached selectors and actions [skyvern/core/script_generations/skyvern_page.py:84-90]().
3.  If the script encounters errors, `_fallback_to_ai_run()` switches to AI execution [skyvern/services/script_service.py:759-768]().
4.  AI execution updates the cache for future runs.

For details on the transformation and AST generation, see [Code Generation Pipeline](#6.1).

**Sources:** [skyvern/services/script_service.py:313-371](), [skyvern/core/script_generations/transform_workflow_run.py:1-25](), [skyvern/core/script_generations/generate_script.py:1-50]()

---

## SkyvernPage API and Script Execution

The `SkyvernPage` class [skyvern/core/script_generations/skyvern_page.py:84-90]() is an AI-enhanced wrapper around Playwright's `Page` class. It provides deterministic execution of browser commands while allowing for AI fallback.

### Core Runtime Entities

| Entity | File | Role |
| :--- | :--- | :--- |
| `SkyvernPage` | [skyvern/core/script_generations/skyvern_page.py:84]() | Base adapter for browser commands and AI fallbacks. |
| `ScriptSkyvernPage` | [skyvern/core/script_generations/script_skyvern_page.py:81]() | Specialized adapter that records `ActionCall` objects for tracing. |
| `RunContext` | [skyvern/core/script_generations/skyvern_page.py:23]() | Holds runtime parameters and the active `SkyvernPage` instance. |
| `script_run_context_manager` | [skyvern/core/script_generations/script_skyvern_page.py:29]() | Singleton managing the lifecycle of `RunContext` during a script run. |

Scripts are executed by dynamically importing the `main.py` file generated during the generation phase. The `run_script` function [skyvern/services/script_service.py:1022-1030]() handles the `importlib` logic to load the module and call the `main` entry point.

For details on the API methods and execution lifecycle, see [SkyvernPage API and Script Execution](#6.2).

**Sources:** [skyvern/core/script_generations/skyvern_page.py:84-110](), [skyvern/core/script_generations/script_skyvern_page.py:81-87](), [skyvern/services/script_service.py:1022-1104]()

---

## Caching and Self-Healing

The system uses a sophisticated caching and self-healing mechanism to maintain script reliability over time.

### Caching Logic
Generated scripts use the `@skyvern.cached` decorator [skyvern/core/script_generations/workflow_wrappers.py:31]() to wrap individual workflow blocks. This allows the system to:
*   Identify which block is currently executing via `cache_key` [skyvern/core/script_generations/workflow_wrappers.py:31]().
*   Skip blocks that have already been successfully executed in a given run context.
*   Associate specific page states and actions with a stable identifier.

### Self-Healing and AI Fallback
When a script action fails (e.g., a CSS selector is no longer valid), the system triggers a fallback to the AI agent. 

```mermaid
graph TD
    Script["Script Execution<br/>main.py"]
    Action["SkyvernPage.click(selector)"]
    Failure["ScriptTerminationException<br/>or ElementNotFound"]
    Fallback["_fallback_to_ai_run()<br/>script_service.py"]
    Agent["ForgeAgent.execute_step()<br/>AI Logic"]
    Review["ScriptReviewer<br/>workflow_script_service.py"]
    Update["New Script Version<br/>with fixed selector"]

    Script --> Action
    Action -->|Error| Failure
    Failure --> Fallback
    Fallback --> Agent
    Agent -->|Success| Review
    Review --> Update
```

**Diagram: Self-Healing via AI Fallback and Script Review**

If the AI successfully completes the block where the script failed, the `ScriptReviewer` [skyvern/forge/sdk/routes/scripts.py:44]() can analyze the successful AI run to regenerate the script with updated selectors, effectively "healing" the script for future runs.

For details on the caching keys and failure recovery, see [Caching and Self-Healing](#6.3).

**Sources:** [skyvern/services/script_service.py:759-780](), [skyvern/services/workflow_script_service.py:175-188](), [skyvern/core/script_generations/workflow_wrappers.py:31-33]()

---

# Page: Code Generation Pipeline

# Code Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skyvern-frontend/src/routes/workflows/hooks/useScriptVersionCompareQuery.ts](skyvern-frontend/src/routes/workflows/hooks/useScriptVersionCompareQuery.ts)
- [skyvern-frontend/src/routes/workflows/types/scriptTypes.ts](skyvern-frontend/src/routes/workflows/types/scriptTypes.ts)
- [skyvern/__init__.py](skyvern/__init__.py)
- [skyvern/cli/mcp_tools/_element_state.py](skyvern/cli/mcp_tools/_element_state.py)
- [skyvern/core/script_generations/generate_script.py](skyvern/core/script_generations/generate_script.py)
- [skyvern/core/script_generations/script_skyvern_page.py](skyvern/core/script_generations/script_skyvern_page.py)
- [skyvern/core/script_generations/skyvern_page.py](skyvern/core/script_generations/skyvern_page.py)
- [skyvern/core/script_generations/transform_workflow_run.py](skyvern/core/script_generations/transform_workflow_run.py)
- [skyvern/forge/sdk/core/skyvern_context.py](skyvern/forge/sdk/core/skyvern_context.py)
- [skyvern/forge/sdk/db/CLAUDE.md](skyvern/forge/sdk/db/CLAUDE.md)
- [skyvern/forge/sdk/db/agent_db.py](skyvern/forge/sdk/db/agent_db.py)
- [skyvern/forge/sdk/db/repositories/scripts.py](skyvern/forge/sdk/db/repositories/scripts.py)
- [skyvern/forge/sdk/routes/scripts.py](skyvern/forge/sdk/routes/scripts.py)
- [skyvern/forge/sdk/workflow/models/code_block_recorder.py](skyvern/forge/sdk/workflow/models/code_block_recorder.py)
- [skyvern/forge/sdk/workflow/models/code_block_recording.py](skyvern/forge/sdk/workflow/models/code_block_recording.py)
- [skyvern/library/__init__.py](skyvern/library/__init__.py)
- [skyvern/schemas/scripts.py](skyvern/schemas/scripts.py)
- [skyvern/services/script_service.py](skyvern/services/script_service.py)
- [skyvern/services/workflow_script_service.py](skyvern/services/workflow_script_service.py)
- [skyvern/webeye/actions/caching.py](skyvern/webeye/actions/caching.py)
- [tests/unit/test_browser_effect_sink_enumeration.py](tests/unit/test_browser_effect_sink_enumeration.py)
- [tests/unit/test_code_block_recording.py](tests/unit/test_code_block_recording.py)
- [tests/unit/test_code_block_sandbox.py](tests/unit/test_code_block_sandbox.py)
- [tests/unit/test_fix_static_actions_in_for_loops.py](tests/unit/test_fix_static_actions_in_for_loops.py)
- [tests/unit/test_get_scripts_query.py](tests/unit/test_get_scripts_query.py)
- [tests/unit/test_partition_cached_blocks_batching.py](tests/unit/test_partition_cached_blocks_batching.py)
- [tests/unit/test_script_skyvern_page.py](tests/unit/test_script_skyvern_page.py)
- [tests/unit/workflow/test_cache_invalidation_on_param_change.py](tests/unit/workflow/test_cache_invalidation_on_param_change.py)
- [tests/unit/workflow/test_code_block_recorder.py](tests/unit/workflow/test_code_block_recorder.py)

</details>



## Purpose and Scope

This document explains how Skyvern transforms completed workflow runs into executable Python scripts through its code generation pipeline. The pipeline converts recorded browser actions into cached, replayable code that executes 10-100x faster than agent-based runs while maintaining AI fallback capabilities via `LibCST` AST manipulation and deterministic parameter mapping.

For information about executing generated scripts, see [SkyvernPage API and Script Execution](6.2). For details on caching mechanisms and self-healing behavior, see [Caching and Self-Healing](6.3).

## System Overview

The code generation pipeline operates in four major phases, bridging the gap between recorded browser events and structured Python code.

```mermaid
graph TB
    subgraph "Phase 1: Data Collection"
        [WorkflowRunModel] -- "get_workflow_run()" --> [WorkflowRun]
        [WorkflowRunBlocks] -- "get_workflow_blocks()" --> [Blocks]
        [TasksRepository] -- "get_tasks()" --> [Tasks]
        [ActionModel] -- "hydrate_action()" --> [Actions]
    end
    
    subgraph "Phase 2: Transformation"
        [transform_workflow_run_to_code_gen_input] -- "Filter/Hydrate" --> [CodeGenInput]
    end
    
    subgraph "Phase 3: AST Generation"
        [generate_workflow_script_python_code] -- "LibCST" --> [PythonAST]
        [PythonAST] -- "_build_block_fn" --> [CachedFunctions]
        [PythonAST] -- "_action_to_stmt" --> [ActionCalls]
    end
    
    subgraph "Phase 4: Persistence"
        [PythonAST] -- "cst.Module.code" --> [main.py]
        [main.py] -- "create_or_update_script_block" --> [ScriptsRepository]
        [main.py] -- "upload_script_files" --> [ArtifactModel]
    end
```

**Sources:** [skyvern/core/script_generations/transform_workflow_run.py:18-25](), [skyvern/core/script_generations/generate_script.py:65-71](), [skyvern/services/script_service.py:28-28](), [skyvern/forge/sdk/db/agent_db.py:33-43]()

## Workflow Run Transformation

The transformation phase extracts structured data from a completed workflow run. The `transform_workflow_run_to_code_gen_input()` function orchestrates this by merging templated definition data with execution evidence.

### CodeGenInput Structure

The transformation produces a `CodeGenInput` dataclass containing all information needed for generation:

| Field | Type | Description |
|-------|------|-------------|
| `file_name` | `str` | Name of the generated Python file |
| `workflow_run` | `dict[str, Any]` | Workflow run request data |
| `workflow` | `dict[str, Any]` | Workflow definition metadata |
| `workflow_blocks` | `list[dict[str, Any]]` | Ordered list of blocks with execution data |
| `actions_by_task` | `dict[str, list[dict[str, Any]]]` | Task ID → actions mapping |

**Sources:** [skyvern/core/script_generations/transform_workflow_run.py:18-25]()

### Action Hydration and Filtering

Actions are enriched with metadata such as XPaths and AI flags. The system specifically targets `CUSTOM_FIELD_ACTIONS` for parameterization, which includes `INPUT_TEXT`, `UPLOAD_FILE`, and `SELECT_OPTION`.

**Sources:** [skyvern/core/script_generations/generate_workflow_parameters.py:29-29]()

## AST Generation with LibCST

Skyvern uses `libcst` to programmatically build Python Abstract Syntax Trees. This ensures that generated code is syntactically valid and allows for easy insertion of decorators and async/await patterns.

### AST Builders

| Function | Role | Implementation Detail |
|----------|------|-----------------------|
| `_build_block_fn` | Generates block functions | Wraps logic in `async def` with `@skyvern.cached` decorator [skyvern/core/script_generations/generate_script.py:793-844]() |
| `_action_to_stmt` | Converts actions to code | Maps `ActionType` to `SkyvernPage` method calls like `page.click()` [skyvern/core/script_generations/generate_script.py:446-455]() |
| `_make_decorator` | Creates decorators | Generates `cst.Decorator` for caching or workflow marking [skyvern/core/script_generations/generate_script.py:431-444]() |

### Parameter Reference Guard

To prevent "hallucinated" parameters (references to keys that don't exist in the context), the pipeline employs `validate_context_parameter_refs`. It collects valid keys from three sources:
1. **Declared Parameters**: Keys from the workflow definition [skyvern/core/script_generations/generate_script.py:81-99]().
2. **Upstream Schemas**: Keys introduced by previous extraction blocks or task goals [skyvern/core/script_generations/generate_script.py:151-179]().
3. **Secret Parameters**: Sensitive keys (credentials) that should not be leaked into prompts [skyvern/core/script_generations/generate_script.py:102-122]().

**Sources:** [skyvern/core/script_generations/parameter_reference_guard.py:33-37](), [skyvern/core/script_generations/generate_script.py:81-179]()

## Action Translation and AI Modes

Actions are translated into `SkyvernPage` calls. A critical part of this is determining the `ai_mode`:

*   **Proactive**: Used when an action requires AI reasoning (e.g., date pickers, complex uploads) [skyvern/core/script_generations/generate_script.py:49-50]().
*   **Fallback**: Standard execution where AI only intervenes if the selector fails [skyvern/core/script_generations/generate_script.py:49-50]().

### Action Mapping Table

| Action Type | Page Method | Implementation Detail |
|-------------|-------------|-----------------------|
| `CLICK` | `click` | Handles XPaths and optional AI fallbacks [skyvern/core/script_generations/generate_script.py:459-491]() |
| `INPUT_TEXT`| `fill` | Supports `fill_autocomplete` for dynamic forms [skyvern/core/script_generations/generate_script.py:493-548]() |
| `EXTRACT`   | `extract` | Uses `data_schema` for structured extraction [skyvern/core/script_generations/generate_script.py:660-689]() |
| `TERMINATE` | `terminate` | Signals the end of a script execution [skyvern/core/script_generations/generate_script.py:756-764]() |

## Incremental Updates and Block Extraction

Skyvern supports incremental updates to scripts by parsing existing `@skyvern.cached` blocks.

```mermaid
graph LR
    [SourceCode] -- "ast.parse()" --> [ASTTree]
    [ASTTree] -- "walk()" --> [FunctionDef]
    [FunctionDef] -- "_cached_label_from_decorator" --> [BlockLabel]
    [BlockLabel] -- "extract_cached_blocks_from_source" --> [CachedBlocksDict]
```

The `extract_cached_blocks_from_source` function uses AST spans to pull function bodies decorated with `@skyvern.cached`. This allows the pipeline to reuse existing code for unchanged blocks while only regenerating the parts of the script that have changed.

**Sources:** [skyvern/services/workflow_script_service.py:175-189](), [skyvern/services/workflow_script_service.py:137-172]()

## Multi-Field TOTP Handling

The pipeline detects sequences of single-digit inputs representing multi-field TOTP (e.g., 6 separate boxes for a code).

*   **Detection**: Identifies consecutive single-digit inputs that likely form a security code [skyvern/core/script_generations/generate_script.py:227-328]().
*   **Generation**: Emits `await page.get_totp_digit(context, field_name, index)` to ensure the correct digit is pulled from the generated TOTP code at runtime [skyvern/core/script_generations/skyvern_page.py:163-195]().

**Sources:** [skyvern/core/script_generations/generate_script.py:503-520](), [skyvern/core/script_generations/skyvern_page.py:163-195]()

## Storage and File Tree

Scripts are stored as hierarchical file trees in artifact storage.

| Component | Role |
|-----------|------|
| `ScriptFile` | DB record for a specific file in a script revision [skyvern/schemas/scripts.py:115-125]() |
| `FileNode` | Hierarchical representation for frontend tree views [skyvern/schemas/scripts.py:76-85]() |
| `ArtifactsRepository` | Handles the metadata for script artifacts [skyvern/forge/sdk/db/agent_db.py:21-21]() |

**Sources:** [skyvern/services/script_service.py:129-180](), [skyvern/schemas/scripts.py:76-125](), [skyvern/forge/sdk/db/agent_db.py:21-21]()

---

# Page: SkyvernPage API and Script Execution

# SkyvernPage API and Script Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skyvern/__init__.py](skyvern/__init__.py)
- [skyvern/cli/mcp_tools/browser_profiles.py](skyvern/cli/mcp_tools/browser_profiles.py)
- [skyvern/client/types/run_sdk_action_request_action.py](skyvern/client/types/run_sdk_action_request_action.py)
- [skyvern/core/script_generations/generate_script.py](skyvern/core/script_generations/generate_script.py)
- [skyvern/core/script_generations/real_skyvern_page_ai.py](skyvern/core/script_generations/real_skyvern_page_ai.py)
- [skyvern/core/script_generations/script_skyvern_page.py](skyvern/core/script_generations/script_skyvern_page.py)
- [skyvern/core/script_generations/skyvern_page.py](skyvern/core/script_generations/skyvern_page.py)
- [skyvern/core/script_generations/skyvern_page_ai.py](skyvern/core/script_generations/skyvern_page_ai.py)
- [skyvern/core/script_generations/transform_workflow_run.py](skyvern/core/script_generations/transform_workflow_run.py)
- [skyvern/forge/sdk/core/skyvern_context.py](skyvern/forge/sdk/core/skyvern_context.py)
- [skyvern/forge/sdk/db/CLAUDE.md](skyvern/forge/sdk/db/CLAUDE.md)
- [skyvern/forge/sdk/schemas/sdk_actions.py](skyvern/forge/sdk/schemas/sdk_actions.py)
- [skyvern/library/__init__.py](skyvern/library/__init__.py)
- [skyvern/library/embedded_server_factory.py](skyvern/library/embedded_server_factory.py)
- [skyvern/library/skyvern.py](skyvern/library/skyvern.py)
- [skyvern/library/skyvern_browser.py](skyvern/library/skyvern_browser.py)
- [skyvern/library/skyvern_browser_page.py](skyvern/library/skyvern_browser_page.py)
- [skyvern/library/skyvern_browser_page_ai.py](skyvern/library/skyvern_browser_page_ai.py)
- [skyvern/services/script_service.py](skyvern/services/script_service.py)
- [tests/unit/test_browser_effect_sink_enumeration.py](tests/unit/test_browser_effect_sink_enumeration.py)
- [tests/unit/test_mcp_browser_profiles.py](tests/unit/test_mcp_browser_profiles.py)
- [tests/unit/test_script_skyvern_page.py](tests/unit/test_script_skyvern_page.py)
- [tests/unit/test_sdk_run_metadata.py](tests/unit/test_sdk_run_metadata.py)

</details>



## Overview

This page documents the **SkyvernPage API** and the **script execution runtime**. SkyvernPage is the primary interface that generated scripts use to interact with web pages, combining standard Playwright capabilities with AI-enhanced automation. The script execution system handles loading cached scripts, initializing the browser environment, and recording actions for observability.

**Scope:**
- `SkyvernPage` class hierarchy and method API.
- AI-enhanced action methods (click, fill, select, upload, extract).
- `RunContext` parameter management system.
- Script loading and execution flow.
- Action recording and database persistence.

---

## SkyvernPage Class Architecture

### Class Hierarchy

```mermaid
graph TB
    PlaywrightPage["playwright.async_api.Page<br/>(Playwright Base)"]
    SkyvernPage["SkyvernPage<br/>skyvern_page.py:84"]
    ScriptSkyvernPage["ScriptSkyvernPage<br/>script_skyvern_page.py:81"]
    SkyvernPageAi["SkyvernPageAi<br/>(Protocol Interface)<br/>skyvern_page_ai.py:14"]
    RealSkyvernPageAi["RealSkyvernPageAi<br/>real_skyvern_page_ai.py:15"]
    SdkSkyvernPageAi["SdkSkyvernPageAi<br/>skyvern_browser_page_ai.py:32"]
    
    PlaywrightPage -->|extends| SkyvernPage
    SkyvernPage -->|extended by| ScriptSkyvernPage
    SkyvernPage -->|contains| SkyvernPageAi
    ScriptSkyvernPage -->|contains| RealSkyvernPageAi
    SkyvernPageAi -->|implemented by| RealSkyvernPageAi
    SkyvernPageAi -->|implemented by| SdkSkyvernPageAi
    
    SkyvernPage -->|"action_wrap<br/>decorator"| ActionType["ActionType enum<br/>action_types.py"]
    ScriptSkyvernPage -->|"_record()<br/>actions"| ActionCall["ActionCall<br/>dataclass<br/>skyvern_page.py:75"]
```

**SkyvernPage** ([skyvern/core/script_generations/skyvern_page.py:84-117]()) is a lightweight adapter that:
1. Extends Playwright's `Page` class via delegation ([skyvern/core/script_generations/skyvern_page.py:107-117]()).
2. Executes browser commands with AI-enhanced fallback.
3. Provides a unified API for selector-based and prompt-based element interaction.

**ScriptSkyvernPage** ([skyvern/core/script_generations/script_skyvern_page.py:81-148]()) adds runtime capabilities for server-side execution:
1. Records `ActionCall` objects for observability ([skyvern/core/script_generations/script_skyvern_page.py:99-100]()).
2. Manages browser state lifecycle and context creation ([skyvern/core/script_generations/script_skyvern_page.py:102-148]()).
3. Implements specific logic for workflow-run context vs. standalone script execution ([skyvern/core/script_generations/script_skyvern_page.py:151-163]()).

**Sources:** [skyvern/core/script_generations/skyvern_page.py:84-117](), [skyvern/core/script_generations/script_skyvern_page.py:81-163](), [skyvern/core/script_generations/skyvern_page_ai.py:14-158]()

---

### Delegation Pattern

```mermaid
graph LR
    Script["Generated Script"] -->|"await page.click()"| SkyvernPage
    SkyvernPage -->|"__getattribute__"| CheckOverride{"Method in<br/>SkyvernPage?"}
    CheckOverride -->|Yes| SkyvernMethod["SkyvernPage.click()"]
    CheckOverride -->|No| PlaywrightPage["playwright Page.method()"]
    
    SkyvernMethod -->|"_decorate_call()"| ActionWrap["@action_wrap<br/>decorator"]
    ActionWrap -->|record| ActionCall["ActionCall"]
    ActionWrap -->|execute| PlaywrightPage
```

The `__getattribute__` method ([skyvern/core/script_generations/skyvern_page.py:107-117]()) intercepts all attribute access. If a method exists in `SkyvernPage` or its MRO (excluding the base `Page` class), it is used; otherwise, it delegates to the underlying Playwright `Page`.

**Sources:** [skyvern/core/script_generations/skyvern_page.py:107-117]()

---

## API Methods

### Browser Action Methods

| Method | Purpose | AI Modes | Key Parameters |
|--------|---------|----------|----------------|
| `click()` | Click element | fallback, proactive | `selector`, `intention`, `ai` |
| `fill()` | Input text | fallback, proactive | `selector`, `value`, `intention`, `ai` |
| `select_option()` | Select dropdown option | fallback, proactive | `selector`, `value`, `intention`, `ai` |
| `upload_file()` | Upload file | fallback, proactive | `selector`, `files`, `intention`, `ai` |
| `goto()` | Navigate to URL | standard | `url` (validated via `validate_fetch_url`) |
| `get_totp_digit()` | Get single digit for 2FA | helper | `field_name`, `digit_index` |

**Click Method Flow** ([skyvern/core/script_generations/skyvern_page.py:228-316]())

```mermaid
sequenceDiagram
    participant Script
    participant SkyvernPage
    participant AI as SkyvernPageAi
    participant Playwright
    
    Script->>SkyvernPage: click(selector="#btn", intention="Submit")
    
    alt ai="fallback" (default)
        SkyvernPage->>Playwright: locator(selector).click()
        alt Selector works
            Playwright-->>SkyvernPage: Success
            SkyvernPage-->>Script: return selector
        else Selector fails
            Playwright-->>SkyvernPage: Exception (Timeout/PointerInterception)
            SkyvernPage->>AI: ai_click(selector, intention)
            AI->>AI: Scrape page, LLM element selection
            AI->>Playwright: Click via AI-found xpath
            Playwright-->>AI: Success
            AI-->>SkyvernPage: AI-generated selector
            SkyvernPage-->>Script: return selector
        end
    else ai="proactive"
        SkyvernPage->>AI: ai_click(selector, intention)
        AI-->>SkyvernPage: AI-generated selector
        SkyvernPage-->>Script: return selector
    end
```

**Sources:** [skyvern/core/script_generations/skyvern_page.py:228-316](), [skyvern/core/script_generations/skyvern_page.py:183-187]()

---

### AI-Enhanced Capabilities

#### Extract Method
Extracts structured data from the current page using AI. It supports custom schemas and error code mapping for handling domain-specific extraction failures ([skyvern/core/script_generations/skyvern_page.py:592-630]()).

#### Validate Method
Validates the current page state against a natural language prompt. It returns a boolean indicating whether the criteria are met ([skyvern/core/script_generations/skyvern_page.py:632-672]()).

#### Prompt Method
Sends a generic prompt to the LLM, optionally with a schema and a data model, without requiring the browser's DOM context ([skyvern/core/script_generations/skyvern_page.py:674-722]()).

**Sources:** [skyvern/core/script_generations/skyvern_page.py:592-722]()

---

### Locator API
The `locator()` method ([skyvern/core/script_generations/skyvern_page.py:743-836]()) returns a Playwright `Locator` but adds AI discovery:
- **Fallback**: Tries the CSS/XPath selector; if it fails, it uses `ai_locate_element` to find the element.
- **Proactive**: Skips the selector and uses AI immediately.
- **AILocator**: If only a prompt is provided, it returns an `AILocator` that resolves lazily when an action is performed ([skyvern/library/ai_locator.py:1-40]()).

**Sources:** [skyvern/core/script_generations/skyvern_page.py:743-836](), [skyvern/library/ai_locator.py:1-40]()

---

## AI Mode System

### Mode Overview

| Mode | Behavior | Use Case |
|------|----------|----------|
| `fallback` | Try selector first, use AI if selector fails | Default; maximizes speed while providing resilience. |
| `proactive` | Always use AI element discovery | When selector is known to be unreliable or for dynamic content. |
| `None` | Selector-only, no AI fallback | Standard Playwright behavior for strict scripts. |

**Mode Configuration:**
The mode can be overridden globally via `skyvern_context.current().ai_mode_override` ([skyvern/forge/sdk/core/skyvern_context.py:91-158]()). If no override is present, the `ai` parameter in the method call (defaulting to `fallback`) is used.

**Sources:** [skyvern/core/script_generations/skyvern_page.py:141-164](), [skyvern/forge/sdk/core/skyvern_context.py:91-158]()

---

## RunContext System

### RunContext Structure

```mermaid
classDiagram
    class RunContext {
        +dict parameters
        +SkyvernPage page
        +dict generated_parameters
        +dict cached_fns
        +list trace
    }
    
    class ScriptRunContextManager {
        +RunContext _run_context
        +ensure_run_context()
        +set_run_context(context)
    }
    
    RunContext --> SkyvernPage
    ScriptRunContextManager --> RunContext
```

**RunContext** ([skyvern/core/script_generations/skyvern_page.py:891-953]()) manages parameters and execution state for a script run. It tracks the `trace` of `ActionCall` objects. **ScriptRunContextManager** ([skyvern/core/script_generations/script_skyvern_page.py:729-755]()) acts as the runtime container for this context using `contextvars`.

**Sources:** [skyvern/core/script_generations/skyvern_page.py:891-953](), [skyvern/core/script_generations/script_skyvern_page.py:729-755]()

---

## Script Execution Flow

### Script Loading and Execution
The `ScriptService` handles the end-to-end lifecycle of running a generated script.

1. **Initialization**: The script is loaded from storage ([skyvern/services/script_service.py:277-314]()).
2. **Environment Setup**: `script_run_context_manager` initializes the `RunContext` ([skyvern/core/script_generations/script_skyvern_page.py:729-755]()).
3. **Execution**: The script's `main` or workflow-decorated function is executed.
4. **Action Recording**: `ScriptSkyvernPage` intercepts actions and records them into `RunContext.trace` ([skyvern/core/script_generations/script_skyvern_page.py:183-316]()).
5. **Database Update**: Recorded actions are persisted to the database as `AgentStepOutput` objects ([skyvern/services/script_service.py:600-614]()).

**Sources:** [skyvern/services/script_service.py:277-614](), [skyvern/core/script_generations/script_skyvern_page.py:183-316]()

---

## Multi-Field TOTP Handling

Skyvern provides specialized handling for 2FA codes split across multiple input fields.

**Digit Extraction** ([skyvern/core/script_generations/skyvern_page.py:153-185]()):
The `get_totp_digit` method resolves a full TOTP code from a credential (or prompt) and returns a specific digit by index. This is used by generated scripts when a website requires one digit per input box.

**Code Generation Integration** ([skyvern/core/script_generations/generate_script.py:24-32]()):
During script generation, if the AI detects a multi-field TOTP sequence, it generates calls to `page.fill` using `get_totp_digit` to ensure the correct code is distributed across fields.

**Sources:** [skyvern/core/script_generations/skyvern_page.py:153-185](), [skyvern/core/script_generations/generate_script.py:24-32]()

---

# Page: Caching and Self-Healing

# Caching and Self-Healing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skyvern/__init__.py](skyvern/__init__.py)
- [skyvern/client/types/task_run_list_item.py](skyvern/client/types/task_run_list_item.py)
- [skyvern/core/script_generations/generate_script.py](skyvern/core/script_generations/generate_script.py)
- [skyvern/core/script_generations/script_skyvern_page.py](skyvern/core/script_generations/script_skyvern_page.py)
- [skyvern/core/script_generations/skyvern_page.py](skyvern/core/script_generations/skyvern_page.py)
- [skyvern/core/script_generations/transform_workflow_run.py](skyvern/core/script_generations/transform_workflow_run.py)
- [skyvern/forge/prompts/skyvern/script-failure-triage.j2](skyvern/forge/prompts/skyvern/script-failure-triage.j2)
- [skyvern/forge/prompts/skyvern/script-reviewer-extraction.j2](skyvern/forge/prompts/skyvern/script-reviewer-extraction.j2)
- [skyvern/forge/prompts/skyvern/script-reviewer-form-filling.j2](skyvern/forge/prompts/skyvern/script-reviewer-form-filling.j2)
- [skyvern/forge/prompts/skyvern/script-reviewer.j2](skyvern/forge/prompts/skyvern/script-reviewer.j2)
- [skyvern/forge/sdk/core/skyvern_context.py](skyvern/forge/sdk/core/skyvern_context.py)
- [skyvern/forge/sdk/db/CLAUDE.md](skyvern/forge/sdk/db/CLAUDE.md)
- [skyvern/forge/sdk/db/repositories/workflows.py](skyvern/forge/sdk/db/repositories/workflows.py)
- [skyvern/forge/sdk/workflow/code_block_safety.py](skyvern/forge/sdk/workflow/code_block_safety.py)
- [skyvern/library/__init__.py](skyvern/library/__init__.py)
- [skyvern/services/cached_script_deploy_service.py](skyvern/services/cached_script_deploy_service.py)
- [skyvern/services/script_reviewer.py](skyvern/services/script_reviewer.py)
- [skyvern/services/script_service.py](skyvern/services/script_service.py)
- [skyvern/utils/css_selector.py](skyvern/utils/css_selector.py)
- [tests/unit/forge/sdk/db/test_update_workflow_definition_fields.py](tests/unit/forge/sdk/db/test_update_workflow_definition_fields.py)
- [tests/unit/test_action_url.py](tests/unit/test_action_url.py)
- [tests/unit/test_browser_effect_sink_enumeration.py](tests/unit/test_browser_effect_sink_enumeration.py)
- [tests/unit/test_cached_script_deploy_service.py](tests/unit/test_cached_script_deploy_service.py)
- [tests/unit/test_css_selector.py](tests/unit/test_css_selector.py)
- [tests/unit/test_script_reviewer_quality.py](tests/unit/test_script_reviewer_quality.py)
- [tests/unit/test_script_reviewer_validators.py](tests/unit/test_script_reviewer_validators.py)
- [tests/unit/test_script_skyvern_page.py](tests/unit/test_script_skyvern_page.py)

</details>



## Purpose and Scope

This document explains Skyvern's script caching and self-healing mechanisms, which enable workflows to execute 10-100x faster than agent-based runs while maintaining reliability through AI-powered fallback and regeneration capabilities.

**Scope**: This page covers:
- Cache key computation and block-level caching via `ScriptBlockSource`.
- The `SkyvernPage` and `ScriptSkyvernPage` AI-enhanced methods.
- AI fallback modes and specialized termination exceptions.
- Script regeneration and self-healing via the `ScriptReviewer` system.

---

## Cache Key System

The cache key system determines which cached script to use for a workflow run. It enables parameter-based script reuse while preventing incorrect script execution when parameters differ.

### Cache Key Computation

```mermaid
graph TD
    Workflow["Workflow [skyvern.forge.sdk.workflow.models.workflow:Workflow]"]
    CacheKeyTemplate["cache_key template (Jinja2)"]
    Parameters["Run Parameters"]
    Renderer["SandboxedEnvironment [skyvern.services.script_service:jinja_sandbox_env]"]
    CacheKeyValue["cache_key_value (rendered string)"]
    ScriptLookup["Script Lookup [skyvern.services.script_service:run_script]"]
    CachedScript["Cached Script"]
    
    Workflow -->|"defines"| CacheKeyTemplate
    Parameters --> Renderer
    CacheKeyTemplate --> Renderer
    Renderer --> CacheKeyValue
    CacheKeyValue --> ScriptLookup
    ScriptLookup -->|"finds match"| CachedScript
```

**Cache Key Template Resolution**
The `cache_key` field in a workflow definition is a Jinja2 template rendered with run parameters in `script_service.py` [skyvern/services/script_service.py:126-127](). If adaptive caching is enabled, the system uses the `is_adaptive_caching` utility to determine if the workflow supports this optimization [skyvern/forge/sdk/workflow/models/workflow.py:104-104]().

**Sources**: [skyvern/services/script_service.py:126-127](), [skyvern/forge/sdk/workflow/models/workflow.py:104-104]()

---

## Block-Level Caching

Scripts are cached at the block level. Each block function is represented by a `ScriptBlockSource` which contains the logic and the signature required for verification.

### Block Source Structure

```mermaid
graph LR
    subgraph "ScriptBlockSource [skyvern.core.script_generations.generate_script:ScriptBlockSource]"
        Label["label (block identifier)"]
        Code["code (Python function)"]
        RunSig["run_signature (content hash)"]
        InputFields["input_fields (parameter names)"]
    end
    
    ScriptBlock["WorkflowRunBlock [skyvern.forge.sdk.schemas.workflow_runs:WorkflowRunBlock]"]
    CodeGen["generate_workflow_script_python_code"]
    
    ScriptBlock -->|processed by| CodeGen
    CodeGen -->|outputs| Label
    CodeGen -->|outputs| Code
```

**Sources**: [skyvern/core/script_generations/generate_script.py:53-62](), [skyvern/forge/sdk/schemas/workflow_runs.py:61-61]()

### Run Signature Generation
The `run_signature` is a content hash that identifies a specific block's behavior. The `script_service` manages the execution of these blocks, ensuring that the `workflow_run_block_id` is tracked for artifact persistence and debugging [skyvern/services/script_service.py:59-61]().

**Sources**: [skyvern/services/script_service.py:53-61](), [skyvern/core/script_generations/generate_script.py:53-62]()

---

## AI Fallback and Self-Healing

Self-healing occurs at runtime when cached selectors fail. The `SkyvernPage` and `ScriptSkyvernPage` implement the logic to transition from deterministic execution to AI-guided recovery.

### AI Fallback Modes

| Mode | Behavior | Implementation |
| :--- | :--- | :--- |
| `fallback` | Tries the static selector first; calls LLM if it fails. | [skyvern/core/script_generations/generate_script.py:50-50]() |
| `proactive` | Skips the selector and calls the LLM immediately. | [skyvern/core/script_generations/generate_script.py:49-49]() |

### Termination Exceptions
The system uses specific exceptions to trigger different healing paths:
- `ScriptTerminationException`: General failure in script execution [skyvern/exceptions.py:37-37]().
- `IllegitCompleteScriptTermination`: Triggered when a script thinks it finished but the verifier disagrees, forcing an AI fallback run [skyvern/exceptions.py:34-34]().
- `InProcessScriptExecutionDenied`: Raised when a script execution is blocked by system policy [skyvern/exceptions.py:35-35]().

**Sources**: [skyvern/exceptions.py:31-39](), [skyvern/core/script_generations/skyvern_page.py:22-22]()

---

## Script Regeneration via Reviewer

When a script fails, Skyvern uses a `script_reviewer` to update the code based on the failure episode.

### The Review Cycle

```mermaid
sequenceDiagram
    participant Script as ScriptSkyvernPage [skyvern.core.script_generations.script_skyvern_page:ScriptSkyvernPage]
    participant Failure as ScriptTerminationException [skyvern.exceptions:ScriptTerminationException]
    participant Reviewer as script_reviewer [skyvern.services.script_reviewer:BlockReviewResult]
    participant LLM as LLM (script-reviewer.j2)
    participant DB as Database [skyvern.forge.sdk.db.repositories.workflows:WorkflowsRepository]
    
    Script->>Failure: Selector fails & AI fallback fails
    Failure->>Reviewer: Trigger review with episode data
    Reviewer->>LLM: Provide existing code + failure context
    Note over LLM: Uses prompt_engine with script-reviewer.j2
    LLM-->>Reviewer: Return updated Python code
    Reviewer->>DB: Create new Script Revision
```

**Mandatory Rules for Healing**:
The `script-reviewer.j2` prompt enforces strict rules for the AI when healing scripts:
1. **Semantic Selectors**: Prefers `:has-text()` over fragile XPaths to build stable selectors [skyvern/forge/prompts/skyvern/script-reviewer.j2:14-14]().
2. **Accumulate Variants**: Uses comma-separated CSS selectors to handle different page versions across variants [skyvern/forge/prompts/skyvern/script-reviewer.j2:16-16]().
3. **Parameter Integrity**: Prevents the AI from inventing parameter names not present in the workflow definition [skyvern/forge/prompts/skyvern/script-reviewer.j2:24-26]().
4. **PII Protection**: Explicitly forbids including PII (email, names) in `text_patterns` [skyvern/forge/prompts/skyvern/script-reviewer.j2:8-8]().

**Sources**: [skyvern/services/script_reviewer.py:77-88](), [skyvern/forge/prompts/skyvern/script-reviewer.j2:1-26](), [skyvern/core/script_generations/script_skyvern_page.py:30-31]()

---

## Self-Healing Data Flow

The `ScriptSkyvernPage` records every action into a `RunContext.trace` [skyvern/core/script_generations/script_skyvern_page.py:23-25](). If a failure occurs, this trace, along with DOM snapshots, is sent to the `script_reviewer` to generate a fix.

| Component | Role | File Reference |
| :--- | :--- | :--- |
| `ActionCall` | Data structure for recording script actions. | [skyvern/core/script_generations/skyvern_page.py:75-81]() |
| `ActionMetadata` | Metadata for actions including prompts and screenshots. | [skyvern/core/script_generations/skyvern_page.py:67-72]() |
| `BlockReviewResult` | Container for code, prompts, and LLM responses during review. | [skyvern/services/script_reviewer.py:77-88]() |
| `diagnostic_fingerprint` | Used to generate unique IDs for tracking specific execution states. | [skyvern/forge/sdk/core/hashing.py:46]() |

**Sources**: [skyvern/core/script_generations/skyvern_page.py:67-81](), [skyvern/services/script_reviewer.py:77-88](), [skyvern/services/script_service.py:56-56]()

---

# Page: Frontend Application

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skyvern-frontend/components.json](skyvern-frontend/components.json)
- [skyvern-frontend/package-lock.json](skyvern-frontend/package-lock.json)
- [skyvern-frontend/package.json](skyvern-frontend/package.json)
- [skyvern-frontend/postcss.config.js](skyvern-frontend/postcss.config.js)
- [skyvern-frontend/src/App.tsx](skyvern-frontend/src/App.tsx)
- [skyvern-frontend/src/components/PushTotpCodeForm.test.ts](skyvern-frontend/src/components/PushTotpCodeForm.test.ts)
- [skyvern-frontend/src/components/PushTotpCodeForm.tsx](skyvern-frontend/src/components/PushTotpCodeForm.tsx)
- [skyvern-frontend/src/components/ThemeProvider.tsx](skyvern-frontend/src/components/ThemeProvider.tsx)
- [skyvern-frontend/src/components/icons/MakeIcon.tsx](skyvern-frontend/src/components/icons/MakeIcon.tsx)
- [skyvern-frontend/src/components/icons/N8nIcon.test.tsx](skyvern-frontend/src/components/icons/N8nIcon.test.tsx)
- [skyvern-frontend/src/components/icons/N8nIcon.tsx](skyvern-frontend/src/components/icons/N8nIcon.tsx)
- [skyvern-frontend/src/components/icons/WorkatoIcon.tsx](skyvern-frontend/src/components/icons/WorkatoIcon.tsx)
- [skyvern-frontend/src/components/icons/ZapierIcon.tsx](skyvern-frontend/src/components/icons/ZapierIcon.tsx)
- [skyvern-frontend/src/components/themeProviderContext.ts](skyvern-frontend/src/components/themeProviderContext.ts)
- [skyvern-frontend/src/components/useTheme.ts](skyvern-frontend/src/components/useTheme.ts)
- [skyvern-frontend/src/hooks/useUser.ts](skyvern-frontend/src/hooks/useUser.ts)
- [skyvern-frontend/src/router.tsx](skyvern-frontend/src/router.tsx)
- [skyvern-frontend/src/routes/credentials/CredentialsPage.test.tsx](skyvern-frontend/src/routes/credentials/CredentialsPage.test.tsx)
- [skyvern-frontend/src/routes/credentials/CredentialsTotpTab.test.tsx](skyvern-frontend/src/routes/credentials/CredentialsTotpTab.test.tsx)
- [skyvern-frontend/src/routes/credentials/CredentialsTotpTab.tsx](skyvern-frontend/src/routes/credentials/CredentialsTotpTab.tsx)
- [skyvern-frontend/src/routes/root/SideNav.test.tsx](skyvern-frontend/src/routes/root/SideNav.test.tsx)
- [skyvern-frontend/src/routes/root/SideNav.tsx](skyvern-frontend/src/routes/root/SideNav.tsx)
- [skyvern-frontend/src/routes/root/Sidebar.tsx](skyvern-frontend/src/routes/root/Sidebar.tsx)
- [skyvern-frontend/src/routes/schedules/ScheduleDetailRoute.tsx](skyvern-frontend/src/routes/schedules/ScheduleDetailRoute.tsx)
- [skyvern-frontend/src/routes/schedules/SchedulesRoute.tsx](skyvern-frontend/src/routes/schedules/SchedulesRoute.tsx)
- [skyvern-frontend/src/store/UserContext.ts](skyvern-frontend/src/store/UserContext.ts)
- [skyvern-frontend/src/util/httpUrl.test.ts](skyvern-frontend/src/util/httpUrl.test.ts)
- [skyvern-frontend/src/util/httpUrl.ts](skyvern-frontend/src/util/httpUrl.ts)
- [skyvern-ts/client/pnpm-lock.yaml](skyvern-ts/client/pnpm-lock.yaml)
- [tests/sdk/typescript_sdk/package-lock.json](tests/sdk/typescript_sdk/package-lock.json)

</details>



## Purpose and Scope

This document provides an overview of Skyvern's React-based frontend application, which enables users to create, edit, and monitor browser automation workflows and tasks through a visual interface. The frontend communicates with the backend via REST API endpoints and provides real-time monitoring of workflow executions.

For detailed information about specific subsystems:
- Visual workflow design and block editing: see [Workflow Editor Architecture](#7.1)
- Graph layout algorithms and node/edge management: see [Graph Rendering and Layout](#7.2)
- Parameter input and workflow settings: see [Parameter and Settings Management](#7.3)
- Monitoring workflow runs and viewing results: see [Workflow Execution and Monitoring](#7.4)
- Creating and managing standalone tasks: see [Task Creation and Management](#7.5)
- React Query, Zustand, and data fetching patterns: see [State Management and Data Flow](#7.6)

## Technology Stack

The frontend is a modern single-page application (SPA) built with the following core technologies:

| Technology | Purpose |
|------------|---------|
| **React 18** | UI component framework [skyvern-frontend/package.json:77]() |
| **TypeScript** | Type-safe development [skyvern-frontend/package.json:113]() |
| **Vite** | Build tool and dev server [skyvern-frontend/package.json:114]() |
| **React Router** | Client-side routing [skyvern-frontend/package.json:82]() |
| **ReactFlow (@xyflow/react)** | Visual workflow graph editor [skyvern-frontend/package.json:58]() |
| **React Query** | Server state management and caching [skyvern-frontend/package.json:54]() |
| **Zustand** | Client-side state management [skyvern-frontend/package.json:90]() |
| **React Hook Form** | Form state and validation [skyvern-frontend/package.json:81]() |
| **Zod** | Schema validation [skyvern-frontend/package.json:89]() |
| **Axios** | HTTP client [skyvern-frontend/package.json:59]() |
| **Tailwind CSS** | Styling [skyvern-frontend/package.json:112]() |
| **Radix UI** | Accessible UI primitives [skyvern-frontend/package.json:34-53]() |

Sources: [skyvern-frontend/package.json]()

## Application Architecture

The application is structured around a centralized router and a global layout that provides navigation and shared context.

### Routing and Layout
The `router.tsx` file defines the primary entry points for the application, including routes for Workflows, Tasks, Browser Sessions, and Credentials [skyvern-frontend/src/router.tsx:114-220](). The `RootLayout` component provides the persistent `Sidebar` and `Header` while rendering route-specific content via the `Outlet` [skyvern-frontend/src/router.tsx:131-134]().

```mermaid
graph TD
    subgraph "Navigation & Layout"
        RootLayout["RootLayout.tsx"]
        SideNav["SideNav.tsx"]
        Sidebar["Sidebar.tsx"]
    end

    subgraph "Main Feature Routes"
        Discover["/discover (DiscoverPage)"]
        Runs["/runs (HistoryPage)"]
        Tasks["/tasks (TasksPage)"]
        Workflows["/agents (Workflows)"]
        Sessions["/browser-sessions (BrowserSessions)"]
        Credentials["/credentials (CredentialsPage)"]
    end

    RootLayout --> Sidebar
    Sidebar --> SideNav
    RootLayout --> Discover
    RootLayout --> Runs
    RootLayout --> Tasks
    RootLayout --> Workflows
    RootLayout --> Sessions
    RootLayout --> Credentials

    subgraph "Data Entities"
        AxiosClient["AxiosClient.ts"]
        QueryClient["QueryClient.ts"]
        ZustandStores["Zustand Stores"]
    end

    Discover -.-> AxiosClient
    Runs -.-> QueryClient
    Workflows -.-> ZustandStores
```
Sources: [skyvern-frontend/src/router.tsx](), [skyvern-frontend/src/routes/root/SideNav.tsx](), [skyvern-frontend/src/routes/root/Sidebar.tsx]()

### Data Fetching and Authentication
API interaction is centralized in `AxiosClient.ts`, which manages instances to handle different backend API versions. The `AxiosClient` is used by `QueryClient` for server state management [skyvern-frontend/src/App.tsx:5-33]().

Authentication is integrated via Clerk for user management [skyvern-frontend/package.json:22]() and `useCredentialGetter` for API token injection.

Sources: [skyvern-frontend/src/App.tsx](), [skyvern-frontend/src/api/AxiosClient.ts](), [skyvern-frontend/src/hooks/useCredentialGetter.ts]()

## Core Feature Modules

### Workflow Management
Workflows (Agents) are the primary automation unit. Users can create new workflows from the `SideNav` [skyvern-frontend/src/routes/root/SideNav.tsx:92-100](). 

- **Workflow Editor**: A visual workspace for building multi-step automations using `ReactFlow` (`@xyflow/react`) [skyvern-frontend/package.json:58]().
- **Workflow Execution**: Interface for triggering runs and monitoring progress in real-time.
- **Workflow Templates**: Pre-built automation recipes for Healthcare, Insurance, and Logistics available in the sidebar [skyvern-frontend/src/routes/root/SideNav.tsx:127-186]().

### Task Management
Tasks represent single-goal automations driven by natural language prompts.
- **Task Creation**: `CreateNewTaskFormPage` allows for quick execution of autonomous agent goals [skyvern-frontend/src/router.tsx:185]().
- **Task History**: The `TasksPage` lists previous task executions and their results [skyvern-frontend/src/router.tsx:177]().

### Browser and Credential Management
The frontend provides dedicated interfaces for managing persistent automation state:
- **Browser Sessions**: View and manage active or recorded browser sessions via `BrowserSessions` [skyvern-frontend/src/router.tsx:165]().
- **Browser Profiles**: Manage cookies and authentication state across runs via `BrowserProfilesPage` [skyvern-frontend/src/router.tsx:39]().
- **Credentials**: Secure storage and selection for passwords and credit cards [skyvern-frontend/src/routes/credentials/CredentialsPage.tsx]().
- **TOTP and Magic Links**: Specialized handling for 2FA codes and magic links via `CredentialsTotpTab` [skyvern-frontend/src/routes/credentials/CredentialsTotpTab.tsx:86-191]().

```mermaid
graph LR
    subgraph "Credential Space"
        CredentialsPage["CredentialsPage.tsx"]
        TotpTab["CredentialsTotpTab.tsx"]
        PushForm["PushTotpCodeForm.tsx"]
    end

    subgraph "API Entities"
        SendTotpReq["SendTotpCodeRequest"]
        OtpType["OtpType (Enum)"]
    end

    PushForm -- "calls" --> SendTotpReq
    TotpTab -- "renders" --> PushForm
    PushForm -- "uses" --> OtpType
    CredentialsPage -- "contains" --> TotpTab
```
Sources: [skyvern-frontend/src/routes/credentials/CredentialsTotpTab.tsx](), [skyvern-frontend/src/components/PushTotpCodeForm.tsx]()

## User Experience and Notifications

### Real-time Alerts
The application includes specialized handling for interactive automation steps. The `PushTotpCodeForm` allows users to manually provide verification content when Skyvern requires a code [skyvern-frontend/src/components/PushTotpCodeForm.tsx:143-164]().

### Theme and Styling
Skyvern uses a themeable interface (defaulting to dark mode) managed by `ThemeProvider` [skyvern-frontend/src/App.tsx:34](). Styling is implemented using Tailwind CSS [skyvern-frontend/package.json:112](), with component primitives provided by Radix UI.

Sources: [skyvern-frontend/src/App.tsx](), [skyvern-frontend/src/components/ThemeProvider.tsx]()

## Development and Build Tools

The frontend project is managed via `npm` and `vite`:
- **Development**: `npm run dev` starts the Vite development server [skyvern-frontend/package.json:7]().
- **Testing**: Vitest is used for unit and component testing [skyvern-frontend/package.json:18]().
- **Artifact Server**: A local node-based server (`artifactServer.js`) is used during development to serve local artifacts [skyvern-frontend/package.json:14]().

Sources: [skyvern-frontend/package.json]()

---

# Page: Workflow Editor Architecture

# Workflow Editor Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skyvern-frontend/src/components/AutoResizingTextarea/AutoResizingTextarea.tsx](skyvern-frontend/src/components/AutoResizingTextarea/AutoResizingTextarea.tsx)
- [skyvern-frontend/src/components/ui/select.tsx](skyvern-frontend/src/components/ui/select.tsx)
- [skyvern-frontend/src/components/ui/tooltip.tsx](skyvern-frontend/src/components/ui/tooltip.tsx)
- [skyvern-frontend/src/routes/tasks/create/ExampleCasePill.tsx](skyvern-frontend/src/routes/tasks/create/ExampleCasePill.tsx)
- [skyvern-frontend/src/routes/tasks/create/PromptBox.tsx](skyvern-frontend/src/routes/tasks/create/PromptBox.tsx)
- [skyvern-frontend/src/routes/workflows/components/WorkflowVisualComparisonDrawer.tsx](skyvern-frontend/src/routes/workflows/components/WorkflowVisualComparisonDrawer.tsx)
- [skyvern-frontend/src/routes/workflows/copilot/NarrativeView.checklist.test.tsx](skyvern-frontend/src/routes/workflows/copilot/NarrativeView.checklist.test.tsx)
- [skyvern-frontend/src/routes/workflows/copilot/NarrativeView.collapse.test.tsx](skyvern-frontend/src/routes/workflows/copilot/NarrativeView.collapse.test.tsx)
- [skyvern-frontend/src/routes/workflows/copilot/NarrativeView.test.ts](skyvern-frontend/src/routes/workflows/copilot/NarrativeView.test.ts)
- [skyvern-frontend/src/routes/workflows/copilot/NarrativeView.tsx](skyvern-frontend/src/routes/workflows/copilot/NarrativeView.tsx)
- [skyvern-frontend/src/routes/workflows/copilot/WorkflowCopilotChat.test.ts](skyvern-frontend/src/routes/workflows/copilot/WorkflowCopilotChat.test.ts)
- [skyvern-frontend/src/routes/workflows/copilot/WorkflowCopilotChat.tsx](skyvern-frontend/src/routes/workflows/copilot/WorkflowCopilotChat.tsx)
- [skyvern-frontend/src/routes/workflows/copilot/copilotPhases.test.ts](skyvern-frontend/src/routes/workflows/copilot/copilotPhases.test.ts)
- [skyvern-frontend/src/routes/workflows/copilot/copilotPhases.ts](skyvern-frontend/src/routes/workflows/copilot/copilotPhases.ts)
- [skyvern-frontend/src/routes/workflows/copilot/narrativeState.phaseHint.test.ts](skyvern-frontend/src/routes/workflows/copilot/narrativeState.phaseHint.test.ts)
- [skyvern-frontend/src/routes/workflows/copilot/narrativeState.ts](skyvern-frontend/src/routes/workflows/copilot/narrativeState.ts)
- [skyvern-frontend/src/routes/workflows/copilot/proposalDisposition.ts](skyvern-frontend/src/routes/workflows/copilot/proposalDisposition.ts)
- [skyvern-frontend/src/routes/workflows/copilot/workflowCopilotTypes.ts](skyvern-frontend/src/routes/workflows/copilot/workflowCopilotTypes.ts)
- [skyvern-frontend/src/routes/workflows/debugger/Debugger.tsx](skyvern-frontend/src/routes/workflows/debugger/Debugger.tsx)
- [skyvern-frontend/src/routes/workflows/editor/FlowRenderer.tsx](skyvern-frontend/src/routes/workflows/editor/FlowRenderer.tsx)
- [skyvern-frontend/src/routes/workflows/editor/WorkflowEditor.tsx](skyvern-frontend/src/routes/workflows/editor/WorkflowEditor.tsx)
- [skyvern-frontend/src/routes/workflows/editor/WorkflowHeader.tsx](skyvern-frontend/src/routes/workflows/editor/WorkflowHeader.tsx)
- [skyvern-frontend/src/routes/workflows/editor/Workspace.tsx](skyvern-frontend/src/routes/workflows/editor/Workspace.tsx)
- [skyvern-frontend/src/routes/workflows/editor/helpContent.ts](skyvern-frontend/src/routes/workflows/editor/helpContent.ts)
- [skyvern-frontend/src/routes/workflows/editor/nodes/ConditionalNode/ConditionalNode.tsx](skyvern-frontend/src/routes/workflows/editor/nodes/ConditionalNode/ConditionalNode.tsx)
- [skyvern-frontend/src/routes/workflows/editor/nodes/ConditionalNode/types.ts](skyvern-frontend/src/routes/workflows/editor/nodes/ConditionalNode/types.ts)
- [skyvern-frontend/src/routes/workflows/editor/nodes/NodeActionMenu.tsx](skyvern-frontend/src/routes/workflows/editor/nodes/NodeActionMenu.tsx)
- [skyvern-frontend/src/routes/workflows/editor/nodes/StartNode/StartNode.tsx](skyvern-frontend/src/routes/workflows/editor/nodes/StartNode/StartNode.tsx)
- [skyvern-frontend/src/routes/workflows/editor/nodes/StartNode/types.ts](skyvern-frontend/src/routes/workflows/editor/nodes/StartNode/types.ts)
- [skyvern-frontend/src/routes/workflows/editor/nodes/WorkflowBlockIcon.tsx](skyvern-frontend/src/routes/workflows/editor/nodes/WorkflowBlockIcon.tsx)
- [skyvern-frontend/src/routes/workflows/editor/nodes/components/NodeHeader.tsx](skyvern-frontend/src/routes/workflows/editor/nodes/components/NodeHeader.tsx)
- [skyvern-frontend/src/routes/workflows/editor/nodes/index.ts](skyvern-frontend/src/routes/workflows/editor/nodes/index.ts)
- [skyvern-frontend/src/routes/workflows/editor/nodes/types.ts](skyvern-frontend/src/routes/workflows/editor/nodes/types.ts)
- [skyvern-frontend/src/routes/workflows/editor/panels/WorkflowComparisonPanel.tsx](skyvern-frontend/src/routes/workflows/editor/panels/WorkflowComparisonPanel.tsx)
- [skyvern-frontend/src/routes/workflows/editor/panels/WorkflowNodeLibraryPanel.tsx](skyvern-frontend/src/routes/workflows/editor/panels/WorkflowNodeLibraryPanel.tsx)
- [skyvern-frontend/src/routes/workflows/editor/workflowDuplicate.test.ts](skyvern-frontend/src/routes/workflows/editor/workflowDuplicate.test.ts)
- [skyvern-frontend/src/routes/workflows/editor/workflowDuplicate.ts](skyvern-frontend/src/routes/workflows/editor/workflowDuplicate.ts)
- [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts](skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts)
- [skyvern-frontend/src/routes/workflows/hooks/useDuplicateNodeCallback.ts](skyvern-frontend/src/routes/workflows/hooks/useDuplicateNodeCallback.ts)
- [skyvern-frontend/src/routes/workflows/types/workflowTypes.ts](skyvern-frontend/src/routes/workflows/types/workflowTypes.ts)
- [skyvern-frontend/src/routes/workflows/types/workflowYamlTypes.ts](skyvern-frontend/src/routes/workflows/types/workflowYamlTypes.ts)
- [skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunStream.tsx](skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunStream.tsx)
- [skyvern-frontend/src/store/BlockActionContext.ts](skyvern-frontend/src/store/BlockActionContext.ts)
- [skyvern-frontend/src/store/DebugStoreContext.tsx](skyvern-frontend/src/store/DebugStoreContext.tsx)
- [skyvern-frontend/src/store/WorkflowHasChangesStore.ts](skyvern-frontend/src/store/WorkflowHasChangesStore.ts)
- [skyvern-frontend/src/util/env.test.ts](skyvern-frontend/src/util/env.test.ts)
- [skyvern-frontend/src/util/env.ts](skyvern-frontend/src/util/env.ts)
- [skyvern/forge/sdk/copilot/run_outcome.py](skyvern/forge/sdk/copilot/run_outcome.py)
- [skyvern/forge/sdk/routes/workflow_copilot.py](skyvern/forge/sdk/routes/workflow_copilot.py)
- [skyvern/forge/sdk/schemas/workflow_copilot.py](skyvern/forge/sdk/schemas/workflow_copilot.py)
- [skyvern/forge/sdk/workflow/workflow_definition_converter.py](skyvern/forge/sdk/workflow/workflow_definition_converter.py)
- [skyvern/schemas/workflows.py](skyvern/schemas/workflows.py)
- [tests/unit/test_copilot_run_outcome_event.py](tests/unit/test_copilot_run_outcome_event.py)
- [tests/unit/test_copilot_timeout_wip.py](tests/unit/test_copilot_timeout_wip.py)
- [tests/unit/test_workflow_copilot_cancel.py](tests/unit/test_workflow_copilot_cancel.py)
- [tests/unit/test_workflow_copilot_route.py](tests/unit/test_workflow_copilot_route.py)
- [tests/unit/test_workflow_copilot_route_helpers.py](tests/unit/test_workflow_copilot_route_helpers.py)

</details>



## Purpose and Scope

The Workflow Editor is a React-based visual workflow authoring system built on ReactFlow. Its primary architectural responsibility is bidirectional transformation between the visual graph representation (`AppNode[]` and `Edge[]`) and Skyvern's backend workflow format (`WorkflowDefinitionYAML` with `BlockYAML[]` and `ParameterYAML[]`). The editor implements a layered architecture with clear separation between presentation (React components), transformation (utility functions), and persistence (API integration).

**Key Architectural Responsibilities:**
- Visual graph rendering via ReactFlow with custom node types.
- Bidirectional serialization between graph and YAML formats.
- Automatic layout using the Dagre algorithm with hierarchical nesting support.
- State synchronization across multiple specialized Zustand stores.
- Validation and type-safe parameter management.
- Integration with the Debugger interface for live block execution.

**Sources:** [skyvern-frontend/src/routes/workflows/editor/WorkflowEditor.tsx:15-136](), [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:1-200](), [skyvern-frontend/src/routes/workflows/types/workflowTypes.ts:192-230]()

---

## Architecture Overview

The editor architecture implements a Model-View-Transformation pattern with ReactFlow as the rendering engine. The system maintains two parallel representations of workflows: the visual graph model (`AppNode[]` + `Edge[]`) and the API model (`WorkflowDefinitionYAML`).

**Component Hierarchy and Data Flow:**

```mermaid
graph TB
    subgraph "Entry Point"
        WE["WorkflowEditor<br/>(WorkflowEditor.tsx)"]
        RFP["ReactFlowProvider<br/>(@xyflow/react)"]
    end
    
    subgraph "Core Presentation"
        WS["Workspace<br/>(Workspace.tsx)"]
        FR["FlowRenderer<br/>(FlowRenderer.tsx)"]
        RF["ReactFlow<br/>(@xyflow/react)"]
    end
    
    subgraph "Node Library"
        WNLP["WorkflowNodeLibraryPanel<br/>(panels/WorkflowNodeLibraryPanel.tsx)"]
        ITEMS["nodeLibraryItems[]<br/>(22 block types)"]
    end
    
    subgraph "Custom Nodes"
        NT["nodeTypes Registry<br/>(nodes/index.ts)"]
        TN["TaskNode, LoopNode,<br/>ConditionalNode, etc."]
    end
    
    subgraph "Transformation Layer"
        GE["getElements()<br/>(API → Graph)"]
        GND["generateNodeData()"]
        CTN["convertToNode()"]
        LAY["layout()<br/>(Dagre positioning)"]
        GWB["getWorkflowBlocks()<br/>(Graph → API)"]
        GWBlock["getWorkflowBlock()"]
        GOP["getOrderedBlocks()"]
    end
    
    subgraph "State Stores (Zustand)"
        PARAMS["WorkflowParametersStore"]
        CHANGES["WorkflowHasChangesStore"]
        TITLE["WorkflowTitleStore"]
        PANEL["WorkflowPanelStore"]
        SETTINGS["WorkflowSettingsStore"]
        DEBUG["useDebugStore"]
    end
    
    subgraph "API Layer"
        WQ["useWorkflowQuery<br/>(React Query)"]
        WS_HOOK["useWorkflowSave<br/>(React Query)"]
        API["GET/PUT /workflows/:id"]
    end
    
    WE --> RFP
    RFP --> WS
    WS --> FR
    WS --> WNLP
    FR --> RF
    RF --> NT
    NT --> TN
    WNLP --> ITEMS
    
    WE --> WQ
    WQ --> API
    WQ --> GE
    GE --> GND
    GND --> CTN
    CTN --> LAY
    LAY --> RF
    
    FR --> GWB
    GWB --> GOP
    GOP --> GWBlock
    GWBlock --> WS_HOOK
    WS_HOOK --> API
    
    FR --> PARAMS
    FR --> CHANGES
    FR --> TITLE
    WNLP --> PANEL
```

**Architectural Layers:**

| Layer | Components | Responsibilities |
|-------|------------|------------------|
| **Presentation** | `WorkflowEditor`, `Workspace`, `FlowRenderer` | Component mounting, viewport management, user interactions. |
| **Rendering** | `ReactFlow`, `nodeTypes`, `edgeTypes` | Visual graph rendering, drag-drop, zoom/pan. |
| **Transformation** | `getElements()`, `getWorkflowBlocks()`, `layout()` | Bidirectional conversion, layout calculation. |
| **State** | Zustand stores | Distributed state management, change tracking. |
| **Persistence** | `useWorkflowQuery`, `useWorkflowSave` | API communication, cache invalidation. |

**Sources:** [skyvern-frontend/src/routes/workflows/editor/WorkflowEditor.tsx:107-133](), [skyvern-frontend/src/routes/workflows/editor/FlowRenderer.tsx:42-48](), [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:712-805](), [skyvern-frontend/src/routes/workflows/editor/Workspace.tsx:101-147]()

---

## Component Architecture

### WorkflowEditor Component
The `WorkflowEditor` component ([skyvern-frontend/src/routes/workflows/editor/WorkflowEditor.tsx:19-136]()) is the top-level route component. It fetches workflow data via `useWorkflowQuery` and performs the initial transformation of API data into graph elements.

**Initialization Sequence:**
1. Fetches workflow definition and settings from the backend.
2. Extracts initial parameters using `getInitialParameters()` and populates the `WorkflowParametersStore` ([skyvern-frontend/src/routes/workflows/editor/WorkflowEditor.tsx:46-50]()).
3. Automatically upgrades V1 blocks to V2 sequential format using `upgradeWorkflowBlocksV1toV2()` if necessary ([skyvern-frontend/src/routes/workflows/editor/WorkflowEditor.tsx:72-76]()).
4. Normalizes settings (proxy, model, timeouts) into a `WorkflowSettings` object.
5. Calls `getElements()` to produce the `nodes` and `edges` for ReactFlow ([skyvern-frontend/src/routes/workflows/editor/WorkflowEditor.tsx:104]()).

**Sources:** [skyvern-frontend/src/routes/workflows/editor/WorkflowEditor.tsx:19-136](), [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:1191-1225]()

### FlowRenderer Component
`FlowRenderer` ([skyvern-frontend/src/routes/workflows/editor/FlowRenderer.tsx]()) is the core ReactFlow wrapper. It manages the lifecycle of the graph and coordinate-based interactions.

**Key Features:**
- **Serialization Pipeline**: Implements `constructSaveData()` which aggregates state from multiple stores (nodes, edges, parameters, settings) to build the `WorkflowSaveData` object ([skyvern-frontend/src/routes/workflows/editor/FlowRenderer.tsx:362-402]()).
- **Change Tracking**: Uses `useWorkflowHasChangesStore` to monitor modifications and trigger navigation blockers ([skyvern-frontend/src/routes/workflows/editor/FlowRenderer.tsx:323-328]()).
- **Drag-and-Drop**: Integrates `@dnd-kit/core` with ReactFlow to allow dragging nodes from the library panel onto the canvas ([skyvern-frontend/src/routes/workflows/editor/FlowRenderer.tsx:29-48]()).
- **Context Management**: Provides `WorkflowScopeContext` and `BlockActionContext` to child nodes for operations like deletion, duplication, and transmutation.

**Sources:** [skyvern-frontend/src/routes/workflows/editor/FlowRenderer.tsx:19-156](), [skyvern-frontend/src/routes/workflows/editor/FlowRenderer.tsx:362-402]()

### Workspace and Debugger Interface
The `Workspace` component ([skyvern-frontend/src/routes/workflows/editor/Workspace.tsx]()) splits the UI between the `FlowRenderer` and the interactive side panels.

**The Debugger interface includes:**
- **DebuggerRun**: Controls for starting, stopping, and resuming workflow runs in a debug session ([skyvern-frontend/src/routes/workflows/editor/Workspace.tsx:109-110]()).
- **BrowserStream**: A live VNC stream of the browser session used during debugging ([skyvern-frontend/src/routes/workflows/editor/Workspace.tsx:104]()).
- **Node Controls**: Each node in the graph can be individually triggered in "Debug Mode" via the `NodeHeader` component, which sends a `block_labels` payload to the debug session API ([skyvern-frontend/src/routes/workflows/editor/nodes/components/NodeHeader.tsx:173-183]()).

**Sources:** [skyvern-frontend/src/routes/workflows/editor/Workspace.tsx:81-124](), [skyvern-frontend/src/routes/workflows/editor/nodes/components/NodeHeader.tsx:147-216]()

---

## Data Transformation and Serialization

### API to Graph (getElements)
The `getElements` utility ([skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:712-805]()) transforms the backend `BlockYAML` list into ReactFlow elements.

```mermaid
sequenceDiagram
    participant API as WorkflowApiResponse
    participant GE as getElements()
    participant GND as generateNodeData()
    participant CTN as convertToNode()
    participant LAY as layout()
    
    API->>GE: blocks, settings
    GE->>GND: blocks (recursive)
    GND-->>GE: nodeData (with IDs)
    
    loop for each nodeData
        GE->>CTN: block data
        CTN-->>GE: ReactFlow Node
    end
    
    GE->>LAY: nodes, edges
    LAY-->>GE: Positioned Elements
```

**Sources:** [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:712-805](), [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:906-926]()

### Graph to API (getWorkflowBlocks)
Serialization occurs in `getWorkflowBlocks()` ([skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:1598-1678]()), which uses topological sorting to determine execution order.

**Topological Sorting:**
The `getOrderedBlocks()` function ([skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:1680-1748]()) traverses the graph starting from the `StartNode`, following the `next_block_label` (edges) to build a sequential list of blocks. It handles nested structures (loops and conditionals) by recursively calling itself for child blocks found within container nodes.

**Sources:** [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:1598-1748](), [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:1072-1595]()

---

## Node Library Panel

The `WorkflowNodeLibraryPanel` ([skyvern-frontend/src/routes/workflows/editor/panels/WorkflowNodeLibraryPanel.tsx]()) defines the available block types.

| Category | Node Types | Implementation |
| :--- | :--- | :--- |
| **Automation** | `login`, `navigation`, `action`, `extraction` | Uses ForgeAgent loops. |
| **Logic** | `conditional`, `loop`, `wait`, `validation` | Control flow and checks. |
| **Integrations** | `sendEmail`, `httpRequest`, `googleSheetsRead` | External API interactions. |
| **Parsing** | `fileParser`, `pdfParser` | Data transformation. |

**Sources:** [skyvern-frontend/src/routes/workflows/editor/panels/WorkflowNodeLibraryPanel.tsx:14-280]()

---

## State Management

The editor relies on several Zustand stores to maintain synchronization:

- **WorkflowParametersStore**: Manages `WorkflowParameter`, `ContextParameter`, and various `CredentialParameter` types ([skyvern-frontend/src/routes/workflows/editor/types.ts:126-131]()).
- **WorkflowHasChangesStore**: Tracks the "dirty" state of the editor and provides the `useWorkflowSave` hook for persistence ([skyvern-frontend/src/store/WorkflowHasChangesStore.ts:51-83]()).
- **BlockOutputStore**: Stores the results of block executions during a debug session ([skyvern-frontend/src/routes/workflows/editor/nodes/components/NodeHeader.tsx:61]()).
- **WorkflowSettingsStore**: Holds workflow-level configuration like `proxy_location` and `webhook_callback_url` ([skyvern-frontend/src/routes/workflows/editor/nodes/StartNode/StartNode.tsx:19]()).

**Sources:** [skyvern-frontend/src/store/WorkflowHasChangesStore.ts:29-83](), [skyvern-frontend/src/routes/workflows/editor/WorkflowEditor.tsx:30-36]()

---

## Layout and Rendering

The layout engine ([skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:265-439]()) uses `dagre` to compute node positions.

**Hierarchical Layout Strategy:**
1. **Inner Layout**: Child blocks within a `ForLoopBlock` or `ConditionalBlock` are laid out first to determine the container's required dimensions ([skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:275-320]()).
2. **Container Measurement**: Width is calculated based on nesting depth to ensure parent nodes encapsulate children ([skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:245-253]()).
3. **Global Layout**: Top-level nodes and containers are positioned using a global Dagre pass ([skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:379-436]()).

**Sources:** [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:142-187](), [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:265-439]()

---

# Page: Graph Rendering and Layout

# Graph Rendering and Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skyvern-frontend/src/components/RadialMenu.tsx](skyvern-frontend/src/components/RadialMenu.tsx)
- [skyvern-frontend/src/components/Splitter.tsx](skyvern-frontend/src/components/Splitter.tsx)
- [skyvern-frontend/src/routes/workflows/components/WorkflowVisualComparisonDrawer.tsx](skyvern-frontend/src/routes/workflows/components/WorkflowVisualComparisonDrawer.tsx)
- [skyvern-frontend/src/routes/workflows/debugger/Debugger.tsx](skyvern-frontend/src/routes/workflows/debugger/Debugger.tsx)
- [skyvern-frontend/src/routes/workflows/editor/FlowRenderer.tsx](skyvern-frontend/src/routes/workflows/editor/FlowRenderer.tsx)
- [skyvern-frontend/src/routes/workflows/editor/WorkflowAddMenu.tsx](skyvern-frontend/src/routes/workflows/editor/WorkflowAddMenu.tsx)
- [skyvern-frontend/src/routes/workflows/editor/WorkflowAdderBusy.css](skyvern-frontend/src/routes/workflows/editor/WorkflowAdderBusy.css)
- [skyvern-frontend/src/routes/workflows/editor/WorkflowAdderBusy.tsx](skyvern-frontend/src/routes/workflows/editor/WorkflowAdderBusy.tsx)
- [skyvern-frontend/src/routes/workflows/editor/WorkflowEditor.tsx](skyvern-frontend/src/routes/workflows/editor/WorkflowEditor.tsx)
- [skyvern-frontend/src/routes/workflows/editor/__tests__/WorkflowAddMenu.test.tsx](skyvern-frontend/src/routes/workflows/editor/__tests__/WorkflowAddMenu.test.tsx)
- [skyvern-frontend/src/routes/workflows/editor/collapse/useNodeCollapseStore.test.tsx](skyvern-frontend/src/routes/workflows/editor/collapse/useNodeCollapseStore.test.tsx)
- [skyvern-frontend/src/routes/workflows/editor/collapse/useNodeCollapseStore.ts](skyvern-frontend/src/routes/workflows/editor/collapse/useNodeCollapseStore.ts)
- [skyvern-frontend/src/routes/workflows/editor/constants.ts](skyvern-frontend/src/routes/workflows/editor/constants.ts)
- [skyvern-frontend/src/routes/workflows/editor/edges/EdgeWithAddButton.tsx](skyvern-frontend/src/routes/workflows/editor/edges/EdgeWithAddButton.tsx)
- [skyvern-frontend/src/routes/workflows/editor/helpContent.ts](skyvern-frontend/src/routes/workflows/editor/helpContent.ts)
- [skyvern-frontend/src/routes/workflows/editor/hooks/useWorkflowEditorMode.test.tsx](skyvern-frontend/src/routes/workflows/editor/hooks/useWorkflowEditorMode.test.tsx)
- [skyvern-frontend/src/routes/workflows/editor/hooks/useWorkflowEditorMode.ts](skyvern-frontend/src/routes/workflows/editor/hooks/useWorkflowEditorMode.ts)
- [skyvern-frontend/src/routes/workflows/editor/nodes/ActionNode/ActionNode.tsx](skyvern-frontend/src/routes/workflows/editor/nodes/ActionNode/ActionNode.tsx)
- [skyvern-frontend/src/routes/workflows/editor/nodes/CodeBlockNode/CodeBlockNode.tsx](skyvern-frontend/src/routes/workflows/editor/nodes/CodeBlockNode/CodeBlockNode.tsx)
- [skyvern-frontend/src/routes/workflows/editor/nodes/DownloadNode/DownloadNode.tsx](skyvern-frontend/src/routes/workflows/editor/nodes/DownloadNode/DownloadNode.tsx)
- [skyvern-frontend/src/routes/workflows/editor/nodes/ExtractionNode/ExtractionNode.tsx](skyvern-frontend/src/routes/workflows/editor/nodes/ExtractionNode/ExtractionNode.tsx)
- [skyvern-frontend/src/routes/workflows/editor/nodes/FileDownloadNode/FileDownloadNode.tsx](skyvern-frontend/src/routes/workflows/editor/nodes/FileDownloadNode/FileDownloadNode.tsx)
- [skyvern-frontend/src/routes/workflows/editor/nodes/FileParserNode/FileParserNode.tsx](skyvern-frontend/src/routes/workflows/editor/nodes/FileParserNode/FileParserNode.tsx)
- [skyvern-frontend/src/routes/workflows/editor/nodes/LoginNode/LoginNode.tsx](skyvern-frontend/src/routes/workflows/editor/nodes/LoginNode/LoginNode.tsx)
- [skyvern-frontend/src/routes/workflows/editor/nodes/LoopNode/LoopNode.tsx](skyvern-frontend/src/routes/workflows/editor/nodes/LoopNode/LoopNode.tsx)
- [skyvern-frontend/src/routes/workflows/editor/nodes/NavigationNode/NavigationNode.tsx](skyvern-frontend/src/routes/workflows/editor/nodes/NavigationNode/NavigationNode.tsx)
- [skyvern-frontend/src/routes/workflows/editor/nodes/NodeAdderNode/NodeAdderNode.tsx](skyvern-frontend/src/routes/workflows/editor/nodes/NodeAdderNode/NodeAdderNode.tsx)
- [skyvern-frontend/src/routes/workflows/editor/nodes/PDFParserNode/PDFParserNode.tsx](skyvern-frontend/src/routes/workflows/editor/nodes/PDFParserNode/PDFParserNode.tsx)
- [skyvern-frontend/src/routes/workflows/editor/nodes/SendEmailNode/SendEmailNode.tsx](skyvern-frontend/src/routes/workflows/editor/nodes/SendEmailNode/SendEmailNode.tsx)
- [skyvern-frontend/src/routes/workflows/editor/nodes/StartNode/StartNode.tsx](skyvern-frontend/src/routes/workflows/editor/nodes/StartNode/StartNode.tsx)
- [skyvern-frontend/src/routes/workflows/editor/nodes/StartNode/types.ts](skyvern-frontend/src/routes/workflows/editor/nodes/StartNode/types.ts)
- [skyvern-frontend/src/routes/workflows/editor/nodes/TaskNode/TaskNode.tsx](skyvern-frontend/src/routes/workflows/editor/nodes/TaskNode/TaskNode.tsx)
- [skyvern-frontend/src/routes/workflows/editor/nodes/Taskv2Node/Taskv2Node.tsx](skyvern-frontend/src/routes/workflows/editor/nodes/Taskv2Node/Taskv2Node.tsx)
- [skyvern-frontend/src/routes/workflows/editor/nodes/Taskv2Node/types.ts](skyvern-frontend/src/routes/workflows/editor/nodes/Taskv2Node/types.ts)
- [skyvern-frontend/src/routes/workflows/editor/nodes/TextPromptNode/TextPromptNode.tsx](skyvern-frontend/src/routes/workflows/editor/nodes/TextPromptNode/TextPromptNode.tsx)
- [skyvern-frontend/src/routes/workflows/editor/nodes/UploadNode/UploadNode.tsx](skyvern-frontend/src/routes/workflows/editor/nodes/UploadNode/UploadNode.tsx)
- [skyvern-frontend/src/routes/workflows/editor/nodes/ValidationNode/ValidationNode.tsx](skyvern-frontend/src/routes/workflows/editor/nodes/ValidationNode/ValidationNode.tsx)
- [skyvern-frontend/src/routes/workflows/editor/nodes/ValidationNode/types.ts](skyvern-frontend/src/routes/workflows/editor/nodes/ValidationNode/types.ts)
- [skyvern-frontend/src/routes/workflows/editor/nodes/WorkflowBlockIcon.tsx](skyvern-frontend/src/routes/workflows/editor/nodes/WorkflowBlockIcon.tsx)
- [skyvern-frontend/src/routes/workflows/editor/nodes/index.ts](skyvern-frontend/src/routes/workflows/editor/nodes/index.ts)
- [skyvern-frontend/src/routes/workflows/editor/nodes/types.ts](skyvern-frontend/src/routes/workflows/editor/nodes/types.ts)
- [skyvern-frontend/src/routes/workflows/editor/panels/WorkflowComparisonPanel.tsx](skyvern-frontend/src/routes/workflows/editor/panels/WorkflowComparisonPanel.tsx)
- [skyvern-frontend/src/routes/workflows/editor/panels/WorkflowNodeLibraryPanel.tsx](skyvern-frontend/src/routes/workflows/editor/panels/WorkflowNodeLibraryPanel.tsx)
- [skyvern-frontend/src/routes/workflows/editor/reactFlowOverrideStyles.css](skyvern-frontend/src/routes/workflows/editor/reactFlowOverrideStyles.css)
- [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts](skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts)
- [skyvern-frontend/src/routes/workflows/hooks/__tests__/useBrowserLoadingFlag.test.tsx](skyvern-frontend/src/routes/workflows/hooks/__tests__/useBrowserLoadingFlag.test.tsx)
- [skyvern-frontend/src/routes/workflows/hooks/useBrowserLoadingFlag.ts](skyvern-frontend/src/routes/workflows/hooks/useBrowserLoadingFlag.ts)
- [skyvern-frontend/src/routes/workflows/hooks/useSopToBlocksMutation.ts](skyvern-frontend/src/routes/workflows/hooks/useSopToBlocksMutation.ts)
- [skyvern-frontend/src/routes/workflows/types/workflowTypes.ts](skyvern-frontend/src/routes/workflows/types/workflowTypes.ts)
- [skyvern-frontend/src/routes/workflows/types/workflowYamlTypes.ts](skyvern-frontend/src/routes/workflows/types/workflowYamlTypes.ts)
- [skyvern-frontend/src/store/RecordedBlocksStore.ts](skyvern-frontend/src/store/RecordedBlocksStore.ts)
- [skyvern-frontend/src/store/SettingsStore.test.ts](skyvern-frontend/src/store/SettingsStore.test.ts)
- [skyvern-frontend/src/store/SettingsStore.ts](skyvern-frontend/src/store/SettingsStore.ts)
- [skyvern-frontend/src/store/WorkflowHasChangesStore.ts](skyvern-frontend/src/store/WorkflowHasChangesStore.ts)
- [skyvern-frontend/src/store/WorkflowPanelStore.test.ts](skyvern-frontend/src/store/WorkflowPanelStore.test.ts)
- [skyvern-frontend/src/store/WorkflowPanelStore.ts](skyvern-frontend/src/store/WorkflowPanelStore.ts)
- [skyvern/forge/sdk/workflow/workflow_definition_converter.py](skyvern/forge/sdk/workflow/workflow_definition_converter.py)
- [skyvern/schemas/workflows.py](skyvern/schemas/workflows.py)

</details>



This document describes the graph rendering and layout system used in the Skyvern workflow editor frontend. The system is responsible for positioning workflow blocks as nodes in a visual directed graph, handling nested structures (loops and conditionals), and managing node/edge visibility for conditional branches.

For information about the overall workflow editor architecture, see [7.1 Workflow Editor Architecture](). For information about parameter management in the editor, see [7.3 Parameter and Settings Management]().

---

## Overview

The workflow editor uses **ReactFlow** as the graph rendering library and **Dagre** for automatic hierarchical layout. The layout system handles three distinct node types: top-level blocks, loop-nested blocks, and conditional branch blocks. Each requires special positioning logic to ensure proper visual hierarchy and readability.

The core layout implementation resides in `layout` function at [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:265-439]() and handles:

- Automatic node positioning using hierarchical layout algorithms.
- Dynamic sizing for loop and conditional container nodes.
- Visibility management for conditional branches.
- Edge routing and connection management.
- Node nesting depth calculation.

**Sources**: [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:1-1873](), [skyvern-frontend/src/routes/workflows/editor/FlowRenderer.tsx:1-163]()

---

## Layout Architecture

### Component Hierarchy

The following diagram maps high-level rendering concepts to specific code entities within the frontend.

```mermaid
graph TB
    ReactFlow["ReactFlow (FlowRenderer.tsx)"]
    LayoutEngine["Layout Engine (layout function)"]
    NodeManager["Node Manager (convertToNode)"]
    EdgeManager["Edge Manager (reconstructConditionalStructure)"]
    VisibilityMgr["Visibility Manager (updateNodeAndDescendantsVisibility)"]
    
    ReactFlow --> LayoutEngine
    ReactFlow --> NodeManager
    ReactFlow --> EdgeManager
    ReactFlow --> VisibilityMgr
    
    LayoutEngine --> DagreLib["@dagrejs/dagre"]
    NodeManager --> AppNode["AppNode (nodes/index.ts)"]
    EdgeManager --> ReactFlowEdge["Edge (xyflow/react)"]
    
    AppNode --> WorkflowBlockNode["WorkflowBlockNode"]
    AppNode --> UtilityNode["StartNode / NodeAdderNode"]
    
    WorkflowBlockNode --> ConditionalNode["ConditionalNode"]
    WorkflowBlockNode --> LoopNode["LoopNode"]
    WorkflowBlockNode --> TaskNode["TaskNode"]
```

**Sources**: [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:142-439](), [skyvern-frontend/src/routes/workflows/editor/nodes/index.ts:53-88](), [skyvern-frontend/src/routes/workflows/editor/FlowRenderer.tsx:42-48]()

---

## Core Layout Algorithm

### Main Layout Function

The `layout()` function at [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:265-439]() orchestrates the entire layout process. It separates nodes into hierarchies and layouts them in passes.

**Process**:
1.  **Loop Node Layout**: Layout children of each loop node independently [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:272-308]().
2.  **Conditional Node Layout**: Layout children of each conditional branch [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:310-348]().
3.  **Top-Level Layout**: Layout all top-level nodes (those without a `parentId`) [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:350-415]().
4.  **Depth Sorting**: Sort nodes by nesting depth to ensure proper rendering order in the DOM [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:420-422]().

```mermaid
graph TD
    Start["layout(nodes, edges)"]
    
    FilterLoop["Filter Loop Nodes"]
    LayoutLoopChildren["For each loop: layoutUtil(childNodes, childEdges)"]
    
    FilterCond["Filter Conditional Nodes"]
    LayoutCondChildren["For each conditional: layoutUtil(branchNodes, branchEdges)"]
    
    FilterTopLevel["Filter Top-Level Nodes"]
    SynthEdges["Create Synthetic Edges (for merge targets)"]
    LayoutTopLevel["layoutUtil(topLevelNodes, edges + syntheticEdges)"]
    
    SortByDepth["Sort All Nodes by computeDepth"]
    CombineHidden["Combine with Hidden Nodes"]
    
    Return["Return {nodes, edges}"]
    
    Start --> FilterLoop
    FilterLoop --> LayoutLoopChildren
    LayoutLoopChildren --> FilterCond
    FilterCond --> LayoutCondChildren
    LayoutCondChildren --> FilterTopLevel
    FilterTopLevel --> SynthEdges
    SynthEdges --> LayoutTopLevel
    LayoutTopLevel --> SortByDepth
    SortByDepth --> CombineHidden
    CombineHidden --> Return
```

**Key Characteristics**:
-   **Hierarchical Processing**: Nested structures are laid out independently before top-level layout.
-   **Position Reset**: Child node positions are reset to `(0,0)` before layout to avoid stale coordinates [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:286-290]().
-   **Synthetic Edges**: Conditional blocks use invisible edges to merge branches for proper spacing [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:362-382]().
-   **Depth Ordering**: Parent nodes must render before children to ensure proper DOM hierarchy.

**Sources**: [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:265-439]()

---

## Dagre Integration

### layoutUtil Function

The `layoutUtil()` function at [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:142-187]() wraps the Dagre layout algorithm.

```mermaid
graph LR
    Input["Input Nodes + Edges"]
    CreateGraph["Create Dagre Graph (graphlib.Graph)"]
    SetConfig["Set Graph Config (rankdir: TB)"]
    
    AddEdges["Add Edges (g.setEdge)"]
    AddNodes["Add Nodes with measured sizes"]
    
    RunDagre["Execute Dagre.layout"]
    
    AdjustPositions["Adjust Positions (center to top-left)"]
    
    Output["Return Positioned Nodes"]
    
    Input --> CreateGraph
    CreateGraph --> SetConfig
    SetConfig --> AddEdges
    AddEdges --> AddNodes
    AddNodes --> RunDagre
    RunDagre --> AdjustPositions
    AdjustPositions --> Output
```

**Key Parameters**:
-   `rankdir: "TB"`: Top-to-bottom layout direction [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:153]().
-   `marginx`: Horizontal margin for loop/conditional containers.
-   `marginy: 225`: Vertical margin to account for container headers [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:156]().
-   Node dimensions are retrieved from `node.measured?.width/height` or computed for loops/conditionals [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:167-168]().

**Position Adjustment**: Dagre uses center-center anchoring, but ReactFlow uses top-left. The function converts by subtracting half the node dimensions: `x = dagreNode.x - (node.measured?.width ?? 0) / 2` [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:182-183]().

**Sources**: [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:142-187]()

---

## Dynamic Node Sizing

### Nesting-Based Width Calculation

Loop and conditional nodes dynamically size themselves based on nesting depth to ensure visual hierarchy.

| Function | Purpose | Location |
| :--- | :--- | :--- |
| `getLoopNodeWidth()` | Calculate width based on max nesting level | [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:245-249]() |
| `maxNestingLevel()` | Find deepest nesting in workflow | [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:251-253]() |
| `getNestingLevel()` | Calculate depth for specific node | [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:255-263]() |

**Width Formula**:
`width = 450 + (maxNesting - currentNesting) * 50` [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:246]().

This ensures innermost nodes have a 450px base width, while each parent level is 50px wider.

**Sources**: [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:245-263]()

---

## Visibility Management

### Conditional Branch Visibility

The `updateNodeAndDescendantsVisibility()` function at [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:198-243]() manages which nodes are visible based on active conditional branches.

**Branch Selection Logic**:
-   Each conditional node has an `activeBranchId` in its data [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:223]().
-   Nodes store `conditionalBranchId` and `conditionalNodeId` metadata.
-   Only nodes matching the active branch are shown; nested conditionals respect their own active branch independently [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:226-235]().

**Sources**: [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:198-243]()

### Descendant Traversal

The `descendants()` function at [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:189-192]() recursively finds all child nodes:

```javascript
export function descendants(nodes: Array<AppNode>, id: string): Array<AppNode> {
  const children = nodes.filter((n) => n.parentId === id);
  return children.concat(...children.map((c) => descendants(nodes, c.id)));
}
```

**Sources**: [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:189-192]()

---

## Edge Management

### Edge Types and Visibility

The system uses specific edge types to handle workflow flow and visual editing.

| Edge Type | Purpose | Visibility |
| :--- | :--- | :--- |
| `edgeWithAddButton` | Normal workflow edges with add button | Always visible (if parent visible) |
| `default` | Simple edges without add button | Used in conditional branches |
| Synthetic edges | Layout hints for conditional merges | Hidden (`strokeWidth: 0`) |

**Conditional Branch Edges**: At [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:1111-1175](), edges within conditional branches store metadata linking them to the parent conditional block.

**Sources**: [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:278-382](), [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:1111-1175](), [skyvern-frontend/src/routes/workflows/editor/constants.ts:64]()

---

## Conditional Block Reconstruction

### Deserialization from Backend

The `reconstructConditionalStructure()` function at [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:1012-1175]() rebuilds the nested conditional structure from flat block arrays returned by the backend.

**Key Logic**:
1.  **collectLabelsForBranch()** [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:979-999](): Follows `next_block_label` chains to determine branch membership.
2.  **Utility Nodes**: Creates `START` and `NodeAdder` utility nodes for each branch to provide handles for adding blocks [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:1071-1100]().
3.  **Metadata Injection**: Sets `conditionalBranchId`, `conditionalNodeId`, and `conditionalMergeLabel` on nodes within branches [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:1062-1064]().

**Sources**: [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:979-1175]()

---

## Node Type System

### Type Mapping and Implementation

The following diagram bridges the block types defined in the YAML/API space to the React components that render them.

```mermaid
graph LR
    YAML["WorkflowBlockType (workflowTypes.ts)"]
    ReactFlowNodes["AppNode (nodes/index.ts)"]
    Components["Node Components"]

    YAML -- "task" --> ReactFlowNodes -- "TaskNode" --> Components
    YAML -- "conditional" --> ReactFlowNodes -- "ConditionalNode" --> Components
    YAML -- "for_loop" --> ReactFlowNodes -- "LoopNode" --> Components
    YAML -- "action" --> ReactFlowNodes -- "ActionNode" --> Components
    YAML -- "navigation" --> ReactFlowNodes -- "NavigationNode" --> Components
    YAML -- "login" --> ReactFlowNodes -- "LoginNode" --> Components
```

**Node Identification Functions**:
-   `isWorkflowBlockNode(node)`: Returns true for all workflow blocks [skyvern-frontend/src/routes/workflows/editor/nodes/index.ts:84-86]().
-   `isStartNode(node)`: Type guard for `StartNode` [skyvern-frontend/src/routes/workflows/editor/nodes/StartNode/types.ts:60]().
-   `isLoopNode(node)`: Type guard for `LoopNode` [skyvern-frontend/src/routes/workflows/editor/nodes/LoopNode/types.ts:46]().

**Sources**: [skyvern-frontend/src/routes/workflows/editor/nodes/index.ts:53-116](), [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:64-90](), [skyvern-frontend/src/routes/workflows/types/workflowTypes.ts:221-255]()

### Node Data Structure

All workflow block nodes share a common `NodeBaseData` structure defined in [skyvern-frontend/src/routes/workflows/editor/nodes/types.ts:4-21]().

| Field | Purpose |
| :--- | :--- |
| `label` | Unique block identifier (string). |
| `continueOnFailure` | Boolean flag for error handling. |
| `editable` | Boolean flag for read-only vs edit mode. |
| `conditionalBranchId` | Identifies which branch of a conditional the node belongs to. |
| `conditionalNodeId` | The ID of the parent `ConditionalNode`. |

**Sources**: [skyvern-frontend/src/routes/workflows/editor/nodes/types.ts:4-21]()

---

## Integration with ReactFlow

### ReactFlow Configuration

The `FlowRenderer` component [skyvern-frontend/src/routes/workflows/editor/FlowRenderer.tsx:47-133]() configures the main canvas:

-   **nodeTypes**: Maps node strings (e.g., "task") to React components [skyvern-frontend/src/routes/workflows/editor/nodes/index.ts:95-116]().
-   **edgeTypes**: Maps edge strings to custom edge components [skyvern-frontend/src/routes/workflows/editor/edges/index.ts]().
-   **onNodesChange / onEdgesChange**: Standard ReactFlow handlers for interactivity [skyvern-frontend/src/routes/workflows/editor/FlowRenderer.tsx:52-54]().

**Sources**: [skyvern-frontend/src/routes/workflows/editor/FlowRenderer.tsx:42-156](), [skyvern-frontend/src/routes/workflows/editor/nodes/index.ts:90-116]()

### Layout Trigger Points

Layout is recalculated when:
1.  **Workflow Loaded**: Initial node positioning via `getElements` [skyvern-frontend/src/routes/workflows/editor/WorkflowEditor.tsx:133-137]().
2.  **Node Added/Removed**: Structure changes handled by `createNode` or deletion logic [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:603-625]().
3.  **Conditional Branch Switched**: Visibility changes trigger re-layout through `updateNodeAndDescendantsVisibility` [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:198-243]().
4.  **Node Measured**: ReactFlow measures node dimensions (`useNodesInitialized`), which triggers `layout()` to use accurate sizes [skyvern-frontend/src/routes/workflows/editor/FlowRenderer.tsx:50]().

**Sources**: [skyvern-frontend/src/routes/workflows/editor/WorkflowEditor.tsx:73-137](), [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:265-439](), [skyvern-frontend/src/routes/workflows/editor/FlowRenderer.tsx:42-156]()

---

# Page: Parameter and Settings Management

# Parameter and Settings Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skyvern-frontend/src/components/HelpTooltip.tsx](skyvern-frontend/src/components/HelpTooltip.tsx)
- [skyvern-frontend/src/components/SwitchBar.tsx](skyvern-frontend/src/components/SwitchBar.tsx)
- [skyvern-frontend/src/components/Timer.tsx](skyvern-frontend/src/components/Timer.tsx)
- [skyvern-frontend/src/components/WorkflowBlockInput.tsx](skyvern-frontend/src/components/WorkflowBlockInput.tsx)
- [skyvern-frontend/src/components/WorkflowBlockInputSet.tsx](skyvern-frontend/src/components/WorkflowBlockInputSet.tsx)
- [skyvern-frontend/src/components/WorkflowBlockInputTextarea.tsx](skyvern-frontend/src/components/WorkflowBlockInputTextarea.tsx)
- [skyvern-frontend/src/components/icons/OutputIcon.tsx](skyvern-frontend/src/components/icons/OutputIcon.tsx)
- [skyvern-frontend/src/routes/browserSessions/hooks/useBrowserSessionsQuery.ts](skyvern-frontend/src/routes/browserSessions/hooks/useBrowserSessionsQuery.ts)
- [skyvern-frontend/src/routes/browserSessions/hooks/useCloseBrowserSessionMutation.ts](skyvern-frontend/src/routes/browserSessions/hooks/useCloseBrowserSessionMutation.ts)
- [skyvern-frontend/src/routes/workflows/components/SourceParameterKeySelector.tsx](skyvern-frontend/src/routes/workflows/components/SourceParameterKeySelector.tsx)
- [skyvern-frontend/src/routes/workflows/components/WorkflowVisualComparisonDrawer.tsx](skyvern-frontend/src/routes/workflows/components/WorkflowVisualComparisonDrawer.tsx)
- [skyvern-frontend/src/routes/workflows/debugger/Debugger.tsx](skyvern-frontend/src/routes/workflows/debugger/Debugger.tsx)
- [skyvern-frontend/src/routes/workflows/editor/FlowRenderer.tsx](skyvern-frontend/src/routes/workflows/editor/FlowRenderer.tsx)
- [skyvern-frontend/src/routes/workflows/editor/WorkflowEditor.tsx](skyvern-frontend/src/routes/workflows/editor/WorkflowEditor.tsx)
- [skyvern-frontend/src/routes/workflows/editor/helpContent.ts](skyvern-frontend/src/routes/workflows/editor/helpContent.ts)
- [skyvern-frontend/src/routes/workflows/editor/nodes/CodeBlockNode/types.ts](skyvern-frontend/src/routes/workflows/editor/nodes/CodeBlockNode/types.ts)
- [skyvern-frontend/src/routes/workflows/editor/nodes/DownloadNode/types.ts](skyvern-frontend/src/routes/workflows/editor/nodes/DownloadNode/types.ts)
- [skyvern-frontend/src/routes/workflows/editor/nodes/FileParserNode/types.ts](skyvern-frontend/src/routes/workflows/editor/nodes/FileParserNode/types.ts)
- [skyvern-frontend/src/routes/workflows/editor/nodes/LoopNode/types.ts](skyvern-frontend/src/routes/workflows/editor/nodes/LoopNode/types.ts)
- [skyvern-frontend/src/routes/workflows/editor/nodes/SendEmailNode/types.ts](skyvern-frontend/src/routes/workflows/editor/nodes/SendEmailNode/types.ts)
- [skyvern-frontend/src/routes/workflows/editor/nodes/StartNode/StartNode.tsx](skyvern-frontend/src/routes/workflows/editor/nodes/StartNode/StartNode.tsx)
- [skyvern-frontend/src/routes/workflows/editor/nodes/StartNode/types.ts](skyvern-frontend/src/routes/workflows/editor/nodes/StartNode/types.ts)
- [skyvern-frontend/src/routes/workflows/editor/nodes/TaskNode/TaskNodeParametersPanel.tsx](skyvern-frontend/src/routes/workflows/editor/nodes/TaskNode/TaskNodeParametersPanel.tsx)
- [skyvern-frontend/src/routes/workflows/editor/nodes/TaskNode/types.ts](skyvern-frontend/src/routes/workflows/editor/nodes/TaskNode/types.ts)
- [skyvern-frontend/src/routes/workflows/editor/nodes/TextPromptNode/types.ts](skyvern-frontend/src/routes/workflows/editor/nodes/TextPromptNode/types.ts)
- [skyvern-frontend/src/routes/workflows/editor/nodes/UploadNode/types.ts](skyvern-frontend/src/routes/workflows/editor/nodes/UploadNode/types.ts)
- [skyvern-frontend/src/routes/workflows/editor/nodes/WorkflowBlockIcon.tsx](skyvern-frontend/src/routes/workflows/editor/nodes/WorkflowBlockIcon.tsx)
- [skyvern-frontend/src/routes/workflows/editor/nodes/WorkflowBlockParameterSelect.tsx](skyvern-frontend/src/routes/workflows/editor/nodes/WorkflowBlockParameterSelect.tsx)
- [skyvern-frontend/src/routes/workflows/editor/nodes/index.ts](skyvern-frontend/src/routes/workflows/editor/nodes/index.ts)
- [skyvern-frontend/src/routes/workflows/editor/nodes/types.ts](skyvern-frontend/src/routes/workflows/editor/nodes/types.ts)
- [skyvern-frontend/src/routes/workflows/editor/panels/WorkflowComparisonPanel.tsx](skyvern-frontend/src/routes/workflows/editor/panels/WorkflowComparisonPanel.tsx)
- [skyvern-frontend/src/routes/workflows/editor/panels/WorkflowNodeLibraryPanel.tsx](skyvern-frontend/src/routes/workflows/editor/panels/WorkflowNodeLibraryPanel.tsx)
- [skyvern-frontend/src/routes/workflows/editor/panels/WorkflowParameterEditPanel.tsx](skyvern-frontend/src/routes/workflows/editor/panels/WorkflowParameterEditPanel.tsx)
- [skyvern-frontend/src/routes/workflows/editor/panels/WorkflowParametersPanel.tsx](skyvern-frontend/src/routes/workflows/editor/panels/WorkflowParametersPanel.tsx)
- [skyvern-frontend/src/routes/workflows/editor/types.test.ts](skyvern-frontend/src/routes/workflows/editor/types.test.ts)
- [skyvern-frontend/src/routes/workflows/editor/types.ts](skyvern-frontend/src/routes/workflows/editor/types.ts)
- [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts](skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts)
- [skyvern-frontend/src/routes/workflows/hooks/useDebugSessionBlockOutputsQuery.ts](skyvern-frontend/src/routes/workflows/hooks/useDebugSessionBlockOutputsQuery.ts)
- [skyvern-frontend/src/routes/workflows/hooks/useLabelChangeHandler.ts](skyvern-frontend/src/routes/workflows/hooks/useLabelChangeHandler.ts)
- [skyvern-frontend/src/routes/workflows/types/workflowTypes.ts](skyvern-frontend/src/routes/workflows/types/workflowTypes.ts)
- [skyvern-frontend/src/routes/workflows/types/workflowYamlTypes.ts](skyvern-frontend/src/routes/workflows/types/workflowYamlTypes.ts)
- [skyvern-frontend/src/store/WorkflowHasChangesStore.ts](skyvern-frontend/src/store/WorkflowHasChangesStore.ts)
- [skyvern/forge/sdk/workflow/workflow_definition_converter.py](skyvern/forge/sdk/workflow/workflow_definition_converter.py)
- [skyvern/schemas/workflows.py](skyvern/schemas/workflows.py)

</details>



This document describes how workflow parameters and settings are defined, edited, stored, and converted for execution in the Skyvern workflow editor. Parameters provide dynamic inputs to workflows, while settings control workflow-level behavior like proxy configuration and browser persistence.

## Purpose and Scope

The parameter and settings system enables:

- **Dynamic Workflow Inputs** - String, integer, boolean, JSON, file, and credential parameters.
- **Credential Integration** - Bitwarden, 1Password, Azure Key Vault, and Skyvern-managed credentials.
- **Context Parameters** - References to outputs from other parameters or blocks.
- **Workflow Settings** - LLM model, proxy location, browser session persistence, and HTTP headers.
- **State Management** - Zustand stores for parameters and settings with change tracking.
- **YAML Conversion** - Transformation of frontend state to backend-compatible workflow definitions.

## Parameter System Architecture

The parameter system consists of frontend state management, UI components for editing, and conversion to backend-compatible YAML format.

**System Architecture Diagram**

```mermaid
graph TB
    subgraph "Frontend State"
        ["useWorkflowParametersStore"]
        ["useWorkflowSettingsStore"]
    end
    
    subgraph "UI Components Space"
        ["WorkflowParametersPanel"]
        ["WorkflowParameterEditPanel"]
        ["StartNode"]
        ["WorkflowBlockInput"]
    end
    
    subgraph "Code Entity Space"
        ["convertToParametersYAML"]
        ["constructSaveData"]
        ["WorkflowParameterYAML"]
        ["CredentialParameterYAML"]
    end
    
    subgraph "Persistence"
        ["PUT /workflows/{id}"]
        ["workflow_definition.parameters"]
    end
    
    ["WorkflowParametersPanel"] --> ["WorkflowParameterEditPanel"]
    ["WorkflowParameterEditPanel"] --> ["useWorkflowParametersStore"]
    ["StartNode"] --> ["useWorkflowSettingsStore"]
    ["WorkflowBlockInput"] --> ["useWorkflowParametersStore"]
    
    ["useWorkflowParametersStore"] --> ["convertToParametersYAML"]
    ["useWorkflowSettingsStore"] --> ["constructSaveData"]
    ["convertToParametersYAML"] --> ["constructSaveData"]
    
    ["constructSaveData"] --> ["WorkflowParameterYAML"]
    ["constructSaveData"] --> ["CredentialParameterYAML"]
    
    ["WorkflowParameterYAML"] --> ["PUT /workflows/{id}"]
    ["CredentialParameterYAML"] --> ["PUT /workflows/{id}"]
    
    ["PUT /workflows/{id}"] --> ["workflow_definition.parameters"]
```

**Sources:** [skyvern-frontend/src/routes/workflows/editor/panels/WorkflowParametersPanel.tsx:39-120](), [skyvern-frontend/src/routes/workflows/editor/panels/WorkflowParameterEditPanel.tsx:54-151](), [skyvern-frontend/src/store/WorkflowParametersStore.ts:9-16](), [skyvern-frontend/src/store/WorkflowSettingsStore.ts:9-30]()

## Parameter Types

The frontend uses a discriminated union type `ParametersState` to represent all parameter types. Each type has specific fields and validation rules.

### Parameter Type Hierarchy

**Parameter Types Diagram**

```mermaid
graph TB
    ["ParametersState"]
    
    subgraph "Workflow Parameters"
        ["parameterType: 'workflow'"]
        ["dataType: 'string'"]
        ["dataType: 'integer'"]
        ["dataType: 'boolean'"]
        ["dataType: 'json'"]
        ["dataType: 'credential_id'"]
    end
    
    subgraph "Context Parameters"
        ["parameterType: 'context'"]
        ["sourceParameterKey: string"]
    end
    
    subgraph "Credential Parameters"
        ["parameterType: 'credential'"]
        ["parameterType: 'onepassword'"]
        ["parameterType: 'secret'"]
        ["parameterType: 'creditCardData'"]
    end
    
    ["ParametersState"] --> ["parameterType: 'workflow'"]
    ["parameterType: 'workflow'"] --> ["dataType: 'string'"]
    ["parameterType: 'workflow'"] --> ["dataType: 'integer'"]
    ["parameterType: 'workflow'"] --> ["dataType: 'boolean'"]
    ["parameterType: 'workflow'"] --> ["dataType: 'json'"]
    ["parameterType: 'workflow'"] --> ["dataType: 'credential_id'"]
    
    ["ParametersState"] --> ["parameterType: 'context'"]
    ["ParametersState"] --> ["parameterType: 'credential'"]
    ["ParametersState"] --> ["parameterType: 'onepassword'"]
```

**Sources:** [skyvern-frontend/src/routes/workflows/editor/types.ts:32-103](), [skyvern-frontend/src/routes/workflows/editor/panels/WorkflowParameterEditPanel.helpers.ts:42-51]()

### Workflow Parameter Types

Workflow parameters are user-defined inputs with optional default values.

| Data Type | TypeScript Type | Implementation |
|-----------|-----------------|----------------|
| `string` | `string` | `WorkflowParameterValueType.String` |
| `integer` | `number` | `WorkflowParameterValueType.Integer` |
| `float` | `number` | `WorkflowParameterValueType.Float` |
| `boolean` | `boolean` | `WorkflowParameterValueType.Boolean` |
| `json` | `string` | `WorkflowParameterValueType.JSON` |
| `file_url` | `string` | `WorkflowParameterValueType.FileURL` |
| `credential_id` | `string` | `WorkflowParameterValueType.CredentialId` |

**Sources:** [skyvern-frontend/src/routes/workflows/editor/panels/WorkflowParameterEditPanel.tsx:61-69](), [skyvern-frontend/src/routes/workflows/types/workflowTypes.ts:131-139]()

## Credential Management

Credential parameters integrate with external providers or Skyvern's managed vault.

### Credential Sources

The system supports multiple credential providers, filtered by the type of data being stored:

```typescript
// From WorkflowParameterEditPanel.tsx:72-115
function getAvailableSourcesForDataType(
  dataType: CredentialDataType,
  skyvernCredentialSourceAvailable: boolean,
  hasCustomCredentialService: boolean,
) {
  // Returns sources like 'skyvern', 'bitwarden', 'onepassword', 'azurevault'
}
```

**Sources:** [skyvern-frontend/src/routes/workflows/editor/panels/WorkflowParameterEditPanel.tsx:72-115]()

### Credential Selection in Blocks

The `LoginBlockCredentialSelector` allows users to link credentials to specific login nodes. It distinguishes between user-authored parameters and auto-generated Skyvern credentials.

**Credential Selection Logic**
- **User-Authored**: Parameters defined in the Inputs panel.
- **Auto-Generated**: Hidden wrappers that back direct credential picks from the vault, identified by the `AUTO_GENERATED_CREDENTIAL_KEY_PATTERN` [skyvern-frontend/src/routes/workflows/editor/types.ts:34]().
- **Browser Profiles**: The selector indicates if a credential has an associated browser profile.

**Sources:** [skyvern-frontend/src/routes/workflows/editor/nodes/LoginNode/LoginBlockCredentialSelector.tsx:125-152](), [skyvern-frontend/src/routes/workflows/editor/nodes/LoginNode/LoginBlockCredentialSelector.tsx:173-195]()

## State Management via WorkflowParametersStore

The `useWorkflowParametersStore` is a Zustand store that serves as the single source of truth for workflow parameters during editing.

### Store Definition

```typescript
// From WorkflowParametersStore.ts:13-30
export const useWorkflowParametersStore = create<WorkflowParametersStore>((set) => ({
  parameters: [],
  setParameters: (parameters) => set({ parameters }),
}));
```

### Reference Management

When a parameter is deleted or renamed, the store coordinates with the React Flow state to update all nodes referencing that parameter.

1. **Deletion**: Calls `removeJinjaReferenceFromNodes` and `removeKeyFromNodesParameterKeys` to clean up references [skyvern-frontend/src/routes/workflows/editor/panels/WorkflowParametersPanel.tsx:82-90]().
2. **Renaming**: Calls `replaceJinjaReferenceInNodes` to update Jinja2 templates (e.g., `{{old_key}}` to `{{new_key}}`) [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:181-186]().

**Sources:** [skyvern-frontend/src/routes/workflows/editor/panels/WorkflowParametersPanel.tsx:75-93](), [skyvern-frontend/src/store/WorkflowParametersStore.ts:13-16]()

## Node Parameter Integration

Nodes like `TaskNode`, `LoopNode`, and `CodeBlockNode` consume parameters via specialized input components.

### WorkflowBlockInput and Autocomplete

The `WorkflowBlockInput` and `WorkflowBlockInputTextarea` components provide an AI-enhanced editing experience:
- **Jinja2 Templating**: Supports `{{parameter_key}}` syntax.
- **Autocomplete**: Uses `useParameterAutocomplete` to suggest available inputs, block outputs, and system variables.
- **Ghost Text**: Displays inline suggestions as the user types.

**Sources:** [skyvern-frontend/src/components/WorkflowBlockInput.tsx:43-62](), [skyvern-frontend/src/components/WorkflowBlockInputTextarea.tsx:97-115]()

### Parameter Selection

The `WorkflowBlockParameterSelect` component allows users to browse and insert three types of variables:
1. **Inputs**: Parameters defined in the `WorkflowParametersStore`.
2. **Block Outputs**: Keys generated by preceding blocks in the graph.
3. **System**: Reserved variables like `current_item` (for loops) or `workflow_id`.

**Sources:** [skyvern-frontend/src/routes/workflows/editor/nodes/WorkflowBlockParameterSelect.tsx:23-64](), [skyvern-frontend/src/routes/workflows/editor/nodes/WorkflowBlockParameterSelect.tsx:109-132]()

## Workflow Settings

Global workflow settings are typically managed in the `StartNode` but affect the entire execution context.

### Settings Configuration

| Setting | Code Entity | Purpose |
|---------|-------------|---------|
| **Execution Engine** | `RunEngine` | Switches between `SkyvernV1` and `SkyvernV2` (Cruise). |
| **Cache Key** | `scriptCacheKey` | Determines the uniqueness of generated scripts. |
| **Browser Persistence**| `persistBrowserSession` | Controls if cookies/auth state are saved. |
| **Sequential Run** | `runSequentially` | Enforces a lock on workflow execution. |

**Sources:** [skyvern-frontend/src/routes/workflows/editor/nodes/StartNode/StartNode.tsx:30-43](), [skyvern-frontend/src/api/types.ts:133-140]()

## Validation Logic

The `WorkflowParameterEditPanel` enforces strict validation for parameter keys to ensure they are compatible with Python and Jinja2.

```typescript
// From WorkflowParameterEditPanel.tsx:122-151
function validateParameterKey(key: string): string | null {
  // - Must start with a letter or underscore
  // - Only alphanumeric characters and underscores
  // - No whitespace, '/', '-', or '.'
}
```

**Sources:** [skyvern-frontend/src/routes/workflows/editor/panels/WorkflowParameterEditPanel.tsx:122-151]()

## Backend Conversion

When a workflow is saved, the frontend definition is converted to a backend `WorkflowDefinition`.

### Conversion Steps

1. **Parameter Sanitization**: The backend sanitizes parameter keys to ensure they are valid Python identifiers using `sanitize_parameter_key` [skyvern/schemas/workflows.py:49-60]().
2. **Output Parameter Generation**: The backend automatically generates output parameters for all blocks using the pattern `{block_label}_output` [skyvern/forge/sdk/workflow/workflow_definition_converter.py:128]().
3. **Validation**: The backend checks for duplicate block labels [skyvern/forge/sdk/workflow/workflow_definition_converter.py:119-125]() and reserved parameter keys [skyvern/forge/sdk/workflow/workflow_definition_converter.py:130-139]().

**Sources:** [skyvern/forge/sdk/workflow/workflow_definition_converter.py:106-181](), [skyvern/schemas/workflows.py:49-60]()

---

# Page: Workflow Execution and Monitoring

# Workflow Execution and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skyvern-frontend/src/api/types.ts](skyvern-frontend/src/api/types.ts)
- [skyvern-frontend/src/components/AnimatedWave.tsx](skyvern-frontend/src/components/AnimatedWave.tsx)
- [skyvern-frontend/src/components/CopyApiCommandDropdown.tsx](skyvern-frontend/src/components/CopyApiCommandDropdown.tsx)
- [skyvern-frontend/src/components/SwitchBarNavigation.tsx](skyvern-frontend/src/components/SwitchBarNavigation.tsx)
- [skyvern-frontend/src/components/icons/PowerIcon.tsx](skyvern-frontend/src/components/icons/PowerIcon.tsx)
- [skyvern-frontend/src/routes/tasks/create/CreateNewTaskForm.tsx](skyvern-frontend/src/routes/tasks/create/CreateNewTaskForm.tsx)
- [skyvern-frontend/src/routes/tasks/create/CreateNewTaskFormPage.tsx](skyvern-frontend/src/routes/tasks/create/CreateNewTaskFormPage.tsx)
- [skyvern-frontend/src/routes/tasks/create/SavedTaskForm.tsx](skyvern-frontend/src/routes/tasks/create/SavedTaskForm.tsx)
- [skyvern-frontend/src/routes/tasks/create/retry/RetryTask.tsx](skyvern-frontend/src/routes/tasks/create/retry/RetryTask.tsx)
- [skyvern-frontend/src/routes/tasks/create/taskFormTypes.ts](skyvern-frontend/src/routes/tasks/create/taskFormTypes.ts)
- [skyvern-frontend/src/routes/tasks/detail/ActionScreenshot.tsx](skyvern-frontend/src/routes/tasks/detail/ActionScreenshot.tsx)
- [skyvern-frontend/src/routes/tasks/detail/Artifact.tsx](skyvern-frontend/src/routes/tasks/detail/Artifact.tsx)
- [skyvern-frontend/src/routes/tasks/detail/ScrollableActionList.tsx](skyvern-frontend/src/routes/tasks/detail/ScrollableActionList.tsx)
- [skyvern-frontend/src/routes/tasks/detail/TaskActions.tsx](skyvern-frontend/src/routes/tasks/detail/TaskActions.tsx)
- [skyvern-frontend/src/routes/tasks/detail/TaskDetails.tsx](skyvern-frontend/src/routes/tasks/detail/TaskDetails.tsx)
- [skyvern-frontend/src/routes/tasks/detail/TaskParameters.tsx](skyvern-frontend/src/routes/tasks/detail/TaskParameters.tsx)
- [skyvern-frontend/src/routes/tasks/detail/TaskRecording.tsx](skyvern-frontend/src/routes/tasks/detail/TaskRecording.tsx)
- [skyvern-frontend/src/routes/tasks/detail/artifactUtils.ts](skyvern-frontend/src/routes/tasks/detail/artifactUtils.ts)
- [skyvern-frontend/src/routes/workflows/RunWorkflowForm.tsx](skyvern-frontend/src/routes/workflows/RunWorkflowForm.tsx)
- [skyvern-frontend/src/routes/workflows/WorkflowRun.tsx](skyvern-frontend/src/routes/workflows/WorkflowRun.tsx)
- [skyvern-frontend/src/routes/workflows/WorkflowRunParameters.tsx](skyvern-frontend/src/routes/workflows/WorkflowRunParameters.tsx)
- [skyvern-frontend/src/routes/workflows/editor/hooks/useIsGeneratingCode.test.ts](skyvern-frontend/src/routes/workflows/editor/hooks/useIsGeneratingCode.test.ts)
- [skyvern-frontend/src/routes/workflows/editor/hooks/useIsGeneratingCode.ts](skyvern-frontend/src/routes/workflows/editor/hooks/useIsGeneratingCode.ts)
- [skyvern-frontend/src/routes/workflows/hooks/useBlockScriptsQuery.ts](skyvern-frontend/src/routes/workflows/hooks/useBlockScriptsQuery.ts)
- [skyvern-frontend/src/routes/workflows/studio/RunTab.test.tsx](skyvern-frontend/src/routes/workflows/studio/RunTab.test.tsx)
- [skyvern-frontend/src/routes/workflows/studio/RunTab.tsx](skyvern-frontend/src/routes/workflows/studio/RunTab.tsx)
- [skyvern-frontend/src/routes/workflows/studio/StudioPaneToggles.test.tsx](skyvern-frontend/src/routes/workflows/studio/StudioPaneToggles.test.tsx)
- [skyvern-frontend/src/routes/workflows/studio/StudioPaneToggles.tsx](skyvern-frontend/src/routes/workflows/studio/StudioPaneToggles.tsx)
- [skyvern-frontend/src/routes/workflows/studio/StudioShell.tsx](skyvern-frontend/src/routes/workflows/studio/StudioShell.tsx)
- [skyvern-frontend/src/routes/workflows/studio/constants.ts](skyvern-frontend/src/routes/workflows/studio/constants.ts)
- [skyvern-frontend/src/routes/workflows/studio/paneMeta.test.ts](skyvern-frontend/src/routes/workflows/studio/paneMeta.test.ts)
- [skyvern-frontend/src/routes/workflows/studio/paneMeta.ts](skyvern-frontend/src/routes/workflows/studio/paneMeta.ts)
- [skyvern-frontend/src/routes/workflows/studio/runview/RunPaneHeader.tsx](skyvern-frontend/src/routes/workflows/studio/runview/RunPaneHeader.tsx)
- [skyvern-frontend/src/routes/workflows/studio/runview/RunView.test.tsx](skyvern-frontend/src/routes/workflows/studio/runview/RunView.test.tsx)
- [skyvern-frontend/src/routes/workflows/studio/runview/RunView.tsx](skyvern-frontend/src/routes/workflows/studio/runview/RunView.tsx)
- [skyvern-frontend/src/routes/workflows/studio/useStudioRunSignals.ts](skyvern-frontend/src/routes/workflows/studio/useStudioRunSignals.ts)
- [skyvern-frontend/src/routes/workflows/types/workflowRunTypes.ts](skyvern-frontend/src/routes/workflows/types/workflowRunTypes.ts)
- [skyvern-frontend/src/routes/workflows/utils.test.ts](skyvern-frontend/src/routes/workflows/utils.test.ts)
- [skyvern-frontend/src/routes/workflows/utils.ts](skyvern-frontend/src/routes/workflows/utils.ts)
- [skyvern-frontend/src/routes/workflows/workflowRun/ActionCard.tsx](skyvern-frontend/src/routes/workflows/workflowRun/ActionCard.tsx)
- [skyvern-frontend/src/routes/workflows/workflowRun/BlockCard.tsx](skyvern-frontend/src/routes/workflows/workflowRun/BlockCard.tsx)
- [skyvern-frontend/src/routes/workflows/workflowRun/ObserverThoughtScreenshot.tsx](skyvern-frontend/src/routes/workflows/workflowRun/ObserverThoughtScreenshot.tsx)
- [skyvern-frontend/src/routes/workflows/workflowRun/ThoughtCard.tsx](skyvern-frontend/src/routes/workflows/workflowRun/ThoughtCard.tsx)
- [skyvern-frontend/src/routes/workflows/workflowRun/WorkflowPostRunParameters.tsx](skyvern-frontend/src/routes/workflows/workflowRun/WorkflowPostRunParameters.tsx)
- [skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunBlockScreenshot.tsx](skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunBlockScreenshot.tsx)
- [skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunCode.tsx](skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunCode.tsx)
- [skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunOutput.tsx](skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunOutput.tsx)
- [skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunOverview.tsx](skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunOverview.tsx)
- [skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunTimeline.test.tsx](skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunTimeline.test.tsx)
- [skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunTimeline.tsx](skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunTimeline.tsx)
- [skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunTimelineBlockItem.tsx](skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunTimelineBlockItem.tsx)
- [skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunTimelineItemInfoSection.tsx](skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunTimelineItemInfoSection.tsx)
- [skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunTimelineUnexecutedBlockItem.tsx](skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunTimelineUnexecutedBlockItem.tsx)
- [skyvern-frontend/src/routes/workflows/workflowRun/blockDownloadedFiles.test.ts](skyvern-frontend/src/routes/workflows/workflowRun/blockDownloadedFiles.test.ts)
- [skyvern-frontend/src/routes/workflows/workflowRun/blockDownloadedFiles.ts](skyvern-frontend/src/routes/workflows/workflowRun/blockDownloadedFiles.ts)
- [skyvern-frontend/src/routes/workflows/workflowRun/blockScreenshot.test.ts](skyvern-frontend/src/routes/workflows/workflowRun/blockScreenshot.test.ts)
- [skyvern-frontend/src/routes/workflows/workflowRun/blockScreenshot.ts](skyvern-frontend/src/routes/workflows/workflowRun/blockScreenshot.ts)
- [skyvern-frontend/src/routes/workflows/workflowRun/workflowTimelineUtils.test.ts](skyvern-frontend/src/routes/workflows/workflowRun/workflowTimelineUtils.test.ts)
- [skyvern-frontend/src/routes/workflows/workflowRun/workflowTimelineUtils.ts](skyvern-frontend/src/routes/workflows/workflowRun/workflowTimelineUtils.ts)
- [skyvern-frontend/src/store/RunViewStore.ts](skyvern-frontend/src/store/RunViewStore.ts)
- [skyvern-frontend/src/util/apiCommands.ts](skyvern-frontend/src/util/apiCommands.ts)
- [skyvern/schemas/proxy_location.py](skyvern/schemas/proxy_location.py)
- [tests/unit/forge/sdk/routes/test_run_blocks_authorization.py](tests/unit/forge/sdk/routes/test_run_blocks_authorization.py)
- [tests/unit/forge/sdk/routes/test_run_blocks_proxy_location.py](tests/unit/forge/sdk/routes/test_run_blocks_proxy_location.py)
- [tests/unit/test_proxy_location_defaults.py](tests/unit/test_proxy_location_defaults.py)
- [tests/unit/test_reuse_browser_session_migration.py](tests/unit/test_reuse_browser_session_migration.py)
- [tests/unit/test_send_email_block.py](tests/unit/test_send_email_block.py)

</details>



The Workflow Execution and Monitoring system provides real-time and retrospective visibility into workflow runs. It is primarily centered around the `WorkflowRun` component, which orchestrates specialized sub-views to display the execution timeline, block-level details, thought processes, and action outcomes.

## Workflow Run View Architecture

The `WorkflowRun` component (accessed via `/workflows/:workflowPermanentId/:workflowRunId` or `/runs/:workflowRunId`) serves as the central hub. It coordinates data fetching from the backend and distributes state to monitoring components like the timeline and block details [skyvern-frontend/src/routes/workflows/WorkflowRun.tsx:160-173]().

**WorkflowRun Component Architecture**
```mermaid
flowchart TB
    subgraph "WorkflowRun.tsx"
        Header["Header Section<br/>StatusBadge, Rerun/Cancel Controls"]
        Tabs["SwitchBarNavigation<br/>Overview | Output | Parameters | Recording | Code"]
        Layout["ResizableTimelineSplit<br/>Split View Layout"]
        TimelineContainer["Top Pane: WorkflowRunTimeline"]
        DetailContainer["Bottom Pane: WorkflowRunBlockDetail"]
    end
    
    subgraph "Data Fetching Layer"
        RunQuery["useWorkflowRunWithWorkflowQuery<br/>WorkflowRunModel & Workflow Definition"]
        TimelineQuery["useWorkflowRunTimelineQuery<br/>WorkflowRunTimelineItem[]"]
        ScriptQuery["useBlockScriptsQuery<br/>Generated Code State"]
    end
    
    RunQuery --> Header
    TimelineQuery --> TimelineContainer
    ScriptQuery --> Tabs
    TimelineContainer -->|Selection| DetailContainer
```

Sources: [skyvern-frontend/src/routes/workflows/WorkflowRun.tsx:99-158](), [skyvern-frontend/src/routes/workflows/WorkflowRun.tsx:160-250]()

## Execution Timeline (WorkflowRunTimeline)

The `WorkflowRunTimeline` provides a hierarchical view of the execution. It renders a tree of blocks, iterations, thoughts, and actions.

### Implementation Details
- **Hierarchy Rendering**: It recursively renders `WorkflowRunTimelineBlockItem` for nested structures like loops or conditionals [skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunTimelineBlockItem.tsx:59-81]().
- **Status Tracking**: Uses `StatusDot` to visualize `Status.Running`, `Status.Completed`, `Status.Failed`, etc. It uses a `ReloadIcon` with `animate-spin` for active items [skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunTimelineBlockItem.tsx:132-164]().
- **Action Descriptors**: Summarizes actions using reasoning, text, or response fields via `getActionSummary` [skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunTimelineBlockItem.tsx:166-172]().
- **Loop Iterations**: Groups items by iteration index and allows selection of specific iterations via `onIterationSelected` [skyvern-frontend/src/routes/workflows/WorkflowRun.tsx:134-139]().

**Timeline Data Flow**
```mermaid
flowchart LR
    subgraph "Entity Space"
        Block["WorkflowRunBlock (API Response)"]
        Action["ActionAndResultApiResponse"]
        Thought["ObserverThought"]
    end

    subgraph "UI Component Space"
        Timeline["WorkflowRunTimeline"]
        BlockItem["WorkflowRunTimelineBlockItem"]
        ActionCard["ActionCard"]
        ThoughtCard["ThoughtCard"]
    end

    Block -->|mapped to| BlockItem
    Action -->|mapped to| ActionCard
    Thought -->|mapped to| ThoughtCard
    BlockItem -->|contains| ActionCard
```

Sources: [skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunTimelineBlockItem.tsx:1-220](), [skyvern-frontend/src/routes/workflows/workflowRun/workflowTimelineUtils.ts:1-50]()

## Thought and Action Monitoring

Individual steps within a block are visualized through specialized cards that detail the AI's internal state.

### ThoughtCard
Displays the "thinking" process of the agent. It typically shows the `observation`, `thought`, and `answer` generated by the LLM during the agent loop [skyvern-frontend/src/routes/workflows/workflowRun/ThoughtCard.tsx:1-50]().

### Action Monitoring
- **ActionCard**: Details browser interactions. It uses `ActionTypePill` to identify the action (e.g., `click`, `input_text`) [skyvern-frontend/src/routes/tasks/detail/ActionTypePill.tsx:1-20]().
- **Live Streaming**: For active runs, `TaskActions` uses a WebSocket connection (`/stream/tasks/{taskId}`) to provide a live frame-by-frame view of the browser session [skyvern-frontend/src/routes/tasks/detail/TaskActions.tsx:156-178]().
- **Action History**: `ScrollableActionList` provides a reverse-chronological list of actions performed, including their success status and reasoning [skyvern-frontend/src/routes/tasks/detail/ScrollableActionList.tsx:61-136]().

Sources: [skyvern-frontend/src/routes/tasks/detail/TaskActions.tsx:95-126](), [skyvern-frontend/src/routes/tasks/detail/ScrollableActionList.tsx:24-42]()

## Block Detail Rendering

When a block is selected in the timeline, `WorkflowRunBlockDetail` renders the specific outputs and configuration of that block.

### Output and Artifacts
- **Extracted Information**: Displays data gathered during the block execution. If the output is a record, it uses a `JsonExplorer` or `CodeEditor` [skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunOutput.tsx:141-151]().
- **Downloaded Files**: Displays files downloaded during the run. `getBlockDownloadedFileUrls` filters the run's global file list to only those relevant to the selected block [skyvern-frontend/src/routes/workflows/workflowRun/blockDownloadedFiles.ts:10-30]().
- **Summarization**: Users can generate AI summaries of block outputs via the `SummarizeOutput` component [skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunOutput.tsx:21-57]().

Sources: [skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunOutput.tsx:59-201](), [skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunBlockDetail.tsx:1-100]()

## Rerun and Control Functionality

The monitoring interface allows users to manage the lifecycle of a run and recover from failures.

### Rerun and Retry
- **Rerun**: Navigates to the workflow run form with the same parameters as the current run [skyvern-frontend/src/routes/workflows/WorkflowRun.tsx:404-413]().
- **Credential Fallback**: Displays `CredentialFallbackRetryBadge` if a run is retrying due to credential issues [skyvern-frontend/src/routes/workflows/WorkflowRun.tsx:7-8]().

### Cancellation
- **Mechanism**: `cancelWorkflowMutation` sends a request to the backend to stop execution [skyvern-frontend/src/routes/workflows/WorkflowRun.tsx:103-145]().
- **Condition**: The cancel button is only visible if the status is not finalized (`statusIsCancellable`) [skyvern-frontend/src/routes/workflows/WorkflowRun.tsx:392-402]().

**Control Flow Diagram**
```mermaid
sequenceDiagram
    participant User
    participant UI as WorkflowRun
    participant API as AxiosClient
    participant BE as Backend API

    User->>UI: Clicks "Cancel"
    UI->>API: POST /tasks/{taskId}/cancel
    API->>BE: Process Cancellation
    BE-->>UI: 200 OK
    UI->>UI: invalidateQueries(["task", taskId])
    UI->>User: Toast "Task Canceled"
```

Sources: [skyvern-frontend/src/routes/tasks/detail/TaskDetails.tsx:103-145](), [skyvern-frontend/src/api/types.ts:43-54]()

## Monitoring Status Table

| Status | UI Representation | Behavior |
| :--- | :--- | :--- |
| `running` | Spinning `ReloadIcon` | Polls for updates via React Query [skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunTimelineBlockItem.tsx:157-160]() |
| `completed` | `CheckCircledIcon` (Green) | Execution finished successfully [skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunTimelineBlockItem.tsx:147-149]() |
| `failed` | `CrossCircledIcon` (Red) | Execution stopped due to error; shows failure reason [skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunTimelineBlockItem.tsx:153-155]() |
| `terminated` | `TerminatedIcon` | Execution reached a termination criterion [skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunTimelineBlockItem.tsx:150-152]() |
| `queued` | `DotFilledIcon` | Waiting for execution resources [skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunTimelineBlockItem.tsx:161-163]() |

Sources: [skyvern-frontend/src/api/types.ts:43-54](), [skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunTimelineBlockItem.tsx:132-164]()

---

# Page: Task Creation and Management

# Task Creation and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skyvern-frontend/src/api/types.ts](skyvern-frontend/src/api/types.ts)
- [skyvern-frontend/src/assets/promptBoxBg.png](skyvern-frontend/src/assets/promptBoxBg.png)
- [skyvern-frontend/src/components/AutoResizingTextarea/AutoResizingTextarea.tsx](skyvern-frontend/src/components/AutoResizingTextarea/AutoResizingTextarea.tsx)
- [skyvern-frontend/src/components/CopyApiCommandDropdown.tsx](skyvern-frontend/src/components/CopyApiCommandDropdown.tsx)
- [skyvern-frontend/src/components/SidebarTreeNav.test.tsx](skyvern-frontend/src/components/SidebarTreeNav.test.tsx)
- [skyvern-frontend/src/components/SidebarTreeNav.tsx](skyvern-frontend/src/components/SidebarTreeNav.tsx)
- [skyvern-frontend/src/components/ui/card.tsx](skyvern-frontend/src/components/ui/card.tsx)
- [skyvern-frontend/src/components/ui/dropdown-menu.tsx](skyvern-frontend/src/components/ui/dropdown-menu.tsx)
- [skyvern-frontend/src/components/ui/select.tsx](skyvern-frontend/src/components/ui/select.tsx)
- [skyvern-frontend/src/components/ui/table.tsx](skyvern-frontend/src/components/ui/table.tsx)
- [skyvern-frontend/src/components/ui/tooltip.tsx](skyvern-frontend/src/components/ui/tooltip.tsx)
- [skyvern-frontend/src/routes/tasks/create/CreateNewTaskForm.tsx](skyvern-frontend/src/routes/tasks/create/CreateNewTaskForm.tsx)
- [skyvern-frontend/src/routes/tasks/create/CreateNewTaskFormPage.tsx](skyvern-frontend/src/routes/tasks/create/CreateNewTaskFormPage.tsx)
- [skyvern-frontend/src/routes/tasks/create/ExampleCasePill.tsx](skyvern-frontend/src/routes/tasks/create/ExampleCasePill.tsx)
- [skyvern-frontend/src/routes/tasks/create/PromptBox.tsx](skyvern-frontend/src/routes/tasks/create/PromptBox.tsx)
- [skyvern-frontend/src/routes/tasks/create/SavedTaskCard.tsx](skyvern-frontend/src/routes/tasks/create/SavedTaskCard.tsx)
- [skyvern-frontend/src/routes/tasks/create/SavedTaskForm.tsx](skyvern-frontend/src/routes/tasks/create/SavedTaskForm.tsx)
- [skyvern-frontend/src/routes/tasks/create/SavedTasks.tsx](skyvern-frontend/src/routes/tasks/create/SavedTasks.tsx)
- [skyvern-frontend/src/routes/tasks/create/TaskTemplateCard.tsx](skyvern-frontend/src/routes/tasks/create/TaskTemplateCard.tsx)
- [skyvern-frontend/src/routes/tasks/create/TaskTemplates.tsx](skyvern-frontend/src/routes/tasks/create/TaskTemplates.tsx)
- [skyvern-frontend/src/routes/tasks/create/retry/RetryTask.tsx](skyvern-frontend/src/routes/tasks/create/retry/RetryTask.tsx)
- [skyvern-frontend/src/routes/tasks/create/taskFormTypes.ts](skyvern-frontend/src/routes/tasks/create/taskFormTypes.ts)
- [skyvern-frontend/src/routes/tasks/data/sampleTaskData.ts](skyvern-frontend/src/routes/tasks/data/sampleTaskData.ts)
- [skyvern-frontend/src/routes/tasks/detail/Artifact.tsx](skyvern-frontend/src/routes/tasks/detail/Artifact.tsx)
- [skyvern-frontend/src/routes/tasks/detail/StepArtifacts.tsx](skyvern-frontend/src/routes/tasks/detail/StepArtifacts.tsx)
- [skyvern-frontend/src/routes/tasks/detail/StepArtifactsLayout.test.tsx](skyvern-frontend/src/routes/tasks/detail/StepArtifactsLayout.test.tsx)
- [skyvern-frontend/src/routes/tasks/detail/StepArtifactsLayout.tsx](skyvern-frontend/src/routes/tasks/detail/StepArtifactsLayout.tsx)
- [skyvern-frontend/src/routes/tasks/detail/StepNavigation.tsx](skyvern-frontend/src/routes/tasks/detail/StepNavigation.tsx)
- [skyvern-frontend/src/routes/tasks/detail/TaskDetails.tsx](skyvern-frontend/src/routes/tasks/detail/TaskDetails.tsx)
- [skyvern-frontend/src/routes/tasks/detail/TaskParameters.tsx](skyvern-frontend/src/routes/tasks/detail/TaskParameters.tsx)
- [skyvern-frontend/src/routes/tasks/detail/TaskRecording.tsx](skyvern-frontend/src/routes/tasks/detail/TaskRecording.tsx)
- [skyvern-frontend/src/routes/tasks/detail/artifactUtils.ts](skyvern-frontend/src/routes/tasks/detail/artifactUtils.ts)
- [skyvern-frontend/src/routes/tasks/list/TaskActions.tsx](skyvern-frontend/src/routes/tasks/list/TaskActions.tsx)
- [skyvern-frontend/src/routes/tasks/list/TaskHistory.tsx](skyvern-frontend/src/routes/tasks/list/TaskHistory.tsx)
- [skyvern-frontend/src/routes/tasks/running/LatestScreenshot.tsx](skyvern-frontend/src/routes/tasks/running/LatestScreenshot.tsx)
- [skyvern-frontend/src/routes/tasks/running/QueuedTasks.tsx](skyvern-frontend/src/routes/tasks/running/QueuedTasks.tsx)
- [skyvern-frontend/src/routes/tasks/running/RunningTasks.tsx](skyvern-frontend/src/routes/tasks/running/RunningTasks.tsx)
- [skyvern-frontend/src/routes/tasks/types.ts](skyvern-frontend/src/routes/tasks/types.ts)
- [skyvern-frontend/src/routes/workflows/RunWorkflowForm.tsx](skyvern-frontend/src/routes/workflows/RunWorkflowForm.tsx)
- [skyvern-frontend/src/routes/workflows/WorkflowRun.tsx](skyvern-frontend/src/routes/workflows/WorkflowRun.tsx)
- [skyvern-frontend/src/routes/workflows/WorkflowRunParameters.tsx](skyvern-frontend/src/routes/workflows/WorkflowRunParameters.tsx)
- [skyvern-frontend/src/routes/workflows/editor/WorkflowHeader.tsx](skyvern-frontend/src/routes/workflows/editor/WorkflowHeader.tsx)
- [skyvern-frontend/src/routes/workflows/editor/nodes/ConditionalNode/ConditionalNode.tsx](skyvern-frontend/src/routes/workflows/editor/nodes/ConditionalNode/ConditionalNode.tsx)
- [skyvern-frontend/src/routes/workflows/editor/nodes/ConditionalNode/types.ts](skyvern-frontend/src/routes/workflows/editor/nodes/ConditionalNode/types.ts)
- [skyvern-frontend/src/routes/workflows/editor/nodes/HumanInteractionNode/HumanInteractionNode.tsx](skyvern-frontend/src/routes/workflows/editor/nodes/HumanInteractionNode/HumanInteractionNode.tsx)
- [skyvern-frontend/src/routes/workflows/editor/nodes/NodeActionMenu.tsx](skyvern-frontend/src/routes/workflows/editor/nodes/NodeActionMenu.tsx)
- [skyvern-frontend/src/routes/workflows/editor/nodes/components/NodeHeader.tsx](skyvern-frontend/src/routes/workflows/editor/nodes/components/NodeHeader.tsx)
- [skyvern-frontend/src/routes/workflows/editor/workflowDuplicate.test.ts](skyvern-frontend/src/routes/workflows/editor/workflowDuplicate.test.ts)
- [skyvern-frontend/src/routes/workflows/editor/workflowDuplicate.ts](skyvern-frontend/src/routes/workflows/editor/workflowDuplicate.ts)
- [skyvern-frontend/src/routes/workflows/hooks/useDuplicateNodeCallback.ts](skyvern-frontend/src/routes/workflows/hooks/useDuplicateNodeCallback.ts)
- [skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunHumanInteraction.test.tsx](skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunHumanInteraction.test.tsx)
- [skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunHumanInteraction.tsx](skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunHumanInteraction.tsx)
- [skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunStream.tsx](skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunStream.tsx)
- [skyvern-frontend/src/store/BlockActionContext.ts](skyvern-frontend/src/store/BlockActionContext.ts)
- [skyvern-frontend/src/store/DebugStoreContext.tsx](skyvern-frontend/src/store/DebugStoreContext.tsx)
- [skyvern-frontend/src/util/apiCommands.ts](skyvern-frontend/src/util/apiCommands.ts)
- [skyvern-frontend/src/util/env.test.ts](skyvern-frontend/src/util/env.test.ts)
- [skyvern-frontend/src/util/env.ts](skyvern-frontend/src/util/env.ts)

</details>



This document covers the frontend task creation interfaces and task management views in Skyvern. It describes the AI-powered **PromptBox** for natural language workflow generation, **CreateNewTaskForm** for structured task creation, **SavedTaskForm** for template-based management, and the **TaskDetails** view for monitoring execution history.

---

## Overview

Skyvern provides multiple interfaces for task creation and lifecycle management, each serving different use cases:

| Component | Purpose | Entry Point | Backend Endpoint |
|-----------|---------|-------------|------------------|
| **PromptBox** | AI-powered workflow generation from natural language prompts | `/create` | `POST /workflows/create-from-prompt` |
| **CreateNewTaskForm** | Direct task creation with structured form inputs | `/tasks/create/{template}` | `POST /tasks` |
| **SavedTaskForm** | Template-based task creation and management | `/tasks/create/{template}` | `PUT /workflows/{template}`, `POST /tasks` |
| **TaskDetails** | Detailed view of task execution, status, and artifacts | `/tasks/{taskId}` | `GET /tasks/{taskId}` |
| **RetryTask** | Re-running existing tasks with modified parameters | `/tasks/create/retry/{taskId}` | `POST /tasks` |

**Sources:** [skyvern-frontend/src/routes/tasks/create/PromptBox.tsx:143-201](), [skyvern-frontend/src/routes/tasks/create/CreateNewTaskForm.tsx:139-156](), [skyvern-frontend/src/routes/tasks/create/SavedTaskForm.tsx:156-185](), [skyvern-frontend/src/routes/tasks/detail/TaskDetails.tsx:59-140]()

---

## Component Architecture

The task management system bridges natural language inputs to structured code entities through a series of specialized forms and detail views.

### Natural Language to Code Entity Mapping

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserPrompt["User Prompt (Natural Language)"]
        ExampleCases["Example Cases (e.g., 'Add product to cart')"]
    end

    subgraph "Frontend Code Entity Space"
        PromptBox["PromptBox Component<br/>(PromptBox.tsx)"]
        CreateTaskMutation["generateWorkflowMutation<br/>(POST /workflows/create-from-prompt)"]
        WorkflowApiResponse["WorkflowApiResponse<br/>(types.ts)"]
        TaskApiResponse["TaskApiResponse<br/>(types.ts)"]
    end

    subgraph "Task Execution Space"
        TaskDetails["TaskDetails Component<br/>(TaskDetails.tsx)"]
        WorkflowRun["WorkflowRun Component<br/>(WorkflowRun.tsx)"]
    end

    UserPrompt --> PromptBox
    ExampleCases --> PromptBox
    PromptBox --> CreateTaskMutation
    CreateTaskMutation --> WorkflowApiResponse
    WorkflowApiResponse --> TaskDetails
    TaskApiResponse --> TaskDetails
    TaskDetails --> WorkflowRun
```

**Sources:** [skyvern-frontend/src/routes/tasks/create/PromptBox.tsx:143-201](), [skyvern-frontend/src/api/types.ts:139-195](), [skyvern-frontend/src/routes/tasks/detail/TaskDetails.tsx:59-70](), [skyvern-frontend/src/routes/workflows/WorkflowRun.tsx:124-144]()

---

## PromptBox: AI-Powered Generation

The `PromptBox` component provides a natural language interface. Users enter a description, and Skyvern generates a workflow definition using LLM-based parsing.

### Execution Modes
The component supports three execution modes through the `selectValue` state:
- **v1**: Standard agent protocol.
- **v2**: Iterative planning agent.
- **v2-code**: Generates deterministic Python scripts with AI fallback. This is the recommended default, highlighted with a `LightningBoltIcon` [skyvern-frontend/src/routes/tasks/create/PromptBox.tsx:118-119](), [skyvern-frontend/src/routes/tasks/create/PromptBox.tsx:267-322]().

### Request Construction
The `generateWorkflowMutation` hook handles the API call:
1. It retrieves an Axios client via `getClient(credentialGetter)` [skyvern-frontend/src/routes/tasks/create/PromptBox.tsx:189-190]().
2. It sends the prompt and configuration to `POST /workflows/create-from-prompt` [skyvern-frontend/src/routes/tasks/create/PromptBox.tsx:192-195]().
3. On success, it sets autoplay for the first block and navigates to the workflow editor [skyvern-frontend/src/routes/tasks/create/PromptBox.tsx:211-218]().

**Sources:** [skyvern-frontend/src/routes/tasks/create/PromptBox.tsx:143-231](), [skyvern-frontend/src/routes/tasks/create/PromptBox.tsx:267-322]()

---

## Task Creation Forms

Skyvern uses `react-hook-form` with `zod` for validation across its creation forms.

### Form Validation Schema
The `createNewTaskFormSchema` and `savedTaskFormSchema` enforce constraints:
- **Goals**: At least one of `navigationGoal` or `dataExtractionGoal` must be present [skyvern-frontend/src/routes/tasks/create/taskFormTypes.ts:47-60]().
- **JSON Fields**: Fields like `extractedInformationSchema` and `errorCodeMapping` must be valid JSON [skyvern-frontend/src/routes/tasks/create/taskFormTypes.ts:61-82]().

### CreateNewTaskForm vs SavedTaskForm
- **CreateNewTaskForm**: Uses `mutation` to send a `CreateTaskRequest` to `POST /tasks` [skyvern-frontend/src/routes/tasks/create/CreateNewTaskForm.tsx:139-156](). It includes support for `max_screenshot_scrolls` and `include_action_history_in_verification` [skyvern-frontend/src/routes/tasks/create/CreateNewTaskForm.tsx:98-101]().
- **SavedTaskForm**: Manages templates. It uses `createTaskTemplateRequestObject` to build a YAML definition for `PUT /workflows/{template}` [skyvern-frontend/src/routes/tasks/create/SavedTaskForm.tsx:158-167](). It can also simultaneously trigger a task run via `POST /tasks` [skyvern-frontend/src/routes/tasks/create/SavedTaskForm.tsx:169-183]().

**Sources:** [skyvern-frontend/src/routes/tasks/create/taskFormTypes.ts:1-94](), [skyvern-frontend/src/routes/tasks/create/CreateNewTaskForm.tsx:139-156](), [skyvern-frontend/src/routes/tasks/create/SavedTaskForm.tsx:156-185]()

---

## Task Management and Detail Views

Once a task is created, its lifecycle is managed through the `TaskDetails` and `WorkflowRun` components.

### Task Execution State Flow

```mermaid
graph LR
    subgraph "Data_Models"
        TaskApiResponse["TaskApiResponse<br/>(status, task_id)"]
        WorkflowRunApiResponse["WorkflowRunStatusApiResponse<br/>(workflow_run_id)"]
    end

    subgraph "Detail_Components"
        TaskDetails["TaskDetails<br/>(TaskDetails.tsx)"]
        WorkflowRun["WorkflowRun<br/>(WorkflowRun.tsx)"]
        Timeline["WorkflowRunTimeline<br/>(WorkflowRunTimeline.tsx)"]
    end

    TaskDetails -->|Refetches| TaskApiResponse
    TaskDetails -->|Displays| WorkflowRun
    WorkflowRun -->|Orchestrates| Timeline
    Timeline -->|Selects| ActiveItem["activeItem (Action, Thought, or Block)"]
```

**Sources:** [skyvern-frontend/src/routes/tasks/detail/TaskDetails.tsx:59-84](), [skyvern-frontend/src/routes/workflows/WorkflowRun.tsx:65-122]()

### TaskDetails Component
`TaskDetails` acts as the primary monitoring hub for a single task:
- **Status Monitoring**: Displays the current `Status` (Running, Completed, Failed, etc.) using `StatusBadge` [skyvern-frontend/src/routes/tasks/detail/TaskDetails.tsx:12](), [skyvern-frontend/src/api/types.ts:43-54]().
- **Artifacts**: Renders `extracted_information` as JSON in a `CodeEditor` when a task completes [skyvern-frontend/src/routes/tasks/detail/TaskDetails.tsx:161-171]().
- **Failure Analysis**: If a task fails, it displays the `failure_reason` and `failure_category` [skyvern-frontend/src/routes/tasks/detail/TaskDetails.tsx:183-196]().
- **Cancellation**: Provides a `cancelTaskMutation` to stop a running task via `POST /tasks/{taskId}/cancel` [skyvern-frontend/src/routes/tasks/detail/TaskDetails.tsx:103-145]().

### WorkflowRun and Timeline
For complex tasks (TaskV2/Workflows), `TaskDetails` embeds or links to `WorkflowRun`:
- **Timeline**: The `WorkflowRunTimeline` component allows users to scrub through execution steps, selecting actions, thoughts, or block results [skyvern-frontend/src/routes/workflows/WorkflowRun.tsx:119-140]().
- **Active Item Management**: The `activeItem` state tracks which specific execution artifact is being inspected in the `WorkflowRunBlockDetail` [skyvern-frontend/src/routes/workflows/WorkflowRun.tsx:145-154]().

**Sources:** [skyvern-frontend/src/routes/tasks/detail/TaskDetails.tsx:59-205](), [skyvern-frontend/src/routes/workflows/WorkflowRun.tsx:65-122]()

---

## Key Functions and Data Flow

### Request Transformation
Before sending data to the backend, forms transform UI state into API-compliant objects:
- `createTaskRequestObject` (in `CreateNewTaskForm.tsx`): Maps form values like `navigationGoal` and `proxyLocation` to the `CreateTaskRequest` schema, including parsing JSON strings for headers and schemas [skyvern-frontend/src/routes/tasks/create/CreateNewTaskForm.tsx:55-102]().
- `createTaskTemplateRequestObject` (in `SavedTaskForm.tsx`): Constructs a versioned workflow definition (version 2) with parameters and blocks for template storage [skyvern-frontend/src/routes/tasks/create/SavedTaskForm.tsx:82-118]().

### Proxy Selection
The `ProxySelector` component bridges the `ProxyLocation` enum (e.g., `RESIDENTIAL`, `RESIDENTIAL_ISP`) and the `GeoTarget` object (country, subdivision, city) [skyvern-frontend/src/api/types.ts:58-94]().

**Sources:** [skyvern-frontend/src/routes/tasks/create/CreateNewTaskForm.tsx:55-102](), [skyvern-frontend/src/routes/tasks/create/SavedTaskForm.tsx:82-118](), [skyvern-frontend/src/api/types.ts:58-94]()

---

# Page: State Management and Data Flow

# State Management and Data Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [alembic/versions/2026_08_19_1844-2c948904bb50_persistent_browser_sessions_download_run_id.py](alembic/versions/2026_08_19_1844-2c948904bb50_persistent_browser_sessions_download_run_id.py)
- [docs/screenshots/schedule-button-placement-before.png](docs/screenshots/schedule-button-placement-before.png)
- [docs/screenshots/schedule-button-placement.png](docs/screenshots/schedule-button-placement.png)
- [skyvern-frontend/src/components/DataSchemaInputGroup/WorkflowDataSchemaInputGroup.tsx](skyvern-frontend/src/components/DataSchemaInputGroup/WorkflowDataSchemaInputGroup.tsx)
- [skyvern-frontend/src/components/FileUpload.tsx](skyvern-frontend/src/components/FileUpload.tsx)
- [skyvern-frontend/src/hooks/useRunsQuery.ts](skyvern-frontend/src/hooks/useRunsQuery.ts)
- [skyvern-frontend/src/routes/history/RunHistory.test.tsx](skyvern-frontend/src/routes/history/RunHistory.test.tsx)
- [skyvern-frontend/src/routes/history/RunHistory.tsx](skyvern-frontend/src/routes/history/RunHistory.tsx)
- [skyvern-frontend/src/routes/workflows/WorkflowPage.tsx](skyvern-frontend/src/routes/workflows/WorkflowPage.tsx)
- [skyvern-frontend/src/routes/workflows/WorkflowParameterInput.tsx](skyvern-frontend/src/routes/workflows/WorkflowParameterInput.tsx)
- [skyvern-frontend/src/routes/workflows/WorkflowTitle.tsx](skyvern-frontend/src/routes/workflows/WorkflowTitle.tsx)
- [skyvern-frontend/src/routes/workflows/Workflows.tsx](skyvern-frontend/src/routes/workflows/Workflows.tsx)
- [skyvern-frontend/src/routes/workflows/components/ParametersDialogBase.tsx](skyvern-frontend/src/routes/workflows/components/ParametersDialogBase.tsx)
- [skyvern-frontend/src/routes/workflows/components/WorkflowVisualComparisonDrawer.tsx](skyvern-frontend/src/routes/workflows/components/WorkflowVisualComparisonDrawer.tsx)
- [skyvern-frontend/src/routes/workflows/debugger/Debugger.tsx](skyvern-frontend/src/routes/workflows/debugger/Debugger.tsx)
- [skyvern-frontend/src/routes/workflows/editor/FlowRenderer.tsx](skyvern-frontend/src/routes/workflows/editor/FlowRenderer.tsx)
- [skyvern-frontend/src/routes/workflows/editor/WorkflowEditor.tsx](skyvern-frontend/src/routes/workflows/editor/WorkflowEditor.tsx)
- [skyvern-frontend/src/routes/workflows/editor/helpContent.ts](skyvern-frontend/src/routes/workflows/editor/helpContent.ts)
- [skyvern-frontend/src/routes/workflows/editor/hooks/useIsFirstNodeInWorkflow.tsx](skyvern-frontend/src/routes/workflows/editor/hooks/useIsFirstNodeInWorkflow.tsx)
- [skyvern-frontend/src/routes/workflows/editor/nodes/StartNode/StartNode.tsx](skyvern-frontend/src/routes/workflows/editor/nodes/StartNode/StartNode.tsx)
- [skyvern-frontend/src/routes/workflows/editor/nodes/StartNode/types.ts](skyvern-frontend/src/routes/workflows/editor/nodes/StartNode/types.ts)
- [skyvern-frontend/src/routes/workflows/editor/nodes/WorkflowBlockIcon.tsx](skyvern-frontend/src/routes/workflows/editor/nodes/WorkflowBlockIcon.tsx)
- [skyvern-frontend/src/routes/workflows/editor/nodes/index.ts](skyvern-frontend/src/routes/workflows/editor/nodes/index.ts)
- [skyvern-frontend/src/routes/workflows/editor/nodes/types.ts](skyvern-frontend/src/routes/workflows/editor/nodes/types.ts)
- [skyvern-frontend/src/routes/workflows/editor/panels/BlockConfigForm/ValidationBlockForm.test.tsx](skyvern-frontend/src/routes/workflows/editor/panels/BlockConfigForm/ValidationBlockForm.test.tsx)
- [skyvern-frontend/src/routes/workflows/editor/panels/WorkflowComparisonPanel.tsx](skyvern-frontend/src/routes/workflows/editor/panels/WorkflowComparisonPanel.tsx)
- [skyvern-frontend/src/routes/workflows/editor/panels/WorkflowNodeLibraryPanel.tsx](skyvern-frontend/src/routes/workflows/editor/panels/WorkflowNodeLibraryPanel.tsx)
- [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts](skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts)
- [skyvern-frontend/src/routes/workflows/hooks/useGlobalWorkflowsQuery.ts](skyvern-frontend/src/routes/workflows/hooks/useGlobalWorkflowsQuery.ts)
- [skyvern-frontend/src/routes/workflows/hooks/useWorkflowQuery.ts](skyvern-frontend/src/routes/workflows/hooks/useWorkflowQuery.ts)
- [skyvern-frontend/src/routes/workflows/hooks/useWorkflowRunQuery.test.ts](skyvern-frontend/src/routes/workflows/hooks/useWorkflowRunQuery.test.ts)
- [skyvern-frontend/src/routes/workflows/hooks/useWorkflowRunQuery.ts](skyvern-frontend/src/routes/workflows/hooks/useWorkflowRunQuery.ts)
- [skyvern-frontend/src/routes/workflows/hooks/useWorkflowRunTimelineQuery.test.tsx](skyvern-frontend/src/routes/workflows/hooks/useWorkflowRunTimelineQuery.test.tsx)
- [skyvern-frontend/src/routes/workflows/hooks/useWorkflowRunTimelineQuery.ts](skyvern-frontend/src/routes/workflows/hooks/useWorkflowRunTimelineQuery.ts)
- [skyvern-frontend/src/routes/workflows/hooks/useWorkflowRunWithWorkflowQuery.ts](skyvern-frontend/src/routes/workflows/hooks/useWorkflowRunWithWorkflowQuery.ts)
- [skyvern-frontend/src/routes/workflows/hooks/useWorkflowRunsQuery.ts](skyvern-frontend/src/routes/workflows/hooks/useWorkflowRunsQuery.ts)
- [skyvern-frontend/src/routes/workflows/types/workflowTypes.ts](skyvern-frontend/src/routes/workflows/types/workflowTypes.ts)
- [skyvern-frontend/src/routes/workflows/types/workflowYamlTypes.ts](skyvern-frontend/src/routes/workflows/types/workflowYamlTypes.ts)
- [skyvern-frontend/src/routes/workflows/workflowRun/RunParametersDialog.tsx](skyvern-frontend/src/routes/workflows/workflowRun/RunParametersDialog.tsx)
- [skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunStatusAlert.tsx](skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunStatusAlert.tsx)
- [skyvern-frontend/src/store/ActiveOrgContext.test.ts](skyvern-frontend/src/store/ActiveOrgContext.test.ts)
- [skyvern-frontend/src/store/ActiveOrgContext.ts](skyvern-frontend/src/store/ActiveOrgContext.ts)
- [skyvern-frontend/src/store/WorkflowHasChangesStore.ts](skyvern-frontend/src/store/WorkflowHasChangesStore.ts)
- [skyvern-frontend/src/util/equality.test.ts](skyvern-frontend/src/util/equality.test.ts)
- [skyvern-frontend/src/util/equality.ts](skyvern-frontend/src/util/equality.ts)
- [skyvern-frontend/src/util/tson.test.ts](skyvern-frontend/src/util/tson.test.ts)
- [skyvern-frontend/src/util/tson.ts](skyvern-frontend/src/util/tson.ts)
- [skyvern-frontend/tsconfig.json](skyvern-frontend/tsconfig.json)
- [skyvern-frontend/vitest.config.ts](skyvern-frontend/vitest.config.ts)
- [skyvern-frontend/vitest.setup.ts](skyvern-frontend/vitest.setup.ts)
- [skyvern/forge/sdk/db/repositories/workflow_runs.py](skyvern/forge/sdk/db/repositories/workflow_runs.py)
- [skyvern/forge/sdk/workflow/workflow_definition_converter.py](skyvern/forge/sdk/workflow/workflow_definition_converter.py)
- [skyvern/schemas/workflows.py](skyvern/schemas/workflows.py)
- [tests/unit/forge/sdk/db/test_workflow_runs_repository.py](tests/unit/forge/sdk/db/test_workflow_runs_repository.py)
- [tests/unit/test_runs_v2_route.py](tests/unit/test_runs_v2_route.py)

</details>



## Purpose and Scope

This document describes the frontend state management architecture and data flow patterns in Skyvern's React application. It covers the different state management solutions used (Zustand, React Query, React Hook Form, ReactFlow), how they interact, and how data flows between the UI, local state, and backend APIs.

For backend data persistence and database schemas, see [5.5 Database Schema and Persistence](). For API endpoint definitions, see [8.1 REST API Endpoints]().

---

## State Management Architecture Overview

The frontend uses a multi-layered state management approach to handle complex graph editing, form validation, and server synchronization.

Title: Frontend State Architecture
```mermaid
graph TB
    UI["React Components"]
    
    subgraph "Client State (Zustand)"
        WHS["WorkflowHasChangesStore"]
        WPS["WorkflowParametersStore"]
        WSS["WorkflowSettingsStore"]
        BOS["BlockOutputStore"]
        BSS["BlockScriptStore"]
        RSS["WorkflowSnapshotStore"]
    end
    
    subgraph "Server State (React Query)"
        QC["QueryClient"]
        Queries["Queries<br/>(useWorkflowQuery, useWorkflowRunsQuery)"]
        Mutations["Mutations<br/>(useWorkflowSave)"]
    end
    
    subgraph "Form State (React Hook Form)"
        Forms["Form Controllers<br/>(useForm, useFormState)"]
    end
    
    subgraph "Graph State (ReactFlow)"
        RF["ReactFlow Instance"]
        Nodes["Nodes State"]
        Edges["Edges State"]
    end
    
    API["Backend API<br/>(FastAPI)"]
    
    UI --> WHS
    UI --> WPS
    UI --> WSS
    UI --> BOS
    UI --> BSS
    UI --> Queries
    UI --> Mutations
    UI --> Forms
    UI --> RF
    
    WHS -.->|triggers| Mutations
    Mutations -->|HTTP requests| API
    Queries -->|HTTP requests| API
    API -->|responses| QC
    QC -->|cached data| Queries
    
    Forms -.->|submit| Mutations
    
    RF --> Nodes
    RF --> Edges
    Nodes -.->|changes tracked by| WHS
    Edges -.->|changes tracked by| WHS
```
Sources: [skyvern-frontend/src/store/WorkflowHasChangesStore.ts:1-234](), [skyvern-frontend/src/routes/workflows/editor/FlowRenderer.tsx:15-31](), [skyvern-frontend/src/routes/workflows/editor/WorkflowEditor.tsx:53-57]()

---

## Zustand Stores (Client State)

Skyvern uses Zustand for managing client-side application state. Each store is responsible for a specific domain of state.

### WorkflowHasChangesStore
The `WorkflowHasChangesStore` tracks whether the workflow editor has unsaved changes and manages the save operation via the `useWorkflowSave` hook [skyvern-frontend/src/store/WorkflowHasChangesStore.ts:18-21]().

**Key State:**
- `hasChanges: boolean`: Whether there are unsaved changes [skyvern-frontend/src/store/WorkflowHasChangesStore.ts:15]().
- `saveIsPending: boolean`: Whether a save operation is in progress [skyvern-frontend/src/store/WorkflowHasChangesStore.ts:17]().
- `getSaveData: () => WorkflowSaveData | null`: Callback to retrieve current workflow state for saving [skyvern-frontend/src/store/WorkflowHasChangesStore.ts:21]().
- `isInternalUpdate: boolean`: Flag to prevent false change detection during UI-only updates [skyvern-frontend/src/store/WorkflowHasChangesStore.ts:16]().

Sources: [skyvern-frontend/src/store/WorkflowHasChangesStore.ts:1-234](), [skyvern-frontend/src/routes/workflows/editor/FlowRenderer.tsx:18-21]()

### WorkflowParametersStore
Stores the list of workflow input parameters. It is initialized during workflow loading via `getInitialParameters` [skyvern-frontend/src/routes/workflows/editor/WorkflowEditor.tsx:66-70]().

**State Structure:**
- `parameters: ParametersState`: Map of parameter keys to their definitions [skyvern-frontend/src/routes/workflows/editor/types.ts:74]().
- `setParameters`: Function to update the parameter set [skyvern-frontend/src/routes/workflows/editor/WorkflowEditor.tsx:53-55]().

Sources: [skyvern-frontend/src/routes/workflows/editor/WorkflowEditor.tsx:12-13](), [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:74]()

### WorkflowSettingsStore
Stores workflow-level settings typically configured in the `StartNode` or via the `WorkflowSettingsEditor` [skyvern-frontend/src/routes/workflows/editor/nodes/StartNode/StartNode.tsx:126]().

**Key State Fields:**
- `webhookCallbackUrl: string`
- `proxyLocation: ProxyLocation`
- `persistBrowserSession: boolean`
- `model: WorkflowModel | null`
- `finallyBlockLabel: string | null`
- `workflowSystemPrompt: string | null`

Sources: [skyvern-frontend/src/routes/workflows/editor/nodes/StartNode/StartNode.tsx:30-43](), [skyvern-frontend/src/routes/workflows/editor/nodes/StartNode/StartNode.tsx:125-128]()

### BlockOutputStore
Stores outputs from executed workflow blocks during debugging or execution monitoring. It is reset when entering the `WorkflowEditor` to ensure a clean slate [skyvern-frontend/src/routes/workflows/editor/WorkflowEditor.tsx:61]().

Sources: [skyvern-frontend/src/routes/workflows/editor/WorkflowEditor.tsx:11](), [skyvern-frontend/src/routes/workflows/editor/WorkflowEditor.tsx:57-61]()

---

## React Query (Server State)

React Query manages server state with built-in caching and invalidation.

### Query Patterns
- **Workflow Queries**: `useWorkflowQuery` fetches a single workflow by its permanent ID [skyvern-frontend/src/routes/workflows/hooks/useWorkflowQuery.ts]() and is used as the primary data source in the editor [skyvern-frontend/src/routes/workflows/editor/WorkflowEditor.tsx:25-31]().
- **Workflow Runs**: `useWorkflowRunsQuery` fetches a paginated list of runs for a specific workflow [skyvern-frontend/src/routes/workflows/hooks/useWorkflowRunsQuery.ts](), used in the `WorkflowPage` [skyvern-frontend/src/routes/workflows/WorkflowPage.tsx:154-165]().
- **Global Workflows**: `useGlobalWorkflowsQuery` retrieves workflows that are globally available [skyvern-frontend/src/routes/workflows/editor/WorkflowEditor.tsx:50-51]().

### Mutation Patterns
- **Workflow Save**: The `useWorkflowSave` hook wraps a mutation that performs a `PUT` request to update the workflow definition [skyvern-frontend/src/store/WorkflowHasChangesStore.ts:133-140]().

Sources: [skyvern-frontend/src/routes/workflows/WorkflowPage.tsx:72-73](), [skyvern-frontend/src/routes/workflows/editor/WorkflowEditor.tsx:22-51](), [skyvern-frontend/src/routes/history/RunHistory.tsx:49-56]()

---

## Form State and Validation

### React Hook Form
Skyvern uses `react-hook-form` for complex inputs, such as the `WorkflowSettingsEditor` and `RunParametersDialog` [skyvern-frontend/src/routes/workflows/workflowRun/RunParametersDialog.tsx]().

### Validation Logic
1. **Jinja2 Reference Validation**: The editor checks for valid Jinja2 references using `containsJinjaReference` and `replaceJinjaReference` [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:181-186]().
2. **Block-Specific Validation**: Individual node types implement validation logic, such as `validateEmailInboxNode` [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:159]() or `validateGoogleSheetsReadNode` [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:164]().
3. **Workflow Errors**: The `getWorkflowErrors` function performs static analysis on the ReactFlow graph to identify errors like duplicate labels or missing required fields [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:148]().
4. **Backend Validation**: Pydantic models in the backend (e.g., `WorkflowDefinitionYAML`) perform final schema validation [skyvern/schemas/workflows.py:41-48]().

Sources: [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:145-186](), [skyvern/schemas/workflows.py:34-60]()

---

## ReactFlow and Graph Data Flow

ReactFlow manages the visual state of the workflow graph. Data flows from the API (YAML) into ReactFlow nodes/edges, and back to YAML for persistence.

Title: Graph Data Transformation Flow
```mermaid
graph LR
    subgraph "API Space (Backend)"
        YAML["WorkflowApiResponse<br/>(WorkflowDefinitionYAML)"]
    end

    subgraph "Logic Space (Frontend Utils)"
        GetElem["getElements()"]
        Layout["layout() (Dagre)"]
        Upgrade["upgradeWorkflowDefinitionToVersionTwo"]
    end

    subgraph "UI Space (ReactFlow)"
        Nodes["AppNode[]"]
        Edges["Edge[]"]
    end

    YAML --> Upgrade
    Upgrade --> GetElem
    GetElem --> Layout
    Layout --> Nodes
    Layout --> Edges
    
    Nodes -->|"buildWhileLoopBlockYAML"| YAML
    Nodes -->|"buildForLoopBlockYAML"| YAML
```
Sources: [skyvern-frontend/src/routes/workflows/editor/WorkflowEditor.tsx:133-137](), [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:144-147](), [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:204-214]()

### Graph Layout
The application uses `@dagrejs/dagre` to calculate node positions automatically [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:1](). The `layout` function takes the current nodes and edges, applies the Dagre algorithm, and returns the positioned elements [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:144]().

Sources: [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:1-3](), [skyvern-frontend/src/routes/workflows/editor/workflowEditorUtils.ts:1095-1118]()

---

## Axios Client and API Integration

The `AxiosClient` provides a centralized configuration for API requests, including base URL setup and credential handling.

**Key Integration Points:**
- **Get Client**: `getClient()` is used to retrieve the configured Axios instance [skyvern-frontend/src/api/AxiosClient.ts]().
- **Repository Pattern (Backend)**: On the server side, `WorkflowRunsRepository` handles database interactions for workflow runs, including status updates and script merging [skyvern/forge/sdk/db/repositories/workflow_runs.py:120-134]().

Title: Workflow Run Data Flow
```mermaid
sequenceDiagram
    participant UI as WorkflowPage
    participant Client as AxiosClient
    participant API as WorkflowRunsRepository
    participant DB as WorkflowRunModel

    UI->>Client: getClient().get("/workflow_runs")
    Client->>API: get_workflow_runs(filters)
    API->>DB: select().where(filters)
    DB-->>API: Row Data
    API-->>Client: WorkflowRun (Schema)
    Client-->>UI: JSON Response
```
Sources: [skyvern-frontend/src/routes/workflows/WorkflowPage.tsx:72](), [skyvern/forge/sdk/db/repositories/workflow_runs.py:120-134](), [skyvern/forge/sdk/db/repositories/workflow_runs.py:47]()

---

## State Summary Table

| Store / Library | Scope | Key Responsibility |
| :--- | :--- | :--- |
| **React Query** | Server State | Managing lifecycle of async data (workflows, runs, tags) and caching [skyvern-frontend/src/routes/workflows/WorkflowPage.tsx:73](). |
| **Zustand** | Application State | Coordinating complex cross-component state like unsaved changes [skyvern-frontend/src/store/WorkflowHasChangesStore.ts:18]() and parameters [skyvern-frontend/src/store/WorkflowParametersStore.ts](). |
| **ReactFlow** | Graph State | Handling the visual representation and connectivity of workflow blocks [skyvern-frontend/src/routes/workflows/editor/FlowRenderer.tsx:47](). |
| **React Hook Form** | Local Component State | Managing form state and validation for block configurations and run dialogs [skyvern-frontend/src/routes/workflows/workflowRun/RunParametersDialog.tsx](). |
| **Axios** | Network Layer | Providing the underlying HTTP client for all API communication [skyvern-frontend/src/api/AxiosClient.ts](). |

Sources: [skyvern-frontend/src/store/WorkflowHasChangesStore.ts:1-20](), [skyvern-frontend/src/routes/workflows/editor/WorkflowEditor.tsx:1-20](), [skyvern-frontend/src/api/AxiosClient.ts]()

---

# Page: API and Integration

# API and Integration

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
- [skyvern/forge/api_app.py](skyvern/forge/api_app.py)
- [skyvern/forge/forge_app.py](skyvern/forge/forge_app.py)
- [skyvern/forge/sdk/copilot/llm_config.py](skyvern/forge/sdk/copilot/llm_config.py)
- [skyvern/forge/sdk/db/id.py](skyvern/forge/sdk/db/id.py)
- [skyvern/forge/sdk/db/models.py](skyvern/forge/sdk/db/models.py)
- [skyvern/forge/sdk/db/utils.py](skyvern/forge/sdk/db/utils.py)
- [skyvern/forge/sdk/executor/async_executor.py](skyvern/forge/sdk/executor/async_executor.py)
- [skyvern/forge/sdk/routes/agent_protocol.py](skyvern/forge/sdk/routes/agent_protocol.py)
- [skyvern/forge/sdk/routes/internal_llms.py](skyvern/forge/sdk/routes/internal_llms.py)
- [skyvern/forge/sdk/schemas/task_v2.py](skyvern/forge/sdk/schemas/task_v2.py)
- [skyvern/forge/sdk/schemas/tasks.py](skyvern/forge/sdk/schemas/tasks.py)
- [skyvern/forge/sdk/workflow/context_manager.py](skyvern/forge/sdk/workflow/context_manager.py)
- [skyvern/forge/sdk/workflow/models/block.py](skyvern/forge/sdk/workflow/models/block.py)
- [skyvern/forge/sdk/workflow/models/parameter.py](skyvern/forge/sdk/workflow/models/parameter.py)
- [skyvern/forge/sdk/workflow/models/workflow.py](skyvern/forge/sdk/workflow/models/workflow.py)
- [skyvern/forge/sdk/workflow/service.py](skyvern/forge/sdk/workflow/service.py)
- [skyvern/schemas/runs.py](skyvern/schemas/runs.py)
- [skyvern/services/block_service.py](skyvern/services/block_service.py)
- [skyvern/services/run_service.py](skyvern/services/run_service.py)
- [skyvern/services/task_v1_service.py](skyvern/services/task_v1_service.py)
- [skyvern/services/task_v2_service.py](skyvern/services/task_v2_service.py)
- [skyvern/services/workflow_service.py](skyvern/services/workflow_service.py)
- [tests/unit/test_internal_llms.py](tests/unit/test_internal_llms.py)
- [tests/unit/test_workflow_copilot_llm_config.py](tests/unit/test_workflow_copilot_llm_config.py)

</details>



This page provides an overview of Skyvern's external integration points, including its REST API, client SDKs, CLI, and third-party integration patterns. Skyvern is designed to be "API-first," where all functionality available in the UI is also accessible programmatically.

## REST API Endpoints

Skyvern exposes a comprehensive REST API built with FastAPI, registered in `api_app.py` [skyvern/forge/api_app.py:18-24](). The API surface is organized to handle both high-level agentic tasks and structured workflow executions.

The API surface is organized into several functional areas:
- **Agent Protocol**: Implements the core task and workflow execution routes, including `POST /tasks` and `POST /workflows/{workflow_id}/run` [skyvern/forge/sdk/routes/agent_protocol.py:97-100]().
- **Workflow Management**: Handlers for creating and updating `WorkflowDefinition` models [skyvern/forge/sdk/routes/agent_protocol.py:142-146]().
- **Legacy Compatibility**: Routes are aliased between `/workflows` and `/agents` to maintain backward compatibility while adopting product-facing terminology [skyvern/forge/api_app.py:167-175]().
- **Artifacts**: Endpoints for retrieving signed URLs for screenshots, recordings, and extracted data [skyvern/forge/sdk/routes/agent_protocol.py:55-63]().

For detailed endpoint documentation, request/response schemas, and the OpenAPI spec, see [REST API Endpoints](#8.1).

**Sources:** [skyvern/forge/api_app.py:18-24](), [skyvern/forge/sdk/routes/agent_protocol.py:1-151](), [skyvern/forge/api_app.py:167-175]()

## CLI Interface

The Skyvern CLI serves as the primary entry point for local development and service orchestration. It provides commands to initialize the system, manage the database, and launch the various service components.

Key CLI capabilities include:
- **Unified Server Launcher**: The `api_app.py` factory generates the main server instance used by the CLI to start the backend [skyvern/forge/api_app.py:1-18]().
- **Diagnostics**: The `doctor` command (linked to system initialization) checks environment health and provider connectivity.
- **Service Management**: Orchestrates the backend service, frontend UI, and browser management layers.

For details on all available commands and service management, see [CLI Interface](#8.2).

**Sources:** [skyvern/forge/api_app.py:1-18](), [skyvern/forge/forge_app_initializer.py:1-10]()

## Configuration and Setup

Skyvern's behavior is driven by a centralized `Settings` singleton [skyvern/config.py:33-34](). This system manages environment variables, database connection strings, and LLM provider credentials.

The initialization flow includes:
- **Database Migrations**: Managed via Alembic and executed during the `start_forge_app` sequence [skyvern/forge/api_app.py:37-38]().
- **Organization Setup**: Automated generation of local API keys and organization entities for single-user or local deployments [skyvern/forge/api_app.py:50-55]().
- **LLM Registry**: Dynamic loading of custom LLM configurations from the database to support diverse model providers [skyvern/forge/api_app.py:39-40]().

For a deep dive into environment variables, provider setup, and deployment strategies, see [Configuration and Setup](#8.3).

**Sources:** [skyvern/forge/api_app.py:33-55](), [skyvern/forge/forge_app_initializer.py:1-20]()

## SDK and Third-Party Integrations

Skyvern provides generated client SDKs to simplify programmatic interaction. These SDKs wrap the `TaskRequest` and `WorkflowRunRequest` models used by the backend [skyvern/schemas/runs.py:117-170]().

Integration highlights:
- **Python and TypeScript SDKs**: Fern-generated clients that mirror the `agent_protocol.py` interface.
- **Webhook Callbacks**: Support for asynchronous result delivery via `deliver_webhook_with_retries` in `task_v2_service.py` [skyvern/services/task_v2_service.py:91-92]().
- **Code Samples**: Ready-to-use snippets for Python and TypeScript are embedded directly in the API documentation [skyvern/forge/sdk/routes/code_samples.py:79-104]().

For details on the SDK structures and integrating Skyvern into your own applications, see [SDK and Third-Party Integrations](#8.4).

**Sources:** [skyvern/schemas/runs.py:117-170](), [skyvern/forge/sdk/routes/code_samples.py:79-104](), [skyvern/services/task_v2_service.py:91-92]()

## Integration Architecture

The following diagrams illustrate how external clients interact with the Skyvern system through various entry points.

### Request Routing Architecture
This diagram maps natural language requests to the code entities responsible for routing them.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["'Extract pricing from amazon.com'"]
        WorkflowJSON["WorkflowDefinition (JSON)"]
    end

    subgraph "Code Entity Space"
        AgentProtocol["agent_protocol.py"]
        TaskRunRequest["TaskRunRequest (runs.py)"]
        WorkflowService["WorkflowService (service.py)"]
        TaskV2Service["task_v2_service.py"]
        
        AgentProtocol -- "validates" --> TaskRunRequest
        AgentProtocol -- "calls" --> WorkflowService
        AgentProtocol -- "orchestrates" --> TaskV2Service
    end

    UserPrompt -.-> AgentProtocol
    WorkflowJSON -.-> AgentProtocol
```
**Sources:** [skyvern/forge/sdk/routes/agent_protocol.py:120-130](), [skyvern/schemas/runs.py:117-120](), [skyvern/forge/sdk/workflow/service.py:172-180]()

### Unified Service Entry
This diagram shows how different integration points converge on the core service layer.

```mermaid
graph LR
    subgraph "Entry Points"
        REST["FastAPI (api_app.py)"]
        SDK["Python/TS SDK"]
        CLI["Typer CLI"]
    end

    subgraph "Service Layer"
        WS["WorkflowService"]
        T1S["task_v1_service.py"]
        T2S["task_v2_service.py"]
    end

    subgraph "Persistence"
        DB["SQLAlchemy (models.py)"]
    end

    REST --> WS
    SDK --> REST
    CLI --> REST
    
    WS --> DB
    T1S --> DB
    T2S --> DB
```
**Sources:** [skyvern/forge/api_app.py:45-49](), [skyvern/forge/sdk/db/models.py:90-103](), [skyvern/services/task_v2_service.py:23-29]()

## API Surface Summary

| Component | Primary Interface | File Reference |
| :--- | :--- | :--- |
| **Task API** | `POST /v1/tasks` | [skyvern/forge/sdk/routes/agent_protocol.py:126-127]() |
| **Workflow API** | `POST /v1/workflows/{id}/run` | [skyvern/forge/sdk/routes/agent_protocol.py:99-100]() |
| **Task Model** | `TaskModel` | [skyvern/forge/sdk/db/models.py:90-91]() |
| **Workflow Model** | `WorkflowModel` | [skyvern/forge/sdk/db/models.py:270-271]() |
| **Artifact API** | `GET /artifacts/{id}` | [skyvern/forge/sdk/routes/agent_protocol.py:55-56]() |
| **Code Samples** | `RUN_WORKFLOW_CODE_SAMPLE_PYTHON` | [skyvern/forge/sdk/routes/code_samples.py:99-100]() |

**Sources:** [skyvern/forge/sdk/routes/agent_protocol.py:1-200](), [skyvern/forge/sdk/db/models.py:90-271](), [skyvern/forge/sdk/routes/code_samples.py:99-100]()

---

# Page: REST API Endpoints

# REST API Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skyvern/forge/prompts/skyvern/improve-prompt-for-ai-browser-agent.j2](skyvern/forge/prompts/skyvern/improve-prompt-for-ai-browser-agent.j2)
- [skyvern/forge/prompts/skyvern/improve-prompt-for-data-extraction.j2](skyvern/forge/prompts/skyvern/improve-prompt-for-data-extraction.j2)
- [skyvern/forge/prompts/skyvern/summarize-workflow-run-output.j2](skyvern/forge/prompts/skyvern/summarize-workflow-run-output.j2)
- [skyvern/forge/sdk/api/azure.py](skyvern/forge/sdk/api/azure.py)
- [skyvern/forge/sdk/db/id.py](skyvern/forge/sdk/db/id.py)
- [skyvern/forge/sdk/db/models.py](skyvern/forge/sdk/db/models.py)
- [skyvern/forge/sdk/db/repositories/browser_sessions.py](skyvern/forge/sdk/db/repositories/browser_sessions.py)
- [skyvern/forge/sdk/db/repositories/credentials.py](skyvern/forge/sdk/db/repositories/credentials.py)
- [skyvern/forge/sdk/db/utils.py](skyvern/forge/sdk/db/utils.py)
- [skyvern/forge/sdk/executor/async_executor.py](skyvern/forge/sdk/executor/async_executor.py)
- [skyvern/forge/sdk/routes/agent_protocol.py](skyvern/forge/sdk/routes/agent_protocol.py)
- [skyvern/forge/sdk/routes/browser_profiles.py](skyvern/forge/sdk/routes/browser_profiles.py)
- [skyvern/forge/sdk/routes/code_samples.py](skyvern/forge/sdk/routes/code_samples.py)
- [skyvern/forge/sdk/routes/credentials.py](skyvern/forge/sdk/routes/credentials.py)
- [skyvern/forge/sdk/routes/prompts.py](skyvern/forge/sdk/routes/prompts.py)
- [skyvern/forge/sdk/routes/run_blocks.py](skyvern/forge/sdk/routes/run_blocks.py)
- [skyvern/forge/sdk/schemas/browser_profiles.py](skyvern/forge/sdk/schemas/browser_profiles.py)
- [skyvern/forge/sdk/schemas/credentials.py](skyvern/forge/sdk/schemas/credentials.py)
- [skyvern/forge/sdk/schemas/prompts.py](skyvern/forge/sdk/schemas/prompts.py)
- [skyvern/forge/sdk/schemas/task_v2.py](skyvern/forge/sdk/schemas/task_v2.py)
- [skyvern/forge/sdk/schemas/tasks.py](skyvern/forge/sdk/schemas/tasks.py)
- [skyvern/forge/sdk/services/credential/azure_credential_vault_service.py](skyvern/forge/sdk/services/credential/azure_credential_vault_service.py)
- [skyvern/forge/sdk/services/credential/bitwarden_credential_service.py](skyvern/forge/sdk/services/credential/bitwarden_credential_service.py)
- [skyvern/forge/sdk/services/credential/credential_vault_service.py](skyvern/forge/sdk/services/credential/credential_vault_service.py)
- [skyvern/forge/sdk/services/credential/custom_credential_vault_service.py](skyvern/forge/sdk/services/credential/custom_credential_vault_service.py)
- [skyvern/forge/sdk/services/credential/gcp_credential_vault_service.py](skyvern/forge/sdk/services/credential/gcp_credential_vault_service.py)
- [skyvern/forge/sdk/services/credential/skyvern_credential_vault_service.py](skyvern/forge/sdk/services/credential/skyvern_credential_vault_service.py)
- [skyvern/forge/sdk/workflow/context_manager.py](skyvern/forge/sdk/workflow/context_manager.py)
- [skyvern/forge/sdk/workflow/models/block.py](skyvern/forge/sdk/workflow/models/block.py)
- [skyvern/forge/sdk/workflow/models/parameter.py](skyvern/forge/sdk/workflow/models/parameter.py)
- [skyvern/forge/sdk/workflow/models/workflow.py](skyvern/forge/sdk/workflow/models/workflow.py)
- [skyvern/forge/sdk/workflow/service.py](skyvern/forge/sdk/workflow/service.py)
- [skyvern/library/skyvern_browser_page_agent.py](skyvern/library/skyvern_browser_page_agent.py)
- [skyvern/schemas/run_blocks.py](skyvern/schemas/run_blocks.py)
- [skyvern/schemas/runs.py](skyvern/schemas/runs.py)
- [skyvern/services/block_service.py](skyvern/services/block_service.py)
- [skyvern/services/run_service.py](skyvern/services/run_service.py)
- [skyvern/services/task_v1_service.py](skyvern/services/task_v1_service.py)
- [skyvern/services/task_v2_service.py](skyvern/services/task_v2_service.py)
- [skyvern/services/workflow_service.py](skyvern/services/workflow_service.py)
- [skyvern/webeye/browser_profile_utils.py](skyvern/webeye/browser_profile_utils.py)
- [tests/unit/forge/sdk/db/test_list_browser_profiles_ordering.py](tests/unit/forge/sdk/db/test_list_browser_profiles_ordering.py)
- [tests/unit/forge/sdk/test_create_browser_profile_from_session_route.py](tests/unit/forge/sdk/test_create_browser_profile_from_session_route.py)
- [tests/unit/forge/sdk/test_delete_browser_profile_route.py](tests/unit/forge/sdk/test_delete_browser_profile_route.py)
- [tests/unit/forge/sdk/test_list_browser_profiles_route.py](tests/unit/forge/sdk/test_list_browser_profiles_route.py)
- [tests/unit/test_browser_profile_usage.py](tests/unit/test_browser_profile_usage.py)
- [tests/unit/test_copy_browser_profile_template.py](tests/unit/test_copy_browser_profile_template.py)
- [tests/unit/test_credential_update_params.py](tests/unit/test_credential_update_params.py)
- [tests/unit/test_default_task_version.py](tests/unit/test_default_task_version.py)
- [tests/unit/test_get_credentials_query_defaults.py](tests/unit/test_get_credentials_query_defaults.py)
- [tests/unit/test_skyvern_credential_vault_service.py](tests/unit/test_skyvern_credential_vault_service.py)
- [tests/unit/test_summarize_output.py](tests/unit/test_summarize_output.py)

</details>



This page documents the HTTP REST API endpoints exposed by Skyvern's FastAPI backend. These endpoints provide programmatic access to task execution, workflow management, browser session control, and run monitoring.

For information about the service layer that implements the business logic behind these endpoints, see [Workflow Execution Service](#5.1). For details on the data models returned by these endpoints, see [Database Schema and Persistence](#5.5).

---

## API Architecture Overview

Skyvern's REST API is built on FastAPI and organized into three router hierarchies defined in `skyvern/forge/sdk/routes/routers.py` [skyvern/forge/sdk/routes/routers.py]().

**Router Structure**

```mermaid
graph TB
    App["FastAPI Application"]
    BaseRouter["base_router<br/>/v1"]
    LegacyRouter["legacy_base_router<br/>/tasks, /workflows"]
    LegacyV2["legacy_v2_router<br/>/v2"]
    
    App --> BaseRouter
    App --> LegacyRouter
    App --> LegacyV2
    
    BaseRouter --> Tasks["/run/tasks<br/>POST"]
    BaseRouter --> Workflows["/run/workflows<br/>POST"]
    BaseRouter --> Runs["/runs/{run_id}<br/>GET"]
    BaseRouter --> Cancel["/runs/{run_id}/cancel<br/>POST"]
    BaseRouter --> CreateWF["/workflows<br/>POST"]
    BaseRouter --> GetWFs["/workflows<br/>GET"]
    BaseRouter --> Sessions["/browser_sessions/*"]
    
    LegacyRouter --> LegacyCreate["/workflows<br/>POST (YAML)"]
    LegacyRouter --> LegacyTasks["/tasks/*"]
    
    style BaseRouter fill:none
    style LegacyRouter fill:none
    style LegacyV2 fill:none
```

**Sources**: [skyvern/forge/sdk/routes/agent_protocol.py:105-105](), [skyvern/forge/sdk/routes/routers.py]()

All endpoints require organization authentication via the `get_current_org` dependency, which validates the `x-api-key` header or cookie-based authentication [skyvern/forge/sdk/routes/agent_protocol.py:65-65]().

---

## Request Flow Architecture

The API endpoints follow a consistent layered architecture from HTTP request to execution:

```mermaid
graph TB
    Client["HTTP Client"]
    Endpoint["FastAPI Endpoint<br/>agent_protocol.py"]
    Auth["Authentication<br/>org_auth_service.get_current_org"]
    Service["Service Layer"]
    Executor["AsyncExecutor"]
    Engine["Execution Engine"]
    DB["AgentDB<br/>PostgreSQL"]
    
    Client -->|"HTTP Request"| Endpoint
    Endpoint -->|"Depends"| Auth
    Auth -->|"Organization"| Endpoint
    Endpoint -->|"task_v1_service.run_task<br/>task_v2_service.initialize_task_v2<br/>workflow_service.run_workflow"| Service
    Service -->|"Queue Background Task"| Executor
    Executor -->|"execute_task<br/>execute_task_v2<br/>execute_workflow"| Engine
    Service -.->|"Create Records"| DB
    Engine -.->|"Update Status"| DB
    Endpoint -->|"Response"| Client
```

**Sources**: [skyvern/forge/sdk/routes/agent_protocol.py:207-304](), [skyvern/forge/sdk/executor/factory.py]()

---

## Task Execution Endpoints

### POST /v1/run/tasks

Executes a single task using one of Skyvern's execution engines. This endpoint supports multiple engine types and can optionally generate a URL from a natural language prompt.

**Endpoint Definition**: `POST /v1/run/tasks` [skyvern/forge/sdk/routes/agent_protocol.py:207-304]()

**Request Flow by Engine Type**

```mermaid
graph LR
    Request["TaskRunRequest"]
    EngineCheck{Engine Type?}
    V1["Skyvern V1<br/>CUA Engines"]
    V2["Skyvern V2"]
    
    TaskGen["task_v1_service<br/>.generate_task"]
    TaskV1["task_v1_service<br/>.run_task"]
    TaskV2["task_v2_service<br/>.initialize_task_v2"]
    
    ExecV1["AsyncExecutor<br/>.execute_task"]
    ExecV2["AsyncExecutor<br/>.execute_task_v2"]
    
    Response["TaskRunResponse"]
    
    Request --> EngineCheck
    EngineCheck -->|"skyvern_v1<br/>openai_cua<br/>anthropic_cua"| V1
    EngineCheck -->|"skyvern_v2"| V2
    
    V1 -->|"If no URL"| TaskGen
    TaskGen --> TaskV1
    V1 --> TaskV1
    TaskV1 --> ExecV1
    
    V2 --> TaskV2
    TaskV2 --> ExecV2
    
    ExecV1 --> Response
    ExecV2 --> Response
```

**Key Request Parameters**

| Field | Type | Description | Source |
|-------|------|-------------|--------|
| `engine` | `RunEngine` | Execution engine (skyvern_v1, skyvern_v2, openai_cua, anthropic_cua) | [skyvern/schemas/runs.py:127-130]() |
| `prompt` | `str` | Natural language task description | [skyvern/schemas/runs.py:118-121]() |
| `url` | `str \| None` | Starting URL (optional, generated if missing) | [skyvern/schemas/runs.py:122-126]() |
| `data_extraction_schema` | `dict \| list \| str \| None` | JSON schema for extracted data | [skyvern/schemas/runs.py:139-142]() |
| `browser_session_id` | `str \| None` | Reuse existing browser session | [skyvern/schemas/runs.py:168-172]() |
| `webhook_url` | `str \| None` | Callback URL for completion | [skyvern/schemas/runs.py:153-156]() |
| `proxy_location` | `ProxyLocationInput` | Geographic proxy location | [skyvern/schemas/runs.py:134-138]() |

**Engine-Specific Behavior**

For **Skyvern V1** and **CUA engines** [skyvern/forge/sdk/routes/agent_protocol.py:218-261]():
1. If `url` is missing, call `task_v1_service.generate_task()` to use LLM for URL generation.
2. Create `TaskRequest` from parameters.
3. Call `task_v1_service.run_task()` to create task and step records.
4. Queue execution via `AsyncExecutorFactory.get_executor().execute_task()`.

For **Skyvern V2** [skyvern/forge/sdk/routes/agent_protocol.py:262-302]():
1. Call `task_v2_service.initialize_task_v2()` to create workflow structure.
2. Queue execution via `AsyncExecutorFactory.get_executor().execute_task_v2()`.
3. Return `TaskRunResponse` with `run_type=task_v2`.

**Sources**: [skyvern/forge/sdk/routes/agent_protocol.py:207-304](), [skyvern/schemas/runs.py:117-239](), [skyvern/services/task_v1_service.py](), [skyvern/services/task_v2_service.py]()

---

## Workflow Execution Endpoints

### POST /v1/run/workflows

Executes a workflow by its permanent ID, optionally providing runtime parameters.

**Endpoint Definition**: `POST /v1/run/workflows` [skyvern/forge/sdk/routes/agent_protocol.py:307-391]()

**Request Model**: `WorkflowRunRequest` [skyvern/schemas/runs.py:308-351]()

| Field | Type | Description |
|-------|------|-------------|
| `workflow_id` | `str` | Workflow permanent ID (starts with `wpid_`) |
| `parameters` | `dict[str, Any]` | Runtime parameter values |
| `browser_session_id` | `str \| None` | Persistent browser session ID |
| `proxy_location` | `ProxyLocationInput` | Geographic proxy targeting |
| `webhook_url` | `str \| None` | Completion callback URL |

**Execution Flow**

```mermaid
sequenceDiagram
    participant Client
    participant Endpoint as "POST /run/workflows"
    participant WorkflowService
    participant Executor as AsyncExecutor
    participant DB as AgentDB
    
    Client->>Endpoint: WorkflowRunRequest
    Endpoint->>WorkflowService: run_workflow()
    WorkflowService->>DB: get_workflow_by_permanent_id()
    DB-->>WorkflowService: Workflow
    WorkflowService->>DB: create_workflow_run()
    DB-->>WorkflowService: WorkflowRun
    WorkflowService->>Executor: execute_workflow(background)
    WorkflowService-->>Endpoint: WorkflowRun
    Endpoint-->>Client: WorkflowRunResponse
```

**Sources**: [skyvern/forge/sdk/routes/agent_protocol.py:307-391](), [skyvern/forge/sdk/workflow/service.py:362-374]()

---

## Run Management Endpoints

### GET /v1/runs/{run_id}

Retrieves status and output for any run type (Task V1, Task V2, Workflow Run).

**Endpoint Definition**: `GET /v1/runs/{run_id}` [skyvern/forge/sdk/routes/agent_protocol.py:394-433]()

**Run ID Prefixes**:
- `tsk_*` - Task V1 [skyvern/forge/sdk/db/id.py:171-173]()
- `tsk_v2_*` - Task V2 [skyvern/forge/sdk/db/id.py:211-213]()
- `wr_*` - Workflow Run [skyvern/forge/sdk/db/id.py:106-108]()

**Service Implementation**: The `run_service.get_run_response()` method identifies the run type from the prefix and queries the appropriate model (`TaskModel`, `TaskV2Model`, or `WorkflowRunModel`) [skyvern/services/run_service.py]().

**Sources**: [skyvern/forge/sdk/routes/agent_protocol.py:394-433](), [skyvern/services/run_service.py]()

---

### POST /v1/runs/{run_id}/cancel

Cancels an in-progress run.

**Endpoint Definition**: `POST /v1/runs/{run_id}/cancel` [skyvern/forge/sdk/routes/agent_protocol.py:436-461]()

**Behavior**:
1. Identifies run type from `run_id` prefix.
2. Updates status to a terminal `canceled` state in the database.
3. If the run has an associated `browser_session_id`, it closes the browser session.

**Sources**: [skyvern/forge/sdk/routes/agent_protocol.py:436-461](), [skyvern/services/run_service.py]()

---

## Run Blocks and Schedules

### GET /v1/runs/{run_id}/blocks

Retrieves the list of blocks executed within a specific workflow run.

**Endpoint Definition**: `GET /v1/runs/{run_id}/blocks` [skyvern/forge/sdk/routes/run_blocks.py]()

**Data Flow**:
The endpoint queries the `WorkflowRunBlockModel` table [skyvern/forge/sdk/db/models.py:311-332]() to return a timeline of block executions, including their status, duration, and output parameters [skyvern/forge/sdk/schemas/workflow_runs.py:73-82]().

**Sources**: [skyvern/forge/sdk/routes/run_blocks.py](), [skyvern/forge/sdk/db/models.py:311-332]()

### Workflow Schedules

Skyvern supports scheduling workflow runs using cron expressions.

**Endpoints**:
- `POST /v1/workflow_schedules`: Create a new schedule [skyvern/forge/sdk/routes/workflow_schedules.py]().
- `GET /v1/workflow_schedules`: List active schedules.

**Model**: `WorkflowScheduleModel` [skyvern/forge/sdk/db/models.py:343-356]() stores the `cron_expression`, `workflow_permanent_id`, and `parameters` to be used for each scheduled run.

**Sources**: [skyvern/forge/sdk/routes/workflow_schedules.py](), [skyvern/forge/sdk/db/models.py:343-356]()

---

## Webhook Callbacks

Skyvern delivers webhooks upon run completion or terminal failure.

**Payload Structure**: `PreparedWorkflowWebhook` [skyvern/services/webhook_delivery.py:157-157]()

```python
{
    "run_id": "wr_123...",
    "status": "completed",
    "output": { ... },
    "failure_reason": null,
    "timestamp": "2025-01-20T10:30:00Z",
    "signature": "sha256=..."
}
```

**Security**: Webhooks are signed using HMAC-SHA256. The signature is generated using `generate_skyvern_webhook_signature` [skyvern/forge/sdk/core/security.py:61-61]() and included in the `x-skyvern-signature` header.

**Delivery**: Handled by `deliver_webhook_with_retries` [skyvern/services/webhook_delivery.py:157-157](), which implements exponential backoff for failed deliveries.

**Sources**: [skyvern/services/webhook_delivery.py](), [skyvern/forge/sdk/core/security.py:61-61]()

---

## OpenAPI Specification

Skyvern automatically generates an OpenAPI 3.0 specification.

**Access Points**:
- **Swagger UI**: `/docs`
- **ReDoc**: `/redoc`
- **JSON Spec**: `/openapi.json`

The specification is used to generate the Python and TypeScript SDKs. It includes detailed schemas for all request and response models, such as `WorkflowDefinition` [skyvern/forge/sdk/workflow/models/workflow.py:133-172]() and `TaskBase` [skyvern/forge/sdk/schemas/tasks.py:30-147]().

**Sources**: [skyvern/forge/sdk/routes/agent_protocol.py](), [skyvern/forge/sdk/workflow/models/workflow.py:133-172](), [skyvern/forge/sdk/schemas/tasks.py:30-147]()

---

# Page: CLI Interface

# CLI Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [skyvern-frontend/src/routes/workflows/WorkflowsPageBanner.tsx](skyvern-frontend/src/routes/workflows/WorkflowsPageBanner.tsx)
- [skyvern/analytics.py](skyvern/analytics.py)
- [skyvern/browser_extension/broker_client.py](skyvern/browser_extension/broker_client.py)
- [skyvern/browser_extension/broker_server.py](skyvern/browser_extension/broker_server.py)
- [skyvern/browser_extension/extension/README.md](skyvern/browser_extension/extension/README.md)
- [skyvern/browser_extension/workstation_grant.py](skyvern/browser_extension/workstation_grant.py)
- [skyvern/cli/browser.py](skyvern/cli/browser.py)
- [skyvern/cli/commands/browser.py](skyvern/cli/commands/browser.py)
- [skyvern/cli/core/browser_ops.py](skyvern/cli/core/browser_ops.py)
- [skyvern/cli/core/client.py](skyvern/cli/core/client.py)
- [skyvern/cli/core/perception_telemetry.py](skyvern/cli/core/perception_telemetry.py)
- [skyvern/cli/core/result.py](skyvern/cli/core/result.py)
- [skyvern/cli/core/session_manager.py](skyvern/cli/core/session_manager.py)
- [skyvern/cli/core/session_ops.py](skyvern/cli/core/session_ops.py)
- [skyvern/cli/credentials.py](skyvern/cli/credentials.py)
- [skyvern/cli/database.py](skyvern/cli/database.py)
- [skyvern/cli/init_command.py](skyvern/cli/init_command.py)
- [skyvern/cli/llm_setup.py](skyvern/cli/llm_setup.py)
- [skyvern/cli/mcp.py](skyvern/cli/mcp.py)
- [skyvern/cli/mcp_tools/__init__.py](skyvern/cli/mcp_tools/__init__.py)
- [skyvern/cli/mcp_tools/_session.py](skyvern/cli/mcp_tools/_session.py)
- [skyvern/cli/mcp_tools/blocks.py](skyvern/cli/mcp_tools/blocks.py)
- [skyvern/cli/mcp_tools/browser.py](skyvern/cli/mcp_tools/browser.py)
- [skyvern/cli/mcp_tools/inspection.py](skyvern/cli/mcp_tools/inspection.py)
- [skyvern/cli/mcp_tools/origin_middleware.py](skyvern/cli/mcp_tools/origin_middleware.py)
- [skyvern/cli/mcp_tools/prompts.py](skyvern/cli/mcp_tools/prompts.py)
- [skyvern/cli/mcp_tools/response.py](skyvern/cli/mcp_tools/response.py)
- [skyvern/cli/mcp_tools/scripts.py](skyvern/cli/mcp_tools/scripts.py)
- [skyvern/cli/mcp_tools/session.py](skyvern/cli/mcp_tools/session.py)
- [skyvern/cli/mcp_tools/telemetry.py](skyvern/cli/mcp_tools/telemetry.py)
- [skyvern/cli/mcp_tools/workflow.py](skyvern/cli/mcp_tools/workflow.py)
- [skyvern/cli/quickstart.py](skyvern/cli/quickstart.py)
- [skyvern/cli/run_commands.py](skyvern/cli/run_commands.py)
- [skyvern/cli/skill_commands.py](skyvern/cli/skill_commands.py)
- [skyvern/cli/skills/README.md](skyvern/cli/skills/README.md)
- [skyvern/cli/skills/qa/SKILL.md](skyvern/cli/skills/qa/SKILL.md)
- [skyvern/cli/skills/testing/SKILL.md](skyvern/cli/skills/testing/SKILL.md)
- [skyvern/cli/status.py](skyvern/cli/status.py)
- [skyvern/cli/tasks.py](skyvern/cli/tasks.py)
- [skyvern/cli/utils.py](skyvern/cli/utils.py)
- [skyvern/cli/workflow.py](skyvern/cli/workflow.py)
- [skyvern/utils/__init__.py](skyvern/utils/__init__.py)
- [skyvern/utils/script_file_paths.py](skyvern/utils/script_file_paths.py)
- [tests/smoke_tests/browser_extension/run_extension_smoke.py](tests/smoke_tests/browser_extension/run_extension_smoke.py)
- [tests/unit/browser_extension/test_workstation_grant.py](tests/unit/browser_extension/test_workstation_grant.py)
- [tests/unit/test_block_validate_code_only.py](tests/unit/test_block_validate_code_only.py)
- [tests/unit/test_cli_commands.py](tests/unit/test_cli_commands.py)
- [tests/unit/test_cli_shared_core.py](tests/unit/test_cli_shared_core.py)
- [tests/unit/test_init_command.py](tests/unit/test_init_command.py)
- [tests/unit/test_init_mcp.py](tests/unit/test_init_mcp.py)
- [tests/unit/test_mcp_browser_tools.py](tests/unit/test_mcp_browser_tools.py)
- [tests/unit/test_mcp_folder_tools.py](tests/unit/test_mcp_folder_tools.py)
- [tests/unit/test_mcp_observe_execute.py](tests/unit/test_mcp_observe_execute.py)
- [tests/unit/test_mcp_observe_v2.py](tests/unit/test_mcp_observe_v2.py)
- [tests/unit/test_mcp_origin_middleware.py](tests/unit/test_mcp_origin_middleware.py)
- [tests/unit/test_mcp_response_size_cap.py](tests/unit/test_mcp_response_size_cap.py)
- [tests/unit/test_mcp_script_caching_live.py](tests/unit/test_mcp_script_caching_live.py)
- [tests/unit/test_mcp_session_lifecycle.py](tests/unit/test_mcp_session_lifecycle.py)
- [tests/unit/test_mcp_telemetry.py](tests/unit/test_mcp_telemetry.py)
- [tests/unit/test_mcp_workflow_create_defaults.py](tests/unit/test_mcp_workflow_create_defaults.py)
- [tests/unit/test_mcp_workflow_guidance.py](tests/unit/test_mcp_workflow_guidance.py)
- [tests/unit/test_mcp_workflow_list_drift.py](tests/unit/test_mcp_workflow_list_drift.py)
- [tests/unit/test_mcp_workflow_tools.py](tests/unit/test_mcp_workflow_tools.py)
- [tests/unit/test_qa_skill_content.py](tests/unit/test_qa_skill_content.py)
- [tests/unit/test_quickstart_browser_install.py](tests/unit/test_quickstart_browser_install.py)
- [tests/unit/test_quickstart_server_extra.py](tests/unit/test_quickstart_server_extra.py)
- [tests/unit/test_run_commands_cleanup.py](tests/unit/test_run_commands_cleanup.py)
- [tests/unit/test_script_file_paths.py](tests/unit/test_script_file_paths.py)
- [tests/unit/test_workflow_persist_code_only.py](tests/unit/test_workflow_persist_code_only.py)

</details>



## Purpose and Scope

The CLI Interface provides command-line access to Skyvern functionality through the `skyvern` command. This page covers the CLI architecture, important commands (`quickstart`, `run`, `init`, `doctor`, `browser`), service management, Model Context Protocol (MCP) integration tools, and the unified server launcher.

The CLI is implemented using Typer and enables users and AI assistants to interact with Skyvern for automation, workflow management, environment setup, and debugging.

Sources: [skyvern/cli/run_commands.py:1-58](), [skyvern/cli/mcp_tools/__init__.py:1-230](), [skyvern/cli/mcp_tools/workflow.py:1-200](), [skyvern/cli/mcp_tools/browser.py:1-193](), [skyvern/cli/init_command.py:1-164](), [skyvern/cli/quickstart.py:1-150]()

---

## CLI Architecture

Skyvern's CLI uses Typer to build a hierarchical command-line interface. The main CLI app aggregates multiple sub-applications, each focused on a domain.

```mermaid
graph TB
    cli_app["cli_app<br/>typer.Typer()"]
    
    run_app["run_app<br/>skyvern.cli.run_commands"]
    init_app["init_app<br/>skyvern.cli.init_command"]
    quickstart_app["quickstart_app<br/>skyvern.cli.quickstart"]
    workflow_app["workflow_app<br/>skyvern.cli.workflow"]
    browser_app["browser_app<br/>skyvern.cli.browser"]
    
    cli_app -->|"add_typer(name='run')"| run_app
    cli_app -->|"add_typer(name='init')"| init_app
    cli_app -->|"add_typer(name='quickstart')"| quickstart_app
    cli_app -->|"add_typer(name='workflow')"| workflow_app
    cli_app -->|"add_typer(name='browser')"| browser_app
```

**Command groups and their roles:**

- `run`: Manage and launch Skyvern services (API server, UI, MCP server)
- `init`: Interactive initialization of environment, database, LLM providers, and browser
- `quickstart`: High-level onboarding command with environment detection and guided setup
- `workflow`: Workflow CRUD and execution
- `browser`: Local browser session and profile management

Entry point registration in `pyproject.toml`:

```toml
[project.scripts]
skyvern = "skyvern.cli.commands:cli_app"
```

Sources: [skyvern/cli/run_commands.py:36](), [skyvern/cli/init_command.py:12](), [skyvern/cli/quickstart.py:24]()

---

## Commands Overview

### 1. Quickstart Command

- Facilitates a one-step setup to get Skyvern running
- Detects environment and suggests usage mode:
  - Cloud/API SDK usage
  - Embedded local SDK (`skyvern[local]`)
  - Self-hosted server (`skyvern[server]`)
- Automatically install missing server dependencies if needed
- Interactively guides user through selecting the setup path

This command balances ease of use with flexibility, letting users start from the cloud SDK quickly or opt for local and server installs when more control is desired.

Key code location: [skyvern/cli/quickstart.py:3-150]()

---

### 2. Run Commands (`skyvern run`)

The `run` command group manages execution of system services.

| Subcommand | Function | Default Port | Notes |
|------------|----------|--------|--------|
| `server`   | Launches the FastAPI backend service | 8000 | Starts API server with reload available |
| `ui`       | Starts the React frontend development server | 8080 | Runs npm-based UI server |
| `mcp`      | Runs the Model Context Protocol (MCP) server (stdio based) | - | Launches MCP service for AI integration |

#### Service Management and Cleanup

- Handles checking and resolving port conflicts using `psutil` to detect blocking processes and optionally kills them automatically [skyvern/cli/run_commands.py:130-170]()
- Ensures resources such as browser sessions, database connections, and MCP HTTP auth connections close gracefully on termination or exit using async cleanup and atexit hooks [skyvern/cli/run_commands.py:60-125]()
- Implements an EOF watcher thread to detect stdin closure for graceful shutdown in stdio mode [skyvern/cli/run_commands.py:158-210]()

Typical lifecycle when launching MCP server events flow:

```mermaid
sequenceDiagram
    participant CLI as skyvern run mcp
    participant MCP as MCPServer
    participant Browser as BrowserSession
    participant DB as Database

    CLI->>MCP: Start MCP HTTP server (async)
    Note right of MCP: MCP tools registered with FastMCP
    
    MCP->>Browser: Open browser session on demand
    MCP->>DB: Connect / migrate database
    
    CLI-->>MCP: Await shutdown or signal
    MCP->>Browser: Close sessions on shutdown
    MCP->>DB: Close connections
    MCP-->>CLI: Exit process
```

Sources: [skyvern/cli/run_commands.py:40-140]()

---

### 3. Init Command (`skyvern init`)

Facilitates interactive setup of local environment, including:

- Selecting backend environment variable file scope (legacy, project, global) [skyvern/cli/init_command.py:180-210]()
- PostgreSQL database initialization and configuration [skyvern/cli/database.py]()
- Configuring multiple LLM providers (OpenAI, Anthropic, Azure, Gemini, etc.) by interactive prompts and secure secret entry [skyvern/cli/llm_setup.py:88-180]()
- Playwright Chromium browser installation if required by the selected browser type [skyvern/cli/init_command.py:105-165]()

The init flow is implemented asynchronously with rich progress bars and detailed console messaging for user interaction, leveraging `rich` and `typer`.

```python
# Example interaction flow (simplified)
run_local = True
env_scope = select_env_scope()
setup_postgresql()
setup_llm_providers()
ensure_playwright_chromium(browser_type)
```

Sources: [skyvern/cli/init_command.py:105-165](), [skyvern/cli/llm_setup.py:87-180]()

---

### 4. Doctor Command

While not shown explicitly in parsed files, the doctor command generally includes environment diagnostics and troubleshooting guidance. It may verify configuration, database connectivity, dependency versions, and running processes.

---

### 5. Browser Commands (`skyvern browser`)

This group interacts with browser session states, browser profiles, and local/remote browsing modes.

Operations include:

- Creating, listing, closing browser sessions (`skyvern_browser_session_create`, `skyvern_browser_session_close`) [skyvern/cli/mcp_tools/session.py:121-200]()
- Managing browser profiles (create, update, delete, list) [skyvern/cli/mcp_tools/__init__.py:87-93]()
- Navigating, clicking, extracting, typing in browser pages programmatically [skyvern/cli/mcp_tools/browser.py:6-160]()
- Support for local vs cloud browser modes, with subprocess isolation or local headless browser [skyvern/cli/core/session_manager.py]()

The browser commands support local browser automation as well as cloud-based browser contexts using proxying and MCP tooling.

Sources: [skyvern/cli/mcp_tools/session.py:121-200](), [skyvern/cli/mcp_tools/__init__.py:40-90](), [skyvern/cli/mcp_tools/browser.py:6-160]()

---

## MCP Integration Tools

The Model Context Protocol (MCP) server allows AI tools to control Skyvern's browser automation via declarative tools.

### MCP Server and Tool Registration

- The MCP server is started within the `skyvern run mcp` command and exposes over 35 tools.
- Uses `FastMCP` framework for tool registration and request dispatch [skyvern/cli/mcp_tools/__init__.py:13-230]()
- Tools cover categories such as:
  - Browser actions like navigate, click, type, extract, wait, screenshot
  - Workflow manipulation: create, run, retry, list workflows
  - Session and browser profile management
  - Credential management
  - Network inspection and debugging
  - File upload/download and storage operations

### Tools Example: Browser Navigation and Interaction

```mermaid
flowchart TD
    NaturalLanguage["AI Assistant Natural Language<br/>e.g. \"Click the login button\""]
    MCP_Tool["MCP Tool: skyvern_click<br/>skyvern/cli/mcp_tools/browser.py:57-160"]
    CoreFunction["Function: do_click_at<br/>skyvern/cli/core/browser_ops.py:37-50"]
    Playwright["Playwright Browser API"]

    NaturalLanguage -->|calls| MCP_Tool
    MCP_Tool -->|calls| CoreFunction
    CoreFunction -->|executes| Playwright
```

The MCP tool validates input, resolves the active browser session context, executes core functions using Playwright, and returns structured results.

### MCP Workflow Tools

- Workflow management exposed as MCP tools (`skyvern_workflow_run`, `skyvern_workflow_list`, `skyvern_workflow_get`) use the HTTP API internally [skyvern/cli/mcp_tools/workflow.py:20-200]()
  
### Natural Language to Code Entity Bridging

```mermaid
graph TD
    subgraph "Natural Language Space (AI Assistant)"
        NavIntent["'Navigate to site'"]
        ClickIntent["'Click button'"]
        ExtractIntent["'Extract data'"]
        WorkflowRunIntent["'Run workflow'"]
    end

    subgraph "MCP Tool Space"
        Tool_Navigate["skyvern_navigate"]
        Tool_Click["skyvern_click"]
        Tool_Extract["skyvern_extract"]
        Tool_WorkflowRun["skyvern_workflow_run"]
    end

    subgraph "Core Implementation"
        Core_Navigate["do_navigate (browser_ops.py)"]
        Core_Click["do_click_at (browser_ops.py)"]
        MCP_WorkflowAPI["HTTP POST /workflows/{id}/run"]
    end

    NavIntent --> Tool_Navigate
    ClickIntent --> Tool_Click
    ExtractIntent --> Tool_Extract
    WorkflowRunIntent --> Tool_WorkflowRun

    Tool_Navigate --> Core_Navigate
    Tool_Click --> Core_Click
    Tool_WorkflowRun --> MCP_WorkflowAPI
```

Sources:  
- MCP tools registration and implementation: [skyvern/cli/mcp_tools/__init__.py:1-230]()  
- Browser tools and session management: [skyvern/cli/mcp_tools/browser.py:20-180](), [skyvern/cli/mcp_tools/session.py:120-180]()  
- Workflow tools implementation: [skyvern/cli/mcp_tools/workflow.py:1-200]()  
- Core browser operations: [skyvern/cli/core/browser_ops.py:10-70]()

---

## Unified Server Launcher

The CLI consolidates all service launches under the `skyvern run` command group, allowing:

- Starting the API backend server (`skyvern run server`) using Uvicorn with FastAPI app instances
- Running the React frontend UI development server (`skyvern run ui`)
- Running the Model Context Protocol server (`skyvern run mcp`) managing AI tool interactions and browser sessions

This organization provides a unified interface for both local development and production deployment workflows.

The implementation includes:

- Graceful shutdown hooks to clean up browser processes and database connections
- Port checking and the ability to terminate port-holding processes before startup
- Asynchronous operation with event loops properly managed to avoid resource leaks

Flow Diagram for `skyvern run mcp` lifecycle:

```mermaid
sequenceDiagram
    participant CLI as Command line
    participant MCP as MCP Server
    participant Browser as Browser Sessions
    participant DB as Database connection

    CLI->>MCP: start MCP server asynchronously
    MCP->>Browser: open browser session on demand
    MCP->>DB: run migrations/connect
    MCP-->>CLI: running

    CLI-->>MCP: receive shutdown signal
    MCP->>Browser: close sessions gracefully
    MCP->>DB: close database connections
    MCP-->>CLI: exit process
```

Sources: [skyvern/cli/run_commands.py:30-123]()

---

# Summary Table: Key CLI Commands

| Command       | Description                                      | Key Implementation Files                 |
|---------------|------------------------------------------------|------------------------------------------|
| `quickstart`  | One-step automated setup and onboarding         | [skyvern/cli/quickstart.py]()            |
| `run`         | Run Skyvern servers (API, UI, MCP)               | [skyvern/cli/run_commands.py]()          |
| `init`        | Interactive local environment initialization     | [skyvern/cli/init_command.py]()           |
| `doctor`      | Diagnose environment issues                       | (Not shown, typically in CLI commands)   |
| `browser`     | Manage browser sessions and profiles              | [skyvern/cli/mcp_tools/session.py]()     |
| MCP tools     | AI-enabled browser and workflow tools             | [skyvern/cli/mcp_tools/__init__.py]()    |
| workflow CLI  | Workflow CRUD and execution                        | [skyvern/cli/workflow.py]()               |

---

# Additional Notes

- The CLI makes extensive use of async Python to manage concurrent IO and background cleanup.
- MCP tool functions mirror CLI commands enabling seamless AI-driven automation.
- The system abstracts environment scoping and configuration location to ease dev and production ops.
- Rich progress and prompt UI elements improve user experience during setup.

This completes the detailed overview of the Skyvern CLI Interface covering core commands, MCP integration, service management, and tooling architecture.

---

# References

- [skyvern/cli/run_commands.py:1-210]()
- [skyvern/cli/init_command.py:1-164]()
- [skyvern/cli/quickstart.py:1-150]()
- [skyvern/cli/mcp_tools/__init__.py:1-230]()
- [skyvern/cli/mcp_tools/workflow.py:1-200]()
- [skyvern/cli/mcp_tools/browser.py:1-193]()
- [skyvern/cli/mcp_tools/session.py:120-180]()
- [skyvern/cli/workflow.py]()

---

# Page: Configuration and Setup

# Configuration and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.env.example](.env.example)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/auto-merge-sync.yml](.github/workflows/auto-merge-sync.yml)
- [.github/workflows/auto-release.yml](.github/workflows/auto-release.yml)
- [.github/workflows/build-docker-image.yml](.github/workflows/build-docker-image.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/claude-code-review.yml](.github/workflows/claude-code-review.yml)
- [.github/workflows/claude.yml](.github/workflows/claude.yml)
- [.github/workflows/inactive-issues-and-prs.yml](.github/workflows/inactive-issues-and-prs.yml)
- [.github/workflows/preview-fern-docs](.github/workflows/preview-fern-docs)
- [.github/workflows/publish-fern-docs.yml](.github/workflows/publish-fern-docs.yml)
- [.github/workflows/sdk-release.yml](.github/workflows/sdk-release.yml)
- [.github/workflows/sync-skyvern-cloud.yml](.github/workflows/sync-skyvern-cloud.yml)
- [.github/workflows/update-openapi.yml](.github/workflows/update-openapi.yml)
- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [Dockerfile.ui](Dockerfile.ui)
- [Dockerfile.ui.dockerignore](Dockerfile.ui.dockerignore)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [alembic/README.md](alembic/README.md)
- [alembic/versions/2026_06_04_0930-8266bacba614_add_credential_folders.py](alembic/versions/2026_06_04_0930-8266bacba614_add_credential_folders.py)
- [docker-compose.yml](docker-compose.yml)
- [docs/developers/browser-automations/overview.mdx](docs/developers/browser-automations/overview.mdx)
- [docs/developers/debugging/faq.mdx](docs/developers/debugging/faq.mdx)
- [docs/developers/debugging/troubleshooting-guide.mdx](docs/developers/debugging/troubleshooting-guide.mdx)
- [docs/developers/getting-started/quickstart.mdx](docs/developers/getting-started/quickstart.mdx)
- [docs/developers/self-hosted/docker.mdx](docs/developers/self-hosted/docker.mdx)
- [docs/developers/self-hosted/kubernetes.mdx](docs/developers/self-hosted/kubernetes.mdx)
- [docs/developers/self-hosted/llm-configuration.mdx](docs/developers/self-hosted/llm-configuration.mdx)
- [docs/developers/self-hosted/overview.mdx](docs/developers/self-hosted/overview.mdx)
- [docs/integrations/local-llms.mdx](docs/integrations/local-llms.mdx)
- [docs/snippets/mcp-content.mdx](docs/snippets/mcp-content.mdx)
- [entrypoint-skyvern.sh](entrypoint-skyvern.sh)
- [entrypoint-skyvernui.sh](entrypoint-skyvernui.sh)
- [fern/fern.config.json](fern/fern.config.json)
- [fern/generators.yml](fern/generators.yml)
- [fern/openapi/overrides.yml](fern/openapi/overrides.yml)
- [nodesource-repo.gpg.key](nodesource-repo.gpg.key)
- [scripts/load_tiktoken.py](scripts/load_tiktoken.py)
- [skyvern-frontend/vite.config.ts](skyvern-frontend/vite.config.ts)
- [skyvern/cli/doctor.py](skyvern/cli/doctor.py)
- [skyvern/config.py](skyvern/config.py)
- [skyvern/forge/sdk/api/llm/api_handler_factory.py](skyvern/forge/sdk/api/llm/api_handler_factory.py)
- [skyvern/forge/sdk/api/llm/config_registry.py](skyvern/forge/sdk/api/llm/config_registry.py)
- [skyvern/forge/sdk/api/llm/models.py](skyvern/forge/sdk/api/llm/models.py)
- [skyvern/forge/sdk/db/repositories/credential_folders.py](skyvern/forge/sdk/db/repositories/credential_folders.py)
- [skyvern/forge/sdk/services/oauth_consent.py](skyvern/forge/sdk/services/oauth_consent.py)
- [skyvern/schemas/credential_folders.py](skyvern/schemas/credential_folders.py)
- [skyvern/schemas/llm.py](skyvern/schemas/llm.py)
- [skyvern/webeye/cdp_download_interceptor.py](skyvern/webeye/cdp_download_interceptor.py)
- [skyvern/webeye/skycdp/facade/page.py](skyvern/webeye/skycdp/facade/page.py)
- [tests/unit/forge/sdk/routes/streaming/test_vnc_routed_url.py](tests/unit/forge/sdk/routes/streaming/test_vnc_routed_url.py)
- [tests/unit/forge/sdk/routes/test_routes_package.py](tests/unit/forge/sdk/routes/test_routes_package.py)
- [tests/unit/helpers.py](tests/unit/helpers.py)
- [tests/unit/test_api_handler_factory.py](tests/unit/test_api_handler_factory.py)
- [tests/unit/test_cdp_download_interceptor.py](tests/unit/test_cdp_download_interceptor.py)
- [tests/unit/test_hydrate_action_resilience.py](tests/unit/test_hydrate_action_resilience.py)

</details>



This page details Skyvern's environment configuration via the `Settings` singleton, the initialization flow (database migration, credential generation, and display management), provider setup for LLMs and password managers, and deployment strategies using Docker and Kubernetes.

## Environment Configuration

Skyvern uses a centralized configuration system built on `pydantic-settings`. The primary entry point is the `Settings` class, which validates and provides type-safe access to environment variables.

### Configuration Loading Flow

The `Settings` singleton resolves environment variables from multiple sources with a specific precedence order. It handles `.env` files dynamically based on the execution context.

```mermaid
graph TD
    subgraph "Environment Sources"
        EnvVar["System Environment Variables"]
        DotEnv[".env / .env.staging / .env.prod"]
        Defaults["Default Values in Settings class"]
    end

    subgraph "Logic Entities"
        EnvIntent["_settings_env_intent()<br/>skyvern/config.py"]
        EnvPaths["backend_env_path_candidates()<br/>skyvern/utils/env_paths.py"]
        SettingsClass["Settings(BaseSettings)<br/>skyvern/config.py"]
    end

    subgraph "Code Objects"
        SettingsObj["settings singleton"]
    end

    EnvVar --> EnvIntent
    EnvIntent --> EnvPaths
    EnvPaths --> SettingsClass
    DotEnv --> SettingsClass
    Defaults --> SettingsClass
    SettingsClass --> SettingsObj
```

**Key Implementation Details:**
*   **Default Database**: If `DATABASE_STRING` is not provided, Skyvern defaults to a local SQLite database at `~/.skyvern/data.db` to allow out-of-the-box operation [skyvern/config.py:21-34]().
*   **Directory Initialization**: The function `_ensure_sqlite_dir` automatically creates the parent directories for SQLite files during server bootstrap [skyvern/config.py:37-45]().
*   **Intent-based Loading**: The system uses `EnvIntent` to decide which `.env` files to prioritize (e.g., `AUTO`, `LOCAL`, `PROD`) [skyvern/config.py:57-61]().

**Sources**: [skyvern/config.py:21-83](), [skyvern/config.py:140-142]()

## Initialization Flow

When Skyvern starts (via `skyvern run server` or `skyvern quickstart`), it performs several initialization steps to ensure the environment is ready for automation.

### 1. Database and Migrations
Skyvern uses SQLAlchemy and Alembic for database management. During startup, the system verifies the database connection and ensures migrations are up to date. The `DATABASE_STRING` supports both SQLite (via `aiosqlite`) and Postgres (via `psycopg`) [skyvern/config.py:34-34](), [skyvern/config.py:140-142]().

### 2. Credential Generation
For local deployments, Skyvern generates a default set of credentials if they don't exist. These are stored in `~/.skyvern/credentials.toml` and allow the UI to authenticate with the API automatically [entrypoint-skyvernui.sh:35-50]().

### 3. Display and Browser Management
Skyvern supports two primary streaming modes for browser interaction:
*   **VNC**: Uses `x11vnc` and `websockify` to stream a headful browser window [Dockerfile:23-29]().
*   **CDP**: Connects directly to the Chrome DevTools Protocol for lower latency [skyvern/config.py:95-98]().

**Sources**: [skyvern/config.py:95-98](), [entrypoint-skyvernui.sh:35-50](), [Dockerfile:23-29]()

## LLM Provider Setup

Skyvern integrates with multiple LLM providers through a registry pattern. Each provider is enabled via a boolean flag (e.g., `ENABLE_OPENAI`) and requires specific API keys.

### Provider Registry
The `LLMConfigRegistry` manages the lifecycle of provider configurations. It validates that all required environment variables are present before allowing a provider to be used [skyvern/forge/sdk/api/llm/config_registry.py:87-90]().

| Provider | Enable Flag | Key Environment Variables |
| :--- | :--- | :--- |
| **OpenAI** | `ENABLE_OPENAI` | `OPENAI_API_KEY` [skyvern/forge/sdk/api/llm/config_registry.py:188-193]() |
| **xAI** | `ENABLE_XAI` | `XAI_API_KEY` [skyvern/forge/sdk/api/llm/config_registry.py:55-70]() |
| **Anthropic** | `ENABLE_ANTHROPIC` | `ANTHROPIC_API_KEY` [skyvern/forge/sdk/api/llm/config_registry.py:302-307]() |
| **Azure** | `ENABLE_AZURE` | `AZURE_API_KEY`, `AZURE_API_BASE`, `AZURE_DEPLOYMENT` [skyvern/forge/sdk/api/llm/config_registry.py:465-475]() |
| **Gemini** | `ENABLE_GEMINI` | `GEMINI_API_KEY` [skyvern/forge/sdk/api/llm/config_registry.py:738-743]() |

### LLM Request Hard Deadlines
To prevent workers from stalling indefinitely on hung LLM providers, Skyvern implements a "hard deadline" enforcement. This is controlled by `ENFORCE_LLM_HARD_DEADLINE` and `LLM_HARD_DEADLINE_GRACE_SECONDS` [skyvern/forge/sdk/api/llm/api_handler_factory.py:157-163](). The budget is calculated based on the number of allowed attempts and the per-request timeout [skyvern/forge/sdk/api/llm/api_handler_factory.py:147-152]().

**Sources**: [skyvern/forge/sdk/api/llm/config_registry.py:73-107](), [skyvern/forge/sdk/api/llm/api_handler_factory.py:157-166]()

## Deployment

Skyvern is designed to be deployed via Docker Compose for local use or Kubernetes for production scale.

### Docker Compose
The `docker-compose.yml` file orchestrates three main services:
1.  **Postgres**: The primary relational store [docker-compose.yml:2-19]().
2.  **Skyvern (Backend)**: The Python API service that runs the agents [docker-compose.yml:20-158]().
3.  **Skyvern UI**: The React-based frontend [docker-compose.yml:159-180]().

### Kubernetes Architecture
In Kubernetes, configuration is managed via Secrets and ConfigMaps. The deployment is split into backend and frontend tiers.

```mermaid
graph LR
    subgraph "Kubernetes Cluster"
        Ingress["Ingress Controller<br/>ingress.yaml"]
        
        subgraph "Frontend Tier"
            FE_Pod["Frontend Pod<br/>frontend-deployment.yaml"]
            FE_Svc["Frontend Service<br/>frontend-service.yaml"]
        end

        subgraph "Backend Tier"
            BE_Pod["Backend Pod<br/>backend-deployment.yaml"]
            BE_Svc["Backend Service<br/>backend-service.yaml"]
            BE_Secret["Backend Secrets<br/>backend-secrets.yaml"]
        end

        subgraph "Data Tier"
            DB_Pod["Postgres Pod<br/>postgres-deployment.yaml"]
            DB_Svc["Postgres Service<br/>postgres-service.yaml"]
        end
    end

    User((User)) --> Ingress
    Ingress --> FE_Svc
    FE_Svc --> FE_Pod
    FE_Pod --> BE_Svc
    BE_Svc --> BE_Pod
    BE_Pod --> BE_Secret
    BE_Pod --> DB_Svc
    DB_Svc --> DB_Pod
```

**Frontend Runtime Injection**: Since the UI is pre-built into static assets, Skyvern uses a custom entrypoint script (`entrypoint-skyvernui.sh`) to inject runtime environment variables (like `VITE_API_BASE_URL`) into the JS bundle using `sed` before starting the web server [entrypoint-skyvernui.sh:68-78]().

**Sources**: [docker-compose.yml:1-180](), [entrypoint-skyvernui.sh:68-78](), [Dockerfile.ui:17-24]()

---

# Page: SDK and Third-Party Integrations

# SDK and Third-Party Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.yamlfmt](.yamlfmt)
- [bitwarden-cli-server/Dockerfile](bitwarden-cli-server/Dockerfile)
- [bitwarden-cli-server/README.md](bitwarden-cli-server/README.md)
- [bitwarden-cli-server/entrypoint.sh](bitwarden-cli-server/entrypoint.sh)
- [docs/api-reference/openapi.json](docs/api-reference/openapi.json)
- [docs/docs.json](docs/docs.json)
- [docs/integrations/cli.mdx](docs/integrations/cli.mdx)
- [docs/integrations/make.mdx](docs/integrations/make.mdx)
- [docs/integrations/n8n.mdx](docs/integrations/n8n.mdx)
- [docs/integrations/workato.mdx](docs/integrations/workato.mdx)
- [docs/integrations/zapier.mdx](docs/integrations/zapier.mdx)
- [docs/sdk-reference/complete-reference.mdx](docs/sdk-reference/complete-reference.mdx)
- [docs/sdk-reference/overview.mdx](docs/sdk-reference/overview.mdx)
- [docs/style.css](docs/style.css)
- [fern/browser-sessions/introduction.mdx](fern/browser-sessions/introduction.mdx)
- [fern/credentials/bitwarden.mdx](fern/credentials/bitwarden.mdx)
- [fern/credentials/credit-cards.mdx](fern/credentials/credit-cards.mdx)
- [fern/credentials/introduction.mdx](fern/credentials/introduction.mdx)
- [fern/credentials/passwords.mdx](fern/credentials/passwords.mdx)
- [fern/credentials/totp.mdx](fern/credentials/totp.mdx)
- [fern/docs.yml](fern/docs.yml)
- [fern/getting-started/prompting-guide.mdx](fern/getting-started/prompting-guide.mdx)
- [fern/getting-started/skyvern-in-action.mdx](fern/getting-started/skyvern-in-action.mdx)
- [fern/integrations/cli.mdx](fern/integrations/cli.mdx)
- [fern/integrations/mcp.mdx](fern/integrations/mcp.mdx)
- [fern/openapi/skyvern_openapi.json](fern/openapi/skyvern_openapi.json)
- [fern/running-tasks/advanced-features.mdx](fern/running-tasks/advanced-features.mdx)
- [packages/skyvern-ui/pyproject.toml](packages/skyvern-ui/pyproject.toml)
- [pyproject.toml](pyproject.toml)
- [skyvern-ts/client/package-lock.json](skyvern-ts/client/package-lock.json)
- [skyvern-ts/client/package.json](skyvern-ts/client/package.json)
- [skyvern-ts/client/src/Client.ts](skyvern-ts/client/src/Client.ts)
- [skyvern-ts/client/src/api/client/requests/CreateBrowserSessionRequest.ts](skyvern-ts/client/src/api/client/requests/CreateBrowserSessionRequest.ts)
- [skyvern-ts/client/src/version.ts](skyvern-ts/client/src/version.ts)
- [skyvern-ts/client/tests/wire/main.test.ts](skyvern-ts/client/tests/wire/main.test.ts)
- [skyvern/cli/mcp_commands.py](skyvern/cli/mcp_commands.py)
- [skyvern/cli/setup_commands.py](skyvern/cli/setup_commands.py)
- [skyvern/client/__init__.py](skyvern/client/__init__.py)
- [skyvern/client/client.py](skyvern/client/client.py)
- [skyvern/client/core/client_wrapper.py](skyvern/client/core/client_wrapper.py)
- [skyvern/client/raw_client.py](skyvern/client/raw_client.py)
- [skyvern/client/types/__init__.py](skyvern/client/types/__init__.py)
- [skyvern/client/types/artifact_type.py](skyvern/client/types/artifact_type.py)
- [skyvern/client/types/for_loop_block.py](skyvern/client/types/for_loop_block.py)
- [skyvern/client/types/for_loop_block_loop_blocks_item.py](skyvern/client/types/for_loop_block_loop_blocks_item.py)
- [skyvern/client/types/for_loop_block_yaml_loop_blocks_item.py](skyvern/client/types/for_loop_block_yaml_loop_blocks_item.py)
- [skyvern/client/types/validation_block_yaml.py](skyvern/client/types/validation_block_yaml.py)
- [skyvern/client/types/while_loop_block.py](skyvern/client/types/while_loop_block.py)
- [skyvern/client/types/while_loop_block_loop_blocks_item.py](skyvern/client/types/while_loop_block_loop_blocks_item.py)
- [skyvern/client/types/while_loop_block_yaml.py](skyvern/client/types/while_loop_block_yaml.py)
- [skyvern/client/types/while_loop_block_yaml_loop_blocks_item.py](skyvern/client/types/while_loop_block_yaml_loop_blocks_item.py)
- [skyvern/client/types/workflow_definition_blocks_item.py](skyvern/client/types/workflow_definition_blocks_item.py)
- [skyvern/client/types/workflow_definition_yaml_blocks_item.py](skyvern/client/types/workflow_definition_yaml_blocks_item.py)
- [tests/unit/test_mcp_commands.py](tests/unit/test_mcp_commands.py)
- [tests/unit/test_setup_commands.py](tests/unit/test_setup_commands.py)
- [uv.lock](uv.lock)

</details>



Skyvern provides a comprehensive suite of SDKs and integrations designed to bridge the gap between natural language intent and browser automation. These tools allow external consumers to programmatically trigger tasks, manage workflows, and integrate Skyvern's autonomous capabilities into existing AI ecosystems like LangChain and LlamaIndex.

## SDK Architecture and Fern Generation

Skyvern utilizes **Fern**, an OpenAPI-first code generator, to generate its client SDKs consistently from the OpenAPI specification located at `fern/openapi/skyvern_openapi.json` [fern/openapi/skyvern_openapi.json:1-7](). This approach guarantees that both Python and TypeScript SDKs remain synchronized with the backend API surface and support the full range of API features.

### Client Structure

The SDKs are organized around a central client class that instantiates and exposes specialized sub-clients for domain-specific API sections such as artifacts, workflows, agents, and server management.

| Component | Role | Code Entity |
| :--- | :--- | :--- |
| **Main Client** | Entry point for all API interactions, managing HTTP session and configuration | `Skyvern` [skyvern/client/client.py:83-166]() |
| **HTTP Wrappers** | Encapsulate synchronous and asynchronous HTTP request execution using `httpx` | `SyncClientWrapper` and `AsyncClientWrapper` [skyvern/client/core/client_wrapper.py:45-80]() |
| **Environments** | Enumerate deployment environments Cloud, Local, etc. for dynamic base URL selection | `SkyvernEnvironment` [skyvern/client/environment.py:8-9]() |

### Data Flow: SDK to Backend

When a user calls an SDK method (like `run_task`), the request flows through several layers:

- The public method on the `Skyvern` client class prepares request parameters.
- It calls the underlying `SyncClientWrapper` or `AsyncClientWrapper` for HTTP interaction.
- The wrapper uses the `HttpClient` abstraction to assemble headers, handle retries, and execute the network request.
- The HTTP call is made to the backend REST API endpoint defined on the server.

This propagation can be visualized as follows:

**SDK Request Propagation**
```mermaid
graph TD
    User["User Code"] -- "run_task(prompt=...)" --> SkyvernClient["Skyvern (client.py)"]
    SkyvernClient -- "calls" --> Wrapper["SyncClientWrapper (client_wrapper.py)"]
    Wrapper -- "executes HTTP request" --> HttpClient["HttpClient (http_client.py)"]
    HttpClient -- "POST /v1/run/tasks" --> API["Skyvern Backend API"]

    subgraph "SDK Entity Space"
        direction TB
        SkyvernClient
        Wrapper
        HttpClient
    end

    subgraph "Backend Space"
        direction TB
        API
    end
```

Sources: [skyvern/client/client.py:83-148](), [skyvern/client/core/client_wrapper.py:45-80](), [fern/openapi/skyvern_openapi.json:9-16]()

## Python SDK

The Python SDK is the primary integration point for data science and backend engineering teams interacting programmatically with Skyvern service. It allows both synchronous and asynchronous usage through separate clients (the sync client is the default).

### Key Classes and Methods

- **`Skyvern`**: Main client class that holds configuration and exposes the API surface [skyvern/client/client.py:83-166]().

- **`run_task()`**: Submits an autonomous task prompt for execution and returns the task run response asynchronously or synchronously. Supports optional headers like user-agent to annotate calls [skyvern/client/client.py:83-147]().

- **`run_workflow()`**: Runs a preconfigured workflow by workflow ID, with parameter injection, supporting advanced orchestration [skyvern/client/client.py:166-172]().

- Additional clients like `scripts`, `schedules`, and `agents` are lazily instantiated sub-clients for interacting with other parts of the API surface [skyvern/client/client.py:148-159]().

The SDK supports configuration of the API base URL (Cloud or Local), API key authentication, request timeout, and custom headers.

Sources: [skyvern/client/client.py:83-166](), [fern/openapi/skyvern_openapi.json:9-105]()

## TypeScript SDK

The TypeScript SDK (`@skyvern/client`) provides a native interface for web applications and Node.js, designed to be idiomatic for JavaScript/TypeScript developers and optimized for usage in frontend and backend JavaScript environments.

### Features

- Mirrors the Python SDK functionality closely with async-first, Promise-returning methods.
- Built on top of modular resource clients: `Agents`, `Artifacts`, `Schedules`, `Scripts` [skyvern-ts/client/src/Client.ts:20-61]().
- Automatically merges API key and telemetry headers (user-agent, sdk name/version).
- Supports enhanced developer experience with type safety, auto-generated method signatures, and inline documentation.

### Usage Example

```typescript
import { SkyvernClient } from "@skyvern/client";

const skyvern = new SkyvernClient({ apiKey: "YOUR_API_KEY" });

await skyvern.runTask({
    body: {
        prompt: "Find the top 3 posts on Hacker News."
    }
});
```

The above code triggers a task run on the Skyvern backend asynchronously.

Sources: [skyvern-ts/client/package.json:1-50](), [skyvern-ts/client/src/Client.ts:20-61](), [fern/openapi/skyvern_openapi.json:98-101]()

## Third-Party AI Integrations

Skyvern offers integration packages to embed Skyvern as a tool or an agent inside popular AI orchestration frameworks like LangChain and LlamaIndex. These enable users to combine Skyvern's autonomous browser automation with large language model (LLM) chains and query engines.

### LangChain Integration

- Packaged under `skyvern-langchain`.
- Wraps the Python SDK to implement LangChain's `BaseTool` and `Agent` interfaces, making Skyvern callable from LangChain chains or agents [integrations/langchain/skyvern_langchain/agent.py]().

- Dependencies include `skyvern>=0.2.0` and `langchain>=1.2.0` [integrations/langchain/pyproject.toml:8-14]().

- Enables execution of browser automation tasks as LangChain tools.

### LlamaIndex Integration

- The `skyvern-llamaindex` package integrates with the LlamaIndex ecosystem to fetch and process data from dynamic web sources via Skyvern agents.
- Focuses on providing structured data indexing and retrieval driven by Skyvern task executions [integrations/llama_index/pyproject.toml:7-15]().

### Natural Language to Code Entity Mapping Diagram

This diagram bridges the natural language intent to specific code entities in the integrations and SDKs:

```mermaid
graph LR
    subgraph "Natural Language Intent"
        Intent["'Find the cheapest flight'"]
    end

    subgraph "Orchestration Layer"
        LC["LangChain Agent"]
        LI["LlamaIndex QueryEngine"]
    end

    subgraph "Skyvern Integration Space"
        LCAgent["skyvern_langchain.SkyvernAgent"]
        LIAgent["skyvern_llamaindex.SkyvernAgent"]
        SDK["skyvern.client.Skyvern (Python SDK)"]
    end

    Intent --> LC
    Intent --> LI
    LC --> LCAgent
    LI --> LIAgent
    LCAgent --> SDK
    LIAgent --> SDK
    SDK -- "API Call" --> Backend["Skyvern Backend API"]
```

Sources: [integrations/langchain/pyproject.toml:8-14](), [integrations/llama_index/pyproject.toml:7-15](), [skyvern/client/client.py:83-166]()

## Fern-Generated Client Structure

The Python and TypeScript SDKs are generated automatically using Fern from the `skyvern_openapi.json` specification. The generated clients provide comprehensive coverage of Skyvern’s REST API endpoints including:

- Agents and tasks execution endpoints (`/v1/run/tasks`, `/v1/run/agents`).
- Workflow management.
- Browser session and profile management.
- Artifact uploads and downloads.
- Credential vault access.

This ensures that SDK methods, request/response types, and error handling remain consistent with the backend implementation.

## Integration Patterns for External Consumers

Skyvern supports several integration patterns for external consumers such as n8n, Zapier, Make, and Workato, which often rely on webhook callbacks and credential injection.

### Webhook Integration

Skyvern allows external systems to receive asynchronous notifications about task or workflow run completion or failure. Consumers provide a `webhook_url` parameter when invoking `run_task` or `run_workflow` [skyvern/client/client.py:147-165](). The backend then sends a POST request to the URL with run status and results [fern/openapi/skyvern_openapi.json:29-34]().

### Credential Injection

- External consumers can inject Multi-Factor Authentication credentials into runs through parameters such as `totp_identifier` and `totp_url`.
- Additionally, Skyvern integrates with credential vaults like Bitwarden, 1Password, and Azure Vault, enabling injection of stored secrets during run execution [skyvern/client/client.py:150-160]().

These patterns allow external workflow automation tools to trigger Skyvern tasks with proper authentication and receive results in an event-driven manner.

---

# Summary Diagram: Natural Language to SDK to Backend Execution

```mermaid
graph TB
    NL["Natural Language Request"]
    UserApp["External Consumer\n(e.g., n8n, Zapier)"]
    SDK[Python SDK\n`skyvern.client.Skyvern`]
    TS_SDK[TypeScript SDK\n`SkyvernClient`]
    BackendAPI["Skyvern Backend API\n(FastAPI)"]

    NL --> UserApp
    UserApp --> SDK
    UserApp --> TS_SDK
    SDK --> BackendAPI
    TS_SDK --> BackendAPI
```

Sources: [skyvern/client/client.py:83-166](), [skyvern-ts/client/src/Client.ts:20-61](), [fern/openapi/skyvern_openapi.json:9-16](), [integrations/langchain/skyvern_langchain/agent.py]()

# References

- Python SDK client: `skyvern/client/client.py`
- Client wrapper layer: `skyvern/client/core/client_wrapper.py`
- OpenAPI spec: `fern/openapi/skyvern_openapi.json`
- TypeScript SDK source: `skyvern-ts/client/src/Client.ts`, `skyvern-ts/client/package.json`
- LangChain integration: `integrations/langchain/`
- LlamaIndex integration: `integrations/llama_index/`

---

This completes the documentation for the SDK and third-party integrations for Skyvern.

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skyvern/forge/sdk/artifact/manager.py](skyvern/forge/sdk/artifact/manager.py)
- [skyvern/forge/sdk/artifact/models.py](skyvern/forge/sdk/artifact/models.py)
- [skyvern/forge/sdk/artifact/storage/azure.py](skyvern/forge/sdk/artifact/storage/azure.py)
- [skyvern/forge/sdk/artifact/storage/base.py](skyvern/forge/sdk/artifact/storage/base.py)
- [skyvern/forge/sdk/artifact/storage/gcs.py](skyvern/forge/sdk/artifact/storage/gcs.py)
- [skyvern/forge/sdk/artifact/storage/local.py](skyvern/forge/sdk/artifact/storage/local.py)
- [skyvern/forge/sdk/artifact/storage/s3.py](skyvern/forge/sdk/artifact/storage/s3.py)
- [skyvern/forge/sdk/routes/browser_sessions.py](skyvern/forge/sdk/routes/browser_sessions.py)
- [skyvern/forge/sdk/schemas/persistent_browser_sessions.py](skyvern/forge/sdk/schemas/persistent_browser_sessions.py)
- [skyvern/schemas/browser_sessions.py](skyvern/schemas/browser_sessions.py)
- [skyvern/webeye/default_persistent_sessions_manager.py](skyvern/webeye/default_persistent_sessions_manager.py)
- [skyvern/webeye/persistent_sessions_manager.py](skyvern/webeye/persistent_sessions_manager.py)
- [skyvern/webeye/schemas.py](skyvern/webeye/schemas.py)
- [skyvern/webeye/video_utils.py](skyvern/webeye/video_utils.py)
- [tests/unit/forge/sdk/routes/test_browser_sessions.py](tests/unit/forge/sdk/routes/test_browser_sessions.py)
- [tests/unit/test_browser_session_download_artifacts.py](tests/unit/test_browser_session_download_artifacts.py)
- [tests/unit/test_browser_session_recording_artifacts.py](tests/unit/test_browser_session_recording_artifacts.py)
- [tests/unit/test_downloaded_files_artifact_urls.py](tests/unit/test_downloaded_files_artifact_urls.py)
- [tests/unit/test_persistent_session_reaper.py](tests/unit/test_persistent_session_reaper.py)
- [tests/unit/test_self_host_artifact_url_fallback.py](tests/unit/test_self_host_artifact_url_fallback.py)
- [tests/unit/test_step_archive_accumulator.py](tests/unit/test_step_archive_accumulator.py)
- [tests/unit/test_video_utils.py](tests/unit/test_video_utils.py)
- [tests/unit/webeye/test_browser_session_response.py](tests/unit/webeye/test_browser_session_response.py)

</details>



This page provides a high-level overview of Skyvern's advanced capabilities that extend the core automation engine. These features enable intelligent multi-turn interactions, state persistence, and complex artifact management.

The advanced features of Skyvern include:
- **Persistent Browser Sessions and Profiles** ([Persistent Browser Sessions and Profiles](#9.1)): Managing long-lived browser contexts and authenticated states.
- **Artifact Collection and Storage** ([Artifact Collection and Storage](#9.2)): Handling screenshots, video recordings, and network logs across various storage backends.
- **TaskV2 and Dynamic Workflow Generation** ([TaskV2 and Dynamic Workflow Generation](#9.3)): The "Cruise" system for autonomous, LLM-driven planning and execution.
- **Multi-Field TOTP and Credential Management** ([Multi-Field TOTP and Credential Management](#9.4)): Secure vault integration and complex auth sequences.
- **Workflow Copilot** ([Workflow Copilot](#9.5)): An AI-powered assistant for building and debugging workflows.

## Feature Architecture

Advanced features integrate with the core engine by wrapping the agent loop with additional context, persistence layers, and enforcement logic.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserGoal["User Goal / Chat Input"]
        Copilot["Workflow Copilot Agent"]
    end
    
    subgraph "Code Entity Space"
        Agent["agent.py: run_copilot_agent"]
        Context["context.py: CopilotContext"]
        Enforcement["enforcement.py: _check_enforcement"]
        Tools["tools.py: function_tool definitions"]
    end
    
    subgraph "Persistence & Infrastructure"
        PBS["persistent_sessions_manager.py: PersistentSessionsManager"]
        Vault["CredentialVaultService"]
        Storage["manager.py: ArtifactManager"]
    end
    
    UserGoal --> Copilot
    Copilot --> Agent
    Agent --> Context
    Agent --> Enforcement
    Agent --> Tools
    
    Tools --> PBS
    Tools --> Vault
    Tools --> Storage
```

**Diagram: Advanced Features Bridge**  
Sources: [skyvern/forge/sdk/copilot/agent.py:1-100](), [skyvern/forge/sdk/copilot/tools.py:1-100](), [skyvern/webeye/persistent_sessions_manager.py:22-50](), [skyvern/forge/sdk/artifact/manager.py:40-100]()

## Persistent Browser Sessions and Profiles
Skyvern supports persistent browser environments that survive beyond a single workflow execution. This is managed by the `PersistentSessionsManager` protocol [skyvern/webeye/persistent_sessions_manager.py:22-192]().

- **Session Lifecycle**: Sessions can be created, occupied, and released via the API [skyvern/forge/sdk/routes/browser_sessions.py:172-200]().
- **Profiles**: Authenticated states (cookies, local storage) are preserved. A session persists its profile at teardown if `generate_browser_profile` is set or a `browser_profile_id` is reused [skyvern/forge/sdk/schemas/persistent_browser_sessions.py:137-144]().
- **Persistence**: Managed via the `PersistentBrowserSession` model [skyvern/forge/sdk/schemas/persistent_browser_sessions.py:67-113]().

For details, see [Persistent Browser Sessions and Profiles](#9.1).

## Artifact Collection and Storage
The system automatically captures evidence of every action taken by the agent. This is orchestrated by the `ArtifactManager` [skyvern/forge/sdk/artifact/manager.py:40-70]() and stored via pluggable backends like S3, Azure, or Local storage.

| Artifact Type | Code Entity | Purpose |
| :--- | :--- | :--- |
| Screenshots | `ArtifactType.SCREENSHOT_LLM` | Visual state for LLM reasoning [skyvern/forge/sdk/artifact/models.py:27-27]() |
| Recordings | `ArtifactType.RECORDING` | Video playback of the automation [skyvern/forge/sdk/artifact/models.py:11-11]() |
| HAR Logs | `ArtifactType.HAR` | Network request/response inspection [skyvern/forge/sdk/artifact/models.py:60-60]() |
| Step Archives | `ArtifactType.STEP_ARCHIVE` | Bundled artifacts per execution step [skyvern/forge/sdk/artifact/models.py:68-69]() |

Sources: [skyvern/forge/sdk/artifact/models.py:10-80](), [skyvern/forge/sdk/artifact/storage/s3.py:66-100](), [skyvern/forge/sdk/artifact/storage/azure.py:63-90](), [skyvern/forge/sdk/artifact/storage/local.py:50-80]()

For details, see [Artifact Collection and Storage](#9.2).

## TaskV2 and Dynamic Workflow Generation
TaskV2 (internally referred to as "Cruise") is an iterative planning system where the LLM dynamically builds the plan based on live page evidence.

- **Iterative Planning**: Uses `Thought` and `TaskV2` schemas to track autonomous progress [skyvern/forge/sdk/schemas/task_v2.py:1-50]().
- **Shadow Workflows**: Dynamically generates workflow blocks based on observed DOM structures.
- **Deep Thinking**: Leverages reasoning budgets to handle complex navigation and error recovery.

For details, see [TaskV2 and Dynamic Workflow Generation](#9.3).

## Multi-Field TOTP and Credential Management
Skyvern provides a secure vault for managing sensitive information and handling complex authentication flows.

- **Credential Vault**: Integrates with external providers and internal secret management.
- **TOTP Handling**: Supports multi-field sequences where credentials and codes must be entered across multiple pages.
- **Redaction**: The `ArtifactManager` automatically redacts secrets from text-based artifacts (HTML, Logs, HAR) before storage [skyvern/forge/sdk/artifact/manager.py:101-125]().

Sources: [skyvern/forge/sdk/artifact/manager.py:101-125](), [skyvern/forge/sdk/artifact/models.py:127-133]()

For details, see [Multi-Field TOTP and Credential Management](#9.4).

## Workflow Copilot
The Workflow Copilot is a specialized agent designed to help developers build and fix workflows through a chat interface.

```mermaid
sequenceDiagram
    participant User
    participant Agent as agent.py:run_copilot_agent
    participant Policy as request_policy.py
    participant Tool as tools.py:update_and_run_blocks
    participant Browser as BrowserState

    User->>Agent: "Add a login step to this site"
    Agent->>Policy: Validate request (check for raw secrets)
    Policy-->>Agent: Request Valid
    Agent->>Tool: Execute "Build-Test-Fix" loop
    Tool->>Browser: Navigate & Inspect
    Browser-->>Tool: Page Evidence (DOM/Screenshot)
    Tool-->>Agent: Test Results
    Agent->>User: "I've added the login block. Here is the draft."
```

**Diagram: Copilot Multi-turn Loop**  
Sources: [skyvern/forge/sdk/copilot/agent.py:1-200](), [skyvern/forge/sdk/copilot/tools.py:1-200](), [skyvern/webeye/browser_state.py:1-50]()

- **Build-Test-Fix**: The copilot automatically attempts to run the blocks it writes to verify they work [skyvern/forge/sdk/copilot/agent.py:141-156]().
- **Enforcement Nudges**: System-level prompts that ensure the agent follows safety and reliability policies [skyvern/forge/sdk/copilot/enforcement.py:19-41]().
- **Grounding**: Ensures the agent only authors blocks based on what it actually "sees" on the page via composition evidence [skyvern/forge/sdk/copilot/composition_evidence.py:1-50]().

For details, see [Workflow Copilot](#9.5).

---

# Page: Persistent Browser Sessions and Profiles

# Persistent Browser Sessions and Profiles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skyvern-frontend/src/components/GeoTargetSelector.tsx](skyvern-frontend/src/components/GeoTargetSelector.tsx)
- [skyvern-frontend/src/components/ProxySelector.tsx](skyvern-frontend/src/components/ProxySelector.tsx)
- [skyvern-frontend/src/routes/browserSessions/BrowserSession.test.ts](skyvern-frontend/src/routes/browserSessions/BrowserSession.test.ts)
- [skyvern-frontend/src/routes/browserSessions/BrowserSession.tsx](skyvern-frontend/src/routes/browserSessions/BrowserSession.tsx)
- [skyvern-frontend/src/routes/browserSessions/BrowserSession.utils.ts](skyvern-frontend/src/routes/browserSessions/BrowserSession.utils.ts)
- [skyvern-frontend/src/routes/browserSessions/BrowserSessionOccupiedBy.test.tsx](skyvern-frontend/src/routes/browserSessions/BrowserSessionOccupiedBy.test.tsx)
- [skyvern-frontend/src/routes/browserSessions/BrowserSessionOccupiedBy.tsx](skyvern-frontend/src/routes/browserSessions/BrowserSessionOccupiedBy.tsx)
- [skyvern-frontend/src/routes/browserSessions/BrowserSessionVideo.tsx](skyvern-frontend/src/routes/browserSessions/BrowserSessionVideo.tsx)
- [skyvern-frontend/src/routes/browserSessions/BrowserSessions.test.tsx](skyvern-frontend/src/routes/browserSessions/BrowserSessions.test.tsx)
- [skyvern-frontend/src/routes/browserSessions/BrowserSessions.tsx](skyvern-frontend/src/routes/browserSessions/BrowserSessions.tsx)
- [skyvern-frontend/src/routes/browserSessions/browserSessionQueryUtils.test.ts](skyvern-frontend/src/routes/browserSessions/browserSessionQueryUtils.test.ts)
- [skyvern-frontend/src/routes/browserSessions/browserSessionQueryUtils.ts](skyvern-frontend/src/routes/browserSessions/browserSessionQueryUtils.ts)
- [skyvern-frontend/src/routes/browserSessions/hooks/useCreateBrowserSessionMutation.test.tsx](skyvern-frontend/src/routes/browserSessions/hooks/useCreateBrowserSessionMutation.test.tsx)
- [skyvern-frontend/src/routes/browserSessions/hooks/useCreateBrowserSessionMutation.ts](skyvern-frontend/src/routes/browserSessions/hooks/useCreateBrowserSessionMutation.ts)
- [skyvern-frontend/src/routes/browserSessions/recordingUrl.ts](skyvern-frontend/src/routes/browserSessions/recordingUrl.ts)
- [skyvern-frontend/src/routes/workflows/types/browserSessionTypes.ts](skyvern-frontend/src/routes/workflows/types/browserSessionTypes.ts)
- [skyvern-frontend/src/util/geoSearch.ts](skyvern-frontend/src/util/geoSearch.ts)
- [skyvern/forge/sdk/db/repositories/browser_sessions.py](skyvern/forge/sdk/db/repositories/browser_sessions.py)
- [skyvern/forge/sdk/routes/browser_profiles.py](skyvern/forge/sdk/routes/browser_profiles.py)
- [skyvern/forge/sdk/routes/browser_sessions.py](skyvern/forge/sdk/routes/browser_sessions.py)
- [skyvern/forge/sdk/routes/code_samples.py](skyvern/forge/sdk/routes/code_samples.py)
- [skyvern/forge/sdk/routes/run_blocks.py](skyvern/forge/sdk/routes/run_blocks.py)
- [skyvern/forge/sdk/schemas/browser_profiles.py](skyvern/forge/sdk/schemas/browser_profiles.py)
- [skyvern/forge/sdk/schemas/persistent_browser_sessions.py](skyvern/forge/sdk/schemas/persistent_browser_sessions.py)
- [skyvern/schemas/browser_sessions.py](skyvern/schemas/browser_sessions.py)
- [skyvern/schemas/run_blocks.py](skyvern/schemas/run_blocks.py)
- [skyvern/webeye/browser_profile_utils.py](skyvern/webeye/browser_profile_utils.py)
- [skyvern/webeye/default_persistent_sessions_manager.py](skyvern/webeye/default_persistent_sessions_manager.py)
- [skyvern/webeye/persistent_sessions_manager.py](skyvern/webeye/persistent_sessions_manager.py)
- [skyvern/webeye/schemas.py](skyvern/webeye/schemas.py)
- [tests/unit/forge/sdk/db/test_list_browser_profiles_ordering.py](tests/unit/forge/sdk/db/test_list_browser_profiles_ordering.py)
- [tests/unit/forge/sdk/routes/test_browser_sessions.py](tests/unit/forge/sdk/routes/test_browser_sessions.py)
- [tests/unit/forge/sdk/test_create_browser_profile_from_session_route.py](tests/unit/forge/sdk/test_create_browser_profile_from_session_route.py)
- [tests/unit/forge/sdk/test_delete_browser_profile_route.py](tests/unit/forge/sdk/test_delete_browser_profile_route.py)
- [tests/unit/forge/sdk/test_list_browser_profiles_route.py](tests/unit/forge/sdk/test_list_browser_profiles_route.py)
- [tests/unit/test_browser_profile_usage.py](tests/unit/test_browser_profile_usage.py)
- [tests/unit/test_copy_browser_profile_template.py](tests/unit/test_copy_browser_profile_template.py)
- [tests/unit/test_persistent_session_reaper.py](tests/unit/test_persistent_session_reaper.py)
- [tests/unit/test_self_host_artifact_url_fallback.py](tests/unit/test_self_host_artifact_url_fallback.py)
- [tests/unit/test_step_archive_accumulator.py](tests/unit/test_step_archive_accumulator.py)
- [tests/unit/webeye/test_browser_session_response.py](tests/unit/webeye/test_browser_session_response.py)

</details>



## Purpose and Scope

Persistent Browser Sessions enable long-lived browser contexts that survive task and workflow completions, allowing multiple automation runs to share the same browser state—including cookies, local storage, and authentication. This page explains the implementation of session persistence via the `PersistentSessionsManager` protocol, browser profile management, session lifecycle handling, and the frontend UI components for browser sessions management.

---

## System Architecture

The persistent browser session system extends the core browser management by enabling browser contexts to live beyond individual workflows or tasks. This allows running automation as a consistent authenticated or stateful user, accelerating sequential executions.

### Component Relationships and Responsibilities

```mermaid
graph TB
    subgraph "API Layer"
        ROUTES["skyvern/forge/sdk/routes/browser_sessions.py"]
        APP["ForgeApp.PERSISTENT_SESSIONS_MANAGER"]
    end
    
    subgraph "Session Management"
        PSM["DefaultPersistentSessionsManager\n(skyvern/webeye/default_persistent_sessions_manager.py)"]
        BS["BrowserSession (Dataclass)"]
        VAL["validate_session_for_renewal()"]
    end
    
    subgraph "Browser & State"
        BM["RealBrowserManager"]
        BSTATE["BrowserState"]
        BCF["BrowserContextFactory"]
    end
    
    subgraph "Persistence"
        DB["AgentDB\n(browser_sessions table)"]
        STORAGE["BaseStorage\n(S3/Azure/Local)"]
    end
    
    ROUTES -->|"create_session()/close_session()| PSM
    PSM -->|"_browser_sessions: dict"<br>session_id → BrowserSession| BS
    BS -->|"holds"| BSTATE
    BM -->|set/get_browser_state()| PSM
    PSM -->|"DB persistence"| DB
    ROUTES -->|convert session → response| STORAGE
    
    PSM -->|renew_session()| VAL
    VAL --> DB
    
    BSTATE -->|"creates browser context"| BCF
    ROUTES -->|"session responses"| STORAGE
```

- The `ForgeApp` singleton maintains the `PERSISTENT_SESSIONS_MANAGER` instance, usually implemented by `DefaultPersistentSessionsManager`.
- `DefaultPersistentSessionsManager` keeps an in-memory map of active sessions with their `BrowserState` wrappers (`BrowserSession` class).
- Interaction with the persistent browser state storage and session metadata is done via the `AgentDB` repository layer.
- The `RealBrowserManager` handles launching and managing the underlying browser processes and contexts.
- Session APIs in `browser_sessions.py` provide REST endpoints for session creation, listing, updating, and closing.
- Persistent session metadata and artifacts are served via storage (e.g., S3 or Azure).
  
**Sources:** [skyvern/webeye/persistent_sessions_manager.py:22-138](), [skyvern/webeye/default_persistent_sessions_manager.py:35-185](), [skyvern/forge/sdk/routes/browser_sessions.py:10-185](), [skyvern/forge/forge_app.py:91-91](), [skyvern/webeye/schemas.py:18-114]()

---

## Data Models and Lifecycle

### PersistentBrowserSession Model Overview

The core session metadata is encapsulated in the `PersistentBrowserSession` Pydantic model. This model reflects database records from the `browser_sessions` table and exposes:

| Field                    | Type                        | Description                                                                                      |
|--------------------------|-----------------------------|------------------------------------------------------------------------------------------------|
| `persistent_browser_session_id` | `str`                   | Unique session ID starting with `pbs_`                                                        |
| `organization_id`         | `str`                       | Owner organization ID                                                                           |
| `runnable_type`           | `str | None`                | Type of runnable occupying this session (`task`, `workflow_run`, etc.)                         |
| `runnable_id`             | `str | None`                | Identifier for current runnable                                                                |
| `browser_address`         | `str | None`                | CDP WebSocket URL to connect to this browser session                                          |
| `browser_profile_id`      | `str | None`                | ID of the browser profile loaded into this session (prefixed `bp_`)                           |
| `generate_browser_profile`| `bool`                      | If true, session's browser profile is saved when session ends                                  |
| `extensions`              | `list[Extensions] | None`  | Installed extensions (e.g., ad-blocker, captcha-solver)                                       |
| `status`                 | `str | None`                 | Current state (`created`, `running`, `retry`, `completed`, `failed`, `timeout`, etc.)         |
| `timeout_minutes`         | `int | None`                | Session timeout in minutes                                                                     |
| `started_at`              | `datetime | None`           | Timestamp when session started                                                                |
| `completed_at`            | `datetime | None`           | Timestamp when session ended                                                                   |
| `created_at`              | `datetime`                  | Record creation timestamp                                                                      |
| `modified_at`             | `datetime`                  | Last modification timestamp                                                                    |

Use `BrowserSessionResponse.from_browser_session()` to convert the model for API responses, including derived data such as download artifacts and streaming support info.

```mermaid
classDiagram
    class PersistentBrowserSession {
        <<Pydantic Model>>
        - persistent_browser_session_id: str
        - organization_id: str
        - runnable_type: Optional[str]
        - runnable_id: Optional[str]
        - browser_address: Optional[str]
        - browser_profile_id: Optional[str]
        - generate_browser_profile: bool
        - extensions: Optional[List[Extensions]]
        - status: Optional[str]
        - timeout_minutes: Optional[int]
        - started_at: Optional[datetime]
        - completed_at: Optional[datetime]
        - created_at: datetime
        - modified_at: datetime
    }
```

**Sources:** [skyvern/forge/sdk/schemas/persistent_browser_sessions.py:67-147](), [skyvern/webeye/schemas.py:24-113]()

---

### Session Lifecycle States

The session states track the status from creation to completion or failure.

```mermaid
stateDiagram-v2
    [*] --> created: create_browser_session()
    created --> running: occupy_browser_session()
    running --> running: Run workflow/task
    running --> retry: Temporary error; retry queued
    retry --> running: Retry success
    running --> completed: close_browser_session()
    running --> timeout: expiry or inactivity
    running --> failed: error/failure

    completed --> [*]
    timeout --> [*]
    failed --> [*]
```

- Initial state is `created` upon session request.
- `occupy_browser_session()` moves the session to `running` when assigned to a runnable.
- Temporary failures cause `retry` state before returning to `running`.
- Sessions transition to terminal states: `completed`, `timeout`, or `failed`, after which they cannot be reused.
- Renewal and cleanup logic operate on sessions in non-final states.

**Sources:** [skyvern/forge/sdk/schemas/persistent_browser_sessions.py:11-29](), [skyvern/webeye/default_persistent_sessions_manager.py:90-178]()

---

## Browser Profile Management

### Purpose

Browser profiles maintain persistent authentication and browser storage state (cookies, localStorage, sessionStorage) independently of individual sessions. They facilitate reusing login states across multiple browser sessions.

---

### Managing Browser Profiles

- Profiles have unique IDs starting with `bp_`.
- Profiles can be created:
  - Blank (empty new profile)
  - From an existing persistent browser session (by exporting session state)
  - From workflow run archives
- Profiles carry metadata like browser type, proxy location, and custom names.
- Profiles can be marked as managed or unmanaged based on their origin and usage.

---

### Sessions and Profiles Integration

- When creating a browser session via the API, clients can specify `browser_profile_id` to load an existing profile [skyvern/schemas/browser_sessions.py:73-77]().
- If a profile is used, cookies, localStorage, and other session data from that profile are loaded at browser startup.
- The `generate_browser_profile` flag (default false) can be set to save the browser state at session teardown, producing a reusable profile [skyvern/schemas/browser_sessions.py:79-88]().

---

### Cookie and State Persistence

- On session release or shutdown, the system calls `persist_session_cookies` to save current browser cookies into the profile data for reuse [skyvern/webeye/default_persistent_sessions_manager.py:37-37]().

- If a session was initiated from a profile or generated a profile, its browser state is exported to storage at the end to preserve cookies and localStorage for the next session instantiating that profile.

---

### Browser Profile CRUD API

- API routes under `/browser_profiles` support creating, listing, updating, and deleting profiles, enforcing permissions and proxy pinning [skyvern/forge/sdk/routes/browser_profiles.py:70-188]().

**Sources:** [skyvern/schemas/browser_sessions.py:73-88](), [skyvern/webeye/default_persistent_sessions_manager.py:36-40](), [skyvern/forge/sdk/routes/browser_sessions.py:80-104](), [skyvern/forge/sdk/routes/browser_profiles.py:70-188]()

---

## Session Renewal and Cleanup

### Renewal Mechanism

To avoid session timeouts during active use, sessions can be renewed to extend their lifetimes.

- `renew_session` validates the session’s eligibility for renewal:
  - Must exist and not be completed
  - Must have started and have a `timeout_minutes` set
  - Status must be one of `created`, `retry`, or `running`
- If the remaining timeout is below a threshold (`settings.DEBUG_SESSION_TIMEOUT_THRESHOLD_MINUTES`), the session’s `timeout_minutes` is extended by adding a fixed amount (`settings.DEBUG_SESSION_TIMEOUT_MINUTES`).
- Renewal updates the database and logs a lifecycle event [skyvern/webeye/default_persistent_sessions_manager.py:90-125]().

---

### Cleanup of Stale Sessions

- The persistent sessions manager runs a periodic reaper to clean up sessions that are:
  - Idled beyond their timeout windows plus a grace period
  - Marked for closure (closed or explicitly requested)
  - Orphaned from crashed processes
- This ensures no stale sessions linger, freeing resources and updating session states accordingly [skyvern/webeye/persistent_sessions_manager.py:121-127]().

---

## Frontend UI: BrowserSessions

### Overview

The Skyvern React frontend includes a dedicated UI for managing persistent browser sessions.

---

### BrowserSessions.tsx

- Main component listing sessions in a paginated table [skyvern-frontend/src/routes/browserSessions/BrowserSessions.tsx:5-219]().
- Displays session ID, status (open or completed), occupation (busy running an agent/task), timeout, browser type, extensions, and creation/modification timestamps.
- Pagination controls to navigate session list pages.
- Button to open a drawer UI for creating new sessions.

---

### Session Creation Drawer

- Users can specify:
  - Proxy location (includes flexible granular geotargeting via `ProxySelector`) [skyvern-frontend/src/components/ProxySelector.tsx:8-42]().
  - Timeout duration bounded by configured min and max limits.
  - Browser type selection (Edge, Chrome, Stealth Chromium).
  - Extensions toggles (Ad Blocker, Captcha Solver).
- Supports immediate creation by calling the backend via `useCreateBrowserSessionMutation`.

---

### Interaction and UX Features

- Table rows allow clicking to navigate to detailed session pages.
- Activities such as creation show loading spinners on buttons.
- Sessions indicate whether they are open or occupied.
- Records include visual badges for quick state recognition.
- The interface respects backend API pagination and data formatting.

---

## API Implementation Detail

### Key API Endpoints

| Endpoint                      | Method | Description                                     | Code Reference                          |
|-------------------------------|--------|------------------------------------------------|---------------------------------------|
| `/browser_sessions`            | POST   | Create a persistent browser session            | `create_browser_session()` [lines 172-290]() |
| `/browser_sessions/{id}`       | GET    | Retrieve session info by ID                     | `get_browser_session()` [lines 179-250]()    |
| `/browser_sessions/{id}/close` | POST   | Close a persistent browser session             | `close_browser_session()` [lines 278-309]()   |
| `/browser_sessions/history`   | GET    | List all historical sessions for org           | `get_browser_sessions_all()` [lines 119-140]()       |

---

### Details from `create_browser_session`

- Accepts optional fields like `url`, `timeout`, `proxy_location`, `extensions`, `browser_type`, `browser_profile_id`, and flags for profile generation and whether live view is needed.
- Enforces timeout capping and logs warnings if exceeded maximums.
- Requests session creation via the `PERSISTENT_SESSIONS_MANAGER`, which initializes browser context and updates DB [skyvern/forge/sdk/routes/browser_sessions.py:170-290]().

---

### Response Model

- Uses `BrowserSessionResponse` [skyvern/webeye/schemas.py:24-114]() which enriches session metadata with artifact info:
  - Downloaded files
  - Session recordings/videos
  - Links to live views
- Provides consistent link formatting for management and monitoring.

---

### Proxy Pinning Support

- The system supports proxy sticky sessions via `proxy_session_id` for residential ISP proxies.
- The APIs and database handle normalization and validation of these fields to maintain proxy session stickiness transparently [skyvern/schemas/browser_sessions.py:35-61]() and [skyvern/forge/sdk/db/repositories/browser_sessions.py:42-47]().

---

## Summary

Persistent browser sessions in Skyvern enable advanced browser context reuse, supporting long-running automation workflows that maintain authentication and browsing state. The system comprises:

- A formal persistence protocol and default implementation managing in-memory browser state and DB records.
- Support for browser profiles to export and reuse session browser state (cookies, storage).
- Renewal and cleanup functionality to extend session lifetimes or reclaim resources.
- A comprehensive API surface exposing session lifecycle operations.
- A frontend UI for creating, managing, and monitoring browser sessions with rich metadata and live streaming.

This design facilitates fast, stateful browser automation scenarios for workflows and agents within the Skyvern platform.

---

# Appendix: Diagrams bridging concepts with code entities

### Mapping Persistent Browser Sessions Concepts to Code Entities

```mermaid
graph TB
    "PersistentBrowserSession"["PersistentBrowserSession (Pydantic Model)"] -->|used by| "BrowserSessionsRepository"["BrowserSessionsRepository (DB repo)"]
    "BrowserSessionsRepository" -->|called by| "DefaultPersistentSessionsManager"["DefaultPersistentSessionsManager (impl of PersistentSessionsManager)"]
    "DefaultPersistentSessionsManager" -->|manages| "BrowserSession"["BrowserSession (dataclass wraps BrowserState)"]
    "BrowserSession" -->|wraps| "BrowserState"["BrowserState (browser context wrapper)"]
    "DefaultPersistentSessionsManager" -->|loads/saves| "AgentDB"["AgentDB (database)"]
    "DefaultPersistentSessionsManager" -->|interacts| "RealBrowserManager"["RealBrowserManager (browser launcher)"]
    "BrowserSessions API"["API Routes\n(browser_sessions.py)"] -->|uses| "DefaultPersistentSessionsManager"
    "BrowserSessions API" -->|returns| "BrowserSessionResponse"["BrowserSessionResponse (response model)"]
    "BrowserSessionResponse" -->|fetches| "BaseStorage"["BaseStorage (artifact storage)"]
```

---

### Browser Profile Management Flow

```mermaid
graph LR
    "Browser Session Create Request" -->|includes browser_profile_id| "BrowserSessionsRepository.get_browser_profile"
    "BrowserSessionsRepository.get_browser_profile" -->|validate profile exists| "AgentDB"
    "DefaultPersistentSessionsManager.create_session" -->|loads profile data| "BrowserProfile"
    "BrowserProfile" -->|provides cookies, localStorage| "BrowserState"
    "Session End / Release" -->|calls persist_session_cookies| "BrowserProfile"
    "persist_session_cookies" -->|stores updated profile data| "AgentDB"
    "BrowserProfile" -->|used by| "BrowserSessionsRepository"
```

---

**Sources:**  
- [skyvern/webeye/persistent_sessions_manager.py:22-130](),  
- [skyvern/webeye/default_persistent_sessions_manager.py:35-150](),  
- [skyvern/forge/sdk/db/repositories/browser_sessions.py:58-200](),  
- [skyvern/webeye/schemas.py:24-114](),  
- [skyvern/forge/sdk/routes/browser_sessions.py:170-290](),  
- [skyvern/schemas/browser_sessions.py:15-85](),  
- [skyvern-frontend/src/routes/browserSessions/BrowserSessions.tsx:90-219]()

---

# Page: Artifact Collection and Storage

# Artifact Collection and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skyvern-frontend/src/routes/tasks/detail/ActionScreenshot.tsx](skyvern-frontend/src/routes/tasks/detail/ActionScreenshot.tsx)
- [skyvern-frontend/src/routes/tasks/detail/ScrollableActionList.tsx](skyvern-frontend/src/routes/tasks/detail/ScrollableActionList.tsx)
- [skyvern-frontend/src/routes/tasks/detail/TaskActions.tsx](skyvern-frontend/src/routes/tasks/detail/TaskActions.tsx)
- [skyvern-frontend/src/routes/workflows/types/workflowRunTypes.ts](skyvern-frontend/src/routes/workflows/types/workflowRunTypes.ts)
- [skyvern-frontend/src/routes/workflows/workflowRun/ActionCard.tsx](skyvern-frontend/src/routes/workflows/workflowRun/ActionCard.tsx)
- [skyvern-frontend/src/routes/workflows/workflowRun/BlockCard.tsx](skyvern-frontend/src/routes/workflows/workflowRun/BlockCard.tsx)
- [skyvern-frontend/src/routes/workflows/workflowRun/ObserverThoughtScreenshot.tsx](skyvern-frontend/src/routes/workflows/workflowRun/ObserverThoughtScreenshot.tsx)
- [skyvern-frontend/src/routes/workflows/workflowRun/ThoughtCard.tsx](skyvern-frontend/src/routes/workflows/workflowRun/ThoughtCard.tsx)
- [skyvern-frontend/src/routes/workflows/workflowRun/WorkflowPostRunParameters.tsx](skyvern-frontend/src/routes/workflows/workflowRun/WorkflowPostRunParameters.tsx)
- [skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunBlockScreenshot.tsx](skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunBlockScreenshot.tsx)
- [skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunOutput.tsx](skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunOutput.tsx)
- [skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunOverview.tsx](skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunOverview.tsx)
- [skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunTimeline.test.tsx](skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunTimeline.test.tsx)
- [skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunTimeline.tsx](skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunTimeline.tsx)
- [skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunTimelineBlockItem.tsx](skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunTimelineBlockItem.tsx)
- [skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunTimelineItemInfoSection.tsx](skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunTimelineItemInfoSection.tsx)
- [skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunTimelineUnexecutedBlockItem.tsx](skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunTimelineUnexecutedBlockItem.tsx)
- [skyvern-frontend/src/routes/workflows/workflowRun/blockDownloadedFiles.test.ts](skyvern-frontend/src/routes/workflows/workflowRun/blockDownloadedFiles.test.ts)
- [skyvern-frontend/src/routes/workflows/workflowRun/blockDownloadedFiles.ts](skyvern-frontend/src/routes/workflows/workflowRun/blockDownloadedFiles.ts)
- [skyvern-frontend/src/routes/workflows/workflowRun/blockScreenshot.test.ts](skyvern-frontend/src/routes/workflows/workflowRun/blockScreenshot.test.ts)
- [skyvern-frontend/src/routes/workflows/workflowRun/blockScreenshot.ts](skyvern-frontend/src/routes/workflows/workflowRun/blockScreenshot.ts)
- [skyvern-frontend/src/routes/workflows/workflowRun/workflowTimelineUtils.test.ts](skyvern-frontend/src/routes/workflows/workflowRun/workflowTimelineUtils.test.ts)
- [skyvern-frontend/src/routes/workflows/workflowRun/workflowTimelineUtils.ts](skyvern-frontend/src/routes/workflows/workflowRun/workflowTimelineUtils.ts)
- [skyvern/forge/sdk/artifact/manager.py](skyvern/forge/sdk/artifact/manager.py)
- [skyvern/forge/sdk/artifact/models.py](skyvern/forge/sdk/artifact/models.py)
- [skyvern/forge/sdk/artifact/storage/azure.py](skyvern/forge/sdk/artifact/storage/azure.py)
- [skyvern/forge/sdk/artifact/storage/base.py](skyvern/forge/sdk/artifact/storage/base.py)
- [skyvern/forge/sdk/artifact/storage/gcs.py](skyvern/forge/sdk/artifact/storage/gcs.py)
- [skyvern/forge/sdk/artifact/storage/local.py](skyvern/forge/sdk/artifact/storage/local.py)
- [skyvern/forge/sdk/artifact/storage/s3.py](skyvern/forge/sdk/artifact/storage/s3.py)
- [skyvern/forge/sdk/db/repositories/artifacts.py](skyvern/forge/sdk/db/repositories/artifacts.py)
- [skyvern/forge/sdk/db/repositories/otp.py](skyvern/forge/sdk/db/repositories/otp.py)
- [skyvern/webeye/video_utils.py](skyvern/webeye/video_utils.py)
- [tests/unit/forge/sdk/db/test_artifacts_repository.py](tests/unit/forge/sdk/db/test_artifacts_repository.py)
- [tests/unit/forge/sdk/db/test_otp_repository.py](tests/unit/forge/sdk/db/test_otp_repository.py)
- [tests/unit/test_agent_otp_routing.py](tests/unit/test_agent_otp_routing.py)
- [tests/unit/test_browser_session_download_artifacts.py](tests/unit/test_browser_session_download_artifacts.py)
- [tests/unit/test_browser_session_recording_artifacts.py](tests/unit/test_browser_session_recording_artifacts.py)
- [tests/unit/test_downloaded_files_artifact_urls.py](tests/unit/test_downloaded_files_artifact_urls.py)
- [tests/unit/test_resolve_otp_value.py](tests/unit/test_resolve_otp_value.py)
- [tests/unit/test_video_utils.py](tests/unit/test_video_utils.py)

</details>



This page details Skyvern's comprehensive artifact management system, which captures, processes, and stores data generated during browser automation. It covers artifact types, storage backends (S3, Azure, Local), the `ArtifactManager` lifecycle, and signed URL generation.

---

## Overview

Skyvern captures extensive artifacts during every browser automation run to enable debugging, auditing, and reproducibility. Artifacts are managed by the `ArtifactManager` and stored using a pluggable storage backend system.

**Artifact Types Managed**:  
The `ArtifactType` enum defines the supported data types spanning screenshots, recordings, HAR files, and LLM-related data. These include: [skyvern/forge/sdk/artifact/models.py:10-66]()

| Category      | Artifact Types                                                                                     | Description                                        |
| ------------- | ------------------------------------------------------------------------------------------------ | ------------------------------------------------ |
| **Media**     | `RECORDING`, `AUDIO`, `SCREENSHOT_LLM`, `SCREENSHOT_ACTION`, `SCREENSHOT_FINAL`, `SCREENSHOT_PRE_SUBMIT` | Videos and screenshots capturing browser state    |
| **Network**   | `HAR`, `TRACE`, `BROWSER_CONSOLE_LOG`                                                            | Network archives from browser activity and console logs |
| **Content**   | `HTML_SCRAPE`, `HTML_ACTION`, `HTML_PRE_SUBMIT`, `PDF`, `DOWNLOAD`                               | Raw page sources, downloaded files, PDFs          |
| **LLM Data**  | `LLM_PROMPT`, `LLM_REQUEST`, `LLM_RESPONSE`, `LLM_RESPONSE_PARSED`, `LLM_RESPONSE_RENDERED`       | Inputs and outputs related to LLM integration      |
| **Metadata**  | `VISIBLE_ELEMENTS_TREE`, `VISIBLE_ELEMENTS_ID_CSS_MAP`, `SKYVERN_LOG`, `SKYVERN_LOG_RAW`, `HASHED_HREF_MAP` | DOM trees, UI element maps, execution logs         |
| **Bundles**   | `STEP_ARCHIVE`, `TASK_ARCHIVE`                                                                    | ZIP archives bundling artifacts for a step or task |

Contains also deprecated types for backward compatibility or migration.  

**Sources**: [skyvern/forge/sdk/artifact/models.py:10-66](), [skyvern/forge/sdk/artifact/storage/base.py:119-151]()

---

## Storage Architecture

Skyvern implements a provider-based storage architecture. All storage backends inherit from the `BaseStorage` abstract class, which standardizes artifact URI construction, storage, retrieval, and global workflow retrieval.

### Storage Provider Interface

The abstract `BaseStorage` class defines core methods that each backend implements for artifact lifecycle management:

- `build_uri`: Constructs a URI or path for storing an artifact using metadata such as organization, step, and artifact type.
- `retrieve_global_workflows`: Retrieves globally available workflows from a storage location.
- `build_log_uri`, `build_thought_uri`, `build_task_v2_uri`, `build_workflow_run_block_uri`, `build_ai_suggestion_uri`, `build_script_file_uri`: Build URIs targeted at different artifact consumers and contexts.
- `store_artifact`: Uploads or writes artifact bytes to the underlying storage mechanism.

```mermaid
classDiagram
    class BaseStorage {
        <<abstract>>
        +build_uri(organization_id, artifact_id, step, artifact_type)
        +retrieve_global_workflows()
        +build_log_uri(organization_id, log_entity_type, log_entity_id, artifact_type)
        +build_thought_uri(organization_id, artifact_id, thought, artifact_type)
        +build_task_v2_uri(organization_id, artifact_id, task_v2, artifact_type)
        +build_workflow_run_block_uri(organization_id, artifact_id, workflow_run_block, artifact_type)
        +build_ai_suggestion_uri(organization_id, artifact_id, ai_suggestion, artifact_type)
        +build_script_file_uri(organization_id, script_id, script_version, file_path)
        +store_artifact(artifact, data)
    }
    class S3Storage {
        -async_client: AsyncAWSClient
        -bucket: str
        +store_artifact(artifact, data)
    }
    class AzureStorage {
        -async_client: RealAsyncAzureStorageClient
        +store_artifact(artifact, data)
    }
    class LocalStorage {
        -artifact_path: str
        +store_artifact(artifact, data)
    }
    BaseStorage <|-- S3Storage
    BaseStorage <|-- AzureStorage
    BaseStorage <|-- LocalStorage
```

**Sources**: [skyvern/forge/sdk/artifact/storage/base.py:154-232](), [skyvern/forge/sdk/artifact/storage/s3.py:66-90](), [skyvern/forge/sdk/artifact/storage/azure.py:50-80](), [skyvern/forge/sdk/artifact/storage/local.py:50-60]()

### Storage Backend Implementations

#### 1. S3 Storage (AWS)

- Communicates with AWS S3 asynchronously via `AsyncAWSClient`.
- Constructs artifact URIs with an internal versioning path.
- Compresses `HAR` files using `zstandard` (level 3) to reduce storage costs.
- Limits concurrent `head_object` calls during legacy listings using asyncio semaphore (cap=32).
- Supports building URIs for various artifact contexts including logs, thoughts, workflow runs, AI suggestions, and script files.
- Stores artifacts by uploading bytes; compresses HAR files only, while other types are stored raw.

**Example URI format**:  
`s3://{bucket}/v1/{env}/{organization_id}/{task_id}/{step_order_retry_stepid}/{timestamp}_{artifact_id}_{artifact_type}.{ext}`

**Sources**: [skyvern/forge/sdk/artifact/storage/s3.py:66-150](), [skyvern/forge/sdk/artifact/storage/s3.py:157-187](), [skyvern/forge/sdk/artifact/storage/s3.py:228-245]()

#### 2. Azure Storage

- Uses Azure Blob Storage via `RealAsyncAzureStorageClient` for asynchronous uploads.
- Builds similarly structured URIs in the `azure://` scheme including environment and organization scoping.
- Supports uploading with blob tiering (e.g., HOT tier), tagging, and SAS token generation for sharing.
- Applies file extension mapping consistent with `BaseStorage`.

**Sources**: [skyvern/forge/sdk/artifact/storage/azure.py:50-80](), [skyvern/forge/sdk/artifact/storage/azure.py:121-150]().

#### 3. Local Storage

- Stores artifacts on a configured local file system path (`ARTIFACT_STORAGE_PATH`).
- Generates file URIs with timezone-aware timestamps, replacing invalid Windows filename characters.
- Manages live Chromium profile file quirks by ignoring runtime transient files such as `SingletonLock`.
- Provides fallback for global workflow retrieval via a local text file.
- Implements safe file write with async file IO and directory creation.

**Sources**: [skyvern/forge/sdk/artifact/storage/local.py:50-140]()

---

## Artifact Manager Lifecycle

The central `ArtifactManager` coordinates artifact creation, batching, database persistence, and URI resolution. It manages artifacts' life cycle from ingestion through storage to consumption.

- Accessible globally as `app.ARTIFACT_MANAGER`.
- Supports batch artifact creation to efficiently group uploads.
- Uses `StepArchiveAccumulator` to buffer and bundle all artifacts generated during a single step.
- Flushes buffered data as a single ZIP archive artifact (`STEP_ARCHIVE`), improving storage efficiency and load performance.
- Maintains temporary entries of artifact bytes or files, mapping filenames in the bundle back to artifact IDs.
- Exposes async methods for storing individual artifacts and bulk operations.

```mermaid
sequenceDiagram
    participant Agent as Agent/Workflow
    participant AM as ArtifactManager
    participant DB as ArtifactModel (SQLAlchemy)
    participant Storage as StorageBackend (S3/Azure/Local)
    
    Agent->>AM: request artifact creation (data, type)
    AM->>AM: generate artifact_id
    AM->>Storage: build_uri(metadata)
    AM->>DB: insert ArtifactModel (status: pending)
    AM->>Storage: store_artifact(data, uri)
    Storage-->>AM: store success/failure
    AM->>DB: update ArtifactModel (status: stored, checksum, file_size)
    AM-->>Agent: returns Artifact instance
```

**Key Functions and Classes**:

- `StepArchiveAccumulator` aggregates all artifacts produced within a step and bundles them for a single atomic upload. [skyvern/forge/sdk/artifact/manager.py:182-289]().
- `_flush_step_archive` compresses step artifacts into ZIP and calls underlying storage for upload. [skyvern/forge/sdk/artifact/manager.py:348-408]()
- `_build_artifact_model` generates the `ArtifactModel` DB record for persistence. [skyvern/forge/sdk/artifact/manager.py:138-190]()
- `resolve_share_url` generates or fetches pre-signed/signed URLs for artifacts. [skyvern/forge/sdk/artifact/manager.py:456-488]()

**Sources**: [skyvern/forge/sdk/artifact/manager.py:70-80](), [skyvern/forge/sdk/artifact/manager.py:130-190](), [skyvern/forge/sdk/artifact/manager.py:182-290](), [skyvern/forge/sdk/artifact/manager.py:348-408](), [skyvern/forge/sdk/artifact/manager.py:455-488]()

---

## Signed URL Generation and Security

Secure artifact access in Skyvern is enforced through HMAC proxy signing or, alternatively, cloud storage provider pre-signed URLs.

### HMAC Signing

- When configured (`ARTIFACT_CONTENT_HMAC_KEYRING`), URLs are proxied through Skyvern backend.
- Signed URLs embed an HMAC signature, expiration timestamp, and artifact ID.
- Signing and verification functions implemented in `artifact/signing.py` (referenced in manager).
- Expiry is typically one hour (`ARTIFACT_URL_EXPIRY_SECONDS`).
- Protects sensitive artifacts (e.g., screenshots, recordings) with restricted TTLs and verification.
- The manager method `resolve_share_url` yields signed URLs forwarding access through Skyvern API.

### Provider Pre-signed URLs

- When disabled, artifact URLs are generated via cloud provider APIs.
- **S3 Pre-signed URLs** are retrieved asynchronously with `AsyncAWSClient.get_presigned_url`.
- **Azure SAS tokens** are generated by the Azure client.
- URLs include a TTL suitable to the organization's policy.

### URL Serving Logic

- Batch presigning with differentiation for sensitive artifact types enables efficient bulk URL retrieval.
- Signed URLs prevent unauthorized direct cloud storage access.
  
**Sources**: [skyvern/forge/sdk/artifact/manager.py:34-63](), [skyvern/forge/sdk/artifact/manager.py:455-488](), [skyvern/forge/sdk/artifact/signing.py:19-25](), [skyvern/forge/sdk/artifact/storage/s3.py:228-245](), [skyvern/forge/sdk/artifact/storage/azure.py:143-148]()

---

## Artifact Data Flow

This diagram bridges natural language concepts around artifact handling to the exact code entities:

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["User requests Task Artifacts (screenshots, HAR, prompts)"]
        Frontend["Frontend UI"]
        Storage["Storage Backend (S3/Azure/Local)"]
    end

    subgraph "Code Entity Space"
        ReactComp["TaskActions.tsx, WorkflowRunOutput.tsx"]
        APIClient["AxiosClient (frontend API client)"]
        APIServer["FastAPI artifact endpoints"]
        Manager["ArtifactManager (manager.py)"]
        Model["ArtifactModel (database model)"]
        StorageBase["BaseStorage (base.py)"]
        S3Impl["S3Storage (storage/s3.py)"]
        AzureImpl["AzureStorage (storage/azure.py)"]
        LocalImpl["LocalStorage (storage/local.py)"]
    end

    UserReq --> Frontend
    Frontend --> APIClient
    APIClient --> APIServer
    APIServer --> Manager
    Manager --> Model
    Manager --> StorageBase
    StorageBase --> S3Impl
    StorageBase --> AzureImpl
    StorageBase --> LocalImpl
    S3Impl --> AWS["AWS S3"]
    AzureImpl --> Blob["Azure Blob Storage"]
    LocalImpl --> LocalFS["Local Filesystem"]
```

**Sources**:  
[skyvern-frontend/src/routes/tasks/detail/TaskActions.tsx:90-130](),  
[skyvern-frontend/src/routes/workflows/workflowRun/WorkflowRunOutput.tsx:59-140](),  
[skyvern/forge/sdk/artifact/manager.py:34-80](), [skyvern/forge/sdk/artifact/manager.py:455-488](),  
[skyvern/forge/sdk/artifact/storage/s3.py:66-160](), [skyvern/forge/sdk/artifact/storage/azure.py:50-80](), [skyvern/forge/sdk/artifact/storage/local.py:50-140]()

---

## File Handling and Validation

Skyvern applies rigor in download interception and URI validation to ensure artifacts are properly identified and securely accessible.

### Filename and Suffix Extraction

The system extracts filenames from HTTP headers or URL components to assign appropriate names and extensions for saved downloads:

1. Extract the filename and suffix from HTTP `Content-Disposition` headers.
2. Use URL query parameters if available (`?download=filename.ext`).
3. Fallback to URL path basename.
4. If suffix missing, the system can guess extension from MIME type.

This guarantees the artifact stores and serves with meaningful file names, especially important for audit and debugging.

### Security Validation of Download URLs

The system enforces tight validation of artifact storage URIs:

- Supports schemes: `http`, `https`, `s3`, `azure`.
- `file://` URLs allowed only in local development mode and must reside under a configured downloads directory.
- Storage URIs are verified against organization-scoped prefixes to prevent unauthorized access.
- Calls storage layer assertions to confirm bucket/container ownership.
  
**Sources**: [skyvern/forge/sdk/api/files.py:40-153]()

---

# Summary

Skyvern’s artifact collection and storage system is a robust, extensible architecture designed to capture all relevant runtime data generated during autonomous browser workflows. It uses heterogeneous artifact types spanning media, network data, LLM prompts/responses, and metadata.

The system supports pluggable storage backends with implementations for AWS S3, Azure Blob, and local filesystem. The `ArtifactManager` orchestrates database persistence, aggregation, signing, and URL resolution to provide secure, performant access to artifacts for both backend processes and frontend UI.

Together, these components enable ongoing observability, auditability, and reproducibility for AI-augmented browser automation tasks.

---

**References to core files:**  
- `skyvern/forge/sdk/artifact/models.py`  
- `skyvern/forge/sdk/artifact/manager.py`  
- `skyvern/forge/sdk/artifact/storage/base.py`  
- `skyvern/forge/sdk/artifact/storage/s3.py`  
- `skyvern/forge/sdk/artifact/storage/azure.py`  
- `skyvern/forge/sdk/artifact/storage/local.py`  
- `skyvern/forge/sdk/artifact/signing.py`  
- `skyvern/forge/sdk/api/files.py`  

**Sources**:  
[skyvern/forge/sdk/artifact/models.py:10-66](),  
[skyvern/forge/sdk/artifact/manager.py:1-490](),  
[skyvern/forge/sdk/artifact/storage/base.py:1-230](),  
[skyvern/forge/sdk/artifact/storage/s3.py:1-180](),  
[skyvern/forge/sdk/artifact/storage/azure.py:1-160](),  
[skyvern/forge/sdk/artifact/storage/local.py:1-140](),  
[skyvern/forge/sdk/api/files.py:40-153]()

---

# Page: TaskV2 and Dynamic Workflow Generation

# TaskV2 and Dynamic Workflow Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [site_fixtures/code_host/README.md](site_fixtures/code_host/README.md)
- [site_fixtures/code_host/index.html](site_fixtures/code_host/index.html)
- [skyvern-frontend/src/routes/runs/runViewTabBasePath.test.ts](skyvern-frontend/src/routes/runs/runViewTabBasePath.test.ts)
- [skyvern-frontend/src/routes/runs/runViewTabBasePath.ts](skyvern-frontend/src/routes/runs/runViewTabBasePath.ts)
- [skyvern-frontend/src/routes/runs/runViewTabsNavigation.test.tsx](skyvern-frontend/src/routes/runs/runViewTabsNavigation.test.tsx)
- [skyvern/forge/prompts/skyvern/extract-action-dynamic.j2](skyvern/forge/prompts/skyvern/extract-action-dynamic.j2)
- [skyvern/forge/prompts/skyvern/task_v2.j2](skyvern/forge/prompts/skyvern/task_v2.j2)
- [skyvern/forge/prompts/skyvern/task_v2_check_completion.j2](skyvern/forge/prompts/skyvern/task_v2_check_completion.j2)
- [skyvern/forge/prompts/skyvern/task_v2_summary.j2](skyvern/forge/prompts/skyvern/task_v2_summary.j2)
- [skyvern/forge/sdk/copilot/reached_download_target.py](skyvern/forge/sdk/copilot/reached_download_target.py)
- [skyvern/forge/sdk/db/id.py](skyvern/forge/sdk/db/id.py)
- [skyvern/forge/sdk/db/models.py](skyvern/forge/sdk/db/models.py)
- [skyvern/forge/sdk/db/utils.py](skyvern/forge/sdk/db/utils.py)
- [skyvern/forge/sdk/encrypt/bootstrap.py](skyvern/forge/sdk/encrypt/bootstrap.py)
- [skyvern/forge/sdk/executor/async_executor.py](skyvern/forge/sdk/executor/async_executor.py)
- [skyvern/forge/sdk/routes/agent_protocol.py](skyvern/forge/sdk/routes/agent_protocol.py)
- [skyvern/forge/sdk/schemas/task_v2.py](skyvern/forge/sdk/schemas/task_v2.py)
- [skyvern/forge/sdk/schemas/tasks.py](skyvern/forge/sdk/schemas/tasks.py)
- [skyvern/forge/sdk/workflow/context_manager.py](skyvern/forge/sdk/workflow/context_manager.py)
- [skyvern/forge/sdk/workflow/models/block.py](skyvern/forge/sdk/workflow/models/block.py)
- [skyvern/forge/sdk/workflow/models/parameter.py](skyvern/forge/sdk/workflow/models/parameter.py)
- [skyvern/forge/sdk/workflow/models/workflow.py](skyvern/forge/sdk/workflow/models/workflow.py)
- [skyvern/forge/sdk/workflow/service.py](skyvern/forge/sdk/workflow/service.py)
- [skyvern/forge/taskv3/engine.py](skyvern/forge/taskv3/engine.py)
- [skyvern/forge/taskv3/loop.py](skyvern/forge/taskv3/loop.py)
- [skyvern/forge/taskv3/tools.py](skyvern/forge/taskv3/tools.py)
- [skyvern/schemas/runs.py](skyvern/schemas/runs.py)
- [skyvern/services/block_service.py](skyvern/services/block_service.py)
- [skyvern/services/run_service.py](skyvern/services/run_service.py)
- [skyvern/services/task_v1_service.py](skyvern/services/task_v1_service.py)
- [skyvern/services/task_v2_service.py](skyvern/services/task_v2_service.py)
- [skyvern/services/workflow_service.py](skyvern/services/workflow_service.py)
- [skyvern/utils/prompt_truncation.py](skyvern/utils/prompt_truncation.py)
- [tests/unit/browser_extension/test_broker_server.py](tests/unit/browser_extension/test_broker_server.py)
- [tests/unit/fixtures/copilot/sky_14419_code_host_collapsed_2fa_structured.json](tests/unit/fixtures/copilot/sky_14419_code_host_collapsed_2fa_structured.json)
- [tests/unit/test_aes_fallback_decrypt.py](tests/unit/test_aes_fallback_decrypt.py)
- [tests/unit/test_copilot_code_artifact_metadata_violations.py](tests/unit/test_copilot_code_artifact_metadata_violations.py)
- [tests/unit/test_extract_action_dialog_messages_render.py](tests/unit/test_extract_action_dialog_messages_render.py)
- [tests/unit/test_extract_action_open_tabs_context.py](tests/unit/test_extract_action_open_tabs_context.py)
- [tests/unit/test_extract_actions_ceiling.py](tests/unit/test_extract_actions_ceiling.py)
- [tests/unit/test_prompt_truncation.py](tests/unit/test_prompt_truncation.py)
- [tests/unit/test_task_v2_failure_deliverable.py](tests/unit/test_task_v2_failure_deliverable.py)
- [tests/unit/test_task_v2_navigate_extracted_data.py](tests/unit/test_task_v2_navigate_extracted_data.py)
- [tests/unit/test_task_v2_summary_envelope.py](tests/unit/test_task_v2_summary_envelope.py)
- [tests/unit/test_taskv3_loop.py](tests/unit/test_taskv3_loop.py)
- [tests/unit/test_taskv3_tools.py](tests/unit/test_taskv3_tools.py)

</details>



## Overview

TaskV2, internally known as **Cruise**, is Skyvern's advanced AI-powered system for dynamically generating and executing browser automation workflows from natural language user goals. This system represents a significant evolution from TaskV1, which relied on predefined workflows, by enabling LLM-driven generation of workflow blocks and iterative planning based on real-time browser feedback.

### Core Capabilities

| Capability                 | Description                                                                                      |
|----------------------------|------------------------------------------------------------------------------------------------|
| **Natural Language Input**  | Accepts complex, plain-text user goals such as "Book a flight from SF to NYC" [skyvern/forge/sdk/schemas/task_v2.py:31-85]() |
| **Dynamic Workflow Construction** | LLM generates diverse workflow blocks: `TaskBlock`, `ExtractionBlock`, `NavigationBlock`, `ForLoopBlock` dynamically during execution [skyvern/services/task_v2_service.py:34-41]() |
| **Iterative Planning**      | Continuously observes browser state, plans steps, executes them, then re-evaluates progress [skyvern/services/task_v2_service.py:448-669]() |
| **Adaptive Execution**       | Adjusts plans dynamically based on page changes, errors, or unexpected UI scenarios [skyvern/services/task_v2_service.py:79-80]() |
| **Thought Tracking**        | Records AI-generated reasons or intermediate thoughts during planning and execution for transparency and debugging [skyvern/forge/sdk/schemas/task_v2.py:87-131]() |

### High-Level Workflow

1. User submits a natural language task goal (e.g., "Extract pricing for top 10 products").
2. LLM generates initial metadata including starting URL and workflow title using the `task_v2_generate_metadata` prompt [skyvern/services/task_v2_service.py:260-353]().
3. System enters an iterative loop:
   - Scrape current browser page state.
   - LLM plans next workflow blocks using `task_v2_generate-plan`.
   - System converts LLM plan into concrete workflow blocks and executes them.
   - Verifies goal completion using a user goal check thought.
4. Iterations continue until the goal is achieved or a maximum iteration limit is reached (default 50) [skyvern/services/task_v2_service.py:78-80]().

Sources: [skyvern/services/task_v2_service.py:62-80](), [skyvern/forge/sdk/schemas/task_v2.py:29-85]()

---

## TaskV2 Data Model

### Core TaskV2 Schema

The AI-driven TaskV2 is modeled via the database class `TaskV2Model` and the Pydantic schema `TaskV2`, acting as a controller over a dynamic `Workflow` and its `WorkflowRun`. It manages the evolving state, plans, and execution results.

| Field               | Type                  | Description                                                     |
|---------------------|-----------------------|-----------------------------------------------------------------|
| `observer_cruise_id` | `str`                 | Unique identifier for the task. Aliased as `task_id` in APIs [skyvern/forge/sdk/db/models.py:690-730]() |
| `status`            | `TaskV2Status`         | Current execution status (e.g., `running`, `completed`) [skyvern/forge/sdk/schemas/task_v2.py:12-25]() |
| `organization_id`   | `str`                  | The owning organization identifier [skyvern/forge/sdk/db/models.py:690-730]() |
| `workflow_run_id`   | `str`                  | Current workflow run executing dynamic blocks from the plan [skyvern/forge/sdk/db/models.py:690-730]() |
| `workflow_id`       | `str`                  | Workflow definition ID generated/updated dynamically [skyvern/forge/sdk/db/models.py:690-730]() |
| `prompt`            | `str`                  | User-supplied natural language goal prompt [skyvern/forge/sdk/db/models.py:690-730]() |
| `url`               | `str`                  | Generated or starting URL for the task [skyvern/forge/sdk/db/models.py:690-730]() |
| `output`            | `JSON`                 | Final extracted or computed result [skyvern/forge/sdk/db/models.py:690-730]() |

Sources: [skyvern/forge/sdk/schemas/task_v2.py:28-85](), [skyvern/forge/sdk/db/models.py:690-730]()

### Thought System

TaskV2 employs a structured **Thought** system that transparently tracks the internal reasoning of the AI during execution, implemented through `Thought` objects stored in the `observer_thoughts` database table.

| ThoughtType     | Description                                                                                      |
|-----------------|-------------------------------------------------------------------------------------------------|
| `plan`          | AI-generated plan blocks for next execution steps based on current browser state [skyvern/forge/sdk/schemas/task_v2.py:116]() |
| `metadata`      | AI-generated metadata: title and URL inferred from user prompt [skyvern/forge/sdk/schemas/task_v2.py:115]() |
| `user_goal_check` | Periodic AI assessment if the user’s goal is complete, influencing termination [skyvern/forge/sdk/schemas/task_v2.py:117]() |
| `failure_describe` | When a task fails or terminates, AI summarizes failure reasons for diagnostics [skyvern/forge/sdk/schemas/task_v2.py:119]() |

Sources: [skyvern/forge/sdk/schemas/task_v2.py:87-131](), [skyvern/forge/sdk/db/models.py:732-760]()

---

## TaskV2 Architecture and Code Entities

This diagram bridges from Skyvern's natural language based AI-driven concepts around TaskV2 to the exact code modules and entities interacting in the implementation:

```mermaid
graph TB
    subgraph "Natural Language Space"
        Goal["User Goal Prompt"]
        Planning["AI Plan Generation (Thoughts)"]
        Reasoning["AI Thought Records (Feedback)"]
    end
    
    subgraph "Code Entity Space"
        API["skyvern/forge/sdk/routes/agent_protocol.py<br/>(TaskV2 route handler)"]
        Svc["skyvern/services/task_v2_service.py<br/>TaskV2Service"]
        Model["skyvern/forge/sdk/db/models.py<br/>TaskV2Model & ThoughtModel"]
        Prompt["skyvern/forge/prompts/skyvern/task_v2_generate-plan.j2<br/>task_v2_generate_metadata.j2"]
    end
    
    Goal --> API
    API --> Svc
    Svc --> Model
    Svc --> Prompt
    Planning --> Prompt
    Prompt --> Svc
    Reasoning --> Model
```

Sources:  
- [skyvern/forge/sdk/routes/agent_protocol.py:207-300]()  
- [skyvern/services/task_v2_service.py:149-258]()  
- [skyvern/forge/sdk/db/models.py:690-760]()  

---

## TaskV2 Execution Flow

TaskV2 operates in a multi-phase execution lifecycle enabling LLM-driven dynamic behavior with continuous feedback from browser state.

```mermaid
sequenceDiagram
    participant User
    participant API as "agent_protocol.py (TaskV2 entry)"
    participant TaskV2Svc as "task_v2_service.py"
    participant WorkflowSvc as "workflow_service.py"
    participant LLM as "LLM_API_HANDLER"
    participant DB as "AgentDB"
    
    User->>API: Submit TaskRunRequest with engine=task_v2
    API->>TaskV2Svc: initialize_task_v2()
    
    Note over TaskV2Svc: Phase 1: Initialization
    TaskV2Svc->>DB: Create TaskV2Model with status='created'
    TaskV2Svc->>WorkflowSvc: Create empty workflow and workflow run placeholders
    
    Note over TaskV2Svc: Phase 2: Metadata Generation with LLM
    TaskV2Svc->>LLM: Generate initial metadata: starting URL, workflow title
    LLM-->>TaskV2Svc: {url, title}
    TaskV2Svc->>DB: Update TaskV2 and Workflow with metadata
    
    Note over TaskV2Svc: Phase 3: Iterative Plan-Execute Loop (up to max iterations)
    loop until goal achieved or max iteration count reached
        TaskV2Svc->>WorkflowSvc: scrape current browser page state
        TaskV2Svc->>LLM: task_v2_generate-plan prompt with page snapshot
        LLM-->>TaskV2Svc: Next JSON plan of workflow blocks
        
        TaskV2Svc->>TaskV2Svc: Convert JSON plan to block objects
        TaskV2Svc->>WorkflowSvc: Execute newly generated workflow blocks
        
        TaskV2Svc->>LLM: user_goal_check thought to confirm completion
        LLM-->>TaskV2Svc: goal achieved: true/false
    end
    
    TaskV2Svc-->>API: Return final TaskV2 execution status and results
```

Sources: [skyvern/services/task_v2_service.py:355-411](), [skyvern/services/task_v2_service.py:448-669](), [skyvern/forge/sdk/routes/agent_protocol.py:237-300]()

### Phase 1: Initialization

- `initialize_task_v2()` creates the TaskV2 database record and empty workflow placeholders.
- Links the evolving TaskV2 object to a newly created `Workflow` and `WorkflowRun`.
- Marks status initially as `created` [skyvern/services/task_v2_service.py:149-258]().

### Phase 2: Metadata Generation

- `initialize_task_v2_metadata()` calls the LLM with the `task_v2_generate_metadata` prompt.
- LLM infers a starting URL and a meaningful workflow title from the user’s goal.
- Updates the TaskV2 and Workflow records accordingly [skyvern/services/task_v2_service.py:260-353]().

### Phase 3: Iterative Planning Loop

- Core method `_run_plan_loop()` performs repeated cycles of:
  - Scraping the current browser page state (`scrape_website()`).
  - Calling the LLM with the `task_v2_generate-plan` prompt to generate next plan blocks in JSON format [skyvern/services/task_v2_service.py:671-877]().
  - Converting these JSON plans to concrete block objects (`TaskBlock`, `ExtractionBlock`, etc.) [skyvern/services/task_v2_service.py:1003-1123]().
  - Saving the blocks dynamically to the workflow definition.
  - Executing workflow blocks using the standard `WorkflowService`.
  - Checking task completion by issuing a `user_goal_check` thought.
- Loop continues until the user goal is achieved or maximum iterations (default 50) is hit to prevent runaway execution.

Sources:  
- [skyvern/services/task_v2_service.py:448-877]()  
- [skyvern/services/task_v2_service.py:1003-1123]()

---

## Deep Thinking and Planning Iterations

### LLM Deep Thinking Loop

TaskV2’s power stems from repeated LLM-driven reasoning and dynamic plan generation:

- The LLM not only generates actions but also reasons about the current page state and the user’s goals.
- Reasoning outputs ("Thoughts") are captured and stored to enable traceability and debugging.
- The system includes sophisticated prompt engineering and external context injection to provide detailed page state information to the LLM.

### Iteration Limit

To avoid infinite loops and manage cost:

- TaskV2 enforces a **maximum iteration count** (default 50) for the planning-execution cycle.
- After reaching the limit, the task terminates gracefully with failure diagnostics [skyvern/services/task_v2_service.py:78-80]().

### Shadow Workflow Pattern

- Although users see a single TaskV2 entity, the system continuously constructs a **shadow standard workflow** behind the scenes.
- This dynamic workflow can be serialized, executed deterministically, cached, and reused.
- The shadow pattern facilitates:
  - Debugging via detailed workflow execution logs.
  - Exporting TaskV2-generated flows into deterministic Python scripts.
  - Upgrading TaskV2 workflows to persistent "normal" workflows.

### Failure Reason Summarization

- On task failure or timeout, TaskV2 uses LLM-based summarization to analyze browser and execution state.
- This generates human-readable failure reasons categorizing error causes such as navigation failures or unmet goals.
- Enables actionable feedback for operators or further automation [skyvern/services/task_v2_service.py:100-155]().

Sources:  
- [skyvern/services/task_v2_service.py:78-155]()  
- [skyvern/forge/sdk/db/models.py:716-722]()

---

# Summary

TaskV2 (Cruise) is Skyvern’s cutting-edge autonomous AI-driven browser automation framework enabling natural language prompts to generate flexible and adaptive workflows dynamically. It combines LLM-driven iterative planning, execution with real-time feedback, and transparent AI reasoning capture to streamline complex task fulfillment. The shadow workflow pattern provides strong engine integration and extensibility by generating and running a traditional workflow behind the scenes.

---

# Diagrams Recap

### 1. Natural Language to Code Entities Mapping in TaskV2

```mermaid
graph TB
    subgraph "Natural Language Space"
        Goal["User Goal Prompt"]
        Planning["AI Plan Generation (Thoughts)"]
        Reasoning["AI Thought Records (Feedback)"]
    end
    
    subgraph "Code Entity Space"
        API["agent_protocol.py<br/>(TaskV2 route handler)"]
        Svc["task_v2_service.py<br/>TaskV2Service"]
        Model["models.py<br/>TaskV2Model & ThoughtModel"]
        Prompt["task_v2_generate-plan.j2<br/>task_v2_generate_metadata.j2"]
    end
    
    Goal --> API
    API --> Svc
    Svc --> Model
    Svc --> Prompt
    Planning --> Prompt
    Prompt --> Svc
    Reasoning --> Model
```

### 2. TaskV2 Multi-Phase Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant API as "agent_protocol.py (TaskV2 entry)"
    participant TaskV2Svc as "task_v2_service.py"
    participant WorkflowSvc as "workflow_service.py"
    participant LLM as "LLM_API_HANDLER"
    participant DB as "AgentDB"
    
    User->>API: Submit TaskRunRequest with engine=task_v2
    API->>TaskV2Svc: initialize_task_v2()
    
    Note over TaskV2Svc: Phase 1: Initialization
    TaskV2Svc->>DB: Create TaskV2Model with status='created'
    TaskV2Svc->>WorkflowSvc: Create empty workflow and workflow run placeholders
    
    Note over TaskV2Svc: Phase 2: Metadata Generation with LLM
    TaskV2Svc->>LLM: Generate initial metadata: starting URL, workflow title
    LLM-->>TaskV2Svc: {url, title}
    TaskV2Svc->>DB: Update TaskV2 and Workflow with metadata
    
    Note over TaskV2Svc: Phase 3: Iterative Plan-Execute Loop (up to max iterations)
    loop until goal achieved or max iteration count reached
        TaskV2Svc->>WorkflowSvc: scrape current browser page state
        TaskV2Svc->>LLM: task_v2_generate-plan prompt with page snapshot
        LLM-->>TaskV2Svc: Next JSON plan of workflow blocks
        
        TaskV2Svc->>TaskV2Svc: Convert JSON plan to block objects
        TaskV2Svc->>WorkflowSvc: Execute newly generated workflow blocks
        
        TaskV2Svc->>LLM: user_goal_check thought to confirm completion
        LLM-->>TaskV2Svc: goal achieved: true/false
    end
    
    TaskV2Svc-->>API: Return final TaskV2 execution status and results
```

---

# References

- [skyvern/services/task_v2_service.py:10-155, 260-353, 448-877, 1003-1123]()  
- [skyvern/forge/sdk/schemas/task_v2.py:28-131]()  
- [skyvern/forge/sdk/routes/agent_protocol.py:207-300]()  
- [skyvern/forge/sdk/db/models.py:690-760]()  

This concludes the detailed technical explanation of the TaskV2 system and its dynamic workflow generation capabilities in Skyvern.

---

# Page: Multi-Field TOTP and Credential Management

# Multi-Field TOTP and Credential Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [alembic/versions/2025_10_14_0819-774e10939484_add_magic_link_type_otp.py](alembic/versions/2025_10_14_0819-774e10939484_add_magic_link_type_otp.py)
- [alembic/versions/2026_08_06_2232-ec34d7f81ad4_add_browser_runtime_to_workflow_runs.py](alembic/versions/2026_08_06_2232-ec34d7f81ad4_add_browser_runtime_to_workflow_runs.py)
- [skyvern-frontend/src/components/DropdownWithOptions.tsx](skyvern-frontend/src/components/DropdownWithOptions.tsx)
- [skyvern-frontend/src/components/icons/KeyIcon.tsx](skyvern-frontend/src/components/icons/KeyIcon.tsx)
- [skyvern-frontend/src/routes/credentials/CredentialItem.tsx](skyvern-frontend/src/routes/credentials/CredentialItem.tsx)
- [skyvern-frontend/src/routes/credentials/CredentialsList.tsx](skyvern-frontend/src/routes/credentials/CredentialsList.tsx)
- [skyvern-frontend/src/routes/credentials/CredentialsModal.test.tsx](skyvern-frontend/src/routes/credentials/CredentialsModal.test.tsx)
- [skyvern-frontend/src/routes/credentials/CredentialsModal.tsx](skyvern-frontend/src/routes/credentials/CredentialsModal.tsx)
- [skyvern-frontend/src/routes/credentials/CredentialsPage.tsx](skyvern-frontend/src/routes/credentials/CredentialsPage.tsx)
- [skyvern-frontend/src/routes/credentials/CreditCardCredentialContent.tsx](skyvern-frontend/src/routes/credentials/CreditCardCredentialContent.tsx)
- [skyvern-frontend/src/routes/credentials/DeleteCredentialButton.tsx](skyvern-frontend/src/routes/credentials/DeleteCredentialButton.tsx)
- [skyvern-frontend/src/routes/credentials/PasswordCredentialContent.tsx](skyvern-frontend/src/routes/credentials/PasswordCredentialContent.tsx)
- [skyvern-frontend/src/routes/credentials/SecretCredentialContent.tsx](skyvern-frontend/src/routes/credentials/SecretCredentialContent.tsx)
- [skyvern-frontend/src/routes/credentials/useBackgroundCredentialTest.ts](skyvern-frontend/src/routes/credentials/useBackgroundCredentialTest.ts)
- [skyvern-frontend/src/routes/credentials/useCredentialModalState.ts](skyvern-frontend/src/routes/credentials/useCredentialModalState.ts)
- [skyvern-frontend/src/routes/workflows/components/CredentialParameterSourceSelector.tsx](skyvern-frontend/src/routes/workflows/components/CredentialParameterSourceSelector.tsx)
- [skyvern-frontend/src/routes/workflows/components/CredentialSelector.tsx](skyvern-frontend/src/routes/workflows/components/CredentialSelector.tsx)
- [skyvern-frontend/src/routes/workflows/editor/nodes/LoginNode/LoginBlockCredentialSelector.tsx](skyvern-frontend/src/routes/workflows/editor/nodes/LoginNode/LoginBlockCredentialSelector.tsx)
- [skyvern-frontend/src/routes/workflows/editor/nodes/TaskNode/ParametersMultiSelect.tsx](skyvern-frontend/src/routes/workflows/editor/nodes/TaskNode/ParametersMultiSelect.tsx)
- [skyvern-frontend/src/routes/workflows/hooks/useCredentialsQuery.ts](skyvern-frontend/src/routes/workflows/hooks/useCredentialsQuery.ts)
- [skyvern-frontend/src/store/useCredentialTestStore.ts](skyvern-frontend/src/store/useCredentialTestStore.ts)
- [skyvern/forge/prompts/skyvern/parse-otp-login.j2](skyvern/forge/prompts/skyvern/parse-otp-login.j2)
- [skyvern/forge/sdk/api/aws.py](skyvern/forge/sdk/api/aws.py)
- [skyvern/forge/sdk/api/azure.py](skyvern/forge/sdk/api/azure.py)
- [skyvern/forge/sdk/copilot/model_resolver.py](skyvern/forge/sdk/copilot/model_resolver.py)
- [skyvern/forge/sdk/db/repositories/credentials.py](skyvern/forge/sdk/db/repositories/credentials.py)
- [skyvern/forge/sdk/routes/credentials.py](skyvern/forge/sdk/routes/credentials.py)
- [skyvern/forge/sdk/schemas/credentials.py](skyvern/forge/sdk/schemas/credentials.py)
- [skyvern/forge/sdk/schemas/totp_codes.py](skyvern/forge/sdk/schemas/totp_codes.py)
- [skyvern/forge/sdk/services/bitwarden.py](skyvern/forge/sdk/services/bitwarden.py)
- [skyvern/forge/sdk/services/credential/azure_credential_vault_service.py](skyvern/forge/sdk/services/credential/azure_credential_vault_service.py)
- [skyvern/forge/sdk/services/credential/bitwarden_credential_service.py](skyvern/forge/sdk/services/credential/bitwarden_credential_service.py)
- [skyvern/forge/sdk/services/credential/credential_vault_service.py](skyvern/forge/sdk/services/credential/credential_vault_service.py)
- [skyvern/forge/sdk/services/credential/custom_credential_vault_service.py](skyvern/forge/sdk/services/credential/custom_credential_vault_service.py)
- [skyvern/forge/sdk/services/credential/gcp_credential_vault_service.py](skyvern/forge/sdk/services/credential/gcp_credential_vault_service.py)
- [skyvern/forge/sdk/services/credential/skyvern_credential_vault_service.py](skyvern/forge/sdk/services/credential/skyvern_credential_vault_service.py)
- [skyvern/forge/sdk/services/google_gmail_service.py](skyvern/forge/sdk/services/google_gmail_service.py)
- [skyvern/services/email/gmail_client.py](skyvern/services/email/gmail_client.py)
- [skyvern/services/email/outlook.py](skyvern/services/email/outlook.py)
- [skyvern/services/otp_email.py](skyvern/services/otp_email.py)
- [skyvern/services/otp_service.py](skyvern/services/otp_service.py)
- [skyvern/webeye/skycdp/facade/locator.py](skyvern/webeye/skycdp/facade/locator.py)
- [tests/unit/google/test_otp_service_gmail.py](tests/unit/google/test_otp_service_gmail.py)
- [tests/unit/microsoft/test_otp_service_outlook.py](tests/unit/microsoft/test_otp_service_outlook.py)
- [tests/unit/test_action_to_stmt_totp.py](tests/unit/test_action_to_stmt_totp.py)
- [tests/unit/test_aws_client_ttl.py](tests/unit/test_aws_client_ttl.py)
- [tests/unit/test_bitwarden_login.py](tests/unit/test_bitwarden_login.py)
- [tests/unit/test_bitwarden_null_credentials.py](tests/unit/test_bitwarden_null_credentials.py)
- [tests/unit/test_copilot_model_resolver.py](tests/unit/test_copilot_model_resolver.py)
- [tests/unit/test_credential_update_params.py](tests/unit/test_credential_update_params.py)
- [tests/unit/test_credentials_totp_route_logging.py](tests/unit/test_credentials_totp_route_logging.py)
- [tests/unit/test_email_service.py](tests/unit/test_email_service.py)
- [tests/unit/test_exception_messages.py](tests/unit/test_exception_messages.py)
- [tests/unit/test_get_credentials_query_defaults.py](tests/unit/test_get_credentials_query_defaults.py)
- [tests/unit/test_otp_service.py](tests/unit/test_otp_service.py)
- [tests/unit/test_skyvern_credential_vault_service.py](tests/unit/test_skyvern_credential_vault_service.py)
- [tests/unit/test_workflow_onepassword_errors.py](tests/unit/test_workflow_onepassword_errors.py)
- [tests/unit/workflow/test_bitwarden_email_auth_fallback.py](tests/unit/workflow/test_bitwarden_email_auth_fallback.py)

</details>



## Purpose and Scope

This document details Skyvern's system for managing Time-based One-Time Password (TOTP) handling, including multi-field TOTP input detection, extraction from emails and SMS, and integration with various credential providers. The scope includes:

- Handling multi-field TOTP input sequences on websites.
- Secure credential vault architecture with integration for Bitwarden, 1Password, Azure Vault, and custom stores.
- Runtime TOTP code generation and retrieval via email, SMS, or authenticator apps.
- Frontend credential management UI and workflows for testing credentials and creating persistent browser profiles.

---

## Credential Vault Architecture

Skyvern implements a secure vault architecture that strictly enforces **no raw secret exposure** via API responses. Decryption occurs only at execution time inside the trusted automation agents.

### Security Invariant: No Raw Credential Data in API Responses

Credential endpoints do *not* expose sensitive fields such as passwords, TOTP secrets, full credit card numbers, CVVs, or secret values. Only non-sensitive metadata is returned. Examples:

| Credential Type     | Allowed Response Fields                    |
|--------------------|-------------------------------------------|
| Password           | `username`, `totp_type`, `totp_identifier` |
| Credit Card        | `last_four`, `brand`                       |
| Secret             | `secret_label`                            |

This invariant is enforced by the Pydantic response models and the `_convert_to_response()` function in the credential API routes [skyvern/forge/sdk/routes/credentials.py:3-26](), [skyvern/forge/sdk/schemas/credentials.py:31-60]().

### Credential Vault Service and Backend Routing

The centralized `CredentialVaultService` routes credential API operations to the appropriate backend service based on the credential vault type (Skyvern internal, Bitwarden, Azure Vault, or custom) [skyvern/forge/sdk/services/credential/credential_vault_service.py:1-15]().

```mermaid
graph TD
  A[API Request: Create/Get Credential] --> B[CredentialVaultService]
  B -->|Skyvern| C[SkyvernCredentialVaultService]
  B -->|Bitwarden| D[BitwardenCredentialService]
  B -->|Azure Vault| E[AzureCredentialVaultService]
  B -->|Custom| F[CustomCredentialVaultService]
  
  D --> G[(Bitwarden CLI & APIs)]
  E --> H[(Azure Key Vault)]
  F --> I[(Custom Vault)]
  C --> J[(AgentDB: CredentialRepository)]
```

This structure allows seamless integration of multiple external vault systems, preserving the abstraction and enforcing security across all.

Sources: [skyvern/forge/sdk/services/credential/credential_vault_service.py:1-15](), [skyvern/forge/sdk/schemas/credentials.py:14-60](), [skyvern/forge/sdk/routes/credentials.py:3-26]()

---

## TOTP and Multi-Field Handling

Skyvern supports multiple types of TOTP and second-factor authentication (2FA) including authenticator apps, email codes, SMS codes, and passkeys.

### Runtime TOTP Code Retrieval and Parsing

The `OTPRepository` stores incoming verification codes received through dedicated webhook or polling endpoints, typically from emails or SMS [skyvern/forge/sdk/db/repositories/otp.py]().

The `otp_service.py` implements LLM-assisted parsing (`parse_otp_login`) of unstructured content (e.g., email body text) to extract OTP codes, handling common formats, and enabling recovery from malformed or partially-obscured messages [skyvern/services/otp_service.py:68-85]().

**TOTP Retrieval Workflow**

```mermaid
sequenceDiagram
  participant Agent as ForgeAgent / Python script
  participant OTPSvc as OTPService
  participant OTPDB as AgentDB OTPRepository
  participant LLM as LLM secondary handler
  
  Agent->>OTPSvc: poll_otp_value(identifier, type)
  OTPSvc->>OTPDB: get_latest_otp(identifier)
  alt OTP not found in DB
    OTPSvc->>OTPSvc: wait for webhook or polling
  else OTP found
    OTPDB-->>OTPSvc: raw content (email/text)
    OTPSvc->>LLM: parse_otp_login(raw content)
    LLM-->>OTPSvc: extracted OTP value
    OTPSvc-->>Agent: OTP code
  end
```

Sources: [skyvern/services/otp_service.py:68-85](), [skyvern/forge/sdk/db/repositories/otp.py](), [skyvern/forge/sdk/routes/credentials.py:147-172]()

### Multi-Field TOTP Sequences Detection and Code Generation

Some websites present TOTP inputs as multiple adjacent fields (e.g., 6 separate one-digit input boxes) instead of a single input field.

Skyvern detects these multi-field TOTP inputs during script generation by analyzing sequences of `input_text` actions with field names indicating digits, such as `digit1`, `digit-2`, or `code_3`.

- This detection requires at least 4 consecutive fields matching the digit patterns [skyvern/core/script_generations/generate_script.py:227-280]().

During script code generation, instead of generating separate `fill()` calls, Skyvern emits calls to the specialized method `page.get_totp_digit(ctx, credential, index)`, which retrieves the appropriate digit for each field dynamically [skyvern/core/script_generations/skyvern_page.py:128-159]().

This allows the browser automation script to input the TOTP code digits correctly across multi-field sequences.

Sources: [skyvern/core/script_generations/generate_script.py:227-280](), [skyvern/core/script_generations/skyvern_page.py:128-159]()

---

## Credential Providers and Parameter Integration

Skyvern supports seamless integration of credentials from multiple external vaults via specialized workflow parameter types.

### Credential Workflow Parameters and Types

| Parameter Class | DB ID Prefix | Purpose | Description |
|-----------------|--------------|---------|-------------|
| `CredentialParameter` | `cp_` | Generic Skyvern stored credential reference | Cloud or local vault stored passwords [skyvern/forge/sdk/db/id.py:42-43]() |
| `BitwardenLoginCredential` | `blc_` | Bitwarden-based login, includes username/password/TOTP | Integrates Bitwarden vault items [skyvern/forge/sdk/db/id.py:38]() |
| `OnePasswordCredential` | `opp_` | 1Password vault credential parameter | Handles 1Password vault credential access [skyvern/forge/sdk/db/id.py:40]() |
| `AzureVaultCredential` | `azcp_` | Azure Key Vault credential parameter | Integrates Azure vault secrets [skyvern/forge/sdk/db/id.py:41]() |

These parameter types enable referencing external vault items securely without exposing raw secrets in workflow inputs or logs.

### Secret Redaction and Placeholder System in Workflow Context

To prevent secret leakage in runtime logs, the `WorkflowRunContext` stores sensitive credential secret values in a private `secrets` dictionary. Public-facing parameter values contain opaque `placeholder_` strings mapping to secure secrets internally [skyvern/forge/sdk/workflow/context_manager.py:56-258]().

This design enforces separation of sensitive data and prevents accidental exfiltration.

Sources: [skyvern/forge/sdk/db/id.py:33-81](), [skyvern/forge/sdk/workflow/context_manager.py:56-258](), [skyvern/forge/sdk/workflow/models/parameter.py:78-104]()

---

## Frontend Credential Management and Browser Profile Testing UI

The web frontend provides comprehensive UI components for credentials management and testing workflows that generate persistent browser profiles.

### Credential Management UI

- The `CredentialsPage` component displays credentials organized into folders with filtering by credential type (passwords, credit cards, secrets) [skyvern-frontend/src/routes/credentials/CredentialsPage.tsx:35-42]().

- The `CredentialsModal` supports creation and editing of credentials, including fields for multi-field TOTP setup, email/SMS TOTP types, and integration with additional two-factor methods [skyvern-frontend/src/routes/credentials/CredentialsModal.tsx:1-192]().

### Browser Profile Testing Workflow

Users can initiate a "Test and Save Browser Profile" action when creating/editing credentials:

1. The frontend triggers a backend workflow via `POST /credentials/{id}/test` API [skyvern/forge/sdk/routes/credentials.py:1418-1534]().

2. The workflow automates a login session using the credential and, upon success, saves the authenticated browser state into a `PersistentBrowserSessionModel` [skyvern/forge/sdk/db/agent_db.py:12-40]().

3. The saved browser profile is linked to the credential's `browser_profile_id` field.

4. The frontend polls test status and updates the UI with success/failure and profile association [skyvern-frontend/src/routes/credentials/useBackgroundCredentialTest.ts:40-184]().

```mermaid
graph LR
  subgraph Frontend
    Modal[CredentialsModal UI]
    Hook[useBackgroundCredentialTest hook]
  end
  subgraph Backend API
    TestAPI["POST /credentials/{id}/test"]
    StatusAPI["GET /credentials/{id}/test/{run_id}"]
  end
  subgraph Automation
    Agent[ForgeAgent (Browser Automation)]
    Profile[PersistentBrowserSessionModel]
  end

  Modal -->|Start Test| TestAPI
  TestAPI --> Agent
  Agent -->|Success| Profile
  Hook -->|Poll Test Status| StatusAPI
  StatusAPI -->|Return test progress| Hook
  Hook -->|Update UI| Modal
```

Sources: [skyvern-frontend/src/routes/credentials/CredentialsModal.tsx:173-192](), [skyvern-frontend/src/routes/credentials/useBackgroundCredentialTest.ts:40-184](), [skyvern/forge/sdk/db/agent_db.py:12-40]()

---

## Key Classes and Functions

| Name | Location | Role / Description |
| --- | --- | --- |
| `CredentialRepository` | [skyvern/forge/sdk/db/repositories/credentials.py]() | CRUD operations for encrypted credential metadata and records. |
| `OTPRepository` | [skyvern/forge/sdk/db/repositories/otp.py]() | Stores incoming TOTP codes from webhooks or email parsing. |
| `CredentialVaultService` | [skyvern/forge/sdk/services/credential/credential_vault_service.py:1-15]() | Facade managing multiple credential backends (Skyvern, Bitwarden, Azure, Custom). |
| `parse_otp_login` | [skyvern/services/otp_service.py:68-85]() | Uses LLM to extract OTP codes from raw email/SMS text content. |
| `get_totp_digit` | [skyvern/core/script_generations/skyvern_page.py:128-159]() | Extracts a digit of a multi-field TOTP to fill input fields in browser automation. |
| `useBackgroundCredentialTest` | [skyvern-frontend/src/routes/credentials/useBackgroundCredentialTest.ts:40-184]() | React hook managing background polling for credential test workflows and browser profile creation. |
| `PasswordCredentialContent` | [skyvern-frontend/src/routes/credentials/PasswordCredentialContent.tsx:1-230]() | React component for password + TOTP credential editing supporting multi-field TOTP UI. |
| `CredentialSelector` | [skyvern-frontend/src/routes/workflows/components/CredentialSelector.tsx:1-70]() | Credential selector component used in workflows referencing credentials. |

---

# Summary

Skyvern's advanced TOTP and credential management system integrates tightly with external vault providers while enforcing strict security of secrets. It supports complex multi-field TOTP inputs by analyzing scripted input actions and generating digit-wise filler functions for browser automation. The modular `CredentialVaultService` abstracts underlying vault APIs and database repository access. On the frontend, users can create, organize, and test credentials with workflows that save persistent browser profiles enhancing automation reliability.

The coordination between backend services, LLM parsing of unstructured OTP data, multi-field handling in code generation, and frontend management UI provides a secure, extensible, and user-friendly credential management experience within Skyvern.

---

Sources:  
[skyvern/forge/sdk/routes/credentials.py:3-26,147-172,1418-1534]()  
[skyvern/forge/sdk/services/credential/credential_vault_service.py:1-15]()  
[skyvern/forge/sdk/db/repositories/credentials.py]()  
[skyvern/forge/sdk/db/repositories/otp.py]()  
[skyvern/services/otp_service.py:68-85]()  
[skyvern/core/script_generations/generate_script.py:227-280]()  
[skyvern/core/script_generations/skyvern_page.py:128-159]()  
[skyvern/forge/sdk/db/id.py:33-81]()  
[skyvern/forge/sdk/workflow/context_manager.py:56-258]()  
[skyvern-frontend/src/routes/credentials/CredentialsModal.tsx:1-192]()  
[skyvern-frontend/src/routes/credentials/useBackgroundCredentialTest.ts:40-184]()  
[skyvern-frontend/src/routes/credentials/CredentialsPage.tsx:35-42]()  
[skyvern-frontend/src/routes/workflows/components/CredentialSelector.tsx:1-70]()  
[skyvern-frontend/src/routes/credentials/PasswordCredentialContent.tsx:1-230]()  
[skyvern/forge/sdk/db/agent_db.py:12-40]()

---

# Page: Workflow Copilot

# Workflow Copilot

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skyvern-frontend/src/routes/workflows/copilot/NarrativeView.checklist.test.tsx](skyvern-frontend/src/routes/workflows/copilot/NarrativeView.checklist.test.tsx)
- [skyvern-frontend/src/routes/workflows/copilot/NarrativeView.collapse.test.tsx](skyvern-frontend/src/routes/workflows/copilot/NarrativeView.collapse.test.tsx)
- [skyvern-frontend/src/routes/workflows/copilot/NarrativeView.test.ts](skyvern-frontend/src/routes/workflows/copilot/NarrativeView.test.ts)
- [skyvern-frontend/src/routes/workflows/copilot/NarrativeView.tsx](skyvern-frontend/src/routes/workflows/copilot/NarrativeView.tsx)
- [skyvern-frontend/src/routes/workflows/copilot/WorkflowCopilotChat.test.ts](skyvern-frontend/src/routes/workflows/copilot/WorkflowCopilotChat.test.ts)
- [skyvern-frontend/src/routes/workflows/copilot/WorkflowCopilotChat.tsx](skyvern-frontend/src/routes/workflows/copilot/WorkflowCopilotChat.tsx)
- [skyvern-frontend/src/routes/workflows/copilot/copilotPhases.test.ts](skyvern-frontend/src/routes/workflows/copilot/copilotPhases.test.ts)
- [skyvern-frontend/src/routes/workflows/copilot/copilotPhases.ts](skyvern-frontend/src/routes/workflows/copilot/copilotPhases.ts)
- [skyvern-frontend/src/routes/workflows/copilot/narrativeState.phaseHint.test.ts](skyvern-frontend/src/routes/workflows/copilot/narrativeState.phaseHint.test.ts)
- [skyvern-frontend/src/routes/workflows/copilot/narrativeState.ts](skyvern-frontend/src/routes/workflows/copilot/narrativeState.ts)
- [skyvern-frontend/src/routes/workflows/copilot/proposalDisposition.ts](skyvern-frontend/src/routes/workflows/copilot/proposalDisposition.ts)
- [skyvern-frontend/src/routes/workflows/copilot/workflowCopilotTypes.ts](skyvern-frontend/src/routes/workflows/copilot/workflowCopilotTypes.ts)
- [skyvern-frontend/src/routes/workflows/editor/Workspace.tsx](skyvern-frontend/src/routes/workflows/editor/Workspace.tsx)
- [skyvern/forge/prompts/skyvern/workflow-copilot-agent.j2](skyvern/forge/prompts/skyvern/workflow-copilot-agent.j2)
- [skyvern/forge/sdk/copilot/agent.py](skyvern/forge/sdk/copilot/agent.py)
- [skyvern/forge/sdk/copilot/blocker_signal.py](skyvern/forge/sdk/copilot/blocker_signal.py)
- [skyvern/forge/sdk/copilot/build_test_outcome.py](skyvern/forge/sdk/copilot/build_test_outcome.py)
- [skyvern/forge/sdk/copilot/code_block_preflight.py](skyvern/forge/sdk/copilot/code_block_preflight.py)
- [skyvern/forge/sdk/copilot/code_block_synthesis.py](skyvern/forge/sdk/copilot/code_block_synthesis.py)
- [skyvern/forge/sdk/copilot/completion_criteria_store.py](skyvern/forge/sdk/copilot/completion_criteria_store.py)
- [skyvern/forge/sdk/copilot/completion_verification.py](skyvern/forge/sdk/copilot/completion_verification.py)
- [skyvern/forge/sdk/copilot/composition_browser_expressions.py](skyvern/forge/sdk/copilot/composition_browser_expressions.py)
- [skyvern/forge/sdk/copilot/composition_evidence.py](skyvern/forge/sdk/copilot/composition_evidence.py)
- [skyvern/forge/sdk/copilot/context.py](skyvern/forge/sdk/copilot/context.py)
- [skyvern/forge/sdk/copilot/credential_pause.py](skyvern/forge/sdk/copilot/credential_pause.py)
- [skyvern/forge/sdk/copilot/diagnosis_repair_contract.py](skyvern/forge/sdk/copilot/diagnosis_repair_contract.py)
- [skyvern/forge/sdk/copilot/enforcement.py](skyvern/forge/sdk/copilot/enforcement.py)
- [skyvern/forge/sdk/copilot/mcp_adapter.py](skyvern/forge/sdk/copilot/mcp_adapter.py)
- [skyvern/forge/sdk/copilot/narration.py](skyvern/forge/sdk/copilot/narration.py)
- [skyvern/forge/sdk/copilot/output_policy.py](skyvern/forge/sdk/copilot/output_policy.py)
- [skyvern/forge/sdk/copilot/output_utils.py](skyvern/forge/sdk/copilot/output_utils.py)
- [skyvern/forge/sdk/copilot/request_policy.py](skyvern/forge/sdk/copilot/request_policy.py)
- [skyvern/forge/sdk/copilot/run_outcome.py](skyvern/forge/sdk/copilot/run_outcome.py)
- [skyvern/forge/sdk/copilot/runtime.py](skyvern/forge/sdk/copilot/runtime.py)
- [skyvern/forge/sdk/copilot/runtime_authoring_repair.py](skyvern/forge/sdk/copilot/runtime_authoring_repair.py)
- [skyvern/forge/sdk/copilot/session_factory.py](skyvern/forge/sdk/copilot/session_factory.py)
- [skyvern/forge/sdk/copilot/streaming_adapter.py](skyvern/forge/sdk/copilot/streaming_adapter.py)
- [skyvern/forge/sdk/copilot/todo_list.py](skyvern/forge/sdk/copilot/todo_list.py)
- [skyvern/forge/sdk/copilot/tools/__init__.py](skyvern/forge/sdk/copilot/tools/__init__.py)
- [skyvern/forge/sdk/copilot/tools/_shared.py](skyvern/forge/sdk/copilot/tools/_shared.py)
- [skyvern/forge/sdk/copilot/tools/blockers.py](skyvern/forge/sdk/copilot/tools/blockers.py)
- [skyvern/forge/sdk/copilot/tools/completion.py](skyvern/forge/sdk/copilot/tools/completion.py)
- [skyvern/forge/sdk/copilot/tools/composition_capture.py](skyvern/forge/sdk/copilot/tools/composition_capture.py)
- [skyvern/forge/sdk/copilot/tools/credential_fill.py](skyvern/forge/sdk/copilot/tools/credential_fill.py)
- [skyvern/forge/sdk/copilot/tools/credentials.py](skyvern/forge/sdk/copilot/tools/credentials.py)
- [skyvern/forge/sdk/copilot/tools/mcp_hooks.py](skyvern/forge/sdk/copilot/tools/mcp_hooks.py)
- [skyvern/forge/sdk/copilot/tools/run_execution.py](skyvern/forge/sdk/copilot/tools/run_execution.py)
- [skyvern/forge/sdk/copilot/tools/scouting.py](skyvern/forge/sdk/copilot/tools/scouting.py)
- [skyvern/forge/sdk/copilot/tools/workflow_update.py](skyvern/forge/sdk/copilot/tools/workflow_update.py)
- [skyvern/forge/sdk/copilot/turn_halt.py](skyvern/forge/sdk/copilot/turn_halt.py)
- [skyvern/forge/sdk/copilot/workflow_credential_utils.py](skyvern/forge/sdk/copilot/workflow_credential_utils.py)
- [skyvern/forge/sdk/routes/workflow_copilot.py](skyvern/forge/sdk/routes/workflow_copilot.py)
- [skyvern/forge/sdk/schemas/workflow_copilot.py](skyvern/forge/sdk/schemas/workflow_copilot.py)
- [skyvern/forge/taskv3/captcha_tools.py](skyvern/forge/taskv3/captcha_tools.py)
- [skyvern/webeye/utils/captcha_solver.py](skyvern/webeye/utils/captcha_solver.py)
- [tests/unit/test_code_block_captcha.py](tests/unit/test_code_block_captcha.py)
- [tests/unit/test_copilot_agent_blocker_renderer.py](tests/unit/test_copilot_agent_blocker_renderer.py)
- [tests/unit/test_copilot_agent_helpers.py](tests/unit/test_copilot_agent_helpers.py)
- [tests/unit/test_copilot_blocker_signal.py](tests/unit/test_copilot_blocker_signal.py)
- [tests/unit/test_copilot_build_test_outcome.py](tests/unit/test_copilot_build_test_outcome.py)
- [tests/unit/test_copilot_candidate_navigation_guard.py](tests/unit/test_copilot_candidate_navigation_guard.py)
- [tests/unit/test_copilot_code_block_persist_seam.py](tests/unit/test_copilot_code_block_persist_seam.py)
- [tests/unit/test_copilot_code_block_synthesis.py](tests/unit/test_copilot_code_block_synthesis.py)
- [tests/unit/test_copilot_completion_criteria_lifecycle.py](tests/unit/test_copilot_completion_criteria_lifecycle.py)
- [tests/unit/test_copilot_completion_verification.py](tests/unit/test_copilot_completion_verification.py)
- [tests/unit/test_copilot_composition_evidence.py](tests/unit/test_copilot_composition_evidence.py)
- [tests/unit/test_copilot_composition_scrape.py](tests/unit/test_copilot_composition_scrape.py)
- [tests/unit/test_copilot_context.py](tests/unit/test_copilot_context.py)
- [tests/unit/test_copilot_credential_pause.py](tests/unit/test_copilot_credential_pause.py)
- [tests/unit/test_copilot_diagnosis_repair_contract.py](tests/unit/test_copilot_diagnosis_repair_contract.py)
- [tests/unit/test_copilot_enforcement_pruning.py](tests/unit/test_copilot_enforcement_pruning.py)
- [tests/unit/test_copilot_fill_credential_field.py](tests/unit/test_copilot_fill_credential_field.py)
- [tests/unit/test_copilot_hooks.py](tests/unit/test_copilot_hooks.py)
- [tests/unit/test_copilot_mcp_adapter.py](tests/unit/test_copilot_mcp_adapter.py)
- [tests/unit/test_copilot_narration.py](tests/unit/test_copilot_narration.py)
- [tests/unit/test_copilot_narrative_activity.py](tests/unit/test_copilot_narrative_activity.py)
- [tests/unit/test_copilot_output_policy.py](tests/unit/test_copilot_output_policy.py)
- [tests/unit/test_copilot_output_utils.py](tests/unit/test_copilot_output_utils.py)
- [tests/unit/test_copilot_request_policy_signin_intent_absent.py](tests/unit/test_copilot_request_policy_signin_intent_absent.py)
- [tests/unit/test_copilot_request_policy_workflow_credentials.py](tests/unit/test_copilot_request_policy_workflow_credentials.py)
- [tests/unit/test_copilot_run_outcome_event.py](tests/unit/test_copilot_run_outcome_event.py)
- [tests/unit/test_copilot_run_output_content_gate.py](tests/unit/test_copilot_run_output_content_gate.py)
- [tests/unit/test_copilot_runtime.py](tests/unit/test_copilot_runtime.py)
- [tests/unit/test_copilot_scout_act_observe.py](tests/unit/test_copilot_scout_act_observe.py)
- [tests/unit/test_copilot_screenshot_handling.py](tests/unit/test_copilot_screenshot_handling.py)
- [tests/unit/test_copilot_session_factory.py](tests/unit/test_copilot_session_factory.py)
- [tests/unit/test_copilot_streaming_adapter.py](tests/unit/test_copilot_streaming_adapter.py)
- [tests/unit/test_copilot_timeout_wip.py](tests/unit/test_copilot_timeout_wip.py)
- [tests/unit/test_copilot_todo_list.py](tests/unit/test_copilot_todo_list.py)
- [tests/unit/test_copilot_turn_halt.py](tests/unit/test_copilot_turn_halt.py)
- [tests/unit/test_workflow_copilot_cancel.py](tests/unit/test_workflow_copilot_cancel.py)
- [tests/unit/test_workflow_copilot_route.py](tests/unit/test_workflow_copilot_route.py)
- [tests/unit/test_workflow_copilot_route_helpers.py](tests/unit/test_workflow_copilot_route_helpers.py)

</details>



The Workflow Copilot is an AI-powered interactive assistant integrated within Skyvern to assist users in building, testing, and debugging browser automation workflows. Unlike a typical chatbot, it operates as a multi-turn agent, leveraging a **Build-Test-Fix** lifecycle. It orchestrates a suite of tools that interact with the Skyvern browser engine directly, enabling it to generate workflows, verify their correctness internally by executing the workflow, and refine based on observed results before presenting the output to the user.

---

## High-Level Architecture

The Workflow Copilot system bridges the natural language space of user requests and the code entity space of executable workflows modeled as YAML. It includes:

- A backend **Agent Loop** managing multi-turn dialogue and tool orchestration.
- A set of specialized **Copilot Tools** to compose, run, inspect, and verify workflow code.
- A **Composition Evidence** system to ground workflow code against real page state.
- An **Enforcement and Nudge** system to guide the agent towards valid and complete workflows.
- A **Frontend Chat Interface** using streaming Server-Sent Events (SSE) for an interactive chat experience showing agent deliberations.

---

### Workflow Copilot Execution Flow

```mermaid
graph TD
    User["User (Frontend)"] -- "WorkflowCopilotChatRequest" --> API["API: workflow_copilot_chat_post"]
    API -- "run_copilot_agent" --> Agent["Copilot Agent Loop"]
    
    subgraph "Agent Turn Lifecycle"
        Agent -- "classify_turn_intent" --> Intent["TurnIntent"]
        Intent -- "Tool Call" --> Tools["Copilot Tools"]
        Tools -- "update_and_run_blocks" --> Runner["Workflow Execution Engine"]
        Runner -- "Run Results & Evidence" --> Evidence["Composition Evidence"]
        Evidence -- "Verification & Enforcement" --> Policy["Output Policy Evaluation"]
    end
    
    Tools -- "Browser Actions" --> Browser["Skyvern Browser Context"]
    Policy -- "WorkflowCopilotStreamResponseUpdate" --> User
```

*This diagram shows the user request flowing into the API endpoint which invokes the Copilot Agent Loop. Within each turn, the agent classifies intent, selects tools to call (e.g., update workflow code, run blocks), interacts with the browser, gathers evidence, verifies workflow correctness via output policy, and streams responses back to the frontend.*

**Sources:** `[skyvern/forge/sdk/routes/workflow_copilot.py:24-34]()`, `[skyvern/forge/sdk/copilot/agent.py:95-112]()`, `[skyvern/forge/sdk/copilot/tools.py:120-130]()`.

---

## Core Components

### 1. Copilot Agent Loop

The heart of the system is the multi-turn agent loop implemented primarily in `run_copilot_agent` [skyvern/forge/sdk/copilot/agent.py:30-159](). The agent maintains a persistent conversation state in a `CopilotContext` object [skyvern/forge/sdk/copilot/context.py:26-96]() that holds:

- The evolving workflow YAML draft.
- Execution history and narrative logs.
- Credential and browser session IDs.
- Output and input context bindings.

This loop orchestrates multiple turns with the lifecycle:

- **Intent Classification:** Distinguish between build, edit, and question modes (`classify_turn_intent`).
- **Tool Selection and Execution:** Select tools (e.g., `update_and_run_blocks`, `navigate_browser`) to respond to user input.
- **Build-Test-Fix Strategy:** Incrementally construct workflows by proposing small increments (1-2 blocks), internally test runs, and adjust based on results.
- **Failure Diagnosis:** Analyze run errors or missing outputs via specialized diagnostics.
- **Composition Evidence** grounding: Ensure generated blocks correspond to observed page elements.
- **Response Generation:** Formulate user-facing messages or follow-up questions.

This agent uses OpenAI Agents SDK with LiteLLM for multi-provider LLM support and is designed to be interruptible and resumable with state persistence.

---

### 2. Turn Intent and Request Policy

Before action, each turn's message is classified to determine the turn intent category:

- **Build Mode:** Creating workflows or adding new blocks.
- **Edit Mode:** Refining or fixing existing workflows.
- **Question Mode:** Answering queries about workflow capabilities or documentation.

The `RequestPolicy` [skyvern/forge/sdk/copilot/request_policy.py:10-115]() enforces security and usage boundaries by:

- Redacting raw secrets from prompts.
- Controlling allowed tooling (run blocks, update workflow).
- Managing credential access and approval prompts.
- Blocking or deferring turns that violate policy.

This policy is tightly integrated into the prompt construction and tool invocation process within the agent loop.

---

### 3. Composition Evidence Grounding

To prevent hallucination of unsupported page states, the Copilot enforces strict grounding:

- The **Composition Evidence** subsystem extracts and models the visible page DOM and content.
- `inspect_page_for_composition` tool collects "lean" DOM trees focusing on interactable elements, forms, and result containers [skyvern/forge/sdk/copilot/composition_evidence.py:35-74]().
- Limits like **Bounded Schema** restrict complexity to fit LLM context window constraints, protecting agent from overwhelm by large DOMs [skyvern/forge/sdk/copilot/composition_evidence.py:50-80]().
- Visual fallback via page screenshots and obstruction detection is used when DOM inspection is insufficient [skyvern/forge/sdk/copilot/composition_evidence.py:72-75]().
- Extracted evidence binds to blocks, enabling the agent to justify selector choices and extraction claims.

---

## Tool Orchestration Implementation

The Copilot agent relies on a collection of specialized tools implemented mainly in `skyvern/forge/sdk/copilot/tools.py`.

| Tool Name            | Purpose and Description                                                                                             |
| -------------------- | ----------------------------------------------------------------------------------------------------------------- |
| `update_and_run_blocks` | Updates the workflow YAML draft on the server and triggers execution of specified workflow blocks [tools.py:170-180](). |
| `get_run_results`       | Retrieves detailed results from the workflow execution, including action traces and screenshots [tools.py:181-190]().          |
| `navigate_browser`      | Executes navigation in the browser to scout initial URLs or user-directed navigation [tools.py:140-150]().                       |
| `list_credentials`      | Queries credential vault without revealing sensitive values to report available credentials for use [tools.py:155-165]().         |

These tools are invoked by the agent as operations within turns, generating structured data that forms the internal state for subsequent reasoning.

---

### Data Flow: Natural Language to Code Entity Mapping

This diagram demonstrates how user natural language intents transition through agent logic into structured workflow artifacts.

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserRequest["'Build a login for Github' (User Input)"]
    end

    subgraph "Agent Logic"
        PromptTemplate["'workflow-copilot-agent.j2' Prompt"]
        IntentClassify["TurnIntentMode.BUILD"]
    end

    subgraph "Code Entity Space"
        YAMLDraft["Workflow YAML (dict)"]
        WorkflowModel["Workflow Model (ORM)"]
        WorkflowRunModel["WorkflowRun Model (Executor State)"]
        Artifacts["Artifacts (Screenshots, HTML)"]
    end

    UserRequest -->|Template Injection| PromptTemplate
    PromptTemplate -->|Intent Classification| IntentClassify
    IntentClassify -->|Tool Invocation: update_and_run_blocks| YAMLDraft
    YAMLDraft -->|Persisted via WorkflowService| WorkflowModel
    WorkflowModel -->|Run Execution| WorkflowRunModel
    WorkflowRunModel -->|Captured Evidence| Artifacts
```

This flow mirrors the agent's internal transitions from user natural language through prompt templates, intent classification, code generation, execution, and observation collection.

**Sources:** `[skyvern/forge/sdk/copilot/agent.py:130-163]()`, `[skyvern/forge/sdk/routes/workflow_copilot.py:63-75]()`, `[skyvern/forge/sdk/copilot/context.py:40-90]()`.

---

## Enforcement and Nudges

To maintain agent correctness and prevent loops or low-quality results, the Enforcement subsystem actively detects policy violations or guardrail conditions and nudges the agent accordingly, implemented in `skyvern/forge/sdk/copilot/enforcement.py`.

- **Post-Update Nudge:** If the agent modifies workflow code but skips running tests, it is nudged to validate changes.
- **Anti-Bot Nudge:** Detects if the test runs fail due to webapp firewalls or anti-bot measures like CAPTCHAs, encouraging use of proxies or altered navigation.
- **Suspicious Success Nudge:** If a block claims success but extracts empty or suspicious data, the agent is forced to review selector efficacy.
- **Timeout and Watchdog:** A global timeout (default 900s) aborts prolonged unproductive turns [enforcement.py:100-110]().
- **Recovery and Failures:** Incorporates recoverable failure handling, where the agent can safely retry or adjust strategy on transient errors.

These nudges manifest as special tokens/messages injected upstream into the LLM prompt or conversation memory, steering generation.

**Sources:** `[skyvern/forge/sdk/copilot/enforcement.py:50-115]()`, `[skyvern/forge/sdk/copilot/config.py:15-45]()`.

---

## Frontend Chat Interface

The user-facing chat frontend resides in `skyvern-frontend/src/routes/workflows/copilot/WorkflowCopilotChat.tsx`. It presents a transparent, interactive narrative of the agent's internal reasoning and progress.

### Features:

- **Server-Sent Events (SSE):** The frontend connects to an SSE streaming endpoint providing incremental updates (`WorkflowCopilotStreamResponseUpdate`).
- **Narrative State Management:** The state tracks:
  - **Design Activity:** Logs of tool invocations, results, and agent thoughts.
  - **Workflow Drafts:** Updates to the workflow block count and labels in real time as the agent builds.
  - **Outcome & Terminal Status:** Final status messages, proposals, errors, or clarifications.
  - **Credential Prompts:** Embedded interactive cards requesting user authorization as needed.
- **Interactive Components:**
  - `WorkflowCopilotHistory` shows conversation history.
  - `ConfirmCard`, `DiffCard`, `CredentialCard`, etc., allow the user to review and respond to proposals or requests.
- **Proposal Disposition:** The UI interprets the disposition of the proposed workflow changes:
  - `auto_applicable`: Minor or validated changes auto-accepted.
  - `review_tested`: Verified workflows requiring careful user review.
  - `review_untested`: Proposals flagged for missing validation.

```mermaid
graph TD
    FEUser["User (Browser)"]
    FEChat["WorkflowCopilotChat.tsx"]
    SSEClient["SSE Client Connection"]
    APIBackend["workflow_copilot_chat_post API"]
    AgentLoop["Copilot Agent Loop"]
    NarrativeState["TurnNarrativeState (FE Store)"]
    Cards["UI Cards: Credential, Confirm, Diff, etc."]

    FEUser -->|Interacts| FEChat
    FEChat --> SSEClient
    SSEClient --> APIBackend
    APIBackend --> AgentLoop
    AgentLoop -->|Streaming Updates| APIBackend
    APIBackend --> SSEClient
    SSEClient --> NarrativeState
    NarrativeState --> Cards
    Cards --> FEUser
```

The frontend tightly couples streaming narrative updates with UI components that help the user monitor and guide the Copilot interaction.

**Sources:** `[skyvern-frontend/src/routes/workflows/copilot/WorkflowCopilotChat.tsx:1-159]()`, `[skyvern-frontend/src/routes/workflows/copilot/narrativeState.ts]()`, `[skyvern-frontend/src/routes/workflows/copilot/workflowCopilotTypes.ts:6-15]()`.

---

# Summary

The Workflow Copilot is an intricate AI system embedded in Skyvern serving a multi-turn, tool-assisted dialog to synthesize, verify, and repair browser automation workflows. Its sophistication lies in grounding AI outputs with real execution, enforcing policies and nudges, and maintaining a rich narrative user interface facilitating transparency and control.

---

# References

- Copilot core loop and tools: `skyvern/forge/sdk/copilot/agent.py`  
- Request policy, output policy, and enforcement: `skyvern/forge/sdk/copilot/request_policy.py`, `enforcement.py`  
- Composition evidence and grounding: `skyvern/forge/sdk/copilot/composition_evidence.py`  
- Workflow Copilot REST routes and API: `skyvern/forge/sdk/routes/workflow_copilot.py`  
- Frontend chat UI: `skyvern-frontend/src/routes/workflows/copilot/WorkflowCopilotChat.tsx`, `narrativeState.ts`  
- Copilot context and schema: `skyvern/forge/sdk/copilot/context.py`

---

# Appendix: Key Classes/Functions

| Name                     | Role/Description                                                    | File (Lines)                          |
|--------------------------|-------------------------------------------------------------------|-------------------------------------|
| `run_copilot_agent`       | Main multi-turn Copilot agent loop entrypoint                     | `skyvern/forge/sdk/copilot/agent.py:29-159`         |
| `CopilotContext`          | Maintains agent state per chat/turn                               | `skyvern/forge/sdk/copilot/context.py:10-100`       |
| `RequestPolicy`           | Enforces turn/request-level policy and permissions                | `skyvern/forge/sdk/copilot/request_policy.py:10-115`|
| `update_and_run_blocks`   | Tool performing workflow update and test block execution          | `skyvern/forge/sdk/copilot/tools.py:170-180`        |
| `inspect_page_for_composition` | Extracts composition evidence from active browser page            | `skyvern/forge/sdk/copilot/composition_evidence.py` |
| `enforce_nudges`          | Enforces missing testing, suspicious outputs, timeout checks     | `skyvern/forge/sdk/copilot/enforcement.py:40-110`   |
| `WorkflowCopilotChat`     | React component implementing the streaming copilot chat interface | `skyvern-frontend/src/routes/workflows/copilot/WorkflowCopilotChat.tsx` |

---

# Diagrams Recap

## Workflow Copilot Execution Flow

```mermaid
graph TD
    User["User (Frontend)"] -- "WorkflowCopilotChatRequest" --> API["workflow_copilot_chat_post"]
    API -- "run_copilot_agent" --> Agent["Copilot Agent Loop"]
    
    subgraph "Agent Turn Lifecycle"
        Agent -- "classify_turn_intent" --> Intent["TurnIntent"]
        Intent -- "Tool Call" --> Tools["Copilot Tools"]
        Tools -- "update_and_run_blocks" --> Runner["Workflow Execution Engine"]
        Runner -- "Run Results & Evidence" --> Evidence["Composition Evidence"]
        Evidence -- "Verification & Enforcement" --> Policy["Output Policy Evaluation"]
    end
    
    Tools -- "Browser Actions" --> Browser["Skyvern Browser Context"]
    Policy -- "WorkflowCopilotStreamResponseUpdate" --> User
```

## NL Space to Code Entity Mapping

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserRequest["'Build a login for Github' (User Input)"]
    end

    subgraph "Agent Logic"
        PromptTemplate["'workflow-copilot-agent.j2' Prompt"]
        IntentClassify["TurnIntentMode.BUILD"]
    end

    subgraph "Code Entity Space"
        YAMLDraft["Workflow YAML (dict)"]
        WorkflowModel["Workflow Model (ORM)"]
        WorkflowRunModel["WorkflowRun Model (Executor State)"]
        Artifacts["Artifacts (Screenshots, HTML)"]
    end

    UserRequest -->|Template Injection| PromptTemplate
    PromptTemplate -->|Intent Classification| IntentClassify
    IntentClassify -->|Tool Invocation: update_and_run_blocks| YAMLDraft
    YAMLDraft -->|Persisted via WorkflowService| WorkflowModel
    WorkflowModel -->|Run Execution| WorkflowRunModel
    WorkflowRunModel -->|Captured Evidence| Artifacts
```

## Frontend Architecture

```mermaid
graph TD
    FEUser["User (Browser)"]
    FEChat["WorkflowCopilotChat.tsx"]
    SSEClient["SSE Client Connection"]
    APIBackend["workflow_copilot_chat_post API"]
    AgentLoop["Copilot Agent Loop"]
    NarrativeState["TurnNarrativeState (FE Store)"]
    Cards["UI Cards: Credential, Confirm, Diff, etc."]

    FEUser -->|Interacts| FEChat
    FEChat --> SSEClient
    SSEClient --> APIBackend
    APIBackend --> AgentLoop
    AgentLoop -->|Streaming Updates| APIBackend
    APIBackend --> SSEClient
    SSEClient --> NarrativeState
    NarrativeState --> Cards
    Cards --> FEUser
```

---

By following this detailed architecture and flow, engineers can understand the inner workings of the Workflow Copilot system, how it bridges human requests to verified browser automation workflows, and how users interact with it through the frontend chat interface.

**Sources:**  
- `[skyvern/forge/sdk/copilot/agent.py:1-190]()`  
- `[skyvern/forge/sdk/copilot/context.py:1-100]()`  
- `[skyvern/forge/sdk/copilot/enforcement.py:1-120]()`  
- `[skyvern/forge/sdk/routes/workflow_copilot.py:1-200]()`  
- `[skyvern/forge/sdk/copilot/request_policy.py:1-115]()`  
- `[skyvern/forge/sdk/copilot/tools.py:120-180]()`  
- `[skyvern/forge/sdk/copilot/composition_evidence.py:30-90]()`  
- `[skyvern-frontend/src/routes/workflows/copilot/WorkflowCopilotChat.tsx:1-350]()`  
- `[skyvern-frontend/src/routes/workflows/copilot/narrativeState.ts]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [alembic/versions/2026_08_22_2203-fd23c7ac01d0_add_run_id_to_uploaded_files.py](alembic/versions/2026_08_22_2203-fd23c7ac01d0_add_run_id_to_uploaded_files.py)
- [fern/getting-started/quickstart.mdx](fern/getting-started/quickstart.mdx)
- [fern/images/quickstart/quickstart_prompt.png](fern/images/quickstart/quickstart_prompt.png)
- [fern/images/quickstart/quickstart_task_live.png](fern/images/quickstart/quickstart_task_live.png)
- [fern/introduction.mdx](fern/introduction.mdx)
- [fern/running-tasks/proxy-location.mdx](fern/running-tasks/proxy-location.mdx)
- [fern/running-tasks/run-tasks.mdx](fern/running-tasks/run-tasks.mdx)
- [fern/workflows/run-workflows.mdx](fern/workflows/run-workflows.mdx)
- [skyvern-frontend/src/util/geoData.ts](skyvern-frontend/src/util/geoData.ts)
- [skyvern/__init__.py](skyvern/__init__.py)
- [skyvern/client/types/proxy_location.py](skyvern/client/types/proxy_location.py)
- [skyvern/config.py](skyvern/config.py)
- [skyvern/constants.py](skyvern/constants.py)
- [skyvern/core/script_generations/generate_script.py](skyvern/core/script_generations/generate_script.py)
- [skyvern/core/script_generations/script_skyvern_page.py](skyvern/core/script_generations/script_skyvern_page.py)
- [skyvern/core/script_generations/skyvern_page.py](skyvern/core/script_generations/skyvern_page.py)
- [skyvern/core/script_generations/transform_workflow_run.py](skyvern/core/script_generations/transform_workflow_run.py)
- [skyvern/exceptions.py](skyvern/exceptions.py)
- [skyvern/forge/agent.py](skyvern/forge/agent.py)
- [skyvern/forge/agent_functions.py](skyvern/forge/agent_functions.py)
- [skyvern/forge/sdk/api/llm/api_handler_factory.py](skyvern/forge/sdk/api/llm/api_handler_factory.py)
- [skyvern/forge/sdk/api/llm/config_registry.py](skyvern/forge/sdk/api/llm/config_registry.py)
- [skyvern/forge/sdk/api/llm/models.py](skyvern/forge/sdk/api/llm/models.py)
- [skyvern/forge/sdk/copilot/agent.py](skyvern/forge/sdk/copilot/agent.py)
- [skyvern/forge/sdk/copilot/build_test_outcome.py](skyvern/forge/sdk/copilot/build_test_outcome.py)
- [skyvern/forge/sdk/copilot/code_block_preflight.py](skyvern/forge/sdk/copilot/code_block_preflight.py)
- [skyvern/forge/sdk/copilot/code_block_synthesis.py](skyvern/forge/sdk/copilot/code_block_synthesis.py)
- [skyvern/forge/sdk/copilot/completion_criteria_store.py](skyvern/forge/sdk/copilot/completion_criteria_store.py)
- [skyvern/forge/sdk/copilot/completion_verification.py](skyvern/forge/sdk/copilot/completion_verification.py)
- [skyvern/forge/sdk/copilot/context.py](skyvern/forge/sdk/copilot/context.py)
- [skyvern/forge/sdk/copilot/enforcement.py](skyvern/forge/sdk/copilot/enforcement.py)
- [skyvern/forge/sdk/copilot/mcp_adapter.py](skyvern/forge/sdk/copilot/mcp_adapter.py)
- [skyvern/forge/sdk/copilot/request_policy.py](skyvern/forge/sdk/copilot/request_policy.py)
- [skyvern/forge/sdk/copilot/runtime.py](skyvern/forge/sdk/copilot/runtime.py)
- [skyvern/forge/sdk/copilot/tools/__init__.py](skyvern/forge/sdk/copilot/tools/__init__.py)
- [skyvern/forge/sdk/copilot/tools/completion.py](skyvern/forge/sdk/copilot/tools/completion.py)
- [skyvern/forge/sdk/copilot/tools/mcp_hooks.py](skyvern/forge/sdk/copilot/tools/mcp_hooks.py)
- [skyvern/forge/sdk/copilot/tools/run_execution.py](skyvern/forge/sdk/copilot/tools/run_execution.py)
- [skyvern/forge/sdk/copilot/tools/scouting.py](skyvern/forge/sdk/copilot/tools/scouting.py)
- [skyvern/forge/sdk/copilot/tools/workflow_update.py](skyvern/forge/sdk/copilot/tools/workflow_update.py)
- [skyvern/forge/sdk/core/rate_limiter.py](skyvern/forge/sdk/core/rate_limiter.py)
- [skyvern/forge/sdk/core/skyvern_context.py](skyvern/forge/sdk/core/skyvern_context.py)
- [skyvern/forge/sdk/db/CLAUDE.md](skyvern/forge/sdk/db/CLAUDE.md)
- [skyvern/forge/sdk/db/id.py](skyvern/forge/sdk/db/id.py)
- [skyvern/forge/sdk/db/models.py](skyvern/forge/sdk/db/models.py)
- [skyvern/forge/sdk/db/repositories/uploaded_files.py](skyvern/forge/sdk/db/repositories/uploaded_files.py)
- [skyvern/forge/sdk/db/utils.py](skyvern/forge/sdk/db/utils.py)
- [skyvern/forge/sdk/executor/async_executor.py](skyvern/forge/sdk/executor/async_executor.py)
- [skyvern/forge/sdk/routes/agent_protocol.py](skyvern/forge/sdk/routes/agent_protocol.py)
- [skyvern/forge/sdk/routes/sdk.py](skyvern/forge/sdk/routes/sdk.py)
- [skyvern/forge/sdk/schemas/files.py](skyvern/forge/sdk/schemas/files.py)
- [skyvern/forge/sdk/schemas/task_v2.py](skyvern/forge/sdk/schemas/task_v2.py)
- [skyvern/forge/sdk/schemas/tasks.py](skyvern/forge/sdk/schemas/tasks.py)
- [skyvern/forge/sdk/services/oauth_consent.py](skyvern/forge/sdk/services/oauth_consent.py)
- [skyvern/forge/sdk/workflow/context_manager.py](skyvern/forge/sdk/workflow/context_manager.py)
- [skyvern/forge/sdk/workflow/models/block.py](skyvern/forge/sdk/workflow/models/block.py)
- [skyvern/forge/sdk/workflow/models/parameter.py](skyvern/forge/sdk/workflow/models/parameter.py)
- [skyvern/forge/sdk/workflow/models/workflow.py](skyvern/forge/sdk/workflow/models/workflow.py)
- [skyvern/forge/sdk/workflow/service.py](skyvern/forge/sdk/workflow/service.py)
- [skyvern/library/__init__.py](skyvern/library/__init__.py)
- [skyvern/schemas/docs/doc_strings.py](skyvern/schemas/docs/doc_strings.py)
- [skyvern/schemas/llm.py](skyvern/schemas/llm.py)
- [skyvern/schemas/runs.py](skyvern/schemas/runs.py)
- [skyvern/services/block_service.py](skyvern/services/block_service.py)
- [skyvern/services/run_service.py](skyvern/services/run_service.py)
- [skyvern/services/script_service.py](skyvern/services/script_service.py)
- [skyvern/services/task_v1_service.py](skyvern/services/task_v1_service.py)
- [skyvern/services/task_v2_service.py](skyvern/services/task_v2_service.py)
- [skyvern/services/workflow_service.py](skyvern/services/workflow_service.py)
- [skyvern/webeye/actions/handler.py](skyvern/webeye/actions/handler.py)
- [skyvern/webeye/browser_artifacts.py](skyvern/webeye/browser_artifacts.py)
- [skyvern/webeye/browser_factory.py](skyvern/webeye/browser_factory.py)
- [skyvern/webeye/browser_manager.py](skyvern/webeye/browser_manager.py)
- [skyvern/webeye/browser_state.py](skyvern/webeye/browser_state.py)
- [skyvern/webeye/cdp_download_interceptor.py](skyvern/webeye/cdp_download_interceptor.py)
- [skyvern/webeye/real_browser_manager.py](skyvern/webeye/real_browser_manager.py)
- [skyvern/webeye/real_browser_state.py](skyvern/webeye/real_browser_state.py)
- [skyvern/webeye/scraper/domUtils.js](skyvern/webeye/scraper/domUtils.js)
- [skyvern/webeye/scraper/scraper.py](skyvern/webeye/scraper/scraper.py)
- [skyvern/webeye/skycdp/facade/page.py](skyvern/webeye/skycdp/facade/page.py)
- [skyvern/webeye/utils/dom.py](skyvern/webeye/utils/dom.py)
- [skyvern/webeye/utils/page.py](skyvern/webeye/utils/page.py)
- [tests/unit/forge/sdk/routes/streaming/test_vnc_routed_url.py](tests/unit/forge/sdk/routes/streaming/test_vnc_routed_url.py)
- [tests/unit/forge/sdk/routes/test_routes_package.py](tests/unit/forge/sdk/routes/test_routes_package.py)
- [tests/unit/helpers.py](tests/unit/helpers.py)
- [tests/unit/test_adopted_session_blob_iframe_recovery_e2e.py](tests/unit/test_adopted_session_blob_iframe_recovery_e2e.py)
- [tests/unit/test_adopted_session_download_save.py](tests/unit/test_adopted_session_download_save.py)
- [tests/unit/test_api_handler_factory.py](tests/unit/test_api_handler_factory.py)
- [tests/unit/test_browser_effect_sink_enumeration.py](tests/unit/test_browser_effect_sink_enumeration.py)
- [tests/unit/test_cdp_download_interceptor.py](tests/unit/test_cdp_download_interceptor.py)
- [tests/unit/test_copilot_agent_helpers.py](tests/unit/test_copilot_agent_helpers.py)
- [tests/unit/test_copilot_build_test_outcome.py](tests/unit/test_copilot_build_test_outcome.py)
- [tests/unit/test_copilot_code_block_persist_seam.py](tests/unit/test_copilot_code_block_persist_seam.py)
- [tests/unit/test_copilot_code_block_synthesis.py](tests/unit/test_copilot_code_block_synthesis.py)
- [tests/unit/test_copilot_completion_criteria_lifecycle.py](tests/unit/test_copilot_completion_criteria_lifecycle.py)
- [tests/unit/test_copilot_completion_verification.py](tests/unit/test_copilot_completion_verification.py)
- [tests/unit/test_copilot_enforcement_pruning.py](tests/unit/test_copilot_enforcement_pruning.py)
- [tests/unit/test_copilot_hooks.py](tests/unit/test_copilot_hooks.py)
- [tests/unit/test_copilot_scout_act_observe.py](tests/unit/test_copilot_scout_act_observe.py)
- [tests/unit/test_copilot_watchdog.py](tests/unit/test_copilot_watchdog.py)
- [tests/unit/test_download_dir_rebind.py](tests/unit/test_download_dir_rebind.py)
- [tests/unit/test_download_file_action_handler.py](tests/unit/test_download_file_action_handler.py)
- [tests/unit/test_hydrate_action_resilience.py](tests/unit/test_hydrate_action_resilience.py)
- [tests/unit/test_read_blob_url_bytes.py](tests/unit/test_read_blob_url_bytes.py)
- [tests/unit/test_real_browser_manager.py](tests/unit/test_real_browser_manager.py)
- [tests/unit/test_real_browser_state_reload.py](tests/unit/test_real_browser_state_reload.py)
- [tests/unit/test_remote_cdp_driver_release.py](tests/unit/test_remote_cdp_driver_release.py)
- [tests/unit/test_run_sdk_action_failures.py](tests/unit/test_run_sdk_action_failures.py)
- [tests/unit/test_script_skyvern_page.py](tests/unit/test_script_skyvern_page.py)
- [tests/unit/test_workflow_run_context_eviction.py](tests/unit/test_workflow_run_context_eviction.py)

</details>




This page provides a comprehensive glossary of technical terms, domain-specific jargon, and internal concepts used throughout the Skyvern codebase. It is intended to help onboarding engineers navigate the system and understand the relationships between high-level concepts and their implementation in code.

## Core Concepts

### ForgeAgent
The central execution engine responsible for running the main autonomous agent loop. It takes a `Task` input representing a browser automation task and drives the lifecycle from page scraping, LLM action generation, to action execution on the browser until the completion condition is met.

- **Implementation**: `ForgeAgent` class in [skyvern/forge/agent.py:144-221]()  
- **Data flow**: The `start()` method initiates the agent loop, calling `_run_loop()` which:
  - Scrapes the current page DOM into a `ScrapedPage`.
  - Calls the LLM with the current context and page state.
  - Parses and executes LLM-suggested actions through various handlers.
  - Continues until the task completes, fails, or exceeds retry/time limits.
- Manages transient failures, speculative task planning, and step state transitions.

### Workflow Run
Encapsulates a full execution instance of a structured automation workflow. A workflow run consists of multiple blocks and orchestrates control flow across them, including loops, conditionals, and tasks.

- **Implementation**: `WorkflowRun` model in [skyvern/forge/sdk/workflow/models/workflow.py:176-176]()
- **Management**: The `WorkflowService` manages workflow runs, loading and executing blocks via an asynchronous executor ([skyvern/forge/sdk/workflow/service.py:242-361]()).
- Supports parameter substitution, context propagation, tagging, and artifact collection.

### Block
The smallest unit of execution within a workflow, representing distinct operations such as navigation steps, AI tasks, condition evaluation, and looping.

- **Base Class**: `Block` in [skyvern/forge/sdk/workflow/models/block.py:112-113]()  
- **Types**:
  - `TaskBlock`: Standard AI-driven task block ([skyvern/forge/sdk/workflow/models/block.py:180-180]())
  - `ForLoopBlock`: Controls repeated execution over collections ([skyvern/forge/sdk/workflow/models/block.py:209-209]())
  - `ConditionalBlock`: Supports conditional branching ([skyvern/forge/sdk/workflow/models/block.py:201-201]())
  - Other specialized blocks: `FileParserBlock`, `NavigationBlock`, `CodeBlock`, `ValidationBlock`, etc.
- Implements execution via `execute()` method integrating with the execution context and capturing outputs/results.

### SKYVERN_ID
A custom unique identifier attribute injected into the target webpage DOM elements to enable stable tracking and interaction across scrapes and UI automation steps.

- **Definition**: The constant `SKYVERN_ID_ATTR` ([skyvern/webeye/actions/handler.py:35-35]())
- **Injection and Use**: This attribute helps disambiguate elements via the scraping and element identification system, used by the `ActionHandler` to reliably target elements ([skyvern/webeye/actions/handler.py:135-170]()).
- Facilitates AI-enhanced element selection and error recovery in scripts to improve robustness against DOM changes.

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **CDP** | Chrome DevTools Protocol. Interface used for low-level browser control and event interception by Playwright or remote browsers. | [skyvern/config.py:94-94]() |
| **TOTP** | Time-based One-Time Password. Used for handling two-factor authentication within automation flows (e.g., email or SMS verification codes). | [skyvern/forge/agent.py:121-140]() |
| **WPID** | Workflow Permanent ID. A stable version-independent identifier for workflows enabling long-term referencing and version management. | [skyvern/forge/sdk/db/models.py:67-67]() |
| **VNC** | Virtual Network Computing. A protocol used for streaming the browser view remotely to the frontend UI. | [skyvern/config.py:146-146]() |
| **HAR** | HTTP Archive. A format for logging network traffic; Skyvern collects HAR files as debugging artifacts during runs. | [skyvern/config.py:98-98]() |
| **LLM** | Large Language Model. The AI used for natural language planning, action decoding, and reasoning, from providers like OpenAI, Anthropic, Gemini, or custom models. | [skyvern/forge/sdk/api/llm/api_handler_factory.py:31-31]() |
| **AI Suggestions** | Intermediate outputs generated by AI urging next steps/actions in workflows or tasks. | [skyvern/forge/sdk/schemas/ai_suggestions.py:15-15]() |
| **Copilot** | AI assistant subsystem that helps compose, test, and fix workflows interactively with the assistance of generative AI. | [skyvern/forge/sdk/copilot/agent.py:1-50]() |

---

## Domain Concepts

### Scraping Hierarchy
Skyvern produces multiple DOM tree representations to provide the LLM with contextual webpage information:

1. **Interactable Tree:** Includes only elements the user can interact with (buttons, inputs, links). This reduces noise and focuses AI attention.  
2. **Lean HTML:** A minimal, compressed HTML representation removing non-essential tags like scripts and styles.  
3. **Enriched Tree:** A semantic augmentation that adds attributes describing element roles and relationships.  

- **Implementation:** Core logic resides in `domUtils.js` for scraping and rect calculations ([skyvern/webeye/scraper/domUtils.js:94-224]()).
- The trees are constructed and transformed in `ScrapedPage` ([skyvern/webeye/scraper/scraped_page.py:165-220]()).

### Action Parsing
The process of converting raw LLM natural language outputs into typed, executable `Action` objects for UI interaction or navigation.

- **Function:** `parse_actions()` in [skyvern/webeye/actions/parse_actions.py:158-206]() is the entry point for decoding LLM responses.
- Multiple parsers handle model-specific response formats (Anthropic, OpenAI, UI-Tars).
- Converts extracted instructions to `Action` subclasses like `ClickAction`, `InputTextAction`, `DownloadFileAction`, etc.

### Credential Management
Mechanism to securely inject and manage secrets during a workflow run, enabling interactions that require authentication, 2FA, or accessing external services.

- **Vault Providers Supported:**
  - Bitwarden ([skyvern/forge/sdk/services/bitwarden.py:84-120]())
  - 1Password and Azure Vault ([skyvern/forge/sdk/services/credentials.py:80-130]())
- **Parameters:** Credentials are represented using `CredentialParameter` models, which abstract vault-specific data ([skyvern/forge/sdk/workflow/models/parameter.py:100-120]()).
- **Fallback and selection strategies** facilitate automated retries and optimal credential assignment ([skyvern/forge/sdk/workflow/credential_selection.py:10-60]()).

### Artifact Collection
Skyvern collects various artifacts during task and workflow runs to enable debugging, auditing, and results analysis.

- **Artifact Types:** Include screenshots, video recordings, network HAR logs, LLM prompt data, and more.  
- **Model:** `Artifact` in [skyvern/forge/sdk/artifact/models.py:55-80]() describes artifact metadata including type and storage info.  
- **Storage:** Artifact storage is abstracted and supports local files, AWS S3, and Azure Blob Storage ([skyvern/forge/sdk/artifact/storage/base.py:30-90]()).
- Signed URL generation secures artifact access and sharing ([skyvern/forge/sdk/artifact/signing.py:20-70]()).

---

## Database Entities

Skyvern uses SQLAlchemy models to store persistent state and coordinate between workflows, tasks, and runs.

| Model | Purpose | Code Pointer |
| :--- | :--- | :--- |
| `TaskModel` | Represents a single autonomous agent task. Tracks status, URLs, extracted data, retries, and run association. | [skyvern/forge/sdk/db/models.py:90-155]() |
| `StepModel` | Represents an individual execution step within a task, storing outputs, token usage, and status. | [skyvern/forge/sdk/db/models.py:156-182]() |
| `WorkflowRunModel` | Stores a complete workflow execution instance, along with status and execution parameters. | [skyvern/forge/sdk/db/models.py:68-90]() |
| `ArtifactModel` | Manages records of generated files (screenshots, videos, HARs) linked to runs or steps. | [skyvern/forge/sdk/db/models.py:29-55]() |
| `OrganizationModel` | Represents an organization owning workflows, tasks, and credentials in the system. | [skyvern/forge/sdk/db/models.py:188-265]() |

---

## System Architecture Diagrams

### Natural Language to Code: Task Execution
Mapping from a user's natural language task goal to the main code entities handling the request and execution.

```mermaid
graph TD
    User["User Goal (Natural Language)"] -->|API Call| API["/v1/run/tasks (routes/agent_protocol.py)"]
    API --> TM["TaskModel (db/models.py)"]
    TM --> Agent["ForgeAgent (forge/agent.py)"]
    Agent --> Scraper["ScrapedPage (webeye/scraper/scraped_page.py)"]
    Scraper --> DOM["domUtils.js (webeye/scraper/domUtils.js)"]
    Agent --> LLM["LLMAPIHandler (forge/sdk/api/llm/api_handler.py)"]
    LLM --> ActionObj["Action Objects (webeye/actions/actions.py)"]
    ActionObj --> Handler["ActionHandler (webeye/actions/handler.py)"]
    Handler --> Playwright["Playwright (browser interaction)"]
```
**Sources**: [skyvern/forge/sdk/routes/agent_protocol.py:102-118](), [skyvern/forge/agent.py:140-220](), [skyvern/webeye/actions/handler.py:150-170](), [skyvern/webeye/scraper/domUtils.js:10-227]().

### Natural Language to Code: Workflow Orchestration
The flow from a high-level workflow definition to its execution of internal blocks via orchestrated async execution and context management.

```mermaid
graph LR
    YAML["Workflow YAML Definition"] -->|Parsing| Converter["convert_workflow_definition (workflow_definition_converter.py)"]
    Converter --> Service["WorkflowService (forge/sdk/workflow/service.py)"]
    Service --> WR["WorkflowRun (workflow/models/workflow.py)"]
    WR --> Executor["AsyncExecutor (executor/async_executor.py)"]
    Executor --> Block["Block.execute() (workflow/models/block.py)"]
    Block --> Context["WorkflowRunContext (workflow/context_manager.py)"]
```
**Sources**: [skyvern/forge/sdk/workflow/service.py:240-360](), [skyvern/forge/sdk/workflow/models/block.py:110-150](), [skyvern/forge/sdk/workflow/context_manager.py:90-110]().

---

## Further Reading

- **ForgeAgent**: Deep dive into task steps, speculative planning, and action routing in [skyvern/forge/agent.py]()  
- **Workflow System**: Workflow model schemas, block type system, execution orchestration in [skyvern/forge/sdk/workflow/service.py]() and [skyvern/forge/sdk/workflow/models/block.py]()  
- **Browser Interaction**: Webeye action types, handlers, and scraping in [skyvern/webeye/actions/](), [skyvern/webeye/scraper/]()  
- **LLM Integration**: Multi-provider LLM registry, API handlers, custom models, and routing in [skyvern/forge/sdk/api/llm/api_handler_factory.py]() and [skyvern/forge/sdk/api/llm/config_registry.py]()  
- **Credential and Secret Management**: Vault integrations and parameter usage in [skyvern/forge/sdk/services/bitwarden.py](), [skyvern/forge/sdk/services/credentials.py]()  
- **Artifacts**: Artifact models, storage, and signing in [skyvern/forge/sdk/artifact/models.py](), [skyvern/forge/sdk/artifact/storage/base.py]()  

---

**Sources:**  
[skyvern/forge/agent.py:140-221](), [skyvern/forge/sdk/workflow/models/workflow.py:170-180](), [skyvern/forge/sdk/workflow/service.py:240-360](), [skyvern/forge/sdk/workflow/models/block.py:100-150](), [skyvern/webeye/actions/handler.py:30-170](), [skyvern/webeye/scraper/domUtils.js:8-228](), [skyvern/forge/sdk/api/llm/api_handler_factory.py:1-180](), [skyvern/forge/sdk/api/llm/config_registry.py:70-180](), [skyvern/forge/sdk/db/models.py:1-182](), [skyvern/forge/sdk/artifact/models.py:35-80]()