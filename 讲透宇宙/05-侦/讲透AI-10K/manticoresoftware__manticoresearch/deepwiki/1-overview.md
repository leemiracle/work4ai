<!-- source: DeepWiki mcp.deepwiki.com · repo manticoresoftware/manticoresearch · page 1 Overview · fetched 2026-11-19 -->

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

