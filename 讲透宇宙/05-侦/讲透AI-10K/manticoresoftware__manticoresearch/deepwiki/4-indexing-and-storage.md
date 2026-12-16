<!-- source: DeepWiki mcp.deepwiki.com · repo manticoresoftware/manticoresearch · page 4 Indexing and Storage · fetched 2026-11-19 -->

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

