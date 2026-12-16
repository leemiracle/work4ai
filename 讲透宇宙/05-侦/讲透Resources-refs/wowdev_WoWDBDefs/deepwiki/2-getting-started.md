<!-- source: DeepWiki mcp.deepwiki.com · repo wowdev/WoWDBDefs · page 2 Getting Started · fetched 2026-11-16 -->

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

