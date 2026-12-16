<!-- source: DeepWiki mcp.deepwiki.com · repo EverMind-AI/EverOS · page 1 EverOS Overview · fetched 2026-11-13 -->

# EverOS Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.md](CITATION.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/index.md](docs/index.md)
- [docs/overview.md](docs/overview.md)
- [docs/use-cases.md](docs/use-cases.md)

</details>



EverOS is an open-source Python framework designed to transform raw conversations, agent trajectories, and files into structured, retrievable, and evolving long-term memory. It is built for lightweight local deployments, catering to individual developers and small teams who require a robust memory layer without the overhead of enterprise-grade database clusters [README.md:38-42]().

The core philosophy of EverOS is centered on user trust and data sovereignty: **AI memory should be human-readable, physically visible, and independent of proprietary database formats.**

### Core Value Proposition

EverOS distinguishes itself through several fundamental architectural pillars:

1.  **Markdown-as-Source-of-truth**: All memory persists as plain `.md` files on the user's local disk [README.md:51-54](). Users can open, edit, or version-control their agent's "brain" using standard tools like Obsidian or Git.
2.  **Lightweight Three-piece Storage**: The system avoids complex dependencies by using a specialized stack: Markdown for truth, SQLite for state and change queues, and LanceDB for high-performance vector and BM25 search [README.md:61-64]().
3.  **EverAlgo Decoupling**: Memory extraction logic is offloaded to `everalgo`, a stateless set of algorithm libraries including `everalgo-user-memory`, `everalgo-agent-memory`, and `everalgo-knowledge` [pyproject.toml:79-83]().
4.  **Self-evolving Memory**: Through the **Reflection** subsystem and **Offline Memory Engine (OME)**, EverOS consolidates episode clusters and refines profiles/skills between sessions [README.md:81-84]().
5.  **Tiered Capability Model**: EverOS supports graceful degradation across three tiers (Tier 1/2/3) based on available provider keys (LLM, Embedding, Rerank) [CHANGELOG.md:14-24]().
6.  **Knowledge Wiki**: A first-class subsystem for editable, source-backed Markdown knowledge pages with taxonomy and hybrid search [README.md:76-79]().

Sources: [README.md:36-85](), [CHANGELOG.md:10-47](), [pyproject.toml:23-93](), [docs/overview.md:28-61]()

---

### System Architecture

EverOS follows a strict Domain-Driven Design (DDD) layered architecture with single-direction dependencies [docs/architecture.md:5-27]().

**Diagram: Layered Responsibility Architecture**
```mermaid
graph TD
    subgraph "Presentation Layer"
        Entrypoints["everos.entrypoints"]
    end

    subgraph "Application Layer"
        Service["everos.service"]
    end

    subgraph "Domain Layer"
        Memory["everos.memory"]
    end

    subgraph "Infrastructure Layer"
        Infra["everos.infra.persistence"]
    end

    subgraph "Cross-Cutting"
        Component["everos.component"]
        Core["everos.core"]
        Config["everos.config"]
    end

    Entrypoints --> Service
    Service --> Memory
    Memory --> Infra
    
    Entrypoints -.-> Component
    Service -.-> Component
    Memory -.-> Component
    Infra -.-> Component
    
    Entrypoints -.-> Core
    Service -.-> Core
    Memory -.-> Core
    Infra -.-> Core
```
Sources: [pyproject.toml:139-139](), [docs/architecture.md:5-27](), [README.md:61-64]()

---

### Key Concepts

#### 1. The Storage Stack
EverOS employs a "three-piece set" to balance human readability with machine performance [docs/architecture.md:63-83]():
*   **Markdown (Truth)**: Stores entries and metadata (frontmatter). If the indexes are lost, they can be fully rebuilt from these files.
*   **SQLite (State)**: Manages the change queue (`md_change_state`), cluster metadata, and background engine state using `aiosqlite` [pyproject.toml:37-37]().
*   **LanceDB (Index)**: Provides vector ANN and BM25 search. Vectors are nullable to support Tier-1 operation [CHANGELOG.md:135-136]().

#### 2. Memory Types (Dual-Track)
Memory is partitioned into two primary tracks to serve both the user and the agent [README.md:66-69]():
*   **User-Track**: Includes `episodes` (daily logs), `profiles` (evolving traits), `atomic_facts`, and `foresights`.
*   **Agent-Track**: Includes `agent_cases` (specific task trajectories) and `agent_skills` (reusable procedural knowledge).

#### 3. Tiered Capability Model
Features degrade gracefully if providers are missing [CHANGELOG.md:135-142]():
*   **Tier 1 (LLM only)**: Keyword search, Markdown writes, and Cascade sync.
*   **Tier 2 (+ Embedding)**: Vector/Hybrid search, Reflection, and Skill extraction.
*   **Tier 3 (+ Rerank)**: Agentic search and Knowledge Base writes.

For more detail, see [Core Concepts and Terminology](#1.2).

Sources: [README.md:61-85](), [CHANGELOG.md:10-47](), [pyproject.toml:23-84](), [docs/architecture.md:63-83]()

---

### Data Flow: From Message to Index

The following diagram bridges natural language inputs to code entities during ingestion. Note the canonical `/api/v2` route [CHANGELOG.md:148-149]().

**Diagram: Natural Language Space to Code Entity Space - Ingestion Pipeline**
```mermaid
sequenceDiagram
    participant U as "User/Agent"
    participant API as "everos.entrypoints.api.app"
    participant S as "everos.service.memorize"
    participant P as "everos.memory.pipeline"
    participant EA as "everalgo"
    participant MD as "everos.infra.persistence.markdown"
    participant C as "everos.memory.cascade"

    U->>API: "POST /api/v2/memory/add"
    API->>S: "Calls memorize.py"
    S->>P: "Triggers extract_pipeline"
    P->>EA: "Calls everalgo extractor"
    EA-->>P: "Returns structured MemCell"
    P->>MD: "MarkdownWriter.write()"
    Note over MD: ".md file saved to disk"
    MD-->>P: "Success"
    P-->>S: "Success"
    S-->>API: "Status: extracted"
    API-->>U: "200 OK"
    
    loop "Cascade Daemon"
        C->>MD: "Watcher detects file event"
        C->>C: "Sync change to LanceDB via Reconciler"
        Note over C: "LanceDB Table updated"
    end
```
Sources: [CHANGELOG.md:148-149](), [docs/architecture.md:85-105](), [pyproject.toml:139-139]()

---

### Storage Layout

EverOS organizes memory using a hierarchical `app_id` and `project_id` scoping model [README.md:71-74]().

**Diagram: Natural Language Space to Code Entity Space - Storage Scoping**
```mermaid
graph TD
    Root["EVEROS_MEMORY__ROOT"] --> App["AppDir (app_id)"]
    App --> Proj["ProjectDir (project_id)"]
    
    Proj --> Users["users/"]
    Proj --> Agents["agents/"]
    Proj --> Knowledge["knowledge/"]
    
    Users --> UserID["user_id/"]
    UserID --> Ep["episodes/ (.md files)"]
    UserID --> Prof["profile.md"]
    
    Agents --> AgentID["agent_id/"]
    AgentID --> Case["cases/ (.md files)"]
    AgentID --> Skill["skills/ (.md files)"]
    
    Root --> Index[".index/"]
    Index --> SQL["sqlite/ (sqlite_manager.py)"]
    Index --> LDB["lancedb/ (lancedb_manager.py)"]
```
Sources: [README.md:71-74](), [docs/architecture.md:190-210](), [pyproject.toml:36-38]()

---

### Explore Further

*   **[Getting Started](#1.1)**: Step-by-step guide for new developers: prerequisites, installation, configuration, and running the server.
*   **[Core Concepts and Terminology](#1.2)**: Detailed explanation of memory types, the three-piece storage stack, the OME subsystem, and the tiered capability model.

---

