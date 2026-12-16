<!-- source: DeepWiki mcp.deepwiki.com · repo mindsdb/mindshub · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/index.html](docs/index.html)
- [docs/use-cases.html](docs/use-cases.html)

</details>



**MindsHub Cowork** is a unified workspace designed to bridge the gap between open-source AI models and practical, multi-step projects. It allows knowledge workers to delegate complex tasks—such as research, analysis, and reporting—to autonomous agents while maintaining complete control over data and model routing.

The platform is built as a **superproject** that orchestrates a desktop/web application, an agentic reasoning engine, a secure data vault, and a unified API server [README.md:35-37]().

### Platform Objectives
*   **Automation**: Execute multi-step workflows involving reading, writing, and scheduling [README.md:54-54]().
*   **Artifact Creation**: Generate shareable internal tools, dashboards, and documents without engineering overhead [README.md:55-56]().
*   **Model Agnostic**: Switch between frontier models (Claude, GPT, Gemini) and open-source models (DeepSeek, Qwen) using a unified Model Router [README.md:60-60]().
*   **Data Security**: Use a secure vault for credentials (Postgres, Gmail, HubSpot, etc.) where agents consume connections without accessing raw keys [README.md:59-59]().

### High-Level System Relationships

The following diagram illustrates how the major architectural components interact to fulfill a user request.

**System Interaction Flow**
```mermaid
graph TD
    subgraph "Frontend Layer"
        ["cowork (Electron/Web)"] -- "REST/SSE" --> ["cowork-server (core_api)"]
    end

    subgraph "Logic Layer"
        ["cowork-server (core_api)"] -- "uv tool call" --> ["Anton/Hermes (core_agent)"]
        ["Anton/Hermes (core_agent)"] -- "Reasoning" --> ["Model Router"]
    end

    subgraph "Data Layer"
        ["cowork-server (core_api)"] -- "SQLite" --> ["cowork.db"]
        ["Anton/Hermes (core_agent)"] -- "Scoped Access" --> ["data-vault"]
    end

    ["Model Router"] -- "API Request" --> ["LLM Providers (Anthropic/OpenAI/etc)"]
    ["data-vault"] -- "Encrypted Auth" --> ["External Services (BigQuery/Notion)"]
```
Sources: [README.md:35-37](), [README.md:59-63](), [README.md:111-112]()

---

### Core Components

The MindsHub platform is composed of four primary submodules, managed via a superproject repository.

| Component | Repository Submodule | Responsibility |
| :--- | :--- | :--- |
| **Frontend** | `frontend` | The Electron desktop app and Vite-based Web SPA [README.md:37](). |
| **API Server** | `backend/core_api` | FastAPI server managing Projects, Conversations, and Artifact persistence [README.md:37](). |
| **Agent Engine** | `backend/core_agent` | Autonomous reasoning harnesses (Anton and Hermes) [README.md:61-61](). |
| **Data Vault** | `backend/data-vault` | Secure credential storage and connector definitions [README.md:59-59](). |

For a deep dive into the domain entities like Projects and Skills, see **[Platform Concepts and Terminology](#1.1)**.
For technical details on how these modules are integrated, see **[Repository Structure and Submodules](#1.2)**.

---

### Logical to Code Entity Mapping

To assist developers in navigating the codebase, the following diagram maps high-level platform concepts to their specific implementations within the repository.

**Code Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        "User Workspace"
        "Agent Reasoning"
        "Data Connections"
        "Persistence"
    end

    subgraph "Code Entity Space"
        "User Workspace" --> ["frontend/ (Electron/TypeScript)"]
        "Agent Reasoning" --> ["mindsdb/anton (core_agent)"]
        "Data Connections" --> ["mindsdb/data-vault"]
        "Persistence" --> ["cowork.db (SQLite)"]
        
        ["mindsdb/anton (core_agent)"] -- "invoked by" --> ["cowork-server (core_api)"]
        ["cowork-server (core_api)"] -- "stores in" --> ["~/.cowork/"]
    end
```
Sources: [README.md:37-37](), [README.md:92-92](), [README.md:111-112]()

### Deployment and Development
The platform supports three primary execution modes:
1.  **Desktop**: A packaged Electron application for macOS and Windows [README.md:44-45]().
2.  **Web**: A hosted or self-deployed SPA (Single Page Application) [README.md:43-43]().
3.  **Local Development**: Running the stack from source using `make dev` or `make dev-web` to allow for real-time code changes across submodules [README.md:84-85]().

For instructions on setting up your local environment, see **[Environment Setup](#3.1)**.
For deployment configurations including Docker and VPC, see **[Deployment](#4)**.

---
**Sources:**
* [README.md:35-65]()
* [README.md:82-93]()
* [README.md:94-118]()

---

