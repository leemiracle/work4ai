<!-- source: DeepWiki mcp.deepwiki.com · repo redis/redis · page 3 Data Storage and Management · fetched 2026-11-19 -->

# Data Storage and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/defrag.c](src/defrag.c)
- [src/dict.c](src/dict.c)
- [src/dict.h](src/dict.h)
- [src/kvstore.c](src/kvstore.c)
- [src/kvstore.h](src/kvstore.h)
- [src/sort.c](src/sort.c)
- [src/t_hash.c](src/t_hash.c)
- [src/t_list.c](src/t_list.c)
- [src/t_set.c](src/t_set.c)
- [src/t_zset.c](src/t_zset.c)
- [tests/unit/client-eviction.tcl](tests/unit/client-eviction.tcl)
- [tests/unit/maxmemory.tcl](tests/unit/maxmemory.tcl)
- [tests/unit/memefficiency.tcl](tests/unit/memefficiency.tcl)
- [tests/unit/replybufsize.tcl](tests/unit/replybufsize.tcl)
- [tests/unit/sort.tcl](tests/unit/sort.tcl)
- [tests/unit/type/hash-field-expire.tcl](tests/unit/type/hash-field-expire.tcl)
- [tests/unit/type/hash.tcl](tests/unit/type/hash.tcl)
- [tests/unit/type/list.tcl](tests/unit/type/list.tcl)
- [tests/unit/type/set.tcl](tests/unit/type/set.tcl)
- [tests/unit/type/zset.tcl](tests/unit/type/zset.tcl)

</details>



## Purpose and Scope

This document provides a high-level overview of how Redis stores and manages data, bridging high-level data types down to low-level memory encodings. It outlines the foundational container structures (`kvstore` and `dict`), memory-efficient compact representations, and links to specialized child pages for deep technical details.

For detailed implementations of standard types, see [Core Data Types Implementation](#3.1). For streaming structures, see [Streams and Consumer Groups](#3.2). For hash table internals, see [Dictionary and Key-Value Store](#3.3). For compact encodings, see [Compact Data Structures](#3.4). For geospatial indexing, see [Geospatial Data](#3.5). For cardinality estimation and bitfields, see [HyperLogLog and Bitfield](#3.6). For similarity search, see [Vector Sets](#3.7). For sparse array structures, see [Array Data Type](#3.8).

---

## Storage Architecture Overview

Redis organizes data in a hierarchical storage stack. High-level commands interact with typed Redis objects (`robj`), which dynamically select internal encodings based on data size and type configuration. These objects are housed within multi-dictionary containers (`kvstore`) that partition keyspaces by database and cluster hash slots.

### Diagram: Storage Hierarchy to Code Entities

```mermaid
graph TB
    subgraph NaturalLanguage["Natural Language Space"]
        NL_KEYS["Key-Value Database"]
        NL_HASH["Hash Datastructure"]
        NL_SET["Set Datastructure"]
        NL_ZSET["Sorted Set Datastructure"]
    end

    subgraph CodeSpace["Code Entity Space"]
        DB["redisDb (server.h)"]
        KVSTORE["kvstore (kvstore.h)"]
        DICT["dict (dict.h)"]
        ROBJ["robj / kvobj (server.h)"]
        ENTRY_HASH["entryHashDictType (t_hash.c)"]
        OPS_SET["setTypeOps (t_set.c)"]
        ZSL["zskiplist (t_zset.c)"]
    end

    NL_KEYS --> DB
    DB --> KVSTORE
    KVSTORE --> DICT
    DICT --> ROBJ
    
    NL_HASH --> ENTRY_HASH
    NL_SET --> OPS_SET
    NL_ZSET --> ZSL
```
**Sources:** [src/server.h:51-68](), [src/dict.h:68-70](), [src/kvstore.h:1-30]()

---

## Dictionary and Key-Value Store

The foundational building block of Redis storage is the hash table implementation defined in `dict.c` and managed across keyspaces via `kvstore.c`.

### Hash Tables (`dict.c`)
The `dict` structure uses chained hash tables supporting incremental rehashing to avoid latency spikes during expansion or shrinking [src/dict.h:1-200](). To optimize memory for sets and hashes (where values are embedded or omitted), `dict` utilizes pointer tagging (`ENTRY_PTR_IS_ODD_KEY`, `ENTRY_PTR_IS_EVEN_KEY`) to store keys directly in bucket slots without allocating a separate `dictEntry` [src/dict.h:15-39]().

### Multi-Dictionary Containers (`kvstore.c`)
`kvstore` wraps multiple dictionaries to facilitate keyspace isolation, database partitioning, and Redis Cluster slot sharding [src/db.c:70-159](). It also tracks memory allocation and key-size histograms (`keysizes_hist`) for introspection via the `INFO` command.

For deep implementation details, see [Dictionary and Key-Value Store](#3.3).

**Sources:** [src/dict.h:15-39](), [src/dict.c:49-65](), [src/db.c:70-131]()

---

## Encoding Strategies and Compact Structures

To minimize memory overhead, Redis employs compact encodings for small objects, automatically converting them to larger pointer-based structures when thresholds are exceeded.

### Diagram: Encoding Selection and Conversion

```mermaid
graph TB
    subgraph Input["Object Input"]
        CMD["Client Command"]
    end

    subgraph ObjectLayer["Redis Object (robj)"]
        ROBJ["robj->encoding"]
    end

    subgraph Encodings["Low-Level Encodings"]
        INTSET["intset.c<br/>(OBJ_ENCODING_INTSET)"]
        LISTPACK["listpack.c<br/>(OBJ_ENCODING_LISTPACK)"]
        QUICKLIST["quicklist.c<br/>(OBJ_ENCODING_QUICKLIST)"]
        SKIPLIST["t_zset.c<br/>(OBJ_ENCODING_SKIPLIST)"]
        HT["dict.c<br/>(OBJ_ENCODING_HT)"]
    end

    CMD --> ROBJ
    ROBJ -->|Small Integers| INTSET
    ROBJ -->|Compact Sequential| LISTPACK
    ROBJ -->|Exceeds Limits| QUICKLIST
    ROBJ -->|Sorted Set B+Tree/Skip| SKIPLIST
    ROBJ -->|Large / Hashed| HT
```
**Sources:** [src/server.h:83-93](), [src/object.c:50-75]()

### Key Compact Data Structures
- **Listpack (`listpack.c`)**: A contiguous memory structure replacing legacy ziplists, used for small hashes, sets, sorted sets, and stream nodes.
- **Intset (`intset.c`)**: A memory-efficient integer array used exclusively for small integer sets [src/rdb.c:22]().
- **Quicklist (`quicklist.c`)**: A doubly-linked list of `listpack` nodes, balancing memory locality with efficient node insertion/deletion [src/server.h:64-65]().
- **Sparse Array (`sparsearray.c`)**: A two-level directory and slice-based structure providing a 64-bit sparse array space for the Array data type [src/server.h:25]().

For details, see [Compact Data Structures](#3.4) and [Array Data Type](#3.8).

**Sources:** [src/server.h:25](), [src/server.h:64-65](), [src/rdb.c:22]()

---

## Data Types Summary

Redis provides a rich set of high-level data types, each backed by specific encoding strategies:

| Data Type | Primary Encodings | Child Page Reference |
|-----------|-------------------|----------------------|
| **Strings** | `RAW`, `EMBSTR`, `INT` | [Core Data Types Implementation](#3.1) |
| **Hashes** | `LISTPACK`, `TMPL_LP`, `HT` | [Core Data Types Implementation](#3.1) |
| **Lists** | `LISTPACK`, `QUICKLIST` | [Core Data Types Implementation](#3.1) |
| **Sets** | `INTSET`, `LISTPACK`, `HT` | [Core Data Types Implementation](#3.1) |
| **Sorted Sets**| `LISTPACK`, `SKIPLIST` | [Core Data Types Implementation](#3.1) |
| **Streams** | `STREAM` (Radix tree + listpack) | [Streams and Consumer Groups](#3.2) |
| **Geospatial** | Sorted Sets (`ZSET`) + Geohash | [Geospatial Data](#3.5) |
| **HyperLogLog**| Raw string / Dense / Sparse representation | [HyperLogLog and Bitfield](#3.6) |
| **Vector Sets**| HNSW Graph (`OBJ_ENCODING_VECTOR`) | [Vector Sets](#3.7) |
| **Array** | `OBJ_ENCODING_SPARSEARRAY` | [Array Data Type](#3.8) |

**Sources:** [src/server.h:83-93](), [src/db.c:16]()

---

