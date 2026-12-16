<!-- source: DeepWiki mcp.deepwiki.com · repo TencentCloud/TencentDB-Agent-Memory · page 16 Glossary · fetched 2026-11-13 -->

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