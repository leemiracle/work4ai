<!-- source: DeepWiki mcp.deepwiki.com · repo Nenkai/GBFRDataTools · page 3 Archive System · fetched 2026-11-16 -->

# Archive System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GBFRDataTools.Archive/Archive.cs](GBFRDataTools.Archive/Archive.cs)
- [GBFRDataTools.Archive/ArchiveBruteforcer.cs](GBFRDataTools.Archive/ArchiveBruteforcer.cs)
- [GBFRDataTools/GBFRDataTools.csproj](GBFRDataTools/GBFRDataTools.csproj)
- [GBFRDataTools/Program.cs](GBFRDataTools/Program.cs)
- [GBFRDataTools/filelist.txt](GBFRDataTools/filelist.txt)
- [README.md](README.md)

</details>



The Archive System provides the core functionality for reading, extracting, and modifying game data from Granblue Fantasy: Relink's packed archive format. This system manages the `data.i` index file and associated `data.X` chunk files, enabling file extraction, loose file registration for modding, and hash-based file lookup.

For detailed information about hash resolution infrastructure used throughout the archive system, see [Hash Resolution System](#4). For specific file discovery techniques and bruteforcing strategies, see [File Discovery System](#3.4). For information about individual file format conversions after extraction, see [File Format Conversions](#6).

## Overview

The archive system uses a two-tier storage format:
- **Index file** (`data.i`): Contains file metadata, hashes, and pointers to data chunks
- **Chunk files** (`data.0`, `data.1`, etc.): Contains LZ4-compressed data chunks

Files are identified by XXHash64 hashes rather than string paths. The system supports both packed files (inside `data.X` archives) and external files (loose files in the `data/` folder), enabling modding by allowing external files to override packed files.

**Sources:** [GBFRDataTools.Archive/Archive.cs:19-518](), [README.md:9-28]()

## Core Components

### DataArchive Class

The `DataArchive` class is the primary interface for interacting with the archive system. It manages loading the index, maintaining hash-to-file mappings, opening archive streams, and extracting files.

```mermaid
graph TB
    subgraph "DataArchive Core State"
        Index["IndexFile<br/>(FlatBuffers schema)"]
        ArchiveStreams["_archiveStreams<br/>Stream[] for data.0, data.1..."]
        HashTables["Hash Tables<br/>- ArchiveFilesHashTable<br/>- ExternalFilesHashTable<br/>- HashToArchiveFile"]
        UnknownHashes["UnknownHashToPotentialFolder<br/>Guessed folder mappings"]
    end
    
    subgraph "Key Methods"
        Init["Init(indexFile)<br/>Loads data.i and filelist.txt"]
        RegisterFile["RegisterFileIfValid(path)<br/>Maps path → hash → index"]
        ExtractFile["ExtractFile(fileName/hash)<br/>Decompresses and writes file"]
        AddExternal["AddExternalFiles(folder)<br/>Scans data/ folder"]
        SaveIndex["SaveIndex(fileName)<br/>Writes modified data.i"]
    end
    
    Init --> Index
    Init --> HashTables
    RegisterFile --> HashTables
    ExtractFile --> ArchiveStreams
    ExtractFile --> Index
    AddExternal --> Index
    SaveIndex --> Index
```

**Key properties:**
- `IndexFile Index`: Parsed FlatBuffers index containing all metadata
- `Dictionary<string, int> ArchiveFilesHashTable`: Maps known file paths to index positions
- `Dictionary<string, int> ExternalFilesHashTable`: Maps external file paths to index positions
- `Dictionary<ulong, string> HashToArchiveFile`: Reverse lookup from hash to path
- `Stream[] _archiveStreams`: Open file streams for each `data.X` archive

**Sources:** [GBFRDataTools.Archive/Archive.cs:19-32](), [GBFRDataTools.Archive/Archive.cs:37-115]()

### IndexFile Schema

The `IndexFile` FlatBuffers schema defines the structure of `data.i`. This binary format is parsed using FlatSharp and contains all metadata needed to locate files within the archives.

| Field | Type | Description |
|-------|------|-------------|
| `Codename` | string | Game codename identifier |
| `XXHashSeed` | uint | Seed value for XXHash (always 0 for file paths) |
| `NumArchives` | uint | Number of `data.X` files |
| `ArchiveFileHashes` | List<ulong> | Sorted list of file hashes in archives |
| `ExternalFileHashes` | List<ulong> | Sorted list of external file hashes |
| `ExternalFileSizes` | List<ulong> | File sizes for external files |
| `FileToChunkIndexers` | List<FileToChunkIndexer> | Maps file index → chunk information |
| `Chunks` | List<DataChunk> | Metadata for compressed chunks |
| `CachedChunkIndices` | List<uint> | Indices of chunks to pre-cache |

**Sources:** [GBFRDataTools.Archive/Archive.cs:24](), [GBFRDataTools.Archive/Archive.cs:43-44](), [README.md:38]()

## Archive Structure

### File Storage Layout

```mermaid
graph LR
    subgraph "File System"
        DataI["data.i<br/>(Index File)"]
        Data0["data.0<br/>(Archive Chunk 0)"]
        Data1["data.1<br/>(Archive Chunk 1)"]
        DataN["data.N<br/>(Archive Chunk N)"]
        DataFolder["data/<br/>(External Files)"]
    end
    
    subgraph "data.i Contents"
        ArchiveHashes["ArchiveFileHashes<br/>(sorted list)"]
        ExternalHashes["ExternalFileHashes<br/>(sorted list)"]
        ChunkIndexers["FileToChunkIndexers<br/>(indirection table)"]
        ChunkMetadata["Chunks<br/>(chunk metadata)"]
    end
    
    DataI --> ArchiveHashes
    DataI --> ExternalHashes
    DataI --> ChunkIndexers
    DataI --> ChunkMetadata
    
    ChunkMetadata -.points to.-> Data0
    ChunkMetadata -.points to.-> Data1
    ChunkMetadata -.points to.-> DataN
    ExternalHashes -.references.-> DataFolder
```

**Sources:** [GBFRDataTools.Archive/Archive.cs:38-115](), [README.md:37-39]()

### Indirection System

The archive uses a two-level indirection system to locate files:

1. **File Hash → File Index**: Binary search in `ArchiveFileHashes` list
2. **File Index → Chunk Info**: Direct lookup in `FileToChunkIndexers` array
3. **Chunk Info → Data**: Read from `data.X` file using `DataChunk` metadata

```mermaid
graph TB
    FilePath["File Path<br/>example: 'system/table/quest.tbl'"]
    Hash["XXHash64<br/>0x8A3F2C1D4E5B6789"]
    
    BinarySearch["Binary Search in<br/>ArchiveFileHashes"]
    FileIndex["File Index<br/>e.g., 1234"]
    
    ChunkIndexer["FileToChunkIndexers[1234]<br/>- ChunkEntryIndex: 42<br/>- OffsetIntoDecompressedChunk: 0x1000<br/>- FileSize: 0x5000"]
    
    ChunkMeta["Chunks[42]<br/>- DataFileNumber: 0<br/>- FileOffset: 0xABCD0000<br/>- Size: 0x8000 (compressed)<br/>- UncompressedSize: 0x20000"]
    
    Archive["data.0"]
    CompressedData["Read 0x8000 bytes<br/>at offset 0xABCD0000"]
    
    Decompress["LZ4 Decompress<br/>0x8000 → 0x20000 bytes"]
    
    FileData["Extract file data<br/>from offset 0x1000<br/>size 0x5000"]
    
    FilePath --> Hash
    Hash --> BinarySearch
    BinarySearch --> FileIndex
    FileIndex --> ChunkIndexer
    ChunkIndexer --> ChunkMeta
    ChunkMeta --> Archive
    Archive --> CompressedData
    CompressedData --> Decompress
    Decompress --> FileData
```

**Sources:** [GBFRDataTools.Archive/Archive.cs:246-287](), [GBFRDataTools.Archive/Archive.cs:289-409]()

### FileToChunkIndexer Structure

The `FileToChunkIndexer` connects a file to its location within a decompressed chunk:

| Field | Type | Description |
|-------|------|-------------|
| `ChunkEntryIndex` | int | Index into `Chunks` array (-1 if empty file) |
| `OffsetIntoDecompressedChunk` | uint | Byte offset within decompressed chunk |
| `FileSize` | uint | Size of file in bytes |

**Sources:** [GBFRDataTools.Archive/Archive.cs:281](), [GBFRDataTools.Archive/Archive.cs:289-332]()

### DataChunk Structure

The `DataChunk` describes a compressed block of data in a `data.X` file:

| Field | Type | Description |
|-------|------|-------------|
| `DataFileNumber` | uint | Which `data.X` file (0 = data.0, etc.) |
| `FileOffset` | ulong | Absolute byte offset in the archive file |
| `Size` | uint | Compressed size in bytes |
| `UncompressedSize` | uint | Decompressed size in bytes |
| `AllocAlignment` | uint | Memory alignment requirement |
| `UnkBool` | bool | Unknown boolean flag |

**Note:** Archive file #2 (`data.2`) is hardcoded not to be read from on PC. It is only used on console versions.

**Sources:** [GBFRDataTools.Archive/Archive.cs:299-300](), [README.md:39]()

## File Extraction Process

### Extraction Workflow

```mermaid
sequenceDiagram
    participant Client
    participant DataArchive
    participant HashTable
    participant IndexFile
    participant Archive as "data.X Stream"
    participant LZ4
    
    Client->>DataArchive: ExtractFile("system/table/quest.tbl")
    DataArchive->>DataArchive: HashPath() → 0x8A3F...
    DataArchive->>HashTable: BinarySearch in ArchiveFileHashes
    HashTable-->>DataArchive: fileIndex = 1234
    
    DataArchive->>IndexFile: FileToChunkIndexers[1234]
    IndexFile-->>DataArchive: ChunkEntryIndex=42, Offset=0x1000, Size=0x5000
    
    DataArchive->>IndexFile: Chunks[42]
    IndexFile-->>DataArchive: DataFile=0, FileOffset=0xABCD0000, Size=0x8000
    
    DataArchive->>Archive: Open data.0 (if not cached)
    DataArchive->>Archive: Seek to 0xABCD0000
    DataArchive->>Archive: Read 0x8000 bytes
    Archive-->>DataArchive: Compressed chunk data
    
    DataArchive->>LZ4: LZ4Codec.Decode()
    LZ4-->>DataArchive: Decompressed chunk (0x20000 bytes)
    
    DataArchive->>DataArchive: Extract bytes[0x1000:0x6000]
    DataArchive->>Client: Write to output file
```

**Sources:** [GBFRDataTools.Archive/Archive.cs:246-287](), [GBFRDataTools.Archive/Archive.cs:289-409]()

### Implementation Details

The extraction process in `ExtractInternal()` uses array pooling for efficient memory management:

1. **Lookup file metadata**: Binary search for hash in `ArchiveFileHashes`
2. **Get chunk indexer**: Direct array access to `FileToChunkIndexers[index]`
3. **Open archive stream**: Lazy-load `data.X` file if not already open
4. **Read compressed chunk**: Seek to `DataChunk.FileOffset` and read `DataChunk.Size` bytes
5. **Decompress**: Use LZ4Codec if `Size != UncompressedSize`
6. **Extract file slice**: Take `FileSize` bytes at `OffsetIntoDecompressedChunk`
7. **Write to disk**: Save to output path with directory creation

**Memory optimization:** Uses `ArrayPool<byte>.Shared` for temporary buffers to reduce GC pressure.

**Sources:** [GBFRDataTools.Archive/Archive.cs:289-409]()

### Unknown File Detection

When extracting unknown files (hash without mapped path), the system attempts to detect file type by magic number:

| Magic Number | File Type | Extension |
|--------------|-----------|-----------|
| `0x425457` | Texture Bundle | `.wtb` |
| `0x4B504B41` | Wwise Package | `.pck` |
| `0x324C4F43` | Collision | `.col` |
| `0x544156` | Vertex Animation | `.vat` |
| `0x464645` | Effect State | `.est` |
| `0xDF` (byte) | MessagePack | `.msg` |
| `0x43425844` | DirectX Shader | `.pso` |
| `0x746F6D` | Motion | `.mot` |
| `0x4D5842` / `0x4C4D58` | Binary XML | `.bxm` |
| `0xEC305D91` @ offset 0x08 | View Layout | `.view.viewb` |
| `0x5A616DF1` @ offset 0x08 | Asset List | `.list.listb` |
| `0xBB92EADE` @ offset 0x08 | Prefab | `.prfb` |

Unknown files are placed in `.unmapped/` folder with guessed subdirectories based on `unknown_hash_to_folder.txt`.

**Sources:** [GBFRDataTools.Archive/Archive.cs:336-393]()

## External Files and Modding

### External File System

The archive system supports loose files in a `data/` folder next to `data.i`. External files override packed archive files, enabling modding without repacking archives.

```mermaid
graph TB
    subgraph "Game Loading Priority"
        Check1["Check ExternalFileHashes<br/>(sorted list)"]
        Check2["Check ArchiveFileHashes<br/>(sorted list)"]
        LoadExternal["Load from data/ folder"]
        LoadArchive["Load from data.X archive"]
        NotFound["File not found"]
    end
    
    GameRequest["Game requests file<br/>by hash"]
    
    GameRequest --> Check1
    Check1 -->|Found| LoadExternal
    Check1 -->|Not found| Check2
    Check2 -->|Found| LoadArchive
    Check2 -->|Not found| NotFound
```

**Sources:** [GBFRDataTools.Archive/Archive.cs:268-271](), [GBFRDataTools.Archive/Archive.cs:412-429]()

### Adding External Files

The `AddExternalFiles()` method scans the `data/` folder and registers all files in the index:

```mermaid
sequenceDiagram
    participant User
    participant CLI
    participant DataArchive
    participant FileSystem
    participant IndexFile
    
    User->>CLI: add-external-files -i data.i
    CLI->>DataArchive: Init("data.i")
    DataArchive-->>CLI: Archive loaded
    
    CLI->>DataArchive: AddExternalFiles("data/")
    DataArchive->>FileSystem: Directory.GetFiles("data/", recursive)
    FileSystem-->>DataArchive: List of file paths
    
    loop For each file
        DataArchive->>DataArchive: Calculate XXHash64 of relative path
        DataArchive->>IndexFile: AddOrUpdateExternalFile(hash, size)
        IndexFile-->>DataArchive: Added/Updated
        DataArchive->>IndexFile: RemoveArchiveFile(hash)
        Note over DataArchive,IndexFile: Remove from archive list<br/>if present
    end
    
    DataArchive->>FileSystem: Write new data.i
    DataArchive-->>CLI: Done
    CLI-->>User: X files registered
```

**Process:**
1. Scan `data/` folder recursively for all files
2. For each file, compute relative path (e.g., `system/table/quest.tbl`)
3. Calculate XXHash64 of the path (case-sensitive)
4. Add hash to sorted `ExternalFileHashes` list
5. Add file size to `ExternalFileSizes` list
6. Remove hash from `ArchiveFileHashes` if present (to prevent duplicate lookup)
7. Save modified `data.i`

**Important:** The game checks `ExternalFileHashes` before `ArchiveFileHashes`, so external files always take priority.

**Sources:** [GBFRDataTools.Archive/Archive.cs:431-453](), [GBFRDataTools.Archive/Archive.cs:455-477](), [GBFRDataTools.Archive/Archive.cs:479-490]()

### Modding Workflow Example

```mermaid
graph LR
    subgraph "Step 1: Extract"
        Extract["Extract file<br/>extract -i data.i<br/>-f system/table/quest.tbl"]
    end
    
    subgraph "Step 2: Edit"
        EditSQL["Convert to SQLite<br/>tbl-to-sqlite"]
        ModifyDB["Edit in DB Browser"]
        ConvertBack["Convert back<br/>sqlite-to-tbl"]
    end
    
    subgraph "Step 3: Register"
        PlaceFile["Place modified file in<br/>data/system/table/quest.tbl"]
        RegisterExt["Register external files<br/>add-external-files -i data.i"]
    end
    
    subgraph "Step 4: Load"
        GameLoad["Game loads modified file<br/>from data/ folder"]
    end
    
    Extract --> EditSQL
    EditSQL --> ModifyDB
    ModifyDB --> ConvertBack
    ConvertBack --> PlaceFile
    PlaceFile --> RegisterExt
    RegisterExt --> GameLoad
```

**Sources:** [README.md:16-21](), [GBFRDataTools/Program.cs:285-329]()

## File Initialization and Discovery

### Initialization Process

When `DataArchive.Init()` is called, the system performs several initialization steps:

1. **Load index file**: Parse `data.i` using FlatBuffers
2. **Load filelist.txt**: Read known file paths and register them
3. **Load unknown_hash_to_folder.txt**: Load heuristics for unknown file organization
4. **Optional bruteforcing** (debug builds): Run discovery algorithms

```mermaid
graph TB
    Init["DataArchive.Init('data.i')"]
    ParseIndex["Parse data.i<br/>IndexFile.Serializer.Parse()"]
    
    LoadFileList["Load filelist.txt<br/>(98.3% coverage)"]
    RegisterKnown["For each line:<br/>RegisterFileIfValid()"]
    PopulateHashTables["Populate<br/>ArchiveFilesHashTable<br/>HashToArchiveFile"]
    
    LoadUnknownMap["Load unknown_hash_to_folder.txt"]
    PopulateUnknownMap["Populate<br/>UnknownHashToPotentialFolder"]
    
    OptionalBruteforce["Optional: ArchiveBruteforcer<br/>(debug builds only)"]
    
    Complete["Initialization complete<br/>Print statistics"]
    
    Init --> ParseIndex
    ParseIndex --> LoadFileList
    LoadFileList --> RegisterKnown
    RegisterKnown --> PopulateHashTables
    PopulateHashTables --> LoadUnknownMap
    LoadUnknownMap --> PopulateUnknownMap
    PopulateUnknownMap --> OptionalBruteforce
    OptionalBruteforce --> Complete
```

**Sources:** [GBFRDataTools.Archive/Archive.cs:37-115]()

### File Registration

The `RegisterFileIfValid()` method is central to building the hash-to-path mappings:

```csharp
// Simplified flow
string normalizedPath = file.Replace('\\', '/').ToLower();
ulong hash = XXHash64.Hash(normalizedPath);

// Try external files first
int fileIdx = Index.ExternalFileHashes.BinarySearch(hash);
if (fileIdx >= 0) {
    ExternalFilesHashTable.TryAdd(normalizedPath, fileIdx);
    return true;
}

// Try archive files
fileIdx = Index.ArchiveFileHashes.BinarySearch(hash);
if (fileIdx >= 0) {
    ArchiveFilesHashTable.TryAdd(normalizedPath, fileIdx);
    HashToArchiveFile.TryAdd(hash, normalizedPath);
    return true;
}

return false; // Hash not found in index
```

**Sources:** [GBFRDataTools.Archive/Archive.cs:122-154]()

### Auto-Update Mechanism

The system can automatically download updated `filelist.txt` from a remote URL:

1. **Check config**: Read `config.txt` for `FetchNewFileList` setting
2. **Rate limiting**: Only check once per 10 minutes (via `LastFetched` timestamp)
3. **ETag caching**: Use HTTP ETag header to avoid unnecessary downloads
4. **Download if changed**: Fetch new file list if ETag differs
5. **Update config**: Save new ETag and timestamp

**Sources:** [GBFRDataTools/Program.cs:721-820]()

## ArchiveBruteforcer System

The `ArchiveBruteforcer` class implements various algorithmic strategies to discover unknown file paths. This is primarily used during development to expand `filelist.txt` coverage.

### Discovery Strategies

```mermaid
graph TB
    subgraph "Numeric Pattern Strategies"
        Incremental["Incremental Numbers<br/>wp0001 → wp0002<br/>em{i:X4} for i in 0..0x10000"]
        Radix["Radix Variants<br/>{i:D4}, {i:X4}, {i:D3}, {i:X3}"]
        OffsetJumps["Offset Jumps<br/>+1, +10, +100, +16, +256"]
    end
    
    subgraph "Reference-Based Strategies"
        FileRefs["File References<br/>Scan .msg/.bxm for paths"]
        ListFiles["List Files (.lst)<br/>Extract and parse"]
        LayoutRefs["Layout LocalIBL<br/>Parse UUIDs from scenes"]
        FSMRefs["FSM Folder References<br/>Extract fsmFolderName_"]
    end
    
    subgraph "Extension Variants"
        ExtSwap["Extension Swapping<br/>.wtb ↔ .tex.texb<br/>.pck ↔ .bnk<br/>.msg ↔ .yml"]
    end
    
    subgraph "Language Variants"
        LangSwap["Language Code Substitution<br/>eng → jpn, chs, cht, deu,<br/>esp, fra, ita, kor, por"]
    end
    
    subgraph "Pattern Prefixes"
        TypePrefix["Entity Type Prefixes<br/>pl, em, np, wp, we, wn,<br/>bg, bh, ba, fp, fe, fn,<br/>et, ef, it, sc, tr, bt"]
    end
    
    Bruteforce["ArchiveBruteforcer.Bruteforce()"]
    
    Bruteforce --> Incremental
    Bruteforce --> Radix
    Bruteforce --> OffsetJumps
    Bruteforce --> FileRefs
    Bruteforce --> ListFiles
    Bruteforce --> LayoutRefs
    Bruteforce --> FSMRefs
    Bruteforce --> ExtSwap
    Bruteforce --> LangSwap
    Bruteforce --> TypePrefix
```

**Sources:** [GBFRDataTools.Archive/ArchiveBruteforcer.cs:31-179]()

### Example Strategies

**1. Incremental Number Bruteforcing:**
```csharp
// Try ±1, ±10, ±100 variations
for (int i = 0; i < 100; i++) {
    archive.RegisterFileIfValid(file.Key.Replace($"{i:D4}", $"{i+1:D4}"));
    archive.RegisterFileIfValid(file.Key.Replace($"{i:X3}", $"{i+1:X3}"));
}
```

**2. Language Variant Discovery:**
```csharp
archive.RegisterFileIfValid(file.Key.Replace("eng", "jpn"));
archive.RegisterFileIfValid(file.Key.Replace("eng", "chs"));
// ... other languages
```

**3. Sequence File Bruteforcing (Animation Metadata):**
```csharp
archive.RegisterFileIfValid(file.Key.Replace("seq.bxm", "seq_edit_effect.bxm"));
archive.RegisterFileIfValid(file.Key.Replace("seq.bxm", "seq_edit_flags.bxm"));
archive.RegisterFileIfValid(file.Key.Replace("seq.bxm", "seq_edit_mesh.bxm"));
// ... other variants
```

**4. FSM Reference Extraction:**
Parses MessagePack `.msg` files, searches for `fsmFolderName_` and `fsmName_` fields, and reconstructs paths:
```
system/fsm/{fsmFolderName_}/{fsmFolderName_}_{fsmName_}_fsm_ingame.msg
```

**5. Layout LocalIBL UUID Discovery:**
Extracts `mUuid` (two uint64 values) from layout files and constructs IBL texture paths:
```
localIBL/{uuid0:x8}{uuid1:x8}.wtb
localIBL/irradiance/{uuid0:x8}{uuid1:x8}_irradiance.wtb
```

**Sources:** [GBFRDataTools.Archive/ArchiveBruteforcer.cs:76-179](), [GBFRDataTools.Archive/ArchiveBruteforcer.cs:620-720](), [GBFRDataTools.Archive/ArchiveBruteforcer.cs:722-772]()

### Coverage Achievement

Through these strategies, the project has achieved **98.3% file path coverage** (as of v1.3.2), meaning 98.3% of all file hashes in `ArchiveFileHashes` have known string paths.

**Sources:** [README.md:36](), [GBFRDataTools.Archive/Archive.cs:104-107]()

## Command-Line Interface

### Extract Single File

```bash
GBFRDataTools extract -i data.i -f "system/table/quest.tbl" -o ./output
```

**Sources:** [GBFRDataTools/Program.cs:168-197](), [GBFRDataTools/Program.cs:823-834]()

### Extract All Known Files

```bash
GBFRDataTools extract-all -i data.i -o ./output
```

Optional flags:
- `-u, --extract-unknown`: Also extract files without known paths (named by hash)
- `-f, --filter`: Only extract paths containing the filter string
- `--overwrite`: Overwrite existing files

**Sources:** [GBFRDataTools/Program.cs:199-267](), [GBFRDataTools/Program.cs:836-853]()

### List Files

```bash
GBFRDataTools list-files -i data.i
```

Outputs three debug files:
- `debug/archive_files.txt`: All files with chunk information
- `debug/archive_files_ord_chunk.txt`: Files ordered by chunk index
- `debug/chunks.txt`: Chunk metadata listing

**Sources:** [GBFRDataTools/Program.cs:269-283](), [GBFRDataTools/Program.cs:855-860]()

### Add External Files for Modding

```bash
GBFRDataTools add-external-files -i data.i -o data_modded.i
```

Scans the `data/` folder and registers all files as external. If `-o` is omitted, overwrites the original `data.i` (with confirmation prompt unless `--overwrite` is specified).

**Sources:** [GBFRDataTools/Program.cs:285-329](), [GBFRDataTools/Program.cs:862-873]()

## Technical Notes

### Memory Management

- **Array Pooling**: Uses `ArrayPool<byte>.Shared` for chunk and decompression buffers to reduce GC pressure
- **Lazy Stream Loading**: Archive streams are only opened when first accessed
- **IDisposable Pattern**: `DataArchive` disposes all open streams on disposal

**Sources:** [GBFRDataTools.Archive/Archive.cs:315-316](), [GBFRDataTools.Archive/Archive.cs:510-517]()

### Compression

All chunks use LZ4 compression. A chunk is uncompressed only if `DataChunk.Size == DataChunk.UncompressedSize`.

**Sources:** [GBFRDataTools.Archive/Archive.cs:323-327]()

### Hash Calculation

File paths are normalized to lowercase with forward slashes before hashing:
```csharp
string normalized = path.Replace('\\', '/').ToLower();
ulong hash = XXHash64.Hash(normalized, seed: 0);
```

**Sources:** [GBFRDataTools.Archive/Archive.cs:124-127](), [GBFRDataTools.Archive/Archive.cs:499-504]()

### Platform Differences

- **PC**: Skips `data.2` entirely (not read)
- **Console**: Uses `data.2` for console-specific assets

**Sources:** [README.md:39]()

### FlatBuffers Serialization

The `data.i` index file uses FlatBuffers for efficient binary serialization. The schema is defined in `IndexFile.fbs` and compiled to C# using FlatSharp with the `GreedyMutable` deserializer strategy.

**Sources:** [README.md:38](), [GBFRDataTools.Archive/Archive.cs:43-44](), [GBFRDataTools.Archive/Archive.cs:493-497]()

---

