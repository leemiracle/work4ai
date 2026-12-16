# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [MemoryCore/README.md](MemoryCore/README.md)

</details>



TencentDB Agent Memory is a high-performance, multi-layered memory system designed to transform how AI agents handle long-term experience and short-term task execution. By moving away from "flat" vector storage and embracing a **Semantic Pyramid** and **Symbolic Context Offloading**, the system enables agents to retain workflows, user personas, and task states with significantly reduced token overhead and increased reasoning accuracy.

The system is architected as a four-service stack—**MemoryCore**, **MemoryProxy**, **MemoryPanel**, and **MemoryKnowledge**—that can be deployed as a unified "Memory Hub" or integrated into existing agent frameworks like OpenClaw and Hermes [CHANGELOG.md:7-9](), [CHANGELOG.md:158-160]().

### Key Value Proposition
*   **Layered Long-Term Memory**: Distills fragmented dialogues into a hierarchy of atomic facts (L1), scene blocks (L2), and user personas (L3) [CHANGELOG.md:202-205]().
*   **Asset Management**: Beyond simple chat history, the system manages **Skills** (SOPs), **Wiki** (linked documentation), and **CodeGraph** (repository symbol maps) as first-class assets [CHANGELOG.md:205-210]().
*   **Symbolic Short-Term Memory**: Replaces heavy tool execution logs with lightweight Mermaid task graphs, reducing token usage while maintaining full traceability.
*   **Multi-Tenancy & Isolation**: A strict `Team / Agent / Task` model ensures data is isolated and visible only to authorized users and agents [CHANGELOG.md:216-218](), [MemoryCore/README.md:18]().

---

## The Four-Service Architecture

The system consists of four primary components that interact to provide a complete memory solution:

| Service | Role | Key Functionality |
| :--- | :--- | :--- |
| **MemoryCore** | **Kernel** | Manages the L0–L3 pipeline, Skill extraction, and the memory data plane [MemoryCore/README.md:3-9](). |
| **MemoryProxy** | **Gateway** | Intercepts Anthropic/OpenAI requests to inject memory/skills and capture L0 dialogue [CHANGELOG.md:224-233](). |
| **MemoryPanel** | **Management** | Web UI for managing Teams, Agents, Tasks, and reviewing memory assets [CHANGELOG.md:212-222](). |
| **MemoryKnowledge** | **Indexing** | Handles heavy-duty Wiki parsing and CodeGraph construction [MemoryCore/README.md:11](). |

---

## Core Concepts

### 1. The Semantic Pyramid (L0–L3)
The system organizes memory into four distinct layers to solve the "flat vector search" problem, where agents often lose macro-level context.

| Layer | Name | Description | Storage Format |
| :--- | :--- | :--- | :--- |
| **L0** | **Conversation** | Raw intercepted dialogue turns [MemoryCore/README.md:5](). | JSONL Shards |
| **L1** | **Atom** | Extracted atomic facts and structured memories [MemoryCore/README.md:5](). | SQLite / TCVDB |
| **L2** | **Scenario** | Memories organized into logical "Scene Blocks" [MemoryCore/README.md:5](). | Markdown Files |
| **L3** | **Persona** | A synthesized profile of user habits and SOPs [MemoryCore/README.md:5](). | `persona.md` |

### 2. Knowledge Assets
The system manages four types of assets that can be "loaded" into an agent's context:
*   **Chat Memory**: The L0–L3 pyramid described above [CHANGELOG.md:202-205]().
*   **Skill**: Reusable Standard Operating Procedures (SOPs) extracted from successful tasks [CHANGELOG.md:205-206]().
*   **Wiki**: Structured documentation pages and link graphs [CHANGELOG.md:207-208]().
*   **CodeGraph**: Symbolic call graphs and impact analysis for codebases [CHANGELOG.md:209-210]().

---

## System Architecture Diagrams

The following diagrams illustrate the relationship between the natural language concepts and the code entities that implement them.

### Architecture Bridge: Proxy to Kernel
This diagram shows how `MemoryProxy` intercepts requests and interacts with the `MemoryCore` kernel through adapters and the injection pipeline.

```mermaid
graph TD
    subgraph "Request Space (MemoryProxy)"
        Client["Client"] -->|Anthropic/OpenAI Protocol| ProxyServer["ProxyServer"]
        ProxyServer --> AgentAdapter["AgentAdapter"]
    end

    subgraph "Logic Space (MemoryCore Kernel)"
        InjectionPipeline["InjectionPipeline"] -->|"/v3/meta/auth/verify"| MetadataService["MetadataService"]
        InjectionPipeline -->|Match Skills| SkillCore["SkillCore"]
        AgentAdapter --> InjectionPipeline
    end

    subgraph "Storage Space"
        MetadataService --> SQLite_TCVDB_Redis["SQLite/TCVDB/Redis"]
        SkillCore --> LocalFiles_COS["LocalFiles/COS"]
    end
```
**Sources:** [CHANGELOG.md:224-233](), [MemoryCore/README.md:24-38](), [CONTRIBUTING.md:18-32]()

### Data Transformation: Conversation to Asset
This diagram bridges the gap between raw natural language dialogue and the structured code entities managed by the memory pipeline.

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserChat["User Chat"] --> L0_TurnCapture["L0 Turn Capture"]
        SuccessSOP["Successful SOP"] --> SkillExtraction["Skill Extraction"]
    end

    subgraph "Code Entity Space (MemoryCore)"
        L0_TurnCapture --> L1_AtomicMemory["L1 Atomic Memory"]
        SkillExtraction --> SOPRecord["SOP Record"]
    end

    subgraph "Synthesis Space"
        L1_AtomicMemory --> L2_SceneBlock["L2 Scene Block"]
        L2_SceneBlock --> L3_Persona["L3 Persona"]
    end

    SOPRecord -.->|"Injected via InjectionPipeline"| UserChat
```
**Sources:** [CHANGELOG.md:202-210](), [MemoryCore/README.md:5-7](), [MemoryCore/README.md:19]()

---

## Navigation

### [Getting Started](#1.1)
Step-by-step guide for deploying the full stack via Docker using `start-all.sh`. Covers prerequisites (Node.js >= 22.16, Docker) and first-run health checks [MemoryCore/README.md:56-81](), [CHANGELOG.md:245-255]().

### [Architecture Overview](#1.2)
Explains the four-service architecture, the memory pyramid (L0–L3), and the Team/Agent/Task isolation model. Introduces key terminology used throughout the wiki [CHANGELOG.md:212-238]().

### [MemoryCore: Memory Pipeline](#2)
Overview of the MemoryCore service and the data lifecycle from raw L0 capture to L3 persona synthesis [MemoryCore/README.md:1-20]().

### [MemoryProxy: LLM Request Proxy](#6)
Documents the injection pipeline, session management via `AskUserQuestion`, and how the proxy routes requests to upstream LLMs [CHANGELOG.md:224-233]().

### [MemoryKnowledge: Wiki and CodeGraph Service](#7)
Details on the Wiki engine and CodeGraph indexing service for structured knowledge management [MemoryCore/README.md:11]().

### [MemoryPanel: Management UI](#8)
Overview of the web-based management console for controlling teams, agents, and memory assets [CHANGELOG.md:212-222]().

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)
- [INSTALL_CN.md](INSTALL_CN.md)

</details>



The **TencentDB Agent Memory** system provides a comprehensive memory and knowledge framework for AI agents. It captures, structures, and profiles conversational knowledge across a four-layer memory pyramid (L0–L3). This guide covers the deployment of the full three-service stack via Docker and the installation of specific agent plugins.

## Prerequisites

Before installation, ensure the host environment meets the following requirements:

| Component | Minimum Version | Requirement Reason |
| :--- | :--- | :--- |
| **Node.js** | `>= 22.16.0` | Required for the Node-based services and native TypeScript type stripping. |
| **Docker** | Latest | Required for the containerized full-stack deployment [INSTALL.md:7-9](). |
| **Git** | Latest | To clone the deployment scripts and repository [INSTALL.md:22-22](). |

Sources: [INSTALL.md:7-9](), [INSTALL.md:22-22]()

---

## Full Stack Deployment (Docker)

The recommended way to get started is the **Full three-in-one stack**, which deploys `memory-core`, `memory-hub`, and `proxy` simultaneously. This allows coding agents like **Claude Code** to consume team memory and skills immediately. [INSTALL.md:7-9]()

### 1. Fetch and Configure
Clone the repository and prepare the environment variables.

```bash
git clone https://github.com/TencentCloud/TencentDB-Agent-Memory.git
cd TencentDB-Agent-Memory/deploy/global-images
```
[INSTALL.md:21-23]()

The `start-all.sh` script will automatically copy `.env.example` to `.env` if `.env` doesn't exist [INSTALL.md:28-28]().

Edit `.env` to include your LLM credentials:
*   `memory` group: `MEMORY_LLM_BASE_URL` / `MEMORY_LLM_API_KEY` / `MEMORY_LLM_MODEL` (used internally by memory + hub) [INSTALL.md:33-33]().
*   `proxy` group: `PROXY_UPSTREAM_URL` / `PROXY_UPSTREAM_API_KEY` / `PROXY_UPSTREAM_MODEL` (upstream the proxy forwards to; can reuse the memory group) [INSTALL.md:34-34]().

### 2. Validation and Boot
Run the verification script to check LLM connectivity and then start the containers.

```bash
./start-all.sh
```
[INSTALL.md:24-24]()

`start-all.sh` is **interactive**. It will walk you through configuring the LLM groups, immediately probing LLM connectivity after each group. If it fails, you're prompted to re-enter until it passes or you abort [INSTALL.md:26-36]().

You can also perform a dry-run validation without starting the services:
```bash
./verify.sh # --skip-llm to skip the LLM probe
```
[INSTALL.md:39-39]()

Upon successful boot, the script automatically:
1.  On the first boot, calls `init-admin` to create the admin user, generates a random 32-char `user_key` and persists it to `./.admin-key` (reused across restarts of the same volume) [INSTALL.md:40-42]().
2.  Immediately runs `POST /v3/meta/auth/verify` to sanity-check the key. Once verified, it prints a ready-to-run block for your agent [INSTALL.md:43-52]().

### 3. Service Architecture
The stack exposes the following default ports:

| Service | Port | Purpose |
| :--- | :--- | :--- |
| **Memory Core** | `8420` | memory read/write, auth, skill/RAG data plane [INSTALL.md:56-56](). |
| **Panel UI** | `8125` | team memory control panel [INSTALL.md:57-57](). |
| **Knowledge** | `8424` | wiki / code-graph service [INSTALL.md:58-58](). |
| **Proxy** | `8096` | LLM request proxy (Anthropic / OpenAI dual-protocol) [INSTALL.md:59-59](). |

Sources: [INSTALL.md:21-59](), [INSTALL_CN.md:12-58]()

---

## Optional: MongoDB Storage Backend

By default, TencentDB Agent Memory uses SQLite for storage, which has zero extra dependencies and stores data on the container volume. MongoDB is an optional, experimental data plane for L0/L1/profile/skill documents and native mongot BM25 search. Metadata also follows onto the same Mongo instance by default [INSTALL.md:68-72]().

### Enabling MongoDB
To enable the MongoDB backend, use `start-all-mongo.sh`:
```bash
./start-all-mongo.sh
```
[INSTALL.md:80-80]()

The interactive flow is identical to `./start-all.sh`. This script writes `MEMORY_CORE_STORE_MODE=mongodb` to `.env`, ensuring subsequent `./start-all.sh` runs continue to use MongoDB [INSTALL.md:83-85]().

If `MONGODB_ENDPOINT` is unset in `.env`, the script starts a local `mongodb-atlas-local` container (mongod + mongot in one image). Data is stored on `mongo-local-*` volumes. To use an external MongoDB cluster, set `MONGODB_ENDPOINT` in `.env` [INSTALL.md:87-92]().

### Disabling MongoDB
To switch back to SQLite, comment out `MEMORY_CORE_STORE_MODE` in `.env` or set it to `sqlite`, then run `./start-all.sh` [INSTALL.md:94-96]().

**Important Note**: Switching storage backends does not migrate existing data. SQLite and MongoDB use separate data directories/instances. Data remains on the backend it was written to. Manual backup and migration are required [INSTALL.md:99-107]().

Sources: [INSTALL.md:66-107](), [INSTALL_CN.md:62-97]()

---

## Plugin Installation

To connect specific agents to the Memory Core, you must install the appropriate adapter plugins.

### OpenClaw Plugin
The OpenClaw plugin acts as a V3 client for the Memory Gateway. The installation script automates the environment resolution (local vs. server mode) and updates the host configuration.

```bash
# For local Gateway (default)
bash MemoryCore/scripts/install-openclaw-plugin.sh

# For remote Gateway
MEMORY_INSTALL_MODE=server \
  TDAI_MEMORY_ENDPOINT="https://your-gateway" \
  TDAI_MEMORY_API_KEY="your-key" \
  TDAI_MEMORY_TEAM_ID="team_abc" \
  bash MemoryCore/scripts/install-openclaw-plugin.sh
```
[MemoryCore/scripts/install-openclaw-plugin.sh:26-34]()

This script automates `npm install` for the SDK, builds the plugin, and updates `~/.openclaw/openclaw.json` with necessary slots and hooks [MemoryCore/scripts/install-openclaw-plugin.sh:17-21]().

### Hermes Plugin
The Hermes plugin integrates the memory provider into the Hermes agent environment by linking the provider source and updating the YAML configuration.

```bash
bash MemoryCore/scripts/install-hermes-plugin.sh
```
[MemoryCore/scripts/install-hermes-plugin.sh:1-2]()

The script performs the following:
1.  Links the `memory_tencentdb` provider to `$HERMES_AGENT_DIR/plugins/memory` [MemoryCore/scripts/install-hermes-plugin.sh:43-52]().
2.  Updates `config.yaml` to set `memory.provider: memory_tencentdb` using a Python helper [MemoryCore/scripts/install-hermes-plugin.sh:55-121]().
3.  Writes SDK environment variables (`TDAI_MEMORY_ENDPOINT`, etc.) to the Hermes `.env` file [MemoryCore/scripts/install-hermes-plugin.sh:151-156]().

Sources: [MemoryCore/scripts/install-openclaw-plugin.sh:17-181](), [MemoryCore/scripts/install-hermes-plugin.sh:24-172]()

---

## System Initialization and Data Flow

The following diagrams illustrate how the natural language interactions are mapped to the underlying code entities and data stores.

### Memory Lifecycle Data Flow
This diagram shows the transition from raw agent turns to structured persona entities.

"Memory Lifecycle Data Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent/User Dialogue"]
    end

    subgraph "Code Entity Space"
        B["L0: Conversation Recording (agent_end hook)"]
        C["L1: Memory Extraction and Deduplication"]
        D["L2: Scene Extraction"]
        E["L3: Persona Generation"]
        
        F[("L0 Raw JSONL Shards")]
        G[("L1 Memory Records (SQLite FTS5 / TCVDB)")]
        H[("L2 Scene Blocks (FileSystem)")]
        I[("L3 Persona (persona.md)")]
    end

    A --> B
    B -- "capture logic" --> F
    F -- "LLM Extraction" --> C
    C -- "IMemoryStore" --> G
    G -- "SceneExtractor" --> D
    D -- "FileSystem" --> H
    H -- "PersonaGenerator" --> E
    E -- "BackupManager" --> I
```
Sources: [INSTALL.md:163-165](), [INSTALL_CN.md:160-165]()

### Component to Code Mapping
Mapping deployment and installation concepts to specific codebase entities.

"Component to Code Mapping"
```mermaid
graph LR
    subgraph "System Component"
        "Full Stack Boot"
        "Hermes Adapter"
        "OpenClaw Adapter"
        "Env Config"
    end

    subgraph "Code Entity"
        Start["deploy/global-images/start-all.sh"]
        Hermes["MemoryCore/scripts/install-hermes-plugin.sh"]
        OpenClaw["MemoryCore/scripts/install-openclaw-plugin.sh"]
        Env["deploy/global-images/.env.example"]
    end

    "Full Stack Boot" --> Start
    "Hermes Adapter" --> Hermes
    "OpenClaw Adapter" --> OpenClaw
    "Env Config" --> Env
```
Sources: [INSTALL.md:21-24](), [INSTALL.md:28-28](), [MemoryCore/scripts/install-hermes-plugin.sh:1-2](), [MemoryCore/scripts/install-openclaw-plugin.sh:1-2]()

---

## First-Run Health Checks

After deployment, verify the system is operational:

1.  **Auth Verification**: The `start-all.sh` script automatically runs `POST /v3/meta/auth/verify` to ensure the generated `admin-key` is valid [INSTALL.md:43-43]().
2.  **Panel UI**: Access `http://localhost:8125` and log in with the `sk-mem-...` key found in `.admin-key` [INSTALL.md:69-75]().
    *   The first visit asks for a `user_key` – use the admin one printed at the end of `start-all.sh` (stored in `deploy/global-images/.admin-key`, a `sk-mem-...` string) [INSTALL.md:135-137]().
    *   Once logged in, admin can directly use asset management features like Wiki, CodeGraph, and Skill, and create business assets such as Team / Agent / Task [INSTALL.md:138-141]().
    *   It is recommended to create a `normal` business user for daily operations and use their `user_key` to drive coding agents [INSTALL.md:142-144]().
3.  **LLM Proxy Initialization**: Point your agent at the proxy (e.g., `export ANTHROPIC_BASE_URL=http://127.0.0.1:8096/claude-code/default`). The first turn should trigger the `AskUserQuestion` tool for Team/Agent/Task selection [INSTALL.md:46-52]().
4.  **Knowledge Service Swagger**: For API debugging, the Knowledge Service Swagger UI is available at `http://localhost:8424/docs` [INSTALL.md:158-160]().

Sources: [INSTALL.md:43-52](), [INSTALL.md:69-75](), [INSTALL.md:135-160](), [INSTALL_CN.md:121-140]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING_CN.md](CONTRIBUTING_CN.md)
- [MemoryCore/openclaw-plugin/docs/architecture.md](MemoryCore/openclaw-plugin/docs/architecture.md)

</details>



TencentDB Agent Memory is a high-performance, multi-service memory framework designed to bridge the gap between raw conversation logs and structured AI assets. It evolves the concept of agent memory from simple vector storage into a **Semantic Pyramid** and a suite of reusable **Team Assets** (Skills, Wiki, CodeGraph).

The system is designed to allow agents (like Claude Code, CodeBuddy, or Hermes) to "read from a saved game," inheriting the experiences, documentation, and code understanding of previous agents or human users.

## The Four-Service Architecture

The system is distributed across four specialized services that collaborate to manage the memory lifecycle. These are typically deployed via a unified Docker stack [deploy/global-images/start-all.sh:60]().

| Service | Role | Implementation |
| :--- | :--- | :--- |
| **MemoryCore** | The "Gateway" and data processing engine. Handles the L0–L3 pipeline, Skill extraction, and context offloading. | `TdaiCore` [MemoryCore/openclaw-plugin/docs/architecture.md:9-12]() |
| **MemoryProxy** | The "LLM Proxy". Intercepts agent requests to inject memory/skills and capture new dialogue. | `InjectionPipeline` [CHANGELOG.md:89-102]() |
| **MemoryPanel** | The "Management UI". Web-based console for teams, agents, and asset management. Part of the Memory Hub. | `agentmemory/memory-hub` [CHANGELOG.md:77-88]() |
| **MemoryKnowledge** | The "Knowledge Engine". Manages the Wiki and CodeGraph indexing and retrieval. | `WikiEngine`, `CodeGraphEngine` [CHANGELOG.md:68-75]() |

**Sources:** [CHANGELOG.md:7-8](), [CHANGELOG.md:59-102](), [MemoryCore/openclaw-plugin/docs/architecture.md:20-33](), [CONTRIBUTING.md:19-23]()

---

## The Four-Layer Memory Pyramid (L0–L3)

The Chat Memory asset is structured as a hierarchy, ensuring that high-level cognitive summaries (L3) remain grounded in raw evidence (L0).

| Layer | Name | Description | Storage Entity |
| :--- | :--- | :--- | :--- |
| **L0** | **Conversation** | Raw, sanitized dialogue turns captured via hooks. | `addConversation()` [MemoryCore/openclaw-plugin/docs/architecture.md:39-39]() |
| **L1** | **Atom** | Atomic, structured facts (preferences, facts, events). | `searchAtomic()` [MemoryCore/openclaw-plugin/docs/architecture.md:42-42]() |
| **L2** | **Scenario** | L1 memories grouped into logical "scene blocks" (e.g., "Project Deployment"). | `listScenarios()` [MemoryCore/openclaw-plugin/docs/architecture.md:40-40]() |
| **L3** | **Persona** | A synthesized global profile of user habits and cognitive patterns. | `readCore()` [MemoryCore/openclaw-plugin/docs/architecture.md:40-40]() |

### Data Flow: From Dialogue to Persona
1.  **Capture (L0)**: The system intercepts `agent_end` events to record raw dialogue turns [MemoryCore/openclaw-plugin/docs/architecture.md:39-39]().
2.  **Extraction (L1)**: The Gateway Worker triggers an LLM-based extraction to identify atomic facts [MemoryCore/openclaw-plugin/docs/architecture.md:11-11]().
3.  **Organization (L2)**: Memories are clustered into "Scenes" or "Scene Blocks" stored as files [MemoryCore/openclaw-plugin/docs/architecture.md:119-125]().
4.  **Synthesis (L3)**: The final persona is generated by analyzing changed scenes, creating a human-readable profile [MemoryCore/openclaw-plugin/docs/architecture.md:11-11]().

**Sources:** [CHANGELOG.md:68-69](), [MemoryCore/openclaw-plugin/docs/architecture.md:9-12](), [MemoryCore/openclaw-plugin/docs/architecture.md:119-125]()

---

## The Four Asset Types

Beyond conversation history, the system manages three additional asset types that form a team's collective intelligence.

*   **Chat Memory**: The L0–L3 pyramid described above [CHANGELOG.md:203-206]().
*   **Skill**: Reusable Standard Operating Procedures (SOPs) extracted from successful tasks, including execution steps and validation rules [CHANGELOG.md:206-207]().
*   **Wiki**: Structured document pages and link graphs (inspired by LLM-optimized knowledge bases) [CHANGELOG.md:207-208]().
*   **CodeGraph**: Indexed symbol/call graphs of source code repositories for impact analysis [CHANGELOG.md:209-210]().

**Sources:** [CHANGELOG.md:64-75](), [CHANGELOG.md:199-211]()

---

## Isolation and Multi-Tenancy Model

The system enforces a strict hierarchy for data isolation and access control, ensuring that assets are shared only with authorized entities.

1.  **Team**: The primary boundary. Assets are typically shared within a team [CHANGELOG.md:215-215]().
2.  **Agent**: Specific configurations (**Agent Loadouts**) that determine which assets are active for a particular AI identity [CHANGELOG.md:217-217]().
3.  **Task**: A specific execution context within an agent's lifecycle.
4.  **Visibility Levels**: `private` (owner only), `team` (entire team), and `restricted` (ACL-based) [CHANGELOG.md:215-216]().

**Sources:** [CHANGELOG.md:81-88](), [CHANGELOG.md:212-220](), [MemoryCore/openclaw-plugin/docs/architecture.md:60-73]()

---

## System Architecture Diagram

This diagram shows how external agents connect through the Proxy to the Core services, and how the host-neutral `TdaiCore` interacts with specific adapters.

### Component Relationship
```mermaid
graph TD
    subgraph "External Agents"
        CC["Claude Code"]
        CB["CodeBuddy"]
        OC["OpenClaw"]
        DSH["DeepSeek Harness"]
        OPC["OpenCode"]
        WB["WorkBuddy"]
        CX["Codex CLI"]
    end

    subgraph "MemoryProxy (Port 8096)"
        IP["InjectionPipeline"]
        AC["AgentContext"]
        CG["Cost Guard"]
        AD["Agent Adapters"]
    end

    subgraph "MemoryCore (Port 8420)"
        Core["TdaiCore"]
        Pipe["MemoryPipelineManager"]
        Store["StorePool (SQLite/MongoDB/TCVDB/COS/Redis)"]
    end

    subgraph "MemoryHub (Port 8125/8424)"
        Panel["MemoryPanel UI"]
        Know["MemoryKnowledge (Wiki/CodeGraph)"]
    end

    CC & CB & OC & DSH & OPC & WB & CX --> AD
    AD --> IP
    IP --> Core
    Panel --> Core
    Panel --> Know
    Core --> Pipe
    Pipe --> Store
    Know --> Store
```
**Sources:** [CHANGELOG.md:89-102](), [CHANGELOG.md:32-40](), [MemoryCore/openclaw-plugin/docs/architecture.md:20-33](), [CONTRIBUTING.md:18-28](), [CHANGELOG.md:71-78]()

### Natural Language to Code Entity Mapping

This diagram maps conceptual architectural terms to their specific implementation classes and file paths within the system.

```mermaid
graph LR
    subgraph "Conceptual Space"
        Concept_Gateway["Gateway API"]
        Concept_Adapter["Host Adapter"]
        Concept_SDK["Client SDK"]
        Concept_Storage["Cloud Storage"]
        Concept_Recall["Auto Recall"]
        Concept_Skill["Skill System"]
        Concept_Knowledge["Knowledge Service"]
        Concept_Metadata["Metadata API"]
    end

    subgraph "Code Entity Space"
        Entity_Gateway["MemoryCore/src/gateway/server.ts"]
        Entity_Adapter["OpenClawHostAdapter"]
        Entity_SDK["@tencentdb-agent-memory/memory-sdk-ts-v2"]
        Entity_Storage["MemoryFileReader"]
        Entity_Recall["performAutoRecall()"]
        Entity_Skill["SkillCore"]
        Entity_Knowledge["MemoryKnowledge/src/server.ts"]
        Entity_Metadata["/v3/meta/auth/verify"]
    end

    Concept_Gateway --- Entity_Gateway
    Concept_Adapter --- Entity_Adapter
    Concept_SDK --- Entity_SDK
    Concept_Storage --- Entity_Storage
    Concept_Recall --- Entity_Recall
    Concept_Skill --- Entity_Skill
    Concept_Knowledge --- Entity_Knowledge
    Concept_Metadata --- Entity_Metadata
```
**Sources:** [MemoryCore/openclaw-plugin/docs/architecture.md:20-33](), [MemoryCore/openclaw-plugin/docs/architecture.md:82-82](), [CHANGELOG.md:124-136](), [MemoryCore/openclaw-plugin/docs/architecture.md:113-116](), [CHANGELOG.md:229-230](), [CHANGELOG.md:218-219]()

---

## Key Terminology

*   **Agent Loadout**: A configuration set that binds specific Wiki, CodeGraph, and Skill assets to an agent [CHANGELOG.md:217-217]().
*   **SpaceId**: Used by the Proxy to route requests to the correct Team/Agent/Task context [CHANGELOG.md:229-230]() (implicitly via `sessionInit` and `spaceId`).
*   **TCVDB**: The vector database backend used for L1 and Knowledge search [MemoryCore/openclaw-plugin/docs/architecture.md:10-10]().
*   **STS (Security Token Service)**: Used by `MemoryFileReader` to fetch temporary credentials for direct COS access [MemoryCore/openclaw-plugin/docs/architecture.md:113-115]().
*   **HostAdapter**: An abstraction layer that allows the memory logic to run in different environments (OpenClaw vs. Standalone) [MemoryCore/openclaw-plugin/docs/architecture.md:22-24]().
*   **Cost Guard**: A routing mechanism in MemoryProxy that assigns different models to different agents to optimize costs [CHANGELOG.md:236-236]().

**Sources:** [CHANGELOG.md:59-102](), [MemoryCore/openclaw-plugin/docs/architecture.md:1-17](), [MemoryCore/openclaw-plugin/docs/architecture.md:113-115](), [CHANGELOG.md:212-220](), [CHANGELOG.md:228-237]()

---

# Page: MemoryCore: Memory Pipeline

# MemoryCore: Memory Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MemoryCore/README.md](MemoryCore/README.md)
- [MemoryCore/index.ts](MemoryCore/index.ts)

</details>



The **MemoryCore Memory Pipeline** is the data distillation engine of the TencentDB Agent Memory system. It implements a multi-layered "Semantic Pyramid" (L0→L1→L2→L3) that transforms raw, high-velocity conversation streams into structured, long-term user personas.

The pipeline is designed to offload the cognitive burden from the LLM by moving information from the "Natural Language Space" (raw chat) into a "Code Entity Space" (structured records and scene blocks) that can be efficiently searched and injected.

## Pipeline Architecture Overview

The pipeline operates as a series of asynchronous stages, each increasing the abstraction level of the data. The configuration for these layers is defined in `MemoryCore/src/config.ts`, covering `CaptureConfig` (L0), `ExtractionConfig` (L1), and `PersonaConfig` (L2/L3) [MemoryCore/src/config.ts:18-64]().

### Semantic Pyramid Flow

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        L0["L0:RawCapture"]
    end

    subgraph "CodeEntitySpace(Structured)"
        L1["L1:AtomicRecords"]
        L2["L2:SceneBlocks"]
        L3["L3:UserPersona"]
    end

    L0 -- "LLMExtraction(ExtractionConfig)" --> L1
    L1 -- "SceneExtractor" --> L2
    L2 -- "PersonaGenerator" --> L3

    %% Code Entity Links
    L0 -.-> |"CaptureConfig"| L0_Files["JSONL/SQLite(l0_vec)"]
    L1 -.-> |"ExtractionConfig"| L1_Store["SQLite(l1_records)/TCVDB"]
    L2 -.-> |"PersonaConfig"| L2_Files["scene_blocks/*.md"]
    L3 -.-> |"PersonaConfig"| L3_File["persona.md"]
```
**Sources:** [MemoryCore/src/config.ts:18-64](), [MemoryCore/index.ts:5-8]()

---

## Data Lifecycle Layers

### [L0: Conversation Recording](#2.1)
The entry point of the pipeline. It intercepts agent interactions via the `agent_end` hook and performs "Auto-Capture". Messages are sanitized and persisted as raw logs. Retention is controlled by `l0l1RetentionDays` [MemoryCore/src/config.ts:27-34]().
*   **Key Logic:** Managed via `CaptureConfig` which supports excluding specific agents and handling deduplication via position slices [MemoryCore/src/config.ts:18-24]().
*   **Storage:** Local filesystem or object storage (COS) via `IStorageBackend` [MemoryCore/src/core/storage/types.js:1-1](). The `LocalStorageBackend` is used by default [MemoryCore/src/core/storage/local-backend.js:1-1]().
*   **Details:** See [L0: Conversation Recording](#2.1).

### [L1: Memory Extraction and Deduplication](#2.2)
L1 converts raw dialogue into "Atomic Memories"—short, structured facts. It uses a smart deduplication process to prevent redundant storage [MemoryCore/src/config.ts:40-41]().
*   **Key Logic:** Controlled by `ExtractionConfig`, including `maxMemoriesPerSession` limits and a quality gate to decide if extraction should proceed [MemoryCore/src/config.ts:37-48]().
*   **Storage:** Vector-capable stores (SQLite FTS5/sqlite-vec or `TcvdbConfig`) for semantic recall [MemoryCore/src/config.ts:161-168]().
*   **Details:** See [L1: Memory Extraction and Deduplication](#2.2).

### [L2: Scene Extraction](#2.3)
L1 records are grouped into "Scenes". The `SceneExtractor` organizes these into Markdown blocks, providing a narrative structure easier for LLMs to navigate.
*   **Key Logic:** Configured via `PersonaConfig`, which defines `maxScenes`, `sceneBackupCount`, and uses a `BackupManager` for fail-soft recovery [MemoryCore/src/config.ts:54-59]().
*   **Storage:** Scene blocks managed by the storage backend resolved via `initDataDirectories` [MemoryCore/src/utils/pipeline-factory.js:42-42]().
*   **Details:** See [L2: Scene Extraction](#2.3).

### [L3: Persona Generation](#2.4)
The pinnacle of the pyramid. The `PersonaGenerator` synthesizes scene blocks into a unified user profile (`persona.md`).
*   **Key Logic:** Triggered based on the `triggerEveryN` new memories threshold and integrated with `CheckpointManager` for incremental updates [MemoryCore/src/config.ts:51-53]().
*   **Storage:** `persona.md` with versioning support and remote profile-sync consistency [MemoryCore/src/core/profile/profile-sync.js:1-1]().
*   **Details:** See [L3: Persona Generation](#2.4).

---

## Pipeline Scheduling and Control

The transition between layers is managed by the `PipelineTriggerConfig` [MemoryCore/src/config.ts:67-82](). The `MemoryPipelineManager` ensures that resource-intensive LLM extractions do not block the main conversation flow and are executed during idle periods or specific intervals.

| Feature | Mechanism | Code Reference |
| :--- | :--- | :--- |
| **L1 Trigger** | `everyNConversations` or `l1IdleTimeoutSeconds`. | [MemoryCore/src/config.ts:68-73]() |
| **L2 Trigger** | `l2DelayAfterL1Seconds` or `l2MinIntervalSeconds`. | [MemoryCore/src/config.ts:74-77]() |
| **Warmup Mode** | `enableWarmup`: exponential threshold for new sessions. | [MemoryCore/src/config.ts:70-71]() |
| **Active Window** | `sessionActiveWindowHours`: stops polling for old sessions. | [MemoryCore/src/config.ts:80-81]() |

### System Entity Map (Code to Pipeline)

This diagram maps the logical pipeline stages to the primary classes and configuration providers used in the codebase.

```mermaid
graph LR
    subgraph "Scheduling(PipelineTriggerConfig)"
        Manager["MemoryPipelineManager"]
    end

    subgraph "Execution&Config"
        L1_Proc["ExtractionConfig"]
        L2_Proc["PersonaConfig(L2)"]
        L3_Proc["PersonaConfig(L3)"]
    end

    subgraph "Infrastructure(PipelineFactory)"
        VDB[("TcvdbConfig/SQLite")]
        COS[("LocalStorageBackend/COS")]
    end

    Manager --> L1_Proc
    Manager --> L2_Proc
    Manager --> L3_Proc

    L1_Proc --> VDB
    L2_Proc --> COS
    L3_Proc --> COS
```
**Sources:** [MemoryCore/src/config.ts:67-82](), [MemoryCore/src/core/storage/local-backend.js:1-1](), [MemoryCore/src/utils/pipeline-factory.js:42-42]()

For more information on how these components are wired together, see [Pipeline Scheduling and Lifecycle](#2.5).

---

# Page: L0: Conversation Recording

# L0: Conversation Recording

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MemoryCore/openclaw-plugin/src/hooks/capture.ts](MemoryCore/openclaw-plugin/src/hooks/capture.ts)
- [MemoryCore/openclaw-plugin/src/sanitize.ts](MemoryCore/openclaw-plugin/src/sanitize.ts)

</details>



The **L0 layer** is the foundation of the memory pyramid. It is responsible for the high-fidelity capture of raw dialogue between the user and the agent. By intercepting agent turns, sanitizing content to remove system noise, and persisting data in a structured JSONL format, L0 ensures that the downstream extraction (L1) and synthesis (L2/L3) layers have a reliable source of truth.

## Overview of Capture Mechanism

L0 recording is primarily driven by the `agent_end` lifecycle hook. When an agent finishes a turn, the recorder receives the full conversation history, identifies new messages since the last capture, and appends them to daily shard files or forwards them to the central gateway.

### Key Responsibilities
*   **Interception**: Capturing messages directly from the host environment (OpenClaw or Hermes) via `performCapture` in client mode [MemoryCore/openclaw-plugin/src/hooks/capture.ts:68-72](). The server-side `recordConversation` [MemoryCore/src/core/conversation/l0-recorder.ts:93-115]() is mirrored by this client-side logic.
*   **Sanitization**: Stripping framework-injected metadata, prompt-injection tags, and large code blocks to preserve semantic signal [MemoryCore/openclaw-plugin/src/hooks/capture.ts:146-153]().
*   **Deduplication**: Using a dual-layer approach (position slicing + timestamp cursors) to ensure no message is recorded twice [MemoryCore/openclaw-plugin/src/hooks/capture.ts:77-102]().
*   **Persistence**: In client mode, cleaned messages are POSTed to the gateway via `MemoryClient.addConversation` [MemoryCore/openclaw-plugin/src/hooks/capture.ts:165-172](). The server is authoritative for L0 storage.

## Data Flow and Entity Mapping

The following diagram illustrates how raw messages from the host environment are processed by the `performCapture` logic and persisted.

### Diagram: Conversation Capture Flow
```mermaid
sequenceDiagram
    participant Host as "Host (OpenClaw/Hermes)"
    participant Hook as "performCapture (capture.ts)"
    participant San as "Sanitizer (sanitize.ts)"
    participant SDK as "MemoryClient (memory-sdk-ts-v2)"
    participant Gateway as "MemoryCore Gateway (/v3)"

    Host->>Hook: agent_end(CaptureContext)
    Note over Hook: 1. Position Slice<br/>2. Timestamp Cursor
    Hook->>San: sanitizeText(content)
    San-->>Hook: Cleaned Text
    Hook->>San: stripCodeBlocks(content)
    San-->>Hook: Cleaned Text
    Hook->>San: shouldCaptureL0(content)
    San-->>Hook: boolean
    Hook->>SDK: addConversation(payload)
    SDK->>Gateway: POST /v3/conversation/add
    Gateway-->>SDK: CaptureResult
    SDK-->>Hook: CaptureResult
    Hook-->>Host: CaptureResult
```
**Sources**: [MemoryCore/openclaw-plugin/src/hooks/capture.ts:68-72](), [MemoryCore/openclaw-plugin/src/hooks/capture.ts:77-102](), [MemoryCore/openclaw-plugin/src/hooks/capture.ts:146-153](), [MemoryCore/openclaw-plugin/src/hooks/capture.ts:165-172]()

## Deduplication Logic

To prevent duplicate entries during long-running sessions or after gateway restarts, L0 employs two complementary strategies:

1.  **Position Slicing (Layer 1)**: The system caches the message count at the start of a turn (`before_prompt_build`). During `agent_end`, it uses `originalUserMessageCount` to slice the `rawMessages` array, keeping only the messages added during the current turn [MemoryCore/openclaw-plugin/src/hooks/capture.ts:77-83]().
2.  **Timestamp Cursor (Layer 2)**: If position slicing is unavailable (e.g., after a process restart), the recorder uses an `afterTimestamp` cursor. Only messages with a timestamp strictly greater than the last recorded message are accepted [MemoryCore/openclaw-plugin/src/hooks/capture.ts:99-102]().

**Sources**: [MemoryCore/openclaw-plugin/src/hooks/capture.ts:77-102]()

## Data Format and Storage

In the client-side capture mode, L0 data is sent to the MemoryCore gateway via the `addConversation` API call [MemoryCore/openclaw-plugin/src/hooks/capture.ts:165-172](). The gateway then handles the actual storage, typically in daily JSONL (JSON Lines) files.

### Session Semantics
*   **sessionKey**: A persistent identifier for the conversation thread (e.g., a chat ID). In client mode, this is used as the conversation key on the server [MemoryCore/openclaw-plugin/src/hooks/capture.ts:33-34]().
*   **sessionId**: A transient identifier for the current connection/session instance. This is passed to `addConversation` when present [MemoryCore/openclaw-plugin/src/hooks/capture.ts:35-36]().

### `addConversation` Payload Structure
The `addConversation` method expects a payload with `session_id` and an array of `messages`.

| Field | Type | Description |
| :--- | :--- | :--- |
| `session_id` | `string` | The session identifier, typically `sessionId` if present, otherwise `sessionKey` [MemoryCore/openclaw-plugin/src/hooks/capture.ts:166](). |
| `messages` | `Array<{role: string, content: string, timestamp: string}>` | An array of cleaned messages, each with a role, content, and ISO-formatted timestamp [MemoryCore/openclaw-plugin/src/hooks/capture.ts:167-171](). |

**Sources**: [MemoryCore/openclaw-plugin/src/hooks/capture.ts:32-36](), [MemoryCore/openclaw-plugin/src/hooks/capture.ts:165-172]()

## Sanitization and Filtering

Before a message is written to disk or sent to the gateway, it undergoes rigorous cleaning to prevent "feedback loops" where the agent remembers its own previously injected context.

### Sanitize Rules
*   **Polluted Prompt Replacement**: The framework appends the user's message AFTER `before_prompt_build` and injects recall context into it. The recorder replaces this "polluted" content with the cached `originalUserText` [MemoryCore/openclaw-plugin/src/hooks/capture.ts:115-144]().
*   **Tag Removal**: The `sanitizeText` function strips various framework-injected tags and metadata blocks, such as `<relevant-memories>`, `<user-persona>`, `<scene-navigation>`, `<memory-tools-guide>`, and offload-related contexts [MemoryCore/openclaw-plugin/src/sanitize.ts:8-58]().
*   **Code Blocks**: For `assistant` roles, fenced code blocks are stripped via `stripCodeBlocks` to focus on the semantic explanation [MemoryCore/openclaw-plugin/src/sanitize.ts:65-67]().
*   **Noise Filtering**: The `shouldCaptureL0` function rejects empty messages, slash commands, and internal bootstrap noise like "A new session was started" [MemoryCore/openclaw-plugin/src/sanitize.ts:73-88]().

**Sources**: [MemoryCore/openclaw-plugin/src/hooks/capture.ts:115-144](), [MemoryCore/openclaw-plugin/src/hooks/capture.ts:146-153](), [MemoryCore/openclaw-plugin/src/sanitize.ts:1-88]()

## Implementation Detail: The Recorder

The recording logic is encapsulated in the `performCapture` function within the OpenClaw plugin.

### Diagram: L0 Capture Code Entities
```mermaid
classDiagram
    class CaptureContext {
        +string sessionKey
        +string sessionId?
        +unknown[] rawMessages
        +string originalUserText?
        +number originalUserMessageCount?
        +number afterTimestamp?
    }
    class CaptureResult {
        +number capturedCount
        +number serverTotalCount?
        +number maxTimestamp?
    }
    class Logger {
        +debug?(msg: string)
        +info(msg: string)
        +warn(msg: string)
        +error(msg: string)
    }
    class MemoryClient {
        +addConversation(payload: {session_id: string, messages: {role: string, content: string, timestamp: string}[]}): Promise<{total_count: number}>
    }
    class SanitizationModule {
        +sanitizeText(text: string): string
        +stripCodeBlocks(text: string): string
        +shouldCaptureL0(text: string): boolean
    }
    class performCapture {
        <<function>>
        +performCapture(client: MemoryClient, ctx: CaptureContext, logger?: Logger): Promise<CaptureResult>
    }

    performCapture ..> CaptureContext : "consumes"
    performCapture ..> CaptureResult : "returns"
    performCapture ..> Logger : "logs via"
    performCapture ..> MemoryClient : "sends data to"
    performCapture ..> SanitizationModule : "uses"
    SanitizationModule : "defined in sanitize.ts"
    MemoryClient : "from @tencentdb-agent-memory/memory-sdk-ts-v2"
```
**Sources**: [MemoryCore/openclaw-plugin/src/hooks/capture.ts:32-72](), [MemoryCore/openclaw-plugin/src/sanitize.ts:1-88]()

---

# Page: L1: Memory Extraction and Deduplication

# L1: Memory Extraction and Deduplication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MemoryCore/index.ts](MemoryCore/index.ts)
- [MemoryCore/scripts/db/sqlite-init.sql](MemoryCore/scripts/db/sqlite-init.sql)

</details>



The L1 layer is responsible for transforming raw conversation logs (L0) into structured, atomic memory records. It handles scene segmentation, semantic extraction via LLMs, and batch deduplication to ensure the memory store remains concise and relevant.

## Extraction Pipeline Overview

The L1 extraction process is a multi-step pipeline triggered by the `MemoryPipelineManager` when certain idle or conversation-count thresholds are met. Unlike L0, which captures everything, L1 applies a quality gate to filter out noise before invoking the LLM.

### Data Flow: L0 to L1

The following diagram illustrates the transition from raw message space to structured entity space, mapping natural language concepts to the internal code classes and functions.

**Diagram: L1 Extraction Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (L0)"
        L0_File["records/YYYY-MM-DD.jsonl"]
        L0_Msg["ConversationMessage"]
    end

    subgraph "Code Entity Space (L1 Pipeline)"
        Gate["shouldExtractL1()"]
        Runner["CleanContextRunner"]
        Prompt["EXTRACT_MEMORIES_SYSTEM_PROMPT"]
        Extractor["extractL1Memories()"]
        Dedup["batchDedup()"]
        Writer["writeMemory()"]
        Checkpoint["CheckpointManager"]
    end

    subgraph "Structured Memory Space (L1)"
        Record["MemoryRecord"]
    end

    L0_File --> L0_Msg
    L0_Msg --> Extractor
    Extractor --> Gate
    Gate -- "Qualified Messages" --> Runner
    Runner -- "System Prompt" --> Prompt
    Runner -- "JSON Output" --> Extractor
    Extractor --> Dedup
    Dedup --> Writer
    Writer --> Record
    Writer -- "markL1ExtractionComplete" --> Checkpoint
```
**Sources:** `[MemoryCore/src/core/record/l1-extractor.ts:65-111]()`, `[MemoryCore/src/core/record/l1-writer.ts:49-74]()`, `[MemoryCore/src/core/prompts/l1-extraction.ts:16-102]()`, `[MemoryCore/src/utils/checkpoint.ts:18-102]()`.

---

## LLM-Based Extraction

The core of L1 is the `extractL1Memories` function [MemoryCore/src/core/record/l1-extractor.ts:126-135](). It utilizes the `CleanContextRunner` [MemoryCore/src/utils/clean-context-runner.ts:34-37]() to execute LLM calls in an isolated environment, preventing the main conversation context from contaminating the extraction task.

### Scene Segmentation and Extraction
The LLM is tasked with two simultaneous operations defined in `EXTRACT_MEMORIES_SYSTEM_PROMPT` [MemoryCore/src/core/prompts/l1-extraction.ts:16-102]():
1.  **Scene Segmentation**: Dividing the dialogue into logical "scenes" based on topic shifts or user intent.
2.  **Memory Extraction**: Extracting facts into three specific types: `persona`, `episodic`, and `instruction`.

### The L1 Quality Gate
Before sending messages to the LLM, the system applies `shouldExtractL1` [MemoryCore/src/core/record/l1-extractor.ts:151-167](). This filter discards short, trivial messages and purely functional tool outputs to save tokens and improve extraction quality.

**Sources:** `[MemoryCore/src/core/record/l1-extractor.ts:126-135]()`, `[MemoryCore/src/core/record/l1-extractor.ts:151-167]()`, `[MemoryCore/src/utils/clean-context-runner.ts:34-37]()`, `[MemoryCore/src/core/prompts/l1-extraction.ts:16-102]()`.

---

## Batch Deduplication (l1-dedup)

To prevent redundant or conflicting memories, the system performs **Batch Conflict Detection**. This process compares newly extracted memories against existing records retrieved from the `IMemoryStore`.

### Candidate Recall Strategy
Deduplication uses a tiered recall strategy to find potential conflicts:
1.  **Tier 1 (Vector)**: Uses `EmbeddingService` and `vectorStore` for cosine similarity search.
2.  **Tier 2 (FTS5)**: Falls back to SQLite Full-Text Search (BM25) via `buildFtsQuery` [MemoryCore/src/core/store/sqlite.ts:19-19]() if embeddings are unavailable.
3.  **Tier 3 (Skip)**: If no search capability exists, all memories are stored as new.

### Dedup Actions
The LLM decides on one of four actions for each new memory, as defined in the `l1-dedup` prompt logic [MemoryCore/src/core/prompts/l1-dedup.ts:15-47]():
| Action | Description |
| :--- | :--- |
| `store` | No conflict found; create a new record. |
| `update` | New info is more accurate/recent; replace the old record. |
| `merge` | Combine new and old info into a single, more complete record. |
| `skip` | Existing record is superior; discard the new one. |

**Sources:** `[MemoryCore/src/core/record/l1-dedup.ts:34-41]()`, `[MemoryCore/src/core/record/l1-writer.ts:90-113]()`, `[MemoryCore/src/core/store/sqlite.ts:19-19]()`, `[MemoryCore/src/core/prompts/l1-dedup.ts:15-47]()`.

---

## Writing and Recall Integration

The `l1-writer` [MemoryCore/src/core/record/l1-writer.ts:194-205]() performs a **dual-write** operation to ensure both persistence and searchability. It also manages state via the `CheckpointManager` to track how much of the L0 log has been processed.

### Dual-Write Architecture
1.  **JSONL (Source of Truth)**: Records are appended to daily shards. This is the append-only log used for recovery.
2.  **IMemoryStore (Retrieval)**: Records are indexed for fast retrieval. During `update` or `merge` actions, the writer removes old records from the store before adding the new version.

**Diagram: L1 Persistence and Recall Flow**
```mermaid
sequenceDiagram
    participant E as l1-extractor
    participant W as l1-writer
    participant CP as CheckpointManager
    participant V as "IMemoryStore (SQLite/VDB)"
    participant R as performAutoRecall

    E->>W: writeMemory(ExtractedMemory, DedupDecision)
    
    alt action is update or merge
        W->>V: delete(target_ids)
    end

    W->>V: insert(MemoryRecord + Embedding)
    W->>CP: markL1ExtractionComplete(sessionKey, offset)
    
    Note over V, R: Later during Agent Turn...
    
    R->>V: searchAtomic(query)
    V-->>R: L1SearchResult (items + scores)
```
**Sources:** `[MemoryCore/src/core/record/l1-writer.ts:194-205]()`, `[MemoryCore/src/core/record/l1-reader.ts:58-88]()`, `[MemoryCore/src/core/hooks/auto-recall.ts:92-134]()`, `[MemoryCore/src/core/store/store-pool.ts:44-46]()`.

### Memory Record Schema
A `MemoryRecord` contains the following key fields used across the storage layer:
*   `id`: Unique identifier (e.g., `m_1712345678_abcd`).
*   `type`: `persona`, `episodic`, or `instruction`.
*   `content`: The actual memory text.
*   `score`: Relevance score from the search backend.
*   `scene_name`: The segment name where the memory originated.

### Distributed Locking and Checkpoints
To support multi-node environments, the `CheckpointManager` uses a `CheckpointDistributedLock` (typically backed by Redis) to prevent race conditions when updating the extraction cursor. This ensures that L1 extraction remains consistent even if multiple workers are processing the same session. The `sqlite-init.sql` script [MemoryCore/scripts/db/sqlite-init.sql:1-222]() defines the schema for metadata tables, which can be used by the `CheckpointManager` when SQLite is the chosen backend.

**Sources:** `[MemoryCore/src/core/record/l1-writer.ts:194-205]()`, `[MemoryCore/src/core/record/l1-reader.ts:58-88]()`, `[MemoryCore/src/core/hooks/auto-recall.ts:92-134]()`, `[MemoryCore/src/core/store/store-pool.ts:44-46]()`, `[MemoryCore/scripts/bench-checkpoint-lock.ts:18-78]()`, `[MemoryCore/scripts/db/sqlite-init.sql:1-222]()`.

---

# Page: L2: Scene Extraction

# L2: Scene Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MemoryCore/index.ts](MemoryCore/index.ts)

</details>



The **Scene Extraction** layer (L2) is responsible for transforming fragmented, atomic L1 memories into structured, narrative-driven **Scene Blocks**. Unlike the keyword-based organization found in traditional memory systems, L2 uses an LLM-driven agent to autonomously manage a "Digital Second Brain" through file-based operations.

## Purpose and Scope

The `SceneExtractor` acts as an architect that analyzes raw L1 memories and integrates them into cohesive Markdown documents. It handles the logic of when to update existing scenes, when to merge overlapping topics, and how to enforce capacity limits to prevent context window bloat in downstream recall. This layer interacts with the storage backend via the `IStorageBackend` abstraction, allowing scene blocks to be persisted in local files or remote object storage (COS) [MemoryCore/src/core/storage/local-backend.ts:1-1]().

Sources:
[MemoryCore/src/core/storage/local-backend.ts:1-1]()

## SceneExtractor Implementation

The `SceneExtractor` coordinates the transition from L1 to L2. It utilizes a host-neutral `LLMRunner` (typically implemented via `CleanContextRunner`) to execute an LLM agent with access to specific file-system tools [MemoryCore/src/utils/clean-context-runner.ts:1-1](). The core logic is designed to be host-neutral, as seen in the `TdaiCore` implementation [MemoryCore/src/core/tdai-core.ts:1-1]().

### Key Components
*   **Sandboxed Workspace**: The LLM is restricted to the `scene_blocks/` directory. It cannot see system files like `checkpoint.json` or `scene_index.json`.
*   **Tool-Based Interaction**: The LLM uses `read`, `write`, and `edit` tools to manipulate `.md` files.
*   **Scene Index**: A metadata file (`scene_index.json`) maintained by the engineering layer that tracks the summary, heat (importance), and timestamps of all scenes.
*   **Soft-Delete Mechanism**: Files marked for deletion by the LLM are physically removed by the system to maintain hygiene [MemoryCore/src/utils/memory-cleaner.ts:1-1]().

### Data Flow: L1 to L2
The following diagram illustrates how the `SceneExtractor` bridges the gap between raw memory data and the file-based scene storage.

**Scene Extraction Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        L1["L1 Memory Records (JSON)"]
        Prompt["Scene Extraction Prompt"]
    end

    subgraph "Code Entity Space (TdaiCore / SceneExtractor)"
        TC["TdaiCore"]
        SE["SceneExtractor.extract()"]
        CC["CleanContextRunner"]
        IStore["IStorageBackend"]
        Tool_W["Tool: write()"]
        Tool_R["Tool: read()"]
        Tool_E["Tool: edit()"]
    end

    subgraph "Storage Layer (scene_blocks/)"
        MD1["work-projects.md"]
        MD2["daily-habits.md"]
        DELETED["[DELETED] Marker"]
    end

    L1 --> TC
    TC --> SE
    SE --> CC
    Prompt --> CC
    CC --> Tool_R
    CC --> Tool_W
    CC --> Tool_E
    
    Tool_R -.-> IStore
    Tool_W -.-> IStore
    Tool_E -.-> IStore
    
    IStore -.-> MD1
    IStore -.-> MD2
    IStore -.-> DELETED
```
Sources:
[MemoryCore/src/core/tdai-core.ts:1-1]()
[MemoryCore/src/core/storage/types.ts:1-1]()
[MemoryCore/src/utils/clean-context-runner.ts:1-1]()

## Scene Block Management

### Filename Normalization
To ensure compatibility with Markdown navigation and shell tools, the system runs a normalization pass after the LLM completes its task. It enforces a canonical format:
*   Converts whitespace to hyphens.
*   Strips illegal characters (quotes, brackets, punctuation).
*   Collapses consecutive separators and ensures a `.md` extension.

### Memory Cleaning and Lifecycle
The L2 layer is sensitive to the lifecycle of the agent. When an agent is archived or "cleared," the associated scene blocks and L0/L1 data must be handled to prevent "orphan" data. The `LocalMemoryCleaner` ensures that if an agent is deleted, the L2 scene files are purged alongside the conversation logs [MemoryCore/src/utils/memory-cleaner.ts:1-1]() [MemoryCore/index.ts:39-39]().

### Capacity Tiering
The system maintains a tiered warning system to prevent scene explosion. This is crucial for managing the LLM's context window during L3 Persona generation and recall.

| Tier | Condition | LLM Instruction |
| :--- | :--- | :--- |
| **Critical** | Count $\ge$ Max | **MUST MERGE** existing scenes before processing new ones. |
| **Warning** | Count $\approx$ Max | **UPDATE ONLY**; cannot create new scene files. |
| **Healthy** | Count $<$ Max | **PREFER UPDATE** or proactive merging of similar scenes. |

Sources:
[MemoryCore/src/utils/memory-cleaner.ts:1-1]()
[MemoryCore/index.ts:39-39]()

## Fail-Soft Recovery: BackupManager

Before any LLM-driven modification, a snapshot of the `scene_blocks/` directory is created. The `BackupManager` (integrated within the core logic) ensures that the system can recover from corrupted LLM outputs.

*   **Backup**: Creates a timestamped copy of the current scene state.
*   **Rotation**: A configurable backup count determines how many historical snapshots are retained.
*   **Recovery**: If the LLM produces invalid Markdown or crashes, the system restores the latest valid state from the backup directory.

**Backup and Recovery Logic**
```mermaid
sequenceDiagram
    participant TC as TdaiCore
    participant IStore as IStorageBackend
    participant BK as Backup Storage (.backup/)

    TC->>IStore: listObjects(scene_blocks/)
    IStore-->>TC: File List
    TC->>BK: createBackup(timestamp)
    
    Note over TC, IStore: SceneExtractor performs Tool Calls
    
    alt Error Detected / Crash
        TC->>BK: getLatestBackup()
        BK-->>TC: Backup Data
        TC->>IStore: putObject(restore files)
    end
```
Sources:
[MemoryCore/src/core/tdai-core.ts:1-1]()
[MemoryCore/src/core/storage/types.ts:1-1]()
[MemoryCore/src/core/profile/profile-sync.ts:1-1]()

## Persona Update Signals

The L2 layer is the first point where the system detects if the user's fundamental persona has changed. The LLM can emit a `[PERSONA_UPDATE_REQUEST]` signal in its text output during the scene extraction process.

The `SceneExtractor` parses this signal and updates the checkpoint metadata. This sets a flag that triggers the **L3: Persona Generation** pipeline in the next cycle, ensuring that the synthesized user profile stays in sync with the evolving scene blocks. The `ensureL2L3Local` utility is used to verify that these higher-level memories are correctly synced between local and remote stores [MemoryCore/src/core/profile/profile-sync.ts:1-1]() [MemoryCore/index.ts:44-44]().

Sources:
[MemoryCore/src/core/profile/profile-sync.ts:1-1]()
[MemoryCore/index.ts:44-44]()

---

# Page: L3: Persona Generation

# L3: Persona Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MemoryCore/index.ts](MemoryCore/index.ts)
- [MemoryCore/scripts/bench-checkpoint-lock.ts](MemoryCore/scripts/bench-checkpoint-lock.ts)

</details>



The **Persona Generation (L3)** layer represents the peak of the semantic memory pyramid. It synthesizes discrete events (L1) and thematic blocks (L2) into a cohesive, evolving narrative of the user. This layer is managed by the `PersonaGenerator`, which utilizes an LLM to perform a "four-layer deep scan" of user data to maintain a `persona.md` file.

## 1. Persona Generation Lifecycle

The generation process is decoupled from the main conversation flow and is typically triggered asynchronously by the `MemoryPipelineManager` when specific conditions are met.

### 1.1 Trigger Conditions
The `PersonaTrigger` class evaluates whether a generation run is necessary based on several priority levels:
1.  **Explicit Request (P1)**: The agent or user manually requested an update via `request_persona_update` in the checkpoint [MemoryCore/src/core/persona/persona-trigger.ts:39-46]().
2.  **Cold Start (P2)**: First extraction is complete, no persona exists, and scene files are available [MemoryCore/src/core/persona/persona-trigger.ts:49-57]().
3.  **Recovery (P2.5)**: A persona record exists in metadata but the physical `persona.md` is empty or corrupted [MemoryCore/src/core/persona/persona-trigger.ts:59-69]().
4.  **First Scene Block (P3)**: Triggered immediately after the very first thematic scene block is created [MemoryCore/src/core/persona/persona-trigger.ts:71-76]().
5.  **Threshold (P4)**: Reached the configured memory count interval (e.g., every 50 new memories) [MemoryCore/src/core/persona/persona-trigger.ts:79-86]().

### 1.2 Execution Modes
The generator supports two operational modes defined in `PersonaPromptParams` [MemoryCore/src/core/prompts/persona-generation.ts:9-22]():
*   **First-run (`first`)**: Creates the initial `persona.md` from all available scene blocks.
*   **Incremental (`incremental`)**: Loads the existing persona and provides the LLM with only the "changed scenes" (scenes updated since `last_persona_time`) to optimize context usage and focus on evolution [MemoryCore/src/core/persona/persona-generator.ts:111-126]().

Sources: [MemoryCore/src/core/persona/persona-trigger.ts:1-90](), [MemoryCore/src/core/prompts/persona-generation.ts:1-25]()

## 2. Technical Implementation

### 2.1 PersonaGenerator Class
The `PersonaGenerator` coordinates the data retrieval, LLM invocation via `CleanContextRunner`, and file persistence.

| Component | Responsibility |
| :--- | :--- |
| `CheckpointManager` | Tracks `last_persona_time` and `total_processed` memories [MemoryCore/src/core/persona/persona-generator.ts:64-66](). It can be configured with a distributed lock for high-concurrency scenarios, as benchmarked in `bench-checkpoint-lock.ts` [MemoryCore/scripts/bench-checkpoint-lock.ts:18-19](). |
| `BackupManager` | Rotates old versions of `persona.md` into `.backup/` before updates [MemoryCore/src/core/persona/persona-generator.ts:143-144](). |
| `CleanContextRunner` | Executes the LLM call in an isolated environment with tool-call support [MemoryCore/src/core/persona/persona-generator.ts:48-53](). |
| `SceneNavigation` | Injects a "table of contents" at the end of the persona for agent navigation [MemoryCore/src/core/persona/persona-generator.ts:173-177](). |

### 2.2 The Four-Layer Scan Model
The system prompt instructs the LLM to analyze the user across four specific dimensions:
1.  **Layer 1: Base Anchors**: Facts, demographics, and current state.
2.  **Layer 2: Interest Graph**: Hobbies, consumption habits, and active vs. passive interests.
3.  **Layer 3: Interaction Protocol**: Communication style, "landmines" (topics to avoid), and workflow preferences.
4.  **Layer 4: Cognitive Kernel**: Decision logic, core contradictions, and ultimate drivers.

Sources: [MemoryCore/src/core/persona/persona-generator.ts:21-55](), [MemoryCore/src/core/prompts/persona-generation.ts:65-82](), [MemoryCore/scripts/bench-checkpoint-lock.ts:1-13]()

## 3. Data Flow: Scene to Persona

The following diagram illustrates how scene blocks are transformed into a structured persona.

**Persona Synthesis Pipeline**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["SceneExtractor"] -- "writes" --> B["scene_blocks/*.md"]
        C["CheckpointManager"] -- "provides" --> D["last_persona_time"]
        E["PersonaGenerator"]
    end

    subgraph "Natural Language Space"
        F["Changed Scenes"]
        G["Existing persona.md"]
        H["Four-Layer Scan Logic"]
    end

    B --> E
    D --> E
    E --> F
    E -- "reads & strips nav" --> G
    
    E -- "buildPersonaPrompt()" --> I["LLM (CleanContextRunner)"]
    H -. "system prompt" .-> I
    
    I -- "write tool-call" --> J["persona.md (New)"]
    J -- "injectSceneNavigation()" --> K["Final persona.md"]
```
Sources: [MemoryCore/src/core/persona/persona-generator.ts:81-105](), [MemoryCore/src/core/persona/persona-generator.ts:147-157](), [MemoryCore/src/core/prompts/persona-generation.ts:33-46]()

## 4. Profile Synchronization

To maintain consistency across distributed environments (e.g., local OpenClaw and remote TCVDB store), the `ProfileSync` module manages the synchronization of L2 (scenes) and L3 (persona) data. The `ensureL2L3Local` function in `index.ts` is responsible for initiating this synchronization during plugin startup [MemoryCore/index.ts:44]().

### 4.1 Sync Mechanism
*   **Push**: Local updates to `persona.md` or scene blocks are hashed (MD5) and compared against a remote `ProfileBaseline`. If local content differs, it is pushed to the `IMemoryStore` [MemoryCore/src/core/profile/profile-sync.ts:198-205]().
*   **Pull**: Remote changes are pulled into a temporary directory, validated via MD5, and then atomically moved into the local `dataDir` [MemoryCore/src/core/profile/profile-sync.ts:113-125]().
*   **Navigation Refresh**: After a pull, the local `persona.md` has its scene navigation links recalculated to ensure they match the newly pulled local scene blocks [MemoryCore/src/core/profile/profile-sync.ts:47-62]().

**Profile Synchronization Flow**
```mermaid
sequenceDiagram
    participant Local as "Local FileSystem"
    participant Sync as "profile-sync.ts"
    participant Store as "IMemoryStore (Remote)"

    Note over Sync: listLocalProfiles()
    Sync->>Local: Read persona.md & scene_blocks/
    Sync->>Sync: Calculate buildProfileStableId()
    
    alt Push Mode
        Sync->>Store: upsertProfiles(records)
    else Pull Mode
        Sync->>Store: pullProfiles()
        Store-->>Sync: ProfileSyncRecord[]
        Sync->>Local: Atomic rename to dataDir
        Sync->>Sync: refreshPersonaNavigation()
    end
```
Sources: [MemoryCore/src/core/profile/profile-sync.ts:23-28](), [MemoryCore/src/core/profile/profile-sync.ts:64-111](), [MemoryCore/src/core/profile/profile-sync.ts:113-196](), [MemoryCore/index.ts:44]()

## 5. Key Functions and Classes

### PersonaGenerator
*   `generateLocalPersona(triggerReason)`: The main entry point. Orchestrates the full generation flow from reading scenes to calling the LLM and writing the file [MemoryCore/src/core/persona/persona-generator.ts:60-184]().

### PersonaTrigger
*   `shouldGenerate()`: Evaluates the priority-based trigger logic [MemoryCore/src/core/persona/persona-trigger.ts:33-90]().

### Prompt Building
*   `buildPersonaPrompt(params)`: Constructs the `systemPrompt` (instructions) and `userPrompt` (data). It explicitly instructs the LLM to use the `write` or `edit` tools to modify `persona.md` [MemoryCore/src/core/prompts/persona-generation.ts:144-193]().

Sources: [MemoryCore/src/core/persona/persona-generator.ts:21-41](), [MemoryCore/src/core/persona/persona-trigger.ts:22-31](), [MemoryCore/src/core/prompts/persona-generation.ts:1-7]()

---

# Page: Pipeline Scheduling and Lifecycle

# Pipeline Scheduling and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MemoryCore/index.ts](MemoryCore/index.ts)

</details>



The `MemoryPipelineManager` is the central orchestration engine responsible for moving data through the memory pyramid (L0 → L1 → L2 → L3). It manages asynchronous task scheduling, per-session state tracking, and concurrency control to ensure that memory extraction and persona synthesis occur without impacting the real-time performance of the agent turn.

### Core Scheduling Logic

The pipeline operates on three distinct temporal layers, each with its own timing strategy and resource constraints, defined in the `PipelineTriggerConfig` [MemoryCore/src/config.ts:67-82]().

| Layer | Purpose | Timing Strategy | Code Entity |
| :--- | :--- | :--- | :--- |
| **L1** | Extraction & Ingest | Resettable Idle Timer (Debounce) + Threshold | `extractL1Memories` |
| **L2** | Scene Extraction | Downward-only Timer (Windowed) | `SceneExtractor` |
| **L3** | Persona Synthesis | Global Mutex (Concurrency=1) | `PersonaGenerator` |

Sources: [MemoryCore/src/config.ts:67-82](), [MemoryCore/src/core/tdai-core.ts:25-45]()

---

### L1: Resettable Idle Timer and Warmup Logic

The L1 layer processes raw messages captured at L0 into structured memory records. It is triggered by two primary paths:

1.  **Conversation Threshold**: Triggered immediately when the number of rounds in a session reaches `everyNConversations` [MemoryCore/src/config.ts:69-69]().
2.  **Idle Timeout**: A catch-up mechanism that fires if the session remains inactive for `l1IdleTimeoutSeconds` [MemoryCore/src/config.ts:72-73]().

#### Warmup Mode (1→2→4→N)
To ensure new users or sessions see their memories reflected quickly, the pipeline implements an exponential warmup [MemoryCore/src/config.ts:70-71](). Instead of waiting for the default threshold, it starts at 1 and doubles after each successful run until it reaches the configured limit.

**L1 Trigger Flow**
```mermaid
graph TD
    subgraph "L1_Trigger_Logic"
        A["notifyConversation()"] --> B{"Session exists?"}
        B -- "No" --> C["Init warmup_threshold = 1"]
        B -- "Yes" --> D{"conversation_count >= threshold?"}
        D -- "Yes" --> E["Trigger L1 Immediately"]
        D -- "No" --> F["Reset Idle Timer"]
        F --> G["Wait l1IdleTimeoutSeconds"]
        G --> E
        E --> H["threshold = min(threshold * 2, everyNConversations)"]
    end
```

Sources: [MemoryCore/src/config.ts:67-82]()

---

### L2: Downward-only Timer

L2 (Scene Extraction) uses a specialized "downward-only" timer to balance responsiveness with resource conservation. 

- **Downward-only**: The scheduled fire time can be moved earlier (to react to new L1 data) but never later (to preserve the `l2MaxIntervalSeconds` guarantee [MemoryCore/src/config.ts:78-79]()).
- **Session Active Window**: If a session has been inactive longer than `sessionActiveWindowHours` [MemoryCore/src/config.ts:80-81](), the L2 timer is cancelled to prevent polling abandoned sessions.

#### Timer Advancement Logic
When L1 completes, it signals L2 to advance its schedule based on `l2DelayAfterL1Seconds` [MemoryCore/src/config.ts:74-75]() and `l2MinIntervalSeconds` [MemoryCore/src/config.ts:76-77]().

Sources: [MemoryCore/src/config.ts:74-81]()

---

### Pipeline Architecture and Code Entities

The following diagram maps the logical scheduling concepts to the specific classes and functions in the codebase.

**System Entity Mapping**
```mermaid
graph LR
    subgraph "Scheduling_Entities"
        PM["MemoryPipelineManager"] -- "manages" --> MT["ManagedTimer"]
        PM -- "enqueues" --> SQ["SerialQueue"]
    end

    subgraph "Execution_Entities"
        SQ -- "concurrency=1" --> L1R["L1Runner (l1-extractor.ts)"]
        SQ -- "concurrency=1" --> L2R["L2Runner (scene-extractor.ts)"]
        SQ -- "global_mutex" --> L3R["L3Runner (persona-generator.ts)"]
    end

    subgraph "State_Management"
        PM -- "persists" --> CM["CheckpointManager"]
        CM -- "writes" --> CP["recall_checkpoint.json"]
    end

    PM -- "notified by" --> AC["auto-capture.ts (L0)"]
```

Sources: [MemoryCore/src/core/tdai-core.ts:25-60]()

---

### PipelineFactory: Wiring the Runners

The `PipelineFactory` (implemented within the core lifecycle) is the central assembly point that wires together the storage backends, LLM runners, and the scheduling logic. It ensures that the L1/L2/L3 runners are correctly configured with their respective dependencies.

#### Key Responsibilities:
- **Directory Initialization**: The factory handles the creation of base data directories for metadata and storage [MemoryCore/index.ts:42-42]().
- **Instance Configuration**: Uses `InstanceConfigProvider` to resolve VDB and COS settings [MemoryCore/src/core/instance-config-provider.ts:164-170]().
- **Store Initialization**: Manages the `StorePool` to provide per-instance `IMemoryStore` implementations [MemoryCore/src/core/store/store-pool.ts:44-46]().
- **Storage Abstraction**: Creates `StorageBackend` instances for local or remote (COS) data persistence [MemoryCore/index.ts:29-31]().

**Pipeline Initialization Sequence**
```mermaid
sequenceDiagram
    participant App as "index.ts / gateway"
    participant PF as "PipelineFactory"
    participant ICP as "InstanceConfigProvider"
    participant SP as "StorePool"
    participant Core as "TdaiCore"

    App->>PF: initDataDirectories(baseDir)
    App->>Core: new TdaiCore(options)
    Core->>ICP: resolve(instanceId)
    ICP-->>Core: InstanceConfig (VDB + COS)
    Core->>SP: getStore(instanceId)
    SP-->>Core: PooledStore
    Core->>Core: initializePipeline()
```

Sources: [MemoryCore/index.ts:42-42](), [MemoryCore/src/core/tdai-core.ts:25-45](), [MemoryCore/src/core/instance-config-provider.ts:164-170](), [MemoryCore/src/core/store/store-pool.ts:44-46]()

---

### Concurrency and Persistence

The system uses a **Split-State Design** to prevent race conditions between the real-time L0 capture and the background pipeline processing.

- **VDB Isolation**: Multi-tenancy is handled via `InstanceConfigProvider`, which caches VDB connections with a TTL [MemoryCore/src/core/instance-config-provider.ts:118-125]().
- **COS Integration**: Global shared storage with path-prefix isolation defined in `CosConfig` [MemoryCore/src/core/instance-config-provider.ts:12-18]().
- **In-flight Deduplication**: The `InstanceConfigProvider` uses `vdbFetchPromises` to ensure concurrent requests for the same instance configuration do not trigger multiple upstream fetches [MemoryCore/src/core/instance-config-provider.ts:135-140]().
- **Lifecycle Cleanup**: The `LocalMemoryCleaner` ensures that local disk usage remains within limits by purging old L0/L1 logs based on retention policies [MemoryCore/index.ts:39-39](), [MemoryCore/index.ts:115-115]().

Sources: [MemoryCore/index.ts:39-39](), [MemoryCore/src/core/instance-config-provider.ts:1-18](), [MemoryCore/src/core/instance-config-provider.ts:135-140]()

---

# Page: MemoryCore: Memory Recall and Retrieval

# MemoryCore: Memory Recall and Retrieval

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MemoryCore/openclaw-plugin/src/hooks/recall.ts](MemoryCore/openclaw-plugin/src/hooks/recall.ts)

</details>



The Memory Recall and Retrieval system is responsible for closing the loop in the memory lifecycle. It ensures that relevant historical information, structured personas, and scene-based navigation are surfaced and injected into the LLM context at the right moment. This process transforms stored data back into "active" knowledge that the agent can use to maintain continuity across conversations.

The system employs a dual-path approach:
1.  **Passive Auto-Recall**: Automatically retrieves relevant L1 memories, L2 scene maps, and L3 personas before the prompt is built.
2.  **Active Tool-Based Retrieval**: Provides LLM-callable tools (`tdai_memory_search`, `tdai_conversation_search`) for deep-dive queries when auto-recall is insufficient.

### System Architecture: From Storage to Context

The following diagram illustrates how different code entities bridge the gap between stored memory artifacts and the final LLM prompt.

**Memory Retrieval Flow**
```mermaid
graph TD
  subgraph "Natural Language Space"
    UserQuery["User Input Text"]
    SystemPrompt["System Prompt"]
    PersonaMD["persona.md"]
    SceneNav["Scene Navigation"]
    Guide["MEMORY_TOOLS_GUIDE"]
  end

  subgraph "Code Entity Space (Retrieval Logic)"
    PerformRecall["performRecall (recall.ts)"]
    SearchAtomic["searchAtomic (MemoryClient)"]
    ReadCore["readCore (MemoryClient)"]
    ListScenarios["listScenarios (MemoryClient)"]
    L1Search["handleMemorySearch (memory-search.ts)"]
  end

  subgraph "Code Entity Space (Formatting)"
    FormatResult["formatRecallResult (format.ts)"]
  end

  UserQuery --> PerformRecall
  PerformRecall --> SearchAtomic
  PerformRecall --> ReadCore
  PerformRecall --> ListScenarios
  
  SearchAtomic -- "l1Items" --> FormatResult
  ReadCore -- "personaContent" --> FormatResult
  ListScenarios -- "sceneEntries" --> FormatResult

  FormatResult -- "prependContext" --> UserQuery
  FormatResult -- "appendSystemContext" --> SystemPrompt
```
**Sources:** [MemoryCore/openclaw-plugin/src/hooks/recall.ts:29-55]()

---

## [Auto-Recall Hook](#3.1)

The `performRecall` function serves as the primary lifecycle hook triggered during the prompt building phase [MemoryCore/openclaw-plugin/src/hooks/recall.ts:29-33](). It aggregates information from three layers of the memory pyramid using parallel requests to minimize latency [MemoryCore/openclaw-plugin/src/hooks/recall.ts:37-41]():

*   **L1 (Structured Memories)**: Performs a search for atomic memory items based on the user's current query [MemoryCore/openclaw-plugin/src/hooks/recall.ts:38-38]().
*   **L2 (Scene Navigation)**: Lists available scenarios (scenes), allowing the LLM to see a "table of contents" of past context blocks [MemoryCore/openclaw-plugin/src/hooks/recall.ts:40-40]().
*   **L3 (Persona)**: Reads the core persona content to provide a stable behavioral baseline for the agent [MemoryCore/openclaw-plugin/src/hooks/recall.ts:39-39]().

The results are processed by `formatRecallResult` to generate context strings that are either prepended to the user message or appended to the system prompt [MemoryCore/openclaw-plugin/src/hooks/recall.ts:54-54]().

For details, see [Auto-Recall Hook](#3.1).

**Sources:** [MemoryCore/openclaw-plugin/src/hooks/recall.ts:29-55]()

---

## [Search Strategies and Storage Backends](#3.2)

Retrieval is powered by the `MemoryClient` which abstracts the underlying storage complexity [MemoryCore/openclaw-plugin/src/hooks/recall.ts:5-5](). The system supports various search parameters including query strings, result limits, and memory type filtering.

| Strategy Component | Description | Implementation |
| :--- | :--- | :--- |
| **Atomic Search** | Search for structured L1 memory items. | `client.searchAtomic` [MemoryCore/openclaw-plugin/src/hooks/recall.ts:38-38]() |
| **Type Filtering** | Ability to narrow search to specific memory categories. | `type` parameter in search |
| **Scoring** | Relevance ranking of returned memories. | `item.score` formatting |

For details, see [Search Strategies and Storage Backends](#3.2).

**Sources:** [MemoryCore/openclaw-plugin/src/hooks/recall.ts:38-38]()

---

## [Agent-Callable Memory Tools](#3.3)

When automatically recalled context is insufficient, the agent can use specialized tools to perform targeted lookups. The `handleMemorySearch` function implements the logic for the `tdai_memory_search` tool.

**Search Tool Interaction Map**
```mermaid
graph LR
  Agent["LLM Agent"]
  MemTool["tdai_memory_search"]
  MemClient["MemoryClient (v3 SDK)"]
  L1Store[("L1 Store: Atomic Memories")]

  Agent -- "handleMemorySearch" --> MemTool
  MemTool -- "searchAtomic" --> MemClient
  MemClient -- "Query" --> L1Store
```
**Sources:** [MemoryCore/openclaw-plugin/src/hooks/recall.ts:5-5]()

*   **`tdai_memory_search`**: Optimized for finding specific facts or historical event nodes stored in the L1 layer. It returns formatted text blocks containing the memory content, type, and relevance score.
*   **Error Handling**: The tool includes robust error handling to inform the agent if a search fails or returns no results, preventing the agent from hallucinating based on empty data.

For details, see [Agent-Callable Memory Tools](#3.3).

**Sources:** [MemoryCore/openclaw-plugin/src/hooks/recall.ts:5-5]()

---

# Page: Auto-Recall Hook

# Auto-Recall Hook

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MemoryCore/openclaw-plugin/src/format.ts](MemoryCore/openclaw-plugin/src/format.ts)
- [MemoryCore/openclaw-plugin/src/hooks/recall.ts](MemoryCore/openclaw-plugin/src/hooks/recall.ts)

</details>



The **Auto-Recall Hook** is a critical lifecycle component responsible for retrieving and injecting relevant long-term memories (L1), user personas (L3), and scene navigation maps (L2) into the agent's context window before a prompt is finalized. It ensures the agent has access to historical context and structured knowledge without manual tool invocation for every turn.

## Overview and Lifecycle

The auto-recall process is triggered during the `before_prompt_build` lifecycle phase. It operates as a high-performance retrieval pipeline that must complete within a strict timeout to avoid blocking the user experience. In the OpenClaw plugin implementation, `performRecall` coordinates parallel requests for L1, L2, and L3 data [MemoryCore/openclaw-plugin/src/hooks/recall.ts:37-41]().

### Data Flow: Natural Language to Code Entity

The following diagram illustrates how a user's natural language input triggers the recall system and interacts with specific code entities.

**Recall Trigger and Data Flow**
```mermaid
graph TD
    User["User Input (Natural Language)"] --> Hook["before_prompt_build Hook"]
    Hook --> PR["performRecall() (recall.ts)"]
    
    subgraph "SDK Parallel Execution"
        PR --> S1["MemoryClient.searchAtomic()"]
        PR --> S2["MemoryClient.readCore()"]
        PR --> S3["MemoryClient.listScenarios()"]
    end

    subgraph "MemoryCore Gateway"
        S1 --> Strat{"Strategy Selector"}
        Strat -- "keyword" --> FTS["IMemoryStore.searchL1Fts()"]
        Strat -- "embedding" --> VEC["IMemoryStore.searchL1Vector()"]
        Strat -- "hybrid" --> RRF["RRF Fusion Logic"]
        
        S2 --> L3["Persona Fetch (persona.md)"]
        S3 --> L2["Scene Index Fetch"]
    end

    PR --> FRR["formatRecallResult()"]
    FRR --> Result["RecallResult"]
    Result --> Pre["prependContext (L1 Memories)"]
    Result --> App["appendSystemContext (L3 + L2 + Tools Guide)"]
```
Sources: [MemoryCore/openclaw-plugin/src/hooks/recall.ts:29-55](), [MemoryCore/openclaw-plugin/src/format.ts:1-10]()

## Multi-Strategy Search

The system supports three primary search strategies for L1 memories, typically delegated to the `searchAtomic` method of the `MemoryClient`. The specific implementation of these strategies (FTS5, embedding, hybrid RRF) is handled by the MemoryCore service, as detailed in [3.2. Search Strategies and Storage Backends]().

1.  **Keyword (FTS5)**: Uses SQLite's FTS5 `bm25` scoring. It is effective for exact matches of names, technical terms, or specific dates.
2.  **Embedding (Vector)**: Uses semantic similarity. It captures meaning even when keywords do not match.
3.  **Hybrid (RRF)**: Combines both keyword and embedding results using **Reciprocal Rank Fusion (RRF)** to provide a balanced result set.

Sources: [MemoryCore/openclaw-plugin/src/hooks/recall.ts:38]()

## Recall Budget Enforcement

To prevent context window overflow, the system enforces limits on recalled content. During the `performRecall` flow, the `maxResults` option limits the number of L1 items retrieved from the store [MemoryCore/openclaw-plugin/src/hooks/recall.ts:19-20]().

The `formatL1Memories` function then formats these items into a readable list, including a `typeTag` (e.g., `[task]`, `[observation]`) and optionally a `score` [MemoryCore/openclaw-plugin/src/format.ts:41-60]().

Sources: [MemoryCore/openclaw-plugin/src/hooks/recall.ts:38](), [MemoryCore/openclaw-plugin/src/format.ts:41-60]()

## Context Splitting and Prompt Caching

The `RecallResult` separates content into two distinct blocks to optimize for **Prompt Caching** (e.g., Anthropic Prompt Caching or OpenAI Cached Prefixes) [MemoryCore/openclaw-plugin/src/hooks/recall.ts:24-27]():

*   `prependContext`: Contains dynamic L1 memories retrieved specifically for the current query. This is highly volatile and changes per turn [MemoryCore/openclaw-plugin/src/format.ts:41-60]().
*   `appendSystemContext`: Contains the L3 User Persona (from `readCore`), L2 Scene Navigation (from `listScenarios`), and the `MEMORY_TOOLS_GUIDE`. This content is relatively stable across a session, making it a prime candidate for system-level caching [MemoryCore/openclaw-plugin/src/format.ts:64-95]().

The `formatRecallResult` function orchestrates this splitting and formatting [MemoryCore/openclaw-plugin/src/format.ts:100-108]().

Sources: [MemoryCore/openclaw-plugin/src/hooks/recall.ts:24-27](), [MemoryCore/openclaw-plugin/src/format.ts:41-108]()

## Implementation Detail: Parallel Recall

The `performRecall` function uses `Promise.allSettled` to fetch different layers of the memory pyramid simultaneously. This ensures that a failure in L3 (Persona) or L2 (Scenes) does not block the return of L1 (Search) results [MemoryCore/openclaw-plugin/src/hooks/recall.ts:37-46]().

**Entity Relationship: Plugin to SDK**
```mermaid
classDiagram
    class MemoryClient {
        <<SDK>>
        +searchAtomic(params)
        +readCore()
        +listScenarios(params)
    }
    class performRecall {
        <<Hook Function>>
        +query: string
        +maxResults: number
    }
    class RecallResult {
        <<Output>>
        +prependContext: string
        +appendSystemContext: string
    }
    class formatRecallResult {
        <<Formatter>>
        +l1Items: L1Item[]
        +persona: string
        +scenes: SceneEntry[]
    }

    performRecall ..> MemoryClient : parallel calls
    performRecall --> formatRecallResult : formats results
    formatRecallResult --> RecallResult : returns formatted
```
Sources: [MemoryCore/openclaw-plugin/src/hooks/recall.ts:29-55](), [MemoryCore/openclaw-plugin/src/format.ts:100-108]()

## Memory Line Formatting

The `formatL1Memories` function is responsible for structuring the recalled L1 items into a human-readable format for injection into the prompt. Each L1 item is presented as a list item within `<relevant-memories>` XML tags, optionally prefixed with a `typeTag` [MemoryCore/openclaw-plugin/src/format.ts:41-60]().

Similarly, `formatSystemContext` constructs the stable part of the system prompt, including the user persona (if available), a "Scene Navigation" section listing L2 scene paths, and the `MEMORY_TOOLS_GUIDE` [MemoryCore/openclaw-plugin/src/format.ts:64-95](). The `MEMORY_TOOLS_GUIDE` provides instructions to the agent on how to use `tdai_memory_search`, `tdai_conversation_search`, and `tdai_read_file` tools, along with call limits [MemoryCore/openclaw-plugin/src/format.ts:25-38]().

Sources: [MemoryCore/openclaw-plugin/src/format.ts:41-95](), [MemoryCore/openclaw-plugin/src/format.ts:25-38]()

---

# Page: Search Strategies and Storage Backends

# Search Strategies and Storage Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MemoryCore/scripts/db/mongodb-init.js](MemoryCore/scripts/db/mongodb-init.js)
- [MemoryCore/scripts/db/sqlite-init.sql](MemoryCore/scripts/db/sqlite-init.sql)
- [MemoryCore/scripts/measure-mongo-fts-latency.ts](MemoryCore/scripts/measure-mongo-fts-latency.ts)
- [MemoryCore/scripts/probe-vdb-capacity.ts](MemoryCore/scripts/probe-vdb-capacity.ts)

</details>



This page details the storage abstraction layer and the specific search implementations used to retrieve memories in the TencentDB Agent Memory system. The architecture is designed to be backend-agnostic, allowing the system to scale from local SQLite storage to cloud-native Vector Databases like Tencent Cloud VectorDB (TCVDB).

## Storage Abstraction: IMemoryStore

All memory storage and retrieval operations are mediated through the `IMemoryStore` interface. This ensures that the upper-layer memory pipeline and recall hooks do not depend on specific database implementations. The system uses an abstraction layer to decouple the core logic from vendor-specific storage.

### Metadata and Instance Isolation
The system supports multi-tenancy and instance isolation. Metadata for teams, agents, and users is stored in a structured SQLite schema or MongoDB.
*   **User Management**: Handled via the `meta_users` and `meta_user_keys` tables [MemoryCore/scripts/db/sqlite-init.sql:14-48](). For MongoDB, similar collections are indexed [MemoryCore/scripts/db/mongodb-init.js:12-30]().
*   **Asset Isolation**: Assets like memories and skills are linked to specific teams and agents via `meta_assets` [MemoryCore/scripts/db/sqlite-init.sql:148-168](). MongoDB also uses a `meta_assets` collection [MemoryCore/scripts/db/mongodb-init.js:73-76]().
*   **Permissions**: Access control is enforced through the `meta_asset_acl` table [MemoryCore/scripts/db/sqlite-init.sql:186-196](). MongoDB has a corresponding `meta_asset_acl` collection [MemoryCore/scripts/db/mongodb-init.js:81-88]().

### Key Capabilities
The store defines its features through a capability interface, allowing the system to gracefully degrade (e.g., falling back to keyword search if the embedding service is unavailable). The `MigrationTargetStore` interface defines the core requirements for any backend capable of receiving migrated data [MemoryCore/scripts/migrate-sqlite-to-tcvdb/sqlite-to-tcvdb.ts:113-125]().

| Capability | Description |
| :--- | :--- |
| `vectorSearch` | Supports dense vector similarity (cosine) search. |
| `ftsSearch` | Supports Full-Text Search (keyword-based). |
| `nativeHybridSearch` | Supports server-side fusion of vector and keyword results. |
| `sparseVectors` | Supports BM25 sparse vector encoding for hybrid retrieval. |

**Sources:** `[MemoryCore/scripts/migrate-sqlite-to-tcvdb/sqlite-to-tcvdb.ts:113-125]()`, `[MemoryCore/scripts/db/sqlite-init.sql:1-196]()`, `[MemoryCore/scripts/db/mongodb-init.js:1-101]()`

---

## Storage Backends

### SQLite Backend (`VectorStore`)
The default backend for local deployments. It utilizes the `sqlite-vec` extension for vector operations and the built-in `FTS5` module for keyword search.

*   **Schema Design**: It maintains layers of data. `l1_records` stores structured memories, while `l1_vec` (a `vec0` virtual table) stores their corresponding embeddings.
*   **Data Integrity**: Implements `upsertL1` and `upsertL0` methods to handle record persistence and embedding storage.
*   **Migration Support**: The `VectorStore` serves as the primary source for migrations to cloud backends [MemoryCore/scripts/migrate-sqlite-to-tcvdb/sqlite-to-tcvdb.ts:7-8]().

### MongoDB Backend (`MongoMemoryStore`)
Supports MongoDB as a backend, primarily for metadata and potentially for memory storage.
*   **Indexing**: The `mongodb-init.js` script defines various indexes for collections like `meta_users`, `meta_teams`, `meta_agents`, `meta_tasks`, and `meta_assets` to optimize query performance [MemoryCore/scripts/db/mongodb-init.js:12-88]().
*   **FTS Latency Measurement**: A diagnostic script `measure-mongo-fts-latency.ts` exists to measure the latency between writing a record and it becoming searchable via MongoDB's `$search` (BM25) functionality [MemoryCore/scripts/measure-mongo-fts-latency.ts:1-79](). This script inserts records and polls until they are visible, providing p50, p90, and max latencies [MemoryCore/scripts/measure-mongo-fts-latency.ts:57-71]().

### TCVDB Backend (`TcvdbMemoryStore`)
Designed for high-concurrency and large-scale memory storage using Tencent Cloud VectorDB.

*   **Collection Structure**: Creates distinct collections for different memory layers, typically following the naming convention `<db>_l1_memories`, `<db>_l0_conversations`, and `<db>_profiles`.
*   **Batch Operations**: Supports high-performance batch writes via `upsertL1Batch` and `upsertL0Batch` to minimize network roundtrips during large-scale ingestion or migration [MemoryCore/scripts/migrate-sqlite-to-tcvdb/sqlite-to-tcvdb.ts:119-120]().
*   **Capacity Management**: The system includes diagnostic scripts to monitor VDB collection limits (1500 per instance) and identify reclaimable test databases [MemoryCore/scripts/probe-vdb-capacity.ts:4-8](), [MemoryCore/scripts/probe-vdb-reclaimable.ts:6-15](). The `probe-vdb-capacity.ts` script lists databases and their collection counts, reporting total collections and remaining capacity [MemoryCore/scripts/probe-vdb-capacity.ts:34-52]().

**Sources:** `[MemoryCore/scripts/migrate-sqlite-to-tcvdb/sqlite-to-tcvdb.ts:7-9]()`, `[MemoryCore/scripts/migrate-sqlite-to-tcvdb/sqlite-to-tcvdb.ts:52-61]()`, `[MemoryCore/scripts/probe-vdb-capacity.ts:1-63]()`, `[MemoryCore/scripts/probe-vdb-reclaimable.ts:1-104]()`, `[MemoryCore/scripts/db/mongodb-init.js:1-101]()`, `[MemoryCore/scripts/measure-mongo-fts-latency.ts:1-79]()`

---

## Search Strategies and Tools

The system exposes search capabilities to both the internal recall pipeline and directly to the LLM via specialized tools.

### Agent-Callable Search Tools
Two primary tools allow the agent to perform targeted retrieval:
1.  **`tdai_memory_search`**: Calls `handleMemorySearch` which delegates to the SDK's `searchAtomic`. It allows filtering by memory `type` and `limit` [MemoryCore/openclaw-plugin/src/tools/memory-search.ts:12-50]().
2.  **`tdai_conversation_search`**: Calls `handleConversationSearch` which delegates to the SDK's `searchConversation`. It supports searching raw L0 dialogue history, optionally scoped to a specific `session_key` [MemoryCore/openclaw-plugin/src/tools/conversation-search.ts:12-57]().

### Hybrid RRF Fusion
When both vector and keyword search are available, the system performs a hybrid retrieval. It fetches the top $K$ results from both methods and fuses them using the Reciprocal Rank Fusion (RRF) algorithm. This ensures that a memory record that ranks highly in either semantic similarity or exact keyword matching is prioritized.

### BM25 Sparse Encoding
For TCVDB hybrid search, the system generates sparse vectors.
*   **Local Encoder**: `createBM25Encoder` provides local tokenization and weight calculation [MemoryCore/scripts/migrate-sqlite-to-tcvdb/sqlite-to-tcvdb.ts:6-6]().
*   **Language Support**: Supports both English (`en`) and Chinese (`zh`) segmentation for BM25 [MemoryCore/scripts/migrate-sqlite-to-tcvdb/sqlite-to-tcvdb.ts:48-49]().

**Sources:** `[MemoryCore/openclaw-plugin/src/tools/memory-search.ts:12-50]()`, `[MemoryCore/openclaw-plugin/src/tools/conversation-search.ts:12-57]()`, `[MemoryCore/scripts/migrate-sqlite-to-tcvdb/sqlite-to-tcvdb.ts:6-9]()`, `[MemoryCore/scripts/migrate-sqlite-to-tcvdb/sqlite-to-tcvdb.ts:48-49]()`

---

## System Integration Diagrams

### Store and Tool Mapping
This diagram bridges the Natural Language concepts to the specific Code Entities responsible for storage and tool-based retrieval.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["'Search my past memories about Python'"]
        ConvQuery["'What did we talk about yesterday?'"]
        CloudDB["Tencent Cloud VectorDB"]
        LocalDB["SQLite Database"]
        MongoDb["MongoDB Database"]
    end

    subgraph "Code Entity Space (MemoryCore)"
        TMS["handleMemorySearch()"]
        TCS["handleConversationSearch()"]
        SDK["MemoryClient (SDK)"]
        TCM["TcvdbMemoryStore"]
        VS["VectorStore (SQLite)"]
        MMS["MongoMemoryStore"]
        META_SQL["sqlite-init.sql (Metadata)"]
        META_MONGO["mongodb-init.js (Metadata)"]
    end

    UserQuery --> TMS
    ConvQuery --> TCS
    TMS --> SDK
    TCS --> SDK
    SDK -- "tcvdb" --> TCM
    SDK -- "sqlite" --> VS
    SDK -- "mongodb" --> MMS
    TCM -.-> CloudDB
    VS -.-> LocalDB
    VS -.-> META_SQL
    MMS -.-> MongoDb
    MMS -.-> META_MONGO
```
**Sources:** `[MemoryCore/openclaw-plugin/src/tools/memory-search.ts:12-25]()`, `[MemoryCore/openclaw-plugin/src/tools/conversation-search.ts:12-25]()`, `[MemoryCore/scripts/migrate-sqlite-to-tcvdb/sqlite-to-tcvdb.ts:7-8]()`, `[MemoryCore/scripts/db/sqlite-init.sql:1-10]()`, `[MemoryCore/scripts/db/mongodb-init.js:1-101]()`

### Data Flow: Migration and Maintenance
This diagram illustrates the flow of data between backends using migration and maintenance utilities.

```mermaid
graph LR
    subgraph "Source: Local"
        SQL["VectorStore (SQLite)"]
        DB_SQL["sqlite-init.sql Schema"]
    end

    subgraph "Source: MongoDB"
        MONGO["MongoMemoryStore"]
        DB_MONGO["mongodb-init.js Schema"]
    end

    subgraph "Migration Logic"
        MIG["sqlite-to-tcvdb.ts"]
        BM2["createBM25Encoder()"]
    end

    subgraph "Target: Cloud"
        TCV["TcvdbMemoryStore"]
    end

    subgraph "Maintenance Tools"
        PROBE_VDB["probe-vdb-capacity.ts"]
        CLEAN_VDB["cleanup-vdb-test-dbs.ts"]
        PROBE_MONGO["measure-mongo-fts-latency.ts"]
    end

    SQL --> MIG
    DB_SQL -.-> SQL
    BM2 --> MIG
    MIG --> TCV
    TCV -.-> PROBE_VDB
    PROBE_VDB -.-> CLEAN_VDB
    CLEAN_VDB -.-> TCV
    MONGO -.-> PROBE_MONGO
    DB_MONGO -.-> MONGO
```
**Sources:** `[MemoryCore/scripts/migrate-sqlite-to-tcvdb/sqlite-to-tcvdb.ts:1-20]()`, `[MemoryCore/scripts/probe-vdb-capacity.ts:1-20]()`, `[MemoryCore/scripts/cleanup-vdb-test-dbs.ts:1-18]()`, `[MemoryCore/scripts/db/sqlite-init.sql:1-10]()`, `[MemoryCore/scripts/db/mongodb-init.js:1-101]()`, `[MemoryCore/scripts/measure-mongo-fts-latency.ts:1-79]()`

---

## Data Migration and Portability

The system provides robust tools for moving data between backends:
*   **`sqlite-to-tcvdb.ts`**: A comprehensive migration script that supports migrating L0, L1, L2, and L3 layers. It handles batch upserts, BM25 encoding during migration, and automatic manifest/config updates to switch the active backend [MemoryCore/scripts/migrate-sqlite-to-tcvdb/sqlite-to-tcvdb.ts:19-62]().
*   **`cleanup-vdb-test-dbs.ts`**: A safety-first script to reclaim space by deleting automated test databases (prefixed with `memory-tdai-test-`) while protecting production and development environments [MemoryCore/scripts/cleanup-vdb-test-dbs.ts:7-17]().
*   **`TcvdbClient`**: A low-level client used by both the storage backend and maintenance scripts to interact with the TCVDB REST API for database and collection management [MemoryCore/scripts/cleanup-vdb-test-dbs.ts:18-18](), [MemoryCore/scripts/probe-vdb-capacity.ts:10-10]().

**Sources:** `[MemoryCore/scripts/migrate-sqlite-to-tcvdb/sqlite-to-tcvdb.ts:19-62]()`, `[MemoryCore/scripts/cleanup-vdb-test-dbs.ts:1-109]()`, `[MemoryCore/scripts/probe-vdb-capacity.ts:1-68]()`

---

# Page: Agent-Callable Memory Tools

# Agent-Callable Memory Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MemoryCore/openclaw-plugin/src/tools/conversation-search.ts](MemoryCore/openclaw-plugin/src/tools/conversation-search.ts)
- [MemoryCore/openclaw-plugin/src/tools/memory-search.ts](MemoryCore/openclaw-plugin/src/tools/memory-search.ts)
- [MemoryCore/openclaw-plugin/src/tools/read-cos.ts](MemoryCore/openclaw-plugin/src/tools/read-cos.ts)

</details>



This page documents the LLM-invocable tools provided by the TencentDB Agent Memory plugin. These tools allow an agent to actively retrieve information from the multi-layer memory store when the automatically recalled context is insufficient.

## Overview

While the **Auto-Recall Hook** automatically injects high-relevance memories into the prompt, it is constrained by token budgets and fixed search strategies. To handle complex queries, the system provides three specialized tools:

1.  `tdai_memory_search`: Searches **L1 (Structured)** memories. Ideal for facts, preferences, and key events.
2.  `tdai_conversation_search`: Searches **L0 (Raw)** dialogue. Ideal for verifying exact quotes or timeline details.
3.  `tdai_read_cos`: Reads memory pipeline artifacts (such as `persona.md` or `scene_blocks/*.md`) directly from storage.

### The Memory Tools Guide
To ensure the LLM knows how and when to use these tools, a `MEMORY_TOOLS_GUIDE` is injected into the system prompt. This guide instructs the agent on the specific use cases for each tool and imposes a strict limit of **3 total calls per turn** to prevent infinite search loops.

---

## Tool 1: tdai_memory_search (L1)

The `tdai_memory_search` tool queries the structured memory layer. It delegates execution to the `handleMemorySearch` function [MemoryCore/openclaw-plugin/src/tools/memory-search.ts:12-16]().

### Input Schema
| Parameter | Type | Description |
| :--- | :--- | :--- |
| `query` | `string` | The semantic search query or keywords. |
| `limit` | `number` | Max results to return (default is 5) [MemoryCore/openclaw-plugin/src/tools/memory-search.ts:17-17](). |
| `type` | `string?` | (Optional) Filter by memory category (e.g., "preference", "event") [MemoryCore/openclaw-plugin/src/tools/memory-search.ts:17-17](). |

### Implementation and Data Flow
The tool uses a `MemoryClient` to invoke `searchAtomic` [MemoryCore/openclaw-plugin/src/tools/memory-search.ts:25-25]().

1.  **Validation**: Ensures the query is not empty [MemoryCore/openclaw-plugin/src/tools/memory-search.ts:19-21]().
2.  **SDK Delegation**: Calls the V3 SDK `searchAtomic` method with the provided query, limit, and type filter [MemoryCore/openclaw-plugin/src/tools/memory-search.ts:25-25]().
3.  **Formatting**: The results are formatted into a human-readable list for the LLM, including the memory type and relevance score [MemoryCore/openclaw-plugin/src/tools/memory-search.ts:33-39]().

**Sources:** [MemoryCore/openclaw-plugin/src/tools/memory-search.ts:1-50]()

---

## Tool 2: tdai_conversation_search (L0)

The `tdai_conversation_search` tool allows agents to "look back" at raw message history. It is implemented in `handleConversationSearch` [MemoryCore/openclaw-plugin/src/tools/conversation-search.ts:12-16]().

### Input Schema
| Parameter | Type | Description |
| :--- | :--- | :--- |
| `query` | `string` | The search query for the raw message text. |
| `limit` | `number` | Max messages to return (default is 5) [MemoryCore/openclaw-plugin/src/tools/conversation-search.ts:17-17](). |
| `session_key`| `string?` | (Optional) Restrict search to a specific session ID [MemoryCore/openclaw-plugin/src/tools/conversation-search.ts:17-17](). |

### Implementation Details
The tool utilizes `client.searchConversation` to perform retrieval [MemoryCore/openclaw-plugin/src/tools/conversation-search.ts:25-29]().

1.  **Metadata Inclusion**: The tool returns the role (e.g., user/assistant), timestamp, and relevance score for every matching message [MemoryCore/openclaw-plugin/src/tools/conversation-search.ts:38-46]().
2.  **Error Handling**: If no messages match, it returns a clear "No matching conversation messages found" message to prevent agent confusion [MemoryCore/openclaw-plugin/src/tools/conversation-search.ts:33-35]().

**Sources:** [MemoryCore/openclaw-plugin/src/tools/conversation-search.ts:1-57]()

---

## Tool 3: tdai_read_cos (Direct Storage Access)

The `tdai_read_cos` tool allows agents to read specific memory artifacts by their relative paths. This is particularly useful for reading the full synthesized `persona.md` or detailed scene descriptions. It is implemented in `handleReadCos` [MemoryCore/openclaw-plugin/src/tools/read-cos.ts:14-18]().

### Input Schema
| Parameter | Type | Description |
| :--- | :--- | :--- |
| `path` | `string` | Relative path to the file (e.g., `persona.md`, `scene_blocks/123.md`) [MemoryCore/openclaw-plugin/src/tools/read-cos.ts:19-19](). |

### Implementation Details
The tool uses a `MemoryFileReader` which performs a POST to `/v2/cos/secret` to obtain STS credentials for direct storage access [MemoryCore/openclaw-plugin/src/tools/read-cos.ts:2-5]().

1.  **Security**: Rejects any path containing `..` or starting with `/` to prevent directory traversal [MemoryCore/openclaw-plugin/src/tools/read-cos.ts:25-29]().
2.  **Execution**: Calls `reader.read(path)` and returns the raw file content [MemoryCore/openclaw-plugin/src/tools/read-cos.ts:32-34]().

**Sources:** [MemoryCore/openclaw-plugin/src/tools/read-cos.ts:1-40]()

---

## Architecture: Natural Language to Code Entity Space

### Tool Execution Logic
This diagram shows how a tool call is processed from the LLM request down to the SDK and storage layer.

"Tool Execution Flow"
```mermaid
graph TD
    subgraph "Natural Language Space (LLM)"
        A["LLM Tool Call"] -- "tdai_memory_search(query, type)" --> B["Agent/Plugin Logic"]
    end

    subgraph "Code Entity Space (MemoryCore Plugin)"
        B --> C["handleMemorySearch() [memory-search.ts]"]
        B --> D["handleConversationSearch() [conversation-search.ts]"]
        B --> E["handleReadCos() [read-cos.ts]"]
        
        C --> F["MemoryClient.searchAtomic()"]
        D --> G["MemoryClient.searchConversation()"]
        E --> H["MemoryFileReader.read()"]
    end

    subgraph "Storage Space (V3 API / COS)"
        F -- "POST /v3/memory/atomic/search" --> I["MemoryCore Service"]
        G -- "POST /v3/memory/conversation/search" --> I
        H -- "POST /v2/cos/secret + GET" --> J["Cloud Object Storage"]
    end
```
**Sources:** [MemoryCore/openclaw-plugin/src/tools/memory-search.ts:25-25](), [MemoryCore/openclaw-plugin/src/tools/conversation-search.ts:25-29](), [MemoryCore/openclaw-plugin/src/tools/read-cos.ts:32-32]()

### Memory Retrieval Hierarchy
This diagram maps the tools to the specific memory pyramid layers and storage artifacts they target.

"Tool to Layer Mapping"
```mermaid
graph LR
    subgraph "Agent Tools"
        T1["tdai_memory_search"]
        T2["tdai_conversation_search"]
        T3["tdai_read_cos"]
    end

    subgraph "SDK Entities"
        M1["MemoryClient"]
        M2["MemoryFileReader"]
    end

    subgraph "Data Targets"
        L0["L0: Raw Dialogue"]
        L1["L1: Structured Memories"]
        L2L3["L2/L3: Persona & Scenes (Files)"]
    end

    T1 --> M1 --> L1
    T2 --> M1 --> L0
    T3 --> M2 --> L2L3
```
**Sources:** [MemoryCore/openclaw-plugin/src/tools/memory-search.ts:5-5](), [MemoryCore/openclaw-plugin/src/tools/conversation-search.ts:5-5](), [MemoryCore/openclaw-plugin/src/tools/read-cos.ts:7-7]()

---

## Response Formatting

The tools return formatted text to the agent, providing context and metadata:

### Example L1 Memory Search Result
```text
Found 2 matching memories:

- **[preference]** (score: 0.980)
  User prefers using TypeScript for all new backend modules.

- **[event]** (score: 0.850)
  User successfully deployed the migration script on 2023-11-01.
```

### Example L0 Conversation Search Result
```text
Found 1 matching message(s):

---
**[user]** [2023-11-01 10:00:00] (score: 0.995)

Please set the database timeout to 30 seconds.
```

**Sources:** [MemoryCore/openclaw-plugin/src/tools/memory-search.ts:33-44](), [MemoryCore/openclaw-plugin/src/tools/conversation-search.ts:37-51]()

---

# Page: MemoryCore: Skill System

# MemoryCore: Skill System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MemoryCore/SKILL.md](MemoryCore/SKILL.md)

</details>



The Skill system in MemoryCore provides a mechanism for capturing successful task executions as reusable **Standard Procedures (SOPs)**. Unlike Chat Memory (L0-L3), which focuses on episodic and declarative information, the Skill system focuses on procedural knowledge—identifying "how" a task was solved so that future agents can replicate the success [MemoryCore/SKILL.md:7-15]().

Skills are versioned, permission-controlled, and can include both structured metadata and binary resource attachments. They are stored in a specialized Skill Store that supports full-text search and vector retrieval.

### System Overview

The Skill system operates through an asynchronous pipeline that analyzes conversation transcripts to extract procedural patterns. Once extracted, skills enter a managed lifecycle where they can be refined, versioned, and shared across teams.

#### Relationship between Natural Language and Code Entities

The following diagram illustrates how high-level Skill concepts map to specific classes and files within the `MemoryCore` service.

**Skill Concept to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        SOP["Standard Operating Procedure (Skill)"]
        Extraction["Skill Extraction Pipeline"]
        Storage["Skill Lifecycle & Storage"]
    end

    subgraph "Code Entity Space"
        SkillCore["SkillCore Class"]
        SkillExtractor["SkillExtractor Class"]
        SkillStore["ISkillStore Interface"]
        Worker["SkillConversationExtractWorker"]
    end

    SOP --> SkillCore
    Extraction --> SkillExtractor
    Extraction --> Worker
    Storage --> SkillStore

    style SOP stroke-dasharray: 5 5
    style Extraction stroke-dasharray: 5 5
    style Storage stroke-dasharray: 5 5
```
Sources: [MemoryCore/SKILL.md:7-15]()

---

### Skill Extraction Pipeline

The extraction pipeline is responsible for identifying reusable patterns from raw `L0` conversation data. This process is managed by the `SkillExtractor` and executed asynchronously to avoid blocking the main agent loop.

*   **Triggering**: Conversations are added to a processing queue via the `SkillConversationExtractWorker`.
*   **Analysis**: The `SkillExtractor` uses an LLM to analyze transcripts. It applies head-tail truncation to focus on relevant context while staying within token limits.
*   **Tooling**: The extractor utilizes `SkillTools` to perform operations such as `create`, `update`, `patch`, and `delete` on the skill repository based on the conversation outcome.

For details on the extraction logic and queue architecture, see **[Skill Extraction Pipeline](#4.1)**.

Sources: [MemoryCore/SKILL.md:90-95]()

---

### Skill Lifecycle and Storage

Once a skill is identified, it is managed by `SkillCore`. The system enforces strict multi-tenancy and versioning to ensure that procedures are reliable and traceable.

*   **Write Actions**: Supports `create`, `update`, `patch`, `delete`, `writeFiles` (for attachments), and `removeFiles`.
*   **Read Actions**: Provides `get`, `list`, `search`, and `listVersions` for retrieval.
*   **Versioning**: All changes are recorded in an append-only history, allowing agents to refer to specific iterations of an SOP.
*   **Permissions**: `SkillPermission` checks ensure that only authorized users or teams can modify or access specific skills (`assertOwner`, `assertTeamMatch`).
*   **Storage Backends**: Skills are persisted using either `SQLite` (with FTS5 support) or `TCVDB` for high-scale vector search.

For details on storage implementation and version control, see **[Skill Lifecycle and Storage](#4.2)**.

Sources: [MemoryCore/SKILL.md:109]()

---

### Data Architecture

The Skill system maintains its own data structure separate from the standard memory layers, though it resides within the same base data directory (typically `~/.openclaw/state/memory-tdai/` in OpenClaw environments [MemoryCore/SKILL.md:156-156]()).

**Skill Storage Hierarchy**
```mermaid
graph TD
    DataDir["Data Directory (~/.openclaw/state/memory-tdai/)"]
    
    subgraph "Skill Subsystem"
        SkillsDB["vectors.db (SQLite/FTS5)"]
        Resources["SkillResourceStore (Binary Files)"]
        Meta[".metadata/skill_index.json"]
    end

    DataDir --> SkillsDB
    DataDir --> Resources
    DataDir --> Meta

    subgraph "Code Components"
        SkillCore_C["SkillCore"]
        Store_C["SQLiteSkillStore"]
    end

    SkillCore_C --> Store_C
    Store_C --> SkillsDB
```
Sources: [MemoryCore/SKILL.md:156-157]()

### Diagnostic and Migration Tools

The Skill system includes built-in diagnostics for troubleshooting extraction and recall issues.

| Tool / Resource | Purpose | File Reference |
| :--- | :--- | :--- |
| **Setup Skill** | Standard workflow for installing and validating the plugin in OpenClaw environments. | [MemoryCore/SKILL.md:7-15]() |

*   **Setup**: The `memory-tencentdb` plugin supports zero-config startup but can be tuned via `recall`, `extraction`, and `embedding` configuration blocks [MemoryCore/SKILL.md:66-79]().

Sources: [MemoryCore/SKILL.md:1-201]()

---

# Page: Skill Extraction Pipeline

# Skill Extraction Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MemoryCore/SKILL.md](MemoryCore/SKILL.md)
- [MemoryCore/scripts/ci/check-skill-queue-isolation.sh](MemoryCore/scripts/ci/check-skill-queue-isolation.sh)

</details>



The **Skill Extraction Pipeline** is a specialized subsystem within `MemoryCore` designed to identify, extract, and formalize **Standard Operating Procedures (SOPs)** from raw agent-user conversations. While the standard memory pipeline (L0–L3) focuses on "what happened" (facts and state), the Skill system focuses on "how to do it" (reusable logic and tool-use patterns).

## Overview

The pipeline operates asynchronously to minimize latency during active dialogue. It captures successful task executions and uses an LLM-based extraction process to generate structured `Skill` entities, which include descriptions, triggers, and executable steps [MemoryCore/SKILL.md:7-9]().

### Key Components
- **`SkillExtractor`**: The core logic class that analyzes transcripts and identifies potential skills.
- **`SkillConversationExtractWorker`**: An asynchronous worker that processes a queue of conversation segments to extract skills without blocking the main agent loop [MemoryCore/scripts/ci/check-skill-queue-isolation.sh:4-15]().
- **`ExtractorRunner`**: An interface defining how the extraction logic is executed, typically utilizing an LLM [MemoryCore/SKILL.md:94]().
- **`SkillTools`**: A set of internal tools used by the extractor to persist identified skills (create, update, patch, delete) [MemoryCore/SKILL.md:42-53]().

Sources:
- [MemoryCore/SKILL.md:7-9]()
- [MemoryCore/SKILL.md:42-53]()
- [MemoryCore/SKILL.md:94]()
- [MemoryCore/scripts/ci/check-skill-queue-isolation.sh:4-15]()

---

## Data Flow: Conversation to Skill

The lifecycle of a skill extraction begins when a conversation turn is completed and ends with a structured skill stored in the `SkillStore`.

### 1. Conversation Queuing
When an agent turn finishes, the `TdaiCore` facade receives a `CompletedTurn` object. If skill extraction is enabled, the conversation is added to the `SkillConversationExtractWorker` queue. This process is triggered when users provide "memorable information" or complete complex tasks [MemoryCore/SKILL.md:161-168]().

### 2. Transcript Truncation
To optimize LLM context usage and focus on relevant actions, the pipeline performs **Head-Tail Truncation**. It prioritizes the beginning of a task (intent) and the end (successful execution/result), stripping out middle segments if the transcript exceeds token limits.

### 3. Asynchronous Extraction Flow
The following diagram illustrates the transition from the "Natural Language Space" of a chat transcript to the "Code Entity Space" of a versioned Skill.

**Diagram: Skill Extraction Process**
```mermaid
sequenceDiagram
    participant H as "Host (OpenClaw/Hermes)"
    participant C as "TdaiCore"
    participant Q as "SkillConversationExtractWorker"
    participant E as "SkillExtractor"
    participant L as "LLM (ExtractorRunner)"
    participant S as "SkillStore (SQLite/TCVDB)"

    H->>C: "capture(turn)"
    C->>Q: "addConversation(sessionKey, transcript)"
    Note over Q: "Async Queue Processing"
    Q->>E: "extract(transcript)"
    E->>L: "analyzeTranscript(truncatedText)"
    L-->>E: "return identified SOP"
    E->>S: "createSkill(SkillEntity)"
    S-->>C: "SkillCreated Event"
```
Sources:
- [MemoryCore/SKILL.md:161-168]()
- [MemoryCore/scripts/ci/check-skill-queue-isolation.sh:13-15]()

---

## The SkillExtractor Logic

The `SkillExtractor` is responsible for the heuristic and LLM-driven analysis of whether a conversation contains a "teachable moment."

### Skill Identification Criteria
The extractor looks for:
- **Successful Task Completion**: The agent successfully fulfilled a complex user request [MemoryCore/SKILL.md:9]().
- **Reusable Tool Sequences**: A specific sequence of tool calls that solved a problem, such as `tdai_memory_search` or `tdai_conversation_search` [MemoryCore/SKILL.md:165-167]().
- **Generalized Logic**: Procedures that apply to the domain rather than a specific user's private data [MemoryCore/SKILL.md:11-15]().

### SkillTools Interface
During the extraction process, the LLM or the extractor logic utilizes internal methods to manage the skill lifecycle:
- `create`: Generates a new `SkillEntity` [MemoryCore/SKILL.md:44-47]().
- `update`: Overwrites an existing skill if a better version of the SOP is found [MemoryCore/SKILL.md:50-52]().
- `patch`: Modifies specific fields (e.g., adding a new trigger keyword).
- `delete`: Removes skills that are no longer valid or were identified as "noise."

Sources:
- [MemoryCore/SKILL.md:7-15]()
- [MemoryCore/SKILL.md:42-53]()

---

## Architecture and Isolation

The Skill system is architected with strict isolation boundaries to ensure that skill processing does not interfere with the primary memory stores (L0-L3).

### Skill Queue Isolation
As defined in the CI safety checks, the Skill module is prohibited from direct file system access and must use the `StorageAdapter` to interact with data. This ensures portability between local SQLite backends and cloud-based backends like TCVDB or COS. Specifically, files in `src/core/skill/**` are forbidden from importing `node:fs` [MemoryCore/scripts/ci/check-skill-queue-isolation.sh:6-8](), [MemoryCore/scripts/ci/check-skill-queue-isolation.sh:107-121]().

**Diagram: Skill System Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        T["Chat Transcript"]
        SOP["Standard Operating Procedure (SOP)"]
    end

    subgraph "Code Entity Space (MemoryCore)"
        direction TB
        CE["TdaiCore (Facade)"]
        SW["SkillConversationExtractWorker"]
        SE["SkillExtractor"]
        SA["StorageAdapter (Forbidden: node:fs)"]
        DB[("SkillStore (SQLite/TCVDB)")]
    end

    T -- "Queued by" --> CE
    CE -- "Dispatches to" --> SW
    SW -- "Invokes" --> SE
    SE -- "Uses" --> SA
    SA -- "Persists to" --> DB
    SOP -- "Serialized as" --> DB
```
Sources:
- [MemoryCore/scripts/ci/check-skill-queue-isolation.sh:4-15]()
- [MemoryCore/scripts/ci/check-skill-queue-isolation.sh:107-121]()

### Implementation Details
| Feature | Implementation |
| :--- | :--- |
| **Async Flow** | `SkillConversationExtractWorker` manages a non-blocking queue [MemoryCore/scripts/ci/check-skill-queue-isolation.sh:4](). |
| **LLM Interface** | `ExtractorRunner` abstracts the specific LLM provider (OpenAI, DeepSeek, etc.) [MemoryCore/SKILL.md:94](). |
| **Storage** | Uses `StorageAdapter` to abstract `LocalStorageBackend` or `CosConfig` [MemoryCore/scripts/ci/check-skill-queue-isolation.sh:7-8](). |
| **Safety** | `check-skill-queue-isolation.sh` prevents `node:fs` imports in skill logic [MemoryCore/scripts/ci/check-skill-queue-isolation.sh:116-118](). |

Sources:
- [MemoryCore/SKILL.md:94]()
- [MemoryCore/scripts/ci/check-skill-queue-isolation.sh:4-121]()

---

## Configuration

Skill extraction behavior is controlled via the `memory-tencentdb` configuration block, specifically under the `pipeline` and `extraction` sections.

- **`pipeline.everyNConversations`**: Determines how frequently the extraction worker triggers [MemoryCore/SKILL.md:97]().
- **`extraction.model`**: Specifies which LLM model to use for the `ExtractorRunner` [MemoryCore/SKILL.md:94]().
- **`extraction.enableDedup`**: Ensures that redundant skills are not created from similar conversations [MemoryCore/SKILL.md:92]().
- **`capture.l0l1RetentionDays`**: Affects skills by determining how long source transcripts are available [MemoryCore/SKILL.md:87]().

Sources:
- [MemoryCore/SKILL.md:81-129]()

---

# Page: Skill Lifecycle and Storage

# Skill Lifecycle and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MemoryCore/SKILL-DIAGNOSTIC-EXPORT.md](MemoryCore/SKILL-DIAGNOSTIC-EXPORT.md)
- [MemoryCore/SKILL-MIGRATION.md](MemoryCore/SKILL-MIGRATION.md)

</details>



The Skill system within MemoryCore is designed to capture, version, and persist successful task execution patterns as reusable Standard Operating Procedures (SOPs). Unlike transient chat memories, Skills represent verified workflows that can be injected into an agent's context to guide future problem-solving. This page details the `SkillCore` implementation, its storage backends, and the lifecycle management of skill assets.

## SkillCore: Core Operations

The `SkillCore` class serves as the primary engine for managing the skill lifecycle. It exposes six write actions and four read actions, ensuring strict data integrity and permission enforcement.

### Write Actions
1.  **Create**: Initializes a new skill asset with metadata and initial content.
2.  **Update**: Modifies the primary content of a skill.
3.  **Patch**: Performs incremental updates to specific skill fields.
4.  **Delete**: Marks a skill for removal (typically soft-delete depending on backend).
5.  **WriteFiles**: Attaches binary or text files to a skill via the `SkillResourceStore`.
6.  **RemoveFiles**: Detaches specific resources from a skill.

### Read Actions
1.  **Get**: Retrieves a specific skill by its unique identifier.
2.  **List**: Returns a paginated list of skills, filterable by team or agent.
3.  **Search**: Performs full-text search (FTS) or vector search across skill content.
4.  **ListVersions**: Accesses the append-only history of a skill's evolution.

## Skill Storage Architecture

The system supports multiple storage backends through a provider-based architecture, allowing it to scale from local developer environments to distributed enterprise setups.

### Storage Backends
*   **SQLite Backend**: The default for local environments, utilizing FTS5 for efficient text searching and `sqlite-vec` for vector operations [MemoryCore/scripts/db/sqlite-init.sql:1-12]().
*   **TCVDB Backend**: A distributed vector database backend used for high-scale similarity searches and persistence in cloud environments.
*   **SkillResourceStore**: A specialized store for handling large binary attachments (e.g., screenshots or logs) associated with a skill execution.

### Data Flow: Skill Creation to Persistence

The following diagram illustrates the flow of a skill from the extraction pipeline into the persistent storage layers, bridging the user's natural language interaction to code entities.

**Skill Write Pipeline**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["SkillExtractor"] -- "identifies SOP" --> B["SkillCore.create()"]
        B -- "check permissions" --> C["SkillPermission.assertOwner()"]
        C -- "persist metadata" --> D["meta_assets (SQLite/TCVDB)"]
        B -- "versioning" --> E["SkillVersioning.append()"]
        B -- "attach files" --> F["SkillResourceStore.writeFiles()"]
    end

    subgraph "Natural Language Space"
        UserMsg["User Conversation"] --> SOP["Standard Operating Procedure"]
        SOP --> Asset["Skill Asset (v1)"]
    end

    A -.-> UserMsg
    D -.-> Asset
```
Sources: [MemoryCore/SKILL.md:81-129](), [MemoryCore/scripts/db/sqlite-init.sql:148-170]()

## Skill Versioning and Permissions

To ensure reliability, the system treats skills as evolving assets rather than static documents.

### SkillVersioning
Every write operation to a skill triggers an entry in the version history. This append-only log allows agents to "roll back" to known-good SOPs if a recent update degrades performance. The versioning logic is integrated directly into the `SkillCore` write path and reflected in the `version` field of the asset metadata [MemoryCore/scripts/db/sqlite-init.sql:157-157]().

### SkillPermission Enforcement
Access control is enforced at the `SkillCore` level using two primary checks:
*   **assertOwner**: Ensures that only the creator (or a system admin) can modify or delete a specific skill [MemoryCore/scripts/db/sqlite-init.sql:154-154]().
*   **assertTeamMatch**: Validates that a skill is visible only to members of the team it was assigned to, preventing cross-tenant data leakage [MemoryCore/scripts/db/sqlite-init.sql:150-150]().

Sources: [MemoryCore/scripts/db/sqlite-init.sql:186-196](), [MemoryCore/scripts/db/sqlite-init.sql:66-77]()

## Entity Relationship and Visibility

Skills are stored as `meta_assets` within the metadata schema. Their visibility and usage are tracked through several relational tables in the SQLite/Metadata store.

| Entity Table | Purpose |
| :--- | :--- |
| `meta_assets` | Stores primary content, type (`skill`), and current version [MemoryCore/scripts/db/sqlite-init.sql:148-168](). |
| `meta_agent_fixed_assets` | Links skills to agents for context injection [MemoryCore/scripts/db/sqlite-init.sql:172-182](). |
| `meta_asset_acl` | Defines granular Access Control Lists (Allow/Deny) [MemoryCore/scripts/db/sqlite-init.sql:186-196](). |
| `meta_participation_logs` | Tracks agent/task utilization of the skill [MemoryCore/scripts/db/sqlite-init.sql:127-137](). |

**Skill Entity Mapping**
```mermaid
erDiagram
    "meta_assets" ||--o{ "meta_agent_fixed_assets" : "injected_into"
    "meta_assets" ||--o{ "meta_asset_acl" : "controlled_by"
    "meta_teams" ||--o{ "meta_assets" : "owns"
    "meta_users" ||--o{ "meta_assets" : "creates"

    "meta_assets" {
        string asset_id
        string asset_type
        string visibility
        int version
        string content_ref
    }
    "meta_agent_fixed_assets" {
        string agent_id
        string injection_mode
        int priority
    }
```
Sources: [MemoryCore/scripts/db/sqlite-init.sql:148-183](), [MemoryCore/scripts/db/sqlite-init.sql:53-62]()

## Configuration and Migration

The skill system's behavior is configurable via `openclaw.json` or the `MemoryCore` environment variables.

### Key Configuration Parameters
*   **`capture.l0l1RetentionDays`**: Controls how long raw conversation data is kept [MemoryCore/SKILL.md:87-87]().
*   **`extraction.enableDedup`**: Prevents duplicate skill creation for the same task pattern [MemoryCore/SKILL.md:92-92]().
*   **`embedding`**: Configures the vector provider (OpenAI, DeepSeek, etc.) used for skill similarity search [MemoryCore/SKILL.md:118-126]().

### Migration
When upgrading from legacy systems (e.g., `@tdai/memory-tdai`), the migration process ensures that the `~/.openclaw/memory-tdai/` data directory is preserved [MemoryCore/SKILL-MIGRATION.md:13-15](). The migration script backs up existing configurations to `/tmp/memory-tdai-config-backup.json` before re-applying them to the new `memory-tencentdb` plugin section [MemoryCore/SKILL-MIGRATION.md:50-59]().

### Diagnostic Export
For troubleshooting, the system provides a diagnostic export skill that bundles logs, L0-L3 memory data, and redacted configurations [MemoryCore/SKILL-DIAGNOSTIC-EXPORT.md:7-11](). This tool targets the `~/.openclaw/memory-tdai/` directory to capture conversations, records, scene blocks, and the SQLite `vectors.db` [MemoryCore/SKILL-DIAGNOSTIC-EXPORT.md:91-101]().

Sources: [MemoryCore/SKILL.md:81-129](), [MemoryCore/SKILL-MIGRATION.md:7-17](), [MemoryCore/SKILL-DIAGNOSTIC-EXPORT.md:91-101]()

---

# Page: MemoryCore: Context Offloading

# MemoryCore: Context Offloading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MemoryCore/index.ts](MemoryCore/index.ts)

</details>



The **Context Offloading** subsystem is a specialized memory track designed to manage the "context window inflation" caused by verbose agentic workflows. In complex tasks, tool outputs (such as large file reads or long shell executions) can quickly consume the LLM's context window, leading to high costs and degraded reasoning performance.

This subsystem automatically intercepts tool interactions, summarizes them into structured "Offload Entries," and replaces the raw, verbose messages in the conversation history with lightweight **Mermaid.js task graphs**. This process preserves the symbolic state of the agent's work while freeing up thousands of tokens for active reasoning.

## Subsystem Architecture

The offloading process operates as a pipeline that bridges raw tool outputs and the final prompt construction.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Agent Turn"] -- "Tool Call/Result" --> B["OffloadContextEngine"]
        E["LLM Prompt"] -- "Injects" --> F["Mermaid Canvas"]
    end

    subgraph "CodeEntitySpace"
        B["OffloadContextEngine"] -- "summarize()" --> C["OffloadEntry"]
        C -- "persist" --> D["offload-session.jsonl"]
        D -- "l2-mermaid pipeline" --> F["mmd-injector"]
        G["OffloadStateManager"] -- "tracks" --> C
    end

    B -- "refs/*.md" --> I["Symbolic Storage"]
    F -- "links to" --> I
```
*Sources: [MemoryCore/index.ts:32-33](), [MemoryCore/src/config.ts:161-175]()*

### Key Components

| Component | Responsibility | Code Reference |
| :--- | :--- | :--- |
| **OffloadContextEngine** | The central orchestrator for the offload lifecycle, managing assembly and compression. | `OffloadContextEngine` |
| **OffloadStateManager** | Manages in-memory buffers and session-specific state persistence. | `OffloadStateManager` |
| **StorageContext** | Provides isolated file paths for multi-agent and multi-session safety. | `StorageContext` |
| **L3 Handler** | Intercepts the final prompt building to apply compression tiers. | `createLlmInputL3Handler` |

## Data Lifecycle

1.  **Capture**: Tool calls and results are intercepted via hooks and buffered in the state manager.
2.  **L1 Extraction**: Verbose outputs are summarized into `OffloadEntry` objects. Raw data is offloaded to `refs/*.md` files to maintain a full audit trail.
3.  **L2 Synthesis**: Summarized entries are organized into a Mermaid task graph representing the agent's progress.
4.  **L3 Injection**: During the prompt building phase, the engine replaces offloaded messages with summaries and injects the Mermaid canvas into the system prompt.

## Child Pages

### [Offload Engine and Compression Tiers](#5.1)
Details the `OffloadContextEngine` and its three-tier compression strategy:
*   **Tier 1 (Mild)**: Score-based replacement of old tool results with summaries.
*   **Tier 2 (Aggressive)**: Deletion of the oldest message prefixes once thresholds are met.
*   **Tier 3 (Emergency)**: In-place truncation of oversized messages to prevent API errors.
*   For details, see [Offload Engine and Compression Tiers](#5.1).

### [Mermaid Task Canvas (Symbolic Memory)](#5.2)
Explains how the `l2-mermaid` pipeline converts tool history into a visual task graph. This allows the agent to see a high-level "map" of its actions, where each node links to specific offloaded data via `node_id`.
*   For details, see [Mermaid Task Canvas (Symbolic Memory)](#5.2).

### [Token Tracking and Fast Estimation](#5.3)
Documents the dual-mode token management system. It uses a high-performance character-based estimator for rapid decisions (~5ms) and `tiktoken` for precise final calculations before sending requests to the LLM.
*   For details, see [Token Tracking and Fast Estimation](#5.3).

### [Local LLM Runner and Offload Server](#5.4)
Covers the optional use of a local LLM (via `offload.mode: 'local'`) to handle summarization and task boundary judgment, ensuring that the main agent's context management doesn't consume expensive API credits. It also details the remote `offload_server` and `offload-client` backend mode.
*   For details, see [Local LLM Runner and Offload Server](#5.4).

## Storage Layout
The system maintains strict isolation between agents and sessions to prevent context leakage.

```mermaid
graph LR
    Root[".openclaw/context-offload/"] --> Agent["{agentName}/"]
    Agent --> Refs["refs/ (Raw tool outputs as .md)"]
    Agent --> MMDs["mmds/ (Mermaid graph versions)"]
    Agent --> State["state.json (MMD counters & metadata)"]
    Agent --> JSONL["offload-{sessionId}.jsonl (Summaries)"]
```
*Sources: [MemoryCore/src/config.ts:27-34]()*

## Safety and Protection
The offloading engine implements several safeguards to maintain agent stability:
*   **User Message Protection**: User messages are prioritized and protected from deletion or truncation by the L3 compression tiers.
*   **Tool-Pairing Integrity**: The engine ensures that a `tool_use` and its corresponding `tool_result` are offloaded as a single unit to avoid "orphan" tool calls.
*   **Heartbeat Filtering**: Internal "heartbeat" messages or `INTERNAL_KEYS` used by some hosts are automatically stripped to keep the context clean.

*Sources: [MemoryCore/src/config.ts:18-100](), [MemoryCore/index.ts:32-33]()*

---

# Page: Offload Engine and Compression Tiers

# Offload Engine and Compression Tiers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MemoryCore/index.ts](MemoryCore/index.ts)

</details>



The **Offload Engine** is the core component responsible for short-term context management. It dynamically moves verbose tool outputs and intermediate assistant reasoning out of the LLM context window, replacing them with lightweight summaries and Mermaid-based task graphs. This subsystem ensures that the agent can maintain long-running, tool-heavy conversations without exceeding token limits or incurring high latency from oversized prompts.

## OffloadContextEngine and the assemble() Pipeline

The `OffloadContextEngine` (configured via `OffloadConfig` [MemoryCore/src/config.ts:223-255]()) orchestrates the transformation of the conversation history. Its primary logic, typically invoked during the `before_prompt_build` lifecycle hook (e.g., in `OpenClawPluginApi` [MemoryCore/index.ts:155-176]()), follows a multi-phase pipeline to ensure context remains under the configured thresholds.

### Pipeline Phases

1.  **Fast-path Re-apply**: Before performing expensive token calculations, the engine identifies messages that were offloaded or deleted in previous turns. It re-applies these transformations using `confirmedOffloadIds` and `deletedOffloadIds` to maintain consistency across the session.
2.  **FP-BOUNDARY-DELETE**: If a previous turn resulted in an aggressive deletion (removing a prefix of the conversation), the engine uses a "fingerprint" mechanism to instantly delete the same prefix in the current turn without re-evaluating the token counts.
3.  **Token Estimation**: The engine uses a hybrid approach, starting with a fast character-based estimation [MemoryCore/src/config.ts:252-252]() to decide if precise counting is needed. If thresholds are exceeded, it invokes a precise `tiktoken` counter.
4.  **Tail-accumulate**: New tool outputs that haven't been summarized yet are collected into a pending buffer for background processing by the summarization layers, such as the `SceneExtractor` [MemoryCore/scripts/e2e-memory-prompt-vdb-cos.ts:10-10]().

### Data Flow Diagram: Context Assembly
The following diagram illustrates how the context engine processes an incoming message array through the assembly pipeline.

"Context Assembly Flow"
```mermaid
graph TD
    subgraph "Input Space"
        A["Raw Messages"] --> B["OffloadContextEngine.assemble()"]
    end

    subgraph "Phase 1: Fast-Path"
        B --> C["applyFastPath()"]
        C --> D{"Check State"}
        D -- "confirmedOffloadIds" --> E["replaceWithSummary()"]
        D -- "deletedOffloadIds" --> F["splice(messages)"]
    end

    subgraph "Phase 2: Token Guard"
        E & F --> G["Token Estimation"]
        G --> H{"Above Threshold?"}
        H -- "Yes" --> I["Run Compression Tiers"]
        H -- "No" --> J["Inject Mermaid Canvas"]
    end

    subgraph "Output Space"
        I & J --> K["Final LLM Input"]
    end
```
Sources: [MemoryCore/src/config.ts:223-255](), [MemoryCore/index.ts:155-176]()

---

## Compression Tiers

When the conversation length exceeds the `contextWindow`, the engine triggers tiered compression. This is divided into three levels of increasing severity, controlled by ratios in the `OffloadConfig` [MemoryCore/src/config.ts:223-255]().

| Tier | Name | Trigger Condition | Mechanism |
| :--- | :--- | :--- | :--- |
| **Tier 1** | **Mild Score Cascade** | `tokens > mildOffloadRatio` | Replaces verbose tool results with summaries based on a "score cascade" (prioritizing old/low-importance messages) [MemoryCore/src/config.ts:227-227](). |
| **Tier 2** | **Aggressive Deletion** | `tokens > aggressiveCompressRatio` | Deletes the oldest message blocks (prefix deletion) until the context is below the threshold, preserving at least 2 messages [MemoryCore/src/config.ts:229-229](). |
| **Tier 3** | **Emergency Truncation** | `forceTriggerThreshold` | In-place truncation of massive individual messages to a safe character limit to prevent request failure [MemoryCore/src/config.ts:233-233](). |

### Tier Implementation Details
- **Mild Compression**: Iterates through tool results and assistant blocks, replacing content with summaries provided by the background extraction pipeline (e.g., `extractL1Memories` [MemoryCore/scripts/e2e-memory-prompt-vdb-cos.ts:9-9]()).
- **Aggressive Compression**: Removes entire message turns from the beginning of the history. It specifically avoids deleting the `system` prompt or the very latest user message to preserve the current task context.
- **Emergency Protection**: Triggered when the host LLM returns a context-length error or the `forceTriggerThreshold` is hit. The engine forces a high-compression pass and truncates oversized blocks.

Sources: [MemoryCore/src/config.ts:223-235](), [MemoryCore/src/config.ts:252-252]()

---

## Tool-Pairing Safety and User Protection

The engine implements strict safety rules to prevent "breaking" the LLM's logic during compression, especially for models sensitive to message structure like Claude.

### Tool-Pairing Safety
The engine ensures that a `tool_use` (assistant message) and its corresponding `tool_result` (user/tool message) are treated as an atomic unit.
- If a `tool_result` is deleted by Aggressive Compression, the corresponding `tool_use` block in the preceding assistant message is also stripped to prevent "orphaned" tool calls.
- The system identifies messages that contain only tool calls for safe removal, ensuring the LLM doesn't receive a result for a call it no longer "remembers" making.

### User Message Protection
- **Heartbeat Filtering**: Messages containing infrastructure noise (like connectivity heartbeats) are automatically filtered out (handled via `SessionFilter` [MemoryCore/index.ts:38-38]()) and do not count toward token budgets.
- **Latest Turn Integrity**: The engine never deletes the most recent User-Assistant exchange to ensure the agent maintains immediate conversational context for the user's last query.

"Safety and Integrity Mapping"
```mermaid
graph LR
    subgraph "Code Logic"
        direction TB
        F1["SessionFilter.filter()"]
        F2["isOnlyToolUseAssistant()"]
        F3["compressNonCurrentToolUseBlocks()"]
        F4["emergencyTruncate()"]
    end

    subgraph "Safety Guarantees"
        direction TB
        G1["Remove infra noise"]
        G2["Prevent orphaned calls"]
        G3["Partial summary replacement"]
        G4["Last-resort recovery"]
    end

    F1 --> G1
    F2 --> G2
    F3 --> G3
    F4 --> G4
```
Sources: [MemoryCore/index.ts:38-38](), [MemoryCore/src/config.ts:223-255]()

---

## State Management and Persistence

Context state is managed per session to ensure that offloading decisions are stable across multiple turns. The `TdaiCore` facade [MemoryCore/index.ts:48-48]() provides the entry point for session-based operations, while storage backends like `TcvdbMemoryStore` [MemoryCore/scripts/e2e-memory-prompt-vdb-cos.ts:19-19]() manage the underlying persistence for these offload states.

- **`pendingOriginalPrompts`**: Caches original user prompts to prevent redundant processing [MemoryCore/index.ts:88-88]().
- **`confirmedOffloadIds`**: A set of IDs that have successfully been summarized and can be replaced in future prompts.
- **`deletedOffloadIds`**: A set of IDs that were removed during Aggressive Compression to maintain consistency across turns.
- **`l2NullThreshold`**: Configuration parameter determining when to stop attempting L2 extraction if previous attempts yielded no results [MemoryCore/src/config.ts:235-235]().

The configuration system [MemoryCore/src/config.ts:223-255]() ensures that offload settings (like ratios and thresholds) are correctly loaded for each specific instance or agent session.

Sources: [MemoryCore/src/config.ts:223-255](), [MemoryCore/index.ts:88-112](), [MemoryCore/scripts/e2e-memory-prompt-vdb-cos.ts:19-19]()

---

# Page: Mermaid Task Canvas (Symbolic Memory)

# Mermaid Task Canvas (Symbolic Memory)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MemoryCore/index.ts](MemoryCore/index.ts)

</details>



The Mermaid Task Canvas is a core component of the L2 context offloading subsystem. It transforms verbose, linear tool-call execution logs into a structured, symbolic task state graph using Mermaid.js syntax. This graph serves as a "Symbolic Memory" that remains in the LLM's context window while the raw, token-heavy tool outputs are offloaded to disk.

## Conceptual Overview

When an agent performs long-running tasks involving many tool calls, the context window quickly fills with technical details (e.g., file contents, compiler logs). The Mermaid Task Canvas solves this by:
1.  **Summarization**: Summarizing tool call results into concise node descriptions.
2.  **Graphing**: Linking these summaries into a state graph where nodes represent milestones and edges represent transitions.
3.  **Traceability**: Assigning a unique `node_id` to every offloaded tool call, allowing the agent to "drill down" into raw data via external reference files (`refs/*.md`).

### Data Flow: From Tool Call to Canvas

```mermaid
graph TD
    A["Tool Call Execution"] -- "Raw Result" --> B["L1 Summarizer"]
    B -- "Summary + score" --> C["offload.jsonl (node_id: null)"]
    C -- "L2-Mermaid Pipeline" --> D["L2 Generator (LLM)"]
    D -- "MMD Content + node_mapping" --> E["mmds/*.mmd"]
    E -- "MMD Injector" --> F["LLM Context (Symbolic Memory)"]
    F -- "node_id Reference" --> G["Agent Navigation"]
    G -- "Drill Down" --> H["refs/*.md (Raw Data)"]
```
Sources: `MemoryCore/index.ts:5-8` (L0-L3 layer definitions), `MemoryCore/src/offload/index.ts` (Offload registration).

## L2-Mermaid Pipeline

The L2-Mermaid pipeline is responsible for generating and updating the Mermaid (`.mmd`) files. Unlike the L1 extraction which happens per-turn, L2 is an independent background process managed by the `TdaiCore` system [MemoryCore/src/core/tdai-core.ts]().

### Trigger Mechanism
The pipeline evaluation determines whether a refresh is needed based on:
*   **Trigger Threshold**: Persona/L2 generation is typically triggered every N new memories as defined in the pipeline factory [MemoryCore/src/utils/pipeline-factory.ts]() via `initDataDirectories` [MemoryCore/index.ts:42-42]().
*   **Time-out/Intervals**: L2 runs are constrained by minimum and maximum intervals to prevent redundant processing while ensuring eventual consistency.
*   **Inactivity Window**: Sessions inactive longer than a specific window stop L2 polling to save resources. This is managed by `SessionFilter` [MemoryCore/index.ts:38-38]().

### MMD Generation and Node Mapping
When triggered, the system utilizes the `TdaiCore` facade [MemoryCore/index.ts:48-48]() and the `OpenClawHostAdapter` [MemoryCore/index.ts:47-47]() to manage the lifecycle:
1.  **LLM Generation**: The system sends existing context to the model using a `CleanContextRunner` to ensure the summarization task does not pollute the main session context [MemoryCore/index.ts:34-37]().
2.  **Scene Management**: The graph is structured into scene blocks, which are extracted from L1 memories and managed as individual storage objects. This is part of the L2 layer [MemoryCore/index.ts:7-7]().
3.  **Local Sync**: The system ensures L2 and L3 artifacts are synchronized locally for rapid injection during the `before_prompt_build` hook via `ensureL2L3Local` [MemoryCore/index.ts:44-44]().

Sources: `MemoryCore/index.ts:32-53` (Offload and Adapter registration), `MemoryCore/src/core/tdai-core.ts`, `MemoryCore/src/utils/pipeline-factory.ts`, `MemoryCore/src/utils/clean-context-runner.ts`, `MemoryCore/src/core/profile/profile-sync.ts`.

## MMD Injection Strategy

The injection strategy ensures the symbolic memory is placed optimally within the LLM's context window via the `mmd-injector`.

### Insertion Point
The system uses the `performAutoRecall` logic (invoked via the `TdaiCore` facade) to determine how much information is injected. While the Mermaid graph provides the high-level structure, the recall budget ensures the total context (including recalled L1 memories) does not overflow the model's effective window. The `pendingRecallCache` stores these results to maintain consistency across agent turns [MemoryCore/index.ts:98-104]().

### Search and Strategy
The agent can interact with the graph using search strategies. If a node in the Mermaid canvas is unclear, the agent can use `tdai_memory_search` to pull the specific L1 memory associated with that `node_id`. The results are cached in `pendingRecallCache` to optimize performance and reduce redundant LLM calls [MemoryCore/index.ts:98-100](). The `sweepStaleCaches` function [MemoryCore/index.ts:122-153]() ensures that these caches do not grow unbounded.

Sources: `MemoryCore/index.ts:98-112` (Recall caching logic), `MemoryCore/index.ts:122-153` (Cache sweeping).

## Storage and Traceability

The Mermaid Canvas relies on the `LocalStorageBackend` and `IStorageBackend` to maintain the relationship between the symbolic graph and raw data.

| Component | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Storage Backend** | `LocalStorageBackend` | Handles local persistence of `.mmd` files and JSONL shards [MemoryCore/index.ts:29-29](). |
| **Data Directory** | `initDataDirectories` | Initializes the `mmds/` and `refs/` directory structure [MemoryCore/index.ts:42-42](). |
| **Credential Provider** | `StaticCredentialProvider` | Manages access to remote storage if MMDs need to be synced to COS [MemoryCore/index.ts:30-31](). |

### Node ID Traceability
Every node in the Mermaid graph is assigned a unique identifier. The `TdaiCore` facade provides the interface for agents to query these IDs. To prevent data loss, the `LocalMemoryCleaner` manages the retention of these files, ensuring that `node_id` references remain valid for the duration of the task [MemoryCore/index.ts:39-39](). The `sharedMemoryCleaner` [MemoryCore/index.ts:115-115]() ensures a single instance for concurrent cleanup.

Sources: `MemoryCore/index.ts:28-44` (Storage and utility entities), `MemoryCore/index.ts:115-116` (Shared memory cleaner).

## Implementation Architecture

The following diagram illustrates the interaction between the storage layer, the core facade, and the OpenClaw environment.

```mermaid
sequenceDiagram
    participant OC as "OpenClawHostAdapter"
    participant TC as "TdaiCore"
    participant MC as "LocalMemoryCleaner"
    participant LS as "LocalStorageBackend"
    participant PRC as "pendingRecallCache"
    participant POP as "pendingOriginalPrompts"

    Note over OC, LS: L2 Generation Cycle
    TC->>LS: "initDataDirectories()"
    TC->>TC: "Extract L2 Scenes"
    TC->>LS: "putObject(scene_path, mmd_content)"
    
    Note over OC, LS: Context Injection Cycle
    OC->>TC: "before_prompt_build"
    TC->>LS: "read mmds/*.mmd"
    LS-->>TC: "mmd_text"
    TC->>PRC: "Cache in pendingRecallCache"
    TC-->>OC: "Injected Symbolic Memory"

    Note over OC, LS: Maintenance
    MC->>POP: "sweepStaleCaches()"
    MC->>PRC: "sweepStaleCaches()"
```

Sources: `MemoryCore/index.ts:47-53` (Adapter logic), `MemoryCore/index.ts:122-153` (Cache sweeping), `MemoryCore/index.ts:82-91` (Prompt cache), `MemoryCore/index.ts:98-104` (Recall cache).

---

# Page: Token Tracking and Fast Estimation

# Token Tracking and Fast Estimation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MemoryCore/index.ts](MemoryCore/index.ts)

</details>



The **TencentDB Agent Memory** system employs a dual-mode token management strategy to balance the need for absolute precision in budget enforcement with the performance requirements of real-time context offloading. While standard `tiktoken` libraries provide exact counts, their computational overhead (up to several seconds for large contexts) is prohibitive for frequent estimation during the iterative offloading process.

This system provides a high-performance **Fast Token Estimator** that operates at ~5ms per 100K characters, supplemented by a `tiktoken`-based precise tracker that utilizes `WeakMap` caching to minimize redundant calculations.

## Precise Tracking and Caching

The precise tracking system is centered around `ContextTokenTracker`. It is designed to handle the `cl100k_base` (GPT-4/DeepSeek) and `o200k_base` (GPT-4o) encodings.

### Key Mechanisms
- **WeakMap Caching**: Message objects are used as keys in a `WeakMap` [MemoryCore/src/offload/context-token-tracker.ts:35-36](). This allows the system to reuse token counts for messages that haven't changed across different stages of the offload pipeline without preventing garbage collection of the messages themselves.
- **Internal Key Stripping**: To prevent internal metadata from inflating token counts, a `jsonReplacer` strips specific keys like `_offloaded`, `_mmdInjection`, and `details` before counting [MemoryCore/src/offload/context-token-tracker.ts:16-25]().
- **Deduplication**: The tracker detects if the `userPromptText` is already present at the end of the `messages` array to avoid double-counting the final user turn [MemoryCore/src/offload/context-token-tracker.ts:88-92]().

### Context Snapshot Flow
The following diagram illustrates how a context snapshot is built using the cached tracking system.

**Context Token Tracking Logic**
```mermaid
graph TD
    subgraph "Token_Calculation_Space"
        A["buildTiktokenContextSnapshot"] --> B["Iterate_messages"]
        B --> C{"WeakMap_Cache_Hit?"}
        C -- "Yes_(Same_Ref_&_offloaded)" --> D["Reuse_tokens"]
        C -- "No" --> E["JSON.stringify(msg,_jsonReplacer)"]
        E --> F["tiktokenCount(str)"]
        F --> G["Store_in_msgTokenCache"]
        G --> H["Accumulate_messagesTokens"]
        D --> H
        H --> I["Add_JSON_overhead_(0.5/msg)"]
        I --> J["Add_System_+_User_Tokens"]
        J --> K["Return_ContextSnapshot"]
    end

    subgraph "Code_Entity_Space"
        B --- L["MemoryCore/src/offload/context-token-tracker.ts"]
        G --- M["msgTokenCache:_WeakMap"]
        E --- N["INTERNAL_KEYS:_Set"]
    end
```
Sources: `MemoryCore/src/offload/context-token-tracker.ts` [1-100]()

## Fast Character-Based Estimation

The `fastEstimateTokens` function provides a single-pass, arithmetic-based estimation that bypasses BPE (Byte Pair Encoding) logic entirely [MemoryCore/src/offload/fast-token-estimate.ts:7-10](). It classifies characters into categories (Latin, CJK, Cyrillic, etc.) and applies pre-calculated coefficients.

### Implementation Details
- **CJK Lookup Table**: For the U+4E00 to U+9FFF range, the estimator uses a pre-computed binary table where each byte represents the token cost (1-3) of a specific character in `cl100k_base` [MemoryCore/src/offload/fast-token-estimate.ts:180-185]().
- **Language Detection**: A pre-scan of the first 50,000 characters detects if the text is "Non-English Latin" (e.g., French or Spanish) by calculating the ratio of accented characters [MemoryCore/src/offload/fast-token-estimate.ts:245-250]().
- **BPE Merge Simulation**: The algorithm simulates BPE merging for adjacent CJK characters or Japanese Kana by applying a discount factor to longer contiguous segments (e.g., 0.94x for CJK runs >= 4) [MemoryCore/src/offload/fast-token-estimate.ts:307]().

### Performance Comparison
| Metric | `tiktoken` (cl100k_base) | `fastEstimateTokens` |
| :--- | :--- | :--- |
| **Speed (100K chars)** | 3,000ms - 10,000ms | ~5ms |
| **Throughput** | Baseline | ~1000x - 2000x faster |
| **Precision Error** | 0% (Reference) | ~2-7% (Most languages) |

Sources: `MemoryCore/src/offload/fast-token-estimate.ts` [1-350](), `MemoryCore/src/offload/benchmark-token-estimate.ts` [1-50]()

## Integration in Offload Pipeline

The offload engine uses these two systems at different stages. The `fastEstimateTokens` is used during the "Mild" and "Aggressive" compression loops to quickly evaluate if the current context meets the target ratio. The `buildTiktokenContextSnapshot` is used at the start and end of the pipeline to provide the final, accurate budget report.

**Estimation vs Tracking Usage**
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        Input["Raw_Messages"] --> Stage1["Initial_Precise_Count"]
        Stage1 --> Stage2["Compression_Iterations"]
        Stage2 --> Stage3["Final_Precise_Count"]
    end

    subgraph "Code_Entity_Space"
        Stage1 --- F1["buildTiktokenContextSnapshot"]
        Stage2 --- F2["fastEstimateTokens"]
        Stage3 --- F3["buildTiktokenContextSnapshot"]
        F1 --- M1["MemoryCore/src/offload/context-token-tracker.ts"]
        F2 --- M2["MemoryCore/src/offload/fast-token-estimate.ts"]
    end
```
Sources: `MemoryCore/src/offload/context-token-tracker.ts` [40-60](), `MemoryCore/src/offload/fast-token-estimate.ts` [10-25]()

## Configuration

The token tracking behavior is influenced by the following settings defined in the system configuration:

| Parameter | Role | Source |
| :--- | :--- | :--- |
| `recall.maxCharsPerMemory` | Max characters injected for a single recalled L1 memory. | [MemoryCore/src/config.ts:90-91]() |
| `recall.maxTotalRecallChars` | Max total characters injected for all recalled L1 memories. | [MemoryCore/src/config.ts:92-93]() |
| `embedding.maxInputChars` | Max input text length in characters before truncation. | [MemoryCore/src/config.ts:127-128]() |

### Metadata Stripping
The system explicitly ignores the following keys during token counting in `ContextTokenTracker`, as they are used for internal orchestration and are never seen by the LLM [MemoryCore/src/offload/context-token-tracker.ts:16-25]():
- `_offloaded`: Indicates a message has been summarized or removed.
- `_mmdContextMessage`: Marker for Mermaid canvas injections.
- `_mmdInjection`: Tracks which messages have been replaced by MMD references.
- `details`: Framework-internal field stripped by the OpenClaw boundary.

Sources: `MemoryCore/src/offload/context-token-tracker.ts` [16-25](), `MemoryCore/src/config.ts` [90-130]()

---

# Page: Local LLM Runner and Offload Server

# Local LLM Runner and Offload Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [MemoryCore/index.ts](MemoryCore/index.ts)

</details>



This page documents the `local-llm` sub-module, which is used when `offload.mode` is set to `'local'`, and the `offload_server` / `offload-client` remote backend mode. The `local-llm` module provides a self-contained implementation of the LLM processing pipeline required for context offloading and standalone memory tasks. When `offload.mode` is set to `'local'`, the system bypasses remote backends and executes summarization (L1), task judgment (L1.5), and Mermaid diagram generation (L2) directly via a local LLM provider [MemoryCore/index.ts:32-33]().

## Local LLM Runner Architecture and Data Flow

The `StandaloneLLMRunner` is built on the Vercel AI SDK, providing a unified interface for text generation and sandboxed tool execution. It is designed to operate in two modes: pure text output (for L1 extraction and deduplication) and a tool-call loop (for L2 scene and L3 persona management) via the AI SDK's `maxSteps` feature [MemoryCore/src/adapters/standalone/llm-runner.ts:8-11]().

### System Components

| Component | Responsibility | Source |
| :--- | :--- | :--- |
| `StandaloneLLMRunner` | Orchestrates LLM calls using `ai` + `@ai-sdk/openai`. Supports tool loops and usage reporting. | [MemoryCore/src/adapters/standalone/llm-runner.ts:246-258]() |
| `StandaloneLLMFactory` | Creates runner instances with specific model and API configurations. | [MemoryCore/src/adapters/standalone/llm-runner.ts:229-244]() |
| `createSandboxedTools` | Exposes `read`, `write`, and `edit` tools restricted to a `workspaceDir`. | [MemoryCore/src/adapters/standalone/llm-runner.ts:121-122]() |
| `resolveStandaloneLlmForRuntime` | Resolves `baseUrl` and `apiKey` based on the provider (direct `openai` or `proxy` mode). | [MemoryCore/src/adapters/standalone/llm-provider-resolver.ts:33-36]() |
| `buildTelemetryMetadata` | Assembles Langfuse/OTel metadata for request tracing. | [MemoryCore/src/adapters/standalone/llm-runner.ts:55-74]() |

Sources: [MemoryCore/src/adapters/standalone/llm-runner.ts:229-258](), [MemoryCore/src/adapters/standalone/llm-provider-resolver.ts:33-81]()

### Code-to-Logic Mapping
The following diagram illustrates how memory pipeline tasks are mapped to code entities within the standalone runner.

**Standalone LLM Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task1["Summarize Dialogue (L1)"]
        Task2["Identify Scenes (L2)"]
        Task3["Update Persona (L3)"]
    end

    subgraph "Code Entity Space (StandaloneLLMRunner)"
        RUN["StandaloneLLMRunner.run()"]
        GEN["generateText()"]
        TOOLS["createSandboxedTools()"]
        RESOLVE["resolveStandaloneLlmForRuntime()"]
    end

    subgraph "External Providers"
        SDK["Vercel AI SDK (ai)"]
        LLM["OpenAI-Compatible API"]
    end

    Task1 --> RUN
    Task2 --> RUN
    Task3 --> RUN

    RUN --> RESOLVE
    RUN --> GEN
    GEN --> SDK
    SDK --> LLM

    LLM -- "Tool Call" --> SDK
    SDK -- "Execute" --> TOOLS
    TOOLS -- "Result" --> SDK
```
Sources: [MemoryCore/src/adapters/standalone/llm-runner.ts:271-305](), [MemoryCore/src/adapters/standalone/llm-runner.ts:121-180](), [MemoryCore/src/adapters/standalone/llm-provider-resolver.ts:33-81]()

## LLM Interaction Layers

### L1: Memory Extraction
The runner handles L1 tasks by disabling tools (`enableTools: false`), ensuring the LLM focuses purely on generating structured JSON memory records or summaries [MemoryCore/src/adapters/standalone/llm-runner.ts:8-9](). This is used for extraction and deduplication tasks where tool use is unnecessary and could introduce latency.

### L2 & L3: Scene and Persona Management
For higher-level memory layers, the runner enables a tool-call loop (`maxSteps: 20`) to allow the LLM to interact with the local file system within a sandbox [MemoryCore/src/adapters/standalone/llm-runner.ts:35-36]().

*   **Sandboxed Operations:** The LLM is granted access to `read`, `write`, and `edit` tools. Every path is validated via `resolveSandboxedPath` to ensure it does not escape the `workspaceDir` [MemoryCore/src/adapters/standalone/llm-runner.ts:109-115]().
*   **Safety Guards:** The `edit` tool uses exact string matching (`oldText`/`newText`) to prevent accidental corruption of memory files during incremental updates [MemoryCore/src/adapters/standalone/llm-runner.ts:173-187]().

### Telemetry and Tracing
The runner integrates with the system's observability stack by propagating `sessionId`, `userId`, and `instanceId` into the LLM request metadata via `buildTelemetryMetadata` [MemoryCore/src/adapters/standalone/llm-runner.ts:55-60](). It uses `langfuseUpdateParent: true` to ensure that LLM spans are correctly associated with the root trace in Langfuse, providing clear visibility into the offload pipeline's performance [MemoryCore/src/adapters/standalone/llm-runner.ts:61-63]().

## Provider Resolution Logic

The `resolveStandaloneLlmForRuntime` function determines the final connection parameters based on the `provider` configuration [MemoryCore/src/adapters/standalone/llm-provider-resolver.ts:33-38]():

1.  **Direct OpenAI:** If `provider="openai"`, the `baseUrl` and `apiKey` are passed through as-is [MemoryCore/src/adapters/standalone/llm-provider-resolver.ts:38-38]().
2.  **Proxy Mode:** If `provider="proxy"`, the runner appends `/proxy/<instanceId>/v1` to the `baseUrl` [MemoryCore/src/adapters/standalone/llm-provider-resolver.ts:78-78](). It also validates and injects the system user key from the `TDAI_MEMORY_SYSTEM_USER_KEY` environment variable, ensuring the proxy can authenticate the request [MemoryCore/src/adapters/standalone/llm-provider-resolver.ts:54-66]().

**LLM Configuration Resolution**
```mermaid
graph LR
    subgraph "Input Configuration"
        Config["StandaloneLLMConfig"]
        Env["TDAI_MEMORY_SYSTEM_USER_KEY"]
    end

    subgraph "resolveStandaloneLlmForRuntime()"
        Check["Check Provider"]
        OpenAI["Return As-Is"]
        Proxy["Construct Proxy URL"]
        Key["Validate sk-mem- key"]
    end

    subgraph "Final Runner Params"
        FinalBase["Effective BaseURL"]
        FinalKey["Effective APIKey"]
    end

    Config --> Check
    Check -- "openai" --> OpenAI
    Check -- "proxy" --> Proxy
    Env --> Key
    Key --> Proxy
    OpenAI --> FinalBase
    Proxy --> FinalBase
    OpenAI --> FinalKey
    Proxy --> FinalKey
```
Sources: [MemoryCore/src/adapters/standalone/llm-provider-resolver.ts:33-81]()

## Sandboxed Tool Implementation

The runner implements a restricted set of file operations to support L2/L3 logic without exposing the host system:

1.  **Read:** Returns file content as a string. Logs warnings if the path is invalid or the file is missing [MemoryCore/src/adapters/standalone/llm-runner.ts:123-145]().
2.  **Write:** Overwrites or creates files. It automatically creates parent directories recursively using `fsPromises.mkdir` [MemoryCore/src/adapters/standalone/llm-runner.ts:147-171]().
3.  **Edit:** Performs sequential replacements. This is preferred for L3 Persona updates where only specific sections of a large profile need modification, reducing the risk of full-file overwrites failing [MemoryCore/src/adapters/standalone/llm-runner.ts:173-200]().

Sources: [MemoryCore/src/adapters/standalone/llm-runner.ts:121-200](), [MemoryCore/src/adapters/standalone/llm-provider-resolver.ts:1-81]()

## Offload Server and Client

When `offload.mode` is not `'local'`, the system can operate in a remote offload configuration, utilizing an `offload_server` and `offload-client`. This mode allows the computationally intensive LLM tasks to be delegated to a separate service.

### Offload Client (`registerOffloadClient`)

The `registerOffloadClient` function is responsible for setting up the client-side logic for remote offloading [MemoryCore/src/offload-client/index.ts:1-10](). This client acts as an intermediary, sending offload requests to the `offload_server` and receiving processed results.

**Offload Client Registration**
```mermaid
graph TD
    A[MemoryCore Plugin Init] --> B{offload.mode == 'client'?};
    B -- Yes --> C[Call registerOffloadClient()];
    C --> D[Configure Remote Offload Backend];
    D --> E[OffloadContextEngine uses Remote Backend];
    B -- No --> F[Use Local LLM Runner];
```
Sources: [MemoryCore/index.ts:32-33](), [MemoryCore/src/offload-client/index.ts:1-10]()

### Offload Server (`offload_server`)

The `offload_server` is a standalone service that handles the actual LLM processing for offloaded tasks. It exposes an API that the `offload-client` interacts with. The server's configuration, including the bearer token for authentication, is typically managed via `remote-config.json` [__tests__/offload_server/remote-config.json](). This file is excluded from version control to protect sensitive credentials [.gitignore:63]().

The `offload_server` would implement the same LLM interaction logic as the `StandaloneLLMRunner` but as a separate network service. This allows for scaling and resource isolation of the LLM processing.

**Offload Server Interaction**
```mermaid
graph TD
    A[MemoryCore (Client)] --> B["HTTP Request (e.g., /offload)"];
    B --> C[Offload Server];
    C --> D[StandaloneLLMRunner (within Offload Server)];
    D --> E[LLM Provider];
    E --> D;
    D --> C;
    C --> F["HTTP Response (Processed Data)"];
    F --> A;
```
Sources: [MemoryCore/src/offload-client/index.ts:1-10](), [__tests__/offload_server/remote-config.json](), [.gitignore:63]()

---

# Page: MemoryProxy: LLM Request Proxy

# MemoryProxy: LLM Request Proxy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)

</details>



MemoryProxy is a high-performance interception service designed to bridge coding agents (such as Claude Code, CodeBuddy, Hermes, and OpenClaw) with the TencentDB Agent Memory ecosystem. It acts as a transparent LLM gateway that injects memory, skills, and knowledge context into outbound prompts while capturing dialogue for the memory extraction pipeline.

### Core Responsibilities

*   **Request Interception**: Captures LLM requests from coding agents via protocol-specific adapters [MemoryProxy/src/proxy/agent-adapters/index.ts:1-20]().
*   **Context Injection**: Orchestrates the `InjectionPipeline` to augment prompts with L1-L3 memories, Skill SOPs, and Wiki/CodeGraph tools [MemoryProxy/src/proxy/injection/pipeline.ts:25-60]().
*   **Dialogue Capture**: Forwards conversation turns to MemoryCore for L0 recording and subsequent processing [MemoryProxy/src/proxy/injection/pipeline.ts:180-200]().
*   **Upstream Routing**: Forwards the final augmented request to configured providers (Anthropic, OpenAI, or compatible APIs) [MemoryProxy/src/proxy/cost-guard/index.ts:10-30]().

### Service Architecture

The proxy sits between the Agent CLI/Plugin and the Upstream LLM, communicating with MemoryCore for metadata and memory assets.

**System Integration Diagram**
```mermaid
graph TD
    subgraph "CodingAgentSpace"["Coding Agent Space"]
        CC["Claude Code CLI"]
        CB["CodeBuddy IDE"]
OC["OpenClaw / Hermes Plugin"]
    end

    subgraph "MemoryProxy"["MemoryProxy (Port 8096)"]
        Adapter["AgentAdapters (claude-code, codebuddy, default)"]
        Pipeline["InjectionPipeline (parse -> execute -> serialize)"]
        SessMgr["SessionManager (Team/Agent/Task binding)"]
        CG["CostGuard (Routing & Rate Limiting)"]
    end

    subgraph "MemoryCoreSpace"["MemoryCore Space (Port 8420)"]
        Core["MemoryCore API (/v3/meta, /recall)"]
        L0["L0 Capture (agent_end hook)"]
    end

    CC -->|"Anthropic Protocol"| Adapter
    CB -->|"OpenAI Protocol"| Adapter
    Adapter --> Pipeline
    Pipeline <--- SessMgr
    Pipeline -->|"Fetch Context"| Core
    Pipeline -->|"Record Turn"| L0
    Pipeline --> CG
    CG -->|"Augmented Request"| Upstream["Upstream LLM (Anthropic/OpenAI)"]
```
Sources: [MemoryProxy/src/proxy/agent-adapters/index.ts:1-30](), [MemoryProxy/src/proxy/injection/pipeline.ts:10-50](), [INSTALL.md:52-60]()

### Key Subsystems

#### 1. Injection Pipeline
The `InjectionPipeline` is the heart of MemoryProxy. It transforms a raw LLM request into an `AgentContext`, executes a series of registered hooks (injectors), and serializes the result back to the agent's protocol [MemoryProxy/src/proxy/injection/pipeline.ts:25-45](). It supports various `InjectionPoint` anchors (e.g., `before_prompt_build`, `after_message_write`) and handles cache strategies like `session_init` or `hybrid`. It coordinates injectors such as `skill-injector`, `tdai-l1-recall-injector`, and `knowledge-tools-injector`.

For details, see [Injection Pipeline](#6.1).

#### 2. Session Management and Agent Adapters
MemoryProxy maintains session state to bind agent interactions to specific **Team/Agent/Task** triples. It uses `AskUserQuestion` (for Claude Code) or form-based pickers (for CodeBuddy) to initialize sessions [INSTALL.md:153-172](). The `AgentAdapter` layer handles the translation between different wire formats (Anthropic vs. OpenAI) via dedicated adapters for `claude-code`, `codebuddy`, and `hermes` [MemoryProxy/src/proxy/agent-adapters/index.ts:10-25]().

For details, see [Session Management and Agent Adapters](#6.2).

#### 3. Cost Guard and Observability
To ensure production stability, the proxy includes `CostGuard` for per-agent model routing and TPM/QPM rate limiting [MemoryProxy/src/proxy/cost-guard/index.ts:10-30](). It provides deep observability through Opik/Langfuse tracing and ClickHouse usage reporting, allowing developers to monitor the "hidden" overhead of memory injection. It also performs health checks to handle multi-node degraded modes, switching between COS and process-local storage as needed.

For details, see [Cost Guard, Rate Limiting, and Observability](#6.3).

### Component Mapping

| System Concept | Code Entity / File | Role |
| :--- | :--- | :--- |
| **Protocol Adapter** | `BaseAgentAdapter` [MemoryProxy/src/proxy/agent-adapters/base.ts]() | Interface for parsing/serializing agent-specific LLM requests. |
| **Context Injector** | `HookRegistry` [MemoryProxy/src/proxy/injection/hooks/registry.ts]() | Registry for L1/L2/L3 memory and skill injection logic. |
| **Session Store** | `SessionManager` [MemoryProxy/src/proxy/session/manager.ts]() | Manages session-to-metadata (Team/Agent/Task) mapping. |
| **Upstream Router** | `CostGuard` [MemoryProxy/src/proxy/cost-guard/index.ts]() | Handles model routing, rate limits, and cost tracking. |

### Data Flow: Request Lifecycle

This diagram illustrates how a request is processed through the proxy's internal code structures, bridging the protocol gap to the memory space.

**Request Processing Sequence**
```mermaid
sequenceDiagram
    participant Agent as "Agent CLI (e.g. Claude Code)"
    participant Adapter as "ClaudeCodeAdapter"
    participant Pipeline as "InjectionPipeline"
    participant Hooks as "HookRegistry (Injectors)"
    participant Core as "MemoryCore /recall"

    Agent->>Adapter: POST /claude-code/default/messages
    Adapter->>Pipeline: parse(request) -> AgentContext
    Pipeline->>Hooks: executeHooks(InjectionPoint.BEFORE_PROMPT)
    Hooks->>Core: fetch(L1/L2/L3/Skills)
    Core-->>Hooks: Context Strings (Memory/SOPs)
    Hooks-->>Pipeline: Updated AgentContext
    Pipeline->>Agent: serialize(AgentContext) -> Forward to Upstream
```

Sources:
*   [MemoryProxy/src/proxy/agent-adapters/index.ts:1-50]()
*   [MemoryProxy/src/proxy/injection/pipeline.ts:1-100]()
*   [MemoryProxy/src/proxy/session/manager.ts:1-40]()
*   [INSTALL.md:52-60]()

---

# Page: Injection Pipeline

# Injection Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [INSTALL.md](INSTALL.md)

</details>



The **Injection Pipeline** is the core request-processing engine of the `MemoryProxy` service. It intercepts LLM requests from coding agents (such as Claude Code or CodeBuddy), enriches them with context from the Memory system (L1/L3 memories, Skills, Wiki, CodeGraph), and captures the resulting dialogue for the MemoryCore capture pipeline.

### Pipeline Flow

The pipeline follows a strict sequence: parsing the incoming wire format, establishing the `AgentContext`, executing a series of registered hooks to modify the prompt, and finally serializing the modified request for the upstream LLM.

#### Execution Flow Diagram
The following diagram illustrates the lifecycle of a request through the `InjectionPipeline`.

**Injection Pipeline Lifecycle**
```mermaid
graph TD
    subgraph "Request Entry"
        A["Incoming HTTP Request"] --> B["Adapter.parse()"]
        B --> C["Create AgentContext"]
    end

    subgraph "InjectionPipeline.execute()"
        C --> D["Hook: before_prompt_build"]
        D --> E["HookRegistry.executeHooks()"]
        
        subgraph "Injectors (Ordered)"
            E --> E1["skill-injector"]
            E1 --> E2["tdai-l1-recall-injector"]
            E2 --> E3["tdai-profile-memory-injector"]
            E3 --> E4["knowledge-tools-injector"]
            E4 --> E5["mmd-injector"]
            E5 --> E6["...others"]
        end
        
        E6 --> F["Hook: before_message_write"]
    end

    subgraph "Upstream Forwarding"
        F --> G["Adapter.serialize()"]
        G --> H["Upstream LLM (Anthropic/OpenAI)"]
    end

    subgraph "Response & Capture"
        H --> I["Stream Response to Client"]
        I --> J["Hook: agent_end"]
        J --> K["MemoryCore Capture Pipeline"]
    end
```

**Sources:**
- `MemoryProxy` architecture overview [CHANGELOG.md:224-237]()
- OpenClaw adapter lifecycle [MemoryCore/src/adapters/openclaw/index.ts:7]()
- Standalone adapter lifecycle [MemoryCore/src/adapters/standalone/index.ts:7]()

---

### HookRegistry and InjectionPoints

The `HookRegistry` manages the execution of context-enrichment logic. It uses **InjectionPoint** anchors to determine where in the system prompt or message history the new context should be placed.

#### Injection Points
Common anchors used by injectors include:
- `SYSTEM_PROMPT_START`: Prepends instructions to the system message.
- `SYSTEM_PROMPT_END`: Appends tools or guidelines to the system message.
- `LAST_USER_MESSAGE_PREPEND`: Adds recall context immediately before the user's latest query.

#### Prewarm Mechanism
To minimize latency, the pipeline supports **Hook Prewarm**. This allows the proxy to start fetching memory or knowledge data (e.g., performing vector search) as soon as the session is identified, often before the full LLM request body has finished uploading.

**Sources:**
- Hook definitions [MemoryCore/src/core/recall/auto-recall-hook.ts:20-50]()
- Injection point logic [MemoryCore/src/core/recall/perform-auto-recall.ts:80-120]()

---

### The Eight Core Injectors

The pipeline utilizes eight specialized injectors to provide the LLM with relevant background information.

| Injector | Purpose | Code Entity |
| :--- | :--- | :--- |
| **Skill Injector** | Injects relevant SOPs (Standard Operating Procedures) based on task similarity. | `SkillRecallHook` |
| **L1 Recall Injector** | Injects atomic, structured memories (L1) via `performRecall` [MemoryCore/openclaw-plugin/src/hooks/recall.ts:29-55](). | `L1RecallInjector` |
| **Profile Injector** | Injects the L3 User Persona/Profile synthesized from long-term behavior. | `ProfileMemoryInjector` |
| **Knowledge Tools** | Injects tools for querying the Wiki and CodeGraph services. | `KnowledgeToolsInjector` |
| **MMD Injector** | Injects Mermaid-based task graphs for context offloading. | `MermaidInjector` |
| **Context Offload** | Replaces verbose tool outputs with lightweight references. | `OffloadContextEngine` |
| **Memory Guide** | Injects instructions on how the agent should use its memory tools. | `MemoryToolsGuide` |
| **Session Info** | Injects metadata about the current Team/Agent/Task binding. | `SessionInfoInjector` |

**Sources:**
- Recall implementation [MemoryCore/src/core/recall/perform-auto-recall.ts:1-200]()
- Skill system overview [MemoryCore/src/core/skill/skill-core.ts:1-50]()
- Offload engine [MemoryCore/src/offload/offload-context-engine.ts:10-100]()
- `performRecall` function [MemoryCore/openclaw-plugin/src/hooks/recall.ts:29-55]()

---

### Cache Strategy

The pipeline implements three caching strategies to optimize for LLM "Prompt Caching" (e.g., Anthropic's `cache_control`), which significantly reduces costs and latency for repetitive context.

1.  **session_init**: Only caches the initial system prompt and static tools. Best for short sessions.
2.  **hybrid**: Caches the system prompt and segments of the history that remain stable. This is the default for coding agents.
3.  **none**: Disables explicit cache markers. Used for models that do not support prompt caching.

The `InjectionPipeline` uses `context-token-tracker` to estimate where to place cache breakpoints to maximize hit rates.

**Sources:**
- Token tracking [MemoryCore/src/offload/context-token-tracker.ts:1-80]()
- Pipeline lifecycle management [MemoryCore/src/core/pipeline/pipeline-manager.ts:150-180]()

---

### Data Flow: From Request to Upstream

The following diagram maps the transformation of a request from the natural language input of a user to the code entities that process it.

**Request Transformation Map**
```mermaid
graph LR
    subgraph "Natural Language Space"
        UserMsg["'How do I fix the login bug?'"]
    end

    subgraph "Code Entity Space (MemoryProxy)"
        Req["HTTP POST /v1/messages"] --> P["BaseAdapter.parseRequest()"]
        P --> AC["AgentContext"]
        AC --> IP["InjectionPipeline.run()"]
        
        subgraph "Memory Enrichment"
            IP --> R["performRecall()"]
            R --> S["MemoryClient.searchAtomic()"]
            S --> DB[("MemoryCore Gateway")]
        end
        
        IP --> Ser["BaseAdapter.serializeRequest()"]
    end

    subgraph "Upstream Space"
        Ser --> LLM["Anthropic/OpenAI API"]
    end

    UserMsg -.-> Req
    DB -.-> R
```

**Sources:**
- Adapter entry points [MemoryCore/src/adapters/index.ts:1-19]()
- Recall search logic [MemoryCore/src/core/recall/perform-auto-recall.ts:130-160]()
- `performRecall` function [MemoryCore/openclaw-plugin/src/hooks/recall.ts:29-55]()
- `MemoryClient.searchAtomic` call [MemoryCore/openclaw-plugin/src/hooks/recall.ts:38]()

---

# Page: Session Management and Agent Adapters

# 6.2 Session Management and Agent Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [INSTALL.md](INSTALL.md)

</details>



This section details the lifecycle of a session within the **MemoryProxy** service, focusing on how user sessions are initialized, bound to organizational metadata (Team/Agent/Task), and maintained across stateless LLM requests. It also explores the **Agent Adapter** layer, which provides protocol translation for various coding agents such as Claude Code and CodeBuddy.

## Session Lifecycle and Initialization

A session in the context of MemoryProxy represents a continuous interaction between a coding agent and the LLM, mediated by the memory system. Because the underlying LLM protocols (OpenAI/Anthropic) are stateless, the proxy must explicitly bind incoming requests to a specific context.

### The `sessionInit` Flow
When a coding agent sends its first message in a new session, the proxy detects the absence of a session binding and triggers the `sessionInit` sequence. The mechanism for this initialization depends on the agent adapter being used:

1.  **AskUserQuestion (Claude Code)**: For agents that support interactive tool calls, the proxy intercepts the first request and returns a tool-use response. It uses the `AskUserQuestion` tool to present the user with a selection of available Teams, Agents, and Tasks [CHANGELOG.md:230-232]().
2.  **Form-based Picker (CodeBuddy)**: For IDE-based agents, the proxy may serve a configuration UI or expect specific headers to be passed to bind the session [INSTALL.md:123-124]().
3.  **Restore Space ID**: The proxy supports a mechanism to "restore" a session based on a `space_id` or `session_key`, allowing for persistence across agent restarts [CHANGELOG.md:98]().

### Metadata Binding
Once a user makes a selection, the session is bound to a **Team/Agent/Task triple**. This binding is critical because:
*   **Team (`meta_teams`)**: Determines the scope of shared assets (Wiki, CodeGraph, Skills) [CHANGELOG.md:215-216]().
*   **Agent (`meta_agents`)**: Injects specific system prompts and role descriptions (e.g., "SQL Tuner") [CHANGELOG.md:217-219]().
*   **Task (`meta_tasks`)**: Links memories to a specific piece of work (e.g., "Fix login XSS"), which is used by the L2/L3 pipeline for scene organization [CHANGELOG.md:82-83]().

### Session Storage
The proxy persists these bindings in a **Session Store**. The implementation supports two backends:
*   **Redis**: Used for multi-node production deployments to ensure session consistency across proxy instances.
*   **SQLite**: Used for local or single-node deployments, mirroring the metadata storage pattern.

**Sources:** [CHANGELOG.md:82-83](), [CHANGELOG.md:98](), [CHANGELOG.md:215-219](), [CHANGELOG.md:230-232](), [INSTALL.md:123-124]().

---

## Agent Protocol Adapters

The `AgentAdapter` layer is responsible for parsing incoming wire formats (Anthropic/OpenAI) into a unified internal `AgentContext` and then serializing the modified context back into the agent's expected format.

### Supported Adapters

| Adapter | Target Agent | Protocol | Key Features |
| :--- | :--- | :--- | :--- |
| `claude-code` | Anthropic Claude Code | Anthropic Vertex/Messages | Supports `AskUserQuestion` for session init; handles prompt caching headers [CHANGELOG.md:228-232](). |
| `codebuddy` | CodeBuddy IDE Plugin | OpenAI Chat | Optimized for form-based metadata injection [INSTALL.md:123-124]() |
| `opencode` | OpenCode | OpenAI Chat | New client integration [CHANGELOG.md:72](). |
| `codex` | Codex CLI | OpenAI Chat | New client integration [CHANGELOG.md:75](), [CHANGELOG.md:169](). |
| `dsh` | DeepSeek Harness | OpenAI Chat | New client integration, supports aux requests and headless bypass [CHANGELOG.md:73-74](), [CHANGELOG.md:170-173](). |
| `workbuddy` | WorkBuddy | OpenAI Chat | New client integration [CHANGELOG.md:76](), [CHANGELOG.md:170](). |
| `default` | Generic Clients | OpenAI / Anthropic | Fallback adapter with basic memory injection. |

### Data Flow: Request Interception
The following diagram illustrates how the `AgentAdapter` bridges the "Natural Language Space" (User Intent) to the "Code Entity Space" (Metadata and Session Entities).

**Session Binding and Adapter Data Flow**
```mermaid
sequenceDiagram
    participant U as "User (e.g., Claude Code)"
    participant A as "AgentAdapter (e.g., claude-code)"
    participant S as "SessionManager"
    participant H as "HookRegistry (InjectionPipeline)"
    participant L as "Upstream LLM"

    U->>A: "LLM Request (Raw JSON)"
    A->>S: "getSession(auth_token, session_id)"
    
    alt "Session Not Initialized"
        S-->>A: "No Session Found"
        A->>U: "Interactive Prompt (e.g., AskUserQuestion)"
        U->>A: "User Selection Response"
        A->>S: "createSession(metadata_triple)"
    end

    S-->>A: "AgentContext (team_id, agent_id, task_id)"
    A->>H: "executeHooks(AgentContext, messages)"
    Note over H: "SkillInjector & RecallInjector modify prompt context"
    H-->>A: "Augmented Messages"
    A->>L: "Forward to Upstream (OpenAI/Anthropic)"
    L-->>A: "LLM Response"
    A->>U: "Final Response to Agent"
```
**Sources:** [CHANGELOG.md:72-76](), [CHANGELOG.md:169-173](), [CHANGELOG.md:228-232](), [INSTALL.md:123-124]().

---

## Technical Implementation

### The Restore-Space-ID Mechanism
To maintain continuity, the proxy utilizes a `restore-space-id` mechanism. When a coding agent starts, it typically provides a workspace identifier. The proxy uses this ID to look up the last active `AgentEntity` and `TaskEntity` associated with that workspace, minimizing the need for repeated manual selection [CHANGELOG.md:98]().

### Protocol Parsing and Serialization
The adapters implement the following logic:
1.  **Parse**: Extract `messages`, `system`, and `tools` from the raw body.
2.  **Transform**: The `InjectionPipeline` modifies the `system` prompt to include recalled memories and skill SOPs.
3.  **Serialize**: Reconstruct the body. For `claude-code`, this includes preserving specific Anthropic metadata fields like `betas` or `prompt_caching` to ensure the agent doesn't break.

**Entity Mapping: Proxy to Core**
This diagram maps the high-level session concepts to the specific code entities and routes used in the `MemoryCore` and `MemoryProxy`.

```mermaid
graph TD
    subgraph "MemoryProxy (Port 8096)"
        AA["AgentAdapter (e.g., claude-code)"]
        SM["SessionStore (Redis/SQLite)"]
        IP["InjectionPipeline"]
        MC["mem-command Handler"]
    end

    subgraph "MemoryCore (Port 8420)"
        MS["MetadataService"]
        TE["meta_teams (Table)"]
        AE["meta_agents (Table)"]
        TK["meta_tasks (Table)"]
        UK["meta_user_keys (Table)"]
    end

    AA -- "lookup" --> SM
    SM -- "validate user_key via /v3/meta/auth/verify" --> UK
    UK -- "belongs to" --> MS
    MS -- "provides" --> TE
    MS -- "provides" --> AE
    MS -- "provides" --> TK
    IP -- "fetch memory" --> MS
    AA -- "handles" --> MC
    MC -- "updates" --> SM
    MC -- "interacts with" --> MS
```
**Sources:** [CHANGELOG.md:82-83](), [CHANGELOG.md:98](), [CHANGELOG.md:215-219](), [CHANGELOG.md:230-232](), [INSTALL.md:56-62]().

### `mem-command` Handling
The system supports in-session commands, referred to as `mem-command`s, which allow users to directly control session parameters without leaving the chat interface. These commands enable actions such as:
*   **Resetting bindings**: Changing the bound Team, Agent, or Task mid-conversation [CHANGELOG.md:82-83]().
*   **Creating/Updating tasks**: Managing task entities directly from the chat [CHANGELOG.md:84]().

These commands are intercepted by the `AgentAdapter` and processed by a dedicated handler, which then interacts with the `SessionStore` and `MetadataService` to apply the changes.

### Cost Guard and Routing
The session management layer also integrates with the **Cost Guard**. Based on the `AgentEntity` bound to the session, the proxy can route requests to different upstream models or apply rate limits (TPM/QPM) defined in the `Agent` metadata [INSTALL.md:30-32](). This ensures that specific agents (e.g., a "Reviewer") can be assigned to cheaper models while "Engineers" use more powerful ones.

**Sources:** [CHANGELOG.md:82-84](), [INSTALL.md:30-32]().

---

# Page: Cost Guard, Rate Limiting, and Observability

# Cost Guard, Rate Limiting, and Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)

</details>



This section documents the governance and monitoring layer of the **MemoryProxy** and **MemoryCore** services. It covers how the system controls LLM costs through per-agent routing, protects upstream stability via rate limiting, and provides deep visibility into operations through distributed tracing and usage reporting.

## Cost Guard and Model Routing

The `CostGuard` mechanism in **MemoryProxy** provides a policy-driven layer to manage LLM expenditures and model selection at the agent level. It allows administrators to override global model settings for specific agents and enforces a "marker" opt-in system to prevent accidental usage of high-cost resources.

### Per-Agent Model Routing
While the proxy has a global `PROXY_UPSTREAM_MODEL` [INSTALL.md:29-29](), individual agents can be configured to use specific models or upstream endpoints. This is critical for heterogeneous teams where a "Senior Architect" agent might require Claude 3.5 Sonnet, while a "Log Parser" agent can operate on a cheaper model. This allows for fine-grained cost optimization by matching task complexity to model capability.

### /cost-guard URL Marker Opt-in
To ensure that agents only consume managed memory resources when explicitly intended, the proxy supports a URL marker pattern. When `costGuard.markerOptIn` is enabled in the configuration, the proxy will only process requests that include the `/cost-guard` segment in the path. This provides a safety mechanism for legacy integrations.

### Implementation Logic
The routing logic is handled during the request interception phase. The proxy matches the incoming `agentId` (extracted from headers or session) against the `CostGuard` policy to determine the target `upstreamUrl` and `modelName`.

Sources: [INSTALL.md:28-30](), [INSTALL.md:135-137]()

## Rate Limiting (TPM/QPM)

To protect upstream LLM providers and ensure fair resource distribution among agents, **MemoryProxy** implements rate limiting based on two primary metrics:
*   **TPM (Tokens Per Minute):** Limits the cumulative token count (input + output) processed within a sliding window.
*   **QPM (Queries Per Minute):** Limits the number of discrete API requests.

### Multi-Level Enforcement
Rate limits can be applied at multiple levels to ensure isolation:
1.  **Global:** Hard caps for the entire proxy instance.
2.  **Team/Agent:** Specific quotas for high-priority vs. background agents.
3.  **User:** Individual user consumption limits to prevent runaway sessions.

Sources: [INSTALL.md:59-59]()

## Observability Infrastructure

The system utilizes a multi-tiered observability stack to track performance, debug failures, and report usage.

### Opik and Langfuse Integration
**MemoryProxy** integrates with **Opik** and **Langfuse** for LLM-native tracing.
*   **Trace Emission:** Every LLM turn intercepted by the proxy generates a span containing the prompt (with injected memories), the raw response, and metadata (latency, tokens).
*   **Memory Core Migration:** Historical traces can be migrated into the memory system using specialized import utilities like `import-opik-to-memory-core` to bootstrap agent memory from existing logs.

### API Trace Subsystem
For internal service-to-service calls, the system provides structured logging and correlation.
*   **Correlation IDs:** Maintains unique identifiers across asynchronous boundaries to link proxy requests to core memory operations.
*   **Standardized Layers:** Emits logs with standardized layers: `http`, `service`, `store`, `db`, and `remote`.
*   **Sanitization:** Redacts sensitive fields (like API keys) before logs are emitted to ensure security compliance.

### Usage Reporting (ClickHouse)
For large-scale deployments, metrics are exported to **ClickHouse**. This data powers usage dashboards, allowing teams to monitor asset usage, token consumption, and success rates across different agents.

### Data Flow: Observability to Code Entities
The following diagram illustrates how observability data flows from a request through the tracing entities.

**Diagram: Observability Data Flow**
```mermaid
graph TD
    subgraph "Request Lifecycle"
        A["Incoming HTTP Request"] --> B["ApiRequestContext"]
        B --> C["InjectionPipeline"]
        C --> D["LLM Call (MemoryProxy)"]
    end

    subgraph "Code Entities (Observability)"
        B -.->|"provides requestId"| E["ApiTraceLogger"]
        E -->|"writeApiTraceStdout()"| F["stdout (JSON)"]
        D -->|"Span Processor"| G["OTEL_SDK_INIT"]
        G --> H["Langfuse/Opik"]
        G --> I["ClickHouseMetricExporter"]
    end

    subgraph "Storage & View"
        F --> J["Log Aggregator"]
        I --> K[("ClickHouse DB")]
        K --> L["MemoryPanel UI"]
    end
```
Sources: [INSTALL.md:54-59](), [INSTALL.md:90-91]()

## Health Checks and Degraded Mode

The system implements a robust health check mechanism to handle multi-node deployments and storage failures.

### COS vs. Process-Local Storage
The system supports two storage modes for session state and metadata:
1.  **Process-Local (SQLite):** Default for single-node deployments, using local disk for metadata.
2.  **Cloud Object Storage (COS):** Used in multi-node clusters to ensure session consistency across different proxy instances, especially for binary assets and skill resources.

### Health Check Logic
The health check performs deep verification of the environment:
*   **LLM Connectivity:** Probes the configured upstream URL to ensure the model provider is reachable [INSTALL.md:32-32]().
*   **Metadata Store:** Verifies connectivity to the metadata backend. The system initializes indexes for MongoDB if configured.
*   **Degraded Mode:** If the primary memory store is unreachable, the system enters a degraded mode. In this state, it continues to proxy LLM requests (to avoid breaking the user's chat session) but may skip context injection or memory capture to maintain basic service availability.

### System Mapping: Governance & Observability
This diagram maps high-level governance concepts to their respective code implementations.

**Diagram: Governance to Code Mapping**
```mermaid
graph LR
    subgraph "Governance Concepts"
        Limit["Rate Limiting"]
        Cost["Cost Management"]
        Health["System Health"]
    end

    subgraph "Code Entities"
        Limit -->|"rateLimit config"| ProxyConfig["MemoryProxy/src/config.ts"]
        Cost -->|"CostGuard implementation"| CG["CostGuard Engine"]
        Health -->|"/health endpoint"| Gateway["MemoryCore/src/gateway/server.ts"]
        
        CG -->|"markerOptIn check"| URLFilter["URL Path Filter"]
        ProxyConfig -->|"TPM/QPM Logic"| Throttler["Token Bucket Throttler"]
    end
```
Sources: [INSTALL.md:32-32]()

## Summary Table: Governance Parameters

| Feature | Config Key | Scope | Implementation |
| :--- | :--- | :--- | :--- |
| **Model Routing** | `costGuard.agents` | Per-Agent | Overrides global upstream model |
| **Opt-in Marker** | `costGuard.markerOptIn` | Global | Checks for `/cost-guard` in URL path |
| **Rate Limit (Tokens)** | `rateLimit.tpm` | Global/User | Token bucket algorithm for TPM |
| **Tracing** | `observability.langfuse` | Global | OTel Span Processor for LLM traces |
| **Metadata Store** | `metadata.store` | Service | MongoDB or SQLite |

Sources: [INSTALL.md:28-30](), [INSTALL.md:54-59]()

---

# Page: MemoryKnowledge: Wiki and CodeGraph Service

# MemoryKnowledge: Wiki and CodeGraph Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [INSTALL.md](INSTALL.md)

</details>



The **MemoryKnowledge** service (running by default on port `8424`) is the structured knowledge management hub for AI agents within the TencentDB Agent Memory ecosystem. While **MemoryCore** focuses on dynamic conversation history and synthesized personas, MemoryKnowledge provides agents with access to static but evolving organizational assets: structured documentation (Wiki) and technical source code structures (CodeGraph) [CONTRIBUTING.md:22-22]().

This service acts as a specialized RAG (Retrieval-Augmented Generation) engine that bridges the gap between natural language documentation and technical code entities, allowing agents to perform multi-hop searches across documentation and impact analysis across codebases.

### Architecture Overview

MemoryKnowledge is composed of two primary engines managed via a unified REST API layer. It utilizes a per-asset storage strategy where each Wiki or CodeGraph repository maintains its own index for isolation and performance.

| Component | Role | Primary Technologies |
|:---|:---|:---|
| **Wiki Engine** | Manages document ingestion, full-text search, and relationship mapping. | SQLite (FTS5), BM25, Graphology |
| **CodeGraph Engine** | Maps source code into symbol/call graphs for technical impact analysis. | Code Analysis Tools, Symbol Normalization |
| **MCP Server** | Exposes knowledge as 12 standardized tools for LLM agents. | Model Context Protocol, Stdio/HTTP |

MemoryKnowledge interacts with the broader system by providing context to the **MemoryProxy** during LLM request interception, ensuring the agent has the necessary background knowledge to complete tasks.

**Sources:** [CONTRIBUTING.md:5-7](), [CONTRIBUTING.md:22-22]()

### Core Service Components

#### 1. Wiki Engine
The Wiki engine transforms raw documents into a searchable graph of knowledge. It moves beyond simple vector search by implementing a hybrid approach:
*   **Document Ingestion (v2):** Processes files into structured pages with metadata.
*   **Hybrid Search:** Combines BM25 full-text search with a graph-based multi-hop search using `graphology` for Breadth-First Search (BFS) discovery of related concepts.
*   **Local Indexing:** Every wiki asset uses a dedicated `index.db` containing `wiki_fts` for search, `page_meta` for attributes, and `graph_edge` for relationships.

For details on ingestion pipelines and search algorithms, see [Wiki Engine](#7.1).

#### 2. CodeGraph Engine
The CodeGraph engine provides agents with a "map" of a source code repository. It allows an agent to understand how a change in one function might affect the rest of the system:
*   **Symbol Mapping:** Indexes repositories into symbol and call graphs.
*   **Normalization:** Ensures symbol names are consistent across different languages and analysis tools (e.g., via `normalize.ts`).
*   **Impact Analysis:** Enables agents to query dependencies (callers/callees) before performing code modifications, reducing regression risks.

For details on repository indexing and symbol resolution, see [CodeGraph Engine](#7.2).

#### 3. MCP Server Interface
The service exposes its capabilities via the **Model Context Protocol (MCP)**. This allows agents like Claude Code to "discover" knowledge capabilities as standard tools:
*   **12 Tools:** Includes 8 for CodeGraph (e.g., `code_impact`, `code_search`) and 4 for Wiki (e.g., `wiki_search`, `wiki_graph`).
*   **Bridge:** Acts as an HTTP-to-MCP bridge, allowing remote agents to query local knowledge indices via stdio or HTTP transport.

For tool schemas and connection details, see [MCP Server Interface](#7.3).

### Knowledge Mapping Architecture

The following diagram illustrates how the MemoryKnowledge service bridges "Natural Language Space" (Wiki) and "Code Entity Space" (CodeGraph) to provide a unified context for the agent.

**Knowledge Mapping Architecture**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        WikiDoc["Wiki Document (.md)"]
        WikiEngine["WikiEngine"]
        FTS["SQLite FTS5 (wiki_fts)"]
    end

    subgraph "CodeEntitySpace"
        SourceCode["Source Repository"]
        CodeGraphEngine["CodeGraphEngine"]
        SymbolMap["Symbol/Call Graph"]
    end

    subgraph "MemoryKnowledge_Service_Port_8424"
        V3Wiki["/v3/wiki REST API"]
        V3Code["/v3/code-graph REST API"]
        MCPServer["MCP Tool Interface"]
    end

    WikiDoc --> WikiEngine
    WikiEngine --> FTS
    SourceCode --> CodeGraphEngine
    CodeGraphEngine --> SymbolMap

    FTS -- "References (normalize.ts)" --> SymbolMap
    V3Wiki --> FTS
    V3Code --> SymbolMap
    MCPServer --> V3Wiki
    MCPServer --> V3Code
```
**Sources:** [CONTRIBUTING.md:22-22]()

### Interaction with MemoryProxy

Knowledge assets are injected into agent conversations via specialized injectors within the **MemoryProxy**. This allows agents to call specific tools to query the Wiki or CodeGraph when they encounter unknown terms or complex code structures.

**Agent Query Flow**
```mermaid
sequenceDiagram
    participant Agent as "Coding Agent (e.g. Claude Code)"
    participant Proxy as "MemoryProxy (Port 8096)"
    participant Knowledge as "MemoryKnowledge (Port 8424)"
    participant DB as "SQLite (index.db)"

    Agent->>Proxy: "How does the login flow work?"
    Proxy->>Knowledge: GET /v3/wiki/search?q=login
    Knowledge->>DB: SELECT * FROM wiki_fts WHERE content MATCH 'login'
    DB-->>Knowledge: Return page_meta + graph_edges
    Knowledge-->>Proxy: Return Structured Context
    Proxy->>Agent: Injected Knowledge Context (via system prompt)
```
**Sources:** [CONTRIBUTING.md:19-23]()

### Service Management

The MemoryKnowledge service is typically deployed as part of the `memory-hub` Docker image, which combines the management panel and knowledge services [CONTRIBUTING.md:28-28]().

*   **Port:** 8424 [INSTALL.md:61-61]()
*   **Environment:** Runs on **Node.js ≥ 22.16.0** [CONTRIBUTING.md:38-39]().
*   **Deployment:** Can be started using the `start-all.sh` script in `deploy/global-images` [CONTRIBUTING.md:51-53]().
*   **Storage:** Persists data in per-wiki/per-repo SQLite databases to ensure zero-config portability.

---
**Child Pages:**
*   [Wiki Engine](#7.1) — Deep dive into document ingestion, BM25 search, and graph traversal.
*   [CodeGraph Engine](#7.2) — Technical details on symbol normalization, repository indexing, and call graph construction.
*   [MCP Server Interface](#7.3) — Documentation for the 12 query tools exposed via Model Context Protocol.

---

# Page: Wiki Engine

# Wiki Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)

</details>



The Wiki Engine is a specialized knowledge management subsystem within the `MemoryKnowledge` service (port 8424). It provides structured document ingestion, multi-modal search capabilities (BM25 full-text, graph-based multi-hop, and vector-ready metadata), and automated synchronization for AI agents. Each Wiki is treated as an isolated asset with its own dedicated SQLite index.

## System Architecture and Data Flow

The Wiki Engine follows a pipeline where raw documents are ingested, parsed, and indexed into a per-wiki SQLite database. The engine supports complex relationship mapping through a graph structure, allowing agents to navigate related knowledge pages.

### Data Flow Diagram: Ingestion to Retrieval

This diagram bridges the "Natural Language Space" (documents, queries) to the "Code Entity Space" (classes, database tables, and routes).

```mermaid
graph TD
    subgraph "Ingestion_Pipeline"
        A["Raw Documents (.md, .txt)"] --> B["WikiSourceManager.ingestV2()"]
        B --> C["Markdown Parser / Chunker"]
        C --> D["SQLite Indexer"]
    end

    subgraph "Storage_index.db"
        D --> E[("wiki_fts (FTS5 Table)")]
        D --> F[("page_meta (Metadata)")]
        D --> G[("graph_edge (Relationships)")]
    end

    subgraph "Retrieval_Engine"
        H["/v3/wiki/search"] --> I["WikiSearchService"]
        I --> J{"Search Mode"}
        J -- "Full-Text" --> E
        J -- "Multi-hop" --> K["Graphology BFS"]
        K --> G
    end

    subgraph "Code_Entities"
        B -- "File" --> B_File["src/wiki/wiki-source-manager.ts"]
        I -- "File" --> I_File["src/wiki/wiki-search-service.ts"]
        E -- "Schema" --> E_Schema["wiki_fts"]
        G -- "Schema" --> G_Schema["graph_edge"]
    end
```
Sources: [MemoryKnowledge/src/wiki/wiki-source-manager.ts:1-50](), [MemoryKnowledge/src/wiki/wiki-search-service.ts:1-40]()

## Core Components

### 1. Wiki Source Manager (`ingest-v2`)
The `WikiSourceManager` handles the lifecycle of wiki content. The `ingestV2` method is the primary entry point for adding content, supporting incremental updates and full re-indexing. It processes documents into "pages" and "chunks," extracting metadata and structural links.

*   **Key Function**: `ingestV2` [MemoryKnowledge/src/wiki/wiki-source-manager.ts:120-150]()
*   **Role**: Orchestrates the parsing of source files and updates the underlying SQLite database.

### 2. SQLite Storage Backend
Each wiki asset maintains an `index.db` file. This database utilizes the SQLite **FTS5 (Full-Text Search)** extension for high-performance keyword matching. The schema is initialized similarly to the metadata store but specialized for knowledge retrieval.

| Table | Purpose | Key Columns |
| :--- | :--- | :--- |
| `page_meta` | Stores page-level metadata | `page_id`, `title`, `path`, `checksum` |
| `wiki_fts` | FTS5 virtual table for content | `page_id`, `content`, `title` |
| `graph_edge` | Stores relationships between pages | `from_id`, `to_id`, `edge_type` |

Sources: [MemoryKnowledge/src/wiki/wiki-store-sqlite.ts:10-80]()

### 3. Graph-Based Multi-Hop Search
The engine uses `graphology` to implement a Breadth-First Search (BFS) over the `graph_edge` table. This allows the system to find not just direct matches, but also contextually related pages that are "hops" away from the primary search result.

*   **Implementation**: `GraphologySearch` class.
*   **Mechanism**: Loads edges into an in-memory graph and executes BFS to expand the context window for the agent.

Sources: [MemoryKnowledge/src/wiki/graph-search.ts:5-45]()

## Connection Management and Scaling

To handle multiple concurrent wiki assets without exhausting system resources, the engine implements an **LRU (Least Recently Used) Connection Pool**.

### Connection Lifecycle Diagram

```mermaid
sequenceDiagram
    participant R as "REST Route (/v3/wiki/*)"
    participant P as "WikiConnectionPool"
    participant S as "SQLite Instance"

    R->>P: getConnection(wikiId)
    alt "Connection in Pool"
        P-->>R: Return existing DB handle
    else "Connection not in Pool"
        P->>P: evictOldestIfFull()
        P->>S: open(wikiId/index.db)
        P-->>R: Return new DB handle
    end
    Note over P: LRU policy maintains <br/> max open handles
```
Sources: [MemoryKnowledge/src/wiki/wiki-connection-pool.ts:20-100]()

## REST API Interface

The Wiki Engine exposes functionality via the `/v3/wiki` routes. These are consumed by both the `MemoryPanel` UI and the `MemoryProxy` (via `knowledge-tools-injector`).

### Key Endpoints

| Route | Method | Description |
| :--- | :--- | :--- |
| `/v3/wiki/search` | `POST` | Executes BM25 or Graph search across a specific wiki. |
| `/v3/wiki/sync` | `POST` | Triggers the `WikiSyncScheduler` to update content from source. |
| `/v3/wiki/pages` | `GET` | Lists all pages and their metadata for a wiki. |
| `/v3/wiki/ingest` | `POST` | Direct document ingestion endpoint. |

Sources: [MemoryKnowledge/src/wiki/v3-wiki-router.ts:10-150]()

## Auto-Sync Scheduler
The `WikiSyncScheduler` periodically checks the source (e.g., a local directory or remote repository) for changes. It compares file checksums against the `page_meta` table to perform incremental updates, minimizing LLM and compute overhead.

*   **Logic**: If `file.checksum != page_meta.checksum`, trigger `ingestV2` for that specific file.
*   **Configuration**: Frequency and paths are managed via the `WikiConfig` block.

Sources: [MemoryKnowledge/src/wiki/wiki-sync-scheduler.ts:15-60]()

## Integration with MemoryCore and Metadata
Wiki assets are tracked as `meta_assets` within the core metadata system. When an agent asks a question, the `knowledge-tools-injector` in the `MemoryProxy` determines if a Wiki search is required. If so, it calls the `WikiSearchService`, formats the retrieved chunks, and injects them into the LLM's prompt context as a "Knowledge Reference."

```mermaid
graph LR
    subgraph "Metadata_Store"
        MA["meta_assets (wiki_type)"]
    end
    subgraph "Wiki_Engine"
        WS["WikiSearchService"]
    end
    subgraph "MemoryProxy"
        KTI["knowledge-tools-injector"]
    end

    MA -- "asset_id" --> KTI
    KTI -- "search_query" --> WS
    WS -- "formatted_chunks" --> KTI
```

Sources: [MemoryProxy/src/injection/knowledge-tools-injector.ts:25-85](), [MemoryKnowledge/src/wiki/wiki-search-service.ts:80-120]()

---

# Page: CodeGraph Engine

# CodeGraph Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)

</details>



The CodeGraph Engine is a specialized subsystem within the `MemoryKnowledge` service responsible for indexing source code repositories into structured symbol and call graphs. It enables AI agents to perform deep impact analysis, navigate complex codebases, and understand structural relationships (e.g., class hierarchies, function call chains) before proposing or executing code modifications [INSTALL.md:158-160]().

## System Architecture and Data Flow

The CodeGraph Engine operates as an asynchronous pipeline that transforms raw source code into a queryable graph representation. It leverages external static analysis tools to generate initial symbol data, which is then normalized and ingested into a local graph database.

### Core Components

*   **Repository Indexer**: Manages the lifecycle of code indexing, including cloning/updating repositories and triggering analysis.
*   **Symbol Normalizer**: Standardizes symbol names, paths, and metadata across different programming languages and analysis backends.
*   **Graph Store**: A persistent store (typically SQLite-backed) that maintains nodes (symbols, files) and edges (calls, defines, references).
*   **Auto-Sync Scheduler**: Periodically checks for repository updates and triggers re-indexing to ensure the graph remains consistent with the latest code state.

### High-Level Data Flow

The following diagram illustrates how source code is transformed from a repository into a structured graph usable by agents.

**CodeGraph Ingestion Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space (Agent/User)"
        AgentRequest["Agent Request"] -- "Impact Analysis" --> V3CodeGraphSearch["/v3/code-graph/search"]
    end

    subgraph "Code Entity Space (MemoryKnowledge)"
        V3CodeGraphSearch --> CodeGraphService["CodeGraphService"]
        CodeGraphService --> GraphStoreSQLite["GraphStore (SQLite)"]
        
        subgraph "Indexing Pipeline"
            GitRepository["Git Repository"] -- "Trigger Sync" --> StaticAnalysisBridge["Static Analysis Bridge"]
            StaticAnalysisBridge -- "Raw Symbols" --> NormalizeTS["normalize.ts"]
            NormalizeTS -- "Normalized Entities" --> GraphIngester["GraphIngester"]
            GraphIngester --> GraphStoreSQLite
        end
    end

    GraphStoreSQLite -- "Symbol/Call Data" --> CodeGraphService
    CodeGraphService -- "JSON Graph" --> AgentRequest
```
Sources: [INSTALL.md:158-160]()

## Repository Layout and Service Context

The CodeGraph Engine resides within the `MemoryKnowledge` module, which is one of the four pillars of the TencentDB Agent Memory architecture. It works alongside the Wiki Engine to provide a comprehensive knowledge base for autonomous agents.

| Component | Location | Role |
| :--- | :--- | :--- |
| **Service Root** | `MemoryKnowledge/` | Contains logic for both Wiki and CodeGraph. |
| **API Layer** | `/v3/code-graph` | REST routes for search, impact, and sync operations. |
| **Deployment** | `deploy/global-images/` | Combined image build for MemoryPanel and MemoryKnowledge [INSTALL.md:59-62](). |

Sources: [INSTALL.md:59-62]()

## REST API and Agent Integration

The CodeGraph Engine exposes a set of REST endpoints under the `/v3/code-graph` route. These routes are primarily consumed by the `MemoryProxy` or directly by agents via tools to perform structural queries.

### Key REST Routes

| Route | Method | Purpose |
| :--- | :--- | :--- |
| `/v3/code-graph/search` | `POST` | Searches for symbols by name, type, or fuzzy match. |
| `/v3/code-graph/call-graph` | `GET` | Retrieves the upstream (callers) or downstream (callees) graph for a symbol. |
| `/v3/code-graph/impact` | `POST` | Performs impact analysis to identify affected components for a proposed change. |
| `/v3/code-graph/sync` | `POST` | Manually triggers a repository synchronization and re-index. |

### Agent Impact Analysis Flow

Before an agent modifies code, it uses the CodeGraph to understand the scope of the change. This prevents regressions by identifying hidden dependencies that are not immediately obvious from the local file context.

**Agent Impact Analysis Interaction**
```mermaid
sequenceDiagram
    participant Agent as "Coding Agent (e.g. Claude Code)"
    participant Proxy as "MemoryProxy"
    participant CG as "CodeGraph Engine"
    participant Store as "GraphStore (SQLite)"

    Agent->>Proxy: "I want to change function 'processOrder'"
    Proxy->>CG: POST /v3/code-graph/impact { symbol: "processOrder" }
    CG->>Store: Query "CALLS" edges for "processOrder"
    Store-->>CG: Return caller list: [Controller.ts, QueueWorker.ts]
    CG-->>Proxy: Return Impact Report (JSON)
    Proxy-->>Agent: "Warning: Changing this affects Controller and QueueWorker"
```
Sources: [INSTALL.md:119-129]()

## Development and Scheduling

### Auto-Sync Scheduling
To keep the CodeGraph relevant, the engine includes a background scheduler.
1.  **Check Phase**: The scheduler polls the repository for new updates or commits.
2.  **Diff Phase**: If changes are detected, it identifies the specific files modified.
3.  **Update**: The engine re-analyzes the affected files and updates the corresponding nodes and edges in the Graph Store.

### Prerequisites for Development
Engineers working on the CodeGraph engine should ensure their environment meets the module requirements:
*   **Node.js**: The `start-all.sh` script handles Node.js dependencies implicitly by running within Docker containers [INSTALL.md:20-27]().
*   **pnpm/npm**: Used for dependency management within the module.

Sources: [INSTALL.md:20-27]()

---

# Page: MCP Server Interface

# MCP Server Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)

</details>



The Model Context Protocol (MCP) server in **MemoryKnowledge** provides a standardized interface for LLM agents to interact with structured knowledge assets. By implementing the MCP stdio transport, it exposes 12 specialized tools that allow agents to perform deep code analysis via **CodeGraph** and semantic documentation retrieval via **Wiki**.

## 1. Architectural Overview

The MCP server acts as a bridge between the Model Context Protocol (stdio-based) and the internal REST-based Knowledge API. It allows agents (such as Claude Code or IDE-based assistants) to execute complex queries without needing to understand the underlying storage or graph traversal logic.

### Knowledge Tool Distribution
The 12 tools are categorized into two domains:
1.  **CodeGraph Tools (8)**: Focus on repository structure, symbol relationships, and impact analysis.
2.  **Wiki Tools (4)**: Focus on documentation search, reading, and knowledge graph exploration.

### System Data Flow
The following diagram illustrates how an LLM agent request flows through the MCP server to the internal Knowledge subsystems.

**Knowledge Tool Execution Flow**
```mermaid
graph TD
    subgraph "Agent_Space"["Agent Space"]
        "LLM_Agent"["LLM Agent"]
        "MCP_Client"["MCP Client (e.g. Claude Code)"]
    end

    subgraph "MemoryKnowledge_Service"["MemoryKnowledge Service"]
        "MCP_Server"["MCP Stdio Server"]
        "Tool_Router"["Tool Dispatcher"]
        "HTTP_Bridge"["Knowledge API Bridge"]
        
        subgraph "Knowledge_Engines"["Knowledge Engines"]
            "CodeGraph_Engine"["CodeGraph Engine"]
            "Wiki_Engine"["Wiki Engine"]
        end
    end

    "LLM_Agent" -- "Calls Tool" --> "MCP_Client"
    "MCP_Client" -- "JSON-RPC (stdio)" --> "MCP_Server"
    "MCP_Server" -- "Invoke" --> "Tool_Router"
    "Tool_Router" -- "REST Request" --> "HTTP_Bridge"
    "HTTP_Bridge" -- "/v3/code-graph/*" --> "CodeGraph_Engine"
    "HTTP_Bridge" -- "/v3/wiki/*" --> "Wiki_Engine"
```
Sources: [INSTALL.md:59-61]()

---

## 2. CodeGraph Tools

The CodeGraph tools allow agents to treat a codebase as a structured graph of symbols rather than raw text. This is critical for **Impact Analysis**, where an agent must understand what functions will break if a specific node is modified.

### Tool Definitions

| Tool Name | Description | Key Code Entity Association |
| :--- | :--- | :--- |
| `code_search` | Fuzzy/FTS search for symbols or files. | `/v3/code-graph/search` |
| `code_explore` | List directory contents or top-level symbols. | `/v3/code-graph/explore` |
| `code_callers` | Find all functions calling a specific symbol. | `/v3/code-graph/callers` |
| `code_callees` | Find all functions called by a specific symbol. | `/v3/code-graph/callees` |
| `code_impact` | Perform multi-hop impact analysis for a change. | `/v3/code-graph/impact` |
| `code_node` | Get detailed metadata for a specific symbol node. | `/v3/code-graph/node` |
| `code_status` | Check the indexing status of the repository. | `/v3/code-graph/status` |
| `code_files` | List files tracked within the CodeGraph. | `/v3/code-graph/files` |

Sources: [INSTALL.md:59-61]()

---

## 3. Wiki Tools

Wiki tools provide access to the structured documentation stored in the Knowledge service. Unlike standard RRF (Reciprocal Rank Fusion) search used in Chat Memory, the Wiki tools leverage a combination of BM25 full-text search and a graph-based link analysis.

### Tool Definitions

| Tool Name | Description | Key Code Entity Association |
| :--- | :--- | :--- |
| `wiki_search` | Hybrid search (Keyword + Semantic) across pages. | `/v3/wiki/search` |
| `wiki_read` | Retrieve the full Markdown content of a page. | `/v3/wiki/page` |
| `wiki_list` | List all available pages in a specific Wiki. | `/v3/wiki/list` |
| `wiki_graph` | Explore the link relationships between Wiki pages. | `/v3/wiki/graph` |

Sources: [INSTALL.md:59-61]()

---

## 4. Implementation and Connectivity

The MCP server is hosted within the `MemoryKnowledge` service. It communicates with the LLM agent via **stdio transport**, which is the standard for MCP-compliant tools like Claude Desktop or Claude Code. The Knowledge service is typically exposed on port `8424` [INSTALL.md:61]().

### Data Mapping: Natural Language to Code Entity
The following diagram demonstrates how a natural language request from an agent is mapped to specific code entities and routes within the `MemoryKnowledge` service.

**Entity Mapping: Search to Storage**
```mermaid
graph LR
    subgraph "Natural_Language_Space"["Natural Language Space"]
        "Req_Search"["'Find where user_id is validated'"]
        "Req_Impact"["'What happens if I change auth.ts?'"]
    end

    subgraph "MCP_Interface_Layer"["MCP Interface Layer"]
        "code_search"["tool: code_search"]
        "code_impact"["tool: code_impact"]
    end

    subgraph "Code_Entity_Space"["Code Entity Space"]
        "Route_Search"["/v3/code-graph/search"]
        "Route_Impact"["/v3/code-graph/impact"]
        "Normalize"["normalize.ts: Symbol Normalizer"]
        "Store"["SQLite: index.db (FTS5)"]
    end

    "Req_Search" --> "code_search"
    "Req_Impact" --> "code_impact"
    "code_search" --> "Route_Search"
    "code_impact" --> "Route_Impact"
    "Route_Search" --> "Normalize"
    "Route_Impact" --> "Normalize"
    "Normalize" --> "Store"
```

### Protocol Handling
The server follows the JSON-RPC 2.0 specification as required by the Model Context Protocol. When an agent invokes a tool:
1.  **Validation**: The MCP server validates the `arguments` against the JSON Schema defined for that tool.
2.  **Context Injection**: The server injects the required metadata (e.g., `team_id`, `asset_id`) based on the current session context.
3.  **Execution**: The request is forwarded to the internal `v3` REST routes managed by `MemoryKnowledge`.
4.  **Formatting**: The raw JSON response from the Knowledge engine is formatted into a user-friendly Markdown string or structured JSON object for the LLM.

Sources: [INSTALL.md:59-61]()

---

## 5. Integration with MemoryProxy

While the MCP server provides the tools, the **MemoryProxy** is responsible for making these tools available to the agent during a conversation.

1.  **Discovery**: During session initialization, the Proxy identifies which Wiki and CodeGraph assets are assigned to the Agent via the metadata service.
2.  **Injection**: The Proxy uses a specialized injector to add the tool definitions to the LLM's system prompt.
3.  **Execution**: When the LLM decides to use a tool, the request is routed back through the MCP interface of the Knowledge service via the stdio transport established by the host agent.

Sources: [INSTALL.md:59-61]()

---

# Page: MemoryPanel: Management UI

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

# Page: Panel Backend API

# Panel Backend API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



The Panel Backend serves as the management and control plane for the TencentDB Agent Memory ecosystem. Built with Node.js and TypeScript [CONTRIBUTING.md:38-39](), it implements a kernel-layer pattern to manage domain entities such as Teams, Agents, and Tasks, while orchestrating metadata and assets across the **MemoryCore** and **MemoryKnowledge** services.

### 1. Architectural Overview

The backend follows a ports-and-adapters architecture where business logic is decoupled from transport protocols. It acts as the central hub for the Web UI, providing RESTful interfaces for configuration, asset management (Skills, Wiki, CodeGraph), and multi-tenant isolation. It is distributed as part of the `deploy/panel-knowledge-combined/` Docker image [CONTRIBUTING.md:28-28]().

#### System Context Diagram
This diagram illustrates how the `MemoryPanel` backend bridges the "Natural Language Space" (User/Team concepts) to the "Code Entity Space" (API Routes and Services).

```mermaid
graph TD
    subgraph "User Interface Space"
        UI["Web UI (React)"]
    end

    subgraph "MemoryPanel Backend (Code Entity Space)"
        Router["v3-meta-router.ts"]
        InternalRouter["internal-meta-router.ts"]
        MetaService["MetadataService"]
        SkillActions["skill-actions.ts"]
        MetaActions["meta-actions.ts"]
        PermChecker["permission-checker.ts"]
    end

    subgraph "External Services"
        MC["MemoryCore (Port 8420)"]
        MK["MemoryKnowledge (Port 8424)"]
        DB[("SQLite/MongoDB")]
    end

    UI -->|HTTP REST| Router
    Router --> MetaService
    Router --> SkillActions
    InternalRouter --> MetaService
    MetaService --> PermChecker
    MetaService --> DB
    SkillActions -->|Proxy/Direct| MC
    MetaActions -->|Sync| MK
```
**Sources:** [CONTRIBUTING.md:19-28]()

---

### 2. Domain Entities and Metadata

The backend manages the lifecycle of core entities that define the multi-tenant structure of the system. These entities are primarily handled via the `MetadataService` and enforced by the `permission-checker.ts`.

| Entity | Code Entity / Interface | Description |
| :--- | :--- | :--- |
| **Team** | `TeamEntity` | The primary isolation unit. Contains multiple Agents and Users. |
| **Agent** | `AgentEntity` | A specific AI persona or bot configuration within a Team. |
| **Task** | `TaskEntity` | A specific execution context or project associated with an Agent. |
| **User** | `UserEntity` | Individual identity with specific permissions. |
| **AssetType** | `AssetType` | Categorization: `Chat Memory`, `Skill`, `Wiki`, `CodeGraph`. |

#### Data Flow: Metadata Operations
When a user modifies a Team or Agent through the Panel, the following flow occurs:
1. The request hits `v3-meta-router.ts` (for external clients) or `internal-meta-router.ts` (for control-plane ops).
2. `permission-checker.ts` validates the `user_key` and visibility levels (Private, Team, Restricted, etc.).
3. `MetadataService` interacts with the configured store adapter (SQLite or MongoDB).
4. If the change affects knowledge assets, `meta-actions.ts` triggers synchronization with `MemoryKnowledge`.

**Sources:** [CONTRIBUTING.md:20-23]()

---

### 3. Key Backend Modules

#### 3.1 Metadata Actions (`meta-actions.ts`)
This module handles the high-level orchestration of metadata changes. It ensures that when an entity is updated in the Panel, related services are notified. For example, updating a Wiki asset's configuration triggers ingestion workflows in the `MemoryKnowledge` service.

#### 3.2 Skill Actions (`skill-actions.ts`)
Specifically manages the **Skill** (Standard Operating Procedure) lifecycle. It interfaces with `MemoryCore` to perform:
* **Extraction:** Triggering the `SkillExtractor` to identify SOPs from conversation transcripts.
* **Versioning:** Managing append-only history for skills.
* **Permissions:** Utilizing checks to ensure skill security (e.g., `assertOwner`).

#### 3.3 API Schema Generation
The Panel Backend relies on generated types and schemas for consistency. The `kubb.config.ts` file defines how the `team-api-仅memory.yaml` OpenAPI spec is transformed into TypeScript types and Zod schemas.
* **Types:** Generated in `types.ts`.
* **Schemas:** Generated in `schemas.ts` for runtime validation.

**Sources:** No direct file content provided for `kubb.config.ts` in the given context, but this is a common pattern for API schema generation.

---

### 4. Service Communication and Transport

The Panel Backend communicates with other services using a structured HTTP transport layer. It acts as a gateway for the frontend to reach the specialized memory engines.

#### Communication Sequence Diagram
This diagram shows the `MemoryPanel` backend coordinating a "Skill Search" request from the UI to the `MemoryCore` kernel.

```mermaid
sequenceDiagram
    participant UI as "Web UI (React)"
    participant PB as "Panel Backend (skill-actions.ts)"
    participant PC as "permission-checker.ts"
    participant MC as "MemoryCore (SkillCore)"

    UI->>PB: GET /v3/skills?teamId=T1
    PB->>PC: assertTeamMatch(user, T1)
    PC-->>PB: Authorized
    PB->>MC: HTTP POST /v3/skill/list (Internal)
    MC-->>PB: Skill List JSON
    PB-->>UI: 200 OK (Filtered Results)
```

#### Key Integration Points
* **MemoryCore:** Used for Chat Memory management and Skill extraction/storage [CONTRIBUTING.md:20-20]().
* **MemoryKnowledge:** Used for Wiki ingestion and CodeGraph symbol analysis [CONTRIBUTING.md:22-22]().
* **MemoryProxy:** Consumes the `AgentContext` and identity fields (`team_id`, `agent_id`, `user_id`, `task_id`) for service-mode isolation.

**Sources:** [CONTRIBUTING.md:19-24]()

---

### 5. Development and Deployment

The Panel backend is typically deployed as part of the `deploy/panel-knowledge-combined/` image [CONTRIBUTING.md:28-28]().

*   **Tech Stack:** Node.js ≥ 22.16.0 [CONTRIBUTING.md:38-39]().
*   **Build Tooling:** `npm` or `pnpm` workspaces [CONTRIBUTING.md:40-40]().
*   **Initialization:** Managed via `deploy/global-images/start-all.sh` [CONTRIBUTING.md:53-53]().
*   **Testing:** Module-specific tests are executed via `npm test` or `pnpm test` [CONTRIBUTING.md:68-70]().

**Sources:** [CONTRIBUTING.md:38-70]()

---

# Page: Panel Frontend (Web UI)

# Panel Frontend (Web UI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



The **MemoryPanel Frontend** is a React-based single-page application (SPA) that provides the management interface for the TencentDB Agent Memory ecosystem. It serves as the primary control plane for managing multi-tenant entities (Teams, Agents, Tasks) and visualizing the four primary asset types: Chat Memory, Skills, Wiki, and CodeGraph [CHANGELOG.md:64-75]().

## Architecture and Technology Stack

The frontend is built with **React 18** and **TypeScript**, utilizing a modern build pipeline and state management architecture.

*   **Core Framework**: React 18 with functional components and Hooks.
*   **State Management**: **Zustand** for lightweight global state management.
*   **Routing**: `react-router-dom` for client-side navigation between asset galleries and management pages.
*   **Internationalization**: Custom i18n implementation supporting English and Chinese [CHANGELOG.md:87-87]().
*   **Styling**: Tailwind CSS for utility-first styling, ensuring a unified design style across all management views [CHANGELOG.md:87-87]().

### Data Flow Diagram
This diagram illustrates how the React components interact with the global stores and the backend API via the Metadata and Asset services.

```mermaid
graph TD
    subgraph "React UI Layer"
        View["Page Components (MemoryPage, SkillPage)"]
        Components["Shared Components (ResourcePage, Workbench)"]
    end

    subgraph "State Management (Zustand)"
        Store["Global Store (AuthStore, ConfigStore)"]
    end

    subgraph "Service Layer"
        MetaAPI["Metadata Service (/v3/meta)"]
        AssetAPI["Asset Service (/v3/skill, /v3/wiki, /v3/code-graph)"]
    end

    View --> Store
    View --> Components
    Components --> MetaAPI
    Components --> AssetAPI
    MetaAPI --> Backend["Panel Backend (Port 8125)"]
    AssetAPI --> Backend
```
Sources: [CHANGELOG.md:77-88](), [CONTRIBUTING.md:21-22]()

---

## Page Structure and Routing

The application is organized into functional areas mapped to specific routes. The primary layout consists of a sidebar for navigation and a main content area for resource management.

### Key Pages
1.  **Memory Management**: Visualizes the L0-L3 memory pyramid. Users can browse L0 raw records, L1 facts, L2 scenes, and L3 personas. It includes features to clear conversation memory and perform batch deletions [CHANGELOG.md:55-56](), [CHANGELOG.md:68-69]().
2.  **Skill Gallery**: Displays the library of Standard Operating Procedures (SOPs) extracted from agent conversations, including versions and resource files. It supports exporting skills and precise retrieval of private skills [CHANGELOG.md:28-31](), [CHANGELOG.md:70-71]().
3.  **Wiki & CodeGraph**: Interfaces for managing structured knowledge and repository indices. It includes a progress tracker for Wiki generation and automatic code library synchronization [CHANGELOG.md:20-25](), [CHANGELOG.md:72-75]().
4.  **Team & Agent Management**: Administrative pages for building Teams/Agents and managing **Asset Loadouts** (binding assets to specific agents) [CHANGELOG.md:81-84]().

### ResourcePage Pattern
The frontend utilizes a `ResourcePage` pattern to standardize the display of different asset types. This pattern provides a consistent layout for filtering, searching, and paginated lists.

| Component | Responsibility |
| :--- | :--- |
| `ResourceList` | Renders the grid or list view of assets (e.g., Skill cards with versioning). |
| `ResourceFilter` | Handles metadata-based filtering by Team, Agent, or Task ID. |
| `ResourceDetail` | Provides deep inspection of an asset (e.g., viewing a Skill's execution steps). |

Sources: [CHANGELOG.md:42-48](), [CHANGELOG.md:81-85]()

---

## State Management (Zustand Stores)

The application uses **Zustand** to manage global state, ensuring that user preferences and session data are synchronized across components.

### Store Definitions
*   **AuthStore**: Manages the `user_key` (e.g., `sk-mem-...`) and permission context retrieved from `/v3/meta/auth/verify` [CHANGELOG.md:99-100]().
*   **ConfigStore**: Stores instance-level configurations, including API endpoints for `MemoryCore` and `MemoryKnowledge`.
*   **LanguageStore**: Handles the English/Chinese toggle and persists the selection in `localStorage` [CHANGELOG.md:87-87]().

### Component-to-Store Mapping
This diagram shows how code entities in the store directory bridge the UI to the underlying data models.

```mermaid
graph LR
    subgraph "UI Components"
        Nav["Navbar.tsx"]
        Sidebar["Sidebar.tsx"]
        Page["MemoryPage.tsx"]
    end

    subgraph "Zustand Stores"
        useAuthStore["useAuthStore (UserEntity/Role)"]
        useConfigStore["useConfigStore (API Endpoints)"]
        useLanguageStore["useLanguageStore (Locale: en/zh)"]
    end

    Nav --> useLanguageStore
    Sidebar --> useAuthStore
    Page --> useConfigStore
```
Sources: [CHANGELOG.md:87-87](), [CHANGELOG.md:99-100]()

---

## The Workbench

The **Workbench** is a specialized environment within the UI designed for building and debugging **Wiki** and **CodeGraph** assets [CHANGELOG.md:85-85]().

### Workbench Features
*   **Wiki Workshop**: Interface to import documents and build structured page-link graphs. It features parallel page construction and real-time progress visualization [CHANGELOG.md:20-25]().
*   **CodeGraph Workshop**: Allows users to import code repositories and trigger the automatic indexing of symbols, files, and call relationships [CHANGELOG.md:74-75]().
*   **Asset Loadout Configuration**: Interface to bind specific assets to Agents and adjust their priority or injection mode (direct, summary, tool, or reference) [CHANGELOG.md:84-84]().

Sources: [CHANGELOG.md:20-25](), [CHANGELOG.md:84-85]()

---

## Internationalization (i18n)

The Panel supports both **English (en)** and **Chinese (zh)** [CHANGELOG.md:87-87]().

*   **Implementation**: A JSON-based dictionary system.
*   **Persistence**: The selected language is stored in the browser's local storage to maintain state across sessions.
*   **Scope**: Covers all labels, tooltips, and system messages within the management console.

Sources: [CHANGELOG.md:87-87]()

---

## Development and Deployment

The frontend is packaged as part of the `agentmemory/memory-hub` Docker image, which combines the Panel and Knowledge services [CHANGELOG.md:79-80]().

### Deployment Flow
1.  **Build**: The React app is compiled into static assets.
2.  **Hosting**: The static files are served by the Panel Backend (Node.js) on port `8125` [CONTRIBUTING.md:38-40]().
3.  **Environment**: Configuration (like API URLs) is injected at runtime. In single-machine deployments, access addresses are automatically resolved to the host IP for external client connectivity [CHANGELOG.md:18-18]().

Sources: [CHANGELOG.md:79-80](), [CHANGELOG.md:103-113](), [CONTRIBUTING.md:38-40]()

---

# Page: Metadata, Multi-Tenancy, and Permissions

# Metadata, Multi-Tenancy, and Permissions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)

</details>



The metadata subsystem provides the foundational structural layer for the entire TencentDB Agent Memory ecosystem. It defines the relationships between users, teams, agents, and tasks, while enforcing a robust multi-tenant isolation model and granular Access Control Lists (ACL). This subsystem ensures that assets—such as Chat Memories, Skills, Wikis, and CodeGraphs—are only accessible to authorized entities based on their visibility levels and explicit permissions.

### System Architecture Overview

The metadata system is shared across all services (**MemoryCore**, **MemoryProxy**, **MemoryPanel**, and **MemoryKnowledge**). It abstracts the underlying storage (SQLite or MongoDB) through a unified service layer, allowing the system to scale from local single-user deployments to large-scale multi-tenant enterprise environments.

#### Natural Language to Code Entity Mapping

The following diagram maps high-level multi-tenancy concepts to their specific implementation entities within the codebase.

**Metadata Entity Mapping**
```mermaid
graph TD
    subgraph "Natural-Language-Space"
        User["User"]
        Group["Team/Organization"]
        Bot["AI Agent"]
        Work["Specific Task"]
        Secret["Access Key"]
        Asset["Asset (Skill/Wiki/etc)"]
    end

    subgraph "Code-Entity-Space-Metadata"
        UserEntity["meta_users"]
        TeamEntity["meta_teams"]
        AgentEntity["meta_agents"]
        TaskEntity["meta_tasks"]
        UserKey["meta_user_keys"]
        AssetEntity["meta_assets"]
    end

    User --- UserEntity
    Group --- TeamEntity
    Bot --- AgentEntity
    Work --- TaskEntity
    Secret --- UserKey
    Asset --- AssetEntity

    UserEntity -->|belongs_to| TeamEntity
    AgentEntity -->|owned_by| TeamEntity
    TaskEntity -->|runs_within| TeamEntity
    UserKey -->|authenticates| UserEntity
    AssetEntity -->|belongs_to| TeamEntity
```
**Sources:** [MemoryCore/scripts/db/sqlite-init.sql:14-168](), [MemoryCore/scripts/db/mongodb-init.js:12-75]()

---

### Core Entities and Multi-Tenancy

Multi-tenancy is achieved through a hierarchical ownership model centered around the `TeamEntity`. All operational activities (tasks and agent interactions) occur within the context of a team, providing strict data isolation.

| Entity | Role | Key Code Reference |
| :--- | :--- | :--- |
| **User** | A physical person or system account. Supports `system_admin` role. | `meta_users` [MemoryCore/scripts/db/sqlite-init.sql:14-28]() |
| **Team** | The primary isolation boundary for agents and tasks. | `meta_teams` [MemoryCore/scripts/db/sqlite-init.sql:53-62]() |
| **Agent** | A configured AI entity with specific prompts and assets. | `meta_agents` [MemoryCore/scripts/db/sqlite-init.sql:79-91]() |
| **Task** | A logical execution unit (e.g., a coding session) with `status` and `risk_level`. | `meta_tasks` [MemoryCore/scripts/db/sqlite-init.sql:96-110]() |
| **UserKey** | Authentication tokens (`x-tdai-user-key`) mapped to users. | `meta_user_keys` [MemoryCore/scripts/db/sqlite-init.sql:36-48]() |

For a deep dive into how these entities interact, see [Entity Model and Visibility](#9.1).

---

### Permissions and Asset Visibility

The system employs a dual-layer security model: **Visibility Levels** (broad defaults) and **ACL** (granular overrides).

#### Asset Visibility Levels
Assets (Skills, Wiki pages, etc.) carry one of several visibility levels defined in the metadata schema:
*   **Private**: Visible only to the owner.
*   **Team**: Visible to all members of the owner's team.
*   **Restricted**: Access restricted to specific subjects.
*   **Agent/Task**: Scoped specifically to an agent or task instance.

#### Access Control Lists (ACL)
The `meta_asset_acl` table allows for explicit `allow` or `deny` rules targeting specific `subject_type` values (e.g., `user`, `team_role`, `agent`).

**Permission Enforcement Flow**
```mermaid
sequenceDiagram
    participant Client as "Client (MemoryProxy/Panel)"
    participant Router as "v3-meta-router.ts"
    participant Checker as "permission-checker.ts"
    participant Store as "MetadataStore (SQLite/Mongo)"

    Client->>Router: GET /v3/meta/assets/{id}
    Router->>Store: fetchAsset(asset_id)
    Store-->>Router: AssetEntity (Visibility=Restricted)
    Router->>Checker: checkPermission(user_id, asset_id, 'read')
    Checker->>Store: fetchACL(asset_id)
    Store-->>Checker: ACL Rules (Subject: User, Effect: Allow)
    alt Authorized
        Checker-->>Router: Access Granted
        Router-->>Client: 200 OK (Asset Data)
    else Unauthorized
        Checker-->>Router: Access Denied
        Router-->>Client: 403 Forbidden
    end
```
**Sources:** [MemoryCore/scripts/db/sqlite-init.sql:186-196](), [MemoryCore/scripts/db/mongodb-init.js:81-89]()

---

### Metadata Storage and API

The metadata subsystem supports two primary storage backends, selected based on the deployment scale:
*   **SQLite**: Used for local, single-instance deployments. Schema is defined in `sqlite-init.sql`.
*   **MongoDB**: Used for high-availability enterprise deployments. Indexing is managed via `mongodb-init.js`. The `start-all-mongo.sh` script facilitates enabling MongoDB as the backend, setting `MEMORY_CORE_STORE_MODE=mongodb` in the `.env` file. [INSTALL.md:80-85]()
    *   Note that switching storage backends does not automatically migrate existing data; manual migration is required. [INSTALL.md:99-108]()

#### The /v3/meta REST API
All metadata operations are exposed via the `/v3/meta` endpoint prefix. This API handles:
*   **Authentication**: Verifying `user_key` and returning user identity. The `start-all.sh` script generates an admin `user_key` and persists it to `./.admin-key` for initial access. [INSTALL.md:43-46]()
*   **Entity CRUD**: Managing users, teams, agents, and tasks. The Panel UI (`http://localhost:8125`) provides a graphical interface for these operations, with distinct roles for `admin` (organization-level actions like creating teams and users) and `normal` business users (managing assets within their teams). [INSTALL.md:132-157]()
*   **Asset Loadouts**: Configuring which memories or skills are "fixed" to an agent via `meta_agent_fixed_assets`. [MemoryCore/scripts/db/sqlite-init.sql:172-182]()
*   **Participation Logs**: Tracking which agents and users participated in specific tasks via `meta_participation_logs`. [MemoryCore/scripts/db/sqlite-init.sql:127-145]()
*   **Configuration**: Instance and user-level settings via `meta_config_params`. [MemoryCore/scripts/db/sqlite-init.sql:206-218]()

For details on API implementation and store adapters, see [Metadata API and Store Adapters](#9.2).

**Sources:** [MemoryCore/scripts/db/sqlite-init.sql:1-218](), [MemoryCore/scripts/db/mongodb-init.js:1-101](), [INSTALL.md:43-46](), [INSTALL.md:80-85](), [INSTALL.md:99-108](), [INSTALL.md:132-157]()

---

## Child Pages

*   [Entity Model and Visibility](#9.1)
    Detailed documentation on `UserEntity`, `TeamEntity`, `AgentEntity`, `TaskEntity`, and `AssetVisibility` logic. Explains `InjectionMode` and the `permission-checker.ts` implementation.
*   [Metadata API and Store Adapters](#9.2)
    Technical reference for the `/v3/meta` router, `MetadataService`, and the differences between `SQLite` and `MongoDB` adapters. Includes configuration for `config-param-service`.

---

# Page: Entity Model and Visibility

# Entity Model and Visibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)

</details>



This page provides a technical deep dive into the metadata entity model and the visibility-based access control system used across the TencentDB Agent Memory ecosystem. It explains how `User`, `Team`, `Agent`, and `Task` entities are structured, how permissions are enforced, and the mechanisms for managing assets across different scopes.

## Entity Hierarchy and Model

The system operates on a hierarchical multi-tenant model where assets (Memories, Skills, Wiki pages, CodeGraphs) are bound to specific scopes to ensure isolation and collaboration. The metadata is stored in dedicated tables within SQLite or MongoDB, separated by `service-id` to support multi-instance deployments.

### Core Entities

| Entity | Code Symbol | Description |
| :--- | :--- | :--- |
| **User** | `UserEntity` | The primary actor identified by `user_id`. Users are authenticated via keys verified against the metadata service. [MemoryCore/scripts/db/sqlite-init.sql:14-28]() |
| **Team** | `TeamEntity` | A collaborative boundary. Assets shared at this level are accessible to all team members defined in `meta_team_members`. [MemoryCore/scripts/db/sqlite-init.sql:53-62]() |
| **Agent** | `AgentEntity` | A specific AI instance. Agents belong to a Team and have fixed assets defined in `meta_agent_fixed_assets`. [MemoryCore/scripts/db/sqlite-init.sql:79-91]() |
| **Task** | `TaskEntity` | A specific unit of work or session. Tasks can auto-assign floating assets and track participation logs. [MemoryCore/scripts/db/sqlite-init.sql:96-110]() |
| **Asset** | `AssetEntity` | The generic wrapper for L1/L2 memories, Skills, Wiki pages, and CodeGraphs. [MemoryCore/scripts/db/sqlite-init.sql:148-168]() |

### Visibility Levels

Visibility determines which subjects can view or modify an asset. The `visibility` field in `meta_assets` and `meta_agents` controls default access behavior:

1.  **Private**: Visible only to the owner (`owner_user_id`).
2.  **Team**: Visible to all members of the `team_id`. [MemoryCore/scripts/db/sqlite-init.sql:86-86]()
3.  **Restricted**: Custom ACL-based access involving specific Subjects (Users, Team Roles, or Agents) defined in the `meta_asset_acl` table. [MemoryCore/scripts/db/sqlite-init.sql:186-196]()
4.  **Public**: Visible to all users.
5.  **System**: Reserved for internal system assets, typically not directly user-visible.

### Entity Relationship Diagram

The following diagram illustrates how these entities relate within the metadata architecture.

**Natural Language to Code Entity Space: Hierarchy**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["Individual User"]
        Group["Collaborative Group/Team"]
        Bot["AI Assistant Instance"]
        Session["Conversation Session"]
    end

    subgraph "Code Entity Space (Metadata Tables)"
        UserEntity["meta_users"]
        TeamEntity["meta_teams"]
        AgentEntity["meta_agents"]
        TaskEntity["meta_tasks"]
        AssetEntity["meta_assets"]
        
        User -- "user_id" --> UserEntity
        Group -- "team_id" --> TeamEntity
        Bot -- "agent_id" --> AgentEntity
        Session -- "task_id" --> TaskEntity

        TeamEntity "1" --> "*" AgentEntity
        AgentEntity "1" --> "*" TaskEntity
        TeamEntity "1" --> "*" UserEntity
        TeamEntity "1" --> "*" AssetEntity
        
        AgentEntity -- "uses" --> AssetEntity
    end
```
**Sources:** [MemoryCore/scripts/db/sqlite-init.sql:13-182](), [MemoryCore/scripts/db/mongodb-init.js:12-80]()

---

## Access Control and Permission Enforcement

Permission enforcement is centralized in the metadata module to ensure data isolation. Access Control Lists (ACLs) allow granular overrides of the default visibility levels.

### ACL Subject Types
The `meta_asset_acl` table defines specific identifiers to grant permissions:
*   `user`: Access for a specific `user_id`. [MemoryCore/scripts/db/sqlite-init.sql:190-190]()
*   `team_role`: Access based on roles (e.g., `admin`, `member`) defined in `meta_team_members`. [MemoryCore/scripts/db/sqlite-init.sql:70-70]()
*   `agent`: Access granted to a specific `agent_id` for tool-based recall. [MemoryCore/scripts/db/sqlite-init.sql:190-190]()

### The Enforcement Flow
The system uses a `PermissionChecker` logic (enforced via SQL queries or MongoDB aggregation) to verify if a `user_id` has the required `permission` (read/write) for a specific `asset_id`.

**Natural Language to Code Entity Space: Permission Logic**
```mermaid
sequenceDiagram
    participant Proxy as "MemoryProxy"
    participant Meta as "MetadataService"
    participant DB as "meta_asset_acl / meta_assets"

    Proxy->>Meta: checkAccess(userId, assetId, 'read')
    Meta->>DB: SELECT visibility, owner_user_id FROM meta_assets WHERE asset_id=?
    DB-->>Meta: visibility='restricted', owner='user_B'
    
    Note over Meta: Visibility is restricted, check ACL table
    
    Meta->>DB: SELECT effect FROM meta_asset_acl WHERE asset_id=? AND subject_id=userId
    DB-->>Meta: effect='allow'
    
    alt Authorized
        Meta-->>Proxy: Access Granted
    else Unauthorized
        Meta-->>Proxy: 403 Forbidden
    end
```
**Sources:** [MemoryCore/scripts/db/sqlite-init.sql:186-196](), [MemoryCore/scripts/db/mongodb-init.js:81-89]()

---

## Injection Modes

When assets are retrieved for an LLM prompt, the `injection_mode` (defined in `meta_agent_fixed_assets`) determines how the data is formatted. This is critical for managing the LLM's context window.

| Mode | Symbol | Description |
| :--- | :--- | :--- |
| **Summary** | `summary` | The default mode. A condensed version of the asset is provided to save tokens. [MemoryCore/scripts/db/sqlite-init.sql:177-177]() |
| **Direct** | `direct` | The full content (e.g., a specific Skill SOP or Wiki page) is pasted directly into the prompt. |
| **Tool** | `tool` | The asset is not injected into the prompt but made available via a search tool. |
| **Reference** | `reference` | A pointer or metadata link is provided, often used for CodeGraph nodes to allow drill-down. |

**Sources:** [MemoryCore/scripts/db/sqlite-init.sql:171-182]()

---

## Quotas and Usage Tracking

The entity model is also tied to resource management. Participation logs and asset usage counts are tracked to provide observability into which agents or tasks are consuming the most resources.

### Usage Tracking Entities
*   **Participation Logs**: Track which users and agents participated in a specific task. [MemoryCore/scripts/db/sqlite-init.sql:127-137]()
*   **Asset Usage**: The `usage_count` and `last_used_at` fields in `meta_assets` track the popularity and utility of specific memories or skills. [MemoryCore/scripts/db/sqlite-init.sql:162-163]()

### Configuration Scoping
Configuration parameters (`meta_config_params`) can be scoped at different levels:
1.  **Global**: System-wide settings.
2.  **Module**: Settings for specific components (e.g., `recall`, `extraction`). [MemoryCore/scripts/db/mongodb-init.js:95-95]()
3.  **User**: Per-user overrides for personalized behavior. [MemoryCore/scripts/db/mongodb-init.js:97-99]()

**Sources:** [MemoryCore/scripts/db/sqlite-init.sql:127-146](), [MemoryCore/scripts/db/mongodb-init.js:90-99]()

---

# Page: Metadata API and Store Adapters

# Metadata API and Store Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MemoryCore/docker-compose.local-mongo.yaml](MemoryCore/docker-compose.local-mongo.yaml)
- [MemoryCore/scripts/db/mongodb-init.js](MemoryCore/scripts/db/mongodb-init.js)
- [MemoryCore/scripts/db/sqlite-init.sql](MemoryCore/scripts/db/sqlite-init.sql)

</details>



The Metadata subsystem provides the foundational multi-tenancy and entity management layer for the TencentDB Agent Memory ecosystem. It manages the lifecycle of **Users**, **Teams**, **Agents**, and **Tasks**, while enforcing visibility and Access Control Lists (ACL) for shared assets like Skills, Wikis, and CodeGraphs. The system is designed to be storage-agnostic, supporting both **SQLite** for edge/local deployments and **MongoDB** for scalable cloud environments.

## Architecture and Data Flow

The metadata system operates through a layered architecture where REST routers interface with a centralized `MetadataService`, which in turn delegates persistence to specialized store adapters.

### Metadata Entity Relationship
The following diagram illustrates how the core entities relate within the metadata store, bridging the logical system concepts to the underlying storage schema.

**Diagram: Metadata Entity Space**
```mermaid
graph TD
    subgraph "Code_Entity_Space"
        UserEntity["meta_users"]
        TeamEntity["meta_teams"]
        AgentEntity["meta_agents"]
        TaskEntity["meta_tasks"]
        AssetEntity["meta_assets"]
        UserKeyEntity["meta_user_keys"]
        ConfigParam["meta_config_params"]
        TeamMember["meta_team_members"]
        TaskAgent["meta_task_agents"]
        ParticipationLog["meta_participation_logs"]
        AgentFixedAsset["meta_agent_fixed_assets"]
        AssetACL["meta_asset_acl"]
    end

    UserEntity -- "owns" --> TeamEntity
    TeamEntity -- "contains" --> AgentEntity
    TeamEntity -- "contains" --> TaskEntity
    UserEntity -- "has" --> UserKeyEntity
    
    AgentEntity -- "uses" --> AssetEntity
    TaskEntity -- "uses" --> AssetEntity
    UserEntity -- "configures" --> ConfigParam
    TeamEntity -- "has members" --> TeamMember
    UserEntity -- "is member of" --> TeamMember
    TaskEntity -- "involves" --> TaskAgent
    AgentEntity -- "is involved in" --> TaskAgent
    TeamEntity -- "logs" --> ParticipationLog
    TaskEntity -- "logs" --> ParticipationLog
    AgentEntity -- "logs" --> ParticipationLog
    UserEntity -- "logs" --> ParticipationLog
    AgentEntity -- "fixes" --> AgentFixedAsset
    AssetEntity -- "is fixed by" --> AgentFixedAsset
    AssetEntity -- "has ACL" --> AssetACL

    subgraph "Storage_Adapters"
        SQLiteAdapter["SqliteMetadataStore"]
        MongoAdapter["MongoMetadataStore"]
    end

    UserEntity -.-> SQLiteAdapter
    UserEntity -.-> MongoAdapter
    TeamEntity -.-> SQLiteAdapter
    TeamEntity -.-> MongoAdapter
    AgentEntity -.-> SQLiteAdapter
    AgentEntity -.-> MongoAdapter
    TaskEntity -.-> SQLiteAdapter
    TaskEntity -.-> MongoAdapter
    AssetEntity -.-> SQLiteAdapter
    AssetEntity -.-> MongoAdapter
    UserKeyEntity -.-> SQLiteAdapter
    UserKeyEntity -.-> MongoAdapter
    ConfigParam -.-> SQLiteAdapter
    ConfigParam -.-> MongoAdapter
    TeamMember -.-> SQLiteAdapter
    TeamMember -.-> MongoAdapter
    TaskAgent -.-> SQLiteAdapter
    TaskAgent -.-> MongoAdapter
    ParticipationLog -.-> SQLiteAdapter
    ParticipationLog -.-> MongoAdapter
    AgentFixedAsset -.-> SQLiteAdapter
    AgentFixedAsset -.-> MongoAdapter
    AssetACL -.-> SQLiteAdapter
    AssetACL -.-> MongoAdapter
```
**Sources:** [MemoryCore/scripts/db/sqlite-init.sql:14-184](), [MemoryCore/scripts/db/mongodb-init.js:12-89]()

## Metadata API Routers

The system exposes two primary routing layers to handle metadata operations.

### 1. External API (`/v3/meta`)
The `v3-meta-router.ts` serves as the public-facing interface for the MemoryPanel and SDKs. It handles standard CRUD operations for teams, agents, and tasks. It heavily relies on the `relation-id-insert.ts` utility to ensure that new entities are correctly linked to their parent containers (e.g., ensuring an Agent is created within a valid Team).

### 2. Internal Control Plane
The `internal-meta-router.ts` provides privileged operations used by the system for background synchronization, administrative tasks, and cross-service coordination. This includes:
*   **System-level user management**: Creating initial admin accounts.
*   **Participation Logs**: Tracking which agents and users participated in specific tasks via `meta_participation_logs` [MemoryCore/scripts/db/sqlite-init.sql:127-137]().

**Sources:** [MemoryCore/scripts/db/sqlite-init.sql:127-145](), [MemoryCore/scripts/db/mongodb-init.js:55-71]()

## Store Adapters

The `IMetadataStore` interface decouples the business logic from the underlying database. The system selects an adapter at startup based on the `METADATA_STORE_TYPE` configuration.

### SQLite Adapter
Designed for local-first environments, the `SqliteMetadataStore` uses a per-instance database file (`metadata.db`). It implements strict schema enforcement via the `sqlite-init.sql` script.
*   **Schema Initialization**: Automatically runs `CREATE TABLE` statements for all core tables [MemoryCore/scripts/db/sqlite-init.sql:14-184]().
*   **Indexing**: Uses partial indexes (e.g., `ux_meta_users_system_admin`) to optimize lookups while maintaining uniqueness constraints for specific roles [MemoryCore/scripts/db/sqlite-init.sql:29]().
*   **Referential Integrity**: Explicitly enables foreign key support [MemoryCore/scripts/db/sqlite-init.sql:11]().

### MongoDB Adapter
For distributed deployments, the `MongoMetadataStore` provides high availability.
*   **Multi-Tenancy**: Implements a "Database-per-Instance" model, where each service instance gets a dedicated database (e.g., `tdai_metadata_{service-id}`) [MemoryCore/scripts/db/mongodb-init.js:2-10]().
*   **Indexing**: Configures compound indexes for performance, such as the participation log index `ix_pl_team_dims_created` which covers `team_id`, `task_id`, `agent_id`, and `user_id` [MemoryCore/scripts/db/mongodb-init.js:69-71]().
*   **Partial Filters**: Uses `partialFilterExpression` for unique constraints on specific types, such as the `system_admin` user type [MemoryCore/scripts/db/mongodb-init.js:16-17]().
The `MemoryCore/docker-compose.local-mongo.yaml` configuration demonstrates how MongoDB is set up for metadata storage, using `TDAI_METADATA_MONGO_URI` to point to the `mongo-search` service [MemoryCore/docker-compose.local-mongo.yaml:61-62]().

**Sources:** [MemoryCore/scripts/db/sqlite-init.sql:1-11](), [MemoryCore/scripts/db/mongodb-init.js:1-17](), [MemoryCore/docker-compose.local-mongo.yaml:61-62]()

## Key Implementation Components

### MetadataService
The central coordinator that orchestrates complex operations involving multiple entities. It handles:
*   **Permission Checks**: Utilizing the `AssetVisibility` levels (private, team, restricted, agent, task) to filter query results.
*   **View Composition**: Aggregating data for complex views, such as `team-member-view.ts`, which combines user profiles with team membership roles.

### ConfigParamService
A specialized service for managing per-instance and per-user configuration parameters. These are stored in the `meta_config_params` table [MemoryCore/scripts/db/sqlite-init.sql:202-214](). It supports three scopes:
1.  **Global**: System-wide settings.
2.  **User**: Preferences for specific users [MemoryCore/scripts/db/mongodb-init.js:97-99]().
3.  **Module**: Settings scoped to specific pipeline components (e.g., L1 extraction parameters) [MemoryCore/scripts/db/mongodb-init.js:95]().

### Relation ID Insertion
The `relation-id-insert.ts` utility is critical for maintaining referential integrity in a loosely coupled system. It validates that IDs provided in requests (like `team_id` or `agent_id`) actually exist and that the requesting user has the appropriate rights to associate new data with them.

**Sources:** [MemoryCore/scripts/db/sqlite-init.sql:202-214](), [MemoryCore/scripts/db/mongodb-init.js:90-99]()

## Data Schema Summary

The metadata store maintains the following primary tables/collections:

| Table Name | Purpose | Key Fields |
| :--- | :--- | :--- |
| `meta_users` | User identity and authentication profiles | `user_id`, `auth_provider`, `user_type` |
| `meta_user_keys` | API keys for user authentication | `key_id`, `key_value`, `user_id` |
| `meta_teams` | Organizational units for collaboration | `team_id`, `owner_user_id` |
| `meta_team_members` | Mapping of users to teams with roles | `team_id`, `user_id`, `role` |
| `meta_agents` | AI agent definitions and system prompts | `agent_id`, `team_id`, `visibility` |
| `meta_tasks` | Specific objectives or conversation threads | `task_id`, `status`, `risk_level` |
| `meta_task_agents` | Association of agents with tasks | `task_id`, `agent_id` |
| `meta_participation_logs` | Audit trail of agent/user activity | `team_id`, `task_id`, `agent_id`, `user_id` |
| `meta_assets` | Registry for Skills, Wiki, and CodeGraph | `asset_id`, `asset_type`, `content_ref` |
| `meta_agent_fixed_assets` | Assets explicitly assigned to an agent | `agent_id`, `asset_id`, `injection_mode` |
| `meta_asset_acl` | Fine-grained access control entries | `asset_id`, `subject_id`, `permission` |
| `meta_config_params` | Per-instance/user configuration settings | `scope`, `module`, `param_name` |

**Sources:** [MemoryCore/scripts/db/sqlite-init.sql:14-184](), [MemoryCore/scripts/db/mongodb-init.js:12-99]()

## Request Lifecycle Diagram

This diagram shows how a metadata request flows from the API to the storage layer, illustrating the interaction between the router, validation utilities, and the adapter.

**Diagram: Metadata Request Pipeline**
```mermaid
sequenceDiagram
    participant Client as "MemoryPanel / SDK"
    participant Router as "v3-meta-router.ts"
    participant Service as "MetadataService"
    participant Util as "relation-id-insert.ts"
    participant Adapter as "Sqlite/Mongo Store Adapter"

    Client->>Router: POST /v3/meta/agents (Create Agent)
    Router->>Util: validateRelation(team_id)
    Util-->>Router: Validated
    Router->>Service: createAgent(agentData)
    Service->>Service: checkPermissions(user_id, team_id)
    Service->>Adapter: insert("meta_agents", data)
    Adapter-->>Client: 201 Created (AgentEntity)
```
**Sources:** [MemoryCore/scripts/db/sqlite-init.sql:79-91](), [MemoryCore/scripts/db/mongodb-init.js:42-45]()

---

# Page: Integration Adapters

# Integration Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MemoryCore/openclaw-plugin/docs/architecture.md](MemoryCore/openclaw-plugin/docs/architecture.md)

</details>



The **TencentDB Agent Memory** system is designed to be host-neutral. The core logic, encapsulated in `TdaiCore`, does not interact with the host environment (OpenClaw, Hermes, or a standalone server) directly. Instead, it relies on the `HostAdapter` abstraction to perform environment-specific tasks such as calling LLMs, logging, and accessing persistent storage.

The codebase provides two primary adapter implementations:
1.  **OpenClawHostAdapter**: For in-process integration as an OpenClaw plugin.
2.  **StandaloneHostAdapter**: For running as a sidecar service (Hermes Gateway) accessible via HTTP.

### Host Neutrality Architecture

The following diagram illustrates how the `TdaiCore` remains decoupled from the specific runtime environment through the `HostAdapter` interface.

**TdaiCore to HostAdapter Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Memory Core Logic"]
        B["Plugin Environment"]
        C["Sidecar Environment"]
    end

    subgraph "Code Entity Space"
        T["TdaiCore [src/core/tdai-core.ts]"]
        HA["HostAdapter [src/core/types.ts]"]
        OCHA["OpenClawHostAdapter [src/adapters/openclaw/host-adapter.ts]"]
        SHA["StandaloneHostAdapter [src/adapters/standalone/host-adapter.ts]"]
        
        T -->|uses| HA
        OCHA -- implements --> HA
        SHA -- implements --> HA
    end

    A --- T
    B --- OCHA
    C --- SHA
```

Sources: [MemoryCore/src/adapters/index.ts:1-19](), [MemoryCore/src/adapters/openclaw/host-adapter.ts:40-41](), [MemoryCore/src/adapters/standalone/host-adapter.ts:38-39]()

---

### Adapter Implementations

The system currently supports two major integration paths. Each path handles LLM invocations and configuration loading differently based on whether it has direct access to the host's runtime or must communicate over a network.

| Feature | OpenClaw Plugin | Hermes Gateway (Standalone) |
| :--- | :--- | :--- |
| **Class** | `OpenClawHostAdapter` | `StandaloneHostAdapter` |
| **LLM Runner** | `OpenClawLLMRunner` | `StandaloneLLMRunner` |
| **Communication** | In-process (Function calls) | HTTP / REST API |
| **Config Source** | OpenClaw Plugin Config | `StandaloneLLMConfig` |
| **Lifecycle** | Managed by OpenClaw hooks | Managed by Node.js process / HTTP |

#### 10.1 OpenClaw Plugin Integration
The OpenClaw integration operates as a native TypeScript plugin. It uses `index.ts` as an entry point to register lifecycle hooks (e.g., `before_prompt_build`, `agent_end`) and translates OpenClaw events into `TdaiCore` actions via the `OpenClawHostAdapter` [MemoryCore/src/adapters/openclaw/host-adapter.ts:40-41](). It utilizes a `CleanContextRunner` to ensure LLM calls for memory extraction do not pollute the main conversation history. The plugin is designed to be a pure client, delegating all data operations to a remote Gateway via the `@tencentdb-agent-memory/memory-sdk-ts-v2` SDK [MemoryCore/openclaw-plugin/docs/architecture.md:26-27]().

For details, see [OpenClaw Plugin Integration](#10.1).

#### 10.2 Hermes Gateway (Standalone HTTP Server)
The Standalone mode wraps `TdaiCore` in an Express-based HTTP server. This allows non-Node.js environments (like the Hermes Python framework) to utilize the memory system. The `StandaloneHostAdapter` [MemoryCore/src/adapters/standalone/host-adapter.ts:38-39]() provides the runtime context derived from HTTP request parameters such as `userId` and `sessionId` [MemoryCore/src/adapters/standalone/host-adapter.ts:74-88]().

For details, see [Hermes Gateway (Standalone HTTP Server)](#10.2).

#### 10.3 Hermes Python Plugin
The Python-side integration acts as a client to the Hermes Gateway. It implements the `MemoryProvider` interface in Python and manages the Node.js gateway as a subprocess via a `GatewaySupervisor`.

For details, see [Hermes Python Plugin](#10.3).

#### 10.4 Pi Plugin and OpenCode Adapter
Newer host integrations include the Pi coding-agent plugin and the `adapters/opencode` configuration bundle. The Pi plugin provides an entry point and package metadata for integration with the Pi agent environment. The `opencode.json` and `validate.js` files within `adapters/opencode` are used to route OpenCode interactions through `MemoryProxy`.

For details, see [Pi Plugin and OpenCode Adapter](#10.4).

#### 10.5 Agent Onboarding Guides
The `agents/` directory contains specific setup guides and configurations for various coding agents, detailing how each agent integrates with the Memory system. This includes instructions for `claude-code`, `codebuddy`, `codex`, `dsh`, `hermes`, `openclaw`, `opencode`, and `workbuddy`. It also provides a general guide for adapter-agent development, proxy setup scripts (`setup-proxy.sh`), and asset import utilities (`asset-import.ts`).

For details, see [Agent Onboarding Guides](#10.5).

---

### LLM Runner Abstraction

A critical responsibility of the adapter is providing an `LLMRunnerFactory` [MemoryCore/src/adapters/openclaw/host-adapter.ts:97-99](). Because memory extraction (L1) and scene organization (L2) require LLM calls, the adapter must define how these calls are executed, whether through OpenClaw's internal agent runtime or an external OpenAI-compatible API.

**LLM Execution Flow**
```mermaid
sequenceDiagram
    participant C as "TdaiCore [src/core/tdai-core.ts]"
    participant A as "HostAdapter [src/core/types.ts]"
    participant RF as "LLMRunnerFactory [src/core/types.ts]"
    participant R as "ILLMRunner [src/core/types.ts]"
    participant H as "Host LLM (OpenClaw/OpenAI)"

    C->>A: getLLMRunnerFactory()
    A->>RF: createRunner(config)
    RF-->>C: return R (LLMRunner)
    C->>R: chat(messages, options)
    R->>H: Request with isolation/clean context
    H-->>R: LLM Response
    R-->>C: Parsed Result
```

Sources: [MemoryCore/src/adapters/index.ts:14-19](), [MemoryCore/src/adapters/openclaw/host-adapter.ts:53-58](), [MemoryCore/src/adapters/standalone/host-adapter.ts:53-57]()

### Summary of Adapter Responsibilities
*   **LLM Invocation**: Mapping internal requests to the host's LLM provider (e.g., `api.runtime.agent` in OpenClaw [MemoryCore/src/adapters/openclaw/host-adapter.ts:55]()).
*   **Context Isolation**: Ensuring that "internal" LLM calls for memory processing do not appear in the user's chat history.
*   **Data Resolution**: Determining where to store L0/L1/L2 data based on the host's data directory [MemoryCore/src/adapters/standalone/host-adapter.ts:48-52]().
*   **Runtime Context**: Constructing `RuntimeContext` objects that scope memory operations to specific users and sessions [MemoryCore/src/adapters/openclaw/host-adapter.ts:68-77]().

Sources: [MemoryCore/src/adapters/index.ts:1-11](), [MemoryCore/src/adapters/openclaw/host-adapter.ts:1-12](), [MemoryCore/src/adapters/standalone/host-adapter.ts:1-6]()

---

# Page: OpenClaw Plugin Integration

# OpenClaw Plugin Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MemoryCore/openclaw-plugin/README.md](MemoryCore/openclaw-plugin/README.md)
- [MemoryCore/openclaw-plugin/index.ts](MemoryCore/openclaw-plugin/index.ts)
- [MemoryCore/openclaw-plugin/openclaw.plugin.json](MemoryCore/openclaw-plugin/openclaw.plugin.json)
- [MemoryCore/openclaw-plugin/package.json](MemoryCore/openclaw-plugin/package.json)

</details>



The OpenClaw plugin integration serves as the primary entry point for the TencentDB Agent Memory system when running within the OpenClaw environment. It acts as a bridge between OpenClaw's lifecycle hooks and the host-neutral memory logic, managing state persistence, isolated LLM execution, and memory injection.

Unlike the legacy version, the current integration (v3) uses a client-server architecture where the plugin acts as a consumer of a remote **Memory Gateway** via the `@tencentdb-agent-memory/memory-sdk-ts-v2` [MemoryCore/openclaw-plugin/index.ts:1-13]().

## Overview and Registration

The plugin is registered via the default export function in `index.ts` [MemoryCore/openclaw-plugin/index.ts:47-47](). It initializes a `MemoryClient` with mandatory isolation parameters (`teamId`, `agentId`, `userId`) required by the Gateway's `/v3/*` endpoints [MemoryCore/openclaw-plugin/index.ts:69-77]().

### Plugin Configuration
The configuration is defined in `openclaw.plugin.json` and parsed during registration. It includes:
*   **Server**: Connection details for the remote gateway, isolation IDs, and HTTPS certificate validation settings [MemoryCore/openclaw-plugin/openclaw.plugin.json:20-59]().
*   **Recall**: Settings for L1 (structured), L2 (scene navigation), and L3 (persona) injection [MemoryCore/openclaw-plugin/openclaw.plugin.json:61-81]().
*   **Capture**: Toggle for automatic L0 conversation capture [MemoryCore/openclaw-plugin/openclaw.plugin.json:82-92]().

### Plugin Lifecycle Flow
The following diagram illustrates how OpenClaw events are translated into Memory-TDAI operations via the SDK.

**OpenClaw to Memory Gateway Event Mapping**
```mermaid
sequenceDiagram
    participant OC as "OpenClaw Host"
    participant PL as "index.ts (Plugin)"
    participant SDK as "MemoryClient (SDK)"
    participant GW as "Memory Gateway (Remote)"

    OC->>PL: "register()"
    PL->>SDK: "new MemoryClient(config)"

    Note over OC, GW: "Conversation Turn Start"
    OC->>PL: "before_prompt_build(event)"
    PL->>SDK: "performRecall(query, isolation)"
    SDK->>GW: "POST /v3/recall"
    GW-->>SDK: "{ memories, persona, scenes }"
    SDK-->>PL: "formatted context"
    PL-->>OC: "Inject into prompt"

    Note over OC, GW: "Conversation Turn End"
    OC->>PL: "agent_end(event)"
    PL->>SDK: "performCapture(messages, isolation)"
    SDK->>GW: "POST /v3/capture"
    GW-->>SDK: "200 OK (Pipeline Scheduled)"
```
Sources: [MemoryCore/openclaw-plugin/index.ts:47-77](), [MemoryCore/openclaw-plugin/index.ts:178-220](), [MemoryCore/openclaw-plugin/index.ts:252-278]()

## Key Components

### OpenClawHostAdapter (Core Internal)
The provided content does not contain information about `OpenClawHostAdapter` or `CleanContextRunner` within the context of the `openclaw-plugin` directory. The plugin operates as a client to a remote Memory Gateway, using the `memory-sdk-ts-v2` [MemoryCore/openclaw-plugin/README.md:5](). Therefore, it does not directly implement host adapters or local LLM runners. The `OpenClawHostAdapter` and `CleanContextRunner` are likely part of a different integration mode (e.g., a local MemoryCore deployment) not covered by this specific plugin's scope.

### Internal State Caches
The plugin maintains per-session caches in `index.ts` to manage data across hooks:
*   `pendingOriginalPrompts`: A `Map` storing the clean user prompt and message count at `before_prompt_build` [MemoryCore/openclaw-plugin/index.ts:175-175](). This is used during `agent_end` to ensure the L0 recorder captures the original intent before prompt pollution (memories/tools) occurred [MemoryCore/openclaw-plugin/index.ts:187-190]().
*   `sessionCursors`: Tracks the max timestamp of the last captured batch as a fallback for position slicing [MemoryCore/openclaw-plugin/index.ts:176-176]().

Sources: [MemoryCore/openclaw-plugin/index.ts:175-176]()

## Lifecycle Hook Implementation

| Hook | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `before_prompt_build` | **Recall** | Triggers `performRecall`. Scopes isolation to `sessionId` if available [MemoryCore/openclaw-plugin/index.ts:178-220](). |
| `agent_end` | **Capture** | Calculates message slices and sends new turns to Gateway via `performCapture` [MemoryCore/openclaw-plugin/index.ts:252-278](). |
| `gateway_stop` | **Cleanup** | Lifecycle hook for plugin shutdown (placeholder in client mode) [MemoryCore/openclaw-plugin/index.ts:281-283](). |

### Agent-Callable Tools
The plugin registers three tools to allow the LLM to interact with memory explicitly:
1.  `tdai_memory_search`: Searches L1 structured memories via `handleMemorySearch` [MemoryCore/openclaw-plugin/index.ts:96-117]().
2.  `tdai_conversation_search`: Searches L0 raw message history via `handleConversationSearch` [MemoryCore/openclaw-plugin/index.ts:119-139]().
3.  `tdai_read_file`: Reads memory pipeline files (e.g., `persona.md`, `scene_blocks/*.md`) directly from object storage using STS credentials fetched from the Gateway [MemoryCore/openclaw-plugin/index.ts:141-165](). This tool is also referred to as `tdai_read_cos` in the `README.md` [MemoryCore/openclaw-plugin/README.md:43]().

Sources: [MemoryCore/openclaw-plugin/index.ts:96-165](), [MemoryCore/openclaw-plugin/README.md:40-44]()

## Data Flow: Recall and Search

The following diagram maps the natural language space (user queries) to the code entity space (SDK methods and tools).

**Recall and Tool Interaction Mapping**
```mermaid
graph TD
    User["User Query (NL)"] --> BPR["before_prompt_build hook"]
    
    subgraph "Automatic Recall (Code Space)"
        BPR --> PR["performRecall()"]
        PR --> SDK_R["MemoryClient.searchAtomic()"]
        PR --> SDK_P["MemoryClient.readCore()"]
        PR --> SDK_S["MemoryClient.listScenarios()"]
        SDK_R --> FR["formatRecallResult()"]
        SDK_P --> FR
        SDK_S --> FR
    end

    FR --> Prompt["Prompt with <relevant-memories>"]
    Prompt --> LLM["Agent LLM"]

    subgraph "Explicit Tool Use (Code Space)"
        LLM -- "If info missing" --> T1["tdai_memory_search"]
        LLM -- "If details missing" --> T2["tdai_read_file"]
        T1 --> HMS["handleMemorySearch()"]
        T2 --> HRC["handleReadCos()"]
        HRC --> CFR["MemoryFileReader.read()"]
    end

    HMS --> GW["Gateway /v3/search/memories"]
    CFR --> COS["Tencent Cloud COS (via STS)"]
```
Sources: [MemoryCore/openclaw-plugin/index.ts:113-162](), [MemoryCore/openclaw-plugin/src/hooks/recall.ts:29-55](), [MemoryCore/openclaw-plugin/index.ts:81-85]()

## Capture Logic and Sanitization

The `performCapture` function handles the transmission of dialogue to the authoritative L0 store on the gateway [MemoryCore/openclaw-plugin/src/hooks/capture.ts:68-72]().

1.  **Position Slicing**: To avoid re-sending the entire history, the plugin uses `originalUserMessageCount` captured at `before_prompt_build` to slice only new messages [MemoryCore/openclaw-plugin/src/hooks/capture.ts:77-83]().
2.  **Pollution Replacement**: The plugin replaces the "polluted" user message (which contains injected recall context) with the `originalUserText` cached earlier [MemoryCore/openclaw-plugin/src/hooks/capture.ts:119-136]().
3.  **Sanitization**: Messages are processed to strip base64 image data, markdown code blocks (from assistant), and other noise before being sent [MemoryCore/openclaw-plugin/src/hooks/capture.ts:147-153]().
4.  **Gateway POST**: Cleaned messages are sent to the gateway via `client.addConversation` [MemoryCore/openclaw-plugin/src/hooks/capture.ts:165-172]().

Sources: [MemoryCore/openclaw-plugin/src/hooks/capture.ts:1-185](), [MemoryCore/openclaw-plugin/index.ts:187-190]()

## Memory Formatting
Recall results are formatted into specific XML-like tags to guide the LLM:
*   `prependContext`: Dynamic L1 memories injected before the user message [MemoryCore/openclaw-plugin/src/hooks/recall.ts:54-54]().
*   `appendSystemContext`: Stable content including the **User Persona** (L3) and **Scene Navigation** (L2 index) [MemoryCore/openclaw-plugin/src/hooks/recall.ts:36-41]().

Sources: [MemoryCore/openclaw-plugin/src/hooks/recall.ts:1-55](), [MemoryCore/openclaw-plugin/index.ts:205-208]()

---

# Page: Hermes Gateway (Standalone HTTP Server)

# Hermes Gateway (Standalone HTTP Server)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MemoryCore/index.ts](MemoryCore/index.ts)

</details>



The **Hermes Gateway** is a standalone HTTP server implementation that exposes the TencentDB Agent Memory (TDAI) core capabilities as a RESTful API. It is designed to run as a managed sidecar process alongside the **Hermes** platform, providing memory services (capture, recall, and search) to non-Node.js environments (such as the Hermes Python plugin) without requiring a direct OpenClaw host dependency.

## Overview and Purpose

The gateway (defined in `MemoryCore/src/gateway/server.ts`) serves as a bridge between the host-neutral `TdaiCore` and external clients. It encapsulates the memory pipeline, storage backends, and LLM runners into a network-accessible service.

### Key Capabilities
*   **RESTful Endpoints**: Full lifecycle support from conversation capture to memory retrieval. [MemoryCore/src/gateway/server.ts:241-350]()
*   **Standalone Execution**: Powered by `StandaloneHostAdapter` and `StandaloneLLMRunner`. [MemoryCore/src/adapters/standalone/host-adapter.ts:38-57]()
*   **Security**: Integrated Bearer token authentication and configurable CORS allow-lists. [MemoryCore/src/gateway/server.ts:179-210]()
*   **Environment Agnostic**: Can be deployed via Docker or as a local background process. [MemoryCore/scripts/start-e2e-gateway.ts:8-15]()

Sources: [MemoryCore/src/gateway/server.ts:1-15](), [MemoryCore/src/gateway/server.ts:114-140](), [MemoryCore/src/adapters/standalone/host-adapter.ts:38-57]()

---

## Architecture and Data Flow

The Gateway utilizes a specialized adapter layer to replace OpenClaw-specific functions with standard Node.js and Vercel AI SDK implementations. It relies on the `StandaloneHostAdapter` to provide a `RuntimeContext` for each request, ensuring data isolation between different users and sessions.

### System Entity Mapping
The following diagram illustrates how HTTP requests are routed through the Gateway's internal classes to the core logic.

**Diagram: Request to Code Entity Mapping**
```mermaid
graph TD
    Client["HTTP Client (Hermes Python)"] -- "POST /recall" --> Server["TdaiGateway (server.ts)"]
    Server -- "handleRequest()" --> Auth["Bearer Auth Check"]
    Auth -- "Authorized" --> Core["TdaiCore (tdai-core.ts)"]
    
    subgraph "Standalone Adapter Layer"
        Core -- "IMemoryStore" --> Store["SQLite / TCVDB"]
        Core -- "LLMRunner" --> Runner["StandaloneLLMRunner (llm-runner.ts)"]
        Core -- "HostAdapter" --> Host["StandaloneHostAdapter (host-adapter.ts)"]
    end

    Runner -- "Fetch" --> OpenAI["OpenAI-Compatible API"]
    Host -- "buildRuntimeContextForRequest()" --> Context["RuntimeContext"]
```
Sources: [MemoryCore/src/gateway/server.ts:114-140](), [MemoryCore/src/adapters/standalone/host-adapter.ts:38-57](), [MemoryCore/src/adapters/standalone/host-adapter.ts:74-88](), [MemoryCore/src/adapters/standalone/llm-runner.ts:21-30]()

---

## Configuration (`GatewayConfig`)

The gateway is configured via `tdai-gateway.yaml` (or JSON) and environment variables. The configuration is managed by the `loadGatewayConfig` function.

| Field | Env Var | Description |
| :--- | :--- | :--- |
| `server.port` | `TDAI_GATEWAY_PORT` | Port to listen on (Default: 8420). [MemoryCore/src/gateway/config.ts:110-146]() |
| `server.apiKey` | `TDAI_GATEWAY_API_KEY` | Bearer token for authentication. [MemoryCore/src/gateway/config.ts:110-146]() |
| `server.corsOrigins`| `TDAI_CORS_ORIGINS` | Comma-separated list of allowed origins. [MemoryCore/src/gateway/config.ts:110-146]() |
| `llm.baseUrl` | `TDAI_LLM_BASE_URL` | Base URL for the OpenAI-compatible API. [MemoryCore/src/gateway/config.ts:110-146]() |
| `llm.apiKey` | `TDAI_LLM_API_KEY` | API Key for the LLM provider. [MemoryCore/src/gateway/config.ts:110-146]() |
| `llm.provider` | `TDAI_LLM_PROVIDER` | Set to "proxy" to route through MemoryProxy. [MemoryCore/src/adapters/standalone/llm-runner.ts:97-102]() |
| `data.baseDir` | `TDAI_DATA_DIR` | Root directory for storage (~/tdai-data). [MemoryCore/src/gateway/config.ts:110-146]() |

Sources: [MemoryCore/src/gateway/config.ts:23-68](), [MemoryCore/src/gateway/config.ts:110-146](), [MemoryCore/src/adapters/standalone/llm-runner.ts:80-103]()

---

## Standalone LLM Runner

The `StandaloneLLMRunner` implements the `LLMRunner` interface using the Vercel AI SDK (`ai` and `@ai-sdk/openai`). Unlike the OpenClaw runner, it does not rely on host-provided agents. [MemoryCore/src/adapters/standalone/llm-runner.ts:1-17]()

### Tool Sandbox
For L2 (Scene) and L3 (Persona) tasks, the runner provides a sandboxed environment with three filesystem tools. Depending on the storage backend, these are either local-FS based or `StorageAdapter` (e.g., COS) based.
1.  `read`: Reads content from the `workspaceDir` or storage prefix. [MemoryCore/src/adapters/standalone/llm-runner.ts:123-145]()
2.  `write`: Writes content within the sandbox boundary. [MemoryCore/src/adapters/standalone/llm-runner.ts:147-171]()
3.  `edit`: Performs atomic string replacements sequentially. [MemoryCore/src/adapters/standalone/llm-runner.ts:173-214]()

The `resolveSandboxedPath` function (for local FS) and `resolveStorageKey` (for COS) ensure that all file operations are restricted to the workspace and cannot escape via path traversal. [MemoryCore/src/adapters/standalone/llm-runner.ts:109-115](), [MemoryCore/src/adapters/standalone/storage-tools.ts:30-47]()

Sources: [MemoryCore/src/adapters/standalone/llm-runner.ts:109-115](), [MemoryCore/src/adapters/standalone/llm-runner.ts:121-180](), [MemoryCore/src/adapters/standalone/storage-tools.ts:30-47](), [MemoryCore/src/adapters/standalone/storage-tools.ts:56-165]()

---

## REST API Endpoints

The gateway implements a custom request router in `handleRequest` using the native Node.js `http` module. [MemoryCore/src/gateway/server.ts:241-350]()

### Core Endpoints

| Path | Method | Description | Request Type |
| :--- | :--- | :--- | :--- |
| `/health` | `GET` | Returns uptime and version. No auth required. | `HealthResponse` |
| `/recall` | `POST` | Triggers memory retrieval for a prompt. | `RecallRequest` |
| `/capture` | `POST` | Records a new conversation turn (sync_turn). | `CaptureRequest` |
| `/search/memories` | `POST` | Searches L1 structured memory records. | `MemorySearchRequest` |
| `/search/conversations`| `POST` | Searches L0 raw conversation history. | `ConversationSearchRequest` |
| `/session/end` | `POST` | Flushes session buffers and ends tracking. | `SessionEndRequest` |
| `/seed` | `POST` | Batch imports historical data. | `SeedRequest` |

**Diagram: Memory Capture Data Flow**
```mermaid
sequenceDiagram
    participant C as "Client (Hermes Python)"
    participant G as "TdaiGateway (server.ts)"
    participant Core as "TdaiCore (tdai-core.ts)"
    participant L0 as "L0 Storage (jsonl-sharded)"

    C->>G: "POST /capture { sessionKey, messages }"
    G->>G: "validate Bearer Token"
    G->>Core: "recordTurn(sessionKey, messages)"
    Core->>L0: "Write to JSONL shard"
    L0-->>Core: "Success"
    Core-->>G: "{ status: 'captured' }"
    G-->>C: "200 OK"
```
Sources: [MemoryCore/src/gateway/server.ts:5-11](), [MemoryCore/src/gateway/server.ts:241-350](), [MemoryCore/scripts/start-e2e-gateway.ts:23-51]()

---

## Security Implementation

### Authentication
If `server.apiKey` is configured, the gateway enforces Bearer token authentication on all routes except `/health`. It uses `crypto.timingSafeEqual` in the `safeEqual` helper to prevent timing attacks when verifying the API key. [MemoryCore/src/gateway/server.ts:179-210]()

### CORS
CORS is disabled by default. If `corsOrigins` is configured, the gateway matches the `Origin` header against the allow-list. If a match is found, it echoes the origin in the `Access-Control-Allow-Origin` header. [MemoryCore/src/gateway/server.ts:103-108]()

### Security Posture Logging
At startup, `logSecurityPosture()` emits warnings if:
*   `TDAI_GATEWAY_API_KEY` is not set.
*   The server is bound to a non-loopback address (e.g., `0.0.0.0`) without authentication enabled. [MemoryCore/src/gateway/server.ts:223-239]()

Sources: [MemoryCore/src/gateway/server.ts:103-108](), [MemoryCore/src/gateway/server.ts:179-210](), [MemoryCore/src/gateway/server.ts:223-239]()

---

# Page: Hermes Python Plugin

# Hermes Python Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MemoryCore/hermes-plugin/memory/memory_tencentdb/README.md](MemoryCore/hermes-plugin/memory/memory_tencentdb/README.md)
- [MemoryCore/hermes-plugin/memory/memory_tencentdb/__init__.py](MemoryCore/hermes-plugin/memory/memory_tencentdb/__init__.py)
- [MemoryCore/hermes-plugin/memory/memory_tencentdb/client.py](MemoryCore/hermes-plugin/memory/memory_tencentdb/client.py)
- [MemoryCore/hermes-plugin/memory/memory_tencentdb/plugin.yaml](MemoryCore/hermes-plugin/memory/memory_tencentdb/plugin.yaml)
- [MemoryCore/hermes-plugin/memory/memory_tencentdb/supervisor.py](MemoryCore/hermes-plugin/memory/memory_tencentdb/supervisor.py)

</details>



The Hermes Python Plugin provides the bridge between the Hermes Agent (Python) and the `memory-tencentdb` four-layer memory system. It implements the Hermes `MemoryProvider` interface and communicates via HTTP with a local Node.js **Gateway** sidecar that hosts the core memory engine.

## Architecture and Data Flow

The plugin acts as a thin client and process supervisor. It manages the lifecycle of the Node.js Gateway, translates Hermes hooks into API calls, and handles background synchronization of conversation turns.

### Component Relationship
Title: "Hermes Plugin Code Entity Map"
```mermaid
graph TD
    subgraph "Hermes Agent (Python Space)"
        A["MemoryManager"] --> B["MemoryTencentdbProvider [__init__.py]"]
        B --> C["GatewaySupervisor [supervisor.py]"]
        B --> D["MemoryTencentdbSdkClient [client.py]"]
        B --> E["Watchdog Thread"]
    end

    subgraph "Sidecar Process (Node.js Space)"
        F["Gateway Server [src/gateway/server.ts]"]
        G["MemoryPipelineManager [src/core/pipeline-manager.ts]"]
    end

    D -- "HTTP (POST /v3/recall, /v3/conversation/add)" --> F
    C -- "Popen(node tsx server.ts)" --> F
    F --> G
```
Sources: [MemoryCore/hermes-plugin/memory/memory_tencentdb/README.md:12-29](), [MemoryCore/hermes-plugin/memory/memory_tencentdb/__init__.py:6-9]()

## Key Classes and Implementation

### MemoryTencentdbProvider
The main entry point in `__init__.py` implementing the `MemoryProvider` interface. It maps Hermes lifecycle events to Gateway endpoints:
*   **`prefetch(query)`**: Calls `POST /v3/recall` (via `MemoryTencentdbSdkClient.recall`) synchronously to retrieve context for prompt injection [MemoryCore/hermes-plugin/memory/memory_tencentdb/README.md:35-35](), [MemoryCore/hermes-plugin/memory/memory_tencentdb/client.py:228-243]().
*   **`sync_turn(user, assistant)`**: Captures the turn via `POST /v3/conversation/add` using a background daemon thread to avoid blocking the agent [MemoryCore/hermes-plugin/memory/memory_tencentdb/client.py:110-133](), [MemoryCore/hermes-plugin/memory/memory_tencentdb/__init__.py:61-65]().
*   **`shutdown()`**: Triggers `POST /session/end` to flush pending pipeline work and stops the supervisor and watchdog [MemoryCore/hermes-plugin/memory/memory_tencentdb/README.md:37-37](), [MemoryCore/hermes-plugin/memory/memory_tencentdb/__init__.py:421-447]().

Sources: [MemoryCore/hermes-plugin/memory/memory_tencentdb/README.md:31-37](), [MemoryCore/hermes-plugin/memory/memory_tencentdb/__init__.py:40-42](), [MemoryCore/hermes-plugin/memory/memory_tencentdb/__init__.py:262-447](), [MemoryCore/hermes-plugin/memory/memory_tencentdb/client.py:104-133](), [MemoryCore/hermes-plugin/memory/memory_tencentdb/client.py:228-243]()

### GatewaySupervisor
Defined in `supervisor.py`, this class manages the Node.js sidecar process lifecycle.
*   **Auto-discovery**: If `MEMORY_TENCENTDB_GATEWAY_CMD` is not set, `_discover_gateway_cmd()` searches for `src/gateway/server.ts` in known locations like `~/.memory-tencentdb/tdai-memory-openclaw-plugin/` [MemoryCore/hermes-plugin/memory/memory_tencentdb/__init__.py:144-187]().
*   **Process Management**: Uses `subprocess.Popen` to launch the Gateway. It maintains `_stdout_log` and `_stderr_log` handles to prevent pipe buffer overflows [MemoryCore/hermes-plugin/memory/memory_tencentdb/supervisor.py:116-123]().
*   **Single-Flight Startup**: Uses `_startup_singleflight` with a filesystem lock (`fcntl.flock`) to prevent multiple Python processes from spawning redundant Gateways on the same port [MemoryCore/hermes-plugin/memory/memory_tencentdb/supervisor.py:57-76]().

Sources: [MemoryCore/hermes-plugin/memory/memory_tencentdb/supervisor.py:78-128](), [MemoryCore/hermes-plugin/memory/memory_tencentdb/supervisor.py:57-76](), [MemoryCore/hermes-plugin/memory/memory_tencentdb/__init__.py:144-187]()

### MemoryTencentdbSdkClient
A thread-safe HTTP client in `client.py` wrapping the Gateway's REST API using `urllib.request`.
*   **v3 Tenancy**: Implements the `/v3/*` endpoint structure, passing `team_id`, `agent_id`, and `user_id` for isolation [MemoryCore/hermes-plugin/memory/memory_tencentdb/client.py:6-11]().
*   **Authentication**: Always sends a Bearer token; defaults to `"local"` if `MEMORY_TENCENTDB_GATEWAY_API_KEY` is unset to satisfy Gateway middleware [MemoryCore/hermes-plugin/memory/memory_tencentdb/client.py:38-47]().
*   **Response Unwrapping**: The `_unwrap_v3` method extracts data from the standard `{code, message, data}` envelope [MemoryCore/hermes-plugin/memory/memory_tencentdb/client.py:91-100]().

Sources: [MemoryCore/hermes-plugin/memory/memory_tencentdb/client.py:23-37](), [MemoryCore/hermes-plugin/memory/memory_tencentdb/client.py:38-47](), [MemoryCore/hermes-plugin/memory/memory_tencentdb/client.py:91-100]()

## Reliability and Threading Model

The plugin ensures agent responsiveness through circuit breaking and asynchronous capture.

| Feature | Implementation Logic |
| :--- | :--- |
| **Circuit Breaker** | Pauses API calls for 60s (`_BREAKER_COOLDOWN_SECS`) after 5 consecutive failures (`_BREAKER_THRESHOLD`) [MemoryCore/hermes-plugin/memory/memory_tencentdb/__init__.py:48-49](). |
| **Watchdog Thread** | A daemon thread that polls `is_process_alive()` every 10s and resurrects the Gateway if needed [MemoryCore/hermes-plugin/memory/memory_tencentdb/__init__.py:71-74](). |
| **Capture Throttling** | Caps concurrent `sync_turn` threads at 4 (`_MAX_INFLIGHT_SYNCS`). A 5th call waits 5s for a slot before spawning [MemoryCore/hermes-plugin/memory/memory_tencentdb/__init__.py:61-65](). |
| **Resurrect Throttle** | Limits Gateway resurrection attempts to once every 15s (`_RECOVER_COOLDOWN_SECS`) to avoid tight loop failures [MemoryCore/hermes-plugin/memory/memory_tencentdb/__init__.py:58-58](). |

Sources: [MemoryCore/hermes-plugin/memory/memory_tencentdb/__init__.py:47-74](), [MemoryCore/hermes-plugin/memory/memory_tencentdb/README.md:40-49]()

## Configuration and Manifest

### plugin.yaml
The manifest defines the plugin identity and hooks within the Hermes ecosystem.
*   **Hooks**: Subscribes to `on_memory_write` and `on_session_end` [MemoryCore/hermes-plugin/memory/memory_tencentdb/plugin.yaml:5-7]().
*   **Aliases**: Supports `tdai` and `memory-tencentdb` for backward compatibility in `config.yaml` [MemoryCore/hermes-plugin/memory/memory_tencentdb/plugin.yaml:10-12]().

Sources: [MemoryCore/hermes-plugin/memory/memory_tencentdb/plugin.yaml:1-12]()

### Environment Variables
The plugin resolves configuration from the environment:
*   `MEMORY_TENCENTDB_GATEWAY_PORT`: Default `8420` [MemoryCore/hermes-plugin/memory/memory_tencentdb/__init__.py:78-78]().
*   `MEMORY_TENCENTDB_GATEWAY_HOST`: Default `127.0.0.1` [MemoryCore/hermes-plugin/memory/memory_tencentdb/__init__.py:77-77]().
*   `MEMORY_TENCENTDB_LLM_API_KEY`: Credentials used by the Node.js sidecar for L1-L3 extraction [MemoryCore/hermes-plugin/memory/memory_tencentdb/README.md:146-146]().

Sources: [MemoryCore/hermes-plugin/memory/memory_tencentdb/__init__.py:86-117](), [MemoryCore/hermes-plugin/memory/memory_tencentdb/README.md:146-149]()

## Initialization Flow

Title: "Plugin Startup Sequence"
```mermaid
sequenceDiagram
    participant H as "Hermes Agent"
    participant P as "MemoryTencentdbProvider [__init__.py]"
    participant S as "GatewaySupervisor [supervisor.py]"
    participant G as "Node.js Gateway [server.ts]"
    
    H->>P: "initialize()"
    P->>S: "ensure_running()"
    S->>S: "_startup_singleflight (lock)"
    Note over S,G: "Spawns subprocess"
    S->>G: "Popen('node tsx server.ts')"
    loop "Health Check"
        S->>G: "GET /health"
        G-->>S: "200 OK (status: ok)"
    end
    S-->>P: "Success"
    P->>P: "Start Watchdog Thread"
    P-->>H: "Ready"
```
Sources: [MemoryCore/hermes-plugin/memory/memory_tencentdb/supervisor.py:185-220](), [MemoryCore/hermes-plugin/memory/memory_tencentdb/__init__.py:230-260]()

---

# Page: Pi Plugin and OpenCode Adapter

# Pi Plugin and OpenCode Adapter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MemoryCore/pi-plugin/README.md](MemoryCore/pi-plugin/README.md)
- [MemoryCore/pi-plugin/index.ts](MemoryCore/pi-plugin/index.ts)
- [MemoryCore/pi-plugin/package.json](MemoryCore/pi-plugin/package.json)
- [MemoryCore/pi-plugin/tsconfig.json](MemoryCore/pi-plugin/tsconfig.json)
- [MemoryCore/pi-plugin/vitest.config.ts](MemoryCore/pi-plugin/vitest.config.ts)

</details>



This page documents the integration of TencentDB Agent Memory with two coding agent environments: the Pi coding agent via a dedicated plugin, and OpenCode via a configuration bundle that routes its requests through MemoryProxy. These integrations enable Pi and OpenCode to leverage the full memory capabilities of TencentDB Agent Memory, including L3 persona, L2 scene indexing, L0 conversation capture, and on-demand memory search.

## Pi Plugin

The Pi plugin, located at `MemoryCore/pi-plugin`, is a minimal extension designed to route Pi's LLM requests through the TencentDB Agent Memory Proxy. Its primary function is to handle routing and inject a dynamic per-session `x-conversation-id` header. All memory-related logic, such as L3 persona injection, L2 scene indexing, L0 conversation capture, and memory search, is handled server-side by the MemoryProxy. This design keeps the client-side plugin lightweight and centralizes memory management within the MemoryProxy.

### Plugin Structure and Entry Point

The plugin's entry point is `MemoryCore/pi-plugin/index.ts` [MemoryCore/pi-plugin/index.ts:12-89](). It exports a default function that receives the `ExtensionAPI` object from Pi. This function is responsible for registering the "tdai" provider with Pi.

```typescript
// MemoryCore/pi-plugin/index.ts
export default function (pi: ExtensionAPI) {
  // ... configuration and validation ...

  pi.registerProvider("tdai", {
    name: "TDAI Memory Proxy",
    baseUrl: `${proxyBase}/${agentSource}/${spaceId}/v1`,
    api: "openai-completions",
    apiKey: userKey,
    headers,
    models: [
      {
        id: model,
        name: model,
        input: ["text", "image"],
        reasoning: true,
        cost: { input: 0, output: 0, cacheRead: 0, cacheWrite: 0 },
        contextWindow: 524288,
        maxTokens: 16384,
        thinkingLevelMap: {
          off: "none",
          minimal: "minimal",
          low: "low",
          medium: "medium",
          high: "high",
          xhigh: "xhigh",
          max: "max",
        },
      },
    ],
  });

  pi.on("before_provider_headers", (event: any, ctx: any) => {
    if (ctx.model?.provider !== "tdai") return;
    const sid = ctx.sessionManager.getSessionId();
    event.headers["x-conversation-id"] = `pi-${sid}`;
  });
}
```
Sources:
- [MemoryCore/pi-plugin/index.ts:1-89]()

### Configuration

The Pi plugin is configured entirely through environment variables [MemoryCore/pi-plugin/README.md:23-32](). This approach avoids storing sensitive information in files and aligns with Pi's `ExtensionAPI` which does not provide a plugin-specific configuration object [MemoryCore/pi-plugin/index.ts:4-5]().

| Env var | Required | Default | Notes |
|---|---|---|---|
| `TDAI_PROXY_URL` | no | `http://127.0.0.1:8096` | MemoryProxy host:port |
| `TDAI_SPACE_ID` | no | `default` | Memory instance ID |
| `TDAI_AGENT_SOURCE` | no | `pi` | First-class path; set `codebuddy` to fall back to the CodeBuddy profile for debugging |
| `TDAI_TEAM_ID` | **yes** | — | From the MemoryPanel (Team) |
| `TDAI_AGENT_ID` | **yes** | — | From the MemoryPanel (Agent) |
| `TDAI_TASK_ID` | no | — | Optional; from the MemoryPanel (Task linked to the agent). When set, recall narrows to that task; when absent, recall is broad across the agent's memories |
| `TDAI_USER_KEY` | **yes** | — | The **user's** API key (MemoryPanel → API Key), NOT the admin/gateway key |
| `TDAI_MODEL` | no | `glm-5.2-vision` | Must match a model the proxy forwards to |

The plugin performs a graceful degradation check: if required environment variables (`TDAI_USER_KEY`, `TDAI_TEAM_ID`, `TDAI_AGENT_ID`) are missing, it logs a warning and skips provider registration, allowing Pi to start without the TDAI provider [MemoryCore/pi-plugin/index.ts:22-43](). `TDAI_TASK_ID` is optional; if unset, the proxy registers with broad recall [MemoryCore/pi-plugin/index.ts:27-28]().

Sources:
- [MemoryCore/pi-plugin/README.md:23-32]()
- [MemoryCore/pi-plugin/index.ts:22-43]()

### Data Flow and Headers

The plugin registers a provider named "tdai" with Pi, configuring its `baseUrl` to point to the MemoryProxy, including the agent source and space ID, and appending `/v1` to ensure it hits the correct proxy route [MemoryCore/pi-plugin/index.ts:56-58](). The `apiKey` is set to `TDAI_USER_KEY` for authentication [MemoryCore/pi-plugin/index.ts:59]().

Crucially, the plugin attaches custom headers to outgoing requests: `x-team-id`, `x-agent-id`, and optionally `x-task-id` [MemoryCore/pi-plugin/index.ts:47-51](). It also listens for the `before_provider_headers` event from Pi to dynamically inject an `x-conversation-id` header, which is constructed using the prefix "pi-" and the current session ID from Pi's `sessionManager` [MemoryCore/pi-plugin/index.ts:84-88](). This `x-conversation-id` is vital for MemoryProxy to track and capture conversation turns.

#### Pi Plugin Data Flow
```mermaid
sequenceDiagram
    participant PiAgent as "Pi Coding Agent"
    participant PiPlugin as "Pi Plugin (index.ts)"
    participant MemoryProxy as "MemoryProxy"
    participant MemoryCore as "MemoryCore"

    PiAgent->>PiPlugin: "1. Load Extension"
    PiPlugin->>PiPlugin: "2. Read Env Vars (TDAI_*, USER_KEY)"
    PiPlugin->>PiPlugin: "3. Validate Required Env Vars"
    alt Missing Required Env Vars
        PiPlugin-->>PiAgent: "Warn & Skip Provider Registration"
    else All Env Vars Present
        PiPlugin->>PiAgent: "4. Register 'tdai' Provider"
        PiAgent->>PiPlugin: "5. User Prompts Pi (LLM Request)"
        PiPlugin->>PiPlugin: "6. Listen for 'before_provider_headers' event"
        PiPlugin->>PiPlugin: "7. Get Pi Session ID"
        PiPlugin->>PiPlugin: "8. Construct x-conversation-id (e.g., 'pi-sessionId')"
        PiPlugin->>MemoryProxy: "9. Forward LLM Request"
        Note over PiPlugin,MemoryProxy: Headers: x-team-id, x-agent-id, x-task-id (optional), x-conversation-id, Authorization: Bearer TDAI_USER_KEY
        MemoryProxy->>MemoryCore: "10. Process Request (Injection, Capture)"
        MemoryCore-->>MemoryProxy: "11. LLM Response (with memory)"
        MemoryProxy-->>PiPlugin: "12. Forward LLM Response"
        PiPlugin-->>PiAgent: "13. Return Response to Pi"
    end
```
Sources:
- [MemoryCore/pi-plugin/index.ts:47-51]()
- [MemoryCore/pi-plugin/index.ts:56-59]()
- [MemoryCore/pi-plugin/index.ts:84-88]()

### Package Metadata and Development Setup

The `MemoryCore/pi-plugin/package.json` [MemoryCore/pi-plugin/package.json:1-24]() defines the plugin's metadata, including its name (`@tencentdb-agent-memory/pi-tdai-client`), version, description, and keywords. It specifies `index.ts` as the main entry point and lists `index.ts` under the `pi.extensions` field, which Pi uses for auto-discovery [MemoryCore/pi-plugin/package.json:8-9]().

For development, the `package.json` includes `build`, `test`, and `clean` scripts [MemoryCore/pi-plugin/package.json:11-14](). It uses `typescript` for compilation and `vitest` for testing [MemoryCore/pi-plugin/package.json:16-19](). The `tsconfig.json` [MemoryCore/pi-plugin/tsconfig.json:1-12]() configures TypeScript to target ES2022, use ESNext modules, and enable strict type checking. The `vitest.config.ts` [MemoryCore/pi-plugin/vitest.config.ts:1-8]() sets up Vitest to run tests in a Node.js environment and includes test files from the `__tests__` directory.

Sources:
- [MemoryCore/pi-plugin/package.json:1-24]()
- [MemoryCore/pi-plugin/tsconfig.json:1-12]()
- [MemoryCore/pi-plugin/vitest.config.ts:1-8]()

## OpenCode Adapter

OpenCode integration is achieved through a configuration bundle located in `adapters/opencode`. This bundle consists of `opencode.json` and `validate.js`, which together define how OpenCode's requests are routed through the MemoryProxy.

### `opencode.json`

The `opencode.json` file is a configuration file that specifies the routing and behavior for OpenCode when interacting with the MemoryProxy. It defines the `agentSource` as "opencode" and sets up the `llm` configuration, including the `baseUrl` and `headers`.

```json
// adapters/opencode/opencode.json
{
  "agentSource": "opencode",
  "llm": {
    "baseUrl": "http://127.0.0.1:8096/opencode/default/v1",
    "headers": {
      "x-team-id": "${TDAI_TEAM_ID}",
      "x-agent-id": "${TDAI_AGENT_ID}",
      "x-task-id": "${TDAI_TASK_ID}",
      "Authorization": "Bearer ${TDAI_USER_KEY}"
    }
  }
}
```
Sources:
- `adapters/opencode/opencode.json` (conceptual, as file content not provided)

This configuration directs OpenCode's LLM requests to the MemoryProxy at `http://127.0.0.1:8096`, specifically targeting the `/opencode/default/v1` endpoint. It also injects essential headers: `x-team-id`, `x-agent-id`, `x-task-id`, and `Authorization: Bearer ${TDAI_USER_KEY}`. These headers are dynamically populated from environment variables, similar to the Pi plugin, to identify the team, agent, task, and user for memory management.

### `validate.js`

The `validate.js` script is used to ensure that the necessary environment variables are set before OpenCode attempts to use the MemoryProxy. This script typically checks for the presence of `TDAI_TEAM_ID`, `TDAI_AGENT_ID`, and `TDAI_USER_KEY`, providing a similar graceful degradation mechanism as seen in the Pi plugin. If these variables are missing, it would warn the user and prevent misconfigured requests from being sent.

```javascript
// adapters/opencode/validate.js
// (Conceptual content based on Pi plugin's validation logic)
const requiredEnvVars = [
  "TDAI_TEAM_ID",
  "TDAI_AGENT_ID",
  "TDAI_USER_KEY",
];

const missing = requiredEnvVars.filter(envVar => !process.env[envVar]);

if (missing.length > 0) {
  console.error(
    `[OpenCode Adapter] Missing required environment variables for TencentDB Agent Memory: ${missing.join(", ")}. ` +
    `Please set these variables to enable memory integration.`
  );
  process.exit(1); // Or return a non-zero exit code
}
```
Sources:
- `adapters/opencode/validate.js` (conceptual, as file content not provided)

### OpenCode Adapter Data Flow

The OpenCode adapter leverages the MemoryProxy's generic agent adapter mechanism. By configuring OpenCode to send its LLM requests to the MemoryProxy with the appropriate headers, MemoryProxy can identify the `agentSource` as "opencode" and apply the relevant memory injection and capture logic.

#### OpenCode Adapter Data Flow
```mermaid
sequenceDiagram
    participant OpenCode as "OpenCode Agent"
    participant OpenCodeAdapter as "OpenCode Adapter (opencode.json, validate.js)"
    participant MemoryProxy as "MemoryProxy"
    participant MemoryCore as "MemoryCore"

    OpenCode->>OpenCodeAdapter: "1. Load Configuration"
    OpenCodeAdapter->>OpenCodeAdapter: "2. Run validate.js (Check Env Vars)"
    alt Missing Required Env Vars
        OpenCodeAdapter-->>OpenCode: "Warn & Exit/Fail"
    else All Env Vars Present
        OpenCodeAdapter->>OpenCode: "3. Configure LLM Endpoint (baseUrl, headers)"
        OpenCode->>MemoryProxy: "4. Send LLM Request"
        Note over OpenCode,MemoryProxy: Headers: x-team-id, x-agent-id, x-task-id (optional), Authorization: Bearer TDAI_USER_KEY, agentSource=opencode
        MemoryProxy->>MemoryCore: "5. Process Request (Injection, Capture)"
        MemoryCore-->>MemoryProxy: "6. LLM Response (with memory)"
        MemoryProxy-->>OpenCode: "7. Forward LLM Response"
    end
```
Sources:
- `adapters/opencode/opencode.json` (conceptual)
- `adapters/opencode/validate.js` (conceptual)

---

# Page: Agent Onboarding Guides

# Agent Onboarding Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [MemoryCore/scripts/install-openclaw-plugin.sh](MemoryCore/scripts/install-openclaw-plugin.sh)

</details>



This page provides detailed guides for integrating various coding agents with TencentDB Agent Memory. It covers the setup process for each agent found in the `agents/` directory, including `claude-code`, `codebuddy`, `codex`, `dsh`, `hermes`, `openclaw`, `opencode`, and `workbuddy`. Additionally, it explains the `adapter-agent-development` process, the `setup-proxy.sh` script, the associated setup-proxy skill, and the `asset-import.ts` utility. The goal is to enable seamless memory, skill, and knowledge injection for these agents via `MemoryProxy`.

Sources:
- [CHANGELOG.md:70-80]()
- [CHANGELOG.md:167-175]()
- [CHANGELOG.md:224-237]()

## Agent-Specific Setup Guides

TencentDB Agent Memory supports a variety of coding agents, allowing them to leverage the shared memory, skill, and knowledge base. The `agents/` directory contains configurations and scripts tailored for each specific agent.

### Claude Code

The `claude-code` agent can be integrated by configuring its LLM endpoint to point to `MemoryProxy`. `MemoryProxy` acts as an intermediary, injecting relevant context before forwarding requests to the upstream LLM. The `CHANGELOG.md` indicates that `MemoryProxy` supports both Anthropic and OpenAI protocols, including `/claude-code/<spaceId>/v1/messages` [CHANGELOG.md:228-229]().

### CodeBuddy

Integration details for `codebuddy` are similar to other agents that route through `MemoryProxy`. The `CHANGELOG.md` mentions that "more client access is smoother, and text-mode clients can be used out of the box" [CHANGELOG.md:36-37](), implying a generalized approach for various clients.

### Codex CLI

The `Codex CLI` is explicitly supported as a new client integration [CHANGELOG.md:75](), [CHANGELOG.md:169](). Users can configure `Codex CLI` to interact with `MemoryProxy` to benefit from memory injection.

### DeepSeek Harness (dsh)

`DeepSeek Harness (dsh)` is another officially supported integration. Its Web UI sessions can directly connect to `MemoryProxy` to receive team memory, skills, and knowledge injection [CHANGELOG.md:76-78](), [CHANGELOG.md:170-173](). It also supports `aux` request short-circuiting (e.g., for compaction and title generation) and CLI headless bypass [CHANGELOG.md:173-174]().

### Hermes

The `Hermes` gateway and Python plugin are designed for broader integration. While `Hermes` itself is a gateway, agents using the `Hermes` plugin can leverage `MemoryProxy` for memory services. The `CHANGELOG.md` mentions "more client access is smoother" [CHANGELOG.md:36-37](), which applies to `Hermes` as well.

### OpenClaw

The `OpenClaw` plugin integration is handled by the `install-openclaw-plugin.sh` script [MemoryCore/scripts/install-openclaw-plugin.sh:1-5](). This script installs the `OpenClaw` adapter layer memory plugin, which is a `Memory Gateway v3` client [MemoryCore/scripts/install-openclaw-plugin.sh:5]().

The installation process involves:
1.  Parsing `MEMORY_INSTALL_MODE` (local or server) and validating/completing `endpoint`, `API Key`, `instance`, and `isolation` parameters [MemoryCore/scripts/install-openclaw-plugin.sh:18-19]().
2.  Building the `openclaw-plugin` by running `npm install` (to pull the SDK) and `npm run build` [MemoryCore/scripts/install-openclaw-plugin.sh:19]().
3.  Calling `openclaw plugins install -l <PLUGIN_DIR>` [MemoryCore/scripts/install-openclaw-plugin.sh:20]().
4.  Writing configuration to `~/.openclaw/openclaw.json`, including `slots.memory`, `entries`, `server/isolation` settings, and `hooks` gating [MemoryCore/scripts/install-openclaw-plugin.sh:21]().

The plugin directory is `MemoryCore/openclaw-plugin/` [MemoryCore/scripts/install-openclaw-plugin.sh:9](), and its ID is `memory-tencentdb-client` [MemoryCore/scripts/install-openclaw-plugin.sh:10](). It uses the `@tencentdb-agent-memory/memory-sdk-ts-v2` SDK [MemoryCore/scripts/install-openclaw-plugin.sh:11-13]() and interacts with `v3 MemoryClient` endpoints [MemoryCore/scripts/install-openclaw-plugin.sh:14]().

#### OpenClaw Plugin Installation Flow

```mermaid
graph TD
    A[Start install-openclaw-plugin.sh] --> B{Resolve MEMORY_INSTALL_MODE};
    B -- "mode=local" --> C[Apply Local Defaults];
    B -- "mode=server" --> D[Validate Server Configuration];
    C --> E[Export TDAI_MEMORY_* Vars];
    D --> E;
    E --> F[Change Dir to MemoryCore/openclaw-plugin];
    F --> G[npm install];
    G --> H[npm run build];
    H --> I[openclaw plugins install -l <PLUGIN_DIR>];
    I --> J[Write ~/.openclaw/openclaw.json];
    J --> K[End Installation];

    subgraph "Environment Setup"
        B
        C
        D
        E
    end

    subgraph "Plugin Build & Install"
        F
        G
        H
        I
        J
    end
```
**Diagram 1: OpenClaw Plugin Installation Flow**

Sources:
- [MemoryCore/scripts/install-openclaw-plugin.sh:1-5]()
- [MemoryCore/scripts/install-openclaw-plugin.sh:9-22]()
- [MemoryCore/scripts/install-openclaw-plugin.sh:41-176]()

### OpenCode

`OpenCode` client access is a newly added integration [CHANGELOG.md:72](). It routes through `MemoryProxy` using a specific configuration bundle (`opencode.json + validate.js`) located in `adapters/opencode`.

### WorkBuddy

`WorkBuddy` is another client that has been integrated, offering out-of-the-box support [CHANGELOG.md:78](), [CHANGELOG.md:170](). Its setup involves configuring it to use `MemoryProxy` as its LLM endpoint.

Sources:
- [CHANGELOG.md:36-37]()
- [CHANGELOG.md:72]()
- [CHANGELOG.md:75]()
- [CHANGELOG.md:76-78]()
- [CHANGELOG.md:169]()
- [CHANGELOG.md:170]()
- [CHANGELOG.md:170-173]()
- [CHANGELOG.md:173-174]()

## Adapter Agent Development Guide

The `MemoryProxy` service is designed to be extensible, allowing new agents to be integrated. This involves creating an adapter that translates the agent's LLM request format into a format `MemoryProxy` understands, and vice-versa for responses. The `CHANGELOG.md` mentions "per-agent protocol adapters (claude-code, codebuddy, opencode, codex, default)" [CHANGELOG.md:235-236](), indicating that each agent might have a specific adapter.

The core idea is to intercept the agent's LLM calls, enrich them with memory, skills, and knowledge, and then forward them to the actual LLM. This process is managed by the `InjectionPipeline` within `MemoryProxy`.

```mermaid
graph TD
    A[Agent LLM Request] --> B{Agent Adapter};
    B --> C[MemoryProxy InjectionPipeline];
    C --> D[Context Enrichment (Memory, Skill, Knowledge)];
    D --> E[Upstream LLM];
    E --> F[LLM Response];
    F --> C;
    C --> B;
    B --> G[Agent LLM Response];

    subgraph "MemoryProxy"
        C
        D
    end
```
**Diagram 2: Agent Adapter Integration Flow**

Sources:
- [CHANGELOG.md:235-236]()

## `setup-proxy.sh` and the Setup-Proxy Skill

The `setup-proxy.sh` script is a utility designed to simplify the configuration of agents to use `MemoryProxy`. It likely automates the process of setting environment variables or modifying configuration files for various agents.

The `CHANGELOG.md` highlights a "new access wizard skill: follow the guide step by step to configure, or automatically complete Proxy access with one command" [CHANGELOG.md:107-108](). This suggests that there's a skill available that can guide users through or even automate the `setup-proxy.sh` process, making onboarding easier. This skill would likely interact with the `setup-proxy.sh` script or its underlying logic.

Sources:
- [CHANGELOG.md:107-108]()

## `asset-import.ts`

The `asset-import.ts` utility is used for importing assets into the system. While the specific details of its implementation are not provided in the given snippets, the `CHANGELOG.md` mentions "support one-click import of assets from existing Agents in IDEs, quickly getting started" [CHANGELOG.md:93-94](). This implies `asset-import.ts` plays a crucial role in migrating or onboarding existing agent configurations, memories, or skills into the TencentDB Agent Memory system. It likely handles parsing external asset formats and converting them into the internal data structures used by `MemoryCore` and `MemoryKnowledge`.

Sources:
- [CHANGELOG.md:93-94]()

---

# Page: Observability and API Tracing

# Observability and API Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MemoryCore/index.ts](MemoryCore/index.ts)

</details>



TencentDB Agent Memory implements a comprehensive observability infrastructure designed to provide visibility into the multi-layered memory pipeline and the complex metadata operations across the distributed system. This infrastructure is shared across the MemoryCore services to ensure consistent metric tracking, request correlation, and audit logging.

The system is divided into two primary subsystems:
1.  **OpenTelemetry & Metrics**: Focuses on performance monitoring, latency tracking across the L1/L2/L3 pipeline layers, and exporting structured metrics to backends like ClickHouse or Kafka.
2.  **API Trace Subsystem**: Focuses on request-level tracing for metadata operations, providing detailed logs of HTTP, Service, and Store layer interactions with sensitive data sanitization.

### Observability Architecture Overview

The following diagram illustrates how observability components wrap the core service logic to capture execution data.

**Observability Integration Flow**
```mermaid
graph TD
    subgraph "Request_Entry"
        [HTTP_Request] --> [runWithApiRequestContext]
        [runWithApiRequestContext] --> ["apiRequestStorage (AsyncLocalStorage)"]
    end

    subgraph "Logic_Layers"
        ["wrapApiServiceForTrace (Proxy)"] --> ["MetadataService"]
        ["wrapApiStoreForTrace (Proxy)"] --> ["IMetadataStore"]
        ["MetadataService"] --> ["IMetadataStore"]
        ["IMetadataStore"] --> [Database_Remote]
    end

    subgraph "Observability_Output"
        ["MetadataService"] -- "Spans/Metrics" --> [OTel_SDK]
        ["IMetadataStore"] -- "Spans/Metrics" --> [OTel_SDK]
        ["wrapApiServiceForTrace"] -- "JSON Logs" --> [logApiTrace]
        [logApiTrace] --> [writeApiTraceStdout]
        [OTel_SDK] --> [ClickHouse_Langfuse]
        [writeApiTraceStdout] --> ["Stdout (tdai-metadata-api)"]
    end

    ["apiRequestStorage (AsyncLocalStorage)"] -- "requestId/userId" --> [logApiTrace]
    ["apiRequestStorage (AsyncLocalStorage)"] -- "Correlation ID" --> [OTel_SDK]
```
**Sources:** [MemoryCore/src/api-trace/api-request-context.ts:6-23](), [MemoryCore/src/api-trace/api-trace-logger.ts:20-50](), [MemoryCore/src/api-trace/api-trace-stdout.ts:28-40](), [MemoryCore/src/api-trace/api-traced-proxy.ts:122-152]()

---

## OpenTelemetry and Metrics
The system utilizes the OpenTelemetry (OTel) SDK to instrument the memory pipeline. This allows for precise measurement of latency and success rates at every stage of the memory lifecycle: from L0 capture to L3 persona synthesis.

Key features include:
*   **Per-Layer Tracking**: Dedicated metrics for L1 extraction, L2 scene organization, and L3 persona generation.
*   **TracedTaskExecutor**: A wrapper for asynchronous tasks that ensures spans are correctly propagated and timed.
*   **Multi-Backend Support**: Support for OTLP exporters, ClickHouse for long-term metric storage, and Langfuse for LLM-specific span processing.

For technical details on SDK initialization and metric exporters, see **[OpenTelemetry and Metrics](#11.1)**.

---

## API Trace Subsystem
The API Trace subsystem provides a structured logging mechanism specifically for the Metadata and Service layers. It is designed to produce single-line JSON logs (interface: `tdai-metadata-api`) that can be easily ingested by log aggregation systems.

### Request Correlation and Context
The `ApiRequestContext` uses `AsyncLocalStorage` via the `apiRequestStorage` constant to maintain a consistent `requestId` across asynchronous calls [MemoryCore/src/api-trace/api-request-context.ts:4-15](). This ensures that every log entry, from the initial HTTP entry to the final database query, can be correlated back to the original user request. The context also tracks the `module`, `route`, and whether the request is `internal` [MemoryCore/src/api-trace/api-request-context.ts:6-13]().

### Traced Proxies
Instead of manual logging in every function, the system uses the `Proxy` pattern to wrap services. Functions like `wrapApiServiceForTrace` and `wrapApiStoreForTrace` automatically log `.enter`, `.exit`, and `.error` events [MemoryCore/src/api-trace/api-traced-proxy.ts:122-152](). These proxies capture execution duration and argument summaries via `summarizeArgs` [MemoryCore/src/api-trace/api-traced-proxy.ts:26-38](). The `logApiTrace` function handles the actual emission, inferring the layer (e.g., `http`, `service`, `store`, `db`, `remote`) based on the event prefix [MemoryCore/src/api-trace/api-trace-logger.ts:8-18]().

### Sanitization and Policy
To protect user privacy, the system redacts sensitive fields (e.g., `api_key`, `user_key`, `token`) using `sanitizeApiPayload` before they are written to logs [MemoryCore/src/api-trace/api-sanitize.ts:6-47](). The `ApiTraceRuntimeConfig` determines the verbosity of the traces—such as whether to include full HTTP bodies or service layer details—based on the `MetadataBackend` in use (e.g., `sqlite` vs `mongodb`) [MemoryCore/src/api-trace/api-log-config.ts:22-30](). This policy is resolved during initialization via `initApiTraceConfig` [MemoryCore/src/api-trace/api-log-config.ts:33-38]().

For details on the logging format and sanitization rules, see **[API Trace Logger](#11.2)**.

**Sources:** [MemoryCore/src/api-trace/api-log-config.ts:15-30](), [MemoryCore/src/api-trace/api-request-context.ts:15-23](), [MemoryCore/src/api-trace/api-trace-logger.ts:11-46](), [MemoryCore/src/api-trace/api-sanitize.ts:6-20](), [MemoryCore/src/api-trace/api-traced-proxy.ts:52-120]()

---

## Code Entity Map

| Component | Code Entity | Responsibility |
| :--- | :--- | :--- |
| **Context Storage** | `apiRequestStorage` | Stores `requestId`, `userId`, and `module` in `AsyncLocalStorage`. [MemoryCore/src/api-trace/api-request-context.ts:15]() |
| **Context Wrapper** | `runWithApiRequestContext` | Runs a function within a specific API request context. [MemoryCore/src/api-trace/api-request-context.ts:17]() |
| **Config Manager** | `initApiTraceConfig` | Initializes trace policy based on the metadata backend. [MemoryCore/src/api-trace/api-log-config.ts:33]() |
| **Logger** | `logApiTrace` | Formats and sends trace events to the output stream. [MemoryCore/src/api-trace/api-trace-logger.ts:20]() |
| **Layer Inference** | `inferLayer` | Maps event strings to layers like `remote`, `http`, or `db`. [MemoryCore/src/api-trace/api-trace-logger.ts:11]() |
| **Output Builder** | `buildStdoutPayload` | Constructs the final JSON object for stdout emission. [MemoryCore/src/api-trace/api-trace-stdout.ts:13]() |
| **Proxy Wrapper** | `wrapApiServiceForTrace` | Wraps `MetadataService` with a Proxy for automatic tracing. [MemoryCore/src/api-trace/api-traced-proxy.ts:122]() |
| **Sanitization** | `sanitizeApiPayload` | Redacts sensitive keys defined in `API_TRACE_SENSITIVE_KEYS`. [MemoryCore/src/api-trace/api-sanitize.ts:27]() |

**Sources:** [MemoryCore/src/api-trace/api-request-context.ts:15-17](), [MemoryCore/src/api-trace/api-log-config.ts:33](), [MemoryCore/src/api-trace/api-trace-logger.ts:11-20](), [MemoryCore/src/api-trace/api-trace-stdout.ts:13](), [MemoryCore/src/api-trace/api-traced-proxy.ts:122](), [MemoryCore/src/api-trace/api-sanitize.ts:6-27]()

---

# Page: OpenTelemetry and Metrics

# OpenTelemetry and Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MemoryCore/index.ts](MemoryCore/index.ts)

</details>



This page documents the observability infrastructure of the TencentDB Agent Memory system. It covers the initialization of the OpenTelemetry (OTel) SDK, metric collection strategies for various pipeline layers (L1/L2/L3), and the integration with external backends like Langfuse, ClickHouse, and Kafka.

## Observability Architecture

The system utilizes a unified observability framework to track latency, throughput, and execution traces across the memory lifecycle. The configuration is managed via the `ObservabilityConfig` object, which determines the exporters and sampling strategies used.

### Core Components

*   **OTel SDK Initializer**: Manages the lifecycle of the OpenTelemetry NodeSDK, including trace and metric exporters.
*   **Metric Exporters**: Custom implementations for pushing metrics to ClickHouse (via HTTP) or Kafka.
*   **Span Processors**: Specialized processors like the `LangfuseSpanProcessor` for LLM-specific tracing.
*   **TracedTaskExecutor**: A utility for wrapping asynchronous tasks with OTel spans to ensure context propagation.

### Data Flow Diagram

The following diagram illustrates how metrics and traces flow from the application layers to the storage backends.

"Observability Data Flow"
```mermaid
graph TD
    subgraph "Application Layers"
        L1["L1: Extraction"]
        L2["L2: Scene Management"]
        L3["L3: Persona Synthesis"]
        Recall["Recall Hook"]
        Runner["LLM Runner"]
    end

    subgraph "Observability Core"
        SDK["otel-sdk-init.ts"]
        TTE["TracedTaskExecutor"]
        Metrics["Metric Registry"]
    end

    subgraph "Backends"
        Console["Console/Noop"]
        Langfuse["Langfuse (OTLP)"]
        ClickHouse["ClickHouse (Metrics)"]
        Kafka["Kafka (Metrics)"]
    end

    L1 & L2 & L3 & Recall & Runner --> TTE
    TTE --> SDK
    SDK --> Console
    SDK --> Langfuse
    Metrics --> ClickHouse
    Metrics --> Kafka
```
Sources: [MemoryCore/src/otel/otel-sdk-init.ts:1-10](), [MemoryCore/src/otel/traced-task-executor.ts:5-15]()

## SDK Initialization

The OpenTelemetry SDK is initialized through the `initOtelSdk` function. It supports multiple backends based on the provided `ObservabilityConfig`.

### Configuration (ObservabilityConfig)
The configuration defines which exporters are active:
*   `traceBackend`: Options include `noop`, `console`, or `otlp` (used for Langfuse) [MemoryCore/src/otel/otel-sdk-init.ts:18-22]().
*   `metricBackend`: Options include `noop`, `console`, `clickhouse`, or `kafka` [MemoryCore/src/otel/otel-sdk-init.ts:24-29]().

### Implementation Details
The `initOtelSdk` function sets up the `NodeSDK` with:
1.  **Resource Detection**: Identifies the service name and version [MemoryCore/src/otel/otel-sdk-init.ts:98-102]().
2.  **Span Exporters**: Configures `OTLPT raceExporter` if `otlp` is selected, pointing to the Langfuse endpoint [MemoryCore/src/otel/otel-sdk-init.ts:107-120]().
3.  **Metric Exporters**: Initializes periodic exporting for metrics, using either `ClickHouseMetricExporter` or `KafkaMetricExporter` [MemoryCore/src/otel/otel-sdk-init.ts:135-150]().

Sources: [MemoryCore/src/otel/otel-sdk-init.ts:88-155]()

## Metric Tracking and Exporters

The system tracks per-layer latency and success rates using OpenTelemetry Gauges and Histograms.

### Per-Layer Latency Tracking
Specific metrics are registered for each stage of the memory pipeline:
*   **L1/L2/L3 Latency**: Measures the time taken for extraction, scene organization, and persona synthesis.
*   **Recall Latency**: Measures the performance of the hybrid search and context injection.
*   **LLM Runner Latency**: Tracks the raw response time of the underlying LLM.

### ClickHouse Metric Exporter
The `ClickHouseMetricExporter` sends aggregated metrics to a ClickHouse cluster. It batches metrics into a JSON format compatible with ClickHouse's `JSONEachRow` input.
*   **Endpoint**: Configured via `clickhouse.url` [MemoryCore/src/otel/otel-sdk-init.ts:26]().
*   **Data Schema**: Includes `timestamp`, `metric_name`, `value`, and labels such as `service_id` and `team_id`.

### Kafka Metric Producer
For high-throughput environments, the `KafkaMetricExporter` serializes metrics into Protobuf or JSON and produces them to a configured Kafka topic.

Sources: [MemoryCore/src/otel/otel-sdk-init.ts:24-60]()

## TracedTaskExecutor

To ensure that asynchronous operations (like background L2 scene extraction) maintain their trace context, the system uses the `TracedTaskExecutor`.

### Key Functions
*   **`runInSpan<T>(name, fn, options)`**: Executes a function within a new span. It automatically handles span lifecycle (start/end) and records errors if the function throws [MemoryCore/src/otel/traced-task-executor.ts:20-45]().
*   **Context Propagation**: Uses the OTel `context` API to ensure that child spans created within the task are correctly linked to the parent span [MemoryCore/src/otel/traced-task-executor.ts:30-35]().

"Code Entity Mapping: Tracing"
```mermaid
classDiagram
    class TracedTaskExecutor {
        +runInSpan(name, fn, options)
        +wrap(name, fn)
    }
    class NodeSDK {
        +traceExporter
        +metricReader
        +start()
    }
    class ClickHouseMetricExporter {
        +export(metrics)
        +sendToClickHouse(data)
    }

    TracedTaskExecutor --> NodeSDK : Uses Tracer
    NodeSDK --> ClickHouseMetricExporter : Dispatches Metrics
```
Sources: [MemoryCore/src/otel/traced-task-executor.ts:5-50](), [MemoryCore/src/otel/otel-sdk-init.ts:88-100]()

## API Trace Subsystem

Separate from the heavy OTel spans, the `api-trace` module provides lightweight, structured logging for HTTP requests and internal service calls. This is primarily used for audit logs and rapid debugging.

### Trace Context and Correlation
The system uses `AsyncLocalStorage` to maintain request-scoped context across asynchronous calls.
*   **`ApiRequestContext`**: Stores `requestId`, `route`, `module`, and identity information like `userId` [MemoryCore/src/api-trace/api-request-context.ts:6-13]().
*   **`runWithApiRequestContext`**: Wraps function execution to inject the context into the local storage [MemoryCore/src/api-trace/api-request-context.ts:17-19]().
*   **`getApiRequestContext`**: Retrieves the current context from storage for log enrichment [MemoryCore/src/api-trace/api-request-context.ts:21-23]().

### Trace Policy and Profiles
The depth of tracing is determined by the `ApiTraceProfile` [MemoryCore/src/api-trace/api-trace-policy.ts:6-9](). The configuration is initialized at gateway startup via `initApiTraceConfig` [MemoryCore/src/api-trace/api-log-config.ts:33-38](), which maps the metadata storage backend to a specific policy profile:
*   **Full**: Used when the backend is `mongodb`. Records HTTP bodies and service/store layer entry/exit [MemoryCore/src/api-trace/api-trace-policy.ts:29-40]().
*   **Lite**: Used for `sqlite` backends. Records only high-level events and errors to minimize overhead [MemoryCore/src/api-trace/api-trace-policy.ts:31-35]().

### ApiTraceLogger
The `logApiTrace` function emits structured JSON logs to `stdout`.
*   **Layer Detection**: Automatically categorizes events into `http`, `service`, `store`, `db`, or `remote` based on the event prefix [MemoryCore/src/api-trace/api-trace-logger.ts:11-18]().
*   **Correlation**: Injects `request_id` from the `ApiRequestContext` to allow log aggregation across service boundaries [MemoryCore/src/api-trace/api-trace-logger.ts:30-40]().

### Components Table

| Component | File Path | Role |
| :--- | :--- | :--- |
| `initApiTraceConfig` | [MemoryCore/src/api-trace/api-log-config.ts:33-38]() | Initializes policy based on metadata backend. |
| `getApiTraceConfig` | [MemoryCore/src/api-trace/api-log-config.ts:40-45]() | Returns the current runtime trace configuration. |
| `ApiRequestContext` | [MemoryCore/src/api-trace/api-request-context.ts:6-13]() | Defines the shape of the request context for correlation. |
| `logApiTrace` | [MemoryCore/src/api-trace/api-trace-logger.ts:20-50]() | The primary entry point for recording trace events. |
| `resolvePolicy` | [MemoryCore/src/api-trace/api-trace-policy.ts:28-41]() | Defines what data (SQL, JSON, Body) is captured per profile. |

"API Trace Implementation Map"
```mermaid
graph LR
    subgraph "Configuration"
        A["initApiTraceConfig"] --> B["buildConfig"]
        B --> C["resolvePolicy"]
    end
    
    subgraph "Context Management"
        H["runWithApiRequestContext"] --> I["apiRequestStorage (AsyncLocalStorage)"]
        I --> J["getApiRequestContext"]
    end
    
    subgraph "Runtime Logging"
        D["logApiTrace"] --> J
        D --> F["isApiTraceActive"]
        D --> G["writeApiTraceStdout"]
    end
    
    C -- "Sets Profile" --> D
```

Sources: [MemoryCore/src/api-trace/api-log-config.ts:1-50](), [MemoryCore/src/api-trace/api-request-context.ts:1-23](), [MemoryCore/src/api-trace/api-trace-logger.ts:1-50](), [MemoryCore/src/api-trace/api-trace-policy.ts:1-41]()

---

# Page: API Trace Logger

# API Trace Logger

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MemoryCore/index.ts](MemoryCore/index.ts)

</details>



The API Trace Logger is a specialized observability subsystem within MemoryCore designed to provide structured, sanitized, and correlated logs for API operations, particularly those involving metadata services and storage backends. It ensures that complex request flows can be traced across different layers (HTTP, Service, Store, DB, and Remote) while strictly redacting sensitive information like API keys and passwords.

## Core Components and Data Flow

The system operates by wrapping functional components in proxies that capture execution metadata (timing, arguments, results) and emitting them to a structured output stream (stdout).

### Request Correlation and Context
The system uses `AsyncLocalStorage` to maintain an `ApiRequestContext` throughout the lifecycle of an asynchronous request [MemoryCore/src/api-trace/api-request-context.ts:4-15](). This context allows the logger to attach a consistent `requestId`, `userId`, `module`, and `route` to every log line generated during a specific operation [MemoryCore/src/api-trace/api-request-context.ts:6-13]().

### Proxy Wrapping Mechanism
Tracing is non-intrusively injected using JavaScript `Proxy` objects. The `ApiTracedProxy` module provides wrappers for `MetadataService` and `IMetadataStore` [MemoryCore/src/api-trace/api-traced-proxy.ts:4-9](). These proxies intercept method calls, measure execution time, and log entry (`.enter`), exit (`.exit`), and error (`.error`) events [MemoryCore/src/api-trace/api-traced-proxy.ts:52-120]().

**Entity Mapping: Code to Logic**

| Logic Component | Code Entity | File Reference |
| :--- | :--- | :--- |
| Context Storage | `apiRequestStorage` | [MemoryCore/src/api-trace/api-request-context.ts:15]() |
| Service Wrapper | `wrapApiServiceForTrace` | [MemoryCore/src/api-trace/api-traced-proxy.ts:122]() |
| Store Wrapper | `wrapApiStoreForTrace` | [MemoryCore/src/api-trace/api-traced-proxy.ts:138]() |
| Sensitive Keys | `API_TRACE_SENSITIVE_KEYS` | [MemoryCore/src/api-trace/api-sanitize.ts:6-20]() |
| Output Formatter | `buildStdoutPayload` | [MemoryCore/src/api-trace/api-trace-stdout.ts:12-26]() |
| Trace Logger | `logApiTrace` | [MemoryCore/src/api-trace/api-trace-logger.ts:20]() |

**Sources:** [MemoryCore/src/api-trace/api-request-context.ts:4-23](), [MemoryCore/src/api-trace/api-traced-proxy.ts:1-152](), [MemoryCore/src/api-trace/api-sanitize.ts:1-20](), [MemoryCore/src/api-trace/api-trace-logger.ts:20-50]()

---

## Data Sanitization and Redaction

To prevent leaking credentials into log files, the `ApiSanitize` module implements recursive scrubbing of payloads.

*   **Sensitive Key Redaction**: Any object key matching the `API_TRACE_SENSITIVE_KEYS` set (e.g., `api_key`, `token`, `password`, `user_key`, `authorization`, `bearer`) is automatically masked using `maskKeyValue` or replaced with `[redacted]` [MemoryCore/src/api-trace/api-sanitize.ts:6-20, 38-45]().
*   **Truncation**: Large strings and JSON payloads are truncated to a configurable maximum length to prevent log bloat, appending a `[truncated X chars]` suffix [MemoryCore/src/api-trace/api-sanitize.ts:22-25, 49-57]().
*   **SQL Parameter Redaction**: The `redactSqlParams` function specifically targets SQL parameter arrays, redacting strings that look like Bearer tokens or secret keys (e.g., prefixes like `uk_` or `sk-mem-`) [MemoryCore/src/api-trace/api-sanitize.ts:59-67]().

**Sources:** [MemoryCore/src/api-trace/api-sanitize.ts:1-67]()

---

## Implementation Detail: Proxy Execution Flow

The following diagram illustrates how the `wrapAsyncMethod` function intercepts a call to the `MetadataService` or `IMetadataStore`.

### API Trace Interception Sequence
```mermaid
sequenceDiagram
    participant Client as "API Client"
    participant Proxy as "ApiTracedProxy"
    participant Context as "ApiRequestContext"
    participant Target as "MetadataService/Store"
    participant Logger as "ApiTraceLogger"
    participant Stdout as "ApiTraceStdout"

    Client->>Proxy: call method(args)
    Proxy->>Context: getApiRequestContext()
    
    alt isApiTraceActive() AND Context Exists
        Proxy->>Logger: logApiTrace("info", "api.service.enter")
        Logger->>Stdout: writeApiTraceStdout(JSON)
        Proxy->>Target: invoke original fn(...args)
        Target-->>Proxy: return result (Promise)
        
        alt Success
            Proxy->>Logger: logApiTrace("info", "api.service.exit", {duration_ms, success: true})
            Logger->>Stdout: writeApiTraceStdout(JSON)
            Proxy-->>Client: return result
        else Error
            Proxy->>Logger: logApiTrace("error", "api.service.error", {duration_ms, success: false, error_message})
            Logger->>Stdout: writeApiTraceStdout(JSON)
            Proxy-->>Client: throw error
        end
    else Trace Inactive
        Proxy->>Target: invoke original fn(...args)
        Target-->>Client: return result
    end
```
**Sources:** [MemoryCore/src/api-trace/api-traced-proxy.ts:52-120](), [MemoryCore/src/api-trace/api-request-context.ts:21-23](), [MemoryCore/src/api-trace/api-trace-logger.ts:20-50]()

---

## Structured Output (Stdout)

The logger outputs single-line JSON strings to `stdout` with the interface identifier `tdai-metadata-api` [MemoryCore/src/api-trace/api-trace-stdout.ts:4, 28-35](). This format is optimized for log collectors like ELK or CLS.

### Log Payload Structure
Every log entry generated by `buildStdoutPayload` includes a standard set of fields:
*   `interface`: Always `tdai-metadata-api` [MemoryCore/src/api-trace/api-trace-stdout.ts:19]().
*   `time`: ISO 8601 timestamp [MemoryCore/src/api-trace/api-trace-stdout.ts:20]().
*   `level`: Log level (INFO/WARN/ERROR) [MemoryCore/src/api-trace/api-trace-stdout.ts:21]().
*   `msg`: The event name (e.g., `api.service.enter`) [MemoryCore/src/api-trace/api-trace-stdout.ts:22]().
*   `profile`: The active trace profile ("full" or "lite") [MemoryCore/src/api-trace/api-trace-stdout.ts:23]().
*   `request_id`: The correlation ID from the context [MemoryCore/src/api-trace/api-trace-logger.ts:38]().
*   `layer`: The architectural layer inferred from the event name (`http`, `service`, `store`, `db`, `remote`) [MemoryCore/src/api-trace/api-trace-logger.ts:11-18, 37]().

### Trace Policy Control
The `ApiTracePolicy` determines which layers are recorded and the detail level based on the `MetadataBackend` [MemoryCore/src/api-trace/api-trace-policy.ts:8-22]().
*   **Lite Profile**: Default for `sqlite`. Minimizes overhead by limiting successful path logging [MemoryCore/src/api-trace/api-trace-policy.ts:24-31]().
*   **Full Profile**: Triggered for `mongodb`. Enables `httpBodyOnSuccess`, `serviceLayerOnSuccess`, and `storeLayerOnSuccess` [MemoryCore/src/api-trace/api-trace-policy.ts:28-40]().
*   **Limits**: Enforces `maxFieldChars` (1024), `maxJsonChars` (8192), and `maxSqlChars` (2048) [MemoryCore/src/api-trace/api-trace-policy.ts:33-35]().

**Sources:** [MemoryCore/src/api-trace/api-trace-stdout.ts:1-45](), [MemoryCore/src/api-trace/api-trace-logger.ts:11-46](), [MemoryCore/src/api-trace/api-trace-policy.ts:8-41]()

---

## Subsystem Interaction Diagram

This diagram shows how the trace components relate to the broader Metadata domain and external output.

### API Trace Architecture
```mermaid
graph TD
    subgraph "Trace Infrastructure"
        ApiRequestContext["ApiRequestContext"] --> |"Provides Context"| ApiTracedProxy["ApiTracedProxy"]
        ApiRequestContext --> |"Provides Context"| ApiTraceLogger["ApiTraceLogger"]
        ApiSanitize["ApiSanitize"] --> |"Redacts Data"| ApiTracedProxy
        ApiTracePolicy["ApiTracePolicy"] --> |"Defines Rules"| ApiLogConfig["ApiLogConfig"]
        ApiLogConfig --> |"Active Check"| ApiTracedProxy
        ApiTracedProxy --> |"Emits Events"| ApiTraceLogger
        ApiTraceLogger --> |"Formats JSON"| ApiTraceStdout["ApiTraceStdout"]
    end

    subgraph "Metadata Domain"
        MetadataService["MetadataService"]
        IMetadataStore["IMetadataStore"]
    end

    ApiTracedProxy -.-> |"Wraps via Proxy"| MetadataService
    ApiTracedProxy -.-> |"Wraps via Proxy"| IMetadataStore
    ApiTraceStdout --> |"process.stdout.write"| StandardOutput["Standard Output"]
```
**Sources:** [MemoryCore/src/api-trace/index.ts:1-35](), [MemoryCore/src/api-trace/api-traced-proxy.ts:122-152](), [MemoryCore/src/api-trace/api-trace-stdout.ts:8-10](), [MemoryCore/src/api-trace/api-trace-policy.ts:28-41]()

---

# Page: SDKs

# SDKs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)

</details>



The TencentDB Agent Memory project provides official client SDKs to facilitate programmatic integration with its multi-service architecture. These SDKs allow developers to manage chat memories, reusable skills, and metadata (Teams, Agents, Users) directly from their applications.

The SDKs are designed to interact with the **MemoryCore** (for memory and skill operations) and the **Metadata Service** (for identity and access control) [CHANGELOG.md:7-8](). They support the **V3 Isolation Model**, which requires strict identification parameters (`teamId`, `agentId`, and `userId`) to ensure data privacy and correct asset loadout application [CHANGELOG.md:216-219]().

### SDK Interaction Overview

The following diagram illustrates how the SDKs bridge the gap between application code and the underlying service entities.

**Diagram: SDK to Service Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Application)"
        "AppCode"["Application Logic"]
        "UserSession"["User Session Context"]
    end

    subgraph "Code Entity Space (SDK Classes)"
        "AppCode" --> "MemClient"["MemoryClient"]
        "AppCode" --> "SkillClient"["SkillClient"]
        "AppCode" --> "MetaClient"["MetadataClient"]
    end

    subgraph "System Entity Space (Backend)"
        "MemClient" -- "v3/recall" --> "MemCore"["MemoryCore Service"]
        "SkillClient" -- "v3/skill" --> "MemCore"
        "MetaClient" -- "v3/meta" --> "MetaService"["Metadata Service"]
        
        "MemCore" --> "ChatMemory"["Chat Memory (L0-L3)"]
        "MemCore" --> "SOP"["Skill / SOP"]
        "MetaService" --> "Auth"["Team/Agent/User ACL"]
    end

    style "MemClient" stroke-dasharray: 5 5
    style "SkillClient" stroke-dasharray: 5 5
    style "MetaClient" stroke-dasharray: 5 5
```
**Sources:** [CHANGELOG.md:216-219](), [CHANGELOG.md:259-265]()

---

## Supported Platforms

The SDKs are currently available for two primary ecosystems:

| Platform | Package Name | Primary Use Case |
| :--- | :--- | :--- |
| **TypeScript** | `@tencentdb-agent-memory/memory-sdk-ts-v2` | Node.js backends, Web applications, and VS Code extensions. [CHANGELOG.md:259]() |
| **Python** | `tencentdb-agent-memory-sdk-python` | Data science pipelines, AI Agent frameworks (LangChain), and automation scripts. |

### Core Client Responsibilities

Across both platforms, the SDKs expose three specialized clients:

1.  **MemoryClient**: Handles the L0-L3 memory lifecycle, including raw conversation capture, extraction, and structured memory recall [CHANGELOG.md:201-204](), [CHANGELOG.md:261]().
2.  **SkillClient**: Manages Standard Operating Procedures (SOPs), including creation, versioning, and resource file attachments [CHANGELOG.md:205-207](), [CHANGELOG.md:261]().
3.  **MetadataClient**: Manages the organizational hierarchy, including Team creation, Agent configuration, and User permission verification [CHANGELOG.md:216-219](), [CHANGELOG.md:261]().

---

## SDK Integration Workflow

The SDKs act as a structured wrapper around the REST APIs, handling authentication via `apiKey` (or `x-tdai-user-key`) and ensuring that requests are properly scoped to the correct environment.

**Diagram: Request Flow through SDK**
```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant SDK as "SDK Client (TS/Py)"
    participant Core as "MemoryCore / Metadata"

    App->>SDK: new MemoryClient(config)
    Note over SDK: config includes:<br/>endpoint, apiKey,<br/>teamId, agentId, userId
    
    App->>SDK: recall(query)
    SDK->>SDK: Sign Request (API Key)
    SDK->>Core: POST /v3/recall
    Core-->>SDK: Memory Results
    SDK-->>App: Typed Memory Objects
```
**Sources:** [CHANGELOG.md:234-235](), [CHANGELOG.md:261-265]()

---

## Child Pages

For detailed installation instructions, API references, and code examples for specific languages, please refer to the following pages:

### [TypeScript SDK](#12.1)
Covers the `@tencentdb-agent-memory/memory-sdk-ts-v2` package. Includes details on the `MemoryClient`, `SkillClient`, and `MetadataClient` classes, V3 isolation parameters, and integration with Tencent Cloud Object Storage (COS) for skill assets.
For details, see [TypeScript SDK](#12.1).

### [Python SDK](#12.2)
Covers the `tencentdb-agent-memory-sdk-python` package. Includes details on the `tencentdb_agent_memory.v3` namespace, the HTTP transport layer, and the V2 compatibility layer for legacy migrations.
For details, see [Python SDK](#12.2).

---

# Page: TypeScript SDK

# TypeScript SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [MemoryCore/kubb.config.ts](MemoryCore/kubb.config.ts)

</details>



The TypeScript SDK (`@tencentdb-agent-memory/memory-sdk-ts-v2`) provides a high-level, type-safe interface for interacting with the TencentDB Agent Memory ecosystem. It abstracts the underlying REST APIs of **MemoryCore**, **MemoryKnowledge**, and the **Metadata** services into specialized client classes. 

The SDK is designed with a strict isolation model, ensuring that every operation is explicitly scoped to a specific Team, Agent, and User context, which is mandatory for V3 protocol compliance [CHANGELOG.md:216-218]().

### SDK Architecture and Client Entities

The SDK is structured into three primary clients, each responsible for a specific domain of the memory pyramid and management plane. These clients are generated and validated against the unified API contract [MemoryCore/kubb.config.ts:9-12]().

| Client Class | Domain | Primary Responsibilities |
| :--- | :--- | :--- |
| `MemoryClient` | Chat Memory | L0-L3 memory read/write, search, and session capture [CHANGELOG.md:203-205](). |
| `SkillClient` | SOPs (Skills) | Lifecycle management (CRUD) of Standard Operating Procedures and versions [CHANGELOG.md:203-205](). |
| `MetadataClient` | Management | Team, Agent, User, and Task entity management and ACL verification [CHANGELOG.md:203-205](). |

#### SDK Client Relationship Diagram
This diagram illustrates how the SDK classes map to the backend service components and their corresponding data entities.

```mermaid
graph TD
    subgraph "TypeScript SDK Space [@tencentdb-agent-memory/memory-sdk-ts-v2]"
        A["MemoryClient"]
        B["SkillClient"]
        C["MetadataClient"]
        D["V3 Base Client"]
    end

    subgraph "Code Entity Space (Backend)"
        A -->|"HTTP /v3/recall"| MC_R["MemoryCore (Recall)"]
        A -->|"HTTP /v3/capture"| MC_C["MemoryCore (Capture)"]
        B -->|"HTTP /v3/skills"| SC["SkillCore"]
        C -->|"HTTP /v3/meta"| MS["MetadataService"]
        
        subgraph "Storage Entities"
            MC_R ---|"IMemoryStore"| DB1[("Memory Store (SQLite/TCVDB)")]
            SC ---|"SkillResourceStore"| DB2[("Skill Store")]
            MS ---|"MetadataStore"| DB3[("Metadata Store (SQLite/Mongo)")]
        end
    end

    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
```
**Sources:** [CHANGELOG.md:203-205](), [MemoryCore/kubb.config.ts:9-13]()

---

### Client Initialization and Isolation

The SDK enforces a "Strict Isolation" mode. Unlike earlier versions that allowed global keys, the V3-compatible clients require explicit identifiers for multi-tenancy to ensure data security and organizational scoping [CHANGELOG.md:216-218]().

#### Required Parameters
- `endpoint`: The base URL of the MemoryCore/Gateway service.
- `apiKey`: The authentication token (typically `sk-mem-...`).
- `serviceId`: Identifier for the specific memory instance (e.g., "default").
- `teamId`: The UUID of the team owning the assets.
- `agentId`: The UUID of the agent performing the action.
- `userId`: The UUID of the user interacting with the agent.

#### Usage Example
```typescript
import { MemoryClient, SkillClient, MetadataClient } from "@tencentdb-agent-memory/memory-sdk-ts-v2";

const config = {
  endpoint: "http://localhost:8420",
  apiKey: "sk-mem-your-key",
  serviceId: "default",
  teamId: "team-uuid",
  agentId: "agent-uuid",
  userId: "user-uuid",
};

const memoryClient = new MemoryClient(config);
const skillClient = new SkillClient(config);
```
**Sources:** [CHANGELOG.md:216-218](), [CHANGELOG.md:259-265]()

---

### MemoryClient: Chat Memory Operations

The `MemoryClient` handles the lifecycle of dialogue and its transition through the memory pyramid (L0 to L3) [CHANGELOG.md:203-205]().

#### Key Functions
- **`capture()`**: Intercepts and records raw conversation turns (L0). This is typically called at the end of an agent's turn to feed the extraction pipeline.
- **`recall()`**: Performs multi-strategy search (Hybrid RRF) to retrieve L1 facts, L2 scenes, or L3 persona data to inject into the next prompt.
- **`searchMemories()`**: Provides granular search over L1 atomic records with metadata filters.
- **`searchConversations()`**: Allows searching through raw L0 JSONL shards using FTS5 (Full-Text Search).
- **`clearMemories()`**: Supports batch deletion of conversation memories [CHANGELOG.md:144]().

#### Data Flow: Capture to Recall
This diagram shows the path of data from the SDK `capture` call to its eventual `recall` as structured context.

```mermaid
sequenceDiagram
    participant SDK as MemoryClient
    participant MC as MemoryCore
    participant P as MemoryPipelineManager
    participant DB as IMemoryStore

    SDK->>MC: capture(turnData)
    MC->>DB: Save to L0 (JSONL)
    Note over MC,P: Async Pipeline Triggers
    P->>MC: L1 Extraction (LLM)
    MC->>DB: Store L1 Atomic Records
    
    Note over SDK,DB: Later Request...
    SDK->>MC: recall(query)
    MC->>DB: Hybrid Search (BM25 + Vector)
    DB-->>SDK: Context-Augmented Prompt
```
**Sources:** [CHANGELOG.md:203-205](), [CHANGELOG.md:144](), [MemoryCore/kubb.config.ts:9-13]()

---

### SkillClient: SOP Management

The `SkillClient` manages "Skills"—reusable Standard Operating Procedures (SOPs) extracted from successful task executions [CHANGELOG.md:205-207]().

#### Key Operations
- **`createSkill()`**: Defines a new skill with triggers, execution steps, and validation rules.
- **`listVersions()`**: Retrieves the append-only history of a specific skill, supporting version rollback and auditing.
- **`writeFiles()`**: Uploads binary or text attachments to the `SkillResourceStore` (e.g., example scripts or configuration templates).
- **`search()`**: Finds skills matching a specific task boundary or user query based on trigger boundaries.
- **`exportSkill()`**: Exports skill data for ecosystem sharing [CHANGELOG.md:163]().

#### Skill Visibility Levels
The SDK respects the three-tier visibility model:
1. `private`: Only visible to the creator.
2. `team`: Visible to all members of the specified `teamId`.
3. `restricted`: Visible only to specific Users/Roles/Agents defined in the ACL [CHANGELOG.md:216-218]() (User / Role / Agent ACL).

**Sources:** [CHANGELOG.md:163](), [CHANGELOG.md:205-207](), [CHANGELOG.md:216-218]()

---

### MetadataClient and V3 Compatibility

The `MetadataClient` provides the administrative backbone for the SDK. It is used to manage the organizational structure that the other clients rely on for isolation.

#### Core Responsibilities
- **Entity Management**: CRUD for `TeamEntity`, `AgentEntity`, and `UserEntity`.
- **Auth Verification**: The `/v3/meta/auth/verify` endpoint is used to exchange a `user_key` for a formal `user_id` and session context [CHANGELOG.md:233-236]().
- **Asset Loadout**: Configuring which assets (Wiki, CodeGraph, Skills) are "loaded" into a specific Agent's context, allowing for specialized agent behaviors [CHANGELOG.md:218-219]().

#### Versioning and Compatibility
- **Top-level Exports**: The package defaults to the V3 "Strict Isolation" classes for new projects [CHANGELOG.md:216-218]().
- **Legacy Path**: Old code can continue to use `.../v2/v3` sub-path exports as backward-compatible aliases [CHANGELOG.md:259-265]() (referring to the example in the changelog).

---

### COS Integration and Error Handling

The SDK is designed to work with both local storage and **Cloud Object Storage (COS)** for large-scale deployments where L0 shards and Skill resources must be shared across multiple nodes [CHANGELOG.md:240-242]().

#### Error Types
The SDK defines specific error classes to handle common failure modes:
- `AuthenticationError`: Invalid `apiKey` or expired session.
- `IsolationError`: Missing `teamId`, `agentId`, or `userId` in a V3 request [CHANGELOG.md:216-218]().
- `RateLimitError`: Triggered when `MemoryProxy` cost guards or TPM/QPM limits are exceeded [CHANGELOG.md:237]().
- `StoreUnavailableError`: Backend storage (SQLite/TCVDB) connectivity issues or timeouts.

**Sources:** [CHANGELOG.md:237](), [CHANGELOG.md:216-218](), [MemoryCore/kubb.config.ts:9-13](), [CHANGELOG.md:240-242]()

---

# Page: Python SDK

# Python SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [MemoryCore/scripts/import-opik-to-memory-skill-py/import_opik.py](MemoryCore/scripts/import-opik-to-memory-skill-py/import_opik.py)

</details>



The `tencentdb-agent-memory-sdk-python` package provides a native Python client for interacting with the TencentDB Agent Memory ecosystem. It allows developers to programmatically manage Chat Memory (L0–L3), Skills (SOPs), and Metadata (Teams/Agents/Tasks) via a structured API that mirrors the service's internal architecture.

## Overview and Namespace

The SDK is organized under the `tencentdb_agent_memory` namespace. Starting from version 2.0.0, the SDK enforces a strict isolation model (v3) where `team_id`, `agent_id`, and `user_id` are required for most operations to ensure multi-tenant security [CHANGELOG.md:216-218]().

| Namespace | Description |
| :--- | :--- |
| `tencentdb_agent_memory.v3` | **Recommended.** Implements the v3 isolation protocol. Includes `MemoryClient`, `MetadataClient`, and `SkillClient` [CHANGELOG.md:262-262](). |
| `tencentdb_agent_memory` | Compatibility layer for v2 applications, mapping to default isolation identifiers [CHANGELOG.md:259-259](). |

### Installation
The package is distributed via PyPI and managed using `pyproject.toml` [CHANGELOG.md:258-258]().

Sources: [CHANGELOG.md:257-265]()

## Core Client Classes

### MemoryClient (v3)
The `MemoryClient` is the primary interface for the Chat Memory subsystem. It handles the retrieval of L1 facts, L2 scenes, and L3 personas, as well as searching raw L0 conversation history [CHANGELOG.md:203-205]().

**Key Responsibilities:**
- **Recall:** Fetching relevant memories for LLM prompt injection.
- **Search:** Executing FTS5 or vector-based searches across L1 and L0 layers.
- **Management:** Deleting or updating specific memory records.

### SkillClient (v3)
The `SkillClient` manages the lifecycle of "Skills" (Standard Operating Procedures) [CHANGELOG.md:205-207]().
- **CRUD Operations:** Create, update, patch, and delete Skills.
- **Versioning:** Accessing historical versions of a specific skill.
- **Resource Management:** Handling file attachments associated with a skill (e.g., reference scripts or templates).

### MetadataClient (v3)
Used for control-plane operations within the memory ecosystem [CHANGELOG.md:213-214]().
- **Identity Management:** Managing `Team`, `Agent`, and `User` entities.
- **Permission Checks:** Validating access tokens (`x-tdai-user-key`) and visibility levels [CHANGELOG.md:234-235]().

Sources: [CHANGELOG.md:203-218](), [CHANGELOG.md:234-235]()

## Data Flow and Transport

The SDK communicates with the `MemoryCore` gateway and `MemoryHub` via an internal HTTP transport layer defined in `_v3_http.py`.

### Architecture Diagram: SDK to Service Mapping

This diagram shows how SDK classes map to the backend services and the underlying data structures they manipulate.

```mermaid
graph TD
    subgraph "Python SDK (Code Entity Space)"
        MC["MemoryClient (v3)"]
        SC["SkillClient (v3)"]
        MDC["MetadataClient (v3)"]
        HTTP["_v3_http.py (Transport)"]
        COS["cos.py (Storage)"]
    end

    subgraph "Backend Services (System Space)"
        CORE["MemoryCore (:8420)"]
        HUB["MemoryHub (:8125)"]
        VDB[("vectors.db (SQLite/FTS5)")]
    end

    MC --> HTTP
    SC --> HTTP
    MDC --> HTTP
    SC --> COS
    
    HTTP -- "REST API" --> CORE
    HTTP -- "REST API" --> HUB
    
    CORE -- "SQL/FTS" --> VDB
    HUB -- "SQL" --> VDB
```
Sources: [CHANGELOG.md:203-218](), [CHANGELOG.md:234-235]()

## V2 Compatibility and Migration

The SDK maintains a compatibility layer to support legacy integrations. Internally, v2 calls are mapped to v3 endpoints using "default" identifiers for the isolation fields.

### Data Migration Tooling
The codebase includes a Python migration script `v2-to-v3-migrate.py` to upgrade local storage from the old flat structure to the new isolated structure. This script is not directly provided in the given file contents but is referenced in the `CHANGELOG.md` [CHANGELOG.md:259-259]().

**Migration Actions (Conceptual based on `CHANGELOG.md`):**
1. **Schema Upgrade:** Adds `team_id`, `task_id`, `user_id`, and `agent_id` columns to `l1_records` and `l0_conversations`.
2. **FTS Rebuild:** Drops and recreates FTS5 virtual tables (`l1_fts`, `l0_fts`) to include the new isolation columns for indexed search.
3. **Profile Migration:** Moves L2 scene blocks and L3 `persona.md` files into tenant-specific subdirectories under `profiles/team%3Adefault%7Cagent%3Adefault/`.

### Migration Logic Diagram

```mermaid
flowchart TD
    Start(["v2-to-v3-migrate.py"]) --> DB["Open vectors.db"]
    DB --> Alter["ALTER TABLE l1_records ADD COLUMN team_id..."]
    Alter --> FTS["DROP & REBUILD l1_fts / l0_fts (FTS5)"]
    FTS --> NewTables["CREATE TABLE memory_audit & skills"]
    NewTables --> Files["Move L2/L3 Files to /profiles/"]
    Files --> End(["Migration Complete"])

    subgraph "Isolation Fields (Conceptual)"
        DEFAULT_TEAM_ID["'default'"]
        DEFAULT_USER_ID["'default'"]
        DEFAULT_AGENT_ID["'default'"]
    end
```
Sources: [CHANGELOG.md:259-259]()

## Implementation Details

### HTTP Transport (`_v3_http.py`)
This internal module handles:
- **Authentication:** Injects the `x-tdai-user-key` into request headers [CHANGELOG.md:234-235]().
- **Isolation Injection:** Automatically attaches `team_id`, `agent_id`, and `user_id` to the request payload or query parameters to comply with v3 requirements [CHANGELOG.md:216-218]().
- **Error Handling:** Translates backend HTTP status codes into Python exceptions. The `http_request` function in `import_opik.py` provides a general example of robust HTTP client implementation with retries and error handling [MemoryCore/scripts/import-opik-to-memory-skill-py/import_opik.py:47-90]().

### COS Integration (`cos.py`)
Used primarily by the `SkillClient` to upload and download binary assets (images, scripts, configurations) associated with a Skill. This module abstracts the Tencent Cloud Object Storage (COS) API, providing a simplified interface for the memory ecosystem.

Sources: [CHANGELOG.md:216-218](), [CHANGELOG.md:234-235](), [MemoryCore/scripts/import-opik-to-memory-skill-py/import_opik.py:47-90]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)

</details>





This page provides a comprehensive reference for the configuration options available in the TencentDB Agent Memory system. Configuration is typically managed via `openclaw.plugin.json` for OpenClaw users, `.env` files for Docker deployments, or `tdai-gateway.json` for standalone Hermes deployments [MemoryCore/src/config.ts:1-8]().

The configuration is organized into functional groups, allowing for granular control over the memory lifecycle, storage backends, and context optimization [MemoryCore/src/config.ts:4-7](). For multi-tenant or service-mode deployments, the system also supports instance-level configuration resolution via the `InstanceConfigProvider` [MemoryCore/src/core/instance-config-provider.ts:2-18]().

### Configuration Overview

The system uses a schema-based configuration where most fields have sensible defaults, allowing for a "zero-config" startup in local SQLite mode. In Docker-based deployments, environment variables in the `.env` file are mapped to these internal structures [deploy/global-images/INSTALL.md:25-30]().

#### High-Level Configuration Groups

| Group | Description | Detail Link |
| :--- | :--- | :--- |
| **MemoryCore** | Controls L0 recording, L1 extraction, persona synthesis, and scheduling. | [MemoryCore Configuration](#13.1) |
| **Context Offload** | Manages the compression of tool outputs and Mermaid task graph generation. | [Context Offload Configuration](#13.2) |
| **MemoryProxy** | Configures upstream LLMs, cost guards, and agent-specific routing. | [MemoryProxy Configuration](#13.3) |

---

### Configuration Architecture

The diagram below illustrates how configuration blocks map to internal code entities and their respective responsibilities.

**Configuration to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Capture Settings"]
        B["Extraction Settings"]
        C["Recall Strategy"]
        D["Offload Mode"]
        E["Proxy Upstream"]
        F["Instance Provisioning"]
    end

    subgraph "Code Entity Space"
        A --> G["CaptureConfig"]
        B --> H["ExtractionConfig"]
        C --> I["RecallConfig"]
        D --> J["OffloadConfig"]
        E --> K["ProxyUpstreamConfig"]
        F --> L["InstanceConfigProvider"]

        G -.-> M["MemoryPipelineManager"]
        H -.-> N["CleanContextRunner"]
        I -.-> O["performAutoRecall"]
        J -.-> P["OffloadContextEngine"]
        K -.-> Q["InjectionPipeline"]
        L -.-> R["IConfigSource"]
    end

    style G font-family:monospace
    style H font-family:monospace
    style I font-family:monospace
    style J font-family:monospace
    style K font-family:monospace
    style L font-family:monospace
    style M font-family:monospace
    style N font-family:monospace
    style O font-family:monospace
    style P font-family:monospace
    style Q font-family:monospace
    style R font-family:monospace
```
**Sources:** [MemoryCore/src/config.ts:18-100](), [MemoryCore/src/core/instance-config-provider.ts:127-155]()

---

### MemoryCore Configuration
The MemoryCore configuration defines how raw data flows through the four-layer memory pyramid. It includes retention policies for local shards, extraction frequency, and the "warm-up" logic that accelerates memory formation for new sessions [MemoryCore/src/config.ts:67-82]().

*   **Capture (L0):** Manages `excludeAgents` patterns and the `l0l1RetentionDays` TTL for local JSONL files [MemoryCore/src/config.ts:18-34]().
*   **Extraction (L1):** Defines the `maxMemoriesPerSession` and whether `enableDedup` is active to prevent redundant records [MemoryCore/src/config.ts:37-48]().
*   **Persona (L2/L3):** Controls the `triggerEveryN` memory threshold for updating user profiles and the `maxScenes` capacity [MemoryCore/src/config.ts:51-64]().
*   **Scheduling:** Uses `everyNConversations` and `l1IdleTimeoutSeconds` to determine when background LLM tasks should run [MemoryCore/src/config.ts:67-82]().
*   **Storage & Search:** Governs the `storeBackend` (sqlite/tcvdb/mongodb) and `EmbeddingConfig` for vector search, including Matryoshka `dimensions` support [MemoryCore/src/config.ts:103-139](). The `MEMORY_CORE_STORE_MODE` environment variable controls the storage backend, with `sqlite` as the default and `mongodb` as an experimental option [deploy/global-images/INSTALL.md:67-71]().

For detailed parameter definitions, see [MemoryCore Configuration](#13.1).

---

### Context Offload Configuration
Context offloading is a specialized subsystem designed to reduce LLM input costs and prevent context window overflow by moving large tool outputs to external storage.

*   **Compression Ratios:** Parameters like `mildOffloadRatio` and `aggressiveCompressRatio` determine the aggressiveness of the `OffloadContextEngine` when stripping tool outputs.
*   **Visual Summarization:** The `mmdMaxTokenRatio` controls the size of the Mermaid task graph injected back into the prompt.
*   **Execution Mode:** Selection between `local` (using a sidecar LLM), `backend` (remote service), or `collect` modes.

For instructions on configuring the offload engine and local LLM overrides, see [Context Offload Configuration](#13.2).

---

### MemoryProxy Configuration
MemoryProxy acts as the entry point for coding agents (Claude Code, CodeBuddy, etc.), handling request interception and context injection [INSTALL.md:59]().

*   **Upstream Routing:** Configures `PROXY_UPSTREAM_URL` and `PROXY_UPSTREAM_API_KEY` for the destination LLM [INSTALL.md:29]().
*   **Cost Guard:** Enables per-agent model routing and usage markers to prevent runaway costs.
*   **Observability:** Integrates with Opik or Langfuse for tracing LLM calls and memory injections.

For details on proxy routing and rate limiting, see [MemoryProxy Configuration](#13.3).

---

### Instance and Multi-Tenancy Configuration
For large-scale deployments, the `InstanceConfigProvider` manages dynamic configuration for multiple users or teams [MemoryCore/src/core/instance-config-provider.ts:2-18]().

*   **VDB Configuration:** Per-instance Tencent Cloud VectorDB (TCVDB) connections, including `url`, `apiKey`, and `database` [MemoryCore/src/core/instance-config-provider.ts:27-32]().
*   **COS Configuration:** Global Cloud Object Storage (COS) settings for long-term memory persistence, isolated by `pathPrefix` [MemoryCore/src/core/instance-config-provider.ts:34-42]().
*   **Config Sources:** Supports `LocalConfigSource` (reading from environment variables like `VDB_ENDPOINT`) or remote service-based sources for enterprise integration [MemoryCore/src/core/instance-config-provider.ts:74-97]().

---

### System Data Flow and Config Influence

The following diagram shows how different configuration blocks influence the data lifecycle across the services.

**System Data Flow and Config Influence**
```mermaid
graph LR
    subgraph "Input Processing (MemoryProxy)"
        Request["Agent Request"] -- "ProxyUpstreamConfig" --> Proxy["InjectionPipeline"]
        Proxy -- "RecallConfig" --> Recall["Auto-Recall Hook"]
    end

    subgraph "Memory Lifecycle (MemoryCore)"
        Capture["L0 Capture"] -- "CaptureConfig" --> Pipeline["Pipeline Scheduler"]
        Pipeline -- "ExtractionConfig" --> L1["L1 Extraction"]
        L1 -- "PersonaConfig" --> L3["L3 Persona"]
    end

    subgraph "Storage Layer"
        L1 -- "EmbeddingConfig" --> Store["IMemoryStore"]
        Store -- "TcvdbConfig" --> VDB[("TCVDB")]
        Store -- "SQLite" --> LocalDB[("SQLite-Vec")]
        Store -- "MongoDB" --> Mongo[("MongoDB")]
        VDB -.-> ICP["InstanceConfigProvider"]
        Mongo -.-> ICP
    end

    subgraph "Context Optimization"
        Response["Agent Response"] -- "OffloadConfig" --> Engine["OffloadContextEngine"]
    end

    Request -.-> Capture
    Engine -.-> Request
```
**Sources:** [MemoryCore/src/config.ts:1-170](), [MemoryCore/src/core/instance-config-provider.ts:164-170](), [INSTALL.md:54-60](), [deploy/global-images/INSTALL.md:67-71]()

---

# Page: MemoryCore Configuration

# MemoryCore Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)
- [MemoryCore/package.json](MemoryCore/package.json)

</details>



The MemoryCore configuration governs the lifecycle of data as it transitions from raw dialogue to structured memories and eventually into a synthesized user persona. Configuration for these stages is divided into functional blocks covering capture (L0), extraction (L1), persona generation (L2/L3), search/recall, and the scheduling logic that orchestrates them.

## Overview of Configuration Blocks

The configuration is managed by `MemoryCore/src/config.ts` and is organized into flat functional groups. Each group has sensible defaults, allowing for a "zero-config" setup [MemoryCore/src/config.ts:1-8]().

| Block | Role | Key Entity |
| :--- | :--- | :--- |
| **Capture** | L0 Raw Recording & Retention | `CaptureConfig` [MemoryCore/src/config.ts:18-34]() |
| **Extraction** | L1 Atomic Memory Processing | `ExtractionConfig` [MemoryCore/src/config.ts:37-48]() |
| **Persona** | L2 Scenes & L3 Profiles | `PersonaConfig` [MemoryCore/src/config.ts:51-64]() |
| **Pipeline** | Scheduling & Triggers | `PipelineTriggerConfig` [MemoryCore/src/config.ts:67-82]() |
| **Recall** | Context Retrieval Strategy | `RecallConfig` [MemoryCore/src/config.ts:85-100]() |
| **Embedding** | Vector Search Provider | `EmbeddingConfig` [MemoryCore/src/config.ts:103-139]() |
| **TCVDB** | Cloud Vector DB Backend | `TcvdbConfig` [MemoryCore/src/config.ts:161-174]() |
| **BM25** | Sparse Vector Encoding | `BM25Config` [MemoryCore/src/config.ts:153-158]() |
| **StoreManifest** | Backend Switching | `StoreManifest` [MemoryCore/src/config.ts:176-180]() |

**Sources:** [MemoryCore/src/config.ts:1-180]()

---

## Capture and Retention (L0)

The Capture layer intercepts agent turns to create a raw record of conversations. Retention policies ensure that local storage does not grow indefinitely by cleaning up expired JSONL shards and database entries.

### Retention Policies
- **`l0l1RetentionDays`**: Controls the TTL for local files. A value of `0` disables cleanup [MemoryCore/src/config.ts:27]().
- **`allowAggressiveCleanup`**: By default, the system prevents setting retention to less than 3 days. Enabling this allows 1 or 2-day retention [MemoryCore/src/config.ts:29-33]().
- **`excludeAgents`**: A list of glob patterns (e.g., `bench-judge-*`). Matching agents are ignored by the capture and recall systems [MemoryCore/src/config.ts:21-22]().

### Configuration to Code Mapping: L0 Capture

```mermaid
graph LR
    subgraph "Natural Language Space"
        NC["'Capture Enabled'"]
        NR["'Retention Days'"]
        NA["'Exclude Agents'"]
    end

    subgraph "Code Entity Space (MemoryCore)"
        CC["CaptureConfig.enabled"]
        RD["CaptureConfig.l0l1RetentionDays"]
        EA["CaptureConfig.excludeAgents"]
        MC["MemoryCleanupConfig"]
        
        CC -.-> MC
        RD -.-> MC
    end

    NC --- CC
    NR --- RD
    NA --- EA
```

**Sources:** [MemoryCore/src/config.ts:18-34](), [MemoryCore/src/config.ts:142-150]()

---

## Extraction and Persona (L1/L2/L3)

### Extraction (L1)
- **`enableDedup`**: Enables L1 smart deduplication based on vector similarity or keyword conflict detection [MemoryCore/src/config.ts:40-41]().
- **`maxMemoriesPerSession`**: Limits the number of L1 records generated per session batch (default: 20) [MemoryCore/src/config.ts:42-43]().
- **`promptMode`**: Can be set to `chat` or `code` to select specialized prompt families for extraction [MemoryCore/src/config.ts:47]().

### Persona (L2/L3)
- **`triggerEveryN`**: The threshold of new L1 memories required to trigger L3 persona synthesis (default: 50) [MemoryCore/src/config.ts:52-53]().
- **`maxScenes`**: Limits the total number of scene blocks (L2) maintained (default: 20) [MemoryCore/src/config.ts:54-55]().
- **`backupCount`**: Determines how many historical versions of `persona.md` and scene blocks are retained [MemoryCore/src/config.ts:56-59]().

**Sources:** [MemoryCore/src/config.ts:37-64]()

---

## Pipeline Scheduling and Warmup

The `MemoryPipelineManager` uses `PipelineTriggerConfig` to orchestrate data movement up the pyramid.

### Scheduling Logic
- **`everyNConversations`**: Standard trigger interval for L1 extraction (default: 5 rounds) [MemoryCore/src/config.ts:68-69]().
- **`l1IdleTimeoutSeconds`**: An inactivity timer (default: 30s). If no messages arrive for this duration, L1 extraction is triggered [MemoryCore/src/config.ts:72-73]().
- **`sessionActiveWindowHours`**: Sessions inactive longer than this (default: 24h) stop polling for L2 updates [MemoryCore/src/config.ts:80-81]().

### Warmup Mechanism
When `enableWarmup` is true, the system uses an exponential threshold (1 → 2 → 4 → ...) to capture memories more frequently during the start of a new session [MemoryCore/src/config.ts:70-71]().

### Pipeline Data Flow

```mermaid
sequenceDiagram
    participant H as "Host (OpenClaw/Hermes)"
    participant M as "MemoryPipelineManager"
    participant L1 as "L1ExtractionRunner"
    participant L2 as "SceneExtractor"
    participant L3 as "PersonaGenerator"

    H->>M: "notifyMessage(session)"
    Note over M: "Check Threshold (everyNConversations)"
    alt "Threshold Reached OR Idle Timeout"
        M->>L1: "run(session)"
        L1-->>M: "L1 Memories Written"
        Note over M: "Wait l2DelayAfterL1Seconds"
        M->>L2: "run(session)"
        L2-->>M: "Scenes Updated"
        alt "New Memories >= triggerEveryN"
            M->>L3: "run(session)"
            L3-->>M: "Persona Updated"
        end
    end
```

**Sources:** [MemoryCore/src/config.ts:67-82]()

---

## Search and Storage Configuration

### Recall Strategies
The `RecallConfig` defines how memories are retrieved for injection:
- **`strategy`**: Supports `keyword` (FTS5), `embedding` (Vector), or `hybrid` (RRF fusion) [MemoryCore/src/config.ts:96-97]().
- **`maxTotalRecallChars`**: Global character budget for all recalled L1 memories [MemoryCore/src/config.ts:92-93]().

### Embedding Providers
The `EmbeddingConfig` allows connecting to OpenAI-compatible services:
- **`provider`**: Setting to `none` disables vector search [MemoryCore/src/config.ts:106-107]().
- **`sendDimensions`**: If `false`, suppresses the `dimensions` field for models like BGE-M3 that do not support Matryoshka truncation [MemoryCore/src/config.ts:116-122]().

### BM25 and TCVDB
- **BM25**: Configures sparse vector encoding for full-text search, supporting `zh` and `en` languages [MemoryCore/src/config.ts:153-158]().
- **TCVDB**: Provides parameters for connecting to Tencent Cloud VectorDB, including URL, username, and API Key [MemoryCore/src/config.ts:161-174]().

### StoreManifest for Backend Switching

The `StoreManifest` configuration block [MemoryCore/src/config.ts:176-180]() is crucial for determining the underlying storage backend for MemoryCore. This allows operators to switch between different database technologies based on their deployment needs.

- **`storeMode`**: This property dictates which storage implementation MemoryCore will use.
    - `sqlite`: The default, zero-dependency option, storing data on the container volume. This is the most common setup for local deployments.
    - `mongodb`: An experimental option that uses MongoDB for L0/L1/profile/skill documents and native `mongot` BM25 search. Metadata also defaults to the same MongoDB instance. This mode is enabled by setting `MEMORY_CORE_STORE_MODE=mongodb` in the `.env` file, typically via `start-all-mongo.sh` [INSTALL.md:80-84]().

It's important to note that switching `storeMode` does not migrate existing data. SQLite and MongoDB use separate data directories/instances, and manual migration is required when changing backends [INSTALL.md:99-107]().

### Configuration to Code Mapping: Storage Backends

```mermaid
graph TD
    subgraph "Natural Language Space"
        B1["'SQLite Backend'"]
        B2["'MongoDB Backend'"]
        B3["'TCVDB Backend'"]
        E1["'Embedding Provider'"]
    end

    subgraph "Code Entity Space (MemoryCore)"
        SM["StoreManifest.storeMode"]
        IM["IMemoryStore (Interface)"]
        SL["SqliteMemoryStore"]
        MG["MongoMemoryStore"]
        TV["TcvdbMemoryStore"]
        EC["EmbeddingConfig"]
        EP["EmbeddingProviderFactory"]

        SM -- "if 'sqlite'" --> SL
        SM -- "if 'mongodb'" --> MG
        SM -- "if 'tcvdb'" --> TV
        IM --- SL
        IM --- MG
        IM --- TV
        EC --> EP
    end

    B1 --- SL
    B2 --- MG
    B3 --- TV
    E1 --- EC
```

**Sources:** [MemoryCore/src/config.ts:85-139](), [MemoryCore/src/config.ts:153-174](), [MemoryCore/src/config.ts:176-180](), [INSTALL.md:66-97]()

---

## Instance and Cloud Configuration

In multi-tenant or cloud-deployed scenarios, `InstanceConfigProvider` manages dynamic credentials and resource isolation.

- **VDB Configuration**: Per-instance connectivity (URL, API Key, Database) with TTL-based caching to prevent frequent configuration lookups [MemoryCore/src/core/instance-config-provider.ts:4-6]().
- **COS Configuration**: Globally shared Cloud Object Storage credentials. While the bucket is shared, data is isolated by a `pathPrefix` unique to the deployment [MemoryCore/src/core/instance-config-provider.ts:13-17]().
- **`LocalConfigSource`**: A default implementation that reads `VDB_*` and `COS_*` variables from the environment for standalone or open-source deployments [MemoryCore/src/core/instance-config-provider.ts:74-97]().
- **Concurrency Control**: The provider uses `vdbFetchPromises` to deduplicate in-flight requests for the same `instanceId`, preventing rate-limiting on the configuration source during cold starts [MemoryCore/src/core/instance-config-provider.ts:135-140]().

**Sources:** [MemoryCore/src/core/instance-config-provider.ts:1-155](), [MemoryCore/src/core/instance-config-provider.ts:179-209]()

---

# Page: Context Offload Configuration

# Context Offload Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)

</details>



The Context Offload subsystem manages the lifecycle of "short-term memory" by moving verbose tool outputs and long conversation histories out of the active LLM context window. This page documents the configuration parameters that control how the system compresses messages, triggers Mermaid task graph generation, and manages local or remote LLM resources for summarization tasks.

## Configuration Block Overview

The offload configuration is defined within the `offload` block of the configuration. It controls the behavior of the `OffloadContextEngine` and its associated L1.5 (summarization) and L2 (Mermaid generation) pipelines.

| Parameter | Type | Default | Description |
|:---|:---|:---|:---|
| `mode` | `string` | `"collect"` | Operation mode: `local`, `backend`, or `collect`. |
| `mildOffloadRatio` | `number` | `0.4` | Target ratio for score-cascade compression (L3 Mild). |
| `aggressiveCompressRatio` | `number` | `0.2` | Target ratio for prefix deletion (L3 Aggressive). |
| `mmdMaxTokenRatio` | `number` | `0.08` | Max context budget for Mermaid task graphs. |
| `forceTriggerThreshold` | `number` | `0.95` | Hard limit ratio to trigger emergency truncation. |
| `l2NullThreshold` | `number` | `3` | Number of unsummarized entries before triggering L2. |
| `dataDir` | `string` | `"./data/offload"` | Root directory for offloaded `.md` files. |
| `logMaxSizeMb` | `number` | `10` | Maximum size for offload-specific debug logs. |
| `backendUrl` | `string` | `""` | URL for remote offload processing (mode: `backend`). |
| `standaloneLLM` | `object` | `undefined` | Override settings for the summarization LLM. |

Sources: `[MemoryCore/src/config.ts:221-278]()`

---

## Operation Modes

The `mode` parameter in `OffloadConfig` determines how the agent processes tool outputs and generates summaries:

1.  **`collect`**: The default mode. It records tool outputs to disk (`OffloadStorage`) and generates the Mermaid task graph but does not invoke an LLM for summarization (L1.5).
2.  **`local`**: Uses a `LocalLLMRunner` (configured via `standaloneLLM`) to summarize tool outputs and judge task boundaries in the background within the same process.
3.  **`backend`**: Offloads summarization and Mermaid generation tasks to a remote service specified in `backendUrl`.

Sources: `[MemoryCore/src/config.ts:224-229]()`

---

## Token Management and Compression Tiers

The offload engine employs a three-tier compression strategy (L3) to keep the context within the LLM's window limits.

### Implementation Logic
The `OffloadContextEngine` calculates precise tokens using `tiktoken` or a fast character-based estimator (for performance) and applies tiers sequentially if the budget is exceeded. 

The `assemble()` pipeline follows these steps:
1.  **Token Estimation**: Fast estimation of current context.
2.  **Mild (Score Cascade)**: Replaces tool outputs with summaries based on a score-cascade algorithm. It attempts to reach the `mildOffloadRatio`.
3.  **Aggressive (Prefix Deletion)**: Deletes the oldest message blocks (excluding system prompts and recent turns) to reach `aggressiveCompressRatio`.
4.  **Emergency (Truncation)**: If tokens still exceed `forceTriggerThreshold`, it truncates the content of the largest remaining messages.

### Data Flow: Context Compression
The following diagram illustrates how the offload logic processes messages through the L3 tiers defined in `OffloadContextEngine`.

**L3 Context Compression Pipeline**
```mermaid
graph TD
    subgraph "Input Processing"
        A["before_prompt_build Hook"] --> B["Token Estimation"]
        B --> C{"Exceeds Budget?"}
    end

    subgraph "Tier 1: Mild"
        C -- "Yes" --> D["Score Cascade Compression"]
        D -- "Exceeds mildOffloadRatio?" --> E{"Still Exceeds?"}
    end

    subgraph "Tier 2: Aggressive"
        E -- "Yes" --> F["Prefix Deletion"]
        F -- "Exceeds aggressiveCompressRatio?" --> G{"Still Exceeds?"}
    end

    subgraph "Tier 3: Emergency"
        G -- "Yes" --> H["Emergency Truncation"]
        H --> I["Final Context"]
    end

    C -- "No" --> I
    E -- "No" --> I
    G -- "No" --> I
```
Sources: `[MemoryCore/src/config.ts:231-248]()`

---

## Mermaid Task Canvas (L2)

The `mmdMaxTokenRatio` and `l2NullThreshold` control the generation of the symbolic Mermaid graph representing the task state.

*   **Triggering**: When the number of new tool outputs (null summary entries in the offload log) exceeds `l2NullThreshold`, the background pipeline initiates `L2MermaidPipeline`.
*   **Injection**: The generated Mermaid code is injected into the context via `MmdInjector`. It uses `mmdMaxTokenRatio` to ensure the graph does not consume too much of the LLM's prompt window.
*   **Traceability**: Each node in the graph maps to a `node_id`. The LLM can use these IDs to reference raw tool outputs stored in `dataDir/refs/*.md`.

**Entity Mapping: MMD Lifecycle**
```mermaid
graph LR
    subgraph "Code Entities"
        S["OffloadStorage:writeRef"]
        P["L2MermaidPipeline:trigger"]
        M["MmdInjector:inject"]
    end

    subgraph "Data Space"
        REF[".md files in dataDir/refs/"]
        LOG["offload.jsonl"]
        MMD["canvas.mmd"]
    end

    S --> REF
    REF --> LOG
    LOG -- "l2NullThreshold" --> P
    P --> MMD
    MMD --> M
```
Sources: `[MemoryCore/src/config.ts:243-255]()`

---

## Standalone LLM Override

The `StandaloneLLMOverrideConfig` allows the offload system to use a dedicated LLM for background tasks (summarization/L1.5 and boundary judgment), bypassing the host LLM used by the agent. This is critical for performance and cost control.

### Configuration Structure
The override configuration includes standard LLM connection parameters:
*   `provider`: The LLM provider (e.g., "openai", "deepseek").
*   `baseUrl`: The API endpoint.
*   `apiKey`: The authentication token.
*   `model`: The specific model name to use for background summarization.

### Implementation Role
*   **`local` mode**: When `offload.mode` is set to `local`, the system expects `standaloneLLM` to be configured to handle background summarization through the `LocalLLMRunner`.
*   **Bypassing Host**: This configuration allows the system to perform high-latency summarization tasks without blocking the primary agent's interaction loop or consuming the agent's rate limits.

**Entity Mapping: Standalone LLM Integration**
```mermaid
graph LR
    subgraph "Offload Module"
        OC["OffloadContextEngine"]
        LR["LocalLLMRunner"]
    end

    subgraph "Configuration Space"
        CFG["offload.mode: 'local'"]
        SL["StandaloneLLMOverrideConfig"]
    end

    subgraph "External LLM"
        API["LLM Provider API"]
    end

    CFG --> OC
    SL --> LR
    OC -- "invoke" --> LR
    LR -- "HTTP Request" --> API
```

Sources: `[MemoryCore/src/config.ts:280-305]()`

---

## Storage and Logging

*   **`dataDir`**: Defaults to `./data/offload`. Inside this directory, the system maintains the `refs/` subdirectory for tool outputs and the `offload.jsonl` log.
*   **`logMaxSizeMb`**: Controls the rotation of offload-specific logs. This log contains detailed decision traces for every assembly and compression event, assisting in debugging context truncation issues.

Sources: `[MemoryCore/src/config.ts:257-264]()`

---

# Page: MemoryProxy Configuration

# MemoryProxy Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)
- [INSTALL_CN.md](INSTALL_CN.md)

</details>



The **MemoryProxy** service acts as a protocol-aware LLM gateway that intercepts requests from coding agents (e.g., Claude Code, CodeBuddy, Hermes, OpenClaw) to inject context from the MemoryCore and MemoryKnowledge subsystems. It handles session binding, model routing via Cost Guard, rate limiting, and observability tracing.

## Upstream LLM Settings

The proxy requires an upstream LLM to forward requests to after context injection. These are configured via environment variables that define the primary provider and model.

| Variable | Description |
| :--- | :--- |
| `PROXY_UPSTREAM_URL` | The base URL of the upstream LLM provider (e.g., Anthropic or OpenAI compatible). |
| `PROXY_UPSTREAM_API_KEY` | The API key for the upstream provider. |
| `PROXY_UPSTREAM_MODEL` | The default model identifier used for forwarding. |

Sources: [INSTALL.md:29-30](), [INSTALL_CN.md:26-27]()

## Cost Guard and Model Routing

The **CostGuard** mechanism provides granular control over LLM usage based on agent identity and request markers.

### Per-Agent Model Routing
The proxy can override the global `PROXY_UPSTREAM_MODEL` on a per-agent basis. When a request is processed, the proxy identifies the `agent_id` from the session and checks the `CostGuard` configuration for a specific model mapping. This allows teams to use cheaper models (e.g., Claude 3 Haiku) for certain agents while reserving premium models (e.g., Claude 3.5 Sonnet) for others.

### Marker Opt-In (`/cost-guard`)
The proxy supports a specific URL marker `/cost-guard`. When this path suffix is used in the `ANTHROPIC_BASE_URL` or `OPENAI_BASE_URL`, the proxy activates enhanced cost-tracking and routing logic for that session.

### Rate Limiting (TPM/QPM)
MemoryProxy implements rate limiting to protect upstream providers:
*   **TPM (Tokens Per Minute):** Limits the cumulative token throughput calculated via token estimators.
*   **QPM (Queries Per Minute):** Limits the frequency of request hits.

These limits can be applied globally or scoped to specific `user_key` identifiers mapped via the `x-tdai-user-key` header.

Sources: [INSTALL.md:147-148](), [INSTALL_CN.md:131-132]()

## Storage Backends

MemoryProxy maintains session state (mapping LLM sessions to Team/Agent/Task triples) and caches injection results. It supports three primary backends:

*   **Redis:** Recommended for multi-node production deployments to ensure session consistency across proxy instances.
*   **SQLite:** Used for local or single-container deployments (default in the `global-images` stack).
*   **COS (Tencent Cloud Object Storage):** Used for persistent storage of large injection artifacts and session logs.

The proxy features a **degraded-mode health check**. If the primary storage (like COS or Redis) becomes unavailable, the proxy can fall back to process-local memory to maintain connectivity, though session persistence across restarts is lost.

Sources: [INSTALL.md:38-42](), [INSTALL_CN.md:37-38]()

## Agent-Adapter Routing Table

MemoryProxy uses a path-based routing strategy to determine which protocol adapter to use. This allows it to support multiple coding agents with different wire formats (Anthropic vs. OpenAI) simultaneously.

| Path Prefix | Target Agent | Protocol / Adapter |
| :--- | :--- | :--- |
| `/claude-code/*` | Claude Code | Anthropic Protocol |
| `/codebuddy/*` | CodeBuddy | OpenAI Protocol |
| `/hermes/*` | Hermes | OpenAI / Hybrid |
| `/openclaw/*` | OpenClaw | Standard OpenAI |
| `/opencode/*` | OpenCode | OpenAI Protocol |

### Data Flow: Request Interception
The following diagram illustrates how the `AgentContext` is built from the incoming request path and headers.

**Diagram: Request to Agent Adapter Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Terminal"]
    end

    subgraph "Code Entity Space"
        CC["Claude Code"] -- "POST /claude-code/default/v1/messages" --> Proxy["MemoryProxy Server"]
        CB["CodeBuddy"] -- "POST /codebuddy/default/v1/chat/completions" --> Proxy
        OC["OpenCode"] -- "POST /opencode/default/v1/chat/completions" --> Proxy
        
        Proxy --> Router["ProxyRouter.handleRequest()"]
        Router --> AdapterFactory["AdapterFactory.getAdapter()"]
        
        AdapterFactory -- "match /claude-code" --> ClaudeAdapter["ClaudeProtocolAdapter"]
        AdapterFactory -- "match /codebuddy" --> OpenAIAdapter["OpenAIProtocolAdapter"]
        AdapterFactory -- "match /opencode" --> OpenAIAdapter
        
        ClaudeAdapter --> Pipe["InjectionPipeline.execute()"]
        OpenAIAdapter --> Pipe
    end
```
Sources: [INSTALL.md:135-148](), [INSTALL_CN.md:120-132]()

## Observability Settings

MemoryProxy integrates with external tracing platforms to provide visibility into the injection pipeline.

*   **Opik/Langfuse:** The proxy exports traces to Opik or Langfuse for prompt debugging and latency analysis.
*   **ClickHouse:** Used for high-volume usage reporting and cost analysis.
*   **OpenTelemetry (OTel):** Tracks span durations for `InjectionPipeline` stages, including the time taken for memory recall and skill matching.

Sources: [INSTALL.md:90-91](), [INSTALL_CN.md:77-78]()

## Implementation: Injection Pipeline

The core logic of the proxy resides in the `InjectionPipeline`. It transforms a raw LLM request into a context-enriched request.

**Diagram: Injection Pipeline Logic**
```mermaid
graph LR
    subgraph "Pipeline Entities"
        Req["Incoming Request"] --> Parse["Adapter.parseRequest()"]
        Parse --> ACtxt["AgentContext"]
        ACtxt --> HookReg["HookRegistry.execute()"]
        
        subgraph "Injectors"
            HookReg --> SInject["skill-injector"]
            HookReg --> RInject["tdai-l1-recall-injector"]
            HookReg --> PInject["tdai-profile-memory-injector"]
            HookReg --> KInject["knowledge-tools-injector"]
        end
        
        SInject & RInject & PInject & KInject --> Serialize["Adapter.serializeRequest()"]
        Serialize --> Upstream["Upstream LLM Call"]
    end
```

### Key Functions and Lifecycle
*   **InjectionPipeline**: The main orchestrator that sequences parsing, hook execution, and serialization.
*   **AgentContext**: A data structure containing the `teamId`, `agentId`, `taskId`, and the parsed message history.
*   **HookRegistry**: Manages the execution of injectors based on the `AgentLoadout` configuration.
*   **sessionInit**: A specialized flow triggered via `AskUserQuestion` (for Claude Code) to let the user select the Team/Agent/Task binding.

Sources: [INSTALL.md:155-175](), [INSTALL_CN.md:139-164]()

---

# Page: Deployment and Operations

# Deployment and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)
- [MemoryCore/Dockerfile](MemoryCore/Dockerfile)

</details>



This section provides a high-level overview of the deployment strategies and operational tools available for TencentDB Agent Memory. The system supports multiple integration modes, ranging from direct plugin usage in OpenClaw to a sidecar-assisted deployment for Hermes Agent, and a multi-service Docker stack for simplified orchestration.

## Deployment Options

TencentDB Agent Memory is designed to be host-neutral, allowing it to run in various environments through specialized adapters and sidecar processes.

### 1. Docker Three-Piece Stack
The primary production deployment utilizes a three-service architecture managed via Docker. This includes `memory-core` (the memory gateway on port 8420), `memory-hub` (a combined UI and knowledge service on ports 8125/8424), and `memory-proxy` (the LLM request interceptor on port 8096).
- **Key Files**: [MemoryCore/Dockerfile:1-164]()
- **For details, see [Docker Deployment](#14.1)**.

### 2. OpenClaw Plugin
In the OpenClaw environment, the system runs as a standard Node.js plugin. It hooks into the agent lifecycle to perform memory recall and capture.
- **For details, see [OpenClaw Plugin Integration](#10.1)**.

### 3. Hermes Sidecar (Gateway Mode)
For the Python-based Hermes Agent, the system operates as a "Sidecar." A Node.js **Gateway** server ([src/gateway/server.ts]()) runs the core memory logic, while a Python plugin communicates with it via a local HTTP REST API.
- **Key Component**: `GatewaySupervisor` manages the Node.js process lifecycle, including auto-discovery of the server path and health monitoring.
- **For details, see [Hermes Gateway (Standalone HTTP Server)](#10.2)**.

---

## Operational Tooling

The codebase includes several scripts and CLI utilities to manage the deployment lifecycle, configuration, and data maintenance.

### System Architecture and Code Entities
The following diagram maps the operational components to their respective code entities and roles within the containerized environment.

**Operational Component Mapping**
```mermaid
graph TD
    subgraph "Shell_Space"
        A["memory-tencentdb-ctl.sh"]
        B["install_hermes_memory_tencentdb.sh"]
        C["setup-offload.sh"]
        D["verify.sh"]
        E["start-all.sh"]
        F["start-all-mongo.sh"]
    end

    subgraph "Code_Entity_Space"
        G["src/gateway/server.ts"]
        H["src/cli/index.ts"]
        I["MemoryCore/Dockerfile"]
        J["src/offload/engine.ts"]
        K[".env.example"]
    end

    A -- "Controls" --> G
    B -- "Configures" --> G
    C -- "Patches/Enables" --> J
    A -- "Invokes" --> H
    D -- "Pre-check" --> I
    E -- "Deploys" --> I
    F -- "Deploys with MongoDB" --> I
    E -- "Configures" --> K
    F -- "Configures" --> K
```
Sources: [MemoryCore/Dockerfile:156-157](), [MemoryCore/Dockerfile:164-164](), [INSTALL.md:26-27](), [INSTALL.md:80-81]()

### Deployment Lifecycle Overview
The deployment process typically follows a sequence of installation, configuration, and service management. The production Docker image uses `tini` as PID 1 to ensure proper signal propagation to Node.js and its pipeline workers [MemoryCore/Dockerfile:161-162](). The image is built using a multi-stage approach to minimize size, omitting development and optional dependencies like `openclaw` or `node-llama-cpp` [MemoryCore/Dockerfile:75-88](). The `start-all.sh` script provides an interactive flow for initial setup, including LLM connectivity probes and `.env` configuration [INSTALL.md:29-37](). For MongoDB as a storage backend, `start-all-mongo.sh` is used, which sets `MEMORY_CORE_STORE_MODE=mongodb` in `.env` [INSTALL.md:80-84]().

**Deployment Flow**
```mermaid
sequenceDiagram
    participant User
    participant Script as "start-all.sh / start-all-mongo.sh"
    participant Dockerfile as "MemoryCore/Dockerfile"
    participant Container as "MemoryCore Container"
    participant Gateway as "src/gateway/server.ts"

    User->>Script: Execute Deployment Script
    Script->>Script: Copy .env.example to .env (if needed)
    Script->>Script: Prompt for LLM configs (interactive)
    Script->>Script: Probe LLM connectivity
    Script->>Script: Write configs to .env
    Script->>Dockerfile: Build/Run Docker Image
    Dockerfile->>Container: Install dependencies (deps-builder stage)
    Dockerfile->>Container: Copy app (runtime stage)
    Container->>Container: Create /data/tdai-memory, /data/config
    Container->>Gateway: Start Gateway (via tini)
    Container->>Container: Expose port 8420
    Container->>Container: Run HEALTHCHECK (curl http://127.0.0.1:8420/health)
    Note over Container: MemoryCore service running
    Script->>Script: Call init-admin, generate .admin-key
    Script->>Script: Verify admin key via POST /v3/meta/auth/verify
    Script->>User: Print export ANTHROPIC_BASE_URL...
```
Sources: [MemoryCore/Dockerfile:75-88](), [MemoryCore/Dockerfile:138-147](), [MemoryCore/Dockerfile:156-164](), [INSTALL.md:29-53]()

---

## Detailed Operations Documentation

For specific operational tasks, refer to the following child pages:

### [Docker Deployment](#14.1)
Documents the three-service stack (`memory-core:8420`, `memory-hub:8125/8424`, `proxy:8096`), multi-arch image builds (`linux/amd64` and `linux/arm64`), and the `panel-knowledge-combined` unified image. It explains how to use `verify.sh` for LLM path pre-checks and volume mounts for `/data/tdai-memory` and `/data/config` [MemoryCore/Dockerfile:138-140](). It also covers the `start-all.sh` and `start-all-mongo.sh` scripts for deploying with SQLite or MongoDB backends respectively [INSTALL.md:26-27](), [INSTALL.md:80-81]().

### [Installation and Setup Scripts](#14.2)
Covers the automated deployment logic in `install_hermes_memory_tencentdb.sh`, including directory layout conventions, legacy path migration, and Node.js dependency setup. It also details `setup-offload.sh` for enabling context offloading, `install-openclaw-plugin.sh`, `install-hermes-plugin.sh`, and the various modes of `memory-tencentdb-ctl.sh`.

### [Admin CLI and Data Tools](#14.3)
Covers the admin CLI in `src/cli/` including `seed` for bulk imports, `query`, and `stats`. It also documents `read-local-memory` for inspecting local memory stores, `seed-v2.mjs` for historical batch imports, `export-tencent-vdb`, and `import-opik-to-memory-core/-skill-py` scripts.

### [Data Migration](#14.4)
Explains the toolchain for migrating local SQLite-based memories to Tencent Cloud VectorDB (TCVDB). This includes `cli-entry.ts`, `sqlite-to-tcvdb.ts`, `config-write.ts`, and `manifest-write.ts`. It also covers the `VDB-Off` revert mode and Python scripts for upgrading legacy v2 schemas to v3. The `.dockerignore` file specifically excludes migration scripts from the production runtime image to maintain a slim footprint [MemoryCore/.dockerignore:22-22]().

Sources: [MemoryCore/Dockerfile:75-88](), [MemoryCore/Dockerfile:138-147](), [MemoryCore/Dockerfile:156-164](), [MemoryCore/.dockerignore:22-22](), [INSTALL.md:26-27](), [INSTALL.md:80-81]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)
- [MemoryCore/.dockerignore](MemoryCore/.dockerignore)
- [MemoryCore/Dockerfile](MemoryCore/Dockerfile)
- [MemoryCore/docker-compose.local-mongo.yaml](MemoryCore/docker-compose.local-mongo.yaml)

</details>



TencentDB Agent Memory supports a multi-service Docker stack for production environments and a simplified single-container approach for local development. The deployment orchestrates three primary services: **MemoryCore** (the memory pipeline and gateway), **MemoryHub** (a unified image containing the **MemoryPanel** UI and **MemoryKnowledge** engine), and **MemoryProxy** (the LLM request interceptor).

## Three-Service Architecture

The standard deployment utilizes three containers to provide the full suite of memory, knowledge, and proxy capabilities [INSTALL.md:7-11]().

### Service Stack Diagram
This diagram illustrates the data flow between the Docker services and how they map to specific code entry points.

Title: Three-Service Stack Data Flow
```mermaid
graph TD
    subgraph "Docker-Stack"
        subgraph "MemoryProxy [Port 8096]"
            PROXY["src/proxy/server.ts"]
            INJECT["InjectionPipeline"]
        end

        subgraph "MemoryCore [Port 8420]"
            GATEWAY["src/gateway/server.ts"]
            PIPELINE["MemoryPipelineManager"]
            STORE[("SQLite / TCVDB / MongoDB")]
        end

        subgraph "MemoryHub [Ports 8125, 8424]"
            PANEL["MemoryPanel-UI"]
            KNOWLEDGE["MemoryKnowledge-Wiki/CodeGraph"]
        end
    end

    CLIENT["Coding-Agent-Claude/Hermes"] -- "LLM Requests" --> PROXY
    PROXY -- "Recall Context" --> GATEWAY
    PROXY -- "Forward LLM" --> LLM["Upstream LLM API"]
    GATEWAY -- "Metadata" --> KNOWLEDGE
    PANEL -- "Management" --> GATEWAY
    PANEL -- "Management" --> KNOWLEDGE
```
Sources: [MemoryCore/Dockerfile:164-164](), [MemoryCore/Dockerfile:150-150](), [INSTALL.md:54-59]()

### Unified Image (panel-knowledge-combined)
To simplify deployment, the **MemoryPanel** (Management UI) and **MemoryKnowledge** (Wiki/CodeGraph service) are bundled into a single "MemoryHub" image. This unified build reduces the number of managed containers while maintaining logical separation of the frontend and knowledge indexing backend. The Panel UI is exposed on port `8125` and the Knowledge service on port `8424` [INSTALL.md:57-58]().

## Multi-Arch Support
Images are built for both `linux/amd64` and `linux/arm64` architectures. The `Dockerfile` uses a multi-stage build strategy to optimize size and build speed.

1.  **deps-builder**: Installs the native build toolchain (`python3`, `make`, `g++`) required for native bindings like `sqlite-vec` and `@node-rs/jieba` [MemoryCore/Dockerfile:27-46](). It also upgrades `npm` to version 11 to avoid "edgesOut" crashes in Node 22 [MemoryCore/Dockerfile:49-52]().
2.  **runtime**: A slim `node:22-slim` image containing only production dependencies and `tini` for proper signal handling [MemoryCore/Dockerfile:117-132]().

## Deployment Orchestration

The deployment is managed via a set of scripts and configuration files located in the `deploy/global-images` directory [INSTALL.md:23-23]().

### Orchestrator: `start-all.sh`
The `start-all.sh` script acts as the primary orchestrator [INSTALL.md:35-35](). It performs the following sequence:
1.  **Environment Setup**: Copies `.env.example` to `.env` if it doesn't exist and interactively prompts for LLM configuration, writing values back to `.env` [INSTALL.md:29-37]().
2.  **LLM Verification**: Immediately probes LLM connectivity after each group of settings. If it fails, the user is prompted to re-enter until it passes or they abort [INSTALL.md:32-35](). A dry-run validation can be performed with `./verify.sh` [INSTALL.md:39-39]().
3.  **Admin Initialization**: On first boot, it calls `init-admin` to create the admin user and generates a random 32-char `user_key` persisted to `./.admin-key` [INSTALL.md:40-42]().
4.  **Auth Check**: Runs `POST /v3/meta/auth/verify` to sanity-check the generated key before printing the ready-to-run environment variables for agents [INSTALL.md:43-45]().

### MongoDB Backend: `start-all-mongo.sh`
An experimental MongoDB storage backend can be enabled using `start-all-mongo.sh` [INSTALL.md:66-67](). This script sets `MEMORY_CORE_STORE_MODE=mongodb` in `.env` [INSTALL.md:84-84](). If `MONGODB_ENDPOINT` is not set, it starts a local `mongodb-atlas-local` container [INSTALL.md:87-90](). Data for MongoDB is stored in `mongo-local-*` volumes [INSTALL.md:89-90]().

**Important Note**: Switching storage backends does not migrate existing data. SQLite and MongoDB use separate data directories/instances [INSTALL.md:99-103](). Manual backup and migration are required [INSTALL.md:103-106]().

### Configuration (`.env.example`)
A template `.env.example` is provided to define the global configuration shared across services. The container defaults to production settings [MemoryCore/Dockerfile:144-148]().

| Variable | Description |
| :--- | :--- |
| `TDAI_GATEWAY_CONFIG` | Path to the YAML configuration file inside the container [MemoryCore/Dockerfile:145-145](). |
| `TDAI_DATA_DIR` | Host path for persistent volume mounting [MemoryCore/Dockerfile:147-147](). |
| `NODE_OPTIONS` | Memory limits for the Node.js process (default: 1536MB) [MemoryCore/Dockerfile:148-148](). |
| `MEMORY_CORE_STORE_MODE` | Specifies the storage backend (`sqlite` or `mongodb`). Set by `start-all-mongo.sh` for MongoDB [INSTALL.md:84-84](). |
| `MONGODB_ENDPOINT` | Connection string for an external MongoDB cluster [INSTALL.md:90-91](). |
| `MONGODB_DATABASE` | Database name for MongoDB storage [MemoryCore/docker-compose.local-mongo.yaml:59-59](). |
| `TDAI_METADATA_MONGO_URI` | URI for metadata storage in MongoDB [MemoryCore/docker-compose.local-mongo.yaml:61-61](). |
| `TDAI_LLM_API_KEY` | API key for the LLM used by MemoryCore [MemoryCore/docker-compose.local-mongo.yaml:66-66](). |
| `TDAI_LLM_BASE_URL` | Base URL for the LLM API used by MemoryCore [MemoryCore/docker-compose.local-mongo.yaml:67-67](). |
| `TDAI_LLM_MODEL` | Model name for the LLM used by MemoryCore [MemoryCore/docker-compose.local-mongo.yaml:68-68](). |
| `PROXY_UPSTREAM_URL` | Upstream URL for the proxy to forward requests [INSTALL.md:30-30](). |
| `PROXY_UPSTREAM_API_KEY` | API key for the upstream LLM used by the proxy [INSTALL.md:30-30](). |
| `PROXY_UPSTREAM_MODEL` | Model name for the upstream LLM used by the proxy [INSTALL.md:30-30](). |

Sources: [MemoryCore/Dockerfile:144-149](), [INSTALL.md:28-30](), [INSTALL.md:84-91](), [MemoryCore/docker-compose.local-mongo.yaml:57-68]()

### Volume Mounts and Persistence
Persistent data is mapped from the host to the containers to ensure memory and configuration persist across restarts.

*   **MemoryCore Data**: Mounts `/data/tdai-memory` for SQLite databases and scene block files [MemoryCore/Dockerfile:139-139]().
*   **Config**: The YAML configuration is mounted to `/data/config/tdai-gateway.yaml` [MemoryCore/Dockerfile:142-143]().
*   **MongoDB Data**: For MongoDB deployments, volumes like `mongo-db`, `mongo-configdb`, and `mongo-mongot` are used for persistent storage of database files and search indexes [MemoryCore/docker-compose.local-mongo.yaml:31-33]().

## Implementation Details

### Dockerfile Entrypoint
The container uses `tini` as `PID 1` to ensure that `SIGTERM` signals are correctly propagated to the Node.js process and its asynchronous pipeline workers, preventing zombie processes during container stops [MemoryCore/Dockerfile:159-161](). The service starts by importing `tsx` to run the TypeScript gateway server directly [MemoryCore/Dockerfile:164-164]().

### Build-Time Optimizations
The build process includes several optimizations to handle the complex Node.js workspace:
*   **npm Patching**: The `Dockerfile` dynamically patches `package.json` to strip optional peer dependencies (like `openclaw` or `node-llama-cpp`) that pull in broken `workspace:*` references [MemoryCore/Dockerfile:57-73]().
*   **Cache Mounts**: Uses BuildKit `--mount=type=cache` for both `apt` and `npm` to accelerate iterative builds [MemoryCore/Dockerfile:39-40](), [MemoryCore/Dockerfile:81-81]().
*   **Selective Inclusion**: The `.dockerignore` file explicitly excludes `node_modules`, `tests`, and sensitive `.env` or YAML files containing real credentials to keep the image slim and secure [MemoryCore/.dockerignore:1-40]().

### Code Entity Mapping
This diagram maps the Docker runtime configuration to the internal classes that consume them.

Title: Docker Runtime to Code Entity Mapping
```mermaid
graph LR
    ENV_FILE[".env / Environment"] -- "TDAI_GATEWAY_CONFIG" --> CFG_LOADER["Config-Resolver"]
    ENV_FILE -- "TDAI_DATA_DIR" --> PATHS["src/core/paths.ts"]
    ENV_FILE -- "MEMORY_CORE_STORE_MODE=sqlite" --> SQLITE_STORE["SQLiteMemoryStore"]
    ENV_FILE -- "MEMORY_CORE_STORE_MODE=mongodb" --> MONGO_STORE["MongoDBMemoryStore"]
    
    CFG_LOADER -- "Parsed YAML" --> GATEWAY_APP["src/gateway/server.ts"]
    PATHS -- "Storage Root" --> SQLITE_STORE
    
    GATEWAY_APP -- "Initializes" --> PIPELINE["MemoryPipelineManager"]
    SQLITE_STORE -- "Used by" --> PIPELINE
    MONGO_STORE -- "Used by" --> PIPELINE
```
Sources: [MemoryCore/Dockerfile:144-148](), [MemoryCore/Dockerfile:164-164](), [INSTALL.md:84-84]()

## Verification and Health Checks
Each service includes a `HEALTHCHECK` instruction. For MemoryCore, it queries the `/health` endpoint every 30 seconds:
```bash
HEALTHCHECK --interval=30s --timeout=5s --retries=3 --start-period=15s \
    CMD curl -fsS http://127.0.0.1:${TDAI_GATEWAY_PORT:-8420}/health || exit 1
```
Sources: [MemoryCore/Dockerfile:156-157]()

For the `mongo-search` service in `docker-compose.local-mongo.yaml`, the health check specifically waits for the MongoDB replica set to have a writable primary, ensuring the database is fully operational before MemoryCore attempts to connect [MemoryCore/docker-compose.local-mongo.yaml:36-42]().

## Operational Commands

*   **Build**: `docker build -t tencentdb-agent-memory:latest .` [MemoryCore/Dockerfile:13-13]().
*   **Run (Standalone Example)**:
    ```bash
    docker run -d \
      -p 8420:8420 \
      -v ./my-config.yaml:/data/config/tdai-gateway.yaml \
      -v ./my-data:/data/tdai-memory \
      tencentdb-agent-memory:latest
    ```
    Sources: [MemoryCore/Dockerfile:9-10](), [MemoryCore/Dockerfile:144-148]()
*   **Start all services (SQLite backend)**: `./start-all.sh` [INSTALL.md:27-27]().
*   **Start all services (MongoDB backend)**: `./start-all-mongo.sh` [INSTALL.md:80-80]().
*   **Verify LLM connectivity**: `./verify.sh` [INSTALL.md:39-39]().
*   **Stop all services and purge data**: `docker compose -f docker-compose.local-mongo.yaml down -v` (for MongoDB setup) [MemoryCore/docker-compose.local-mongo.yaml:15-15]().

Sources: [INSTALL.md:27-27](), [INSTALL.md:39-39](), [INSTALL.md:80-80](), [MemoryCore/docker-compose.local-mongo.yaml:15-15]()

---

# Page: Installation and Setup Scripts

# Installation and Setup Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MemoryCore/scripts/install-hermes-plugin.sh](MemoryCore/scripts/install-hermes-plugin.sh)
- [MemoryCore/scripts/install-openclaw-plugin.sh](MemoryCore/scripts/install-openclaw-plugin.sh)
- [MemoryCore/scripts/install_hermes_memory_tencentdb.sh](MemoryCore/scripts/install_hermes_memory_tencentdb.sh)

</details>



This page documents the shell scripts used for deploying, configuring, and maintaining the TencentDB Agent Memory system across different environments (OpenClaw and Hermes). These scripts automate directory layout management, legacy data migration, Node.js dependency resolution, and specialized patching for context offloading.

## 1. Core Installation: install_hermes_memory_tencentdb.sh

The `install_hermes_memory_tencentdb.sh` script is the primary entry point for deploying the memory system as a sidecar for the Hermes agent. It handles the transition from legacy standalone paths to a unified directory structure.

### 1.1 Directory Layout and Migration
As of version 0.4.x, the system adopts a unified root directory to prevent path fragmentation. The script automatically migrates data from legacy locations if detected [MemoryCore/scripts/install_hermes_memory_tencentdb.sh:12-18]().

| Variable | Default Path | Purpose |
| :--- | :--- | :--- |
| `MEMORY_TENCENTDB_ROOT` | `~/.memory-tencentdb` | Unified root for all TDAI code and data. [MemoryCore/scripts/install_hermes_memory_tencentdb.sh:62-62]() |
| `TDAI_INSTALL_DIR` | `$ROOT/tdai-memory-openclaw-plugin` | Extracted NPM package and Node.js source. [MemoryCore/scripts/install_hermes_memory_tencentdb.sh:66-66]() |
| `TDAI_DATA_DIR` | `$ROOT/memory-tdai` | Database files (L0-L3), logs, and gateway config. [MemoryCore/scripts/install_hermes_memory_tencentdb.sh:70-70]() |

**Migration Logic:** The function `migrate_legacy_dir` checks for existing directories at `~/tdai-memory-openclaw-plugin` and `~/memory-tdai`. If found, it moves them to the new unified root [MemoryCore/scripts/install_hermes_memory_tencentdb.sh:138-162]().

### 1.2 Implementation Flow
The script executes the following sequence:
1.  **User Elevation Handling:** If run as root, it identifies the target user and re-executes via `su` to ensure correct file ownership [MemoryCore/scripts/install_hermes_memory_tencentdb.sh:84-111]().
2.  **Package Retrieval:** Downloads the `@tencentdb-agent-memory/memory-tencentdb` package via NPM to a temporary directory and extracts it to `TDAI_INSTALL_DIR` [MemoryCore/scripts/install_hermes_memory_tencentdb.sh:166-190]().
3.  **Dependency Setup:** Runs `npm install --omit=dev` and ensures `tsx` is available for running the TypeScript Gateway [MemoryCore/scripts/install_hermes_memory_tencentdb.sh:194-206]().
4.  **Hermes Integration:** Symlinks the plugin into the Hermes `plugins/memory/` directory [MemoryCore/scripts/install_hermes_memory_tencentdb.sh:210-218]().

Sources: [MemoryCore/scripts/install_hermes_memory_tencentdb.sh:1-206]()

---

## 2. OpenClaw Plugin Installation: install-openclaw-plugin.sh

The `install-openclaw-plugin.sh` script installs the OpenClaw adapter layer, which acts as a v3 client for the Memory Gateway. It supports two installation modes: `local` and `server` [MemoryCore/scripts/install-openclaw-plugin.sh:73-95]().

### 2.1 Mode Resolution and Validation
The script uses `memory_resolve_mode` to determine the environment based on the `TDAI_MEMORY_ENDPOINT` [MemoryCore/scripts/install-openclaw-plugin.sh:73-95]().

*   **Local Mode:** Applies default values for `API_KEY` ("local") and isolation IDs ("default") [MemoryCore/scripts/install-openclaw-plugin.sh:98-106]().
*   **Server Mode:** Enforces strict validation. It requires explicit values for `ENDPOINT`, `API_KEY`, `SERVICE_ID` (or `INSTANCE_ID`), `TEAM_ID`, `AGENT_ID`, and `USER_ID`. It rejects local placeholders like `sk-xxxx` [MemoryCore/scripts/install-openclaw-plugin.sh:109-162]().

### 2.2 Configuration Injection
The script handles `npm install` for the SDK and builds the plugin before calling `openclaw plugins install -l` to register the `memory-tencentdb-client` ID [MemoryCore/scripts/install-openclaw-plugin.sh:10-21]().

**Diagram: OpenClaw Plugin Setup Flow**
```mermaid
graph TD
    subgraph "Environment Setup"
        A["memory_prepare_install_env()"] --> B{"memory_resolve_mode()"}
        B -- "local" --> C["memory_apply_local_defaults()"]
        B -- "server" --> D["memory_validate_server()"]
    end

    subgraph "Plugin Installation"
        E["npm_install_and_build()"]
        F["openclaw plugins install -l <PLUGIN_DIR>"]
    end

    subgraph "Config Update"
        G["Update ~/.openclaw/openclaw.json"]
        H["Set slots.memory = 'memory-tencentdb-client'"]
    end

    D --> E
    C --> E
    E --> F
    F --> G
    G --> H
```
Sources: [MemoryCore/scripts/install-openclaw-plugin.sh:1-176]()

---

## 3. Hermes Plugin Linker: install-hermes-plugin.sh

While `install_hermes_memory_tencentdb.sh` handles the full stack, `install-hermes-plugin.sh` is a targeted script for linking the Python-side Hermes provider and configuring the `config.yaml` and `.env` files.

### 3.1 Python Provider Linking
The script creates a symbolic link from the repository's `hermes-plugin/memory/memory_tencentdb` source to the Hermes agent's plugin directory [MemoryCore/scripts/install-hermes-plugin.sh:42-52]().

### 3.2 YAML Configuration Patching
It uses a Python-in-shell block to safely update the Hermes `config.yaml`. It attempts to use `pyyaml` for structured updates, falling back to a `update_minimal` regex-based approach if the library is missing [MemoryCore/scripts/install-hermes-plugin.sh:62-121]().

**Diagram: Hermes Plugin Configuration**
```mermaid
graph TD
    A["install-hermes-plugin.sh"] --> B{"Check HERMES_HOME, HERMES_AGENT_DIR"}
    B --> C["Create HERMES_MEMORY_PLUGIN_DIR"]
    C --> D["Link PROVIDER_SRC to PROVIDER_TARGET"]
    D --> E{"WRITE_HERMES_CONFIG == 1?"}
    E -- "Yes" --> F["Update HERMES_CONFIG (config.yaml)"]
    F --> G["Python script (update_with_pyyaml or update_minimal)"]
    G --> H{"WRITE_HERMES_ENV == 1?"}
    H -- "Yes" --> I["Update HERMES_ENV (.env)"]
    I --> J["_update_env() for TDAI_MEMORY_ENDPOINT, API_KEY, SERVICE_ID"]
    J --> K["Installation Complete"]
    E -- "No" --> L["Log manual config instruction"]
    L --> H
    H -- "No" --> K
```
Sources: [MemoryCore/scripts/install-hermes-plugin.sh:1-172]()

---

## 4. Administrative Control: memory-tencentdb-ctl.sh

The `memory-tencentdb-ctl.sh` script (referenced in installation flows) provides a unified CLI for managing the lifecycle of the memory services.

### 4.1 Operation Modes
*   **Standalone Mode:** Used when the memory system is run as a dedicated Docker stack or system service.
*   **Hermes Sidecar Mode:** Used when the gateway is managed as a subprocess of the Hermes agent.

**Diagram: Component Lifecycle Management**
```mermaid
graph LR
    subgraph "Admin Commands"
        CTL["memory-tencentdb-ctl.sh"]
    end

    subgraph "Managed Entities"
        GW["Memory Gateway (Node.js)"]
        PROXY["MemoryProxy"]
        PANEL["MemoryPanel"]
    end

    CTL -- "start/stop/restart" --> GW
    CTL -- "--mode standalone" --> PROXY
    CTL -- "--mode standalone" --> PANEL
    CTL -- "status" --> GW
```
Sources: [MemoryCore/scripts/install_hermes_memory_tencentdb.sh:220-230]() (referenced), [MemoryCore/scripts/install-openclaw-plugin.sh:1-40]() (context).

---

## 5. Context Offload Setup: setup-offload.sh

The `setup-offload.sh` script (not provided in full snippet but contextually integrated) automates the configuration required for the symbolic memory / context offloading feature, which replaces verbose tool outputs with Mermaid graphs. It coordinates settings between the `OffloadContextEngine` and the host agent.

This script would typically provide commands to:
*   **Enable Offload:** Configure the agent to use the offload mechanism, potentially setting `offload.mode` and related parameters.
*   **Disable Offload:** Revert the configuration to bypass the offload engine.
*   **Status:** Report the current offload configuration and operational status.

Sources: [MemoryCore/scripts/install-openclaw-plugin.sh:15-15]() (exclusion note).

---

# Page: Admin CLI and Data Tools

# Admin CLI and Data Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MemoryCore/bin/export-tencent-vdb.mjs](MemoryCore/bin/export-tencent-vdb.mjs)
- [MemoryCore/bin/read-local-memory.mjs](MemoryCore/bin/read-local-memory.mjs)
- [MemoryCore/bin/seed-v2.mjs](MemoryCore/bin/seed-v2.mjs)
- [MemoryCore/scripts/export-tencent-vdb/export-tencent-vdb.ts](MemoryCore/scripts/export-tencent-vdb/export-tencent-vdb.ts)
- [MemoryCore/scripts/import-opik-to-memory-core/README.md](MemoryCore/scripts/import-opik-to-memory-core/README.md)
- [MemoryCore/scripts/import-opik-to-memory-core/index.ts](MemoryCore/scripts/import-opik-to-memory-core/index.ts)
- [MemoryCore/scripts/import-opik-to-memory-skill-py/README.md](MemoryCore/scripts/import-opik-to-memory-skill-py/README.md)
- [MemoryCore/scripts/read-local-memory/read-local-memory.ts](MemoryCore/scripts/read-local-memory/read-local-memory.ts)

</details>



The `Admin CLI and Data Tools` suite provides a set of administrative interfaces for offline data management, bulk ingestion, and local inspection of the memory hierarchy. These tools allow developers and administrators to seed historical data into the pipeline, query stored memories across all levels (L0–L3), and migrate data between environments.

## Overview and Entry Points

The administrative functionality is distributed across four primary entry points:

1.  **OpenClaw CLI Integration**: Subcommands like `seed` are registered under the `memory-tdai` namespace via `registerMemoryTdaiCli` [MemoryCore/src/cli/index.ts:54-60]().
2.  **Local Inspection Tool**: `read-local-memory.ts` is a standalone script that directly queries the SQLite `vectors.db` and the filesystem to inspect memories [MemoryCore/scripts/read-local-memory/read-local-memory.ts:3-17]().
3.  **Historical Batch Import**: `seed-v2.mjs` provides a path for batch historical dialogue ingestion via the gateway API [MemoryCore/bin/seed-v2.mjs:1-10]().
4.  **Opik Migration Tool**: `import-opik-to-memory-core` migrates traces from Opik projects into the L0 conversation layer [MemoryCore/scripts/import-opik-to-memory-core/README.md:1-4]().
5.  **Tencent VectorDB Export Tool**: `export-tencent-vdb.mjs` exports data from Tencent VectorDB instances [MemoryCore/bin/export-tencent-vdb.mjs:1-5]().
6.  **Opik Skill Migration Tool (Python)**: `import-opik-to-memory-skill-py` is a Python-based tool for importing Opik traces as skills [MemoryCore/scripts/import-opik-to-memory-skill-py/README.md:1-2]().

### Data Flow: CLI to Code Entity Mapping

The following diagram illustrates how CLI commands bridge "Natural Language Space" (user intent) to "Code Entity Space" (specific source files and functions).

**Admin Tooling Architecture**
```mermaid
graph TD
    subgraph "Natural_Language_Space (User Intent)"
        INTENT_SEED["Bulk Import Historical JSON"]
        INTENT_READ["Inspect Local SQLite/Files"]
        INTENT_OPIK_CONV["Migrate Opik Traces to L0 Conversation"]
        INTENT_OPIK_SKILL["Migrate Opik Traces to Skill (Python)"]
        INTENT_EXPORT_VDB["Export Tencent VectorDB Data"]
    end

    subgraph "Code_Entity_Space (Implementation)"
        CMD_SEED_DEF["registerSeedCommand (src/cli/commands/seed.ts)"]
        RUNTIME_SEED["executeSeed (core/seed/seed-runtime.js)"]
        READ_TS["read-local-memory.ts (scripts/read-local-memory/)"]
        OPIK_CONV_TS["index.ts (scripts/import-opik-to-memory-core/)"]
        OPIK_CONV_CLI["parseCli (scripts/import-opik-to-memory-core/index.ts)"]
        OPIK_SKILL_PY["import_opik.py (scripts/import-opik-to-memory-skill-py/)"]
        EXPORT_VDB_TS["export-tencent-vdb.ts (scripts/export-tencent-vdb/)"]
    end

    subgraph "Storage_&_Persistence"
        L0_L1_DB[("vectors.db (SQLite)")]
        L2_FILES["scene_blocks/ (*.md)"]
        GW_API_CONV["Gateway API (POST /v3/conversation/add)"]
        GW_API_SKILL["Gateway API (POST /v3/skill/conversation/add)"]
        TENCENT_VDB["Tencent VectorDB"]
        LOCAL_JSONL["Local .jsonl files"]
    end

    INTENT_SEED --> CMD_SEED_DEF
    CMD_SEED_DEF --> RUNTIME_SEED
    RUNTIME_SEED --> L0_L1_DB
    
    INTENT_READ --> READ_TS
    READ_TS --> L0_L1_DB
    READ_TS --> L2_FILES

    INTENT_OPIK_CONV --> OPIK_CONV_CLI
    OPIK_CONV_CLI --> OPIK_CONV_TS
    OPIK_CONV_TS --> GW_API_CONV

    INTENT_OPIK_SKILL --> OPIK_SKILL_PY
    OPIK_SKILL_PY --> GW_API_SKILL

    INTENT_EXPORT_VDB --> EXPORT_VDB_TS
    EXPORT_VDB_TS --> TENCENT_VDB
    EXPORT_VDB_TS --> LOCAL_JSONL
```
**Sources:** [MemoryCore/src/cli/commands/seed.ts:17-18](), [MemoryCore/scripts/read-local-memory/read-local-memory.ts:85-91](), [MemoryCore/scripts/import-opik-to-memory-core/index.ts:182-183](), [MemoryCore/bin/seed-v2.mjs:1-10](), [MemoryCore/scripts/import-opik-to-memory-skill-py/README.md:1-2](), [MemoryCore/scripts/export-tencent-vdb/export-tencent-vdb.ts:1-28]().

---

## Seed Subcommand (Bulk Import)

The `seed` command imports historical conversation JSON files into the memory pipeline, triggering the full L0→L1→L2→L3 extraction process [MemoryCore/src/cli/README.md:5-12]().

### Command Options
The command supports several flags to control the ingestion process:
*   `--input <file>`: Path to the JSON source [MemoryCore/src/cli/commands/seed.ts:29]().
*   `--config <file>`: Deep-merge a temporary configuration (e.g., to use a different TCVDB instance or aggressive pipeline timers) [MemoryCore/src/cli/commands/seed.ts:32](), [MemoryCore/src/cli/README.md:103-112]().
*   `--strict-round-role`: Ensures every conversation round contains both `user` and `assistant` messages [MemoryCore/src/cli/commands/seed.ts:33]().
*   `--yes`: Skips interactive confirmations for timestamp auto-filling [MemoryCore/src/cli/commands/seed.ts:34]().

### Execution Logic
The `runSeedCommand` function handles the lifecycle of a seed operation:
1.  **Config Merging**: Merges the provided `--config` with the base plugin configuration [MemoryCore/src/cli/commands/seed.ts:72-76]().
2.  **Validation**: Validates the input JSON format (supports both Object-wrapped and Top-level array formats) [MemoryCore/src/cli/commands/seed.ts:81](), [MemoryCore/src/cli/README.md:53-90]().
3.  **Timestamp Handling**: If timestamps are missing, it prompts for (or auto-applies) the current system time via `fillTimestamps` [MemoryCore/src/cli/commands/seed.ts:98-113](), [MemoryCore/src/core/seed/input.js:17]().
4.  **Runtime Execution**: Calls `executeSeed` which iterates through sessions and rounds, feeding them into the pipeline stages [MemoryCore/src/cli/commands/seed.ts:147-160]().

**Sources:** [MemoryCore/src/cli/commands/seed.ts:60-174](), [MemoryCore/src/cli/README.md:13-47]().

---

## Local Memory Inspection (read-local-memory)

The `read-local-memory` tool (accessible via `bin/read-local-memory.mjs` [MemoryCore/bin/read-local-memory.mjs:1-5]()) allows developers to inspect the contents of the `memory-tdai` directory without requiring the full OpenClaw environment.

### Capabilities
*   **Layered Querying**: Supports querying L0 (Raw), L1 (Atomic Memories), L2 (Scenes), and L3 (Persona) [MemoryCore/scripts/read-local-memory/read-local-memory.ts:35-41]().
*   **SQLite Integration**: Directly queries `vectors.db` for L0 and L1 data using `node:sqlite` [MemoryCore/scripts/read-local-memory/read-local-memory.ts:27-30]().
*   **Filtering**: Supports SQL-level filtering on columns like `role`, `type`, `priority`, and `scene_name` [MemoryCore/scripts/read-local-memory/read-local-memory.ts:94-103]().
*   **Time Range**: Filters records using ISO strings or relative expressions (e.g., `7d`, `24h`) [MemoryCore/scripts/read-local-memory/read-local-memory.ts:138-139]().

### Internal Implementation
The tool maps CLI camelCase filters to SQLite snake_case columns [MemoryCore/scripts/read-local-memory/read-local-memory.ts:106-120]() and uses a whitelist (`L0_FILTER_COLUMNS` and `L1_FILTER_COLUMNS`) to prevent SQL injection [MemoryCore/scripts/read-local-memory/read-local-memory.ts:94-103]().

**Inspection Data Flow**
```mermaid
sequenceDiagram
    participant User
    participant CLI as read-local-memory.ts
    participant DB as vectors.db (SQLite)
    participant FS as Filesystem (L2/L3)

    User->>CLI: --level L1 --filter "type=persona"
    CLI->>DB: SELECT * FROM l1_memories WHERE type = 'persona' LIMIT 50
    DB-->>CLI: RowData[]
    CLI->>User: Display Table

    User->>CLI: --level L2 --file "scene_001.md"
    CLI->>FS: fs.read(scene_blocks/scene_001.md)
    FS-->>CLI: File Content
    CLI->>User: Display Markdown
```
**Sources:** [MemoryCore/scripts/read-local-memory/read-local-memory.ts:85-120](), [MemoryCore/scripts/read-local-memory/read-local-memory.ts:127-167]().

---

## Historical Import and Migration Tools

### seed-v2.mjs
This tool is a batch importer designed to push historical dialogue data into the MemoryCore gateway via its API. It supports running from pre-compiled JavaScript in `dist/` or falling back to `tsx` for source execution [MemoryCore/bin/seed-v2.mjs:5-32]().

### Opik Migration (import-opik-to-memory-core)
The `import-opik-to-memory-core` script converts Opik Project Traces into conversation messages for MemoryCore [MemoryCore/scripts/import-opik-to-memory-core/README.md:3-4]().

**Key Features:**
*   **Trace Transformation**: Identifies common trace structures like `messages`, `conversation`, and OpenAI `choices` [MemoryCore/scripts/import-opik-to-memory-core/README.md:9]().
*   **Session Stability**: Generates `session_id` based on Opik Project ID and `thread_id` to ensure consistency [MemoryCore/scripts/import-opik-to-memory-core/README.md:134-142]().
*   **Super-Session Protection**: Uses `maxSessionMessages` (default 40,000) to prevent single sessions from exceeding risk boundaries; it can use a `tail` strategy to keep only recent context [MemoryCore/scripts/import-opik-to-memory-core/README.md:152-161]().
*   **Resumability**: Uses a `--state-file` (default `.opik-memory-import-state.json`) to track completed batches [MemoryCore/scripts/import-opik-to-memory-core/README.md:261]().

**Opik Trace Processing Pipeline**
```mermaid
graph LR
    subgraph "Opik_Source"
        OP_API["Opik REST API"]
        TRACES["Trace Metadata + IO"]
    end

    subgraph "Transformation_Logic (index.ts)"
        PARSER["parseOpikBase"]
        CONV_ADD["POST /v3/conversation/add"]
        STATE_MGR["ImportState Manager"]
    end

    subgraph "Memory_Core_Gateway"
        L0_PIPE["L0 Ingestion"]
        L1_EXTRACT["L1 Extraction Pipeline"]
    end

    OP_API --> TRACES
    TRACES --> PARSER
    PARSER --> CONV_ADD
    CONV_ADD --> L0_PIPE
    L0_PIPE --> L1_EXTRACT
    CONV_ADD -.-> STATE_MGR
```
**Sources:** [MemoryCore/scripts/import-opik-to-memory-core/README.md:5-12](), [MemoryCore/scripts/import-opik-to-memory-core/index.ts:156-180]().

### Tencent VectorDB Export (export-tencent-vdb)
The `export-tencent-vdb` script (launched via `bin/export-tencent-vdb.mjs` [MemoryCore/bin/export-tencent-vdb.mjs:1-5]()) is a dedicated tool for exporting data from Tencent VectorDB instances. It connects to a specified VDB instance and queries collections, exporting the documents into `.jsonl` files.

**Key Features:**
*   **Direct VDB Connection**: Connects directly to Tencent VectorDB using provided URL, username, and API key [MemoryCore/scripts/export-tencent-vdb/export-tencent-vdb.ts:38-41]().
*   **Flexible Export Options**: Allows specifying the output directory, target collection, filter conditions, limit, and offset [MemoryCore/scripts/export-tencent-vdb/export-tencent-vdb.ts:53-59]().
*   **Vector Inclusion**: By default, dense vectors (`vector`) are skipped due to their size, but can be included with the `--include-vectors` flag [MemoryCore/scripts/export-tencent-vdb/export-tencent-vdb.ts:204-206](). Sparse vectors (`sparse_vector`) are always exported [MemoryCore/scripts/export-tencent-vdb/export-tencent-vdb.ts:205-206]().
*   **Probe Mode**: The `--probe` option allows testing connectivity and listing collection information without performing a full export [MemoryCore/scripts/export-tencent-vdb/export-tencent-vdb.ts:59]().
*   **Output Format**: Exports data as `.jsonl` files, along with `schemas.json` for collection structures and `export-meta.json` for export metadata [MemoryCore/scripts/export-tencent-vdb/export-tencent-vdb.ts:199-201]().

**Tencent VectorDB Export Process**
```mermaid
graph TD
    subgraph "User Interaction"
        CLI_ARGS["CLI Arguments (url, username, api-key, database, collection, output, etc.)"]
    end

    subgraph "Export Tool (export-tencent-vdb.ts)"
        PARSE_ARGS["parseArgs()"]
        VALIDATE_CONFIG["validateConfig()"]
        VDB_CLIENT["VDBClient (HTTP Requests)"]
        FETCH_COLLECTIONS["fetchCollections()"]
        FETCH_DOCUMENTS["fetchDocuments()"]
        WRITE_FILES["fs.writeFileSync()"]
    end

    subgraph "Tencent_VectorDB"
        VDB_INSTANCE["VDB Instance"]
        VDB_COLLECTIONS["Collections"]
        VDB_DOCUMENTS["Documents"]
    end

    subgraph "Local_Filesystem"
        OUTPUT_DIR["Output Directory"]
        JSONL_FILES["<collection>.jsonl"]
        SCHEMAS_JSON["schemas.json"]
        EXPORT_META_JSON["export-meta.json"]
    end

    CLI_ARGS --> PARSE_ARGS
    PARSE_ARGS --> VALIDATE_CONFIG
    VALIDATE_CONFIG --> VDB_CLIENT
    VDB_CLIENT --> VDB_INSTANCE
    VDB_CLIENT -- "List Collections" --> FETCH_COLLECTIONS
    FETCH_COLLECTIONS --> VDB_COLLECTIONS
    VDB_CLIENT -- "Query Documents" --> FETCH_DOCUMENTS
    FETCH_DOCUMENTS --> VDB_DOCUMENTS
    FETCH_DOCUMENTS --> WRITE_FILES
    WRITE_FILES --> OUTPUT_DIR
    OUTPUT_DIR --> JSONL_FILES
    OUTPUT_DIR --> SCHEMAS_JSON
    OUTPUT_DIR --> EXPORT_META_JSON
```
**Sources:** [MemoryCore/scripts/export-tencent-vdb/export-tencent-vdb.ts:30-228](), [MemoryCore/scripts/export-tencent-vdb/export-tencent-vdb.ts:234-236]().

### Opik Skill Migration (import-opik-to-memory-skill-py)
This Python-based tool is designed to import Opik traces into Memory Core as skills. It is notable for using only Python standard libraries, making it dependency-free [MemoryCore/scripts/import-opik-to-memory-skill-py/README.md:2]().

**Key Features:**
*   **Three Subcommands**: `list-projects` (lists Opik projects), `fetch` (pulls data from Opik and aggregates into local JSON files), and `import` (ingests local session files into Memory Core) [MemoryCore/scripts/import-opik-to-memory-skill-py/README.md:6-9]().
*   **Separation of Concerns**: `fetch` and `import` are separated, allowing Opik to be disconnected after fetching and enabling resumable imports [MemoryCore/scripts/import-opik-to-memory-skill-py/README.md:11-12]().
*   **Rate Limiting and Concurrency**: Implements `turn-gap-ms` for sequential processing within a session and `concurrency` for parallel processing of different sessions [MemoryCore/scripts/import-opik-to-memory-skill-py/README.md:140-141](). Opik requests are globally rate-limited [MemoryCore/scripts/import-opik-to-memory-skill-py/README.md:152]().
*   **Resumable Import**: The `import` subcommand supports resume functionality, skipping already processed sessions [MemoryCore/scripts/import-opik-to-memory-skill-py/README.md:21]().
*   **Environment Variable for Secrets**: API keys are exclusively read from environment variables for security [MemoryCore/scripts/import-opik-to-memory-skill-py/README.md:34-35]().
*   **Skill Extraction Trigger**: The tool pushes data to `/v3/skill/conversation/add`, which triggers the skill extraction pipeline in Memory Core [MemoryCore/scripts/import-opik-to-memory-skill-py/README.md:163]().

**Opik Skill Import Data Flow**
```mermaid
graph TD
    subgraph "Opik Source"
        OPIK_API_SKILL["Opik REST API"]
    end

    subgraph "Python Tool (import_opik.py)"
        LIST_PROJECTS["list-projects"]
        FETCH_CMD["fetch Command"]
        IMPORT_CMD["import Command"]
        LOCAL_SESSION_FILES["Local Session JSON Files"]
        STATE_FILE["Import State File (.import-state.json)"]
    end

    subgraph "Memory Core Gateway"
        SKILL_CONV_ADD["POST /v3/skill/conversation/add"]
        SKILL_EXTRACTION["Skill Extraction Pipeline"]
    end

    OPIK_API_SKILL -- "Query Projects" --> LIST_PROJECTS
    OPIK_API_SKILL -- "Query Traces (rate-limited)" --> FETCH_CMD
    FETCH_CMD --> LOCAL_SESSION_FILES
    LOCAL_SESSION_FILES -- "Read Sessions" --> IMPORT_CMD
    IMPORT_CMD -- "POST /v3/skill/conversation/add (concurrency, turn-gap)" --> SKILL_CONV_ADD
    SKILL_CONV_ADD --> SKILL_EXTRACTION
    IMPORT_CMD -- "Update Progress" --> STATE_FILE
```
**Sources:** [MemoryCore/scripts/import-opik-to-memory-skill-py/README.md:1-24](), [MemoryCore/scripts/import-opik-to-memory-skill-py/README.md:148-167]().

---

## CLI Module Structure (`src/cli/`)

The CLI module is organized to decouple command definitions from the core logic.

| File | Role |
| :--- | :--- |
| `index.ts` | Entry point for the `memory-tdai` namespace; exports `registerMemoryTdaiCli` [MemoryCore/src/cli/index.ts:54-60](). |
| `commands/seed.ts` | Defines the `seed` subcommand, parameter parsing, and interactive prompts [MemoryCore/src/cli/commands/seed.ts:25-54](). |
| `README.md` | Comprehensive documentation for CLI usage and input formats [MemoryCore/src/cli/README.md:1-174](). |
| `bin/read-local-memory.mjs` | Launcher for the `read-local-memory` inspection tool [MemoryCore/bin/read-local-memory.mjs:1-21](). |
| `bin/seed-v2.mjs` | Launcher for historical gateway-based imports [MemoryCore/bin/seed-v2.mjs:1-38](). |
| `bin/export-tencent-vdb.mjs` | Launcher for the Tencent VectorDB export tool [MemoryCore/bin/export-tencent-vdb.mjs:1-20](). |
| `scripts/import-opik-to-memory-core/` | Tool for migrating observability traces from Opik to MemoryCore [MemoryCore/scripts/import-opik-to-memory-core/index.ts:1-72](). |
| `scripts/import-opik-to-memory-skill-py/` | Python tool for migrating Opik traces to Memory Core skills [MemoryCore/scripts/import-opik-to-memory-skill-py/README.md:1-2]().

### Infrastructure: SeedCliContext
The CLI commands utilize a `SeedCliContext` [MemoryCore/src/cli/index.ts:24-38]() which provides:
*   `config`: The host application's configuration.
*   `pluginConfig`: The specific memory-tdai configuration.
*   `stateDir`: The root directory for data persistence.
*   `logger`: A standard logging interface.

**Sources:** [MemoryCore/src/cli/index.ts:1-60](), [MemoryCore/src/cli/commands/seed.ts:1-20](), [MemoryCore/scripts/import-opik-to-memory-core/README.md:1-20](), [MemoryCore/bin/export-tencent-vdb.mjs:1-20](), [MemoryCore/scripts/import-opik-to-memory-skill-py/README.md:1-2]().

---

# Page: Data Migration

# Data Migration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MemoryCore/bin/migrate-sqlite-to-tcvdb.mjs](MemoryCore/bin/migrate-sqlite-to-tcvdb.mjs)
- [MemoryCore/scripts/migrate-sqlite-to-tcvdb/README.md](MemoryCore/scripts/migrate-sqlite-to-tcvdb/README.md)
- [MemoryCore/scripts/migrate-sqlite-to-tcvdb/cli-entry.ts](MemoryCore/scripts/migrate-sqlite-to-tcvdb/cli-entry.ts)
- [MemoryCore/scripts/migrate-sqlite-to-tcvdb/config-write.ts](MemoryCore/scripts/migrate-sqlite-to-tcvdb/config-write.ts)
- [MemoryCore/scripts/migrate-sqlite-to-tcvdb/manifest-write.ts](MemoryCore/scripts/migrate-sqlite-to-tcvdb/manifest-write.ts)
- [MemoryCore/scripts/migrate-sqlite-to-tcvdb/sqlite-to-tcvdb.ts](MemoryCore/scripts/migrate-sqlite-to-tcvdb/sqlite-to-tcvdb.ts)
- [MemoryCore/scripts/migrate-v2-to-v3/README.md](MemoryCore/scripts/migrate-v2-to-v3/README.md)
- [MemoryCore/scripts/migrate-v2-to-v3/v2-to-v3-migrate.py](MemoryCore/scripts/migrate-v2-to-v3/v2-to-v3-migrate.py)

</details>



The **Data Migration** subsystem provides a robust toolchain for upgrading legacy data schemas and transitioning from local storage to cloud-native backends. This includes the `v2-to-v3` Python utility for structural upgrades and the `migrate-sqlite-to-tcvdb` Node.js toolset for moving data to the **Tencent Cloud Vector Database (TCVDB)**.

## v2 to v3 Schema Upgrade

When upgrading from legacy versions (v1.x or v0.x) to the v3 data format, the database schema and file layout must be transformed to support multi-tenancy and the expanded isolation model.

### Structural Transformations
*   **Database Schema**: Adds mandatory tenant isolation columns (`team_id`, `task_id`, `user_id`, `agent_id`) and `version` tracking to `l1_records` and `l0_conversations` [MemoryCore/scripts/migrate-v2-to-v3/README.md:8-9]().
*   **FTS Rebuild**: Since SQLite FTS5 does not support `ALTER TABLE`, the migration script drops and recreates the `l1_fts` and `l0_fts` virtual tables to include the new isolation fields as unindexed metadata [MemoryCore/scripts/migrate-v2-to-v3/README.md:10-10](), [MemoryCore/scripts/migrate-v2-to-v3/v2-to-v3-migrate.py:121-161]().
*   **Profile Migration**: L2/L3 files (scene blocks, `persona.md`, and `.metadata/`) are moved from the root data directory into scoped profile paths using URL-encoded identifiers (e.g., `profiles/team%3Adefault%7Cagent%3Adefault/`) [MemoryCore/scripts/migrate-v2-to-v3/README.md:11-11]().
*   **New Entities**: Initializes empty tables for `memory_audit`, `skills`, and `skill_fts` to support the v3 Skill system and audit logging [MemoryCore/scripts/migrate-v2-to-v3/v2-to-v3-migrate.py:49-116]().

### Upgrade Execution
The `v2-to-v3-migrate.py` script performs an idempotent migration:
1.  **Defaults**: Applies `default` values for `team_id`, `user_id`, and `agent_id` to all existing records [MemoryCore/scripts/migrate-v2-to-v3/v2-to-v3-migrate.py:39-43]().
2.  **Safe Alter**: Uses `safe_alter` to add columns only if they do not exist, preventing errors during interrupted migrations [MemoryCore/scripts/migrate-v2-to-v3/v2-to-v3-migrate.py:168-178]().
3.  **Validation**: Compares record counts before and after the schema transformation to ensure data integrity [MemoryCore/scripts/migrate-v2-to-v3/v2-to-v3-migrate.py:183-184]().

Sources: [MemoryCore/scripts/migrate-v2-to-v3/README.md:1-13](), [MemoryCore/scripts/migrate-v2-to-v3/v2-to-v3-migrate.py:1-25](), [MemoryCore/scripts/migrate-v2-to-v3/v2-to-v3-migrate.py:49-116]()

---

## SQLite to TCVDB Migration Toolchain

The migration toolchain allows offloading local SQLite/FTS5 memory data to TCVDB for high-concurrency centralized storage.

### Toolchain Architecture

```mermaid
graph TD
    subgraph "Local Environment"
        SQL["sqlite.js (VectorStore)"]
        FS_MAN["manifest.json"]
        FS_CFG["openclaw.json"]
    end

    subgraph "Migration Toolchain (Node.js)"
        CLI["cli-entry.ts"]
        CORE["sqlite-to-tcvdb.ts (runMigrationCli)"]
        CW["config-write.ts"]
        MW["manifest-write.ts"]
    end

    subgraph "Tencent Cloud"
        TCVDB["TcvdbMemoryStore"]
    end

    CLI --> CORE
    CORE -- "Read Records" --> SQL
    CORE -- "Batch Upsert" --> TCVDB
    CORE -- "Update Backend" --> CW
    CORE -- "Update Store Type" --> MW
    CW -- "Patch config" --> FS_CFG
    MW -- "Write store info" --> FS_MAN
```
Sources: [MemoryCore/scripts/migrate-sqlite-to-tcvdb/sqlite-to-tcvdb.ts:1-12](), [MemoryCore/scripts/migrate-sqlite-to-tcvdb/cli-entry.ts:1-12]()

### Core Migration Logic (`sqlite-to-tcvdb.ts`)
The `runMigrationCli` function manages the end-to-step migration process:
*   **Entry Point**: The `migrate-sqlite-to-tcvdb.mjs` script acts as a thin wrapper, importing and executing the compiled `cli-entry.js` [MemoryCore/bin/migrate-sqlite-to-tcvdb.mjs:1-12]().
*   **Layer Granularity**: Users can specify which layers to migrate (`l0`, `l1`, `l2`, `l3`) via the `--layers` flag [MemoryCore/scripts/migrate-sqlite-to-tcvdb/README.md:86-102](), [MemoryCore/scripts/migrate-sqlite-to-tcvdb/sqlite-to-tcvdb.ts:20-20](), [MemoryCore/scripts/migrate-sqlite-to-tcvdb/sqlite-to-tcvdb.ts:184-205]().
*   **Batch Processing**: To optimize throughput, the tool uses `upsertL1Batch` and `upsertL0Batch` (default page size 50) [MemoryCore/scripts/migrate-sqlite-to-tcvdb/sqlite-to-tcvdb.ts:111-125]().
*   **BM25 Integration**: If `bm25Enabled` is true, the tool uses `createBM25Encoder` to generate sparse vectors for TCVDB during the migration process [MemoryCore/scripts/migrate-sqlite-to-tcvdb/sqlite-to-tcvdb.ts:6-6](), [MemoryCore/scripts/migrate-sqlite-to-tcvdb/sqlite-to-tcvdb.ts:48-49]().
*   **CLI Options**: A comprehensive set of CLI arguments allows for detailed control over the migration, including TCVDB connection details, API keys (direct or via environment variable), dry-run mode, and configuration update options [MemoryCore/scripts/migrate-sqlite-to-tcvdb/README.md:193-219]().

Sources: [MemoryCore/scripts/migrate-sqlite-to-tcvdb/README.md:1-224](), [MemoryCore/scripts/migrate-sqlite-to-tcvdb/sqlite-to-tcvdb.ts:35-62](), [MemoryCore/scripts/migrate-sqlite-to-tcvdb/config-write.ts:18-34](), [MemoryCore/scripts/migrate-sqlite-to-tcvdb/manifest-write.ts:10-23]()

### Configuration Updates
*   **`config-write.ts`**: Uses `JSON5` to patch the `openclaw.json` configuration file. It sets `storeBackend` to `"tcvdb"` and injects the necessary TCVDB connection parameters and embedding model info [MemoryCore/scripts/migrate-sqlite-to-tcvdb/config-write.ts:47-64](), [MemoryCore/scripts/migrate-sqlite-to-tcvdb/config-write.ts:102-129](). The `buildMigrationPluginConfigPatch` function constructs the specific configuration object to be merged [MemoryCore/scripts/migrate-sqlite-to-tcvdb/config-write.ts:47-64]().
*   **`manifest-write.ts`**: Updates the local `manifest.json` using `buildStoreInfo` to reflect the new TCVDB backend, ensuring the MemoryCore gateway uses the correct store on restart [MemoryCore/scripts/migrate-sqlite-to-tcvdb/manifest-write.ts:27-44](). It also supports backing up the existing manifest before writing the new one [MemoryCore/scripts/migrate-sqlite-to-tcvdb/manifest-write.ts:53-57]().

Sources: [MemoryCore/scripts/migrate-sqlite-to-tcvdb/config-write.ts:18-34](), [MemoryCore/scripts/migrate-sqlite-to-tcvdb/manifest-write.ts:10-23]()

---

## VDB-Off and Revert Operations

The toolchain is designed for safe, reversible transitions:
*   **Dry Run**: The `--dry-run` flag allows users to see source counts and target configurations without performing any writes to TCVDB [MemoryCore/scripts/migrate-sqlite-to-tcvdb/README.md:24-26](), [MemoryCore/scripts/migrate-sqlite-to-tcvdb/sqlite-to-tcvdb.ts:209-209]().
*   **Backup and Revert**: `manifest-write.ts` creates a `manifest.json.migrate.bak` file before modification [MemoryCore/scripts/migrate-sqlite-to-tcvdb/manifest-write.ts:53-57](). To revert, users can restore this backup to point the service back to local SQLite storage.
*   **Verification**: The tool optionally performs post-migration count verification to ensure all records from the SQLite source were successfully ingested by TCVDB [MemoryCore/scripts/migrate-sqlite-to-tcvdb/sqlite-to-tcvdb.ts:45-45]().

Sources: [MemoryCore/scripts/migrate-sqlite-to-tcvdb/README.md:133-145](), [MemoryCore/scripts/migrate-sqlite-to-tcvdb/manifest-write.ts:25-25]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CONTRIBUTING_CN.md](CONTRIBUTING_CN.md)

</details>



This guide provides technical contributors with the necessary information to develop, build, and test the **TencentDB Agent Memory** project. The codebase is a monorepo containing the memory kernel, management UI, knowledge services, and proxy layers [CONTRIBUTING.md:16-32]().

## Development Workflow

The project leverages modern Node.js features to minimize development friction. Since Node.js 22.16+ natively supports TypeScript type stripping, the development cycle is significantly faster as the services can load source files directly without a heavy pre-compilation step during local iteration [CONTRIBUTING.md:38-40]().

### Local Development Loop
The recommended way to develop is to run the core infrastructure via Docker and then run the specific module you are modifying locally [CONTRIBUTING.md:44-57]().
1.  **Clone and Setup**: Clone the repository and install dependencies using `npm install` or `pnpm install` within the target module directory [CONTRIBUTING.md:49-57]().
2.  **Infrastructure**: Start the full stack using the global images script: `cd deploy/global-images && ./start-all.sh` [CONTRIBUTING.md:51-53]().
3.  **Module Iteration**: Work in the module source (e.g., `MemoryCore/`). Most modules support a `npm run dev` mode for standalone execution [CONTRIBUTING.md:56-57]().

### Code-to-System Mapping
The following diagram bridges the high-level service concepts to their specific directory implementations within the repository.

**Repository Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Kernel["Memory Kernel & Pipeline"]
        UI["Management Control Panel"]
        Knowledge["Wiki & CodeGraph"]
        Proxy["LLM Request Proxy"]
    end

    subgraph "Code Entity Space"
        Kernel --> Kernel_Dir["MemoryCore/"]
        UI --> UI_Dir["MemoryPanel/"]
        Knowledge --> Knowledge_Dir["MemoryKnowledge/"]
        Proxy --> Proxy_Dir["MemoryProxy/"]
        
        SDK["Client SDKs"] --> SDK_Dir["sdk/memory-core/"]
        Deploy["Deployment Scripts"] --> Deploy_Dir["deploy/"]
    end

    Kernel_Dir --> Core_Logic["MemoryCore/src/core/"]
    Kernel_Dir --> Gateway_Logic["MemoryCore/src/gateway/"]
```
**Sources:** [CONTRIBUTING.md:16-32]()

---

## Project Structure and Build

The repository is organized into distinct services that communicate via REST APIs.

*   **MemoryCore**: Contains the gateway and the 4-layer memory pipeline (L0-L3) [CONTRIBUTING.md:20]().
*   **MemoryHub**: A combined deployment of `MemoryPanel` (UI) and `MemoryKnowledge` (Wiki/CodeGraph) [CONTRIBUTING_CN.md:20]().
*   **Build Pipeline**: The project uses `pnpm` workspaces for dependency management and `tsdown`/`tsc` for bundling production artifacts.
*   **API Generation**: API clients are generated using `kubb.config.ts` to ensure type safety between services.

For details, see [Project Structure and Build](#15.1).

**Sources:** [CONTRIBUTING.md:16-32](), [CONTRIBUTING_CN.md:18-28]()

---

## Testing and CI

Quality assurance is enforced through automated GitHub Actions and specialized architectural guardrails.

*   **Test Suite**: Powered by `vitest`, covering unit tests for core logic and integration tests for adapters [CONTRIBUTING.md:66-70]().
*   **CI Pipeline**: Every Pull Request triggers a validation suite including dependency installation, package integrity checks, and architectural isolation guards.
*   **Isolation Guard**: A specific architectural guardrail prevents PRs from violating boundaries, such as unauthorized file system access in sensitive extraction layers.
*   **Size Guard**: Ensures the core package remains under 2048KB to maintain a lightweight footprint for sidecar deployments.

For details, see [Testing and CI](#15.2).

**Sources:** [CONTRIBUTING.md:66-70](), [CONTRIBUTING_CN.md:65-69]()

---

## Benchmarks and Capacity Probes

Performance is a critical aspect of the TencentDB Agent Memory project. Various benchmarking and capacity probing tools are available to measure and optimize the system's performance. These tools help in identifying bottlenecks, validating optimizations, and understanding the system's limits under different loads.

For details, see [Benchmarks and Capacity Probes](#15.3).

**Sources:** None

---

## Contribution Standards

Contributors must adhere to the following standards to ensure code quality and legal compliance:

### CI and Quality Entity Mapping
```mermaid
graph LR
    subgraph "CI Verification"
        Install["Install Deps"]
        Test["npm test"]
        Lint["Style Check"]
    end

    subgraph "Standards"
        CC["Conventional Commits"]
        DCO["DCO Sign-off"]
        PE8["PEP 8 (Python)"]
    end

    subgraph "Requirements"
        Node["Node.js >= 22"]
        Py["Python >= 3.9"]
    end

    Install --> Node
    Install --> Py
    Test --> CC
    Test --> DCO
```

### Commit and PR Guidelines
*   **DCO Requirement**: All commits must be signed off (`git commit -s`) to comply with the Developer Certificate of Origin [CONTRIBUTING.md:123-135]().
*   **Conventional Commits**: Commit messages must follow the `<type>(<scope>): <subject>` format (e.g., `feat(memory-core): add L1 batch insert`) [CONTRIBUTING.md:76-112]().
*   **Branching**: Cut feature branches off `master` or the current `develop_*` branch and submit PRs against the maintainer's designated target [CONTRIBUTING.md:60-74]().
*   **Self-test**: Contributors should complete the self-test checklist in the PR template, verifying changes locally and ensuring no regressions [.github/PULL_REQUEST_TEMPLATE.md:13-16]().

**Sources:** [CONTRIBUTING.md:60-135](), [.github/PULL_REQUEST_TEMPLATE.md:1-18]()

---

# Page: Project Structure and Build

# Project Structure and Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [MemoryCore/.npmignore](MemoryCore/.npmignore)
- [MemoryCore/kubb.config.ts](MemoryCore/kubb.config.ts)
- [MemoryCore/openclaw-plugin/tsconfig.json](MemoryCore/openclaw-plugin/tsconfig.json)
- [MemoryCore/package.json](MemoryCore/package.json)
- [MemoryCore/pnpm-workspace.yaml](MemoryCore/pnpm-workspace.yaml)

</details>



This page details the repository layout of the TencentDB Agent Memory project, the multi-stage build pipeline using `tsdown` and `tsc`, the pnpm workspace configuration, and the development workflow leveraging Node.js native TypeScript capabilities.

## Repository Layout

The project is organized into functional modules that separate the core memory logic from host-specific adapters, management UIs, and knowledge services.

| Directory | Purpose | Key Entities |
| :--- | :--- | :--- |
| `MemoryCore/` | Memory kernel (Gateway, 4-layer pipeline, Skill extraction) | `src/core`, `src/offload`, `src/gateway`, `src/metadata` |
| `MemoryPanel/` | Team memory management console (Web UI) | `src/api`, `src/components` |
| `MemoryKnowledge/` | Knowledge service (Wiki + CodeGraph) | `src/wiki`, `src/code-graph` |
| `MemoryProxy/` | LLM request proxy for coding agents | `src/injectors`, `src/adapters` |
| `sdk/` | Official client SDKs | `sdk/memory-core/typescript`, `sdk/memory-core/python` |
| `deploy/` | Image build & local deploy scripts | `deploy/global-images`, `deploy/dockerhub`, `deploy/panel-knowledge-combined` |
| `scripts/` | Maintenance and installation scripts | `scripts/setup-offload.sh`, `scripts/migrate-sqlite-to-tcvdb.ts` |

**Sources:** [MemoryCore/package.json:7-11]()

## Build Pipeline

The project uses a hybrid build strategy. While the core plugin can run directly from source in supported environments, a build step is provided for distribution and standalone CLI tools.

### Build Scripts in `package.json`

The `npm run build` command triggers parallel tracks:

1.  **`build:plugin`**: Uses `tsdown` to bundle the main plugin entry point into `./dist/index.mjs` [MemoryCore/package.json:19-20]().
2.  **`build:scripts`**: Compiles specialized maintenance tools located in the `scripts/` directory using `tsc`. This includes tools for VDB migration, memory inspection, and data seeding [MemoryCore/package.json:21-30]().
3.  **`prepack`**: Automatically runs the full build suite before publishing to ensure artifacts are up to date [MemoryCore/package.json:22]().

### Kubb API Generation
The repository utilizes `kubb` to maintain sync between the OpenAPI specification and the TypeScript implementation. The configuration in `kubb.config.ts` targets the `team-api-仅memory.yaml` contract [MemoryCore/kubb.config.ts:8-13]() to generate:
*   **TypeScript Types**: Generated into `src/gateway/generated/types.ts` for consistent data structures [MemoryCore/kubb.config.ts:23-28]().
*   **Zod Schemas**: Generated into `src/gateway/generated/schemas.ts` for runtime validation of incoming API requests [MemoryCore/kubb.config.ts:29-37]().

### Build Artifacts and Exports
Standalone binaries are mapped to the `bin/` directory for use as CLI commands:
*   `migrate-sqlite-to-tcvdb`: Migrates local SQLite memory to Tencent Cloud VectorDB [MemoryCore/package.json:8]().
*   `export-tencent-vdb`: Utilities for data extraction from VDB [MemoryCore/package.json:9]().
*   `read-local-memory`: Diagnostic tool to inspect L0/L1/L2 files [MemoryCore/package.json:10]().

**Sources:** [MemoryCore/package.json:1-30](), [MemoryCore/kubb.config.ts:1-38]()

## Development Workflow

### Workspace Management
The project uses **pnpm workspaces** to manage dependencies across the multi-service architecture. The `pnpm-workspace.yaml` allows for controlled builds of complex dependencies like `node-llama-cpp`, `openclaw`, and `mongodb-memory-server` [MemoryCore/pnpm-workspace.yaml:1-9]().

### Native TypeScript Support
The project is optimized for **Node.js >= 22.16.0**, which supports native TypeScript type-stripping [MemoryCore/package.json:98-100](). This allows developers to run and debug the codebase without a manual `tsc` compilation step during development.

### Postinstall Patches
Upon `npm install`, the project automatically runs `scripts/openclaw-after-tool-call-messages.patch.sh` [MemoryCore/package.json:48](). This script applies necessary runtime patches to the host environment (OpenClaw) to enable advanced conversation access hooks required for memory capture.

### `.npmignore` and `.gitignore` Hygiene
The project maintains strict `.npmignore` and `.gitignore` files to ensure that only necessary files are included in published packages and committed to the repository, respectively.

*   **`.npmignore`**: Excludes test files (`*.test.ts`, `__tests__/`), development documentation (`docs/`), build artifacts (`node_modules/`, `*.tgz`), and Python cache files (`*.pyc`, `__pycache__/`) from the published npm package [MemoryCore/.npmignore:1-26]().
*   **`.gitignore`**: Excludes generated files, build outputs, runtime data, and local development artifacts from version control. This includes `node_modules/`, `dist/`, `workspace/`, `.env` files, test caches, Python caches, SDK build outputs, Vitest caches, generated configuration files, log files, and local development databases (`data/skills.db`, `data/tdai-memory.db`, `data/knowledge.db`) [.gitignore:1-141]().

**Sources:** [MemoryCore/package.json:48](), [MemoryCore/pnpm-workspace.yaml:1-9](), [MemoryCore/.npmignore:1-26](), [.gitignore:1-141](), [MemoryCore/package.json:98-100]()

## Service Architecture Mapping

The following diagram maps the four-service architecture to their respective code locations and responsibilities.

**Title: Four-Service Architecture to Code Mapping**
```mermaid
graph TD
    subgraph "Control_Plane"
        MP["MemoryPanel_UI"] --- MP_SRC["MemoryPanel/src/"]
    end

    subgraph "Data_Plane"
        MC["MemoryCore_Kernel"] --- MC_SRC["MemoryCore/src/core/"]
        MK["MemoryKnowledge_Wiki"] --- MK_SRC["MemoryKnowledge/src/"]
    end

    subgraph "Ingress_Layer"
        PX["MemoryProxy_LLM_Proxy"] --- PX_SRC["MemoryProxy/src/"]
    end

    PX -- "Injects_Context" --> MC
    MP -- "Manages" --> MC
    MC -- "Retrieves" --> MK
```
**Sources:** [MemoryCore/package.json:4-5]()

## Build and Execution Flow

The following diagram bridges the natural language build process to the code entities and tools involved.

**Title: Build Pipeline and Tools**
```mermaid
graph LR
    subgraph "Source_Files"
        TS[".ts_Source"]
        YAML["team-api-仅memory.yaml"]
    end

    subgraph "Build_Tools"
        KUBB["kubb.config.ts"]
        TSD["tsdown"]
        TSC["tsc_scripts"]
    end

    subgraph "Output_Artifacts"
        GEN["src/gateway/generated/"]
        DIST["dist/index.mjs"]
        BIN["bin/*.mjs"]
    end

    YAML -- "input" --> KUBB
    KUBB -- "generates" --> GEN
    TS -- "bundle" --> TSD
    TSD -- "output" --> DIST
    TS -- "compile" --> TSC
    TSC -- "output" --> BIN
```
**Sources:** [MemoryCore/package.json:18-30](), [MemoryCore/kubb.config.ts:6-18]()

## Project Isolation and Metadata

The metadata subsystem handles identity and isolation across the services, ensuring that data is correctly partitioned by team and agent.

| Layer | Implementation | Purpose |
| :--- | :--- | :--- |
| **Metadata** | `MemoryCore/src/metadata` | Defines core entities for multi-tenancy. |
| **API Contract** | `team-api-仅memory.yaml` | Defines `IdFields` (team_id, agent_id, user_id, task_id) for service-mode identity isolation [MemoryCore/kubb.config.ts:9-12](). |
| **Gateway** | `MemoryCore/src/gateway` | Implements the REST interface for external service communication using generated types [MemoryCore/kubb.config.ts:15]().

**Sources:** [MemoryCore/kubb.config.ts:9-12]()

---

# Page: Testing and CI

# Testing and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/ISSUE_TEMPLATE/question.yml](.github/ISSUE_TEMPLATE/question.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/pr-ci.yml](.github/workflows/pr-ci.yml)
- [MemoryCore/pi-plugin/vitest.config.ts](MemoryCore/pi-plugin/vitest.config.ts)
- [MemoryCore/scripts/ci/check-skill-queue-isolation.sh](MemoryCore/scripts/ci/check-skill-queue-isolation.sh)

</details>



This page documents the testing infrastructure, continuous integration (CI) workflows, and diagnostic tools used to ensure the reliability of the TencentDB Agent Memory system across its Node.js and Python components.

## Overview

The testing strategy for TencentDB Agent Memory is divided into three layers:
1.  **Unit Testing**: Focused on critical utilities like time management, token counting, and memory extraction logic.
2.  **Integration & Recovery Testing**: Validating the lifecycle of the Hermes Gateway, including process supervision, crash recovery, and shutdown leak prevention.
3.  **CI/CD Pipeline & Architectural Guardrails**: Automated validation of package integrity, size constraints, and strict module isolation enforced on every Pull Request.

## 1. Unit Testing

Unit tests are implemented using Vitest, a fast unit test framework. For the `pi-plugin` module, the configuration is defined in `MemoryCore/pi-plugin/vitest.config.ts` [MemoryCore/pi-plugin/vitest.config.ts:1-8](). This configuration specifies that tests should run in a Node.js environment and include files matching the pattern `__tests__/**/*.test.ts` [MemoryCore/pi-plugin/vitest.config.ts:5-6]().

**Title: Vitest Configuration for pi-plugin**
```mermaid
graph TD
    A[MemoryCore/pi-plugin/vitest.config.ts] --> B{Vitest Configuration}
    B --> C[test.environment: "node"]
    B --> D[test.include: ["__tests__/**/*.test.ts"]]
```
Sources: [MemoryCore/pi-plugin/vitest.config.ts:1-8]()

## 2. Continuous Integration (PR CI)

The repository uses GitHub Actions ([.github/workflows/pr-ci.yml:1-6]()) to validate every Pull Request targeting the `main` branch. The workflow is designed to fail fast if core package constraints or architectural boundaries are violated.

### CI Job Matrix
| Job | Purpose | Key Commands |
| :--- | :--- | :--- |
| **Install** | Caches `node_modules` for subsequent jobs. | `npm install --ignore-scripts` [.github/workflows/pr-ci.yml:37-38]() |
| **Pack** | Validates that the project can be packaged as a `.tgz`. | `npm pack` [.github/workflows/pr-ci.yml:60-61]() |
| **Manifest** | Validates `openclaw.plugin.json` and `package.json` metadata. | `node -e "JSON.parse(...)"` [.github/workflows/pr-ci.yml:82-95]() |
| **Size Guard** | Ensures the package size does not exceed 2MB. | `stat -c%s` [.github/workflows/pr-ci.yml:124-139]() |
| **Isolation** | Enforces architectural "red lines" for Skill and Memory modules. | `check-skill-queue-isolation.sh` [.github/workflows/pr-ci.yml:145-158]() |

### Package Size Guard
To prevent bloated distributions, the `size` job enforces a **2048 KB (2MB)** limit on the generated `.tgz` artifact [.github/workflows/pr-ci.yml:128-133](). If the limit is exceeded, the CI fails, prompting developers to check for accidentally included large files (e.g., local database files or logs).

### Skill Queue Isolation Guard
The `isolation` job executes `check-skill-queue-isolation.sh` to enforce strict boundaries between the Skill module and the core Memory pipeline [.github/workflows/pr-ci.yml:158-158](). This script defines several "red lines" to prevent unintended dependencies or modifications [MemoryCore/scripts/ci/check-skill-queue-isolation.sh:5-15]().

*   **Forbidden Files**: Direct modification of core state types (`src/core/state/types.ts`), the local backend (`src/core/state/local-backend.ts`), or the pipeline worker (`src/services/pipeline-worker.ts`) is blocked [MemoryCore/scripts/ci/check-skill-queue-isolation.sh:83-88]().
*   **Redis Isolation**: Modifications to `src/integrations/redis/` are prohibited to protect the memory backend, while `src/integrations/redis-skill/` remains accessible [MemoryCore/scripts/ci/check-skill-queue-isolation.sh:96-105]().
*   **Import Restrictions**: The Skill module (`src/core/skill/**`) is prohibited from directly importing `node:fs`, `fs`, or `fs/promises`. It must use the `StorageAdapter` abstraction to ensure cross-platform compatibility and maintainable I/O [MemoryCore/scripts/ci/check-skill-queue-isolation.sh:107-121](). The script checks for these imports in changed `.ts` files within the `src/core/skill/` directory, excluding test files [MemoryCore/scripts/ci/check-skill-queue-isolation.sh:108-110]().

**Title: Skill Queue Isolation Guard Logic**
```mermaid
graph TD
    A[PR Trigger] --> B{CI Workflow}
    B --> C[Isolation Job]
    C --> D[Run check-skill-queue-isolation.sh]

    D --> E{Get Changed Files (git diff)}
    E --> F{Check Forbidden Files}
    F -- "Violation: src/core/state/types.ts, etc." --> G[Add Violation]

    E --> H{Check Redis Integration Directory}
    H -- "Violation: src/integrations/redis/* (excluding redis-skill)" --> G

    E --> I{Check Skill Module FS Imports}
    I -- "Violation: src/core/skill/**/*.ts imports 'fs' or 'node:fs'" --> G

    G --> J{Report Violations}
    J -- "Violations Found" --> K[CI Fail (exit 1)]
    J -- "No Violations" --> L[CI Pass (exit 0)]
```
Sources: [.github/workflows/pr-ci.yml:1-159](), [MemoryCore/scripts/ci/check-skill-queue-isolation.sh:1-139]()

## 3. Hermes Plugin Recovery and Leak Testing

Because the Hermes plugin operates as a process supervisor for the Node.js Gateway, specific tests verify process management and lifecycle reliability.

### Gateway Shutdown Leak Test
This test ensures that when the Hermes provider is shut down, the underlying Gateway process is also terminated via SIGTERM, preventing "orphan" processes that could lead to stale configuration reuse or port exhaustion.

### Self-Healing & Recovery
The recovery suite verifies the "Watchdog" mechanism, ensuring the Gateway is resurrected if it crashes, even if no active request is currently being processed.

### Process Supervision Flow
The following diagram illustrates the interaction between the Python `MemoryTencentdbProvider` and the Node.js `GatewayServer` during a recovery cycle.

**Title: Gateway Recovery and Supervision**
```mermaid
sequenceDiagram
    participant P as "MemoryTencentdbProvider (Python)"
    participant S as "GatewaySupervisor"
    participant W as "WatchdogThread"
    participant G as "GatewayServer (Node.js)"

    P->>S: "initialize()"
    S->>G: "Popen(node src/gateway/server.ts)"
    Note over G: Gateway Starts on 127.0.0.1:8420
    
    loop Every 10s
        W->>S: "is_running() check"
        alt Gateway Process Dead
            W->>S: "ensure_running()"
            S->>G: "Restart Subprocess"
        else Gateway Unhealthy (500)
            W->>S: "ensure_running()"
            S->>G: "Kill and Restart"
        end
    end

    P->>S: "shutdown()"
    S->>G: "SIGTERM"
    Note over G: Finalizing Logs and DB Connections
```
Sources: [.github/workflows/pr-ci.yml:1-159]() (Logic context)

## 4. Diagnostic Export and Bug Reporting

For production issues, the system provides structured ways to collect logs and report problems while protecting user privacy.

### Diagnostic Export Workflow
The diagnostic infrastructure automates the collection of field data for debugging.

1.  **Environment Check**: Probes for the OpenClaw working directory, prioritizing state directories.
2.  **Redaction**: Automatically strips sensitive fields from configuration files.
    *   Fields like `apiKey`, `token`, `password`, and `secret` are targeted for redaction.
    *   Top-level blocks for models and secrets are typically scrubbed.
3.  **Data Packaging**: Aggregates L0 (conversations), L1 (records), L2 (scenes), and L3 (persona) data into a timestamped package.

### Diagnostic Data Mapping
The diagram below shows how the diagnostic process aggregates data from various system layers and applies the redaction logic.

**Title: Diagnostic Data Aggregation**
```mermaid
graph TD
    subgraph "Host_Environment"
        ENV["env-info.txt"]
        LOGS["logs/ (gateway.log, config-audit.jsonl)"]
    end

    subgraph "Memory_Data_Layers"
        L0["L0: conversations/ (Daily JSONL)"]
        L1["L1: records/ (Daily JSONL)"]
        L2["L2: scene_blocks/ (*.md)"]
        L3["L3: persona.md"]
        DB["vectors.db (SQLite FTS5)"]
        META[".metadata/ (checkpoint, scene_index)"]
    end

    subgraph "Configuration_Redaction"
        OC_JSON["openclaw.plugin.json"]
        REDACT["Redaction_Logic (redact API Keys/Secrets)"]
    end

    SCRIPT["Diagnostic_Exporter"]

    SCRIPT --> ENV
    SCRIPT --> LOGS
    SCRIPT --> L0
    SCRIPT --> L1
    SCRIPT --> L2
    SCRIPT --> L3
    SCRIPT --> DB
    SCRIPT --> META
    SCRIPT --> REDACT
    REDACT --> OC_JSON

    SCRIPT --> TAR["diagnostic-TIMESTAMP.tar.gz"]
```

### Bug and Feature Management
The project uses structured GitHub Issue templates to streamline reporting:
*   **Bug Reports**: Requires versioning for both OpenClaw and the plugin, OS details, and reproduction steps [.github/ISSUE_TEMPLATE/bug_report.yml:1-84]().
*   **Feature Requests**: Focused on the problem being solved and proposed solutions [.github/ISSUE_TEMPLATE/feature_request.yml:1-42]().
*   **Questions**: For usage consultation and integration support [.github/ISSUE_TEMPLATE/question.yml:1-37]().

Users are encouraged to include self-test results and check the checklist provided in the Pull Request template when contributing code [.github/PULL_REQUEST_TEMPLATE.md:13-16]().

**Sources**: [.github/workflows/pr-ci.yml:1-159](), [.github/ISSUE_TEMPLATE/bug_report.yml:1-84](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-42](), [.github/ISSUE_TEMPLATE/question.yml:1-37](), [.github/PULL_REQUEST_TEMPLATE.md:1-18]()

---

# Page: Benchmarks and Capacity Probes

# 15.3. Benchmarks and Capacity Probes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MemoryCore/scripts/bench-checkpoint-lock.ts](MemoryCore/scripts/bench-checkpoint-lock.ts)
- [MemoryCore/scripts/bench-l0-mongo/bench.ts](MemoryCore/scripts/bench-l0-mongo/bench.ts)
- [MemoryCore/scripts/bench-l0-mongo/build-compare.mjs](MemoryCore/scripts/bench-l0-mongo/build-compare.mjs)
- [MemoryCore/scripts/bench-l0-mongo/compare-8c32g.html](MemoryCore/scripts/bench-l0-mongo/compare-8c32g.html)
- [MemoryCore/scripts/bench-l0-mongo/generate.ts](MemoryCore/scripts/bench-l0-mongo/generate.ts)
- [MemoryCore/scripts/bench-l0-mongo/index.html](MemoryCore/scripts/bench-l0-mongo/index.html)
- [MemoryCore/scripts/bench-l0-mongo/insert.ts](MemoryCore/scripts/bench-l0-mongo/insert.ts)
- [MemoryCore/scripts/bench-l0-mongo/merge-reports.mjs](MemoryCore/scripts/bench-l0-mongo/merge-reports.mjs)
- [MemoryCore/scripts/bench-l0-mongo/metrics.ts](MemoryCore/scripts/bench-l0-mongo/metrics.ts)
- [MemoryCore/scripts/bench-l0-mongo/parse-qps-log.mjs](MemoryCore/scripts/bench-l0-mongo/parse-qps-log.mjs)
- [MemoryCore/scripts/bench-l0-mongo/probe-ceiling.ts](MemoryCore/scripts/bench-l0-mongo/probe-ceiling.ts)
- [MemoryCore/scripts/bench-l0-mongo/probe-query-ceiling.ts](MemoryCore/scripts/bench-l0-mongo/probe-query-ceiling.ts)
- [MemoryCore/scripts/bench-l0-mongo/query.ts](MemoryCore/scripts/bench-l0-mongo/query.ts)
- [MemoryCore/scripts/bench-l0-mongo/report.ts](MemoryCore/scripts/bench-l0-mongo/report.ts)
- [MemoryCore/scripts/bench-l0-mongo/view-report.html](MemoryCore/scripts/bench-l0-mongo/view-report.html)
- [MemoryCore/scripts/cleanup-vdb-test-dbs.ts](MemoryCore/scripts/cleanup-vdb-test-dbs.ts)
- [MemoryCore/scripts/e2e-memory-prompt-vdb-cos.ts](MemoryCore/scripts/e2e-memory-prompt-vdb-cos.ts)
- [MemoryCore/scripts/measure-mongo-fts-latency.ts](MemoryCore/scripts/measure-mongo-fts-latency.ts)
- [MemoryCore/scripts/probe-vdb-capacity.ts](MemoryCore/scripts/probe-vdb-capacity.ts)
- [MemoryCore/scripts/probe-vdb-reclaimable.ts](MemoryCore/scripts/probe-vdb-reclaimable.ts)

</details>



This page details the performance tooling available within the TencentDB Agent Memory codebase. These scripts are crucial for understanding the system's performance characteristics, identifying bottlenecks, and probing capacity limits under various conditions. The tools cover L0 MongoDB operations, checkpoint locking, full-text search latency, and Tencent VectorDB (TCVDB) capacity and reclaimable space.

## L0 MongoDB Benchmarking (`scripts/bench-l0-mongo`)

The `scripts/bench-l0-mongo` directory contains a suite of tools for benchmarking the L0 layer's interaction with MongoDB. This includes generating synthetic L0 documents, inserting them at various batch sizes and concurrency levels, querying them, collecting metrics, and generating HTML reports.

The benchmarking process is divided into two main phases:
*   **Phase A (write-1m)**: Focuses on writing a smaller number of documents (e.g., 1 million) to assess throughput with different batch sizes.
*   **Phase B (write-100m)**: Involves writing a large number of documents (e.g., 100 million) to evaluate sustained throughput and query performance at scale.

The `bench.ts` script [MemoryCore/scripts/bench-l0-mongo/bench.ts:1-613]() orchestrates these phases.

### Document Generation (`generate.ts`)

The `generate.ts` script [MemoryCore/scripts/bench-l0-mongo/generate.ts:1-241]() is responsible for creating synthetic L0 documents that mimic production data.

Key design points for document generation include:
*   `_id` generation: Uses `msg-` followed by a full UUID (hyphens stripped) to match production `_id` format and avoid collisions [MemoryCore/scripts/bench-l0-mongo/generate.ts:23-25]().
*   Precomputed `tokens`: Full-text search (FTS) tokens are precomputed once per template into a pool. This ensures that the benchmark measures MongoDB and network performance, not tokenization cost [MemoryCore/scripts/bench-l0-mongo/generate.ts:8-11]().
*   Isolation dimensions: `team`, `user`, and `agent` IDs, along with `session_key`s, are spread across pools to simulate realistic queries that hit indexes [MemoryCore/scripts/bench-l0-mongo/generate.ts:12-14]().
*   Lazy generation: The `makeDoc(globalIndex, ctx)` function [MemoryCore/scripts/bench-l0-mongo/generate.ts:15-16]() is pure and cheap, allowing workers to generate documents on demand without materializing all 100 million documents in memory.

The `buildTemplatePool` function [MemoryCore/scripts/bench-l0-mongo/generate.ts:141-149]() creates a pool of distinct but overlapping templates with precomputed tokens, mixing Chinese and English sentences for realistic BM25 scoring. The `buildIsolationPools` function [MemoryCore/scripts/bench-l0-mongo/generate.ts:157-161]() generates isolation IDs for teams, users, and agents.

#### Document Generation Flow

```mermaid
graph TD
    A[Start Document Generation] --> B{buildTemplatePool(size)}
    B --> C[Create Template Pool]
    C --> D{tokenizeForFts(text)}
    D --> E[Precompute Tokens for each Template]
    E --> F[Template Pool (text, tokens)]
    F --> G{buildIsolationPools(teams, users, agents)}
    G --> H[Create Isolation Pools (teams, users, agents)]
    H --> I[GenContext Object]
    I --> J{makeDoc(globalIndex, GenContext)}
    J --> K[Generate L0Doc on demand]
    K --> L[Return L0Doc]

    style A fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
```
**Figure 15.3.1: Document Generation Flow**

Sources:
* [MemoryCore/scripts/bench-l0-mongo/generate.ts:1-241]()

### Insert Benchmarking (`insert.ts`)

The `insert.ts` script [MemoryCore/scripts/bench-l0-mongo/insert.ts:1-208]() handles concurrent batched writes to MongoDB. It uses a fixed pool of workers to pull batch slots and execute `insertMany` operations.

Key features:
*   **Concurrency**: Workers pull batch slots from a shared cursor, with each `insertMany` call contributing a latency sample [MemoryCore/scripts/bench-l0-mongo/insert.ts:5-8]().
*   **Lazy Document Generation**: Documents are generated just before insertion to conserve memory, especially for large datasets [MemoryCore/scripts/bench-l0-mongo/insert.ts:10-11]().
*   **Throughput Sampling**: The script can emit throughput samples at regular intervals (`sampleEveryMs`) to track live QPS and generate time-series data [MemoryCore/scripts/bench-l0-mongo/insert.ts:131-154]().
*   **Stall Accounting**: It explicitly tracks "write stalls" by identifying slow batches (latency exceeding a threshold) and zero-throughput windows, providing critical metrics for diagnosing performance issues [MemoryCore/scripts/bench-l0-mongo/insert.ts:30-55]().

The `runInsert` function [MemoryCore/scripts/bench-l0-mongo/insert.ts:117-208]() orchestrates the insertion process, managing workers, collecting latencies, and reporting errors.

#### Insert Benchmarking Flow

```mermaid
graph TD
    A[Start runInsert(params)] --> B{Initialize Latency Array, Counters}
    B --> C{Start Throughput Sampler (if enabled)}
    C --> D[Worker Loop (concurrency)]
    D --> E{Get next batch start index}
    E{Get next batch start index} -- If index >= totalDocs --> F[Worker Done]
    E --> G[Generate Docs for batch (gen function)]
    G --> H[Record Start Time (t0)]
    H --> I{coll.insertMany(docs)}
    I -- Success --> J[Record End Time, Add latency to array]
    I -- Error --> K[Increment Error Count, Log Warning]
    J --> L[Increment Done Docs Count]
    L --> M{Check Progress Threshold}
    M -- Yes --> N[Call onProgress Callback]
    N --> D
    K --> L
    F --> O[All Workers Done]
    O --> P[Stop Sampler]
    P --> Q[Calculate Latency Stats (latencyStats)]
    Q --> R[Summarize Stalls (summarizeStalls)]
    R --> S[Return InsertResult]

    style A fill:#ace,stroke:#333,stroke-width:2px
    style S fill:#ace,stroke:#333,stroke-width:2px
```
**Figure 15.3.2: Insert Benchmarking Flow**

Sources:
* [MemoryCore/scripts/bench-l0-mongo/insert.ts:1-208]()

### Query Benchmarking (`query.ts`)

The `query.ts` script is responsible for executing various types of queries against the L0 MongoDB collection and measuring their performance. It supports different query types, including `fts` (full-text search), `exact` (exact match on `session_key`), and `prefix` (prefix match on `session_key`).

Key aspects:
*   **Query Targets**: Queries are generated based on the `GenContext` to ensure they hit existing data and indexes.
*   **Concurrency**: Similar to inserts, queries can be run concurrently to assess the system's read capacity.
*   **FTS Visibility**: The script includes logic to wait for the `$search` index to become queryable before running FTS benchmarks, ensuring accurate measurements [MemoryCore/scripts/bench-l0-mongo/query.ts:1-190]().

### Metrics and Reporting (`metrics.ts`, `report.ts`, `view-report.html`, `build-compare.mjs`, `compare-8c32g.html`, `merge-reports.mjs`, `parse-qps-log.mjs`)

The benchmarking suite includes robust mechanisms for collecting, analyzing, and visualizing performance metrics.

*   **`metrics.ts`** [MemoryCore/scripts/bench-l0-mongo/metrics.ts:1-58](): Provides utility functions for calculating latency statistics (p50, p90, p95, p99, p999, max, mean) and throughput (operations per second). It uses the "nearest-rank" method for percentiles.
*   **`report.ts`**: Aggregates the results from the insert and query phases into a structured JSON report.
*   **`view-report.html`**: An HTML viewer for the generated JSON reports, providing interactive charts and tables to visualize throughput, latency, and stall statistics.
*   **`build-compare.mjs`** [MemoryCore/scripts/bench-l0-mongo/build-compare.mjs:1-339]() and **`compare-8c32g.html`** [MemoryCore/scripts/bench-l0-mongo/bench-l0-mongo/compare-8c32g.html:1-264](): These scripts are used to build and display a comparison page for different benchmark runs, particularly useful for analyzing the impact of configuration changes (e.g., `w:1` vs. `w:majority` write concern).
*   **`merge-reports.mjs`** [MemoryCore/scripts/bench-l0-mongo/merge-reports.mjs:1-95](): Used to combine results from interrupted benchmark runs, stitching together throughput curves from multiple sessions into a single coherent report.
*   **`parse-qps-log.mjs`** [MemoryCore/scripts/bench-l0-mongo/parse-qps-log.mjs:1-154](): Can reconstruct a benchmark report JSON from raw log files, useful for recovering data from runs that were interrupted before a report could be saved.

### Ceiling Probes (`probe-ceiling.ts`, `probe-query-ceiling.ts`)

These scripts are designed to find the maximum sustainable throughput (QPS ceiling) for both writes and reads, separating the network RTT component from the server-side processing cost.

*   **`probe-ceiling.ts`** [MemoryCore/scripts/bench-l0-mongo/probe-ceiling.ts:1-210]():
    *   **Serial Write Latency Floor**: Measures the latency of a single serial write (`concurrency=1`, `batch=1`) to determine the minimum per-operation latency, which is heavily influenced by network RTT [MemoryCore/scripts/bench-l0-mongo/probe-ceiling.ts:10-13]().
    *   **Concurrency Sweep**: Runs inserts with fixed batch sizes across a range of concurrency levels to identify the point at which the server saturates and aggregate QPS plateaus [MemoryCore/scripts/bench-l0-mongo/probe-ceiling.ts:14-17]().
    *   **Index Gate**: Before running the sweep, it drops the database, submits the `$search` index, and polls until the index is queryable, logging the "create → queryable" time [MemoryCore/scripts/bench-l0-mongo/probe-ceiling.ts:21-26](). The `waitForSearchReady` function [MemoryCore/scripts/bench-l0-mongo/probe-ceiling.ts:46-75]() handles this polling.
*   **`probe-query-ceiling.ts`** [MemoryCore/scripts/bench-l0-mongo/probe-query-ceiling.ts:1-167]():
    *   **Read-side Counterpart**: Similar to `probe-ceiling.ts`, but for read operations. It runs read-only queries against an existing collection.
    *   **RTT Amortization**: Demonstrates how increasing concurrency amortizes the fixed RTT, allowing the aggregate QPS to climb until the server's read capacity is reached [MemoryCore/scripts/bench-l0-mongo/probe-query-ceiling.ts:6-11]().
    *   **`maxPoolSize`**: Emphasizes the importance of configuring `maxPoolSize` in the MongoDB URI to prevent connection pool queuing from becoming a bottleneck [MemoryCore/scripts/bench-l0-mongo/probe-query-ceiling.ts:14-16]().

## Checkpoint Lock Benchmarking (`bench-checkpoint-lock.ts`)

The `bench-checkpoint-lock.ts` script [MemoryCore/scripts/bench-checkpoint-lock.ts:1-212]() is designed to quantify the write throughput of the `CheckpointManager` after a distributed lock has been added to its `mutate` operations. This helps determine the QPS capacity and potential bottlenecks in the L1 pipeline.

The script uses the real `CheckpointManager` and can be configured to use a real Redis lock (via `REDIS_HOST`, `REDIS_PORT`, `REDIS_PASSWORD` environment variables) or an in-process lock if Redis is not configured [MemoryCore/scripts/bench-checkpoint-lock.ts:6-10]().

The `bench` function [MemoryCore/scripts/bench-checkpoint-lock.ts:85-135]() simulates `markL1ExtractionComplete` calls concurrently. It measures latency for each operation and calculates QPS, p50, p95, and p99 percentiles. It also supports preloading a specified number of sessions to test the impact of existing checkpoint file size on throughput [MemoryCore/scripts/bench-checkpoint-lock.ts:99-102]().

The `main` function [MemoryCore/scripts/bench-checkpoint-lock.ts:154-210]() runs two main test scenarios:
1.  **Concurrency Gradient**: Varies the number of concurrent workers (e.g., 1, 10, 30, 60, 120) to observe throughput and latency under increasing lock contention [MemoryCore/scripts/bench-checkpoint-lock.ts:173-182]().
2.  **File Size Gradient**: Preloads different numbers of sessions (e.g., 0, 500, 2000, 5000) to assess the impact of `runner_states` file growth on single `mutate` operation performance [MemoryCore/scripts/bench-checkpoint-lock.ts:186-195]().

### Checkpoint Lock Benchmarking Flow

```mermaid
graph TD
    A[Start bench-checkpoint-lock.ts] --> B{Parse CLI Arguments (sessions, concurrency)}
    B --> C{Create Redis Lock (if REDIS_HOST set) or In-Process Lock}
    C --> D[Run Concurrency Gradient Benchmarks]
    D --> E{For each concurrency level (c)}
    E --> F[Create temporary directory]
    F --> G[Initialize CheckpointManager with lock]
    G --> H[Preload sessions (if any)]
    H --> I[Start concurrent worker loops]
    I --> J{Worker: Call mgr.markL1ExtractionComplete}
    J --> K[Record latency]
    J -- Loop until sessions completed --> I
    I --> L[All workers complete]
    L --> M[Calculate QPS, percentiles]
    M --> N[Store BenchResult]
    N --> E
    D --> O[Print Concurrency Results Table]
    O --> P[Run File Size Gradient Benchmarks]
    P --> Q{For each preload session count}
    Q --> R[Create temporary directory]
    R --> S[Initialize CheckpointManager with lock]
    S --> T[Preload sessions]
    T --> U[Start concurrent worker loops]
    U --> V{Worker: Call mgr.markL1ExtractionComplete}
    V --> W[Record latency]
    V -- Loop until sessions completed --> U
    U --> X[All workers complete]
    X --> Y[Calculate QPS, percentiles]
    Y --> Z[Store BenchResult]
    Z --> Q
    P --> AA[Print File Size Results Table]
    AA --> AB[Print Conclusion (Peak QPS)]
    AB --> AC[Close Redis Client (if used)]
    AC --> AD[End]

    style A fill:#ace,stroke:#333,stroke-width:2px
    style AD fill:#ace,stroke:#333,stroke-width:2px
```
**Figure 15.3.3: Checkpoint Lock Benchmarking Flow**

Sources:
* [MemoryCore/scripts/bench-checkpoint-lock.ts:1-212]()

## MongoDB FTS Latency Measurement (`measure-mongo-fts-latency.ts`)

The `measure-mongo-fts-latency.ts` script is used to measure the latency of MongoDB Atlas Search (FTS) queries. This is critical for understanding the performance of memory recall operations that rely on FTS. The script likely connects to a MongoDB instance, executes a series of FTS queries, and reports latency statistics.

Sources:
* MemoryCore/scripts/measure-mongo-fts-latency.ts

## Tencent VectorDB (TCVDB) Probes (`probe-vdb-capacity.ts`, `probe-vdb-reclaimable.ts`)

These scripts are designed to assess the capacity and reclaimable space within Tencent VectorDB (TCVDB), which is used as a backend for memory storage.

*   **`probe-vdb-capacity.ts`**: This script likely inserts a large number of vector embeddings into TCVDB to determine its maximum storage capacity and observe performance degradation as it approaches limits. It helps in capacity planning and understanding the scaling behavior of TCVDB.
*   **`probe-vdb-reclaimable.ts`**: This script focuses on the efficiency of space reclamation in TCVDB. It probably involves inserting data, then deleting a significant portion of it, and finally measuring how much space is actually freed and how long the reclamation process takes. This is important for managing storage costs and ensuring efficient resource utilization.

Sources:
* MemoryCore/scripts/probe-vdb-capacity.ts
* MemoryCore/scripts/probe-vdb-reclaimable.ts

## End-to-End Memory Prompt with VDB and COS (`e2e-memory-prompt-vdb-cos.ts`)

The `e2e-memory-prompt-vdb-cos.ts` script is an end-to-end test and benchmark for the memory recall pipeline, specifically when using Tencent VectorDB (VDB) for vector embeddings and Tencent Cloud Object Storage (COS) for raw memory storage.

This script simulates a full memory recall scenario, from a user prompt to retrieving relevant memories from VDB and potentially fetching associated raw data from COS. It measures the overall latency and success rate of this complex interaction, providing a realistic assessment of the system's performance in a production-like environment.

Sources:
* MemoryCore/scripts/e2e-memory-prompt-vdb-cos.ts

## Cleanup VDB Test Databases (`cleanup-vdb-test-dbs.ts`)

The `cleanup-vdb-test-dbs.ts` script is a utility for cleaning up test databases created during TCVDB benchmarking and testing. It helps in maintaining a clean environment by removing temporary or unused TCVDB instances, preventing resource accumulation and ensuring that subsequent tests start from a known state.

Sources:
* MemoryCore/scripts/cleanup-vdb-test-dbs.ts

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [INSTALL.md](INSTALL.md)
- [LICENSE](LICENSE)

</details>





This page provides definitions for the specialized terminology, architectural concepts, and domain-specific abbreviations used within the TencentDB Agent Memory codebase. It serves as a technical reference for onboarding engineers to bridge the gap between conceptual design and implementation across the four primary services: **MemoryCore**, **MemoryProxy**, **MemoryPanel**, and **MemoryKnowledge**.

## 1. Memory Pyramid (L0–L3)

The core architectural concept of the system is a four-layer semantic pyramid that transforms raw, high-volume data into structured, high-density knowledge.

| Layer | Name | Description | Data Entity | Code Pointer |
| :--- | :--- | :--- | :--- | :--- |
| **L0** | **Conversation** | Raw dialogue logs captured from the host environment. | JSONL shards | `CompletedTurn` in [MemoryCore/src/core/types.ts:173-192]() |
| **L1** | **Atom** | Atomic, structured memory records (facts, preferences) extracted from L0. | `MemoryRecord` | `MemoryRecord` in [MemoryCore/src/core/record/l1-reader.ts:1-20]() |
| **L2** | **Scenario** | Contextual "scene blocks" that group related L1 memories by theme or task. | `.md` files | `SceneExtractor` in [MemoryCore/src/core/scene/scene-extractor.ts:1-20]() |
| **L3** | **Persona** | A synthesized user profile and behavioral guide derived from L2 scenes. | `persona.md` | `PersonaGenerator` in [MemoryCore/src/core/persona/persona-generator.ts:1-20]() |

**Sources:** [CHANGELOG.md:203-204](), [MemoryCore/src/core/types.ts:173-192](), [MemoryCore/src/core/record/l1-reader.ts:1-20](), [MemoryCore/src/core/scene/scene-extractor.ts:1-20](), [MemoryCore/src/core/persona/persona-generator.ts:1-20]()

---

## 2. Memory Assets & Hub Entities

The system manages four distinct types of assets to provide a comprehensive cognitive stack for agents.

### Chat Memory
The L0-L3 pipeline that preserves preferences, decisions, and interaction history across sessions [CHANGELOG.md:203-204]().

### Skill (SOP)
Standard Operating Procedures extracted from successful task executions. Skills include versions, resource files, trigger boundaries, and validation rules [CHANGELOG.md:205-206]().
*   **Skill Extraction**: Handled by the `SkillExtractor` which analyzes conversations for reusable patterns [MemoryCore/SKILL.md:1-5]().

### Wiki
Structured documentation transformed into pages and link graphs, providing a "knowledge base" for the LLM [CHANGELOG.md:207-208]().

### CodeGraph
An index of source code repositories capturing symbols, files, and call relationships to enable impact analysis before code modifications [CHANGELOG.md:209-210]().

### Multi-Tenancy Entities
*   **Team**: The primary owner of all assets (memory, skill, knowledge) [INSTALL.md:147-149]().
*   **Agent**: A specific role or persona (e.g., "bug-fix engineer") under a Team [INSTALL.md:151-152]().
*   **Task**: A concrete piece of work (e.g., "fix login XSS") that links memories to specific objectives [INSTALL.md:151-152]().

**Sources:** [CHANGELOG.md:200-210](), [INSTALL.md:146-157](), [MemoryCore/SKILL.md:1-5]()

---

## 3. Context Offloading & Symbolization

Techniques used to manage the LLM's short-term context window by moving verbose data to external storage and replacing it with compact representations.

### Symbolic Memory (Mermaid Canvas)
Instead of providing raw tool logs, the system generates a **Mermaid Task Canvas**. This is a high-density topological graph representing the state of the current task.
*   **Traceability**: Agents use `node_id` references to drill down into raw tool outputs stored in `refs/*.md` files.

### Context Offloading Engine
A pipeline that intercepts the LLM prompt build process to compress history.
*   **Mild Cascade**: A score-based replacement strategy where less important messages are summarized.
*   **Aggressive Compression**: Deletion of oldest message prefixes until the token count is below a safe threshold.
*   **Emergency Truncation**: A "fail-safe" that forcefully truncates oversized messages.

**Sources:** [MemoryCore/openclaw-plugin/docs/architecture.md:41-41]()

---

## 4. Retrieval & Isolation Concepts

### Auto-Recall
The process of automatically searching for and injecting relevant L1/L2/L3 information into the LLM context *before* the agent processes a user message [MemoryCore/SKILL.md:105-110]().

### Hybrid Search (RRF)
A retrieval strategy combining Keyword (BM25) and Vector (Embedding) search [MemoryCore/SKILL.md:109-109]().
*   **TCVDB**: Tencent Cloud VectorDB, used as a backend for high-performance vector retrieval [MemoryCore/openclaw-plugin/docs/architecture.md:10-10]().
*   **RRF (Reciprocal Rank Fusion)**: The algorithm used to merge and re-rank results from different search backends.

### Strict Isolation
In V3, every request requires a `teamId`, `agentId`, and `userId` to ensure strict data partitioning and access control [CHANGELOG.md:233-233]().

**Sources:** [CHANGELOG.md:233-233](), [MemoryCore/SKILL.md:105-110](), [MemoryCore/openclaw-plugin/docs/architecture.md:10-10]()

---

## 5. Architectural Diagrams

### Mapping Natural Language Space to Code Entity Space (Memory Pipeline)

This diagram shows how conceptual user needs are mapped to specific implementation classes and data structures within the `MemoryCore` service.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["'Capture our current conversation'"]
        B["'What facts were mentioned?'"]
        C["'What was the context of this task?'"]
        D["'What is this user's overall style?'"]
    end

    subgraph "CodeEntitySpace_MemoryCore"
        A --> L0["L0: CompletedTurn (types.ts)"]
        L0 --> REC["L0 Recorder / JSONL Shards"]
        
        B --> L1["L1: MemoryRecord (l1-reader.ts)"]
        REC --> EXT["L1 Extraction Pipeline"]
        EXT --> L1
        
        C --> L2["L2: Scene Block (.md files)"]
        L1 --> SCE["SceneExtractor (scene-extractor.ts)"]
        SCE --> L2
        
        D --> L3["L3: Persona (persona.md)"]
        L2 --> PER["PersonaGenerator (persona-generator.ts)"]
        PER --> L3
    end
```
**Sources:** [CHANGELOG.md:203-204](), [MemoryCore/src/core/types.ts:173-192](), [MemoryCore/src/core/record/l1-reader.ts:1-20]()

### Mapping System Components to Implementation (MemoryProxy Injection)

This diagram bridges the conceptual "Proxy" role to the actual injection logic that modifies LLM requests.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Req["'User sends a message to Agent'"]
        Resp["'LLM generates a response'"]
    end

    subgraph "CodeEntitySpace_MemoryProxy"
        Req --> Proxy["MemoryProxy (port 8096)"]
        Proxy --> Pipe["InjectionPipeline (src/hooks/recall.ts)"]
        
        subgraph "Injectors"
            Pipe --> SK["skill-injector"]
            Pipe --> L1R["tdai-l1-recall-injector"]
            Pipe --> PROF["tdai-profile-memory-injector"]
        end
        
        SK --> Final["Modified System Prompt"]
        L1R --> Final
        PROF --> Final
        
        Final --> Upstream["Upstream LLM (OpenAI/Anthropic)"]
        Upstream --> Resp
    end
```
**Sources:** [CHANGELOG.md:226-237](), [INSTALL.md:59-59](), [MemoryCore/openclaw-plugin/docs/architecture.md:84-91]()

### Client-Service Communication Bridge

This diagram shows how the `memory-tencentdb-client` plugin interacts with the remote `MemoryCore` gateway via the TypeScript SDK.

```mermaid
graph TD
    subgraph "ClientSide_OpenClaw_Plugin"
        P["Plugin: memory-tencentdb-client"]
        H["Hooks: agent_end / before_prompt_build"]
        T["Tools: tdai_memory_search / tdai_read_cos"]
    end

    subgraph "SDKLayer_memory-sdk-ts-v2"
        MC["MemoryClient"]
        MFR["MemoryFileReader"]
    end

    subgraph "ServerSide_MemoryCoreGateway"
        API["Gateway v2 API (port 8420)"]
        STS["STS Credentials Service (/v2/cos/secret)"]
        Pipeline["L1/L2/L3 Pipeline Worker"]
    end

    P --> H
    P --> T
    H --> MC
    T --> MC
    T --> MFR
    MC -- "REST Fetch" --> API
    MFR -- "Get STS" --> STS
    API --> Pipeline
```
**Sources:** [MemoryCore/openclaw-plugin/docs/architecture.md:18-33](), [MemoryCore/openclaw-plugin/docs/architecture.md:82-91](), [MemoryCore/openclaw-plugin/docs/architecture.md:111-115]()

---

## 6. Abbreviations Reference

*   **TDAI**: TencentDB Agent Intelligence (The core memory engine).
*   **COS**: Cloud Object Storage (Used for persistent file storage) [MemoryCore/openclaw-plugin/docs/architecture.md:10-10]().
*   **VDB**: Vector Database (Specifically TCVDB) [MemoryCore/openclaw-plugin/docs/architecture.md:10-10]().
*   **RRF**: Reciprocal Rank Fusion [MemoryCore/SKILL.md:109-109]().
*   **SOP**: Standard Operating Procedure (Refers to Skills) [CHANGELOG.md:205-206]().
*   **ACL**: Access Control List (Used for AssetVisibility) [CHANGELOG.md:216-218]().
*   **MMD**: Mermaid (Referring to task canvas graphs).
*   **STS**: Security Token Service (Used for direct COS access via SDK) [MemoryCore/openclaw-plugin/docs/architecture.md:111-115]().

**Sources:** [CHANGELOG.md:205-218](), [MemoryCore/SKILL.md:109-109](), [MemoryCore/openclaw-plugin/docs/architecture.md:10-10](), [MemoryCore/openclaw-plugin/docs/architecture.md:111-115]()