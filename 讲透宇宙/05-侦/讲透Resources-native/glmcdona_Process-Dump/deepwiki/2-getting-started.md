<!-- source: DeepWiki mcp.deepwiki.com · repo glmcdona/Process-Dump · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pd/nmd_assembly.h](pd/nmd_assembly.h)
- [pd/simple.h](pd/simple.h)

</details>



This document provides installation instructions, basic usage examples, and common workflows for Process Dump. It covers the essential steps to begin using the tool for malware analysis and process memory extraction. For detailed information about the core dumping engine architecture, see [Process Dumping Engine](#4.2). For advanced monitoring capabilities, see [Advanced Process Monitoring](#6).

## Installation

Process Dump is available as pre-compiled binaries or can be built from source using Visual Studio.

### Download Pre-compiled Binaries

The easiest way to get started is to download the latest release:

| Architecture | Binary | Description |
|--------------|---------|-------------|
| 64-bit | `pd64.exe` | Recommended for modern Windows systems |
| 32-bit | `pd32.exe` | For legacy systems or specific compatibility needs |

Both versions are available from the GitHub releases page and support Windows 32-bit and 64-bit operating systems.

### Building from Source

For developers who want to compile from source:

1. Open the Visual Studio solution file at [pd.sln]()
2. Use Visual Studio 2019 or later (Community edition supported)
3. Build the project using the standard Visual Studio build process

The project configuration is defined in [pd/pd.vcxproj]() and includes both Win32 and x64 build targets.

**Sources:** [README.md:16-22]()

## Installation Workflow

```mermaid
flowchart TD
    START[("Start Installation")] --> CHOOSE{"Choose Installation Method"}
    
    CHOOSE --> DOWNLOAD["Download Pre-compiled Binary"]
    CHOOSE --> BUILD["Build from Source"]
    
    DOWNLOAD --> EXTRACT[("Extract pd64.exe or pd32.exe")]
    
    BUILD --> VS["Open pd.sln in Visual Studio"]
    VS --> COMPILE["Build Solution"]
    COMPILE --> OUTPUT[("pd.exe Generated")]
    
    EXTRACT --> SETUP["First-Time Setup"]
    OUTPUT --> SETUP
    
    SETUP --> CLEAN_DB["Generate Clean Hash Database"]
    CLEAN_DB --> READY[("Ready for Use")]
    
    CLEAN_DB --> GENQUICK["pd -db genquick<br/>(Fast, processes only)"]
    CLEAN_DB --> GENFULL["pd -db gen<br/>(Complete, includes file system)"]
    
    GENQUICK --> READY
    GENFULL --> READY
```

**Sources:** [README.md:16-22](), [pd.sln](), [pd/pd.vcxproj]()

## First-Time Setup

Before using Process Dump effectively, you should generate a clean hash database to avoid dumping known legitimate files.

### Clean Hash Database Generation

The clean hash database is used to filter out known good modules during dumping operations. This is handled by the hash database system components.

| Command | Purpose | Speed | Completeness |
|---------|---------|--------|--------------|
| `pd -db genquick` | Build database from running processes only | Fast | Basic |
| `pd -db gen` | Build database from file system and processes | Slow | Comprehensive |

The quick generation method only processes currently running modules, while the full generation includes:
- All files in `%WINDIR%`
- All files in `%HOMEPATH%`
- All files in `C:\Program Files\`
- All files in `C:\Program Files (x86)\`
- All modules in all running processes

The generated database is stored as `clean.hashes` in the application directory.

**Sources:** [README.md:26-28](), [README.md:56-57]()

## Command-Line Interface Overview

Process Dump uses a command-line interface defined in the main application logic. The core options are processed by the argument parsing system in the main executable.

```mermaid
flowchart LR
    CLI["pd.exe Command Line"] --> PARSE["Argument Parser"]
    PARSE --> OPTIONS["PD_OPTIONS Configuration"]
    
    OPTIONS --> MODE_SYSTEM["-system<br/>System-wide Dump"]
    OPTIONS --> MODE_PID["-pid<br/>Process ID Dump"]
    OPTIONS --> MODE_PROCESS["-p<br/>Process Name Dump"]
    OPTIONS --> MODE_MONITOR["-closemon<br/>Termination Monitor"]
    
    OPTIONS --> DB_OPS["Database Operations<br/>-db gen/genquick/add/rem"]
    OPTIONS --> OUTPUT_OPTS["Output Options<br/>-o path, -v verbose"]
    
    MODE_SYSTEM --> DUMP_ENGINE["dump_process Engine"]
    MODE_PID --> DUMP_ENGINE
    MODE_PROCESS --> DUMP_ENGINE
    MODE_MONITOR --> CLOSE_WATCHER["close_watcher System"]
    
    CLOSE_WATCHER --> DUMP_ENGINE
```

The `PD_OPTIONS` class stores configuration settings including thread count, output paths, and processing flags.

**Sources:** [pd/simple.h:16-53](), [README.md:39-85]()

## Basic Usage Examples

### Core Operations

| Operation | Command | Description |
|-----------|---------|-------------|
| System Dump | `pd -system` | Dump all unknown modules from all processes |
| Process ID Dump | `pd -pid 0x1a3` | Dump modules from specific process ID |
| Process Name Dump | `pd -p chrome.exe` | Dump modules from processes matching name |
| Termination Monitor | `pd -closemon` | Monitor and dump processes before termination |

### Advanced Usage

| Operation | Command | Description |
|-----------|---------|-------------|
| Specific Address | `pd -pid 0x1a3 -a 0x401000` | Dump code from specific memory address |
| Custom Output | `pd -system -o c:\dump\` | Set custom output directory |
| Verbose Mode | `pd -system -v` | Enable detailed logging |

**Sources:** [README.md:30-37](), [README.md:86-97]()

## Common Workflows

### Malware Analysis Workflow

The recommended workflow for malware analysis combines multiple Process Dump capabilities:

```mermaid
flowchart TD
    CLEAN_ENV["Clean Environment<br/>(VM Snapshot)"] --> BUILD_DB["Build Clean Database<br/>pd -db gen"]
    
    BUILD_DB --> START_MONITOR["Start Termination Monitor<br/>pd -closemon<br/>(Background Process)"]
    
    START_MONITOR --> EXECUTE["Execute Malware Sample"]
    
    EXECUTE --> AUTO_DUMP["Automatic Dumps<br/>(close_watcher triggers)"]
    AUTO_DUMP --> MANUAL_DUMP["Manual System Dump<br/>pd -system"]
    
    MANUAL_DUMP --> ANALYSIS["Analyze Dumped Files<br/>(Output Directory)"]
    
    subgraph "Dumped File Types"
        MODULES["Regular Modules<br/>process_PID_module.exe"]
        HIDDEN["Hidden Modules<br/>process_PID_hiddenmodule.dll"]
        CHUNKS["Code Chunks<br/>process_PID_codechunk.dll"]
    end
    
    ANALYSIS --> MODULES
    ANALYSIS --> HIDDEN
    ANALYSIS --> CHUNKS
```

### Process Monitoring Setup

For continuous monitoring of process termination events:

1. **Background Monitor**: Run `pd -closemon` in a separate command window
2. **Target Execution**: Execute the target process or malware sample
3. **Automatic Dumping**: The `close_watcher` system automatically intercepts termination events
4. **Output Collection**: Dumped files appear in the working directory

**Sources:** [README.md:100-113](), [README.md:134-137]()

## Output File Naming Convention

Process Dump generates files with descriptive names that indicate the source and type of dumped content:

| Pattern | Example | Description |
|---------|---------|-------------|
| Regular Module | `notepad_exe_PID2990_notepad.exe_7FF6E6630000_x64.exe` | Standard loaded module |
| Hidden Module | `notepad_exe_PID2990_hiddenmodule_16B8ABB0000_x86.dll` | Unregistered module |
| Code Chunk | `notepad_exe_PID2c54_codechunk_17BD0000_x86.dll` | Reconstructed executable region |

The naming convention includes:
- Process name
- Process ID (PID)
- Module type indicator
- Memory base address
- Architecture (x86/x64)

Code chunks are dumped twice with both x86 and x64 reconstructed headers to support different analysis scenarios.

**Sources:** [README.md:114-123]()

## Performance Considerations

Process Dump includes multi-threading capabilities for improved performance:

- **Default Thread Count**: 16 threads for parallel processing
- **Thread Control**: Use `-t <count>` to adjust thread count
- **Disable Threading**: Use `-nt` flag for single-threaded operation

The multi-threading is particularly beneficial when dumping from multiple processes simultaneously using the `-system` flag.

**Sources:** [README.md:84](), [README.md:138-141](), [pd/simple.h:26]()

---

