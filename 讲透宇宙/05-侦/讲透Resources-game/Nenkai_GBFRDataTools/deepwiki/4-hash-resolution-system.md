<!-- source: DeepWiki mcp.deepwiki.com · repo Nenkai/GBFRDataTools · page 4 Hash Resolution System · fetched 2026-11-16 -->

# Hash Resolution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GBFRDataTools.Archive/Archive.cs](GBFRDataTools.Archive/Archive.cs)
- [GBFRDataTools.Archive/ArchiveBruteforcer.cs](GBFRDataTools.Archive/ArchiveBruteforcer.cs)
- [GBFRDataTools.Database/Data/ids.txt](GBFRDataTools.Database/Data/ids.txt)
- [GBFRDataTools.Database/Headers/constant.headers](GBFRDataTools.Database/Headers/constant.headers)
- [GBFRDataTools.Database/Headers/gem_mix_rupi.headers](GBFRDataTools.Database/Headers/gem_mix_rupi.headers)
- [GBFRDataTools.Database/Headers/gem_mix_success.headers](GBFRDataTools.Database/Headers/gem_mix_success.headers)
- [GBFRDataTools.Database/Headers/gem_mix_ticket.headers](GBFRDataTools.Database/Headers/gem_mix_ticket.headers)
- [GBFRDataTools.Database/Headers/photo_mode.headers](GBFRDataTools.Database/Headers/photo_mode.headers)
- [GBFRDataTools.Database/Headers/photo_mode_frame.headers](GBFRDataTools.Database/Headers/photo_mode_frame.headers)
- [GBFRDataTools.Database/Headers/photo_mode_submenu.headers](GBFRDataTools.Database/Headers/photo_mode_submenu.headers)
- [GBFRDataTools/GBFRDataTools.csproj](GBFRDataTools/GBFRDataTools.csproj)
- [GBFRDataTools/Program.cs](GBFRDataTools/Program.cs)
- [GBFRDataTools/filelist.txt](GBFRDataTools/filelist.txt)
- [README.md](README.md)

</details>



## Purpose and Scope

The Hash Resolution System is the critical infrastructure that enables human-readable access to game data in Granblue Fantasy: Relink. The game stores file paths and identifiers as hashes (XXHash64 for file paths, XXHash32 for IDs) for performance and obfuscation. This system maintains databases mapping hashes back to their original strings, achieving 98.3% coverage for file paths and 3000+ entries for identifiers.

This page documents the hash algorithms, database formats, discovery methods, and integration points with other subsystems. For information about how the archive system uses resolved hashes to extract files, see [Archive System](#3). For ID resolution in data tables, see [Database System](#5).

## Hash Types and Algorithms

The system uses two distinct hashing algorithms depending on the data type being hashed:

| Hash Type | Algorithm | Use Case | Output Size | Endianness |
|-----------|-----------|----------|-------------|------------|
| File Path Hash | XXHash64 | File paths in archives | 64-bit (ulong) | Big-endian |
| ID Hash | XXHash32 | Item IDs, sprite names, FSM nodes, etc. | 32-bit (uint) | Native |

### Hash Algorithm Overview

```mermaid
graph TB
    subgraph "Input Preparation"
        Input["Input String<br/>e.g., 'system/table/quest.tbl'"]
        Normalize["Normalize Path<br/>• Replace backslashes with forward slashes<br/>• Convert to lowercase"]
        Input --> Normalize
    end
    
    subgraph "Hash Generation"
        DetermineType{Determine<br/>Hash Type}
        XXH64["XXHash64Custom::Hash()<br/>Seed: Index.XXHashSeed"]
        XXH32["XXHash32Custom::Hash()<br/>Seed: 0 (default)"]
        BigEndian["BinaryPrimitives<br/>.ReadUInt64BigEndian()"]
        
        Normalize --> DetermineType
        DetermineType -->|File Path| XXH64
        DetermineType -->|ID/Name| XXH32
        XXH64 --> BigEndian
    end
    
    subgraph "Output"
        FileHash["File Path Hash<br/>ulong (64-bit)"]
        IDHash["ID Hash<br/>uint (32-bit)"]
        
        BigEndian --> FileHash
        XXH32 --> IDHash
    end
    
    subgraph "Usage"
        ArchiveLookup["Archive.RegisterFileIfValid()<br/>Index.ArchiveFileHashes.BinarySearch()"]
        TableLookup["GameDatabase<br/>Hash-based ID resolution"]
        
        FileHash --> ArchiveLookup
        IDHash --> TableLookup
    end
```

**Sources:** [GBFRDataTools.Archive/Archive.cs:122-154](), [GBFRDataTools.Hashing/XXHash64.cs](), [GBFRDataTools.Hashing/XXHash32Custom.cs]()

### Path Normalization Rules

Before hashing, file paths undergo normalization:

1. **Separator normalization**: All backslashes (`\`) converted to forward slashes (`/`)
2. **Case normalization**: Entire path converted to lowercase
3. **No trailing slashes**: Paths do not end with `/`

Example transformation:
```
Input:  "System\\Table\\Quest.tbl"
Output: "system/table/quest.tbl"
```

**Sources:** [GBFRDataTools.Archive/Archive.cs:122-154]()

## Hash Database Files

### filelist.txt Structure

The `filelist.txt` database maps XXHash64 file path hashes to their original paths. This file is loaded during archive initialization and provides 98.3% coverage of all game files.

**Format:** Plain text file with one file path per line.

```
ba/ba0001/ba0001.col
ba/ba0001/ba0001.lst
ba/ba0001/ba0001_0000.mot
system/table/quest.tbl
ui/layouts/hud/minimap/noatlastextures/mmap_p000_00.tex.texb
```

**Loading Process:**

```mermaid
graph LR
    Init["DataArchive.Init()"] --> Check{Check filelist.txt<br/>exists}
    Check -->|Missing| Error["Return false<br/>Log error"]
    Check -->|Exists| Open["Open StreamReader"]
    Open --> ReadLoop["For each line"]
    ReadLoop --> NormalizePath["Normalize path<br/>to lowercase"]
    NormalizePath --> Hash["XXHash64.HashString()"]
    Hash --> Search["BinarySearch in<br/>Index.ArchiveFileHashes"]
    Search -->|Found| AddToTable["ArchiveFilesHashTable.TryAdd()"]
    Search -->|Not Found| SearchExt["BinarySearch in<br/>Index.ExternalFileHashes"]
    SearchExt -->|Found| AddExternal["ExternalFilesHashTable.TryAdd()"]
    AddToTable --> ReadLoop
    AddExternal --> ReadLoop
    SearchExt -->|Not Found| ReadLoop
    ReadLoop -->|EOF| Complete["filelist.txt loaded"]
```

**Sources:** [GBFRDataTools.Archive/Archive.cs:48-65](), [GBFRDataTools.Archive/Archive.cs:122-154]()

**Statistics Display:**

After loading, the system displays coverage statistics:

```
- Known Archive Files Hashes: 62845/63938 (98.29%)
```

**Sources:** [GBFRDataTools.Archive/Archive.cs:104-107]()

### ids.txt Structure

The `ids.txt` database maps XXHash32 hashes to item IDs, ability names, sprite names, and other game identifiers. Contains 3000+ entries.

**Format:** Pipe-delimited text file with three fields per line:

```
{Hash in hex}|ID|{Original string}
```

**Example entries:**
```
BAD9BAA3|ID|AB_PL0000_01
2A26B1B2|ID|PL0000
E4D6FC52|ID|TXT_AB_PL0000_01
3813818F|ID|TXT_AB_PL0000_01_CG
```

**Loading Process:**

The database system loads this file when importing or exporting `.tbl` files:

```mermaid
graph TB
    Operation{Database<br/>Operation}
    Operation -->|Import| LoadForImport["SQLiteImporter<br/>reads ids.txt"]
    Operation -->|Export| LoadForExport["SQLiteExporter<br/>reads ids.txt"]
    
    LoadForImport --> ParseIDs["Parse each line<br/>Split by '|'"]
    LoadForExport --> ParseIDs
    
    ParseIDs --> ExtractHash["Extract hex hash<br/>(first field)"]
    ExtractHash --> ExtractString["Extract string<br/>(third field)"]
    ExtractString --> StoreMapping["Store in<br/>HashStrings dictionary"]
    
    StoreMapping --> UseInDB["Use for ID resolution<br/>in database operations"]
```

**Sources:** [GBFRDataTools.Database/Data/ids.txt:1-100](), [GBFRDataTools/Program.cs:558-563]()

**ID Hash Generation:**

IDs are generated when exporting from SQLite back to `.tbl` format:

```mermaid
graph LR
    Export["SqliteToTbl command"] --> CreateFile["Create ids.txt<br/>in output folder"]
    CreateFile --> WriteHeader["Write header comment"]
    WriteHeader --> IterateHashes["For each hash string<br/>in importer.HashStrings"]
    IterateHashes --> FormatLine["Format: {hash:X8}|ID|{string}"]
    FormatLine --> WriteLine["Write to ids.txt"]
```

**Sources:** [GBFRDataTools/Program.cs:558-563]()

### unknown_hash_to_folder.txt Structure

Maps unknown file hashes to potential folder locations and file extensions based on heuristics and magic number analysis. Used as a fallback when a hash cannot be resolved through `filelist.txt`.

**Format:** Pipe-delimited with hash, folder, and optional extension:

```
{Hash in hex}|{Folder path}|{Extension (optional)}
```

**Example entries:**
```
A1B2C3D4E5F60708|effect/savedata/r001|.est
9876543210ABCDEF|system/npc/data|.msg
```

**Loading Process:**

```mermaid
graph TB
    Init["DataArchive.Init()"] --> CheckFile{Check file exists}
    CheckFile -->|Missing| LogError["Log error<br/>Return false"]
    CheckFile -->|Exists| OpenStream["Open StreamReader"]
    OpenStream --> ReadLine["Read each line"]
    ReadLine --> ParseLine["Split by '|'"]
    ParseLine --> ExtractFields["Extract:<br/>• Hash (hex)<br/>• Folder path<br/>• Extension"]
    ExtractFields --> AddToDict["UnknownHashToPotentialFolder<br/>.Add(hash, (folder, ext))"]
    AddToDict --> ReadLine
    ReadLine -->|EOF| Complete["File loaded"]
```

**Usage in Extraction:**

When extracting an unknown file, the system uses this mapping to determine output location:

```mermaid
graph LR
    UnknownHash["Unknown Hash<br/>0xA1B2C3D4E5F60708"] --> Lookup["Lookup in<br/>UnknownHashToPotentialFolder"]
    Lookup -->|Found| UsePath["Extract to:<br/>{folder}/{hash}{ext}"]
    Lookup -->|Not Found| DefaultPath["Extract to:<br/>unknown/{hash}.dat"]
```

**Sources:** [GBFRDataTools.Archive/Archive.cs:67-88](), [GBFRDataTools.Archive/Archive.cs:298-318]()

## Hash Discovery Methods

The system employs multiple strategies to discover new hash-to-string mappings, continuously improving coverage.

### Discovery Method Overview

```mermaid
graph TB
    subgraph "Discovery Sources"
        Manual["Manual<br/>Documentation"]
        Bruteforce["ArchiveBruteforcer<br/>7+ Strategies"]
        Remote["Remote filelist.txt<br/>Auto-Update"]
        MagicNumber["Magic Number<br/>Detection"]
    end
    
    subgraph "Strategies"
        S1["Numeric Pattern<br/>Bruteforcing"]
        S2["File Reference<br/>Extraction"]
        S3["FSM Analysis"]
        S4["Incremental<br/>Patterns"]
        S5["Extension<br/>Variants"]
        S6["Language<br/>Variants"]
        S7["String Extraction<br/>from Binaries"]
        
        Bruteforce --> S1
        Bruteforce --> S2
        Bruteforce --> S3
        Bruteforce --> S4
        Bruteforce --> S5
        Bruteforce --> S6
        Bruteforce --> S7
    end
    
    subgraph "Output"
        UpdateFileList["Updated<br/>filelist.txt"]
        UpdateIDs["Updated<br/>ids.txt"]
        UpdateUnknown["Updated<br/>unknown_hash_to_folder.txt"]
    end
    
    Manual --> UpdateFileList
    S1 --> UpdateFileList
    S2 --> UpdateFileList
    S3 --> UpdateFileList
    S4 --> UpdateFileList
    S5 --> UpdateFileList
    S6 --> UpdateFileList
    S7 --> UpdateFileList
    Remote --> UpdateFileList
    MagicNumber --> UpdateUnknown
```

**Sources:** [GBFRDataTools.Archive/ArchiveBruteforcer.cs]()

### ArchiveBruteforcer Strategies

The `ArchiveBruteforcer` class implements systematic approaches to discovering file paths.

#### 1. Incremental Numeric Pattern Discovery

Attempts to find files by incrementing/decrementing numeric components in known paths:

```mermaid
graph TB
    KnownFile["Known File:<br/>'ba/ba0001/ba0001_0000.mot'"] --> ExtractPatterns["Extract patterns:<br/>• 0001 (decimal)<br/>• 0001 (hex)<br/>• 0000 (decimal)<br/>• 0000 (hex)"]
    
    ExtractPatterns --> GenVariants["Generate variants:<br/>• ba0000, ba0002<br/>• ba0001_0001, ba0001_0002<br/>• Pad to 1-4 digits<br/>• Test both decimal and hex"]
    
    GenVariants --> TestEach["For each variant:<br/>RegisterFileIfValid()"]
    TestEach --> CheckHash["Hash path and<br/>BinarySearch in Index"]
    CheckHash -->|Match| AddToList["Add to<br/>ArchiveFilesHashTable"]
    CheckHash -->|No Match| TestEach
    AddToList --> TestEach
```

**Implementation:**

```
Lines 94-128: Increment by 1, 10, 100
Lines 94-104: Tests decimal padding (D1-D4) and hex padding (X1-X4)
Lines 106-117: Tests increments of 10
Lines 118-128: Tests increments of 100
```

**Sources:** [GBFRDataTools.Archive/ArchiveBruteforcer.cs:76-177]()

#### 2. Extension Variant Discovery

Tests alternate file extensions for known files:

| Original Extension | Test Extensions |
|--------------------|-----------------|
| `.wtb` | `.tex.texb` |
| `.tex.texb` | `.wtb` |
| `.seq.bxm` | `.seq_edit_effect.bxm`, `.seq_edit_flags.bxm`, `.seq_edit_se.bxm`, etc. |
| `.pck` | `.bnk` |
| `.bnk` | `.pck` |
| `.msg` | `.yml` |

**Sources:** [GBFRDataTools.Archive/ArchiveBruteforcer.cs:161-177]()

#### 3. Language Variant Discovery

For each known file containing a language code, tests all supported language variants:

```
eng → jpn, chs, cht, deu, esp, fra, ita, kor, por
jpn → eng
english(us) → japanese
japanese → english(us)
```

**Sources:** [GBFRDataTools.Archive/ArchiveBruteforcer.cs:140-157]()

#### 4. UI Resolution Variants

Tests FHD (Full HD) and 4K texture variants:

```
ui/path/file.wtb → ui/fhd/path/file.wtb
ui/fhd/path/file.wtb → ui/path/file.wtb
```

Also tests texture bundle variants:
```
ui/path/file.wtb → ui/path/file.tex.texb
ui/path/file.tex.texb → ui/path/file.wtb
```

**Sources:** [GBFRDataTools.Archive/ArchiveBruteforcer.cs:132-138]()

#### 5. Specialized Pattern Bruteforcing

The bruteforcer includes methods for specific file types:

**Event Cutscene Files:**
```mermaid
graph LR
    Types["Types: cw, ct, cn, ci"] --> Range["For i in 0..0x10000"]
    Range --> GeneratePath["Generate:<br/>'system/event/{type}/{type}{i:D4}/master.evtb'"]
    GeneratePath --> Test["RegisterFileIfValid()"]
```

**Sources:** [GBFRDataTools.Archive/ArchiveBruteforcer.cs:181-197]()

**Wwise Sound Packs:**
```mermaid
graph TB
    FileTypes["File Types:<br/>vo_{type}, se/{type}"] --> CharTypes["Character Types:<br/>pl, em, np, wp, etc."]
    CharTypes --> IDRange["For i in 0..0x10000"]
    IDRange --> SeqRange["For j in 0..10"]
    SeqRange --> GeneratePath["Generate:<br/>'sound/japanese/vo_{type}{i:x4}_01_{j:D2}_00.pck'"]
    GeneratePath --> Test["RegisterFileIfValid()"]
```

**Sources:** [GBFRDataTools.Archive/ArchiveBruteforcer.cs:293-369]()

**Boss Battle Textures:**
```
For each character type (ba, em, pl, etc.)
  For i in 0..0x10000
    For j in 0..10
      Test: ui/layouts/telop/bossbattle/noatlastextures/eng/tlp_bbtl_{type}{i:x4}_{j:D2}.tex.texb
```

**Sources:** [GBFRDataTools.Archive/ArchiveBruteforcer.cs:276-292]()

#### 6. FSM File Reference Extraction

Parses FSM `.msg` files to extract referenced file paths and tests them.

**Sources:** [GBFRDataTools.Archive/ArchiveBruteforcer.cs:45]()

#### 7. Character Pattern Bruteforcing

For short identifier strings, uses character-based brute force with validation:

**Sources:** [GBFRDataTools/Program.cs:331-382]()

### Remote Auto-Update System

The system automatically checks for and downloads updated `filelist.txt` from a remote server on startup.

```mermaid
graph TB
    Startup["Application Startup"] --> LoadConfig["Load config.txt<br/>Read LastETag"]
    LoadConfig --> CheckInterval{Time since<br/>last check<br/>> 24 hours?}
    
    CheckInterval -->|No| SkipUpdate["Skip update check<br/>Use local filelist.txt"]
    CheckInterval -->|Yes| SendRequest["HTTP GET Request<br/>to remote filelist.txt<br/>Include If-None-Match: {LastETag}"]
    
    SendRequest --> CheckResponse{Response<br/>Status}
    
    CheckResponse -->|304 Not Modified| UpdateTime["Update last check time<br/>Use local filelist.txt"]
    CheckResponse -->|200 OK| CheckETag{ETag<br/>changed?}
    CheckResponse -->|Error| LogError["Log error<br/>Use local filelist.txt"]
    
    CheckETag -->|No| UpdateTime
    CheckETag -->|Yes| SaveNew["Save new filelist.txt<br/>Update config with new ETag<br/>Update last check time"]
    
    SaveNew --> UseNew["Use new filelist.txt"]
    UpdateTime --> UseCurrent["Use existing filelist.txt"]
```

**Configuration File Structure:**

The `config.txt` file stores update metadata:

```
FileListUrl=https://raw.githubusercontent.com/...
FileListLastETag="abc123..."
FileListLastCheck=2024-01-15 10:30:00
```

**Implementation Details:**

- **Update Interval:** 24 hours
- **HTTP Headers:** Uses `If-None-Match` with ETag for conditional requests
- **Fallback:** On any error, continues with local `filelist.txt`
- **Thread Safety:** Update check runs synchronously before main CLI processing

**Sources:** [GBFRDataTools/Program.cs:721-768](), [GBFRDataTools.Configuration/Config.cs]()

### Magic Number Detection

When extracting unknown files, the system attempts to determine file type by reading magic numbers (file headers):

```mermaid
graph LR
    UnknownFile["Unknown File Hash"] --> Extract["Extract from archive"]
    Extract --> ReadHeader["Read first 4-16 bytes"]
    ReadHeader --> MatchMagic{Match known<br/>magic number?}
    
    MatchMagic -->|Yes| AssignExtension["Assign extension<br/>based on magic"]
    MatchMagic -->|No| DefaultExtension["Use .dat extension"]
    
    AssignExtension --> UpdateMapping["Suggest folder/extension<br/>for unknown_hash_to_folder.txt"]
```

**Common Magic Numbers:**

| Magic Number (hex) | File Type | Extension |
|--------------------|-----------|-----------|
| `46 4C 41 54` | FlatBuffers | `.msg`, `.evtb` |
| `42 58 4D 4C` | Binary XML | `.bxm` |
| `44 44 53 20` | DirectDraw Surface | `.dds` |
| `57 54 50 42` | Texture Pack | `.wtb` |

**Sources:** [GBFRDataTools.Archive/Archive.cs:298-318]()

## Integration with Other Systems

### Archive System Integration

The Archive System is the primary consumer of file path hash resolution.

```mermaid
graph TB
    subgraph "User Request"
        ExtractCmd["ExtractVerbs<br/>'extract file.tbl'"]
    end
    
    subgraph "Archive.ExtractFile()"
        NormalizePath["Normalize path:<br/>• To lowercase<br/>• Replace backslashes"]
        HashPath["XXHash64.HashString()<br/>with Index.XXHashSeed"]
        SearchArchive["BinarySearch in<br/>Index.ArchiveFileHashes"]
        SearchExternal["BinarySearch in<br/>Index.ExternalFileHashes"]
        
        ExtractCmd --> NormalizePath
        NormalizePath --> HashPath
        HashPath --> SearchExternal
        SearchExternal -->|Found| ErrorExternal["Error: File is external"]
        SearchExternal -->|Not Found| SearchArchive
        SearchArchive -->|Found| GetIndexer["Get FileToChunkIndexer"]
        SearchArchive -->|Not Found| ErrorNotFound["Error: File not found"]
        
        GetIndexer --> ExtractData["Extract from data.X chunk"]
    end
    
    subgraph "Output"
        ExtractData --> ResolvedName{Has resolved<br/>name?}
        ResolvedName -->|Yes| SaveWithName["Save to:<br/>{output}/{resolved_path}"]
        ResolvedName -->|No| SaveWithHash["Save to:<br/>{output}/Unk_{hash:X16}"]
    end
```

**Key Methods:**

- `DataArchive.RegisterFileIfValid()`: Validates and registers file paths from `filelist.txt`
- `DataArchive.ExtractFile(string fileName)`: Resolves path to hash, then extracts
- `DataArchive.ExtractFile(ulong hash)`: Direct extraction by hash

**Sources:** [GBFRDataTools.Archive/Archive.cs:122-154](), [GBFRDataTools.Archive/Archive.cs:246-287]()

### Database System Integration

The Database System uses ID hash resolution when importing/exporting `.tbl` files.

```mermaid
graph TB
    subgraph "SQLite to .tbl Export"
        ReadTable["Read SQLite table"] --> ReadHashColumn["Read hash_string columns"]
        ReadHashColumn --> LookupString["Lookup in ids.txt<br/>HashStrings dictionary"]
        LookupString -->|Found| UseString["Use original string"]
        LookupString -->|Not Found| ComputeHash["Compute XXHash32<br/>and store hash"]
        UseString --> WriteTbl["Write to .tbl file"]
        ComputeHash --> WriteTbl
    end
    
    subgraph ".tbl to SQLite Import"
        ReadTbl["Read .tbl file"] --> ReadHashValue["Read hash value<br/>from column"]
        ReadHashValue --> LookupHash["Lookup in ids.txt<br/>HashStrings dictionary"]
        LookupHash -->|Found| StoreString["Store resolved string<br/>in SQLite"]
        LookupHash -->|Not Found| StoreHash["Store hex hash<br/>(e.g., '0xABCD1234')"]
        StoreString --> DisplaySQLite["Display in<br/>SQLite browser"]
        StoreHash --> DisplaySQLite
    end
```

**Column Types Using Hash Resolution:**

- `hash_string`: Primary ID/name columns (e.g., item IDs, ability names)
- `raw_string`: Text strings stored with fixed length

**Sources:** [GBFRDataTools.Database/GameDatabase.cs](), [GBFRDataTools.Database/SQLiteExporter.cs](), [GBFRDataTools.Database/SQLiteImporter.cs]()

### UI System Integration

UI components reference sprites, textures, and other assets by hashed names.

```mermaid
graph LR
    UIComponent["UI Component<br/>(prfb, viewb, etc.)"] --> HashReference["Property value:<br/>0x8A4B2C3D"]
    HashReference --> LookupIDs["Lookup in ids.txt"]
    LookupIDs -->|Found| DisplayName["Display:<br/>'btn_confirm'"]
    LookupIDs -->|Not Found| DisplayHash["Display:<br/>'0x8A4B2C3D'"]
    
    DisplayName --> ConvertYAML["Convert to YAML<br/>BConvert command"]
    DisplayHash --> ConvertYAML
```

**Common Hashed UI Elements:**

- Sprite names: `btn_confirm`, `icon_weapon_01`, etc.
- Component names: References to other UI prefabs
- Font names: `font_main`, `font_title`, etc.
- Animation names: `fade_in`, `slide_left`, etc.

**Sources:** [GBFRDataTools.Files/UI/BulkReader.cs](), [GBFRDataTools/Program.cs:390-508]()

### FSM System Integration

FSM (Finite State Machine) files use hashed names for nodes, conditions, and actions.

```mermaid
graph TB
    FSMFile[".msg FSM File"] --> ParseMsgPack["MessagePack.Deserialize"]
    ParseMsgPack --> ExtractHashes["Extract hashes:<br/>• Node names<br/>• Condition references<br/>• Action references<br/>• Blackboard keys"]
    
    ExtractHashes --> ResolveNode["Resolve node names<br/>from ids.txt"]
    ResolveNode --> BuildTree["Build FSM tree structure"]
    
    BuildTree --> ConvertJSON["Convert to JSON<br/>with resolved names"]
    ConvertJSON --> HumanReadable["Human-readable<br/>FSM definition"]
```

**Hashed FSM Elements:**

- **Node Names:** State names in the FSM graph
- **Component Names:** Action/condition class names
- **Blackboard Keys:** Variable names for FSM state storage
- **Event Names:** Trigger identifiers

**Sources:** [GBFRDataTools.FSM/FSMParser.cs](), [GBFRDataTools/Program.cs:102-148]()

## Implementation Reference

### Core Classes and Methods

**Hash Generation:**

| Class | Method | Purpose | Input | Output |
|-------|--------|---------|-------|--------|
| `XXHash64` | `HashString(string, uint seed)` | Hash file paths | String path, seed | byte[8] |
| `XXHash32Custom` | `Hash(string)` | Hash IDs/names | String identifier | uint |
| `BinaryPrimitives` | `ReadUInt64BigEndian(byte[])` | Convert XXHash64 to ulong | byte[8] | ulong |

**Sources:** [GBFRDataTools.Hashing/XXHash64.cs](), [GBFRDataTools.Hashing/XXHash32Custom.cs]()

**Database Management:**

| Class | Key Properties/Methods | Purpose |
|-------|----------------------|---------|
| `DataArchive` | `ArchiveFilesHashTable` | Maps resolved paths to archive indices |
| `DataArchive` | `ExternalFilesHashTable` | Maps resolved paths to external file indices |
| `DataArchive` | `HashToArchiveFile` | Maps hashes to resolved file paths |
| `DataArchive` | `UnknownHashToPotentialFolder` | Maps unknown hashes to guessed locations |
| `DataArchive` | `RegisterFileIfValid()` | Validates and registers a file path |

**Sources:** [GBFRDataTools.Archive/Archive.cs:22-28](), [GBFRDataTools.Archive/Archive.cs:122-154]()

### Database File Locations

| File | Location | Purpose |
|------|----------|---------|
| `filelist.txt` | `{AppDomain.BaseDirectory}/filelist.txt` | File path hash mappings |
| `ids.txt` | Generated or `{DatabasePath}/ids.txt` | ID hash mappings |
| `unknown_hash_to_folder.txt` | `{AppDomain.BaseDirectory}/unknown_hash_to_folder.txt` | Unknown hash folder hints |
| `config.txt` | `{AppDomain.BaseDirectory}/config.txt` | Remote update configuration |

**Sources:** [GBFRDataTools.Archive/Archive.cs:48-88](), [GBFRDataTools/Program.cs:726]()

### Hash Resolution Workflow Example

Complete workflow for extracting a file by name:

```mermaid
sequenceDiagram
    participant User
    participant CLI as Program.Extract()
    participant Archive as DataArchive
    participant HashDB as Hash Databases
    participant XXHash
    participant FileSystem
    
    User->>CLI: extract "system/table/quest.tbl"
    CLI->>Archive: ExtractFile("system/table/quest.tbl")
    Archive->>Archive: Normalize path to lowercase
    Archive->>XXHash: HashString("system/table/quest.tbl")
    XXHash-->>Archive: hash = 0x1234567890ABCDEF
    Archive->>HashDB: BinarySearch(0x1234567890ABCDEF)
    HashDB-->>Archive: Found at index 1234
    Archive->>Archive: Get FileToChunkIndexer[1234]
    Archive->>FileSystem: Read from data.X chunk
    FileSystem-->>Archive: Decompressed file data
    Archive->>FileSystem: Save to "output/system/table/quest.tbl"
    Archive-->>CLI: Success
    CLI-->>User: "Done."
```

**Sources:** [GBFRDataTools/Program.cs:168-197](), [GBFRDataTools.Archive/Archive.cs:246-287]()

---

