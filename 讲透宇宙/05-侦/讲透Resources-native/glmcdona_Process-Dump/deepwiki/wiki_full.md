# Page: Process Dump Overview

# Process Dump Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pd/nmd_assembly.h](pd/nmd_assembly.h)

</details>



## Purpose and Scope

Process Dump is a Windows reverse-engineering command-line tool designed to extract malware memory components back to disk for analysis. This document provides a comprehensive overview of the tool's architecture, core functionality, and operational modes. 

For detailed installation and usage instructions, see [Getting Started](#2). For information about the automated build and deployment system, see [CI/CD System](#3). For deep technical details about the PE analysis engine, see [PE Analysis Engine](#5).

## Core Functionality

Process Dump addresses a fundamental challenge in malware analysis: packed and obfuscated malware files that unpack themselves in memory during execution. While static analysis tools cannot effectively analyze packed executables on disk, Process Dump extracts the unpacked code from process memory for subsequent analysis.

The tool operates across Windows 32-bit and 64-bit systems and provides several key capabilities:

| Capability | Description |
|------------|-------------|
| **Process Memory Extraction** | Dumps executable modules from specific processes or system-wide |
| **Hidden Module Detection** | Identifies and extracts modules not properly registered in process module lists |
| **Code Chunk Reconstruction** | Locates loose executable code regions and reconstructs PE headers and import tables |
| **Import Reconstruction** | Rebuilds import tables using aggressive pattern matching |
| **Termination Monitoring** | Intercepts process termination to dump memory before processes exit |
| **Clean Hash Filtering** | Maintains database of known legitimate files to reduce noise |

Sources: [README.md:1-180]()

## System Architecture

The Process Dump system consists of four primary architectural layers, each containing specialized components that work together to analyze and extract process memory.

```mermaid
graph TB
    subgraph "Command Line Interface"
        pd_exe["pd.exe"]
        cli_parser["CLI Parser"]
    end
    
    subgraph "Core Processing Engine"
        dump_process["dump_process"]
        pe_header["pe_header"]
        pe_hash_database["pe_hash_database"]
    end
    
    subgraph "Advanced Monitoring System"
        close_watcher["close_watcher"]
        terminate_monitor_hook["terminate_monitor_hook"]
    end
    
    subgraph "Analysis Components"
        module_list["module_list"]
        export_list["export_list"]
        stream_wrapper["stream_wrapper"]
    end
    
    subgraph "Hash Database Files"
        clean_hashes["clean.hashes"]
        entrypoint_hashes["entrypoint.hashes"]
        shortentrypoints_hashes["shortentrypoints.hashes"]
    end
    
    pd_exe --> cli_parser
    cli_parser --> dump_process
    cli_parser --> close_watcher
    
    dump_process --> pe_header
    dump_process --> pe_hash_database
    dump_process --> module_list
    
    pe_header --> export_list
    pe_header --> stream_wrapper
    
    close_watcher --> terminate_monitor_hook
    close_watcher --> dump_process
    
    pe_hash_database --> clean_hashes
    pe_hash_database --> entrypoint_hashes
    pe_hash_database --> shortentrypoints_hashes
```

Sources: [README.md:1-180]()

## Core Component Interaction

The following diagram illustrates how the main code components interact during process analysis and memory extraction operations.

```mermaid
graph LR
    subgraph "Process Target Selection"
        system_flag["-system flag"]
        pid_flag["-pid flag"]
        process_flag["-p flag"]
        closemon_flag["-closemon flag"]
    end
    
    subgraph "Memory Analysis Pipeline"
        dump_process_func["dump_process()"]
        pe_header_parse["pe_header parsing"]
        module_enumeration["module_list enumeration"]
        export_reconstruction["export_list reconstruction"]
    end
    
    subgraph "Hash Filter System"
        clean_db_check["clean.hashes lookup"]
        entrypoint_db_check["entrypoint.hashes lookup"]
        hash_filter_decision["Hash Filter Decision"]
    end
    
    subgraph "Output Generation"
        pe_file_output["PE File Output"]
        codechunk_output["Code Chunk Output"]
        hidden_module_output["Hidden Module Output"]
    end
    
    subgraph "Advanced Monitoring"
        close_watcher_thread["close_watcher thread"]
        terminate_hook_inject["terminate_monitor_hook injection"]
    end
    
    system_flag --> dump_process_func
    pid_flag --> dump_process_func
    process_flag --> dump_process_func
    closemon_flag --> close_watcher_thread
    
    close_watcher_thread --> terminate_hook_inject
    terminate_hook_inject --> dump_process_func
    
    dump_process_func --> pe_header_parse
    dump_process_func --> module_enumeration
    
    pe_header_parse --> export_reconstruction
    pe_header_parse --> clean_db_check
    
    module_enumeration --> clean_db_check
    clean_db_check --> entrypoint_db_check
    entrypoint_db_check --> hash_filter_decision
    
    hash_filter_decision --> pe_file_output
    hash_filter_decision --> codechunk_output
    hash_filter_decision --> hidden_module_output
```

Sources: [README.md:23-85]()

## Operation Modes

Process Dump supports five primary operation modes, each designed for specific analysis scenarios:

### System-Wide Analysis Mode
Activated with the `-system` flag, this mode performs comprehensive memory analysis across all accessible processes on the system. The `dump_process` component iterates through running processes and applies hash database filtering to identify unknown components.

### Process-Specific Analysis Mode
Uses `-pid` or `-p` flags to target individual processes. The `-pid` flag accepts decimal or hexadecimal process identifiers, while `-p` accepts regular expressions for process name matching.

### Termination Monitoring Mode
The `-closemon` flag activates the `close_watcher` system, which uses the `terminate_monitor_hook` component to intercept process termination events. This mode is particularly effective for analyzing malware that performs cleanup operations before exiting.

### Address-Specific Dumping Mode
The `-a` flag enables extraction of code from specific memory addresses, with automatic PE header reconstruction for loose code regions.

### Hash Database Management Mode
The `-db` flag family manages the clean hash database system, including generation (`gen`, `genquick`), modification (`add`, `rem`), and maintenance (`clean`) operations.

Sources: [README.md:39-85]()

## Target Use Cases

Process Dump is primarily designed for three operational contexts:

### Malware Analysis Sandboxes
Automated analysis environments use the termination monitoring mode (`-closemon`) to capture intermediate processes and the system-wide mode (`-system`) for comprehensive extraction. The clean hash database reduces false positives by filtering known legitimate components.

### Manual Reverse Engineering
Security researchers use process-specific modes to extract unpacked malware components for static analysis tools like disassemblers and decompilers. The import reconstruction capability ensures extracted files maintain their original functionality relationships.

### Incident Response
The tool supports rapid extraction of suspicious processes during security incidents, with multi-threading capabilities enabling fast system-wide analysis without significantly impacting system performance.

Sources: [README.md:100-113]()

## Output File Naming Convention

Process Dump uses a structured naming convention to identify the source and characteristics of extracted components:

| Pattern | Description | Example |
|---------|-------------|---------|
| `processname_PID####_modulename_address_arch.ext` | Standard module dump | `notepad_exe_PID2990_kernel32_7FF123456000_x64.dll` |
| `processname_PID####_hiddenmodule_address_arch.ext` | Unregistered module | `notepad_exe_PID2990_hiddenmodule_16B8ABB0000_x86.dll` |
| `processname_PID####_codechunk_address_arch.ext` | Reconstructed code region | `notepad_exe_PID2c54_codechunk_17BD0000_x86.dll` |

The architecture suffixes (`x86`, `x64`) indicate the PE header format used for reconstruction, with code chunks generating both 32-bit and 64-bit variants for compatibility with different analysis tools.

Sources: [README.md:114-123]()

---

# Page: Getting Started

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

# Page: CI/CD System

# CI/CD System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)

</details>



## Purpose and Scope

This document covers the automated build and deployment infrastructure for the Process Dump project, implemented using GitHub Actions. The CI/CD system handles compilation of the `pd.exe` executable for both Win32 and x64 architectures, artifact management, and deployment workflows.

For information about the core application being built by this system, see [Core Application](#4). For details about the build configuration files themselves, see [Build System](#7.1).

## Overview

The Process Dump project uses GitHub Actions for continuous integration and deployment. The CI/CD pipeline is designed to automatically build the application whenever code changes are pushed to the repository, producing executable artifacts for both 32-bit and 64-bit Windows platforms.

```mermaid
graph TD
    PUSH["Push to Repository"] --> TRIGGER["GitHub Actions Trigger"]
    TRIGGER --> BUILD_MATRIX["Build Strategy Matrix"]
    BUILD_MATRIX --> WIN32["Win32 Build Job"]
    BUILD_MATRIX --> X64["x64 Build Job"]
    
    WIN32 --> CHECKOUT1["Checkout Code"]
    X64 --> CHECKOUT2["Checkout Code"]
    
    CHECKOUT1 --> MSBUILD1["Setup MSBuild"]
    CHECKOUT2 --> MSBUILD2["Setup MSBuild"]
    
    MSBUILD1 --> NUGET1["Restore NuGet Packages"]
    MSBUILD2 --> NUGET2["Restore NuGet Packages"]
    
    NUGET1 --> COMPILE1["MSBuild Compilation<br/>Platform=Win32"]
    NUGET2 --> COMPILE2["MSBuild Compilation<br/>Platform=x64"]
    
    COMPILE1 --> ARTIFACT1["Upload Win32 Executable"]
    COMPILE2 --> ARTIFACT2["Upload x64 Executable"]
    
    ARTIFACT1 --> STORAGE["GitHub Actions Artifacts"]
    ARTIFACT2 --> STORAGE
```

Sources: [.github/workflows/build.yml:1-46]()

## Build Workflows

The build system uses a matrix strategy to compile the application for multiple target platforms simultaneously. The workflow is defined in the main build configuration file and executes on every repository push.

### Build Configuration

The build workflow operates with the following key parameters:

| Parameter | Value | Description |
|-----------|--------|-------------|
| `SOLUTION_FILE_PATH` | `.` | Root directory containing the Visual Studio solution |
| `BUILD_CONFIGURATION` | `Release` | Build configuration type |
| `BUILD_FILE_PATH` | `.\${{ matrix.targetPlatform }}\Release\pd.exe` | Output path for compiled executable |

### Platform Matrix

The build system supports two target platforms through a GitHub Actions matrix strategy:

```mermaid
graph LR
    MATRIX["Build Matrix Strategy"] --> WIN32_JOB["Win32 Build Job"]
    MATRIX --> X64_JOB["x64 Build Job"]
    
    WIN32_JOB --> WIN32_STEPS["Build Steps"]
    X64_JOB --> X64_STEPS["Build Steps"]
    
    WIN32_STEPS --> WIN32_OUTPUT["Win32\Release\pd.exe"]
    X64_STEPS --> X64_OUTPUT["x64\Release\pd.exe"]
    
    WIN32_OUTPUT --> WIN32_ARTIFACT["Win32 Executable Artifact"]
    X64_OUTPUT --> X64_ARTIFACT["x64 Executable Artifact"]
```

### Build Process

Each build job follows this sequence:

1. **Code Checkout**: Uses `actions/checkout@v2` to retrieve the source code
2. **MSBuild Setup**: Configures MSBuild using `microsoft/setup-msbuild@v1.0.2`
3. **Package Restoration**: Restores NuGet packages with `nuget restore`
4. **Compilation**: Executes MSBuild with platform-specific parameters
5. **Artifact Upload**: Stores the compiled executable using `actions/upload-artifact@v2`

The MSBuild command executed is:
```
msbuild /m /p:Configuration=Release /p:Platform={Win32|x64} .
```

Sources: [.github/workflows/build.yml:14-46]()

## Deployment Strategies

The current CI/CD configuration focuses on build artifact generation rather than automated deployment. The build workflow uploads compiled executables as GitHub Actions artifacts, making them available for download and manual deployment.

### Artifact Management

The system generates the following artifacts:

| Artifact Name | Content | Build Path |
|---------------|---------|------------|
| `Win32 Executable` | 32-bit pd.exe | `.\Win32\Release\pd.exe` |
| `x64 Executable` | 64-bit pd.exe | `.\x64\Release\pd.exe` |

### Deployment Workflow

Currently, the deployment process consists of:

```mermaid
graph TD
    BUILD_COMPLETE["Build Jobs Complete"] --> ARTIFACTS_READY["Artifacts Available"]
    ARTIFACTS_READY --> MANUAL_DOWNLOAD["Manual Artifact Download"]
    MANUAL_DOWNLOAD --> DEPLOYMENT["Manual Deployment"]
    
    ARTIFACTS_READY --> RETENTION["Artifact Retention Policy"]
    RETENTION --> CLEANUP["Automatic Cleanup"]
```

**Note**: The provided workflow files show only the build and artifacts upload phases. Additional deployment workflows for automated release creation, development deployments, or commit-specific releases are not present in the current configuration files.

Sources: [.github/workflows/build.yml:41-46]()

## Trigger Conditions

The CI/CD pipeline is activated by repository push events, as defined in the workflow trigger configuration:

```yaml
on: [push]
```

This means the build process runs automatically whenever:
- Code is pushed to any branch
- New commits are added to existing branches
- Tags are pushed to the repository

The system does not currently include manual workflow dispatch or scheduled builds, focusing on push-triggered continuous integration.

Sources: [.github/workflows/build.yml:3]()

---

# Page: Build Workflows

# Build Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)

</details>



## Purpose and Scope

This document covers the automated build workflows that compile the Process Dump application for both Win32 and x64 architectures using GitHub Actions. The build system produces ready-to-deploy executables that are uploaded as artifacts for subsequent deployment workflows.

For information about how these build artifacts are deployed to releases, see [Deployment Strategies](#3.2). For details about the Visual Studio project configuration used by these workflows, see [Build System](#7.1).

## Build Trigger Configuration

The build workflow is configured to trigger on any push to the repository, ensuring continuous integration for all code changes. The workflow uses a matrix strategy to build multiple target platforms simultaneously.

### Trigger Events

| Event | Branches | Purpose |
|-------|----------|---------|
| `push` | All branches | Continuous integration builds |

### Environment Configuration

The workflow defines several key environment variables that control the build process:

| Variable | Value | Purpose |
|----------|--------|---------|
| `SOLUTION_FILE_PATH` | `.` | Root directory location of the Visual Studio solution |
| `BUILD_CONFIGURATION` | `Release` | Compilation configuration type |
| `BUILD_FILE_PATH` | `.\${{ matrix.targetPlatform }}\Release\pd.exe` | Output executable path |

Sources: [.github/workflows/build.yml:1-24]()

## Build Matrix Strategy

The workflow employs a matrix build strategy to compile the application for multiple target architectures simultaneously. This approach ensures both 32-bit and 64-bit versions are built with identical configuration and validation.

### Target Platform Matrix

```mermaid
graph TD
    TRIGGER["Push Event"] --> MATRIX["Build Matrix"]
    MATRIX --> WIN32["Win32 Build"]
    MATRIX --> X64["x64 Build"]
    
    WIN32 --> WIN32_MSBUILD["MSBuild Win32"]
    X64 --> X64_MSBUILD["MSBuild x64"]
    
    WIN32_MSBUILD --> WIN32_ARTIFACT["Win32 Executable Artifact"]
    X64_MSBUILD --> X64_ARTIFACT["x64 Executable Artifact"]
    
    WIN32_ARTIFACT --> WIN32_UPLOAD["Upload Win32 Executable"]
    X64_ARTIFACT --> X64_UPLOAD["Upload x64 Executable"]
```

### Matrix Configuration

The matrix strategy creates parallel build jobs for each target platform:

| Platform | Output Path | Artifact Name |
|----------|-------------|---------------|
| `Win32` | `.\Win32\Release\pd.exe` | `Win32 Executable` |
| `x64` | `.\x64\Release\pd.exe` | `x64 Executable` |

Sources: [.github/workflows/build.yml:18-24]()

## MSBuild Compilation Process

The compilation process uses MSBuild with specific configuration parameters to ensure consistent, optimized builds across both target platforms.

### Compilation Workflow

```mermaid
graph TD
    CHECKOUT["actions/checkout@v2"] --> SETUP["microsoft/setup-msbuild@v1.0.2"]
    SETUP --> RESTORE["nuget restore"]
    RESTORE --> MSBUILD["MSBuild Compilation"]
    MSBUILD --> UPLOAD["actions/upload-artifact@v2"]
    
    RESTORE --> RESTORE_CMD["nuget restore $SOLUTION_FILE_PATH"]
    MSBUILD --> MSBUILD_CMD["msbuild /m /p:Configuration=Release /p:Platform=$targetPlatform"]
    UPLOAD --> UPLOAD_PATH["Upload $BUILD_FILE_PATH"]
```

### Build Steps

The compilation process follows these sequential steps:

1. **Source Checkout**: Uses `actions/checkout@v2` to retrieve the repository code
2. **MSBuild Setup**: Configures MSBuild tools using `microsoft/setup-msbuild@v1.0.2`
3. **Package Restoration**: Restores NuGet packages for the solution
4. **Compilation**: Executes MSBuild with Release configuration
5. **Artifact Upload**: Uploads the compiled executable using `actions/upload-artifact@v2`

### MSBuild Parameters

The MSBuild command uses the following parameters:

| Parameter | Value | Purpose |
|-----------|--------|---------|
| `/m` | (flag) | Enable multi-processor build |
| `/p:Configuration` | `${{ env.BUILD_CONFIGURATION }}` | Set build configuration |
| `/p:Platform` | `${{ matrix.targetPlatform }}` | Set target platform |

Sources: [.github/workflows/build.yml:25-45]()

## Artifact Generation

The build workflow generates platform-specific artifacts that contain the compiled executables. These artifacts are stored in GitHub Actions and can be downloaded or used by subsequent deployment workflows.

### Artifact Configuration

Each matrix job produces a uniquely named artifact:

```mermaid
graph LR
    WIN32_BUILD["Win32 Build Job"] --> WIN32_EXE[".\Win32\Release\pd.exe"]
    X64_BUILD["x64 Build Job"] --> X64_EXE[".\x64\Release\pd.exe"]
    
    WIN32_EXE --> WIN32_ARTIFACT["Win32 Executable Artifact"]
    X64_EXE --> X64_ARTIFACT["x64 Executable Artifact"]
    
    WIN32_ARTIFACT --> GITHUB_STORAGE["GitHub Actions Storage"]
    X64_ARTIFACT --> GITHUB_STORAGE
```

### Artifact Properties

| Property | Configuration |
|----------|---------------|
| **Action** | `actions/upload-artifact@v2` |
| **Name Pattern** | `${{ matrix.targetPlatform }} Executable` |
| **Path Pattern** | `${{ env.BUILD_FILE_PATH }}` |
| **Retention** | GitHub Actions default (typically 90 days) |

The artifacts are automatically named based on the matrix platform value, producing:
- `Win32 Executable` containing the 32-bit version
- `x64 Executable` containing the 64-bit version

Sources: [.github/workflows/build.yml:41-45]()

## Build Environment

The build process runs on `windows-latest` GitHub Actions runners, providing a consistent Windows environment with the necessary development tools pre-installed.

### Runner Configuration

| Component | Configuration |
|-----------|---------------|
| **Operating System** | `windows-latest` |
| **MSBuild Version** | Latest available via `microsoft/setup-msbuild@v1.0.2` |
| **NuGet** | Pre-installed on runner |
| **Checkout Version** | `actions/checkout@v2` |

This environment ensures reliable compilation of the Windows-specific Process Dump application across both target architectures.

Sources: [.github/workflows/build.yml:16-29]()

---

# Page: Deployment Strategies

# Deployment Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy-create-releases.yml](.github/workflows/deploy-create-releases.yml)
- [.github/workflows/deploy-develop.yml](.github/workflows/deploy-develop.yml)
- [.github/workflows/deploy-releases.yml](.github/workflows/deploy-releases.yml)

</details>



This document covers the three automated deployment strategies implemented through GitHub Actions workflows for distributing Process Dump binaries. Each strategy serves different release management needs: continuous development builds, versioned releases, and ad-hoc releases from specific commits.

For information about the build process itself, see [Build Workflows](#3.1). For details about the core application being deployed, see [Core Application](#4).

## Overview

The Process Dump project uses three distinct GitHub Actions workflows to handle different deployment scenarios:

| Strategy | Workflow File | Purpose | Trigger |
|----------|---------------|---------|---------|
| Development | `deploy-develop.yml` | Continuous deployment of latest main | Push to main, manual |
| Versioned Release | `deploy-releases.yml` | Official versioned releases | Version tags, push to main |
| Commit-Specific | `deploy-create-releases.yml` | Manual releases from specific commits | Manual only |

## Deployment Architecture

```mermaid
flowchart TD
    subgraph "Trigger Sources"
        PUSH_MAIN["Push to main branch"]
        PUSH_TAG["Push version tag<br/>(v[0-9]+.[0-9]+)"]
        MANUAL_DEV["Manual workflow_dispatch<br/>(develop)"]
        MANUAL_COMMIT["Manual workflow_dispatch<br/>(commit + version)"]
    end
    
    subgraph "GitHub Actions Workflows"
        DEPLOY_DEV[".github/workflows/<br/>deploy-develop.yml"]
        DEPLOY_REL[".github/workflows/<br/>deploy-releases.yml"]
        DEPLOY_CREATE[".github/workflows/<br/>deploy-create-releases.yml"]
    end
    
    subgraph "Build Matrix"
        BUILD_WIN32["MSBuild Win32<br/>pd.exe → pd32.exe"]
        BUILD_X64["MSBuild x64<br/>pd.exe → pd64.exe"]
    end
    
    subgraph "GitHub Releases"
        REL_DEVELOP["GitHub Release: 'Develop'<br/>(overwrite assets)"]
        REL_VERSIONED["GitHub Release: 'v*.*'<br/>(create new release)"]
        REL_CUSTOM["GitHub Release: Custom Tag<br/>(create new release)"]
    end
    
    PUSH_MAIN --> DEPLOY_DEV
    PUSH_MAIN --> DEPLOY_REL
    PUSH_TAG --> DEPLOY_REL
    MANUAL_DEV --> DEPLOY_DEV
    MANUAL_COMMIT --> DEPLOY_CREATE
    
    DEPLOY_DEV --> BUILD_WIN32
    DEPLOY_DEV --> BUILD_X64
    DEPLOY_REL --> BUILD_WIN32
    DEPLOY_REL --> BUILD_X64
    DEPLOY_CREATE --> BUILD_WIN32
    DEPLOY_CREATE --> BUILD_X64
    
    BUILD_WIN32 --> REL_DEVELOP
    BUILD_X64 --> REL_DEVELOP
    BUILD_WIN32 --> REL_VERSIONED
    BUILD_X64 --> REL_VERSIONED
    BUILD_WIN32 --> REL_CUSTOM
    BUILD_X64 --> REL_CUSTOM
    
    DEPLOY_DEV -.-> REL_DEVELOP
    DEPLOY_REL -.-> REL_VERSIONED
    DEPLOY_CREATE -.-> REL_CUSTOM
```

Sources: [.github/workflows/deploy-develop.yml:1-97](), [.github/workflows/deploy-releases.yml:1-121](), [.github/workflows/deploy-create-releases.yml:1-131]()

## Development Deployment Strategy

The development deployment strategy provides continuous delivery of the latest main branch builds through the `BuildAndDeploy_Develop` workflow.

### Trigger Conditions

Development deployments are triggered by:
- Push events to the `main` branch [.github/workflows/deploy-develop.yml:4-6]()
- Manual `workflow_dispatch` events [.github/workflows/deploy-develop.yml:7]()

### Build Process

The workflow uses a matrix strategy to build both architectures simultaneously:

```mermaid
flowchart LR
    subgraph "Build Matrix"
        MATRIX["strategy.matrix.targetPlatform<br/>[Win32, x64]"]
    end
    
    subgraph "Build Steps"
        CHECKOUT["actions/checkout@v2"]
        MSBUILD_SETUP["microsoft/setup-msbuild@v1.0.2"]
        NUGET["nuget restore"]
        BUILD["msbuild /p:Configuration=Release<br/>/p:Platform=$targetPlatform"]
        UPLOAD["actions/upload-artifact@v2<br/>name: '$targetPlatform Executable'"]
    end
    
    subgraph "Artifacts"
        ARTIFACT_WIN32["Win32 Executable<br/>pd.exe"]
        ARTIFACT_X64["x64 Executable<br/>pd.exe"]
    end
    
    MATRIX --> CHECKOUT
    CHECKOUT --> MSBUILD_SETUP
    MSBUILD_SETUP --> NUGET
    NUGET --> BUILD
    BUILD --> UPLOAD
    UPLOAD --> ARTIFACT_WIN32
    UPLOAD --> ARTIFACT_X64
```

Sources: [.github/workflows/deploy-develop.yml:22-49]()

### Release Deployment

The release job downloads artifacts, renames executables, and overwrites the existing "Develop" release:

1. **Artifact Download**: Uses `actions/download-artifact@v2` to retrieve both `Win32 Executable` and `x64 Executable` artifacts [.github/workflows/deploy-develop.yml:58-70]()
2. **Renaming**: Renames `pd.exe` to `pd32.exe` and `pd64.exe` respectively [.github/workflows/deploy-develop.yml:63-74]()
3. **Asset Upload**: Uses `svenstaro/upload-release-action@v2` with `overwrite: true` to replace existing binaries in the "Develop" tag [.github/workflows/deploy-develop.yml:80-96]()

## Versioned Release Strategy

The versioned release strategy creates official releases triggered by version tags or main branch pushes through the `BuildAndDeploy_Release` workflow.

### Trigger Conditions

Versioned releases are triggered by:
- Push of version tags matching pattern `v[0-9]+.[0-9]+` [.github/workflows/deploy-releases.yml:5-7]()
- Push events to the `main` branch [.github/workflows/deploy-releases.yml:8-9]()
- Manual `workflow_dispatch` events [.github/workflows/deploy-releases.yml:10]()

### Release Creation Process

```mermaid
flowchart TD
    subgraph "Release Creation Steps"
        GET_TAG["WyriHaximus/github-action-get-previous-tag@v1<br/>fallback: 'Develop'"]
        CREATE_REL["actions/create-release@latest<br/>tag_name: $tag<br/>release_name: $tag"]
        UPLOAD_X86["actions/upload-release-asset@v1<br/>asset_name: pd32.exe"]
        UPLOAD_X64["actions/upload-release-asset@v1<br/>asset_name: pd64.exe"]
    end
    
    subgraph "Release Metadata"
        TAG_NAME["Tag Name: $previoustag.outputs.tag"]
        RELEASE_NAME["Release Name: $previoustag.outputs.tag"]
        UPLOAD_URL["Upload URL: $create_release.outputs.upload_url"]
    end
    
    GET_TAG --> CREATE_REL
    CREATE_REL --> UPLOAD_X86
    CREATE_REL --> UPLOAD_X64
    
    GET_TAG --> TAG_NAME
    CREATE_REL --> RELEASE_NAME
    CREATE_REL --> UPLOAD_URL
    
    TAG_NAME --> CREATE_REL
    UPLOAD_URL --> UPLOAD_X86
    UPLOAD_URL --> UPLOAD_X64
```

Sources: [.github/workflows/deploy-releases.yml:82-120]()

The workflow uses `WyriHaximus/github-action-get-previous-tag@v1` to determine the release tag [.github/workflows/deploy-releases.yml:82-86]() and creates a new GitHub release with `actions/create-release@latest` [.github/workflows/deploy-releases.yml:88-99](), then uploads both architecture binaries as release assets [.github/workflows/deploy-releases.yml:102-120]().

## Commit-Specific Release Strategy

The commit-specific release strategy enables manual creation of releases from any commit through the `BuildAndDeploy_CreateReleaseFromCommit` workflow.

### Manual Input Parameters

This workflow requires manual dispatch with two input parameters:

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `commit` | string | SHA1 commit to build and release | `a1b2c3d4e5f6...` |
| `version` | string | Version to release as | `v2.1` |

Sources: [.github/workflows/deploy-create-releases.yml:6-12]()

### Commit Checkout Process

The workflow checks out the specified commit using the `ref` parameter:

```yaml
- uses: actions/checkout@v2
  with:
    ref: ${{ github.event.inputs.commit }}
```

Sources: [.github/workflows/deploy-create-releases.yml:35-37]()

### Legacy Build Compatibility

This workflow includes additional artifact upload steps for backwards compatibility with older build output paths:

```mermaid
flowchart TD
    subgraph "Artifact Upload Strategy"
        PRIMARY["Upload: .$targetPlatform/Release/pd.exe<br/>name: '$targetPlatform Executable'"]
        LEGACY_X86["Upload: ./Release/pd.exe<br/>name: '$targetPlatform Executable'"]
        LEGACY_X64["Upload: ./x64/Release/pd.exe<br/>name: '$targetPlatform Executable'"]
    end
    
    subgraph "Build Matrix Execution"
        WIN32["Win32 Build"]
        X64["x64 Build"]
    end
    
    WIN32 --> PRIMARY
    X64 --> PRIMARY
    WIN32 --> LEGACY_X86
    X64 --> LEGACY_X64
```

Sources: [.github/workflows/deploy-create-releases.yml:52-68]()

### Custom Release Creation

The release creation uses the manual input version parameter directly:

```yaml
tag_name: ${{ github.event.inputs.version }}
release_name: ${{ github.event.inputs.version }}
```

Sources: [.github/workflows/deploy-create-releases.yml:104-105]()

## Common Build Configuration

All deployment strategies share identical build configuration through environment variables:

| Variable | Value | Purpose |
|----------|-------|---------|
| `SOLUTION_FILE_PATH` | `.` | Root solution path |
| `BUILD_CONFIGURATION` | `Release` | MSBuild configuration |
| `BUILD_FILE_PATH` | `.\${{ matrix.targetPlatform }}\Release\pd.exe` | Output executable path |

The MSBuild command is consistent across all workflows:
```
msbuild /m /p:Configuration=Release /p:Platform=$targetPlatform
```

Sources: [.github/workflows/deploy-develop.yml:9-16,27,43](), [.github/workflows/deploy-releases.yml:12-19,30,46](), [.github/workflows/deploy-create-releases.yml:14-21,32,50]()

## Asset Management

All workflows follow the same binary renaming and upload pattern:

1. Download `Win32 Executable` and `x64 Executable` artifacts
2. Rename `pd.exe` to `pd32.exe` and `pd64.exe` respectively  
3. Upload both binaries to the target GitHub release

The asset content type is consistently set to `application/zip` across all upload operations, despite the files being executables.

Sources: [.github/workflows/deploy-develop.yml:58-96](), [.github/workflows/deploy-releases.yml:61-120](), [.github/workflows/deploy-create-releases.yml:77-130]()

---

# Page: Core Application

# Core Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pd/pd.cpp](pd/pd.cpp)

</details>



The Core Application encompasses the main executable (`pd.exe`) and its primary orchestration logic. This document covers the main entry point, command-line interface, operation mode dispatch, and high-level application flow. For detailed information about specific processing engines, see [Process Dumping Engine](#4.2) and [Hash Database System](#4.3). For advanced monitoring capabilities, see [Advanced Process Monitoring](#6).

## Application Architecture

The core application is implemented as a console application that serves as the primary interface and orchestrator for all Process Dump functionality. It handles command-line parsing, privilege management, operation mode selection, and coordinates multi-threaded execution.

```mermaid
graph TB
    subgraph "Main Application Entry"
        MAIN["_tmain()<br/>pd.cpp:380"]
        PRIVILEGES["get_privileges()<br/>pd.cpp:63"]
        ELEVATED["is_elevated()<br/>pd.cpp:35"]
        CMDPARSE["Command Line Parsing<br/>pd.cpp:438-795"]
    end
    
    subgraph "Operation Modes"
        PID_MODE["Process ID Mode<br/>flagPidDump"]
        NAME_MODE["Process Name Mode<br/>flagProcessNameDump"] 
        SYSTEM_MODE["System Dump Mode<br/>flagSystemDump"]
        CLOSEMON_MODE["Close Monitor Mode<br/>flagDumpCloses"]
        DB_MODES["Database Operations<br/>flagDB_*"]
    end
    
    subgraph "Core Processing"
        DUMP_PROC["dump_process<br/>Single Process"]
        DUMP_SYS["dump_system()<br/>pd.cpp:254"]
        ADD_SYS_HASH["add_system_hashes()<br/>pd.cpp:149"]
        CLOSE_WATCH["close_watcher<br/>Process Monitor"]
    end
    
    subgraph "Supporting Infrastructure"
        PE_HASH_DB["pe_hash_database<br/>Clean Hash Management"]
        WORK_QUEUE["Queue<PROCESSENTRY32><br/>Multi-threading"]
        PD_OPTIONS["PD_OPTIONS<br/>Configuration"]
    end
    
    MAIN --> PRIVILEGES
    MAIN --> ELEVATED
    MAIN --> CMDPARSE
    
    CMDPARSE --> PID_MODE
    CMDPARSE --> NAME_MODE
    CMDPARSE --> SYSTEM_MODE
    CMDPARSE --> CLOSEMON_MODE
    CMDPARSE --> DB_MODES
    
    PID_MODE --> DUMP_PROC
    NAME_MODE --> DUMP_PROC
    SYSTEM_MODE --> DUMP_SYS
    CLOSEMON_MODE --> CLOSE_WATCH
    DB_MODES --> ADD_SYS_HASH
    
    DUMP_SYS --> WORK_QUEUE
    ADD_SYS_HASH --> WORK_QUEUE
    
    DUMP_PROC --> PE_HASH_DB
    DUMP_SYS --> PE_HASH_DB
    CLOSE_WATCH --> PE_HASH_DB
    
    MAIN --> PD_OPTIONS
    PD_OPTIONS --> DUMP_PROC
    PD_OPTIONS --> DUMP_SYS
    PD_OPTIONS --> CLOSE_WATCH
```

Sources: [pd/pd.cpp:1-1085]()

## Command-Line Interface Architecture

The application provides a comprehensive command-line interface that maps user intentions to specific code execution paths. The command parsing logic determines the operation mode and configures the application accordingly.

```mermaid
graph LR
    subgraph "Command Line Arguments"
        HELP["-h/--help<br/>flagHelp"]
        PID["-pid <pid><br/>flagPidDump"]
        PROC_NAME["-p <regex><br/>flagProcessNameDump"]
        SYSTEM["-system<br/>flagSystemDump"]
        CLOSEMON["-closemon<br/>flagDumpCloses"]
        DB_OPS["-db <cmd><br/>flagDB_*"]
        THREADS["-t <count><br/>options.NumberOfThreads"]
        VERBOSE["-v<br/>options.Verbose"]
        OUTPUT["-o <path><br/>options.set_output_path()"]
    end
    
    subgraph "Configuration Structure"
        PD_OPTS["PD_OPTIONS<br/>options"]
        IMPORT_REC["ImportRec<br/>-ni to disable"]
        DUMP_CHUNKS["DumpChunks<br/>-nc to disable"]
        FORCE_GEN["ForceGenHeader<br/>-g to enable"]
        EP_HASH["EntryPointHash<br/>-nep to disable"]
    end
    
    subgraph "Database Configuration"
        CLEAN_DB["clean_database<br/>clean.hashes"]
        EP_DB["ep_database<br/>entrypoints.hashes"] 
        EPSHORT_DB["epshort_database<br/>shortentrypoints.hashes"]
        CDB_PATH["-cdb <path><br/>Custom Clean DB"]
        EDB_PATH["-edb <path><br/>Custom EP DB"]
        ESDB_PATH["-esdb <path><br/>Custom EP Short DB"]
    end
    
    HELP --> PD_OPTS
    PID --> PD_OPTS
    PROC_NAME --> PD_OPTS
    SYSTEM --> PD_OPTS
    CLOSEMON --> PD_OPTS
    DB_OPS --> PD_OPTS
    THREADS --> PD_OPTS
    VERBOSE --> PD_OPTS
    OUTPUT --> PD_OPTS
    
    PD_OPTS --> IMPORT_REC
    PD_OPTS --> DUMP_CHUNKS
    PD_OPTS --> FORCE_GEN
    PD_OPTS --> EP_HASH
    
    CDB_PATH --> CLEAN_DB
    EDB_PATH --> EP_DB
    ESDB_PATH --> EPSHORT_DB
```

Sources: [pd/pd.cpp:438-795](), [pd/pd.cpp:388-401]()

## Multi-Threading Architecture

The application implements a sophisticated multi-threaded processing system using work queues to distribute process analysis tasks across multiple worker threads.

```mermaid
graph TB
    subgraph "Main Thread Coordination"
        MAIN_THREAD["Main Thread<br/>_tmain()"]
        THREAD_FACTORY["Thread Creation<br/>pd.cpp:179-183"]
        QUEUE_MONITOR["Queue Monitoring<br/>pd.cpp:189-209"]
    end
    
    subgraph "Work Queue System"
        PROCESS_QUEUE["Queue<PROCESSENTRY32><br/>work_queue"]
        SNAP_ENUM["CreateToolhelp32Snapshot<br/>Process Enumeration"]
        QUEUE_POP["work_queue.pop(entry)<br/>Thread Safe Access"]
    end
    
    subgraph "Worker Thread Pool"
        WORKER1["Worker Thread 1<br/>dump_process_worker()"]
        WORKER2["Worker Thread 2<br/>dump_process_worker()"]
        WORKERN["Worker Thread N<br/>options.NumberOfThreads"]
    end
    
    subgraph "Processing Functions"
        DUMP_WORKER["dump_process_worker()<br/>pd.cpp:227"]
        HASH_WORKER["add_process_hashes_worker()<br/>pd.cpp:133"]
        DUMP_PROC_INST["dump_process instance<br/>Per Worker"]
    end
    
    MAIN_THREAD --> THREAD_FACTORY
    MAIN_THREAD --> QUEUE_MONITOR
    
    SNAP_ENUM --> PROCESS_QUEUE
    THREAD_FACTORY --> WORKER1
    THREAD_FACTORY --> WORKER2  
    THREAD_FACTORY --> WORKERN
    
    WORKER1 --> QUEUE_POP
    WORKER2 --> QUEUE_POP
    WORKERN --> QUEUE_POP
    
    QUEUE_POP --> DUMP_WORKER
    QUEUE_POP --> HASH_WORKER
    
    DUMP_WORKER --> DUMP_PROC_INST
    HASH_WORKER --> DUMP_PROC_INST
    
    QUEUE_MONITOR --> |"Status Updates"| PROCESS_QUEUE
```

Sources: [pd/pd.cpp:149-224](), [pd/pd.cpp:254-371](), [pd/pd.cpp:227-251]()

## Application Modes and Control Flow

The application supports multiple distinct operation modes, each with specific initialization and execution patterns.

| Mode | Flag | Function | Description |
|------|------|----------|-------------|
| Process ID Dump | `flagPidDump` | Direct `dump_process` instantiation | Dumps specific process by PID |
| Process Name Dump | `flagProcessNameDump` | `process_find()` + iteration | Dumps processes matching regex pattern |
| System Dump | `flagSystemDump` | `dump_system()` | Dumps all accessible processes |
| Close Monitor | `flagDumpCloses` | `close_watcher` instantiation | Monitors and dumps terminating processes |
| Hash Database Gen | `flagDB_gen` | `add_system_hashes()` + folder additions | Generates comprehensive clean hash database |
| Quick Hash Gen | `flagDB_genQuick` | `add_system_hashes()` only | Generates hash database from running processes |

Sources: [pd/pd.cpp:977-1080](), [pd/pd.cpp:851-857]()

## Privilege and Security Management

The application implements comprehensive privilege escalation and security context management to ensure maximum access to target processes.

```mermaid
graph TB
    subgraph "Security Context Setup"
        GET_PRIVS["get_privileges()<br/>pd.cpp:63-89"]
        TOKEN_OPEN["OpenProcessToken()<br/>TOKEN_ADJUST_PRIVILEGES"]
        TOKEN_INFO["GetTokenInformation()<br/>TokenPrivileges"]
        ADJUST_PRIVS["AdjustTokenPrivileges()<br/>SE_PRIVILEGE_ENABLED"]
    end
    
    subgraph "Elevation Detection"
        IS_ELEVATED["is_elevated()<br/>pd.cpp:35-60"]
        TOKEN_ELEV["TokenElevation<br/>t_TokenElevation"]
        ELEV_TYPE["TokenElevationType<br/>e_ElevationType"]
        TYPE_CHECK["TokenElevationTypeFull<br/>TokenElevationTypeDefault"]
    end
    
    subgraph "Platform Detection"
        IS_WIN64["is_win64()<br/>pd.cpp:21-33"]
        WOW64_CHECK["IsWow64Process()<br/>Architecture Detection"]
        ARCH_WARNING["32-bit on 64-bit Warning<br/>pd.cpp:881-884"]
    end
    
    GET_PRIVS --> TOKEN_OPEN
    TOKEN_OPEN --> TOKEN_INFO
    TOKEN_INFO --> ADJUST_PRIVS
    
    IS_ELEVATED --> TOKEN_ELEV
    TOKEN_ELEV --> ELEV_TYPE
    ELEV_TYPE --> TYPE_CHECK
    
    IS_WIN64 --> WOW64_CHECK
    WOW64_CHECK --> ARCH_WARNING
```

Sources: [pd/pd.cpp:21-89](), [pd/pd.cpp:867-884]()

## Console and Signal Handling

The application implements robust console signal handling to ensure clean shutdown and proper resource cleanup, particularly important for the close monitoring mode.

```mermaid
graph LR
    subgraph "Console Control Setup"
        CONSOLE_HANDLER["ConsoleHandler()<br/>pd.cpp:92-114"]
        SET_HANDLER["SetConsoleCtrlHandler()<br/>pd.cpp:1057"]
        GLOBAL_FLAG["ConsoleRequestingClose<br/>pd.cpp:91"]
    end
    
    subgraph "Signal Types"
        CTRL_C["CTRL_C_EVENT<br/>Graceful Close"]
        CTRL_BREAK["CTRL_BREAK_EVENT<br/>Break Signal"]
        CTRL_CLOSE["CTRL_CLOSE_EVENT<br/>Window Close"]
        CTRL_LOGOFF["CTRL_LOGOFF_EVENT<br/>User Logoff"]
        CTRL_SHUTDOWN["CTRL_SHUTDOWN_EVENT<br/>System Shutdown"]
    end
    
    subgraph "Cleanup Process"
        CLEANUP_LOOP["Main Wait Loop<br/>pd.cpp:1071-1074"]
        STOP_MONITOR["watcher->stop_monitor()<br/>pd.cpp:1078"]
        DELETE_WATCHER["delete watcher<br/>pd.cpp:1079"]
    end
    
    SET_HANDLER --> CONSOLE_HANDLER
    
    CTRL_C --> CONSOLE_HANDLER
    CTRL_BREAK --> CONSOLE_HANDLER
    CTRL_CLOSE --> CONSOLE_HANDLER
    CTRL_LOGOFF --> CONSOLE_HANDLER
    CTRL_SHUTDOWN --> CONSOLE_HANDLER
    
    CONSOLE_HANDLER --> GLOBAL_FLAG
    GLOBAL_FLAG --> CLEANUP_LOOP
    CLEANUP_LOOP --> STOP_MONITOR
    STOP_MONITOR --> DELETE_WATCHER
```

Sources: [pd/pd.cpp:91-114](), [pd/pd.cpp:1056-1080]()

## Configuration Structure

The application uses a centralized configuration structure (`PD_OPTIONS`) to manage all operational parameters and settings.

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `ImportRec` | `bool` | `true` | Enable import reconstruction |
| `ForceGenHeader` | `bool` | `false` | Force PE header generation from scratch |
| `Verbose` | `bool` | `false` | Enable verbose output |
| `EntryPointOverride` | `int` | `-1` | Override entry point address |
| `ReconstructHeaderAsDll` | `bool` | `false` | Reconstruct headers as DLL format |
| `DumpChunks` | `bool` | `true` | Enable dumping loose code chunks |
| `EntryPointHash` | `bool` | `true` | Enable entry point hashing |
| `NumberOfThreads` | `int` | `16` | Number of worker threads |
| `ForceReconstructEntryPoint` | `bool` | `false` | Force entry point reconstruction |

Sources: [pd/pd.cpp:421-430]()

## Error Handling and Validation

The application implements comprehensive error handling and input validation throughout the command-line parsing and execution phases.

```mermaid
graph TB
    subgraph "Command Validation" 
        ARGC_CHECK["argc <= 1<br/>flagHelp = true"]
        MUTEX_CHECK["Mode Mutual Exclusion<br/>pd.cpp:851-857"]
        ADDR_PID_CHECK["Address requires PID<br/>pd.cpp:859-864"]
    end
    
    subgraph "Numeric Parsing"
        HEX_PREFIX["0x Prefix Detection<br/>pd.cpp:473-483"]
        PID_PARSE["swscanf PID Parsing<br/>pd.cpp:486-496"]
        ADDR_PARSE["swscanf Address Parsing<br/>pd.cpp:528-538"]
        THREAD_PARSE["Thread Count Parsing<br/>pd.cpp:589-604"]
    end
    
    subgraph "Directory Validation"
        DIR_EXIST["opendir() Validation<br/>pd.cpp:730-740"]
        PATH_APPEND["Trailing Slash Append<br/>pd.cpp:724-728"]
    end
    
    ARGC_CHECK --> |"No args"| MUTEX_CHECK
    MUTEX_CHECK --> |"Multiple modes"| ADDR_PID_CHECK
    
    HEX_PREFIX --> PID_PARSE
    HEX_PREFIX --> ADDR_PARSE
    HEX_PREFIX --> THREAD_PARSE
    
    DIR_EXIST --> PATH_APPEND
```

Sources: [pd/pd.cpp:435-436](), [pd/pd.cpp:851-864](), [pd/pd.cpp:473-604](), [pd/pd.cpp:730-740]()

---

# Page: Main Application Logic

# Main Application Logic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pd/pd.cpp](pd/pd.cpp)
- [pd/simple.h](pd/simple.h)

</details>



This document covers the main entry point and control flow of the Process Dump application (`pd.exe`), including command-line argument processing, operation mode selection, and the dispatch mechanisms that coordinate the tool's various capabilities. For information about the core process dumping algorithms, see [Process Dumping Engine](#4.2). For details about the advanced process monitoring capabilities, see [Advanced Process Monitoring](#6).

## Application Entry Point and Flow

The Process Dump application follows a traditional console application architecture with a centralized main function that handles initialization, argument parsing, and operation dispatch.

### Main Function Architecture

```mermaid
graph TD
    ENTRY["_tmain()"] --> PRIVILEGES["get_privileges()"]
    PRIVILEGES --> INIT_VARS["Initialize Variables"]
    INIT_VARS --> ARG_PARSE["Command Line Parsing Loop"]
    ARG_PARSE --> VALIDATION["Flag Validation"]
    VALIDATION --> WARNINGS["System Warnings"]
    WARNINGS --> DB_INIT["pe_hash_database Creation"]
    DB_INIT --> DB_OPS{Database Operations?}
    DB_OPS -->|Yes| DB_COMMANDS["Database Commands"]
    DB_OPS -->|No| DUMP_OPS{Dump Operations?}
    DUMP_COMMANDS --> END["Cleanup & Exit"]
    DUMP_OPS -->|flagPidDump| PID_DUMP["dump_process for PID"]
    DUMP_OPS -->|flagProcessNameDump| NAME_DUMP["Process Name Matching"]
    DUMP_OPS -->|flagSystemDump| SYS_DUMP["dump_system()"]
    DUMP_OPS -->|flagDumpCloses| CLOSE_MON["close_watcher Monitor"]
    PID_DUMP --> END
    NAME_DUMP --> END
    SYS_DUMP --> END
    CLOSE_MON --> END
```

The main function `_tmain()` at [pd/pd.cpp:380-1085]() serves as the central coordinator, handling privilege escalation, argument processing, and operation dispatch based on the parsed command-line flags.

**Sources:** [pd/pd.cpp:380-1085]()

### System Initialization and Privilege Management

The application performs several critical initialization steps before processing begins:

```mermaid
graph LR
    START["Application Start"] --> GET_PRIVS["get_privileges()"]
    GET_PRIVS --> CHECK_ELEVATION["is_elevated()"]
    CHECK_ELEVATION --> CHECK_ARCH["is_win64()"]
    CHECK_ARCH --> CONSOLE_HANDLER["ConsoleHandler Setup"]
    CONSOLE_HANDLER --> DB_PATHS["Database Path Setup"]
    
    GET_PRIVS -.-> TOKEN_PRIVS["TOKEN_PRIVILEGES"]
    CHECK_ELEVATION -.-> TOKEN_ELEVATION["TOKEN_ELEVATION"]
    CHECK_ARCH -.-> WOW64["IsWow64Process()"]
```

The privilege management system at [pd/pd.cpp:63-89]() attempts to enable all available token privileges using `AdjustTokenPrivileges()`, which is essential for accessing other processes' memory spaces. The elevation check at [pd/pd.cpp:35-60]() determines if the process is running with administrator privileges.

**Sources:** [pd/pd.cpp:21-33](), [pd/pd.cpp:35-60](), [pd/pd.cpp:63-89](), [pd/pd.cpp:91-114]()

## Command Line Processing Architecture

The command-line parsing system uses a sequential flag processing approach with extensive validation and error handling.

### Argument Processing Flow

```mermaid
graph TD
    ARGS_START["argc/argv Input"] --> HELP_CHECK{Help Flag?}
    HELP_CHECK -->|Yes| SHOW_HELP["Display Help Text"]
    HELP_CHECK -->|No| FLAG_LOOP["for i=1 to argc"]
    FLAG_LOOP --> FLAG_MATCH{Match Flag Type}
    
    FLAG_MATCH -->|"-pid"| PID_PARSE["Parse PID Value"]
    FLAG_MATCH -->|"-p"| PROCESS_PARSE["Parse Process Regex"]
    FLAG_MATCH -->|"-system"| SYS_FLAG["Set flagSystemDump"]
    FLAG_MATCH -->|"-db"| DB_PARSE["Parse DB Commands"]
    FLAG_MATCH -->|"-closemon"| CLOSE_FLAG["Set flagDumpCloses"]
    FLAG_MATCH -->|"-t"| THREAD_PARSE["Parse Thread Count"]
    FLAG_MATCH -->|"-c/-cdb"| CLEAN_DB_PARSE["Parse Clean DB Path"]
    FLAG_MATCH -->|"-o"| OUTPUT_PARSE["Parse Output Path"]
    FLAG_MATCH -->|Options| OPTION_FLAGS["Set Boolean Options"]
    
    PID_PARSE --> VALIDATE["Flag Validation"]
    PROCESS_PARSE --> VALIDATE
    SYS_FLAG --> VALIDATE
    DB_PARSE --> VALIDATE
    CLOSE_FLAG --> VALIDATE
    THREAD_PARSE --> VALIDATE
    CLEAN_DB_PARSE --> VALIDATE
    OUTPUT_PARSE --> VALIDATE
    OPTION_FLAGS --> VALIDATE
    
    VALIDATE --> FLAG_CONFLICTS{Conflicting Flags?}
    FLAG_CONFLICTS -->|Yes| ERROR_EXIT["Print Error & Exit"]
    FLAG_CONFLICTS -->|No| PARSED_COMPLETE["Parsing Complete"]
```

The parsing logic at [pd/pd.cpp:438-795]() processes each argument sequentially, with specific handling for different flag types and parameter extraction.

**Sources:** [pd/pd.cpp:438-795](), [pd/pd.cpp:850-864]()

### Command-Line Flag Categories

| Category | Flags | Purpose | Data Structure Impact |
|----------|-------|---------|----------------------|
| **Dump Operations** | `-pid`, `-p`, `-system`, `-closemon` | Define what to dump | Sets operation flags |
| **Database Commands** | `-db gen`, `-db add`, `-db clean` | Manage hash databases | Controls database operations |
| **Output Control** | `-o`, `-v`, `-nh` | Control output behavior | Modifies `PD_OPTIONS` |
| **Processing Options** | `-ni`, `-nc`, `-g`, `-t` | Modify dump behavior | Updates `PD_OPTIONS` fields |
| **Database Paths** | `-c`, `-edb`, `-esdb` | Specify database files | Sets database file paths |

The `PD_OPTIONS` structure defined in [pd/simple.h:16-53]() serves as the primary configuration container, holding processing preferences and output settings.

**Sources:** [pd/simple.h:16-53](), [pd/pd.cpp:421-431]()

## Operation Mode Dispatch

After parsing, the application dispatches to one of several mutually exclusive operation modes based on the flags set during argument processing.

### Operation Mode Selection Logic

```mermaid
graph TD
    DISPATCH_START["Flag Validation Complete"] --> DB_MODE_CHECK{Database Mode?}
    
    DB_MODE_CHECK -->|flagDB_clean| DB_CLEAN["db->clear_database()"]
    DB_MODE_CHECK -->|flagDB_add| DB_ADD["db->add_folder()"]
    DB_MODE_CHECK -->|flagDB_remove| DB_REMOVE["db->remove_folder()"]
    DB_MODE_CHECK -->|flagDB_gen| DB_GEN["add_system_hashes() + Folders"]
    DB_MODE_CHECK -->|flagDB_genQuick| DB_QUICK["add_system_hashes()"]
    
    DB_MODE_CHECK -->|No DB Mode| DUMP_MODE_CHECK{Dump Mode?}
    
    DUMP_MODE_CHECK -->|flagPidDump| PID_OPERATION["new dump_process(pid)"]
    DUMP_MODE_CHECK -->|flagProcessNameDump| NAME_OPERATION["process_find() + dump_process"]
    DUMP_MODE_CHECK -->|flagSystemDump| SYSTEM_OPERATION["dump_system()"]
    DUMP_MODE_CHECK -->|flagDumpCloses| MONITOR_OPERATION["new close_watcher()"]
    
    PID_OPERATION --> ADDRESS_CHECK{flagAddressDump?}
    ADDRESS_CHECK -->|Yes| ADDR_DUMP["dumper->dump_region(address)"]
    ADDRESS_CHECK -->|No| FULL_DUMP["dumper->dump_all()"]
    
    DB_CLEAN --> CLEANUP["Cleanup & Exit"]
    DB_ADD --> CLEANUP
    DB_REMOVE --> CLEANUP
    DB_GEN --> CLEANUP
    DB_QUICK --> CLEANUP
    NAME_OPERATION --> CLEANUP
    SYSTEM_OPERATION --> CLEANUP
    ADDR_DUMP --> CLEANUP
    FULL_DUMP --> CLEANUP
    MONITOR_OPERATION --> CONSOLE_WAIT["Wait for CTRL-C"]
    CONSOLE_WAIT --> MONITOR_CLEANUP["watcher->stop_monitor()"]
    MONITOR_CLEANUP --> CLEANUP
```

The dispatch logic at [pd/pd.cpp:891-1081]() ensures only one primary operation executes per invocation, with validation at [pd/pd.cpp:851-857]() preventing conflicting operations.

**Sources:** [pd/pd.cpp:851-864](), [pd/pd.cpp:891-1081]()

### Database Operations Implementation

The database operations provide hash database management capabilities:

```mermaid
graph LR
    DB_OPS["Database Operations"] --> CLEAN_OP["flagDB_clean"]
    DB_OPS --> ADD_OP["flagDB_add"]
    DB_OPS --> REMOVE_OP["flagDB_remove"] 
    DB_OPS --> GEN_OP["flagDB_gen"]
    DB_OPS --> QUICK_OP["flagDB_genQuick"]
    
    CLEAN_OP --> CLEAR_CALL["db->clear_database()"]
    ADD_OP --> ADD_CALL["db->add_folder(add_directory)"]
    REMOVE_OP --> REMOVE_CALL["db->remove_folder(add_directory)"]
    GEN_OP --> MULTI_OPERATIONS["add_system_hashes() + Multiple Folders"]
    QUICK_OP --> SYSTEM_HASH["add_system_hashes()"]
    
    MULTI_OPERATIONS --> FOLDERS["WINDIR, USERPROFILE, Program Files"]
```

Database operations at [pd/pd.cpp:891-967]() modify the clean hash database used to filter known legitimate files during process dumping operations.

**Sources:** [pd/pd.cpp:891-967]()

## Supporting Infrastructure

### Multi-threaded Processing Support

The application includes infrastructure for multi-threaded operations, particularly for system-wide processing:

```mermaid
graph TD
    SYSTEM_OP["System Operations"] --> WORK_QUEUE["Queue<PROCESSENTRY32>"]
    WORK_QUEUE --> PROCESS_ENUM["CreateToolhelp32Snapshot()"]
    PROCESS_ENUM --> QUEUE_POPULATE["work_queue.push(entry)"]
    QUEUE_POPULATE --> THREAD_CREATE["Create Worker Threads"]
    
    THREAD_CREATE --> HASH_WORKERS["add_process_hashes_worker()"]
    THREAD_CREATE --> DUMP_WORKERS["dump_process_worker()"]
    
    HASH_WORKERS --> WORK_PROCESSING["Process Queue Items"]
    DUMP_WORKERS --> WORK_PROCESSING
    WORK_PROCESSING --> THREAD_JOIN["Wait for Completion"]
```

The multi-threading support at [pd/pd.cpp:178-224]() and [pd/pd.cpp:283-371]() uses worker thread pools to process multiple processes concurrently during system-wide operations.

**Sources:** [pd/pd.cpp:133-145](), [pd/pd.cpp:178-224](), [pd/pd.cpp:227-251](), [pd/pd.cpp:283-371]()

### Process Discovery and Matching

For process name-based dumping, the application uses regex matching:

```mermaid
graph LR
    PROCESS_NAME["flagProcessNameDump"] --> REGEX_MATCH["process_find(processNameFilter)"]
    REGEX_MATCH --> MATCH_RESULTS["DynArray<process_description*>"]
    MATCH_RESULTS --> USER_CONFIRM{Multiple Matches?}
    USER_CONFIRM -->|Yes| CONFIRM_PROMPT["Display Matches + Confirm"]
    USER_CONFIRM -->|No| DUMP_LOOP["Process Each Match"]
    CONFIRM_PROMPT --> DUMP_LOOP
    DUMP_LOOP --> HASH_EXCLUDE["Exclude Dumped Hashes"]
```

The process discovery system at [pd/pd.cpp:992-1039]() allows users to specify processes by regex patterns, with confirmation prompts for multiple matches.

**Sources:** [pd/pd.cpp:992-1039](), [pd/simple.h:55-72]()

---

# Page: Process Dumping Engine

# Process Dumping Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pd/dump_process.cpp](pd/dump_process.cpp)
- [pd/dump_process.h](pd/dump_process.h)

</details>



The Process Dumping Engine is the core component responsible for analyzing running Windows processes, extracting PE files from memory, and reconstructing headers for malware analysis. This engine performs comprehensive memory scanning, hash-based filtering, and intelligent reconstruction of damaged or obfuscated PE files.

For PE file analysis and header reconstruction details, see [PE Analysis Engine](#5). For hash database filtering, see [Hash Database System](#4.3). For process termination monitoring, see [Advanced Process Monitoring](#6).

## Architecture Overview

The `dump_process` class serves as the central orchestrator for all memory analysis operations. It coordinates memory scanning, PE parsing, hash verification, and file reconstruction through a multi-phase pipeline.

### Core Process Analysis Pipeline

```mermaid
graph TD
    subgraph "Process Initialization"
        INIT["dump_process()"]
        OPEN["OpenProcess()"]
        SNAPSHOT["CreateToolhelp32Snapshot()"]
        NAME_LOAD["Load process name"]
    end
    
    subgraph "Export List Building"
        EXPORT_CHECK["build_export_list()"]
        MODULE_ENUM["module_list enumeration"]
        EXPORT_EXTRACT["Extract exports from modules"]
        EXPORT_STORE["Store in _export_list"]
    end
    
    subgraph "Memory Scanning Engine"
        MEM_WALK["Memory region walking"]
        MBI_INFO["get_mbi_info()"]
        MZ_SCAN["Scan for MZ signatures"]
        PE_VALIDATE["PE header validation"]
    end
    
    subgraph "Analysis & Filtering"
        HASH_CHECK["Hash against _db_clean"]
        PE_PROCESS["pe_header processing"]
        IMPORT_RECON["Import reconstruction"]
        CHUNK_DETECT["Code chunk detection"]
    end
    
    subgraph "Output Generation"
        DUMP_HEADER["dump_header()"]
        FILE_WRITE["Write PE files"]
        CHUNK_DUMP["Dump code chunks"]
    end
    
    INIT --> OPEN
    OPEN --> SNAPSHOT
    SNAPSHOT --> NAME_LOAD
    NAME_LOAD --> EXPORT_CHECK
    
    EXPORT_CHECK --> MODULE_ENUM
    MODULE_ENUM --> EXPORT_EXTRACT
    EXPORT_EXTRACT --> EXPORT_STORE
    
    EXPORT_STORE --> MEM_WALK
    MEM_WALK --> MBI_INFO
    MBI_INFO --> MZ_SCAN
    MZ_SCAN --> PE_VALIDATE
    
    PE_VALIDATE --> HASH_CHECK
    HASH_CHECK --> PE_PROCESS
    PE_PROCESS --> IMPORT_RECON
    IMPORT_RECON --> CHUNK_DETECT
    
    CHUNK_DETECT --> DUMP_HEADER
    DUMP_HEADER --> FILE_WRITE
    FILE_WRITE --> CHUNK_DUMP
```

Sources: [pd/dump_process.cpp:7-86](), [pd/dump_process.cpp:388-423](), [pd/dump_process.cpp:637-851]()

## Class Structure and Key Components

The `dump_process` class manages the complete lifecycle of process analysis through several key member variables and methods.

### Core Class Members

| Member Variable | Type | Purpose |
|----------------|------|---------|
| `_ph` | `HANDLE` | Process handle for memory operations |
| `_pid` | `DWORD` | Target process identifier |
| `_process_name` | `char*` | Sanitized process name for file naming |
| `_db_clean` | `pe_hash_database*` | Clean hash database for filtering |
| `_export_list` | `export_list` | Import reconstruction table |
| `_term_hook` | `terminate_monitor_hook*` | Process termination monitor |
| `_options` | `PD_OPTIONS*` | Configuration options |

Sources: [pd/dump_process.h:33-73]()

### Memory Analysis Data Structure

```mermaid
graph LR
    subgraph "MBI_BASIC_INFO Structure"
        BASE["base: __int64"]
        END["end: __int64"] 
        PROTECT["protect: DWORD"]
        VALID["valid: bool"]
        EXEC["executable: bool"]
    end
    
    subgraph "Memory Operations"
        VQ["VirtualQueryEx()"]
        RPM["ReadProcessMemory()"]
        MZ_CHECK["MZ signature check"]
    end
    
    subgraph "Analysis Results"
        PE_FOUND["PE module found"]
        CODE_CHUNK["Code chunk detected"]
        SKIP["Skip non-executable"]
    end
    
    VQ --> BASE
    VQ --> END
    VQ --> PROTECT
    VQ --> VALID
    VQ --> EXEC
    
    BASE --> RPM
    VALID --> MZ_CHECK
    EXEC --> MZ_CHECK
    
    MZ_CHECK --> PE_FOUND
    MZ_CHECK --> CODE_CHUNK
    VALID --> SKIP
```

Sources: [pd/dump_process.h:24-31](), [pd/dump_process.cpp:126-159]()

## Process Dumping Operations

### Complete Process Analysis

The `dump_all()` method performs comprehensive analysis of all process memory regions, identifying PE modules and loose code chunks.

#### Memory Scanning Algorithm

```mermaid
graph TD
    subgraph "Phase 1: Executable Heap Discovery"
        START_SCAN["address = 0"]
        GET_MBI["get_mbi_info(address)"]
        CHECK_EXEC["mbi_info.executable?"]
        ADD_HEAP["executable_heaps.insert()"]
        NEXT_ADDR["address = mbi_info.end + 1"]
    end
    
    subgraph "Phase 2: PE Module Processing"
        SCAN_MZ["Scan for MZ signatures"]
        CREATE_PE["new pe_header()"]
        PROCESS_PE["process_pe_header()"]
        CHECK_HASH["!_db_clean->contains(hash)"]
        DUMP_MODULE["dump_header()"]
        EXCLUDE_HEAP["Remove from executable_heaps"]
    end
    
    subgraph "Phase 3: Code Chunk Analysis"
        ORPHAN_HEAP["Process orphaned heaps"]
        HASH_HEADER["hash_codechunk_header()"]
        BUILD_IMPORTS["get_imports_information()"]
        MIN_IMPORTS["import_count >= 2?"]
        DUMP_CHUNK["Dump as code chunk"]
    end
    
    START_SCAN --> GET_MBI
    GET_MBI --> CHECK_EXEC
    CHECK_EXEC --> ADD_HEAP
    ADD_HEAP --> NEXT_ADDR
    NEXT_ADDR --> GET_MBI
    
    GET_MBI --> SCAN_MZ
    SCAN_MZ --> CREATE_PE
    CREATE_PE --> PROCESS_PE
    PROCESS_PE --> CHECK_HASH
    CHECK_HASH --> DUMP_MODULE
    DUMP_MODULE --> EXCLUDE_HEAP
    
    EXCLUDE_HEAP --> ORPHAN_HEAP
    ORPHAN_HEAP --> HASH_HEADER
    HASH_HEADER --> BUILD_IMPORTS
    BUILD_IMPORTS --> MIN_IMPORTS
    MIN_IMPORTS --> DUMP_CHUNK
```

Sources: [pd/dump_process.cpp:637-851](), [pd/dump_process.cpp:656-674](), [pd/dump_process.cpp:783-846]()

### Hash-Based Analysis

The engine uses multiple hash types for comprehensive analysis and filtering:

| Hash Type | Method | Purpose |
|-----------|--------|---------|
| Full Module Hash | `header->get_hash()` | Primary module identification |
| Entry Point Hash | `header->get_hash_ep()` | Entry point signature |
| Short Entry Point Hash | `header->get_hash_ep_short()` | Compact entry point signature |
| Code Chunk Hash | `hash_codechunk_header()` | Loose code identification |
| Import Hash | `import_summary.HASH_GENERIC` | Import pattern matching |

Sources: [pd/dump_process.cpp:249-282](), [pd/dump_process.cpp:367-386](), [pd/dump_process.cpp:817-840]()

## Export List Construction

The engine builds comprehensive export lists to enable accurate import reconstruction for damaged PE files.

### Export List Building Process

```mermaid
graph TD
    subgraph "Module Discovery"
        MOD_LIST["new module_list(_pid)"]
        ITERATE["Iterate _modules map"]
        GET_MODULE["module* from address"]
    end
    
    subgraph "Export Extraction"
        CREATE_HEADER["new pe_header(address)"]
        PROC_HEADER["process_pe_header()"]
        PROC_SECTIONS["process_sections()"]
        PROC_EXPORTS["process_export_directory()"]
        GET_EXPORTS["header->get_exports()"]
    end
    
    subgraph "Export Storage"
        ADD_EXPORTS["_export_list.add_exports()"]
        CLEANUP["delete header"]
        NEXT_MODULE["Next module"]
    end
    
    MOD_LIST --> ITERATE
    ITERATE --> GET_MODULE
    GET_MODULE --> CREATE_HEADER
    
    CREATE_HEADER --> PROC_HEADER
    PROC_HEADER --> PROC_SECTIONS
    PROC_SECTIONS --> PROC_EXPORTS
    PROC_EXPORTS --> GET_EXPORTS
    
    GET_EXPORTS --> ADD_EXPORTS
    ADD_EXPORTS --> CLEANUP
    CLEANUP --> NEXT_MODULE
    NEXT_MODULE --> ITERATE
```

Sources: [pd/dump_process.cpp:388-423](), [pd/dump_process.cpp:403-416]()

## Process Termination Monitoring

The engine provides sophisticated process termination monitoring capabilities for dynamic analysis scenarios.

### Termination Monitoring Workflow

```mermaid
graph TD
    subgraph "Monitor Setup"
        START_MON["monitor_close_start()"]
        CREATE_HOOK["new terminate_monitor_hook()"]
        BUILD_EXPORTS["Build kernel32/ntdll exports"]
        HOOK_TERM["hook_terminate()"]
    end
    
    subgraph "Monitoring Loop"
        CHECK_WAIT["monitor_close_is_waiting()"]
        IS_WAITING["_term_hook->is_terminate_waiting()"]
        DUMP_RESUME["monitor_close_dump_and_resume()"]
        DUMP_ALL["dump_all()"]
        RESUME["_term_hook->resume_terminate()"]
    end
    
    subgraph "Cleanup"
        STOP_MON["monitor_close_stop()"]
        DELETE_HOOK["delete _term_hook"]
    end
    
    START_MON --> CREATE_HOOK
    CREATE_HOOK --> BUILD_EXPORTS
    BUILD_EXPORTS --> HOOK_TERM
    
    HOOK_TERM --> CHECK_WAIT
    CHECK_WAIT --> IS_WAITING
    IS_WAITING --> DUMP_RESUME
    DUMP_RESUME --> DUMP_ALL
    DUMP_ALL --> RESUME
    
    RESUME --> STOP_MON
    STOP_MON --> DELETE_HOOK
```

Sources: [pd/dump_process.cpp:567-594](), [pd/dump_process.cpp:617-635](), [pd/dump_process.h:66-70]()

## File Output and Naming

The engine generates structured file names for dumped modules and code chunks to facilitate analysis organization.

### File Naming Convention

```
{process_name}_PID{hex_pid}_{module_name}_{base_address}_{architecture}.{extension}
```

Examples:
- `notepad_PIDabc_kernel32_12345678_x64.dll`
- `malware_PID1234_codechunk_87654321_x86.exe`

| Component | Source | Purpose |
|-----------|--------|---------|
| `process_name` | Sanitized from `tmpModule.szModule` | Process identification |
| `hex_pid` | `_pid` in hexadecimal | Process instance |
| `module_name` | `header->get_name()` | Module identification |
| `base_address` | Memory base address | Location reference |
| `architecture` | `header->is_64()` | Architecture specification |
| `extension` | PE type detection | File type indication |

Sources: [pd/dump_process.cpp:47-58](), [pd/dump_process.cpp:470-478](), [pd/dump_process.cpp:749-752]()

## Configuration and Limits

The engine implements several configurable limits and options to manage performance and resource usage.

### Key Configuration Constants

| Constant | Value | Purpose |
|----------|-------|---------|
| `PAGE_SIZE` | `0x1000` | Memory page size for scanning |
| `CODECHUNK_HEADER_HASH_SIZE` | `0x200` | Code chunk hash sample size |
| `CODECHUNK_NEW_HASH_LIMIT` | `500` | Maximum unique code chunks per process |

### Processing Options

The engine respects various `PD_OPTIONS` flags:
- `DumpChunks` - Enable code chunk detection and dumping
- `ImportRec` - Enable import reconstruction
- `ForceGenHeader` - Force PE header generation over existing headers
- `Verbose` - Enable detailed logging output

Sources: [pd/dump_process.h:16-18](), [pd/dump_process.cpp:167](), [pd/dump_process.cpp:324-330](), [pd/dump_process.cpp:804-808]()

---

# Page: Hash Database System

# Hash Database System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pd/pe_hash_database.cpp](pd/pe_hash_database.cpp)
- [pd/pe_hash_database.h](pd/pe_hash_database.h)

</details>



## Purpose and Scope

The Hash Database System provides intelligent filtering capabilities for the Process Dump tool by maintaining databases of known clean file signatures. This system prevents the extraction of legitimate system files and applications during malware analysis, allowing analysts to focus on suspicious and unknown binaries. The system manages three types of hash databases for comprehensive file identification and employs multi-threaded access controls for safe concurrent operation.

For information about the PE file analysis that generates these hashes, see [PE Header Analysis](#5.1). For details about how the hash database integrates with the main process dumping workflow, see [Process Dumping Engine](#4.2).

## System Architecture

The hash database system is implemented through the `pe_hash_database` class, which manages three distinct hash databases and provides thread-safe operations for hash storage, retrieval, and file processing.

```mermaid
graph TB
    subgraph "pe_hash_database Class"
        DB_MANAGER["pe_hash_database"]
        LOCK["CRITICAL_SECTION _lock"]
        CLEAN_PATH["_clean_database_path"]
        EP_PATH["_ep_database_path"]
        EPSHORT_PATH["_epshort_database_path"]
    end
    
    subgraph "Hash Storage"
        CLEAN_SET["_clean_hashes<br/>unordered_set<uint64>"]
        EP_SET["_ep_hashes<br/>unordered_set<uint64>"]
        EPSHORT_SET["_epshort_hashes<br/>unordered_set<uint64>"]
    end
    
    subgraph "File Operations"
        ADD_FILE["add_file()"]
        REMOVE_FILE["remove_file()"]
        ADD_FOLDER["add_folder()"]
        REMOVE_FOLDER["remove_folder()"]
    end
    
    subgraph "Hash Operations"
        CONTAINS["contains()"]
        CONTAINS_EP["contains_ep()"]
        CONTAINS_EPSHORT["contains_epshort()"]
        ADD_HASHES["add_hashes()"]
        ADD_HASHES_EPS["add_hashes_eps()"]
    end
    
    subgraph "Persistence"
        SAVE["save()"]
        LOAD["Constructor Loading"]
    end
    
    DB_MANAGER --> CLEAN_SET
    DB_MANAGER --> EP_SET
    DB_MANAGER --> EPSHORT_SET
    DB_MANAGER --> LOCK
    
    CLEAN_PATH --> CLEAN_SET
    EP_PATH --> EP_SET
    EPSHORT_PATH --> EPSHORT_SET
    
    ADD_FILE --> CLEAN_SET
    ADD_FILE --> EP_SET
    ADD_FILE --> EPSHORT_SET
    
    CONTAINS --> CLEAN_SET
    CONTAINS_EP --> EP_SET
    CONTAINS_EPSHORT --> EPSHORT_SET
    
    SAVE --> CLEAN_PATH
    SAVE --> EP_PATH
    SAVE --> EPSHORT_PATH
    
    LOAD --> CLEAN_SET
    LOAD --> EP_SET
    LOAD --> EPSHORT_SET
```

Sources: [pd/pe_hash_database.h:23-57](), [pd/pe_hash_database.cpp:16-131]()

## Database Types and Structure

The system maintains three specialized hash databases, each serving a specific purpose in the file identification process:

### Database Types

| Database Type | Hash Set | Purpose | File Extension |
|---------------|----------|---------|----------------|
| Clean Hashes | `_clean_hashes` | Known legitimate files | `.hashes` |
| Entry Point Hashes | `_ep_hashes` | Entry point signatures | `.hashes` |
| Short Entry Point Hashes | `_epshort_hashes` | Abbreviated entry point signatures | `.hashes` |

### Hash Storage Implementation

```mermaid
graph LR
    subgraph "Hash Database Files"
        CLEAN_FILE["clean.hashes<br/>(Binary File)"]
        EP_FILE["entrypoint.hashes<br/>(Binary File)"]
        EPSHORT_FILE["shortentrypoints.hashes<br/>(Binary File)"]
    end
    
    subgraph "In-Memory Hash Sets"
        CLEAN_MEMORY["_clean_hashes<br/>unordered_set<uint64>"]
        EP_MEMORY["_ep_hashes<br/>unordered_set<uint64>"]
        EPSHORT_MEMORY["_epshort_hashes<br/>unordered_set<uint64>"]
    end
    
    subgraph "Hash Computation"
        PE_HEADER["pe_header class"]
        GET_HASH["get_hash()"]
        GET_HASH_EP["get_hash_ep()"]
        GET_HASH_EP_SHORT["get_hash_ep_short()"]
    end
    
    CLEAN_FILE --> CLEAN_MEMORY
    EP_FILE --> EP_MEMORY
    EPSHORT_FILE --> EPSHORT_MEMORY
    
    PE_HEADER --> GET_HASH
    PE_HEADER --> GET_HASH_EP
    PE_HEADER --> GET_HASH_EP_SHORT
    
    GET_HASH --> CLEAN_MEMORY
    GET_HASH_EP --> EP_MEMORY
    GET_HASH_EP_SHORT --> EPSHORT_MEMORY
```

Sources: [pd/pe_hash_database.h:25-31](), [pd/pe_hash_database.cpp:21-33](), [pd/pe_hash_database.cpp:36-128]()

## Hash Computation and Checking

The system integrates with the `pe_header` class to compute and verify file hashes during the analysis process.

### Hash Computation Process

The hash computation process follows this workflow when processing files:

```mermaid
graph TD
    INPUT_FILE["Input PE File"]
    PE_HEADER_INIT["pe_header(file, options)"]
    PROCESS_HEADER["process_pe_header()"]
    PROCESS_SECTIONS["process_sections()"]
    CHECK_PARSED["somewhat_parsed()"]
    
    COMPUTE_HASHES["Compute Hashes"]
    HASH_MAIN["get_hash()"]
    HASH_EP["get_hash_ep()"]
    HASH_EP_SHORT["get_hash_ep_short()"]
    
    STORE_HASHES["Store in Database"]
    CLEANUP["delete pe_header"]
    
    INPUT_FILE --> PE_HEADER_INIT
    PE_HEADER_INIT --> PROCESS_HEADER
    PROCESS_HEADER --> PROCESS_SECTIONS
    PROCESS_SECTIONS --> CHECK_PARSED
    
    CHECK_PARSED --> |"Success"| COMPUTE_HASHES
    CHECK_PARSED --> |"Failed"| CLEANUP
    
    COMPUTE_HASHES --> HASH_MAIN
    COMPUTE_HASHES --> HASH_EP
    COMPUTE_HASHES --> HASH_EP_SHORT
    
    HASH_MAIN --> STORE_HASHES
    HASH_EP --> STORE_HASHES
    HASH_EP_SHORT --> STORE_HASHES
    
    STORE_HASHES --> CLEANUP
```

Sources: [pd/pe_hash_database.cpp:397-466](), [pd/pe_hash_database.cpp:468-500]()

### Hash Checking Functions

The system provides three primary hash checking functions:

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `contains(hash)` | Check if hash exists in clean database | `bool` |
| `contains_ep(hash)` | Check if hash exists in entry point database | `bool` |
| `contains_epshort(hash)` | Check if hash exists in short entry point database | `bool` |

Sources: [pd/pe_hash_database.cpp:382-395](), [pd/pe_hash_database.h:50-52]()

## File and Folder Processing

The system supports both individual file processing and recursive folder processing with pattern matching capabilities.

### File Processing Workflow

```mermaid
graph TD
    subgraph "File Processing Entry Points"
        ADD_FILE["add_file(filename)"]
        REMOVE_FILE["remove_file(filename)"]
        ADD_FOLDER["add_folder(dir, filter, recursive)"]
        REMOVE_FOLDER["remove_folder(dir, filter, recursive)"]
    end
    
    subgraph "File Validation"
        IS_MZ["_is_mz(stream)"]
        PATH_EXPAND["ExpandEnvironmentStrings()"]
        PATH_MATCH["PathMatchSpec()"]
    end
    
    subgraph "Directory Processing"
        OPENDIR["opendir()"]
        READDIR["readdir()"]
        FILTER_CHECK["Filter Match Check"]
        RECURSIVE_CALL["Recursive Subdirectory Call"]
    end
    
    subgraph "Hash Operations"
        PE_ANALYSIS["PE Header Analysis"]
        HASH_COMPUTE["Hash Computation"]
        HASH_STORE["Hash Storage/Removal"]
    end
    
    ADD_FOLDER --> PATH_EXPAND
    ADD_FOLDER --> OPENDIR
    OPENDIR --> READDIR
    READDIR --> PATH_MATCH
    PATH_MATCH --> FILTER_CHECK
    FILTER_CHECK --> |"Match"| IS_MZ
    FILTER_CHECK --> |"Directory + Recursive"| RECURSIVE_CALL
    
    IS_MZ --> |"Valid PE"| PE_ANALYSIS
    ADD_FILE --> IS_MZ
    
    PE_ANALYSIS --> HASH_COMPUTE
    HASH_COMPUTE --> HASH_STORE
    
    REMOVE_FILE --> PE_ANALYSIS
    REMOVE_FOLDER --> PATH_EXPAND
```

Sources: [pd/pe_hash_database.cpp:211-297](), [pd/pe_hash_database.cpp:300-379](), [pd/pe_hash_database.cpp:4-14]()

## Thread Safety and Persistence

The hash database system implements comprehensive thread safety and persistent storage mechanisms.

### Thread Safety Implementation

The system uses Windows Critical Sections for thread-safe access:

```mermaid
graph TD
    subgraph "Critical Section Management"
        INIT_CS["InitializeCriticalSectionAndSpinCount()"]
        ENTER_CS["EnterCriticalSection()"]
        LEAVE_CS["LeaveCriticalSection()"]
        DELETE_CS["DeleteCriticalSection()"]
    end
    
    subgraph "Protected Operations"
        HASH_ACCESS["Hash Set Access"]
        DATABASE_LOAD["Database Loading"]
        DATABASE_SAVE["Database Saving"]
        HASH_INSERTION["Hash Insertion"]
        HASH_REMOVAL["Hash Removal"]
    end
    
    subgraph "Lifecycle"
        CONSTRUCTOR["Constructor"]
        DESTRUCTOR["Destructor"]
    end
    
    CONSTRUCTOR --> INIT_CS
    DESTRUCTOR --> DELETE_CS
    
    INIT_CS --> ENTER_CS
    ENTER_CS --> HASH_ACCESS
    ENTER_CS --> DATABASE_LOAD
    ENTER_CS --> DATABASE_SAVE
    ENTER_CS --> HASH_INSERTION
    ENTER_CS --> HASH_REMOVAL
    
    HASH_ACCESS --> LEAVE_CS
    DATABASE_LOAD --> LEAVE_CS
    DATABASE_SAVE --> LEAVE_CS
    HASH_INSERTION --> LEAVE_CS
    HASH_REMOVAL --> LEAVE_CS
```

Sources: [pd/pe_hash_database.cpp:18-19](), [pd/pe_hash_database.cpp:130](), [pd/pe_hash_database.cpp:135-139](), [pd/pe_hash_database.cpp:578-580]()

### Persistence Mechanism

The system automatically loads hash databases on initialization and provides manual save functionality:

| Operation | File Format | Thread Safety |
|-----------|-------------|---------------|
| Database Loading | Binary (`uint64` values) | Critical Section Protected |
| Database Saving | Binary (`uint64` values) | Critical Section Protected |
| File Existence Check | `PathFileExistsA()` | Not Required |
| Error Handling | `PrintLastError()` + `exit(-1)` | Process Termination |

Sources: [pd/pe_hash_database.cpp:36-128](), [pd/pe_hash_database.cpp:502-574]()

## Integration with Process Dumping

The hash database system serves as a critical filtering component in the main process dumping workflow, allowing the system to skip known clean files and focus analysis efforts on suspicious binaries.

### Database Initialization Parameters

The system expects three database file paths during initialization:

| Parameter | Description | Typical Filename |
|-----------|-------------|------------------|
| `clean_database_name` | Path to clean hash database | `clean.hashes` |
| `ep_database_name` | Path to entry point hash database | `entrypoint.hashes` |
| `epshort_database_name` | Path to short entry point hash database | `shortentrypoints.hashes` |

### Memory Optimization

The system pre-allocates hash table capacity for optimal performance:
- Initial hash table size: `0x10000` (65,536) buckets
- Hash table implementation: `std::tr1::unordered_set<unsigned __int64>`
- Memory management: Automatic resize on demand

Sources: [pd/pe_hash_database.cpp:31-33](), [pd/pe_hash_database.h:4-5](), [pd/pe_hash_database.h:20-21]()

---

# Page: PE Analysis Engine

# PE Analysis Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pd/pe_header.cpp](pd/pe_header.cpp)

</details>



## Purpose and Scope

The PE Analysis Engine provides comprehensive analysis and reconstruction capabilities for Portable Executable (PE) files, both from disk and from process memory. This engine handles parsing PE headers, extracting imports/exports, generating structural hashes, and reconstructing executable files from memory dumps. It serves as the foundation for malware analysis and process dumping operations.

For information about higher-level process dumping workflows, see [Process Dumping Engine](#4.2). For details about export function management, see [Export Analysis](#5.2). For module discovery capabilities, see [Module Enumeration](#5.3).

## Core PE Header Analysis

The `pe_header` class serves as the central component for all PE file analysis operations. It provides multiple initialization methods to handle different data sources and supports both 32-bit and 64-bit PE formats.

### PE Header Class Structure

```mermaid
classDiagram
    class pe_header {
        -stream_wrapper* _stream
        -IMAGE_DOS_HEADER* _header_dos
        -IMAGE_NT_HEADERS32* _header_pe32
        -IMAGE_NT_HEADERS64* _header_pe64
        -IMAGE_SECTION_HEADER* _header_sections
        -export_list* _export_list
        -unsigned char* _image
        -unsigned char* _disk_image
        +pe_header(filename, options)
        +pe_header(pid, base, modules, options)
        +process_pe_header()
        +process_sections()
        +process_hash()
        +process_hash_ep()
        +process_import_directory()
        +process_export_directory()
        +process_disk_image()
        +build_pe_header()
        +get_hash()
        +get_hash_ep()
        +is_dll()
        +is_exe()
        +is_sys()
    }
    
    class stream_wrapper {
        <<abstract>>
        +read()
        +block_size()
        +get_location()
    }
    
    class file_stream {
        +read()
        +block_size()
    }
    
    class process_stream {
        +read()
        +block_size()
    }
    
    pe_header --> stream_wrapper : uses
    stream_wrapper <|-- file_stream
    stream_wrapper <|-- process_stream
```

**Sources:** [pd/pe_header.cpp:1-180]()

### PE Processing Pipeline

The PE analysis follows a structured pipeline that processes different components of the PE file format in sequence:

```mermaid
flowchart TD
    A["pe_header constructor"] --> B["process_pe_header()"]
    B --> C["process_sections()"]
    C --> D["process_import_directory()"]
    D --> E["process_export_directory()"]
    E --> F["process_hash()"]
    F --> G["process_hash_ep()"]
    G --> H["process_disk_image()"]
    
    B --> I["Parse IMAGE_DOS_HEADER"]
    I --> J["Parse IMAGE_NT_HEADERS32/64"]
    J --> K["Set _parsed_pe_32 or _parsed_pe_64"]
    
    C --> L["Parse IMAGE_SECTION_HEADER array"]
    L --> M["Calculate _image_size"]
    M --> N["Load sections into _image buffer"]
    
    D --> O["Parse IMAGE_IMPORT_DESCRIPTOR array"]
    O --> P["Reconstruct Import Address Table"]
    
    E --> Q["Parse IMAGE_EXPORT_DIRECTORY"]
    Q --> R["Build export_list"]
    
    F --> S["Generate structural hash from IAT"]
    S --> T["Hash section information"]
    
    G --> U["Disassemble entry point code"]
    U --> V["Generate entry point hash"]
    
    H --> W["Reconstruct imports"]
    W --> X["Build disk-aligned PE file"]
```

**Sources:** [pd/pe_header.cpp:884-957](), [pd/pe_header.cpp:959-1309](), [pd/pe_header.cpp:1849-1987](), [pd/pe_header.cpp:1989-2014]()

## Hash Generation System

The PE Analysis Engine implements multiple hashing algorithms to uniquely identify and classify PE files based on their structure and code content.

### Structural Hash Generation

The `process_hash()` method generates a unique hash based on the PE file's Import Address Table (IAT) structure and section layout:

| Hash Component | Description | Method |
|---|---|---|
| **IAT Structure** | Hashes import table organization | Iterates through IAT entries, hashing transitions |
| **Section Names** | Incorporates section names | XOR with section name as 64-bit value |
| **Section Sizes** | Includes section raw data sizes | XOR with `SizeOfRawData` field |
| **Section Characteristics** | Includes section attributes | XOR with `Characteristics` field |

The hashing algorithm uses bit rotation and XOR operations with fixed constants:
- Module transitions: `0x8ADFA91F8ADFA91F` with 19-bit left rotation
- Import entries: `0x18F31A228FA9B17A` with 23-bit left rotation

**Sources:** [pd/pe_header.cpp:262-358]()

### Entry Point Hash Generation

The `process_hash_ep()` method creates hashes of executable code at the entry point for malware family identification:

```mermaid
flowchart TD
    A["process_hash_ep()"] --> B["Extract AddressOfEntryPoint"]
    B --> C["_hash_short_asm(offset)"]
    C --> D["Load 8 bytes at entry point"]
    D --> E["Validate byte diversity"]
    E --> F["_hash_asm(offset)"]
    F --> G["Disassemble instructions"]
    G --> H["Hash opcodes and prefixes"]
    H --> I["Continue until return or max instructions"]
    I --> J["Set _unique_hash_ep"]
    
    G --> K["nmd_x86_decode_buffer()"]
    K --> L["Hash opcode: result XOR 0x8ADFA91F8ADFA91F"]
    L --> M["Hash prefix: result XOR 0x18F31A228FA9B17A"]
    M --> N["Check for NMD_GROUP_RET"]
```

The entry point hashing processes between 30-100 assembly instructions, terminating early on function returns while ensuring minimum instruction coverage.

**Sources:** [pd/pe_header.cpp:485-531](), [pd/pe_header.cpp:386-483](), [pd/pe_header.cpp:360-384]()

## Import Analysis and Reconstruction

The PE Analysis Engine provides sophisticated import analysis capabilities, including statistical analysis and aggressive reconstruction for packed or obfuscated malware.

### Import Information Analysis

The `get_imports_information()` method analyzes import usage patterns throughout the PE image:

```mermaid
flowchart TD
    A["get_imports_information(exports, size_limit)"] --> B["Scan image for 4/8-byte values"]
    B --> C["Check if value matches export address"]
    C --> D["exports->contains(candidate)"]
    D --> E["Add to import_addresses set"]
    E --> F["Hash function name"]
    F --> G["Hash library name"]
    G --> H["Calculate generic and specific hashes"]
    
    F --> I["hash_generic XOR hasher(entry.name)"]
    G --> J["hash_generic XOR hasher(library_name) << 1"]
    H --> K["hash_specific XOR offset"]
    
    H --> L["Return IMPORT_SUMMARY"]
    L --> M["COUNT_UNIQUE_IMPORT_ADDRESSES"]
    L --> N["HASH_GENERIC"]
    L --> O["HASH_SPECIFIC"]
```

**Sources:** [pd/pe_header.cpp:550-674]()

### Import Reconstruction

During disk image processing, the engine can aggressively reconstruct import tables by scanning the entire memory image for references to known export addresses:

| Reconstruction Phase | Description | Implementation |
|---|---|---|
| **Export Scanning** | Find all references to known exports | Scan image in 4-byte increments |
| **Import Grouping** | Group imports by library | `pe_imports` class manages grouping |
| **Table Building** | Create new import section | `build_table()` creates IAT and ILT |
| **Header Updates** | Update PE data directories | Set `IMAGE_DIRECTORY_ENTRY_IMPORT` |

**Sources:** [pd/pe_header.cpp:1364-1434](), [pd/pe_header.cpp:1627-1697]()

## PE File Reconstruction

The PE Analysis Engine can reconstruct valid PE files from memory dumps, handling both 32-bit and 64-bit formats with complete import reconstruction.

### Reconstruction Process Flow

```mermaid
flowchart TD
    A["process_disk_image(exports, hash_database)"] --> B["Entry Point Reconstruction"]
    B --> C["Import Reconstruction"]
    C --> D["Section Alignment"]
    D --> E["Disk Image Creation"]
    
    B --> F["Check if AddressOfEntryPoint is valid"]
    F --> G["Search for entry point candidates"]
    G --> H["hash_database->contains_epshort(candidate)"]
    H --> I["Validate with full hash"]
    I --> J["Update AddressOfEntryPoint"]
    
    C --> K["Create pe_imports object"]
    K --> L["Scan image for export references"]
    L --> M["peimp->add_fixup(library, function, offset)"]
    M --> N["Expand image for new import section"]
    
    D --> O["Adjust FileAlignment to SectionAlignment"]
    O --> P["Update section PointerToRawData values"]
    P --> Q["Calculate required_space"]
    
    E --> R["Allocate _disk_image buffer"]
    R --> S["Copy header with corrections"]
    S --> T["Copy sections to file alignment"]
```

**Sources:** [pd/pe_header.cpp:1311-1847]()

### Header Building for Code Chunks

The `build_pe_header()` method creates valid PE headers for arbitrary code chunks discovered during process analysis:

```mermaid
flowchart TD
    A["build_pe_header(size, amd64, num_sections_limit)"] --> B["Allocate _raw_header buffer"]
    B --> C["Build IMAGE_DOS_HEADER"]
    C --> D["Build IMAGE_NT_HEADERS32/64"]
    D --> E["Configure section table"]
    E --> F["Create sections based on stream estimates"]
    
    C --> G["Set e_magic = 0x5a4d"]
    G --> H["Set e_lfanew = 0x000000e0"]
    
    D --> I["Set Machine = IMAGE_FILE_MACHINE_I386/AMD64"]
    I --> J["Set Characteristics for DLL/EXE"]
    J --> K["Set ImageBase = _original_base"]
    
    F --> L["stream->estimate_section_size(offset)"]
    L --> M["Create pd_rec0, pd_rec1, ... sections"]
    M --> N["Set section characteristics"]
    N --> O["Update NumberOfSections and SizeOfImage"]
```

**Sources:** [pd/pe_header.cpp:698-882]()

## Integration with Analysis Pipeline

The PE Analysis Engine integrates with other system components through well-defined interfaces:

### Stream Abstraction Layer

The engine uses the `stream_wrapper` abstraction to handle different data sources:
- `file_stream`: For analyzing PE files on disk
- `process_stream`: For analyzing PE files in process memory

### Export List Integration

The engine creates and manages `export_list` objects that catalog all exported functions, enabling import reconstruction and cross-referencing during analysis.

### Hash Database Integration

The engine works with `pe_hash_database` objects to:
- Filter known clean files during processing
- Reconstruct entry points using known good signatures
- Classify malware families based on code signatures

**Sources:** [pd/pe_header.cpp:49-56](), [pd/pe_header.cpp:2006-2007](), [pd/pe_header.cpp:1334-1353]()

---

# Page: PE Header Analysis

# PE Header Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pd/pe_header.cpp](pd/pe_header.cpp)
- [pd/pe_header.h](pd/pe_header.h)

</details>



This document details the PE (Portable Executable) header analysis capabilities within Process Dump. The PE header analysis system is responsible for parsing, validating, and reconstructing PE file headers from memory or disk, enabling the extraction and analysis of potentially malicious executables.

For information about export analysis, see [Export Analysis](#5.2). For module enumeration, see [Module Enumeration](#5.3).

## Overview

The PE Header Analysis component provides functionality to parse and manipulate Windows PE file headers for both 32-bit and 64-bit executables. It supports reading PE structures from both disk files and process memory, validating their integrity, and reconstructing damaged headers when necessary.

```mermaid
graph TD
    subgraph "PE Header Analysis System"
        PE_HEADER["pe_header Class"]
        PARSE["PE Header Parsing"]
        VALIDATE["Header Validation"]
        RECONSTRUCT["Header Reconstruction"]
        HASH["PE Hashing"]
        IMPORT_ANALYSIS["Import Analysis"]
        EXPORT_ANALYSIS["Export Analysis"]
    end

    PE_HEADER --> PARSE
    PE_HEADER --> VALIDATE
    PE_HEADER --> RECONSTRUCT
    PE_HEADER --> HASH
    PE_HEADER --> IMPORT_ANALYSIS
    PE_HEADER --> EXPORT_ANALYSIS

    subgraph "Input Sources"
        DISK["Disk Files"]
        MEMORY["Process Memory"]
    end

    DISK --> PE_HEADER
    MEMORY --> PE_HEADER

    subgraph "Output Products"
        DUMPED_PE["Dumped PE Files"]
        HASH_SIGNATURES["Hash Signatures"]
        IMPORT_INFO["Import Information"]
    end

    PE_HEADER --> DUMPED_PE
    HASH --> HASH_SIGNATURES
    IMPORT_ANALYSIS --> IMPORT_INFO
```

Sources: [pd/pe_header.h:49-158](), [pd/pe_header.cpp:4-158]()

## Core Components

The PE Header Analysis system is primarily implemented in the `pe_header` class, which provides methods for parsing, validating, and manipulating PE file headers.

### Key Capabilities

1. **PE Header Parsing**: Parse DOS, PE32, and PE64 headers from memory or disk
2. **Section Analysis**: Analyze and validate section headers and contents
3. **Import/Export Directory Processing**: Parse and reconstruct import and export tables
4. **Header Reconstruction**: Rebuild damaged PE headers for malware analysis
5. **PE Hashing**: Generate unique hashes for PE files and entry points
6. **Import Analysis**: Analyze and reconstruct import tables

Sources: [pd/pe_header.h:49-158](), [pd/pe_header.cpp:4-158]()

## PE Header Structure

The PE header analysis system handles the complex structure of Windows PE files, including:

```mermaid
graph TD
    subgraph "PE File Structure"
        DOS_HEADER["DOS Header"]
        PE_HEADER["PE Header"]
        OPTIONAL_HEADER["Optional Header"]
        SECTION_TABLE["Section Table"]
        SECTIONS["Sections"]
        DATA_DIRECTORIES["Data Directories"]
    end

    DOS_HEADER --> PE_HEADER
    PE_HEADER --> OPTIONAL_HEADER
    OPTIONAL_HEADER --> DATA_DIRECTORIES
    PE_HEADER --> SECTION_TABLE
    SECTION_TABLE --> SECTIONS

    subgraph "Data Directories"
        EXPORT_DIR["Export Directory"]
        IMPORT_DIR["Import Directory"]
        RESOURCE_DIR["Resource Directory"]
        RELOCATION_DIR["Relocation Directory"]
        DEBUG_DIR["Debug Directory"]
    end

    DATA_DIRECTORIES --> EXPORT_DIR
    DATA_DIRECTORIES --> IMPORT_DIR
    DATA_DIRECTORIES --> RESOURCE_DIR
    DATA_DIRECTORIES --> RELOCATION_DIR
    DATA_DIRECTORIES --> DEBUG_DIR
```

Sources: [pd/pe_header.cpp:884-957](), [pd/pe_header.cpp:958-1309]()

## Initialization and Construction

The `pe_header` class provides multiple constructors to handle different input sources:

1. **File-based initialization**: Load PE header from a disk file
2. **Process-based initialization**: Load PE header from a process memory with specified base address
3. **Process-based initialization (auto-detect)**: Load PE header from a process memory with auto-detected base address
4. **Process handle-based initialization**: Load PE header from a process handle with specified base address

```mermaid
flowchart TD
    subgraph "pe_header Initialization"
        INIT["Initialize pe_header"]
        INIT_VARS["Initialize Variables"]
        STREAM_CREATE["Create Stream Wrapper"]
    end

    subgraph "Stream Types"
        FILE_STREAM["file_stream\nDisk File Access"]
        PROCESS_STREAM["process_stream\nProcess Memory Access"]
    end

    INIT --> INIT_VARS
    INIT_VARS --> STREAM_CREATE
    STREAM_CREATE --> FILE_STREAM
    STREAM_CREATE --> PROCESS_STREAM

    subgraph "Initialization Sources"
        DISK_FILE["Disk File Path"]
        PROCESS_PID["Process ID + Base"]
        PROCESS_HANDLE["Process Handle + Base"]
    end

    DISK_FILE --> FILE_STREAM
    PROCESS_PID --> PROCESS_STREAM
    PROCESS_HANDLE --> PROCESS_STREAM
```

Sources: [pd/pe_header.cpp:4-180]()

## PE Header Parsing

The PE header parsing process involves several steps to validate and extract information from the PE file structure:

1. **DOS Header Parsing**: Validate the DOS header signature (MZ)
2. **PE Header Parsing**: Validate the PE signature and determine if it's a 32-bit or 64-bit PE file
3. **Section Parsing**: Parse the section headers and validate their integrity
4. **Data Directory Parsing**: Parse import, export, and other data directories

```mermaid
flowchart TD
    START["process_pe_header()"] --> READ_HEADER["Read Raw Header"]
    READ_HEADER --> CHECK_DOS["Check DOS Header\nMZ Signature"]
    CHECK_DOS --> |"Valid"| READ_PE["Read PE Header"]
    READ_PE --> CHECK_PE["Check PE Signature"]
    CHECK_PE --> |"Valid"| CHECK_ARCH["Check Architecture\n(32-bit or 64-bit)"]
    CHECK_ARCH --> |"32-bit"| PARSE_32["Parse as PE32"]
    CHECK_ARCH --> |"64-bit"| PARSE_64["Parse as PE64"]
    PARSE_32 --> RETURN["Return Success/Failure"]
    PARSE_64 --> RETURN
```

Sources: [pd/pe_header.cpp:884-957]()

## Section Parsing

The section parsing process extracts information about the PE file's sections, including their virtual addresses, sizes, and characteristics:

```mermaid
flowchart TD
    START["process_sections()"] --> CHECK_PE["Check PE Header Type"]
    CHECK_PE --> |"PE32"| PARSE_32["Parse PE32 Sections"]
    CHECK_PE --> |"PE64"| PARSE_64["Parse PE64 Sections"]
    
    subgraph "Section Parsing Process"
        PARSE_SECTIONS["Parse Section Headers"]
        VALIDATE_COUNT["Validate Section Count"]
        CALC_IMAGE_SIZE["Calculate Image Size"]
        ALLOC_IMAGE["Allocate Image Memory"]
        READ_SECTIONS["Read Section Contents"]
    end
    
    PARSE_32 --> PARSE_SECTIONS
    PARSE_64 --> PARSE_SECTIONS
    PARSE_SECTIONS --> VALIDATE_COUNT
    VALIDATE_COUNT --> CALC_IMAGE_SIZE
    CALC_IMAGE_SIZE --> ALLOC_IMAGE
    ALLOC_IMAGE --> READ_SECTIONS
    READ_SECTIONS --> RETURN["Return Success/Failure"]
```

Sources: [pd/pe_header.cpp:958-1309]()

## PE Hashing

The PE hashing functionality generates unique hashes for PE files and their entry points, which can be used for identification and classification:

1. **PE Structure Hash**: Hash based on the PE structure, including import table structure and section information
2. **Entry Point Hash**: Hash based on the code at the entry point
3. **Short Entry Point Hash**: Compact hash of the first few bytes at the entry point

```mermaid
flowchart TD
    subgraph "PE Hashing System"
        HASH_PE["process_hash()"]
        HASH_EP["process_hash_ep()"]
        HASH_ASM["_hash_asm()"]
        HASH_SHORT["_hash_short_asm()"]
    end
    
    HASH_PE --> |"Hash PE Structure"| STRUCTURE_HASH["Generate Structure Hash"]
    HASH_EP --> |"Hash Entry Point"| EP_OFFSET["Get Entry Point Offset"]
    EP_OFFSET --> HASH_SHORT
    EP_OFFSET --> HASH_ASM
    
    HASH_SHORT --> |"Generate Short Hash"| SHORT_HASH["8-byte Hash"]
    HASH_ASM --> |"Generate Full Hash"| FULL_HASH["Disassembly-based Hash"]
    
    SHORT_HASH --> RESULT["Return Hash Values"]
    FULL_HASH --> RESULT
    STRUCTURE_HASH --> RESULT
```

Sources: [pd/pe_header.cpp:262-358](), [pd/pe_header.cpp:360-482](), [pd/pe_header.cpp:484-531]()

## Import and Export Directory Processing

The system can parse and process import and export directories from PE files:

### Import Directory Processing

```mermaid
flowchart TD
    START["process_import_directory()"] --> CHECK_PE["Check PE Header Type"]
    CHECK_PE --> |"PE32"| PROCESS_32["Process PE32 Imports"]
    CHECK_PE --> |"PE64"| PROCESS_64["Process PE64 Imports"]
    
    subgraph "Import Processing"
        CHECK_DIR["Check Import Directory"]
        COUNT_DESC["Count Import Descriptors"]
        PROCESS_DESC["Process Each Descriptor"]
        PROCESS_THUNKS["Process Thunk Data"]
    end
    
    PROCESS_32 --> CHECK_DIR
    PROCESS_64 --> CHECK_DIR
    CHECK_DIR --> |"Valid"| COUNT_DESC
    COUNT_DESC --> PROCESS_DESC
    PROCESS_DESC --> PROCESS_THUNKS
    PROCESS_THUNKS --> RETURN["Return Success/Failure"]
```

Sources: [pd/pe_header.cpp:1849-1987]()

### Export Directory Processing

```mermaid
flowchart TD
    START["process_export_directory()"] --> CHECK_PE["Check PE Header Type"]
    CHECK_PE --> |"Valid"| GET_DIR["Get Export Directory"]
    GET_DIR --> CHECK_DIR["Check Directory Validity"]
    CHECK_DIR --> |"Valid"| CREATE_LIST["Create Export List"]
    CREATE_LIST --> ADD_EXPORTS["Add Exports to List"]
    ADD_EXPORTS --> RETURN["Return Success/Failure"]
```

Sources: [pd/pe_header.cpp:1989-2014]()

## Header Reconstruction

One of the most powerful features is the ability to reconstruct damaged PE headers, which is particularly useful for malware analysis:

```mermaid
flowchart TD
    START["build_pe_header()"] --> CREATE_HEADER["Create New Header"]
    CREATE_HEADER --> BUILD_DOS["Build DOS Header"]
    
    BUILD_DOS --> CHECK_ARCH["Check Architecture"]
    CHECK_ARCH --> |"32-bit"| BUILD_PE32["Build PE32 Header"]
    CHECK_ARCH --> |"64-bit"| BUILD_PE64["Build PE64 Header"]
    
    BUILD_PE32 --> CREATE_SECTIONS["Create Section Headers"]
    BUILD_PE64 --> CREATE_SECTIONS
    
    CREATE_SECTIONS --> ESTIMATE_SIZES["Estimate Section Sizes"]
    ESTIMATE_SIZES --> UPDATE_COUNTS["Update Section Count"]
    UPDATE_COUNTS --> RETURN["Return Success/Failure"]
```

Sources: [pd/pe_header.cpp:698-882]()

## Disk Image Processing

The system can process and reconstruct a complete PE file from memory, including rebuilding the entry point and import tables:

```mermaid
flowchart TD
    START["process_disk_image()"] --> CHECK_SECTIONS["Check Sections"]
    CHECK_SECTIONS --> |"Valid"| CHECK_PE["Check PE Type"]
    
    CHECK_PE --> |"PE32"| PROCESS_32["Process PE32"]
    CHECK_PE --> |"PE64"| PROCESS_64["Process PE64"]
    
    subgraph "Processing Steps"
        CHECK_EP["Check/Rebuild Entry Point"]
        RECONSTRUCT_IMPORTS["Reconstruct Imports"]
        ADJUST_BASE["Adjust Image Base"]
        ADJUST_ALIGNMENT["Adjust Alignment"]
        PACK_IMAGE["Pack Memory Image to File"]
    end
    
    PROCESS_32 --> CHECK_EP
    PROCESS_64 --> CHECK_EP
    
    CHECK_EP --> RECONSTRUCT_IMPORTS
    RECONSTRUCT_IMPORTS --> ADJUST_BASE
    ADJUST_BASE --> ADJUST_ALIGNMENT
    ADJUST_ALIGNMENT --> PACK_IMAGE
    
    PACK_IMAGE --> RETURN["Return Success/Failure"]
```

Sources: [pd/pe_header.cpp:1311-1847]()

## Import Analysis and Reconstruction

The system can analyze imports and reconstruct import tables for PE files:

```mermaid
flowchart TD
    START["get_imports_information()"] --> INIT["Initialize Import Summary"]
    INIT --> CHECK_SECTIONS["Check Sections"]
    
    CHECK_SECTIONS --> |"Valid"| SCAN_MEMORY["Scan Memory for Export References"]
    SCAN_MEMORY --> |"For each reference"| CHECK_EXPORT["Check if Address is in Export List"]
    
    CHECK_EXPORT --> |"Valid Export"| CHECK_UNIQUE["Check if Already Processed"]
    CHECK_UNIQUE --> |"New Import"| ADD_IMPORT["Add to Import List"]
    ADD_IMPORT --> UPDATE_HASH["Update Import Hashes"]
    
    UPDATE_HASH --> CONTINUE["Continue Scanning"]
    CONTINUE --> |"Complete"| RETURN["Return Import Summary"]
```

Sources: [pd/pe_header.cpp:550-674]()

## Entry Point Reconstruction

The system can attempt to reconstruct the original entry point of a PE file by comparing code patterns with known entry points:

```mermaid
flowchart TD
    START["Rebuild Entry Point"] --> CHECK_EP["Check Current Entry Point"]
    CHECK_EP --> |"Invalid/Forced"| SEARCH["Search for Candidate Entry Points"]
    
    SEARCH --> |"For each offset"| EXTRACT_BYTES["Extract Bytes at Offset"]
    EXTRACT_BYTES --> CHECK_HASH["Check Short Hash in Database"]
    
    CHECK_HASH --> |"Match Found"| MARK_CANDIDATE["Mark as Candidate"]
    MARK_CANDIDATE --> FULL_HASH["Generate Full Hash"]
    FULL_HASH --> CHECK_FULL["Check Full Hash in Database"]
    
    CHECK_FULL --> |"Match Found"| UPDATE_EP["Update Entry Point"]
    UPDATE_EP --> RETURN["Return"]
```

Sources: [pd/pe_header.cpp:1317-1362](), [pd/pe_header.cpp:1580-1625]()

## Key Data Structures

The `pe_header` class maintains several important data structures:

| Data Structure | Description |
|----------------|-------------|
| `_raw_header` | Raw PE header data read from file or memory |
| `_image` | Complete memory image of the PE file |
| `_disk_image` | Reconstructed disk image of the PE file |
| `_header_dos` | Parsed DOS header |
| `_header_pe32` | Parsed PE32 header (32-bit) |
| `_header_pe64` | Parsed PE64 header (64-bit) |
| `_header_sections` | Array of section headers |
| `_header_import_descriptors` | Array of import descriptors |
| `_header_export_directory` | Export directory |
| `_export_list` | List of exported functions |

Sources: [pd/pe_header.h:51-102]()

## PE Header Analysis Workflow

The typical workflow for PE header analysis involves:

```mermaid
flowchart TD
    INIT["Initialize pe_header"] --> PARSE_HEADER["process_pe_header()"]
    PARSE_HEADER --> PARSE_SECTIONS["process_sections()"]
    PARSE_SECTIONS --> PROCESS_IMPORT["process_import_directory()"]
    PROCESS_IMPORT --> PROCESS_EXPORT["process_export_directory()"]
    PROCESS_EXPORT --> PROCESS_HASH["process_hash()"]
    PROCESS_HASH --> PROCESS_HASH_EP["process_hash_ep()"]
    PROCESS_HASH_EP --> PROCESS_DISK["process_disk_image()"]
    PROCESS_DISK --> WRITE_IMAGE["write_image()"]
```

Sources: [pd/pe_header.h:115-141]()

## Integration with Other Components

The PE Header Analysis system integrates with other components of Process Dump:

1. **Stream Wrapper**: Provides abstraction for reading from files or process memory
2. **Module List**: Provides information about loaded modules in a process
3. **Export List**: Manages exported functions for import reconstruction
4. **PE Hash Database**: Stores and retrieves hashes for known PE files and entry points

Sources: [pd/pe_header.h:3-16](), [pd/pe_header.cpp:90-104]()

## Conclusion

The PE Header Analysis system is a core component of Process Dump, providing robust capabilities for parsing, validating, and reconstructing PE files from both disk and memory. Its ability to handle damaged or malformed PE headers makes it particularly valuable for malware analysis and forensic investigations.

---

# Page: Export Analysis

# Export Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pd/export_list.cpp](pd/export_list.cpp)
- [pd/export_list.h](pd/export_list.h)
- [pd/module_list.h](pd/module_list.h)
- [pd/pd.vcproj](pd/pd.vcproj)

</details>



This document details the Export Analysis system in Process Dump, which is responsible for enumerating, managing, and utilizing exported functions from modules in Windows processes. The export analysis functionality is critical for import reconstruction when dumping and analyzing potentially malicious executables.

For information about PE Header Analysis, see [PE Header Analysis](#5.1). For information about Module Enumeration, see [Module Enumeration](#5.3).

## Purpose and Scope

The Export Analysis system serves several key purposes:

1. Collecting exported function information from modules in a process
2. Providing efficient lookup mechanisms for exported functions by address
3. Supporting import table reconstruction for dumped executables
4. Handling both 32-bit and 64-bit modules

Sources: [pd/export_list.h:1-67](), [pd/export_list.cpp:1-268]()

## Core Components

The Export Analysis system consists of two primary classes:

1. `export_entry`: Represents a single exported function
2. `export_list`: Manages collections of exported functions with efficient lookup capabilities

### Export Entry Structure

```mermaid
classDiagram
    class "export_entry" {
        +char* library_name
        +char* name
        +WORD ord
        +bool is64
        +unsigned __int64 rva
        +unsigned __int64 address
        +export_entry(char* library_name, char* name, WORD ord, unsigned __int64 rva, unsigned __int64 address, bool is64)
        +export_entry(export_entry* other)
        +~export_entry()
    }
```

Sources: [pd/export_list.h:16-29]()

Each `export_entry` instance contains:

- `library_name`: The name of the DLL/module containing the export
- `name`: The exported function name (can be NULL for ordinal-only exports)
- `ord`: The ordinal value of the export
- `is64`: Flag indicating whether this is a 64-bit export
- `rva`: Relative Virtual Address of the export within its module
- `address`: Absolute memory address of the export in the process

Sources: [pd/export_list.h:16-29](), [pd/export_list.cpp:5-69]()

### Export List Structure

```mermaid
classDiagram
    class "export_list" {
        -unsigned __int64 _min64
        -unsigned __int64 _max64
        -unsigned __int32 _min32
        -unsigned __int32 _max32
        -unsigned __int32 _bits32
        -unsigned __int64 _bits64
        -unordered_map<unsigned __int64, export_entry*> _address_to_exports
        -unordered_set<unsigned __int64> _addresses
        +export_list()
        +bool add_exports(unsigned char* image, SIZE_T image_size, unsigned __int64 image_base, IMAGE_EXPORT_DIRECTORY* header_export_directory, bool is64)
        +bool add_exports(export_list* other)
        +void add_export(unsigned __int64 address, export_entry* entry)
        +unsigned __int64 find_export(char* library, char* name, bool is64)
        +bool contains(unsigned __int64 address)
        +bool contains(unsigned __int32 address)
        +export_entry find(unsigned __int64 address)
        +~export_list()
    }
```

Sources: [pd/export_list.h:32-67]()

The `export_list` class maintains:

- Hash maps and sets for efficient export lookup
- Optimization fields for quick filtering (`_min64`, `_max64`, etc.)
- Methods for adding, finding, and checking exports

Sources: [pd/export_list.h:32-67](), [pd/export_list.cpp:71-268]()

## Export Analysis Workflow

The following diagram illustrates how the Export Analysis system processes module exports:

```mermaid
flowchart TD
    subgraph "Module Analysis"
        A["PE Module in Memory"]
        B["IMAGE_EXPORT_DIRECTORY"]
        C["Export Address Table"]
        D["Export Name Table"]
        E["Export Ordinal Table"]
    end

    subgraph "export_list Processing"
        F["add_exports()"]
        G["Parse Library Name"]
        H["Iterate Through Exports"]
        I["Create export_entry Objects"]
        J["Add to _address_to_exports Map"]
        K["Update Quick Filter Values"]
    end

    subgraph "Lookup Optimization"
        L["_min64/_max64/_min32/_max32"]
        M["_bits32/_bits64 Bitmasks"]
        N["Quick Filtering"]
        O["Hash-based Lookup"]
    end

    A --> B
    B --> C
    B --> D
    B --> E
    
    B --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    
    K --> L
    K --> M
    L --> N
    M --> N
    N --> O
```

Sources: [pd/export_list.cpp:195-257](), [pd/export_list.cpp:81-118]()

## Export Parsing Process

The `add_exports` method is the core function that extracts exports from a module's export directory:

1. Validates the library name from the export directory
2. Iterates through the export name table
3. Retrieves ordinals, names, and RVAs for each export
4. Creates `export_entry` objects for each valid export
5. Adds entries to the internal hash maps and updates optimization fields

Sources: [pd/export_list.cpp:195-257]()

### Export Filtering

The system implements a filtering mechanism to avoid adding exports with RVAs that are multiples of 0x1000, as shown in this code:

```
if( rva % 0x1000 != 0 )
{
    __int64 address = image_base + rva;
    
    // Add this export
    export_entry* new_entry = new export_entry( library_name, name, ordinal, rva, address, is64);
    add_export(address, new_entry);
    delete new_entry;
}
```

This prevents potential mistakes in dump repairs by excluding page-aligned addresses that might not be actual function entry points.

Sources: [pd/export_list.cpp:240-248]()

## Lookup Optimization

The `export_list` class implements several optimization techniques for efficient export lookups:

```mermaid
flowchart TD
    A["Address Lookup Request"] --> B{"32-bit or 64-bit?"}
    B -->|"32-bit"| C["Check _min32/_max32"]
    B -->|"64-bit"| D["Check _min64/_max64"]
    
    C --> E{"address > _max32 or\naddress < _min32?"}
    D --> F{"address > _max64 or\naddress < _min64?"}
    
    E -->|"Yes"| G["Return False\n(No Match)"]
    F -->|"Yes"| G
    
    E -->|"No"| H{"(address & ~_bits32) > 0?"}
    F -->|"No"| I{"(address & ~_bits64) > 0?"}
    
    H -->|"Yes"| G
    I -->|"Yes"| G
    
    H -->|"No"| J["Hash Table Lookup"]
    I -->|"No"| J
    
    J --> K{"Found in _addresses?"}
    
    K -->|"Yes"| L["Return True\n(Match Found)"]
    K -->|"No"| G
```

Sources: [pd/export_list.cpp:81-118]()

The optimization works by:

1. Tracking minimum and maximum addresses for both 32-bit and 64-bit exports
2. Using bitmasks (`_bits32` and `_bits64`) to quickly filter out impossible matches
3. Only performing the more expensive hash table lookup when an address passes the quick filters

This approach significantly improves performance when scanning large memory regions for potential exports.

Sources: [pd/export_list.cpp:81-118](), [pd/export_list.cpp:149-180]()

## Export Merging

The system supports merging exports from multiple modules through the `add_exports(export_list* other)` method:

```mermaid
flowchart LR
    A["Module 1\nexport_list"] --> C["Combined\nexport_list"]
    B["Module 2\nexport_list"] --> C
    D["Module N\nexport_list"] --> C
```

Sources: [pd/export_list.cpp:183-192]()

This functionality is essential for building a comprehensive export database from all modules in a process, which is then used for import reconstruction.

## Export Lookup for Import Reconstruction

The `find_export` method enables looking up exports by name and library, which is crucial for import table reconstruction:

```
unsigned __int64 export_list::find_export(char* library, char* name, bool is64)
{
    // Find the specified procedure in the corresponding library
    for (unordered_map<unsigned __int64, export_entry*>::iterator it = _address_to_exports.begin(); 
         it != _address_to_exports.end(); ++it)
    {
        if (it->second->is64 == is64 && 
            (library == NULL || strcmpi(library, it->second->library_name) == 0) && 
            strcmpi(name, it->second->name) == 0)
        {
            // Found a match
            return it->second->address;
        }
    }

    // No match
    return NULL;
}
```

Sources: [pd/export_list.cpp:120-136]()

This method:
1. Iterates through all exports in the list
2. Matches based on architecture (32-bit/64-bit), library name, and function name
3. Returns the absolute address of the export if found

## Integration with PE Analysis

The Export Analysis system integrates with the broader PE Analysis Engine as shown below:

```mermaid
flowchart TD
    subgraph "PE Analysis Engine"
        A["pe_header\nPE File Analysis"]
        B["export_list\nExport Analysis"]
        C["module_list\nModule Enumeration"]
        D["pe_imports\nImport Reconstruction"]
    end
    
    subgraph "Process Memory"
        E["Loaded Modules"]
        F["Export Directories"]
        G["Import Tables"]
    end
    
    E --> C
    C --> A
    A --> F
    F --> B
    B --> D
    G --> D
```

Sources: [pd/export_list.h:1-67](), [pd/module_list.h:1-68]()

The Export Analysis system works in conjunction with:
- Module Enumeration to identify loaded modules
- PE Header Analysis to locate export directories
- Import Reconstruction to rebuild import tables in dumped executables

## Performance Considerations

The Export Analysis system employs several techniques to maintain performance when dealing with large numbers of exports:

| Technique | Implementation | Benefit |
|-----------|---------------|---------|
| Quick filtering | Min/max range checks and bitmasks | Avoids expensive hash lookups for obvious non-matches |
| Hash-based storage | `unordered_map` and `unordered_set` | O(1) average lookup time for exports |
| Separate 32/64-bit tracking | Separate tracking variables | Optimizes for the common case of architecture-specific lookups |
| Copy-on-add | Deep copying of export entries | Ensures memory safety when source modules are unloaded |

Sources: [pd/export_list.cpp:81-118](), [pd/export_list.cpp:149-180]()

## Summary

The Export Analysis system in Process Dump provides efficient mechanisms for:

1. Extracting exported function information from module export directories
2. Storing and indexing exports for fast lookup by address or name
3. Supporting import table reconstruction for dumped executables
4. Handling both 32-bit and 64-bit modules with architecture-specific optimizations

This functionality is essential for accurately reconstructing import tables when dumping potentially malicious executables, allowing for proper analysis of the dumped files.

---

# Page: Module Enumeration

# Module Enumeration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pd/export_list.h](pd/export_list.h)
- [pd/module_list.cpp](pd/module_list.cpp)
- [pd/module_list.h](pd/module_list.h)
- [pd/pd.vcproj](pd/pd.vcproj)

</details>



The Module Enumeration system provides comprehensive discovery and cataloging of loaded modules (executables and DLLs) within target processes. This component forms a critical foundation for PE analysis by identifying all code modules present in process memory, enabling subsequent analysis of their headers, exports, and imports.

For information about analyzing the structure and headers of discovered modules, see [PE Header Analysis](#5.1). For details about processing exported functions from enumerated modules, see [Export Analysis](#5.2).

## Architecture Overview

The module enumeration system is implemented through the `module_list` class, which provides platform-specific discovery mechanisms and maintains a catalog of discovered modules indexed by their base addresses.

```mermaid
graph TB
    TARGET["Target Process"] --> ENUM_ENGINE["module_list"]
    ENUM_ENGINE --> PLATFORM_CHECK{"Platform Detection"}
    
    PLATFORM_CHECK -->|"_WIN64"| API64["64-bit APIs"]
    PLATFORM_CHECK -->|"_WIN32"| API32["32-bit APIs"]
    
    API64 --> ENUM_MODULES["EnumProcessModulesEx"]
    API64 --> GET_INFO["GetModuleInformation"]
    API64 --> GET_NAMES["GetModuleFileNameExA<br/>GetModuleBaseNameA"]
    
    API32 --> SNAPSHOT["CreateToolhelp32Snapshot"]
    API32 --> MODULE_WALK["Module32First<br/>Module32Next"]
    
    ENUM_MODULES --> MODULE_MAP["_modules<br/>unordered_map"]
    GET_INFO --> MODULE_MAP
    GET_NAMES --> MODULE_MAP
    
    SNAPSHOT --> MODULE_MAP
    MODULE_WALK --> MODULE_MAP
    
    MODULE_MAP --> OUTPUT["module objects<br/>start, size, names"]
```

Sources: [pd/module_list.cpp:10-96](), [pd/module_list.h:57-67]()

## Platform-Specific Implementation

The system implements different enumeration strategies based on the target architecture, optimizing for the capabilities and limitations of each platform.

### 64-bit Implementation

For 64-bit processes on Windows Vista and later systems, the implementation uses the Process Status API (PSAPI) functions:

```mermaid
graph LR
    OPEN_PROCESS["OpenProcess<br/>PROCESS_QUERY_INFORMATION<br/>PROCESS_VM_READ"] --> ENUM_MODULES["EnumProcessModulesEx<br/>LIST_MODULES_ALL"]
    
    ENUM_MODULES --> MODULE_ARRAY["HMODULE hMods[2048]"]
    MODULE_ARRAY --> MODULE_INFO["GetModuleInformation<br/>MODULEINFO"]
    MODULE_INFO --> MODULE_NAMES["GetModuleFileNameExA<br/>GetModuleBaseNameA"]
    
    MODULE_NAMES --> DEDUP_CHECK{"Base Address<br/>Already Exists?"}
    DEDUP_CHECK -->|No| CREATE_MODULE["new module()"]
    DEDUP_CHECK -->|Yes| SKIP["Skip Duplicate"]
    
    CREATE_MODULE --> STORE["_modules[base_address]"]
```

The 64-bit implementation handles architecture mismatch detection, providing clear error messages when a 32-bit tool attempts to analyze a 64-bit process.

Sources: [pd/module_list.cpp:12-53]()

### 32-bit Implementation

For 32-bit processes, the system uses the ToolHelp32 API which provides comprehensive snapshot capabilities:

```mermaid
graph LR
    SNAPSHOT["CreateToolhelp32Snapshot<br/>TH32CS_SNAPMODULE"] --> FIRST_MODULE["Module32First"]
    
    FIRST_MODULE --> PROCESS_MODULE["Process MODULEENTRY32"]
    PROCESS_MODULE --> NEXT_MODULE["Module32Next"]
    NEXT_MODULE -->|More modules| PROCESS_MODULE
    NEXT_MODULE -->|No more| COMPLETE["Complete"]
    
    PROCESS_MODULE --> DEDUP_CHECK{"Base Address<br/>Already Exists?"}
    DEDUP_CHECK -->|No| CREATE_MODULE["new module()"]
    DEDUP_CHECK -->|Yes| CONTINUE["Continue Loop"]
    
    CREATE_MODULE --> STORE["_modules[base_address]"]
```

Sources: [pd/module_list.cpp:56-95]()

## Module Data Structure

Each discovered module is represented by a `module` object that encapsulates essential metadata about the loaded code:

| Property | Type | Description |
|----------|------|-------------|
| `start` | `unsigned __int64` | Base address where module is loaded |
| `size` | `unsigned __int64` | Size of the module in memory |
| `full_name` | `char*` | Complete file path to the module |
| `short_name` | `char*` | Module filename only |

```mermaid
graph TB
    MODULE_ENTRY32["MODULEENTRY32<br/>(32-bit source)"] --> MODULE_CONSTRUCTOR["module constructor"]
    MODULEINFO["MODULEINFO<br/>(64-bit source)"] --> MODULE_CONSTRUCTOR
    
    MODULE_CONSTRUCTOR --> EXTRACT_BASE["start = lpBaseOfDll<br/>modBaseAddr"]
    MODULE_CONSTRUCTOR --> EXTRACT_SIZE["size = SizeOfImage<br/>modBaseSize"]
    MODULE_CONSTRUCTOR --> EXTRACT_PATHS["full_name, short_name<br/>from system APIs"]
    
    EXTRACT_BASE --> MODULE_OBJECT["module instance"]
    EXTRACT_SIZE --> MODULE_OBJECT
    EXTRACT_PATHS --> MODULE_OBJECT
    
    MODULE_OBJECT --> MAP_STORAGE["_modules[base_address]<br/>unordered_map storage"]
```

The `module` class provides dual constructors to handle both 32-bit (`MODULEENTRY32`) and 64-bit (`MODULEINFO`) source data, ensuring consistent representation regardless of the enumeration method used.

Sources: [pd/module_list.h:15-55]()

## Storage and Access Pattern

The enumerated modules are stored in an `unordered_map` container that provides efficient O(1) lookup by base address:

```mermaid
graph LR
    ENUMERATION["Module Enumeration"] --> MAP_INSERT["_modules[base_address] = module*"]
    MAP_INSERT --> HASH_MAP["unordered_map<br/>unsigned __int64, module*>"]
    
    HASH_MAP --> LOOKUP_BY_ADDRESS["Direct address lookup"]
    HASH_MAP --> ITERATION["Range-based iteration"]
    HASH_MAP --> CLEANUP["Destructor cleanup"]
    
    CLEANUP --> DELETE_MODULES["delete module objects"]
```

This storage pattern enables efficient module lookup during PE analysis and export resolution, where components need to quickly determine which module contains a specific memory address.

Sources: [pd/module_list.h:63](), [pd/module_list.cpp:98-103]()

## Integration with PE Analysis

The module enumeration system serves as the foundation for higher-level PE analysis components:

```mermaid
graph TB
    MODULE_LIST["module_list"] --> PE_ANALYSIS["PE Header Analysis"]
    MODULE_LIST --> EXPORT_ANALYSIS["export_list"]
    MODULE_LIST --> DUMP_PROCESS["dump_process"]
    
    PE_ANALYSIS --> HEADER_RECONSTRUCTION["Header Reconstruction"]
    EXPORT_ANALYSIS --> IMPORT_RECONSTRUCTION["Import Reconstruction"]
    DUMP_PROCESS --> MEMORY_EXTRACTION["Memory Extraction"]
    
    subgraph "Module Discovery Flow"
        DISCOVER["Discover Modules"] --> CATALOG["Catalog Metadata"]
        CATALOG --> PROVIDE["Provide to Analysis"]
    end
    
    MODULE_LIST -.-> DISCOVER
```

The enumerated module list provides the foundation data that enables the PE analysis engine to locate, analyze, and reconstruct executable code from process memory.

Sources: [pd/module_list.h:1-68](), [pd/export_list.h:32-67]()

---

# Page: Advanced Process Monitoring

# Advanced Process Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pd/close_watcher.cpp](pd/close_watcher.cpp)
- [pd/pd.vcxproj.filters](pd/pd.vcxproj.filters)

</details>



## Purpose and Scope

The Advanced Process Monitoring system provides sophisticated real-time monitoring and interception of Windows processes, specifically focusing on detecting and handling process termination events. This system enables automatic dumping of process memory just before processes terminate, making it invaluable for malware analysis scenarios where malicious processes attempt to exit before analysis can be completed.

This document covers the high-level architecture and coordination mechanisms of the monitoring system. For detailed information about the core monitoring engine, see [Close Watcher System](#6.1). For low-level process interception mechanisms, see [Termination Hook Engine](#6.2). For process dumping capabilities, see [Process Dumping Engine](#4.2).

## System Overview

The Advanced Process Monitoring system operates as a continuous background service that tracks all running processes on the system and establishes termination monitoring hooks. When a monitored process attempts to terminate, the system intercepts the termination request, performs a complete memory dump of the process, and then allows the termination to proceed.

### Key Capabilities

- **System-wide Process Monitoring**: Continuously tracks all processes using Windows Toolhelp32 APIs
- **Termination Interception**: Hooks `NtTerminateProcess` calls to detect termination attempts
- **Multi-threaded Processing**: Parallel dumping of multiple processes using configurable thread pools
- **Selective Monitoring**: Filters processes based on configurable criteria and exclusion lists
- **Clean Hash Integration**: Leverages the hash database system to skip dumping known clean processes

## Architecture Overview

The monitoring system is built around a multi-layered architecture that separates process discovery, hook management, and dump processing into distinct components.

```mermaid
graph TB
    subgraph "Monitoring Coordination Layer"
        CW["close_watcher"]
        MT["_monitoring_thread"]
        WQ["_work_queue"]
    end
    
    subgraph "Process Discovery"
        PE["Process Enumeration"]
        CTS["CreateToolhelp32Snapshot"]
        P32F["Process32First/Next"]
    end
    
    subgraph "Hook Management"
        HP["hooked_pids (unordered_set)"]
        HPR["hooked_processes (unordered_map)"]
        DP["dump_process instances"]
    end
    
    subgraph "Processing Workers"
        WT1["Worker Thread 1"]
        WT2["Worker Thread 2"]
        WTN["Worker Thread N"]
        DPW["_dump_process_worker_and_close"]
    end
    
    subgraph "Low-Level Interception"
        TMH["terminate_monitor_hook"]
        NTP["NtTerminateProcess Hook"]
        MI["Memory Injection"]
    end
    
    CW --> MT
    MT --> PE
    PE --> CTS
    CTS --> P32F
    
    MT --> HP
    MT --> HPR
    HPR --> DP
    
    DP --> TMH
    TMH --> NTP
    TMH --> MI
    
    MT --> WQ
    WQ --> WT1
    WQ --> WT2
    WQ --> WTN
    WT1 --> DPW
    WT2 --> DPW
    WTN --> DPW
```

Sources: [pd/close_watcher.cpp:1-175]()

## Process Monitoring Workflow

The monitoring system follows a continuous cycle of process discovery, hook establishment, termination detection, and dump processing.

```mermaid
graph TD
    subgraph "Main Monitoring Loop"
        START["start_monitor()"]
        ENUM["Process Enumeration"]
        CHECK["Check New Processes"]
        HOOK["Establish Hooks"]
        WAIT["monitor_close_is_waiting()"]
        QUEUE["Add to Work Queue"]
    end
    
    subgraph "Hook Establishment"
        DP_NEW["new dump_process()"]
        MCS["monitor_close_start()"]
        TRACK["Add to hooked_processes"]
    end
    
    subgraph "Termination Detection"
        TERM_INT["Termination Intercepted"]
        SUSPEND["Process Suspended"]
        SIGNAL["Signal Ready for Dump"]
    end
    
    subgraph "Dump Processing"
        POP["_work_queue.pop()"]
        DUMP["monitor_close_dump_and_resume()"]
        RESUME["Process Resumed & Terminated"]
        CLEANUP["Delete dump_process"]
    end
    
    START --> ENUM
    ENUM --> CHECK
    CHECK --> HOOK
    HOOK --> DP_NEW
    DP_NEW --> MCS
    MCS --> TRACK
    
    TRACK --> WAIT
    WAIT --> TERM_INT
    TERM_INT --> SUSPEND
    SUSPEND --> SIGNAL
    SIGNAL --> QUEUE
    
    QUEUE --> POP
    POP --> DUMP
    DUMP --> RESUME
    RESUME --> CLEANUP
    
    WAIT --> |"Sleep(10), Continue Loop"| ENUM
```

Sources: [pd/close_watcher.cpp:44-144](), [pd/close_watcher.cpp:147-168]()

## Threading Architecture

The system employs a multi-threaded architecture to handle concurrent process monitoring and dumping operations efficiently.

### Thread Structure

| Thread Type | Count | Purpose | Implementation |
|-------------|-------|---------|----------------|
| Monitoring Thread | 1 | Process enumeration and hook management | `_monitor_dump_on_close()` |
| Worker Threads | Configurable | Parallel process dumping | `_dump_process_worker_and_close()` |

### Work Queue System

The `work_queue` template class provides thread-safe coordination between the monitoring thread and worker threads:

```mermaid
graph LR
    subgraph "Producer (Monitoring Thread)"
        DETECT["Process Close Detected"]
        PUSH["_work_queue.push(dump_process*)"]
    end
    
    subgraph "Work Queue"
        WQ["work_queue<dump_process*>"]
        MUTEX["Thread-Safe Operations"]
    end
    
    subgraph "Consumers (Worker Threads)"
        POP1["Worker 1: _work_queue.pop()"]
        POP2["Worker 2: _work_queue.pop()"]
        POPN["Worker N: _work_queue.pop()"]
    end
    
    DETECT --> PUSH
    PUSH --> WQ
    WQ --> MUTEX
    MUTEX --> POP1
    MUTEX --> POP2
    MUTEX --> POPN
```

Sources: [pd/close_watcher.cpp:50-56](), [pd/close_watcher.cpp:109](), [pd/close_watcher.cpp:151-167]()

## Key Data Structures

The monitoring system maintains several critical data structures for tracking process state and managing operations:

### Process Tracking Collections

- **`hooked_pids`** (`unordered_set<DWORD>`): Fast lookup set containing process IDs that have been hooked
- **`hooked_processes`** (`unordered_map<DWORD, dump_process*>`): Maps process IDs to their corresponding `dump_process` management objects

### Configuration Integration

The system integrates with the global configuration through the `PD_OPTIONS` structure:

- **`NumberOfThreads`**: Controls the size of the worker thread pool
- Process filtering options and exclusion criteria
- Hash database references for clean file filtering

Sources: [pd/close_watcher.cpp:47-48](), [pd/close_watcher.cpp:5-11]()

## Process Selection and Filtering

The monitoring system implements intelligent process selection to avoid hooking system-critical processes and focus on potentially interesting targets.

### Exclusion Criteria

- **Self-exclusion**: Skips the current Process Dump process using `GetCurrentProcessId()`
- **System process protection**: Excludes `csrss.exe` to prevent system instability
- **Already hooked**: Uses `hooked_pids.count()` to prevent duplicate hooks

### Dynamic Process Discovery

The system uses Windows Toolhelp32 APIs for continuous process discovery:

```mermaid
graph TD
    CTS["CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS)"]
    P32F["Process32First(snapshot, &entry)"]
    P32N["Process32Next(snapshot, &entry)"]
    CHECK["Filter & Hook Check"]
    HOOK["Establish Hook"]
    CLOSE["CloseHandle(snapshot)"]
    
    CTS --> P32F
    P32F --> P32N
    P32N --> CHECK
    CHECK --> HOOK
    CHECK --> P32N
    P32N --> CLOSE
    HOOK --> P32N
```

Sources: [pd/close_watcher.cpp:59-97]()

## Integration with Core Systems

The Advanced Process Monitoring system integrates closely with other core components:

- **Hash Database System**: Uses `pe_hash_database*` for filtering known clean processes
- **Process Dumping Engine**: Creates and manages `dump_process` instances for each monitored process
- **Termination Hook Engine**: Leverages low-level hooking mechanisms for termination detection

The system serves as the orchestration layer that coordinates these subsystems to provide comprehensive process monitoring capabilities for malware analysis scenarios.

Sources: [pd/close_watcher.cpp:5-8](), [pd/close_watcher.cpp:82-91]()

---

# Page: Close Watcher System

# Close Watcher System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pd/close_watcher.cpp](pd/close_watcher.cpp)
- [pd/close_watcher.h](pd/close_watcher.h)
- [pd/dirent.h](pd/dirent.h)
- [pd/hash.cpp](pd/hash.cpp)
- [pd/hash.h](pd/hash.h)
- [pd/pd.vcxproj.filters](pd/pd.vcxproj.filters)

</details>



## Purpose and Scope

The Close Watcher System provides automated process termination monitoring and memory dumping capabilities for the Process Dump tool. This system continuously monitors all running processes on the system and automatically hooks their termination events, enabling capture of process memory immediately before termination occurs. This is particularly valuable for malware analysis scenarios where processes may attempt to evade analysis by terminating quickly.

For information about the low-level process termination interception mechanism, see [Termination Hook Engine](#6.2). For details about the actual process memory dumping functionality, see [Process Dumping Engine](#4.2).

## System Overview

The Close Watcher System implements a sophisticated multi-threaded monitoring architecture that combines system-wide process enumeration with per-process termination hooks. The system operates continuously in the background, automatically discovering new processes and establishing termination monitoring hooks without manual intervention.

**Core Components:**
- **Process Monitor Thread**: Continuously enumerates system processes and establishes hooks
- **Worker Thread Pool**: Processes dumping requests from terminated processes
- **Work Queue**: Thread-safe queue for coordinating between monitoring and worker threads
- **Process Hook Management**: Tracks and manages per-process termination hooks

```mermaid
graph TB
    subgraph "Close Watcher System"
        WATCHER["close_watcher<br/>Main Controller"]
        MONITOR["_monitor_dump_on_close()<br/>Process Monitor Thread"]
        WORKERS["_dump_process_worker_and_close()<br/>Worker Thread Pool"]
        QUEUE["Queue&lt;dump_process*&gt;<br/>Work Queue"]
    end
    
    subgraph "Process Management"
        SNAPSHOT["CreateToolhelp32Snapshot<br/>Process Enumeration"]
        HOOKED["hooked_processes<br/>unordered_map&lt;DWORD, dump_process*&gt;"]
        DUMPERS["dump_process instances<br/>Per-process Hook Management"]
    end
    
    subgraph "External Integration"
        CLEAN_DB["pe_hash_database<br/>Clean File Database"]
        OPTIONS["PD_OPTIONS<br/>Configuration"]
        DUMP_ENGINE["dump_process<br/>Memory Dumping Engine"]
    end
    
    WATCHER --> MONITOR
    WATCHER --> WORKERS
    MONITOR --> QUEUE
    WORKERS --> QUEUE
    
    MONITOR --> SNAPSHOT
    MONITOR --> HOOKED
    HOOKED --> DUMPERS
    
    DUMPERS --> DUMP_ENGINE
    WATCHER --> CLEAN_DB
    WATCHER --> OPTIONS
    
    QUEUE --> DUMP_ENGINE
```

Sources: [pd/close_watcher.h:8-26](), [pd/close_watcher.cpp:44-144]()

## Architecture and Components

### Class Structure

The `close_watcher` class serves as the central coordinator for the monitoring system. It manages the lifecycle of monitoring threads and coordinates between process discovery and memory dumping operations.

| Component | Type | Purpose |
|-----------|------|---------|
| `_monitoring_thread` | `thread*` | Main process monitoring thread |
| `_work_queue` | `Queue<dump_process*>` | Thread-safe work distribution |
| `_clean_db` | `pe_hash_database*` | Reference to clean file database |
| `_options` | `PD_OPTIONS*` | Configuration and runtime options |
| `_monitor_request_stop` | `bool` | Thread termination coordination |

```mermaid
graph LR
    subgraph "close_watcher Class"
        CONSTRUCTOR["close_watcher()<br/>Constructor"]
        START["start_monitor()<br/>Thread Startup"]
        STOP["stop_monitor()<br/>Thread Shutdown"]
        DESTRUCTOR["~close_watcher()<br/>Cleanup"]
    end
    
    subgraph "Private Methods"
        MONITOR_MAIN["_monitor_dump_on_close()<br/>Main Monitoring Loop"]
        WORKER["_dump_process_worker_and_close()<br/>Worker Thread Function"]
    end
    
    subgraph "Data Members"
        THREAD["_monitoring_thread"]
        QUEUE["_work_queue"]
        DB["_clean_db"]
        OPTS["_options"]
        STOP_FLAG["_monitor_request_stop"]
    end
    
    CONSTRUCTOR --> START
    START --> MONITOR_MAIN
    MONITOR_MAIN --> WORKER
    STOP --> DESTRUCTOR
    
    MONITOR_MAIN --> QUEUE
    WORKER --> QUEUE
    CONSTRUCTOR --> DB
    CONSTRUCTOR --> OPTS
```

Sources: [pd/close_watcher.h:8-26](), [pd/close_watcher.cpp:5-11]()

## Multi-threaded Design

The system employs a producer-consumer threading model with one monitoring thread and multiple worker threads processing dumping requests.

### Threading Architecture

**Monitor Thread**: Executes `_monitor_dump_on_close()` and performs:
- Continuous process enumeration using Windows Toolhelp32 APIs
- Hook establishment for newly discovered processes  
- Detection of processes requesting termination
- Work item queuing for terminating processes

**Worker Thread Pool**: Multiple instances of `_dump_process_worker_and_close()` that:
- Consume work items from the thread-safe queue
- Execute actual memory dumping operations
- Clean up completed process dump objects

```mermaid
graph TD
    subgraph "Thread Lifecycle"
        START["start_monitor()"]
        CREATE_MONITOR["Create _monitoring_thread"]
        CREATE_WORKERS["Create Worker Threads<br/>_options->NumberOfThreads"]
        MONITOR_LOOP["_monitor_dump_on_close()<br/>Main Loop"]
        WORKER_LOOP["_dump_process_worker_and_close()<br/>Worker Loop"]
        STOP_REQUEST["_monitor_request_stop = true"]
        JOIN_THREADS["Join All Threads"]
        CLEANUP["Thread Cleanup"]
    end
    
    subgraph "Work Distribution"
        DISCOVER["Process Discovery"]
        HOOK["Hook Establishment"]
        DETECT["Termination Detection"]
        QUEUE_WORK["Queue Work Item"]
        PROCESS_WORK["Process Work Item"]
        DUMP["Execute Dump"]
    end
    
    START --> CREATE_MONITOR
    CREATE_MONITOR --> CREATE_WORKERS
    CREATE_WORKERS --> MONITOR_LOOP
    CREATE_WORKERS --> WORKER_LOOP
    
    MONITOR_LOOP --> DISCOVER
    DISCOVER --> HOOK
    HOOK --> DETECT
    DETECT --> QUEUE_WORK
    
    QUEUE_WORK --> PROCESS_WORK
    PROCESS_WORK --> DUMP
    
    STOP_REQUEST --> JOIN_THREADS
    JOIN_THREADS --> CLEANUP
```

Sources: [pd/close_watcher.cpp:13-41](), [pd/close_watcher.cpp:50-56](), [pd/close_watcher.cpp:130-137]()

## Process Discovery and Hooking

The monitoring thread continuously discovers new processes and establishes termination hooks using Windows process enumeration APIs and the `dump_process` hooking mechanism.

### Discovery Process Flow

The system uses `CreateToolhelp32Snapshot` with `TH32CS_SNAPPROCESS` to enumerate all system processes, then filters and hooks appropriate targets.

```mermaid
graph TD
    subgraph "Process Discovery Loop"
        SNAPSHOT["CreateToolhelp32Snapshot()<br/>TH32CS_SNAPPROCESS"]
        FIRST["Process32First()"]
        ITERATE["Process32Next()"]
        FILTER["Process Filtering"]
        CHECK_HOOKED["Check hooked_pids"]
        CREATE_DUMPER["new dump_process()"]
        START_HOOK["monitor_close_start()"]
        TRACK["Add to hooked_processes"]
        SLEEP["Sleep(10)"]
    end
    
    subgraph "Filtering Logic"
        SKIP_SELF["Skip Current PID"]
        SKIP_CSRSS["Skip csrss.exe<br/>Issue #10 Fix"]
        CHECK_NEW["Check if Already Hooked"]
    end
    
    subgraph "Hook Management"
        HOOKED_PIDS["unordered_set&lt;DWORD&gt;<br/>hooked_pids"]
        HOOKED_PROCS["unordered_map&lt;DWORD, dump_process*&gt;<br/>hooked_processes"]
    end
    
    SNAPSHOT --> FIRST
    FIRST --> ITERATE
    ITERATE --> FILTER
    FILTER --> SKIP_SELF
    SKIP_SELF --> SKIP_CSRSS
    SKIP_CSRSS --> CHECK_NEW
    CHECK_NEW --> CHECK_HOOKED
    CHECK_HOOKED --> CREATE_DUMPER
    CREATE_DUMPER --> START_HOOK
    START_HOOK --> TRACK
    TRACK --> HOOKED_PIDS
    TRACK --> HOOKED_PROCS
    ITERATE --> SLEEP
    SLEEP --> SNAPSHOT
```

Sources: [pd/close_watcher.cpp:58-97](), [pd/close_watcher.cpp:74-92]()

### Process Hook Status Monitoring

After establishing hooks, the system continuously monitors each hooked process to detect termination requests:

```mermaid
graph LR
    subgraph "Hook Status Check Loop"
        ITERATE_HOOKED["Iterate hooked_processes"]
        CHECK_WAITING["monitor_close_is_waiting()"]
        GET_NAME["get_process_name()"]
        QUEUE_DUMP["Add to _work_queue"]
        REMOVE_ENTRY["Remove from hooked_processes"]
    end
    
    subgraph "Work Queue Processing"
        WORK_ITEM["dump_process* entry"]
        WORKER_PICKUP["Worker Thread Pickup"]
        EXECUTE_DUMP["monitor_close_dump_and_resume()"]
        DELETE_ENTRY["delete entry"]
    end
    
    ITERATE_HOOKED --> CHECK_WAITING
    CHECK_WAITING --> GET_NAME
    GET_NAME --> QUEUE_DUMP
    QUEUE_DUMP --> REMOVE_ENTRY
    
    QUEUE_DUMP --> WORK_ITEM
    WORK_ITEM --> WORKER_PICKUP
    WORKER_PICKUP --> EXECUTE_DUMP
    EXECUTE_DUMP --> DELETE_ENTRY
```

Sources: [pd/close_watcher.cpp:99-118](), [pd/close_watcher.cpp:147-168]()

## Work Queue Processing

The system uses a thread-safe work queue to coordinate between the monitoring thread and worker threads, ensuring efficient processing of terminating processes.

### Work Queue Architecture

| Operation | Description | Thread Context |
|-----------|-------------|----------------|
| `_work_queue.push()` | Add terminating process to queue | Monitor Thread |
| `_work_queue.pop()` | Retrieve process for dumping | Worker Threads |
| `_work_queue.empty()` | Check queue status | Monitor Thread (shutdown) |

**Worker Thread Processing Logic:**
1. Continuously poll work queue while system active
2. Process `dump_process` entries with `monitor_close_dump_and_resume()`
3. Clean up processed entries with `delete`
4. Coordinate graceful shutdown with monitor thread

```mermaid
graph TB
    subgraph "Queue Operations"
        MONITOR_PUSH["Monitor Thread<br/>_work_queue.push(dumper)"]
        WORKER_POP["Worker Thread<br/>_work_queue.pop(entry)"]
        QUEUE_CHECK["_work_queue.empty()"]
    end
    
    subgraph "Worker Processing"
        POP_SUCCESS["Pop Success?"]
        PROCESS_ENTRY["Process dump_process* entry"]
        EXECUTE_DUMP["entry->monitor_close_dump_and_resume()"]
        DELETE_ENTRY["delete entry"]
        SLEEP_WORKER["Sleep(10)"]
    end
    
    subgraph "Shutdown Coordination"
        STOP_REQUEST["_monitor_request_stop"]
        WAIT_EMPTY["Wait for Queue Empty"]
        JOIN_WORKERS["Join Worker Threads"]
    end
    
    MONITOR_PUSH --> WORKER_POP
    WORKER_POP --> POP_SUCCESS
    POP_SUCCESS --> PROCESS_ENTRY
    PROCESS_ENTRY --> EXECUTE_DUMP
    EXECUTE_DUMP --> DELETE_ENTRY
    DELETE_ENTRY --> SLEEP_WORKER
    SLEEP_WORKER --> WORKER_POP
    
    STOP_REQUEST --> WAIT_EMPTY
    WAIT_EMPTY --> QUEUE_CHECK
    QUEUE_CHECK --> JOIN_WORKERS
```

Sources: [pd/close_watcher.cpp:109](), [pd/close_watcher.cpp:151-167](), [pd/close_watcher.cpp:123-137]()

## Integration with Other Systems

The Close Watcher System integrates tightly with several other Process Dump components to provide comprehensive process monitoring and analysis capabilities.

### System Dependencies

**Required Components:**
- `pe_hash_database`: Provides clean file hash filtering during dump operations
- `dump_process`: Handles low-level process hooking and memory extraction  
- `PD_OPTIONS`: Supplies configuration including worker thread count
- `work_queue.h`: Implements thread-safe queue template

**Integration Points:**
- Constructor accepts `pe_hash_database*` and `PD_OPTIONS*` references
- Creates `dump_process` instances with monitoring enabled (`true` parameter)
- Worker thread count determined by `_options->NumberOfThreads`
- All dumped processes filtered through clean hash database

```mermaid
graph LR
    subgraph "Integration Architecture"
        WATCHER["close_watcher"]
        HASH_DB["pe_hash_database<br/>Clean File Filtering"]
        OPTIONS["PD_OPTIONS<br/>Configuration"]
        DUMP_PROC["dump_process<br/>Hook & Dump Engine"]
        WORK_Q["Queue&lt;T&gt;<br/>work_queue.h Template"]
    end
    
    subgraph "Data Flow"
        CONSTRUCT["Constructor Parameters"]
        THREAD_COUNT["NumberOfThreads"]
        HOOK_CREATE["Hook Creation"]
        DUMP_FILTER["Dump Filtering"]
        QUEUE_OPS["Queue Operations"]
    end
    
    CONSTRUCT --> HASH_DB
    CONSTRUCT --> OPTIONS
    OPTIONS --> THREAD_COUNT
    WATCHER --> HOOK_CREATE
    HOOK_CREATE --> DUMP_PROC
    DUMP_PROC --> DUMP_FILTER
    DUMP_FILTER --> HASH_DB
    WATCHER --> QUEUE_OPS
    QUEUE_OPS --> WORK_Q
```

Sources: [pd/close_watcher.h:2-4](), [pd/close_watcher.cpp:5-11](), [pd/close_watcher.cpp:82]()

---

# Page: Termination Hook Engine

# Termination Hook Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pd/terminate_monitor_hook.cpp](pd/terminate_monitor_hook.cpp)

</details>



## Purpose and Scope

The Termination Hook Engine provides low-level process termination interception capabilities for the Process Dump tool. This system intercepts calls to `NtTerminateProcess` within target processes, allowing the tool to dump process memory before termination occurs. The engine operates by injecting custom assembly code into target processes and patching the Windows API termination functions.

For information about the higher-level process monitoring system that uses this engine, see [Close Watcher System](#6.1). For details about the core dumping functionality that this system enables, see [Process Dumping Engine](#4.2).

## Architecture Overview

The Termination Hook Engine is implemented through the `terminate_monitor_hook` class, which manages the entire lifecycle of process termination interception. The system operates by injecting executable code into target processes and redirecting system calls to custom handlers.

### Hook Engine Components

```mermaid
graph TD
    subgraph "terminate_monitor_hook Class"
        CONSTRUCTOR["terminate_monitor_hook()"]
        HOOK_FUNC["hook_terminate()"]
        REDIRECT_FUNC["add_redirect()"]
        UNHOOK_FUNC["unhock_terminate()"]
        CHECK_FUNC["is_terminate_waiting()"]
        RESUME_FUNC["resume_terminate()"]
    end
    
    subgraph "Target Process Memory"
        HOOK_SPACE["_hook_address<br/>Allocated Code Space"]
        WAITING_FLAG["_address_is_waiting<br/>Termination State"]
        THREAD_ID["_address_thread_id<br/>Suspended Thread ID"]
        ORIG_CODE["_original_hook_bytes<br/>Original Function Code"]
    end
    
    subgraph "Windows API Functions"
        NT_TERMINATE["NtTerminateProcess"]
        GET_THREAD["GetCurrentThread"]
        GET_THREAD_ID["GetCurrentThreadId"]
        SUSPEND_THREAD["SuspendThread"]
    end
    
    HOOK_FUNC --> HOOK_SPACE
    HOOK_FUNC --> NT_TERMINATE
    HOOK_FUNC --> GET_THREAD
    HOOK_FUNC --> GET_THREAD_ID
    HOOK_FUNC --> SUSPEND_THREAD
    
    REDIRECT_FUNC --> NT_TERMINATE
    REDIRECT_FUNC --> HOOK_SPACE
    
    CHECK_FUNC --> WAITING_FLAG
    RESUME_FUNC --> THREAD_ID
    RESUME_FUNC --> WAITING_FLAG
    
    UNHOOK_FUNC --> ORIG_CODE
    UNHOOK_FUNC --> NT_TERMINATE
```

Sources: [pd/terminate_monitor_hook.cpp:1-520]()

## Hook Installation Process

The hook installation process involves several critical steps that prepare the target process for termination interception. The system must dynamically locate API functions and inject architecture-specific code.

### Function Resolution and Memory Allocation

```mermaid
graph TD
    START["hook_terminate() Called"]
    ALLOC_CHECK{"_hook_address == NULL?"}
    ALLOC_MEM["VirtualAllocEx()<br/>Allocate 0x1000 bytes<br/>PAGE_EXECUTE_READWRITE"]
    
    RESOLVE_FUNCS["Resolve API Functions:<br/>NtTerminateProcess<br/>GetCurrentThread<br/>GetCurrentThreadId<br/>SuspendThread"]
    
    ADDR_CHECK{"All addresses found?"}
    PROTECT_MEM["VirtualProtectEx()<br/>Set PAGE_EXECUTE_READWRITE<br/>on NtTerminateProcess"]
    
    READ_ORIG["ReadProcessMemory()<br/>Save original bytes<br/>to _original_hook_bytes"]
    
    ARCH_CHECK{"_is64?"}
    GEN_CODE32["Generate 32-bit<br/>Hook Code"]
    GEN_CODE64["Generate 64-bit<br/>Hook Code"]
    
    INJECT_CODE["WriteProcessMemory()<br/>Inject hook code<br/>to _hook_address"]
    
    SET_ADDRS["Set hook variables:<br/>_address_is_waiting<br/>_address_thread_id"]
    
    REDIRECT["add_redirect()<br/>Patch NtTerminateProcess<br/>to jump to hook"]
    
    SUCCESS["Hook Installed"]
    FAILURE["Hook Failed"]
    
    START --> ALLOC_CHECK
    ALLOC_CHECK -->|Yes| ALLOC_MEM
    ALLOC_CHECK -->|No| SUCCESS
    ALLOC_MEM --> RESOLVE_FUNCS
    RESOLVE_FUNCS --> ADDR_CHECK
    ADDR_CHECK -->|Yes| PROTECT_MEM
    ADDR_CHECK -->|No| FAILURE
    PROTECT_MEM --> READ_ORIG
    READ_ORIG --> ARCH_CHECK
    ARCH_CHECK -->|No| GEN_CODE32
    ARCH_CHECK -->|Yes| GEN_CODE64
    GEN_CODE32 --> INJECT_CODE
    GEN_CODE64 --> INJECT_CODE
    INJECT_CODE --> SET_ADDRS
    SET_ADDRS --> REDIRECT
    REDIRECT --> SUCCESS
```

Sources: [pd/terminate_monitor_hook.cpp:98-465]()

## Code Injection Architecture

The system injects different assembly code sequences depending on the target process architecture. Both 32-bit and 64-bit implementations follow the same logical flow but use different instruction sets and calling conventions.

### Hook Code Structure

| Offset | Component | Purpose |
|--------|-----------|---------|
| 0x00 | `is_waiting` | Termination state flag |
| 0x08 | `thread_id` | ID of suspended thread |
| 0x10 | `GetCurrentThreadId` | Function pointer |
| 0x18 | `GetCurrentThread` | Function pointer |
| 0x20 | `SuspendThread` | Function pointer |
| 0x28 | `TerminateProcess` | Original function address |
| 0x30 | `original_code_length` | Length of saved bytes |
| 0x38 | `original_code` | Original function bytes |

### Assembly Code Injection Flow

```mermaid
graph TD
    ENTRY["Hook Entry Point<br/>NtTerminateProcess Called"]
    SAVE_REGS["Save Registers<br/>push ebx/rbx, ecx/rcx, esi/rsi, edi/rdi"]
    GET_BASE["Get Hook Base Address<br/>call +0; pop ebx/rbx<br/>sub ebx/rbx, offset"]
    
    GET_TID["Call GetCurrentThreadId<br/>Store in thread_id field"]
    GET_THANDLE["Call GetCurrentThread<br/>Get thread handle"]
    SET_WAITING["Set is_waiting = 1<br/>Mark termination pending"]
    SUSPEND["Call SuspendThread<br/>Suspend current thread"]
    
    RESTORE_ORIG["Copy original bytes<br/>Back to NtTerminateProcess<br/>rep movsb"]
    RESTORE_REGS["Restore Registers<br/>pop edi/rdi, esi/rsi, ecx/rcx, ebx/rbx"]
    JMP_ORIG["Jump to original<br/>NtTerminateProcess<br/>jmp eax/rax"]
    
    ENTRY --> SAVE_REGS
    SAVE_REGS --> GET_BASE
    GET_BASE --> GET_TID
    GET_TID --> GET_THANDLE
    GET_THANDLE --> SET_WAITING
    SET_WAITING --> SUSPEND
    SUSPEND --> RESTORE_ORIG
    RESTORE_ORIG --> RESTORE_REGS
    RESTORE_REGS --> JMP_ORIG
```

Sources: [pd/terminate_monitor_hook.cpp:143-431]()

## Function Patching Mechanism

The `add_redirect()` function patches the original `NtTerminateProcess` function to redirect execution to the injected hook code. Different techniques are used for 32-bit and 64-bit processes.

### 32-bit Redirect Implementation

```mermaid
graph LR
    ORIG_FUNC["Original NtTerminateProcess<br/>First 5 bytes"]
    PATCH_JUMP["E9 XX XX XX XX<br/>Near JMP to hook"]
    HOOK_CODE["Injected Hook Code<br/>at _hook_address + 0x58"]
    
    ORIG_FUNC -->|"Overwritten by"| PATCH_JUMP
    PATCH_JUMP -->|"Jumps to"| HOOK_CODE
```

### 64-bit Redirect Implementation

```mermaid
graph LR
    ORIG_FUNC["Original NtTerminateProcess<br/>First 20 bytes"]
    PATCH_SEQ["call +0<br/>pop rax<br/>add rax, 0x7<br/>jmp [rax]<br/>target_address"]
    HOOK_CODE["Injected Hook Code<br/>at _hook_address + 0x58"]
    
    ORIG_FUNC -->|"Overwritten by"| PATCH_SEQ
    PATCH_SEQ -->|"Indirect jump to"| HOOK_CODE
```

Sources: [pd/terminate_monitor_hook.cpp:5-56]()

## Process State Management

The hook engine maintains process state through shared memory variables within the target process. The `is_terminate_waiting()` and `resume_terminate()` functions provide external control over the termination process.

### State Monitoring Functions

| Function | Purpose | Memory Access |
|----------|---------|---------------|
| `is_terminate_waiting()` | Check if process is suspended | Reads `_address_is_waiting` |
| `resume_terminate()` | Resume termination process | Writes `_address_is_waiting`, calls `ResumeThread()` |
| `unhock_terminate()` | Remove hook and cleanup | Restores `_original_hook_bytes` |

### Hook Lifecycle Management

```mermaid
graph TD
    INIT["terminate_monitor_hook<br/>Constructor"]
    INSTALL["hook_terminate()<br/>Install Hook"]
    MONITOR["Process Running<br/>Hook Active"]
    
    TERM_ATTEMPT["NtTerminateProcess<br/>Called"]
    SUSPENDED["Thread Suspended<br/>is_waiting = 1"]
    
    EXTERNAL_CHECK["External Process<br/>Calls is_terminate_waiting()"]
    DUMP_PROCESS["Process Dump<br/>Execution"]
    RESUME_CALL["resume_terminate()<br/>Called"]
    
    CLEANUP["unhock_terminate()<br/>Restore Original Code"]
    TERM_COMPLETE["Process Terminates"]
    
    INIT --> INSTALL
    INSTALL --> MONITOR
    MONITOR --> TERM_ATTEMPT
    TERM_ATTEMPT --> SUSPENDED
    SUSPENDED --> EXTERNAL_CHECK
    EXTERNAL_CHECK --> DUMP_PROCESS
    DUMP_PROCESS --> RESUME_CALL
    RESUME_CALL --> CLEANUP
    CLEANUP --> TERM_COMPLETE
```

Sources: [pd/terminate_monitor_hook.cpp:467-499](), [pd/terminate_monitor_hook.cpp:482-499](), [pd/terminate_monitor_hook.cpp:58-86]()

## Integration with Process Monitoring

The Termination Hook Engine operates as a component within the larger process monitoring system. It provides the low-level interception capabilities that enable the Close Watcher System to respond to termination events.

### System Integration Points

```mermaid
graph TD
    subgraph "Close Watcher System"
        CLOSE_WATCHER["close_watcher"]
        WORK_QUEUE["Work Queue"]
        DUMP_WORKERS["Dump Workers"]
    end
    
    subgraph "Termination Hook Engine"
        TERM_HOOK["terminate_monitor_hook"]
        HOOK_INSTALL["hook_terminate()"]
        STATE_CHECK["is_terminate_waiting()"]
        RESUME_TERM["resume_terminate()"]
    end
    
    subgraph "Target Process"
        PROCESS["Target Process"]
        NT_TERMINATE["NtTerminateProcess"]
        HOOK_CODE["Injected Hook Code"]
    end
    
    CLOSE_WATCHER --> TERM_HOOK
    TERM_HOOK --> HOOK_INSTALL
    HOOK_INSTALL --> NT_TERMINATE
    NT_TERMINATE --> HOOK_CODE
    
    PROCESS --> NT_TERMINATE
    HOOK_CODE --> STATE_CHECK
    STATE_CHECK --> CLOSE_WATCHER
    CLOSE_WATCHER --> WORK_QUEUE
    WORK_QUEUE --> DUMP_WORKERS
    DUMP_WORKERS --> RESUME_TERM
```

Sources: [pd/terminate_monitor_hook.cpp:1-520]()

## Error Handling and Cleanup

The system includes comprehensive error handling and cleanup mechanisms to ensure proper resource management and process integrity.

### Cleanup Operations

| Operation | Function | Purpose |
|-----------|----------|---------|
| Memory Deallocation | `VirtualFreeEx()` | Free injected code space |
| Code Restoration | `WriteProcessMemory()` | Restore original function bytes |
| Thread Resumption | `ResumeThread()` | Resume suspended threads |
| Handle Cleanup | Destructor | Automatic cleanup on object destruction |

The destructor automatically calls `unhock_terminate()` to ensure proper cleanup when the hook object is destroyed, preventing resource leaks and ensuring target processes can terminate normally.

Sources: [pd/terminate_monitor_hook.cpp:515-519](), [pd/terminate_monitor_hook.cpp:58-86]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pd.sln](pd.sln)
- [pd/pd.vcxproj](pd/pd.vcxproj)

</details>



This guide provides essential information for developers working on the Process Dump codebase. It covers the build system configuration, project structure, and development workflow. For information about using Process Dump as an end-user, see [Getting Started](#2).

## Build Environment Setup

Process Dump is a Windows application built using Visual Studio. The project supports both 32-bit and 64-bit builds to handle different target architectures.

### Required Tools

- Visual Studio 2019 or newer (with C++ development workload)
- Windows SDK 10.0 or newer
- Git for source control

### Solution Structure

The Process Dump solution consists of a single project that produces the `pd.exe` executable.

```mermaid
graph TD
    subgraph "Solution Structure"
        SOLUTION["pd.sln<br>Visual Studio Solution"]
        PROJECT["pd.vcxproj<br>Project File"]
        RESOURCE["pd.rc<br>Resource File"]
        CPP_FILES["C++ Source Files<br>(.cpp)"]
        HEADER_FILES["Header Files<br>(.h)"]
    end
    
    SOLUTION --> PROJECT
    PROJECT --> CPP_FILES
    PROJECT --> HEADER_FILES
    PROJECT --> RESOURCE
```

Sources: [pd.sln:1-37](), [pd/pd.vcxproj:1-298]()

## Build Configurations

Process Dump supports multiple build configurations to accommodate different development and deployment scenarios.

### Platform Configurations

The project includes configurations for both 32-bit (Win32) and 64-bit (x64) targets:

| Configuration | Platform | Description |
|---------------|----------|-------------|
| Debug | Win32 | 32-bit debug build with debugging symbols |
| Debug | x64 | 64-bit debug build with debugging symbols |
| Release | Win32 | 32-bit optimized build |
| Release | x64 | 64-bit optimized build |

Sources: [pd.sln:9-16](), [pd/pd.vcxproj:3-28]()

### Configuration Properties

Each configuration has specific properties that control the build process:

```mermaid
graph TD
    subgraph "Build Configuration Properties"
        CONFIG["Configuration"]
        CHAR_SET["Character Set<br>Unicode"]
        RUNTIME["Runtime Library"]
        OPTIMIZATION["Optimization Level"]
        DEBUG_INFO["Debug Information"]
        SUBSYSTEM["Subsystem<br>Console"]
    end
    
    CONFIG --> CHAR_SET
    CONFIG --> RUNTIME
    CONFIG --> OPTIMIZATION
    CONFIG --> DEBUG_INFO
    CONFIG --> SUBSYSTEM
    
    subgraph "Debug Configuration"
        DEBUG_RUNTIME["MultiThreadedDebugDLL"]
        DEBUG_OPT["Disabled"]
        DEBUG_INFO_FMT["Full"]
    end
    
    subgraph "Release Configuration"
        REL_RUNTIME["MultiThreaded"]
        REL_OPT["MaxSpeed"]
        REL_INFO_FMT["ProgramDatabase"]
    end
    
    RUNTIME --> DEBUG_RUNTIME
    RUNTIME --> REL_RUNTIME
    OPTIMIZATION --> DEBUG_OPT
    OPTIMIZATION --> REL_OPT
    DEBUG_INFO --> DEBUG_INFO_FMT
    DEBUG_INFO --> REL_INFO_FMT
```

Sources: [pd/pd.vcxproj:123-242]()

## Project Dependencies

Process Dump relies on several Windows system libraries:

| Library | Purpose |
|---------|---------|
| Shlwapi.lib | Shell lightweight utility functions |
| Kernel32.lib | Core Windows functionality |
| Psapi.lib | Process status API (64-bit builds only) |

Sources: [pd/pd.vcxproj:134-136](), [pd/pd.vcxproj:156-157](), [pd/pd.vcxproj:174-175](), [pd/pd.vcxproj:197-198](), [pd/pd.vcxproj:237-238]()

## Source Code Organization

The Process Dump codebase is organized into several logical components:

```mermaid
graph TD
    subgraph "Core Components"
        MAIN["pd.cpp<br>Main Entry Point"]
        DUMP["dump_process.cpp/.h<br>Process Memory Analysis"]
        PE_HEADER["pe_header.cpp/.h<br>PE File Analysis"]
        PE_HASH["pe_hash_database.cpp/.h<br>Clean File Detection"]
    end
    
    subgraph "Process Analysis"
        MODULE["module_list.cpp/.h<br>Module Enumeration"]
        EXPORT["export_list.cpp/.h<br>Function Exports"]
        PE_EXP["pe_exports.cpp/.h<br>PE Export Processing"]
        PE_IMP["pe_imports.cpp/.h<br>PE Import Processing"]
    end
    
    subgraph "Process Monitoring"
        CLOSE["close_watcher.cpp/.h<br>Process Termination Monitor"]
        TERM["terminate_monitor_hook.cpp/.h<br>Process Interception"]
    end
    
    subgraph "Utilities"
        HASH["hash.cpp/.h<br>Hashing Functions"]
        STREAM["stream_wrapper.h<br>Memory Access"]
        WORK["work_queue.h<br>Parallel Processing"]
        SIMPLE["simple.cpp/.h<br>Helper Functions"]
    end
    
    MAIN --> DUMP
    MAIN --> CLOSE
    
    DUMP --> PE_HEADER
    DUMP --> PE_HASH
    DUMP --> MODULE
    
    MODULE --> EXPORT
    PE_HEADER --> PE_EXP
    PE_HEADER --> PE_IMP
    
    CLOSE --> TERM
    
    PE_HASH --> HASH
    DUMP --> STREAM
    CLOSE --> WORK
```

Sources: [pd/pd.vcxproj:243-264](), [pd/pd.vcxproj:265-291]()

## Building Process Dump

### Building from Visual Studio

1. Open `pd.sln` in Visual Studio
2. Select the desired configuration (Debug/Release) and platform (Win32/x64)
3. Build the solution (F7 or Build → Build Solution)

The output executable will be placed in:
- 32-bit builds: `$(SolutionDir)$(Platform)\$(Configuration)\pd.exe`
- 64-bit builds: `$(SolutionDir)$(Platform)\$(Configuration)\pd.exe`

### Building from Command Line

You can also build Process Dump using MSBuild from the command line:

```
msbuild pd.sln /p:Configuration=Release /p:Platform=x64
```

## Automated Builds

Process Dump uses GitHub Actions for continuous integration and deployment. For more information about the CI/CD system, see [CI/CD System](#3).

## Development Workflow

### Adding New Features

When adding new features to Process Dump:

1. Create a new branch from `main`
2. Implement the feature
3. Update any relevant documentation
4. Submit a pull request

### Code Style Guidelines

- Use consistent indentation (4 spaces)
- Follow existing naming conventions:
  - Classes and structures: `PascalCase`
  - Functions and methods: `snake_case`
  - Variables: `snake_case`
  - Constants: `UPPER_SNAKE_CASE`
- Use precompiled headers (`stdafx.h`) for common includes
- Add appropriate comments for complex logic

## Debugging Tips

### Debugging Process Dump

When debugging Process Dump, be aware that:

1. The application requires administrative privileges to access other processes
2. Debugging process monitoring features may require two instances of Visual Studio:
   - One running Process Dump
   - Another running a test application to be monitored

### Common Issues

- **Access Denied Errors**: Ensure Visual Studio is running as Administrator
- **Architecture Mismatch**: Use the 64-bit build (x64) to analyze 64-bit processes and 32-bit build (Win32) for 32-bit processes
- **Missing Dependencies**: Verify all required libraries are properly linked

## Contributing to Process Dump

Contributions to Process Dump are welcome. When contributing:

1. Follow the code style guidelines
2. Include appropriate tests for new functionality
3. Document any new features or changes
4. Ensure all existing tests pass

For more detailed information about specific components, see:
- [Core Application](#4) for main application logic
- [PE Analysis Engine](#5) for PE file analysis details
- [Advanced Process Monitoring](#6) for process monitoring capabilities

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pd.sln](pd.sln)
- [pd/pd.vcxproj](pd/pd.vcxproj)

</details>



This document describes the build system for Process Dump, detailing the Visual Studio solution structure, project configuration, and build settings. For information about the CI/CD system that automates builds, see [CI/CD System](#3).

## Overview

Process Dump uses a Visual Studio-based build system with MSBuild as the underlying build engine. The project supports both 32-bit (Win32) and 64-bit (x64) architectures with Debug and Release configurations.

Sources: [pd.sln:1-37](), [pd/pd.vcxproj:1-34]()

## Solution Structure

The Process Dump solution consists of a single project (`pd`) that compiles into a console application.

```mermaid
graph TD
    subgraph "Solution Structure"
        SOLUTION["pd.sln"]
        PROJECT["pd.vcxproj"]
        
        SOLUTION --> PROJECT
    end
```

Sources: [pd.sln:1-7]()

## Build Configurations

Process Dump supports multiple build configurations to accommodate different target environments and debugging needs.

### Configuration Matrix

The project defines the following configuration and platform combinations:

| Configuration | Platform | Purpose |
|---------------|----------|---------|
| Debug         | Win32    | 32-bit debugging build |
| Debug         | x64      | 64-bit debugging build |
| Release       | Win32    | 32-bit optimized build |
| Release       | x64      | 64-bit optimized build |
| x64           | Win32    | Legacy configuration |
| x64           | x64      | Legacy configuration |

Sources: [pd/pd.vcxproj:3-28](), [pd.sln:9-16]()

### Configuration Properties

Each configuration has specific properties that control the build process:

```mermaid
graph TD
    subgraph "Build Configuration Properties"
        CONFIG["Configuration"]
        
        DEBUG["Debug Properties"]
        RELEASE["Release Properties"]
        
        COMMON["Common Properties"]
        
        CONFIG --> DEBUG
        CONFIG --> RELEASE
        
        DEBUG --> COMMON
        RELEASE --> COMMON
        
        DEBUG --> |"Optimization: Disabled<br/>Runtime: MultiThreadedDebugDLL"| DEBUG_PROPS
        RELEASE --> |"Optimization: MaxSpeed<br/>Runtime: MultiThreaded"| RELEASE_PROPS
        
        COMMON --> |"Character Set: Unicode<br/>SubSystem: Console"| COMMON_PROPS
    end
```

Sources: [pd/pd.vcxproj:123-242]()

## Debug Configuration

The Debug configuration is optimized for development and troubleshooting:

- Optimization disabled
- Debug information included
- Runtime checks enabled
- MultiThreadedDebugDLL runtime library

Sources: [pd/pd.vcxproj:123-140](), [pd/pd.vcxproj:141-161]()

## Release Configuration

The Release configuration is optimized for production deployment:

- Maximum speed optimization
- Intrinsic functions enabled
- Function-level linking
- MultiThreaded runtime library (static linking)
- COMDAT folding and reference optimization

Sources: [pd/pd.vcxproj:162-181](), [pd/pd.vcxproj:182-204]()

## Platform-Specific Settings

### Win32 (32-bit) Settings

For 32-bit builds, the project uses:
- TargetMachine: MachineX86
- Standard Win32 preprocessor definitions

Sources: [pd/pd.vcxproj:138-139](), [pd/pd.vcxproj:126](), [pd/pd.vcxproj:179-180]()

### x64 (64-bit) Settings

For 64-bit builds, the project uses:
- TargetMachine: MachineX64
- Additional library dependencies (Psapi.lib)
- MIDL target environment set to X64

Sources: [pd/pd.vcxproj:156-160](), [pd/pd.vcxproj:197-203](), [pd/pd.vcxproj:142-144](), [pd/pd.vcxproj:183-185]()

## Project Components

The project includes various source files that make up the Process Dump application:

```mermaid
graph TD
    subgraph "Project Components"
        MAIN["pd.cpp<br/>Main Entry Point"]
        
        CORE["Core Components"]
        DUMP["dump_process.cpp<br/>Process Memory Analysis"]
        PE["pe_header.cpp<br/>PE File Analysis"]
        HASH_DB["pe_hash_database.cpp<br/>Clean File Detection"]
        
        MONITORING["Monitoring Components"]
        CLOSE_WATCH["close_watcher.cpp<br/>Process Termination Monitor"]
        TERM_HOOK["terminate_monitor_hook.cpp<br/>Process Interception"]
        
        UTILITIES["Utility Components"]
        MODULE_LIST["module_list.cpp<br/>Module Enumeration"]
        EXPORT_LIST["export_list.cpp<br/>Function Exports"]
        PE_EXPORTS["pe_exports.cpp<br/>PE Export Analysis"]
        PE_IMPORTS["pe_imports.cpp<br/>PE Import Analysis"]
        HASH["hash.cpp<br/>Hashing Utilities"]
        SIMPLE["simple.cpp<br/>Helper Functions"]
        
        MAIN --> CORE
        MAIN --> MONITORING
        MAIN --> UTILITIES
        
        CORE --> DUMP
        CORE --> PE
        CORE --> HASH_DB
        
        MONITORING --> CLOSE_WATCH
        MONITORING --> TERM_HOOK
        
        UTILITIES --> MODULE_LIST
        UTILITIES --> EXPORT_LIST
        UTILITIES --> PE_EXPORTS
        UTILITIES --> PE_IMPORTS
        UTILITIES --> HASH
        UTILITIES --> SIMPLE
    end
```

Sources: [pd/pd.vcxproj:243-264](), [pd/pd.vcxproj:265-291]()

## Library Dependencies

Process Dump depends on several Windows libraries:

| Library | Purpose | Platforms |
|---------|---------|-----------|
| Shlwapi.lib | Shell lightweight utility functions | Win32, x64 |
| Kernel32.lib | Core Windows API functions | Win32, x64 |
| Psapi.lib | Process Status API | x64 only |

Sources: [pd/pd.vcxproj:135-136](), [pd/pd.vcxproj:156-157](), [pd/pd.vcxproj:174-175](), [pd/pd.vcxproj:197-198](), [pd/pd.vcxproj:237-238]()

## Build Process Flow

The build process follows the standard MSBuild flow:

```mermaid
flowchart TD
    subgraph "Build Process"
        START["Build Start"]
        PROPS["Import Properties"]
        COMPILE["Compile Source Files"]
        LINK["Link Object Files"]
        OUTPUT["Generate Output"]
        END["Build Complete"]
        
        START --> PROPS
        PROPS --> COMPILE
        COMPILE --> LINK
        LINK --> OUTPUT
        OUTPUT --> END
        
        COMPILE --> |"ClCompile Task<br/>PrecompiledHeader"| PCH["Generate/Use PCH"]
        COMPILE --> |"ClCompile Task<br/>Source Files"| OBJ["Generate Object Files"]
        
        LINK --> |"Link Task<br/>AdditionalDependencies"| LIBS["Link Libraries"]
        LINK --> |"Link Task<br/>SubSystem"| SUBSYS["Set Subsystem"]
        
        OUTPUT --> |"OutDir Property"| BIN["Binary Location"]
    end
```

Sources: [pd/pd.vcxproj:35](), [pd/pd.vcxproj:68](), [pd/pd.vcxproj:295]()

## Resource Compilation

The project includes a resource file (`pd.rc`) that contains version information and other resources:

Sources: [pd/pd.vcxproj:292-294]()

## Precompiled Headers

Process Dump uses precompiled headers to improve build times:

- `stdafx.h` - Main precompiled header file
- `stdafx.cpp` - File used to generate the precompiled header

Sources: [pd/pd.vcxproj:255-262](), [pd/pd.vcxproj:282]()

## Build Output Locations

The build system places output files in different directories based on configuration and platform:

| Configuration | Platform | Output Directory |
|---------------|----------|------------------|
| Debug | Win32 | $(SolutionDir)$(Configuration)\ |
| Debug | x64 | $(SolutionDir)$(Platform)\$(Configuration)\ |
| Release | Win32 | $(SolutionDir)$(Platform)\$(Configuration)\ |
| Release | x64 | $(SolutionDir)$(Platform)\$(Configuration)\ |

Sources: [pd/pd.vcxproj:93-95](), [pd/pd.vcxproj:98-101](), [pd/pd.vcxproj:103-106](), [pd/pd.vcxproj:108-111]()

## Building the Project

To build Process Dump, you can use either Visual Studio IDE or MSBuild command-line tools:

1. Using Visual Studio:
   - Open `pd.sln` in Visual Studio
   - Select desired configuration and platform
   - Build using Build menu or F7 key

2. Using MSBuild command-line:
   - Run MSBuild with appropriate parameters:
     ```
     msbuild pd.sln /p:Configuration=Release /p:Platform=x64
     ```

Sources: [pd.sln:1-37](), [pd/pd.vcxproj:1-298]()

## Relationship to CI/CD System

The build system described in this document is used by the CI/CD system (see [CI/CD System](#3)) to automate builds for different platforms and configurations. The GitHub Actions workflows use MSBuild to compile the project according to the settings defined in the project files.

Sources: [pd.sln:1-37](), [pd/pd.vcxproj:1-298]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [pd/export_list.h](pd/export_list.h)
- [pd/module_list.h](pd/module_list.h)
- [pd/pd.vcproj](pd/pd.vcproj)

</details>



This document provides a comprehensive overview of the Process Dump repository organization, file structure, and development workflows. It explains how the codebase is organized, the relationships between key components, and how the build system is configured. For information about the build system configuration details, see [Build System](#7.1).

## Repository Overview

The Process Dump repository is organized as a Visual Studio C++ project with support for both 32-bit and 64-bit Windows platforms. The codebase follows a modular design pattern with clear separation of concerns between different functional components.

```mermaid
graph TD
    subgraph "Repository Structure"
        ROOT["Process-Dump Repository"]
        PD["pd/ (Main Source Directory)"]
        GITHUB[".github/ (CI/CD Workflows)"]
        DOCS["Documentation Files"]
    end

    subgraph "Source Organization"
        CORE["Core Components"]
        PE["PE Analysis"]
        MONITORING["Process Monitoring"]
        UTILS["Utilities"]
    end

    ROOT --> PD
    ROOT --> GITHUB
    ROOT --> DOCS

    PD --> CORE
    PD --> PE
    PD --> MONITORING
    PD --> UTILS

    CORE --> MAIN["pd.cpp (Entry Point)"]
    CORE --> DUMP["dump_process.cpp/.h"]

    PE --> PE_HEADER["pe_header.cpp/.h"]
    PE --> PE_IMPORTS["pe_imports.cpp/.h"]
    PE --> PE_EXPORTS["pe_exports.cpp/.h"]
    PE --> PE_HASH["pe_hash_database.cpp/.h"]

    MONITORING --> MODULE_LIST["module_list.cpp/.h"]
    MONITORING --> EXPORT_LIST["export_list.cpp/.h"]
    MONITORING --> CLOSE_WATCH["close_watcher.cpp/.h"]

    UTILS --> HASH["hash.cpp/.h"]
    UTILS --> STREAM["stream_wrapper.h"]
    UTILS --> DYNARRAY["DynArray.h"]
```

Sources: [pd/pd.vcproj:465-638](), [.gitignore:1-396]()

## Core Components

The Process Dump project consists of several core components that work together to provide process memory analysis and extraction capabilities.

```mermaid
graph LR
    subgraph "Core Components"
        MAIN["pd.cpp (Main Entry Point)"]
        DUMP["dump_process (Memory Analysis)"]
        PE_HEADER["pe_header (PE Structure Analysis)"]
        PE_HASH["pe_hash_database (Clean File Detection)"]
        MODULE["module_list (Module Enumeration)"]
        EXPORT["export_list (Function Exports)"]
    end

    MAIN --> DUMP
    MAIN --> PE_HASH
    
    DUMP --> PE_HEADER
    DUMP --> MODULE
    DUMP --> EXPORT
    
    PE_HEADER --> PE_IMPORTS["pe_imports (Import Table)"]
    PE_HEADER --> PE_EXPORTS["pe_exports (Export Table)"]
    
    MODULE --> EXPORT
    PE_HASH --> PE_HEADER
```

Sources: [pd/pd.vcproj:471-506](), [pd/module_list.h:1-68](), [pd/export_list.h:1-68]()

## File Organization

The project's source files are organized into logical groups based on their functionality. The following table outlines the main source files and their purposes:

| File | Purpose |
|------|---------|
| pd.cpp | Main entry point and command-line interface |
| dump_process.cpp/.h | Core process memory analysis engine |
| pe_header.cpp/.h | PE file structure parsing and analysis |
| pe_hash_database.cpp/.h | Clean file hash database management |
| module_list.cpp/.h | Process module enumeration and tracking |
| export_list.cpp/.h | Function export table management |
| pe_imports.cpp/.h | Import table reconstruction |
| pe_exports.cpp/.h | Export table analysis |
| hash.cpp/.h | Hashing algorithms and utilities |
| simple.cpp/.h | Simple utility functions |
| stream_wrapper.h | Memory access abstraction |
| utils.h | General utility functions |

Sources: [pd/pd.vcproj:471-506](), [pd/pd.vcproj:569-631]()

## Class Relationships

The following diagram illustrates the relationships between the key classes in the Process Dump codebase:

```mermaid
classDiagram
    class dump_process {
        +analyze_process()
        +dump_pe_files()
    }
    
    class pe_header {
        +parse_headers()
        +reconstruct_headers()
    }
    
    class pe_hash_database {
        +check_clean_hash()
        +add_hash()
    }
    
    class module_list {
        +unordered_map _modules
    }
    
    class module {
        +unsigned __int64 start
        +unsigned __int64 size
        +char* full_name
        +char* short_name
    }
    
    class export_list {
        +add_exports()
        +find_export()
        +contains()
    }
    
    class export_entry {
        +char* library_name
        +char* name
        +WORD ord
        +unsigned __int64 rva
        +unsigned __int64 address
    }
    
    dump_process --> pe_header: uses
    dump_process --> pe_hash_database: uses
    dump_process --> module_list: uses
    dump_process --> export_list: uses
    
    module_list "1" *-- "many" module: contains
    export_list "1" *-- "many" export_entry: contains
    
    pe_header --> pe_imports: uses
    pe_header --> pe_exports: uses
```

Sources: [pd/module_list.h:15-67](), [pd/export_list.h:16-67]()

## Build Configurations

The project supports multiple build configurations for both 32-bit and 64-bit Windows platforms. The build system is configured to produce executables for different target architectures and build types.

```mermaid
graph TD
    subgraph "Build Configurations"
        VS["Visual Studio Solution (pd.sln)"]
        VCPROJ["Project File (pd.vcproj)"]
    end
    
    subgraph "Platform Targets"
        WIN32["Win32 (32-bit)"]
        X64["x64 (64-bit)"]
    end
    
    subgraph "Build Types"
        DEBUG["Debug"]
        RELEASE["Release"]
    end
    
    VS --> VCPROJ
    VCPROJ --> WIN32
    VCPROJ --> X64
    
    WIN32 --> DEBUG_32["Debug|Win32"]
    WIN32 --> RELEASE_32["Release|Win32"]
    
    X64 --> DEBUG_64["Debug|x64"]
    X64 --> RELEASE_64["Release|x64"]
    
    DEBUG_32 --> PD32_DEBUG["pd32.exe (Debug)"]
    RELEASE_32 --> PD32_RELEASE["pd32.exe (Release)"]
    
    DEBUG_64 --> PD64_DEBUG["pd64.exe (Debug)"]
    RELEASE_64 --> PD64_RELEASE["pd64.exe (Release)"]
```

Sources: [pd/pd.vcproj:11-461]()

## Development Workflow

The Process Dump project follows a standard development workflow with source control management through Git and automated builds through GitHub Actions. The repository includes configuration for CI/CD pipelines that automate the build and release process.

```mermaid
flowchart TD
    subgraph "Development Workflow"
        CODE["Code Changes"]
        COMMIT["Commit to Repository"]
        PUSH["Push to GitHub"]
    end
    
    subgraph "CI/CD Pipeline"
        BUILD["Automated Build"]
        TEST["Testing"]
        RELEASE["Release Creation"]
    end
    
    subgraph "Release Types"
        DEV["Development Release"]
        VERSION["Versioned Release"]
        COMMIT_REL["Commit-specific Release"]
    end
    
    CODE --> COMMIT
    COMMIT --> PUSH
    
    PUSH --> BUILD
    BUILD --> TEST
    TEST --> RELEASE
    
    RELEASE --> DEV
    RELEASE --> VERSION
    RELEASE --> COMMIT_REL
```

Sources: [.gitignore:1-396]()

## File Structure

The repository follows a standard Visual Studio project structure with source files organized in the main project directory. The following diagram illustrates the file structure of the repository:

```mermaid
graph TD
    subgraph "Repository Root"
        ROOT["Process-Dump/"]
    end
    
    subgraph "Main Project"
        PD["pd/"]
    end
    
    subgraph "Source Files"
        CPP["*.cpp Files"]
    end
    
    subgraph "Header Files"
        H["*.h Files"]
    end
    
    subgraph "Build Files"
        SLN["pd.sln"]
        VCPROJ["pd.vcproj"]
    end
    
    subgraph "CI/CD Configuration"
        GITHUB[".github/"]
        WORKFLOWS["workflows/"]
    end
    
    ROOT --> PD
    ROOT --> GITHUB
    
    PD --> CPP
    PD --> H
    PD --> SLN
    PD --> VCPROJ
    
    GITHUB --> WORKFLOWS
    
    CPP --> PD_CPP["pd.cpp"]
    CPP --> DUMP_CPP["dump_process.cpp"]
    CPP --> PE_HEADER_CPP["pe_header.cpp"]
    CPP --> MODULE_CPP["module_list.cpp"]
    CPP --> EXPORT_CPP["export_list.cpp"]
    CPP --> HASH_CPP["hash.cpp"]
    CPP --> SIMPLE_CPP["simple.cpp"]
    
    H --> DUMP_H["dump_process.h"]
    H --> PE_HEADER_H["pe_header.h"]
    H --> MODULE_H["module_list.h"]
    H --> EXPORT_H["export_list.h"]
    H --> HASH_H["hash.h"]
    H --> SIMPLE_H["simple.h"]
    H --> STREAM_H["stream_wrapper.h"]
    H --> UTILS_H["utils.h"]
```

Sources: [pd/pd.vcproj:465-638](), [.gitignore:1-396]()

## License and Documentation

The Process Dump project is released under the MIT License, which allows for free use, modification, and distribution of the software. The repository includes documentation files that provide information about the project's usage and functionality.

Sources: [LICENSE:1-23]()

## Conclusion

The Process Dump repository is organized as a well-structured Visual Studio C++ project with clear separation of concerns between different functional components. The codebase follows a modular design pattern that makes it easy to understand and maintain. The build system supports multiple configurations for different target architectures, and the CI/CD pipeline automates the build and release process.

For more detailed information about specific components, refer to the following wiki pages:
- [Core Application](#4) for details about the main application functionality
- [PE Analysis Engine](#5) for information about PE file analysis capabilities
- [Advanced Process Monitoring](#6) for details about process monitoring features
- [Build System](#7.1) for information about the build system configuration

---

# Page: Technical Reference

# Technical Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pd/utils.h](pd/utils.h)

</details>



This document provides a comprehensive technical reference for the Process Dump tool, focusing on low-level implementation details, utility functions, data structures, and internal mechanisms. This reference is intended for advanced users, developers, and contributors who need to understand the inner workings of the codebase.

For information about using Process Dump, see [Getting Started](#2). For details on the core application architecture, see [Core Application](#4).

## Memory Access Utilities

Process Dump includes a set of utility functions for safely reading from and writing to process memory. These functions handle the complexities of cross-process memory operations and provide error checking.

### Memory Read Functions

The codebase provides several overloaded `read_memory` functions for reading different data types from a target process:

- `read_memory` for 64-bit integers [utils.h:21-25]()
- `read_memory` for 32-bit integers [utils.h:27-31]()
- `read_memory` for pointer values [utils.h:33-37]()
- `read_memory` for DWORD values [utils.h:39-43]()

Each function follows the same pattern:
1. Takes a process handle, memory address, and pointer to store the result
2. Uses Windows API `ReadProcessMemory` to access the target process memory
3. Verifies both the success of the operation and that the correct number of bytes were read
4. Returns a boolean indicating success or failure

### Memory Write Functions

Similarly, the codebase includes overloaded `write_memory` functions for writing to process memory:

- `write_memory` for 64-bit integers [utils.h:9-13]()
- `write_memory` for 32-bit integers [utils.h:15-19]()

These functions follow the same pattern as the read functions but use `WriteProcessMemory` to modify the target process memory.

### Buffer Validation

The `test_read` function [utils.h:3-6]() provides a safety mechanism to validate memory access within a buffer, ensuring that read operations don't exceed buffer boundaries.

```mermaid
graph TD
    subgraph "Memory Access Utilities"
        READ64["read_memory(HANDLE, uint64, uint64*)"]
        READ32["read_memory(HANDLE, uint64, uint32*)"]
        READPTR["read_memory(HANDLE, uint64, void**)"]
        READDWORD["read_memory(HANDLE, uint64, DWORD*)"]
        WRITE64["write_memory(HANDLE, uint64, uint64)"]
        WRITE32["write_memory(HANDLE, uint64, uint32)"]
        TESTREAD["test_read(buffer, length, read_ptr, read_length)"]
    end

    subgraph "Windows API"
        RPM["ReadProcessMemory()"]
        WPM["WriteProcessMemory()"]
    end

    READ64 --> RPM
    READ32 --> RPM
    READPTR --> RPM
    READDWORD --> RPM
    WRITE64 --> WPM
    WRITE32 --> WPM
    
    TESTREAD --> |"Validates buffer boundaries"| SAFE[("Safe Memory Access")]
```

Sources: [pd/utils.h]()

## Memory Stream Abstraction

Process Dump uses a stream abstraction to simplify memory access operations across different contexts. This abstraction provides a consistent interface for reading memory regardless of whether it's from the current process or a target process.

### Stream Wrapper

The `stream_wrapper` class encapsulates memory access operations, providing methods for:
- Reading bytes from a memory location
- Seeking to specific positions in memory
- Validating memory access boundaries
- Handling both in-process and cross-process memory operations

```mermaid
classDiagram
    class "stream_wrapper" {
        +HANDLE process_handle
        +unsigned char* buffer
        +SIZE_T buffer_size
        +unsigned char* current_position
        +bool Read(void* buffer, SIZE_T bytes_to_read)
        +bool Seek(SIZE_T position)
        +bool SeekRelative(int64_t offset)
        +SIZE_T Tell()
        +bool IsValid()
    }
```

## PE File Analysis Components

Process Dump includes sophisticated components for analyzing and manipulating Portable Executable (PE) files. These components work together to extract, parse, and reconstruct PE files from process memory.

```mermaid
graph TD
    subgraph "PE Analysis System"
        PE_HEADER["pe_header"]
        MODULE_LIST["module_list"]
        EXPORT_LIST["export_list"]
        STREAM["stream_wrapper"]
        HASH_DB["pe_hash_database"]
    end

    subgraph "Memory Operations"
        READ_MEM["Memory Read Functions"]
        WRITE_MEM["Memory Write Functions"]
        VALIDATE["Buffer Validation"]
    end

    PE_HEADER --> STREAM
    MODULE_LIST --> PE_HEADER
    EXPORT_LIST --> PE_HEADER
    EXPORT_LIST --> MODULE_LIST
    
    STREAM --> READ_MEM
    STREAM --> WRITE_MEM
    STREAM --> VALIDATE
    
    PE_HEADER --> HASH_DB
```

## Data Structures

### PE Header Structures

Process Dump uses several data structures to represent and manipulate PE file headers:

```mermaid
classDiagram
    class "IMAGE_DOS_HEADER" {
        +WORD e_magic
        +WORD e_cblp
        +WORD e_cp
        +WORD e_crlc
        +WORD e_cparhdr
        +WORD e_minalloc
        +WORD e_maxalloc
        +WORD e_ss
        +WORD e_sp
        +WORD e_csum
        +WORD e_ip
        +WORD e_cs
        +WORD e_lfarlc
        +WORD e_ovno
        +WORD e_res[4]
        +WORD e_oemid
        +WORD e_oeminfo
        +WORD e_res2[10]
        +LONG e_lfanew
    }
    
    class "IMAGE_NT_HEADERS" {
        +DWORD Signature
        +IMAGE_FILE_HEADER FileHeader
        +IMAGE_OPTIONAL_HEADER OptionalHeader
    }
    
    class "IMAGE_SECTION_HEADER" {
        +BYTE Name[8]
        +union Physical/VirtualSize
        +DWORD VirtualAddress
        +DWORD SizeOfRawData
        +DWORD PointerToRawData
        +DWORD PointerToRelocations
        +DWORD PointerToLinenumbers
        +WORD NumberOfRelocations
        +WORD NumberOfLinenumbers
        +DWORD Characteristics
    }
    
    IMAGE_DOS_HEADER --> IMAGE_NT_HEADERS
    IMAGE_NT_HEADERS --> IMAGE_SECTION_HEADER
```

### Hash Database Structures

The hash database system uses specialized data structures to efficiently store and compare file hashes:

```mermaid
classDiagram
    class "pe_hash_database" {
        +std::unordered_map<std::string, bool> hashes
        +bool LoadFromFile(std::string filename)
        +bool IsHashInDatabase(std::string hash)
        +void AddHash(std::string hash)
        +void SaveToFile(std::string filename)
    }
```

## Process Monitoring Structures

For process termination monitoring, Process Dump uses several specialized data structures:

```mermaid
classDiagram
    class "close_watcher" {
        +std::vector<DWORD> process_ids
        +std::mutex processes_mutex
        +std::thread monitor_thread
        +bool running
        +void MonitorProcesses()
        +void AddProcess(DWORD pid)
        +void RemoveProcess(DWORD pid)
    }
    
    class "terminate_monitor_hook" {
        +HANDLE process_handle
        +void* hook_address
        +bool InstallHook()
        +bool RemoveHook()
        +static DWORD WINAPI HookThreadProc(LPVOID param)
    }
    
    close_watcher --> terminate_monitor_hook
```

## Configuration and Resource Structures

Process Dump uses several structures to manage configuration and resources:

```mermaid
classDiagram
    class "pd_options" {
        +bool system_wide
        +bool close_monitor
        +std::string process_name
        +DWORD process_id
        +std::string output_dir
        +bool verbose
        +bool quiet
        +bool ParseCommandLine(int argc, char* argv[])
    }
```

## Technical Implementation Details

### Process Memory Access

Process Dump uses a combination of Windows API functions to access and manipulate process memory:

1. `OpenProcess` - Obtains a handle to the target process
2. `ReadProcessMemory` - Reads data from the target process memory
3. `WriteProcessMemory` - Writes data to the target process memory
4. `VirtualQueryEx` - Retrieves information about memory regions in the target process
5. `CreateToolhelp32Snapshot` - Creates a snapshot of processes and modules for enumeration

### PE File Reconstruction

The PE file reconstruction process involves several technical steps:

1. Identifying valid PE headers in process memory
2. Reconstructing section headers and import tables
3. Fixing relocations and entry points
4. Generating valid PE files from memory dumps

### Hook Installation

For process termination monitoring, Process Dump uses a sophisticated hook installation technique:

1. Allocating memory in the target process
2. Writing hook code to the allocated memory
3. Modifying function pointers to redirect execution to the hook
4. Creating a remote thread to execute initialization code

## Error Handling and Logging

Process Dump implements robust error handling and logging mechanisms:

1. Function return values indicate success or failure
2. Detailed error messages are logged to the console or log file
3. Verbose mode provides additional debugging information
4. Error codes and descriptions help diagnose issues

## Performance Considerations

Several performance optimizations are implemented in Process Dump:

1. Multi-threaded processing for system-wide scans
2. Efficient memory access patterns to minimize overhead
3. Hash-based filtering to quickly identify known files
4. Optimized PE parsing to handle large memory regions

## Compatibility Considerations

Process Dump is designed to work across different Windows versions and architectures:

1. 32-bit and 64-bit process support
2. Cross-architecture dumping (32-bit to 64-bit and vice versa)
3. Windows version detection and adaptation
4. Special handling for protected processes

## Security Considerations

Process Dump implements several security measures:

1. Validation of memory access to prevent crashes
2. Proper handling of process privileges
3. Safe string handling to prevent buffer overflows
4. Clean error recovery to prevent resource leaks

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pd/close_watcher.h](pd/close_watcher.h)
- [pd/dirent.h](pd/dirent.h)
- [pd/hash.cpp](pd/hash.cpp)
- [pd/hash.h](pd/hash.h)
- [pd/utils.h](pd/utils.h)

</details>



This page documents the utility functions used throughout the Process Dump codebase. These are helper functions that provide common functionality for memory operations, file handling, and hashing operations. For information about the core data structures used in the application, see [Data Structures](#8.2).

## Memory Utility Functions

The Process Dump tool includes several utility functions for reading from and writing to process memory. These functions provide a consistent interface for memory operations with error checking.

### Memory Read/Write Operations

The `utils.h` header defines several overloaded functions for reading and writing memory in target processes:

| Function | Purpose | Return Value |
|----------|---------|--------------|
| `read_memory` | Reads a value from a process's memory | Boolean indicating success |
| `write_memory` | Writes a value to a process's memory | Boolean indicating success |
| `test_read` | Tests if a memory read operation would be valid | Boolean indicating if read is valid |

These functions handle different data types including:
- 64-bit unsigned integers
- 32-bit unsigned integers
- DWORD values
- Pointer values

```mermaid
graph TD
    subgraph "Memory Utility Functions"
        READ["read_memory()"]
        WRITE["write_memory()"]
        TEST["test_read()"]
    end
    
    subgraph "Data Types Supported"
        UINT64["unsigned __int64"]
        UINT32["unsigned __int32"]
        DWORD["DWORD"]
        PTR["void**"]
    end
    
    subgraph "Windows API"
        RPM["ReadProcessMemory"]
        WPM["WriteProcessMemory"]
    end
    
    READ --> RPM
    WRITE --> WPM
    
    UINT64 --> READ
    UINT32 --> READ
    DWORD --> READ
    PTR --> READ
    
    UINT64 --> WRITE
    UINT32 --> WRITE
```

Sources: [pd/utils.h:9-43]()

## Hashing Functions

Process Dump includes CRC32 hashing functionality used for identifying and comparing files. These functions are primarily used by the hash database system for clean file detection.

### CRC32 Implementation

The CRC32 implementation follows the ANSI X3.66 standard and is used for generating checksums of memory regions and files.

| Function | Purpose |
|----------|---------|
| `updateCRC32` | Updates a CRC32 value with a single byte |
| `crc32buf` | Calculates the CRC32 hash of a buffer |
| `UPDC32` | Macro for CRC32 calculation (single byte) |

```mermaid
graph LR
    subgraph "CRC32 Hash Functions"
        CRC32BUF["crc32buf()"]
        UPDATECRC["updateCRC32()"]
        UPDC32["UPDC32 macro"]
    end
    
    subgraph "Hash Database System"
        HASH_DB["pe_hash_database"]
        CLEAN_CHECK["Clean File Detection"]
    end
    
    CRC32BUF --> HASH_DB
    UPDATECRC --> UPDC32
    CRC32BUF --> UPDC32
    
    HASH_DB --> CLEAN_CHECK
```

Sources: [pd/hash.h:72-74](), [pd/hash.cpp:116-134]()

## File System Utilities

Process Dump includes a portable directory handling implementation based on the dirent interface, which provides cross-platform directory traversal capabilities.

### Directory Operations

The dirent implementation provides functions for directory traversal that work consistently on Windows:

| Function | Purpose |
|----------|---------|
| `opendir` | Opens a directory for reading |
| `readdir` | Reads the next directory entry |
| `closedir` | Closes a directory handle |
| `rewinddir` | Resets directory reading to the beginning |

```mermaid
flowchart TD
    subgraph "Directory Operations"
        OPENDIR["opendir()"]
        READDIR["readdir()"]
        CLOSEDIR["closedir()"]
        REWINDDIR["rewinddir()"]
    end
    
    subgraph "Data Structures"
        DIR["DIR structure"]
        DIRENT["dirent structure"]
        WDIR["_WDIR structure"]
    end
    
    subgraph "Windows API"
        FIND_FIRST["FindFirstFileExW"]
        FIND_NEXT["FindNextFileW"]
        FIND_CLOSE["FindClose"]
    end
    
    OPENDIR --> DIR
    OPENDIR --> WDIR
    READDIR --> DIRENT
    READDIR --> FIND_NEXT
    
    DIR --> WDIR
    WDIR --> FIND_FIRST
    WDIR --> FIND_NEXT
    WDIR --> FIND_CLOSE
    
    CLOSEDIR --> DIR
    REWINDDIR --> DIR
```

Sources: [pd/dirent.h:292-295](), [pd/dirent.h:252-255]()

## Integration with Process Dump Components

The utility functions are used throughout the Process Dump codebase to support various operations. The diagram below shows how these utilities integrate with other components.

```mermaid
graph TD
    subgraph "Utility Functions"
        MEM_UTILS["Memory Utilities"]
        HASH_UTILS["Hash Functions"]
        FS_UTILS["File System Utilities"]
    end
    
    subgraph "Core Components"
        DUMP_PROC["dump_process"]
        PE_HEADER["pe_header"]
        HASH_DB["pe_hash_database"]
        CLOSE_WATCH["close_watcher"]
    end
    
    MEM_UTILS --> DUMP_PROC
    MEM_UTILS --> PE_HEADER
    
    HASH_UTILS --> HASH_DB
    HASH_UTILS --> DUMP_PROC
    
    FS_UTILS --> HASH_DB
    FS_UTILS --> CLOSE_WATCH
    
    DUMP_PROC --> PE_HEADER
    HASH_DB --> DUMP_PROC
    CLOSE_WATCH --> DUMP_PROC
```

Sources: [pd/utils.h:3-43](), [pd/hash.h:72-74](), [pd/close_watcher.h:8-26]()

## Memory Testing Utility

The `test_read` function provides a safe way to check if a memory read operation would be valid before attempting it. This is particularly useful when scanning process memory that may contain invalid regions.

```mermaid
sequenceDiagram
    participant "Process Dumper" as PD
    participant "test_read()" as TR
    participant "Memory Region" as MEM
    
    PD->>TR: Check if read is valid
    TR->>MEM: Verify pointer range
    alt Valid memory range
        TR-->>PD: Return true
        PD->>MEM: Perform actual read
    else Invalid memory range
        TR-->>PD: Return false
        PD->>PD: Skip read operation
    end
```

Sources: [pd/utils.h:3-6]()

## Process Memory Access Functions

The memory utility functions provide a consistent interface for accessing process memory with proper error handling. These functions are critical for the core functionality of Process Dump.

| Function | Parameters | Description |
|----------|------------|-------------|
| `read_memory` | `HANDLE ph, unsigned __int64 address, T* value` | Reads a value of type T from process memory |
| `write_memory` | `HANDLE ph, unsigned __int64 address, T value` | Writes a value of type T to process memory |
| `test_read` | `unsigned char* buffer, SIZE_T length, unsigned char* read_ptr, SIZE_T read_length` | Tests if a read operation would be valid |

These functions are implemented as template-like overloads for different data types, providing type safety while maintaining a consistent interface.

Sources: [pd/utils.h:9-43]()

## CRC32 Hash Implementation Details

The CRC32 implementation in Process Dump follows the standard ANSI X3.66 CRC checksum algorithm. This is used for generating file signatures that can be compared against the clean hash database.

The implementation uses a pre-computed lookup table (`crc_32_tab`) to optimize the CRC calculation. The algorithm processes data in byte-sized chunks, updating the CRC value for each byte.

Key characteristics of the implementation:
- Uses polynomial 0xedb88320
- Processes data in byte-sized chunks
- Optimized with a 256-entry lookup table
- Returns the complement of the final CRC value

Sources: [pd/hash.cpp:68-112](), [pd/hash.cpp:116-134]()

---

# Page: Data Structures

# Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pd/DynArray.h](pd/DynArray.h)
- [pd/ReadMe.txt](pd/ReadMe.txt)
- [pd/stream_wrapper.h](pd/stream_wrapper.h)

</details>



This page documents the key data structures used in Process Dump for handling memory streams, file access, and dynamic arrays. These structures provide the foundation for the tool's ability to read from both files and process memory in a consistent manner.

For information about the PE analysis engine that uses these data structures, see [PE Analysis Engine](#5).

## Core Stream Abstraction

Process Dump uses a stream abstraction layer to provide a unified interface for reading data from different sources. This allows the tool to handle both file-based PE files and in-memory PE modules with the same code.

```mermaid
classDiagram
    class "stream_wrapper" {
        <<abstract>>
        +bool file_alignment
        +virtual SIZE_T block_size(long offset)
        +virtual bool read(long offset, SIZE_T size, unsigned char* output, SIZE_T* out_read)
        +virtual SIZE_T get_short_name(char* out_name, SIZE_T out_name_size)
        +virtual SIZE_T get_long_name(char* out_name, SIZE_T out_name_size)
        +virtual SIZE_T get_location(char* out_name, SIZE_T out_name_size)
        +virtual __int64 get_address()
        +virtual __int64 estimate_section_size(long offset)
        +virtual DWORD get_region_characteristics(long offset)
        +virtual void update_base(__int64 rva)
    }
    
    class "file_stream" {
        -char* _filename
        -bool opened
        -FILE* fh
        +file_stream(char* filename)
        +~file_stream()
    }
    
    class "process_stream" {
        -bool opened
        -HANDLE ph
        -char* _long_name
        -char* _short_name
        +void* base
        +process_stream(HANDLE ph, void* base)
        +process_stream(HANDLE ph, void* base, module_list* modules)
        +process_stream(DWORD pid, module_list* modules)
        +process_stream(DWORD pid, void* base, module_list* modules)
        +~process_stream()
    }
    
    "stream_wrapper" <|-- "file_stream"
    "stream_wrapper" <|-- "process_stream"
```

Sources: [pd/stream_wrapper.h:10-25](), [pd/stream_wrapper.h:28-145](), [pd/stream_wrapper.h:149-526]()

### Stream Wrapper Interface

The `stream_wrapper` abstract class defines a common interface for accessing data from different sources. It provides methods for:

- Reading data blocks from a specific offset
- Getting information about the data source (name, location)
- Determining memory characteristics (executable, readable, writable)
- Estimating section sizes
- Updating base addresses for relocations

This abstraction allows the PE analysis engine to work with both files and process memory without needing to know the specific details of each source.

Sources: [pd/stream_wrapper.h:10-25]()

### File Stream Implementation

The `file_stream` class implements the `stream_wrapper` interface for reading from files on disk. Key features include:

- Opening and reading from a file using standard C file I/O
- Tracking file names (both short and full paths)
- Providing file-specific implementations of the stream interface methods
- Managing file handles and cleanup

Sources: [pd/stream_wrapper.h:28-145]()

### Process Stream Implementation

The `process_stream` class implements the `stream_wrapper` interface for reading from process memory. Key features include:

- Opening processes by PID or using existing process handles
- Reading memory regions while respecting memory protection
- Handling memory characteristics (executable, readable, writable)
- Skipping inaccessible memory regions (PAGE_NOACCESS, PAGE_GUARD)
- Supporting both 32-bit and 64-bit processes

The process stream implementation is more complex than the file stream as it needs to handle memory regions with different protection attributes and deal with potentially fragmented memory layouts.

Sources: [pd/stream_wrapper.h:149-526]()

## Memory Access Flow

The following diagram illustrates how the stream abstraction is used to access different types of data sources:

```mermaid
flowchart TD
    subgraph "PE Analysis Engine"
        PE["pe_header"]
    end
    
    subgraph "Stream Abstraction"
        SW["stream_wrapper"]
        FS["file_stream"]
        PS["process_stream"]
    end
    
    subgraph "Data Sources"
        FILE["File on Disk"]
        PROC["Process Memory"]
    end
    
    PE -->|"Uses"| SW
    SW <|--|"Implemented by"| FS
    SW <|--|"Implemented by"| PS
    FS -->|"Reads from"| FILE
    PS -->|"Reads from"| PROC
    PS -->|"Uses"| VQE["VirtualQueryEx()"]
    PS -->|"Uses"| RPM["ReadProcessMemory()"]
    VQE -->|"Queries"| PROC
    RPM -->|"Reads"| PROC
```

Sources: [pd/stream_wrapper.h:10-526]()

## Process Memory Reading Strategy

The process stream implementation uses a sophisticated approach to read process memory that may contain inaccessible regions:

1. For each read request, it queries memory information using `VirtualQueryEx`
2. It reads accessible memory regions (MEM_COMMIT without PAGE_NOACCESS or PAGE_GUARD)
3. It skips over inaccessible regions, leaving those parts of the output buffer untouched
4. It continues reading subsequent memory regions until the entire requested size is processed

This approach allows Process Dump to handle complex memory layouts with mixed protection attributes, which is common when analyzing malware or packed executables.

```mermaid
sequenceDiagram
    participant "PE Analysis" as PE
    participant "process_stream" as PS
    participant "Target Process" as TP
    
    PE->>PS: read(offset, size, buffer, &out_read)
    activate PS
    
    loop Until all requested bytes are processed
        PS->>TP: VirtualQueryEx(base+offset+already_read)
        TP-->>PS: Memory region information
        
        alt Region is accessible (MEM_COMMIT without PAGE_NOACCESS/PAGE_GUARD)
            PS->>TP: ReadProcessMemory(start_address, buffer+already_read, size)
            TP-->>PS: Memory content
            PS->>PS: Update already_read and out_read
        else Region is inaccessible
            PS->>PS: Skip region (update already_read only)
        end
    end
    
    PS-->>PE: Return success/failure
    deactivate PS
```

Sources: [pd/stream_wrapper.h:409-510]()

## Dynamic Array Implementation

Process Dump includes a template-based dynamic array implementation for managing variable-sized collections of data:

```mermaid
classDiagram
    class "DynArray~el~" {
        -el* array
        -unsigned int size
        -unsigned int realsize
        -const static int dyn_array_step
        -const static int dyn_array_mult
        +DynArray()
        +DynArray(const DynArray &a)
        +~DynArray()
        +DynArray& operator=(const DynArray &a)
        +el& operator[](unsigned int index)
        +void Add(const el &item)
        +unsigned int GetSize()
        +void SetSize(unsigned int newsize)
        +void Clear()
        +void Delete(unsigned int pos)
        +void* getptr()
    }
```

The `DynArray<el>` template class provides:

- Dynamic resizing with a growth strategy (initial size of 128 elements, doubling when needed)
- Standard array operations (indexing, adding, deleting)
- Memory management with automatic allocation and deallocation
- Copy construction and assignment
- Exception handling for memory allocation failures

This data structure is used throughout Process Dump to manage collections of various types, providing efficient memory usage and automatic resizing as needed.

Sources: [pd/DynArray.h:11-179]()

## Data Structure Relationships

The following diagram shows how these data structures relate to each other and to other components in the Process Dump system:

```mermaid
graph TD
    subgraph "Core Data Structures"
        SW["stream_wrapper"]
        FS["file_stream"]
        PS["process_stream"]
        DA["DynArray~T~"]
    end
    
    subgraph "PE Analysis"
        PE["pe_header"]
        ML["module_list"]
        EL["export_list"]
    end
    
    subgraph "Process Monitoring"
        CW["close_watcher"]
        TMH["terminate_monitor_hook"]
    end
    
    subgraph "Main Application"
        MAIN["pd.cpp (main)"]
        DP["dump_process"]
    end
    
    SW <|-- FS
    SW <|-- PS
    
    PE -->|"Uses"| SW
    ML -->|"Used by"| PS
    PS -->|"References"| ML
    
    DP -->|"Creates"| PE
    DP -->|"Creates"| FS
    DP -->|"Creates"| PS
    
    PE -->|"Uses"| DA
    ML -->|"Uses"| DA
    EL -->|"Uses"| DA
    
    MAIN -->|"Invokes"| DP
    MAIN -->|"May create"| CW
    CW -->|"Uses"| TMH
    CW -->|"May invoke"| DP
```

Sources: [pd/stream_wrapper.h:10-526](), [pd/DynArray.h:11-179]()

## Memory Management Considerations

The data structures in Process Dump follow specific memory management patterns:

| Data Structure | Allocation Strategy | Cleanup Approach | Growth Strategy |
|----------------|---------------------|------------------|-----------------|
| `file_stream`  | Heap allocation for filename | Explicit cleanup in destructor | N/A (fixed size) |
| `process_stream` | Heap allocation for names | Explicit cleanup in destructor | N/A (fixed size) |
| `DynArray<T>`  | Initial allocation of 128 elements | Automatic cleanup in destructor | Doubles size when full |

These strategies ensure efficient memory usage while preventing memory leaks. The explicit cleanup in destructors is particularly important for the stream implementations, as they manage resources that need to be properly released.

Sources: [pd/stream_wrapper.h:138-144](), [pd/stream_wrapper.h:512-525](), [pd/DynArray.h:56-64](), [pd/DynArray.h:164-179]()

## Usage Patterns

These data structures are typically used in the following patterns:

1. The main application creates appropriate stream objects based on user input (file path or process ID)
2. These stream objects are passed to the PE analysis engine
3. The PE engine uses the stream abstraction to read data without knowing the source
4. Dynamic arrays are used throughout to manage collections of data (modules, exports, etc.)

This approach allows for a clean separation of concerns and makes the code more maintainable and extensible.

Sources: [pd/stream_wrapper.h:10-526](), [pd/DynArray.h:11-179]()

---

# Page: Resources and Configuration

# Resources and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pd/pd.h](pd/pd.h)
- [pd/pd.rc](pd/pd.rc)
- [pd/resource.h](pd/resource.h)

</details>



This document details the resource files and configuration settings used in the Process Dump application. It covers version information, application metadata, and resource definitions that control how the application presents itself to the operating system and users.

For information about the core application functionality, see [Core Application](#4), and for build system details, see [Build System](#7.1).

## Version Information Resources

Process Dump uses standard Windows resource files to define version information, application metadata, and other resources. These resources are compiled into the final executable and provide important information to the Windows operating system.

### Version Resource Structure

The version information is defined in the resource script file and follows the standard Windows version resource format.

```mermaid
graph TD
    VS["VS_VERSION_INFO"]
    FILEVERSION["FILEVERSION 2.2.0.0"]
    PRODUCTVERSION["PRODUCTVERSION 2.2.0.0"]
    FILEFLAGS["FILEFLAGS (Debug/Release)"]
    FILEOS["FILEOS (Windows)"]
    FILETYPE["FILETYPE (Application)"]
    
    STRING_BLOCK["StringFileInfo Block"]
    LANG_BLOCK["Language Block (English)"]
    
    COMPANY["CompanyName"]
    DESCRIPTION["FileDescription"]
    FILE_VER["FileVersion"]
    INTERNAL["InternalName"]
    COPYRIGHT["LegalCopyright"]
    ORIGINAL["OriginalFilename"]
    PRODUCT["ProductName"]
    PRODUCT_VER["ProductVersion"]
    
    VAR_BLOCK["VarFileInfo Block"]
    TRANSLATION["Translation (Language/Charset)"]
    
    VS --> FILEVERSION
    VS --> PRODUCTVERSION
    VS --> FILEFLAGS
    VS --> FILEOS
    VS --> FILETYPE
    VS --> STRING_BLOCK
    VS --> VAR_BLOCK
    
    STRING_BLOCK --> LANG_BLOCK
    LANG_BLOCK --> COMPANY
    LANG_BLOCK --> DESCRIPTION
    LANG_BLOCK --> FILE_VER
    LANG_BLOCK --> INTERNAL
    LANG_BLOCK --> COPYRIGHT
    LANG_BLOCK --> ORIGINAL
    LANG_BLOCK --> PRODUCT
    LANG_BLOCK --> PRODUCT_VER
    
    VAR_BLOCK --> TRANSLATION
```

Sources: [pd/pd.rc:53-84]()

### Current Version Information

The current version information for Process Dump is defined in the resource script file. The table below shows the key version metadata:

| Resource Key | Value |
|-------------|-------|
| FileVersion | 2.2.0.0 |
| ProductVersion | 2.2.0.0 |
| CompanyName | Geoff McDonald |
| FileDescription | Process Dump. https://github.com/glmcdona/Process-Dump |
| InternalName | pd.exe |
| LegalCopyright | Copyright (C) 2022 |
| OriginalFilename | pd.exe |
| ProductName | Process Dump |

Sources: [pd/pd.rc:69-77]()

## Resource File Structure

The Process Dump application uses a standard Windows resource script (.rc) file to define its resources. The resource script is processed by the resource compiler during the build process to generate a binary resource file that is linked into the final executable.

```mermaid
graph LR
    RC["pd.rc<br>Resource Script"]
    RESOURCE_H["resource.h<br>Resource Definitions"]
    WINRES_H["winres.h<br>Windows Resource Definitions"]
    
    RC_COMPILER["Resource Compiler"]
    RES["Compiled Resources<br>.res file"]
    LINKER["Linker"]
    EXE["pd.exe<br>Final Executable"]
    
    RC --> RC_COMPILER
    RESOURCE_H --> RC
    WINRES_H --> RC
    
    RC_COMPILER --> RES
    RES --> LINKER
    LINKER --> EXE
```

Sources: [pd/pd.rc:1-14](), [pd/resource.h:1-14]()

### Resource Header File

The `resource.h` file contains definitions for resource identifiers used in the application. This is a standard Visual C++ generated include file that defines symbolic constants for resources.

Currently, the resource header file contains only default values for new objects, as the application does not define custom resources beyond the version information:

```
#define _APS_NEXT_RESOURCE_VALUE        101
#define _APS_NEXT_COMMAND_VALUE         40001
#define _APS_NEXT_CONTROL_VALUE         1001
#define _APS_NEXT_SYMED_VALUE           101
```

Sources: [pd/resource.h:7-13]()

## Resource Compilation Process

The resource compilation process is integrated into the overall build system for Process Dump. The following diagram illustrates how resources are compiled and linked into the final executable:

```mermaid
flowchart TD
    subgraph "Resource Definition Files"
        RC["pd.rc<br>Main Resource Script"]
        RH["resource.h<br>Resource Identifiers"]
        WR["winres.h<br>Windows Resource Definitions"]
    end
    
    subgraph "Build Process"
        RC_COMP["Resource Compiler<br>(rc.exe)"]
        RES["Compiled Resources<br>(.res file)"]
        MSB["MSBuild<br>Visual Studio Build System"]
        OBJ["Object Files<br>(.obj files)"]
        LINK["Linker<br>(link.exe)"]
    end
    
    subgraph "Final Output"
        PD["pd.exe<br>Process Dump Executable"]
        VER["Version Information<br>Embedded in Executable"]
    end
    
    RC --> RC_COMP
    RH --> RC
    WR --> RC
    
    RC_COMP --> RES
    RES --> LINK
    
    MSB --> OBJ
    OBJ --> LINK
    
    LINK --> PD
    PD --> VER
```

Sources: [pd/pd.rc:1-14](), [pd/resource.h:1-14]()

## Version Information Usage

The version information embedded in the Process Dump executable serves several important purposes:

1. **Operating System Integration**: Windows uses this information to display details about the application in File Explorer, Task Manager, and other system utilities.

2. **Application Identification**: The version information uniquely identifies the application and its version, which is useful for troubleshooting and support.

3. **Update Management**: The version number allows users and automated systems to determine if they have the latest version of the application.

### Accessing Version Information

Users can access the version information for Process Dump through several methods:

1. **File Properties**: Right-clicking on pd.exe in File Explorer and selecting Properties will display the version information in the Details tab.

2. **Command Line**: The version information can be displayed using Windows system tools like `sigcheck` from Sysinternals.

3. **Programmatic Access**: Applications can access the version information using Windows API functions like `GetFileVersionInfo()`.

## Configuration Files

Process Dump does not use external configuration files for its operation. All configuration is done through command-line parameters at runtime. This design choice simplifies deployment and usage, as there are no external dependencies beyond the executable itself.

For information about command-line options and usage, see [Getting Started](#2).

Sources: [pd/pd.rc:1-100]()

## Resource Localization

The current version of Process Dump includes resources for English (United States) only. The language and character set are defined in the resource script:

```
LANGUAGE LANG_ENGLISH, SUBLANG_ENGLISH_US
#pragma code_page(1252)
```

And in the VarFileInfo block:

```
VALUE "Translation", 0x1009, 1200
```

This indicates that the resources are in English (United States) with a character set of 1200 (Unicode).

Sources: [pd/pd.rc:16-20](), [pd/pd.rc:80-83]()

## Summary

Process Dump uses standard Windows resource mechanisms to define version information and application metadata. The resource script (`pd.rc`) and resource header (`resource.h`) files define these resources, which are compiled into the final executable during the build process.

The application does not use external configuration files, relying instead on command-line parameters for configuration. This simplifies deployment and usage, as there are no external dependencies beyond the executable itself.

The current version of Process Dump is 2.2.0.0, as defined in the version information resources.

Sources: [pd/pd.rc:1-100](), [pd/resource.h:1-14]()