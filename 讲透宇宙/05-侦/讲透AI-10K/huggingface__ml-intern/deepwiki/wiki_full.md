# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [agent/README.md](agent/README.md)
- [agent/core/__init__.py](agent/core/__init__.py)
- [configs/cli_agent_config.json](configs/cli_agent_config.json)
- [configs/frontend_agent_config.json](configs/frontend_agent_config.json)
- [tests/unit/test_cli_local_models.py](tests/unit/test_cli_local_models.py)

</details>



The `ml-intern` project is an autonomous machine learning engineering agent designed to research, implement, and ship high-quality ML code within the Hugging Face ecosystem. It provides deep integration with Hugging Face services—including Hub repositories, datasets, documentation, and cloud compute (HF Jobs)—to provide a "hands-on" engineering experience. [README.md:4]()

> [!IMPORTANT]
> **This repo is archived.** ML Intern has now moved to [HuggingChat](https://huggingface.co/chat/?mode=ml-intern), and you can use it there. [README.md:1-2]()

The system is built on an asynchronous, queue-based architecture that supports both a terminal-based CLI and a React-powered web interface. [agent/README.md:7-11]()

Sources: [README.md:1-4](), [agent/README.md:7-11]()

## System Purpose and Scope

`ml-intern` bridges the gap between high-level ML requests and low-level implementation. It is designed to autonomously handle the full lifecycle of an ML task:
1. **Research**: Exploring current documentation and papers using specialized tools.
2. **Plan**: Breaking down tasks and verifying resource availability (models, datasets, hardware).
3. **Implement**: Executing Python scripts or Docker containers on local or cloud infrastructure. [README.md:4]()

For installation, environment setup, and running the agent for the first time in both CLI and web modes, see [Getting Started](#1.1).

Sources: [README.md:4](), [agent/README.md:1-21]()

## High-Level Architecture

The system operates using a producer-consumer pattern. User inputs (submissions) are placed into a `submission_queue`, processed by the agent core via `agent_loop.py`, and resulting state changes or logs are emitted via an `event_queue` for the UI to render. [agent/README.md:7-11](), [agent/README.md:16-17]()

### Component Interaction Diagram
The following diagram illustrates how the core Python entities manage the flow from user input to tool execution, bridging Natural Language Space to Code Entity Space.

**Agent Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Prompt / CLI Input"]
        B["Web Frontend (React)"]
    end

    subgraph "Code Entity Space"
        C["cli() / submission_loop (agent/agent_loop.py)"]
        D["Handlers.run_agent (agent/agent_loop.py)"]
        E["ContextManager (agent/context_manager/manager.py)"]
        F["ToolRouter (agent/core/tools.py)"]
    end

    subgraph "Hugging Face Ecosystem"
        G["HF Hub (Models/Datasets)"]
        H["HF Jobs (Compute)"]
        I["HF Spaces (Sandbox)"]
    end

    A -->|enqueue| C
    B -->|enqueue| C
    C -->|dispatch| D
    D -->|manage history| E
    D -->|execute| F
    F -->|API calls| G
    F -->|submit| H
    F -->|provision| I
```
Sources: [agent/README.md:7-11](), [agent/README.md:16-21](), [agent/core/__init__.py:6-12]()

For a deep dive into the end-to-end data flow, producer-consumer queue pattern, event types, and deployment modes, see [System Architecture](#1.2).

Sources: [agent/README.md:7-11](), [agent/README.md:16-21](), [agent/core/__init__.py:6-12]()

## Dual Interface Support

The project is interface-agnostic, supporting two primary modes of operation:

### 1. CLI Interface
The CLI provides a rich terminal experience. It supports:
* **Interactive Mode**: A chat environment with slash commands (e.g., `/undo`, `/model`, `/share-traces`). [README.md:4](), [README.md:4]()
* **Headless Mode**: Single-prompt execution for automated workflows. [README.md:4]()
* **Local vs Sandbox**: Can run tools locally or in a remote HF Space sandbox via `--sandbox-tools`. [README.md:4]()

### 2. Web Interface
The web interface consists of a FastAPI backend and a React frontend. [AGENTS.md:5-9]()
* **Backend**: Manages `AgentSession` instances and provides SSE (Server-Sent Events) for real-time streaming. [agent/README.md:17-17]()
* **Frontend**: A modern UI featuring hardware pricing, code editors, and visual plan tracking. [AGENTS.md:5-7]()

Sources: [README.md:4](), [AGENTS.md:5-9](), [agent/README.md:21]()

## Core Subsystems

| Subsystem | Primary Responsibility | Key Code Entities |
| :--- | :--- | :--- |
| **Agent Core** | Orchestrates the LLM loop, manages state, and executes tool calls. | `agent_loop.py`, `session.py` [agent/README.md:16-17]() |
| **Context Manager** | Maintains conversation history and assembles system prompts. | `context_manager/` [agent/README.md:19-19]() |
| **Tool System** | Routes agent requests to built-in tools or MCP servers. | `ToolRouter`, `create_builtin_tools` [agent/core/__init__.py:6-7]() |

### Tool Execution Flow
The agent interacts with the environment through a `ToolRouter` which maps LLM `tool_calls` to Python functions.

**Tool Call Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        A["LLM Response (litellm.acompletion)"]
    end

    subgraph "Code Entity Space"
        B["ToolSpec (agent/core/tools.py)"]
        C["ToolRouter.execute_tool"]
        D["create_builtin_tools (agent/core/tools.py)"]
    end

    A -->|JSON tool_call| C
    C -->|lookup| B
    B -->|call| D
```
Sources: [agent/core/__init__.py:6-12](), [agent/README.md:18-18]()

## Ecosystem Integration
`ml-intern` is optimized for the Hugging Face platform:
* **HF Jobs**: Tools to submit training tasks to cloud infrastructure. [README.md:4]()
* **Sandbox**: Provisioning ephemeral HF Spaces for isolated execution. [README.md:4]()
* **Trace Sharing**: Auto-uploading session trajectories to private HF datasets (e.g., `ml-intern-sessions`) for viewing in the Agent Trace Viewer. [README.md:4](), [configs/cli_agent_config.json:4-6]()
* **MCP**: Integration with `hf-mcp-server` for extended capabilities. [configs/cli_agent_config.json:16-21]()
* **Model Routing**: Defaulting to models like `GLM-5.2` via HF Inference Providers. [configs/cli_agent_config.json:2](), [tests/unit/test_cli_local_models.py:42-45]()

Sources: [README.md:4](), [configs/cli_agent_config.json:1-22](), [tests/unit/test_cli_local_models.py:42-45]()

## Project Status and Retirement

As noted in the repository archival notice, development has concluded and the project has transitioned to HuggingChat [README.md:1-2](). The hosted Space runs a retirement page via `backend/retired_main.py` [AGENTS.md:7](), while CLI workflows remain available locally. For details on the retirement path, archived code paths, and test coverage, see [Project Status and Retirement](#1.3).

Sources: [README.md:1-4](), [AGENTS.md:7]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [agent/config.py](agent/config.py)
- [configs/__init__.py](configs/__init__.py)
- [configs/cli_agent_config.json](configs/cli_agent_config.json)
- [pyproject.toml](pyproject.toml)
- [tests/unit/test_cli_local_models.py](tests/unit/test_cli_local_models.py)
- [uv.lock](uv.lock)

</details>



This page covers installation, environment setup, configuration, and running the `ml-intern` agent for the first time across both CLI and web modes. Note that the repository is officially archived [README.md:2-2](), but local execution and development follow the structured setup detailed below.

---

## 1. Prerequisites and Installation

The project relies on `uv` for package management and requires Python 3.11 or higher [pyproject.toml:6-6](), with containerized deployments utilizing Python 3.12.

### Dependency Management
Dependencies are declared in `pyproject.toml` and locked via `uv.lock` [pyproject.toml:1-55](), [uv.lock:1-3]():
- **Core Dependencies**: Includes `litellm` for model execution, `huggingface-hub` for Hub interactions, `fastmcp` for Model Context Protocol integration, and `rich` for terminal UI components [pyproject.toml:8-32]().
- **Optional Groups**: The `eval` group includes `inspect-ai` and `pandas` [pyproject.toml:37-42](), while the `dev` group includes `pytest` and `ruff` [pyproject.toml:45-49]().

### Setup Procedure
1. Initialize the workspace and install dependencies using the frozen lockfile: `uv sync --frozen`.
2. Install the package in editable mode with script entrypoints mapped via `[project.scripts]` to `agent.main:cli` [pyproject.toml:56-57]().

**Code Entity Relationship: Dependency Resolution & Installation**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Package Requirements"]
        B["CLI Script Mapping"]
        C["Container Runtime"]
    end

    subgraph "Code Entity Space"
        D["pyproject.toml"]
        E["uv.lock"]
        F["agent.main:cli"]
        G["Dockerfile"]
    end

    A --> D
    A --> E
    D -- "project.scripts" --> F
    C --> G
    G -- "uv sync" --> E
```

Sources: [pyproject.toml:1-62](), [uv.lock:1-7](), [Dockerfile:1-30]()

---

## 2. Environment Configuration

Configuration values are resolved via environment variables, JSON config files, and the `Config` Pydantic model defined in `agent/config.py` [agent/config.py:23-60]().

### Configuration Files and Defaults
The default configuration is shipped with the package at `configs/cli_agent_config.json` [configs/cli_agent_config.json:1-22](). User overrides are loaded from `~/.config/ml-intern/cli_agent_config.json` or the path specified in `ML_INTERN_CLI_CONFIG` [agent/config.py:62-65]().

The configuration loading utility `_load_user_config` merges default settings with user files [agent/config.py:91-103](), while `substitute_env_vars` handles variable interpolation supporting both required `${VAR_NAME}` and optional `${VAR_NAME:-default}` syntaxes [agent/config.py:163-190]().

### Slack Integration Defaults
When `SLACK_BOT_TOKEN` and `SLACK_CHANNEL_ID` environment variables are present, `apply_slack_user_defaults` automatically injects a default Slack destination and configures event broadcasting for errors and turn completions [agent/config.py:125-160]().

Sources: [agent/config.py:23-190](), [configs/cli_agent_config.json:1-22]()

---

## 3. Running the Agent: CLI and Web Modes

### CLI Mode
The command-line interface entrypoint `ml-intern` invokes `agent.main:cli` [pyproject.toml:56-57](). 
- **Local Models**: Local backends are supported via prefixes such as `ollama/`, `vllm/`, `lm_studio/`, and `llamacpp/` [tests/unit/test_cli_local_models.py:9-14](). Helpers like `is_local_model_id` and `model_switcher` validate model strings and bypass Hugging Face Router specific checks for local endpoints [tests/unit/test_cli_local_models.py:5-20]().
- **Default Model**: The CLI configuration defaults to `zai-org/GLM-5.2:novita` [configs/cli_agent_config.json:2-2](), [tests/unit/test_cli_local_models.py:42-46]().

### Web Mode
The web interface consists of a FastAPI backend and a React frontend. The application can be packaged via the `Dockerfile` [Dockerfile:1-30](), which builds the static frontend assets and initializes the Python execution environment with `uv`.

**Data Flow: Agent Configuration & Initialization**

```mermaid
graph TD
    subgraph "Natural Language Space"
        H["Configuration Resolution"]
        I["Environment Loading"]
    end

    subgraph "Code Entity Space"
        J["agent.config:Config"]
        K["agent.config:_load_user_config"]
        L["agent.config:substitute_env_vars"]
        M["configs/cli_agent_config.json"]
        N["agent.main:cli"]
    end

    H --> K
    K -- "Loads JSON" --> M
    K -- "Interpolates" --> L
    L --> J
    J --> N
```

Sources: [agent/config.py:23-103](), [configs/cli_agent_config.json:1-22](), [tests/unit/test_cli_local_models.py:1-46](), [Dockerfile:1-30]()

---

## 4. Key Configuration Parameters

The `Config` class exposes the following core parameters governing agent execution:

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `model_name` | `str` | `"zai-org/GLM-5.2:novita"` | Default LLM model identifier for `litellm` [agent/config.py:26-26](), [configs/cli_agent_config.json:2-2]() |
| `yolo_mode` | `bool` | `false` | Disables tool confirmation prompts when enabled [agent/config.py:43-43]() |
| `max_iterations` | `int` | `300` | Safety limit on LLM interaction loops per turn [agent/config.py:44-44]() |
| `tool_runtime` | `Literal` | `"local"` | Execution environment runtime mode (`"local"` or `"sandbox"`) [agent/config.py:49-49]() |
| `reasoning_effort` | `str \| None` | `"high"` | Target reasoning depth ceiling for reasoning-capable models [agent/config.py:58-58]() |
| `share_traces` | `bool` | `true` | Automatically synchronizes session traces to a private HF dataset [agent/config.py:35-35]() |
| `heartbeat_interval_s`| `int` | `60` | Periodic state save frequency during long-running turns [agent/config.py:42-42]() |

Sources: [agent/config.py:23-60](), [configs/cli_agent_config.json:1-22]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/context_manager/manager.py](agent/context_manager/manager.py)
- [agent/core/agent_loop.py](agent/core/agent_loop.py)
- [agent/core/session.py](agent/core/session.py)
- [agent/main.py](agent/main.py)
- [backend/session_manager.py](backend/session_manager.py)

</details>



The purpose and scope of this page is to document the end-to-end system architecture of `ml-intern`. It covers how user messages flow from the CLI or Web UI through the backend, into the agent execution loop, through tool execution, and back. It details the producer-consumer queue pattern, typed event streams, and the differences between CLI and Web deployment modes.

## End-to-End Data Flow

The lifecycle of a user interaction follows a specific path through the system's layers. Whether originating from the terminal or a browser, every message is transformed into an `Operation` or `Submission` and processed by a persistent agent loop.

### 1. Message Ingress
*   **CLI Mode**: The `cli()` and `main()` entrypoints capture user text or slash commands [agent/main.py](). In interactive mode, user input is wrapped in an `Operation` with `OpType.USER_INPUT` and placed into the session's `submission_queue` [agent/main.py](), [agent/core/session.py:80-88]().
*   **Web Mode**: The FastAPI backend receives a POST request at `/api/chat/{session_id}` [backend/session_manager.py](). The `SessionManager` translates this into a `Submission` object and pushes it to the specific session's `submission_queue` [backend/session_manager.py:58-63]().

### 2. The Producer-Consumer Queue
The system relies on two primary queues per session:
1.  **Submission Queue**: A consumer loop (`submission_loop`) in `agent_loop.py` waits for new tasks such as `USER_INPUT`, `EXEC_APPROVAL`, `UNDO`, or `SHUTDOWN` [agent/core/agent_loop.py](), [agent/core/session.py:80-88]().
2.  **Event Queue**: The agent pushes status updates—including LLM chunks, tool logs, and errors—into this queue as `Event` objects for the UI to consume [agent/core/session.py:90-95](), [agent/core/session.py:144]().

### 3. Agent Execution Loop
Once a submission is dequeued, `process_submission` dispatches the work to `Handlers.run_agent` [agent/core/agent_loop.py](). This triggers the core agentic cycle:
*   **Context Assembly**: The `ContextManager` gathers history and system prompts, ensuring the prompt fits within model limits (`model_max_tokens`) [agent/context_manager/manager.py](), [agent/core/session.py:134-143]().
*   **LLM Inference**: The agent calls `litellm.acompletion` to generate a response or tool calls [agent/core/agent_loop.py:13-17]().
*   **Tool Execution**: If the LLM requests a tool, the `ToolRouter` dispatches the call [agent/core/tools.py]().

### 4. Event Return Path
*   **CLI**: A dedicated event listener task polls the `event_queue` and renders updates to the terminal using `Rich` components like `print_markdown` or typewriter effects [agent/main.py:37-54]().
*   **Web**: An `EventBroadcaster` reads the `event_queue` and fans out the data to Server-Sent Events (SSE) subscribers via the `/api/chat/{session_id}` SSE stream [backend/session_manager.py:68-107]().

### System Component Overview
The following diagram bridges the Natural Language space (User/LLM) with the Code Entity space (Classes/Functions).

**Diagram: Request-Response Lifecycle**
```mermaid
graph TD
    subgraph "UserInterfaceSpace"
        CLI["CLI (agent/main.py)"]
        WebUI["WebFrontend (React)"]
    end

    subgraph "BackendSpace"
        FastAPI["FastAPI (backend/session_manager.py)"]
        SM["SessionManager (backend/session_manager.py)"]
        EB["EventBroadcaster (backend/session_manager.py)"]
    end

    subgraph "AgentCoreSpace"
        SubQ[("submission_queue")]
        EvQ[("event_queue")]
        Loop["submission_loop (agent/core/agent_loop.py)"]
        Proc["process_submission (agent/core/agent_loop.py)"]
        CM["ContextManager (agent/context_manager/manager.py)"]
        TR["ToolRouter (agent/core/tools.py)"]
        SESS["Session (agent/core/session.py)"]
    end

    CLI -- "OpType" --> SubQ
    WebUI -- "HTTP POST /api/chat" --> FastAPI
    FastAPI -- "Submission" --> SM
    SM -- "put()" --> SubQ

    SubQ -- "get()" --> Loop
    Loop --> Proc
    Proc --> CM
    Proc --> TR
    Proc --> SESS
    
    SESS -- "send_event()" --> EvQ
    EvQ -- "get()" --> EB
    EvQ -- "get()" --> CLI
    EB -- "SSE Stream" --> WebUI
```
Sources: [agent/core/agent_loop.py](), [backend/session_manager.py:68-107](), [agent/main.py:27-54](), [agent/core/session.py:80-144]()

---

## Deployment Modes

The system architecture supports two distinct deployment patterns, sharing core logic but differing in environment configuration and session handling.

| Feature | CLI Mode (`agent/main.py`) | Web Mode (`backend/session_manager.py`) |
| :--- | :--- | :--- |
| **Session Lifecycle** | Single session per process. | Multi-session (`MAX_SESSIONS=200`) [backend/session_manager.py:186](). |
| **Authentication** | Local `.env` or CLI prompt [agent/main.py:170-201](). | HF OAuth 2.0 via auth router [backend/session_manager.py:119](). |
| **Tool Runtime** | Defaults to `local` filesystem [agent/main.py:65-68](). | Defaults to `sandbox` (HF Spaces) [agent/core/session.py:148-152](). |
| **Communication** | Direct `asyncio.Queue` polling. | FastAPI + SSE Broadcaster [backend/session_manager.py:68-107](). |
| **Trace Uploads** | Auto-uploaded to private dataset [agent/core/session.py:171-175](). | Hourly KPI rollups and usage tracking [backend/session_manager.py:134-148](). |

### Web Mode: Multi-Session Management
In Web mode, the `SessionManager` acts as the orchestrator. It manages concurrent `AgentSession` instances, tracks idle timeouts via the idle reaper, and handles thread-pool isolation for blocking initialization tasks [backend/session_manager.py:110-156]().

**Diagram: Session Initialization and Tool Dispatch**
```mermaid
sequenceDiagram
    participant U as "UserWeb"
    participant SM as "SessionManager"
    participant AS as "AgentSession"
    participant AL as "agent_loop.py"
    participant TR as "ToolRouter"

    U->>SM: "POST /api/sessions"
    Note over SM: "Initialize AgentSession"
    SM->>TR: "new ToolRouter"
    SM->>AS: "AgentSession(session_id, session)"
    SM-->>U: "session_id"
    U->>SM: "POST /api/chat (message)"
    SM->>AL: "submission_queue.put(Submission)"
    AL->>TR: "dispatch_tool_call"
    TR-->>AL: "ToolOutput"
    AL-->>U: "SSE Event (tool_output)"
```
Sources: [backend/session_manager.py:110-156](), [agent/core/agent_loop.py](), [agent/core/session.py:97-144]()

---

## Event Types and Schema

The communication between the agent and the UI is strictly typed via the `Event` dataclass [agent/core/session.py:90-95](). Key event types used to drive the UI include:

*   **`assistant_chunk`**: Incremental LLM text chunks for streaming typewriter effects [agent/core/agent_loop.py]().
*   **`tool_call`**: Notifies the UI that a tool has been invoked [agent/core/agent_loop.py]().
*   **`approval_required`**: Pauses the loop and waits for user confirmation for sensitive operations (e.g., sandbox execution, job submissions) [agent/core/agent_loop.py:151]().
*   **`tool_log`**: Streams real-time stdout/stderr logs from running tools [agent/core/agent_loop.py]().
*   **`compacted`**: Sent when the `ContextManager` truncates or summarizes history to fit within the model token window [agent/context_manager/manager.py:77-128]().
*   **`turn_complete`**: Signal that the agent has finished its current task and is yielding control back to the user [agent/core/agent_loop.py]().

Sources: [agent/core/session.py:90-95](), [agent/core/agent_loop.py](), [agent/context_manager/manager.py:77-128]()

---

## Producer-Consumer Implementation Details

The `submission_loop` runs indefinitely per session, consuming `Submission` items from the `submission_queue` [agent/core/agent_loop.py]().

1.  **Operation Dispatch**: Handles operations such as `USER_INPUT`, `EXEC_APPROVAL`, `UNDO`, `COMPACT`, and `SHUTDOWN` using `OpType` [agent/core/session.py:80-88]().
2.  **Concurrency & Cancellation**: Processes one submission at a time to maintain conversational consistency, supporting asynchronous cancellation via `self._cancelled` [agent/core/session.py:150]().
3.  **Approval Gates**: When an approval is triggered, the agent yields execution until an `EXEC_APPROVAL` submission arrives [agent/core/agent_loop.py:151]().
4.  **Trajectory & Persistence**: Maintains session logs (`logged_events`) and integrates with background persistence mechanisms [agent/core/session.py:171-180]().

Sources: [agent/core/agent_loop.py](), [agent/core/session.py:80-180]()

---

# Page: Project Status and Retirement

# Project Status and Retirement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/assets/ml-intern-retirement.jpg](.github/assets/ml-intern-retirement.jpg)
- [Dockerfile](Dockerfile)
- [README_old.md](README_old.md)
- [backend/retired_main.py](backend/retired_main.py)
- [backend/start.sh](backend/start.sh)
- [frontend/src/App.tsx](frontend/src/App.tsx)
- [frontend/src/components/RetirementPage.tsx](frontend/src/components/RetirementPage.tsx)
- [tests/unit/test_retired_web_app.py](tests/unit/test_retired_web_app.py)

</details>



## Purpose and Scope

This document details the archival of the `ml-intern` codebase, the retirement path of the hosted web application, and the architectural shift implemented across backend entrypoints, frontend components, and test suites. It defines what functionality remains locally runnable (via the command-line interface) versus what has been permanently deprecated in favor of [HuggingChat](https://huggingface.co/chat/).

Sources: `[README_old.md:1-188]()`, `[backend/retired_main.py:1-42]()`, `[frontend/src/components/RetirementPage.tsx:1-121]()`, `[tests/unit/test_retired_web_app.py:1-50]()`

---

## Repository Archival and README Notice

The `ml-intern` repository is officially archived and maintained strictly for historical reference. No active bug fixes, security patches, or feature updates are provided. The repository root displays a prominent archival warning informing users that both the hosted web application and the `ml-intern` CLI have been deprecated, directing users to transition to HuggingChat `[README_old.md:1-5]`.

Sources: `[README_old.md:1-188]()`

---

## Hosted Web Application Retirement Architecture

To cleanly transition users away from the hosted web application while preserving Space health checks and operational stability on Hugging Face Spaces, the backend entrypoint and frontend UI were replaced with dedicated retirement modules.

### Backend Retirement Entrypoint (`retired_main.py`)

The original FastAPI application routers (session management, chat SSE streams, authentication, and LLM health checks) have been removed from the hosted deployment path. In their place, `backend/retired_main.py` defines a minimal FastAPI instance via `create_app()` `[backend/retired_main.py:12-20]`.

- **Health Check Route**: The endpoint `GET /api` returns a static status dictionary indicating that the application is retired and pointing users to `HUGGINGCHAT_URL` (`https://huggingface.co/chat/`) `[backend/retired_main.py:22-29]`.
- **Static Asset Mounting**: If the static frontend build directory exists, `retired_main.py` mounts `StaticFiles(directory=str(static_path), html=True)` on the root path `/` *after* registering the `/api` route, ensuring health checks remain reachable without exposing application routes `[backend/retired_main.py:31-37]`.
- **Server Startup Script**: `backend/start.sh` invokes `uvicorn retired_main:app --host 0.0.0.0 --port 7860` [backend/start.sh:9](), handling container restart idempotency gracefully by exiting with code `0` on port binding collisions `[backend/start.sh:10-16]`.

```mermaid
title "Hosted Web Application Retirement Architecture"
graph TD
    User["User Request"] -->|HTTP /api| FastAPIApp["FastAPI app (backend/retired_main.py)"]
    FastAPIApp -->|GET /api| StatusRoute["retirement_status() -> dict"]
    User -->|HTTP /| StaticMount["StaticFiles Mount (static/)"]
    StaticMount -->|Serve UI| RetPage["RetirementPage.tsx"]
    
    subgraph "Deployment Runtime"
        Docker["Dockerfile"] -->|CMD| StartScript["backend/start.sh"]
        StartScript -->|Executes| Uvicorn["uvicorn retired_main:app"]
    end
```

Sources: `[backend/retired_main.py:1-43]`, `[backend/start.sh:1-17]`, `[Dockerfile:1-60]`

### Frontend Retirement UI (`RetirementPage.tsx`)

The React application entrypoint (`frontend/src/App.tsx`) renders the `RetirementPage` component exclusively `[frontend/src/App.tsx:1-8]`. 

- **Component Design**: `RetirementPage.tsx` constructs a centralized Material-UI (`@mui/material`) card layout featuring the Smolagents asset graphic (`/smolagents.webp`) and an overline header `[frontend/src/components/RetirementPage.tsx:52-70]`.
- **Messaging & Call to Action**: Displays the heading `"ML Intern has moved to HuggingChat"` alongside an external anchor link button targeting `https://huggingface.co/chat/` with an `OpenInNewIcon` `[frontend/src/components/RetirementPage.tsx:72-117]`.

```mermaid
title "Frontend Retirement UI Component Structure"
graph TD
    App["App.tsx"] -->|Renders| RetPage["RetirementPage.tsx"]
    RetPage -->|Material-UI Box| PaperContainer["Paper Component"]
    PaperContainer -->|Image Asset| LogoImg["smolagents.webp"]
    PaperContainer -->|Typography| Heading["ML Intern has moved to HuggingChat"]
    PaperContainer -->|Button Link| ExternalLink["Open ML Intern in HuggingChat (HUGGINGCHAT_URL)"]
```

Sources: `[frontend/src/App.tsx:1-8]`, `[frontend/src/components/RetirementPage.tsx:1-121]`

---

## Retirement Testing Suite

Verification of the retirement state is enforced by unit tests located in `tests/unit/test_retired_web_app.py` `[tests/unit/test_retired_web_app.py:1-51]`.

- `test_retirement_status_points_to_huggingchat()`: Asserts that a `TestClient` request to `/api` returns HTTP `200` with status `"retired"` and the correct `HUGGINGCHAT_URL` `[tests/unit/test_retired_web_app.py:16-24]`.
- `test_retired_server_serves_static_frontend()`: Validates that temporary static builds containing `index.html` are successfully served at the root path `[tests/unit/test_retired_web_app.py:27-38]`.
- `test_retired_server_does_not_expose_application_routes()`: Parameterizes checks across legacy application endpoints (`/api/session`, `/api/health/llm`, `/auth/login`, `/auth/status`), confirming they correctly return HTTP `404 Not Found` `[tests/unit/test_retired_web_app.py:40-50]`.

```mermaid
title "Retirement Test Verification Flow"
graph TD
    TestRunner["pytest (test_retired_web_app.py)"] -->|TestClient(app)| FastAPIInstance["retired_main.py FastAPI app"]
    FastAPIInstance -->|GET /api| CheckAPI["test_retirement_status_points_to_huggingchat()"]
    FastAPIInstance -->|GET /| CheckStatic["test_retired_server_serves_static_frontend()"]
    FastAPIInstance -->|GET /api/session| Check404["test_retired_server_does_not_expose_application_routes()"]
    
    CheckAPI -->|Assert 200 JSON| Pass1["Valid status dict"]
    CheckStatic -->|Assert HTML content| Pass2["Serves retirement notice"]
    Check404 -->|Assert 404 status| Pass3["App routes blocked"]
```

Sources: `[tests/unit/test_retired_web_app.py:1-51]`

---

## Runnable CLI vs. Retired Hosted Web App Comparison

While the hosted web application and cloud infrastructure endpoints have been decommissioned, local execution of the agent via the terminal remains possible for historical reference or self-hosted experimentation.

| Dimension | Hosted Web Application (Retired) | Local Command Line Interface (Runnable) |
| :--- | :--- | :--- |
| **Primary Entrypoint** | `backend/retired_main.py` / `backend/start.sh` `[backend/retired_main.py:42]`, `[backend/start.sh:9]` | `agent/cli.py` (via `ml-intern` executable) |
| **Frontend UI** | `RetirementPage.tsx` (`/`) `[frontend/src/components/RetirementPage.tsx:6]` | Rich-based terminal interface (`Rich`, Braille canvas) |
| **API Endpoints** | All `/api/*`, `/auth/*` disabled (returns `404`) `[tests/unit/test_retired_web_app.py:49-50]` | N/A (Direct execution loop) |
| **Status / Redirect** | Points users to [HuggingChat](https://huggingface.co/chat/) `[README_old.md:2]` | Fully functional local agent runner (unsupported) |

Sources: `[backend/retired_main.py:1-43]`, `[backend/start.sh:1-17]`, `[frontend/src/components/RetirementPage.tsx:1-121]`, `[tests/unit/test_retired_web_app.py:1-51]`, `[README_old.md:1-188]`

---

# Page: Agent Core

# Agent Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/context_manager/manager.py](agent/context_manager/manager.py)
- [agent/core/agent_loop.py](agent/core/agent_loop.py)
- [agent/core/doom_loop.py](agent/core/doom_loop.py)
- [agent/core/session.py](agent/core/session.py)
- [tests/unit/test_doom_loop.py](tests/unit/test_doom_loop.py)
- [tests/unit/test_doom_loop_polling.py](tests/unit/test_doom_loop_polling.py)

</details>



The **Agent Core** is the central orchestrator of the `ml-intern` system. It manages the lifecycle of a user request by coordinating between the LLM, the tool execution environment, and the conversation state. It is designed to handle long-running ML tasks (Research, Planning, Implementation) while maintaining context within strict token limits, enforcing budgets, and preventing infinite "doom-loops."

Sources: [agent/core/agent_loop.py:1-40](), [agent/core/session.py:97-120]()

## Subsystems Overview

The core engine is composed of four primary subsystems that work in tandem to drive agentic behavior. As a parent page, this section provides a high-level summary; refer to the child pages for deep technical dives.

### [Agent Loop and Submission Pipeline](#2.1)
The execution engine that manages the "Think-Act-Observe" cycle. It handles asynchronous processing of user submissions via `process_submission`, manages LLM streaming via `litellm.acompletion`, and coordinates parallel tool execution [agent/core/agent_loop.py:1-40](). It includes safety features like manual approval workflows and a cancellation mechanism via `asyncio.Event` to interrupt the agent.
*   **Detailed Documentation:** [Agent Loop and Submission Pipeline](#2.1)

### [Context Manager](#2.2)
The state management layer responsible for conversation memory. It handles system prompt assembly via Jinja2/YAML templates and message normalization. A critical feature is the **compaction pipeline** (`summarize_messages`), which automatically prunes or summarizes history when approaching model context limits [agent/context_manager/manager.py:120-190](). It also patches dangling tool calls to preserve LLM protocol integrity.
*   **Detailed Documentation:** [Context Manager](#2.2)

### [System Prompts](#2.3)
The behavioral blueprint of the agent. System prompts define the identity of the expert ML engineer and enforce a strict three-phase workflow: **Research** $\rightarrow$ **Plan** $\rightarrow$ **Implement**. It includes specialised instructions for error recovery (CUDA OOM, timeouts) and "Continuation Guards" (`_no_tool_incomplete_plan_prompt`) to ensure the agent completes its plans [agent/core/agent_loop.py:97-106]().
*   **Detailed Documentation:** [System Prompts](#2.3)

### [LLM Parameters and Model Switching](#2.4)
The logic for resolving model-specific parameters, such as reasoning effort probing for reasoning models [agent/context_manager/manager.py:148-152](). It handles dynamic model switching via slash commands, local model integrations (Ollama, vLLM, LM Studio), prompt caching parameters, and telemetry tracking [agent/context_manager/manager.py:153-180]().
*   **Detailed Documentation:** [LLM Parameters and Model Switching](#2.4)

Sources: [agent/core/agent_loop.py:1-40](), [agent/core/agent_loop.py:97-106](), [agent/context_manager/manager.py:120-190](), [agent/context_manager/manager.py:148-180]()

---

## Session State and Loop Logic

The core logic bridges high-level user intent and the low-level execution of code, state tracking, and safety validation.

### Natural Language to Code Entity Mapping

The following diagram illustrates how conceptual agent loop stages map to specific classes and files within the codebase.

**Diagram: Agent Loop Entity Mapping**
```mermaid
graph TD
    subgraph "Natural-Language-Space"
        UserIntent["User-Input-Request"]
        AgentAction["Agent-Reasoning-And-Tool-Use"]
        Observation["Tool-Output-Environment-Feedback"]
    end

    subgraph "Code-Entity-Space"
        Session["Session-class:agent/core/session.py:97"]
        Loop["run_agent:agent/core/agent_loop.py"]
        Router["ToolRouter:agent/core/tools.py"]
        CM["ContextManager:agent/context_manager/manager.py:194"]
        DoomLoop["check_for_doom_loop:agent/core/doom_loop.py:152"]
    end

    UserIntent -->|Queued-as-OpType.USER_INPUT| Session
    Session -->|Triggers| Loop
    Loop -->|Calls-LLM-via| CM
    Loop -->|Executes-via| Router
    Router -->|Returns| Observation
    Observation -->|Appended-to| CM
    CM -->|Feeds-next-turn| Loop
    Loop -->|Validates-History| DoomLoop
```
Sources: [agent/core/agent_loop.py:1-40](), [agent/core/session.py:80-88](), [agent/core/session.py:97-120](), [agent/context_manager/manager.py:194-205](), [agent/core/doom_loop.py:152-189]()

### State Transitions and Loop Control

The agent maintains a `Session` object tracking plans, approval states, and cancellation flags [agent/core/session.py:149-151](). The loop utilizes normalization and result-aware hashing in `check_for_doom_loop` to prevent false positives during legitimate long-running polling while catching actual infinite tool loops [agent/core/doom_loop.py:27-101]().

**Diagram: Execution Flow and Safety Gates**
```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Processing: "process_submission()"
    state Processing {
        LLM_Thinking --> Tool_Selection
        Tool_Selection --> Approval_Gate: "check_session_budget()"
        Approval_Gate --> Tool_Execution: "Approved-Or-YOLO"
        Approval_Gate --> Idle: "Rejected"
        Tool_Execution --> LLM_Thinking: "Observation-Added"
    }
    Processing --> Doom_Loop_Detected: "check_for_doom_loop()"
    Doom_Loop_Detected --> Idle: "Injected-Repetition-Guard"
    Processing --> Compaction: "ContextWindowExceededError"
    Compaction --> Processing
```
Sources: [agent/core/agent_loop.py:18](), [agent/core/agent_loop.py:28](), [agent/core/agent_loop.py:47-56](), [agent/core/session.py:149-151](), [agent/core/doom_loop.py:152-189]()

### Key Core Logic Features

| Feature | Implementation | Description |
| :--- | :--- | :--- |
| **Doom-Loop Detection** | `check_for_doom_loop` | Monitors recent tool signatures (including result hashes to allow valid progress polling) and injects corrective prompts [agent/core/doom_loop.py:59-101]() |
| **Budget Enforcement** | `check_session_budget` | Intercepts tool calls based on YOLO budget reservations and session spend limits [agent/core/agent_loop.py:47-56]() |
| **Continuation Guard** | `_no_tool_incomplete_plan_prompt` | Injects a system message if the LLM stops without finishing items in `current_plan` [agent/core/agent_loop.py:97-106]() |
| **Context Window Discovery** | `_get_max_tokens_safe` | Dynamically determines token limits for models via `litellm.get_model_info` [agent/core/session.py:50-78]() |
| **Trajectory Logging** | `logged_events` | Captures all events (tool calls, outputs, state changes) for persistence and analysis [agent/core/session.py:171-175]() |

Sources: [agent/core/doom_loop.py:59-101](), [agent/core/agent_loop.py:47-56](), [agent/core/agent_loop.py:97-106](), [agent/core/session.py:50-78](), [agent/core/session.py:171-175]()

---

# Page: Agent Loop and Submission Pipeline

# Agent Loop and Submission Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/context_manager/manager.py](agent/context_manager/manager.py)
- [agent/core/agent_loop.py](agent/core/agent_loop.py)
- [agent/core/doom_loop.py](agent/core/doom_loop.py)
- [agent/core/hf_router_catalog.py](agent/core/hf_router_catalog.py)
- [agent/core/session.py](agent/core/session.py)
- [tests/unit/test_auto_approval_policy.py](tests/unit/test_auto_approval_policy.py)
- [tests/unit/test_doom_loop.py](tests/unit/test_doom_loop.py)
- [tests/unit/test_doom_loop_polling.py](tests/unit/test_doom_loop_polling.py)

</details>



This page provides a deep technical dive into `agent_loop.py`, covering the submission loop, the `process_submission` dispatcher, the `Handlers.run_agent` agentic loop, LLM streaming, parallel tool execution, the approval workflow, cancellation handling, and session persistence.

## Submission Pipeline and Dispatcher

The pipeline acts as the front door for agent operations. It uses a producer-consumer pattern via an asynchronous `asyncio.Queue` where operations (`OpType`) are enqueued and sequentially processed by `submission_loop` [agent/core/agent_loop.py:1260-1303]().

### Key Components
- **`submission_loop`**: An infinite asynchronous loop pulling tasks from the session's event queue and dispatching them [agent/core/agent_loop.py:1260-1303]().
- **`process_submission`**: The core dispatcher function that inspects the `OpType` (e.g., `USER_INPUT`, `EXEC_APPROVAL`, `UNDO`, `COMPACT`) and routes it to the appropriate method inside the `Handlers` container class [agent/core/agent_loop.py:1306-1363]().
- **`Handlers`**: A namespace class containing static or bound execution handlers like `run_agent`, `handle_approval`, `handle_undo`, and `handle_compact` [agent/core/agent_loop.py:1366-1368]().

### Submission Flow Diagram
This diagram maps natural language space and incoming events to concrete code entities in `agent_loop.py` and `session.py`.

```mermaid
graph TD
    subgraph "SubmissionPipeline"
        SQ["asyncio.Queue"] --> SL["agent_loop.submission_loop()"]
        SL --> PS["agent_loop.process_submission()"]
    end

    subgraph "DispatcherRouting"
        PS -->|OpType.USER_INPUT| RA["agent_loop.Handlers.run_agent()"]
        PS -->|OpType.EXEC_APPROVAL| HA["agent_loop.Handlers.handle_approval()"]
        PS -->|OpType.UNDO| UN["agent_loop.Handlers.handle_undo()"]
        PS -->|OpType.COMPACT| CP["agent_loop.Handlers.handle_compact()"]
    end

    RA --> AL["Agentic Execution Loop"]
    HA --> AL
```
Sources: [agent/core/agent_loop.py:1260-1363](), [agent/core/session.py:80-88]()

## The Agentic Loop (`run_agent`)

The `Handlers.run_agent` method implements the iterative "Think-Act-Observe" cycle [agent/core/agent_loop.py:1369-1563](). It continues running asynchronously until the LLM returns a response without tool calls or an interrupt/cancellation occurs.

### Execution Steps
1. **Context Assembly**: Retrieves the current conversation history from the `ContextManager` [agent/context_manager/manager.py]() and formats tool definitions [agent/core/session.py:133]().
2. **LLM Invocation & Streaming**: Calls `litellm.acompletion` with streaming parameters enabled to stream token chunks back to the client [agent/core/agent_loop.py:1422-1483]().
3. **Doom-Loop Verification**: Passes the message history to `check_for_doom_loop` to detect repetitive or cycling tool call patterns [agent/core/doom_loop.py:152-190]().
4. **Tool Dispatch**: If the assistant message contains tool calls, they are evaluated against approval policies and executed via `ToolRouter` [agent/core/agent_loop.py:1138-1245]().

### Logic Flow and Code Entities
The following sequence diagram correlates the architectural entities with their codebase function calls during a turn.

```mermaid
sequenceDiagram
    participant H as "agent_loop.Handlers.run_agent"
    participant CM as "ContextManager"
    participant LLM as "litellm.acompletion"
    participant DL as "doom_loop.check_for_doom_loop"
    participant TR as "ToolRouter"

    loop Agentic Iteration
        H->>CM: "get_messages()"
        CM-->>H: "List[Message]"
        H->>LLM: "acompletion(messages, tools, ...)"
        LLM-->>H: "ChatCompletionChunk / Message"
        H->>DL: "check_for_doom_loop(messages)"
        DL-->>H: "Corrective Prompt (Optional)"
        alt Tool Calls Detected
            H->>TR: "call_tools_in_parallel()"
            TR-->>H: "List[ToolResult]"
            H->>CM: "add_tool_results()"
        else Final Response
            H-->>H: "break loop"
        end
    end
```
Sources: [agent/core/agent_loop.py:1369-1563](), [agent/core/doom_loop.py:152-190](), [agent/context_manager/manager.py]()

## Tool Execution and Approval Workflow

To prevent unintended infrastructure costs or destructive changes, tools pass through an approval and cost estimation pipeline before execution.

### Approval Policies and Cost Estimation
- **`_approval_decision`**: Evaluates whether a tool call requires human interaction by inspecting the tool name, arguments, and session cost caps [agent/core/agent_loop.py:347-414]().
- **Cost Estimation**: Leverages `estimate_tool_cost` for billable tools like `hf_jobs` and `sandbox_create` [agent/core/cost_estimation.py:25-50](). If the estimated cost fits within the remaining session cap (`auto_approval_cost_cap_usd`), it is auto-approved under YOLO or auto-approval rules [agent/core/agent_loop.py:381-391]().
- **Scheduled Job Blocks**: Scheduled operations (e.g., `scheduled run` or `scheduled uv`) always bypass auto-approval and require explicit manual authorization [tests/unit/test_auto_approval_policy.py:60-78]().

### Tool Call States
| State | Description |
| :--- | :--- |
| **Pending** | Tool call emitted by the LLM, awaiting policy check. |
| **Approval Required** | Paused; `pending_approval` set on the `Session` object [agent/core/agent_loop.py:1538-1545](). |
| **Running** | Authorized tool executing asynchronously inside `ToolRouter` [agent/core/agent_loop.py:1174](). |
| **Completed** | Execution finished; output appended back into the `ContextManager` [agent/core/agent_loop.py:1551-1554](). |

Sources: [agent/core/agent_loop.py:347-414](), [agent/core/agent_loop.py:1138-1245](), [agent/core/cost_estimation.py:25-50]()

## Context Management, Errors, and Resilience

The agent loop handles runtime exceptions and context constraints gracefully:
- **Context Window Limits**: If a `ContextWindowExceededError` is raised by LiteLLM, an emergency compaction routine is triggered to shrink the conversation history [agent/core/agent_loop.py:1463-1473]().
- **Doom-Loop Detection & Polling Protection**: `check_for_doom_loop` analyzes recent assistant messages and tool results. By including tool result hashes in `ToolCallSignature`, legitimate long-running polling (where input arguments remain identical but output content changes) is differentiated from actual infinite loops [agent/core/doom_loop.py:59-101]().

Sources: [agent/core/agent_loop.py:1463-1473](), [agent/core/doom_loop.py:59-101]()

## Session Persistence and Trajectory Logging

The `Session` class coordinates state persistence across execution turns [agent/core/session.py:97-121]().
1. **Event Tracking**: All conversational turns, tool outputs, and LLM thoughts are recorded in `session.logged_events` [agent/core/session.py:168-171]().
2. **Heartbeat Backups**: Sessions are periodically serialized and saved to local JSON files in `DEFAULT_SESSION_LOG_DIR` via background persistence helpers [agent/core/session.py:30]().

Sources: [agent/core/session.py:97-187]()

---

# Page: Context Manager

# Context Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/context_manager/manager.py](agent/context_manager/manager.py)
- [agent/core/agent_loop.py](agent/core/agent_loop.py)
- [tests/unit/test_compaction_loop_break.py](tests/unit/test_compaction_loop_break.py)
- [tests/unit/test_dangling_tool_calls.py](tests/unit/test_dangling_tool_calls.py)
- [tests/unit/test_thinking_history.py](tests/unit/test_thinking_history.py)

</details>



The `ContextManager` is responsible for maintaining the conversation history, assembling the system prompt, and ensuring the message window remains within the model's token limits. It serves as the primary state container for the agent's memory during a session and handles the complex logic of summarizing or truncating history to avoid context window overflows.

## System Prompt Assembly

The system prompt is a dynamically rendered template that incorporates real-time session information, tool definitions, and environment-specific constraints.

### Assembly Pipeline
1. **Template Loading**: The manager loads a YAML file (defaulting to `system_prompt_v3.yaml`) containing a Jinja2 template [agent/context_manager/manager.py:205-209]().
2. **Environment Metadata**: It gathers current date, time, and timezone (`Europe/Paris`) [agent/context_manager/manager.py:216-220]().
3. **User Identification**: It resolves the Hugging Face username using the `_get_hf_username` helper, which executes a `curl` command to avoid IPv6 "Happy Eyeballs" timeouts common in Python HTTP clients [agent/context_manager/manager.py:28-74]().
4. **Jinja2 Rendering**: The `tool_specs` (JSON schemas for available tools) are injected into the template [agent/context_manager/manager.py:225-229]().
5. **Mode Injection**: If `local_mode` is enabled (CLI), a specific block is appended warning the agent that no sandbox exists and it should operate directly on the local filesystem [agent/context_manager/manager.py:232-245]().

Sources: [agent/context_manager/manager.py:193-252](), [agent/context_manager/manager.py:28-74]()

### Context Assembly Logic
The following diagram shows how `ContextManager` bridges natural language prompt requirements with code-level data entities.

**Prompt Assembly Data Flow**
```mermaid
graph TD
    subgraph "Code Entity Space (agent/context_manager/manager.py)"
        CM["ContextManager.__init__"]
        LSP["_load_system_prompt()"]
        GHU["_get_hf_username()"]
        YAML["system_prompt_v3.yaml"]
    end

    subgraph "Natural Language Space"
        SP["System Instructions"]
        TC["Tool Context"]
        SC["Session Context (Date/User)"]
    end

    YAML --> LSP
    GHU --> LSP
    CM --> LSP
    LSP --> SP
    LSP --> TC
    LSP --> SC
```
Sources: [agent/context_manager/manager.py:193-252](), [agent/context_manager/manager.py:28-74]()

---

## Message Management and Normalization

The `ContextManager` stores messages as a list of `litellm.Message` objects. It performs critical normalization to ensure compatibility with LLM providers.

### Dangling Tool Call Patching
LLM APIs (like Anthropic or OpenAI) require that every `assistant` message containing `tool_calls` must be followed by corresponding `tool` messages. If the agent loop is interrupted or a tool fails to return a result, the `ContextManager` patches these "dangling" calls.

* **Function**: `_patch_dangling_tool_calls()` [agent/context_manager/manager.py:317-323]()
* **Behavior**: It scans the history for assistant messages with tool calls that lack matching results and appends stub "Error: Tool execution was interrupted" results to satisfy API schema requirements [agent/context_manager/manager.py:334-351](). This includes scanning backward through multiple turns to ensure historical interruptions are also patched [tests/unit/test_dangling_tool_calls.py:103-134]().

### Tool Call Normalization
Due to `litellm` streaming behavior, tool calls can sometimes be stored as raw dictionaries instead of Pydantic objects. The `_normalize_tool_calls` method ensures all items are cast to `ChatCompletionMessageToolCall` [agent/context_manager/manager.py:298-315]().

Sources: [agent/context_manager/manager.py:298-351](), [tests/unit/test_dangling_tool_calls.py:103-134]()

---

## Compaction Pipeline

To prevent exceeding the maximum token limit (`model_max_tokens`), the manager implements a compaction strategy that uses an LLM to summarize the "middle" of the conversation while preserving the most recent context and the system instructions.

### The Compaction Process
When the `running_context_usage` exceeds 90% of the model's limit, the `compact()` method is triggered [agent/context_manager/manager.py:384-388]():

1. **Oversized Message Truncation**: Before summarizing, any single message exceeding `_MAX_TOKENS_PER_MESSAGE` (50,000 tokens) is replaced with a placeholder to prevent summarization failure [agent/context_manager/manager.py:90-91](), [agent/context_manager/manager.py:454-488](). This process preserves critical assistant metadata like `thinking_blocks` and `reasoning_content` while dropping the massive text payload [tests/unit/test_compaction_loop_break.py:92-104]().
2. **Protection**: The system prompt and the first user message are preserved. A configurable number of recent messages (`untouched_messages`, default 5) are also protected [agent/context_manager/manager.py:396-404]().
3. **Summarization**: The messages between the "protected start" and "untouched tail" are sent to the LLM via `summarize_messages` [agent/context_manager/manager.py:120-190]().
4. **Loop Protection**: If the post-compact context size is still over the 90% threshold, the manager raises a `CompactionFailedError` to terminate the session and avoid infinite "burn loops" [agent/context_manager/manager.py:93-100](), [agent/context_manager/manager.py:435-442]().

Sources: [agent/context_manager/manager.py:90-190](), [agent/context_manager/manager.py:384-488](), [tests/unit/test_compaction_loop_break.py:92-104]()

**Compaction Logic and Token Control**
```mermaid
graph TD
    subgraph "ContextManager State"
        ITEMS["self.items (List[Message])"]
        RCU["running_context_usage"]
        MMT["model_max_tokens"]
    end

    subgraph "Compaction Pipeline"
        CHECK["RCU > 0.9 * MMT?"]
        TRUNC["_truncate_oversized()"]
        SUMM["summarize_messages()"]
        FAIL["Still over limit?"]
    end

    RCU --> CHECK
    CHECK -->|"Yes"| TRUNC
    TRUNC --> SUMM
    SUMM --> FAIL
    FAIL -->|"Yes"| CompactionFailedError["CompactionFailedError"]
    FAIL -->|"No"| ITEMS
```
Sources: [agent/context_manager/manager.py:384-452](), [agent/context_manager/manager.py:454-488](), [tests/unit/test_compaction_loop_break.py:1-26]()

---

## Local vs. Sandbox Mode Differences

The `ContextManager` alters the agent's instructions based on the execution environment, which is passed via the `local_mode` flag [agent/context_manager/manager.py:199-204]().

| Feature | Sandbox Mode (Web) | Local Mode (CLI) |
| :--- | :--- | :--- |
| **Working Directory** | `/app` (isolated) | Current User Directory (`os.getcwd()`) |
| **Tool Availability** | `sandbox_create` available | `sandbox_create` disabled |
| **Filesystem** | Virtualized/Ephemeral | Direct Host Access |
| **System Prompt** | Standard ML instructions | Warning: "There is NO sandbox" appended [agent/context_manager/manager.py:232-245]() |

Sources: [agent/context_manager/manager.py:199-245]()

---

## Key Functions and Data Flow

### Message Addition
When `add_message` is called, it appends the message to `self.items` and updates `running_context_usage`. If a token count is provided in the message metadata, it is used; otherwise, it triggers an internal usage recomputation [agent/context_manager/manager.py:254-271]().

### Retrieval
The `get_messages` function is the final gatekeeper before the list is sent to the LLM. It triggers both `_patch_dangling_tool_calls` and `_normalize_tool_calls` to ensure the payload is valid [agent/context_manager/manager.py:287-296]().

Sources: [agent/context_manager/manager.py:254-296]()

**Message Retrieval Sequence**
```mermaid
sequenceDiagram
    participant AL as Handlers.run_agent
    participant CM as ContextManager
    participant Patch as _patch_dangling_tool_calls
    participant Norm as _normalize_tool_calls

    AL->>CM: "get_messages()"
    CM->>Patch: "Scan for missing results"
    Patch-->>CM: "Append stub results if needed"
    loop For each message
        CM->>Norm: "Validate tool_calls format"
    end
    CM-->>AL: "Return List[Message]"
```
Sources: [agent/context_manager/manager.py:287-296](), [agent/context_manager/manager.py:317-351]()

---

# Page: System Prompts

# System Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/prompts/system_prompt.yaml](agent/prompts/system_prompt.yaml)
- [agent/prompts/system_prompt_v2.yaml](agent/prompts/system_prompt_v2.yaml)
- [agent/prompts/system_prompt_v3.yaml](agent/prompts/system_prompt_v3.yaml)
- [agent/tools/docs_tools.py](agent/tools/docs_tools.py)
- [agent/tools/jobs_tool.py](agent/tools/jobs_tool.py)
- [agent/utils/reliability_checks.py](agent/utils/reliability_checks.py)
- [tests/unit/test_sandbox_auto_start.py](tests/unit/test_sandbox_auto_start.py)

</details>



System prompts in `ml-intern` define the behavioral boundaries and operational workflows for the agent. They are designed to mitigate the risks of "hallucinated APIs" (caused by outdated internal LLM knowledge) by enforcing a strict research-first methodology. The prompts have evolved from simple behavioral instructions in `v1` to complex, multi-phase workflow enforcements in `v3`.

## The Three-Phase ML Workflow

The core of the agent's intelligence is a mandatory three-phase cycle. This workflow is designed to bridge the gap between the user's natural language request and a technically sound, up-to-date implementation.

| Phase | Purpose | Key Tools & Functions Involved |
| :--- | :--- | :--- |
| **Research** | Mine literature and documentation for "ground truth" recipes. | `research` [agent/prompts/system_prompt_v3.yaml:35-36](), `hf_papers`, `explore_hf_docs`, `fetch_hf_docs` [agent/prompts/system_prompt.yaml:15-17]() |
| **Plan** | Decompose the task into verifiable steps and audit data. | `plan_tool` [agent/prompts/system_prompt_v2.yaml:58-67](), `hub_repo_details`, `hf_inspect_dataset` [agent/prompts/system_prompt_v2.yaml:98-100]() |
| **Implement** | Execute code in a sandbox or via cloud jobs with verified configs. | `sandbox_create`, `hf_jobs` [agent/prompts/system_prompt_v3.yaml:72-73](), `check_training_script_save_pattern` [agent/utils/reliability_checks.py:4-14]() |

### Phase 1: Research (Literature-First)
The agent is explicitly instructed that its internal knowledge of libraries like `TRL`, `Transformers`, and `PEFT` is outdated and will produce wrong imports or argument names [agent/prompts/system_prompt_v3.yaml:21-23](). It must use the `research` sub-agent to crawl papers and methodology sections. The sub-agent is directed to trace citation graphs to find recent downstream work and extract exact recipes (datasets, methods, hyperparameters) [agent/prompts/system_prompt_v3.yaml:27-32]().

### Phase 2: Plan & Validate
For any task involving more than three steps, the agent must use `plan_tool` to maintain a clear todo list [agent/prompts/system_prompt_v2.yaml:55-58](). A critical sub-step is **Resource Validation**: the agent uses `hub_repo_details` or `hf_inspect_dataset` to verify column names (e.g., checking for "messages" vs "text") and model architectures before writing any training code [agent/prompts/system_prompt_v3.yaml:50-51](), [agent/prompts/system_prompt_v2.yaml:97-104]().

### Phase 3: Implement
Implementation requires a pre-flight check to ensure the environment is ready. Key implementation requirements include:
- **Persistence:** Mandatory `push_to_hub=True` and `hub_model_id` because job filesystems are ephemeral [agent/prompts/system_prompt_v3.yaml:54-55]().
- **Monitoring:** Integration with `Trackio` for logging loss values and monitoring divergence [agent/prompts/system_prompt_v3.yaml:65-70]().
- **Hardware:** Setting appropriate timeouts (minimum 2h for training) to prevent jobs from being killed [agent/prompts/system_prompt_v3.yaml:52-53]().

Sources: [agent/prompts/system_prompt_v3.yaml:1-88](), [agent/prompts/system_prompt_v2.yaml:20-117](), [agent/prompts/system_prompt.yaml:10-27](), [agent/utils/reliability_checks.py:4-14]()

---

## Prompt Evolution (v1 to v3)

The system prompts are stored as YAML files and loaded into the agent context via `ContextManager` [tests/unit/test_sandbox_auto_start.py:8-10]() using Jinja2 templates [agent/prompts/system_prompt_v3.yaml:2]().

| Version | File | Primary Focus |
| :--- | :--- | :--- |
| **v1** | `system_prompt.yaml` | Basic tool usage and concise communication style (no emojis, no exclamation points) [agent/prompts/system_prompt.yaml:76-86](). |
| **v2** | `system_prompt_v2.yaml` | Mandatory 3-phase workflow and explicit resource validation [agent/prompts/system_prompt_v2.yaml:20-24](). |
| **v3** | `system_prompt_v3.yaml` | Literature-first "research sub-agent" pattern, detailed error recovery, and Hub Kernel enforcement [agent/prompts/system_prompt_v3.yaml:25-36](), [agent/prompts/system_prompt_v3.yaml:60-62](). |

### System Prompt Logic Flow (Natural Language to Code Entity Space)
This diagram bridges the natural language workflow defined in `system_prompt_v3.yaml` to the underlying Python code entities and functions.

Title: "System Prompt Logic Flow"
```mermaid
graph TD
    UserReq["User Request (Natural Language Space)"] --> WorkflowCheck["Workflow Check (system_prompt_v3.yaml)"]
    
    subgraph "Phase 1: Research"
        WorkflowCheck -->|Research Required| ResearchSub["research_tool.py"]
        ResearchSub --> PaperCrawl["hf_papers (citation_graph)"]
        PaperCrawl --> RecipeExtract["Extract Recipe (Hyperparams)"]
    end

    subgraph "Phase 2: Plan"
        RecipeExtract --> PlanInit["plan_tool (initialize todos)"]
        PlanInit --> DataAudit["hub_repo_details (verify columns)"]
    end

    subgraph "Phase 3: Implement"
        DataAudit --> PreFlight["ContextManager (render system prompt)"]
        PreFlight --> JobSubmit["jobs_tool.py: _build_uv_command"]
        JobSubmit --> ReliabilityCheck["reliability_checks.py: check_training_script_save_pattern"]
    end
```
Sources: [agent/prompts/system_prompt_v3.yaml:12-82](), [agent/utils/reliability_checks.py:4-14](), [agent/tools/jobs_tool.py:151-175](), [tests/unit/test_sandbox_auto_start.py:8-10]()

---

## Error Recovery Patterns

The system prompt includes explicit instructions for recovering from common ML failures, preventing the agent from making "scope-changing fixes" that alter the user's intent [agent/prompts/system_prompt_v3.yaml:47-48]().

### Common Recovery Strategies
- **CUDA OOM:** The agent is forbidden from silently switching from full SFT to LoRA or reducing `max_length`. It must explain the error and ask for user input [agent/prompts/system_prompt_v3.yaml:47-48]().
- **Hallucinated Imports:** The agent is warned that it will hallucinate renamed or removed modules (e.g., old TRL trainer names) and must read a current example script first [agent/prompts/system_prompt_v3.yaml:46-47]().
- **Batch Failures:** The agent must submit ONE test job and verify completion before submitting large ablation batches [agent/prompts/system_prompt_v3.yaml:56-57]().
- **Prefer Hub Kernels:** To avoid long compilation times for Flash Attention, the agent is instructed to use the `kernels` library (e.g., `kernels-community/flash-attn2`) instead of building from source [agent/prompts/system_prompt_v3.yaml:60-62]().

### Error Handling Architecture (Natural Language to Code Entity Space)
This diagram bridges prompt-level reliability rules to execution functions in `jobs_tool.py` and `reliability_checks.py`.

Title: "Error Recovery and Reliability Mapping"
```mermaid
graph LR
    subgraph "System Prompt Instructions (Natural Language Space)"
        OOM_Rule["No silent LoRA/Truncation"]
        Timeout_Rule["Set timeout > 2h"]
        Hub_Rule["Mandatory push_to_hub=True"]
    end

    subgraph "Code Implementation (Code Entity Space)"
        CheckSave["reliability_checks.py: check_training_script_save_pattern"]
        BuildCommand["jobs_tool.py: _build_uv_command"]
    end

    Hub_Rule --> CheckSave
    CheckSave -->|Warning if missing| UserAlert["Terminal/Web UI Alert"]
    
    subgraph "Tool Execution"
        HFJobs["jobs_tool.py: HfApi / submit_job"]
    end

    Timeout_Rule --> BuildCommand
    BuildCommand --> HFJobs
    OOM_Rule --> HFJobs
```
Sources: [agent/prompts/system_prompt_v3.yaml:29-62](), [agent/utils/reliability_checks.py:4-14](), [agent/tools/jobs_tool.py:151-175]()

---

## Documentation and Repository Instructions

The system prompt provides specific guidance on using documentation tools and managing private repositories to ensure work is not lost.

### Documentation Tools (`docs_tools.py`)
The agent is instructed to use `explore_hf_docs` and `fetch_hf_docs` to overcome its outdated knowledge. These tools parse the sidebar of Hugging Face documentation pages and retrieve markdown content for specific libraries [agent/tools/docs_tools.py:99-110](). The `docs_tools.py` module maintains an internal `_docs_cache` and `_index_cache` to speed up repeated lookups [agent/tools/docs_tools.py:55-57]().

### Trackio Integration
`Trackio` is the primary monitoring solution enforced by the prompt. The agent must set `report_to=["trackio"]` in `TrainingArguments` and use the `trackio` library to initialize projects and log metrics [agent/prompts/system_prompt_v3.yaml:65-70](). This allows for real-time monitoring of loss values and divergence [agent/prompts/system_prompt_v3.yaml:71-76]().

Sources: [agent/tools/docs_tools.py:99-140](), [agent/prompts/system_prompt_v3.yaml:63-78](), [agent/tools/jobs_tool.py:24-26]()

---

# Page: LLM Parameters and Model Switching

# LLM Parameters and Model Switching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/core/llm_params.py](agent/core/llm_params.py)
- [agent/core/local_models.py](agent/core/local_models.py)
- [agent/core/model_ids.py](agent/core/model_ids.py)
- [agent/core/model_switcher.py](agent/core/model_switcher.py)
- [agent/core/prompt_caching.py](agent/core/prompt_caching.py)
- [agent/core/telemetry.py](agent/core/telemetry.py)
- [tests/unit/test_agent_model_gating.py](tests/unit/test_agent_model_gating.py)
- [tests/unit/test_effort_probe.py](tests/unit/test_effort_probe.py)
- [tests/unit/test_llm_params.py](tests/unit/test_llm_params.py)
- [tests/unit/test_prompt_caching.py](tests/unit/test_prompt_caching.py)
- [tests/unit/test_telemetry_usage.py](tests/unit/test_telemetry_usage.py)

</details>



The agent supports a dynamic range of Large Language Models (LLMs) through the Hugging Face (HF) Router and local OpenAI-compatible providers. It manages model-specific configurations, reasoning effort levels, prompt caching directives, usage telemetry, and live model switching via both web interfaces and CLI slash commands.

## LLM Parameter Resolution

The `agent.core.llm_params` module acts as the central authority for converting internal model identifiers and user preferences into `LiteLLM`-compatible keyword arguments [agent/core/llm_params.py:1-6](). Separating this logic prevents circular dependencies between the core agent loop, tool router, research sub-agents, and compaction tools [agent/core/llm_params.py:3-5]().

### Resolution Logic Flow

The primary entrypoint, `_resolve_llm_params`, handles dispatching between local endpoints and hosted HF Router models [agent/core/llm_params.py:90-95](). Token precedence for hosted calls evaluates first by checking the runtime session's explicit token, then falling back to the `huggingface_hub` cache (`HF_TOKEN` or local login cache) [agent/core/llm_params.py:119-123]().

**LLM Parameter Resolution Pipeline**
```mermaid
graph TD
    Req["_resolve_llm_params(model_name, token, effort, strict)"] --> Strip["strip_huggingface_model_prefix"]
    Strip --> CheckLocal{"is_reserved_local_model_id / local_model_provider"}
    CheckLocal -->|"Local Prefix (ollama/, vllm/, etc.)"| LocalRes["_resolve_local_model_params"]
    CheckLocal -->|"Hosted Model"| RouterRes["HF Router Resolution"]

    LocalRes --> LocalEnv["os.environ Lookup & Defaults"]
    LocalEnv --> LocalOut["{model: 'openai/...', api_base: ..., api_key: ...}"]

    RouterRes --> TokenRes["resolve_hf_router_token"]
    RouterRes --> EffortNorm["_hf_router_effort_level"]
    TokenRes --> RouterOut["{model: 'openai/...', api_base: HF_ROUTER_BASE_URL, api_key: ...}"]
    EffortNorm --> RouterOut

    LocalOut --> LiteLLM["litellm.acompletion"]
    RouterOut --> LiteLLM
```
Sources: [agent/core/llm_params.py:90-148](), [agent/core/model_ids.py:23-28]()

Sources: [agent/core/llm_params.py:1-148](), [agent/core/model_ids.py:23-28]()

---

## Prompt Caching and Router Session IDs

To optimize latency and cost on provider-native prompt-caching routes (such as Anthropic FAL models on the HF Router), `agent.core.prompt_caching` injects explicit cache control blocks and session tracking headers [agent/core/prompt_caching.py:1-11]().

- **Session Headers**: `router_session_id_for` extracts a stable usage-window identifier (prioritizing `inference_billing_session_id` or `session_id`) to attach as `X-HF-Session-id` [agent/core/prompt_caching.py:23-31]().
- **Explicit Cache Breakpoints**: `with_prompt_caching` appends ephemeral `cache_control` markers to stable system prompts, reference turns, or tool definitions [agent/core/prompt_caching.py:180-199]().
- **GPT-5.5 Body Parameters**: For OpenAI GPT-5.5 FAL models, `with_prompt_cache_params` injects `prompt_cache_key` and `prompt_cache_retention = "24h"` [agent/core/prompt_caching.py:54-58](), [agent/core/prompt_caching.py:97-104]().

**Prompt Caching Data Flow**
```mermaid
graph TD
    Incoming["with_prompt_caching(messages, tools, llm_params)"] --> CheckRouter{"_is_hf_router_request"}
    CheckRouter -->|"No"| PassThrough["Return unmodified messages/tools"]
    CheckRouter -->|"Yes"| CheckModel{"Model Type Check"}

    CheckModel -->|"Anthropic FAL"| AnthropicPath["Insert cache_control: {type: 'ephemeral'} on tools and latest stable text block"]
    CheckModel -->|"OpenAI GPT-5.5"| GPTPath["Inject prompt_cache_key and retention in extra_body"]
    CheckModel -->|"Other Router Models"| StandardPath["No explicit breakpoint needed"]

    AnthropicPath --> Out["Cached Messages & Tools"]
    GPTPath --> Out
    StandardPath --> Out
```
Sources: [agent/core/prompt_caching.py:34-107](), [agent/core/prompt_caching.py:180-199]()

Sources: [agent/core/prompt_caching.py:1-219]()

---

## Model Switching, Validation, and Effort Probing

Switching models dynamically via the `/model` CLI command or web API involves rigorous validation, catalog inspection, and effort cascading [agent/core/model_switcher.py:1-14]().

- **Validation**: `is_valid_model_id` confirms format requirements, separating local providers from hosted `/` identifiers [agent/core/model_switcher.py:58-83]().
- **Catalog Inspection**: `_print_hf_routing_info` queries `hf_router_catalog` to display live providers, pricing, context windows, and tool support warnings [agent/core/model_switcher.py:85-152]().
- **Effort Probing**: `probe_effort` walks down reasoning levels (`max` → `xhigh` → `high` → `medium` → `low`) to discover what a provider supports before committing the state [agent/core/effort_probe.py:42-49]().

**Model Switching and Probe Sequence**
```mermaid
sequenceDiagram
    participant CLI as "REPL / Web API"
    participant MS as "agent.core.model_switcher"
    participant EP as "agent.core.effort_probe"
    participant Router as "HF Router / Local Provider"

    CLI->>MS: probe_and_switch_model(model_id)
    MS->>MS: is_valid_model_id()
    MS->>Router: acompletion(max_tokens=1) [Ping Probe]
    Router-->>MS: Success / Unreachable
    alt Reachable
        MS->>EP: probe_effort(model_id, preferred_effort)
        loop Effort Cascade
            EP->>Router: acompletion with extra_body: {reasoning_effort}
            Router-->>EP: Accept / Unsupported Effort Error
        end
        EP-->>MS: ProbeOutcome(effective_effort)
        MS->>CLI: Commit switch to session state
    else Unreachable
        MS->>CLI: Reject switch / Warn user
    end
```
Sources: [agent/core/model_switcher.py:58-152](), [agent/core/effort_probe.py:42-49]()

Sources: [agent/core/model_switcher.py:1-290](), [agent/core/effort_probe.py]()

---

## Local Model Support

The agent supports local inference engines by mapping specific URL prefixes to environment variables and defaults [agent/core/local_models.py:1-24]().

| Prefix | Default Base URL | Environment Variable (Base) | Default API Key |
| :--- | :--- | :--- | :--- |
| `ollama/` | `http://localhost:11434` | `OLLAMA_BASE_URL` | `sk-local-no-key-required` |
| `vllm/` | `http://localhost:8000` | `VLLM_BASE_URL` | `sk-local-no-key-required` |
| `lm_studio/` | `http://127.0.0.1:1234` | `LMSTUDIO_BASE_URL` | `sk-local-no-key-required` |
| `llamacpp/` | `http://localhost:8080` | `LLAMACPP_BASE_URL` | `sk-local-no-key-required` |

Sources: [agent/core/local_models.py:3-31]()

Local endpoints bypass `reasoning_effort` configurations. If `strict=True` is requested alongside an effort level for a local provider, `_resolve_local_model_params` raises an `UnsupportedEffortError` [agent/core/llm_params.py:57-65]().

Sources: [agent/core/local_models.py:1-59](), [agent/core/llm_params.py:50-87]()

---

## Telemetry and Usage Extraction

Model execution usage, latency, finish reasons, and estimated costs are captured centrally via `agent.core.telemetry` [agent/core/telemetry.py:1-15]().

- **Usage Normalization**: `extract_usage` parses LiteLLM responses or final chunks into stable keys (`prompt_tokens`, `completion_tokens`, `total_tokens`, `cache_read_tokens`, `cache_creation_tokens`) across diverse provider schemas [agent/core/telemetry.py:32-74]().
- **Call-Site Tagging**: `record_llm_call` tags telemetry events by `kind` (`main`, `research`, `compaction`, `effort_probe`, `restore`) to enable detailed spend breakdown in analytics pipelines [agent/core/telemetry.py:80-108]().

Sources: [agent/core/telemetry.py:1-138]()

---

## HF Router Catalog and Gating

The web backend enforces model catalog structures and default configurations [tests/unit/test_agent_model_gating.py:1-37]().

- **Default Model**: The platform defaults to `GLM_52_MODEL_ID` (`zai-org/GLM-5.2:novita`) [tests/unit/test_agent_model_gating.py:25-36]().
- **Health Checks**: The `llm_health_check` endpoint verifies availability against the router using user authentication tokens [tests/unit/test_agent_model_gating.py:40-78]().
- **Canonical Models**: Shared model definitions in `agent.core.model_ids` guarantee alignment between backend gating rules and the CLI interface [agent/core/model_ids.py:1-20]().

Sources: [tests/unit/test_agent_model_gating.py:1-195](), [agent/core/model_ids.py:1-20]()

---

# Page: Tool System

# Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/core/tools.py](agent/core/tools.py)
- [agent/tools/__init__.py](agent/tools/__init__.py)
- [agent/tools/dataset_tools.py](agent/tools/dataset_tools.py)

</details>



The tool system in `ml-intern` is the primary interface through which the agent interacts with the external world [agent/core/tools.py:1-4](). It is built around a flexible routing architecture that manages a diverse set of capabilities, ranging from local filesystem operations to remote cloud job submission and Model Context Protocol (MCP) integrations [agent/core/tools.py:1-4]().

## ToolRouter Architecture

The `ToolRouter` class acts as the central registry and dispatcher for all tools [agent/core/tools.py:122-126](). It manages the lifecycle of tool registration, converts internal `ToolSpec` objects into LLM-compatible formats, and routes incoming tool calls to the appropriate handler functions [agent/core/tools.py:122-154]().

### Tool Registration and Lifecycle
1.  **Built-in Tools**: During initialization, the router calls `create_builtin_tools` to register core tools like `hf_jobs`, `research`, and `plan_tool` [agent/core/tools.py:137-138]().
2.  **MCP Integration**: If MCP servers are configured, the router initializes a `fastmcp.Client` [agent/core/tools.py:141-150](). It then fetches remote tool definitions via `register_mcp_tools` [agent/core/tools.py:156-176](), while enforcing a `NOT_ALLOWED_TOOL_NAMES` blocklist (`["hf_jobs", "hf_doc_search", "hf_doc_fetch", "hf_whoami"]`) to prevent shadowing or security risks [agent/core/tools.py:61]().
3.  **OpenAPI Tools**: The router supports async registration of OpenAPI-based tools, such as the Hugging Face API search tool via `register_openapi_tool` [agent/core/tools.py:177-197]().

### Tool Dispatch Flow
The following diagram illustrates how a tool call from the LLM is processed by the `ToolRouter`.

**Diagram: Tool Execution Path**
```mermaid
graph TD
    subgraph "Natural Language Space"
        LLM["LLM (Tool Call)"]
    end

    subgraph "Code Entity Space"
        TR["ToolRouter [agent/core/tools.py]"]
        TS["ToolSpec [agent/core/tools.py]"]
        MCPC["fastmcp.Client [agent/core/tools.py]"]
        
        subgraph "Handlers"
            BH["Built-in Handlers (e.g., hf_jobs_handler)"]
            MH["MCP Call Dispatcher"]
        end
    end

    LLM -->|"call_tool(name, args)"| TR
    TR -->|"lookup"| TS
    
    TS -->|"has handler?"| BH
    TS -.->|"no handler (MCP)"| MCPC
    MCPC --> MH
```

**Sources:**
- `ToolRouter` definition and MCP client initialization: [agent/core/tools.py:122-150]()
- Tool registration methods: [agent/core/tools.py:153-197]()
- `ToolSpec` and blocklist: [agent/core/tools.py:61](), [agent/core/tools.py:112-120]()

---

## Tool Categories

The agent's capabilities are partitioned into specialized tool groups. Each group handles a specific domain of the machine learning workflow.

### 3.1 ToolRouter and MCP Integration
Detailed mechanics of the `ToolRouter`, including the `fastmcp` client lifecycle, handling of `TextContent`, `ImageContent`, and `EmbeddedResource` types from MCP [agent/core/tools.py:83-107](), and the conversion of these results into strings for the LLM.
For details, see [ToolRouter and MCP Integration](#3.1).

### 3.2 HF Jobs Tool
The `hf_jobs` tool is the primary mechanism for heavy compute [agent/tools/jobs_tool.py:21](). It allows the agent to submit Python scripts or Docker containers to Hugging Face infrastructure via the `HfJobsTool` class [agent/tools/jobs_tool.py:21](). It supports hardware selection, log streaming, and job status tracking.
For details, see [HF Jobs Tool](#3.2).

### 3.3 Sandbox Tool
The `sandbox_create` tool provisions a remote environment (HF Space) where the agent can execute shell commands and edit code. In local execution mode, these are swapped for local tool handlers which use `subprocess` and `pathlib` to interact with the host machine.
For details, see [Sandbox Tool](#3.3).

### 3.4 Research Tool and Papers Discovery
This category includes the `research` sub-agent and the `hf_papers` suite [agent/core/tools.py:48-50](). It enables the agent to search for trending papers, read PDFs, and explore citation graphs [agent/core/tools.py:48-50]().
For details, see [Research Tool and Papers Discovery](#3.4).

### 3.5 HF Repository and GitHub Tools
Tools for source control and asset management. `hf_repo_files_handler` [agent/core/tools.py:40]() and `hf_repo_git_handler` [agent/core/tools.py:44]() handle Hugging Face Hub interactions, while GitHub tools allow searching for examples and reading repository structures [agent/tools/__init__.py:9-20]().
For details, see [HF Repository and GitHub Tools](#3.5).

### 3.6 Documentation and Dataset Tools
Tools for knowledge retrieval and data inspection [agent/tools/dataset_tools.py:1-6](). `inspect_dataset` provides comprehensive analysis including schema, splits, and sample rows in parallel for speed [agent/tools/dataset_tools.py:35-61](). Documentation tools provide access to library docs and API specs.
For details, see [Documentation and Dataset Tools](#3.6).

---

## Tool System Component Map

The tool system bridges the agent's logic with specific Python handlers and external APIs.

**Diagram: Tool System Mapping**
```mermaid
graph LR
    subgraph "ToolRouter [agent/core/tools.py]"
        direction TB
        B_TOOLS["Built-in Tools"]
        MCP_TOOLS["MCP Tools"]
    end

    subgraph "Subsystems"
        JOBS["Jobs System [agent/tools/jobs_tool.py]"]
        RESEARCH["Research Sub-agent [agent/tools/research_tool.py]"]
        SANDBOX["Sandbox/Shell [agent/tools/sandbox_tool.py]"]
        DATASETS["Dataset Inspection [agent/tools/dataset_tools.py]"]
        LOCAL["Local Ops [agent/tools/local_tools.py]"]
    end

    B_TOOLS -->|"hf_jobs"| JOBS
    B_TOOLS -->|"research"| RESEARCH
    B_TOOLS -->|"sandbox_create"| SANDBOX
    B_TOOLS -->|"hf_inspect_dataset"| DATASETS
    B_TOOLS -.->|"local_mode=True"| LOCAL
    
    MCP_TOOLS -->|"Remote Call"| ExternalServer["External MCP Servers"]
```

**Sources:**
- Tool Spec Imports: [agent/core/tools.py:16-52]()
- Dataset inspection logic: [agent/tools/dataset_tools.py:35-145]()
- Tool exports: [agent/tools/__init__.py:5-42]()

---

# Page: ToolRouter and MCP Integration

# ToolRouter and MCP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/core/tools.py](agent/core/tools.py)
- [agent/tools/__init__.py](agent/tools/__init__.py)
- [agent/tools/dataset_tools.py](agent/tools/dataset_tools.py)
- [agent/tools/utilities.py](agent/tools/utilities.py)

</details>



The purpose of this page is to document how `ToolRouter` initializes, registers built-in and MCP tools, dispatches calls, converts MCP content to strings, and enforces the `NOT_ALLOWED_TOOL_NAMES` blocklist, along with `fastmcp.Client` lifecycle management and OpenAPI tool registration.

The `ToolRouter` is the central orchestration component for the agent's tool-calling capabilities. It manages the registration, discovery, and execution of three distinct types of tools: built-in Python handlers, external Model Context Protocol (MCP) tools, and dynamically loaded OpenAPI specifications. It provides a unified interface for the LLM to interact with these tools by abstracting the underlying communication protocols (direct function calls vs. MCP JSON-RPC).

## ToolRouter Initialization and Architecture

The `ToolRouter` is initialized with a configuration of MCP servers and an optional Hugging Face token for authenticated requests to remote services.

### Initialization Workflow
1.  **Built-in Registration**: It immediately populates its internal `tools` dictionary by calling `create_builtin_tools` [agent/core/tools.py:137-138]().
2.  **MCP Client Setup**: If `mcp_servers` are provided in the config, it initializes a `fastmcp.Client`. It automatically injects the `hf_token` into the authorization headers for all configured MCP servers [agent/core/tools.py:141-150]().
3.  **Lazy Initialization**: MCP tools and OpenAPI tools are not loaded until specific registration methods are called (usually during the agent's pre-flight phase).

### ToolRouter Entity Mapping
The following diagram illustrates how the `ToolRouter` bridges the gap between the LLM's natural language requests and the underlying code entities.

**Diagram: ToolRouter Entity Space Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        LLM_CALL["Tool Call (name, arguments)"]
    end

    subgraph "CodeEntitySpace"
        TR["ToolRouter Class [agent/core/tools.py]"]
        TS["ToolSpec Dataclass [agent/core/tools.py]"]
        TS_NAME["name: str"]
        TS_DESC["description: str"]
        TS_PARAMS["parameters: dict"]
        TS_HANDLER["handler: Callable | None"]
        
        TR -- "manages" --> TS
        TS --> TS_NAME
        TS --> TS_DESC
        TS --> TS_PARAMS
        TS --> TS_HANDLER
    end

    subgraph "ExecutionLogic"
        BUILTIN["Built-in Handlers (e.g., hf_jobs_handler) [agent/core/tools.py]"]
        MCP_EXEC["mcp_client.call_tool() [fastmcp.Client]"]
    end

    LLM_CALL --> TR
    TS_HANDLER -- "If Present" --> BUILTIN
    TS_HANDLER -- "If None" --> MCP_EXEC
```
Sources: [agent/core/tools.py:112-121](), [agent/core/tools.py:122-150]()

## Tool Registration Lifecycle

The system supports three categories of tools, each with a different registration mechanism:

| Tool Category | Registration Method | Source / Mechanism |
| :--- | :--- | :--- |
| **Built-in** | `create_builtin_tools` | Hardcoded list of local Python functions (e.g., `hf_jobs`, `research_tool`) [agent/core/tools.py:137-138](). |
| **MCP** | `register_mcp_tools` | Discovered via `mcp_client.list_tools()` from remote/external MCP servers [agent/core/tools.py:156-175](). |
| **OpenAPI** | `register_openapi_tool` | Fetches specification via `_get_api_search_tool_spec` and assigns `search_openapi_handler` [agent/core/tools.py:177-196](). |

Sources: [agent/core/tools.py:137-196]()

### The Blocklist (`NOT_ALLOWED_TOOL_NAMES`)
To prevent naming collisions or to disable specific tools provided by MCP servers that the agent should handle via its own optimized built-in versions, the `ToolRouter` enforces a blocklist.
The current blocklist includes: `["hf_jobs", "hf_doc_search", "hf_doc_fetch", "hf_whoami"]` [agent/core/tools.py:61]().
During `register_mcp_tools`, any tool name found in this list is skipped [agent/core/tools.py:161-163]().

Sources: [agent/core/tools.py:61](), [agent/core/tools.py:161-163]()

## MCP Integration and Content Conversion

The `ToolRouter` utilizes the `fastmcp` library to communicate with MCP servers. When an MCP tool is called, the `ToolRouter` acts as a proxy.

### MCP Content to String Conversion
MCP servers return structured content blocks which may include text, images, or embedded resources. Since the LLM requires a string response for the tool output, the `convert_mcp_content_to_string` function serializes these blocks [agent/core/tools.py:64-109]().

**Data Flow: MCP Response Serialization**
```mermaid
graph LR
    subgraph "MCPServerResponse"
        TC["TextContent [mcp.types]"]
        IC["ImageContent [mcp.types]"]
        ER["EmbeddedResource [mcp.types]"]
    end

    subgraph "convert_mcp_content_to_string [agent/core/tools.py]"
        EXTRACT["Extraction Logic"]
    end

    TC --> EXTRACT
    IC --> EXTRACT
    ER --> EXTRACT
    
    EXTRACT --> RESULT["Joined String (\n separator)"]
    RESULT --> LLM["LLM Context"]
```
Sources: [agent/core/tools.py:64-109]()

*   **TextContent**: The `.text` field is extracted directly [agent/core/tools.py:84-86]().
*   **ImageContent**: Converted to a placeholder string `[Image: {mimeType}]` [agent/core/tools.py:87-90]().
*   **EmbeddedResource**: Attempts to extract `.text`. If only `.blob` is present, it returns a `[Binary data: ...]` placeholder [agent/core/tools.py:91-104]().

Sources: [agent/core/tools.py:64-109]()

## Dispatching Tool Calls

The `call_tool` method is the primary entry point for execution. It distinguishes between built-in tools (which have a defined `handler`) and MCP tools (where `handler` is `None`).

### Dispatch Logic
1.  **Lookup**: Retrieve the `ToolSpec` from the internal `tools` map [agent/core/tools.py:208]().
2.  **Built-in Branch**: If `tool_spec.handler` exists, it is awaited with the provided arguments [agent/core/tools.py:211-212]().
3.  **MCP Branch**: If no handler exists, the router calls `self.mcp_client.call_tool(name, arguments)`. The resulting content is then passed through `convert_mcp_content_to_string` [agent/core/tools.py:215-218]().
4.  **Error Handling**: MCP-specific exceptions (`ToolError`) are caught and returned as error strings to prevent the agent loop from crashing [agent/core/tools.py:219-221]().

**Sequence: Tool Dispatch Flow**
```mermaid
sequenceDiagram
    participant A as Agent Loop
    participant TR as ToolRouter [agent/core/tools.py]
    participant H as Built-in Handler [agent/tools/*]
    participant C as MCP Client [fastmcp.Client]

    A->>TR: call_tool(name, args)
    TR->>TR: Get ToolSpec
    alt handler is present
        TR->>H: await handler(args)
        H-->>TR: (output, is_error)
    else handler is None
        TR->>C: call_tool(name, args)
        C-->>TR: MCP Content Blocks
        TR->>TR: convert_mcp_content_to_string()
    end
    TR-->>A: (string_output, is_error)
```
Sources: [agent/core/tools.py:204-226]()

---

# Page: HF Jobs Tool

# HF Jobs Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/core/hub_artifacts.py](agent/core/hub_artifacts.py)
- [agent/prompts/system_prompt_v3.yaml](agent/prompts/system_prompt_v3.yaml)
- [agent/tools/jobs_tool.py](agent/tools/jobs_tool.py)
- [agent/tools/trackio_seed.py](agent/tools/trackio_seed.py)
- [tests/unit/test_hub_artifacts.py](tests/unit/test_hub_artifacts.py)
- [tests/unit/test_sandbox_auto_start.py](tests/unit/test_sandbox_auto_start.py)
- [tests/unit/test_trackio_space_ids.py](tests/unit/test_trackio_space_ids.py)

</details>



The `hf_jobs` tool provides the agent with the ability to provision and manage remote compute resources on Hugging Face cloud infrastructure. It abstracts the complexity of job submission, hardware selection, and environment configuration, allowing the agent to execute long-running training, fine-tuning, or data processing tasks outside the local sandbox environment.

Sources: [agent/tools/jobs_tool.py:1-69]()

## Overview and Execution Modes

The tool supports two primary modes of execution, determined by the `command` or `script` parameters provided to the `hf_jobs` function `[agent/tools/jobs_tool.py:204-222]()`.

### 1. Python Execution (via `uv`)
This is the preferred mode for running Python scripts. It utilizes the `uv` package manager to handle dependencies dynamically without requiring a custom Docker image.
*   **Mechanism**: The tool wraps the provided script (either a URL, a file path, or raw code) into a `uv run` command `[agent/tools/jobs_tool.py:157-174]()`.
*   **Inline Scripts**: If raw Python code is provided (detected by the presence of a newline), the tool base64-encodes the script and pipes it into `uv run -` via a shell wrapper to avoid filesystem persistence issues in the job container `[agent/tools/jobs_tool.py:177-190]()`.
*   **Dependencies**: The agent can specify `with_deps` which are passed as `--with` flags to `uv`. The tool automatically injects `hf-transfer` to accelerate data movement `[agent/tools/jobs_tool.py:192-201]()`.

### 2. Docker Execution
For non-Python workloads or custom environments, the tool can submit arbitrary shell commands.
*   **Mechanism**: If a `command` is provided instead of a `script`, the tool executes the command directly within the specified container image.
*   **Default Image**: When using `uv` for Python scripts, the tool defaults to `ghcr.io/astral-sh/uv:python3.12-bookworm` `[agent/tools/jobs_tool.py:67]()`.

Sources: [agent/tools/jobs_tool.py:66-222]()

## Hardware Flavors

The tool exposes a variety of hardware configurations, categorized by compute type. The agent selects these using the `hardware` parameter.

| Category | Flavors | Specs (vCPU/RAM/VRAM) |
| :--- | :--- | :--- |
| **CPU** | `cpu-basic`, `cpu-upgrade` | 2-8 vCPU, 16-32GB RAM `[agent/tools/jobs_tool.py:38, 57]()` |
| **NVIDIA T4** | `t4-small`, `t4-medium` | 4-8 vCPU, 15-30GB RAM, 16GB VRAM `[agent/tools/jobs_tool.py:40-41, 59]()` |
| **NVIDIA A10G** | `a10g-small` to `a10g-largex4` | 4-48 vCPU, 15-184GB RAM, 24-96GB VRAM `[agent/tools/jobs_tool.py:42-45, 60-61]()` |
| **NVIDIA A100** | `a100-large` to `a100x8` | 12-96 vCPU, 142-1136GB RAM, 80-640GB VRAM `[agent/tools/jobs_tool.py:46-48, 62]()` |
| **NVIDIA L4/L40S** | `l4x1`, `l40sx8`, etc. | Up to 192 vCPU and 384GB VRAM `[agent/tools/jobs_tool.py:49-53, 63-64]()` |

Sources: [agent/tools/jobs_tool.py:37-65]()

## Implementation and Code Architecture

The following diagram bridges the natural language conceptual space of job execution modes to the concrete code entities within `agent/tools/jobs_tool.py`.

Title: "Natural Language to Code Entity Mapping for HF Jobs"
```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        PythonExec["Python Script Execution via uv"]
        DockerExec["Docker Command Execution"]
        InlineWrap["Inline Script Base64 Wrapper"]
        EnvInjection["Environment Variables Injection"]
    end

    subgraph CodeSpace["Code Entity Space"]
        ResolveCmd["_resolve_uv_command()"]
        BuildCmd["_build_uv_command()"]
        WrapScript["_wrap_inline_script()"]
        AddEnv["_add_environment_variables()"]
        AddDefaultEnv["_add_default_env()"]
    end

    PythonExec --> ResolveCmd
    DockerExec --> BuildCmd
    InlineWrap --> WrapScript
    EnvInjection --> AddEnv
    EnvInjection --> AddDefaultEnv
```
Sources: [agent/tools/jobs_tool.py:115-190](), [agent/tools/jobs_tool.py:204-222]()

## Log Streaming, Filtering, and Retry Logic

When the agent requests logs using the `logs` operation, the tool implements a robust retrieval and formatting mechanism:
1.  **ANSI Stripping**: Removes terminal color codes for cleaner LLM processing via `_strip_ansi` `[agent/tools/jobs_tool.py:111-112]()`.
2.  **UV Filtering**: To save context window space, `_filter_uv_install_output` truncates the verbose `uv` package installation logs, keeping only the summary line `[agent/tools/jobs_tool.py:70-105]()`.
3.  **Error Handling**: The tool catches `HfHubHTTPError` and checks for billing-related issues using `is_billing_error` `[agent/tools/jobs_tool.py:17, 21]()`.

Sources: [agent/tools/jobs_tool.py:15-112]()

## Scheduled Jobs

Beyond immediate execution, the tool supports **Scheduled Jobs** (cron-like functionality). This allows the agent to set up recurring tasks such as daily model evaluations or dataset updates.

**Supported Scheduled Operations:**
*   `scheduled run`: Creates a new schedule with a cron expression.
*   `scheduled ps`: Lists all active schedules `[agent/tools/jobs_tool.py:32]()`.
*   `scheduled suspend` / `resume`: Pauses or restarts a schedule without deleting it.
*   `scheduled delete`: Removes the schedule.

Sources: [agent/tools/jobs_tool.py:28-33]()

## Trackio Seeding and Artifact Bootstrapping

The tool includes logic to bootstrap remote jobs with monitoring and telemetry via `agent.tools.trackio_seed`:
*   **Trackio Dashboard**: The function `ensure_trackio_dashboard` seeds an HF Space with a monitoring dashboard (`app.py`, `requirements.txt`, `README.md`) and mounts a data bucket at `/data` `[agent/tools/trackio_seed.py:158-172]()`. This ensures that metrics generated by the job are visible in a web UI `[agent/tools/trackio_seed.py:11-18]()`.

The following sequence diagram illustrates the end-to-end job submission data flow connecting the agent prompt configuration, jobs tool, trackio seeder, and the Hugging Face cloud infrastructure.

Title: "Job Submission Data Flow"
```mermaid
sequenceDiagram
    participant A as "system_prompt_v3.yaml"
    participant JT as "jobs_tool.py"
    participant TS as "trackio_seed.py"
    participant UA as "huggingface_hub.HfApi"
    participant HF as "HF Cloud Infra"

    A->>JT: "hf_jobs(operation='run', script='...')"
    JT->>TS: "ensure_trackio_dashboard()"
    TS->>UA: "create_bucket() / set_space_volumes()"
    JT->>JT: "_resolve_uv_command()"
    Note over JT: Wraps script in uv run + base64 if inline
    JT->>JT: "_add_environment_variables()"
    Note over JT: Injects HF_TOKEN & TQDM_DISABLE
    JT->>UA: "create_job(hardware, image, command, env)"
    UA->>HF: "POST /api/jobs"
    HF-->>UA: "Job ID (e.g., 'job-123')"
    UA-->>JT: "Job Object"
    JT-->>A: "ToolResult(content='Job started: job-123')"
```
Sources: [agent/tools/jobs_tool.py:131-148](), [agent/tools/trackio_seed.py:158-172](), [agent/prompts/system_prompt_v3.yaml:13-20]()

## Session-Aware Job Tracking and Utilities

The tool integrates with the session context to ensure that jobs are tracked across conversation turns. When a job is created, its ID is returned to the LLM, allowing subsequent turns to call `operation="logs"` or `operation="cancel"` using that ID.

To make the output readable for the LLM, the tool uses utility functions imported from `agent.tools.utilities` to convert raw API responses into structured Markdown tables or detailed blocks:
*   `format_jobs_table`: Summarizes multiple jobs (ID, Status, Runtime) `[agent/tools/jobs_tool.py:30]()`.
*   `format_job_details`: Provides a deep dive into a single job's configuration `[agent/tools/jobs_tool.py:29]()`.
*   `format_scheduled_jobs_table`: Displays cron schedules and their next run times `[agent/tools/jobs_tool.py:32]()`.

Sources: [agent/tools/jobs_tool.py:28-33]()

---

# Page: Sandbox Tool

# Sandbox Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/tools/edit_utils.py](agent/tools/edit_utils.py)
- [agent/tools/local_tools.py](agent/tools/local_tools.py)
- [agent/tools/sandbox_client.py](agent/tools/sandbox_client.py)
- [agent/tools/sandbox_tool.py](agent/tools/sandbox_tool.py)
- [scripts/sweep_orphan_sandboxes.py](scripts/sweep_orphan_sandboxes.py)
- [tests/integration/test_live_sandbox_auth.py](tests/integration/test_live_sandbox_auth.py)
- [tests/unit/test_sandbox_api_auth.py](tests/unit/test_sandbox_api_auth.py)
- [tests/unit/test_sandbox_private_spaces.py](tests/unit/test_sandbox_private_spaces.py)
- [tests/unit/test_sandbox_yolo_budget.py](tests/unit/test_sandbox_yolo_budget.py)

</details>



The Sandbox Tool system provides the agent with a persistent, remote Linux environment for executing code, managing files, and testing ML workflows. It bridges the gap between the agent's natural language reasoning and concrete code execution by provisioning Hugging Face Spaces as ephemeral development environments.

## Overview and Purpose

The system is designed around the `sandbox_create` tool and a suite of operational tools (`bash`, `read`, `write`, `edit`) [agent/tools/sandbox_tool.py:4-7](). 

Key features include:
*   **Remote Provisioning**: Dynamically duplicates a template Space (`burtenshaw/sandbox`) to create a private Linux environment [agent/tools/sandbox_client.py:10, 49-50]().
*   **Hardware Flexibility**: Supports various hardware tiers, from `cpu-basic` to high-end GPUs like `a100-large` [agent/tools/sandbox_client.py:51-59]().
*   **Auto-Creation**: For normal CPU work, a `cpu-basic` sandbox is started automatically for each session [agent/tools/sandbox_tool.py:8-10, 314-319]().
*   **Local Fallback**: For CLI-mode execution, the system provides `local_tools.py` as a drop-in replacement that executes commands directly on the host machine [agent/tools/local_tools.py:1-7]().
*   **TrackIO Integration**: Automatically seeds the sandbox with a `trackio` dashboard for experiment tracking [agent/tools/sandbox_tool.py:34-35, 127-146]().
*   **Cost Management**: Integrates with the YOLO budget system to track and cap spending on paid hardware [agent/tools/sandbox_tool.py:149-207]().

Sources: [agent/tools/sandbox_tool.py:1-35](), [agent/tools/sandbox_client.py:1-69](), [agent/tools/local_tools.py:1-7]().

## Architecture and Data Flow

The Sandbox architecture consists of a client-side manager within the agent and a server-side FastAPI application running inside the remote Space.

### Sandbox Lifecycle Diagram

This diagram illustrates the transition from a user request to a provisioned `Sandbox` instance and its subsequent communication with the `sandbox_server.py`.

```mermaid
graph TD
    subgraph "AgentRuntime"
        A["agent_loop.py"] -- "calls" --> B["sandbox_create_handler"]
        B -- "instantiates" --> C["Sandbox.create (sandbox_client.py)"]
        C -- "duplicates" --> D["TEMPLATE_SPACE (burtenshaw/sandbox)"]
    end

    subgraph "HFInfrastructure"
        D -- "provisions" --> E["NewSpaceInstance"]
        E -- "runs" --> F["sandbox_server.py"]
    end

    subgraph "CommunicationBridge"
        C -- "POST /api/bash" --> F
        C -- "POST /api/read" --> F
        C -- "POST /api/write" --> F
        C -- "POST /api/edit" --> F
    end

    F -- "executes" --> G["subprocess.Popen / os.replace"]
```
Sources: [agent/tools/sandbox_client.py:9-35](), [agent/tools/sandbox_client.py:100-110](), [agent/tools/sandbox_tool.py:304-312]().

### Implementation Details

#### Provisioning Logic
The `_ensure_sandbox` function handles the lifecycle of the remote environment [agent/tools/sandbox_tool.py:284](). It retrieves the user's HF token, determines the owner via `resolve_jobs_namespace`, and calls `Sandbox.create` in a separate thread using `asyncio.to_thread` to avoid blocking the asyncio event loop [agent/tools/sandbox_tool.py:314-343]().

#### YOLO Budget Integration
For non-default hardware, the system starts a renewal loop `_sandbox_yolo_renewal_loop` [agent/tools/sandbox_tool.py:143-148](). This loop periodically checks the session budget via `reserve_session_budget` and `reconcile_budget_reservation` [agent/tools/sandbox_tool.py:169-183](). If the cap is reached, it triggers an early teardown via `teardown_session_sandbox` [agent/tools/sandbox_tool.py:198]().

#### Cancellation Bridge
Because sandbox creation (especially on GPU hardware) can take several minutes, the system implements a cancellation bridge. It uses a `threading.Event` (`cancel_flag`) that is set if the agent's execution is interrupted [agent/tools/sandbox_tool.py:348-356](). This flag is passed to the `Sandbox.create` call, which polls it during the Space's "building" and "startup" phases [agent/tools/sandbox_client.py:318-325]().

#### Filesystem Heuristics
The tool includes a `_looks_like_path` utility to distinguish between inline code and file paths [agent/tools/sandbox_tool.py:80-97](). This allows the agent to pass a path to the `bash` tool, which the system automatically resolves by reading the file content from the sandbox using `resolve_sandbox_script` [agent/tools/sandbox_tool.py:100-124]().

Sources: [agent/tools/sandbox_tool.py:80-207](), [agent/tools/sandbox_client.py:310-330]().

## The Sandbox Server (`sandbox_server.py`)

The remote Space runs a minimal FastAPI server embedded as a string within the client [agent/tools/sandbox_client.py:101-102](). It provides the following core endpoints:

| Endpoint | Request Model | Description |
| :--- | :--- | :--- |
| `/api/bash` | `BashReq` | Executes shell commands via `subprocess.Popen`. Supports timeout and output truncation [agent/tools/sandbox_client.py:276-302](). |
| `/api/read` | `ReadReq` | Reads file contents with support for `offset` and `limit` to handle large files [agent/tools/sandbox_client.py:313-333](). |
| `/api/write` | `WriteReq` | Performs atomic writes using `_atomic_write` (temp file + `os.replace`) [agent/tools/sandbox_client.py:335-343, 136-157](). |
| `/api/edit` | `EditReq` | Applies fuzzy-matching replacements using `_fuzzy_find_original` [agent/tools/sandbox_client.py:345-364, 219-234](). |

### Output Management
To prevent context window overflow, the server truncates bash output to 25,000 characters [agent/tools/sandbox_client.py:114-116](). If output exceeds this limit, it saves the full content to a temporary file (`/tmp/bash_output_*.txt`) and provides the path to the agent for targeted reading [agent/tools/sandbox_client.py:118-134]().

Sources: [agent/tools/sandbox_client.py:101-364]().

## Local Tools Replacement

When the agent runs in CLI mode, the `local_tools.py` module provides handlers that mirror the sandbox tool specifications but execute operations directly on the local machine [agent/tools/local_tools.py:1-7]().

### Local Execution Flow

```mermaid
graph LR
    subgraph "LocalExecution"
        H["_bash_handler"] -- "calls" --> I["subprocess.run"]
        J["_read_handler"] -- "calls" --> K["Path.read_text"]
        L["_write_handler"] -- "calls" --> M["_atomic_write"]
        N["_edit_handler"] -- "calls" --> O["apply_edit (edit_utils.py)"]
    end

    I -- "interacts" --> P["LocalOS"]
    K -- "interacts" --> P
    M -- "interacts" --> P
```

Sources: [agent/tools/local_tools.py:1-197](), [agent/tools/edit_utils.py:159-176]().

### Safety and Validation
*   **Read-before-Write**: To prevent accidental data loss, `local_tools` enforces a "read-before-write/edit" policy. The agent must call `read` on a file before it is allowed to `write` or `edit` it [agent/tools/local_tools.py:29-30, 175-179]().
*   **Python Validation**: When writing `.py` files, the system uses `validate_python` from `edit_utils.py` to check for syntax errors before committing the change [agent/tools/local_tools.py:185-192]().

Sources: [agent/tools/local_tools.py:29-192](), [agent/tools/edit_utils.py:1-6]().

## Orphan Cleanup

To manage costs and hygiene, the system includes mechanisms to delete stale sandboxes.
*   **Session Cleanup**: `teardown_session_sandbox` deletes the sandbox Space when a session ends [agent/tools/sandbox_tool.py:255-279]().
*   **Automatic Sweeper**: The `_cleanup_user_orphan_sandboxes` function runs during `sandbox_create` to delete Spaces matching the `sandbox-<8hex>` pattern that haven't been modified in over an hour [agent/tools/sandbox_tool.py:215-253, 43]().
*   **Admin Sweep Script**: A standalone script `sweep_orphan_sandboxes.py` provides a backstop for deleting orphans across the entire organization using an admin token [scripts/sweep_orphan_sandboxes.py:1-58](). It uses a naming pattern match `sandbox-[a-f0-9]{8}$` to identify candidates [scripts/sweep_orphan_sandboxes.py:71, 80-93]().

Sources: [agent/tools/sandbox_tool.py:215-279](), [scripts/sweep_orphan_sandboxes.py:1-122]().

---

# Page: Research Tool and Papers Discovery

# Research Tool and Papers Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/core/effort_probe.py](agent/core/effort_probe.py)
- [agent/tools/papers_tool.py](agent/tools/papers_tool.py)
- [agent/tools/research_tool.py](agent/tools/research_tool.py)
- [agent/tools/web_search_tool.py](agent/tools/web_search_tool.py)
- [agent/utils/terminal_display.py](agent/utils/terminal_display.py)
- [tests/unit/test_web_search_tool.py](tests/unit/test_web_search_tool.py)

</details>



The research system in `ml-intern` is designed to solve the "knowledge cutoff" and "API hallucination" problems common in LLMs by enforcing a literature-first workflow. It utilizes a specialized sub-agent pattern to perform deep technical dives without exhausting the main conversation's context window.

Sources: [agent/tools/research_tool.py:1-8]()

## The Research Sub-Agent Pattern

The research sub-agent is a focused LLM context spawned via the `research` tool [agent/tools/research_tool.py:2-8](). It operates independently of the main conversation history to prevent context pollution and token bloat [agent/tools/research_tool.py:4-5](). It utilizes `litellm.acompletion` to run its own agentic loop [agent/tools/research_tool.py:15]() with a restricted read-only subset of tools defined in `RESEARCH_TOOL_NAMES` [agent/tools/research_tool.py:38-51]().

### Context Management and Token Budgets
The sub-agent has a dedicated token budget managed within the research loop:
- **Warning Threshold**: 170,000 tokens (`_RESEARCH_CONTEXT_WARN`), at which point the sub-agent is instructed to wrap up its findings [agent/tools/research_tool.py:32-34]().
- **Maximum Limit**: 190,000 tokens (`_RESEARCH_CONTEXT_MAX`), at which point the loop is force-terminated and whatever content exists is returned [agent/tools/research_tool.py:33-35]().

To optimize costs and performance, the sub-agent utilizes prompt caching for tool definitions and system messages via `with_prompt_caching` and `with_prompt_cache_params` [agent/tools/research_tool.py:21-25](). Telemetry and YOLO budget checks are handled via `_record_research_llm_call` and `maybe_pause_yolo_after_spend` [agent/tools/research_tool.py:76-95]().

### Data Flow: Research Sub-Agent Spawning

This diagram shows how the main agent invokes the research sub-agent to delegate complex literature and documentation tasks.

```mermaid
sequenceDiagram
    participant "MainAgent" as "agent_loop.py"
    participant "ResearchTool" as "research_tool.py"
    participant "SubAgent" as "litellm.acompletion"
    participant "ExternalAPI" as "papers_tool.py"

    "MainAgent"->>"ResearchTool": "research(task, context)"
    "ResearchTool"->>"SubAgent": "Initialize with RESEARCH_SYSTEM_PROMPT"
    loop "Research Loop"
        "SubAgent"->>"ExternalAPI": "Call hf_papers / github_read_file"
        "ExternalAPI"-->>"SubAgent": "Return paper text / code"
        "SubAgent"->>"SubAgent": "Update internal history"
        Note over "SubAgent": "Check context via _RESEARCH_CONTEXT_MAX"
    end
    "SubAgent प्रमाण"->>"ResearchTool": "Final Summary (Recipe Table)"
    "ResearchTool"-->>"MainAgent": "ToolResult (formatted summary)"
```
Sources: [agent/tools/research_tool.py:2-35](), [agent/tools/research_tool.py:54-95](), [agent/core/prompt_caching.py:16-25]()

## The `hf_papers` Tool and Semantic Scholar Integration

The `hf_papers` tool is the primary interface for literature discovery, combining the Hugging Face Papers API with Semantic Scholar (S2) for citation graph analysis [agent/tools/papers_tool.py:2-7]().

### Core Operations
| Operation | Implementation | Description |
| :--- | :--- | :--- |
| `search` | `_s2_get_json` | Search via S2 with filters for citations and dates [agent/tools/papers_tool.py:104-120](). |
| `citation_graph` | `_s2_get_json` | Crawls references and citations with influence flags [agent/tools/papers_tool.py:104-120](). |
| `read_paper` | `_parse_paper_html` | Scrapes Arxiv HTML to extract methodology and results [agent/tools/papers_tool.py:128-201](). |
| `snippet_search` | S2 API | Semantic search across 12M+ full-text passages [agent/tools/research_tool.py:139](). |
| `find_datasets` | HF API | Finds Hub datasets linked to specific Arxiv IDs [agent/tools/research_tool.py:141](). |

### Semantic Scholar Integration Mechanics
The tool maintains a persistent cache `_s2_cache` (capped at `_S2_CACHE_MAX = 500` entries) keyed by path and sorted parameters [agent/tools/papers_tool.py:46-59](). Authentication is handled via `S2_API_KEY` in `S2_HEADERS` [agent/tools/papers_tool.py:41-42](). Robust retry logic is implemented in `_s2_request`, handling HTTP `429` (Rate Limit) and `5xx` server errors with exponential backoff [agent/tools/papers_tool.py:62-101]().

Sources: [agent/tools/papers_tool.py:40-120](), [agent/tools/research_tool.py:132-143]()

## Web Search and Auxiliary Research Tools

In addition to academic papers, the research sub-agent relies on DuckDuckGo HTML search (`execute_web_search`) and GitHub code discovery tools to bridge theoretical findings with functional code [agent/tools/web_search_tool.py:1-27](), [agent/tools/research_tool.py:45-48]().

- **DuckDuckGo Search**: `execute_web_search` fetches DuckDuckGo's HTML endpoint, extracts result links via `_AnchorParser`, decodes redirects, and applies domain allow/block filters before returning JSON search hits [agent/tools/web_search_tool.py:1-173]().
- **GitHub Integration**: Tools like `github_find_examples`, `github_list_repos`, and `github_read_file` allow the sub-agent to retrieve concrete implementation examples from repositories such as `transformers` and `trl` [agent/tools/research_tool.py:45-47]().
- **Documentation Explorer**: `explore_hf_docs`, `fetch_hf_docs`, and `find_hf_api` fetch specific library references [agent/tools/research_tool.py:41-43]().

Sources: [agent/tools/web_search_tool.py:1-173](), [agent/tools/research_tool.py:38-51]()

## Methodology and Recipe Extraction

The agent is explicitly instructed in `RESEARCH_SYSTEM_PROMPT` to bypass abstracts and focus on methodology sections (sections 3, 4, and 5) to extract actionable "Recipes" [agent/tools/research_tool.py:98-118]().

### Recipe Table Format
The sub-agent outputs findings in a structured format:
1. **Paper**: Metadata (Arxiv ID, date, title).
2. **Result**: Exact benchmark scores and metrics.
3. **Dataset**: Name, size, and Hub availability verified via `hf_inspect_dataset` (checking required schema keys like `"messages"`, `"prompt"/"completion"`, or `"chosen"/"rejected"`) [agent/tools/research_tool.py:114-150]().
4. **Method**: Hyperparameters (learning rate, batch size, optimizer, schedule).

### Code Entity Mapping: Literature to Implementation

This diagram maps natural language research goals to the specific code functions and tools responsible for executing them.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Goal["'Find best SFT recipe for Llama-3'"]
        Findings["'Use Dataset X with LR 2e-5'"]
    end

    subgraph "CodeEntitySpace"
        PT["hf_papers() in papers_tool.py"]
        DT["hf_inspect_dataset() in research_tool.py"]
        GT["github_read_file() in research_tool.py"]
        RT["research_tool.py"]
        PH["_parse_paper_html() in papers_tool.py"]
    end

    Goal --> RT
    RT --> PT
    PT -- "read_paper" --> PH
    PH --> Findings
    Findings -- "VerifySchema" --> DT
    Findings -- "GetTrainerCode" --> GT
```
Sources: [agent/tools/research_tool.py:38-51](), [agent/tools/research_tool.py:114-150](), [agent/tools/papers_tool.py:128-137]()

## Reasoning Effort Probing in Sub-Agents

When models are initialized or switched, the system performs an effort probe via `probe_effort` to determine whether the target model supports reasoning effort parameters (`max`, `high`, `medium`, etc.) [agent/core/effort_probe.py:1-7], [agent/core/effort_probe.py:153-158]().

### The Probe Cascade Mechanics
1. **Ping**: Fires a cheap 64-token request (`_PROBE_MAX_TOKENS`) with a 15-second timeout (`_PROBE_TIMEOUT`) [agent/core/effort_probe.py:51-55]().
2. **Cascade**: If the provider rejects an effort level, `probe_effort` walks down `_EFFORT_CASCADE` (e.g., `max` → `xhigh` → `high` → `medium` → `low`) [agent/core/effort_probe.py:42-49]().
3. **Outcome Caching**: The resulting `ProbeOutcome` caches `effective_effort` on the session to prevent redundant network pings [agent/core/effort_probe.py:6-7], [agent/core/effort_probe.py:66-78]().
4. **Error Classification**: Distinguishes between transient network errors (`_is_transient`), unsupported thinking features (`_is_thinking_unsupported`), and invalid effort levels (`_is_invalid_effort`) [agent/core/effort_probe.py:80-150]().

Sources: [agent/core/effort_probe.py:1-180]()

---

# Page: HF Repository and GitHub Tools

# HF Repository and GitHub Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/core/hf_access.py](agent/core/hf_access.py)
- [agent/tools/github_find_examples.py](agent/tools/github_find_examples.py)
- [agent/tools/github_list_repos.py](agent/tools/github_list_repos.py)
- [agent/tools/github_read_file.py](agent/tools/github_read_file.py)
- [agent/tools/hf_repo_files_tool.py](agent/tools/hf_repo_files_tool.py)
- [agent/tools/hf_repo_git_tool.py](agent/tools/hf_repo_git_tool.py)
- [tests/unit/test_hf_access.py](tests/unit/test_hf_access.py)

</details>



The ml-intern agent interacts with the machine learning ecosystem primarily through two platforms: **Hugging Face Hub** and **GitHub**. This page details the tools used to manage repositories, discover examples, and persist data across these platforms, as well as the underlying authentication logic.

## Overview of Repository Tools

The system categorizes repository interactions into two main domains:
1. **Hugging Face Hub Tools**: Specialized for ML lifecycle management, including model/dataset versioning, PR management, and repository tree manipulation.
2. **GitHub Tools**: Specialized for research and discovery, allowing the agent to find implementation examples, tutorials, and library source code via fuzzy search and notebook conversion.

### Data Flow and Integration

The following diagram illustrates how the agent uses these tools to bridge the gap between "Research" and "Implementation" phases, mapping natural language user intent directly to code entities and repository execution flows.

**Discovery to Implementation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        A["'Find a Llama fine-tuning script'"]
    end

    subgraph "Code Entity Space (GitHub Tools)"
        B["github_list_repos"] --> C["github_find_examples"]
        C --> D["github_read_file"]
    end

    subgraph "Code Entity Space (HF Hub Tools)"
        E["HfRepoFilesTool.execute('read')"]
        F["HfRepoGitTool.execute('create_branch')"]
        G["HfRepoFilesTool.execute('upload')"]
    end

    A --> B
    D -- "Extract Logic" --> H["hf_jobs (Execution)"]
    H -- "Job Results" --> G
    G -- "Persistent Storage" --> I["HF Repository"]
```
Sources: [agent/tools/github_list_repos.py:15-34](), [agent/tools/github_find_examples.py:2-5](), [agent/tools/hf_repo_files_tool.py:45-58](), [agent/tools/hf_repo_git_tool.py:36-63]()

---

## Hugging Face Hub Tools

The agent uses specialized classes to interact with the Hugging Face Hub. All tools utilize `huggingface_hub.HfApi` and require a valid `HF_TOKEN`.

### 1. HfRepoFilesTool (`hf_repo_files`)
This tool manages file-level operations within a repository. It is essential for inspecting model configurations or downloading specific scripts.

* **Key Operations**: `list`, `read`, `upload`, `delete` [agent/tools/hf_repo_files_tool.py:54-57]().
* **Implementation**: Uses `HfApi.list_repo_tree` for recursive listing [agent/tools/hf_repo_files_tool.py:101-110]() and `hf_hub_download` for retrieving file contents [agent/tools/hf_repo_files_tool.py:154-161]().
* **Safety**: Automatically truncates large text files (default 50,000 characters) to prevent context window overflow [agent/tools/hf_repo_files_tool.py:167-170]().
* **Async Handling**: Wraps synchronous `HfApi` calls using `asyncio.to_thread` via the `_async_call` helper to prevent blocking the agent loop [agent/tools/hf_repo_files_tool.py:17-19]().

### 2. HfRepoGitTool (`hf_repo_git`)
Handles "Git-like" repository management and collaboration workflows through the Hub API.

* **Branch/Tag Operations**: `create_branch`, `delete_branch`, `create_tag`, `delete_tag`, `list_refs` [agent/tools/hf_repo_git_tool.py:45-49]().
* **Pull Requests**: `create_pr`, `list_prs`, `get_pr`, `merge_pr`, `close_pr`, `comment_pr`, `change_pr_status` [agent/tools/hf_repo_git_tool.py:50-56]().
* **Repository Management**: `create_repo` and `update_repo` (e.g., toggling private/public status) [agent/tools/hf_repo_git_tool.py:57-58]().
* **Implementation**: Maps operations to `HfApi` methods like `create_branch` [agent/tools/hf_repo_git_tool.py:118-125]() and `create_pull_request`.

Sources: [agent/tools/hf_repo_files_tool.py:38-45](), [agent/tools/hf_repo_git_tool.py:29-35](), [agent/tools/hf_repo_git_tool.py:17-19]()

---

## GitHub Discovery Tools

GitHub tools are optimized for finding code patterns and tutorials. They rely on the `GITHUB_TOKEN` environment variable [agent/tools/github_read_file.py:87-94]().

### Example Discovery Logic
The `github_find_examples` tool uses a prioritized keyword search to find the most relevant files in a repository.

**Keyword Prioritization and Scoring Architecture**
The tool uses `thefuzz` for fuzzy matching against a predefined list of `EXAMPLE_PATTERNS` such as `scripts`, `notebooks`, and `tutorials` [agent/tools/github_find_examples.py:16-53](). The mapping from natural language queries to repository scoring routines is illustrated below.

```mermaid
graph TD
    subgraph "Natural Language Space (Discovery Request)"
        NL["'Find fine-tuning tutorial scripts in huggingface/transformers'"]
    end

    subgraph "Code Entity Space (_get_pattern_priority)"
        P1["In 'examples/' dir? (Priority 0)"]
        P2["Match Pattern List (scripts, tutorials, etc)"]
        P3["Path Depth (Shallow is better)"]
    end

    subgraph "File Processing Pipeline"
        F1["_get_repo_tree (api.github.com/repos/.../git/trees)"]
        F2["Filter Blob Types"]
        F3["Apply Fuzzy Match (_score_against_keyword)"]
    end

    NL --> F1
    F1 --> F2 --> P1 --> P2 --> P3 --> Output["Sorted Results"]
```
Sources: [agent/tools/github_find_examples.py:56-107](), [agent/tools/github_find_examples.py:151-208]()

### Key GitHub Tools

#### `github_list_repos`
Discovers repositories for a specific user or organization.
* **Implementation**: Fetches repos via `api.github.com/orgs/{owner}/repos` or `api.github.com/users/{owner}/repos` [agent/tools/github_list_repos.py:44-47]().
* **Manual Sorting**: Performs in-memory sorting for fields the GitHub API doesn't support natively in the list endpoint, specifically `stars` and `forks` [agent/tools/github_list_repos.py:60-71](), [agent/tools/github_list_repos.py:156-159]().

#### `github_read_file`
Fetches file contents with specialized handling for Jupyter Notebooks.
* **Notebook Conversion**: The `_convert_ipynb_to_markdown` function uses `nbformat` and `nbconvert` to transform `.ipynb` files into LLM-friendly Markdown [agent/tools/github_read_file.py:20-41](). It strips large outputs via `ClearOutputPreprocessor` to save tokens [agent/tools/github_read_file.py:43-46]().
* **Line Range Support**: Allows the agent to read specific segments of large files via `line_start` and `line_end` parameters [agent/tools/github_read_file.py:189-218]().

Sources: [agent/tools/github_list_repos.py:15-34](), [agent/tools/github_read_file.py:67-86]()

---

## Authentication and Account Access

Interaction with Hugging Face infrastructure requires resolving which namespace (user or organization) should be used for operations, particularly for gated resources like HF Jobs.

### Namespace Resolution Logic
The `hf_access.py` module handles the logic for determining eligible namespaces based on the user's `whoami` information.

| Component | Responsibility |
| :--- | :--- |
| `JobsAccess` | Dataclass storing `username`, `org_names`, and `eligible_namespaces` [agent/core/hf_access.py:26-34](). |
| `jobs_access_from_whoami` | Parses the `whoami` payload to identify all orgs the user belongs to [agent/core/hf_access.py:85-98](). |
| `resolve_jobs_namespace` | Resolves the specific namespace for a job, ensuring the user has access to it [agent/core/hf_access.py:134-168](). |

### Billing and Quota Detection
The system uses regex patterns to identify billing-related errors from HF API responses, distinguishing between general billing issues and specific inference quota exhaustion.

* **`is_billing_error`**: Detects "402 Payment Required" or phrases like "Insufficient credits" [agent/core/hf_access.py:187-194]().
* **`is_inference_billing_error`**: Specifically looks for "quota exceeded" or "monthly credits exhausted" patterns used by inference providers [agent/core/hf_access.py:196-201]().

Sources: [agent/core/hf_access.py:1-7](), [agent/core/hf_access.py:171-184](), [tests/unit/test_hf_access.py:9-40]()

---

## Security and Error Handling

The tools strictly manage secrets and enforce safety checks:

1. **Token Management**: `GITHUB_TOKEN` is retrieved from environment variables and validated before API calls [agent/tools/github_read_file.py:87-94](), [agent/tools/github_list_repos.py:35-42]().
2. **Error Handling**: Comprehensive error handling for `404 Not Found`, `403 Rate Limit`, and `RepositoryNotFoundError` [agent/tools/github_list_repos.py:91-113](), [agent/tools/hf_repo_files_tool.py:68-71]().
3. **Path Validation**: Tools verify repository format (e.g., `owner/repo`) and file types (blob vs directory) before processing [agent/tools/github_read_file.py:97-105](), [agent/tools/github_read_file.py:148-154]().
4. **Async Wrapper**: A utility function `_async_call` is used across HF tools to ensure synchronous Hub library calls do not block the asynchronous agent execution [agent/tools/hf_repo_files_tool.py:17-19](), [agent/tools/hf_repo_git_tool.py:17-19]().

Sources: [agent/tools/github_read_file.py:87-105](), [agent/tools/hf_repo_files_tool.py:17-19](), [agent/tools/hf_repo_git_tool.py:17-19](), [agent/core/hf_access.py:110-125]()

---

# Page: Documentation and Dataset Tools

# Documentation and Dataset Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/core/tools.py](agent/core/tools.py)
- [agent/prompts/system_prompt_v2.yaml](agent/prompts/system_prompt_v2.yaml)
- [agent/tools/__init__.py](agent/tools/__init__.py)
- [agent/tools/dataset_tools.py](agent/tools/dataset_tools.py)
- [agent/tools/docs_tools.py](agent/tools/docs_tools.py)
- [agent/tools/plan_tool.py](agent/tools/plan_tool.py)
- [tests/unit/test_cli_new_clear.py](tests/unit/test_cli_new_clear.py)
- [tests/unit/test_plan_normalization.py](tests/unit/test_plan_normalization.py)

</details>



The `ml-intern` system provides a specialized suite of tools designed to navigate the Hugging Face ecosystem. These tools allow the agent to retrieve technical documentation, discover API endpoints, inspect dataset structures, and track high-level execution progress through a structured planning mechanism [agent/core/tools.py:16-25](), [agent/tools/dataset_tools.py:1-6]().

---

## 1. Documentation Exploration Architecture

The documentation tools, implemented in `agent/tools/docs_tools.py`, enable the agent to search and retrieve content from Hugging Face and Gradio documentation [agent/tools/docs_tools.py:1-3](). The system uses a local search index powered by the `Whoosh` library to provide fast, relevant results from large documentation sets [agent/tools/docs_tools.py:11-15]().

### Caching and Indexing Components
The system maintains global caches to minimize redundant network and compilation requests [agent/tools/docs_tools.py:55-59]():

| Component | Code Entity / Role |
| :--- | :--- |
| `_docs_cache` | Dict storing raw markdown content and metadata for documentation endpoints [agent/tools/docs_tools.py:55]() |
| `_index_cache` | Dict storing compiled `Whoosh` search indices and query parsers [agent/tools/docs_tools.py:56]() |
| `StemmingAnalyzer` | Processes text for the search index, enabling keyword matching on word roots [agent/tools/docs_tools.py:181]() |
| `MultifieldParser` | Allows searching across titles, glimpses, and full content fields [agent/tools/docs_tools.py:14-14]() |

### Key Functions
1.  **`explore_hf_docs`**: The primary entry point for documentation search. It identifies the target endpoint (e.g., `transformers`), builds or retrieves a search index via `_build_search_index`, and returns relevant snippets [agent/tools/docs_tools.py:173-193]()
2.  **`hf_docs_fetch`**: Fetches the full markdown content of a specific documentation page [agent/tools/docs_tools.py:260-291]()
3.  **`search_openapi_handler`**: Searches an OpenAPI-based index of Hugging Face endpoints via `register_openapi_tool` to help the agent discover valid API calls for Hub operations [agent/core/tools.py:177-194]()
4.  **`_fetch_endpoint_docs`**: Scrapes the navigation sidebar of a HF documentation page using `BeautifulSoup` to build a list of all available sub-pages [agent/tools/docs_tools.py:99-141]()

### Diagram: Natural Language Space to Code Entity Space — Documentation Search
```mermaid
graph TD
    "NaturalLanguageUserQuery"["User Query: 'How to use SFTTrainer'"] --> "explore_hf_docs_handler"["explore_hf_docs_handler()"]
    "explore_hf_docs_handler" --> "_get_docs"["_get_docs(hf_token, endpoint)"]
    "_get_docs" --> "_fetch_endpoint_docs"["_fetch_endpoint_docs()"]
    "_fetch_endpoint_docs" --> "BeautifulSoup"["BeautifulSoup parses sidebar nav"]
    "_get_docs" --> "_build_search_index"["_build_search_index()"]
    "_build_search_index" --> "WhooshRamStorage"["Whoosh RamStorage & StemmingAnalyzer"]
    "WhooshRamStorage" --> "SearcherSearch"["Searcher.search()"]
    "SearcherSearch" --> "ToolResultMarkdown"["ToolResult (Formatted Markdown)"]
```
**Sources:** [agent/tools/docs_tools.py:99-193](), [agent/core/tools.py:177-194]()

---

## 2. Dataset Inspection Tool

The `inspect_dataset` tool in `agent/tools/dataset_tools.py` provides a comprehensive view of a Hugging Face dataset by aggregating data from the `datasets-server.huggingface.co` API [agent/tools/dataset_tools.py:15]().

### Parallel Execution Logic
To minimize latency, the tool performs API calls in two distinct parallel phases using `asyncio.gather` [agent/tools/dataset_tools.py:56-61]():

*   **Phase 1 (Structural)**: Fetches dataset validity (`/is-valid`), available splits/configs (`/splits`), and parquet file lists (`/parquet`) concurrently [agent/tools/dataset_tools.py:51-61]().
*   **Phase 2 (Content)**: Fetches the specific dataset schema (`/info`) and sample rows (`/first-rows`) based on the configuration identified in Phase 1 [agent/tools/dataset_tools.py:97-111]().

### Formatted Output Sections
The tool returns a consolidated Markdown report constructed by internal formatter functions:
*   **Status**: Verification of viewer, preview, and search availability via `_format_status` [agent/tools/dataset_tools.py:148-157]().
*   **Structure**: A markdown table of available configurations and splits via `_format_structure` [agent/tools/dataset_tools.py:171-196]().
*   **Schema**: Column names and mapped data types via `_format_schema` [agent/tools/dataset_tools.py:199-206]().
*   **Samples**: The first few rows of the dataset, with long sample values truncated for readability via `_format_samples` [agent/tools/dataset_tools.py:120-128]().

### Diagram: Natural Language Space to Code Entity Space — Dataset Inspection
```mermaid
graph TD
    "NaturalLanguageDatasetPrompt"["User Prompt: 'Inspect HuggingFaceH4/ultrachat_200k'"] --> "hf_inspect_dataset_handler"["hf_inspect_dataset_handler()"]
    "hf_inspect_dataset_handler" --> "inspect_dataset"["inspect_dataset(dataset, config, split, ...)" ]
    "inspect_dataset" --> "AsyncClientPhase1"["httpx.AsyncClient Phase 1"]
    "AsyncClientPhase1" --> "AsyncioGather1"["asyncio.gather(is-valid, splits, parquet)"]
    "AsyncioGather1" --> "DatasetsServerApi1"["datasets-server.huggingface.co REST endpoints"]
    "inspect_dataset" --> "AsyncClientPhase2"["httpx.AsyncClient Phase 2"]
    "AsyncClientPhase2" --> "AsyncioGather2"["asyncio.gather(info, first-rows)"]
    "AsyncioGather2" --> "DatasetsServerApi2"["datasets-server.huggingface.co REST endpoints"]
    "AsyncioGather2" --> "Formatters"["_format_status(), _format_structure(), _format_schema()"]
    "Formatters" --> "ToolResultOutput"["ToolResult (Structured Markdown)"]
```
**Sources:** [agent/tools/dataset_tools.py:35-145](), [agent/tools/dataset_tools.py:148-206]()

---

## 3. Planning Tool and Task Tracking

The `plan_tool` (implemented via the `PlanTool` class in `agent/tools/plan_tool.py`) allows the agent to maintain a persistent state of its current objectives [agent/tools/plan_tool.py:19-20](). It is specifically designed for multi-step workflows with 3 or more steps [agent/tools/plan_tool.py:98-104]().

### Plan Lifecycle and State Management
The plan is stored as a list of todo dictionaries in a module-level `_current_plan` variable as well as bound to the active session object `self.session.current_plan` [agent/tools/plan_tool.py:9](), [agent/tools/plan_tool.py:67-69](). Each todo item must contain an `id`, `content`, and a validated `status` (`pending`, `in_progress`, or `completed`) [agent/tools/plan_tool.py:48-62]().

### Integration with UI and Session
When the agent invokes `plan_tool_handler`, the execution pipeline performs the following steps [agent/tools/plan_tool.py:137-142]():
1.  **Validation**: Inspects parameter types and required properties via `PlanTool.execute` [agent/tools/plan_tool.py:40-62]().
2.  **Event Emission**: If a session is active, it emits an `Event` with type `plan_update` containing the current todo list [agent/tools/plan_tool.py:71-78](). This triggers frontend subscribers to update sidebar tracking components.
3.  **Terminal Formatting**: It invokes `format_plan_tool_output` to render an ANSI-styled visual representation for the CLI interface [agent/tools/plan_tool.py:80-81]().

### Diagram: Plan Update Propagation
```mermaid
graph LR
    "LLMAgent"["LLM Agent Execution Loop"] -- "calls plan_tool(todos)" --> "PlanToolExec"["PlanTool.execute(params)"]
    "PlanToolExec" --> "StateStore"["Update _current_plan & session.current_plan"]
    "PlanToolExec" -- "session.send_event()" --> "EventQueue"["Event(event_type='plan_update')"]
    "EventQueue" --> "WebUI"["Frontend Sidebar State Store"]
    "PlanToolExec" -- "format_plan_tool_output()" --> "RichDisplay"["CLI Terminal Renderer"]
```
**Sources:** [agent/tools/plan_tool.py:25-88](), [agent/tools/plan_tool.py:9-16](), [agent/core/session.py:9-11]()

### Execution Rules
Per `PLAN_TOOL_SPEC`, the agent must adhere to strict behavioral constraints when managing execution plans [agent/tools/plan_tool.py:96-134]():
*   Exactly **one** task must remain `in_progress` at any given time [agent/tools/plan_tool.py:101]().
*   Tasks must be marked `completed` immediately after finishing without batching multiple completions [agent/tools/plan_tool.py:101-102]().
*   The entire plan array must be submitted on every tool call to replace the previous state snapshot [agent/tools/plan_tool.py:100]().

**Sources:** [agent/tools/plan_tool.py:96-134]()

---

# Page: CLI Interface

# CLI Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/main.py](agent/main.py)

</details>



The `ml-intern` command-line interface provides a high-fidelity terminal environment for interacting with the ML agent. It is designed to mirror the capabilities of the web interface while leveraging terminal-specific visual systems for real-time feedback, system monitoring, and aesthetic "hacker-style" UI elements.

### Interaction Modes

The CLI supports two primary modes of operation defined in `agent/main.py` [agent/main.py:1-7]():

1.  **Interactive Mode**: A persistent chat session using `prompt_toolkit` for rich input, history, and slash commands. It features a warm gold palette and CRT-style animations [agent/main.py:5-5]().
2.  **Headless Mode**: A single-shot execution mode where a query is passed as a command-line argument, allowing for scriptable agent interactions [agent/main.py:6-7]().

The interface utilizes a producer-consumer pattern where user inputs are converted into `Submission` objects [agent/main.py:223-228]() and placed in a `submission_queue`. The `submission_loop` [agent/main.py:27-27]() processes these while an `event_queue` streams updates back to the UI.

For details on entrypoints, queues, and slash commands, see **[CLI Entrypoints and Interaction Modes](#4.1)**.

### Visual System and Terminal Display

The CLI features a sophisticated rendering pipeline powered by the `rich` library [agent/utils/terminal_display.py:8-12](). This system includes:

*   **CRT Boot Sequence**: An aesthetic initialization routine including a particle-based logo animation (`run_particle_logo`) and a simulated hardware boot sequence [agent/utils/terminal_display.py:96-129]().
*   **Live Dashboards**: The `SubAgentDisplayManager` class provides a real-time, live-updating region that tracks sub-agent progress, tool usage, token counts, and execution time [agent/utils/terminal_display.py:191-231]().
*   **Typewriter Rendering**: Tool names and Markdown responses are rendered with a typewriter effect to simulate streaming LLM output and terminal telemetry [agent/utils/terminal_display.py:166-180]().
*   **Thinking Shimmer**: An animated ANSI-based shimmer effect (`_ThinkingShimmer`) that sweeps a bright gradient across the text while the agent is generating [agent/main.py:243-251]().

For details on the rendering pipeline and visual components, see **[Terminal Display and Visual System](#4.2)**.

### System Flow: Input to Execution

The following diagram illustrates how a CLI command moves from the terminal prompt into the core agent logic and back to the display.

**CLI Request Flow**
```mermaid
graph TD
    User["User Terminal"] -- "Text Input / Slash Command" --> PromptSession["prompt_toolkit.PromptSession"]
    PromptSession -- "Submission" --> SubQueue["submission_queue (asyncio.Queue)"]
    
    subgraph "agent/main.py"
        MainLoop["submission_loop()"]
        Dispatcher["process_submission()"]
    end
    
    SubQueue --> MainLoop
    MainLoop --> Dispatcher
    Dispatcher -- "OpType.CHAT" --> AgentLoop["agent.core.agent_loop.Handlers.run_agent"]
    
    subgraph "agent/utils/terminal_display.py"
        UI["Terminal Display System"]
    end
    
    AgentLoop -- "Event (Stream/Tool/Error)" --> EventQueue["event_queue (asyncio.Queue)"]
    EventQueue --> UI
    UI -- "Rich Rendering" --> User
```
Sources: [agent/main.py:27-33](), [agent/main.py:223-228](), [agent/utils/terminal_display.py:83-90]()

### CLI Entity Mapping

This diagram maps high-level CLI concepts to their specific code implementations and data structures.

**CLI Component Mapping**
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        Input["User Commands"]
        Visuals["Visual Feedback"]
        Auth["Authentication"]
    end

    subgraph "Code_Entity_Space"
        Input --> Slash["Slash Commands (/undo, /model, /yolo)"]
        Slash --> Main["agent/main.py"]
        
        Visuals --> Display["SubAgentDisplayManager"]
        Visuals --> Shimmer["_ThinkingShimmer"]
        Display --> TermUtils["agent/utils/terminal_display.py"]
        Shimmer --> Main
        
        Auth --> TokenFlow["_prompt_and_save_hf_token"]
        TokenFlow --> HFHub["huggingface_hub.login"]
    end
```
Sources: [agent/main.py:170-211](), [agent/main.py:243-251](), [agent/utils/terminal_display.py:191-200]()

### Key Components

| Component | File | Responsibility |
| :--- | :--- | :--- |
| `submission_loop` | `agent/main.py` | Orchestrates the lifecycle of a user request from input to completion via the dispatcher [agent/main.py:27-27](). |
| `SubAgentDisplayManager` | `agent/utils/terminal_display.py` | Manages multiple concurrent sub-agent displays with rolling tool-call logs [agent/utils/terminal_display.py:191-203](). |
| `_ThinkingShimmer` | `agent/main.py` | Animated shiny/shimmer thinking indicator that uses warm gold highlights [agent/main.py:243-251](). |
| `print_banner` | `agent/utils/terminal_display.py` | Triggers the particle logo and CRT boot sequence with system info [agent/utils/terminal_display.py:96-106](). |
| `print_tool_call` | `agent/utils/terminal_display.py` | CRT-style typewriter output for tool names and arguments [agent/utils/terminal_display.py:166-179](). |
| `CLI_CONFIG_PATH` | `agent/main.py` | Path to the default CLI configuration file [agent/main.py:61-61](). |

Sources: [agent/main.py:61-61](), [agent/main.py:243-251](), [agent/utils/terminal_display.py:96-106](), [agent/utils/terminal_display.py:166-179](), [agent/utils/terminal_display.py:191-203]()

---

# Page: CLI Entrypoints and Interaction Modes

# CLI Entrypoints and Interaction Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [agent/core/hf_tokens.py](agent/core/hf_tokens.py)
- [agent/main.py](agent/main.py)
- [agent/tools/plan_tool.py](agent/tools/plan_tool.py)
- [configs/cli_agent_config.json](configs/cli_agent_config.json)
- [tests/unit/test_cli_local_models.py](tests/unit/test_cli_local_models.py)
- [tests/unit/test_cli_new_clear.py](tests/unit/test_cli_new_clear.py)

</details>



The `ml-intern` command-line interface provides a terminal-based interface for interacting with the agentic loop. It supports an interactive REPL mode (`main()`) for conversational ML research, a headless mode (`headless_main()`) for single-task automated execution, and a global wrapper (`cli()`) [agent/main.py:1-7](). The architecture utilizes a producer-consumer pattern where user inputs are queued as `Submission` objects and processed by `submission_loop`, while the UI reacts to `Event` objects emitted during execution.

## Entrypoints: CLI and Headless Modes

The primary entrypoint for the terminal interface is defined in `agent/main.py`. Execution modes are determined by command-line arguments and initialize environment settings, token authentication, and tool runtimes.

### 1. Interactive Mode (`main()`)
When run without arguments (e.g., `python -m agent.main`), the system enters an interactive REPL loop [agent/main.py:2-5](). It displays a CRT-style boot sequence via `print_banner()` [agent/main.py:41]() and initializes a `PromptSession` for user input [agent/main.py:23](). 

### 2. Headless Mode (`headless_main()`)
When arguments are provided (e.g., `python -m agent.main "find me bird datasets"`), `headless_main()` is invoked [agent/main.py:6]() to bypass the interactive prompt, submit the user's query as a single message, and terminate once execution completes.

### 3. Global Wrapper (`cli()`)
The `cli()` function acts as the outer entrypoint, performing configuration loading via `load_config()` [agent/config.py:23-60](), token resolution via `resolve_hf_token()` [agent/core/hf_tokens.py:26](), and tool runtime initialization [agent/main.py:64-73]().

| Entrypoint | File & Line | Use Case |
| :--- | :--- | :--- |
| `main()` | `agent/main.py` | Standard interactive REPL with slash commands. |
| `headless_main()` | `agent/main.py` | One-off task execution from shell scripts or automation. |
| `cli()` | `agent/main.py` | Global entrypoint handling initialization and loop dispatch. |

Sources: [agent/main.py:1-7](), [agent/main.py:23-41](), [agent/config.py:23-60](), [agent/core/hf_tokens.py:26-37]()

## Producer-Consumer Architecture

The CLI communicates with core execution logic through a strict queue-based pattern. This decoupling allows the UI to remain responsive during long-running LLM streaming and parallel tool executions.

### Submission and Event Queues
*   **Submission Queue (`submission_queue`)**: Holds `Submission` objects containing `Operation` types (such as `OpType.MESSAGE`, `OpType.UNDO`, `OpType.COMPACT`, or `OpType.NEW`) queued by the CLI interface [agent/main.py:223-225](), [agent/core/session.py:33]().
*   **Event Queue (`event_queue`)**: As `submission_loop` processes requests, it yields `Event` objects (`text_delta`, `tool_call`, `status`, `plan_update`). The CLI event listener consumes these to update terminal outputs [agent/main.py:328-333](), [agent/tools/plan_tool.py:71-78]().

### CLI Interaction Flow
The following diagram bridges natural language input space with code entities in `agent/main.py` and `agent/core/agent_loop.py`.

**Diagram: CLI to Agent Loop Data Flow**
```mermaid
graph TD
    User["User Input"] --> PromptSession["prompt_toolkit.PromptSession"]
    PromptSession --> MainLoop["agent/main.py:main()"]
    
    subgraph "Submission Pipeline"
        MainLoop --> SubObj["Submission (agent/main.py:223)"]
        SubObj --> SubQueue["asyncio.Queue (submission_queue)"]
    end

    subgraph "Agent Core"
        SubQueue --> SubLoop["submission_loop (agent/core/agent_loop.py:27)"]
        SubLoop --> AgentLoop["Handlers.run_agent (agent/core/agent_loop.py)"]
    end

    subgraph "Event Feedback"
        AgentLoop --> EvQueue["asyncio.Queue (event_queue)"]
        EvQueue --> EvListener["event_listener (agent/main.py:328)"]
        EvListener --> RichConsole["Rich.Console / _ThinkingShimmer (agent/main.py:207)"]
    end
```
Sources: [agent/main.py:207-236](), [agent/main.py:328-333](), [agent/core/agent_loop.py:27-55]()

## Slash Commands and Interaction Modes

The CLI supports slash commands to modify agent state, toggle modes, or inspect session health at runtime [agent/main.py:126-147]().

| Command | Functionality | Code Entity & Implementation |
| :--- | :--- | :--- |
| `/undo` | Reverts the last user turn and agent response. | `OpType.UNDO` [agent/main.py:385]() |
| `/compact` | Forces a context compaction to free tokens. | `OpType.COMPACT` [agent/main.py:390]() |
| `/model` | Switches the active LLM and performs an effort probe. | `model_switcher.probe_and_switch_model()` [agent/core/model_switcher.py:182]() |
| `/status` | Displays session, model effort, and sandbox status. | `print_init_done()` [agent/main.py:410]() |
| `/yolo` | Toggles YOLO mode (auto-approving all tools). | `config.yolo_mode` [agent/main.py:414](), [configs/cli_agent_config.json:7]() |
| `/new` / `/clear` | Resets conversation state or clears screen. | `Session.start_new_conversation()` [tests/unit/test_cli_new_clear.py:80]() |
| `/help` | Lists available commands. | `print_help()` [agent/main.py:382]() |

Sources: [agent/main.py:378-421](), [agent/core/model_switcher.py:182-210](), [configs/cli_agent_config.json:1-22](), [tests/unit/test_cli_new_clear.py:53-147]()

## Authentication Flow

The agent requires a Hugging Face token for Hub interactions, dataset downloads, and remote sandbox provisioning.

1.  **Resolution**: The system calls `resolve_hf_token()`, checking explicit parameters, environment variables, and cached tokens [agent/core/hf_tokens.py:26-37]().
2.  **Prompting**: If no valid token is located, `_prompt_and_save_hf_token()` initiates an asynchronous prompt to capture user input [agent/main.py:170-182]().
3.  **Validation**: Tokens are validated against `HfApi().whoami()`. Valid identities are saved via `huggingface_hub.login()` [agent/main.py:192-205]().

Sources: [agent/main.py:151-212](), [agent/core/hf_tokens.py:26-37]()

## Approval Workflow for Sensitive Tools

By default, the agent runs in human-in-the-loop mode. When the LLM requests a sensitive tool call, the CLI intercepts execution for confirmation.

### Approval Execution Path
1.  **Detection**: The `submission_loop` flags tool calls requiring review, or scheduled operations identified by `_is_scheduled_hf_job_tool()` [agent/main.py:108-119]().
2.  **Event Emission**: An `approval_requested` event passes to the CLI event listener [agent/main.py:534]().
3.  **Prompting & Response**: The terminal displays `print_approval_item()` [agent/utils/terminal_display.py:236-243]() and awaits input:
    *   `y`: Approve the specific tool call.
    *   `a`: Approve all remaining tools in the current turn.
    *   `n`: Reject the tool call.
    *   `s`: Skip/cancel the turn [agent/main.py:545-560]().
4.  **YOLO Bypass**: If `config.yolo_mode` is enabled, this workflow is bypassed, executing actions immediately [agent/main.py:414](), [configs/cli_agent_config.json:7]().

**Diagram: Tool Approval Workflow**
```mermaid
sequenceDiagram
    participant LLM as "litellm (LLM Output)"
    participant Loop as "agent/core/agent_loop.py"
    participant CLI as "agent/main.py"
    
    LLM->>Loop: Generate tool_call (e.g. bash)
    Loop->>CLI: Event: approval_requested (agent/main.py:534)
    Note over CLI: print_approval_item()
    CLI->>CLI: prompt_async("Approve? [y/n/a/s]")
    CLI->>Loop: Set ApprovalState (APPROVED/REJECTED)
    alt is APPROVED
        Loop->>Loop: Execute Tool
        Loop->>CLI: Event: tool_output (agent/main.py:575)
    else is REJECTED
        Loop->>LLM: Return "User rejected tool execution"
    end
```
Sources: [agent/main.py:108-119](), [agent/main.py:534-570](), [agent/core/agent_loop.py:145-160](), [configs/cli_agent_config.json:7]()

---

# Page: Terminal Display and Visual System

# Terminal Display and Size & Visual System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/core/effort_probe.py](agent/core/effort_probe.py)
- [agent/tools/research_tool.py](agent/tools/research_tool.py)
- [agent/utils/boot_timing.py](agent/utils/boot_timing.py)
- [agent/utils/braille.py](agent/utils/braille.py)
- [agent/utils/crt_boot.py](agent/utils/crt_boot.py)
- [agent/utils/particle_logo.py](agent/utils/particle_logo.py)
- [agent/utils/terminal_display.py](agent/utils/terminal_display.py)
- [tests/unit/test_cli_rendering.py](tests/unit/test_cli_rendering.py)
- [tests/unit/test_llm_error_classification.py](tests/unit/test_llm_error_classification.py)
- [tests/unit/test_session_manager_persistence.py](tests/unit/test_session_manager_persistence.py)

</details>



This page documents the `ml-intern` terminal display and visual system (Section 4.2), detailing the `rich`-based CLI rendering pipeline, typewriter effects, the `SubAgentDisplayManager` live dashboard, high-resolution `BrailleCanvas` pixel graphics, the warm gold color palette, and the CRT boot sequence animations.

---

## 1. Overview of the Visual Pipeline and Theme

The terminal display system provides rich visual feedback during interactive and headless CLI operations. Built on top of `rich`, the visual pipeline organizes output into structured markdown, animated startup routines, and real-time execution dashboards.

### Core Visual Components
| Component | Responsibility | Implementation |
| :--- | :--- | :--- |
| **CRT Boot Sequence** | Simulates an old CRT terminal booting up with typing simulation and glitch artifacts. | `run_boot_sequence` [agent/utils/crt_boot.py:27-33]() |
| **Particle Logo** | Braille-based particle simulation that coalesces into the Hugging Face and ML Intern banner. | `run_particle_logo` [agent/utils/particle_logo.py:63-68]() |
| **SubAgentDisplayManager** | Manages concurrent live dashboards for tracking background sub-agents (e.g., research workflows). | `SubAgentDisplayManager` [agent/utils/terminal_display.py:191-203]() |
| **BrailleCanvas** | Pixel-level graphics rendering using Unicode Braille characters (`U+2800`–`U+28FF`) for high resolution. | `BrailleCanvas` [agent/utils/braille.py:19-21]() |

### The Gold Color Palette
The system relies on a consistent `rich.theme.Theme` configuration (`_THEME`) to enforce a distinctive warm gold visual identity [agent/utils/terminal_display.py:63-81]():
- **Primary Gold (`tool.name`, `markdown.strong`, `markdown.h1`):** `rgb(255,200,80)` [agent/utils/terminal_display.py:65-80]()
- **Dim Gold (`tool.args`, `muted`):** `rgb(180,140,40)` [agent/utils/terminal_display.py:66-70]()
- **Code & Links:** Blue tones (`rgb(120,220,255)`) providing contrast against the gold palette [agent/utils/terminal_display.py:74-76]()

### Visual System Entity Map
```mermaid
graph TD
    subgraph "Visual_Space"
        Logo["Particle Logo"]
        Boot["CRT Boot Sequence"]
        LiveUI["Live Dashboard"]
        Typewriter["Typewriter Effect"]
        Canvas["Pixel Graphics Canvas"]
    end

    subgraph "Code_Entity_Space"
        run_particle_logo["run_particle_logo()"]
        run_boot_sequence["run_boot_sequence()"]
        SubAgentDisplayManager["class SubAgentDisplayManager"]
        print_tool_call["print_tool_call()"]
        BrailleCanvas["class BrailleCanvas"]
    end

    Logo --> run_particle_logo
    Logo --> BrailleCanvas
    Boot --> run_boot_sequence
    LiveUI --> SubAgentDisplayManager
    Typewriter --> print_tool_call
    Canvas --> BrailleCanvas
```
Sources: [agent/utils/terminal_display.py:63-83](), [agent/utils/terminal_display.py:166-191](), [agent/utils/particle_logo.py:63-68](), [agent/utils/crt_boot.py:27-33]().

---

## 2. CRT Boot Sequence and Particle Logo

When the CLI starts up via `print_banner()`, it executes a two-phase graphical sequence: first, a particle coalescence effect, followed by a CRT glitch-boot sequence [agent/utils/terminal_display.py:96-129]().

### Particle Logo (`particle_logo.py`)
The particle logo renders "HUGGING FACE" and "ML INTERN" by mapping text to pixel coordinates using a 5x7 bitmap font, then simulating particles that swirl from screen edges toward their targets [agent/utils/particle_logo.py:1-8], [agent/utils/particle_logo.py:71-73]().
- **Physics Engine:** Particles use spring-like dynamics implemented in `Particle.update_converge` to gravitate toward target points with velocity damping [agent/utils/particle_logo.py:38-60]().
- **Ambient Noise:** ~200 background particles drift continuously with sine/cosine wave offsets to create a dynamic starfield effect [agent/utils/particle_logo.py:134-141]().
- **Color Interpolation:** The `warm_gold_from_white` helper gradually shifts particle colors from pure white to warm gold as the convergence progresses [agent/utils/boot_timing.py:12-15](), [agent/utils/particle_logo.py:186]().

### CRT Boot Sequence (`crt_boot.py`)
The boot sequence types out initialization lines character-by-character while introducing transient glitch artifacts [agent/utils/crt_boot.py:1-5]().
- **Glitch Text:** The `_glitch_text` function replaces random characters with block symbols (`█▓▒░┃┫┣╋`) according to an intensity curve [agent/utils/crt_boot.py:17-24]().
- **Settle Curve:** The exponential decay function `settle_curve(progress)` ensures that visual noise is high at the start of each line and decays to zero as the text locks into place [agent/utils/boot_timing.py:6-9](), [agent/utils/crt_boot.py:49-53]().

Sources: [agent/utils/particle_logo.py:1-188](), [agent/utils/crt_boot.py:1-116](), [agent/utils/boot_timing.py:1-15](), [agent/utils/terminal_display.py:96-130]().

---

## 3. Live Display Systems and SubAgentDisplayManager

To prevent long-running tasks or background research sub-agents from flooding the terminal with scrolling logs, `ml-intern` utilizes `SubAgentDisplayManager` [agent/utils/terminal_display.py:191-203]().

### Redraw Architecture
The manager uses ANSI escape codes (`\033[A` for cursor-up and `\033[K` for line-clearing) to update multi-line regions in place [agent/utils/terminal_display.py:191-203](). 

```mermaid
sequenceDiagram
    participant A as "AgentLoop"
    participant M as "SubAgentDisplayManager"
    participant C as "Console"

    A->>M: start(agent_id, label)
    M->>M: _redraw()
    A->>M: add_call(agent_id, tool_desc)
    M->>M: _redraw()
    loop "For Each Redraw Cycle"
        M->>C: "Move cursor up N lines (\033[A)"
        M->>C: "Clear line (\033[K)"
        M->>C: "Print Header (Label + Token Count + Elapsed Time)"
        M->>C: "Print Rolling Tool Calls (Clipped to width)"
    end
    A->>M: clear(agent_id)
    M->>C: "Erase active live region"
```

- **Width Clipping:** `_clip_to_width()` truncates strings to visible terminal columns while preserving ANSI style sequences. This prevents line wrapping, which would otherwise misalign cursor-up positioning during redraws [agent/utils/terminal_display.py:30-60]().

Sources: [agent/utils/terminal_display.py:30-60](), [agent/utils/terminal_display.py:191-231]().

---

## 4. Markdown Rendering and Typewriter Effects

CLI output formatting relies on customized `rich` renderables to match the agent's visual design.

- **Left-Aligned Headings (`_LeftHeading`):** By default, `rich.markdown.Markdown` centers H1/H2 headings. A custom subclass overrides this behavior to keep headings left-aligned and consistent with indented prompt structures [agent/utils/terminal_display.py:15-24]().
- **Tool Call Animation (`print_tool_call`):** Tool execution headers are typed out character-by-character in bold gold (`▸ tool_name`) with a 15ms interval before printing arguments [agent/utils/terminal_display.py:166-180]().
- **Tool Output Formatting (`print_tool_output`):** Tool results are indented, color-coded (`tool.ok` vs `tool.fail`), and automatically truncated to 10 lines by default [agent/utils/terminal_display.py:182-189]().

Sources: [agent/utils/terminal_display.py:15-24](), [agent/utils/terminal_display.py:135-190]().

---

## 5. Braille Graphics Engine

The `BrailleCanvas` class provides high-resolution pixel graphics for terminal banners and logos [agent/utils/braille.py:1-5]().

### Pixel-to-Cell Mapping
Each character cell maps to a $2 \times 4$ dot grid using Unicode Braille block characters (`U+2800` through `U+28FF`), multiplying effective terminal dimensions by 2 horizontally and 4 vertically [agent/utils/braille.py:7-26]().

| Feature | Implementation Detail |
| :--- | :--- |
| **Dot Bitmask** | `_DOT_MAP` defines bitwise masks for dot coordinates $(x \bmod 2, y \bmod 4)$ [agent/utils/braille.py:11-16](). |
| **Buffer Management** | Maintains a `bytearray` of size `term_width * term_height`, where each byte accumulates dot states via bitwise OR operations [agent/utils/braille.py:27-37](). |
| **Bitmap Font** | `text_to_pixels()` translates ASCII strings into pixel lists using a built-in $5 \times 7$ uppercase font dictionary (`_FONT`) [agent/utils/braille.py:52-121](). |

Sources: [agent/utils/braille.py:1-121]().

---

# Page: Web Backend

# Web Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/core/session_uploader.py](agent/core/session_uploader.py)
- [agent/core/usage_metrics.py](agent/core/usage_metrics.py)
- [backend/main.py](backend/main.py)
- [backend/models.py](backend/models.py)
- [backend/routes/agent.py](backend/routes/agent.py)
- [tests/unit/test_session_uploader.py](tests/unit/test_session_uploader.py)

</details>



The web backend is a FastAPI-powered server that bridges the React frontend with the core agent logic [backend/main.py:1-142](). It transforms the single-user, local-first agent into a multi-user service capable of managing concurrent sessions, handling real-time event streaming via Server-Sent Events (SSE), and enforcing secure authentication through Hugging Face OAuth [backend/routes/agent.py:1-5]().

### System Overview

The backend architecture is built around `session_manager` [backend/session_manager.py:1-120](), which acts as the central registry for all active agent instances. Each user interaction is processed through a REST API for commands and an SSE stream for real-time updates (logs, tool calls, and LLM tokens). The application lifecycle is managed via a FastAPI `lifespan` handler in `backend/main.py` that initializes the manager, starts the `kpis_scheduler` for hourly rollups, and performs a final-flush of active sessions to a Hugging Face dataset on shutdown [backend/main.py:47-84]().

Title: Architecture and Entity Mapping
```mermaid
graph TD
    subgraph "Backend Space [backend/]"
        SM[session_manager:session_manager.py] --> |"owns"| AS[AgentSession:session_manager.py]
        AS --> |"contains"| Q[submission_queue:asyncio.Queue]
        AS --> |"contains"| EB[EventBroadcaster:session_manager.py]
        AR[router:routes/agent.py] --> |"POST /chat"| Q
    end

    subgraph "Agent Core Space [agent/core/]"
        AS --> |"wraps"| S[Session:session.py]
        AS --> |"runs"| PS[process_submission:agent_loop.py]
        S --> |"uses"| TR[ToolRouter:tools.py]
        S --> |"uses"| UM[UsageMeter:usage_metrics.py]
    end

    Q -.-> |"feeds"| PS
    EB -.-> |"listens to"| S
```
Sources: [backend/session_manager.py:68-75](), [backend/session_manager.py:109-121](), [backend/routes/agent.py:72-72](), [backend/main.py:18-20](), [agent/core/usage_metrics.py:92-109]()

---

### Session Management

The `SessionManager` handles the lifecycle of `AgentSession` objects [backend/session_manager.py:1-120](). It enforces global and per-user capacity limits to ensure stability on infrastructure like Hugging Face Spaces [backend/session_manager.py:186-187]().

- **Capacity Limits**: The system enforces `MAX_SESSIONS` (200) and `MAX_SESSIONS_PER_USER` (10) [backend/session_manager.py:186-187]().
- **Thread Pooling**: Because the `Session` and `ToolRouter` constructors perform blocking I/O, the backend uses `asyncio.to_thread` during session creation to keep the event loop responsive [backend/session_manager.py:236-241]().
- **Idle Reaper**: An automated reaper task evicts sessions that have been idle for more than `REAPER_IDLE_MINUTES`, freeing up RAM and sandbox resources [backend/session_manager.py:197-198]().
- **Cleanup**: On server shutdown, `_flush_session_on_shutdown` ensures every still-active session is saved and uploaded as a trajectory via `session.save_and_upload_detached` [backend/main.py:31-45]().

For details, see [Session Manager](#5.1).

Sources: [backend/session_manager.py:186-198](), [backend/session_manager.py:236-241](), [backend/main.py:31-45]()

---

### REST and SSE API

The API is split into standard REST endpoints for state changes and SSE for streaming data [backend/routes/agent.py:1-72](). Pydantic models in `backend/models.py` define the contract for operations like `SubmitRequest` and `ApprovalRequest` [backend/models.py:1-226]().

| Endpoint | Method | Purpose |
| :--- | :--- | :--- |
| `/api/session` | `POST` | Initializes a new `AgentSession` and returns a `session_id` [backend/routes/agent.py:1-100]() |
| `/api/chat/{id}` | `POST` | Submits a user message to the agent's `submission_queue` [backend/routes/agent.py:1-100]() |
| `/api/events/{id}` | `GET` | SSE endpoint that streams `Event` objects via `EventBroadcaster` [backend/routes/agent.py:1-100]() |
| `/api/approve` | `POST` | Submits user decisions for pending tool calls [backend/routes/agent.py:1-100]() |
| `/api/usage` | `GET` | Returns `UsageResponse` containing app telemetry and HF billing data [backend/models.py:180-191]() |

The SSE stream uses an `EventBroadcaster` to fan out events from the agent's internal queue to multiple potential subscribers [backend/session_manager.py:68-78]().

For details, see [REST and SSE API](#5.2).

Sources: [backend/routes/agent.py:1-72](), [backend/session_manager.py:68-78](), [backend/models.py:180-191]()

---

### Authentication and Security

The backend integrates with Hugging Face OAuth 2.0 to manage user identity [backend/routes/agent.py:3-5](). Authentication is enforced by the `get_current_user` dependency [backend/routes/agent.py:13-16]().

1. **Identity**: Users log in via `/auth/login`, which initiates the OAuth flow [backend/main.py:19-20]().
2. **Token Management**: The backend manages HttpOnly cookies and validates session tokens against Hugging Face [backend/routes/agent.py:175-179]().
3. **Tool Access**: The user's HF token is resolved and stored in the `AgentSession`, enabling tools to act with the user's permissions [backend/session_manager.py:109-121]().
4. **Dev Mode**: If no `OAUTH_CLIENT_ID` is configured, the system allows bypass for local development [backend/routes/agent.py:3-5]().

For details, see [Authentication and OAuth](#5.3).

Sources: [backend/routes/agent.py:3-16](), [backend/routes/agent.py:175-179](), [backend/session_manager.py:109-121](), [backend/main.py:19-20]()

---

### Usage Tracking and Billing

The backend provides granular visibility into costs through the `UsageMeter` and HF Billing API integration [backend/routes/agent.py:68-68]().

- **Telemetry**: Usage is tracked via `summarize_usage_events`, which pairs sandbox lifecycle events (create/destroy) and estimates costs based on hardware flavors [agent/core/usage_metrics.py:138-198]().
- **Billing Sync**: Session manager usage metrics refresh pulls live billing data from Hugging Face to enforce usage thresholds [backend/main.py:37-41]().
- **Persistence**: Trajectories are uploaded via `session_uploader.py`, supporting both the `row` format for KPI rollups and the `claude_code` schema for the HF Trace Viewer [agent/core/session_uploader.py:7-16]().

For details, see [Usage Tracking and Billing](#5.4).

Sources: [agent/core/usage_metrics.py:138-198](), [backend/main.py:37-41](), [agent/core/session_uploader.py:7-16]()

---

### Data Flow: Web Request to Agent Loop

The following diagram traces a user message from the API through the session management layer into the core execution loop.

Title: Request Submission and Streaming Flow
```mermaid
sequenceDiagram
    participant FE as Frontend [React]
    participant API as agent_router [routes/agent.py]
    participant SM as session_manager [session_manager.py]
    participant Q as submission_queue [asyncio.Queue]
    participant AL as process_submission [agent_loop.py]

    FE->>API: POST /api/chat/{session_id}
    API->>SM: get_session(session_id)
    SM-->>API: AgentSession instance
    API->>Q: put(Submission(OpType.USER_INPUT, text))
    API-->>FE: 200 OK
    
    loop Async Execution
        Q->>AL: get()
        AL->>AL: Handlers.run_agent(...)
        AL-->>FE: SSE Event [text_delta / tool_call]
    end
```
Sources: [backend/routes/agent.py:328-345](), [backend/session_manager.py:299-302](), [backend/session_manager.py:116-116](), [backend/models.py:9-18]()

---

# Page: Session Manager

# Session Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/session_manager.py](backend/session_manager.py)
- [tests/unit/test_cli_rendering.py](tests/unit/test_cli_rendering.py)
- [tests/unit/test_heartbeat.py](tests/unit/test_heartbeat.py)
- [tests/unit/test_llm_error_classification.py](tests/unit/test_llm_error_classification.py)
- [tests/unit/test_session_manager_persistence.py](tests/unit/test_session_manager_persistence.py)
- [tests/unit/test_session_reaper.py](tests/unit/test_session_reaper.py)

</details>



The `SessionManager` is the central coordinator for the web backend, responsible for managing the lifecycle of `AgentSession` objects. It coordinates concurrent agent execution, enforces resource capacity limits, handles background idle session reaping, and provides the event distribution infrastructure required for real-time Server-Sent Events (SSE) updates in the web UI.

Sources: [backend/session_manager.py:1-40]()

## Overview and Capacity Limits

The `SessionManager` maintains an in-memory registry of active sessions in a dictionary. To maintain stability on Hugging Face Spaces (typically provisioned with 8 vCPUs and 32 GB RAM), the manager enforces strict capacity limits to prevent memory exhaustion and CPU thrashing [backend/session_manager.py:182-185]().

| Limit | Value | Description |
| :--- | :--- | :--- |
| `MAX_SESSIONS` | 200 | Maximum total concurrent sessions across all users [backend/session_manager.py:186](). |
| `MAX_SESSIONS_PER_USER` | 10 | Maximum sessions a single authenticated user can own [backend/session_manager.py:187](). |
| `REAPER_IDLE_MINUTES` | 15 | Duration of inactivity before an idle session is evicted from RAM [tests/unit/test_session_reaper.py:34-36](). |

Each session is estimated to consume approximately 10–20 MB of memory for its context, tool state, and internal message queues, allowing the system to scale up to the maximum capacity limit while leaving safe headroom for the Python runtime [backend/session_manager.py:183-185]().

Sources: [backend/session_manager.py:181-198]()

## Session Lifecycle Management

The lifecycle of a session involves a transition from a blocking initialization phase to an asynchronous execution loop.

### 1. Creation and Blocking Constructor Pattern
Session creation involves initializing the `ToolRouter` and the `Session` (which encapsulates the `ContextManager`). These constructors perform blocking I/O operations, such as fetching user identity via `HfApi().whoami()` or querying LLM token constraints. 

To prevent these blocking operations from stalling the FastAPI event loop, the `SessionManager` offloads them to a separate thread pool using `asyncio.to_thread` inside the `create_session` method [backend/session_manager.py:461-482]().

### 2. The Agent Loop Task
Once initialized, the `SessionManager` wraps these runtime components into an `AgentSession` instance and spawns a long-running background `asyncio.Task` called `_run_session`. This task executes the `process_submission` dispatcher, which continuously listens for incoming operations (such as chat submissions or tool approval requests) on the session's `submission_queue` [backend/session_manager.py:510-516]().

### 3. Idle Reaper and Eviction
The `SessionManager` runs a background task called `_reap_idle_sessions` [backend/session_manager.py:648](). If a session remains inactive for longer than `REAPER_IDLE_MINUTES` and is neither processing a submission nor awaiting tool approval, it is reaped [backend/session_manager.py:666-681](), [tests/unit/test_session_reaper.py:34-36](). 
*   The session state is persisted to the store with status `"active"` and a `runtime_state` of `"idle"` [backend/session_manager.py:724-726]().
*   Remote sandboxes are cleaned up to release hardware resources [backend/session_manager.py:721]().
*   The session is evicted from active memory but remains resumable [tests/unit/test_session_reaper.py:179-208]().

### 4. Destruction and Cleanup
Sessions are torn down explicitly via `close_session`. This cleanup flow includes:
*   Setting `is_reaping = True` to prevent new submissions from entering the queue [backend/session_manager.py:615]().
*   Cancelling the background `asyncio.Task` [backend/session_manager.py:627]().
*   Invoking `_cleanup_sandbox` to gracefully terminate any associated remote sandbox [backend/session_manager.py:630]().

### Session Creation Flow
The following diagram illustrates the translation of an HTTP request into a running agent task, emphasizing the thread pool offloading pattern.

```mermaid
sequenceDiagram
    participant API as "FastAPI Route"
    participant SM as "SessionManager"
    participant TP as "Thread Pool"
    participant AL as "_run_session (Async Task)"

    API->>SM: create_session(user_id, hf_token)
    SM->>SM: Check MAX_SESSIONS limits
    SM->>TP: asyncio.to_thread(_create_session_sync)
    activate TP
    TP->>TP: Initialize ToolRouter & Session
    TP-->>SM: return (tool_router, session)
    deactivate TP
    SM->>AL: asyncio.create_task(_run_session)
    SM-->>API: return session_id
```
Sources: [backend/session_manager.py:380-516](), [tests/unit/test_session_reaper.py:179-208]()

## Event Broadcasting and Fan-out

The `EventBroadcaster` class implements a fan-out distribution pattern connecting the agent's internal `event_queue` to multiple SSE (Server-Sent Events) clients.

*   **Source Queue**: A single `asyncio.Queue` populated by the `Session` object during agent execution [backend/session_manager.py:75-76]().
*   **Subscribers**: A dictionary of per-client queues. When a client connects to `/api/events/{session_id}`, a new subscriber queue is registered via `subscribe()` [backend/session_manager.py:80-86]().
*   **Broadcasting Loop**: The `run()` method continuously consumes events from the source queue and duplicates them into each active subscriber's queue [backend/session_manager.py:91-102]().

If no active subscribers are listening, events are dropped by the in-memory fan-out mechanism. Durable event replay and history are managed separately by `session_persistence` [backend/session_manager.py:68-73]().

Sources: [backend/session_manager.py:68-107]()

## Code Entity Mapping

This diagram maps the high-level session management concepts to the corresponding Python classes and attributes.

```mermaid
classDiagram
    class SessionManager {
        +dict sessions
        +async start()
        +async create_session(user_id)
        +async close_session(session_id)
        +async _reap_idle_sessions()
    }
    class AgentSession {
        +str session_id
        +Session session
        +ToolRouter tool_router
        +asyncio.Queue submission_queue
        +EventBroadcaster broadcaster
        +bool is_processing
        +datetime last_active_at
    }
    class EventBroadcaster {
        +asyncio.Queue _source
        +dict _subscribers
        +async run()
        +subscribe()
    }
    class Submission {
        +str id
        +Operation operation
    }

    SessionManager "1" *-- "many" AgentSession : tracks
    AgentSession "1" *-- "1" EventBroadcaster : manages fan-out
    AgentSession "1" *-- "1" Submission : processes via submission_queue
```
Sources: [backend/session_manager.py:58-63](), [backend/session_manager.py:68-107](), [backend/session_manager.py:110-138](), [backend/session_manager.py:204-218]()

## Key Implementation Details

### Thread Safety
The `SessionManager` utilizes an `asyncio.Lock` during session registration, lookup, deletion, and reaping routines to avoid race conditions when validating capacity constraints or mutating the internal `sessions` dictionary [backend/session_manager.py:211](), [backend/session_manager.py:440](), [backend/session_manager.py:607](), [backend/session_manager.py:663]().

### Sandbox Cleanup
During session closure or server shutdown, the manager cleans up remote sandboxes using a controlled concurrency limit (`SANDBOX_SHUTDOWN_CLEANUP_CONCURRENCY = 10`) and a strict timeout (`SANDBOX_SHUTDOWN_CLEANUP_TIMEOUT_S = 60.0`) to avoid flooding the Hugging Face Hub API when numerous concurrent sessions are torn down [backend/session_manager.py:189-190](), [backend/session_manager.py:633-646]().

### Persistence Integration
The `SessionManager` hooks into the session store layer (`get_session_store`) to support robust session persistence [backend/session_manager.py:21](). Upon startup, it initializes the `persistence_store` [backend/session_manager.py:216-217](). When creating or restoring sessions, it queries historical snapshots to restore previous context and metadata [backend/session_manager.py:452-458]().

### Billing and Usage Thresholds
Each `AgentSession` tracks billing state, including an `inference_billing_session_id` which must evaluate to a valid UUID [backend/session_manager.py:135](), [tests/unit/test_session_manager_persistence.py:165-182](). It monitors usage limits (such as spend warning thresholds and YOLO execution budgets), automatically prompting for user approval when thresholds are reached [backend/session_manager.py:23-38](), [backend/session_manager.py:136-137]().

Sources: [backend/session_manager.py:1-750](), [agent/core/session_persistence.py:21](), [tests/unit/test_session_manager_persistence.py:165-215]()

---

# Page: REST and SSE API

# REST and SSE API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/dataset_uploads.py](backend/dataset_uploads.py)
- [backend/models.py](backend/models.py)
- [backend/routes/agent.py](backend/routes/agent.py)
- [frontend/src/utils/api.ts](frontend/src/utils/api.ts)
- [tests/unit/test_dataset_uploads.py](tests/unit/test_dataset_uploads.py)

</details>



The `ml-intern` backend provides a FastAPI-based interface (`backend/routes/agent.py:72-72]`) combining standard RESTful endpoints for session management, configuration, and state control with Server-Sent Events (SSE) for asynchronous, real-time agent execution tracking. This architecture bridges the web frontend (`frontend/src/utils/api.ts:31-50]`) with internal agent sessions (`backend/session_manager.py:47-52]`).

---

## 1. API Architecture and Data Flow

The API acts as a communication layer between frontend HTTP/SSE clients and backend agent routines. The following diagram illustrates how user actions map from frontend components to FastAPI route handlers, the `SessionManager`, and the execution queue.

**API Communication Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UI[""WebFrontendUI""]
        SSE_Client[""SSEStreamClient""]
    end

    subgraph "CodeEntitySpace"
        R_CRUD[""backend/routes/agent.py:router (/api/session)""]
        R_CHAT[""backend/routes/agent.py:router (/api/chat/{session_id})""]
        R_SSE[""backend/routes/agent.py:router (/api/events/{session_id})""]
        SM[""backend/session_manager.py:SessionManager""]
        AS[""backend/session_manager.py:AgentSession""]
        SQ[""agent/core/agent_loop.py:SubmissionQueue""]
    end

    UI -->|"HTTP REST"| R_CRUD
    SSE_Client -->|"POST"| R_CHAT
    SSE_Client -->|"GET (SSE)"| R_SSE
    R_CRUD -->|"create_session()"| SM
    SM -->|"spawns"| AS
    R_CHAT -->|"enqueue"| SQ
    AS -->|"broadcasts events"| R_SSE
```
Sources: [backend/routes/agent.py:72-72](), [backend/session_manager.py:47-52](), [backend/routes/agent.py:280-285]()

---

## 2. Session Management and Model Gating

Sessions encapsulate conversation histories, tool execution contexts, and background worker loops. The API provides full CRUD operations for sessions alongside model configuration endpoints.

### Model Tiers and Selection
The backend defines available models via `_available_models()` [backend/routes/agent.py:119-151](), enforcing model validity and Hugging Face router token requirements:
*   **Model Validation**: Incoming `model_id` parameters are validated against `_valid_model_ids()` to reject unsupported identifiers [backend/routes/agent.py:153-160]().
*   **Default Override**: New sessions default to `DEFAULT_MODEL_ID` (GLM 5.2) if no explicit model is requested [backend/routes/agent.py:167-173]().
*   **Token Gating**: `_model_requires_hf_router_token()` checks whether a model relies on the Hugging Face router or local providers (Ollama/vLLM) [backend/routes/agent.py:181-183]().

| Endpoint | Method | Description | Response Model |
| :--- | :--- | :--- | :--- |
| `/api/session` | `POST` | Creates a new `AgentSession` instance via `session_manager` [backend/routes/agent.py:318-348]() | `SessionResponse` [backend/models.py:66-72]() |
| `/api/session` | `GET` | Lists active sessions belonging to the authenticated user [backend/routes/agent.py:365-373]() | `list[SessionInfo]` [backend/models.py:91-108]() |
| `/api/session/{session_id}` | `DELETE` | Terminates and cleans up an agent session [backend/routes/agent.py:397-405]() | `dict[str, str]` |
| `/api/config/model` | `POST` | Switches the active LLM model for an existing session [backend/routes/agent.py:532-550]() | `SessionResponse` [backend/models.py:66-72]() |

Sources: [backend/routes/agent.py:119-183](), [backend/routes/agent.py:318-405](), [backend/routes/agent.py:532-550](), [backend/models.py:66-108]()

---

## 3. Real-time Communication (SSE)

Real-time streaming is achieved using Server-Sent Events (SSE). The transport layer handles event broadcasting and stream reconnections.

1.  **`/api/chat/{session_id}`**: Accepts a `SubmitRequest` payload, initiates or continues the agent execution loop, and returns a `StreamingResponse` yielding SSE data chunks [backend/routes/agent.py:441-450]().
2.  **`/api/events/{session_id}`**: Reconnection endpoint that replays missed events based on sequence numbers (`seq`) following network interruptions [backend/routes/agent.py:280-285]().

### Terminal Event Types
Events emitted over SSE follow a structured schema containing an event type, payload, and sequence counter:

| Event Type | Payload Content / Purpose |
| :--- | :--- |
| `assistant_chunk` | Incremental LLM text generation tokens. |
| `tool_call` | Notification that the agent is invoking a tool (e.g., `hf_jobs`). |
| `tool_log` | Real-time stdout/stderr or telemetry logs from tool execution. |
| `approval_required` | Pauses execution awaiting user permission for sensitive tool calls [backend/models.py:74-80](). |
| `turn_complete` | Signals the end of a single agentic reasoning-and-tool loop iteration. |
| `compacted` | Indicates context window compaction occurred to stay within token limits. |
| `shutdown` | Confirms session termination. |
| `plan_update` | Updates to the agent's internal multi-step task breakdown. |

Sources: [backend/routes/agent.py:280-285](), [backend/routes/agent.py:441-450](), [backend/models.py:74-80]()

---

## 4. Execution Control and Operations

Control routes manipulate agent state by submitting asynchronous operations (`OpType`) to active sessions [backend/models.py:9-17](), [backend/routes/agent.py:480-580]().

*   **`/api/approve`**: Processes tool approval decisions (`ToolApproval`), optionally accepting edited scripts or feedback before resuming execution [backend/routes/agent.py:480-505](), [backend/models.py:33-41]().
*   **`/api/interrupt`**: Halts the currently running agent iteration [backend/routes/agent.py:508-517]().
*   **`/api/undo`**: Reverts the previous assistant response turn via `OpType.UNDO` [backend/routes/agent.py:520-529](), [backend/models.py:14-14]().
*   **`/api/truncate`**: Truncates conversation history back to a specified user message index [backend/routes/agent.py:553-568](), [backend/models.py:60-64]().
*   **`/api/compact`**: Manually triggers conversation compaction [backend/routes/agent.py:571-580](), [backend/models.py:15-15]().

Sources: [backend/routes/agent.py:480-580](), [backend/models.py:9-17](), [backend/models.py:33-41](), [backend/models.py:60-64]()

---

## 5. Dataset Uploads and Hub Integration

The backend supports multi-part dataset file uploads (CSV, JSON, JSONL) up to 100 MB (`backend/dataset_uploads.py:13-14]`). 

### Dataset Upload Pipeline
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Client[""WebClientFileUpload""]
    end

    subgraph "CodeEntitySpace"
        Route[""backend/routes/agent.py:_reject_oversize_dataset_upload""]
        Validator[""backend/dataset_uploads.py:validate_dataset_upload""]
        HubPusher[""backend/dataset_uploads.py:push_dataset_upload_to_hub""]
        HfApi[""huggingface_hub:HfApi""]
    end

    Client -->|"POST multipart file"| Route
    Route -->|"check size limit"| Validator
    Validator -->|"sanitize and check format"| HubPusher
    HubPusher -->|"create private repo & upload"| HfApi
```
Sources: [backend/routes/agent.py:186-218](), [backend/dataset_uploads.py:13-124]()

*   **Size Restrictions**: Requests exceeding `MAX_DATASET_UPLOAD_BYTES` (100 MB) plus multipart slack space are rejected with status `413` [backend/routes/agent.py:186-198](), [backend/dataset_uploads.py:13-13]().
*   **Hub Synchronization**: Files are pushed to session-scoped private datasets on the Hugging Face Hub under `uploads/<upload_id>/`, generating a dataset card with load snippets (`load_dataset(...)`) [backend/dataset_uploads.py:165-205]().

Sources: [backend/routes/agent.py:186-228](), [backend/dataset_uploads.py:1-205](), [tests/unit/test_dataset_uploads.py:107-196]()

---

## 6. Health and Authentication

### Authentication Flow
Protected API routes enforce authentication using the `get_current_user` dependency [backend/routes/agent.py:3-16]():
*   **Production**: Validates cookies or `Authorization` headers against Hugging Face OAuth.
*   **Development**: Automatically bypasses authentication if `OAUTH_CLIENT_ID` is absent [backend/routes/agent.py:3-5]().
*   **Internal Tokens**: User Hugging Face tokens are resolved via `resolve_hf_request_token` and stored under `INTERNAL_HF_TOKEN_KEY` for hub and job operations [backend/routes/agent.py:13-16](), [backend/routes/agent.py:55-55]().

### Health Endpoints
*   **`/health`**: Unauthenticated health probe returning basic system metrics, including `active_sessions` and `max_sessions` [backend/routes/agent.py:612-622](), [backend/models.py:210-216]().
*   **`/api/health/llm`**: Executes a canary completion query via `acompletion` to verify provider credentials and network connectivity [backend/routes/agent.py:26-26](), [backend/routes/agent.py:625-654](), [backend/models.py:218-226]().

Sources: [backend/routes/agent.py:3-26](), [backend/routes/agent.py:55-55](), [backend/routes/agent.py:612-654](), [backend/models.py:210-226]()

---

# Page: Authentication and OAuth

# Authentication and OAuth

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/core/hf_access.py](agent/core/hf_access.py)
- [backend/dependencies.py](backend/dependencies.py)
- [backend/routes/auth.py](backend/routes/auth.py)
- [tests/unit/test_auth_token_propagation.py](tests/unit/test_auth_token_propagation.py)
- [tests/unit/test_hf_access.py](tests/unit/test_hf_access.py)

</details>



## Purpose and Scope
This page details the authentication and authorization architecture of the `ml-intern` web backend. It covers the Hugging Face (HF) OAuth 2.0 authorization code flow (`/auth/login`, `/auth/callback`, `/auth/logout`, `/auth/status`), `HttpOnly` cookie management, scope fingerprinting (`OAUTH_SCOPE_COOKIE`), token caching and validation, account plan normalization, namespace/credit access resolution (`jobs_access_from_whoami`), and development mode bypasses.

Sources: [backend/dependencies.py:1-250](), [backend/routes/auth.py:1-208]()

---

## Authentication Architecture and Modes

The backend supports two operating modes depending on environment configuration:
1. **Production Mode**: Activated when `OAUTH_CLIENT_ID` is defined [backend/dependencies.py:24-24](). Enforces the full Hugging Face OAuth 2.0 authorization code flow and validates requests via Bearer tokens or `HttpOnly` cookies.
2. **Development Mode**: Activated when `OAUTH_CLIENT_ID` is absent. Bypasses strict OAuth enforcement, returning either a derived identity from `HF_TOKEN` via `_dev_user_from_env()` or a static `DEV_USER` fallback [backend/dependencies.py:30-35](), [backend/dependencies.py:177-186]().

### Auth Entity Relationship

```mermaid
graph TD
    subgraph "Client Layer"
        FrontendReact["React Frontend"]
    end

    subgraph "FastAPI Routing Layer"
        AuthRouter["backend/routes/auth.py<br/>(oauth_login, oauth_callback, logout)"]
        StatusRouter["backend/routes/auth.py<br/>(auth_status)"]
    end

    subgraph "Dependency Injection"
        GetCurrentUser["backend/dependencies.py<br/>get_current_user()"]
        ValidateToken["backend/dependencies.py<br/>_validate_token()"]
        FetchPlan["backend/dependencies.py<br/>_fetch_user_plan()"]
    end

    subgraph "External HF Providers"
        OpenIDProvider["Hugging Face OpenID Provider<br/>(/oauth/authorize, /oauth/token, /oauth/userinfo)"]
        WhoAmIAPI["Hugging Face API<br/>(/api/whoami-v2)"]
    end

    FrontendReact -->|"/auth/login & /auth/callback"| AuthRouter
    AuthRouter -->|"/oauth/token & /oauth/userinfo"| OpenIDProvider
    FrontendReact -->|"API Requests with Bearer/Cookie"| GetCurrentUser
    GetCurrentUser -->|"_validate_token()"| OpenIDProvider
    GetCurrentUser -->|"_fetch_user_plan()"| WhoAmIAPI
```
Sources: [backend/routes/auth.py:66-200](), [backend/dependencies.py:93-163](), [backend/dependencies.py:210-235]()

---

## OAuth 2.0 Flow

The OAuth flow uses the standard Authorization Code grant type with Hugging Face as the OpenID Connect provider.

### 1. Login Initiation (`/auth/login`)
When a client requests `GET /auth/login`, `oauth_login()` [backend/routes/auth.py:66-97]() performs the following:
* Verifies that `OAUTH_CLIENT_ID` is set [backend/routes/auth.py:69-73]().
* Cleans up expired states in `oauth_states` [backend/routes/auth.py:76-76]().
* Generates a cryptographically secure CSRF `state` via `secrets.token_urlsafe(32)` [backend/routes/auth.py:79-79](), storing it with a 5-minute TTL [backend/routes/auth.py:35-36]().
* Builds the authorization redirect URL combining `OAUTH_CLIENT_ID`, redirect URI (`get_redirect_uri()`), and `OAUTH_SCOPES` [backend/routes/auth.py:88-97]().

### 2. Callback Handling (`/auth/callback`)
Upon redirection back to `GET /auth/callback`, `oauth_callback()` [backend/routes/auth.py:100-184]() executes:
* Validates and consumes the `state` parameter from `oauth_states` [backend/routes/auth.py:106-109]().
* Exchanges the authorization `code` for an access token via a POST request to `${OPENID_PROVIDER_URL}/oauth/token` [backend/routes/auth.py:116-130]().
* Asserts that all required scopes (`REQUIRED_OAUTH_SCOPES`) are present using `_missing_required_scopes()` [backend/routes/auth.py:141-149]().
* Sets two `HttpOnly` cookies on the resulting `RedirectResponse`:
  * `hf_access_token`: The raw OAuth access token (7-day max age, `samesite="lax"`, `secure` in production) [backend/routes/auth.py:166-174]().
  * `hf_oauth_scope_hash`: A scope fingerprint generated by `oauth_scope_fingerprint()` to detect contract changes [backend/routes/auth.py:175-183]().

### 3. Logout (`/auth/logout`)
`logout()` clears both `hf_access_token` and `hf_oauth_scope_hash` cookies and redirects to `/` [backend/routes/auth.py:187-193]().

Sources: [backend/routes/auth.py:66-193](), [backend/dependencies.py:39-51](), [backend/dependencies.py:82-86]()

---

## Token Validation, Caching, and User Plans

The backend minimizes latency and external rate-limiting by caching token introspection responses in memory.

### Token Validation Sequence

```mermaid
sequenceDiagram
    participant Client as FastAPI Endpoint
    participant Dep as get_current_user()
    participant Val as _validate_token()
    participant Cache as _token_cache (TTL 300s)
    participant HF as HF /oauth/userinfo
    participant WhoAmI as HF /api/whoami-v2

    Client->>Dep: Request with Authorization Bearer or Cookie
    Dep->>Val: _validate_token(token)
    Val->>Cache: Lookup token in memory
    alt Cache Hit & Valid Expiry
        Cache-->>Val: Return cached user_info
    else Cache Miss / Expired
        Val->>HF: GET /oauth/userinfo (Authorization: Bearer token)
        HF-->>Val: 200 OK (User JSON payload)
        Val->>Cache: Store (user_info, now + 300s)
    end
    Dep->>WhoAmI: _fetch_user_plan(token) -> fetch_whoami_v2()
    WhoAmI-->>Dep: whoami-v2 JSON (isPro flag)
    Dep-->>Client: Normalized user dict (user_id, username, plan, _hf_token)
```
Sources: [backend/dependencies.py:93-123](), [backend/dependencies.py:141-163](), [backend/dependencies.py:210-235]()

### Key Functions and Modules
* `get_current_user`: Inspects the `Authorization` header (`bearer_token_from_header`) or `hf_access_token` cookie. When using cookie auth, it invokes `_cookie_has_current_oauth_scope_marker()` to verify the scope fingerprint cookie matches current requirements.
* `_validate_token`: Queries `${OPENID_PROVIDER_URL}/oauth/userinfo` with a 10-second timeout, caching results in `_token_cache` for `TOKEN_CACHE_TTL = 300` seconds [backend/dependencies.py:28-28](), [backend/dependencies.py:93-123]().
* `_fetch_user_plan`: Calls `fetch_whoami_v2(token)` [backend/agent/core/hf_access.py:110-125]() and normalizes the tier via `normalize_hf_user_plan()` returning `'pro'` or `'free'` [backend/dependencies.py:136-163]().

Sources: [backend/dependencies.py:93-174]()

---

## Namespace and Jobs Access

Hugging Face Jobs are gated by *credits* on specific namespaces rather than subscription tier. The `agent/core/hf_access.py` module handles wallet and organization membership resolution.

### Namespace Resolution Logic
* `jobs_access_from_whoami(whoami)` extracts the user's personal username and organization memberships (`orgs`), compiling an eligible list of billing namespaces (`eligible_namespaces`) [agent/core/hf_access.py:85-98]().
* `resolve_jobs_namespace(token, requested_namespace)` ensures that requested job runs fall under an authorized personal or organization wallet, raising structured `JobsAccessError` exceptions when validation fails [agent/core/hf_access.py:134-169]().

Sources: [agent/core/hf_access.py:1-201](), [tests/unit/test_hf_access.py:1-96]()

---

## Development Mode Bypass

When `OAUTH_CLIENT_ID` is not configured (`AUTH_ENABLED = False`) [backend/dependencies.py:24-24]():
* `_dev_user_from_env()` attempts to inspect the local `HF_TOKEN` environment variable [backend/dependencies.py:177-185]().
* If a valid `HF_TOKEN` is found, it queries `fetch_whoami_v2()` to establish the developer's actual username, ensuring session trace uploads point to the correct personal namespace [backend/dependencies.py:181-197]().
* Otherwise, it falls back to a static `DEV_USER` dictionary (`user_id: "dev"`, `username: "dev"`, `plan: "pro"`) [backend/dependencies.py:30-35]().
* The `/auth/status` endpoint returns `{"auth_enabled": false}` so the frontend UI can adapt accordingly [backend/routes/auth.py:196-200]().

Sources: [backend/dependencies.py:24-35](), [backend/dependencies.py:177-197](), [backend/routes/auth.py:196-200]()

---

# Page: Usage Tracking and Billing

# Usage Tracking and Billing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/core/usage_thresholds.py](agent/core/usage_thresholds.py)
- [agent/core/yolo_budget.py](agent/core/yolo_budget.py)
- [agent/sft/tagger.py](agent/sft/tagger.py)
- [backend/kpis_scheduler.py](backend/kpis_scheduler.py)
- [backend/usage.py](backend/usage.py)
- [frontend/src/components/UsageMeter.tsx](frontend/src/components/UsageMeter.tsx)
- [frontend/src/lib/convert-llm-messages.ts](frontend/src/lib/convert-llm-messages.ts)
- [frontend/src/store/usageStore.ts](frontend/src/store/usageStore.ts)
- [scripts/build_kpis.py](scripts/build_kpis.py)
- [tests/unit/test_build_kpis.py](tests/unit/test_build_kpis.py)
- [tests/unit/test_usage.py](tests/unit/test_usage.py)
- [tests/unit/test_usage_threshold_approvals.py](tests/unit/test_usage_threshold_approvals.py)

</details>



The ML Intern backend implements a multi-layered usage tracking system designed to provide real-time cost visibility, enforce budget guardrails, and aggregate long-term key performance indicators (KPIs). The system reconciles local application telemetry with official Hugging Face billing data to ensure accuracy across model inference, cloud jobs, and dynamic sandboxes.

## Usage Meter and Telemetry

The `UsageMeter` component in the frontend provides a live view of session and account-level spend. It differentiates between **app-observed** telemetry (real-time estimates) and **official billing** data from the Hugging Face API [frontend/src/components/UsageMeter.tsx:177-223](), [frontend/src/store/usageStore.ts:61-70]().

### Implementation Details
The backend aggregates events (defined in `USAGE_EVENT_TYPES`) such as `llm_call`, `hf_job_complete`, `sandbox_create`, and `sandbox_destroy` to calculate costs [backend/usage.py:13-18]().

*   **Inference Costs**: Calculated per LLM call using `cost_usd` provided by the completion response [backend/usage.py:195-197]().
*   **HF Jobs**: Estimated based on the hardware flavor and billable seconds reported upon job completion [backend/usage.py:213-220]().
*   **Sandboxes**: Costs are derived by pairing `sandbox_create` (which contains hardware metadata) with `sandbox_destroy` (which contains lifetime duration) [backend/usage.py:221-226](). The system specifically ignores active sandboxes that haven't been destroyed yet to avoid premature billing estimates [tests/unit/test_usage.py:111-128]().

### Code Entity Mapping: Usage Flow
The following diagram illustrates how usage data flows from the agent loop into the persistent telemetry store and up to the UI.

**Usage Data Pipeline**
```mermaid
graph TD
    subgraph "Agent Core Space"
        A["agent_loop.py"] -- "emits" --> B["Event(event_type='llm_call')"]
        C["hf_jobs.py"] -- "emits" --> D["Event(event_type='hf_job_complete')"]
        S["sandbox.py"] -- "emits" --> SD["Event(event_type='sandbox_destroy')"]
    end

    subgraph "Backend Space [usage.py]"
        B & D & SD --> E["aggregate_usage_events()"]
        F["HF Billing API"] -- "polling" --> G["build_hf_billing_snapshot()"]
        E & G --> H["build_usage_response()"]
    end

    subgraph "Frontend Space"
        H -- "GET /api/usage" --> I["usageStore.ts:fetchUsage()"]
        I --> J["UsageMeter.tsx"]
        B & D & SD -- "SSE Stream" --> K["usageStore.ts:applyUsageEvent()"]
    end
```
Sources: [backend/usage.py:186-227](), [frontend/src/store/usageStore.ts:150-177](), [frontend/src/store/usageStore.ts:179-196](), [frontend/src/components/UsageMeter.tsx:177-223]().

## Budget Guardrails (YOLO Mode)

The "YOLO" (You Only Live Once) mode allows the agent to execute tools without manual user approval, provided it stays within a defined budget. This is managed by the `yolo_budget.py` module [agent/core/yolo_budget.py:1-9]().

### Reservation System
To prevent overspending during parallel tool execution or long-running jobs, the system uses a **Reservation** pattern:
1.  **Check**: Before a billable action, `check_session_budget` verifies if the `estimated_cost_usd` fits within the `remaining_cap_usd` [agent/core/yolo_budget.py:99-140]().
2.  **Reserve**: If allowed, `reserve_session_budget` deducts the estimate from the session's available cap and stores a `BudgetReservation` [agent/core/yolo_budget.py:142-172]().
3.  **Reconcile**: Once the actual cost is known (e.g., job finishes), `reconcile_budget_reservation` adjusts the session spend by the difference between the estimate and the actual cost [agent/core/yolo_budget.py:184-200]().
4.  **Pause**: If a completed action causes the spend to reach the cap, the system triggers a threshold block or approval request via state checks [agent/core/yolo_budget.py:202-206]().

### Usage Thresholds
Independent of YOLO mode, the agent monitors cumulative spend via `usage_thresholds.py`. It pauses the agent and requests a "Usage Acknowledgment" tool call when spend crosses predefined limits (defaulting to $5.00, then doubling) [agent/core/usage_thresholds.py:5-8](). The `next_usage_warning_threshold` function calculates the next step using a multiplier [agent/core/usage_thresholds.py:23-32]().

Sources: [agent/core/yolo_budget.py:12-27](), [agent/core/yolo_budget.py:142-172](), [agent/core/yolo_budget.py:184-200](), [agent/core/usage_thresholds.py:23-32]().

## KPI Scheduling and Rollups

The system includes an in-process scheduler (`kpis_scheduler.py`) that performs hourly rollups of session data into a central KPI dataset. This replaces external cron jobs to keep production secrets within the HF Space environment [backend/kpis_scheduler.py:1-6]().

*   **Frequency**: Runs at `:05` past every hour using `AsyncIOScheduler` [backend/kpis_scheduler.py:117-127]().
*   **Backfill**: On startup, it performs a 6-hour backfill to account for any downtime during Space restarts [backend/kpis_scheduler.py:94-98]().
*   **Data Flow**: It dynamically loads `scripts/build_kpis.py` and uses `HfApi` to process raw session logs from the `KPI_SOURCE_REPO` and upload aggregated metrics to the `KPI_TARGET_REPO` [backend/kpis_scheduler.py:70-83]().

Sources: [backend/kpis_scheduler.py:101-128](), [backend/kpis_scheduler.py:88-92](), [backend/kpis_scheduler.py:58-67]().

## SFT Tagger for Trajectory Analytics

For long-term improvement (Supervised Fine-Tuning), the `tagger.py` module analyzes session trajectories to generate metadata tags [agent/sft/tagger.py:1-6](). This allows researchers to filter datasets by cost, hardware usage, and task type.

| Namespace | Description | Logic |
| :--- | :--- | :--- |
| `cost:<bucket>` | Categorizes spend | `low` (<$0.10), `med` (<$1), `high` [agent/sft/tagger.py:109-114]() |
| `gpu:<kind>` | GPU family used | Maps hardware flavors (e.g., `a100-large` -> `gpu:a100`) [agent/sft/tagger.py:33-53]() |
| `task:<kind>` | Heuristic task detection | Detects `training`, `inference`, or `research_only` based on tool calls and script content [agent/sft/tagger.py:135-178]() |
| `hf_job:<facet>` | Job status tracking | Tags `submitted`, `succeeded`, `failed`, or `oom` [agent/sft/tagger.py:12-13]() |
| `model:<family>` | Model architecture | Maps model names to families like `sonnet`, `opus`, `deepseek` [agent/sft/tagger.py:78-98]() |

### Code Entity Mapping: SFT Tagger Logic
```mermaid
graph LR
    subgraph "Trajectory Input"
        T["Trajectory dict"] -- "events[]" --> P["tag_session()"]
        T -- "messages[]" --> P
        T -- "model_name" --> P
    end

    subgraph "Tagger Logic [agent/sft/tagger.py]"
        P --> F1["_model_family()"]
        P --> F2["_cost_bucket()"]
        P --> F3["_infer_task_tag()"]
        P --> F4["_has_oom_signal()"]
        P --> F5["_turns_bucket()"]
    end

    subgraph "Output Tags"
        F1 --> O1["model:sonnet"]
        F2 --> O2["cost:med"]
        F3 --> O3["task:training"]
        F4 --> O4["hf_job:oom"]
        F5 --> O5["turns:medium"]
    end
```
Sources: [agent/sft/tagger.py:181-220](), [agent/sft/tagger.py:135-178](), [agent/sft/tagger.py:78-106]().

---

# Page: Web Frontend

# Web Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/index.html](frontend/index.html)
- [frontend/src/App.tsx](frontend/src/App.tsx)
- [frontend/src/components/Layout/AppLayout.tsx](frontend/src/components/Layout/AppLayout.tsx)
- [frontend/src/components/RetirementPage.tsx](frontend/src/components/RetirementPage.tsx)
- [frontend/src/components/WelcomeScreen/WelcomeScreen.tsx](frontend/src/components/WelcomeScreen/WelcomeScreen.tsx)
- [frontend/src/theme.ts](frontend/src/theme.ts)
- [frontend/vite.config.ts](frontend/vite.config.ts)
- [tests/unit/test_retired_web_app.py](tests/unit/test_retired_web_app.py)

</details>



The `ml-intern` web frontend is a React application built with TypeScript, Vite, Material UI (MUI), and Zustand [frontend/src/components/Layout/AppLayout.tsx:35-47](). It provides a multi-panel workspace supporting real-time streaming via Server-Sent Events (SSE), code inspection, session state management, and custom theme handling [frontend/src/theme.ts:35-106](). 

As part of the project's archival and retirement path, the UI also features a retirement landing component pointing users toward HuggingChat [frontend/src/components/RetirementPage.tsx:6-121]().

### Core Technologies
*   **Framework & Bundler:** React 18 with TypeScript, built using Vite [frontend/vite.config.ts:1-30]().
*   **UI Component Library:** Material UI (MUI) 6 with a custom design system and dark/light token palettes [frontend/src/theme.ts:35-106]().
*   **State Management:** Zustand stores (`sessionStore`, `agentStore`, `layoutStore`, `usageStore`) for global and per-session reactivity [frontend/src/components/Layout/AppLayout.tsx:21-29]().
*   **Streaming & Transport:** Vercel AI SDK (`@ai-sdk/react`) integrated with a custom SSE transport layer for agent message streams [frontend/src/components/SessionChat.tsx:4-7]().

Sources: [frontend/src/components/Layout/AppLayout.tsx:21-47](), [frontend/src/theme.ts:35-106](), [frontend/vite.config.ts:1-30]().

## Component Hierarchy and Layout

The application layout is orchestrated by `AppLayout`, which handles responsive breakpoints, sidebar toggles, and resizable split-pane widths for code panels [frontend/src/components/Layout/AppLayout.tsx:35-65]().

### Major Layout Regions
1.  **Session Sidebar (`SessionSidebar`):** Manages historical agent sessions, creation of new sessions, and navigation [frontend/src/components/Layout/AppLayout.tsx:24]().
2.  **Chat Interface (`SessionChat`):** Renders the active conversation thread, message list input, and status bars [frontend/src/components/SessionChat.tsx:4-7]().
3.  **Code and Research Panel (`CodePanel`):** A resizable side pane used for displaying generated scripts, file content, and research execution steps [frontend/src/components/Layout/AppLayout.tsx:26, 57-65]().
4.  **Welcome Screen & Retirement View (`WelcomeScreen` / `RetirementPage`):** Onboarding workflows and notices guiding users to migrate to HuggingChat [frontend/src/components/WelcomeScreen/WelcomeScreen.tsx:182-216](), [frontend/src/components/RetirementPage.tsx:6-121]().

### Component Architecture

```mermaid
graph TD
    subgraph "React Component Hierarchy"
        ROOT["App (App.tsx)"] --> RET["RetirementPage (RetirementPage.tsx)"]
        ROOT --> LAYOUT["AppLayout (AppLayout.tsx)"]
        LAYOUT --> SIDEBAR["SessionSidebar (SessionSidebar.tsx)"]
        LAYOUT --> CHAT["SessionChat (SessionChat.tsx)"]
        LAYOUT --> CODE["CodePanel (CodePanel.tsx)"]
        LAYOUT --> WELCOME["WelcomeScreen (WelcomeScreen.tsx)"]
    end

    subgraph "State Management Stores"
        AS["agentStore (agentStore.ts)"]
        SS["sessionStore (sessionStore.ts)"]
        LS["layoutStore (layoutStore.ts)"]
    end

    LAYOUT -- "reads/writes" --> AS
    LAYOUT -- "reads/writes" --> SS
    LAYOUT -- "reads/writes" --> LS
```
Sources: [frontend/src/App.tsx:1-7](), [frontend/src/components/Layout/AppLayout.tsx:21-29](), [frontend/src/components/RetirementPage.tsx:6-121]()

## System Integration & Theming

### Theming and Design Tokens
The application supports both dark and light modes through a custom MUI theme configuration defined in `frontend/src/theme.ts` [frontend/src/theme.ts:35-106](). CSS variables such as `--bg`, `--panel`, `--text`, `--accent-yellow`, and `--border` are injected into `:0` / `:root` to maintain consistent styling across native elements and MUI components [frontend/src/theme.ts:109-143]().

### Lifecycle and Cleanup
`AppLayout` monitors backend LLM health on mount via `/api/health/llm` [frontend/src/components/Layout/AppLayout.tsx:90-110]() and automatically sends beacon requests to tear down active remote sandboxes (`/api/session/{sessionId}/sandbox/teardown`) when the browser window unloads [frontend/src/components/Layout/AppLayout.tsx:130-159]().

### Data Flow and Communication
```mermaid
sequenceDiagram
    participant UI as "SessionChat (SessionChat.tsx)"
    participant SDK as "useAgentChat hook"
    participant API as "FastAPI /api/chat"
    participant AGENT as "AgentSession (Backend)"

    UI->>SDK: "handleSubmit(message)"
    SDK->>API: "POST /api/chat/{session_id}"
    API->>AGENT: "submission_queue.put()"
    AGENT-->>API: "SSE Stream (text, tool_call, status)"
    API-->>SDK: "SSE Response Stream"
    SDK->>UI: "Update MessageList & State Stores"
```
Sources: [frontend/src/components/Layout/AppLayout.tsx:130-159](), [frontend/src/components/SessionChat.tsx:4-7]()

## Child Pages

For detailed technical specifications of the frontend subsystems, refer to the following child pages:

*   **[Chat Interface Components](#6.1)** — Covers `SessionChat`, `MessageList`, `MessageBubble`, `MarkdownContent`, `ChatInput`, `ActivityStatusBar`, and the message rendering pipeline.
*   **[Tool Call UI and Approval Workflow](#6.2)** — Covers `ToolCallGroup`, batch approval logic, `InlineApproval`, `ResearchSteps` display, `CodePanel`, and localStorage persistence.
*   **[State Management and Data Flow](#6.3)** — Covers the three-layer Zustand architecture (`agentStore`, `sessionStore`, `layoutStore`), `useAgentChat`, and the visibility/sleep recovery mechanism.

Sources: [frontend/src/components/Layout/AppLayout.tsx:21-29]()

---

# Page: Chat Interface Components

# Chat Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/components/Chat/ActivityStatusBar.tsx](frontend/src/components/Chat/ActivityStatusBar.tsx)
- [frontend/src/components/Chat/ChatErrorBanner.tsx](frontend/src/components/Chat/ChatErrorBanner.tsx)
- [frontend/src/components/Chat/ChatInput.tsx](frontend/src/components/Chat/ChatInput.tsx)
- [frontend/src/components/Chat/MarkdownContent.tsx](frontend/src/components/Chat/MarkdownContent.tsx)
- [frontend/src/components/Chat/MessageBubble.tsx](frontend/src/components/Chat/MessageBubble.tsx)
- [frontend/src/components/Chat/MessageList.tsx](frontend/src/components/Chat/MessageList.tsx)
- [frontend/src/components/Chat/UserMessage.tsx](frontend/src/components/Chat/UserMessage.tsx)
- [frontend/src/components/CodePanel/CodePanel.tsx](frontend/src/components/CodePanel/CodePanel.tsx)
- [frontend/src/components/SessionChat.tsx](frontend/src/components/SessionChat.tsx)
- [frontend/src/components/SessionSidebar/SessionSidebar.tsx](frontend/src/components/SessionSidebar/SessionSidebar.tsx)
- [frontend/src/store/sessionStore.ts](frontend/src/store/sessionStore.ts)
- [frontend/src/types/agent.ts](frontend/src/types/agent.ts)

</details>



## Purpose and Scope

This page documents the React/TypeScript chat interface components of the `ml-intern` web frontend. It covers the message rendering pipeline, real-time event subscription via Server-Sent Events (SSE), session management stores, and individual UI components including `SessionChat`, `MessageList`, `MessageBubble`, `MarkdownContent`, `ChatInput`, `ActivityStatusBar`, `ChatErrorBanner`, and `SessionSidebar`.

Sources:
- [frontend/src/components/SessionChat.tsx:1-24]()
- [frontend/src/components/Chat/MessageList.tsx:1-16]()

## Overview and Message Pipeline

The chat interface is centered around the `SessionChat` component, which manages the lifecycle of a single conversation session. The message rendering pipeline transforms raw events from the backend into a structured UI consisting of text bubbles, tool execution blocks, and markdown content.

### The Rendering Pipeline

1.  **Transport & Subscription**: The `useAgentChat` hook maintains an SSE connection to the backend via the Vercel AI SDK transport layer. It handles `onReady`, `onError`, and `onSessionDead` callbacks to manage session connectivity [frontend/src/components/SessionChat.tsx:32-54]().
2.  **State Management**: Messages are stored as `UIMessage` objects in per-session stores. `MessageList` iterates through these messages and maintains automatic scroll tracking (`stickToBottom`) [frontend/src/components/MessageList.tsx:63-93]().
3.  **Dispatch**: `MessageBubble` determines whether to delegate rendering to `UserMessage` or `AssistantMessage` based on the message role [frontend/src/components/Chat/MessageBubble.tsx:16-50]().
4.  **Content Rendering**: Text parts are passed to `MarkdownContent` with throttling for streaming tokens [frontend/src/components/Chat/MarkdownContent.tsx:163-182](), while interactive user actions like edit/regenerate are handled inside `UserMessage` [frontend/src/components/Chat/UserMessage.tsx:39-68]().

Title: Message Streaming Data Flow
```mermaid
graph TD
    User["User Input"] --> ChatInput["ChatInput.tsx"]
    ChatInput --> handleSendMessage["handleSendMessage (SessionChat.tsx)"]
    handleSendMessage --> sendMessage["sendMessage (useAgentChat hook)"]
    sendMessage --> SSE["SSE /api/chat/{sessionId}"]
    SSE -- "Streaming Events" --> useAgentChat["useAgentChat"]
    useAgentChat -- "Update messages state" --> MessageList["MessageList.tsx"]
    MessageList --> MessageBubble["MessageBubble.tsx"]
    MessageBubble --> UserMessage["UserMessage.tsx"]
    MessageBubble --> AssistantMessage["AssistantMessage.tsx"]
    AssistantMessage --> MarkdownContent["MarkdownContent.tsx"]
```

Sources:
- [frontend/src/components/SessionChat.tsx:25-163]()
- [frontend/src/components/Chat/MessageList.tsx:61-155]()
- [frontend/src/components/Chat/MessageBubble.tsx:16-50]()
- [frontend/src/components/Chat/MarkdownContent.tsx:163-182]()

---

## Core Chat Components

### SessionChat
`SessionChat` is the per-session container responsible for orchestrating chat UI elements when a session is active. It handles:
- Session switching via `useAgentStore.switchActiveSession` [frontend/src/components/SessionChat.tsx:61]().
- Tab visibility change re-syncing to recover from browser timer throttling in background tabs [frontend/src/components/SessionChat.tsx:69-77]().
- Auto-titling sessions upon the first user message via `POST /api/title` [frontend/src/components/SessionChat.tsx:98-113]().
- Conditional rendering of `ExpiredBanner`, `ChatErrorBanner`, and `ChatInput` based on session state [frontend/src/components/SessionChat.tsx:131-160]().

### MessageList and MessageBubble
`MessageList` manages container scrolling logic, auto-sticking to the bottom when new tokens arrive unless scrolled up [frontend/src/components/Chat/MessageList.tsx:63-93](). When no messages exist and the agent is idle, it renders `WelcomeGreeting` [frontend/src/components/Chat/MessageList.tsx:131-133](). `MessageBubble` acts as a dispatcher routing messages to `UserMessage` or `AssistantMessage` [frontend/src/components/Chat/MessageBubble.tsx:26-47](). `UserMessage` supports inline editing and re-generation via `onEditAndRegenerate` [frontend/src/components/Chat/UserMessage.tsx:39-63]().

### MarkdownContent
`MarkdownContent` utilizes `useThrottledValue` to throttle ReactMarkdown re-parses during streaming to ~12fps (every 80ms), avoiding layout thrashing while providing a smooth typewriter effect [frontend/src/components/Chat/MarkdownContent.tsx:117-161](). It integrates GitHub Flavored Markdown (GFM) via `remark-gfm` and applies CSS variable-driven styling [frontend/src/components/Chat/MarkdownContent.tsx:14-109]().

### ChatInput
A feature-rich input component supporting:
- Model selection dropdown containing configurations for Claude Opus 4.8, GPT-5.5, GLM 5.2, DeepSeek V4 Pro, and others [frontend/src/components/Chat/ChatInput.tsx:50-88]().
- Dataset uploads supporting `.csv`, `.json`, and `.jsonl` formats up to 100MB via `apiUpload` [frontend/src/components/Chat/ChatInput.tsx:178-180]().
- Disabling submission when inputs are locked or waiting for tool approvals [frontend/src/components/SessionChat.tsx:150-158]().

### ActivityStatusBar
Provides real-time visual feedback on agent activities. It maps raw `ActivityStatus` objects (thinking, streaming, tool execution, waiting approval) to human-readable labels [frontend/src/components/Chat/ActivityStatusBar.tsx:99-117](). It parses specialized JSON payloads from the `research` tool to display concise status updates (e.g., browsing trending papers or searching code examples) [frontend/src/components/Chat/ActivityStatusBar.tsx:24-97]().

### ChatErrorBanner
Displays API or execution errors with actionable controls, including copying formatted debugging details to the clipboard, dismissing the error, or triggering Hugging Face Pro subscription upgrades when encountering inference credit limits [frontend/src/components/Chat/ChatErrorBanner.tsx:39-131]().

Sources:
- [frontend/src/components/SessionChat.tsx:25-163]()
- [frontend/src/components/Chat/MessageList.tsx:61-155]()
- [frontend/src/components/Chat/MessageBubble.tsx:16-50]()
- [frontend/src/components/Chat/UserMessage.tsx:24-210]()
- [frontend/src/components/Chat/MarkdownContent.tsx:117-182]()
- [frontend/src/components/Chat/ChatInput.tsx:50-180]()
- [frontend/src/components/Chat/ActivityStatusBar.tsx:24-146]()
- [frontend/src/components/Chat/ChatErrorBanner.tsx:39-154]()

---

## Navigation and State Management

### SessionSidebar
`SessionSidebar` renders the list of recent chat sessions, handles session creation (`POST /api/session`), deletion with confirmation (`DELETE /api/session/{sessionId}`), and active session switching [frontend/src/components/SessionSidebar/SessionSidebar.tsx:55-150](). On mount, it fetches durable server-side sessions and merges them into the local store [frontend/src/components/SessionSidebar/SessionSidebar.tsx:36-51]().

### Session Store Integration
The `useSessionStore` Zustand store coordinates session metadata (`SessionMeta`), handling persistence, active session pointers, capacity limits, expiration flags, and YOLO cost-cap policies [frontend/src/store/sessionStore.ts:7-170]().

Title: UI Action to Code Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        NewChat["'Create new chat'"]
        SwitchChat["'Select session'"]
        SendPrompt["'Ask a question'"]
    end

    subgraph "Code Entity Space"
        NewChat --> SessionSidebar["SessionSidebar.tsx"]
        SessionSidebar --> createSession["useSessionStore().createSession()"]
        
        SwitchChat --> switchSession["useSessionStore().switchSession()"]
        switchSession --> activateApi["POST /api/session/{id}/activate"]
        
        SendPrompt --> ChatInput["ChatInput.tsx"]
        ChatInput --> handleSendMessage["SessionChat.handleSendMessage()"]
        handleSendMessage --> useAgentChat["useAgentChat.sendMessage()"]
    end
```

Sources:
- [frontend/src/components/SessionSidebar/SessionSidebar.tsx:28-150]()
- [frontend/src/store/sessionStore.ts:57-170]()
- [frontend/src/components/SessionChat.tsx:89-116]()

---

# Page: Tool Call UI and Approval Workflow

# Tool Call UI and Approval Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/components/Chat/ToolCallGroup.tsx](frontend/src/components/Chat/ToolCallGroup.tsx)
- [frontend/src/components/JobsUpgradeDialog.tsx](frontend/src/components/JobsUpgradeDialog.tsx)
- [frontend/src/components/YoloControl.tsx](frontend/src/components/YoloControl.tsx)
- [frontend/src/lib/research-store.ts](frontend/src/lib/research-store.ts)
- [frontend/src/store/agentStore.ts](frontend/src/store/agentStore.ts)

</details>



The **Tool Call UI** is responsible for rendering the execution lifecycle of agentic tools, managing user permissions for sensitive operations, and providing specialized displays for complex sub-processes like the research agent. It bridges the "Natural Language Space" of the conversation with the "Code Entity Space" of tool execution.

## ToolCallGroup Architecture

The `ToolCallGroup` component is the primary container for rendering tool interactions within a message bubble [frontend/src/components/Chat/ToolCallGroup.tsx:73-76](). It manages an array of `DynamicToolPart` objects, which represent the state of one or more tool calls issued by the LLM in a single turn [frontend/src/components/Chat/ToolCallGroup.tsx:21-23]().

### Tool States and Rendering
Tools transition through primary states defined by the Vercel AI SDK and the backend event stream. The `ToolCallGroup` component handles the rendering logic for each state:

| State | Visual Representation | Logic / Component |
| :--- | :--- | :--- |
| `call` | Skeleton / Loading | Rendered when the tool call is initiated but not yet acknowledged. |
| `result` | Success (Green) | Indicates the tool has finished and returned data. |
| `output-error` | Error (Red) | Displays error text or "Cancelled by user" status [frontend/src/components/Chat/ToolCallGroup.tsx:67-71](). |

### Code Entity Mapping: Tool UI Lifecycle
This diagram illustrates how React components and state objects map to the tool execution flow, bridging Natural Language Space to Code Entity Space.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserMsg["User Message"]
        AssistantMsg["Assistant Response"]
    end

    subgraph "Code_Entity_Space_Frontend"
        TCG["ToolCallGroup.tsx"]
        IA["InlineApproval"]
        CP["CodePanel.tsx"]
        AS["useAgentStore"]
        ASB["ActivityStatusBar.tsx"]
    end

    subgraph "Code_Entity_Space_Backend"
        TR["ToolRouter"]
        AL["agent_loop.py"]
    end

    UserMsg --> AL
    AL --> TR
    TR -- "Event: tool-call" --> TCG
    TCG -- "state: approval-requested" --> IA
    IA -- "approveTools()" --> AS
    AS -- "POST /api/approve" --> AL
    TCG -- "Click Tool" --> CP
    AL -- "research logs" --> ASB
    ASB -- "ActivityStatus" --> TCG
```
Sources: [frontend/src/components/Chat/ToolCallGroup.tsx:73-76](), [frontend/src/store/agentStore.ts:59-65]()

---

## Approval Workflow and YOLO Mode

Sensitive tools (e.g., `bash`, `hf_jobs`, `write`) require user confirmation before execution. This behavior can be bypassed using the "YOLO" (auto-approval) feature managed by `YoloControl` [frontend/src/components/YoloControl.tsx:24-25]().

### YOLO Control and Budgeting
The `YoloControl` component allows users to enable auto-approval for a session with a specific cost cap [frontend/src/components/YoloControl.tsx:126-155]():
*   **Cost Cap:** Users set a budget (default $5) [frontend/src/components/YoloControl.tsx:16]().
*   **Persistence:** The policy is patched to the backend via `PATCH /api/session/{id}/yolo` [frontend/src/components/YoloControl.tsx:52-55]().
*   **Budget Blocks:** If a tool call exceeds the remaining cap, the UI renders a budget block state using metadata from `agentStore.budgetBlocks` [frontend/src/store/agentStore.ts:151-152]().

### InlineApproval and Script Editing
When a tool requires permission, the UI facilitates a batch approval logic.
*   **Feedback Logic:** Users can provide natural language feedback if rejecting a tool via the `approveTools` callback [frontend/src/components/Chat/ToolCallGroup.tsx:75]().
*   **Script Editing:** For tools involving code (like `hf_jobs`), users can edit the script before approving. The edited content is tracked via `editedScripts` in the `agentStore` and retrieved during approval via `getEditedScript` [frontend/src/store/agentStore.ts:132](), [frontend/src/store/agentStore.ts:186]().

Sources: [frontend/src/components/YoloControl.tsx:45-68](), [frontend/src/store/agentStore.ts:131-132](), [frontend/src/store/agentStore.ts:186]()

---

## Research Sub-agent Display

The `research` tool spawns a sub-agent that performs multiple internal steps. The `ToolCallGroup` provides a specialized rolling display for these sub-tasks.

### Research Steps and Stats
-   **Step Parsing:** The UI parses log strings like `▸ tool_name {json}` using `parseStepArgs` to create human-readable labels [frontend/src/components/Chat/ToolCallGroup.tsx:127-154](). It handles truncated JSON by extracting key-value pairs via regex to ensure the UI remains responsive even during streaming [frontend/src/components/Chat/ToolCallGroup.tsx:141-153]().
-   **Live Stats:** A chip displays live metrics: `running · X tools · Y tokens · Zs` [frontend/src/components/Chat/ToolCallGroup.tsx:112-124](). Elapsed time is computed synchronously using a `useSecondTick` hook [frontend/src/components/Chat/ToolCallGroup.tsx:85-92]().
-   **Persistence:** Research steps and stats are persisted in `localStorage` via `research-store.ts` to survive page refreshes during long-running research tasks [frontend/src/lib/research-store.ts:34-45](). It keeps a maximum of 4 steps defined by `RESEARCH_MAX_STEPS` [frontend/src/lib/research-store.ts:8]().

### Code Entity Mapping: Research UI State Flow
This diagram maps the natural language inputs and sub-agent logs to the frontend research storage and component rendering pipeline.

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        SubAgentPrompt["Research Task Prompt"]
    end

    subgraph "Code_Entity_Space_Backend"
        PT["Research Sub-Agent Execution"]
    end

    subgraph "Code_Entity_Space_Frontend"
        RS["research-store.ts"]
        AS["agentStore.ts"]
        TCG["ToolCallGroup.tsx"]
        PSA["parseStepArgs()"]
        UST["useSecondTick()"]
    end

    SubAgentPrompt --> PT
    PT -- "Log Event" --> AS
    AS -- "saveResearch()" --> RS
    RS -- "loadResearch()" --> TCG
    TCG --> PSA
    TCG --> UST
    PSA -- "Label" --> TCG
```
Sources: [frontend/src/components/Chat/ToolCallGroup.tsx:127-154](), [frontend/src/lib/research-store.ts:7-15](), [frontend/src/store/agentStore.ts:88-89]()

---

## CodePanel and Hardware Context

The `CodePanel` is a side-drawer component used for deep inspection of tool outputs and editing of proposed scripts.

### Hardware Pricing and Jobs Upgrades
For `hf_jobs`, the UI provides critical context regarding hardware and billing:
*   **Hardware Labels:** The UI displays hardware flavor and pricing information (formatted via `formatApprovalUsd`) to inform the user before approval [frontend/src/components/Chat/ToolCallGroup.tsx:28-42]().
*   **JobsUpgradeDialog:** If a job fails due to insufficient credits, the `JobsUpgradeDialog` is triggered, providing links to HF billing (`HF_BILLING_URL`) and a retry mechanism [frontend/src/components/JobsUpgradeDialog.tsx:7-28]().
*   **Interactive Editing:** Users can modify Python scripts directly in the panel, with changes bound to session state management.

Sources: [frontend/src/components/Chat/ToolCallGroup.tsx:28-42](), [frontend/src/components/JobsUpgradeDialog.tsx:7-28]()

---

# Page: State Management and Data Flow

# State Management and Data Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/hooks/useAgentChat.ts](frontend/src/hooks/useAgentChat.ts)
- [frontend/src/lib/backend-message-store.ts](frontend/src/lib/backend-message-store.ts)
- [frontend/src/lib/chat-message-store.ts](frontend/src/lib/chat-message-store.ts)
- [frontend/src/lib/sse-chat-transport.ts](frontend/src/lib/sse-chat-transport.ts)
- [frontend/src/store/layoutStore.ts](frontend/src/store/layoutStore.ts)
- [frontend/src/types/events.ts](frontend/src/types/events.ts)
- [frontend/src/utils/model.ts](frontend/src/utils/model.ts)
- [tests/unit/test_session_persistence.py](tests/unit/test_session_persistence.py)

</details>



This section details the frontend state architecture of the ML Engineering Assistant. The system employs a three-layer state management strategy to handle real-time streaming, per-session persistence, and UI layout synchronization.

## Three-Layer State Architecture

The frontend state is partitioned into three specialized stores to separate concerns between chat logic, session metadata, and UI configuration.

### 1. Agent Store (`agentStore`)
Managed via **Zustand**, the `agentStore` handles the "operational" state of the agent. It implements a per-session snapshot pattern where background sessions maintain their own state (processing flags, research steps, plan items) in a `sessionStates` map [frontend/src/store/agentStore.ts:111-114](). When a session becomes active, its state is mirrored to flat top-level fields for easy consumption by UI components [frontend/src/store/agentStore.ts:15-17]().

Key features include:
- **Activity Tracking**: Manages `activityStatus` (idle, thinking, tool, waiting-approval, etc.) [frontend/src/store/agentStore.ts:59-65]().
- **Panel Management**: Controls the single-artifact right panel (`panelData`) which displays scripts and tool outputs [frontend/src/store/agentStore.ts:32-38]().
- **Plan Persistence**: Tracks the multi-step plan items generated by the agent [frontend/src/store/agentStore.ts:21-25]().
- **Tool-Specific State**: Persists `editedScripts`, `jobUrls`, `trackioDashboards`, and `budgetBlocks` for the current interaction [frontend/src/store/agentStore.ts:132-152]().

### 2. Session Store (`sessionStore`)
This store manages the lifecycle of chat sessions. It is persisted to `localStorage` using Zustand's `persist` middleware [frontend/src/store/sessionStore.ts:58-59](). It tracks session metadata such as titles, creation dates, and whether a session is "expired" (meaning the backend has purged it) [frontend/src/store/sessionStore.ts:100-104]().

Key functions:
- `mergeServerSessions`: Merges durable server-side sessions into local sidebar metadata, including `auto_approval` (YOLO) policies [frontend/src/store/sessionStore.ts:114-171]().
- `renameSession`: Atomically swaps session IDs in the list and localStorage caches during rehydration [frontend/src/store/sessionStore.ts:51-54]().

### 3. Layout Store (`layoutStore`)
Handles non-agent UI state such as sidebar visibility, theme modes (dark/light), and panel widths [frontend/src/store/layoutStore.ts:6-17](). It persists the `themeMode` to `localStorage` [frontend/src/store/layoutStore.ts:36-40]().

Sources: [frontend/src/store/agentStore.ts:1-17](), [frontend/src/store/sessionStore.ts:7-59](), [frontend/src/store/layoutStore.ts:1-41]().

---

## Data Flow: Message Processing

The application bridges the Vercel AI SDK with a custom Server-Sent Events (SSE) transport to handle the complex event types produced by the agent.

### Message Transformation Pipeline
The backend communicates using a custom `AgentEvent` protocol [frontend/src/types/events.ts:29-33](). These events are transformed into standard `UIMessage` objects for the chat interface.

| Component | Role | File Reference |
| :--- | :--- | :--- |
| `SSEChatTransport` | Bridges SSE stream to Vercel AI SDK `UIMessageChunk` interface. | [frontend/src/lib/sse-chat-transport.ts:1-13]() |
| `createSSEParserStream` | Parses raw text stream into `AgentEvent` JSON objects. | [frontend/src/lib/sse-chat-transport.ts:179-245]() |
| `llmMessagesToUIMessages` | Converts backend LLM format to SDK-compatible `UIMessage` format, pairing tool calls with results and handling pending approvals. | [frontend/src/lib/convert-llm-messages.ts:42-208]() |

### Natural Language to Code Entity Mapping
This diagram illustrates how a user's intent travels through the code entities responsible for state and transport.

Title: "User Interaction and State Sync Flow"
```mermaid
graph TD
    User["User Input"] --> Hook["useAgentChat.ts"]
    Hook -- "useChat()" --> SDK["Vercel AI SDK"]
    SDK -- "sendMessages()" --> Trans["SSEChatTransport.ts"]
    Trans -- "apiFetch(POST /api/chat)" --> Backend["FastAPI Backend"]
    
    subgraph "State Updates"
        Trans -- "onToolLog / onPlanUpdate" --> Callbacks["SideChannelCallbacks"]
        Callbacks -- "updateSession()" --> AgentStore["agentStore.ts (Zustand)"]
        AgentStore -- "mirrors to" --> FlatState["Flat Global Fields"]
    end

    subgraph "Persistence"
        Hook -- "saveMessages()" --> MsgStore["chat-message-store.ts"]
        Hook -- "saveBackendMessages()" --> BMsgStore["backend-message-store.ts"]
        MsgStore -- "JSON.stringify" --> LocalStorage["localStorage (hf-agent-messages)"]
    end
```
Sources: [frontend/src/hooks/useAgentChat.ts:10-22](), [frontend/src/lib/sse-chat-transport.ts:8-13](), [frontend/src/store/agentStore.ts:15-17](), [frontend/src/lib/chat-message-store.ts:1-15]().

---

## The `useAgentChat` Hook

The `useAgentChat` hook is the central coordinator for a single session. It initializes the `useChat` hook from the Vercel AI SDK and configures the `SSEChatTransport` [frontend/src/hooks/useAgentChat.ts:11-13]().

### Side-Channel Callbacks
While the AI SDK handles the message stream, `SSEChatTransport` forwards non-chat events (side-channels) to the `agentStore` via callbacks [frontend/src/lib/sse-chat-transport.ts:17-46]():
- **`onPlanUpdate`**: Updates the global plan visualization and automatically opens the right panel if closed [frontend/src/hooks/useAgentChat.ts:165-171]().
- **`onToolLog`**: Handles logs for `research` sub-agents, parsing step logs into `researchAgents` state [frontend/src/hooks/useAgentChat.ts:172-185]().
- **`onProcessing`**: Sets the UI to a "thinking" state [frontend/src/hooks/useAgentChat.ts:150-154]().
- **`onApprovalRequired`**: Triggers a notification and updates the session's `needsAttention` flag in the sidebar [frontend/src/hooks/useAgentChat.ts:210-218]().
- **`onCompacted`**: Logs token reduction after context compression [frontend/src/hooks/useAgentChat.ts:162-164]().

Sources: [frontend/src/hooks/useAgentChat.ts:87-230](), [frontend/src/lib/sse-chat-transport.ts:17-46]().

---

## Persistence and Recovery

### Message Storage Layers
The system maintains multiple caches in `localStorage` to ensure durability:
1. **`chat-message-store.ts`**: Stores `UIMessage[]` for immediate UI rendering, keyed by session ID [frontend/src/lib/chat-message-store.ts:11-14]().
2. **`backend-message-store.ts`**: Stores raw `litellm` message dictionaries [frontend/src/hooks/useAgentChat.ts:15]().
3. **`research-store.ts`**: Persists detailed research steps and sub-agent trajectories [frontend/src/hooks/useAgentChat.ts:16]().

### Session Recovery Mechanism
The `useAgentChat` hook manages "reactivation" hydration. Only the active tab or a session the backend reports as mid-turn (`isProcessing`) gets a reactivating hydration to prevent refilling the active-session pool on app load [frontend/src/hooks/useAgentChat.ts:94-101](). If a session is detected as `expired` (backend no longer recognizes the ID), the UI displays a recovery banner [frontend/src/types/agent.ts:28-32]().

### Code Entity Association
The following diagram maps the high-level data persistence concepts to the specific code modules.

Title: "Data Persistence Architecture"
```mermaid
graph LR
    subgraph "In-Memory (Zustand)"
        A["agentStore.ts"]
        B["sessionStore.ts"]
    end

    subgraph "Browser Storage"
        C["chat-message-store.ts"]
        D["backend-message-store.ts"]
        E["research-store.ts"]
        F["localStorage"]
    end

    A -- "Non-persisted UI state" --> RAM["Browser RAM"]
    B -- "persist middleware" --> F
    C -- "saveMessages()" --> F
    D -- "saveBackendMessages()" --> F
    E -- "saveResearch()" --> F

    style F stroke-dasharray: 5 5
```
Sources: [frontend/src/lib/chat-message-store.ts:39-57](), [frontend/src/store/sessionStore.ts:58-59](), [frontend/src/hooks/useAgentChat.ts:14-16](), [frontend/src/types/agent.ts:13-37]().

---

# Page: Deployment and Infrastructure

# Deployment and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/assets/ml-intern-retirement.jpg](.github/assets/ml-intern-retirement.jpg)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [backend/retired_main.py](backend/retired_main.py)
- [backend/start.sh](backend/start.sh)
- [pyproject.toml](pyproject.toml)
- [scripts/prioritize_backlog.py](scripts/prioritize_backlog.py)
- [tests/unit/test_prioritize_backlog.py](tests/unit/test_prioritize_backlog.py)
- [uv.lock](uv.lock)

</details>



The `ml-intern` system is designed for deployment on **Hugging Face Spaces**, utilizing a containerized architecture that bridges frontend assets with a FastAPI backend [Dockerfile:1-59](). The infrastructure emphasizes reproducible builds via `uv` and robust configuration management.

## Containerization and Build Pipeline

The application is packaged using a multi-stage `Dockerfile` to optimize image size and security [Dockerfile:1-59]().

*   **Frontend Stage**: Uses `node:20-alpine` to install dependencies and build the React application into static assets [Dockerfile:2-7]().
*   **Production Stage**: Based on `python:3.12-slim` and incorporates the `uv` binary for dependency resolution [Dockerfile:10-13]().
*   **Security**: Creates a non-root user with `UID 1000`, which is required for running on Hugging Face Spaces [Dockerfile:15-16]().
*   **Asset Management**: Static files are copied into `/app/static`, while backend code is placed in `/app/backend` [Dockerfile:34-39]().

For a deep dive into the multi-stage build and environment configuration, see **[Docker and Build Process](#7.1)**.

### Build and Execution Flow
```mermaid
graph TD
    subgraph "FrontendBuild [frontend-builder]"
        A["frontend/package.json"] --> B["npm_run_build"]
        B --> C["/app/frontend/dist"]
    end

    subgraph "PythonBuild [PythonRuntime]"
        D["pyproject.toml"] --> E["uv_sync"]
        F["uv.lock"] --> E
        E --> G["/app/.venv"]
    end

    subgraph "RuntimeContainer [DockerContainer]"
        C --> H["/app/static"]
        G --> I["/app/.venv"]
        J["agent/"] --> K["/app/agent"]
        L["backend/"] --> M["/app/backend"]
        
        N["start.sh"] -- "exec" --> O["uvicorn_retired_main:app"]
    end

    O -- "serves" --> H
    O -- "imports" --> K
```
Sources: [Dockerfile:1-59](), [backend/start.sh:1-16]()

## Dependency Management

The project uses `uv` for managing Python dependencies, ensuring deterministic builds via a frozen lockfile [pyproject.toml:1-83](), [uv.lock:1-98]().

*   **Core Runtime**: Includes packages such as `fastapi`, `litellm`, and `huggingface-hub` [pyproject.toml:7-32]().
*   **Environment**: The `PYTHONPATH` is explicitly set to `/app` to ensure internal modules are discoverable [Dockerfile:51]().
*   **Locking**: The `uv.lock` file tracks exact versions and hashes for all transitive dependencies [uv.lock:1-98]().

Sources: [pyproject.toml:1-83](), [uv.lock:1-98]()

## Service Orchestration

The application entrypoint is managed by `backend/start.sh`, which launches `retired_main.py` for the hosted environment [backend/start.sh:1-16](), [backend/retired_main.py:1-42]().

*   **Port Binding**: The application listens on port `7860` [Dockerfile:55]().
*   **Graceful Failover**: In Hugging Face Spaces Dev Mode, multiple instances may be spawned simultaneously. The `start.sh` script catches port conflict errors from `uvicorn` and exits gracefully with code 0 [backend/start.sh:1-16]().

Sources: [backend/start.sh:1-16](), [backend/retired_main.py:1-42]()

## Session Persistence and Logging

To ensure that agent interactions are preserved, `ml-intern` implements structured logging and session persistence [Dockerfile:42-43]().

*   **Local Buffering**: Sessions are initially saved as JSON files in `/app/session_logs` [Dockerfile:42-43]().
*   **Asynchronous Upload**: Background workers handle data persistence without blocking the main event loop.

For details on the trajectory schema and the detached upload pattern, see **[Session Persistence and Trajectory Logging](#7.2)**.

### Trajectory Data Flow
```mermaid
graph LR
    subgraph "MemorySpace [AgentRuntime]"
        A["AgentSession"] -- "JSONDump" --> B["session_json"]
    end

    subgraph "LocalDisk [FileSystem]"
        B["/app/session_logs"]
    end

    subgraph "BackgroundWorker [Subprocess]"
        B -- "read" --> C["session_uploader.py"]
        C -- "transform" --> D["JSONLFormat"]
    end

    subgraph "CloudStorage [HuggingFaceHub]"
        D -- "HfApi.upload_file" --> E["DatasetRepository"]
    end
```
Sources: [Dockerfile:42-43](), [pyproject.toml:9-16]()

## Messaging and Notifications

The system includes a `NotificationGateway` to provide out-of-band alerts for critical agent events, such as when a tool requires manual approval or when an error occurs. 

For details on the Slack integration and notification triggers, see **[Messaging Gateway and Notifications](#7.3)**.

Sources: [.github/workflows/ci.yml:1-64]()

## Testing Infrastructure

Reliability is maintained through a CI pipeline that executes unit and integration tests on every pull request [.github/workflows/ci.yml:1-64]().

*   **CI Workflow**: Uses GitHub Actions with `astral-sh/setup-uv` to ensure consistency with production environments [.github/workflows/ci.yml:22-26]().
*   **Quality Gates**: Includes `ruff` for linting and `pytest` for functional verification [.github/workflows/ci.yml:36-40]().

For an overview of test organization and patterns, see **[Testing Infrastructure](#7.4)**.

Sources: [.github/workflows/ci.yml:1-64](), [.github/workflows/claude-review.yml:1-79]()

---

# Page: Docker and Build Process

# Docker and Build Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/assets/ml-intern-retirement.jpg](.github/assets/ml-intern-retirement.jpg)
- [Dockerfile](Dockerfile)
- [backend/retired_main.py](backend/retired_main.py)
- [backend/start.sh](backend/start.sh)
- [frontend/package.json](frontend/package.json)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



The `ml-intern` application uses a multi-stage `Dockerfile` to package both the React frontend and the Python backend for deployment on Hugging Face Spaces [Dockerfile:1-59](). The build process separates asset compilation from runtime execution to minimize image footprint and ensure reproducibility via `uv` dependency locking.

## Multi-Stage Build Pipeline

The build workflow is partitioned into a Node.js frontend compilation stage and a Python 3.12 production execution stage [Dockerfile:1-59]().

### Stage 1: Frontend Builder (`frontend-builder`)
The initial stage utilizes `node:20-alpine` to compile the TypeScript/React web interface [Dockerfile:2-7]().

*   **Working Directory**: Sets the workspace context to `/app/frontend` [Dockerfile:3-3]().
*   **Layer Caching**: Copies `frontend/package.json` and `frontend/package-lock.json` independently before invoking `npm install` to optimize Docker layer caching [Dockerfile:4-5]().
*   **Compilation**: Executes `npm run build` [Dockerfile:7-7](), which runs TypeScript compilation and Vite bundling (`tsc -b && vite build`) [frontend/package.json:8-8]().
*   **Artifacts**: Produces static distribution files under `/app/frontend/dist`, which are later copied into the production image [Dockerfile:39-39]().

### Stage 2: Production Runtime (`python:3.12-slim`)
The final image establishes the runtime environment using `python:3.12-slim` [Dockerfile:10-10]().

*   **Package Manager**: Installs the `uv` binary directly from the official distribution image (`ghcr.io/astral-sh/uv:latest`) into `/bin/` [Dockerfile:13-13]().
*   **System Binaries**: Installs `git` and `curl` via `apt-get` to support agent repository operations and HTTP interactions [Dockerfile:21-24]().
*   **Dependency Synchronization**: Copies `pyproject.toml` and `uv.lock` [Dockerfile:27-27]() and executes `uv sync --no-dev --frozen` to populate `/app/.venv` [Dockerfile:31-31](). The `--frozen` flag guarantees exact version matching against `uv.lock` [Dockerfile:30-31]().

**Build and Execution Flow**
```mermaid
graph TD
    subgraph "Stage 1: frontend-builder"
        A["frontend/package.json"] -->| "npm install" | B[NodeModules]
        B -->| "npm run build" | C["/app/frontend/dist"]
    end

    subgraph "Stage 2: Python 3.12 Production"
        D["pyproject.toml / uv.lock"] -->| "uv sync --frozen" | E["/app/.venv"]
        C -->| "COPY --from" | F["/app/static"]
        G["agent/"] --> H["/app/agent"]
        I["backend/"] --> J["/app/backend"]
    end

    subgraph "Runtime Process"
    K["backend/start.sh"] -->| "uvicorn" | L["retired_main:app"]
    L --> M["Port 7860"]
    end

    E -.-> L
    J -.-> K
```
Sources: [Dockerfile:1-59](), [backend/start.sh:1-16](), [pyproject.toml:1-83](), [frontend/package.json:1-40]()

## Environment Configuration and HF Spaces Constraints

The container environment is structured to comply with Hugging Face Spaces security and execution requirements.

*   **Non-Root User**: Creates a user named `user` with UID `1000` (`useradd -m -u 1000 user`) and assigns ownership of `/app` and `/app/session_logs` [Dockerfile:15-43](). This is mandatory for execution contexts within Hugging Face Spaces.
*   **Pathing Variables**: 
    *   `PYTHONPATH=/app` enables package resolution for `agent/` and `configs/` [Dockerfile:51-51]().
    *   `PATH="/app/.venv/bin:$PATH"` places the `uv`-managed virtual environment binaries at the head of the system path [Dockerfile:52-52]().
*   **Runtime Flags**: Sets `PYTHONUNBUFFERED=1` to disable standard output buffering, ensuring logs flush immediately to container observers [Dockerfile:50-50]().
*   **Network Exposure**: Exposes TCP port `7860` [Dockerfile:55-55]().

Sources: [Dockerfile:15-55]()

## Dependency Specification

Python dependencies are declared in `pyproject.toml` and pinned in `uv.lock` [pyproject.toml:8-32](), [uv.lock:1-7](). The build excludes development dependencies (`ruff`, `pytest`) by passing `--no-dev` to `uv sync` [Dockerfile:31-31](), [pyproject.toml:45-48]().

| Group | Purpose | Key Packages |
| :--- | :--- | :--- |
| **Core** | Data serialization and utilities | `datasets`, `pydantic`, `python-dotenv` [pyproject.toml:9-12]() |
| **Agent Runtime** | LLM integration, tool routing, terminal UI | `litellm`, `huggingface-hub`, `fastmcp`, `rich` [pyproject.toml:14-20]() |
| **Web Backend** | API hosting and async execution | `fastapi`, `uvicorn`, `httpx`, `websockets`, `apscheduler` [pyproject.toml:25-29]() |

Sources: [pyproject.toml:8-32](), [Dockerfile:31-31](), [uv.lock:1-7]()

## Backend Launch Sequence and Lifecycle Management

The container sets its working directory to `/app/backend` [Dockerfile:58-58]() and invokes `bash start.sh` as its entrypoint [Dockerfile:59-59]().

### Port Conflict Handling in Dev Mode
Hugging Face Spaces "Dev Mode" can spawn multiple container instances simultaneously during restarts. The `backend/start.sh` script manages port contention on port `7860` [backend/start.sh:1-16](). It launches `uvicorn retired_main:app` and evaluates its exit status [backend/start.sh:9-10](). If a port-in-use error occurs, the script exits gracefully with status code `0`, preventing the platform from marking the deployment as failed [backend/start.sh:12-16]().

**Startup and Launch Sequence**
```mermaid
sequenceDiagram
    participant Docker as "Docker CMD [backend/start.sh]"
    participant Script as "backend/start.sh"
    participant Uvicorn as "uvicorn"
    participant App as "backend/retired_main.py"
    participant Port as "TCP Port 7860"

    Docker->>Script: Execute start.sh
    Script->>Uvicorn: Run uvicorn retired_main:app --host 0.0.0.0 --port 7860
    Uvicorn->>App: Load FastAPI instance
    App->>Port: Bind TCP Port 7860
    alt Port Available
        Port-->>Uvicorn: Success
        Note over Uvicorn,Port: Service Active
    else Port Conflict (Dev Mode)
        Port-->>Uvicorn: Address Already in Use
        Uvicorn-->>Script: Exit Code non-zero
        Script->>Script: Check EXIT_CODE -ne 0
        Script-->>Docker: exit 0 (Graceful Shutdown)
    end
```
Sources: [backend/start.sh:1-16](), [backend/retired_main.py:1-42](), [Dockerfile:58-59]()

## Static File Serving

Because the hosted web application is archived/retired, the backend entrypoint points to `backend/retired_main.py` rather than the active development router [backend/start.sh:9-9](). 

*   **Health Endpoint**: Exposes a lightweight `/api` status route returning a retirement notice and redirect link to HuggingChat (`https://huggingface.co/chat/`) [backend/retired_main.py:22-29]().
*   **Static Asset Mount**: Mounts the compiled frontend assets from `/app/static` onto the root route (`/`) using `FastAPI.staticfiles.StaticFiles` with `html=True` [backend/retired_main.py:34-37]().

Sources: [backend/retired_main.py:1-42](), [Dockerfile:39-39]()

---

# Page: Session Persistence and Trajectory Logging

# Session Persistence and Trajectory Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/core/session_persistence.py](agent/core/session_persistence.py)
- [agent/core/session_resume.py](agent/core/session_resume.py)
- [agent/core/session_uploader.py](agent/core/session_uploader.py)
- [agent/core/usage_metrics.py](agent/core/usage_metrics.py)
- [backend/main.py](backend/main.py)
- [scripts/build_sft.py](scripts/build_sft.py)
- [tests/unit/test_build_sft.py](tests/unit/test_build_sft.py)
- [tests/unit/test_personal_trace_repo.py](tests/unit/test_personal_trace_repo.py)
- [tests/unit/test_session_resume.py](tests/unit/test_session_resume.py)
- [tests/unit/test_session_uploader.py](tests/unit/test_session_uploader.py)

</details>



The `ml-intern` agent implements a robust three-stage pipeline for capturing and persisting agent trajectories. This system ensures that every interaction, tool call, and internal event is recorded for debugging, evaluation, and dataset generation without impacting the latency of the live agent loop.

## Overview of the Persistence Pipeline

The persistence logic follows a hierarchical flow designed for reliability and non-blocking performance:

1.  **In-Memory Buffer**: Events and messages are collected in real-time within the `Session` object `[agent/core/session.py:172-174]().`
2.  **Local JSON Backup**: Data is periodically flushed to the local filesystem as JSON files in the `session_logs/` directory `[agent/core/session.py:30]().`
3.  **HF Dataset Upload**: A detached subprocess handles the network-intensive task of uploading these logs to Hugging Face Dataset repositories `[agent/core/session_uploader.py:1-6]().`

### Data Flow Architecture

The following diagram illustrates how data moves from the active `Session` to the remote Hugging Face repository, including the involvement of the `SessionManager` in the web backend.

"Trajectory Data Flow"
```mermaid
graph TD
    subgraph "Main Process (Agent & Backend)"
        [AgentSession] -- "send_event()" --> [logged_events]
        [SessionManager] -- "refresh_session_usage_metrics()" --> [AgentSession]
        [AgentSession] -- "save_and_upload_detached()" --> [Local_JSON_File]
        [Local_JSON_File] -- "subprocess.Popen" --> [session_uploader.py]
    end

    subgraph "Detached Subprocess"
        [session_uploader.py] -- "to_claude_code_jsonl()" --> [Claude_Code_Format]
        [session_uploader.py] -- "upload_file()" --> [HF_Hub_API]
    end

    subgraph "Hugging Face Infrastructure"
        [HF_Hub_API] -- "commit" --> [ml-intern-sessions_Dataset]
    end

    [AgentSession] -- "uses" --> [Config]
    [Config] -- "provides" --> [session_dataset_repo]
```
Sources: `agent/core/session.py:144-147`(), `agent/core/session.py:171-180`(), `agent/core/session_uploader.py:140-160`(), `backend/main.py:31-42`()

---

## Session Trajectory Management

The `Session` class in `agent/core/session.py` is the primary orchestrator for trajectory data. It maintains the state of the conversation and the history of system events.

### Key Data Structures
*   **`logged_events`**: A list of dictionaries containing every event recorded during the session. Each entry includes a timestamp, event type, and associated data payload `[agent/core/session.py:172]().`
*   **`turn_count`**: An integer incremented after every user interaction to track session progress `[agent/core/session.py:174]().`
*   **`_local_save_path`**: A stable local path used so that heartbeat saves overwrite a single file instead of creating duplicates `[agent/core/session.py:179]().`

### Auto-Save and Persistence Store
Persistence is governed by the `Config` object and the optional `persistence_store` (typically a `MongoSessionStore` in hosted environments).
*   **Auto-Save Interval**: The agent triggers saves based on the `auto_save_interval` configuration `[tests/unit/test_personal_trace_repo.py:19]().`
*   **`MongoSessionStore`**: Implements durable storage for the web backend, saving snapshots to collections like `sessions`, `session_messages`, and `session_events` `[agent/core/session_persistence.py:142-156]().` It handles BSON size limits by replacing overly large messages with markers `[agent/core/session_persistence.py:39-57]().`

### Session Resumption
The `agent/core/session_resume.py` module allows reloading previous logs:
*   **`list_session_logs`**: Scans the `session_logs/` directory and returns metadata for available traces, newest first `[agent/core/session_resume.py:69-107]().`
*   **Forking Logic**: If a user attempts to resume a session belonging to another `user_id`, the agent "forks" the session—assigning a new `session_id` to ensure the original log is not overwritten `[agent/core/session_resume.py:186-195]().`

Sources: `agent/core/session.py:128-180`(), `agent/core/session_persistence.py:105-162`(), `agent/core/session_resume.py:1-218`(), `backend/main.py:31-44`()

---

## The Detached Upload Pattern

To prevent network latency or Hugging Face Hub downtime from freezing the agent loop, uploads are handled by `agent/core/session_uploader.py`. This script is invoked as a detached subprocess using `subprocess.Popen`.

### `session_uploader.py` Implementation
The uploader script is a standalone entry point that supports two primary formats: `row` (for org telemetry) and `claude_code` (for the HF Agent Trace Viewer) `[agent/core/session_uploader.py:7-16]().`

*   **Token Resolution**: It uses a fallback chain for tokens, prioritizing `HF_SESSION_UPLOAD_TOKEN` for organizational datasets and a personal token (`_ML_INTERN_PERSONAL_TOKEN`) for user-specific datasets `[agent/core/session_uploader.py:39-70]().`
*   **Data Redaction**: Before upload, the script performs best-effort scrubbing of HF tokens and API keys using `agent.core.redact.scrub` `[agent/core/session_uploader.py:73-89]().`
*   **Claude Code Format**: The `to_claude_code_jsonl` function converts internal trajectories into the schema required by the HF Agent Trace Viewer, including deterministic UUID generation for message nodes using SHA1 hashes of the session ID, role, and index `[agent/core/session_uploader.py:92-140]().`

### Code Entity Association

"Persistence Code Entities"
```mermaid
classDiagram
    class Session {
        +list logged_events
        +int turn_count
        +save_and_upload_detached()
    }
    class MongoSessionStore {
        +upsert_session()
        +save_snapshot()
        +append_event()
    }
    class SessionUploader {
        +to_claude_code_jsonl()
        +_resolve_token()
        +_scrub()
        +_msg_uuid()
    }
    class UsageMetrics {
        +summarize_usage_events()
        +normalize_hf_billing_snapshot()
    }
    
    Session --> MongoSessionStore : persistence_store
    Session ..> SessionUploader : spawns via subprocess
    SessionUploader ..> UsageMetrics : summarizes data
```
Sources: `agent/core/session.py:97-180`(), `agent/core/session_persistence.py:105-162`(), `agent/core/session_uploader.py:1-159`(), `agent/core/usage_metrics.py:1-24`()

---

## Trajectory Data Schema

Trajectories are stored as JSONL objects. The schema varies depending on whether it is the internal analytics format or the trace viewer format.

### Common Trajectory Fields
| Field | Type | Description |
| :--- | :--- | :--- |
| `session_id` | String | Unique UUID for the session `[agent/core/session.py:145]()` |
| `session_start_time` | ISO8601 | Timestamp when the session was initialized `[agent/core/session.py:173]()` |
| `model_name` | String | The LLM used (e.g., `anthropic/claude-3-5-sonnet`) `[tests/unit/test_session_resume.py:34]()` |
| `messages` | List[Dict] | Conversation history including tool calls and results `[tests/unit/test_session_resume.py:35]()` |
| `events` | List[Dict] | Serialized list of all telemetry events (LLM calls, tool usage, cost) `[tests/unit/test_session_resume.py:40]()` |

### Analytics Schema (`row`)
The `row` format includes pre-computed usage scalars for easier querying:
*   **`usage_metrics`**: A JSON string containing aggregated counts and costs (LLM calls, tokens, HF job counts) `[agent/core/session_uploader.py:29-32]().`
*   **`usage_total_usd`**: Flat field for the total estimated cost of the session `[agent/core/usage_metrics.py:13-24]().`

### Trace Viewer Schema (`claude_code`)
When uploaded for the HF Agent Trace Viewer, events are flattened into a sequence of nodes:
*   **`type`**: "user" or "assistant" `[agent/core/session_uploader.py:178-193]().`
*   **`uuid`**: Deterministic ID based on session and message index `[agent/core/session_uploader.py:180]().`
*   **`parentUuid`**: Links to the previous message in the chain `[agent/core/session_uploader.py:186]().`

Sources: `agent/core/session.py:145-180`(), `agent/core/session_uploader.py:140-220`(), `agent/core/usage_metrics.py:13-24`(), `tests/unit/test_session_resume.py:29-44`()

---

# Page: Messaging Gateway and Notifications

# Messaging Gateway and Notifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/messaging/base.py](agent/messaging/base.py)
- [agent/messaging/gateway.py](agent/messaging/gateway.py)
- [agent/messaging/models.py](agent/messaging/models.py)
- [agent/messaging/slack.py](agent/messaging/slack.py)
- [tests/unit/test_config.py](tests/unit/test_config.py)
- [tests/unit/test_messaging.py](tests/unit/test_messaging.py)

</details>



The `NotificationGateway` is an asynchronous subsystem designed to deliver out-of-band alerts and status updates from the agent to external collaboration platforms, primarily Slack. It supports both manual triggers via agent tools and automatic triggers linked to critical lifecycle events such as tool approvals, execution errors, or turn completions.

Sources: [agent/messaging/gateway.py:24-32](), [agent/messaging/models.py:6-7]()

## Architecture and Data Flow

The messaging system uses a producer-consumer architecture. Notifications are encapsulated as `NotificationRequest` instances and pushed into an `asyncio.Queue`. A dedicated background worker task processes items from this queue asynchronously, invoking the appropriate notification provider with built-in retry logic and exponential backoff.

### Notification Delivery Pipeline

This diagram maps high-level event generation to the specific classes and methods handling delivery within `agent/messaging/gateway.py` and `agent/messaging/slack.py`.

```mermaid
graph TD
    subgraph "Event Sources"
        A["AgentLifecycleEvent"] -- "auto_event_types" --> B["NotificationGateway.enqueue"]
        C["notify_handler"] -- "manual trigger" --> B
    end

    subgraph "Gateway Subsystem [agent/messaging/gateway.py]"
        B --> D["asyncio.Queue"]
        D --> E["NotificationGateway._worker"]
        E --> F["NotificationGateway._send_with_retries"]
        F --> G["SlackProvider.send"]
    end

    subgraph "External API"
        G -- "HTTPS POST [chat.postMessage]" --> H["Slack API"]
    end
```
Sources: [agent/messaging/gateway.py:24-32](), [agent/messaging/gateway.py:104-125](), [agent/messaging/slack.py:126-156]()

## Configuration and Models

Messaging behavior is controlled by `MessagingConfig` and provider-specific destination models defined in `agent/messaging/models.py`.

*   **`MessagingConfig`**: The root configuration object holding the global `enabled` flag, a list of `auto_event_types`, and a dictionary of named destinations [agent/messaging/models.py:30-35](). It validates that destination keys adhere strictly to lowercase alphanumeric characters, dots, underscores, and hyphens [agent/messaging/models.py:37-47]().
*   **`SlackDestinationConfig`**: Defines properties for a Slack integration, including the Bot token (`token`), target channel (`channel`), and optional overrides like `username` and `icon_emoji` [agent/messaging/models.py:9-17]().
*   **Permission Flags**:
    *   `allow_agent_tool`: Determines whether the agent can explicitly target this destination via the `notify` tool [agent/messaging/models.py:13](), [agent/messaging/models.py:73-75]().
    *   `allow_auto_events`: Determines whether automatic lifecycle triggers are permitted to route messages here [agent/messaging/models.py:14](), [agent/messaging/models.py:77-79]().

### Environment Variable Integration

When `include_user_defaults=True` is set during configuration loading, the system inspects the environment for default Slack parameters [tests/unit/test_config.py:36-48]():

| Environment Variable | Description | Default Auto-Events |
| :--- | :--- | :--- |
| `SLACK_BOT_TOKEN` | OAuth token for the Slack Bot (`xoxb-` prefix) | `approval_required` |
| `SLACK_CHANNEL_ID` | Default target channel identifier (e.g., `C12345`) | `error` |
| `ML_INTERN_SLACK_NOTIFICATIONS` | Boolean/string flag controlling whether default user settings populate | `turn_complete` |

Sources: [tests/unit/test_config.py:36-61](), [tests/unit/test_config.py:119-123]()

## Implementation Details

### NotificationGateway Lifecycle and Worker

The `NotificationGateway` class manages connection state via an `httpx.AsyncClient` and schedules the asynchronous consumer loop [agent/messaging/gateway.py:24-33]().

*   **`start()`**: Initializes the HTTP client and creates the background worker task named `notification-gateway` [agent/messaging/gateway.py:38-44]().
*   **`enqueue(request)`**: Non-blocking method used by event producers to submit a `NotificationRequest` into the internal queue [agent/messaging/gateway.py:104-108]().
*   **`_send_with_retries()`**: Handles transient failures using a fixed delay tuple `_RETRY_DELAYS = (1, 2, 4)` seconds [agent/messaging/gateway.py:21](), [agent/messaging/gateway.py:126-136](). It catches `RetryableNotificationError` for rate limits (`429`), server errors (`5xx`), and network timeouts, while immediately aborting on permanent `NotificationError` [agent/messaging/gateway.py:141-163]().

Sources: [agent/messaging/gateway.py:24-45](), [agent/messaging/gateway.py:104-169]()

### Slack Provider and Text Formatting

The `SlackProvider` translates generic `NotificationRequest` objects into the JSON payload expected by Slack's `chat.postMessage` endpoint [agent/messaging/slack.py:126-142](). 

Because Slack uses a proprietary subset of Markdown called `mrkdwn`, the helper function `_format_slack_mrkdwn()` performs key conversions:
1.  **Code Protection**: Code blocks (` ``` `) and inline code (`` ` ``) are isolated into placeholder tokens to prevent regex corruption [agent/messaging/slack.py:44-50]().
2.  **Link Translation**: Standard Markdown links `[label](url)` are transformed into Slack link syntax `<url|label>` [agent/messaging/slack.py:51-62]().
3.  **Formatting Mapping**: Converts standard Markdown bold (`**`), italic (`*`), and strikethrough (`~~`) into Slack equivalents (`*`, `_`, `~`) [agent/messaging/slack.py:80-105]().

Sources: [agent/messaging/slack.py:25-110](), [agent/messaging/slack.py:126-156]()

### System Entities Mapping

This diagram illustrates the object-oriented structure linking the base provider interface, concrete implementations, and configuration classes in the codebase.

```mermaid
classDiagram
    class NotificationGateway {
        +config: MessagingConfig
        +start()
        +flush()
        +close()
        +send(request: NotificationRequest)
        +enqueue(request: NotificationRequest)
        -_worker()
        -_send_with_retries()
    }
    class NotificationProvider {
        <<interface>>
        +provider_name: str
        +send(client, destination_name, destination, request)
    }
    class SlackProvider {
        +provider_name: "slack"
        +send()
        -_format_slack_mrkdwn()
    }
    class MessagingConfig {
        +enabled: bool
        +auto_event_types: list
        +destinations: dict
        +can_agent_tool_send(name)
        +can_auto_send(name)
    }
    class NotificationRequest {
        +destination: str
        +message: str
        +severity: Literal
        +metadata: dict
    }

    NotificationGateway --> MessagingConfig : "uses"
    NotificationGateway --> NotificationProvider : "delegates to"
    NotificationProvider <|-- SlackProvider : "implements"
    NotificationGateway ..> NotificationRequest : "processes"
```
Sources: [agent/messaging/gateway.py:24-32](), [agent/messaging/base.py:20-31](), [agent/messaging/models.py:30-35](), [agent/messaging/models.py:87-94]()

## Automatic Event Triggers

The system automatically dispatches notifications for specific lifecycle events defined in `SUPPORTED_AUTO_EVENT_TYPES` [agent/messaging/models.py:6]():

1.  **`approval_required`**: Triggered when a sensitive tool execution pauses and requires human confirmation [agent/messaging/models.py:6](), [tests/unit/test_messaging.py:184-190]().
2.  **`error`**: Triggered upon encountering unhandled exceptions or critical tool failures during the agent loop [agent/messaging/models.py:6]().
3.  **`turn_complete`**: Triggered when the agent finishes an execution turn and awaits the next user instruction [agent/messaging/models.py:6]().

Each automatic notification includes a severity rating (`info`, `success`, `warning`, `error`) and structured metadata such as the `session_id` [agent/messaging/models.py:87-94](), [agent/messaging/slack.py:113-123]().

Sources: [agent/messaging/models.py:6](), [tests/unit/test_messaging.py:184-190](), [agent/messaging/slack.py:113-123]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [agent/core/hf_router_catalog.py](agent/core/hf_router_catalog.py)
- [configs/frontend_agent_config.json](configs/frontend_agent_config.json)
- [tests/integration/test_live_thinking_models.py](tests/integration/test_live_thinking_models.py)
- [tests/unit/test_auto_approval_policy.py](tests/unit/test_auto_approval_policy.py)
- [tests/unit/test_cli_rendering.py](tests/unit/test_cli_rendering.py)
- [tests/unit/test_llm_error_classification.py](tests/unit/test_llm_error_classification.py)
- [tests/unit/test_session_manager_persistence.py](tests/unit/test_session_manager_persistence.py)
- [tests/unit/test_sft_tagger.py](tests/unit/test_sft_tagger.py)

</details>



The `ml-intern` codebase employs a multi-layered testing strategy designed to ensure the reliability of the agentic loop, the security of the sandbox environment, error recovery mechanisms, and the integrity of session persistence. The test suite is divided into unit tests for isolated logic and integration tests for live system verification.

## Test Organization and Patterns

The testing infrastructure is built on `pytest` and utilizes `pytest-asyncio` for handling the asynchronous nature of the agent and backend components.

### Key Test Patterns
*   **Mocking HF API**: Tests frequently use `monkeypatch` to simulate Hugging Face Hub responses, model catalog lookups, or job pricing [tests/unit/test_auto_approval_policy.py:80-84]().
*   **Async Fixtures**: Given the `asyncio` architecture of the `AgentSession` and `SessionManager`, tests utilize async setup/teardown to manage event loops and queues [tests/unit/test_session_manager_persistence.py:183-184]().
*   **Fake Objects and Test Harnesses**: For complex dependencies like session state, the test suite uses `FakeRuntimeSession`, `RestoreStore`, and `SimpleNamespace` to provide necessary attributes and mock persistence behaviors without spawning full agent processes [tests/unit/test_session_manager_persistence.py:31-115]().

### Natural Language to Code Entity Space: Test Entities
The following diagram maps high-level testing concepts to the specific classes and functions used in the test suite.

Title: Testing Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Prompt Cache Test"]
        B["Auth Validation"]
        C["Cost Policy Check"]
        D["Doom Loop Check"]
    end

    subgraph "Code Entity Space"
        A --> A1["with_prompt_caching"]
        A --> A2["with_prompt_cache_params"]
        B --> B1["_sandbox_app"]
        B --> B2["test_live_sandbox_authenticated_agent_communication"]
        C --> C1["_approval_decision"]
        C --> C2["estimate_tool_cost"]
        D --> D1["check_for_doom_loop"]
        D --> D2["extract_recent_tool_signatures"]
    end

    A1["with_prompt_caching (agent/core/prompt_caching.py)"]
    A2["with_prompt_cache_params (agent/core/prompt_caching.py)"]
    B1["_sandbox_app (tests/unit/test_sandbox_api_auth.py)"]
    B2["test_live_sandbox_authenticated_agent_communication (tests/integration/test_live_sandbox_auth.py)"]
    C1["agent_loop._approval_decision (agent/core/agent_loop.py)"]
    C2["agent_loop.estimate_tool_cost (agent/core/agent_loop.py)"]
    D1["check_for_doom_loop (agent/core/doom_loop.py)"]
    D2["extract_recent_tool_signatures (agent/core/doom_loop.py)"]
```
Sources: [agent/core/prompt_caching.py:191-195](), [tests/unit/test_sandbox_api_auth.py:6-20](), [tests/unit/test_auto_approval_policy.py:49-53](), [agent/core/doom_loop.py:152-154]()

## Critical Subsystem Coverage

### Sandbox Authentication and Security
Tests verify that the Sandbox environment (a remote HF Space) correctly enforces authentication. The `_sandbox_app` helper executes the `_SANDBOX_SERVER` code within a test context to validate route protection [tests/unit/test_sandbox_api_auth.py:6-20]().

*   **Public Routes**: `/api/health` is verified to be accessible without tokens [tests/unit/test_sandbox_api_auth.py:23-29]().
*   **Protected Routes**: Commands like `exists` must fail with `401` if no token is provided or if the token is malformed [tests/unit/test_sandbox_api_auth.py:32-50]().
*   **Dual-Token Auth**: The system requires both a standard `Authorization` bearer and a custom `X-Sandbox-Authorization` header for secure communication [tests/unit/test_sandbox_api_auth.py:52-68]().
*   **Security Properties**: The `Sandbox` client ensures that the `api_token` is hidden from the object's `__repr__` to prevent accidental log leaks [tests/unit/test_sandbox_api_auth.py:115-118]().

### Prompt Caching and Model Catalog
The infrastructure includes tests for the `prompt_caching` logic which optimizes LLM calls by marking stable message prefixes [agent/core/prompt_caching.py:191-204]().
*   **Provider Specifics**: Tests verify that Anthropic FAL models receive explicit `cache_control` markers [tests/unit/test_prompt_caching.py:43-55](), while GPT-5.5 models use session-based caching hints [tests/unit/test_prompt_caching.py:201-210]().
*   **Catalog Integration**: The `hf_router_catalog` module is tested for its ability to fetch live model metadata, handle TTL-based caching, and provide fuzzy suggestions for model IDs [agent/core/hf_router_catalog.py:60-78](), [agent/core/hf_router_catalog.py:112-117]().

### Approval Policies and Cost Control
The `_approval_decision` logic is tested against various scenarios to prevent unauthorized spend or high-risk tool execution [tests/unit/test_auto_approval_policy.py:49-53]().

| Test Case | Expected Behavior | Reason |
| :--- | :--- | :--- |
| Non-costed tools (e.g., `hf_repo_files`) | Auto-approve | No financial risk [tests/unit/test_auto_approval_policy.py:48-57]() |
| Scheduled HF Jobs | Always require manual approval | High risk of recurring costs [tests/unit/test_auto_approval_policy.py:64-77]() |
| Job over cost cap | Block auto-approval | Exceeds `auto_approval_cost_cap_usd` [tests/unit/test_auto_approval_policy.py:98-114]() |
| Batch jobs | Block second job | Cumulative `reserved_spend_usd` exceeds cap [tests/unit/test_auto_approval_policy.py:139-162]() |

### LLM Error Classification and Rate-Limit Recovery
The test suite validates error classification and retry behaviors to prevent token-bucket exhaustion or unhandled context overflows [tests/unit/test_llm_error_classification.py:1-13]().
*   **Context Overflow**: Verifies that prompt length errors (such as Kimi or OpenAI context length exceeded exceptions) are correctly intercepted by `_is_context_overflow_error` to trigger compaction [tests/unit/test_llm_error_classification.py:30-42]().
*   **Token-Bucket Rate Limits**: Ensures rate limit responses (`Too many tokens, please wait before trying again.`) use an extended retry schedule (`_LLM_RATE_LIMIT_RETRY_DELAYS`) whose cumulative wait time exceeds typical provider recovery windows [tests/unit/test_llm_error_classification.py:52-60](), [tests/unit/test_llm_error_classification.py:99-104]().
*   **Billing Errors**: Verifies user-plan-specific error messages and billing link injections for `402 Payment Required` errors [tests/unit/test_llm_error_classification.py:106-138]().

### Session Persistence and SFT Tagging
Server-side persistence and trajectory analysis are verified using dedicated regression test suites.
*   **Session Persistence Restore**: `test_session_manager_persistence.py` exercises session restore paths, usage window resets, and billing session ID validations (`new_inference_billing_session_id`) [tests/unit/test_session_manager_persistence.py:1-28](), [tests/unit/test_session_manager_persistence.py:183-200]().
*   **SFT Tagging**: `test_sft_tagger.py` validates that `tag_session()` correctly categorizes trajectories into model families, turn length buckets, cost buckets, tool usage, outcomes (completed, errored, interrupted, doom loop, context exceeded), job metadata, and feedback ratings [tests/unit/test_sft_tagger.py:1-172]().

### Natural Language to Code Entity Space: Error and Tagging Entities
The following diagram bridges high-level reliability checks to their respective validation functions and modules.

Title: Error Classification and Trajectory Tagging Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        E["Context Overflow Test"]
        F["Rate Limit Schedule Test"]
        G["SFT Trajectory Tagging Test"]
        H["Session Persistence Restore Test"]
    end

    subgraph "Code Entity Space"
        E --> E1["_is_context_overflow_error"]
        F --> F1["_is_rate_limit_error"]
        F --> F2["_retry_delay_for"]
        G --> G1["tag_session"]
        H --> H1["RestoreStore.load_session"]
        H --> H2["SessionManager.reset_session_usage_window"]
    end

    E1["_is_context_overflow_error (agent/core/agent_loop.py)"]
    F1["_is_rate_limit_error (agent/core/agent_loop.py)"]
    F2["_retry_delay_for (agent/core/agent_loop.py)"]
    G1["tag_session (agent/sft/tagger.py)"]
    H1["RestoreStore.load_session (tests/unit/test_session_manager_persistence.py)"]
    H2["SessionManager.reset_session_usage_window (session_manager.py)"]
```
Sources: [tests/unit/test_llm_error_classification.py:15-24](), [tests/unit/test_sft_tagger.py:3](), [tests/unit/test_session_manager_persistence.py:103-111](), [tests/unit/test_session_manager_persistence.py:193-196]()

### Doom-Loop Detection
The `doom_loop` module contains logic to detect when the agent is stuck in a repetitive cycle [agent/core/doom_loop.py:1-6]().
*   **Signature Matching**: Tool calls are hashed using `ToolCallSignature` which includes the tool name, normalized arguments, and the result hash [agent/core/doom_loop.py:18-26]().
*   **Pattern Recognition**: Tests verify detection of identical consecutive calls (threshold=3) and repeating sequences (e.g., A→B→A→B) [agent/core/doom_loop.py:104-120](), [agent/core/doom_loop.py:123-149]().

Sources: [tests/unit/test_sandbox_api_auth.py:23-118](), [tests/unit/test_auto_approval_policy.py:48-162](), [tests/unit/test_llm_error_classification.py:1-138](), [tests/unit/test_sft_tagger.py:1-172](), [tests/unit/test_session_manager_persistence.py:1-200](), [agent/core/doom_loop.py:18-149](), [agent/core/prompt_caching.py:191-204]()

## CI/CD Workflow

The project uses GitHub Actions to automate code quality and testing.

### CI Pipeline (`ci.yml`)
The primary CI workflow runs on every pull request and push to the `main` branch.
1.  **Ruff**: Performs linting and formatting checks.
2.  **Tests**: Executes the full test suite via `uv run pytest`.

### AI-Assisted Review (`claude-review.yml`)
A specialized workflow uses `anthropics/claude-code-action` to provide automated PR reviews [.github/workflows/claude-review.yml:67-68]().
*   **Focus**: Correctness, security (auth, injection, SSRF), and agent loop/streaming regressions [.github/workflows/claude-review.yml:44-46]().
*   **Priority Labels**: Findings are tagged `P0` (blocks merge), `P1` (worth fixing), or `P2` (informational) [.github/workflows/claude-review.yml:38-42]().
*   **Context**: The reviewer is provided with `REVIEW.md` which contains supplementary project-specific rules [.github/workflows/claude-review.yml:50-60]().

### Interaction-Based Review (`claude.yml`)
A secondary workflow allows developers to summon Claude via `@claude` mentions in issue comments or PR reviews [.github/workflows/claude.yml:21-25]().

### Data Flow: CI Workflow
Title: CI Execution Pipeline
```mermaid
sequenceDiagram
    participant PR as Pull Request
    participant GHA as GitHub Actions
    participant Claude as Claude Code Action
    participant PY as Pytest / Ruff

    PR->>GHA: Trigger CI Workflow
    GHA->>PY: Run ruff check & pytest
    PY-->>GHA: Results
    GHA->>Claude: Compose Review Prompt
    Claude->>PR: Post Inline Comments (P0/P1/P2)
    GHA-->>PR: Update Check Status
```
Sources: [.github/workflows/claude-review.yml:1-79](), [.github/workflows/claude.yml:1-36]()

## Live Integration Testing
Critical subsystems support opt-in live tests that interact with real external APIs.

### Live Sandbox Testing
`tests/integration/test_live_sandbox_auth.py` creates a real private Hugging Face Space to verify end-to-end connectivity [tests/integration/test_live_sandbox_auth.py:33-49]().
*   **Requirements**: `ML_INTERN_LIVE_SANDBOX_TESTS=1` and `HF_TOKEN` must be set [tests/integration/test_live_sandbox_auth.py:26-31]().
*   **Verification**: Tests authenticated file I/O, bash execution, and session reattachment [tests/integration/test_live_sandbox_auth.py:66-92]().

### Live LLM Testing
`tests/integration/test_live_thinking_models.py` verifies the HF Router path using paid model APIs [tests/integration/test_live_thinking_models.py:1-6]().
*   **Requirements**: `ML_INTERN_LIVE_LLM_TESTS=1` and `HF_TOKEN` [tests/integration/test_live_thinking_models.py:29-30]().
*   **Verification**: Ensures that reasoning metadata (thinking blocks) is handled correctly and not replayed as standard content [tests/integration/test_live_thinking_models.py:76-103]().

Sources: [tests/integration/test_live_sandbox_auth.py:26-92](), [tests/integration/test_live_thinking_models.py:1-103]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/context_manager/manager.py](agent/context_manager/manager.py)
- [agent/core/agent_loop.py](agent/core/agent_loop.py)
- [agent/core/tools.py](agent/core/tools.py)
- [agent/prompts/system_prompt_v3.yaml](agent/prompts/system_prompt_v3.yaml)
- [agent/tools/__init__.py](agent/tools/__init__.py)
- [agent/tools/dataset_tools.py](agent/tools/dataset_tools.py)
- [agent/tools/jobs_tool.py](agent/tools/jobs_tool.py)
- [agent/tools/sandbox_client.py](agent/tools/sandbox_client.py)
- [agent/tools/sandbox_tool.py](agent/tools/sandbox_tool.py)
- [backend/session_manager.py](backend/session_manager.py)
- [scripts/sweep_orphan_sandboxes.py](scripts/sweep_orphan_sandboxes.py)
- [tests/unit/test_sandbox_auto_start.py](tests/unit/test_sandbox_auto_start.py)
- [tests/unit/test_sandbox_private_spaces.py](tests/unit/test_sandbox_private_spaces.py)

</details>



This page defines codebase-specific terms, architectural patterns, and domain concepts used within the `ml-intern` project. It serves as a technical reference for engineers to understand implementation details, data flow, and key classes across the agentic system.

## Core Concepts

### Agentic Loop
The primary execution cycle where the LLM acts as an autonomous reasoning engine. It processes user submissions, generates tool calls, observes results, and iterates until completion or a hard limit is reached.
*   **Implementation**: Coordinated by `submission_loop` and dispatched via `process_submission` in `agent/core/agent_loop.py`. The execution engine uses iterative `litellm.acompletion` calls [agent/core/agent_loop.py:16-16]() combined with tool dispatching.
*   **Limits**: Capped by iteration limits to prevent infinite execution loops.
*   **Continuation Guard**: A specialized prompt guard that prevents the agent from returning control prematurely when plan items remain unfinished [agent/core/agent_loop.py:73-106]().

Sources: [agent/core/agent_loop.py:1-16](), [agent/core/agent_loop.py:73-106]()

### ContextManager
A component responsible for maintaining conversation history, enforcing token budget ceilings, managing system prompts via Jinja2/YAML templates, and applying compaction when context limits approach.
*   **Implementation**: Defined by the `ContextManager` class [agent/context_manager/manager.py:126-156]().
*   **Compaction Pipeline**: When history exceeds model token thresholds, `summarize_messages` triggers a summarization pass [agent/context_manager/manager.py:120-144]().
*   **IPv4 Resolution**: Implements a subprocess-based curl mechanism (`_get_hf_username`) to bypass IPv6 timeout hangs ("Happy Eyeballs" problem) during Hugging Face whoami checks [agent/context_manager/manager.py:28-74]().

Sources: [agent/context_manager/manager.py:28-74](), [agent/context_manager/manager.py:120-156]()

### Doom Loop
A failure mode where the agent repeatedly invokes the same tool with identical arguments without making measurable progress.
*   **Detection**: Monitored via `check_for_doom_loop` [agent/core/agent_loop.py:28-28](), which analyzes the sequence of recent tool outputs and injects corrective guidance.

Sources: [agent/core/agent_loop.py:28-28]()

### Sandbox
A remote, ephemeral Linux environment hosted as a private Hugging Face Space, used for executing bash commands, reading/writing code, and running development tasks safely.
*   **Implementation**: Managed via the `Sandbox` client [agent/tools/sandbox_client.py:37-58]() and exposed as agent tools via `sandbox_tool.py` [agent/tools/sandbox_tool.py:1-10]().
*   **Auto-creation**: A `cpu-basic` sandbox is preloaded per session or auto-provisioned, avoiding manual creation overhead for standard tasks [agent/tools/sandbox_tool.py:8-10](), [tests/unit/test_sandbox_auto_start.py:47-51]().
*   **YOLO Renewal**: A background loop (`_sandbox_yolo_renewal_loop`) that periodically checks and reserves budget to keep non-default hardware sandboxes alive [agent/tools/sandbox_tool.py:143-207]().

Sources: [agent/tools/sandbox_client.py:37-58](), [agent/tools/sandbox_tool.py:1-10](), [agent/tools/sandbox_tool.py:143-207](), [tests/unit/test_sandbox_auto_start.py:47-51]()

---

## Tool System Terms

### HF Jobs (`hf_jobs`)
A tool for submitting long-running Python scripts or Docker workloads to Hugging Face cloud compute infrastructure.
*   **Execution Modes**: Supports inline scripts (wrapped via base64 encoding), URLs, or workspace file paths [agent/tools/jobs_tool.py:151-220]().
*   **Hardware Tiers**: Supports CPU tiers (`cpu-basic`, `cpu-upgrade`) and GPU tiers (`t4-small`, `a100-large`, etc.) [agent/tools/jobs_tool.py:37-54]().
*   **UV Integration**: Automatically builds execution commands using `uv run` for fast dependency resolution [agent/tools/jobs_tool.py:151-174]().

Sources: [agent/tools/jobs_tool.py:37-54](), [agent/tools/jobs_tool.py:151-220]()

### Research Sub-Agent
An independent LLM execution context spawned for literature-first workflows to query papers, crawl citation graphs, and extract training recipes.
*   **Implementation**: Triggered via the `research` tool spec in system prompts [agent/prompts/system_prompt_v3.yaml:27-41]().
*   **Tooling**: Utilizes `hf_papers`, `explore_hf_docs`, and GitHub retrieval tools to establish empirical baselines before writing code [agent/prompts/system_prompt_v3.yaml:38-41]().

Sources: [agent/prompts/system_prompt_v3.yaml:27-41]()

### ToolRouter
The central dispatcher that registers built-in tools, OpenAPI specs, and MCP (Model Context Protocol) servers, parsing tool calls from LLM responses and routing them to execution handlers.
*   **Implementation**: Defined by the `ToolRouter` class [agent/core/tools.py:122-128]().
*   **Blocklisting**: Enforces security boundaries by filtering out disallowed tool names via `NOT_ALLOWED_TOOL_NAMES` [agent/core/tools.py:61-61](), [agent/core/tools.py:160-163]().

Sources: [agent/core/tools.py:61-61](), [agent/core/tools.py:122-128](), [agent/core/tools.py:160-163]()

---

## Technical Data Flow Diagrams

### System Entity Mapping: Natural Language to Code
This diagram maps abstract system concepts to their specific implementation classes and files across the codebase.

Title: "System Entity Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"["Natural Language Space"]
        UserRequest[""User Prompt""]
        AgentLogic[""The Brain""]
        Memory[""Conversation History""]
        Tools[""Capabilities""]
    end

    subgraph "CodeEntitySpace"["Code Entity Space"]
        UserRequest --> Submission["Submission (backend/session_manager.py)"]
        AgentLogic --> AgentLoop["submission_loop (agent/core/agent_loop.py)"]
        Memory --> CtxMgr["ContextManager (agent/context_manager/manager.py)"]
        Tools --> TRouter["ToolRouter (agent/core/tools.py)"]
        
        AgentLoop -->|Uses| CtxMgr
        AgentLoop -->|Dispatches| TRouter
        TRouter -->|Executes| JobsTool["hf_jobs_handler (agent/tools/jobs_tool.py)"]
        TRouter -->|Executes| SandboxTool["sandbox_create_handler (agent/tools/sandbox_tool.py)"]
    end
```
Sources: [backend/session_manager.py:58-63](), [agent/core/agent_loop.py:1-16](), [agent/context_manager/manager.py:126-156](), [agent/core/tools.py:122-128](), [agent/tools/jobs_tool.py:1-5](), [agent/tools/sandbox_tool.py:1-10]()

### Web Backend Interaction Flow
This diagram illustrates how user actions travel through the FastAPI backend session manager into the agent loop and stream back via Server-Sent Events.

Title: "Web to Agent Data Flow"
```mermaid
sequenceDiagram
    participant FE as "Frontend (useAgentChat.ts)"
    participant BE as "FastAPI (backend/main.py)"
    participant SM as "SessionManager (backend/session_manager.py)"
    participant AL as "AgentLoop (agent/core/agent_loop.py)"

    FE->>BE: "POST /api/chat/{session_id}"
    BE->>SM: "get_session(session_id)"
    SM->>AL: "submission_queue.put(Submission)"
    AL->>AL: "submission_loop()"
    AL->>AL: "process_submission()"
    AL-->>BE: "EventBroadcaster (Event: assistant_chunk)"
    BE-->>FE: "SSE Stream (text/event-stream)"
```
Sources: [backend/session_manager.py:58-63](), [backend/session_manager.py:68-107](), [agent/core/agent_loop.py:1-16]()

---

## Glossary Table

| Term | Definition | Pointers |
| :--- | :--- | :--- |
| **YOLO Mode** | Configuration where the agent skips manual tool approvals if estimated costs remain within the budget cap. | [agent/core/agent_loop.py:47-56]() |
| **Submission** | Dataclass wrapping operations submitted to the agent's internal asynchronous processing queue. | [backend/session_manager.py:58-63]() |
| **SSE** | Server-Sent Events transport used to stream real-time tokens and tool execution logs to the web UI. | [backend/session_manager.py:68-107]() |
| **EventBroadcaster** | In-memory fan-out component that reads from agent event queues and broadcasts to multiple SSE subscribers. | [backend/session_manager.py:68-107]() |
| **Hardware Flavor** | Pre-defined Hugging Face compute tiers (e.g., `cpu-basic`, `t4-small`, `a100-large`) for jobs and sandboxes. | [agent/tools/jobs_tool.py:37-54](), [agent/tools/sandbox_tool.py:38-38]() |
| **Trackio** | Monitoring and experiment tracking utility seeded into execution environments to provide live telemetry dashboards. | [agent/tools/sandbox_tool.py:34-34]() |
| **Happy Eyeballs** | Networking mitigation implemented via `curl -4` to bypass IPv6 timeout hangs during Hugging Face `whoami` checks. | [agent/context_manager/manager.py:28-34]() |
| **Compaction** | Pipeline that compresses conversation history via summarization when token limits are approached. | [agent/context_manager/manager.py:77-100](), [agent/context_manager/manager.py:120-144]() |
| **Hub Kernel** | Prebuilt community attention kernels (e.g., `flash-attn2`) loaded from the Hub to avoid local C++ compilation. | [agent/prompts/system_prompt_v3.yaml:60-60]() |
| **Usage Threshold** | Cost tracking mechanism that monitors cumulative spend and issues warnings or pauses execution. | [agent/core/agent_loop.py:180-201]() |

Sources: [backend/session_manager.py:58-107](), [agent/core/agent_loop.py:47-56](), [agent/core/agent_loop.py:180-201](), [agent/tools/jobs_tool.py:37-54](), [agent/tools/sandbox_tool.py:34-38](), [agent/context_manager/manager.py:28-144](), [agent/prompts/system_prompt_v3.yaml:60-60]()