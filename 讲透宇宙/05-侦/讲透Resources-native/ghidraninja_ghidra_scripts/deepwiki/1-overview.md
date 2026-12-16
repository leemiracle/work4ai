<!-- source: DeepWiki mcp.deepwiki.com · repo ghidraninja/ghidra_scripts · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an overview of the Ghidra Ninja scripts repository, a collection of specialized reverse engineering utilities that extend Ghidra's analysis capabilities. The repository contains Python scripts that integrate external tools with Ghidra to perform automated binary analysis, pattern detection, symbol recovery, and data export operations.

For installation and configuration details, see [Installation and Setup](#2). For detailed documentation of individual scripts, see [Core Scripts](#3).

## System Architecture

The Ghidra Ninja scripts operate as a modular extension system within Ghidra's scripting framework. Each script addresses specific analysis domains while sharing common integration patterns with the Ghidra API.

### Core System Components

```mermaid
graph TB
    subgraph "Ghidra Environment"
        GSM["Ghidra Script Manager"]
        GN["Ghidra Ninja Category"]
        GPA["Ghidra Program API"]
        GDB["currentProgram"]
    end
    
    subgraph "Script Collection"
        BW["binwalk.py"]
        YR["yara.py"]
        YS["YaraSearch.py"]
        SD["swift_demangler.py"]
        GR["golang_renamer.py"]
        EGR["export_gameboy_rom.py"]
    end
    
    subgraph "External Dependencies"
        BINWALK_CLI["binwalk command"]
        YARA_CLI["yara command"]
        SWIFT_CLI["swift command"]
    end
    
    subgraph "Supporting Files"
        GNH["ghidra_ninja_helpers.py"]
        YCR["yara-crypto.yar"]
    end
    
    GSM --> GN
    GN --> BW
    GN --> YR
    GN --> YS
    GN --> SD
    GN --> GR
    GN --> EGR
    
    BW --> BINWALK_CLI
    YR --> YARA_CLI
    YS --> YARA_CLI
    SD --> SWIFT_CLI
    
    YR --> GNH
    YS --> GNH
    YR --> YCR
    
    BW --> GPA
    YR --> GPA
    YS --> GPA
    SD --> GPA
    GR --> GPA
    EGR --> GPA
    
    GPA --> GDB
```

**Ghidra Ninja System Architecture**

The architecture demonstrates a hybrid approach where scripts leverage both Ghidra's internal APIs and external specialized tools. The `currentProgram` object serves as the primary interface for accessing loaded binary data, while external tools provide domain-specific analysis capabilities.

Sources: [README.md:1-38]()

### Functional Categories

The scripts are organized into three primary functional categories based on their analysis objectives:

```mermaid
graph TD
    subgraph "Pattern Detection"
        BW["binwalk.py<br/>Embedded File Detection"]
        YR["yara.py<br/>Crypto Pattern Matching"]
        YS["YaraSearch.py<br/>Custom Pattern Search"]
    end
    
    subgraph "Symbol Recovery"
        SD["swift_demangler.py<br/>Swift Symbol Demangling"]
        GR["golang_renamer.py<br/>Go Function Recovery"]
    end
    
    subgraph "Data Export"
        EGR["export_gameboy_rom.py<br/>ROM Export"]
    end
    
    subgraph "Ghidra Integration Points"
        BM["createBookmark()"]
        CM["setComment()"]
        RN["setName()"]
        DT["createData()"]
    end
    
    BW --> BM
    YR --> BM
    YS --> BM
    SD --> CM
    SD --> RN
    GR --> RN
    EGR --> DT
```

**Script Functional Categories and Ghidra Integration**

Each category employs specific Ghidra API methods to annotate analysis results within the program database. Pattern detection scripts primarily use `createBookmark()`, symbol recovery scripts use `setName()` and `setComment()`, while data export scripts interact with `createData()`.

Sources: [README.md:8-38]()

## External Tool Integration

The scripts implement a consistent pattern for integrating external command-line tools with Ghidra's analysis workflow:

| Script | External Tool | Integration Method | Output Processing |
|--------|---------------|-------------------|------------------|
| `binwalk.py` | `binwalk` | Command execution via `$PATH` | Parse results to create bookmarks |
| `yara.py` | `yara` | Command execution with rule file | Match results to program addresses |
| `YaraSearch.py` | `yara` | Command execution with custom rules | Interactive search interface |
| `swift_demangler.py` | `swift` | Demangle command invocation | Function name replacement |

### External Tool Dependencies

```mermaid
graph LR
    subgraph "System PATH Requirements"
        PATH["System PATH"]
        BINWALK_TOOL["binwalk executable"]
        YARA_TOOL["yara executable"]
        SWIFT_TOOL["swift executable"]
    end
    
    subgraph "Script Execution"
        BW_SCRIPT["binwalk.py"]
        YR_SCRIPT["yara.py"]
        YS_SCRIPT["YaraSearch.py"]
        SD_SCRIPT["swift_demangler.py"]
    end
    
    subgraph "Analysis Results"
        BOOKMARKS["Program Bookmarks"]
        COMMENTS["Function Comments"]
        NAMES["Function Names"]
    end
    
    PATH --> BINWALK_TOOL
    PATH --> YARA_TOOL
    PATH --> SWIFT_TOOL
    
    BW_SCRIPT --> BINWALK_TOOL
    YR_SCRIPT --> YARA_TOOL
    YS_SCRIPT --> YARA_TOOL
    SD_SCRIPT --> SWIFT_TOOL
    
    BW_SCRIPT --> BOOKMARKS
    YR_SCRIPT --> BOOKMARKS
    YS_SCRIPT --> BOOKMARKS
    SD_SCRIPT --> COMMENTS
    SD_SCRIPT --> NAMES
```

**External Tool Integration Pattern**

The integration pattern requires external tools to be available in the system `$PATH`. Scripts execute these tools as subprocesses and parse their output to create appropriate annotations in the Ghidra program database.

Sources: [README.md:10-22](), [README.md:30-30]()

## Repository Structure

The repository follows a flat structure with scripts and supporting files organized for direct integration with Ghidra's script manager:

| Component Type | Files | Purpose |
|----------------|-------|---------|
| Core Scripts | `binwalk.py`, `yara.py`, `YaraSearch.py`, `swift_demangler.py`, `golang_renamer.py`, `export_gameboy_rom.py` | Primary analysis functionality |
| Helper Modules | `ghidra_ninja_helpers.py` | Shared utility functions |
| Rule Files | `yara-crypto.yar` | Cryptographic pattern definitions |
| Documentation | `README.md` | Installation and usage instructions |
| Project Files | `LICENSE`, `.gitignore` | Project metadata and configuration |

The scripts appear in Ghidra's Script Manager under the "Ghidra Ninja" category when the repository is added as a script directory.

Sources: [README.md:6-6]()

## Analysis Workflow Integration

The scripts integrate with Ghidra's analysis workflow by operating on the `currentProgram` object and enhancing the program database with automated annotations. This approach allows analysts to:

1. Load a binary into Ghidra
2. Run appropriate Ghidra Ninja scripts based on the binary type
3. Review automatically generated bookmarks, comments, and renamed functions
4. Continue manual analysis with enhanced context

The scripts complement Ghidra's built-in analysis capabilities by providing specialized detection and recovery techniques for specific binary types and patterns.

Sources: [README.md:1-38]()

---

