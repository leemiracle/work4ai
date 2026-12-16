# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [definitions/Cfg_Configs.dbd](definitions/Cfg_Configs.dbd)

</details>



## Purpose and Scope

WoWDBDefs is a comprehensive repository that maintains up-to-date database definitions for World of Warcraft's game data files. The repository serves as the authoritative source for `.dbd` (Database Definition) files that describe the structure and schema of WoW's DBC (Database Client) and DB2 files across multiple game builds and versions.

The repository provides both human-readable schema definitions and machine-readable tooling for extracting, validating, and converting these definitions. For detailed information about working with specific game data systems, see [Game Data Systems](#5). For information about the automated extraction tools, see [Core Tooling](#3).

## Repository Architecture

The WoWDBDefs repository follows a layered architecture that separates data extraction, schema management, and output generation:

```mermaid
graph TB
    subgraph "Data Sources"
        WoWExecutables["WoW Game Executables"]
        GameBuilds["New Game Builds"]
    end
    
    subgraph "Extraction & Processing Layer"
        DBDefsDumper["DBDefsDumper.exe<br/>Pattern matching extraction"]
        DBDefsLib["DBDefsLib<br/>Core read/write library"]
        DBDefsConverter["DBDefsConverter<br/>Format conversion tool"]
    end
    
    subgraph "Repository Core"
        DBDFiles["definitions/*.dbd<br/>1000+ schema files"]
        ManifestJSON["manifest.json<br/>File metadata index"]
        CodeTools["code/<br/>C#, Python, Lua tools"]
    end
    
    subgraph "Automation & Validation"
        GitHubWorkflows["GitHub Actions<br/>dump_and_merge.yml<br/>validate_dbds.yml"]
        ValidationTools["Schema validation<br/>Content validation"]
    end
    
    subgraph "Output & Distribution"
        JSONExport["JSON Schema Export"]
        XMLExport["XML Schema Export"]
        CodeGeneration["C# / Python Classes"]
        WoWDevWiki["WoWDev.wiki Integration"]
    end
    
    WoWExecutables --> DBDefsDumper
    GameBuilds --> GitHubWorkflows
    DBDefsDumper --> DBDFiles
    DBDefsDumper --> ManifestJSON
    
    DBDFiles --> DBDefsLib
    DBDefsLib --> DBDefsConverter
    DBDefsConverter --> JSONExport
    DBDefsConverter --> XMLExport
    DBDefsConverter --> CodeGeneration
    
    GitHubWorkflows --> DBDefsDumper
    GitHubWorkflows --> ValidationTools
    ValidationTools --> DBDFiles
    
    DBDFiles --> WoWDevWiki
    ManifestJSON --> WoWDevWiki
```

Sources: [README.md:1-121](), [.github/workflows/](), [code/]()

## Core Components

The repository's functionality centers around several key components that work together to maintain and distribute WoW database definitions:

### Schema Definition System

The `.dbd` file format serves as the foundation for describing database table structures. Each file defines column types, foreign key relationships, and version-specific layouts:

```mermaid
graph LR
    subgraph "DBD File Structure"
        Columns["COLUMNS section<br/>Column definitions<br/>Data types & foreign keys"]
        Builds["BUILD sections<br/>Version ranges<br/>Layout hashes"]
        Layouts["Column layouts<br/>Per-build variations<br/>Size specifications"]
    end
    
    subgraph "Data Types"
        BasicTypes["int, string, float"]
        LocalizedStrings["locstring<br/>Locale-specific text"]
        ForeignKeys["type<ForeignDB::ForeignCol><br/>Cross-table references"]
    end
    
    subgraph "Version Management"
        BuildRanges["BUILD 7.3.5.25928-7.3.5.26972"]
        LayoutHashes["LAYOUT C618392F, 63AADD5F"]
        ExactBuilds["BUILD 9.1.0.38312, 9.1.0.38394"]
    end
    
    Columns --> BasicTypes
    Columns --> LocalizedStrings
    Columns --> ForeignKeys
    
    Builds --> BuildRanges
    Builds --> LayoutHashes
    Builds --> ExactBuilds
    
    Layouts --> Columns
    Layouts --> Builds
```

Sources: [README.md:28-112](), [definitions/Cfg_Configs.dbd:1-157]()

### Tooling Ecosystem

The repository includes a comprehensive set of tools for working with database definitions:

| Component | Language | Purpose | Key Classes/Functions |
|-----------|----------|---------|----------------------|
| `DBDefsDumper` | C# | Extract definitions from executables | Pattern matching, build detection |
| `DBDefsLib` | C# | Core library for DBD operations | `DBDReader`, `DBDWriter`, `Merger` |
| `DBDefsConverter` | C# | Convert DBD to other formats | JSON/XML export, code generation |
| Python tools | Python | Community integration | DBD parsing, validation scripts |
| Lua tools | Lua | WoW addon support | Runtime DBD access |

Sources: [code/C#/](), [code/Python/](), [code/Lua/]()

## Data Flow and Processing Pipeline

The repository follows an automated pipeline that keeps definitions synchronized with new WoW builds:

```mermaid
flowchart TD
    subgraph "Input Stage"
        NewBuild["New WoW Build Released"]
        TriggerWorkflow["GitHub Actions Triggered<br/>dump_and_merge.yml"]
    end
    
    subgraph "Extraction Stage"
        DownloadBuild["Download Build Files<br/>TACTSharp integration"]
        RunDumper["Execute DBDefsDumper.exe<br/>Pattern matching extraction"]
        ParseStructures["Parse memory structures<br/>Identify table layouts"]
    end
    
    subgraph "Processing Stage"
        GenerateDBD["Generate .dbd files<br/>Column definitions + layouts"]
        UpdateManifest["Update manifest.json<br/>Table hashes + metadata"]
        MergeDefinitions["Merge with existing<br/>DBDefsMerge tool"]
    end
    
    subgraph "Validation Stage"
        ValidateDBDs["Run validate_dbds.yml<br/>Schema validation"]
        ValidateContent["Run validate_definitions.yml<br/>Content validation"]
        CommunityReview["Community review process<br/>Pull request validation"]
    end
    
    subgraph "Distribution Stage"
        CommitChanges["Commit to repository<br/>definitions/ directory"]
        UpdateWiki["Deploy to WoWDev.wiki<br/>validate_and_deploy.yml"]
        GenerateReleases["Create GitHub releases<br/>Tagged versions"]
    end
    
    NewBuild --> TriggerWorkflow
    TriggerWorkflow --> DownloadBuild
    DownloadBuild --> RunDumper
    RunDumper --> ParseStructures
    ParseStructures --> GenerateDBD
    GenerateDBD --> UpdateManifest
    UpdateManifest --> MergeDefinitions
    MergeDefinitions --> ValidateDBDs
    ValidateDBDs --> ValidateContent
    ValidateContent --> CommunityReview
    CommunityReview --> CommitChanges
    CommitChanges --> UpdateWiki
    UpdateWiki --> GenerateReleases
```

Sources: [.github/workflows/dump_and_merge.yml](), [.github/workflows/validate_dbds.yml](), [.github/workflows/validate_definitions.yml]()

## Key Systems and Database Coverage

The repository maintains definitions for all major World of Warcraft game systems, with each system represented by multiple related database tables:

```mermaid
graph TB
    subgraph "Character Foundation"
        ChrClasses["ChrClasses.dbd<br/>Character classes & abilities"]
        ChrRaces["ChrRaces.dbd<br/>Playable races & factions"]
        ChrCustomization["ChrCustomization*.dbd<br/>Appearance options"]
    end
    
    subgraph "World & Navigation"
        Map["Map.dbd<br/>Continents & instances"]
        AreaTable["AreaTable.dbd<br/>Zones & regions"]
        TaxiNodes["TaxiNodes.dbd<br/>Flight path system"]
        WorldMapOverlay["WorldMapOverlay.dbd<br/>Map UI elements"]
    end
    
    subgraph "Items & Equipment"
        Item["Item.dbd<br/>Base item definitions"]
        ItemSparse["ItemSparse.dbd<br/>Detailed item properties"]
        ItemClass["ItemClass.dbd<br/>Equipment categories"]
        ItemSet["ItemSet.dbd<br/>Equipment sets"]
    end
    
    subgraph "Spells & Combat"
        Spell["Spell.dbd<br/>Ability definitions"]
        SpellVisual["SpellVisual*.dbd<br/>Visual effects"]
        SpellMisc["SpellMisc.dbd<br/>Cast properties"]
        SpellEffect["SpellEffect.dbd<br/>Mechanical effects"]
    end
    
    subgraph "Content & Progression"
        Quest["QuestV2.dbd<br/>Quest definitions"]
        Achievement["Achievement.dbd<br/>Achievement system"]
        Scenario["Scenario.dbd<br/>Dungeon scenarios"]
        PlayerCondition["PlayerCondition.dbd<br/>Conditional logic"]
    end
    
    ChrClasses --> Item
    ChrRaces --> ChrCustomization
    Map --> AreaTable
    Map --> Quest
    Quest --> Achievement
    Quest --> PlayerCondition
    Item --> ItemSparse
    Spell --> SpellVisual
    Spell --> SpellMisc
```

The repository currently contains over 1000 `.dbd` files covering database tables from WoW builds ranging from early alpha versions (0.5.3) to current retail and classic releases. Each definition file supports multiple build versions through the `BUILD` and `LAYOUT` specification system.

Sources: [README.md:17-27](), [definitions/](), [manifest.json]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [code/C#/DBDefsConverter/DBDDBMLSerializer.cs](code/C#/DBDefsConverter/DBDDBMLSerializer.cs)
- [code/C#/DBDefsConverter/DBDXMLSerializer.cs](code/C#/DBDefsConverter/DBDXMLSerializer.cs)
- [code/C#/DBDefsConverter/Program.cs](code/C#/DBDefsConverter/Program.cs)
- [code/C#/DBDefsCoverage/Program.cs](code/C#/DBDefsCoverage/Program.cs)
- [code/C#/DBDefsLib/Build.cs](code/C#/DBDefsLib/Build.cs)
- [code/C#/DBDefsLib/BuildRange.cs](code/C#/DBDefsLib/BuildRange.cs)
- [code/C#/DBDefsLib/DBDReader.cs](code/C#/DBDefsLib/DBDReader.cs)
- [code/C#/DBDefsLib/DBDWriter.cs](code/C#/DBDefsLib/DBDWriter.cs)
- [code/C#/DBDefsLib/Structs.cs](code/C#/DBDefsLib/Structs.cs)
- [code/C#/DBDefsLib/Utils.cs](code/C#/DBDefsLib/Utils.cs)
- [code/C#/DBDefsMerge/Program.cs](code/C#/DBDefsMerge/Program.cs)
- [code/C#/DBDefsTest/Program.cs](code/C#/DBDefsTest/Program.cs)
- [code/C#/DBDefsTest/Structs/DBC.cs](code/C#/DBDefsTest/Structs/DBC.cs)
- [code/C#/DBDefsValidator/Program.cs](code/C#/DBDefsValidator/Program.cs)
- [definitions/Cfg_Configs.dbd](definitions/Cfg_Configs.dbd)

</details>



This document provides an introduction to using the WoWDBDefs repository for working with World of Warcraft database definitions. It covers the essential tools, file formats, and workflows needed to read, write, validate, and convert DBD (Database Definition) files.

For information about the automated workflows that maintain this repository, see [Development & Automation](#6). For details about specific game data systems defined by these files, see [Game Data Systems](#5).

## Repository Overview

WoWDBDefs is a collection of database schema definitions for World of Warcraft's client database files (DBC/DB2), stored in human-readable `.dbd` format. The repository includes both the definition files and a comprehensive C# toolchain for working with them.

```mermaid
graph TB
    subgraph "Repository Structure"
        Definitions["definitions/*.dbd<br/>1000+ definition files"]
        Manifest["manifest.json<br/>File metadata"]
        Tools["code/C#/<br/>Core toolchain"]
    end
    
    subgraph "Core Tools"
        DBDefsLib["DBDefsLib<br/>Read/Write/Validate"]
        DBDefsDumper["DBDefsDumper<br/>Extract from executables"]
        DBDefsConverter["DBDefsConverter<br/>Export to JSON/XML"]
        DBDefsValidator["DBDefsValidator<br/>Validate definitions"]
        DBDefsMerge["DBDefsMerge<br/>Merge definitions"]
    end
    
    subgraph "External Inputs"
        WowExecutables["WoW Executables<br/>New builds"]
        GameFiles["DBC/DB2 Files<br/>Game client data"]
    end
    
    WowExecutables --> DBDefsDumper
    DBDefsDumper --> Definitions
    Definitions --> DBDefsLib
    DBDefsLib --> DBDefsValidator
    DBDefsLib --> DBDefsConverter
    DBDefsLib --> DBDefsMerge
    GameFiles --> Tools
```

**Sources:** [README.md:1-121](), [code/C#/DBDefsLib/DBDReader.cs:1-457](), [code/C#/DBDefsLib/DBDWriter.cs:1-254]()

## DBD File Format

Database Definition (DBD) files use a structured text format to describe the schema of World of Warcraft's database tables across different game builds. Each `.dbd` file corresponds to a single database table.

### File Structure

```mermaid
graph TD
    DBDFile["DBD File Structure"]
    
    DBDFile --> Columns["COLUMNS Section<br/>Column type definitions"]
    DBDFile --> Versions["Version Definitions<br/>Build-specific layouts"]
    
    Columns --> ColDef["Column Definition<br/>type name [comment]"]
    ColDef --> ColType["Types: int, float, string, locstring"]
    ColDef --> ForeignKey["Optional: Foreign Keys<br/>type&lt;Table::Column&gt; name"]
    
    Versions --> VersionBlock["Version Block"]
    VersionBlock --> BuildInfo["BUILD/LAYOUT lines<br/>Version identifiers"]
    VersionBlock --> FieldDefs["Field Definitions<br/>Column usage in build"]
    
    FieldDefs --> Annotations["$id$, $relation$, $noninline$"]
    FieldDefs --> Sizing["&lt;size&gt;, [array], comments"]
```

**Example DBD Structure:**
```
COLUMNS
int ID
string Name_lang
int<Spell::ID> SpellID  // Foreign key reference

BUILD 9.0.1.36216-9.0.1.36577
$id$ID<32>
Name_lang
SpellID<32>

BUILD 8.3.0.32044-8.3.7.35662  
$id$ID<32>
Name_lang
SpellID<32>
```

**Sources:** [README.md:28-121](), [definitions/Cfg_Configs.dbd:1-157]()

## Core Library Usage

The `DBDefsLib` library provides the primary interface for working with DBD files through the `DBDReader` and `DBDWriter` classes.

### Reading DBD Files

```mermaid
graph LR
    DBDFile[".dbd File"] --> DBDReader["DBDReader.Read()"]
    DBDReader --> DBDefinition["DBDefinition"]
    
    DBDefinition --> ColumnDefs["columnDefinitions<br/>Dictionary&lt;string, ColumnDefinition&gt;"]
    DBDefinition --> VersionDefs["versionDefinitions<br/>VersionDefinitions[]"]
    
    VersionDefs --> Builds["builds: Build[]"]
    VersionDefs --> Layouts["layoutHashes: string[]"]
    VersionDefs --> Definitions["definitions: Definition[]"]
```

**Key Classes:**
- `DBDReader` - Parses DBD files into structured data
- `DBDefinition` - Root structure containing all table information  
- `ColumnDefinition` - Column metadata (type, foreign keys, comments)
- `VersionDefinitions` - Build-specific layout information
- `Definition` - Individual field definitions with sizing and annotations

**Sources:** [code/C#/DBDefsLib/DBDReader.cs:9-456](), [code/C#/DBDefsLib/Structs.cs:16-51]()

### Writing DBD Files

The `DBDWriter` class converts `DBDefinition` structures back to DBD format:

```mermaid
graph LR
    DBDefinition["DBDefinition"] --> DBDWriter["DBDWriter.Save()"]
    DBDWriter --> Formatting["Column Normalization<br/>Build Sorting<br/>Layout Organization"]
    Formatting --> DBDFile[".dbd File"]
    
    DBDWriter --> Options["sort: bool<br/>Reorder version definitions"]
```

**Sources:** [code/C#/DBDefsLib/DBDWriter.cs:8-254](), [code/C#/DBDefsLib/Utils.cs:62-102]()

## Essential Tools

### DBDefsValidator

Validates DBD files for correctness and consistency:

```mermaid
graph TD
    Validator["DBDefsValidator"] --> FileValidation["File Structure Validation"]
    Validator --> ForeignKeyCheck["Foreign Key Validation"]
    Validator --> BuildConsistency["Build Consistency Checks"]
    
    FileValidation --> ColumnUsage["Column Definition Usage"]
    FileValidation --> DuplicateBuilds["Duplicate Build Detection"] 
    FileValidation --> LayoutValidation["Layout Hash Validation"]
    
    ForeignKeyCheck --> CrossReference["Cross-table References"]
    ForeignKeyCheck --> TableExistence["Referenced Table Existence"]
```

**Usage:**
- `DBDefsValidator <definitionsdir> [rewrite] [verbose] [rawRepoDir]`
- Validates all DBD files in a directory
- Checks foreign key relationships across tables
- Optionally compares against raw definition repository

**Sources:** [code/C#/DBDefsValidator/Program.cs:11-190]()

### DBDefsConverter

Exports DBD files to various formats:

```mermaid
graph LR
    DBDFiles[".dbd Files"] --> Converter["DBDefsConverter"]
    
    Converter --> JSONExport["JSON Export<br/>Machine-readable schemas"]
    Converter --> XMLExport["XML Export<br/>Structured markup"]
    Converter --> DBMLExport["DBML Export<br/>Database markup language"]
    Converter --> BDBDExport["BDBD Export<br/>Binary format"]
    
    DBMLExport --> BuildSpecific["Build-specific Export<br/>Single version schemas"]
```

**Key Export Formats:**
- **JSON** - For programmatic consumption
- **XML** - For structured data exchange  
- **DBML** - For database visualization tools
- **BDBD** - Compact binary format for performance

**Sources:** [code/C#/DBDefsConverter/Program.cs:11-269]()

### DBDefsMerge

Combines database definitions from multiple sources:

```mermaid
graph TD
    MergeProcess["DBDefsMerge Process"]
    
    MergeProcess --> ColumnMerge["Column Definition Merging"]
    MergeProcess --> VersionMerge["Version Definition Merging"]
    MergeProcess --> ConflictResolution["Conflict Resolution"]
    
    ColumnMerge --> TypeConflicts["Type Reconciliation<br/>uint ↔ int conversions"]
    ColumnMerge --> CommentMerge["Comment Combination"]
    ColumnMerge --> ForeignKeyMerge["Foreign Key Merging"]
    
    VersionMerge --> BuildCombination["Build List Combination"]
    VersionMerge --> LayoutMerge["Layout Hash Merging"]
    VersionMerge --> DefinitionMatch["Definition Matching"]
```

**Usage:**
- Merge DBD directories: `DBDefsMerge <firstdir> <seconddir> <outdir>`
- Merge JSON manifests: `DBDefsMerge <manifest1.json> <manifest2.json> <output.json>`
- Automatically handles column name normalization and type conflicts

**Sources:** [code/C#/DBDefsMerge/Program.cs:11-467]()

## Build and Version Management

WoWDBDefs supports multiple World of Warcraft builds through version-specific layout definitions:

```mermaid
graph TD
    BuildSystem["Build Management"]
    
    BuildSystem --> BuildClass["Build Class<br/>expansion.major.minor.build"]
    BuildSystem --> BuildRange["BuildRange Class<br/>minBuild - maxBuild"]
    BuildSystem --> LayoutHash["Layout Hashes<br/>8-character hex strings"]
    
    BuildClass --> BuildComparison["Build Comparison<br/>Chronological ordering"]
    BuildRange --> RangeValidation["Range Validation<br/>Same expansion only"]
    
    VersionDefinitions --> BuildReference["Build References"]
    VersionDefinitions --> LayoutReference["Layout References"]
    
    BuildReference --> ExactBuilds["Exact Build Lists"]
    BuildReference --> BuildRanges["Build Ranges"]
    LayoutReference --> LayoutHashes["Layout Hash Arrays"]
```

**Build Format:** `expansion.major.minor.build` (e.g., `9.2.0.42423`)
**Range Format:** `minBuild-maxBuild` (e.g., `9.0.1.36216-9.0.1.36577`)
**Layout Hash:** 8-character hexadecimal identifier for database layouts

**Sources:** [code/C#/DBDefsLib/Build.cs:5-178](), [code/C#/DBDefsLib/BuildRange.cs:5-199]()

## Workflow Integration

### Reading and Processing Workflow

```mermaid
graph TD
    Start["Load DBD File"] --> Reader["DBDReader.Read()"]
    Reader --> Structure["DBDefinition Structure"]
    
    Structure --> VersionQuery["Query by Build/Layout"]
    VersionQuery --> GetVersion["Utils.GetVersionDefinitionByBuild()"]
    GetVersion --> ProcessColumns["Process Column Definitions"]
    
    ProcessColumns --> ExtractData["Extract Field Information"]
    ExtractData --> ValidateStructure["Validate Against Game Data"]
    
    VersionQuery --> GetByLayout["Utils.GetVersionDefinitionByLayoutHash()"]
    GetByLayout --> ProcessColumns
```

**Common Operations:**
- Load definitions: `var definition = reader.Read("TableName.dbd")`
- Find version: `Utils.GetVersionDefinitionByBuild(definition, build, out version)`
- Access columns: `definition.columnDefinitions["ColumnName"]`
- Process fields: `version.definitions[i].name, .size, .arrLength`

**Sources:** [code/C#/DBDefsLib/Utils.cs:23-60](), [code/C#/DBDefsTest/Program.cs:21-424]()

## Getting Started Checklist

1. **Clone the repository** and navigate to the `definitions/` directory to explore DBD files
2. **Build the C# tools** in `code/C#/` using Visual Studio or `dotnet build`
3. **Validate existing definitions** using `DBDefsValidator definitions/`
4. **Read a sample DBD file** using `DBDReader` to understand the data structure
5. **Convert definitions** to JSON/XML using `DBDefsConverter` for easier analysis
6. **Study the manifest.json** to understand table relationships and file metadata

**Next Steps:** For detailed information about specific database systems, see [Game Data Systems](#5). To understand the automated update process, see [Development & Automation](#6).

**Sources:** [README.md:1-121](), [code/C#/DBDefsLib/DBDReader.cs:1-457](), [code/C#/DBDefsValidator/Program.cs:1-190]()

---

# Page: Core Tooling

# Core Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code/C#/DBDefsConverter/DBDDBMLSerializer.cs](code/C#/DBDefsConverter/DBDDBMLSerializer.cs)
- [code/C#/DBDefsConverter/DBDXMLSerializer.cs](code/C#/DBDefsConverter/DBDXMLSerializer.cs)
- [code/C#/DBDefsConverter/Program.cs](code/C#/DBDefsConverter/Program.cs)
- [code/C#/DBDefsCoverage/Program.cs](code/C#/DBDefsCoverage/Program.cs)
- [code/C#/DBDefsDumper/DBMeta.cs](code/C#/DBDefsDumper/DBMeta.cs)
- [code/C#/DBDefsDumper/Pattern.cs](code/C#/DBDefsDumper/Pattern.cs)
- [code/C#/DBDefsDumper/PatternBuilder.cs](code/C#/DBDefsDumper/PatternBuilder.cs)
- [code/C#/DBDefsDumper/Program.cs](code/C#/DBDefsDumper/Program.cs)
- [code/C#/DBDefsLib/Build.cs](code/C#/DBDefsLib/Build.cs)
- [code/C#/DBDefsLib/BuildRange.cs](code/C#/DBDefsLib/BuildRange.cs)
- [code/C#/DBDefsLib/DBDReader.cs](code/C#/DBDefsLib/DBDReader.cs)
- [code/C#/DBDefsLib/DBDWriter.cs](code/C#/DBDefsLib/DBDWriter.cs)
- [code/C#/DBDefsLib/Structs.cs](code/C#/DBDefsLib/Structs.cs)
- [code/C#/DBDefsLib/Utils.cs](code/C#/DBDefsLib/Utils.cs)
- [code/C#/DBDefsMerge/Program.cs](code/C#/DBDefsMerge/Program.cs)
- [code/C#/DBDefsTest/Program.cs](code/C#/DBDefsTest/Program.cs)
- [code/C#/DBDefsTest/Structs/DBC.cs](code/C#/DBDefsTest/Structs/DBC.cs)
- [code/C#/DBDefsValidator/Program.cs](code/C#/DBDefsValidator/Program.cs)

</details>



The Core Tooling system provides the essential C# infrastructure for extracting, managing, and processing World of Warcraft database definitions (DBD files). This system automates the complex task of reverse-engineering database schemas from game executables and provides a comprehensive toolkit for working with the resulting definition files.

For information about the actual game data systems defined by these tools, see [Game Data Systems](#5). For automation workflows that use these tools, see [Automated Workflows](#6.1).

## Architecture Overview

The core tooling consists of several specialized C# applications built around a central library (`DBDefsLib`) that handles the fundamental operations for reading, writing, and validating DBD files.

### Core Tooling Components

```mermaid
graph TB
    subgraph "Core Library"
        DBDefsLib["DBDefsLib<br/>Read/Write/Validate DBD files"]
    end
    
    subgraph "Extraction Tools"
        DBDefsDumper["DBDefsDumper<br/>Extract from game executables"]
        PatternBuilder["PatternBuilder<br/>Build version patterns"]
    end
    
    subgraph "Management Tools"
        DBDefsMerge["DBDefsMerge<br/>Merge definition sets"]
        DBDefsValidator["DBDefsValidator<br/>Validate definitions"]
        DBDefsConverter["DBDefsConverter<br/>Convert to JSON/XML/DBML"]
    end
    
    subgraph "Testing Tools"
        DBDefsTest["DBDefsTest<br/>Test against game files"]
        DBDefsCoverage["DBDefsCoverage<br/>Generate coverage reports"]
    end
    
    subgraph "Data Structures"
        Structs["Core data structures<br/>DBDefinition, VersionDefinitions"]
        Build["Build version handling<br/>Build, BuildRange"]
    end
    
    DBDefsDumper --> DBDefsLib
    DBDefsMerge --> DBDefsLib
    DBDefsValidator --> DBDefsLib
    DBDefsConverter --> DBDefsLib
    DBDefsTest --> DBDefsLib
    DBDefsCoverage --> DBDefsLib
    
    DBDefsLib --> Structs
    DBDefsLib --> Build
    
    PatternBuilder --> DBDefsDumper
```

Sources: [code/C#/DBDefsDumper/Program.cs:1-50](), [code/C#/DBDefsLib/DBDReader.cs:1-20](), [code/C#/DBDefsMerge/Program.cs:1-30]()

### Data Processing Pipeline

```mermaid
graph LR
    subgraph "Input Sources"
        WowExe["WoW Executable Files<br/>Wow.exe, WowClassic.exe"]
        ExistingDBD["Existing DBD Files<br/>definitions/*.dbd"]
    end
    
    subgraph "Pattern Matching"
        PatternBuilder["PatternBuilder<br/>Build-specific patterns"]
        DBDefsDumper["DBDefsDumper<br/>Extract via pattern matching"]
    end
    
    subgraph "Core Processing"
        DBDReader["DBDReader<br/>Parse DBD files"]
        DBDWriter["DBDWriter<br/>Generate DBD files"]
        Utils["Utils<br/>NormalizeColumn, ParseBuild"]
    end
    
    subgraph "Output Formats"
        DBDFiles["DBD Files<br/>.dbd format"]
        JSONFiles["JSON Schema<br/>.json format"]
        XMLFiles["XML Schema<br/>.xml format"]
        DBMLFiles["DBML Schema<br/>.dbml format"]
    end
    
    WowExe --> PatternBuilder
    PatternBuilder --> DBDefsDumper
    DBDefsDumper --> DBDFiles
    
    ExistingDBD --> DBDReader
    DBDReader --> DBDWriter
    DBDWriter --> DBDFiles
    
    DBDReader --> JSONFiles
    DBDReader --> XMLFiles  
    DBDReader --> DBMLFiles
    
    Utils --> DBDReader
    Utils --> DBDWriter
```

Sources: [code/C#/DBDefsDumper/PatternBuilder.cs:47-77](), [code/C#/DBDefsLib/DBDReader.cs:11-18](), [code/C#/DBDefsConverter/Program.cs:106-132]()

## DBDefsDumper - Pattern-Based Extraction

`DBDefsDumper` is the primary tool for extracting database definitions from World of Warcraft executable files using sophisticated pattern matching techniques.

### Pattern Matching System

The dumper uses version-specific patterns defined in `PatternBuilder` to locate database metadata structures within game executables. Each pattern corresponds to specific build ranges and defines the memory layout of database metadata.

```mermaid
graph TD
    subgraph "Pattern Definition"
        PatternBuilder["PatternBuilder<br/>Define build-specific patterns"]
        VersionRange["VersionRange<br/>Build compatibility ranges"]
        Pattern["Pattern<br/>Memory layout templates"]
    end
    
    subgraph "Extraction Process"
        BinaryScanning["Binary Scanning<br/>Search for pattern matches"]
        MetadataExtraction["Metadata Extraction<br/>Read DBMeta structures"]
        ValidationChecks["Validation Checks<br/>Sanity check extracted data"]
    end
    
    subgraph "Output Generation"
        DBDGeneration["DBD Generation<br/>Create .dbd files"]
        ManifestGeneration["Manifest Generation<br/>Create manifest.json"]
    end
    
    PatternBuilder --> VersionRange
    PatternBuilder --> Pattern
    Pattern --> BinaryScanning
    BinaryScanning --> MetadataExtraction
    MetadataExtraction --> ValidationChecks
    ValidationChecks --> DBDGeneration
    ValidationChecks --> ManifestGeneration
```

The pattern system supports multiple WoW versions simultaneously, with each pattern containing:
- `Pointer` references for memory addresses
- `FieldReference` counts for array sizes
- `Hash` values for table and layout identification
- `Boolean` flags for table properties

Sources: [code/C#/DBDefsDumper/PatternBuilder.cs:47-107](), [code/C#/DBDefsDumper/Pattern.cs:33-152](), [code/C#/DBDefsDumper/Program.cs:257-450]()

### Build Detection and Validation

The dumper automatically detects build versions from executables using multiple fallback patterns and performs extensive validation on extracted metadata:

| Validation Check | Purpose | File Reference |
|------------------|---------|----------------|
| FileDataID range | Ensure valid FDID values (53183 to 6363366*4) | [Program.cs:296-304]() |
| Record size validation | Verify non-zero record sizes | [Program.cs:306-314]() |
| Pointer validation | Check memory addresses within file bounds | [Program.cs:316-333]() |
| Field count limits | Prevent extraction of corrupted data (>5000 fields) | [Program.cs:363-372]() |

Sources: [code/C#/DBDefsDumper/Program.cs:49-247](), [code/C#/DBDefsDumper/Program.cs:295-447]()

## DBDefsLib - Core Library Infrastructure

`DBDefsLib` provides the foundational classes and methods for working with DBD files, serving as the backbone for all other tools in the ecosystem.

### Core Data Structures

```mermaid
classDiagram
    class DBDefinition {
        +columnDefinitions: Dictionary~string, ColumnDefinition~
        +versionDefinitions: VersionDefinitions[]
    }
    
    class ColumnDefinition {
        +type: string
        +foreignTable: string
        +foreignColumn: string
        +verified: bool
        +comment: string
    }
    
    class VersionDefinitions {
        +builds: Build[]
        +buildRanges: BuildRange[]
        +layoutHashes: string[]
        +comment: string
        +definitions: Definition[]
    }
    
    class Definition {
        +size: int
        +arrLength: int
        +name: string
        +isID: bool
        +isRelation: bool
        +isNonInline: bool
        +isSigned: bool
        +comment: string
    }
    
    class Build {
        +expansion: short
        +major: short  
        +minor: short
        +build: uint
        +ToString(): string
        +CompareTo(object): int
    }
    
    class BuildRange {
        +minBuild: Build
        +maxBuild: Build
        +Contains(Build): bool
        +Union(BuildRange): bool
    }
    
    DBDefinition --> ColumnDefinition
    DBDefinition --> VersionDefinitions
    VersionDefinitions --> Definition
    VersionDefinitions --> Build
    VersionDefinitions --> BuildRange
```

Sources: [code/C#/DBDefsLib/Structs.cs:16-51](), [code/C#/DBDefsLib/Build.cs:5-178](), [code/C#/DBDefsLib/BuildRange.cs:5-199]()

### DBD File Processing

The library provides `DBDReader` and `DBDWriter` classes for parsing and generating DBD files with comprehensive validation and formatting capabilities.

```mermaid
graph TB
    subgraph "Reading Process"
        StreamInput["Stream/File Input<br/>.dbd files"]
        ParseColumns["Parse COLUMNS section<br/>Extract type and foreign key info"]
        ParseVersions["Parse version definitions<br/>BUILD, LAYOUT, COMMENT blocks"]
        ValidateStructure["Validate structure<br/>Check consistency and references"]
    end
    
    subgraph "Writing Process"  
        SortDefinitions["Sort definitions<br/>Order by build/layout"]
        WriteColumns["Write COLUMNS section<br/>Normalize column names"]
        WriteVersions["Write version definitions<br/>Group builds by major version"]
        FormatOutput["Format output<br/>Apply consistent formatting"]
    end
    
    StreamInput --> ParseColumns
    ParseColumns --> ParseVersions
    ParseVersions --> ValidateStructure
    
    ValidateStructure --> SortDefinitions
    SortDefinitions --> WriteColumns
    WriteColumns --> WriteVersions
    WriteVersions --> FormatOutput
```

Key features of the DBD processing system:
- **Column Normalization**: Automatic casing fixes and ID/WMO capitalization via `Utils.NormalizeColumn`
- **Build Sorting**: Intelligent grouping of builds by major version for cleaner output
- **Validation**: Optional deep validation including foreign key checking and duplicate detection
- **Format Compliance**: Ensures consistent formatting with Unix line endings and proper spacing

Sources: [code/C#/DBDefsLib/DBDReader.cs:23-443](), [code/C#/DBDefsLib/DBDWriter.cs:10-254](), [code/C#/DBDefsLib/Utils.cs:62-102]()

## Specialized Tools

### DBDefsMerge - Definition Set Merging

`DBDefsMerge` handles the complex task of combining database definitions from different builds while preserving data integrity and resolving conflicts.

```mermaid
graph TD
    subgraph "Input Processing"
        FirstDir["First Directory<br/>Base definitions"]
        SecondDir["Second Directory<br/>New definitions"]
        ReadDefinitions["Read all DBD files<br/>Parse using DBDReader"]
    end
    
    subgraph "Merge Logic"
        CompareColumns["Compare column definitions<br/>Handle type/name differences"]
        MergeVersions["Merge version definitions<br/>Combine builds and layouts"]
        ResolveConflicts["Resolve conflicts<br/>Apply precedence rules"]
    end
    
    subgraph "Output Generation"
        CleanupUnused["Remove unused columns<br/>Clean orphaned definitions"]
        WriteOutput["Write merged files<br/>Apply sorting and formatting"]
    end
    
    FirstDir --> ReadDefinitions
    SecondDir --> ReadDefinitions
    ReadDefinitions --> CompareColumns
    CompareColumns --> MergeVersions
    MergeVersions --> ResolveConflicts
    ResolveConflicts --> CleanupUnused
    CleanupUnused --> WriteOutput
```

The merge process handles several conflict types:
- **Type Conflicts**: Automatic resolution between `uint`/`int` types, manual intervention for others
- **Name Conflicts**: Case-insensitive matching with automatic casing fixes via `Utils.NormalizeColumn`
- **Version Consolidation**: Merging identical definitions with different build lists
- **Comment Merging**: Preservation of non-conflicting comments from both sources

Sources: [code/C#/DBDefsMerge/Program.cs:46-366](), [code/C#/DBDefsMerge/Program.cs:55-192]()

### DBDefsValidator - Quality Assurance

`DBDefsValidator` performs comprehensive validation of DBD files including syntax checking, foreign key validation, and cross-referencing with raw game data.

| Validation Type | Description | Error Handling |
|-----------------|-------------|----------------|
| Syntax Validation | Parse errors, missing sections | Immediate failure with detailed error |
| Foreign Key Validation | Check FK table/column existence | Warning with error list |
| Build Conflict Detection | Overlapping build ranges | Exception with conflict details |
| Raw Data Comparison | Compare with WoWDBDefsRaw repo | Error list for mismatches |

Sources: [code/C#/DBDefsValidator/Program.cs:41-188](), [code/C#/DBDefsValidator/Program.cs:70-96]()

### DBDefsConverter - Multi-Format Export

`DBDefsConverter` transforms DBD files into various output formats for different use cases:

```mermaid
graph LR
    subgraph "Input"
        DBDFiles["DBD Files<br/>.dbd format"]
    end
    
    subgraph "Export Formats"
        JSONExport["JSON Export<br/>Newtonsoft.Json serialization"]
        XMLExport["XML Export<br/>Custom XML serialization"]
        DBMLExport["DBML Export<br/>Database markup language"]
        BDBDExport["BDBD Export<br/>Binary DBD format"]
    end
    
    subgraph "Processing Options"
        BuildSpecific["Build-Specific Export<br/>Single build extraction"]
        BulkExport["Bulk Export<br/>All files in directory"]
        ManifestIntegration["Manifest Integration<br/>Include FileDataIDs"]
    end
    
    DBDFiles --> JSONExport
    DBDFiles --> XMLExport
    DBDFiles --> DBMLExport
    DBDFiles --> BDBDExport
    
    BuildSpecific --> DBMLExport
    BulkExport --> JSONExport
    BulkExport --> XMLExport
    ManifestIntegration --> BDBDExport
```

The converter supports:
- **JSON Export**: Direct serialization using Newtonsoft.Json with null value handling
- **XML Export**: Custom serialization with proper element naming and structure
- **DBML Export**: Database diagram generation for specific builds with relationship mapping
- **BDBD Export**: Binary format with FileDataID integration from manifest.json

Sources: [code/C#/DBDefsConverter/Program.cs:106-267](), [code/C#/DBDefsConverter/DBDXMLSerializer.cs:32-61](), [code/C#/DBDefsConverter/DBDDBMLSerializer.cs:134-219]()

## Integration Points

The core tooling system integrates with several external components:

| Integration Point | Purpose | Implementation |
|------------------|---------|----------------|
| GitHub Actions | Automated extraction and validation | Workflow triggers for DBDefsDumper |
| manifest.json | FileDataID tracking | Read by DBDefsConverter for BDBD export |
| WoWDBDefsRaw | Raw data validation | Cross-reference by DBDefsValidator |
| Game Executables | Source data extraction | Pattern matching by DBDefsDumper |

The tooling maintains backward compatibility across multiple WoW expansions while providing extensible patterns for future game versions. The modular design allows each tool to be used independently or as part of automated workflows.

Sources: [code/C#/DBDefsDumper/PatternBuilder.cs:47-448](), [code/C#/DBDefsConverter/Program.cs:235-251](), [code/C#/DBDefsValidator/Program.cs:98-172]()

---

# Page: DBDefsDumper

# DBDefsDumper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code/C#/DBDefsDumper/DBMeta.cs](code/C#/DBDefsDumper/DBMeta.cs)
- [code/C#/DBDefsDumper/Pattern.cs](code/C#/DBDefsDumper/Pattern.cs)
- [code/C#/DBDefsDumper/PatternBuilder.cs](code/C#/DBDefsDumper/PatternBuilder.cs)
- [code/C#/DBDefsDumper/Program.cs](code/C#/DBDefsDumper/Program.cs)

</details>



DBDefsDumper is a C# command-line tool that extracts database schema definitions from World of Warcraft executable files using pattern matching techniques. It analyzes the in-memory database metadata structures within WoW binaries to generate human-readable `.dbd` (Database Definition) files and associated manifest files.

This document covers the pattern matching system, build detection mechanisms, and schema extraction processes. For information about the generated `.dbd` file format, see [DBD File Format](#4). For details about the core library used for processing these files, see [DBDefsLib](#3.2).

## Architecture Overview

DBDefsDumper operates as a binary analysis tool that scans WoW executables for specific byte patterns corresponding to database metadata structures. The tool maintains version-specific patterns to handle the evolution of WoW's internal database format across different game builds.

### High-Level Data Flow

```mermaid
graph TD
    WowExe["WoW Executable"] --> BuildDetection["Build Detection"]
    BuildDetection --> PatternSelection["Pattern Selection"]
    PatternSelection --> PatternMatching["Pattern Matching"]
    PatternMatching --> MetadataExtraction["DBMeta Extraction"]
    MetadataExtraction --> FieldAnalysis["Field Analysis"]
    FieldAnalysis --> DBDGeneration["DBD File Generation"]
    FieldAnalysis --> ManifestGeneration["Manifest Generation"]
    
    BuildDetection --> BuildPattern1["Build ????? (?????) ("]
    BuildDetection --> BuildPattern2["Build ????? (??????) ("]
    BuildDetection --> VersionPattern["<Version>"]
    BuildDetection --> RenderPattern["RenderService ?????"]
    
    PatternSelection --> PatternBuilder["PatternBuilder"]
    PatternBuilder --> Pattern701["7.0.1 Pattern"]
    PatternBuilder --> Pattern801["8.0.1 Pattern"]
    PatternBuilder --> Pattern1010["10.1.0 Pattern"]
    PatternBuilder --> Pattern1100["11.0.0 Pattern"]
    
    MetadataExtraction --> DBMeta["DBMeta Structure"]
    DBMeta --> FieldOffsets["Field Offsets"]
    DBMeta --> FieldTypes["Field Types"]
    DBMeta --> FieldFlags["Field Flags"]
    DBMeta --> TableHash["Table Hash"]
    DBMeta --> LayoutHash["Layout Hash"]
```

Sources: [code/C#/DBDefsDumper/Program.cs:15-769](), [code/C#/DBDefsDumper/PatternBuilder.cs:1-448]()

### Core Components

```mermaid
graph LR
    subgraph "Entry Point"
        Program["Program.Main()"]
    end
    
    subgraph "Pattern System"
        PatternBuilder["PatternBuilder"]
        Pattern["Pattern"]
        VersionRange["VersionRange"]
        Name["Name Constants"]
    end
    
    subgraph "Data Structures"
        DBMeta["DBMeta"]
        ManifestEntry["ManifestEntry"]
    end
    
    subgraph "Utilities"
        EXEParsing["EXEParsing.GenerateMap()"]
        BinaryReaderExt["BinaryReader Extensions"]
        Search["Search Algorithm"]
    end
    
    Program --> PatternBuilder
    Program --> DBMeta
    Program --> ManifestEntry
    Program --> EXEParsing
    Program --> Search
    
    PatternBuilder --> Pattern
    Pattern --> VersionRange
    Pattern --> Name
    
    Program --> BinaryReaderExt
```

Sources: [code/C#/DBDefsDumper/Program.cs:13-15](), [code/C#/DBDefsDumper/PatternBuilder.cs:5-10](), [code/C#/DBDefsDumper/Pattern.cs:33-59](), [code/C#/DBDefsDumper/DBMeta.cs:3-46]()

## Pattern Matching System

The pattern matching system is the core of DBDefsDumper's functionality. It uses predefined byte patterns to locate database metadata structures within WoW executables across different game versions.

### Pattern Definition Architecture

```mermaid
graph TD
    PatternBuilder --> MultiplePatterns["Multiple Pattern Definitions"]
    
    MultiplePatterns --> Pattern1100["Pattern: 11.0.0"]
    MultiplePatterns --> Pattern1010["Pattern: 10.1.0"]
    MultiplePatterns --> Pattern801["Pattern: 8.0.1"]
    MultiplePatterns --> Pattern735["Pattern: 7.3.5"]
    MultiplePatterns --> Pattern601["Pattern: 6.0.1"]
    
    Pattern1100 --> VR1100["VersionRange"]
    Pattern1010 --> VR1010["VersionRange"]
    Pattern801 --> VR801["VersionRange"]
    
    VR1100 --> Builds1100["11.0.0, 11.0.2, 11.0.5, 11.1.0..."]
    VR1010 --> Builds1010["10.1.0, 10.1.5, 10.2.0..."]
    VR801 --> Builds801["8.0.1, 8.1.0, 8.2.0, 9.0.1..."]
    
    Pattern1100 --> Fields1100["DB_NAME, FDID, NUM_FIELD_IN_FILE, SPARSE_TABLE..."]
    Pattern1010 --> Fields1010["DB_NAME, FDID, NUM_FIELD_IN_FILE, SPARSE_TABLE..."]
    Pattern801 --> Fields801["DB_NAME, FDID, NUM_FIELD_IN_FILE, SPARSE_TABLE..."]
```

Sources: [code/C#/DBDefsDumper/PatternBuilder.cs:47-107](), [code/C#/DBDefsDumper/Pattern.cs:6-31]()

### Pattern Structure Components

Each pattern defines the memory layout of database metadata structures using specific field types:

| Field Type | Method | Description |
|------------|--------|-------------|
| `Pointer` | `Pattern.Pointer(Name)` | 8-byte aligned pointer with validation |
| `FileDataID` | `Pattern.FileDataID(Name)` | 4-byte file data identifier |
| `FieldReference` | `Pattern.FieldReference(Name)` | 4-byte field count or index |
| `Boolean` | `Pattern.Boolean(Name)` | 1-byte boolean flag |
| `Hash` | `Pattern.Hash(Name)` | 4-byte hash value |
| `Uint8` | `Pattern.Uint8(Name)` | 1-byte unsigned integer |

Sources: [code/C#/DBDefsDumper/Pattern.cs:87-151]()

### Build Version Detection

The tool employs multiple fallback strategies to detect the WoW build version:

```mermaid
graph TD
    StartScan["Start Executable Scan"] --> Pattern1["Build ????? (?????) ("]
    Pattern1 --> Found1{Found?}
    Found1 -->|Yes| ExtractBuild1["Extract 5-digit build + 5-digit patch"]
    Found1 -->|No| Pattern2["Build ????? (??????) ("]
    
    Pattern2 --> Found2{Found?}
    Found2 -->|Yes| ExtractBuild2["Extract 5-digit build + 6-digit patch"]
    Found2 -->|No| Pattern3["<Version>"]
    
    Pattern3 --> Found3{Found?}
    Found3 -->|Yes| ExtractVersion["Extract full version string"]
    Found3 -->|No| Pattern4["RenderService ?????"]
    
    Pattern4 --> Found4{Found?}
    Found4 -->|Yes| ExtractRender["Extract 5-digit build"]
    Found4 -->|No| ManualInput["Prompt user for build"]
    
    ExtractBuild1 --> ValidateBuild["Validate Build Format"]
    ExtractBuild2 --> ValidateBuild
    ExtractVersion --> ValidateBuild
    ExtractRender --> ValidateBuild
    ManualInput --> ValidateBuild
```

Sources: [code/C#/DBDefsDumper/Program.cs:49-241]()

## Database Metadata Extraction

Once patterns are matched, DBDefsDumper extracts comprehensive metadata about each database table found in the executable.

### DBMeta Structure

The `DBMeta` structure contains all extracted information about a database table:

```mermaid
graph LR
    subgraph "Table Identity"
        nameOffset["nameOffset"]
        fileDataID["fileDataID"]
        table_hash["table_hash"]
        layout_hash["layout_hash"]
        siblingTableHash["siblingTableHash"]
    end
    
    subgraph "Field Structure"
        num_fields["num_fields"]
        num_fields_in_file["num_fields_in_file"]
        record_size["record_size"]
        id_column["id_column"]
        sparseTable["sparseTable"]
    end
    
    subgraph "Field Arrays"
        field_offsets_offs["field_offsets_offs"]
        field_sizes_offs["field_sizes_offs"]
        field_types_offs["field_types_offs"]
        field_flags_offs["field_flags_offs"]
        field_sizes_in_file_offs["field_sizes_in_file_offs"]
        field_types_in_file_offs["field_types_in_file_offs"]
        field_flags_in_file_offs["field_flags_in_file_offs"]
    end
    
    subgraph "Relationships"
        has_relation["has_relation"]
        relation_col["relation_col"]
        relation_col_in_file["relation_col_in_file"]
    end
```

Sources: [code/C#/DBDefsDumper/DBMeta.cs:3-46]()

### Field Type System

DBDefsDumper maps internal field types to `.dbd` type specifications:

```mermaid
graph TD
    FieldType["Field Type + Flags"] --> TypeMapping["TypeToT()"]
    
    TypeMapping --> Type0["Type 0: Integer"]
    TypeMapping --> Type1["Type 1: Long"]
    TypeMapping --> Type2["Type 2: String"]
    TypeMapping --> Type3["Type 3: Float"]
    TypeMapping --> Type4["Type 4: Byte"]
    TypeMapping --> Type5["Type 5: Short"]
    
    Type0 --> Int32["int<32> or uint<32>"]
    Type1 --> Int64["int<64> or uint<64>"]
    Type2 --> String["string or locstring"]
    Type3 --> Float["float"]
    Type4 --> Int8["int<8> or uint<8>"]
    Type5 --> Int16["int<16> or uint<16>"]
    
    Flags["FieldFlags"] --> UnsignedFlag["f_unsigned"]
    Flags --> LocalizedFlag["f_localized"]
    Flags --> CompressedFlag["f_maybe_compressed"]
    Flags --> FKFlag["f_maybe_fk"]
    
    UnsignedFlag --> Int32
    LocalizedFlag --> String
```

Sources: [code/C#/DBDefsDumper/Program.cs:992-1083]()

## DBD File Generation

The extraction process culminates in generating `.dbd` files that define database schemas in a human-readable format.

### DBD Generation Process

```mermaid
graph TD
    DBMeta["DBMeta Structure"] --> ValidateOffsets["Validate Field Offsets"]
    ValidateOffsets --> ReadFieldArrays["Read Field Arrays"]
    
    ReadFieldArrays --> FieldSizes["field_sizes"]
    ReadFieldArrays --> FieldTypes["field_types"]
    ReadFieldArrays --> FieldFlags["field_flags"]
    ReadFieldArrays --> FieldSizesInFile["field_sizes_in_file"]
    ReadFieldArrays --> FieldTypesInFile["field_types_in_file"]
    ReadFieldArrays --> FieldFlagsInFile["field_flags_in_file"]
    ReadFieldArrays --> FieldNamesInFile["field_names_in_file"]
    
    FieldSizes --> GenerateColumns["Generate Column Definitions"]
    FieldTypes --> GenerateColumns
    FieldFlags --> GenerateColumns
    FieldNamesInFile --> GenerateColumns
    
    GenerateColumns --> WriteHeader["Write COLUMNS Section"]
    WriteHeader --> WriteLayout["Write LAYOUT Hash"]
    WriteLayout --> WriteBuild["Write BUILD Version"]
    WriteBuild --> WriteComments["Write COMMENT (if sparse)"]
    WriteComments --> WriteFieldDefs["Write Field Definitions"]
    WriteFieldDefs --> WriteRelations["Write Relation Fields"]
    
    WriteRelations --> DBDFile[".dbd File"]
```

Sources: [code/C#/DBDefsDumper/Program.cs:481-735]()

### Field Definition Generation

```mermaid
graph LR
    subgraph "Column Name Generation"
        FieldNamesInFile --> CleanRealName["CleanRealName()"]
        NoFieldNames --> GenerateName["GenerateName()"]
        CleanRealName --> ColumnName["Final Column Name"]
        GenerateName --> ColumnName
    end
    
    subgraph "Type Resolution"
        FieldType["Field Type"] --> TypeToT["TypeToT()"]
        FieldFlags["Field Flags"] --> TypeToT
        TypeToT --> DBDType["DBD Type (int, string, float, etc.)"]
    end
    
    subgraph "Special Annotations"
        IDColumn["id_column"] --> IDAnnotation["$id$"]
        RelationColumn["relation_col"] --> RelationAnnotation["$relation$"]
        NonInlineField --> NonInlineAnnotation["$noninline$"]
    end
    
    ColumnName --> FieldDefinition["Field Definition Line"]
    DBDType --> FieldDefinition
    IDAnnotation --> FieldDefinition
    RelationAnnotation --> FieldDefinition
    NonInlineAnnotation --> FieldDefinition
```

Sources: [code/C#/DBDefsDumper/Program.cs:524-729](), [code/C#/DBDefsDumper/Program.cs:839-855]()

## Manifest Generation

DBDefsDumper generates manifest files containing metadata about all extracted database definitions.

### Manifest Structure

```mermaid
graph TD
    ManifestGeneration["Manifest Generation"] --> CreateEntries["Create ManifestEntry[]"]
    
    CreateEntries --> TableName["tableName"]
    CreateEntries --> TableHash["tableHash"]
    CreateEntries --> DBCFileDataID["dbcFileDataID"]
    CreateEntries --> DB2FileDataID["db2FileDataID"]
    
    TableName --> ExtractedName["From DBMeta.nameOffset"]
    TableHash --> ComputedHash["MakeTableHash() or DBMeta.table_hash"]
    DB2FileDataID --> ExtractedFDID["From DBMeta.fileDataID"]
    
    CreateEntries --> SortEntries["Sort by tableName"]
    SortEntries --> SerializeJSON["JsonSerializer.Serialize()"]
    SerializeJSON --> ManifestFile["build.json"]
```

Sources: [code/C#/DBDefsDumper/Program.cs:737-765](), [code/C#/DBDefsDumper/Program.cs:795-805]()

### Table Hash Calculation

The tool includes a hash function for generating table identifiers:

```mermaid
graph LR
    TableName["Table Name"] --> ToUpper["ToUpper()"]
    ToUpper --> HashFunction["MakeTableHash()"]
    
    HashFunction --> InitValues["v = 0x7fed7fed, x = 0xeeeeeeee"]
    InitValues --> IterateChars["For each character"]
    IterateChars --> UpdateValues["v += x, v ^= s_hashtable[...], x = x * 33 + v + c + 3"]
    UpdateValues --> ReturnHash["Return v"]
    
    HashTable["Static s_hashtable[16]"] --> HashFunction
```

Sources: [code/C#/DBDefsDumper/Program.cs:771-793]()

## Usage and Command Line Interface

DBDefsDumper accepts the following command-line arguments:

| Argument | Required | Description |
|----------|----------|-------------|
| `file` | Yes | Path to WoW executable file |
| `outdir` | Yes | Output directory for generated files |
| `build` | No | Build version in `x.x.x.build` format |
| `pattern` | No | Pattern name to force usage |

### Execution Flow

```mermaid
graph TD
    Start["Program Start"] --> ValidateArgs["Validate Arguments"]
    ValidateArgs --> LoadFile["Load Executable with MemoryMappedFile"]
    LoadFile --> GenerateMap["EXEParsing.GenerateMap()"]
    GenerateMap --> DetectBuild["Build Detection"]
    DetectBuild --> SelectPattern["Pattern Selection"]
    SelectPattern --> ScanFile["Scan File for Patterns"]
    ScanFile --> ExtractMetas["Extract DBMeta Structures"]
    ExtractMetas --> ValidateMetas["Validate Extracted Data"]
    ValidateMetas --> GenerateDBDs["Generate .dbd Files"]
    GenerateDBDs --> GenerateManifest["Generate Manifest"]
    GenerateManifest --> Exit["Exit"]
```

Sources: [code/C#/DBDefsDumper/Program.cs:15-19](), [code/C#/DBDefsDumper/Program.cs:27-29]()

---

# Page: DBDefsLib

# DBDefsLib

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code/C#/DBDefsConverter/DBDDBMLSerializer.cs](code/C#/DBDefsConverter/DBDDBMLSerializer.cs)
- [code/C#/DBDefsConverter/DBDXMLSerializer.cs](code/C#/DBDefsConverter/DBDXMLSerializer.cs)
- [code/C#/DBDefsConverter/Program.cs](code/C#/DBDefsConverter/Program.cs)
- [code/C#/DBDefsCoverage/Program.cs](code/C#/DBDefsCoverage/Program.cs)
- [code/C#/DBDefsLib/Build.cs](code/C#/DBDefsLib/Build.cs)
- [code/C#/DBDefsLib/BuildRange.cs](code/C#/DBDefsLib/BuildRange.cs)
- [code/C#/DBDefsLib/DBDReader.cs](code/C#/DBDefsLib/DBDReader.cs)
- [code/C#/DBDefsLib/DBDWriter.cs](code/C#/DBDefsLib/DBDWriter.cs)
- [code/C#/DBDefsLib/Structs.cs](code/C#/DBDefsLib/Structs.cs)
- [code/C#/DBDefsLib/Utils.cs](code/C#/DBDefsLib/Utils.cs)
- [code/C#/DBDefsMerge/Program.cs](code/C#/DBDefsMerge/Program.cs)
- [code/C#/DBDefsTest/Program.cs](code/C#/DBDefsTest/Program.cs)
- [code/C#/DBDefsTest/Structs/DBC.cs](code/C#/DBDefsTest/Structs/DBC.cs)
- [code/C#/DBDefsValidator/Program.cs](code/C#/DBDefsValidator/Program.cs)

</details>



DBDefsLib is the core C# library that provides functionality for reading, writing, validating, and manipulating DBD (Database Definition) files. It serves as the foundation for all other tools in the WoWDBDefs ecosystem, providing essential data structures and operations for working with World of Warcraft database schema definitions.

For information about extracting DBD files from game executables, see [DBDefsDumper](#3.1). For details about the DBD file format specification, see [DBD File Format](#4).

## Core Architecture

DBDefsLib is organized around several key components that work together to provide a complete DBD manipulation system:

```mermaid
graph TB
    subgraph "Public API"
        DBDReader["DBDReader<br/>Read .dbd files"]
        DBDWriter["DBDWriter<br/>Write .dbd files"]
        Utils["Utils<br/>Helper functions"]
    end
    
    subgraph "Core Data Structures"
        DBDefinition["DBDefinition<br/>Complete definition"]
        ColumnDefinition["ColumnDefinition<br/>Column metadata"]
        VersionDefinitions["VersionDefinitions<br/>Version-specific layout"]
        Definition["Definition<br/>Column instance"]
    end
    
    subgraph "Version Management"
        Build["Build<br/>WoW build numbers"]
        BuildRange["BuildRange<br/>Build ranges"]
    end
    
    DBDReader --> DBDefinition
    DBDWriter --> DBDefinition
    DBDefinition --> ColumnDefinition
    DBDefinition --> VersionDefinitions
    VersionDefinitions --> Definition
    VersionDefinitions --> Build
    VersionDefinitions --> BuildRange
    Utils --> Build
    Utils --> VersionDefinitions
```

Sources: [code/C#/DBDefsLib/DBDReader.cs:1-457](), [code/C#/DBDefsLib/DBDWriter.cs:1-254](), [code/C#/DBDefsLib/Structs.cs:1-52]()

## DBD Reading Operations

The `DBDReader` class provides the primary interface for loading DBD files into memory. It parses the custom DBD file format and constructs the appropriate data structures:

```mermaid
graph LR
    subgraph "Input Sources"
        DBDFile["filename.dbd"]
        Stream["Stream object"]
    end
    
    subgraph "DBDReader Processing" 
        ParseColumns["Parse COLUMNS section"]
        ParseVersions["Parse version definitions"]
        Validation["Optional validation"]
    end
    
    subgraph "Output Structure"
        DBDefinition["DBDefinition object"]
    end
    
    DBDFile --> DBDReader
    Stream --> DBDReader
    DBDReader --> ParseColumns
    ParseColumns --> ParseVersions
    ParseVersions --> Validation
    Validation --> DBDefinition
```

The reader supports two main entry points:
- `Read(string file, bool validate = false)` - Read from file path
- `Read(Stream stream, bool validate = false)` - Read from stream

The parsing process handles:
- Column type validation (`int`, `float`, `string`, `locstring`)
- Foreign key relationship parsing (`<table::column>` syntax)
- Column verification status (`?` suffix for unverified columns)
- Build and layout hash specifications
- Column annotations (`$id$`, `$noninline$`, `$relation$`)

Sources: [code/C#/DBDefsLib/DBDReader.cs:11-455]()

## DBD Writing Operations

The `DBDWriter` class handles serialization of `DBDefinition` objects back to the DBD file format:

```mermaid
graph TB
    subgraph "DBDWriter Components"
        SortVersions["Sort version definitions"]
        WriteColumns["Write COLUMNS section"]
        WriteVersions["Write version definitions"]
        WriteBuilds["Write BUILD lines"]
        WriteLayouts["Write LAYOUT lines"]
    end
    
    subgraph "Output Formatting"
        NormalizeColumns["Normalize column names"]
        FormatForeignKeys["Format foreign key syntax"]
        GroupBuilds["Group builds by major version"]
    end
    
    DBDefinition --> SortVersions
    SortVersions --> WriteColumns
    WriteColumns --> WriteVersions
    WriteVersions --> WriteBuilds
    WriteBuilds --> WriteLayouts
    WriteLayouts --> NormalizeColumns
    NormalizeColumns --> FormatForeignKeys
    FormatForeignKeys --> GroupBuilds
```

Key features:
- Optional sorting of version definitions by build order
- Automatic column name normalization using `Utils.NormalizeColumn`
- Proper `locstring` suffix handling (`_lang` appended)
- Build grouping by major version for cleaner output
- Foreign key formatting with proper escaping

Sources: [code/C#/DBDefsLib/DBDWriter.cs:10-254]()

## Core Data Structures

The library defines several interconnected structures that represent different aspects of database definitions:

| Structure | Purpose | Key Fields |
|-----------|---------|------------|
| `DBDefinition` | Root container | `columnDefinitions`, `versionDefinitions` |
| `ColumnDefinition` | Column metadata | `type`, `foreignTable`, `foreignColumn`, `verified`, `comment` |  
| `VersionDefinitions` | Version-specific layout | `builds`, `buildRanges`, `layoutHashes`, `definitions` |
| `Definition` | Column instance properties | `size`, `arrLength`, `name`, `isID`, `isRelation`, `isNonInline`, `isSigned` |

```mermaid
graph TB
    subgraph "DBDefinition Structure"
        DBDef["DBDefinition"]
        ColDefs["Dictionary&lt;string, ColumnDefinition&gt;<br/>columnDefinitions"]
        VerDefs["VersionDefinitions[]<br/>versionDefinitions"]
    end
    
    subgraph "VersionDefinitions Structure"
        Builds["Build[] builds"]
        BuildRanges["BuildRange[] buildRanges"] 
        LayoutHashes["string[] layoutHashes"]
        Definitions["Definition[] definitions"]
        Comment["string comment"]
    end
    
    subgraph "Definition Structure"
        Name["string name"]
        Size["int size"]
        ArrLength["int arrLength"]
        IsID["bool isID"]
        IsRelation["bool isRelation"]
        IsNonInline["bool isNonInline"]
        IsSigned["bool isSigned"]
    end
    
    DBDef --> ColDefs
    DBDef --> VerDefs
    VerDefs --> Builds
    VerDefs --> BuildRanges
    VerDefs --> LayoutHashes
    VerDefs --> Definitions
    VerDefs --> Comment
    Definitions --> Name
    Definitions --> Size
    Definitions --> ArrLength
    Definitions --> IsID
    Definitions --> IsRelation
    Definitions --> IsNonInline
    Definitions --> IsSigned
```

Sources: [code/C#/DBDefsLib/Structs.cs:5-52]()

## Version Management System

DBDefsLib provides sophisticated build and version management through `Build` and `BuildRange` classes:

### Build Representation

The `Build` class represents WoW build numbers in the format `expansion.major.minor.build`:

```mermaid
graph LR
    subgraph "Build Components"
        Expansion["short expansion"]
        Major["short major"] 
        Minor["short minor"]
        BuildNum["uint build"]
    end
    
    subgraph "Build Operations"
        Parse["Parse from string"]
        Compare["IComparable implementation"]
        Equality["Equality operators"]
        ToString["String formatting"]
    end
    
    Expansion --> Parse
    Major --> Parse
    Minor --> Parse
    BuildNum --> Parse
    Parse --> Compare
    Compare --> Equality
    Equality --> ToString
```

### BuildRange Operations

The `BuildRange` class handles version ranges with overlap detection and union operations:

```mermaid
graph TB
    subgraph "BuildRange Operations"
        Contains["Contains(Build) -> bool"]
        Union["Union(BuildRange) -> BuildRange"]
        CompareTo["CompareTo(object) -> int"]
        Equals["Equals(BuildRange) -> bool"]
    end
    
    subgraph "Range Validation"
        ExpansionCheck["Validate same expansion"]
        RangeOrder["Validate minBuild <= maxBuild"]
    end
    
    Contains --> ExpansionCheck
    Union --> Contains
    CompareTo --> RangeOrder
    Equals --> ExpansionCheck
```

Sources: [code/C#/DBDefsLib/Build.cs:5-178](), [code/C#/DBDefsLib/BuildRange.cs:5-199]()

## Utility Functions

The `Utils` class provides essential helper functions used throughout the ecosystem:

### Version Lookup Functions

```csharp
GetVersionDefinitionByBuild(DBDefinition definition, Build build, out VersionDefinitions? versionToUse)
GetVersionDefinitionByLayoutHash(DBDefinition definition, string layoutHash, out VersionDefinitions? versionToUse)
```

### Column Normalization

The `NormalizeColumn` function standardizes column naming conventions:
- Capitalizes specific terms like "ID" and "WMO"
- Handles special cases and filtering
- Ensures consistent casing for the first character

| Input | Output | Reason |
|-------|--------|--------|
| `itemId` | `ItemID` | ID capitalization |
| `wmoGroupId` | `WMOGroupID` | WMO + ID capitalization |
| `name_` | `Name` | Trailing underscore removal |

Sources: [code/C#/DBDefsLib/Utils.cs:9-133]()

## Integration Patterns

DBDefsLib is designed to be used by multiple tools in the WoWDBDefs ecosystem. Common usage patterns include:

### Reading and Validation Pattern
```mermaid
graph LR
    subgraph "DBDefsValidator Usage"
        ReadFile["reader.Read(file, true)"]
        ValidateFK["Validate foreign keys"]
        CheckBuilds["Check build conflicts"]
        CompareRaw["Compare with raw definitions"]
    end
    
    ReadFile --> ValidateFK
    ValidateFK --> CheckBuilds
    CheckBuilds --> CompareRaw
```

### Merge and Write Pattern
```mermaid
graph LR
    subgraph "DBDefsMerge Usage"
        ReadFirst["reader.Read(firstFile)"]
        ReadSecond["reader.Read(secondFile)"]
        MergeColumns["Merge column definitions"]
        MergeVersions["Merge version definitions"]
        WriteResult["writer.Save(merged, output)"]
    end
    
    ReadFirst --> MergeColumns
    ReadSecond --> MergeColumns
    MergeColumns --> MergeVersions
    MergeVersions --> WriteResult
```

### Conversion Pattern
```mermaid
graph LR
    subgraph "DBDefsConverter Usage"
        ReadDBD["reader.Read(dbdFile)"]
        ExtractSchema["Extract schema for build"]
        SerializeJSON["Serialize to JSON/XML"]
        SerializeDBML["Serialize to DBML"]
    end
    
    ReadDBD --> ExtractSchema
    ExtractSchema --> SerializeJSON
    ExtractSchema --> SerializeDBML
```

Sources: [code/C#/DBDefsValidator/Program.cs:44-66](), [code/C#/DBDefsMerge/Program.cs:41-52](), [code/C#/DBDefsConverter/Program.cs:114-131]()

---

# Page: DBD File Format

# DBD File Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [definitions/Cfg_Configs.dbd](definitions/Cfg_Configs.dbd)

</details>



This document provides comprehensive documentation of the DBD (Database Definition) file format used in the WoWDBDefs repository. DBD files are human-readable schema definitions that describe the structure of World of Warcraft's database files (DBC/DB2) across different game builds and versions.

For information about the tools that process these files, see [DBDefsLib](#3.2). For details on how these definitions are extracted from game executables, see [DBDefsDumper](#3.1).

## Overview

DBD files serve as the canonical schema definitions for World of Warcraft database files. Each DBD file corresponds to a specific database table (e.g., `Map.dbd`, `Item.dbd`) and contains multiple version definitions that describe how the table structure has evolved across different game builds.

The format is designed to be both human-readable for manual editing and machine-parseable for automated tooling. Every DBD file contains column definitions followed by one or more version-specific layout definitions.

Sources: [README.md:28-121]()

## File Structure

```mermaid
graph TD
    subgraph "DBD File Structure"
        A["COLUMNS Section"] --> B["Column Definition 1"]
        A --> C["Column Definition 2"]
        A --> D["Column Definition N"]
        
        E["Version Block 1"] --> F["BUILD/LAYOUT Header"]
        E --> G["Column Layout"]
        E --> H["Column Annotations"]
        
        I["Version Block 2"] --> J["BUILD/LAYOUT Header"]
        I --> K["Column Layout"]
        I --> L["Column Annotations"]
        
        M["Version Block N"] --> N["BUILD/LAYOUT Header"]
        M --> O["Column Layout"]
        M --> P["Column Annotations"]
    end
    
    A --> E
    E --> I
    I --> M
```

**DBD File Structure Components**

DBD files follow a strict two-part structure: a global column definitions section followed by version-specific layout blocks separated by empty lines.

Sources: [README.md:31-33](), [README.md:112-113]()

## Column Definitions

The `COLUMNS` section appears at the start of every DBD file and defines all possible columns that may appear in any version of the table. This ensures consistent naming across different game builds.

### Basic Column Types

| Type | Description | Example |
|------|-------------|---------|
| `int` | Integer values | `int ID` |
| `float` | Floating point values | `float MaxDamageReduction` |
| `string` | String values | `string Name` |
| `locstring` | Localized strings | `locstring Description` |

### Foreign Key Relationships

Foreign key columns reference other database tables using the syntax:
```
type<ForeignDB::ForeignCol> ColName
```

Example: `int<Map::ID> MapID` indicates this column references the `ID` column in the `Map` table.

### Column Modifiers

- **Unverified columns**: Append `?` to the column name (e.g., `ColName?`)
- **Comments**: Add `// Comment text` at the end of any column definition

Sources: [README.md:34-46]()

## Version Definitions

Each version block describes the table structure for specific game builds or layout hashes. Version blocks are separated by empty lines and contain header information followed by column layout specifications.

```mermaid
graph LR
    subgraph "Version Definition Components"
        A["BUILD"] --> B["Specific builds or ranges"]
        C["LAYOUT"] --> D["Layout hash identifiers"]
        E["COMMENT"] --> F["Human-readable notes"]
        G["Column Layout"] --> H["Column specifications with sizes/arrays"]
    end
    
    A --> G
    C --> G
    E --> G
```

**Version Header Types**

### BUILD Directive

The `BUILD` directive specifies which game builds use this table structure:

- **Single build**: `BUILD 0.9.1.3810`
- **Multiple builds**: `BUILD 0.7.0.3694, 0.7.1.3702, 0.7.6.3712`
- **Build ranges**: `BUILD 7.2.0.23436-7.2.0.23514`

### LAYOUT Directive

The `LAYOUT` directive specifies layout hashes for builds that use hash-based identification:
```
LAYOUT C618392F, 63AADD5F
```

### COMMENT Directive

Optional human-readable comments for version documentation:
```
COMMENT Added new customization fields for Shadowlands
```

Sources: [README.md:48-85]()

## Column Layout Specifications

Within version blocks, columns are specified with their data types, sizes, and array dimensions.

### Size Specifications

| Format | Description | Example |
|--------|-------------|---------|
| `ColName` | No size specified (strings, floats, non-inline IDs) | `Description` |
| `ColName<Size>` | Specific bit size (8, 16, 32, 64) | `ID<32>` |
| `ColName<uSize>` | Unsigned integer with size | `Flags<u16>` |
| `ColName[Length]` | Array with specified length | `Colors[3]` |
| `ColName<Size>[Length]` | Sized array | `Values<u8>[5]` |

### Column Comments

Add inline comments to any column specification:
```
ColName<32> // This is a primary identifier
```

Sources: [README.md:86-98]()

## Column Annotations

Column annotations use `$annotation$` syntax to specify special column properties within version definitions.

```mermaid
graph TD
    subgraph "Column Annotation System"
        A["$id$"] --> B["Primary Key Column"]
        C["$relation$"] --> D["Relationship Column"]
        E["$noninline$"] --> F["Non-inline Storage"]
        
        G["Combined Annotations"] --> H["$noninline,id$"]
        G --> I["$noninline,relation$"]
    end
```

**Annotation Types**

### Primary Key Annotation
- **Inline**: `$id$ColName<32>`
- **Non-inline**: `$noninline,id$ColName<32>`

### Relationship Annotation
- **Inline**: `$relation$ColName<32>`
- **Non-inline**: `$noninline,relation$ColName<32>`

### Non-inline Storage
The `$noninline$` annotation indicates the column is stored in a separate relationship table rather than inline with the main record data.

Sources: [README.md:99-110]()

## Schema Evolution Example

The following example demonstrates how the `Cfg_Configs` table has evolved across game versions:

```mermaid
timeline
    title Cfg_Configs Schema Evolution
    
    section Early Builds (0.10.0-0.11.0)
        Basic Structure : ID, RealmType, PlayerKillingAllowed
    
    section Classic Era (0.12.0-3.3.5)
        Added Roleplaying : ID, RealmType, PlayerKillingAllowed, Roleplaying
    
    section Cataclysm (4.0.0-4.3.4)
        Added Attack Speed : ID, RealmType, PlayerKillingAllowed, Roleplaying, PlayerAttackSpeedBase
    
    section Modern Era (7.3.5+)
        Non-inline IDs : $noninline,id$ID with optimized storage
        
    section Current (11.0.0+)
        Full Schema : All fields with type optimization and non-inline storage
```

The evolution shows how new fields are added while maintaining backward compatibility through versioned definitions.

Sources: [definitions/Cfg_Configs.dbd:1-157]()

## Processing Pipeline

```mermaid
graph LR
    subgraph "DBD Processing Flow"
        A["Raw DBD File"] --> B["DBDReader"]
        B --> C["Column Definitions"]
        B --> D["Version Blocks"]
        
        C --> E["Schema Validation"]
        D --> E
        
        E --> F["DBD Object Model"]
        F --> G["Code Generation"]
        F --> H["JSON/XML Export"]
        F --> I["Validation"]
    end
    
    subgraph "Output Formats"
        G --> J["C# Classes"]
        G --> K["Python Classes"]
        H --> L["JSON Schema"]
        H --> M["XML Schema"]
    end
```

**Processing Components**

The DBD format is processed by several key components in the codebase:

- **DBDReader**: Parses DBD files into object models
- **DBDWriter**: Generates DBD files from object models
- **DBDefsValidator**: Validates schema consistency
- **DBDefsConverter**: Exports to various formats

Sources: [README.md:8]()

## File Naming and Management

DBD files follow strict naming conventions and handling rules:

### Naming Convention
- **Filename format**: `{DBName}.dbd` where `DBName` is the exact DBC/DB2 name
- **Line endings**: Unix format (`\n`) only
- **Encoding**: UTF-8

### Version Separation
- Multiple version definitions are separated by empty lines
- Each version block is self-contained
- Version blocks are ordered chronologically when possible

### Manifest Integration
DBD files are indexed in `manifest.json` with metadata including:
- `tableHash`: Table hash identifier
- `tableName`: Human-readable table name
- `db2FileDataID`: FileData ID for DB2 files
- `dbcFileDataID`: FileData ID for DBC files

Sources: [README.md:17-27](), [README.md:111-113]()

## Validation Rules

The DBD format enforces several validation rules to ensure consistency:

1. **Column consistency**: All columns referenced in version blocks must be defined in the `COLUMNS` section
2. **Version uniqueness**: Each BUILD/LAYOUT combination should appear only once
3. **Syntax compliance**: All annotations, types, and sizes must follow the specified format
4. **Build ranges**: Ranges must be verified across all included builds

These rules are enforced by the validation tooling in the automated workflow system.

Sources: [README.md:77-78]()

---

# Page: Game Data Systems

# Game Data Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [definitions/Cfg_Languages.dbd](definitions/Cfg_Languages.dbd)
- [definitions/Cfg_Realms.dbd](definitions/Cfg_Realms.dbd)
- [definitions/Cfg_Regions.dbd](definitions/Cfg_Regions.dbd)
- [definitions/ChrClasses.dbd](definitions/ChrClasses.dbd)
- [definitions/ChrRaces.dbd](definitions/ChrRaces.dbd)
- [definitions/CurrencyTypes.dbd](definitions/CurrencyTypes.dbd)
- [definitions/Difficulty.dbd](definitions/Difficulty.dbd)
- [definitions/GameMode.dbd](definitions/GameMode.dbd)
- [definitions/GarrMission.dbd](definitions/GarrMission.dbd)
- [definitions/GarrMissionReward.dbd](definitions/GarrMissionReward.dbd)
- [definitions/Item.dbd](definitions/Item.dbd)
- [definitions/ItemSparse.dbd](definitions/ItemSparse.dbd)
- [definitions/LFGDungeons.dbd](definitions/LFGDungeons.dbd)
- [definitions/Locale.dbd](definitions/Locale.dbd)
- [definitions/Map.dbd](definitions/Map.dbd)
- [definitions/MapDifficulty.dbd](definitions/MapDifficulty.dbd)
- [definitions/MobileStrings.dbd](definitions/MobileStrings.dbd)
- [definitions/PlayerCondition.dbd](definitions/PlayerCondition.dbd)
- [definitions/QuestSort.dbd](definitions/QuestSort.dbd)
- [definitions/QuestV2.dbd](definitions/QuestV2.dbd)
- [definitions/SpellEffect.dbd](definitions/SpellEffect.dbd)
- [definitions/SpellTooltip.dbd](definitions/SpellTooltip.dbd)
- [definitions/Treasure.dbd](definitions/Treasure.dbd)
- [definitions/UiMap.dbd](definitions/UiMap.dbd)
- [definitions/UiTextureAtlasMember.dbd](definitions/UiTextureAtlasMember.dbd)
- [definitions/VW_MobileSpell.dbd](definitions/VW_MobileSpell.dbd)
- [definitions/Vignette.dbd](definitions/Vignette.dbd)

</details>



This document provides an overview of the major game data systems defined within the WoWDBDefs repository and their interconnections. These systems encompass the fundamental gameplay mechanics, world structure, character progression, and content scaling that power World of Warcraft. Each system is represented by one or more DBD (Database Definition) files that define the structure and relationships of game data.

For detailed information about specific subsystems, see [Character Systems](#5.1), [World & Navigation Systems](#5.2), [Item & Equipment Systems](#5.3), [Spell & Combat Systems](#5.4), [Content & Progression Systems](#5.5), [Content Scaling & Tuning](#5.6), [UI & Event Systems](#5.7), and [Environmental Systems](#5.8). For information about the underlying DBD file format and tooling, see [DBD File Format](#4) and [Core Tooling](#3).

## System Architecture Overview

The game data systems form a complex interconnected web where each system depends on and references others through foreign key relationships and shared data structures.

### Core System Dependencies

```mermaid
graph TD
    subgraph "Foundation Systems"
        Map["Map.dbd<br/>World Structure"]
        ChrRaces["ChrRaces.dbd<br/>Character Races"]
        ChrClasses["ChrClasses.dbd<br/>Character Classes"]
        PlayerCondition["PlayerCondition.dbd<br/>Conditional Logic"]
    end
    
    subgraph "Content Systems"
        Item["Item.dbd<br/>Basic Items"]
        ItemSparse["ItemSparse.dbd<br/>Item Properties"]
        SpellEffect["SpellEffect.dbd<br/>Spell Effects"]
        LFGDungeons["LFGDungeons.dbd<br/>Group Content"]
        Difficulty["Difficulty.dbd<br/>Content Scaling"]
    end
    
    subgraph "UI & Navigation"
        UiMap["UiMap.dbd<br/>Map Interface"]
        Vignette["Vignette.dbd<br/>Map Points"]
        CurrencyTypes["CurrencyTypes.dbd<br/>Currency System"]
    end
    
    Map --> UiMap
    Map --> LFGDungeons
    Map --> Vignette
    
    ChrRaces --> ChrClasses
    ChrClasses --> Item
    ChrClasses --> SpellEffect
    
    PlayerCondition --> Item
    PlayerCondition --> UiMap
    PlayerCondition --> Vignette
    PlayerCondition --> LFGDungeons
    
    Item --> ItemSparse
    Difficulty --> LFGDungeons
    
    CurrencyTypes --> PlayerCondition
```

Sources: [definitions/Map.dbd:1-58](), [definitions/ChrClasses.dbd:1-68](), [definitions/ChrRaces.dbd:1-85](), [definitions/PlayerCondition.dbd:1-150]()

### Data Flow and Reference Patterns

```mermaid
graph LR
    subgraph "ID Generation"
        AutoID["`$id$ID<32>`<br/>Primary Keys"]
        ForeignKeys["`<TableName::ID>`<br/>Foreign Key References"]
    end
    
    subgraph "Core Tables"
        MapTable["Map Table<br/>ID: 1-2000+"]
        ChrClassesTable["ChrClasses Table<br/>ID: 1-13"]
        ItemTable["Item Table<br/>ID: 1-200000+"]
        SpellTable["Spell Table<br/>ID: 1-400000+"]
    end
    
    subgraph "Dependent Tables"
        UiMapTable["UiMap Table<br/>ParentUiMapID → UiMap::ID"]
        ItemSparseTable["ItemSparse Table<br/>ID → Item::ID"]
        LFGTable["LFGDungeons Table<br/>MapID → Map::ID"]
        PlayerCondTable["PlayerCondition Table<br/>Multiple FK References"]
    end
    
    AutoID --> MapTable
    AutoID --> ChrClassesTable
    AutoID --> ItemTable
    AutoID --> SpellTable
    
    ForeignKeys --> UiMapTable
    ForeignKeys --> ItemSparseTable
    ForeignKeys --> LFGTable
    ForeignKeys --> PlayerCondTable
    
    MapTable --> UiMapTable
    ItemTable --> ItemSparseTable
    MapTable --> LFGTable
    
    ChrClassesTable --> PlayerCondTable
    ItemTable --> PlayerCondTable
    SpellTable --> PlayerCondTable
```

Sources: [definitions/UiMap.dbd:11](), [definitions/ItemSparse.dbd:2](), [definitions/LFGDungeons.dbd:9](), [definitions/PlayerCondition.dbd:26-34]()

## Character Foundation Systems

The character systems form the core identity and capabilities framework for players, defining racial traits, class abilities, and customization options.

### Character Identity Schema

```mermaid
erDiagram
    ChrRaces {
        int ID PK
        int Flags
        int FactionID FK
        int MaleDisplayID FK
        int FemaleDisplayID FK
        string ClientPrefix
        int BaseLanguage FK
        int CreatureType FK
        int CinematicSequenceID FK
        int Alliance
        locstring Name_lang
        int UnalteredVisualRaceID FK
        int DefaultClassID FK
    }
    
    ChrClasses {
        int ID PK
        int DisplayPower FK
        locstring Name_lang
        string Filename
        int SpellClassSet
        int Flags
        int CinematicSequenceID FK
        int DefaultSpec FK
        int CreateScreenFileDataID FK
        int SelectScreenFileDataID FK
        int RolesMask
        int ArmorTypeMask
    }
    
    PlayerCondition {
        int ID PK
        int RaceMask
        int ClassMask
        int Gender
        int MinLevel
        int MaxLevel
        int SkillID FK
        int MinSkill
        int MaxSkill
        int FactionID FK
        int MinReputation
        int MaxReputation
    }
    
    ChrRaces ||--o{ ChrClasses : DefaultClassID
    ChrRaces ||--o{ PlayerCondition : RaceMask
    ChrClasses ||--o{ PlayerCondition : ClassMask
```

Sources: [definitions/ChrRaces.dbd:2-85](), [definitions/ChrClasses.dbd:2-68](), [definitions/PlayerCondition.dbd:2-150]()

## World Structure and Navigation

The world systems define the spatial organization of game content, from cosmic-level organization down to specific zone details and navigation systems.

### Map Hierarchy and Types

```mermaid
graph TD
    subgraph "Map.dbd Structure"
        MapCosmic["Map::InstanceType = 0<br/>Cosmic Level"]
        MapWorld["Map::InstanceType = 0<br/>World Level"]
        MapContinent["Map::InstanceType = 0<br/>Continent Level"]
        MapZone["Map::InstanceType = 0<br/>Zone Level"]
        MapInstance["Map::InstanceType ∈ {1,2,3,4}<br/>Instance Content"]
    end
    
    subgraph "UiMap.dbd UI Layer"
        UiMapCosmic["UiMap::Type = 0<br/>Cosmic"]
        UiMapWorld["UiMap::Type = 1<br/>World"]
        UiMapContinent["UiMap::Type = 2<br/>Continent"]
        UiMapZone["UiMap::Type = 3<br/>Zone"]
        UiMapDungeon["UiMap::Type = 4<br/>Dungeon"]
        UiMapMicro["UiMap::Type = 5<br/>Micro"]
    end
    
    subgraph "Navigation Systems"
        Vignette["Vignette.dbd<br/>Points of Interest"]
        LFGDungeons["LFGDungeons.dbd<br/>Group Content"]
        Difficulty["Difficulty.dbd<br/>Instance Scaling"]
    end
    
    MapCosmic --> MapWorld
    MapWorld --> MapContinent
    MapContinent --> MapZone
    MapZone --> MapInstance
    
    MapCosmic -.-> UiMapCosmic
    MapWorld -.-> UiMapWorld
    MapContinent -.-> UiMapContinent
    MapZone -.-> UiMapZone
    MapInstance -.-> UiMapDungeon
    
    UiMapZone --> Vignette
    MapInstance --> LFGDungeons
    LFGDungeons --> Difficulty
```

Sources: [definitions/Map.dbd:7-8](), [definitions/UiMap.dbd:13](), [definitions/Vignette.dbd:1-16](), [definitions/LFGDungeons.dbd:9-10]()

## Item and Equipment Framework

The item systems define equipment, consumables, and their properties through a two-tier structure separating basic item data from detailed properties.

### Item Data Architecture

```mermaid
graph TB
    subgraph "Item.dbd - Basic Item Data"
        ItemID["ID: Primary Key"]
        ItemClass["ClassID → ItemClass::ClassID"]
        ItemSubclass["SubclassID: Equipment Type"]
        ItemIcon["IconFileDataID → FileData::ID"]
        ItemInventory["InventoryType: Slot Assignment"]
        ItemMaterial["Material → Material::ID"]
    end
    
    subgraph "ItemSparse.dbd - Detailed Properties"
        ItemSparseID["ID → Item::ID (1:1)"]
        ItemDisplay["Display_lang: Item Name"]
        ItemDesc["Description_lang: Tooltip Text"]
        ItemFlags["Flags: Behavioral Flags"]
        ItemLevel["ItemLevel: Power Level"]
        ItemQuality["OverallQualityID: Rarity"]
        ItemStats["StatModifier Arrays"]
        ItemRequirements["Requirement Fields"]
    end
    
    subgraph "Related Systems"
        PlayerCond["PlayerCondition.dbd<br/>ItemLogic & ItemID & ItemCount"]
        ContentTuning["ContentTuning.dbd<br/>Level Scaling"]
        CraftingReagent["ModifiedCraftingReagentItem.dbd<br/>Crafting Integration"]
    end
    
    ItemID --> ItemSparseID
    ItemClass --> ItemSubclass
    ItemSparseID --> PlayerCond
    ItemSparseID --> ContentTuning
    ItemSparseID --> CraftingReagent
    
    ItemRequirements --> PlayerCond
```

Sources: [definitions/Item.dbd:2-26](), [definitions/ItemSparse.dbd:2-93](), [definitions/PlayerCondition.dbd:33-36]()

## Spell and Combat Systems

The spell systems define abilities, their effects, and combat mechanics through a hierarchical structure of spells and their component effects.

### Spell Effect Architecture

```mermaid
graph TD
    subgraph "SpellEffect.dbd Structure"
        SpellEffectID["ID: Primary Key"]
        SpellID["SpellID → Spell::ID"]
        EffectIndex["EffectIndex: Effect Order"]
        Effect["Effect: Effect Type ID"]
        EffectAura["EffectAura: Aura Type"]
        EffectTrigger["EffectTriggerSpell → Spell::ID"]
        EffectTargets["ImplicitTarget: Target Selection"]
        EffectRadius["EffectRadiusIndex → SpellRadius::ID"]
    end
    
    subgraph "Effect Parameters"
        EffectBase["EffectBasePoints: Base Value"]
        EffectDice["EffectDieSides: Random Component"]
        EffectAmplitude["EffectAmplitude: Periodic Effects"]
        EffectPeriod["EffectAuraPeriod: Tick Interval"]
        EffectChain["EffectChainTargets: Chain Effects"]
        EffectMisc["EffectMiscValue: Effect-Specific Data"]
    end
    
    subgraph "Scaling and Tuning"
        EffectCoeff["EffectBonusCoefficient: Stat Scaling"]
        EffectLevel["EffectRealPointsPerLevel: Level Scaling"]
        EffectResource["EffectPointsPerResource: Resource Scaling"]
        PvpMultiplier["PvpMultiplier: PvP Adjustment"]
        DifficultyID["DifficultyID → Difficulty::ID"]
    end
    
    SpellID --> EffectIndex
    EffectIndex --> Effect
    Effect --> EffectAura
    Effect --> EffectTrigger
    
    EffectBase --> EffectCoeff
    EffectCoeff --> EffectLevel
    EffectLevel --> EffectResource
    EffectResource --> PvpMultiplier
    
    DifficultyID --> PvpMultiplier
```

Sources: [definitions/SpellEffect.dbd:1-35]()

## Conditional Logic System

The `PlayerCondition` system serves as the backbone for content gating and dynamic behavior across all game systems.

### PlayerCondition Logic Framework

```mermaid
graph TB
    subgraph "PlayerCondition.dbd - Core Logic Engine"
        ConditionID["ID: Primary Key"]
        Flags["Flags: Behavior Modifiers"]
        
        subgraph "Character Conditions"
            LevelRange["MinLevel/MaxLevel"]
            RaceClass["RaceMask/ClassMask"]
            Gender["Gender/NativeGender"]
            Skills["SkillID/MinSkill/MaxSkill/SkillLogic"]
        end
        
        subgraph "Progression Conditions"
            Reputation["FactionID/MinReputation/MaxReputation"]
            Quests["PrevQuestID/CurrQuestID/QuestLogic"]
            Achievements["Achievement/AchievementLogic"]
            Currency["CurrencyID/CurrencyCount/CurrencyLogic"]
        end
        
        subgraph "Content Conditions"
            Area["AreaID/AreaLogic/Explored"]
            Items["ItemID/ItemCount/ItemLogic"]
            Spells["SpellID/SpellLogic/AuraSpellID"]
            Power["PowerType/PowerTypeComp/PowerTypeValue"]
        end
        
        subgraph "Instance Conditions"
            Party["PartyStatus/LifetimeMaxPVPRank"]
            LFG["LfgStatus/LfgCompare/LfgValue"]
            Phase["PhaseID/PhaseGroupID/PhaseUseFlags"]
            Difficulty["MinAvgItemLevel/MaxAvgItemLevel"]
        end
    end
    
    ConditionID --> LevelRange
    ConditionID --> RaceClass
    ConditionID --> Skills
    ConditionID --> Reputation
    ConditionID --> Quests
    ConditionID --> Achievements
    ConditionID --> Currency
    ConditionID --> Area
    ConditionID --> Items
    ConditionID --> Spells
    ConditionID --> Power
    ConditionID --> Party
    ConditionID --> LFG
    ConditionID --> Phase
    ConditionID --> Difficulty
```

Sources: [definitions/PlayerCondition.dbd:2-150]()

## Content Scaling and Difficulty

The difficulty and content tuning systems manage how content scales across different player levels, group sizes, and challenge levels.

### Difficulty Scaling Matrix

```mermaid
graph TD
    subgraph "Difficulty.dbd Configuration"
        DifficultyID["ID: Primary Key"]
        DiffInstanceType["InstanceType: Content Category"]
        DiffPlayers["MinPlayers/MaxPlayers"]
        DiffFallback["FallbackDifficultyID → Difficulty::ID"]
        DiffToggle["ToggleDifficultyID → Difficulty::ID"]
        DiffFlags["Flags: Behavior Modifiers"]
    end
    
    subgraph "Scaling Curves"
        HealthCurve["GroupSizeHealthCurveID → Curve::ID"]
        DamageCurve["GroupSizeDmgCurveID → Curve::ID"]
        SpellCurve["GroupSizeSpellPointsCurveID → Curve::ID"]
    end
    
    subgraph "Integration Points"
        LFGDifficulty["LFGDungeons::DifficultyID"]
        ItemContext["ItemContext: Reward Context"]
        MapDifficulty["MapDifficulty::DifficultyID"]
        SpellDifficulty["SpellEffect::DifficultyID"]
    end
    
    DifficultyID --> DiffInstanceType
    DiffInstanceType --> DiffPlayers
    DiffPlayers --> HealthCurve
    DiffPlayers --> DamageCurve
    DiffPlayers --> SpellCurve
    
    DifficultyID --> LFGDifficulty
    DifficultyID --> ItemContext
    DifficultyID --> MapDifficulty
    DifficultyID --> SpellDifficulty
```

Sources: [definitions/Difficulty.dbd:1-17](), [definitions/LFGDungeons.dbd:10](), [definitions/SpellEffect.dbd:3]()

## Currency and Economic Systems

The currency system manages various forms of in-game value exchange, from traditional gold to specialized tokens and achievements points.

### Currency Type Structure

```mermaid
graph LR
    subgraph "CurrencyTypes.dbd Schema"
        CurrencyID["ID: Primary Key"]
        CurrencyCategory["CategoryID → CurrencyCategory::ID"]
        CurrencyName["Name_lang: Display Name"]
        CurrencyIcon["InventoryIconFileID → FileData::ID"]
        CurrencyLimits["MaxQty/MaxEarnablePerWeek"]
        CurrencyFlags["Flags: Behavior Flags"]
        CurrencyQuality["Quality: Rarity Tier"]
        CurrencyFaction["FactionID → Faction::ID"]
    end
    
    subgraph "Currency Behavior"
        SpellWeight["SpellWeight/SpellCategory"]
        ScalarFlag["Flags & 8: Divide by 100"]
        WorldState["MaxQtyWorldStateID: Server Sync"]
        XPQuest["XpQuestDifficulty: Experience Conversion"]
        Recharging["RechargingAmountPerCycle/RechargingCycleDurationMS"]
    end
    
    subgraph "Integration Systems"
        PlayerCondCurrency["PlayerCondition::CurrencyID/CurrencyCount/CurrencyLogic"]
        ItemCondition["PlayerCondition::ItemLogic for Currency Items"]
        AwardCondition["AwardConditionID → PlayerCondition::ID"]
    end
    
    CurrencyID --> CurrencyCategory
    CurrencyID --> CurrencyName
    CurrencyID --> CurrencyIcon
    CurrencyID --> CurrencyLimits
    CurrencyID --> CurrencyFlags
    
    CurrencyFlags --> ScalarFlag
    CurrencyLimits --> WorldState
    SpellWeight --> XPQuest
    XPQuest --> Recharging
    
    CurrencyID --> PlayerCondCurrency
    CurrencyID --> ItemCondition
    CurrencyID --> AwardCondition
```

Sources: [definitions/CurrencyTypes.dbd:1-30](), [definitions/PlayerCondition.dbd:53-55]()

## System Integration Patterns

All game data systems integrate through common patterns of foreign key relationships, conditional logic, and shared data structures.

### Cross-System Reference Network

```mermaid
graph TB
    subgraph "Central Hub Tables"
        PC["PlayerCondition.dbd<br/>Universal Gating Logic"]
        Map["Map.dbd<br/>Spatial Foundation"]
        FileData["FileData.dbd<br/>Asset References"]
    end
    
    subgraph "Character Systems"
        ChrRaces["ChrRaces.dbd"]
        ChrClasses["ChrClasses.dbd"]
    end
    
    subgraph "Content Systems"
        Item["Item.dbd"]
        ItemSparse["ItemSparse.dbd"]
        Spell["Spell.dbd"]
        SpellEffect["SpellEffect.dbd"]
    end
    
    subgraph "World Systems"
        UiMap["UiMap.dbd"]
        Vignette["Vignette.dbd"]
        LFGDungeons["LFGDungeons.dbd"]
    end
    
    subgraph "Progression Systems"
        CurrencyTypes["CurrencyTypes.dbd"]
        Achievement["Achievement.dbd"]
        QuestV2["QuestV2.dbd"]
    end
    
    PC --> ChrRaces
    PC --> ChrClasses
    PC --> Item
    PC --> Spell
    PC --> UiMap
    PC --> Vignette
    PC --> LFGDungeons
    PC --> CurrencyTypes
    PC --> Achievement
    PC --> QuestV2
    
    Map --> UiMap
    Map --> LFGDungeons
    Map --> Vignette
    
    FileData --> ChrRaces
    FileData --> ChrClasses
    FileData --> Item
    FileData --> UiMap
    FileData --> CurrencyTypes
    
    Item --> ItemSparse
    Spell --> SpellEffect
```

Sources: [definitions/PlayerCondition.dbd:1-150](), [definitions/Map.dbd:1-58](), [definitions/UiMap.dbd:1-29](), [definitions/Item.dbd:2-26](), [definitions/ItemSparse.dbd:2-93]()

---

# Page: Character Systems

# Character Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [definitions/ChallengeModeItemBonusOverride.dbd](definitions/ChallengeModeItemBonusOverride.dbd)
- [definitions/ChrClasses.dbd](definitions/ChrClasses.dbd)
- [definitions/ChrCustomizationCategory.dbd](definitions/ChrCustomizationCategory.dbd)
- [definitions/ChrCustomizationChoice.dbd](definitions/ChrCustomizationChoice.dbd)
- [definitions/ChrCustomizationDisplayInfo.dbd](definitions/ChrCustomizationDisplayInfo.dbd)
- [definitions/ChrCustomizationOption.dbd](definitions/ChrCustomizationOption.dbd)
- [definitions/ChrCustomizationReq.dbd](definitions/ChrCustomizationReq.dbd)
- [definitions/ChrModel.dbd](definitions/ChrModel.dbd)
- [definitions/ChrRaces.dbd](definitions/ChrRaces.dbd)
- [definitions/ChrSpecialization.dbd](definitions/ChrSpecialization.dbd)
- [definitions/CurrencyTypes.dbd](definitions/CurrencyTypes.dbd)
- [definitions/ItemSparse.dbd](definitions/ItemSparse.dbd)
- [definitions/JournalInstance.dbd](definitions/JournalInstance.dbd)

</details>



This document covers the core character definition systems in World of Warcraft, including character classes, races, and the comprehensive character customization framework. These systems define the fundamental attributes, visual appearance, and mechanical properties of player characters.

For information about character specializations and talents, see [Spell & Combat Systems](#5.4). For character equipment and items, see [Item & Equipment Systems](#5.3).

## Overview

The character systems are built around several interconnected database tables that define:

- **Character Classes**: The playable classes with their mechanical properties and visual elements
- **Character Races**: The playable races with faction affiliations and base attributes  
- **Character Customization**: A flexible framework for defining appearance options, requirements, and UI presentation
- **Character Models**: Technical specifications for 3D models and camera positioning

```mermaid
graph TB
    subgraph "Core Character Identity"
        ChrClasses["ChrClasses<br/>Class definitions & mechanics"]
        ChrRaces["ChrRaces<br/>Race definitions & factions"]
    end
    
    subgraph "Customization Framework"
        ChrCustomizationCategory["ChrCustomizationCategory<br/>UI categories (Face, Hair, etc.)"]
        ChrCustomizationOption["ChrCustomizationOption<br/>Options within categories"]
        ChrCustomizationChoice["ChrCustomizationChoice<br/>Specific selectable values"]
        ChrCustomizationReq["ChrCustomizationReq<br/>Unlock requirements"]
    end
    
    subgraph "Visual & Technical"
        ChrModel["ChrModel<br/>3D model specifications"]
        ChrCustomizationDisplayInfo["ChrCustomizationDisplayInfo<br/>Camera & display settings"]
    end
    
    ChrClasses --> ChrCustomizationOption
    ChrRaces --> ChrCustomizationOption
    ChrRaces --> ChrModel
    
    ChrCustomizationCategory --> ChrCustomizationOption
    ChrCustomizationOption --> ChrCustomizationChoice
    ChrCustomizationChoice --> ChrCustomizationReq
    ChrCustomizationDisplayInfo --> ChrCustomizationCategory
    
    ChrModel --> ChrCustomizationDisplayInfo
```

Sources: [definitions/ChrClasses.dbd:1-67](), [definitions/ChrRaces.dbd:1-84](), [definitions/ChrCustomizationOption.dbd:1-17]()

## Character Classes

The `ChrClasses` table defines the core mechanical and visual properties of each playable class. Each class entry includes combat statistics, resource types, visual elements, and UI presentation data.

### Core Class Properties

| Field | Purpose | Example Values |
|-------|---------|----------------|
| `DisplayPower` | Primary resource type | Mana, Rage, Energy |
| `SpellClassSet` | Spell classification group | Links to spell systems |
| `PrimaryStatPriority` | Main attribute focus | Strength, Agility, Intellect |
| `RolesMask` | Available roles | Tank (2), Healer (4), DPS (8) |
| `ArmorTypeMask` | Permitted armor types | Cloth, Leather, Mail, Plate |

The class system includes detailed stat scaling formulas:

```mermaid
graph LR
    subgraph "Stat Scaling"
        Strength["Strength"] --> AttackPowerPerStrength["AttackPowerPerStrength"]
        Agility["Agility"] --> AttackPowerPerAgility["AttackPowerPerAgility"]
        Agility --> RangedAttackPowerPerAgility["RangedAttackPowerPerAgility"]
    end
    
    subgraph "Visual Elements"
        CreateScreenFileDataID["CreateScreenFileDataID<br/>Character creation image"]
        SelectScreenFileDataID["SelectScreenFileDataID<br/>Selection screen image"]
        CinematicSequenceID["CinematicSequenceID<br/>Intro cinematic"]
    end
    
    subgraph "Character Creation"
        CharacterCreationVisualFallback["CharacterCreationVisualFallback<br/>Default visual effects"]
        CharacterCreationIdleVisualFallback["CharacterCreationIdleVisualFallback<br/>Idle animations"]
        DefaultSpec["DefaultSpec<br/>Starting specialization"]
    end
```

Sources: [definitions/ChrClasses.dbd:2-29](), [definitions/ChrClasses.dbd:610-617]()

### Class Color System

Classes have associated RGB color values used throughout the UI:

```mermaid
graph TB
    ClassColors["Class Color System"] --> ClassColorR["ClassColorR (0-255)"]
    ClassColors --> ClassColorG["ClassColorG (0-255)"] 
    ClassColors --> ClassColorB["ClassColorB (0-255)"]
    
    ClassColors --> NamePlates["Name plates"]
    ClassColors --> ChatText["Chat text"]
    ClassColors --> UIElements["UI elements"]
```

Sources: [definitions/ChrClasses.dbd:29-31](), [definitions/ChrClasses.dbd:769-771]()

## Character Races

The `ChrRaces` table defines playable races with their faction affiliations, visual models, and cultural attributes. Races serve as the foundation for character appearance and starting conditions.

### Race Identity and Factions

| Field | Purpose |
|-------|---------|
| `FactionID` | Links to faction template for hostility rules |
| `Alliance` | Boolean flag for Alliance membership |
| `BaseLanguage` | Default communication language |
| `CreatureType` | Creature classification (usually Humanoid) |

### Visual Model System

Each race defines separate display models for male and female characters:

```mermaid
graph TB
    subgraph "Display Models"
        MaleDisplayID["MaleDisplayID<br/>Standard resolution male model"]
        FemaleDisplayID["FemaleDisplayID<br/>Standard resolution female model"]
        HighResMaleDisplayID["HighResMaleDisplayID<br/>High resolution male model"]
        HighResFemaleDisplayID["HighResFemaleDisplayID<br/>High resolution female model"]
    end
    
    subgraph "Fallback System"
        MaleModelFallbackRaceID["MaleModelFallbackRaceID<br/>Fallback race for male models"]
        FemaleModelFallbackRaceID["FemaleModelFallbackRaceID<br/>Fallback race for female models"]
        MaleTextureFallbackRaceID["MaleTextureFallbackRaceID<br/>Fallback textures for males"]
        FemaleTextureFallbackRaceID["FemaleTextureFallbackRaceID<br/>Fallback textures for females"]
    end
```

Sources: [definitions/ChrRaces.dbd:6-7](), [definitions/ChrRaces.dbd:33-34](), [definitions/ChrRaces.dbd:51-60]()

### Character Creation Assets

Races include various UI and cinematic assets for character creation:

| Field | Purpose |
|-------|---------|
| `CreateScreenFileDataID` | Character creation background |
| `SelectScreenFileDataID` | Race selection image |
| `LowResScreenFileDataID` | Low resolution version |
| `CinematicSequenceID` | Race intro cinematic |

Sources: [definitions/ChrRaces.dbd:27-28](), [definitions/ChrRaces.dbd:32](), [definitions/ChrRaces.dbd:14]()

## Character Customization Framework

The customization system provides a hierarchical structure for defining character appearance options. It supports complex requirements, UI organization, and visual feedback.

### Customization Hierarchy

```mermaid
graph TB
    ChrCustomizationCategory["ChrCustomizationCategory<br/>Top-level categories"] --> ChrCustomizationOption["ChrCustomizationOption<br/>Specific options within category"]
    ChrCustomizationOption --> ChrCustomizationChoice["ChrCustomizationChoice<br/>Individual selectable values"]
    
    ChrCustomizationChoice --> ChrCustomizationReq["ChrCustomizationReq<br/>Unlock requirements"]
    
    subgraph "Category Examples"
        FaceCategory['"Face"']
        HairCategory['"Hair Style"']
        SkinCategory['"Skin Color"']
    end
    
    subgraph "Option Examples"  
        FaceShape['"Face Shape"']
        EyeColor['"Eye Color"']
        HairStyle['"Hair Style"']
    end
    
    subgraph "Choice Examples"
        Face1['"Face 1"']
        Face2['"Face 2"']
        BlueEyes['"Blue Eyes"']
        BrownEyes['"Brown Eyes"']
    end
```

Sources: [definitions/ChrCustomizationCategory.dbd:1-13](), [definitions/ChrCustomizationOption.dbd:1-17](), [definitions/ChrCustomizationChoice.dbd:1-14]()

### Customization Categories

Categories organize the customization UI and define camera behavior:

| Field | Purpose |
|-------|---------|
| `CategoryName_lang` | Localized display name |
| `CustomizeIcon` | UI icon for category tab |
| `CustomizeIconSelected` | Icon when tab is selected |
| `OrderIndex` | Sort order in UI |
| `CameraZoomLevel` | Camera distance for this category |
| `Flags` | Behavior flags (e.g., UndressModel = 1) |

Sources: [definitions/ChrCustomizationCategory.dbd:1-8]()

### Customization Options

Options define the actual customizable aspects within each category:

```mermaid
graph LR
    subgraph "Option Properties"
        OptionType["OptionType<br/>0=Slider, 1=Checkbox"]
        Flags["Flags<br/>1=Tattoo/Pattern, 2=Color, 3=Skin/Tattoo"]
        BarberShopCostModifier["BarberShopCostModifier<br/>Cost multiplier for changes"]
    end
    
    subgraph "Relationships"
        ChrModelID["ChrModelID<br/>Specific to model"]
        ChrRacesID["ChrRacesID<br/>Race restriction"]
        Sex["Sex<br/>Gender restriction"]
        Requirement["Requirement<br/>Unlock requirement ID"]
    end
```

Sources: [definitions/ChrCustomizationOption.dbd:9-13](), [definitions/ChrCustomizationOption.dbd:15-16]()

### Customization Choices

Individual choices represent the selectable values for each option:

| Field | Purpose |
|-------|---------|
| `Name_lang` | Display name for the choice |
| `OrderIndex` | Internal sorting order |
| `UiOrderIndex` | UI display order |
| `SwatchColor1/2` | Color preview swatches |
| `AddedInPatch` | Version when choice was introduced |
| `SoundKitID` | Audio feedback when selected |

Sources: [definitions/ChrCustomizationChoice.dbd:1-14]()

## Requirements System

The `ChrCustomizationReq` table defines complex unlock conditions for customization options:

### Requirement Types

```mermaid
graph TB
    subgraph "Requirement Categories"
        ReqType["ReqType<br/>Requirement category flags"]
        ClassMask["ClassMask<br/>Required classes"]
        RaceMask["RaceMask<br/>Required races"]
        RegionGroupMask["RegionGroupMask<br/>Geographic restrictions"]
    end
    
    subgraph "Specific Requirements"
        ReqAchievementID["ReqAchievementID<br/>Required achievement"]
        ReqQuestID["ReqQuestID<br/>Required quest completion"]
        ReqItemModifiedAppearanceID["ReqItemModifiedAppearanceID<br/>Required item appearance"]
        OverrideArchive["OverrideArchive<br/>Archive setting requirement"]
    end
```

Sources: [definitions/ChrCustomizationReq.dbd:1-11]()

## Character Models

The `ChrModel` table provides technical specifications for 3D character models and camera positioning:

### Model Properties

| Field | Purpose |
|-------|---------|
| `DisplayID` | Links to creature display info |
| `Sex` | Model gender (0=male, 1=female) |
| `SkeletonFileDataID` | 3D skeleton file reference |
| `CharComponentTextureLayoutID` | Texture layout configuration |

### Camera and Positioning

```mermaid
graph TB
    subgraph "Customization Camera"
        FaceCustomizationOffset["FaceCustomizationOffset<br/>XYZ position offset"]
        CustomizeScale["CustomizeScale<br/>Model scale factor"]
        CustomizeOffset["CustomizeOffset<br/>XYZ position adjustment"]
        CustomizeFacing["CustomizeFacing<br/>Rotation in radians"]
        CameraDistanceOffset["CameraDistanceOffset<br/>Camera distance adjustment"]
    end
    
    subgraph "Barber Shop Camera"
        BarberShopCameraOffsetScale["BarberShopCameraOffsetScale<br/>Scale factor for barber shop"]
        BarberShopCameraRotationOffset["BarberShopCameraRotationOffset<br/>Rotation offset in radians"]
        BarberShopCameraRotationFacing["BarberShopCameraRotationFacing<br/>Facing direction"]
    end
```

### Model Fallback System

Models include fallback references for compatibility:

| Field | Purpose |
|-------|---------|
| `ModelFallbackChrModelID` | Fallback model if primary fails |
| `TextureFallbackChrModelID` | Fallback textures |
| `HelmVisFallbackChrModelID` | Fallback for helmet visibility |

Sources: [definitions/ChrModel.dbd:1-18](), [definitions/ChrModel.dbd:20-37]()

## Integration with Other Systems

The character systems integrate extensively with other game systems:

```mermaid
graph TB
    subgraph "Character Systems"
        CharacterCore["Character Classes & Races"]
        CustomizationSystem["Customization Framework"]
    end
    
    subgraph "Related Systems"
        SpellSystem["Spell & Combat Systems<br/>Class abilities & specializations"]
        ItemSystem["Item & Equipment Systems<br/>Armor restrictions & appearances"]
        QuestSystem["Content & Progression<br/>Unlock requirements"]
        UISystem["UI & Event Systems<br/>Character creation interface"]
    end
    
    CharacterCore --> SpellSystem
    CharacterCore --> ItemSystem
    CustomizationSystem --> QuestSystem
    CustomizationSystem --> UISystem
    
    CharacterCore -.-> CinematicSequences["CinematicSequences<br/>Intro cinematics"]
    CharacterCore -.-> FileData["FileData<br/>UI images & assets"]
    CustomizationSystem -.-> Achievement["Achievement<br/>Unlock requirements"]
    CustomizationSystem -.-> ItemModifiedAppearance["ItemModifiedAppearance<br/>Cosmetic unlocks"]
```

Sources: [definitions/ChrClasses.dbd:11](), [definitions/ChrClasses.dbd:16-19](), [definitions/ChrCustomizationReq.dbd:5](), [definitions/ChrCustomizationReq.dbd:7]()

---

# Page: World & Navigation Systems

# World & Navigation Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [definitions/AdventureMapPOI.dbd](definitions/AdventureMapPOI.dbd)
- [definitions/AreaPOI.dbd](definitions/AreaPOI.dbd)
- [definitions/AreaTrigger.dbd](definitions/AreaTrigger.dbd)
- [definitions/CastableRaidBuffs.dbd](definitions/CastableRaidBuffs.dbd)
- [definitions/CharHairGeosets.dbd](definitions/CharHairGeosets.dbd)
- [definitions/ChrCustomizationElement.dbd](definitions/ChrCustomizationElement.dbd)
- [definitions/CommentatorIndirectSpell.dbd](definitions/CommentatorIndirectSpell.dbd)
- [definitions/CommentatorTrackedCooldown.dbd](definitions/CommentatorTrackedCooldown.dbd)
- [definitions/CreatureDisplayInfoTrn.dbd](definitions/CreatureDisplayInfoTrn.dbd)
- [definitions/CriteriaTree.dbd](definitions/CriteriaTree.dbd)
- [definitions/CriteriaTreeXEffect.dbd](definitions/CriteriaTreeXEffect.dbd)
- [definitions/Difficulty.dbd](definitions/Difficulty.dbd)
- [definitions/GameMode.dbd](definitions/GameMode.dbd)
- [definitions/GameObjectDisplayInfoXSoundKit.dbd](definitions/GameObjectDisplayInfoXSoundKit.dbd)
- [definitions/JournalEncounter.dbd](definitions/JournalEncounter.dbd)
- [definitions/JournalEncounterXMapLoc.dbd](definitions/JournalEncounterXMapLoc.dbd)
- [definitions/LFGDungeons.dbd](definitions/LFGDungeons.dbd)
- [definitions/Map.dbd](definitions/Map.dbd)
- [definitions/MapDifficulty.dbd](definitions/MapDifficulty.dbd)
- [definitions/PlayerCondition.dbd](definitions/PlayerCondition.dbd)
- [definitions/QuestPOIBlob.dbd](definitions/QuestPOIBlob.dbd)
- [definitions/QuestSort.dbd](definitions/QuestSort.dbd)
- [definitions/SpellEffect.dbd](definitions/SpellEffect.dbd)
- [definitions/TaxiNodes.dbd](definitions/TaxiNodes.dbd)
- [definitions/TaxiPathNode.dbd](definitions/TaxiPathNode.dbd)
- [definitions/UiMap.dbd](definitions/UiMap.dbd)
- [definitions/UiTextureAtlasMember.dbd](definitions/UiTextureAtlasMember.dbd)
- [definitions/Vehicle.dbd](definitions/Vehicle.dbd)
- [definitions/Vignette.dbd](definitions/Vignette.dbd)

</details>



This document covers the database definitions that power World of Warcraft's world structure, map systems, navigation, and transportation. These systems define how the game world is organized, displayed to players, and navigated through various means including flight paths, dungeons, and points of interest.

For character and customization systems, see [Character Systems](#5.1). For item and equipment mechanics, see [Item & Equipment Systems](#5.3). For user interface components beyond maps, see [UI & Event Systems](#5.7).

## Core Map Infrastructure

The foundation of WoW's world systems centers around the `Map` table, which defines all playable areas from continents to individual dungeon instances. Maps are hierarchical, with parent-child relationships allowing for complex zone structures and instance organization.

```mermaid
graph TD
    subgraph "Map Hierarchy"
        Map["Map.dbd<br/>Core world definition"]
        AreaTable["AreaTable<br/>Zone boundaries"]
        LoadingScreens["LoadingScreens<br/>Zone transitions"]
        WindSettings["WindSettings<br/>Environmental effects"]
    end
    
    subgraph "Map Properties"
        MapType["MapType<br/>0=Cosmic, 1=World, 2=Continent, 3=Zone"]
        InstanceType["InstanceType<br/>0=None, 1=Party, 2=Raid, 3=PvP"]
        ExpansionID["ExpansionID<br/>Content expansion"]
        ParentMapID["ParentMapID<br/>Hierarchical structure"]
    end
    
    subgraph "File References"
        ZmpFileDataID["ZmpFileDataID<br/>Zone map data"]
        WdtFileDataID["WdtFileDataID<br/>World data tiles"]
        Directory["Directory<br/>Asset path reference"]
    end
    
    Map --> MapType
    Map --> InstanceType
    Map --> ExpansionID
    Map --> ParentMapID
    Map --> ZmpFileDataID
    Map --> WdtFileDataID
    Map --> Directory
    Map --> AreaTable
    Map --> LoadingScreens
    Map --> WindSettings
```

**Core Map Structure**

The `Map` table serves as the central registry for all game worlds, with each entry representing a distinct playable area. Maps can be continents, zones, dungeons, or specialized areas like arenas.

Sources: [definitions/Map.dbd:1-58]()

```mermaid
graph LR
    subgraph "Map Relationships"
        WorldMap["World Maps<br/>(Continents)"]
        ZoneMap["Zone Maps<br/>(Sub-areas)"]
        InstanceMap["Instance Maps<br/>(Dungeons/Raids)"]
        ArenaMap["Arena Maps<br/>(PvP areas)"]
    end
    
    subgraph "Map Attributes"
        MinLevel["MinLevel<br/>Player level requirement"]
        MaxLevel["MaxLevel<br/>Level cap for content"]
        MaxPlayers["MaxPlayers<br/>Capacity limit"]
        Flags["Flags<br/>Behavioral settings"]
    end
    
    WorldMap --> ZoneMap
    ZoneMap --> InstanceMap
    WorldMap --> ArenaMap
    
    ZoneMap --> MinLevel
    InstanceMap --> MaxLevel
    InstanceMap --> MaxPlayers
    ArenaMap --> Flags
```

Sources: [definitions/Map.dbd:59-171]()

## UI & Display Systems

The UI mapping system translates the core map data into player-facing interfaces through `UiMap` definitions. This system handles map display, navigation aids, and visual presentation of world information.

```mermaid
graph TD
    subgraph "UI Map System"
        UiMap["UiMap.dbd<br/>Player-facing map interface"]
        UiTextureAtlasMember["UiTextureAtlasMember.dbd<br/>Map texture management"]
        UiTextureKit["UiTextureKit<br/>Visual styling"]
        BountySet["BountySet<br/>World quest integration"]
    end
    
    subgraph "Display Properties"
        MapType["Type<br/>0=Cosmic, 1=World, 2=Continent<br/>3=Zone, 4=Dungeon, 5=Micro, 6=Orphan"]
        System["System<br/>0=World, 1=Taxi, 2=Adventure"]
        Flags["Flags<br/>Display behavior control"]
        ParentUiMapID["ParentUiMapID<br/>UI hierarchy"]
    end
    
    subgraph "Conditional Display"
        VisibilityPlayerConditionID["VisibilityPlayerConditionID<br/>Access requirements"]
        ContentTuningID["ContentTuningID<br/>Level scaling"]
        BountyDisplayLocation["BountyDisplayLocation<br/>World quest positioning"]
    end
    
    UiMap --> MapType
    UiMap --> System
    UiMap --> Flags
    UiMap --> ParentUiMapID
    UiMap --> VisibilityPlayerConditionID
    UiMap --> ContentTuningID
    UiMap --> BountyDisplayLocation
    UiMap --> UiTextureAtlasMember
    UiMap --> UiTextureKit
    UiMap --> BountySet
```

**UI Map Hierarchy and Flags**

The `UiMap` system uses a sophisticated flag system to control map behavior and appearance. Key flags include `NoHighlight`, `ShowOverlays`, `ShowTaxiNodes`, `GarrisonMap`, and `ForceOnNavbar`.

Sources: [definitions/UiMap.dbd:1-29](), [definitions/UiMap.dbd:30-52]()

## Points of Interest & Navigation

Points of Interest (POIs) provide specific locations and interactive elements within maps, from quest objectives to landmarks and services. The system integrates with player conditions to show contextually relevant information.

```mermaid
graph TB
    subgraph "POI Core System"
        AreaPOI["AreaPOI.dbd<br/>Map points of interest"]
        Vignette["Vignette.dbd<br/>Dynamic map elements"]
        QuestPOIBlob["QuestPOIBlob.dbd<br/>Quest objective areas"]
    end
    
    subgraph "POI Properties"
        Importance["Importance<br/>Display priority"]
        Icon["Icon<br/>Visual representation"]
        FactionID["FactionID<br/>Faction-specific visibility"]
        Flags["Flags<br/>Behavior control"]
    end
    
    subgraph "Positioning"
        ContinentID["ContinentID<br/>Map reference"]
        AreaID["AreaID<br/>Zone reference"]
        Pos["Pos[3]<br/>World coordinates"]
        MapFloor["MapFloor<br/>Layer positioning"]
    end
    
    subgraph "Conditional Systems"
        PlayerConditionID["PlayerConditionID<br/>Visibility requirements"]
        WorldStateID["WorldStateID<br/>Dynamic state tracking"]
        UiWidgetSetID["UiWidgetSetID<br/>Interactive elements"]
    end
    
    AreaPOI --> Importance
    AreaPOI --> Icon
    AreaPOI --> FactionID
    AreaPOI --> Flags
    AreaPOI --> ContinentID
    AreaPOI --> AreaID
    AreaPOI --> Pos
    AreaPOI --> MapFloor
    AreaPOI --> PlayerConditionID
    AreaPOI --> WorldStateID
    AreaPOI --> UiWidgetSetID
    
    Vignette --> PlayerConditionID
    QuestPOIBlob --> PlayerConditionID
```

**Vignette System**

Vignettes represent dynamic map elements that appear based on player progress, world states, or special events. They support different types including Normal, PvpBounty, Torghast, and Treasure vignettes.

Sources: [definitions/AreaPOI.dbd:1-26](), [definitions/Vignette.dbd:1-16](), [definitions/QuestPOIBlob.dbd:1-14]()

## Transportation Systems

The transportation system manages flight paths, taxi routes, and other movement mechanisms across the game world through interconnected nodes and paths.

```mermaid
graph TD
    subgraph "Transportation Infrastructure"
        TaxiNodes["TaxiNodes.dbd<br/>Flight path endpoints"]
        TaxiPath["TaxiPath<br/>Route definitions"]
        TaxiPathNode["TaxiPathNode.dbd<br/>Route waypoints"]
    end
    
    subgraph "Node Properties"
        ContinentID["ContinentID<br/>Map reference"]
        Position["Pos[3]<br/>World coordinates"]
        MountCreatureID["MountCreatureID<br/>Flight mount"]
        ConditionID["ConditionID<br/>Access requirements"]
    end
    
    subgraph "Path Properties"
        PathID["PathID<br/>Route identifier"]
        NodeIndex["NodeIndex<br/>Sequence order"]
        Flags["Flags<br/>Path behavior"]
        Delay["Delay<br/>Stop duration"]
    end
    
    subgraph "Visual Elements"
        UiTextureKitID["UiTextureKitID<br/>Visual styling"]
        MinimapAtlasMemberID["MinimapAtlasMemberID<br/>Minimap icon"]
        Facing["Facing<br/>Mount orientation"]
        FlightMapOffset["FlightMapOffset<br/>Display positioning"]
    end
    
    TaxiNodes --> ContinentID
    TaxiNodes --> Position
    TaxiNodes --> MountCreatureID
    TaxiNodes --> ConditionID
    TaxiNodes --> UiTextureKitID
    TaxiNodes --> MinimapAtlasMemberID
    TaxiNodes --> Facing
    TaxiNodes --> FlightMapOffset
    
    TaxiPathNode --> PathID
    TaxiPathNode --> NodeIndex
    TaxiPathNode --> Flags
    TaxiPathNode --> Delay
    
    TaxiNodes -.->|"Connected by"| TaxiPath
    TaxiPath --> TaxiPathNode
```

**Flight Path Network**

The taxi system creates a network of connected flight points, where each `TaxiPath` defines a route between nodes, and `TaxiPathNode` entries define the specific waypoints and timing for each route segment.

Sources: [definitions/TaxiNodes.dbd:1-17](), [definitions/TaxiPathNode.dbd:1-17]()

## Instance & Dungeon Systems

The Looking for Group (LFG) and difficulty systems manage instanced content, from dungeons to raids, including matchmaking, scaling, and encounter definitions.

```mermaid
graph TD
    subgraph "Instance Framework"
        LFGDungeons["LFGDungeons.dbd<br/>Dungeon definitions"]
        Difficulty["Difficulty.dbd<br/>Instance difficulty scaling"]
        MapDifficulty["MapDifficulty.dbd<br/>Map-specific difficulty"]
        JournalEncounter["JournalEncounter.dbd<br/>Boss encounters"]
    end
    
    subgraph "LFG Properties"
        TypeID["TypeID<br/>Dungeon category"]
        MinLevel["MinLevel<br/>Entry requirement"]
        MaxLevel["MaxLevel<br/>Level scaling cap"]
        MapID["MapID<br/>Instance map reference"]
        DifficultyID["DifficultyID<br/>Difficulty reference"]
    end
    
    subgraph "Group Composition"
        CountTank["Count_tank<br/>Required tanks"]
        CountHealer["Count_healer<br/>Required healers"]
        CountDamage["Count_damage<br/>Required DPS"]
        MaxPlayers["MaxPlayers<br/>Group size limit"]
    end
    
    subgraph "Content Scaling"
        ExpansionLevel["ExpansionLevel<br/>Content tier"]
        ContentTuningID["ContentTuningID<br/>Scaling parameters"]
        MinGear["MinGear<br/>Item level requirement"]
        ScenarioID["ScenarioID<br/>Scenario reference"]
    end
    
    LFGDungeons --> TypeID
    LFGDungeons --> MinLevel
    LFGDungeons --> MaxLevel
    LFGDungeons --> MapID
    LFGDungeons --> DifficultyID
    LFGDungeons --> CountTank
    LFGDungeons --> CountHealer
    LFGDungeons --> CountDamage
    LFGDungeons --> MaxPlayers
    LFGDungeons --> ExpansionLevel
    LFGDungeons --> ContentTuningID
    LFGDungeons --> MinGear
    LFGDungeons --> ScenarioID
    
    Difficulty --> MapDifficulty
    MapDifficulty --> JournalEncounter
```

**Difficulty System Integration**

The difficulty system provides multiple scaling options for instances, with different player count ranges, item contexts, and encounter modifications. Each difficulty can reference fallback difficulties and toggle between related difficulty modes.

Sources: [definitions/LFGDungeons.dbd:1-71](), [definitions/Difficulty.dbd:1-17]()

## Conditional Systems

Player conditions form the backbone of dynamic content visibility and access control throughout the world and navigation systems. These conditions determine what players can see and interact with based on their progress, level, faction, and other criteria.

```mermaid
graph TD
    subgraph "PlayerCondition System"
        PlayerCondition["PlayerCondition.dbd<br/>Access control logic"]
        WorldStateExpression["WorldStateExpression<br/>Dynamic state logic"]
        ModifierTree["ModifierTree<br/>Effect modifications"]
    end
    
    subgraph "Player Criteria"
        LevelRange["MinLevel/MaxLevel<br/>Level requirements"]
        RaceMask["RaceMask<br/>Race restrictions"]
        ClassMask["ClassMask<br/>Class restrictions"]
        FactionRequirements["MinFactionID/MaxFactionID<br/>Faction standing"]
    end
    
    subgraph "Progress Criteria"
        QuestLogic["QuestLogic<br/>Quest completion state"]
        AchievementLogic["AchievementLogic<br/>Achievement requirements"]
        ExplorationRequirements["Explored<br/>Area discovery"]
        SpellRequirements["SpellLogic<br/>Known spells"]
    end
    
    subgraph "Contextual Criteria"
        AreaLogic["AreaLogic<br/>Location requirements"]
        TimeRequirements["Time<br/>Temporal restrictions"]
        WeatherID["WeatherID<br/>Weather conditions"]
        PhaseRequirements["PhaseID/PhaseGroupID<br/>Phasing system"]
    end
    
    PlayerCondition --> LevelRange
    PlayerCondition --> RaceMask
    PlayerCondition --> ClassMask
    PlayerCondition --> FactionRequirements
    PlayerCondition --> QuestLogic
    PlayerCondition --> AchievementLogic
    PlayerCondition --> ExplorationRequirements
    PlayerCondition --> SpellRequirements
    PlayerCondition --> AreaLogic
    PlayerCondition --> TimeRequirements
    PlayerCondition --> WeatherID
    PlayerCondition --> PhaseRequirements
    
    PlayerCondition --> WorldStateExpression
    PlayerCondition --> ModifierTree
```

**Condition Logic Operators**

The condition system uses sophisticated logic operators where bit flags control how multiple criteria are combined. The system supports AND, OR, and NOT operations across arrays of conditions, allowing for complex access rules.

Sources: [definitions/PlayerCondition.dbd:1-170](), [definitions/PlayerCondition.dbd:172-255]()

## System Integration

The world and navigation systems work together to create a cohesive player experience, with each component referencing and building upon others to provide dynamic, conditional access to game content.

```mermaid
graph TB
    subgraph "Integration Flow"
        Map["Map System<br/>World structure"]
        UiMap["UI Map System<br/>Player interface"]
        AreaPOI["POI System<br/>Points of interest"]
        Transportation["Transportation<br/>Movement systems"]
        LFG["Instance Systems<br/>Group content"]
        Conditions["Conditional Logic<br/>Access control"]
    end
    
    subgraph "Data Flow"
        MapToUI["Map → UiMap<br/>Display mapping"]
        UIToPOI["UiMap → AreaPOI<br/>Location context"]
        POIToTransport["AreaPOI → TaxiNodes<br/>Travel integration"]
        MapToLFG["Map → LFGDungeons<br/>Instance definition"]
        ConditionsToAll["PlayerCondition → All<br/>Universal gating"]
    end
    
    Map --> UiMap
    UiMap --> AreaPOI
    AreaPOI --> Transportation
    Map --> LFG
    Conditions --> Map
    Conditions --> UiMap
    Conditions --> AreaPOI
    Conditions --> Transportation
    Conditions --> LFG
    
    Map -.-> MapToUI
    UiMap -.-> UIToPOI
    AreaPOI -.-> POIToTransport
    Map -.-> MapToLFG
    Conditions -.-> ConditionsToAll
```

This integration enables features like:
- **Conditional POI visibility** based on player progress
- **Dynamic flight path availability** through player conditions
- **Instance access gating** via level and quest requirements
- **Faction-specific content** through race and faction masks
- **Phased world content** using the phase system

Sources: [definitions/Map.dbd:15](), [definitions/UiMap.dbd:14](), [definitions/AreaPOI.dbd:12](), [definitions/TaxiNodes.dbd:7](), [definitions/LFGDungeons.dbd:35]()

---

# Page: Item & Equipment Systems

# Item & Equipment Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [definitions/Cfg_Languages.dbd](definitions/Cfg_Languages.dbd)
- [definitions/Cfg_Realms.dbd](definitions/Cfg_Realms.dbd)
- [definitions/Cfg_Regions.dbd](definitions/Cfg_Regions.dbd)
- [definitions/ContentRestrictionRule.dbd](definitions/ContentRestrictionRule.dbd)
- [definitions/CraftingData.dbd](definitions/CraftingData.dbd)
- [definitions/CraftingOrder.dbd](definitions/CraftingOrder.dbd)
- [definitions/FlightCapability.dbd](definitions/FlightCapability.dbd)
- [definitions/GarrMission.dbd](definitions/GarrMission.dbd)
- [definitions/GarrMissionReward.dbd](definitions/GarrMissionReward.dbd)
- [definitions/Item.dbd](definitions/Item.dbd)
- [definitions/Locale.dbd](definitions/Locale.dbd)
- [definitions/MobileStrings.dbd](definitions/MobileStrings.dbd)
- [definitions/PingType.dbd](definitions/PingType.dbd)
- [definitions/Profession.dbd](definitions/Profession.dbd)
- [definitions/QuestV2.dbd](definitions/QuestV2.dbd)
- [definitions/SpellTooltip.dbd](definitions/SpellTooltip.dbd)
- [definitions/Treasure.dbd](definitions/Treasure.dbd)
- [definitions/VW_MobileSpell.dbd](definitions/VW_MobileSpell.dbd)

</details>



This document covers the database definitions and systems related to items, equipment, crafting, and related gameplay mechanics in World of Warcraft. This includes item properties, crafting systems, professions, equipment mechanics, and item enhancement systems.

For information about character-related equipment restrictions and class-specific gear, see [Character Systems](#5.1). For spell effects and enchantments applied to items, see [Spell & Combat Systems](#5.4).

## Core Item Architecture

The item system in WoWDBDefs is built around the central `Item` table, which defines the fundamental properties of all game items. This system has evolved significantly across game versions, with modern implementations supporting complex crafting, scaling, and enhancement mechanics.

### Item System Overview

```mermaid
graph TB
    subgraph "Core Item System"
        Item["Item.dbd<br/>Core item definitions"]
        ItemSparse["ItemSparse.dbd<br/>Extended item properties"]
        ItemClass["ItemClass.dbd<br/>Item categorization"]
    end
    
    subgraph "Crafting Systems"
        CraftingData["CraftingData.dbd<br/>Crafting recipes & quality"]
        Profession["Profession.dbd<br/>Profession definitions"]
        CraftingDifficulty["CraftingDifficulty.dbd<br/>Skill requirements"]
        CraftingQuality["CraftingQuality.dbd<br/>Quality tiers"]
    end
    
    subgraph "Enhancement Systems"
        ItemBonusTree["ItemBonusTree.dbd<br/>Item modifications"]
        ContentTuning["ContentTuning.dbd<br/>Level scaling"]
        ScalingStatDistribution["ScalingStatDistribution.dbd<br/>Stat scaling"]
    end
    
    subgraph "Visual & Audio"
        FileData["FileData.dbd<br/>Icons & models"]
        ItemGroupSounds["ItemGroupSounds.dbd<br/>Sound effects"]
    end
    
    Item --> ItemClass
    Item --> FileData
    Item --> ItemGroupSounds
    Item --> ContentTuning
    Item --> ScalingStatDistribution
    CraftingData --> Item
    CraftingData --> CraftingDifficulty
    CraftingData --> CraftingQuality
    CraftingData --> ItemBonusTree
    Profession --> CraftingData
```

Sources: [definitions/Item.dbd:1-506](), [definitions/CraftingData.dbd:1-158](), [definitions/Profession.dbd:1-200]()

### Item Definition Structure

The `Item` table serves as the foundation for all item data, containing essential properties that define how items behave in the game:

| Field | Type | Purpose |
|-------|------|---------|
| `ClassID` | `int<ItemClass::ClassID>` | Primary item category (weapon, armor, consumable, etc.) |
| `SubclassID` | `int` | Secondary classification within the class |
| `InventoryType` | `int` | Equipment slot designation |
| `Material` | `int<Material::ID>` | Physical material properties |
| `IconFileDataID` | `int<FileData::ID>` | Visual icon reference |
| `MaxDurability` | `int?` | Durability system integration |
| `RequiredLevel` | `int?` | Level gating mechanism |
| `ContentTuningID` | `int<ContentTuning::ID>?` | Dynamic scaling system |

Sources: [definitions/Item.dbd:2-25]()

## Item Classification and Properties

### Item Class System

```mermaid
graph LR
    subgraph "Item Classification Hierarchy"
        ItemClass["`ItemClass
        Primary categories`"]
        ItemSubclass["`ItemSubclass
        Secondary types`"]
        InventoryType["`InventoryType
        Equipment slots`"]
    end
    
    subgraph "Property Systems"
        Material["`Material
        Physical properties`"]
        SheatheType["`SheatheType
        Weapon display`"]
        ItemGroupSounds["`ItemGroupSounds
        Audio feedback`"]
    end
    
    subgraph "Damage & Combat"
        MinDamage["`MinDamage[5]
        Base damage range`"]
        MaxDamage["`MaxDamage[5]
        Maximum damage`"]
        DamageType["`DamageType[5]
        Damage schools`"]
        Resistances["`Resistances[7]
        Resistance values`"]
    end
    
    ItemClass --> ItemSubclass
    ItemSubclass --> InventoryType
    ItemClass --> Material
    ItemClass --> SheatheType
    ItemClass --> ItemGroupSounds
    ItemClass --> MinDamage
    ItemClass --> MaxDamage
    ItemClass --> DamageType
    ItemClass --> Resistances
```

Sources: [definitions/Item.dbd:58-61](), [definitions/Item.dbd:178-182]()

### Evolution of Item Properties

The item system has undergone significant evolution across game versions, with modern implementations supporting advanced features:

**Classic Era (1.13.x)**:
- Basic item properties with simple damage arrays
- Limited durability and material systems
- Simple inventory type classification

**Modern Era (10.0+)**:
- Advanced crafting quality system via `CraftingQualityID`
- Modified crafting reagent support via `ModifiedCraftingReagentItemID`
- Enhanced content tuning integration
- Sophisticated scaling stat distribution

Sources: [definitions/Item.dbd:27-62](), [definitions/Item.dbd:445-506]()

## Crafting and Profession Systems

### Crafting Data Architecture

The crafting system integrates multiple database tables to provide a comprehensive item creation framework:

```mermaid
graph TB
    subgraph "Crafting Input"
        CraftedItemID["`CraftedItemID
        Target item reference`"]
        CraftingDifficultyID["`CraftingDifficultyID
        Skill requirements`"]
        Type["`Type
        Crafting category`"]
    end
    
    subgraph "Skill & Quality"
        CraftingDifficulty["`CraftingDifficulty
        Base difficulty value`"]
        CraftSkillBonusPercent["`CraftSkillBonusPercent
        Skill multipliers`"]
        ReCraftSkillBonusPercent["`ReCraftSkillBonusPercent
        Recraft bonuses`"]
        InspirationSkillBonusPercent["`InspirationSkillBonusPercent
        Inspiration mechanics`"]
    end
    
    subgraph "First Craft Rewards"
        FirstCraftFlagQuestID["`FirstCraftFlagQuestID
        Quest integration`"]
        FirstCraftTreasureID["`FirstCraftTreasureID
        Bonus rewards`"]
        FirstCraftPlayerDataFlagCharacterID["`FirstCraftPlayerDataFlagCharacterID
        Character flags`"]
    end
    
    subgraph "Output Enhancement"
        ItemBonusTreeID["`ItemBonusTreeID
        Item modifications`"]
        CraftedTreasureID["`CraftedTreasureID
        Additional rewards`"]
    end
    
    CraftedItemID --> CraftingDifficulty
    CraftingDifficultyID --> CraftSkillBonusPercent
    Type --> ReCraftSkillBonusPercent
    CraftingDifficulty --> InspirationSkillBonusPercent
    FirstCraftFlagQuestID --> FirstCraftTreasureID
    FirstCraftTreasureID --> FirstCraftPlayerDataFlagCharacterID
    ItemBonusTreeID --> CraftedTreasureID
```

Sources: [definitions/CraftingData.dbd:4-17](), [definitions/CraftingData.dbd:113-129]()

### Profession System Integration

Professions provide the framework for item creation and gathering:

```mermaid
graph LR
    subgraph "Profession Core"
        SkillLineID["`SkillLineID
        Skill system link`"]
        ProfessionEnumValue["`ProfessionEnumValue
        Profession type ID`"]
        ActionTypeEnumValue["`ActionTypeEnumValue
        Craft vs Gather`"]
    end
    
    subgraph "Crafting Mechanics"
        ResourcefulEffectLow["`ResourcefulEffectLow
        Min resource return`"]
        ResourcefulEffectHigh["`ResourcefulEffectHigh
        Max resource return`"]
        MinCraftExtraQtyPct["`MinCraftExtraQtyPct
        Bonus quantity min`"]
        MaxCraftExtraQtyPct["`MaxCraftExtraQtyPct
        Bonus quantity max`"]
    end
    
    subgraph "Advanced Features"
        RecraftSpellID["`RecraftSpellID
        Recraft spell reference`"]
        RecraftModSkillGainPct["`RecraftModSkillGainPct
        Recraft skill gains`"]
        PublicOrderCapacityCurrencyID["`PublicOrderCapacityCurrencyID
        Order system currency`"]
    end
    
    SkillLineID --> ResourcefulEffectLow
    ProfessionEnumValue --> ResourcefulEffectHigh
    ActionTypeEnumValue --> MinCraftExtraQtyPct
    ResourcefulEffectLow --> MaxCraftExtraQtyPct
    RecraftSpellID --> RecraftModSkillGainPct
    RecraftModSkillGainPct --> PublicOrderCapacityCurrencyID
```

Sources: [definitions/Profession.dbd:3-16](), [definitions/Profession.dbd:79-112]()

## Equipment and Inventory Systems

### Inventory Type Classifications

The `InventoryType` field in the Item table determines where equipment can be worn or how it behaves in inventory:

| Inventory Type | Equipment Slot | Notes |
|----------------|----------------|-------|
| 1 | Head | Helmet slot |
| 2 | Neck | Necklace slot |
| 3 | Shoulder | Shoulder armor |
| 4 | Shirt | Cosmetic shirt |
| 5 | Chest | Chest armor |
| 6 | Waist | Belt slot |
| 7 | Legs | Leg armor |
| 8 | Feet | Boot slot |
| 9 | Wrists | Bracer slot |
| 10 | Hands | Glove slot |
| 11 | Finger | Ring slot |
| 12 | Trinket | Trinket slot |
| 13 | Weapon | Main hand weapon |
| 14 | Shield | Off-hand shield |

Sources: [definitions/Item.dbd:50](), [definitions/Item.dbd:89](), [definitions/Item.dbd:167]()

### Equipment Property Systems

```mermaid
graph TB
    subgraph "Physical Properties"
        MaxDurability["`MaxDurability
        Equipment degradation`"]
        Material["`Material
        Physical composition`"]
        SheatheType["`SheatheType
        Weapon display state`"]
    end
    
    subgraph "Combat Properties"
        MinDamage["`MinDamage[5]
        Minimum damage values`"]
        MaxDamage["`MaxDamage[5]
        Maximum damage values`"]
        DamageType["`DamageType[5]
        Damage school types`"]
        Resistances["`Resistances[7]
        Resistance to schools`"]
    end
    
    subgraph "Scaling Systems"
        ScalingStatDistributionID["`ScalingStatDistributionID
        Stat scaling template`"]
        ScalingStatValue["`ScalingStatValue
        Scaling magnitude`"]
        ContentTuningID["`ContentTuningID
        Dynamic level scaling`"]
    end
    
    subgraph "Enhancement Systems"
        RandomSelect["`RandomSelect
        Random property selection`"]
        ItemRandomSuffixGroupID["`ItemRandomSuffixGroupID
        Suffix group reference`"]
        ModifiedCraftingReagentItemID["`ModifiedCraftingReagentItemID
        Crafting modifications`"]
    end
    
    MaxDurability --> MinDamage
    Material --> MaxDamage
    SheatheType --> DamageType
    MinDamage --> Resistances
    ScalingStatDistributionID --> ScalingStatValue
    ScalingStatValue --> ContentTuningID
    RandomSelect --> ItemRandomSuffixGroupID
    ItemRandomSuffixGroupID --> ModifiedCraftingReagentItemID
```

Sources: [definitions/Item.dbd:71](), [definitions/Item.dbd:128-129](), [definitions/Item.dbd:265-267]()

## Item Enhancement and Modification Systems

### Content Tuning Integration

Modern WoW implements dynamic item scaling through the Content Tuning system, allowing items to adjust their properties based on player level and content difficulty:

```mermaid
graph LR
    subgraph "Item Base"
        ItemID["`Item.ID
        Base item definition`"]
        RequiredLevel["`RequiredLevel
        Minimum level requirement`"]
    end
    
    subgraph "Scaling Framework"
        ContentTuningID["`ContentTuningID
        Scaling configuration`"]
        ScalingStatDistributionID["`ScalingStatDistributionID
        Stat distribution template`"]
        ScalingStatValue["`ScalingStatValue
        Scaling multiplier`"]
    end
    
    subgraph "Enhancement Systems"
        ItemBonusTreeID["`ItemBonusTreeID
        Bonus modifications`"]
        CraftingQualityID["`CraftingQualityID
        Crafted item quality`"]
        ModifiedCraftingReagentItemID["`ModifiedCraftingReagentItemID
        Reagent modifications`"]
    end
    
    ItemID --> RequiredLevel
    RequiredLevel --> ContentTuningID
    ContentTuningID --> ScalingStatDistributionID
    ScalingStatDistributionID --> ScalingStatValue
    ItemBonusTreeID --> CraftingQualityID
    CraftingQualityID --> ModifiedCraftingReagentItemID
```

Sources: [definitions/Item.dbd:22](), [definitions/Item.dbd:97-98](), [definitions/Item.dbd:235-236](), [definitions/CraftingData.dbd:14]()

### Random Property Systems

Items can have randomized properties through several mechanisms:

**Random Select System**:
- `RandomSelect` field determines random property application
- `ItemRandomSuffixGroupID` links to suffix property groups
- Provides variability in item stats and effects

**Crafting Quality System**:
- `CraftingQualityID` determines the quality tier of crafted items
- Higher quality provides enhanced stats and properties
- Integrated with profession skill and crafting difficulty

Sources: [definitions/Item.dbd:92-93](), [definitions/Item.dbd:228-230](), [definitions/CraftingData.dbd:23]()

## Audio and Visual Integration

### Item Presentation Systems

Items integrate with the game's audio-visual systems through several reference fields:

```mermaid
graph TB
    subgraph "Visual Systems"
        IconFileDataID["`IconFileDataID
        Item icon reference`"]
        DisplayInfoID["`DisplayInfoID
        3D model reference`"]
    end
    
    subgraph "Audio Systems"
        ItemGroupSoundsID["`ItemGroupSoundsID
        Sound effect group`"]
        Sound_override_subclassID["`Sound_override_subclassID
        Subclass sound override`"]
    end
    
    subgraph "Material Properties"
        Material["`Material
        Physical material type`"]
        SheatheType["`SheatheType
        Weapon sheathing behavior`"]
    end
    
    IconFileDataID --> DisplayInfoID
    ItemGroupSoundsID --> Sound_override_subclassID
    Material --> SheatheType
```

Sources: [definitions/Item.dbd:4](), [definitions/Item.dbd:11](), [definitions/Item.dbd:6](), [definitions/Item.dbd:8-9]()

The item system provides comprehensive support for equipment, crafting, and enhancement mechanics through its interconnected database definitions. The evolution from simple property systems to complex crafting and scaling mechanisms demonstrates the system's adaptability to changing game requirements across multiple expansion releases.

---

# Page: Spell & Combat Systems

# Spell & Combat Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [definitions/BattlemasterList.dbd](definitions/BattlemasterList.dbd)
- [definitions/ChrClassUIChrModelInfo.dbd](definitions/ChrClassUIChrModelInfo.dbd)
- [definitions/CreatureXUiWidgetSet.dbd](definitions/CreatureXUiWidgetSet.dbd)
- [definitions/GarrSpecialization.dbd](definitions/GarrSpecialization.dbd)
- [definitions/GarrTalentSocketProperties.dbd](definitions/GarrTalentSocketProperties.dbd)
- [definitions/MawPower.dbd](definitions/MawPower.dbd)
- [definitions/PowerType.dbd](definitions/PowerType.dbd)
- [definitions/RacialMounts.dbd](definitions/RacialMounts.dbd)
- [definitions/SkillLine.dbd](definitions/SkillLine.dbd)
- [definitions/SkillLineAbility.dbd](definitions/SkillLineAbility.dbd)
- [definitions/Soulbind.dbd](definitions/Soulbind.dbd)
- [definitions/SoulbindConduit.dbd](definitions/SoulbindConduit.dbd)
- [definitions/SoulbindConduitItem.dbd](definitions/SoulbindConduitItem.dbd)
- [definitions/SoulbindConduitRank.dbd](definitions/SoulbindConduitRank.dbd)
- [definitions/Spell.dbd](definitions/Spell.dbd)
- [definitions/SpellChainEffects.dbd](definitions/SpellChainEffects.dbd)
- [definitions/SpellFlyout.dbd](definitions/SpellFlyout.dbd)
- [definitions/SpellLevels.dbd](definitions/SpellLevels.dbd)
- [definitions/SpellMisc.dbd](definitions/SpellMisc.dbd)
- [definitions/SpellProcsPerMinuteMod.dbd](definitions/SpellProcsPerMinuteMod.dbd)
- [definitions/SpellVisual.dbd](definitions/SpellVisual.dbd)
- [definitions/SpellVisualKitAreaModel.dbd](definitions/SpellVisualKitAreaModel.dbd)
- [definitions/SpellVisualMissile.dbd](definitions/SpellVisualMissile.dbd)
- [definitions/TalentTab.dbd](definitions/TalentTab.dbd)
- [definitions/UIChromieTimeExpansionInfo.dbd](definitions/UIChromieTimeExpansionInfo.dbd)
- [definitions/VehicleUIIndicator.dbd](definitions/VehicleUIIndicator.dbd)

</details>



This document covers the database definitions for World of Warcraft's spell and combat mechanics, including spell properties, visual effects, power systems, and ability relationships. These definitions control how spells behave, appear, and interact with character progression systems.

For character class abilities and specializations, see [Character Systems](#5.1). For item-based combat mechanics, see [Item & Equipment Systems](#5.3).

## Core Spell Architecture

The spell system is built around a modular architecture where spell properties are distributed across multiple interconnected tables. The primary entry point is the `Spell` table, which references numerous auxiliary tables for specific functionality.

```mermaid
graph TD
    Spell["Spell"] --> SpellMisc["SpellMisc"]
    Spell --> SpellLevels["SpellLevels"]
    SpellMisc --> SpellVisual["SpellVisual"]
    SpellMisc --> SpellDuration["SpellDuration"]
    SpellMisc --> SpellRange["SpellRange"]
    SpellMisc --> SpellCastTimes["SpellCastTimes"]
    SpellMisc --> ContentTuning["ContentTuning"]
    SpellMisc --> PlayerCondition["PlayerCondition"]
    SpellVisual --> SpellVisualKit["SpellVisualKit"]
    SpellVisual --> SpellVisualMissile["SpellVisualMissile"]
    SkillLineAbility --> Spell
    SkillLineAbility --> SkillLine["SkillLine"]
    PowerType --> Spell
```

**Core Spell Data Structure**

The `SpellMisc` table serves as the central hub for spell properties, containing essential gameplay mechanics:

| Property | Purpose | Reference |
|----------|---------|-----------|
| `CastingTimeIndex` | Links to spell cast times | `SpellCastTimes::ID` |
| `DurationIndex` | Links to spell durations | `SpellDuration::ID` |
| `RangeIndex` | Links to spell ranges | `SpellRange::ID` |
| `SchoolMask` | Spell school (Fire, Frost, etc.) | Bitmask |
| `Attributes` | Spell behavior flags | Array of 14-16 integers |
| `ContentTuningID` | Scaling and difficulty | `ContentTuning::ID` |

Sources: [definitions/SpellMisc.dbd:1-25](), [definitions/Spell.dbd:1-50]()

## Visual Effects System

The spell visual system manages all graphical aspects of spells through a hierarchical structure of visual kits and effects.

```mermaid
graph LR
    SpellVisual --> PrecastKit["PrecastKit"]
    SpellVisual --> CastKit["CastKit"] 
    SpellVisual --> ImpactKit["ImpactKit"]
    SpellVisual --> StateKit["StateKit"]
    SpellVisual --> ChannelKit["ChannelKit"]
    SpellVisual --> MissileSystem["Missile System"]
    
    MissileSystem --> SpellVisualMissileSetID["SpellVisualMissileSetID"]
    MissileSystem --> MissileTargetingKit["MissileTargetingKit"]
    MissileSystem --> MissileCastOffset["MissileCastOffset"]
    MissileSystem --> MissileImpactOffset["MissileImpactOffset"]
    
    SpellVisualMissile --> SpellVisualEffectName["SpellVisualEffectName"]
    SpellVisualMissile --> SpellMissileMotion["SpellMissileMotion"]
    SpellVisualMissile --> AnimKit["AnimKit"]
```

**Visual Effect Phases**

Each spell visual is composed of multiple phase-specific kits:

- **PrecastKit**: Visual effects during spell preparation
- **CastKit**: Effects during casting animation  
- **ImpactKit**: Effects when spell hits target
- **StateKit**: Persistent effects while spell is active
- **ChannelKit**: Effects during channeled spells

**Missile System Properties**

For projectile spells, the missile system defines trajectory and behavior:

| Property | Type | Purpose |
|----------|------|---------|
| `MissileAttachment` | `int` | Source attachment point |
| `MissileDestinationAttachment` | `int` | Target attachment point |
| `MissileCastOffset` | `float[3]` | 3D offset from source |
| `MissileImpactOffset` | `float[3]` | 3D offset at destination |
| `MissileFollowGroundHeight` | `int` | Ground-following behavior |

Sources: [definitions/SpellVisual.dbd:17-75](), [definitions/SpellVisualMissile.dbd:1-23]()

## Power and Resource Systems

The power system defines various resource types that spells consume or generate, supporting diverse class mechanics.

```mermaid
graph TD
    PowerType --> PowerTypeEnum["PowerTypeEnum"]
    PowerType --> RegenSystem["Regeneration System"]
    PowerType --> DisplaySystem["Display System"]
    
    RegenSystem --> RegenPeace["RegenPeace"]
    RegenSystem --> RegenCombat["RegenCombat"] 
    RegenSystem --> RegenInterruptTimeMS["RegenInterruptTimeMS"]
    
    DisplaySystem --> NameGlobalStringTag["NameGlobalStringTag"]
    DisplaySystem --> CostGlobalStringTag["CostGlobalStringTag"]
    DisplaySystem --> DisplayModifier["DisplayModifier"]
    
    SpellMisc --> PowerType
```

**Power Type Configuration**

Each power type is configured with specific regeneration and display properties:

| Property | Purpose | Example Values |
|----------|---------|----------------|
| `PowerTypeEnum` | Core power type identifier | 0=Mana, 1=Rage, 2=Focus |
| `MaxBasePower` | Maximum power capacity | 100000 (mana), 100 (rage) |
| `RegenPeace` | Out-of-combat regen rate | 0.02 (mana), -25.0 (rage) |
| `RegenCombat` | In-combat regen rate | 0.01 (mana), -12.5 (rage) |
| `RegenInterruptTimeMS` | Regen delay after damage | 5000ms (mana) |

The system supports both positive regeneration (mana) and decay mechanics (rage), with different rates for combat and non-combat states.

Sources: [definitions/PowerType.dbd:1-27]()

## Skill Integration System

Spells are integrated into character progression through the skill line system, which manages class abilities, professions, and specializations.

```mermaid
graph LR
    SkillLine --> SkillLineAbility
    SkillLineAbility --> Spell
    SkillLineAbility --> ClassMask["ClassMask"]
    SkillLineAbility --> RaceMask["RaceMask"] 
    SkillLineAbility --> AcquireMethod["AcquireMethod"]
    SkillLineAbility --> MinSkillLineRank["MinSkillLineRank"]
    SkillLineAbility --> TradeSkillCategory["TradeSkillCategory"]
    
    SkillLine --> CategoryID["SkillLineCategory"]
    SkillLine --> SkillType["SkillType"]
    SkillLine --> ParentSkillLineID["ParentSkillLineID"]
```

**Skill Line Types**

The `SkillType` field categorizes different progression systems:

| Type | Name | Purpose |
|------|------|---------|
| 0 | Class | Core class abilities |
| 1 | Special | Unique/event skills |
| 2 | Racial | Race-specific abilities |
| 3 | Primary Profession | Crafting/gathering (talent tree) |
| 4 | Secondary Profession | Cooking, first aid, etc. |

**Ability Acquisition Methods**

The `AcquireMethod` field in `SkillLineAbility` determines how players learn spells:

- Automatic learning based on class/race
- Trainer-taught abilities
- Item-granted spells
- Quest rewards

Sources: [definitions/SkillLineAbility.dbd:1-25](), [definitions/SkillLine.dbd:1-27]()

## Combat Mechanics Integration

The spell system integrates with various combat mechanics through cross-references and conditional systems.

```mermaid
graph TD
    BattlemasterList --> Map["Map::ID"]
    BattlemasterList --> PlayerCondition["PlayerCondition::ID"]
    BattlemasterList --> PvPSystem["PvP/Instance System"]
    
    UIChromieTimeExpansionInfo --> SpellID["Spell::ID"]
    UIChromieTimeExpansionInfo --> ContentTuning["ContentTuning::ID"]
    UIChromieTimeExpansionInfo --> PlayerCondition
    
    SpellMisc --> DifficultyID["Difficulty::ID"]
    SpellMisc --> ContentTuning
    SpellMisc --> ShowFutureSpellPlayerConditionID["PlayerCondition::ID"]
```

**PvP and Instance Integration**

The `BattlemasterList` connects spells to battlegrounds and instances:

| Property | Purpose |
|----------|---------|
| `InstanceType` | Battleground vs Arena |
| `MinLevel`/`MaxLevel` | Level restrictions |
| `Required_Player_Condition_ID` | Prerequisite conditions |
| `MapID` | Associated maps/zones |

**Content Scaling**

Spells scale with content through the `ContentTuning` system, allowing the same spell to behave differently across difficulty levels and expansions.

Sources: [definitions/BattlemasterList.dbd:1-47](), [definitions/UIChromieTimeExpansionInfo.dbd:1-27]()

## Shadowlands Specialized Systems

The Shadowlands expansion introduced specialized spell-related systems for covenant mechanics.

```mermaid
graph LR
    Soulbind --> GarrTalentTree["GarrTalentTree::ID"]
    Soulbind --> Covenant["Covenant::ID"]
    
    SoulbindConduit --> SpellID["Spell::ID"]
    SoulbindConduit --> ConduitType["ConduitType"]
    SoulbindConduit --> CovenantID["Covenant::ID"]
    SoulbindConduit --> SpecSetID["SpecSetMember::SpecSet"]
    
    SoulbindConduitRank --> SoulbindConduit
    SoulbindConduitRank --> SpellID
    SoulbindConduitRank --> AuraPointsOverride["AuraPointsOverride"]
    
    MawPower --> SpellID
    MawPower --> MawPowerRarity["MawPowerRarity::ID"]
```

**Conduit System**

Conduits provide passive spell modifications with three types:

| ConduitType | Purpose |
|-------------|---------|
| 0 | Finesse - Utility improvements |
| 1 | Potency - Damage/healing increases |  
| 2 | Endurance - Survivability bonuses |

Each conduit ranks up through `SoulbindConduitRank`, modifying the base spell with `AuraPointsOverride` values.

**Maw Powers**

The Maw power system provides temporary spell modifications for Torghast content, with rarity-based effects.

Sources: [definitions/SoulbindConduit.dbd:1-8](), [definitions/SoulbindConduitRank.dbd:1-6](), [definitions/Soulbind.dbd:1-9](), [definitions/MawPower.dbd:1-5]()

## Advanced Visual Effects

Complex spell visuals utilize specialized effect systems for enhanced graphical presentation.

```mermaid
graph TD
    SpellChainEffects --> SegmentSystem["Segment System"]
    SpellChainEffects --> JointSystem["Joint System"] 
    SpellChainEffects --> TextureSystem["Texture System"]
    
    SegmentSystem --> AvgSegLen["AvgSegLen"]
    SegmentSystem --> SegDuration["SegDuration"]
    SegmentSystem --> SegDelay["SegDelay"]
    
    JointSystem --> JointCount["JointCount"]
    JointSystem --> JointOffsetRadius["JointOffsetRadius"]
    JointSystem --> JointsPerMinorJoint["JointsPerMinorJoint"]
    
    TextureSystem --> TexCoordScale["TexCoordScale"]
    TextureSystem --> NoiseScale["NoiseScale"]
    TextureSystem --> Width["Width"]
```

**Chain Effect Parameters**

Chain lightning and similar effects use sophisticated geometry systems:

- **Segment System**: Controls individual chain links with duration and delay
- **Joint System**: Manages connection points and branching
- **Texture System**: Handles visual scaling and noise for realistic lightning

This system enables dynamic, procedural chain effects that adapt to target positions and environmental constraints.

Sources: [definitions/SpellChainEffects.dbd:1-15]()

---

# Page: Content & Progression Systems

# Content & Progression Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [definitions/Achievement.dbd](definitions/Achievement.dbd)
- [definitions/AreaTable.dbd](definitions/AreaTable.dbd)
- [definitions/BankTab.dbd](definitions/BankTab.dbd)
- [definitions/BarberShopStyle.dbd](definitions/BarberShopStyle.dbd)
- [definitions/CameraMode.dbd](definitions/CameraMode.dbd)
- [definitions/CharTitles.dbd](definitions/CharTitles.dbd)
- [definitions/ChatChannels.dbd](definitions/ChatChannels.dbd)
- [definitions/CreatureDifficulty.dbd](definitions/CreatureDifficulty.dbd)
- [definitions/CreatureType.dbd](definitions/CreatureType.dbd)
- [definitions/Criteria.dbd](definitions/Criteria.dbd)
- [definitions/DecalProperties.dbd](definitions/DecalProperties.dbd)
- [definitions/ExpectedStat.dbd](definitions/ExpectedStat.dbd)
- [definitions/FactionGroup.dbd](definitions/FactionGroup.dbd)
- [definitions/FactionTemplate.dbd](definitions/FactionTemplate.dbd)
- [definitions/Holidays.dbd](definitions/Holidays.dbd)
- [definitions/ItemSetSpell.dbd](definitions/ItemSetSpell.dbd)
- [definitions/MapDifficultyRedirect.dbd](definitions/MapDifficultyRedirect.dbd)
- [definitions/ModelFileData.dbd](definitions/ModelFileData.dbd)
- [definitions/ModifierTree.dbd](definitions/ModifierTree.dbd)
- [definitions/SoundKitAdvanced.dbd](definitions/SoundKitAdvanced.dbd)
- [definitions/SpellShapeshiftForm.dbd](definitions/SpellShapeshiftForm.dbd)
- [definitions/SpellVisualEffectName.dbd](definitions/SpellVisualEffectName.dbd)
- [definitions/SpellVisualKit.dbd](definitions/SpellVisualKit.dbd)
- [definitions/Weather.dbd](definitions/Weather.dbd)

</details>



This document covers the database definitions and systems that manage player progression, achievements, content difficulty scaling, and time-based events in World of Warcraft. These systems work together to provide structured goals, appropriate challenge levels, and seasonal variety in gameplay experiences.

For information about quest-specific mechanics, see [World & Navigation Systems](#5.2). For character-level progression and class systems, see [Character Systems](#5.1).

## Achievement System

The achievement system provides structured goals and rewards for player accomplishments across all aspects of the game. The core entity is defined in `Achievement.dbd`, which contains comprehensive metadata for each achievement.

### Achievement Structure

```mermaid
graph TD
    Achievement["Achievement"] --> Category["Achievement_Category"]
    Achievement --> CriteriaTree["CriteriaTree"]
    Achievement --> Reward["RewardItemID"]
    Achievement --> Icon["IconFileID"]
    Achievement --> Instance["Map Instance"]
    Achievement --> Covenant["Covenant"]
    Achievement --> DisplaySeason["DisplaySeason"]
    
    CriteriaTree --> Criteria["Individual Criteria"]
    Category --> ParentCategory["Parent Category"]
    Achievement --> Supercedes["Superseded Achievement"]
    Achievement --> SharesCriteria["Shared Criteria Achievement"]
```

Key achievement properties include:

| Field | Purpose | Type |
|-------|---------|------|
| `Title_lang` | Localized achievement name | locstring |
| `Description_lang` | Localized description | locstring |
| `Category` | Organization category | Achievement_Category::ID |
| `Points` | Achievement point value | int |
| `Criteria_tree` | Completion requirements | CriteriaTree::ID |
| `Flags` | Behavior flags | int |
| `RewardItemID` | Optional item reward | Item::ID |
| `CovenantID` | Covenant restriction | Covenant::ID |

**Sources:** [definitions/Achievement.dbd:1-519]()

### Achievement Visibility and Timing

Achievements support sophisticated visibility controls through several mechanisms:

- **Display Seasons**: `HiddenBeforeDisplaySeason` controls when achievements become visible in the UI
- **Legacy Timing**: `LegacyAfterTimeEvent` automatically moves achievements to legacy categories after specific events
- **Faction Restrictions**: `Faction` field limits availability to Alliance (1) or Horde (2)
- **Instance Association**: `Instance_ID` links achievements to specific dungeons or raids

### Achievement Categories and Organization

The achievement system uses hierarchical categories for organization, with `Ui_order` controlling display sequence within categories. The `Supercedes` field allows newer achievements to replace older ones while maintaining historical records.

**Sources:** [definitions/Achievement.dbd:422-423](), [definitions/Achievement.dbd:40-48]()

## Content Difficulty & Scaling

The content difficulty system manages how creatures and encounters scale across different content types and player levels. This is primarily handled through `CreatureDifficulty.dbd`.

### Difficulty Scaling Architecture

```mermaid
graph TD
    CreatureDifficulty["CreatureDifficulty"] --> Creature["Creature::ID"]
    CreatureDifficulty --> ContentTuning["ContentTuning::ID"]
    CreatureDifficulty --> FactionTemplate["FactionTemplate::ID"]
    CreatureDifficulty --> Difficulty["Difficulty::ID"]
    
    ContentTuning --> LevelRange["Level Min/Max"]
    ContentTuning --> Expansion["ExpansionID"]
    
    Flags["Flags[8]"] --> CreatureDifficulty
    LevelRandomness["Level Randomness Fields"] --> CreatureDifficulty
```

### Difficulty Components

The creature difficulty system manages several key aspects:

| Component | Purpose | Fields |
|-----------|---------|--------|
| Level Scaling | Defines creature level ranges | `MinLevel`, `MaxLevel` |
| Content Tuning | Links to scaling algorithms | `ContentTuningID` |
| Faction Behavior | Controls creature allegiances | `FactionTemplateID` |
| Randomization | Adds level variance | `Field_9_0_1_35522_003Min/Max` |
| Flags | Behavior modifiers | `Flags[8]` array |

### Expansion-Specific Scaling

Different expansions use varying approaches to difficulty scaling, evident in the evolution of the schema. Modern builds include sophisticated content tuning systems, while earlier versions relied on simpler level ranges.

**Sources:** [definitions/CreatureDifficulty.dbd:1-276](), [definitions/CreatureDifficulty.dbd:175-181]()

## Seasonal & Event Content

The holiday and event system manages time-based content through `Holidays.dbd`, providing calendar integration and regional control for seasonal events.

### Holiday System Architecture

```mermaid
graph TD
    Holidays["Holidays"] --> HolidayNames["HolidayNames::ID"]
    Holidays --> HolidayDescriptions["HolidayDescriptions::ID"]
    Holidays --> Calendar["Calendar Integration"]
    Holidays --> Textures["TextureFileDataID[3]"]
    Holidays --> WorldState["WorldStateExpression"]
    
    Calendar --> Duration["Duration[10]"]
    Calendar --> Date["Date[16/26]"]
    Calendar --> CalendarFlags["CalendarFlags[10]"]
    Calendar --> Region["Region Mask"]
    
    Timing["Timing Control"] --> Looping["Looping"]
    Timing --> Priority["Priority"]
    Timing --> Flags["Display Flags"]
```

### Event Timing and Regional Control

Holiday events support complex timing patterns:

- **Duration Arrays**: Multiple duration values for different phases
- **Date Arrays**: Support for multiple start/end dates
- **Regional Masks**: Control availability by region (US, EU, KR, etc.)
- **Calendar Integration**: Faction-specific visibility (Alliance/Horde)
- **Looping Behavior**: Automatic recurring events

### Display and UI Integration

Events integrate with the game calendar through several mechanisms:

| Field | Purpose | Values |
|-------|---------|--------|
| `CalendarFilterType` | UI filtering category | int |
| `Priority` | Display ordering | int |
| `Flags` | Visibility controls | Regionwide, Hidden, etc. |
| `WorldStateExpressionID` | Dynamic availability | WorldStateExpression::ID |

**Sources:** [definitions/Holidays.dbd:1-15](), [definitions/Holidays.dbd:32-45]()

## System Integration

Content and progression systems integrate extensively with other game systems to provide cohesive player experiences.

### Cross-System Dependencies

```mermaid
graph TD
    subgraph "Content Systems"
        Achievement["Achievement"]
        CreatureDifficulty["CreatureDifficulty"]
        Holidays["Holidays"]
    end
    
    subgraph "Character Systems"
        Covenant["Covenant"]
        PlayerCondition["PlayerCondition"]
        ChrSpecialization["ChrSpecialization"]
    end
    
    subgraph "World Systems"
        Map["Map"]
        AreaTable["AreaTable"]
        Instance["Instance"]
    end
    
    subgraph "Item Systems"
        Item["Item"]
        ItemSet["ItemSet"]
    end
    
    Achievement --> Covenant
    Achievement --> Map
    Achievement --> Item
    CreatureDifficulty --> Map
    CreatureDifficulty --> PlayerCondition
    Holidays --> AreaTable
```

### Achievement Integration Points

- **Character Progression**: Achievements link to covenants, specializations, and player conditions
- **World Content**: Instance-specific achievements tie into map and area systems
- **Item Rewards**: Achievement rewards integrate with the item system
- **Seasonal Content**: Holiday achievements appear and disappear based on calendar events

### Content Scaling Integration

- **World Scaling**: Creature difficulties adapt to content tuning across different zones
- **Instance Scaling**: Dungeon and raid difficulties scale based on group composition and selected difficulty
- **Player Conditions**: Scaling systems consider player states and progression levels

**Sources:** [definitions/Achievement.dbd:350-351](), [definitions/CreatureDifficulty.dbd:9-12](), [definitions/Holidays.dbd:15]()

---

# Page: Content Scaling & Tuning

# Content Scaling & Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [definitions/ContentTuning.dbd](definitions/ContentTuning.dbd)
- [definitions/CreatureDisplayInfo.dbd](definitions/CreatureDisplayInfo.dbd)
- [definitions/CreatureFamily.dbd](definitions/CreatureFamily.dbd)
- [definitions/CreatureModelData.dbd](definitions/CreatureModelData.dbd)
- [definitions/GarrFollower.dbd](definitions/GarrFollower.dbd)
- [definitions/Resistances.dbd](definitions/Resistances.dbd)
- [definitions/Stationery.dbd](definitions/Stationery.dbd)
- [definitions/Talent.dbd](definitions/Talent.dbd)
- [definitions/TerrainType.dbd](definitions/TerrainType.dbd)
- [definitions/WeaponImpactSounds.dbd](definitions/WeaponImpactSounds.dbd)
- [definitions/ZoneLight.dbd](definitions/ZoneLight.dbd)

</details>



This document covers the database definitions and systems that manage content difficulty scaling and tuning in World of Warcraft. The Content Scaling & Tuning system determines how creature stats, experience rewards, and other game mechanics scale based on player level, expansion content, and instance difficulty settings.

For information about character progression systems that interact with scaling, see [Character Systems](#5.1). For item level scaling mechanics, see [Item & Equipment Systems](#5.3).

## Core ContentTuning System

The `ContentTuning` table serves as the central hub for defining how content scales across different levels and difficulties. Each `ContentTuning` record establishes the parameters for a specific scaling context, such as a dungeon, zone, or expansion.

```mermaid
erDiagram
    ContentTuning {
        int ID
        int Flags
        int MinLevelSquish
        int MaxLevelSquish
        int ExpansionID
        int MinLevelScalingOffset
        int MaxLevelScalingOffset
        int AllowedMinOffset
        int AllowedMaxOffset
        int LfgMinLevel
        int LfgMaxLevel
        int ILevel
        float XpMultQuest
        int HPScalingCurveID
        int DMGScalingCurveID
        int HPPrimaryStatScalingCurveID
        int DMGPrimaryStatScalingCurveID
    }
    
    ContentTuning ||--o{ Creature : "scales_stats"
    ContentTuning ||--o{ Quest : "modifies_xp"
    ContentTuning ||--|| Curve : "uses_scaling_curves"
    ContentTuning ||--|| ExpectedStatMod : "references"
```

**Sources:** [definitions/ContentTuning.dbd:1-368]()

## Level Scaling Mechanics

The level scaling system uses several key mechanisms to adjust content difficulty:

### Squish Levels and Offsets

The `MinLevelSquish` and `MaxLevelSquish` fields define the base level range for content, while scaling offsets provide fine-tuned adjustments:

```mermaid
flowchart TD
    PlayerLevel["Player Level"] --> LevelCheck{"Within Squish Range?"}
    LevelCheck -->|Yes| ApplyOffsets["Apply Scaling Offsets"]
    LevelCheck -->|No| ClampLevel["Clamp to Min/Max"]
    
    ApplyOffsets --> MinOffset["MinLevelScalingOffset"]
    ApplyOffsets --> MaxOffset["MaxLevelScalingOffset"]
    
    MinOffset --> EffectiveLevel["Effective Scaling Level"]
    MaxOffset --> EffectiveLevel
    ClampLevel --> EffectiveLevel
    
    EffectiveLevel --> ScalingCurves["Apply HP/DMG Curves"]
    ScalingCurves --> FinalStats["Final Creature Stats"]
```

**Sources:** [definitions/ContentTuning.dbd:4-5, 9-10]()

### Scaling Curves

The system employs multiple curve types for different scaling aspects:

| Curve Type | Purpose | Field Name |
|------------|---------|------------|
| HP Scaling | Base health scaling | `HPScalingCurveID` |
| Damage Scaling | Base damage scaling | `DMGScalingCurveID` |
| HP Primary Stat | Additional HP based on player stats | `HPPrimaryStatScalingCurveID` |
| DMG Primary Stat | Additional damage based on player stats | `DMGPrimaryStatScalingCurveID` |

**Sources:** [definitions/ContentTuning.dbd:18-19, 27-28]()

## Creature and Model Scaling

### Creature Display Scaling

Creature visual scaling is managed through the `CreatureDisplayInfo` and `CreatureModelData` systems:

```mermaid
graph LR
    CreatureDisplayInfo["CreatureDisplayInfo"] --> ModelID["ModelID"]
    ModelID --> CreatureModelData["CreatureModelData"]
    
    CreatureModelData --> ModelScale["ModelScale"]
    CreatureModelData --> WorldEffectScale["WorldEffectScale"]
    CreatureModelData --> AttachedEffectScale["AttachedEffectScale"]
    CreatureModelData --> TamedPetBaseScale["TamedPetBaseScale"]
    
    ContentTuning --> StatScaling["Stat Scaling"]
    StatScaling --> CreatureDisplayInfo
```

**Sources:** [definitions/CreatureDisplayInfo.dbd:6](), [definitions/CreatureModelData.dbd:6, 21-23, 29]()

### Pet and Mount Scaling

Creature families define scaling parameters for tameable pets:

```mermaid
flowchart TD
    CreatureFamily["CreatureFamily"] --> MinScale["MinScale"]
    CreatureFamily --> MaxScale["MaxScale"]
    CreatureFamily --> MinScaleLevel["MinScaleLevel"]
    CreatureFamily --> MaxScaleLevel["MaxScaleLevel"]
    
    PlayerLevel["Player Level"] --> ScaleCalculation{"Calculate Scale"}
    MinScale --> ScaleCalculation
    MaxScale --> ScaleCalculation
    MinScaleLevel --> ScaleCalculation
    MaxScaleLevel --> ScaleCalculation
    
    ScaleCalculation --> FinalPetScale["Final Pet Scale"]
```

**Sources:** [definitions/CreatureFamily.dbd:3-6]()

## Content Flags and Modifiers

The `Flags` field in `ContentTuning` controls various scaling behaviors:

| Flag Value | Behavior Description |
|------------|---------------------|
| 0x2 | Add expansion max level to MaxLevelSquish |
| 0x4 | Non-Scaling content |
| 0x8 | Favors Horde (use max level for Alliance) |
| 0x10 | Favors Alliance (use max level for Horde) |
| 0x20 | Reserved/Unknown behavior |

**Sources:** [definitions/ContentTuning.dbd:3]()

## LFG Integration

The system includes specific fields for Looking For Group (LFG) systems:

```mermaid
graph TD
    ContentTuning --> LfgMinLevel["LfgMinLevel"]
    ContentTuning --> LfgMaxLevel["LfgMaxLevel"]
    ContentTuning --> ILevel["ILevel (Min Gear)"]
    ContentTuning --> AllowedMaxOffset["AllowedMaxOffset"]
    
    AllowedMaxOffset --> LfgMaxCalculation["LfgMaxLevel = MaxLevelSquish + AllowedMaxOffset"]
    LfgMinLevel --> QueueRequirements["LFG Queue Requirements"]
    LfgMaxLevel --> QueueRequirements
    ILevel --> QueueRequirements
```

**Sources:** [definitions/ContentTuning.dbd:13-16]()

## Experience and Reward Scaling

Quest experience scaling is controlled through the `XpMultQuest` field, which provides a multiplier for experience rewards within the content tuning context.

**Sources:** [definitions/ContentTuning.dbd:17]()

## Evolution Across Game Versions

The `ContentTuning` system has evolved significantly across different WoW expansions:

### Early Implementations (8.0.1)
- Basic level squish functionality with flags and min/max levels
- Simple expected stat modifications

### Shadowlands Era (9.0.1+)
- Addition of expansion-specific scaling with `ExpansionID`
- Introduction of scaling offsets for fine-tuned control
- LFG integration fields

### Modern Implementation (10.2.7+)
- Advanced curve-based scaling with HP/DMG curves
- Primary stat scaling curves for more sophisticated difficulty tuning
- Quest experience multipliers

**Sources:** [definitions/ContentTuning.dbd:92-368]()

---

# Page: UI & Event Systems

# UI & Event Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [definitions/AzeriteEssence.dbd](definitions/AzeriteEssence.dbd)
- [definitions/AzeriteEssencePower.dbd](definitions/AzeriteEssencePower.dbd)
- [definitions/BattlePetSpeciesXAbility.dbd](definitions/BattlePetSpeciesXAbility.dbd)
- [definitions/BroadcastText.dbd](definitions/BroadcastText.dbd)
- [definitions/Campaign.dbd](definitions/Campaign.dbd)
- [definitions/CharStartKit.dbd](definitions/CharStartKit.dbd)
- [definitions/ChrRacesPing.dbd](definitions/ChrRacesPing.dbd)
- [definitions/ContentTuningXExpected.dbd](definitions/ContentTuningXExpected.dbd)
- [definitions/CreatureSoundData.dbd](definitions/CreatureSoundData.dbd)
- [definitions/DissolveEffect.dbd](definitions/DissolveEffect.dbd)
- [definitions/EmotesTextSound.dbd](definitions/EmotesTextSound.dbd)
- [definitions/GarrType.dbd](definitions/GarrType.dbd)
- [definitions/GossipNPCOption.dbd](definitions/GossipNPCOption.dbd)
- [definitions/GossipNPCOptionDisplayInfo.dbd](definitions/GossipNPCOptionDisplayInfo.dbd)
- [definitions/Languages.dbd](definitions/Languages.dbd)
- [definitions/LiquidTypeXTexture.dbd](definitions/LiquidTypeXTexture.dbd)
- [definitions/LockType.dbd](definitions/LockType.dbd)
- [definitions/MapChallengeModeAffixCriteria.dbd](definitions/MapChallengeModeAffixCriteria.dbd)
- [definitions/MythicPlusSeason.dbd](definitions/MythicPlusSeason.dbd)
- [definitions/NamesProfanity.dbd](definitions/NamesProfanity.dbd)
- [definitions/NamesReserved.dbd](definitions/NamesReserved.dbd)
- [definitions/PlayerCompanionInfo.dbd](definitions/PlayerCompanionInfo.dbd)
- [definitions/PvpSeason.dbd](definitions/PvpSeason.dbd)
- [definitions/PvpSeasonRewardLevels.dbd](definitions/PvpSeasonRewardLevels.dbd)
- [definitions/RibbonQuality.dbd](definitions/RibbonQuality.dbd)
- [definitions/SoulbindUIDisplayInfo.dbd](definitions/SoulbindUIDisplayInfo.dbd)
- [definitions/UIEventToast.dbd](definitions/UIEventToast.dbd)
- [definitions/WarbandScene.dbd](definitions/WarbandScene.dbd)
- [definitions/WarbandSceneAnimation.dbd](definitions/WarbandSceneAnimation.dbd)
- [definitions/WarbandScenePlacement.dbd](definitions/WarbandScenePlacement.dbd)

</details>



This document covers the user interface components, event notification systems, and interactive presentation layers that manage player-facing elements in World of Warcraft. These systems handle everything from toast notifications and campaign progress displays to character creation visuals and NPC interaction interfaces.

For information about the underlying game mechanics that drive these UI systems, see [Content & Progression Systems](#5.5). For spell visual effects and combat-related displays, see [Spell & Combat Systems](#5.4).

## Overview

The UI & Event Systems encompass several interconnected subsystems that manage how game state and events are presented to players:

- **Event Notification System** - Toast messages, alerts, and feedback systems
- **Campaign & Quest UI** - Progress tracking, objectives, and narrative presentation
- **Character Presentation** - Creation screens, covenant displays, and customization interfaces
- **Interactive Systems** - NPC gossip, dialogue, and option selection
- **Scene Management** - Environmental scenes, camera positioning, and atmospheric presentation

## Event Notification Architecture

The event notification system provides real-time feedback to players through toast messages and broadcast text. The core system is built around `UIEventToast` definitions that specify when, how, and what to display.

```mermaid
graph TB
    subgraph "Event Sources"
        PlayerEvents["Player Events<br/>Level Up, Achievements"]
        QuestEvents["Quest Events<br/>Turn-in, Objectives"]
        CombatEvents["Combat Events<br/>Pet Battles, PvP"]
        SystemEvents["System Events<br/>Mythic+ Records"]
    end
    
    subgraph "Event Processing"
        UIEventToast["UIEventToast<br/>Event routing & display logic"]
        PlayerCondition["PlayerCondition<br/>Visibility gating"]
        BroadcastText["BroadcastText<br/>Localized messaging"]
    end
    
    subgraph "UI Presentation"
        ToastDisplay["Toast Display<br/>Visual notifications"]
        ChatBubbles["Chat Bubbles<br/>Contextual messages"]
        SoundSystem["Sound System<br/>Audio feedback"]
    end
    
    subgraph "Supporting Systems"
        UiTextureKit["UiTextureKit<br/>Visual styling"]
        UiWidgetSet["UiWidgetSet<br/>Interactive elements"]
        SoundKit["SoundKit<br/>Audio assets"]
    end
    
    PlayerEvents --> UIEventToast
    QuestEvents --> UIEventToast
    CombatEvents --> UIEventToast
    SystemEvents --> UIEventToast
    
    UIEventToast --> PlayerCondition
    UIEventToast --> ToastDisplay
    BroadcastText --> ChatBubbles
    
    ToastDisplay --> UiTextureKit
    ToastDisplay --> UiWidgetSet
    ToastDisplay --> SoundKit
    ChatBubbles --> SoundSystem
```

**Event Toast System Flow**

Sources: [definitions/UIEventToast.dbd:1-277](), [definitions/BroadcastText.dbd:1-586]()

### Event Types and Display Modes

The `UIEventToast` system supports multiple event types and display modes to handle different notification scenarios:

| Event Type | Description | Display Type |
|------------|-------------|--------------|
| `LevelUp` | Character level progression | NormalSingleLine |
| `QuestTurnedIn` | Quest completion | NormalTextWithIcon |
| `MythicPlusWeeklyRecord` | M+ season records | ChallengeMode |
| `PetBattleCapture` | Pet collection | NormalTextWithIconAndRarity |
| `Scenario` | Scenario progression | Scenario |

The display system uses different visual treatments based on the event importance and context. Each toast can include texture atlases, widget sets for interactivity, and sound effects for audio feedback.

Sources: [definitions/UIEventToast.dbd:10-18]()

## Campaign & Quest Interface Systems

Campaign progression is managed through a comprehensive UI system that presents narrative content, objectives, and rewards in a structured format.

```mermaid
graph LR
    subgraph "Campaign Structure"
        Campaign["Campaign<br/>Narrative container"]
        QuestV2["QuestV2<br/>Individual objectives"]
        PlayerCondition["PlayerCondition<br/>Prerequisite logic"]
    end
    
    subgraph "UI Presentation"
        UiQuestDetailsTheme["UiQuestDetailsTheme<br/>Visual styling"]
        UiTextureKit["UiTextureKit<br/>Icon & background assets"]
        UiTextureAtlasElement["UiTextureAtlasElement<br/>Zone imagery"]
    end
    
    subgraph "Display Logic"
        Prerequisites["Prerequisites<br/>Unlock conditions"]
        Completion["Completion<br/>Finished state"]
        DisplayPriority["DisplayPriority<br/>Sort order"]
    end
    
    Campaign --> QuestV2
    Campaign --> Prerequisites
    Campaign --> UiQuestDetailsTheme
    
    Prerequisites --> PlayerCondition
    Completion --> PlayerCondition
    
    UiQuestDetailsTheme --> UiTextureKit
    Campaign --> UiTextureAtlasElement
    Campaign --> DisplayPriority
```

**Campaign UI Architecture**

Sources: [definitions/Campaign.dbd:1-345]()

The campaign system uses flags to control presentation behavior, such as the `useNormalQuestIcons` flag that determines whether standard quest iconography should be used instead of campaign-specific visuals.

Sources: [definitions/Campaign.dbd:11]()

## Character Presentation Systems

Character creation and customization interfaces are managed through specialized display systems that handle visual effects, animations, and scene composition.

### Character Creation Visuals

The `CharStartKit` system manages the visual presentation during character creation, including race/class specific effects and scene composition:

```mermaid
graph TB
    subgraph "Character Setup"
        ChrClasses["ChrClasses<br/>Class definitions"]
        ChrRaces["ChrRaces<br/>Race definitions"]
        CharStartKit["CharStartKit<br/>Creation visual kit"]
    end
    
    subgraph "Visual Effects"
        SpellVisualKit["SpellVisualKit<br/>Effect definitions"]
        MaleVisuals["MaleCharacterCreationVisual<br/>Male-specific effects"]
        FemaleVisuals["FemaleCharacterCreationVisual<br/>Female-specific effects"]
        IdleVisuals["CharacterCreationIdleVisual<br/>Idle animations"]
        GroundVisuals["CharacterCreationGroundVisual<br/>Ground effects"]
    end
    
    subgraph "Scene Composition"
        UiTextureAtlasElement["UiTextureAtlasElement<br/>Zone background imagery"]
        AlteredFormVisuals["AlteredFormCharacterCreationIdleVisual<br/>Special form effects"]
        CustomizeOffset["AlteredFormCustomizeOffset<br/>Camera positioning"]
    end
    
    ChrClasses --> CharStartKit
    ChrRaces --> CharStartKit
    
    CharStartKit --> SpellVisualKit
    SpellVisualKit --> MaleVisuals
    SpellVisualKit --> FemaleVisuals
    SpellVisualKit --> IdleVisuals
    SpellVisualKit --> GroundVisuals
    
    CharStartKit --> UiTextureAtlasElement
    CharStartKit --> AlteredFormVisuals
    CharStartKit --> CustomizeOffset
```

**Character Creation Visual System**

Sources: [definitions/CharStartKit.dbd:1-257]()

The system includes fallback logic where visual effects can inherit from class defaults if race-specific variants aren't defined, ensuring consistent presentation across all character combinations.

Sources: [definitions/CharStartKit.dbd:7-14]()

### Soulbind Display Interface

Covenant-specific character progression is presented through the soulbind UI system:

| Component | Purpose |
|-----------|---------|
| `CreatureDisplayInfo` | 3D model representation |
| `UiModelSceneActor` | Scene actor positioning |
| `UiTextureKit` | Visual theming |
| `OrderIndex` | Per-covenant sorting |
| `GlobalOrderIndex` | Cross-covenant priority |

Sources: [definitions/SoulbindUIDisplayInfo.dbd:1-126]()

## Interactive Systems

### NPC Interaction Framework

The gossip system provides a flexible framework for NPC interactions, supporting various gameplay systems through option types:

```mermaid
graph TD
    subgraph "Gossip Options"
        GossipNPCOption["GossipNPCOption<br/>Option definitions"]
        GossipNpcOptionType["GossipNpcOption<br/>Interaction type enum"]
    end
    
    subgraph "System Integration"
        LFGDungeons["LFGDungeons<br/>Dungeon finder"]
        CharShipment["CharShipment<br/>Garrison orders"]
        GarrTalentTree["GarrTalentTree<br/>Garrison talents"]
        UiItemInteraction["UiItemInteraction<br/>Item interfaces"]
        TraitTree["TraitTree<br/>Trait system"]
        Profession["Profession<br/>Crafting orders"]
    end
    
    subgraph "Contextual Data"
        TrainerID["TrainerID<br/>Serverside trainer"]
        UiMap["UiMap<br/>Map integration"]
        Covenant["Covenant<br/>Covenant features"]
        SkillLine["SkillLine<br/>Skill requirements"]
    end
    
    GossipNPCOption --> GossipNpcOptionType
    GossipNPCOption --> LFGDungeons
    GossipNPCOption --> CharShipment
    GossipNPCOption --> GarrTalentTree
    GossipNPCOption --> UiItemInteraction
    GossipNPCOption --> TraitTree
    GossipNPCOption --> Profession
    
    GossipNPCOption --> TrainerID
    GossipNPCOption --> UiMap
    GossipNPCOption --> Covenant
    GossipNPCOption --> SkillLine
```

**Gossip System Integration Points**

Sources: [definitions/GossipNPCOption.dbd:1-344]()

## Scene Management Systems

### Warband Scene Architecture

The warband scene system manages 3D environmental presentation with precise camera control and atmospheric settings:

```mermaid
graph LR
    subgraph "Scene Definition"
        WarbandScene["WarbandScene<br/>Scene configuration"]
        Map["Map<br/>Environment reference"]
        Position["Position[3]<br/>Camera coordinates"]
        LookAt["LookAt[3]<br/>Target focus point"]
    end
    
    subgraph "Visual Settings"
        Fov["Fov<br/>Field of view (95.5° = 100%)"]
        TimeOfDay["TimeOfDay<br/>Lighting time (minutes)"]
        SoundAmbience["SoundAmbience<br/>Environmental audio"]
        TextureKit["TextureKit<br/>Visual theming"]
    end
    
    subgraph "Scene Management"
        Quality["Quality<br/>Performance tier"]
        Flags["Flags<br/>Behavior modifiers"]
        DefaultScenePriority["DefaultScenePriority<br/>Selection priority"]
        SourceType["SourceType<br/>Acquisition method"]
    end
    
    WarbandScene --> Map
    WarbandScene --> Position
    WarbandScene --> LookAt
    
    WarbandScene --> Fov
    WarbandScene --> TimeOfDay
    WarbandScene --> SoundAmbience
    WarbandScene --> TextureKit
    
    WarbandScene --> Quality
    WarbandScene --> Flags
    WarbandScene --> DefaultScenePriority
    WarbandScene --> SourceType
```

**Warband Scene System Components**

Sources: [definitions/WarbandScene.dbd:1-94]()

The scene system includes a priority-based selection mechanism that chooses appropriate default scenes when no specific scene is selected, taking into account collection status and availability flags.

Sources: [definitions/WarbandScene.dbd:15]()

## Text and Localization Systems

### Broadcast Text Framework

The broadcast text system handles all in-game messaging with support for emotes, timing, and audio integration:

| Field | Purpose |
|-------|---------|
| `Text_lang` | Primary message content |
| `Text1_lang` | Secondary/alternative text |
| `LanguageID` | Language specification |
| `EmoteID`/`EmotesID` | Associated character animations |
| `SoundKitID` | Audio accompaniment |
| `ChatBubbleDurationMs` | Display timing |
| `VoiceOverPriorityID` | Audio system priority |

The system supports conditional display through `PlayerCondition` references and includes sophisticated emote timing with `EmoteDelay` arrays for coordinated animation sequences.

Sources: [definitions/BroadcastText.dbd:1-586]()

## System Integration Patterns

### UI Component Reuse

Several UI systems share common component patterns:

- **Texture Kits** - Consistent visual theming across campaign, soulbind, and scene systems
- **Widget Sets** - Interactive elements in toast notifications and gossip interfaces  
- **Player Conditions** - Gating logic used throughout event, campaign, and interaction systems
- **Sound Integration** - Audio feedback in events, scenes, and character interactions

### Cross-System Dependencies

```mermaid
graph TD
    subgraph "Core Systems"
        PlayerCondition["PlayerCondition<br/>Universal gating"]
        UiTextureKit["UiTextureKit<br/>Visual theming"]
        SoundKit["SoundKit<br/>Audio assets"]
    end
    
    subgraph "Presentation Systems"
        Campaign["Campaign"]
        UIEventToast["UIEventToast"]
        CharStartKit["CharStartKit"]
        SoulbindUIDisplayInfo["SoulbindUIDisplayInfo"]
        WarbandScene["WarbandScene"]
        GossipNPCOption["GossipNPCOption"]
    end
    
    PlayerCondition --> Campaign
    PlayerCondition --> UIEventToast
    
    UiTextureKit --> Campaign
    UiTextureKit --> UIEventToast
    UiTextureKit --> SoulbindUIDisplayInfo
    UiTextureKit --> WarbandScene
    
    SoundKit --> UIEventToast
    SoundKit --> SoulbindUIDisplayInfo
    SoundKit --> WarbandScene
    
    Campaign -.-> GossipNPCOption
    UIEventToast -.-> CharStartKit
```

**Shared Component Dependencies**

This dependency pattern enables consistent visual and behavioral standards across different UI contexts while maintaining system modularity.

Sources: [definitions/Campaign.dbd:6-15](), [definitions/UIEventToast.dbd:7-22](), [definitions/CharStartKit.dbd:5-8](), [definitions/SoulbindUIDisplayInfo.dbd:8-11](), [definitions/WarbandScene.dbd:12-14]()

---

# Page: Environmental Systems

# Environmental Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [definitions/DriverBlacklist.dbd](definitions/DriverBlacklist.dbd)
- [definitions/LanguageWords.dbd](definitions/LanguageWords.dbd)
- [definitions/LightData.dbd](definitions/LightData.dbd)
- [definitions/LiquidType.dbd](definitions/LiquidType.dbd)
- [definitions/LookAtController.dbd](definitions/LookAtController.dbd)
- [definitions/MultiStateProperties.dbd](definitions/MultiStateProperties.dbd)
- [definitions/NameGen.dbd](definitions/NameGen.dbd)
- [definitions/ObjectEffect.dbd](definitions/ObjectEffect.dbd)
- [definitions/RuneforgeLegendaryAbility.dbd](definitions/RuneforgeLegendaryAbility.dbd)
- [definitions/SummonProperties.dbd](definitions/SummonProperties.dbd)
- [definitions/UIScriptedAnimationEffect.dbd](definitions/UIScriptedAnimationEffect.dbd)

</details>



This document covers the environmental rendering and atmospheric systems in World of Warcraft, including lighting models, liquid rendering, visual effects, and environmental state management. These systems work together to create the game's atmospheric environments, weather effects, and dynamic lighting conditions.

For character and world navigation systems, see [World & Navigation Systems](#5.2). For spell visual effects, see [Spell & Combat Systems](#5.4).

## Overview

The environmental systems in WoW manage atmospheric rendering through several interconnected databases that control lighting, liquids, visual effects, and environmental state transitions. These systems enable dynamic time-of-day lighting, weather effects, different liquid types (water, lava, etc.), and complex environmental interactions.

```mermaid
graph TB
    subgraph "Core Environmental Data"
        LightData["LightData<br/>Lighting & Atmosphere"]
        LiquidType["LiquidType<br/>Water, Lava, etc."]
        LightParams["LightParams<br/>Light Configurations"]
    end
    
    subgraph "Visual Effects"
        ObjectEffect["ObjectEffect<br/>Environmental Sounds & Effects"]
        UIScriptedAnimationEffect["UIScriptedAnimationEffect<br/>Scripted Visual Effects"]
        SpellVisualKit["SpellVisualKit<br/>Effect Collections"]
    end
    
    subgraph "State Management"
        MultiStateProperties["MultiStateProperties<br/>Object State Transitions"]
        MultiTransitionProperties["MultiTransitionProperties<br/>State Change Effects"]
    end
    
    subgraph "Supporting Systems"
        FileData["FileData<br/>Texture & Model Assets"]
        SoundKit["SoundKit<br/>Environmental Audio"]
        LookAtController["LookAtController<br/>Environmental Interactions"]
    end
    
    LightData --> LightParams
    LightData --> FileData
    LiquidType --> FileData
    LiquidType --> LightData
    ObjectEffect --> SoundKit
    UIScriptedAnimationEffect --> FileData
    UIScriptedAnimationEffect --> SoundKit
    MultiStateProperties --> MultiTransitionProperties
    MultiStateProperties --> SpellVisualKit
```

Sources: [definitions/LightData.dbd:1-873](), [definitions/LiquidType.dbd:1-353](), [definitions/ObjectEffect.dbd:1-246](), [definitions/MultiStateProperties.dbd:1-120]()

## Lighting System

The lighting system is primarily managed through `LightData`, which defines atmospheric lighting conditions, fog properties, and color grading for different times and environments.

### LightData Structure

`LightData` contains comprehensive lighting parameters that control the visual atmosphere:

| Field Category | Key Fields | Purpose |
|---|---|---|
| **Core Identity** | `ID`, `LightParamID`, `Time` | Links to light parameter sets and time-of-day |
| **Direct Lighting** | `DirectColor`, `AmbientColor`, `SunColor` | Primary light sources |
| **Sky Rendering** | `SkyTopColor`, `SkyMiddleColor`, `SkyBand1Color`, `SkyBand2Color` | Sky gradient colors |
| **Atmospheric Effects** | `SkySmogColor`, `SkyFogColor`, `CloudSunColor`, `CloudEmissiveColor` | Atmospheric scattering |
| **Water Lighting** | `OceanCloseColor`, `OceanFarColor`, `RiverCloseColor`, `RiverFarColor` | Water surface colors |
| **Fog System** | `FogEnd`, `FogScaler`, `FogDensity`, `FogHeight`, `FogHeightDensity` | Distance and height fog |
| **Post-Processing** | `ColorGradingFileDataID`, `DarkerColorGradingFileDataID` | Color correction LUTs |

```mermaid
graph TB
    subgraph "LightData Core"
        LightDataID["LightData.ID"]
        LightParamID["LightParamID<br/>(Foreign Key)"]
        Time["Time<br/>(0-2880 minutes)"]
    end
    
    subgraph "Color Systems"
        DirectLighting["DirectColor<br/>AmbientColor<br/>SunColor"]
        SkyColors["SkyTopColor<br/>SkyMiddleColor<br/>SkyBand1Color<br/>SkyBand2Color"]
        WaterColors["OceanCloseColor<br/>OceanFarColor<br/>RiverCloseColor<br/>RiverFarColor"]
        CloudColors["CloudSunColor<br/>CloudEmissiveColor<br/>CloudLayer1AmbientColor"]
    end
    
    subgraph "Fog Systems"
        BasicFog["FogEnd<br/>FogScaler<br/>FogDensity"]
        HeightFog["FogHeight<br/>FogHeightDensity<br/>FogHeightColor"]
        AdvancedFog["FogHeightCoefficients[4]<br/>MainFogCoefficients[4]<br/>HeightDensityFogCoeff[4]"]
    end
    
    subgraph "Post-Processing"
        ColorGrading["ColorGradingFileDataID<br/>DarkerColorGradingFileDataID"]
        FileData["FileData<br/>(LUT Textures)"]
    end
    
    LightDataID --> LightParamID
    LightDataID --> Time
    LightDataID --> DirectLighting
    LightDataID --> SkyColors
    LightDataID --> WaterColors
    LightDataID --> CloudColors
    LightDataID --> BasicFog
    LightDataID --> HeightFog
    LightDataID --> AdvancedFog
    LightDataID --> ColorGrading
    ColorGrading --> FileData
```

Sources: [definitions/LightData.dbd:1-49](), [definitions/LightData.dbd:126-873]()

### Fog System Evolution

The fog system has evolved significantly across game builds, adding more sophisticated atmospheric rendering:

| Build Range | Fog Features |
|---|---|
| **2.5.1 - 5.4.8** | Basic fog with `FogEnd`, `FogScaler`, `CloudDensity` |
| **7.3.0+** | Added height-based fog with `FogHeight`, `FogHeightDensity` |
| **8.0.1+** | Sun fog effects with `SunFogAngle`, `SunFogColor`, `SunFogStrength` |
| **9.0.1+** | Advanced fog coefficients and multiple fog layer support |
| **10.0.0+** | Complete fog system with height density coefficients |

Sources: [definitions/LightData.dbd:90-115](), [definitions/LightData.dbd:494-597](), [definitions/LightData.dbd:649-697]()

## Liquid Systems

The `LiquidType` system defines different types of liquids with their visual, audio, and gameplay properties.

### LiquidType Structure

```mermaid
graph TB
    subgraph "LiquidType Core"
        LiquidID["LiquidType.ID"]
        Name["Name<br/>(Water, Lava, etc.)"]
        Flags["Flags<br/>(Behavior Properties)"]
    end
    
    subgraph "Visual Properties"
        Textures["Texture[6]<br/>(Surface Textures)"]
        Colors["Color[2]<br/>(Tint Colors)"]
        Materials["MaterialID<br/>(Rendering Material)"]
        Particles["ParticleScale<br/>ParticleMovement<br/>ParticleTexSlots"]
    end
    
    subgraph "Lighting Integration"
        LightInteraction["LightID<br/>(Associated Light)"]
        Darkening["MaxDarkenDepth<br/>FogDarkenIntensity<br/>AmbDarkenIntensity<br/>DirDarkenIntensity"]
    end
    
    subgraph "Audio & Effects"
        Audio["SoundBank<br/>SoundID"]
        Spells["SpellID<br/>(Liquid Effect)"]
        Minimap["MinimapStaticCol<br/>(Map Color)"]
    end
    
    subgraph "Advanced Properties"
        FloatArrays["Float[18]<br/>(Physics Properties)"]
        IntArrays["Int[4]<br/>(Behavior Settings)"]
        Coefficients["Coefficient[4]<br/>(Material Constants)"]
    end
    
    LiquidID --> Name
    LiquidID --> Flags
    LiquidID --> Textures
    LiquidID --> Colors
    LiquidID --> Materials
    LiquidID --> Particles
    LiquidID --> LightInteraction
    LiquidID --> Darkening
    LiquidID --> Audio
    LiquidID --> Spells
    LiquidID --> Minimap
    LiquidID --> FloatArrays
    LiquidID --> IntArrays
    LiquidID --> Coefficients
```

Sources: [definitions/LiquidType.dbd:1-28](), [definitions/LiquidType.dbd:128-200](), [definitions/LiquidType.dbd:176-200]()

### Liquid Properties

| Property Type | Fields | Purpose |
|---|---|---|
| **Visual** | `Texture[6]`, `Color[2]`, `MaterialID`, `FrameCountTexture[6]` | Surface appearance and animation |
| **Particles** | `ParticleScale`, `ParticleMovement`, `ParticleTexSlots` | Particle effects in liquid |
| **Lighting** | `LightID`, `MaxDarkenDepth`, `FogDarkenIntensity` | Light interaction and underwater effects |
| **Audio** | `SoundBank`, `SoundID` | Environmental sounds |
| **Gameplay** | `SpellID`, `Flags` | Liquid effects and behavior |
| **Physics** | `Float[18]`, `Int[4]`, `Coefficient[4]` | Advanced material properties |

Sources: [definitions/LiquidType.dbd:128-151](), [definitions/LiquidType.dbd:176-200]()

## Environmental Effects

Environmental effects are managed through multiple systems that handle visual and audio effects attached to objects and environments.

### ObjectEffect System

`ObjectEffect` defines effects that can be attached to environmental objects:

```mermaid
graph TB
    subgraph "ObjectEffect Core"
        EffectID["ObjectEffect.ID"]
        Name["Name<br/>(Effect Description)"]
        GroupID["ObjectEffectGroupID<br/>(Effect Collection)"]
    end
    
    subgraph "Trigger System"
        TriggerType["TriggerType<br/>(1-4: Various Triggers)"]
        EventType["EventType<br/>(Event Classification)"]
        Attachment["Attachment<br/>(Attachment Point)"]
        Offset["Offset[3]<br/>(Position Offset)"]
    end
    
    subgraph "Effect Implementation"
        EffectRecType["EffectRecType<br/>(1: LoopingSound)"]
        EffectRecID["EffectRecID<br/>(SoundKitID)"]
        ModifierID["ObjectEffectModifierID<br/>(Effect Modifiers)"]
    end
    
    subgraph "External References"
        SoundKit["SoundKit<br/>(Audio Assets)"]
        ObjectEffectGroup["ObjectEffectGroup<br/>(Effect Groups)"]
        ObjectEffectModifier["ObjectEffectModifier<br/>(Effect Modifiers)"]
    end
    
    EffectID --> Name
    EffectID --> GroupID
    EffectID --> TriggerType
    EffectID --> EventType
    EffectID --> Attachment
    EffectID --> Offset
    EffectID --> EffectRecType
    EffectID --> EffectRecID
    EffectID --> ModifierID
    
    GroupID --> ObjectEffectGroup
    EffectRecID --> SoundKit
    ModifierID --> ObjectEffectModifier
```

Sources: [definitions/ObjectEffect.dbd:1-12](), [definitions/ObjectEffect.dbd:32-68]()

### UIScriptedAnimationEffect System

This system handles scripted visual effects for environmental interactions:

| Field Category | Key Fields | Purpose |
|---|---|---|
| **Visual** | `Visual` (FileData), `VisualScale`, `Alpha` | Effect appearance |
| **Animation** | `Duration`, `AnimationSpeed`, `Animation`, `AnimationStartOffset` | Timing and movement |
| **Trajectory** | `Trajectory` (0-6: AtSource, AtTarget, Straight, Curves) | Movement path |
| **Positioning** | `YawRadians`, `PitchRadians`, `RollRadians`, `OffsetX/Y/Z` | Spatial orientation |
| **Audio** | `StartSoundKitID`, `FinishSoundKitID`, `LoopingSoundKitID` | Sound effects |
| **Behavior** | `StartBehavior`, `FinishBehavior`, `FinishEffectID` | Effect chaining |
| **Fading** | `StartAlphaFade`, `EndAlphaFade`, `StartAlphaFadeDuration` | Opacity transitions |

Sources: [definitions/UIScriptedAnimationEffect.dbd:1-29](), [definitions/UIScriptedAnimationEffect.dbd:40-67]()

## Environmental State Management

The `MultiStateProperties` system manages objects that can exist in multiple environmental states with transitions between them.

### MultiStateProperties Structure

```mermaid
graph TB
    subgraph "State Definition"
        StateID["MultiStateProperties.ID"]
        StateIndex["StateIndex<br/>(State Number)"]
        MultiPropertiesID["MultiPropertiesID<br/>(Parent Object)"]
    end
    
    subgraph "State Properties"
        Positioning["Offset[3]<br/>Facing<br/>(State Position)"]
        GameObject["GameObjectID<br/>(Associated Object)"]
        GameEvent["GameEventID<br/>(Triggering Event)"]
        Flags["Flags<br/>(State Behavior)"]
    end
    
    subgraph "Transition System"
        TransitionIn["TransitionInID<br/>(Entry Transition)"]
        TransitionOut["TransitionOutID<br/>(Exit Transition)"]
        MultiTransitionProperties["MultiTransitionProperties<br/>(Transition Definitions)"]
    end
    
    subgraph "Visual Effects"
        CollisionHull["CollisionHull<br/>(FileData)"]
        SpellVisualKit["SpellVisualKitID<br/>(Visual Effects)"]
    end
    
    StateID --> StateIndex
    StateID --> MultiPropertiesID
    StateID --> Positioning
    StateID --> GameObject
    StateID --> GameEvent
    StateID --> Flags
    StateID --> TransitionIn
    StateID --> TransitionOut
    StateID --> CollisionHull
    StateID --> SpellVisualKit
    
    TransitionIn --> MultiTransitionProperties
    TransitionOut --> MultiTransitionProperties
```

Sources: [definitions/MultiStateProperties.dbd:1-14](), [definitions/MultiStateProperties.dbd:15-28]()

### State Management Evolution

The system has evolved to support more complex environmental interactions:

| Build Range | Features |
|---|---|
| **8.0.1** | Basic state management with transitions and collision |
| **9.0.1+** | Enhanced with spell visual kit integration |
| **Modern** | Full support for complex environmental state machines |

Sources: [definitions/MultiStateProperties.dbd:15-42](), [definitions/MultiStateProperties.dbd:43-68]()

## Supporting Systems

### LookAtController

The `LookAtController` system manages environmental interaction behaviors, particularly for NPCs and objects that react to player presence:

| Property Category | Fields | Purpose |
|---|---|---|
| **Movement Limits** | `MaxHeadPitch/Yaw`, `MaxTorsoPitch/Yaw` | Physical constraints |
| **Reaction Triggers** | `ReactionEnableDistance/FOV`, `ReactionGiveupDistance/FOV` | Detection ranges |
| **Timing** | `ReactionGiveupTimeMS`, `ReactionWarmUpTimeMS` | Response timing |
| **Animation** | `HeadSpeedFactor`, `TorsoSpeedFactor` | Movement smoothness |

Sources: [definitions/LookAtController.dbd:1-21](), [definitions/LookAtController.dbd:22-135]()

## Integration with Other Systems

Environmental systems integrate with several other game systems:

- **World & Navigation**: Environmental effects influence navigation and world rendering
- **Spell & Combat**: Environmental conditions affect spell visuals and combat mechanics  
- **Content Scaling**: Environmental difficulty scaling affects creature spawn conditions
- **UI & Event Systems**: Environmental state changes trigger UI updates and events

The environmental systems form a crucial foundation for World of Warcraft's atmospheric rendering and provide the technical infrastructure for dynamic, immersive game environments.

Sources: [definitions/LightData.dbd:1-873](), [definitions/LiquidType.dbd:1-353](), [definitions/ObjectEffect.dbd:1-246](), [definitions/MultiStateProperties.dbd:1-120](), [definitions/UIScriptedAnimationEffect.dbd:1-212]()

---

# Page: Development & Automation

# Development & Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/dump_and_merge.yml](.github/workflows/dump_and_merge.yml)
- [code/lua/getexe-scm-0.rockspec](code/lua/getexe-scm-0.rockspec)
- [code/lua/getexe.lua](code/lua/getexe.lua)

</details>



This document covers the automated systems, development workflows, and contribution processes that maintain the WoWDBDefs repository. It focuses on the GitHub Actions workflows that automatically extract and validate database definitions from World of Warcraft game builds, as well as the tools and processes used for development contributions.

For information about the core extraction tools themselves, see [Core Tooling](#3). For details about specific automated workflow implementations, see [Automated Workflows](#6.1).

## Automation Overview

The WoWDBDefs repository employs a comprehensive automation system built around GitHub Actions workflows that handle the entire lifecycle of database definition management. This system automatically responds to new WoW builds, extracts database schemas, validates changes, and deploys updates.

### Automated Workflow Architecture

```mermaid
graph TD
    subgraph "External Triggers"
        NewBuild["New WoW Build Release"]
        ManualTrigger["Manual Workflow Dispatch"]
        PRSubmission["Pull Request Submission"]
    end
    
    subgraph "GitHub Actions Workflows"
        DumpMergeWorkflow["dump_and_merge.yml<br/>Extract & merge DBDs"]
        ValidateDBDs["validate_dbds.yml<br/>Schema validation"]
        ValidateDefs["validate_definitions.yml<br/>Content validation"] 
        ValidateDeploy["validate_and_deploy.yml<br/>Deploy to wiki"]
    end
    
    subgraph "Processing Tools"
        TACTSharp["TACTSharp/TACTTool<br/>Extract from CDN"]
        GetExeLua["getexe.lua<br/>Fetch executables"]
        DBDefsDumper["DBDefsDumper<br/>Extract raw DBDs"]
        DBDefsMerge["DBDefsMerge<br/>Merge definitions"]
    end
    
    subgraph "Repository Assets"
        DefinitionsDir["definitions/*.dbd"]
        ManifestJson["manifest.json"]
        DBDFiles["Raw DBD dumps"]
    end
    
    NewBuild --> DumpMergeWorkflow
    ManualTrigger --> DumpMergeWorkflow
    PRSubmission --> ValidateDBDs
    PRSubmission --> ValidateDefs
    
    DumpMergeWorkflow --> TACTSharp
    DumpMergeWorkflow --> GetExeLua
    DumpMergeWorkflow --> DBDefsDumper
    DumpMergeWorkflow --> DBDefsMerge
    
    TACTSharp --> DBDFiles
    GetExeLua --> DBDFiles
    DBDefsDumper --> DefinitionsDir
    DBDefsMerge --> DefinitionsDir
    DBDefsMerge --> ManifestJson
    
    ValidateDBDs --> ValidateDeploy
    ValidateDefs --> ValidateDeploy
```

Sources: [.github/workflows/dump_and_merge.yml:1-101]()

## Automated Dumping Pipeline

The `dump_and_merge.yml` workflow serves as the primary automation mechanism for extracting and integrating new database definitions from WoW game builds. This workflow can be triggered manually with specific build parameters or automatically when new builds are detected.

### Workflow Input Parameters

The workflow accepts several input parameters for flexible operation:

| Parameter | Required | Description |
|-----------|----------|-------------|
| `product` | Yes | WoW product identifier (e.g., wow, wowt, wow_classic) |
| `build` | Yes | Build version string |
| `url` | No | Direct executable URL for testing |
| `config` | No | Build configuration hash |

### Dump and Merge Process Flow

```mermaid
graph TD
    subgraph "Workflow Initialization"
        CheckoutRepo["actions/checkout@v3<br/>Clone repository"]
        SetupDotNet["actions/setup-dotnet@v3<br/>Install .NET 8.0.x/9.0.x"]
    end
    
    subgraph "Executable Acquisition"
        DirectDownload["wget executable<br/>if URL provided"]
        CheckoutTACTSharp["Checkout TACTSharp<br/>repository"]
        WriteExesTxt["Write exes.txt<br/>executable mappings"]
        RunTACTTool["dotnet run TACTTool<br/>Extract from CDN"]
        RenameExecutable["mkdir extract<br/>mv to Wow.exe"]
    end
    
    subgraph "DBD Processing"
        DumpRawDBDs["dotnet run DBDefsDumper<br/>extract/Wow.exe → dumpeddbd"]
        MergeDBDs["dotnet run DBDefsMerge<br/>definitions merge"]
        MergeManifests["dotnet run DBDefsMerge<br/>manifest.json merge"]
    end
    
    subgraph "Repository Update"
        GitAutoCommit["stefanzweifel/git-auto-commit-action<br/>Commit changes"]
    end
    
    CheckoutRepo --> SetupDotNet
    SetupDotNet --> DirectDownload
    SetupDotNet --> CheckoutTACTSharp
    
    CheckoutTACTSharp --> WriteExesTxt
    WriteExesTxt --> RunTACTTool
    RunTACTTool --> RenameExecutable
    DirectDownload --> RenameExecutable
    
    RenameExecutable --> DumpRawDBDs
    DumpRawDBDs --> MergeDBDs
    MergeDBDs --> MergeManifests
    MergeManifests --> GitAutoCommit
```

Sources: [.github/workflows/dump_and_merge.yml:22-101]()

### Key Workflow Steps

The workflow executes the following critical operations:

1. **Environment Setup**: Configures Ubuntu environment with .NET runtime [.github/workflows/dump_and_merge.yml:58-63]()
2. **Executable Acquisition**: Either downloads from provided URL or uses TACTSharp to extract from CDN [.github/workflows/dump_and_merge.yml:35-76]()
3. **DBD Extraction**: Runs `DBDefsDumper` against the executable to generate raw DBD files [.github/workflows/dump_and_merge.yml:77-82]()
4. **Definition Merging**: Uses `DBDefsMerge` to integrate new definitions with existing ones [.github/workflows/dump_and_merge.yml:83-88]()
5. **Manifest Updates**: Merges build metadata into `manifest.json` [.github/workflows/dump_and_merge.yml:89-94]()
6. **Automated Commit**: Commits changes with standardized message format [.github/workflows/dump_and_merge.yml:95-99]()

## Executable Acquisition System

The repository includes two primary methods for obtaining WoW executables for processing: direct download and CDN extraction via the Lua-based `getexe` tool.

### TACTSharp Integration

When no direct URL is provided, the workflow uses TACTSharp to extract executables from Blizzard's CDN:

```mermaid
graph LR
    subgraph "CDN Extraction Process"
        TACTSharpRepo["TACTSharp Repository<br/>Marlamin/TACTSharp"]
        TACTToolProject["TACTTool.csproj<br/>Console application"]
        ExesTxtConfig["exes.txt<br/>Executable mappings"]
        CDNExtraction["CDN Extraction<br/>Product + Build + Config"]
        ExtractDirectory["extract/<br/>Output directory"]
    end
    
    TACTSharpRepo --> TACTToolProject
    ExesTxtConfig --> TACTToolProject
    TACTToolProject --> CDNExtraction
    CDNExtraction --> ExtractDirectory
```

The workflow creates an `exes.txt` mapping file that defines executable variants:
```
Wow.exe;Wow.exe
WowT.exe;Wow.exe  
WowB.exe;Wow.exe
WowClassic.exe;Wow.exe
WowClassicT.exe;Wow.exe
WowClassicB.exe;Wow.exe
```

Sources: [.github/workflows/dump_and_merge.yml:52-69](), [.github/workflows/dump_and_merge.yml:64-66]()

### Lua-based Executable Fetching

The repository includes a Lua-based tool for fetching executables directly from Battle.net CDN using the CASC file system:

#### getexe.lua Command Structure

```mermaid
graph TD
    subgraph "Command Line Arguments"
        ProductArg["product<br/>Required argument"]
        BkeyArg["bkey<br/>Optional build hash"]
        VerboseFlag["-v --verbose<br/>Verbose logging"]
    end
    
    subgraph "CASC Operations"
        CDNBuild["casc.cdnbuild()<br/>Fetch build info"]
        CASCOpen["casc.open()<br/>Initialize handle"]
        CacheDir["cache/<br/>Local cache directory"]
    end
    
    subgraph "Executable Search"
        ExeList["exesToTry[]<br/>Executable variants"]
        ReadFile["handle:readFile()<br/>Try each executable"]
        WriteOutput["pl.file.write()<br/>Save to disk"]
    end
    
    ProductArg --> CDNBuild
    BkeyArg --> CDNBuild
    CDNBuild --> CASCOpen
    CASCOpen --> CacheDir
    CASCOpen --> ReadFile
    ExeList --> ReadFile
    ReadFile --> WriteOutput
```

The tool attempts to fetch executables in priority order: [code/lua/getexe.lua:31-41]()
- `Wow.exe`, `WowT.exe`, `WowB.exe` (standard variants)
- `WowClassic.exe`, `WowClassicT.exe`, `WowClassicB.exe` (classic variants) 
- `Wow-64.exe`, `WowT-64.exe`, `WowB-64.exe` (64-bit variants)

Sources: [code/lua/getexe.lua:1-52](), [code/lua/getexe-scm-0.rockspec:1-17]()

## Development Environment Configuration

### .NET Environment Variables

The workflows configure specific .NET environment variables to optimize build performance and disable telemetry:

```bash
DOTNET_NOLOGO=1
DOTNET_CLI_TELEMETRY_OPTOUT=1  
DOTNET_SKIP_FIRST_TIME_EXPERIENCE=1
```

These settings are applied consistently across all `dotnet run` commands in the automation pipeline [.github/workflows/dump_and_merge.yml:70-72](), [.github/workflows/dump_and_merge.yml:80-82](), [.github/workflows/dump_and_merge.yml:86-88](), [.github/workflows/dump_and_merge.yml:92-94]().

### Lua Dependencies

The `getexe` tool requires specific Lua dependencies managed through LuaRocks:

| Dependency | Purpose |
|------------|---------|
| `argparse` | Command-line argument parsing |
| `luacasc < 1.16` | CASC file system access |
| `penlight` | File and directory utilities |

Sources: [code/lua/getexe-scm-0.rockspec:5-9]()

## Contribution Workflow

### Automated Validation Process

While the dump_and_merge workflow handles automated integration of new builds, the repository includes additional validation workflows that process community contributions:

1. **Schema Validation** (`validate_dbds.yml`): Validates DBD file syntax and structure
2. **Content Validation** (`validate_definitions.yml`): Validates definition completeness and relationships  
3. **Deployment Validation** (`validate_and_deploy.yml`): Validates and deploys changes to documentation

### File Pattern Targeting

The automated commit process specifically targets definition files and manifest updates:
```yaml
file_pattern: 'definitions/* manifest.json'
```

This ensures that only relevant database definition changes are committed automatically, maintaining repository integrity [.github/workflows/dump_and_merge.yml:99]().

Sources: [.github/workflows/dump_and_merge.yml:95-101]()

---

# Page: Automated Workflows

# Automated Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/dump_and_merge.yml](.github/workflows/dump_and_merge.yml)
- [code/lua/getexe-scm-0.rockspec](code/lua/getexe-scm-0.rockspec)
- [code/lua/getexe.lua](code/lua/getexe.lua)

</details>



This document covers the GitHub Actions-based automated workflows that extract, validate, and integrate World of Warcraft database definitions into the WoWDBDefs repository. These workflows handle the automated dumping of DBD files from game executables and their integration into the repository structure.

For information about the core extraction tools, see [DBDefsDumper](#3.1) and [DBDefsMerge](#3.2). For details about the DBD file format and validation, see [DBD File Format](#4).

## Purpose and Scope

The automated workflows provide continuous integration capabilities for:
- Extracting database definitions from new WoW builds
- Downloading game executables from Battle.net CDN or direct URLs
- Merging new definitions with existing repository content
- Automatically committing validated changes to the repository

## Workflow Architecture

The automation system consists of a primary workflow that orchestrates the entire DBD extraction and integration process.

### Primary Workflow: dump_and_merge

```mermaid
graph TD
    ManualTrigger["Manual Trigger<br/>(workflow_dispatch)"] --> InputValidation["Input Validation<br/>product, build, url, config"]
    InputValidation --> EnvironmentSetup["Environment Setup<br/>Ubuntu + .NET 8.0/9.0"]
    
    EnvironmentSetup --> ExecutableSource{"Executable Source?"}
    ExecutableSource -->|"Direct URL"| DirectDownload["wget download<br/>from provided URL"]
    ExecutableSource -->|"CDN Extraction"| CDNSetup["Setup TACTSharp<br/>+ exes.txt config"]
    
    DirectDownload --> ExecutableReady["extract/Wow.exe"]
    CDNSetup --> TACTTool["TACTTool extraction<br/>from Battle.net CDN"]
    TACTTool --> ExecutableReady
    
    ExecutableReady --> DBDefsDumper["DBDefsDumper<br/>extract raw DBDs"]
    DBDefsDumper --> RawDBDs["dumpeddbd/{build}/<br/>raw DBD files"]
    
    RawDBDs --> DBDefsMerge["DBDefsMerge<br/>definitions merge"]
    DBDefsMerge --> ManifestMerge["DBDefsMerge<br/>manifest merge"]
    
    ManifestMerge --> GitCommit["git-auto-commit-action<br/>commit changes"]
    GitCommit --> RepositoryUpdate["Updated Repository<br/>definitions/* + manifest.json"]
```

Sources: [.github/workflows/dump_and_merge.yml:1-101]()

## Technical Implementation

### Workflow Trigger Configuration

The `dump_and_merge` workflow accepts the following input parameters:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `product` | string | Yes | WoW product identifier (wow, wowt, wowclassic, etc.) |
| `build` | string | Yes | Build version identifier |
| `url` | string | No | Direct URL to executable (for testing) |
| `config` | string | No | Build configuration hash for CDN extraction |

### Executable Acquisition Process

The workflow supports two methods for obtaining game executables:

```mermaid
graph LR
    subgraph "Direct Download Path"
        URLInput["URL Input Parameter"] --> wget["wget download"] --> RenameExe["Rename to Wow.exe"]
    end
    
    subgraph "CDN Extraction Path"
        ProductConfig["Product + Config"] --> TACTSharpCheckout["Checkout TACTSharp repo"]
        TACTSharpCheckout --> ExesConfig["Generate exes.txt config"]
        ExesConfig --> TACTToolExecution["TACTTool execution"]
        TACTToolExecution --> ExtractedExe["extract/Wow.exe"]
    end
    
    RenameExe --> ProcessingPipeline["DBD Processing Pipeline"]
    ExtractedExe --> ProcessingPipeline
```

Sources: [.github/workflows/dump_and_merge.yml:36-77]()

### CDN Extraction Configuration

When using CDN extraction, the workflow generates an `exes.txt` configuration file that maps various executable names to the standard `Wow.exe` format:

```
Wow.exe;Wow.exe
WowT.exe;Wow.exe
WowB.exe;Wow.exe
WowClassic.exe;Wow.exe
WowClassicT.exe;Wow.exe
WowClassicB.exe;Wow.exe
```

Sources: [.github/workflows/dump_and_merge.yml:64-66]()

## DBD Processing Pipeline

### Extraction and Merging Sequence

```mermaid
sequenceDiagram
    participant WF as "GitHub Workflow"
    participant DD as "DBDefsDumper"
    participant DM as "DBDefsMerge"
    participant Repo as "Repository"
    
    WF->>DD: Run with extract/Wow.exe + build version
    DD->>DD: Pattern match & extract DBDs
    DD->>WF: Generate dumpeddbd/{build}/ files
    
    WF->>DM: Merge definitions directory
    DM->>DM: Compare & merge DBD files
    DM->>WF: Update definitions/*
    
    WF->>DM: Merge manifest files
    DM->>DM: Update manifest.json metadata
    DM->>WF: Updated manifest.json
    
    WF->>Repo: Auto-commit changes
    Repo->>Repo: Update definitions/* + manifest.json
```

Sources: [.github/workflows/dump_and_merge.yml:77-94]()

### Tool Integration Points

The workflow integrates with several core tools through specific command-line invocations:

#### DBDefsDumper Execution
```bash
dotnet run --project code/C#/DBDefsDumper/ --configuration Release -- extract/Wow.exe dumpeddbd {build}
```

#### DBDefsMerge Operations
```bash
# Merge definition files
dotnet run --project code/C#/DBDefsMerge/ --configuration Release -- definitions dumpeddbd/{build}/ definitions

# Merge manifest metadata
dotnet run --project code/C#/DBDefsMerge/ --configuration Release -- manifest.json {build}.json manifest.json
```

Sources: [.github/workflows/dump_and_merge.yml:78-94]()

## Environment and Dependencies

### Runtime Requirements

The workflow requires:
- Ubuntu latest runner environment
- .NET SDK versions 8.0.x and 9.0.x
- Git auto-commit capabilities
- External repository access for TACTSharp

### External Dependencies

```mermaid
graph TD
    Workflow["dump_and_merge.yml"] --> TACTSharp["Marlamin/TACTSharp<br/>CDN extraction tool"]
    Workflow --> DBDefsDumper["code/C#/DBDefsDumper<br/>Pattern extraction"]
    Workflow --> DBDefsMerge["code/C#/DBDefsMerge<br/>Definition merging"]
    Workflow --> GitAutoCommit["stefanzweifel/git-auto-commit-action<br/>Repository updates"]
    
    TACTSharp --> BattleNetCDN["Battle.net CDN<br/>Game file distribution"]
    DBDefsDumper --> GameExecutable["Game Executable<br/>In-memory structures"]
    DBDefsMerge --> ExistingDefs["Existing Definitions<br/>Repository content"]
```

Sources: [.github/workflows/dump_and_merge.yml:52-99]()

## Output and Integration

### Repository Updates

The workflow automatically commits changes to:
- `definitions/*` - Updated or new DBD definition files
- `manifest.json` - Metadata index with build information

The commit message follows the pattern: `Merge {build}` where `{build}` is the input build parameter.

### File Organization

```mermaid
graph TD
    WorkflowOutput["Workflow Output"] --> DefinitionsDir["definitions/<br/>Merged DBD files"]
    WorkflowOutput --> ManifestFile["manifest.json<br/>Updated metadata"]
    
    DefinitionsDir --> IndividualDBDs["Individual .dbd files<br/>Per-table definitions"]
    ManifestFile --> BuildMetadata["Build metadata<br/>Version tracking"]
    
    IndividualDBDs --> RepositoryState["Updated Repository State"]
    BuildMetadata --> RepositoryState
```

Sources: [.github/workflows/dump_and_merge.yml:96-99]()

The automated workflows provide a streamlined mechanism for integrating new WoW build data into the repository while maintaining consistency and validation through the established toolchain.