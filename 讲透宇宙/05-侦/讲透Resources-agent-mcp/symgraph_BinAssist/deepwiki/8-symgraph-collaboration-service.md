<!-- source: DeepWiki mcp.deepwiki.com · repo symgraph/BinAssist · page 8 SymGraph Collaboration Service · fetched 2026-11-16 -->

# SymGraph Collaboration Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/controllers/symgraph_controller.py](src/controllers/symgraph_controller.py)
- [src/services/models/symgraph_models.py](src/services/models/symgraph_models.py)
- [src/services/symgraph_service.py](src/services/symgraph_service.py)
- [src/views/symgraph_tab_view.py](src/views/symgraph_tab_view.py)

</details>



The SymGraph Collaboration Service provides a remote synchronization system for binary analysis data. It allows multiple analysts to share function names, variable types, comments, and semantic graph data across different sessions and environments. The system uses a centralized API to manage binary revisions, track symbol provenance, and resolve conflicts between local and remote datasets.

### System Overview

The collaboration workflow is centered around the identity of the binary, established through SHA256 hashing and metadata fingerprinting (such as PDB GUIDs or Build IDs). Analysts can "Push" their local analysis to a shared repository or "Pull" updates from other contributors.

```mermaid
graph TD
    subgraph "Local Environment (Binary Ninja)"
        BA_UI["SymGraphTabView"] -- "Signals" --> BA_CTRL["SymGraphController"]
        BA_CTRL -- "Jobs" --> WORKERS["Worker Threads (Push/Pull/Query)"]
        WORKERS -- "Data" --> DB["AnalysisDBService"]
        WORKERS -- "Data" --> GS["GraphStore"]
    end

    subgraph "Remote Space (SymGraph API)"
        API["SymGraph API Endpoint"]
        REV["Binary Revisions"]
        SYM["Symbol Store"]
        DOC["Document Store"]
    end

    WORKERS -- "HTTPS/JSON" --> API
    API <--> REV
    API <--> SYM
    API <--> DOC
```
**Sources:** [src/controllers/symgraph_controller.py:5-30](), [src/services/symgraph_service.py:103-110](), [src/views/symgraph_tab_view.py:38-60]()

### Binary Identity and Discovery

Before any synchronization occurs, the system must identify the binary. The `SymGraphController` queries the remote service using the binary's SHA256 hash to retrieve statistics and available revisions.

*   **Fingerprinting:** The system tracks `BuildID` and `PDB GUID` to ensure that symbols are mapped to the correct binary version even if the file hash differs slightly (e.g., due to header modifications).
*   **Metadata Normalization:** Binary architecture, platform, and format are mapped to standard identifiers to ensure cross-tool compatibility.
*   **Unauthenticated Discovery:** Basic existence checks and statistics (symbol counts, node counts) can be performed without an API key, while data modification requires authentication.

For details on how binary identity is modeled, see [SymGraph API Client & Data Models](#8.1).

### Synchronization Workflows

The service supports two primary workflows managed by specialized worker threads in the `SymGraphController`:

| Workflow | Key Components | Description |
| :--- | :--- | :--- |
| **Push** | `PushWorker`, `SymbolExport` | Exports local symbols and graph data. Supports "Full" or "Function" scopes. |
| **Pull** | `PullPreviewWorker`, `ApplySymbolsWorker` | Previews remote changes, detects conflicts, and merges data into the local database. |
| **Upload** | `UploadWorker` | Uploads the raw binary bytes to the remote server if it does not already exist. |

#### Conflict Resolution Pipeline
When pulling data, the `SymGraphService` generates a `PullPreviewResult` containing a list of `ConflictEntry` objects. These entries categorize changes into:
*   **NEW:** Data exists remotely but not locally.
*   **CONFLICT:** Data exists in both places with different values.
*   **SAME:** Data is identical in both locations.

For details on the merge policies (Upsert, Replace, Prefer Local), see [SymGraph Controller & Graph Merging](#8.2).

### Code-to-System Mapping

The following diagram bridges the high-level collaboration concepts to the specific classes and methods implemented in the codebase.

```mermaid
classDiagram
    class SymGraphController {
        +query_binary()
        +push_data()
        +pull_preview()
        +apply_symbols()
    }
    
    class SymGraphService {
        +create_binary_revision()
        +push_symbols_chunked()
        +get_pull_preview()
        +upload_binary()
    }

    class SymGraphModels {
        <<DataModel>>
        +Symbol
        +GraphNode
        +ConflictEntry
        +PushResult
    }

    SymGraphController ..> SymGraphService : Uses for API calls
    SymGraphService ..> SymGraphModels : Returns/Accepts
    SymGraphController ..> QueryWorker : Spawns [src/controllers/symgraph_controller.py:77-81]
    SymGraphController ..> PushWorker : Spawns [src/controllers/symgraph_controller.py:131-135]
```
**Sources:** [src/controllers/symgraph_controller.py:50-160](), [src/services/symgraph_service.py:103-120](), [src/services/models/symgraph_models.py:13-35]()

### Component Interaction

The interaction between the UI and the background services is managed via signals and worker threads to prevent the Binary Ninja UI from freezing during long-running network operations.

1.  **Request:** User clicks "Refresh" or "Push" in `SymGraphTabView`.
2.  **Orchestration:** `SymGraphController` initiates the appropriate `QThread` (e.g., `PushWorker`).
3.  **Execution:** The worker thread calls `SymGraphService` methods which use `httpx` for async communication with the API [src/services/symgraph_service.py:17-20]().
4.  **Completion:** The worker emits a `finished` or `error` signal back to the controller, which updates the view.

### Child Pages
*   [SymGraph API Client & Data Models](#8.1): Detailed documentation of the `SymGraphService` and the data structures used for communication.
*   [SymGraph Controller & Graph Merging](#8.2): Deep dive into the threading model, conflict resolution logic, and the graph merge pipeline.

**Sources:** [src/controllers/symgraph_controller.py:1-160](), [src/services/symgraph_service.py:1-210](), [src/services/models/symgraph_models.py:1-220](), [src/views/symgraph_tab_view.py:1-180]()

---

