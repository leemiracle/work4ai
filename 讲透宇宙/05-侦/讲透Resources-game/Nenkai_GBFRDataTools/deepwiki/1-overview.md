<!-- source: DeepWiki mcp.deepwiki.com · repo Nenkai/GBFRDataTools · page 1 Overview · fetched 2026-11-16 -->

# Overview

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



## Purpose and Scope

GBFRDataTools is a comprehensive command-line toolkit for extracting, analyzing, converting, and modding game data for **Granblue Fantasy: Relink**. The toolkit provides bidirectional conversion between proprietary game formats and human-editable formats (SQLite, JSON, XML, YAML, DDS), enabling modders and researchers to inspect and modify game assets, tables, UI components, textures, AI behaviors, and save files.

The toolkit operates on the game's packed archive system (`data.i` index file and `data.0` through `data.N` chunk files) and supports approximately **98.3% file path coverage** through hash resolution. For information about the specific archive format internals, see [Archive System](#3). For hash resolution mechanisms, see [Hash Resolution System](#4). For individual file format conversions, see [File Format Conversions](#6) and subsequent subsystem pages.

**Sources:** [README.md:9-29](), [Program.cs:34-100]()

---

## System Architecture

The codebase follows a **layered architecture** with clear separation between the command-line interface, core domain libraries, and supporting utilities. The following diagram maps high-level system concepts to their concrete implementations in code:

```mermaid
graph TB
    subgraph CLI["Command-Line Interface Layer"]
        Program["Program.cs<br/>Main() entry point<br/>CLI verb handlers"]
        ExtractVerbs["ExtractVerbs<br/>ExtractAllVerbs<br/>AddExternalFilesVerbs"]
        ConvertVerbs["BConvertVerbs<br/>TblToSqliteVerbs<br/>SqliteToTblVerbs"]
    end
    
    subgraph CoreLibs["Core Domain Libraries"]
        DataArchive["GBFRDataTools.Archive<br/>DataArchive class<br/>ArchiveBruteforcer"]
        GameDatabase["GBFRDataTools.Database<br/>GameDatabase class<br/>SQLiteExporter/Importer"]
        FSMParser["GBFRDataTools.FSM<br/>FSMParser class<br/>FSMBuilder"]
        SaveFile["GBFRDataTools.SaveFile<br/>SaveDataBinary schema"]
        Files["GBFRDataTools.Files<br/>BulkReader/BulkWriter<br/>TextureBin<br/>XmlBin"]
    end
    
    subgraph Foundation["Foundation Layer"]
        FlatBuffers["GBFRDataTools.FlatBuffers<br/>IndexFile.fbs<br/>SaveDataBinary.fbs"]
        Hashing["GBFRDataTools.Hashing<br/>XXHash64<br/>XXHash32Custom"]
        Entities["GBFRDataTools.Entities<br/>Quest/Player/Enemy data models"]
    end
    
    subgraph ExternalData["External Data Files"]
        FileList["filelist.txt<br/>98.3% coverage<br/>XXHash64 mappings"]
        IdsDB["ids.txt<br/>XXHash32 mappings"]
        UnkHash["unknown_hash_to_folder.txt<br/>Heuristic folder guesses"]
    end
    
    Program --> ExtractVerbs
    Program --> ConvertVerbs
    
    ExtractVerbs --> DataArchive
    ConvertVerbs --> GameDatabase
    ConvertVerbs --> Files
    
    DataArchive --> FlatBuffers
    DataArchive --> Hashing
    DataArchive --> FileList
    DataArchive --> UnkHash
    
    GameDatabase --> Hashing
    GameDatabase --> IdsDB
    
    FSMParser --> Entities
    SaveFile --> FlatBuffers
    Files --> Hashing
    
    style Program fill:#f9f9f9
    style DataArchive fill:#f9f9f9
    style FlatBuffers fill:#f9f9f9
    style FileList fill:#ffffcc
```

**Sources:** [Program.cs:36-100](), [GBFRDataTools.csproj:62-69](), [Archive.cs:22-28](), [README.md:25-28]()

---

## Command-Line Interface Entry Points

The `Program` class serves as the primary entry point and orchestrates all operations through CommandLineParser verbs. Each verb maps to a specific handler function:

| CLI Verb | Verb Class | Handler Function | Purpose |
|----------|------------|------------------|---------|
| `extract` | `ExtractVerbs` | `Program.Extract()` | Extract single file from archive by path |
| `extract-all` | `ExtractAllVerbs` | `Program.ExtractAll()` | Extract all known files or unknown files |
| `list-files` | `ListFilesVerbs` | `Program.ListFiles()` | Generate debug file listings |
| `add-external-files` | `AddExternalFilesVerbs` | `Program.AddExternalFiles()` | Register loose `data/` folder files in index |
| `b-convert` | `BConvertVerbs` | `Program.BConvert()` | Convert UI binaries ↔ YAML, textures → DDS, BXM ↔ XML |
| `tbl-to-sqlite` | `TblToSqliteVerbs` | `Program.TblToSqlite()` | Convert .tbl data tables → SQLite database |
| `sqlite-to-tbl` | `SqliteToTblVerbs` | `Program.SqliteToTbl()` | Convert SQLite database → .tbl files |
| `hash-string` | `HashStringVerbs` | `Program.HashString()` | Hash string to XXHash32 |
| `bruteforce-string` | `BruteforceStringVerbs` | `Program.BruteforceStr()` | Attempt to reverse hash (advanced) |

**Sources:** [Program.cs:70-99](), [Program.cs:823-897]()

---

## Core Subsystems and Their Implementations

```mermaid
graph LR
    subgraph ArchiveSys["Archive System"]
        DataArchive_Init["DataArchive.Init()<br/>Loads data.i"]
        DataArchive_Extract["DataArchive.ExtractFile()<br/>Decompresses chunks"]
        DataArchive_AddExt["DataArchive.AddExternalFiles()<br/>Registers loose files"]
    end
    
    subgraph DatabaseSys["Database System"]
        GameDatabase_Load["GameDatabase.Load()<br/>Parses .tbl files"]
        SQLiteExporter["SQLiteExporter.ExportTables()<br/>Converts to SQLite"]
        SQLiteImporter["SQLiteImporter.Import()<br/>Converts from SQLite"]
    end
    
    subgraph FileSys["File Conversion System"]
        BulkReader["BulkReader.ReadRootObject()<br/>Parses UI binaries"]
        BulkWriter["BulkWriter.Write()<br/>Writes UI binaries"]
        TextureBin["TextureBin.FromFile()<br/>Parses .wtb textures"]
        XmlBin["XmlBin.Read/Write()<br/>.bxm ↔ .xml"]
    end
    
    subgraph HashSys["Hash Resolution System"]
        XXHash64_Hash["XXHash64.HashString()<br/>File path hashing"]
        XXHash32_Hash["XXHash32Custom.Hash()<br/>ID hashing"]
        FileListLoad["filelist.txt → ArchiveFilesHashTable"]
        IdsLoad["ids.txt → ID resolution"]
    end
    
    DataArchive_Init --> XXHash64_Hash
    DataArchive_Init --> FileListLoad
    DataArchive_Extract --> DataArchive_Init
    DataArchive_AddExt --> XXHash64_Hash
    
    GameDatabase_Load --> XXHash32_Hash
    GameDatabase_Load --> IdsLoad
    SQLiteExporter --> GameDatabase_Load
    
    BulkReader --> XXHash32_Hash
    BulkWriter --> XXHash32_Hash
    
    style DataArchive_Init fill:#f9f9f9
    style GameDatabase_Load fill:#f9f9f9
    style XXHash64_Hash fill:#f9f9f9
```

**Sources:** [Archive.cs:37-115](), [Archive.cs:252-287](), [Archive.cs:432-453](), [Program.cs:510-536]()

---

## File Format Ecosystem

GBFRDataTools handles **15+ distinct file formats** organized into five categories:

### Container Formats

| Format | File Extension | Read | Write | Handler Class | Purpose |
|--------|----------------|------|-------|---------------|---------|
| Archive Index | `data.i` | ✓ | ✓ | `IndexFile` (FlatBuffers) | Master index with hashes and chunk references |
| Archive Chunks | `data.0` - `data.N` | ✓ | ✗ | `DataArchive` | LZ4-compressed file chunks |
| Save File | `SaveDataX.dat` | ✓ | ✗ | `SaveDataBinary` (FlatBuffers) | Player save game data |

### Binary Data Tables

| Format | File Extension | Read | Write | Handler Class | Purpose |
|--------|----------------|------|-------|---------------|---------|
| Data Table | `.tbl` | ✓ | ✓ | `GameDatabase` | Game configuration tables |
| Schema Definition | `.headers` | ✓ | ✗ | `TableHeader` | Column type definitions for .tbl |

### UI & Graphics Formats

| Format | File Extension | Read | Write | Handler Class | Purpose |
|--------|----------------|------|-------|---------------|---------|
| UI Texture | `.texb` | ✓ | ✓ | `BulkReader` / `BulkWriter` | UI sprite atlases with metadata |
| UI Layout | `.viewb` | ✓ | ✓ | `BulkReader` / `BulkWriter` | Screen layout definitions |
| UI Prefab | `.prfb` | ✓ | ✓ | `BulkReader` / `BulkWriter` | Reusable UI component definitions |
| UI Material | `.matb` | ✓ | ✓ | `BulkReader` / `BulkWriter` | UI rendering materials |
| UI Animation | `.animb` | ✓ | ✓ | `BulkReader` / `BulkWriter` | UI animation definitions |
| UI Language | `.langb` | ✓ | ✓ | `BulkReader` / `BulkWriter` | Multi-language UI strings |
| UI Asset List | `.listb` | ✓ | ✓ | `BulkReader` / `BulkWriter` | Asset reference lists |
| Texture Bundle | `.wtb` / `.tex` / `.texture` | ✓ | ✗ | `TextureBin` | Compressed textures → DDS |

### Structured Data Formats

| Format | File Extension | Read | Write | Handler Class | Purpose |
|--------|----------------|------|-------|---------------|---------|
| Binary XML | `.bxm` | ✓ | ✓ | `XmlBin` | Compressed XML documents |
| FSM Definition | `.msg` | ✓ | ✓ | `FSMParser` / `FSMBuilder` | Finite state machine behaviors (MessagePack) |

**Sources:** [Program.cs:150-166](), [Program.cs:390-508](), [README.md:18-23]()

---

## Data Flow: Extraction and Modding Workflow

The following diagram illustrates the complete data flow from packed archives to modded game files:

```mermaid
graph TB
    subgraph GameInstall["Game Installation"]
        DataI["data.i<br/>IndexFile"]
        DataChunks["data.0, data.1, ...<br/>LZ4 compressed chunks"]
    end
    
    subgraph Extraction["Extraction Phase"]
        Init["DataArchive.Init()<br/>Parse IndexFile"]
        HashLookup["Hash file path<br/>XXHash64.HashString()"]
        FindChunk["Binary search in<br/>ArchiveFileHashes"]
        Decompress["Extract chunk<br/>LZ4Codec.Decode()"]
    end
    
    subgraph Conversion["Conversion Phase"]
        ExtractedTbl[".tbl files"]
        ExtractedUI[".xxxb files"]
        ExtractedTextures[".wtb files"]
        
        TblToSQLite["GameDatabase.Load()<br/>SQLiteExporter"]
        UIToYAML["BulkReader<br/>Convert to YAML"]
        TextureToDDS["TextureBin<br/>Convert to DDS"]
        
        SQLiteDB["db.sqlite<br/>Human-editable"]
        YAMLFiles["*.yaml<br/>Human-editable"]
        DDSFiles["*.dds<br/>Image editors"]
    end
    
    subgraph Modding["Modding Phase"]
        EditDB["Edit in SQLite browser"]
        EditYAML["Edit in text editor"]
        EditTextures["Edit in image editor"]
        
        SQLiteToTbl["SQLiteImporter<br/>Convert back"]
        YAMLToUI["BulkWriter<br/>Convert back"]
        
        ModdedTbl[".tbl files"]
        ModdedUI[".xxxb files"]
    end
    
    subgraph Integration["Integration Phase"]
        DataFolder["data/ folder<br/>Loose files"]
        AddExternal["AddExternalFiles()<br/>Register in data.i"]
        ModdedDataI["data.i (modified)<br/>External file hashes added"]
        GameLoad["Game loads modded data<br/>from data/ folder"]
    end
    
    DataI --> Init
    DataChunks --> Init
    Init --> HashLookup
    HashLookup --> FindChunk
    FindChunk --> Decompress
    
    Decompress --> ExtractedTbl
    Decompress --> ExtractedUI
    Decompress --> ExtractedTextures
    
    ExtractedTbl --> TblToSQLite --> SQLiteDB
    ExtractedUI --> UIToYAML --> YAMLFiles
    ExtractedTextures --> TextureToDDS --> DDSFiles
    
    SQLiteDB --> EditDB --> SQLiteToTbl --> ModdedTbl
    YAMLFiles --> EditYAML --> YAMLToUI --> ModdedUI
    
    ModdedTbl --> DataFolder
    ModdedUI --> DataFolder
    
    DataFolder --> AddExternal --> ModdedDataI
    ModdedDataI --> GameLoad
    
    style Init fill:#f9f9f9
    style AddExternal fill:#f9f9f9
    style GameLoad fill:#ffffcc
```

**Sources:** [Archive.cs:37-115](), [Archive.cs:252-287](), [Archive.cs:432-453](), [Program.cs:510-566]()

---

## Hash Resolution Infrastructure

The game stores file paths and identifiers as hashes for performance and obfuscation. GBFRDataTools maintains two primary hash databases that enable human-readable access:

```mermaid
graph LR
    subgraph Inputs["String Inputs"]
        FilePaths["File paths<br/>e.g., 'system/table/quest.tbl'"]
        ItemIDs["Item/Entity IDs<br/>e.g., 'IT_POTION_01'"]
    end
    
    subgraph HashGen["Hash Generation"]
        XXH64["XXHash64.HashString()<br/>seed=0"]
        XXH32["XXHash32Custom.Hash()<br/>custom algorithm"]
    end
    
    subgraph Databases["Hash Databases"]
        FileListTxt["filelist.txt<br/>~98.3% file coverage<br/>Hash64 → Path"]
        IdsTxt["ids.txt<br/>~3000+ entries<br/>Hash32 → ID string"]
        UnkHashTxt["unknown_hash_to_folder.txt<br/>Hash64 → Folder hint"]
    end
    
    subgraph Usage["Usage in Code"]
        DataArchiveInit["DataArchive.Init()<br/>Loads filelist.txt"]
        RegisterFile["DataArchive.RegisterFileIfValid()<br/>Populates ArchiveFilesHashTable"]
        GameDbLoad["GameDatabase.Load()<br/>Resolves ID hashes"]
        UnknownExtract["ExtractFile unknown hash<br/>Uses folder hints + magic"]
    end
    
    FilePaths --> XXH64 --> FileListTxt
    ItemIDs --> XXH32 --> IdsTxt
    
    FileListTxt --> DataArchiveInit
    DataArchiveInit --> RegisterFile
    IdsTxt --> GameDbLoad
    UnkHashTxt --> UnknownExtract
    
    style XXH64 fill:#f9f9f9
    style XXH32 fill:#f9f9f9
    style FileListTxt fill:#ffffcc
    style IdsTxt fill:#ffffcc
```

The `ArchiveBruteforcer` class implements **7+ strategies** for discovering unknown file paths:
1. **Numeric pattern increments** (e.g., `file_0001` → `file_0002`)
2. **Character increments** (e.g., `_a` → `_b`)
3. **Extension variants** (e.g., `.wtb` ↔ `.tex.texb`)
4. **Language variants** (e.g., `eng` → `jpn`, `deu`, `fra`, etc.)
5. **FSM file references** (parsing `.msg` files for path strings)
6. **Layout file references** (parsing `LocalIBLSceneObject` UUIDs)
7. **String extraction** (scanning binaries for embedded paths)

**Sources:** [Archive.cs:48-88](), [Archive.cs:122-154](), [ArchiveBruteforcer.cs:16-179]()

---

## Initialization and Bootstrap Sequence

```mermaid
sequenceDiagram
    participant Main as Program.Main()
    participant Config as Config.Read()
    participant Download as GetLatestFileList()
    participant Archive as DataArchive.Init()
    participant Parser as CommandLineParser
    
    Main->>Config: Load config.txt
    Main->>Download: Check for updated filelist.txt
    Note over Download: HTTP HEAD request<br/>ETag comparison
    Download-->>Main: Download if newer
    
    Main->>Parser: Parse command-line arguments
    Parser->>Main: Return verb (e.g., ExtractAllVerbs)
    
    Main->>Archive: Init(indexFile path)
    Archive->>Archive: Parse data.i (FlatBuffers)
    Archive->>Archive: Load filelist.txt
    Note over Archive: ~98.3% paths<br/>→ ArchiveFilesHashTable
    Archive->>Archive: Load unknown_hash_to_folder.txt
    Archive->>Archive: Load ids.txt (optional)
    Archive-->>Main: Initialization complete
    
    Main->>Main: Execute verb handler
    Note over Main: e.g., ExtractAll()<br/>Extract()<br/>BConvert()
```

**Sources:** [Program.cs:37-99](), [Program.cs:724-820](), [Archive.cs:37-115]()

---

## Project Dependencies and Architecture

The solution is organized into **8 C# projects** with clear dependency boundaries:

| Project | Purpose | Dependencies | Key Classes |
|---------|---------|--------------|-------------|
| **GBFRDataTools** | CLI tool | Archive, Database, Files, FSM, SaveFile, Hashing | `Program`, verb classes |
| **GBFRDataTools.Archive** | Archive management | FlatBuffers, Hashing | `DataArchive`, `ArchiveBruteforcer` |
| **GBFRDataTools.Database** | Table conversion | Hashing | `GameDatabase`, `SQLiteExporter`, `SQLiteImporter` |
| **GBFRDataTools.Files** | File format handlers | Hashing | `BulkReader`, `BulkWriter`, `TextureBin`, `XmlBin` |
| **GBFRDataTools.FSM** | FSM parsing | Entities | `FSMParser`, `FSMBuilder` |
| **GBFRDataTools.SaveFile** | Save file parsing | FlatBuffers, Hashing | Save format handlers |
| **GBFRDataTools.FlatBuffers** | Schema definitions | *(none)* | `IndexFile`, `SaveDataBinary` (generated) |
| **GBFRDataTools.Hashing** | Hash utilities | *(none)* | `XXHash64`, `XXHash32Custom` |
| **GBFRDataTools.Entities** | Game data models | *(none)* | Quest, Player, Enemy enums/structures |

**Dependencies flow upward**: CLI → Domain Libraries → Foundation Layer. There are no circular dependencies.

**Sources:** [GBFRDataTools.csproj:62-69](), [README.md:25-28]()

---

## Key Design Patterns and Mechanisms

### FlatBuffers Serialization
All binary schemas use **FlatBuffers** with the **GreedyMutable** strategy for efficient zero-copy deserialization. Schemas are compiled from `.fbs` files to C# classes at build time using FlatSharp.

**Sources:** [GBFRDataTools.csproj:16-20](), [Archive.cs:44]()

### Hash-Based File Lookup
File paths are hashed with **XXHash64** (seed=0, big-endian) and stored as sorted `ulong` arrays in `IndexFile.ArchiveFileHashes` for O(log n) binary search lookups.

**Sources:** [Archive.cs:122-154](), [Archive.cs:499-504]()

### Chunk Decompression
Archive chunks use **LZ4 compression**. Files within a chunk are located using `FileToChunkIndexer.OffsetIntoDecompressedChunk` and `FileSize` after decompression.

**Sources:** [Archive.cs:289-409]()

### External File Registration
The modding workflow uses `IndexFile.ExternalFileHashes` to register loose files in the `data/` folder. These take precedence over packed archive files during game loading.

**Sources:** [Archive.cs:432-453](), [Archive.cs:455-477]()

### Automatic File List Updates
On startup, the tool checks for updated `filelist.txt` from a remote URL using HTTP **ETag** headers to avoid unnecessary downloads (10-minute cooldown).

**Sources:** [Program.cs:724-820]()

---

## Configuration Files

| File | Format | Purpose | Location |
|------|--------|---------|----------|
| `filelist.txt` | Plain text | Maps XXHash64 → file paths (98.3% coverage) | Application directory |
| `ids.txt` | Pipe-delimited | Maps XXHash32 → ID strings (~3000 entries) | Application directory or output folder |
| `unknown_hash_to_folder.txt` | Pipe-delimited | Maps XXHash64 → folder hints + extensions | Application directory |
| `config.txt` | Key-value pairs | Tool configuration (update URLs, settings) | Application directory |

**Sources:** [Archive.cs:48-88](), [Program.cs:727-754](), [Program.cs:558-564]()

---

