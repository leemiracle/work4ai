<!-- source: DeepWiki mcp.deepwiki.com · repo voocel/ainovel-cli · page 4 Tools Layer · fetched 2026-11-12 -->

# Tools Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- internal/domain/story.go
- internal/host/imp/publish.go
- internal/store/outline_test.go
- internal/store/progress.go
- internal/store/progress_test.go
- internal/tools/commit_chapter.go
- internal/tools/commit_chapter_test.go
- internal/tools/novel_context.go
- internal/tools/novel_context_builders.go
- internal/tools/novel_context_test.go
- internal/tools/read_draft_test.go
- internal/tools/save_foundation.go
- internal/tools/save_foundation_test.go

</details>



The Tools Layer serves as the **exclusive interface** between the LLM agents and the persistent state of the novel. It implements a "Tool-as-a-Service" architecture where every interaction with the file system or project metadata is encapsulated in a tool call. This layer ensures that agents cannot directly manipulate the `Store`, enforcing strict data integrity and idempotency.

## Core Philosophy: The Atomic Three-Step

Every "write-type" tool in the system follows a mandatory atomic sequence to ensure that the project can always be recovered to a consistent state, even after a crash or network failure. Tools like `CommitChapterTool` implement a Saga-like pattern (Payload → Artifact → Progress → Checkpoint) to prevent partial writes [internal/tools/commit_chapter.go:67-67]().

1.  **Artifact Write**: The primary output (e.g., a chapter record or foundation file) is persisted to the `Store`.
2.  **Progress Advance**: The global `Progress` object is updated to reflect the new state (e.g., `AdvancePhase` or `MarkChapterComplete`) [internal/store/progress.go:89-107]().
3.  **Checkpoint Append**: A step-level record is appended to the audit trail, ensuring that the `Host` can verify completion upon resume.

### Tool Interface Contract

Tools are designed to be "fact-only". They return structured JSON data representing the result of an operation but never return natural language instructions. For example, `CommitChapterTool` returns a `commitOutput` which includes domain results and any `RuleViolations` [internal/tools/commit_chapter.go:48-51]().

#### Data Flow: Agent to Tool
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent (Coordinator/Writer/...)"] -- "tool_call (JSON)" --> B["Tool Interface"]
    end

    subgraph "Code Entity Space"
        B -- "Execute()" --> C["internal/tools"]
        C -- "Lock()" --> D["internal/store/IO.mu"]
        D -- "Write" --> E["Artifacts (.md/.json)"]
        D -- "Update" --> F["internal/store/ProgressStore"]
        D -- "Append" --> G["internal/store/CheckpointStore"]
    end
    
    E -.-> H["Success Fact (json.RawMessage)"]
    F -.-> H
    G -.-> H
    H -- "Return JSON" --> A
```
**Sources:** [internal/tools/commit_chapter.go:78-82](), [internal/store/progress.go:152-154](), [internal/store/progress.go:36-40]()

---

## 4.1 Foundation and Planning Tools

These tools are primarily utilized by the **Architect Agent** to establish the "Bible" of the novel and manage long-term structural expansion.

*   **`save_foundation`**: The unique persistence entry point for the novel's core. It handles `premise`, `layered_outline`, `characters`, `world_rules`, and `update_compass` [internal/tools/save_foundation.go:25-28](). It enforces phase-based protection, such as preventing full outline overwrites once the writing phase has begun [internal/tools/save_foundation.go:80-91]().
*   **`novel_context`**: The context assembly engine. It builds a `chapterContextEnvelope` for writers or an `architectContextEnvelope` for planners [internal/tools/novel_context_builders.go:25-36](). It includes a priority-based budget system to trim payloads (default 60KB-100KB) to fit LLM context windows [internal/tools/novel_context.go:160-164]().

For details, see [Foundation and Planning Tools](#4.1).

---

## 4.2 Chapter Writing Tools

The **Writer Agent** follows a strict tool-calling protocol to produce content. This ensures that every chapter is grounded in the established plan and checked for consistency before being finalized.

*   **`plan_chapter`**: Persists the goal, contract, and beats of a chapter.
*   **`draft_chapter`**: Writes the actual prose.
*   **`commit_chapter`**: A complex atomic pipeline that moves a draft to a final chapter record, updates the `StyleStatsIndex`, applies `ChapterFacts` (timeline, relationships, foreshadowing), and advances the `ProgressStore` [internal/tools/commit_chapter.go:23-27](). It handles crash recovery via `PendingCommit` signals [internal/tools/commit_chapter.go:86-99]().

For details, see [Chapter Writing Tools](#4.2).

---

## 4.3 Review and Summary Tools

Used by the **Editor Agent**, these tools facilitate the quality control loop and information compression necessary for long-form storytelling.

*   **`save_review`**: Records structured feedback across seven dimensions. It uses a verdict system to determine if a chapter is accepted or requires a rewrite.
*   **`save_arc_summary`**: Distills the events of a narrative arc into character snapshots and style rules to keep the context window lean for future chapters [internal/tools/novel_context_builders.go:38-58]().
*   **`ask_user`**: A specialized tool that bridges the automated agent loop to the TUI, allowing for human intervention when the agent reaches a decision boundary.

For details, see [Review and Summary Tools](#4.3).

---

## Tool Catalog Summary

The following table maps tools to their respective file-system artifacts and internal `Step` identifiers.

| Tool Name | Artifact Path | Primary Agent | Key Logic |
| :--- | :--- | :--- | :--- |
| `save_foundation` | `premise.md`, `characters.json` | Architect | Phase Transition [internal/tools/save_foundation.go:139-153]() |
| `novel_context` | N/A (Read-only) | All | Budget-aware Trimming [internal/tools/novel_context.go:168-175]() |
| `commit_chapter` | `chapters/XX.md` | Writer | Saga/PendingCommit [internal/tools/commit_chapter.go:166-172]() |
| `expand_arc` | `layered_outline.json` | Architect | Skeleton Calibration [internal/store/outline_test.go:169-185]() |

### Execution Logic: Concurrency and Safety
The system explicitly distinguishes between read-only and write-capable tools. Read-only tools like `novel_context` are marked `ConcurrencySafe` [internal/tools/novel_context.go:99-99](), while write tools like `commit_chapter` are not, ensuring they are never executed in parallel to prevent state corruption [internal/tools/commit_chapter.go:69-69]().

**Sources:** [internal/tools/novel_context.go:89-105](), [internal/tools/commit_chapter.go:60-76](), [internal/tools/save_foundation.go:25-46]()

---

