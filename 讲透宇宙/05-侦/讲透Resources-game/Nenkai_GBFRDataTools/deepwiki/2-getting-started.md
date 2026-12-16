<!-- source: DeepWiki mcp.deepwiki.com · repo Nenkai/GBFRDataTools · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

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



This page provides a quick start guide for using GBFRDataTools, covering installation, configuration, and basic command-line usage. For detailed documentation of all CLI commands and their options, see [Command-Line Interface](#2.1). For step-by-step guides on common modding tasks, see [Common Workflows](#2.2).

## Purpose and Scope

GBFRDataTools is a command-line application that enables extraction, conversion, and modding of Granblue Fantasy: Relink game data. This guide covers:

- **Installation requirements** and initial setup
- **Essential configuration files** (`filelist.txt`, `config.txt`, `unknown_hash_to_folder.txt`)
- **Basic CLI usage patterns** for extraction and conversion
- **Quick examples** of common operations

For in-depth information about the underlying systems, see [Archive System](#3) for file extraction, [Database System](#5) for table conversion, and [File Format Conversions](#6) for binary file handling.

---

## Installation and Prerequisites

### Requirements

| Component | Version | Notes |
|-----------|---------|-------|
| .NET Runtime | 9.0 | Required to run the executable |
| Operating System | Windows 10/11 | Primary target platform |
| Game Installation | Granblue Fantasy: Relink | Must have `data.i` and `data.X` files accessible |

Sources: [GBFRDataTools/GBFRDataTools.csproj:5]()

### Download and Setup

1. Download the latest release from the GitHub releases page
2. Extract `GBFRDataTools.exe` and accompanying files to a directory
3. Ensure the following files are present in the same directory as the executable:
   - `filelist.txt` - Contains 98.3% of known file paths (auto-updated)
   - `config.txt` - Configuration for auto-updates and file list URLs
   - `unknown_hash_to_folder.txt` - Heuristics for unknown file paths
   - `tbl_sqlite_converter.bat` - Batch script for table conversion
   - `tbl_sqlite_converter_db.bat` - Batch script for database conversion

Sources: [GBFRDataTools/GBFRDataTools.csproj:37-53](), [README.md:30]()

---

## Configuration Files

### File Discovery System

The tool relies on three configuration files to resolve hashed filenames to human-readable paths:

**Configuration File Architecture**

```mermaid
graph LR
    subgraph "Configuration Files"
        FileList["filelist.txt<br/>~98.3% coverage"]
        Config["config.txt<br/>Auto-update settings"]
        UnkHash["unknown_hash_to_folder.txt<br/>Folder heuristics"]
    end
    
    subgraph "Initialization"
        Init["DataArchive.Init()<br/>Archive.cs:37"]
        LoadFiles["Load filelist.txt<br/>Archive.cs:48-65"]
        LoadUnk["Load unknown hashes<br/>Archive.cs:67-88"]
        Register["RegisterFileIfValid()<br/>Archive.cs:122"]
    end
    
    subgraph "Runtime Usage"
        HashTable["ArchiveFilesHashTable<br/>Dictionary<string, int>"]
        HashLookup["HashToArchiveFile<br/>Dictionary<ulong, string>"]
    end
    
    FileList --> LoadFiles
    UnkHash --> LoadUnk
    LoadFiles --> Register
    LoadUnk --> Init
    Register --> HashTable
    Register --> HashLookup
    
    Config -.auto-update.-> FileList
```

Sources: [GBFRDataTools.Archive/Archive.cs:37-88](), [GBFRDataTools/Program.cs:724-820]()

#### filelist.txt

Contains one file path per line. Paths are case-insensitive and use forward slashes. The tool automatically downloads updated versions from a remote server if enabled in `config.txt`.

```
ba/ba0001/ba0001.col
ba/ba0001/ba0001.lst
system/table/quest.tbl
ui/layouts/common/title.view.viewb
```

The file list achieves 98.3% coverage of all game files through multiple discovery methods documented in [File Discovery System](#3.4).

Sources: [GBFRDataTools/filelist.txt:1-100](), [GBFRDataTools.Archive/Archive.cs:48-65](), [README.md:36]()

#### config.txt

Controls automatic file list updates:

```
FetchNewFileList=true
FileListURL=https://raw.githubusercontent.com/Nenkai/GBFRDataTools/master/GBFRDataTools/filelist.txt
```

The tool checks for updates every 10 minutes using HTTP ETag caching to avoid unnecessary downloads.

Sources: [GBFRDataTools/Program.cs:724-820]()

#### unknown_hash_to_folder.txt

Provides fallback folder hints for unknown hashes using the format `HASH|FOLDER|EXTENSION`:

```
// Format: hash|folder|extension
DEADBEEF12345678|effect|bxm
CAFEBABE87654321|sound/lipsync/eng|lip
```

When extracting files with unknown paths, the tool uses these heuristics to organize output into appropriate folders.

Sources: [GBFRDataTools.Archive/Archive.cs:67-88](), [GBFRDataTools.Archive/Archive.cs:336-389]()

---

## Command-Line Interface Overview

### CLI Architecture

```mermaid
graph TB
    subgraph "Entry Point"
        Main["Program.Main()<br/>Program.cs:37"]
        Parser["CommandLineParser<br/>Program.cs:70-84"]
    end
    
    subgraph "Verb Handlers"
        Extract["ExtractVerbs<br/>Program.cs:824"]
        ExtractAll["ExtractAllVerbs<br/>Program.cs:837"]
        ListFiles["ListFilesVerbs<br/>Program.cs:856"]
        AddExt["AddExternalFilesVerbs<br/>Program.cs:863"]
        BConvert["BConvertVerbs<br/>Program.cs:892"]
        TblSqlite["TblToSqliteVerbs<br/>Program.cs:910"]
        SqliteTbl["SqliteToTblVerbs<br/>Program.cs:919"]
    end
    
    subgraph "Core Operations"
        ExtractOp["Extract()<br/>Program.cs:168"]
        ExtractAllOp["ExtractAll()<br/>Program.cs:199"]
        ConvertOp["BConvert()<br/>Program.cs:390"]
        TblOp["TblToSqlite()<br/>Program.cs:510"]
    end
    
    subgraph "Archive System"
        DataArchive["DataArchive<br/>Archive.cs:22"]
        ExtractFile["ExtractFile()<br/>Archive.cs:252"]
    end
    
    Main --> Parser
    Parser --> Extract
    Parser --> ExtractAll
    Parser --> BConvert
    Parser --> TblSqlite
    
    Extract --> ExtractOp
    ExtractAll --> ExtractAllOp
    BConvert --> ConvertOp
    TblSqlite --> TblOp
    
    ExtractOp --> DataArchive
    ExtractAllOp --> DataArchive
    DataArchive --> ExtractFile
```

Sources: [GBFRDataTools/Program.cs:34-100](), [GBFRDataTools/Program.cs:168-267]()

### Basic Command Syntax

The tool uses verb-based commands following this pattern:

```
GBFRDataTools.exe <verb> <options>
```

If a single file is dragged onto the executable, the tool automatically detects the file type and converts it (for `.texb`, `.viewb`, `.prfb`, `.wtb`, `.bxm`, `.xml`, `.yaml` files).

Sources: [GBFRDataTools/Program.cs:46-66]()

### Available Verbs

| Verb | Purpose | Common Options |
|------|---------|---------------|
| `extract` | Extract single file | `-i`, `-o`, `-f` |
| `extract-all` | Extract all known files | `-i`, `-o`, `-u`, `--filter` |
| `list-files` | List archive contents | `-i` |
| `add-external-files` | Register external mods | `-i`, `-o` |
| `b-convert` | Convert binary files | `-i`, `-o` |
| `tbl-to-sqlite` | Convert tables to SQLite | `-i`, `-o`, `--version` |
| `sqlite-to-tbl` | Convert SQLite to tables | `-i`, `-o`, `--version` |
| `tex-to-dds` | Convert textures to DDS | `-i`, `-o` |
| `bxm-to-xml` | Convert binary XML | `-i`, `-o` |
| `xml-to-bxm` | Convert XML to binary | `-i`, `-o` |

For detailed options and usage of each verb, see [Command-Line Interface](#2.1).

Sources: [GBFRDataTools/Program.cs:823-899]()

---

## Quick Start Examples

### Example 1: Extract a Single File

Extract the main quest table from `data.i`:

```bash
GBFRDataTools.exe extract -i "C:\Games\Relink\data.i" -f "system/table/quest.tbl"
```

The file will be extracted to `C:\Games\Relink\data\system\table\quest.tbl` by default. Specify `-o` to change the output directory.

**Workflow:**
1. `DataArchive.Init()` loads the archive index and file list
2. `HashPath()` computes XXHash64 of "system/table/quest.tbl"
3. Binary search locates file in `Index.ArchiveFileHashes`
4. `ExtractInternal()` decompresses the chunk containing the file
5. File data is written to disk at the specified offset

Sources: [GBFRDataTools/Program.cs:168-197](), [GBFRDataTools.Archive/Archive.cs:252-287]()

### Example 2: Extract All Known Files

Extract all files with paths known in `filelist.txt`:

```bash
GBFRDataTools.exe extract-all -i "C:\Games\Relink\data.i"
```

This extracts approximately 98.3% of game files. Use `--filter` to limit extraction:

```bash
GBFRDataTools.exe extract-all -i "C:\Games\Relink\data.i" --filter "system/table"
```

Add `-u` flag to also extract unknown files to the `.unmapped` folder with inferred extensions based on magic numbers.

Sources: [GBFRDataTools/Program.cs:199-267](), [GBFRDataTools.Archive/Archive.cs:336-389]()

### Example 3: Convert Table to SQLite

Convert game tables to an editable SQLite database:

```bash
GBFRDataTools.exe tbl-to-sqlite -i "C:\Games\Relink\data\system\table" -o "db.sqlite" --version "1.3.2"
```

The `--version` parameter specifies the game version for schema compatibility. See [Database System](#5) for supported versions and table structure details.

Alternatively, drag a folder containing `.tbl` files onto `tbl_sqlite_converter.bat` for batch conversion.

Sources: [GBFRDataTools/Program.cs:510-536](), [README.md:20-21]()

### Example 4: Convert SQLite Back to Tables

After editing the database, convert back to game format:

```bash
GBFRDataTools.exe sqlite-to-tbl -i "db.sqlite" -o "C:\Games\Relink\data\system\table" --version "1.3.2"
```

This generates `.tbl` files and an `ids.txt` file containing hash-to-string mappings for IDs used in the tables.

Sources: [GBFRDataTools/Program.cs:538-566]()

### Example 5: Convert UI Files

Convert a UI texture binary to YAML for editing:

```bash
GBFRDataTools.exe b-convert -i "cmn_title.tex.texb"
```

Output: `cmn_title.tex.yaml`. If the corresponding `.wtb` file exists, sprite images are also extracted as PNG files.

Convert back after editing:

```bash
GBFRDataTools.exe b-convert -i "cmn_title.tex.yaml" -o "cmn_title.tex.texb"
```

Alternatively, drag `.texb`, `.viewb`, `.prfb`, `.matb`, `.listb`, `.langb`, `.animb`, or `.imageb` files directly onto `GBFRDataTools.exe` for automatic conversion.

Sources: [GBFRDataTools/Program.cs:390-508](), [README.md:18]()

### Example 6: Register External Files for Modding

After placing modified files in the `data/` folder next to `data.i`, register them as external files:

```bash
GBFRDataTools.exe add-external-files -i "C:\Games\Relink\data.i"
```

This scans the `data/` folder and updates `data.i` to prioritize loose files over packed archive contents. The game will load your modified files instead of the originals.

**Important:** Always backup the original `data.i` before overwriting. Use `-o` to specify a different output file.

Sources: [GBFRDataTools/Program.cs:285-329](), [GBFRDataTools.Archive/Archive.cs:432-453]()

---

## Initialization Flow

**Archive Initialization Process**

```mermaid
sequenceDiagram
    participant User
    participant Main["Program.Main()"]
    participant Update["GetLatestFileList()"]
    participant Archive["DataArchive"]
    participant Init["DataArchive.Init()"]
    
    User->>Main: Execute GBFRDataTools.exe
    Main->>Update: Check for updated filelist
    Update-->>Update: Check config.txt
    Update-->>Update: HTTP HEAD request with ETag
    alt ETag changed
        Update->>Update: Download new filelist.txt
        Update->>Update: Update config with new ETag
    end
    
    Main->>Archive: new DataArchive()
    Main->>Init: Init("data.i")
    Init->>Init: Parse IndexFile FlatBuffer
    Init->>Init: Load filelist.txt
    loop For each line
        Init->>Init: RegisterFileIfValid()
    end
    Init->>Init: Load unknown_hash_to_folder.txt
    Init-->>Main: Return initialized archive
    Main->>Main: Parse CLI arguments
    Main->>Archive: Execute verb handler
```

Sources: [GBFRDataTools/Program.cs:68-99](), [GBFRDataTools/Program.cs:724-820](), [GBFRDataTools.Archive/Archive.cs:34-115]()

**Key Initialization Steps:**

1. **Auto-Update Check** (`Program.cs:724-820`): Fetches latest `filelist.txt` if enabled and cache expired
2. **Index Loading** (`Archive.cs:43-44`): Parses `data.i` using FlatBuffers schema
3. **File List Registration** (`Archive.cs:55-65`): Registers all known paths from `filelist.txt`
4. **Unknown Hash Hints** (`Archive.cs:67-88`): Loads folder mapping for unmapped files
5. **CLI Parsing** (`Program.cs:70-84`): Uses CommandLineParser to route to verb handlers

Sources: [GBFRDataTools/Program.cs:37-99](), [GBFRDataTools.Archive/Archive.cs:34-115]()

---

## Drag-and-Drop Conversion

For convenience, the tool supports drag-and-drop file conversion without command-line arguments:

| File Extension | Action |
|----------------|--------|
| `.texb`, `.viewb`, `.prfb`, `.matb`, `.listb`, `.langb`, `.animb`, `.imageb` | Convert to YAML |
| `.yaml` | Convert to binary (extension auto-detected) |
| `.wtb`, `.texture` | Convert to DDS |
| `.bxm` | Convert to XML |
| `.xml` | Convert to BXM |

Dragging a folder converts all `.texb` files within recursively.

Sources: [GBFRDataTools/Program.cs:46-66]()

---

## Common Issues and Solutions

### Issue: "filelist.txt is missing"

**Solution:** The file should be included with the release. If missing, it will be automatically downloaded on first run if `FetchNewFileList=true` in `config.txt`.

Sources: [GBFRDataTools.Archive/Archive.cs:48-52](), [GBFRDataTools/Program.cs:768]()

### Issue: "Archive file data.X does not exist"

**Solution:** Ensure all `data.0`, `data.1`, ... `data.N` files are present in the same directory as `data.i`. The game splits data across multiple archive files.

Sources: [GBFRDataTools.Archive/Archive.cs:305-310]()

### Issue: "File was not found in archive"

**Solution:** The file path may not exist or its hash is not in `filelist.txt`. Check spelling and use forward slashes. For completely unknown files, use `extract-all -u` to extract all files including unmapped ones.

Sources: [GBFRDataTools.Archive/Archive.cs:278-279]()

### Issue: Extracted files have names like "Unk_DEADBEEF12345678"

**Solution:** These are files whose paths are not in `filelist.txt`. The tool uses magic number detection to infer file extensions. Contribute discovered paths back to the project to improve coverage. See [File Discovery System](#3.4) for path discovery methods.

Sources: [GBFRDataTools.Archive/Archive.cs:336-389]()

---

## Next Steps

After completing initial setup:

- **Explore CLI commands** in detail: See [Command-Line Interface](#2.1)
- **Follow modding workflows** step-by-step: See [Common Workflows](#2.2)
- **Understand archive structure**: See [Archive System](#3) and [Archive Structure](#3.1)
- **Learn table editing**: See [Database System](#5) and [SQLite Conversion](#5.2)
- **Convert file formats**: See [File Format Conversions](#6)
- **Mod UI elements**: See [UI System](#7) and [UI Asset Types](#7.2)

For assistance and community support, join the Relink Modding Discord or visit the [Relink Modding Site](https://nenkai.github.io/relink-modding/).

Sources: [README.md:48-57]()

---

