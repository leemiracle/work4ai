<!-- source: DeepWiki mcp.deepwiki.com · repo Narcooo/inkos · page 7 State Management · fetched 2026-11-12 -->

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/core/src/__tests__/edit-controller.test.ts
- packages/core/src/__tests__/memory-retrieval.test.ts
- packages/core/src/__tests__/runtime-state-store.test.ts
- packages/core/src/__tests__/state-manager.test.ts
- packages/core/src/__tests__/state-reducer.test.ts
- packages/core/src/interaction/edit-controller.ts
- packages/core/src/models/book.ts
- packages/core/src/state/manager.ts
- packages/core/src/state/runtime-state-store.ts
- packages/core/src/state/state-bootstrap.ts
- packages/core/src/state/state-reducer.ts
- packages/core/src/utils/memory-retrieval.ts
- packages/studio/src/pages/ProjectSettings.tsx

</details>



State management in InkOS maintains persistent narrative continuity across chapter generation cycles through a file-based storage system and a temporal SQLite acceleration index. The system tracks book configurations, truth files, chapter metadata, and state snapshots to enable continuity validation, rollback, and multi-book project management.

For detailed information about individual truth files and their formats, see [Truth Files Reference](#7.1). For the StateManager API reference, see [State Manager API](#7.2). For snapshot mechanics and chapter rewriting, see [Chapter Snapshots & Rewriting](#7.3).

---

## System Architecture

State management in InkOS is built on a file-based persistence layer. All state lives in the project directory tree. The `StateManager` class provides the high-level API for all state operations, while the `MemoryDB` provides a temporal SQLite index for complex queries.

**File-Based Persistence Structure**

```mermaid
graph TB
    ProjectRoot["Project Root Directory"]
    InkosJSON["inkos.json<br/>(project config)"]
    BooksDir["books/<br/>(all books)"]
    
    BookDir["books/{book-id}/<br/>(single book)"]
    BookJSON["book.json<br/>(book config)"]
    StoryDir["story/<br/>(truth files)"]
    ChaptersDir["chapters/<br/>(content)"]
    
    TruthFiles["Truth Files<br/>(Markdown Canonical)"]
    CurrentState["current_state.md"]
    PendingHooks["pending_hooks.md"]
    ChapterSummaries["chapter_summaries.md"]
    
    StructuredState["state/<br/>(JSON Projections)"]
    ManifestJSON["manifest.json"]
    CurrentStateJSON["current_state.json"]
    HooksJSON["hooks.json"]
    SummariesJSON["chapter_summaries.json"]
    
    TemporalIndex["memory.db<br/>(SQLite Index)"]
    
    SnapshotsDir["snapshots/<br/>(rollback points)"]
    SnapshotN["snapshots/{N}/<br/>(chapter N state)"]
    
    ChapterFiles["0001_title.md<br/>0002_title.md<br/>..."]
    IndexJSON["index.json<br/>(chapter metadata)"]
    WriteLock[".write.lock<br/>(concurrency control)"]
    
    ProjectRoot --> InkosJSON
    ProjectRoot --> BooksDir
    BooksDir --> BookDir
    BookDir --> BookJSON
    BookDir --> StoryDir
    BookDir --> ChaptersDir
    BookDir --> WriteLock
    
    StoryDir --> TruthFiles
    StoryDir --> StructuredState
    StoryDir --> TemporalIndex
    StructuredState --> ManifestJSON
    StructuredState --> CurrentStateJSON
    StructuredState --> HooksJSON
    StructuredState --> SummariesJSON
    
    StoryDir --> SnapshotsDir
    SnapshotsDir --> SnapshotN
    
    ChaptersDir --> ChapterFiles
    ChaptersDir --> IndexJSON
```

**Sources:** [packages/core/src/state/manager.ts:163-174](), [packages/core/src/state/state-bootstrap.ts:51-58](), [packages/core/src/state/manager.ts:100-104]()

---

## StateManager and MemoryDB

The `StateManager` class centralizes file system operations, while `MemoryDB` provides a temporal query engine using Node 22's native `node:sqlite`.

### MemoryDB (Temporal SQLite)
The `MemoryDB` class indexes facts with `valid_from_chapter` and `valid_until_chapter` columns. This enables the system to query the "state of the world" at any historical point in the narrative.

**Core MemoryDB Schema**
| Table | Key Columns | Purpose |
|-------|-------------|---------|
| `facts` | `subject`, `predicate`, `object`, `valid_from_chapter` | Temporal fact storage and selection |
| `chapter_summaries` | `chapter`, `events`, `stateChanges` | Narrative history tracking |
| `hooks` | `hook_id`, `status`, `last_advanced` | Plot thread debt management |

**Sources:** [packages/core/src/utils/memory-retrieval.ts:9-10](), [packages/core/src/utils/memory-retrieval.ts:131-147](), [packages/core/src/state/state-bootstrap.ts:4-14]()

### StateManager API
| Method | Return Type | Purpose |
|--------|-------------|---------|
| `acquireBookLock(bookId)` | `Promise<() => Promise<void>>` | Acquire write lock with stale PID detection |
| `loadBookConfig(bookId)` | `Promise<BookConfig>` | Load the Zod-validated book configuration |
| `getNextChapterNumber(bookId)` | `Promise<number>` | Calculate the next chapter using durable progress |
| `ensureControlDocuments(bookId)` | `Promise<void>` | Initializes `author_intent.md` and `current_focus.md` |

**Sources:** [packages/core/src/state/manager.ts:100-141](), [packages/core/src/state/manager.ts:186-193](), [packages/core/src/state/manager.ts:25-28]()

---

## State Reducer and Delta System

InkOS uses a Redux-like pattern to update state. Changes are defined as a `RuntimeStateDelta` and applied to a `RuntimeStateSnapshot` via `applyRuntimeStateDelta`.

**State Update Flow**

```mermaid
graph LR
    Snapshot["RuntimeStateSnapshot<br/>(Current JSON State)"]
    Delta["RuntimeStateDelta<br/>(Proposed Changes)"]
    Reducer["applyRuntimeStateDelta<br/>(Reducer Function)"]
    Validator["validateRuntimeState<br/>(Schema/Logic Check)"]
    NextSnapshot["Next RuntimeStateSnapshot"]
    
    Snapshot --> Reducer
    Delta --> Reducer
    Reducer --> Validator
    Validator --> NextSnapshot
```

**Sources:** [packages/core/src/state/state-reducer.ts:25-79](), [packages/core/src/state/state-reducer.ts:18-23]()

### Hook Management and Progression
The reducer handles complex hook operations including `upsert`, `resolve`, and `defer`. It uses `mergeHookRecord` to ensure that when a hook is updated, the richest available text for `expectedPayoff` and `notes` is preserved.

**Sources:** [packages/core/src/state/state-reducer.ts:81-145](), [packages/core/src/state/state-reducer.ts:151-171]()

---

## State Projections and Persistence

### 1. Markdown Projections
While the structured JSON in `story/state/` is the source of truth for agents, the system renders Markdown projections for human readability.
- **Hooks Projection:** Parsed and rendered via `parsePendingHooksMarkdown` and `renderHookSnapshot`.
- **Current State Projection:** Handled via `parseCurrentStateFacts` to maintain the "Field/Value" table for standard narrative slots.

**Sources:** [packages/core/src/utils/memory-retrieval.ts:18-22](), [packages/core/src/utils/memory-retrieval.ts:87-90]()

### 2. State Bootstrapping
The `bootstrapStructuredStateFromMarkdown` function provides a repair pipeline. It parses the canonical Markdown files to reconstruct the structured JSON state when they are missing or out of sync with durable progress.

**Sources:** [packages/core/src/state/state-bootstrap.ts:47-125](), [packages/core/src/state/state-bootstrap.ts:127-176]()

### 3. Edit Control
The `EditController` manages direct user or agent interventions in the state, such as entity renames or truth-file edits. It classifies changes by "Truth Authority" (e.g., `foundation`, `runtime-truth`, `direction`) to determine the scope of the required rebuild.

**Sources:** [packages/core/src/interaction/edit-controller.ts:78-133](), [packages/core/src/interaction/edit-controller.ts:4-5]()

---

## Write Locking Sequence

```mermaid
sequenceDiagram
    participant CLI as CLI/TUI/Studio
    participant SM as StateManager
    participant FS as File System
    
    CLI->>SM: acquireBookLock(bookId)
    SM->>FS: open(".write.lock", "wx")
    alt File Exists
        FS-->>SM: EEXIST
        SM->>FS: readFile(".write.lock")
        SM->>SM: isProcessAlive(pid)
        alt Process Dead or Stale
            SM->>FS: unlink(".write.lock")
            SM->>FS: open(".write.lock", "wx")
            SM-->>CLI: Lock Acquired
        else Process Alive
            SM-->>CLI: Throw "Book is locked"
        end
    else Success
        SM-->>CLI: Lock Acquired
    end
    
    Note over CLI: Writing Chapter...
    
    CLI->>SM: releaseLock()
    SM->>FS: unlink(".write.lock")
```

**Sources:** [packages/core/src/state/manager.ts:100-141](), [packages/core/src/state/manager.ts:150-161]()

---

