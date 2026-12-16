<!-- source: DeepWiki mcp.deepwiki.com · repo quickwit-oss/tantivy · page 2 Core Concepts · fetched 2026-11-19 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.toml](Cargo.toml)
- [src/core/mod.rs](src/core/mod.rs)
- [src/core/searcher.rs](src/core/searcher.rs)
- [src/indexer/delete_queue.rs](src/indexer/delete_queue.rs)
- [src/indexer/index_writer.rs](src/indexer/index_writer.rs)
- [src/indexer/merge_policy.rs](src/indexer/merge_policy.rs)
- [src/indexer/mod.rs](src/indexer/mod.rs)
- [src/indexer/segment_entry.rs](src/indexer/segment_entry.rs)
- [src/indexer/segment_manager.rs](src/indexer/segment_manager.rs)
- [src/indexer/segment_register.rs](src/indexer/segment_register.rs)
- [src/indexer/segment_updater.rs](src/indexer/segment_updater.rs)
- [src/indexer/segment_writer.rs](src/indexer/segment_writer.rs)
- [src/lib.rs](src/lib.rs)
- [src/postings/postings_writer.rs](src/postings/postings_writer.rs)
- [src/query/query_parser/query_parser.rs](src/query/query_parser/query_parser.rs)
- [src/schema/field_entry.rs](src/schema/field_entry.rs)
- [src/schema/field_type.rs](src/schema/field_type.rs)
- [src/schema/mod.rs](src/schema/mod.rs)
- [src/schema/schema.rs](src/schema/schema.rs)
- [src/schema/term.rs](src/schema/term.rs)
- [src/schema/text_options.rs](src/schema/text_options.rs)

</details>



This page introduces the fundamental concepts that underpin Tantivy's architecture: the `Index`, `Segment`s, immutability, `Opstamp`s, and the write-once-read-many (WORM) model. Understanding these concepts is essential before diving into the indexing pipeline, query execution, or storage details.

For details on the indexing pipeline and segment lifecycle, see [Indexing System](#3). For query execution mechanics, see [Query System](#5). For storage abstractions, see [Storage Architecture](#8).

---

## The Index: Top-Level Container

The `Index` struct is Tantivy's top-level entry point representing a complete search index. It owns the `Directory` (storage abstraction) and `Schema` (field definitions) and provides factory methods to create `IndexWriter` and `IndexReader` instances.

**Diagram: Index Structure and Dependencies**

```mermaid
graph TB
    Index["Index"]
    
    Index --> Dir["Directory<br/>(Storage Layer)"]
    Index --> Schema["Schema<br/>(Field Definitions)"]
    Index --> Settings["IndexSettings"]
    
    Dir --> MmapDir["MmapDirectory"]
    Dir --> RamDir["RamDirectory"]
    
    Schema --> Fields["FieldEntry[]<br/>(name, type, options)"]
    
    Index -.creates.-> IW["IndexWriter<br/>(Exclusive)"]
    Index -.creates.-> IR["IndexReader<br/>(Shared)"]
    
    IW -.writes.-> MetaJSON["meta.json"]
    IR -.reads.-> MetaJSON
```

**Core Index Responsibilities:**

| Responsibility | Description | Code Reference |
|----------------|-------------|----------------|
| **Storage Management** | Owns and provides access to `Directory` | [src/index/index.rs]() |
| **Schema Access** | Provides shared access to field definitions | [src/schema/schema.rs]() |
| **Writer Creation** | Creates exclusive `IndexWriter` with lock | [src/index/index.rs]() |
| **Reader Creation** | Creates shared `IndexReader` instances | [src/index/index.rs]() |
| **Metadata Loading** | Loads `IndexMeta` from `meta.json` | [src/index/index_meta.rs]() |

The `Index` itself does not hold locks or track state—it delegates locking to `IndexWriter` and state tracking to `IndexReader`.

**Sources:** [src/lib.rs:222-227](), [src/index/mod.rs](), [src/core/mod.rs:13-15]()

---

## Schema: Field Definitions

The `Schema` defines the structure of documents in the index. It specifies which fields exist, their types, and how they should be indexed and stored. The schema is immutable after index creation and is stored in `meta.json`.

**Diagram: Schema Construction and Field Types**

```mermaid
graph TB
    subgraph "Schema Construction"
        SB["SchemaBuilder"]
        SB --> AddText["add_text_field()"]
        SB --> AddU64["add_u64_field()"]
        SB --> AddI64["add_i64_field()"]
        SB --> AddF64["add_f64_field()"]
        SB --> AddDate["add_date_field()"]
        SB --> AddJson["add_json_field()"]
        SB --> AddBool["add_bool_field()"]
        SB --> AddBytes["add_bytes_field()"]
        SB --> AddFacet["add_facet_field()"]
        SB --> AddIp["add_ip_addr_field()"]
        SB --> Build["build()"]
        Build --> Schema["Schema"]
    end
    
    subgraph "Field Options"
        Schema --> FE["FieldEntry"]
        FE --> FieldType["FieldType<br/>(Str, U64, I64, etc.)"]
        FE --> Options["Field Options"]
        
        Options --> INDEXED["INDEXED<br/>(Searchable)"]
        Options --> STORED["STORED<br/>(Retrievable)"]
        Options --> FAST["FAST<br/>(Columnar)"]
    end
    
    subgraph "Usage"
        Schema --> Field["Field<br/>(u32 handle)"]
        Field --> DocCreation["Document Creation"]
        Field --> QueryParsing["Query Parsing"]
        Field --> FastFieldAccess["Fast Field Access"]
    end
```

### Field Types

| Type | Rust Type | Use Case | Example |
|------|-----------|----------|---------|
| `Str` | `String` / `&str` | Full-text search | Article titles, body text |
| `U64` | `u64` | Numeric filtering/sorting | IDs, counts |
| `I64` | `i64` | Signed numeric values | Timestamps, deltas |
| `F64` | `f64` | Floating-point values | Scores, prices |
| `Bool` | `bool` | Boolean flags | Published, active |
| `Date` | `DateTime` | Date/time values | Created dates |
| `JsonObject` | `serde_json::Value` | Schemaless nested data | Dynamic attributes |
| `Facet` | `Facet` | Hierarchical categories | `/category/electronics/phones` |
| `Bytes` | `Vec<u8>` | Binary data | Feature vectors |
| `IpAddr` | `Ipv6Addr` | IP addresses | Client IPs |

### Field Options Flags

**`INDEXED`**: Field is searchable via inverted index
- Required for: term queries, phrase queries, full-text search
- Creates: `.term`, `.idx`, `.pos` files

**`STORED`**: Field is stored in document store
- Required for: retrieving field values in search results
- Creates: `.store` file entries

**`FAST`**: Field is stored in columnar format
- Required for: sorting, aggregations, filtering, scoring (fieldnorms)
- Creates: `.fast` file

**Example Schema Definition:**

```rust
let mut schema_builder = Schema::builder();

// Full-text search field (indexed + stored)
let title = schema_builder.add_text_field("title", TEXT | STORED);

// Numeric field for filtering and sorting (indexed + fast)
let price = schema_builder.add_f64_field("price", INDEXED | FAST);

// Stored-only field (not searchable)
let thumbnail = schema_builder.add_bytes_field("thumbnail", STORED);

// JSON field (schemaless)
let metadata = schema_builder.add_json_field("metadata", TEXT | FAST | STORED);

let schema = schema_builder.build();
```

**Sources:** [src/schema/schema.rs:1-265](), [src/schema/field_entry.rs](), [src/schema/field_type.rs](), [src/schema/text_options.rs](), [src/lib.rs:18-52]()

---

## Document: Unit of Indexing

A `Document` is the fundamental unit of data in Tantivy. Documents are collections of field-value pairs that get indexed and stored. Tantivy supports custom document types via the `Document` trait, with `TantivyDocument` as the default implementation.

**Diagram: Document Structure and Flow**

```mermaid
graph TB
    subgraph "Document Creation"
        AppData["Application Data"] --> DocMacro["doc! macro"]
        AppData --> CustomDoc["Custom Document Type"]
        
        DocMacro --> TantivyDoc["TantivyDocument"]
        CustomDoc --> DocTrait["Document trait"]
        
        TantivyDoc --> DocTrait
    end
    
    subgraph "Document Structure"
        DocTrait --> Fields["iter_fields_and_values()"]
        Fields --> FieldValue["(Field, OwnedValue)"]
        
        FieldValue --> TextVal["Str(String)"]
        FieldValue --> U64Val["U64(u64)"]
        FieldValue --> I64Val["I64(i64)"]
        FieldValue --> F64Val["F64(f64)"]
        FieldValue --> DateVal["Date(DateTime)"]
        FieldValue --> JsonVal["Object(JsonObject)"]
        FieldValue --> BytesVal["Bytes(Vec<u8>)"]
    end
    
    subgraph "Indexing Pipeline"
        DocTrait --> IW["IndexWriter::add_document()"]
        IW --> SegWriter["SegmentWriter"]
        
        SegWriter --> InvIndex["Inverted Index<br/>(term → doc)"]
        SegWriter --> FastFields["Fast Fields<br/>(doc → value)"]
        SegWriter --> DocStore["Document Store<br/>(doc → full doc)"]
    end
```

### TantivyDocument Structure

`TantivyDocument` stores field values internally as a `Vec<(Field, OwnedValue)>`, supporting multiple values per field (for multi-valued fields).

```rust
// Using the doc! macro
let doc = doc!(
    title => "Search Engine Basics",
    body => "Full-text search allows...",
    price => 29.99,
    tags => "search",  // First value
    tags => "tutorial" // Second value (multi-valued)
);

// Field access
for (field, value) in doc.iter_fields_and_values() {
    // Process field-value pairs
}
```

### Document Trait

Custom document types implement the `Document` trait, enabling zero-copy indexing of application-native data structures:

```rust
pub trait Document: Send + Sync + 'static {
    type Value<'a>: ReferenceValue<'a> where Self: 'a;
    
    fn iter_fields_and_values(&self) 
        -> impl Iterator<Item = (Field, Self::Value<'_>)>;
}
```

This trait allows applications to index data directly without first converting to `TantivyDocument`, reducing allocations and copies.

**Sources:** [src/schema/document/mod.rs](), [src/lib.rs:18-102](), [src/indexer/segment_writer.rs:147-344]()

---

## DocAddress: Document Identification

A `DocAddress` uniquely identifies a document within a `Searcher` by combining a segment ordinal and a segment-local document ID. This two-level addressing scheme reflects Tantivy's segment-based architecture.

**Diagram: DocAddress Structure and Usage**

```mermaid
graph TB
    subgraph "DocAddress Composition"
        DocAddr["DocAddress"]
        DocAddr --> SegOrd["segment_ord: u32<br/>(position in Searcher)"]
        DocAddr --> DocId["doc_id: u32<br/>(position in Segment)"]
    end
    
    subgraph "Searcher Context"
        Searcher["Searcher"] --> SR0["SegmentReader[0]"]
        Searcher --> SR1["SegmentReader[1]"]
        Searcher --> SR2["SegmentReader[2]"]
        
        SR0 --> Docs0["Documents 0..999"]
        SR1 --> Docs1["Documents 0..1499"]
        SR2 --> Docs2["Documents 0..499"]
    end
    
    subgraph "Document Retrieval"
        DA["DocAddress {<br/>segment_ord: 1,<br/>doc_id: 742<br/>}"]
        
        DA --> Lookup["searcher.doc(doc_address)"]
        Lookup --> SelectSeg["Select SegmentReader[1]"]
        SelectSeg --> GetDoc["store_reader.get(742)"]
        GetDoc --> Doc["Retrieved Document"]
    end
```

### DocAddress Fields

```rust
pub struct DocAddress {
    pub segment_ord: u32,  // Index into Searcher's segment array
    pub doc_id: u32,       // Document ID within that segment
}
```

**`segment_ord`**: Ordinal position in the `Searcher`'s segment array
- **Not** a `SegmentId` (UUID)
- Changes if segments are added/removed/reordered
- Valid only for the `Searcher` that produced it

**`doc_id`**: Segment-local document identifier
- Assigned sequentially during indexing: 0, 1, 2, ...
- Immutable for the lifetime of the segment
- May have gaps due to deletes (but logically contiguous)

### Usage Pattern

```rust
// Search returns DocAddress instances
let top_docs: Vec<(Score, DocAddress)> = 
    searcher.search(&query, &TopDocs::with_limit(10))?;

// Use DocAddress to fetch full documents
for (score, doc_address) in top_docs {
    let doc: TantivyDocument = searcher.doc(doc_address)?;
    println!("Score: {}, Title: {}", score, doc.get_first(title_field));
}
```

### Why Two-Level Addressing?

| Design Choice | Rationale |
|---------------|-----------|
| **Segment Ordinal** | Avoids global document IDs that would require renumbering on merge |
| **Local Doc IDs** | Enables segments to be self-contained and immutable |
| **Temporary Nature** | `DocAddress` is transient—not stored, only used during query processing |
| **Searcher-Specific** | Different `Searcher` generations have different segment orderings |

**Important:** `DocAddress` values are **not stable** across `Searcher` reloads. They should not be cached or stored persistently.

**Sources:** [src/lib.rs:317-342](), [src/core/searcher.rs:84-91](), [src/collector/top_docs.rs]()

---

## Segments: Immutable Building Blocks

At the heart of Tantivy's design is the `Segment`—an immutable, self-contained unit of indexed data. Each segment contains a subset of documents along with all necessary data structures for searching them: inverted indexes, fast fields (columnar storage), and the compressed document store.

**Diagram: Segment Structure**

```mermaid
graph TB
    subgraph "Segment (Immutable)"
        SegMeta["SegmentMeta<br/>(id, max_doc, deletes)"]
        
        subgraph "Inverted Index Files"
            Term[".term<br/>FST term dictionary"]
            Idx[".idx<br/>postings (doc IDs + freqs)"]
            Pos[".pos<br/>term positions"]
        end
        
        subgraph "Fast Fields Files"
            Fast[".fast<br/>columnar storage"]
        end
        
        subgraph "Document Store Files"
            Store[".store<br/>compressed documents<br/>LZ4/Zstd"]
        end
        
        subgraph "Metadata Files"
            FNorm[".fieldnorm<br/>field lengths for BM25"]
            Del[".del<br/>deleted doc bitset<br/>(optional)"]
        end
    end
    
    SegMeta --> Term
    SegMeta --> Fast
    SegMeta --> Store
    SegMeta --> FNorm
    SegMeta -.optional.-> Del
```

**Key Segment Properties:**

1. **Immutability:** Once written to disk, segment files never change
2. **Self-Contained:** Each segment can be searched independently
3. **Identified by UUID:** Each `SegmentMeta` has a unique `SegmentId` (UUID)
4. **Atomic Creation:** All segment files written before being made searchable
5. **Delete Tracking:** Deletions tracked separately via `.del` files (lazy delete)

**Sources:** [src/index/segment.rs](), [src/index/segment_meta.rs](), [Diagram 4: Storage Architecture]()

### Segment Lifecycle States

Segments transition through distinct states during their lifetime:

| State | Description | Searchable? | Modifiable? |
|-------|-------------|-------------|-------------|
| **In-Memory** | Being built by `SegmentWriter` | No | Yes (before finalize) |
| **Uncommitted** | Written to disk, tracked by `SegmentManager` | No | No (immutable on disk) |
| **Committed** | Listed in `meta.json` | Yes | No (immutable) |
| **Merging** | Selected for merge, still searchable | Yes | No (source for new segment) |
| **Obsolete** | Replaced by merge, awaiting GC | No | No (pending deletion) |

**Sources:** [src/indexer/segment_writer.rs](), [src/indexer/segment_manager.rs](), [Diagram 5: Segment Lifecycle]()

## Write-Once-Read-Many (WORM) Model

Tantivy follows a **Write-Once-Read-Many** (WORM) model where data is written immutably and never modified in place. This design principle permeates the entire system and provides several critical benefits.

**Diagram: WORM Data Flow**

```mermaid
graph LR
    subgraph "Write Path"
        Docs["Documents"] --> SW["SegmentWriter<br/>(In-Memory)"]
        SW --> Finalize["finalize()"]
        Finalize --> Disk["Write to Disk<br/>(Immutable Files)"]
    end
    
    subgraph "Modification = New Segment"
        Disk --> Commit["Commit<br/>(meta.json updated)"]
        Commit --> SearchableOld["Old Segment<br/>(Searchable)"]
        Commit --> SearchableNew["New Segment<br/>(Searchable)"]
        
        SearchableOld -.merge.-> Merge["Merge Operation"]
        SearchableNew -.merge.-> Merge
        Merge --> MergedSeg["Merged Segment<br/>(New Immutable Segment)"]
        
        MergedSeg --> GC["Garbage Collection"]
        GC --> Delete["Delete Old Segments"]
    end
```

### WORM Benefits

| Benefit | Description | Implementation |
|---------|-------------|----------------|
| **Lock-Free Reads** | Readers never block on writers or each other | Segments are immutable after creation |
| **Crash Safety** | Uncommitted data never corrupts committed data | Atomic `meta.json` updates |
| **Simple Concurrency** | No complex locking or MVCC required | Reference counting via `Arc<SegmentReader>` |
| **Cache Friendly** | Immutable data can be aggressively cached | OS page cache, application caches |
| **Merge Simplicity** | Merge = sequential read + write | No coordination with concurrent writes |

**Sources:** [src/indexer/segment_writer.rs:182-226](), [src/directory/mod.rs](), [Diagram 1: Overall System Architecture]()

### Handling Updates and Deletes

Since segments are immutable, updates and deletes require special handling:

**Updates:** Implemented as delete + add
1. Delete operation queued with `Opstamp N`
2. New document added with `Opstamp N+1`
3. Both operations applied during commit or merge

**Deletes:** Lazy deletion via bitsets
1. Delete operation queued in `DeleteQueue`
2. During commit, affected documents marked in `.del` file (bitset)
3. During merge, deleted documents simply not copied to new segment

```mermaid
graph TB
    Delete["delete_term(term)"] --> DQ["DeleteQueue<br/>(Opstamp N)"]
    
    DQ --> Commit["commit()"]
    Commit --> ApplyDel["Apply Deletes"]
    
    ApplyDel --> DelFile["Write .del File<br/>(Alive Bitset)"]
    DelFile --> MetaUpdate["Update SegmentMeta<br/>(delete_opstamp = N)"]
    
    MetaUpdate --> Search["Search<br/>(Skip Deleted Docs)"]
    
    Search --> Merge["Merge Operation"]
    Merge --> NewSeg["New Segment<br/>(Deleted Docs Excluded)"]
```

**Sources:** [src/indexer/delete_queue.rs](), [src/indexer/index_writer.rs:95-123](), [src/fastfield/write_alive_bitset.rs]()

## Opstamp: Total Ordering of Operations

An `Opstamp` (operation stamp) is a monotonically increasing `u64` assigned to every index operation. It establishes a **total ordering** across all adds and deletes, ensuring deterministic and consistent behavior.

**Diagram: Opstamp Assignment and Ordering**

```mermaid
graph TB
    Stamper["Stamper<br/>AtomicU64"]
    
    Op1["add_document(doc1)<br/>→ Opstamp 1000"]
    Op2["delete_term(term_a)<br/>→ Opstamp 1001"]
    Op3["add_document(doc2)<br/>→ Opstamp 1002"]
    Op4["delete_term(term_b)<br/>→ Opstamp 1003"]
    Op5["commit()<br/>→ Returns 1003"]
    
    Stamper --> Op1
    Stamper --> Op2
    Stamper --> Op3
    Stamper --> Op4
    Stamper --> Op5
    
    Op1 -.-> Timeline["Timeline"]
    Op2 -.-> Timeline
    Op3 -.-> Timeline
    Op4 -.-> Timeline
    Op5 -.-> Timeline
```

### Opstamp Semantics

**Monotonic Assignment:**
- Each call to `stamper.stamp()` returns the next sequential `u64`
- Shared `Stamper` instance ensures global ordering
- Thread-safe via `AtomicU64`

**Delete Visibility Rules:**
```
Given: delete_term(term) receives Opstamp D
       add_document(doc) receives Opstamp A

If A < D:
  - Document added BEFORE delete
  - Delete APPLIES to document (if term matches)

If A >= D:
  - Document added AFTER delete
  - Delete does NOT apply to document
```

**Example Ordering:**

| Opstamp | Operation | Notes |
|---------|-----------|-------|
| 1000 | `add_document(doc1, field="foo")` | Doc1 added |
| 1001 | `delete_term(field="foo")` | Deletes doc1 (Opstamp 1000 < 1001) |
| 1002 | `add_document(doc2, field="foo")` | Doc2 added |
| 1003 | `add_document(doc3, field="bar")` | Doc3 added |
| 1004 | `delete_term(field="bar")` | Deletes doc3 (1003 < 1004), NOT doc2 |
| 1005 | `commit()` | All operations ≤ 1005 now committed |

**Sources:** [src/lib.rs:293-301](), [src/indexer/stamper.rs](), [src/indexer/index_writer.rs:91-92]()

### Opstamp in Segment Metadata

Each `SegmentMeta` tracks two opstamps:

```rust
pub struct SegmentMeta {
    // ... other fields
    max_doc_opstamp: Opstamp,     // Highest opstamp of docs in segment
    delete_opstamp: Option<Opstamp>, // Highest delete applied to segment
}
```

This enables precise tracking of which deletes have been applied to which segments.

**Sources:** [src/index/segment_meta.rs](), [src/indexer/doc_opstamp_mapping.rs]()

## The Commit Model: Visibility Boundary

A **commit** is the operation that makes buffered changes visible to readers. It represents an atomic transition from uncommitted to committed state, updating the `meta.json` file to reflect the new set of searchable segments.

**Diagram: Commit Process**

```mermaid
sequenceDiagram
    participant Client
    participant IW as IndexWriter
    participant Workers as Worker Threads
    participant SU as SegmentUpdater
    participant Dir as Directory
    participant IR as IndexReader
    
    Note over Client,IW: Phase 1: Buffered Operations
    Client->>IW: add_document(doc1)
    Client->>IW: add_document(doc2)
    Client->>IW: delete_term(term)
    
    Note over Client,IW: Changes in memory, not visible
    
    Note over Client,IW: Phase 2: Commit Triggered
    Client->>IW: commit()
    IW->>IW: prepare_commit()
    IW->>Workers: stop accepting new docs
    IW->>Workers: join all worker threads
    Workers->>Workers: finalize in-memory segments
    Workers-->>IW: segments complete
    
    Note over IW,SU: Phase 3: Segment Registration
    IW->>SU: schedule_commit(opstamp)
    SU->>SU: purge_deletes(opstamp)
    SU->>SU: segment_manager.commit()
    
    Note over SU,Dir: Phase 4: Atomic Metadata Update
    SU->>Dir: atomic_write(meta.json, new_segments)
    Dir->>Dir: sync_directory()
    
    Note over IR: Phase 5: Reader Reload
    IR->>Dir: reload()
    Dir-->>IR: new meta.json
    IR->>IR: create new Searcher
    
    Note over Client,IR: Changes now visible to new searchers
```

### Commit Atomicity Guarantees

1. **Pre-Written Segments:** All segment files fully written to disk before `meta.json` update
2. **Atomic Metadata Write:** `meta.json` updated atomically via `Directory::atomic_write()`
3. **Directory Sync:** `sync_directory()` ensures metadata durability
4. **Crash Recovery:** On restart, index reverts to last successfully committed `meta.json`

### What Happens During Commit

| Step | Action | Result |
|------|--------|--------|
| 1. **Stop Workers** | Block new documents, join worker threads | All pending segments finalized |
| 2. **Apply Deletes** | Process `DeleteQueue` up to commit opstamp | `.del` files written for affected segments |
| 3. **Update State** | Move segments from uncommitted to committed | `SegmentManager` state updated |
| 4. **Write Metadata** | Serialize `IndexMeta` to `meta.json` | New segment list persisted atomically |
| 5. **Garbage Collect** | Schedule cleanup of obsolete files | Old merged segments marked for removal |

**Sources:** [src/indexer/index_writer.rs:618-666](), [src/indexer/segment_updater.rs:383-419](), [src/indexer/segment_updater.rs:31-53]()

### Uncommitted vs. Committed Segments

The `SegmentManager` maintains two separate registries:

```mermaid
graph TB
    SM["SegmentManager"]
    
    SM --> Uncommitted["Uncommitted Registry<br/>SegmentRegister"]
    SM --> Committed["Committed Registry<br/>SegmentRegister"]
    
    Uncommitted --> U1["Segment A<br/>(just flushed)"]
    Uncommitted --> U2["Segment B<br/>(just flushed)"]
    
    Committed --> C1["Segment X<br/>(in meta.json)"]
    Committed --> C2["Segment Y<br/>(in meta.json)"]
    Committed --> C3["Segment Z<br/>(in meta.json)"]
    
    Commit["commit()"] -.moves.-> Uncommitted
    Commit -.to.-> Committed
```

**Uncommitted Segments:**
- Written to disk but not in `meta.json`
- Not visible to readers
- Can be discarded on rollback
- Merge candidates (background merges can start early)

**Committed Segments:**
- Listed in `meta.json`
- Visible to new `Searcher` instances
- Durable (survive crashes)
- Protected from GC while referenced

**Sources:** [src/indexer/segment_manager.rs](), [src/indexer/segment_register.rs]()

## Single Writer, Multiple Readers

Tantivy enforces a **single writer, multiple readers** concurrency model through exclusive locking and immutable data structures.

**Diagram: Concurrency Model**

```mermaid
graph TB
    subgraph "Single Writer (Exclusive)"
        Lock["DirectoryLock<br/>(Filesystem Lock)"]
        IW["IndexWriter"]
        
        Lock --> IW
        
        IW --> Workers["Worker Threads<br/>(Parallel Indexing)"]
        IW --> SU["SegmentUpdater<br/>(Single-Threaded)"]
        IW --> DQ["DeleteQueue"]
    end
    
    subgraph "Multiple Readers (Concurrent)"
        IR["IndexReader<br/>(Arc-wrapped)"]
        
        IR --> S1["Searcher 1<br/>(Thread 1)"]
        IR --> S2["Searcher 2<br/>(Thread 2)"]
        IR --> S3["Searcher 3<br/>(Thread N)"]
        
        S1 --> Segs1["SegmentReaders<br/>(Arc-wrapped)"]
        S2 --> Segs1
        S3 --> Segs2["SegmentReaders<br/>(Different Generation)"]
    end
    
    Directory["Directory<br/>(Shared Storage)"]
    
    IW -.writes.-> Directory
    IR -.reads.-> Directory
```

### Writer Exclusivity

**Exclusive Lock Mechanism:**
1. `IndexWriter::new()` attempts to acquire `DirectoryLock`
2. Lock acquisition fails if another `IndexWriter` exists
3. Lock automatically released when `IndexWriter` is dropped
4. Prevents concurrent writers that could corrupt index

**Lock File Location:** `<index_dir>/.tantivy-writer.lock`

```rust
// Attempting concurrent writers
let writer1 = index.writer(50_000_000)?; // Succeeds
let writer2 = index.writer(50_000_000)?; // Fails with Error::FileAlreadyExists
```

**Sources:** [src/indexer/index_writer.rs:72-74](), [src/indexer/index_writer.rs:266-340](), [src/directory/lock.rs]()

### Reader Concurrency

**Lock-Free Reading:**
- No locks required for read operations
- `Searcher` instances use `Arc<SegmentReader>` for reference counting
- Each `SegmentReader` holds `Arc` to underlying data structures
- Multiple threads can search simultaneously without contention

**Thread Safety Guarantees:**
- `Searcher` is `Clone + Send + Sync`
- Immutable segments prevent data races
- OS page cache shared across all readers
- No writer-reader blocking

**Sources:** [src/core/searcher.rs:68-71](), [src/index/segment_reader.rs]()

### Interaction Pattern

| Writer Action | Reader Impact | Coordination |
|---------------|---------------|--------------|
| `add_document()` | None (uncommitted) | No coordination needed |
| `delete_term()` | None (uncommitted) | No coordination needed |
| `commit()` | New segments available after reload | Via `meta.json` update |
| Segment merge | Old segments remain accessible | Reference counting |
| Garbage collection | Only removes unreferenced files | `ManagedDirectory` tracking |

**Sources:** [src/lib.rs:107-148](), [Diagram 1: Overall System Architecture]()

---

## Commit and Visibility Model

Documents and deletes become visible to readers only after a successful `commit()`. The commit process involves multiple coordinated steps.

```mermaid
sequenceDiagram
    participant Client
    participant IW as IndexWriter
    participant Workers as Worker Threads
    participant SU as SegmentUpdater
    participant Dir as Directory
    participant IR as IndexReader
    
    Client->>IW: add_document(doc1)
    Client->>IW: add_document(doc2)
    Client->>IW: delete_term(term)
    
    Note over Client,IW: Changes buffered, not visible
    
    Client->>IW: commit()
    IW->>IW: prepare_commit()
    IW->>IW: recreate_document_channel()
    IW->>Workers: join all workers
    Workers->>Workers: finalize segments
    Workers->>SU: schedule_add_segment()
    
    IW->>SU: schedule_commit(opstamp)
    SU->>SU: purge_deletes(opstamp)
    SU->>SU: segment_manager.commit()
    SU->>Dir: save_metas() → meta.json
    Dir->>Dir: atomic_write + sync
    
    IW-->>Client: Opstamp
    
    Note over IR: Changes now visible
    
    Client->>IR: reload()
    IR->>Dir: load meta.json
    IR->>IR: create new Searcher
    Client->>IR: searcher()
    IR-->>Client: Searcher (new generation)
```

### Atomicity Guarantees

1. **Atomic Metadata Write:** `meta.json` is written atomically via `Directory::atomic_write()`
2. **Segment Files Pre-Written:** All segment files are written before `meta.json` update
3. **Crash Recovery:** On restart, the index reverts to the last committed `meta.json`

**Sources:** [src/indexer/index_writer.rs:618-666](), [src/indexer/segment_updater.rs:383-419](), [src/indexer/segment_updater.rs:31-53]()

---

## Opstamp: Total Ordering

An `Opstamp` is a monotonically increasing `u64` assigned to every index operation (add or delete). It establishes a total ordering across all operations, ensuring consistency.

```mermaid
graph TB
    Stamper["Stamper<br/>(Shared via Arc)"]
    
    Stamper --> Counter["AtomicU64<br/>(current_opstamp)"]
    
    IW["IndexWriter"] --> |stamp| Stamper
    DQ["DeleteQueue"] --> |stamp| Stamper
    SU["SegmentUpdater"] --> |stamp| Stamper
    
    Op1["Add Doc<br/>Opstamp=1000"]
    Op2["Delete Term<br/>Opstamp=1001"]
    Op3["Add Doc<br/>Opstamp=1002"]
    Op4["Commit<br/>Opstamp=1002"]
    
    Counter -.-> Op1
    Counter -.-> Op2
    Counter -.-> Op3
    Counter -.-> Op4
```

### Opstamp Semantics

- **Add Operations:** Assigned an opstamp when `add_document()` is called
- **Delete Operations:** Assigned an opstamp when `delete_term()` or `delete_query()` is called
- **Commit Boundary:** `commit()` returns the highest opstamp included in that commit
- **Delete Visibility:** A delete at opstamp `N` only affects documents added at opstamp `< N`

### Example Ordering

```
Opstamp  Operation              Visible After Commit?
------------------------------------------------------
1000     Add Doc A              Yes (if committed ≥ 1000)
1001     Delete "term:foo"      Yes (affects Doc A)
1002     Add Doc B              Yes (if committed ≥ 1002)
1003     Delete "term:bar"      Yes (does NOT affect Doc A or B)
1004     Commit                 ← All ops ≤ 1004 now visible
```

**Sources:** [src/lib.rs:295-303](), [src/indexer/stamper.rs](), [src/indexer/index_writer.rs:91-92]()

---

## Write and Read Path Separation

Tantivy's architecture enforces strict separation between write and read paths, preventing readers from blocking writers and vice versa.

| Aspect | Write Path | Read Path |
|--------|------------|-----------|
| **Concurrency** | Single-threaded coordination via `SegmentUpdater` | Highly concurrent, lock-free |
| **Entry Point** | `IndexWriter` | `IndexReader` → `Searcher` |
| **Lock Mechanism** | Exclusive `DirectoryLock` | Reference counting (`Arc`) |
| **Segment State** | Modifies uncommitted segments | Reads committed segments |
| **Visibility** | Changes visible after `commit()` | Immutable snapshots |
| **Thread Safety** | Internally synchronized | `Send + Sync` |

### Write Path Components

```mermaid
graph TB
    subgraph "Write Path (Exclusive)"
        IW["IndexWriter<br/>(Exclusive Lock)"]
        Workers["Worker Threads<br/>(Parallel Indexing)"]
        SW["SegmentWriter<br/>(Per Thread)"]
        SU["SegmentUpdater<br/>(Single Thread)"]
        SM["SegmentManager"]
        MP["MergePolicy"]
        Merger["IndexMerger<br/>(Merge Threads)"]
    end
    
    IW --> Workers
    Workers --> SW
    SW --> SU
    SU --> SM
    SU --> MP
    MP --> Merger
    Merger --> SU
```

### Read Path Components

```mermaid
graph TB
    subgraph "Read Path (Shared)"
        IR["IndexReader<br/>(Arc-wrapped)"]
        S1["Searcher 1<br/>(Arc-wrapped)"]
        S2["Searcher 2<br/>(Arc-wrapped)"]
        SN["Searcher N<br/>(Arc-wrapped)"]
    end
    
    subgraph "Per Searcher"
        SR["SegmentReader<br/>(Immutable)"]
        InvIdx["InvertedIndex"]
        FF["FastFields"]
        Store["DocStore"]
    end
    
    IR --> S1
    IR --> S2
    IR --> SN
    
    S1 --> SR
    SR --> InvIdx
    SR --> FF
    SR --> Store
```

**Sources:** [src/lib.rs:107-148](), [src/indexer/index_writer.rs:65-93](), [src/core/searcher.rs:64-71]()

---

## Directory Lock and Lifecycle

The `IndexWriter` acquires a `DirectoryLock` on creation, preventing multiple writers. The lock is released when the `IndexWriter` is dropped, allowing a new writer to be created.

```mermaid
stateDiagram-v2
    [*] --> Unlocked: Index exists
    Unlocked --> Locked: IndexWriter::new()
    Locked --> Unlocked: IndexWriter dropped
    Locked --> [*]: Error/Panic
    
    note right of Locked
        Only one IndexWriter
        can exist at a time
    end note
    
    note right of Unlocked
        Multiple readers
        can exist concurrently
    end note
```

### Lock Files

- **`INDEX_WRITER_LOCK`:** Prevents concurrent `IndexWriter` instances
- **`META_LOCK`:** Used during `meta.json` write operations (short-lived)

**Sources:** [src/indexer/index_writer.rs:72-74](), [src/indexer/index_writer.rs:266-340]()

---

## Rollback Mechanism

The `IndexWriter::rollback()` method discards all uncommitted changes and reverts to the last committed state. This is implemented by killing the current `IndexWriter` and creating a new one.

```mermaid
sequenceDiagram
    participant Client
    participant IW as IndexWriter
    participant SU as SegmentUpdater
    participant Lock as DirectoryLock
    
    Client->>IW: add_document(doc1)
    Client->>IW: add_document(doc2)
    
    Note over Client,IW: Changes not yet committed
    
    Client->>IW: rollback()
    IW->>SU: kill()
    IW->>Lock: take lock
    IW->>IW: Create new IndexWriter
    IW->>IW: Drain document channel
    
    IW-->>Client: committed_opstamp
    
    Note over Client,IW: All uncommitted changes discarded
```

**Sources:** [src/indexer/index_writer.rs:556-595]()

---

## Summary

Tantivy's core architecture achieves high-performance concurrent search and indexing through:

1. **Exclusive Writer:** Single `IndexWriter` with `DirectoryLock` eliminates write-write conflicts
2. **Immutable Readers:** `Searcher` snapshots provide lock-free, thread-safe reads
3. **Opstamp Ordering:** Monotonic `Opstamp` values establish total ordering across operations
4. **SearcherGeneration:** Precise tracking enables efficient caching and warming
5. **Commit Atomicity:** Atomic `meta.json` writes ensure crash consistency
6. **Path Separation:** Independent write and read paths prevent mutual blocking

This design allows Tantivy to support thousands of concurrent searches while continuously indexing new documents, with readers never blocking writers and vice versa.

**Sources:** [src/lib.rs:107-148](), [src/indexer/index_writer.rs:65-93](), [src/core/searcher.rs:15-71](), [src/indexer/segment_updater.rs:253-270]()

---

