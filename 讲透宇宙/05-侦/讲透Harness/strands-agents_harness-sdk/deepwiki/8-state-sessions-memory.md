<!-- source: DeepWiki mcp.deepwiki.com · repo strands-agents/harness-sdk · page 8 State, Sessions & Memory · fetched 2026-11-13 -->

# State, Sessions & Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strands-py/src/strands/experimental/hooks/__init__.py](strands-py/src/strands/experimental/hooks/__init__.py)
- [strands-py/src/strands/experimental/hooks/events.py](strands-py/src/strands/experimental/hooks/events.py)
- [strands-py/src/strands/session/repository_session_manager.py](strands-py/src/strands/session/repository_session_manager.py)
- [strands-py/src/strands/session/session_manager.py](strands-py/src/strands/session/session_manager.py)
- [strands-py/src/strands/types/session.py](strands-py/src/strands/types/session.py)
- [strands-py/tests/strands/agent/test_agent_storage.py](strands-py/tests/strands/agent/test_agent_storage.py)
- [strands-py/tests/strands/session/test_repository_session_manager.py](strands-py/tests/strands/session/test_repository_session_manager.py)
- [strands-py/tests/strands/types/test_session.py](strands-py/tests/strands/types/test_session.py)
- [strands-py/tests_integ/bidi/hook_utils.py](strands-py/tests_integ/bidi/hook_utils.py)
- [strands-py/tests_integ/bidi/tools/test_direct.py](strands-py/tests_integ/bidi/tools/test_direct.py)
- [strands-py/tests_typing/test_local_agent.py](strands-py/tests_typing/test_local_agent.py)
- [strands-ts/src/agent/__tests__/agent.hook.test.ts](strands-ts/src/agent/__tests__/agent.hook.test.ts)
- [strands-ts/src/agent/__tests__/agent.test.ts](strands-ts/src/agent/__tests__/agent.test.ts)
- [strands-ts/src/agent/agent.ts](strands-ts/src/agent/agent.ts)
- [strands-ts/src/hooks/__tests__/events.test.ts](strands-ts/src/hooks/__tests__/events.test.ts)
- [strands-ts/src/hooks/events.ts](strands-ts/src/hooks/events.ts)
- [strands-ts/src/index.ts](strands-ts/src/index.ts)
- [strands-ts/src/session/__tests__/session-manager.test.ts](strands-ts/src/session/__tests__/session-manager.test.ts)
- [strands-ts/src/session/session-manager.ts](strands-ts/src/session/session-manager.ts)
- [strands-ts/src/types/agent.ts](strands-ts/src/types/agent.ts)

</details>



Session management, state persistence, and long-term memory in the Strands Agents SDK ensure that agent state—including conversation history, application-defined state, and model-specific context—is persisted, searchable, and restorable across different invocations or execution environments. This subsystem is critical for long-running tasks, human-in-the-loop interventions, and recovering from process restarts.

### Architecture Overview

The persistence layer is built around the concept of **Snapshots** and unified **Storage Backends**. A snapshot is a point-in-time capture of an agent's internal state, structured to be serializable and storage-agnostic. The `SessionManager` acts as a plugin that orchestrates the creation and restoration of these snapshots by hooking into the agent's lifecycle.

#### State Persistence Flow
The following diagram illustrates how the `SessionManager` interacts with the `Agent` and storage backends.

**Session Management Lifecycle**
```mermaid
graph TD
    subgraph "Agent Runtime"
        A["Agent (LocalAgent)"] -- "takeSnapshot()" --> S["Snapshot (JSON)"]
        A -- "loadSnapshot()" --> A
    end

    subgraph "SessionManager Plugin"
        SM["SessionManager"] -- "saveSnapshot()" --> ST["SnapshotStorage"]
        ST -- "loadSnapshot()" --> SM
        SM -- "initAgent() Hooks" --> A
    end

    subgraph "Storage Backends"
        FS["FileStorage (Local)"]
        S3["S3Storage (Cloud)"]
    end

    ST -.-> FS
    ST -.-> S3
```
Sources: [strands-ts/src/session/session-manager.ts:124-163](), [strands-ts/src/session/__tests__/session-manager.test.ts:117-155]()

For details on TypeScript implementations, see [TypeScript Session Manager & Snapshots](#8.1). For Python implementations, see [Python Session Management](#8.2).

---

### Snapshot Composition & Persistence

A `Snapshot` in the TypeScript SDK represents the complete state required to resume an agent's operation. It includes conversation history, application state (`appState`), system prompts, model states, and pending interrupts.

The `SessionManager` class manages save strategies (`SaveLatestStrategy`: `'invocation'`, `'message'`, or `'trigger'`) and multi-agent save strategies (`MultiAgentSaveLatestStrategy`: `'node'` or `'invocation'`) to balance durability and I/O overhead.

For details, see [TypeScript Session Manager & Snapshots](#8.1).

Sources: [strands-ts/src/session/session-manager.ts:50-86](), [strands-ts/src/session/session-manager.ts:124-163]()

---

### Python Session Management

In the Python SDK, session management is handled by implementations of the `SessionManager` interface. It provides a structured hierarchy for storing data in cloud or local environments using repository patterns or snapshot session managers.

**Python Session Storage Hierarchy**
```mermaid
graph TD
    subgraph "S3SessionManager / FileSessionManager"
        ROOT["/prefix/session_<session_id>/"] --> META["session.json (Metadata)"]
        ROOT --> AGENTS["/agents/agent_<agent_id>/"]
        AGENTS --> AMETA["agent.json (State)"]
        AGENTS --> MSGS["/messages/message_<id>.json"]
    end
```

Specialized managers include:
*   `RepositorySessionManager`: Uses a `SessionRepository` for structured per-message CRUD operations [strands-py/src/strands/session/repository_session_manager.py:27-34]().
*   `FileSessionManager`: Local filesystem persistence with symlink protection.
*   `S3SessionManager`: Cloud object storage persistence.

For details, see [Python Session Management](#8.2).

Sources: [strands-py/src/strands/session/repository_session_manager.py:27-124](), [strands-py/tests/strands/session/test_repository_session_manager.py:31-76]()

---

### Storage Backends & Search Strategies

Both SDKs provide a unified storage abstraction supporting in-memory, local file, and cloud object storage (`Storage`). Furthermore, offloading and memory stores integrate search strategies such as keyword matching, BM25, and QMD scoring to retrieve relevant context.

For details, see [Storage Backends & Search](#8.3).

Sources: [strands-ts/src/session/session-manager.ts:62-86]()

---

### Memory Manager & Knowledge Stores

For state that exceeds the context window or needs to be shared across many sessions, the SDK provides the `MemoryManager` abstraction. This manager orchestrates extraction pipelines and `MemoryStore` implementations, bridging natural language interaction with structured vector stores.

**Natural Language Space to Code Entity Space: Memory Retrieval**
```mermaid
graph LR
    subgraph "Natural Language Space"
        NL["UserPrompt / Agent Query"] -- "search(query)" --> MM["MemoryManager"]
    end
    subgraph "Code Entity Space"
        MM -- "retrieve()" --> BKBS["BedrockKnowledgeBaseStore"]
        BKBS -- "boto3 / Runtime API" --> KB["Bedrock Knowledge Base"]
    end
```

**Memory Storage and Extraction Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        TXT["Raw Agent Turn / Document"] --> COORD["MemoryCoordinator"]
    end
    subgraph "Code Entity Space"
        COORD --> EXT["ModelExtractor"]
        EXT --> STORE["MemoryStore"]
        STORE --> IDX["BM25 / Vector Index"]
    end
```

For details, see [Memory Manager & Memory Stores](#8.4).

Sources: [strands-ts/src/index.ts:1-235]()

---

### Child Pages

*   [TypeScript Session Manager & Snapshots](#8.1) — TS SessionManager plugin, save strategies, Snapshot composition, snapshot storage adapter, stash persistence and redaction handling.
*   [Python Session Management](#8.2) — Python SessionManager interface, FileSessionManager (symlink protection), S3SessionManager, RepositorySessionManager, SnapshotSessionManager and the experimental Checkpoint system.
*   [Storage Backends & Search](#8.3) — The storage abstraction in both SDKs: in-memory, local file, S3 storage; keyword/BM25/QMD search strategies used by offloading and memory stores.
*   [Memory Manager & Memory Stores](#8.4) — MemoryManager abstraction, extraction pipeline (coordinator, model extractor), and vended memory stores: Bedrock Knowledge Base, file memory store, test memory store; memory telemetry.

---

