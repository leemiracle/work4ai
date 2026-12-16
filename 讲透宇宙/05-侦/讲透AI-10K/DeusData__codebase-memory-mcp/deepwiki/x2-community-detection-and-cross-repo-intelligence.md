<!-- source: DeepWiki mcp.deepwiki.com · repo DeusData/codebase-memory-mcp · extra page Community Detection and Cross-Repo Intelligence · fetched 2026-11-19 -->

# Community Detection and Cross-Repo Intelligence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/hooks/pre-commit](scripts/hooks/pre-commit)
- [scripts/lint-tidy-diff.sh](scripts/lint-tidy-diff.sh)
- [scripts/security-allowlist.txt](scripts/security-allowlist.txt)
- [scripts/security-audit.sh](scripts/security-audit.sh)
- [scripts/security-network-source-audit.py](scripts/security-network-source-audit.py)
- [src/pipeline/pass_cross_repo.c](src/pipeline/pass_cross_repo.c)
- [src/pipeline/pass_cross_repo.h](src/pipeline/pass_cross_repo.h)
- [src/pipeline/pass_githistory.c](src/pipeline/pass_githistory.c)
- [tests/test_cross_repo.c](tests/test_cross_repo.c)

</details>



This page details the implementation of **community detection** using Louvain clustering within the MCP indexing pipeline and the **cross-repository intelligence** that links code entities across different projects. It covers:

- The Louvain clustering technique to group related code entities into communities.
- Persistence of `Community` nodes and `MEMBER_OF` edges in the graph store.
- Git history analysis via the `pass_githistory` for file churn and co-change edges.
- The `pass_cross_repo` implementation for creating bidirectional cross-repository edges like `CROSS_HTTP_CALLS`.

---

## Overview

Community detection and cross-repo intelligence enhance the knowledge graph by exposing high-level structural clusters and inter-project linkages. Two modes of Louvain clustering occur: one embedded in the indexing pipeline that writes communities to the persistent store, and one on-demand during architecture queries that combines multiple edge types. Git history churn and cross-repo communication (e.g., HTTP or async messages) are incorporated via specialized passes that generate supplementary edges.

| Feature                  | Implementation        | Input Edges / Data                    | Outputs                                        |
|--------------------------|-----------------------|-------------------------------------|------------------------------------------------|
| Louvain Clustering       | Indexing pipeline     | `CALLS` edges                       | `Community` nodes, `MEMBER_OF` edges           |
| Louvain Clustering       | Architecture query     | `CALLS`, `HTTP_CALLS`, `ASYNC_CALLS` | `cbm_architecture_info_t` clusters and metrics |
| Git History Analysis     | `pass_githistory.c`   | Git logs (commit file changes)      | `FILE_CHANGES_WITH` edges between `File` nodes |
| Cross-Repo Intelligence  | `pass_cross_repo.c`   | Routes, Channels, async calls        | Bidirectional `CROSS_HTTP_CALLS`, `CROSS_ASYNC_CALLS`, `CROSS_CHANNEL` edges |

Sources: [src/pipeline/pass_githistory.c:1-82](), [src/pipeline/pass_cross_repo.c:1-11](), [src/pipeline/pass_cross_repo.h:1-45]()

---

## Louvain Clustering in the Indexing Pipeline

### Process Flow

Community detection during the indexing pipeline identifies clusters of densely connected code entities based on `CALLS` relationships. It runs after semantic edges have been populated.

**Pipeline Flow**

```mermaid
flowchart TD
    A["Indexing Pipeline Controller"]
    B["Load cbm_store_t instance"]
    C["Query for CALLS edges between Function/method nodes"]
    D{"Edges found?"}
    E["Build undirected adjacency map from CALLS edges"]
    F["Run Louvain clustering algorithm"]
    G["Filter out singleton communities"]
    H["Buffer results in cbm_gbuf_t"]
    I["Insert new Community nodes into the store"]
    J["Create MEMBER_OF edges from member nodes to Communities"]
    K["Persist changes"]
    L["Pass complete"]

    A --> B --> C --> D
    D -- Yes --> E --> F --> G --> H
    H --> I --> J --> K --> L
    D -- No --> L
```

The Louvain algorithm groups nodes with maximal modularity, exposing tight communities in the code structure. Singletons (communities with only one member) are excluded to reduce noise.

### Storing Communities and Membership

- For each identified community, a `Community` node is created with a representative name (often derived from the most central member).
- `MEMBER_OF` edges link each member node to its respective community node.
- These edges are stored persistently in the MCP SQLite-backed graph store to facilitate fast queries later.

Sources: [src/pipeline/pass_cross_repo.c:1-11](), [src/pipeline/pass_cross_repo.c:8-10]()

---

## Git History Churn and Co-Change Analysis (`pass_githistory.c`)

The `pass_githistory.c` module analyzes Git commit logs to infer files that commonly change together (file co-change analysis). This augments static call-based edges with historical coupling data.

### How It Works

- Executes `git log --name-only --since=1 year ago` limited to a maximum commit count (default 10,000) [src/pipeline/pass_githistory.c:128-131]().
- Skips commits changing more than 20 files (`GH_MAX_FILES`), which likely correspond to refactorings or merges [src/pipeline/pass_githistory.c:15]().
- Builds a data structure to count how often file pairs changed together.
- Requires at least 3 co-change occurrences (`GH_MIN_COMMITS`) and a minimum coupling score of 0.3 (`MIN_COUPLING_SCORE`) to generate edges.
- Creates `FILE_CHANGES_WITH` edges between `File` nodes that pass the threshold.

### Filtering Trackable Files

To avoid noise, certain paths and files are excluded:

- Directories such as `.git/`, `node_modules/`, `vendor/`, `__pycache__/`, `.cache/`
- Lock files like `package-lock.json`, `Cargo.lock`, `Gemfile.lock`
- Non-source extensions such as `.lock`, `.map`, `.png`, `.wasm`, `.min.js`

This filtering is encapsulated in the `cbm_is_trackable_file` function [src/pipeline/pass_githistory.c:49-82]().

Sources: [src/pipeline/pass_githistory.c:1-82](), [src/pipeline/pass_githistory.c:128-132]()

---

## Cross-Repository Intelligence (`pass_cross_repo.c`)

Cross-repo intelligence matches inter-service and inter-project interactions across multiple indexed projects stored on disk, connecting producers and consumers beyond a single codebase.

### Supported Relationships

- **HTTP Calls:** Matches outgoing `HTTP_CALLS` edges in one project to `Route` nodes in another.
- **Async Messages:** Matches `EMITS` and `LISTENS_ON` edges on `Channel` nodes across projects.
- **gRPC and Other Protocols:** Supports cross-repo edges like `CROSS_GRPC_CALLS`, `CROSS_GRAPHQL_CALLS`, `CROSS_TRPC_CALLS`.
- **Bidirectional Edges:** For each discovered cross-project link, writes `CROSS_*` edges into both source and target project SQLite databases, enabling visibility from either side.

### Entry Points and APIs

- `cbm_cross_repo_match` runs the matching given a source project and a list of target projects or `"*"` for all.
- `cbm_cross_repo_match_cancellable` supports cancellation-aware execution.
- These functions open source and target project graph stores, query relevant edge nodes (e.g., `HTTP_CALLS`, `EMITS`), and attempt to find matching destination nodes in other projects by qualified name canonicalization.

### Matching Logic

- For each edge like `HTTP_CALLS` in the source project, lookup the target Route qualified name in other projects.
- For Channels with `EMITS` edges, find matching listeners across repos (and vice versa).
- Construct JSON properties with target project, function, file metadata for the new `CROSS_*` edge.
- Insert edges symmetrically in source and target databases.

**Cross-Repo Matching Example**

```mermaid
flowchart LR
    subgraph "Project_Client (client/orders.py)"
        FuncClient["Function: fetch_order"]
        EdgeHTTPCalls["HTTP_CALLS Edge"]
        RouteClient["Route: __route__GET__/api/orders/{}"]
        FuncClient --> EdgeHTTPCalls --> RouteClient
    end

    subgraph "Project_Server (server/app.py)"
        RouteServer["Route: __route__GET__/api/orders/{}"]
        EdgeHandles["HANDLES Edge"]
        FuncServer["Function: get_order"]
        RouteServer --> EdgeHandles --> FuncServer
    end

    EdgeHTTPCalls -. pass_cross_repo.c .-> CrossEdge["CROSS_HTTP_CALLS Edge"]
    CrossEdge -- "target_project: Project_Server" --> FuncServer
```

This cross-linking significantly enhances reasoning about distributed systems and multi-service architectures.

### Implementation Notes

- Project databases are discovered in the cache directory.
- Safety checks ensure only projects with a valid single primary project row are accessed [src/pipeline/pass_cross_repo.c:123-154]().
- JSON property extraction helps encode edge metadata consistently [src/pipeline/pass_cross_repo.c:180-200]().

Sources: [src/pipeline/pass_cross_repo.c:1-200](), [tests/test_cross_repo.c:5-165](), [src/pipeline/pass_cross_repo.h:1-45]()

---

## On-Demand Architecture Queries (`get_architecture`)

The Louvain clustering performed on-demand for the `get_architecture` tool differs slightly:

- Uses a richer graph that includes `CALLS`, `HTTP_CALLS`, and `ASYNC_CALLS` edges.
- Supports detection of hotspots based on fan-in/fan-out call metrics.
- Incorporates entry points and risk classifications at community granularity.
- Produces a `cbm_architecture_info_t` object returned to callers for visualization/UI.

---

## Edge Types Related to Community Detection & Cross-Repo Intelligence

| Edge Type        | Description                                                          | Source File                    |
|------------------|----------------------------------------------------------------------|-------------------------------|
| `MEMBER_OF`      | Connects code entities (functions, methods) to their Louvain `Community` | [src/pipeline/pass_cross_repo.c:8-10]()       |
| `FILE_CHANGES_WITH` | Captures files changed together frequently in Git commits          | [src/pipeline/pass_githistory.c:5-6]()          |
| `CROSS_HTTP_CALLS` | Cross-repo HTTP call edges connecting HTTP caller and handler projects | [src/pipeline/pass_cross_repo.c:5-6]()          |
| `CROSS_ASYNC_CALLS`| Cross-repo async message links across projects                      | [src/pipeline/pass_cross_repo.c:6-7]()          |
| `CROSS_CHANNEL`    | Links emitters and listeners across repositories via channels      | [src/pipeline/pass_cross_repo.c:6-8]()          |
| `CROSS_GRPC_CALLS` | Links gRPC clients to server services across repos                  | [src/pipeline/pass_cross_repo.c:3-5]()          |

---

## Summary Diagrams Connecting Natural Language to Code Entities

### 1) Louvain Clustering Pipeline Walkthrough

```mermaid
flowchart TD
    Pipeline["Indexing Pipeline"]
    PassSemanticEdges["pass_semantic_edges.c"]
    Store["cbm_store_t (SQLite DB)"]
    LouvainAlgo["Louvain Clustering Algorithm"]
    CommunityNodes["Community nodes"]
    MemberOfEdges["MEMBER_OF edges"]

    Pipeline --> PassSemanticEdges --> Store
    Store --> LouvainAlgo
    LouvainAlgo --> CommunityNodes
    LouvainAlgo --> MemberOfEdges
    CommunityNodes --> Store
    MemberOfEdges --> Store
```

Labels:

- `pass_semantic_edges.c` performs pass that calls Louvain code.
- `cbm_store_t` represents persistent graph store.
- `Community nodes` & `MEMBER_OF edges` are persisted output.

---

### 2) Cross-Repo Matching Linking Projects

```mermaid
graph LR
    SourceProj["Source Project DB (.db)"]
    TargetProj["Target Project DB (.db)"]
    CrossRepoPass["pass_cross_repo.c"]
    HTTPCallsEdge["HTTP_CALLS edge in Source"]
    RouteNode["Route node in Target"]
    CrossEdgeSrc["CROSS_HTTP_CALLS edge (source side)"]
    CrossEdgeTgt["CROSS_HTTP_CALLS edge (target side)"]

    CrossRepoPass --> SourceProj
    CrossRepoPass --> TargetProj
    SourceProj --> HTTPCallsEdge
    TargetProj --> RouteNode
    HTTPCallsEdge --> CrossEdgeSrc
    RouteNode --> CrossEdgeTgt
    CrossEdgeSrc --- CrossEdgeTgt
```

Labels:

- The pass loads source and target project SQLite stores.
- Finds matching qualified names between HTTP callers and Route handlers.
- Writes bidirectional `CROSS_HTTP_CALLS` edges into both DBs.

---

# References

- `pass_githistory.c` — Git churn/co-change pass (src/pipeline/pass_githistory.c:1-82, 128-132)  
- `pass_cross_repo.c` and `pass_cross_repo.h` — Cross-repo link pass (src/pipeline/pass_cross_repo.c:1-200, src/pipeline/pass_cross_repo.h:1-46)  
- Tests for cross-repo matching (tests/test_cross_repo.c:5-165)  

---

This concludes the detailed technical documentation of the community detection and cross-repository intelligence features within the MCP indexing pipeline.

---

