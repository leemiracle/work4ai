<!-- source: DeepWiki mcp.deepwiki.com · repo wowdev/WoWDBDefs · page 3 Core Tooling · fetched 2026-11-16 -->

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

