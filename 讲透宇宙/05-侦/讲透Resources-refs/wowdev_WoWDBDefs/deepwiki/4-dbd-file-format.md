<!-- source: DeepWiki mcp.deepwiki.com · repo wowdev/WoWDBDefs · page 4 DBD File Format · fetched 2026-11-16 -->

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

