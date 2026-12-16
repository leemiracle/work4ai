<!-- source: DeepWiki mcp.deepwiki.com · repo Skyvern-AI/skyvern · page 8 API and Integration · fetched 2026-11-19 -->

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

