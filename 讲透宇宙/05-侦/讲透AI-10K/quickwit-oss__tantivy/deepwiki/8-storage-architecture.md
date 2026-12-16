<!-- source: DeepWiki mcp.deepwiki.com · repo quickwit-oss/tantivy · page 8 Storage Architecture · fetched 2026-11-19 -->

# Storage Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/directory/directory.rs](src/directory/directory.rs)
- [src/directory/error.rs](src/directory/error.rs)
- [src/directory/managed_directory.rs](src/directory/managed_directory.rs)
- [src/directory/mod.rs](src/directory/mod.rs)
- [src/directory/ram_directory.rs](src/directory/ram_directory.rs)
- [src/error.rs](src/error.rs)

</details>



## Purpose and Scope

This document provides an overview of Tantivy's storage layer, which manages how index data is persisted to disk. The storage layer is built around a **Write-Once Read-Many (WORM)** abstraction called `Directory`, which provides a pluggable interface for different storage backends. This page covers the fundamental storage semantics, the directory abstraction, and the organization of on-disk files.

For detailed information about specific storage components:
- Directory trait implementations and garbage collection: see [Directory Abstraction](#8.1)
- Compressed document storage: see [Document Store](#8.2)
- Inverted index file formats: see [Inverted Index Storage](#8.3)

---

## Write-Once Read-Many Semantics

Tantivy's storage layer enforces **WORM (Write-Once Read-Many)** semantics, which means files cannot be modified after they are written. This design choice provides several critical benefits:

| Characteristic | Description |
|----------------|-------------|
| **Immutability** | Once a file is closed, its contents never change |
| **Concurrency** | Readers never observe partially written data |
| **Simplicity** | No complex locking for read operations |
| **Caching** | Memory-mapped files can be safely cached by the OS |

The WORM model is enforced at the `Directory` trait level [src/directory/directory.rs:107-226](). Attempting to open an existing file for writing returns `OpenWriteError::FileAlreadyExists` [src/directory/error.rs:69-70]().

**Key Implications:**
- Updates are implemented by writing new files, not modifying existing ones
- Deletes are tracked separately (via `.del` files) rather than modifying segments
- Segment merging creates entirely new segment files
- The `meta.json` file is the only file that gets atomically replaced

**Sources:** [src/directory/directory.rs:100-226](), [src/directory/error.rs:65-90]()

---

## Directory Trait Hierarchy

```mermaid
classDiagram
    class Directory {
        <<trait>>
        +open_read(path) FileSlice
        +open_write(path) WritePtr
        +atomic_read(path) Vec~u8~
        +atomic_write(path, data)
        +delete(path)
        +exists(path) bool
        +acquire_lock(lock) DirectoryLock
        +watch(callback) WatchHandle
        +sync_directory()
    }
    
    class MmapDirectory {
        -root_path: PathBuf
        +open(path) MmapDirectory
        +memory-mapped file I/O
        +OS page cache
    }
    
    class RamDirectory {
        -fs: HashMap~PathBuf, FileSlice~
        -watch_router: WatchCallbackList
        +create() RamDirectory
        +in-memory storage
    }
    
    class ManagedDirectory {
        -directory: Box~Directory~
        -meta_informations: HashSet~PathBuf~
        +wrap(dir) ManagedDirectory
        +garbage_collect()
        +list_managed_files()
    }
    
    Directory <|.. MmapDirectory : implements
    Directory <|.. RamDirectory : implements
    Directory <|.. ManagedDirectory : wraps
    ManagedDirectory o-- Directory : decorates
```

**Directory Implementations:**

1. **`MmapDirectory`** - Production storage backend using memory-mapped files for efficient I/O via OS page cache
2. **`RamDirectory`** - In-memory storage using a `HashMap<PathBuf, FileSlice>` [src/directory/ram_directory.rs:73-76](), primarily for testing
3. **`ManagedDirectory`** - Decorator that wraps any `Directory` to add garbage collection by tracking created files [src/directory/managed_directory.rs:40-43]()

The trait defines both sequential I/O operations (`open_read`, `open_write`) and atomic operations (`atomic_read`, `atomic_write`) for small metadata files [src/directory/directory.rs:164-180]().

**Sources:** [src/directory/directory.rs:107-226](), [src/directory/managed_directory.rs:39-93](), [src/directory/ram_directory.rs:117-167]()

---

## Core File Operations

```mermaid
sequenceDiagram
    participant App as Application
    participant Dir as Directory
    participant FS as FileSystem
    
    rect rgb(240, 240, 240)
        note right of App: Sequential Write Path
        App->>Dir: open_write(path)
        Dir->>FS: create file
        Dir-->>App: WritePtr (BufWriter)
        App->>Dir: write data
        App->>Dir: flush()
        App->>Dir: terminate()
        Note over Dir,FS: File now immutable
    end
    
    rect rgb(240, 240, 240)
        note right of App: Read Path
        App->>Dir: open_read(path)
        Dir->>FS: open file handle
        Dir-->>App: FileSlice
        App->>Dir: read_bytes()
        Dir-->>App: OwnedBytes
    end
    
    rect rgb(240, 240, 240)
        note right of App: Atomic Write Path
        App->>Dir: atomic_write(path, data)
        Dir->>FS: write to temp file
        Dir->>FS: atomic rename
        Note over Dir,FS: Atomic visibility
    end
```

**Operation Types:**

| Operation | Use Case | Atomicity | Buffering |
|-----------|----------|-----------|-----------|
| `open_write()` | Large files (segments) | Not atomic | Buffered via `WritePtr` |
| `atomic_write()` | Small files (meta.json) | Atomic | Unbuffered |
| `open_read()` | Any file | N/A | Memory-mapped or cached |
| `atomic_read()` | Small files (meta.json) | Atomic | Unbuffered |

**Important:** The `WritePtr` type is defined as `BufWriter<Box<dyn TerminatingWrite>>` [src/directory/mod.rs:51-55](). Users **must** call `flush()` or `terminate()` before dropping the writer - the destructor does not automatically flush [src/directory/ram_directory.rs:38-49]().

**Sources:** [src/directory/directory.rs:138-180](), [src/directory/mod.rs:51-55](), [src/directory/ram_directory.rs:17-70]()

---

## Segment File Structure

Tantivy organizes data into **segments**, where each segment is a complete, self-contained index. The index metadata file `meta.json` serves as the single source of truth, listing all active segments.

```mermaid
graph TB
    subgraph "Index Directory"
        META["meta.json<br/>(IndexMeta)"]
        MANAGED[".managed.json<br/>(File tracking)"]
        
        subgraph "Segment: UUID_1"
            TERM1[".term<br/>Term Dictionary<br/>(FST)"]
            IDX1[".idx<br/>Postings Lists<br/>(Block compressed)"]
            POS1[".pos<br/>Positions<br/>(Delta encoded)"]
            STORE1[".store<br/>Documents<br/>(LZ4/Zstd)"]
            FAST1[".fast<br/>Fast Fields<br/>(Columnar)"]
            NORM1[".fieldnorm<br/>Field Norms<br/>(BM25)"]
            DEL1[".del<br/>(Optional)<br/>Deleted Docs"]
        end
        
        subgraph "Segment: UUID_2"
            TERM2[".term"]
            IDX2[".idx"]
            POS2[".pos"]
            STORE2[".store"]
            FAST2[".fast"]
            NORM2[".fieldnorm"]
        end
        
        META -.references.-> TERM1
        META -.references.-> TERM2
        MANAGED -.tracks.-> META
        MANAGED -.tracks.-> TERM1
        MANAGED -.tracks.-> STORE1
    end
```

**File Types by Purpose:**

| File Extension | Purpose | Access Pattern | Details |
|----------------|---------|----------------|---------|
| `.term` | Term dictionary | Sequential scan, prefix search | FST-based structure |
| `.idx` | Postings lists | Block-sequential | 128-doc blocks, SIMD compression |
| `.pos` | Term positions | Sequential within posting | Delta-encoded for phrase queries |
| `.store` | Original documents | Random access by DocId | Block-compressed, cached |
| `.fast` | Fast fields (columnar) | Sequential scan, random access | Multiple codecs (bitpacked, sparse) |
| `.fieldnorm` | Document length norms | Random access | For BM25 scoring |
| `.del` | Deleted documents | Bitmap scan | Optional, created on first delete |

Each segment is identified by a UUID, and segment file names follow the pattern `{uuid}.{extension}`.

**Sources:** [src/directory/managed_directory.rs:19-28](), [src/core/mod.rs]()

---

## Index Metadata and Segment Management

```mermaid
graph LR
    subgraph "meta.json Structure"
        META["IndexMeta"]
        META --> SEGMENTS["segments: Vec&lt;SegmentMeta&gt;"]
        META --> OPSTAMP["opstamp: u64"]
        META --> PAYLOAD["payload: Option&lt;String&gt;"]
        
        SEGMENTS --> SEG1["SegmentMeta<br/>id: SegmentId<br/>max_doc: u32<br/>deletes: Option&lt;u64&gt;"]
        SEGMENTS --> SEG2["SegmentMeta<br/>id: SegmentId<br/>..."]
    end
    
    subgraph "Atomicity Guarantee"
        ATOMIC["atomic_write()"]
        ATOMIC --> TEMP["Write to .meta.json.tmp"]
        TEMP --> RENAME["Atomic rename"]
        RENAME --> VISIBLE["New meta.json visible"]
    end
    
    META -.updated via.-> ATOMIC
```

The `meta.json` file is the **single atomic commit point** for the entire index [src/directory/directory.rs:174-180](). All changes to the index (commits, merges, deletes) are made visible by atomically updating this file.

**Key Properties:**
- Lists all segments and their metadata (document count, delete opstamp)
- Updated atomically via `Directory::atomic_write()` [src/directory/directory.rs:174-180]()
- Watched for changes via `Directory::watch()` to enable hot reload [src/directory/directory.rs:211-225]()
- Never modified in-place, always replaced entirely

The `meta.json` format is JSON for human readability and cross-version compatibility. Binary formats are used only for segment data files where performance is critical.

**Sources:** [src/directory/directory.rs:174-225](), [src/core/meta.rs]()

---

## File Lifecycle and Garbage Collection

```mermaid
stateDiagram-v2
    [*] --> Created: open_write()
    Created --> Writing: write data
    Writing --> Flushed: flush()
    Flushed --> Writing: more writes
    Flushed --> Closed: terminate()
    Closed --> Referenced: Added to meta.json
    Referenced --> Living: In active segment
    
    Living --> Orphaned: Removed from meta.json<br/>(after merge/delete)
    Orphaned --> Tracked: In .managed.json
    Tracked --> Deleted: garbage_collect()
    Deleted --> [*]
    
    Living --> Deleted: Direct delete<br/>(rare)
    
    note right of Referenced
        Files in meta.json are "living"
    end note
    
    note right of Orphaned
        Orphaned files await GC
    end note
```

**Managed File Tracking:**

`ManagedDirectory` wraps any `Directory` to provide garbage collection [src/directory/managed_directory.rs:30-43]():

1. **Registration:** Files are added to `.managed.json` **before** creation [src/directory/managed_directory.rs:202-240]()
2. **Living Files:** A callback determines which files are still referenced by `meta.json` [src/directory/managed_directory.rs:109-112]()
3. **Deletion:** Files in `.managed.json` but not in living files are deleted [src/directory/managed_directory.rs:141-146]()
4. **Lock Coordination:** Acquires `META_LOCK` during GC to prevent race conditions [src/directory/managed_directory.rs:138-151]()

**Windows Special Case:** On Windows, memory-mapped files cannot be deleted while mapped. Failed deletions are logged but not treated as errors [src/directory/managed_directory.rs:170-176](), and the files remain in `.managed.json` for the next GC cycle.

**Sources:** [src/directory/managed_directory.rs:95-200](), [src/directory/directory_lock.rs]()

---

## Locking and Concurrency

Tantivy uses file-based locks to coordinate access:

```mermaid
graph TB
    subgraph "Lock Types"
        META_LOCK["META_LOCK<br/>(.tantivy-meta.lock)"]
        WRITER_LOCK["INDEX_WRITER_LOCK<br/>(.tantivy-writer.lock)"]
    end
    
    subgraph "Lock Holders"
        READER["IndexReader::reload()"]
        GC["garbage_collect()"]
        WRITER["IndexWriter::new()"]
    end
    
    READER -.acquires.-> META_LOCK
    GC -.acquires.-> META_LOCK
    WRITER -.acquires.-> WRITER_LOCK
    
    META_LOCK -.prevents.-> RACES["Prevents:<br/>- GC during reload<br/>- Concurrent meta.json updates"]
    WRITER_LOCK -.prevents.-> MULTI["Prevents:<br/>- Multiple writers"]
```

**Lock Semantics:**

- **`META_LOCK`**: Short-lived lock held during `meta.json` reads to prevent GC from deleting files being opened [src/directory/managed_directory.rs:138-151]()
- **`INDEX_WRITER_LOCK`**: Long-lived exclusive lock held by `IndexWriter` to ensure single-writer semantics
- Locks are implemented as empty files whose existence indicates the lock is held [src/directory/directory.rs:74-87]()
- Blocking locks retry with exponential backoff [src/directory/directory.rs:89-98]()

**Sources:** [src/directory/directory.rs:39-98](), [src/directory/managed_directory.rs:138-151](), [src/directory/directory_lock.rs]()

---

## Directory Abstraction Design

The `Directory` trait provides a platform-independent abstraction over filesystem operations, enabling:

1. **Testing:** `RamDirectory` allows fast in-memory tests without I/O
2. **Production:** `MmapDirectory` leverages OS page cache for performance
3. **Composition:** `ManagedDirectory` adds features via decoration pattern
4. **Extensibility:** Custom implementations for cloud storage, encryption, etc.

**Trait Design Highlights:**

- All methods take `&self` (shared reference), enabling concurrent reads [src/directory/directory.rs:107]()
- `DirectoryClone` trait enables `Box<dyn Directory>` cloning [src/directory/directory.rs:229-240]()
- Error types are specific and actionable [src/directory/error.rs:1-203]()
- `sync_directory()` provides `fsync()`-like durability guarantees [src/directory/directory.rs:182-186]()

For detailed implementation specifics, see [Directory Abstraction](#8.1).

**Sources:** [src/directory/directory.rs:100-253](), [src/directory/mod.rs:1-59]()

---

