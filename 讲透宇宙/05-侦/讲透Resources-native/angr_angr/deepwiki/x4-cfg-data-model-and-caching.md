<!-- source: DeepWiki mcp.deepwiki.com · repo angr/angr · extra page CFG Data Model and Caching · fetched 2026-11-16 -->

# CFG Data Model and Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/knowledge_plugins/cfg/spilling_cfg.py](angr/knowledge_plugins/cfg/spilling_cfg.py)
- [angr/knowledge_plugins/rtdb/rtdb.py](angr/knowledge_plugins/rtdb/rtdb.py)
- [angr/rustylib/cfg_graph.pyi](angr/rustylib/cfg_graph.pyi)
- [native/angr/src/cfg_graph.rs](native/angr/src/cfg_graph.rs)
- [native/angr/src/lib.rs](native/angr/src/lib.rs)
- [tests/knowledge_plugins/cfg/test_cfg_graph.py](tests/knowledge_plugins/cfg/test_cfg_graph.py)
- [tests/knowledge_plugins/cfg/test_cfgmanager_addr_type.py](tests/knowledge_plugins/cfg/test_cfgmanager_addr_type.py)
- [tests/knowledge_plugins/cfg/test_spilling_cfg_graph.py](tests/knowledge_plugins/cfg/test_spilling_cfg_graph.py)
- [tests/knowledge_plugins/rtdb/__init__.py](tests/knowledge_plugins/rtdb/__init__.py)
- [tests/knowledge_plugins/rtdb/test_rtdb_basedir.py](tests/knowledge_plugins/rtdb/test_rtdb_basedir.py)
- [tests/knowledge_plugins/rtdb/test_rtdb_cleanup.py](tests/knowledge_plugins/rtdb/test_rtdb_cleanup.py)
- [tests/serialization/test_pickle.py](tests/serialization/test_pickle.py)

</details>



This page documents the internal data structures used to store Control Flow Graph (CFG) information in `angr`, focusing on the caching, memory-budgeted paging, and LMDB-backed persistence mechanisms implemented via `SpillingCFG`, `SpillingCFGNodeDict`, and the native Rust `CfgGraph` store.

## Overview

The CFG data model in `angr` separates the logical representation (`CFGModel`) from the physical storage layer (`SpillingCFG` and `CfgGraph`), enabling scalable analysis of large binaries [angr/knowledge_plugins/cfg/spilling_cfg.py:3-5](). 

**Key architectural features:**
- **Native Segmented Graph Storage**: Graph topology and edge attributes are managed in Rust via `angr.rustylib.cfg_graph.CfgGraph` [native/angr/src/cfg_graph.rs:1-15]().
- **LRU Caching & Spilling**: `CFGNode` instances are managed by `SpillingCFGNodeDict`, which spills least-recently-used nodes to disk when cache limits are exceeded [angr/knowledge_plugins/cfg/spilling_cfg.py:42-54]().
- **LMDB Backend**: Persistence across sessions is handled by `RuntimeDb` backed by `lmdb` [angr/knowledge_plugins/rtdb/rtdb.py:129-132]().

Sources: [angr/knowledge_plugins/cfg/spilling_cfg.py:3-5](), [native/angr/src/cfg_graph.rs:1-15](), [angr/knowledge_plugins/rtdb/rtdb.py:129-132]()

## CFG Data Model Architecture

The following diagram bridges natural language storage concepts to the underlying code entities in Python and Rust.

Title: CFG Storage Entity Map
```mermaid
graph TB
    subgraph "Python Layer"
        SpillingCFG["SpillingCFG<br/>(angr.knowledge_plugins.cfg.spilling_cfg.SpillingCFG)"]
        NodeDict["SpillingCFGNodeDict<br/>(angr.knowledge_plugins.cfg.spilling_cfg.SpillingCFGNodeDict)"]
        RuntimeDb["RuntimeDb<br/>(angr.knowledge_plugins.rtdb.rtdb.RuntimeDb)"]
    end
    
    subgraph "Native Rust Layer"
        CfgGraph["CfgGraph<br/>(angr.rustylib.cfg_graph.CfgGraph)"]
        MemoryBackend["MemoryBackend<br/>(angr.rustylib.cfg_graph.MemoryBackend)"]
    end
    
    subgraph "Persistence"
        LMDB["LMDB Environment<br/>(lmdb.Environment)"]
    end
    
    subgraph "Data Objects"
        CFGNode["CFGNode<br/>(angr.knowledge_plugins.cfg.cfg_node.CFGNode)"]
    end
    
    SpillingCFG --> NodeDict
    SpillingCFG --> CfgGraph
    NodeDict --> CFGNode
    NodeDict --> RuntimeDb
    RuntimeDb --> LMDB
    CfgGraph --> MemoryBackend
```
Sources: [angr/knowledge_plugins/cfg/spilling_cfg.py:3-5](), [native/angr/src/cfg_graph.rs:1-15](), [angr/knowledge_plugins/rtdb/rtdb.py:129-132]()

## SpillingCFG and Native CfgGraph Storage

`SpillingCFG` serves as the primary graph interface, delegating graph topology and edge attributes to the native Rust `CfgGraph` (`angr.rustylib.cfg_graph.CfgGraph`) [native/angr/src/cfg_graph.rs:1-15]().

### CfgGraph Implementation Details

The native `CfgGraph` struct stores nodes keyed by `(addr, size)` and partitions the graph into address-window segments (`addr >> window_shift`) [native/angr/src/cfg_graph.rs:1-15](). 
- Each segment is an independent petgraph `StableDiGraph` [native/angr/src/cfg_graph.rs:17-18]().
- Edges crossing segment boundaries are stored in both segments via proxy nodes [native/angr/src/cfg_graph.rs:1-15]().
- Segments can be paged using an LRU budget (`budget_bytes`), writing evicted segments out as serialized postcard blobs and reloading them on demand [angr/rustylib/cfg_graph.pyi:16-27]().

Sources: [native/angr/src/cfg_graph.rs:1-15](), [angr/rustylib.cfg_graph.pyi:16-27]()

Title: Native Segmented Graph Data Flow
```mermaid
graph LR
    subgraph "PythonSpillingCFG"
        Query["SpillingCFG.add_edge/has_edge"]
    end
    
    subgraph "RustCfgGraph"
        WindowLookup["WindowPartitioning<br/>(addr >> window_shift)"]
        SegmentGraph["StableDiGraphSegment"]
        Backend["SegmentBackend / MemoryBackend"]
    end
    
    Query --> WindowLookup
    WindowLookup --> SegmentGraph
    SegmentGraph -.evict/load.-> Backend
```
Sources: [native/angr/src/cfg_graph.rs:1-15](), [angr/rustylib.cfg_graph.pyi:8-27]()

## SpillingCFGNodeDict: Node Storage and LRU Caching

`SpillingCFGNodeDict` manages `CFGNode` instances with built-in LRU caching and LMDB spilling [angr/knowledge_plugins/cfg/spilling_cfg.py:42-54]().

### Cache Limits and Eviction

- `cache_limit`: Specifies the maximum number of `CFGNode` objects kept in memory [angr/knowledge_plugins/cfg/spilling_cfg.py:48-54]().
- `_lru_order`: An `OrderedDict` tracking access order for eviction [angr/knowledge_plugins/cfg/spilling_cfg.py:50]().
- When the cache limit is exceeded, nodes are serialized and written to LMDB via `RuntimeDb` [angr/knowledge_plugins/cfg/spilling_cfg.py:42-54]().

Sources: [angr/knowledge_plugins/cfg/spilling_cfg.py:42-54]()

## RuntimeDb and Persistence Integration

The `RuntimeDb` knowledge base plugin manages external storage-backed databases (using `lmdb`) for `angr` components including `SpillingCFGNodeDict` and function spilling dictionaries [angr/knowledge_plugins/rtdb/rtdb.py:129-132]().

- **Fork Safety**: `RuntimeDbForkCondom` registers fork callbacks using `os.register_at_fork` to reopen LMDB environments in child processes, avoiding `ReaderFullError` [angr/knowledge_plugins/rtdb/rtdb.py:108-118]().
- **Process Cleanup**: Atexit handlers and shared lock pinning (`angr_rtdb.pin`) ensure temporary LMDB directories are cleaned up safely when processes exit [angr/knowledge_plugins/rtdb/rtdb.py:25-40]().

Sources: [angr/knowledge_plugins/rtdb/rtdb.py:25-132]()

---

