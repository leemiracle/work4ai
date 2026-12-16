<!-- source: DeepWiki mcp.deepwiki.com · repo harnessclaw/harnessclaw-engine · page 5 Artifact System · fetched 2026-11-13 -->

# Artifact System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/artifact/store.go](internal/artifact/store.go)
- [internal/engine/compact/compactor.go](internal/engine/compact/compactor.go)
- [internal/engine/compact/compactor_test.go](internal/engine/compact/compactor_test.go)
- [internal/engine/prompt/sections/artifacts.go](internal/engine/prompt/sections/artifacts.go)
- [internal/engine/prompt/sections/artifacts_test.go](internal/engine/prompt/sections/artifacts_test.go)
- [internal/tool/artifacttool/read.go](internal/tool/artifacttool/read.go)
- [pkg/types/artifact_ref.go](pkg/types/artifact_ref.go)

</details>



The Artifact System implements a pass-by-reference data model designed to solve the "context window bloat" problem in multi-agent workflows. Instead of agents passing large blocks of text or data directly in their messages (pass-by-value), they store work products in a central repository and pass lightweight **Artifact IDs** to downstream agents (pass-by-reference).

This system ensures that large files, structured data, and binary blobs remain addressable, immutable, and traceable without consuming the LLM's token budget until specifically requested.

### System Architecture: Natural Language to Code Entities

The following diagram maps the conceptual artifact workflow to the specific Go entities and tool names used in the codebase.

**Artifact Lifecycle and Tool Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Save this report'"]
        B["'Read the data'"]
        C["'Finish the task'"]
    end

    subgraph "Code Entity Space (internal/tool/artifacttool)"
        A --> T1["ArtifactWrite (tool)"]
        B --> T2["ArtifactRead (tool)"]
        C --> T3["SubmitTaskResult (tool)"]
    end

    subgraph "Storage Layer (internal/artifact)"
        T1 --> S["Store Interface"]
        S --> DB[("SQLite / Memory")]
        T2 -.-> S
        T3 -.-> S
    end

    subgraph "Wire Representation (pkg/types)"
        S --> R["ArtifactRef (struct)"]
    end
```
Sources: [internal/artifact/store.go:79-108](), [internal/tool/artifacttool/read.go:16-17](), [pkg/types/artifact_ref.go:16-53]()

---

### The Artifact Model

An `Artifact` is an addressable, immutable, and structured product of an agent's work. It is defined by the following key characteristics:

*   **Immutability**: Artifacts are never modified in place. Updating an artifact results in a new version with a unique ID, linked via `ParentArtifactID`. The store reads the parent's version and writes `version + 1` [internal/artifact/store.go:58-61](), [internal/artifact/store.go:87-89]().
*   **Unique IDs**: Real IDs follow the format `art_` followed by exactly 24 hex characters (e.g., `art_2a7f0e8b4c9d11ef0a36e613`). These are generated server-side; agents are strictly forbidden from inventing them [internal/engine/prompt/sections/artifacts.go:60-61]().
*   **Reference Shape**: The `ArtifactRef` is the lightweight wire representation. It contains metadata such as `name`, `type`, `mime_type`, and a `preview_text` snippet, but excludes the full `content` payload [pkg/types/artifact_ref.go:16-53]().
*   **Final-Text Contract**: The `ArtifactsSection` enforces a policy where agents must only output a `<summary>` and the `artifact_id` upon task completion, never the raw content [internal/engine/prompt/sections/artifacts.go:66-72]().

**Artifact Data Flow**
```mermaid
sequenceDiagram
    participant L2 as L2 Orchestrator
    participant L3 as L3 Worker
    participant AS as ArtifactStore
    
    L2->>L3: Spawn with ExpectedOutputs contract
    L3->>AS: Save(SaveInput) via ArtifactWrite
    AS-->>L3: Return Artifact (art_id)
    L3->>AS: SubmitTaskResult(artifact_id, role)
    AS-->>L2: Deliver ArtifactRef (Metadata + ID)
    Note over L2: L2 sees ID and Preview.<br/>Context window stays clean.
```
Sources: [internal/artifact/store.go:85-90](), [pkg/types/artifact_ref.go:16-53](), [internal/engine/prompt/sections/artifacts.go:66-72]()

---

### Artifact Storage and Lifecycle
The `Store` interface abstracts the underlying persistence, allowing for both ephemeral in-memory storage and persistent SQLite backends.

*   **Versioning**: Every `Save` operation produces a new ID. Versioning is maintained by linking to a `ParentArtifactID` [internal/artifact/store.go:85-90](), [internal/artifact/store.go:150-162]().
*   **TTL Janitor**: Artifacts have a default Time-To-Live (TTL), typically 1 hour. The `PurgeExpired` method is called periodically by a janitor to remove old data [internal/artifact/store.go:102-104](), [internal/artifact/store.go:111-115]().
*   **Preview Generation**: The store automatically generates a `Preview` snippet of the content based on `PreviewBytes` configuration (defaulting to a safe limit for LLM consumption) [internal/artifact/store.go:117-119](), [internal/artifact/store.go:175-175]().

For implementation details, see [Artifact Storage and Lifecycle](#5.1).

---

### Artifact Tools and Task Contracts
Agents interact with the system through specialized tools that enforce strict behavioral policies.

| Tool | Role | Key Logic |
| :--- | :--- | :--- |
| `ArtifactWrite` | Producer | Saves content and returns a 24-hex `art_` ID [internal/engine/prompt/sections/artifacts.go:60-61](). |
| `ArtifactRead` | Consumer | Supports `metadata`, `preview`, and `full` modes. Default is `preview` to minimize token usage [internal/tool/artifacttool/read.go:53-57](), [internal/tool/artifacttool/read.go:160-164](). |
| `SubmitTaskResult` | Delivery | Part of the final output contract; associates produced IDs with task roles [internal/engine/prompt/sections/artifacts.go:66-72](). |

#### Hallucination Prevention
The `ArtifactRead` tool includes a specific check for "UUID-style" IDs (8-4-4-4-12 hex with dashes). Since the engine uses a custom 24-hex format, any dash-separated ID is identified as a hallucination. The system responds with a message explicitly calling out the fabrication and instructing the agent to `EscalateToPlanner` rather than retrying with another guess [internal/tool/artifacttool/read.go:91-106]().

For details on tool schemas and contract validation, see [Artifact Tools and Task Contracts](#5.2).

---

### Preventing Context Bloat
The Artifact System is a primary defense against context window exhaustion. It works in tandem with the `LLMCompactor`, which triggers when token usage exceeds a defined threshold (e.g., 80% of `maxTokens`) [internal/engine/compact/compactor.go:42-52]().

The `LLMCompactor` employs two strategies:
1.  **Micro-compact**: Truncates early messages if the history is short [internal/engine/compact/compactor.go:61-64]().
2.  **Full compact**: Uses an LLM to summarize the first 2/3 of the conversation, replacing them with a single summary message while keeping recent context [internal/engine/compact/compactor.go:66-91]().

**Sources:**
- `internal/artifact/store.go:1-211`
- `internal/engine/prompt/sections/artifacts.go:1-73`
- `internal/tool/artifacttool/read.go:1-207`
- `internal/engine/compact/compactor.go:1-131`
- `pkg/types/artifact_ref.go:1-54`

---

### Child Pages
- [Artifact Storage and Lifecycle](#5.1)
- [Artifact Tools and Task Contracts](#5.2)

---

