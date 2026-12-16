<!-- source: DeepWiki mcp.deepwiki.com · repo ghidraninja/ghidra_scripts · page 3 Core Scripts · fetched 2026-11-16 -->

# Core Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This section documents the primary analysis scripts that comprise the Ghidra Ninja toolkit. These scripts extend Ghidra's reverse engineering capabilities by integrating specialized external tools and implementing custom analysis algorithms. Each script targets specific analysis domains including firmware analysis, cryptographic pattern detection, symbol recovery, and data extraction.

The core scripts are organized into functional categories detailed in sections [3.1](#3.1), [3.2](#3.2), and [3.3](#3.3). For information about helper modules and supporting infrastructure, see [Supporting Infrastructure](#4).

## Script Categories and Architecture

The core scripts are organized into three primary functional categories, each addressing distinct reverse engineering challenges:

### Core Script Classification

```mermaid
graph TB
    subgraph "Ghidra Ninja Core Scripts"
        subgraph "Binary Analysis & Pattern Detection"
            binwalk_py["binwalk.py"]
            yara_py["yara.py"] 
            YaraSearch_py["YaraSearch.py"]
        end
        
        subgraph "Symbol Recovery & Demangling"
            swift_demangler_py["swift_demangler.py"]
            golang_renamer_py["golang_renamer.py"]
        end
        
        subgraph "Data Export Utilities"
            export_gameboy_rom_py["export_gameboy_rom.py"]
        end
    end
    
    subgraph "Ghidra Integration Points"
        BookmarkManager["BookmarkManager"]
        FunctionManager["FunctionManager"] 
        CommentManager["CommentManager"]
        ProgramDatabase["Program Database"]
    end
    
    subgraph "External Tool Dependencies"
        binwalk_tool["binwalk CLI"]
        yara_tool["yara CLI"]
        swift_tool["swift demangle"]
        yara_crypto_yar["yara-crypto.yar"]
    end
    
    binwalk_py --> binwalk_tool
    binwalk_py --> BookmarkManager
    
    yara_py --> yara_tool
    yara_py --> yara_crypto_yar
    yara_py --> BookmarkManager
    
    YaraSearch_py --> yara_tool
    YaraSearch_py --> BookmarkManager
    
    swift_demangler_py --> swift_tool
    swift_demangler_py --> FunctionManager
    swift_demangler_py --> CommentManager
    
    golang_renamer_py --> FunctionManager
    golang_renamer_py --> ProgramDatabase
    
    export_gameboy_rom_py --> ProgramDatabase
```

Sources: [README.md:8-38]()

## External Tool Integration Architecture

The scripts leverage a hybrid architecture that combines Ghidra's internal APIs with external command-line tools to provide specialized analysis capabilities:

### Tool Integration and Data Flow

```mermaid
flowchart TD
    subgraph "System PATH Requirements"
        PATH_binwalk["binwalk in PATH"]
        PATH_yara["yara in PATH"] 
        PATH_swift["swift in PATH"]
    end
    
    subgraph "Ghidra Program Context"
        currentProgram["currentProgram"]
        currentAddress["currentAddress"]
        programMemory["Program Memory"]
        functionManager["FunctionManager"]
    end
    
    subgraph "Script Execution Layer"
        binwalk_py_exec["binwalk.py execution"]
        yara_py_exec["yara.py execution"]
        swift_demangler_py_exec["swift_demangler.py execution"]
        golang_renamer_py_exec["golang_renamer.py execution"]
        export_gameboy_rom_py_exec["export_gameboy_rom.py execution"]
    end
    
    subgraph "External Process Invocation"
        subprocess_binwalk["subprocess.call(binwalk)"]
        subprocess_yara["subprocess.call(yara)"]
        subprocess_swift["subprocess.call(swift demangle)"]
    end
    
    subgraph "Result Integration"
        bookmark_creation["Bookmark Creation"]
        comment_addition["Comment Addition"] 
        function_renaming["Function Renaming"]
        file_export["File Export"]
    end
    
    PATH_binwalk --> binwalk_py_exec
    PATH_yara --> yara_py_exec
    PATH_swift --> swift_demangler_py_exec
    
    currentProgram --> binwalk_py_exec & yara_py_exec & export_gameboy_rom_py_exec
    functionManager --> swift_demangler_py_exec & golang_renamer_py_exec
    programMemory --> yara_py_exec & golang_renamer_py_exec
    
    binwalk_py_exec --> subprocess_binwalk
    yara_py_exec --> subprocess_yara
    swift_demangler_py_exec --> subprocess_swift
    
    subprocess_binwalk --> bookmark_creation
    subprocess_yara --> bookmark_creation
    subprocess_swift --> comment_addition & function_renaming
    golang_renamer_py_exec --> function_renaming
    export_gameboy_rom_py_exec --> file_export
```

Sources: [README.md:10](), [README.md:22](), [README.md:30]()

## Script Processing Pipeline

Each script category implements a distinct processing pipeline that transforms raw binary data into actionable intelligence within Ghidra:

### Analysis Pipeline Overview

| Script | Input Source | External Tool | Processing Method | Ghidra Integration |
|--------|-------------|---------------|-------------------|-------------------|
| `binwalk.py` | Current program binary | `binwalk` CLI | Pattern matching for embedded files | Bookmark creation at identified offsets |
| `yara.py` | Program memory regions | `yara` CLI + `yara-crypto.yar` | Cryptographic constant detection | Bookmarks with crypto algorithm labels |
| `swift_demangler.py` | Function symbols | `swift demangle` | Symbol demangling | Function renaming + comment addition |
| `golang_renamer.py` | `.gopclntab` section | Internal parsing | Go runtime metadata extraction | Function renaming with recovered names |
| `export_gameboy_rom.py` | Program memory blocks | Internal processing | Sequential ROM block assembly | File export to filesystem |

### Cross-Script Integration Pattern

```mermaid
sequenceDiagram
    participant User
    participant GhidraScriptManager as "Ghidra Script Manager"
    participant CoreScript as "Core Script Instance"
    participant ExternalTool as "External CLI Tool"
    participant GhidraDB as "Ghidra Program Database"
    
    User->>GhidraScriptManager: Execute script from "Ghidra Ninja" category
    GhidraScriptManager->>CoreScript: Instantiate script with currentProgram
    CoreScript->>CoreScript: Validate external tool availability in PATH
    CoreScript->>GhidraDB: Extract relevant program data
    CoreScript->>ExternalTool: Invoke with program data
    ExternalTool-->>CoreScript: Return analysis results
    CoreScript->>CoreScript: Parse and filter results
    CoreScript->>GhidraDB: Create bookmarks/comments/rename functions
    CoreScript-->>User: Display completion status
```

Sources: [README.md:6](), [README.md:10](), [README.md:16](), [README.md:30](), [README.md:34]()

## Script Execution Requirements

Each core script has specific system requirements and dependencies that must be satisfied for proper operation:

### System Dependencies Matrix

| Script | External Tool | PATH Requirement | Additional Dependencies | Target Analysis Domain |
|--------|---------------|------------------|------------------------|------------------------|
| `binwalk.py` | `binwalk` | ✓ | None | Firmware images, embedded files |
| `yara.py` | `yara` | ✓ | `yara-crypto.yar` rules file | Cryptographic algorithms |
| `swift_demangler.py` | `swift` | ✓ | Swift toolchain | Swift compiled binaries |
| `golang_renamer.py` | None | ✗ | Internal `.gopclntab` parsing | Go compiled binaries |
| `export_gameboy_rom.py` | None | ✗ | GhidraBoy import compatibility | Game Boy ROM files |

The scripts are designed to fail gracefully when external dependencies are not available, providing clear error messages to guide users in resolving configuration issues.

Sources: [README.md:10](), [README.md:22](), [README.md:30](), [README.md:26](), [README.md:36]()

---

