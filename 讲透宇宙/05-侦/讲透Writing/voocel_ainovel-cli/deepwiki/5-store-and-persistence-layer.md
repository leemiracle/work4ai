<!-- source: DeepWiki mcp.deepwiki.com · repo voocel/ainovel-cli · page 5 Store and Persistence Layer · fetched 2026-11-12 -->

# Store and Persistence Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ci.yml
- assets/prompts/architect-long.md
- assets/prompts/architect-short.md
- internal/store/append_log.go
- internal/store/doc.go
- internal/store/io.go
- internal/store/outline.go
- internal/store/signals.go
- internal/store/store.go
- internal/store/world.go
- internal/store/world_test.go
- scripts/install.sh

</details>



The Store and Persistence Layer is the state management core of `ainovel-cli`. It implements a file-system-based storage engine that ensures high reliability through atomic I/O patterns and provides a unified composition root for all narrative, technical, and session data.

## Store Composition Root

The `Store` struct [internal/store/store.go:16-40]() acts as the central coordinator for over 20 specialized sub-stores. This design allows for a clear separation of concerns: major narrative domains (like `Progress` or `Outline`) operate with independent locks, while the composition root manages cross-domain coordination through `crossMu` [internal/store/store.go:39]().

### Store Architecture and Code Mapping

The following diagram maps the high-level persistence concepts to the specific Go entities in the `internal/store` package.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Persistence Root"]
        B["Atomic File I/O"]
        C["Cross-Domain Coordination"]
        D["Sub-Store Management"]
    end

    subgraph "Code Entity Space"
        A1["Store struct"]
        B1["IO.WriteFileUnlocked()"]
        C1["Store.crossMu sync.Mutex"]
        D1["NewStore()"]
    end

    A -- "Implemented by" --> A1
    B -- "Pattern used in" --> B1
    C -- "Protects" --> C1
    D -- "Initialized in" --> D1

    A1 -->|"Composition"| S1["ProgressStore"]
    A1 -->|"Composition"| S2["OutlineStore"]
    A1 -->|"Composition"| S3["WorldStore"]
    A1 -->|"Composition"| S4["CheckpointStore"]
    A1 -->|"Composition"| S5["appendLog generic"]
```
**Sources:** [internal/store/store.go:16-40](), [internal/store/store.go:53-78](), [internal/store/io.go:36-64](), [internal/store/append_log.go:15-30]()

## Atomic File I/O Pattern

To prevent data corruption during crashes or power failures, `ainovel-cli` employs a "Write-Rename" pattern for all structured artifacts. The `IO` utility [internal/store/io.go:13-16]() performs the following steps:

1.  **Create Temporary File**: Creates a file with a `.tmp-*` suffix in the target directory [internal/store/io.go:41]().
2.  **Write and Sync**: Writes the data, sets permissions, and calls `Sync()` to ensure the OS flushes the buffer to disk [internal/store/io.go:48-59]().
3.  **Atomic Rename**: Uses `os.Rename` to replace the old file with the new one [internal/store/io.go:63]().

For growth-only facts like timelines and checkpoints, the system uses a **JSONL Append-Log** pattern [internal/store/append_log.go:15-30](). This includes a `committedJSONLinesUnlocked` check that discards uncommitted tails (records missing a trailing newline) upon restart [internal/store/append_log.go:227-242]().

**Sources:** [internal/store/io.go:36-64](), [internal/store/append_log.go:227-242](), [internal/store/doc.go:1-10]()

## Data Categories (The Four Facts)

The system categorizes all persisted data into four distinct functional groups:

| Category | Description | Primary Sub-Store |
| :--- | :--- | :--- |
| **Progress** | Tracks flow phase (Planning/Writing/Complete), chapter completion, and pending rewrites. | `ProgressStore` [internal/store/store.go:58]() |
| **Checkpoints** | Step-level audit trails (JSONL) for recovery and idempotency. | `CheckpointStore` [internal/store/store.go:70]() |
| **Artifacts** | The "content": chapters, world rules, characters, and outlines. | `DraftStore`, `OutlineStore`, `WorldStore` [internal/store/store.go:60-69]() |
| **Directives** | Long-term user instructions and style rules. | `UserRulesStore`, `DecisionStore` [internal/store/store.go:64-74]() |

### State Persistence Flow

The diagram below illustrates how sub-stores maintain narrative consistency through the `Store` composition root.

```mermaid
sequenceDiagram
    participant A as Architect Agent
    participant S as Store (Root)
    participant O as OutlineStore
    participant P as ProgressStore
    participant W as WorldStore

    A->>S: save_foundation(type="layered_outline")
    activate S
    S->>O: SaveLayeredOutline()
    Note right of O: Atomic tmp+rename<br/>JSON + MD sidecar
    O-->>S: success
    S->>P: CheckConsistency()
    Note right of P: Verify volumes match<br/>CurrentVolume/Arc
    S->>W: LoadWorldRules()
    S-->>A: FoundationFingerprint
    deactivate S
```
**Sources:** [internal/store/store.go:112-153](), [internal/store/outline.go:80-84](), [internal/store/store.go:226-236](), [assets/prompts/architect-long.md:13-19]()

## Cross-Domain Mutex Operations

While sub-stores like `DraftStore` and `UsageStore` use independent locks [internal/store/doc.go:4-6](), the `Store` root uses `crossMu` [internal/store/store.go:39]() to coordinate operations that span multiple files:

*   **Foundation Verification**: `FoundationMissing` checks across `Book`, `Outline`, `Characters`, and `World` stores to determine if the project can transition from Planning to Writing [internal/store/store.go:158-221]().
*   **Content Fingerprinting**: `FoundationFingerprint` generates a SHA256 hash of all foundation files to ensure the Architect is auditing the version currently on disk [internal/store/store.go:226-240]().
*   **Chapter Consistency**: `CheckConsistency` verifies that every chapter marked as "completed" in `Progress` has a corresponding physical file in `Drafts` [internal/store/store.go:112-128]().

**Sources:** [internal/store/store.go:112-153](), [internal/store/store.go:158-221](), [internal/store/store.go:226-240]()

---

## Detailed Sub-Store Documentation

For deeper technical details on specific persistence domains, see the following child pages:

### [Progress and Outline Stores](#5.1)
Details on `ProgressStore` (chapter tracking, `PendingRewrites` queue, `FlowState` transitions) and `OutlineStore` (layered persistence, boundary detection, and `StoryCompass` drift control).

### [World State and Narrative Stores](#5.2)
Covers `WorldStore` (foreshadowing ledger, timeline, world rules), `SummariesStore` (chapter/arc/volume summaries), `CharactersStore`, and `CastStore` for minor character continuity.

### [Checkpoints and Session Stores](#5.3)
Explains `CheckpointStore` (step-level JSONL audit trails for crash recovery), `SessionStore` (per-agent message logs), and `UsageStore` (token cost tracking and session replay).

---

