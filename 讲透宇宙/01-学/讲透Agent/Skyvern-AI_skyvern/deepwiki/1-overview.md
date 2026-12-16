<!-- source: DeepWiki mcp.deepwiki.com · repo Skyvern-AI/skyvern · page 1 Overview · fetched 2026-11-13 -->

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

