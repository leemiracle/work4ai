<!-- source: DeepWiki mcp.deepwiki.com · repo horsicq/Detect-It-Easy · page 4 Detection Rules Database · fetched 2026-11-16 -->

# Detection Rules Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/db-release.yml](.github/workflows/db-release.yml)
- [.github/workflows/update_db.yml](.github/workflows/update_db.yml)
- [Dockerfile](Dockerfile)
- [autotools/dbupdater/task.py](autotools/dbupdater/task.py)
- [db/ELF/_ELF.0.sg](db/ELF/_ELF.0.sg)
- [db/LE/_LE.0.sg](db/LE/_LE.0.sg)
- [db/LX/_LX.0.sg](db/LX/_LX.0.sg)
- [db/MACH/_MACH.0.sg](db/MACH/_MACH.0.sg)
- [db/MSDOS/_MSDOS.0.sg](db/MSDOS/_MSDOS.0.sg)
- [db/NE/_NE.0.sg](db/NE/_NE.0.sg)
- [db/PE/_PE.0.sg](db/PE/_PE.0.sg)
- [db/_metadata/PE.txt](db/_metadata/PE.txt)
- [db/info.ini](db/info.ini)
- [db_extra/info.ini](db_extra/info.ini)
- [detectiteasy.cmake](detectiteasy.cmake)
- [docker/diec.sh](docker/diec.sh)

</details>



The Detection Rules Database is the core knowledge base of Detect It Easy (DiE). It consists of an extensive collection of script-based signatures used to identify software components, development tools, packers, protectors, and other characteristics of binary files. The database is organized into primary repositories: the main database (`db`), the extra database (`db_extra`), and custom user paths (`db_custom`), along with format-specific metadata configurations located in `_metadata` directories [detectiteasy.cmake:4-6]().

For information about the detection engine that executes these rules, see [Detection Engine](#2.1). For details on creating custom rules, see [Creating Custom Detection Rules](#6.2).

## Database Architecture and Maintenance

The database utilizes a JavaScript-based scripting format (`.sg` files) that allows for complex logic beyond simple byte-pattern matching. These rules are packaged, tracked, and deployed through automated CI/CD workflows and build integration scripts [detectiteasy.cmake:4-6](), [.github/workflows/update_db.yml:37-46]().

### Database Maintenance Workflow

```mermaid
graph TD
    subgraph "SourceRepositories"
        DB_MAIN["db/"]
        DB_EXTRA["db_extra/"]
        DB_CUSTOM["db_custom/"]
    end

    subgraph "CICDPipeline"
        COMP["update_db.yml<br/>task.py"]
        REL["db-release.yml<br/>action-gh-release"]
    end

    subgraph "Deployment"
        CMAKE["detectiteasy.cmake<br/>install"]
        ZIP["db.zip"]
    end

    DB_MAIN --> COMP
    DB_EXTRA --> COMP
    COMP --> REL
    REL --> ZIP
    DB_MAIN --> CMAKE
    DB_EXTRA --> CMAKE
    DB_CUSTOM --> CMAKE
```
Sources: [.github/workflows/update_db.yml:37-61](), [.github/workflows/db-release.yml:19-27](), [detectiteasy.cmake:4-6]()

### Metadata and Rule Categories
Each binary format directory contains a `_metadata` subdirectory (such as `db/_metadata/PE.txt`) that maps individual script files to functional detection categories including `#build`, `#compression`, `#protection`, `#installer`, `#debug-data`, and `#heuristic` [db/_metadata/PE.txt:1-7]().

Sources: [db/_metadata/PE.txt:1-7]()

## Rule File Structure and Scripting API

Each detection rule is a standalone script utilizing the DiE Scripting API. A typical rule defines metadata via `meta()` and implements a `detect()` function setting properties like `sName`, `sVersion`, `bDetected`, and `sOptions` [db/PE/_PE.0.sg:4-22](), [db/MSDOS/_MSDOS.0.sg:4-19]().

### Natural Language to Code Entity Mapping

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        ID["IdentificationName"]
        VER["SoftwareVersion"]
        CAT["RuleCategory"]
        OS["OperatingSystem"]
    end

    subgraph "CodeEntitySpace"
        SN["sName"]
        SV["sVersion"]
        META["meta()"]
        OP["PE.getOperationSystemName()"]
        RES["result()"]
    end

    ID -.-> SN
    VER -.-> SV
    CAT -.-> META
    OS -.-> OP
    SN & SV & OP -.-> RES
```
Sources: [db/PE/_PE.0.sg:4-22](), [db/MSDOS/_MSDOS.0.sg:4-19](), [db/ELF/_ELF.0.sg:4-20]()

## Specialized Detection Domains

The database is partitioned into specialized domains covering different technological ecosystems and file formats. Detailed information for each area can be found in the respective child pages:

- **Microsoft Tools Detection**: Rules for Microsoft development tools, Visual Studio versions, .NET Framework/Core runtimes, Warbird protection, installers, and SDK components. For details, see [Microsoft Tools Detection](#4.1).
- **Packer and Protector Detection**: Detection signatures for packers, protectors, cryptors, and obfuscators (such as UPX, MPRESS, VMProtect, ASProtect, Denuvo, and SecuROM). For details, see [Packer and Protector Detection](#4.2).
- **Compiler and Linker Detection**: Identification of compilers, linkers, language toolchains, and runtime environments (MinGW, Delphi, Free Pascal, DMC, TASM, Python, Go). For details, see [Compiler and Linker Detection](#4.3).
- **Legacy DOS and COM Detection**: Specialized rules for 16-bit MS-DOS executables, COM files, legacy viruses, bootloaders, and early protectors. For details, see [Legacy DOS and COM Detection](#4.4).
- **Libraries, Game Engines and Installers**: Comprehensive coverage for .NET and native libraries, game engines (Unity, Godot, Unreal, Director), installers, and SFX archives. For details, see [Libraries, Game Engines and Installers](#4.5).

Sources: [detectiteasy.cmake:4-6](), [db/_metadata/PE.txt:1-185]()

---

