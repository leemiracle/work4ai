<!-- source: DeepWiki mcp.deepwiki.com · repo symgraph/IDAssist · page 7 SymGraph Collaboration · fetched 2026-11-16 -->

# SymGraph Collaboration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/controllers/symgraph_controller.py](src/controllers/symgraph_controller.py)
- [src/services/models/symgraph_models.py](src/services/models/symgraph_models.py)
- [src/services/streaming/streaming_renderer.py](src/services/streaming/streaming_renderer.py)
- [src/services/symgraph_service.py](src/services/symgraph_service.py)
- [src/views/symgraph_tab_view.py](src/views/symgraph_tab_view.py)

</details>



The SymGraph Collaboration features in IDAssist enable users to synchronize their analysis data—including symbols, documents, and semantic graphs—with a remote SymGraph platform. This facilitates collaborative reverse engineering efforts, allowing teams to share and merge their findings efficiently. The integration supports querying existing binary information, pushing local analysis to the remote platform, and pulling remote changes into the local IDA Pro database.

This page provides a high-level overview of the SymGraph integration. For detailed information on specific components, please refer to the child pages:

- [SymGraphService HTTP Client](#7.1) — Covers the client-side communication with the SymGraph API.
- [Sync Workers and Conflict Resolution](#7.2) — Explains the background processes and strategies for handling data discrepancies.
- [SymGraph Data Models and Tab View](#7.3) — Describes the data structures used and the user interface for interaction.

## Architecture Overview

The SymGraph collaboration functionality is primarily managed by the `SymGraphController` [src/controllers/symgraph_controller.py:3-7]() and interacts with the `SymGraphService` [src/services/symgraph_service.py:3-7]() for API communication. The user interface is provided by the `SymGraphTabView` [src/views/symgraph_tab_view.py:3-6](). This separation ensures a clear MVC (Model-View-Controller) pattern, where the controller orchestrates data flow between the view and the service layer.

The core workflow involves:
1.  **Querying**: Checking the status of the current binary on the remote SymGraph platform.
2.  **Pushing**: Uploading local analysis data (symbols, documents, graph data) to SymGraph.
3.  **Pulling/Importing**: Retrieving analysis data from SymGraph and applying it to the local IDB, with conflict resolution mechanisms.

### SymGraph Collaboration Component Diagram

```mermaid
graph TD
    subgraph "IDAssist Plugin"
        A[SymGraphTabView] --> B(SymGraphController);
        B --> C(SymGraphService);
        B --> D(AsyncWorker);
        B --> E(QueryWorker);
        B --> F(UploadWorker);
        B --> G(PushWorker);
        B --> H(PullPreviewWorker);
        B --> I(ApplySymbolsWorker);
        C --> J(settings_service);
        C --> K(symgraph_models);
        B --> L(analysis_db_service);
        B --> M(GraphStore);
    end

    subgraph "SymGraph Platform (Remote)"
        N[SymGraph API]
    end

    C -- HTTP/S --> N;

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
    style M fill:#ace,stroke:#333,stroke-width:2px
    style N fill:#f9f,stroke:#333,stroke-width:2px
```
Sources:
- [src/controllers/symgraph_controller.py:3-7]()
- [src/services/symgraph_service.py:3-7]()
- [src/views/symgraph_tab_view.py:3-6]()
- [src/controllers/symgraph_controller.py:48-73]()
- [src/controllers/symgraph_controller.py:75-99]()
- [src/controllers/symgraph_controller.py:101-126]()
- [src/controllers/symgraph_controller.py:128-194]()
- [src/controllers/symgraph_controller.py:196-260]()
- [src/controllers/symgraph_controller.py:262-300]()
- [src/services/symgraph_service.py:21-28]()
- [src/services/settings_service.py]()
- [src/services/analysis_db_service.py]()
- [src/services/graphrag/graph_store.py]()

## SymGraphService HTTP Client

The `SymGraphService` [src/services/symgraph_service.py:89-108]() acts as the primary interface for IDAssist to communicate with the remote SymGraph API. It handles HTTP requests using the `httpx` library [src/services/symgraph_service.py:17-20](), manages authentication via API keys [src/services/symgraph_service.py:147-154](), and constructs appropriate headers [src/services/symgraph_service.py:156-165](). This service is responsible for all network interactions, including querying binary statistics, uploading raw binaries, pushing analysis data (symbols, documents, graphs), and pulling data. It also includes error handling for network issues, authentication failures, and API-specific errors [src/services/symgraph_service.py:59-87]().

A key aspect of the `SymGraphService` is its handling of binary revisions and fingerprints. When pushing data, it can create new binary revisions [src/controllers/symgraph_controller.py:178-183]() and associate fingerprints with the binary to ensure data integrity and versioning. For details, see [SymGraphService HTTP Client](#7.1).

Sources:
- [src/services/symgraph_service.py:89-108]()
- [src/services/symgraph_service.py:17-20]()
- [src/services/symgraph_service.py:147-154]()
- [src/services/symgraph_service.py:156-165]()
- [src/services/symgraph_service.py:59-87]()
- [src/controllers/symgraph_controller.py:178-183]()

## Sync Workers and Conflict Resolution

Synchronization operations with SymGraph are performed asynchronously using dedicated worker threads, all inheriting from `QThread` [src/controllers/symgraph_controller.py:48-73](). This prevents the IDA Pro UI from freezing during potentially long-running network operations. The `SymGraphController` [src/controllers/symgraph_controller.py:3-7]() orchestrates these workers:

-   `QueryWorker` [src/controllers/symgraph_controller.py:75-99](): Fetches binary information and available revisions from SymGraph.
-   `UploadWorker` [src/controllers/symgraph_controller.py:101-126](): Handles the upload of the raw binary file.
-   `PushWorker` [src/controllers/symgraph_controller.py:128-194](): Pushes local symbols, documents, and graph data to SymGraph. It supports different `PushScope`s [src/services/models/symgraph_models.py:21-24]() (e.g., `FULL_BINARY` or `CURRENT_FUNCTION`) and can ensure the binary is uploaded first if needed [src/controllers/symgraph_controller.py:168-176]().
-   `PullPreviewWorker` [src/controllers/symgraph_controller.py:196-260](): Retrieves a preview of remote changes, identifying `ConflictEntry`s [src/services/models/symgraph_models.py:301-317]() and their `ConflictAction`s [src/services/models/symgraph_models.py:13-18]() (e.g., `NEW`, `CONFLICT`, `SAME`, `LOCAL_ONLY`).
-   `ApplySymbolsWorker` [src/controllers/symgraph_controller.py:262-300](): Applies selected remote changes to the local IDB, respecting user-defined merge policies.

Conflict resolution is a critical part of the pull process. When `PullPreviewWorker` identifies discrepancies, the `SymGraphTabView` [src/views/symgraph_tab_view.py:3-6]() presents these conflicts to the user, allowing them to choose actions for each entry. For details, see [Sync Workers and Conflict Resolution](#7.2).

Sources:
- [src/controllers/symgraph_controller.py:48-73]()
- [src/controllers/symgraph_controller.py:3-7]()
- [src/controllers/symgraph_controller.py:75-99]()
- [src/controllers/symgraph_controller.py:101-126]()
- [src/controllers/symgraph_controller.py:128-194]()
- [src/services/models/symgraph_models.py:21-24]()
- [src/controllers/symgraph_controller.py:168-176]()
- [src/controllers/symgraph_controller.py:196-260]()
- [src/services/models/symgraph_models.py:301-317]()
- [src/services/models/symgraph_models.py:13-18]()
- [src/controllers/symgraph_controller.py:262-300]()
- [src/views/symgraph_tab_view.py:3-6]()

## SymGraph Data Models and Tab View

The `symgraph_models` module [src/services/models/symgraph_models.py:1-6]() defines the Data Transfer Objects (DTOs) used for communication with the SymGraph API. These include `BinaryStats` [src/services/models/symgraph_models.py:73-114](), `BinaryRevision` [src/services/models/symgraph_models.py:138-162](), `Symbol` [src/services/models/symgraph_models.py:165-209](), `Document` [src/services/models/symgraph_models.py:320-344](), `GraphNode` [src/services/models/symgraph_models.py:347-371](), `GraphEdge` [src/services/models/symgraph_models.py:374-398](), and various result objects like `QueryResult` [src/services/models/symgraph_models.py:401-416]() and `PullPreviewResult` [src/services/models/symgraph_models.py:470-485](). These models include parsing logic (`from_dict` class methods) to convert raw API responses into structured Python objects.

The `SymGraphTabView` [src/views/symgraph_tab_view.py:39-40]() provides the user interface within IDA Pro for interacting with SymGraph. It features an overview section displaying local and remote binary status [src/views/symgraph_tab_view.py:93-175](), and separate tabs for "Import From SymGraph" and "Publish To SymGraph" [src/views/symgraph_tab_view.py:87-88](). The view uses signals to communicate user actions (e.g., `query_requested`, `push_execute_requested`) to the `SymGraphController` [src/views/symgraph_tab_view.py:50-59](). It also displays preview tables for symbols, documents, and graph data, allowing users to review changes before applying or pushing them. For details, see [SymGraph Data Models and Tab View](#7.3).

### SymGraph Data Flow Diagram

```mermaid
graph TD
    subgraph "IDA Pro (Local)"
        A[SymGraphTabView] -- "User Actions (Signals)" --> B(SymGraphController);
        B -- "Extract Local Data" --> C(IDA API);
        B -- "Read/Write Local DB" --> D(analysis_db_service);
        B -- "Read/Write Graph Store" --> E(GraphStore);
        B -- "Get Binary Hash" --> F(get_binary_hash);
        B -- "Get Settings" --> G(settings_service);
    end

    subgraph "IDAssist Services"
        H[SymGraphService] -- "API Calls" --> I(SymGraph Platform);
        B -- "Call API Methods" --> H;
    end

    subgraph "SymGraph Platform (Remote)"
        I[SymGraph API]
    end

    subgraph "Data Models"
        J(symgraph_models.Symbol)
        K(symgraph_models.Document)
        L(symgraph_models.GraphNode)
        M(symgraph_models.GraphEdge)
        N(symgraph_models.ConflictEntry)
        O(symgraph_models.QueryResult)
        P(symgraph_models.PushResult)
        Q(symgraph_models.PullPreviewResult)
    end

    H -- "Uses" --> J;
    H -- "Uses" --> K;
    H -- "Uses" --> L;
    H -- "Uses" --> M;
    H -- "Uses" --> N;
    H -- "Uses" --> O;
    H -- "Uses" --> P;
    H -- "Uses" --> Q;

    B -- "Processes" --> J;
    B -- "Processes" --> K;
    B -- "Processes" --> L;
    B -- "Processes" --> M;
    B -- "Processes" --> N;
    B -- "Processes" --> O;
    B -- "Processes" --> P;
    B -- "Processes" --> Q;

    A -- "Displays" --> O;
    A -- "Displays" --> N;
    A -- "Displays" --> P;
    A -- "Displays" --> Q;

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#f9f,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
    style M fill:#ace,stroke:#333,stroke-width:2px
    style N fill:#ace,stroke:#333,stroke-width:2px
    style O fill:#ace,stroke:#333,stroke-width:2px
    style P fill:#ace,stroke:#333,stroke-width:2px
    style Q fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
- [src/services/models/symgraph_models.py:1-6]()
- [src/services/models/symgraph_models.py:73-114]()
- [src/services/models/symgraph_models.py:138-162]()
- [src/services/models/symgraph_models.py:165-209]()
- [src/services/models/symgraph_models.py:320-344]()
- [src/services/models/symgraph_models.py:347-371]()
- [src/services/models/symgraph_models.py:374-398]()
- [src/services/models/symgraph_models.py:401-416]()
- [src/services/models/symgraph_models.py:470-485]()
- [src/views/symgraph_tab_view.py:39-40]()
- [src/views/symgraph_tab_view.py:93-175]()
- [src/views/symgraph_tab_view.py:87-88]()
- [src/views/symgraph_tab_view.py:50-59]()

---

