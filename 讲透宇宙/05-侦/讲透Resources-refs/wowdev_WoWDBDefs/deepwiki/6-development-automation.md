<!-- source: DeepWiki mcp.deepwiki.com · repo wowdev/WoWDBDefs · page 6 Development & Automation · fetched 2026-11-16 -->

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

