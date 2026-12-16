<!-- source: DeepWiki mcp.deepwiki.com · repo mindsdb/mindshub · page 2 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/index.html](docs/index.html)

</details>



The MindsHub platform is a multi-tier system designed to provide a unified workspace for AI-driven automation. It integrates a cross-platform frontend with a robust FastAPI backend that orchestrates autonomous agents and secure data connections.

The system is composed of four primary submodules, each handling a specific layer of the stack. Communication between these layers is primarily handled via REST APIs and Server-Sent Events (SSE) for real-time streaming of agent outputs.

## System Overview

MindsHub operates as a **superproject** that pins specific versions of its core components [README.md:37-38](). The architecture is split between the client-side interface and a multi-component backend service.

### High-Level Component Interaction

The following diagram illustrates the relationship between the four core submodules and the external environment.

**Diagram: System Component Map**
```mermaid
graph TD
    subgraph "Client Layer"
        FE["Frontend (mindsdb/cowork)"]
    end

    subgraph "Service Layer (core_api)"
        API["cowork-server (FastAPI)"]
        DB[("SQLite (cowork.db)")]
    end

    subgraph "Agentic Layer (core_agent)"
        ANTON["Anton (Agent Harness)"]
    end

    subgraph "Security Layer (data-vault)"
        DV["Data Vault (Connectors)"]
    end

    FE <-->|REST / SSE| API
    API <--> DB
    API -->|uv --with| ANTON
    API <--> DV
    ANTON <-->|Model Router| ExternalLLMs["LLM Providers (Anthropic, OpenAI, etc.)"]
    DV <-->|Encrypted Credentials| ExternalData["Data Sources (Postgres, HubSpot, etc.)"]
```
**Sources:** [README.md:35-38](), [README.md:58-63]()

---

## Core Submodules

The platform's functionality is partitioned into four distinct areas. Each has its own dedicated repository and lifecycle.

### 1. Frontend (Electron / Web SPA)
The user interface is built using TypeScript and Vite. It serves as the primary entry point for users, whether running as a native desktop application via Electron or as a web-based Single Page Application (SPA). It communicates with the `core_api` to manage projects and display real-time agent progress.

For details, see [Frontend (Electron / Web SPA)](#2.1).

### 2. Backend: core_api (cowork-server)
The `cowork-server` is a FastAPI application that manages the platform's state. It handles the resource hierarchy, including Projects, Conversations, and Scratchpads. It persists data to a local SQLite database and acts as the orchestrator for both agents and data connectors.

For details, see [Backend: core_api (cowork-server)](#2.2).

### 3. Backend: core_agent (Anton)
Anton is the default autonomous reasoning and coding agent. It is injected into the `cowork-server` at runtime. The architecture supports interchangeable agent harnesses, allowing users to switch between Anton and alternative engines like Hermes.

For details, see [Backend: core_agent (Anton)](#2.3).

### 4. Backend: data-vault
The data-vault serves as a secure credential store. It allows agents to interact with third-party systems (like BigQuery or Salesforce) using "Connectors." The architecture ensures that agents can consume these connections to perform work without ever seeing the raw API keys or credentials.

For details, see [Backend: data-vault](#2.4).

---

## Technical Mapping: Logic to Code

The following diagrams bridge the gap between high-level concepts and the actual code entities within the repositories.

### Request Lifecycle: From UI to Agent
This diagram tracks how a user message moves through the system entities.

**Diagram: Entity Flow Map**
```mermaid
sequenceDiagram
    participant UI as "Frontend Renderer"
    participant SRV as "cowork-server (FastAPI)"
    participant AGT as "Anton (core_agent)"
    participant DB as "SQLite (cowork.db)"

    UI->>SRV: POST /api/v1/responses
    SRV->>DB: Create ConversationItem
    SRV->>AGT: Trigger anton.run() via Subprocess/RPC
    AGT->>SRV: Stream chunks (SSE)
    SRV->>UI: text/event-stream
    AGT->>DB: Update Scratchpad/Artifacts
```
**Sources:** [README.md:61-63](), [README.md:92-93]()

### Persistence and Configuration
The system maintains state across two primary directories on the host machine.

| Component | Code Entity / Path | Purpose |
| :--- | :--- | :--- |
| **Database** | `~/.cowork/cowork.db` | Stores Projects, Conversations, and Artifact metadata. |
| **Agent State** | `~/.anton/` | Stores provider keys and agent-specific configuration. |
| **Submodules** | `backend/core_api`, `backend/core_agent`, `backend/data-vault`, `frontend` | The source code for each tier. |

**Diagram: Persistence Layer**
```mermaid
graph LR
    subgraph "Host Filesystem"
        DIR_C[".cowork directory"]
        DIR_A[".anton directory"]
    end

    subgraph "Code Entities"
        DB_FILE["cowork.db (SQLite)"]
        KEYS_FILE["provider_keys.json"]
    end

    DIR_C --> DB_FILE
    DIR_A --> KEYS_FILE
```
**Sources:** [README.md:92-93](), [README.md:118]()

---

## Communication Protocols

| Link | Protocol | Description |
| :--- | :--- | :--- |
| **Frontend <-> core_api** | REST (JSON) | Standard CRUD operations for projects and settings. |
| **Frontend <-> core_api** | SSE | Real-time streaming of agent thoughts and tool outputs. |
| **core_api <-> core_agent** | CLI / Python API | `cowork-server` invokes agents using `uv` to manage the environment. |
| **core_api <-> data-vault** | Internal Python API | Secure retrieval of connector specifications and execution of data tasks. |

**Sources:** [README.md:35-37](), [README.md:82-90]()

---

