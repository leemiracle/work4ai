<!-- source: DeepWiki mcp.deepwiki.com · repo wowdev/WoWDBDefs · page 1 Overview · fetched 2026-11-16 -->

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

