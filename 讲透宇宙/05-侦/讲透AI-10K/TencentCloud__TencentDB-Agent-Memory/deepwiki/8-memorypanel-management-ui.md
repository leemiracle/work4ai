<!-- source: DeepWiki mcp.deepwiki.com · repo TencentCloud/TencentDB-Agent-Memory · page 8 MemoryPanel: Management UI · fetched 2026-11-19 -->

# MemoryPanel: Management UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [INSTALL.md](INSTALL.md)

</details>



The **MemoryPanel** (port 8125) serves as the central management console for the TencentDB Agent Memory ecosystem. It provides a web-based interface for administrators and developers to manage multi-tenant entities—**Teams**, **Agents**, and **Tasks**—and orchestrate the four primary asset types: **Chat Memory**, **Skills**, **Wiki**, and **CodeGraph**. [[CONTRIBUTING.md:21-22]]()

The service is structured as a full-stack application comprising a Node.js/TypeScript backend and a React-based frontend. It acts as the "control plane," coordinating requests between the user and the underlying **MemoryCore** and **MemoryKnowledge** services.

### System Context Diagram
The following diagram illustrates how the MemoryPanel bridges the user interface to the core service entities and backend logic.

```mermaid
graph TD
    subgraph "Natural Language Space (UI)"
        User["User / Admin"]
        UI_Team["Team / Agent / Task Management"]
        UI_Workbench["Asset Workbench (Wiki/CodeGraph)"]
    end

    subgraph "Code Entity Space (MemoryPanel)"
        direction TB
        Panel_FE["Panel Frontend (React/TS)"]
        Panel_BE["Panel Backend (Node.js/TS)"]
        
        subgraph "Backend Domain Entities"
            TeamEntity["TeamEntity"]
            AgentEntity["AgentEntity"]
            TaskEntity["TaskEntity"]
            AssetLoadout["AssetLoadout"]
        end

        subgraph "Action Layer"
            MetaActions["meta-actions.ts"]
            SkillActions["skill-actions.ts"]
        end
    end

    subgraph "Downstream Services"
        MC["MemoryCore (Port 8420)"]
        MK["MemoryKnowledge (Port 8424)"]
    end

    User --> Panel_FE
    Panel_FE -- "REST API" --> Panel_BE
    Panel_BE --> MetaActions
    Panel_BE --> SkillActions
    MetaActions --> MC
    SkillActions --> MC
    Panel_BE -- "Knowledge API" --> MK
```
**Sources:** [[CONTRIBUTING.md:21-22]]()

---

## Panel Backend API

The Panel Backend is responsible for metadata management and providing a unified API for the frontend. It follows a ports-and-adapters pattern to interact with different storage backends (SQLite or MongoDB) and downstream memory services.

Key responsibilities include:
*   **Metadata Orchestration**: Managing the lifecycle of `Team`, `Agent`, and `Task` entities which provide the isolation boundaries for all memory assets.
*   **Asset Management**: Implementing high-level actions for Skills (SOPs) and metadata via specialized action modules like `meta-actions.ts` and `skill-actions.ts`.
*   **Service Integration**: Proxying and aggregating data from `MemoryCore` (for Chat Memory and Skills) and `MemoryKnowledge` (for Wiki and CodeGraph).
*   **Authentication**: Handling `user_key` verification (`sk-mem-...`) to control access to assets. The admin `user_key` is generated and persisted during the initial `start-all.sh` run. [[INSTALL.md:43-45]]()

For details on the implementation of the kernel layer and domain entities, see [Panel Backend API](#8.1).

**Sources:** [[INSTALL.md:43-45]]()

---

## Panel Frontend (Web UI)

The Panel Frontend is a React-based single-page application (SPA) that provides the visual interface for the memory system. It is designed to handle complex asset management workflows through a modular "ResourcePage" pattern.

Key features include:
*   **Asset Explorers**: Dedicated pages for browsing and searching L1-L3 Chat Memories, Skills, Wiki documents, and CodeGraph symbols.
*   **The Workbench**: A specialized environment for building and indexing high-order assets like Wiki and CodeGraph.
*   **Agent Loadout**: A UI for binding specific assets to an Agent and adjusting their priority and usage parameters.
*   **Internationalization**: Full support for English and Chinese (i18n).
*   **User Management**: The panel allows `admin` users to create `Teams` and `normal` business users, and add users to `Teams`. This establishes the permission model where `admin` handles organization-level actions, and `normal` users manage assets within their assigned `Teams`. [[INSTALL.md:140-157]]()

For details on the frontend architecture, state management, and page structures, see [Panel Frontend (Web UI)](#8.2).

**Sources:** [[INSTALL.md:140-157]]()

---

## Relationship to Other Services

MemoryPanel functions as the administrative gateway to the rest of the stack. While `MemoryProxy` handles the real-time injection of data into LLM prompts, `MemoryPanel` allows users to inspect and curate that data.

| Service | MemoryPanel's Role |
| :--- | :--- |
| **MemoryCore** | Panel manages the `Agent` and `Task` IDs used by Core to partition L0-L3 memory and Skills. |
| **MemoryKnowledge** | Panel provides the UI for triggering Wiki ingestion and CodeGraph indexing. |
| **MemoryProxy** | Panel configures the `Team` and `Agent` settings that Proxy uses to route requests and bind sessions. |

```mermaid
graph LR
    subgraph "Management Plane"
        MP["MemoryPanel :8125"]
    end

    subgraph "Data Plane"
        MC["MemoryCore :8420"]
        MK["MemoryKnowledge :8424"]
        MX["MemoryProxy :8096"]
    end

    MP -- "Manage Entities/Skills" --> MC
    MP -- "Trigger Indexing" --> MK
    MX -- "Auth/Metadata Lookup" --> MC
    MX -- "Config Sync" --> MP
```
**Sources:** [[INSTALL.md:58-62]](), [[INSTALL.md:158-160]](), [[CONTRIBUTING.md:21-22]]()

---

