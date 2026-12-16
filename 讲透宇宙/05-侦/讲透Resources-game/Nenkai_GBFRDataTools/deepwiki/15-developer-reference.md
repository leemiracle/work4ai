<!-- source: DeepWiki mcp.deepwiki.com · repo Nenkai/GBFRDataTools · page 15 Developer Reference · fetched 2026-11-16 -->

# Developer Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GBFRDataTools.Archive/Archive.cs](GBFRDataTools.Archive/Archive.cs)
- [GBFRDataTools.Archive/ArchiveBruteforcer.cs](GBFRDataTools.Archive/ArchiveBruteforcer.cs)
- [GBFRDataTools.Database/DBUtils.cs](GBFRDataTools.Database/DBUtils.cs)
- [GBFRDataTools.Database/Entities/TableColumn.cs](GBFRDataTools.Database/Entities/TableColumn.cs)
- [GBFRDataTools.Database/Entities/TableRow.cs](GBFRDataTools.Database/Entities/TableRow.cs)
- [GBFRDataTools.Database/GameDatabase.cs](GBFRDataTools.Database/GameDatabase.cs)
- [GBFRDataTools.Database/SQLiteExporter.cs](GBFRDataTools.Database/SQLiteExporter.cs)
- [GBFRDataTools.Database/SQLiteImporter.cs](GBFRDataTools.Database/SQLiteImporter.cs)
- [GBFRDataTools.Database/TableMappingReader.cs](GBFRDataTools.Database/TableMappingReader.cs)
- [GBFRDataTools.Database/Utils.cs](GBFRDataTools.Database/Utils.cs)
- [GBFRDataTools/GBFRDataTools.csproj](GBFRDataTools/GBFRDataTools.csproj)
- [GBFRDataTools/Program.cs](GBFRDataTools/Program.cs)
- [GBFRDataTools/filelist.txt](GBFRDataTools/filelist.txt)
- [README.md](README.md)

</details>



This section provides technical documentation for developers who wish to contribute to or extend GBFRDataTools. It covers the solution architecture, key design patterns, extension points, and coding conventions used throughout the codebase.

**Scope**: This page provides an overview of the codebase structure and development environment. For specific implementation guides, see:
- [Project Architecture](#15.1) for detailed project organization and dependency graphs
- [Adding New File Formats](#15.2) for implementing new file format converters
- [Extending the Database System](#15.3) for adding new table schemas and versioning

---

## Solution Structure

GBFRDataTools is organized as a multi-project .NET 9.0 solution. The architecture follows a layered approach with clear separation of concerns between infrastructure, domain logic, and presentation.

### Project Dependency Graph

```mermaid
graph TD
    CLI["GBFRDataTools<br/>(CLI Entry Point)<br/>Program.cs"]
    
    Archive["GBFRDataTools.Archive<br/>DataArchive<br/>ArchiveBruteforcer"]
    Database["GBFRDataTools.Database<br/>GameDatabase<br/>SQLiteExporter/Importer"]
    Files["GBFRDataTools.Files<br/>BulkReader/Writer<br/>TextureBin, XmlBin"]
    SaveFile["GBFRDataTools.SaveFile<br/>SaveData parsing"]
    FSM["GBFRDataTools.FSM<br/>FSMParser<br/>FSMBuilder"]
    Entities["GBFRDataTools.Entities<br/>Game data models"]
    
    FlatBuffers["GBFRDataTools.FlatBuffers<br/>Schema definitions<br/>IndexFile, SaveDataBinary"]
    Hashing["GBFRDataTools.Hashing<br/>XXHash32Custom<br/>XXHash64"]
    
    CLI --> Archive
    CLI --> Database
    CLI --> Files
    CLI --> SaveFile
    CLI --> FSM
    
    Archive --> FlatBuffers
    Archive --> Hashing
    
    Database --> Hashing
    
    SaveFile --> FlatBuffers
    SaveFile --> Hashing
    
    Files --> Hashing
    
    FSM --> Entities
    
    style CLI fill:#f9f9f9,stroke:#333,stroke-width:2px
    style FlatBuffers fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Hashing fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources**: [GBFRDataTools/GBFRDataTools.csproj:62-69](), [README.md:1-58]()

### Project Responsibilities

| Project | Purpose | Key Classes |
|---------|---------|-------------|
| `GBFRDataTools` | CLI entry point and command orchestration | `Program`, verb classes |
| `GBFRDataTools.Archive` | Archive extraction and modding | `DataArchive`, `ArchiveBruteforcer` |
| `GBFRDataTools.Database` | Table conversion and schema management | `GameDatabase`, `SQLiteExporter`, `SQLiteImporter`, `TableMappingReader` |
| `GBFRDataTools.Files` | File format converters | `BulkReader`, `BulkWriter`, `TextureBin`, `XmlBin` |
| `GBFRDataTools.FSM` | FSM parsing and serialization | `FSMParser`, `FSMBuilder` |
| `GBFRDataTools.Entities` | Game data models | Entity enums and data structures |
| `GBFRDataTools.FlatBuffers` | Binary schema definitions | FlatSharp-generated classes |
| `GBFRDataTools.Hashing` | Hash computation | `XXHash32Custom`, `XXHash64` |
| `GBFRDataTools.SaveFile` | Save file parsing | Save data structures |

**Sources**: [GBFRDataTools/GBFRDataTools.csproj:62-69](), [README.md:11-29]()

---

## Core Architecture Patterns

### Command-Line Interface Pattern

The CLI uses CommandLineParser to map verbs to handler functions. Each verb represents a distinct operation (extract, convert, etc.).

```mermaid
graph LR
    Args["Command Line Args"]
    Parser["CommandLineParser"]
    
    ExtractVerbs["ExtractVerbs"]
    BConvertVerbs["BConvertVerbs"]
    TblToSqliteVerbs["TblToSqliteVerbs"]
    OtherVerbs["Other Verb Classes"]
    
    ExtractHandler["Extract(ExtractVerbs)"]
    BConvertHandler["BConvert(BConvertVerbs)"]
    TblToSqliteHandler["TblToSqlite(TblToSqliteVerbs)"]
    
    Args --> Parser
    Parser --> ExtractVerbs
    Parser --> BConvertVerbs
    Parser --> TblToSqliteVerbs
    Parser --> OtherVerbs
    
    ExtractVerbs --> ExtractHandler
    BConvertVerbs --> BConvertHandler
    TblToSqliteVerbs --> TblToSqliteHandler
    
    ExtractHandler --> DataArchive["DataArchive.ExtractFile()"]
    BConvertHandler --> BulkReader["BulkReader<br/>TextureBin<br/>XmlBin"]
    TblToSqliteHandler --> GameDatabase["GameDatabase.Load()"]
```

**Sources**: [GBFRDataTools/Program.cs:70-99]()

### Hash Resolution Infrastructure

All file paths and IDs in the game are stored as hashes. The tool maintains hash databases that map hashes back to human-readable strings.

```mermaid
graph TB
    FilePath["File Path<br/>'system/table/quest.tbl'"]
    ItemID["Item ID<br/>'IT_POTION_01'"]
    
    XXHash64["XXHash64.HashString()"]
    XXHash32["XXHash32Custom.Hash()"]
    
    FileHash["Hash: 0x7A4B2C8D12345678"]
    IDHash["Hash: 0x12345678"]
    
    FileList["filelist.txt<br/>98.3% coverage"]
    IdsDB["ids.txt<br/>~3000+ entries"]
    
    Lookup["Hash → String Lookup"]
    
    FilePath --> XXHash64
    ItemID --> XXHash32
    
    XXHash64 --> FileHash
    XXHash32 --> IDHash
    
    FileHash --> FileList
    IDHash --> IdsDB
    
    FileList --> Lookup
    IdsDB --> Lookup
    
    Lookup --> Resolved["Resolved String"]
```

**Sources**: [GBFRDataTools.Archive/Archive.cs:122-154](), [GBFRDataTools/filelist.txt:1-10]()

### Archive System Flow

The archive system is the foundation of file extraction and modding workflows.

```mermaid
graph TB
    Init["DataArchive.Init()"]
    
    LoadIndex["Load data.i<br/>IndexFile.Serializer.Parse()"]
    LoadFilelist["Load filelist.txt<br/>RegisterFileIfValid()"]
    BuildHashTable["Build ArchiveFilesHashTable<br/>ExternalFilesHashTable"]
    
    Extract["ExtractFile(string)"]
    HashPath["HashPath()<br/>XXHash64"]
    FindChunk["Binary Search<br/>ArchiveFileHashes"]
    ReadChunk["Read from data.X<br/>Decompress LZ4"]
    WriteFile["Write to disk"]
    
    AddExternal["AddExternalFiles()"]
    ScanFolder["Scan data/ folder"]
    UpdateIndex["Modify IndexFile<br/>ExternalFileHashes"]
    SaveIndex["SaveIndex()"]
    
    Init --> LoadIndex
    LoadIndex --> LoadFilelist
    LoadFilelist --> BuildHashTable
    
    BuildHashTable --> Extract
    Extract --> HashPath
    HashPath --> FindChunk
    FindChunk --> ReadChunk
    ReadChunk --> WriteFile
    
    BuildHashTable --> AddExternal
    AddExternal --> ScanFolder
    ScanFolder --> UpdateIndex
    UpdateIndex --> SaveIndex
```

**Sources**: [GBFRDataTools.Archive/Archive.cs:37-115](), [GBFRDataTools.Archive/Archive.cs:252-287](), [GBFRDataTools.Archive/Archive.cs:431-466]()

### Database System Flow

The database system handles bidirectional conversion between `.tbl` binary tables and SQLite databases.

```mermaid
graph TB
    subgraph "TBL to SQLite"
        LoadTbl["GameDatabase.Load()"]
        ReadHeaders["TableMappingReader<br/>ReadColumnMappings()"]
        ParseTbl["DataTable.Read()<br/>Parse binary rows"]
        Export["SQLiteExporter<br/>ExportTables()"]
        CreateSQLite["CREATE TABLE<br/>INSERT INTO"]
    end
    
    subgraph "SQLite to TBL"
        ImportSQL["SQLiteImporter.Import()"]
        ReadSQLite["SELECT * FROM table"]
        MapColumns["TableMappingReader<br/>ReadColumnMappings()"]
        BuildTable["GameDatabase.Tables"]
        SaveTbl["GameDatabase.SaveTo()<br/>Write binary .tbl"]
    end
    
    LoadTbl --> ReadHeaders
    ReadHeaders --> ParseTbl
    ParseTbl --> Export
    Export --> CreateSQLite
    
    ImportSQL --> ReadSQLite
    ReadSQLite --> MapColumns
    MapColumns --> BuildTable
    BuildTable --> SaveTbl
```

**Sources**: [GBFRDataTools/Program.cs:510-536](), [GBFRDataTools/Program.cs:538-566](), [GBFRDataTools.Database/GameDatabase.cs:26-54](), [GBFRDataTools.Database/SQLiteExporter.cs:46-57](), [GBFRDataTools.Database/SQLiteImporter.cs:48-61]()

---

## Key Extension Points

### 1. Adding New CLI Verbs

To add a new command-line operation:

1. Create a verb class with `[Verb]` attribute (see existing verbs in `Program.cs`)
2. Add properties with `[Option]` attributes for command-line arguments
3. Implement a handler method (e.g., `public static void MyVerb(MyVerbs verbs)`)
4. Register in `Parser.Default.ParseArguments<>()` (line 70-84) and `.WithParsed<>()` (line 86-99)

**Sources**: [GBFRDataTools/Program.cs:70-99]()

### 2. Adding File Format Support

File format converters typically inherit from or use base classes in `GBFRDataTools.Files`:

- **UI Binary Formats**: Use `BulkReader` for reading, `BulkWriter` for writing
- **Texture Formats**: Extend `TextureBin` pattern
- **Structured Data**: Follow `XmlBin` pattern for binary ↔ XML conversion

**Sources**: [GBFRDataTools/Program.cs:390-508]()

### 3. Extending Database Schema

Table schemas are defined in `.headers` files located in the `Headers/` directory:

```
add_column|ColumnName|type|offset?
padding|0xNN
set_min_version|1.2.0
set_max_version|1.3.0
include|common_structure
```

**Sources**: [GBFRDataTools.Database/TableMappingReader.cs:49-172]()

### 4. Bruteforcing Strategies

The `ArchiveBruteforcer` class contains strategies for discovering unknown file paths:

- Numeric pattern iteration (e.g., `file_0001`, `file_0002`, ...)
- Extension variants (`.wtb` ↔ `.tex.texb`)
- Language variants (`eng` → `jpn`, `fra`, ...)
- FSM analysis (extracting file references from FSM JSON)

**Sources**: [GBFRDataTools.Archive/ArchiveBruteforcer.cs:31-179]()

---

## Development Environment Setup

### Prerequisites

- .NET 9.0 SDK
- Visual Studio 2022 or Rider (recommended) or VS Code with C# extension
- Git for version control

### Building the Project

```bash
git clone https://github.com/Nenkai/GBFRDataTools.git
cd GBFRDataTools
dotnet build
```

The output will be in `GBFRDataTools/bin/Debug/net9.0/` or `bin/Release/net9.0/`.

**Sources**: [GBFRDataTools/GBFRDataTools.csproj:1-11]()

### Key Dependencies

| Package | Purpose |
|---------|---------|
| `CommandLineParser` | CLI verb parsing |
| `FlatSharp.Compiler` | FlatBuffers schema compilation |
| `K4os.Compression.LZ4` | Archive decompression |
| `Microsoft.Data.Sqlite` | SQLite database operations |
| `YamlDotNet` | YAML serialization for UI files |
| `SixLabors.ImageSharp.Textures` | Texture format handling |
| `Syroot.BinaryData` | Binary I/O utilities |

**Sources**: [GBFRDataTools/GBFRDataTools.csproj:14-29]()

---

## File Organization

```
GBFRDataTools/
├── GBFRDataTools/                  # CLI project
│   ├── Program.cs                  # Entry point and verb handlers
│   ├── filelist.txt                # Known file paths (98.3% coverage)
│   ├── unknown_hash_to_folder.txt  # Hash → folder heuristics
│   └── Headers/                    # Table schema definitions
│       └── *.headers               # Column mappings for .tbl files
│
├── GBFRDataTools.Archive/          # Archive management
│   ├── Archive.cs                  # DataArchive class
│   └── ArchiveBruteforcer.cs       # Path discovery strategies
│
├── GBFRDataTools.Database/         # Table system
│   ├── GameDatabase.cs             # Database container
│   ├── SQLiteExporter.cs           # TBL → SQLite
│   ├── SQLiteImporter.cs           # SQLite → TBL
│   ├── TableMappingReader.cs       # .headers file parser
│   └── Entities/                   # Data structures
│       ├── DataTable.cs
│       ├── TableColumn.cs
│       └── TableRow.cs
│
├── GBFRDataTools.Files/            # File format converters
│   ├── UI/                         # UI binary formats
│   │   ├── BulkReader.cs
│   │   └── BulkWriter.cs
│   ├── Textures/                   # Texture formats
│   │   └── TextureBin.cs
│   └── BinaryXML/                  # BXM format
│       └── XmlBin.cs
│
├── GBFRDataTools.FSM/              # FSM system
│   └── FSMParser.cs                # MSG file parser
│
├── GBFRDataTools.FlatBuffers/      # Schema definitions
│   └── *.fbs                       # FlatBuffers schemas
│
└── GBFRDataTools.Hashing/          # Hash utilities
    ├── XXHash32Custom.cs
    └── XXHash64.cs (from System.IO.Hashing)
```

**Sources**: [GBFRDataTools/GBFRDataTools.csproj:36-60]()

---

## Common Development Tasks

### Debugging Archive Extraction

The `DataArchive` class provides a `DebugList()` method that outputs detailed information about chunks and files:

```csharp
archive.DebugList();
// Outputs to debug/archive_files.txt and debug/chunks.txt
```

**Sources**: [GBFRDataTools.Archive/Archive.cs:167-243]()

### Testing Hash Resolution

Use `RegisterFileIfValid()` to test if a file path exists in the archive:

```csharp
bool found = archive.RegisterFileIfValid("system/table/quest.tbl");
```

**Sources**: [GBFRDataTools.Archive/Archive.cs:122-154]()

### Validating Table Schemas

When adding or modifying `.headers` files, use the version-aware reader:

```csharp
var columns = TableMappingReader.ReadColumnMappings(
    "quest", 
    new Version(1, 3, 2), 
    out int rowSize
);
```

**Sources**: [GBFRDataTools.Database/TableMappingReader.cs:16-23]()

---

## Code Conventions

### Naming Conventions

- **Projects**: PascalCase with namespace prefix (e.g., `GBFRDataTools.Archive`)
- **Classes**: PascalCase (e.g., `DataArchive`, `SQLiteExporter`)
- **Methods**: PascalCase (e.g., `ExtractFile`, `ReadColumnMappings`)
- **Private fields**: camelCase with underscore prefix (e.g., `_archive`, `_database`)
- **Constants**: PascalCase or UPPER_CASE depending on context

**Sources**: [GBFRDataTools.Archive/Archive.cs:22-31](), [GBFRDataTools.Database/SQLiteExporter.cs:22-24]()

### Error Handling

- Use `ArgumentNullException.ThrowIfNull()` for null checks
- Use `ArgumentException` for invalid arguments
- Use `FileNotFoundException` for missing files
- Use `InvalidDataException` for malformed data

**Sources**: [GBFRDataTools.Archive/Archive.cs:274-279](), [GBFRDataTools.Database/SQLiteImporter.cs:33-34]()

### Resource Management

- Use `IDisposable` pattern for classes managing unmanaged resources
- Use `using` statements for disposable objects (e.g., file streams, database connections)
- Use `ArrayPool<byte>.Shared` for temporary large buffers

**Sources**: [GBFRDataTools.Archive/Archive.cs:22-23](), [GBFRDataTools.Archive/Archive.cs:315-408]()

---

## Testing and Validation

### Manual Testing

Most testing is performed manually through the CLI:

```bash
# Test extraction
GBFRDataTools.exe extract data.i system/table/quest.tbl

# Test conversion
GBFRDataTools.exe bconvert file.texb

# Test database export
GBFRDataTools.exe tbl-to-sqlite tables/ 1.3.2
```

### Debug Mode Features

When compiling in Debug mode:
- Automatic filelist writing to track discovered files
- ArchiveBruteforcer execution (if uncommented)
- Additional logging and validation

**Sources**: [GBFRDataTools.Archive/Archive.cs:90-114]()

---

## Contributing Guidelines

1. **Fork and Branch**: Create a feature branch from `master`
2. **Code Style**: Follow existing conventions (see Code Conventions section)
3. **Testing**: Manually test all affected functionality
4. **Documentation**: Update wiki pages for user-facing changes
5. **Pull Request**: Submit PR with clear description of changes

For detailed implementation guides:
- [Adding New File Formats](#15.2)
- [Extending the Database System](#15.3)

**Sources**: [README.md:42-47]()

---

