<!-- source: DeepWiki mcp.deepwiki.com · repo andrewyng/aisuite · page 12 OpenCoworker Platform · fetched 2026-11-19 -->

# OpenCoworker Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/agents-quickstart.md](docs/agents-quickstart.md)
- [docs/chat-completions-quickstart.md](docs/chat-completions-quickstart.md)
- [docs/opencoworker-quickstart.md](docs/opencoworker-quickstart.md)
- [examples/asr_example.ipynb](examples/asr_example.ipynb)
- [platform/coworker/server/app.py](platform/coworker/server/app.py)
- [platform/coworker/server/manager.py](platform/coworker/server/manager.py)
- [platform/surfaces/gui/src/App.tsx](platform/surfaces/gui/src/App.tsx)
- [platform/surfaces/gui/src/api.ts](platform/surfaces/gui/src/api.ts)
- [platform/surfaces/gui/src/components/PlanCard.tsx](platform/surfaces/gui/src/components/PlanCard.tsx)
- [platform/surfaces/gui/src/components/Transcript.tsx](platform/surfaces/gui/src/components/Transcript.tsx)
- [platform/surfaces/gui/src/styles.css](platform/surfaces/gui/src/styles.css)
- [platform/surfaces/gui/src/types.ts](platform/surfaces/gui/src/types.ts)
- [platform/tests/test_server.py](platform/tests/test_server.py)

</details>



OpenCoworker is a desktop AI agent platform built on top of `aisuite`. It provides a high-level agent harness capable of performing research, file manipulation, and automated tasks directly on a user's machine. The platform consists of a Python-based server (the "sidecar") and a cross-platform desktop shell.

## Platform Architecture

The OpenCoworker platform is structured as a multi-tier system that bridges the gap between high-level user intent and low-level system execution. It utilizes a sidecar deployment model where a local FastAPI server manages the agent's lifecycle and state, while a React-based GUI provides the user interface.

### System Components Diagram

The following diagram illustrates the relationship between the desktop shell, the server, and the core `aisuite` components.

```mermaid
graph TD
    subgraph "Desktop Shell (Tauri)"
        GUI["React GUI"]
        Tauri["Tauri v2 Shell"]
    end

    subgraph "Coworker Server (Python Sidecar)"
        App["FastAPI app.py"]
        Manager["SessionManager"]
        Engine["TurnEngine"]
        Store["ConversationStore"]
    end

    subgraph "aisuite Core"
        Client["aisuite.Client"]
        AgentsAPI["Agents API"]
    end

    GUI <-->|"WebSocket / REST"| App
    App --> Manager
    Manager --> Engine
    Engine --> AgentsAPI
    Manager --> Store
    AgentsAPI --> Client
```
Sources: [README.md:31-41](), [platform/coworker/server/app.py:1-6](), [platform/coworker/server/manager.py:68-120]()

## Core Platform Components

The platform's functionality is divided across several specialized modules that handle everything from session persistence to tool authorization.

### Session Management and Persistence
The `SessionManager` is the central orchestrator of the server. It owns the `TurnEngine` instances (one per session), manages `SecretStore` for API keys, and interacts with `ConversationStore` to persist message history and metadata.
*   **Session Lifecycle**: Each session is bound to a workspace and can be pinned or archived via the REST API [platform/coworker/server/app.py:86-95]().
*   **Storage**: Uses `SQLiteMemoryStore` for local memory and `ConversationStore` for session records [platform/coworker/server/manager.py:93-95]().

### TurnEngine and Agent Assembly
The `TurnEngine` manages the execution loop for a single "turn" of interaction. It handles model completion, tool calling, and user approvals.
*   **Permission Modes**: Supports various modes like `INTERACTIVE`, `AUTO`, and `PLAN` to govern how tools are executed [platform/coworker/server/manager.py:75-76]().
*   **Tool Authorization**: Risky actions like shell commands or file writes require explicit user approval [docs/opencoworker-quickstart.md:28-29]().
*   **For details, see [TurnEngine and Agent Assembly](#12.2)**.

### Server API and WebSocket Protocol
The server exposes a FastAPI interface that includes an OpenAI-compatible proxy and a custom WebSocket protocol for real-time agent events.
*   **REST Endpoints**: Manage workspaces, sessions, memory, and MCP servers [platform/coworker/server/app.py:52-177]().
*   **WebSocket Event Loop**: Carries the engine event stream (e.g., `turn_start`, `tool_proposed`, `assistant_delta`) to the GUI [platform/surfaces/gui/src/types.ts:1-17]().
*   **For details, see [Server API and WebSocket Protocol](#12.3)**.

### Connectors and Integrations
OpenCoworker can be extended via the Model Context Protocol (MCP) and third-party connectors.
*   **MCP Integration**: Supports adding stdio or HTTP MCP servers with per-tool approval controls [docs/opencoworker-quickstart.md:39-41]().
*   **Messaging**: Includes a `Gateway` and `SuperAgent` architecture for two-way messaging (e.g., Slack, Telegram) [platform/coworker/server/manager.py:25-37]().
*   **For details, see [Connectors and Integrations](#12.4)**.

### Desktop Shell and Release Pipeline
The user-facing application is built using Tauri v2, which packages the React frontend and the Python sidecar into a native executable.
*   **Cross-Platform**: Provides installers for macOS (Apple Silicon) and Windows (x64) [README.md:12-16]().
*   **Security**: Includes features for macOS notarization and Windows installer generation.
*   **For details, see [Desktop Shell and Release Pipeline](#12.5)**.

## Entity Mapping: Logic to Code

The following diagram maps the logical platform concepts to their specific implementation classes and files within the codebase.

```mermaid
classDiagram
    class "User Interface" {
        App.tsx
        Transcript.tsx
        api.ts
    }
    class "Orchestration" {
        SessionManager
        TurnEngine
    }
    class "Data Persistence" {
        ConversationStore
        SQLiteMemoryStore
        AuditStore
    }
    class "External Connectivity" {
        MCPManager
        Gateway
        ProviderRouter
    }

    App.tsx --> api.ts : "calls REST"
    api.ts --> SessionManager : "via FastAPI"
    SessionManager --> TurnEngine : "creates"
    SessionManager --> ConversationStore : "saves to coworker.db"
    SessionManager --> MCPManager : "manages tools"
    TurnEngine --> ProviderRouter : "routes LLM calls"
```
Sources: [platform/coworker/server/manager.py:68-120](), [platform/surfaces/gui/src/App.tsx:125-155](), [platform/surfaces/gui/src/api.ts:6-13]()

## Summary of Sub-Pages

| Page | Description |
| :--- | :--- |
| **[Platform Overview](#12.1)** | Deep dive into the sidecar architecture and component interaction. |
| **[TurnEngine and Agent Assembly](#12.2)** | Details on the agent execution loop and tool authorization logic. |
| **[Server API and WebSocket Protocol](#12.3)** | Documentation for the FastAPI endpoints and real-time event types. |
| **[Connectors and Integrations](#12.4)** | Guide to MCP servers, Slack/Telegram connectors, and the Gateway. |
| **[Desktop Shell and Release Pipeline](#12.5)** | Details on the Tauri build process and automated release workflows. |

Sources: [README.md:29-46](), [docs/opencoworker-quickstart.md:1-49](), [platform/coworker/server/manager.py:1-60]()

---

