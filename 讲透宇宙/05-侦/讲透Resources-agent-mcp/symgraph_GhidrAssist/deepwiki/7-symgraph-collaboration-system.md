<!-- source: DeepWiki mcp.deepwiki.com · repo symgraph/GhidrAssist · page 7 SymGraph Collaboration System · fetched 2026-11-16 -->

# SymGraph Collaboration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrassist/core/SymGraphController.java](src/main/java/ghidrassist/core/SymGraphController.java)
- [src/main/java/ghidrassist/services/symgraph/SymGraphModels.java](src/main/java/ghidrassist/services/symgraph/SymGraphModels.java)
- [src/main/java/ghidrassist/services/symgraph/SymGraphService.java](src/main/java/ghidrassist/services/symgraph/SymGraphService.java)
- [src/main/java/ghidrassist/ui/tabs/SymGraphTab.java](src/main/java/ghidrassist/ui/tabs/SymGraphTab.java)
- [src/main/java/ghidrassist/workers/SymGraphPullWorker.java](src/main/java/ghidrassist/workers/SymGraphPullWorker.java)

</details>



The **SymGraph Collaboration System** is a cloud-synchronization framework within GhidrAssist that enables reverse engineers to share binary analysis metadata, symbols, and knowledge graph structures. It provides a centralized repository for analysis results, allowing teams to push local discoveries and pull updates from others, complete with conflict resolution and versioning.

## System Overview

SymGraph bridges the gap between individual Ghidra projects and a shared knowledge base. It uses a REST API to communicate with a central service, handling complex data structures like function signatures, variables, types, and the semantic relationships stored in the [Graph-RAG Knowledge System](#4).

### Key Capabilities
*   **Symbol Sharing**: Synchronize function names, variable names, data types, and comments [src/main/java/ghidrassist/services/symgraph/SymGraphModels.java:137-146]().
*   **Graph Synchronization**: Export and import entire semantic graph structures, including nodes, edges, and community assignments [src/main/java/ghidrassist/workers/SymGraphPullWorker.java:147-155]().
*   **Binary Fingerprinting**: Uses SHA256 and GNU BuildID to ensure metadata is applied to the correct binary [src/main/java/ghidrassist/core/SymGraphController.java:96-100]().
*   **Conflict Resolution**: A 4-phase pull pipeline that identifies differences between local and remote analysis, allowing users to select specific changes to apply [src/main/java/ghidrassist/workers/SymGraphPullWorker.java:178-185]().

### High-Level Architecture

The following diagram illustrates the interaction between the Ghidra environment and the SymGraph cloud service.

**SymGraph Communication Flow**
```mermaid
graph TD
    subgraph "Ghidra Client"
        A["SymGraphTab (UI)"] -- "User Actions" --> B["SymGraphController"]
        B -- "Async Tasks" --> C["SymGraphPullWorker"]
        B -- "Async Tasks" --> D["SymGraphApplyWorker"]
        C -- "Conflict Detection" --> A
    end

    subgraph "Cloud Service"
        E["SymGraphService (REST Client)"] -- "HTTP/JSON" --> F["SymGraph API"]
        F -- "Persistence" --> G[("Remote Database")]
    end

    B -- "API Calls" --> E
    C -- "Fetch Data" --> E
    D -- "Apply Changes" --> H["Ghidra Program DB"]
```
**Sources:** [src/main/java/ghidrassist/core/SymGraphController.java:41-60](), [src/main/java/ghidrassist/services/symgraph/SymGraphService.java:31-43](), [src/main/java/ghidrassist/ui/tabs/SymGraphTab.java:24-30]()

---

## Component Breakdown

### 1. SymGraph Controller & Service
The `SymGraphController` acts as the primary orchestrator for the collaboration subsystem. It manages the state of push/pull operations and interfaces with the `SymGraphService`, which handles the low-level REST communication.

*   **Push Pipeline**: Validates binary identity, creates a new `BinaryRevision`, and transmits chunked symbols and graph data [src/main/java/ghidrassist/core/SymGraphController.java:52-60]().
*   **Service Layer**: Implements exponential backoff for rate limiting, TLS bypass for internal deployments, and URI normalization [src/main/java/ghidrassist/services/symgraph/SymGraphService.java:38-40, 72-79]().

For details, see **[SymGraph Controller & Service](#7.1)**.

### 2. Data Models & Workers
The system relies on a set of robust data models defined in `SymGraphModels` to represent the complex state of a binary's analysis.

*   **Data Models**: Includes `Symbol`, `GraphExport`, `ConflictEntry`, and `BinaryRevision` [src/main/java/ghidrassist/services/symgraph/SymGraphModels.java:111, 137, 260]().
*   **Pull Worker**: A background task that fetches remote data in four phases: Symbols, Graph Data, Documents, and Conflict Building [src/main/java/ghidrassist/workers/SymGraphPullWorker.java:111-185]().
*   **Apply Worker**: Responsible for the transactional application of selected changes to the Ghidra database [src/main/java/ghidrassist/workers/SymGraphApplyWorker.java:22]().

For details, see **[SymGraph Data Models, UI & Workers](#7.2)**.

---

## Data Transformation Mapping

This diagram maps the natural language concepts of "Sharing Analysis" to the specific code entities that handle the data transformation.

**Collaboration Data Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        NL1["'Share my function names'"]
        NL2["'Update from team'"]
        NL3["'Resolve conflicts'"]
    end

    subgraph "Code Entity Space"
        CE1["SymGraphModels.Symbol"]
        CE2["SymGraphPullWorker"]
        CE3["SymGraphModels.ConflictEntry"]
        CE4["SymGraphService.pushSymbols()"]
    end

    NL1 --> CE4
    CE4 --> CE1
    NL2 --> CE2
    CE2 --> CE3
    NL3 --> CE3
```
**Sources:** [src/main/java/ghidrassist/services/symgraph/SymGraphModels.java:137-146](), [src/main/java/ghidrassist/workers/SymGraphPullWorker.java:178-185](), [src/main/java/ghidrassist/services/symgraph/SymGraphService.java:310-315]()

## UI Integration

The `SymGraphTab` provides a unified interface for managing the collaboration lifecycle. It features an overview panel for binary status, a "Fetch" tab for pulling updates with a detailed conflict table, and a "Push" tab for publishing local analysis [src/main/java/ghidrassist/ui/tabs/SymGraphTab.java:56-127]().

| UI Component | Code Reference | Purpose |
| :--- | :--- | :--- |
| **Conflict Table** | `conflictTable` | Displays differences between local and remote symbols [src/main/java/ghidrassist/ui/tabs/SymGraphTab.java:81]() |
| **Push Config** | `PushScope` | Toggle between full binary or current function scope [src/main/java/ghidrassist/services/symgraph/SymGraphModels.java:34-36]() |
| **Merge Policy** | `graphMergePolicy` | Defines how to handle graph node collisions (upsert, replace, etc.) [src/main/java/ghidrassist/ui/tabs/SymGraphTab.java:140]() |

**Sources:** [src/main/java/ghidrassist/ui/tabs/SymGraphTab.java:24-143](), [src/main/java/ghidrassist/services/symgraph/SymGraphModels.java:10-50]()

---

