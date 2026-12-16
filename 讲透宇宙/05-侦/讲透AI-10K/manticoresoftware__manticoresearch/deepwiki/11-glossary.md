<!-- source: DeepWiki mcp.deepwiki.com · repo manticoresoftware/manticoresearch · page 11 Glossary · fetched 2026-11-19 -->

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