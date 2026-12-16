# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [TESTING.md](TESTING.md)
- [dist/bundle/BUNDLE_LICENSES.in](dist/bundle/BUNDLE_LICENSES.in)
- [dist/download_bundle_language_packs.sh](dist/download_bundle_language_packs.sh)
- [manual/chinese/Changelog.md](manual/chinese/Changelog.md)
- [manual/chinese/Integration/Grafana.md](manual/chinese/Integration/Grafana.md)
- [manual/chinese/Introduction.md](manual/chinese/Introduction.md)
- [manual/english/Changelog.md](manual/english/Changelog.md)
- [manual/english/Integration/Grafana.md](manual/english/Integration/Grafana.md)
- [manual/english/Introduction.md](manual/english/Introduction.md)
- [manual/russian/Changelog.md](manual/russian/Changelog.md)
- [manual/russian/Integration/Grafana.md](manual/russian/Integration/Grafana.md)
- [manual/russian/Introduction.md](manual/russian/Introduction.md)
- [misc/build-local-test-kit.sh](misc/build-local-test-kit.sh)
- [src/gtests/gtests_rtstuff.cpp](src/gtests/gtests_rtstuff.cpp)
- [src/indexer.cpp](src/indexer.cpp)
- [src/searchd.cpp](src/searchd.cpp)
- [src/sphinx.cpp](src/sphinx.cpp)
- [src/sphinx.h](src/sphinx.h)
- [src/sphinxexpr.cpp](src/sphinxexpr.cpp)
- [src/sphinxexpr.h](src/sphinxexpr.h)
- [src/sphinxexpr.y](src/sphinxexpr.y)
- [src/sphinxfilter.cpp](src/sphinxfilter.cpp)
- [src/sphinxfilter.h](src/sphinxfilter.h)
- [src/sphinxint.h](src/sphinxint.h)
- [src/sphinxpq.cpp](src/sphinxpq.cpp)
- [src/sphinxpq.h](src/sphinxpq.h)
- [src/sphinxrt.cpp](src/sphinxrt.cpp)
- [src/sphinxrt.h](src/sphinxrt.h)
- [src/sphinxsearch.cpp](src/sphinxsearch.cpp)
- [src/sphinxsearch.h](src/sphinxsearch.h)
- [src/sphinxsort.cpp](src/sphinxsort.cpp)
- [src/sphinxstd.h](src/sphinxstd.h)
- [src/sphinxutils.cpp](src/sphinxutils.cpp)
- [src/sphinxutils.h](src/sphinxutils.h)
- [src/testrt.cpp](src/testrt.cpp)
- [src/tests.cpp](src/tests.cpp)
- [test/clt-tests/integrations/grafana/test-integrations-check-grafana-versions.rec](test/clt-tests/integrations/grafana/test-integrations-check-grafana-versions.rec)
- [test/clt-tests/integrations/grafana/test-integrations-test-grafana-versions.rec](test/clt-tests/integrations/grafana/test-integrations-test-grafana-versions.rec)

</details>



## Purpose and Scope

Manticore Search is an open-source, high-performance search engine designed as a fast alternative to Elasticsearch. It provides full-text search capabilities with support for structured data filtering, real-time indexing, distributed search, and high availability through replication. The system is implemented primarily in C++ and consists of a main daemon (`searchd`), command-line tools, and plugin extensions.

This document provides a high-level architectural overview of the Manticore Search codebase. For detailed information about specific subsystems, see:
- Core components and daemon architecture: [Core Components](#2)
- Query processing pipeline: [Query Processing](#3)
- Index structures and storage: [Indexing and Storage](#4)
- Replication and distribution: [High Availability and Distribution](#5)
- Client interfaces: [Client Interfaces and APIs](#6)

**Sources:** [README.md:1-20](), [src/searchd.cpp:1-50](), [src/sphinx.h:1-60]()

---

## System Architecture

Manticore Search is structured around the `searchd` daemon, which serves as the central coordinator for all search operations. The system architecture consists of several major layers, each implemented through specific C++ classes and subsystems.

```mermaid
graph TB
    subgraph "Client Protocols"
        MySQL["MySQL Protocol<br/>Port 9306<br/>netreceive_ql.cpp"]
        HTTP["HTTP/JSON API<br/>Port 9308<br/>searchdhttp.cpp"]
        Binary["Binary Protocol<br/>Port 9312<br/>netreceive_api.cpp"]
    end
    
    subgraph "searchd Daemon"
        Daemon["searchd Entry Point<br/>src/searchd.cpp<br/>Listener_t Management"]
        
        QueryProc["Query Processing<br/>CSphQuery<br/>SqlStmt_t"]
        
        Buddy["Buddy Plugin System<br/>searchdbuddy.cpp<br/>Extended SQL Features"]
    end
    
    subgraph "Index Interface CSphIndex"
        VLN["Plain Index<br/>CSphIndex_VLN<br/>src/sphinx.cpp"]
        RT["RtIndex_c<br/>src/sphinxrt.cpp"]
        PQ["PercolateIndex_c<br/>src/sphinxpq.cpp"]
    end
    
    subgraph "Storage Layer"
        Files["Disk Files<br/>.sph .spi .spd .spp<br/>.spa .spb .spt"]
        Binlog["Binary Log<br/>Binlog::Deinit<br/>RT Persistence"]
        Columnar["Columnar Storage<br/>columnarlib.cpp<br/>MCL Integration"]
    end
    
    subgraph "Search Engine Core"
        ExtRanker["Ranker<br/>ExtRanker_c<br/>src/sphinxsearch.cpp"]
        Sorter["Match Sorter<br/>ISphMatchSorter<br/>src/sphinxsort.cpp"]
        Filter["Filters<br/>ISphFilter<br/>src/sphinxfilter.cpp"]
        Expr["Expressions<br/>ISphExpr<br/>src/sphinxexpr.cpp"]
    end
    
    subgraph "Tools"
        Indexer["indexer<br/>src/indexer.cpp<br/>Batch Indexing"]
        Indextool["indextool<br/>Index Inspection"]
    end
    
    MySQL --> Daemon
    HTTP --> Daemon
    Binary --> Daemon
    
    Daemon --> QueryProc
    QueryProc --> Buddy
    Buddy --> QueryProc
    
    QueryProc --> VLN
    QueryProc --> RT
    QueryProc --> PQ
    
    VLN --> ExtRanker
    RT --> ExtRanker
    PQ --> ExtRanker
    
    ExtRanker --> Filter
    Filter --> Expr
    Expr --> Sorter
    
    VLN --> Files
    RT --> Files
    RT --> Binlog
    RT --> Columnar
    PQ --> Files
    
    Indexer --> Files
    Indextool --> Files
```

**Diagram: Core System Architecture with Code Entity Mapping**

The system processes queries through a layered architecture:

1. **Protocol Layer**: Three protocol handlers accept client connections and parse requests into internal query representations (e.g., `netreceive_ql.cpp` for MySQL protocol).
2. **Daemon Layer**: `searchd` manages `Listener_t` [src/searchd.cpp:133-133](), routes queries via `search_handler.h` [src/searchd.cpp:52-52](), and coordinates index operations.
3. **Index Layer**: Three index types implement the `CSphIndex` interface, each optimized for different use cases.
4. **Search Engine**: Core matching, ranking (`ExtRanker_c`), filtering (`ISphFilter`), and expression evaluation (`ISphExpr`) components.
5. **Storage Layer**: Persistent storage using various file formats and optional columnar compression via the MCL library [src/sphinx.cpp:40-42]().

**Sources:** [src/searchd.cpp:1-120](), [src/sphinx.h:1-100](), [src/sphinxrt.cpp:1-100](), [src/sphinxpq.cpp:1-100](), [src/sphinx.cpp:13-63]()

---

## Index Type Architecture

Manticore Search supports three fundamental index types, each implementing the `CSphIndex` interface defined in `sphinx.h`.

```mermaid
graph TB
    subgraph "CSphIndex Interface"
        IFace["CSphIndex<br/>src/sphinx.h<br/>Virtual interface for all indexes"]
    end
    
    subgraph "CSphIndex_VLN - Plain Disk Index"
        VLN["CSphIndex_VLN<br/>src/sphinx.cpp<br/>Static, batch-built indexes"]
        
        VLN_Files["Index File Components"]
        SPH[".sph - Header<br/>INDEX_MAGIC_HEADER"]
        SPI[".spi - Dictionary<br/>Word IDs + positions"]
        SPD[".spd - Documents<br/>Doclist entries"]
        SPP[".spp - Positions<br/>Hit positions"]
        SPA[".spa - Attributes<br/>Row-wise storage"]
        SPB[".spb - Blobs<br/>MVA + strings"]
        SPT[".spt - Docstore<br/>Original documents"]
        
        VLN --> VLN_Files
        VLN_Files --> SPH
        VLN_Files --> SPI
        VLN_Files --> SPD
        VLN_Files --> SPP
        VLN_Files --> SPA
        VLN_Files --> SPB
        VLN_Files --> SPT
    end
    
    subgraph "RtIndex_c - Real-time Index"
        RT["RtIndex_c<br/>src/sphinxrt.cpp<br/>Live updates + persistence"]
        
        RAM["RAM Layer<br/>RtSegment_t"]
        Seg["m_dWords m_dDocs<br/>m_dHits m_dRows<br/>m_dBlobs"]
        
        Disk["Disk Layer<br/>DiskChunk_c"]
        Chunk["CSphIndex_VLN format<br/>Reuses plain index files"]
        
        BLog["Binlog<br/>src/binlog.cpp<br/>Write-ahead log"]
        
        RT --> RAM
        RT --> Disk
        RT --> BLog
        RAM --> Seg
        Disk --> Chunk
    end
    
    subgraph "PercolateIndex_c - Stored Query Index"
        PQ["PercolateIndex_c<br/>src/sphinxpq.cpp:82-200<br/>Match docs against queries"]
        
        Store["StoredQuery_t<br/>XQQuery_t trees<br/>m_dRejectTerms"]
        
        TermIdx["Term Index<br/>Word → Query IDs<br/>Fast lookup"]
        
        PQ --> Store
        PQ --> TermIdx
    end
    
    IFace -.Implements.-> VLN
    IFace -.Implements.-> RT
    IFace -.Implements.-> PQ
```

**Diagram: Index Type Hierarchy and Storage Structures**

### Index Type Characteristics

| Index Type | Implementation Class | Primary Use Case | Update Strategy | Storage Format |
|------------|---------------------|------------------|-----------------|----------------|
| **Plain** | `CSphIndex_VLN` | Static datasets, batch updates | Rebuild + rotate | Multiple `.sp*` files |
| **Real-time** | `RtIndex_c` | Live data, frequent updates | In-memory segments + disk chunks | RAM segments + VLN chunks + binlog |
| **Percolate** | `PercolateIndex_c` | Stored queries, document matching | Query storage and indexing | Query trees + term index |

**Plain Index (`CSphIndex_VLN`)**: Built by the `indexer` tool [src/indexer.cpp:1-50](). Optimized for read performance with pre-built dictionary and hit position structures identified by `INDEX_MAGIC_HEADER` [src/sphinxint.h:37-37]().

**Real-time Index (`RtIndex_c`)**: Maintains a hybrid architecture with in-memory `RtSegment_t` structures for fast writes and disk-based `DiskChunk_c` components for capacity. The `Binlog` [src/sphinxrt.cpp:33-33]() provides durability.

**Percolate Index (`PercolateIndex_c`)**: Inverts the search model by storing queries (`StoredQuery_t` [src/sphinxpq.cpp:35-49]()) and matching documents against them.

**Sources:** [src/sphinx.h:1-100](), [src/sphinx.cpp:1-200](), [src/sphinxrt.cpp:1-150](), [src/sphinxpq.cpp:35-150](), [src/sphinxint.h:37-40]()

---

## Query Execution Pipeline

All queries flow through a standardized pipeline that transforms requests into ranked result sets.

```mermaid
graph LR
    subgraph "Input Parsing"
        RawQuery["Raw Query String"]
        
        SphinxQLParser["sphinxql.y<br/>Bison/Flex Parser"]
        JSONParser["sphinxjsonquery.cpp<br/>JSON Query Parser"]
        
        RawQuery --> SphinxQLParser
        RawQuery --> JSONParser
    end
    
    subgraph "Query Representation"
        SqlStmt["SqlStmt_t<br/>Parsed Statement"]
        CSphQuery["CSphQuery<br/>Query Object"]
        
        SphinxQLParser --> SqlStmt
        JSONParser --> CSphQuery
        SqlStmt --> CSphQuery
    end
    
    subgraph "Execution"
        Context["CSphQueryContext<br/>src/sphinx.cpp:59-59"]
        
        Ranker["ExtRanker_c<br/>src/sphinxsearch.cpp:139-200<br/>Relevance Scoring"]
        
        Qword["ISphQword<br/>Term Iteration<br/>AdvanceTo"]
        
        Filter["ISphFilter<br/>src/sphinxfilter.h<br/>Attribute Filtering"]
        
        Expr["ISphExpr<br/>src/sphinxexpr.h<br/>Expression Evaluation"]
        
        CSphQuery --> Context
        Context --> Ranker
        Ranker --> Qword
        Qword --> Filter
        Filter --> Expr
    end
    
    subgraph "Result Processing"
        Sorter["ISphMatchSorter<br/>src/sphinxsort.cpp<br/>CSphMatchQueue"]
        
        Matches["CSphMatch array<br/>Sorted Results"]
        
        Expr --> Sorter
        Sorter --> Matches
    end
```

**Diagram: Query Execution Data Flow**

### Execution Stages

1. **Parsing**: Queries enter via `sphinxql.y` (SQL) or `sphinxjsonquery.cpp` (JSON).
2. **Context Setup**: `CSphQueryContext` [src/sphinx.cpp:59-59]() initializes execution state.
3. **Ranking**: `ExtRanker_c` [src/sphinxsearch.cpp:139-200]() orchestrates matching. It drives `ISphQword` [src/sphinxsearch.cpp:56-56]() implementations to iterate document lists.
4. **Filtering**: `ISphFilter` [src/sphinxint.h:17-17]() apply attribute conditions.
5. **Expression Evaluation**: `ISphExpr` [src/sphinxexpr.cpp:140-148]() computes derived attributes.
6. **Sorting**: `ISphMatchSorter` [src/sphinxsort.cpp:180-186]() maintains a priority queue (`CSphMatchQueue` [src/sphinxsort.cpp:87-90]()) of top matches.

**Sources:** [src/sphinxsearch.cpp:139-200](), [src/sphinxsort.cpp:87-112](), [src/sphinxexpr.cpp:140-211](), [src/sphinx.h:45-46]()

---

## Key Subsystems and Components

| Subsystem | Primary Classes/Files | Responsibilities |
|-----------|----------------------|------------------|
| **Daemon** | `searchd.cpp` | Listener management, index registration, signal handling [src/searchd.cpp:133-138]() |
| **Schema** | `CSphSchema`, `schema/schema.h` | Field/attribute definitions and type information [src/sphinx.h:46-47]() |
| **Tokenization** | `ISphTokenizer`, `tokenizer/tokenizer.h` | Text segmentation and normalization [src/indexer.cpp:26-26]() |
| **Dictionary** | `CSphDict`, `dict/dict_base.h` | Word normalization, stemming, and stopwords [src/sphinxint.h:24-24]() |
| **Indexing** | `indexer.cpp`, `CSphSource` | Batch data ingestion and hit collection [src/indexer.cpp:1-50]() |
| **Real-time** | `RtIndex_c`, `RtSegment_t` | Hybrid RAM/Disk indexing with binlog durability [src/sphinxrt.cpp:14-33]() |
| **Searching** | `ExtRanker_c`, `ISphQword` | Query tree evaluation and relevance scoring [src/sphinxsearch.cpp:139-160]() |
| **Sorting** | `ISphMatchSorter`, `CSphMatchQueue` | Top-N selection and ORDER BY evaluation [src/sphinxsort.cpp:87-100]() |
| **Filtering** | `ISphFilter`, `sphinxfilter.cpp` | Attribute-based result set reduction [src/sphinxint.h:17-17]() |
| **Expressions** | `ISphExpr`, `sphinxexpr.cpp` | Function evaluation and JSON field access [src/sphinxexpr.cpp:13-38]() |
| **Storage** | `CSphWriter`, `fileutils.h` | Buffered I/O and file management [src/sphinx.h:89-89]() |
| **Binlog** | `Binlog::Deinit`, `binlog.h` | Write-ahead logging for RT indexes [src/sphinxrt.cpp:33-33]() |

**Sources:** [src/searchd.cpp:1-100](), [src/sphinx.cpp:13-63](), [src/sphinxrt.cpp:1-100](), [src/sphinxsearch.cpp:1-200](), [src/sphinxsort.cpp:1-100](), [src/sphinxexpr.cpp:1-100]()

---

## Summary

Manticore Search is a multi-layered search engine featuring:
- **Three index types** (`CSphIndex_VLN`, `RtIndex_c`, `PercolateIndex_c`) for various update requirements.
- **Standardized pipeline** for ranking, filtering, and sorting query results.
- **Hybrid storage** combining row-wise and columnar formats with binlog persistence.
- **Extensible core** allowing for UDFs, secondary indexes, and custom tokenizers.

For detailed information on specific subsystems, refer to the child pages:
- [System Architecture](#1.1)
- [Installation and Configuration](#1.2)

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/CommonInfo.cmake](cmake/CommonInfo.cmake)
- [cmake/FindMysql.cmake](cmake/FindMysql.cmake)
- [cmake/FindZSTD.cmake](cmake/FindZSTD.cmake)
- [cmake/builds/CommonDeb.cmake](cmake/builds/CommonDeb.cmake)
- [cmake/builds/CommonRpm.cmake](cmake/builds/CommonRpm.cmake)
- [cmake/builds/VersionDeps.cmake](cmake/builds/VersionDeps.cmake)
- [cmake/builds/build_bionic.cmake](cmake/builds/build_bionic.cmake)
- [cmake/builds/build_buster.cmake](cmake/builds/build_buster.cmake)
- [cmake/builds/build_focal.cmake](cmake/builds/build_focal.cmake)
- [cmake/builds/build_macosbrew.cmake](cmake/builds/build_macosbrew.cmake)
- [cmake/builds/build_stretch.cmake](cmake/builds/build_stretch.cmake)
- [cmake/builds/build_windows.cmake](cmake/builds/build_windows.cmake)
- [cmake/builds/build_xenial.cmake](cmake/builds/build_xenial.cmake)
- [cmake/helpers.cmake](cmake/helpers.cmake)
- [config/config_cmake.h.in](config/config_cmake.h.in)
- [dist/CPackOptions.cmake.in](dist/CPackOptions.cmake.in)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/accumulator.cpp](src/accumulator.cpp)
- [src/accumulator.h](src/accumulator.h)
- [src/client_task_info.cpp](src/client_task_info.cpp)
- [src/client_task_info.h](src/client_task_info.h)
- [src/gtests/gtests_rtstuff.cpp](src/gtests/gtests_rtstuff.cpp)
- [src/indexer.cpp](src/indexer.cpp)
- [src/net_action_accept.cpp](src/net_action_accept.cpp)
- [src/netreceive_api.cpp](src/netreceive_api.cpp)
- [src/netreceive_api.h](src/netreceive_api.h)
- [src/netreceive_http.cpp](src/netreceive_http.cpp)
- [src/netreceive_http.h](src/netreceive_http.h)
- [src/netreceive_ql.cpp](src/netreceive_ql.cpp)
- [src/netreceive_ql.h](src/netreceive_ql.h)
- [src/networking_daemon.cpp](src/networking_daemon.cpp)
- [src/networking_daemon.h](src/networking_daemon.h)
- [src/searchd.cpp](src/searchd.cpp)
- [src/searchdaemon.cpp](src/searchdaemon.cpp)
- [src/searchdaemon.h](src/searchdaemon.h)
- [src/searchdhttp.cpp](src/searchdhttp.cpp)
- [src/searchdreplication.cpp](src/searchdreplication.cpp)
- [src/searchdreplication.h](src/searchdreplication.h)
- [src/sphinx.cpp](src/sphinx.cpp)
- [src/sphinx.h](src/sphinx.h)
- [src/sphinxexpr.cpp](src/sphinxexpr.cpp)
- [src/sphinxexpr.h](src/sphinxexpr.h)
- [src/sphinxexpr.y](src/sphinxexpr.y)
- [src/sphinxfilter.cpp](src/sphinxfilter.cpp)
- [src/sphinxfilter.h](src/sphinxfilter.h)
- [src/sphinxint.h](src/sphinxint.h)
- [src/sphinxpq.cpp](src/sphinxpq.cpp)
- [src/sphinxpq.h](src/sphinxpq.h)
- [src/sphinxrt.cpp](src/sphinxrt.cpp)
- [src/sphinxrt.h](src/sphinxrt.h)
- [src/sphinxsearch.cpp](src/sphinxsearch.cpp)
- [src/sphinxsearch.h](src/sphinxsearch.h)
- [src/sphinxsort.cpp](src/sphinxsort.cpp)
- [src/sphinxstd.h](src/sphinxstd.h)
- [src/sphinxutils.cpp](src/sphinxutils.cpp)
- [src/sphinxutils.h](src/sphinxutils.h)
- [src/task_info.cpp](src/task_info.cpp)
- [src/task_info.h](src/task_info.h)
- [src/testrt.cpp](src/testrt.cpp)
- [src/tests.cpp](src/tests.cpp)

</details>



## Purpose and Scope

This document provides a technical overview of the Manticore Search system architecture, detailing the major components and their interactions within the codebase. It covers the `searchd` daemon (the central server process), the core index abstractions (`CSphIndex`), the multi-engine storage layer (row-wise, columnar, and docstore), and the protocol handling infrastructure (MySQL, HTTP, and Binary API).

For implementation details of specific subsystems, refer to:
* **Core Components**: [Search Daemon (searchd)](2.1), [Index Interface](2.2), [Threading and Concurrency](2.3)
* **Networking**: [Network Communication and Protocol Handlers](2.4)
* **Execution**: [Query Processing](3.2), [Ranking and Sorting](3.3)

---

## Core Components

Manticore Search is built as a high-performance search server centered around the `searchd` daemon. The architecture is strictly layered to separate network I/O, query parsing, search execution, and physical data storage.

### Main Architectural Layers

The following diagram bridges the high-level system components to their primary code entities.

```mermaid
graph TB
    subgraph "Client Protocols"
        MySQL["MySQL Protocol<br/>Port 9306<br/>netreceive_ql.cpp"]
        HTTP["HTTP Protocol<br/>Port 9308<br/>searchdhttp.cpp"]
        Binary["Binary Protocol<br/>Port 9312<br/>netreceive_api.cpp"]
    end
    
    subgraph "searchd Daemon Process [src/searchd.cpp]"
        ProtocolLayer["Protocol Layer<br/>Listener_t, CSphNetLoop"]
        QueryParser["Query Parser<br/>SqlStmt_t, CSphQuery"]
        QueryOptimizer["Query Optimizer<br/>search_handler.cpp"]
        
        subgraph "Index Management [src/sphinx.h]"
            IndexInterface["CSphIndex interface"]
            VLN["CSphIndex_VLN<br/>Plain disk index"]
            RT["RtIndex_c<br/>Real-time index"]
            PQ["PercolateIndex_c<br/>Percolate index"]
        end
        
        subgraph "Storage Layer"
            RowStorage["Row-wise Storage<br/>.spa files"]
            Columnar["Columnar Storage<br/>MCL library"]
            Docstore["Docstore<br/>docstore.cpp"]
            Binlog["Binary Log<br/>binlog.cpp"]
        end
        
        HA["High Availability<br/>searchdha.cpp<br/>searchdreplication.cpp"]
    end
    
    subgraph "External Tooling"
        Buddy["manticore-buddy<br/>searchdbuddy.cpp"]
        Indexer["indexer tool<br/>indexer.cpp"]
    end
    
    MySQL --> ProtocolLayer
    HTTP --> ProtocolLayer
    Binary --> ProtocolLayer
    
    ProtocolLayer --> QueryParser
    QueryParser --> Buddy
    QueryParser --> QueryOptimizer
    
    QueryOptimizer --> IndexInterface
    
    IndexInterface --> VLN
    IndexInterface --> RT
    IndexInterface --> PQ
    
    VLN --> RowStorage
    VLN --> Columnar
    VLN --> Docstore
    
    RT --> RowStorage
    RT --> Columnar
    RT --> Docstore
    RT --> Binlog
    
    Indexer -.-> VLN
```

**Sources:**
- [src/searchd.cpp:13-78]()
- [src/sphinx.h:44-48]()
- [src/searchdaemon.h:188-198]()
- [src/sphinxrt.cpp:13-50]()

---

## The searchd Daemon

The `searchd` daemon is the main process responsible for index serving, query execution, and cluster coordination. It is defined in [src/searchd.cpp]().

### Daemon Lifecycle and Signal Handling

The daemon manages its lifecycle through standard POSIX signals and an internal watchdog mechanism.

```mermaid
graph TD
    Start["main()<br/>[src/searchd.cpp]"] --> Init["Initialization<br/>sphInitCharsetAliasTable()<br/>sphCollationInit()"]
    Init --> ParseConfig["Load Config<br/>CSphConfig"]
    ParseConfig --> SetupListeners["Setup Listeners<br/>Listener_t"]
    SetupListeners --> LoadIndexes["Load Indexes<br/>g_pLocalIndexes<br/>g_pDistIndexes"]
    LoadIndexes --> MainLoop["Main Loop<br/>CSphNetLoop::Run()"]
    
    MainLoop --> SIGHUP["SIGHUP<br/>sphGetGotSighup()"]
    MainLoop --> SIGUSR1["SIGUSR1<br/>sphGetGotSigusr1()"]
    MainLoop --> SIGTERM["SIGTERM/SIGINT<br/>sphInterruptNow()"]
    
    SIGHUP --> Reload["Reload Config<br/>Rotate Indexes"]
    SIGUSR1 --> ReopenLogs["Reopen Log Files"]
    SIGTERM --> Shutdown["Shutdown Process"]
    
    Reload --> MainLoop
    ReopenLogs --> MainLoop
    Shutdown --> Exit["Exit Process"]
```

**Key Global State Entities:**
- `g_dListeners`: A `CSphVector<Listener_t>` containing all active network listeners [src/searchd.cpp:133]().
- `sphGetGotSighup()`, `sphGetGotSigusr1()`, `sphGetGotSigusr2()`: Accessors for volatile flags used for asynchronous signal handling [src/searchdaemon.h:111-113]().
- `g_iMaxPacketSize`: Global limit for both query packets from clients and response packets from agents [src/searchd.cpp:142]().

**Sources:**
- [src/searchd.cpp:133-178]()
- [src/searchdaemon.h:111-113]()
- [src/searchdaemon.h:124-125]()

---

## Index Types

Manticore Search abstracts all data collections behind the `CSphIndex` interface defined in [src/sphinx.h](). There are three primary implementations.

### 1. Plain Index (`CSphIndex_VLN`)
Immutable disk-based indexes built by the `indexer` tool. They use a highly optimized "Variable Length Number" (VLN) encoding for inverted lists.
- **Magic Header**: `INDEX_MAGIC_HEADER` (0x58485053) [src/sphinxint.h:37]().
- **Format Version**: `INDEX_FORMAT_VERSION` (70) [src/sphinxint.h:38]().
- **Files**: Managed via `IndexFiles_c`, including `.sph` (header), `.spi` (dictionary), `.spd` (doclists), and `.spp` (hit positions).

### 2. Real-Time Index (`RtIndex_c`)
Supports synchronous `INSERT`, `UPDATE`, and `DELETE` operations. It utilizes a tiered architecture.

```mermaid
graph LR
    subgraph "RtIndex_c [src/sphinxrt.cpp]"
        RAM["RAM Layer<br/>RtSegment_t"]
        Disk["Disk Layer<br/>DiskChunk_c"]
        Log["Durability<br/>binlog.cpp"]
    end
    
    Incoming["Write Operation"] --> Log
    Incoming --> RAM
    RAM -- "Threshold: rt_mem_limit" --> Flush["Flush Operation"]
    Flush --> Disk
    Disk -- "OPTIMIZE" --> Merge["Compaction"]
```

- **`RtSegment_t`**: In-memory structure holding the active segment's dictionary and attributes.
- **`DiskChunk_c`**: A reference-counted wrapper around a physical segment that acts as a physical part of an RT index [src/sphinxrt.cpp:128-134]().
- **Auto-Optimize**: Controlled by `AutoOptimizeCutoffMultiplier()` to trigger background merges of disk chunks [src/sphinxrt.cpp:151-155]().

### 3. Percolate Index (`PercolateIndex_c`)
Used for "Prospective Search" where queries are stored and matched against incoming documents.
- **`StoredQuery_t`**: The internal representation of a percolate query.

**Sources:**
- [src/sphinx.h:44-48]()
- [src/sphinxint.h:37-52]()
- [src/sphinxrt.cpp:151-173]()
- [src/sphinxrt.cpp:200-210]()

---

## Storage Engines

Manticore supports different storage engines to balance between query performance and memory footprint.

| Engine | Class/Library | Storage File | Characteristics |
| :--- | :--- | :--- | :--- |
| **Row-wise** | `CSphIndex_VLN` | `.spa` | Stored in document-major order. Fast for random access but requires high RAM. |
| **Columnar** | `columnarlib.cpp` | `.spc` | Stored in attribute-major order using the MCL library. Optimized for analytical scans. [src/sphinx.cpp:40]() |
| **Docstore** | `Docstore_c` | `.spt` | Compressed storage for original document text. Used for snippets. [src/sphinx.cpp:35]() |

**Sources:**
- [src/sphinx.cpp:35-42]()
- [src/sphinxint.h:221-225]()
- [src/sphinxexpr.cpp:19-25]()

---

## Protocol Layer

The protocol layer manages client communication and translates requests into internal `CSphQuery` objects.

### Supported Protocols
1. **MySQL Protocol**: Implemented in `netreceive_ql.cpp`. It handles the SphinxQL dialect.
2. **HTTP JSON API**: Implemented in `searchdhttp.cpp`. It supports JSON-based query DSL.
3. **Binary API (SphinxAPI)**: The legacy binary protocol implemented in `netreceive_api.cpp`.

### Command Handling
Internal commands are versioned to ensure compatibility between masters and agents in distributed setups.
- `VER_COMMAND_SEARCH`: 0x127 [src/searchdaemon.h:147]()
- `VER_COMMAND_EXCERPT`: 0x104 [src/searchdaemon.h:148]()
- `VER_COMMAND_SPHINXQL`: 0x101 [src/searchdaemon.h:153]()
- `VER_COMMAND_JSON`: 0x103 [src/searchdaemon.h:154]()

**Sources:**
- [src/searchdaemon.h:105-109]()
- [src/searchdaemon.h:144-162]()
- [src/searchd.cpp:109-114]()

---

## Query Processing Pipeline

Query execution follows a pipeline that spans several subsystems:

1. **Parsing**: `SqlStmt_t` is created from the input stream.
2. **Planning**: The search handler determines which indexes (local or distributed) are involved.
3. **Execution**:
    - **Tokenization**: `ISphTokenizer` processes the query string.
    - **Ranking**: `ExtRanker_c` evaluates relevance for candidate matches [src/sphinxsearch.cpp:138-141]().
    - **Sorting**: `ISphMatchSorter` (typically `CSphMatchQueue`) maintains the result set [src/sphinxsort.cpp:87-89]().
    - **Expression Evaluation**: `ISphExpr` evaluates calculated fields and filters [src/sphinxexpr.cpp:140-147]().

**Sources:**
- [src/sphinxsearch.cpp:138-160]()
- [src/sphinxsort.cpp:87-100]()
- [src/sphinxexpr.cpp:140-147]()
- [src/sphinxint.h:137-138]()

---

# Page: Installation and Configuration

# Installation and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [cmake/CommonInfo.cmake](cmake/CommonInfo.cmake)
- [cmake/FindMysql.cmake](cmake/FindMysql.cmake)
- [cmake/FindZSTD.cmake](cmake/FindZSTD.cmake)
- [cmake/builds/CommonDeb.cmake](cmake/builds/CommonDeb.cmake)
- [cmake/builds/CommonRpm.cmake](cmake/builds/CommonRpm.cmake)
- [cmake/builds/VersionDeps.cmake](cmake/builds/VersionDeps.cmake)
- [cmake/builds/build_bionic.cmake](cmake/builds/build_bionic.cmake)
- [cmake/builds/build_buster.cmake](cmake/builds/build_buster.cmake)
- [cmake/builds/build_focal.cmake](cmake/builds/build_focal.cmake)
- [cmake/builds/build_macosbrew.cmake](cmake/builds/build_macosbrew.cmake)
- [cmake/builds/build_stretch.cmake](cmake/builds/build_stretch.cmake)
- [cmake/builds/build_windows.cmake](cmake/builds/build_windows.cmake)
- [cmake/builds/build_xenial.cmake](cmake/builds/build_xenial.cmake)
- [cmake/helpers.cmake](cmake/helpers.cmake)
- [config/config_cmake.h.in](config/config_cmake.h.in)
- [dist/CPackOptions.cmake.in](dist/CPackOptions.cmake.in)
- [installer/bootstrap-standalone.sh](installer/bootstrap-standalone.sh)
- [installer/bootstrap.sh](installer/bootstrap.sh)
- [installer/build.sh](installer/build.sh)
- [installer/constants.sh](installer/constants.sh)
- [installer/detect.sh](installer/detect.sh)
- [installer/install.sh](installer/install.sh)
- [installer/main.sh](installer/main.sh)
- [installer/specification.md](installer/specification.md)
- [installer/ui.sh](installer/ui.sh)
- [installer/uninstall.sh](installer/uninstall.sh)
- [installer/upgrade.sh](installer/upgrade.sh)
- [manual/chinese/Installation/Compiling_from_sources.md](manual/chinese/Installation/Compiling_from_sources.md)
- [manual/chinese/Installation/Debian_and_Ubuntu.md](manual/chinese/Installation/Debian_and_Ubuntu.md)
- [manual/chinese/Installation/Installation.md](manual/chinese/Installation/Installation.md)
- [manual/chinese/Installation/MacOS.md](manual/chinese/Installation/MacOS.md)
- [manual/chinese/Installation/RHEL_and_Centos.md](manual/chinese/Installation/RHEL_and_Centos.md)
- [manual/chinese/Quick_start_guide.md](manual/chinese/Quick_start_guide.md)
- [manual/english/Installation/Compiling_from_sources.md](manual/english/Installation/Compiling_from_sources.md)
- [manual/english/Installation/Debian_and_Ubuntu.md](manual/english/Installation/Debian_and_Ubuntu.md)
- [manual/english/Installation/Installation.md](manual/english/Installation/Installation.md)
- [manual/english/Installation/MacOS.md](manual/english/Installation/MacOS.md)
- [manual/english/Installation/RHEL_and_Centos.md](manual/english/Installation/RHEL_and_Centos.md)
- [manual/english/Quick_start_guide.md](manual/english/Quick_start_guide.md)
- [manual/russian/Installation/Compiling_from_sources.md](manual/russian/Installation/Compiling_from_sources.md)
- [manual/russian/Installation/Debian_and_Ubuntu.md](manual/russian/Installation/Debian_and_Ubuntu.md)
- [manual/russian/Installation/Installation.md](manual/russian/Installation/Installation.md)
- [manual/russian/Installation/MacOS.md](manual/russian/Installation/MacOS.md)
- [manual/russian/Installation/RHEL_and_Centos.md](manual/russian/Installation/RHEL_and_Centos.md)
- [manual/russian/Quick_start_guide.md](manual/russian/Quick_start_guide.md)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [test/clt-tests/base/replication/stop-searchd.recb](test/clt-tests/base/replication/stop-searchd.recb)
- [test/clt-tests/base/start-searchd-with-cpustats.recb](test/clt-tests/base/start-searchd-with-cpustats.recb)
- [test/clt-tests/base/start-searchd.recb](test/clt-tests/base/start-searchd.recb)
- [test/clt-tests/expected-errors/start-searchd.recb](test/clt-tests/expected-errors/start-searchd.recb)
- [test/clt-tests/installation/check-backup.recb](test/clt-tests/installation/check-backup.recb)
- [test/clt-tests/installation/check-version/comparison-version.recb](test/clt-tests/installation/check-version/comparison-version.recb)
- [test/clt-tests/installation/check-version/export-current-version.recb](test/clt-tests/installation/check-version/export-current-version.recb)
- [test/clt-tests/installation/check-version/export-new-version.recb](test/clt-tests/installation/check-version/export-new-version.recb)
- [test/clt-tests/installation/deb-dev-install.rec](test/clt-tests/installation/deb-dev-install.rec)
- [test/clt-tests/installation/deb-dev-update.rec](test/clt-tests/installation/deb-dev-update.rec)
- [test/clt-tests/installation/deb-release-install.rec](test/clt-tests/installation/deb-release-install.rec)
- [test/clt-tests/installation/ex-sw-wf.recb](test/clt-tests/installation/ex-sw-wf.recb)
- [test/clt-tests/installation/exceptions-stopwords-wordforms-validation-release-to-dev.rec](test/clt-tests/installation/exceptions-stopwords-wordforms-validation-release-to-dev.rec)
- [test/clt-tests/installation/manticore-and-packages-installation.recb](test/clt-tests/installation/manticore-and-packages-installation.recb)
- [test/clt-tests/installation/rhel-dev-install.rec](test/clt-tests/installation/rhel-dev-install.rec)
- [test/clt-tests/installation/rhel-dev-update.rec](test/clt-tests/installation/rhel-dev-update.rec)
- [test/clt-tests/installation/rhel-release-install.rec](test/clt-tests/installation/rhel-release-install.rec)
- [test/clt-tests/installation/start-searchd-dev.recb](test/clt-tests/installation/start-searchd-dev.recb)
- [test/clt-tests/installation/start-searchd-release.recb](test/clt-tests/installation/start-searchd-release.recb)
- [test/clt-tests/installation/stop-searchd-dev.recb](test/clt-tests/installation/stop-searchd-dev.recb)

</details>



This page documents the installation methods, build system architecture, and configuration mechanisms for Manticore Search. It covers obtaining and building the software, managing dependencies, and configuring the system through CMake and runtime configuration files.

For information about running and operating the `searchd` daemon after installation, see **2.1 Search Daemon (searchd)**. For information about the test framework and CI/CD pipeline, see **10.3 CI/CD Pipeline** and **10.4 Release Process**.

---

## Purpose and Scope

This document describes:
- Available installation methods (One-line installer, Docker, packages, source builds).
- CMake build system architecture and configuration.
- Dependency detection and management using `Get*.cmake` modules.
- Platform-specific build considerations for Linux, macOS, and Windows.
- Configuration file generation and system settings via `config_cmake.h.in`.

---

## Installation Methods

### One-Line Installer
Manticore provides a "zero-touch" one-line installer designed for rapid deployment and upgrades. [installer/specification.md:1-5](). The installer is a self-contained Bash payload wrapped in a POSIX `sh` launcher. [installer/specification.md:45-45]().

```bash
curl https://manticoresearch.com | sh
```

The installer handles OS detection, repository configuration, and package installation for Debian-based systems, RPM-based systems, and macOS via Homebrew. [installer/detect.sh:8-46](). It validates environment prerequisites such as `bash` availability and port availability (9306, 9308, 9312) before proceeding. [installer/bootstrap-standalone.sh:4-7](), [installer/detect.sh:141-154]().

**Sources:** [installer/specification.md:1-45](), [installer/detect.sh:8-154](), [installer/bootstrap-standalone.sh:4-7]()

### Docker Installation
The official Docker image provides a pre-configured environment. The Docker distribution often uses the `manticore` meta-package which bundles the server, tools, and necessary libraries. [cmake/builds/CommonDeb.cmake:105-110]().

### Package Installation
Manticore Search is distributed as modular packages or as a monolithic `manticore` bundle. [cmake/builds/CommonDeb.cmake:66-111](), [cmake/builds/CommonRpm.cmake:72-104]().

#### Debian/Ubuntu (APT)
Generated using the `DEB` generator. [cmake/builds/CommonDeb.cmake:33-33](). It defines dependencies such as `manticore-tzdata` and `manticore-buddy`. [cmake/builds/CommonDeb.cmake:69-69]().

#### RHEL/CentOS (RPM)
Generated via the `RPM` generator. [cmake/builds/CommonRpm.cmake:51-51](). The `manticore-server-core` package obsoletes legacy `sphinx` packages. [cmake/builds/CommonRpm.cmake:75-75]().

#### macOS (Homebrew)
On macOS, Manticore installs into the Homebrew prefix (e.g., `/opt/homebrew` for ARM64). [cmake/builds/build_macosbrew.cmake:8-12](). It configures paths like `/opt/homebrew/var/manticore` for data storage. [cmake/builds/build_macosbrew.cmake:31-31]().

**Sources:** [cmake/builds/CommonDeb.cmake:33-111](), [cmake/builds/CommonRpm.cmake:51-104](), [cmake/builds/build_macosbrew.cmake:8-31]()

---

## CMake Build System Architecture

The build system is centered around a root `CMakeLists.txt` that coordinates dependency discovery and sub-directory compilation.

### Build Logic to Code Entity Mapping

The following diagram maps high-level build concepts to specific CMake modules and variables used in the codebase.

Title: Build System Entity Mapping
```mermaid
graph TD
    subgraph "Logic Space"
        DepMgmt["Dependency Management"]
        ConfigGen["Config Header Generation"]
        PackLogic["Packaging Logic"]
        Installer["One-Line Installer"]
    end

    subgraph "Code Entity Space (CMake/Shell)"
        Helpers["cmake/helpers.cmake"]
        GetCol["cmake/GetColumnar.cmake"]
        ConfigIn["config/config_cmake.h.in"]
        CommonDeb["cmake/builds/CommonDeb.cmake"]
        Bootstrap["installer/bootstrap-standalone.sh"]
    end

    DepMgmt --> Helpers
    DepMgmt --> GetCol
    ConfigGen --> ConfigIn
    PackLogic --> CommonDeb
    Installer --> Bootstrap

    Helpers -- "function(dl_package_comp)" --> DL_VAR["DL_ICU, DL_ZSTD"]
    GetCol -- "target_link_libraries" --> LEXTRA["lextra (INTERFACE)"]
    ConfigIn -- "cmakedefine" --> CONF_H["config.h"]
```
**Sources:** [cmake/helpers.cmake:198-204](), [src/CMakeLists.txt:21-22](), [src/CMakeLists.txt:38-40](), [cmake/builds/CommonDeb.cmake:33-33](), [installer/bootstrap-standalone.sh:16-21]()

### Project Initialization and Standards
The project requires CMake 3.17+ and uses C++17. [CMakeLists.txt:1-24](). It sets `CMAKE_ENABLE_EXPORTS` to `ON` to allow plugins to resolve symbols from the main executable. [CMakeLists.txt:13-13]().

### Configuration Header Generation
The build system generates `config.h` and `config_indexer.h` from templates to pass build-time detections to the C++ source code. [src/CMakeLists.txt:29-36](). 

| Macro | Source Variable | Purpose |
|---|---|---|
| `WITH_ICU` | `WITH_ICU` | Enables ICU-based morphology [config/config_cmake.h.in:132-132]() |
| `DL_ICU` | `DL_ICU` | Enables dynamic loading of ICU [config/config_cmake.h.in:133-133]() |
| `WITH_SSL` | `WITH_SSL` | Enables OpenSSL support [config/config_cmake.h.in:140-140]() |
| `GALERA_SONAME` | `GALERA_SONAME` | Name of the replication library [config/config_cmake.h.in:123-123]() |

**Sources:** [src/CMakeLists.txt:29-36](), [config/config_cmake.h.in:123-140]()

---

## Dependency Management

Manticore Search uses a custom helper system to manage both mandatory and optional dependencies.

### Dependency Flow and Code Integration

This diagram illustrates how a dependency (e.g., Columnar Library) moves from discovery to being linked into the core `lmanticore` library.

Title: Dependency Integration Flow
```mermaid
graph LR
    subgraph "Discovery"
        GetCol["GetColumnar.cmake"]
    end

    subgraph "Abstraction"
        Lextra["target: lextra (INTERFACE)"]
    end

    subgraph "Implementation"
        LManticore["target: lmanticore (STATIC)"]
        Searchd["target: searchd (EXECUTABLE)"]
    end

    GetCol -->|"target_link_libraries"| Lextra
    Lextra -->|"target_link_libraries"| LManticore
    LManticore -->|"target_link_libraries"| Searchd
    
    Lextra -- "INTERFACE_LINK_LIBRARIES" --> LManticore
```
**Sources:** [src/CMakeLists.txt:21-25](), [src/CMakeLists.txt:84-86](), [cmake/helpers.cmake:129-149]()

### Core Dependencies
- **Boost**: Required for context and filesystem. Minimum version 1.71.0. [src/CMakeLists.txt:120-129]().
- **Columnar Library**: Linked via the `lextra` interface target. Provides `columnar_api`, `secondary_api`, and `knn_api`. [src/CMakeLists.txt:21-22]().
- **Standard Libraries**: Includes `manticore_std`, `stripper`, `tokenizer`, `schema`, `dict`, and `sphinxquery`. [src/CMakeLists.txt:84-86]().

### Dynamic Loading (dl_package)
To reduce strict package dependencies, Manticore can dynamically load libraries like `ICU`, `zstd`, and `libcurl` at runtime using `dlopen`. [cmake/helpers.cmake:198-204]().
The helper `dl_package_comp` checks for `HAVE_DLOPEN` and creates an interface library that doesn't link to the actual shared object at build time. [cmake/helpers.cmake:200-204]().

**Sources:** [src/CMakeLists.txt:21-22](), [src/CMakeLists.txt:120-129](), [cmake/helpers.cmake:198-204]()

---

## Platform-Specific Configurations

### Linux (Debian/RPM)
The build system uses `GNUInstallDirs` to set standard paths. [cmake/builds/CommonDeb.cmake:11-14]().
- **Data Dir**: Defaults to `/var/lib/manticore`. [cmake/builds/CommonDeb.cmake:13-13]().
- **Run State Dir**: Set to `/run`. [cmake/builds/CommonDeb.cmake:4-5]().

### macOS
Builds are optimized for `arm64` or `x86_64` based on the host processor. [cmake/builds/build_macosbrew.cmake:8-12](). 
- **Full Share Dir**: Set to `${HOMEBREW_PREFIX}/share/manticore`. [cmake/builds/build_macosbrew.cmake:24-24]().
- **Data Dir**: Set to `${HOMEBREW_PREFIX}/var/manticore`. [cmake/builds/build_macosbrew.cmake:31-31]().

### Windows
Windows builds link against system libraries like `dbghelp`, `AdvAPI32`, and `ShLwApi`. [src/CMakeLists.txt:75-77]().
The build system supports creating a `WIN_BUNDLE` which includes all necessary DLLs. [CMakeLists.txt:39-42]().

**Sources:** [cmake/builds/CommonDeb.cmake:4-14](), [cmake/builds/build_macosbrew.cmake:8-31](), [src/CMakeLists.txt:75-77](), [CMakeLists.txt:39-42]()

---

## Configuration Files

### config_cmake.h
The primary build-time configuration header. It defines system capabilities (e.g., `HAVE_EPOLL`, `HAVE_KQUEUE`) and feature availability. [config/config_cmake.h.in:48-51]().

### Package Bundling
When `PACK_BUNDLE` is enabled, the build system downloads external runtime requirements and merges them into a single package. [CMakeLists.txt:55-95](). This includes managing `CPACK_DEBIAN_BUNDLE_PACKAGE_REPLACES` and `CPACK_RPM_BUNDLE_PACKAGE_OBSOLETES` to ensure smooth upgrades from split packages to the bundle. [CMakeLists.txt:107-157]().

**Sources:** [config/config_cmake.h.in:48-51](), [CMakeLists.txt:55-157]()

---

## Build Targets

| Target | Type | Description |
|---|---|---|
| `lmanticore` | STATIC | The core search library containing indexing and search logic. [src/CMakeLists.txt:57-73]() |
| `lmanticore_coro` | OBJECT | Coroutine and task dispatcher implementation. [src/CMakeLists.txt:42-42]() |
| `conversion` | OBJECT | Data type conversion utilities. [src/CMakeLists.txt:45-45]() |
| `indexcheck` | OBJECT | Index integrity checking logic. [src/CMakeLists.txt:80-82]() |

**Sources:** [src/CMakeLists.txt:42-82]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/accumulator.cpp](src/accumulator.cpp)
- [src/accumulator.h](src/accumulator.h)
- [src/client_task_info.cpp](src/client_task_info.cpp)
- [src/client_task_info.h](src/client_task_info.h)
- [src/gtests/gtests_rtstuff.cpp](src/gtests/gtests_rtstuff.cpp)
- [src/indexer.cpp](src/indexer.cpp)
- [src/net_action_accept.cpp](src/net_action_accept.cpp)
- [src/netreceive_api.cpp](src/netreceive_api.cpp)
- [src/netreceive_api.h](src/netreceive_api.h)
- [src/netreceive_http.cpp](src/netreceive_http.cpp)
- [src/netreceive_http.h](src/netreceive_http.h)
- [src/netreceive_ql.cpp](src/netreceive_ql.cpp)
- [src/netreceive_ql.h](src/netreceive_ql.h)
- [src/networking_daemon.cpp](src/networking_daemon.cpp)
- [src/networking_daemon.h](src/networking_daemon.h)
- [src/searchd.cpp](src/searchd.cpp)
- [src/searchdaemon.cpp](src/searchdaemon.cpp)
- [src/searchdaemon.h](src/searchdaemon.h)
- [src/searchdhttp.cpp](src/searchdhttp.cpp)
- [src/searchdreplication.cpp](src/searchdreplication.cpp)
- [src/searchdreplication.h](src/searchdreplication.h)
- [src/sphinx.cpp](src/sphinx.cpp)
- [src/sphinx.h](src/sphinx.h)
- [src/sphinxexpr.cpp](src/sphinxexpr.cpp)
- [src/sphinxexpr.h](src/sphinxexpr.h)
- [src/sphinxexpr.y](src/sphinxexpr.y)
- [src/sphinxfilter.cpp](src/sphinxfilter.cpp)
- [src/sphinxfilter.h](src/sphinxfilter.h)
- [src/sphinxint.h](src/sphinxint.h)
- [src/sphinxpq.cpp](src/sphinxpq.cpp)
- [src/sphinxpq.h](src/sphinxpq.h)
- [src/sphinxrt.cpp](src/sphinxrt.cpp)
- [src/sphinxrt.h](src/sphinxrt.h)
- [src/sphinxsearch.cpp](src/sphinxsearch.cpp)
- [src/sphinxsearch.h](src/sphinxsearch.h)
- [src/sphinxsort.cpp](src/sphinxsort.cpp)
- [src/sphinxstd.h](src/sphinxstd.h)
- [src/sphinxutils.cpp](src/sphinxutils.cpp)
- [src/sphinxutils.h](src/sphinxutils.h)
- [src/task_info.cpp](src/task_info.cpp)
- [src/task_info.h](src/task_info.h)
- [src/testrt.cpp](src/testrt.cpp)
- [src/tests.cpp](src/tests.cpp)

</details>



This document describes the fundamental building blocks of Manticore Search: the **searchd daemon**, the **CSphIndex interface and its implementations** (plain, real-time, and percolate indexes), **threading and concurrency primitives**, and **network communication infrastructure**. These components form the foundation upon which all search and indexing operations are built.

## System Architecture Overview

The following diagram illustrates how the core components interact within the Manticore Search system, bridging high-level concepts to their primary code entities.

```mermaid
graph TB
    subgraph "searchd Daemon Process [src/searchd.cpp]"
        Main["main()<br/>Entry Point"]
        
        subgraph "Index Management"
            LocalHash["g_pLocalIndexes<br/>ReadOnlyServedHash_c<br/>Local Index Registry"]
            DistrHash["g_pDistIndexes<br/>ReadOnlyDistrHash_c<br/>Distributed Index Registry"]
        end
        
        subgraph "Network Layer"
            Listeners["g_dListeners<br/>CSphVector&lt;Listener_t&gt;"]
            NetLoops["g_dNetLoops<br/>CSphNetLoop*"]
            WorkPool["GlobalWorkPool()<br/>Task Dispatcher"]
        end
        
        subgraph "Index Implementations"
            VLN["CSphIndex_VLN<br/>Plain Disk Index<br/>src/sphinx.cpp"]
            RT["RtIndex_c<br/>Real-time Index<br/>src/sphinxrt.cpp"]
            PQ["PercolateIndex_c<br/>Percolate Index<br/>src/sphinxpq.cpp"]
        end
    end
    
    Main --> Listeners
    Main --> LocalHash
    Main --> DistrHash
    Listeners --> NetLoops
    NetLoops --> WorkPool
    LocalHash --> VLN
    LocalHash --> RT
    LocalHash --> PQ
    DistrHash --> VLN
```

**Sources:** [src/searchd.cpp:133](), [src/searchd.cpp:150](), [src/sphinx.h:47-48](), [src/sphinxrt.cpp:14](), [src/searchdaemon.h:188-198]()

---

## The searchd Daemon

The `searchd` daemon is the main server process that manages all search operations. It coordinates index management, query processing, and client connections. It maintains global settings such as timeouts and packet limits.

### Key Global State

| Variable | Type | Purpose | File Reference |
|----------|------|---------|----------------|
| `g_dListeners` | `CSphVector<Listener_t>` | Network listener sockets | [src/searchd.cpp:133]() |
| `g_iReadTimeoutS` | `int` | Global network read timeout | [src/searchd.cpp:109]() |
| `g_iMaxPacketSize` | `int` | Max allowed packet size (default 128MB) | [src/searchd.cpp:142]() |
| `g_iDistThreads` | `int` | Number of threads for distributed search | [src/searchd.cpp:150]() |

The daemon initialization sequence includes signal handler setup (SIGHUP, SIGUSR1, SIGUSR2), configuration loading, and listener management. 

For details, see [Search Daemon (searchd)](#2.1).

**Sources:** [src/searchd.cpp:109-150](), [src/searchdaemon.h:111-113]()

---

## CSphIndex: The Index Interface

`CSphIndex` is the abstract base class that defines the interface for all index types in Manticore. It provides a uniform API for querying, updating, and managing data.

### Index Type Hierarchy

```mermaid
graph TD
    CSphIndex["CSphIndex<br/>Abstract Base Interface<br/>src/sphinx.h"]
    
    VLN["CSphIndex_VLN<br/>Plain Disk Index<br/>Read-only, Built by indexer<br/>src/sphinx.cpp"]
    
    RtIndex["RtIndex_c<br/>Real-time Index<br/>RAM + Disk Chunks<br/>src/sphinxrt.cpp"]
    
    PercolateIndex["PercolateIndex_c<br/>Percolate Query Index<br/>src/sphinxpq.cpp"]
    
    CSphIndex --> VLN
    CSphIndex --> RtIndex
    CSphIndex --> PercolateIndex
    
    subgraph "RtIndex_c Components"
        RtSegment["RtSegment_t<br/>RAM Segment<br/>src/sphinxrt.cpp"]
        DiskChunk["DiskChunk_c<br/>Disk Chunk<br/>src/sphinxrt.cpp"]
        RtIndex --> RtSegment
        RtIndex --> DiskChunk
    end
```

The `CSphIndex` interface defines essential operations that all index implementations must support, including querying (`Query`), maintenance, and schema management via `CSphSchema`.

For details, see [CSphIndex: Index Interface and Implementations](#2.2).

**Sources:** [src/sphinx.h:47-48](), [src/sphinxrt.cpp:14](), [src/sphinx.cpp:13-23]()

---

## Real-Time Index Architecture

The `RtIndex_c` maintains a hybrid architecture with RAM segments for fast writes and disk chunks for capacity. It uses a Write-Ahead Log (Binlog) for crash recovery.

### Configuration Parameters

| Parameter | Default | Purpose | File Reference |
|-----------|---------|---------|----------------|
| `MAX_SEGMENTS` | 32 | Maximum number of segments | [src/sphinxrt.cpp:84]() |
| `SIMULTANEOUS_SAVE_LIMIT` | 2 | Concurrent RAM-to-disk flushes | [src/sphinxrt.cpp:90]() |
| `AutoOptimizeCutoff` | CPU*2 | Threshold for background merging | [src/sphinxrt.cpp:200-204]() |

### RtSegment_t Internal Structure

Each RAM segment (`RtSegment_t`) contains document lists, hit positions, and row-wise attribute storage. When `rt_mem_limit` is reached, segments are flushed to disk as `DiskChunk_c` instances.

**Sources:** [src/sphinxrt.cpp:84-94](), [src/sphinxrt.cpp:200-210](), [src/sphinxint.h:52]()

---

## Threading and Concurrency Model

Manticore uses a multi-threaded architecture with specialized roles and coroutines for concurrent query processing.

### Concurrency Primitives

- **ThreadRole**: Defines execution context via `std/threadrole.h` (e.g., `MainThread`, `HandlerThread`). [src/searchd.cpp:180-181]()
- **Coroutines**: Managed via `Coro::CurrentScheduler()` for non-blocking task execution. [src/sphinxrt.cpp:119]()
- **Task Dispatcher**: The `GlobalWorkPool()` manages background jobs and parallel processing. [src/sphinxrt.cpp:189-192]()

Manticore employs lock-free structures where possible and uses specialized background tasks like `taskmalloctrim` and `taskflushbinlog` to manage system resources.

For details, see [Thread Management and Concurrency](#2.3).

**Sources:** [src/searchd.cpp:63-70](), [src/searchd.cpp:180-181](), [src/sphinxrt.cpp:189-192]()

---

## Network Communication Infrastructure

The daemon serves client requests through multiple protocol handlers, supporting MySQL (SphinxQL), HTTP (JSON), and the legacy Binary API (SphinxAPI).

### Network Abstractions

- **Listeners**: Encapsulated in `Listener_t`, tracking protocol (`Proto_e`) and VIP status. [src/searchd.cpp:133](), [src/searchdaemon.h:188-198]()
- **Socket Wrappers**: Cross-platform abstractions like `sphSockRecv` and `sphSockSend`. [src/searchdaemon.h:86-88]()
- **Protocol Versions**: Versioning for search (`VER_COMMAND_SEARCH`), status, and cluster commands. [src/searchdaemon.h:145-164]()

### Protocol Ports

| Protocol | Default Port | File Reference |
|----------|--------------|----------------|
| SphinxAPI (Binary) | 9312 | [src/searchdaemon.h:105]() |
| SphinxQL (MySQL) | 9306 | [src/searchdaemon.h:106]() |

For details, see [Network Communication and Protocol Handlers](#2.4).

**Sources:** [src/searchdaemon.h:86-106](), [src/searchdaemon.h:145-164](), [src/searchdaemon.h:188-198]()

---

## Summary of Core Components

| Component | Location | Primary Responsibility |
|-----------|----------|------------------------|
| **searchd daemon** | [src/searchd.cpp]() | Process lifecycle, signal handling, listener management |
| **CSphIndex** | [src/sphinx.h]() | Abstract index interface and base logic |
| **RtIndex_c** | [src/sphinxrt.cpp]() | Real-time index management (RAM/Disk) |
| **indexer** | [src/indexer.cpp]() | Tool for building plain disk indexes |
| **Task Dispatcher** | [src/task_dispatcher.h]() | Parallel task execution and scheduling |

**Sources:** [src/searchd.cpp:13-60](), [src/sphinx.h:47-48](), [src/sphinxrt.cpp:13-50](), [src/indexer.cpp:13-30]()

---

# Page: Search Daemon (searchd)

# Search Daemon (searchd)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/internal-options.md](doc/internal-options.md)
- [manual/chinese/Extensions/UDFs_and_Plugins/Plugins/Creating_a_plugin.md](manual/chinese/Extensions/UDFs_and_Plugins/Plugins/Creating_a_plugin.md)
- [manual/chinese/References.md](manual/chinese/References.md)
- [manual/chinese/Securing_and_compacting_a_table/Compacting_a_table.md](manual/chinese/Securing_and_compacting_a_table/Compacting_a_table.md)
- [manual/chinese/Server_settings/Searchd.md](manual/chinese/Server_settings/Searchd.md)
- [manual/chinese/Server_settings/Setting_variables_online.md](manual/chinese/Server_settings/Setting_variables_online.md)
- [manual/chinese/Starting_the_server/Manually.md](manual/chinese/Starting_the_server/Manually.md)
- [manual/english/References.md](manual/english/References.md)
- [manual/english/Securing_and_compacting_a_table/Compacting_a_table.md](manual/english/Securing_and_compacting_a_table/Compacting_a_table.md)
- [manual/english/Server_settings/Searchd.md](manual/english/Server_settings/Searchd.md)
- [manual/english/Server_settings/Setting_variables_online.md](manual/english/Server_settings/Setting_variables_online.md)
- [manual/english/Starting_the_server/Manually.md](manual/english/Starting_the_server/Manually.md)
- [manual/russian/Extensions/UDFs_and_Plugins/Plugins/Creating_a_plugin.md](manual/russian/Extensions/UDFs_and_Plugins/Plugins/Creating_a_plugin.md)
- [manual/russian/References.md](manual/russian/References.md)
- [manual/russian/Securing_and_compacting_a_table/Compacting_a_table.md](manual/russian/Securing_and_compacting_a_table/Compacting_a_table.md)
- [manual/russian/Server_settings/Searchd.md](manual/russian/Server_settings/Searchd.md)
- [manual/russian/Server_settings/Setting_variables_online.md](manual/russian/Server_settings/Setting_variables_online.md)
- [manual/russian/Starting_the_server/Manually.md](manual/russian/Starting_the_server/Manually.md)
- [src/accumulator.cpp](src/accumulator.cpp)
- [src/accumulator.h](src/accumulator.h)
- [src/client_task_info.cpp](src/client_task_info.cpp)
- [src/client_task_info.h](src/client_task_info.h)
- [src/daemon/notifier.cpp](src/daemon/notifier.cpp)
- [src/daemon/notifier.h](src/daemon/notifier.h)
- [src/gtests/gtests_rtstuff.cpp](src/gtests/gtests_rtstuff.cpp)
- [src/indexer.cpp](src/indexer.cpp)
- [src/net_action_accept.cpp](src/net_action_accept.cpp)
- [src/netreceive_api.cpp](src/netreceive_api.cpp)
- [src/netreceive_api.h](src/netreceive_api.h)
- [src/netreceive_http.cpp](src/netreceive_http.cpp)
- [src/netreceive_http.h](src/netreceive_http.h)
- [src/netreceive_ql.cpp](src/netreceive_ql.cpp)
- [src/netreceive_ql.h](src/netreceive_ql.h)
- [src/networking_daemon.cpp](src/networking_daemon.cpp)
- [src/networking_daemon.h](src/networking_daemon.h)
- [src/searchd.cpp](src/searchd.cpp)
- [src/searchdaemon.cpp](src/searchdaemon.cpp)
- [src/searchdaemon.h](src/searchdaemon.h)
- [src/searchdhttp.cpp](src/searchdhttp.cpp)
- [src/searchdreplication.cpp](src/searchdreplication.cpp)
- [src/searchdreplication.h](src/searchdreplication.h)
- [src/sphinx.cpp](src/sphinx.cpp)
- [src/sphinx.h](src/sphinx.h)
- [src/sphinxexpr.cpp](src/sphinxexpr.cpp)
- [src/sphinxexpr.h](src/sphinxexpr.h)
- [src/sphinxexpr.y](src/sphinxexpr.y)
- [src/sphinxfilter.cpp](src/sphinxfilter.cpp)
- [src/sphinxfilter.h](src/sphinxfilter.h)
- [src/sphinxint.h](src/sphinxint.h)
- [src/sphinxpq.cpp](src/sphinxpq.cpp)
- [src/sphinxpq.h](src/sphinxpq.h)
- [src/sphinxrt.cpp](src/sphinxrt.cpp)
- [src/sphinxrt.h](src/sphinxrt.h)
- [src/sphinxsearch.cpp](src/sphinxsearch.cpp)
- [src/sphinxsearch.h](src/sphinxsearch.h)
- [src/sphinxsort.cpp](src/sphinxsort.cpp)
- [src/sphinxstd.h](src/sphinxstd.h)
- [src/sphinxutils.cpp](src/sphinxutils.cpp)
- [src/sphinxutils.h](src/sphinxutils.h)
- [src/task_info.cpp](src/task_info.cpp)
- [src/task_info.h](src/task_info.h)
- [src/taskflushattrs.cpp](src/taskflushattrs.cpp)
- [src/taskping.cpp](src/taskping.cpp)
- [src/taskpreread.cpp](src/taskpreread.cpp)
- [src/taskpreread.h](src/taskpreread.h)
- [src/tasksavestate.cpp](src/tasksavestate.cpp)
- [src/tasksavestate.h](src/tasksavestate.h)
- [src/testrt.cpp](src/testrt.cpp)
- [src/tests.cpp](src/tests.cpp)
- [src/threads_detached.cpp](src/threads_detached.cpp)

</details>



The `searchd` daemon is the central server component of Manticore Search. It is responsible for initialization, lifecycle management, client connection handling via multiple protocols, and the orchestration of background tasks and index rotations.

## Overview of searchd

The searchd daemon is the main server process defined in [src/searchd.cpp](). It acts as the supervisor for all other subsystems, including real-time index management, distributed searching, and query processing.

### Daemon Lifecycle

The daemon's entry point is `main()` in [src/searchd.cpp](). It initializes global configuration, logging, and subsystems before entering the main event loop.

**Daemon Lifecycle and Main Control Flow**
```mermaid
flowchart TD
    Start["main() entry"] --> ParseArgs["Parse CLI arguments"]
    ParseArgs --> LoadConfig["Load g_hCfg from config file"]
    LoadConfig --> InitLog["Initialize logging\n(g_pLogger)"]
    InitLog --> PreloadIdx["Preload indexes\ninto g_pLocalIndexes"]
    PreloadIdx --> CreateListeners["Create listeners\n(g_dListeners)"]
    CreateListeners --> InitNetLoops["Start g_dNetLoops\n(network I/O threads)"]
    InitNetLoops --> StartTick["Start g_pTickPoolThread\n(periodic tasks)"]
    StartTick --> MainLoop["Main event loop"]
    
    MainLoop --> |"SIGTERM/SIGINT\nsigterm()"|CallShutdown["Call Shutdown()"]
    MainLoop --> |"SIGHUP\nsighup()"|SetRotateFlag["Set g_bGotSighup=true"]
    MainLoop --> |"SIGUSR1\nsigusr1()"|SetReopenFlag["Set g_bGotSigusr1=true"]
    
    CallShutdown --> SaveRT["FinallySaveIndexes()\nfor RT indexes"]
    SaveRT --> StopNetLoops["Stop g_dNetLoops"]
    StopNetLoops --> StopTick["Stop g_pTickPoolThread"]
    StopTick --> UnlockIdx["Unlock indexes\nin g_pLocalIndexes"]
    UnlockIdx --> ClosePid["Close g_iPidFD"]
    ClosePid --> Exit["Exit process"]
    
    SetRotateFlag --> ReloadConfig["Reload configuration"]
    ReloadConfig --> MainLoop
    SetReopenFlag --> ReopenLogs["Reopen log files"]
    ReopenLogs --> MainLoop
```

Sources:
- [src/searchd.cpp:106-138]() - Global state variables (PIDs, Listeners, PID files).
- [src/searchd.cpp:477-502]() - Signal handlers (`sigterm`, `sighup`, etc.).
- [src/searchd.cpp:1112-1113]() - Flag `g_bGotSighup` and `g_bGotSigusr1` usage in main loop.

## Core Architecture

Searchd uses a multi-threaded architecture where network I/O is decoupled from query execution and background maintenance.

**Key Global Data Structures and Threading Model**
```mermaid
graph TD
    Client["Client Applications"] -->|"TCP connections"| Listeners["g_dListeners\nCSphVector&lt;Listener_t&gt;"]
    
    subgraph "searchd Process"
        Listeners --> NetLoops["g_dNetLoops\nCSphVector&lt;CSphNetLoop*&gt;"]
        
        NetLoops --> ProtocolSQL["MySQL handler\nHandleMysqlClient()"]
        NetLoops --> ProtocolHTTP["HTTP handler\nHandleHttpClient()"]
        NetLoops --> ProtocolAPI["Binary handler\nHandleClient()"]
        
        ProtocolSQL & ProtocolHTTP & ProtocolAPI --> WorkPool["GlobalWorkPool()\nthread pool"]
        
        WorkPool --> LocalHash["g_pLocalIndexes\nReadOnlyServedHash_c"]
        WorkPool --> DistrHash["g_pDistIndexes\nReadOnlyDistrHash_c"]
        
        LocalHash --> RTIdx["RtIndex_c\nReal-time indexes"]
        LocalHash --> PlainIdx["CSphIndex_VLN\nPlain disk indexes"]
        
        TickThread["g_pTickPoolThread\nWorkerSharedPtr_t"] --> PeriodicTasks["Periodic services:\n- TaskFlushBinlog\n- TaskSaveState\n- TaskFlushAttrs"]
    end
    
    MainThread["MainThread\n(ThreadRole)"] --> Listeners
    MainThread --> TickThread
```

### Threading Model
Manticore uses specific `ThreadRole` annotations to ensure thread safety:
- `MainThread`: Functions called only from the main daemon thread [src/searchd.cpp:180]().
- `HandlerThread`: Threads serving client requests [src/searchd.cpp:181]().

Sources:
- [src/searchd.cpp:104-133]() - Threading and listener globals.
- [src/searchd.cpp:180-181]() - `ThreadRole` definitions.
- [src/searchd.cpp:62-70]() - Periodic task service includes.

## Network Interfaces and Protocol Handlers

Searchd supports three primary protocols, each handled by specialized network loops and dispatchers.

**Protocol Dispatch and Listener Management**
```mermaid
graph TD
    AddGlobalListener["AddGlobalListener()\nListenerDesc_t input"] --> CreateSocket["sphCreateInetSocket()\nor sphCreateUnixSocket()"]
    CreateSocket --> ListenerT["Listener_t:\n- m_iSock (socket fd)\n- m_eProto (Proto_e)\n- m_bVIP (priority flag)"]
    ListenerT --> gListeners["g_dListeners.Add()"]
    
    gListeners --> NetLoop["CSphNetLoop\nevent loop"]
    
    NetLoop --> |"Proto_e::SPHINX"| BinaryHandler["HandleClient()\nBinary API protocol"]
    NetLoop --> |"Proto_e::MYSQL"| MySQLHandler["HandleMysqlClient()\nMySQL wire protocol"]
    NetLoop --> |"Proto_e::HTTP"| HTTPHandler["HandleHttpClient()\nHTTP JSON API"]
```

### Protocol Configuration

| Protocol | Default Port | Proto_e Value | Version Constant |
|----------|--------------|---------------|------------------|
| MySQL | 9306 | `Proto_e::MYSQL` | `VER_COMMAND_SPHINXQL` [src/searchdaemon.h:153]() |
| Binary API | 9312 | `Proto_e::SPHINX` | `VER_COMMAND_SEARCH` [src/searchdaemon.h:147]() |
| HTTP | N/A | `Proto_e::HTTP` | `VER_COMMAND_JSON` [src/searchdaemon.h:154]() |

**Listener Management:**
- `AddGlobalListener()`: Processes configuration to bind sockets [src/searchd.cpp:652]().
- `ListenerDesc_t`: Describes the listener properties (VIP, ReadOnly, Protocol) [src/searchdaemon.h:188]().
- `g_iMaxConnection`: Limits the number of concurrent connections [src/searchd.cpp:115]().

Sources:
- [src/searchdaemon.h:105-106]() - Port constants.
- [src/searchdaemon.h:145-162]() - Command versioning.
- [src/searchdaemon.h:188-198]() - `ListenerDesc_t` structure.

## Configuration and Global State

The daemon's behavior is governed by global variables initialized during startup or reloaded via `SIGHUP`.

| Variable | Default Value | Description |
|----------|---------------|-------------|
| `g_iReadTimeoutS` | 5 | Socket read timeout in seconds [src/searchd.cpp:109](). |
| `g_iWriteTimeoutS` | 5 | Socket write timeout in seconds [src/searchd.cpp:110](). |
| `g_iMaxPacketSize` | 128 MB | Maximum allowed packet size [src/searchd.cpp:142](). |
| `g_iShutdownTimeoutUs`| 3,000,000 | Shutdown timeout in microseconds [src/searchd.cpp:119](). |
| `g_iQueryLogMinMs` | 0 | Threshold for logging slow queries [src/searchd.cpp:107](). |

### Distributed Search Globals
Searchd coordinates distributed queries using these defaults:
- `g_iAgentConnectTimeoutMs`: 1000ms [src/searchd.cpp:155]().
- `g_iAgentQueryTimeoutMs`: 3000ms [src/searchd.cpp:156]().
- `g_iReplRetryCount`: 3 [src/searchd.cpp:162]().

Sources:
- [src/searchd.cpp:107-164]() - Global configuration variables.
- [src/searchd.cpp:185-188]() - File path and execution path globals.

## Scheduled Tasks and Background Services

Background operations are managed by `g_pTickPoolThread` [src/searchd.cpp:204](). These tasks ensure data consistency and perform maintenance without blocking search queries.

**Periodic Tasks:**
- `TaskFlushBinlog`: Periodically flushes the binary log to disk [src/searchd.cpp:67]().
- `TaskFlushAttrs`: Flushes attribute updates [src/searchd.cpp:68]().
- `TaskSaveState`: Persists daemon state [src/searchd.cpp:66]().
- `TaskMallocTrim`: Calls `malloc_trim` to release memory to the OS [src/searchd.cpp:64]().

Sources:
- [src/searchd.cpp:62-70]() - Task class includes.
- [src/searchd.cpp:204]() - `g_pTickPoolThread` declaration.

## Signal Handling and Shutdown

The `sigterm()` handler triggers a graceful shutdown sequence via the `Shutdown()` function [src/searchd.cpp:292]().

**Shutdown Sequence:**
1. **Interrupt Queries**: Calls `sphInterruptNow()` to stop active query processing [src/searchd.cpp:295]().
2. **Save RT Indexes**: Calls `FinallySaveIndexes()` to ensure Real-Time index RAM chunks are committed to disk [src/searchd.cpp:322]().
3. **Network Cleanup**: Stops all `g_dNetLoops` [src/searchd.cpp:333]().
4. **Task Termination**: Shuts down the tick pool and periodic services [src/searchd.cpp:348]().
5. **Subsystem Deinitialization**:
    - `Binlog::Deinit()` [src/searchd.cpp:409]().
    - `ShutdownDocstore()` [src/searchd.cpp:412]().
    - `ShutdownColumnar()` [src/searchd.cpp:424]().
    - `ShutdownKNN()` [src/searchd.cpp:430]().

Sources:
- [src/searchd.cpp:292-475]() - `Shutdown()` implementation.
- [src/searchd.cpp:477-502]() - Signal handlers.
- [src/searchd.cpp:517-543]() - `SetSignalHandlers()` setup.

---

# Page: CSphIndex: Index Interface and Implementations

# CSphIndex: Index Interface and Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/GetRBitmap.cmake](cmake/GetRBitmap.cmake)
- [src/docidlookup.cpp](src/docidlookup.cpp)
- [src/docidlookup.h](src/docidlookup.h)
- [src/gtests/gtests_rtstuff.cpp](src/gtests/gtests_rtstuff.cpp)
- [src/indexcheck.cpp](src/indexcheck.cpp)
- [src/indexcheck.h](src/indexcheck.h)
- [src/indexer.cpp](src/indexer.cpp)
- [src/indexsettings.cpp](src/indexsettings.cpp)
- [src/indexsettings.h](src/indexsettings.h)
- [src/killlist.cpp](src/killlist.cpp)
- [src/killlist.h](src/killlist.h)
- [src/searchd.cpp](src/searchd.cpp)
- [src/sphinx.cpp](src/sphinx.cpp)
- [src/sphinx.h](src/sphinx.h)
- [src/sphinxexpr.cpp](src/sphinxexpr.cpp)
- [src/sphinxexpr.h](src/sphinxexpr.h)
- [src/sphinxexpr.y](src/sphinxexpr.y)
- [src/sphinxfilter.cpp](src/sphinxfilter.cpp)
- [src/sphinxfilter.h](src/sphinxfilter.h)
- [src/sphinxint.h](src/sphinxint.h)
- [src/sphinxpq.cpp](src/sphinxpq.cpp)
- [src/sphinxpq.h](src/sphinxpq.h)
- [src/sphinxrt.cpp](src/sphinxrt.cpp)
- [src/sphinxrt.h](src/sphinxrt.h)
- [src/sphinxsearch.cpp](src/sphinxsearch.cpp)
- [src/sphinxsearch.h](src/sphinxsearch.h)
- [src/sphinxsort.cpp](src/sphinxsort.cpp)
- [src/sphinxstd.h](src/sphinxstd.h)
- [src/sphinxutils.cpp](src/sphinxutils.cpp)
- [src/sphinxutils.h](src/sphinxutils.h)
- [src/testrt.cpp](src/testrt.cpp)
- [src/tests.cpp](src/tests.cpp)
- [test/test_374/model.bin](test/test_374/model.bin)
- [test/test_374/test.xml](test/test_374/test.xml)
- [test/test_379/model.bin](test/test_379/model.bin)
- [test/test_379/test.xml](test/test_379/test.xml)
- [test/test_400/model.bin](test/test_400/model.bin)
- [test/test_400/test.xml](test/test_400/test.xml)
- [test/test_403/model.bin](test/test_403/model.bin)
- [test/test_403/test.xml](test/test_403/test.xml)
- [test/test_405/model.bin](test/test_405/model.bin)
- [test/test_405/test.xml](test/test_405/test.xml)
- [test/test_430/model.bin](test/test_430/model.bin)
- [test/test_430/test.xml](test/test_430/test.xml)
- [test/test_449/model.bin](test/test_449/model.bin)
- [test/test_449/test.xml](test/test_449/test.xml)
- [test/test_462/model.bin](test/test_462/model.bin)
- [test/test_462/test.xml](test/test_462/test.xml)

</details>



This document describes the core index abstraction layer in Manticore Search. It covers the `CSphIndex` interface and its three primary implementations: `CSphIndex_VLN` (plain disk indexes), `RtIndex_c` (real-time indexes), and `PercolateIndex_c` (percolate indexes).

## Purpose and Scope

The `CSphIndex` class defines the fundamental interface that all searchable indexes must implement in Manticore Search. It provides a unified API for index initialization, lifecycle management, full-text search, attribute updates, and schema access. This abstraction enables the daemon to work with different index types through a consistent interface while allowing each implementation to optimize for its specific storage model.

---

## CSphIndex Interface Overview

### Class Hierarchy

The core abstraction starts with `CSphIndex`, followed by a stub implementation and then specific specialized classes for disk segments and index types.

| Class Name | Role | File Source |
|------------|------|-------------|
| `CSphIndex` | Base abstract interface for all index types. | [src/sphinx.h:589-750]() |
| `CSphIndexStub` | Implements default/no-op behaviors for the interface. | [src/sphinx.h:891-927]() |
| `IndexSegment_c` | Base for indexes that represent a physical disk segment. | [src/sphinx.cpp:1700-1900]() |
| `CSphIndex_VLN` | Implementation for plain (offline) disk indexes. | [src/sphinx.cpp:9500-9800]() |
| `RtIndex_c` | Implementation for Real-Time (RT) indexes. | [src/sphinxrt.cpp:835-950]() |
| `PercolateIndex_c` | Implementation for Percolate (PQ) indexes. | [src/sphinxpq.cpp:82-120]() |

Title: CSphIndex Class Hierarchy
```mermaid
classDiagram
    class CSphIndex {
        <<interface>>
        +SetBase(sNewBase)
        +Prealloc(bStripPath, sWarning)
        +Preread()
        +Lock()
        +Unlock()
        +Dealloc()
        +MultiQuery(tQuery, tResult, iSorters, ppSorters)
        +UpdateAttributes(tUpd, iIndex, bIgnoreNonexistent, sError, sWarning)
        +GetMatchSchema()
        +GetStats()
    }
    
    class CSphIndexStub {
        +m_sIndexName
        +m_sFilename
        +m_tSchema
        +m_pTokenizer
        +m_pDict
    }
    
    class IndexSegment_c {
        +m_tSchema
        +m_pBlobRowBuilder
        +GetMatchSchema()
        +Update_WriteBlobRow()
    }
    
    class CSphIndex_VLN {
        +m_tWordlist
        +m_pDocinfo
        +m_tAttr
    }
    
    class RtIndex_c {
        +m_tRtChunks
        +AddDocument()
        +DeleteDocument()
        +Commit()
    }
    
    class PercolateIndex_c {
        +m_pQueries
        +AddDocument()
        +MatchDocuments()
    }
    
    CSphIndex <|-- CSphIndexStub
    CSphIndexStub <|-- IndexSegment_c
    IndexSegment_c <|-- CSphIndex_VLN
    CSphIndexStub <|-- RtIndex_c
    CSphIndexStub <|-- PercolateIndex_c
```

**Sources:** [src/sphinx.h:589-927](), [src/sphinx.cpp:1700-1900](), [src/sphinxrt.cpp:835-950](), [src/sphinxpq.cpp:82-120]()

---

## Index Implementations

### CSphIndex_VLN: Plain Disk Index

`CSphIndex_VLN` is the implementation for traditional disk-based indexes generated by the `indexer` tool. These are immutable (except for attribute updates) and optimized for high-performance read access.

Title: CSphIndex_VLN Internal Structure and Code Entities
```mermaid
graph TB
    subgraph "CSphIndex_VLN Implementation"
        VLN["CSphIndex_VLN [src/sphinx.cpp]"]
        
        subgraph "Dictionary & Search"
            Wordlist["CSphWordlist m_tWordlist"]
            QSetup["DiskIndexQwordSetup_c"]
            Qword["DiskIndexQword_c"]
        end
        
        subgraph "Storage Entities"
            Docinfo["m_pDocinfo [Attribute Data]"]
            DocinfoIdx["m_pDocinfoIndex [Row Lookup]"]
            Skiplists["m_tSkiplists [SkipData_t]"]
            AttrStorage["CSphAttrStorage m_tAttr"]
        end
        
        subgraph "Extensions"
            Columnar["m_pColumnar [ColumnarIterator]"]
            Docstore["m_pDocstore [DocstoreReader]"]
            SecondaryIdx["SecondaryIndexes"]
        end
    end
    
    VLN --> Wordlist
    VLN --> QSetup
    VLN --> Docinfo
    VLN --> AttrStorage
    VLN --> Columnar
    
    QSetup --> Qword
    Docinfo --> DocinfoIdx
    Columnar --> Docstore
```

**Key Components:**
- **Dictionary Layer:** `CSphWordlist` manages word-to-doclist mappings. `DiskIndexQwordSetup_c` acts as a factory to create `DiskIndexQword_c` objects for query execution [src/sphinx.cpp:195-231]().
- **Document Layer:** `m_pDocinfo` contains row-wise attribute data, while `m_pDocinfoIndex` provides a sparse mapping for DocID to RowID lookups [src/sphinx.cpp:9500-9700]().
- **Skip Lists:** `SkipData_t` accelerates doclist scanning by storing offsets for blocks of documents (default 128) [src/sphinxsearch.cpp:32-49]().
- **Columnar Storage:** Integrates via `m_pColumnar` to provide high-performance attribute scanning using the MCL library [src/sphinx.cpp:10500-10800]().

**Sources:** [src/sphinx.cpp:195-231](), [src/sphinx.cpp:9500-10800](), [src/sphinxsearch.cpp:32-49]()

---

### RtIndex_c: Real-Time Index

`RtIndex_c` manages a hybrid structure of in-memory RAM segments (`RtSegment_t`) and immutable disk chunks (`DiskChunk_c`).

Title: RtIndex_c Hybrid Storage Model
```mermaid
graph TB
    subgraph "RtIndex_c [src/sphinxrt.cpp]"
        Binlog["Binlog m_iSavedTID"]
        
        subgraph "RAM Tier (Hot)"
            RtChunks["RtData_c m_tRtChunks"]
            Seg1["RtSegment_t"]
            Seg2["RtSegment_t"]
            RtChunks --> Seg1
            RtChunks --> Seg2
        end
        
        subgraph "Disk Tier (Cold)"
            DiskChunks["m_dDiskChunks"]
            Chunk1["DiskChunk_c [CSphIndex_VLN]"]
            Chunk2["DiskChunk_c [CSphIndex_VLN]"]
            DiskChunks --> Chunk1
            DiskChunks --> Chunk2
        end
    end
    
    subgraph "RtSegment_t Structure"
        Words["m_dWords [Dictionary]"]
        Docs["m_dDocs [Doclists]"]
        Rows["m_dRows [Attributes]"]
        DeadMap["m_tDeadRowMap"]
    end
    
    Seg1 --> Words
    Seg1 --> Docs
    Seg1 --> Rows
    Seg1 --> DeadMap
    
    Binlog -.-> Seg1
```

**Key Features:**
- **RAM Segments:** `RtSegment_t` uses `CSphTightVector<BYTE>` to store VLB-encoded dictionaries and doclists in memory [src/sphinxrt.cpp:319-470]().
- **Persistence:** All changes are logged to a `Binlog` before being applied to RAM segments [src/sphinxrt.cpp:1150-1200]().
- **Flushing:** When RAM usage exceeds `rt_mem_limit`, segments are converted to `DiskChunk_c` (which wraps `CSphIndex_VLN`) [src/sphinxrt.cpp:3800-4200]().
- **Optimization:** Background tasks merge multiple disk chunks into larger ones to maintain search performance [src/sphinxrt.cpp:8500-9800]().

**Sources:** [src/sphinxrt.cpp:80-90](), [src/sphinxrt.cpp:319-470](), [src/sphinxrt.cpp:3800-4200](), [src/sphinxrt.h:37-180]()

---

### PercolateIndex_c: Percolate Index

`PercolateIndex_c` implements the "Percolate" or "Reverse Search" functionality, where queries are stored and matched against incoming documents.

**Internal Structure:**
- **Stored Queries:** Queries are stored as `StoredQuery_t` objects, containing a parsed `XQQuery_t` tree and fast-rejection metadata [src/sphinxpq.cpp:35-57]().
- **Matching:** `MatchDocuments()` tokenizes incoming data and evaluates stored queries. It uses `m_dRejectTerms` (hashes of required terms) to quickly skip queries that cannot possibly match [src/sphinxpq.cpp:2500-3200]().
- **Concurrency:** Uses a `RwLock_t` (`m_tLock`) to manage concurrent access to the query set during updates and searches [src/sphinxpq.cpp:152-156]().

**Sources:** [src/sphinxpq.cpp:35-156](), [src/sphinxpq.cpp:2500-3200](), [src/sphinxpq.h:26-80]()

---

## Core Operations & Data Flow

### Query Execution (MultiQuery)

The `MultiQuery` method is the primary entry point for searching an index.

1. **Setup:** The index creates a `CSphQueryContext` and initializes rankers and sorters [src/sphinx.cpp:14500-14800]().
2. **Word Lookup:** For each keyword, the index uses its dictionary (Wordlist or RT dictionary) to find doclist offsets [src/sphinx.cpp:195-223]().
3. **Execution:** The ranker (e.g., `ExtRanker_c`) iterates through doclists, calculates relevance, and pushes candidates to an `ISphMatchSorter` [src/sphinxsearch.cpp:142-180]().
4. **Finalization:** The sorter (e.g., `CSphMatchQueue`) flattens the top matches into the final result set [src/sphinxsort.cpp:117-137]().

**Sources:** [src/sphinx.cpp:14500-15500](), [src/sphinxsearch.cpp:142-180](), [src/sphinxsort.cpp:117-137]()

### Attribute Updates

Indexes support atomic updates to document attributes:

- **Plain Indexes:** Modify the `.spa` (row-wise) or `.spb` (blob) files directly on disk [src/sphinx.cpp:16800-17500]().
- **RT Indexes:** Update the active RAM segment or the relevant disk chunk. RT updates are also written to the binlog for crash recovery [src/sphinxrt.cpp:6200-6800]().
- **In-place vs. Blob:** Numeric attributes are updated in-place. String, MVA, and JSON attributes require rebuilding the "blob" row via `m_pBlobRowBuilder` [src/sphinx.cpp:1700-1900]().

**Sources:** [src/sphinx.cpp:1700-1900](), [src/sphinx.cpp:16800-17500](), [src/sphinxrt.cpp:6200-6800]()

---

## Lifecycle Management

### Initialization (Prealloc & Preread)

Indexes follow a strict initialization sequence:
1. **SetBase:** Sets the file path prefix [src/sphinx.cpp:11500]().
2. **Prealloc:** Opens file handles, validates the `.sph` header, and maps the dictionary and doclists into the process address space [src/sphinx.cpp:11600-11800]().
3. **Preread:** (Optional) Loads frequently used data (like the dictionary or attribute data) into the OS page cache or RAM to minimize first-query latency [src/sphinx.cpp:11900-12200]().

**Sources:** [src/sphinx.cpp:11500-12200]()

### Index Rotation

Rotation allows replacing a plain index with a newer version without downtime:
- The new index is loaded via `Prealloc` with a `.new` extension.
- The daemon atomically swaps the pointers to the index objects.
- Old index objects are reference-counted; they are deallocated only after the last query using them finishes [src/searchd.cpp:3200-3800]().

**Sources:** [src/searchd.cpp:3200-3800]()

---

# Page: Thread Management and Concurrency

# Thread Management and Concurrency

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/coroutine.cpp](src/coroutine.cpp)
- [src/coroutine.h](src/coroutine.h)
- [src/detail/coroutine_impl.h](src/detail/coroutine_impl.h)
- [src/gtests/gtests_globalstate.cpp](src/gtests/gtests_globalstate.cpp)
- [src/gtests/gtests_rtstuff.cpp](src/gtests/gtests_rtstuff.cpp)
- [src/gtests/gtests_searchd.cpp](src/gtests/gtests_searchd.cpp)
- [src/gtests/gtests_searchdaemon.cpp](src/gtests/gtests_searchdaemon.cpp)
- [src/gtests/gtests_threadstuff.cpp](src/gtests/gtests_threadstuff.cpp)
- [src/indexer.cpp](src/indexer.cpp)
- [src/searchd.cpp](src/searchd.cpp)
- [src/sphinx.cpp](src/sphinx.cpp)
- [src/sphinx.h](src/sphinx.h)
- [src/sphinxexpr.cpp](src/sphinxexpr.cpp)
- [src/sphinxexpr.h](src/sphinxexpr.h)
- [src/sphinxexpr.y](src/sphinxexpr.y)
- [src/sphinxfilter.cpp](src/sphinxfilter.cpp)
- [src/sphinxfilter.h](src/sphinxfilter.h)
- [src/sphinxint.h](src/sphinxint.h)
- [src/sphinxpq.cpp](src/sphinxpq.cpp)
- [src/sphinxpq.h](src/sphinxpq.h)
- [src/sphinxrt.cpp](src/sphinxrt.cpp)
- [src/sphinxrt.h](src/sphinxrt.h)
- [src/sphinxsearch.cpp](src/sphinxsearch.cpp)
- [src/sphinxsearch.h](src/sphinxsearch.h)
- [src/sphinxsort.cpp](src/sphinxsort.cpp)
- [src/sphinxstd.h](src/sphinxstd.h)
- [src/sphinxutils.cpp](src/sphinxutils.cpp)
- [src/sphinxutils.h](src/sphinxutils.h)
- [src/task_dispatcher.cpp](src/task_dispatcher.cpp)
- [src/task_dispatcher.h](src/task_dispatcher.h)
- [src/testrt.cpp](src/testrt.cpp)
- [src/tests.cpp](src/tests.cpp)
- [src/threadutils.cpp](src/threadutils.cpp)
- [src/threadutils.h](src/threadutils.h)

</details>



Manticore Search employs a sophisticated thread management and coroutine system to handle concurrent operations efficiently. This document explains the fundamental architecture of thread management in Manticore, including the thread pool system, coroutine-based concurrency model, and synchronization mechanisms used throughout the codebase.

## Threading Architecture Overview

Manticore uses a hybrid threading model that combines traditional operating system threads with a lightweight coroutine system. This approach allows it to efficiently handle many concurrent connections and queries without the overhead of one thread per client.

### Thread Management Entities

The following diagram maps the high-level threading components to their respective code entities and namespaces.

Title: Threading Model to Code Entity Mapping
```mermaid
flowchart TD
    subgraph "Threads Namespace"
        GlobalPool["Global Work Pool (Threads::GlobalWorkPool)"]
        WorkerThd["Worker Threads (Threads::Thread_c)"]
        TaskDisp["Task Dispatcher (TaskDispatcher_c)"]
    end

    subgraph "Coro Namespace"
        Scheduler["Coro::Scheduler_c"]
        CoroTask["Coro::Task_c"]
        CoroStack["Coro::Stack_t"]
    end

    subgraph "Daemon Control (searchd.cpp)"
        MainLoop["Main Loop (ServiceMain)"]
        TickPool["Tick Pool (g_pTickPoolThread)"]
        NetLoop["Net Loops (g_dNetLoops)"]
    end

    MainLoop -->|Initializes| GlobalPool
    GlobalPool -->|Spawns| WorkerThd
    WorkerThd -->|Runs| Scheduler
    Scheduler -->|Manages| CoroTask
    CoroTask -->|Uses| CoroStack
    TaskDisp -->|Feeds| GlobalPool
    TickPool -->|Schedules| NetLoop
```
Sources:
- [src/searchd.cpp:104-106]()
- [src/searchd.cpp:150-151]()
- [src/sphinx.h:23-23]()
- [src/coroutine.h:39-39]()

## Thread Pools and Worker Threads

Manticore implements a thread pool system to manage worker threads that process incoming requests. The main thread pool is initialized during startup and contains a configurable number of worker threads.

### Main Thread Pool Configuration

Thread pool size is influenced by several configuration settings and environment variables. The system tracks available workers through `GlobalWorkPool()` to clamp parallel operations like embeddings or KNN builds.

Sources:
- [src/searchd.cpp:126-129]()
- [src/sphinxrt.cpp:187-198]()

### Thread Roles and Safety Annotations

Manticore uses thread roles and Clang thread-safety annotations to enforce concurrency constraints at compile time:

| Role Name | Variable Name | Purpose |
| :--- | :--- | :--- |
| `ThreadRole` | `MainThread` | Functions which must be called only from the primary process thread. |
| `ThreadRole` | `HandlerThread` | Threads responsible for serving client network requests. |

Sources:
- [src/searchd.cpp:180-181]()
- [src/sphinxstd.h:55-55]()

## Coroutine System

Manticore implements a lightweight coroutine system for cooperative multitasking. This allows the system to handle thousands of concurrent operations (like waiting for I/O from multiple agents in a distributed query) without dedicating a full OS thread to each one.

### Coroutine Implementation and Scheduling

The coroutine system is used extensively in RT index operations and Percolate queries. The scheduler manages execution flow, allowing tasks to yield when blocked.

Title: Coroutine Execution Flow
```mermaid
sequenceDiagram
    participant W as Worker Thread
    participant S as Coro::Scheduler_c
    participant C1 as Coroutine A
    participant C2 as Coroutine B

    W->>S: Run()
    S->>C1: Resume()
    Note over C1: Executing Logic...
    C1->>S: Yield() / Suspend()
    S->>C2: Resume()
    Note over C2: Executing Logic...
    C2->>S: Yield()
    S->>W: Return to OS Loop
```
Sources:
- [src/sphinx.cpp:39-39]()
- [src/sphinxrt.cpp:31-31]()
- [src/sphinxpq.cpp:19-19]()

### Stack Requirements

Manticore carefully manages coroutine stacks. Different operations (like Percolate queries) have specific stack requirements defined in the code to handle deep expression trees:

```cpp
// Stack size constants from sphinxpq.cpp
#ifdef NDEBUG
static constexpr int PQ_BASE_STACK = 24 * 1024;
#else
static constexpr int PQ_BASE_STACK = 40 * 1024;
#endif
```
Sources:
- [src/sphinxpq.cpp:50-54]()

## Synchronization Mechanisms

Manticore employs various synchronization mechanisms to ensure thread safety. These include both traditional thread synchronization and coroutine-aware variants.

### Coroutine-Aware Synchronization

The `Threads` namespace and coroutine integration provide specialized synchronization primitives that interact with the scheduler:

- `RwLock_t`: A read-write lock used extensively in Real-Time (RT) index segments and Percolate indexes.
- `ISphRefcountedMT`: A thread-safe reference counting interface for shared objects like `StoredQuery_t`.

Sources:
- [src/sphinxrt.cpp:155-155]()
- [src/sphinxpq.cpp:35-35]()
- [src/sphinxpq.cpp:155-155]()

### Lock-Free Structures and Atomics

For high-performance paths, Manticore uses atomic variables and lock-free patterns:

- **RT Index Updates**: Uses `volatile bool &RTChangesAllowed()` to globally gate RT operations [src/sphinxrt.cpp:145-149]().
- **Atomic Counters**: Used for tracking active operations and enforcing limits without full mutexes.

Sources:
- [src/sphinxrt.cpp:54-54]()
- [src/sphinxrt.cpp:145-149]()

### Synchronization Primitives Table

| Primitive | Code Entity | Context |
| :--- | :--- | :--- |
| **Standard Mutex** | `ISphMutex` (via `sphinxstd.h`) | Thread-level exclusive access. |
| **RW Lock** | `RwLock_t` | Thread-level shared/exclusive access. |
| **Scoped Lock** | `template ScopedLock_t` | RAII-style lock management. |
| **Atomic** | `std::atomic` | Lock-free counters and flags. |

Sources:
- [src/sphinxstd.h:56-59]()
- [src/sphinxrt.cpp:54-54]()

## Task Dispatcher

The `TaskDispatcher_c` is the central hub for distributing work across the thread pool. It manages task queues and ensures that load is balanced across available workers.

### Task Priority

Manticore supports task prioritization to prevent background tasks from starving client queries:

```cpp
static int g_iLowPriorityDivisor = 10; // how smaller quantum low-priority tasks take comparing to normal
```
Sources:
- [src/sphinx.cpp:141-141]()

### Parallelism Control

The system dynamically adjusts parallelism for heavy operations like KNN building or Merging based on worker availability:

```cpp
int GetEmbeddingsThreadsToUse ( int iMaxOverride )
{
	auto * pPool = GlobalWorkPool();
	int iWorkers = pPool ? pPool->WorkingThreads() : 1;
	// ... logic to clamp by free workers ...
}
```
Sources:
- [src/sphinxrt.cpp:188-198]()

## Real-Time Index Concurrency

The Real-Time (RT) index implementation (`RtIndex_c`) is a primary user of the threading and coroutine model. It must handle simultaneous inserts, deletes, and searches.

Title: RT Index Concurrency Model
```mermaid
flowchart LR
    subgraph "Concurrent Operations"
        Insert["Insert Coro"]
        Search["Search Coro"]
        Merge["Merge Thread"]
    end

    subgraph "RT Components"
        Lock["RwLock_t (m_tLock)"]
        RAM["RAM Chunk"]
        Disk["Disk Chunks"]
    end

    Insert -->|Write Lock| Lock
    Search -->|Read Lock| Lock
    Merge -->|Exclusive Lock| Lock
    
    Lock --> RAM
    Lock --> Disk
```
Sources:
- [src/sphinxrt.cpp:75-75]()
- [src/sphinxrt.cpp:155-155]()

### Simultaneous Save Limits

To prevent disk I/O saturation, Manticore limits how many RAM segments can be flushed to disk simultaneously:

```cpp
int SIMULTANEOUS_SAVE_LIMIT = 2; // how many save ops we allow a time
```
Sources:
- [src/sphinxrt.cpp:90-90]()

## Interrupts and Execution Control

Manticore provides mechanisms to gracefully interrupt long-running queries or operations across threads.

1. **sphInterruptNow()**: Immediately signals that the current query should be interrupted [src/sphinx.h:81-81]().
2. **sphInterrupted()**: Polled by execution loops to check for termination signals [src/sphinx.h:84-84]().

Sources:
- [src/sphinx.h:81-84]()

---

# Page: Network Communication and Protocol Handlers

# Network Communication and Protocol Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/accumulator.cpp](src/accumulator.cpp)
- [src/accumulator.h](src/accumulator.h)
- [src/auth/auth_proto_http.cpp](src/auth/auth_proto_http.cpp)
- [src/auth/auth_proto_mysql.cpp](src/auth/auth_proto_mysql.cpp)
- [src/client_task_info.cpp](src/client_task_info.cpp)
- [src/client_task_info.h](src/client_task_info.h)
- [src/net_action_accept.cpp](src/net_action_accept.cpp)
- [src/netreceive_api.cpp](src/netreceive_api.cpp)
- [src/netreceive_api.h](src/netreceive_api.h)
- [src/netreceive_http.cpp](src/netreceive_http.cpp)
- [src/netreceive_http.h](src/netreceive_http.h)
- [src/netreceive_ql.cpp](src/netreceive_ql.cpp)
- [src/netreceive_ql.h](src/netreceive_ql.h)
- [src/networking_daemon.cpp](src/networking_daemon.cpp)
- [src/networking_daemon.h](src/networking_daemon.h)
- [src/searchdaemon.cpp](src/searchdaemon.cpp)
- [src/searchdaemon.h](src/searchdaemon.h)
- [src/searchdhttp.cpp](src/searchdhttp.cpp)
- [src/searchdreplication.cpp](src/searchdreplication.cpp)
- [src/searchdreplication.h](src/searchdreplication.h)
- [src/searchdssl.cpp](src/searchdssl.cpp)
- [src/searchdssl.h](src/searchdssl.h)
- [src/searchdssl_stub.cpp](src/searchdssl_stub.cpp)
- [src/task_info.cpp](src/task_info.cpp)
- [src/task_info.h](src/task_info.h)
- [test/clt-tests/buddy-plugins/test-auth-action-read.rec](test/clt-tests/buddy-plugins/test-auth-action-read.rec)
- [test/clt-tests/buddy-plugins/test-auth-mysql.rec](test/clt-tests/buddy-plugins/test-auth-mysql.rec)

</details>



This document describes Manticore Search's network communication layer, including socket abstractions, buffer management, and the protocol handlers that serve client requests. This layer sits between the `searchd` daemon's core and external clients, handling connection management, data serialization, and protocol-specific message parsing.

---

## Socket Wrappers and Platform Abstraction

Manticore Search provides a platform-independent layer over BSD sockets to handle differences between Windows and UNIX systems. These wrappers are defined in [src/searchdaemon.h:30-94]() and serve as the foundation for all network I/O.

### Platform-Specific Definitions

```mermaid
graph TB
    subgraph "Platform_Detection"
        [Platform_Node] -->|Windows| [Win_Defs]
        [Platform_Node] -->|UNIX| [Unix_Defs]
    end
    
    subgraph "Unified_Interface"
        [Win_Defs] --> [Wrappers]
        [Unix_Defs] --> [Wrappers]
        [Wrappers] --> [sphSockRecv]
        [Wrappers] --> [sphSockSend]
        [Wrappers] --> [sphSockClose]
    end
    
    subgraph "Usage_Space"
        [sphSockRecv] --> [Protocol_Handlers]
        [sphSockSend] --> [Agent_Connections]
    end

    [Platform_Node] ["Platform Detection"]
    [Win_Defs] ["Windows Socket API<br/>winsock2.h<br/>WSAPoll, closesocket"]
    [Unix_Defs] ["BSD Socket API<br/>sys/socket.h<br/>poll/epoll, close"]
    [Wrappers] ["Unified Socket Wrappers"]
    [sphSockRecv] ["sphSockRecv()"]
    [sphSockSend] ["sphSockSend()"]
    [sphSockClose] ["sphSockClose()"]
    [Protocol_Handlers] ["MySQL / HTTP / Binary Handlers"]
    [Agent_Connections] ["Distributed Search Agents"]
```

**Sources:** [src/searchdaemon.h:30-94]()

| Function | Windows Implementation | UNIX Implementation | Purpose |
|----------|----------------------|---------------------|---------|
| `sphSockRecv` | `::recv()` | `::recv(..., MSG_NOSIGNAL)` | Receive data from socket |
| `sphSockSend` | `::send()` | `::send(..., MSG_NOSIGNAL)` | Send data to socket |
| `sphSockClose` | `::closesocket()` | `::close()` | Close socket descriptor |
| `poll` | `WSAPoll()` | System `poll()` | Poll for socket events |
| `sphIovec` | `WSABUF` | `iovec` | Scatter-gather I/O structure |

The `MSG_NOSIGNAL` flag on UNIX prevents `SIGPIPE` signals when writing to closed connections [src/searchdaemon.h:82-87]().

**Sources:** [src/searchdaemon.h:36-94]()

### Socket Utility Functions

Additional socket manipulation functions are declared in [src/searchdaemon.h:251-274]():

- `sphSockError()` / `sphSockGetErrno()`: Cross-platform error handling.
- `sphSetSockNB()`: Set non-blocking mode.
- `sphSetSockNodelay()`: Disable Nagle's algorithm (`TCP_NODELAY`).
- `sphSetSockTFO()`: Enable TCP Fast Open (TFO).

**Sources:** [src/searchdaemon.h:251-274]()

---

## Network Daemon and Event Loop

The networking core is built around `CSphNetLoop`, which manages a high-performance polling loop (using `epoll`, `kqueue`, or `poll` via the `NetPooller_c` abstraction).

### The NetLoop Architecture

```mermaid
graph TD
    [searchd] --> [CSphNetLoop]
    [CSphNetLoop] --> [NetPooller_c]
    [NetPooller_c] --> [ISphNetAction]
    
    subgraph "Event_Sources"
        [NetActionAccept_c] -- "New Conn" --> [ISphNetAction]
        [CSphWakeupEvent] -- "Internal Trigger" --> [ISphNetAction]
    end

    [CSphNetLoop] ["CSphNetLoop<br/>src/networking_daemon.cpp"]
    [NetPooller_c] ["NetPooller_c<br/>Poller Implementation"]
    [ISphNetAction] ["ISphNetAction Interface<br/>src/networking_daemon.h"]
    [NetActionAccept_c] ["NetActionAccept_c<br/>src/net_action_accept.cpp"]
    [CSphWakeupEvent] ["CSphWakeupEvent<br/>src/networking_daemon.cpp"]
```

**Sources:** [src/networking_daemon.cpp:111-232](), [src/networking_daemon.h:36-53]()

- **`CSphNetLoop`**: Orchestrates the polling thread. It uses an internal `Impl_c` to manage active actions and pending updates [src/networking_daemon.cpp:111-140]().
- **`ISphNetAction`**: A base class for any object that can be polled. It defines the `Process()` callback [src/networking_daemon.h:36-53]().
- **`NetActionAccept_c`**: Specialized action that listens for new connections on a port and spawns protocol-specific handlers [src/net_action_accept.cpp:150-158]().
- **`CSphWakeupEvent`**: A pipe-based or socket-based event used to wake up the poller from other threads (e.g., when a background task completes) [src/networking_daemon.cpp:41-72]().

**Sources:** [src/networking_daemon.cpp:13-232](), [src/net_action_accept.cpp:150-250]()

---

## Buffer Management

Manticore uses specialized buffer classes for efficient network I/O, handling serialization, network byte order conversion, and asynchronous reads/writes.

### Output Buffers

The base class `ISphOutputBuffer` [src/searchdaemon.h:285-408]() provides methods for serializing various data types into network byte order:

- **Integer types**: `SendInt()`, `SendDword()`, `SendWord()`, `SendByte()`.
- **Little-endian variants**: `SendLSBDword()`, `SendLSBWord()` - for protocols requiring little-endian like MySQL [src/searchdaemon.h:313-325]().
- **MySQL Specifics**: `MysqlPackInt` and `MysqlSendInt` handle length-coded binary integers [src/netreceive_ql.cpp:56-108]().

**Sources:** [src/searchdaemon.h:285-408](), [src/netreceive_ql.cpp:56-108]()

### Input Buffers

The `InputBuffer_c` class [src/searchdaemon.h:483-556]() provides deserialization:

- **Deserialization**: `GetInt()`, `GetDword()`, `GetWord()`, `GetByte()`.
- **Async Buffers**: `AsyncNetInputBuffer_c` [src/networking_daemon.h:122-196]() extends this to support non-blocking reads from a backend socket. It includes `Probe()` to identify the protocol by peeking at initial bytes [src/networking_daemon.h:156]().

**Sources:** [src/searchdaemon.h:483-556](), [src/networking_daemon.h:122-196]()

---

## Protocol Handlers

Manticore Search implements three distinct network protocols, each optimized for different client types.

### Connection Multiplexing

When a connection is accepted, `MultiServe` [src/net_action_accept.cpp:112-148]() determines the protocol using `pBuf->Probe()` and dispatches to the correct handler:

- **`SqlServe`**: MySQL Protocol [src/net_action_accept.cpp:120]().
- **`HttpServe`**: HTTP JSON API [src/net_action_accept.cpp:142]().
- **`ApiServe`**: Binary API (SphinxAPI) [src/net_action_accept.cpp:135]().

**Sources:** [src/net_action_accept.cpp:112-148]()

### HTTP Protocol Handler (`HttpServe`)

The HTTP handler [src/netreceive_http.cpp:126-270]() supports multiple endpoints and content encodings.

- **Request Parsing**: Uses `HttpRequestParser_c` [src/searchdhttp.cpp:468-545]() to process headers.
- **Endpoints**: Routed via `StrToHttpEndpoint` [src/searchdhttp.cpp:182-192]() to handlers like `/sql`, `/json/search`, or `/_bulk`.
- **Logging**: Supports a `LoggingAsyncNetBuffer_c` layer for verbose HTTP debugging [src/netreceive_http.cpp:29-112]().

**Sources:** [src/netreceive_http.cpp:126-270](), [src/searchdhttp.cpp:157-192]()

### MySQL Protocol Handler (`SqlServe`)

The MySQL protocol handler [src/netreceive_ql.cpp]() allows clients to connect using standard MySQL libraries.

- **Handshake**: Initiated by `SqlServe` to negotiate capabilities like SSL and compression.
- **Packet Handling**: `SQLPacketHeader_c` provides RAII-based MySQL packet construction [src/netreceive_ql.cpp:162-182]().
- **Command Loop**: Processes `COM_QUERY` (SQL statements), `COM_PING`, and `COM_QUIT`.

**Sources:** [src/netreceive_ql.cpp:162-182](), [src/netreceive_ql.cpp:32-160]()

### Binary Protocol Handler (`ApiServe`)

The legacy binary protocol uses fixed command codes and versions [src/searchdaemon.h:145-164]().

- **Command Versions**: `VER_COMMAND_SEARCH`, `VER_COMMAND_EXCERPT`, etc.
- **Handshake**: Exchanges `SPHINX_SEARCHD_PROTO` dword [src/netreceive_api.cpp:40]().
- **Command Loop**: Reads 8-byte header (command + version + length) and dispatches based on `SearchdCommand_e` [src/netreceive_api.cpp:138-141]().

**Sources:** [src/searchdaemon.h:145-164](), [src/netreceive_api.cpp:21-200]()

---

## SSL/TLS Support

SSL support is implemented via OpenSSL and integrated into the asynchronous I/O layer.

- **`MakeSecureLayer`**: Wraps an `AsyncNetBuffer_c` with an SSL encryption layer [src/netreceive_http.cpp:168]().
- **`GetSslCtx`**: Manages the global `SSL_CTX` [src/searchdssl.cpp:167-192]().
- **In-Memory Keys**: If no certificates are provided, Manticore can generate self-signed keys in memory via `GenerateInMemorySslKeys` [src/searchdssl.cpp:209-280]().

**Sources:** [src/searchdssl.cpp:167-280](), [src/netreceive_http.cpp:167-168]()

---

## Replication and Clustering

For distributed search and replication, Manticore Search acts as both a server and a client.

- **`ReplicationCluster_t`**: Manages Galera-based replication state [src/searchdreplication.cpp:67-241]().
- **`RtAccum_t`**: Accumulates real-time index updates and handles their serialization for replication [src/accumulator.cpp:30-125]().
- **Distributed Agents**: Managed via HA strategies and persistent connection pools (covered in [Section 5.3]()).

**Sources:** [src/searchdreplication.cpp:67-241](), [src/accumulator.cpp:30-125]()

---

# Page: Query Processing

# Query Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ddl.l](src/ddl.l)
- [src/ddl.y](src/ddl.y)
- [src/gtests/gtests_rtstuff.cpp](src/gtests/gtests_rtstuff.cpp)
- [src/indexer.cpp](src/indexer.cpp)
- [src/searchd.cpp](src/searchd.cpp)
- [src/searchdddl.cpp](src/searchdddl.cpp)
- [src/searchdddl.h](src/searchdddl.h)
- [src/searchdsql.cpp](src/searchdsql.cpp)
- [src/searchdsql.h](src/searchdsql.h)
- [src/sphinx.cpp](src/sphinx.cpp)
- [src/sphinx.h](src/sphinx.h)
- [src/sphinxexpr.cpp](src/sphinxexpr.cpp)
- [src/sphinxexpr.h](src/sphinxexpr.h)
- [src/sphinxexpr.y](src/sphinxexpr.y)
- [src/sphinxfilter.cpp](src/sphinxfilter.cpp)
- [src/sphinxfilter.h](src/sphinxfilter.h)
- [src/sphinxint.h](src/sphinxint.h)
- [src/sphinxpq.cpp](src/sphinxpq.cpp)
- [src/sphinxpq.h](src/sphinxpq.h)
- [src/sphinxql.l](src/sphinxql.l)
- [src/sphinxql.y](src/sphinxql.y)
- [src/sphinxrt.cpp](src/sphinxrt.cpp)
- [src/sphinxrt.h](src/sphinxrt.h)
- [src/sphinxsearch.cpp](src/sphinxsearch.cpp)
- [src/sphinxsearch.h](src/sphinxsearch.h)
- [src/sphinxsort.cpp](src/sphinxsort.cpp)
- [src/sphinxstd.h](src/sphinxstd.h)
- [src/sphinxutils.cpp](src/sphinxutils.cpp)
- [src/sphinxutils.h](src/sphinxutils.h)
- [src/testrt.cpp](src/testrt.cpp)
- [src/tests.cpp](src/tests.cpp)

</details>



## Purpose and Scope

Query processing encompasses the complete lifecycle of a search query in Manticore Search, from initial reception through parsing, optimization, execution, and final result delivery. This page provides an overview of the architecture and data flow through the query processing system.

For detailed information about specific subsystems:
- [SQL Parsing (SphinxQL and DDL)](#3.1) — The SQL parser architecture: `sphinxql.y` and `ddl.y` grammars, lexical analysis, and statement structures.
- [Query Execution Pipeline](#3.2) — Complete query execution flow: tokenization, dictionary lookup, hit collection, filtering, and expression evaluation.
- [Ranking and Sorting](#3.3) — Ranking algorithms (BM25, proximity), sorting mechanisms (`ISphMatchSorter`), and match queue implementations.
- [Snippet Generation and Highlighting](#3.4) — `SnippetBuilder_c` architecture, `SNIPPET()` and `HIGHLIGHT()` functions, and text highlighting.

## Query Entry Points and Protocol Handlers

Queries enter the system through protocol handlers that convert protocol-specific formats into an internal representation. The `searchd` daemon manages these listeners and dispatches requests to appropriate handlers.

### Code-to-Logic Mapping: Protocol Entry

The following diagram bridges the network listeners to the internal parsing entities.

```mermaid
graph TD
    Client["Client Application"]
    
    subgraph "searchd Listeners [src/searchd.cpp]"
        MySQL_Port["MySQL Port (9306)<br/>g_dListeners"]
        HTTP_Port["HTTP Port (9308)<br/>g_dListeners"]
        Binary_Port["Binary Port (9312)<br/>g_dListeners"]
    end
    
    subgraph "Parsing Logic"
        MySQL_Handler["SqlParser_c<br/>[src/sphinxql.y]"]
        HTTP_Handler["JsonQueryParser<br/>[src/sphinxjsonquery.h]"]
        Binary_Handler["HandleCommandSearch()<br/>[src/searchd.cpp]"]
    end
    
    SqlStmt["SqlStmt_t<br/>Parsed statement"]
    CSphQuery_Obj["CSphQuery<br/>[src/sphinx.h]"]
    
    Client --> MySQL_Port
    Client --> HTTP_Port
    Client --> Binary_Port
    
    MySQL_Port --> MySQL_Handler
    HTTP_Port --> HTTP_Handler
    Binary_Port --> Binary_Handler
    
    MySQL_Handler --> SqlStmt
    SqlStmt --> CSphQuery_Obj
    HTTP_Handler --> CSphQuery_Obj
    Binary_Handler --> CSphQuery_Obj
```

**Sources:** [src/searchd.cpp:133-134](), [src/sphinxql.y:13-16](), [src/sphinxint.h:18-19]()

### Protocol-Specific Handling

*   **MySQL Protocol:** Uses the SphinxQL dialect parser generated from `src/sphinxql.y` [src/sphinxql.y:1-15](). The parser produces `SqlStmt_t` structures. The main parsing entry point is `yyparse()` which processes the token stream from the lexer.
*   **HTTP Protocol:** Handled via the JSON query parser which converts JSON query syntax into `CSphQuery` objects [src/sphinxint.h:19]().
*   **Binary Protocol:** Legacy SphinxAPI protocol processed through internal command handlers in `searchd.cpp`.

## CSphQuery: The Central Query Object

All query protocols converge to the `CSphQuery` class (and related structures), which serves as the unified internal representation for search requests.

**Key Components in Query Representation:**
*   **Match Modes:** Defines how full-text queries are matched (e.g., `SPH_MATCH_EXTENDED`).
*   **Rankers:** Ranking algorithms such as `SPH_RANK_PROXIMITY_BM25`, `SPH_RANK_BM25`, or expression-based ranking `SPH_RANK_EXPR` [src/sphinx.cpp:194-207]().
*   **Filters:** Array of `CSphFilterSettings` for attribute filtering, supporting ranges, MVA values, and geo-distances [src/sphinxint.h:17]().
*   **KNN:** Configuration for K-Nearest Neighbors vector search [src/searchd.cpp:35-37]().

**Sources:** [src/sphinx.cpp:194-207](), [src/sphinxint.h:17](), [src/searchd.cpp:35-37]()

## Query Optimization and Routing

After parsing, queries are routed based on the index type. Manticore supports local execution (plain, RT, percolate) and distributed execution (remote agents).

### Execution Flow Diagram

```mermaid
graph TD
    CSphQuery["CSphQuery<br/>Parsed query object"]
    
    IndexType{"Index Type<br/>Routing Decision"}
    
    subgraph "Local Execution"
        PlainIndex["CSphIndex_VLN<br/>Plain Disk Index"]
        RTIndex["RtIndex_c<br/>[src/sphinxrt.cpp]"]
    end
    
    subgraph "Distributed Execution"
        DistrExec["MultiAgentDesc_c<br/>HA Agent Selection"]
        RemoteQuery["Remote searchd nodes"]
    end
    
    MergeResults["Result Merging<br/>[src/sphinxsort.cpp]"]
    
    CSphQuery --> IndexType
    IndexType -->|Local| PlainIndex
    IndexType -->|Local| RTIndex
    IndexType -->|Distributed| DistrExec
    DistrExec --> RemoteQuery
    
    PlainIndex --> MergeResults
    RTIndex --> MergeResults
    RemoteQuery --> MergeResults
```

**Sources:** [src/sphinxrt.cpp:1-50](), [src/sphinxsort.cpp:188-215](), [src/searchd.cpp:16-18]()

## Query Execution Pipeline

The core execution pipeline involves transforming the query string into a stream of matching documents.

### Pipeline Components

1.  **Tokenization:** The query string is tokenized using `ISphTokenizer` [src/indexer.cpp:26]().
2.  **Dictionary Lookup:** Tokens are converted to word IDs via `GetWordID()` in the dictionary subsystem [src/indexer.cpp:216-218]().
3.  **Hit Collection:** The engine iterates through documents using `GetNextDoc()` and `AdvanceTo()` [src/sphinxsearch.cpp:56-70]().
4.  **Ranking:** `ExtRanker_c` calculates relevance based on the selected mode [src/sphinxsearch.cpp:139-163]().
5.  **Filtering & Expressions:** Attributes are checked via `ISphFilter` and expressions evaluated via `ISphExpr` [src/sphinxexpr.cpp:141-147]().

**Sources:** [src/indexer.cpp:26](), [src/sphinxsearch.cpp:56-70](), [src/sphinxsearch.cpp:139-163](), [src/sphinxexpr.cpp:141-147]()

## Result Collection and Sorting

Results are managed by the `ISphMatchSorter` interface [src/sphinxsort.cpp:180]().

*   **CSphMatchQueue:** A binary heap-based priority queue for top-K selection [src/sphinxsort.cpp:87-100]().
*   **Flattening:** Once execution finishes, `Flatten()` extracts the sorted matches into the final result set [src/sphinxsort.cpp:117-137]().
*   **Grouping:** Aggregation and group-wise sorting are handled through the grouper and priority queue logic [src/sphinxsort.cpp:102-114]().

**Sources:** [src/sphinxsort.cpp:87-100](), [src/sphinxsort.cpp:117-137](), [src/sphinxsort.cpp:180]()

## Performance and Constraints

Manticore includes several mechanisms to ensure query performance:

*   **Query Cache:** `QcacheEntry_c` stores results to bypass execution for identical queries [src/sphinxsearch.cpp:180-181]().
*   **Timeouts:** Execution can be interrupted via `sphInterruptNow()` or `sphInterrupted()` checks [src/sphinx.h:81-84]().
*   **Early Termination:** The engine uses predicted costs to manage execution time limits [src/sphinxint.h:58-64]().

**Sources:** [src/sphinx.h:81-84](), [src/sphinxint.h:58-64](), [src/sphinxsearch.cpp:180-181]()

---

# Page: SQL Parsing (SphinxQL and DDL)

# SQL Parsing (SphinxQL and DDL)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ddl.l](src/ddl.l)
- [src/ddl.y](src/ddl.y)
- [src/searchdddl.cpp](src/searchdddl.cpp)
- [src/searchdddl.h](src/searchdddl.h)
- [src/searchdsql.cpp](src/searchdsql.cpp)
- [src/searchdsql.h](src/searchdsql.h)
- [src/sphinxql.l](src/sphinxql.l)
- [src/sphinxql.y](src/sphinxql.y)
- [src/sphinxql_debug.cpp](src/sphinxql_debug.cpp)
- [src/sphinxql_debug.h](src/sphinxql_debug.h)
- [src/sphinxql_debug.l](src/sphinxql_debug.l)
- [src/sphinxql_debug.y](src/sphinxql_debug.y)
- [src/sphinxql_extra.cpp](src/sphinxql_extra.cpp)
- [src/sphinxql_extra.l](src/sphinxql_extra.l)
- [src/sphinxql_extra.y](src/sphinxql_extra.y)
- [src/sphinxql_second.cpp](src/sphinxql_second.cpp)
- [src/sphinxql_second.l](src/sphinxql_second.l)
- [src/sphinxql_second.y](src/sphinxql_second.y)
- [test/test_272/model.bin](test/test_272/model.bin)
- [test/test_272/test.xml](test/test_272/test.xml)
- [test/test_273/model.bin](test/test_273/model.bin)
- [test/test_273/test.xml](test/test_273/test.xml)
- [test/test_455/model.bin](test/test_455/model.bin)
- [test/test_455/test.xml](test/test_455/test.xml)

</details>



This document explains the SQL parser architecture of Manticore Search. It covers the lexical analysis, grammar definitions (Bison/Flex), and the internal structures used to represent parsed statements.

## Overview of SQL Parsing Architecture

Manticore Search uses a multi-parser architecture based on Flex (lexical analyzer) and Bison (parser generator). While most DML and administrative commands are handled by the main **SphinxQL** grammar, schema-altering operations use a dedicated **DDL** grammar, and administrative/compatibility commands use an **Extra** grammar.

The parsing process transforms raw SQL text into a vector of `SqlStmt_t` structures, which are then passed to the query execution pipeline.

Title: SQL Parsing Data Flow
```mermaid
graph TD
    "SQL String" --> "SqlParser_c::Parse()"
    "SqlParser_c::Parse()" --> "Lexer (sphinxql.l / ddl.l / sphinxql_extra.l)"
    "Lexer (sphinxql.l / ddl.l / sphinxql_extra.l)" -->|"Token Stream"| "Parser (sphinxql.y / ddl.y / sphinxql_extra.y)"
    "Parser (sphinxql.y / ddl.y / sphinxql_extra.y)" -->|"PushQuery()"| "SqlStmt_t"
    "SqlStmt_t" -->|"m_eStmt"| "Execution Engine"

    subgraph "Parser Entities"
        "SqlParserTraits_c"
        "SqlParser_c"
        "DdlParser_c"
        "SqlExtraParser_c"
        "SqlNode_t"
    end
```

**Key Components:**
- **`SqlParserTraits_c`**: Base class providing common utilities for string unescaping, error reporting, and node management [[src/searchdsql.cpp:177-181]]().
- **`SqlNode_t`**: A lightweight structure representing a terminal or non-terminal node in the grammar, storing buffer offsets (`m_iStart`, `m_iEnd`) and numeric/float values [[src/searchdsql.h:39-60]]().
- **`SqlStmt_t`**: The primary output of the parser. It contains the statement type (`m_eStmt`), target index, and specific parameters for SELECT, INSERT, or ALTER operations [[src/searchdsql.cpp:142-145]]().

Sources: [src/searchdsql.h:39-188](), [src/searchdsql.cpp:177-210](), [src/sphinxql.y:13-16]()

---

## Lexical Analysis (Flex)

Manticore employs several lexers for different SQL dialects and sub-expressions.

### SphinxQL Lexer (`sphinxql.l`)
The primary lexer for SphinxQL. It is reentrant and case-insensitive [[src/sphinxql.l:54-57]]().
- **Token Bounds**: Uses the `YYSTOREBOUNDS` macro to map tokens back to their exact byte offsets in the input buffer, which is critical for accurate error reporting [[src/sphinxql.l:22-27]]().
- **Identifiers**: Handles standard identifiers, backticked identifiers (`` `id` ``), and user/system variables (`@var`, `@@var`) [[src/sphinxql.l:42-46]]().
- **Subkeys**: Specifically handles backticked subkeys for complex pathing in JSON or nested structures [[src/sphinxql.l:73-86]]().

### DDL Lexer (`ddl.l`)
A specialized lexer for Data Definition Language, using the `yy3` prefix to avoid namespace collisions with the main lexer [[src/ddl.l:34-40]](). It includes tokens specific to schema definitions like `COLUMNAR`, `HNSW_EF_CONSTRUCTION`, and `KNN_DIMS` [[src/ddl.l:64-90]]().

### Debug Lexer (`sphinxql_debug.l`)
Handles internal debug commands (e.g., `debug crash`, `debug malstats`). It uses the `yy4` prefix [[src/sphinxql_debug.cpp:213-225]]().

### Extra Lexer (`sphinxql_extra.l`)
Handles compatibility commands (e.g., `LOCK TABLES`, `SHOW TRIGGERS`) and uses the `yy6` prefix [[src/sphinxql_extra.l:42-48]]().

Sources: [src/sphinxql.l:22-60](), [src/ddl.l:34-130](), [src/sphinxql_extra.l:80-101](), [src/sphinxql_debug.cpp:213-225]()

---

## Grammar Definitions (Bison)

### SphinxQL Grammar (`sphinxql.y`)
This grammar covers the bulk of the SphinxQL dialect, including `SELECT`, `INSERT`, `UPDATE`, `DELETE`, and various `SHOW` commands.

- **Multi-Statement Support**: The `request` rule allows for semicolon-separated lists of statements, which are pushed into the parser's statement vector via `pParser->PushQuery()` [[src/sphinxql.y:232-237]]().
- **Special Tokens**: Handles pseudo-tokens like `TOK_ALL` or `TOK_ANY` for MVA filtering [[src/sphinxql.y:212-219]]().
- **Hints**: Implements index-level hints like `TOK_HINT_COLUMNAR` and `TOK_HINT_DOCID` [[src/sphinxql.y:89-96]]().

### DDL Grammar (`ddl.y`)
Handles `CREATE TABLE`, `ALTER TABLE`, and cluster management [[src/ddl.y:102-114]]().
- **Schema Mapping**: Maps SQL types (e.g., `BIGINT`, `FLOAT_VECTOR`, `MVA`) to internal Manticore attribute types (`SPH_ATTR_BIGINT`, `SPH_ATTR_FLOAT_VECTOR`) [[src/ddl.y:136-150]]().
- **KNN Configuration**: Supports advanced vector search configuration within `ALTER` and `CREATE` statements, such as `HNSW_M` and `QUANTIZATION` [[src/searchdddl.cpp:30-55]]().

Title: Grammar to Code Entity Mapping
```mermaid
graph LR
    subgraph "sphinxql.y (DML)"
        STMT_SELECT["STMT_SELECT"]
        STMT_INSERT["STMT_INSERT"]
        STMT_UPDATE["STMT_UPDATE"]
    end

    subgraph "ddl.y (DDL)"
        STMT_CREATE_TABLE["STMT_CREATE_TABLE"]
        STMT_ALTER_ADD["STMT_ALTER_ADD"]
        STMT_CLUSTER_CREATE["STMT_CLUSTER_CREATE"]
    end

    subgraph "SqlStmt_e (searchdsql.h)"
        E_SELECT["STMT_SELECT = 2"]
        E_INSERT["STMT_INSERT = 3"]
        E_CREATE["STMT_CREATE_TABLE = 16"]
        E_ALTER["STMT_ALTER_ADD = 37"]
    end

    STMT_SELECT --> E_SELECT
    STMT_INSERT --> E_INSERT
    STMT_CREATE_TABLE --> E_CREATE
    STMT_ALTER_ADD --> E_ALTER
```

Sources: [src/sphinxql.y:232-267](), [src/ddl.y:102-150](), [src/searchdsql.h:88-188](), [src/searchdddl.cpp:30-55]()

---

## Key Data Structures

### `SqlStmt_t`
The result of a successful parse. It acts as a container for all metadata required to execute the query [[src/searchdsql.cpp:142-147]]().

| Field | Description |
|-------|-------------|
| `m_eStmt` | Enum value identifying the statement type (e.g., `STMT_SELECT`) [[src/searchdsql.h:88-188]](). |
| `m_sIndex` | The name of the target index/table [[src/searchdsql.cpp:262-265]](). |
| `m_dInsertSchema` | Vector of attribute names for `INSERT` or `REPLACE` [[src/searchdsql.cpp:150-161]](). |
| `m_dInsertValues` | Flattened vector of values for `INSERT` rows [[src/searchdsql.cpp:164-173]](). |
| `m_tQuery` | The internal `CSphQuery` structure for `SELECT` operations [[src/searchdsql.h:144]](). |

### `SqlNode_t`
Used by the Bison stack to pass data between rules. It is designed to be trivially copyable for performance [[src/searchdddl.cpp:109-111]](). It stores:
- **Offsets**: `m_iStart` and `m_iEnd` into the raw query buffer [[src/searchdsql.h:41-42]]().
- **Values**: Specialized setters/getters for `int64_t`, `uint64_t`, and `float` to handle constants without string conversions during parsing [[src/searchdsql.cpp:33-57]]().

Sources: [src/searchdsql.h:39-60](), [src/searchdsql.h:88-188](), [src/searchdsql.cpp:142-173]()

---

## Buddy Plugin and Extra Parsing

Manticore Search uses a "Buddy" system to handle SQL commands that are not part of the core engine's native execution (e.g., complex administrative tasks or MySQL-compatibility extensions).

1. **Syntax Capture**: The `sphinxql_extra.y` grammar captures "extra" SQL commands like `SHOW TRIGGERS`, `LOCK TABLES`, or `FLUSH LOGS` [[src/sphinxql_extra.y:63-74]]().
2. **Parser Routing**: If the main `SqlParser_c` fails with a syntax error at the very beginning of the string, the system may attempt to re-parse using the `SqlExtraParser_c` [[src/searchdsql.cpp:229-231]]().
3. **Compatibility Stubs**: Many "extra" commands are parsed and then marked as `STMT_DUMMY` or given a default OK response to satisfy client drivers (e.g., `SAVEPOINT`, `USE database`) [[src/sphinxql_extra.y:224-238]]().

Sources: [src/sphinxql_extra.y:63-74](), [src/searchdsql.cpp:225-232](), [src/sphinxql_extra.l:80-101]()

---

## Implementation Details

### Multi-Statement Parsing
The parser supports batching queries. The `PushQuery()` function in `SqlParserTraits_c` is called at the end of every valid statement (usually at a semicolon or EOF) to finalize the current `SqlStmt_t` and prepare for the next one [[src/searchdsql.cpp:184-191]]().

### Error Handling
Errors are reported via the `ProcessParsingError` function. It captures the "near '...'" context by looking at `m_pLastTokenStart` from the lexer [[src/searchdsql.cpp:225-234]](). It also cleans up Bison's internal `TOK_` prefixes to provide user-friendly error messages [[src/searchdsql.cpp:237-248]]().

### String Unescaping
The `SqlUnescape` utility (used via `ToStringUnescape`) handles the removal of quotes and processing of escape sequences (e.g., `\'`, `\n`) within SQL string literals [[src/searchdsql.cpp:218-221]]().

Sources: [src/searchdsql.cpp:184-248](), [src/sphinxql.y:232-243]()

---

# Page: Query Execution Pipeline

# Query Execution Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/daemon/api_search.cpp](src/daemon/api_search.cpp)
- [src/daemon/search_handler.cpp](src/daemon/search_handler.cpp)
- [src/daemon/search_handler.h](src/daemon/search_handler.h)
- [src/daemon/system_tables.cpp](src/daemon/system_tables.cpp)
- [src/gtests/gtests_rtstuff.cpp](src/gtests/gtests_rtstuff.cpp)
- [src/indexer.cpp](src/indexer.cpp)
- [src/queryfilter.cpp](src/queryfilter.cpp)
- [src/searchd.cpp](src/searchd.cpp)
- [src/searchnode.cpp](src/searchnode.cpp)
- [src/searchnode.h](src/searchnode.h)
- [src/sphinx.cpp](src/sphinx.cpp)
- [src/sphinx.h](src/sphinx.h)
- [src/sphinxexpr.cpp](src/sphinxexpr.cpp)
- [src/sphinxexpr.h](src/sphinxexpr.h)
- [src/sphinxexpr.y](src/sphinxexpr.y)
- [src/sphinxfilter.cpp](src/sphinxfilter.cpp)
- [src/sphinxfilter.h](src/sphinxfilter.h)
- [src/sphinxint.h](src/sphinxint.h)
- [src/sphinxpq.cpp](src/sphinxpq.cpp)
- [src/sphinxpq.h](src/sphinxpq.h)
- [src/sphinxrt.cpp](src/sphinxrt.cpp)
- [src/sphinxrt.h](src/sphinxrt.h)
- [src/sphinxsearch.cpp](src/sphinxsearch.cpp)
- [src/sphinxsearch.h](src/sphinxsearch.h)
- [src/sphinxsort.cpp](src/sphinxsort.cpp)
- [src/sphinxstd.h](src/sphinxstd.h)
- [src/sphinxutils.cpp](src/sphinxutils.cpp)
- [src/sphinxutils.h](src/sphinxutils.h)
- [src/testrt.cpp](src/testrt.cpp)
- [src/tests.cpp](src/tests.cpp)
- [src/tokenizer/token_filter.h](src/tokenizer/token_filter.h)
- [src/tokenizer/tokenizer.cpp](src/tokenizer/tokenizer.cpp)
- [src/tokenizer/tokenizer.h](src/tokenizer/tokenizer.h)
- [src/tokenizer/tokenizer_bigram.cpp](src/tokenizer/tokenizer_bigram.cpp)
- [src/tokenizer/tokenizer_multiform.cpp](src/tokenizer/tokenizer_multiform.cpp)
- [src/tokenizer/tokenizer_plugin.cpp](src/tokenizer/tokenizer_plugin.cpp)
- [src/tokenizer/tokenizer_utf8.cpp](src/tokenizer/tokenizer_utf8.cpp)
- [src/tokenizer/tokenizerbase.cpp](src/tokenizer/tokenizerbase.cpp)
- [src/tokenizer/tokenizerbase2_impl.h](src/tokenizer/tokenizerbase2_impl.h)
- [src/tokenizer/tokenizerbase_impl.h](src/tokenizer/tokenizerbase_impl.h)
- [src/udfexample.c](src/udfexample.c)
- [test/test_219/model.bin](test/test_219/model.bin)
- [test/test_219/test.xml](test/test_219/test.xml)
- [test/test_234/model.bin](test/test_234/model.bin)
- [test/test_234/test.xml](test/test_234/test.xml)

</details>



## Purpose and Scope

This document describes the complete query execution pipeline in Manticore Search, from tokenization through result delivery. It covers the core stages that transform a parsed query into ranked search results: tokenization, dictionary lookup, hit collection, ranking, filtering, expression evaluation, sorting, and optional grouping.

For information about query parsing (SphinxQL/HTTP → `CSphQuery`), see [SQL Parsing (3.1)](). For details on ranking algorithms (BM25, proximity), see [Ranking and Sorting (3.3)](). For snippet generation and highlighting, see [Snippet Generation and Highlighting (3.4)]().

## Query Execution Overview

The query execution pipeline transforms a `CSphQuery` object into an `AggrResult_t` containing ranked matches. The process involves multiple stages coordinated by a `CSphQueryContext` object.

**High-Level Query Execution Flow**

```mermaid
graph TB
    CSphQuery["CSphQuery<br/>(Parsed Query)"]
    
    CSphQuery --> Setup["Query Context Setup<br/>CSphQueryContext"]
    
    Setup --> Tokenize["Stage 1: Tokenization<br/>ISphTokenizer"]
    Tokenize --> DictLookup["Stage 2: Dictionary Lookup<br/>CSphDict, DictEntry_t"]
    DictLookup --> HitCollection["Stage 3: Hit Collection<br/>ISphQword, ExtNode_i"]
    HitCollection --> Ranking["Stage 4: Ranking<br/>ExtRanker_c, BM25"]
    Ranking --> Filtering["Stage 5: Filtering<br/>ISphFilter"]
    Filtering --> Expression["Stage 6: Expression Evaluation<br/>ISphExpr"]
    Expression --> Sorting["Stage 7: Sorting<br/>ISphMatchSorter"]
    Sorting --> Grouping["Stage 8: Grouping (Optional)<br/>Grouper_c"]
    
    Grouping --> AggrResult["AggrResult_t<br/>(Final Results)"]
```

Sources: [src/sphinx.cpp:169-191](), [src/sphinxsearch.cpp:13-23](), [src/sphinxsort.cpp:13-24]()

## Query Context Setup

Before query execution begins, a `CSphQueryContext` is initialized to hold execution state shared across all pipeline stages.

**Context Initialization Components**

| Component | Type | Purpose |
|-----------|------|---------|
| Query Object | `CSphQuery` | Parsed query parameters (filters, sorting, limits) |
| Schema | `ISphSchema*` | Index schema for attribute access |
| Tokenizer | `TokenizerRefPtr_c` | Cloned tokenizer for this query |
| Dictionary | `DictRefPtr_c` | Dictionary for word lookup |
| Ranker | `ExtRanker_c*` | Ranking function implementation |
| Sorter | `ISphMatchSorter*` | Result sorting/limiting |
| Filter Tree | `CSphVector<ISphFilter*>` | Attribute filters |
| Docstore | `DocstoreReader_i*` | Document storage reader (if needed) |

**Context Setup Process**

```mermaid
graph TD
    Start["Query Entry Point<br/>(search_handler.cpp)"]
    
    Start --> CreateCtx["Create CSphQueryContext"]
    CreateCtx --> SetSchema["ctx.m_pIndexData = pIndex"]
    SetSchema --> CloneTokenizer["ctx.m_pTokenizer = pIndex->GetTokenizer()->Clone()"]
    CloneTokenizer --> CloneDict["ctx.m_pDict = pIndex->GetDict()->Clone()"]
    
    CloneDict --> SetupFilters["Setup Filter Tree<br/>CreateFilterContext()"]
    SetupFilters --> SetupExprs["Setup Expressions<br/>Parse and bind ISphExpr"]
    SetupExprs --> CreateRanker["Create Ranker<br/>sphCreateRanker()"]
    CreateRanker --> CreateSorter["Create Sorter<br/>sphCreateQueue()"]
    
    CreateSorter --> Ready["Context Ready<br/>Execute Query"]
```

The context object is initialized in the search handler and passed through the execution tree. The `CSphQueryContext` class is defined in `src/querycontext.h`.

Sources: [src/sphinx.cpp:58-62](), [src/daemon/search_handler.cpp:1-100](), [src/sphinxsearch.cpp:179-182](), [src/sphinx.cpp:59-59]()

## Stage 1: Tokenization

Tokenization breaks the query string into individual tokens (words) that can be looked up in the dictionary. The `ISphTokenizer` interface provides this functionality.

**Tokenizer Flow**

```mermaid
graph LR
    QueryStr["Query String<br/>'hello world'"]
    
    QueryStr --> SetBuffer["ISphTokenizer::SetBuffer()"]
    SetBuffer --> Loop{"More tokens?"}
    
    Loop -->|Yes| GetToken["GetToken()"]
    GetToken --> Token["Token: 'hello'<br/>Token: 'world'"]
    Token --> Loop
    
    Loop -->|No| Done["Token List Complete"]
```

**Key Tokenizer Methods**

- `SetBuffer(const BYTE* sBuffer, int iLen)` - Initialize tokenizer with query text.
- `GetToken()` - Returns next token as null-terminated string.
- `GetTokenEnd()` - Returns pointer past the last processed byte.

The tokenizer respects index settings like `charset_table`, `blend_chars`, and special processing for Chinese/Japanese (ICU, Jieba).

Sources: [src/indexer.cpp:25-26](), [src/sphinxrt.cpp:65-67](), [src/indexer.cpp:21-22]()

## Stage 2: Dictionary Lookup

Each token from tokenization is looked up in the dictionary to obtain a `DictEntry_t` containing the word's statistics and location in the index.

**Dictionary Lookup Process**

```mermaid
graph TB
    Token["Token from Tokenizer<br/>'running'"]
    
    Token --> Stem["Morphological Processing<br/>ISphStemmer"]
    Stem --> WordID["Calculate Word ID<br/>CSphDict::GetWordID()"]
    
    WordID --> Lookup["Dictionary Lookup<br/>GetWordlistEntry()"]
    
    Lookup --> Found{Found?}
    Found -->|Yes| Entry["DictEntry_t<br/>m_iDoclistOffset<br/>m_iDocs, m_iHits"]
    Found -->|No| Skip["Skip word<br/>(not in index)"]
    
    Entry --> Return["Return DictEntry_t"]
```

**DictEntry_t Structure**

```cpp
struct DictEntry_t {
    int64_t  m_iDoclistOffset;    // Position in .spd file
    int      m_iDocs;              // Number of documents with this word
    int      m_iHits;              // Total hit count
    int64_t  m_iSkiplistOffset;   // Position in skiplist (.spe file)
}
```

Sources: [src/sphinxsearch.cpp:21-23](), [src/sphinxsearch.cpp:32-49](), [src/indexer.cpp:206-235](), [src/sphinxsearch.cpp:33-33]()

## Stage 3: Hit Collection

Hit collection retrieves all document occurrences (hits) for query words. The `ISphQword` interface represents a query word with its associated doclist and hitlist.

**ISphQword Interface**

```mermaid
graph TB
    ISphQword["ISphQword Interface"]
    
    ISphQword --> Setup["Setup(DiskIndexQwordSetup_c)<br/>Initialize readers"]
    Setup --> GetNextDoc["GetNextDoc() → ExtDoc_t<br/>Returns next matching document"]
    GetNextDoc --> SeekHitlist["SeekHitlist(offset)<br/>Position hitlist reader"]
    SeekHitlist --> GetNextHit["GetNextHit() → Hitpos_t<br/>Returns next hit position"]
    
    GetNextDoc --> AdvanceTo["AdvanceTo(RowID_t)<br/>Skip to specific document"]
    AdvanceTo --> HintRowID["HintRowID(RowID_t)<br/>Use skiplist for fast seek"]
```

**Key ISphQword Implementations**

- `DiskIndexQword_c<INLINE_HITS, DISABLE_HITLIST_SEEK>` - Disk index word reader [src/sphinx.cpp:228-254]().
- `DiskIndexQwordSetup_c` - Factory for spawning qwords [src/sphinx.cpp:196-224]().

The `Hitpos_t` type encodes field number, position within field, and end-of-field markers in a single 32-bit value using the `Hitman_c` template [src/sphinx.h:113-181]().

Sources: [src/sphinxsearch.cpp:57-71](), [src/sphinx.cpp:196-254](), [src/sphinx.h:113-181]()

## Stage 4: Ranking

Ranking computes relevance scores for matched documents. The `ExtRanker_c` base class coordinates the ranking process through a tree of `ExtNode_i` query execution nodes.

**Ranker Architecture**

```mermaid
graph TB
    ExtRanker["ExtRanker_c<br/>(Base Ranker)"]
    
    ExtRanker --> GetMatchesExt["GetMatchesExt()<br/>Main ranking loop"]
    
    GetMatchesExt --> FetchDocs["m_pRoot->GetDocsChunk()<br/>Fetch document batch"]
    FetchDocs --> ProcessDocs["Process each ExtDoc_t"]
    
    ProcessDocs --> CalcRank["CalculateRank()<br/>Virtual method"]
    CalcRank --> Filter["ApplyFilters()<br/>Check attribute filters"]
    Filter --> Store["Store in ISphMatchSorter"]
```

**Key Ranking Classes**

| Ranker | Algorithm | Implementation |
|--------|-----------|----------------|
| `Ranker_BM25_c` | BM25 with term frequency and document length normalization | [src/sphinxsearch.cpp:54-55]() |
| `Ranker_Proximity_c` | Proximity-based scoring (LCS, hit distance) | [src/sphinxsearch.cpp:139-142]() |
| `ExtRanker_c` | Abstract base for ranking and zone checking | [src/sphinxsearch.cpp:139-164]() |

The ranker uses `BM25_SCALE` (1000) for scaling scores [src/sphinxsearch.cpp:54]().

Sources: [src/sphinxsearch.cpp:139-164](), [src/sphinx.cpp:169-191](), [src/sphinxsearch.cpp:53-54]()

## Stage 5: Filtering

Filtering eliminates documents that don't match attribute conditions. The `ISphFilter` interface provides various filter implementations.

**Filter Types and Implementations**

| Filter Class | Condition | Purpose |
|--------------|-----------|---------|
| `CSphFilterSettings` | Attribute metadata | Holds filter configuration [src/sphinxfilter.h:20-50]() |
| `ISphFilter` | `Eval(match)` | Interface for attribute filtering [src/sphinxint.h:17-18]() |

The system supports `g_iMaxFilters` (default 256) per query [src/searchd.cpp:143]().

Sources: [src/searchd.cpp:143-143](), [src/sphinxint.h:17-19]()

## Stage 6: Expression Evaluation

Expression evaluation computes dynamic attributes using the `ISphExpr` interface. Expressions can reference index attributes, perform calculations, and invoke functions.

**Expression Evaluation Architecture**

```mermaid
graph TB
    ISphExpr["ISphExpr<br/>(Expression Interface)"]
    
    ISphExpr --> Eval["Eval(CSphMatch) → float"]
    ISphExpr --> IntEval["IntEval(CSphMatch) → int64_t"]
    ISphExpr --> StringEval["StringEval(CSphMatch) → string"]
    
    ISphExpr --> Expr_GetInt["Expr_GetInt_c<br/>Read attribute value"]
    ISphExpr --> Expr_Binary["Expr_BinaryOp_c<br/>Binary operators (+,-,*,/)"]
    ISphExpr --> Expr_Func["Expr_Func_c<br/>Function calls"]
```

**Common Expression Types**

| Expression Class | Purpose | Implementation |
|------------------|---------|----------------|
| `Expr_GetInt_c` | Read integer attribute | [src/sphinxexpr.cpp:268-275]() |
| `ISphStringExpr` | Base for string-returning expressions | [src/sphinxexpr.cpp:188-211]() |
| `Expr_WithLocator_c` | Expressions linked to schema locators | [src/sphinxexpr.cpp:172-178]() |

Sources: [src/sphinxexpr.cpp:141-148](), [src/sphinxexpr.cpp:188-211](), [src/sphinxexpr.cpp:268-275]()

## Stage 7: Sorting

Sorting orders matched documents according to the query's sort specification. The `ISphMatchSorter` interface manages result ordering and limiting.

**Match Sorter Hierarchy**

```mermaid
graph TB
    ISphMatchSorter["ISphMatchSorter<br/>(Abstract Interface)"]
    
    ISphMatchSorter --> Push["Push(CSphMatch)<br/>Add match"]
    ISphMatchSorter --> Finalize["Finalize()<br/>Prepare final results"]
    ISphMatchSorter --> Flatten["Flatten(CSphMatch*)<br/>Extract sorted matches"]
    
    ISphMatchSorter --> CSphMatchQueue["CSphMatchQueue<br/>Heap-based sorter"]
```

**Sorting Strategies**

| Strategy | Implementation | Purpose |
|----------|----------------|---------|
| Binary Heap | `CSphMatchQueue` | Maintains top-K matches using `InvCompareIndex_fn` [src/sphinxsort.cpp:86-112]() |
| Grouping | `ISphMatchSorter::IsGroupby` | Aggregation support [src/sphinxsort.cpp:102]() |

Sources: [src/sphinxsort.cpp:63-78](), [src/sphinxsort.cpp:86-112](), [src/sphinxsort.cpp:140-177]()

## Stage 8: Grouping (Optional)

When `GROUP BY` is specified, matches are aggregated by group key and aggregate functions (COUNT, SUM, AVG, etc.) are computed.

**Grouping Components**

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `SetAccurateAggregationDefault` | Toggles precise aggregation | [src/sphinxsort.cpp:36-39]() |
| `SetDistinctThreshDefault` | Threshold for distinct counting | [src/sphinxsort.cpp:48-51]() |

Sources: [src/sphinxsort.cpp:33-57]()

## Performance Considerations

### Iterator Cost Model

Query execution cost is estimated using the predictor cost model [src/sphinxint.h:60-63]():

```cpp
extern int g_iPredictorCostSkip;
extern int g_iPredictorCostDoc;
extern int g_iPredictorCostHit;
extern int g_iPredictorCostMatch;
```

### Resource Limits

Manticore enforces limits to prevent resource exhaustion during query execution:

- `g_iMaxPacketSize`: Maximum size for query/response packets (default 128MB) [src/searchd.cpp:142]().
- `g_iMaxFilters`: Maximum filters per query (default 256) [src/searchd.cpp:143]().
- `g_iMaxFilterValues`: Maximum values in an `IN` filter (default 4096) [src/searchd.cpp:144]().

Sources: [src/searchd.cpp:142-146](), [src/sphinxint.h:60-63]()

---

# Page: Ranking and Sorting

# Ranking and Sorting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/columnarsort.cpp](src/columnarsort.cpp)
- [src/frontendschema.cpp](src/frontendschema.cpp)
- [src/frontendschema.h](src/frontendschema.h)
- [src/grouper.cpp](src/grouper.cpp)
- [src/grouper.h](src/grouper.h)
- [src/gtests/gtests_rtstuff.cpp](src/gtests/gtests_rtstuff.cpp)
- [src/hybridexecutor.cpp](src/hybridexecutor.cpp)
- [src/hybridexecutor.h](src/hybridexecutor.h)
- [src/indexer.cpp](src/indexer.cpp)
- [src/joinsorter.cpp](src/joinsorter.cpp)
- [src/joinsorter.h](src/joinsorter.h)
- [src/queuecreator.cpp](src/queuecreator.cpp)
- [src/searchd.cpp](src/searchd.cpp)
- [src/sorterscroll.cpp](src/sorterscroll.cpp)
- [src/sorterscroll.h](src/sorterscroll.h)
- [src/sphinx.cpp](src/sphinx.cpp)
- [src/sphinx.h](src/sphinx.h)
- [src/sphinxexpr.cpp](src/sphinxexpr.cpp)
- [src/sphinxexpr.h](src/sphinxexpr.h)
- [src/sphinxexpr.y](src/sphinxexpr.y)
- [src/sphinxfilter.cpp](src/sphinxfilter.cpp)
- [src/sphinxfilter.h](src/sphinxfilter.h)
- [src/sphinxint.h](src/sphinxint.h)
- [src/sphinxpq.cpp](src/sphinxpq.cpp)
- [src/sphinxpq.h](src/sphinxpq.h)
- [src/sphinxrt.cpp](src/sphinxrt.cpp)
- [src/sphinxrt.h](src/sphinxrt.h)
- [src/sphinxsearch.cpp](src/sphinxsearch.cpp)
- [src/sphinxsearch.h](src/sphinxsearch.h)
- [src/sphinxsort.cpp](src/sphinxsort.cpp)
- [src/sphinxstd.h](src/sphinxstd.h)
- [src/sphinxutils.cpp](src/sphinxutils.cpp)
- [src/sphinxutils.h](src/sphinxutils.h)
- [src/std/base64.cpp](src/std/base64.cpp)
- [src/std/base64.h](src/std/base64.h)
- [src/testrt.cpp](src/testrt.cpp)
- [src/tests.cpp](src/tests.cpp)
- [test/test_226/model.bin](test/test_226/model.bin)
- [test/test_226/test.xml](test/test_226/test.xml)
- [test/test_278/model.bin](test/test_278/model.bin)
- [test/test_278/test.xml](test/test_278/test.xml)
- [test/test_279/model.bin](test/test_279/model.bin)
- [test/test_279/test.xml](test/test_279/test.xml)
- [test/test_307/model.bin](test/test_307/model.bin)
- [test/test_307/test.xml](test/test_307/test.xml)
- [test/test_308/model.bin](test/test_308/model.bin)
- [test/test_308/test.xml](test/test_308/test.xml)
- [test/test_395/model.bin](test/test_395/model.bin)
- [test/test_490/model.bin](test/test_490/model.bin)
- [test/test_491/model.bin](test/test_491/model.bin)
- [test/test_491/test.xml](test/test_491/test.xml)
- [test/test_501/model.bin](test/test_501/model.bin)
- [test/test_501/test.xml](test/test_501/test.xml)

</details>



This page describes the ranking and sorting subsystems that compute relevance scores for search results and order them according to the query requirements. Ranking occurs during query execution to assign weights to matches based on how well they satisfy the search criteria. Sorting arranges the final result set according to specified sort criteria (relevance, attributes, or expressions).

For information about the complete query execution pipeline that calls ranking and sorting, see [Query Execution Pipeline](3.2). For details on how expressions are evaluated during sorting, see the expression evaluation documentation.

---

## Overview

The ranking and sorting process occurs as distinct phases in the query pipeline:

1.  **Hit Collection** - Query terms are located in the index and hits are collected via `ISphQword` implementations [src/sphinxsearch.cpp:56-91]().
2.  **Ranking** - Relevance scores are computed for each document match based on term statistics and positions using `ExtRanker_c` [src/sphinxsearch.cpp:139-194]().
3.  **Filtering** - Matches are filtered by attribute conditions using `ISphFilter`.
4.  **Expression Evaluation** - Computed attributes are calculated via `ISphExpr` [src/sphinxexpr.cpp:141-147]().
5.  **Sorting & Limiting** - Matches are pushed into an `ISphMatchSorter` (typically a priority queue) to retain the top N [src/sphinxsort.cpp:63-100]().

Title: Query Processing Pipeline with Ranking and Sorting Phases
```mermaid
graph TD
    HitCollection["Hit Collection<br/>ISphQword"]
    Ranking["Ranking<br/>ExtRanker_c"]
    Filtering["Filtering<br/>ISphFilter"]
    Expression["Expression Eval<br/>ISphExpr"]
    Sorting["Sorting & Limiting<br/>ISphMatchSorter"]
    Results["Final Results<br/>CSphQueryResult"]
    
    HitCollection --> Ranking
    Ranking --> Filtering
    Filtering --> Expression
    Expression --> Sorting
    Sorting --> Results
    
    Ranking -.-> RankModes["Ranking Modes:<br/>BM25, proximity,<br/>wordcount, expr, etc."]
    Sorting -.-> SortModes["Sort Modes:<br/>RELEVANCE, ATTR_DESC,<br/>EXTENDED, etc."]
```
Sources: [src/sphinxsearch.cpp:1-199](), [src/sphinxsort.cpp:59-321]()

---

## Ranking Architecture

### Ranker Interface and Implementation

The `ExtRanker_c` class is the primary ranker implementation that processes hit streams and computes relevance scores. It implements the `ISphRanker` and `ISphZoneCheck` interfaces [src/sphinxsearch.cpp:139-142]().

Title: Ranker Class Hierarchy
```mermaid
classDiagram
    class ISphRanker {
        <<interface>>
        +GetMatchesBuffer() CSphMatch*
        +Reset(ISphQwordSetup)
        +FinalizeCache(ISphSchema)
    }
    
    class ExtRanker_c {
        #m_pRoot ExtNode_i*
        +m_dMatches[MAX_BLOCK_DOCS] CSphMatch
        #m_pIndex CSphIndex*
        #m_pCtx CSphQueryContext*
        +GetMatchesBuffer() CSphMatch*
        +SetQwordsIDF(ExtQwordsHash_t)
        +InitState(CSphQueryContext, CSphString)
        #CalcRankCost(int64_t) float
    }
    
    class ISphZoneCheck {
        <<interface>>
        +IsInZone(int, ExtHit_t, int) SphZoneHit_e
    }
    
    class RankerSettings_t {
        +m_bRowidLimits bool
        +m_bSkipQCache bool
        +m_bCollectHits bool
        +m_tBoundaries RowIdBoundaries_t
    }
    
    ISphRanker <|-- ExtRanker_c
    ISphZoneCheck <|-- ExtRanker_c
    ExtRanker_c --> RankerSettings_t
```
The ranker processes matches in blocks of `MAX_BLOCK_DOCS` (128 documents) for efficiency [src/sphinxsearch.cpp:164](). Each match contains hits from the query terms, and the ranker computes a relevance weight based on the selected ranking algorithm.

Sources: [src/sphinxsearch.cpp:139-194](), [src/sphinxint.h:93-134]()

### Ranking Modes

Manticore supports multiple built-in ranking modes, mapped in `g_dRankerNames` [src/sphinx.cpp:194-207]():

| Ranking Mode | Name | Description |
| :--- | :--- | :--- |
| `SPH_RANK_PROXIMITY_BM25` | "proximity_bm25" | Default ranker combining BM25 with phrase proximity |
| `SPH_RANK_BM25` | "bm25" | Pure BM25 (Best Matching 25) algorithm |
| `SPH_RANK_NONE` | "none" | No ranking, returns matches in natural order |
| `SPH_RANK_WORDCOUNT` | "wordcount" | Simple word count ranking |
| `SPH_RANK_PROXIMITY` | "proximity" | Phrase proximity ranking |
| `SPH_RANK_MATCHANY` | "matchany" | Simplified ranking for match-any queries |
| `SPH_RANK_FIELDMASK` | "fieldmask" | Returns field mask as rank |
| `SPH_RANK_SPH04` | "sph04" | Legacy Sphinx 0.9.x ranking |
| `SPH_RANK_EXPR` | "expr" | Custom expression-based ranking |
| `SPH_RANK_EXPORT` | "export" | Export ranking factors for analysis |

Sources: [src/sphinx.cpp:194-216]()

### BM25 Ranking Algorithm

BM25 is the default relevance formula. In Manticore, it is scaled by `SPH_BM25_SCALE` (1000) to allow integer-based processing while maintaining precision [src/sphinxsearch.cpp:53]().

*   **IDF**: Inverse Document Frequency.
*   **TF**: Term Frequency in the specific document.
*   **DL**: Document Length.
*   **AVGDL**: Average Document Length across the index.

The scaling constant is defined in [src/sphinxsearch.cpp:53]().

Sources: [src/sphinxsearch.cpp:53-55](), [src/sphinx.cpp:85-92]()

---

## Sorting Architecture

### Match Sorter Interface

The `ISphMatchSorter` interface defines the contract for all sorting implementations. The most common implementation is `CSphMatchQueue`, which uses a binary heap [src/sphinxsort.cpp:87-90]().

Title: Match Sorter Class Hierarchy
```mermaid
classDiagram
    class ISphMatchSorter {
        <<interface>>
        +Push(CSphMatch) bool
        +PushGrouped(CSphMatch, bool) bool
        +Finalize(MatchProcessor_i, bool, bool)
        +Flatten(CSphMatch) int
        +IsGroupby() bool
        +Clone() ISphMatchSorter*
    }
    
    class CSphMatchQueueTraits {
        #m_dData VecTraits_T~CSphMatch~
        #m_dIData CSphVector~int~
        #m_iSize int
        #m_iTotal int
        #m_pSchema ISphSchema*
        +GetMatches() VecTraits_T
        +Used() int
    }
    
    class CSphMatchQueue~COMP, NOTIFICATIONS~ {
        -m_fnComp InvCompareIndex_fn~COMP~
        +Push(CSphMatch) bool
        +Flatten(CSphMatch) int
        +Finalize(MatchProcessor_i, bool, bool)
    }
    
    ISphMatchSorter <|-- CSphMatchQueueTraits
    CSphMatchQueueTraits <|-- CSphMatchQueue
```
Sources: [src/sphinxsort.cpp:63-100](), [src/sphinxint.h:137-140]()

### Match Queue Implementation

`CSphMatchQueue` maintains a binary heap where the "worst" match (the one that would be evicted first) stays at the root [src/sphinxsort.cpp:222-225]().

Title: Match Queue Heap Operations
```mermaid
graph TD
    subgraph "Binary Heap (Priority Queue)"
        Root["Root: Worst Match<br/>(Index 0)"]
        L1["Better Match"]
        L2["Better Match"]
        L3["Best Match"]
        
        Root --> L1
        Root --> L2
        L1 --> L3
    end
    
    NewMatch["Push(CSphMatch)"]
    
    NewMatch --> CheckFull{"Queue Full?"}
    CheckFull -->|No| AddHeap["Add to end & Sift Up"]
    CheckFull -->|Yes| CompRoot{"Better than Root?"}
    CompRoot -->|No| Reject["Reject Match"]
    CompRoot -->|Yes| SwapRoot["Pop Root, Insert New & Sift Down"]
```
Key behaviors in `CSphMatchQueue`:
*   **PushT**: Generic logic to add an entry. If the queue is full, it compares the new entry against `Root()`. If the new entry is better, the root is popped and the new entry is inserted [src/sphinxsort.cpp:229-262]().
*   **Finalize**: Optionally sorts the internal index vector `m_dIData` using the comparator to produce the final result set in the requested order [src/sphinxsort.cpp:140-177]().
*   **Flatten**: Extracts matches in sorted order by repeatedly popping the root [src/sphinxsort.cpp:117-137]().

Sources: [src/sphinxsort.cpp:87-316]()

---

## Expression Evaluation in Ranking and Sorting

The `ISphExpr` hierarchy provides the engine for expression-based ranking (`SPH_RANK_EXPR`) and sorting (`SPH_SORT_EXPR`).

### Expression Classes
*   **ISphExpr**: Base interface for all expressions [src/sphinxexpr.cpp:141-147]().
*   **Expr_WithLocator_c**: Integrates attribute lookups via `CSphAttrLocator` [src/sphinxexpr.cpp:172-178]().
*   **Expr_GetInt_c**: A specialized expression for retrieving integer attributes directly from `CSphMatch` [src/sphinxexpr.cpp:268-278]().

### Integration with Ranking
In "expr" ranking, the ranker calls `ISphExpr::Eval()` for every document. The expression can access ranking factors like `bm25()`, `lcs()`, or `tf_idf()` which are exposed as internal functions within the expression engine [src/sphinxexpr.cpp:188-211]().

Sources: [src/sphinxexpr.cpp:1-278](), [src/sphinxsearch.cpp:127-169]()

---

## Advanced Sorting Mechanisms

### Columnar and Join Sorting
For queries involving JOINs or Columnar storage, specialized sorters are used:
*   **Join Sorter**: Handled in `joinsorter.cpp`, manages result ordering across joined tables [src/joinsorter.cpp:1-23]().
*   **Columnar Sort**: Optimized paths for sorting data stored in columnar format, often leveraging block-based processing to minimize cache misses [src/columnarsort.cpp:1-40]().

### Accurate Aggregation
Manticore provides a toggle for accurate vs. approximate aggregation during sorting, controlled by `g_bAccurateAggregation` [src/sphinxsort.cpp:33-46](). This affects how `DISTINCT` and `GROUP BY` are handled in distributed environments.

Sources: [src/sphinxsort.cpp:33-58]()

---

## Integration with Query Pipeline

### Match Processing
The `Finalize` method of a sorter takes a `MatchProcessor_i`. This processor handles the final delivery of matches, potentially in RowID order to optimize columnar attribute fetching [src/sphinxsort.cpp:149-170]().

Title: Sorting Sequence in Query Pipeline
```mermaid
sequenceDiagram
    participant QE as Query Executor
    participant SR as ISphMatchSorter
    participant MQ as CSphMatchQueue
    participant MP as MatchProcessor_i
    
    loop For each match
        QE->>SR: Push(match)
        SR->>MQ: Insert into heap
    end
    
    QE->>SR: Finalize(MP)
    SR->>MQ: Sort m_dIData
    alt RowID Order Requested
        MQ->>MQ: Sort by Tag + RowID
    end
    MQ->>MP: Process(dMatchPtrs)
    MP-->>QE: Result Set Ready
```
Sources: [src/sphinxsort.cpp:140-177](), [src/sphinxsearch.cpp:127-200]()

### Performance Considerations
*   **Memory Limits**: `rt_mem_limit` affects how many segments are kept in RAM, impacting the number of sorters that need to be merged [src/sphinxrt.cpp:52]().
*   **Predictor Costs**: The system tracks costs for skipping, document processing, and hit processing to predict query time limits [src/sphinxint.h:58-64]().

Sources: [src/sphinxrt.cpp:145-188](), [src/sphinxint.h:58-64]()

---

# Page: Snippet Generation and Highlighting

# Snippet Generation and Highlighting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/searchdexpr.cpp](src/searchdexpr.cpp)
- [src/searchdexpr.h](src/searchdexpr.h)
- [src/sphinxexcerpt.cpp](src/sphinxexcerpt.cpp)
- [src/sphinxexcerpt.h](src/sphinxexcerpt.h)

</details>



This document describes the snippet generation and text highlighting subsystem in Manticore Search, which extracts relevant passages from documents and highlights matching query terms. This functionality is exposed through the `SNIPPET()` and `HIGHLIGHT()` SQL functions and is used to generate search result excerpts with matched keywords emphasized.

For information about the broader query execution pipeline that invokes snippet generation, see [Query Execution Pipeline](3.2). For ranking mechanisms that determine passage relevance, see [Ranking and Sorting](3.3).

## Overview

The snippet generation system takes a document (or text field) and a query, then produces excerpts containing query terms with customizable highlighting markup. The system supports two primary modes:

1.  **SNIPPET()** - Generates excerpts from arbitrary text strings or files.
2.  **HIGHLIGHT()** - Highlights stored fields directly from the document store.

Both functions share the same underlying `SnippetBuilder_c` architecture but differ in their text source handling and integration with the search engine.

**Sources:** [src/sphinxexcerpt.h:1-145](), [src/searchdexpr.cpp:1-857]()

## Architecture Overview

Snippet generation bridges the gap between raw document storage and the SQL expression layer.

### System Component Interaction

Title: Snippet Generation Data Flow
```mermaid
graph TB
    subgraph "SQL Function Layer"
        SnippetFunc["SNIPPET() Function<br/>Expr_Snippet_c"]
        HighlightFunc["HIGHLIGHT() Function<br/>Expr_Highlight_c"]
    end
    
    subgraph "Core Builder"
        Builder["SnippetBuilder_c::Impl_c<br/>Main orchestrator"]
        QuerySettings["SnippetQuerySettings_t<br/>Configuration"]
        ExtQuery["XQQuery_t<br/>Parsed query tree"]
    end
    
    subgraph "Text Sources"
        TextSourceI["TextSource_i<br/>Abstract interface"]
        StringSource["TextSourceString_c<br/>Raw strings"]
        FileSource["TextSourceFile_c<br/>File-based"]
        FieldsSource["TextSourceFields_c<br/>Docstore fields"]
    end
    
    subgraph "Processing Pipeline"
        CollectHits["CollectHits()<br/>Tokenize & match"]
        MarkHits["MarkHits()<br/>CSphHitMarker"]
        ExtractPass["ExtractPassages()<br/>PassageContext_t"]
        SelectBest["SelectBestPassages()<br/>Ranking"]
        HighlightPass["HighlightPassages()<br/>Markup application"]
    end
    
    subgraph "Supporting Components"
        DocIndex["SnippetsDocIndex_c<br/>Hit storage"]
        HitMarker["CSphHitMarker<br/>Match engine"]
        Tokenizer["ISphTokenizer<br/>Text tokenization"]
        Stripper["CSphHTMLStripper<br/>HTML processing"]
    end
    
    SnippetFunc --> Builder
    HighlightFunc --> Builder
    
    Builder --> QuerySettings
    Builder --> ExtQuery
    Builder --> TextSourceI
    
    StringSource -.->|implements| TextSourceI
    FileSource -.->|implements| TextSourceI
    FieldsSource -.->|implements| TextSourceI
    
    Builder --> CollectHits
    CollectHits --> MarkHits
    MarkHits --> ExtractPass
    ExtractPass --> SelectBest
    SelectBest --> HighlightPass
    
    CollectHits --> DocIndex
    MarkHits --> HitMarker
    CollectHits --> Tokenizer
    Builder --> Stripper
```
**Sources:** [src/sphinxexcerpt.cpp:373-440](), [src/searchdexpr.cpp:219-328]()

## Core Components

### SnippetBuilder_c
The main facade class defined in `sphinxexcerpt.h` [src/sphinxexcerpt.h:110-125]() that coordinates snippet generation. Internally uses a PIMPL pattern with `SnippetBuilder_c::Impl_c` containing the actual implementation.

**Key Methods:**
*   `Setup(pIndex, tQuery)`: Configures the builder with index and query settings [src/sphinxexcerpt.cpp:385-391]().
*   `SetQuery(sQuery, bIgnoreFields, sError)`: Parses and sets the search query [src/sphinxexcerpt.cpp:394-403]().
*   `Build(pSource, tRes)`: Generates snippets from a text source [src/sphinxexcerpt.cpp:406-412]().
*   `PackResult(tRes, dRequestedFields)`: Serializes results to binary format [src/sphinxexcerpt.cpp:415-422]().
*   `MakeClone()`: Creates a deep copy for multi-threaded execution [src/sphinxexcerpt.cpp:425-430]().

**Sources:** [src/sphinxexcerpt.h:109-124](), [src/sphinxexcerpt.cpp:373-440]()

### Text Source Hierarchy

Title: Text Source Class Relationships
```mermaid
classDiagram
    class TextSource_i {
        <<interface>>
        +PrepareText(pFilter, pStripper, sError) bool
        +GetText(iField) VecTraits_T~BYTE~
        +GetNumFields() int
        +GetFieldName(iField) const char*
        +TextFromIndex() bool
    }
    
    class TextSourceString_c {
        -m_dSourceText VecTraits_T~BYTE~
        -m_dBuffer CSphVector~BYTE~
        -m_bUseOriginal bool
    }
    
    class TextSourceFile_c {
        -m_sFile CSphString
        -LoadFile(sError) bool
    }
    
    class TextSourceFields_c {
        -m_dFields CSphVector~FieldSource_t~
        -m_dModifiedFields CSphVector~CSphVector~BYTE~~
        -m_tUseOriginal CSphBitvec
    }
    
    TextSource_i <|-- TextSourceString_c
    TextSourceString_c <|-- TextSourceFile_c
    TextSource_i <|-- TextSourceFields_c
```

*   **TextSourceString_c**: Wraps raw byte arrays for `SNIPPET()` function. [src/sphinxexcerpt.cpp:870-916]()
*   **TextSourceFile_c**: Loads text from filesystem with prefix validation via `TestEscaping`. [src/sphinxexcerpt.cpp:920-989]()
*   **TextSourceFields_c**: Handles multiple stored fields for `HIGHLIGHT()`. [src/sphinxexcerpt.cpp:992-1040]()

The `PrepareText()` method applies field filters and HTML stripping, storing modified text in internal buffers.

**Sources:** [src/sphinxexcerpt.h:27-37](), [src/sphinxexcerpt.cpp:814-1068]()

### Configuration Structures

#### SnippetQuerySettings_t
Defined in `sphinxexcerpt.h` [src/sphinxexcerpt.h:52-83](), this structure extends basic limits with comprehensive highlighting options. It includes a `Setup()` method [src/sphinxexcerpt.cpp:78-82]() to handle macro transformations for `%PASSAGE_ID%` and `%SNIPPET_ID%`.

| Field | Default | Description |
| :--- | :--- | :--- |
| `m_sBeforeMatch` | `"<b>"` | HTML/text before each match |
| `m_sAfterMatch` | `"</b>"` | HTML/text after each match |
| `m_sChunkSeparator` | `" ... "` | Separator between passages |
| `m_sFieldSeparator` | `" | "` | Separator between fields |
| `m_iAround` | 5 | Words around each match |
| `m_bUseBoundaries` | false | Extract by phrase boundaries |
| `m_ePassageSPZ` | `SPH_SPZ_NONE` | Passage boundary (sentence/paragraph/zone) |

**Sources:** [src/sphinxexcerpt.h:51-82](), [src/sphinxexcerpt.cpp:78-126]()

## SNIPPET() vs HIGHLIGHT() Functions

Both functions are implemented as expression hooks in the `searchd` expression evaluator using `ExprHook_c` [src/searchdexpr.h:24-43]().

### SNIPPET() Function
Implemented by `Expr_Snippet_c` [src/searchdexpr.cpp:330](), this function generates excerpts from arbitrary text expressions. It parses options using `ParseSnippetOption` [src/searchdexpr.cpp:56-131]().
**Syntax:** `SNIPPET(data, query, [options])`

The function parses options at expression creation time and evaluates the text/query at runtime for each document.
**Sources:** [src/searchdexpr.cpp:330-453]()

### HIGHLIGHT() Function
Implemented by `Expr_Highlight_c` [src/searchdexpr.cpp:457](), this function highlights stored fields from the document store. It uses `DocstoreSession_c` to retrieve original field data.
**Syntax:** `HIGHLIGHT([options], [field_list], [query])`

Key differences from `SNIPPET()`:
*   Fetches text directly from docstore.
*   Supports multi-field highlighting with field name preservation.
*   Rearranges fetched fields to match schema order for proper field matching [src/searchdexpr.cpp:588-615]().

**Sources:** [src/searchdexpr.cpp:457-747]()

## Processing Pipeline

The snippet generation process follows a multi-stage pipeline coordinated by `SnippetBuilder_c::Impl_c::Build()` [src/sphinxexcerpt.cpp:406]().

Title: Highlighting Execution Pipeline
```mermaid
graph TB
    Start["Build(pSource, tRes)"]
    
    PrepareText["PrepareText()<br/>Apply filters & HTML stripping"]
    CreateIndex["Create SnippetsDocIndex_c<br/>Parse query tree"]
    
    CollectHits["CollectHits()<br/>Tokenize & match keywords"]
    MarkHits["MarkHits()<br/>Mark matching positions"]
    SplitSpans["SplitSpans()<br/>Break multi-word spans"]
    FoldSpans["FoldHitsIntoSpans()<br/>Merge adjacent hits"]
    
    CheckHighlightAll{"CanHighlightAll()?<br/>Entire doc fits limits"}
    
    ExtractPassages["ExtractPassages()<br/>Extract candidate passages"]
    SelectBest["SelectBestPassages()<br/>Rank & select top N"]
    HighlightPassages["HighlightPassages()<br/>Apply markup"]
    
    HighlightAll["HighlightAll()<br/>Highlight entire document"]
    
    PackResult["PackResult()<br/>Serialize to binary"]
    
    Start --> PrepareText
    PrepareText --> CreateIndex
    CreateIndex --> CollectHits
    CollectHits --> MarkHits
    MarkHits --> SplitSpans
    SplitSpans --> FoldSpans
    
    FoldSpans --> CheckHighlightAll
    
    CheckHighlightAll -->|Yes| HighlightAll
    CheckHighlightAll -->|No| ExtractPassages
    
    ExtractPassages --> SelectBest
    SelectBest --> HighlightPassages
    
    HighlightAll --> PackResult
    HighlightPassages --> PackResult
```

### Stage 1: Hit Collection
`CollectHits()` processes each field independently, performing tokenization with `ISphTokenizer` and dictionary lookup via `CSphDict`. It populates a `SnippetsDocIndex_c` with keyword positions.

**Sources:** [src/sphinxexcerpt.cpp:651-682]()

### Stage 2: Hit Marking
`MarkHits()` identifies relevant hits using the matching machinery. It constructs a matching tree and executes it using `CSphHitMarker`. This handles complex query operators like proximity or field-level restrictions.

**Sources:** [src/sphinxexcerpt.cpp:495-520]()

### Stage 3: Passage Extraction and Selection
When the entire document doesn't fit within limits, `ExtractPassages()` identifies candidate passages containing query terms.

**Ranking Factors for Selection:**
*   Keyword match count and unique keyword coverage.
*   Passage length (prefer shorter passages with same matches).
*   Keyword proximity (closer keywords score higher).

**Sources:** [src/sphinxexcerpt.cpp:443-465](), [src/sphinxexcerpt.cpp:601-648]()

## Result Serialization
`PackResult()` serializes the results into a binary format [src/sphinxexcerpt.cpp:1432](). If `m_bPackFields` is true, it produces a structured format including field names, weights, and passage text. This data can later be unpacked using `UnpackSnippetData` [src/sphinxexcerpt.cpp:1603]().

**Sources:** [src/sphinxexcerpt.cpp:1432-1590](), [src/sphinxexcerpt.h:133]()

---

# Page: Indexing and Storage

# Indexing and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/binlog.cpp](src/binlog.cpp)
- [src/binlog.h](src/binlog.h)
- [src/binlog_defs.h](src/binlog_defs.h)
- [src/digest_sha1.cpp](src/digest_sha1.cpp)
- [src/digest_sha1.h](src/digest_sha1.h)
- [src/fileio.cpp](src/fileio.cpp)
- [src/fileio.h](src/fileio.h)
- [src/fileutils.cpp](src/fileutils.cpp)
- [src/fileutils.h](src/fileutils.h)
- [src/gtests/gtests_rtstuff.cpp](src/gtests/gtests_rtstuff.cpp)
- [src/indexer.cpp](src/indexer.cpp)
- [src/memio.cpp](src/memio.cpp)
- [src/memio.h](src/memio.h)
- [src/searchd.cpp](src/searchd.cpp)
- [src/sphinx.cpp](src/sphinx.cpp)
- [src/sphinx.h](src/sphinx.h)
- [src/sphinxexpr.cpp](src/sphinxexpr.cpp)
- [src/sphinxexpr.h](src/sphinxexpr.h)
- [src/sphinxexpr.y](src/sphinxexpr.y)
- [src/sphinxfilter.cpp](src/sphinxfilter.cpp)
- [src/sphinxfilter.h](src/sphinxfilter.h)
- [src/sphinxint.h](src/sphinxint.h)
- [src/sphinxpq.cpp](src/sphinxpq.cpp)
- [src/sphinxpq.h](src/sphinxpq.h)
- [src/sphinxrt.cpp](src/sphinxrt.cpp)
- [src/sphinxrt.h](src/sphinxrt.h)
- [src/sphinxsearch.cpp](src/sphinxsearch.cpp)
- [src/sphinxsearch.h](src/sphinxsearch.h)
- [src/sphinxsort.cpp](src/sphinxsort.cpp)
- [src/sphinxstd.h](src/sphinxstd.h)
- [src/sphinxutils.cpp](src/sphinxutils.cpp)
- [src/sphinxutils.h](src/sphinxutils.h)
- [src/testrt.cpp](src/testrt.cpp)
- [src/tests.cpp](src/tests.cpp)

</details>



## Purpose and Scope

This document covers how Manticore Search indexes, stores, and retrieves data. It explains the three index types (plain/disk, real-time, percolate), their internal structures, storage engines, and file formats. For query processing details, see [Query Processing](#3). For building indexes with the `indexer` tool, see [Index Building with indexer](#4.4).

---

## Index Type Architecture

Manticore Search implements three distinct index types, each serving different use cases. All three share a common interface defined by the `CSphIndex` class [src/sphinx.h:46-48]().

### Index Type Class Hierarchy

```mermaid
graph TB
    CSphIndex["CSphIndex<br/>(Abstract Base)<br/>src/sphinx.h"]
    
    CSphIndex_VLN["CSphIndex_VLN<br/>Plain/Disk Index<br/>src/sphinx.cpp"]
    RtIndex_c["RtIndex_c<br/>Real-time Index<br/>src/sphinxrt.cpp"]
    PercolateIndex_c["PercolateIndex_c<br/>Percolate Index<br/>src/sphinxpq.cpp"]
    
    CSphIndex --> CSphIndex_VLN
    CSphIndex --> RtIndex_c
    CSphIndex --> PercolateIndex_c
    
    CSphIndex_VLN --> VLNFiles["Index Files<br/>.sph, .spi, .spd, .spp<br/>.spa, .spb, .spt"]
    
    RtIndex_c --> RtData["RtData_c<br/>Manager"]
    RtData --> RamSegments["RAM Segments<br/>RtSegment_t"]
    RtData --> DiskChunks["Disk Chunks<br/>DiskChunk_c"]
    RtData --> Binlog["Binary Log<br/>binlog.cpp"]
    
    PercolateIndex_c --> StoredQueries["Stored Queries<br/>StoredQuery_t"]
    StoredQueries --> TermIndex["Term Hashtable"]
    StoredQueries --> QueryTree["XQQuery_t Trees"]
```

**Sources:** [src/sphinx.h:46-48](), [src/sphinx.cpp:13-60](), [src/sphinxrt.cpp:13-50](), [src/sphinxpq.cpp:33-85]()

---

## Plain Disk Index (CSphIndex_VLN)

Plain indexes are static, pre-built indexes created by the `indexer` tool. They store data in multiple specialized file formats optimized for read-only searching. The core logic for reading these files is encapsulated in `CSphIndex_VLN` [src/sphinx.cpp:13-60]().

### File Format Structure

| Extension | Purpose | Key Reference |
|-----------|---------|----------------|
| `.sph` | Header file (Magic: `INDEX_MAGIC_HEADER`) | [src/sphinxint.h:37-38]() |
| `.spi` | Dictionary (Keywords) | [src/sphinx.cpp:22-25]() |
| `.spd` | Document lists | [src/sphinx.cpp:32-35]() |
| `.spp` | Hit positions | [src/sphinx.cpp:22-25]() |
| `.spa` | Attributes (Row-wise) | [src/sphinxint.h:221-226]() |
| `.spb` | Blobs (MVA/Strings) | [src/sphinxint.h:177-178]() |
| `.spt` | Docstore (Original text) | [src/sphinx.cpp:35-37]() |

### Dictionary Lookup Flow

```mermaid
graph LR
    Query["Query: 'hello world'"]
    
    Tokenizer["Tokenizer<br/>ISphTokenizer"]
    Dict["Dictionary<br/>.spi file"]
    
    Query --> Tokenizer
    Tokenizer --> Word1["'hello'"]
    Tokenizer --> Word2["'world'"]
    
    Word1 --> Dict
    Word2 --> Dict
    
    Dict --> DictEntry1["DictEntry_t<br/>m_iDoclistOffset<br/>m_iDocs<br/>m_iHits"]
    Dict --> DictEntry2["DictEntry_t"]
    
    DictEntry1 --> Doclist1["Read .spd<br/>at offset"]
    DictEntry2 --> Doclist2["Read .spd<br/>at offset"]
    
    Doclist1 --> Docs["ExtDoc_t array<br/>rowIDs + field masks"]
    Doclist2 --> Docs
    
    Docs --> Hits["Read .spp<br/>Hit positions<br/>ExtHit_t"]
```

**Sources:** [src/sphinxsearch.cpp:31-48](), [src/sphinxsearch.cpp:72-80]()

For details on plain index file layouts, see [Index Types and Structure](#4.1).

---

## Real-time Index (RtIndex_c)

Real-time indexes support live `INSERT`/`REPLACE`/`DELETE` operations through a hybrid RAM+disk architecture managed by `RtIndex_c` [src/sphinxrt.cpp:82-85]().

### RT Index Internal Structure

```mermaid
graph TB
    RtIndex["RtIndex_c<br/>src/sphinxrt.cpp"]
    
    RtData["m_pIndex<br/>RtData_c"]
    RtIndex --> RtData
    
    subgraph "RAM Layer"
        RamSegs["m_dRamSegs<br/>CSphVector&lt;RtSegment_t*&gt;"]
        Seg1["RtSegment_t 1<br/>m_uRows<br/>m_tAliveRows"]
        
        RamSegs --> Seg1
        
        Seg1 --> Words["m_dWords<br/>Dictionary bytes"]
        Seg1 --> Docs["m_dDocs<br/>Doclist bytes"]
        Seg1 --> Hits["m_dHits<br/>Hit bytes"]
        Seg1 --> Rows["m_dRows<br/>Attribute rows"]
        Seg1 --> DocID2Row["m_tDocIDtoRowID<br/>OpenHash_T"]
    end
    
    subgraph "Disk Layer"
        DiskChunks["m_dDiskChunks<br/>VecRefPtrs_t"]
        Chunk1["DiskChunk_c 1<br/>CSphIndex*"]
        
        DiskChunks --> Chunk1
        
        Chunk1 --> VLN1["CSphIndex_VLN<br/>Full disk index"]
    end
    
    RtData --> RamSegs
    RtData --> DiskChunks
    
    Binlog["Binlog::Binlog_c<br/>src/binlog.cpp"]
    Insert["INSERT operation"] --> RtWriter["RtWriter_c::AddDocument"]
    RtWriter --> Seg1
    RtWriter --> Binlog
```

**Sources:** [src/sphinxrt.cpp:82-104](), [src/sphinxrt.cpp:145-180](), [src/sphinxrt.cpp:31-35]()

### RAM Segment Management
The `RtSegment_t` class implements a complete inverted index in memory. Data is periodically flushed to disk chunks when `rt_mem_limit` is reached [src/sphinxint.h:52]().

### Disk Chunk Lifecycle
1.  **Accumulation**: Documents are added to `RtSegment_t`.
2.  **Flushing**: The RAM segment is converted to a `DiskChunk_c` (effectively a plain index).
3.  **Optimization**: Multiple disk chunks are merged into larger ones to maintain search performance, controlled by `g_iParallelChunkMerges` [src/sphinxrt.cpp:163-167]().

For details, see [Index Types and Structure](#4.1).

---

## Storage Engines

Manticore supports different storage engines for attributes, configured via `CSphSchema` [src/sphinx.h:47]().

### Storage Engine Comparison

| Engine | Storage Location | Key Implementation | Best For |
|--------|-----------------|--------------------|----------|
| **Row-wise** | `.spa` file / `m_dRows` | [src/sphinxint.h:221-230]() | Small datasets, point lookups |
| **Columnar** | MCL library | [src/sphinx.cpp:40-42]() | Large datasets, analytical queries |
| **Docstore** | `.spt` file | [src/docstore.h:1-15]() | Storing original source text |

### Storage Engine Selection in CSphSchema

```mermaid
graph TB
    Schema["CSphSchema<br/>src/schema/schema.h"]
    
    Attr["CSphColumnInfo<br/>Attribute definition"]
    Schema --> Attr
    
    Attr --> Flags["Flags determine storage"]
    
    Flags --> IsColumnar{"IsColumnar()?"}
    Flags --> IsDocstore{"In docstore?"}
    Flags --> IsRowwise{"Default row-wise"}
    
    IsColumnar --> ColumnarLib["columnar::Builder_i<br/>src/columnarrt.cpp"]
    IsDocstore --> DocstoreRT["DocstoreRT_i<br/>src/docstore.cpp"]
    IsRowwise --> RowBuffer["Packed in m_dRows<br/>CSphRowitem array"]
```

**Sources:** [src/sphinx.cpp:39-41](), [src/sphinxint.h:221-230](), [src/sphinx.h:46-47]()

For details, see [Storage Engines](#4.2).

---

## Binary Log (Binlog) for RT Persistence

Real-time indexes achieve durability through a write-ahead log (binlog) implemented in `src/binlog.cpp`.

### Binlog Architecture

```mermaid
graph TB
    RTOps["RT Operations<br/>INSERT, UPDATE, DELETE"]
    
    RTOps --> BinlogOp["Binlog Operation Types<br/>src/binlog_defs.h"]
    
    BinlogOp --> INSERT["BLOP_RTINSERT"]
    BinlogOp --> UPDATE["BLOP_RTUPDATE"]
    
    INSERT --> BinlogWriter["Binlog::Binlog_c::Write<br/>src/binlog.cpp"]
    
    Files["binlog.001<br/>binlog.meta"]
    
    BinlogWriter --> Files
    
    Restart["Daemon Restart"] --> BinlogReplay["Binlog::Replay"]
    BinlogReplay --> RestoreRT["Restore RtSegment_t"]
    
    Files --> BinlogReplay
```

**Sources:** [src/binlog.cpp:1-50](), [src/sphinxrt.cpp:33-35](), [src/sphinxrt.cpp:215-220]()

---

## Percolate Index Internals

Percolate indexes invert the search model: queries are stored in `StoredQuery_t` [src/sphinxpq.cpp:35-49](), and incoming documents are matched against them.

### Percolate Storage Model

```mermaid
graph TB
    PQIndex["PercolateIndex_c<br/>src/sphinxpq.cpp"]
    
    PQSlice["SharedPQSlice_t<br/>Versioned query list"]
    PQIndex --> PQSlice
    
    PQSlice --> Queries["CSphVector&lt;StoredQuerySharedPtr_t&gt;"]
    
    Queries --> SQ1["StoredQuery_t 1"]
    
    SQ1 --> XQ["m_pXQ<br/>XQQuery_t<br/>src/sphinxpq.cpp:42"]
    SQ1 --> Terms["m_hDict<br/>DictMap_t"]
    SQ1 --> Rejects["m_dRejectTerms<br/>Bloom filter"]
```

**Sources:** [src/sphinxpq.cpp:35-57](), [src/sphinxpq.cpp:82-100]()

For details, see [Index Types and Structure](#4.1).

---

## Tooling and Maintenance

Manticore provides two primary command-line tools for index management:

1.  **indexer**: Used to create plain indexes from external data sources (SQL, XML, etc.) [src/indexer.cpp]().
2.  **indextool**: Used for index maintenance, integrity checks, and metadata dumping.

For details, see [Index Building with indexer](#4.4) and [Index Maintenance with indextool](#4.5).

---

## Key Classes and Responsibilities

| Class | Location | Responsibility |
|-------|----------|----------------|
| `CSphIndex` | [src/sphinx.h:46-48]() | Abstract index interface. |
| `RtIndex_c` | [src/sphinxrt.cpp:82-85]() | Real-time index manager. |
| `RtSegment_t` | [src/sphinxrt.cpp:82-86]() | In-memory RT segment implementation. |
| `PercolateIndex_c` | [src/sphinxpq.cpp:82-85]() | Percolate index manager. |
| `StoredQuery_t` | [src/sphinxpq.cpp:35-49]() | Internal representation of a stored query. |
| `CSphSchema` | [src/schema/schema.h:47]() | Field and attribute definitions. |
| `Binlog::Binlog_c` | [src/binlog.cpp:1-50]() | Write-ahead log for RT durability. |

**Sources:** [src/sphinx.h](), [src/sphinxrt.cpp](), [src/sphinxpq.cpp](), [src/binlog.cpp]()

---

# Page: Index Types and Structure

# Index Types and Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/binlog.cpp](src/binlog.cpp)
- [src/binlog.h](src/binlog.h)
- [src/binlog_defs.h](src/binlog_defs.h)
- [src/dict/aggregate_hit.h](src/dict/aggregate_hit.h)
- [src/dict/bin.cpp](src/dict/bin.cpp)
- [src/dict/bin.h](src/dict/bin.h)
- [src/dict/dict_entry.h](src/dict/dict_entry.h)
- [src/dict/dict_keywords.cpp](src/dict/dict_keywords.cpp)
- [src/digest_sha1.cpp](src/digest_sha1.cpp)
- [src/digest_sha1.h](src/digest_sha1.h)
- [src/fileio.cpp](src/fileio.cpp)
- [src/fileio.h](src/fileio.h)
- [src/fileutils.cpp](src/fileutils.cpp)
- [src/fileutils.h](src/fileutils.h)
- [src/gtests/gtests_rtstuff.cpp](src/gtests/gtests_rtstuff.cpp)
- [src/indexer.cpp](src/indexer.cpp)
- [src/indexformat.cpp](src/indexformat.cpp)
- [src/indexformat.h](src/indexformat.h)
- [src/memio.cpp](src/memio.cpp)
- [src/memio.h](src/memio.h)
- [src/searchd.cpp](src/searchd.cpp)
- [src/sphinx.cpp](src/sphinx.cpp)
- [src/sphinx.h](src/sphinx.h)
- [src/sphinxexpr.cpp](src/sphinxexpr.cpp)
- [src/sphinxexpr.h](src/sphinxexpr.h)
- [src/sphinxexpr.y](src/sphinxexpr.y)
- [src/sphinxfilter.cpp](src/sphinxfilter.cpp)
- [src/sphinxfilter.h](src/sphinxfilter.h)
- [src/sphinxint.h](src/sphinxint.h)
- [src/sphinxpq.cpp](src/sphinxpq.cpp)
- [src/sphinxpq.h](src/sphinxpq.h)
- [src/sphinxrt.cpp](src/sphinxrt.cpp)
- [src/sphinxrt.h](src/sphinxrt.h)
- [src/sphinxsearch.cpp](src/sphinxsearch.cpp)
- [src/sphinxsearch.h](src/sphinxsearch.h)
- [src/sphinxsort.cpp](src/sphinxsort.cpp)
- [src/sphinxstd.h](src/sphinxstd.h)
- [src/sphinxutils.cpp](src/sphinxutils.cpp)
- [src/sphinxutils.h](src/sphinxutils.h)
- [src/stackmock.cpp](src/stackmock.cpp)
- [src/stackmock.h](src/stackmock.h)
- [src/testrt.cpp](src/testrt.cpp)
- [src/tests.cpp](src/tests.cpp)

</details>



This page provides a detailed technical reference for the three index types supported by Manticore Search: **plain disk indexes**, **real-time indexes**, and **percolate indexes**. It covers their internal structure, file formats, memory organization, and the relationships between their components.

For information about building indexes with the `indexer` tool, see [Index Building with indexer](#4.4). For schema management across all index types, see [Schema Management (CSphSchema)](#4.3). For storage engine options within indexes, see [Storage Engines](#4.2).

## Overview of Index Types

Manticore Search implements three distinct index architectures, each optimized for different use cases. All index types inherit from the `CSphIndex` abstract base class.

```mermaid
graph TB
    CSphIndex["CSphIndex<br/>(Abstract Base Interface)<br/>src/sphinx.h:785-1000"]
    
    CSphIndex_VLN["CSphIndex_VLN<br/>(Plain/Disk Index)<br/>src/sphinx.cpp:15000+"]
    RtIndex_c["RtIndex_c<br/>(Real-time Index)<br/>src/sphinxrt.cpp:1500+"]
    PercolateIndex_c["PercolateIndex_c<br/>(Percolate Index)<br/>src/sphinxpq.cpp:82-100"]
    
    CSphIndex --> CSphIndex_VLN
    CSphIndex --> RtIndex_c
    CSphIndex --> PercolateIndex_c
    
    VLN_Usage["Static data<br/>Built by indexer<br/>Read-only until rotation"]
    RT_Usage["Live updates<br/>INSERT/REPLACE/DELETE<br/>Hybrid RAM+Disk"]
    PQ_Usage["Stored queries<br/>Inverted search model<br/>Match docs against queries"]
    
    CSphIndex_VLN -.->|"Use case"| VLN_Usage
    RtIndex_c -.->|"Use case"| RT_Usage
    PercolateIndex_c -.->|"Use case"| PQ_Usage
```

**Sources:** [src/sphinx.h:785-1000](), [src/sphinxrt.cpp:1500-2000](), [src/sphinxpq.cpp:82-100]()

| Index Type | Primary Class | Mutability | Primary Use Case | Persistence Method |
|------------|---------------|------------|------------------|-------------------|
| Plain/Disk | `CSphIndex_VLN` | Read-only (rotated atomically) | Static datasets, batch indexing | Multiple .sp* files |
| Real-time | `RtIndex_c` | Fully mutable | Live data ingestion | RAM segments + disk chunks + binlog |
| Percolate | `PercolateIndex_c` | Query storage | Document matching against stored queries | Similar to RT, stores parsed queries |

**Sources:** [src/sphinx.h:785-1000](), [src/sphinxrt.cpp:1500-2000](), [src/sphinxpq.cpp:82-100]()

## Plain Disk Index (CSphIndex_VLN)

Plain disk indexes are immutable, file-based indexes created by the `indexer` tool. The name `CSphIndex_VLN` refers to the Variable Length Number encoding used throughout the format to save space.

### File Structure

A plain index consists of multiple files, each storing a specific type of data:

```mermaid
graph LR
    subgraph "Plain Index Files (src/indexfiles.cpp)"
        SPH[".sph<br/>Header<br/>Schema, settings<br/>CSphSchema"]
        SPI[".spi<br/>Dictionary<br/>Word → doclist offset"]
        SPD[".spd<br/>Document lists<br/>Docid + field mask"]
        SPP[".spp<br/>Hit positions<br/>Field + position"]
        SPA[".spa<br/>Attributes<br/>Row-wise storage"]
        SPB[".spb<br/>Blobs<br/>MVA, strings, JSON"]
        SPT[".spt<br/>Docstore<br/>Original documents"]
        SPC[".spc<br/>Columnar storage<br/>MCL format"]
    end
    
    SPH --> SPI
    SPI --> SPD
    SPD --> SPP
    SPH --> SPA
    SPA --> SPB
    SPA --> SPT
    SPH --> SPC
```

**Sources:** [src/sphinx.cpp:8000-8200](), [src/indexfiles.cpp:1-500]()

#### Core File Format Details

| Extension | Purpose | Access Pattern | Implementation Reference |
|-----------|---------|----------------|--------------------------|
| `.sph` | Header & schema | Read on index open | [src/sphinx.cpp:15100-15300]() |
| `.spi` | Dictionary | Binary search by word ID | [src/sphinx.cpp:4000-4300]() |
| `.spd` | Document lists | Sequential scan during query | [src/sphinxsearch.cpp:32-50]() |
| `.spp` | Hit positions | Sequential scan for phrase matching | [src/sphinxsearch.cpp:73-82]() |
| `.spa` | Row-wise attributes | Direct row access by row ID | [src/sphinx.cpp:15500-15600]() |
| `.spb` | Blob attributes | Random access via `.spa` pointers | [src/sphinx.cpp:15600-15700]() |
| `.spt` | Docstore | Block decompression on demand | [src/docstore.h:1-50]() |

**Sources:** [src/sphinx.cpp:8000-8500](), [src/sphinxsearch.cpp:32-82](), [src/indexfiles.cpp:1-100]()

### CSphIndex_VLN Class Structure

The `CSphIndex_VLN` class manages the lifecycle and search operations for plain indexes.

```mermaid
graph TB
    CSphIndex_VLN["CSphIndex_VLN (src/sphinx.cpp)"]
    
    m_tSchema["m_tSchema: CSphSchema<br/>src/schema/schema.h"]
    m_tWordlist["m_tWordlist: ISphWordlist*<br/>Dictionary interface"]
    m_tDoclistFile["m_tDoclistFile: CSphAutofile<br/>Doclist (.spd)"]
    m_tHitlistFile["m_tHitlistFile: CSphAutofile<br/>Hitlist (.spp)"]
    m_pColumnar["m_pColumnar: columnar::Columnar_i*<br/>src/columnarlib.cpp"]
    
    CSphIndex_VLN --> m_tSchema
    CSphIndex_VLN --> m_tWordlist
    CSphIndex_VLN --> m_tDoclistFile
    CSphIndex_VLN --> m_tHitlistFile
    CSphIndex_VLN --> m_pColumnar
```

**Sources:** [src/sphinx.cpp:15000-15200]()

## Real-time Index (RtIndex_c)

Real-time indexes support live updates through a hybrid architecture combining RAM segments for fast writes and disk chunks for capacity.

### Hybrid RAM + Disk Architecture

```mermaid
graph TB
    RtIndex["RtIndex_c<br/>src/sphinxrt.cpp"]
    
    subgraph "RAM Layer (src/sphinxrt.cpp:319)"
        Seg1["RtSegment_t 1<br/>In-memory storage"]
        SegN["RtSegment_t N<br/>Most recent data"]
    end
    
    subgraph "Disk Layer (src/sphinxrt.cpp:801)"
        Chunk1["DiskChunk_c 1<br/>CSphIndex_VLN wrapper"]
        ChunkN["DiskChunk_c N<br/>Recently saved"]
    end
    
    Binlog["Binary Log (src/binlog.cpp)<br/>Write-ahead log"]
    
    RtIndex --> Seg1
    RtIndex --> SegN
    RtIndex --> Chunk1
    RtIndex --> ChunkN
    
    SegN -.->|"Auto-save"| ChunkN
    Binlog -.->|"Recovery"| RtIndex
```

**Sources:** [src/sphinxrt.cpp:319-450](), [src/sphinxrt.cpp:801-833](), [src/binlog.cpp:1-100]()

### RtSegment_t Structure

RAM segments (`RtSegment_t`) store data in memory-optimized vectors using VLB encoding.

- **m_dWords**: Packed dictionary with WordID and doc/hit offsets [src/sphinxrt.cpp:325]().
- **m_dDocs**: VLB-encoded document lists [src/sphinxrt.cpp:326]().
- **m_dHits**: VLB-encoded hit positions [src/sphinxrt.cpp:327]().
- **m_dRows**: Fixed-stride row-wise attributes [src/sphinxrt.cpp:328]().
- **m_tDocIDtoRowID**: Hash map for DocID to internal RowID mapping [src/sphinxrt.cpp:377]().

**Sources:** [src/sphinxrt.cpp:319-450]()

### Binary Log (Binlog)

The binlog ensures durability by recording all modifications before they are applied to RAM.
- **Flush Period**: Controlled by `rt_flush_period` via `SetRtFlushDiskPeriod` [src/sphinxrt.cpp:215-220]().
- **Replay**: On startup, the daemon replays the binlog to restore the index state [src/binlog.cpp:1-100]().

**Sources:** [src/sphinxrt.cpp:215-220](), [src/binlog.cpp:1-100]()

## Percolate Index (PercolateIndex_c)

Percolate indexes invert the traditional search model: they match incoming documents against stored queries.

### StoredQuery_t Structure

Each stored query is represented by a `StoredQuery_t` object.

```mermaid
graph TB
    StoredQuery["StoredQuery_t (src/sphinxpq.cpp:35)"]
    
    m_pXQ["m_pXQ: unique_ptr&lt;XQQuery_t&gt;<br/>Parsed query tree"]
    m_dRejectTerms["m_dRejectTerms: CSphFixedVector&lt;uint64_t&gt;<br/>Pre-filter term hashes"]
    m_iStackRequired["m_iStackRequired: int<br/>Stack safety check"]
    
    StoredQuery --> m_pXQ
    StoredQuery --> m_dRejectTerms
    StoredQuery --> m_iStackRequired
```

**Sources:** [src/sphinxpq.cpp:35-56]()

### Percolate Match Process

The matching algorithm uses pre-filtering to avoid executing the full query tree for every document.
1. **Term Extraction**: The document is tokenized using the index tokenizer [src/sphinxpq.cpp:88]().
2. **Pre-filtering**: Only queries containing document terms (found via `m_dRejectTerms` and `m_dRejectWilds`) are considered [src/sphinxpq.cpp:37-38]().
3. **Full Evaluation**: The remaining candidate queries execute their `XQQuery_t` tree against the document [src/sphinxpq.cpp:42]().

**Sources:** [src/sphinxpq.cpp:35-90](), [src/sphinxpq.cpp:161-164]()

## Index File Reference

| Extension | Format | Description |
|-----------|--------|-------------|
| `.sph` | Binary | Header, schema, and index settings [src/sphinxint.h:37](). |
| `.spi` | VLB | Word dictionary checkpoints [src/sphinxint.h:38](). |
| `.spd` | VLB | Document IDs and field masks [src/sphinx.cpp:8000](). |
| `.spp` | VLB | Hit positions for phrase matching [src/sphinx.cpp:8000](). |
| `.spa` | Row-wise | Attribute values [src/sphinx.cpp:15500](). |
| `.spc` | Columnar | Columnar attribute storage [src/columnarlib.cpp:1-50](). |
| `.binlog` | Append-only | Write-ahead log for RT/PQ indexes [src/binlog.h:1-50](). |

**Sources:** [src/sphinxint.h:37-40](), [src/sphinx.cpp:8000-15500](), [src/binlog.h:1-100]()

---

**Page Sources:** [src/sphinx.h:785-1000](), [src/sphinx.cpp:4000-22000](), [src/sphinxrt.cpp:319-12000](), [src/sphinxpq.cpp:35-3000](), [src/binlog.cpp:1-1000](), [src/indexfiles.cpp:1-500](), [src/sphinxsearch.cpp:32-1500](), [src/sphinxint.h:37-40]()

---

# Page: Storage Engines

# Storage Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/GetColumnar.cmake](cmake/GetColumnar.cmake)
- [src/attrindex_merge.cpp](src/attrindex_merge.cpp)
- [src/attrindex_merge.h](src/attrindex_merge.h)
- [src/columnarexpr.cpp](src/columnarexpr.cpp)
- [src/columnarfilter.cpp](src/columnarfilter.cpp)
- [src/columnarfilter.h](src/columnarfilter.h)
- [src/columnargrouper.cpp](src/columnargrouper.cpp)
- [src/columnargrouper.h](src/columnargrouper.h)
- [src/columnarlib.cpp](src/columnarlib.cpp)
- [src/columnarlib.h](src/columnarlib.h)
- [src/columnarmisc.cpp](src/columnarmisc.cpp)
- [src/columnarmisc.h](src/columnarmisc.h)
- [src/columnarrt.cpp](src/columnarrt.cpp)
- [src/columnarrt.h](src/columnarrt.h)
- [src/costestimate.cpp](src/costestimate.cpp)
- [src/costestimate.h](src/costestimate.h)
- [src/docstore.cpp](src/docstore.cpp)
- [src/docstore.h](src/docstore.h)
- [src/knnlib.cpp](src/knnlib.cpp)
- [src/knnmisc.cpp](src/knnmisc.cpp)
- [src/knnmisc.h](src/knnmisc.h)
- [src/replication/serialize.cpp](src/replication/serialize.cpp)
- [src/secondaryindex.cpp](src/secondaryindex.cpp)
- [src/secondaryindex.h](src/secondaryindex.h)
- [src/secondarylib.cpp](src/secondarylib.cpp)
- [src/secondarylib.h](src/secondarylib.h)
- [src/sphinx_alter.cpp](src/sphinx_alter.cpp)
- [src/sphinx_alter.h](src/sphinx_alter.h)
- [test/clt-tests/bugs/rebuild-secondary-after-optimize.rec](test/clt-tests/bugs/rebuild-secondary-after-optimize.rec)
- [test/clt-tests/core/test-alter-rebuild-knn.rec](test/clt-tests/core/test-alter-rebuild-knn.rec)
- [test/clt-tests/replication/test-auto-embeddings-replication.rec](test/clt-tests/replication/test-auto-embeddings-replication.rec)
- [test/test_298/model.bin](test/test_298/model.bin)
- [test/test_298/test.xml](test/test_298/test.xml)
- [test/test_439/model.bin](test/test_439/model.bin)
- [test/test_439/test.xml](test/test_439/test.xml)
- [test/test_489/model.bin](test/test_489/model.bin)
- [test/test_489/test.xml](test/test_489/test.xml)

</details>



## Purpose and Scope

This page documents the storage engines available in Manticore Search: **row-wise**, **columnar**, and **docstore**. Each engine provides different trade-offs between memory usage, query performance, and functionality. This documentation covers the technical implementation of these engines, their representation in the codebase (specifically within `CSphSchema`), and the integration with the Manticore Columnar Library (MCL).

For information about index structures and file formats, see [Index Types and Structure](4.1). For schema management details, see [Schema Management (CSphSchema)](4.3).

---

## Storage Engine Overview

Manticore Search utilizes three distinct storage mechanisms for attributes and fields:

| Storage Engine | Implementation | Memory Usage | Primary Use Case |
|----------------|----------------|--------------|------------------|
| **Row-wise** | Contiguous RAM arrays | High | Performance-critical filtering and sorting |
| **Columnar** | MCL (Columnar Lib) | Low (Compressed) | Large datasets, memory-constrained environments |
| **Docstore** | Blob storage (`.spt`) | Minimal | Document retrieval, snippets, and highlights |

### Storage Engine Architecture and Selection

The selection of a storage engine is handled during schema initialization. The `CSphSchema` class determines the engine for each attribute based on configuration strings and explicit flags.

**Storage Engine Selection Flow**
```mermaid
graph TB
    subgraph "Configuration Entry"
        SSet["CSphSourceSettings"]
        SSet -->|"m_dColumnarAttrs"| SCF["SetupColumnarFlags()"]
        SSet -->|"m_eEngine"| SCF
    end

    subgraph "Engine Selection Logic [src/schema/schema.cpp]"
        SCF -->|"Iterate Attributes"| AttrLoop["For each CSphColumnInfo"]
        AttrLoop -->|"Internal?"| ForceRow["Set AttrEngine_e::ROWWISE"]
        AttrLoop -->|"Check Config"| Combine["CombineEngines()"]
        Combine -->|"Conflict?"| Resolve["Row-wise Priority"]
    end

    subgraph "Code Entities"
        Resolve -->|"ATTR_COLUMNAR"| MCL_Int["columnarlib.cpp"]
        Resolve -->|"Default/ROWWISE"| Row_Int["In-memory Row Storage"]
        Resolve -->|"ATTR_STORED"| DS_Int["docstore.cpp"]
    end

    subgraph "Data Flow"
        MCL_Int -->|".columnar files"| MCL_Lib["Manticore Columnar Library"]
        Row_Int -->|".spa / .spb files"| RAM["RAM Arrays"]
        DS_Int -->|".spt files"| Disk["Compressed Blobs"]
    end
```
**Sources**: [src/schema/schema.cpp:473-558](), [src/columnarlib.cpp:1-50](), [src/docstore.cpp:1-30]()

---

## Row-wise Storage

Row-wise storage is the legacy high-performance engine. Attributes are stored in contiguous memory blocks, allowing $O(1)$ access to any attribute of a document once the row pointer is obtained.

### Implementation Details
- **Memory Layout**: Attributes are packed into bit-fields defined by `CSphAttrLocator`.
- **Access**: The `CSphMatch` class uses these locators to extract values from the row buffer.
- **Files**:
    - `.spa`: Fixed-size attribute data.
    - `.spb`: Variable-length data for MVA (Multi-Valued Attributes) and Strings.

**Sources**: [src/sphinx_alter.cpp:150-180](), [src/sphinx_alter.cpp:191-210](), [src/docstore.cpp:24-49]()

---

## Columnar Storage (MCL)

Columnar storage integrates the **Manticore Columnar Library (MCL)**. Instead of rows, data is stored in compressed columns, significantly reducing the RAM footprint for large-scale deployments.

### MCL Integration Logic
The integration is primarily managed in `columnarlib.cpp` and `secondaryindex.cpp`. The daemon dynamically loads MCL libraries (e.g., `lib_manticore_columnar.so`) using `dlopen` [src/columnarlib.cpp:153-162]().

**MCL Component Interaction**
```mermaid
graph LR
    subgraph "Code Entity Space"
        CI["CSphColumnInfo"]
        SCF["SetupColumnarFlags"]
        CLib["columnarlib.cpp"]
        MCL_R["columnar::Columnar_i"]
        MCL_I["columnar::Iterator_i"]
    end

    subgraph "System Logic"
        CI -->|"Flag: ATTR_COLUMNAR"| CLib
        SCF -->|"Configures"| CI
        CLib -->|"CreateColumnarStorageReader"| MCL_R
        MCL_R -->|"CreateIterator"| MCL_I
    end

    subgraph "Execution"
        MCL_I -->|"Fetch / Get"| Exec["Query Execution Pipeline"]
    end
```

### Key Components:
1. **Dynamic Loading**: `InitColumnar` attempts to load optimized versions (AVX512, AVX2) of the columnar library [src/columnarlib.cpp:130-150]().
2. **Attribute Conversion**: `ToColumnarType` maps internal `ESphAttr` types to `common::AttrType_e` used by MCL [src/columnarlib.cpp:35-54]().
3. **Secondary Indexes**: Managed via `secondaryindex.cpp`. The `SIContainer_c` class handles loading and creating iterators for secondary indexes [src/secondaryindex.h:41-60]().
4. **RT Columnar**: Real-time indexes implement columnar storage via `ColumnarAttrRT_c` and `ColumnarIterator_RT_c` [src/columnarrt.cpp:65-92]().

**Sources**: [src/columnarlib.cpp:35-54](), [src/columnarlib.cpp:130-182](), [src/secondaryindex.h:41-63](), [src/columnarrt.cpp:45-92]()

---

## Docstore

The Docstore engine is responsible for storing the original document content (fields) and specific attributes marked for retrieval but not for searching.

### Functionality:
- **Storage**: Documents are stored in compressed blocks within `.spt` files. The engine supports LZ4 and LZ4HC compression [src/docstore.cpp:121-142]().
- **Fields Management**: `DocstoreFields_c` manages field IDs and names within the docstore [src/docstore.cpp:207-230]().
- **Builders**: `DocstoreBuilder_c` handles the creation of docstore files during indexing, managing block compression and field reordering [src/docstore.cpp:559-580]().

### Data Flow for Retrieval:
1. Query identifies a Match.
2. `docstore.cpp` fetches the compressed block from `.spt` using the document ID.
3. The block is decompressed in memory using `Compressor_i::Decompress` [src/docstore.cpp:103-110]().
4. Specific fields are extracted for the result set or snippet generation.

**Sources**: [src/docstore.cpp:103-142](), [src/docstore.cpp:207-230](), [src/docstore.cpp:559-580]()

---

## Secondary Indexes and Cost Estimation

Secondary indexes provide efficient filtering for columnar attributes. The selection of which index to use is cost-based.

### Cost Estimation:
- **Selectivity**: `EstimateFilterSelectivity` uses histograms to predict the number of matching rows [src/costestimate.cpp:26-40]().
- **Cost Calculation**: `CostEstimate_c::CalcQueryCost` calculates the total execution cost, accounting for I/O and CPU based on whether columnar filters or secondary indexes are used [src/costestimate.cpp:213-236]().
- **Multi-threading**: Costs are adjusted for multi-threaded execution using `EstimateMTCost` [src/costestimate.cpp:176-190]().

### Iterators:
Secondary indexes produce `RowidIterator_i` implementations such as `RowidIterator_Intersect_T` and `RowidIterator_Union_T` to combine results from multiple filters [src/secondaryindex.cpp:260-266]().

**Sources**: [src/costestimate.cpp:26-40](), [src/costestimate.cpp:176-190](), [src/costestimate.cpp:213-236](), [src/secondaryindex.cpp:260-266]()

---

## Engine Selection Logic

The storage engine is determined by the `SetupColumnarFlags()` and `SetupFlags()` methods in `CSphSchema`.

### Priority and Conflicts:
The system uses a `CombineEngines()` helper to resolve settings from the index level and attribute level.

| Condition | Resulting Engine |
|-----------|------------------|
| Internal Attribute (e.g., `@id`) | Always **Row-wise** |
| Explicitly in `columnar_attrs` | **Columnar** |
| Explicitly in `rowwise_attrs` | **Row-wise** |
| Conflict (in both lists) | **Row-wise** (with warning) |
| JSON Attribute | **Row-wise** |

### Implementation of `SetupColumnarFlags`:
1. Parses `columnar_attrs` and `rowwise_attrs` strings into hash sets.
2. Iterates through all schema attributes.
3. Applies `CombineEngines()` to determine the target `AttrEngine_e`.
4. Sets `ATTR_COLUMNAR` and `ATTR_COLUMNAR_HASHES` flags.
5. Triggers `RebuildLocators()` to adjust the row-wise memory map if attributes were moved to columnar storage.

**Sources**: [src/schema/schema.cpp:473-558](), [src/columnarlib.cpp:75-113](), [src/secondaryindex.h:90-95]()

---

# Page: Schema Management (CSphSchema)

# Schema Management (CSphSchema)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/attribute.cpp](src/attribute.cpp)
- [src/attribute.h](src/attribute.h)
- [src/exprdocstore.cpp](src/exprdocstore.cpp)
- [src/exprdocstore.h](src/exprdocstore.h)
- [src/indexsettings.cpp](src/indexsettings.cpp)
- [src/indexsettings.h](src/indexsettings.h)
- [src/schema/helper.h](src/schema/helper.h)
- [src/schema/ischema.h](src/schema/ischema.h)
- [src/schema/rset.cpp](src/schema/rset.cpp)
- [src/schema/rset.h](src/schema/rset.h)
- [src/schema/schema.cpp](src/schema/schema.cpp)
- [src/schema/schema.h](src/schema/schema.h)
- [test/test_306/model.bin](test/test_306/model.bin)
- [test/test_306/test.xml](test/test_306/test.xml)
- [test/test_393/model.bin](test/test_393/model.bin)
- [test/test_393/test.xml](test/test_393/test.xml)
- [test/test_395/test.xml](test/test_395/test.xml)
- [test/test_400/model.bin](test/test_400/model.bin)
- [test/test_400/test.xml](test/test_400/test.xml)
- [test/test_403/model.bin](test/test_403/model.bin)
- [test/test_403/test.xml](test/test_403/test.xml)
- [test/test_405/model.bin](test/test_405/model.bin)
- [test/test_405/test.xml](test/test_405/test.xml)
- [test/test_419/model.bin](test/test_419/model.bin)
- [test/test_419/test.xml](test/test_419/test.xml)
- [test/test_449/model.bin](test/test_449/model.bin)
- [test/test_449/test.xml](test/test_449/test.xml)
- [test/test_481/model.bin](test/test_481/model.bin)
- [test/test_481/test.xml](test/test_481/test.xml)
- [test/test_484/model.bin](test/test_484/model.bin)
- [test/test_484/test.xml](test/test_484/test.xml)
- [test/test_490/test.xml](test/test_490/test.xml)

</details>



The `CSphSchema` class is the central authority for table structure in Manticore Search. It manages the definitions of full-text fields and attributes, handles memory layout for row-wise storage, and coordinates with columnar storage flags and KNN configurations.

## Core Schema Components

Manticore distinguishes between **Fields** (tokenized text for full-text search) and **Attributes** (non-tokenized data for filtering, sorting, and grouping).

### CSphSchema Class Structure
The `CSphSchema` class [src/schema/schema.h:35-80]() maintains the following primary data:
- `m_dFields`: A vector of `CSphColumnInfo` objects representing full-text fields [src/schema/schema.cpp:35]().
- `m_dAttrs`: A vector of `CSphColumnInfo` objects representing attributes [src/schema/schema.cpp:36]().
- `m_dBuckets`: A hash map for fast attribute name lookups [src/schema/schema.cpp:24]().
- `m_iRowSize`: The total byte size of a single document's attribute row in row-wise storage [src/schema/schema.cpp:33]().

### Column Information (CSphColumnInfo)
Each column (field or attribute) is described by `CSphColumnInfo` [src/schema/columninfo.h:45-90](), which contains:
- **Type**: `ESphAttr` (e.g., `SPH_ATTR_INTEGER`, `SPH_ATTR_FLOAT_VECTOR`) [src/schema/columninfo.h:51]().
- **Locator**: `CSphAttrLocator` defining the bit offset and bit count within the row-wise data chunk [src/schema/columninfo.h:54]().
- **Flags**: Properties such as `FIELD_STORED` (for docstore) or `FIELD_INDEXED` [src/schema/columninfo.h:60-65]().

Sources: [src/schema/schema.cpp:21-60](), [src/schema/schema.h:35-80](), [src/schema/columninfo.h:45-90]()

## Natural Language to Code Entity Mapping

The following diagram maps SQL-level schema concepts to the internal C++ classes and structures used for management.

### Schema Definition Mapping
Title: SQL to Internal Schema Mapping
```mermaid
graph TD
    subgraph "SQL / Natural Language Space"
        SQL_CREATE["CREATE TABLE t1 (title TEXT, price INT)"]
        SQL_DESC["DESCRIBE t1"]
        SQL_ATTR["Attribute (price)"]
        SQL_FIELD["Field (title)"]
        SQL_COL["Columnar Engine Flag"]
    end

    subgraph "Code Entity Space"
        SQL_CREATE --> ddl_y["ddl.y (Parser)"]
        ddl_y --> CSphSchema["CSphSchema (Container)"]
        
        SQL_ATTR --> Attr_Info["CSphColumnInfo (m_eAttrType = SPH_ATTR_INTEGER)"]
        SQL_FIELD --> Field_Info["CSphColumnInfo (m_uFieldFlags = FIELD_INDEXED)"]
        
        CSphSchema --> m_dAttrs["m_dAttrs (Vector)"]
        CSphSchema --> m_dFields["m_dFields (Vector)"]
        
        SQL_COL --> ATTR_COLUMNAR["CSphColumnInfo::ATTR_COLUMNAR flag"]
        SQL_DESC --> rset_cpp["rset.cpp (Result Set Formatter)"]
    end

    m_dAttrs --> Attr_Info
    m_dFields --> Field_Info
    Attr_Info --> ATTR_COLUMNAR
```
Sources: [src/schema/schema.cpp:63-85](), [src/schema/columninfo.h:45-65](), [src/schema/rset.cpp:16-40]()

## Storage Engines and Flags

The schema determines how data is physically laid out via flags and attribute types.

### Columnar vs Row-wise
- **Row-wise**: Attributes are packed into a single contiguous memory block per document. The `CSphSchema` calculates `m_iRowSize` and individual `m_tLocator` offsets [src/schema/schema.cpp:252-260]().
- **Columnar**: Attributes are flagged with `ATTR_COLUMNAR` [src/schema/columninfo.h:65](). In `DESC` output, these appear with the `columnar` property [test/test_449/model.bin:5-10]().
- **Fast Fetch**: A specific columnar optimization flagged as `ATTR_COLUMNAR_FAST_FETCH` [src/schema/columninfo.h:66](), enabling quicker retrieval for specific workloads.

### Attribute Packing
For row-wise storage and updates, the `AttributePacker_i` interface and its implementations (e.g., `AttributePacker_MVA_T`, `AttributePacker_Json_c`) handle the serialization of complex types into byte streams [src/attribute.cpp:61-175]().

Sources: [src/schema/columninfo.h:60-70](), [src/attribute.cpp:97-175](), [test/test_449/model.bin:1-40]()

## Schema Validation and Comparison

Manticore strictly validates schema compatibility during index loading and table alteration.

### The CompareTo Function
The `CSphSchema::CompareTo` function [src/schema/schema.cpp:100-188]() is used to verify if two schemas are compatible (e.g., when merging disk chunks or loading an existing index).
1. **Attribute Count**: Must match exactly [src/schema/schema.cpp:103]().
2. **Attribute Types**: Checks `m_eAttrType` and bit offsets/counts [src/schema/schema.cpp:123]().
3. **Field Names**: Full-text field names and order must be identical [src/schema/schema.cpp:150-160]().
4. **Stored Flags**: Optionally ignores `FIELD_STORED` during index load checks to maintain backward compatibility [src/schema/schema.cpp:169-173]().

### Data Flow for Schema Creation
Title: CREATE TABLE Data Flow
```mermaid
sequenceDiagram
    participant User as SQL Client
    participant Parser as ddl.y / sphinxql.y
    participant Builder as SqlStmt_t
    participant Schema as CSphSchema
    participant Attr as AttributePacker_c

    User->>Parser: CREATE TABLE ... engine='columnar'
    Parser->>Builder: Populate column definitions
    Builder->>Schema: AddField() / AddAttr()
    Schema->>Schema: RebuildHash()
    Schema->>Schema: Calculate m_iRowSize
    Note over Schema, Attr: Attr types like JSON or MVA<br/>trigger specific Packers
    Schema->>Schema: Persist .sph metadata
```
Sources: [src/schema/schema.cpp:244-270](), [src/attribute.cpp:177-195](), [src/schema/schema.h:100-110]()

## Implementation Details: Hash and Lookups
To handle tables with many attributes, `CSphSchema` implements a hash-based lookup once the attribute count exceeds `HASH_THRESH` (currently 16) [src/schema/schema.cpp:217-218]().
- `GetAttrIndex(name)`: Uses CRC32 of the name to probe `m_dBuckets` [src/schema/schema.cpp:219-224]().
- `RebuildHash()`: Resets and populates the hash buckets from the current `m_dAttrs` [src/schema/schema.cpp:328-345]().

Sources: [src/schema/schema.cpp:212-241](), [src/schema/schema.h:115-125]()

## Result Set Formatting (rset)
The `schema/` directory includes `rset.cpp`, which defines how schema information is presented to the user.
- **DESCRIBE / DESC**: Handled by formatting the `ISphSchema` into a result set [src/schema/rset.cpp:20](). It displays fields, types (e.g., `uint`, `bigint`, `text`), and properties like `indexed` or `stored` [test/test_400/model.bin:5]().
- **SHOW CREATE TABLE**: Reconstructs the SQL statement from the internal `CSphSchema` and `CSphIndexSettings` [src/indexsettings.cpp:296]().

Sources: [src/schema/rset.cpp:15-40](), [test/test_400/model.bin:1-10](), [src/indexsettings.cpp:290-310]()

---

# Page: Index Building with indexer

# Index Building with indexer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/gtests/gtests_rtstuff.cpp](src/gtests/gtests_rtstuff.cpp)
- [src/indexer.cpp](src/indexer.cpp)
- [src/indexing_sources/source_document.cpp](src/indexing_sources/source_document.cpp)
- [src/indexing_sources/source_document.h](src/indexing_sources/source_document.h)
- [src/indexing_sources/source_mysql.cpp](src/indexing_sources/source_mysql.cpp)
- [src/indexing_sources/source_odbc.cpp](src/indexing_sources/source_odbc.cpp)
- [src/indexing_sources/source_pgsql.cpp](src/indexing_sources/source_pgsql.cpp)
- [src/indexing_sources/source_sql.cpp](src/indexing_sources/source_sql.cpp)
- [src/indexing_sources/source_sql.h](src/indexing_sources/source_sql.h)
- [src/searchd.cpp](src/searchd.cpp)
- [src/sphinx.cpp](src/sphinx.cpp)
- [src/sphinx.h](src/sphinx.h)
- [src/sphinxexpr.cpp](src/sphinxexpr.cpp)
- [src/sphinxexpr.h](src/sphinxexpr.h)
- [src/sphinxexpr.y](src/sphinxexpr.y)
- [src/sphinxfilter.cpp](src/sphinxfilter.cpp)
- [src/sphinxfilter.h](src/sphinxfilter.h)
- [src/sphinxint.h](src/sphinxint.h)
- [src/sphinxpq.cpp](src/sphinxpq.cpp)
- [src/sphinxpq.h](src/sphinxpq.h)
- [src/sphinxrt.cpp](src/sphinxrt.cpp)
- [src/sphinxrt.h](src/sphinxrt.h)
- [src/sphinxsearch.cpp](src/sphinxsearch.cpp)
- [src/sphinxsearch.h](src/sphinxsearch.h)
- [src/sphinxsort.cpp](src/sphinxsort.cpp)
- [src/sphinxstd.h](src/sphinxstd.h)
- [src/sphinxutils.cpp](src/sphinxutils.cpp)
- [src/sphinxutils.h](src/sphinxutils.h)
- [src/testrt.cpp](src/testrt.cpp)
- [src/tests.cpp](src/tests.cpp)

</details>



## Purpose and Scope

This document describes the `indexer` command-line tool, which creates disk-based plain indexes (`CSphIndex_VLN`) from external data sources. The indexer reads data from SQL databases, XML files, CSV files, or other sources, processes the documents through the indexing pipeline, and writes the resulting index files to disk.

For information about real-time index ingestion via `INSERT`/`REPLACE`, see [Index Types and Structure](#4.1). For post-build index maintenance operations, see [Index Maintenance with indextool](#4.5).

**Sources:** [src/indexer.cpp:1-100](), [src/sphinx.cpp:148-154]()

---

## Overview

The `indexer` tool is a standalone executable that performs batch indexing. It reads configuration from a file (typically `manticore.conf`), connects to configured data sources, and builds indexes according to the schema definitions. The tool supports:

- Building indexes from scratch.
- Incremental indexing.
- Merging multiple indexes.
- Rotating indexes into a running `searchd` instance.
- Building stopword lists and word frequency statistics.

The indexer produces a set of files for each index (`.sph`, `.spi`, `.spd`, `.spp`, `.spa`, `.spb`, etc.) that comprise the `CSphIndex_VLN` disk-based plain index format.

**Sources:** [src/indexer.cpp:46-80](), [src/sphinxint.h:37-38]()

---

## Indexer Architecture

The following diagram maps the high-level indexing logic to the internal code entities and data flow.

### Architecture and Entity Mapping
```mermaid
graph TB
    CLI["indexer.cpp<br/>(main function)"]
    ConfigParser["CSphConfigParser<br/>(Config Loading)"]
    IndexBuilder["DoIndex()<br/>(Orchestrator)"]
    
    CLI --> ConfigParser
    ConfigParser --> IndexBuilder
    
    subgraph "Data Source Layer"
        SourceBase["CSphSource<br/>(Abstract Base)"]
        SourceSQL["CSphSource_SQL<br/>(MySQL/PostgreSQL/ODBC)"]
        SourceXML["CSphSource_xmlpipe2"]
        
        SourceBase --> SourceSQL
        SourceBase --> SourceXML
    end
    
    IndexBuilder --> SourceBase
    
    subgraph "Index Building Core"
        AccumDoc["IterateDocument()<br/>(Document Iterator)"]
        TokenProc["ISphTokenizer<br/>(Tokenization)"]
        DictProc["CSphDict<br/>(Dictionary Management)"]
        HitBuilder["CSphHitBuilder<br/>(Hit Collection)"]
        
        AccumDoc --> TokenProc
        TokenProc --> DictProc
        DictProc --> HitBuilder
    end
    
    SourceBase --> AccumDoc
    
    subgraph "Output Layer"
        IndexWrite["CSphIndex::Build()<br/>(Index Writer)"]
        FilesSPH[".sph - Header"]
        FilesSPI[".spi - Dictionary"]
        FilesSPD[".spd - Doclists"]
        
        HitBuilder --> IndexWrite
        IndexWrite --> FilesSPH
        IndexWrite --> FilesSPI
        IndexWrite --> FilesSPD
    end
    
    PostProcess["Post-Processing"]
    RotateOp["Index Rotation<br/>(SIGHUP/--rotate)"]
    MergeOp["DoMerge()<br/>(Index Merging)"]
    
    IndexWrite --> PostProcess
    PostProcess --> RotateOp
    PostProcess --> MergeOp
```

**Sources:** [src/indexer.cpp:229-236](), [src/indexer.cpp:289-295](), [src/sphinx.cpp:148-154]()

---

## Command-Line Interface

The indexer tool is invoked with various options to control the build pipeline and interaction with the daemon.

### Key Command-Line Arguments and Global State

| Option | Global Variable / Implementation | Description |
|--------|----------------------------------|-------------|
| `--config` | `g_sConfigFile` [src/searchd.cpp:185]() | Path to the configuration file. |
| `--rotate` | `g_bRotate` [src/indexer.cpp:59]() | Send SIGHUP to searchd after indexing. |
| `--merge` | `DoMerge()` | Merge a source index into a destination index. |
| `--keep-attrs` | `g_bKeepAttrs` [src/indexer.cpp:52]() | Preserve attribute values from an existing index. |
| `--buildstops` | `g_sBuildStops` [src/indexer.cpp:57]() | Generate a stopword list based on frequency. |
| `--mem-limit` | `g_iMemLimit` [src/indexer.cpp:64]() | Memory limit for the indexing buffer (default 128MB). |

**Sources:** [src/indexer.cpp:46-80](), [src/searchd.cpp:185-190]()

---

## Index Building Pipeline

The core indexing process is managed by `DoIndex()`, which orchestrates the transition from raw data to disk files.

### Detailed Build Pipeline
```mermaid
graph TD
    Start["Start DoIndex()"]
    LoadConfig["Load Configuration<br/>CSphConfigSection"]
    InitSource["CSphSource::Setup()"]
    ConnectSource["CSphSource::Connect()"]
    
    Start --> LoadConfig
    LoadConfig --> InitSource
    InitSource --> ConnectSource
    
    LoopStart{"More Documents?"}
    FetchDoc["CSphSource::NextDocument()"]
    Tokenize["ISphTokenizer::GetToken()"]
    BuildHits["cidxHit()<br/>(Hit Accumulation)"]
    
    ConnectSource --> LoopStart
    LoopStart -->|Yes| FetchDoc
    FetchDoc --> Tokenize
    Tokenize --> BuildHits
    BuildHits --> LoopStart
    
    LoopStart -->|No| SortHits
    
    SortHits["cidxDone()<br/>(Hit Sorting)"]
    WriteDict["Write .spi<br/>(Dictionary)"]
    WriteDocs["Write .spd<br/>(Doclists)"]
    WriteAttrs["Write .spa<br/>(Attributes)"]
    WriteHeader["Write .sph<br/>(Header)"]
    
    SortHits --> WriteDict
    WriteDict --> WriteDocs
    WriteDocs --> WriteAttrs
    WriteAttrs --> WriteHeader
```

### Document Processing and Hits
The indexer tracks progress using global counters to assist in crash reporting and debugging:
- `g_iIndexerCurrentDocID`: The ID of the document currently being processed [src/sphinx.cpp:149]().
- `g_iIndexerCurrentHits`: Number of hits collected for the current document [src/sphinx.cpp:150]().
- `g_iIndexerPoolStartDocID`: The starting document ID of the current processing pool [src/sphinx.cpp:153]().

**Sources:** [src/sphinx.cpp:148-154](), [src/indexer.cpp:289-300]()

---

## Data Source Configuration

Indexer supports multiple source types through a polymorphic interface defined in `CSphSource`.

### SQL Sources
SQL-based sources (MySQL, PostgreSQL, ODBC) use `CSphSource_SQL` [src/indexer.cpp:23](). They utilize specific queries for data fetching:
- **Main Query**: `sql_query` fetches the document text and attributes.
- **Range Queries**: `sql_query_range` and `sql_range_step` allow for chunked data retrieval to minimize memory pressure on the database.

### XMLpipe2
The `CSphSource_xmlpipe2` source reads a stream of XML documents. It parses a schema defined within the XML stream and maps elements to fields and attributes. The maximum field size is controlled by `g_iMaxXmlpipe2Field` [src/indexer.cpp:65]().

**Sources:** [src/indexer.cpp:23-26](), [src/indexer.cpp:65](), [src/sphinx.h:108-115]()

---

## Index Rotation

Index rotation allows a running `searchd` instance to swap old index files for new ones seamlessly.

1. **Build Phase**: The indexer builds the new index using a `.new` suffix (e.g., `index.new.sph`).
2. **Signaling**: If `--rotate` is specified, the indexer sends a `SIGHUP` signal to `searchd` [src/indexer.cpp:59]().
3. **Daemon Detection**: `searchd` monitors for these signals. The `g_bSeamlessRotate` global controls whether the old index is kept online until the new one is fully preloaded [src/searchd.cpp:190]().
4. **Swap Phase**: The daemon renames `.new` files to the active filenames and reloads the index pointers.

**Sources:** [src/indexer.cpp:59-62](), [src/searchd.cpp:190-195]()

---

## Index Merging

Merging combines two existing plain indexes into one. This is handled by `DoMerge()` and the internal `CSphIndex::Merge()` logic.

- **Buffer Settings**: Merging uses `BuildBufferSettings_t` to manage memory allocation during the merge process [src/sphinx.cpp:139]().
- **MVA and String Merging**: Variable-length data is processed using specialized handlers to update offsets in the resulting `.spa` and `.spb` files.

**Sources:** [src/sphinx.cpp:139-142](), [src/sphinxint.h:226-230]()

---

## Stopword and Frequency Generation

The indexer can generate stopword lists using the `CSphStopwordBuilderDict` class [src/indexer.cpp:206]().

- **Frequency Tracking**: It uses `CSphMTFHash` (Move-To-Front Hash) to track word counts during the build [src/indexer.cpp:229]().
- **Saving**: The `Save()` function outputs the top $N$ words (controlled by `g_iTopStops`) to a text file [src/indexer.cpp:238]().
- **Frequency Output**: If `g_bBuildFreqs` is true, the occurrence count is included next to each word [src/indexer.cpp:262]().

**Sources:** [src/indexer.cpp:57-61](), [src/indexer.cpp:206-230](), [src/indexer.cpp:238-270]()

---

## Internal Constants and File Formats

The index files are identified by a magic header and a format version.

| Constant | Value | Description |
|----------|-------|-------------|
| `INDEX_MAGIC_HEADER` | `0x58485053` | "SPHX" magic bytes [src/sphinxint.h:37](). |
| `INDEX_FORMAT_VERSION` | `70` | Current keywords_v2 dictionary layout version [src/sphinxint.h:38](). |
| `DOCINFO_INDEX_FREQ` | `128` | Frequency of docinfo indexing blocks [src/sphinxint.h:224](). |

### File Structure Summary
- **`.sph`**: Header containing `CSphSchema` and index settings.
- **`.spi`**: Word dictionary.
- **`.spd`**: Compressed doclists.
- **`.spp`**: Hitlists containing word positions (`Hitpos_t`).
- **`.spa`**: Row-wise attribute storage.

**Sources:** [src/sphinxint.h:37-40](), [src/sphinxint.h:224-225](), [src/sphinx.h:47-49]()

---

# Page: Index Maintenance with indextool

# Index Maintenance with indextool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/GetRBitmap.cmake](cmake/GetRBitmap.cmake)
- [src/docidlookup.cpp](src/docidlookup.cpp)
- [src/docidlookup.h](src/docidlookup.h)
- [src/index_converter.cpp](src/index_converter.cpp)
- [src/indexcheck.cpp](src/indexcheck.cpp)
- [src/indexcheck.h](src/indexcheck.h)
- [src/indextool.cpp](src/indextool.cpp)
- [src/killlist.cpp](src/killlist.cpp)
- [src/killlist.h](src/killlist.h)
- [test/test_374/model.bin](test/test_374/model.bin)
- [test/test_374/test.xml](test/test_374/test.xml)
- [test/test_379/model.bin](test/test_379/model.bin)
- [test/test_379/test.xml](test/test_379/test.xml)
- [test/test_430/model.bin](test/test_430/model.bin)
- [test/test_430/test.xml](test/test_430/test.xml)
- [test/test_462/model.bin](test/test_462/model.bin)
- [test/test_462/test.xml](test/test_462/test.xml)

</details>



## Purpose and Scope

`indextool` is a dedicated command-line utility for inspecting, validating, and performing maintenance on Manticore Search index files. It operates directly on physical table files (plain indexes and RT disk chunks), often without requiring the `searchd` daemon to be running. This tool is critical for troubleshooting index corruption, dumping metadata for debugging, and performing format migrations using the `index_converter` logic.

**Sources:** [src/indextool.cpp:1-128](), [src/indexcheck.cpp:1-161]()

---

## Architecture and Core Components

`indextool` is implemented as a standalone utility that leverages the core Manticore indexing libraries. It shares classes with `searchd` and `indexer` to parse schemas (`CSphSchema`), tokenize text, and read various index file formats.

### System Component Mapping

The following diagram bridges the utility's high-level commands to the underlying C++ entities and file handlers.

Title: indextool Command to Code Entity Mapping
```mermaid
graph TD
    subgraph "indextool_Command_Space"
        ["--check"]
        ["--dumpheader / --dumpdict"]
        ["index_converter"]
        ["--morph"]
    end

    subgraph "Code_Entity_Space"
        CHECKER["DiskIndexChecker_c"]
        REPORTER["DebugCheckError_c"]
        CONVERTER["legacy::Index_t"]
        MORPH_PROC["ApplyMorphology()"]
        FILENAME["FilenameBuilder_c"]
    end

    subgraph "Storage_Space"
        SPH[".sph (Header)"]
        SPI[".spi (Dict)"]
        SPD[".spd (Doclists)"]
        SPA[".spa (Attributes)"]
    end

    ["--check"] --> CHECKER
    CHECKER --> REPORTER
    ["--dumpheader / --dumpdict"] --> SPH
    ["index_converter"] --> CONVERTER
    ["--morph"] --> MORPH_PROC
    
    CHECKER -.->|"validates"| SPH
    CHECKER -.->|"validates"| SPI
    CONVERTER -.->|"reads legacy"| SPH
    CONVERTER -.->|"writes new"| SPA
    
    FILENAME -.->|"resolves paths"| SPH
```

**Sources:** [src/indextool.cpp:56-104](), [src/indexcheck.cpp:48-61](), [src/index_converter.cpp:195-220]()

---

## Index Integrity Checking

The `--check` command is the primary diagnostic tool. It performs deep validation of the index data structures through the `DiskIndexChecker_c` class [src/indexcheck.h:48-61]().

### Validation Flow

When a check is initiated, the system instantiates a `DebugCheckError_c` reporter [src/indexcheck.cpp:66-73]() which tracks failures up to a hard threshold (default 100) to prevent log flooding [src/indexcheck.cpp:27-27]().

1.  **Header Validation**: Reads the `.sph` file to verify the `CSphSchema` and version.
2.  **Attribute Integrity**: `DebugCheck_Attributes` [src/indexcheck.cpp:203-255]() verifies that the `.spa` (row-wise) or columnar storage matches the expected row count and schema stride.
3.  **DocID Uniqueness**: If enabled via `--check-id-dups`, it uses a `roaring::Roaring64Map` to detect duplicate document IDs across the index [src/indexcheck.cpp:63-63](), [src/indexcheck.cpp:148-152]().
4.  **Kill List Consistency**: Validates the `.spk` files using `DeadRowMap_Disk_c` to ensure deleted rows point to valid offsets [src/killlist.h:56-79]().

### Implementation Details: Attribute Checking

The function `DebugCheck_Attributes` performs the following checks:
- Verifies that the first attribute is the Document ID (`SPH_ATTR_BIGINT`) [src/indexcheck.cpp:214-218]().
- Validates blob locators if the schema contains string or MVA attributes [src/indexcheck.cpp:223-241]().
- Calculates the expected file size based on `nRows * uStride` and compares it against the actual `.spa` file length [src/indexcheck.cpp:249-254]().

**Sources:** [src/indexcheck.cpp:27-106](), [src/indexcheck.cpp:203-255](), [src/killlist.h:56-79]()

---

## Index Format Conversion

The `index_converter.cpp` component handles the migration of indexes between different Manticore versions or formats (e.g., from legacy Sphinx formats to Manticore columnar storage).

### Key Structures and Data Flow

The converter uses a `legacy` namespace [src/index_converter.cpp:33-33]() to represent older structures while mapping them to modern `CSphColumnInfo` definitions.

| Class/Struct | Role |
| :--- | :--- |
| `legacy::Index_t` | Main container for the index being converted; holds file handles for doclists, hits, and attributes [src/index_converter.cpp:195-224](). |
| `legacy::IndexSettings_t` | Captures legacy settings like `m_eDocinfo` (inline vs extern) and `m_iSkiplistBlockSize` [src/index_converter.cpp:149-170](). |
| `legacy::Wordlist_t` | Handles the migration of the keyword dictionary, including infix blocks and checkpoints [src/index_converter.cpp:172-194](). |

Title: Legacy to Modern Format Migration Pipeline
```mermaid
graph LR
    subgraph "Input_Legacy"
        L_SPH["Legacy .sph"]
        L_SPA["Legacy .spa"]
        L_DICT["Legacy .spi"]
    end

    subgraph "Conversion_Logic"
        LEG_IDX["legacy::Index_t"]
        ATTR_BUILD["AttrIndex_Builder_c"]
        DICT_BUILD["Infix_Builder_c"]
    end

    subgraph "Output_Modern"
        M_SPH["Modern .sph"]
        M_MCL["Columnar Storage (.mcl)"]
    end

    L_SPH --> LEG_IDX
    L_SPA --> ATTR_BUILD
    L_DICT --> DICT_BUILD
    
    ATTR_BUILD --> M_MCL
    LEG_IDX --> M_SPH
```

**Sources:** [src/index_converter.cpp:33-53](), [src/index_converter.cpp:149-170](), [src/index_converter.cpp:195-224]()

---

## Metadata and Text Processing

`indextool` provides utility functions to simulate how `searchd` processes text or to extract internal structures.

### Morphology and Tokenization
The `ApplyMorphology` function [src/indextool.cpp:131-172]() allows developers to pipe text into `indextool` to see how the index's specific tokenizer and dictionary will stem the words.
- It clones the index tokenizer using `SPH_CLONE_INDEX` [src/indextool.cpp:147-147]().
- It iterates through tokens using `pTokenizer->GetToken()` [src/indextool.cpp:153-153]().
- It applies stemmers via `pDict->ApplyStemmers(sToken)` [src/indextool.cpp:156-156]().

### Document ID Lookup
For indexes with secondary indexes or specific filtering requirements, `indextool` can interact with the `DocidLookupWriter_c` and `LookupReader_c` classes. This is used to map `DocID_t` to internal `RowID_t` [src/docidlookup.h:19-23]().
- **Checkpoints**: Lookups are optimized using `DocidLookupCheckpoint_t` every 64 documents [src/docidlookup.h:43-43]() to allow binary searching within the lookup file via `FindCheckpoint()` [src/docidlookup.h:110-128]().

**Sources:** [src/indextool.cpp:131-172](), [src/docidlookup.h:19-53](), [src/docidlookup.h:56-100]()

---

## Maintenance Command Reference

| Command | Implementation Function / Class | Purpose |
| :--- | :--- | :--- |
| `--check` | `DiskIndexChecker_c::Check()` | Validates file integrity and structural consistency [src/indexcheck.h:60-60](). |
| `--buildidf` | `BuildIDF()` | Generates Inverse Document Frequency files from dictionary stats [src/indextool.cpp:257-262](). |
| `--fold` | `CharsetFold()` | Tests character case folding and normalization [src/indextool.cpp:175-245](). |
| `--morph` | `ApplyMorphology()` | Tests stemming and lemmatization for a specific index [src/indextool.cpp:131-172](). |
| `--htmlstrip` | `CSphHTMLStripper` | Validates HTML stripping logic and tag removal [src/indextool.cpp:107-128](). |

### IDF Building Implementation
The `BuildIDF` function [src/indextool.cpp:257-262]() is optimized for memory efficiency. It leverages the fact that text dictionaries are ordered alphabetically to merge duplicates and calculate global frequencies without a massive hash map, reducing memory overhead by ~2x compared to naive implementations [src/indextool.cpp:259-261]().

**Sources:** [src/indextool.cpp:107-128](), [src/indextool.cpp:175-245](), [src/indextool.cpp:257-262](), [src/indexcheck.h:48-61]()

---

# Page: High Availability and Distribution

# High Availability and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/accumulator.cpp](src/accumulator.cpp)
- [src/accumulator.h](src/accumulator.h)
- [src/client_task_info.cpp](src/client_task_info.cpp)
- [src/client_task_info.h](src/client_task_info.h)
- [src/daemon/minimize_aggr_result.cpp](src/daemon/minimize_aggr_result.cpp)
- [src/mini_timer.cpp](src/mini_timer.cpp)
- [src/mini_timer.h](src/mini_timer.h)
- [src/net_action_accept.cpp](src/net_action_accept.cpp)
- [src/netreceive_api.cpp](src/netreceive_api.cpp)
- [src/netreceive_api.h](src/netreceive_api.h)
- [src/netreceive_http.cpp](src/netreceive_http.cpp)
- [src/netreceive_http.h](src/netreceive_http.h)
- [src/netreceive_ql.cpp](src/netreceive_ql.cpp)
- [src/netreceive_ql.h](src/netreceive_ql.h)
- [src/networking_daemon.cpp](src/networking_daemon.cpp)
- [src/networking_daemon.h](src/networking_daemon.h)
- [src/searchdaemon.cpp](src/searchdaemon.cpp)
- [src/searchdaemon.h](src/searchdaemon.h)
- [src/searchdfields.cpp](src/searchdfields.cpp)
- [src/searchdha.cpp](src/searchdha.cpp)
- [src/searchdha.h](src/searchdha.h)
- [src/searchdhttp.cpp](src/searchdhttp.cpp)
- [src/searchdreplication.cpp](src/searchdreplication.cpp)
- [src/searchdreplication.h](src/searchdreplication.h)
- [src/searchdtask.cpp](src/searchdtask.cpp)
- [src/searchdtask.h](src/searchdtask.h)
- [src/task_info.cpp](src/task_info.cpp)
- [src/task_info.h](src/task_info.h)

</details>



This page provides a high-level overview of the mechanisms Manticore Search uses for clustering, replication, distributed search, and fault tolerance. Manticore employs a multi-master replication architecture powered by the Galera library, alongside a sophisticated distributed search system for horizontal scaling.

## Architecture Overview

Manticore Search high availability is built on two primary pillars:
1.  **Synchronous Replication**: Using the Galera library to ensure data consistency across multiple nodes in a cluster.
2.  **Distributed Search**: Using "agents" to parallelize queries across multiple physical servers or local shards.

### Component Interaction Diagram

The following diagram illustrates how the replication logic (`ReplicationCluster_t`) interacts with the networking layer and the underlying Galera provider.

```mermaid
graph TD
    subgraph "searchd process"
        API["SQL/HTTP/Binary Handlers"]
        Dist["MultiAgentDesc_c (Distributed)"]
        Repl["ReplicationCluster_t"]
        Binlog["ClusterBinlogData_c"]
        Monitor["CommitMonitor_c"]
    end

    subgraph "External/Library"
        Galera["Wsrep::Provider_i (Galera)"]
        Remote["Remote Agents/Nodes"]
    end

    API --> Dist
    API --> Repl
    Repl --> Galera
    Repl --> Binlog
    Repl --> Monitor
    Dist --> Remote
    Galera <--> Remote
```

Sources:
- [src/searchdreplication.cpp:67-75]()
- [src/searchdha.h:68-74]()
- [src/searchdaemon.h:188-198]()

## Replication with Galera

Manticore uses virtually synchronous replication. Every write operation (INSERT, REPLACE, DELETE, UPDATE) is replicated to all nodes in the cluster before being committed locally.

*   **Writeset Replication**: Changes are bundled into "writesets" and broadcast via the `Wsrep::Provider_i` interface [src/searchdreplication.cpp:71-72]().
*   **State Machine**: The `ReplicationCluster_t` class manages node states such as `SYNCED` and `DONOR` [src/searchdreplication.cpp:58-61]() and provides methods to wait for specific cluster states [src/searchdreplication.cpp:118-120]().
*   **State Snapshot Transfer (SST)**: When a new node joins, it receives a full data copy from a donor node via the `DonateSST` callback [src/searchdreplication.cpp:210-210]().

For details, see [Replication with Galera](#5.1).

## Cluster Management

Clusters in Manticore are dynamic entities defined by a name and a set of participating nodes.

*   **Configuration**: Clusters and their member tables are tracked in `ClusterDesc_t` [src/searchdreplication.cpp:102-112]().
*   **Node Discovery**: Nodes communicate using a `gcomm://` prefix to establish group communication [src/searchdreplication.cpp:51-51]().
*   **Dynamic Operations**: The system handles user requests for joining clusters and updates group views via `ChangeView` [src/searchdreplication.cpp:205-205]().

For details, see [Cluster Management](#5.2).

## Distributed Search and Agent Selection

Distributed search allows a single query to be executed across multiple "agents" (remote nodes or local tables).

*   **HA Strategies**: When multiple mirrors of a shard exist, Manticore uses strategies like `HA_RANDOM`, `HA_ROUNDROBIN`, `HA_AVOIDDEAD`, and `HA_AVOIDERRORS` to select the best agent [src/searchdha.h:102-110]().
*   **Health Tracking**: `HostDashboard_t` maintains real-time metrics on agent performance, such as query timeouts, connection failures, and network errors [src/searchdha.h:78-90]().
*   **Connection Pooling**: To reduce latency, `PersistentConnectionsPool_c` manages a pool of reusable sockets for remote agents [src/searchdha.cpp:155-160]().

For details, see [Distributed Search and Agent Selection](#5.3).

## Table Sharding

Manticore supports horizontal data partitioning across multiple nodes or local tables.

*   **Shard Table Type**: Tables can be defined with `type = shard` to enable automatic distribution [src/searchdaemon.cpp:275-275]().
*   **Remote Fetching**: The system utilizes `SEARCHD_COMMAND_GETFIELD` to retrieve specific document data from remote shards during query finalization [src/searchdfields.cpp:192-202]().

For details, see [Table Sharding](#5.4).

## Backup and Recovery

Fault tolerance is complemented by mechanisms to protect against data loss and facilitate recovery.

*   **Replication Binlog**: The `ClusterBinlogData_c` structure helps track replication progress and recovery points [src/searchdreplication.cpp:67-67]().
*   **SST Monitoring**: During cluster synchronization, the `SstProgress_i` interface tracks the status of data transfers [src/searchdreplication.cpp:95-95]().
*   **Error Reporting**: The cluster logic captures and reports errors during replication operations through a thread-safe `m_sError` builder [src/searchdreplication.cpp:92-93]().

For details, see [Backup and Recovery](#5.5).

## Code Entity Mapping

This diagram maps high-level HA concepts to the specific C++ classes and files that implement them.

```mermaid
classDiagram
    class "Replication Logic" {
        ReplicationCluster_t
        searchdreplication.cpp
    }
    class "Distributed HA" {
        HostDashboard_t
        PersistentConnectionsPool_c
        searchdha.cpp
    }
    class "Remote Data Fetching" {
        RemoteFieldsAnswer_t
        GetFieldRequestBuilder_t
        searchdfields.cpp
    }
    class "Network Loop" {
        CSphNetLoop
        networking_daemon.cpp
    }

    "Replication Logic" -- "Network Loop" : uses for I/O
    "Distributed HA" -- "Network Loop" : registers actions
    "Remote Data Fetching" -- "Distributed HA" : provides metrics to
```

Sources:
- [src/searchdreplication.cpp:67-112]()
- [src/searchdha.cpp:80-90]()
- [src/searchdfields.cpp:51-66]()
- [src/networking_daemon.cpp:108-111]()

---

# Page: Replication with Galera

# Replication with Galera

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/GetGALERA.cmake](cmake/GetGALERA.cmake)
- [cmake/galera-imported.cmake.in](cmake/galera-imported.cmake.in)
- [cmake/galera-package.cmake.in](cmake/galera-package.cmake.in)
- [galera_packaging/CommonDeb.cmake](galera_packaging/CommonDeb.cmake)
- [galera_packaging/CommonRpm.cmake](galera_packaging/CommonRpm.cmake)
- [galera_packaging/README.md](galera_packaging/README.md)
- [galera_packaging/build_bionic.cmake](galera_packaging/build_bionic.cmake)
- [galera_packaging/build_bookworm.cmake](galera_packaging/build_bookworm.cmake)
- [galera_packaging/build_bullseye.cmake](galera_packaging/build_bullseye.cmake)
- [galera_packaging/build_buster.cmake](galera_packaging/build_buster.cmake)
- [galera_packaging/build_focal.cmake](galera_packaging/build_focal.cmake)
- [galera_packaging/build_jammy.cmake](galera_packaging/build_jammy.cmake)
- [galera_packaging/packaging.cmake](galera_packaging/packaging.cmake)
- [src/accumulator.cpp](src/accumulator.cpp)
- [src/accumulator.h](src/accumulator.h)
- [src/client_task_info.cpp](src/client_task_info.cpp)
- [src/client_task_info.h](src/client_task_info.h)
- [src/net_action_accept.cpp](src/net_action_accept.cpp)
- [src/netreceive_api.cpp](src/netreceive_api.cpp)
- [src/netreceive_api.h](src/netreceive_api.h)
- [src/netreceive_http.cpp](src/netreceive_http.cpp)
- [src/netreceive_http.h](src/netreceive_http.h)
- [src/netreceive_ql.cpp](src/netreceive_ql.cpp)
- [src/netreceive_ql.h](src/netreceive_ql.h)
- [src/networking_daemon.cpp](src/networking_daemon.cpp)
- [src/networking_daemon.h](src/networking_daemon.h)
- [src/replication/api_command_cluster.cpp](src/replication/api_command_cluster.cpp)
- [src/replication/api_command_cluster.h](src/replication/api_command_cluster.h)
- [src/replication/cluster_commands.h](src/replication/cluster_commands.h)
- [src/replication/cluster_delete.cpp](src/replication/cluster_delete.cpp)
- [src/replication/cluster_get_nodes.cpp](src/replication/cluster_get_nodes.cpp)
- [src/replication/cluster_get_nodes.h](src/replication/cluster_get_nodes.h)
- [src/replication/cluster_synced.cpp](src/replication/cluster_synced.cpp)
- [src/replication/cluster_synced.h](src/replication/cluster_synced.h)
- [src/replication/cluster_update_nodes.cpp](src/replication/cluster_update_nodes.cpp)
- [src/replication/common.h](src/replication/common.h)
- [src/replication/configuration.cpp](src/replication/configuration.cpp)
- [src/replication/configuration.h](src/replication/configuration.h)
- [src/replication/grastate.cpp](src/replication/grastate.cpp)
- [src/replication/grastate.h](src/replication/grastate.h)
- [src/replication/nodes.cpp](src/replication/nodes.cpp)
- [src/replication/nodes.h](src/replication/nodes.h)
- [src/replication/replicate_index.cpp](src/replication/replicate_index.cpp)
- [src/searchdaemon.cpp](src/searchdaemon.cpp)
- [src/searchdaemon.h](src/searchdaemon.h)
- [src/searchdconfig.cpp](src/searchdconfig.cpp)
- [src/searchdconfig.h](src/searchdconfig.h)
- [src/searchdhttp.cpp](src/searchdhttp.cpp)
- [src/searchdreplication.cpp](src/searchdreplication.cpp)
- [src/searchdreplication.h](src/searchdreplication.h)
- [src/task_info.cpp](src/task_info.cpp)
- [src/task_info.h](src/task_info.h)
- [test/clt-tests/bugs/4432-preserve-non-self-only-startup-failure.rec](test/clt-tests/bugs/4432-preserve-non-self-only-startup-failure.rec)
- [test/clt-tests/bugs/4432-self-only-cluster-startup-recovery.rec](test/clt-tests/bugs/4432-self-only-cluster-startup-recovery.rec)

</details>



This page describes the internal architecture of Manticore Search's replication system, specifically focusing on the integration with the Galera library (wsrep API). It covers the core components, data flow, and the state machine that manages cluster consistency.

## Overview

Manticore Search utilizes the Galera library to provide virtually synchronous multi-master replication. This integration allows multiple Manticore nodes to behave as a single cohesive cluster, ensuring that write operations (INSERT, REPLACE, UPDATE, DELETE) and schema changes (ALTER) are consistently applied across all participating members.

The replication logic is primarily contained within the `src/replication/` directory and managed by the `ReplicationCluster_t` class in `src/searchdreplication.cpp`.

Sources: [src/searchdreplication.cpp:1-50](), [src/searchdreplication.h:1-15]()

## Core Architecture and Code Entities

The replication system bridges high-level Manticore commands with the low-level Galera replication provider via the `Wsrep` C++ wrapper.

### Component Relationship Diagram

```mermaid
graph TD
    subgraph "Searchd Core"
        SQL["searchdsql.cpp / ddl.y"]
        RtAccum["RtAccum_t (accumulator.cpp)"]
    end

    subgraph "Replication Layer (src/replication/)"
        RCluster["ReplicationCluster_t (searchdreplication.cpp)"]
        RCommand["ReplicationCommand_t (accumulator.h)"]
        CommitMon["CommitMonitor_c (commit_monitor.h)"]
        Provider["Wsrep::Provider_i (wsrep_cxx.h)"]
    end

    subgraph "State Management"
        NodeState["ClusterState_e (common.h)"]
        GraState["GraState_t (grastate.h)"]
    end

    SQL -->|Captures Write| RtAccum
    RtAccum -->|Trigger| RCluster
    RCluster -->|m_pProvider->replicate()| Provider
    Provider -->|Callback| CommitMon
    CommitMon -->|Notify| RCluster
    RCluster -->|Update| NodeState
    RCluster -->|Persist| GraState
```

### Key Classes and Roles

| Class | File | Responsibility |
| :--- | :--- | :--- |
| `ReplicationCluster_t` | [src/searchdreplication.cpp:67-214]() | Main controller for a cluster instance. Implements `Wsrep::Cluster_i` callbacks. |
| `Wsrep::Provider_i` | [src/replication/wsrep_cxx.h:23-23]() | Abstract interface for the Galera replication provider (dynamically loaded). |
| `CommitMonitor_c` | [src/replication/commit_monitor.h:27-27]() | Tracks transaction sequence numbers (seqno) and manages commit wait queues. |
| `ClusterBinlogData_c` | [src/replication/cluster_binlog.h:38-38]() | Manages the replication-specific binary log for state recovery. |
| `SstProgress_i` | [src/replication/cluster_sst_progress.h:39-39]() | Interface for tracking State Snapshot Transfer (SST) progress. |
| `RtAccum_t` | [src/accumulator.cpp:30-38]() | Buffers RT index changes before replication via `ReplicationCommand_t`. |

Sources: [src/searchdreplication.cpp:67-112](), [src/replication/common.h:24-40](), [src/replication/commit_monitor.h:27-50](), [src/accumulator.cpp:21-38]()

## Cluster State Machine

Manticore nodes transition through several states defined in the `ClusterState_e` enumeration. These states are synchronized with Galera's view of the cluster.

### State Transition Diagram

```mermaid
stateDiagram-v2
    [*] --> OFF: Initial
    OFF --> JOINING: ClusterJoin() / ClusterCreate()
    JOINING --> SST: DonateSST() Callback
    SST --> JOINED: SST Complete
    JOINED --> SYNCED: SetSynced() Callback
    SYNCED --> DONOR: Providing SST to peer
    DONOR --> SYNCED: Transfer Finished
    SYNCED --> OFF: DisconnectAndDeleteProvider()
    
    note right of SYNCED: Node is Primary and Healthy
```

### Node States (`ClusterState_e`)
- `OFF`: Node is not part of any cluster.
- `JOINING`: Node is attempting to connect to the `gcomm://` address [src/searchdreplication.cpp:51]().
- `SST`: Node is receiving or sending a full State Snapshot Transfer.
- `JOINED`: Node has joined the cluster but is not yet synchronized.
- `SYNCED`: Node is fully synchronized and ready for writes.
- `DONOR`: Node is currently sending data to a joining peer via `DonateSST()` [src/searchdreplication.cpp:210]().

Sources: [src/replication/common.h:42-55](), [src/searchdreplication.cpp:58-62](), [src/searchdreplication.cpp:115-118](), [src/searchdreplication.cpp:205-210]()

## Write Replication Flow

When a write operation occurs (e.g., via `SQLServe` in [src/net_action_accept.cpp:120]()), it must be certified by the cluster before being committed locally.

### Replication Sequence

```mermaid
sequenceDiagram
    participant Client
    participant Searchd as ReplicationCluster_t
    participant Galera as Wsrep::Provider_i
    participant Peer as Cluster Peer

    Client->>Searchd: RT Index Write (INSERT/UPDATE)
    Searchd->>Searchd: m_tReplicationMutex.lock()
    Searchd->>Galera: replicate(writeset)
    Galera-->>Peer: Network Replication / Certification
    Peer-->>Galera: Certification Success
    Galera->>Searchd: SetSynced() / on_commit_cb
    Searchd->>Searchd: CommitMonitor.Notify(seqno)
    Searchd->>Client: OK (Transaction Committed)
```

### Key Functions in Replication Flow
1. **`RtAccum_t::AddCommand`**: Captures the replication command type (`ReplCmd_e`) and index name [src/accumulator.cpp:30-38]().
2. **`ReplicationCluster_t::SetSynced`**: Callback from the wsrep provider when a node is fully caught up [src/searchdreplication.cpp:208]().
3. **`ReplicationCluster_t::OnRecvStarted`**: Triggered when the node starts receiving replication data [src/searchdreplication.cpp:212]().

Sources: [src/searchdreplication.cpp:70-75](), [src/accumulator.cpp:21-38](), [src/searchdreplication.cpp:208-212]()

## State Snapshot Transfer (SST)

SST is the process of transferring the entire data state from a **Donor** to a **Joiner**.

1. **Trigger**: When a node joins with an incompatible state, Galera triggers `DonateSST(sJoiner, pStateID, bBypass)` [src/searchdreplication.cpp:210]().
2. **Process**:
   - The Donor identifies cluster indexes via `GetIndexes()` [src/searchdreplication.cpp:140]().
   - It snapshots the current state, including the `grastate.dat` managed by `GraState_t` [src/replication/grastate.cpp:15-30]().
   - It transfers files to the joiner.
3. **Progress Tracking**: `m_pSstProgress` tracks the transfer, initialized in the constructor [src/searchdreplication.cpp:111]().

Sources: [src/searchdreplication.cpp:140-147](), [src/searchdreplication.cpp:210-211](), [src/replication/grastate.cpp:10-40]()

## Cluster Management Operations

### Initialization and Startup
During `searchd` startup, `ReplicationCluster_t::Init()` [src/searchdreplication.cpp:124]() is called. It loads cluster descriptors (`ClusterDesc_t`) from the configuration [src/searchdconfig.cpp:184-221]().

Sources: [src/searchdreplication.cpp:102-113](), [src/searchdconfig.cpp:184-221]()

### Dynamic Operations
- **`Connect(BOOTSTRAP_E)`**: Connects to the cluster, optionally bootstrapping as the primary component [src/searchdreplication.cpp:125]().
- **`UpdateGroupView`**: Updates the internal list of nodes (`m_dViewNodes`) when membership changes [src/searchdreplication.cpp:130]().
- **`DisconnectAndDeleteProvider`**: Gracefully leaves the cluster and cleans up the Galera provider [src/searchdreplication.cpp:127]().

Sources: [src/searchdreplication.cpp:125-133](), [src/searchdreplication.h:50-70]()

## Monitoring and Debugging

Replication status is exposed via `ShowStatus(VectorLike& dOut)` [src/searchdreplication.cpp:171](), which populates fields like `wsrep_local_state_comment` and `wsrep_cluster_size`.

### Important Status Variables
- `m_eStatus`: Current `Wsrep::ViewStatus_e` [src/searchdreplication.cpp:87]().
- `m_iSize`: Number of nodes in the current view [src/searchdreplication.cpp:88]().
- `m_iIdx`: Local node's index within the cluster view [src/searchdreplication.cpp:89]().

Sources: [src/searchdreplication.cpp:85-90](), [src/searchdreplication.cpp:171-171]()

### Debugging Tools
- **`MANTICORE_LOG_RPL_TNX`**: Environment variable to enable verbose logging of replicating transactions [src/searchdreplication.cpp:54]().
- **`g_sDebugOptions`**: Default Galera options including `cert.log_conflicts=yes` [src/searchdreplication.cpp:49]().

Sources: [src/searchdreplication.cpp:49-55]()

---

# Page: Cluster Management

# Cluster Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [manual/chinese/Creating_a_cluster/Setting_up_replication/Cluster_recovery.md](manual/chinese/Creating_a_cluster/Setting_up_replication/Cluster_recovery.md)
- [manual/chinese/Creating_a_cluster/Setting_up_replication/Managing_replication_nodes.md](manual/chinese/Creating_a_cluster/Setting_up_replication/Managing_replication_nodes.md)
- [manual/chinese/Creating_a_cluster/Setting_up_replication/Replication_cluster_status.md](manual/chinese/Creating_a_cluster/Setting_up_replication/Replication_cluster_status.md)
- [manual/chinese/Creating_a_cluster/Setting_up_replication/Restarting_a_cluster.md](manual/chinese/Creating_a_cluster/Setting_up_replication/Restarting_a_cluster.md)
- [manual/chinese/Searching/Conversational_search.md](manual/chinese/Searching/Conversational_search.md)
- [manual/english/Creating_a_cluster/Setting_up_replication/Cluster_recovery.md](manual/english/Creating_a_cluster/Setting_up_replication/Cluster_recovery.md)
- [manual/english/Creating_a_cluster/Setting_up_replication/Managing_replication_nodes.md](manual/english/Creating_a_cluster/Setting_up_replication/Managing_replication_nodes.md)
- [manual/english/Creating_a_cluster/Setting_up_replication/Replication_cluster_status.md](manual/english/Creating_a_cluster/Setting_up_replication/Replication_cluster_status.md)
- [manual/english/Creating_a_cluster/Setting_up_replication/Restarting_a_cluster.md](manual/english/Creating_a_cluster/Setting_up_replication/Restarting_a_cluster.md)
- [manual/russian/Creating_a_cluster/Setting_up_replication/Cluster_recovery.md](manual/russian/Creating_a_cluster/Setting_up_replication/Cluster_recovery.md)
- [manual/russian/Creating_a_cluster/Setting_up_replication/Managing_replication_nodes.md](manual/russian/Creating_a_cluster/Setting_up_replication/Managing_replication_nodes.md)
- [manual/russian/Creating_a_cluster/Setting_up_replication/Replication_cluster_status.md](manual/russian/Creating_a_cluster/Setting_up_replication/Replication_cluster_status.md)
- [manual/russian/Creating_a_cluster/Setting_up_replication/Restarting_a_cluster.md](manual/russian/Creating_a_cluster/Setting_up_replication/Restarting_a_cluster.md)
- [manual/russian/Searching/Conversational_search.md](manual/russian/Searching/Conversational_search.md)
- [src/replication/api_command_cluster.cpp](src/replication/api_command_cluster.cpp)
- [src/replication/api_command_cluster.h](src/replication/api_command_cluster.h)
- [src/replication/cluster_commands.h](src/replication/cluster_commands.h)
- [src/replication/cluster_delete.cpp](src/replication/cluster_delete.cpp)
- [src/replication/cluster_get_nodes.cpp](src/replication/cluster_get_nodes.cpp)
- [src/replication/cluster_get_nodes.h](src/replication/cluster_get_nodes.h)
- [src/replication/cluster_synced.cpp](src/replication/cluster_synced.cpp)
- [src/replication/cluster_synced.h](src/replication/cluster_synced.h)
- [src/replication/cluster_update_nodes.cpp](src/replication/cluster_update_nodes.cpp)
- [src/replication/common.h](src/replication/common.h)
- [src/replication/configuration.cpp](src/replication/configuration.cpp)
- [src/replication/configuration.h](src/replication/configuration.h)
- [src/replication/grastate.cpp](src/replication/grastate.cpp)
- [src/replication/grastate.h](src/replication/grastate.h)
- [src/replication/nodes.cpp](src/replication/nodes.cpp)
- [src/replication/nodes.h](src/replication/nodes.h)
- [src/replication/replicate_index.cpp](src/replication/replicate_index.cpp)
- [src/searchdconfig.cpp](src/searchdconfig.cpp)
- [src/searchdconfig.h](src/searchdconfig.h)
- [test/clt-tests/bugs/4432-preserve-non-self-only-startup-failure.rec](test/clt-tests/bugs/4432-preserve-non-self-only-startup-failure.rec)
- [test/clt-tests/bugs/4432-self-only-cluster-startup-recovery.rec](test/clt-tests/bugs/4432-self-only-cluster-startup-recovery.rec)

</details>



## Purpose and Scope

This document covers cluster management operations in Manticore Search, including cluster creation, node joining/leaving, bootstrapping, and cluster-wide administrative operations. These tasks define the cluster topology and manage the lifecycle of nodes within a replicated environment. For the underlying replication mechanics and Galera integration, see [Replication with Galera (5.1)](/5.1). For query distribution across nodes, see [Distributed Search and Agent Selection (5.3)](/5.3).

---

## Cluster Storage and Configuration

Clusters are managed via persistent descriptors and a global registry. The daemon tracks cluster definitions in the internal configuration, allowing for "configless" operation where the topology is stored in `manticore.json` rather than a static `.conf` file.

### Global Cluster Registry

```mermaid
graph TB
    subgraph "Global State [src/searchdconfig.cpp]"
        CfgClusters["g_dCfgClusters<br/>(CSphVector&lt;ClusterDesc_t&gt;)"]
        CfgIndexes["g_dCfgIndexes<br/>(CSphVector&lt;IndexDesc_t&gt;)"]
        CfgLock["g_tCfgIndexesLock<br/>(RWLock_c)"]
    end
    
    subgraph "Cluster Lookup API [src/searchdconfig.cpp]"
        GetClustersInt["GetClustersInt()"]
        IsConfigless["IsConfigless()"]
    end
    
    subgraph "Cluster Descriptor [src/searchdconfig.h]"
        ClusterDesc["ClusterDesc_t"]
        CName["m_sName (CSphString)"]
        CNodes["m_dClusterNodes (StrVec_t)"]
        COpts["m_tOptions (ClusterOptions_t)"]
        CIdxs["m_hIndexes (StringSet)"]
    end
    
    CfgClusters -->|"contains"| ClusterDesc
    CfgIndexes -->|"protected by"| CfgLock
    GetClustersInt -->|"returns"| CfgClusters
    
    ClusterDesc --> CName
    ClusterDesc --> CNodes
    ClusterDesc --> COpts
    ClusterDesc --> CIdxs
```

**Sources:** [src/searchdconfig.cpp:27-35](), [src/searchdconfig.cpp:69-72](), [src/searchdconfig.h:40-53]()

### Cluster Descriptors (`ClusterDesc_t`)

The `ClusterDesc_t` structure is the primary data structure for persisting cluster metadata. It is serialized to and from BSON/JSON for storage in the daemon's internal state.

| Component | Code Entity | Purpose |
|-----------|-------------|---------|
| **Name** | `m_sName` | Unique identifier for the cluster. |
| **Path** | `m_sPath` | Path relative to `data_dir` for cluster-specific files. |
| **Nodes** | `m_dClusterNodes` | List of `address:API_port` strings for members. |
| **Options** | `m_tOptions` | Galera provider options stored as key-value pairs in `SmallStringHash_T`. |
| **Epoch** | `m_iClusterEpoch` | Counter used to track configuration versions. |
| **Indexes** | `m_hIndexes` | Set of table names associated with this cluster. |

**Sources:** [src/searchdconfig.h:30-53](), [src/searchdconfig.cpp:184-221]()

---

## Cluster Creation and API Commands

Administrative operations are transmitted between nodes using the `SEARCHD_COMMAND_CLUSTER` binary protocol.

### Cluster Command API (`E_CLUSTER`)

The `E_CLUSTER` enumeration defines the sub-commands available for cluster management. These are handled by `HandleAPICommandCluster` which dispatches to specific receiver functions.

| Command | Code Constant | Description |
|---------|---------------|-------------|
| **FILE_RESERVE** | `E_CLUSTER::FILE_RESERVE` | Prepares a joiner node to receive index files by verifying space and signatures. |
| **FILE_SEND** | `E_CLUSTER::FILE_SEND` | The actual transmission of index data chunks. |
| **INDEX_ADD_LOCAL** | `E_CLUSTER::INDEX_ADD_LOCAL` | Finalizes index transfer by loading the index on the remote node. |
| **GET_NODES** | `E_CLUSTER::GET_NODES` | Requests the current view of nodes from a peer. |
| **GET_NODE_STATE** | `E_CLUSTER::GET_NODE_STATE` | Retrieves the internal state (Synced, Donor, etc.) of a node. |

**Sources:** [src/replication/api_command_cluster.h:25-42](), [src/replication/api_command_cluster.cpp:107-199]()

### Command Flow Logic

```mermaid
graph TD
    Client["SQL: CREATE/JOIN CLUSTER"] --> Dispatch["HandleAPICommandCluster() [src/replication/api_command_cluster.cpp]"]
    Dispatch --> CmdCheck["CheckCommandVersion()"]
    CmdCheck --> PermCheck["ApiCheckClusterPerms()"]
    
    subgraph "Command Handlers"
        PermCheck -->|"GET_NODES"| RecvNodes["ReceiveClusterGetNodes()"]
        PermCheck -->|"FILE_RESERVE"| RecvRes["ReceiveClusterFileReserve()"]
        PermCheck -->|"INDEX_ADD_LOCAL"| RecvAdd["ReceiveClusterIndexAddLocal()"]
    end
    
    RecvNodes --> ClusterAll["ClusterGetAllNodes()"]
    ClusterAll --> BuildReply["ClusterGetNodes_c::BuildReply()"]
```

**Sources:** [src/replication/api_command_cluster.cpp:107-185](), [src/replication/cluster_get_nodes.cpp:100-108]()

---

## Bootstrapping and Node Joining

### Self-Bootstrapping
When a cluster is initialized or restarted after a full shutdown, the `m_bSelfBootstrapOnStartup` flag in `ClusterDesc_t` determines if the node should attempt to form a new primary component if no peers are found.

**Sources:** [src/searchdconfig.h:48](), [src/searchdconfig.cpp:216]()

### Joining Sequence and SST Progress
Joining a cluster triggers a State Snapshot Transfer (SST). Manticore tracks this via `SstProgress_i` and the `E_CLUSTER::UPDATE_SST_PROGRESS` command.

1. **AWAIT_NODES_SYNC**: Waiting for cluster view stabilization.
2. **CALC_SHA1**: Calculating checksums of local index files on the donor.
3. **RESERVE_FILES**: Donor calls `FILE_RESERVE` on the joiner.
4. **SEND_FILES**: Donor calls `FILE_SEND` to transmit chunks.
5. **ACTIVATE_TABLE**: Donor calls `INDEX_ADD_LOCAL` to finalize.

**Sources:** [src/replication/replicate_index.cpp:75-90](), [src/replication/replicate_index.cpp:150-189](), [manual/english/Creating_a_cluster/Setting_up_replication/Replication_cluster_status.md:24-37]()

---

## Node and View Management

Manticore tracks the cluster topology through two primary lists:
- **nodes_set**: The list of nodes defined during cluster creation or via `ALTER CLUSTER UPDATE`.
- **nodes_view**: The actual, live list of nodes currently visible to the Galera provider.

### Remote Node Discovery
The function `QueryNodeListFromRemotes` is used to synchronize the membership list by querying peers using the `GET_NODES` API command.

```cpp
// src/replication/cluster_get_nodes.cpp:63
StrVec_t QueryNodeListFromRemotes ( const VecTraits_T<CSphString>& dClusterNodes, const CSphString& sCluster, const CSphString & sUser )
{
    // Creates agents for all nodes in dClusterNodes
    // Sends E_CLUSTER::GET_NODES
    // Merges results into a single unique list
}
```

**Sources:** [src/replication/cluster_get_nodes.cpp:63-97](), [manual/english/Creating_a_cluster/Setting_up_replication/Replication_cluster_status.md:13-14]()

---

## Replication Timeouts and Retries

Cluster management operations utilize specific timeout settings defined in `ReplicationSetTimeouts`. Replication requests are typically long-running, so `ReplicationTimeoutQuery` defaults to at least 2 minutes.

| Timeout Type | Function | Default/Logic |
|--------------|----------|---------------|
| **Connect** | `ReplicationTimeoutConnect()` | Configurable via `replication_connect_timeout`. |
| **Query** | `ReplicationTimeoutQuery()` | `Max(g_iReplQueryTimeoutMs, 120000)` (2 mins). |
| **Any Node** | `ReplicationTimeoutAnyNode()` | Shorter timeout for quick node status checks. |

**Sources:** [src/replication/api_command_cluster.cpp:210-234]()

---

## Status and Monitoring

The `SHOW STATUS` command (handled via `ReceiveClusterGetState`) provides detailed visibility into the cluster's health.

| Metric | Code/Status Variable | Description |
|--------|----------------------|-------------|
| **Node State** | `cluster_post_node_state` | `closed`, `destroyed`, `joining`, `donor`, `synced`. |
| **Component Status**| `cluster_post_status` | `primary`, `non_primary`, `disconnected`, `recovery-required`. |
| **SST Progress** | `cluster_post_sst_total` | Overall progress percentage (0-100) of the data sync. |
| **Cluster Epoch** | `m_iClusterEpoch` | Current configuration version ID. |

**Sources:** [manual/english/Creating_a_cluster/Setting_up_replication/Replication_cluster_status.md:7-22](), [src/replication/cluster_get_nodes.cpp:181-188]()

---

# Page: Distributed Search and Agent Selection

# Distributed Search and Agent Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/daemon/minimize_aggr_result.cpp](src/daemon/minimize_aggr_result.cpp)
- [src/mini_timer.cpp](src/mini_timer.cpp)
- [src/mini_timer.h](src/mini_timer.h)
- [src/searchdfields.cpp](src/searchdfields.cpp)
- [src/searchdha.cpp](src/searchdha.cpp)
- [src/searchdha.h](src/searchdha.h)
- [src/searchdtask.cpp](src/searchdtask.cpp)
- [src/searchdtask.h](src/searchdtask.h)

</details>



## Purpose and Scope

This document describes Manticore Search's distributed query execution and agent selection mechanisms. It covers how the system routes queries to remote agents (mirror hosts serving the same index), selects optimal agents based on health metrics and configured strategies, manages persistent connections, and merges distributed results. It primarily focuses on the implementation within `src/searchdha.cpp`, `src/searchdha.h`, and distributed result handling in `src/searchdfields.cpp`.

For information about cluster replication and data synchronization, see [Replication with Galera](5.1). For cluster management operations, see [Cluster Management](5.2).

---

## Overview

Distributed search in Manticore allows a single logical index to be physically distributed across multiple remote `searchd` instances (called **agents**). A client query to a distributed index is executed by:

1.  Selecting one or more remote agents based on the configured HA strategy.
2.  Dispatching the query to selected agents via persistent or new connections.
3.  Collecting and parsing results from multiple agents using `ReplyParser_i`.
4.  Tracking metrics for adaptive agent selection via `HostDashboard_t`.

The system maintains a global agent registry with health dashboards, connection pools, and retry logic to ensure high availability and optimal performance.

**Sources:** [src/searchdha.h:13-64](), [src/searchdha.cpp:12-46]()

---

## Core Components

### MultiAgentDesc_c: Agent Pool Manager

```mermaid
graph TB
    DistIndex["DistributedIndex_t<br/>Logical distributed index"]
    MultiAgent["MultiAgentDesc_c<br/>Agent pool manager"]
    Agent1["AgentDesc_t 0<br/>Host:Port + Indexes"]
    Agent2["AgentDesc_t 1<br/>Host:Port + Indexes"]
    AgentN["AgentDesc_t N<br/>Host:Port + Indexes"]
    
    Dashboard1["HostDashboard_t<br/>Metrics & health"]
    Dashboard2["HostDashboard_t<br/>Metrics & health"]
    DashboardN["HostDashboard_t<br/>Metrics & health"]
    
    GlobalHash["g_MultiAgents()<br/>GlobalMultiAgents_t<br/>ReadOnlyAgentsHash_t"]
    
    DistIndex -->|"m_dAgents"| MultiAgent
    MultiAgent -->|"CSphFixedVector"| Agent1
    MultiAgent -->|"CSphFixedVector"| Agent2
    MultiAgent -->|"CSphFixedVector"| AgentN
    
    Agent1 -->|"m_pDash"| Dashboard1
    Agent2 -->|"m_pDash"| Dashboard2
    AgentN -->|"m_pDash"| DashboardN
    
    GlobalHash -->|"Caches by key"| MultiAgent
    
    MultiAgent -.->|"m_eStrategy<br/>m_dWeights<br/>m_iRRCounter"| SelectionLogic["Agent Selection Logic"]
```

**`MultiAgentDesc_c`** ([src/searchdha.h:286-333]()) is the primary class managing a set of mirror agents. Key responsibilities:

*   **Agent Storage**: Inherits from `CSphFixedVector<AgentDesc_t>` to store multiple agents.
*   **Strategy Selection**: Implements `ChooseAgent()` ([src/searchdha.cpp:656-685]()) based on `m_eStrategy` (RANDOM, ROUNDROBIN, AVOIDDEAD, AVOIDERRORS).
*   **Weight Management**: Maintains `m_dWeights` (guarded by `m_dWeightLock`) for adaptive selection.
*   **Global Caching**: Stored in `g_MultiAgents()` hash to share instances across distributed indexes with identical agent configurations.

**Sources:** [src/searchdha.h:286-333](), [src/searchdha.cpp:519-617]()

---

### AgentDesc_t and HostDesc_t

```mermaid
classDiagram
    class HostDesc_t {
        +int m_iFamily
        +CSphString m_sAddr
        +int m_iPort
        +DWORD m_uAddr
        +bool m_bNeedResolve
        +bool m_bBlackhole
        +bool m_bPersistent
        +HostDashboardRefPtr_t m_pDash
        +GetMyUrl() CSphString
    }
    
    class AgentDesc_t {
        +CSphString m_sIndexes
        +MetricsAndCountersRefPtr_t m_pMetrics
        +CloneFrom() AgentDesc_t&
    }
    
    class HostDashboard_t {
        +HostDesc_t m_tHost
        +volatile int m_iNeedPing
        +PersistentConnectionsPool_c* m_pPersPool
        +int64_t m_iLastAnswerTime
        +int64_t m_iLastQueryTime
        +int64_t m_iErrorsARow
        +DWORD m_uPingTripUS
        +GetCurrentMetrics() MetricsAndCounters_t&
        +GetCollectedMetrics() void
    }
    
    class MetricsAndCounters_t {
        +atomic~int64_t~ m_dCounters[eMaxAgentStat]
        +uint64_t m_dMetrics[ehMaxStat]
        +Reset() void
        +Add() void
    }
    
    AgentDesc_t --|> HostDesc_t
    HostDesc_t --> HostDashboard_t : m_pDash
    AgentDesc_t --> MetricsAndCounters_t : m_pMetrics
```

**`HostDesc_t`** ([src/searchdha.h:186-201]()) contains connection information:

*   Address resolution: `m_sAddr`, `m_uAddr`, `m_bNeedResolve`.
*   Protocol family: `m_iFamily` (AF_INET or AF_UNIX) ([src/searchdha.cpp:53-59]()).
*   Configuration flags: `m_bBlackhole`, `m_bPersistent`.
*   Dashboard reference: `m_pDash` for metrics tracking.

**`AgentDesc_t`** ([src/searchdha.h:204-209]()) extends `HostDesc_t` with:

*   `m_sIndexes`: Comma-separated list of remote indexes to query.
*   `m_pMetrics`: Per-agent metrics for query statistics.

**Sources:** [src/searchdha.h:186-209](), [src/searchdha.cpp:50-90]()

---

### HostDashboard_t: Metrics and Health Tracking

**`HostDashboard_t`** ([src/searchdha.h:225-254](), [src/searchdha.cpp:80-152]()) tracks comprehensive health metrics:

| Metric Category | Fields | Purpose |
| :--- | :--- | :--- |
| **Timing** | `m_iLastAnswerTime`, `m_iLastQueryTime` | Determine engagement time for load balancing ([src/searchdha.cpp:92-97]()). |
| **Health** | `m_iErrorsARow`, `m_uPingTripUS` | Track consecutive failures and latency. |
| **Statistics** | `m_dPeriodicMetrics[STATS_DASH_PERIODS]` | Rolling window of 15 periods (default 1 min each) ([src/searchdha.h:44]()). |
| **Persistence** | `m_pPersPool` | Connection pool for reusing TCP sockets. |

**Periodic Metrics** ([src/searchdha.cpp:117-128]()):

*   Stored in circular buffer indexed by `(uCurrentPeriod % STATS_DASH_PERIODS)`.
*   Each period contains `MetricsAndCounters_t` with atomic counters ([src/searchdha.h:143]()).
*   Used by AVOIDDEAD and AVOIDERRORS strategies to compute weights.

**Sources:** [src/searchdha.h:225-254](), [src/searchdha.cpp:80-152]()

---

## Agent Selection Strategies

### Strategy Implementation

Manticore supports four strategies defined in `HAStrategies_e` ([src/searchdha.h:102-110]()):

1.  **HA_RANDOM**: Uniform random selection via `NextRandom() % GetLength()`.
2.  **HA_ROUNDROBIN**: Sequential rotation using an atomic counter `m_iRRCounter`.
3.  **HA_AVOIDDEAD**: Weighted selection favoring hosts with fewer errors and timeouts.
4.  **HA_AVOIDERRORS**: Complex weighted selection considering both errors and average latency (`ehAverageMsecs`).

**Weight Calculation** ([src/searchdha.cpp:686-745]()):
Weights are updated in `CalcWeights()` if the half-period has changed ([src/searchdha.cpp:105-115]()).

*   **AVOIDDEAD score**: `1.0 / ( 1.0 + fErrors + fTimeouts )` ([src/searchdha.cpp:712]()).
*   **AVOIDERRORS score**: `1.0 / ( 1.0 + fAvgMsecs + fErrors + fTimeouts )` ([src/searchdha.cpp:732]()).

**Sources:** [src/searchdha.h:102-110](), [src/searchdha.cpp:656-747]()

---

## Connection Management

### PersistentConnectionsPool_c

```mermaid
graph LR
    subgraph "Connection Pool Structure"
        Pool["PersistentConnectionsPool_c"]
        Sockets["m_dSockets: CSphTightVector&lt;int&gt;<br/>Ring buffer of socket FDs"]
        ReadPtr["m_iRit: Read iterator<br/>Next socket to rent"]
        WritePtr["m_iWit: Write iterator<br/>Next socket to return"]
        FreeWindow["m_iFreeWindow: int<br/>Count of available sockets"]
        Limit["m_iLimit: int<br/>Maximum pool size"]
    end
    
    Worker1[Worker Thread 1]
    Worker2[Worker Thread 2]
    WorkerN[Worker Thread N]
    
    Worker1 -->|"RentConnection()"| Pool
    Worker2 -->|"RentConnection()"| Pool
    WorkerN -->|"ReturnConnection()"| Pool
    
    Pool -->|"Returns FD or -1/-2"| Worker1
    Pool -->|"Stores FD in ring"| Sockets
```

**`PersistentConnectionsPool_c`** ([src/searchdha.h:118-136](), [src/searchdha.cpp:156-254]()) implements a FIFO connection pool to reduce handshake overhead.

**Key Methods:**

*   **`RentConnection()`** ([src/searchdha.cpp:193-207]()): Returns a socket from the pool. Returns `-1` if a new connection is needed (initial heating) or `-2` if the limit is reached.
*   **`ReturnConnection(int iSocket)`** ([src/searchdha.cpp:210-238]()): Returns a socket to the pool. If the pool is full or shutting down, the socket is closed via `sphSockClose` ([src/searchdha.cpp:221]()).
*   **`ReInit(int iPoolSize)`** ([src/searchdha.cpp:164-179]()): Adjusts pool size and closes extra sockets.
*   **`Shutdown()`** ([src/searchdha.cpp:241-254]()): Marks the pool as shutting down and closes all available sockets.

**Sources:** [src/searchdha.h:118-136](), [src/searchdha.cpp:156-254]()

---

## Distributed Operations

### Field Retrieval (GETFIELD)

The system supports retrieving field data from remote agents via `SEARCHD_COMMAND_GETFIELD` ([src/searchdfields.cpp:192]()). This is used when a distributed query requires actual field content (e.g., for snippets or `SELECT *`) from agents.

*   **`GetFieldRequestBuilder_t`**: Builds the binary request containing index names, field names, and requested DocIDs ([src/searchdfields.cpp:179-202]()).
*   **`GetFieldReplyParser_t`**: Parses the binary reply containing DocIDs and the zero-copy field blob ([src/searchdfields.cpp:204-260]()).
*   **`ValidateFields`**: Ensures the returned field blob and locators are within valid ranges ([src/searchdfields.cpp:106-145]()).

**Sources:** [src/searchdfields.cpp:15-145](), [src/searchdfields.cpp:179-260]()

### Aggregation Result Minimization

When merging results from multiple agents, Manticore performs schema minimization to ensure compatibility.

*   **`MinimizeSchema`**: Reconciles the schema of incoming results with the aggregate result schema ([src/daemon/minimize_aggr_result.cpp:23-114]()). It handles type conversions (e.g., bool to float) and selects the maximum bit count for attributes ([src/daemon/minimize_aggr_result.cpp:52-73]()).
*   **`RemapResult`**: Adjusts `CSphMatch` attributes to fit the minimized aggregate schema ([src/daemon/minimize_aggr_result.cpp:116-182]()).

**Sources:** [src/daemon/minimize_aggr_result.cpp:23-182]()

---

## Health Monitoring and Pinging

**Ping Activation** ([src/searchdha.cpp:505-516]()):

*   Hosts subscribe to the pinger when `m_iNeedPing` transitions from 0 to 1.
*   `g_iPingIntervalUs` ([src/searchdha.h:36]()) controls the frequency (default 1 second).
*   Ping results update `m_uPingTripUS` in the dashboard, which influences the `AVOIDERRORS` strategy.

**Sources:** [src/searchdha.h:256-263](), [src/searchdha.cpp:505-516]()

---

## Task Management and Timers

Distributed search relies on the `TaskManager` and `MiniTimer_c` for scheduling pings and retries.

*   **`TaskManager::ScheduleJob`**: Enqueues a job to be executed at a specific absolute timestamp ([src/searchdtask.cpp:104-110]()).
*   **`MiniTimer_c`**: A RAII-based timer ticker that uses `TinyTimer_c` to trigger callbacks or signal completion ([src/mini_timer.h:53-82]()).
*   **`sph::MicroTimer`**: Tracks the current monotonic time in microseconds for high-precision HA calculations ([src/mini_timer.cpp:46-51]()).

**Sources:** [src/searchdtask.cpp:104-110](), [src/mini_timer.h:53-82](), [src/mini_timer.cpp:46-51]()

---

## Summary of Global HA Variables

| Variable | Type | Description | File |
| :--- | :--- | :--- | :--- |
| `g_iPingIntervalUs` | `int64_t` | Interval between HA agent pings (microseconds). | [src/searchdha.cpp:44]() |
| `g_uHAPeriodKarmaS` | `DWORD` | Window size for HA statistics (seconds). | [src/searchdha.cpp:45]() |
| `g_iPersistentPoolSize` | `int` | Maximum connections in the persistent pool. | [src/searchdha.cpp:46]() |
| `g_iAgentConnectTimeoutMs` | `int` | Global timeout for agent connections. | [src/searchdha.h:40]() |
| `g_iAgentQueryTimeoutMs` | `int` | Global timeout for agent queries. | [src/searchdha.h:41]() |

**Sources:** [src/searchdha.h:36-43](), [src/searchdha.cpp:44-46]()

---

# Page: Table Sharding

# Table Sharding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/build_dockers/cross/external_toolchain/Dockerfile](dist/build_dockers/cross/external_toolchain/Dockerfile)
- [dist/build_dockers/cross/external_toolchain/entry_point.sh](dist/build_dockers/cross/external_toolchain/entry_point.sh)
- [dist/build_dockers/cross/sysroots/packages_focal.txt](dist/build_dockers/cross/sysroots/packages_focal.txt)
- [src/daemon/minimize_aggr_result.cpp](src/daemon/minimize_aggr_result.cpp)
- [src/mini_timer.cpp](src/mini_timer.cpp)
- [src/mini_timer.h](src/mini_timer.h)
- [src/netfetch.cpp](src/netfetch.cpp)
- [src/netfetch.h](src/netfetch.h)
- [src/searchdbuddy.cpp](src/searchdbuddy.cpp)
- [src/searchdbuddy.h](src/searchdbuddy.h)
- [src/searchdfields.cpp](src/searchdfields.cpp)
- [src/searchdha.cpp](src/searchdha.cpp)
- [src/searchdha.h](src/searchdha.h)
- [src/searchdhttp.h](src/searchdhttp.h)
- [src/searchdtask.cpp](src/searchdtask.cpp)
- [src/searchdtask.h](src/searchdtask.h)
- [test/clt-tests/base/replication/create-cluster.recb](test/clt-tests/base/replication/create-cluster.recb)
- [test/clt-tests/base/searchd-with-flexible-ports.conf](test/clt-tests/base/searchd-with-flexible-ports.conf)
- [test/clt-tests/buddy/test-buddy-protocol-validation.rec](test/clt-tests/buddy/test-buddy-protocol-validation.rec)
- [test/clt-tests/bugs/3847-conflict-handling-verification.rec](test/clt-tests/bugs/3847-conflict-handling-verification.rec)
- [test/clt-tests/core/test-alter-rename-http.rec](test/clt-tests/core/test-alter-rename-http.rec)
- [test/clt-tests/core/test-unfreeze-defrosts.rec](test/clt-tests/core/test-unfreeze-defrosts.rec)
- [test/clt-tests/expected-errors/test-character-transformation-when-sending-to-buddy.rec](test/clt-tests/expected-errors/test-character-transformation-when-sending-to-buddy.rec)
- [test/clt-tests/kibana/test-kibana-log-to-test-script.rec](test/clt-tests/kibana/test-kibana-log-to-test-script.rec)
- [test/clt-tests/opensearch/docker-compose.yml](test/clt-tests/opensearch/docker-compose.yml)
- [test/clt-tests/opensearch/test-opensearch.rec](test/clt-tests/opensearch/test-opensearch.rec)
- [test/clt-tests/replication/test-replication-with-mysqldump.rec](test/clt-tests/replication/test-replication-with-mysqldump.rec)
- [test/clt-tests/replication/test-replication.rec](test/clt-tests/replication/test-replication.rec)
- [test/clt-tests/replication/test-sst-progress.rec](test/clt-tests/replication/test-sst-progress.rec)
- [test/clt-tests/test-configuration/timezone.rec](test/clt-tests/test-configuration/timezone.rec)

</details>



Table Sharding in Manticore Search provides a mechanism for horizontal scaling by distributing data across multiple physical partitions (shards). This is primarily managed through the `shard` table type and the integrated **Buddy Sharding Plugin**.

## Overview and Shard Table Type

The `shard` table type acts as a virtual table that distributes reads and writes across multiple underlying local or remote tables. Unlike the legacy `distributed` index type which required manual definition of every agent, the sharding system can automate shard placement and replication.

### Key Options
*   **shards**: Defines the number of logical partitions.
*   **rf (Replication Factor)**: Defines how many copies of each shard should exist across the cluster.

The sharding logic is often orchestrated by the **Buddy Plugin**, which handles the high-level distribution logic while the C++ core handles the low-level fan-out and network communication.

Sources: [src/searchdbuddy.cpp:36-47](), [src/searchdha.h:102-110]()

## Architectural Components

The sharding system relies on several core classes to manage remote communication, connection pooling, and result aggregation.

### Host and Agent Management
Remote shards are represented as agents. The system tracks their health and performance using the `HostDashboard_t` and `HostDesc_t` structures.

*   **HostDesc_t**: Contains the network identity of a host (IP, Port, Family) [src/searchdha.h:186-201]().
*   **HostDashboard_t**: Maintains statistics like query time, answer time, and error counts to determine the "karma" of an agent [src/searchdha.cpp:80-103]().
*   **AgentConn_t**: Manages the actual connection state (HEALTHY, CONNECTING, RETRY) for a specific query session [src/searchdha.h:68-73]().

### Connection Pooling
To minimize latency during sharded operations, Manticore uses a `PersistentConnectionsPool_c`. This pool maintains a ring of open sockets to remote agents, allowing workers to "rent" and "return" connections without the overhead of a TCP handshake for every shard request [src/searchdha.cpp:155-190]().

### Fan-out Reads and Writes
When a query hits a sharded table, the `searchd` daemon performs a fan-out:
1.  **Request Building**: The `RequestBuilder_i` interface (e.g., `GetFieldRequestBuilder_t`) constructs the binary packets for remote agents [src/searchdfields.cpp:179-202]().
2.  **Parallel Execution**: Requests are dispatched to multiple agents.
3.  **Result Aggregation**: Results from different shards are merged. If schema mismatches occur (e.g., different attribute types across shards), the system attempts to reconcile them using `MinimizeSchema` [src/daemon/minimize_aggr_result.cpp:23-114]().

### Code Entity Map: Distributed Execution
The following diagram maps the logical flow of a sharded request to the internal C++ entities.

```mermaid
graph TD
    subgraph "Query Entry"
        SQL["SphinxQL/JSON Query"] --> SH["search_handler.cpp"]
    end

    subgraph "Code Entity Space"
        SH --> MD["MultiAgentDesc_c"]
        MD --> PC["PersistentConnectionsPool_c"]
        PC --> AC["AgentConn_t"]
        
        AC --> RB["RequestBuilder_i"]
        RB --> OUT["ISphOutputBuffer"]
    end

    subgraph "Network / Remote Shards"
        OUT -->|Binary Protocol| RS1["Remote Shard 1"]
        OUT -->|Binary Protocol| RS2["Remote Shard 2"]
    end

    subgraph "Aggregation"
        RS1 --> RP["ReplyParser_i"]
        RS2 --> RP
        RP --> MAR["MinimizeSchema()"]
        MAR --> RES["Final Result Set"]
    end
```
Sources: [src/searchdha.h:118-136](), [src/searchdfields.cpp:179-202](), [src/daemon/minimize_aggr_result.cpp:23-40]()

## Buddy Sharding Plugin Integration

The **Buddy Plugin** is a sidecar process written in PHP that extends Manticore's functionality. For sharding, Buddy provides the management logic for shard allocation and cluster rebalancing.

*   **Lifecycle**: Buddy is started by `searchd` via `BuddyStart` [src/searchdbuddy.cpp:337-350]().
*   **Communication**: `searchd` communicates with Buddy over a local HTTP interface [src/searchdbuddy.cpp:45-47]().
*   **Query Interception**: Queries that require sharding logic (like `CREATE TABLE ... engine='shard'`) are often routed through `ProcessHttpQueryBuddy` [src/searchdbuddy.h:25-26]().

### Buddy Process Lifecycle
```mermaid
graph LR
    subgraph "searchd (C++)"
        INIT["searchd Startup"] --> BSTART["BuddyStart()"]
        BSTART --> PIPE["boost::process::async_pipe"]
        PIPE --> LOG["LogPipe() / DaemonLogBuddyLine()"]
    end

    subgraph "Manticore Buddy (PHP)"
        PIPE -->|Stdout/Stderr| BPROC["Buddy Process"]
        BPROC -->|HTTP 127.0.0.1:9999| API["Sharding Management API"]
    end
    
    subgraph "Events"
        API -->|Rebalance| SHARD_MAP["Update Shard Map"]
    end
```
Sources: [src/searchdbuddy.cpp:174-196](), [src/searchdbuddy.cpp:337-360](), [src/searchdbuddy.h:18-21]()

## Task Scheduling and Timeouts

Sharded operations are sensitive to network latency. The system uses a specialized timing mechanism to manage agent timeouts.

*   **MiniTimer_c**: A high-precision timer used to schedule background tasks and manage connection timeouts [src/mini_timer.cpp:75-90]().
*   **TaskManager**: Global task management that handles asynchronous jobs like agent pings or shard health checks [src/searchdtask.cpp:40-63]().
*   **Timeout Queue**: Uses `TimeoutQueue_c` to efficiently track which agent connections have exceeded their `g_iAgentQueryTimeoutMs` [src/mini_timer.cpp:106-114](), [src/searchdha.h:36-43]().

## Limitations and Testing

### Current Limitations
*   **Fan-out Complexity**: High shard counts can lead to "incast" congestion if the network is not optimized.
*   **Schema Consistency**: While `MinimizeSchema` handles some variations, significant attribute type differences across shards can lead to query failure [src/daemon/minimize_aggr_result.cpp:60-75]().

### Testing with CLT
Sharding and replication are tested using Command Line Tester (CLT) files (`.rec`). These tests simulate cluster environments:
*   **SST Progress**: Validates that State Snapshot Transfers (used for shard replication) correctly report progress via `SHOW STATUS` [test/clt-tests/replication/test-sst-progress.rec:8-16]().
*   **Buddy Validation**: Ensures the protocol between `searchd` and Buddy is valid [test/clt-tests/buddy/test-buddy-protocol-validation.rec]().

Sources: [src/searchdha.cpp:44-46](), [src/mini_timer.cpp:209-216](), [test/clt-tests/replication/test-sst-progress.rec:8-16]()

---

# Page: Backup and Recovery

# Backup and Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [manual/chinese/Securing_and_compacting_a_table/Backup_and_restore.md](manual/chinese/Securing_and_compacting_a_table/Backup_and_restore.md)
- [manual/english/Securing_and_compacting_a_table/Backup_and_restore.md](manual/english/Securing_and_compacting_a_table/Backup_and_restore.md)
- [manual/russian/Securing_and_compacting_a_table/Backup_and_restore.md](manual/russian/Securing_and_compacting_a_table/Backup_and_restore.md)
- [test/clt-tests/buddy-plugins/test-prometheus-exporter.rec](test/clt-tests/buddy-plugins/test-prometheus-exporter.rec)
- [test/clt-tests/data-manipulation/test-lock-tables-mysqldump-compat.rec](test/clt-tests/data-manipulation/test-lock-tables-mysqldump-compat.rec)
- [test/clt-tests/data-manipulation/test-lock-unlock-tables.rec](test/clt-tests/data-manipulation/test-lock-unlock-tables.rec)
- [test/clt-tests/expected-errors/test-lock-tables-errors.rec](test/clt-tests/expected-errors/test-lock-tables-errors.rec)
- [test/clt-tests/mysqldump/versions/mariadb/script_versions_mariadb.sh](test/clt-tests/mysqldump/versions/mariadb/script_versions_mariadb.sh)
- [test/clt-tests/mysqldump/versions/mariadb/test-supported-mysqldump-mariadb-versions.rec](test/clt-tests/mysqldump/versions/mariadb/test-supported-mysqldump-mariadb-versions.rec)
- [test/clt-tests/mysqldump/versions/mysql/script_versions_mysql.sh](test/clt-tests/mysqldump/versions/mysql/script_versions_mysql.sh)
- [test/clt-tests/mysqldump/versions/mysql/test-supported-mysqldump-mysql-versions.rec](test/clt-tests/mysqldump/versions/mysql/test-supported-mysqldump-mysql-versions.rec)
- [test/clt-tests/replication/test-lock-tables-replicated.rec](test/clt-tests/replication/test-lock-tables-replicated.rec)

</details>



## Purpose and Scope

This page documents the backup and recovery mechanisms in Manticore Search. It covers the technical distinction between logical and physical backups, the architecture of the `manticore-backup` tool, `mysqldump` compatibility for Real-Time (RT) tables, and recovery procedures. This documentation also details the implementation of table locking mechanisms used to ensure consistency during logical backups.

---

## Backup Strategies Overview

Manticore Search supports two primary backup methodologies, each with distinct trade-offs in terms of portability, speed, and system load.

### Logical vs. Physical Backups

| Feature | Logical Backup (`mysqldump`) | Physical Backup (`manticore-backup`) |
| :--- | :--- | :--- |
| **Format** | SQL statements or specific data formats [manual/english/Securing_and_compacting_a_table/Backup_and_restore.md:9]() | Raw data and system files [manual/english/Securing_and_compacting_a_table/Backup_and_restore.md:22]() |
| **Portability** | High (cross-OS, cross-version) [manual/english/Securing_and_compacting_a_table/Backup_and_restore.md:12-14]() | Low (hardware/OS dependent) [manual/english/Securing_and_compacting_a_table/Backup_and_restore.md:28-30]() |
| **Speed** | Slower (conversion overhead) [manual/english/Securing_and_compacting_a_table/Backup_and_restore.md:15]() | Faster (direct disk copy) [manual/english/Securing_and_compacting_a_table/Backup_and_restore.md:25]() |
| **Flexibility** | Selective (tables/objects) [manual/english/Securing_and_compacting_a_table/Backup_and_restore.md:13]() | Full database snapshot [manual/english/Securing_and_compacting_a_table/Backup_and_restore.md:29]() |
| **System Load** | Higher CPU/Memory usage [manual/english/Securing_and_compacting_a_table/Backup_and_restore.md:16]() | Lower system impact [manual/english/Securing_and_compacting_a_table/Backup_and_restore.md:27]() |

**Sources:** [manual/english/Securing_and_compacting_a_table/Backup_and_restore.md:5-34]()

---

## Physical Backup: manticore-backup Tool

The `manticore-backup` tool automates the physical backup process for Manticore instances, specifically targeting tables running in RT mode [manual/english/Securing_and_compacting_a_table/Backup_and_restore.md:38]().

### Tool Workflow and Data Flow

The tool interacts with the `searchd` daemon to ensure data consistency before copying files.

```mermaid
graph TD
    subgraph "External Tool Space"
        MB["manticore-backup CLI"]
    end

    subgraph "Manticore Runtime Space"
        SD["searchd (Daemon)"]
        CONF["manticore.conf"]
        RT["RtIndex_c (RT Tables)"]
        PQ["PercolateIndex_c (PQ Tables)"]
    end

    subgraph "Storage Space"
        DATA_DIR["Data Directory (/var/lib/manticore)"]
        S3["S3 Compatible Storage (Optional)"]
        LOCAL["Local Backup Dir"]
    end

    MB -->|"1. Read Config"| CONF
    MB -->|"2. Connect via SQL/HTTP"| SD
    SD -->|"3. FLUSH RAMCHUNK"| RT
    MB -->|"4. Copy .sp* / .meta files"| DATA_DIR
    DATA_DIR -->|"5. Store"| LOCAL
    DATA_DIR -->|"5. Upload"| S3

    style MB stroke-width:2px
    style SD stroke-width:2px
```

**Sources:** [manual/english/Securing_and_compacting_a_table/Backup_and_restore.md:54-92](), [manual/english/Securing_and_compacting_a_table/Backup_and_restore.md:150]()

### Key Arguments and Configuration
- `--backup-dir`: Mandatory. Supports local paths or S3 URLs (`s3://bucket/prefix`) [manual/english/Securing_and_compacting_a_table/Backup_and_restore.md:136]().
- `--tables`: Comma-separated list for selective backup [manual/english/Securing_and_compacting_a_table/Backup_and_restore.md:141]().
- `--restore`: Lists or performs restoration from a specified backup [manual/english/Securing_and_compacting_a_table/Backup_and_restore.md:137]().

### S3 Storage Support
`manticore-backup` supports AWS S3, MinIO, and Cloudflare R2 via environment variables:
- `AWS_ACCESS_KEY_ID` / `AWS_SECRET_ACCESS_KEY` [manual/english/Securing_and_compacting_a_table/Backup_and_restore.md:158-159]()
- `AWS_ENDPOINT_URL`: Custom S3 endpoint (must not include bucket name) [manual/english/Securing_and_compacting_a_table/Backup_and_restore.md:161-164]().
- `AWS_S3_ENCRYPTION`: Default `1` for AWS S3, `0` for others [manual/english/Securing_and_compacting_a_table/Backup_and_restore.md:162]().

---

## Logical Backup: mysqldump Compatibility

Manticore Search implements MySQL wire protocol compatibility, allowing `mysqldump` to extract data from Real-Time indexes.

### Table Locking (LOCK TABLES)
To ensure data consistency during a dump, Manticore supports `LOCK TABLES ... READ`.
- **READ Lock**: Blocks `INSERT`, `UPDATE`, and `DELETE` operations from other sessions [test/clt-tests/expected-errors/test-lock-tables-errors.rec:72-85](). It does not block DDL operations like `DROP TABLE` [test/clt-tests/expected-errors/test-lock-tables-errors.rec:59-62]().
- **WRITE Lock**: The syntax is accepted for compatibility but is not currently implemented; it triggers a warning: `Write lock is not implemented` [test/clt-tests/data-manipulation/test-lock-unlock-tables.rec:41-47]().
- **Scope**: Locks are session-specific. If a session closes, its locks are automatically released [test/clt-tests/expected-errors/test-lock-tables-errors.rec:97-99]().

### Compatibility Matrix and Testing
Manticore is continuously tested against various versions of `mysqldump` from MariaDB (10.5 to 12.3) and MySQL (5.6 to 9.7) [test/clt-tests/mysqldump/versions/mariadb/script_versions_mariadb.sh:72](), [test/clt-tests/mysqldump/versions/mysql/script_versions_mysql.sh:72]().

```mermaid
sequenceDiagram
    participant MD as "mysqldump"
    participant MS as "searchd (MySQL Protocol)"
    participant RT as "RtIndex_c"
    
    MD->>MS: LOCK TABLES t READ
    MS->>MS: Set session lock state
    MD->>MS: SELECT * FROM t
    loop For each row
        MS->>RT: Fetch row data
        RT-->>MS: Row data
        MS-->>MD: MySQL Result Set Packet
    end
    MD->>MS: UNLOCK TABLES
    MS->>MS: Clear session lock state
```

**Sources:** [test/clt-tests/data-manipulation/test-lock-tables-mysqldump-compat.rec:33-37](), [test/clt-tests/mysqldump/versions/mysql/script_versions_mysql.sh:87-91]()

### Replicated Tables Limitation
Replicated tables (using `cluster:table` syntax) do not support `LOCK TABLES` [test/clt-tests/replication/test-lock-tables-replicated.rec:50-52](). To dump replicated tables, the `--skip-lock-tables` flag must be used with `mysqldump` [test/clt-tests/replication/test-lock-tables-replicated.rec:71-76]().

---

## Recovery Procedures

### Physical Recovery
Physical recovery involves restoring the exact file state to the data directory.

1. **Identification**: Use `manticore-backup --restore` to list available timestamped subdirectories [manual/english/Securing_and_compacting_a_table/Backup_and_restore.md:137]().
2. **Execution**: Run `manticore-backup --restore=backup-YYYYMMDDHHMMSS`.
3. **Permissions**: It is recommended to run as `root` to ensure correct file ownership transfer to the `manticore` user [manual/english/Securing_and_compacting_a_table/Backup_and_restore.md:50]().

### Recovery from Binary Log (Binlog)
For RT indexes, Manticore maintains a binary log for durability. In the event of an unclean shutdown:
- On startup, `searchd` scans the `binlog.*` files.
- Operations not yet flushed to disk chunks are replayed into the `RtIndex_c` RAM segments [manual/english/Securing_and_compacting_a_table/Backup_and_restore.md:38]().

---

## Summary of Backup Commands

| Tool | Command | Use Case |
| :--- | :--- | :--- |
| **manticore-backup** | `manticore-backup --backup-dir=s3://my-bucket/backups` | Production physical backups, S3/MinIO integration [manual/english/Securing_and_compacting_a_table/Backup_and_restore.md:180]() |
| **mysqldump** | `mysqldump -h0 -P9306 manticore t > dump.sql` | Logical migrations, human-readable data [test/clt-tests/mysqldump/versions/mysql/script_versions_mysql.sh:87]() |
| **mysqldump (Replicated)** | `mysqldump ... --skip-lock-tables manticore cluster:table` | Dumping tables from a Galera cluster [test/clt-tests/replication/test-lock-tables-replicated.rec:74]() |
| **SQL** | `SHOW LOCKS` | Checking current session locks [test/clt-tests/replication/test-lock-tables-replicated.rec:117]() |

**Sources:** [manual/english/Securing_and_compacting_a_table/Backup_and_restore.md:134-145](), [test/clt-tests/replication/test-lock-tables-replicated.rec:74-123]()

---

# Page: Client Interfaces and APIs

# Client Interfaces and APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/libsphinxclient/CMakeLists.txt](api/libsphinxclient/CMakeLists.txt)
- [api/libsphinxclient/smoke.cmake](api/libsphinxclient/smoke.cmake)
- [api/libsphinxclient/smoke_data.csv](api/libsphinxclient/smoke_data.csv)
- [api/libsphinxclient/smoke_ref.txt](api/libsphinxclient/smoke_ref.txt)
- [api/libsphinxclient/smoke_test.conf](api/libsphinxclient/smoke_test.conf)
- [api/libsphinxclient/sphinxclient.c](api/libsphinxclient/sphinxclient.c)
- [api/libsphinxclient/sphinxclient.h](api/libsphinxclient/sphinxclient.h)
- [api/libsphinxclient/test.c](api/libsphinxclient/test.c)
- [api/ruby/lib/sphinx/client.rb](api/ruby/lib/sphinx/client.rb)
- [api/ruby/lib/sphinx/request.rb](api/ruby/lib/sphinx/request.rb)
- [api/sphinxapi.php](api/sphinxapi.php)
- [cmake/fixup_test_name.cmake](cmake/fixup_test_name.cmake)
- [src/accumulator.cpp](src/accumulator.cpp)
- [src/accumulator.h](src/accumulator.h)
- [src/client_task_info.cpp](src/client_task_info.cpp)
- [src/client_task_info.h](src/client_task_info.h)
- [src/net_action_accept.cpp](src/net_action_accept.cpp)
- [src/netreceive_api.cpp](src/netreceive_api.cpp)
- [src/netreceive_api.h](src/netreceive_api.h)
- [src/netreceive_http.cpp](src/netreceive_http.cpp)
- [src/netreceive_http.h](src/netreceive_http.h)
- [src/netreceive_ql.cpp](src/netreceive_ql.cpp)
- [src/netreceive_ql.h](src/netreceive_ql.h)
- [src/networking_daemon.cpp](src/networking_daemon.cpp)
- [src/networking_daemon.h](src/networking_daemon.h)
- [src/searchdaemon.cpp](src/searchdaemon.cpp)
- [src/searchdaemon.h](src/searchdaemon.h)
- [src/searchdhttp.cpp](src/searchdhttp.cpp)
- [src/searchdreplication.cpp](src/searchdreplication.cpp)
- [src/searchdreplication.h](src/searchdreplication.h)
- [src/task_info.cpp](src/task_info.cpp)
- [src/task_info.h](src/task_info.h)

</details>



This page provides a high-level overview of the various ways clients can interact with Manticore Search. Manticore supports multiple protocols and APIs, ranging from standard SQL interfaces to RESTful JSON endpoints and legacy binary protocols.

## Overview of Connectivity

Manticore Search acts as a server daemon (`searchd`) that listens on specific ports for incoming client connections. The networking core, implemented in `CSphNetLoop`, manages these listeners and dispatches connections to appropriate protocol handlers [src/networking_daemon.cpp:111-140]().

### Supported Protocols and Ports

The `ListenerDesc_t` structure defines the properties of a listener, including the protocol type (`Proto_e`) and port [src/searchdaemon.h:188-198]().

| Protocol | Default Port | Internal Identifier | Description |
| :--- | :--- | :--- | :--- |
| **MySQL (SphinxQL)** | `9306` | `Proto_e::MYSQL41` | SQL interface using MySQL wire protocol. |
| **HTTP JSON API** | `9308` | `Proto_e::HTTP` | RESTful API for search, CRUD, and bulk ops. |
| **Binary Protocol** | `9312` | `Proto_e::SPHINX` | Legacy native SphinxAPI protocol. |

Sources: [src/searchdaemon.h:105-106](), [src/searchdaemon.h:188-198](), [src/net_action_accept.cpp:117-148]()

---

## 6.1 MySQL Protocol and SphinxQL
The MySQL protocol interface allows Manticore to be treated as a standard MySQL server. This is the primary and recommended way to interact with the engine using SQL.

*   **Implementation**: Handled by `SqlServe` and logic in `netreceive_ql.cpp` [src/netreceive_ql.cpp:188-263](). It implements the MySQL handshake, packet framing (e.g., `SQLPacketHeader_c`), and command processing [src/netreceive_ql.cpp:162-182]().
*   **Dialect**: Uses **SphinxQL**, a subset of SQL optimized for full-text search.
*   **Features**: Supports MySQL-specific features like `SERVER_STATUS_AUTOCOMMIT` and compressed protocols (`zlib`, `zstd`) [src/netreceive_ql.cpp:13-15](), [src/netreceive_ql.cpp:188-193]().

For details, see [MySQL Protocol and SphinxQL](#6.1).

Sources: [src/netreceive_ql.cpp:1-263](), [src/net_action_accept.cpp:120]()

---

## 6.2 HTTP JSON API
The HTTP interface provides a RESTful way to interact with Manticore, making it easily accessible from web environments and languages without native MySQL drivers.

*   **Endpoints**: Routes are defined in `StrToHttpEndpoint`, including `/sql`, `/json/search`, `/json/bulk`, and Elasticsearch-compatible `/_bulk` [src/searchdhttp.cpp:163-192]().
*   **Handling**: The `HttpServe` function in `netreceive_http.cpp` manages the lifecycle of an HTTP connection, including SSL termination via `MakeSecureLayer` [src/netreceive_http.cpp:126-175]().
*   **Parsing**: The `HttpRequestParser_c` handles header parsing and identifies if a request is a "buddy" query [src/netreceive_http.cpp:179-240]().

For details, see [HTTP JSON API](#6.2).

Sources: [src/searchdhttp.cpp:157-192](), [src/netreceive_http.cpp:126-266]()

---

## 6.3 Binary Protocol (SphinxAPI)
The Binary Protocol is the legacy native protocol. While still supported for backward compatibility, users are encouraged to migrate to SphinxQL or REST APIs [api/sphinxapi.php:18-29]().

*   **Command Set**: Commands are enumerated in `SearchdCommand_e`, such as `SEARCHD_COMMAND_SEARCH` and `SEARCHD_COMMAND_UPDATE` [src/searchdaemon.cpp:50-53]().
*   **Versioning**: Protocol versions are strictly tracked via `SearchdCommandV_e` (e.g., `VER_COMMAND_SEARCH = 0x127`) [src/searchdaemon.h:145-164]().
*   **Handling**: Dispatched via `ApiServe` in the networking layer [src/net_action_accept.cpp:134-136]().

For details, see [Binary Protocol (SphinxAPI)](#6.3).

Sources: [src/searchdaemon.h:145-164](), [src/searchdaemon.cpp:50-60](), [api/sphinxapi.php:37-43]()

---

## 6.4 MySQL Storage Engine (ha_sphinx)
`ha_sphinx` is a storage engine plugin for MySQL/MariaDB. It allows users to run "federated" queries where MySQL handles the JOINs and general SQL logic, while Manticore handles the full-text heavy lifting.

*   **Mechanism**: It acts as a client to `searchd`, translating MySQL internal handler calls into the Manticore binary protocol.
*   **Location**: Source code is located in the `mysqlse/` directory.

For details, see [MySQL Storage Engine (ha_sphinx)](#6.4).

---

## 6.5 Client Libraries
Manticore maintains official client libraries that abstract the underlying protocols.

*   **Implementation**: Libraries like `libsphinxclient` (C) and `sphinxapi.php` implement the binary protocol framing, including 64-bit integer packing (`sphPackI64`) and result set unpacking [api/sphinxapi.php:151-197](), [api/libsphinxclient/sphinxclient.c:206-260]().
*   **Legacy Warning**: Most libraries now contain warnings recommending the use of SphinxQL or REST APIs over the native SphinxAPI [api/libsphinxclient/sphinxclient.c:13-16]().

For details, see [Client Libraries](#6.5).

Sources: [api/sphinxapi.php:1-60](), [api/libsphinxclient/sphinxclient.c:1-200]()

---

## Architectural Mapping

### Protocol Dispatch Flow
This diagram shows how `searchd` accepts connections and routes them to the correct handler based on the protocol probe.

```mermaid
graph TD
    subgraph "Networking Layer"
        NL["CSphNetLoop::Impl_c"]
        ACC["NetActionAccept_c::ProcessAccept"]
        PROBE["AsyncNetBuffer_c::Probe()"]
    end

    subgraph "Protocol Handlers"
        SQL["SqlServe (netreceive_ql.cpp)"]
        HTTP["HttpServe (netreceive_http.cpp)"]
        API["ApiServe (netreceive_api.cpp)"]
    end

    subgraph "Internal Logic"
        SH["search_handler.cpp"]
        ACCUM["RtAccum_t (accumulator.cpp)"]
    end

    NL --> ACC
    ACC --> PROBE
    PROBE -- "Proto_e::MYSQL41" --> SQL
    PROBE -- "Proto_e::HTTP" --> HTTP
    PROBE -- "Proto_e::SPHINX" --> API

    SQL --> SH
    HTTP --> SH
    API --> SH
    SH --> ACCUM
```

Sources: [src/networking_daemon.cpp:141-150](), [src/net_action_accept.cpp:112-148](), [src/accumulator.cpp:30-52]()

### Client-Server Command Mapping
Associating client-side library constants with the server-side command dispatcher.

```mermaid
graph LR
    subgraph "Client Library (api/libsphinxclient)"
        C_SEARCH["SEARCHD_COMMAND_SEARCH (0)"]
        C_EXCERPT["SEARCHD_COMMAND_EXCERPT (1)"]
        C_STATUS["SEARCHD_COMMAND_STATUS (5)"]
    end

    subgraph "Server Dispatch (src/searchdaemon.cpp)"
        S_CMD["szCommand(int)"]
        S_LIST["g_sCommands[]"]
        S_SEARCH["'command_search'"]
        S_EXCERPT["'command_excerpt'"]
        S_STATUS["'command_status'"]
    end

    C_SEARCH -- "OP 0" --> S_CMD
    C_EXCERPT -- "OP 1" --> S_CMD
    C_STATUS -- "OP 5" --> S_CMD
    S_CMD --> S_LIST
    S_LIST --> S_SEARCH
    S_LIST --> S_EXCERPT
    S_LIST --> S_STATUS
```

Sources: [api/libsphinxclient/sphinxclient.c:73-81](), [src/searchdaemon.cpp:50-60]()

---

# Page: MySQL Protocol and SphinxQL

# MySQL Protocol and SphinxQL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/accumulator.cpp](src/accumulator.cpp)
- [src/accumulator.h](src/accumulator.h)
- [src/client_task_info.cpp](src/client_task_info.cpp)
- [src/client_task_info.h](src/client_task_info.h)
- [src/ddl.l](src/ddl.l)
- [src/ddl.y](src/ddl.y)
- [src/net_action_accept.cpp](src/net_action_accept.cpp)
- [src/netreceive_api.cpp](src/netreceive_api.cpp)
- [src/netreceive_api.h](src/netreceive_api.h)
- [src/netreceive_http.cpp](src/netreceive_http.cpp)
- [src/netreceive_http.h](src/netreceive_http.h)
- [src/netreceive_ql.cpp](src/netreceive_ql.cpp)
- [src/netreceive_ql.h](src/netreceive_ql.h)
- [src/networking_daemon.cpp](src/networking_daemon.cpp)
- [src/networking_daemon.h](src/networking_daemon.h)
- [src/searchdaemon.cpp](src/searchdaemon.cpp)
- [src/searchdaemon.h](src/searchdaemon.h)
- [src/searchdddl.cpp](src/searchdddl.cpp)
- [src/searchdddl.h](src/searchdddl.h)
- [src/searchdhttp.cpp](src/searchdhttp.cpp)
- [src/searchdreplication.cpp](src/searchdreplication.cpp)
- [src/searchdreplication.h](src/searchdreplication.h)
- [src/searchdsql.cpp](src/searchdsql.cpp)
- [src/searchdsql.h](src/searchdsql.h)
- [src/sphinxql.l](src/sphinxql.l)
- [src/sphinxql.y](src/sphinxql.y)
- [src/task_info.cpp](src/task_info.cpp)
- [src/task_info.h](src/task_info.h)

</details>



## Purpose and Scope

This page documents the MySQL wire protocol implementation in Manticore Search and the SphinxQL SQL dialect. SphinxQL is Manticore's SQL interface that allows standard MySQL clients to connect and execute search queries using familiar SQL syntax. This page covers the protocol implementation in `netreceive_ql.cpp`, the handshake process, the parser architecture (`sphinxql.y` and `ddl.y`), and how SQL commands are processed into internal query structures.

---

## MySQL Wire Protocol Implementation

Manticore Search implements the MySQL 4.1+ client/server protocol, allowing it to "pretend" to be a MySQL server. This enables compatibility with a vast ecosystem of connectors (PHP, Python, Java, etc.) and tools like the `mysql` CLI or DBeaver.

### Connection Lifecycle and Handshake

When a client connects to the MySQL port (default 9306 [src/searchdaemon.h:106]()), the `NetActionAccept_c` handler identifies the protocol and routes the session to `SqlServe` in `netreceive_ql.cpp` [src/net_action_accept.cpp:15-120]().

The handshake process involves generating a protocol v10 greeting, verifying client capabilities, and establishing authentication.

Title: MySQL Handshake and Session Flow
```mermaid
sequenceDiagram
    participant Client as "MySQL Client"
    participant Accept as "NetActionAccept_c"
    participant QL as "netreceive_ql.cpp"
    participant Sess as "ClientSession_c"

    Client->>Accept: "TCP Connect (Port 9306)"
    Accept->>QL: "SqlServe(pBuf)"
    Note over QL: "Generate Handshake"
    QL->>Client: "Protocol Handshake (v10)"
    Client->>QL: "Handshake Response (Auth)"
    Note over QL: "Check Credentials/SSL"
    QL->>Client: "OK Packet"
    loop "Command Loop"
        Client->>QL: "COM_QUERY (SQL Text)"
        QL->>QL: "ProcessCommand()"
        QL->>Client: "Result Set / OK / Error"
    end
```

**Key Handshake Implementation:**
- **Protocol Version:** Manticore reports itself as a MySQL-compatible server. The version string is stored in `g_sMySQLVersion` [src/netreceive_ql.cpp:27]().
- **Capabilities:** It supports various flags including `CLIENT_PROTOCOL_41`. It also supports sending OK packets instead of EOF if the client supports it (`bSendOkInsteadofEOF`) [src/netreceive_ql.cpp:28-36]().
- **Packet Handling:** The `SQLPacketHeader_c` class is a RAII helper that automatically calculates and writes the 4-byte MySQL packet header (3 bytes length + 1 byte sequence ID) [src/netreceive_ql.cpp:161-181]().

**Sources:**
- [src/netreceive_ql.cpp:24-37]()
- [src/netreceive_ql.cpp:161-181]()
- [src/net_action_accept.cpp:13-120]()
- [src/searchdaemon.h:106]()

### Data Encoding (Length-Coded Binary)
The protocol uses a specific "Length-coded binary" format to encode integers and strings efficiently.
- `MysqlPackInt`: Encodes 64-bit integers into 1, 3, 4, or 9 bytes depending on magnitude [src/netreceive_ql.cpp:55-100]().
- `MysqlReadPackedInt`: Decodes these values from the input buffer [src/netreceive_ql.cpp:110-144]().
- `MysqlReadVlStr`: Reads a length-coded string by first decoding the packed integer length [src/netreceive_ql.cpp:155-159]().

**Sources:**
- [src/netreceive_ql.cpp:55-159]()

---

## Parser Architecture

Manticore uses a two-stage parsing system powered by Bison and Flex. The logic is split between standard search/DML queries (`sphinxql.y`) and Data Definition Language commands (`ddl.y`).

### Code Entity Mapping: SQL to Internal Objects

The following diagram bridges the gap between SQL strings and the C++ classes that represent them.

Title: SQL Parsing Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language / SQL Space"
        SQL["SELECT * FROM table WHERE MATCH('hello')"]
        DDL["ALTER TABLE t1 ADD COLUMN c1 INT"]
    end

    subgraph "Code Entity Space (src/searchdsql.h)"
        Traits["SqlParserTraits_c<br/>(Base logic)"]
        Stmt["SqlStmt_t<br/>(Statement Container)"]
        Node["SqlNode_t<br/>(Expression Node)"]
        Insert["SqlInsert_t<br/>(Value Container)"]
    end

    subgraph "Execution Structures"
        Query["CSphQuery<br/>(Search params)"]
    end

    SQL -->| "Parsed by sphinxql.y" | Stmt
    DDL -->| "Parsed by ddl.y" | Stmt
    Stmt -->| "Contains" | Node
    Stmt -->| "Populates" | Query
    Traits -->| "Manages" | Stmt
```

**Key Structures:**
- **`SqlNode_t`**: The fundamental unit of the parse tree. It stores positions in the raw buffer (`m_iStart`, `m_iEnd`) and parsed values (integers, floats, or token types like `SPHINXQL_TOK_COUNT`) [src/searchdsql.h:39-85]().
- **`SqlStmt_t`**: Represents a complete SQL statement. It holds the statement type (`SqlStmt_e`), target index name, and the resulting `CSphQuery` object [src/searchdsql.h:141-187]().
- **`SqlParserTraits_c`**: A helper class that bridges the Bison parser with the statement vector. It handles string unescaping and error reporting via `ProcessParsingError` [src/searchdsql.cpp:176-248]().

**Sources:**
- [src/searchdsql.h:39-187]()
- [src/searchdsql.cpp:176-248]()
- [src/sphinxql.y:232-267]()

---

## SphinxQL Command Processing

Once a command is received via `COM_QUERY`, it is passed to the parser. The grammar in `sphinxql.y` defines the supported syntax.

### DML and Search (sphinxql.y)
This parser handles `SELECT`, `INSERT`, `UPDATE`, `DELETE`, and `REPLACE`.
- **SELECT**: The grammar supports complex expressions, `FACET` statements, and `JOIN` syntax [src/sphinxql.y:232-243]().
- **INSERT/REPLACE**: Collects values into `m_dInsertValues`. It performs "integrity checks" to ensure the number of values matches the schema [src/searchdsql.cpp:163-172]().
- **Keywords**: The lexer (`sphinxql.l`) recognizes a vast array of keywords including search-specific ones like `BUDGET`, `RANK`, and `WEIGHT` [src/sphinxql.l:89-192]().

### DDL Processing (ddl.y / searchdddl.cpp)
The DDL parser handles index schema modifications. It uses a specialized `DdlParser_c` which inherits from `SqlParserTraits_c`.
- **Supported Statements**: Includes `CREATE TABLE`, `DROP TABLE`, and `ALTER TABLE` [src/searchdsql.h:107-109]().
- **Specialized DDL**: Handles vector-search extensions like `ALTER ... REBUILD KNN` or `REBUILD EMBEDDINGS` [src/searchdsql.h:171-172]().

**Sources:**
- [src/searchdsql.cpp:163-172]()
- [src/searchdsql.h:88-187]()
- [src/sphinxql.y:232-243]()
- [src/sphinxql.l:89-192]()

---

## Network I/O and Polling

The MySQL protocol implementation relies on the `CSphNetLoop` poller to handle asynchronous I/O.

Title: Network Loop and Protocol Interaction
```mermaid
graph LR
    subgraph "Networking Layer (src/networking_daemon.cpp)"
        NetLoop["CSphNetLoop<br/>(Main Poller)"]
        Impl["CSphNetLoop::Impl_c<br/>(Epoll/Poll implementation)"]
        Accept["NetActionAccept_c<br/>(Listener)"]
    end

    subgraph "Protocol Layer (src/netreceive_ql.cpp)"
        QL["netreceive_ql.cpp<br/>(SqlServe)"]
    end

    NetLoop -->| "Uses" | Impl
    Impl -->| "Manages" | Accept
    Accept -->| "Dispatches to" | QL
```

### CSphNetLoop
The `CSphNetLoop` is the main poller used for serving accepts and all socket operations [src/networking_daemon.cpp:108-110]().
- **Ready Events**: The `ProcessReady` function iterates through ready events and calls `Process()` on the associated `ISphNetAction` [src/networking_daemon.cpp:216-231]().
- **New Actions**: `EnqueueNewActions` adds new socket actions planned by jobs to the poller [src/networking_daemon.cpp:201-214]().

### Result Set Formatting
After execution, results are formatted into MySQL packets:
1. **Field Definitions**: Uses `MYSQL_TYPE` enums (e.g., `eLONG`, `eFLOAT`, `eVAR_STRING`) to describe column types to the client [src/netreceive_ql.cpp:234-263]().
2. **Row Data**: Serialized into packets using length-coded binary for values [src/netreceive_ql.cpp:103-108]().
3. **Status Flags**: Reports server status such as `STATUS_IN_TRANS` or `STATUS_AUTOCOMMIT` [src/netreceive_ql.cpp:188-193]().

**Sources:**
- [src/networking_daemon.cpp:108-231]()
- [src/netreceive_ql.cpp:103-108]()
- [src/netreceive_ql.cpp:188-263]()
- [src/searchdaemon.h:188-198]()

---

# Page: HTTP JSON API

# HTTP JSON API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/build_dockers/cross/external_toolchain/Dockerfile](dist/build_dockers/cross/external_toolchain/Dockerfile)
- [dist/build_dockers/cross/external_toolchain/entry_point.sh](dist/build_dockers/cross/external_toolchain/entry_point.sh)
- [dist/build_dockers/cross/sysroots/packages_focal.txt](dist/build_dockers/cross/sysroots/packages_focal.txt)
- [src/jsonqueryfilter.cpp](src/jsonqueryfilter.cpp)
- [src/netfetch.cpp](src/netfetch.cpp)
- [src/netfetch.h](src/netfetch.h)
- [src/searchdbuddy.cpp](src/searchdbuddy.cpp)
- [src/searchdbuddy.h](src/searchdbuddy.h)
- [src/searchdhttp.h](src/searchdhttp.h)
- [src/searchdhttpcompat.cpp](src/searchdhttpcompat.cpp)
- [src/sphinxjsonquery.cpp](src/sphinxjsonquery.cpp)
- [src/sphinxjsonquery.h](src/sphinxjsonquery.h)
- [src/tokenizer/tokenizerbase2.cpp](src/tokenizer/tokenizerbase2.cpp)
- [test/test_334/exc.txt](test/test_334/exc.txt)
- [test/test_334/model.bin](test/test_334/model.bin)
- [test/test_334/test.xml](test/test_334/test.xml)
- [test/test_336/model.bin](test/test_336/model.bin)
- [test/test_336/test.xml](test/test_336/test.xml)
- [test/test_422/model.bin](test/test_422/model.bin)
- [test/test_422/test.xml](test/test_422/test.xml)
- [test/test_454/model.bin](test/test_454/model.bin)
- [test/test_454/test.xml](test/test_454/test.xml)

</details>



This document describes Manticore Search's HTTP JSON API, which provides a REST-like interface for executing queries and data manipulation operations. The API supports native Manticore JSON syntax, SQL-over-HTTP, and Elasticsearch-compatible endpoints.

---

## Overview

The HTTP JSON API is primarily implemented in [src/searchdhttp.cpp]() and [src/sphinxjsonquery.cpp](). It handles client requests through a variety of endpoints, supporting:

- **Full-text search** via structured JSON query syntax.
- **CRUD operations** (Insert, Replace, Update, Delete) via JSON.
- **SQL execution** through `/sql` and `/cli_json` endpoints.
- **Elasticsearch compatibility** for migration and integration with tools like Kibana.
- **Bulk operations** for high-throughput data ingestion.

The API typically listens on a port defined with the `http` protocol (e.g., `listen = 9308:http` in the `searchd` configuration).

**Sources:** [src/searchdhttp.cpp:1-40](), [src/searchdhttp.h:123-125]()

---

## HTTP Endpoints

Manticore maps incoming URI paths to specific internal handlers using the `g_dEndpoints` registry and the `EHTTP_ENDPOINT` enumeration.

### Endpoint Registry and Routing

```mermaid
graph TB
    subgraph "Endpoint Definitions (g_dEndpoints)"
        E1["index.html"]
        E2["/sql"]
        E3["/search /json/search"]
        E4["/index /json/index"]
        E5["/create /json/create"]
        E6["/insert /json/insert"]
        E7["/replace /json/replace"]
        E8["/update /json/update"]
        E9["/delete /json/delete"]
        E10["/bulk /json/bulk"]
        E11["/pq /json/pq"]
        E12["/cli"]
        E13["/cli_json"]
        E14["/_bulk"]
    end
    
    subgraph "Code Entities"
        Parser["StrToHttpEndpoint()"]
        Enum["EHTTP_ENDPOINT"]
        Handler["ProcessHttpQuery()"]
    end
    
    E2 & E3 & E6 & E13 & E14 --> Parser
    Parser --> Enum
    Enum --> Handler
```

### Primary Endpoints Table

| Endpoint | HTTP Method | Internal Enum | Purpose |
|----------|-------------|---------------|---------|
| `/sql` | POST, GET | `EHTTP_ENDPOINT::SQL` | Execute SELECT queries; returns ES-like JSON. |
| `/cli_json` | POST, GET | `EHTTP_ENDPOINT::CLI_JSON` | Execute any SQL; returns Manticore array JSON. |
| `/search` | POST | `EHTTP_ENDPOINT::SEARCH` | Native JSON full-text search. |
| `/insert` | POST | `EHTTP_ENDPOINT::INSERT` | Insert document(s) via JSON. |
| `/update` | POST | `EHTTP_ENDPOINT::UPDATE` | Update document(s) via JSON. |
| `/_bulk` | POST | `EHTTP_ENDPOINT::BULK_ES` | Elasticsearch-compatible NDJSON bulk API. |
| `/pq` | POST | `EHTTP_ENDPOINT::PQ` | Percolate (Persistent Query) operations. |

**Sources:** [src/searchdhttp.cpp:152-186](), [src/searchdhttp.h:112-115]()

---

## Request Processing Pipeline

The system uses a non-blocking architecture to parse and route HTTP requests. It utilizes the `http-parser` library for header and state management.

### Data Flow Architecture

```mermaid
graph TD
    Client["HTTP Client"] --> Socket["TCP Socket"]
    Socket --> NetBuf["AsyncNetInputBuffer_c"]
    
    subgraph "Parsing Layer [HttpRequestParser_c]"
        NetBuf --> Parser["HttpRequestParser_c"]
        Parser --> Ext["http_parser_execute()"]
        Ext --> Route["StrToHttpEndpoint()"]
    end
    
    subgraph "Logic Layer [ProcessHttpQuery]"
        Route -->|SEARCH| NativeSearch["sphParseJsonQuery()"]
        Route -->|SQL| SqlHandler["HandleMysqlExport()"]
        Route -->|BULK_ES| Compat["HttpCompatHandler_c"]
    end
    
    NativeSearch --> TreeBuilder["QueryTreeBuilder_c"]
    TreeBuilder --> Exec["Query Execution"]
    SqlHandler --> Exec
    
    Exec --> Format["sphEncodeResultJson()"]
    Format --> Reply["HttpBuildReply()"]
    Reply --> Client
```

### Stream Abstractions
Manticore implements several stream classes to handle different HTTP body types, abstracting the `AsyncNetInputBuffer_c`:
- **`RawSocketStream_c`**: Handles standard `Content-Length` bodies [src/searchdhttp.cpp:234-319]().
- **`ChunkedSocketStream_c`**: Handles `Transfer-Encoding: chunked` [src/searchdhttp.cpp:322-458]().
- **`BlobStream_c`**: Used for small, in-memory payloads or pre-buffered data [src/searchdhttp.cpp:205-232]().

**Sources:** [src/searchdhttp.cpp:468-524](), [src/searchdhttp.h:86-110]()

---

## JSON Query Language

The JSON query parser (`QueryTreeBuilder_c`) converts JSON objects into internal `XQNode_t` query trees. This class inherits from `XQParseHelper_c` [src/sphinxjsonquery.cpp:46-49]().

### Query Tree Construction

```mermaid
graph LR
    JSON["JSON Input"] --> Builder["QueryTreeBuilder_c"]
    Builder --> Tokens["TokenizerRefPtr_c"]
    
    subgraph "Internal Logic [sphinxjsonquery.cpp]"
        Builder -->|Collect| KW["CollectKeywords()"]
        KW -->|Create| Node["CreateNode()"]
        Node -->|Leaf| XQK["XQKeyword_t"]
    end
    
    XQK --> Final["XQNode_t Tree"]
```

### Supported Query Types

1.  **Match Queries**: Full-text search on specific fields or `_all`. Implemented in `QueryTreeBuilder_c::CollectKeywords` [src/sphinxjsonquery.cpp:94-177]().
2.  **Bool Queries**: Combines `must`, `should`, and `must_not` clauses.
3.  **Geo Filters**: Handled by `GeoDistInfo_c` which parses `location_anchor` and `location_source` [src/jsonqueryfilter.cpp:133-179]().
4.  **Match All**: A full-scan query equivalent to `SELECT *`.

**Special Field Handling**: The parser recognizes `_all` as a shortcut for all indexed fields via `HandleSpecialFields()` [src/sphinxjsonquery.cpp:180-194]().

**Sources:** [src/sphinxjsonquery.cpp:46-83](), [src/jsonqueryfilter.cpp:250-265]()

---

## Elasticsearch Compatibility

Manticore provides a compatibility layer for tools that expect the Elasticsearch API (e.g., Logstash, Kibana). This is primarily handled by `HttpCompatHandler_c` in [src/searchdhttpcompat.cpp]().

### Compatibility Features
- **MSearch**: Support for multi-search requests [src/searchdhttpcompat.cpp:59-60]().
- **Kibana Integration**: Handles `.kibana` internal table requests, mappings, and dashboard metadata [src/searchdhttpcompat.cpp:28-30]().
- **Bulk NDJSON**: The `/_bulk` endpoint parses newline-delimited JSON. `SplitNdJson` is the utility function for this [src/searchdhttp.cpp:132]().
- **Index Mappings**: Supports `mappings` and `properties` blocks to dynamically create or verify schemas [src/searchdhttpcompat.cpp:94-174]().

**Sources:** [src/searchdhttpcompat.cpp:43-77](), [src/searchdhttp.h:132-133]()

---

## Response Formatting

Manticore generates different JSON structures based on the endpoint and the requested format.

### ES-Style Response (`/sql`, `/search`)
Contains `took`, `timed_out`, and a `hits` object. The `sphEncodeResultJson` function handles this conversion [src/sphinxjsonquery.h:97]().

### Manticore Array Format (`/cli_json`)
Returns a list of result sets with explicit column type definitions, used by the interactive CLI and administrative tools.

### CRUD Result Encoders
- `sphEncodeInsertResultJson`: Encodes successful insertion metadata [src/sphinxjsonquery.h:98]().
- `sphEncodeDeleteResultJson`: Encodes affected rows for deletions [src/sphinxjsonquery.h:100]().
- `sphEncodeResultError`: Standardized error structure containing `error` and `status` fields [src/sphinxjsonquery.h:109-111]().

**Sources:** [src/sphinxjsonquery.h:91-105](), [src/searchdhttp.h:155-161]()

---

## Buddy Plugin Integration

The HTTP API can route requests to "Buddy" (a sidecar PHP process) for extended features like fuzzy search, backup, or autocomplete.

- **Detection**: `searchd` checks for the `X-Manticore-Buddy` header or specific query options during request parsing [src/searchdhttp.h:33]().
- **Process Management**: Buddy is managed as a child process using `boost::process`. The state is tracked via `BuddyState_e` [src/searchdbuddy.cpp:54-62]().
- **Communication**: Manticore acts as a proxy, forwarding requests to the Buddy URL (`g_sUrlBuddy`) [src/searchdbuddy.cpp:46]().
- **Logging**: Output from Buddy's pipe is captured and redirected to the main daemon log via `DaemonLogBuddyLine` [src/searchdbuddy.cpp:174-196]().

**Sources:** [src/searchdbuddy.cpp:43-86](), [src/searchdhttp.h:33-34]()

---

# Page: Binary Protocol (SphinxAPI)

# Binary Protocol (SphinxAPI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/libsphinxclient/CMakeLists.txt](api/libsphinxclient/CMakeLists.txt)
- [api/libsphinxclient/smoke.cmake](api/libsphinxclient/smoke.cmake)
- [api/libsphinxclient/smoke_data.csv](api/libsphinxclient/smoke_data.csv)
- [api/libsphinxclient/smoke_ref.txt](api/libsphinxclient/smoke_ref.txt)
- [api/libsphinxclient/smoke_test.conf](api/libsphinxclient/smoke_test.conf)
- [api/libsphinxclient/sphinxclient.c](api/libsphinxclient/sphinxclient.c)
- [api/libsphinxclient/sphinxclient.h](api/libsphinxclient/sphinxclient.h)
- [api/libsphinxclient/test.c](api/libsphinxclient/test.c)
- [api/ruby/lib/sphinx/client.rb](api/ruby/lib/sphinx/client.rb)
- [api/ruby/lib/sphinx/request.rb](api/ruby/lib/sphinx/request.rb)
- [api/sphinxapi.php](api/sphinxapi.php)
- [cmake/fixup_test_name.cmake](cmake/fixup_test_name.cmake)
- [src/accumulator.cpp](src/accumulator.cpp)
- [src/accumulator.h](src/accumulator.h)
- [src/client_task_info.cpp](src/client_task_info.cpp)
- [src/client_task_info.h](src/client_task_info.h)
- [src/net_action_accept.cpp](src/net_action_accept.cpp)
- [src/netreceive_api.cpp](src/netreceive_api.cpp)
- [src/netreceive_api.h](src/netreceive_api.h)
- [src/netreceive_http.cpp](src/netreceive_http.cpp)
- [src/netreceive_http.h](src/netreceive_http.h)
- [src/netreceive_ql.cpp](src/netreceive_ql.cpp)
- [src/netreceive_ql.h](src/netreceive_ql.h)
- [src/networking_daemon.cpp](src/networking_daemon.cpp)
- [src/networking_daemon.h](src/networking_daemon.h)
- [src/searchdaemon.cpp](src/searchdaemon.cpp)
- [src/searchdaemon.h](src/searchdaemon.h)
- [src/searchdhttp.cpp](src/searchdhttp.cpp)
- [src/searchdreplication.cpp](src/searchdreplication.cpp)
- [src/searchdreplication.h](src/searchdreplication.h)
- [src/task_info.cpp](src/task_info.cpp)
- [src/task_info.h](src/task_info.h)

</details>



## Purpose and Scope

The Binary Protocol, also known as SphinxAPI, is a legacy TCP-based protocol for communicating with the `searchd` daemon. It provides programmatic access to search, excerpt generation, attribute updates, and other operations through a compact binary wire format.

**Note**: This protocol is deprecated. As stated in [api/sphinxapi.php:19-29]() and [api/libsphinxclient/sphinxclient.c:13-16](), SphinxQL or HTTP JSON APIs are strongly recommended instead. The SphinxAPI protocol is maintained for backward compatibility but does not expose all modern features.

For information about other client interfaces, see:
- MySQL Protocol: [6.1 MySQL Protocol and SphinxQL]()
- HTTP APIs: [6.2 HTTP JSON API]()
- MySQL Storage Engine: [6.4 MySQL Storage Engine (ha_sphinx)]()

---

## Protocol Architecture

### Command Set

The protocol defines primary commands for client-server communication. The server-side mapping of command IDs to names is managed in `g_sCommands` [src/searchdaemon.cpp:50-53]().

| Command | Code | Version | Purpose |
|---------|------|---------|---------|
| `SEARCHD_COMMAND_SEARCH` | 0 | 0x127 | Execute fulltext search queries |
| `SEARCHD_COMMAND_EXCERPT` | 1 | 0x104 | Generate highlighted text excerpts |
| `SEARCHD_COMMAND_UPDATE` | 2 | 0x104 | Update document attributes |
| `SEARCHD_COMMAND_KEYWORDS` | 3 | 0x102 | Tokenize and analyze keywords |
| `SEARCHD_COMMAND_PERSIST` | 4 | N/A | Enable persistent connection mode |
| `SEARCHD_COMMAND_STATUS` | 5 | 0x101 | Retrieve daemon status information |
| `SEARCHD_COMMAND_FLUSHATTRS` | 7 | 0x100 | Flush pending attribute updates |
| `SEARCHD_COMMAND_SUGGEST` | 15 | 0x102 | Get search suggestions |

**Sources**: [src/searchdaemon.h:145-164](), [api/sphinxapi.php:36-52](), [api/libsphinxclient/sphinxclient.c:73-81](), [src/searchdaemon.cpp:50-53]()

### Protocol Handshake and Server-Side Dispatch

When a connection is accepted, the `NetActionAccept_c` handler probes the incoming bytes to determine the protocol. If the binary protocol is detected, it dispatches to `ApiServe`.

"Natural Language to Code Entity Space: API Handshake"
```mermaid
sequenceDiagram
    participant Client as "SphinxClient"
    participant Accept as "NetActionAccept_c"
    participant API as "ApiServe (netreceive_api.cpp)"
    participant Session as "ClientSession_c"

    Client->>Accept: TCP Connect (Port 9312)
    Accept->>API: MultiServe -> ApiServe
    Note right of API: Handshake Phase
    API->>Client: Send SPHINX_SEARCHD_PROTO (1)
    Client->>API: Send Client Version (e.g. 1)
    API->>Session: SetProto(Proto_e::SPHINX)
    
    loop Command Loop
        Client->>API: [Cmd:2][Ver:2][Len:4][Body:Len]
        API->>API: Validate Cmd & Length
        API->>API: HandleCommand (Search/Update/etc)
        API->>Client: [Status:2][Ver:2][Len:4][Response]
    end
```

**Sources**: [src/net_action_accept.cpp:112-148](), [src/netreceive_api.cpp:20-72](), [src/netreceive_api.cpp:135-158]()

### Status Codes

Responses from `searchd` include status codes indicating success, failure, or warnings:

| Status | Code | Meaning |
|--------|------|---------|
| `SEARCHD_OK` | 0 | Request succeeded, response follows |
| `SEARCHD_ERROR` | 1 | Permanent error occurred |
| `SEARCHD_RETRY` | 2 | Temporary error, client should retry |
| `SEARCHD_WARNING` | 3 | Request succeeded with warnings |

**Sources**: [api/sphinxapi.php:54-58](), [api/libsphinxclient/sphinxclient.h:28-35]()

---

## Connection Model

### Lifecycle and Networking

The binary protocol is served within the `CSphNetLoop` event loop. Incoming requests are managed by `ISphNetAction` implementations. The network loop uses `NetPooller_c` to handle asynchronous I/O events [src/networking_daemon.cpp:127-135]().

"Natural Language to Code Entity Space: Network Handling"
```mermaid
classDiagram
    class ISphNetAction {
        <<interface>>
        +Process()
        +NetLoopDestroying()
    }
    class NetActionAccept_c {
        +ProcessAccept()
    }
    class CSphNetLoop {
        -Impl_c m_pImpl
        +SetListeners()
    }
    class AsyncNetBuffer_c {
        +ReadFrom()
        +Flush()
        +Probe()
    }
    class ClientTaskInfo_t {
        +SetTaskState()
        +GetVip()
    }
    
    ISphNetAction <|-- NetActionAccept_c
    NetActionAccept_c ..> AsyncNetBuffer_c : creates
    CSphNetLoop o-- ISphNetAction
    NetActionAccept_c ..> ClientTaskInfo_t : tracks
```

**Sources**: [src/networking_daemon.h:36-53](), [src/net_action_accept.cpp:150-158](), [src/networking_daemon.cpp:111-124](), [src/net_action_accept.cpp:166-201]()

### Persistent Connections

The `SEARCHD_COMMAND_PERSIST` command enables connection reuse. The server checks the `GetPersistent()` flag in the `ClientSession_c` to determine whether to close the socket or wait for the next command. The session is managed via `session::Info()` [src/net_action_accept.cpp:114-115]().

**Sources**: [src/netreceive_api.cpp:85-130](), [src/client_task_info.h:139-140](), [src/net_action_accept.cpp:114-115]()

---

## Request and Response Formats

### Data Encoding

The protocol uses a custom binary serialization format where integers and lengths are encoded in network byte order (big-endian).

*   **64-bit Integers**: Encoded as two 32-bit words. On 32-bit PHP systems, this involves manual factoring using `bcmath` or floats to avoid precision loss [api/sphinxapi.php:151-197]().
*   **Floats**: Encoded by packing the float into a machine-order string, unpacking as a long, and then repacking in network order [api/sphinxapi.php:1123-1128]().
*   **Update Types**: The protocol supports updating `INT`, `MVA32`, `STRING`, and `JSON` attributes [src/searchdaemon.h:171-178]().

### Packet Structure

Both requests and responses share a similar header structure:

| Field | Size | Description |
|-------|------|-------------|
| Command/Status | 2 bytes | The command ID (request) or status code (response) |
| Version | 2 bytes | Protocol version of the command |
| Length | 4 bytes | Length of the body following the header |
| Body | `Length` bytes | Command-specific payload |

**Sources**: [src/netreceive_api.cpp:135-138](), [api/sphinxapi.php:690-704]()

---

## Implementation Details (Server-Side)

### `ApiServe` Function

Located in `netreceive_api.cpp`, this function is the entry point for all binary protocol sessions. It handles:
1.  **Handshake**: Exchanging `SPHINX_SEARCHD_PROTO` and validating client version [src/netreceive_api.cpp:37-59]().
2.  **Command Dispatch**: Reading the 8-byte header and then the body [src/netreceive_api.cpp:97-138]().
3.  **Maintenance Check**: Rejecting non-VIP connections if the server is in maintenance mode [src/netreceive_api.cpp:24-25]().
4.  **Crash Recovery**: Storing the current query in `GlobalCrashQueryGetRef()` so that if the process crashes during execution, the offending query can be identified [src/netreceive_api.cpp:170-175]().

### Throttling and Timeouts

The binary protocol respects several global timeouts:
*   `g_iClientTimeoutS`: General client timeout [src/netreceive_api.cpp:15]().
*   `g_iReadTimeoutS`: Timeout for reading the next command [src/netreceive_api.cpp:87]().
*   Throttling is applied at the listener level via `g_iThrottleAccept` [src/net_action_accept.cpp:34]().

**Sources**: [src/netreceive_api.cpp:15-87](), [src/net_action_accept.cpp:34]()

---

## Client Libraries

### C Library (`libsphinxclient`)

The C library provides a stateful `sphinx_client` structure. It manages memory via a linked list of allocations (`head_alloc`) to ensure cleanup.

**Key Structure Members**:
*   `sock`: The active socket descriptor [api/libsphinxclient/sphinxclient.c:195]().
*   `reqs[]`: Buffer for batching multiple queries (`AddQuery`) [api/libsphinxclient/sphinxclient.c:186]().
*   `filters`: Array of `st_filter` structures for query filtering [api/libsphinxclient/sphinxclient.c:162]().

**Sources**: [api/libsphinxclient/sphinxclient.c:126-197]()

### PHP Library (`sphinxapi.php`)

The PHP library is a standalone script that does not require C extensions. It defines all protocol constants (e.g., `SEARCHD_COMMAND_SEARCH`, `SPH_MATCH_EXTENDED2`) and implements the binary packing logic manually.

**Sources**: [api/sphinxapi.php:37-116]()

---

## Testing and Quality Assurance

The binary protocol is tested using a "smoke test" suite. The suite executes a series of predefined commands against a live `searchd` instance and compares the output against a reference file.

**Test Cases Include**:
*   `test_excerpt`: Validating snippet generation [api/libsphinxclient/smoke_ref.txt:3-8]().
*   `test_keywords`: Checking keyword tokenization and frequency counts [api/libsphinxclient/smoke_ref.txt:21-27]().
*   `test_update`: Verifying real-time attribute updates [api/libsphinxclient/smoke_ref.txt:153-155]().
*   `test_group_by`: Testing complex grouping and counting logic [api/libsphinxclient/smoke_ref.txt:86-122]().

**Sources**: [api/libsphinxclient/smoke_ref.txt:1-201]()

---

# Page: MySQL Storage Engine (ha_sphinx)

# MySQL Storage Engine (ha_sphinx)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/indexer.1](doc/indexer.1)
- [doc/indextool.1](doc/indextool.1)
- [doc/searchd.1](doc/searchd.1)
- [mysqlse/CMakeLists.txt](mysqlse/CMakeLists.txt)
- [mysqlse/Makefile.am](mysqlse/Makefile.am)
- [mysqlse/gen_data.php](mysqlse/gen_data.php)
- [mysqlse/ha_sphinx.cc](mysqlse/ha_sphinx.cc)
- [mysqlse/ha_sphinx.h](mysqlse/ha_sphinx.h)
- [mysqlse/make-patch.sh](mysqlse/make-patch.sh)
- [mysqlse/plug.in](mysqlse/plug.in)
- [mysqlse/sphinx.5.0.22.diff](mysqlse/sphinx.5.0.22.diff)
- [mysqlse/sphinx.5.0.27.diff](mysqlse/sphinx.5.0.27.diff)
- [mysqlse/sphinx.5.0.37.diff](mysqlse/sphinx.5.0.37.diff)

</details>



## Purpose and Scope

The `ha_sphinx` storage engine is a MySQL/MariaDB plugin that enables native integration between MySQL servers and Manticore Search. It allows MySQL to query Manticore indexes directly through standard SQL `SELECT` statements, with search parameters passed via special comment syntax in the `WHERE` clause. The engine translates MySQL table operations into **SphinxAPI binary protocol** requests and returns search results as MySQL result sets.

This page covers the storage engine's architecture, connection string parsing, query translation, and data structures. It primarily documents the implementation in `mysqlse/ha_sphinx.cc` and `mysqlse/ha_sphinx.h`.

**Note**: The `ha_sphinx` engine is primarily a read-only interface for querying Manticore. Write operations (`INSERT`/`REPLACE`) are supported via a specific `sphinxql://` connection scheme that re-routes commands to a SphinxQL-compatible listener.

## Architecture Overview

The `ha_sphinx` storage engine implements the MySQL `handler` interface [mysqlse/ha_sphinx.h:30-156](). It acts as a client to the `searchd` daemon, using either the binary SphinxAPI protocol (typically port 9312) or the MySQL protocol (SphinxQL, typically port 9306) for writes.

### System Integration and Code Entities

The following diagram bridges the MySQL storage engine concepts to the specific C++ classes and functions in the `mysqlse/` directory.

```mermaid
graph TB
    subgraph "MySQL Server Space"
        THD["THD (MySQL Thread)"]
        Table["TABLE / TABLE_SHARE"]
    end

    subgraph "ha_sphinx Code Entities"
        Handler["ha_sphinx class<br/>(ha_sphinx.h:30)"]
        Share["CSphSEShare<br/>(ha_sphinx.cc:289)"]
        TLS["CSphSEThreadTable<br/>(ha_sphinx.cc:426)"]
        Query["CSphSEQuery<br/>(ha_sphinx.cc:539)"]
    end

    subgraph "Communication Layer"
        Connect["ConnectAPI()<br/>(ha_sphinx.cc:1266)"]
        Build["BuildRequest()<br/>(ha_sphinx.cc:1787)"]
        Unpack["UnpackSchema()<br/>(ha_sphinx.cc:2118)"]
    end

    subgraph "External"
        searchd["searchd daemon"]
    end

    THD --> Handler
    Table --> Share
    Handler --> Share
    Handler --> TLS
    Handler --> Query
    Query --> Build
    Handler --> Connect
    Connect --> searchd
    Handler --> Unpack
```
**Sources**: [mysqlse/ha_sphinx.h:30-156](), [mysqlse/ha_sphinx.cc:289-633](), [mysqlse/ha_sphinx.cc:1266-2118]()

### Handler Lifecycle

The engine follows the standard MySQL storage engine lifecycle, implementing methods for opening tables, initializing scans, and fetching rows.

```mermaid
graph LR
    Open["ha_sphinx::open()<br/>(ha_sphinx.cc:1864)"]
    RndInit["ha_sphinx::rnd_init()<br/>(ha_sphinx.cc:2273)"]
    RndNext["ha_sphinx::rnd_next()<br/>(ha_sphinx.cc:2349)"]
    RndEnd["ha_sphinx::rnd_end()<br/>(ha_sphinx.cc:2615)"]
    Close["ha_sphinx::close()<br/>(ha_sphinx.cc:2098)"]

    Open --> RndInit
    RndInit --> RndNext
    RndNext --> RndNext
    RndNext --> RndEnd
    RndEnd --> Close
```
**Sources**: [mysqlse/ha_sphinx.cc:1864-2615]()

## Connection String Parsing

Connection strings are provided during `CREATE TABLE` via the `CONNECTION` attribute. The engine supports three formats, parsed by `ParseUrl()` [mysqlse/ha_sphinx.cc:998-1172]().

| Scheme | Target Protocol | Default Port | Example |
| :--- | :--- | :--- | :--- |
| `sphinx://` | SphinxAPI (Binary) | 9312 | `sphinx://127.0.0.1:9312/index_name` |
| `sphinxql://` | MySQL (SphinxQL) | 9306 | `sphinxql://127.0.0.1:9306/index_name` |
| `unix://` | Unix Domain Socket | N/A | `unix:///tmp/manticore.sock:index_name` |

**Implementation Detail**: The parser extracts the host, port, and target index name into the `CSphSEShare` structure [mysqlse/ha_sphinx.cc:1060-1145](). If `sphinxql://` is used, the `m_bSphinxQL` flag is set to `true` [mysqlse/ha_sphinx.cc:1143](), which changes how `write_row()` behaves.

**Sources**: [mysqlse/ha_sphinx.cc:998-1172](), [mysqlse/ha_sphinx.cc:143-149]()

## Data Structures

### CSphSEShare
The `CSphSEShare` struct [mysqlse/ha_sphinx.cc:289-350]() represents metadata shared across all threads accessing the same MySQL table. It contains:
*   Connection parameters (`m_sHost`, `m_iPort`, `m_sSocket`).
*   The target index name (`m_sIndex`).
*   Table schema information (`m_sTableField`, `m_eTableFieldType`).
*   A reference counter (`m_iUseCount`) for memory management.

### CSphSEThreadTable
A thread-local structure [mysqlse/ha_sphinx.cc:426-462]() that tracks state for a specific MySQL connection. It stores the query string extracted from the `WHERE` clause and result statistics (e.g., total matches, query time).

### CSphSEQuery
The core class for building the binary request [mysqlse/ha_sphinx.cc:539-633](). It manages:
*   **Filters**: Up to 32 filters (`SPHINXSE_MAX_FILTERS`) [mysqlse/ha_sphinx.cc:141]().
*   **Sorting**: Supports relevance, attribute-based, and extended sorting [mysqlse/ha_sphinx.cc:167-177]().
*   **Grouping**: Group-by functionality [mysqlse/ha_sphinx.cc:211-219]().

## Query Translation and Execution

### Translation Flow (Natural Language to Binary)

When a user executes a SQL query, `ha_sphinx` translates the `WHERE` clause into a binary packet.

```mermaid
graph TD
    SQL["SELECT * FROM table WHERE query='search terms; mode=extended'"]
    
    subgraph "Parsing Phase"
        GetField["GetTls()->m_sQuery<br/>(ha_sphinx.cc:2287)"]
        NewQuery["CSphSEQuery constructor<br/>(ha_sphinx.cc:1266)"]
        Parse["CSphSEQuery::Parse()<br/>(ha_sphinx.cc:1413)"]
    end
    
    subgraph "Request Phase"
        BuildReq["BuildRequest()<br/>(ha_sphinx.cc:1787)"]
        SendDword["SendDword(SEARCHD_COMMAND_SEARCH)<br/>(ha_sphinx.cc:1801)"]
        SendString["SendString(m_sIndex)<br/>(ha_sphinx.cc:1812)"]
    end
    
    SQL --> GetField
    GetField --> NewQuery
    NewQuery --> Parse
    Parse --> BuildReq
    BuildReq --> SendDword
    SendDword --> SendString
```
**Sources**: [mysqlse/ha_sphinx.cc:1266-1812](), [mysqlse/ha_sphinx.cc:2287]()

### Result Processing (`rnd_next`)

The `rnd_next()` function [mysqlse/ha_sphinx.cc:2349-2613]() iterates through matches returned by `searchd`.
1.  It reads the document ID and weight [mysqlse/ha_sphinx.cc:2385-2401]().
2.  It iterates through attributes, mapping Sphinx attribute values to the MySQL `record[0]` buffer [mysqlse/ha_sphinx.cc:2416-2593]().
3.  It handles various attribute types, including integers, floats, timestamps, and multi-valued attributes (MVA) [mysqlse/ha_sphinx.cc:221-234]().

**Sources**: [mysqlse/ha_sphinx.cc:2349-2613](), [mysqlse/ha_sphinx.cc:221-234]()

## Write Operations (`write_row`)

The engine supports `INSERT` and `REPLACE` if the table was created with a `sphinxql://` connection string.

1.  **Check Scheme**: `write_row()` checks if `m_bSphinxQL` is set [mysqlse/ha_sphinx.cc:2629]().
2.  **SQL Generation**: It generates a standard SQL string (e.g., `REPLACE INTO index (id, attr) VALUES (...)`) [mysqlse/ha_sphinx.cc:2660-2720]().
3.  **Direct Connection**: It uses a standard MySQL client connection (`mysql_real_connect`) to send this command to the Manticore SphinxQL port [mysqlse/ha_sphinx.cc:2734-2746]().

**Sources**: [mysqlse/ha_sphinx.cc:2622-2757]()

## Monitoring and Statistics

Users can retrieve search statistics using `SHOW ENGINE SPHINX STATUS` [mysqlse/ha_sphinx.cc:814-931](). This returns:
*   `stats`: A string containing total matches, found matches, and query time [mysqlse/ha_sphinx.cc:876]().
*   `words`: A list of words found and their respective document/hit counts [mysqlse/ha_sphinx.cc:887]().

The statistics are populated in `UnpackStats()` [mysqlse/ha_sphinx.cc:2172-2207]() after a successful search request.

**Sources**: [mysqlse/ha_sphinx.cc:814-931](), [mysqlse/ha_sphinx.cc:2172-2207]()

---

# Page: Client Libraries

# Client Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/libsphinxclient/CMakeLists.txt](api/libsphinxclient/CMakeLists.txt)
- [api/libsphinxclient/smoke.cmake](api/libsphinxclient/smoke.cmake)
- [api/libsphinxclient/smoke_data.csv](api/libsphinxclient/smoke_data.csv)
- [api/libsphinxclient/smoke_ref.txt](api/libsphinxclient/smoke_ref.txt)
- [api/libsphinxclient/smoke_test.conf](api/libsphinxclient/smoke_test.conf)
- [api/libsphinxclient/sphinxclient.c](api/libsphinxclient/sphinxclient.c)
- [api/libsphinxclient/sphinxclient.h](api/libsphinxclient/sphinxclient.h)
- [api/libsphinxclient/test.c](api/libsphinxclient/test.c)
- [api/ruby/lib/sphinx/client.rb](api/ruby/lib/sphinx/client.rb)
- [api/ruby/lib/sphinx/request.rb](api/ruby/lib/sphinx/request.rb)
- [api/sphinxapi.php](api/sphinxapi.php)
- [cmake/fixup_test_name.cmake](cmake/fixup_test_name.cmake)

</details>



## Overview

This page documents the official client libraries for Manticore Search that communicate using the **legacy Binary Protocol (SphinxAPI)**. These libraries provide programmatic access to `searchd` from various programming languages including PHP, C, Ruby, Python, Java, and others.

**Important**: The Binary Protocol and these client libraries are deprecated. For new applications, use [SphinxQL via the MySQL Protocol](6.1) or the [HTTP JSON API](6.2) instead. The binary protocol is maintained for backward compatibility only.

For information about the binary protocol itself, see [Binary Protocol (SphinxAPI)](6.3). For the MySQL storage engine integration, see [MySQL Storage Engine (ha_sphinx)](6.4).

Sources: [api/sphinxapi.php:18-30](), [api/libsphinxclient/sphinxclient.c:13-16](), [api/ruby/lib/sphinx/client.rb:27-30]()

## Available Client Libraries

Manticore Search provides official client libraries in multiple languages, all implementing the same binary protocol:

| Language | Location | Primary Class/Structure | Default Port |
|----------|----------|------------------------|--------------|
| PHP | `api/sphinxapi.php` | `SphinxClient` | 9312 |
| C | `api/libsphinxclient/sphinxclient.c` | `sphinx_client` (struct) | 9312 |
| Ruby | `api/ruby/lib/sphinx/client.rb` | `Sphinx::Client` | 9312 |

All libraries share common characteristics:
- Binary protocol communication on port 9312 (configurable) [api/libsphinxclient/sphinxclient.c:226]().
- Protocol version negotiation during connection [api/libsphinxclient/sphinxclient.c:217]().
- Support for queries, excerpts, updates, keywords, and status commands [api/sphinxapi.php:36-43]().
- Structured result sets with attributes and metadata [api/libsphinxclient/sphinxclient.h:139-160]().

Sources: [api/sphinxapi.php:424-531](), [api/libsphinxclient/sphinxclient.c:206-289](), [api/ruby/lib/sphinx/client.rb:182-220]()

## Architecture Overview

The following diagram maps the relationship between high-level client applications and the low-level code entities that handle the binary communication.

**Natural Language to Code Entity Space**
Title: Client Library Communication Flow
```mermaid
graph TB
    subgraph "Client Application Layer"
        PHPApp["PHP Application"]
        CApp["C/C++ Application"]
        RubyApp["Ruby Application"]
    end
    
    subgraph "Client Library Layer (Code Entities)"
        PHPLib["class SphinxClient<br/>api/sphinxapi.php"]
        CLib["struct st_sphinx_client<br/>api/libsphinxclient/sphinxclient.c"]
        RubyLib["class Sphinx::Client<br/>api/ruby/lib/sphinx/client.rb"]
    end
    
    subgraph "Binary Protocol Commands"
        SEARCH["SEARCHD_COMMAND_SEARCH (0)"]
        EXCERPT["SEARCHD_COMMAND_EXCERPT (1)"]
        UPDATE["SEARCHD_COMMAND_UPDATE (2)"]
        KEYWORDS["SEARCHD_COMMAND_KEYWORDS (3)"]
        STATUS["SEARCHD_COMMAND_STATUS (5)"]
    end
    
    subgraph "Manticore searchd"
        BinHandler["Binary Protocol Handler<br/>Port 9312"]
        Executor["Query Execution Pipeline"]
    end
    
    PHPApp --> PHPLib
    CApp --> CLib
    RubyApp --> RubyLib
    
    PHPLib --> SEARCH
    CLib --> EXCERPT
    RubyLib --> UPDATE
    
    SEARCH --> BinHandler
    EXCERPT --> BinHandler
    UPDATE --> BinHandler
    KEYWORDS --> BinHandler
    STATUS --> BinHandler
    
    BinHandler --> Executor
```
Sources: [api/sphinxapi.php:36-43](), [api/libsphinxclient/sphinxclient.c:73-81](), [api/ruby/lib/sphinx/client.rb:52-62]()

## PHP Client Library (SphinxClient)

### Class Structure

The PHP client is implemented in `api/sphinxapi.php` as the `SphinxClient` class. It maintains per-client settings and per-query settings, building binary requests for transmission to `searchd`.

**Key Components**:
- **Connection Management**: `_Connect()`, `_Send()`, `_GetResponse()` [api/sphinxapi.php:618-687]().
- **Query Methods**: `Query()`, `AddQuery()`, `RunQueries()` [api/sphinxapi.php:1103-1280]().
- **Utility Methods**: `BuildExcerpts()`, `UpdateAttributes()`, `BuildKeywords()`, `Status()` [api/sphinxapi.php:1315-1480]().
- **Configuration Methods**: `SetServer()`, `SetLimits()`, `SetMatchMode()`, `SetRankingMode()`, `SetSortMode()`, `SetFilter()`.

### Binary Packing Functions

PHP uses custom functions to handle 64-bit integers across 32-bit and 64-bit platforms, ensuring compatibility regardless of `PHP_INT_SIZE`.

- `sphPackI64($v)`: Packs a signed 64-bit integer using `pack("NN", ...)` [api/sphinxapi.php:151-197]().
- `sphPackU64($v)`: Packs an unsigned 64-bit integer [api/sphinxapi.php:200-246]().
- `sphUnpackI64($v)`: Unpacks a signed 64-bit integer from binary data [api/sphinxapi.php:301-344]().
- `sphUnpackU64($v)`: Unpacks an unsigned 64-bit integer [api/sphinxapi.php:347-384]().

Sources: [api/sphinxapi.php:150-391](), [api/sphinxapi.php:424-531](), [api/sphinxapi.php:618-687]()

## C Client Library (libsphinxclient)

### Structure and API

The C library is implemented in `api/libsphinxclient/sphinxclient.c` with the public interface defined in `sphinxclient.h`. It uses an opaque `sphinx_client` structure to maintain state.

**Core Functions**:

| Function | Purpose |
|----------|---------|
| `sphinx_create` | Create client instance with `copy_args` flag [api/libsphinxclient/sphinxclient.c:206](). |
| `sphinx_destroy` | Free client resources and linked allocations [api/libsphinxclient/sphinxclient.c:303](). |
| `sphinx_set_server` | Configure host and port [api/libsphinxclient/sphinxclient.c:321](). |
| `sphinx_query` | Execute search query and return `sphinx_result` [api/libsphinxclient/sphinxclient.c:835](). |
| `sphinx_build_excerpts` | Generate snippets for document arrays [api/libsphinxclient/sphinxclient.c:1104](). |
| `sphinx_update_attributes` | Update attribute values for specific doc IDs [api/libsphinxclient/sphinxclient.c:1301](). |

Sources: [api/libsphinxclient/sphinxclient.h:197-258](), [api/libsphinxclient/sphinxclient.c:206-289]()

### Client and Result Mapping

Title: C API Result Mapping
```mermaid
graph LR
    subgraph "Internal State"
        ClientStruct["struct st_sphinx_client<br/>api/libsphinxclient/sphinxclient.c"]
    end
    
    subgraph "Result Data"
        ResultStruct["struct st_sphinx_result<br/>api/libsphinxclient/sphinxclient.h"]
        WordInfo["struct st_sphinx_wordinfo<br/>api/libsphinxclient/sphinxclient.h"]
    end
    
    ClientStruct -- "returns" --> ResultStruct
    ResultStruct -- "contains" --> WordInfo
    
    ResultStruct --> matches["num_matches"]
    ResultStruct --> total["total_found"]
    ResultStruct --> attrs["attr_names / attr_types"]
```
Sources: [api/libsphinxclient/sphinxclient.c:126-197](), [api/libsphinxclient/sphinxclient.h:131-160]()

### Building and Smoke Testing

The C library includes a CMake build configuration and a "smoke test" suite that compares output against `smoke_ref.txt`.

- **Build**: `add_library ( sphinxclient STATIC sphinxclient.c )` [api/libsphinxclient/CMakeLists.txt:21]().
- **Test Execution**: The `smoke.cmake` script runs `indexer`, starts `searchd`, and executes `testcli` [api/libsphinxclient/smoke.cmake:11-15]().
- **Verification**: Uses `compare_files` to ensure the API output matches the known good reference [api/libsphinxclient/smoke.cmake:16]().

Sources: [api/libsphinxclient/CMakeLists.txt:20-52](), [api/libsphinxclient/smoke.cmake:1-22](), [api/libsphinxclient/smoke_ref.txt:1-50]()

## Ruby Client Library

The Ruby implementation in `api/ruby/lib/sphinx/client.rb` provides a `Sphinx::Client` class. It utilizes a separate `Sphinx::Request` helper for binary serialization.

**Key Components**:
- **Configuration**: Default host `localhost`, port `9312` [api/ruby/lib/sphinx/client.rb:184-185]().
- **Serialization**: Uses `Sphinx::Request` to pack integers, strings, and arrays into the binary format [api/ruby/lib/sphinx/request.rb:10-32]().
- **API Methods**: Implements `Query`, `BuildExcerpts`, and `UpdateAttributes` [api/ruby/lib/sphinx/client.rb:20-25]().

Sources: [api/ruby/lib/sphinx/client.rb:48-220](), [api/ruby/lib/sphinx/request.rb:1-50]()

## Protocol Constants and Enumerations

All client libraries define the same protocol constants to ensure interoperability with `searchd`.

### Command and Version Constants
The libraries use command IDs and version hex codes for protocol negotiation:
- `SEARCHD_COMMAND_SEARCH`: 0 [api/sphinxapi.php:37]().
- `VER_COMMAND_SEARCH`: 0x120 (PHP) [api/sphinxapi.php:46](), 0x11E (C) [api/libsphinxclient/sphinxclient.c:217]().
- `SEARCHD_COMMAND_EXCERPT`: 1 [api/sphinxapi.php:38]().
- `VER_COMMAND_EXCERPT`: 0x104 [api/sphinxapi.php:47]().

### Attribute and Filter Types
| Constant | Value | Description |
|----------|-------|-------------|
| `SPH_ATTR_INTEGER` | 1 | 32-bit signed integer [api/sphinxapi.php:97](). |
| `SPH_ATTR_FLOAT` | 5 | 32-bit float [api/sphinxapi.php:101](). |
| `SPH_ATTR_BIGINT` | 6 | 64-bit signed integer [api/sphinxapi.php:102](). |
| `SPH_ATTR_MULTI` | 0x40000001 | MVA (Multi-Valued Attribute) [api/sphinxapi.php:106](). |
| `SPH_FILTER_VALUES` | 0 | Filter by set of values [api/sphinxapi.php:90](). |
| `SPH_FILTER_RANGE` | 1 | Filter by integer range [api/sphinxapi.php:91](). |

Sources: [api/sphinxapi.php:36-123](), [api/libsphinxclient/sphinxclient.h:28-110](), [api/ruby/lib/sphinx/client.rb:52-180]()

## Migration Path

The official stance on these libraries is that they are deprecated in favor of SQL-based or REST-based interaction.

- **Warning**: "As of 2015, we strongly recommend to use either SphinxQL or REST APIs rather than the native SphinxAPI." [api/sphinxapi.php:20-21]().
- **Maintenance**: The libraries are kept for legacy support, but new features are primarily exposed via SphinxQL and the JSON API [api/sphinxapi.php:23-26]().

Sources: [api/sphinxapi.php:18-31](), [api/libsphinxclient/sphinxclient.c:13-16]()

---

# Page: Extended Features

# Extended Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deps.txt](deps.txt)
- [dist/build_dockers/cross/external_toolchain/Dockerfile](dist/build_dockers/cross/external_toolchain/Dockerfile)
- [dist/build_dockers/cross/external_toolchain/entry_point.sh](dist/build_dockers/cross/external_toolchain/entry_point.sh)
- [dist/build_dockers/cross/sysroots/packages_focal.txt](dist/build_dockers/cross/sysroots/packages_focal.txt)
- [src/netfetch.cpp](src/netfetch.cpp)
- [src/netfetch.h](src/netfetch.h)
- [src/searchdbuddy.cpp](src/searchdbuddy.cpp)
- [src/searchdbuddy.h](src/searchdbuddy.h)
- [src/searchdhttp.h](src/searchdhttp.h)
- [test/clt-tests/buddy-plugins/test-enable-disable-buddy-plugin.rec](test/clt-tests/buddy-plugins/test-enable-disable-buddy-plugin.rec)
- [test/clt-tests/buddy-plugins/test-facet-with-option-fuzzy.rec](test/clt-tests/buddy-plugins/test-facet-with-option-fuzzy.rec)
- [test/clt-tests/buddy-plugins/test-fuzzy-search-dist-table.rec](test/clt-tests/buddy-plugins/test-fuzzy-search-dist-table.rec)
- [test/clt-tests/buddy-plugins/test-fuzzy-search.rec](test/clt-tests/buddy-plugins/test-fuzzy-search.rec)
- [test/clt-tests/buddy-plugins/test-fuzzy-trailing-semicolon.rec](test/clt-tests/buddy-plugins/test-fuzzy-trailing-semicolon.rec)
- [test/clt-tests/bugs/fuzzy-preserve-distance-exact-words.rec](test/clt-tests/bugs/fuzzy-preserve-distance-exact-words.rec)

</details>



## Purpose and Scope

This document covers advanced search capabilities and extensions in Manticore Search that go beyond core full-text indexing and retrieval. These features include the "Buddy" plugin architecture for extending SQL functionality, fuzzy matching and autocomplete, vector-based K-Nearest Neighbors (KNN) search, hybrid search combining text and vectors, and conversational AI capabilities.

For information about core indexing and storage, see [Index Types and Structure](#4.1). For query processing fundamentals, see [Query Execution Pipeline](#3.2). For ranking algorithms, see [Ranking and Sorting](#3.3).

---

## Buddy Plugin System

The Buddy plugin system is a sidecar architecture where a secondary process (the "Buddy" daemon) handles specialized tasks that are better suited for high-level implementation or require external dependencies. It communicates with the main `searchd` process via an internal HTTP protocol.

### Architecture and Lifecycle

The `searchd` daemon manages the lifecycle of the Buddy process, including starting, monitoring, and restarting it if it fails. The communication is handled using asynchronous pipes and a dedicated IO context.

```mermaid
graph TB
    subgraph "searchd Process Space"
        S_START["BuddyStart()"] -- "spawn" --> G_BUDDY["g_pBuddy (boost::process::child)"]
        S_TASK["Buddy Loop Task"] -- "monitor" --> G_BUDDY
        S_PIPE["g_pPipe (async_pipe)"] -- "read stderr/stdout" --> S_LOG["DaemonLogBuddyLine()"]
    end

    subgraph "Code Entities"
        CS_BUDDY["searchdbuddy.cpp"]
        CS_HTTP["searchdhttp.cpp"]
        CS_COMPAT["searchdhttp.h"]
    end

    G_BUDDY -- "Logs" --> S_PIPE
    S_LOG -- "sphInfo" --> LOG_FILE["searchd.log"]
```

**Sources**: [src/searchdbuddy.cpp:43-62](), [src/searchdbuddy.cpp:186-196](), [src/searchdbuddy.h:18-22]()

### Buddy Query Routing

When `searchd` receives a query (SQL or HTTP), it determines if the request should be handled by the core engine or forwarded to Buddy. This is common for commands like `CALL AUTOCOMPLETE`, `CALL SUGGEST`, or backup operations.

| Function | Role |
|----------|------|
| `IsBuddyQuery()` | Checks if a query's options or endpoint target Buddy. |
| `ProcessHttpQueryBuddy()` | Forwards HTTP requests to the Buddy URL (`g_sUrlBuddy`). |
| `ProcessSqlQueryBuddy()` | Forwards SQL-wrapped requests to the Buddy daemon. |

**Sources**: [src/searchdbuddy.cpp:45-46](), [src/searchdbuddy.h:21-26](), [src/searchdhttp.h:33-34]()

### Available Plugins

Buddy functionality is modularized into plugins, managed as external dependencies.

*   **Fuzzy/Autocomplete**: Logic for `CALL AUTOCOMPLETE` and `CALL SUGGEST`.
*   **Backup**: Integration with `manticore-backup` tool.
*   **Conversational**: Logic for `CALL CHAT`.
*   **Sharding**: Logic for distributing data across clusters.

**Sources**: [deps.txt:1-6]()

For details, see [Buddy Plugin System](#7.1).

---

## Fuzzy Search and Autocomplete

Fuzzy search allows for approximate matching (handling typos), while Autocomplete provides real-time suggestions. These features leverage the Buddy system to process dictionary-based expansions.

### Mechanics
Fuzzy matching typically requires the index to have `min_infix_len` or `min_prefix_len` enabled to allow for substring expansion. In SQL, this is often triggered by the `OPTION fuzzy=1` flag.

*   **Fuzzy Search**: Implemented by expanding query terms into a set of similar terms based on Levenshtein distance.
*   **Autocomplete**: Uses `CALL AUTOCOMPLETE()` to find completions for a given prefix within an index.

**Sources**: [test/clt-tests/buddy-plugins/test-fuzzy-search.rec:12-25](), [test/clt-tests/buddy-plugins/test-fuzzy-search.rec:38-39](), [test/clt-tests/bugs/fuzzy-preserve-distance-exact-words.rec:1-3]()

For details, see [Fuzzy Search and Autocomplete](#7.2).

---

## K-Nearest Neighbors (KNN) Search

KNN search enables vector similarity queries. Manticore Search supports storing high-dimensional vectors and performing efficient searches using HNSW (Hierarchical Navigable Small World) graphs.

### Vector Configuration
Vectors are stored in attributes defined in the schema. The system uses specialized libraries to handle the underlying vector storage and distance calculations.

```mermaid
graph LR
    subgraph "Natural Language Space"
        USER_Q["'Find similar documents'"]
    end

    subgraph "Code Entity Space"
        KNN_SET["KnnSearchSettings_t"]
        MCL_EMB["MCL Embeddings Integration"]
        KNN_LIB["knnlib.cpp / knnmisc.cpp"]
    end

    USER_Q --> MCL_EMB
    MCL_EMB -- "Vector" --> KNN_SET
    KNN_SET --> KNN_LIB
```

**Sources**: [deps.txt:3](), [src/searchdbuddy.h:18-26]()

For details, see [K-Nearest Neighbors (KNN) Search](#7.3).

---

## Hybrid Search and Joining

Hybrid search combines the strengths of traditional BM25 full-text search with KNN vector search. Results are typically merged using Reciprocal Rank Fusion (RRF) to provide a unified ranking.

### Hybrid Pipeline
*   **RRF Scoring**: Combines different search signals into a single score.
*   **Joins**: Support for `INNER JOIN` and `LEFT JOIN` between tables, managed by `joinsorter.cpp`.

**Sources**: [src/searchdhttp.h:128-132](), [test/clt-tests/buddy-plugins/test-facet-with-option-fuzzy.rec:8-13]()

For details, see [Hybrid Search and Joining](#7.4).

---

## Conversational Search (AI/LLM)

Manticore Search integrates with Large Language Models (LLMs) to provide conversational search capabilities through the `CALL CHAT` command.

### Conversational Flow
1.  **Context Retrieval**: Uses KNN to find relevant documents (RAG).
2.  **LLM Interaction**: Sends the query and retrieved context to an LLM provider.
3.  **History Management**: Maintains conversation state for multi-turn interactions.

For details, see [Conversational Search (AI/LLM)](#7.5).

---

## Full-Text Search Operators and Features

The core of Manticore's power lies in its sophisticated full-text query language, supporting boolean logic, proximity, and field-specific overrides.

### Operators Table
| Operator | Description | Subsystem |
|----------|-------------|-----------|
| `&`, `\|`, `!` | AND, OR, NOT boolean logic | `sphinxquery/` |
| `"..."~N` | Proximity search (within N words) | `tokenizer/` |
| `@field` | Field-level search | `CSphSchema` |
| `NEAR/N` | Proximity operator | `sphinxquery/` |

**Sources**: [test/clt-tests/buddy-plugins/test-fuzzy-search.rec:38](), [test/clt-tests/buddy-plugins/test-fuzzy-search.rec:65-71]()

For details, see [Full-Text Search Operators and Features](#7.6).

---

## Integrations

Manticore Search provides compatibility layers to integrate with existing ecosystems, most notably the Elasticsearch-compatible HTTP API.

### Elasticsearch Compatibility
The `HttpHandler_c` and `HttpCompatBaseHandler_c` classes in `searchdhttp.h` facilitate the translation of Elasticsearch-style JSON requests into internal Manticore operations.

*   **Bulk API**: Supports `_bulk` endpoints in NDJSON format.
*   **External Tools**: Compatible with Grafana, Kibana, and DBeaver.
*   **Data Ingestion**: Integrates with Kafka, Logstash, and Filebeat.

**Sources**: [src/searchdhttp.h:138-148](), [src/searchdhttp.h:166-170](), [src/searchdhttp.h:131-132]()

For details, see [Integrations](#7.7).

---

# Page: Buddy Plugin System

# Buddy Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/build_dockers/cross/external_toolchain/Dockerfile](dist/build_dockers/cross/external_toolchain/Dockerfile)
- [dist/build_dockers/cross/external_toolchain/entry_point.sh](dist/build_dockers/cross/external_toolchain/entry_point.sh)
- [dist/build_dockers/cross/sysroots/packages_focal.txt](dist/build_dockers/cross/sysroots/packages_focal.txt)
- [src/netfetch.cpp](src/netfetch.cpp)
- [src/netfetch.h](src/netfetch.h)
- [src/searchdbuddy.cpp](src/searchdbuddy.cpp)
- [src/searchdbuddy.h](src/searchdbuddy.h)
- [src/searchdhttp.h](src/searchdhttp.h)
- [src/searchdhttpcompat.cpp](src/searchdhttpcompat.cpp)
- [src/sphinxjsonquery.cpp](src/sphinxjsonquery.cpp)
- [src/sphinxjsonquery.h](src/sphinxjsonquery.h)
- [src/tokenizer/tokenizerbase2.cpp](src/tokenizer/tokenizerbase2.cpp)
- [test/test_334/exc.txt](test/test_334/exc.txt)
- [test/test_334/model.bin](test/test_334/model.bin)
- [test/test_334/test.xml](test/test_334/test.xml)
- [test/test_454/model.bin](test/test_454/model.bin)
- [test/test_454/test.xml](test/test_454/test.xml)

</details>



## Purpose and Scope

The Buddy plugin system is an external component architecture that extends Manticore Search's SQL and HTTP capabilities beyond the core `searchd` daemon. Buddy acts as a sidecar process that intercepts and processes queries requiring high-level logic not implemented in the C++ core, such as fuzzy search, autocomplete, MySQL compatibility layers, and table sharding coordination.

This document covers the implementation details in `searchdbuddy.cpp`, the communication protocol between `searchd` and the Buddy process, and the HTTP compatibility layer in `searchdhttpcompat.cpp`.

## Architecture and Lifecycle

Buddy is implemented as a managed child process. It is started by `searchd` during initialization and monitored throughout the daemon's lifecycle.

### Process Management
The Buddy process is managed using `boost::process`. `searchd` maintains a pipe to capture Buddy's stdout/stderr and redirect it to the main daemon log with a `[BUDDY]` prefix.

- **Startup**: Handled by `BuddyStart()` in [src/searchdbuddy.cpp:18](). It determines the binary path via `BuddyGetPath()` [src/searchdbuddy.cpp:85]() and spawns the process using `boost::process::child` [src/searchdbuddy.cpp:43]().
- **Monitoring**: The daemon reads from an asynchronous pipe `g_pPipe` [src/searchdbuddy.cpp:53](). The function `ReadFromPipe()` [src/searchdbuddy.cpp:232]() parses Buddy's output to transition the state from `STARTING` to `WORK`.
- **State Machine**: Buddy's lifecycle is tracked via `BuddyState_e` [src/searchdbuddy.cpp:54-61](): `NONE`, `STARTING`, `WORK`, `STOPPED`, `FAILED`.
- **Restart Logic**: If Buddy fails, `searchd` attempts to restart it up to `g_iRestartMax` (3) times [src/searchdbuddy.cpp:68]().

### Versioning
Buddy versions are tracked within the daemon. The current implementation expects Buddy version 3 [src/searchdbuddy.cpp:71]().

**Sources:** [src/searchdbuddy.cpp:13-86]()

## Communication Protocol

Communication between `searchd` and Buddy is strictly over HTTP. Even internal SQL commands routed to Buddy are encapsulated in HTTP requests.

### Data Flow: Natural Language to Code Entity Space

The following diagram traces a query from a network listener to the Buddy integration points in the code.

```mermaid
graph TD
    subgraph "Network Space"
        Client["Client (MySQL/HTTP)"]
    end

    subgraph "searchd Core (C++)"
        Listener["NetListener"]
        ReqParser["HttpRequestParser_c"]
        BuddyCheck["IsBuddyQuery()"]
        HttpProc["ProcessHttpQueryBuddy()"]
        SqlProc["ProcessSqlQueryBuddy()"]
    end

    subgraph "Buddy Space (External)"
        BuddyProc["Buddy PHP Process"]
        FuzzyPlugin["Fuzzy Plugin"]
        ShardPlugin["Sharding Plugin"]
    end

    Client -->|"SQL Query"| Listener
    Listener --> ReqParser
    ReqParser -->|"Check Options/Syntax"| BuddyCheck
    
    BuddyCheck -->|"HTTP Context"| HttpProc
    BuddyCheck -->|"SQL Context"| SqlProc
    
    HttpProc -->|"HTTP POST /sql"| BuddyProc
    SqlProc -->|"Internal HTTP Request"| BuddyProc
    
    BuddyProc --> FuzzyPlugin
    BuddyProc --> ShardPlugin
```
**Sources:** [src/searchdbuddy.cpp:232-243](), [src/searchdhttp.h:21-34](), [src/searchdbuddy.h:21-26]()

### Routing Logic
The decision to route to Buddy is made in `IsBuddyQuery()` [src/searchdbuddy.h:23](). Routing occurs if:
1. The query contains specific options like `fuzzy=1`.
2. The statement is a `CALL AUTOCOMPLETE` or `CALL SUGGEST`.
3. The table is a distributed sharded table.
4. The request is directed to a compatibility endpoint like `_bulk` [test/test_454/test.xml:53-54]().

## HTTP Compatibility Layer

The `HttpCompatHandler_c` class in `searchdhttpcompat.cpp` provides an emulation layer for Elasticsearch-style APIs. This layer often interacts with Buddy to provide advanced mapping and indexing features.

### Key Implementation Details
- **Mapping Translation**: `CreateKbnTable()` [src/searchdhttpcompat.cpp:94-174]() translates complex JSON mappings into Manticore schema definitions, handling `text`, `keyword`, and `integer` types.
- **Bulk Processing**: Supports `_bulk` operations [src/searchdhttpcompat.cpp:60](). It handles NDJSON (Newline Delimited JSON) via `SplitNdJson()` [src/searchdhttp.h:132]().
- **Kibana Support**: Specifically handles `.kibana` internal tables [src/searchdhttpcompat.cpp:28-30]().

### Compatibility Flow

```mermaid
graph TB
    subgraph "searchdhttpcompat.cpp"
        Handler["HttpCompatHandler_c::Process"]
        EP["ProcessEndpoints()"]
        Bulk["ProcessMSearch() / _bulk"]
        Mapping["CreateKbnTable()"]
    end

    subgraph "searchd Core"
        Schema["CSphSchema"]
        RT["RtIndex_c"]
    end

    EP --> Bulk
    Bulk --> Mapping
    Mapping -->|"Generate RT Schema"| Schema
    Schema -->|"Create Table"| RT
```
**Sources:** [src/searchdhttpcompat.cpp:43-174](), [src/searchdhttp.h:112-164]()

## Core Plugins and Features

Buddy facilitates several key features through its plugin architecture:

### 1. Fuzzy Search
Triggers when `OPTION fuzzy=1` is present. Buddy expands the search terms based on Levenshtein distance before passing them back to the core engine. This is handled via the `ProcessHttpQueryBuddy()` entry point [src/searchdbuddy.cpp:25]().

### 2. Autocomplete and Suggest
Handled via `CALL AUTOCOMPLETE`. Buddy analyzes the dictionary and provides completions. Integration is defined in `searchdbuddy.h` [src/searchdbuddy.h:25-26]().

### 3. Sharding and Replication
Buddy manages the logic for distributed `INSERT` and `ALTER` operations on sharded tables. It coordinates writes across multiple physical shards using the `ProcessSqlQueryBuddy()` function [src/searchdbuddy.cpp:26]().

### 4. Backup/Restore
Implements the `BACKUP` command logic, coordinating file-level operations and metadata snapshots.

| Feature | Trigger | Code Path |
| :--- | :--- | :--- |
| **Fuzzy** | `OPTION fuzzy=1` | `ProcessHttpQueryBuddy()` [src/searchdbuddy.h:25]() |
| **Bulk** | `POST /_bulk` | `HttpCompatHandler_c::Process()` [src/searchdhttpcompat.cpp:47]() |
| **SQL Integration** | `CALL ...` | `ProcessSqlQueryBuddy()` [src/searchdbuddy.h:26]() |

## Integration and Diagnostics

### Logging
Buddy logs are integrated into `searchd.log`. The function `DaemonLogBuddyLine()` [src/searchdbuddy.cpp:174]() ensures that multi-line Buddy output is correctly formatted and prefixed with `[BUDDY]`.

### Version Status
Users can verify Buddy's status via the `g_sStatusVersion` string [src/searchdbuddy.cpp:73]().

### Environment Variables
- `MANTICORE_BUDDY_TIMEOUT`: Controls the maximum startup timeout (default 3s) [src/searchdbuddy.cpp:69]().
- `MANTICORE_LOG_ES_COMPAT`: Enables verbose logging for Elasticsearch compatibility events [src/searchdhttpcompat.cpp:35]().
- `MANTICORE_CURL_LIB`: Allows overriding the `libcurl` path used for Buddy communication [src/netfetch.cpp:136]().

**Sources:** [src/searchdbuddy.cpp:174-196](), [src/searchdhttpcompat.cpp:35-40](), [src/netfetch.cpp:136-152]()

---

# Page: Fuzzy Search and Autocomplete

# Fuzzy Search and Autocomplete

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deps.txt](deps.txt)
- [manual/chinese/Searching/Spell_correction.md](manual/chinese/Searching/Spell_correction.md)
- [manual/english/Searching/Spell_correction.md](manual/english/Searching/Spell_correction.md)
- [manual/russian/Searching/Spell_correction.md](manual/russian/Searching/Spell_correction.md)
- [test/clt-tests/buddy-plugins/test-enable-disable-buddy-plugin.rec](test/clt-tests/buddy-plugins/test-enable-disable-buddy-plugin.rec)
- [test/clt-tests/buddy-plugins/test-facet-with-option-fuzzy.rec](test/clt-tests/buddy-plugins/test-facet-with-option-fuzzy.rec)
- [test/clt-tests/buddy-plugins/test-fuzzy-search-dist-table.rec](test/clt-tests/buddy-plugins/test-fuzzy-search-dist-table.rec)
- [test/clt-tests/buddy-plugins/test-fuzzy-search.rec](test/clt-tests/buddy-plugins/test-fuzzy-search.rec)
- [test/clt-tests/buddy-plugins/test-fuzzy-trailing-semicolon.rec](test/clt-tests/buddy-plugins/test-fuzzy-trailing-semicolon.rec)
- [test/clt-tests/bugs/fuzzy-preserve-distance-exact-words.rec](test/clt-tests/bugs/fuzzy-preserve-distance-exact-words.rec)
- [test/clt-tests/core/call-suggest-force-bigrams.rec](test/clt-tests/core/call-suggest-force-bigrams.rec)
- [test/test_218/model.bin](test/test_218/model.bin)
- [test/test_218/test.xml](test/test_218/test.xml)
- [test/test_256/model.bin](test/test_256/model.bin)
- [test/test_256/test.xml](test/test_256/test.xml)
- [test/test_326/model.bin](test/test_326/model.bin)
- [test/test_326/test.xml](test/test_326/test.xml)
- [test/test_360/model.bin](test/test_360/model.bin)

</details>



## Purpose and Scope

This document describes Manticore Search's fuzzy search and autocomplete capabilities, which enable approximate string matching and query suggestion. These features are implemented through the **Buddy Plugin System** and core dictionary features, allowing users to find results even when queries contain typos or to get search suggestions as they type.

For information about the overall buddy plugin architecture and how plugins are registered, see [Buddy Plugin System](#7.1). For details on full-text search operators and query syntax, see [Full-Text Search Operators and Features](#7.6).

## Overview

Manticore Search provides several mechanisms for handling spelling errors and providing suggestions:

*   **Fuzzy Search**: Enables approximate matching of search terms using Levenshtein distance. Activated using `OPTION fuzzy=1` in SELECT queries.
*   **Autocomplete**: Provides query suggestions based on partial input. Invoked using the `CALL AUTOCOMPLETE()` stored procedure.
*   **Spell Correction (Suggest API)**: Provides alternative words or corrected sentences based on the index dictionary. Invoked via `CALL SUGGEST` and `CALL QSUGGEST`.

Both Fuzzy Search and Autocomplete are implemented as buddy plugins and require the `min_infix_len` index setting to be configured. `CALL SUGGEST` requires `dict=keywords` and `min_infix_len`.

| Feature | Activation Method | Requirement |
| :--- | :--- | :--- |
| Fuzzy Search | `SELECT ... WHERE MATCH('term') OPTION fuzzy=1` | `min_infix_len` + Buddy |
| Autocomplete | `CALL AUTOCOMPLETE('prefix', 'table')` | `min_infix_len` + Buddy |
| Suggest | `CALL SUGGEST('word', 'table')` | `dict=keywords` + `min_infix_len` |
| QSuggest | `CALL QSUGGEST('sentence', 'table')` | `dict=keywords` + `min_infix_len` |

Sources: [test/clt-tests/buddy/test-fuzzy-search-non-min-infix-len.rec:8-12](), [deps.txt:2](), [manual/english/Searching/Spell_correction.md:203-213]()

## Requirements and Configuration

### Minimum Infix Length Requirement
Substring indexing is mandatory for fuzzy matching and prefix completion. The `min_infix_len` setting enables the generation of infix tokens in the index.

**Setting min_infix_len at Table Creation**:
```sql
CREATE TABLE my_table (
    id BIGINT,
    content TEXT
) min_infix_len='3' dict='keywords';
```

[test/test_256/test.xml:35-36]() demonstrates a typical configuration for spell correction:
```xml
index plain1
{
    dict = keywords
    min_infix_len = 3
}
```

**Error Behavior Without min_infix_len**:
[test/clt-tests/buddy/test-fuzzy-search-non-min-infix-len.rec:8]() shows that attempting autocomplete without `min_infix_len` configured produces:
`ERROR 1064 (42000) at line 1: Autocomplete requires min_infix_len to be set`

Sources: [test/clt-tests/buddy/test-fuzzy-search-non-min-infix-len.rec:6-12](), [test/test_256/test.xml:35-36]()

## Query Processing Flow

### Fuzzy Search and Autocomplete Query Interception

The following diagram bridges the Natural Language space to the Code Entity space, showing how queries are routed through the `searchd` daemon and the `Buddy` subsystem.

```mermaid
graph TB
    Client["Client Application"]
    Protocol["NetReceive_c (MySQL/HTTP)"]
    Parser["SqlStmt_t (sphinxql.y)"]
    BuddyCheck{"Buddy::IsBuddyRequired?"}
    BuddyHTTP["Buddy::Dispatch (HTTP)"]
    FuzzyPlugin["buddy-plugin-fuzzy"]
    AutocompletePlugin["buddy-plugin-autocomplete"]
    CoreSearch["CSphIndex::Search"]
    Response["Query Response"]
    
    Client -->|"SELECT ... OPTION fuzzy=1"| Protocol
    Client -->|"CALL AUTOCOMPLETE(...)"| Protocol
    Protocol --> Parser
    Parser --> BuddyCheck
    
    BuddyCheck -->|"fuzzy=1 detected"| BuddyHTTP
    BuddyCheck -->|"CALL AUTOCOMPLETE"| BuddyHTTP
    BuddyCheck -->|"Standard query"| CoreSearch
    
    BuddyHTTP -->|"Fuzzy request"| FuzzyPlugin
    BuddyHTTP -->|"Autocomplete request"| AutocompletePlugin
    
    FuzzyPlugin -->|"Modified query"| CoreSearch
    AutocompletePlugin -->|"Suggestion queries"| CoreSearch
    
    CoreSearch --> Response
    Response --> Client
```

Sources: [test/clt-tests/buddy/test-fuzzy-search-non-min-infix-len.rec:6-17](), [deps.txt:2]()

## Fuzzy Search Implementation

### Usage Syntax
Fuzzy search is activated by adding `OPTION fuzzy=1` to any SELECT query with a MATCH clause. It allows for typos and keyboard layout mismatches.

```sql
SELECT * FROM mytable 
WHERE MATCH('someting') 
OPTION fuzzy=1, layouts='us,ru', distance=2;
```

### Options
*   `distance`: Maximum Levenshtein distance (default: 2). [manual/english/Searching/Spell_correction.md:175]()
*   `preserve`: If `1`, keeps original words without fuzzy matches in results (useful for short words/proper nouns). [manual/english/Searching/Spell_correction.md:176]()
*   `layouts`: Keyboard layouts for detecting errors like "ghbdtn" instead of "привет". [manual/english/Searching/Spell_correction.md:177]()

Sources: [manual/english/Searching/Spell_correction.md:41-51](), [test/clt-tests/bugs/fuzzy-preserve-distance-exact-words.rec:17-23]()

## Spell Correction (CALL SUGGEST)

`CALL SUGGEST` and `CALL QSUGGEST` are built-in commands for dictionary-based suggestions. They return suggested keywords, Levenshtein distance, and document frequency (`docs`).

### Differences
*   `CALL SUGGEST`: Returns suggestions for the **first** word in the input. [manual/chinese/Searching/Spell_correction.md:217]()
*   `CALL QSUGGEST`: Returns suggestions for the **last** word in the input, often used for "Did you mean?" sentence suggestions. [manual/chinese/Searching/Spell_correction.md:216]()

### Implementation Details
The system uses n-grams (trigrams for words length ≥6, bigrams for shorter words or if `force_bigrams` is set) to find candidates in the `dict=keywords` dictionary. [manual/chinese/Searching/Spell_correction.md:232]()

[test/test_256/model.bin:13-14]() illustrates the output:
```sql
CALL SUGGEST ( 'taster', 'plain1')
-- Result: tester (distance 1, docs 5), tested (distance 2, docs 1), rester (distance 2, docs 1)
```

Sources: [manual/english/Searching/Spell_correction.md:203-233](), [test/test_256/model.bin:13-20]()

## Buddy Plugin Integration Architecture

The Buddy component is a separate process [deps.txt:2]() that handles the high-level logic for fuzzy expansion and autocomplete, communicating with `searchd` via an internal HTTP protocol.

```mermaid
graph LR
    subgraph "searchd Process"
        NetLoop["NetLoop_c"]
        BuddyClient["BuddyClient_c"]
    end
    
    subgraph "Buddy Process (PHP/Swoole)"
        HttpServer["Swoole HTTP Server"]
        Router["Plugin Router"]
        Fuzzy["Fuzzy Plugin"]
        AutoC["Autocomplete Plugin"]
    end
    
    NetLoop -->|"SQL Query"| BuddyClient
    BuddyClient -->|"HTTP POST /sql"| HttpServer
    HttpServer --> Router
    Router --> Fuzzy
    Router --> AutoC
    Fuzzy -->|"Internal SQL"| NetLoop
    AutoC -->|"Internal SQL"| NetLoop
```

Sources: [deps.txt:2](), [test/clt-tests/buddy-plugins/test-fuzzy-search.rec:1-12]()

## Configuration Examples

### Example: Creating a Table for Spell Correction
```sql
CREATE TABLE products(title text) 
min_infix_len='2' 
dict='keywords' 
index_exact_words='1';
```
Sources: [manual/chinese/Searching/Spell_correction.md:238-239](), [test/test_256/test.xml:60-69]()

### Distributed Fuzzy Search
Fuzzy search is supported on distributed tables. The Buddy plugin coordinates the request across agents. [test/clt-tests/buddy-plugins/test-fuzzy-search-dist-table.rec:1-10]()

## Troubleshooting

| Error Message | Cause | Solution |
| :--- | :--- | :--- |
| `Autocomplete requires min_infix_len to be set` | Missing infix settings. | Set `min_infix_len` to 2 or more. |
| `Fuzzy search requires min_infix_len to be set` | Missing infix settings. | Set `min_infix_len` to 2 or more. |
| `dict=keywords is required` | Using `dict=crc` or `dict=keywords_32k`. | Change `dict` to `keywords` in config. |

Sources: [test/clt-tests/buddy/test-fuzzy-search-non-min-infix-len.rec:8-12](), [manual/chinese/Searching/Spell_correction.md:213]()

---

# Page: K-Nearest Neighbors (KNN) Search

# K-Nearest Neighbors (KNN) Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/GetColumnar.cmake](cmake/GetColumnar.cmake)
- [manual/chinese/Creating_a_table/Data_types.md](manual/chinese/Creating_a_table/Data_types.md)
- [manual/chinese/Creating_a_table/Local_tables/Plain_and_real-time_table_settings.md](manual/chinese/Creating_a_table/Local_tables/Plain_and_real-time_table_settings.md)
- [manual/chinese/Searching/KNN.md](manual/chinese/Searching/KNN.md)
- [manual/chinese/Updating_table_schema_and_settings.md](manual/chinese/Updating_table_schema_and_settings.md)
- [manual/english/Creating_a_table/Data_types.md](manual/english/Creating_a_table/Data_types.md)
- [manual/english/Creating_a_table/Local_tables/Plain_and_real-time_table_settings.md](manual/english/Creating_a_table/Local_tables/Plain_and_real-time_table_settings.md)
- [manual/english/Searching/KNN.md](manual/english/Searching/KNN.md)
- [manual/english/Updating_table_schema_and_settings.md](manual/english/Updating_table_schema_and_settings.md)
- [manual/russian/Creating_a_table/Data_types.md](manual/russian/Creating_a_table/Data_types.md)
- [manual/russian/Creating_a_table/Local_tables/Plain_and_real-time_table_settings.md](manual/russian/Creating_a_table/Local_tables/Plain_and_real-time_table_settings.md)
- [manual/russian/Searching/KNN.md](manual/russian/Searching/KNN.md)
- [manual/russian/Updating_table_schema_and_settings.md](manual/russian/Updating_table_schema_and_settings.md)
- [src/attrindex_merge.cpp](src/attrindex_merge.cpp)
- [src/attrindex_merge.h](src/attrindex_merge.h)
- [src/knnmisc.cpp](src/knnmisc.cpp)
- [src/knnmisc.h](src/knnmisc.h)
- [src/replication/serialize.cpp](src/replication/serialize.cpp)
- [test/clt-tests/core/test-alter-rebuild-knn.rec](test/clt-tests/core/test-alter-rebuild-knn.rec)
- [test/clt-tests/replication/test-auto-embeddings-replication.rec](test/clt-tests/replication/test-auto-embeddings-replication.rec)
- [test/test_298/model.bin](test/test_298/model.bin)
- [test/test_298/test.xml](test/test_298/test.xml)
- [test/test_489/model.bin](test/test_489/model.bin)
- [test/test_489/test.xml](test/test_489/test.xml)

</details>



## Purpose and Scope

This page documents the K-Nearest Neighbors (KNN) search functionality in Manticore Search, which enables vector similarity search for applications such as semantic search, recommendation systems, image similarity, and embedding-based retrieval. Manticore supports approximate nearest neighbor search using the HNSW (Hierarchical Navigable Small World) algorithm, integrated via the Manticore Columnar Library (MCL).

The implementation covers vector attribute configuration, HNSW index building, distance-based ranking, and an advanced **auto-embeddings** system that automatically generates vectors from text using local or remote Machine Learning models.

**Sources:** [src/knnmisc.cpp:1-10](), [manual/english/Searching/KNN.md:1-12]()

---

## Architecture and Components

The KNN ecosystem is split between the Manticore core (for query orchestration and attribute management) and the Columnar/KNN libraries (for specialized storage and graph traversal).

### Core KNN Components

| Component | File | Responsibility |
|-----------|------|----------------|
| `knnlib` | `knnlib.cpp` | Core HNSW implementation, distance metrics (L2, IP, Cosine), and quantization logic. |
| `knnmisc` | [src/knnmisc.cpp:1-29]() | Integration layer: distance expressions (`Expr_KNNDist_c`), pre-filtering logic, and model management. |
| `TableEmbeddings_c` | [src/knnmisc.cpp:38-60]() | Manages ML models for a specific table, handling model loading and retrieval via `m_hModels`. |
| `EmbeddingsSrc_c` | [src/knnmisc.cpp:63-110]() | Stores source data used to generate embeddings during the `INSERT` process. |
| `AttrMerger_c::Impl_c` | [src/attrindex_merge.cpp:32-96]() | Orchestrates KNN index rebuilding and merging during segment merges. |

### System Integration Diagram

The following diagram illustrates how natural language concepts (Embeddings, Models) map to specific code entities within the Manticore architecture.

```mermaid
graph TD
    subgraph "Natural Language / User Space"
        UserQuery["Vector Search Query"]
        AutoEmb["Auto-Embeddings"]
        Model["ML Model (BERT/OpenAI)"]
    end

    subgraph "Manticore Code Space"
        CSphQuery["CSphQuery<br/>(m_dKnnSettings)"]
        TableEmb["TableEmbeddings_c<br/>(knnmisc.cpp)"]
        DistExpr["Expr_KNNDist_c<br/>(knnmisc.cpp)"]
        KNNLib["knn::KNNIndex_i<br/>(knnlib.cpp)"]
        MCL["Manticore Columnar Library<br/>(lib_manticore_knn.so)"]
    end

    UserQuery --> CSphQuery
    AutoEmb --> TableEmb
    Model --> TableEmb
    CSphQuery --> DistExpr
    DistExpr --> KNNLib
    KNNLib --> MCL
```

**Sources:** [src/knnmisc.cpp:38-60](), [src/knnmisc.cpp:193-226](), [cmake/GetColumnar.cmake:18-21]()

---

## Schema and Configuration

KNN search requires `FLOAT_VECTOR` attributes. Configuration is handled via `CSphColumnInfo` and specialized KNN settings.

### KNN Attribute Properties
*   **knn_type**: Currently only `hnsw` is supported [manual/english/Searching/KNN.md:18]().
*   **knn_dims**: The dimensionality of the vector [manual/english/Searching/KNN.md:19]().
*   **hnsw_similarity**: Distance function. Supported: `L2` (Squared L2), `IP` (Inner Product), `COSINE` [manual/english/Searching/KNN.md:20-25]().
*   **hnsw_m**: Max outgoing connections in the HNSW graph (default: 16) [manual/english/Searching/KNN.md:26]().
*   **hnsw_ef_construction**: Accuracy/speed trade-off during index build (default: 200) [manual/english/Searching/KNN.md:27]().
*   **quantization**: Optional setting (e.g., `8bit`) to reduce memory footprint [test/test_298/model.bin:10]().

### Auto-Embeddings Configuration
Manticore can automatically generate vectors from text fields using `MODEL_NAME` and `FROM` parameters [manual/english/Searching/KNN.md:83-95]().

*   **Local Models**: Supports ONNX Runtime (recommended), Sentence Transformers, Qwen, Llama, Mistral, and Gemma [manual/english/Searching/KNN.md:102-111]().
*   **Remote Models**: Integration with OpenAI, Voyage, and Jina AI via API keys [manual/english/Searching/KNN.md:112-114]().

**Sources:** [manual/english/Searching/KNN.md:15-29](), [manual/english/Searching/KNN.md:83-122](), [src/knnmisc.cpp:68-71]()

---

## Data Flow: Insertion and Merging

When a document is inserted or segments are merged, the KNN index must be built or updated.

```mermaid
graph LR
    subgraph "Merge Pipeline (attrindex_merge.cpp)"
        Merge["AttrMerger_c::Impl_c::Prepare"] --> KNNBuild["BuildCreateKNN"]
        KNNBuild --> Copy["CopyMixedAttributes_T"]
        Copy --> Store["BuildStoreKNN"]
    end

    subgraph "Parallel Build (knnmisc.cpp)"
        Store --> RunParallel["RunParallelKNNStore"]
        RunParallel --> Worker["RunKNNStoreWorker"]
    end

    subgraph "MCL Library"
        Worker --> HNSW["knn::Builder_i::Add"]
    end
```

### Key Functions in the Flow
1.  **BuildCreateKNN**: Initializes the KNN builder for a specific schema and target filename [src/knnmisc.cpp:81]().
2.  **BuildStoreKNN**: Processes a batch of rows, calling iterators to fetch vector data and passing it to the HNSW builder [src/knnmisc.cpp:83]().
3.  **RunParallelKNNStore**: Orchestrates multi-threaded HNSW construction [src/knnmisc.cpp:87](). The concurrency level is determined by `GetKNNBuildConcurrency` [src/knnmisc.cpp:77]().
4.  **ParallelStoreKNN**: Specifically used during segment merges to handle large-scale graph construction [src/attrindex_merge.cpp:72]().

**Sources:** [src/knnmisc.cpp:76-88](), [src/attrindex_merge.cpp:134-145](), [src/attrindex_merge.cpp:170-185]()

---

## Query Execution and Ranking

KNN search uses a specialized expression `Expr_KNNDist_c` to calculate and rank by distance.

### Distance-Based Ranking
The `Expr_KNNDist_c` class implements the `ISphExpr` interface to provide distance values during the query's ranking phase [src/knnmisc.cpp:193-226]().

*   **Eval()**: Calculates the distance between the query anchor vector and the document vector [src/knnmisc.cpp:198]().
*   **Normalization**: For `COSINE` similarity, vectors are normalized using `NormalizeVec()` before comparison [src/knnmisc.cpp:132-141]().
*   **knn_dist()**: The SphinxQL function used to retrieve the distance value in the result set [src/knnmisc.cpp:113-116]().

### Pre-filtering
To optimize KNN search when combined with traditional filters (e.g., `WHERE tag=1`), Manticore uses `KNNPrefilter_c`. This allows the HNSW search to skip documents that don't satisfy the non-vector criteria [src/knnmisc.cpp:145-160]().

*   **IsAllowed()**: Called by the HNSW search engine to verify if a `RowID` satisfies the query's boolean filters by evaluating the filter expression on the attribute pool [src/knnmisc.cpp:172-184]().

**Sources:** [src/knnmisc.cpp:113-116](), [src/knnmisc.cpp:132-141](), [src/knnmisc.cpp:145-190](), [src/knnmisc.cpp:193-226]()

---

## Implementation Details

### Library Loading
Manticore dynamically links to the MCL modules. The `cmake/GetColumnar.cmake` script manages these dependencies:
*   `lib_manticore_knn`: Core HNSW search and indexing logic [cmake/GetColumnar.cmake:20]().
*   `lib_manticore_knn_embeddings`: Logic for local ONNX/BERT embedding generation [cmake/GetColumnar.cmake:21]().

### Search Orchestration
The search process involves creating iterators that can traverse the HNSW graph.
*   **CreateKNNIterator**: Factory function that returns a `RowidIterator_i` capable of performing approximate nearest neighbor search [src/knnmisc.cpp:89]().
*   **SetupKNNLimit**: Adjusts the `K` parameter for the KNN search based on query `LIMIT` and `MAX_MATCHES` [src/knnmisc.cpp:119-128]().

**Sources:** [cmake/GetColumnar.cmake:18-21](), [src/knnmisc.cpp:89-91](), [src/knnmisc.cpp:119-128]()

---

# Page: Hybrid Search and Joining

# Hybrid Search and Joining

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [manual/chinese/Creating_a_table/Data_types.md](manual/chinese/Creating_a_table/Data_types.md)
- [manual/chinese/Creating_a_table/Local_tables/Plain_and_real-time_table_settings.md](manual/chinese/Creating_a_table/Local_tables/Plain_and_real-time_table_settings.md)
- [manual/chinese/Searching/KNN.md](manual/chinese/Searching/KNN.md)
- [manual/chinese/Updating_table_schema_and_settings.md](manual/chinese/Updating_table_schema_and_settings.md)
- [manual/english/Creating_a_table/Data_types.md](manual/english/Creating_a_table/Data_types.md)
- [manual/english/Creating_a_table/Local_tables/Plain_and_real-time_table_settings.md](manual/english/Creating_a_table/Local_tables/Plain_and_real-time_table_settings.md)
- [manual/english/Searching/KNN.md](manual/english/Searching/KNN.md)
- [manual/english/Updating_table_schema_and_settings.md](manual/english/Updating_table_schema_and_settings.md)
- [manual/russian/Creating_a_table/Data_types.md](manual/russian/Creating_a_table/Data_types.md)
- [manual/russian/Creating_a_table/Local_tables/Plain_and_real-time_table_settings.md](manual/russian/Creating_a_table/Local_tables/Plain_and_real-time_table_settings.md)
- [manual/russian/Searching/KNN.md](manual/russian/Searching/KNN.md)
- [manual/russian/Updating_table_schema_and_settings.md](manual/russian/Updating_table_schema_and_settings.md)
- [src/columnarsort.cpp](src/columnarsort.cpp)
- [src/frontendschema.cpp](src/frontendschema.cpp)
- [src/frontendschema.h](src/frontendschema.h)
- [src/gtests/gtests_rtstuff.cpp](src/gtests/gtests_rtstuff.cpp)
- [src/indexer.cpp](src/indexer.cpp)
- [src/joinsorter.cpp](src/joinsorter.cpp)
- [src/joinsorter.h](src/joinsorter.h)
- [src/queuecreator.cpp](src/queuecreator.cpp)
- [src/searchd.cpp](src/searchd.cpp)
- [src/sphinx.cpp](src/sphinx.cpp)
- [src/sphinx.h](src/sphinx.h)
- [src/sphinxexpr.cpp](src/sphinxexpr.cpp)
- [src/sphinxexpr.h](src/sphinxexpr.h)
- [src/sphinxexpr.y](src/sphinxexpr.y)
- [src/sphinxfilter.cpp](src/sphinxfilter.cpp)
- [src/sphinxfilter.h](src/sphinxfilter.h)
- [src/sphinxint.h](src/sphinxint.h)
- [src/sphinxpq.cpp](src/sphinxpq.cpp)
- [src/sphinxpq.h](src/sphinxpq.h)
- [src/sphinxrt.cpp](src/sphinxrt.cpp)
- [src/sphinxrt.h](src/sphinxrt.h)
- [src/sphinxsearch.cpp](src/sphinxsearch.cpp)
- [src/sphinxsearch.h](src/sphinxsearch.h)
- [src/sphinxsort.cpp](src/sphinxsort.cpp)
- [src/sphinxstd.h](src/sphinxstd.h)
- [src/sphinxutils.cpp](src/sphinxutils.cpp)
- [src/sphinxutils.h](src/sphinxutils.h)
- [src/testrt.cpp](src/testrt.cpp)
- [src/tests.cpp](src/tests.cpp)
- [test/test_226/model.bin](test/test_226/model.bin)
- [test/test_226/test.xml](test/test_226/test.xml)
- [test/test_278/model.bin](test/test_278/model.bin)
- [test/test_278/test.xml](test/test_278/test.xml)
- [test/test_279/model.bin](test/test_279/model.bin)
- [test/test_279/test.xml](test/test_279/test.xml)
- [test/test_395/model.bin](test/test_395/model.bin)

</details>



Hybrid search in Manticore Search combines traditional full-text retrieval (BM25) with vector-based K-Nearest Neighbors (KNN) search using Reciprocal Rank Fusion (RRF). Additionally, the system supports relational JOIN operations (INNER and LEFT JOIN) to combine results from multiple tables during the query execution phase.

## Hybrid Search Implementation

Hybrid search is triggered when a query contains both a full-text `MATCH()` clause and a KNN vector search component. The system calculates two independent sets of scores which are then fused into a single ranking.

### Reciprocal Rank Fusion (RRF)
Manticore uses the `fusion_method` option to determine how scores are combined. The primary method implemented is Reciprocal Rank Fusion. This process ensures that documents appearing high in both result sets are promoted, even if their raw scores (BM25 vs. Euclidean/Cosine distance) are in different scales.

Key components in the hybrid flow:
*   **`hybrid_score()`**: An expression function used to retrieve the fused score in the `SELECT` list or `ORDER BY` clause [src/sphinxexpr.cpp:29]().
*   **`fusion_method`**: A query option that defines the algorithm for merging results.
*   **Ranker Integration**: The full-text ranker (e.g., `SPH_RANK_PROXIMITY_BM25`) runs in parallel or sequence with the KNN search [src/sphinx.cpp:194-207]().

### Data Flow for Hybrid Search

The following diagram illustrates how full-text and KNN results are merged within the query execution pipeline.

**Hybrid Search Execution Flow**
```mermaid
graph TD
    subgraph "Query_Parsing"
        A["SqlStmt_t"] --> B["XQQuery_t (Full-text)"]
        A --> C["KnnQuery_t (Vector)"]
    end

    subgraph "Execution_Engine"
        B --> D["ExtRanker_c (BM25)"]
        C --> E["KnnIndex_i (KNN)"]
        
        D --> F["MatchSet_A"]
        E --> G["MatchSet_B"]
        
        F --> H["RRF Fusion"]
        G --> H
    end

    subgraph "Scoring"
        H --> I["hybrid_score() Evaluation"]
        I --> J["CSphMatchQueue"]
    end
```
Sources: [src/sphinxsearch.cpp:141-155](), [src/sphinxexpr.cpp:28-29](), [src/sphinxsort.cpp:87-100]()

## Joining Functionality

Manticore Search supports `INNER JOIN` and `LEFT JOIN` syntax. Joins are processed by the `JoinSorter_c` class, which manages the relationship between the "left" (primary) table and "right" (joined) table results.

### Implementation Details
*   **`joinsorter.cpp`**: This file contains the logic for matching rows between tables. It intercepts matches from the primary table and performs lookups or scans on the joined table based on the join condition [src/joinsorter.cpp:43]().
*   **`CSphMatchSorter` Interface**: Joins are implemented as a specialized sorter. Instead of just putting matches into a priority queue, the `JoinSorter_c` resolves the join attributes first [src/sphinxsort.cpp:23](), [src/sphinxsort.cpp:180-185]().
*   **Join Execution**: The system typically uses the document ID or an attribute (often a secondary index) to perform the join lookup.

### Code Entity Mapping: Joining

This diagram maps the logical join process to the specific C++ classes responsible for the operation.

**Join Sorter Architecture**
```mermaid
classDiagram
    class ISphMatchSorter {
        <<interface>>
        +Push(CSphMatch)
        +Finalize()
    }
    class CSphMatchQueue {
        +Push(CSphMatch)
    }
    class JoinSorter_c {
        -ISphMatchSorter* m_pInnerSorter
        -CSphIndex* m_pRightTable
        +Push(CSphMatch)
    }
    
    ISphMatchSorter <|-- CSphMatchQueue
    ISphMatchSorter <|-- JoinSorter_c
    JoinSorter_c --> CSphMatchQueue : "wraps for final output"
    JoinSorter_c --> CSphIndex : "queries RightTable"
```
Sources: [src/sphinxsort.cpp:87-102](), [src/joinsorter.cpp:43](), [src/sphinx.h:138]()

## Technical Components Summary

| Component | File | Role |
| :--- | :--- | :--- |
| `JoinSorter_c` | `src/joinsorter.cpp` | Orchestrates the join logic between two table result sets. |
| `ExtRanker_c` | `src/sphinxsearch.cpp` | Handles full-text ranking (BM25) for the hybrid scoring. |
| `CSphMatchQueue` | `src/sphinxsort.cpp` | Priority queue that maintains the top-K results after fusion or joining. |
| `hybrid_score` | `src/sphinxexpr.cpp` | Function handler for calculating fused RRF scores. |
| `KNNParallelBuild` | `src/sphinxrt.cpp` | Global setting for parallelizing the vector component of the search. |

### Execution Logic for Joins
When a `JOIN` is executed, the `searchd` handler creates a `JoinSorter_c`. For every match found in the left table:
1.  The join attribute is extracted from the `CSphMatch` [src/sphinxsort.cpp:108-112]().
2.  A lookup is performed against the right table index.
3.  If a match exists (for `INNER JOIN`) or regardless (for `LEFT JOIN`), a combined match record is created.
4.  The resulting record is pushed to the underlying `CSphMatchQueue` for final sorting and limit application [src/sphinxsort.cpp:229-246]().

Sources: [src/sphinxsort.cpp:13-25](), [src/sphinxrt.cpp:177-180](), [src/searchd.cpp:43]()

---

# Page: Conversational Search (AI/LLM)

# Conversational Search (AI/LLM)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/build_dockers/cross/external_toolchain/Dockerfile](dist/build_dockers/cross/external_toolchain/Dockerfile)
- [dist/build_dockers/cross/external_toolchain/entry_point.sh](dist/build_dockers/cross/external_toolchain/entry_point.sh)
- [dist/build_dockers/cross/sysroots/packages_focal.txt](dist/build_dockers/cross/sysroots/packages_focal.txt)
- [manual/chinese/Creating_a_cluster/Setting_up_replication/Cluster_recovery.md](manual/chinese/Creating_a_cluster/Setting_up_replication/Cluster_recovery.md)
- [manual/chinese/Creating_a_cluster/Setting_up_replication/Managing_replication_nodes.md](manual/chinese/Creating_a_cluster/Setting_up_replication/Managing_replication_nodes.md)
- [manual/chinese/Creating_a_cluster/Setting_up_replication/Replication_cluster_status.md](manual/chinese/Creating_a_cluster/Setting_up_replication/Replication_cluster_status.md)
- [manual/chinese/Creating_a_cluster/Setting_up_replication/Restarting_a_cluster.md](manual/chinese/Creating_a_cluster/Setting_up_replication/Restarting_a_cluster.md)
- [manual/chinese/Searching/Conversational_search.md](manual/chinese/Searching/Conversational_search.md)
- [manual/english/Creating_a_cluster/Setting_up_replication/Cluster_recovery.md](manual/english/Creating_a_cluster/Setting_up_replication/Cluster_recovery.md)
- [manual/english/Creating_a_cluster/Setting_up_replication/Managing_replication_nodes.md](manual/english/Creating_a_cluster/Setting_up_replication/Managing_replication_nodes.md)
- [manual/english/Creating_a_cluster/Setting_up_replication/Replication_cluster_status.md](manual/english/Creating_a_cluster/Setting_up_replication/Replication_cluster_status.md)
- [manual/english/Creating_a_cluster/Setting_up_replication/Restarting_a_cluster.md](manual/english/Creating_a_cluster/Setting_up_replication/Restarting_a_cluster.md)
- [manual/english/Searching/Conversational_search.md](manual/english/Searching/Conversational_search.md)
- [manual/russian/Creating_a_cluster/Setting_up_replication/Cluster_recovery.md](manual/russian/Creating_a_cluster/Setting_up_replication/Cluster_recovery.md)
- [manual/russian/Creating_a_cluster/Setting_up_replication/Managing_replication_nodes.md](manual/russian/Creating_a_cluster/Setting_up_replication/Managing_replication_nodes.md)
- [manual/russian/Creating_a_cluster/Setting_up_replication/Replication_cluster_status.md](manual/russian/Creating_a_cluster/Setting_up_replication/Replication_cluster_status.md)
- [manual/russian/Creating_a_cluster/Setting_up_replication/Restarting_a_cluster.md](manual/russian/Creating_a_cluster/Setting_up_replication/Restarting_a_cluster.md)
- [manual/russian/Searching/Conversational_search.md](manual/russian/Searching/Conversational_search.md)
- [src/netfetch.cpp](src/netfetch.cpp)
- [src/netfetch.h](src/netfetch.h)
- [src/searchdbuddy.cpp](src/searchdbuddy.cpp)
- [src/searchdbuddy.h](src/searchdbuddy.h)
- [src/searchdhttp.h](src/searchdhttp.h)
- [test/clt-tests/buddy-plugins/test-conversational-advanced.rec](test/clt-tests/buddy-plugins/test-conversational-advanced.rec)
- [test/clt-tests/buddy-plugins/test-conversational-basic.rec](test/clt-tests/buddy-plugins/test-conversational-basic.rec)
- [test/clt-tests/buddy-plugins/test-conversational-http-json.rec](test/clt-tests/buddy-plugins/test-conversational-http-json.rec)
- [test/clt-tests/buddy-plugins/test-conversational-intent.rec](test/clt-tests/buddy-plugins/test-conversational-intent.rec)
- [test/clt-tests/buddy-plugins/test-conversational-negative.rec](test/clt-tests/buddy-plugins/test-conversational-negative.rec)
- [test/clt-tests/buddy-plugins/test-skipping-plugin-loading.rec](test/clt-tests/buddy-plugins/test-skipping-plugin-loading.rec)
- [test/clt-tests/http-interface/cli-json-endpoint.rec](test/clt-tests/http-interface/cli-json-endpoint.rec)
- [test/clt-tests/integrations/kafka/test-integration-kafka-auth.rec](test/clt-tests/integrations/kafka/test-integration-kafka-auth.rec)
- [test/clt-tests/sharding/cluster/test-drop-sharded-clustering-table.rec](test/clt-tests/sharding/cluster/test-drop-sharded-clustering-table.rec)

</details>



Conversational search in Manticore Search provides a Retrieval-Augmented Generation (RAG) framework integrated directly into the search daemon via the **Buddy** plugin system. It allows users to perform natural language queries over vectorized data, where the system automatically handles context retrieval via K-Nearest Neighbors (KNN), conversation history management, and interaction with Large Language Model (LLM) providers.

## Architectural Overview

Conversational search is implemented as a collaborative effort between the core C++ `searchd` daemon and the PHP-based **Manticore Buddy** sidecar process. While `searchd` handles the networking and high-performance vector search, Buddy manages the complex logic of LLM orchestration, prompt construction, and stateful conversation tracking.

### Data Flow for CALL CHAT

The following diagram illustrates the lifecycle of a conversational query:

**Conversational Query Pipeline**
```mermaid
sequenceDiagram
    participant Client
    participant searchd as "searchd (C++ Daemon)"
    participant Buddy as "Manticore Buddy (PHP Plugin)"
    participant Table as "Index (KNN/Vector)"
    participant LLM as "LLM Provider (OpenAI/etc)"

    Client->>searchd: CALL CHAT('query', 'table', 'model')
    searchd->>Buddy: Forward HTTP Request (/sql or /search)
    Buddy->>Buddy: Load Chat Model & History
    Buddy->>LLM: Intent Analysis (Optional)
    LLM-->>Buddy: Search Query / Direct Answer
    Buddy->>searchd: Execute KNN Search (via SQL)
    searchd->>Table: Retrieve nearest neighbors
    Table-->>searchd: Result set (Context)
    searchd-->>Buddy: Context Documents
    Buddy->>LLM: Generate Answer (Context + History + Query)
    LLM-->>Buddy: Text Response
    Buddy->>Buddy: Update History
    Buddy-->>searchd: Formatted Result
    searchd-->>Client: Final Answer + Sources
```
**Sources:** [manual/english/Searching/Conversational_search.md:19-32](), [src/searchdbuddy.cpp:337-360]()

## Core Components and Implementation

### 1. Manticore Buddy Integration
The `searchd` daemon spawns and monitors the Buddy process using `boost::process` [src/searchdbuddy.cpp:43-60](). Communication occurs over a local HTTP listener. 

*   **BuddyStart()**: Initializes the sidecar process, setting up pipes for logging and the control URL [src/searchdbuddy.cpp:525-540]().
*   **ProcessHttpQueryBuddy()**: Routes incoming HTTP/JSON API requests to the Buddy instance if the endpoint or options indicate a conversational or plugin-handled query [src/searchdbuddy.cpp:337-345]().
*   **IsBuddyQuery()**: Determines if a query should be offloaded to Buddy by inspecting `OptionsHash_t` or the HTTP endpoint [src/searchdhttp.h:33-34](), [src/searchdbuddy.h:23-23]().

### 2. Chat Model Management
Chat models define the LLM provider, model ID, and RAG parameters. These are persisted by Buddy and managed via SQL extensions:
*   `CREATE CHAT MODEL`: Defines provider credentials (e.g., `api_key`), `retrieval_limit`, and `custom_prompt` [manual/english/Searching/Conversational_search.md:108-117]().
*   **Options Mapping**: Buddy maps these models to specific LLM extensions (e.g., `openai`, `anthropic`).

### 3. Retrieval-Augmented Generation (RAG)
Buddy implements RAG by performing the following steps:
1.  **Vector Field Selection**: If not specified in `CALL CHAT`, Buddy identifies the first `FLOAT_VECTOR` field in the table schema [manual/english/Searching/Conversational_search.md:66-67]().
2.  **Context Extraction**: The vector field must have a `from` attribute defining which text fields are used for embeddings. Buddy uses these source fields to build the LLM context [manual/english/Searching/Conversational_search.md:36-37]().
3.  **KNN Execution**: Buddy issues a standard `SELECT` with a `knn()` function back to `searchd` to find relevant documents [manual/english/Searching/Conversational_search.md:27-28]().

**Code Entity Space Mapping**
```mermaid
classDiagram
    class searchd {
        +ProcessHttpQueryBuddy()
        +BuddyStart()
    }
    class BuddyPlugin {
        <<PHP>>
        +handleCallChat()
        +executeKNNSearch()
        +formatLLMPrompt()
    }
    class NetFetch {
        <<C++>>
        +curl_easy_setopt()
        +curl_multi_perform()
    }
    
    searchd --> BuddyPlugin : HTTP Proxy (searchdbuddy.cpp)
    BuddyPlugin --> searchd : SphinxQL (KNN Search)
    BuddyPlugin --> NetFetch : LLM API Calls (netfetch.cpp)
```
**Sources:** [src/searchdbuddy.cpp:337-360](), [src/netfetch.cpp:72-91](), [manual/english/Searching/Conversational_search.md:19-32]()

## API and Interaction

### SQL Interface
The primary interface for conversational search is the `CALL CHAT` procedure.

| Argument | Description |
| :--- | :--- |
| `query` | The natural language question from the user. |
| `table` | The table containing vectorized data for context. |
| `model_name` | The name of the model created via `CREATE CHAT MODEL`. |
| `conversation_uuid` | (Optional) Token for maintaining session state. |

**Sources:** [manual/english/Searching/Conversational_search.md:176-185]()

### HTTP JSON API
Conversational search is integrated into the `/search` endpoint via the `chat` object:
```json
{
  "chat": {
    "query": "What is vector search?",
    "table": "docs",
    "model_name": "assistant"
  }
}
```
**Sources:** [manual/english/Searching/Conversational_search.md:241-250]()

## External Communication (NetFetch)
The `NetFetch` component handles asynchronous HTTP requests to LLM providers. It uses `libcurl` (dynamically loaded via `dlopen` if configured) and integrates with Manticore's coroutine system for non-blocking I/O [src/netfetch.cpp:74-92]().

*   **CurlMulti_c**: Manages multiple concurrent connections to LLM APIs [src/netfetch.cpp:35-40]().
*   **InitDynamicCurl()**: Locates and loads symbols from `libcurl.so` or `libcurl.dylib` at runtime [src/netfetch.cpp:93-152]().

**Sources:** [src/netfetch.cpp:11-15](), [src/netfetch.cpp:93-152]()

## Configuration and Environment
*   **Buddy Token**: A secure token (`BUDDY_TOKEN`) is generated and passed to the Buddy process to authenticate internal requests between `searchd` and the plugin [src/searchdbuddy.cpp:75-75]().
*   **Environment Variables**: LLM API keys can be passed via environment variables (e.g., `OPENAI_API_KEY`) which Buddy automatically inherits [manual/english/Searching/Conversational_search.md:154-162]().
*   **Timeout Management**: LLM request timeouts are configurable per model, defaulting to standard API limits [manual/english/Searching/Conversational_search.md:142-142]().

**Sources:** [src/searchdbuddy.cpp:75-78](), [manual/english/Searching/Conversational_search.md:135-145]()

---

# Page: Full-Text Search Operators and Features

# Full-Text Search Operators and Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/daemon/api_commands.h](src/daemon/api_commands.h)
- [src/daemon/api_search.h](src/daemon/api_search.h)
- [src/dict/CMakeLists.txt](src/dict/CMakeLists.txt)
- [src/dict/dict_base.cpp](src/dict/dict_base.cpp)
- [src/dict/dict_base.h](src/dict/dict_base.h)
- [src/dict/dict_crc.cpp](src/dict/dict_crc.cpp)
- [src/dict/dict_crc.h](src/dict/dict_crc.h)
- [src/dict/dict_exact.cpp](src/dict/dict_exact.cpp)
- [src/dict/dict_proxy.h](src/dict/dict_proxy.h)
- [src/dict/dict_star.cpp](src/dict/dict_star.cpp)
- [src/dict/infix/infix_builder.cpp](src/dict/infix/infix_builder.cpp)
- [src/dict/infix/infix_builder.h](src/dict/infix/infix_builder.h)
- [src/dict/template_dict_traits.cpp](src/dict/template_dict_traits.cpp)
- [src/dict/template_dict_traits.h](src/dict/template_dict_traits.h)
- [src/gtests/gtests_tokenizer.cpp](src/gtests/gtests_tokenizer.cpp)
- [src/sphinxaot.cpp](src/sphinxaot.cpp)
- [src/sphinxquery/CMakeLists.txt](src/sphinxquery/CMakeLists.txt)
- [src/sphinxquery/parse_helper.cpp](src/sphinxquery/parse_helper.cpp)
- [src/sphinxquery/parse_helper.h](src/sphinxquery/parse_helper.h)
- [src/sphinxquery/sphinxquery.cpp](src/sphinxquery/sphinxquery.cpp)
- [src/sphinxquery/sphinxquery.h](src/sphinxquery/sphinxquery.h)
- [src/sphinxquery/sphinxquery.y](src/sphinxquery/sphinxquery.y)
- [src/sphinxquery/transform_andnotnotnot.cpp](src/sphinxquery/transform_andnotnotnot.cpp)
- [src/sphinxquery/transform_commonandnotfactor.cpp](src/sphinxquery/transform_commonandnotfactor.cpp)
- [src/sphinxquery/transform_commoncompoundnot.cpp](src/sphinxquery/transform_commoncompoundnot.cpp)
- [src/sphinxquery/transform_commonkeywords.cpp](src/sphinxquery/transform_commonkeywords.cpp)
- [src/sphinxquery/transform_commonnot.cpp](src/sphinxquery/transform_commonnot.cpp)
- [src/sphinxquery/transform_commonornot.cpp](src/sphinxquery/transform_commonornot.cpp)
- [src/sphinxquery/transform_commonsubterm.cpp](src/sphinxquery/transform_commonsubterm.cpp)
- [src/sphinxquery/transform_excessandnot.cpp](src/sphinxquery/transform_excessandnot.cpp)
- [src/sphinxquery/transform_hungoperand.cpp](src/sphinxquery/transform_hungoperand.cpp)
- [src/sphinxquery/transformation.cpp](src/sphinxquery/transformation.cpp)
- [src/sphinxquery/transformation.h](src/sphinxquery/transformation.h)
- [src/sphinxquery/xqdebug.h](src/sphinxquery/xqdebug.h)
- [src/sphinxquery/xqnode.cpp](src/sphinxquery/xqnode.cpp)
- [src/sphinxquery/xqparser.cpp](src/sphinxquery/xqparser.cpp)
- [src/sphinxquery/xqparser.h](src/sphinxquery/xqparser.h)
- [test/test_397/model.bin](test/test_397/model.bin)
- [test/test_397/test.xml](test/test_397/test.xml)
- [test/test_473/model.bin](test/test_473/model.bin)
- [test/test_473/test.xml](test/test_473/test.xml)

</details>



## Purpose and Scope

This page documents the full-text search operators and features available in Manticore Search. It covers match modes, boolean operators, phrase search, proximity operators, quorum matching, field-level search, and NLP-related features like tokenization and morphology. The core of these features is implemented in the `sphinxquery/` subsystem for parsing and transformation, and the `tokenizer/` subsystem for text analysis.

For information about ranking and scoring, see [Ranking and Sorting](3.3). For query parsing implementation, see [SQL Parsing](3.1). For search execution details, see [Query Execution Pipeline](3.2).

---

## Match Modes

Manticore Search supports different match modes that determine how queries are interpreted. The default and most commonly used mode is `SPH_MATCH_EXTENDED`, which provides full operator support.

### Available Match Modes

| Mode | Value | Description |
|------|-------|-------------|
| `SPH_MATCH_EXTENDED` | Default | Extended query syntax with all operators |
| `SPH_MATCH_ALL` | Legacy | Match all query words |
| `SPH_MATCH_ANY` | Legacy | Match any query word |
| `SPH_MATCH_PHRASE` | Legacy | Match exact phrase |
| `SPH_MATCH_BOOLEAN` | Legacy | Boolean search (deprecated) |
| `SPH_MATCH_FULLSCAN` | Internal | Full scan mode |

**Sources:** [src/sphinx.h:533-542]()

The `CSphQuery` structure stores the match mode in the `m_eMode` field [src/sphinx.h:524-636]().

---

## Boolean Operators

### Operator Processing Flow

The query string is parsed into an `XQNode_t` tree, where each node represents an operator or a keyword atom. The `XQParser_t` class handles lexical analysis and grammar parsing via `yylex` and `yyparse`.

```mermaid
graph TD
    Query["Query String"] --> Parser["XQParser_t<br/>src/sphinxquery/xqparser.cpp"]
    Parser --> XQNode["XQNode_t Tree<br/>src/sphinxquery/sphinxquery.h"]
    
    XQNode --> AND["SPH_QUERY_AND<br/>(space or &)"]
    XQNode --> OR["SPH_QUERY_OR<br/>(|)"]
    XQNode --> NOT["SPH_QUERY_NOT<br/>(-)"]
    XQNode --> MAYBE["SPH_QUERY_MAYBE"]
    
    AND --> Logic["Logic in ExtAnd_c<br/>src/sphinxsearch.cpp"]
    OR --> Logic
    NOT --> Logic
    MAYBE --> Logic
```

**Diagram: Boolean Operator Logic Space**

### Operator Definitions

- **AND (`&` or space)**: Requires all terms to be present. Handled by `AddDefaultOp` [src/sphinxquery/xqparser.cpp:97]().
- **OR (`|`)**: Matches documents containing any of the terms. Handled by `SPH_QUERY_OR` [src/sphinxquery/sphinxquery.h:51]().
- **NOT (`-` or `!`)**: Excludes documents containing the specified term. Handled by `SPH_QUERY_NOT` [src/sphinxquery/sphinxquery.h:53]().
- **MAYBE**: Indicates an optional term that affects ranking but doesn't filter results [src/sphinxquery/sphinxquery.h:52]().

**Sources:** [src/sphinxquery/sphinxquery.h:48-67](), [src/sphinxquery/xqparser.cpp:73-171]()

---

## Phrase and Proximity Search

### Phrase Search
Phrases are enclosed in double quotes (e.g., `"quick brown fox"`). This matches documents where tokens appear consecutively in the exact order. Internally, this creates an `XQNode_t` with `m_eOp = SPH_QUERY_PHRASE` [src/sphinxquery/sphinxquery.h:56]().

### Proximity Search
Proximity search (e.g., `"word1 word2"~N`) allows up to `N` words between terms. The distance is stored in `m_iOpArg` [src/sphinxquery/sphinxquery.h:168]().

### Quorum Matching
Quorum matching (e.g., `"term1 term2 term3"/K`) requires at least `K` terms to match. `K` is stored in `m_iOpArg` [src/sphinxquery/sphinxquery.h:168](). The parser handles the `/` operator and checks if it is a percentage or absolute count [src/sphinxquery/xqparser.cpp:153-154]().

**Sources:** [src/sphinxquery/xqparser.cpp:98-102](), [src/sphinxquery/sphinxquery.h:48-67]()

---

## Field-Level Search

Field operators restrict search to specific document fields.

| Syntax | Description |
|-------|-------------|
| `@title cat` | Search in single field |
| `@(title,body) cat` | Search in multiple fields |
| `@!comments cat` | Exclude from field |

Fields are managed via `FieldMask_t`, a bitmask structure [src/sphinx.h:184-287](). The `XQLimitSpec_t` structure holds the field mask and zone constraints for a query node [src/sphinxquery/sphinxquery.h:78-142](). The `XQParseHelper_c::ParseFields` function implements the logic for parsing field modifiers like `!` and `*` [src/sphinxquery/parse_helper.cpp:172-250]().

---

## NLP: Tokenization and Morphology

### Tokenization Pipeline
The `ISphTokenizer` interface defines how text is broken into tokens. The `Tokenizer::Create` factory generates appropriate instances based on `CSphTokenizerSettings` [src/gtests/gtests_tokenizer.cpp:44]().

```mermaid
graph LR
    RawText["Raw Text Buffer"] --> Tokenizer["ISphTokenizer::GetToken()<br/>src/tokenizer/tokenizer.h"]
    Tokenizer --> CaseFolding["SetCaseFolding()<br/>src/tokenizer/lowercaser.h"]
    CaseFolding --> Morphology["Morphology/Stemming<br/>src/dict/template_dict_traits.cpp"]
    Morphology --> WordID["DictLookup<br/>src/dict/dict_keywords.cpp"]
```

**Diagram: Text to WordID Pipeline**

### Morphology and Stemming
Manticore supports multiple morphology engines, including built-in stemmers and AOT lemmatizers.

- **Stemmers**: `stem_en`, `stem_ru` are initialized via `TemplateDictTraits_c::InitMorph` [src/dict/template_dict_traits.cpp:151-185]().
- **Lemmatizers**: AOT-based lemmatization for Russian, English, German, and Ukrainian. The `NativeUkLemmatizer_c` handles Ukrainian specifically [src/sphinxaot.cpp:202-226]().
- **Lemmatizer Base**: The global path for dictionary files is stored in `g_sLemmatizerBase` [src/dict/template_dict_traits.cpp:31]().

**Sources:** [src/dict/template_dict_traits.cpp:34-53](), [src/sphinxaot.cpp:27-101](), [src/gtests/gtests_tokenizer.cpp:150-170]()

---

## Query Transformation and Optimization

Before execution, the query tree undergoes transformations in `CSphTransformation` to simplify the logic and improve performance. This process is iterative, running until no more changes are made [src/sphinxquery/transformation.cpp:183-228]().

### Common Transformations

| Transformation | Implementation | Logic |
|----------------|----------------|-------|
| **Excess Brackets** | `TransformExcessBrackets` | `((A B) C) -> (A B C)` [src/sphinxquery/transformation.h:29]() |
| **Common Keywords** | `TransformCommonKeywords` | `(A \| "A B") -> A` [src/sphinxquery/transform_commonkeywords.cpp:37-44]() |
| **Common Subterm** | `TransformCommonSubTerm` | Factor out shared terms if `cost(X) > cost(A) + cost(B)` [src/sphinxquery/transform_commonsubterm.cpp:16-33]() |
| **Hung Operand** | `TransformHungOperand` | Remove AND/OR nodes with single child [src/sphinxquery/transformation.h:28]() |
| **Common Compound Not** | `TransformCommonCompoundNot` | `((A !(N AA)) \| (B !(N BB))) -> (((A\|B) !N) \| (A !AA) \| (B !BB))` [src/sphinxquery/transform_commoncompoundnot.cpp:15-30]() |

**Sources:** [src/sphinxquery/transformation.h:20-41](), [src/sphinxquery/transformation.cpp:205-225](), [src/sphinxquery/transform_commonkeywords.cpp:127-153]()

### Cost-Based Optimization
The `SetCosts` function calculates the "cost" of query nodes based on keyword frequency (`m_iDocs`) retrieved from the index dictionary. This cost is propagated bottom-up from children to parents [src/sphinxquery/transformation.cpp:57-123]().

---

## Implementation Details: Hit Tracking

The system uses `Hitpos_t` to encode field and position information.

- **Field Bits**: High 8 bits.
- **Position Bits**: Lower 23 bits.
- **Field End Marker**: Bit 23.

```cpp
// Hitman_c provides helper functions to pack/unpack Hitpos_t
static inline int GetField ( Hitpos_t uHitpos ) { return uHitpos >> 24; }
static inline int GetPos ( Hitpos_t uHitpos ) { return uHitpos & 0x007FFFFF; }
```

**Sources:** [src/sphinx.h:113-180]()

### Star Dictionary and Wildcards
The `DictStar_c` class handles wildcard searching (prefixes and infixes). It mangles words with `MAGIC_WORD_HEAD` (`\1`) and `MAGIC_WORD_TAIL` (`\1`) markers to facilitate dictionary lookups for exact vs. wildcard matches [src/dict/dict_star.cpp:16-147]().

**Sources:** [src/dict/dict_star.cpp:38-147]()

---

# Page: Integrations

# Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [manual/chinese/Integration/Filebeat.md](manual/chinese/Integration/Filebeat.md)
- [manual/chinese/Integration/Kibana.md](manual/chinese/Integration/Kibana.md)
- [manual/chinese/Integration/Logstash.md](manual/chinese/Integration/Logstash.md)
- [manual/chinese/Integration/Opensearch_Dashboards.md](manual/chinese/Integration/Opensearch_Dashboards.md)
- [manual/chinese/README.md](manual/chinese/README.md)
- [manual/english/Integration/Filebeat.md](manual/english/Integration/Filebeat.md)
- [manual/english/Integration/Kafka.md](manual/english/Integration/Kafka.md)
- [manual/english/Integration/Kibana.md](manual/english/Integration/Kibana.md)
- [manual/english/Integration/Logstash.md](manual/english/Integration/Logstash.md)
- [manual/english/Integration/Opensearch_Dashboards.md](manual/english/Integration/Opensearch_Dashboards.md)
- [manual/english/README.md](manual/english/README.md)
- [manual/russian/Integration/Filebeat.md](manual/russian/Integration/Filebeat.md)
- [manual/russian/Integration/Kibana.md](manual/russian/Integration/Kibana.md)
- [manual/russian/Integration/Logstash.md](manual/russian/Integration/Logstash.md)
- [manual/russian/Integration/Opensearch_Dashboards.md](manual/russian/Integration/Opensearch_Dashboards.md)
- [manual/russian/README.md](manual/russian/README.md)
- [test/clt-tests/base/basic-initialization-manticore-kafka.recb](test/clt-tests/base/basic-initialization-manticore-kafka.recb)
- [test/clt-tests/base/kafka-reset-consumer-offsets.recb](test/clt-tests/base/kafka-reset-consumer-offsets.recb)
- [test/clt-tests/base/start-kafka-kraft.recb](test/clt-tests/base/start-kafka-kraft.recb)
- [test/clt-tests/buddy/test-show-version.rec](test/clt-tests/buddy/test-show-version.rec)
- [test/clt-tests/integrations/dbeaver/test-integrations-dbeaver.rec](test/clt-tests/integrations/dbeaver/test-integrations-dbeaver.rec)
- [test/clt-tests/integrations/filebeat/test-integrations-check-filebeat-versions.rec](test/clt-tests/integrations/filebeat/test-integrations-check-filebeat-versions.rec)
- [test/clt-tests/integrations/filebeat/test-integrations-filebeat.rec](test/clt-tests/integrations/filebeat/test-integrations-filebeat.rec)
- [test/clt-tests/integrations/filebeat/test-integrations-support-filebeat-versions.rec](test/clt-tests/integrations/filebeat/test-integrations-support-filebeat-versions.rec)
- [test/clt-tests/integrations/fluentbit/test-integrations-fluentbit.rec](test/clt-tests/integrations/fluentbit/test-integrations-fluentbit.rec)
- [test/clt-tests/integrations/grafana/test-integrations-grafana.rec](test/clt-tests/integrations/grafana/test-integrations-grafana.rec)
- [test/clt-tests/integrations/kafka/dump.json](test/clt-tests/integrations/kafka/dump.json)
- [test/clt-tests/integrations/kafka/import.sh](test/clt-tests/integrations/kafka/import.sh)
- [test/clt-tests/integrations/kafka/test-integration-kafka-ms.rec](test/clt-tests/integrations/kafka/test-integration-kafka-ms.rec)
- [test/clt-tests/integrations/kafka/test-integration-kafka-partition-based-ingestion.rec](test/clt-tests/integrations/kafka/test-integration-kafka-partition-based-ingestion.rec)
- [test/clt-tests/integrations/kafka/test-unserialize-error-absence-kafka-operations.rec](test/clt-tests/integrations/kafka/test-unserialize-error-absence-kafka-operations.rec)
- [test/clt-tests/integrations/logstash/test-integrations-check-logstash-versions.rec](test/clt-tests/integrations/logstash/test-integrations-check-logstash-versions.rec)
- [test/clt-tests/integrations/logstash/test-integrations-logstash.rec](test/clt-tests/integrations/logstash/test-integrations-logstash.rec)
- [test/clt-tests/integrations/logstash/test-integrations-test-logstash-versions.rec](test/clt-tests/integrations/logstash/test-integrations-test-logstash-versions.rec)
- [test/clt-tests/integrations/vector/test-integrations-vector.rec](test/clt-tests/integrations/vector/test-integrations-vector.rec)

</details>



Manticore Search provides extensive support for third-party ecosystem integrations, ranging from data ingestion pipelines (Kafka, Logstash, Filebeat) to visualization tools (Grafana, Kibana) and database management software (DBeaver). These integrations are largely facilitated by Manticore's compatibility with the MySQL wire protocol and its Elasticsearch-compatible HTTP JSON API.

## Kafka Integration

Manticore Search can act as a consumer for Apache Kafka topics. This is implemented through the `SOURCE` and `MATERIALIZED VIEW` (MV) abstractions, allowing real-time data streaming from Kafka brokers directly into Manticore tables.

### Implementation and Data Flow
The integration uses a pull-based model where Manticore connects to Kafka brokers as a consumer group. Data is fetched in batches and transformed via a Materialized View before being persisted in a destination table.

1.  **Source Definition**: A `SOURCE` of `type='kafka'` is created, specifying the `broker_list`, `topic_list`, and `consumer_group` [test/clt-tests/integrations/kafka/test-integration-kafka-ms.rec:36-36]().
2.  **Transformation**: A `MATERIALIZED VIEW` is defined to select fields from the Kafka source. It can perform transformations, such as renaming fields, extracting values from JSON payloads, or adding timestamps [test/clt-tests/integrations/kafka/test-integration-kafka-ms.rec:44-44]().
3.  **Persistence**: The transformed data is automatically inserted into a target `TABLE` [test/clt-tests/integrations/kafka/test-integration-kafka-ms.rec:40-40]().

### Kafka Integration Architecture
The following diagram maps the logical integration steps to the SQL entities used in the codebase.

```mermaid
graph TD
    subgraph "External Space"
        KAFKA["Kafka Broker"]
        TOPIC["Topic: my-data"]
    end

    subgraph "Manticore Code Entity Space"
        SRC["SOURCE (type='kafka')"]
        MV["MATERIALIZED VIEW"]
        DEST["TABLE (destination_kafka)"]
    end

    KAFKA -->|Stream| TOPIC
    TOPIC -->|Consume| SRC
    SRC -->|SELECT/Transform| MV
    MV -->|REPLACE INTO| DEST
```
Sources: [test/clt-tests/integrations/kafka/test-integration-kafka-ms.rec:36-44]()

## Elasticsearch Compatibility (Logstash & Filebeat)

Manticore Search provides an Elasticsearch-compatible HTTP endpoint (typically on port 9308), allowing it to serve as a drop-in replacement for tools in the ELK stack. This compatibility is heavily reliant on the **Manticore Buddy** subsystem [manual/english/Integration/Filebeat.md:3-3]().

### Filebeat Integration
Filebeat monitors log files and forwards them to Manticore. To ensure compatibility, Filebeat must be configured to point its `output.elasticsearch` to the Manticore HTTP port [manual/english/Integration/Filebeat.md:26-28](). Manticore supports Filebeat versions from 7.17 up to 9.4 [manual/english/Integration/Filebeat.md:7-7]().

**Key Configuration Requirements:**
*   **Compression**: For versions 8.11+, `compression_level` must be set to `0` [manual/english/Integration/Filebeat.md:76-77]().
*   **Version Check**: The `allow_older_versions: true` flag is required for Filebeat 8.x+ to bypass strict version negotiation [manual/english/Integration/Filebeat.md:66-66]().
*   **Filebeat 9.0+**: Requires the `filestream` input type and disabling the fingerprint scanner (`prospector.scanner.fingerprint.enabled: false`) to support files smaller than 1024 bytes [manual/english/Integration/Filebeat.md:106-113]().

### Logstash Integration
Logstash interacts with Manticore using the standard `elasticsearch` output plugin. Manticore supports Logstash versions 7.6 through 9.4 [test/clt-tests/integrations/logstash/test-integrations-check-logstash-versions.rec:11-36]().

**Integration Logic:**
*   **ILM**: Index Lifecycle Management must be disabled (`ilm_enabled => false`) as Manticore manages its own table lifecycles [test/clt-tests/integrations/logstash/test-integrations-test-logstash-versions.rec:81-81]().
*   **ECS**: ECS compatibility is typically set to `v1` for consistent field naming [test/clt-tests/integrations/logstash/test-integrations-test-logstash-versions.rec:77-77]().

### ELK Compatibility Flow
This diagram shows how Manticore Buddy intercepts and handles Elasticsearch-style requests from Beats.

```mermaid
graph LR
    subgraph "Log Ingestion"
        FB["Filebeat (output.elasticsearch)"]
        LS["Logstash (elasticsearch plugin)"]
    end

    subgraph "Manticore Searchd"
        HTTP["searchd HTTP Handler (Port 9308)"]
        BUDDY["Manticore Buddy (PHP Plugin)"]
        SQL["SQL Execution Engine"]
    end

    FB -->|JSON Bulk API| HTTP
    LS -->|JSON Bulk API| HTTP
    HTTP -->|Forward| BUDDY
    BUDDY -->|Translate to SphinxQL| SQL
```
Sources: [manual/english/Integration/Filebeat.md:26-30](), [manual/english/Integration/Filebeat.md:3-3](), [test/clt-tests/integrations/logstash/test-integrations-test-logstash-versions.rec:119-126]()

## Visualization and Management Tools

### Kibana
Kibana (specifically version 7.6.0) can be used as a visualization interface for Manticore [manual/english/Integration/Kibana.md:6-6](). Users point `elasticsearch.hosts` in `kibana.yml` to Manticore's HTTP port [manual/english/Integration/Kibana.md:13-13]().
*   **Supported**: Discover, Visualizations (Bar, Line, Pie), and Dashboards [manual/english/Integration/Kibana.md:29-44]().
*   **Requirement**: Manticore must be in Real-Time mode [manual/english/Integration/Kibana.md:17-17]().

### Grafana
Manticore Search integrates with Grafana using the **MySQL Data Source**. Since Manticore implements the MySQL wire protocol, Grafana can query Manticore using standard SQL.

### DBeaver
DBeaver connects to Manticore via the MySQL driver. Manticore implements standard MySQL metadata commands to support these tools:
*   `SHOW FULL TABLES` to identify `BASE TABLE` types [test/clt-tests/integrations/dbeaver/test-integrations-dbeaver.rec:31-39]().
*   `SHOW CHARSET` and `SHOW COLLATION` [test/clt-tests/integrations/dbeaver/test-integrations-dbeaver.rec:49-63]().
*   System variables like `@@version`, `@@autocommit`, and `DATABASE()` [test/clt-tests/integrations/dbeaver/test-integrations-dbeaver.rec:161-188]().

## Integration Testing (CLT)

The codebase includes a suite of Command Line Tests (CLT) for validating these integrations. These tests use `.rec` files to record and replay interactions in Dockerized environments.

| Integration | Test Path |
| :--- | :--- |
| **Kafka** | `test/clt-tests/integrations/kafka/test-integration-kafka-ms.rec` |
| **Filebeat** | `test/clt-tests/integrations/filebeat/test-integrations-filebeat.rec` |
| **Logstash** | `test/clt-tests/integrations/logstash/test-integrations-test-logstash-versions.rec` |
| **DBeaver** | `test/clt-tests/integrations/dbeaver/test-integrations-dbeaver.rec` |
| **Fluentbit** | `test/clt-tests/integrations/fluentbit/test-integrations-fluentbit.rec` |
| **Vector** | `test/clt-tests/integrations/vector/test-integrations-vector.rec` |

Sources: [test/clt-tests/integrations/kafka/test-integration-kafka-ms.rec:1-20](), [test/clt-tests/integrations/logstash/test-integrations-check-logstash-versions.rec:11-36](), [test/clt-tests/integrations/dbeaver/test-integrations-dbeaver.rec:21-41]()

---

# Page: Security

# Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/accumulator.cpp](src/accumulator.cpp)
- [src/accumulator.h](src/accumulator.h)
- [src/auth/auth_proto_http.cpp](src/auth/auth_proto_http.cpp)
- [src/auth/auth_proto_mysql.cpp](src/auth/auth_proto_mysql.cpp)
- [src/client_task_info.cpp](src/client_task_info.cpp)
- [src/client_task_info.h](src/client_task_info.h)
- [src/net_action_accept.cpp](src/net_action_accept.cpp)
- [src/netreceive_api.cpp](src/netreceive_api.cpp)
- [src/netreceive_api.h](src/netreceive_api.h)
- [src/netreceive_http.cpp](src/netreceive_http.cpp)
- [src/netreceive_http.h](src/netreceive_http.h)
- [src/netreceive_ql.cpp](src/netreceive_ql.cpp)
- [src/netreceive_ql.h](src/netreceive_ql.h)
- [src/networking_daemon.cpp](src/networking_daemon.cpp)
- [src/networking_daemon.h](src/networking_daemon.h)
- [src/searchdaemon.cpp](src/searchdaemon.cpp)
- [src/searchdaemon.h](src/searchdaemon.h)
- [src/searchdhttp.cpp](src/searchdhttp.cpp)
- [src/searchdreplication.cpp](src/searchdreplication.cpp)
- [src/searchdreplication.h](src/searchdreplication.h)
- [src/searchdssl.cpp](src/searchdssl.cpp)
- [src/searchdssl.h](src/searchdssl.h)
- [src/searchdssl_stub.cpp](src/searchdssl_stub.cpp)
- [src/task_info.cpp](src/task_info.cpp)
- [src/task_info.h](src/task_info.h)
- [test/clt-tests/buddy-plugins/test-auth-action-read.rec](test/clt-tests/buddy-plugins/test-auth-action-read.rec)
- [test/clt-tests/buddy-plugins/test-auth-mysql.rec](test/clt-tests/buddy-plugins/test-auth-mysql.rec)

</details>



Manticore Search implements security through a multi-layered approach involving connection encryption (SSL/TLS), protocol-specific authentication, and granular access control. Security configurations are primarily managed within the `searchd` daemon and its listeners.

## Authentication and Authorization
Manticore supports multiple authentication mechanisms depending on the protocol used (SphinxQL, HTTP, or Binary API). The system manages users and permissions through an internal `auth.json` storage format and provides granular control over read/write operations.

*   **MySQL Protocol**: Implements the MySQL native password authentication flow [src/netreceive_ql.cpp:19-20]().
*   **HTTP Protocol**: Supports Basic and Bearer token authentication [src/searchdhttp.cpp:32-33]().
*   **Binary API**: Includes decryption and user validation logic [src/netreceive_api.cpp:143-150]().
*   **Permissions**: Access can be restricted at the listener level (e.g., read-only listeners) or through user-specific grants.

For details, see [Authentication and Authorization](#8.1).

## SSL/TLS and Encryption
Encryption is provided for both client-to-server communication and inter-daemon communication (e.g., replication). Manticore uses OpenSSL to handle secure layers.

*   **Listener Configuration**: SSL can be enabled for specific listeners by setting the protocol to `HTTPS` or enabling SSL for MySQL/Binary ports [src/searchdaemon.h:188-198]().
*   **Certificate Management**: The daemon supports both external PEM certificates and the ability to generate in-memory self-signed certificates for quick setup [src/searchdssl.cpp:209-215]().
*   **Inter-daemon Security**: Used for Galera replication and distributed search agents to ensure data integrity across the cluster [src/searchdreplication.cpp:23-26]().

For details, see [SSL/TLS and Encryption](#8.2).

## Access Control
Access control is enforced at the network layer and the session layer.

| Feature | Implementation | Code Reference |
| :--- | :--- | :--- |
| **Read-Only Mode** | Configurable per listener to prevent DDL/DML | [src/searchdaemon.h:197]() |
| **VIP Connections** | Reserved slots for administrative access during high load | [src/net_action_accept.cpp:179-182]() |
| **Maxed Out Protection** | Dismisses non-essential clients when connection limits are reached | [src/netreceive_http.cpp:244-249]() |
| **Maintenance Mode** | Global flag to restrict access during system updates | [src/net_action_accept.cpp:35]() |

### Security Architecture Overview

The following diagram illustrates how incoming connections are processed through security layers:

**Connection Security Flow**
```mermaid
graph TD
    Client["Client Connection"] --> Listener["ListenerDesc_t (searchdaemon.h)"]
    Listener --> ProtoCheck{"Protocol Probe"}
    
    subgraph "Encryption Layer"
    ProtoCheck -- "SSL Required" --> SSL["MakeSecureLayer (searchdssl.cpp)"]
    SSL --> Auth
    end
    
    subgraph "Authentication Layer"
    ProtoCheck -- "Plain" --> Auth["ClientSession_c (client_session.h)"]
    Auth -- "MySQL" --> MyAuth["SqlServe (netreceive_ql.cpp)"]
    Auth -- "HTTP" --> HttpAuth["HttpServe (netreceive_http.cpp)"]
    Auth -- "Binary" --> ApiAuth["ApiServe (netreceive_api.cpp)"]
    end
    
    subgraph "Authorization"
    MyAuth --> Access{"Access Control"}
    HttpAuth --> Access
    ApiAuth --> Access
    Access -- "VIP/Read-Only?" --> Exec["Query Execution"]
    end
```
**Sources:** [src/searchdaemon.h:188-198](), [src/net_action_accept.cpp:112-148](), [src/netreceive_http.cpp:126-168](), [src/searchdssl.cpp:167-192]()

### Data Flow to Code Entities

This diagram bridges natural language security concepts to specific code structures:

**Security Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
    Cert["SSL Certificate"]
    User["User Credentials"]
    Perm["Read-Only Flag"]
    Session["Client Session"]
    end

    subgraph "Code Entity Space"
    Cert --> SSL_CTX["SmartSSL_CTX_t (searchdssl.cpp)"]
    User --> AuthJson["auth.json (src/auth/)"]
    Perm --> bReadOnly["ListenerDesc_t::m_bReadOnly (searchdaemon.h)"]
    Session --> ClientSess["ClientSession_c (client_session.h)"]
    end
    
    ClientSess --> ScopedInfo["ScopedClientInfo_c (net_action_accept.cpp)"]
    SSL_CTX --> SecureLayer["MakeSecureLayer()"]
```
**Sources:** [src/searchdssl.cpp:15-17](), [src/searchdaemon.h:197](), [src/net_action_accept.cpp:166-173](), [src/searchdssl.cpp:164-167]()

## Read-Only Mode
The `m_bReadOnly` flag in `ListenerDesc_t` [src/searchdaemon.h:197]() allows administrators to expose search capabilities while preventing any modifications to the indexes. This is typically used for public-facing search endpoints where `INSERT`, `REPLACE`, `UPDATE`, or `DROP` commands must be blocked at the protocol handler level.

**Sources:**
- [src/searchdaemon.h:188-198]()
- [src/searchdssl.cpp:15-26]()
- [src/netreceive_ql.cpp:19-27]()
- [src/netreceive_http.cpp:167-173]()
- [src/net_action_accept.cpp:34-36]()

---

# Page: Authentication and Authorization

# Authentication and Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/accumulator.cpp](src/accumulator.cpp)
- [src/accumulator.h](src/accumulator.h)
- [src/auth/auth_proto_http.cpp](src/auth/auth_proto_http.cpp)
- [src/auth/auth_proto_mysql.cpp](src/auth/auth_proto_mysql.cpp)
- [src/client_task_info.cpp](src/client_task_info.cpp)
- [src/client_task_info.h](src/client_task_info.h)
- [src/net_action_accept.cpp](src/net_action_accept.cpp)
- [src/netreceive_api.cpp](src/netreceive_api.cpp)
- [src/netreceive_api.h](src/netreceive_api.h)
- [src/netreceive_http.cpp](src/netreceive_http.cpp)
- [src/netreceive_http.h](src/netreceive_http.h)
- [src/netreceive_ql.cpp](src/netreceive_ql.cpp)
- [src/netreceive_ql.h](src/netreceive_ql.h)
- [src/networking_daemon.cpp](src/networking_daemon.cpp)
- [src/networking_daemon.h](src/networking_daemon.h)
- [src/searchdaemon.cpp](src/searchdaemon.cpp)
- [src/searchdaemon.h](src/searchdaemon.h)
- [src/searchdhttp.cpp](src/searchdhttp.cpp)
- [src/searchdreplication.cpp](src/searchdreplication.cpp)
- [src/searchdreplication.h](src/searchdreplication.h)
- [src/searchdssl.cpp](src/searchdssl.cpp)
- [src/searchdssl.h](src/searchdssl.h)
- [src/searchdssl_stub.cpp](src/searchdssl_stub.cpp)
- [src/task_info.cpp](src/task_info.cpp)
- [src/task_info.h](src/task_info.h)
- [test/clt-tests/buddy-plugins/test-auth-action-read.rec](test/clt-tests/buddy-plugins/test-auth-action-read.rec)
- [test/clt-tests/buddy-plugins/test-auth-mysql.rec](test/clt-tests/buddy-plugins/test-auth-mysql.rec)

</details>



Manticore Search provides a comprehensive security framework covering authentication (verifying who a user is) and authorization (verifying what a user can do). The system supports multiple protocols (MySQL, HTTP, Binary API) and offers granular permission control, password policies, and secure token management.

The core logic resides in the `src/auth/` directory, integrated into the daemon's networking and protocol handling layers.

## System Overview

Authentication in Manticore Search is protocol-aware. Depending on the listener used, the system employs different authentication handshakes:
*   **MySQL Protocol**: Uses the MySQL native password authentication plugin (handshake V10).
*   **HTTP Protocol**: Supports both Basic Auth and Bearer Token (JWT-like) authentication.
*   **Binary API**: Uses a custom encryption/decryption handshake for command-level security.

### Code Entity Map: Authentication Flow

The following diagram maps the logical authentication flow to specific classes and functions within the codebase.

| Component | Code Entity | Role |
| :--- | :--- | :--- |
| **MySQL Auth** | `SqlServe` / `HandleMysqlAuth` | Manages the MySQL handshake and password verification [src/netreceive_ql.cpp:120-150](). |
| **HTTP Auth** | `HttpServe` / `HttpRequestParser_c` | Parses `Authorization` headers for Basic or Bearer schemes [src/netreceive_http.cpp:179-210](). |
| **Binary Auth** | `ApiServe` / `ApiDecrypt` | Handles legacy binary protocol security [src/netreceive_api.cpp:145-155](). |
| **Session State** | `ClientSession_c` | Stores the authenticated user and their permissions for the duration of the connection [src/net_action_accept.cpp:171-182](). |

## Protocol-Specific Implementations

### 1. MySQL Native Authentication
Manticore Search "pretends" to be a MySQL server to maintain compatibility with standard clients. During the connection phase, the daemon sends a handshake packet followed by an authentication request.

*   **Handshake**: The server sends a random 20-byte scramble (salt) to the client.
*   **Verification**: The client returns a SHA1 hash of the password combined with the salt. The server compares this against the stored hash in `auth.json`.
*   **Source**: `src/auth/auth_proto_mysql.cpp` handles the bit-level construction of these packets.

### 2. HTTP Basic and Bearer Auth
The HTTP handler (`HttpServe`) utilizes `HttpRequestParser_c` to identify authentication credentials.

*   **Basic Auth**: Decodes the Base64-encoded `user:password` string.
*   **Bearer Auth**: Validates tokens against the internal token store. This is often used for stateless API access or by Buddy plugins.
*   **Source**: `src/auth/auth_proto_http.cpp` implements the header parsing and verification logic [src/searchdhttp.cpp:32-34]().

### 3. Binary API Authentication
The legacy SphinxAPI protocol uses `ApiDecrypt` to verify credentials before processing commands like `SEARCHD_COMMAND_SEARCH`.

```mermaid
graph TD
    subgraph "Protocol Handlers"
        A["NetActionAccept_c::ProcessAccept"] --> B["MultiServe"]
        B -- "Proto_e::MYSQL41" --> C["SqlServe (netreceive_ql.cpp)"]
        B -- "Proto_e::HTTP" --> D["HttpServe (netreceive_http.cpp)"]
        B -- "Proto_e::SPHINX" --> E["ApiServe (netreceive_api.cpp)"]
    end

    subgraph "Auth Layer"
        C --> F["auth/auth_proto_mysql.cpp"]
        D --> G["auth/auth_proto_http.cpp"]
        E --> H["ApiDecrypt (auth/auth.h)"]
    end

    F & G & H --> I["ClientSession_c::SetUser"]
    I --> J["Permission Check"]
```
**Sources:** [src/net_action_accept.cpp:112-148](), [src/netreceive_api.cpp:21-30](), [src/netreceive_http.cpp:126-140]()

## Authorization and Permissions

Once a user is authenticated, their identity is stored in the `ClientSession_c` object associated with the specific network task (`ClientTaskInfo_t`).

### Granular Permissions
Manticore supports granular access control, allowing or denying specific operations:
*   **Read-only Mode**: Listeners can be configured with `m_bReadOnly = true` [src/searchdaemon.h:197](), which restricts the session to `SELECT` and `SHOW` commands regardless of user permissions.
*   **Maintenance Mode**: When `g_bMaintenance` is active, only users with "VIP" status (often defined via the listener's `m_bVIP` flag) can establish new connections [src/net_action_accept.cpp:211-224]().

### Session Lifecycle
The `ScopedClientInfo_c` class acts as an RAII wrapper for managing client metadata during the session. It tracks the number of active clients and ensures the session is retired correctly upon disconnection [src/net_action_accept.cpp:166-201]().

## Storage: auth.json

User credentials, password policies, and roles are persisted in a JSON format (typically `auth.json`). 

*   **Passwords**: Stored as hashes (e.g., MySQL-compatible SHA1 hashes).
*   **Policies**: Defines password complexity requirements and rotation intervals.
*   **Bearer Tokens**: Stored with expiration timestamps and associated scopes.

## SSL/TLS Integration

Authentication often relies on underlying transport security provided by `searchdssl.cpp`.

*   **Global Context**: `GetSslCtx()` initializes the OpenSSL context and loads server certificates [src/searchdssl.cpp:167-192]().
*   **Enforcement**: If a listener is configured for HTTPS (`Proto_e::HTTPS`), the `HttpServe` function rejects plain HTTP requests before attempting authentication [src/netreceive_http.cpp:150-158]().
*   **Inter-node Security**: For replication and distributed clusters, AES-256-GCM is used for encrypting data between daemons [src/searchdreplication.cpp:23-24]().

### Connection Security Flow

```mermaid
sequenceDiagram
    participant C as Client
    participant N as NetActionAccept_c
    participant S as searchdssl.cpp
    participant A as Auth Module

    C->>N: TCP Connection
    N->>S: MakeSecureLayer (if SSL enabled)
    S-->>C: SSL Handshake
    C->>A: Send Credentials (MySQL/HTTP)
    A->>A: Validate against auth.json
    A-->>N: SetSession(User)
    N->>C: Auth Success/Failure
```
**Sources:** [src/searchdssl.cpp:117-148](), [src/netreceive_http.cpp:167-168](), [src/net_action_accept.cpp:233-250]()

## Key Functions and Classes

| Class/Function | Description |
| :--- | :--- |
| `ClientSession_c` | The primary container for user identity and session-specific flags (e.g., `m_bIsBuddy`, `m_bPersistent`) [src/net_action_accept.cpp:171](). |
| `ApiDecrypt` | Function used in the binary protocol to extract and verify user credentials from the packet stream [src/netreceive_api.cpp:145](). |
| `SetServerSSLKeys` | Configures the paths to the SSL certificate and private key [src/searchdssl.cpp:92](). |
| `GenerateInMemorySslKeys` | Generates self-signed certificates for quick setup or testing [src/searchdssl.cpp:209](). |
| `IsMaxedOut` | Security/Stability check that dismisses new connections if the server exceeds `max_connections` [src/netreceive_http.cpp:244-249](). |

**Sources:** [src/searchdssl.cpp:1-209](), [src/netreceive_api.cpp:140-160](), [src/net_action_accept.cpp:160-200](), [src/searchdhttp.cpp:119-156]()

---

# Page: SSL/TLS and Encryption

# SSL/TLS and Encryption

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/auth/auth_proto_http.cpp](src/auth/auth_proto_http.cpp)
- [src/auth/auth_proto_mysql.cpp](src/auth/auth_proto_mysql.cpp)
- [src/searchdssl.cpp](src/searchdssl.cpp)
- [src/searchdssl.h](src/searchdssl.h)
- [src/searchdssl_stub.cpp](src/searchdssl_stub.cpp)
- [test/clt-tests/buddy-plugins/test-auth-action-read.rec](test/clt-tests/buddy-plugins/test-auth-action-read.rec)
- [test/clt-tests/buddy-plugins/test-auth-mysql.rec](test/clt-tests/buddy-plugins/test-auth-mysql.rec)

</details>



Manticore Search provides a comprehensive security layer for protecting data in transit across all supported protocols (MySQL, HTTP, and Binary API) and for securing inter-daemon communication. The implementation relies on OpenSSL and is primarily managed through the `searchdssl.cpp` module.

## SSL/TLS Implementation Overview

The SSL/TLS subsystem in Manticore Search handles the lifecycle of secure connections, from certificate management to the creation of secure transport layers.

### Key Components and Classes

| Entity | Description | Location |
| --- | --- | --- |
| `searchdssl.cpp` | Primary implementation of SSL initialization, certificate handling, and encryption utilities. | [src/searchdssl.cpp:1-12]() |
| `SmartSSL_CTX_t` | A shared pointer wrapper for the OpenSSL `SSL_CTX`, ensuring proper cleanup and thread-safe access. | [src/searchdssl.cpp:164-164]() |
| `MakeSecureLayer` | Function that upgrades a standard network buffer to an SSL-encrypted layer. | [src/searchdssl.cpp:446-446]() |
| `BIO_s_coroAsync` | A custom OpenSSL BIO (I/O abstraction) implementation designed to work with Manticore's coroutine-based networking. | [src/searchdssl.cpp:36-37]() |

### Code Entity Space: SSL Lifecycle
The following diagram illustrates how the system transitions from configuration to an active secure layer.

```mermaid
graph TD
    subgraph "Initialization Phase"
        A["SetServerSSLKeys()"] --> B["GetSslCtx()"]
        B --> C["SetGlobalKeys()"]
    end

    subgraph "Connection Phase"
        D["searchd Listener"] --> E["MakeSecureLayer()"]
        E --> F["SSL_accept() / SSL_connect()"]
        F --> G["AsyncNetBuffer_c (Secure)"]
    end

    C -.->|"Configures"| B
    B -.->|"Provides Context"| E
```
Sources: [src/searchdssl.cpp:92-110](), [src/searchdssl.cpp:167-192](), [src/searchdssl.cpp:446-465]()

## SSL Configuration and Certificate Management

Manticore Search can use either provided certificate files or generate self-signed keys in memory for immediate use.

### External Certificates
The function `SetServerSSLKeys` is used to load paths for the SSL certificate, private key, and CA file [src/searchdssl.cpp:92-109](). These are subsequently read into memory via `ReadSslData` [src/searchdssl.cpp:69-90]() and applied to the global context using `SSL_CTX_use_certificate_file` and `SSL_CTX_use_PrivateKey_file` [src/searchdssl.cpp:122-133]().

### In-Memory Key Generation
If no certificates are provided but SSL is forced, Manticore can generate a 2048-bit RSA key and a self-signed X509 certificate on the fly.
*   **Function:** `GenerateInMemorySslKeys` [src/searchdssl.cpp:209-210]()
*   **Key Type:** RSA [src/searchdssl.cpp:219-220]()
*   **Validity:** 1 year [src/searchdssl.cpp:260-260]()
*   **Serial Number:** Based on `sphMicroTimer()` [src/searchdssl.cpp:256-256]()

## Inter-Daemon Encryption (AES-256-GCM)

For sensitive inter-daemon communication (such as replication or distributed queries), Manticore implements authenticated encryption using AES-256 in Galois/Counter Mode (GCM). This provides both confidentiality and data integrity.

### GCM Encryption Flow
The `EncryptGCM` function performs the following steps:
1.  Generates a random 12-byte nonce (GCM_NONCE_LEN) [src/searchdssl.h:24-24]().
2.  Uses `EVP_AEAD_CTX_seal` to encrypt the data [src/searchdssl.cpp:624-630]().
3.  Appends the authentication tag to the ciphertext.

### GCM Decryption and Security
Decryption via `DecryptGCM` requires a `GcmUserKey_i` interface to retrieve the appropriate key for a given user [src/searchdssl.h:28-34]().
*   **Nonce Replay Protection:** The system validates nonces via `ValidateNonceReplay` to prevent replay attacks [src/searchdssl.h:33-33]().
*   **Constant-Time Comparison:** The `SecretEqual` function is used to compare hashes and secrets, preventing timing attacks by iterating through the entire length regardless of where a mismatch occurs [src/searchdssl_stub.cpp:15-25]().

### Encryption Data Flow
```mermaid
sequenceDiagram
    participant P as Plaintext Data
    participant K as Key/KDF
    participant E as EVP_Cipher (AES-256-GCM)
    participant C as Ciphertext + Tag

    K->>E: Setup Context
    P->>E: EncryptGCM()
    Note over E: Generate 12-byte Nonce
    E->>C: Seal (Encrypt + Sign)
    C->>E: DecryptGCM()
    E->>P: Open (Verify + Decrypt)
```
Sources: [src/searchdssl.cpp:575-608](), [src/searchdssl.cpp:643-670](), [src/searchdssl.h:24-36]()

## Protocol-Specific Security

### MySQL Protocol
Manticore supports the `mysql_native_password` authentication plugin. During the handshake, it provides a scramble (challenge) to the client.
*   **Scramble Generation:** `GetMySQLAuth` generates a printable ASCII scramble to ensure compatibility with various drivers like Connector/J [src/auth/auth_proto_mysql.cpp:35-48]().
*   **Verification:** `CheckPwd` implements the SHA1-based double-hashing required by the MySQL protocol [src/auth/auth_proto_mysql.cpp:50-68]().

### HTTP Protocol
The HTTP handler supports both Basic and Bearer authentication.
*   **Basic Auth:** Decodes Base64 credentials and verifies the password using SHA256 [src/auth/auth_proto_http.cpp:65-109]().
*   **Bearer Auth:** Validates hex-encoded tokens against stored hashes. It includes a `BearerCache` to optimize repeated lookups [src/auth/auth_proto_http.cpp:133-146]().

### Key Derivation (KDF)
For API-level security, Manticore uses `MakeApiKdf`, which utilizes PBKDF2 (via `PKCS5_PBKDF2_HMAC`) to derive strong keys from passwords and salts [src/searchdssl.cpp:698-709]().

Sources: [src/searchdssl.cpp:1-720](), [src/searchdssl.h:1-68](), [src/auth/auth_proto_mysql.cpp:1-102](), [src/auth/auth_proto_http.cpp:1-180]()

---

# Page: Build System and Development

# Build System and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/CommonInfo.cmake](cmake/CommonInfo.cmake)
- [cmake/FindMysql.cmake](cmake/FindMysql.cmake)
- [cmake/FindZSTD.cmake](cmake/FindZSTD.cmake)
- [cmake/builds/CommonDeb.cmake](cmake/builds/CommonDeb.cmake)
- [cmake/builds/CommonRpm.cmake](cmake/builds/CommonRpm.cmake)
- [cmake/builds/VersionDeps.cmake](cmake/builds/VersionDeps.cmake)
- [cmake/builds/build_bionic.cmake](cmake/builds/build_bionic.cmake)
- [cmake/builds/build_buster.cmake](cmake/builds/build_buster.cmake)
- [cmake/builds/build_focal.cmake](cmake/builds/build_focal.cmake)
- [cmake/builds/build_macosbrew.cmake](cmake/builds/build_macosbrew.cmake)
- [cmake/builds/build_stretch.cmake](cmake/builds/build_stretch.cmake)
- [cmake/builds/build_windows.cmake](cmake/builds/build_windows.cmake)
- [cmake/builds/build_xenial.cmake](cmake/builds/build_xenial.cmake)
- [cmake/helpers.cmake](cmake/helpers.cmake)
- [config/config_cmake.h.in](config/config_cmake.h.in)
- [dist/CPackOptions.cmake.in](dist/CPackOptions.cmake.in)
- [src/CMakeLists.txt](src/CMakeLists.txt)

</details>



This page provides an overview of building Manticore Search from source and understanding the development workflow. It covers the build system architecture, basic build procedures, and development tools. For detailed CMake configuration options, see [CMake Build Configuration](#9.1). For dependency management, see [Dependency Management](#9.2). For information about installing pre-built packages, see [Installation and Configuration](#1.2).

## Build System Overview

Manticore Search uses **CMake** (minimum version 3.17) as its build system, supporting Linux, macOS, Windows, and FreeBSD platforms [CMakeLists.txt:1-1](). The build system is organized around a root [CMakeLists.txt:17-30]() that orchestrates multiple subdirectories and feature detections.

### Build System Architecture

The following diagram illustrates the relationship between the high-level build configuration and the specific code entities (libraries and executables) they produce.

**Build Logic to Code Entity Mapping**
```mermaid
flowchart TD
    subgraph "Natural Language Space (Build Logic)"
        A["Root CMake Configuration"]
        B["Source Tree Orchestration"]
        C["Feature Detection (WITH_*)"]
    end

    subgraph "Code Entity Space (Targets)"
        D["lextra (Interface Library)"]
        E["lmanticore (Core Static Lib)"]
        F["lmanticore_coro (Object Lib)"]
        G["searchd (Executable)"]
        H["indexer (Executable)"]
        I["indextool (Executable)"]
    end

    A -- "defines project" --> D
    B -- "adds subdirectory" --> E
    B -- "adds subdirectory" --> F
    C -- "links dependencies to" --> E
    E -- "linked into" --> G
    E -- "linked into" --> H
    E -- "linked into" --> I
    F -- "linked into" --> E
```

**Key Build Components**:
- **lextra**: An interface library that acts as a container for global include directories, compile definitions, and mandatory dependencies like Boost [src/CMakeLists.txt:22-24](), [src/CMakeLists.txt:129-136]().
- **config.h generation**: Platform and feature configuration compiled from [config/config_cmake.h.in:1-181]() into the generated `config.h` used by the C++ source [src/CMakeLists.txt:29-40]().
- **lmanticore**: The primary static library containing the bulk of search engine logic, including `sphinx.cpp`, `sphinxexpr.cpp`, and `columnarlib.cpp` [src/CMakeLists.txt:57-73]().
- **lmanticore_coro**: A specialized object library for asynchronous task management and coroutines [src/CMakeLists.txt:42-43]().

Sources: [CMakeLists.txt:1-30](), [src/CMakeLists.txt:22-85](), [config/config_cmake.h.in:1-181]()

## Prerequisites

### Required Software

- **CMake 3.17+**: Build system generator [CMakeLists.txt:1-1]().
- **C++ Compiler**: C++17 compliant compiler (GCC, Clang, or MSVC) [CMakeLists.txt:24-24]().
- **Bison & Flex**: Required for generating parsers from `.y` and `.l` files. For details, see [Parser and Lexer Generation](#9.3).

### Core Dependencies

Manticore relies on several mandatory and optional libraries managed through CMake's `find_package` or internal `with_get` helpers [cmake/helpers.cmake:83-106]().

| Dependency | Purpose | Code Pointer |
|------------|---------|--------------|
| **Boost** | Context, Filesystem, and Fibers | [src/CMakeLists.txt:120-136]() |
| **ICU** | Unicode and morphology support | [src/CMakeLists.txt:87-95]() |
| **Stemmer** | Snowball stemming algorithms | [src/CMakeLists.txt:104-106]() |
| **RE2** | Fast regular expression matching | [src/CMakeLists.txt:107-109]() |
| **Roaring** | Compressed bitsets (via `GetRBitmap`) | [src/CMakeLists.txt:79-82]() |

Sources: [src/CMakeLists.txt:79-136](), [cmake/helpers.cmake:83-106]()

## Building from Source

### Basic Build Commands

```bash
mkdir build && cd build
cmake -DCMAKE_BUILD_TYPE=RelWithDebInfo ..
cmake --build .
```

The build system defaults to `RelWithDebInfo` if no type is provided [CMakeLists.txt:32-37]().

### Configuration Flow

The configuration process translates high-level user options into code-level macros.

**Configuration to Macro Mapping**
```mermaid
flowchart LR
    subgraph "Input Options"
        opt1["-DWITH_ICU=ON"]
        opt2["-DWITH_STEMMER=ON"]
        opt3["-DPACK_BUNDLE=ON"]
    end

    subgraph "Generated config.h"
        m1["#define WITH_ICU 1"]
        m2["#define WITH_STEMMER 1"]
    end

    subgraph "Source Files"
        S1["src/icu.cpp"]
        S2["src/sphinx.cpp"]
    end

    opt1 --> m1
    opt2 --> m2
    m1 -- "enables" --> S1
    m2 -- "enables snowball in" --> S2
```

Sources: [src/CMakeLists.txt:29-37](), [config/config_cmake.h.in:128-132]()

## Build Targets and Output

The build system produces a modular set of libraries and executables.

### Primary Libraries
- **`lmanticore`**: The core engine. Links against `lextra`, `indexcheck`, `conversion`, `manticore_std`, `stripper`, `tokenizer`, `schema`, `dict`, `sphinxquery`, and `lmanticore_coro` [src/CMakeLists.txt:84-86]().
- **`lcjk`**: Preprocessor for CJK languages, conditionally built with ICU or Jieba [src/CMakeLists.txt:87-89]().

### Executables
- **`searchd`**: The main daemon.
- **`indexer`**: Tool for creating plain indexes.
- **`indextool`**: Utility for index maintenance.

Sources: [src/CMakeLists.txt:42-102]()

## Platform-Specific Logic

Manticore includes extensive logic for cross-platform compatibility:
- **Windows**: Links against `dbghelp`, `AdvAPI32`, and `ShLwApi`. Uses `/bigobj` for the core library [src/CMakeLists.txt:75-77](), [src/CMakeLists.txt:111-115]().
- **macOS**: Specific path handling for Homebrew environments, including `HOMEBREW_PREFIX` detection for Apple Silicon (`arm64`) vs Intel [cmake/builds/build_macosbrew.cmake:8-12]().
- **Linux**: Supports various distributions (Debian Stretch, Ubuntu Xenial/Bionic/Focal) with specific dependency versions defined in `CommonDeb.cmake` and `CommonRpm.cmake` [cmake/builds/CommonDeb.cmake:66-111](), [cmake/builds/CommonRpm.cmake:72-105]().

Sources: [src/CMakeLists.txt:75-127](), [cmake/builds/build_macosbrew.cmake:1-40](), [cmake/builds/CommonDeb.cmake:1-111]()

## Packaging System

Manticore uses **CPack** to generate distribution-ready packages [cmake/builds/CommonDeb.cmake:33-33](), [cmake/builds/CommonRpm.cmake:51-51]().
- **Bundling**: The `PACK_BUNDLE` option allows creating a "fat" package containing the daemon and all dependencies [CMakeLists.txt:55-66]().
- **DEB/RPM**: Specialized logic in `CommonDeb.cmake` and `CommonRpm.cmake` handles service scripts, user creation (`manticore` user), and directory permissions [cmake/builds/CommonDeb.cmake:116-145](), [cmake/builds/CommonRpm.cmake:153-157]().

Sources: [CMakeLists.txt:55-175](), [cmake/builds/CommonDeb.cmake:116-145](), [cmake/builds/CommonRpm.cmake:153-157]()

## Development Workflow

1. **Modify Grammar**: If changing SQL syntax, edit `sphinxql.y` or `ddl.y`. For details, see [Parser and Lexer Generation](#9.3).
2. **Add Features**: Use `WITH_*` flags to wrap new optional dependencies. Add detection logic in `cmake/Get*.cmake` files [cmake/helpers.cmake:83-106]().
3. **Configure Headers**: If adding a new system-wide constant or detection result, update [config/config_cmake.h.in:1-181]().
4. **Testing**: Use the `ctest` infrastructure and `ubertest.php`. For details, see [Testing and CI/CD](#10).

For more details on specific subsystems, refer to the child pages:
- [CMake Build Configuration](#9.1) — Feature flags and platform builds.
- [Dependency Management](#9.2) — External libraries and dynamic loading.
- [Parser and Lexer Generation](#9.3) — Bison/Flex workflow.

Sources: [src/CMakeLists.txt:29-40](), [cmake/helpers.cmake:83-106](), [config/config_cmake.h.in:1-181]()

---

# Page: CMake Build Configuration

# CMake Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/CommonInfo.cmake](cmake/CommonInfo.cmake)
- [cmake/FindMysql.cmake](cmake/FindMysql.cmake)
- [cmake/FindZSTD.cmake](cmake/FindZSTD.cmake)
- [cmake/SetBuildType.cmake](cmake/SetBuildType.cmake)
- [cmake/builds/CommonDeb.cmake](cmake/builds/CommonDeb.cmake)
- [cmake/builds/CommonRpm.cmake](cmake/builds/CommonRpm.cmake)
- [cmake/builds/VersionDeps.cmake](cmake/builds/VersionDeps.cmake)
- [cmake/builds/build_bionic.cmake](cmake/builds/build_bionic.cmake)
- [cmake/builds/build_buster.cmake](cmake/builds/build_buster.cmake)
- [cmake/builds/build_default.cmake](cmake/builds/build_default.cmake)
- [cmake/builds/build_focal.cmake](cmake/builds/build_focal.cmake)
- [cmake/builds/build_macosbrew.cmake](cmake/builds/build_macosbrew.cmake)
- [cmake/builds/build_stretch.cmake](cmake/builds/build_stretch.cmake)
- [cmake/builds/build_windows.cmake](cmake/builds/build_windows.cmake)
- [cmake/builds/build_xenial.cmake](cmake/builds/build_xenial.cmake)
- [cmake/helpers.cmake](cmake/helpers.cmake)
- [config/config_cmake.h.in](config/config_cmake.h.in)
- [dist/CPackOptions.cmake.in](dist/CPackOptions.cmake.in)
- [manual/latest_release_version](manual/latest_release_version)
- [sphinxrev.cmake](sphinxrev.cmake)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/sphinxversion.cpp](src/sphinxversion.cpp)
- [src/sphinxversion.h.in](src/sphinxversion.h.in)

</details>



The Manticore Search build system uses CMake (minimum version 3.17) to configure the build for multiple platforms. This page documents the CMake architecture, feature flags (`WITH_*` options), configuration template system (`config_cmake.h.in`), and platform-specific build logic.

## CMake Architecture Overview

The build system is organized in a two-level hierarchy with extensive modularization. The root `CMakeLists.txt` handles global settings, platform detection, and dependency resolution, while `src/CMakeLists.txt` defines the actual build targets and code generation.

**CMake File Structure and Configuration Flow**

```mermaid
graph TB
    subgraph "Entry Point"
        Root["CMakeLists.txt<br/>Line 1-497"]
    end
    
    subgraph "Configuration Modules"
        InitCache["init_cache_settings.cmake"]
        Helpers["helpers.cmake"]
        Banner["banner.cmake"]
        SetupDist["setup_distribution_build.cmake"]
    end
    
    subgraph "Platform Detection"
        MinCore["mincore_test.cmake"]
        AtomicCheck["check_atomic_intrinsics.cmake"]
        UnalignedRAM["check_unaligned_ram_access.cmake"]
        RWLock["check_rwlock_prefer_writer.cmake"]
    end
    
    subgraph "Dependency Modules"
        GetGalera["GetGALERA.cmake"]
        GetRE2["GetRE2.cmake"]
        GetStemmer["GetStemmer.cmake"]
        GetICU["GetICU.cmake"]
        GetSSL["GetSSL.cmake"]
        GetColumnar["GetColumnar.cmake"]
        FindZSTD["FindZSTD.cmake"]
        FindMysql["FindMysql.cmake"]
    end
    
    subgraph "Templates"
        ConfigIn["config/config_cmake.h.in"]
        ConfigIdxIn["config/config_indexer_cmake.h.in"]
    end
    
    subgraph "Generated Files"
        ConfigH["config/config.h"]
        ConfigIdxH["config/config_indexer.h"]
    end
    
    subgraph "Source Build"
        SrcCMake["src/CMakeLists.txt<br/>Line 1-459"]
        BisonFlex["mybison.cmake<br/>Parser generation"]
    end
    
    Root --> InitCache
    Root --> Helpers
    Root --> Banner
    Root --> SetupDist
    
    Root --> MinCore
    Root --> AtomicCheck
    Root --> UnalignedRAM
    Root --> RWLock
    
    Root --> GetGalera
    Root --> GetRE2
    Root --> GetStemmer
    Root --> GetICU
    Root --> GetSSL
    
    SrcCMake --> GetColumnar
    SrcCMake --> BisonFlex
    
    Root --> FindZSTD
    Root --> FindMysql
    
    Root --> ConfigIn
    SrcCMake --> ConfigIdxIn
    
    ConfigIn --> ConfigH
    ConfigIdxIn --> ConfigIdxH
    
    Root --> SrcCMake
```

Sources: [CMakeLists.txt:1-38](), [src/CMakeLists.txt:1-48](), [cmake/helpers.cmake:1-6]()

## Key CMake Components

### Root CMakeLists.txt

The root [CMakeLists.txt:1-497]() orchestrates the entire build. It establishes policies and project-wide variables:

*   **Policy and Project Setup** ([CMakeLists.txt:3-27]()): Sets modern CMake policies (CMP0012, CMP0048, etc.), project name `MANTICORE`, and `CMAKE_CXX_STANDARD` to 17.
*   **lextra Interface Library**: The build uses an interface library `lextra` as a central hub for build-wide settings. All targets link to `lextra` to inherit common configuration like threading and compile flags ([src/CMakeLists.txt:22-24]()).

### src/CMakeLists.txt

The source-level [src/CMakeLists.txt:1-459]() defines the primary libraries and executables:

*   **lmanticore** ([src/CMakeLists.txt:57-73]()): The main static library containing core search logic (`sphinx.cpp`, `sphinxsort.cpp`, `sphinxrt.cpp`, etc.).
*   **lmanticore_coro** ([src/CMakeLists.txt:42-43]()): Object library for coroutine and task dispatcher implementation.
*   **Binary Targets**: Defines the main search daemon and utility tools, linking them against `lmanticore` and dependencies.

Sources: [src/CMakeLists.txt:42-43](), [src/CMakeLists.txt:57-73](), [src/CMakeLists.txt:84-86]()

## Platform-Specific Build Configuration

Manticore supports Linux, macOS, and Windows with tailored logic for each.

### Operating System and Architecture Detection
The build records detailed system information and detects platform capabilities. Endianness is determined, and unaligned RAM access checks are performed to optimize memory operations ([config/config_cmake.h.in:111-120]()).

### Unix/Linux and macOS
Capability detection on Unix platforms includes checks for:
*   **System Calls**: `poll`, `pread`, `mremap`, `eventfd`, `kqueue`, `epoll` ([config/config_cmake.h.in:47-81]()).
*   **macOS Homebrew**: Logic in [cmake/builds/build_macosbrew.cmake:1-41]() adjusts install prefixes (e.g., `/opt/homebrew`) and sets architecture flags for ARM64 or x86_64.

### Windows
Windows builds handle MSVC-specific requirements:
*   **Compiler Flags**: Setting `/bigobj` for `lmanticore` to handle large object files ([src/CMakeLists.txt:111-115]()).
*   **Link Libraries**: Linking `dbghelp`, `AdvAPI32`, and `ShLwApi` for the main library ([src/CMakeLists.txt:75-77]()).

Sources: [config/config_cmake.h.in:47-81](), [src/CMakeLists.txt:75-77](), [cmake/builds/build_macosbrew.cmake:8-17]()

## Feature Flags (WITH_*)

The build system uses `WITH_*` flags to enable or disable optional components.

| Flag | Description | Implementation |
| :--- | :--- | :--- |
| `WITH_ICU` | Unicode/Morphology support | [src/CMakeLists.txt:87-95]() |
| `WITH_STEMMER` | Snowball stemming | [src/CMakeLists.txt:104-106]() |
| `WITH_RE2` | RE2 regular expressions | [src/CMakeLists.txt:107-109]() |
| `WITH_JIEBA` | Chinese segmentation | [src/CMakeLists.txt:97-101]() |
| `WITH_SSL` | OpenSSL support | [config/config_cmake.h.in:139-140]() |
| `WITH_ZSTD` | ZSTD compression | [config/config_cmake.h.in:145-146]() |

**Dynamic Loading**: Some features support dynamic loading (`DL_*`) to avoid hard linking dependencies. For example, `DL_ICU`, `DL_ZSTD`, and `DL_CURL` allow loading the respective shared libraries at runtime if available ([config/config_cmake.h.in:133-153]()).

Sources: [src/CMakeLists.txt:87-109](), [config/config_cmake.h.in:133-153]()

## Configuration Templates (config_cmake.h.in)

Manticore uses a template-based configuration system to bridge CMake detection to C++ code.

**Configuration Generation Flow**

```mermaid
graph LR
    subgraph "Input Space"
        Template["config/config_cmake.h.in"]
        Vars["CMake Variables<br/>(HAVE_POLL, WITH_SSL, etc.)"]
    end
    
    subgraph "Code Entity Space"
        ConfigTmp["config/config_.h"]
        ConfigFinal["config/config.h"]
        Target["generated_config<br/>(INTERFACE library)"]
    end
    
    Vars --> Template
    Template -->|"configure_file()"| ConfigTmp
    ConfigTmp -->|"copy_if_different"| ConfigFinal
    ConfigFinal --> Target
    Target -->|"target_link_libraries()"| lmanticore["lmanticore"]
```

The `src/CMakeLists.txt` performs the generation ([src/CMakeLists.txt:29-36]()):
1. `configure_file` processes `config_cmake.h.in` into a temporary `config_.h`.
2. `execute_process` with `copy_if_different` updates `config.h` only if the content changed, preventing unnecessary full rebuilds.
3. An interface library `generated_config` is created to provide the include path to other targets ([src/CMakeLists.txt:38-40]()).

Sources: [src/CMakeLists.txt:29-40](), [config/config_cmake.h.in:1-181]()

## Packaging and Distribution

Manticore supports building various package formats via CPack.

*   **RPM/DEB**: Logic in [cmake/builds/CommonRpm.cmake]() and [cmake/builds/CommonDeb.cmake]() defines package metadata, dependencies, and scripts (postinst, prerm).
*   **PACK_BUNDLE**: A special mode ([CMakeLists.txt:55-96]()) that downloads and extracts external dependencies to create a self-contained "bundle" package. It uses `download_bundle_deps.sh` to fetch required libraries for the target architecture.
*   **Version Generation**: `sphinxrev.cmake` ([sphinxrev.cmake:1-133]()) extracts version information from Git (commit ID, timestamp, branch) and generates `gen_sphinxversion.h`.

Sources: [CMakeLists.txt:55-96](), [cmake/builds/CommonRpm.cmake:51-75](), [cmake/builds/CommonDeb.cmake:33-69](), [sphinxrev.cmake:5-58]()

---

# Page: Dependency Management

# Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/CommonInfo.cmake](cmake/CommonInfo.cmake)
- [cmake/FindMysql.cmake](cmake/FindMysql.cmake)
- [cmake/FindZSTD.cmake](cmake/FindZSTD.cmake)
- [cmake/Findstemmer.cmake](cmake/Findstemmer.cmake)
- [cmake/GetColumnar.cmake](cmake/GetColumnar.cmake)
- [cmake/GetGALERA.cmake](cmake/GetGALERA.cmake)
- [cmake/GetICU.cmake](cmake/GetICU.cmake)
- [cmake/builds/CommonDeb.cmake](cmake/builds/CommonDeb.cmake)
- [cmake/builds/CommonRpm.cmake](cmake/builds/CommonRpm.cmake)
- [cmake/builds/VersionDeps.cmake](cmake/builds/VersionDeps.cmake)
- [cmake/builds/build_bionic.cmake](cmake/builds/build_bionic.cmake)
- [cmake/builds/build_buster.cmake](cmake/builds/build_buster.cmake)
- [cmake/builds/build_focal.cmake](cmake/builds/build_focal.cmake)
- [cmake/builds/build_macosbrew.cmake](cmake/builds/build_macosbrew.cmake)
- [cmake/builds/build_stretch.cmake](cmake/builds/build_stretch.cmake)
- [cmake/builds/build_windows.cmake](cmake/builds/build_windows.cmake)
- [cmake/builds/build_xenial.cmake](cmake/builds/build_xenial.cmake)
- [cmake/check_atomic_intrinsics.cmake](cmake/check_atomic_intrinsics.cmake)
- [cmake/check_unaligned_ram_access.cmake](cmake/check_unaligned_ram_access.cmake)
- [cmake/external-build.cmake.in](cmake/external-build.cmake.in)
- [cmake/galera-imported.cmake.in](cmake/galera-imported.cmake.in)
- [cmake/galera-package.cmake.in](cmake/galera-package.cmake.in)
- [cmake/helpers.cmake](cmake/helpers.cmake)
- [cmake/setup_distribution_build.cmake](cmake/setup_distribution_build.cmake)
- [cmake/split.cmake](cmake/split.cmake)
- [config/config_cmake.h.in](config/config_cmake.h.in)
- [dist/CPackOptions.cmake.in](dist/CPackOptions.cmake.in)
- [dist/download_bundle_deps.sh](dist/download_bundle_deps.sh)
- [dist/test_kit_docker_build.sh](dist/test_kit_docker_build.sh)
- [dist/test_kit_docker_push.sh](dist/test_kit_docker_push.sh)
- [galera_packaging/CommonDeb.cmake](galera_packaging/CommonDeb.cmake)
- [galera_packaging/CommonRpm.cmake](galera_packaging/CommonRpm.cmake)
- [galera_packaging/README.md](galera_packaging/README.md)
- [galera_packaging/build_bionic.cmake](galera_packaging/build_bionic.cmake)
- [galera_packaging/build_bookworm.cmake](galera_packaging/build_bookworm.cmake)
- [galera_packaging/build_bullseye.cmake](galera_packaging/build_bullseye.cmake)
- [galera_packaging/build_buster.cmake](galera_packaging/build_buster.cmake)
- [galera_packaging/build_focal.cmake](galera_packaging/build_focal.cmake)
- [galera_packaging/build_jammy.cmake](galera_packaging/build_jammy.cmake)
- [galera_packaging/packaging.cmake](galera_packaging/packaging.cmake)
- [libicu/CMakeLists.txt](libicu/CMakeLists.txt)
- [libre2/CMakeLists.txt](libre2/CMakeLists.txt)
- [libstemmer_c/CMakeLists.txt](libstemmer_c/CMakeLists.txt)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/attrindex_merge.cpp](src/attrindex_merge.cpp)
- [src/attrindex_merge.h](src/attrindex_merge.h)
- [src/knnmisc.cpp](src/knnmisc.cpp)
- [src/knnmisc.h](src/knnmisc.h)
- [src/replication/serialize.cpp](src/replication/serialize.cpp)
- [test/clt-tests/core/test-alter-rebuild-knn.rec](test/clt-tests/core/test-alter-rebuild-knn.rec)
- [test/clt-tests/replication/test-auto-embeddings-replication.rec](test/clt-tests/replication/test-auto-embeddings-replication.rec)
- [test/test_298/model.bin](test/test_298/model.bin)
- [test/test_298/test.xml](test/test_298/test.xml)
- [test/test_489/model.bin](test/test_489/model.bin)
- [test/test_489/test.xml](test/test_489/test.xml)

</details>



This document describes how Manticore Search discovers, configures, and links external dependencies during the build process. It covers CMake-based dependency resolution, the choice between static and dynamic linking, runtime dynamic loading via `dlopen`, system capability detection, and configuration file generation.

For information about the overall CMake build system architecture and feature flags, see [9.1 CMake Build Configuration](). For details about the CI/CD pipeline that exercises these dependency configurations across platforms, see [10.3 CI/CD Pipeline]().

---

## Overview

Manticore Search depends on numerous external libraries for functionality ranging from regular expressions (RE2) to compression (ZLIB, ZSTD), database connectivity (MySQL, PostgreSQL, ODBC), internationalization (ICU), text processing (Stemmer), and replication (Galera). The build system must:

1.  **Discover** installed libraries or build them from source.
2.  **Configure** linking strategy (static, shared, or runtime dynamic loading).
3.  **Detect** system capabilities to enable/disable features.
4.  **Generate** configuration headers with detected features.

All dependency logic is centralized in the root [CMakeLists.txt:1-175]() and helper modules in the `cmake/` directory [CMakeLists.txt:25-27]().

**Sources:** [CMakeLists.txt:1-175](), [src/CMakeLists.txt:1-154]()

---

## Dependency Categories

Manticore's dependencies fall into three categories based on how they're acquired:

| Category | Description | Examples | Configuration Method |
| :--- | :--- | :--- | :--- |
| **Required Built-in** | Always compiled from source, bundled in the repo or fetched | RE2, Stemmer, ICU, Columnar API | `with_get()` or `get_dep()` |
| **Optional System** | Found on the system via `find_package()` | MySQL, PostgreSQL, ODBC, OpenSSL, ZLIB, ZSTD, CURL | `with_menu()` family |
| **Platform Libraries** | System-provided threading, networking, math | Threads, socket, rt, m, dl, dbghelp | `find_package()` and `add_lib_for()` |

The primary distinction is between libraries that Manticore controls (category 1) and those provided by the system (categories 2-3).

**Sources:** [CMakeLists.txt:39-42](), [src/CMakeLists.txt:21-34](), [src/CMakeLists.txt:116-122]()

---

## Dependency Discovery Flow

The following diagram shows how CMake discovers and configures dependencies:

### Build System Dependency Resolution
```mermaid
graph TD
    Start["CMake Configuration Start"] --> ThreadsLib["find_package(Threads)"]
    ThreadsLib --> PlatformLibs["Platform-specific library checks<br/>add_lib_for() for socket, rt, m"]
    
    PlatformLibs --> BuiltinDeps["Built-in dependencies"]
    BuiltinDeps --> RE2["with_get(re2)<br/>GetRE2.cmake"]
    BuiltinDeps --> Stemmer["with_get(stemmer)<br/>GetSTEMMER.cmake"]
    BuiltinDeps --> ICU["with_get(icu)<br/>GetICU.cmake"]
    BuiltinDeps --> Columnar["include(GetColumnar)<br/>GetColumnar.cmake"]
    
    PlatformLibs --> OptionalDeps["Optional system dependencies"]
    OptionalDeps --> Galera["GetGALERA.cmake"]
    OptionalDeps --> ZSTD["with_menu(ZSTD)<br/>FindZSTD.cmake"]
    OptionalDeps --> CURL["with_menu_libname(CURL libcurl)<br/>FindCURL.cmake"]
    
    RE2 --> Targets["Create imported targets"]
    Stemmer --> Targets
    ICU --> Targets
    Columnar --> Targets
    
    Targets --> DLCheck["Dynamic loading check<br/>dl_package() / dl_package_comp()"]
    DLCheck --> ConfigGen["Generate config.h<br/>config_cmake.h.in"]
    
    ConfigGen --> TargetLink["Link to lextra interface<br/>src/CMakeLists.txt:22"]
```

**Sources:** [CMakeLists.txt:29-31](), [src/CMakeLists.txt:21-22](), [src/CMakeLists.txt:116-122](), [cmake/helpers.cmake:83-106]()

---

## Helper Functions for Dependency Management

The [cmake/helpers.cmake:1-207]() module defines several helper functions that standardize dependency handling:

### with_menu() Family

These functions discover optional dependencies and create user-configurable `WITH_*` cache variables:

*   `with_menu(Package NAME INFO)`: Sets `WITH_PACKAGE` based on `find_package()` result and creates an imported target [cmake/helpers.cmake:53-66]().
*   `with_menu_comp(Package Component NAME INFO)`: Same as `with_menu()` but for specific components (e.g., OpenSSL SSL) [cmake/helpers.cmake:38-51]().
*   `with_menu_libname(Package Libname NAME INFO)`: For packages where the target name differs from the package name (e.g., CURL/libcurl) [cmake/helpers.cmake:68-81]().

### with_get() and get_dep()

These functions handle dependencies that are often built from source or fetched via specific scripts:

*   `with_get(Package NAME INFO)`: Includes a `Get{PACKAGE}.cmake` script and sets a `WITH_PACKAGE` cache variable [cmake/helpers.cmake:83-95]().
*   `get_dep(Package Name INFO)`: Similar to `with_get()` but for dependencies with different naming conventions [cmake/helpers.cmake:97-106]().

### add_lib_for()

This function finds and links platform-specific libraries for individual functions [cmake/helpers.cmake:8-36]():

```cmake
add_lib_for(FUNCTION_NAME LIBS_REQUIRED LIB_TRG)
```

It checks if `FUNCTION_NAME` exists without extra libs. If not, it tries each library in `LIBS_REQUIRED` and links the found library to `LIB_TRG` [cmake/helpers.cmake:17-34]().

**Sources:** [cmake/helpers.cmake:8-106]()

---

## Static vs Dynamic Linking

Manticore supports both static and dynamic linking strategies.

### Static Linking
Required dependencies like Boost are forced to static usage [src/CMakeLists.txt:122](). Some features like `WITH_STEMMER` or `WITH_RE2` link against static targets created by their respective `Get*.cmake` files [src/CMakeLists.txt:104-109]().

### Dynamic (Shared) Linking
Libraries like Galera (`libgalera_manticore.so`) are treated as shared objects [config/config_cmake.h.in:123-124](). The build system can also generate "bundle" packages containing all dependencies [CMakeLists.txt:55-93]().

**Sources:** [CMakeLists.txt:55-93](), [src/CMakeLists.txt:122](), [config/config_cmake.h.in:123-124]()

---

## Dynamic Loading (dlopen)

For optional dependencies, Manticore can load libraries at runtime using `dlopen()` (or `LoadLibrary` on Windows) instead of linking at build time. This reduces binary dependencies.

### Dynamic Loading Architecture
```mermaid
graph TB
    subgraph "Build Time (CMake)"
        FindPkg["find_package(ZSTD)"]
        DLPackage["dl_package(ZSTD 'libzstd')<br/>helpers.cmake:198-207"]
        
        DLPackage --> CreateLD["Create ZSTD_ld target<br/>__make_dl_lib()<br/>helpers.cmake:129-149"]
        CreateLD --> SetVars["Set cache variables:<br/>DL_ZSTD=ON<br/>ZSTD_LIB='libzstd.so.1'"]
        SetVars --> ConfigH["Generate config.h<br/>config_cmake.h.in:145-148"]
    end
    
    subgraph "Runtime (C++)"
        ConfigH --> Code["#if DL_ZSTD<br/>dlopen(ZSTD_LIB)"]
        Code --> LoadLib["libutil.h / dlopen"]
    end
```

**Sources:** [cmake/helpers.cmake:129-149](), [cmake/helpers.cmake:198-207](), [config/config_cmake.h.in:145-148]()

### dl_package() Implementation
The `dl_package_comp()` function [cmake/helpers.cmake:198-207]() orchestrates dynamic loading setup. It verifies if `WITH_{PACKAGE}` is enabled and if `HAVE_DLOPEN` or Windows is available. If so, it creates an interface target with the `_ld` suffix using `__make_dl_lib()` [cmake/helpers.cmake:129-149](). This interface target copies all compile/link properties from the source library but excludes the actual library location, preventing build-time linking.

**Sources:** [cmake/helpers.cmake:129-149](), [cmake/helpers.cmake:198-207]()

---

## System Capability Detection

The build system detects platform-specific capabilities to enable features.

### Function and Symbol Checks
CMake checks for the existence of functions like `backtrace`, `clock_gettime`, `poll`, and `pread` [config/config_cmake.h.in:26-80](). It also checks for system-specific features like `epoll` (Linux), `kqueue` (BSD/macOS), and `eventfd` [config/config_cmake.h.in:47-54]().

### Custom Capability Tests
*   **Unaligned RAM Access**: Detects if the architecture supports unaligned memory access [config/config_cmake.h.in:119-120]().
*   **RWLock Preference**: Checks for `PTHREAD_RWLOCK_PREFER_WRITER_NONRECURSIVE_NP` [config/config_cmake.h.in:65-66]().
*   **Mincore**: Detects if `mincore()` uses an `unsigned char` parameter [config/config_cmake.h.in:104-105]().

**Sources:** [config/config_cmake.h.in:26-120]()

---

## Configuration File Generation

All detected features are written to configuration headers that the C++ code includes.

### Configuration Flow
The main template is [config/config_cmake.h.in:1-181](). CMake processes this into `config.h` inside the `src/CMakeLists.txt` file [src/CMakeLists.txt:29-36]().

```cmake
configure_file ( "${MANTICORE_SOURCE_DIR}/config/config_cmake.h.in"
		"${MANTICORE_BINARY_DIR}/config/config_.h" ESCAPE_QUOTES )
# avoid config rebuild if configuration produces the same file
execute_process ( COMMAND ${CMAKE_COMMAND} -E copy_if_different 
        "${MANTICORE_BINARY_DIR}/config/config_.h" 
        "${MANTICORE_BINARY_DIR}/config/config.h" )
```

The generated `config.h` is then exposed via the `generated_config` interface library [src/CMakeLists.txt:38-40]().

**Sources:** [src/CMakeLists.txt:29-40](), [config/config_cmake.h.in:1-181]()

---

## Columnar and Secondary Index Libraries

Manticore uses specialized libraries (MCL) for columnar storage and secondary indexes. These are managed via `GetColumnar.cmake` [cmake/GetColumnar.cmake:1-138]().

### API Versioning
Manticore requires specific versions of the Columnar, Secondary, and KNN APIs [cmake/GetColumnar.cmake:8-10]():
*   `NEED_COLUMNAR_API`: 27
*   `NEED_SECONDARY_API`: 20
*   `NEED_KNN_API`: 15

These versions ensure compatibility between the daemon and the external modules linked via the `lextra` target [src/CMakeLists.txt:22]().

### Submodule Integration
The build system expects the MCL source in the `mcl` submodule [cmake/GetColumnar.cmake:67-70](). 
*   **Packaging Builds**: Only API targets are used [cmake/GetColumnar.cmake:128-133]().
*   **Developer Builds**: The `MCL_LOCAL_RUNTIME` option allows building the full runtime modules locally for testing [cmake/GetColumnar.cmake:82-88]().
*   **CI/Artifacts**: Prebuilt artifacts can be imported using `import_mcl_runtime_target` from a specified directory [cmake/GetColumnar.cmake:45-58](), [cmake/GetColumnar.cmake:90-106]().

**Sources:** [src/CMakeLists.txt:21-22](), [cmake/GetColumnar.cmake:1-138]()

---

## Galera Replication

The Galera replication library is managed via `GetGALERA.cmake` [cmake/GetGALERA.cmake:1-73]().

*   **Repositories**: It tracks specific revisions of the Galera and WSREP-API repositories [cmake/GetGALERA.cmake:4-10]().
*   **Build Strategy**: If `PACK_GALERA` is set, it downloads and packages Galera as part of the build process [cmake/GetGALERA.cmake:41-49](). Otherwise, it attempts to find an existing `galera` package or builds it into the local cache [cmake/GetGALERA.cmake:51-70]().
*   **Runtime Naming**: The library filename is cached as `GALERA_SONAME`, typically `libgalera_manticore.so` [cmake/GetGALERA.cmake:29-31]().

**Sources:** [cmake/GetGALERA.cmake:1-73](), [config/config_cmake.h.in:123-124]()

---

## vcpkg and Windows Bundles

On Windows, Manticore supports integration with vcpkg for dependency management when `WIN_BUNDLE` is defined [CMakeLists.txt:39-42](). This prepends the bundle path to `CMAKE_PREFIX_PATH` and instructs CMake to prefer config-mode for finding packages.

**Sources:** [CMakeLists.txt:39-42]()

---

# Page: Parser and Lexer Generation

# Parser and Lexer Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/CommonInfo.cmake](cmake/CommonInfo.cmake)
- [cmake/FindMysql.cmake](cmake/FindMysql.cmake)
- [cmake/FindZSTD.cmake](cmake/FindZSTD.cmake)
- [cmake/builds/CommonDeb.cmake](cmake/builds/CommonDeb.cmake)
- [cmake/builds/CommonRpm.cmake](cmake/builds/CommonRpm.cmake)
- [cmake/builds/VersionDeps.cmake](cmake/builds/VersionDeps.cmake)
- [cmake/builds/build_bionic.cmake](cmake/builds/build_bionic.cmake)
- [cmake/builds/build_buster.cmake](cmake/builds/build_buster.cmake)
- [cmake/builds/build_focal.cmake](cmake/builds/build_focal.cmake)
- [cmake/builds/build_macosbrew.cmake](cmake/builds/build_macosbrew.cmake)
- [cmake/builds/build_stretch.cmake](cmake/builds/build_stretch.cmake)
- [cmake/builds/build_windows.cmake](cmake/builds/build_windows.cmake)
- [cmake/builds/build_xenial.cmake](cmake/builds/build_xenial.cmake)
- [cmake/helpers.cmake](cmake/helpers.cmake)
- [config/config_cmake.h.in](config/config_cmake.h.in)
- [dist/CPackOptions.cmake.in](dist/CPackOptions.cmake.in)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/ddl.l](src/ddl.l)
- [src/ddl.y](src/ddl.y)
- [src/searchdddl.cpp](src/searchdddl.cpp)
- [src/searchdddl.h](src/searchdddl.h)
- [src/searchdsql.cpp](src/searchdsql.cpp)
- [src/searchdsql.h](src/searchdsql.h)
- [src/sphinxql.l](src/sphinxql.l)
- [src/sphinxql.y](src/sphinxql.y)

</details>



## Purpose and Scope

This document describes how Manticore Search uses **Bison** (parser generator) and **Flex** (lexer generator) to generate parsers from grammar definition files. The codebase contains multiple parsers for different query languages and purposes, each defined by `.y` (grammar) and `.l` (lexer) files that are processed during the build to produce C code.

For information about the overall build system configuration, see [CMake Build Configuration](9.1). For information about parsing SQL queries at runtime, see [SQL Parsing (SphinxQL and DDL)](3.1).

---

## Parser and Lexer Architecture Overview

Manticore Search implements multiple parsers to handle different query types and contexts. Each parser is generated from a pair of grammar (`.y`) and lexer (`.l`) files using Bison and Flex respectively.

### Parser Types and Their Purposes

| Parser Name | Grammar File | Lexer File | Purpose | Target Library |
|-------------|--------------|------------|---------|----------------|
| **SQLParser** | `sphinxql.y` | `sphinxql.l` | Main SphinxQL SELECT/INSERT/DELETE/UPDATE queries | `searchd` |
| **DDLParser** | `ddl.y` | `ddl.l` | CREATE/ALTER/DROP TABLE and CLUSTER statements | `searchd` |
| **ExprParser** | `sphinxexpr.y` | `sphinxexpr.l` | Expression evaluation in queries | `lmanticore` |
| **QueryParser** | `sphinxquery.y` | `sphinxquery.l` | Full-text search query parsing | `lmanticore` |

**Sources:** [src/sphinxql.y:13-16](), [src/ddl.y:13-16](), [src/CMakeLists.txt:57-73]()

---

## Parser Generation Workflow

The build process converts grammar and lexer definitions into C code that is then included into the corresponding C++ implementation files.

### Natural Language to Code Entity Mapping: SQL Parsing

The following diagram maps the high-level concept of "SQL Parsing" to the specific code entities that implement it.

**Diagram: SQL Parsing Pipeline**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Input["SQL Query String"]
        Tokens["Lexical Tokens"]
        Rules["Grammar Rules"]
    end

    subgraph "Code Entity Space"
        Scanner["yyscan_t (Flex Context)"]
        Parser["SqlParser_c (src/searchdsql.cpp)"]
        Node["SqlNode_t (src/searchdsql.h)"]
        Stmt["SqlStmt_t (src/searchdsql.h)"]
        
        LexFunc["yylex() (flexsphinxql.c)"]
        ParseFunc["yyparse() (bissphinxql.c)"]
    end

    Input --> Scanner
    Scanner --> LexFunc
    LexFunc --> Node
    Node --> Tokens
    Tokens --> Rules
    Rules --> ParseFunc
    ParseFunc --> Stmt
    Stmt --> Parser
```
**Sources:** [src/searchdsql.h:39-60](), [src/searchdsql.h:142-174](), [src/searchdsql.cpp:177-191](), [src/sphinxql.l:22-27]()

---

## Grammar Files (.y Files)

Grammar files use Bison syntax to define the structure of the language. Each grammar file specifies tokens, productions, and semantic actions.

### Common Grammar File Structure

The SphinxQL grammar file [src/sphinxql.y]() demonstrates the typical structure:

#### File Header and Directives
[src/sphinxql.y:13-16]()
- `%lex-param { SqlParser_c * pParser }` and `%parse-param { SqlParser_c * pParser }` specify the parser context.
- `%pure-parser` enables a reentrant parser.
- `%error-verbose` provides detailed error messages.

#### Token Declarations
[src/sphinxql.y:18-188]()
Tokens are declared with `%token` and assigned numeric values:
- `TOK_IDENT` - Identifiers
- `TOK_CONST_INT` (260) - Integer constants
- `TOK_CONST_FLOAT` (261) - Float constants
- `TOK_QUOTED_STRING` (263) - String literals
- `TOK_SELECT` (157) - SELECT keyword

#### Grammar Productions
[src/sphinxql.y:232-267]()
Productions define the syntax rules. For example, the top-level `request` and `statement` rules:
```yacc
request:
	statement					{ pParser->PushQuery(); }
	| statement ';'				{ pParser->PushQuery(); }
	| multi_stmt_list
	;

statement:
	insert_into | delete_from | update | select_without_from | optimize_index | ...
	;
```

### DDL Grammar Structure
The DDL grammar [src/ddl.y]() focuses on schema modification:
[src/ddl.y:102-114]()
```yacc
statement:
	alter
	| create_table
	| create_table_like
	| drop_table_with_opt
	| create_cluster
	| join_cluster
	| import_table
```

**Sources:** [src/sphinxql.y:1-267](), [src/ddl.y:1-114]()

---

## Lexer Files (.l Files)

Lexer files use Flex syntax to tokenize the input stream.

### Lexer Configuration
[src/sphinxql.l:54-59]()
Common Flex options used:
- `%option reentrant` - Enable reentrant lexer.
- `%option case-insensitive` - SQL keywords are case-insensitive.
- `%option batch` - Optimized for non-interactive use.

### Token Position Tracking
[src/sphinxql.l:22-27]()
The `YYSTOREBOUNDS` macro tracks token positions in the input buffer:
```c
#define YYSTOREBOUNDS \
	{ \
		lvalp->m_iStart = yytext - pParser->m_pBuf; \
		lvalp->m_iEnd = lvalp->m_iStart + yyleng; \
		pParser->m_pLastTokenStart = yytext; \
	}
```

### Lexical Rules
[src/sphinxql.l:89-210]()
Rules map patterns to tokens:
```c
"SELECT"				{ YYSTOREBOUNDS; return TOK_SELECT; }
"INSERT"				{ YYSTOREBOUNDS; return TOK_INSERT; }
{ID}					{ YYSTOREBOUNDS; return TOK_IDENT; }
```

**Sources:** [src/sphinxql.l:22-210](), [src/ddl.l:1-128]()

---

## Parser Class Hierarchy

### SqlParserTraits_c - Base Parser Functionality
[src/searchdsql.h:369-416]()
The `SqlParserTraits_c` class provides common functionality for SQL-like parsers (SphinxQL and DDL).

**Key Members:**
- `const char * m_pBuf` - Input buffer being parsed [src/searchdsql.cpp:178]().
- `CSphVector<SqlStmt_t> & m_dStmt` - Vector of parsed statement structures [src/searchdsql.cpp:180]().
- `SqlStmt_t * m_pStmt` - Pointer to the current statement being built [src/searchdsql.cpp:190]().

### Concrete Parser Classes
- **SqlParser_c**: Extends traits for SphinxQL queries.
- **DdlParser_c**: Extends traits for DDL statements [src/searchdddl.cpp:18]().

**Sources:** [src/searchdsql.h:369-416](), [src/searchdsql.cpp:177-191](), [src/searchdddl.cpp:18-107]()

---

## Token Types and Node Structures

### SqlNode_t - Token and AST Node
[src/searchdsql.h:39-60]()
`SqlNode_t` serves as the `YYSTYPE` (the semantic value type for tokens) in Bison.

```cpp
struct SqlNode_t final
{
	int						m_iStart = 0;	///< first byte relative to m_pBuf
	int						m_iEnd = 0;		///< last byte relative to m_pBuf
	int						m_iType = 0;	///< TOK_xxx type
	float					m_fValue = 0.0;
	uint64_t				m_uValue = 0;
	bool					m_bNegative = false;
};
```

### SqlStmt_t - Parsed Statement
[src/searchdsql.h:248-365]()
The result of parsing, containing all statement information such as `m_eStmt` (statement type enum) and `m_tQuery` (the query context).

**Sources:** [src/searchdsql.h:39-60](), [src/searchdsql.h:248-365](), [src/searchdsql.cpp:33-76]()

---

## Integration and Usage Flow

### Parser Initialization and Execution

The following diagram maps the query execution process to the generated parser functions.

**Diagram: Parser Execution Flow**
```mermaid
graph TD
    subgraph "Application Logic"
        API["SqlParser_c (src/searchdsql.cpp)"]
    end

    subgraph "Generated Parser (Bison)"
        YYParse["yyparse() (bissphinxql.c)"]
        YYError["yyerror() (src/searchdsql.cpp)"]
    end

    subgraph "Generated Lexer (Flex)"
        YYLex["yylex() (flexsphinxql.c)"]
        YYScan["yy_scan_string()"]
    end

    API --> YYScan
    YYScan --> YYParse
    YYParse --> YYLex
    YYParse -- "Syntax Error" --> YYError
    YYLex -- "Tokens" --> YYParse
```

**Implementation Detail:**
[src/searchdddl.cpp:135-145]()
The `yylex` function acts as a proxy to the generated `my_lex` function, passing the parser context:
```cpp
static int yylex ( YYSTYPE * lvalp, DdlParser_c * pParser )
{
	return my_lex ( lvalp, pParser->m_pScanner, pParser );
}
```

The generated code is included directly into the implementation files:
- [src/searchdddl.cpp:121](): `#include "flexddl.c"`
- [src/searchdddl.cpp:147](): `#include "bisddl.c"`

**Sources:** [src/searchdddl.cpp:115-147](), [src/searchdsql.cpp:232-248]()

---

## Summary of Key Files

| File Path | Purpose | Type |
|-----------|---------|------|
| `src/sphinxql.y` | SphinxQL grammar definition | Source |
| `src/sphinxql.l` | SphinxQL lexer definition | Source |
| `src/ddl.y` | DDL grammar definition | Source |
| `src/ddl.l` | DDL lexer definition | Source |
| `src/searchdsql.cpp` | Main SQL parsing logic and generated code inclusion | Implementation |
| `src/searchdddl.cpp` | DDL parsing logic and generated code inclusion | Implementation |
| `src/searchdsql.h` | Definitions for `SqlNode_t`, `SqlStmt_t`, and `SqlParserTraits_c` | Header |

**Sources:** [src/sphinxql.y](), [src/sphinxql.l](), [src/ddl.y](), [src/searchdsql.cpp](), [src/searchdddl.cpp](), [src/searchdsql.h]()

---

# Page: Testing and CI/CD

# Testing and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_template.yml](.github/workflows/build_template.yml)
- [.github/workflows/check_docs.yml](.github/workflows/check_docs.yml)
- [.github/workflows/clt_nightly.yml](.github/workflows/clt_nightly.yml)
- [.github/workflows/clt_tests.yml](.github/workflows/clt_tests.yml)
- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/deploy_docs.yml](.github/workflows/deploy_docs.yml)
- [.github/workflows/mcl_embeddings_core.yml](.github/workflows/mcl_embeddings_core.yml)
- [.github/workflows/mcl_pack_publish.yml](.github/workflows/mcl_pack_publish.yml)
- [.github/workflows/mcl_package_build.yml](.github/workflows/mcl_package_build.yml)
- [.github/workflows/mcl_runtime_build.yml](.github/workflows/mcl_runtime_build.yml)
- [.github/workflows/nightly_dumps.yml](.github/workflows/nightly_dumps.yml)
- [.github/workflows/nightly_fuzzer.yml](.github/workflows/nightly_fuzzer.yml)
- [.github/workflows/nightly_integration.yml](.github/workflows/nightly_integration.yml)
- [.github/workflows/nightly_memleaks.yml](.github/workflows/nightly_memleaks.yml)
- [.github/workflows/pack_publish.yml](.github/workflows/pack_publish.yml)
- [.github/workflows/pack_publish_galera.yml](.github/workflows/pack_publish_galera.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.github/workflows/test_template.yml](.github/workflows/test_template.yml)
- [.github/workflows/win_test_template.yml](.github/workflows/win_test_template.yml)
- [.gitlab-ci.yml](.gitlab-ci.yml)
- [actions/update-deps/action.yml](actions/update-deps/action.yml)
- [dist/gitlab-release.yml](dist/gitlab-release.yml)
- [misc/ctest/gltest.cmake](misc/ctest/gltest.cmake)
- [misc/ctest/justbuild.cmake](misc/ctest/justbuild.cmake)
- [misc/ctest/ubertests/Dockerfile](misc/ctest/ubertests/Dockerfile)
- [misc/ctest/ubertests/aot.sh](misc/ctest/ubertests/aot.sh)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/clean.cmd](test/clean.cmd)
- [test/clean.sh](test/clean.sh)
- [test/helpers.inc](test/helpers.inc)
- [test/settings.inc](test/settings.inc)
- [test/test_028/test.inc](test/test_028/test.inc)
- [test/ubertest.php](test/ubertest.php)
- [test/ubertest.php.in](test/ubertest.php.in)

</details>



This page provides a high-level overview of the testing infrastructure and continuous integration/deployment (CI/CD) pipelines used in Manticore Search. The system ensures code quality and reliability across multiple platforms (Linux, Windows, macOS) and architectures (x86_64, ARM64).

## Testing Architecture Overview

The Manticore Search testing system is orchestrated primarily through PHP-based frameworks and CTest, integrated into GitLab CI and GitHub Actions.

Title: Test Orchestration and Execution Flow
```mermaid
graph TB
    subgraph "Test Orchestration"
        UT["ubertest.php"]
        CT["CTest (CMake)"]
        GTests["gmanticoretest (GTest)"]
        CLT["CLT (Command Line Tester)"]
    end
    
    subgraph "Code Entities"
        SD["searchd"]
        IDX["indexer"]
        ITL["indextool"]
        MCL["manticore-columnar-lib"]
    end
    
    subgraph "Infrastructure"
        MySQL["MySQL/MariaDB (Source Data)"]
        Docker["ubertests_public (Container)"]
        VCPKG["vcpkg (Dependencies)"]
    end

    CT --> UT
    CT --> GTests
    UT --> SD
    UT --> IDX
    UT --> MySQL
    CLT --> SD
    CLT --> ITL
    GTests --> SD
```

The core of the functional testing is `ubertest.php`, which manages the lifecycle of the search daemon and indexer while comparing outputs against reference models.

Sources: [test/ubertest.php:1-66](), [test/CMakeLists.txt:76-111](), [.gitlab-ci.yml:93-124]()

## Test Framework Architecture

The primary functional testing framework relies on `ubertest.php`. It handles environment detection, configuration generation, and result validation.

*   **Orchestration**: `ubertest.php` acts as the main entry point, parsing arguments to run in "gen" (generate reference) or "test" (validate) modes [test/ubertest.php:95-98]().
*   **Configuration**: It uses `settings.inc` to define network ports, database credentials, and binary paths [test/settings.inc:31-69]().
*   **Utilities**: `helpers.inc` provides wrappers for MySQL interactions (`mysqli_wr`), result table formatting (`WriteSphinxqlTable`), and searchd process management [test/helpers.inc:41-46](), [test/helpers.inc:73-108]().
*   **Feature Detection**: The framework "guesses" available engine features (RE2, ICU, Columnar, etc.) by checking indexer/searchd banners [test/settings.inc:137-159]().

For details, see [Test Framework Architecture](#10.1).

Sources: [test/ubertest.php](), [test/settings.inc](), [test/helpers.inc]()

## Writing and Running Tests

Tests are typically organized into numbered directories (e.g., `test_001/`).

*   **Test Definition**: Most tests use a `test.xml` file to define the index schema, source data, and expected SphinxQL queries [test/CMakeLists.txt:131-162]().
*   **Custom Logic**: Tests can include a `test.inc` PHP script for complex scenarios that require manual data manipulation or multi-step interactions [test/test_028/test.inc:1-5]().
*   **RT Mode**: The framework can automatically convert plain index tests into Real-Time (RT) index tests using the `--rt` flag [test/ubertest.php:109]().
*   **CLT Tests**: Command Line Tests (using `.rec` files) validate the behavior of interactive sessions and utility outputs across various categories like `buddy`, `sharding`, and `vector-knn` [.github/workflows/clt_tests.yml:67-94]().

For details, see [Writing and Running Tests](#10.2).

Sources: [test/ubertest.php:109-112](), [test/CMakeLists.txt:104-111](), [.github/workflows/clt_tests.yml:101-106]()

## CI/CD Pipeline

The Manticore CI/CD pipeline is hosted on GitLab for internal development and mirrored to GitHub for public visibility and Actions-based testing.

Title: CI/CD Pipeline Stages and Code Integration
```mermaid
graph LR
    Mirror["Mirroring (job_mirror)"] --> Build["Routines (.build)"]
    Build --> Test["Ubertests (.tests)"]
    Test --> CLT["CLT Tests (clt_tests.yml)"]
    CLT --> Publish["Publish (pack_publish.yml)"]
    Publish --> Release["Release (gitlab-release.yml)"]
```

*   **Build Environment**: Uses custom Docker images like `manticoresearch/external_toolchain` which include `vcpkg` and specific toolchains [.gitlab-ci.yml:52-62]().
*   **Testing Stages**: Parallel execution is managed via CTest and resource groups (`CTEST_RESOURCE_GROUP`) to prevent port conflicts between concurrent `searchd` instances [test/settings.inc:4-14]().
*   **Platform Coverage**: Includes specific jobs for Windows (MSVC), ARM64, and various Linux distributions (Jammy, RHEL, Debian) [.gitlab-ci.yml:164-182](), [.gitlab-ci.yml:220-231]().

For details, see [CI/CD Pipeline](#10.3).

Sources: [.gitlab-ci.yml:16-21](), [.github/workflows/test.yml:1-34](), [test/settings.inc:1-28]()

## Release Process

The release process is automated via `dist/gitlab-release.yml` and GitHub workflows. It handles the creation of production-ready packages.

*   **Package Building**: Uses `cmake -DPACK=1` and `cpack` targets to generate `.deb`, `.rpm`, `.tar.gz`, and Windows `.exe` installers [dist/gitlab-release.yml:33-36](), [dist/gitlab-release.yml:42-46]().
*   **Repository Upload**: Automated scripts (`upload_repo_deb`, `upload_repo_rpm`) push artifacts to the official Manticore repositories [dist/gitlab-release.yml:85-94]().
*   **Versioning**: The `semver-tagger-action` manages version increments based on conventional commits [.github/workflows/pack_publish.yml:150-155]().

For details, see [Release Process](#10.4).

Sources: [dist/gitlab-release.yml:1-49](), [.github/workflows/pack_publish.yml:95-140]()

---

# Page: Test Framework Architecture

# Test Framework Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitlab-ci.yml](.gitlab-ci.yml)
- [dist/gitlab-release.yml](dist/gitlab-release.yml)
- [misc/ctest/gltest.cmake](misc/ctest/gltest.cmake)
- [misc/ctest/justbuild.cmake](misc/ctest/justbuild.cmake)
- [misc/ctest/ubertests/Dockerfile](misc/ctest/ubertests/Dockerfile)
- [misc/ctest/ubertests/aot.sh](misc/ctest/ubertests/aot.sh)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/clean.cmd](test/clean.cmd)
- [test/clean.sh](test/clean.sh)
- [test/helpers.inc](test/helpers.inc)
- [test/settings.inc](test/settings.inc)
- [test/test_028/test.inc](test/test_028/test.inc)
- [test/ubertest.php](test/ubertest.php)
- [test/ubertest.php.in](test/ubertest.php.in)

</details>



## Purpose and Scope

This document describes the architecture of Manticore Search's test framework, which validates search functionality through automated testing. The framework orchestrates test execution, manages daemon lifecycles, compares results against reference models, and integrates with CMake/CTest for CI/CD pipelines.

For information about writing new tests and test configuration syntax, see [Writing and Running Tests](10.2). For CI/CD pipeline configuration and Docker test environments, see [CI/CD Pipeline](10.3).

## Test Framework Components

The test framework consists of three primary PHP scripts and CMake integration:

| Component | Path | Purpose |
|-----------|------|---------|
| **Test Orchestrator** | [test/ubertest.php:1-443]() | Main entry point; parses arguments, iterates tests, aggregates results. |
| **Test Utilities** | [test/helpers.inc:1-16760]() | Database setup, searchd lifecycle, result formatting, query execution. |
| **Configuration** | [test/settings.inc:1-453]() | Port allocation, feature detection, path management, global settings. |
| **CMake Integration** | [test/CMakeLists.txt:1-250]() | CTest test registration, requirement parsing, fixture setup. |

### System Component Interaction

The following diagram illustrates how the PHP-based orchestrator interacts with the Manticore Search binaries and external dependencies.

**Manticore Test Framework Architecture**
```mermaid
graph TB
    subgraph "TestEntryPoints"
        ubertest["ubertest.php<br/>Test orchestrator"]
        cmake["CMakeLists.txt<br/>CTest integration"]
    end
    
    subgraph "TestDefinitions"
        test_xml["test_XXX/test.xml<br/>Declarative tests"]
        test_inc["test_XXX/test.inc<br/>Custom PHP tests"]
    end
    
    subgraph "UtilityLayer"
        helpers["helpers.inc<br/>Shared functions"]
        settings["settings.inc<br/>Configuration"]
    end
    
    subgraph "Infrastructure"
        searchd["searchd daemon"]
        indexer["indexer tool"]
        mysql["MySQL/MariaDB"]
    end
    
    subgraph "TestArtifacts"
        config_conf["config.conf<br/>Generated config"]
        error_txt["error.txt<br/>Daemon logs"]
        report_txt["report.txt<br/>Test results"]
        model_files["model.txt<br/>Reference output"]
    end
    
    ubertest --> test_xml
    ubertest --> test_inc
    ubertest --> helpers
    ubertest --> settings
    cmake --> ubertest
    
    helpers --> searchd
    helpers --> indexer
    helpers --> mysql
    
    helpers --> config_conf
    helpers --> error_txt
    
    ubertest --> report_txt
    ubertest --> model_files
    
    test_xml --> config_conf
```

**Sources**: [test/ubertest.php:1-443](), [test/helpers.inc:1-100](), [test/settings.inc:1-70](), [test/CMakeLists.txt:1-50]()

## Test Orchestration Flow

The `ubertest.php` script orchestrates test execution in two modes: **model generation** (`g`/`gen`) to create reference results, or **testing** (`t`/`test`) to validate against those references [test/ubertest.php:95-96]().

**Test Execution Pipeline**
```mermaid
graph TB
    Start["Start: ubertest.php"]
    ParseArgs["Parse command line<br/>[ubertest.php:90-146]"]
    
    ModeCheck{"Mode?"}
    GenMode["Set g_model = true<br/>[ubertest.php:95]"]
    TestMode["Set g_model = false<br/>[ubertest.php:96]"]
    
    FeatureDetect["Feature Detection<br/>GuessRE2, GuessICU, etc.<br/>[ubertest.php:216-229]"]
    
    TestDiscovery["Discover tests<br/>Scan test_* directories<br/>[ubertest.php:262-286]"]
    
    TestLoop["For each test"]
    
    TestTypeCheck{"Test type?"}
    XMLTest["test.xml exists<br/>[ubertest.php:344]"]
    IncTest["test.inc exists<br/>[ubertest.php:384]"]
    
    RunTest["RunTest from helpers.inc<br/>[ubertest.php:347]"]
    RunInclude["eval PHP code<br/>[ubertest.php:386-391]"]
    
    CompareResults["Compare results<br/>Update counters<br/>[ubertest.php:356-382]"]
    
    Summarize["Print summary<br/>[ubertest.php:421-440]"]
    
    Exit{"All passed?"}
    Success["Exit 0"]
    Failure["Exit 1"]
    Skipped["Exit 42"]
    
    Start --> ParseArgs
    ParseArgs --> ModeCheck
    ModeCheck -->|gen| GenMode
    ModeCheck -->|test| TestMode
    GenMode --> FeatureDetect
    TestMode --> FeatureDetect
    
    FeatureDetect --> TestDiscovery
    TestDiscovery --> TestLoop
    
    TestLoop --> TestTypeCheck
    TestTypeCheck -->|XML| XMLTest
    TestTypeCheck -->|PHP| IncTest
    
    XMLTest --> RunTest
    IncTest --> RunInclude
    
    RunTest --> CompareResults
    RunInclude --> CompareResults
    
    CompareResults --> TestLoop
    TestLoop --> Summarize
    
    Summarize --> Exit
    Exit -->|Yes| Success
    Exit -->|No| Failure
    Exit -->|Skipped| Skipped
```

**Command Line Options** [test/ubertest.php:90-146]():
- **Mode**: `g`/`gen` (generate models), `t`/`test` (validate), `qt` (quick test, skip slow tests).
- **Paths**: `-b`/`--bindir`, `-i`/`--indexer`, `-s`/`--searchd`, `-t`/`--testdir`.
- **Behavior**: `--rt` (convert to RT indexes), `--columnar` (use columnar storage), `--strict` (fail fast), `--valgrind-searchd`.
- **Test Selection**: Test ranges (`31 37 41 53-64`), specific tests (`test_015`), query selection (`31:2` for test 31, query 2).

**Sources**: [test/ubertest.php:90-146](), [test/ubertest.php:244-398]()

## Database and Index Setup

The test framework manages MySQL databases and Manticore indexes through helper functions in `helpers.inc`. It provides a compatibility layer for environments lacking the legacy `mysql` PHP extension by mapping calls to `mysqli` [test/helpers.inc:170-287]().

**Database Lifecycle**
```mermaid
graph TB
    CreateDB["CreateDB()<br/>[helpers.inc:397-456]"]
    
    ConnCheck{"Custom<br/>inserts?"}
    
    Legacy["LegacyCreateDB()<br/>[helpers.inc:351-395]<br/>Uses mysql_* functions"]
    Modern["Use mysqli directly<br/>[helpers.inc:420-455]"]
    
    DropTables["Execute db_drop queries<br/>[helpers.inc:423-428]"]
    CreateTables["Execute db_create queries<br/>Add ENGINE=MEMORY<br/>[helpers.inc:430-445]"]
    InsertData["Execute db_insert queries<br/>[helpers.inc:447-453]"]
    CustomCode["eval() custom PHP<br/>[helpers.inc:388-392]"]
    
    IndexerRun["RunIndexer()<br/>[helpers.inc:488-506]"]
    RetryLoop["Retry up to 5 times<br/>If 'failed to lock'<br/>[helpers.inc:495-501]"]
    
    CreateDB --> ConnCheck
    ConnCheck -->|Yes| Legacy
    ConnCheck -->|No| Modern
    
    Modern --> DropTables
    DropTables --> CreateTables
    CreateTables --> InsertData
    InsertData --> IndexerRun
    
    Legacy --> CustomCode
    CustomCode --> IndexerRun
    
    IndexerRun --> RetryLoop
```

**Key Functions**:

| Function | Purpose | Location |
|----------|---------|----------|
| `ConnectDB()` | Connect to MySQL using mysqli. | [test/helpers.inc:312-330]() |
| `CreateDB()` | Drop/create tables, insert data. | [test/helpers.inc:397-456]() |
| `RunIndexer()` | Execute indexer with retry logic. | [test/helpers.inc:488-506]() |
| `LegacyCreateDB()` | Support mysql_* functions for custom inserts. | [test/helpers.inc:351-395]() |

**Sources**: [test/helpers.inc:170-506]()

## Searchd Lifecycle Management

The test framework controls `searchd` daemon lifecycle through start/stop functions with platform-specific handling and health checks.

**Searchd Startup Sequence**
```mermaid
graph TB
    Start["StartSearchd()<br/>[helpers.inc:615-768]"]
    
    GetPath["GetSearchd()<br/>Resolve path<br/>[helpers.inc:563-606]"]
    ValgrindCheck{"UseValgrind()?<br/>[helpers.inc:537-547]"}
    
    WrapValgrind["Wrap with valgrind<br/>[helpers.inc:572-594]"]
    DirectPath["Use searchd directly<br/>[helpers.inc:598]"]
    
    CreateError["Touch error log<br/>[helpers.inc:633-644]"]
    
    PlatformCheck{"Platform?"}
    
    Windows["start /min cmd /c<br/>[helpers.inc:674]"]
    Cygwin["cygstart --hide<br/>[helpers.inc:682]"]
    Unix["exec() directly<br/>[helpers.inc:690]"]
    
    WaitPID["Wait for PID file<br/>ActionRetries() tries<br/>[helpers.inc:701-708]"]
    
    CheckLog["CheckSearchdLog()<br/>Scan for ERROR/FATAL<br/>[helpers.inc:509-535]"]
    
    WaitReady["SphinxClient::Open()<br/>STARTUP_TRIES attempts<br/>[helpers.inc:733-762]"]
    
    ReturnCode["Return 0=ok<br/>1=error<br/>2=warnings"]
    
    Start --> GetPath
    GetPath --> ValgrindCheck
    
    ValgrindCheck -->|Yes| WrapValgrind
    ValgrindCheck -->|No| DirectPath
    
    WrapValgrind --> CreateError
    DirectPath --> CreateError
    
    CreateError --> PlatformCheck
    
    PlatformCheck -->|Windows| Windows
    PlatformCheck -->|Cygwin| Cygwin
    PlatformCheck -->|Unix| Unix
    
    Windows --> WaitPID
    Cygwin --> WaitPID
    Unix --> WaitPID
    
    WaitPID --> CheckLog
    CheckLog --> WaitReady
    WaitReady --> ReturnCode
```

**Retry Configuration** [test/settings.inc:102-104]():
- Base retries: `$action_retries = 100`.
- Valgrind additional: `$valgrind_action_retries = 200`.
- Wait timeout: `$action_wait_timeout = 50000` microseconds.

**Sources**: [test/helpers.inc:537-859](), [test/settings.inc:102-104]()

## Result Comparison and Validation

Test validation compares current results against reference models. Results are normalized to prevent false positives from floating point variance or metadata changes.

**Normalization Functions**:

| Function | Purpose | Key Operations |
|----------|---------|----------------|
| `RoundFloatValues()` | Normalize floating point precision. | Round to 6 decimal places [test/helpers.inc:876-889](). |
| `JsonRsetFixup()` | Clean JSON result sets. | Remove columnar properties, sort keys [test/helpers.inc:923-975](). |
| `SqlRsetFixup()` | Clean SQL DESCRIBE output. | Remove columnar from Properties field [test/helpers.inc:978-998](). |
| `WriteSphinxqlTable()` | Format SQL results. | Generates MySQL-cli style tables [test/helpers.inc:73-108](). |

**SafeJsonHandler Class** [test/helpers.inc:1194-1234]():
Handles JSON with control characters that would otherwise break `json_decode()` by tokenizing them before parsing and restoring them after.

**Sources**: [test/helpers.inc:73-108](), [test/helpers.inc:876-1304]()

## Feature Detection and Requirements

The test framework detects available features at runtime using the `GuessFeature()` utility, which attempts to run `indexer` with specific configurations to check for library support [test/settings.inc:225-264]().

**Feature Flags** [test/settings.inc:84-99]():
- `$g_re2`: RE2 regex library support [test/settings.inc:266-270]().
- `$g_icu`: ICU morphology support [test/settings.inc:272-276]().
- `$g_jieba`: Jieba Chinese tokenizer [test/settings.inc:278-282]().
- `$g_repli`: Galera replication support [test/settings.inc:326-340]().
- `$g_columnar_loaded`: Columnar storage engine [test/settings.inc:290-294]().

Detected features are cached in `guess.txt` to speed up subsequent runs [test/settings.inc:137-159]().

**Sources**: [test/settings.inc:84-376](), [test/ubertest.php:216-229]()

## CMake and CTest Integration

Manticore uses CMake to register tests with CTest, allowing for parallel execution and resource management.

**Test Registration and Resource Management**
```mermaid
graph TB
    CMakeList["CMakeLists.txt<br/>[test/CMakeLists.txt:1-250]"]
    
    Configure["Configure ubertest.php.in<br/>[CMakeLists.txt:55]"]
    Template["ubertest.php.in<br/>[ubertest.php.in:1-33]"]
    Generated["ubertest.php (generated)<br/>Bindir, testdir paths"]
    
    Discover["Discover test_* dirs<br/>[CMakeLists.txt:121-245]"]
    
    ParseXML["Parse test.xml<br/>[CMakeLists.txt:132-171]"]
    ExtractName["Extract name"]
    ExtractReqs["Extract requires"]
    CheckFlags["Check skip_indexer/skip_db"]
    
    FilterTests["Filter by requirements<br/>[CMakeLists.txt:183-243]"]
    
    PlatformCheck["Platform exclusions<br/>WINDOWS/NON-WINDOWS"]
    FeatureCheck["Feature availability<br/>ODBC, RE2, ICU, etc."]
    
    AddTest["add_ubertests()<br/>[CMakeLists.txt:104-111]"]
    
    PlainTest["add_ubertest() plain<br/>test_XXX prefix"]
    RTTest["add_ubertest() RT<br/>rt_XXX prefix<br/>--rt --ignore-weights"]
    
    Resources["Set RESOURCE_GROUPS<br/>[CMakeLists.txt:97-100]"]
    DatadirOnly["datadir:1<br/>(skip_db/skip_indexer)"]
    Both["datadir:1,mysql:1<br/>(normal tests)"]
    
    Fixtures["Set FIXTURES_REQUIRED<br/>[CMakeLists.txt:67]"]
    FixSetup["FIXTURES_SETUP: UBER<br/>Clean guess cache"]
    
    CMakeList --> Configure
    Configure --> Template
    Template --> Generated
    
    CMakeList --> Discover
    Discover --> ParseXML
    
    ParseXML --> ExtractName
    ParseXML --> ExtractReqs
    ParseXML --> CheckFlags
    
    ExtractReqs --> FilterTests
    CheckFlags --> FilterTests
    
    FilterTests --> PlatformCheck
    PlatformCheck --> FeatureCheck
    
    FeatureCheck --> AddTest
    
    AddTest --> PlainTest
    AddTest --> RTTest
    
    PlainTest --> Resources
    RTTest --> Resources
    
    Resources --> DatadirOnly
    Resources --> Both
    
    Both --> Fixtures
    Fixtures --> FixSetup
```

**Resource Groups** [test/CMakeLists.txt:97-100]():
To prevent conflicts during parallel execution, tests are assigned to resource groups via `CTEST_RESOURCE_GROUP_0`:
- `datadir:1`: Ensures exclusive access to the index data directory [test/settings.inc:7]().
- `mysql:1`: Ensures exclusive access to the MySQL test database [test/settings.inc:6]().

**Sources**: [test/CMakeLists.txt:1-250](), [test/ubertest.php.in:1-33](), [test/settings.inc:1-30]()

## Port Allocation

The framework allocates unique port ranges per test agent to enable complex distributed testing scenarios.

**Port Allocation Scheme** [test/settings.inc:31-46]():
| Purpose | Port | Calculation |
|---------|------|-------------|
| SphinxQL | 6706 | `$data_slot['base-port']` |
| Agent SQL | 6707 | `$sd_sphinxql_port + 1` |
| Binary API | 6712 | `$agent_port_sql_vip + 2` |
| HTTP API | 6780 | `$sd_replication_port + 60` |

On Windows, ports are offset by `10 * (test_num % 10)` to mitigate issues with slow-closing sockets [test/ubertest.php:320-337]().

**Sources**: [test/settings.inc:10-82](), [test/ubertest.php:318-337]()

---

# Page: Writing and Running Tests

# Writing and Running Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitlab-ci.yml](.gitlab-ci.yml)
- [api/libsphinxclient/smoke_test.sh](api/libsphinxclient/smoke_test.sh)
- [cmake/GetSSL.cmake](cmake/GetSSL.cmake)
- [cmake/GetVCPKG.cmake](cmake/GetVCPKG.cmake)
- [cmake/init_cache_settings.cmake](cmake/init_cache_settings.cmake)
- [cmake/update_bundle.cmake](cmake/update_bundle.cmake)
- [dist/gitlab-release.yml](dist/gitlab-release.yml)
- [memcheck.sh](memcheck.sh)
- [misc/ctest/gltest.cmake](misc/ctest/gltest.cmake)
- [misc/ctest/justbuild.cmake](misc/ctest/justbuild.cmake)
- [misc/ctest/memcheck.cmake](misc/ctest/memcheck.cmake)
- [misc/ctest/ubertests/Dockerfile](misc/ctest/ubertests/Dockerfile)
- [misc/ctest/ubertests/aot.sh](misc/ctest/ubertests/aot.sh)
- [misc/ctest/ubertests/ubertests_docker_image/Dockerfile](misc/ctest/ubertests/ubertests_docker_image/Dockerfile)
- [misc/ctest/ubertests/ubertests_docker_image/entry_point.sh](misc/ctest/ubertests/ubertests_docker_image/entry_point.sh)
- [misc/ctest/ubertests/ubertests_docker_image/resource.json](misc/ctest/ubertests/ubertests_docker_image/resource.json)
- [misc/ctest/ubertests/ubertests_docker_image/sphinx](misc/ctest/ubertests/ubertests_docker_image/sphinx)
- [smoke.sh](smoke.sh)
- [smokeci.sh](smokeci.sh)
- [src/perfetto/CMakeLists.txt](src/perfetto/CMakeLists.txt)
- [src/perfetto/README.txt](src/perfetto/README.txt)
- [src/tracer.cpp](src/tracer.cpp)
- [src/tracer.h](src/tracer.h)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/clean.cmd](test/clean.cmd)
- [test/clean.sh](test/clean.sh)
- [test/helpers.inc](test/helpers.inc)
- [test/settings.inc](test/settings.inc)
- [test/test_028/test.inc](test/test_028/test.inc)
- [test/test_474/model.bin](test/test_474/model.bin)
- [test/test_474/test.xml](test/test_474/test.xml)
- [test/ubertest.php](test/ubertest.php)
- [test/ubertest.php.in](test/ubertest.php.in)
- [test/valgrind.supp](test/valgrind.supp)

</details>



This page covers the practical aspects of creating, running, and debugging tests in Manticore Search. It explains the test file formats, the workflow for generating reference results (models), and how to diagnose test failures.

For information about the underlying test framework architecture and how `ubertest.php` orchestrates test execution, see [Test Framework Architecture](#10.1). For CI/CD pipeline details, see [CI/CD Pipeline](#10.3).

## Test Directory Structure and File Organization

Tests are organized in numbered directories under `test/`, with each test containing specific files for configuration, reference results, and optionally custom logic.

**Diagram: Test Directory Structure**

```mermaid
graph TB
    subgraph "test/"
        test_dir["test/"] --> numbered["test_001/\ntest_002/\n...\ntest_NNN/"]
        test_dir --> framework["ubertest.php\nhelpers.inc\nsettings.inc"]
        test_dir --> support["test_re.conf\ntest_icu.conf\ntest_odbc.conf"]
        
        numbered --> test_xml["test.xml\n(required)"]
        numbered --> models["model.*.txt\n(generated)"]
        numbered --> custom["test.inc\n(optional)"]
        numbered --> results["test_NNN/\n(runtime results)"]
        
        test_xml --> config_section["<config>"]
        test_xml --> db_section["<db_create>\n<db_insert>"]
        test_xml --> query_section["<queries>\n<sphinxql>"]
        
        models --> model_queries["model_queries.txt"]
        models --> model_sphinxql["model_sphinxql.txt"]
    end
```

**Key Test Types**

| Type | Definition File | Entry Point | Use Case |
|------|----------------|-------------|----------|
| XML-based | `test.xml` | Parsed by `SphinxConfig` class | Standard functional tests with queries and expected results |
| Custom PHP | `test.inc` | Executed by `ubertest.php` | Special cases needing custom logic (e.g., `test_028` for spelldump) |
| CLT Tests | `.rec` files | `clt` tool | Command-line integration and regression tests |

Sources: [test/ubertest.php:121-134](), [test/CMakeLists.txt:120-128](), [test/test_028/test.inc:1-5]()

## Creating XML-Based Tests

XML-based tests are the primary test format. The `test.xml` file defines the complete test lifecycle: configuration generation, database setup, indexing, query execution, and result validation.

### test.xml Structure

**Minimal test.xml example:**

```xml
<?xml version="1.0" encoding="utf-8"?>
<test>
    <name>Test name displayed in output</name>
    
    <config>
        <searchd/>  <!-- Uses default searchd settings -->
        
        <index name="test1">
            <path>data/test1</path>
            <source>src1</source>
            <type>plain</type>
        </index>
        
        <source name="src1">
            <type>mysql</type>
            <sql_query>SELECT id, title FROM documents</sql_query>
        </source>
    </config>
    
    <db_create>
        CREATE TABLE documents (id INTEGER PRIMARY KEY, title VARCHAR(255));
    </db_create>
    
    <db_insert>
        INSERT INTO documents VALUES (1, 'test document');
    </db_insert>
    
    <queries>
        <query mode="extended2">test</query>
    </queries>
</test>
```

### Requirements and Test Filtering

The `<requires>` section determines if a test can run based on build features. Requirements are parsed and checked in [test/CMakeLists.txt:149-161]() and [test/settings.inc:140-156]():

```xml
<requires>
    <re2/>           <!-- RE2 library support -->
    <icu/>           <!-- ICU library support -->
    <jieba/>         <!-- Jieba support -->
    <odbc/>          <!-- ODBC provider support -->
    <columnar/>      <!-- Columnar storage support -->
    <replication/>   <!-- Galera replication support -->
    <non-rt/>        <!-- Incompatible with --rt mode -->
    <force-rt/>      <!-- Requires --rt mode -->
    <non-windows/>   <!-- Incompatible with Windows -->
    <windows/>       <!-- Requires Windows -->
    <skip_indexer/>  <!-- Skip indexer stage -->
    <skip_db/>       <!-- Skip database setup stage -->
</requires>
```

Sources: [test/CMakeLists.txt:129-179](), [test/settings.inc:137-159](), [test/helpers.inc:397-456]()

## Writing Custom PHP Tests

When test logic cannot be expressed in XML (e.g., testing command-line tools), create a `test.inc` file. This file is executed directly by `ubertest.php` using `eval()` logic.

**Diagram: Custom Test Execution Logic**

```mermaid
graph LR
    ubertest["ubertest.php"] --> detect["Detect test.inc"]
    detect --> load["Load test.inc\nfile_get_contents()"]
    load --> execute["Execute in PHP scope\neval()"]
    execute --> return_val["Return success/failure"]
    return_val --> result["Update counters"]
```

Custom tests have access to globals like `$g_model` (to differentiate generation vs testing) and `$g_locals` (paths to binaries like `indexer` and `searchd`) defined in [test/settings.inc:53-69]().

Sources: [test/ubertest.php:101-105](), [test/settings.inc:53-69](), [test/test_028/test.inc:1-10]()

## CLT Tests (.rec files)

CLT (Command Line Testing) is the framework for command-line integration and regression tests, typically located in `clt-tests/`. These tests use `.rec` files which contain blocks of input commands and expected output patterns.

**Example CLT structure:**

```rec
––– block: start-searchd –––
––– input –––
mysql -h0 -P9306 -e "SELECT * FROM name WHERE MATCH('RICH') ORDER BY id ASC OPTION fuzzy=1;"
––– output –––
+------+---------------------+
| id   | username            |
+------+---------------------+
|   43 | RICHARDSON          |
...
```

CLT tests are effective for testing Buddy plugins, replication, and HTTP JSON API behavior.

Sources: [test/CMakeLists.txt:75-101](), [test/ubertest.php:153-160]()

## Running Tests Locally

### Using ubertest.php

The `ubertest.php` script is the main runner for functional tests [test/ubertest.php:25-65]().

```bash
# Run all tests
php ubertest.php t

# Run specific test by ID
php ubertest.php t 42

# Run range of tests
php ubertest.php t 100-150

# Generate reference models
php ubertest.php gen test_433
```

**Common Options:**
- `--rt`: Auto-convert all local indexes to Real-Time [test/ubertest.php:44]().
- `--columnar`: Test attributes as columnar [test/ubertest.php:45]().
- `--valgrind-searchd`: Run `searchd` under Valgrind [test/ubertest.php:50]().
- `--strict-verbose`: Terminate on first failure and copy report to `report.txt` [test/ubertest.php:41]().

### Using CTest

Manticore integrates UberTest with CTest. Each test is registered as both a `PLAIN` and an `RT` variant in [test/CMakeLists.txt:103-110]().

```bash
# Run all tests via CTest
ctest

# Run only RT-specific tests
ctest -L RT
```

Sources: [test/ubertest.php:25-65](), [test/CMakeLists.txt:75-110](), [misc/ctest/gltest.cmake:184-190]()

## Model Generation and Comparison

The framework uses a "model" approach where expected results are stored in `model_*.txt` files.

**Diagram: Model Generation and Testing Flow**

```mermaid
graph TB
    subgraph "Generation Mode (php ubertest.php gen)"
        gen_start["Run test"] --> gen_execute["Execute queries"]
        gen_execute --> gen_write["Write results to\nmodel_queries.txt\nmodel_sphinxql.txt"]
    end
    
    subgraph "Test Mode (php ubertest.php t)"
        test_start["Run test"] --> test_execute["Execute queries"]
        test_execute --> test_write["Write results to\ntest_NNN/result_*.txt"]
        test_write --> compare["Compare with models"]
        compare --> diff_check{Differences?}
        diff_check -->|Yes| write_report["Write diff to\ntest_NNN/report.txt"]
        diff_check -->|No| test_pass["Test passes"]
    end
```

Results are formatted as MySQL CLI tables using `WriteSphinxqlTable()` [test/helpers.inc:73-108]().

Sources: [test/helpers.inc:73-108](), [test/ubertest.php:95-97]()

## Debugging Test Failures

When a test fails, the framework generates a `report.txt` containing a unified diff between the model and the actual output.

**Debugging Workflow:**
1. **Check `report.txt`**: Located in the specific test directory (e.g., `build/test/test_042/report.txt`) [test/CMakeLists.txt:210-212]().
2. **Check Logs**: Inspect `searchd.log`, `query.log`, and `error.txt` (indexer errors) [test/settings.inc:42-46]().
3. **Managed Mode**: Run with `--managed` to keep `searchd` running and manually inspect the state with a MySQL client [test/ubertest.php:42]().
4. **Clean Artifacts**: Use `clean.sh` to wipe temporary test data and logs [test/CMakeLists.txt:55]().

Sources: [test/ubertest.php:41-47](), [test/settings.inc:40-46](), [.gitlab-ci.yml:117-124]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_template.yml](.github/workflows/build_template.yml)
- [.github/workflows/check_docs.yml](.github/workflows/check_docs.yml)
- [.github/workflows/clt_nightly.yml](.github/workflows/clt_nightly.yml)
- [.github/workflows/clt_tests.yml](.github/workflows/clt_tests.yml)
- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/deploy_docs.yml](.github/workflows/deploy_docs.yml)
- [.github/workflows/mcl_embeddings_core.yml](.github/workflows/mcl_embeddings_core.yml)
- [.github/workflows/mcl_pack_publish.yml](.github/workflows/mcl_pack_publish.yml)
- [.github/workflows/mcl_package_build.yml](.github/workflows/mcl_package_build.yml)
- [.github/workflows/mcl_runtime_build.yml](.github/workflows/mcl_runtime_build.yml)
- [.github/workflows/nightly_dumps.yml](.github/workflows/nightly_dumps.yml)
- [.github/workflows/nightly_fuzzer.yml](.github/workflows/nightly_fuzzer.yml)
- [.github/workflows/nightly_integration.yml](.github/workflows/nightly_integration.yml)
- [.github/workflows/nightly_memleaks.yml](.github/workflows/nightly_memleaks.yml)
- [.github/workflows/pack_publish.yml](.github/workflows/pack_publish.yml)
- [.github/workflows/pack_publish_galera.yml](.github/workflows/pack_publish_galera.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.github/workflows/test_template.yml](.github/workflows/test_template.yml)
- [.github/workflows/win_test_template.yml](.github/workflows/win_test_template.yml)
- [.gitlab-ci.yml](.gitlab-ci.yml)
- [actions/update-deps/action.yml](actions/update-deps/action.yml)
- [dist/gitlab-release.yml](dist/gitlab-release.yml)
- [misc/ctest/gltest.cmake](misc/ctest/gltest.cmake)
- [misc/ctest/justbuild.cmake](misc/ctest/justbuild.cmake)
- [misc/ctest/ubertests/Dockerfile](misc/ctest/ubertests/Dockerfile)
- [misc/ctest/ubertests/aot.sh](misc/ctest/ubertests/aot.sh)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/clean.cmd](test/clean.cmd)
- [test/clean.sh](test/clean.sh)
- [test/helpers.inc](test/helpers.inc)
- [test/settings.inc](test/settings.inc)
- [test/test_028/test.inc](test/test_028/test.inc)
- [test/ubertest.php](test/ubertest.php)
- [test/ubertest.php.in](test/ubertest.php.in)

</details>



This document describes the continuous integration and continuous delivery pipeline for the Manticore Search project. The CI/CD infrastructure automates building, testing, and releasing the software across multiple platforms and architectures, ensuring code quality and reliable releases. For information about the build system itself, see [CMake Build Configuration](9.1).

## Overview

The Manticore Search CI/CD pipeline leverages both GitLab CI and GitHub Actions to provide a comprehensive workflow that includes:

- Automated building and testing of code changes.
- Cross-platform compilation (Linux, Windows, macOS, FreeBSD).
- Multi-architecture support (x86_64, aarch64/arm64).
- Package generation for various distributions (.deb, .rpm, .tar.gz, .exe).
- Release management and artifact publishing.
- Docker image creation and distribution via `test-kit` images.

### CI/CD Architecture Overview

```mermaid
flowchart TD
    PR["Code Changes<br>(PR/Commit)"] --> GH["GitHub Actions"]
    PR --> GL["GitLab CI"]
    
    subgraph GH_Actions ["GitHub Actions Space"]
        GH_Test["test.yml<br>Build & Test"]
        GH_Pack["pack_publish.yml<br>Package & Publish"]
        GH_CLT["clt_tests.yml<br>CLT Tests"]
        GH_Nightly["clt_nightly.yml<br>Nightly Tests"]
    end
    
    subgraph GL_CI ["GitLab CI Space"]
        GL_Build["routines stage<br>Building"]
        GL_Test["ubertests stage<br>Testing"]
        GL_Publish["publish stage<br>Artifact Publication"]
        GL_Hook["hooks stage<br>Secondary Pipeline"]
    end
    
    GH --> GH_Test
    GH_Test --> GH_CLT
    GH_Test --> GH_Pack
    
    GL --> GL_Build
    GL_Build --> GL_Test
    GL_Test --> GL_Publish
    GL_Publish --> GL_Hook
    
    GL_Hook --> Release["Release Pipeline<br>(gitlab-release.yml)"]
    GH_Pack --> Packages["Packages Repository"]
    Release --> Packages
```

Sources:
- [.gitlab-ci.yml:16-21]()
- [dist/gitlab-release.yml:1-4]()
- [.github/workflows/test.yml:10-30]()
- [.github/workflows/pack_publish.yml:5-28]()

## Pipeline Components

The CI/CD pipeline consists of several interconnected components that handle different aspects of the build and release process.

### GitLab CI Pipeline

The GitLab CI pipeline is defined in [.gitlab-ci.yml]() and includes the following stages:

1.  **mirroring**: Mirrors the repository from GitLab to GitHub for the `main` and `manticore-*` branches [[.gitlab-ci.yml:25-42]]().
2.  **routines**: Builds the software in various configurations (Simple, Release, Windows, ARM, FreeBSD) using the `.build` template [[.gitlab-ci.yml:46-90]]().
3.  **ubertests**: Runs the main test suite using the `ubertests_public` Docker image via the `.tests` template [[.gitlab-ci.yml:93-124]]().
4.  **publish**: Prepares artifacts for publication, such as converting Windows JUnit results [[.gitlab-ci.yml:250-266]]().
5.  **hooks**: Triggers secondary pipelines or external notifications [[.gitlab-ci.yml:21]]().

### GitHub Actions Workflows

GitHub Actions workflows handle parallel testing, package generation, and nightly validation:

1.  **test.yml**: Orchestrates the core build and test logic [[.github/workflows/test.yml:1-2]](). It calculates a `source_hash` to determine if a cached `test-kit` image can be reused [[.github/workflows/test.yml:101-106]]().
2.  **pack_publish.yml**: Manages version tagging via `semver-tagger-action` and publishes packages to the Manticore repository [[.github/workflows/pack_publish.yml:149-155]]().
3.  **clt_tests.yml**: Dynamically discovers `.rec` files in the `test/clt-tests/` directory and splits them into parallel chunks for execution [[.github/workflows/clt_tests.yml:53-124]]().
4.  **clt_nightly.yml**: Runs scheduled installation and upgrade tests across a matrix of OS images (AlmaLinux, Ubuntu, Debian, Oracle Linux) [[.github/workflows/clt_nightly.yml:40-140]]().

### Reusable Templates

Both CI systems use templates to maintain consistency:

| Template | Purpose | File |
| :--- | :--- | :--- |
| `.build` | GitLab build job template using `external_toolchain` | [.gitlab-ci.yml:46-90]() |
| `.tests` | GitLab test job template using `ubertests_public` | [.gitlab-ci.yml:93-124]() |
| `test_template.yml` | GitHub workflow for running CTest inside containers | [.github/workflows/test_template.yml]() |
| `win_test_template.yml` | GitHub workflow for Windows-specific environment setup | [.github/workflows/win_test_template.yml]() |

Sources:
- [.gitlab-ci.yml:46-124]()
- [.github/workflows/test_template.yml:4-78]()
- [.github/workflows/win_test_template.yml:4-36]()

## Build Infrastructure

The build infrastructure provides consistent environments for building and testing Manticore Search across different platforms and architectures.

### Docker Environments

Two main Docker images are utilized:

1.  **External Toolchain Container**: `manticoresearch/external_toolchain:vcpkg331_20250114`. Used for cross-compilation. It includes `vcpkg`, `cmake`, and `ninja` [[.gitlab-ci.yml:52](), [dist/gitlab-release.yml:27]()] .
2.  **Ubertests Container**: `manticoresearch/ubertests_public:332_aot`. Used for running the full test suite. It includes PHP, MySQL Server, and specialized AOT (Ahead-Of-Time) data for lemmatizers [[.github/workflows/test_template.yml:92](), [.gitlab-ci.yml:98]]().

### CTest and Toolchain Integration

The build and test process is driven by CTest scripts:

1.  **gltest.cmake**: The primary script for running the full suite. It handles `ctest_configure`, `ctest_build`, and `ctest_test` with support for parallel execution and retries [[.gitlab-ci.yml:64](), [.github/workflows/test_template.yml:153]()].
2.  **justbuild.cmake**: A simplified script for build-only tasks, used for ARM and FreeBSD cross-builds [[.gitlab-ci.yml:228](), [.gitlab-ci.yml:243]]().

```mermaid
flowchart LR
    subgraph Build_Env ["Toolchain Space"]
        Toolchain_Img["external_toolchain<br>Docker Image"]
        Toolchain_File["linux.cmake<br>CMake Toolchain File"]
    end

    subgraph CTest_Logic ["CTest Execution (gltest.cmake)"]
        Configure["ctest -S gltest.cmake<br>Stage: Configure"]
        Build["ctest -S gltest.cmake<br>Stage: Build"]
        Test["ctest -S gltest.cmake<br>Stage: Test"]
    end

    Toolchain_Img --> Configure
    Toolchain_File --> Configure
    Configure --> Build
    Build --> Test
```

Sources:
- [.gitlab-ci.yml:64-90]()
- [.github/workflows/test_template.yml:149-153]()
- [.gitlab-ci.yml:132-133]()

## Test Framework and CLT Integration

Manticore Search uses a multi-layered testing approach, from unit tests to full containerized integration tests.

### CLT (Command Line Tool) Tests

CLT tests verify high-level scenarios using `.rec` files. The `clt_tests.yml` workflow dynamically builds a matrix of tests by scanning directories like `test/clt-tests/core`, `test/clt-tests/replication`, and `test/clt-tests/sharding` [[.github/workflows/clt_tests.yml:67-94]]().

### Test Execution Logic (ubertest.php)

The `ubertest.php` script is the core orchestrator for Manticore tests. It manages:
- Starting and stopping `searchd` [[test/ubertest.php:99]]().
- Running `indexer` to prepare data [[test/ubertest.php:103]]().
- Comparing results against a reference "model" [[test/ubertest.php:95-96]]().
- Support for special modes like `--rt` (Real-Time) and `--columnar` [[test/ubertest.php:109-110]]().

### Windows Testing

Windows tests are run on `windows-2022` runners. The workflow initializes a local MySQL instance with specific test databases (`test`, `test1`...`test9`) and installs PHP with the `mysqli` extension before running CTest [[.github/workflows/win_test_template.yml:135-148]]().

```mermaid
flowchart TD
    subgraph Ubertest_PHP ["Test Runner Space (ubertest.php)"]
        Settings["settings.inc<br>Port & DB Config"]
        Helpers["helpers.inc<br>MySQLi Wrappers"]
        Searchd["searchd lifecycle<br>--managed or auto-start"]
        Indexer["indexer stage<br>--skip-indexer"]
    end

    subgraph CTest_Bridge ["CTest Integration (test/CMakeLists.txt)"]
        AddTest["add_ubertest()<br>Defines CTest targets"]
        Fixup["fixup_test_name()<br>Sanitizes test IDs"]
        Resource["RESOURCE_GROUPS<br>datadir:1, mysql:1"]
    end

    AddTest --> Ubertest_PHP
    Settings --> Ubertest_PHP
    Helpers --> Ubertest_PHP
```

Sources:
- [test/ubertest.php:20-65]()
- [test/CMakeLists.txt:75-101]()
- [test/settings.inc:10-46]()
- [test/helpers.inc:166-170]()

## Release and Packaging

The release process is automated via `gitlab-release.yml` and `pack_publish.yml`.

### Package Generation

Packages are built using `cmake --target package`. This produces `.deb` for Debian/Ubuntu, `.rpm` for RHEL, and `.tar.gz` for macOS or Windows `.exe` installers [[dist/gitlab-release.yml:35-36](), [dist/gitlab-release.yml:43-46]]().

### Publication Targets

| Target | Trigger | Action |
| :--- | :--- | :--- |
| **Dev** | Commit to `main` | Automated upload to development repositories [[dist/gitlab-release.yml:79-80]]() |
| **Release** | Git Tag `release*` | Manual trigger for production repository upload [[dist/gitlab-release.yml:19-23]()] |
| **PR/Pack** | PR label `pack` | Build and upload artifacts for testing in PR [[.github/workflows/pack_publish.yml:107-118]]() |

Sources:
- [dist/gitlab-release.yml:16-48]()
- [.github/workflows/pack_publish.yml:156-175]()
- [dist/gitlab-release.yml:64-81]()

## Pipeline Variables

Key environment variables that control the CI/CD behavior:

| Variable | Description | Source |
| :--- | :--- | :--- |
| `DISTR` | Target OS distribution (e.g., `jammy`, `rhel9`, `windows`) | [.gitlab-ci.yml:59]() |
| `arch` | CPU architecture (`x86_64`, `aarch64`) | [.gitlab-ci.yml:60]() |
| `UNITY_BUILD` | Enables CMake unity builds for faster compilation | [.gitlab-ci.yml:14]() |
| `WITH_COVERAGE` | Enables instrumentation for code coverage reports | [.gitlab-ci.yml:136]() |
| `CTEST_CONFIGURATION_TYPE` | Build type (`Debug`, `RelWithDebInfo`) | [.gitlab-ci.yml:58]() |
| `NO_BUILD` | Skips compilation and runs tests using pre-built artifacts | [.gitlab-ci.yml:145]() |

Sources:
- [.gitlab-ci.yml:12-15]()
- [.gitlab-ci.yml:53-62]()
- [.github/workflows/test_template.yml:93-106]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_template.yml](.github/workflows/build_template.yml)
- [.github/workflows/check_docs.yml](.github/workflows/check_docs.yml)
- [.github/workflows/clt_nightly.yml](.github/workflows/clt_nightly.yml)
- [.github/workflows/clt_tests.yml](.github/workflows/clt_tests.yml)
- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/deploy_docs.yml](.github/workflows/deploy_docs.yml)
- [.github/workflows/mcl_embeddings_core.yml](.github/workflows/mcl_embeddings_core.yml)
- [.github/workflows/mcl_pack_publish.yml](.github/workflows/mcl_pack_publish.yml)
- [.github/workflows/mcl_package_build.yml](.github/workflows/mcl_package_build.yml)
- [.github/workflows/mcl_runtime_build.yml](.github/workflows/mcl_runtime_build.yml)
- [.github/workflows/nightly_dumps.yml](.github/workflows/nightly_dumps.yml)
- [.github/workflows/nightly_fuzzer.yml](.github/workflows/nightly_fuzzer.yml)
- [.github/workflows/nightly_integration.yml](.github/workflows/nightly_integration.yml)
- [.github/workflows/nightly_memleaks.yml](.github/workflows/nightly_memleaks.yml)
- [.github/workflows/pack_publish.yml](.github/workflows/pack_publish.yml)
- [.github/workflows/pack_publish_galera.yml](.github/workflows/pack_publish_galera.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.github/workflows/test_template.yml](.github/workflows/test_template.yml)
- [.github/workflows/win_test_template.yml](.github/workflows/win_test_template.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [actions/update-deps/action.yml](actions/update-deps/action.yml)
- [cmake/CommonInfo.cmake](cmake/CommonInfo.cmake)
- [cmake/FindMysql.cmake](cmake/FindMysql.cmake)
- [cmake/FindZSTD.cmake](cmake/FindZSTD.cmake)
- [cmake/builds/CommonDeb.cmake](cmake/builds/CommonDeb.cmake)
- [cmake/builds/CommonRpm.cmake](cmake/builds/CommonRpm.cmake)
- [cmake/builds/VersionDeps.cmake](cmake/builds/VersionDeps.cmake)
- [cmake/builds/build_bionic.cmake](cmake/builds/build_bionic.cmake)
- [cmake/builds/build_buster.cmake](cmake/builds/build_buster.cmake)
- [cmake/builds/build_focal.cmake](cmake/builds/build_focal.cmake)
- [cmake/builds/build_macosbrew.cmake](cmake/builds/build_macosbrew.cmake)
- [cmake/builds/build_stretch.cmake](cmake/builds/build_stretch.cmake)
- [cmake/builds/build_windows.cmake](cmake/builds/build_windows.cmake)
- [cmake/builds/build_xenial.cmake](cmake/builds/build_xenial.cmake)
- [cmake/helpers.cmake](cmake/helpers.cmake)
- [config/config_cmake.h.in](config/config_cmake.h.in)
- [dist/CPackOptions.cmake.in](dist/CPackOptions.cmake.in)
- [dist/build_dockers/nsis/Dockerfile](dist/build_dockers/nsis/Dockerfile)
- [dist/build_dockers/nsis/deploy.sh](dist/build_dockers/nsis/deploy.sh)
- [dist/build_dockers/nsis/nsis_src_parser.sh](dist/build_dockers/nsis/nsis_src_parser.sh)
- [dist/build_dockers/nsis/nsisscript.nsi](dist/build_dockers/nsis/nsisscript.nsi)
- [dist/build_dockers/nsis/nsisunz.dll](dist/build_dockers/nsis/nsisunz.dll)
- [dist/nsis-release.yml](dist/nsis-release.yml)
- [src/CMakeLists.txt](src/CMakeLists.txt)

</details>



This document describes the automated release pipeline for Manticore Search, including the CI/CD workflow, multi-platform package building, testing infrastructure, and deployment to repositories and Docker Hub. The process is orchestrated through GitHub Actions and GitLab CI/CD, providing comprehensive coverage across Linux distributions, macOS, and Windows.

## Pipeline Overview

The release process is driven by several key GitHub Actions workflows and legacy GitLab configurations.

**Test Workflow (`.github/workflows/test.yml`)**: Triggered on pushes to `main` and `manticore-*` branches, and on pull requests [ .github/workflows/test.yml:10-29]().
- **Meta**: Resolves branch info, calculates source hashes, and checks for cached test-kit images [ .github/workflows/test.yml:39-142]().
- **Build**: Compiles binaries for various platforms (Linux, Windows) using reusable templates [ .github/workflows/test.yml:323-380]().
- **Testing**: Executes the comprehensive Ubertest suite and Google Tests [ .github/workflows/test.yml:430-520]().

**Pack and Publish Workflow (`.github/workflows/pack_publish.yml`)**: Triggered after successful tests on `main` or manually via tags/labels [ .github/workflows/pack_publish.yml:5-28]().
- **Version Management**: Uses `semver-tagger-action` to calculate the next version based on conventional commits [ .github/workflows/pack_publish.yml:149-155]().
- **Packaging**: Builds `.deb`, `.rpm`, and `.tar.gz` packages for multiple distributions (Ubuntu, Debian, RHEL/Alma, Amazon Linux) [ .github/workflows/pack_publish.yml:230-380]().
- **Repository Upload**: Publishes packages to development or release repositories [ .github/workflows/pack_publish.yml:500-550]().

### Workflow Association Diagram

The following diagram bridges the high-level release stages to the specific GitHub Action jobs and scripts.

```mermaid
flowchart TD
    subgraph "CI Space (.github/workflows/)"
        test_yml["test.yml\n(Workflow)"]
        pack_pub_yml["pack_publish.yml\n(Workflow)"]
        clt_tests_yml["clt_tests.yml\n(Reusable Workflow)"]
    end

    subgraph "Code Space (dist/)"
        dl_bundle_deps["download_bundle_deps.sh"]
        resolve_repo["resolve_repo_artifact.sh"]
        docker_deploy["dockerhub_deploy.sh"]
    end

    test_yml -->|"calls"| clt_tests_yml
    test_yml -->|"triggers on success"| pack_pub_yml
    pack_pub_yml -->|"uses"| resolve_repo
    pack_pub_yml -->|"uses"| dl_bundle_deps
    pack_pub_yml -->|"publishes via"| docker_deploy
```
Sources: [.github/workflows/test.yml:1-50](), [.github/workflows/pack_publish.yml:1-100](), [.github/workflows/clt_tests.yml:1-30]()

## Package Building System

Manticore uses CMake and CPack to generate distribution-specific packages. The configuration is split into common metadata and platform-specific logic.

### Platform Configurations

| Platform | Configuration File | Key Features |
|----------|--------------------|--------------|
| Debian/Ubuntu | `cmake/builds/CommonDeb.cmake` | Handles `postinst`/`prerm` scripts, systemd service generation, and `shlibdeps` calculation [ cmake/builds/CommonDeb.cmake:33-145](). |
| RHEL/Alma | `cmake/builds/CommonRpm.cmake` | Manages RPM spec definitions, debuginfo packaging, and directory ownership [ cmake/builds/CommonRpm.cmake:51-155](). |
| Windows | `cmake/builds/build_windows.cmake` | Configures NSIS installer and Windows-specific dependency paths [ cmake/builds/build_windows.cmake:1-50](). |

### Build Job Data Flow

```mermaid
graph LR
    subgraph "Input"
        SRC["Source Code"]
        MCL["Manticore Columnar Lib\n(Submodule)"]
    end

    subgraph "CMake Processing (src/CMakeLists.txt)"
        CONFIG["config_cmake.h.in"] --> GEN_H["config.h"]
        MCL_API["GetColumnar.cmake"] --> TARGET_LNK["lextra"]
    end

    subgraph "CPack Output"
        DEB["manticore-server-core.deb"]
        RPM["manticore-server-core.rpm"]
        TAR["manticore.tar.gz"]
    end

    SRC --> CONFIG
    MCL --> MCL_API
    GEN_H --> TARGET_LNK
    TARGET_LNK --> DEB
    TARGET_LNK --> RPM
    TARGET_LNK --> TAR
```
Sources: [src/CMakeLists.txt:21-40](), [cmake/builds/CommonDeb.cmake:33-43](), [cmake/builds/CommonRpm.cmake:51-60]()

### Bundle Package Building
When the `PACK_BUNDLE` flag is enabled, the build system creates a monolithic package containing the daemon and all required dependencies [ CMakeLists.txt:55-56]().
- **Dependency Download**: The script `dist/download_bundle_deps.sh` is invoked during configuration to fetch pre-compiled dependencies [ CMakeLists.txt:79-89]().
- **Metadata Integration**: CMake reads `.bundle_depends.deb` or `.bundle_requires.rpm` to populate `CPACK_DEBIAN_BUNDLE_PACKAGE_DEPENDS` or `CPACK_RPM_BUNDLE_PACKAGE_REQUIRES` [ CMakeLists.txt:99-136]().
- **Package Conflicts**: The bundle package is configured to replace and break existing split packages like `manticore-server` and `manticore-tools` [ CMakeLists.txt:107-128]().

Sources: [CMakeLists.txt:55-157]()

## Testing Infrastructure

Release candidates undergo several layers of testing before publication.

### 1. Ubertests (Functional Testing)
The `test_template.yml` orchestrates functional tests inside the `manticoresearch/ubertests_public` container [ .github/workflows/test_template.yml:81-92]().
- **Environment**: Sets up PHP 8.2, MySQL 8.0, and AOT morphology files [ .github/workflows/test_template.yml:117-148]().
- **Execution**: Runs `ctest` which executes the PHP-based test runner [ .github/workflows/test_template.yml:153]().

### 2. CLT (Command Line Tool) Tests
CLT tests validate the system from a user perspective using `.rec` files [ .github/workflows/clt_tests.yml:101-106]().
- **Discovery**: A Python script dynamically builds a test matrix by scanning `test/clt-tests/` directories [ .github/workflows/clt_tests.yml:57-129]().
- **Parallelization**: Tests are split into 20 chunks to run in parallel [ .github/workflows/clt_tests.yml:108-123]().

### 3. Nightly Tests
The `clt_nightly.yml` workflow runs every evening to validate installation and upgrade paths across a wide matrix of OS images (Alma 8/9/10, Ubuntu Bionic/Focal/Jammy/Noble, Debian Bullseye/Bookworm/Trixie) [ .github/workflows/clt_nightly.yml:4-79]().

Sources: [.github/workflows/test_template.yml:1-155](), [.github/workflows/clt_tests.yml:1-130](), [.github/workflows/clt_nightly.yml:1-115]()

## Docker and Distribution

Once packages are built and verified, they are published to public repositories.

### Docker Image Publication
The release process triggers the publication of Docker images to GitHub Container Registry (GHCR) and Docker Hub.
- **Test Kit Images**: Intermediate "test-kit" images are tagged with the source hash for reuse in CI [ .github/workflows/test.yml:122-142]().
- **Production Images**: Official releases are built using `dist/dockerhub_deploy.sh` and tagged with the semantic version.

### Repository Management
Packages are uploaded to Manticore's APT and YUM repositories.
- **MCL Integration**: The build system ensures that `manticore-columnar-lib` (MCL) dependencies are correctly resolved via `dist/resolve_repo_artifact.sh` [ .github/workflows/pack_publish.yml:83-85]().
- **Version Synchronization**: Dependencies on `manticore-tzdata`, `manticore-buddy`, and `manticore-backup` are pinned to specific version ranges defined in `cmake/builds/VersionDeps.cmake` [ cmake/builds/CommonRpm.cmake:53-57](), [ cmake/builds/CommonDeb.cmake:35-39]().

Sources: [.github/workflows/test.yml:122-142](), [.github/workflows/pack_publish.yml:83-85](), [cmake/builds/CommonDeb.cmake:35-39]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/accumulator.cpp](src/accumulator.cpp)
- [src/accumulator.h](src/accumulator.h)
- [src/client_task_info.cpp](src/client_task_info.cpp)
- [src/client_task_info.h](src/client_task_info.h)
- [src/coroutine.cpp](src/coroutine.cpp)
- [src/coroutine.h](src/coroutine.h)
- [src/daemon/minimize_aggr_result.cpp](src/daemon/minimize_aggr_result.cpp)
- [src/ddl.l](src/ddl.l)
- [src/ddl.y](src/ddl.y)
- [src/detail/coroutine_impl.h](src/detail/coroutine_impl.h)
- [src/gtests/gtests_globalstate.cpp](src/gtests/gtests_globalstate.cpp)
- [src/gtests/gtests_rtstuff.cpp](src/gtests/gtests_rtstuff.cpp)
- [src/gtests/gtests_searchd.cpp](src/gtests/gtests_searchd.cpp)
- [src/gtests/gtests_searchdaemon.cpp](src/gtests/gtests_searchdaemon.cpp)
- [src/gtests/gtests_threadstuff.cpp](src/gtests/gtests_threadstuff.cpp)
- [src/indexer.cpp](src/indexer.cpp)
- [src/mini_timer.cpp](src/mini_timer.cpp)
- [src/mini_timer.h](src/mini_timer.h)
- [src/net_action_accept.cpp](src/net_action_accept.cpp)
- [src/netreceive_api.cpp](src/netreceive_api.cpp)
- [src/netreceive_api.h](src/netreceive_api.h)
- [src/netreceive_http.cpp](src/netreceive_http.cpp)
- [src/netreceive_http.h](src/netreceive_http.h)
- [src/netreceive_ql.cpp](src/netreceive_ql.cpp)
- [src/netreceive_ql.h](src/netreceive_ql.h)
- [src/networking_daemon.cpp](src/networking_daemon.cpp)
- [src/networking_daemon.h](src/networking_daemon.h)
- [src/searchd.cpp](src/searchd.cpp)
- [src/searchdaemon.cpp](src/searchdaemon.cpp)
- [src/searchdaemon.h](src/searchdaemon.h)
- [src/searchdddl.cpp](src/searchdddl.cpp)
- [src/searchdddl.h](src/searchdddl.h)
- [src/searchdexpr.cpp](src/searchdexpr.cpp)
- [src/searchdexpr.h](src/searchdexpr.h)
- [src/searchdfields.cpp](src/searchdfields.cpp)
- [src/searchdha.cpp](src/searchdha.cpp)
- [src/searchdha.h](src/searchdha.h)
- [src/searchdhttp.cpp](src/searchdhttp.cpp)
- [src/searchdreplication.cpp](src/searchdreplication.cpp)
- [src/searchdreplication.h](src/searchdreplication.h)
- [src/searchdsql.cpp](src/searchdsql.cpp)
- [src/searchdsql.h](src/searchdsql.h)
- [src/searchdtask.cpp](src/searchdtask.cpp)
- [src/searchdtask.h](src/searchdtask.h)
- [src/sphinx.cpp](src/sphinx.cpp)
- [src/sphinx.h](src/sphinx.h)
- [src/sphinxexcerpt.cpp](src/sphinxexcerpt.cpp)
- [src/sphinxexcerpt.h](src/sphinxexcerpt.h)
- [src/sphinxexpr.cpp](src/sphinxexpr.cpp)
- [src/sphinxexpr.h](src/sphinxexpr.h)
- [src/sphinxexpr.y](src/sphinxexpr.y)
- [src/sphinxfilter.cpp](src/sphinxfilter.cpp)
- [src/sphinxfilter.h](src/sphinxfilter.h)
- [src/sphinxint.h](src/sphinxint.h)
- [src/sphinxpq.cpp](src/sphinxpq.cpp)
- [src/sphinxpq.h](src/sphinxpq.h)
- [src/sphinxql.l](src/sphinxql.l)
- [src/sphinxql.y](src/sphinxql.y)
- [src/sphinxrt.cpp](src/sphinxrt.cpp)
- [src/sphinxrt.h](src/sphinxrt.h)
- [src/sphinxsearch.cpp](src/sphinxsearch.cpp)
- [src/sphinxsearch.h](src/sphinxsearch.h)
- [src/sphinxsort.cpp](src/sphinxsort.cpp)
- [src/sphinxstd.h](src/sphinxstd.h)
- [src/sphinxutils.cpp](src/sphinxutils.cpp)
- [src/sphinxutils.h](src/sphinxutils.h)
- [src/task_dispatcher.cpp](src/task_dispatcher.cpp)
- [src/task_dispatcher.h](src/task_dispatcher.h)
- [src/task_info.cpp](src/task_info.cpp)
- [src/task_info.h](src/task_info.h)
- [src/testrt.cpp](src/testrt.cpp)
- [src/tests.cpp](src/tests.cpp)
- [src/threadutils.cpp](src/threadutils.cpp)
- [src/threadutils.h](src/threadutils.h)

</details>



This glossary provides definitions for codebase-specific terms, jargon, and domain concepts used within Manticore Search. It is intended to assist onboarding engineers in navigating the system's architecture and implementation details.

## Core System Terms

### searchd
The main daemon process of Manticore Search. It handles incoming network connections, manages the lifecycle of indexes, and orchestrates query execution across multiple threads and coroutines.
*   **Implementation**: `searchd.cpp` serves as the entry point, initializing listeners and global state [src/searchd.cpp:1-133]().
*   **Key Function**: `main()` (not shown in snippet but implied) initializes the environment, loads configuration, and starts the network loop.

### indexer
A command-line utility used to create "plain" (disk-based) indexes from various data sources (SQL, XML, etc.).
*   **Implementation**: `indexer.cpp` [src/indexer.cpp:1-80]().
*   **Key Logic**: It iterates through data sources, tokenizes text, and builds the inverted index files (.sph, .spi, .spd).

### Plain Index (CSphIndex_VLN)
A read-only, disk-based index format optimized for high-performance retrieval. It consists of several files representing the dictionary, doclists, and hitlists.
*   **Code Pointer**: `CSphIndex_VLN` is the primary implementation of the `CSphIndex` interface for disk indexes [src/searchd.cpp:26]().

### Real-Time (RT) Index (RtIndex_c)
An index type that supports immediate `INSERT`, `UPDATE`, and `DELETE` operations. It consists of an in-memory "RAM chunk" and multiple "disk chunks" (segments).
*   **Implementation**: `RtIndex_c` logic is distributed across `sphinxrt.cpp` and `sphinxrt.h` [src/sphinxrt.cpp:14-50]().
*   **Data Flow**: Incoming rows are first stored in a RAM segment; once `rt_mem_limit` is reached, the segment is flushed to disk as a new chunk [src/sphinxrt.cpp:79-94]().

### RowID / DocID
A unique 64-bit identifier for every document in an index. In the code, it is often referred to as `RowID_t`.
*   **Definition**: `RowID_t` is used extensively in query iteration and skip lists [src/sphinxsearch.cpp:26-30]().

**Sources:** [src/searchd.cpp:1-133](), [src/indexer.cpp:1-80](), [src/sphinxrt.cpp:14-94](), [src/sphinxsearch.cpp:26-30]().

---

## Query Processing Jargon

### Match / CSphMatch
A structure representing a single document that matches a search query. It contains the DocID, weight (rank), and attribute values.
*   **Implementation**: `CSphMatch` is the fundamental unit of result sets [src/sphinxint.h:22]().
*   **Usage**: Sorters and Rankers operate on vectors of `CSphMatch` [src/sphinxsort.cpp:66-72]().

### Hit / Hitpos_t
The lowest level of search data, representing the occurrence of a specific word in a specific field at a specific position.
*   **Structure**: Encoded as a 32-bit `DWORD`. High bits store the field number, and lower bits store the position [src/sphinx.h:113-125]().
*   **Hitman**: The `Hitman_c` class provides static methods to pack and unpack these values [src/sphinx.h:128-162]().

### Ranker (ISphRanker)
The component responsible for calculating the relevance score (weight) of a matching document.
*   **Code Entity Space**: `ExtRanker_c` is the base class for most ranking algorithms [src/sphinxsearch.cpp:138-160]().
*   **Algorithms**: Includes `proximity_bm25`, `bm25`, `none`, `wordcount`, etc. [src/sphinx.cpp:194-207]().

### Sorter (ISphMatchSorter)
The component that maintains a queue of the "best" matches found so far, based on the `SORT BY` clause or relevance.
*   **Implementation**: `CSphMatchQueue` implements a binary heap for top-N sorting [src/sphinxsort.cpp:87-100]().

**Sources:** [src/sphinxint.h:22](), [src/sphinxsort.cpp:63-100](), [src/sphinx.h:113-162](), [src/sphinxsearch.cpp:138-160](), [src/sphinx.cpp:194-207]().

---

## Architectural Concepts

### Coroutines (Coro)
A cooperative multitasking mechanism used to handle high-concurrency network I/O and parallel query execution without the overhead of native OS threads for every task.
*   **Implementation**: Managed via `Coro::CurrentScheduler()` [src/sphinxrt.cpp:119-120]().

### Binlog
A write-ahead log used by RT indexes to ensure data durability. Every change to an RT index is recorded in the binlog before being applied to the RAM chunk.
*   **Implementation**: Handled in `binlog.cpp` (referenced in [src/searchd.cpp:25]()) and integrated into RT index operations [src/sphinxrt.cpp:33]().

### Schema (CSphSchema)
Defines the structure of an index, including fields (full-text indexed) and attributes (stored and filterable).
*   **Implementation**: `CSphSchema` and related locator logic [src/sphinx.h:46-47]().

**Sources:** [src/sphinxrt.cpp:119-120](), [src/searchd.cpp:25](), [src/sphinxrt.cpp:33](), [src/sphinx.h:46-47]().

---

## System Entities Bridge

The following diagrams bridge the gap between high-level system concepts and the actual classes/files in the codebase.

### Diagram 1: Data Ingestion & Storage
This diagram maps the process of data entering the system to the code entities responsible for storing it.

```mermaid
graph TD
    subgraph "Natural Language Space"
        "SQL Source"
        "Real-time Insert"
    end

    subgraph "Code Entity Space"
        "SQL Source" --> |"Fetch"| CSphSourceSQL["CSphSource_SQL (src/indexing_sources/source_sql.h)"]
        CSphSourceSQL --> |"Build"| Indexer["indexer.cpp (src/indexer.cpp)"]
        Indexer --> |"Write"| PlainIndex["CSphIndex_VLN (Disk Files)"]

        "Real-time Insert" --> |"Execute"| RtIndex["RtIndex_c (src/sphinxrt.cpp)"]
        RtIndex --> |"Log"| Binlog["Binlog_c (src/binlog.cpp)"]
        RtIndex --> |"Store"| RAMChunk["RtRAMChunk_t (Memory)"]
        RAMChunk --> |"Flush"| DiskChunk["DiskChunk_c (src/sphinxrt.cpp)"]
    end
```
**Sources:** [src/indexer.cpp:1-30](), [src/sphinxrt.cpp:14-45](), [src/searchd.cpp:25-26]().

### Diagram 2: Query Execution Pipeline
This diagram maps a user query to the internal classes that process it.

```mermaid
graph LR
    subgraph "Natural Language Space"
        "SphinxQL Query"
    end

    subgraph "Code Entity Space"
        "SphinxQL Query" --> |"Parse"| SqlParser["sphinxql.y (src/sphinxql.y)"]
        SqlParser --> |"Execute"| SearchHandler["search_handler.cpp (src/daemon/search_handler.cpp)"]
        SearchHandler --> |"Rank"| ISphRanker["ExtRanker_c (src/sphinxsearch.cpp)"]
        SearchHandler --> |"Sort"| ISphMatchSorter["CSphMatchQueue (src/sphinxsort.cpp)"]
        ISphRanker --> |"Match"| CSphMatch["CSphMatch (src/sphinxint.h)"]
        ISphMatchSorter --> |"Result"| NetReceiveQL["netreceive_ql.cpp (src/netreceive_ql.cpp)"]
    end
```
**Sources:** [src/sphinxql.y:1-100](), [src/sphinxsearch.cpp:138-170](), [src/sphinxsort.cpp:87-110](), [src/sphinxint.h:22]().

---

## Technical Abbreviations

| Abbreviation | Full Term | Description | Code Reference |
| :--- | :--- | :--- | :--- |
| **MVA** | Multi-Valued Attribute | An attribute containing a list of 32-bit or 64-bit integers. | `MVA_UPSIZE` [src/sphinxint.h:226]() |
| **VLN** | Variable-Length Numeric | An encoding scheme to save space for integers. | `CSphIndex_VLN` [src/searchd.cpp:26]() |
| **VLB** | Variable-Length Byte | Similar to VLN, used for hitlist compression. | `VLB encoding` [src/sphinxrt.cpp:223]() |
| **IDF** | Inverse Document Frequency | A weight used in ranking to penalize common words. | `global_idf.h` [src/searchd.cpp:19]() |
| **KNN** | K-Nearest Neighbors | Vector search capability for similarity matching. | `knnlib.cpp` [src/searchd.cpp:35]() |
| **SI** | Secondary Index | Additional indexing on attributes for faster filtering. | `secondaryindex.cpp` [src/sphinx.cpp:31]() |

**Sources:** [src/searchd.cpp:19-35](), [src/sphinxrt.cpp:223-230](), [src/sphinxint.h:226-232](), [src/sphinx.cpp:31]().