# Page: EverOS Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/rules/module-docstring.md](.claude/rules/module-docstring.md)
- [.env.example](.env.example)
- [QUICKSTART.md](QUICKSTART.md)
- [docs/how-memory-works.md](docs/how-memory-works.md)
- [docs/knowledge.md](docs/knowledge.md)
- [docs/reflection.md](docs/reflection.md)
- [src/everos/templates/env.template](src/everos/templates/env.template)
- [tests/unit/test_entrypoints/test_cli/test_init_command.py](tests/unit/test_entrypoints/test_cli/test_init_command.py)

</details>



This guide provides a comprehensive step-by-step onboarding walkthrough for setting up the **EverOS** development and runtime environment. EverOS is a lightweight, high-performance local-first memory library and runtime that prioritizes Markdown as the source of truth, backed by SQLite for state and LanceDB for vector and BM25 indexing [QUICKSTART.md:1-7]() [docs/how-memory-works.md:26-34]().

---

## 1. Prerequisites

Before installing and running EverOS, ensure your system satisfies the following runtime requirements:

*   **Python**: Version `3.12+` is strictly required [QUICKSTART.md:23-23]().
*   **API Keys**: 
    *   **OpenRouter API Key**: Recommended for the primary chat LLM (`[llm]`) and multimodal parsing (`[multimodal]`). A single API key is sufficient to run EverOS in Tier 1 [QUICKSTART.md:3-7]() [src/everos/templates/env.template:23-41]().
    *   **DeepInfra / DashScope API Key**: Optional for Tier 2 (embedding) and Tier 3 (rerank) capabilities [src/everos/templates/env.template:54-74]().
*   **Alternative Endpoints**: Any OpenAI-compatible endpoint (Ollama, vLLM, OpenAI, or Aliyun DashScope) can be plugged in by setting the respective `EVEROS_*` environment variables [src/everos/templates/env.template:23-27]().
*   **System File Descriptors**: EverOS opens multiple LanceDB index segment files concurrently during read/write loops. Ensure your shell file descriptor limit (`ulimit -n`) is set to at least **4096** [QUICKSTART.md:140-143]().

Sources: [QUICKSTART.md:21-25](), [QUICKSTART.md:140-143](), [src/everos/templates/env.template:23-80]()

---

## 2. Installation

EverOS is distributed as a standard Python package. You can install it for production usage or editable developer workflows.

### User Installation via PyPI
```bash
pip install everos
# or: uv pip install everos
```
[QUICKSTART.md:30-33]()

### Developer Installation from Source
```bash
git clone https://github.com/EverMind-AI/EverOS.git
cd EverOS
uv sync          # installs dependencies into .venv
source .venv/bin/activate
```
[QUICKSTART.md:35-42]()

Sources: [QUICKSTART.md:26-45]()

---

## 3. Configuration and Initialization (`everos init`)

EverOS uses a multi-layered configuration strategy. The `everos init` CLI command generates default configuration templates [tests/unit/test_entrypoints/test_cli/test_init_command.py:1-9]().

### Step 1: Initialize the Memory Root
```bash
everos init                        # Defaults to ~/.everos
everos init --root /data/everos    # Or specify a custom root path
```
[QUICKSTART.md:70-83]()

This command creates two configuration files inside the memory root directory [QUICKSTART.md:74-80]():
1.  `everos.toml`: Main settings for `[llm]`, `[embedding]`, `[rerank]`, and `[api]` [QUICKSTART.md:78-78]().
2.  `ome.toml`: Configuration rules for the **Offline Memory Engine** (OME) reflection and clustering strategies [QUICKSTART.md:79-79]().

### Step 2: Configure Providers
Open `<root>/everos.toml` and configure your LLM provider credentials [QUICKSTART.md:85-96]() [src/everos/templates/env.template:7-10]():
```toml
[llm]
model = "openai/gpt-4.1-mini"
api_key = "<OPENROUTER_API_KEY>"
base_url = "https://openrouter.ai/api/v1"
```
[QUICKSTART.md:91-96]()

### Configuration Override Hierarchy
EverOS resolves settings in ascending order of precedence [src/everos/templates/env.template:11-20]():
1.  Shipped defaults: `src/everos/config/default.toml`
2.  User file: `<root>/everos.toml` (located via root resolution)
3.  Process environment variables: `EVEROS_<SECTION>__<KEY>` (e.g., `EVEROS_LLM__API_KEY`)
4.  Programmatic arguments or CLI flags.

Sources: [QUICKSTART.md:68-101](), [tests/unit/test_entrypoints/test_cli/test_init_command.py:36-62](), [src/everos/templates/env.template:1-20]()

---

## 4. Standalone Demo (`everos demo`)

Before setting up API keys, you can test the built-in Textual TUI demo [QUICKSTART.md:47-66]():

```bash
everos demo
```

The interactive demo executes against a simulated backend, demonstrating ingest, extraction, indexing, and recall in real time [QUICKSTART.md:55-58](). For non-interactive environments, you can run a static preview [QUICKSTART.md:62-64]():

```bash
everos demo --plain
```

Sources: [QUICKSTART.md:47-66]()

---

## 5. Starting the Server (`everos server start`)

To start the HTTP REST API server, execute [QUICKSTART.md:104-106]():

```bash
ulimit -n 4096
everos server start
```

By default, the FastAPI backend binds to `127.0.0.1:8000` [src/everos/templates/env.template:96-97]().

### Diagram: CLI Startup to Code Entity Mapping
This diagram connects natural language startup commands to their underlying code structures:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CLI_CMD["everos server start"]
        INIT_CMD["everos init"]
    end

    subgraph "CodeEntitySpace"
        CLI_MAIN["everos.entrypoints.cli.main:app"]
        SERVER_CMD["everos.entrypoints.cli.commands.server:start"]
        FASTAPI_APP["everos.entrypoints.api.app:app"]
        LIFESPAN["everos.entrypoints.api.lifespan:lifespan_factory"]
        CONFIG_LOADER["everos.config.YamlConfigLoader"]
    end

    CLI_CMD -->|invokes| CLI_MAIN
    CLI_MAIN -->|dispatches| SERVER_CMD
    SERVER_CMD -->|boots| FASTAPI_APP
    FASTAPI_APP -->|triggers| LIFESPAN
    INIT_CMD -->|reads template| CONFIG_LOADER
```
Sources: [QUICKSTART.md:102-139](), [tests/unit/test_entrypoints/test_cli/test_init_command.py:36-62]()

---

## 6. Verification (Smoke Test)

### Step 1: Health Check
Verify that the service is running and inspect its capability matrix [QUICKSTART.md:112-113]():

```bash
curl http://127.0.0.1:8000/health
```

Expected response format for a Tier 1 (LLM-only) deployment [QUICKSTART.md:118-135]():
```json
{
  "status": "ok",
  "capabilities": {
    "llm": true,
    "embed": false,
    "rerank": false
  }
}
```

### Step 2: Add Memory via API
EverOS accumulates conversations session-by-session. Send messages to the canonical `/api/v2` endpoint [QUICKSTART.md:145-170]():

```bash
TS=$(($(date +%s)*1000))

curl -X POST http://127.0.0.1:8000/api/v2/memory/add \
  -H 'Content-Type: application/json' \
  -d "{
    \"session_id\": \"demo-001\",
    \"app_id\": \"default\",
    \"project_id\": \"default\",
    \"messages\": [
      {\"sender_id\": \"alice\", \"role\": \"user\", \"timestamp\": $TS, \"content\": \"I love climbing in Yosemite every spring.\"}
    ]
  }"
```
[QUICKSTART.md:152-167]()

### Step 3: Force Flush and Keyword Search
Force extraction of buffered messages and search using the `"keyword"` method (since embedding is not configured in Tier 1) [QUICKSTART.md:172-208]():

```bash
# Force flush
curl -X POST http://127.0.0.1:8000/api/v2/memory/flush \
  -H 'Content-Type: application/json' \
  -d '{"session_id":"demo-001","app_id":"default","project_id":"default"}'

# Search
curl -X POST http://127.0.0.1:8000/api/v2/memory/search \
  -H 'Content-Type: application/json' \
  -d '{
    "user_id": "alice",
    "app_id": "default",
    "project_id": "default",
    "query": "Where do I like to climb?",
    "method": "keyword",
    "top_k": 5
  }'
```
[QUICKSTART.md:189-200]()

### Diagram: HTTP API to Internal Memory Pipeline Mapping
This diagram maps incoming HTTP calls to concrete service and persistence modules:

```mermaid
sequenceDiagram
    participant User as "HTTP Client"
    participant API as "everos.entrypoints.api.app:app"
    participant MEM_SVC as "everos.service.memorize:memorize"
    participant FLUSH_SVC as "everos.service.memorize:flush"
    participant DB as "everos.core.persistence.sqlite:sqlite_manager"
    participant MD as "everos.core.persistence.markdown.writers"

    User->>API: POST /api/v2/memory/add
    API->>MEM_SVC: store message in unprocessed_buffer
    MEM_SVC->>DB: write to SQLite state
    
    User->>API: POST /api/v2/memory/flush
    API->>FLUSH_SVC: trigger extraction pipeline
    FLUSH_SVC->>MD: EpisodeWriter.write() (Markdown truth)
    FLUSH_SVC-->>User: 200 OK (status: extracted)
```
Sources: [QUICKSTART.md:112-212](), [docs/how-memory-works.md:109-132]()

---

## 7. Storage Layout

After completing the smoke test, examine your memory root directory structure [QUICKSTART.md:213-236]():

| Storage Tier | Path / File Structure | Description |
| :--- | :--- | :--- |
| **Configuration** | `everos.toml`, `ome.toml` [QUICKSTART.md:76-80]() | App settings and OME strategy rules |
| **Markdown Truth** | `default_app/default_project/users/alice/episodes/*.md` [QUICKSTART.md:218-225]() | Canonical human/AI memory files |
| **SQLite State** | `.index/sqlite/system.db` [QUICKSTART.md:234-234]() | Transaction logs, buffers, change queues |
| **LanceDB Index** | `.index/lancedb/` [QUICKSTART.md:235-235]() | Derived vector and BM25 index segments |

Sources: [QUICKSTART.md:213-240](), [docs/how-memory-works.md:53-85](), [src/everos/templates/env.template:82-88]()

---

# Page: Core Concepts and Terminology

# Core Concepts and Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/rules/module-docstring.md](.claude/rules/module-docstring.md)
- [QUICKSTART.md](QUICKSTART.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/how-memory-works.md](docs/how-memory-works.md)
- [docs/knowledge.md](docs/knowledge.md)
- [docs/reflection.md](docs/reflection.md)
- [docs/use-cases.md](docs/use-cases.md)

</details>



This page provides a technical deep dive into the fundamental data entities, the three-piece storage stack, the tiered capability model, and the scoping model of EverOS. It bridges the gap between natural language conversation concepts and the specific code entities implemented in the system, emphasizing the "Markdown-as-source-of-truth" philosophy.

## 1. Fundamental Data Entities (Memory Types)

EverOS transforms raw conversation streams into a hierarchy of structured memory objects. These are categorized into **User Memory** (focused on the human participant) and **Agent Memory** (focused on the assistant's own evolution).

### 1.1 MemCell
The `MemCell` is the atomic unit of memory ingestion. It represents a "meaningful segment" of a conversation, identified through LLM-based boundary detection [docs/how-memory-works.md:41-41]().
- **Role**: Acts as a container for raw messages and serves as the source for all downstream extractions. It is a SQLite-only entity used for buffering and does not have a direct Markdown representation [docs/how-memory-works.md:115-115]().

Sources: [docs/how-memory-works.md:41-116]()

### 1.2 Episode
A narrative summary of a specific event or conversation segment, providing higher-level semantic understanding and story continuity.
- **Storage Strategy**: **Daily-log append**. Multiple episodes are appended to a single file named `episode-<YYYY-MM-DD>.md` [docs/how-memory-works.md:61-61]().
- **Path**: `users/<user_id>/episodes/` [docs/how-memory-works.md:60-61]().

Sources: [docs/how-memory-works.md:53-65]()

### 1.3 AtomicFact
Granular, independent facts extracted from conversations. Every fact is a vectorized unit for precise recall.
- **Storage Strategy**: **Daily-log append** (hidden). Stored in `.atomic_facts/atomic_fact-<YYYY-MM-DD>.md` [docs/how-memory-works.md:62-63]().

Sources: [docs/how-memory-works.md:62-63]()

### 1.4 Foresight
Temporal predictions about the potential impact of current events on the user's future life, tasks, and decisions.
- **Storage Strategy**: **Daily-log append** (hidden). Stored in `.foresights/foresight-<YYYY-MM-DD>.md` [docs/how-memory-works.md:64-65]().

Sources: [docs/how-memory-works.md:64-65]()

### 1.5 Agent Memory: Case and Skill
Entities designed for agent self-evolution and task-oriented persistence.
- **AgentCase**: Captures a single problem-solving experience, including task intent and approach. Stored in `.cases/agent_case-<YYYY-MM-DD>.md` [docs/how-memory-works.md:68-69]().
- **AgentSkill**: A distilled, reusable skill derived from multiple cases.
- **Storage Strategy**: **Skill-named dir**. Stored in `skills/skill_<name>/SKILL.md` [docs/how-memory-works.md:70-71]().
- **Implementation Note**: Skill names are sanitized via `sanitize_dirname` to prevent path traversal (CWE-22) [CHANGELOG.md:67-77](). Agent skill extraction uses the `SkillClusterUpdated` event and reads existing skills from Markdown to ensure strong consistency [CHANGELOG.md:26-30]().

Sources: [docs/how-memory-works.md:66-71](), [CHANGELOG.md:26-30](), [CHANGELOG.md:67-77]()

### 1.6 Profile
Long-term structured knowledge about a user (personality, habits, bio).
- **Storage Strategy**: **Single-file rewrite**. The file `user.md` is overwritten whenever the profile evolves [docs/how-memory-works.md:59-59]().

Sources: [docs/how-memory-works.md:59-59]()

### 1.7 Knowledge Base
Handles unstructured document storage (PDF, HTML, DOCX) and extraction of structured topic trees [docs/knowledge.md:3-6]().
- **Hierarchy**: L0 Category / L1 Document / L2 Topic [docs/knowledge.md:29-37]().
- **Storage**: `knowledge/` directory with a three-tier folder structure [docs/knowledge.md:55-71]().

Sources: [docs/knowledge.md:3-71]()

---

## 2. The Three-Piece Storage Stack

EverOS uses a hybrid persistence model where Markdown is the **source of truth**, while SQLite and LanceDB are **derived and rebuildable** indexes [docs/how-memory-works.md:24-33]().

| Layer | Component | Role |
| :--- | :--- | :--- |
| **Markdown** | Plain `.md` + YAML | The only portable, human-editable asset. Holds content and frontmatter [docs/how-memory-works.md:31-31](). |
| **SQLite** | `system.db` | Manages system state, the change queue (`md_change_state`), and the boundary buffer [docs/how-memory-works.md:32-32](). |
| **LanceDB** | `.lance` tables | Provides Vector ANN, BM25 (Tantivy), and scalar filtering for retrieval [docs/how-memory-works.md:33-33](). |

**Key Guarantee**: The system is "Markdown-first". Delete the entire `.index/` directory and **no memory is lost** — it rebuilds from the `.md` tree [docs/how-memory-works.md:35-39](). LanceDB schema v2 supports `vector NULL`, allowing rows to be indexed even when embedding providers are unavailable [CHANGELOG.md:31-37](). Read/write deadlines (throwing `VectorStoreBusyError` on expiry) prevent silent stalls [CHANGELOG.md:12-23]().

Sources: [docs/how-memory-works.md:24-40](), [CHANGELOG.md:10-37]()

---

## 3. Tiered Capability Model

EverOS uses a soft-dependency model where features degrade gracefully based on configured providers [CHANGELOG.md:12-23]().

| Tier | Required Providers | Features Enabled |
| :--- | :--- | :--- |
| **Tier 1** | `[llm]` only | KEYWORD search, memory add/flush, Markdown writes, Cascade sync [README.md:159-160](). |
| **Tier 2** | `+ [embedding]` | VECTOR/HYBRID search, Reflection, Skill extraction, cascade backfill [README.zh-CN.md:160-165](). |
| **Tier 3** | `+ [rerank]` | AGENTIC search, Knowledge Base write/search [docs/knowledge.md:3-6](). |

Missing providers result in capability errors for specific endpoints rather than system-wide failure.

Sources: [CHANGELOG.md:12-37](), [README.md:159-160](), [docs/knowledge.md:3-6]()

---

## 4. Scoping and Path Model

Memory is strictly partitioned by a two-tier hierarchy: **`app_id`** and **`project_id`**.

- **Path Structure**: `~/.everos/<app_id>/<project_id>/...` [docs/how-memory-works.md:47-51]().
- **Default Scope**: The reserved ID `"default"` materializes as `default_app` / `default_project` on disk [docs/how-memory-works.md:49-51]().
- **Isolation**: Different `(app, project)` spaces are physically separated on disk, ensuring data privacy and search isolation [docs/how-memory-works.md:47-51]().

Sources: [docs/how-memory-works.md:41-52]()

---

## 5. Subsystems: Cascade, OME, and Reflection

### 5.1 Cascade Daemon
The **Cascade Daemon** is the background process that keeps the LanceDB index in sync with the Markdown truth [docs/how-memory-works.md:129-134]().
- **Worker**: Polls the `md_change_state` queue using supervised background loops with escalating backoff and SIGTERM budget handling [CHANGELOG.md:16-19]().
- **Maintenance**: Features separate **optimize** (lock-free) and **prune** (write-locked) beats, configurable via `CascadeSettings` [CHANGELOG.md:22-23]().
- **Backfill**: CLI utility (`everos cascade backfill`) to upgrade Tier-1 rows to Tier-2 by generating missing vectors [CHANGELOG.md:25-30]().

Sources: [docs/how-memory-works.md:103-134](), [CHANGELOG.md:10-30]()

### 5.2 Offline Memory Engine (OME)
The **OME** is an isolated background task scheduler for memory evolution [docs/how-memory-works.md:124-127]().
- **Trigger**: `POST /api/v2/ome/trigger` distinguishes `not_dispatched` from `ok` and surfaces dead-lettered runs via the `runs` field [CHANGELOG.md:39-45]().
- **Retries**: Uses exponential backoff with jitter; the `engine_sem` is released during sleep to prevent concurrency slot starvation [CHANGELOG.md:52-66]().

Sources: [docs/how-memory-works.md:124-127](), [CHANGELOG.md:39-66]()

### 5.3 Reflection
A subsystem for offline memory self-improvement [docs/reflection.md:3-9]().
- **Process**: Implements a pipeline to periodically merge and refine episode clusters using a **Select → Merge → Re-extract → Deprecate** workflow [docs/reflection.md:112-132]().

Sources: [docs/reflection.md:3-132]()

---

## 6. Technical Diagrams

### Diagram: Natural Language to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A[""Alice likes coffee""]
        B[""Today we discussed API design""]
        C[""Agent learned to use Python""]
        D[""Alice bio""]
        E[""Project Design Doc.pdf""]
    end

    subgraph "Code_Entity_Space"
        direction TB
        F["atomic_fact"]
        G["episode"]
        H["agent_skill"]
        I["profile"]
        J["knowledge_topic"]
    end

    subgraph "Storage_Strategy"
        S1["Daily-log append"]
        S2["Skill-named dir"]
        S3["Single-file rewrite"]
        S4["Three-tier hierarchy"]
    end

    A --> F
    B --> G
    C --> H
    D --> I
    E --> J

    F --> S1
    G --> S1
    H --> S2
    I --> S3
    J --> S4
```
Sources: [docs/how-memory-works.md:53-72](), [docs/knowledge.md:29-37]()

### Diagram: Storage Stack Data Flow
```mermaid
graph LR
    subgraph "Entry_Point"
        API["POST_api_v2_memory_add"]
    end

    subgraph "Processing_Pipeline"
        EXT["extract_MemCell"]
        BUF["unprocessed_buffer"]
        MM["everalgo-parser"]
    end

    subgraph "Storage_Stack"
        MD["Markdown_Truth"]
        SQL["SQLite_system.db"]
        LDB["LanceDB_Index"]
    end

    subgraph "Sync_Infrastructure"
        CD["Cascade_Daemon"]
        WORKER["CascadeWorker"]
        QUEUE["md_change_state"]
    end

    API --> BUF
    BUF --> MM
    MM --> EXT
    EXT -- "write" --> MD
    MD -- "watch" --> CD
    CD -- "queue" --> QUEUE
    QUEUE -- "poll" --> WORKER
    WORKER -- "sync_60s_deadline" --> LDB
    BUF -- "state" --> SQL
```
Sources: [docs/how-memory-works.md:24-48](), [CHANGELOG.md:10-23](), [docs/multimodal.md:29-48]()

### Diagram: Memory Root Directory Structure
```mermaid
graph TD
    subgraph "Memory_Root_Logic"
        ROOT["memory-root"]
        APP["app_id"]
        PROJ["project_id"]
        IDX[".index"]
    end

    ROOT --> APP
    APP --> PROJ
    ROOT --> IDX

    PROJ --> U["users_user_id"]
    PROJ --> G["agents_agent_id"]
    PROJ --> K["knowledge"]
    
    IDX --> S["sqlite_system.db"]
    IDX --> L["lancedb"]

    U --> EP["episodes_episode-YYYY-MM-DD.md"]
    U --> AF[".atomic_facts"]
    G --> SK["skills_skill_name_SKILL.md"]
    K --> CAT["L0_Category_L1_Doc_index.md"]
```
Sources: [docs/how-memory-works.md:53-85](), [docs/knowledge.md:55-71]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.md](CITATION.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/openapi.json](docs/openapi.json)
- [docs/overview.md](docs/overview.md)
- [pyproject.toml](pyproject.toml)
- [tests/unit/test_entrypoints/test_cli/test_cascade_root_position.py](tests/unit/test_entrypoints/test_cli/test_cascade_root_position.py)
- [uv.lock](uv.lock)

</details>



EverOS is designed around **Domain-Driven Design (DDD)** and **Hexagonal Architecture** principles, enforcing a strict separation between business logic and infrastructure concerns [docs/architecture.md:5-21](). The system is built as a modular framework that supports a "three-piece" storage strategy (Markdown + SQLite + Derived Index) and a single-direction dependency flow [docs/architecture.md:29-83]().

This page provides a high-level overview of the layered architecture. For detailed exploration of each major layer, refer to the child pages:
- [Entrypoints: CLI, HTTP API, and TUI Demo](#2.1) — Presentation layer components.
- [Service Layer: Use Case Orchestration](#2.2) — Application orchestration layer.
- [Component Layer: LLM, Embedding, Rerank, Tokenizer](#2.3) — Cross-cutting injectable providers.
- [Core Layer: Observability, Lifespan, and Persistence Primitives](#2.4) — Runtime base and primitives.

Sources: [docs/architecture.md:5-21](), [docs/overview.md:53-61]()

---

## 1. DDD Layered Architecture Overview

The codebase is organized into four primary functional layers that represent the core domain and its boundaries, alongside cross-cutting helper modules [docs/architecture.md:7-27]().

```
┌──────────────────────────────────────────────────────┐
│  entrypoints/  (Presentation Layer)                   │
│    cli + api + tui                                    │
├──────────────────────────────────────────────────────┤
│  service/      (Application Layer — Use Case)         │
│    memorize / search / get / knowledge                │
├──────────────────────────────────────────────────────┤
│  memory/       (Domain Layer — Business Core)         │
│    models + extract + search + cascade + reflection   │
├──────────────────────────────────────────────────────┤
│  infra/persistence  (Infrastructure Layer)            │
│    markdown + sqlite + derived index (LanceDB/Milvus) │
└──────────────────────────────────────────────────────┘

Cross-cutting layers (accessible across the architecture):
  component/  ← Injectable providers (LLM, Embedding, Rerank)
  core/       ← Runtime base (observability, lifespan, sqlite engine)
  config/     ← Configuration data (Settings schema, default.toml)
```

Sources: [docs/architecture.md:7-27](), [docs/overview.md:53-61]()

---

## 2. Cross-Cutting Layers

In addition to the main vertical layers, EverOS defines cross-cutting packages that supply shared infrastructure capabilities without violating the single-direction dependency rule:

- **`everos.component`**: Contains injectable providers such as LLM clients, embedding providers, rerankers, tokenizers, and usage trackers [docs/architecture.md:24](). It implements a soft-dependency model where missing configurations or API keys report `available=False` rather than crashing during initialization. For details, see [Component Layer: LLM, Embedding, Rerank, Tokenizer](#2.3).
- **`everos.core`**: Supplies the runtime base, including structlog logging, Prometheus metrics, OpenTelemetry tracing spans, lifespan management, and fundamental persistence primitives like the SQLite async engine and locking primitives [docs/architecture.md:25](). For details, see [Core Layer: Observability, Lifespan, and Persistence Primitives](#2.4).
- **`everos.config`**: Houses configuration schemas (`Settings`), environment variable resolution, and default configuration templates (`default.toml`) [docs/architecture.md:26]().

Sources: [docs/architecture.md:23-27]()

---

## 3. Dependency Direction and import-linter

EverOS enforces a strict **single-direction, downward-only** dependency rule. Outer layers may depend on inner layers, but inner layers must never depend on outer presentation or application concerns [docs/architecture.md:29-33]().

### Diagram: Layer Dependency Flow
```mermaid
graph TD
    Entry["everos.entrypoints"] --> Service["everos.service"]
    Service --> Memory["everos.memory"]
    Memory --> Infra["everos.infra"]

    Entry -.-> Component["everos.component"]
    Service -.-> Core["everos.core"]
    Memory -.-> Config["everos.config"]
    Infra -.-> Component
    Memory -.-> Component
```
Sources: [docs/architecture.md:29-61](), [docs/overview.md:56-59]()

| From | To | Allowed? |
|---|---|---|
| `entrypoints` | `service` | ✅ |
| `entrypoints` | `memory` / `infra` | ❌ (must route through `service`) |
| `service` | `memory` | ✅ |
| `memory` | `infra` | ✅ |
| `infra` | `memory` | ❌ |
| `any` | `component / core / config` | ✅ |

This dependency contract is programmatically enforced in CI via `import-linter` configured in `pyproject.toml` [pyproject.toml:161-171](), [docs/architecture.md:46-61]().

Sources: [docs/architecture.md:29-61](), [pyproject.toml:161-171]()

---

## 4. Technical Mapping: Space to Code

The following diagrams map abstract architectural concepts to concrete code symbols and files across the repository structure.

### Diagram: Write Path Code Entity Flow
```mermaid
sequenceDiagram
    participant API as "everos.entrypoints.api.app"
    participant SVC as "everos.service.memorize"
    participant EXT as "everos.memory.extract.pipeline"
    participant MD as "everos.infra.persistence.markdown"
    participant SQL as "everos.infra.persistence.sqlite"

    API->>SVC: "POST /api/v2/memory/add"
    SVC->>EXT: "extract_and_store()"
    EXT->>MD: "MarkdownWriter.write()"
    MD-->>EXT: "fsync success"
    EXT->>SQL: "md_change_state queue"
    EXT-->>SVC: "MemoryResult"
    SVC-->>API: "HTTP 200"
```
Sources: [docs/architecture.md:85-107]()

### Diagram: Storage Three-Piece Set Code Mapping
```mermaid
graph TD
    LogicalTruth["Markdown Truth Source"] -.-> CodeTruth["everos.infra.persistence.markdown"]
    LogicalState["SQLite State Queue"] -.-> CodeState["everos.infra.persistence.sqlite"]
    LogicalIndex["LanceDB Search Index"] -.-> CodeIndex["everos.infra.persistence.lancedb"]

    CodeTruth --> DiskTruth["EVEROS_MEMORY__ROOT/"]
    CodeState --> DiskState[".index/sqlite/system.db"]
    CodeIndex --> DiskIndex[".index/lancedb/"]
```
Sources: [docs/architecture.md:63-83](), [docs/overview.md:39-46]()

---

# Page: Entrypoints: CLI, HTTP API, and TUI Demo

# Entrypoints: CLI, HTTP API, and TUI Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/everos-demo.md](docs/everos-demo.md)
- [src/everos/core/errors.py](src/everos/core/errors.py)
- [src/everos/entrypoints/api/app.py](src/everos/entrypoints/api/app.py)
- [src/everos/entrypoints/api/lifespans/cascade.py](src/everos/entrypoints/api/lifespans/cascade.py)
- [src/everos/entrypoints/cli/commands/demo.py](src/everos/entrypoints/cli/commands/demo.py)
- [src/everos/entrypoints/tui/demo/app.py](src/everos/entrypoints/tui/demo/app.py)
- [src/everos/entrypoints/tui/demo/data.py](src/everos/entrypoints/tui/demo/data.py)
- [src/everos/entrypoints/tui/demo/readme_media.py](src/everos/entrypoints/tui/demo/readme_media.py)
- [src/everos/entrypoints/tui/demo/widgets/sphere.py](src/everos/entrypoints/tui/demo/widgets/sphere.py)
- [src/everos/memory/search/dto.py](src/everos/memory/search/dto.py)
- [tests/unit/test_entrypoints/test_api/test_api_versioning.py](tests/unit/test_entrypoints/test_api/test_api_versioning.py)
- [tests/unit/test_entrypoints/test_cli/test_demo_command.py](tests/unit/test_entrypoints/test_cli/test_demo_command.py)
- [tests/unit/test_entrypoints/test_tui/test_demo_app.py](tests/unit/test_entrypoints/test_tui/test_demo_app.py)
- [tests/unit/test_entrypoints/test_tui/test_demo_data.py](tests/unit/test_entrypoints/test_tui/test_demo_data.py)
- [tests/unit/test_entrypoints/test_tui/test_demo_readme_media.py](tests/unit/test_entrypoints/test_tui/test_demo_readme_media.py)

</details>



The presentation layer of EverOS consists of three primary entrypoints: a Typer-based Command Line Interface (CLI) for administrative and operational tasks [src/everos/entrypoints/cli/main.py:18-23](), a FastAPI-based HTTP API for programmatic integration [src/everos/entrypoints/api/app.py:58-155](), and a Textual-based Terminal User Interface (TUI) demo for interactive memory visualization [src/everos/entrypoints/cli/commands/demo.py:37-70](). 

---

## Typer-based CLI

The administrative surface of EverOS is built using Typer, anchored at the root application `everos.entrypoints.cli.main:app` [src/everos/entrypoints/cli/main.py:18-23](). CLI subcommands execute **in-process**, directly invoking service layer functions and persistence adapters without routing through network sockets.

### Command Structure and Implementation
*   **`init`**: Generates foundational configuration files (`everos.toml` and `ome.toml`) within the memory root [src/everos/entrypoints/cli/main.py:24]().
*   **`server start`**: Boots the Uvicorn ASGI server hosting the FastAPI application [src/everos/entrypoints/cli/main.py:25]().
*   **`cascade`**: Manages the Markdown-to-LanceDB synchronization pipeline with commands including `status`, `sync`, `fix`, `backfill`, and `rebuild` [src/everos/entrypoints/cli/commands/cascade.py:34-37]().
*   **`demo`**: Launches the interactive Textual-based first-memory TUI [src/everos/entrypoints/cli/commands/demo.py:37-70]().

**Diagram: Natural Language to Code Entity Mapping for CLI Operations**
```mermaid
graph TD
    CLI_ROOT["cli_main_app src/everos/entrypoints/cli/main.py"] --> CMD_INIT["init_command src/everos/entrypoints/cli/commands/init.py"]
    CLI_ROOT --> CMD_SERVER["server_start_command src/everos/entrypoints/cli/commands/server.py"]
    CLI_ROOT --> CMD_CASCADE["cascade_command_app src/everos/entrypoints/cli/commands/cascade.py"]
    CLI_ROOT --> CMD_DEMO["demo_command src/everos/entrypoints/cli/commands/demo.py"]

    CMD_SERVER --> UVICORN["uvicorn_run src/everos/entrypoints/api/app.py"]
    CMD_CASCADE --> ORCHESTRATOR["CascadeOrchestrator src/everos/memory/cascade/orchestrator.py"]
    CMD_DEMO --> RUN_TUI["_load_run_demo_tui src/everos/entrypoints/cli/commands/demo.py"]
```
Sources: [src/everos/entrypoints/cli/main.py:18-32](), [src/everos/entrypoints/cli/commands/demo.py:37-70](), [src/everos/entrypoints/cli/commands/cascade.py:34-37]()

---

## FastAPI Application and Dual-Prefix Routing

The HTTP API is constructed via the application factory `create_app` in `src/everos/entrypoints/api/app.py` [src/everos/entrypoints/api/app.py:58-81](). It wires infrastructural middleware, exception handlers, health/metrics probes, and dual-prefix business routers [src/everos/entrypoints/api/app.py:109-153]().

### Dual-Prefix Routing and Versioning
EverOS implements a dual-prefix mounting strategy to support seamless API evolution [src/everos/entrypoints/api/app.py:130-153]():
*   **`/api/v2`**: The **canonical prefix**, aligned with the cloud platform API schema [src/everos/entrypoints/api/app.py:147-152]().
*   **`/api/v1`**: A **legacy compatibility alias** that resolves to the exact same route handlers as `/api/v2` [src/everos/entrypoints/api/app.py:138-145]().

Infrastructure endpoints such as `/health` and `/metrics` are unversioned and intentionally excluded from prefix duplication [tests/unit/test_entrypoints/test_api/test_api_versioning.py:60-68]().

### Middleware Stack and Lifespan Wiring
Middlewares are registered in reverse order of execution (inner to outer) [src/everos/entrypoints/api/app.py:113-125]():
1.  **`RequestIdMiddleware`**: Injects a unique 32-character hex correlation ID into request logging contexts and response headers [src/everos/entrypoints/api/app.py:125]().
2.  **`ProfileMiddleware`**: Tracks profiling metrics [src/everos/entrypoints/api/app.py:122]().
3.  **`PrometheusMiddleware`**: Collects runtime Prometheus metrics [src/everos/entrypoints/api/app.py:120-121]().
4.  **`CORSMiddleware`**: Manages Cross-Origin Resource Sharing based on configurable origin rules [src/everos/entrypoints/api/app.py:114-120]().

Interactive OpenAPI documentation (`/docs`, `/redoc`, and `/openapi.json`) is dynamically enabled when `ENV` is set to `DEV` via `_docs_enabled()` [src/everos/entrypoints/api/app.py:54-56](), [src/everos/entrypoints/api/app.py:104-106]().

**Diagram: Natural Language to Code Entity Mapping for FastAPI Architecture**
```mermaid
graph TD
    APP_FACTORY["create_app src/everos/entrypoints/api/app.py"] --> MW_REQ["RequestIdMiddleware src/everos/core/middleware/request_id.py"]
    APP_FACTORY --> MW_PROM["PrometheusMiddleware src/everos/core/middleware/prometheus.py"]
    APP_FACTORY --> EX_HANDLERS["register_handlers src/everos/entrypoints/api/exception_handlers.py"]
    APP_FACTORY --> LIFESPAN["build_lifespan src/everos/core/lifespan/factory.py"]
    
    APP_FACTORY --> ROUTER_V1["memorize_router_v1 api_v1_memory_add"]
    APP_FACTORY --> ROUTER_V2["memorize_router_v2 api_v2_memory_add"]

    ROUTER_V1 --> MEMORIZE_SVC["memorize_endpoint src/everos/entrypoints/api/routes/memorize.py"]
    ROUTER_V2 --> MEMORIZE_SVC
```
Sources: [src/everos/entrypoints/api/app.py:58-155](), [tests/unit/test_entrypoints/test_api/test_api_versioning.py:31-68]()

---

## Lifespan Architecture and Background Subsystems

The FastAPI application lifecycle is managed using composable lifespan providers [src/everos/core/lifespan/factory.py](). The default stack registered in `create_app` executes the following providers in strict numerical order:
1.  `TracingLifespanProvider` [src/everos/entrypoints/api/app.py:87]()
2.  `MetricsLifespanProvider` [src/everos/entrypoints/api/app.py:88]()
3.  `LLMLifespanProvider` [src/everos/entrypoints/api/app.py:89]()
4.  `ParserLifespanProvider` [src/everos/entrypoints/api/app.py:90]()
5.  `SqliteLifespanProvider` [src/everos/entrypoints/api/app.py:91]()
6.  `LanceDBLifespanProvider` [src/everos/entrypoints/api/app.py:92]()
7.  `CascadeLifespanProvider` [src/everos/entrypoints/api/app.py:93]()
8.  `OmeLifespanProvider` [src/everos/entrypoints/api/app.py:94]()

For example, `CascadeLifespanProvider` ensures that SQLite and LanceDB stores are fully initialized before starting the `CascadeOrchestrator` [src/everos/entrypoints/api/lifespans/cascade.py:32-77](). It also honors the `EVEROS_DISABLE_CASCADE` environment variable to run in a read-only or search-optimized state [src/everos/entrypoints/api/lifespans/cascade.py:45-51]().

Sources: [src/everos/entrypoints/api/app.py:85-95](), [src/everos/entrypoints/api/lifespans/cascade.py:32-77]()

---

## TUI Demo Cockpit

The `everos demo` command launches an interactive Textual TUI designed to demonstrate the complete memory lifecycle (Ingest $\rightarrow$ Extract $\rightarrow$ Index $\rightarrow$ Recall) [docs/everos-demo.md:3-23]().

### Modes and Execution Flow
The CLI command parser delegates to runtime modes defined in `everos.entrypoints.cli.commands.demo` [src/everos/entrypoints/cli/commands/demo.py:37-70]() and `everos.entrypoints.tui.demo.app` [src/everos/entrypoints/tui/demo/app.py:15]():
*   **Interactive Mode (`--cloud` / default)**: Communicates with the EverOS public demo relay or cloud platform using ephemeral or user-provided identities [src/everos/entrypoints/cli/commands/demo.py:87-113]().
*   **Live Mode (`--live`)**: Bypasses the public relay and targets a private endpoint using `EVEROS_CLOUD_API_KEY` [src/everos/entrypoints/cli/commands/demo.py:49-53](), [src/everos/entrypoints/cli/commands/demo.py:97-103]().
*   **Cinematic & Plain Modes (`--cinematic`, `--plain`)**: Render static, zero-network visualizations or terminal previews using `DemoStory` fixtures [src/everos/entrypoints/cli/commands/demo.py:39-48](), [src/everos/entrypoints/tui/demo/data.py:8-39]().

To handle international input methods (such as macOS Chinese Pinyin pre-editing), the TUI loader checks and sets `TEXTUAL_DISABLE_KITTY_KEY="1"` unless explicitly overridden [src/everos/entrypoints/cli/commands/demo.py:137-149]().

Sources: [src/everos/entrypoints/cli/commands/demo.py:1-180](), [docs/everos-demo.md:1-76](), [src/everos/entrypoints/tui/demo/app.py:1-127]()

---

## Data Safety and Path Sanitization

Because EverOS writes structured state directly to disk as Markdown files partitioned by identifiers (`app_id`, `project_id`), the entrypoint and routing layers enforce strict path-traversal safeguards.

*   **Identifier Format**: Scoping identifiers are validated against restrictive character sets.
*   **Directory Traversal Defense**: Relative path components like `.` and `..` are explicitly blocked.
*   **Sanitization Helper**: The `sanitize_dirname` utility ensures that identifiers undergo NFC normalization and string cleaning before directory structures are resolved on disk [src/everos/core/persistence/markdown/path_safety.py:1-48]().

Sources: [src/everos/core/persistence/markdown/path_safety.py:1-48]()

---

# Page: Service Layer: Use Case Orchestration

# Service Layer: Use Case Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/everos/memory/extract/pipeline/user_memory.py](src/everos/memory/extract/pipeline/user_memory.py)
- [src/everos/memory/search/agentic.py](src/everos/memory/search/agentic.py)
- [src/everos/service/memorize.py](src/everos/service/memorize.py)
- [tests/integration/test_memorize_integration.py](tests/integration/test_memorize_integration.py)
- [tests/unit/test_service/test_memorize_span.py](tests/unit/test_service/test_memorize_span.py)

</details>



The service layer acts as the application's coordination hub. It implements the "Use Case" pattern, where each module corresponds to a specific system capability (memorizing, searching, or retrieving data). This layer is strictly responsible for orchestrating the flow between entrypoints (CLI/API) and the memory domain layer without holding business logic.

Sources: [src/everos/service/memorize.py:1-21](), [src/everos/service/search.py:1-19]()

---

## Core Service Modules

The service layer is composed of specialized modules that handle distinct memory operations. A key implementation detail is the use of **lazy singleton wiring** to ensure that heavy components (like LLM clients or vector database connections) are only initialized when needed, preventing circular dependencies during the FastAPI lifespan [src/everos/service/search.py:3-6]().

| Module | Responsibility | Key Domain Interactions |
| :--- | :--- | :--- |
| `memorize.py` | Ingests raw messages, manages session locks, and dispatches to extraction pipelines [src/everos/service/memorize.py:1-21](). | Coordinates `UserMemoryPipeline` and `AgentMemoryPipeline` [src/everos/service/memorize.py:7-12](). |
| `search.py` | Executes multi-modal retrieval across memory types [src/everos/service/search.py:1-19](). | Orchestrates `SearchManager` [src/everos/service/search.py:74-88](). |
| `get.py` | Provides paginated access to raw memory entries via LanceDB repos. | Interfaces with `GetManager` [tests/unit/test_memory/test_get/test_manager.py:30-34](). |
| `knowledge.py` | Manages knowledge document CRUD and retrieval. | Interfaces with `KnowledgeWriter`, `KnowledgeExtractor`, and `KnowledgeTopicRecaller`. |
| `_boundary.py` | Implements `prepare_cells` for boundary detection and tail management [src/everos/service/_boundary.py:1-24](). | Used by `memorize` to split message streams [src/everos/service/memorize.py:55-55](). |
| `_session_lock.py` | Manages async locks to prevent race conditions on the same session. | Enforces serial access via `get_session_lock` [src/everos/service/memorize.py:56-57](). |

Sources: [src/everos/service/memorize.py:1-21](), [src/everos/service/search.py:1-19](), [src/everos/service/_boundary.py:1-24]()

---

## Session Management and Locking

To ensure data consistency during concurrent memory operations, the service layer utilizes a session lock mechanism (`_session_lock.py`). This prevents multiple extraction processes from corrupting the Markdown source of truth or the SQLite state for the same session.

### Request Flow with Session Locking

The `memorize` function wraps the entire ingestion and extraction cycle in a per-session lock [src/everos/service/memorize.py:56-57](). This ensures that concurrent `/add` calls on the same `session_id` cannot lose-update each other's message tail.

Title: Session Lock Sequence Diagram
```mermaid
sequenceDiagram
    participant E as "FastAPI Entrypoint (app.py)"
    participant S as "ServiceModule (memorize.py)"
    participant L as "SessionLock (_session_lock.py)"
    participant M as "MemoryDomain (UserMemoryPipeline)"

    E->>S: "memorize(payload)"
    S->>L: "get_session_lock(session_id)"
    activate L
    L-->>S: "lock acquired"
    S->>M: "UserMemoryPipeline.run(cells)"
    M-->>S: "extraction status"
    S->>L: "release lock"
    deactivate L
    S-->>E: "MemorizeResult"
```

Sources: [src/everos/service/memorize.py:56-57](), [src/everos/service/_boundary.py:96-117]()

---

## Use Case Implementation: Search Orchestration

The `search.py` service module orchestrates the `SearchManager` [src/everos/service/search.py:74-88]() to perform retrieval. It builds the required infrastructure (Embedding, Rerank, and LLM clients) lazily from configuration [src/everos/service/search.py:74-88]().

### Natural Language Space to Code Entity Space: Search Flow

The following diagram bridges natural language search queries to the exact code entities responsible for processing them.

Title: Search Orchestration Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL["User Search Query & Owner Type"]
    end

    subgraph "Code Entity Space"
        API["POST /api/v2/memory/search"] --> S["search.py:search(req)"]
        S --> GM["search.py:_get_manager()"]
        GM --> SM["SearchManager.search(req)"]
        SM --> ER["EpisodeRecaller"]
        SM --> PR["ProfileRecaller"]
        SM --> ACR["AgentCaseRecaller"]
        SM --> ASR["AgentSkillRecaller"]
        SM --> AFR["AtomicFactRecaller"]
    end

    NL --> API
```

Sources: [src/everos/service/search.py:32-39](), [src/everos/service/search.py:74-93]()

---

## Use Case Implementation: Memorization Pipeline

The `memorize.py` service module coordinates the transformation of raw interaction data into structured memory. It acts as the bridge between the presentation layer and the extraction logic, handling boundary detection via `_boundary.py` [src/everos/service/_boundary.py:119-129]() and pipeline execution [src/everos/service/memorize.py:7-12]().

### Natural Language Space to Code Entity Space: Memorization Flow

This diagram connects raw conversational message payloads to the internal service and domain processing components.

Title: Memorization Pipeline Code Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        CHAT["Raw Chat Messages & Session ID"]
    end

    subgraph "Code Entity Space"
        ROUTE["POST /api/v2/memory/add"] --> MEM["memorize.py:memorize(payload)"]
        MEM --> LOCK["_session_lock.py:get_session_lock"]
        LOCK --> INGEST["ingest:process"]
        INGEST --> BND["_boundary.py:prepare_cells"]
        BND --> UP["UserMemoryPipeline.run"]
        BND --> AP["AgentMemoryPipeline.run"]
    end

    CHAT --> ROUTE
```

Sources: [src/everos/service/memorize.py:39-57](), [src/everos/service/_boundary.py:119-129]()

---

## Observability and Tracing

The service layer integrates natively with OpenTelemetry tracing. At startup, the `TracingLifespanProvider` initializes the global tracer provider and recall-score sink [src/everos/core/lifespan/tracing_lifespan.py:36-45]().

The `init_tracing` function builds the `TracerProvider` and installs a `BatchSpanProcessor` [src/everos/core/observability/tracing/provider.py:130-139](). For Langfuse integration, it derives the OTLP target and Basic-auth headers from `langfuse_*` credentials [src/everos/core/observability/tracing/provider.py:84-93]().

### Tracing Context in Memorize
The `memorize` function initiates specific spans based on the operation type:
* `everos.memory.add`: Emitted during standard ingestion [tests/unit/test_service/test_memorize_span.py:55-60]().
* `everos.memory.flush`: Emitted when `is_final=True` is passed [tests/unit/test_service/test_memorize_span.py:63-68]().
* `everos.memory.buffer`: Emitted when `defer_extraction=True` is passed [tests/unit/test_service/test_memorize_span.py:70-76]().

Sources: [src/everos/core/lifespan/tracing_lifespan.py:30-50](), [src/everos/core/observability/tracing/provider.py:96-149](), [tests/unit/test_service/test_memorize_span.py:55-76]()

---

## Load-Bearing Invariants

The service layer adheres to strict architectural constraints to maintain system stability:

1. **Lazy Singleton Pattern**: Services use lazy loading for components that require I/O or configuration (e.g., `_get_engine()`, `_get_manager()`) [src/everos/service/memorize.py:147-175](), [src/everos/service/search.py:74-88]().
2. **OME Strategy Registration**: The `memorize` service module registers memory extraction strategies with the `OfflineEngine` [src/everos/service/memorize.py:172-174]().
3. **Tiered Capability Awareness**: Strategies requiring embedding are registered unconditionally but guard their own execution via `get_embedding_capability` to support Tier-1 (LLM-only) degradation [src/everos/service/memorize.py:123-144]().
4. **No Business Logic**: Service modules delegate logic directly to domain pipelines and infrastructure managers rather than implementing algorithms inline [src/everos/service/memorize.py:7-12]().
5. **Concurrent Safety**: Operations on the same session are serialized via `get_session_lock` to protect the Markdown-as-source-of-truth [src/everos/service/memorize.py:56-57]().

Sources: [src/everos/service/memorize.py:69-175](), [src/everos/service/search.py:74-88](), [src/everos/service/memorize.py:123-144]()

---

# Page: Component Layer: LLM, Embedding, Rerank, Tokenizer

# Component Layer: LLM, Embedding, Rerank, Tokenizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/everos/component/embedding/factory.py](src/everos/component/embedding/factory.py)
- [src/everos/component/embedding/openai_provider.py](src/everos/component/embedding/openai_provider.py)
- [src/everos/component/llm/_usage_client.py](src/everos/component/llm/_usage_client.py)
- [src/everos/component/llm/client.py](src/everos/component/llm/client.py)
- [src/everos/component/llm/factory.py](src/everos/component/llm/factory.py)
- [src/everos/component/llm/openai_provider.py](src/everos/component/llm/openai_provider.py)
- [src/everos/component/rerank/__init__.py](src/everos/component/rerank/__init__.py)
- [src/everos/component/rerank/_errors.py](src/everos/component/rerank/_errors.py)
- [src/everos/component/rerank/dashscope_provider.py](src/everos/component/rerank/dashscope_provider.py)
- [src/everos/component/rerank/deepinfra_provider.py](src/everos/component/rerank/deepinfra_provider.py)
- [src/everos/component/rerank/factory.py](src/everos/component/rerank/factory.py)
- [src/everos/component/rerank/vllm_provider.py](src/everos/component/rerank/vllm_provider.py)
- [tests/unit/test_component/test_embedding/test_usage_span.py](tests/unit/test_component/test_embedding/test_usage_span.py)
- [tests/unit/test_component/test_llm/test_client.py](tests/unit/test_component/test_llm/test_client.py)
- [tests/unit/test_component/test_llm/test_usage_client.py](tests/unit/test_component/test_llm/test_usage_client.py)
- [tests/unit/test_component/test_llm_timeout_and_extra.py](tests/unit/test_component/test_llm_timeout_and_extra.py)
- [tests/unit/test_component/test_rerank/test_vllm_provider.py](tests/unit/test_component/test_rerank/test_vllm_provider.py)

</details>



The Component Layer provides cross-cutting, injectable adapters for foundational AI primitives. It abstracts external model providers (OpenAI, DeepInfra, vLLM, DashScope) behind stable protocols, allowing the rest of the system—specifically the Memory Pipeline and Search retrieval modules—to remain agnostic of the underlying backend.

These components follow a **soft-dependency model**: if a provider (like embedding or rerank) is missing or misconfigured, the system reports `available=False` and degrades gracefully into tiered capabilities rather than aborting startup [src/everos/component/embedding/factory.py:35-40]().

Sources: [src/everos/component/embedding/factory.py:35-40]()

---

## LLM Client Provider

The LLM component wraps OpenAI-compatible endpoints to provide chat completion capabilities. It is designed to be structurally compatible with the `everalgo` library, allowing `everos` providers to be passed directly into extraction operators [src/everos/component/llm/client.py:14-17]().

### Key Entities
*   **`LLMClient` (Protocol)**: The structural contract requiring a `chat` method [src/everos/component/llm/client.py:16-17]().
*   **`get_llm_client()`**: A lazy singleton accessor that reads `settings.llm`, builds the client, and optionally wraps it in a `UsageRecordingClient` for OpenTelemetry tracing [src/everos/component/llm/client.py:82-121]().
*   **`resolve_decider_config()` / `DeciderClientConfig`**: Resolves the decider's effective client settings, allowing `[decider]` to inherit from `[llm]` or run an independent model with dedicated timeout and retry configurations [src/everos/component/llm/client.py:124-178]().
*   **`UsageRecordingClient`**: A proxy that intercepts LLM responses to record `prompt_tokens` and `completion_tokens` onto the active OpenTelemetry span via `set_generation_usage` [src/everos/component/llm/_usage_client.py:28-58]().
*   **`_LoggingLLMClient`**: A diagnostic wrapper that logs `finish_reason` when a provider returns a non-stop status (e.g., length truncation), helping triage API issues [src/everos/component/llm/client.py:31-71]().
*   **`OpenAIProvider`**: Thin async wrapper over `openai.AsyncOpenAI` implementing `everalgo.llm.LLMClient` with custom timeout, temperature, max tokens, and provider-specific `extra` body passthrough [src/everos/component/llm/openai_provider.py:24-124]().

### LLM Client Implementation Flow

Title: "LLM Client Request Pipeline"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        Prompt["ChatMessage_list"]
        Output["ChatResponse_content"]
    end

    subgraph "Code_Entity_Space"
        Accessor["get_llm_client"]
        UsageProxy["UsageRecordingClient"]
        LogProxy["_LoggingLLMClient"]
        Factory["everalgo.llm.build_client"]
        SDK["openai.AsyncOpenAI"]
    end

    Prompt --> Accessor
    Accessor --> LogProxy
    LogProxy --> UsageProxy
    UsageProxy --> Factory
    Factory --> SDK
    SDK --> Factory
    Factory --> Output
```
Sources: [src/everos/component/llm/client.py:82-121](), [src/everos/component/llm/_usage_client.py:28-58](), [src/everos/component/llm/client.py:14-17](), [src/everos/component/llm/openai_provider.py:24-124]()

---

## Embedding Provider and Error Classification

The Embedding component converts text into fixed-dimension vectors. It supports batching and concurrency limits to optimize performance during high-volume memory ingestion or cascade-time indexing [src/everos/component/embedding/openai_provider.py:11-18]().

### Implementation Details
*   **`OpenAIEmbeddingProvider`**: Wraps `openai.AsyncOpenAI`. It implements semaphore-guarded batching logic [src/everos/component/embedding/openai_provider.py:52-95]().
*   **Batching & Concurrency**: `embed_batch` splits inputs into chunks of `batch_size` and uses `asyncio.gather` with an `asyncio.Semaphore` capped at `max_concurrent` to bound in-flight requests [src/everos/component/embedding/openai_provider.py:13-17]().
*   **Error Classification (`_classify`)**: Maps upstream `openai.OpenAIError` responses into either `EmbeddingInputError` for permanent status codes (`400, 401, 403, 404, 413, 414, 422`) or `EmbeddingServiceError` for retryable transport or server errors (`408, 429, 5xx`) [src/everos/component/embedding/openai_provider.py:32-50]().
*   **Vector Truncation**: Vectors longer than the target `dim` are truncated client-side to match the LanceDB column shape. It also supports the API-level `dimensions` parameter for MRL-capable models [src/everos/component/embedding/openai_provider.py:72-95]().
*   **Observability**: Uses `memory_span` with `observation_type="embedding"` and `nested_only=True` to prevent trace explosion during background indexing [src/everos/component/embedding/openai_provider.py:121-124](). It records token usage via `set_generation_usage` [src/everos/component/embedding/openai_provider.py:140-144]().

Sources: [src/everos/component/embedding/openai_provider.py:1-146](), [src/everos/component/embedding/factory.py:15-51]()

---

## Rerank Providers

The Rerank component provides semantic re-scoring of search results, essential for Tier 3 `AGENTIC` search strategies.

### Supported Providers & Protocols
*   **`VllmRerankProvider`**: Compatible with self-hosted vLLM servers or any provider exposing an OpenAI-compatible `/v1/rerank` endpoint, passing query and documents directly [src/everos/component/rerank/vllm_provider.py:53-88]().
*   **`DeepInfraRerankProvider`**: Connects to the DeepInfra inference API, handling specialized request shapes and applying client-side Qwen3-Reranker prompt templates (`_QWEN3_PREFIX` / `_QWEN3_SUFFIX`) for models like `Qwen/Qwen3-Reranker-4B` [src/everos/component/rerank/deepinfra_provider.py:46-107]().
*   **`DashScopeRerankProvider`**: Specifically for Aliyun Bailian `gte-rerank-v2`, utilizing a native `text-rerank` service path and nested input/parameters structure [src/everos/component/rerank/dashscope_provider.py:54-95]().
*   **Error Pacing (`_errors.py`)**: Implements exponential backoff with full jitter (`backoff_sleep`) capped at 8 seconds, combined with `upstream_http_error` logging to protect against rate limits (429) and transient 5xx errors [src/everos/component/rerank/_errors.py:1-68]().

Sources: [src/everos/component/rerank/vllm_provider.py:53-175](), [src/everos/component/rerank/deepinfra_provider.py:46-193](), [src/everos/component/rerank/dashscope_provider.py:54-192](), [src/everos/component/rerank/_errors.py:1-68]()

---

## Tokenizer and Soft-Dependency Model

### Tokenizer
The system uses a pluggable tokenizer primarily for CJK (Chinese, Japanese, Korean) segmentation for BM25 search [src/everos/component/tokenizer/jieba_provider.py:1-150]().
*   **`JiebaTokenizer`**: Specialized for CJK segmentation using `jieba.cut_for_search` to ensure accurate keyword extraction in LanceDB/Tantivy.
*   **Stopword Filtering**: Includes a tight bilingual set to reduce BM25 noise.
*   **Min Length**: Defaults to `min_token_length=2` to drop single-character fragments.

### Soft-Dependency `available=False` Model
When optional providers (such as embedding or rerank backends) lack valid credentials or endpoints in settings, factories catch initialization errors or evaluate configuration completeness, setting `available=False` rather than crashing the application startup [src/everos/component/embedding/factory.py:35-51]() [src/everos/component/rerank/factory.py:1-20]().

Sources: [src/everos/component/tokenizer/jieba_provider.py:1-150](), [src/everos/component/embedding/factory.py:35-51](), [src/everos/component/rerank/factory.py:1-20]()

### Natural Language to Code Mapping

Title: "Mapping Language Concepts to Code Entities"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        SemanticSearch["'Find similar memories'"]
        RelevanceTuning["'Rank results by relevance'"]
        PromptTemplates["'Extract facts from chat'"]
        CJK_Search["'Search Chinese text'"]
    end

    subgraph "Code_Entity_Space"
        Emb["OpenAIEmbeddingProvider"]
        Rerank["DashScopeRerankProvider / DeepInfraRerankProvider / VllmRerankProvider"]
        Slot["YamlConfigLoader / OpenAIProvider"]
        Tok["JiebaTokenizer"]
    end

    SemanticSearch --> Emb
    RelevanceTuning --> Rerank
    PromptTemplates --> Slot
    CJK_Search --> Tok
```
Sources: [src/everos/component/embedding/factory.py:35-51](), [src/everos/component/tokenizer/jieba_provider.py:1-150](), [src/everos/component/llm/client.py:82-121](), [src/everos/component/rerank/vllm_provider.py:53-88]()

### Component Lifecycle and Data Flow

Title: "Component Initialization and Usage Flow"
```mermaid
graph LR
    subgraph "Infrastructure_Layer"
        YAML[".yaml Prompt Templates"]
        ENV[".env / Settings"]
    end

    subgraph "Code_Entity_Space"
        Loader["resolve_decider_config"]
        LLM_Fact["get_llm_client"]
        Emb_Fact["build_embedding_provider"]
        Rerank_Fact["build_rerank_provider"]
    end

    subgraph "Domain_Layer"
        Ext["Memory Extraction"]
        Ret["Search Retrieval"]
    end

    YAML --> Loader
    ENV --> LLM_Fact
    ENV --> Emb_Fact
    ENV --> Rerank_Fact
    
    Loader --> Ext
    LLM_Fact --> Ext
    Emb_Fact --> Ext
    Rerank_Fact --> Ret
    Emb_Fact --> Ret
```
Sources: [src/everos/component/llm/client.py:82-178](), [src/everos/component/embedding/factory.py:15-51](), [src/everos/component/tokenizer/jieba_provider.py:1-150]()

---

# Page: Core Layer: Observability, Lifespan, and Persistence Primitives

# Core Layer: Observability, Lifespan, and Persistence Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/everos/core/lifespan/tracing_lifespan.py](src/everos/core/lifespan/tracing_lifespan.py)
- [src/everos/core/observability/tracing/attributes.py](src/everos/core/observability/tracing/attributes.py)
- [src/everos/core/observability/tracing/provider.py](src/everos/core/observability/tracing/provider.py)
- [src/everos/core/persistence/sqlite/engine.py](src/everos/core/persistence/sqlite/engine.py)
- [tests/unit/test_core/test_observability/test_span_attributes.py](tests/unit/test_core/test_observability/test_span_attributes.py)
- [tests/unit/test_core/test_observability/test_tracing.py](tests/unit/test_core/test_observability/test_tracing.py)
- [tests/unit/test_core/test_persistence/test_locking.py](tests/unit/test_core/test_persistence/test_locking.py)
- [tests/unit/test_core/test_sqlite_pool_config.py](tests/unit/test_core/test_sqlite_pool_config.py)
- [tests/unit/test_service/test_search_llm_client.py](tests/unit/test_service/test_search_llm_client.py)

</details>



## Purpose and Scope
This page documents the underlying runtime infrastructure of EverOS, spanning structured logging, Prometheus metrics, native OpenTelemetry tracing, span attribute contracts, recall-score sinks, application lifecycle management (`lifespan`), core persistence locking, atomic file I/O primitives, the SQLite async engine with connection pool hardening, and the two-zone datetime discipline.

Sources: `[src/everos/core/observability/logging/factory.py:1-131]()`, `[src/everos/core/lifespan/factory.py:1-25]()`, `[src/everos/core/persistence/sqlite/engine.py:1-140]()`, `[src/everos/core/observability/tracing/attributes.py:1-179]()`

---

## 1. Observability: Logging, Metrics, and Tracing
EverOS implements a structured observability stack designed for high-concurrency async environments, incorporating `structlog`, Prometheus metrics, and native OpenTelemetry (OTel) tracing.

### Structured Logging
Loggers are instantiated via `get_logger(__name__)` [src/everos/core/observability/logging/factory.py:30-32](). 
* **Foreign Log Integration**: The `configure_logging()` function uses a `ProcessorFormatter` to route standard library `logging` calls from external libraries (`uvicorn`, `httpx`, `fastapi`) through the `structlog` pipeline for uniform output formatting [src/everos/core/observability/logging/factory.py:35-50]().
* **Noise Reduction**: Noisy third-party HTTP clients (`httpx`, `httpcore`, `urllib3`) are explicitly demoted to `WARNING` level to prevent logging floods during execution [src/everos/core/observability/logging/factory.py:130-131]().
* **Request Correlation**: `RequestIdMiddleware` binds a W3C-compatible `request_id` to `structlog` contextvars, ensuring all log lines belonging to a request share the same correlation ID [src/everos/core/middleware/request_id.py:40-45]().

Sources: `[src/everos/core/observability/logging/factory.py:1-131]()`, `[src/everos/core/middleware/request_id.py:1-56]()`

### Prometheus Metrics
Prometheus primitives are integrated via middleware and lifespan components.
* **Middleware Tracking**: `PrometheusMiddleware` records `http_requests_total` and `http_request_duration_seconds`, automatically skipping internal probes like `/metrics` and `/health` [src/everos/core/middleware/prometheus.py:41-93]().
* **Lifespan Initialization**: `MetricsLifespanProvider` ensures the Prometheus metrics registry is initialized upon startup.

Sources: `[src/everos/core/middleware/prometheus.py:1-93]()`, `[src/everos/core/lifespan/metrics_lifespan.py:1-25]()`

### OpenTelemetry Tracing
Native OTel support is provided via the `everos[otel]` extra and configured via the `[observability]` block (`ObservabilitySettings`).
* **Tracer Provider Lifecycle**: `init_tracing()` and `shutdown_tracing()` manage the tracer provider lifecycle without polluting the global OTel namespace, allowing clean re-initialization in test environments [src/everos/core/observability/tracing/provider.py:96-183]().
* **Trace Propagation**: `RequestIdMiddleware` consumes incoming `traceparent` headers via `use_traceparent()` to continue distributed traces across boundaries [src/everos/core/middleware/request_id.py:47-51](), and `current_traceparent()` captures active contexts [src/everos/core/observability/tracing/attributes.py:139-153]().

Sources: `[src/everos/core/observability/tracing/provider.py:1-183]()`, `[src/everos/core/observability/tracing/attributes.py:1-179]()`, `[src/everos/core/middleware/request_id.py:1-56]()`

---

## 2. Span Attributes and Recall-Score Sinks
Operations in EverOS export fine-grained semantic attributes conforming to Langfuse and OpenTelemetry GenAI conventions.

### Span Attributes and Generation Usage
* **`memory_span`**: Opens a span under the shared `everos` tracer and stamps `langfuse.*` trace/observation attributes (observation type, session/user IDs, trace metadata, and default tags) [src/everos/core/observability/tracing/attributes.py:96-136](). It supports `nested_only=True` to prevent cascade-time operations (such as chunk embedding) from triggering orphan root trace explosions when invoked outside an active request [src/everos/core/observability/tracing/attributes.py:104-123]().
* **`set_generation_usage`**: Writes model identifiers (`gen_ai.request.model`) and token counts (`gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens`) onto the *current* active span [src/everos/core/observability/tracing/attributes.py:32-34](). Multiple calls within a single operation accumulate token usage (crucial for multi-round agentic search loops) [tests/unit/test_core/test_observability/test_span_attributes.py:86-98]().

### Privacy-Gated Content Capture
* Request and response payloads (`langfuse.observation.input`/`output`) are privacy-gated: `capture_input()` and `capture_output()` only emit content when `capture_content` is enabled in `ObservabilitySettings` [src/everos/core/observability/tracing/attributes.py:45-78]().
* Captured strings pass through an optional `_redactor` hook and are truncated to `_MAX_CONTENT_CHARS` (4096 characters) to protect sensitive data [src/everos/core/observability/tracing/attributes.py:55-65]().

### Recall-Score Sink
* `TracingLifespanProvider` boots the tracer provider alongside the recall-score sink (`init_score_sink()` / `shutdown_score_sink()`), exporting evaluation metrics like recall scores and hit rates [src/everos/core/lifespan/tracing_lifespan.py:30-50]().

Sources: `[src/everos/core/observability/tracing/attributes.py:1-179]`, `[src/everos/core/lifespan/tracing_lifespan.py:1-51]`, `[tests/unit/test_core/test_observability/test_span_attributes.py:1-181]`

---

## 3. Application Lifespan and Middleware
Application startup and shutdown orchestration relies on an ordered provider pattern and a robust middleware chain.

### Lifespan Factory and Providers
The lifespan subsystem sequences startup and shutdown tasks through registered providers:
1. **TracingLifespanProvider (Order 1)**: Initializes the OTel tracer provider and score sinks prior to all other components [src/everos/core/lifespan/tracing_lifespan.py:30-45]().
2. **MetricsLifespanProvider**: Prepares Prometheus metric endpoints.
3. **Storage Providers**: Initialize LanceDB collections and SQLite database connections.

Sources: `[src/everos/core/lifespan/factory.py:1-25]`, `[src/everos/core/lifespan/tracing_lifespan.py:1-51]`

### Middleware Stack
* **RequestIdMiddleware**: Assigns a unique `request_id`, manages `ContextVar` lifecycle, binds structlog contextvars, and appends the `X-Request-Id` response header [src/everos/core/middleware/request_id.py:32-56]().
* **PrometheusMiddleware**: Intercepts HTTP calls to compute request durations and payload metrics [src/everos/core/middleware/prometheus.py:68-93]().

Sources: `[src/everos/core/middleware/request_id.py:1-56]`, `[src/everos/core/middleware/prometheus.py:1-93]`

---

## 4. Core Persistence Primitives
EverOS implements a multi-tier storage architecture backed by strict persistence primitives, connection-managed SQLite engines, and process-level coordination.

### Persistence Locking
* **Cross-Process Locking**: `memory_root_lock` uses file locking primitives (`fcntl.flock`) to coordinate concurrent access across separate worker processes against a shared `MemoryRoot` path [tests/unit/test_core/test_persistence/test_locking.py:16-58]().
* **Bounded Wait and Timeouts**: Contended locks raise `LockError` upon timeout expiration, logging `memory_root_lock_waiting` and `memory_root_lock_acquired_after_wait` events to prevent silent startup hangs during server initialization [tests/unit/test_core/test_persistence/test_locking.py:138-190]().

### SQLite Engine and Pool Hardening
* **Async SQLAlchemy Engine**: `create_system_engine()` initializes an asynchronous SQLAlchemy engine using `aiosqlite` (`sqlite+aiosqlite:///`) [src/everos/core/persistence/sqlite/engine.py:22-47]().
* **Pool Resource Controls**: Explicitly configures connection pooling parameters (`pool_size`, `max_overflow`, `pool_timeout_seconds`, `pool_recycle_seconds`, and `pool_pre_ping`) to prevent silent exhaustion stalls [src/everos/core/persistence/sqlite/engine.py:69-78]().
* **Per-Connection PRAGMAs**: Attaches a `connect` event listener to apply SQLite PRAGMAs (`journal_mode=WAL`, `synchronous`, `foreign_keys=ON`, `busy_timeout`, etc.) on every new database connection [src/everos/core/persistence/sqlite/engine.py:117-140]().
* **Pool Saturation Monitoring**: Registers a `checkout` event listener that logs `sqlite.pool.saturated` warnings when connection checkouts approach pool capacity, distinguishing honest load oscillation from connection leaks [src/everos/core/persistence/sqlite/engine.py:85-115]().

### Markdown Persistence and Atomic Writers
`MarkdownWriter` guarantees write safety via same-directory staging files (`.<name>.tmp.<uuid>`) followed by atomic `os.replace` operations. Path traversal defenses ensure target paths resolve strictly inside the `MemoryRoot` directory.

Sources: `[src/everos/core/persistence/sqlite/engine.py:1-140]`, `[tests/unit/test_core/test_persistence/test_locking.py:1-194]`, `[tests/unit/test_core/test_sqlite_pool_config.py:1-165]`

---

## 5. Two-Zone Datetime Discipline
EverOS enforces a strict two-zone datetime discipline across all persistence and domain logic:
* **Storage Zone**: All datetimes persisted to Markdown YAML frontmatter, SQLite state columns, or vector metadata are strictly normalized to UTC without timezone offsets (`naive UTC`).
* **Display/Input Zone**: Timezone awareness is handled strictly at the API entrypoint or client rendering boundaries, ensuring consistent chronological sorting and deterministic state reconciliation.

Sources: `[src/everos/core/persistence/markdown/writer.py:1-68]()`, `[src/everos/core/persistence/sqlite/engine.py:1-50]()`

---

## 6. Code-to-System Mapping Diagrams

### Request Context and Tracing Flow
This diagram maps natural language request ingestion and observability tracking concepts to their corresponding Python classes and functions.

Title: Request Context and Tracing Flow
```mermaid
graph TD
    subgraph "Entrypoints_Space"
        REQ["HTTPRequest"] --> RIDM["RequestIdMiddleware"]
        RIDM -- "mints_id" --> RID["request_id"]
        RIDM -- "extracts" --> TP["traceparent_header"]
    end

    subgraph "Core_Context_Entities"
        RID -- "set_request_id" --> CVAR["ContextVar_request_id"]
        TP -- "use_traceparent" --> OSPAN["opentelemetry.trace.Span"]
        MSPAN["memory_span"] -- "stamps" --> LFATTR["langfuse_attributes"]
    end

    subgraph "Observability_Sinks"
        CVAR -- "read_by" --> SLOG["structlog.contextvars"]
        OSPAN -- "exports_to" --> OTLP["OTLPSpanExporter"]
        TLP["TracingLifespanProvider"] -- "calls_init" --> INIT["init_tracing"]
        INIT -- "boots_sink" --> SSINK["init_score_sink"]
    end

    SLOG -- "emits_event" --> LOGS["Structured_Logs"]
```
Sources: `[src/everos/core/middleware/request_id.py:32-57]`, `[src/everos/core/lifespan/tracing_lifespan.py:30-51]`, `[src/everos/core/observability/tracing/provider.py:96-150]`, `[src/everos/core/observability/tracing/attributes.py:96-136]`

### Persistence, SQLite Engine, and Locking Mapping
This diagram bridges filesystem persistence, database engine configuration, and process coordination terms to their implementation code symbols.

Title: Persistence, SQLite Engine, and Locking Mapping
```mermaid
graph TD
    subgraph "Persistence_Primitives"
        MR["MemoryRoot"] --> MRL["memory_root_lock"]
        MRL -- "uses" --> FLOCK["fcntl.flock"]
        MRL -- "raises" --> LE["LockError"]
    end

    subgraph "SQLite_Engine_Space"
        CSE["create_system_engine"] -- "configures" --> AENG["AsyncEngine"]
        AENG -- "applies_pragmas" --> LSTN["_register_pragma_listener"]
        AENG -- "monitors_saturation" --> SATL["_register_pool_saturation_listener"]
        SATL -- "warns" --> LOGWARN["logger.warning"]
    end

    subgraph "Markdown_Space"
        MW["MarkdownWriter"] --> OSRE["os.replace"]
        MW -- "validates" --> EWR["_ensure_within_root"]
        EWR -- "raises" --> PTE["PathTraversalError"]
    end
```
Sources: `[src/everos/core/persistence/sqlite/engine.py:22-140]`, `[tests/unit/test_core/test_persistence/test_locking.py:12-58]`, `[src/everos/core/persistence/markdown/writer.py:59-158]`

---

# Page: Memory Pipeline

# Memory Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/rules/module-docstring.md](.claude/rules/module-docstring.md)
- [QUICKSTART.md](QUICKSTART.md)
- [docs/how-memory-works.md](docs/how-memory-works.md)
- [docs/knowledge.md](docs/knowledge.md)
- [docs/reflection.md](docs/reflection.md)
- [src/everos/memory/extract/pipeline/user_memory.py](src/everos/memory/extract/pipeline/user_memory.py)
- [src/everos/memory/search/agentic.py](src/everos/memory/search/agentic.py)
- [src/everos/service/memorize.py](src/everos/service/memorize.py)

</details>



The **Memory Pipeline** is the core engine of EverOS, responsible for transforming raw, unstructured conversation data, agent trajectories, and external documents into a structured, multi-dimensional memory graph. It handles the full lifecycle of a memory—from the moment a message or document is received to its long-term storage in Markdown, semantic indexing in LanceDB or Milvus, and background evolution via the Offline Memory Engine (OME) [docs/how-memory-works.md:1-5]().

This pipeline operates as a dual-track process: a **Synchronous Track** that ensures immediate persistence to Markdown (the source of truth) and an **Asynchronous Track** that handles deep semantic extraction, indexing, and periodic reflection [docs/how-memory-works.md:109-132]().

## Pipeline Overview

The pipeline is orchestrated by the `memorize` and `knowledge` services and follows a structured flow [src/everos/service/memorize.py:1-21]():

1.  **Ingestion & Parsing**: Raw messages are ingested via `MemorizeAddRequest` and parsed into standardized content objects [docs/how-memory-works.md:110-110](). Documents follow a specialized knowledge ingestion path [docs/knowledge.md:15-20]().
2.  **Boundary Detection**: For chat sessions, the system determines conversation boundaries to create discrete `MemCell` entries [docs/how-memory-works.md:112-115]().
3.  **Extraction**: The `UserMemoryPipeline` and agent memory pipelines extract semantic layers like Episodes, Atomic Facts, and Agent Skills [docs/how-memory-works.md:119-120]().
4.  **Persistence**: The "Markdown-first" strategy ensures data is written to the `.md` source tree before returning responses [docs/how-memory-works.md:120-122]().
5.  **Cascade & Indexing**: The cascade daemon watches for Markdown changes and syncs them to the derived search indexes [docs/how-memory-works.md:129-133]().

### System Flow: Natural Language to Code Entities

The following diagram illustrates how natural language input is transformed into specific code entities and stored across the storage stack, bridging natural language space to code entity space.

**Memory Ingestion Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RawMsg["RawMessage"]
        MultimodalContent["MultimodalContent"]
        UploadedDoc["UploadedDocument"]
    end

    subgraph "CodeEntitySpace"
        A["MemorizeAddRequest"]
        B["IngestService"]
        C["UserMemoryPipeline"]
        D["AlgoMemCell"]
        E["Episode"]
        F["AtomicFact"]
        K["KnowledgeService"]
        T["KnowledgeTopic"]
    end

    subgraph "InfrastructureLayer"
        G["EpisodeWriter"]
        H["SqliteManagerMdChangeState"]
        I["LancedbManagerTables"]
    end

    RawMsg & MultimodalContent --> A
    UploadedDoc --> K
    A --> B
    B --> C
    K --> T
    C --> D
    D --> E & F
    E & F & T --> G
    G -- "Watcher" --> H
    H -- "Reconciler" --> I
```
Sources: [docs/how-memory-works.md:109-134](), [src/everos/memory/extract/pipeline/user_memory.py:53-80]()

---

## 3.1. Memory Extraction: Ingest, Parse, and Pipeline

The first stage involves the ingest service, which standardizes incoming messages and handles multimodal parsing [docs/how-memory-works.md:109-116](). The pipeline uses LLM-based boundary detection to segment message streams into manageable cells, creating `MemCell` records and triggering downstream user and agent memory pipelines [src/everos/service/memorize.py:1-21]().

The extraction subsystem relies on the `PromptSlot` system to load customizable system prompts dynamically via `PromptLoader`, avoiding hardcoded templates [src/everos/memory/prompt_slots.py:1-50](). For detailed information on the ingest service, boundary detection, and atomic fact extraction, see [Memory Extraction: Ingest, Parse, and Pipeline](#3.1).

Sources: [docs/how-memory-works.md:109-134](), [src/everos/service/memorize.py:1-21](), [src/everos/memory/prompt_slots.py:1-50]()

---

## 3.2. Memory Strategies: User and Agent Memory Types

EverOS supports multiple memory models, each governed by specialized extraction strategies [docs/how-memory-works.md:17-20](). User memories include `Episode` narratives, `AtomicFact` knowledge items, `Foresight` predictions, and user profiles [docs/how-memory-works.md:59-65](). Agent memories encompass `AgentCase` execution traces and `AgentSkill` capabilities [docs/how-memory-works.md:68-71]().

Strategies are conditionally executed based on available component capabilities (such as embedding providers), safely no-oping when features are disabled without crashing upstream execution [src/everos/service/memorize.py:115-144](). For details on per-type extraction functions and clustering routines, see [Memory Strategies: User and Agent Memory Types](#3.2).

Sources: [docs/how-memory-works.md:57-71](), [src/everos/service/memorize.py:115-144]()

---

## 3.3. Cascade Daemon: Markdown-to-Index Sync

The cascade daemon is a background subsystem maintaining eventual consistency between the Markdown source tree and the derived search indexes [docs/how-memory-works.md:129-134](). It uses a combination of filesystem watchers, scanners, and workers (`claim_pending_batch`) to process changes recorded in the `md_change_state` SQLite table [docs/how-memory-works.md:75-76]().

The daemon runs supervised loops with automated optimize, prune, and rebuild beats, supported by an operational runbook for manual maintenance (`status`, `sync`, `fix`, `backfill`, `rebuild`) [docs/how-memory-works.md:91-95](). For full architectural details, see [Cascade Daemon: Markdown-to-Index Sync](#3.3).

Sources: [docs/how-memory-works.md:74-96](), [docs/how-memory-works.md:129-134]()

---

## 3.4. OME: Offline Memory Engine

The **Offline Memory Engine (OME)** is an isolated background task scheduler responsible for executing long-running memory maintenance and consolidation strategies [docs/how-memory-works.md:124-127](). Built on `engine.py` and APScheduler storage backends, OME enforces strict isolation rules, preventing background jobs from importing live request services or entrypoint layers [docs/how-memory-works.md:77-79]().

OME supports hot-reloading configuration via `ome.toml` and exposes manual trigger endpoints (`POST /api/v2/ome/trigger`) with exponential backoff and jitter [docs/how-memory-works.md:77-83](). For subsystem internals and job execution rules, see [OME: Offline Memory Engine](#3.4).

Sources: [docs/how-memory-works.md:77-85](), [docs/how-memory-works.md:124-127]()

---

## 3.5. Reflection: Episode Consolidation

Reflection is an offline self-improvement mechanism that periodically consolidates fragmented conversational episodes into coherent narratives [docs/reflection.md:3-9](). Executed via the `reflect_episodes` OME strategy, it follows a strict pipeline: Select clustered episodes, Merge them chronologically via LLM, Re-extract atomic facts from the merged text, and Deprecate superseded source files [docs/reflection.md:112-132]().

Merged narratives are stored in Markdown with `parent_type: cluster`, and audit reports are maintained in SQLite [docs/reflection.md:58-67](). For operational guidance and pipeline details, see [Reflection: Episode Consolidation](#3.5).

Sources: [docs/reflection.md:3-178]()

---

## 3.6. Multimodal Memory

EverOS treats non-text content—including images, PDFs, audio, office documents, HTML, and email—as first-class citizens in the ingestion pipeline [docs/multimodal.md:3-8](). Using the `everalgo-parser` optional extension, the parser module normalizes diverse binary formats into standard text payloads [docs/multimodal.md:31-48]().

Complex office document formats require a running LibreOffice instance for conversion before LLM parsing [docs/multimodal.md:76-86](). Once normalized, multimodal contents enter the standard extraction and indexing pipeline alongside regular text messages [docs/multimodal.md:31-48](). For complete configuration and payload format guidelines, see [Multimodal Memory](#3.6).

Sources: [docs/multimodal.md:3-90]()

---

### Component Interaction Diagram

This diagram shows how internal components interact during a memorize call, bridging service entrypoints to persistence and extraction code entities.

**Memorize Service Interaction**
```mermaid
sequenceDiagram
    participant API as "FastAPI"
    participant SVC as "MemorizeService"
    participant PIPE as "UserMemoryPipeline"
    participant MD as "EpisodeWriter"
    participant DB as "SqliteManager"
    participant CAS as "CascadeDaemon"

    API->>SVC: memorize(payload)
    SVC->>PIPE: run()
    PIPE->>MD: append_entry()
    MD-->>PIPE: success
    PIPE->>DB: upsert()
    PIPE-->>SVC: PipelineOutcome
    SVC-->>API: 200 OK
    
    Note over CAS, DB: Asynchronous Indexing
    CAS->>DB: claim_pending_batch()
    CAS->>MD: read_content()
    CAS->>CAS: lancedb_upsert()
```
Sources: [src/everos/memory/extract/pipeline/user_memory.py:73-163](), [docs/how-memory-works.md:109-134]()

### Storage Layer Responsibilities

| Layer | Backed by | Role | Consistency |
| :--- | :--- | :--- | :--- |
| **Markdown** | `.md` files | Source of Truth (Human Readable) | Strong (Sync Write) |
| **SQLite** | `system.db` | System State & Cascade Queue | Strong |
| **LanceDB / Milvus** | `.lance` / Remote | Vector & BM25 Index | Eventual (Async Indexing) |

Sources: [docs/how-memory-works.md:26-34]()

---

# Page: Memory Extraction: Ingest, Parse, and Pipeline

# Memory Extraction: Ingest, Parse, and Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/everos/entrypoints/api/routes/memorize.py](src/everos/entrypoints/api/routes/memorize.py)
- [src/everos/memory/extract/pipeline/user_memory.py](src/everos/memory/extract/pipeline/user_memory.py)
- [src/everos/memory/search/agentic.py](src/everos/memory/search/agentic.py)
- [src/everos/service/memorize.py](src/everos/service/memorize.py)
- [tests/integration/test_memorize_integration.py](tests/integration/test_memorize_integration.py)
- [tests/unit/test_entrypoints/test_api/test_routes/test_memorize_route_validation.py](tests/unit/test_entrypoints/test_api/test_routes/test_memorize_route_validation.py)
- [tests/unit/test_service/test_memorize_span.py](tests/unit/test_service/test_memorize_span.py)

</details>



This page documents the memory extraction subsystem in EverOS, covering raw message ingestion, multimodal content normalization, boundary detection via LLMs, `MemCell` creation, per-sender episode extraction, atomic fact and foresight generation, and the `PromptSlot` system.

## The Ingest Service and Message Buffering

Messages enter the system via the `POST /api/v2/memory/add` endpoint (`src/everos/entrypoints/api/routes/memorize.py`). End-to-end orchestration is handled by `memorize` in `src/everos/service/memorize.py`, coordinating ingestion, session locking, and dual pipeline dispatch.

### Path-Safe Identifiers and Validation
Fields such as `app_id`, `project_id`, and `sender_id` flow through to directory segments on the disk write path. The DTO layer uses `PathSafeId` to reject path traversal tokens (`.` and `..`) and enforce a character whitelist (`_PATH_SAFE_CHARSET`: alphanumerics, underscores, dots, hyphens, `@`, and `+`) `[src/everos/entrypoints/api/routes/memorize.py:41-58]()`.

### The Unprocessed Buffer and Boundary Detection
Instead of treating individual messages as immediate memories, EverOS persists incoming items in the SQLite `unprocessed_buffer` table. Boundary detection evaluates the accumulated buffer using `prepare_cells` `[src/everos/service/memorize.py:55-55]()`.
Triggers include:
1. **LLM Boundary Detection**: An LLM inspects the buffer for conversational topic shifts or conclusions.
2. **Hard Limits**: Configurable token and message limits (`hard_token_limit`, `hard_msg_limit`).
3. **Manual Flush**: The `POST /api/v2/memory/flush` endpoint or `is_final=True` flag forces immediate extraction `[src/everos/entrypoints/api/routes/memorize.py:193-202]()`, `[src/everos/service/memorize.py:181-186]()`.

Sources: `[src/everos/service/memorize.py:1-57]()`, `[src/everos/entrypoints/api/routes/memorize.py:41-58]()`

## The Extraction Pipelines

Once boundaries are detected, `AlgoMemCell` objects feed two concurrent pipelines via `asyncio.gather` `[src/everos/service/memorize.py:8-11]()`.

### User Memory Pipeline (`UserMemoryPipeline`)
Implemented in `src/everos/memory/extract/pipeline/user_memory.py`, this pipeline processes user-perspective outputs:
* **Episode Extraction**: Uses `EpisodeExtractor` from `everalgo` to generate narrative episodes `[src/everos/memory/extract/pipeline/user_memory.py:66-68]()`. It includes retry logic for malformed JSON responses `[src/everos/memory/extract/pipeline/user_memory.py:130-137]()`.
* **Fan-out Logic**: Issues one generic LLM call per cell, then replicates the narrative markdown copy across each unique user sender (`owner_id`) `[src/everos/memory/extract/pipeline/user_memory.py:112-116]()`.
* **Markdown Persistence**: Appends entries using `EpisodeWriter.append_entry` `[src/everos/memory/extract/pipeline/user_memory.py:159-165]()`.
* **Event Emission**: Emits `UserPipelineStarted` upfront so background OME strategies can run in parallel `[src/everos/memory/extract/pipeline/user_memory.py:90-94]()`, followed by `EpisodeExtracted` upon completion.

### Agent Memory Pipeline (`AgentMemoryPipeline`)
In `mode="agent"`, `AgentMemoryPipeline` extracts agent reasoning traces and tool call trajectories `[src/everos/service/memorize.py:10-11]()`, `[src/everos/service/memorize.py:110-112]()`.

Sources: `[src/everos/memory/extract/pipeline/user_memory.py:53-175]()`, `[src/everos/service/memorize.py:1-112]()`

## Structured Extraction Strategies

Background extraction strategies are orchestrated by the `OfflineEngine` (OME) in `src/everos/service/memorize.py`. They run asynchronously upon event triggers.

| Strategy Function | Category | Requirement | Source |
| :--- | :--- | :--- | :--- |
| `extract_atomic_facts` | LLM-only | Always Registered | `[src/everos/service/memorize.py:116-121]()` |
| `extract_foresight` | LLM-only | Always Registered | `[src/everos/service/memorize.py:117-121]()` |
| `extract_user_profile` | LLM-only | Always Registered | `[src/everos/service/memorize.py:119-121]()` |
| `extract_agent_case` | LLM-only | Always Registered | `[src/everos/service/memorize.py:118-121]()` |
| `extract_agent_skill` | Embedding | Tier 2+ (Body Guard) | `[src/everos/service/memorize.py:123-144]()` |
| `reflect_episodes` | Embedding | Tier 2+ (Body Guard) | `[src/everos/service/memorize.py:123-144]()` |

Sources: `[src/everos/service/memorize.py:115-175]()`

## Data Flow: From Natural Language Space to Code Entity Space

Title: Memory Ingest and Pipeline Data Flow
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural-Language-Space"]
        A["POST /api/v2/memory/add"] --> B["MessageItemDTO"]
    end

    subgraph CodeEntitySpace["Code-Entity-Space"]
        direction TB
        B --> C["memorize (src/everos/service/memorize.py)"]
        C --> D["unprocessed_buffer (SQLite)"]
        D -- "prepare_cells" --> E["AlgoMemCell"]
        
        E -- "UserMemoryPipeline" --> F["EpisodeWriter (src/everos/infra/persistence/markdown.py)"]
        E -- "AgentMemoryPipeline" --> G["AgentCaseWriter (src/everos/infra/persistence/markdown.py)"]
        
        F --> H["episode-YYYY-MM-DD.md"]
        G --> I["agent_case-YYYY-MM-DD.md"]
        
        E -. "UserPipelineStarted (OfflineEngine)" .-> J["extract_atomic_facts (strategies)"]
        J --> K["atomic_fact-YYYY-MM-DD.md"]
    end
```
Sources: `[src/everos/service/memorize.py:1-57]()`, `[src/everos/memory/extract/pipeline/user_memory.py:90-100]()`

## The PromptSlot System

The `PromptSlot` system decouples LLM prompt templates from Python code via YAML files managed by `PromptLoader`.

### Three-Layer Overlay Resolution
1. **Runtime Override** (Layer 3): Passed dynamically at call sites.
2. **App-Level Override** (Layer 2): User-customized templates under `~/.everos/prompt_slots/`.
3. **Package Defaults** (Layer 1): Bundled inside `src/everos/config/prompt_slots/`.

Title: PromptSlot Architecture
```mermaid
graph LR
    subgraph PersistenceDisk["Persistence-Disk"]
        A["src/everos/config/prompt_slots/*.yaml"]
        B["~/.everos/prompt_slots/*.yaml"]
    end

    subgraph ComponentLayer["Component-Layer"]
        C["YamlConfigLoader (src/everos/component/config/loader.py)"]
        D["PromptLoader (src/everos/memory/prompt_slots/loader.py)"]
    end

    subgraph MemoryDomain["Memory-Domain"]
        E["UserMemoryPipeline (src/everos/memory/extract/pipeline/user_memory.py)"]
        F["AgentMemoryPipeline (src/everos/service/memorize.py)"]
    end

    A --> C
    B --> C
    C -- "load" --> D
    D -- "load('episode_extract')" --> E
    D -- "load('agent_case_extract')" --> F
```
Sources: `[src/everos/service/memorize.py:89-93]()`, `[src/everos/memory/extract/pipeline/user_memory.py:102-102]()`

---

# Page: Memory Strategies: User and Agent Memory Types

# Memory Strategies: User and Agent Memory Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/everos/core/persistence/markdown/frontmatter.py](src/everos/core/persistence/markdown/frontmatter.py)
- [src/everos/infra/ome/_dispatch/runner.py](src/everos/infra/ome/_dispatch/runner.py)
- [src/everos/infra/ome/config.py](src/everos/infra/ome/config.py)
- [src/everos/memory/extract/pipeline/user_memory.py](src/everos/memory/extract/pipeline/user_memory.py)
- [src/everos/memory/search/agentic.py](src/everos/memory/search/agentic.py)
- [src/everos/service/memorize.py](src/everos/service/memorize.py)

</details>



The memory extraction pipeline in EverOS transforms raw message streams into structured, searchable memory types through automated offline and in-pipeline extraction strategies. This leaf page provides full technical detail on the per-memory-type extraction strategies (`extract_user_profile`, `extract_atomic_facts`, `extract_foresight`, `extract_agent_case`, `extract_agent_skill`, `trigger_profile_clustering`, `trigger_skill_clustering`, `reflect_episodes`), their underlying domain events (specifically `SkillClusterUpdated`), memory models, and the markdown strong-consistency pattern.

---

## Purpose and Scope

This document specifies how EverOS structures and extracts memory types for users and agents. It covers the data structures backed by YAML frontmatter and Markdown [src/everos/core/persistence/markdown/frontmatter.py:136-163](), domain events coordinating asynchronous execution through the Offline Memory Engine (OME) [src/everos/infra/ome/_dispatch/runner.py:1-18](), and concrete strategy implementations across user and agent tracks [src/everos/service/memorize.py:115-128]().

Sources: [src/everos/core/persistence/markdown/frontmatter.py:136-163](), [src/everos/infra/ome/_dispatch/runner.py:1-18](), [src/everos/service/memorize.py:115-128]()

---

## 1. Memory Models and Data Structures

EverOS defines core memory models, each serving a distinct role in retrieval and reasoning. These models are persisted as Markdown files with YAML frontmatter governed by the L1 schema chassis (`BaseFrontmatter`, `UserScopedFrontmatter`, `AgentScopedFrontmatter`) [src/everos/core/persistence/markdown/frontmatter.py:136-163]().

| Memory Type | Description | Data Structure Highlights | Storage Pattern |
| :--- | :--- | :--- | :--- |
| **Episode** | Narrative summary of a conversation session. | `subject`, `summary`, `content`, `participants`, `parent_type` | Daily-log append |
| **Profile** | Long-term representation of user/group traits. | `explicit_info`, `implicit_traits`, `sources` | Single-file rewrite |
| **Atomic Fact** | Granular, standalone units of information. | `fact`, `timestamp`, `episode_id` | Daily-log append |
| **Foresight** | Temporal predictions or future intentions. | `foresight`, `evidence`, `start_time`, `duration_days` | Daily-log append |
| **Agent Case** | Successful problem-solving trajectories. | `task_intent`, `approach`, `key_insight`, `quality_score` | Daily-log append |
| **Agent Skill** | Reusable procedural knowledge/tools. | `name`, `description`, `confidence`, `maturity_score` | Skill-named directory |

The system partitions memory by `app_id` and `project_id` before the user-visible directories, ensuring strict data isolation [src/everos/memory/strategies/trigger_skill_clustering.py:73-75]() and path safety [src/everos/core/persistence/markdown/frontmatter.py:39-40]().

Sources: [src/everos/core/persistence/markdown/frontmatter.py:136-163](), [src/everos/memory/strategies/trigger_skill_clustering.py:73-75]()

---

## 2. Domain Events and Data Flow

Domain events coordinate asynchronous execution across the Offline Memory Engine (OME) and memory pipelines [src/everos/memory/events.py:1-7](). 

- `UserPipelineStarted`: Fired at the start of user memory extraction per cell [src/everos/memory/events.py:10-17]().
- `AgentPipelineStarted`: Fired at the start of agent memory extraction in agent mode [src/everos/memory/events.py:26-34]().
- `EpisodeExtracted`: Carries episode text and timestamp to enable downstream clustering without polling LanceDB [src/everos/memory/events.py:42-53]().
- `AgentCaseExtracted`: Carries task intent, approach, key insight, and quality score after an agent case markdown entry is written [src/everos/memory/events.py:65-77]().
- `SkillClusterUpdated`: Fired after the agent-case cluster strategy merges a new case into a cluster [src/everos/memory/events.py:110-119](). It carries a snapshot of the triggering case body and its `case_vector` (embedded during clustering), allowing downstream extraction (`extract_agent_skill`) to operate without a LanceDB lookup that could race cascade indexing [src/everos/memory/events.py:114-136]().

Sources: [src/everos/memory/events.py:1-136]()

---

## 3. User Memory Extraction Strategies

User-centric memory focuses on episodic history and evolving profiles, processed via the `UserMemoryPipeline` [src/everos/memory/extract/pipeline/user_memory.py:53-54]().

### `extract_user_profile`
Manages incremental updates to a user's `user.md` profile file, modifying specific traits based on newly processed episodic and factual evidence without rewriting unrelated profile sections.

### `extract_atomic_facts`
Decomposes episodic memory into granular, standalone atomic facts. Pronouns and relative time references are decontextualized into absolute entities and timestamps before being appended daily.

### `extract_foresight`
Identifies forward-looking statements.
- **Per-Sender Extraction**: Invoked once per user sender in a `MemCell` [src/everos/memory/strategies/extract_foresight.py:95-97]().
- **Batched Writes**: Grouped by `owner_id` so each sender's full list is written in a single `append_entries` call [src/everos/memory/strategies/extract_foresight.py:116-121]().
- **Disabled by Default**: Configured with `enabled=False` by default to conserve LLM tokens until downstream search or prompt slots are enabled [src/everos/memory/strategies/extract_foresight.py:76-82](). Filtering specifically targets `ChatMessage` items with role `"user"` [src/everos/memory/strategies/extract_foresight.py:86-92]().

Sources: [src/everos/memory/extract/pipeline/user_memory.py:53-54](), [src/everos/memory/strategies/extract_foresight.py:76-121]()

---

## 4. Agent Memory Extraction Strategies

Agent-centric memory focuses on procedural efficiency, handled via the `AgentMemoryPipeline` [src/everos/service/memorize.py:110-112]().

### `extract_agent_case`
Captures successful agent problem-solving trajectories.
- **Multi-Agent Fan-out**: Collects distinct assistant-side sender IDs in a cell and writes the extracted case body once per agent (scoped by `owner_id`), emitting `AgentCaseExtracted` for each [src/everos/memory/strategies/extract_agent_case.py:79-111]().
- **Data Structure**: Persists `task_intent`, `approach`, and an optional `key_insight`.

### `extract_agent_skill`
Distills or updates an `AgentSkill` per case upon receiving a `SkillClusterUpdated` event.
- **Markdown-First Selection**: Reads existing skills via `AgentSkillReader.list_by_cluster` to ensure strong consistency, bypassing the cascade-lagged LanceDB index for existence checks [src/everos/memory/strategies/extract_agent_skill.py:18-23]().
- **Prompt Bounding**: Caps existing skills at `MAX_SKILLS_IN_PROMPT` (10) and supporting cases at `MAX_SUPPORTING_CASES` (9) [src/everos/memory/strategies/extract_agent_skill.py:104-121]().
- **Skill Renaming Reaping**: Cleans up old directories left behind when an update renames a skill [src/everos/memory/strategies/extract_agent_skill.py:47-49]().

Sources: [src/everos/service/memorize.py:110-112](), [src/everos/memory/strategies/extract_agent_case.py:79-111](), [src/everos/memory/strategies/extract_agent_skill.py:18-121]()

---

## 5. Offline and Clustering Strategies

The Offline Memory Engine (OME) drives evolution and consolidation tasks via the `@offline_strategy` decorator [src/everos/memory/strategies/trigger_skill_clustering.py:43-48]().

### `reflect_episodes`
Consolidates and summarizes fragmented conversation episodes into chronological narrative structures over background reflection cycles.

### `trigger_profile_clustering`
Groups related user profile attributes and episodes into coherent profile clusters.

### `trigger_skill_clustering`
Groups fresh `AgentCases` into clusters.
- **Body-Guard**: Silently no-ops if `EmbeddingCapability` is unavailable [src/everos/memory/strategies/trigger_skill_clustering.py:61-67]().
- **Quality Threshold**: Skips cases where `quality_score < 0.2` [src/everos/memory/strategies/trigger_skill_clustering.py:38-40]().
- **Partition Locking**: Serializes execution per `(app, project, agent)` via `get_partition_lock` to avoid race conditions during cluster reads and updates [src/everos/memory/strategies/trigger_skill_clustering.py:73-75]().
- **Vector Pass-through**: Embeds the task intent and passes `case_vector` through the `SkillClusterUpdated` event, avoiding duplicate embedding operations downstream [src/everos/memory/strategies/trigger_skill_clustering.py:86-93, 142-143]().

Sources: [src/everos/memory/strategies/trigger_skill_clustering.py:38-143]()

---

## 6. Architecture & Data Flow Diagrams

### Natural Language to Code Entity Space: Memory Strategy Execution
This diagram maps natural language ingest boundaries and memory execution paths to their concrete code modules and classes.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RawMsg["RawMessageStream"]
        UserText["UserConversation"]
        AgentText["AgentExecutionTrace"]
    end

    subgraph "CodeEntitySpace"
        Ingest["src.everos.memory.extract.ingest.process"] --> Boundary["src.everos.service._boundary.prepare_cells"]
        Boundary --> UPipe["src.everos.memory.extract.pipeline.UserMemoryPipeline"]
        Boundary --> APipe["src.everos.memory.extract.pipeline.AgentMemoryPipeline"]

        UPipe --> ExtUProf["src.everos.memory.strategies.extract_user_profile"]
        UPipe --> ExtFacts["src.everos.memory.strategies.extract_atomic_facts"]
        UPipe --> ExtFore["src.everos.memory.strategies.extract_foresight"]

        APipe --> ExtCase["src.everos.memory.strategies.extract_agent_case"]
        ExtCase -->|"AgentCaseExtracted"| TrgSkill["src.everos.memory.strategies.trigger_skill_clustering"]
        TrgSkill -->|"SkillClusterUpdated"| ExtSkill["src.everos.memory.strategies.extract_agent_skill"]

        ExtCase --> WriterCase["src.everos.infra.persistence.markdown.AgentCaseWriter"]
        ExtSkill --> WriterSkill["src.everos.infra.persistence.markdown.AgentSkillWriter"]
        TrgSkill --> SqlClust["src.everos.infra.persistence.sqlite.cluster_repo"]
    end

    RawMsg --> Ingest
    UserText --> Ingest
    AgentText --> Ingest
```
Sources: [src/everos/memory/extract/pipeline/user_memory.py:53-80](), [src/everos/service/memorize.py:115-128](), [src/everos/memory/strategies/trigger_skill_clustering.py:43-152]()

### Agent Skill Evolution Detail
Detailed flow showing how event-driven payloads and Markdown reads eliminate cascade indexing races.

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        ACE["src.everos.memory.events.AgentCaseExtracted"] --> TSC["src.everos.memory.strategies.trigger_skill_clustering"]
        TSC -->|"Embed task_intent"| SCU["src.everos.memory.events.SkillClusterUpdated"]
        SCU --> EAS["src.everos.memory.strategies.extract_agent_skill"]

        EAS -->|"Check existence via AgentSkillReader"| MD_Skill["src.everos.infra.persistence.markdown.agent_skill"]
        EAS -->|"Rank top-K if > MAX_SKILLS"| LDB_Rank["src.everos.infra.persistence.index.lance_repo"]
        EAS -->|"Write result"| MD_Skill
    end
```
Sources: [src/everos/memory/strategies/extract_agent_skill.py:18-49](), [src/everos/memory/strategies/trigger_skill_clustering.py:128-144](), [src/everos/memory/events.py:110-136]()

---

## 7. Consistency, Partitioning, and Error Handling

- **Markdown-as-Source-of-Truth**: Markdown files remain authoritative. `AgentSkillReader` handles existence checks to avoid cascade lag corruption [src/everos/memory/strategies/extract_agent_skill.py:18-23]().
- **Partition Locking**: Strategies utilize `get_partition_lock` to prevent race conditions during concurrent modifications [src/everos/memory/strategies/trigger_skill_clustering.py:73-75]().
- **Retries and Resilience**: Strategies specify `max_retries` (2 to 3) to gracefully recover from transient network or LLM issues [src/everos/memory/strategies/extract_agent_case.py:55](), [src/everos/memory/strategies/extract_agent_skill.py:150]().

Sources: [src/everos/memory/strategies/extract_agent_skill.py:18-23](), [src/everos/memory/strategies/trigger_skill_clustering.py:73-75](), [src/everos/memory/strategies/extract_agent_case.py:55]()

---

# Page: Cascade Daemon: Markdown-to-Index Sync

# Cascade Daemon: Markdown-to-Index Sync

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/check_repo_assets.py](scripts/check_repo_assets.py)
- [src/everos/entrypoints/api/routes/cascade.py](src/everos/entrypoints/api/routes/cascade.py)
- [src/everos/entrypoints/cli/commands/cascade.py](src/everos/entrypoints/cli/commands/cascade.py)
- [src/everos/infra/persistence/lancedb/__init__.py](src/everos/infra/persistence/lancedb/__init__.py)
- [src/everos/infra/persistence/sqlite/repos/md_change_state.py](src/everos/infra/persistence/sqlite/repos/md_change_state.py)
- [src/everos/infra/persistence/sqlite/tables/md_change_state.py](src/everos/infra/persistence/sqlite/tables/md_change_state.py)
- [src/everos/memory/cascade/__init__.py](src/everos/memory/cascade/__init__.py)
- [src/everos/memory/cascade/_backfill.py](src/everos/memory/cascade/_backfill.py)
- [src/everos/memory/cascade/orchestrator.py](src/everos/memory/cascade/orchestrator.py)
- [src/everos/memory/cascade/worker.py](src/everos/memory/cascade/worker.py)
- [tests/integration/test_cascade_cli_integration.py](tests/integration/test_cascade_cli_integration.py)
- [tests/unit/test_infra/test_sqlite/test_repos/test_md_change_state.py](tests/unit/test_infra/test_sqlite/test_repos/test_md_change_state.py)
- [tests/unit/test_memory/test_cascade/test_backfill_optimize.py](tests/unit/test_memory/test_cascade/test_backfill_optimize.py)
- [tests/unit/test_memory/test_cascade/test_handler_agent_case.py](tests/unit/test_memory/test_cascade/test_handler_agent_case.py)
- [tests/unit/test_memory/test_cascade/test_orchestrator.py](tests/unit/test_memory/test_cascade/test_orchestrator.py)
- [tests/unit/test_memory/test_cascade/test_scanner_unit.py](tests/unit/test_memory/test_cascade/test_scanner_unit.py)
- [tests/unit/test_memory/test_cascade/test_worker.py](tests/unit/test_memory/test_cascade/test_worker.py)
- [tests/unit/test_scripts/test_check_repo_assets.py](tests/unit/test_scripts/test_check_repo_assets.py)
- [use-cases/claude-code-plugin/dashboard/dashboard-preview.html](use-cases/claude-code-plugin/dashboard/dashboard-preview.html)
- [use-cases/claude-code-plugin/dashboard/dashboard.html](use-cases/claude-code-plugin/dashboard/dashboard.html)

</details>



## Purpose and Scope

The Cascade Daemon is the background synchronization subsystem responsible for maintaining strict consistency between the Markdown "Source of Truth" files and the derived index (LanceDB/Milvus vector and FTS indexes). In EverOS, entrypoints and service layers only write to Markdown files and the SQLite state table; the cascade daemon is the **sole** writer of the derived vector/FTS indices [docs/cascade_runbook.md:3-5](). 

This page covers the architecture of the watcher, scanner, and worker (`claim_pending_batch`), the orchestrator, reconciler, registry, per-type handlers, the `md_change_state` SQLite table, operational runbooks (`status`/`sync`/`fix`/`backfill`/`rebuild`), as well as hardening mechanisms like 60-second LanceDB deadlines, `VectorStoreBusyError`, supervised loops with escalating backoff, and independent maintenance beats (optimize, prune, rebuild), alongside health verdicts and reasons.

Sources: [docs/cascade_runbook.md:3-5](), [src/everos/memory/cascade/__init__.py:1-6]()

---

## Architecture and Subsystem Components

The cascade subsystem consists of three independent loops that coordinate through the `md_change_state` SQLite table [docs/cascade_runbook.md:20-30]() and dispatch changes to per-type handlers managed by a centralized registry [src/everos/memory/cascade/registry.py:27]().

| Component | Role | Implementation |
| :--- | :--- | :--- |
| **Watcher** | Listens for realtime filesystem events using `watchdog` (sync thread) to flag immediate edits. | `CascadeWatcher` [src/everos/memory/cascade/watcher.py:169-170]() |
| **Scanner** | Performs a periodic walk (`scan_interval_seconds`, default 30s) to catch modifications missed by the watcher. | `CascadeScanner` [src/everos/memory/cascade/scanner.py:28]() |
| **Worker** | Polls the SQLite queue using `claim_pending_batch` and dispatches rows to corresponding handlers. | `CascadeWorker` [src/everos/memory/cascade/worker.py:1-52]() |
| **Orchestrator** | Coordinates lifespan startup/shutdown, startup orphan recovery, and metrics summarization. | `CascadeOrchestrator` [src/everos/memory/cascade/orchestrator.py:113-150]() |
| **Registry** | Maps memory types (e.g. `episode`, `agent_case`, `knowledge_topic`) to type-specific sync handlers. | `build_handlers` [src/everos/memory/cascade/registry.py:27]() |

### Data Flow: Natural Language to Derived Index Space

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        MarkdownFiles["MarkdownFiles[.md]"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        CascadeWatcher["CascadeWatcher"]
        CascadeScanner["CascadeScanner"]
        CascadeWorker["CascadeWorker"]
        SqliteTable[("SQLite:md_change_state")]
        HandlerImpl["HandlerImplementations"]
        LanceDbTables[("LanceDB:BaseLanceTable")]
    end

    MarkdownFiles -- "inotify_events" --> CascadeWatcher
    MarkdownFiles -- "periodic_walk" --> CascadeScanner
    CascadeWatcher -- "md_change_state_repo.upsert" --> SqliteTable
    CascadeScanner -- "md_change_state_repo.upsert" --> SqliteTable
    
    SqliteTable -- "claim_pending_batch" --> CascadeWorker
    CascadeWorker -- "dispatch" --> HandlerImpl
    HandlerImpl -- "upsert_or_delete" --> LanceDbTables
    CascadeWorker -- "mark_done_or_mark_failed" --> SqliteTable
```
Sources: [docs/cascade_runbook.md:22-26](), [src/everos/memory/cascade/worker.py:6-20](), [src/everos/infra/persistence/sqlite/repos/md_change_state.py:87-102]()

---

## The md_change_state SQLite Table and Queue Management

The `MdChangeState` table acts as the synchronization queue and state machine for the daemon [src/everos/infra/persistence/sqlite/tables/md_change_state.py:23-31](). It tracks the Log Sequence Number (LSN), file mtime, and processing status of every Markdown file.

*   **States**: Rows transition through `pending` → `processing` → `done` or `failed` [src/everos/infra/persistence/sqlite/tables/md_change_state.py:88-97]().
*   **Retry Logic**: The worker supports up to `max_retry` (default 3) inline retries for transient `ExternalServiceError` [src/everos/memory/cascade/worker.py:75-76](). Total retries across scanner re-enqueue cycles are capped by `_MAX_TOTAL_RETRIES=12` [src/everos/memory/cascade/worker.py:126]().
*   **Orphan Recovery**: On startup, `CascadeOrchestrator` invokes `md_change_state_repo.recover_orphan_processing()` to reset any rows stuck in `processing` (due to an unclean prior shutdown) back to `pending` [src/everos/memory/cascade/orchestrator.py:157-161]().

Sources: [src/everos/infra/persistence/sqlite/tables/md_change_state.py:23-118](), [src/everos/memory/cascade/worker.py:126-135](), [src/everos/memory/cascade/orchestrator.py:154-175]()

---

## Reconciler, Registry, and Per-Type Handlers

The daemon relies on a reconciler component integrated into `CascadeScanner` to compare filesystem state against SQLite records, and a registry to bind memory kinds to concrete handlers [src/everos/memory/cascade/registry.py:27]().

*   **Reconciler**: Detects added, modified, and deleted Markdown files, creating or updating records in `md_change_state`.
*   **Registry**: `build_handlers()` maps strings such as `episode`, `atomic_fact`, `foresight`, `agent_case`, `agent_skill`, `user_profile`, and `knowledge_topic` to handler implementations [src/everos/memory/cascade/registry.py:27]().
*   **Per-Type Handlers**: Each handler implements `handle_added_or_modified(md_path)` and `handle_deleted(md_path)` [src/everos/memory/cascade/handlers/__init__.py]() to parse frontmatter/sections, compute optional embeddings, and perform upserts or deletions against the respective LanceDB table.

Sources: [src/everos/memory/cascade/registry.py:1-50](), [src/everos/memory/cascade/scanner.py:1-100]()

---

## Tiered Capability, Schema v2, and Backfill

EverOS enforces a tiered capability model where `[embedding]` and `[rerank]` are treated as optional soft dependencies.

*   **LanceDB Schema v2**: Business tables (e.g., `Episode`, `KnowledgeTopic`) support nullable vector fields (`vector: Vector | None`) allowing indexing even when embedding providers are offline [src/everos/infra/persistence/lancedb/__init__.py:147-150]().
*   **Tier-1 Sync**: If embedding is unavailable, handlers write rows to LanceDB without vectors, enabling keyword-only search [tests/unit/test_memory/test_cascade/test_handler_agent_case.py:200-203]().
*   **Backfill Command**: The `everos cascade backfill` command executes a three-phase migration process to upgrade Tier-1 rows to Tier-2 once an embedding provider is configured:
    1. `vectors`: Generates embeddings for rows where `vector IS NULL` [src/everos/memory/cascade/_backfill.py:12]().
    2. `clusters`: Triggers profile clustering once vectors are present [src/everos/memory/cascade/_backfill.py:13]().
    3. `skills`: Triggers skill extraction and refinement [src/everos/memory/cascade/_backfill.py:14]().

Sources: [src/everos/infra/persistence/lancedb/__init__.py:147-160](), [tests/unit/test_memory/test_cascade/test_handler_agent_case.py:200-210](), [src/everos/memory/cascade/_backfill.py:1-15]()

---

## Worker Hardening, Deadlines, and Maintenance Beats

The cascade worker incorporates robust operational safeguards and non-blocking maintenance tasks:

*   **Operation Deadlines**: A 180-second timeout (`_MAINTENANCE_TASK_TIMEOUT_SECONDS`) bounds monolithic compact or prune operations [src/everos/memory/cascade/worker.py:137-143]().
*   **Independent Maintenance Beats**:
    *   **Optimize Beat**: Runs every `optimize_heartbeat_seconds` (default 60s) to perform lock-free compaction of the unindexed tail [src/everos/memory/cascade/worker.py:101]().
    *   **Prune Beat**: Executes write-locked cleanups of old versions and "husk" (empty) index directories [src/everos/memory/cascade/worker.py:115-125]().
    *   **Rebuild Beat**: Runs a periodic full index rebuild (`drop_index + create_index`) every 12 hours to bound active segment growth [src/everos/memory/cascade/worker.py:45-51]().
*   **Supervised Loops**: Background tasks utilize escalating backoff. If cumulative retry budgets or consecutive error thresholds are breached, health reporting flags degradation.

Sources: [src/everos/memory/cascade/worker.py:33-143](), [src/everos/memory/cascade/orchestrator.py:73-110]()

---

## Quiesce Endpoint and Shutdown Drain

To prevent race conditions during read-heavy phases or benchmarks where file versions might be pruned mid-read, the API exposes `POST /api/v1/cascade/quiesce` [src/everos/entrypoints/api/routes/cascade.py:71-121]().

*   **Quiesce Flow**:
    1. Drains the projection queue completely via `sync_once()`.
    2. Stops the background watcher, scanner, and worker tasks [src/everos/entrypoints/api/routes/cascade.py:98-99]().
    3. Returns a `QuiesceResponse` indicating pending row status, drained counts, and whether quiescing succeeded [src/everos/entrypoints/api/routes/cascade.py:49-70]().

Sources: [src/everos/entrypoints/api/routes/cascade.py:1-121]()

---

## Health Reasons and Operational Runbook

### Health Verdicts
`CascadeHealth` evaluates operational stability through boolean `healthy` and a `reasons` list [src/everos/memory/cascade/orchestrator.py:43-71](). Permanent file-level parsing errors are tracked separately in `failed_permanent` and do not flip the operational health to false, avoiding false-positive alerts on data quality backlogs [src/everos/memory/cascade/orchestrator.py:52-57]().

### Operational Runbook
Operators manage the cascade subsystem using the Typer-based CLI commands [docs/cascade_runbook.md:32-162]() defined in `src/everos/entrypoints/cli/commands/cascade.py`.

| Command | Purpose |
| :--- | :--- |
| `everos cascade status` | Prints queue lag, pending counts, and failed rows breakdown [docs/cascade_runbook.md:32-44](). |
| `everos cascade sync [PATH]` | Performs a one-shot replay/drain of the queue or a specific file path [docs/cascade_runbook.md:106-116](). |
| `everos cascade fix --apply` | Resets `retry_count` and re-enqueues `retryable=TRUE` failed rows [docs/cascade_runbook.md:88-101](). |
| `everos cascade rebuild` | Drops business LanceDB tables and re-indexes all state from Markdown [docs/cascade_runbook.md:124-138](). |

Sources: [docs/cascade_runbook.md:32-162](), [src/everos/entrypoints/cli/commands/cascade.py:27](), [src/everos/memory/cascade/orchestrator.py:43-71]()

---

## Code Entity Mapping

```mermaid
classDiagram
    class CascadeOrchestrator {
        +start()
        +stop()
        +health()
        -_watcher: CascadeWatcher
        -_scanner: CascadeScanner
        -_worker: CascadeWorker
    }
    class CascadeWorker {
        +drain_once()
        -_schedule_optimize(kind)
        -_rebuild_loop()
        -_optimizer_states: dict
    }
    class Handler {
        <<interface>>
        +handle_added_or_modified(md_path)
        +handle_deleted(md_path)
    }
    class md_change_state_repo {
        +upsert(md_path, kind, change_type, mtime)
        +claim_pending_batch(limit)
        +mark_done(md_path)
        +mark_failed(md_path, retryable, error)
        +recover_orphan_processing()
    }
    class BaseLanceTable {
        +TABLE_NAME: str
        +BM25_FIELDS: list
        +ensure_fts_indexes(table)
    }

    CascadeOrchestrator *-- CascadeWorker
    CascadeOrchestrator *-- CascadeScanner
    CascadeWorker ..> Handler : "dispatches_to"
    CascadeOrchestrator ..> md_change_state_repo : "startup_recovery"
    CascadeWorker ..> md_change_state_repo : "claims_batch"
    Handler ..> BaseLanceTable : "upserts_to"
```
Sources: [src/everos/memory/cascade/orchestrator.py:113-150](), [src/everos/memory/cascade/worker.py:1-52](), [src/everos/infra/persistence/sqlite/repos/md_change_state.py:87-102](), [src/everos/core/persistence/lancedb/base.py:44-52]()

---

# Page: OME: Offline Memory Engine

# OME: Offline Memory Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/everos/config/default_ome.toml](src/everos/config/default_ome.toml)
- [src/everos/core/persistence/__init__.py](src/everos/core/persistence/__init__.py)
- [src/everos/core/persistence/markdown/__init__.py](src/everos/core/persistence/markdown/__init__.py)
- [src/everos/core/persistence/markdown/frontmatter.py](src/everos/core/persistence/markdown/frontmatter.py)
- [src/everos/core/persistence/markdown/path_safety.py](src/everos/core/persistence/markdown/path_safety.py)
- [src/everos/entrypoints/api/routes/ome.py](src/everos/entrypoints/api/routes/ome.py)
- [src/everos/infra/ome/_dispatch/runner.py](src/everos/infra/ome/_dispatch/runner.py)
- [src/everos/infra/ome/config.py](src/everos/infra/ome/config.py)
- [src/everos/infra/ome/engine.py](src/everos/infra/ome/engine.py)
- [src/everos/memory/reflection/orchestrator.py](src/everos/memory/reflection/orchestrator.py)
- [src/everos/memory/search/agentic_agent.py](src/everos/memory/search/agentic_agent.py)
- [src/everos/memory/search/callbacks.py](src/everos/memory/search/callbacks.py)
- [tests/unit/test_infra/test_ome/test_engine.py](tests/unit/test_infra/test_ome/test_engine.py)
- [tests/unit/test_infra/test_ome/test_runner.py](tests/unit/test_infra/test_ome/test_runner.py)
- [tests/unit/test_memory/test_ome_run_timeout.py](tests/unit/test_memory/test_ome_run_timeout.py)

</details>



The **Offline Memory Engine (OME)** is the isolated background task scheduler and execution orchestrator of EverOS. Its primary purpose is to handle long-running, resource-intensive memory evolution tasks—such as profile clustering, atomic fact extraction, episode consolidation, and background reflection—without blocking the primary request-response lifecycle of the HTTP memory services [src/everos/infra/ome/engine.py:1-6]().

---

## 1. Strict Isolation Rule and Architecture

To prevent circular dependencies and maintain clean separation of concerns, the OME subsystem enforces a strict architectural boundary known as the **Strict Isolation Rule** [src/everos/infra/ome/engine.py:1-49]().

*   **No Upstream Dependencies**: The OME core package (`src/everos/infra/ome/`) is designed as a standalone infrastructure utility. It is strictly forbidden to import persistence adapters, memory domain modules, service layer orchestration, or entrypoint routers from within the OME core [src/everos/infra/ome/engine.py:1-49]().
*   **Single-Process Invariant**: Concurrency safety across processes is managed via a file lock on `<jobstore_path>.lock` using `portalocker`. This guarantees that at most one `OfflineEngine` instance can bind to a given OME jobstore at any time [src/everos/infra/ome/engine.py:177-179]().
*   **Engine Guard Decorator**: The `_refuse_inside_strategy` decorator checks `_CURRENT_STRATEGY` ContextVars to ensure strategy code cannot call engine methods (like `engine.emit()`) directly, enforcing that all strategy event emissions flow exclusively through the declared execution context contract [src/everos/infra/ome/engine.py:55-86]().

**OME Architecture Mapping**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL1["'Execute Strategy on Schedule'"]
        NL2["'Ensure Single Engine Instance'"]
        NL3["'Prevent Strategy Direct Mutation'"]
    end

    subgraph "Code_Entity_Space_(everos.infra.ome)"
        ENG["OfflineEngine (engine.py)"]
        LK["portalocker Lock (engine.py)"]
        G_GUARD["_refuse_inside_strategy (engine.py)"]
        REG["StrategyRegistry (registry.py)"]
    end

    NL1 --> ENG
    NL2 --> LK
    NL3 --> G_GUARD
    ENG --> REG
```

Sources: [src/everos/infra/ome/engine.py:1-86](), [src/everos/infra/ome/engine.py:177-179]()

---

## 2. Background Loops and Job Stores

The OME engine coordinates scheduled workflows, crash recovery, configuration hot-reloading, and idle scanning using APScheduler alongside an asynchronous SQLite persistence engine [src/everos/infra/ome/engine.py:1-30]().

*   **Job Store Separation**: OME maintains two distinct SQLite stores. `jobstore_path` stores internal OME states (run records, counter stores, idle records), while `aps_jobstore_path` stores APScheduler jobs in a sibling file (`<stem>.aps.db`). This separation ensures that APS's synchronous SQLAlchemy writer never contends with OME's asynchronous `aiosqlite` writer for the same SQLite file lock [src/everos/infra/ome/config.py:116-129]().
*   **Crash Recovery**: On engine startup, `scan_and_resume` scans the run store for tasks left in the `RUNNING` state due to a sudden host process crash and re-enqueues them automatically [src/everos/infra/ome/_background/crash_recovery.py:1](), [src/everos/infra/ome/engine.py:29-29]().
*   **Idle Scanner**: The `IdleScanner` background loop monitors system quietness against configured `idle_seconds` thresholds, firing idle ticks when activity ceases [src/everos/infra/ome/_background/idle_scanner.py:1](), [src/everos/infra/ome/engine.py:30-30]().
*   **Config Reloader**: The `ConfigReloader` background watch mechanism monitors `ome.toml` changes, hot-reloading schedule adjustments and strategy overrides at runtime within ~2 seconds [src/everos/infra/ome/_background/config_reloader.py:1](), [src/everos/infra/ome/engine.py:28-28]().

Sources: [src/everos/infra/ome/engine.py:28-30](), [src/everos/infra/ome/config.py:116-129](), [src/everos/infra/ome/_background/crash_recovery.py:1](), [src/everos/infra/ome/_background/idle_scanner.py:1]()

---

## 3. Triggers, Decorators, and `ome.toml` Hot-Reload

Strategies are registered via the `@offline_strategy` decorator and managed through configuration definitions [src/everos/infra/ome/decorator.py:1](), [src/everos/infra/ome/config.py:33-51]().

*   **Trigger Types**: OME supports three core trigger types:
    1.  `Cron`: Executes via cron expressions (e.g., `0 2 * * 1`) using APScheduler's `CronTrigger` [src/everos/infra/ome/triggers.py:1-48](), [src/everos/infra/ome/engine.py:22-22]().
    2.  `Idle`: Triggers after a specified period of inactivity via `IdleScanner` [src/everos/infra/ome/triggers.py:1-48](), [src/everos/infra/ome/engine.py:30-30]().
    3.  `Immediate`: Fires immediately upon event emission on the OME event bus, supporting event chaining [src/everos/infra/ome/triggers.py:1-48]().
*   **Configuration Schema (`ome.toml`)**: Strategy settings can be overridden via `TomlRoot` and `StrategyOverride` schemas, which strictly forbid extra keys to cause startup validation failures (`StartupValidationError`) rather than silent ingestion errors [src/everos/infra/ome/config.py:33-110]().

**Strategy Execution Data Flow**
```mermaid
graph LR
    subgraph "Triggers"
        CRON["CronTrigger"]
        IDLE["IdleScanner"]
        MAN["ManualTick (API)"]
    end

    subgraph "Engine"
        ENG["OfflineEngine (engine.py)"]
        DIS["EventDispatcher (dispatcher.py)"]
        RUN["Runner (runner.py)"]
    end

    subgraph "Target"
        STRAT["@offline_strategy"]
    end

    CRON --> ENG
    IDLE --> ENG
    MAN --> ENG
    ENG --> DIS
    DIS --> RUN
    RUN --> STRAT
```

Sources: [src/everos/infra/ome/engine.py:22-30](), [src/everos/infra/ome/config.py:33-110](), [src/everos/infra/ome/triggers.py:1-48]()

---

## 4. Dispatch Runner, Context, and Run Timeouts

The `Runner` drives individual strategy invocations through an attempt-level lifecycle (`RUNNING → SUCCESS / FAILED / DEAD_LETTER`) [src/everos/infra/ome/_dispatch/runner.py:1-5]().

*   **Semaphore Management & Backoff**: The engine semaphore `engine_sem` (`max_concurrent_runs`) is held *per attempt*, not across the entire retry backoff chain. When an attempt fails, the runner releases the concurrency slot during `asyncio.sleep` backoff. This prevents failing strategies from parking execution slots and starving healthy background tasks [src/everos/infra/ome/_dispatch/runner.py:125-135]().
*   **Backoff with Jitter**: Retries calculate sleep duration as `base * 2**(attempt-1)`, capped at `retry_backoff_cap_seconds`, with uniform jitter up to `retry_jitter_seconds` [src/everos/infra/ome/_dispatch/runner.py:166-182]().
*   **Run Timeouts**: A wall-clock ceiling (`run_timeout_seconds`, defaulting to 1800 seconds) prevents orphaned coroutines parked on un-deadlined awaits from leaking concurrency slots indefinitely [src/everos/infra/ome/config.py:143-164](). Timeouts raise a catchable `TimeoutError`, allowing the runner to mark the attempt as failed rather than abandoning the record in `RUNNING` [tests/unit/test_memory/test_ome_run_timeout.py:59-93]().
*   **Strategy Context & Contracts**: The `_RunCtx` implementation enforces the `StrategyContext` protocol. Calling `await ctx.emit(event)` validates that `event` type matches the strategy's declared `emits=[...]` contract, raising `EmitNotDeclaredError` otherwise [src/everos/infra/ome/_dispatch/runner.py:48-79]().

Sources: [src/everos/infra/ome/_dispatch/runner.py:1-182](), [src/everos/infra/ome/config.py:143-164](), [tests/unit/test_memory/test_ome_run_timeout.py:59-93]()

---

## 5. Persistence and Stores

OME encapsulates its operational data inside dedicated SQLite repository stores managed via `OMEStorage` [src/everos/infra/ome/_stores/storage.py:1-20]().

*   **`RunRecordStore`**: Tracks historical execution records, statuses, attempt counts, and error payloads for every strategy run [src/everos/infra/ome/_stores/run_record.py:1-15]().
*   **`IdleStore`**: Persists last-seen activity timestamps to coordinate idle triggers across process restarts [src/everos/infra/ome/_stores/idle.py:1-10]().
*   **`CounterStore`**: Manages event frequency thresholds and cooldown periods for counter-gated strategy executions [src/everos/infra/ome/_stores/counter.py:1]().

Sources: [src/everos/infra/ome/_stores/storage.py:1-20](), [src/everos/infra/ome/_stores/run_record.py:1-15](), [src/everos/infra/ome/_stores/idle.py:1-10]()

---

## 6. REST API: `POST /api/v2/ome/trigger`

Administrators and external systems can invoke strategies manually using the HTTP trigger endpoint [src/everos/entrypoints/api/routes/ome.py:1-85]().

*   **Request Schema (`TriggerRequest`)**: Accepts `name` (strategy name), `timeout` (float seconds, default 120.0), and `force` (bool to override enabled/gate checks) [src/everos/entrypoints/api/routes/ome.py:27-33]().
*   **Response Schema (`TriggerResponse`)**: Distinguishes three distinct outcomes in its `status` field:
    *   `ok`: Strategy dispatched successfully, and all runs settled within the timeout window [src/everos/entrypoints/api/routes/ome.py:47-53]().
    *   `timeout`: Dispatched, but execution did not quiesce before `timeout` [src/everos/entrypoints/api/routes/ome.py:54-57]().
    *   `not_dispatched`: No strategy executed because it was blocked by dispatch gates (e.g., `enabled=false` without `force=true`) [src/everos/entrypoints/api/routes/ome.py:57-61]().
*   **Runs Field**: The `runs` attribute provides a list of `RunSummary` items detailing every attempt's `run_id`, terminal status (`success`, `failed`, `dead_letter`, `crashed`), and any associated `error` string [src/everos/entrypoints/api/routes/ome.py:35-76]().

Sources: [src/everos/entrypoints/api/routes/ome.py:27-111]()

---

# Page: Reflection: Episode Consolidation

# Reflection: Episode Consolidation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/rules/module-docstring.md](.claude/rules/module-docstring.md)
- [QUICKSTART.md](QUICKSTART.md)
- [docs/how-memory-works.md](docs/how-memory-works.md)
- [docs/knowledge.md](docs/knowledge.md)
- [docs/reflection.md](docs/reflection.md)
- [src/everos/infra/ome/engine.py](src/everos/infra/ome/engine.py)
- [src/everos/memory/reflection/orchestrator.py](src/everos/memory/reflection/orchestrator.py)
- [src/everos/memory/search/agentic_agent.py](src/everos/memory/search/agentic_agent.py)
- [src/everos/memory/search/callbacks.py](src/everos/memory/search/callbacks.py)
- [tests/unit/test_infra/test_ome/test_engine.py](tests/unit/test_infra/test_ome/test_engine.py)
- [tests/unit/test_infra/test_ome/test_runner.py](tests/unit/test_infra/test_ome/test_runner.py)

</details>



Reflection is an offline memory self-improvement subsystem designed to combat memory fragmentation by periodically consolidating scattered conversation fragments into a single, chronologically-organized narrative [docs/reflection.md:3-9](). Operating within the **Offline Memory Engine (OME)**, it executes a **Select → Merge → Re-extract → Deprecate** pipeline to ensure memory becomes more accurate and compact over time [src/everos/memory/reflection/orchestrator.py:1-9]().

## System Architecture

The Reflection subsystem is managed by `ReflectionOrchestrator` [src/everos/memory/reflection/orchestrator.py:59-59](). It is triggered by the OME (orchestrated by `OfflineEngine`), typically via a weekly cron schedule (defaulting to Mondays at 02:00) or a manual trigger [docs/reflection.md:31-35](), [src/everos/infra/ome/engine.py:1-6](). The orchestrator acts as a bridge between the algorithm-side synthesis (`everalgo`) and the EverOS persistence layer [src/everos/memory/reflection/orchestrator.py:75-92]().

### Reflection Pipeline Data Flow

This diagram maps the transition from fragmented conversational episodes to a consolidated narrative, associating natural language concepts with specific code entities.

**Reflection Pipeline Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        E1["FragmentedEpisodeA"]
        E2["FragmentedEpisodeB"]
        CE["ConsolidatedNarrative"]
    end

    subgraph "CodeEntitySpace"
        OME["engine.py:OfflineEngine"]
        RO["orchestrator.py:ReflectionOrchestrator"]
        REF["everalgo:EpisodeReflector"]
        MW["markdown.py:EpisodeWriter"]
        RR["sqlite:reflection_report"]
        LDB["lancedb:episode"]
        AF["lancedb:atomic_fact"]
    end

    E1 & E2 --> OME
    OME -->|"reflect_episodes"| RO
    RO -->|"areflect"| REF
    REF --> CE
    CE -->|"write_episode"| MW
    RO -->|"mark_deprecated"| LDB
    RO -->|"update_parent_id"| AF
    RO -->|"record_success"| RR
```
Sources: [src/everos/memory/reflection/orchestrator.py:1-9](), [src/everos/memory/reflection/orchestrator.py:59-93](), [docs/reflection.md:87-98](), [src/everos/infra/ome/engine.py:41-49]()

## The Consolidation Pipeline

The `ReflectionOrchestrator` drives the consolidation of fragmented clusters for a single owner scope [src/everos/memory/reflection/orchestrator.py:94-103]().

1. **Select**: The system identifies candidate clusters using `_select_candidates` [src/everos/memory/reflection/orchestrator.py:113-118](). It targets unreflected clusters with ≥ 2 members or previously reflected clusters that have received new members [docs/reflection.md:118-120]().
2. **Merge**: The orchestrator calls `self._reflector.areflect()` (an LLM-based synthesis) to merge episodes in chronological order, resolving contradictions by keeping the latest state [docs/reflection.md:121-126](), [src/everos/memory/reflection/orchestrator.py:69-78]().
3. **Re-extract**: The merged narrative is persisted to a Markdown daily-log via `EpisodeWriter` [src/everos/memory/reflection/orchestrator.py:67-75](). The orchestrator then triggers atomic fact re-extraction, ensuring derived facts match the consolidated narrative [src/everos/memory/reflection/orchestrator.py:36-37](), [docs/reflection.md:127-128]().
4. **Deprecate**: Replaced original episodes and their atomic facts are marked with `deprecated_by` pointing to the new narrative ID [docs/reflection.md:129-131]().

Sources: [src/everos/memory/reflection/orchestrator.py:1-9](), [docs/reflection.md:113-132]()

### Data Structures and Persistence

Reflection relies on Markdown as the single source of truth, while using SQLite and LanceDB for state and retrieval indexing [docs/reflection.md:150-157]().

| Entity | Storage Location | Purpose |
| :--- | :--- | :--- |
| **Reflection Report** | `sqlite` (Table: `reflection_report`) | Audit log of consolidated clusters, member counts, and generated IDs [src/everos/memory/reflection/orchestrator.py:68-76](). |
| **Cluster Metadata** | `sqlite` (Table: `cluster`) | Tracks semantic groups of episodes; used to identify candidates for reflection [src/everos/memory/reflection/orchestrator.py:64-72](). |
| **Frontmatter Marker** | Markdown YAML | The new episode uses `parent_type: cluster` and `parent_id` to mark its origin [docs/reflection.md:162-168](). |
| **Deprecation Marker** | Markdown YAML | Replaced episodes receive deprecation metadata in their frontmatter [docs/reflection.md:180-184](). |

Sources: [src/everos/memory/reflection/orchestrator.py:59-93](), [docs/reflection.md:150-184]()

## Operational Guidance

### Enabling via ome.toml
Reflection is disabled by default. It must be enabled in the memory root's `ome.toml` file [docs/reflection.md:24-29]().

```toml
[strategies.reflect_episodes]
enabled = true
cron = "0 2 * * 1"  # Optional: Default is weekly (Monday 02:00)
```
Sources: [docs/reflection.md:26-39](), [src/everos/infra/ome/engine.py:41-49]()

### Manual Triggering
Users can manually trigger a reflection run via the HTTP API to inspect results without waiting for the cron schedule [docs/reflection.md:82-84](). The trigger endpoint processes strategy invocation requests and records execution outcomes [src/everos/infra/ome/engine.py:1-6]().

```bash
curl -X POST http://localhost:8000/api/v2/ome/trigger \
  -H "Content-Type: application/json" \
  -d '{"strategy_name": "reflect_episodes"}'
```
Sources: [docs/reflection.md:82-84](), [src/everos/infra/ome/engine.py:1-6]()

### Implementation Class Diagram

This diagram bridges the abstract offline memory engine architecture with concrete Python classes in the codebase.

**Reflection Class Relationships**
```mermaid
classDiagram
    class ReflectionOrchestrator {
        -cluster_repo
        -episode_store
        -episode_writer
        -reflector
        +run(ctx, owner_id)
        -_select_candidates()
        -_process_cluster()
    }
    class OfflineEngine {
        -config
        -jobstore
        +emit(event)
        +start()
        +register(strategy)
    }
    class StrategyContext {
        +emit(event)
        +wait_for(event_type)
    }
    OfflineEngine ..> ReflectionOrchestrator : "triggers reflect_episodes"
    ReflectionOrchestrator ..> StrategyContext : "uses for re-extraction wait"
    ReflectionOrchestrator --> EpisodeWriter : "persists merged md"
```
Sources: [src/everos/memory/reflection/orchestrator.py:59-93](), [src/everos/infra/ome/engine.py:41-49](), [src/everos/infra/ome/context.py:1-15]()

### Operational Constraints
* **Throughput**: Reflection is limited to `_MAX_CLUSTERS_PER_RUN = 10` clusters per cycle to avoid excessive resource consumption [src/everos/memory/reflection/orchestrator.py:41-41]().
* **Timeouts**: The orchestrator waits up to 120 seconds for re-extraction events to propagate before timing out a cluster process [src/everos/memory/reflection/orchestrator.py:42-42]().
* **Concurrency**: Uses `get_partition_lock` to prevent concurrent modification of the same owner's memory files [src/everos/memory/reflection/orchestrator.py:36-36]().
* **Capability Guard**: Reflection requires both `[llm]` and `[embedding]` providers. If a provider is unavailable, the affected clusters are skipped and logged [docs/reflection.md:12-17](), [src/everos/memory/reflection/orchestrator.py:105-112]().
* **Retries**: OME strategy runs use exponential backoff with jitter; the engine semaphore is released during backoff sleep to prevent deadlocks [src/everos/infra/ome/engine.py:1-49]().

Sources: [src/everos/memory/reflection/orchestrator.py:36-42](), [src/everos/memory/reflection/orchestrator.py:105-112](), [docs/reflection.md:10-17](), [src/everos/infra/ome/engine.py:1-49]()

---

# Page: Multimodal Memory

# Multimodal Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/configuration.md](docs/configuration.md)
- [docs/multimodal.md](docs/multimodal.md)

</details>



## Purpose and Scope
This page details how EverOS ingests, parses, normalizes, and indexes non-text content—including images, PDFs, audio, office documents, HTML, and email. It covers the optional `everalgo-parser` dependency, the multimodal parser module, the normalization layer, supported payload formats (`uri` vs `base64`), the independent `[multimodal]` LLM configuration, the LibreOffice headless rendering requirement, and how parsed assets flow into the standard memory extraction pipeline.

Sources: [docs/multimodal.md:3-8](), [src/everos/config/default.toml:61-74]()

---

## Architecture and Data Flow

EverOS treats non-text assets as first-class citizens by passing them through a dedicated multimodal LLM before they ever touch the core extraction logic [docs/multimodal.md:3-8](). Raw binary payloads are translated into structured text representations, and the original binary streams are discarded to maintain a lean storage footprint [docs/multimodal.md:57-60]().

### System Architecture: Natural Language to Code Entity Space

The following diagram maps the logical data flow from the HTTP entrypoint down through the multimodal parser and into the SQLite message buffer and extraction pipelines, highlighting specific codebase modules and classes.

**Multimodal Data Pipeline**
```mermaid
graph TD
    subgraph "Entrypoint_Space"
        API["PostApiV2MemoryAdd (app.py)"]
    end

    subgraph "Multimodal_Normalization_Layer"
        MM_MGR["MultimodalManager (multimodal.py)"]
        PARSER_AVAIL["ParserAvailability (availability.py)"]
        PARSER_ENRICH["ParserEnricher (enrich.py)"]
        PARSER_MAP["ParserMapper (mapping.py)"]
    end

    subgraph "External_Dependencies"
        LIBRE["LibreOffice soffice"]
        MLLM["Multimodal LLM (MultimodalSettings)"]
    end

    subgraph "Memory_Domain_Space"
        INGEST["IngestService (ingest.py)"]
        BUFFER["unprocessed_buffer (system.db)"]
        PIPELINE["UserMemoryPipeline (user_memory.py)"]
    end

    API --> INGEST
    INGEST --> MM_MGR
    MM_MGR --> PARSER_AVAIL
    PARSER_AVAIL -- "If_extra_installed" --> PARSER_ENRICH
    PARSER_ENRICH -- "Office_Docs" --> LIBRE
    PARSER_ENRICH -- "Images/PDF/Audio" --> MLLM
    PARSER_ENRICH --> PARSER_MAP
    PARSER_MAP --> INGEST
    INGEST --> BUFFER
    BUFFER --> PIPELINE
```
Sources: [docs/multimodal.md:31-48](), [src/everos/config/settings.py:137-164]()

---

## Prerequisites and Configuration

### The `everalgo-parser` Optional Extra
Multimodal parsing relies on the optional `everalgo-parser` package so that base installations remain lightweight [docs/multimodal.md:64-67](). 
* **Installation**: `uv pip install 'everos[multimodal]'` [docs/multimodal.md:69-71]().
* **SVG Support**: Pulls in `everalgo-parser[svg]` along with `cairosvg` for vector rendering [docs/multimodal.md:71-74]().

Sources: [docs/multimodal.md:64-74]()

### Multimodal LLM Configuration
EverOS manages multimodal parsing independently via `MultimodalSettings` (`[multimodal]` section in `everos.toml`), separate from the primary `[llm]` section [docs/multimodal.md:51-53](), [src/everos/config/settings.py:137-164](). The configured model must accept OpenAI-compatible `image_url` parts [docs/multimodal.md:92-96]().

```toml
[multimodal]
model = "google/gemini-3.8-flash"
api_key = "<your key>"
base_url = "https://openrouter.ai/api/v1"
max_concurrency = 4
file_uri_allow_dirs = []
file_uri_max_bytes = 52428800
```
Sources: [docs/configuration.md:133-143](), [src/everos/config/settings.py:137-164]()

### LibreOffice Requirement
Office formats (`.doc`, `.docx`, `.ppt`, `.pptx`, `.xls`, `.xlsx`) require a local installation of LibreOffice (`soffice`) on the server host [docs/multimodal.md:78-82](). The parser shells out to LibreOffice to convert office documents to PDF prior to ingestion by the multimodal LLM [docs/multimodal.md:78-82]().
* If LibreOffice is absent, office document uploads return an HTTP error (`CAPABILITY_UNAVAILABLE`) [docs/multimodal.md:88-91]().

Sources: [docs/multimodal.md:78-91]()

---

## Supported Modalities and Payload Formats

EverOS ingests multimodal assets through `ContentItem` structures within message payloads [docs/multimodal.md:32-34](). Assets can be specified using either `uri` or `base64` payload formats [docs/multimodal.md:143-153]().

| Modality | Formats | Payload Delivery | Processing Notes |
| :--- | :--- | :--- | :--- |
| `text` | — | `text` | Plain text strings or explicit text items |
| `image` | PNG, JPG, GIF, WebP, SVG | `uri` or `base64` | SVG parsed via bundled `cairosvg` |
| `pdf` | PDF | `uri` or `base64` | Direct vision-LLM ingestion |
| `audio` | MP3, WAV, etc. | `uri` or `base64` | Requires audio-capable multimodal endpoint |
| `doc` | DOC, DOCX, PPT, PPTX, XLS, XLSX | `uri` or `base64` | **Requires LibreOffice** for PDF conversion |
| `html` | HTML | `uri` or `base64` | Cleaned for LLM extraction |
| `email` | EML, MSG | `uri` or `base64` | Parsed for message body and metadata |

Sources: [docs/multimodal.md:109-118]()

### Payload Mechanisms: `uri` vs `base64`
* **`uri`**: Supports `http(s)://` (fetched transiently server-side) and `file://` (read from the local server filesystem subject to `file_uri_allow_dirs` and `file_uri_max_bytes` constraints) [docs/multimodal.md:136-137](), [src/everos/config/settings.py:159-164](). Recommended for large files to avoid wire inflation [docs/multimodal.md:149-153]().
* **`base64`**: Inline payload without a `data:` prefix [docs/multimodal.md:137](). Requires an `ext` extension hint [docs/multimodal.md:138](). Stored verbatim in the SQLite `unprocessed_buffer` until extraction runs [docs/multimodal.md:144-148]().

Sources: [docs/multimodal.md:143-153](), [src/everos/config/settings.py:137-164]()

---

## Ingestion Pipeline Integration

Once parsed by `MultimodalManager`, asset text is merged back into the conversation buffer in its original sequential order [docs/multimodal.md:38-41](). Downstream components—including the boundary detector, memory extraction LLM, markdown writers, and the cascade vector sync daemon—process the parsed text identically to native text turns [docs/multimodal.md:57-60]().

### Code Entity Interaction Sequence

**Multimodal Ingestion Sequence**
```mermaid
sequenceDiagram
    participant API as "POST /api/v2/memory/add"
    participant ING as "IngestService (ingest.py)"
    participant MM as "MultimodalManager (multimodal.py)"
    participant PRT as "everalgo-parser"
    participant DB as "unprocessed_buffer (SQLite)"

    API->>ING: "ingest_messages(messages)"
    ING->>MM: "parse_multimodal_content(content_items)"
    MM->>PRT: "Execute Multimodal LLM / soffice"
    PRT-->>MM: "Normalized Text String"
    MM-->>ING: "Replaced ContentItem (text)"
    ING->>DB: "Store in unprocessed_buffer"
    Note over ING,DB: "Ready for UserMemoryPipeline extraction"
```
Sources: [docs/multimodal.md:31-48](), [src/everos/core/persistence/sqlite_manager.py]()

Sources: [docs/multimodal.md:31-60](), [src/everos/config/settings.py:137-164]()

---

# Page: Search and Retrieval

# Search and Retrieval

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/everos/core/observability/tracing/scores.py](src/everos/core/observability/tracing/scores.py)
- [src/everos/memory/search/manager.py](src/everos/memory/search/manager.py)
- [src/everos/service/search.py](src/everos/service/search.py)
- [tests/unit/test_core/test_observability/test_scores.py](tests/unit/test_core/test_observability/test_scores.py)
- [tests/unit/test_memory/test_search/test_manager.py](tests/unit/test_memory/test_search/test_manager.py)

</details>



The purpose of this page is to provide a high-level overview of the EverOS multi-modal retrieval architecture, including search methods (`vector`, `keyword`, `hybrid`, `agentic`, `llm_multiround`), the `SearchManager` as a read-only orchestrator, `owner_type` partitioning, tiered capability enforcement, and links to detailed child pages.

As a PARENT page, this document covers system-wide concepts and routing at a high level. For detailed implementations, see the child pages:
- **[Search Manager and Recall Strategies](#4.1)**
- **[Vector and BM25 Search Repositories](#4.2)**
- **[LLM Multi-Round Retrieval (Decider)](#4.3)**

Sources: [src/everos/memory/search/manager.py:1-26]()

---

## Retrieval Architecture Overview

The EverOS retrieval system bridges natural language queries and structured memory entities using a tiered capability model managed by the `SearchManager` [src/everos/memory/search/manager.py:155-179](). It acts as a read-only orchestrator routing queries across specialized recall strategies based on the `owner_type` (`user` vs `agent`) [src/everos/memory/search/manager.py:3-7]() and the selected `SearchMethod` [src/everos/memory/search/dto.py:31-37]().

### Tiered Capability Model
Search features degrade gracefully depending on available providers [src/everos/memory/search/manager.py:8-12]():
*   **Tier 1 (LLM only)**: Supports `KEYWORD` search via BM25/Tantivy full-text search.
*   **Tier 2 (+ Embedding)**: Adds `VECTOR` and `HYBRID` semantic search.
*   **Tier 3 (+ Rerank)**: Adds `AGENTIC` multi-round retrieval and `LLM_MULTIROUND` decider loops.

If an unsupported method is requested without its prerequisite provider, the system raises a configuration error or returns a capability unavailable status [src/everos/memory/search/manager.py:11-12]().

### Natural Language Space to Code Entity Space

The following diagram maps natural language search interfaces and routing concepts to their corresponding code entities in the codebase.

**Natural Language to Code Entity Mapping: Search Routing**
```mermaid
graph TD
    Query[""Natural Language Query /api/v2/memory/search""] --> SM[""SearchManager src/everos/memory/search/manager.py""]
    
    subgraph "Natural Language Space"
        Query --> M_KW[""Keyword Search""]
        Query --> M_VEC[""Vector ANN Search""]
        Query --> M_HYB[""Hybrid RRF Search""]
        Query --> M_AG[""Agentic Multi-Round Search""]
        Query --> M_LLM[""LLM Multi-Round Decider Search""]
    end

    subgraph "Code Entity Space"
        M_KW --> LDB_FTS[""LanceDB Full-Text Search Tantivy""]
        M_VEC --> LDB_ANN[""LanceDB Vector ANN lancedb_manager.py""]
        M_HYB --> HIER[""Hierarchy Fusion hierarchy.py""]
        M_AG --> AGENT[""Agentic Loop agentic.py""]
        M_LLM --> DECIDER[""RoundDecider llm_multiround.py""]
    end

    LDB_ANN --> RECALL[""Recaller Modules src/everos/memory/search/recall.py""]
    LDB_FTS --> RECALL
```
Sources: [src/everos/memory/search/manager.py:155-179](), [src/everos/memory/search/dto.py:31-37](), [src/everos/memory/search/manager.py:58-81]()

---

## Core Retrieval Strategies

EverOS supports multiple retrieval methods via the `SearchMethod` enum [src/everos/memory/search/dto.py:31-37]():

| Method | Capability Tier | Description & Behavior |
| :--- | :--- | :--- |
| **Keyword** | Tier 1 | Sparse keyword retrieval using BM25/Tantivy. Leaves atomic facts unscored [src/everos/memory/search/manager.py:20-23](). |
| **Vector** | Tier 2 | Dense embedding similarity search via vector ANN [src/everos/memory/search/manager.py:8-12](). |
| **Hybrid** | Tier 2 | Combined sparse and dense recall merged via Reciprocal Rank Fusion (RRF) and logistic regression calibration [src/everos/memory/search/manager.py:14-16](). |
| **Agentic** | Tier 3 | Iterative two-round retrieval loop leveraging cross-encoder reranking and LLM judgment [src/everos/memory/search/manager.py:17-18](). |
| **LLM Multiround** | Tier 3 | Multi-round decomposition and decider loop executing sub-queries through `RoundDecider` [src/everos/memory/search/manager.py:76-76](). |

For a complete deep dive into recall modules, scoring pipelines, and shaper implementations, see **[Search Manager and Recall Strategies](#4.1)** and **[LLM Multi-Round Retrieval (Decider)](#4.3)**.

Sources: [src/everos/memory/search/manager.py:8-18](), [src/everos/memory/search/dto.py:31-37](), [src/everos/memory/search/manager.py:76-76]()

---

## Data Partitioning and Scoring

### Owner Type Partitioning
`SearchManager` hard-partitions incoming queries by `owner_type` [src/everos/memory/search/manager.py:3-7]():
- **User Track**: Queries target `episodes` and optionally `profiles` (when `include_profile=true`). Atomic facts are nested within episodes exclusively during hybrid runs [src/everos/memory/search/manager.py:5-6, 20-23]().
- **Agent Track**: Queries target `agent_cases` and `agent_skills` using skill-shaped rerank passages [src/everos/memory/search/manager.py:6-7]().

### Recall Scoring and Observability
Retrieval scores are evaluated and pushed asynchronously to observability sinks (such as Langfuse) using `RecallScoreSink` [src/everos/core/observability/tracing/scores.py:79-81]():
- `recall_top_score_raw`: Uncalibrated scores for unbounded methods like `KEYWORD` and single-route `VECTOR` [src/everos/core/observability/tracing/scores.py:47-47]().
- `recall_top_score`: Calibrated `[0, 1]` scores for `HYBRID`, `AGENTIC`, and `LLM_MULTIROUND` methods [src/everos/core/observability/tracing/scores.py:46-46]().

Sources: [src/everos/memory/search/manager.py:3-7](), [src/everos/core/observability/tracing/scores.py:46-49]()

---

## Internal Retrieval Flow

The flow of a retrieval request from the API entrypoint down to storage execution involves service orchestration, manager coordination, and storage repository recall.

**Natural Language Space to Code Entity Mapping: Retrieval Execution Flow**
```mermaid
sequenceDiagram
    participant NL as ""Natural Language Interface API""
    participant SVC as ""Search Service src/everos/service/search.py""
    participant SM as ""SearchManager src/everos/memory/search/manager.py""
    participant REC as ""Recaller Modules src/everos/memory/search/recall.py""
    participant LDB as ""LanceDB Storage Index lancedb_manager.py""

    NL->>SVC: ""POST /api/v2/memory/search""
    SVC->>SM: ""SearchManager.search(SearchRequest)""
    
    Note over SM: ""Hard Partition owner_type & Pipeline Resolution""
    
    alt owner_type == 'user'
        SM->>REC: ""EpisodeRecaller / ProfileRecaller""
    else owner_type == 'agent'
        SM->>REC: ""AgentCaseRecaller / AgentSkillRecaller""
    end

    REC->>LDB: ""Execute ANN / Tantivy FTS Query""
    LDB-->>REC: ""Candidate Rows""
    REC-->>SM: ""Scored Items & Candidates""
    SM-->>SVC: ""SearchResponse DTO""
    SVC-->>NL: ""JSON Response Envelope""
```
Sources: [src/everos/memory/search/manager.py:155-179](), [src/everos/service/search.py:113-115]()

---

## Child Pages

- **[Search Manager and Recall Strategies](#4.1)** — Detailed exploration of `SearchManager`, owner type separation, recall modules, agentic loops, hierarchy fusion, and scoring.
- **[Vector and BM25 Search Repositories](#4.2)** — Technical reference for the LanceDB persistence layer, schema migrations, vector indexes, and Tantivy full-text search.
- **[LLM Multi-Round Retrieval (Decider)](#4.3)** — Reference for the `llm_multiround` search method, `DeciderSettings`, `RoundDecider` loop, sub-query generation, and retry policies.

Sources: [src/everos/memory/search/manager.py:1-26]()

---

# Page: Search Manager and Recall Strategies

# Search Manager and Recall Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [scripts/check_commit_messages.py](scripts/check_commit_messages.py)
- [scripts/check_docs.py](scripts/check_docs.py)
- [src/everos/core/observability/tracing/scores.py](src/everos/core/observability/tracing/scores.py)
- [src/everos/infra/ome/engine.py](src/everos/infra/ome/engine.py)
- [src/everos/memory/reflection/orchestrator.py](src/everos/memory/reflection/orchestrator.py)
- [src/everos/memory/search/agentic_agent.py](src/everos/memory/search/agentic_agent.py)
- [src/everos/memory/search/callbacks.py](src/everos/memory/search/callbacks.py)
- [src/everos/memory/search/filters.py](src/everos/memory/search/filters.py)
- [src/everos/memory/search/manager.py](src/everos/memory/search/manager.py)
- [src/everos/service/search.py](src/everos/service/search.py)
- [tests/integration/search/_helpers.py](tests/integration/search/_helpers.py)
- [tests/integration/search/test_search_e2e.py](tests/integration/search/test_search_e2e.py)
- [tests/unit/test_core/test_observability/test_scores.py](tests/unit/test_core/test_observability/test_scores.py)
- [tests/unit/test_infra/test_ome/test_engine.py](tests/unit/test_infra/test_ome/test_engine.py)
- [tests/unit/test_infra/test_ome/test_runner.py](tests/unit/test_infra/test_ome/test_runner.py)
- [tests/unit/test_memory/test_get/test_filters_adapter.py](tests/unit/test_memory/test_get/test_filters_adapter.py)
- [tests/unit/test_memory/test_search/test_dto.py](tests/unit/test_memory/test_search/test_dto.py)
- [tests/unit/test_memory/test_search/test_filters.py](tests/unit/test_memory/test_search/test_filters.py)
- [tests/unit/test_memory/test_search/test_manager.py](tests/unit/test_memory/test_search/test_manager.py)

</details>



## Purpose and Scope
This page provides a deep technical dive into `SearchManager` [src/everos/memory/search/manager.py:155](), the central read-only retrieval orchestrator for `POST /api/v2/memory/search` [src/everos/memory/search/manager.py:1-2](). It covers the hard partition by `owner_type` [src/everos/memory/search/manager.py:3-6](), per-type recall modules [src/everos/memory/search/manager.py:171-175](), the agentic two-round retrieval loop (`agentic.py`, `agentic_agent.py`, `callbacks.py`) [src/everos/memory/search/manager.py:59-60](), filters and the `FilterNode` adapter [src/everos/memory/search/manager.py:73](), shapers [src/everos/memory/search/manager.py:75-80](), hierarchy fusion [src/everos/memory/search/manager.py:74](), `maxsim_atomic`, case_bridged_skills, and component guards [src/everos/memory/search/manager.py:11-12]().

Sources: [src/everos/memory/search/manager.py:1-26](), [src/everos/memory/search/manager.py:155-175](), [src/everos/memory/search/callbacks.py:103-113]()

---

## Search Manager Orchestration & Owner Type Partitioning

The `SearchManager` acts as the orchestrator for all retrieval methods. It never writes to underlying persistence layers, reading strictly from LanceDB repositories and Markdown storage [src/everos/memory/search/manager.py:25]().

### Hard Partition by `owner_type`
The retrieval architecture enforces a strict hard partition based on the `owner_type` field [src/everos/memory/search/manager.py:3-6]():
*   **User Owner**: `owner_type = "user"` retrieves `episodes` and optionally `profiles` (when `include_profile=true`) [src/everos/memory/search/manager.py:5]().
*   **Agent Owner**: `owner_type = "agent"` retrieves `agent_cases` and `agent_skills` [src/everos/memory/search/manager.py:6]().

This partition is guarded at the request DTO validation layer where `user_id` XOR `agent_id` is strictly enforced [src/everos/memory/search/dto.py:103-107](). Component guards (embedding, cross-encoder, LLM) raise early when a method is selected without its prerequisites [src/everos/memory/search/manager.py:11-12]().

### Search Methods and Pipeline Resolution
Per request method (`KEYWORD`, `VECTOR`, `HYBRID`, `AGENTIC`), `resolve_pipeline` decides whether a single-route or multi-route fusion pipeline runs [src/everos/memory/search/manager.py:8-12](). 
*   `HYBRID` defaults to **no LLM rerank** for episodes, relying on RRF-ordered expansion and LR-calibrated global top-N competition [src/everos/memory/search/manager.py:14-16]().
*   `AGENTIC` maintains its own internal cross-encoder rerank loop, bypassing caller-level `enable_llm_rerank` flags [src/everos/memory/search/manager.py:17-18]().

**Natural Language to Code Entity Mapping: Search Request Routing**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NLQuery["User: 'Find what we discussed about deployment last week'"]
    end

    subgraph "Code_Entity_Space"
        DTO["SearchRequest [src/everos/memory/search/dto.py:58]"]
        Mgr["SearchManager [src/everos/memory/search/manager.py:155]"]
        Pipeline["resolve_pipeline [src/everos/memory/search/adapter.py]"]
        Recaller["EpisodeRecaller [src/everos/memory/search/recall/episode.py]"]
    end

    subgraph "Persistence_Space"
        Lance["LanceDB episodes table"]
    end

    NLQuery --> DTO
    DTO --> Mgr
    Mgr --> Pipeline
    Pipeline --> Recaller
    Recaller --> Lance
```
Sources: [src/everos/memory/search/manager.py:1-26](), [src/everos/memory/search/manager.py:155-175](), [src/everos/memory/search/dto.py:58-107]()

---

## Per-Type Recall Modules and Routing

Recall operations are delegated to specialized recallers injected into the `SearchManager` constructor [src/everos/memory/search/manager.py:158-170]():

| Recaller Class | Target Memory Type | Role in Retrieval |
| :--- | :--- | :--- |
| `EpisodeRecaller` | Episodic / Conversation | Retrieves conversational context and daily log fragments [src/everos/memory/search/manager.py:171]() |
| `AtomicFactRecaller` | Atomic Fact | Retrieves fine-grained facts for MaxSim ANN search [src/everos/memory/search/manager.py:172]() |
| `AgentCaseRecaller` | Agent Case | Recalls past task executions, intents, and approaches [src/everos/memory/search/manager.py:173]() |
| `AgentSkillRecaller` | Agent Skill | Retrieves refined procedural skills via hybrid/bridge recall [src/everos/memory/search/manager.py:174]() |
| `ProfileRecaller` | Profile | Direct KV fetch for user profile payloads [src/everos/memory/search/manager.py:175]() |

Sources: [src/everos/memory/search/manager.py:158-175]()

---

## Agentic Two-Round Retrieval Loop

For complex queries, `AGENTIC` search invokes a two-round LLM-guided loop via `search_episodes_agentic` [src/everos/memory/search/manager.py:59]() and agent-specific counterparts [src/everos/memory/search/manager.py:60]().

### Round-1 and Round-2 Execution
1.  **Round 1 Retrieval**: Sparse (BM25) and dense (vector ANN) recall run concurrently, fused via Reciprocal Rank Fusion (RRF) [src/everos/memory/search/agentic.py:171-184]().
2.  **Sufficiency Check**: An LLM evaluates whether Round-1 candidates sufficiently answer the query [src/everos/memory/search/agentic_agent.py:82-83]().
3.  **Refinement / Round 2**: If insufficient, a multi-query generation strategy [src/everos/memory/search/agentic_agent.py:63]() produces refined sub-queries to fetch additional candidate pools.

**Agentic Retrieval Flow**
```mermaid
graph TD
    subgraph "Agentic_Loop"
        Q["Query"] --> R1["Round1_Sparse_Dense_Recall"]
        R1 --> F1["RRF_Fusion"]
        F1 --> Eval{"LLM_Sufficiency_Check"}
        Eval -- "Sufficient" --> Shape["Shape_Results"]
        Eval -- "Insufficient" --> MultiQ["Generate_Multi_Queries"]
        MultiQ --> R2["Round2_Targeted_Retrieval"]
        R2 --> FinalRerank["Cross_Encoder_Rerank_and_Merge"]
        FinalRerank --> Shape
    end
```
Sources: [src/everos/memory/search/manager.py:59-60](), [src/everos/memory/search/agentic.py:1-215](), [src/everos/memory/search/agentic_agent.py:53-168]()

---

## Filters, Shapers, and Hierarchy Fusion

### Filters DSL
The `SearchManager` compiles recursive `FilterNode` ASTs into LanceDB compatible `where` SQL clauses using `compile_filters` [src/everos/memory/search/manager.py:73](). This enforces time ranges, application scopes, and metadata attributes before vector scanning.

### Shapers
Post-recall candidates are converted into public DTO models via dedicated shapers [src/everos/memory/search/manager.py:75-80]():
*   `shape_episode_from_candidate` [src/everos/memory/search/manager.py:81]()
*   `shape_agent_case_from_candidate` [src/everos/memory/search/manager.py:79]()
*   `shape_agent_skill_from_candidate` [src/everos/memory/search/manager.py:80]()

### Hierarchy Fusion and Fact Eviction
For user episodes under `HYBRID` search, `heap_expand` and `build_ep_to_fact_parents` coordinate parent-child linking [src/everos/memory/search/manager.py:74](). `SearchEpisodeItem.atomic_facts` is populated **only** during episode hybrid retrieval; other methods leave it empty to avoid injecting zero-score relevance facts [src/everos/memory/search/manager.py:20-23]().

**Natural Language to Code Entity Mapping: Hierarchy and Shaper Transformation**
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        RawCand["Raw_DB_Record_Candidates"]
    end

    subgraph "Code_Entity_Space"
        Heap["heap_expand [src/everos/memory/search/hierarchy.py]"]
        FactLink["build_ep_to_fact_parents [src/everos/memory/search/hierarchy.py]"]
        Shaper["shape_episode_from_candidate [src/everos/memory/search/shaper.py]"]
    end

    subgraph "Public_DTO_Space"
        DtoOut["SearchEpisodeItem_with_atomic_facts"]
    end

    RawCand --> Heap
    Heap --> FactLink
    FactLink --> Shaper
    Shaper --> DtoOut
```
Sources: [src/everos/memory/search/manager.py:20-24](), [src/everos/memory/search/manager.py:73-80](), [src/everos/memory/search/dto.py:133-169]()

---

## MaxSim Atomic & Case-Bridged Skills

### MaxSim Atomic Fact Recall
Because atomic facts are significantly denser than episodes (~28 atomic facts per memcell), the atomic fact recall pool is scaled using `_MAXSIM_FACT_MULTIPLIER` (20x `top_k`) and bounded by `_MAXSIM_FACT_POOL_CAP` (2000) [src/everos/memory/search/manager.py:127-130](). MaxSim reduction scores parent episodes based on their constituent fact relevance.

### Case-Bridged Skills and Skill-Shaped Rerank Passages
Agent skills utilize `search_agent_skills_hybrid` [src/everos/memory/search/manager.py:83]() and specialized callback structures [src/everos/memory/search/callbacks.py:122-151]() to align reranking semantics with open-source baselines. 
*   **Skill-Shaped Passage**: Formatted as `Agent Skill: {name} - {description}` to guarantee consistency between LLM sufficiency evaluation and cross-encoder scoring [src/everos/memory/search/callbacks.py:104-114]().
*   **Skill Rerank Instruction**: Uses `_SKILL_RERANK_INSTRUCTION` to bias the cross-encoder toward methodological and domain applicability rather than general text Q&A relevance [src/everos/memory/search/callbacks.py:97-101]().

Sources: [src/everos/memory/search/manager.py:83](), [src/everos/memory/search/manager.py:127-130](), [src/everos/memory/search/callbacks.py:96-150]()

---

## Observability and Recall Scoring

Search execution metrics are emitted asynchronously through `RecallScoreSink` to prevent network latency from blocking the request thread [src/everos/core/observability/tracing/scores.py:79-102]().
*   **`recall_top_score`**: Calibrated probability on a `[0, 1]` scale for `HYBRID` and `AGENTIC` methods [src/everos/core/observability/tracing/scores.py:46]()
*   **`recall_top_score_raw`**: Uncalibrated score for unbounded methods like `KEYWORD` and single-route `VECTOR` [src/everos/core/observability/tracing/scores.py:47]()
*   **`recall_hit`**: Binary relevance verdict pushed for calibrated search methods [src/everos/core/observability/tracing/scores.py:48]()

Sources: [src/everos/core/observability/tracing/scores.py:1-49](), [src/everos/core/observability/tracing/scores.py:79-102]()

---

# Page: Vector and BM25 Search Repositories

# Vector and BM25 Search Repositories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/everos/config/__init__.py](src/everos/config/__init__.py)
- [src/everos/core/persistence/lancedb/base.py](src/everos/core/persistence/lancedb/base.py)
- [src/everos/core/persistence/lancedb/repository.py](src/everos/core/persistence/lancedb/repository.py)
- [src/everos/core/persistence/locking.py](src/everos/core/persistence/locking.py)
- [tests/integration/test_cascade_scenarios.py](tests/integration/test_cascade_scenarios.py)
- [tests/unit/test_core/test_persistence/test_lancedb/test_repository.py](tests/unit/test_core/test_persistence/test_lancedb/test_repository.py)

</details>



The derived-index persistence layer for search in EverOS: per-type collection schemas, lancedb_manager, LanceRepoBase/LanceDailyLogRepoBase CRUD, vector ANN, BM25/Tantivy full-text search, scalar filtering, table init lifecycle, schema v2 nullable vectors and migration, read/write deadlines, husk sweep, and write-lock pool [src/everos/core/persistence/lancedb/repository.py:1-137](), [src/everos/core/persistence/lancedb/base.py:1-153]().

---

## 1. LanceDB Manager, Lifecycle, and Write-Lock Architecture

The LanceDB persistence layer serves as the high-performance search index for EverOS [src/everos/core/persistence/lancedb/repository.py:1-9](). It provides a multi-modal retrieval engine combining Vector ANN (Approximate Nearest Neighbor) search, BM25/Tantivy full-text search, and SQL-like scalar filtering. While Markdown remains the source of truth, LanceDB acts as a rebuildable, eventually consistent index optimized for low-latency recall across diverse memory types.

### Initialization and Schema v2 Migration
EverOS utilizes **LanceDB Schema v2**, which makes vector columns nullable to support the Tiered Capability model where embeddings may be omitted [src/everos/core/persistence/lancedb/base.py:76-104]().

The startup sequence executed by the lifecycle providers includes:
1. **Cross-Process Locking**: Migration and initialization are guarded by `memory_root_lock()` to prevent concurrent server and CLI processes from corrupting the index [src/everos/core/persistence/locking.py:67-87]().
2. **Schema Migration**: Table schemas check version markers and execute alter-table operations to make the `vector` column nullable for business tables carrying vectors [src/everos/core/persistence/lancedb/base.py:97-104]().
3. **Index Maintenance**: `ensure_business_indexes()` ensures BM25/FTS indexes exist for every business table [src/everos/core/persistence/lancedb/base.py:107-113]().

### Write-Lock Pool and Deadlines
`LanceRepoBase` enforces strict time bounds on all critical sections using class-level deadlines to prevent hanging threads or wedged processes [src/everos/core/persistence/lancedb/repository.py:31-137]():

* `_WRITE_TIMEOUT_SECONDS = 15.0`: Row writes (add, upsert, update, delete). Measured at median 2–25ms; 15s provides safety headroom while acting as a fast-fail detection mechanism for a wedged table [src/everos/core/persistence/lancedb/repository.py:37-52]().
* `_REBUILD_TIMEOUT_SECONDS = 300.0`: Full index rebuild (drop + recreate every index) [src/everos/core/persistence/lancedb/repository.py:54-57]().
* `_PRUNE_TIMEOUT_SECONDS = 60.0`: Safety cap on `optimize(cleanup_older_than=...)` calls during pruning [src/everos/core/persistence/lancedb/repository.py:59-69]().
* `_COMPACT_TIMEOUT_SECONDS = 60.0`: Deadline on lock-free compaction beats [src/everos/core/persistence/lancedb/repository.py:71-76]().
* `_HUSK_MIN_AGE_SECONDS = 7 * 24 * 60 * 60.0`: Minimum age (7 days) of an empty `_indices/<uuid>/` directory before husk sweep removes it, matching Lance's internal `UNVERIFIED_THRESHOLD_DAYS` [src/everos/core/persistence/lancedb/repository.py:78-116]().
* `_HUSK_SWEEP_TIMEOUT_SECONDS = 60.0`: Deadline on the lock-free husk sweep background task [src/everos/core/persistence/lancedb/repository.py:118-129]().
* `_READ_TIMEOUT_SECONDS = 60.0`: Deadline on every read operation, which runs lock-free [src/everos/core/persistence/lancedb/repository.py:131-137]().

Diagram: Initialization to Write-Lock Pool Execution
```mermaid
graph TD
    Start["memory_root_lock(MemoryRoot)"] --> Init["lancedb_manager.open_connection"]
    Init --> Schema["BaseLanceTable.to_arrow_schema()"]
    Schema --> FTS["BaseLanceTable.ensure_fts_indexes()"]
    FTS --> Repo["LanceRepoBase._locked()"]
    Repo --> CheckLock{"Acquire asyncio.Lock"}
    CheckLock -- "Within 15s" --> WriteOp["AsyncTable.merge_insert()"]
    CheckLock -- "Exceeds 15s" --> Fail["VectorStoreBusyError"]
```
Sources: [src/everos/core/persistence/lancedb/repository.py:31-137](), [src/everos/core/persistence/lancedb/base.py:76-153](), [src/everos/core/persistence/locking.py:67-87]()

---

## 2. Collection Schemas and BaseLanceTable

EverOS defines specific schemas for each memory type via `BaseLanceTable`, which inherits from `LanceModel` [src/everos/core/persistence/lancedb/base.py:44-52]().

| Memory Type | Class Name | Table Name | BM25 Fields | Vector Dim |
| :--- | :--- | :--- | :--- | :--- |
| **Episode** | `Episode` | `"episode"` | `content`, `summary` | 1024 |
| **Atomic Fact** | `AtomicFact` | `"atomic_fact"` | `fact_tokens` | 1024 |
| **Agent Case** | `AgentCase` | `"agent_case"` | `task_intent_tokens`, `approach_tokens` | 1024 |
| **Agent Skill** | `AgentSkill` | `"agent_skill"` | `description_tokens`, `content_tokens` | 1024 |
| **Knowledge Topic** | `KnowledgeTopic` | `"knowledge_topic"` | `content_tokens`, `topic_name_tokens` | 1024 |

### The BaseLanceTable Chassis
* **Automatic UTC**: `to_arrow_schema()` rewrites every timestamp column to `timestamp[us, tz=UTC]` to enforce the system-wide two-zone datetime discipline [src/everos/core/persistence/lancedb/base.py:76-105]().
* **Pre-tokenized FTS**: `ensure_fts_indexes()` configures Tantivy with `base_tokenizer="whitespace"`. Segmentation and stop-word removal are owned by the application layer (`JiebaTokenizer`) [src/everos/core/persistence/lancedb/base.py:107-143]().
* **Position Disabling**: `with_position=False` is set on FTS indexes to prevent overhead during OR-mode BM25 recall [src/everos/core/persistence/lancedb/base.py:146-153]().

Sources: [src/everos/core/persistence/lancedb/base.py:44-153]()

---

## 3. CRUD Repositories: LanceRepoBase and LanceDailyLogRepoBase

Querying and persistence are handled by `LanceRepoBase` (generic CRUD) and `LanceDailyLogRepoBase` (specialized for time-series memory like episodes and notes) [src/everos/core/persistence/lancedb/repository.py:1-9](), [tests/unit/test_core/test_persistence/test_lancedb/test_repository.py:1-38]().

### Key Methods and Query Helpers
* `find_where(filter_str)`: Executes a scalar filtered search query returning typed domain model instances [tests/unit/test_core/test_persistence/test_lancedb/test_repository.py:166-178]().
* `find_one_where(filter_str)`: Returns the first matching record or `None` [tests/unit/test_core/test_persistence/test_lancedb/test_repository.py:180-189]().
* `find_where_paginated(...)`: Provides server-side sorting, descending ordering, page selection, and total record counts [tests/unit/test_core/test_persistence/test_lancedb/test_repository.py:194-218]().
* `get_by_id(id)`: Fetches a single entity by its primary key [tests/unit/test_core/test_persistence/test_lancedb/test_repository.py:132-141]().
* `upsert(rows)`: Performs an idempotent `merge_insert` on existing primary keys [tests/unit/test_core/test_persistence/test_lancedb/test_repository.py:147-161]().

Diagram: Query Execution Flow to LanceDB Table
```mermaid
sequenceDiagram
    participant Repo as "LanceRepoBase"
    participant Tbl as "AsyncTable"
    
    Repo->>Tbl: search().where(filter_str).to_list()
    Note over Tbl: "Lock-free read execution path"
    Tbl-->>Repo: "Arrow RecordBatch / list[dict]"
    Repo-->>Repo: "Parse into BaseLanceTable subclass"
```
Sources: [src/everos/core/persistence/lancedb/repository.py:131-137](), [tests/unit/test_core/test_persistence/test_lancedb/test_repository.py:166-189]()

---

## 4. Operational Maintenance, Pruning, and Husk Sweep

Maintenance operations run periodically to ensure high performance and prevent disk bloat under high-throughput writes:
* **Pruning (`prune()`)**: Cleans up older table versions and unreferenced files older than a retention threshold, protected by `_PRUNE_TIMEOUT_SECONDS` [src/everos/core/persistence/lancedb/repository.py:59-69]().
* **Husk Sweep (`_remove_empty_index_dirs`)**: Scans `_indices/` directories and safely unlinks empty folders older than `_HUSK_MIN_AGE_SECONDS` (7 days), matching upstream Lance deletion policies [src/everos/core/persistence/lancedb/repository.py:78-116]().

Sources: [src/everos/core/persistence/lancedb/repository.py:31-137]()

---

# Page: LLM Multi-Round Retrieval (Decider)

# LLM Multi-Round Retrieval (Decider)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/everos/memory/search/llm_multiround.py](src/everos/memory/search/llm_multiround.py)
- [tests/unit/test_component/test_decider_client_retries.py](tests/unit/test_component/test_decider_client_retries.py)
- [tests/unit/test_memory/test_search/test_decider_tuning_and_degradation.py](tests/unit/test_memory/test_search/test_decider_tuning_and_degradation.py)
- [tests/unit/test_memory/test_search/test_llm_multiround.py](tests/unit/test_memory/test_search/test_llm_multiround.py)

</details>



## Purpose and Scope
The `llm_multiround` search method implements an iterative multi-round retrieval pipeline for episode memories [src/everos/memory/search/llm_multiround.py:1-28](). Unlike the static `agentic` search method (which performs a fixed round-1 retrieval followed by a single round-2 fallback), `llm_multiround` engages an injectable **decider** model in an iterative loop [src/everos/memory/search/llm_multiround.py:1-11](). In each round, the decider analyzes the original user question alongside newly retrieved evidence to:
1. Select core memory items carrying essential information needed to answer the question [src/everos/memory/search/llm_multiround.py:6-7]().
2. Decide whether to terminate early if the core memories form a self-contained answer [src/everos/memory/search/llm_multiround.py:8]().
3. Expand retrieval into focused sub-queries targeting any remaining information gaps, grounded in the accumulated core [src/everos/memory/search/llm_multiround.py:8-10]().

This page details the underlying architecture, tuning hyperparameters (`DeciderSettings`), independent sub-query Reciprocal Rank Fusion (RRF), degradation behavior, and client retry policies.

Sources: `src/everos/memory/search/llm_multiround.py:1-42`

---

## Tuning Knobs and `DeciderSettings`

The behavior of the multi-round decider loop is governed by hyperparameters exposed through the `DeciderSettings` configuration schema and resolved dynamically per search via `_tuning()` [src/everos/memory/search/llm_multiround.py:85-142](). To maintain backward compatibility with legacy launch scripts and deployments, legacy environment variables (`EVEROS_LLMMR_*`) override configuration values when present [src/everos/memory/search/llm_multiround.py:95-142]().

| Parameter | Configuration Field | Legacy Env Variable | Default | Description |
| :--- | :--- | :--- | :--- | :--- |
| Max Rounds | `max_rounds` | `EVEROS_LLMMR_MAX_ROUNDS` | `3` | Maximum number of retrieval/decider iterations. |
| Seed Top-K | `seed_topk` | `EVEROS_LLMMR_SEED_TOPK` | `50` | Initial candidate pool size for sparse/dense recall per sub-query. |
| Sub-Query Top-K | `subq_topk` | `EVEROS_LLMMR_SUBQ_TOPK` | `20` | Candidate pool size for generated sub-queries. |
| Max Sub-Queries | `max_subqueries` | `EVEROS_LLMMR_MAX_SUBQUERIES` | `3` | Maximum number of expansion queries generated per round. |
| RRF Constant | `rrf_k` | `EVEROS_LLMMR_RRF_K` | `60` | Smoothing constant ($k$) used in Reciprocal Rank Fusion. |
| Patience | `no_new_core_patience` | `EVEROS_LLMMR_PATIENCE` | `1` | Rounds to wait without discovering new core items before stopping. |
| Guarantee | `per_subquery_guarantee` | `EVEROS_LLMMR_GUARANTEE` | `1` | Number of top non-core items guaranteed per sub-query in final assembly. |
| Retries | `retries` | `EVEROS_LLMMR_DECIDER_RETRIES` | `3` | LLM call retry attempts per decider round. |
| Retry Backoff | `retry_backoff_seconds` | `EVEROS_LLMMR_DECIDER_BACKOFF_S` | `0.5` | Exponential/linear backoff interval between decider retries. |
| Core Overflow | `core_overflow` | `EVEROS_LLMMR_CORE_OVERFLOW` | `False` | Whether core items exceeding top-k push out other candidates. |
| Full Text | `full_text` | `EVEROS_LLMMR_DECIDER_FULL_TEXT` | `False` | Whether to display full episode text to the decider. |
| Fallback Core | `fallback_core` | `EVEROS_LLMMR_DECIDER_FALLBACK_CORE` | `3` | Number of items returned in fallback mode upon decider failure. |

The `_tuning()` helper loads settings from `load_settings().decider`, applies any set legacy environment variables safely, and returns a model copy without mutating the global settings instance [src/everos/memory/search/llm_multiround.py:117-141](). Malformed environment variable overrides trigger a structured warning log rather than crashing the request [src/everos/memory/search/llm_multiround.py:137-141]().

Sources: `src/everos/memory/search/llm_multiround.py:85-142`, `tests/unit/test_memory/test_search/test_decider_tuning_and_degradation.py:24-62`

---

## The `RoundDecider` and Loop Architecture

The execution flow centers around `search_episodes_llm_multiround` and the `LLMRoundDecider` class [src/everos/memory/search/llm_multiround.py:1-205](). 

```mermaid
graph TD
    A["search_episodes_llm_multiround"] --> B["_tuning"]
    B --> C["Round 0: Original Query"]
    C --> D["EpisodeRecaller.sparse_recall & dense_recall"]
    D --> E["rrf Fusion"]
    E --> F["_render_blocks & _render_core_so_far"]
    F --> G["LLMRoundDecider"]
    G --> H["_parse_decision"]
    H --> I{"Stop or Max Rounds Reached?"}
    I -- "No (Generate Sub-Queries)" --> J["Sub-Query Expansion Loop"]
    J --> C
    I -- "Yes (Stop / Complete)" --> K["Core-First Final Assembly"]
```
*Figure 1: Control flow bridging natural language retrieval loops to code functions in `llm_multiround.py`.*

Sources: `src/everos/memory/search/llm_multiround.py:1-205`, `tests/unit/test_memory/test_search/test_llm_multiround.py:1-205`

### Decision Parsing and Validation

The decider LLM outputs a JSON payload containing selected core indices and next-round queries [src/everos/memory/search/llm_multiround.py:136-137](). The helper function `_parse_decision` uses `_balanced_objects` to extract valid JSON blocks even when wrapped in conversational prose [src/everos/memory/search/llm_multiround.py:164-178]() (`tests/unit/test_memory/test_search/test_llm_multiround.py:164-168`):
* `_coerce_core_indices` filters out-of-bounds indexes, non-integers, and deduplicates selected items [src/everos/memory/search/llm_multiround.py:181-183]().
* If the decider returns an empty query list `[]` or reaches `max_rounds`, the loop terminates [src/everos/memory/search/llm_multiround.py:202-204]().

Sources: `src/everos/memory/search/llm_multiround.py:164-183`, `tests/unit/test_memory/test_search/test_llm_multiround.py:164-184`

---

## Candidate Fusion and Sub-Query Generation

A defining design choice of `llm_multiround` is its **independent per-sub-query RRF block fusion** [src/everos/memory/search/llm_multiround.py:12-21](). 

```mermaid
graph TD
    SubQ1["Sub-Query 1"] --> Sparse1["BM25 Recall"]
    SubQ1 --> Dense1["Vector Recall"]
    Sparse1 --> RRF1["rrf Fusion (k=60)"]
    Dense1 --> RRF1
    
    SubQ2["Sub-Query 2"] --> Sparse2["BM25 Recall"]
    SubQ2 --> Dense2["Vector Recall"]
    Sparse2 --> RRF2["rrf Fusion (k=60)"]
    Dense2 --> RRF2
    
    RRF1 --> Block1["Labelled Block 1"]
    RRF2 --> Block2["Labelled Block 2"]
    
    Block1 --> Decider["LLMRoundDecider"]
    Block2 --> Decider
    
    Decider --> CoreFirst["Core-First Assembly"]
    Block1 --> Guarantee["Per-Sub-Query Guarantee"]
    Block2 --> Guarantee
    CoreFirst --> Final["Final Top-K Output"]
    Guarantee --> Final
```
*Figure 2: Sub-query retrieval, RRF block fusion, and final assembly mapping.*

### Why Independent Sub-Query RRF?
Merging every sub-query's candidates into a single shared pool dilutes facet-specific gold matches. By recalling BM25 and vector candidates independently for each sub-query, fusing them via `everalgo.rank.fusion.rrf`, and presenting them to the decider in labelled global index blocks (`_render_blocks`), specialist memories retain their high ranking without being buried by consensus hits [src/everos/memory/search/llm_multiround.py:12-25](). There is **no cross-encoder**; empirical testing demonstrated that cross-encoders scored gold below RRF order and pushed relevant items past rank 20 [src/everos/memory/search/llm_multiround.py:18-20]().

### Final Top-K Assembly Rules
Once the loop terminates, the final top-k results are assembled with strict guarantees [src/everos/memory/search/llm_multiround.py:22-26]():
1. **Core-First**: All items marked as `core` across any round are injected first into the result set.
2. **Per-Sub-Query Guarantee**: Each sub-query's top non-core candidate is guaranteed a slot.
3. **Max-RRF Fill**: Remaining slots are filled by taking the **maximum** RRF score across sub-queries (ensuring a specialist ranked #1 for a single sub-query is not penalized by summation across sub-queries) [src/everos/memory/search/llm_multiround.py:24-25]().

Sources: `src/everos/memory/search/llm_multiround.py:12-42`, `tests/unit/test_memory/test_search/test_llm_multiround.py:1-92`

---

## Degradation Behaviour and Error Handling

When all retry attempts for the decider LLM fail (e.g., due to API outages or rate limits), the loop implements a robust degradation strategy:
* It falls back to a deterministic slice of top candidates (`fallback_core`), defaulting to the top 3 items [tests/unit/test_memory/test_search/test_decider_tuning_and_degradation.py:60-61]().
* The failure is logged at `ERROR` level with the event name `"llm_multiround_decider_fallback"` [tests/unit/test_memory/test_search/test_decider_tuning_and_degradation.py:103-113]().
* The round trace captures `decider_failed: true` while preserving the public search response structure so that client applications experience zero downtime or unhandled HTTP 500 errors [tests/unit/test_memory/test_search/test_decider_tuning_and_degradation.py:1-15]().

Sources: `tests/unit/test_memory/test_search/test_decider_tuning_and_degradation.py:1-114`, `src/everos/memory/search/llm_multiround.py:1-205`

---

## Decider Client Retry Policy

Decider LLM calls utilize a dedicated client managed by `get_decider_llm_client()` and configured via `resolve_decider_config()` [tests/unit/test_component/test_decider_client_retries.py:54-155]().

### SDK Retries and Timeouts
To prevent the underlying OpenAI SDK's built-in retries from multiplying with the decider loop's retry mechanism (which can turn multiple attempts into hundreds of seconds of latency), `DeciderSettings.sdk_max_retries` explicitly sets `max_retries` on the underlying `AsyncOpenAI` client instance [tests/unit/test_component/test_decider_client_retries.py:1-18]().
* Explicit configuration or inheritance turns SDK retries off (`max_retries = 0`) unless overridden [tests/unit/test_component/test_decider_client_retries.py:54-95]().
* Timeout bounds (e.g., `EVEROS_DECIDER__TIMEOUT_SECONDS`) are isolated from the main backbone LLM configuration, bounding individual round latency [tests/unit/test_component/test_decider_client_retries.py:104-110]().
* Endpoint credentials and provider metadata (`extra`, API keys, base URLs) correctly inherit from `[llm]` when `[decider]` defines no standalone model, while dropping endpoint-specific extras if a separate model endpoint is configured [tests/unit/test_component/test_decider_client_retries.py:115-138]().

Sources: `tests/unit/test_component/test_decider_client_retries.py:1-190`

---

# Page: Persistence Layer

# Persistence Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/rules/module-docstring.md](.claude/rules/module-docstring.md)
- [QUICKSTART.md](QUICKSTART.md)
- [docs/how-memory-works.md](docs/how-memory-works.md)
- [docs/knowledge.md](docs/knowledge.md)
- [docs/reflection.md](docs/reflection.md)
- [src/everos/config/__init__.py](src/everos/config/__init__.py)
- [src/everos/core/persistence/lancedb/base.py](src/everos/core/persistence/lancedb/base.py)
- [src/everos/core/persistence/locking.py](src/everos/core/persistence/locking.py)
- [tests/integration/test_cascade_scenarios.py](tests/integration/test_cascade_scenarios.py)

</details>



The EverOS persistence layer employs a "Three-Database" strategy to manage the diverse storage requirements of a high-performance memory system. This architecture separates concerns between human-readable document storage, system state management, and high-performance vector and full-text retrieval indices.

For a comprehensive overview of how memories flow through this stack, see [docs/how-memory-works.md:24-34]().

## Three-Database Persistence Strategy

EverOS utilizes three distinct storage backends, each optimized for specific memory retrieval and state management patterns. Unlike traditional databases, EverOS treats the local filesystem as the authoritative source of truth [docs/storage_layout.md:6-7]().

| Layer | Backed by | Holds | Rebuildable? |
| :--- | :--- | :--- | :--- |
| **Markdown + YAML** | plain `.md` files | Primary source of truth. Human-readable, portable, and git-friendly. | — (it *is* the truth) |
| **SQLite** (`aiosqlite`) | `.index/sqlite/*.db` | System state, audit log, cascade queue, boundary buffer, and OME state [docs/storage_layout.md:46-51](). | ✅ from markdown |
| **Derived Index** | `.index/lancedb/` or Milvus | Vector embeddings, BM25 tokens, and scalar columns for retrieval [docs/storage_layout.md:33-33](). | ✅ from markdown |

**Key architectural guarantee**: The Markdown write is strongly consistent. SQLite and the derived vector/FTS indices are eventually consistent via the cascade daemon. Deleting the entire `.index/` directory results in zero data loss, as all indices can be fully rebuilt from the `.md` tree [docs/how-memory-works.md:35-39]().

Sources: [docs/storage_layout.md:26-34](), [docs/how-memory-works.md:24-40]()

## On-Disk Storage Layout and Concurrency

The default memory root is `~/.everos/` (configurable via `EVEROS_ROOT` or `--root`). Memory is strictly partitioned by `<app_id>/<project_id>` to ensure clean multi-tenant isolation at the directory level before reaching user or agent namespaces [docs/how-memory-works.md:43-52](). 

Process-wide exclusive access to the memory root is governed by POSIX advisory locking via `fcntl.flock` in `memory_root_lock`, ensuring safe coordination across concurrent local processes [src/everos/core/persistence/locking.py:1-20]().

Sources: [docs/how-memory-works.md:43-85](), [src/everos/core/persistence/locking.py:1-96]()

## Persistence Architecture Mapping

The following diagram bridges the natural language concepts of the persistence layer to the specific code entities and infrastructure assets.

"Persistence Architecture Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        [A_Truth]["MarkdownTruth"]
        [B_State]["SystemState"]
        [C_Index]["SearchIndex"]
    end

    subgraph "CodeEntitySpace"
        [A1_Writer]["MarkdownWriter"]
        [B1_Sqlite]["SqliteManager"]
        [C1_Lance]["LancedbManager"]
    end

    subgraph "InfrastructureLayer"
        [MDT_Files]["MarkdownFilesAndFrontmatter"]
        [SQL_DB][("SQLiteSystemDb")]
        [LDB_DB][("LanceDBTables")]
    end

    [A_Truth] --- [A1_Writer]
    [B_State] --- [B1_Sqlite]
    [C_Index] --- [C1_Lance]

    [A1_Writer] --> [MDT_Files]
    [B1_Sqlite] --> [SQL_DB]
    [C1_Lance] --> [LDB_DB]
```
Sources: [docs/storage_layout.md:46-57](), [src/everos/core/persistence/locking.py:1-20]()

## Storage Directory Hierarchy

The physical layout organizes user-editable truth separately from system-managed derived state.

"Storage Directory Hierarchy"
```mermaid
graph TD
    [root]["MemoryRootDirectory"]
    [root] --> [app]["AppAndProjectScope"]
    
    subgraph "SourceOfTruth"
        [app] --> [users]["UsersAndUserId"]
        [app] --> [agents]["AgentsAndAgentId"]
        [app] --> [knowledge]["KnowledgeBase"]
        [users] --> [u_md]["UserProfileMarkdown"]
        [users] --> [u_ep]["EpisodesDailyLogs"]
        [agents] --> [a_sk]["AgentSkills"]
        [knowledge] --> [k_cat]["CategoryDirectory"]
        [k_cat] --> [k_doc]["DocumentDirectory"]
        [k_doc] --> [k_idx]["IndexMarkdown"]
    end

    subgraph "SystemManaged"
        [root] --> [index_dir]["IndexDirectory"]
        [index_dir] --> [sqlite_dir]["SqliteSystemDb"]
        [index_dir] --> [lancedb_dir]["LanceDbTables"]
        [root] --> [tmp_dir]["TempStagingDirectory"]
    end
```
Sources: [docs/how-memory-works.md:53-85]()

## Child Pages

For detailed technical specifications, implementation details, and backend internals, refer to the child pages:

- [Markdown Storage: Writers, Readers, and File Layout](#5.1) — Detailed Markdown persistence adapter: file naming conventions, YAML frontmatter, path-traversal hardening, and daily-log append vs single-file rewrite patterns.
- [SQLite State and Queue Repositories](#5.2) — Implementation of `sqlite_manager`, the `md_change_state` cascade queue, LSN tracking, and core state repositories.
- [Derived Index Backends: LanceDB and Milvus](#5.3) — Pluggable derived-index port covering the embedded LanceDB backend and remote Milvus/Zilliz backend, shared predicate compilation, and collection management.
- [Configuration and Settings](#5.4) — The configuration layer: `Settings` schema, environment variable overrides (`EVEROS_*`), `ObservabilitySettings`, and prompt slot overlays.

Sources: [docs/storage_layout.md:1-169](), [src/everos/config/__init__.py:1-44]()

---

# Page: Markdown Storage: Writers, Readers, and File Layout

# Markdown Storage: Writers, Readers, and File Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/everos/config/default_ome.toml](src/everos/config/default_ome.toml)
- [src/everos/core/persistence/__init__.py](src/everos/core/persistence/__init__.py)
- [src/everos/core/persistence/markdown/__init__.py](src/everos/core/persistence/markdown/__init__.py)
- [src/everos/core/persistence/markdown/frontmatter.py](src/everos/core/persistence/markdown/frontmatter.py)
- [src/everos/core/persistence/markdown/path_safety.py](src/everos/core/persistence/markdown/path_safety.py)
- [src/everos/entrypoints/api/routes/ome.py](src/everos/entrypoints/api/routes/ome.py)
- [src/everos/infra/ome/_dispatch/runner.py](src/everos/infra/ome/_dispatch/runner.py)
- [src/everos/infra/ome/config.py](src/everos/infra/ome/config.py)

</details>



This page details the Markdown persistence adapter in EverOS. The Markdown directory tree serves as the **source of truth** for all persistent memory. While SQLite and LanceDB provide state management and search indexing, they are derived representations that can be fully rebuilt from the underlying `.md` files [src/everos/core/persistence/__init__.py:1-7]().

---

## Purpose and Scope

The Markdown storage subsystem implements the foundational persistence layer for EverOS. Its primary responsibilities include:
- Managing the physical directory layout under the memory root (`<memory-root>/`) with strict scoping (`app_id`/`project_id`) [src/everos/core/persistence/memory_root.py:56-60]().
- Providing per-type writers and readers supporting daily-log append, single-file rewrite, and directory-based progressive disclosure [src/everos/core/persistence/markdown/frontmatter.py:185-192]().
- Parsing and dumping YAML frontmatter combined with structural schema chassis (`BaseFrontmatter`, `UserScopedFrontmatter`, `AgentScopedFrontmatter`) [src/everos/core/persistence/markdown/frontmatter.py:1-29]().
- Encoding and parsing entry-level markers within markdown bodies [src/everos/core/persistence/markdown/__init__.py:1-7]().
- Hardening against CWE-22 path traversal attacks using `sanitize_dirname` and strict Pydantic path validation [src/everos/core/persistence/markdown/path_safety.py:1-26]().

Sources: [src/everos/core/persistence/__init__.py:1-7](), [src/everos/core/persistence/memory_root.py:56-60](), [src/everos/core/persistence/markdown/frontmatter.py:1-29](), [src/everos/core/persistence/markdown/path_safety.py:1-26]().

---

## Memory Root Structure

The [`MemoryRoot`](../src/everos/core/persistence/memory_root.py) class manages the physical directory layout on disk [src/everos/core/persistence/memory_root.py:56-56](). The default location is `~/.everos/`, which can be overridden via the `EVEROS_ROOT` environment variable.

Memory is partitioned strictly by `<app_id>/<project_id>` before user-visible scope directories, ensuring that distinct application spaces never share files [src/everos/core/persistence/memory_root.py:57-60](). The reserved identifier `"default"` materializes as `default_app` and `default_project` on disk.

```text
<memory-root>/                              default ~/.everos
├── <app_id>/                               user-visible; "default" → default_app
│   └── <project_id>/                       "default" → default_project
│       ├── users/
│       │   └── <user_id>/
│       │       ├── user.md                 (Single-file rewrite: profile)
│       │       ├── episodes/               (Daily-log append)
│       │       │   └── episode-YYYY-MM-DD.md
│       │       ├── .atomic_facts/          (Daily-log append: hidden)
│       │       │   └── atomic_fact-YYYY-MM-DD.md
│       │       └── .foresights/            (Daily-log append: hidden)
│       │           └── foresight-YYYY-MM-DD.md
│       ├── agents/
│       │   └── <agent_id>/
│       │       ├── .cases/                 (Daily-log append: hidden)
│       │       └── skills/                 (Skill-named dir)
│       │           └── skill_<name>/
│       │               ├── SKILL.md
│       │               ├── references/     (optional)
│       │               └── scripts/        (optional)
│       └── knowledge/                      (Three-tier hierarchy)
│           └── <category>/
│               └── <title_docid>/
│                   ├── index.md
│                   └── <topic_slug>.md
├── .index/                                 (System-managed, rebuildable)
│   ├── sqlite/                             (system.db)
│   └── lancedb/                            (<kind>.lance vector tables)
├── ome.toml                                (Hot-reloaded OME strategy overrides)
└── .tmp/                                   (Staging for atomic writes)
```

Sources: [src/everos/core/persistence/memory_root.py:1-60]().

---

## Three Storage Strategies

EverOS assigns each business memory kind to one of three on-disk mutation patterns:

| Strategy | Filename / Pattern | Mutation Pattern | Examples |
| :--- | :--- | :--- | :--- |
| **Daily-log append** | `<FILE_PREFIX>-<YYYY-MM-DD>.md` | Append entries | Episode, Atomic Fact, Foresight, Agent Case |
| **Single-file rewrite** | `user.md` | Overwrite file | User Profile |
| **Skill/Knowledge Dir** | `skill_<name>/SKILL.md` | Overwrite file | Agent Skills, Knowledge Topics |

Sources: [src/everos/core/persistence/markdown/frontmatter.py:185-192]().

---

## Frontmatter Chassis and Entry Encoding

### YAML Frontmatter
Every `.md` file starts with a YAML frontmatter block delimited by `---` [src/everos/core/persistence/markdown/frontmatter.py:6-10](). The structural chassis is defined using Pydantic v2 via `BaseFrontmatter`, validating `id`, `type`, and `schema_version` [src/everos/core/persistence/markdown/frontmatter.py:136-163]().

### Entry Markers
Inside daily-log files, individual memory entries are enclosed in HTML comments to keep the file format human-readable:
```markdown
<!-- entry:<entry_id> -->
...content...
<!-- /entry:<entry_id> -->
```
The `<entry_id>` follows the encoding format: `<prefix>_<YYYYMMDD>_<NNNNNNNN>` (an 8-digit sequence restarting daily per scope) [src/everos/core/persistence/markdown/__init__.py:1-7]().

Sources: [src/everos/core/persistence/markdown/frontmatter.py:43-112](), [src/everos/core/persistence/markdown/__init__.py:1-7]().

---

## Path-Traversal Hardening (CWE-22)

EverOS relies on a shared `sanitize_dirname` helper function to sanitize free-text inputs (such as skill names or knowledge titles) before using them as filesystem directory or file segments [src/everos/core/persistence/markdown/path_safety.py:1-26]().

- **NFC Normalization**: Collapses decomposed Unicode characters into precomposed forms [src/everos/core/persistence/markdown/path_safety.py:39-52]().
- **Character Filtering**: Replaces spaces with underscores and strips characters outside the safe set `[a-zA-Z0-9_\-.]` [src/everos/core/persistence/markdown/path_safety.py:53-57]().
- **Degenerate Fallback**: Explicitly rejects empty strings, `"."`, and `".."` inputs by falling back to a default safe string [src/everos/core/persistence/markdown/path_safety.py:59-66]().
- **Idempotency**: Guarantees `sanitize_dirname(sanitize_dirname(x)) == sanitize_dirname(x)` [src/everos/core/persistence/markdown/path_safety.py:20-26]().

Additionally, Pydantic field validators act as a second line of defense rejecting any skill names containing path separators [src/everos/core/persistence/markdown/frontmatter.py:39-40]().

Sources: [src/everos/core/persistence/markdown/path_safety.py:38-83](), [src/everos/core/persistence/markdown/frontmatter.py:39-40]().

---

## Writers and Readers

### MarkdownWriter (Atomic Engine)
The [`MarkdownWriter`](../src/everos/core/persistence/markdown/writer.py) class provides atomic file write operations by writing data to a temporary file (`.<name>.tmp.<uuid>`) in the target directory and invoking `os.replace` to rename it atomically [src/everos/core/persistence/markdown/__init__.py:49-50](). It enforces an in-process per-path `asyncio.Lock` to serialize concurrent read-modify-write tasks [src/everos/core/persistence/markdown/__init__.py:1-27]().

### AgentSkillWriter and AgentSkillReader
The [`AgentSkillWriter`](../src/everos/infra/persistence/markdown/writers/agent_skill_writer.py) manages the directory + progressive disclosure layout, overwriting `SKILL.md` files while managing optional `references/` and `scripts/` sibling components. Its companion [`AgentSkillReader`](../src/everos/infra/persistence/markdown/readers/agent_skill_reader.py) serves as the **strong-consistency source of truth** for skill cluster membership and bypasses eventual consistency lags in LanceDB.

### KnowledgeWriter
The [`KnowledgeWriter`](../src/everos/infra/persistence/markdown/writers/knowledge_writer.py) implements the three-tier hierarchy: Category (L0), Document (L1), and Topic (L2). Each execution of `write()` performs a delete-and-recreate sequence on the document directory to prevent stale topic files from lingering and uses `sanitize_dirname` for identifiers.

Sources: [src/everos/core/persistence/markdown/__init__.py:49-50]().

---

## System Mapping Diagrams

### From Memory Concepts to Code Entities: Skill & Profile Layout

```mermaid
graph TD
    NaturalLanguageSpace["NaturalLanguageSpace"] --> CodeEntitySpace["CodeEntitySpace_Persistence"]

    subgraph NaturalLanguageSpace
        S[""Skill: Python Expert""]
        U[""User Profile: Alice""]
    end

    subgraph CodeEntitySpace_Persistence
        SD["sanitize_dirname"]
        ASW["AgentSkillWriter"]
        MW["MarkdownWriter"]
        ASP["agents/.../skills/skill_python_expert/SKILL.md"]
        UP["users/alice/user.md"]
        
        S -->|SanitizedBy| SD
        SD -->|UsedBy| ASW
        ASW -->|Path| ASP
        
        U -->|RewrittenBy| MW
        MW -->|Path| UP
    end
```
Sources: [src/everos/core/persistence/markdown/path_safety.py:38-83](), [src/everos/core/persistence/markdown/__init__.py:49-50]().

### From Knowledge Topics to Code Entities: Knowledge Hierarchy

```mermaid
graph TD
    NaturalLanguageSpaceKnowledge["NaturalLanguageSpace_Knowledge"] --> CodeEntitySpaceKnowledge["CodeEntitySpace_KnowledgePersistence"]

    subgraph NaturalLanguageSpaceKnowledge
        KCat[""Category: Engineering""]
        KDoc[""Document: API Guide""]
        KTop[""Topic: Authentication""]
    end

    subgraph CodeEntitySpaceKnowledge
        SD["sanitize_dirname"]
        KW["KnowledgeWriter"]
        MDW["MarkdownWriter"]
        KPath["knowledge/Engineering/api_guide/authentication.md"]
        
        KCat -->|SanitizedBy| SD
        KDoc -->|SanitizedBy| SD
        KTop -->|SanitizedBy| SD
        
        SD -->|UsedBy| KW
        KW -->|Invokes| MDW
        MDW -->|Path| KPath
    end
```
Sources: [src/everos/core/persistence/markdown/path_safety.py:38-83](), [src/everos/core/persistence/markdown/__init__.py:49-50]().

---

## Key Classes and Functions

- **`MarkdownWriter`**: The base engine handling atomic file updates via temporary staging and `asyncio.Lock` synchronization [src/everos/core/persistence/markdown/__init__.py:49-50]().
- **`MarkdownReader`**: Reads and parses markdown files containing frontmatter and entry markers [src/everos/core/persistence/markdown/__init__.py:49-49]().
- **`sanitize_dirname`**: The central path-safety primitive used across writers to prevent path traversal vulnerabilities [src/everos/core/persistence/markdown/path_safety.py:38-83]().
- **`BaseFrontmatter`**: Pydantic base model validating `id`, `type`, and `schema_version` [src/everos/core/persistence/markdown/frontmatter.py:136-163]().
- **`DailyLogPathMixin`**: Shared logic generating `path_glob()` patterns for daily-log storage types [src/everos/core/persistence/markdown/frontmatter.py:185-207]().

Sources: [src/everos/core/persistence/markdown/__init__.py:49-50](), [src/everos/core/persistence/markdown/path_safety.py:38-83](), [src/everos/core/persistence/markdown/frontmatter.py:136-207]().

---

# Page: SQLite State and Queue Repositories

# SQLite State and Question Repositories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/everos/core/persistence/sqlite/engine.py](src/everos/core/persistence/sqlite/engine.py)
- [src/everos/infra/persistence/sqlite/repos/md_change_state.py](src/everos/infra/persistence/sqlite/repos/md_change_state.py)
- [src/everos/infra/persistence/sqlite/tables/md_change_state.py](src/everos/infra/persistence/sqlite/tables/md_change_state.py)
- [tests/unit/test_core/test_sqlite_pool_config.py](tests/unit/test_core/test_sqlite_pool_config.py)
- [tests/unit/test_infra/test_sqlite/test_repos/test_md_change_state.py](tests/unit/test_infra/test_sqlite/test_repos/test_md_change_state.py)

</details>



## Purpose and Scope
This page documents the SQLite persistence adapter (`sqlite_manager`), business table schemas (`md_change_state`, `memcell`, `cluster`, `conversation_status`, `unprocessed_buffer`, `knowledge`, `reflection_report`), repository implementations, the cascade change queue, Log Sequence Number (LSN) tracking, and the `aiosqlite` asynchronous driver integration [src/everos/infra/persistence/sqlite/__init__.py:1-28]().

Sources: [src/everos/infra/persistence/sqlite/__init__.py:1-28](), [src/everos/core/persistence/sqlite/engine.py:22-82]()

---

## Architecture Overview, Connection Pooling, and PRAGMAs

The SQLite persistence layer serves as the operational state engine of EverOS. While Markdown files act as the single source of truth for memory content, SQLite tracks system metadata, active sessions, and the asynchronous cascade synchronization queue. 

The implementation relies on `aiosqlite` for non-blocking asynchronous execution and `sqlmodel` (combining Pydantic and SQLAlchemy 2.0) for schema definitions and ORM mapping [src/everos/infra/persistence/sqlite/__init__.py:25-33](). Database files reside under the `.index/sqlite/` directory of the active memory root.

### Engine Factory and Bounded Pooling
Engine creation is handled by `create_system_engine` in `src/everos/core/persistence/sqlite/engine.py` [src/everos/core/persistence/sqlite/engine.py:22-82](). To prevent connection leaks or unbounded checkout waits from locking the process, the connection pool parameters are explicitly configured rather than inherited from defaults [src/everos/core/persistence/sqlite/engine.py:48-78]`:
*   `pool_size`: Default `5` connections [tests/unit/test_core/test_sqlite_pool_config.py:39]().
*   `max_overflow`: Default `10` extra connections [tests/unit/test_core/test_sqlite_pool_config.py:40]().
*   `pool_timeout_seconds`: Bounded to `30.0` seconds so pool exhaustion raises an explicit, retryable timeout error rather than hanging silently [tests/unit/test_core/test_sqlite_pool_config.py:41]().
*   `pool_recycle_seconds`: Default `1800` seconds [tests/unit/test_core/test_sqlite_pool_config.py:42]().
*   `pool_pre_ping`: Enabled (`True`) to validate connections on checkout [tests/unit/test_core/test_sqlite_pool_config.py:43]().

Additionally, a pool saturation listener logs warnings when checked-out connections reach or exceed total capacity (`pool_size + max_overflow`), providing immediate operational visibility during high-concurrency bursts [src/everos/core/persistence/sqlite/engine.py:85-115]().

### Per-Connection PRAGMAs
Because PRAGMAs are connection-scoped in SQLite, a `connect` event listener automatically applies required tuning parameters on every new underlying database connection [src/everos/core/persistence/sqlite/engine.py:1-7,117-141]`:
*   **Journal Mode**: `WAL` (Write-Ahead Logging) for concurrent readers and a single writer [tests/unit/test_core/test_sqlite_pool_config.py:107]().
*   **Synchronous Mode**: `NORMAL` for high write performance while guaranteeing durability across WAL checkpoints.
*   **Busy Timeout**: Configured via `busy_timeout_ms` to gracefully absorb lock contention [src/everos/core/persistence/sqlite/engine.py:133]().
*   **Temp Store**: `MEMORY` to accelerate temporary sorting and grouping operations [src/everos/core/persistence/sqlite/engine.py:132]().

Sources: [src/everos/core/persistence/sqlite/engine.py:22-140](), [tests/unit/test_core/test_sqlite_pool_config.py:36-64]()

---

## Core Tables and Repository Singletons

The system database (`system.db`) houses several operational tables mapped to concrete repositories re-exported through the top-level package to satisfy architectural import rules [src/everos/infra/persistence/sqlite/__init__.py:13-24]():

| Table Name | Purpose | Code Entity / Repository |
| :--- | :--- | :--- |
| `md_change_state` | Durable queue tracking file changes, states, and retries for the cascade daemon. | `MdChangeState` / `_MdChangeStateRepo` [src/everos/infra/persistence/sqlite/tables/md_change_state.py:22-30](), [src/everos/infra/persistence/sqlite/repos/md_change_state.py:87-88]() |
| `memcell` | Ledger storing memory extraction boundaries and chunk state. | `Memcell` / `memcell_repo` [src/everos/infra/persistence/sqlite/__init__.py:19](), [src/everos/infra/persistence/sqlite/__init__.py:57]() |
| `cluster` | Tracks episode groupings used during reflection and user profile consolidation. | `Cluster` / `cluster_repo` [src/everos/infra/persistence/sqlite/__init__.py:51]() |
| `conversation_status` | Maintains ongoing conversation states and ingestion timestamps. | `ConversationStatus` / `conversation_status_repo` [src/everos/infra/persistence/sqlite/__init__.py:53]() |
| `unprocessed_buffer` | Temporary buffer holding raw incoming messages prior to boundary extraction. | `UnprocessedBuffer` / `unprocessed_buffer_repo` [src/everos/infra/persistence/sqlite/__init__.py:59]() |
| `knowledge_document` | Stores L1 document metadata and status for the Knowledge Base subsystem. | `KnowledgeDocumentRow` / `knowledge_document_repo` [src/everos/infra/persistence/sqlite/__init__.py:20](), [src/everos/infra/persistence/sqlite/__init__.py:54]() |
| `reflection_report` | Records outputs and logs generated by offline reflection runs. | `ReflectionReport` / `reflection_report_repo` [src/everos/infra/persistence/sqlite/__init__.py:21](), [src/everos/infra/persistence/sqlite/__init__.py:58]() |

Sources: [src/everos/infra/persistence/sqlite/__init__.py:30-60](), [src/everos/infra/persistence/sqlite/repos/__init__.py:1-37]()

---

## The Cascade Queue (`md_change_state`) and LSN Tracking

The `md_change_state` table drives the synchronization between Markdown storage and the LanceDB search index [src/everos/infra/persistence/sqlite/tables/md_change_state.py:1-11](). 

### State Machine
A change event cycles through the following states managed by `_MdChangeStateRepo` [src/everos/infra/persistence/sqlite/repos/md_change_state.py:19-26]():
1.  `pending`: Newly enqueued or re-enqueued path awaiting worker processing [src/everos/infra/persistence/sqlite/repos/md_change_state.py:21]().
2.  `processing`: Internal exclusive claim state set when a worker picks up the item [src/everos/infra/persistence/sqlite/repos/md_change_state.py:22]().
3.  `done`: Handler executed successfully [src/everos/infra/persistence/sqlite/repos/md_change_state.py:23]().
4.  `failed`: Handler encountered an unrecoverable error or exhausted its retry budget. The `retryable` boolean determines whether `cascade fix` can re-enqueue it [src/everos/infra/persistence/sqlite/repos/md_change_state.py:24-26]().

### Log Sequence Number (LSN) Tracking
Every row receives an monotonically increasing Log Sequence Number (`lsn`) derived via `MAX(lsn) + 1` during `upsert` [src/everos/infra/persistence/sqlite/repos/md_change_state.py:127-128](). Workers process pending items ordered by `lsn` (`ORDER BY lsn LIMIT N`) to guarantee fair scheduling [src/everos/infra/persistence/sqlite/tables/md_change_state.py:83-86]().

Title: "Markdown Change Ingestion Flow"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        MD_File["episode-2026-05-12.md"]
    end

    subgraph "Code_Entity_Space"
        Watcher["Watcher"]
        Scanner["Scanner"]
        Repo["_MdChangeStateRepo.upsert"]
        Model["MdChangeState"]
    end

    subgraph "Persistence_Space"
        DB["system.db"]
    end

    MD_File -- "inotify_FSEvents" --> Watcher
    MD_File -- "file_stat" --> Scanner
    Watcher -- "repo.upsert" --> Repo
    Scanner -- "repo.upsert" --> Repo
    Repo -- "uses" --> Model
    Model -- "aiosqlite_execute" --> DB
```
Sources: [src/everos/infra/persistence/sqlite/tables/md_change_state.py:22-118](), [src/everos/infra/persistence/sqlite/repos/md_change_state.py:1-26](), [src/everos/infra/persistence/sqlite/repos/md_change_state.py:95-170]()

---

## Synchronization, MTIME Tolerance, and Retry Logic

To prevent redundant indexing cycles and handle transient external failures (e.g., temporary LLM or vector store outages), the repository implements specialized reconciliation helpers.

### MTIME Tolerance and Retry Budget
*   **`MTIME_TOLERANCE_SECONDS`**: Set to `0.01` seconds to absorb SQLite `REAL` timestamp round-trip precision loss (~5 µs), preventing floating-point drift from re-triggering file changes [src/everos/infra/persistence/sqlite/repos/md_change_state.py:42-54]().
*   **Retry Count Preservation**: When a scanner re-enqueues a failed row with an unchanged file modification time (`mtime`), the SQLite UPSERT uses a `CASE` statement to preserve the existing `retry_count`. If the file content is edited (`mtime` changes), the counter resets to `0` [src/everos/infra/persistence/sqlite/repos/md_change_state.py:156-165]().
*   **`QueueSummary`**: Aggregates counts for CLI status commands, tracking pending (including active processing), done, and failed (retryable vs. permanent) rows alongside max LSN tracking [src/everos/infra/persistence/sqlite/repos/md_change_state.py:58-85]().

Title: "SQLite Repository and Table Mapping"
```mermaid
graph LR
    subgraph "Code_Entities"
        SQL_Mgr["sqlite_manager"]
        CS_Repo["_MdChangeStateRepo"]
        KB_Repo["KnowledgeDocumentRepo"]
        MC_Repo["MemcellRepo"]
    end

    subgraph "SQLite_Database"
        DB_File["system.db"]
        T_Queue["md_change_state"]
        T_KB["knowledge_document"]
        T_Mem["memcell"]
    end

    SQL_Mgr -- "get_session_factory()" --> DB_File
    CS_Repo -- "manages" --> T_Queue
    KB_Repo -- "manages" --> T_KB
    MC_Repo -- "manages" --> T_Mem
    T_Queue -- "LSN_tracking" --> DB_File
```
Sources: [src/everos/infra/persistence/sqlite/repos/md_change_state.py:42-85](), [tests/unit/test_infra/test_sqlite/test_repos/test_md_change_state.py:99-132](), [src/everos/infra/persistence/sqlite/__init__.py:34-60]()

---

# Page: Derived Index Backends: LanceDB and Milvus

# Derived Index Backends: LanceDB and Milvus

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/everos/config/default.toml](src/everos/config/default.toml)
- [src/everos/config/settings.py](src/everos/config/settings.py)
- [src/everos/core/persistence/lancedb/repository.py](src/everos/core/persistence/lancedb/repository.py)
- [src/everos/entrypoints/cli/commands/cascade.py](src/everos/entrypoints/cli/commands/cascade.py)
- [src/everos/infra/persistence/lancedb/__init__.py](src/everos/infra/persistence/lancedb/__init__.py)
- [src/everos/memory/cascade/__init__.py](src/everos/memory/cascade/__init__.py)
- [src/everos/memory/cascade/_backfill.py](src/everos/memory/cascade/_backfill.py)
- [tests/integration/test_cascade_cli_integration.py](tests/integration/test_cascade_cli_integration.py)
- [tests/unit/test_core/test_persistence/test_lancedb/test_repository.py](tests/unit/test_core/test_persistence/test_lancedb/test_repository.py)
- [tests/unit/test_memory/test_cascade/test_backfill_optimize.py](tests/unit/test_memory/test_cascade/test_backfill_optimize.py)

</details>



## Purpose and Scope
This section covers the pluggable derived-index architecture in EverOS, which decouples the Markdown storage (the definitive source of truth) from high-performance vector and full-text search indexes [src/everos/config/default.toml:53-56](). EverOS provides two production-grade adapters under this port:
1. **LanceDB**: The default embedded vector database stored locally within the memory root directory [src/everos/config/default.toml:45-56]().
2. **Milvus / Zilliz**: A remote distributed vector database backend configured via `[milvus]` settings [src/everos/config/default.toml:57-64]().

Additionally, this page documents collection naming prefixes, startup verification workflows, the shared predicate/filter compilation layer, and how `import-linter` enforces architectural separation between ports and adapters.

---

## Configuration and Backend Selection
The derived index backend is selected globally via configuration settings. By default, EverOS initializes with the embedded LanceDB backend [src/everos/config/default.toml:53-56]().

```toml
[index]
backend = "lancedb"

[milvus]
uri = ""
token = ""
db_name = ""
consistency_level = "Session"
collection_prefix = "everos"
```
*Sources: `src/everos/config/default.toml` [src/everos/config/default.toml:53-64]()*

Configuration precedence follows the standard EverOS layered resolution:
1. Shipped defaults (`src/everos/config/default.toml`) [src/everos/config/default.toml:1-10]()
2. User configuration (`<root>/everos.toml`) [src/everos/config/default.toml:1-10]()
3. Environment variables (`EVEROS_INDEX__BACKEND`, `EVEROS_MILVUS__URI`, `EVEROS_MILVUS__TOKEN`, etc.) [src/everos/config/default.toml:1-10]()
4. Programmatic overrides [src/everos/config/default.toml:1-10]()

---

## Embedded LanceDB Backend (Default)
The embedded LanceDB adapter provides zero-infrastructure vector persistence, running entirely in-process using local storage blocks.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["MemoryIngestion"] --> B["CascadeDaemon"]
    end
    subgraph "CodeEntitySpace"
        B --> C["LanceRepoBase"]
        C --> D["BaseLanceTable"]
        D --> E["LanceDBAsyncTable"]
        E --> F["DiskMemoryRootLanceDBDir"]
    end
    
    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
*Sources: `src/everos/core/persistence/lancedb/repository.py` [src/everos/core/persistence/lancedb/repository.py:1-22](), `src/everos/infra/persistence/lancedb/__init__.py` [src/everos/infra/persistence/lancedb/__init__.py:1-25]()*

### Implementation & Lifecycle
- **Connection Management**: Managed lazily via process-wide singletons in `lancedb_manager` [src/everos/infra/persistence/lancedb/__init__.py:1-7]().
- **Table Schemas**: Concrete schemas (`Episode`, `AtomicFact`, `Foresight`, `AgentCase`, `AgentSkill`, `UserProfile`, `KnowledgeTopic`) extend `BaseLanceTable` [src/everos/infra/persistence/lancedb/__init__.py:47-54]().
- **Repository Pattern**: `LanceRepoBase` and `LanceDailyLogRepoBase` handle CRUD operations, pagination, vector ANN searches, and full-text search (FTS) via Tantivy [tests/unit/test_core/test_persistence/test_lancedb/test_repository.py:1-14]().
- **Write-Lock Pool & Timeouts**: Critical sections on table writes utilize bounded `asyncio.Lock` acquisition with strict timeouts (`_WRITE_TIMEOUT_SECONDS = 15.0`, `_REBUILD_TIMEOUT_SECONDS = 300.0`) to fail fast if storage locks wedge [src/everos/core/persistence/lancedb/repository.py:31-70]().
- **Schema & Index Migrations**: Startup routines execute `migrate_fts_indexes()` and table schema verification under a file-system memory root lock to prevent cross-process race conditions [src/everos/infra/persistence/lancedb/__init__.py:91-118]().

---

## Remote Milvus/Zilliz Backend
For enterprise scaling or distributed deployments, EverOS supports remote Milvus servers or Zilliz Cloud instances. 

### Configuration & Constraints
- **Milvus Lite Paths**: Local file-based Milvus Lite paths are explicitly unsupported; the backend requires a remote `uri` and authentication `token` [src/everos/config/default.toml:57-60]().
- **Collection Naming**: Collections are namespaced using the configured `collection_prefix` combined with the entity type (e.g., `${collection_prefix}_episode`) [src/everos/config/default.toml:57-64]().
- **Consistency Levels**: Supports configurable consistency levels such as `Session`, `Bounded`, or `Strong`, defaulting to `Session` to balance read-your-writes freshness with performance [src/everos/config/default.toml:57-62]().

---

## Shared Predicate and Filter Compilation Layer
To maintain backend agnosticism between LanceDB and Milvus, EverOS implements an intermediate query and predicate expression layer.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["SearchManagerQuery"] --> B["FilterNodeDSL"]
    end
    subgraph "CodeEntitySpace"
        B --> C["PredicateAST"]
        C --> D["LanceDBExpressionCompiler"]
        C --> E["MilvusExpressionCompiler"]
        D --> F["LanceDBTableFindWhere"]
        E --> G["MilvusQuerySearch"]
    end
    
    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
```
*Sources: `src/everos/memory/cascade/_backfill.py` [src/everos/memory/cascade/_backfill.py:48-69]()*

The compilation layer abstracts operators (`eq`, `any_of`, `is_null`, etc.) into structured AST nodes that adapters translate into their respective query dialects (SQL-like string filters for LanceDB vs boolean expression strings for Milvus).

---

## Architectural Isolation via Import-Linter
EverOS enforces clean Hexagonal/DDD architectural boundaries. The derived index ports are completely isolated from concrete infrastructure adapters (`lancedb` vs `milvus`) through strict import rules verified by `import-linter`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["DomainModelLayer"] --> B["IndexPortInterface"]
    end
    subgraph "CodeEntitySpace"
        B -.-> C["LanceDBAdapter"]
        B -.-> D["MilvusAdapter"]
    end
    
    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
```
*Sources: `src/everos/memory/cascade/_backfill.py` [src/everos/memory/cascade/_backfill.py:48-69]()*

- **Dependency Rule**: Core memory logic and service use cases depend exclusively on abstract index ports and repositories.
- **Adapter Independence**: Concrete persistence modules (`infra/persistence/lancedb` and `infra/persistence/milvus`) implement these ports without leaking database-specific client types into upper business domains.

---

# Page: Configuration and Settings

# Configuration and Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [docs/configuration.md](docs/configuration.md)
- [docs/multimodal.md](docs/multimodal.md)
- [src/everos/config/default.toml](src/everos/config/default.toml)
- [src/everos/config/settings.py](src/everos/config/settings.py)
- [src/everos/templates/env.template](src/everos/templates/env.template)

</details>



The configuration layer in EverOS manages the system's operational parameters, ranging from infrastructure connection strings (SQLite, LanceDB) to LLM provider details, observability exports, and strategy scheduling. It utilizes a multi-layered override system, allowing for flexible deployments across different environments.

## Settings Schema and Loading

EverOS uses Pydantic Settings for type-safe configuration. The schema is defined in `src/everos/config/settings.py` [src/everos/config/settings.py:1-21]() and categorized into functional blocks.

### Settings Hierarchy
The `Settings` class aggregates several sub-settings:
*   **`MemorySettings`**: Configures the system `timezone` [src/everos/config/settings.py:62-84]().
*   **`ApiSettings`**: HTTP server bind configuration (host/port) [src/everos/config/settings.py:86-102]().
*   **`SqliteSettings`**: Database tuning parameters like `busy_timeout_ms` and `journal_mode` [src/everos/config/settings.py:104-146]().
*   **`LanceDBSettings`**: Vector database consistency levels and cache sizes [src/everos/config/settings.py:269-281]().
*   **`LLMSettings` / `EmbeddingSettings` / `RerankSettings`**: API keys, base URLs, and model names for AI providers [src/everos/config/settings.py:148-238]().
*   **`MultimodalSettings`**: Configuration for the multimodal parsing extra, including concurrency and local file security [src/everos/config/settings.py:137-165]().
*   **`CascadeSettings`**: Manages maintenance cadences, including optimize, prune, and rebuild intervals [src/everos/config/settings.py:241-266]().
*   **`ObservabilitySettings`**: Manages OpenTelemetry (OTLP) exports and Langfuse-specific recall scoring [src/everos/config/settings.py:318-360]().

### Load Priority and Caching
The `load_settings` function resolves configuration using the following precedence:
1.  **Default TOML**: `src/everos/config/default.toml` [src/everos/config/settings.py:39]().
2.  **User TOML**: `<root>/everos.toml` (optional; root resolved by `resolve_root`) [src/everos/config/settings.py:5-6]().
3.  **Environment Variables**: Prefixed with `EVEROS_`, using double underscores for nesting (e.g., `EVEROS_SQLITE__BUSY_TIMEOUT_MS` maps to `[sqlite].busy_timeout_ms`) [src/everos/config/settings.py:8-15]().
4.  **Programmatic Overrides**: Arguments passed directly to the `Settings` constructor [src/everos/config/settings.py:9]().

The `load_settings` function is wrapped in `functools.cache` [src/everos/config/settings.py:27](); tests that mutate environment variables must call `load_settings.cache_clear()` to invalidate the runtime state [src/everos/config/settings.py:19-20]().

Sources: [src/everos/config/settings.py:1-360](), [src/everos/config/default.toml:1-168](), [src/everos/config/__init__.py:1-40]()

---

## Memory Root Resolution

The memory root is the base directory for all Markdown truth files, the `.index/` directory (LanceDB), and the `.system.db` (SQLite). It is resolved independently of the settings object via `resolve_root` [src/everos/config/settings.py:43-59]().

| Priority | Source | Implementation |
|---|---|---|
| 1 (High) | CLI Flag | `explicit` arg passed to `resolve_root` [src/everos/config/settings.py:54-55]() |
| 2 | Environment Var | `EVEROS_ROOT` [src/everos/config/settings.py:56-58]() |
| 3 (Low) | Default | `~/.everos` [src/everos/config/settings.py:40]() |

To prevent multiple processes from corrupting the memory root (especially during LanceDB schema migrations or SQLite WAL operations), EverOS implements a process-wide exclusive lock via `memory_root_lock` [src/everos/core/persistence/locking.py:67-87](). This uses `fcntl.flock` on the `.lock` anchor file within the root [src/everos/core/persistence/locking.py:89-107](). Acquisition polls every 0.5s [src/everos/core/persistence/locking.py:57-59]() up to a default timeout of 1800s [src/everos/core/persistence/locking.py:38-40]().

Sources: [src/everos/config/settings.py:43-59](), [src/everos/core/persistence/locking.py:1-151](), [src/everos/config/default.toml:4-9]()

---

## Configuration Files and Environment Templates

EverOS ships with default TOML configurations and environment templates to bootstrap deployments:
*   **`default.toml`**: The baseline configuration shipped within `src/everos/config/default.toml` [src/everos/config/default.toml:1-159]().
*   **`default_ome.toml`**: Shipped template for the Offline Memory Engine (OME) background strategy scheduling.
*   **`env.template` / `.env.example`**: Located at root or templates directory, providing clear examples for container and process environment variable overrides using `EVEROS_<SECTION>__<KEY>` syntax [src/everos/templates/env.template:1-50](), [.env.example:1-50]().

Sources: [src/everos/config/default.toml:1-159](), [src/everos/templates/env.template:1-50](), [.env.example:1-50]()

---

## Data Flow: Config to Code Entities (Diagram 1)

The following diagram bridges the "Natural Language/Config Space" to the "Code Entity Space," showing how TOML/Env variables map to internal Pydantic models and infrastructure components.

Configuration Mapping
```mermaid
graph TD
    subgraph "ConfigSpace"
        CFG_LLM["[llm] model, api_key"]
        CFG_MEM["[memory] timezone"]
        CFG_SQL["[sqlite] busy_timeout_ms"]
        CFG_OBS["[observability] enabled, endpoint"]
        CFG_CAS["[cascade] optimize_heartbeat_seconds"]
        CFG_EMB["[embedding] model, api_key"]
        CFG_RERANK["[rerank] provider, model"]
    end

    subgraph "CodeEntitySpace_Pydantic"
        S_LLM["LLMSettings"]
        S_MEM["MemorySettings"]
        S_SQL["SqliteSettings"]
        S_OBS["ObservabilitySettings"]
        S_CAS["CascadeSettings"]
        S_EMB["EmbeddingSettings"]
        S_RERANK["RerankSettings"]
        S_ROOT["Settings"]
    end

    subgraph "InfrastructureLayer"
        I_LLM["build_llm_provider()"]
        I_ROOT["resolve_root()"]
        I_SQL["sqlite_manager.py"]
        I_OTEL["TracingLifespanProvider"]
        I_CAS["CascadeWorker"]
        I_EMB["build_embedding_provider()"]
        I_RERANK["build_rerank_provider()"]
    end

    CFG_LLM --> S_LLM
    CFG_MEM --> S_MEM
    CFG_SQL --> S_SQL
    CFG_OBS --> S_OBS
    CFG_CAS --> S_CAS
    CFG_EMB --> S_EMB
    CFG_RERANK --> S_RERANK

    S_LLM & S_MEM & S_SQL & S_OBS & S_CAS & S_EMB & S_RERANK --> S_ROOT

    S_LLM --> I_LLM
    S_MEM --> I_ROOT
    S_SQL --> I_SQL
    S_OBS --> I_OTEL
    S_CAS --> I_CAS
    S_EMB --> I_EMB
    S_RERANK --> I_RERANK
```
Sources: [src/everos/config/settings.py:62-315](), [src/everos/config/default.toml:13-168](), [src/everos/core/persistence/locking.py:32-36](), [src/everos/component/llm/factory.py:12-40](), [src/everos/component/embedding/factory.py:20-51](), [src/everos/component/rerank/factory.py:26-81]()

---

## LanceDB, Milvus, Knowledge, and Observability Sections

*   **LanceDB (`[lancedb]`)**: Configures read consistency intervals and index cache sizes [src/everos/config/default.toml:45-52]().
*   **Milvus (`[milvus]`)**: Remote Milvus or Zilliz Cloud configuration including URIs, tokens, consistency levels, and collection prefixes [src/everos/config/default.toml:57-64]().
*   **Knowledge Base**: Managed via storage rules and category boosts integrated into search and extraction paths.
*   **Observability (`[observability]`)**: Configures OpenTelemetry exporters, endpoints, service names, content capture flags, and Langfuse integration keys [src/everos/config/settings.py:318-360]().

Sources: [src/everos/config/default.toml:45-64](), [src/everos/config/settings.py:318-360]()

---

## Cascade Maintenance Settings

Maintenance cadences for the Cascade subsystem are configurable via the `CascadeSettings` block in `everos.toml` [src/everos/config/settings.py:241-266]().

| Setting | Default | Description |
|---|---|---|
| `optimize_heartbeat_seconds` | `60.0` | Frequency of the background maintenance loop [src/everos/config/default.toml:153](). |
| `optimize_prune_interval_seconds` | `300.0` | Interval for pruning old LanceDB versions (requires write lock) [src/everos/config/default.toml:154](). |
| `optimize_prune_retention_seconds` | `60.0` | How long pruned data is retained before final deletion [src/everos/config/default.toml:157](). |
| `optimize_rebuild_interval_seconds` | `43200.0` | Interval for full index rebuilds (12 hours) [src/everos/config/default.toml:159](). |

Sources: [src/everos/config/settings.py:241-266](), [src/everos/config/default.toml:149-160]()

---

## Prompt Slot System and Three-Layer Overlay (Diagram 2)

Prompt slots are a specialized configuration layer for LLM prompts, decoupling extraction logic from specific templates. The system uses YAML for multiline template ergonomics [docs/prompt_slots.md:74-82]().

### Three-Layer Overlay
Prompts are resolved through a three-layer hierarchy [docs/prompt_slots.md:17-23]():
1.  **Layer 1: Package Defaults**: Shipped inside the `everos` package defaults under `config/prompt_slots/`.
2.  **Layer 2: App-Level Overrides**: User-defined templates in the `~/.everos/prompt_slots/` directory.
3.  **Layer 3: Runtime Overrides**: Provided at the call site (e.g., via API request parameters).

Effective resolution follows the rule: Layer 3 wins → Layer 2 → Layer 1 [docs/prompt_slots.md:25-28]().

Prompt Resolution Flow
```mermaid
sequenceDiagram
    participant Extractor as "ExtractPipeline"
    participant Loader as "PromptLoader"
    participant YamlLoader as "YamlConfigLoader"
    participant Default as "Package Defaults (Layer 1)"
    participant Override as "User Overrides (Layer 2)"

    Extractor->>Loader: load("episode_extract")
    Loader->>YamlLoader: find("episode_extract")
    YamlLoader->>Default: Read bundled .yaml
    YamlLoader->>Override: Check ~/.everos/prompt_slots/
    Override-->>YamlLoader: User template (if exists)
    YamlLoader-->>Loader: Merged Template
    Loader-->>Extractor: template string or None
```
Sources: [docs/prompt_slots.md:1-99](), [src/everos/config/settings.py:3-9]()

---

# Page: REST API Reference

# REST API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api.md](docs/api.md)
- [docs/cascade_runbook.md](docs/cascade_runbook.md)
- [docs/openapi.json](docs/openapi.json)
- [pyproject.toml](pyproject.toml)
- [src/everos/core/errors.py](src/everos/core/errors.py)
- [src/everos/entrypoints/api/app.py](src/everos/entrypoints/api/app.py)
- [src/everos/memory/search/dto.py](src/everos/memory/search/dto.py)
- [tests/unit/test_entrypoints/test_api/test_api_versioning.py](tests/unit/test_entrypoints/test_api/test_api_versioning.py)
- [tests/unit/test_entrypoints/test_cli/test_cascade_root_position.py](tests/unit/test_entrypoints/test_cli/test_cascade_root_position.py)
- [use-cases/claude-code-plugin/skills/memory-tools.md](use-cases/claude-code-plugin/skills/memory-tools.md)
- [uv.lock](uv.lock)

</details>



The EverOS REST API provides a unified interface for managing the lifecycle of conversational and agentic memories. It exposes endpoints for high-speed message ingestion, multi-modal memory retrieval (keyword, vector, hybrid, agentic, and `llm_multiround`), knowledge base management, and paginated browsing of extracted memory entities.

The API is built using FastAPI [src/everos/entrypoints/api/app.py:98-106]() and follows a structured layered architecture. The API uses a dual-prefix routing strategy: `/api/v2` is the canonical prefix aligned with EverOS Cloud, while `/api/v1` is retained as a legacy compatibility alias [docs/api.md:54-61](). Both prefixes resolve to the exact same handlers with identical request/response contracts [src/everos/entrypoints/api/app.py:130-153](), [tests/unit/test_entrypoints/test_api/test_api_versioning.py:31-48](). 

Sources: [docs/api.md:39-62](), [src/everos/entrypoints/api/app.py:98-155](), [tests/unit/test_entrypoints/test_api/test_api_versioning.py:1-48]()

---

## Overview and Core Conventions

### Base URL, Versioning, and Content Type
The server binds by default to `127.0.0.1:8000` [docs/api.md:41-44](). All `POST` endpoints require `Content-Type: application/json` [docs/api.md:65-66]().

| Setting | Default | Configuration Override |
|---|---|---|
| Host | `127.0.0.1` | `EVEROS_API__HOST` or `--host` [docs/api.md:41-43]() |
| Port | `8000` | `EVEROS_API__PORT` or `--port` [docs/api.md:41-44]() |
| Canonical Prefix | `/api/v2` | Cloud-aligned [docs/api.md:54-55]() |
| Legacy Alias | `/api/v1` | Backward compatibility [docs/api.md:55-58]() |

Business endpoints are grouped under `/api/v2/memory/`, `/api/v2/ome/`, and `/api/v2/knowledge/` [docs/api.md:47-49](). Operational probes like `GET /health` and `GET /metrics` are unversioned and outside the application contract [docs/api.md:50-52](), [src/everos/entrypoints/api/app.py:127-130](), [docs/openapi.json:9-50]().

### Response Envelope and Authentication
Successful responses wrap payloads in a standard envelope containing a server-generated `request_id` (32 lowercase hex characters) [docs/api.md:75-84]() for distributed tracing and log correlation [src/everos/entrypoints/api/app.py:120-125](). EverOS ships with **no built-in authentication**; deployments rely on network isolation or external gateways [docs/api.md:68-73]().

### Eventual Consistency and Scope Validation
Writes to Markdown are synchronous, while vector and FTS index updates are processed asynchronously by the in-process cascade daemon [docs/api.md:92-97](). Memory is partitioned using `app_id` and `project_id` [docs/api.md:149-152](), with strict path-traversal hardening preventing directory traversal [src/everos/core/errors.py:109-117]().

Sources: [docs/api.md:41-105](), [src/everos/entrypoints/api/app.py:120-155](), [docs/openapi.json:9-50](), [src/everos/core/errors.py:109-117]()

---

### System Entity Mapping

Title: "API to Service Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        POST_ADD["POST_ADD"] -- "/api/v2/memory/add" --> APP["FastAPIApp"]
        POST_SEARCH["POST_SEARCH"] -- "/api/v2/memory/search" --> APP
        POST_GET["POST_GET"] -- "/api/v2/memory/get" --> APP
        POST_KNOWLEDGE["POST_KNOWLEDGE"] -- "/api/v2/knowledge/documents" --> APP
    end

    subgraph "CodeEntitySpace"
        APP -- "create_app" --> MEM_SVC["memorize"]
        APP --> SEARCH_SVC["search"]
        APP --> GET_SVC["get"]
        APP --> KNOW_SVC["knowledge"]
        MEM_SVC -- "memorize.py" --> MD_WRITER["MarkdownWriter"]
        KNOW_SVC -- "knowledge.py" --> MD_WRITER
        SEARCH_SVC -- "SearchManager" --> LDB_MGR["LanceDBManager"]
    end

    subgraph "Persistence"
        MD_WRITER -- "MarkdownWriter" --> MD_FILES["MarkdownFiles"]
        LDB_MGR -- "LanceDBManager" --> LANCEDB["LanceDBTable"]
    end
```
Sources: [docs/api.md:28-34](), [docs/openapi.json:51-246](), [src/everos/entrypoints/api/app.py:40-48](), [src/everos/entrypoints/api/app.py:130-147]()

Title: "Data Flow and Consistency"
```mermaid
graph LR
    subgraph "IngestionFlow"
        REQ["HTTPRequest"] -- "POST /add" --> WRITER["MarkdownWriter"]
        WRITER -- "Sync Write" --> MD_TRUTH["MarkdownTruth"]
        MD_TRUTH -. "FileSystemEvents" .-> CASCADE["CascadeDaemon"]
    end

    subgraph "RetrievalFlow"
        SEARCH["SearchRequest"] -- "POST /search" --> RECALLER["SearchManager"]
        RECALLER -- "Query" --> LDB_INDEX["LanceDBIndex"]
        CASCADE -- "Async Sync" --> LDB_INDEX
    end

    subgraph "CodeEntities"
        WRITER -- "MarkdownWriter" --> MD_TRUTH
        CASCADE -- "CascadeOrchestrator" --> LDB_INDEX
        RECALLER -- "SearchManager" --> LDB_INDEX
    end
```
Sources: [docs/api.md:92-103](), [src/everos/entrypoints/api/app.py:32-38](), [src/everos/entrypoints/api/app.py:130-147]()

---

## Error Handling and Error Codes

Exceptions raised across domain and service layers are mapped to standardized HTTP status codes and machine-readable `ErrorCode` string constants [src/everos/core/errors.py:21-41]().

| HTTP Status | `ErrorCode` | Description |
|---|---|---|
| `404` | `NOT_FOUND` | Requested resource does not exist [src/everos/core/errors.py:29-29]() |
| `409` | `CONFLICT` | Operation conflicts with existing state [src/everos/core/errors.py:30-30]() |
| `422` | `INVALID_INPUT` | Input fails domain rules or validation [src/everos/core/errors.py:31-31]() |
| `422` | `EXTRACTION_EMPTY` | Pipeline produced no output [src/everos/core/errors.py:32-32]() |
| `400` | `BAD_REQUEST` | Malformed request or path traversal attempt [src/everos/core/errors.py:33-33]() |
| `415` | `UNSUPPORTED_FORMAT` | File format not supported [src/everos/core/errors.py:34-34]() |
| `503` | `EXTERNAL_SERVICE_UNAVAILABLE` | External provider (LLM/Embed) is down [src/everos/core/errors.py:35-35]() |
| `422` | `CAPABILITY_UNAVAILABLE` | Required tier/provider not configured [src/everos/core/errors.py:36-36]() |
| `500` | `CONFIGURATION_ERROR` | Required setting missing or invalid [src/everos/core/errors.py:37-37]() |
| `500` | `INTERNAL_ERROR` | Unhandled server exception [src/everos/core/errors.py:38-38]() |

Sources: [src/everos/core/errors.py:21-41]()

---

## Endpoint Groups and Child Pages

The API surface is organized into logical sub-domains. Detailed specifications are maintained in the following child pages:

- **[Memory Add, Flush, and Get Endpoints](#6.1)** — Reference for `POST /api/v2/memory/add`, `POST /api/v2/memory/flush`, and `POST /api/v2/memory/get`, including schemas for `MessageItem`, `ContentItem`, `ToolCall`, and the `FilterNode` DSL. For details, see [Memory Add, Flush, and Get Endpoints](#6.1).
- **[Memory Search Endpoint and Search Methods](#6.2)** — Reference for `POST /api/v2/memory/search`, covering the `SearchMethod` enum (`keyword`, `vector`, `hybrid`, `agentic`, `llm_multiround`), owner-type routing, filters, and tiered availability. For details, see [Memory Search Endpoint and Search Methods](#6.2).
- **[Knowledge Base API](#6.3)** — Complete reference for `/api/v2/knowledge/*` endpoints: document uploads, categories taxonomy, search, and topic retrieval. For details, see [Knowledge Base API](#6.3).
- **[OME Trigger, Cascade Quiesce, and Error Reference](#6.4)** — Reference for manual task triggering via `POST /api/v2/ome/trigger`, queue draining via `POST /api/v2/cascade/quiesce`, and error mapping. For details, see [OME Trigger, Cascade Quiesce, and Error Reference](#6.4).
- **[Migration Guide: Upgrading EverOS](#6.5)** — Developer upgrade guide covering version transitions, Milvus backend integration, LanceDB schema v2, and API versioning rules. For details, see [Migration Guide: Upgrading EverOS](#6.5).

Sources: [docs/api.md:28-34](), [src/everos/entrypoints/api/app.py:130-153]()

---

# Page: Memory Add, Flush, and Get Endpoints

# Memory Add, Flush, and Get Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api.md](docs/api.md)
- [docs/cascade_runbook.md](docs/cascade_runbook.md)
- [src/everos/entrypoints/api/routes/memorize.py](src/everos/entrypoints/api/routes/memorize.py)
- [tests/unit/test_entrypoints/test_api/test_routes/test_memorize_route_validation.py](tests/unit/test_entrypoints/test_api/test_routes/test_memorize_route_validation.py)
- [use-cases/claude-code-plugin/skills/memory-tools.md](use-cases/claude-code-plugin/skills/memory-tools.md)

</details>



This page provides a detailed technical reference for the core memory lifecycle endpoints in EverOS (`POST /api/v2/memory/add`, `POST /api/v2/memory/flush`, and `POST /api/v2/memory/get`). It covers ingestion DTO schemas, multimodal content processing, forced boundary flushing, paginated entity browsing by `GetMemoryType`, and the `FilterNode` DSL.

Sources: `docs/api.md` [docs/api.md:1-32](), `src/everos/entrypoints/api/routes/memorize.py` [src/everos/entrypoints/api/routes/memorize.py:1-12]()

---

## 1. Memory Ingestion: POST /api/v2/memory/add

The primary entry point for conversational data is `POST /api/v2/memory/add` [src/everos/entrypoints/api/routes/memorize.py:174-190](). This endpoint accepts a list of messages and routes them through the memory pipeline.

### API Versioning and Routing
As of EverOS v1.2.0, `/api/v2` is the canonical prefix [docs/api.md:54-54](). Every business endpoint is also served under `/api/v1` as a legacy compatibility alias [docs/api.md:55-56]().

### Request Structure and Multimodality
The request uses the `MemorizeAddRequest` DTO [src/everos/entrypoints/api/routes/memorize.py:115-137](). Each message is represented as a `MessageItemDTO`, which can contain multiple `ContentItemDTO` objects or a single text string.

*   **MessageItemDTO**: Includes `sender_id`, `sender_name`, `role` (`user`, `assistant`, `tool`), `timestamp` (Unix epoch ms), `content`, `tool_calls`, and `tool_call_id` [src/everos/entrypoints/api/routes/memorize.py:89-113]().
*   **ContentItemDTO**: Supports multimodal ingestion including `text`, `image`, `audio`, `doc`, `pdf`, `html`, and `email` with optional `uri`, `base64`, `ext`, `name`, and `extras` fields [src/everos/entrypoints/api/routes/memorize.py:75-87](). Non-text modalities are parsed via the optional parser subsystem.
*   **ToolCallDTO**: Captures structured agent actions via `ToolCallDTO` and `ToolFunctionDTO`, containing `id`, `type` (default `"function"`), and `function` arguments [src/everos/entrypoints/api/routes/memorize.py:64-73]().

### Path Safety and Scoping
Every request is partitioned by `app_id` and `project_id` [src/everos/entrypoints/api/routes/memorize.py:117-128]().
*   **PathSafeId**: A specialized type (`PathSafeId`) that enforces a character whitelist (`^[a-zA-Z0-9_.@+-]+$`) and explicitly rejects `.` and `..` to prevent path traversal attacks [src/everos/entrypoints/api/routes/memorize.py:25-58]().
*   **Sender Validation**: `sender_id` is validated against path-safety patterns to ensure safe directory segments on disk [tests/unit/test_entrypoints/test_api/test_routes/test_memorize_route_validation.py:31-45]().

### Deferring Extraction
The `defer_extraction` boolean flag allows clients to persist messages into the durable `unprocessed_buffer` SQLite table without running boundary detection or extraction immediately [src/everos/entrypoints/api/routes/memorize.py:130-136](). A subsequent `/flush` call commits the batch [docs/api.md:93-110]().

### Status Transitions
The response `AddResponseData` [src/everos/entrypoints/api/routes/memorize.py:139-141]() returns a `status` field:
*   **`accumulated`**: Messages are stored in the buffer; no extraction triggered.
*   **`extracted`**: A conversational boundary was detected and processed into an `Episode` and associated memory cells [src/everos/entrypoints/api/routes/memorize.py:183-190]().

**Memory Ingestion Sequence**
```mermaid
sequenceDiagram
    participant Client
    participant API ["Route: add_memory (memorize.py)"]
    participant Service ["memorize() (everos.service.memorize)"]
    participant Pipeline ["UserMemoryPipeline / AgentMemoryPipeline"]
    participant MD ["Markdown Persistence"]

    Client->>API: "POST /api/v2/memory/add"
    API->>Service: "memorize(payload, defer_extraction)"
    Service->>Service: "ingest_process(messages)"
    alt "defer_extraction == True"
        Service-->>API: "status: accumulated"
    else "defer_extraction == False"
        Service->>Pipeline: "run(cells)"
        Pipeline->>MD: "EpisodeWriter.write()"
        Pipeline-->>Service: "status: extracted"
    end
    Service-->>API: "AddResponseData"
    API-->>Client: "SuccessEnvelope"
```
Sources: `src/everos/entrypoints/api/routes/memorize.py` [src/everos/entrypoints/api/routes/memorize.py:25-190](), `tests/unit/test_entrypoints/test_api/test_routes/test_memorize_route_validation.py` [tests/unit/test_entrypoints/test_api/test_routes/test_memorize_route_validation.py:31-90]()

---

## 2. Forced Extraction: POST /api/v2/memory/flush

The `POST /api/v2/memory/flush` endpoint forces the system to treat the current buffer for a given `session_id` as a completed session and triggers the extraction pipeline immediately [src/everos/entrypoints/api/routes/memorize.py:193-218]().

*   **Implementation**: Delegates to the `memorize` service with an empty message list and boundary enforcement [src/everos/entrypoints/api/routes/memorize.py:204-212]().
*   **OSS-Only Scope**: This endpoint is OSS-only; cloud editions handle boundary timing server-side [src/everos/entrypoints/api/routes/memorize.py:198-202]().
*   **Response**: Returns `FlushResponseData` containing a `status` of either `extracted` or `no_extraction` [src/everos/entrypoints/api/routes/memorize.py:160-162]().

Sources: `src/everos/entrypoints/api/routes/memorize.py` [src/everos/entrypoints/api/routes/memorize.py:193-218](), `docs/api.md` [docs/api.md:30-30]()

---

## 3. Paginated Retrieval: POST /api/v2/memory/get

The `POST /api/v2/memory/get` endpoint provides paginated browsing over structured memory backends based on `GetMemoryType`.

### GetMemoryType and Partitioning
Requests specify an owner and `memory_type`:
*   **`episode`**: Narrative summaries of past conversation sessions (`user` owner type).
*   **`profile`**: Long-term user traits and preferences fetched via KV-by-owner lookup.
*   **`atomic_fact`**: Granular extracted facts (`user` owner type).
*   **`agent_case`**: Specific task trajectories and intents (`agent` owner type).
*   **`agent_skill`**: Refined procedures and maturity scores (`agent` owner type).

Sources: `docs/api.md` [docs/api.md:27-27](), `src/everos/entrypoints/api/routes/memorize.py` [src/everos/entrypoints/api/routes/memorize.py:1-218]()

---

## 4. The FilterNode DSL and Filtering Adapter

Complex scalar filtering during retrieval is driven by the `FilterNode` DSL and compiled via adapter layers.

*   **Base Scope**: Automatically injects scoping clauses for `owner_id`, `owner_type`, `app_id`, `project_id`, and `deprecated_by IS NULL` (omitted for agent tables).
*   **Combinators**: Supports top-level `AND` and `OR` grouping combinators alongside flat multi-field equality shorthand.
*   **Operators**: Handles comparison operators (`gte`, `lt`, `ne`, `in`) and translates array column filters into backend expressions.
*   **Security Restrictions**: Reserved fields (`owner_id`, `owner_type`) and unknown attributes inside `filters` raise a validation error.

Sources: `docs/api.md` [docs/api.md:25-25](), `src/everos/entrypoints/api/routes/memorize.py` [src/everos/entrypoints/api/routes/memorize.py:1-218]()

---

## 5. System Mapping: Natural Language to Code Space

The following diagrams bridge the REST API surface to internal service orchestration and persistence layers.

**API Entry Point Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        "IngestChat"["Ingest Chat"]
        "ForceExtraction"["Force Extraction"]
        "ListMemories"["List Memories"]
    end

    subgraph "CodeEntitySpace"
        API["everos.entrypoints.api.routes.memorize"]
        MemSvc["everos.service.memorize.memorize()"]
        MDWriter["everos.infra.persistence.markdown.EpisodeWriter"]
    end

    subgraph "InfrastructureLayer"
        MD["Markdown Files (.md)"]
        SQLite["SQLite (md_change_state)"]
        Lance["LanceDB (Vector Index)"]
    end

    IngestChat -- "POST /add" --> API
    ForceExtraction -- "POST /flush" --> API
    ListMemories -- "POST /get" --> API
    
    API -- "calls" --> MemSvc
    MemSvc -- "writes" --> MDWriter
    MDWriter -- "truth" --> MD
    
    MD -- "cascade watch" --> SQLite
    SQLite -- "sync" --> Lance
```
Sources: `src/everos/entrypoints/api/routes/memorize.py` [src/everos/entrypoints/api/routes/memorize.py:1-218](), `docs/api.md` [docs/api.md:92-105]()

**Entity Mapping: Natural Language to Code Space**
```mermaid
classDiagram
    class "UserConversation" {
        +String user_input
        +File attachment
    }

    class "MessageItemDTO" {
        +String sender_id
        +ContentItemDTO[] content
    }

    class "Episode" {
        +String title
        +String content
        +DateTime timestamp
    }

    class "AddResponseData" {
        +int message_count
        +String status
    }

    "UserConversation" ..> "MessageItemDTO" : "POST /add"
    "MessageItemDTO" ..> "AddResponseData" : "Service returns status"
    "MessageItemDTO" ..> "Episode" : "Extracted into Markdown"
```
Sources: `src/everos/entrypoints/api/routes/memorize.py` [src/everos/entrypoints/api/routes/memorize.py:64-142](), `docs/api.md` [docs/api.md:1-159]()

---

# Page: Memory Search Endpoint and Search Methods

# Memory Search Endpoint and Search Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/everos/core/errors.py](src/everos/core/errors.py)
- [src/everos/core/observability/tracing/scores.py](src/everos/core/observability/tracing/scores.py)
- [src/everos/entrypoints/api/app.py](src/everos/entrypoints/api/app.py)
- [src/everos/memory/search/dto.py](src/everos/memory/search/dto.py)
- [src/everos/memory/search/llm_multiround.py](src/everos/memory/search/llm_multiround.py)
- [src/everos/memory/search/manager.py](src/everos/memory/search/manager.py)
- [src/everos/service/search.py](src/everos/service/search.py)
- [tests/unit/test_core/test_observability/test_scores.py](tests/unit/test_core/test_observability/test_scores.py)
- [tests/unit/test_entrypoints/test_api/test_api_versioning.py](tests/unit/test_entrypoints/test_api/test_api_versioning.py)
- [tests/unit/test_memory/test_search/test_manager.py](tests/unit/test_memory/test_search/test_manager.py)

</details>



## Purpose and Scope
The `POST /api/v2/memory/search` endpoint provides structured retrieval across user and agent memory spaces in EverOS. It exposes five search methods via the `SearchMethod` enum (`keyword`, `vector`, `hybrid`, `agentic`, `llm_multiround`), enforces a hard partition on `owner_type`, applies a recursive `FilterNode` DSL for metadata constraints, and delegates to the read-only `SearchManager` [src/everos/memory/search/manager.py:25-26]().

Sources: [src/everos/memory/search/manager.py:25-26](), [src/everos/memory/search/dto.py:31-38]()

## Search Endpoint Overview and Request Routing
The FastAPI route is registered at `/api/v2/memory/search` and aliased at `/api/v1/memory/search` [src/everos/entrypoints/api/app.py:139-148]() via `everos.entrypoints.api.routes.search`. It accepts a `SearchRequest` DTO and returns a `SearchResponse` containing typed result arrays.

### Request Parameters and Validation
The `SearchRequest` [src/everos/memory/search/dto.py:71-141]() validates incoming search parameters:
- `user_id` / `agent_id`: Mutually exclusive owners (XOR validation via `_validate_user_xor_agent`) [src/everos/memory/search/dto.py:116-120]().
- `app_id` / `project_id`: Isolation scope (defaults to `"default"`) [src/everos/memory/search/dto.py:88-89]().
- `query`: Natural language search string (min length 1) [src/everos/memory/search/dto.py:92]().
- `method`: `SearchMethod` enum, defaulting to `SearchMethod.HYBRID` [src/everos/memory/search/dto.py:93]().
- `top_k`: Result limit (-1 for unlimited, capped at 100, or `1..100`) [src/everos/memory/search/dto.py:94]().
- `radius` / `min_score`: Similarity threshold and post-fusion relevance floor [src/everos/memory/search/dto.py:95-96]().
- `filters`: Optional recursive `FilterNode` object [src/everos/memory/search/dto.py:114]().

### Response Structure
The `SearchData` DTO contains categorized result arrays:
- User space: `episodes`, `profiles`. `atomic_facts` are nested inside `SearchEpisodeItem`, never returned as a top-level array [src/everos/memory/search/dto.py:9-10]().
- Agent space: `agent_cases`, `agent_skills` [src/everos/memory/search/dto.py:6-7]().

Sources: [src/everos/entrypoints/api/routes/search.py:1-22](), [src/everos/memory/search/dto.py:71-141](), [src/everos/entrypoints/api/app.py:139-148]()

## Search Methods and Tiered Availability
EverOS defines five search methods in the `SearchMethod` enum [src/everos/memory/search/dto.py:31-50]():
- `keyword`: BM25 full-text search via Tantivy in LanceDB (Tier 1, no external providers required).
- `vector`: Approximate Nearest Neighbor (ANN) search (Tier 2, requires embedding provider).
- `hybrid`: Weighted vector + BM25 score fusion with RRF expansion (Tier 2, requires embedding provider).
- `agentic`: Two-round retrieval loop using an LLM to refine queries and evaluate results (Tier 3, requires LLM and embedding).
- `llm_multiround`: Iterative multi-round retrieval with per-sub-query RRF blocks and a pluggable `RoundDecider` (Tier 3, requires LLM, embedding, and decider configuration) [src/everos/memory/search/dto.py:38-50]().

| Method | Enum Value | Tier & Requirements | Use Case |
| :--- | :--- | :--- | :--- |
| Keyword | `keyword` | Tier 1 (No provider) | Exact identifiers, names, or CJK bigram match |
| Vector | `vector` | Tier 2 (Embedding) | Semantic conceptual similarity |
| Hybrid | `hybrid` | Tier 2 (Embedding) | Balanced keyword + semantic retrieval |
| Agentic | `agentic` | Tier 3 (LLM + Embedding) | Complex queries requiring reasoning |
| LLM Multi-Round | `llm_multiround` | Tier 3 (LLM + Embedding + Decider) | Iterative multi-hop fact gathering |

Sources: [src/everos/memory/search/dto.py:31-50](), [src/everos/service/search.py:8-18]()

## SearchManager Orchestration and Partitioning
`SearchManager` acts as the read-only orchestrator [src/everos/memory/search/manager.py:25-26](). It enforces a hard partition by `owner_type`:
- `user` -> `episodes` (+ `profiles` when `include_profile=true`) [src/everos/memory/search/manager.py:5]().
- `agent` -> `agent_cases` + `agent_skills` [src/everos/memory/search/manager.py:6-7]().

Diagram: Search Routing and Execution Flow
```mermaid
graph TD
    subgraph "EntrypointLayer [everos.entrypoints.api.routes.search]"
        API["POST /api/v2/memory/search"]
    end

    subgraph "ServiceLayer [everos.service.search]"
        SS["search()"]
    end

    subgraph "MemorySearchDomain [everos.memory.search]"
        SM["SearchManager"]
        SR["SearchRequest"]
        SH["heap_expand & rrf"]
    end

    subgraph "RecallModules [everos.memory.search.recall]"
        EP["EpisodeRecaller"]
        AC["AgentCaseRecaller"]
        AS["AgentSkillRecaller"]
        AF["AtomicFactRecaller"]
        PR["ProfileRecaller"]
    end

    subgraph "Persistence [everos.infra.persistence]"
        LM["LanceDBManager"]
    end

    API --> SS
    SS --> SM
    SM --> SR
    SM -- "owner_type=user" --> EP
    SM -- "owner_type=user" --> AF
    SM -- "owner_type=user" --> PR
    SM -- "owner_type=agent" --> AC
    SM -- "owner_type=agent" --> AS
    EP --> LM
    AF --> LM
    PR --> LM
    AC --> LM
    AS --> LM
    SM --> SH
    SH --> SearchResponse
```
Sources: [src/everos/entrypoints/api/routes/search.py:19-22](), [src/everos/memory/search/manager.py:1-75](), [src/everos/service/search.py:113-115]()

## FilterNode DSL and Compilation
Metadata filtering is performed via the recursive `FilterNode` DTO (`AND`, `OR`, and arbitrary scalar fields) [src/everos/memory/search/dto.py:53-66](). The `compile_filters` function translates the DSL into LanceDB SQL `where` clauses [src/everos/memory/search/filters.py:88-104]().

- **Reserved Fields**: `owner_id`, `owner_type`, `app_id`, and `project_id` are automatically injected from request context [src/everos/memory/search/filters.py:80-82](). Overriding them raises a `FilterError` [src/everos/memory/search/filters.py:141-144]().
- **Array Columns**: Fields like `sender_id` map to array columns using DataFusion's `array_has` operator [src/everos/memory/search/filters.py:73]().

Sources: [src/everos/memory/search/dto.py:53-66](), [src/everos/memory/search/filters.py:68-144](), [tests/unit/test_memory/test_search/test_filters.py:1-210]()

## Natural Language Space to Code Entity Space Mapping
The following diagram illustrates how natural language search inputs and filters bridge to the internal code representations and query structures.

Diagram: Natural Language to Code Entity Space Mapping
QuerySpaceMapping["Natural Language Space to Code Entity Space"]
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NLQuery["'Find recent auth bugs reported by alice'"]
        NLFilters["'session_id = sess_123'"]
    end

    subgraph "CodeEntitySpace"
        DTO["SearchRequest (src/everos/memory/search/dto.py)"]
        Node["FilterNode (src/everos/memory/search/dto.py)"]
        Comp["compile_filters (src/everos/memory/search/filters.py)"]
        Mgr["SearchManager (src/everos/memory/search/manager.py)"]
        SQL["LanceDB WHERE Clause"]
    end

    NLQuery --> DTO
    NLFilters --> Node
    DTO --> Mgr
    Node --> Comp
    Comp --> SQL
    Mgr --> SQL
```
Sources: [src/everos/memory/search/dto.py:71-115](), [src/everos/memory/search/filters.py:88-120](), [src/everos/memory/search/manager.py:25-70]()

## Observability, Scoring, and Consistency
EverOS records telemetry for search operations via OpenTelemetry and the `RecallScoreSink` [src/everos/core/observability/tracing/scores.py:79-115]().

- **Calibrated Scores**: Methods like `HYBRID` and `AGENTIC` report `recall_top_score` (calibrated to $[0, 1]$) and `recall_hit` verdicts [src/everos/core/observability/tracing/scores.py:46-48]().
- **Raw Scores**: Methods like `KEYWORD` report `recall_top_score_raw` to prevent uncalibrated BM25 scores from corrupting dashboard aggregations [src/everos/core/observability/tracing/scores.py:45-47]().
- **Non-blocking Push**: Scores are enqueued with $O(1)$ complexity and dispatched out-of-band by a background worker [src/everos/core/observability/tracing/scores.py:8-12]().
- **Consistency**: Search indices are updated asynchronously by the cascade daemon, offering eventual consistency relative to Markdown storage [docs/api.md:93-103]().

Sources: [src/everos/core/observability/tracing/scores.py:1-115](), [tests/unit/test_core/test_observability/test_scores.py:127-155]()

---

# Page: Knowledge Base API

# Knowledge Base API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/rules/module-docstring.md](.claude/rules/module-docstring.md)
- [QUICKSTART.md](QUICKSTART.md)
- [docs/api.md](docs/api.md)
- [docs/cascade_runbook.md](docs/cascade_runbook.md)
- [docs/how-memory-works.md](docs/how-memory-works.md)
- [docs/knowledge.md](docs/knowledge.md)
- [docs/reflection.md](docs/reflection.md)
- [use-cases/claude-code-plugin/skills/memory-tools.md](use-cases/claude-code-plugin/skills/memory-tools.md)

</details>



The Knowledge Base API provides a complete reference for `/api/v2/knowledge/*` endpoints, covering document upload, listing, detail retrieval, replacement, patching, deletion, category taxonomy, knowledge search, and topic fetching. Canonically served under `/api/v2/` (with `/api/v1/` retained as a legacy compatibility alias), this subsystem manages unstructured documents and extracts them into a structured, searchable three-tier hierarchy [docs/openapi.json:51-219](), [docs/knowledge.md:1-7]().

Sources: [docs/openapi.json:51-219](), [docs/knowledge.md:1-7]()

---

## Hierarchy and Storage Layout

EverOS organizes knowledge into three distinct levels (`L0 Category`, `L1 Document`, `L2 Topic`), mapping natural language concepts to structured storage entities on disk [docs/knowledge.md:29-37]().

| Level | Name | Description | Code Entity / Storage |
| :--- | :--- | :--- | :--- |
| **L0** | **Category** | High-level taxonomy buckets (e.g., `"Technology"`, `"Finance"`). | `.taxonomy.md` / `category_id` [docs/knowledge.md:34](), [docs/knowledge.md:153-156]() |
| **L1** | **Document** | A single uploaded file (PDF, HTML, DOCX, MD). | `index.md` / `knowledge_document` table [docs/knowledge.md:35](), [docs/knowledge.md:59]() |
| **L2** | **Topic** | Granular sections extracted from a Document. | `<N>_<Name>.md` / `knowledge_topic` table [docs/knowledge.md:36](), [docs/knowledge.md:60]() |

The `KnowledgeWriter` handles the physical directory structure under `knowledge/`, ensuring path-traversal safety via `sanitize_dirname` [docs/knowledge.md:55-71]().

```text
~/.everos/<app>/<project>/knowledge/
├── .taxonomy.md                <-- L0: Category definitions (YAML frontmatter)
├── <CategoryName>/             <-- L0 Directory (sanitized)
│   └── <DocTitle>_<DocID>/     <-- L1 Directory (sanitized)
│       ├── index.md            <-- L1: Document metadata + summary (type: knowledge_document)
│       ├── 1_<TopicName>.md    <-- L2: Topic content (type: knowledge_topic)
│       └── _original/          <-- Preservation of uploaded binary
```

Sources: [docs/knowledge.md:29-71](), [docs/knowledge.md:153-156]()

---

## API Lifecycle Flow

The following diagram illustrates the ingestion, extraction, and asynchronous indexing data flow, bridging natural language spaces with exact code symbols and route definitions in `src/everos/entrypoints/api/routes/knowledge.py` and related service modules.

### Document Ingestion and Indexing Flow

```mermaid
sequenceDiagram
    participant Client
    participant API as "POST /api/v2/knowledge/documents"
    participant Gate as "_require_knowledge_capabilities()"
    participant Service as "create_document()"
    participant Writer as "KnowledgeWriter"
    participant Cascade as "CascadeWorker"
    participant DBs as "Sqlite system.db & LanceDB"

    Client->>API: "multipart/form-data upload"
    API->>Gate: "check embedding & rerank availability"
    Gate-->>API: "available=True"
    API->>Service: "create_document(file, title, category_id)"
    Note over Service: "LLM Topic Extraction Pipeline"
    Service->>Writer: "KnowledgeWriter write()"
    Writer-->>Service: "doc_dir path"
    Service-->>API: "CreateDocumentResult"
    API-->>Client: "200 OK SuccessEnvelope"
    
    Note over Cascade, DBs: "Asynchronous Indexing"
    Cascade->>Writer: "knowledge_document handler"
    Cascade->>DBs: "upsert knowledge_topic table"
```
Sources: [src/everos/entrypoints/api/routes/knowledge.py:68-116](), [src/everos/entrypoints/api/routes/knowledge.py:50-50](), [docs/knowledge.md:14-27]()

---

## Endpoint Reference

All knowledge endpoints are mounted under the `/knowledge` prefix (`/api/v2/knowledge/*` canonical) [src/everos/entrypoints/api/routes/knowledge.py:120-120](). Write and search operations enforce strict provider capability checks via `_require_knowledge_capabilities()` [src/everos/entrypoints/api/routes/knowledge.py:68-116](). Read, list, delete, and metadata-patch routes remain accessible during Tier-1/2 downgrades [src/everos/entrypoints/api/routes/knowledge.py:93-100]().

### Document Management Endpoints

#### POST `/api/v2/knowledge/documents`
Uploads a new document, executing the multimodal extraction pipeline [src/everos/entrypoints/api/routes/knowledge.py:8-8](), [src/everos/entrypoints/api/routes/knowledge.py:50-50]().
- **Content-Type**: `multipart/form-data` [docs/knowledge.md:16-19]()
- **Form Parameters**: `file` (binary), `title` (optional string), `category_id` (optional string) [src/everos/entrypoints/api/routes/knowledge.py:125-127]()
- **Constraints**: Path patterns validate against `_DOC_ID_PATTERN = r"^d_[a-f0-9]{12,32}$"` [src/everos/entrypoints/api/routes/knowledge.py:140-140]().
- **Response**: `DocumentCreateResponse` (`doc_id`, `category_id`, `topic_count`, `source_name`, `md_path`, `original_file_path`) [src/everos/entrypoints/api/routes/knowledge.py:149-158]()

#### GET `/api/v2/knowledge/documents`
Lists documents with pagination (`page`, `page_size`), sorting (`created_at`, `updated_at`, `title`), and optional category filters [src/everos/entrypoints/api/routes/knowledge.py:12-12](), [src/everos/entrypoints/api/routes/knowledge.py:130-132](), [docs/knowledge.md:44]()

#### GET `/api/v2/knowledge/documents/{doc_id}`
Retrieves full document metadata, summary, original file path, and nested topic overviews [src/everos/entrypoints/api/routes/knowledge.py:13-13](), [src/everos/entrypoints/api/routes/knowledge.py:177-190](), [docs/knowledge.md:45]()

#### PUT `/api/v2/knowledge/documents/{doc_id}`
Replaces an existing document via atomic file overwrite and re-extraction, preserving the original `doc_id` [src/everos/entrypoints/api/routes/knowledge.py:9-9](), [src/everos/entrypoints/api/routes/knowledge.py:57-57](), [docs/knowledge.md:149]()

#### PATCH `/api/v2/knowledge/documents/{doc_id}`
Updates mutable metadata (e.g., `title`) or moves the document to a new category, triggering a physical directory move on disk [src/everos/entrypoints/api/routes/knowledge.py:10-10](), [src/everos/entrypoints/api/routes/knowledge.py:56-56](), [docs/knowledge.md:151]()

#### DELETE `/api/v2/knowledge/documents/{doc_id}`
Removes the document directory from disk; the cascade worker asynchronously purges associated entries from SQLite and LanceDB [src/everos/entrypoints/api/routes/knowledge.py:11-11](), [src/everos/entrypoints/api/routes/knowledge.py:51-51](), [docs/knowledge.md:150]()

Sources: [src/everos/entrypoints/api/routes/knowledge.py:8-16](), [src/everos/entrypoints/api/routes/knowledge.py:50-58](), [src/everos/entrypoints/api/routes/knowledge.py:140-190](), [docs/knowledge.md:43-47](), [docs/knowledge.md:147-152]()

---

### Taxonomy and Topic Endpoints

#### GET `/api/v2/knowledge/categories`
Returns the complete L0 category taxonomy defined in `.taxonomy.md` [src/everos/entrypoints/api/routes/knowledge.py:16-16](), [src/everos/entrypoints/api/routes/knowledge.py:54-54](), [docs/knowledge.md:43]()

#### GET `/api/v2/knowledge/topics/{topic_id}`
Retrieves a single L2 topic's full content, labels, and tree position [src/everos/entrypoints/api/routes/knowledge.py:14-14](), [src/everos/entrypoints/api/routes/knowledge.py:53-53](), [docs/knowledge.md:46](). Topic IDs match `_TOPIC_ID_PATTERN = r"^d_[a-f0-9]{12,32}_\d+$"` [src/everos/entrypoints/api/routes/knowledge.py:141-141]().

Sources: [src/everos/entrypoints/api/routes/knowledge.py:14-16](), [src/everos/entrypoints/api/routes/knowledge.py:53-56](), [src/everos/entrypoints/api/routes/knowledge.py:141-141](), [docs/knowledge.md:43-46]()

---

## Knowledge Search and Retrieval Architecture

Knowledge search executes via `POST /api/v2/knowledge/search`, combining BM25 keyword matching, vector semantic search, Reciprocal Rank Fusion (RRF), reranking, and category-aware boosting [docs/knowledge.md:23-27](), [docs/knowledge.md:10.2]().

### Search Pipeline and Code Entities

```mermaid
graph TD
    API["POST /api/v2/knowledge/search"] --> Search["search_knowledge() in service/knowledge.py"]
    Search --> Recaller["KnowledgeTopicRecaller"]
    Recaller --> Lance["LanceDB knowledge_topic table"]
    Recaller --> RRF["ReciprocalRankFusion"]
    RRF --> Rerank["RerankProvider"]
    Rerank --> Boost["CategoryBoostFilter"]
    Boost --> Results["SearchKnowledgeResult"]
```
Sources: [src/everos/entrypoints/api/routes/knowledge.py:15-15](), [src/everos/entrypoints/api/routes/knowledge.py:58-58](), [docs/knowledge.md:23-27](), [docs/knowledge.md:10.2]()

### Search Degradation Guidance

The knowledge subsystem enforces tiered capability compliance:
- **Tier 1 (LLM-only)**: Vector and hybrid searches are unavailable, returning `422 CAPABILITY_UNAVAILABLE` via `_require_knowledge_capabilities()` [src/everos/entrypoints/api/routes/knowledge.py:68-116](), [docs/openapi.json:80-89](). Keyword-only fallback operates where supported.
- **Tier 2 (+Embedding)**: Vector search functions, but lacks Rerank precision [docs/knowledge.md:10.2]().
- **Tier 3 (+Rerank)**: Full hybrid search capability with RRF and reranking enabled [docs/knowledge.md:10.2]().

Metadata management (updates, category patches, and deletions) remains operational across all tiers [src/everos/entrypoints/api/routes/knowledge.py:93-100]().

Sources: [src/everos/entrypoints/api/routes/knowledge.py:68-116](), [docs/knowledge.md:10.2](), [docs/openapi.json:80-89]()

---

# Page: OME Trigger, Cascade Quiesce, and Error Reference

# OME Trigger, Cascade Quiesce, and Error Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/everos/config/default_ome.toml](src/everos/config/default_ome.toml)
- [src/everos/core/errors.py](src/everos/core/errors.py)
- [src/everos/core/persistence/__init__.py](src/everos/core/persistence/__init__.py)
- [src/everos/core/persistence/markdown/__init__.py](src/everos/core/persistence/markdown/__init__.py)
- [src/everos/core/persistence/markdown/path_safety.py](src/everos/core/persistence/markdown/path_safety.py)
- [src/everos/entrypoints/api/app.py](src/everos/entrypoints/api/app.py)
- [src/everos/entrypoints/api/routes/cascade.py](src/everos/entrypoints/api/routes/cascade.py)
- [src/everos/entrypoints/api/routes/ome.py](src/everos/entrypoints/api/routes/ome.py)
- [src/everos/memory/search/dto.py](src/everos/memory/search/dto.py)
- [tests/unit/test_entrypoints/test_api/test_api_versioning.py](tests/unit/test_entrypoints/test_api/test_api_versioning.py)
- [tests/unit/test_entrypoints/test_api/test_routes/test_cascade_quiesce_route.py](tests/unit/test_entrypoints/test_api/test_routes/test_cascade_quiesce_route.py)

</details>



This page details the manual control interface for the Offline Memory Engine (OME), the mechanism for gracefully shutting down the Cascade daemon, and the standardized error handling architecture used across the EverOS HTTP API.

## OME Trigger Endpoint

The OME (Offline Memory Engine) typically operates on a schedule defined in `ome.toml` [src/everos/config/default_ome.toml:1-6](). However, for testing or immediate maintenance, EverOS provides a synchronous trigger endpoint to execute registered strategies on demand.

### POST /api/v2/ome/trigger

Manually triggers a registered OME strategy (e.g., `reflect_episodes`) and waits for its runs to settle. The response reflects the markdown state; for LanceDB index convergence, clients should poll the health endpoint [src/everos/entrypoints/api/routes/ome.py:80-85]().

**Request Schema (`TriggerRequest`):**
| Field | Type | Default | Description |
|---|---|---|---|
| `name` | `string` | — | The unique identifier of the strategy to run (e.g., `"reflect_episodes"`) [src/everos/entrypoints/api/routes/ome.py:30-30](). |
| `timeout` | `float` | `120.0` | Maximum seconds to wait for the engine to go idle [src/everos/entrypoints/api/routes/ome.py:31-31](). |
| `force` | `bool` | `False` | If true, bypasses OME gates (e.g., `enabled=false` in `ome.toml`) [src/everos/entrypoints/api/routes/ome.py:32-32]().

**Success Response (`TriggerResponse`):**
EverOS v1.2.3 widened this response to distinguish dispatch outcomes and surface dead-lettered runs [src/everos/entrypoints/api/routes/ome.py:44-76]().

```json
{
  "status": "ok",
  "name": "reflect_episodes",
  "dispatched": 1,
  "runs": [
    {
      "run_id": "run_abc123",
      "status": "success",
      "error": null
    }
  ]
}
```

- **status**: One of `ok` (settled), `timeout` (still running), or `not_dispatched` (rejected by gates) [src/everos/entrypoints/api/routes/ome.py:64-64]().
- **dispatched**: The number of strategy routes enqueued. `0` if status is `not_dispatched` [src/everos/entrypoints/api/routes/ome.py:66-68]().
- **runs**: A list of `RunSummary` objects. Includes dead-lettered attempts that failed permanently [src/everos/entrypoints/api/routes/ome.py:69-76]().

**Implementation Details:**
- **Route Definition**: Defined in `src/everos/entrypoints/api/routes/ome.py` [src/everos/entrypoints/api/routes/ome.py:22-22]().
- **Deferred Engine Loading**: The route uses a deferred import of `_get_engine` from the memorize service to avoid heavy module-level OME engine initialization [src/everos/entrypoints/api/routes/ome.py:86-89]().
- **Run Summarization**: The `_summarize_runs` helper fetches records from the engine's internal `run_record` SQLite table via `engine.list_runs_by_event_id` [src/everos/entrypoints/api/routes/ome.py:114-120]().

Sources: [src/everos/entrypoints/api/routes/ome.py:22-120](), [src/everos/config/default_ome.toml:1-6]().

## Cascade Quiesce Endpoint

The Cascade daemon continuously synchronizes the derived LanceDB index with the Markdown source of truth. This process involves rewriting files, which can lead to race conditions with long-running read operations if not managed carefully. The `/cascade/quiesce` endpoint provides a mechanism to gracefully stop the Cascade daemon, ensuring the index is fully consistent before read-heavy phases.

### POST /api/v2/cascade/quiesce

This endpoint drains the projection queue, ensuring all pending Markdown changes are reflected in the LanceDB index, and then stops the Cascade subsystem. This prevents further index modifications until the EverOS process is restarted [src/everos/entrypoints/api/routes/cascade.py:1-4]().

**Rationale:**
Long-running search queries (e.g., multi-round retrieval) can take tens of seconds. If the Cascade daemon prunes old LanceDB fragments while such a query is in progress, the query might encounter `LanceError(IO): Object at location ... not found` [src/everos/entrypoints/api/routes/cascade.py:18-20](). Quiescing the cascade before a read-only phase eliminates this race condition.

**Request Schema:**
This endpoint does not require a request body.

**Success Response (`QuiesceResponse`):**
```json
{
  "quiesced": true,
  "drained": 42,
  "pending_before": 42,
  "pending_after": 0,
  "failed_permanent": 2
}
```

- **quiesced**: `true` if the cascade subsystem was running and successfully quiesced; `false` if it was already stopped or never started [src/everos/entrypoints/api/routes/cascade.py:60-62]().
- **drained**: The number of rows processed by the final scan and drain cycle [src/everos/entrypoints/api/routes/cascade.py:63-63]().
- **pending_before**: The number of pending items in the queue before the quiesce operation [src/everos/entrypoints/api/routes/cascade.py:64-64]().
- **pending_after**: The number of pending items remaining after the quiesce operation. A non-zero value indicates the index is not a complete projection of the Markdown [src/everos/entrypoints/api/routes/cascade.py:65-65]().
- **failed_permanent**: The count of files that require `cascade fix` due to permanent failures [src/everos/entrypoints/api/routes/cascade.py:66-68]().

**Implementation Details:**
- **Route Definition**: Defined in `src/everos/entrypoints/api/routes/cascade.py` [src/everos/entrypoints/api/routes/cascade.py:46-46]().
- **Orchestrator Access**: The route retrieves the `CascadeOrchestrator` from the FastAPI application state [src/everos/entrypoints/api/routes/cascade.py:82-83]().
- **Drain-then-Stop Logic**: The `sync_once()` method is called to drain the queue *before* `stop()` is called, ensuring index consistency [src/everos/entrypoints/api/routes/cascade.py:98-99]().
- **Error Handling**: If the cascade subsystem is not running (e.g., disabled via `EVEROS_DISABLE_CASCADE`), a `503 Service Unavailable` HTTP error is returned [src/everos/entrypoints/api/routes/cascade.py:84-91]().

Sources: [src/everos/entrypoints/api/routes/cascade.py:1-121](), [tests/unit/test_entrypoints/test_api/test_routes/test_cascade_quiesce_route.py:1-117]().

## Standardized Error Response Envelope

Every non-2xx response uses a uniform error envelope. The structure includes a `request_id` for correlation and a nested `error` object containing the specific failure details [src/everos/core/errors.py:21-40]().

### Envelope Structure
```json
{
  "request_id": "<32-char hex>",
  "error": {
    "code": "CAPABILITY_UNAVAILABLE",
    "message": "Provider 'embedding' is not configured. Knowledge features require Tier 2+.",
    "timestamp": "2026-07-29T12:24:46+00:00",
    "path": "/api/v2/ome/trigger"
  }
}
```

- **request_id**: Echoed to correlate structured logs and traces.
- **error.code**: A machine-readable string from the `ErrorCode` enum [src/everos/core/errors.py:21-40]().
- **error.timestamp**: ISO-8601 string rendered in the system timezone.
- **error.path**: The API endpoint path where the failure occurred.

Sources: [src/everos/core/errors.py:21-40]().

## Canonical ErrorCodes

EverOS uses standardized `ErrorCode` values defined in the core domain [src/everos/core/errors.py:21-40]().

| ErrorCode | HTTP Status | Description |
|---|---|---|
| `NOT_FOUND` | 404 | Resource (Document, Topic, Strategy) does not exist [src/everos/core/errors.py:29-29](). |
| `CONFLICT` | 409 | State conflict, such as a duplicate resource [src/everos/core/errors.py:30-30](). |
| `INVALID_INPUT` | 400 | Input fails domain validation [src/everos/core/errors.py:31-31](). |
| `EXTRACTION_EMPTY` | 422 | Pipeline produced no output when output was required [src/everos/core/errors.py:32-32](). |
| `BAD_REQUEST` | 400 | Malformed request or path traversal attempt [src/everos/core/errors.py:33-33](). |
| `UNSUPPORTED_FORMAT` | 415 | File type not supported by the multimodal parser [src/everos/core/errors.py:34-34](). |
| `EXTERNAL_SERVICE_UNAVAILABLE` | 503 | External service (LLM, Embedding, Rerank) timed out or failed [src/everos/core/errors.py:35-35](). |
| `CAPABILITY_UNAVAILABLE` | 422 | Feature requires a provider not configured in `everos.toml` [src/everos/core/errors.py:36-36](). |
| `CONFIGURATION_ERROR` | 500 | Mandatory setting missing or invalid at runtime [src/everos/core/errors.py:37-37](). |
| `INTERNAL_ERROR` | 500 | Unhandled server-side exception [src/everos/core/errors.py:38-38](). |
| `PROVIDER_NOT_CONFIGURED` | 422 | Specific provider (llm/embedding/rerank) missing in config [src/everos/core/errors.py:39-39]().

Sources: [src/everos/core/errors.py:21-40]().

## DDD Exception-to-HTTP Mapping

EverOS follows a strict Hexagonal/DDD architecture. Exceptions are raised in domain or infrastructure layers and mapped to HTTP responses at the entrypoint boundary [src/everos/core/errors.py:1-14]().

### Path Traversal Hardening
Identifier fields that become path segments are protected by multiple layers of defense. The `MarkdownWriter` ensures that all write targets resolve within the configured memory root [src/everos/core/persistence/markdown/writer.py:104-134](). Furthermore, `sanitize_dirname` provides a unified primitive for stripping unsafe characters, performing NFC normalization, and enforcing length limits, preventing CWE-22 path traversal vulnerabilities [src/everos/core/persistence/markdown/path_safety.py:38-83]().

### "Error Mapping" Diagram
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'I can't find that OME strategy'"]
        B["'I need vector search but haven't set up OpenAI keys'"]
        C["'This filename is too long'"]
        D["'Path contains .. tokens'"]
    end

    subgraph "Code Entity Space"
        A --> E["KeyError in everos.entrypoints.api.routes.ome.trigger()"]
        E --> E2["everos.core.errors.NotFoundError"]
        B --> F["everos.core.errors.ProviderNotConfiguredError"]
        C --> G["everos.core.errors.InvalidInputError"]
        D --> H["everos.core.errors.PathTraversalError"]
    end

    subgraph "HTTP Response Space"
        E2 --> I["404 NOT_FOUND"]
        F --> J["422 CAPABILITY_UNAVAILABLE"]
        G --> K["400 INVALID_INPUT"]
        H --> L["400 BAD_REQUEST"]
    end
```
Sources: [src/everos/core/errors.py:60-100](), [src/everos/entrypoints/api/routes/ome.py:92-93](), [src/everos/core/persistence/markdown/path_safety.py:38-83]().

## OME Strategy Execution Flow

Manual triggers follow a synchronous path through the entrypoints to the background engine, utilizing the engine's `wait_idle` mechanism to block until the task finishes [src/everos/entrypoints/api/routes/ome.py:102-111]().

### "OME Trigger Execution Flow" Diagram
```mermaid
sequenceDiagram
    participant C as "API Client"
    participant R as "everos.entrypoints.api.routes.ome"
    participant S as "everos.service.memorize"
    participant E as "everos.infra.ome.engine.OfflineEngine"
    participant W as "everos.core.persistence.markdown.MarkdownWriter"

    C->>R: POST /api/v2/ome/trigger {name: "reflect_episodes"}
    R->>S: _get_engine()
    S-->>R: engine: OfflineEngine
    R->>E: trigger_manual("reflect_episodes")
    Note over E: Strategy runs async
    R->>E: wait_idle(timeout=120)
    Note over E: Runs settle or timeout
    E->>W: write_markdown()
    W->>W: sanitize_dirname()
    Note right of W: Path Traversal Guard
    E-->>R: idle: bool
    R->>E: list_runs_by_event_id()
    E-->>R: list[RunRecord]
    R-->>C: TriggerResponse (status, dispatched, runs)
```

### Key Changes and Additions
- **`TriggerResponse.status`**: Now distinguishes `not_dispatched` (all gates rejected) from `ok` (successfully enqueued and settled) [src/everos/entrypoints/api/routes/ome.py:44-61]().
- **`runs` Field**: Surfaces individual attempt outcomes, including `dead_letter` states for failed retries [src/everos/entrypoints/api/routes/ome.py:69-76]().
- **Path Safety**: The `sanitize_dirname` helper is now the central primitive for all directory-naming operations to prevent CWE-22 path traversal, providing NFC normalization and character filtering [src/everos/core/persistence/markdown/path_safety.py:1-83]().
- **`VectorStoreBusyError`**: Introduced as a retryable `InfrastructureError` for LanceDB lock contention, preventing permanent row failure during heavy indexing [src/everos/core/errors.py:132-142]().
- **Cascade Quiesce**: The `POST /api/v2/cascade/quiesce` endpoint was added to allow graceful shutdown of the Cascade daemon, ensuring index consistency before read-heavy operations [src/everos/entrypoints/api/routes/cascade.py:1-121]().

Sources: [src/everos/entrypoints/api/routes/ome.py:44-120](), [src/everos/core/persistence/markdown/path_safety.py:1-83](), [src/everos/core/errors.py:132-142](), [src/everos/entrypoints/api/routes/cascade.py:1-121]().

---

# Page: Migration Guide: Upgrading EverOS

# Migration Guide: Upgrading EverOS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/BRANCH_PROTECTION.md](.github/BRANCH_PROTECTION.md)
- [CHANGELOG.md](CHANGELOG.md)
- [docs/migration-to-1.0.0.md](docs/migration-to-1.0.0.md)
- [docs/release-notes-1.1.0.md](docs/release-notes-1.1.0.md)
- [scripts/check_deprecated_names.py](scripts/check_deprecated_names.py)
- [use-cases/README.md](use-cases/README.md)
- [use-cases/claude-code-plugin/README.md](use-cases/claude-code-plugin/README.md)

</details>



This guide provides a comprehensive technical reference for developers migrating across EverOS versions. It covers the transition to the tiered capability model introduced in v1.2.1, native OpenTelemetry tracing and versioning changes in v1.2.0, legacy routing mappings from pre-1.0.0 versions, and the extensive hardening of background maintenance, path traversal security, and extraction pipelines in v1.2.3. It also includes updates for the Milvus backend, `llm_multiround` search method, and cascade quiesce functionality introduced in v1.3.0 and v1.3.1.

Sources: [CHANGELOG.md:10-113](), [docs/migration-to-1.0.0.md:1-67]()

## EverOS 1.3.1: LLM Multi-Round Retrieval and Benchmark Unification

EverOS 1.3.1 introduces an LLM-guided multi-round retrieval method and unifies the benchmark harness for four long-term memory benchmarks [CHANGELOG.md:10-18]().

### LLM-Guided Multi-Round Episode Retrieval
The `llm_multiround` search method is now available for user memory via `POST /api/v2/memory/search` [CHANGELOG.md:22-23]().
*   **Iterative Retrieval**: Each round fuses BM25 and vector candidates using Reciprocal Rank Fusion (RRF) [CHANGELOG.md:24-25]().
*   **Decider Model**: A separately configurable decider model selects core evidence and identifies remaining gaps [CHANGELOG.md:25-26]().
*   **Configuration**: The new `[decider]` section in `everos.toml` allows independent configuration of the decider model, endpoint, timeout, retry policy, and loop tuning [CHANGELOG.md:28-31](). Empty connection fields inherit from `[llm]` settings [CHANGELOG.md:31-32]().
*   **Degradation**: Existing search response fields are unchanged. Decider failures are recorded in structured logs and optional trace dumps [CHANGELOG.md:26-27]().

### Unified Benchmark Harness
A single runner and four adapters now cover LoCoMo, LongMemEval, EverMemBench, and SubtleMemory [CHANGELOG.md:33-35]().
*   **Features**: Explicit dataset configurations, resumable stage artifacts, deterministic run identities, shared IR metrics, decider preflight checks, and trace validation are included [CHANGELOG.md:35-38]().

### Cascade Snapshot Control
New endpoints `POST /api/v1/cascade/quiesce` and `POST /api/v2/cascade/quiesce` allow draining the Markdown-to-index queue and stopping the cascade subsystem until restart [CHANGELOG.md:39-41](). Startup switches can disable all cascade work or only the filesystem watcher for managed read-only workloads [CHANGELOG.md:41-42]().

### OME Bounded Attempts
One OME strategy attempt now has a default wall-clock timeout of 1,800 seconds and follows the existing retry/dead-letter path on timeout [CHANGELOG.md:43-45](). This can be tuned or disabled via `EVEROS_OME_RUN_TIMEOUT_SECONDS` [CHANGELOG.md:71-73]().

### SQLite Pool Saturation
SQLite pool saturation now fails visibly after a bounded wait, raising an error and emitting saturation diagnostics instead of waiting indefinitely [CHANGELOG.md:46-49]().

### Embedding Request Error Handling
Permanent embedding request errors (HTTP 400, 401, 403, 404, 413, 414, 422) no longer retry, as they are classified as rejected input or configuration [CHANGELOG.md:56-58](). Timeouts, 429 responses, and server errors remain retryable [CHANGELOG.md:58-59]().

### Upgrade Notes
*   No storage migration or index rebuild is required for `llm_multiround` [CHANGELOG.md:66-67]().
*   Deployments with OME strategies running longer than 1,800 seconds must raise `EVEROS_OME_RUN_TIMEOUT_SECONDS` or set it to `0`/`off` before upgrading [CHANGELOG.md:70-73]().

Sources: [CHANGELOG.md:10-73]()

## EverOS 1.3.0: Milvus Backend and Cosine Distance

EverOS 1.3.0 introduces Milvus as an optional derived-index backend, allowing the rebuildable BM25/vector index to live in a remote Milvus Server or Zilliz Cloud [CHANGELOG.md:75-78]().

### Optional Milvus Derived-Index Backend
*   **Installation**: Install with `pip install everos[milvus]` [CHANGELOG.md:90]().
*   **Configuration**: Select Milvus in `everos.toml` [CHANGELOG.md:92-104]():
    ```toml
    [index]
    backend = "milvus"

    [milvus]
    uri = "http://127.0.0.1:19530"   # or a Zilliz Cloud endpoint
    token = ""                        # Zilliz Cloud API key
    db_name = ""
    consistency_level = "Session"     # Strong | Bounded | Session | Eventually
    collection_prefix = "everos"
    ```
*   **Environment Variables**: Every field binds to an environment variable (e.g., `EVEROS_INDEX__BACKEND`, `EVEROS_MILVUS__URI`) [CHANGELOG.md:106-107]().
*   **Collection Naming**: The seven business tables are created as `<collection_prefix>_<kind>` [CHANGELOG.md:108]().
*   **Remote Only**: Embedded Milvus Lite is not supported; a local database path is rejected at startup [CHANGELOG.md:110-113]().
*   **Startup Verification**: Startup verifies the physical collection field by field (datatype, primary key, nullability, vector dimension, index metric) to ensure schema agreement [CHANGELOG.md:115-118]().

### Vector Search Now Uses Cosine Distance
Vector search now consistently uses cosine distance across all backends, including LanceDB [CHANGELOG.md:121-123](). Previously, LanceDB defaulted to L2 distance while `agent_skill` recall and Milvus queries used cosine [CHANGELOG.md:122-123]().
*   **Impact**: Ranking can shift for existing deployments as vectors are scored by a different metric [CHANGELOG.md:124-125](). No rebuild is involved [CHANGELOG.md:125]().

Sources: [CHANGELOG.md:75-125]()

## EverOS 1.2.3: Hardening and Reliability

EverOS 1.2.3 focuses on robust background maintenance that fails loudly rather than silently masking issues [CHANGELOG.md:12-13](). It eliminates indefinite stalls in the cascade projection engine and addresses security vulnerabilities in agent skill path handling.

### CascadeWorker Hardening
To prevent the Markdown-to-LanceDB projection pipeline (`md_change_state`) from stalling indefinitely without health check degradation, several boundary enforcement rules were introduced:
*   **LanceDB Deadlines**: All read and write operations against LanceDB now enforce a strict 60-second deadline. Exceeding this limit raises a `VectorStoreBusyError` [CHANGELOG.md:16-17]().
*   **Supervised Loops**: Background loops implement escalating backoff patterns (5s/15s/45s). If a loop completely exhausts its retry budget, it emits a `SIGTERM` signal to the host process to ensure orchestrators catch the failure [CHANGELOG.md:107-109]().
*   **Maintenance Beats**: The lock-free `optimize` operation and write-locked `prune` operation are decoupled into separate execution beats. Their intervals are fully configurable via `CascadeSettings` in `everos.toml` [CHANGELOG.md:22-23]().
*   **Husk Sweep**: An automated sweep cleans up orphaned index files left behind during aborted compactions [CHANGELOG.md:110-111]().

### Agent Skill Extraction Fixes
Agent skill extraction is protected against retry-then-dead-letter loops:
*   **Strong Consistency**: Skill extraction strategies read existing skills directly from markdown storage rather than relying on potentially lagging vector indices [CHANGELOG.md:27-29]().
*   **Event Handling**: Target case data is transmitted via the `SkillClusterUpdated` event [CHANGELOG.md:27-28]().
*   **Rerank Passages**: Agentic search on agent memory constructs a full `name + description + skill instruction` rerank passage, preventing HTTP 500 errors when processing skills with empty descriptions [CHANGELOG.md:46-51]().

### Path-Traversal Hardening (CWE-22)
LLM-generated agent skill names are sanitized using `everos.core.persistence.markdown.sanitize_dirname` [CHANGELOG.md:74-77]().
*   **Sanitization Rule**: `AgentSkillFrontmatter.name` and primary keys strip unsafe characters, convert spaces to underscores, and cap lengths at 50 characters [CHANGELOG.md:79-82]().
*   **Validation**: Frontmatter validators reject names equal to `..` or containing path separators [CHANGELOG.md:84-86]().
*   **Knowledge Integration**: Knowledge upload categories and titles use the same helper, ensuring NFC normalization preserves combining marks while preventing directory traversal escapes [CHANGELOG.md:93-106]().

### OME Subsystem Updates
*   **Trigger Response**: `POST /api/v2/ome/trigger` explicitly reports `not_dispatched` when all dispatch gates reject a strategy (unless `"force": true` is passed), distinguishing it from successful `ok` execution [CHANGELOG.md:39-42]().
*   **Runs Field**: Responses include a `runs` field exposing dead-lettered strategy execution attempts [CHANGELOG.md:42-43]().
*   **Retry Backoff & Concurrency**: OME retries use exponential backoff with jitter (`1s` base, `10s` cap, `0.5s` jitter) [CHANGELOG.md:52-56](). The `engine_sem` concurrency semaphore is released during backoff sleep phases to prevent thread/coroutine starvation across strategy chains [CHANGELOG.md:57-64]().

Sources: [CHANGELOG.md:12-113]()

## EverOS 1.2.1: Tiered Capability Model

EverOS 1.2.1 introduces a soft runtime dependency model where embedding and rerank providers are optional at startup, allowing graceful degradation across three distinct operational tiers:

| Capability Tier | Minimum Requirements | Enabled Features & Endpoints |
| :--- | :--- | :--- |
| **Tier 1** | `[llm]` only | KEYWORD search, `POST /api/v2/memory/add`, `POST /api/v2/memory/flush`, Markdown persistence, Cascade synchronization [CHANGELOG.md:19-20](). |
| **Tier 2** | `+ [embedding]` | VECTOR and HYBRID search methods, Reflection engine, skill extraction, `everos cascade backfill` CLI [CHANGELOG.md:20-21](). |
| **Tier 3** | `+ [rerank]` | AGENTIC search, Knowledge Base document management and search [CHANGELOG.md:21-22](). |

### Capability Enforcement
Clients invoking features outside their configured tier receive an HTTP **422 Unprocessable Entity** response with the error code `CAPABILITY_UNAVAILABLE`. The `/health` endpoint exposes real-time capability status and disabled feature lists.

Sources: [CHANGELOG.md:14-24](), [CHANGELOG.md:50-57]()

## LanceDB Schema v2 and Backfill

EverOS 1.2.1 upgrades the LanceDB schema to support nullable vectors, permitting Tier 1 deployments to maintain indices without active embedding models.

### Auto-Migration
During startup, the system executes an automated schema migration across core collections (`episode`, `atomic_fact`, `foresight`, `agent_case`, `agent_skill`, and `knowledge_topic`) protected by a cross-process `memory_root_lock` (`fcntl.flock`).

### `everos cascade backfill` CLI
When upgrading a Tier 1 instance to Tier 2, run the migration tool:
```bash
everos cascade backfill --phase all
```
This executes three sequential phases: generation of vector embeddings, execution of profile/skill clustering, and downstream skill extraction.

Sources: [CHANGELOG.md:25-41]()

## API Changes and Observability (v1.2.0+)

### API Versioning and Search Reliability
*   **Endpoint Prefix**: `/api/v2` is the canonical routing prefix. The `/api/v1` prefix operates as a legacy compatibility alias.
*   **Search Stability**: Keyword search queries are guaranteed not to trigger HTTP 500 errors during concurrent index rebuild operations.

### Recall Score Naming Split
*   `recall_top_score_raw`: Populated exclusively for `KEYWORD` and `VECTOR` search executions.
*   `recall_top_score`: Reserved for composite `HYBRID` and `AGENTIC` retrieval strategies.

### Native Tracing (OTel)
The `TracingLifespanProvider` initializes the OpenTelemetry tracer provider and recall-score sink during application startup. Tracing exports are configured through the `[observability]` block in `everos.toml`.

Sources: [CHANGELOG.md:21-22](), [CHANGELOG.md:67-82]()

## Code Entity Mapping: Capability and Persistence

The following diagrams bridge natural language concepts to concrete code symbols in the codebase.

### Diagram 1: Search Routing and Tiered Capability Enforcement

Diagram linking user search requests through `SearchManager` to recall modules (`KeywordRecaller`, `VectorRecaller`, `AgenticRecaller`, `LLMMultiRoundRecaller`) and capability checks.

Title: Search Routing to Code Entity Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Req["User Search Request"]
        TierModel["Tiered Capability Model"]
    end

    subgraph "CodeEntitySpace"
        Endpoint["everos.entrypoints.api.routes.search"]
        Mgr["everos.service.search.SearchManager"]
        Check["everos.core.tier.check_capability()"]
        Kw["everos.memory.recall.keyword.KeywordRecaller"]
        Vec["everos.memory.recall.vector.VectorRecaller"]
        Ag["everos.memory.recall.agentic.AgenticRecaller"]
        LLMMR["everos.memory.recall.llm_multiround.LLMMultiRoundRecaller"]
    end

    Req --> Endpoint
    Endpoint --> Mgr
    Mgr --> Check
    Check -->|"Tier 1"| Kw
    Check -->|"Tier 2"| Vec
    Check -->|"Tier 3"| Ag
    Check -->|"LLM Multi-Round"| LLMMR
    TierModel -.-> Check
```
Sources: [CHANGELOG.md:14-24](), [CHANGELOG.md:50-54](), [CHANGELOG.md:22-23]()

### Diagram 2: Storage Stack and Persistence Architecture

Diagram linking domain entities to `MarkdownWriter`, `SqliteManager`, and `LanceDBManager` or `MilvusManager`.

Title: Storage Stack Code Entity Mapping
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        DomainMem["Memory Domain Object"]
        SyncEngine["Cascade Sync Daemon"]
    end

    subgraph "CodeEntitySpace"
        Model["everos.core.persistence.markdown.MarkdownWriter"]
        Queue["everos.core.persistence.sqlite.SqliteManager"]
        LanceDB["everos.core.persistence.lancedb.lancedb_manager.LanceDBManager"]
        Milvus["everos.core.persistence.milvus.milvus_manager.MilvusManager"]
        IndexBackend["everos.core.persistence.index_backend.IndexBackend"]
    end

    DomainMem -->|"Truth"| Model
    Model -.->|"Change Queue"| Queue
    Queue -.->|"Projection"| IndexBackend
    IndexBackend --> LanceDB
    IndexBackend --> Milvus
    SyncEngine -.-> Queue
```
Sources: [CHANGELOG.md:31-41](), [docs/migration-to-1.0.0.md:20-27](), [CHANGELOG.md:75-118]()

## Legacy API Mapping (Pre-1.0.0)

For developers migrating from pre-1.0.0 releases, use the following mapping table:

| Legacy Route / Term | EverOS v2 Canonical Replacement | Code Reference |
| :--- | :--- | :--- |
| `POST /api/v1/memories` | `POST /api/v2/memory/add` | `everos.entrypoints.api.app` [docs/migration-to-1.0.0.md:35]() |
| `POST /api/v1/memories/group` | `POST /api/v2/memory/add` (with `app_id` scoping) | `everos.entrypoints.api.app` [docs/migration-to-1.0.0.md:36]() |
| `GET /api/v1/memories/search` | `POST /api/v2/memory/search` | `everos.entrypoints.api.app` [docs/migration-to-1.0.0.md:37]() |
| `GET /api/v1/memories` | `POST /api/v2/memory/get` | `everos.entrypoints.api.app` [docs/migration-to-1.0.0.md:39]() |
| `episodic_memory` (type) | `episode` | `everos.memory.models` [docs/migration-to-1.0.0.md:44]() |

Sources: [docs/migration-to-1.0.0.md:29-47]()

## Key Function Renames and Deprecations

### MemoryRoot Resolution
*   **Deprecated**: `MemoryRoot.default()` [CHANGELOG.md:63-66]()
*   **Canonical**: `MemoryRoot.resolve()` [CHANGELOG.md:58-62]()
*   `default()` emits a `DeprecationWarning` and delegates to `resolve()`.

### Path Sanitization Helper
*   `KnowledgeWriter` and `SkillPathMixin` invoke `everos.core.persistence.markdown.sanitize_dirname` for path-traversal hardening (CWE-22) [CHANGELOG.md:74-77]().
*   NFC normalization is performed prior to sanitization, correctly retaining combining marks in NFD-encoded inputs [CHANGELOG.md:101-103]().

Sources: [CHANGELOG.md:58-66](), [CHANGELOG.md:74-77](), [CHANGELOG.md:101-103]()

---

# Page: Benchmarks and Sample Data

# Benchmarks and Sample Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/.env.example](benchmarks/.env.example)
- [benchmarks/README.md](benchmarks/README.md)
- [benchmarks/README.zh.md](benchmarks/README.zh.md)
- [benchmarks/adapters/__init__.py](benchmarks/adapters/__init__.py)
- [benchmarks/adapters/_profile.py](benchmarks/adapters/_profile.py)
- [benchmarks/adapters/base.py](benchmarks/adapters/base.py)
- [benchmarks/adapters/evermembench.py](benchmarks/adapters/evermembench.py)
- [benchmarks/adapters/locomo.py](benchmarks/adapters/locomo.py)
- [benchmarks/adapters/longmemeval.py](benchmarks/adapters/longmemeval.py)
- [benchmarks/run.py](benchmarks/run.py)

</details>



This page provides a high-level overview of the data formats used within EverOS for ingestion, testing, and benchmarking. EverOS relies on structured JSON formats to bridge the gap between raw natural language conversations and the internal memory extraction pipelines.

## Overview of Data Formats

EverOS utilizes three primary categories of data formats to ensure consistency across the ingestion and retrieval lifecycle:

1.  **Chat Session Fixtures**: Standardized JSON structures representing historical conversations. These are used for batch ingestion and system testing.
2.  **E2E Script Fixtures**: Specialized formats for end-to-end testing of the `memorize` pipeline, covering both standard chat and complex agent tool-calling trajectories.
3.  **Benchmark Data**: A set of four benchmarks (LoCoMo, LongMemEval, EverMemBench, SubtleMemory) designed for evaluating long-context memory and retrieval performance.

### Data Space Mapping
The following diagram bridges the "Natural Language Space" (human-readable chat) to the "Code Entity Space" (internal system models).

**Title: Data Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Chat Message"]
        B["User Metadata"]
        C["Tool/Agent Action"]
    end

    subgraph "CodeEntitySpace_EverOS"
        A1["MessageItem (DTO)"]
        B1["UserDetail (Model)"]
        C1["ToolCall (Model)"]
        D1["ConversationMeta (Model)"]
    end

    A --> A1
    B --> B1
    B1 -- "Stored in user_details" --> D1
    C --> C1
    A1 -- "Contains" --> C1
```
Sources: [benchmarks/README.md:65-70]()

---

## Chat Session Fixtures

EverOS includes sample datasets to demonstrate how to structure input for the system. These files support both English and Chinese (CJK) content and are categorized by the conversational "scene."

### Solo and Team Chat
*   **Solo Chat**: Represents 1:1 interactions between a human and an AI assistant. These fixtures typically include a single `sender_id` with `role: "user"` interacting with the assistant.
*   **Team Chat**: Represents group discussions with multiple human participants. This format includes rich metadata to map specific roles and responsibilities to message senders, allowing the system to track distinct profiles within a single session.

### Common Schema
The ingestion format follows the `MessageItem` schema required by the `POST /api/v2/memory/add` endpoint.
*   **`session_id`**: A unique identifier for the conversation thread.
*   **`messages`**: A chronological array of objects containing `sender_id`, `role`, `timestamp` (in milliseconds), and `content`.

For details on these formats and how to use them for local testing, see [Chat Session Fixtures and E2E Memorize Script](#7.1).

Sources: [benchmarks/README.md:65-70]()

---

## E2E Memorize Script Fixtures

The end-to-end testing suite uses specialized fixtures to validate the `memorize` pipeline, ensuring that raw messages are correctly transformed into structured memory types like `Episodes` and `AtomicFacts`.

### Chat vs. Agent Sessions
*   **`chat_session.json`**: Focuses on multi-topic human conversations. It tests the system's ability to detect boundaries between unrelated topics, such as transitioning from a technical discussion to personal preferences.
*   **`agent_session.json`**: Specifically designed for "Agentic" memory. It includes interleaved tool call requests and results, representing an agent performing automated tasks using external tools.

### Execution Flow
The E2E script interacts with the FastAPI entrypoint to ingest data and then triggers a flush to finalize extraction.

**Title: E2E Fixture Processing Flow**
```mermaid
sequenceDiagram
    participant CLI as "e2e_memorize_script"
    participant API as "app.py (FastAPI)"
    participant MEM as "memorize.py (Service)"

    CLI->>CLI: Load chat_session.json
    loop Each Message
        CLI->>API: POST /api/v2/memory/add
        API->>MEM: execute_memorize()
    end
    CLI->>API: POST /api/v2/memory/flush
    Note over CLI, API: Validate Episode/AtomicFact creation
```
Sources: [benchmarks/run.py:140-174]()

---

## Benchmark Harness

The `benchmarks/` directory contains a comprehensive harness for evaluating EverOS's memory and retrieval capabilities. It includes four distinct benchmarks: LoCoMo, LongMemEval, EverMemBench, and SubtleMemory. The harness operates through a four-stage pipeline: ADD, SEARCH, ANSWER, and JUDGE.

**Title: Benchmark Harness Stages**
```mermaid
graph TD
    A[Start] --> B{ADD Stage};
    B --> C{SEARCH Stage};
    C --> D{ANSWER Stage};
    D --> E{JUDGE Stage};
    E --> F[End];

    subgraph "ADD Stage"
        B1["Ingest conversations into EverOS"]
        B2["Extract memories"]
    end

    subgraph "SEARCH Stage"
        C1["Perform retrieval for each question"]
        C2["Record injected episodes"]
    end

    subgraph "ANSWER Stage"
        D1["Generate answers based on retrieved episodes"]
    end

    subgraph "JUDGE Stage"
        E1["Grade answers against reference"]
    end

    B --> B1;
    B --> B2;
    C --> C1;
    C --> C2;
    D --> D1;
    E --> E1;
```
Sources: [benchmarks/README.md:3-4](), [benchmarks/README.md:65-70]()

### Benchmarks
Each benchmark has its own adapter in `benchmarks/adapters/` that defines how to load data, identify owners, determine gold standard evidence, and specify the judging criteria [benchmarks/adapters/base.py:1-23]().

*   **LoCoMo**: Evaluates long-context memory with a focus on multi-hop, temporal, and open-domain questions [benchmarks/adapters/locomo.py:1-14]().
*   **LongMemEval**: Focuses on multi-session and temporal reasoning, with a specific hybrid judge that applies category-based leniency clauses [benchmarks/adapters/longmemeval.py:1-17]().
*   **EverMemBench**: A dynamic benchmark where session names are recovered from raw data, and gold evidence is mapped from `dia` IDs to store session names [benchmarks/adapters/evermembench.py:1-16]().
*   **SubtleMemory**: Involves persona-based memory, often requiring routing questions between different answer contracts based on conflict detection [benchmarks/README.md:120-122]().

### Configuration and Execution
The harness uses `benchmarks/run.py` as its main driver and `benchmarks/reproduce.sh` for simplified execution. Configuration for models, `top_k` values, retrieval settings, and concurrency is managed via `benchmarks/configs/*.toml` files and environment variables in `benchmarks/.env` [benchmarks/README.md:43-44](), [benchmarks/.env.example:1-72]().

For detailed instructions on setting up and running the benchmarks, see [Benchmark Harness: Runner, Adapters, and Configs](#7.2).

### Metrics and Reporting
The `benchmarks/metrics` package handles the calculation of core accuracy and information retrieval (IR) metrics. Results are stored in a structured directory `benchmarks/results/<Dataset>/<run>/` including `report.txt`, `report.json`, and `run_spec.json` [benchmarks/README.md:77-88]().

For more information on metrics, result reporting, and operational gates, see [Benchmark Metrics and Result Reporting](#7.3).

Sources: [benchmarks/README.md:1-4](), [benchmarks/README.md:18-28](), [benchmarks/README.md:31-44](), [benchmarks/README.md:48-74](), [benchmarks/README.md:77-91](), [benchmarks/README.md:94-122](), [benchmarks/README.md:129-139](), [benchmarks/README.zh.md:1-4](), [benchmarks/README.zh.md:18-28](), [benchmarks/README.zh.md:31-41](), [benchmarks/README.zh.md:45-71](), [benchmarks/README.zh.md:75-86](), [benchmarks/README.zh.md:90-107](), [benchmarks/README.zh.md:110-123](), [benchmarks/adapters/__init__.py:1-19](), [benchmarks/adapters/base.py:1-23](), [benchmarks/adapters/evermembench.py:1-16](), [benchmarks/adapters/locomo.py:1-14](), [benchmarks/adapters/longmemeval.py:1-17](), [benchmarks/run.py:1-11](), [benchmarks/.env.example:1-72]()

---

## Child Pages

- [Chat Session Fixtures and E2E Memorize Script](#7.1) — The `scripts/e2e_memorize` tool: `run.py` CLI for end-to-end memorize testing, `chat_session.json` and `agent_session.json` fixture formats, the `solo_chat` and `team_chat` data files, and how to use them for local testing.
- [Benchmark Harness: Runner, Adapters, and Configs](#7.2) — The `benchmarks/` directory: `reproduce.sh` and `run.py`, the ADD/SEARCH/ANSWER/JUDGE stage pipeline with resumable JSONL output, per-dataset adapters (`locomo`, `longmemeval`, `evermembench`, `subtlememory`, `base`), `benchmarks/configs/*.toml`, `.env` roles (extraction/decider/answer/judge models), data preparation, and the harness guard unit tests.
- [Benchmark Metrics and Result Reporting](#7.3) — The `benchmarks/metrics` package: core accuracy/judge metrics and IR metrics (recall@k, nDCG), the headline metric definition, run identity and result directory structure, operational gates (add-failure gate, quiesce between passes, fleet shard guard, no-exemptions rule), and how numbers are published.

---

# Page: Chat Session Fixtures and E2E Memorize Script

# Chat Session Fixtures and E2E Memorize Script

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [scripts/check_commit_messages.py](scripts/check_commit_messages.py)
- [scripts/check_docs.py](scripts/check_docs.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/integration/search/_helpers.py](tests/integration/search/_helpers.py)
- [tests/integration/search/test_search_e2e.py](tests/integration/search/test_search_e2e.py)
- [tests/unit/test_memory/test_search/test_dto.py](tests/unit/test_memory/test_search/test_dto.py)

</details>



The `e2e_memorize` script and associated chat fixtures provide a robust environment for end-to-end testing of the memory ingestion pipeline. Unlike unit tests, this suite drives the full flow from raw message ingestion to synchronized Markdown storage and asynchronous memory extraction (atomic facts, foresights, agent cases, and agent skills) without requiring a running HTTP server.

## 1. The E2E Memorize Script (`run.py`)

The `run.py` script is an in-process driver that calls the `everos.service.memorize.memorize` function directly [scripts/e2e_memorize/run.py:42-42](). It simulates the behavior of the HTTP API by batching messages and triggering a final flush to ensure all residual data is processed and boundary detection is finalized.

### 1.1 Execution Flow
1.  **Configuration**: Loads system settings via `load_settings` and verifies the `EVEROS_MEMORIZE__MODE` (either `chat` or `agent`) [scripts/e2e_memorize/run.py:99-107]().
2.  **Setup**: Initializes the SQLite schema using `SQLModel.metadata.create_all` and starts the OME (Offline Memory Engine) for background extraction [scripts/e2e_memorize/run.py:80-89]().
3.  **Batch Ingestion**: Chunks the fixture messages into N-sized batches (default 6) and calls `memorize(..., is_final=False)` for each to simulate streaming or incremental updates [scripts/e2e_memorize/run.py:127-135]().
4.  **Flush**: Calls `memorize(..., is_final=True)` with an empty message list to drain the boundary buffer and force extraction of the final memory cell [scripts/e2e_memorize/run.py:139-145]().
5.  **Teardown**: Stops the OME engine and disposes of the database engine to ensure clean state for subsequent runs [scripts/e2e_memorize/run.py:92-95]().

**Title: E2E Script to Service Layer Data Flow**
```mermaid
graph TD
    subgraph "CLI_Space"
        ["scripts/e2e_memorize/run.py"]
        ["fixtures/*.json"]
    end

    subgraph "Code_Entity_Space"
        ["everos.service.memorize.memorize"]
        ["everos.service.memorize._get_engine"]
        ["everos.infra.persistence.sqlite.sqlite_manager.get_engine"]
        ["everos.config.settings.load_settings"]
    end

    ["scripts/e2e_memorize/run.py"] -- "1. Load Config" --> ["everos.config.settings.load_settings"]
    ["scripts/e2e_memorize/run.py"] -- "2. Parse" --> ["fixtures/*.json"]
    ["scripts/e2e_memorize/run.py"] -- "3. Init Schema" --> ["everos.infra.persistence.sqlite.sqlite_manager.get_engine"]
    ["scripts/e2e_memorize/run.py"] -- "4. Start Background Tasks" --> ["everos.service.memorize._get_engine"]
    ["scripts/e2e_memorize/run.py"] -- "5. Invoke (Batched)" --> ["everos.service.memorize.memorize"]
```
**Sources:** [scripts/e2e_memorize/run.py:37-43](), [scripts/e2e_memorize/run.py:80-95](), [scripts/e2e_memorize/run.py:125-151]()

---

## 2. Fixture Formats

EverOS uses two primary fixture types to test different pipeline logic: `chat` mode (focused on human-to-human or human-to-assistant dialogue) and `agent` mode (focused on tool-use and task trajectories).

### 2.1 Chat Session Fixture (`chat_session.json`)
Used for testing standard boundary detection and user-centric memory types (episodes, profiles). It contains multi-user interactions with distinct topic shifts such as technical debugging, social planning, and business meetings, allowing the system to verify if it correctly carves out `episodes`. This format mirrors the structure required by the `/api/v2/memory/add` endpoint [docs/api.md:29]() for `MessageItem` [docs/api.md:21]().

### 2.2 Agent Session Fixture (`agent_session.json`)
Used for testing agent-specific memory extraction (agent cases and skills). In EverOS, agent-owned memory is treated as a first-class surface [docs/how-memory-works.md:66-72](). The `agent_trajectories` fixtures [tests/e2e/test_add_flush_agent_pipeline_e2e.py:54](), such as those used in E2E tests, include complex interleaved items representing an agent's trajectory:
*   **ToolCallRequest**: Assistant-initiated tool invocations with specific `tool_call_id`.
*   **ToolCallResult**: Results returned by the tool execution, associated back to the request via ID.
*   **Reasoning**: Extended chain-of-thought content that the agent uses to decide next steps.

**Title: Agent Fixture Structure Mapping**
```mermaid
graph TD
    subgraph "JSON_Space_(agent_session.json)"
        UserMessage["User Message"]
        AssistantMessageToolCalls["Assistant Message + tool_calls"]
        ToolRoleMessage["Tool Role Message + tool_call_id"]
    end

    subgraph "Code_Entity_Space"
        MessageItemDTO["everos.entrypoints.http.dto.MessageItem"]
        ToolCallDTO["everos.entrypoints.http.dto.ToolCall"]
        ContentItemDTO["everos.entrypoints.http.dto.ContentItem"]
    end

    UserMessage --> MessageItemDTO
    AssistantMessageToolCalls --> MessageItemDTO
    AssistantMessageToolCalls --> ToolCallDTO
    ToolRoleMessage --> MessageItemDTO
    ToolRoleMessage --> ContentItemDTO
```
**Sources:** [docs/api.md:21](), [docs/api.md:23](), [docs/api.md:29](), [docs/how-memory-works.md:66-72](), [tests/e2e/test_add_flush_agent_pipeline_e2e.py:54]()

---

## 3. Solo and Team Chat Data

Beyond E2E testing, the codebase provides rich sample data for localized testing of English and Chinese language processing, which is used to demonstrate system capabilities in different social and professional scenarios.

### 3.1 Data Categories
*   **Solo Chat**: 1:1 dialogue between a user and an AI assistant regarding travel and health (available in `en` and `zh`).
*   **Team Chat**: Multi-party project discussion involving roles like Product Owner, Tech Lead, and Backend Engineer (available in `en` and `zh`).
*   **LoCoMo Fixtures**: Long conversation fixtures (e.g., 419 messages) used for benchmarking retrieval performance [tests/conftest.py:134-137]().

### 3.2 Key Metadata Fields
| Field | Purpose |
| :--- | :--- |
| `session_id` | Groups messages into a single conversational context [docs/api.md:160](). |
| `app_id` / `project_id` | Partitions memory at the disk layer, ensuring different `(app, project)` spaces never share a directory or cross in search [docs/api.md:150-159](). |
| `sender_id` / `role` | Identifies the participant and their role (user, assistant, tool) [docs/api.md:166-167](). |

**Sources:** [docs/api.md:150-159](), [docs/api.md:160](), [docs/api.md:166-167](), [tests/conftest.py:134-137]()

---

## 4. Usage and Verification

### 4.1 Running the Script
To run a chat-mode test with a specific fixture using the CLI:
```bash
# Chat mode
EVEROS_MEMORIZE__MODE=chat uv run python scripts/e2e_memorize/run.py \
    --fixture scripts/e2e_memorize/fixtures/chat_session.json

# Agent mode
EVEROS_MEMORIZE__MODE=agent uv run python scripts/e2e_memorize/run.py \
    --fixture scripts/e2e_memorize/fixtures/agent_session.json
```

### 4.2 Post-Run Verification
The script provides a summary of modified files using a file walker to show exactly what changed in the memory root [scripts/e2e_memorize/run.py:60-78](). Users should verify:
1.  **Markdown Files**: Check the configured `EVEROS_ROOT` for new `.md` files that serve as the source of truth [docs/how-memory-works.md:29-31]().
2.  **SQLite State**: Verify that the local SQLite database tracks the state (e.g., `md_change_state`, `memcell`) for the cascade watcher [docs/how-memory-works.md:32-33]().
3.  **LanceDB Index**: Ensure the LanceDB index is updated for fast retrieval [docs/how-memory-works.md:34-35]().

### 4.3 Search Integration and Seed Extraction
The integration tests use query seeds to scan generated Markdown files to bootstrap deterministic search queries. This ensures a closed-loop correctness signal: what the pipeline writes to disk must be findable via the retrieval layer. The `pick_query_seeds` function [tests/integration/search/_helpers.py:68-107]() extracts `(owner_id, fact_text)` tuples from atomic fact Markdown files, which are then used in search tests like `test_keyword_recalls_atomic_fact_origin` [tests/integration/search/test_search_e2e.py:51-94]() and `test_vector_recalls_atomic_fact_origin` [tests/integration/search/test_search_e2e.py:121-136](). The `assert_recall` helper [tests/integration/search/_helpers.py:191-202]() is used to verify search results.

**Title: Recall Verification Data Flow**
```mermaid
graph TD
    subgraph "FileSystem_Space"
        MemoryRoot["~/.everos/<app>/<project>/users/<user_id>/episodes/*.md"]
        AtomicFactsMD["~/.everos/<app>/<project>/users/<user_id>/.atomic_facts/*.md"]
        KnowledgeMarkdown["~/.everos/<app>/<project>/knowledge/**/*.md"]
    end

    subgraph "Test_Code_Space"
        PickQuerySeeds["tests.integration.search._helpers.pick_query_seeds"]
        AssertRecall["tests.integration.search._helpers.assert_recall"]
        TestKeywordRecall["tests.integration.search.test_search_e2e.test_keyword_recalls_atomic_fact_origin"]
        TestVectorRecall["tests.integration.search.test_search_e2e.test_vector_recalls_atomic_fact_origin"]
        TestEpisodeRecaller["tests.integration.search.test_episode_recaller"]
        TestMemoryPipeline["tests.e2e.test_memory_pipeline"]
        TestAgentPipelineE2E["tests.e2e.test_add_flush_agent_pipeline_e2e"]
    end

    subgraph "Search_API_Space"
        PostMemorySearch["POST /api/v2/memory/search"]
        PostKnowledgeSearch["POST /api/v2/knowledge/search"]
    end

    AtomicFactsMD -- "1. Extract Query Seeds" --> PickQuerySeeds
    PickQuerySeeds -- "2. Provide Query" --> TestKeywordRecall
    PickQuerySeeds -- "2. Provide Query" --> TestVectorRecall

    TestKeywordRecall -- "3. Call Search API" --> PostMemorySearch
    TestVectorRecall -- "3. Call Search API" --> PostMemorySearch

    PostMemorySearch -- "4. Verify Recall" --> AssertRecall

    MemoryRoot -- "1. Verify Persistence" --> TestMemoryPipeline
    MemoryRoot -- "2. Check Counts" --> TestEpisodeRecaller
    TestEpisodeRecaller -- "3. Execute Search" --> PostMemorySearch

    KnowledgeMarkdown -- "1. Verify Persistence" --> TestMemoryPipeline
    KnowledgeMarkdown -- "2. Check Counts" --> TestEpisodeRecaller
    TestAgentPipelineE2E -- "3. Execute Search" --> PostMemorySearch
    TestAgentPipelineE2E -- "4. Verify Agent Case/Skill" --> MemoryRoot
    PostKnowledgeSearch -- "Search Knowledge" --> KnowledgeMarkdown
```

**Sources:** [scripts/e2e_memorize/run.py:60-78](), [docs/how-memory-works.md:29-35](), [docs/knowledge.md:73-87](), [docs/reflection.md:159-160](), [tests/integration/search/_helpers.py:68-107](), [tests/integration/search/_helpers.py:191-202](), [tests/integration/search/test_search_e2e.py:51-94](), [tests/integration/search/test_search_e2e.py:121-136]()

---

# Page: Benchmark Harness: Runner, Adapters, and Configs

# Benchmark Harness: Runner, Adapters, and Configs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/.env.example](benchmarks/.env.example)
- [benchmarks/README.md](benchmarks/README.md)
- [benchmarks/README.zh.md](benchmarks/README.zh.md)
- [benchmarks/adapters/__init__.py](benchmarks/adapters/__init__.py)
- [benchmarks/adapters/_profile.py](benchmarks/adapters/_profile.py)
- [benchmarks/adapters/base.py](benchmarks/adapters/base.py)
- [benchmarks/adapters/evermembench.py](benchmarks/adapters/evermembench.py)
- [benchmarks/adapters/locomo.py](benchmarks/adapters/locomo.py)
- [benchmarks/adapters/longmemeval.py](benchmarks/adapters/longmemeval.py)
- [benchmarks/adapters/subtlememory.py](benchmarks/adapters/subtlememory.py)
- [benchmarks/config.py](benchmarks/config.py)
- [benchmarks/configs/locomo.toml](benchmarks/configs/locomo.toml)
- [benchmarks/reproduce.sh](benchmarks/reproduce.sh)
- [benchmarks/run.py](benchmarks/run.py)
- [tests/unit/test_benchmark_config.py](tests/unit/test_benchmark_config.py)
- [tests/unit/test_benchmark_pipeline.py](tests/unit/test_benchmark_pipeline.py)

</details>



This page details the benchmark harness located in the `benchmarks/` directory. It covers the `reproduce.sh` script and `run.py` runner, the four-stage pipeline (ADD, SEARCH, ANSWER, JUDGE), the role of per-dataset adapters, configuration via TOML files, environment variable roles for model selection, data preparation, and the harness guard unit tests. The purpose is to provide a comprehensive guide for reproducing and extending EverOS benchmarks.

## Prerequisites and Environment Setup

Before running the benchmarks, ensure the necessary dependencies are installed and the environment is configured.

*   **Python Version**: Python 3.12+ is required.
*   **Dependency Management**: Install dependencies using `uv sync` [benchmarks/README.md:13-13]().
*   **Data Preparation**: Each benchmark requires its specific dataset to be downloaded and, in some cases, pre-processed.
    *   **LoCoMo**: `benchmarks/data/locomo10.json` from [snap-research/locomo](https://github.com/snap-research/locomo) [benchmarks/README.md:20-20]().
    *   **LongMemEval**: `benchmarks/data/longmemeval_s.json` from [xiaowu0162/longmemeval](https://huggingface.co/datasets/xiaowu0162/longmemeval) [benchmarks/README.md:21-21]().
    *   **EverMemBench**: Download the snapshot to `benchmarks/data/raw/EverMemBench-Dynamic/`, then run `python -m benchmarks.adapters.evermembench` once to convert it to `benchmarks/data/evermembench.json` [benchmarks/README.md:22-26]().
    *   **SubtleMemory**: Download to `benchmarks/data/subtlememory/` maintaining the `persona_0` .. `persona_9` directory structure [benchmarks/README.md:23-28]().
*   **Environment Configuration**: Copy `benchmarks/.env.example` to `benchmarks/.env` and populate it with API keys and base URLs for the various LLM roles [benchmarks/README.md:31-41]().
    *   **Extraction Model**: `EVEROS_LLM__MODEL`, `__API_KEY`, `__BASE_URL` are used by the ADD stage [benchmarks/README.md:38-38]().
    *   **Retrieval Model (Decider)**: `BENCH_DECIDER_MODEL`, `BENCH_DECIDER_BASE_URL`, `BENCH_DECIDER_API_KEY` for the multi-round decider. If not set, it falls back to the extraction model [benchmarks/.env.example:60-72]().
    *   **Answer Model**: `ANSWER_API_KEY`, `ANSWER_BASE_URL`. The model name is specified in the benchmark's TOML config [benchmarks/.env.example:3-4]().
    *   **Judge Model**: `JUDGE_API_KEY`, `JUDGE_BASE_URL`. The model name is specified in the benchmark's TOML config [benchmarks/.env.example:5-6]().

Sources: [benchmarks/.env.example:1-72](), [benchmarks/README.md:13-41](), [benchmarks/adapters/evermembench.py:44-45](), [benchmarks/adapters/subtlememory.py:33-33]()

## Benchmark Pipeline: Stages and Resumability

The benchmark harness executes a four-stage pipeline: ADD, SEARCH, ANSWER, and JUDGE. Each stage processes conversations and questions, appending results to JSONL files, allowing interrupted runs to resume [benchmarks/README.md:71-72]().

### 1. ADD Stage
This stage streams conversations into EverOS, which then extracts memories.
*   **Action**: Calls `POST /api/v2/memory/add` for each message in a session [benchmarks/README.md:67-67]().
*   **Configuration**: `batch_size` (messages per `/add` request) and `cascade_timeout` (max seconds to wait for extraction to drain) are configured in `benchmarks/configs/*.toml` [benchmarks/config.py:90-91]().
*   **Model**: Uses the `EVEROS_LLM__MODEL` configured in the environment for extraction [benchmarks/README.md:38-38]().

### 2. SEARCH Stage
For each question, a retrieval operation is performed, and the injected episodes are recorded.
*   **Action**: Calls `POST /api/v2/memory/search` [benchmarks/README.md:68-68]().
*   **Configuration**: `methods` (e.g., `llm_multiround`, `hybrid`, `agentic`) and `top_k` (number of episodes to retrieve) are specified in the TOML config [benchmarks/config.py:93-94]().
*   **Model**: The `BENCH_DECIDER_MODEL` is used for multi-round retrieval (decider) [benchmarks/.env.example:60-60]().

### 3. ANSWER Stage
Based on the retrieved episodes, an answer is generated for each question.
*   **Action**: Uses the configured answer model to generate a response [benchmarks/README.md:69-69]().
*   **Configuration**: `answer_model`, `answer_temperature`, `answer_max_tokens`, `answer_timeout`, and `answer_max_retries` are set in the TOML config [benchmarks/config.py:160-164]().

### 4. JUDGE Stage
Each generated answer is graded against the reference answer.
*   **Action**: Uses the configured judge model to evaluate the answer [benchmarks/README.md:70-70]().
*   **Configuration**: `judge_model`, `judge_temperature`, `judge_timeout`, `judge_max_retries`, and `judge_runs` (for majority voting) are set in the TOML config [benchmarks/config.py:168-172]().

### Resumable JSONL Output
Each stage appends per-conversation JSONL files (e.g., `search_<method>.jsonl`, `answer_<method>.jsonl`, `judge_<method>.jsonl`) to the results directory. If a run is interrupted, it can be resumed, skipping already processed entries [benchmarks/README.md:71-72]().

Sources: [benchmarks/.env.example:3-72](), [benchmarks/README.md:38-72](), [benchmarks/config.py:90-172]()

## Benchmark Harness Components

The benchmark harness consists of several key components: `reproduce.sh`, `run.py`, dataset adapters, and configuration files.

### `reproduce.sh` Script
This shell script orchestrates the entire benchmark run.
*   **Purpose**: Sets up environment variables, starts and stops EverOS servers, and invokes `run.py` with appropriate parameters [benchmarks/README.md:63-63]().
*   **Usage**: `DATASET=locomo bash benchmarks/reproduce.sh` for a full run, or `DATASET=locomo CONV=0 bash benchmarks/reproduce.sh --smoke` for a smoke test [benchmarks/README.md:50-53]().
*   **Variables**: Supports `DATASET`, `CONV` (conversation index or `all`), `STAGES` (subset of `add search answer judge`), and `RUN` (result directory name) [benchmarks/README.md:56-61]().

### `run.py` Runner
The Python script `run.py` is the core of the benchmark execution.
*   **Purpose**: Drives the ADD -> SEARCH -> ANSWER -> JUDGE pipeline, manages concurrency, and handles result output [benchmarks/adapters/base.py:3-4]().
*   **Parameters**: Accepts flags like `--conv`, `--stages`, `--everos-root`, `--servers`, `--results-root`, `--data-path`, `--methods`, `--answer-model`, `--judge-model`, `--decider-model`, `--decider-base-url`, and `--smoke` [benchmarks/README.md:129-139]().
*   **Concurrency**: `conversations_concurrency` and `eval_concurrency` (for questions within a conversation) are configurable [benchmarks/config.py:82-84]().

### Dataset Adapters
Each benchmark dataset has a dedicated adapter module in `benchmarks/adapters/`. These adapters abstract away dataset-specific logic from the generic `run.py` runner [benchmarks/adapters/base.py:1-4]().

*   **`DatasetAdapter` Protocol**: Defines the interface for adapters [benchmarks/adapters/base.py:31-31]().
    *   `load_units(data_path: str) -> list[dict[str, Any]]`: Reads conversations and questions from disk [benchmarks/adapters/base.py:38-43]().
    *   `owner_of(unit: dict[str, Any], eval_owner: str) -> str`: Determines the memory owner ID for a question's answer [benchmarks/adapters/base.py:45-51]().
    *   `gold_of(unit: dict[str, Any], qa: dict[str, Any]) -> set[str]`: Translates dataset-specific evidence citations into store session IDs [benchmarks/adapters/base.py:53-56]().
    *   `sessions_of(unit: dict[str, Any]) -> list[dict[str, Any]]`: Provides ingestible sessions for the ADD stage [benchmarks/adapters/base.py:58-67]().
    *   `judge_spec() -> dict[str, Any]`: Specifies the judge type and answer prompt template [benchmarks/adapters/base.py:70-77]().
    *   `categories() -> dict[str, str]`: Maps category IDs to human-readable labels for reporting [benchmarks/adapters/base.py:80-84]().
*   **Specific Adapters**:
    *   `locomo.py`: Handles LoCoMo dataset specifics, including speaker-based owner naming and gold evidence mapping [benchmarks/adapters/locomo.py:3-10](). It excludes adversarial questions (category 5) [benchmarks/adapters/locomo.py:30-35]().
    *   `longmemeval.py`: Adapts LongMemEval, translating original session names to positional store IDs and defining a hybrid judge with leniency clauses [benchmarks/adapters/longmemeval.py:3-17]().
    *   `evermembench.py`: Manages EverMemBench, mapping topic IDs to owners and converting dialogue IDs to store session names [benchmarks/adapters/evermembench.py:3-15](). It also handles multiple-choice questions [benchmarks/adapters/evermembench.py:124-133]().
    *   `subtlememory.py`: Processes SubtleMemory, using persona directory names as owners and mapping original session IDs to positional store IDs based on `history_sessions.json` [benchmarks/adapters/subtlememory.py:3-12](). It uses a `relation_aware` judge [benchmarks/adapters/subtlememory.py:102-102]().
*   **`_profile.py`**: Shared utility for rendering user profiles into answer prompts, ensuring consistency across benchmarks that support it [benchmarks/adapters/_profile.py:1-8]().

### Configuration Files (`benchmarks/configs/*.toml`)
These TOML files define the tunable parameters for each benchmark.
*   **`BenchmarkConfig`**: A Pydantic model that loads and validates the configuration [benchmarks/config.py:62-84]().
*   **Parameters**: Includes settings for EverOS server (`cascade_timeout`, `batch_size`, `servers`, `app_id`, `project_id`, `backbone_model`), search (`methods`, `top_k`, `eval_owner`, `adapter`, `data_path`, `conversations`, `search_concurrency`, `include_profile`, `trace`), answer LLM (`model`, `temperature`, `max_tokens`, `timeout`, `max_retries`, `concurrency`), and judge LLM (`model`, `temperature`, `runs`, `timeout`, `max_retries`) [benchmarks/config.py:89-172]().
*   **Environment Variable Expansion**: Supports `${VAR}` and `${VAR:-default}` syntax for environment variable substitution, allowing sensitive information or machine-specific paths to be externalized [benchmarks/config.py:33-59]().

### Harness Guard Unit Tests
Unit tests in `tests/unit/test_benchmark_config.py` and `tests/unit/test_benchmark_pipeline.py` ensure the correctness and robustness of the benchmark harness. These tests validate configuration loading, environment variable expansion, and the overall pipeline logic.

#### Benchmark Harness Architecture
Title: "Benchmark Harness Architecture"
```mermaid
graph TD
    subgraph "External Environment"
        A[".env variables"] --> C
        B["Dataset Files"] --> D
    end

    subgraph "Benchmark Harness"
        C["benchmarks/configs/*.toml"] --> E["BenchmarkConfig (Pydantic)"]
        D["benchmarks/adapters/*.py"] --> F["DatasetAdapter (Protocol)"]
        E --> G["run.py (Runner)"]
        F --> G
        G --> H["reproduce.sh (Orchestrator)"]
    end

    subgraph "EverOS System"
        H --> I["EverOS Server (CLI/HTTP API)"]
        I --> J["Memory Extraction (ADD)"]
        I --> K["Memory Search (SEARCH)"]
    end

    subgraph "LLM Providers"
        J --> L["Extraction LLM"]
        K --> M["Retrieval LLM (Decider)"]
        G --> N["Answer LLM"]
        G --> O["Judge LLM"]
    end

    subgraph "Output"
        G --> P["benchmarks/results/<Dataset>/<run>/"]
        P --> Q["JSONL Results (search, answer, judge)"]
        P --> R["report.txt / report.json"]
        P --> S["run_spec.json"]
        P --> T["traces/"]
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style L fill:#f9f,stroke:#333,stroke-width:2px
    style M fill:#f9f,stroke:#333,stroke-width:2px
    style N fill:#f9f,stroke:#333,stroke-width:2px
    style O fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [benchmarks/.env.example:1-72](), [benchmarks/README.md:13-139](), [benchmarks/config.py:62-172](), [benchmarks/adapters/base.py:31-84](), [benchmarks/adapters/__init__.py:14-19]()

#### Adapter to Code Entity Mapping
Title: "Dataset Adapter to Code Entity Mapping"
```mermaid
graph TD
    subgraph "Benchmark Dataset"
        A["LoCoMo"] --> AL["locomo.py"]
        B["LongMemEval"] --> BL["longmemeval.py"]
        C["EverMemBench"] --> CL["evermembench.py"]
        D["SubtleMemory"] --> DL["subtlememory.py"]
    end

    subgraph "Adapter Interface (benchmarks/adapters/base.py)"
        AL --> P1["load_units()"]
        AL --> P2["owner_of()"]
        AL --> P3["gold_of()"]
        AL --> P4["sessions_of()"]
        AL --> P5["judge_spec()"]
        AL --> P6["categories()"]

        BL --> P1
        BL --> P2
        BL --> P3
        BL --> P4
        BL --> P5
        BL --> P6

        CL --> P1
        CL --> P2
        CL --> P3
        CL --> P4
        CL --> P5
        CL --> P6

        DL --> P1
        DL --> P2
        DL --> P3
        DL --> P4
        DL --> P5
        DL --> P6
    end

    subgraph "Core Benchmark Runner (benchmarks/run.py)"
        P1 --> R1["Data Loading Logic"]
        P2 --> R2["Owner ID Resolution"]
        P3 --> R3["Gold Standard Matching"]
        P4 --> R4["Memory Ingestion (ADD Stage)"]
        P5 --> R5["Answer/Judge Prompting"]
        P6 --> R6["Category Reporting"]
    end

    subgraph "EverOS API Calls"
        R4 --> E1["POST /api/v2/memory/add"]
        R2 --> E2["POST /api/v2/memory/search"]
    end

    subgraph "LLM Interactions"
        R5 --> L1["Answer LLM API"]
        R5 --> L2["Judge LLM API"]
    end
```
Sources: [benchmarks/adapters/base.py:31-84](), [benchmarks/adapters/locomo.py:3-94](), [benchmarks/adapters/longmemeval.py:3-142](), [benchmarks/adapters/evermembench.py:3-162](), [benchmarks/adapters/subtlememory.py:3-108]()

Sources: [benchmarks/.env.example:1-72](), [benchmarks/README.md:13-139](), [benchmarks/config.py:62-172](), [benchmarks/adapters/base.py:31-84](), [benchmarks/adapters/__init__.py:14-19](), [benchmarks/adapters/locomo.py:3-94](), [benchmarks/adapters/longmemeval.py:3-142](), [benchmarks/adapters/evermembench.py:3-162](), [benchmarks/adapters/subtlememory.py:3-108](), [benchmarks/adapters/_profile.py:1-8](), [tests/unit/test_benchmark_config.py](), [tests/unit/test_benchmark_pipeline.py]()

---

# Page: Benchmark Metrics and Result Reporting

# Benchmark Metrics and Result Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/metrics/core.py](benchmarks/metrics/core.py)
- [benchmarks/metrics/ir.py](benchmarks/metrics/ir.py)
- [tests/unit/test_benchmark_headline_definition.py](tests/unit/test_benchmark_headline_definition.py)
- [tests/unit/test_benchmark_metrics_definitions.py](tests/unit/test_benchmark_metrics_definitions.py)
- [tests/unit/test_benchmark_no_exemptions.py](tests/unit/test_benchmark_no_exemptions.py)
- [tests/unit/test_benchmark_operational.py](tests/unit/test_benchmark_operational.py)

</details>



This page details the metrics used for benchmarking EverOS, focusing on core accuracy, Information Retrieval (IR) metrics, and the definition of the headline metric. It also covers the run identity, result directory structure, operational gates designed to ensure benchmark reliability, and the process for publishing benchmark results.

## Core Accuracy and Judge Metrics

The core accuracy metrics primarily evaluate the performance of the multi-round decider, specifically its ability to identify "core" episodes. A core episode is one that the decider explicitly pins as relevant. These metrics are distinct from IR metrics, which assess the overall ranked list presented to the answer model.

The `benchmarks.metrics.core` module [benchmarks/metrics/core.py:1-16]() is responsible for calculating these metrics.

### Core Session Identification

The `core_sessions_from_trace` function [benchmarks/metrics/core.py:30-69]() extracts core session IDs from the trace logs. It maps `(owner_id, question)` pairs to a set of session IDs that were marked as core by the decider. This mapping is crucial because it ensures that each question's core selections are tracked independently, even if multiple questions belong to the same owner. This prevents issues where core selections for earlier questions might be overwritten by later ones, as was a past problem [tests/unit/test_benchmark_metrics_definitions.py:10-13]().

```mermaid
graph TD
    A[Trace Log File] --> B{Read Line by Line};
    B --> C{Parse JSON Record};
    C -- "injected" field missing --> B;
    C -- "injected" field present --> D{Extract owner_id, question, is_core, session_id};
    D -- is_core=True and session_id present --> E{Add session_id to set for (owner_id, question)};
    E --> F[Dictionary: (owner_id, question) -> {session_id}];
    F --> G[core_sessions_from_trace output];
```
**Figure: Core Session Extraction from Trace**

Sources:
- [benchmarks/metrics/core.py:30-69]()
- [tests/unit/test_benchmark_metrics_definitions.py:10-13]()

### Decider Reliability

The `decider_reliability` function [benchmarks/metrics/core.py:72-106]() provides insights into the operational stability of the decider. It reports:
*   `rounds`: The total number of decider rounds.
*   `fallbacks`: The number of times the decider's reply could not be parsed, leading to a fallback mechanism.
*   `fallback_rate`: The percentage of rounds that resulted in a fallback.
*   `core_per_round`: Statistics (mean, median, max) on the number of core items selected per round.

This information is vital for diagnosing issues such as `max_tokens` truncation, which can lead to high fallback rates [benchmarks/metrics/core.py:75-78]().

Sources:
- [benchmarks/metrics/core.py:72-106]()

### Core Selection Scoring

The `score` function [benchmarks/metrics/core.py:109-153]() calculates precision, recall, and F1-score for the decider's core selections against a "gold" standard.
*   **Precision**: The proportion of selected core sessions that are actually relevant.
*   **Recall**: The proportion of relevant gold sessions that were identified as core.
*   **F1-score**: The harmonic mean of precision and recall.

It also reports `full_recall_rate` (percentage of questions where all gold items were recalled) and `clean_rate` (percentage of questions where all selected items were correct). Questions with empty gold sets are skipped, as they provide no information about the policy [benchmarks/metrics/core.py:119-122]().

Sources:
- [benchmarks/metrics/core.py:109-153]()

## IR Metrics (recall@k, nDCG)

Information Retrieval (IR) metrics evaluate the quality of the ranked list of episodes injected into the answer model. These metrics assess whether the relevant evidence is present in the context provided to the LLM and its position within that context. The `benchmarks.metrics.ir` module [benchmarks/metrics/ir.py:1-93]() implements these.

### Relevance Definition

Relevance is defined at the session level: an episode is considered relevant if its session ID is present in the gold standard [benchmarks/metrics/ir.py:8-9](). Duplicate sessions in the ranked list are credited once for recall but each time for precision, reflecting how a user would perceive the context [benchmarks/metrics/ir.py:9-11]().

### Scoring Function

The `score` function [benchmarks/metrics/ir.py:37-93]() calculates several IR metrics:
*   **Recall@k**: The proportion of relevant items found within the top `k` retrieved items.
*   **Precision@k**: The proportion of retrieved items within the top `k` that are relevant.
*   **nDCG@k (normalized Discounted Cumulative Gain)**: A measure of ranking quality that considers the position of relevant items. Higher positions contribute more to the score. Crucially, the ideal nDCG calculation considers all gold items, even those not retrieved, to avoid inflated scores [benchmarks/metrics/ir.py:77-79]().
*   **MRR (Mean Reciprocal Rank)**: The average of the reciprocal ranks of the first relevant item for each query.
*   **MAP (Mean Average Precision)**: The mean of the average precision scores for each query.
*   **Full Recall Rate**: The percentage of queries where all relevant items were retrieved.

The `_dcg` helper function [benchmarks/metrics/ir.py:32-33]() calculates Discounted Cumulative Gain.

```mermaid
graph TD
    A[Ranked Sessions (ranked)] --> B{Iterate per Question};
    B --> C{Calculate Relevance (rels)};
    C --> D{Calculate MRR};
    C --> E{Calculate Average Precision (AP)};
    C --> F{Calculate Full Recall Rate};
    C --> G{For each k in KS};
    G --> H{Calculate Recall@k};
    G --> I{Calculate Precision@k};
    G --> J{Calculate nDCG@k};
    J -- "ideal DCG" --> K[min(len(gold), k) relevant items];
    H,I,J --> L[Aggregate per_k metrics];
    D,E,F,L --> M[Final Score Dictionary];
```
**Figure: IR Metrics Calculation Flow**

Sources:
- [benchmarks/metrics/ir.py:37-93]()
- [benchmarks/metrics/ir.py:32-33]()
- [benchmarks/metrics/ir.py:77-79]()

## Headline Metric Definition

The headline metric for EverMemBench is a **micro accuracy**, defined as `sum(correct) / sum(total)` across all questions and categories [tests/unit/test_benchmark_headline_definition.py:31-32](). This means that each question contributes equally to the overall accuracy, regardless of its category. This differs from a macro accuracy, which would average the accuracy across categories. The current definition ensures that the weight of a category in the headline metric is proportional to its number of questions [tests/unit/test_benchmark_headline_definition.py:80-82]().

This definition is explicitly tested to prevent regressions to a macro-average interpretation [tests/unit/test_benchmark_headline_definition.py:85-94](). Categories with no questions are neither included in the average nor cause division-by-zero errors [tests/unit/test_benchmark_headline_definition.py:109-118]().

Sources:
- [tests/unit/test_benchmark_headline_definition.py:31-32]()
- [tests/unit/test_benchmark_headline_definition.py:80-82]()
- [tests/unit/test_benchmark_headline_definition.py:85-94]()
- [tests/unit/test_benchmark_headline_definition.py:109-118]()

## Run Identity and Result Directory Structure

Benchmark runs are managed by the `run.py` script [benchmarks/run.py](). Each run generates a structured output directory to store results and metadata.

### Run Identity

A benchmark run is identified by a combination of factors, including the benchmark configuration, the models used, and the specific conversations selected. The `_collect_packages` function [tests/unit/test_benchmark_no_exemptions.py:148]() and `_get_everos_version` function [tests/unit/test_benchmark_no_exemptions.py:155]() contribute to provenance information, ensuring reproducibility.

### Result Directory Structure

Results are organized hierarchically. The top-level directory for a run typically contains:
*   `run_spec.json`: Contains the configuration and metadata for the entire run, including `ServingSpec` [tests/unit/test_benchmark_no_exemptions.py:59-66]() for each LLM role (e.g., decider, answer, judge).
*   Subdirectories for each conversation (e.g., `conv0`, `conv1`, etc.).
    *   Within each conversation directory, JSONL files store the results of each stage:
        *   `search_<method>.jsonl`: Stores `SearchResult` objects [tests/unit/test_benchmark_operational.py:29-41]() for the search stage.
        *   `answer_<method>.jsonl`: Stores `AnswerResult` objects [tests/unit/test_benchmark_operational.py:98-107]() for the answer stage.
        *   `judge_<method>.jsonl`: Stores `JudgeResult` objects [tests/unit/test_benchmark_operational.py:127-136]() for the judge stage.

This structure allows for resumable runs and detailed inspection of intermediate results.

Sources:
- [benchmarks/run.py]()
- [tests/unit/test_benchmark_no_exemptions.py:148]()
- [tests/unit/test_benchmark_no_exemptions.py:155]()
- [tests/unit/test_benchmark_no_exemptions.py:59-66]()
- [tests/unit/test_benchmark_operational.py:29-41]()
- [tests/unit/test_benchmark_operational.py:98-107]()
- [tests/unit/test_benchmark_operational.py:127-136]()

## Operational Gates

Several operational gates are implemented in the benchmark harness to ensure reliability, prevent silent failures, and provide clear feedback.

### Add-Failure Gate

The `_add_failure_gate` function [benchmarks/run.py:400-409]() prevents a run from proceeding if the `ADD` stage (memory ingestion) fails for a significant portion of conversations. This ensures that subsequent stages (search, answer, judge) are not run on incomplete or corrupted data, which would yield meaningless results.

### Quiesce Between Passes

The `_quiesce_between_passes` function [benchmarks/run.py:411-420]() ensures that the EverOS instance is in a stable state before starting a new benchmark pass. This involves waiting for the cascade daemon to process all pending changes, ensuring that all ingested memories are indexed and available for search. This prevents race conditions where search queries might miss recently added memories.

### Fleet Shard Guard

The `_fleet_shard_guard` function [benchmarks/run.py:422-440]() prevents a single-server benchmark run from accidentally using a data store that is configured for a multi-server fleet deployment. This guard checks for the presence of shard-specific directories (e.g., `_s0`, `_s1`) and raises an error if a single-server run attempts to use such a store. This prevents data corruption or unexpected behavior in shared environments. The `_present` helper function [tests/unit/test_benchmark_operational.py:51-63]() handles potential `PermissionError` when checking directory existence.

### No-Exemptions Rule

The benchmark test suite adheres to a "no-exemptions" rule [tests/unit/test_benchmark_no_exemptions.py:1-7](). This means that every part of the benchmark code, including small helper functions and constants, is covered by tests. This policy aims to prevent silent failures or incorrect assumptions that might arise from undocumented or untested code paths. For example, the `_PROVENANCE_PACKAGES` list [tests/unit/test_benchmark_no_exemptions.py:141]() is tested to ensure it correctly identifies packages critical for reproducibility.

### Handling Torn Files

The benchmark runner is designed to be resilient to crashes during file writes. The `_finalize_jsonl` function [benchmarks/run.py:370-380]() and `_read_jsonl` function [benchmarks/run.py:382-398]() can handle "torn" JSONL files (files with partial lines at the end due to an interrupted write) [tests/unit/test_benchmark_operational.py:45-48](). This allows a benchmark run to resume from where it left off without requiring manual cleanup of corrupted files.

```mermaid
graph TD
    A[Benchmark Run Start] --> B{Check Add-Failure Gate};
    B -- Failure Rate High --> F[Exit with Error];
    B -- OK --> C{Run ADD Stage};
    C --> D{Quiesce EverOS};
    D --> E{Check Fleet Shard Guard};
    E -- Shard Mismatch --> F;
    E -- OK --> G{Run SEARCH Stage};
    G --> H{Run ANSWER Stage};
    H --> I{Run JUDGE Stage};
    I --> J[Generate Report];

    subgraph "File Resilience"
        K[JSONL File Write] --> L{Process Interrupted};
        L --> M[Torn File];
        M --> N{_finalize_jsonl / _read_jsonl};
        N -- Tolerant Read --> O[Continue Processing];
        N -- Strict Read --> P[Raise Error];
    end
```
**Figure: Operational Gates and File Resilience**

Sources:
- [benchmarks/run.py:400-409]()
- [benchmarks/run.py:411-420]()
- [benchmarks/run.py:422-440]()
- [tests/unit/test_benchmark_no_exemptions.py:1-7]()
- [tests/unit/test_benchmark_no_exemptions.py:141]()
- [benchmarks/run.py:370-380]()
- [benchmarks/run.py:382-398]()
- [tests/unit/test_benchmark_operational.py:45-48]()
- [tests/unit/test_benchmark_operational.py:51-63]()

## How Numbers Are Published

Benchmark results are published through a structured reporting mechanism. The `_collect_method_summary` function [benchmarks/run.py:442-479]() aggregates results from the `judge_*.jsonl` files to produce a summary for each search method. This summary includes the overall accuracy (micro accuracy), as well as per-category statistics.

The `run.py` script then compiles these summaries into a comprehensive report, often in a human-readable format (e.g., Markdown) and potentially machine-readable formats (e.g., JSON). This report includes:
*   Overall headline metric.
*   Detailed per-method accuracy and other metrics.
*   Breakdown of accuracy by category.
*   Decider reliability statistics.
*   IR metrics (recall@k, nDCG@k, MRR, MAP).
*   Provenance information (EverOS version, package versions) to ensure reproducibility.

The `benchmarks/README.md` file is updated to reflect the current definition of the headline metric, ensuring consistency between documentation and implementation [tests/unit/test_benchmark_headline_definition.py:138-146]().

Sources:
- [benchmarks/run.py:442-479]()
- [tests/unit/test_benchmark_headline_definition.py:138-146]()

---

# Page: Use Cases and Integrations

# Use Cases and Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/BRANCH_PROTECTION.md](.github/BRANCH_PROTECTION.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/migration-to-1.0.0.md](docs/migration-to-1.0.0.md)
- [docs/use-cases.md](docs/use-cases.md)
- [scripts/check_deprecated_names.py](scripts/check_deprecated_names.py)
- [use-cases/README.md](use-cases/README.md)
- [use-cases/claude-code-plugin/README.md](use-cases/claude-code-plugin/README.md)

</details>



This page provides an overview of the EverOS use-case ecosystem. EverOS is designed as a foundational memory layer for diverse AI applications, providing a standardized way to store and recall experiences across sessions. The integrations range from developer productivity tools like the Claude Code CLI plugin to narrative-driven story engines and sophisticated persona management systems.

## Ecosystem Overview

The EverOS integration strategy focuses on providing persistent, structured memory to agents and users via a standardized HTTP API. These integrations leverage the local-first storage stack—Markdown, SQLite, and LanceDB—to ensure data sovereignty and retrieval performance.

| Integration | Primary Goal | Core Subsystem / Endpoint |
| :--- | :--- | :--- |
| **Claude Code Plugin** | IDE/CLI Persistent Memory | `/api/v2/memory/add`, `/api/v2/memory/search` |
| **Game of Thrones Story Demo** | Narrative Context & Q&A | `/api/v2/memory/search` (Episode/Profile) |
| **OpenHer Persona** | Behavioral & Relationship Memory | `EverMemosMixin`, Neural Pipeline |
| **Langfuse / OTel** | Traceability & Observability | OpenTelemetry Spans, `[observability]` config |
| **Netlify Relay Deployment** | Public Demo Exposure | `relay.mjs`, Netlify Functions |

---

## Claude Code Plugin

The **EverMem** plugin for the Claude Code CLI transforms a standard terminal-based LLM into a memory-augmented assistant. It allows the CLI to automatically save and recall context from past coding sessions [use-cases/claude-code-plugin/README.md:1-4]().

*   **Hook Architecture**: Implements a lifecycle system including `SessionStart` (to fetch recent context), `UserPromptSubmit` (to search relevant memories), and `SessionEnd` hooks to synchronize interactions [use-cases/claude-code-plugin/README.md:213-231]().
*   **Slash Commands**: Provides native CLI commands such as `/evermem:search` for manual retrieval, `/evermem:ask` for memory-augmented queries, and `/evermem:hub` to launch the dashboard [use-cases/claude-code-plugin/README.md:80-88]().
*   **Memory Hub**: A visual dashboard featuring a GitHub-style activity heatmap, project-based grouping, and memory statistics [use-cases/claude-code-plugin/README.md:115-124]().

For details, see [Claude Code Plugin](#8.1).

**Sources:** [use-cases/claude-code-plugin/README.md:1-231]()

---

## Game of Thrones Story Memory Demo

The **EverMem Story Memory Demo** showcases how EverOS handles complex narrative data by providing an interactive Q&A experience with "A Game of Thrones" (Book 1).

*   **Side-by-Side Comparison**: Streams two AI responses simultaneously—one with memory context retrieved from EverOS and one using only the LLM's base training data.
*   **Data Pipeline**: Narrative boundaries are detected automatically, and content is uploaded as structured memories with metadata.
*   **Tech Stack**: Built with React 18, Node.js/Express, and the EverOS HTTP API.

For details, see [Game of Thrones Story Memory Demo](#8.2).

---

## OpenHer Persona Memory Integration

**OpenHer** is an open-source persona engine where personality emerges from neural drives and memory rather than static prompts [use-cases/README.md:119-127]().

*   **Memory Layers**: Distinguishes between Style Memory (habits), Local Facts (preferences), and Long-Term Memory (episodic history powered by EverOS).
*   **Relationship Evolution**: Maps memory into key dimensions (Relationship Depth, Emotional Valence, Trust Level) to differentiate between strangers and old friends.
*   **Async Retrieval Pattern**: Retrieval is async and two-stage so the agent never freezes while waiting for context.

For details, see [OpenHer Persona Memory Integration](#8.3).

**Sources:** [use-cases/README.md:119-127]()

---

## Langfuse / OpenTelemetry Observability

EverOS v1.2.0+ provides native support for observability through OpenTelemetry (OTel), allowing developers to trace the entire memory lifecycle without extra instrumentation code.

*   **Native Spans**: Emits spans for operations like `everos.memory.add`, `everos.extract`, and `everos.memory.search`.
*   **Langfuse Integration**: The `[observability]` config block enables automatic export to Langfuse via OTLP by providing `langfuse_public_key`, `langfuse_secret_key`, and `langfuse_host`.
*   **Recall Scoring**: Pushes `recall_top_score` (calibrated for HYBRID/AGENTIC) and `recall_top_score_raw` (for KEYWORD/VECTOR) as Langfuse scores.
*   **Demo Utilities**: Includes `demo.py` to drive a server through a memory lifecycle and `replay.py` to push recorded traces into a Langfuse project.

For details, see [Langfuse / OpenTelemetry Observability](#8.4).

**Sources:** [examples/langfuse/README.md:1-115](), [examples/langfuse/demo.py:1-20](), [examples/langfuse/recorded_trace.json:12-20](), [examples/langfuse/replay.py:1-25]()

---

## Netlify Relay Deployment

The `deploy/netlify_relay` package provides a lightweight Node.js-based Netlify Function (`relay.mjs`) that acts as a proxy for an EverOS instance. This enables public exposure of EverOS demos and applications hosted on Netlify.

*   **Proxy Function**: The `relay.mjs` script forwards requests to a running EverOS backend, handling necessary headers and routing.
*   **Netlify Configuration**: The `netlify.toml` file configures the Netlify Functions and redirects to enable the relay.
*   **Public Demos**: Used to expose EverOS-powered demos and applications to the public internet securely.

For details, see [Netlify Relay Deployment](#8.5).

---

## Integration Architecture: Bridge to Code Entities

The following diagram maps high-level use cases to the specific code entities and API routes they consume within the EverOS codebase.

**Use Case to Code Mapping**
```mermaid
graph TD
    subgraph "Use_Case_Layer"
        CC["Claude_Code_Plugin"]
        GOT["Game_of_Thrones_Demo"]
        OH["OpenHer_Persona"]
        LF["Langfuse_Observability"]
        NR["Netlify_Relay"]
    end

    subgraph "EverOS_Entrypoints"
        ADD["/api/v2/memory/add"]
        SRCH["/api/v2/memory/search"]
        FLSH["/api/v2/memory/flush"]
        OME_TRIG["/api/v2/ome/trigger"]
    end

    subgraph "EverOS_Core_Observability"
        TLP["TracingLifespanProvider"]
        MS["memory_span"]
        SGU["set_generation_usage"]
        PS["push_score"]
    end

    CC -- "Save Session" --> ADD
    CC -- "Retrieve Context" --> SRCH
    GOT -- "Q&A Query" --> SRCH
    OH -- "Remember Behavioral Signal" --> ADD
    OH -- "Retrieve Persona Context" --> SRCH
    LF -- "Traces Memory Operations" --> TLP
    LF -- "Records Token Usage" --> SGU
    LF -- "Records Recall Score" --> PS
    NR -- "Forwards Requests" --> ADD
    NR -- "Forwards Requests" --> SRCH
    NR -- "Forwards Requests" --> FLSH
    NR -- "Forwards Requests" --> OME_TRIG
    
    ADD -- "Traced via" --> MS
    SRCH -- "Traced via" --> MS
    FLSH -- "Traced via" --> MS
    OME_TRIG -- "Triggers OME Reflection" --> MS
```
**Sources:** [examples/langfuse/README.md:99-106](), [docs/migration-to-1.0.0.md:9-16]()

---

## Data Flow: Ingestion to Retrieval

This sequence diagram illustrates the lifecycle of a memory from a user interaction in a client tool to its eventual retrieval as context.

**End-to-End Integration Flow**
```mermaid
sequenceDiagram
    participant U as "User / Agent"
    participant P as "Client_Application (e.g. Claude Code Plugin)"
    participant NR as "Netlify_Relay (Optional)"
    participant API as "EverOS_FastAPI"
    participant CASC as "Cascade_Daemon"
    participant INF as "Markdown_&_LanceDB"

    U->>P: "Interacts (Chat/Task)"
    P->>NR: "POST /api/v2/memory/add (if public)"
    NR->>API: "POST /api/v2/memory/add"
    API->>INF: "Write to .md files"
    Note over CASC, INF: "Cascade_Worker syncs Markdown to Vector Index"
    
    U->>P: "New Session / Turn"
    P->>NR: "POST /api/v2/memory/search (if public)"
    NR->>API: "POST /api/v2/memory/search"
    API->>INF: "LanceDB_Manager search"
    INF-->>API: "MemoryHit list"
    API-->>NR: "Structured JSON Context"
    NR-->>P: "Structured JSON Context"
    P-->>U: "Memory-Augmented Response"
```
**Sources:** [examples/langfuse/README.md:99-105](), [use-cases/claude-code-plugin/README.md:207-234]()

---

# Page: Claude Code Plugin

# Claude Code Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/BRANCH_PROTECTION.md](.github/BRANCH_PROTECTION.md)
- [docs/api.md](docs/api.md)
- [docs/cascade_runbook.md](docs/cascade_runbook.md)
- [docs/migration-to-1.0.0.md](docs/migration-to-1.0.0.md)
- [scripts/check_deprecated_names.py](scripts/check_deprecated_names.py)
- [scripts/check_repo_assets.py](scripts/check_repo_assets.py)
- [tests/unit/test_memory/test_cascade/test_scanner_unit.py](tests/unit/test_memory/test_cascade/test_scanner_unit.py)
- [tests/unit/test_scripts/test_check_repo_assets.py](tests/unit/test_scripts/test_check_repo_assets.py)
- [use-cases/README.md](use-cases/README.md)
- [use-cases/claude-code-plugin/README.md](use-cases/claude-code-plugin/README.md)
- [use-cases/claude-code-plugin/dashboard/dashboard-preview.html](use-cases/claude-code-plugin/dashboard/dashboard-preview.html)
- [use-cases/claude-code-plugin/dashboard/dashboard.html](use-cases/claude-code-plugin/dashboard/dashboard.html)
- [use-cases/claude-code-plugin/skills/memory-tools.md](use-cases/claude-code-plugin/skills/memory-tools.md)

</details>



The **EverMem Plugin for Claude Code** provides persistent memory capabilities for the Anthropic Claude Code CLI. It automatically captures coding context, architectural decisions, and session history to ensure continuity across development sessions. The plugin leverages the EverOS backend to transform raw CLI transcripts into structured, retrievable memory units through a series of lifecycle hooks and an integrated Memory Hub dashboard.

## Plugin Architecture

The plugin is built on a hook-based architecture that integrates directly with the Claude Code lifecycle. It operates by intercepting user prompts and model responses to perform context injection and memory storage.

### System Interaction Flow

The following diagram illustrates how the plugin bridges the **Natural Language Space** (User/Claude interaction) with the **Code Entity Space** (EverOS API and Local Storage).

**Diagram: Claude Code Lifecycle Integration**
```mermaid
graph TD
    subgraph "Natural Language Space (CLI)"
        [User_Input] --> ["UserPromptSubmit Hook"]
        [Claude_Response] --> ["Stop Hook"]
    end

    subgraph "Code Entity Space (EverMem Plugin)"
        ["UserPromptSubmit Hook"] --> ["inject-memories.js"]
        ["Stop Hook"] --> ["store-memories.js"]
        ["SessionStart Hook"] --> ["session-context-wrapper.sh"]
        ["SessionEnd Hook"] --> ["session-summary.js"]
        ["MCP_Integration"] --> ["evermem_search"]
    end

    subgraph "EverOS / Persistence"
        ["inject-memories.js"] -- "POST /api/v1/memory/search" --> ["EverOS_HTTP_API"]
        ["store-memories.js"] -- "POST /api/v1/memory/add" --> ["EverOS_HTTP_API"]
        ["session-context-wrapper.sh"] -- "calls" --> ["session-context.js"]
        ["session-context.js"] -- "fs.readFile" --> ["sessions.jsonl"]
        ["session-summary.js"] -- "fs.appendFile" --> ["sessions.jsonl"]
        ["evermem_search"] -- "query" --> ["EverOS_HTTP_API"]
    end

    ["EverOS_HTTP_API"] -.-> ["inject-memories.js"]
    ["sessions.jsonl"] -.-> ["session-context.js"]
```
Sources: [use-cases/claude-code-plugin/README.md:207-234](), [use-cases/claude-code-plugin/README.md:241-244](), [use-cases/claude-code-plugin/README.md:254-257]()

## Core Features

| Feature | Description |
| :--- | :--- |
| **Automatic Memory Save** | Conversations are saved when Claude finishes responding via the `Stop` hook [use-cases/claude-code-plugin/README.md:16-16](), [use-cases/claude-code-plugin/README.md:241-244](). |
| **Automatic Memory Retrieval** | Relevant past memories are retrieved via vector search and injected into the current prompt during `UserPromptSubmit` [use-cases/claude-code-plugin/README.md:17-17](), [use-cases/claude-code-plugin/README.md:227-231](). |
| **Session Context** | Recent work summaries are loaded on session start to provide immediate continuity [use-cases/claude-code-plugin/README.md:18-18](), [use-cases/claude-code-plugin/README.md:214-218](). |
| **Memory Hub** | A local `proxy.js` server provides a `dashboard.html` web interface for visualizing memory activity and heatmaps [use-cases/claude-code-plugin/README.md:20-20](). |
| **Memory Search** | Manually search your memory history using `/evermem:search` [use-cases/claude-code-plugin/README.md:83-83](). |
| **Slash Commands** | Integrated commands like `/evermem:help`, `/evermem:search`, `/evermem:ask`, `/evermem:hub`, `/evermem:debug`, and `/evermem:projects` for direct memory interaction [use-cases/claude-code-plugin/README.md:79-88](). |

## Implementation Modules

### Hook Lifecycle and Memory Storage
The plugin utilizes four primary hooks to manage the memory lifecycle:
*   **SessionStart**: Fetches recent memories from EverMem Cloud and loads the last session summary from local storage [use-cases/claude-code-plugin/README.md:214-218]().
*   **UserPromptSubmit**: Runs `inject-memories.js` to trigger semantic search and prompt augmentation [use-cases/claude-code-plugin/README.md:227-231]().
*   **Stop**: Triggers `store-memories.js` to capture the conversation transcript and send it to the EverOS ingestion pipeline via `POST /api/v1/memory/add` [use-cases/claude-code-plugin/README.md:241-244](). Note that this integration uses the legacy `/api/v1/` routes [use-cases/claude-code-plugin/README.md:5-7]().
*   **SessionEnd**: Generates a deferred summary stored in `sessions.jsonl` for the next session [use-cases/claude-code-plugin/README.md:254-257]().

### Memory Hub Dashboard
The Memory Hub provides a visual interface for memory management [use-cases/claude-code-plugin/README.md:115-115]():
*   **Activity Heatmap**: A GitHub-style 6-month heatmap showing memory ingestion density, utilizing CSS levels 1-4 for color intensity [use-cases/claude-code-plugin/README.md:119-119](), [use-cases/claude-code-plugin/dashboard/dashboard.html:208-222]().
*   **Stats Grid**: Displays `total_memories`, `project_counts`, and average activity per day [use-cases/claude-code-plugin/README.md:120-120](), [use-cases/claude-code-plugin/dashboard/dashboard.html:107-112]().
*   **Timeline View**: Grouped memory cards within projects, allowing users to browse historical context by date [use-cases/claude-code-plugin/README.md:123-124](), [use-cases/claude-code-plugin/dashboard/dashboard-preview.html]().
*   **Proxy Server**: `proxy.js` acts as a local bridge between the static dashboard and the EverOS API.

### MCP Server Integration
The plugin integrates as an MCP (Model Context Protocol) server, providing Claude with native tools:
*   **evermem_search**: A tool allowing Claude to perform semantic and keyword matching on past conversations. It accepts `query` (required) and `limit` (default 10, max 20) parameters [use-cases/claude-code-plugin/skills/memory-tools.md:12-12]().
*   **Usage Policy**: Claude is instructed to use these tools when debugging solved issues, checking project patterns, or responding to "remember when" queries. It should be selective, use specific queries, synthesize results, and be transparent about using past context [use-cases/claude-code-plugin/skills/memory-tools.md:16-35]().

## Technical Components Mapping

This diagram maps the high-level plugin features to the specific files and data structures used in the implementation.

**Diagram: Component to File Mapping**
```mermaid
graph LR
    subgraph "Interface Layer (Commands)"
        ["/evermem:hub"] --- ["proxy.js"]
        ["/evermem:search"] --- ["evermem_search (MCP)"]
        ["/evermem:debug"] --- ["debug.js"]
    end

    subgraph "Logic Layer (Hooks)"
        ["UserPromptSubmit"] --> ["inject-memories.js"]
        ["Stop"] --> ["store-memories.js"]
        ["SessionStart"] --> ["session-context.js"]
    end

    subgraph "Data & Dashboard"
        ["EverOS_HTTP_API"] --- ["Markdown_Truth"]
        ["proxy.js"] --> ["dashboard.html"]
        ["debug.js"] --> ["DEBUG_LOG_PATH"]
    end
```
Sources: [use-cases/claude-code-plugin/README.md:207-257](), [use-cases/claude-code-plugin/hooks/scripts/utils/debug.js:16-19]()

## Configuration and Setup

The plugin is deployed via an `install.sh` script that configures the Claude Code environment [use-cases/claude-code-plugin/README.md:25-32]().

*   **API Key**: An `EVERMEM_API_KEY` is required and saved to the shell profile (`~/.zshrc` or `~/.bashrc`) [use-cases/claude-code-plugin/README.md:41-44]().
*   **Project Context**: Per-project configuration can be defined in `.claude/evermem.local.md` using a `group_id` (mapping to EverOS `project_id`) [use-cases/claude-code-plugin/README.md:136-143]().
*   **Debug Mode**: Setting `EVERMEM_DEBUG=1` enables verbose logging to `/tmp/evermem-debug.log` (defined as `DEBUG_LOG_PATH` [use-cases/claude-code-plugin/hooks/scripts/utils/debug.js:16-16]()) via the `debug()` function in `debug.js` [use-cases/claude-code-plugin/hooks/scripts/utils/debug.js:9-11](), [use-cases/claude-code-plugin/hooks/scripts/utils/debug.js:38-53]().
*   **Logging**: The `debug` utility uses `fs.appendFileSync` to write ISO timestamps and optional prefixes to the log path [use-cases/claude-code-plugin/hooks/scripts/utils/debug.js:13-53]().

Sources: [use-cases/claude-code-plugin/README.md:1-188](), [use-cases/claude-code-plugin/hooks/scripts/utils/debug.js:1-61](), [use-cases/claude-code-plugin/dashboard/dashboard.html:1-264](), [use-cases/claude-code-plugin/skills/memory-tools.md:1-35]()

---

# Page: Game of Thrones Story Memory Demo

# Game of Thrones Story Memory Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/BRANCH_PROTECTION.md](.github/BRANCH_PROTECTION.md)
- [docs/migration-to-1.0.0.md](docs/migration-to-1.0.0.md)
- [scripts/check_deprecated_names.py](scripts/check_deprecated_names.py)
- [use-cases/README.md](use-cases/README.md)
- [use-cases/claude-code-plugin/README.md](use-cases/claude-code-plugin/README.md)

</details>



The Game of Thrones Story Memory Demo is a web application designed to showcase the impact of persistent AI memory on Large Language Model (LLM) performance. By providing a side-by-side comparison, users can observe how the same LLM responds to complex narrative queries both with and without context retrieved from the EverOS infrastructure [use-cases/README.md:38-42]().

## System Overview

The demo utilizes a client-server architecture. The frontend is a React application that handles user interaction and SSE (Server-Sent Events) streaming, while the Node.js backend orchestrates memory retrieval from EverOS and response generation via OpenRouter. While originally built for EverMind Cloud, it integrates with the EverOS local OSS API by mapping to the `/api/v2/memory/search` and `/api/v2/memory/add` endpoints [use-cases/got-story-memory-demo/README.md:162-168]().

### High-Level Data Flow
The following diagram illustrates the flow of a single user query through the system, highlighting the parallel execution of the "With Memory" and "Without Memory" streams.

**Query Execution Flow**
```mermaid
graph TD
    "UI[React_App]" -- "POST /api/chat/compare" --> "Server[Express_Server]"
    "Server[Express_Server]" -- "retrieveMemories(query, limit)" --> "MemService[IMemoryService_Interface]"
    "MemService[IMemoryService_Interface]" -- "POST /api/v2/memory/search" --> "EverOS[EverOS_FastAPI_Server]"
    
    "EverOS[EverOS_FastAPI_Server]" -- "SearchResponse (episodes/profiles)" --> "Server[Express_Server]"
    
    subgraph "ParallelGeneration[Parallel Stream Processing]"
        "Stream1[streamChatCompletion (with Memory)]"
        "Stream2[streamChatCompletion (no Memory)]"
    end
    
    "Server[Express_Server]" --> "Stream1[streamChatCompletion (with Memory)]"
    "Server[Express_Server]" --> "Stream2[streamChatCompletion (no Memory)]"
    
    "Stream1[streamChatCompletion (with Memory)]" -- "SSE: {type: 'token', stream: 'withMemory'}" --> "UI[React_App]"
    "Stream2[streamChatCompletion (no Memory)]" -- "SSE: {type: 'token', stream: 'withoutMemory'}" --> "UI[React_App]"
    
    "Stream1[streamChatCompletion (with Memory)]" -.-> "FollowUp[generateFollowUps]"
    "FollowUp[generateFollowUps]" -- "SSE: {type: 'followups'}" --> "UI[React_App]"
```
Sources: [use-cases/got-story-memory-demo/README.md:199-209](), [use-cases/got-story-memory-demo/QUICKSTART.md:145-148](), [use-cases/got-story-memory-demo/README.md:162-168]()

## Backend Architecture

The backend is built with Node.js and Express, utilizing a service-oriented approach to abstract memory and LLM providers. It acts as a bridge between the frontend and the EverOS HTTP API [use-cases/got-story-memory-demo/README.md:149-151]().

### Memory Service Integration
The backend uses a dynamic initialization strategy based on environment variables.

*   **`EverOSService`**: The primary implementation that connects to the EverOS HTTP API. In the EverOS 1.2.x architecture, it targets `/api/v2/memory/search` for ranked recall [use-cases/got-story-memory-demo/README.md:162-168](). It utilizes `app_id` and `project_id` to scope book content, ensuring that character profiles and plot episodes are retrieved only for the relevant "Game of Thrones" project [use-cases/got-story-memory-demo/QUICKSTART.md:158-160]().
*   **`MockMemoryService`**: A fallback implementation for offline testing that provides static simulated memory responses.
*   **`OpenAIService`**: Handles communication with the LLM (typically configured via the `[llm]` block in `everos.toml`) for generating the final answers [use-cases/got-story-memory-demo/QUICKSTART.md:91-96]().

### API Endpoints
The backend exposes routes for chat interaction and system health:

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/api/chat` | POST | Standard single-response chat with memory augmentation. |
| `/api/chat/compare` | POST | Triggers two parallel LLM streams: one using retrieved context and one using only the model's base knowledge. |
| `/api/health` | GET | Checks connectivity to the memory service and LLM provider, mirroring the EverOS `/health` endpoint [use-cases/got-story-memory-demo/QUICKSTART.md:112-114](). |

### Implementation Mapping
This diagram maps the logical components of the demo to their specific code entities in the EverOS stack.

**Code Entity Mapping**
```mermaid
graph LR
    subgraph "DemoBackend[Node_JS_Backend]"
        "R[server.ts:createChatRouter]"
        "EMS[services/EverMemOSService.ts]"
        "IMS[services/IMemoryService.ts]"
    end

    subgraph "EverOSCore[src/everos/]"
        "API[entrypoints/app.py]"
        "SM[service/search.py:SearchManager]"
        "LDB[infra/persistence/lancedb_manager.py]"
    end

    "R[server.ts:createChatRouter]" --> "IMS[services/IMemoryService.ts]"
    "IMS[services/IMemoryService.ts]" -- "implemented_by" --> "EMS[services/EverMemOSService.ts]"
    "EMS[services/EverMemOSService.ts]" -- "POST /api/v2/memory/search" --> "API[entrypoints/app.py]"
    "API[entrypoints/app.py]" -- "calls" --> "SM[service/search.py:SearchManager]"
    "SM[service/search.py:SearchManager]" -- "queries" --> "LDB[infra/persistence/lancedb_manager.py]"
```
Sources: [use-cases/README.md:38-42](), [use-cases/got-story-memory-demo/QUICKSTART.md:233-236](), [use-cases/got-story-memory-demo/README.md:162-168]()

## Frontend: Comparison Interface

The React frontend (React 18 + TypeScript + Vite) provides a side-by-side view of AI responses. It manages the state of two simultaneous streams to highlight the differences in factual accuracy.

### UI Components
*   **Comparison Panels**: Displays two response streams (with and without memory) simultaneously.
*   **Memory Chips**: Interactive UI elements that appear when the AI cites a specific memory retrieved from EverOS. Hovering over a chip reveals the source metadata, such as the specific episode summary or character profile [use-cases/got-story-memory-demo/QUICKSTART.md:202-203]().
*   **Follow-up Suggestions**: AI-generated follow-up questions displayed after the response streams complete.

## Data Pipeline: Novel Ingestion

The demo includes a pipeline to ingest "A Song of Ice and Fire" text into the EverOS three-piece storage stack: Markdown source, SQLite state, and LanceDB vector index [use-cases/got-story-memory-demo/README.md:61-64]().

### Ingestion Logic
1.  **Boundary Detection**: The script segments the novel text into logical units (chapters or character perspectives).
2.  **Text Splitting**: Splits text into paragraphs for granular indexing.
3.  **Metadata Enrichment**: Attaches book titles and abbreviations to each segment using the `app_id` and `project_id` scoping [use-cases/got-story-memory-demo/QUICKSTART.md:158-160]().
4.  **EverOS Ingest**: Uses the `POST /api/v2/memory/add` endpoint to store segments. These flow through the `extract` pipeline to create `episode` and `atomic_fact` memories [use-cases/got-story-memory-demo/QUICKSTART.md:152-167]().
5.  **Cascade Indexing**: The EverOS `cascade` daemon automatically picks up the new Markdown files and updates the LanceDB vector store for searchability [use-cases/got-story-memory-demo/README.md:57]().

## Deployment and Configuration

The application is configured via environment variables in `backend/.env` and `frontend/.env`.

### Environment Configuration
Key variables for the backend:
*   `OPENAI_API_KEY`: API key for OpenRouter/OpenAI, matching the `[llm]` config in `everos.toml` [use-cases/got-story-memory-demo/QUICKSTART.md:91-96]().
*   `OPENAI_MODEL`: The specific model to use (e.g., `openai/gpt-4.1-mini`).
*   `USE_EVERMEMOS`: Boolean flag to enable EverOS integration.
*   `EVERMEMOS_URL`: The URL of the running EverOS FastAPI server (default `http://127.0.0.1:8000`) [use-cases/got-story-memory-demo/QUICKSTART.md:105-106]().
*   `EVERMEMOS_API_KEY`: API key (if using a managed provider).
*   `EVERMEMOS_GROUP_ID`: The `app_id` namespace for the book content [use-cases/got-story-memory-demo/QUICKSTART.md:159]().

Sources: [use-cases/got-story-memory-demo/README.md:135-139](), [use-cases/got-story-memory-demo/QUICKSTART.md:71-80](), [use-cases/got-story-memory-demo/QUICKSTART.md:118-135]()

---

# Page: OpenHer Persona Memory Integration

# OpenHer Persona Memory Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/BRANCH_PROTECTION.md](.github/BRANCH_PROTECTION.md)
- [docs/migration-to-1.0.0.md](docs/migration-to-1.0.0.md)
- [scripts/check_deprecated_names.py](scripts/check_deprecated_names.py)
- [use-cases/README.md](use-cases/README.md)
- [use-cases/claude-code-plugin/README.md](use-cases/claude-code-plugin/README.md)

</details>



The **OpenHer** persona engine represents a primary use-case for EverOS, demonstrating how persistent, structured memory transforms a standard chatbot into an "AI Being" with emergent personality and evolving relationships. By integrating EverOS, OpenHer moves beyond short-term context windows to maintain a long-term story across sessions, allowing the persona to naturally recall user preferences, past conflicts, and shared history [use-cases/README.md:134-141]().

### Purpose and Scope
This page provides a technical overview of the integration between the OpenHer persona engine and the EverOS memory infrastructure. It details how memory data is mapped into neural network features, the asynchronous retrieval patterns used to maintain conversation fluidly, and the lifecycle hooks that manage relationship evolution [use-cases/README.md:134-141]().

---

### Memory Architecture Layers
OpenHer utilizes a three-layer memory strategy where EverOS serves as the foundation for long-term episodic and declarative memory.

| Layer | Implementation | Function | Analogy |
| :--- | :--- | :--- | :--- |
| **Style Memory** | Local Neural State | Behavioral habits, tone, and expression patterns. | Muscle memory |
| **Local Facts** | SQLite (SoulMem) | Immediate user preferences and short-term info. | Short-term memory |
| **Long-Term Memory** | **EverOS** | Episodic history, user profiles, and foresight. | **Episodic memory** |

Sources: [use-cases/README.md:134-141]()

---

### Neural Network Integration (12D Context)
OpenHer's core processes a high-dimensional input vector to produce behavioral signals. EverOS expands the persona's perception by providing a relationship vector derived from long-term memory.

**The Relationship Vector Components:**
1.  **Relationship Depth:** (0=Stranger $\to$ 1=Old Friend). Computed based on interaction count stored in EverOS profiles.
2.  **Emotional Valence:** (-1=Negative history $\to$ 1=Positive history). Derived from average sentiment across stored episodes.
3.  **Trust Level:** (0=No trust $\to$ 1=Deep trust). Derived from accumulated trust scores in atomic facts.
4.  **Pending Foresight:** (0=Nothing pending $\to$ 1=Unresolved concern). Triggered by the presence of foresight data in the memory root.

Sources: [use-cases/README.md:134-141]()

---

### Data Flow: From Memory to Behavior
The following diagram illustrates how EverOS entities (Code Space) map to the Persona's internal perception (Natural Language Space).

**Memory-to-Persona Mapping**
```mermaid
graph TD
    subgraph "EverOS_Code_Space"
        A["everos.service.memorize.MemorizeService"]
        B["everos.memory.user_memory.UserMemoryPipeline"]
        C["everos.memory.agent_memory.AgentMemoryPipeline"]
        D["everos.service.search.SearchService"]
    end

    subgraph "OpenHer_Natural_Language_Space"
        E["User Profile"]
        F["Episode Summary"]
        G["Atomic Facts"]
        H["Session Context"]
    end

    B -- "Extracts user_profile" --> E
    A -- "Processes episodes" --> F
    A -- "Extracts atomic_facts" --> G
    D -- "Retrieves context" --> H

    H -- "Relationship Vector" --> I["Persona Neural Input"]
    I --> J["Behavioral Signals"]
```
Sources: [use-cases/README.md:134-141]()

---

### The EverMemosMixin Lifecycle
Integration is managed via the `EverMemosMixin`, which hooks into the agent lifecycle to perform non-blocking memory operations.

**Persona Interaction Flow**
```mermaid
sequenceDiagram
    participant U as "User"
    participant P as "ChatAgent_with_EverMemosMixin"
    participant E as "EverOS_HTTP_API"
    participant N as "Neural_Network"
    participant O as "OME_Subsystem"

    U->>P: "Send Message"
    P->>P: "Step 0: Gather Session Context"
    P->>E: "POST /api/v2/memory/search (owner_type='user')"
    E-->>P: "SearchResponse (Priors)"
    P->>P: "Apply Relationship EMA"
    P->>N: "Compute Behavioral Signals"
    P->>U: "Respond (with recalled memories)"
    Note over P,E: "Async Background Operations"
    P-->>E: "POST /api/v2/memory/add (Store Turn, defer_extraction=True)"
    P-->>E: "POST /api/v2/ome/trigger (strategy='reflect_episodes')"
    E-->>O: "Dispatch OME Strategy"
```

1.  **Session Initialization:** The system loads the `SessionContext` (profile, episodes, foresight) at the start of a session using the retrieval methods provided by the service layer. This involves calling `POST /api/v2/memory/search` [docs/migration-to-1.0.0.md:37]().
2.  **Relationship Evolution:** The persona blends the EverOS prior with per-turn feedback using an Exponential Moving Average (EMA) to ensure smooth transitions in behavior.
3.  **Async Search Pattern:** To prevent UI freezing, OpenHer uses a "look-ahead" search. Current turns trigger background searches for future relevance, utilizing EverOS search methods [docs/migration-to-1.0.0.md:37]().
4.  **Background Storage:** The current turn is persisted into EverOS using the `POST /api/v2/memory/add` endpoint, often utilizing the `defer_extraction` flag for high-concurrency scenarios [docs/migration-to-1.0.0.md:35]().
5.  **OME Trigger:** After storing the turn, the persona can trigger OME strategies like `reflect_episodes` via `POST /api/v2/ome/trigger` to asynchronously update and consolidate memories [docs/migration-to-1.0.0.md:35]().

Sources: [docs/migration-to-1.0.0.md:35-37]()

---

### Observability and Recall Quality
OpenHer integration leverages EverOS native OpenTelemetry tracing to monitor memory performance. The service layer wraps memory additions and flushes in spans to track latency and success rates.

**Memory Spans tracked:**
- **`everos.memory.add`**: Emitted during standard memory ingestion.
- **`everos.memory.flush`**: Emitted when immediate extraction is forced.
- **`everos.memory.buffer`**: Emitted when extraction is deferred.

Sources: [use-cases/claude-code-plugin/README.md:205-218]()

---

### Implementation Summary
The integration utilizes the EverOS `memorize` service and REST API to bridge the local persona state with long-term memory.

| Feature | EverOS Integration |
| :--- | :--- |
| **Session Context** | `POST /api/v2/memory/search` for profile/episode priors [docs/migration-to-1.0.0.md:37]() |
| **Long-Term Storage** | `POST /api/v2/memory/add` for interaction persistence [docs/migration-to-1.0.0.md:35]() |
| **Extraction Pipeline** | Dual dispatch to `UserMemoryPipeline` and `AgentMemoryPipeline` |
| **Observability** | Native OTel tracing via `memory_span` |

Sources: [docs/migration-to-1.0.0.md:35-37](), [use-cases/README.md:134-141]()

---

# Page: Langfuse / OpenTelemetry Observability

# Langfuse / OpenTelemetry Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/langfuse/.gitignore](examples/langfuse/.gitignore)
- [examples/langfuse/README.md](examples/langfuse/README.md)
- [examples/langfuse/demo.py](examples/langfuse/demo.py)
- [examples/langfuse/record_trace.py](examples/langfuse/record_trace.py)
- [examples/langfuse/recorded_trace.json](examples/langfuse/recorded_trace.json)
- [examples/langfuse/replay.py](examples/langfuse/replay.py)
- [src/everos/core/lifespan/tracing_lifespan.py](src/everos/core/lifespan/tracing_lifespan.py)
- [src/everos/core/observability/tracing/attributes.py](src/everos/core/observability/tracing/attributes.py)
- [src/everos/core/observability/tracing/provider.py](src/everos/core/observability/tracing/provider.py)
- [tests/unit/test_core/test_observability/test_span_attributes.py](tests/unit/test_core/test_observability/test_span_attributes.py)
- [tests/unit/test_core/test_observability/test_tracing.py](tests/unit/test_core/test_observability/test_tracing.py)
- [tests/unit/test_service/test_search_llm_client.py](tests/unit/test_service/test_search_llm_client.py)

</details>



EverOS v1.2.0 introduces native OpenTelemetry (OTel) tracing. Memory operations—including ingestion, boundary detection, LLM-based episode extraction, hybrid search, and OME reflection—automatically emit OTel spans. These traces carry rich metadata, including LLM/embedding token usage, per-request correlation IDs, and recall-quality scores, which can be exported to any OTLP backend such as Langfuse.

## Observability Architecture

Unlike previous versions that required external wrappers, EverOS integrates tracing directly into the core service and domain layers. The system uses a module-local `TracerProvider` to avoid conflicts with other global OTel configurations, making it safe for both standalone server use and library integration [src/everos/core/observability/tracing/provider.py:8-13]().

### Trace Mapping and Code Entities

The following diagram maps high-level memory operations to the internal code entities and the resulting OTel span names.

**EverOS Native Tracing Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Ingest & Add"]
        B["Flush & Extract"]
        C["Hybrid Search"]
        D["OME Reflection"]
    end

    subgraph "Code Entity Space"
        A1["memory_span('everos.memory.add')"]
        B1["memory_span('everos.extract')"]
        C1["memory_span('everos.memory.search')"]
        D1["memory_span('everos.ome.reflect_episodes')"]
        
        E["set_generation_usage()"]
        F["emit_recall_scores()"]
        G["capture_input() / capture_output()"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1

    A1 -.-> G
    B1 -.-> E
    C1 -.-> F
    
    subgraph "OTel Span Attributes"
        A1 --> AT1["langfuse.session.id"]
        B1 --> AT2["gen_ai.usage.output_tokens"]
        C1 --> AT3["recall_top_score"]
    end
```
Sources: [examples/langfuse/README.md:97-107](), [src/everos/core/observability/tracing/provider.py:152-156](), [examples/langfuse/recorded_trace.json:17-111]()

## Configuration and Setup

Tracing is off by default and requires the `otel` optional extra [examples/langfuse/README.md:88-89]().

### 1. Installation
```bash
pip install "everos[otel]"
```
Sources: [examples/langfuse/README.md:54-58]()

### 2. Config Block `[observability]`
Tracing is configured via the `everos.toml` file. Langfuse-specific keys automatically derive the OTLP traces endpoint and a Basic-auth header [src/everos/core/observability/tracing/provider.py:73-93]().

| Key | Description | Default |
| :--- | :--- | :--- |
| `enabled` | Master toggle for tracing. | `false` |
| `service_name` | The service name reported to OTLP. | `"everos"` |
| `langfuse_public_key` | Public key for Langfuse OTLP/Scores API. | `""` |
| `langfuse_secret_key` | Secret key for Langfuse OTLP/Scores API. | `""` |
| `langfuse_host` | Langfuse API host (e.g., `https://cloud.langfuse.com`). | `""` |
| `capture_content` | Opt-in to record query and memory text (privacy-gated). | `false` |
| `sample_rate` | Ratio of traces to export (0.0 to 1.0). | `1.0` |
| `headers` | Custom HTTP headers for OTLP export. | `{}` |

Sources: [examples/langfuse/README.md:60-70](), [src/everos/core/observability/tracing/provider.py:96-112](), [src/everos/core/observability/tracing/provider.py:127-133]()

## Implementation Details

### Tracing Lifecycle
The `TracingLifespanProvider` manages the startup and shutdown of the observability subsystem within the FastAPI application lifecycle [src/everos/core/lifespan/tracing_lifespan.py:30-50]().

*   **Startup**: Calls `init_tracing` to build the `TracerProvider` and `init_score_sink` to start the background worker for recall scores [src/everos/core/lifespan/tracing_lifespan.py:36-46]().
*   **Shutdown**: Ensures all pending spans and scores are flushed to the backend before the process exits via `shutdown_tracing` and `shutdown_score_sink` [src/everos/core/lifespan/tracing_lifespan.py:47-50]().

### Context Management and Propagation
EverOS uses internal context management to wrap operations. It automatically stamps spans with `langfuse.observation.type` and grouping IDs [examples/langfuse/recorded_trace.json:25-35]().

*   **`memory_span`**: A context manager that opens an OTel span, setting `langfuse.*` attributes like `langfuse.observation.type`, `langfuse.session.id`, `langfuse.user.id`, and `langfuse.trace.tags` [src/everos/core/observability/tracing/attributes.py:96-136](). It supports `nested_only` to prevent creating new root traces for background operations [src/everos/core/observability/tracing/attributes.py:116-120]().
*   **`set_generation_usage`**: Annotates the current active span with `gen_ai.request.model`, `gen_ai.usage.input_tokens`, and `gen_ai.usage.output_tokens`. It accumulates token usage across multiple calls within the same span [src/everos/core/observability/tracing/attributes.py:31-34](), [tests/unit/test_core/test_observability/test_span_attributes.py:87-98]().
*   **`capture_input` / `capture_output`**: Records request/response content onto the span as `langfuse.observation.input` and `langfuse.observation.output`, but only when `capture_content` is enabled in settings. Content is redacted and truncated before being set [src/everos/core/observability/tracing/attributes.py:44-78](), [tests/unit/test_core/test_observability/test_span_attributes.py:144-157]().
*   **`current_traceparent` / `use_traceparent`**: Facilitates W3C `traceparent` propagation. `current_traceparent` extracts the `traceparent` for the current span, allowing it to be carried across asynchronous boundaries (e.g., for OME tasks). `use_traceparent` attaches a remote `traceparent` to the current context, ensuring subsequent spans nest under the originating trace [src/everos/core/observability/tracing/attributes.py:139-174](). This is crucial for OME strategies to link back to the request that triggered them [examples/langfuse/README.md:42-46]().

### Recall Quality Scores (v1.2.1 Updates)
Recall quality is pushed as Langfuse scores. As of v1.2.1, scores are split to prevent scale contamination [examples/langfuse/README.md:108-114]():

*   **`SCORE_TOP_CALIBRATED`**: Used for calibrated methods (`HYBRID`, `AGENTIC`) whose scores are comparable `[0, 1]` [src/everos/core/observability/tracing/scores.py:46-47]().
*   **`SCORE_TOP_RAW`**: Used for uncalibrated methods (`KEYWORD` BM25, single-route `VECTOR` cosine) whose raw values are on a different scale and must not be averaged with calibrated ones [src/everos/core/observability/tracing/scores.py:48]().
*   **`SCORE_HIT`**: A binary verdict pushed for calibrated methods, indicating whether the recall was successful based on a threshold [src/everos/core/observability/tracing/scores.py:49]().
*   **`RecallScoreSink`**: A bounded queue and background worker that asynchronously sends scores to Langfuse's `/api/public/scores` endpoint. `enqueue` is O(1) and non-blocking, dropping scores if the queue is full to prevent back-pressure on the search path [src/everos/core/observability/tracing/scores.py:80-102]().

**Data Flow: Trace and Score Export**
```mermaid
sequenceDiagram
    participant S as "SearchManager / LLM"
    participant T as "TracerProvider"
    participant K as "RecallScoreSink"
    participant L as "Langfuse / OTLP Backend"

    S->>T: get_tracer("everos")
    activate T
    S->>S: Perform Search / Generation
    S->>T: set_generation_usage(model, input_tokens, output_tokens)
    S->>K: emit_recall_scores(trace_id, observation_id, top_score, hit, method)
    K-->>L: POST /api/public/scores (Background Worker)
    S->>T: end span
    deactivate T
    T-->>L: OTLP/HTTP Export (Batch Processor)
```
Sources: [src/everos/core/observability/tracing/provider.py:135-138](), [examples/langfuse/README.md:95-114](), [src/everos/core/lifespan/tracing_lifespan.py:42-43]()

## Integration and Demos

### Recorded Trace Replay
Developers can explore the integration without running a live server using `replay.py`. It uses a JSON fixture (`recorded_trace.json`) of 237 spans from a real EverOS 1.2.1 run [examples/langfuse/README.md:16-24](), [examples/langfuse/replay.py:1-25](). The replay rewrites trace/span IDs and shifts timestamps to the current time [examples/langfuse/replay.py:8-13]().

### Instrumented EverOS Example
The `demo.py` script drives a memory lifecycle (add -> flush -> search) against a running server to generate representative traces. It contains **no instrumentation code** itself; the spans come from the server [examples/langfuse/demo.py:1-20]().

**System Entity Association**
```mermaid
graph LR
    subgraph "EverOS Server (Instrumented)"
        SRV["FastAPI Entrypoint"]
        MEM["Memorize Service"]
        SCH["SearchManager"]
        OME["OME Engine"]
        EMB["OpenAIEmbeddingProvider"]
    end

    subgraph "Observability Primitives"
        TRC["get_tracer"]
        BSP["BatchSpanProcessor"]
        OTLP["OTLPSpanExporter"]
        RSS["RecallScoreSink"]
    end

    subgraph "Langfuse UI"
        TV["Trace View"]
        GEN["Generations (Tokens)"]
        SCR["Scores (Recall Quality)"]
    end

    SRV -- "initializes" --> TRC
    MEM -- "calls memory_span('everos.extract')" --> TRC
    MEM -- "calls set_generation_usage()" --> TRC
    SCH -- "calls memory_span('everos.memory.search')" --> TRC
    SCH -- "calls emit_recall_scores()" --> RSS
    OME -- "calls memory_span('everos.ome.<strategy>')" --> TRC
    EMB -- "calls memory_span('everos.embedding', nested_only=True)" --> TRC
    EMB -- "calls set_generation_usage()" --> TRC
    
    TRC --> BSP
    BSP --> OTLP
    OTLP --> TV
    OTLP --> GEN
    RSS --> L["Langfuse Scores API"]
    L --> SCR
```
Sources: [examples/langfuse/demo.py:29-40](), [src/everos/core/lifespan/tracing_lifespan.py:36-46](), [examples/langfuse/README.md:95-107](), [src/everos/component/embedding/openai_provider.py:95-103](), [src/everos/memory/search/manager.py:51-52]()

### Running the Demo
To run the live demo:
1. Install: `pip install "everos[otel]"` [examples/langfuse/README.md:54-58]().
2. Configure `[observability]` in `everos.toml` with `langfuse_public_key`, `langfuse_secret_key`, and `langfuse_host` [examples/langfuse/README.md:60-70]().
3. Start Server: `everos server start` [examples/langfuse/README.md:78]().
4. Run Driver: `python examples/langfuse/demo.py` [examples/langfuse/demo.py:19]().

Offline inspection is possible using the `record_trace.py` tool, which stands in for the Langfuse ingestion endpoints to capture raw OTLP signals into a JSON file [examples/langfuse/record_trace.py:1-34]().

Sources: [examples/langfuse/README.md:52-89](), [examples/langfuse/demo.py:1-20](), [examples/langfuse/record_trace.py:1-34]()

---

# Page: Netlify Relay Deployment

# 8.5 Netlify Relay Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/netlify_relay/README.md](deploy/netlify_relay/README.md)
- [deploy/netlify_relay/netlify.toml](deploy/netlify_relay/netlify.toml)
- [deploy/netlify_relay/netlify/functions/relay.mjs](deploy/netlify_relay/netlify/functions/relay.mjs)
- [deploy/netlify_relay/package-lock.json](deploy/netlify_relay/package-lock.json)
- [deploy/netlify_relay/package.json](deploy/netlify_relay/package.json)
- [deploy/netlify_relay/public/index.html](deploy/netlify_relay/public/index.html)
- [deploy/netlify_relay/tests/relay.test.mjs](deploy/netlify_relay/tests/relay.test.mjs)

</details>



This page details the **Netlify Relay deployment** of EverOS, located in `deploy/netlify_relay`. It provides a lightweight Node.js relay implemented as a Netlify Function exposing a limited subset of the EverOS Cloud API. This relay serves to securely expose EverOS demos publicly without revealing sensitive credentials, enforcing usage quotas, and abstracting away direct client-server interactions.

---

## 8.5.1 Purpose and Scope

The Netlify Relay functions as a secure intermediary proxy for selected EverOS demo API endpoints. It:

- Accepts unauthenticated client calls but injects a server-side API key targeting EverOS Cloud.
- Enforces distributed, per-client IP rate limiting with Upstash Redis.
- Restricts API surface to only the demo-relevant endpoints.
- Provides health checks showing readiness without leaking secrets.
- Is deployed via Netlify platform with environment variable configuration.
- Supports demo use cases like the public `everos demo` CLI.

This isolates EverOS server keys from clients and enables public demo access safely and scalably.

---

## 8.5.2 Project Structure Overview

The `deploy/netlify_relay` package includes:

- `netlify/functions/relay.mjs`: The core Node.js relay function implementing request handling, quota enforcement, and upstream forwarding.
- `netlify.toml`: Netlify build and deployment configuration.
- `public/index.html`: A minimal landing page presented at the root of the Netlify site.
- `tests/relay.test.mjs`: Credential-free tests validating relay logic with mocks.
- `package.json` and `package-lock.json`: Node.js package manifests defining dependencies and scripts.

These files together constitute a minimal, secure, and quota-aware relay for public demo exposure.

Sources: 
- `deploy/netlify_relay/netlify/functions/relay.mjs:1-200`  
- `deploy/netlify_relay/netlify.toml:1-14`  
- `deploy/netlify_relay/public/index.html:1-17`  
- `deploy/netlify_relay/tests/relay.test.mjs:1-198`  
- `deploy/netlify_relay/package.json:1-13`

---

## 8.5.3 Implementation Details

### 8.5.3.1 Allowed API Surface

- Only three demo API POST paths on `/api/v2/memory/` are allowed:
  - `POST /api/v2/memory/add`
  - `POST /api/v2/memory/flush`
  - `POST /api/v2/memory/search`

Other endpoints or HTTP methods are rejected with HTTP 403 ("endpoint not allowed").

```js
const ALLOWED_EXACT = new Set([
  "POST /api/v2/memory/add",
  "POST /api/v2/memory/flush",
  "POST /api/v2/memory/search",
]);
export function isAllowed(method, path) {
  return ALLOWED_EXACT.has(`${method} ${path}`);
}
```
(Src: `relay.mjs:7-27`)

### 8.5.3.2 Request Handling Flow (Main `relay` function)

1. Parse the request URL path.
2. If path is `/healthz`, reply with service readiness JSON showing:
   - Upstream URL configured
   - Whether the API key is configured
   - Whether the Redis quota config is available
3. Otherwise check if request method+path is allowed.
4. Forward allowed requests via `forwardRequest` handler, injecting the server API key and enforcing quota.

Sources:
- `relay.mjs:178-195`

### 8.5.3.3 Quota Enforcement with Upstash Redis

- Uses distributed Redis commands via Upstash's REST API.
- Client IP is hashed with SHA-256 into a 24-char key fingerprint.
- Per-minute request rate and daily demo "rounds" are counted for each user fingerprint.
- `POST /api/v2/memory/add` counts as a "demo round" for daily limits.
- The quota limits are configurable via environment variables or default to 30 requests/min and 3 daily rounds.
- On exceeding limits, replies with HTTP 429 rate limit errors.
- If quota store is unavailable, returns HTTP 503 to fail closed.

Main quota check snippet:

```js
const minuteKey = `everos-demo:minute:${fingerprint}:${minute}`;
const dailyKey = `everos-demo:rounds:${fingerprint}:${day}`;
const commands = [
  ["INCR", minuteKey],
  ["EXPIRE", minuteKey, 120],
  ...countRound ? [["INCR", dailyKey], ["EXPIRE", dailyKey, 172_800]] : [],
];
```

Sources:
- `relay.mjs:33-101`

### 8.5.3.4 Forwarding Requests Upstream

- Requests are forwarded to the EverOS Cloud upstream (default `https://api.evermind.ai`).
- The server `EVEROS_CLOUD_API_KEY` is injected in the `Authorization` header.
- Client authorization headers are removed to prevent leaking client tokens.
- The request body size is limited (`RELAY_MAX_BODY_BYTES`) to protect resources.
- Request timeout is configurable with a default of 20 seconds.
- Response headers like `retry-after` are preserved.

Sources:
- `relay.mjs:103-175`

### 8.5.3.5 Client IP Handling

- Acquires client IP from Netlify's `context.ip` or header `x-nf-client-connection-ip`.
- Fallback to `"unknown"` if no IP found.

Source: `relay.mjs:29-31`

---

## 8.5.4 Deployment Configuration

### 8.5.4.1 Netlify Build Settings (`netlify.toml`)

```toml
[build]
  publish = "public"
  functions = "netlify/functions"

[build.environment]
  NODE_VERSION = "22"

[[headers]]
  for = "/*"
  [headers.values]
    X-Content-Type-Options = "nosniff"
    Referrer-Policy = "no-referrer"
    X-Frame-Options = "DENY"
```

- Publishes the static landing page from `public/`.
- Serves functions from `netlify/functions/`.
- Enforces security response headers globally.

Source: `netlify.toml:1-14`

### 8.5.4.2 Required Environment Variables

Configurable under Netlify project settings, **values must NOT be checked into the repo**:

| Variable                 | Required | Default                  | Description                                                      |
|--------------------------|----------|--------------------------|------------------------------------------------------------------|
| `EVEROS_CLOUD_API_KEY`   | Yes      | None                     | Server API key for EverOS Cloud                                  |
| `UPSTASH_REDIS_REST_URL` | Yes      | None                     | Upstash Redis REST endpoint URL                                 |
| `UPSTASH_REDIS_REST_TOKEN`| Yes     | None                     | Token for Upstash Redis REST API                                |
| `EVEROS_CLOUD_UPSTREAM`  | No       | `https://api.evermind.ai`| EverOS Cloud base URL upstream to proxy                        |
| `RELAY_RATE_PER_MIN`     | No       | 30                       | Max requests per minute per IP                                 |
| `RELAY_DAILY_ROUNDS`     | No       | 3                        | Max demo rounds per IP per day                                |
| `RELAY_UPSTREAM_TIMEOUT_MS`| No     | 20000                    | Upstream request timeout in ms                                 |
| `RELAY_MAX_BODY_BYTES`   | No       | 1000000                  | Maximum allowed request body size in bytes                    |

The relay enforces these limits strictly, returning appropriate HTTP errors on violation or unavailability of quota data.

Sources:  
- `README.md:8-29`  
- `relay.mjs:13-16, 43-101`

---

## 8.5.5 Public Landing Page

A minimal static HTML page at root (`/`) shows:

```html
<h1>EverOS Demo Relay</h1>
<p>This service powers the public <code>everos demo</code> experience.</p>
<p><a href="/healthz">Service health</a></p>
```

This page is served from the `public/index.html` file, allowing easy confirmation the site is live and providing a link to the health check endpoint.

Source: `public/index.html:1-17`

---

## 8.5.6 Testing

The `tests/relay.test.mjs` file contains extensive, credential-free tests verifying:

- Allowed API methods and paths.
- Health check returns expected readiness flags.
- Unauthorized endpoints return 403.
- API key injection and authorization header rewriting.
- Enforcement of rate limits and daily round quota.
- Behavior when Redis quota store is unavailable (fail closed).
- Ensure demo rounds are only spent on `/memory/add`, not `/memory/flush`.

The tests mock global `fetch` calls to both Redis and EverOS Cloud endpoints to simulate responses, allowing safe CI validation.

Typical test example asserting injected API key and status 202:

```js
assert.equal(calls[1].options.headers.authorization, "Bearer server-secret");
assert.notEqual(calls[1].options.headers.authorization, "Bearer client-secret");
```

Source: `tests/relay.test.mjs:1-198`

---

## 8.5.7 Data Flow and Sequence

Below is a sequence diagram of the key data flow for a demo client request:

```mermaid
sequenceDiagram
  participant Client
  participant NetlifyRelay as relay.mjs
  participant UpstashRedis as RedisQuota
  participant EverOSCloud as EverOS_Cloud

  Client->>NetlifyRelay: HTTP POST /api/v2/memory/add (no credentials)
  NetlifyRelay->>NetlifyRelay: Validate path & method (isAllowed)
  NetlifyRelay->>NetlifyRelay: Extract client IP and hash
  NetlifyRelay->>UpstashRedis: Increment per-minute and daily quota keys
  UpstashRedis-->>NetlifyRelay: Quota counts & limits
  alt Quotas OK
    NetlifyRelay->>EverOSCloud: Forward request with injected server API key
    EverOSCloud-->>NetlifyRelay: Response (JSON, status)
    NetlifyRelay-->>Client: Forward response
  else Rate limited or error
    NetlifyRelay-->>Client: HTTP 429 or 503 error response
  end
```

This encapsulates security (API key injection, quota checking) and functionality (relay for demo endpoints only).

Source: Code comprehension from `relay.mjs:25-195`

---

## 8.5.8 Component Association Diagrams

### Mapping Demo API Surface to Relay Code

```mermaid
graph TD
  A["Demo Client"] --> B["relay.mjs isAllowed()"]
  B -->|Allow| C["forwardRequest()"]
  C --> D["checkQuota()"]
  D --> E["Upstash Redis via REST API"]
  C --> F["EverOS Cloud Upstream\n`EVEROS_CLOUD_UPSTREAM`"]
  F --> G["EverOS Cloud Server API"]
```

- `isAllowed()` restricts API surface.
- `checkQuota()` enforces the distributed rate and daily limits.
- `forwardRequest()` manages authentication injecting server API key.
- Upstash Redis provides quota counter storage.
- EverOS Cloud is the target backend service.

Source: `relay.mjs:25-195`

---

### Deployment Environment and Config Associations

```mermaid
graph TD
  Netlify_Platform --> Env["Netlify Env Vars"]
  Env -->|EVEROS_CLOUD_API_KEY| relay["relay.mjs"]
  Env -->|UPSTASH_REDIS_REST_URL and TOKEN| relay
  Env -->|EVEROS_CLOUD_UPSTREAM| relay
  Env -->|RELAY_RATE_PER_MIN etc.| relay

  relay --> Functions["Netlify Functions Directory\n(netlify/functions/relay.mjs)"]
  Functions --> Netlify_Runtime

  pub["public/index.html"] --> Netlify_Build["Publish Directory\n(public/)"]
  Netlify_Build --> Netlify_Platform
```

- Environment variables configure keys, limits, upstream URL.
- Relay implemented as Netlify Function responding to HTTP triggers.
- Static resources served from public directory.

Source: `netlify.toml:1-14`, `README.md:8-29`

---

## 8.5.9 Usage and Deployment Instructions

1. **Netlify Project Setup:**

   - Start a new Netlify project linked to the EverOS fork repository branch (`feat/demo-cloud-interactive`).
   - Configure base directory as `deploy/netlify_relay`.
   - No build command needed; `netlify.toml` discovery.
   - Set required environment variables as per the table in 8.5.4.2.

2. **Testing Locally:**

   - Run `npm run check` in `deploy/netlify_relay` to run syntax and test validation without credentials.

3. **Verify Deployment:**

   - Health endpoint: `https://<site>.netlify.app/healthz` should return JSON flags indicating readiness.
   - Run `EVEROS_CLOUD_DEMO_URL=https://<site>.netlify.app everos demo` to test client interaction.

4. **Custom Domain:**

   - After validation, add the production custom domain via Netlify UI.

Sources: `README.md:31-43`, tests and relay logic

---

# Summary Table

| Aspect                | Description |
|-----------------------|-------------|
| Language & Runtime    | Node.js 22+, ES module, Netlify Functions |
| Entrypoint            | `netlify/functions/relay.mjs` function |
| Allowed API           | `POST /api/v2/memory/add`, `/flush`, `/search` |
| Quota Backend         | Upstash Redis (REST API) for rate and daily limits |
| Secrets               | API keys injected server-side, not leaked |
| Deployment            | Netlify project with environment variables |
| Testing Framework     | Node.js native `node:test` with mocks |
| Static Landing Page   | Simple info page on `/` |
| Integration          | Fronts standard EverOS Cloud API for demos |

---

# Additional References

- See `deploy/netlify_relay/README.md` for operational notes.
- Tests in `deploy/netlify_relay/tests/relay.test.mjs` ensure relay correctness.
- The `netlify.toml` config sets security headers and function paths.

This relay deployment is foundational for exposing EverOS demos publicly with controlled access, quota, and security guarantees.

---

# Appendix: Key Code Symbols Summary

| Symbol                  | File / Lines         | Role                                           |
|-------------------------|---------------------|------------------------------------------------|
| `isAllowed()`           | `relay.mjs:25-27`    | Validates if a request method+path is permissible |
| `checkQuota()`          | `relay.mjs:43-101`   | Enforces distributed quota using Upstash Redis REST API |
| `forwardRequest()`      | `relay.mjs:103-175`  | Forwards API request upstream with injected API key |
| `relay` (default export)| `relay.mjs:178-195`  | Netlify Function main request handler          |
| `DEFAULT_*` constants   | `relay.mjs:1-5`      | Default config for upstream, timeouts, limits  |
| `public/index.html`     | `public/index.html`  | Static landing page for root path               |
| `netlify.toml`          | `netlify.toml`       | Netlify build/deploy configuration              |
| `tests/relay.test.mjs`  | `tests/relay.test.mjs`| Test suite covering relay functionality          |

---

# End of 8.5 Netlify Relay Deployment

Sources:  
- `deploy/netlify_relay/netlify/functions/relay.mjs:1-200`  
- `deploy/netlify_relay/tests/relay.test.mjs:1-198`  
- `deploy/netlify_relay/README.md:1-53`  
- `deploy/netlify_relay/netlify.toml:1-14`  
- `deploy/netlify_relay/public/index.html:1-17`  
- `deploy/netlify_relay/package.json:1-13`

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [ACKNOWLEDGMENTS.md](ACKNOWLEDGMENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [docs/engineering.md](docs/engineering.md)
- [scripts/check_file_sizes.py](scripts/check_file_sizes.py)
- [tests/unit/test_scripts/test_check_file_sizes.py](tests/unit/test_scripts/test_check_file_sizes.py)

</details>



The Development Guide provides a comprehensive overview of the standards, practices, and infrastructure required to contribute to EverOS. The project follows a strict **Domain-Driven Design (DDD)** layered architecture and an **asynchronous-first** programming model to ensure scalability and maintainability.

## 🚀 Quick Start for Developers

EverOS is designed to be lightweight, requiring no external Docker or database services as it relies on Markdown, SQLite, and LanceDB [CONTRIBUTING.md:85-87]().

1.  **Environment Setup**: Clone the repository and install dependencies using `uv` and the provided Makefile: `make install` [docs/engineering.md:28](). This command installs both dependencies and pre-commit hooks (including `gitlint` for commit messages) [Makefile:34-36]().
2.  **Configuration**: Initialize the environment to generate local configuration: `everos init` [CONTRIBUTING.md:94]().
3.  **Verification**: Run the full suite of linting and tests: `make ci` [docs/engineering.md:34]().
4.  **Formatting**: Use `make format` to auto-fix code style issues using Ruff [docs/engineering.md:29]().

**Sources:** [docs/engineering.md:28-50](), [Makefile:34-36](), [CONTRIBUTING.md:85-94]()

---

## 🏛️ Architecture and Coding Standards

EverOS enforces a strict unidirectional dependency flow: `entrypoints → service → memory → infra` [CONTRIBUTING.md:110-111](). This is programmatically enforced via `import-linter` during the linting phase [Makefile:41]().

### Core Architectural Rules
*   **Layered DDD**: The codebase is divided into 4 primary layers: `entrypoints`, `service`, `memory`, and `infra`, supported by `component`, `core`, and `config` [CONTRIBUTING.md:110-111]().
*   **Async Constraints**: The framework is built on `asyncio` and `anyio`. All I/O operations must be non-blocking.
*   **Datetime Discipline**: Direct calls to `datetime.now()` or `time.time()` are forbidden. Use the centralized `everos.component.utils.datetime` utility. This is a **hard gate** enforced by `scripts/check_datetime_discipline.py` [Makefile:88-93](), [docs/engineering.md:96]().
*   **Language Policy**: All code, comments, and documentation must be in English. CJK characters are restricted to specific allowlists and scanned by `make check-cjk` [CONTRIBUTING.md:105-106]().
*   **Public Facades**: Every package must contain an `__init__.py` that re-exports the public API [CONTRIBUTING.md:108-109]().
*   **Path-Traversal Hardening**: Version 1.2.3 introduced `sanitize_dirname` in the persistence layer to prevent path traversal (CWE-22) in knowledge and skill storage.

For detailed implementation rules, see **[Architecture and Coding Standards](#9.1)**.

### System Entity Mapping
The following diagram bridges high-level architectural layers to their corresponding code packages and the storage "three-piece set".

**Diagram: System Layer to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Entrypoints_Layer"
        CLI["src/everos/entrypoints/cli/"]
        API["src/everos/entrypoints/api/"]
    end

    subgraph "Service_Layer"
        MEMORIZE_SVC["src/everos/service/memorize.py"]
        SEARCH_SVC["src/everos/service/search.py"]
        KNOWLEDGE_SVC["src/everos/service/knowledge.py"]
    end

    subgraph "Memory_Domain_Layer"
        EXTRACT_MEM["src/everos/memory/extract/"]
        CASCADE_MEM["src/everos/memory/cascade/"]
        REFLECTION_MEM["src/everos/memory/reflection/"]
    end

    subgraph "Infra_Layer_Persistence"
        MD_WRITER["Markdown_Writer/Reader"]
        SQL_MANAGER["sqlite_manager.py"]
        LANCEDB_MANAGER["lancedb_manager.py"]
    end

    CLI --> MEMORIZE_SVC
    API --> SEARCH_SVC
    MEMORIZE_SVC --> EXTRACT_MEM
    SEARCH_SVC --> LANCEDB_MANAGER
    EXTRACT_MEM --> MD_WRITER
    EXTRACT_MEM --> SQL_MANAGER
```
**Sources:** [CONTRIBUTING.md:110-111](), [docs/engineering.md:13-17]()

---

## 🧪 Testing Infrastructure

The project emphasizes stability through a tiered testing strategy (Unit, Integration, and E2E) and an 80% coverage gate.

*   **Test Organization**: The `tests/` directory mirrors the `src/everos/` package structure.
*   **Execution**:
    *   `make test`: Runs unit tests in `tests/unit` [Makefile:111-112]().
    *   `make integration`: Runs integration tests in `tests/integration` [Makefile:125-126]().
    *   `make cov`: Generates a coverage report and enforces an 80% failure threshold [Makefile:140-141]().
*   **Tiered Validation**: The suite validates behavior across Tier 1 (LLM-only), Tier 2 (+Embedding), and Tier 3 (+Rerank) configurations.
*   **Milvus Integration Tests**: Dedicated integration tests (`integration-milvus` job in CI) ensure compatibility with the Milvus vector database, covering API interactions and data truncation telemetry [ci.yml:129-193]().

For details on writing and running tests, see **[Testing Infrastructure](#9.2)**.

**Sources:** [Makefile:111-112, 125-126, 140-141](), [docs/engineering.md:91-102](), [CONTRIBUTING.md:146-150](), [ci.yml:129-193]()

---

## 🛠️ CI/CD, Scripts, and DevOps

EverOS utilizes GitHub Actions and a robust automation suite to maintain repository hygiene.

*   **CI Pipeline**: Every PR triggers workflows that execute linting, unit tests, integration tests, and package builds [Makefile:143](), [.github/workflows/docs.yml:8-11]().
    *   The `ci.yml` workflow includes jobs for Python 3.12 and 3.13 for unit and integration tests, and a dedicated job for Milvus integration tests [ci.yml:20-193]().
*   **Release Automation**: Tags trigger a PyPI Trusted Publishing workflow that builds, smoke-tests, and drafts a GitHub Release from `CHANGELOG.md`.
*   **Automation Scripts**:
    *   `scripts/check_repo_assets.py`: Blocks committed media like images or videos [Makefile:62-63]().
    *   `scripts/dump_openapi.py`: Ensures the `docs/openapi.json` remains in sync with the FastAPI app [Makefile:104-105]().
    *   `scripts/check_file_sizes.py`: Enforces a 640 KB file-size ceiling on all PRs [docs/engineering.md:70-74](), [Makefile:71](). This script checks changes against the merge base, requiring `fetch-depth: 0` in CI [ci.yml:28](), [scripts/check_file_sizes.py:65-69]().
*   **Docs Validation**: `make docs-check` validates Markdown links and internal consistency [Makefile:49-52]().

For details on the DevOps pipeline and automation scripts, see **[CI/CD, Scripts, and DevOps](#9.3)**.

**Sources:** [Makefile:49-52, 62-63, 71, 104-105, 143](), [docs/engineering.md:70-74, 91-102](), [.github/workflows/docs.yml:8-11](), [ci.yml:20-193, 28](), [scripts/check_file_sizes.py:65-69]()

---

## 🌿 Branching and Contributions

EverOS follows a structured branching and pull request strategy to manage contributions.

### Contribution Workflow
```mermaid
graph TD
    subgraph "Development_Cycle"
        FEAT_BRANCH["feat/<scope>-<desc>"]
        FIX_BRANCH["fix/<scope>-<desc>"]
        DOCS_BRANCH["docs/<scope>-<desc>"]
        CI_BRANCH["ci/<scope>-<desc>"]
    end

    subgraph "Quality_Gates"
        LINT_GATE["make lint"]
        UNIT_TEST_GATE["make test"]
        INTEG_TEST_GATE["make integration"]
        PACKAGE_BUILD_GATE["make package"]
        DOCS_CHECK_GATE["make docs-check"]
        COMMIT_CHECK_GATE["make check-commits"]
        PR_TITLE_CHECK_GATE["make check-pr-title"]
    end

    FEAT_BRANCH --> PR_OPEN["Open Pull Request"]
    FIX_BRANCH --> PR_OPEN
    DOCS_BRANCH --> PR_OPEN
    CI_BRANCH --> PR_OPEN

    PR_OPEN --> LINT_GATE
    PR_OPEN --> UNIT_TEST_GATE
    PR_OPEN --> INTEG_TEST_GATE
    PR_OPEN --> PACKAGE_BUILD_GATE
    PR_OPEN --> DOCS_CHECK_GATE
    PR_OPEN --> COMMIT_CHECK_GATE
    PR_OPEN --> PR_TITLE_CHECK_GATE

    LINT_GATE & UNIT_TEST_GATE & INTEG_TEST_GATE & PACKAGE_BUILD_GATE & DOCS_CHECK_GATE & COMMIT_CHECK_GATE & PR_TITLE_CHECK_GATE --> REVIEW_APPROVAL["Review & Approval"]
    REVIEW_APPROVAL --> MERGE_MAIN["Merge to main (Protected)"]
```

*   **Branch Strategy**: `main` is the default and protected branch. Create scoped branches from `main`: `feat/*`, `fix/*`, `docs/*`, `ci/*`, `chore/*`, `refactor/*` [CONTRIBUTING.md:121-126]().
*   **Commit Messages**: Follow [Conventional Commits](https://www.conventionalcommits.org) (e.g., `type(scope): subject`). This is enforced by `gitlint` in the `commit-msg` hook and CI [docs/engineering.md:109-114](), [.claude/skills/commit/SKILL.md:8-9]().
*   **Pre-commit Hooks**: Local checks are run via `pre-commit` including `ruff`, `trailing-whitespace`, `check-yaml`, `check-toml`, `check-added-large-files` (640KB limit), `check-merge-conflict`, and `detect-private-key` [.pre-commit-config.yaml:5-31]().
*   **Claude Code Integration**: The repo ships with configuration and skills to help automate workflows like `/commit`, `/pr`, and `/new-branch` [docs/engineering.md:120-126](), [.claude/skills/commit/SKILL.md:3](), [.claude/skills/pr/SKILL.md:3](), [.claude/skills/new-branch/SKILL.md:3]().

**Sources:** [CONTRIBUTING.md:121-126](), [docs/engineering.md:83-114, 120-126](), [.claude/skills/commit/SKILL.md:3, 8-9](), [.claude/skills/pr/SKILL.md:3](), [.claude/skills/new-branch/SKILL.md:3](), [.pre-commit-config.yaml:5-31]()

---

## 🔒 Security Policy and Agent Skills

EverOS prioritizes security and provides a clear process for reporting vulnerabilities.

*   **Vulnerability Reporting**: Follow the private process outlined in `SECURITY.md` for reporting security issues [CONTRIBUTING.md:56-57]().
*   **Hardening Posture**: The codebase includes defenses against common vulnerabilities, such as path traversal, upload caps, and file-size gates.
*   **Agent Workflows**: The `.claude/skills` and `.claude/rules` directories define workflows for AI contributors, including skills for `commit`, `new-branch`, `pr`, `release`, and `add-memory-kind`. These skills help enforce development standards and automate routine tasks.

For details on security practices and agent workflows, see **[Security Policy and Agent Skills](#9.4)**.

**Sources:** [CONTRIBUTING.md:56-57]()

---

# Page: Architecture and Coding Standards

# Architecture and Coding Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/rules/module-docstring.md](.claude/rules/module-docstring.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [QUICKSTART.md](QUICKSTART.md)
- [docs/engineering.md](docs/engineering.md)
- [docs/how-memory-works.md](docs/how-memory-works.md)
- [docs/knowledge.md](docs/knowledge.md)
- [docs/openapi.json](docs/openapi.json)
- [docs/reflection.md](docs/reflection.md)
- [pyproject.toml](pyproject.toml)
- [scripts/check_file_sizes.py](scripts/check_file_sizes.py)
- [tests/unit/test_entrypoints/test_cli/test_cascade_root_position.py](tests/unit/test_entrypoints/test_cli/test_cascade_root_position.py)
- [tests/unit/test_scripts/test_check_file_sizes.py](tests/unit/test_scripts/test_check_file_sizes.py)
- [uv.lock](uv.lock)

</details>



This page defines the architectural principles and coding standards for EverOS. Adherence to these standards ensures system stability, maintainability, and high performance in a local-first, asynchronous memory framework.

## Hexagonal DDD Architecture and Dependency Rules

EverOS is built as a DDD-layered framework [docs/engineering.md:16-16](). The system enforces a strict **single-direction downward dependency rule** to prevent circular dependencies and ensure a clean separation of concerns [docs/engineering.md:16-16]().

### Layer Definitions
*   **entrypoints/**: The presentation layer containing the Typer-based CLI [pyproject.toml:154-155]() and FastAPI HTTP API [docs/openapi.json:51-52](). It contains no business logic.
*   **service/**: The application layer responsible for use-case orchestration (memorize, search, get, knowledge) [docs/openapi.json:57-58]().
*   **memory/**: The domain layer containing the core logic for extraction, search, cascade, and domain models [docs/how-memory-works.md:103-103]().
*   **infra/**: Infrastructure adapters, primarily `persistence` (Markdown, SQLite, LanceDB) [docs/how-memory-works.md:29-33]().
*   **component/ / core/ / config/**: Cross-cutting layers providing injectable providers (LLM, Embedding, Parser), observability primitives, and settings [docs/engineering.md:41-41]().

### Hard Constraints
1.  **Layering**: An outer layer may import an inner layer, but never the reverse (e.g., `entrypoints` → `service` → `memory` → `infra`) [docs/engineering.md:16-16]().
2.  **Enforcement**: These rules are enforced via `import-linter` using the `layers` contract type [docs/engineering.md:16-16](), [Makefile:41-41]().
3.  **Public Facade**: Every package must maintain a clean public API via `__init__.py`. Internal module structures are hidden by re-exporting public entities [docs/engineering.md:16-16]().

### Architecture Mapping
The following diagram bridges the conceptual layers (Natural Language Space) to the specific package structures and enforcement tools (Code Entity Space).

**DDD Layer Mapping**
```mermaid
graph TD
    subgraph "Natural_Language_Space_(Architecture)"
        DIR["'Single Downward Direction'"]
        FAC["'Public Facade Discipline'"]
        ISO["'Subsystem Isolation'"]
    end

    subgraph "Code_Entity_Space_(Implementation)"
        IL["import-linter"]
        INIT["__init__.py_re-exports"]
        
        EP["everos.entrypoints"]
        SV["everos.service"]
        MM["everos.memory"]
        IF["everos.infra"]
        OME["everos.memory.ome"]
    end

    DIR --> IL
    FAC --> INIT
    ISO --> OME

    EP --> SV
    SV --> MM
    MM --> IF
    
    IL --"enforces_on"--> EP
    IL --"enforces_on"--> SV
    IL --"enforces_on"--> MM
    
    INIT --"hides_internals_of"--> IF
```
Sources: [docs/engineering.md:16-16](), [Makefile:41-41]()

## Full Async Architecture

EverOS is async end-to-end to support non-blocking memory processing and high-concurrency retrieval. The architecture utilizes `asyncio` and `anyio` to maintain a responsive execution flow [pyproject.toml:78-78]().

### Async Constraints
*   **No Blocking Calls**: Synchronous file I/O or blocking network calls are prohibited in the main event loop.
*   **AnyIO Integration**: Used for async file I/O and thread offloading [pyproject.toml:78-78]().
*   **Persistence Drivers**: The system uses `aiosqlite` for async SQLite access [pyproject.toml:30-30]().
*   **Supervised Loops (v1.2.3)**: Background loops in the `CascadeWorker` feature supervised execution with escalating backoff and SIGTERM on budget exhaustion to prevent silent failures [docs/how-memory-works.md:129-132]().

Sources: [pyproject.toml:30-78](), [docs/how-memory-works.md:129-132]()

## The Two-Zone Datetime Discipline

EverOS enforces a strict "two-zone" policy: **Persist in UTC, present in Display TZ**. This discipline is critical for maintaining consistency across distributed extraction pipelines [QUICKSTART.md:150-150]().

### Hard CI Gates
The build includes specific checks (`make check-datetime`) to ensure no naive datetimes or banned timezone-unaware operations enter the codebase [Makefile:92-93](). Any code that bypasses the `everos.component.utils.datetime` utility (e.g., calling raw `datetime.now()`, `time.time()`, or naked `datetime(...)` constructors) will fail the build [Makefile:88-93](), [Makefile:16-16]().

| Requirement | Logic |
| :--- | :--- |
| Storage | Always UTC ISO8601 strings in Markdown frontmatter and SQLite [QUICKSTART.md:150-150](). |
| Search | Query timeframes are normalized to UTC before hitting LanceDB [QUICKSTART.md:150-150](). |
| Display | Converted to user-configured timezone only at the edge (CLI/API) [QUICKSTART.md:150-150](). |

Sources: [Makefile:88-93](), [Makefile:16-16](), [QUICKSTART.md:150-150]()

## Coding Standards and Linting

### Ruff Linting Rules
The project uses `ruff` as the unified tool for formatting and linting [pyproject.toml:161-163]().
*   **Rule Sets**: The configuration selects `E` (Error), `F` (Pyflakes), `I` (Isort), `N` (Naming), `UP` (Pyupgrade), `B` (Bugbear), `SIM` (Simplicity), `ASYNC` (Async), and `RUF` (Ruff-specific rules) [pyproject.toml:166-167]().
*   **Formatting**: Enforced via `ruff format` [Makefile:108-109]().
*   **File Size Ceiling**: A 640 KB limit is enforced on every PR via `scripts/check_file_sizes.py` to prevent large binaries from entering the repo [scripts/check_file_sizes.py:35-35](), [Makefile:70-71]().

### Naming Conventions
Consistency is maintained via specific suffixes for functional roles:
*   `*Manager`: Orchestrators (e.g., `LancedbManager`).
*   `*Provider`: Injectable services (e.g., `LLMProvider`).
*   `*Reader` / `*Writer`: Persistence adapters (e.g., `KnowledgeWriter`).
*   `*Recaller`: Specific search strategy implementations.

### Module Docstring Rules
Every module (`.py` file) must have a docstring that describes its purpose and contents. This is enforced by a custom `ruff` rule or a pre-commit hook.
*   **Purpose**: Clearly state the module's role in the system.
*   **Contents**: Briefly list the main classes, functions, or concepts defined within.

Sources: [.claude/rules/module-docstring.md:1-10]()

### Language Policy
The project is **English-first** for all technical artifacts [docs/engineering.md:110-110]().
*   CJK characters are only permitted in test fixtures [docs/engineering.md:110-110]().
*   Compliance is monitored via `make check-cjk` [Makefile:85-86]().

**Coding Standards Enforcement**
```mermaid
graph LR
    subgraph "Natural_Language_Space_(Standards)"
        FMT["'Consistent Formatting'"]
        TYP["'Type Safety'"]
        FAC["'Encapsulated Internals'"]
        CLK["'No Stray CJK'"]
        DOC["'Module Docstrings'"]
    end

    subgraph "Code_Entity_Space_(Enforcement)"
        RUFF["ruff_check/format"]
        IL["import-linter"]
        INIT["__init__.py_facade"]
        CJK["check_cjk.py"]
        DOC_LINT["ruff_docstring_check"]
    end

    FMT --> RUFF
    TYP --> IL
    FAC --> INIT
    CLK --> CJK
    DOC --> DOC_LINT
```
Sources: [pyproject.toml:161-167](), [Makefile:38-48](), [scripts/check_file_sizes.py:35-35](), [docs/engineering.md:110-110](), [.claude/rules/module-docstring.md:1-10]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [scripts/check_commit_messages.py](scripts/check_commit_messages.py)
- [scripts/check_docs.py](scripts/check_docs.py)
- [src/everos/entrypoints/cli/commands/cascade.py](src/everos/entrypoints/cli/commands/cascade.py)
- [src/everos/infra/persistence/lancedb/__init__.py](src/everos/infra/persistence/lancedb/__init__.py)
- [src/everos/memory/cascade/__init__.py](src/everos/memory/cascade/__init__.py)
- [src/everos/memory/cascade/_backfill.py](src/everos/memory/cascade/_backfill.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/integration/search/_helpers.py](tests/integration/search/_helpers.py)
- [tests/integration/search/test_search_e2e.py](tests/integration/search/test_search_e2e.py)
- [tests/integration/test_cascade_cli_integration.py](tests/integration/test_cascade_cli_integration.py)
- [tests/integration/test_memorize_integration.py](tests/integration/test_memorize_integration.py)
- [tests/unit/test_memory/test_cascade/test_backfill_optimize.py](tests/unit/test_memory/test_cascade/test_backfill_optimize.py)
- [tests/unit/test_memory/test_search/test_dto.py](tests/unit/test_memory/test_search/test_dto.py)
- [tests/unit/test_service/test_memorize_span.py](tests/unit/test_service/test_memorize_span.py)

</details>





The EverOS testing infrastructure is a multi-tiered system designed to validate the integrity of the Markdown-as-source-of-truth persistence model, the complex memory extraction pipelines, and the tiered capability model introduced in v1.2.1. It enforces strict architectural boundaries through a mirrored package structure and automated quality gates managed via the `Makefile` and GitHub Actions workflows [scripts/check_commit_messages.py:1-115]().

## Test Organization and Hierarchy

Tests are organized into tiers based on scope and resource requirements. The structure mirrors the `src/everos/` package layout to ensure predictable test discovery.

### Tiered Testing Structure

| Tier | Directory | Command | Description |
| :--- | :--- | :--- | :--- |
| **Unit** | `tests/unit/` | `make test` | Fast, credential-free tests for individual components [scripts/check_commit_messages.py:1-115](). |
| **Integration** | `tests/integration/` | `make integration` | Validates interactions between layers, such as Cascade sync or OME strategy dispatch [scripts/check_commit_messages.py:1-115](). |
| **Tier Integration** | `tests/integration/test_tiers/` | N/A | Validates behavior across Tier 1 (LLM), Tier 2 (+Embed), and Tier 3 (+Rerank) [tests/integration/search/test_search_e2e.py:1-46](). |
| **E2E** | `tests/e2e/` | N/A | Full pipeline tests using real LLM/Embedding credentials for agent trajectories [tests/integration/search/test_search_e2e.py:1-46]().

### Mirrored Package Mapping
The unit test suite follows a strict 1:1 mapping with the source code. For example, `tests/unit/test_service/test_memorize.py` mirrors `src/everos/service/memorize.py`.

Title: Source to Test Mirroring Logic
```mermaid
graph LR
    subgraph "Source Space (src/everos/)"
        S1["memory/search/manager.py"]
        S2["infra/ome/engine.py"]
        S3["service/memorize.py"]
    end

    subgraph "Test Space (tests/unit/)"
        T1["test_memory/test_search/test_manager.py"]
        T2["test_infra/test_ome/test_engine.py"]
        T3["test_service/test_memorize.py"]
    end

    S1 -.-> T1
    S2 -.-> T2
    S3 -.-> T3
```
**Sources:** `tests/conftest.py` [10-15](), `tests/unit/test_service/test_memorize_span.py` [1-77]().

## Test Execution and Configuration

EverOS uses `pytest` with the `pytest-asyncio` plugin in `auto` mode.

### Isolation and Hermeticity
The testing environment ensures isolation by clearing singleton caches and pinning environment variables in `tests/conftest.py` to prevent local developer configurations from leaking into the suite:

*   **`EVEROS_ROOT` Pinning**: The `_isolate_everos_root` fixture sets `EVEROS_ROOT` to a `tmp_path` so no test reads the developer's own `everos.toml` [tests/conftest.py:30-43]().
*   **Settings Cache Reset**: The `_reset_settings_cache` fixture clears `functools.cache` for `load_settings`, the `_display_tz` module, and `structlog` defaults around every test [tests/conftest.py:46-79](). It also resets the `_partition_locks` module to prevent `RuntimeError` due to locks bound to dead event loops in `pytest-asyncio` [tests/conftest.py:60-69]().
*   **Capability Singletons**: Fixtures force `EmbeddingCapability`, `RerankCapability`, and `MultimodalLLMCapability` to `available=False` by default [tests/conftest.py:82-132](). Tests requiring these features must explicitly opt-in by resetting the accessor to `None`, which triggers a lazy rebuild from the test-provided settings [tests/conftest.py:99-101]().

### Specialized Markers
*   **`live_llm`**: Used for tests requiring active LLM API credentials, typically in E2E scenarios.
*   **`slow`**: Marks long-running tests (e.g., full pipeline drains) to allow exclusion during fast developer loops [tests/integration/search/test_search_e2e.py:46-46]().

**Sources:** `tests/conftest.py` [30-132](), `tests/integration/search/test_search_e2e.py` [46-46]().

## Integration Tests

### Cascade CLI Integration
The `tests/integration/test_cascade_cli_integration.py` module verifies the `everos cascade` CLI commands. These tests drive actual Typer commands against a real SQLite and LanceDB instance under a temporary memory root. They validate the in-process orchestration that unit tests cannot reach, such as the `_runtime()` context, queue summary formatting, and full `cascade sync <path>` round-trips [tests/integration/test_cascade_cli_integration.py:1-13]().

The CLI commands internally call `asyncio.run(_run())`, making these tests synchronous to avoid conflicts with `pytest-asyncio`'s auto mode [tests/integration/test_cascade_cli_integration.py:10-12]().

Key functionalities tested include:
*   `cascade status`: Verifies correct output for an empty queue [tests/integration/test_cascade_cli_integration.py:57-65]().
*   `cascade fix`: Checks behavior when no failed rows exist, both with and without the `--apply` flag [tests/integration/test_cascade_cli_integration.py:68-80]().
*   `cascade sync`: Ensures the orchestrator drains even an empty queue and handles paths outside the memory root or unmatched paths [tests/integration/test_cascade_cli_integration.py:83-155]().
*   Seeding pending rows and verifying `status` output [tests/integration/test_cascade_cli_integration.py:158-170]().

Title: Cascade CLI Integration Test Flow
```mermaid
graph TD
    A[CLI Runner] --> B{everos cascade command}
    B -- "status" --> C{Empty Queue Status}
    B -- "fix" --> D{No Failed Rows}
    B -- "sync" --> E{Empty Queue Sync}
    B -- "sync <path_outside_root>" --> F{Error: Path Outside Root}
    B -- "sync <unmatched_path>" --> G{Error: Unmatched Kind}
    H[Seed Pending Row] --> B
    C --> I[Assert "0" in output]
    D --> J[Assert "no failed rows" in output]
    E --> K[Assert "sync complete" and "processed 0 row(s)"]
    F --> L[Assert exit code != 0 and error message]
    G --> M[Assert exit code == 1 and error message]
    H --> N[Assert "1" in status output]
```
**Sources:** `tests/integration/test_cascade_cli_integration.py` [1-13, 57-170](), `src/everos/entrypoints/cli/commands/cascade.py` [1-28]().

### Memorize Integration
The `tests/integration/test_memorize_integration.py` module provides end-to-end integration tests for the `memorize` service. It drives `service.memorize.memorize()` with a `FakeLLMClient` to ensure the full chain (ingest → boundary → user/agent pipeline → Markdown + OME emit) runs without real LLM calls [tests/integration/test_memorize_integration.py:1-16]().

The test isolates state by:
*   Redirecting `MemoryRoot.resolve()` to a `tmp_path` [tests/integration/test_memorize_integration.py:110-111]().
*   Resetting service-layer lazy singletons [tests/integration/test_memorize_integration.py:120-132]().
*   Starting/stopping a per-test `OfflineEngine` [tests/integration/test_memorize_integration.py:134-134]().
*   Patching `get_llm_client` (boundary + strategies) onto a fake [tests/integration/test_memorize_integration.py:159-160]().

OME strategies (atomic/foresight) are silenced via `mock_aextract` to focus on the synchronous boundary + pipeline + Markdown path [tests/integration/test_memorize_integration.py:170-179]().

Title: Memorize Integration Test Flow
```mermaid
graph TD
    A[memorize_env fixture] --> B{Setup Environment}
    B --> C[Redirect MemoryRoot to tmp_path]
    B --> D[Reset Service Singletons]
    B --> E[Start OME Engine]
    B --> F[Patch LLM Client with FakeLLMClient]
    B --> G[Mock OME Extractors]
    H[Test Function] --> I{Call memorize()}
    I --> J[Ingest Messages]
    J --> K[Boundary Detection (FakeLLM)]
    K --> L[User/Agent Pipeline]
    L --> M[Write Markdown Files]
    M --> N[Emit OME Events]
    N --> O[Verify Markdown Output]
    O --> P[Verify SQLite State]
```
**Sources:** `tests/integration/test_memorize_integration.py` [1-179]().

### Search Integration
The `tests/integration/search/test_search_e2e.py` module provides end-to-end search integration tests over a real LoCoMo corpus. It pins various paths through the `SearchManager` to validate keyword, vector, and hybrid search, as well as owner partitioning and filter DSL compilation [tests/integration/search/test_search_e2e.py:1-12]().

The corpus is built once by `_ingested_memory_root` (a session-scoped fixture) and shared across tests. Each test re-attaches a fresh lifespan via `search_client` to ensure search-manager singletons rebuild from a cold state [tests/integration/search/test_search_e2e.py:14-19](). Queries are derived from the corpus's own `atomic_facts` Markdown files via `pick_query_seeds`, ensuring closed-loop correctness [tests/integration/search/test_search_e2e.py:20-23]().

Assertions follow the "conservation + lower bound + shape" convention, avoiding exact ranks or scores due to the non-deterministic nature of LLM-driven retrieval [tests/integration/search/test_search_e2e.py:24-28]().

Key tests include:
*   `test_keyword_recalls_atomic_fact_origin`: Verifies BM25 recall for fact-derived bigrams [tests/integration/search/test_search_e2e.py:52-94]().
*   `test_vector_recalls_atomic_fact_origin`: Verifies cosine ANN recall for facts [tests/integration/search/test_search_e2e.py:120-135]().
*   `test_hybrid_with_profile_returns_profile`: Ensures `include_profile=true` populates the profiles array [tests/integration/search/test_search_e2e.py:140-162]().
*   `test_partition_respects_owner_id`: Validates cross-owner isolation [tests/integration/search/test_search_e2e.py:167-185]().

Title: Search Integration Test Flow
```mermaid
graph TD
    A[ingested_memory_root fixture] --> B{Build LoCoMo Corpus}
    B --> C[Populate LanceDB with Episodes, Facts, Profiles]
    D[search_client fixture] --> E{Attach Fresh Lifespan}
    E --> F[Rebuild SearchManager Singletons]
    G[Test Function] --> H{Pick Query Seeds from Corpus}
    H --> I{Send Search Request to /api/v1/memory/search}
    I --> J{SearchManager Orchestrates Recall}
    J --> K{LanceDB Query (BM25/Vector/Hybrid)}
    K --> L{Return Search Results}
    L --> M[Assert Recall Invariants (min_score, owner_id, shape)]
```
**Sources:** `tests/integration/search/test_search_e2e.py` [1-185](), `tests/integration/search/_helpers.py` [1-202](), `tests/unit/test_memory/test_search/test_dto.py` [1-149]().

### OME Strategies Integration
The `tests/integration/test_ome_strategies_integration.py` module provides end-to-end tests for the Offline Memory Engine (OME) strategies. It verifies the full chain from emitting a pipeline event to successful strategy dispatch and log line generation [tests/integration/test_ome_strategies_integration.py:1-1]().

The test uses a `_DeterministicHashEmbedder` to provide consistent, well-spread vectors for clustering, ensuring that `cluster_by_geometry` and `cluster_by_llm` have meaningful signals [tests/integration/test_ome_strategies_integration.py:26-50](). It also patches LLM clients and extractors to control their behavior and focuses on the OME's dispatch mechanism [tests/integration/test_ome_strategies_integration.py:123-136]().

The test ensures:
*   `MemoryRoot.resolve()` is redirected to a temporary path [tests/integration/test_ome_strategies_integration.py:98-103]().
*   Singletons are reset to rebuild against the patched `MemoryRoot` [tests/integration/test_ome_strategies_integration.py:105-110]().
*   `ome.toml` overrides, such as enabling `extract_foresight`, are correctly applied and visible in the OME registry [tests/integration/test_ome_strategies_integration.py:149-172]().
*   Events like `UserPipelineStarted` and `EpisodeExtracted` correctly trigger their respective strategies, leading to `SUCCESS` run records [tests/integration/test_ome_strategies_integration.py:174-184]().

Title: OME Strategy Integration Test Flow
```mermaid
sequenceDiagram
    participant T as "test_ome_strategies_integration.py"
    participant OME as "OfflineEngine"
    participant S as "OME Strategies"
    participant L as "Logging"

    T->>OME: Start Engine
    T->>OME: Emit UserPipelineStarted Event
    OME->>S: Dispatch extract_foresight
    T->>OME: Emit EpisodeExtracted Event
    OME->>S: Dispatch extract_atomic_facts
    S->>L: Log strategy_run_success
    T->>OME: Drain Engine
    T->>OME: List Run Records
    T->>T: Assert RunStatus.SUCCESS for strategies
```
**Sources:** `tests/integration/test_ome_strategies_integration.py` [1-184](), `src/everos/infra/ome/testing/harness.py` [1-121]().

### Cascade Backfill Optimize
The `tests/unit/test_memory/test_cascade/test_backfill_optimize.py` module specifically tests the `optimize()` call after the Phase 1 backfill loop in the cascade daemon. This ensures that LanceDB compaction occurs, preventing unbounded growth of on-disk directories due to partial-column updates [tests/unit/test_memory/test_cascade/test_backfill_optimize.py:1-16]().

The test uses a `_FakeRepo` to simulate LanceDB operations and can be configured to fail updates, optimizes, or prunes to test error handling [tests/unit/test_memory/test_cascade/test_backfill_optimize.py:64-106](). It verifies:
*   `optimize()` fires exactly once when rows are processed [tests/unit/test_memory/test_cascade/test_backfill_optimize.py:150-172]().
*   `optimize()` does not fire when zero rows are processed [tests/unit/test_memory/test_cascade/test_backfill_optimize.py:200-210]().
*   `optimize()` failures are logged as warnings but do not abort the phase [tests/unit/test_memory/test_cascade/test_backfill_optimize.py:213-226]().
*   `prune()` is called once after `optimize()` with the correct retention window [tests/unit/test_memory/test_cascade/test_backfill_optimize.py:173-178]().

**Sources:** `tests/unit/test_memory/test_cascade/test_backfill_optimize.py` [1-267](), `src/everos/memory/cascade/_backfill.py` [1-172]().

## Tier Integration Testing (v1.2.1+)

Introduced in v1.2.1, the `test_tiers/` suite validates the system's behavior across different capability levels.

*   **Tier 3 Validation**: `test_tier3_full.py` ensures that when LLM, Embedding, and Rerank are available, all search methods (`keyword`, `vector`, `hybrid`, `agentic`) return 200 OK [tests/integration/search/test_search_e2e.py:1-46]().
*   **Capability Reporting**: Tests verify that `/health` correctly reports the active capability matrix and ensures features like `vector_search` or `skill_extraction` are not in the `disabled_features` list [tests/integration/search/test_search_e2e.py:1-46]().

**Sources:** `tests/integration/search/test_search_e2e.py` [1-46]().

## E2E Agent Pipeline

The `test_add_flush_agent_pipeline_e2e.py` module contains the `test_agent_pipeline_e2e_mixed_tenancy` test, which exercises the full ingestion flow from HTTP `/add` to LanceDB `agent_skill` storage [tests/integration/search/test_search_e2e.py:1-46](). This test uses real LLM and embedding credentials, with the embedding capability explicitly opted in via the `_opt_in_real_embedding` fixture [tests/integration/search/test_search_e2e.py:1-46]().

### Data Flow and Assertions
1.  **Ingestion**: Drives trajectories through `/api/v1/memory/add` and `/api/v1/memory/flush` [tests/integration/search/test_search_e2e.py:1-46]().
2.  **Concurrency Strategy**: Handles mixed tenancy by running independent owners concurrently and shared owners sequentially to avoid race conditions on clustering [tests/integration/search/test_search_e2e.py:1-46]().
3.  **Draining**: Uses `pipeline_done_poll` to wait for the OME chain (case → cluster → skill) and Cascade daemon to synchronize Markdown files into the vector index over multiple rounds with brief sleeps [tests/integration/search/test_search_e2e.py:1-46]().
4.  **Verification**: Performs white-box assertions on `memcell` SQLite rows, `.md` files in the filesystem, and `agent_case`/`agent_skill` rows in LanceDB [tests/integration/search/test_search_e2e.py:1-46]().

Title: E2E Pipeline Data Flow
```mermaid
sequenceDiagram
    participant T as "test_add_flush_agent_pipeline_e2e.py"
    participant A as "FastAPI (memorize service)"
    participant M as "Markdown Writer"
    participant OME as "Offline Memory Engine"
    participant C as "Cascade Daemon"
    participant L as "LanceDB Repository"

    T->>A: POST /api/v2/memory/add (Trajectories)
    A->>M: Write Episode/Memcell .md
    T->>A: POST /api/v2/memory/flush
    A-->>T: 200 OK (triggers OME events)
    OME->>M: Write AgentCase/AgentSkill .md
    Note over C,L: Background Sync
    C->>M: Watch/Scan Markdown
    C->>L: Update agent_case/agent_skill tables
    T->>L: Verify agent_case rows by owner_id
    T->>L: Verify agent_skill rows by owner_id
    T->>OME: Verify OME run_records
```

**Sources:** `tests/integration/search/test_search_e2e.py` [1-46]().

## Quality Gates

*   **Coverage Gate**: The `make cov` command enforces a hard failure if total test coverage falls under 80% [scripts/check_commit_messages.py:1-115]().
*   **Shared Fixtures**: `long_conversation` is defined in the root `conftest.py` to support both `tests/e2e/` and `tests/integration/search/` [tests/conftest.py:10-15, 134-137]().

**Sources:** `scripts/check_commit_messages.py` [1-116](), `tests/conftest.py` [10-15, 134-137]().

---

# Page: CI/CD, Scripts, and DevOps

# CI/CD, Scripts, and DevOps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/release/SKILL.md](.claude/skills/release/SKILL.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/commits.yml](.github/workflows/commits.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [ACKNOWLEDGMENTS.md](ACKNOWLEDGMENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [docs/engineering.md](docs/engineering.md)
- [scripts/check_commit_messages.py](scripts/check_commit_messages.py)
- [scripts/check_docs.py](scripts/check_docs.py)
- [scripts/check_file_sizes.py](scripts/check_file_sizes.py)
- [scripts/check_pr_title.py](scripts/check_pr_title.py)
- [tests/integration/search/_helpers.py](tests/integration/search/_helpers.py)
- [tests/integration/search/test_search_e2e.py](tests/integration/search/test_search_e2e.py)
- [tests/unit/test_memory/test_search/test_dto.py](tests/unit/test_memory/test_search/test_dto.py)
- [tests/unit/test_scripts/test_check_file_sizes.py](tests/unit/test_scripts/test_check_file_sizes.py)
- [tests/unit/test_scripts/test_check_pr_title.py](tests/unit/test_scripts/test_check_pr_title.py)

</details>



The EverOS DevOps ecosystem ensures high code quality, architectural integrity, and operational consistency through a multi-layered approach involving GitHub Actions, local pre-commit hooks, and a comprehensive suite of Python-based validation scripts. The system prioritizes the "Markdown-as-source-of-truth" philosophy, strict architectural boundaries, and automated publishing via Trusted Publishing.

## GitHub Actions Workflows

The CI/CD pipeline is divided into specialized workflows that manage code validation, commit hygiene, documentation integrity, and automated releases.

### Workflow Overview

| Workflow | File | Triggers | Key Jobs |
| :--- | :--- | :--- | :--- |
| **CI** | `ci.yml` | Push to `main`, PRs | Linting, unit tests (3.12 & 3.13), integration tests (3.12 & 3.13, Milvus), package build smoke-test [[.github/workflows/ci.yml:4-198]]() |
| **Commit Lint** | `commits.yml` | Push to `main`, PRs | Validates Conventional Commit subjects and PR titles [[.github/workflows/commits.yml:1-41]]() |
| **Docs** | `docs.yml` | Every PR / Push to `main` | Validates Markdown docs via `make docs-check` [[.github/workflows/docs.yml:1-28]]() |
| **Release** | `release.yml` | Version tags (`vX.Y.Z*`) | Builds, smoke-tests, and publishes to PyPI via OIDC [[.github/workflows/release.yml:1-57]]() |

### CI Job Execution Flow
CI is a thin wrapper over the `Makefile` to ensure local and remote consistency [[.github/workflows/ci.yml:1-2]]().

```mermaid
graph TD
    subgraph "CI_Pipeline"
        LINT["make lint"]
        UNIT_PY312["make test (Python 3.12)"]
        UNIT_PY313["make test (Python 3.13)"]
        INT_PY312["make integration (Python 3.12)"]
        INT_PY313["make integration (Python 3.13)"]
        INT_MILVUS["make integration (Milvus 2.6)"]
        PKG["make package"]
    end

    subgraph "Lint_Details"
        RUFF["ruff check/format"]
        IMPL["import-linter"]
        DT["check_datetime_discipline.py"]
        OA["check-openapi"]
        ASSETS["check_repo_assets.py"]
        NAMES["check_deprecated_names.py"]
        GHDOCS["check_github_contributor_docs.py"]
        SIZE["check_file_sizes.py"]
    end

    LINT --> RUFF
    LINT --> IMPL
    LINT --> DT
    LINT --> OA
    LINT --> ASSETS
    LINT --> NAMES
    LINT --> GHDOCS
    LINT --> SIZE

    LINT --> UNIT_PY312
    LINT --> UNIT_PY313
    UNIT_PY312 --> INT_PY312
    UNIT_PY313 --> INT_PY313
    INT_PY312 --> INT_MILVUS
    INT_PY313 --> PKG
    INT_MILVUS --> PKG
```
**Sources:** [[.github/workflows/ci.yml:20-198]](), [[.github/workflows/docs.yml:1-28]]()

---

## Makefile and Local Development

The `Makefile` serves as the primary interface for developers, wrapping complex `uv` and script invocations into standard targets.

### Core Targets
- **`make install`**: Sets up the full development environment, including dependencies via `uv sync --frozen` and installing pre-commit hooks for both `pre-commit` and `commit-msg` stages [[Makefile:34-37]]().
- **`make lint`**: A composite target that runs `ruff`, `import-linter`, asset checks, product naming checks, datetime discipline, and repository file size gates [[Makefile:39-47]]().
- **`make ci`**: A meta-target that executes `lint`, `test`, `integration`, and `package` sequentially to verify a change before pushing [[Makefile:143]]().
- **`make test`**: Executes unit tests located in `tests/unit/` using `pytest` [[Makefile:111-112]]().
- **`make integration`**: Executes integration tests located in `tests/integration/` [[Makefile:125-126]]().
- **`make cov`**: Runs unit and integration tests with a hard coverage gate of 80% [[Makefile:139-141]]().
- **`make check-cjk`**: Scans for CJK characters outside the language-policy allowlist; this is advisory and not part of the hard CI gate [[Makefile:85-87]]().
- **`make check-datetime`**: Scans for code that bypasses `component/utils/datetime` (e.g. `datetime.now()`, `time.time()`) [[Makefile:91-93]]().
- **`make check-openapi`**: Verifies that `docs/openapi.json` matches the current FastAPI app state by re-rendering the schema in memory and diffing it [[Makefile:104-106]]().

**Sources:** [[Makefile:1-149]]()

---

## Specialized Validation Scripts

EverOS employs custom Python scripts in the `scripts/` directory to enforce domain-specific rules that generic linters cannot catch.

### File Size Gate (`check_file_sizes.py`)
Blocks oversized files from entering the repository. It targets the change under review by diffing against the merge base, which requires `fetch-depth: 0` in CI [[.github/workflows/ci.yml:25-28]](), [[scripts/check_file_sizes.py:1-6]]().
- **Ceiling**: 640 KB, matching the pre-commit hook [[scripts/check_file_sizes.py:35]]().
- **Exemptions**: `tests/fixtures/search_seed/` is exempt as it contains machine-generated search corpora [[scripts/check_file_sizes.py:41-46]]().
- **Logic**: It inspects committed changes, staged edits, and untracked files [[scripts/check_file_sizes.py:123-154]]().

### Datetime Discipline (`check_datetime_discipline.py`)
Enforces the "two-zone discipline" at the source level. It scans for forbidden patterns like `datetime.now()` or `time.time()`, forcing developers to use `everos.component.utils.datetime` helpers to ensure consistent timezone handling [[Makefile:91-93]]().

### Documentation and Asset Hygiene
- **`check_docs.py`**: Validates Markdown links and ensures repository integrity. It checks for missing relative links and ensures `README.md` use-case tables have valid primary links and banners [[scripts/check_docs.py:29-90]]().
- **`check_github_contributor_docs.py`**: Blocks legacy/internal branch-model residue (e.g., "master", "dev") in public contributor guidance files like `CONTRIBUTING.md` or `CLAUDE.md` to ensure they target the GitHub `main` workflow [[Makefile:77-79]]().
- **`check_repo_assets.py`**: Blocks binary assets (images, videos) from being committed directly to Git; these belong in external hosting or release artifacts [[Makefile:60-62]]().
- **`check_deprecated_names.py`**: Blocks the use of legacy product names in repository text, ensuring public text uses "EverOS" or "EverMind Cloud" [[Makefile:74-76]]().

### Commit and PR Validation
- **`check_commit_messages.py`**: Validates commit subjects against Conventional Commits for a given range [[Makefile:54-55]]().
- **`check_pr_title.py`**: Validates that the Pull Request title itself follows the Conventional Commits format [[Makefile:57-58]]().

**Sources:** [[scripts/check_file_sizes.py:1-187]](), [[scripts/check_docs.py:1-122]](), [[Makefile:60-93]](), [[scripts/check_commit_messages.py:1-50]](), [[scripts/check_pr_title.py:1-50]]()

---

## Pre-commit Hooks

EverOS uses `pre-commit` to catch errors before they are committed. The configuration is defined in `.pre-commit-config.yaml`.

- **Ruff**: Auto-fixes and formats Python code [[.pre-commit-config.yaml:5-10]]().
- **Standard Hooks**: Trims whitespace, fixes end-of-files, and checks YAML/TOML syntax [[.pre-commit-config.yaml:12-18]]().
- **Large Files**: Blocks files larger than 640 KB (mirrored by `check_file_sizes.py`) [[.pre-commit-config.yaml:19-22]]().
- **Merge Conflict / Private Keys**: Detects unresolved merge conflicts and accidental private key commits [[.pre-commit-config.yaml:23-25]]().
- **Gitlint**: Enforces Conventional Commits at the `commit-msg` stage [[.pre-commit-config.yaml:27-32]]().

**Sources:** [[.pre-commit-config.yaml:1-32]](), [[tests/unit/test_scripts/test_check_file_sizes.py:5-8]]()

---

## Release Workflow and PyPI Trusted Publishing

EverOS uses **PyPI Trusted Publishing** (OIDC) for secure, token-less releases. Pushing a version tag triggers the `release.yml` workflow [[.claude/skills/release/SKILL.md:8-12]]().

### Release Steps
1. **Bump Version**: Update `version` in `pyproject.toml` [[.claude/skills/release/SKILL.md:27]]().
2. **Update CHANGELOG.md**: Move entries to a new version heading; this text becomes the GitHub Release body [[.claude/skills/release/SKILL.md:29-31]]().
3. **Commit & PR**: Merge the version bump to `main` via a reviewed PR [[.claude/skills/release/SKILL.md:32-33]]().
4. **Tag & Push**: Create a tag `vX.Y.Z` and push to GitHub [[.claude/skills/release/SKILL.md:34]]().
5. **Approval**: The workflow pauses on the `release` environment for manual approval by a required reviewer [[.github/workflows/release.yml:26]](), [[.claude/skills/release/SKILL.md:35-36]]().
6. **Publishing**: The workflow builds the package, smoke-tests the wheel import, and uploads to PyPI via OIDC [[.github/workflows/release.yml:53-57]]().
7. **GitHub Release**: A draft release is created from the CHANGELOG section. A human must write the lead summary and click **Publish** [[.github/workflows/release.yml:65-148]](), [[.claude/skills/release/SKILL.md:38-39]]().

**Sources:** [[.github/workflows/release.yml:1-201]](), [[.claude/skills/release/SKILL.md:1-120]]()

---

## Netlify Relay Deploy

EverOS includes a rate-limited demo API proxy located in `deploy/netlify_relay/`. This relay uses **Upstash Redis** to manage quotas and rate limits for public demo environments.

- **Purpose**: Provides a secure proxy for the EverOS API to prevent key leakage and manage traffic in demo scenarios.
- **Implementation**: Uses Netlify Functions (`relay.mjs`) to intercept requests and check quotas against Redis using the `@upstash/redis` client.
- **Testing**: Includes a dedicated test suite in `deploy/netlify_relay/tests/relay.test.mjs` using `c8` for coverage.

**Sources:** `deploy/netlify_relay/README.md`, `deploy/netlify_relay/netlify/functions/relay.mjs`, `deploy/netlify_relay/package.json`

---

## GitHub Sync Guide

EverOS maintains a public mirror on GitHub synchronized from an internal source. The sync process follows strict rules to preserve GitHub-specific community files.

### Core Principle
GitHub-only contributor and automation files must be preserved when refreshing from an internal source archive [[CLAUDE.md:57-62]]().

### File Management Rules
- **Preserve**: `CLAUDE.md`, `.claude/skills/*`, `CONTRIBUTING.md`, and `.github/*` workflows/templates [[CLAUDE.md:60-62]]().
- **Sync Guard**: Developers must consult `docs/github-sync.md` before overwriting these files to avoid losing GitHub-specific configurations [[CLAUDE.md:62]]().

**Sources:** [[CLAUDE.md:57-63]](), `docs/github-sync.md`

---

## DevOps and Code Entity Mapping

These diagrams associate the CI/CD workflow entities and validation logic with the specific code components and scripts they orchestrate.

### Pipeline Orchestration
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        "CI_Gate"
        "Commit_Hygiene"
        "API_Contract"
        "Timezone_Safety"
        "PyPI_Publishing"
    end

    subgraph "Code_Entity_Space"
        CI_YML[".github/workflows/ci.yml"]
        RELEASE_YML[".github/workflows/release.yml"]
        PRE_COMMIT[".pre-commit-config.yaml"]
        
        DT_DISC["scripts/check_datetime_discipline.py"]
        PR_TITLE["scripts/check_pr_title.py"]
        FILE_SIZE["scripts/check_file_sizes.py"]
        OA_DRIFT["scripts/dump_openapi.py"]
    end

    "CI_Gate" --> CI_YML
    "CI_Gate" --> FILE_SIZE
    
    "Commit_Hygiene" --> PR_TITLE
    "Commit_Hygiene" --> PRE_COMMIT
    
    "PyPI_Publishing" --> RELEASE_YML
    
    "Timezone_Safety" --> DT_DISC
    "API_Contract" --> OA_DRIFT

    CI_YML -->|Invokes| FILE_SIZE
    CI_YML -->|Invokes| DT_DISC
    CI_YML -->|Invokes| OA_DRIFT
    PRE_COMMIT -->|Runs| FILE_SIZE
```
**Sources:** [[.github/workflows/ci.yml:1-198]](), [[.github/workflows/release.yml:1-201]](), [[.pre-commit-config.yaml:1-32]](), [[scripts/check_file_sizes.py:1-205]](), [[scripts/check_pr_title.py:1-50]]()

### Documentation and Repository Hygiene Mapping
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        "Doc_Integrity"
        "Language_Policy"
        "Branch_Model_Hygiene"
        "Media_Hygiene"
    end

    subgraph "Code_Entity_Space"
        CHK_DOCS["scripts/check_docs.py"]
        CHK_CJK["scripts/check_cjk.py"]
        CHK_GHDOCS["scripts/check_github_contributor_docs.py"]
        CHK_ASSETS["scripts/check_repo_assets.py"]
        DOCS_YML[".github/workflows/docs.yml"]
    end

    "Doc_Integrity" --> CHK_DOCS
    "Doc_Integrity" --> DOCS_YML
    "Language_Policy" --> CHK_CJK
    "Branch_Model_Hygiene" --> CHK_GHDOCS
    "Media_Hygiene" --> CHK_ASSETS
    
    DOCS_YML -->|Invokes| CHK_DOCS
```
**Sources:** [[.github/workflows/docs.yml:1-28]](), `scripts/check_docs.py`, `scripts/check_cjk.py`, `scripts/check_github_contributor_docs.py`, `scripts/check_repo_assets.py`

---

## Repository Governance

### Branch Protection and Dependabot
- **Branch Strategy**: `main` is the default and protected branch. No direct pushes are allowed; changes land through reviewed PRs with all checks green [[CLAUDE.md:48-52]](), [[CONTRIBUTING.md:118-129]]().
- **Commit Messages**: Enforced Conventional Commits (`type(scope): subject`) using `gitlint` and Action gates [[CONTRIBUTING.md:131-137]]().
- **Dependabot**: Configured to check for GitHub Actions and Python dependency updates weekly, grouping them for easier review.

### Testing Standards
- **Organization**: Unit tests mirror the package structure in `tests/unit/` [[CONTRIBUTING.md:141-142]]().
- **Execution**: `make ci` provides a full local verification gate including linting and all test tiers [[Makefile:143]]().
- **Coverage**: The `make cov` target enforces a minimum coverage threshold of 80% using `pytest-cov` [[Makefile:139-141]]().

**Sources:** [[CLAUDE.md:48-56]](), [[CONTRIBUTING.md:118-150]](), `Makefile`

---

# Page: Security Policy and Agent Skills

# Security Policy and Agent Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/commit/SKILL.md](.claude/skills/commit/SKILL.md)
- [.claude/skills/new-branch/SKILL.md](.claude/skills/new-branch/SKILL.md)
- [.claude/skills/pr/SKILL.md](.claude/skills/pr/SKILL.md)
- [.claude/skills/release/SKILL.md](.claude/skills/release/SKILL.md)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CLAUDE.md](CLAUDE.md)
- [SECURITY.md](SECURITY.md)

</details>



This page details the security posture of EverOS, including its vulnerability reporting process and hardening measures. It also describes the agent workflows defined in the `.claude/skills` and `.claude/rules` directories, which are used by AI contributors for tasks such as committing code, creating branches, managing pull requests, and handling releases.

## Security Policy

EverOS maintains a security policy to ensure the integrity and confidentiality of its operations. This policy covers supported versions, vulnerability reporting, published advisories, and the project's scope and threat model.

### Supported Versions

Security fixes are exclusively applied to the latest release line. Older minor versions do not receive backports. Users are advised to upgrade to the current release line for security updates [SECURITY.md:4-12]().

| Version           | Supported |
|-------------------|-----------|
| `1.2.x` (current) | ✅        |
| `1.1.x` and older | ❌        |

Sources:
- [SECURITY.md:4-12]()

### Reporting a Vulnerability

Vulnerabilities should not be reported through public GitHub issues, discussions, or pull requests. Instead, reports should be emailed to `evermind@shanda.com` [SECURITY.md:14-18](). The report should include:
- A description of the vulnerability and its potential impact.
- Steps to reproduce, or a proof-of-concept.
- The affected version or commit.
- Any suggested mitigation [SECURITY.md:20-23]().

The EverOS team acknowledges reports within 5 business days, provides progress updates, and aims to release a fix or mitigation before public disclosure. Reporters are credited in advisories and release notes unless anonymity is preferred [SECURITY.md:25-28]().

Sources:
- [SECURITY.md:14-28]()

### Published Advisories

Confirmed security issues are published as GitHub Security Advisories, which include affected version ranges and the release that provides the fix. These advisories can be found at <https://github.com/EverMind-AI/EverOS/security/advisories> [SECURITY.md:31-35]().

Sources:
- [SECURITY.md:31-35]()

### Scope & Threat Model

EverOS is designed as a **local-first service** for single users or small teams, utilizing Markdown, SQLite, and LanceDB on the local filesystem [SECURITY.md:40-41](). Key considerations for its threat model include:

-   **HTTP API Exposure**: Exposing the HTTP API (`everos server`) to an untrusted network is outside the supported threat model. The server binds to `127.0.0.1` by default (configurable via `EVEROS_API__HOST`). Binding to `0.0.0.0` or any routable interface requires placing a gateway or authentication layer in front, and `everos server start` will log a warning in such cases [SECURITY.md:45-51]().
-   **Untrusted Input**: Documents ingested by EverOS are considered untrusted input. Filenames, metadata, and content from external sources are parsed, indexed, and written to disk. An instance ingesting third-party documents processes untrusted data even if the API is only reachable from loopback [SECURITY.md:52-56]().
-   **Secrets Management**: Secrets like LLM and embedding API keys are stored in the local `.env` file. This file should be protected like any other credential. EverOS only transmits these secrets to the configured providers [SECURITY.md:57-59]().
-   **Data Storage**: Memory content is stored as plaintext `.md` files. OS-level file permissions or disk encryption should be applied if the data is sensitive [SECURITY.md:60]().

Sources:
- [SECURITY.md:40-60]()

## Hardening Posture

EverOS implements several hardening measures to mitigate common security risks:

-   **Path Traversal Defenses**: The system includes path traversal hardening mechanisms, such as `path_safety` and `sanitize_dirname`, to prevent malicious file system access [5.1. Markdown Storage: Writers, Readers, and File Layout](). This is particularly relevant for Markdown storage, where file paths are constructed based on memory types and entry IDs.
-   **Upload Caps and File-Size Gates**: For knowledge base documents, there are limits on upload sizes (`max_upload_bytes`) and filename validation to prevent abuse [10.1. Knowledge Document Management]().

Sources:
- [5.1. Markdown Storage: Writers, Readers, and File Layout]()
- [10.1. Knowledge Document Management]()

## Agent Skills and Workflows

EverOS leverages AI contributors, specifically via Claude, to automate various development workflows. These workflows are defined in the `.claude/skills` and `.claude/rules` directories. The `.claude/skills` directory contains definitions for slash commands that automate common development tasks, while `.claude/rules` defines coding standards and architectural guidelines.

### Agent Workflow Overview

The agent workflows are structured as markdown files with YAML frontmatter, describing the skill's name, description, and detailed steps.

#### Agent Workflow Diagram

```mermaid
graph TD
    subgraph "Natural Language Space"
        A[/"User/Agent Intent (e.g., 'Release new version')"\]
    end

    subgraph "Code Entity Space"
        direction LR
        B("User/Agent Triggers Skill") --> C{".claude/skills/<skill_name>/SKILL.md"}
        C -- "Reads Skill Definition" --> D[".github/workflows/<workflow_name>.yml"]
        C -- "Reads Rules" --> E[".claude/rules/<rule_name>.md"]
        D -- "Executes CI/CD Actions" --> F[GitHub Actions]
        F -- "Interacts with Git" --> G[Git Repository]
        F -- "Interacts with PyPI" --> H[PyPI]
        F -- "Updates GitHub Releases" --> I[GitHub Releases]
        C -- "Guides Local Git Operations" --> J[Local Git CLI]
    end

    A --> B
```

Sources:
- [.claude/skills/release/SKILL.md]()
- [.claude/skills/commit/SKILL.md]()
- [.claude/skills/new-branch/SKILL.md]()
- [.claude/skills/pr/SKILL.md]()
- [.github/workflows/release.yml]()
- [CLAUDE.md:40-41]()

### Commit Workflow (`.claude/skills/commit/SKILL.md`)

The `/commit` skill guides the creation of well-formed commits following the Conventional Commits standard [CLAUDE.md:42](). This standard is enforced by `gitlint` via a `commit-msg` hook [commit/SKILL.md:9]().

#### Commit Steps:
1.  Review changes using `git status` and `git diff` [commit/SKILL.md:11]().
2.  Review recent commit history for style [commit/SKILL.md:12]().
3.  Group changes into a single focused commit, staging selectively if necessary [commit/SKILL.md:13-16]().
4.  Write the commit message in Conventional Commits format:
    ```
    <type>[(scope)][!]: <imperative summary, ≤72 chars>

    <optional body: what & why, wrapped at 72>

    <optional footer: BREAKING CHANGE: …, Refs: #123>
    ```
    [commit/SKILL.md:18-26]()
5.  Never use `--no-verify`. Fix pre-commit hook failures before re-committing [commit/SKILL.md:28]().
6.  Avoid committing secrets, generated artifacts, or work-in-progress directly to the `main` branch [commit/SKILL.md:29-30]().

#### Commit Types:
| Type       | Use for                               |
|------------|---------------------------------------|
| `feat`     | new feature                           |
| `fix`      | bug fix                               |
| `refactor` | behavior-preserving restructure       |
| `test`     | add / update tests                    |
| `docs`     | documentation                         |
| `style`    | formatting only                       |
| `perf`     | performance                           |
| `chore`    | config / build / tooling              |
| `build`    | build system or dependencies          |
| `ci`       | CI configuration                      |
| `revert`   | revert a previous commit              |

[commit/SKILL.md:33-47]()

Sources:
- [.claude/skills/commit/SKILL.md]()
- [CLAUDE.md:42]()

### New Branch Workflow (`.claude/skills/new-branch/SKILL.md`)

The `/new-branch` skill guides the creation of new branches from `main` following a specific naming convention [CLAUDE.md:43]().

#### Branch Model:
-   `main`: default and protected branch [new-branch/SKILL.md:13]()
-   `feat/*`: feature work [new-branch/SKILL.md:14]()
-   `fix/*`: bug fixes [new-branch/SKILL.md:15]()
-   `docs/*`: documentation-only changes [new-branch/SKILL.md:16]()
-   `ci/*`: CI, build, and developer-experience changes [new-branch/SKILL.md:17]()
-   `chore/*`: repository maintenance [new-branch/SKILL.md:18]()
-   `refactor/*`: behavior-preserving code structure changes [new-branch/SKILL.md:19]()

#### Steps:
1.  Determine the change type (`feat`, `fix`, `docs`, `ci`, `chore`, or `refactor`) [new-branch/SKILL.md:22]().
2.  Update `main` first: `git checkout main` and `git pull --ff-only` [new-branch/SKILL.md:23-26]().
3.  Create the branch with a kebab-case slug: `git checkout -b <type>/<short-slug>` [new-branch/SKILL.md:27-28]().
4.  Keep the branch scoped to one purpose and open a pull request back to `main` [new-branch/SKILL.md:29-30]().

Sources:
- [.claude/skills/new-branch/SKILL.md]()
- [CLAUDE.md:43]()

### Pull Request Workflow (`.claude/skills/pr/SKILL.md`)

The `/pr` skill facilitates opening a GitHub Pull Request using the `gh` CLI and the repository's PR template [CLAUDE.md:43]().

#### Steps:
1.  Confirm the branch and target: base branch is `main`, head branch is a scoped branch (e.g., `feat/*`, `fix/*`) [pr/SKILL.md:12-15]().
2.  Ensure local checks pass first by running `make ci` [pr/SKILL.md:16-19]().
3.  Push the branch: `git push -u origin HEAD` [pr/SKILL.md:20-22]().
4.  Create the PR using `gh pr create --base main --fill-first`, then edit the body to complete sections like Summary, Area, Verification, Checklist, and Notes for Reviewers [pr/SKILL.md:23-37]().

Sources:
- [.claude/skills/pr/SKILL.md]()
- [CLAUDE.md:43]()

### Release Workflow (`.claude/skills/release/SKILL.md`)

The `/release` skill automates cutting a versioned release and publishing EverOS to PyPI. This process is triggered by pushing a `vX.Y.Z` tag, which initiates the `release.yml` GitHub Actions workflow [release/SKILL.md:6-10]().

#### Release Process Diagram

```mermaid
graph TD
    A[/"AI Contributor Initiates Release (e.g., '/release')"\] --> B(Update pyproject.toml version)
    B --> C(Update CHANGELOG.md)
    C --> D(Commit: "chore(release): vX.Y.Z")
    D --> E(Open PR, Merge to main)
    E --> F(Tag main: "git tag -a vX.Y.Z")
    F --> G(Push Tag: "git push origin vX.Y.Z")
    G --> H{GitHub Workflow: release.yml Triggered}
    H -- "Checks tag vs pyproject.toml" --> I{Verify Tag Matches Version}
    I -- "Mismatch" --> J(Fail Release)
    I -- "Match" --> K(Build + Smoke-test Package)
    K --> L{Environment: release (Manual Approval)}
    L -- "Approved" --> M(Publish to PyPI via OIDC)
    M --> N(Draft GitHub Release Page)
    N --> O[Human Publishes GitHub Release]
    O --> P[PyPI Project Page]
    O --> Q[GitHub Releases Page]

    J -- "Error" --> G
```

Sources:
- [.claude/skills/release/SKILL.md]()
- [.github/workflows/release.yml]()

#### Preconditions:
-   On `main`, up to date, with green CI [release/SKILL.md:20]().
-   Decide the version based on SemVer (patch for fixes, minor for back-compatible features, major for breaking changes) [release/SKILL.md:21-22]().

#### Steps:
1.  **Bump the version**: Update `pyproject.toml`'s `[project] version` to `X.Y.Z` [release/SKILL.md:27]().
2.  **Update `CHANGELOG.md`**: Move `Unreleased` entries under a new `## [X.Y.Z] - <date>` heading and write the release page's prose [release/SKILL.md:29-31]().
3.  **Commit**: `git commit -m "chore(release): vX.Y.Z"` [release/SKILL.md:32]().
4.  **Open a PR**: Merge to `main` after green CI [release/SKILL.md:33]().
5.  **Tag `main` + push**: `git tag -a vX.Y.Z -m "vX.Y.Z" && git push origin vX.Y.Z` [release/SKILL.md:34]().
6.  **Approve**: A reviewer approves the `release.yml` run in GitHub Actions [release/SKILL.md:35-37]().
7.  **Verify**: Check `https://pypi.org/project/everos/X.Y.Z/` [release/SKILL.md:38]().
8.  **Publish the page**: Publish the drafted GitHub Release [release/SKILL.md:39-40]().

The tag must match the `pyproject.toml` version, and a stable tag requires a matching `CHANGELOG.md` section; otherwise, the workflow will fail [release/SKILL.md:42-44]().

#### Release Page Generation:
The entire release page content is written in `CHANGELOG.md` during the release PR. The CI workflow processes this markdown to generate the GitHub Release page [release/SKILL.md:47-79]().

#### Pre-releases:
PEP 440 pre-release tags (e.g., `vX.Y.ZrcN`, `vX.Y.ZaN`, `vX.Y.ZbN`) are also published to PyPI. Their release page is drafted as a pre-release and does not become `/releases/latest` [release/SKILL.md:100-107]().

#### One-time Setup (Project Owner):
1.  **PyPI trusted publisher**: Configure PyPI for `everos` to use GitHub trusted publishing with `owner=EverMind-AI`, `repo=EverOS`, `workflow=release.yml`, and `environment=release` [release/SKILL.md:111-114]().
2.  **GitHub environment**: Create a `release` environment in GitHub repository settings with required reviewers for manual approval [release/SKILL.md:115-116]().

No PyPI API token is stored; the workflow mints a short-lived OIDC token at publish time [release/SKILL.md:118-119]().

Sources:
- [.claude/skills/release/SKILL.md]()
- [.github/workflows/release.yml]()

### Agent Rules (`.claude/rules`)

The `.claude/rules` directory contains coding rules that are auto-loaded and enforced. These rules cover architecture, code style, and language policy. Some rules are path-scoped and load only when Claude Code opens a matching file [CLAUDE.md:40-41]().

Sources:
- [CLAUDE.md:40-41]()

---

# Page: Knowledge Base

# Knowledge Base

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/rules/module-docstring.md](.claude/rules/module-docstring.md)
- [QUICKSTART.md](QUICKSTART.md)
- [docs/how-memory-works.md](docs/how-memory-works.md)
- [docs/knowledge.md](docs/knowledge.md)
- [docs/reflection.md](docs/reflection.md)

</details>



The Knowledge Base subsystem, introduced in **EverOS 1.1.0**, transforms unstructured files (PDF, HTML, DOCX, Markdown) into a structured, searchable topic library [docs/knowledge.md:1-6](). Unlike the ephemeral nature of conversation buffers, the Knowledge Base provides a durable repository for reference material, organized into a strict three-tier hierarchy and indexed via a hybrid search pipeline [docs/knowledge.md:29-37]().

## Overview

The subsystem is exposed via the `/api/v2/knowledge/*` endpoint group (with `/api/v1` retained as a legacy alias) [QUICKSTART.md:147-148](). It leverages the `everalgo-knowledge` algorithm package for LLM-based topic extraction and the `everalgo-parser` extra for multimodal document ingestion [docs/knowledge.md:4-6]().

### Three-Tier Hierarchy
Knowledge is organized into three levels of granularity, mapping Natural Language concepts to Code Entities [docs/knowledge.md:29-37]():

1.  **L0: Category** — High-level taxonomy buckets (e.g., "Technology", "Finance") defined in the `.taxonomy.md` file [docs/knowledge.md:34-34]().
2.  **L1: Document** — The unit of upload; one file corresponds to one document directory containing an `index.md` [docs/knowledge.md:35-35]().
3.  **L2: Topic** — LLM-extracted sections of a document, represented as individual `.md` files with their own content and summaries [docs/knowledge.md:36-36]().

### System Entity Mapping
The following diagram bridges the conceptual knowledge hierarchy with the underlying code identifiers and storage artifacts.

**Knowledge Entity to Code Space Mapping**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_Cat["Category (e.g. Science)"]
        NL_Doc["Document (e.g. Research Paper)"]
        NL_Top["Topic (e.g. Methodology)"]
    end

    subgraph "Code_Entity_Space"
        CE_Tax[".taxonomy.md"]
        CE_Doc["POST /api/v2/knowledge/documents"]
        CE_Top["GET /api/v2/knowledge/topics/{id}"]
        
        NL_Cat -.-> CE_Tax
        NL_Doc -.-> CE_Doc
        NL_Top -.-> CE_Top
    end

    subgraph "Persistence_Layer"
        P_Dir["~/.everos/<app>/<project>/knowledge/<Category>/"]
        P_Idx["<Document_ID>/index.md (L1 Metadata)"]
        P_File["<Document_ID>/<Topic_N>.md (L2 Content)"]
        P_Lance["lancedb/<app>_<project>_knowledge_topic.lance"]

        CE_Tax --> P_Dir
        CE_Doc --> P_Idx
        CE_Top --> P_File
        CE_Top --> P_Lance
    end
```
Sources: [docs/knowledge.md:29-37](), [docs/knowledge.md:48-71](), [docs/how-memory-works.md:72-82](), [docs/knowledge.md:40-46](), [docs/knowledge.md:55-57]()

---

## Document Management

EverOS supports a full CRUD lifecycle for knowledge documents. When a document is uploaded via `POST /api/v2/knowledge/documents` [docs/knowledge.md:15-20](), the system performs the following:
*   **Validation**: Filenames are validated for NUL bytes and length (>255 bytes fail fast with 400); uploads are limited by `max_upload_bytes` (default 50 MiB) [docs/knowledge.md:225-230]().
*   **Path Hardening**: The system uses a shared `sanitize_dirname` helper to prevent path-traversal attacks (CWE-22) and handles NFC normalization for decomposed characters [docs/how-memory-works.md:97-101]().
*   **Parsing**: Uses the `everalgo-parser` multimodal layer to convert binaries (PDF, DOCX, HTML) to text [docs/multimodal.md:31-48](). Note that HTML is cleaned for LLM extraction via `clean_html_for_llm`.
*   **Extraction**: Invokes the extraction pipeline to generate a document summary and segment the content into a tree of topics [docs/knowledge.md:4-6]().
*   **Preservation**: Stores the original file in an `_original/` subdirectory within the document's path [docs/knowledge.md:63-64]().

For details on the extraction pipeline and lifecycle operations, see [Knowledge Document Management](#10.1).

---

## Storage and Retrieval

The Knowledge Base follows the EverOS "Markdown as Source of Truth" philosophy. While Markdown files store the content, SQLite and LanceDB provide the performance layer for management and search [docs/knowledge.md:76-86]().

### Hybrid Search Pipeline
The search engine utilizes a sophisticated pipeline to ensure high-precision retrieval:
1.  **Recall**: Dual-column BM25 and Vector ANN search on the `knowledge_topic` table via the `KnowledgeTopicRecaller` [docs/knowledge.md:83-83]().
2.  **Fusion**: Reciprocal Rank Fusion (RRF) combines results [docs/knowledge.md:25-27]().
3.  **Boost**: Category-based scoring adjustments to prioritize relevant taxonomy buckets.
4.  **Rerank**: Cross-encoder reranking of top candidates via the configured `RerankProvider` [docs/knowledge.md:25-27]().

**Search Execution Flow**
```mermaid
graph LR
    Req["POST /api/v2/knowledge/search"] --> KS["knowledge.search_knowledge()"]
    KS --> KTR["KnowledgeTopicRecaller"]
    
    subgraph "Recall_Phase"
        BM25["LanceDB FTS (BM25)"]
        Vec["LanceDB Vector ANN"]
        KTR --> BM25
        KTR --> Vec
    end
    
    BM25 --> RRF["Reciprocal Rank Fusion"]
    Vec --> RRF
    
    RRF --> Boost["Category Boost Logic"]
    Boost --> Rerank["RerankProvider"]
    Rerank --> Resp["Final Ranked Topics"]
```
Sources: [docs/knowledge.md:23-27](), [docs/knowledge.md:73-86](), [docs/knowledge.md:23-27](), [docs/knowledge.md:23-27]()

### Degradation Guidance
The system adheres to a tiered capability model. If embedding or reranking providers are unavailable, the system reports `available=False` rather than aborting. Search requests requiring missing capabilities will return a `422 CAPABILITY_UNAVAILABLE` error with guidance on using `method=keyword` [QUICKSTART.md:126-135]().

For details on the directory structure and search implementation, see [Knowledge Storage Layout and Search](#10.2).

---

## Configuration

Knowledge Base behavior is tuned via the `[knowledge]` section in `everos.toml` or environment variables.

| Setting | Default | Description |
| :--- | :--- | :--- |
| `max_upload_bytes` | 50 MiB | Maximum allowed size for document uploads. |
| `search.recall_n` | 200 | Size of the initial candidate pool from LanceDB. |
| `search.rerank_n` | 50 | Number of candidates passed to the reranker. |
| `search.top_k_cap` | 100 | Maximum results returned to the user. |

Sources: [docs/knowledge.md:198-200]()

---

# Page: Knowledge Document Management

# Knowledge Document Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/rules/module-docstring.md](.claude/rules/module-docstring.md)
- [QUICKSTART.md](QUICKSTART.md)
- [docs/api.md](docs/api.md)
- [docs/cascade_runbook.md](docs/cascade_runbook.md)
- [docs/how-memory-works.md](docs/how-memory-works.md)
- [docs/knowledge.md](docs/knowledge.md)
- [docs/reflection.md](docs/reflection.md)
- [use-cases/claude-code-plugin/skills/memory-tools.md](use-cases/claude-code-plugin/skills/memory-tools.md)

</details>



The Knowledge Document Management system in EverOS provides a full-lifecycle pipeline for transforming unstructured files into a structured, searchable topic library. It implements a three-tier hierarchy—**Category (L0)**, **Document (L1)**, and **Topic (L2)**—while maintaining Markdown as the source of truth [docs/knowledge.md:29-37]().

## Document Ingestion Pipeline

When a file (PDF, HTML, DOCX, etc.) is uploaded via `POST /api/v2/knowledge/documents`, it undergoes a multi-stage transformation. The system uses an LLM-based extraction pipeline to partition the document into logical topics, generating a summary for the document and individual content blocks for each topic [docs/knowledge.md:3-6]().

### Data Flow: Upload to Index
1.  **Validation**: Filenames are validated against NUL bytes and length (>255 bytes) to prevent OS errors; failures return `400 Bad Request` [docs/api.md:1000-1000](). File size is checked against `max_upload_bytes` (default 50 MiB) [docs/api.md:1001-1001]().
2.  **Parsing**: The `everalgo-parser` (using the `[multimodal]` extra) extracts raw text [docs/multimodal.md:66-75](). HTML uploads are explicitly excluded from the UTF-8 plaintext fast-path and must go through `clean_html_for_llm` to ensure high-quality extraction [docs/api.md:1002-1002](). Office formats require LibreOffice (`soffice`) for conversion to PDF before LLM parsing [docs/multimodal.md:78-86]().
3.  **Extraction**: The `KnowledgeExtractor` identifies a topic tree, generating metadata and summaries [docs/knowledge.md:3-6]().
4.  **Persistence**: The `KnowledgeWriter` [src/everos/infra/persistence/markdown/writers/knowledge_writer.py:46-47]() writes the `index.md` and individual topic `.md` files to the filesystem. It uses `sanitize_dirname` to prevent CWE-22 path-traversal attacks, a helper shared with `AgentSkillFrontmatter.skill_dir_name` [src/everos/infra/persistence/markdown/writers/knowledge_writer.py:21-26]().
5.  **Indexing**: The **Cascade Daemon** detects the new Markdown files, updates the SQLite `knowledge` and `knowledge_topic` tables, and rebuilds the LanceDB vector/BM25 index [docs/how-memory-works.md:128-133]().

### Pipeline Architecture
"Document Ingestion and Entity Mapping"
```mermaid
graph TD
    subgraph "Entrypoints (HTTP API)"
        POST["POST /api/v2/knowledge/documents"]:::http_api
    end

    subgraph "Service Layer"
        Create["create_document()"]:::service
        Extract["_extract_memories()"]:::service
    end

    subgraph "Component Layer"
        Parser["ParserComponent (everalgo-parser)"]:::component
        LLM["KnowledgeExtractor (LLM)"]:::component
    end

    subgraph "Infra Layer (Persistence)"
        KW["KnowledgeWriter.write()"]:::infra
        SDN["sanitize_dirname()"]:::infra
        MR["MemoryRoot.knowledge_dir()"]:::infra
        SQLite["SQLite (knowledge tables)"]:::infra
        LDB["LanceDB (knowledge_topic table)"]:::infra
    end

    subgraph "Cascade Daemon"
        Watcher["Watcher (watchdog)"]:::system
        Handler["knowledge_topic handler"]:::system
    end

    POST -- "multipart/form-data" --> Create
    Create -- "calls" --> Parser
    Create -- "calls" --> Extract
    Extract -- "uses" --> LLM
    Create -- "writes markdown" --> KW
    KW -- "uses" --> SDN
    KW -- "resolves path" --> MR
    KW -- "updates state" --> SQLite
    MR -- "watches" --> Watcher
    Watcher -- "triggers" --> Handler
    Handler -- "indexes" --> LDB

    classDef http_api fill:#add8e6,stroke:#333,stroke-width:2px;
    classDef service fill:#90ee90,stroke:#333,stroke-width:2px;
    classDef component fill:#ffb6c1,stroke:#333,stroke-width:2px;
    classDef infra fill:#dda0dd,stroke:#333,stroke-width:2px;
    classDef system fill:#ffdead,stroke:#333,stroke-width:2px;
```
Sources: [src/everos/infra/persistence/markdown/writers/knowledge_writer.py:9-26](), [docs/knowledge.md:15-27](), [docs/how-memory-works.md:108-133](), [docs/multimodal.md:31-48](), [src/everos/entrypoints/api/routes/knowledge.py:8-17]()

## CRUD Operations and Metadata

EverOS supports full CRUD operations via the knowledge service layer. Canonical routes use the `/api/v2` prefix [docs/knowledge.md:16-16]().

| Operation | Endpoint | Description |
| :--- | :--- | :--- |
| **Create** | `POST /knowledge/documents` | Uploads file, extracts topics, and stores original in `_original/`. Returns `doc_id` [docs/knowledge.md:16-20](). |
| **List** | `GET /knowledge/documents` | Paginated list with filtering by `category_id` [docs/knowledge.md:44-44](). |
| **Get Detail**| `GET /knowledge/documents/{id}` | Returns metadata, summary, and extracted topics [docs/knowledge.md:45-45](). |
| **Update** | `PATCH /knowledge/documents/{id}`| Updates metadata. Changing `category_id` triggers a physical directory move [docs/knowledge.md:151-152](). |
| **Replace** | `PUT /knowledge/documents/{id}` | Atomic replacement: clears old directory, re-extracts from new file [docs/knowledge.md:149-149](). |
| **Delete** | `DELETE /knowledge/documents/{id}` | Removes Markdown files and original file [docs/knowledge.md:150-150]().

Sources: [docs/knowledge.md:41-47](), [docs/knowledge.md:147-152](), [src/everos/entrypoints/api/routes/knowledge.py:8-17]()

## Category Management and Taxonomy

The system uses a 20-category default taxonomy defined in `.taxonomy.md` [docs/knowledge.md:155-157]().

### Default Taxonomy
The default categories include `Technology`, `Science`, `Medical`, `Finance`, `Legal`, `Business`, `Engineering`, `Arts`, `Sports`, `Travel`, `Food`, `Environment`, `Politics`, `History`, `Psychology`, `Agriculture`, `RealEstate`, `Media`, and `Others` [docs/knowledge.md:158-179]().

### Physical Organization
Categories are physical directories on disk. Moving a document to a new category via `PATCH` triggers a physical directory move, ensuring the filesystem remains the source of truth for the hierarchy [docs/knowledge.md:151-152](). Directory names are normalized using NFC to handle decomposed characters and prevent path traversal [docs/api.md:1003-1003]().

"Physical vs Logical Storage Mapping"
```mermaid
graph LR
    subgraph "Logical Space (API/Service)"
        Doc[("Document (doc_id)")]:::logical
        Cat[("Category (category_id)")]:::logical
        Top[("Topic (node_id)")]:::logical
    end

    subgraph "Code Entity Space (Persistence)"
        MR["MemoryRoot.knowledge_dir()"]:::code
        Tax[".taxonomy.md (YAML kind: knowledge_taxonomy)"]:::code
        KW["KnowledgeWriter.write()"]:::code
        SDN["sanitize_dirname()"]:::code
        Orig["_original/ (Preserved Binary)"]:::code
    end

    Cat -- "defined in" --> Tax
    Doc -- "stored under" --> MR
    Doc -- "sanitized by" --> SDN
    Doc -- "written by" --> KW
    Doc -- "binary in" --> Orig

    classDef logical fill:#e0ffff,stroke:#333,stroke-width:2px;
    classDef code fill:#ffe4e1,stroke:#333,stroke-width:2px;
```
Sources: [docs/knowledge.md:55-71](), [src/everos/infra/persistence/markdown/writers/knowledge_writer.py:121-128](), [docs/how-memory-works.md:96-100](), [docs/api.md:1003-1003]()

## Storage Layout and Source of Truth

Knowledge follows the "Markdown as Source of Truth" philosophy. Even if indexes are deleted, the knowledge base can be reconstructed from the `.md` tree [docs/knowledge.md:85-86]().

### File Structure Example
A document in the `Technology` category is stored as:
- `knowledge/Technology/Report_d_a1b2c3/index.md` (Metadata & Summary) [docs/knowledge.md:58-59]()
- `knowledge/Technology/Report_d_a1b2c3/1_Topic_Name.md` (Topic Content) [docs/knowledge.md:60-60]()
- `knowledge/Technology/Report_d_a1b2c3/_original/report.pdf` (Original File) [docs/knowledge.md:63-64]()

The `KnowledgeWriter` uses a static `write` method that replaces the entire document directory (delete-then-recreate) to ensure no stale topic files linger after a re-extraction [src/everos/infra/persistence/markdown/writers/knowledge_writer.py:9-17]().

### SQLite State
The system maintains structured state in SQLite to support efficient pagination and metadata queries:
- `knowledge` table: Stores document-level metadata [docs/knowledge.md:82-82]().
- `knowledge_topic` table: Stores individual topic nodes and their hierarchy [docs/knowledge.md:82-82]().

Sources: [docs/knowledge.md:73-86](), [src/everos/infra/persistence/markdown/writers/knowledge_writer.py:77-83]()

## Operational Constraints

- **Capability Tiers**: Knowledge operations are subject to tiered availability. Knowledge writes and search require embedding and reranking capabilities (Tier 3). The HTTP layer enforces this upfront, returning `422` if capabilities are missing, to prevent documents from being uploaded but unsearchable [src/everos/entrypoints/api/routes/knowledge.py:101-115](). Read, list, delete, and metadata-patch routes remain accessible even if capabilities are downgraded [src/everos/entrypoints/api/routes/knowledge.py:93-100]().
- **Validation**: Filename NUL bytes or >255 bytes fail fast with `400 Bad Request` [docs/api.md:1000-1000]().
- **HTML Parsing**: HTML uploads are routed through `clean_html_for_llm` rather than the plaintext path [docs/api.md:1002-1002]().
- **Hot Reload**: `.taxonomy.md` is re-parsed on every upload and category list request, allowing for dynamic taxonomy updates without restarts [docs/knowledge.md:198-200]().
- **Path Hardening**: `sanitize_dirname` handles NFC normalization (v1.2.3) and strips dangerous characters to prevent path traversal (CWE-22). It is now a single shared helper used by both `KnowledgeWriter` and agent-skill extraction [docs/api.md:1003-1003](), [src/everos/infra/persistence/markdown/writers/knowledge_writer.py:21-26]().

Sources: [docs/knowledge.md:198-200](), [src/everos/infra/persistence/markdown/writers/knowledge_writer.py:21-26](), [docs/api.md:1000-1003](), [src/everos/entrypoints/api/routes/knowledge.py:68-115]()

---

# Page: Knowledge Storage Layout and Search

# Knowledge Storage Layout and Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/rules/module-docstring.md](.claude/rules/module-docstring.md)
- [QUICKSTART.md](QUICKSTART.md)
- [docs/how-memory-works.md](docs/how-memory-works.md)
- [docs/knowledge.md](docs/knowledge.md)
- [docs/reflection.md](docs/reflection.md)
- [src/everos/config/default.toml](src/everos/config/default.toml)
- [src/everos/config/settings.py](src/everos/config/settings.py)
- [src/everos/core/persistence/lancedb/repository.py](src/everos/core/persistence/lancedb/repository.py)
- [tests/unit/test_core/test_persistence/test_lancedb/test_repository.py](tests/unit/test_core/test_persistence/test_lancedb/test_repository.py)

</details>



The Knowledge Base subsystem (introduced in v1.1.0) manages unstructured documents by transforming them into a structured, searchable topic library. It utilizes a three-tier hierarchy to organize information and a hybrid search pipeline to ensure high-precision retrieval.

## 1. Physical Storage Layout

EverOS adheres to the "Markdown as Source of Truth" philosophy [docs/how-memory-works.md:30-31](). While SQLite and LanceDB provide indexing and state management, the physical directory structure on disk contains the complete document content, metadata, and the original source files [docs/knowledge.md:79-81]().

### 1.1 Three-Tier Directory Structure
Knowledge is partitioned by `<app_id>/<project_id>` within the `memory_root` [docs/how-memory-works.md:47-51](). The directory structure follows a strict hierarchy under the `knowledge/` directory [docs/how-memory-works.md:70-71]():

*   **L0: Category**: Directories named after the taxonomy (e.g., `Technology/`, `Finance/`). Category names are passed through `sanitize_dirname` to prevent CWE-22 path-traversal and handle NFC normalization.
*   **L1: Document**: A self-contained directory for each uploaded file, named using the pattern `{Title}_{doc_id}`.
    *   `index.md`: Contains document-level metadata (YAML frontmatter) and an LLM-generated summary [docs/knowledge.md:90-105]().
    *   `_original/`: Stores the binary source file (PDF, DOCX, etc.) exactly as uploaded [docs/knowledge.md:63-64]().
*   **L2: Topic**: Individual `.md` files for each extracted section (e.g., `1_topic_slug.md`), containing the full text and parent/child relationship metadata [docs/knowledge.md:109-133]().

### 1.2 Knowledge Entity to Filesystem Mapping
This diagram illustrates the relationship between the physical filesystem and the domain entities.

**Knowledge Entity to Filesystem Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Domain Entities)"
        L0["Category (Taxonomy)"]
        L1["KnowledgeDocument"]
        L2["KnowledgeTopic"]
    end

    subgraph "Code Entity Space (Infrastructure)"
        Root["MemoryRoot (everos.core.persistence.memory_root)"]
        Taxo[".taxonomy.md"]
        DocDir["Document Directory (L1)"]
        IndexMD["index.md (KnowledgeDocumentFrontmatter)"]
        TopicMD["{index}_{name}.md (KnowledgeTopicFrontmatter)"]
        KW["KnowledgeWriter (everos.infra.persistence.markdown.writers.knowledge_writer)"]
        Sanitize["sanitize_dirname (everos.core.persistence.markdown.sanitize_dirname)"]
    end

    L0 -- "Sanitized by" --> Sanitize
    Sanitize -- "Creates" --> L0Dir["Category Dir"]
    L1 -- "Owns" --> DocDir
    DocDir -- "Metadata" --> IndexMD
    L2 -- "Content & Metadata" --> TopicMD
    Root -- "Resolves Paths" --> DocDir
    KW -- "Writes to" --> DocDir
```
Sources: [docs/how-memory-works.md:47-71](), [docs/knowledge.md:54-71](), [docs/knowledge.md:90-133]()

---

## 2. Persistence and Cascade

The Knowledge Base uses the `KnowledgeWriter` and the cascade daemon to maintain consistency across the three-piece storage stack.

### 2.1 Storage Roles
| Store | What it holds | Role |
| :--- | :--- | :--- |
| **Markdown** | Document metadata, summaries, topic content, original files | **Source of Truth**; human-readable and editable [docs/knowledge.md:79-81]() |
| **SQLite** | Document rows, topic rows (with content), change queue | Structured queries, paginated lists, count aggregation [docs/knowledge.md:82-83]() |
| **Derived index** | Topic vectors, BM25 tokens, scalar fields | Search index (fully rebuildable from Markdown) [docs/knowledge.md:84-85]() |

### 2.2 The Cascade Handler
When a document is added or modified, the `KnowledgeWriter` updates the filesystem. The `Watcher` or `Scanner` detects these changes and inserts tasks into the `md_change_state` table [docs/how-memory-works.md:129-130]().

The `CascadeWorker` consumes these rows under strict deadlines enforced by `LanceRepoBase` to prevent wedging the pipeline:
*   **Row Writes**: 15s deadline for add/upsert/delete operations [src/everos/core/persistence/lancedb/repository.py:37-52]().
*   **Pruning**: 60s deadline for `optimize(cleanup_older_than=...)` calls [src/everos/core/persistence/lancedb/repository.py:59-69]().
*   **Compaction**: 60s deadline for lock-free compaction beats [src/everos/core/persistence/lancedb/repository.py:71-76]().

Sources: [docs/knowledge.md:79-85](), [docs/how-memory-works.md:129-130](), [src/everos/core/persistence/lancedb/repository.py:31-136]()

---

## 3. Search Pipeline

Knowledge search employs a hybrid pipeline that combines lexical, semantic, and structural signals.

### 3.1 Hybrid Search Components
The pipeline, orchestrated by the `KnowledgeTopicRecaller`, follows these steps:
1.  **Recall**: Parallel execution of BM25 (keyword) and Vector (semantic) search against LanceDB.
2.  **Category Boost**: Hits within a specified `category_id` receive a score multiplier to prioritize domain-relevant content.
3.  **Reciprocal Rank Fusion (RRF)**: Merges keyword and vector results into a single ranked list, balancing lexical exact matches with semantic similarity. The `rrf_k` parameter in `[decider]` settings controls the smoothing factor [src/everos/config/default.toml:102]().
4.  **Rerank**: Top candidates are sent to a cross-encoder `RerankProvider` for final precision scoring.

### 3.2 Search Data Flow
This diagram maps the search request through the system components, showing the transition from service layer to infrastructure.

**Search Pipeline Flow**
```mermaid
sequenceDiagram
    participant C as API Client
    participant S as SearchManager (everos.service.search)
    participant R as KnowledgeTopicRecaller (everos.search.recall.knowledge_topic)
    participant L as LanceRepoBase (everos.core.persistence.lancedb.repository)
    participant T as AsyncTable (LanceDB)
    participant RR as RerankProvider (everos.component.rerank)

    C->>S: POST /api/v2/knowledge/search (query, category_id)
    S->>R: recall(query, filters)
    par Vector Search
        R->>L: vector_search(query_vector)
        L->>T: search().vector().limit().to_list()
    and BM25 Search
        R->>L: fts_search(query_text)
        L->>T: search().text().limit().to_list()
    end
    T-->>L: Search Result Rows
    L-->>R: List[KnowledgeTopic]
    R->>R: Apply Category Boost & RRF (rrf_k)
    R->>RR: rerank(candidates)
    RR-->>R: Final Scores
    R-->>S: Ranked Hits
    S-->>C: SearchResponse (data.hits)
```
Sources: [src/everos/core/persistence/lancedb/repository.py:1-9](), [src/everos/config/default.toml:102]()

### 3.3 LanceDB Schema: `knowledge_topic`
The `knowledge_topic` table is optimized for hybrid search using `LanceRepoBase` primitives [src/everos/core/persistence/lancedb/repository.py:1-9]():
*   **vector**: `Vector(dim) | None`. As of v1.2.1 (Schema v2), vectors are nullable to support Tier-1 operation without embedding providers [tests/unit/test_core/test_persistence/test_lancedb/test_repository.py:56-56]().
*   **BM25_FIELDS**: Columns declared for LanceDB FTS indexing (e.g., `tokens`) [tests/unit/test_core/test_persistence/test_lancedb/test_repository.py:63-63]().
*   **Pagination**: Supported via `find_where_paginated`, allowing efficient browsing of large knowledge bases [tests/unit/test_core/test_persistence/test_lancedb/test_repository.py:194-207]().
*   **Read Deadlines**: Every read operation is subject to a 60s deadline to prevent the cascade drain loop from parking indefinitely [src/everos/core/persistence/lancedb/repository.py:131-136]().

Sources: [src/everos/core/persistence/lancedb/repository.py:31-136](), [tests/unit/test_core/test_persistence/test_lancedb/test_repository.py:41-78]()

---

## 4. Search Degradation and Reliability

The system is designed to handle failures in external AI providers gracefully via a tiered capability model.

### 4.1 Degradation Guidance
If the embedding or rerank providers are unavailable:
*   **Tier 1 (Keyword Only)**: If no embedding provider is configured, the system falls back to BM25 search. Vectors in LanceDB will be `null` [tests/unit/test_core/test_persistence/test_lancedb/test_repository.py:56-56](). The `QUICKSTART.md` explicitly notes that keyword search is used when only the LLM is configured [QUICKSTART.md:197-200]().
*   **Rerank Failure**: If the rerank provider is unavailable, the system returns the RRF-ranked results directly.
*   **Lock Management**: To prevent event loop conflicts during testing or maintenance, `LanceRepoBase` manages a per-table write-lock pool [tests/unit/test_core/test_persistence/test_lancedb/test_repository.py:103-111]().

### 4.2 Maintenance and Hygiene
*   **Index Rebuild**: Genuine slow operations like dropping and recreating indexes are granted a 300s budget [src/everos/core/persistence/lancedb/repository.py:54-57]().
*   **Husk Sweep**: The system periodically removes empty index directories ("husks") older than 7 days, matching LanceDB's internal `delete_unverified` policy [src/everos/core/persistence/lancedb/repository.py:78-116](). This sweep costs one inode plus one 4KB block per husk [src/everos/core/persistence/lancedb/repository.py:98-99](). The sweep itself has a 60s timeout [src/everos/core/persistence/lancedb/repository.py:118-129]().
*   **Write-Lock Pool**: `LanceRepoBase` uses an `asyncio.Lock` per table name to ensure that concurrent writers do not corrupt the LanceDB manifest [src/everos/core/persistence/lancedb/repository.py:31-36](). The `_reset_write_locks` fixture in unit tests ensures that locks are properly reset between tests [tests/unit/test_core/test_persistence/test_lancedb/test_repository.py:103-111]().
*   **Memory Root Lock**: A process-wide exclusive lock on the memory-root is acquired using `fcntl.flock` to prevent multiple processes from corrupting the shared state. This lock polls with `LOCK_NB` to avoid blocking indefinitely and has a default timeout of 1800 seconds.

Sources: [src/everos/core/persistence/lancedb/repository.py:31-130](), [tests/unit/test_core/test_persistence/test_lancedb/test_repository.py:103-111](), [QUICKSTART.md:197-200]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/rules/module-docstring.md](.claude/rules/module-docstring.md)
- [CHANGELOG.md](CHANGELOG.md)
- [QUICKSTART.md](QUICKSTART.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/how-memory-works.md](docs/how-memory-works.md)
- [docs/knowledge.md](docs/knowledge.md)
- [docs/reflection.md](docs/reflection.md)
- [docs/use-cases.md](docs/use-cases.md)
- [src/everos/config/default.toml](src/everos/config/default.toml)
- [src/everos/config/settings.py](src/everos/config/settings.py)

</details>



This page provides technical definitions and code-level references for the core concepts, data entities, and domain-specific terminology used in EverOS.

## Core Data Entities

The following entities form the backbone of the memory representation in EverOS, leveraging a three-piece storage stack: Markdown as the source of truth, SQLite for operational state, and LanceDB for the search index [README.md:60-63]().

### MemCell
The **MemCell** (Memory Cell) is the fundamental unit of storage for raw ingested data. It represents a "segment" of a conversation or stream that has been bounded by logical topic shifts or hard limits.
*   **Implementation:** Managed in the SQLite buffer via `MemCellRepository`.
*   **Data Flow:** Raw messages are accumulated in the `unprocessed_buffer` table until a boundary is detected. Once a boundary is hit, a `MemCell` is persisted to SQLite as a ledger entry before extraction [docs/how-memory-works.md:110-116]().

### Episode (Episodic Memory)
A narrative summary of a `MemCell`. It transforms raw logs into a human-readable and LLM-friendly story format, capturing the "what happened" of a specific interaction segment.
*   **Storage Strategy:** Daily-log append. Entries are stored in `episodes/episode-<YYYY-MM-DD>.md` [docs/how-memory-works.md:59-60]().
*   **Retrieval:** Handled by `EpisodeRecaller` using LanceDB for vector and BM25 search.

### AtomicFact
Discrete, high-precision factual units extracted from memory segments. These represent the most granular queryable knowledge units.
*   **Storage Strategy:** Daily-log append (hidden). Stored in `.atomic_facts/atomic_fact-<YYYY-MM-DD>.md` [docs/how-memory-works.md:61-62]().
*   **Data Structure:** Contains the fact string, a category, and a list of source episode IDs.

### AgentCase
A specialized memory type for agents that captures a complete "problem-solving trajectory." It includes the task intent, the approach taken, and the quality of the result.
*   **Extraction:** Analyzes the agent's reasoning chain and tool usage. Stored in `.cases/` [docs/how-memory-works.md:67-68]().

### AgentSkill
A distilled, reusable "capability" or "pattern" extracted from multiple `AgentCase` instances. Skills represent procedural memory and evolve over time.
*   **Storage Strategy:** Stored in `skills/skill_<name>/SKILL.md` [docs/how-memory-works.md:69-70]().

### Profile (User Profile)
A long-term representation of a user containing explicit facts and implicit behavioral patterns.
*   **Implementation:** Managed by `ProfileWriter` which performs an atomic overwrite of the profile markdown file `user.md` [docs/how-memory-works.md:58]().

### Foresight
Anticipatory memory units that capture predicted user needs or future tasks based on current context. Stored in `.foresights/foresight-<YYYY-MM-DD>.md` [docs/how-memory-works.md:64-65]().

### Knowledge Document & Topic
The components of the Knowledge Base subsystem. A **Knowledge Document** is an uploaded file (PDF/HTML/DOCX). A **Knowledge Topic** is an LLM-extracted section of that document.
*   **Hierarchy:** Three-tier structure: L0 Category, L1 Document, L2 Topic [docs/knowledge.md:30-37]().
*   **Storage:** Stored in the `knowledge/` directory of the memory root [docs/knowledge.md:55]().

Sources: [README.md:60-63](), [docs/how-memory-works.md:58-70](), [docs/how-memory-works.md:110-116](), [docs/knowledge.md:30-37](), [docs/knowledge.md:55]()

---

## Architectural Concepts

### Cascade Daemon
The subsystem responsible for keeping the derived search index (LanceDB or Milvus) in sync with the Markdown source of truth [README.md:58]().
*   **Quiesce:** `POST /api/v2/cascade/quiesce` drains the Markdown-to-index queue and stops the cascade subsystem until restart [CHANGELOG.md:37-40]().
*   **Startup Switches:** Can disable all cascade work or only the filesystem watcher for managed read-only workloads [CHANGELOG.md:40-41]().

### OME (Offline Memory Engine)
A background task scheduler isolated from the main request-response path. It handles long-running memory evolution tasks like reflection and clustering.
*   **Bounded Attempts:** One strategy attempt now has a 1,800-second default wall-clock timeout [CHANGELOG.md:43-44]().
*   **Hot-Reload:** `ome.toml` configuration changes hot-reload without requiring a server restart [docs/reflection.md:40]().

### Reflection
An OME strategy (`reflect_episodes`) for offline memory self-improvement. It implements a pipeline to consolidate fragmented episodes [docs/reflection.md:115-116]().
*   **Pipeline:** Select → Merge → Re-extract → Deprecate [docs/reflection.md:115-116]().
*   **Frequency:** Runs automatically every Monday at 02:00 by default, configurable via `cron` in `ome.toml` [docs/reflection.md:31-37]().

### Memory Root
The single directory holding all persisted memory for an EverOS instance. Data is partitioned by `<app_id>/<project_id>` [docs/how-memory-works.md:47-48]().
*   **Resolution:** The `resolve_root()` function determines the memory root path, prioritizing explicit arguments, then the `EVEROS_ROOT` environment variable, and finally `~/.everos` [src/everos/config/settings.py:43-60]().

### Tiered Capability Model
A graceful degradation model based on available providers.
*   **Tier 1 (LLM only):** Supports keyword search [QUICKSTART.md:11-12]().
*   **Tier 2 (LLM + Embedding):** Adds vector and hybrid search [QUICKSTART.md:11-12]().
*   **Tier 3 (LLM + Embedding + Rerank):** Adds agentic search [QUICKSTART.md:11-12]().

### Observability & Tracing
Native OpenTelemetry tracing support for monitoring memory operations.
*   **TracingLifespanProvider:** Initializes the OTel tracer provider and recall-score sink at startup.
*   **ObservabilitySettings:** Configuration block `[observability]` in `everos.toml`.

Sources: [README.md:58](), [CHANGELOG.md:37-44](), [docs/reflection.md:31-40](), [docs/reflection.md:115-116](), [docs/how-memory-works.md:47-48](), [src/everos/config/settings.py:43-60](), [QUICKSTART.md:11-12]()

---

## DeepSeek Harness (DSH) Plugin Terms

The EverOS DSH plugin integrates persistent memory into Cordis-based agent environments.

*   **defer_extraction:** An optimization that delays memory extraction until the session ends or a threshold is reached, reducing LLM overhead during active chat.
*   **fail-open:** A design principle where memory retrieval/capture errors do not crash the agent's main execution loop.
*   **Cordis profile:** The YAML configuration file defining agent identity and memory settings for the DSH plugin.
*   **DSH session:** A logical grouping of messages mapped to an EverOS `session_id`.
*   **recall injection:** The process of inserting retrieved memories into the agent's system prompt or context window.
*   **capture policy:** Rules defining which messages or trajectories are eligible for extraction into permanent memory.

Sources: [docs/use-cases.md:47-54]()

---

## Derived Index Backends

EverOS supports pluggable backends for its derived vector/BM25 index. Markdown remains the source of truth, so switching backends is a rebuild, not a migration [CHANGELOG.md:75-77]().

### LanceDB
The default embedded derived-index backend [src/everos/config/default.toml:55]().
*   **Read Consistency:** Configurable via `read_consistency_seconds` in `[lancedb]` settings [src/everos/config/default.toml:45-52]().
*   **Cosine Distance:** Vector search now uses cosine distance everywhere, including LanceDB [CHANGELOG.md:121-125]().

### Milvus
An optional remote derived-index backend [CHANGELOG.md:89]().
*   **Installation:** Requires `pip install everos[milvus]` [CHANGELOG.md:90]().
*   **Configuration:** Configured via the `[milvus]` section in `everos.toml`, specifying `uri`, `token`, `db_name`, `consistency_level`, and `collection_prefix` [CHANGELOG.md:95-103]().
*   **Remote Only:** Embedded Milvus Lite is not supported [CHANGELOG.md:109-112]().
*   **Startup Verification:** Verifies the physical collection field by field at startup to ensure schema agreement [CHANGELOG.md:116-120]().

Sources: [CHANGELOG.md:75-125](), [src/everos/config/default.toml:45-55]()

---

## Search Methods

EverOS provides several search methods, with availability depending on the configured tiered capabilities.

### keyword
A basic search method that uses BM25 full-text search on the derived index. Available in Tier 1 [QUICKSTART.md:197]().

### vector
Performs Approximate Nearest Neighbor (ANN) search using vector embeddings. Requires an `[embedding]` provider (Tier 2) [QUICKSTART.md:197]().

### hybrid
Combines BM25 keyword search and vector ANN search, typically using Reciprocal Rank Fusion (RRF) for result merging. Requires an `[embedding]` provider (Tier 2) [QUICKSTART.md:197]().

### agentic
An advanced search method that leverages a rerank model to improve relevance of hybrid search results. Requires an `[rerank]` provider (Tier 3) [QUICKSTART.md:197]().

### llm_multiround
An LLM-guided multi-round retrieval method for user memory [CHANGELOG.md:22-23]().
*   **Decider:** Uses a separately configurable LLM (`[decider]` section) to iteratively select core evidence and generate follow-up queries [CHANGELOG.md:28-29]().
*   **Loop Tuning:** Configurable parameters include `max_rounds`, `seed_topk`, `subq_topk`, `max_subqueries`, `rrf_k`, `no_new_core_patience`, `per_subquery_guarantee`, `retries`, `retry_backoff_seconds`, `core_overflow`, `full_text`, and `fallback_core` [src/everos/config/default.toml:98-110]().
*   **Degradation:** If the decider model is unavailable or fails, the retrieval loop falls back to a fixed top-ranked core [src/everos/config/default.toml:89-90]().

Sources: [CHANGELOG.md:22-29](), [src/everos/config/default.toml:98-110](), [src/everos/config/default.toml:89-90](), [QUICKSTART.md:197]()

---

## Technical Architecture Diagrams

### Memory Pipeline and Maintenance Hardening
This diagram bridges the Natural Language Space to Code Entities, highlighting the maintenance hardening.

Title: Memory Pipeline and Maintenance Hardening
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        M1["User Message"]
        MM["Multimodal Asset"]
    end

    subgraph "Entrypoint_Layer"
        API["POST /api/v2/memory/add"]
        OME_TRIGGER["POST /api/v2/ome/trigger"]
        CASCADE_QUIESCE["POST /api/v2/cascade/quiesce"]
    end

    subgraph "Service_Layer"
        MEM_SERVICE["MemorizeService"]
        MEMORY_SPAN["memory_span (Tracing)"]
        OME_ENGINE["OME Engine (engine_sem)"]
    end

    subgraph "Persistence_Layer"
        UNPROCESSED_BUFFER["UnprocessedBuffer (SQLite)"]
        MARKDOWN_WRITER["MarkdownWriter (sanitize_dirname)"]
        LANCEDB_STORE["LanceDB (VectorStoreBusyError)"]
        MILVUS_STORE["Milvus (Remote)"]
    end

    subgraph "Maintenance_Loops"
        OPTIMIZE_BEAT["Optimize Beat (Lock-free)"]
        PRUNE_BEAT["Prune Beat (Write-locked)"]
        HUSK_SWEEP["Husk Sweep (Dir Cleanup)"]
    end

    M1 & MM --> API
    API -- "Ingest" --> MEM_SERVICE
    MEM_SERVICE -- "Trace" --> MEMORY_SPAN
    MEMORY_SPAN -- "Write .md" --> MARKDOWN_WRITER
    MARKDOWN_WRITER -- "CascadeWorker" --> LANCEDB_STORE
    MARKDOWN_WRITER -- "CascadeWorker" --> MILVUS_STORE
    OME_TRIGGER -- "Dispatch" --> OME_ENGINE
    OME_ENGINE -- "Supervised Loop" --> LANCEDB_STORE
    OME_ENGINE -- "Supervised Loop" --> MILVUS_STORE
    LANCEDB_STORE --- OPTIMIZE_BEAT & PRUNE_BEAT & HUSK_SWEEP
    MILVUS_STORE --- OPTIMIZE_BEAT & PRUNE_BEAT
    CASCADE_QUIESCE -- "Stop Cascade" --> LANCEDB_STORE
    CASCADE_QUIESCE -- "Stop Cascade" --> MILVUS_STORE
```
Sources: [CHANGELOG.md:37-41](), [CHANGELOG.md:89-120]()

### Search Methods and Recall Scoring
This diagram shows how search methods map to capability tiers and how scores are reported.

Title: Search Methods and Recall Scoring
```mermaid
graph LR
    subgraph "Search_Methods"
        KEYWORD_SEARCH["SearchMethod.KEYWORD (Tier 1)"]
        VECTOR_SEARCH["SearchMethod.VECTOR (Tier 2)"]
        HYBRID_SEARCH["SearchMethod.HYBRID (Tier 2)"]
        AGENTIC_SEARCH["SearchMethod.AGENTIC (Tier 3)"]
        LLM_MULTIROUND["SearchMethod.LLM_MULTIROUND (Tier 3)"]
    end

    subgraph "Recall_Logic"
        SEARCH_MANAGER["SearchManager"]
        DECIDER_LLM["Decider LLM ([decider])"]
        RECALL_SCORE_SINK["RecallScoreSink (Async Queue)"]
    end

    subgraph "Metrics_Sink"
        RAW_SCORE["recall_top_score_raw (Uncalibrated)"]
        CALIBRATED_SCORE["recall_top_score (Calibrated)"]
        RECALL_HIT["recall_hit (Boolean)"]
    end

    KEYWORD_SEARCH & VECTOR_SEARCH & HYBRID_SEARCH & AGENTIC_SEARCH --> SEARCH_MANAGER
    LLM_MULTIROUND -- "Sub-queries" --> DECIDER_LLM
    DECIDER_LLM -- "Refined Candidates" --> SEARCH_MANAGER
    SEARCH_MANAGER -- "emit_recall_scores" --> RECALL_SCORE_SINK
    RECALL_SCORE_SINK -- "BM25/Cosine" --> RAW_SCORE
    RECALL_SCORE_SINK -- "LR/Cross-Encoder" --> CALIBRATED_SCORE
    RECALL_SCORE_SINK -- "Threshold Check" --> RECALL_HIT
```
Sources: [CHANGELOG.md:22-29](), [src/everos/config/default.toml:75-110]()

---

## Abbreviations and Domain Terms

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **VectorStoreBusyError** | Raised when a LanceDB write-lock acquisition exceeds the deadline. | |
| **sanitize_dirname** | Shared helper to prevent path traversal (CWE-22) by stripping separators and normalization. | |
| **engine_sem** | The OME concurrency semaphore, released during strategy backoff sleeps to prevent starvation. | |
| **not_dispatched** | OME status indicating all strategy gates (e.g. `force: true`) rejected the trigger. | [CHANGELOG.md:39-45]() |
| **runs** | Field in `POST /api/v2/ome/trigger` response indicating dead-lettered strategy runs. | [CHANGELOG.md:42-45]() |
| **husk sweep** | Periodic cleanup of empty `_indices/<uuid>/` directories in LanceDB. | |
| **write-lock pool** | Mechanism to manage concurrent write access to LanceDB tables. | |
| **MAX_SKILLS_IN_PROMPT** | The limit for strong-consistency candidate sets in agent skill extraction. | |
| **SkillClusterUpdated** | Event signaling that an agent skill cluster has been updated, triggering re-indexing. | |
| **recall_top_score_raw** | Relevance score for uncalibrated methods (KEYWORD/VECTOR). | |
| **recall_top_score** | Calibrated [0, 1] score for HYBRID and AGENTIC methods. | |
| **recall_hit** | Boolean metric indicating if a search returned a relevant result above a threshold. | |
| **memory_span** | Decorator for tracing memory operations with OpenTelemetry. | |
| **capture_content** | Function to capture LLM prompt/response content for tracing. | |
| **traceparent** | HTTP header for propagating OpenTelemetry trace context. | |
| **CAPABILITY_UNAVAILABLE** | HTTP 503 error returned when a requested feature lacks a configured provider (e.g., LibreOffice for office docs). | |
| **SIGTERM budget exhaustion** | When a background loop exceeds its allowed number of failures and is terminated. | |
| **optimize/prune/rebuild beats** | Scheduled maintenance tasks for LanceDB/Milvus index. | |
| **LanceDB schema v2** | Updated LanceDB schema supporting nullable vectors for Tier 1 compatibility. | |
| **nullable vector** | A feature in LanceDB schema v2 allowing entries without an embedding vector. | |
| **cascade backfill** | CLI command to re-index existing Markdown files into the derived index. | |
| **CWE-22** | Common Weakness Enumeration for Path Traversal. Addressed by `sanitize_dirname`. | |
| **decider** | The LLM used in `llm_multiround` search to select core evidence and generate sub-queries. | [CHANGELOG.md:28-29]() |
| **milvus** | An optional remote derived-index backend. | [CHANGELOG.md:89]() |
| **quiesce** | The act of draining the cascade queue and stopping the cascade subsystem. | [CHANGELOG.md:37-40]() |

Sources: [CHANGELOG.md:28-45](), [CHANGELOG.md:89](), [CHANGELOG.md:37-40]()