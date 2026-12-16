<!-- source: DeepWiki mcp.deepwiki.com · repo TencentCloud/TencentDB-Agent-Memory · page 1 Overview · fetched 2026-11-19 -->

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

