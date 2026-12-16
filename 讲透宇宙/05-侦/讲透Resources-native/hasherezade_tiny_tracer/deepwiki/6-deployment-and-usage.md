<!-- source: DeepWiki mcp.deepwiki.com · repo hasherezade/tiny_tracer · page 6 Deployment and Usage · fetched 2026-11-16 -->

# Deployment and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [install32_64/gen_linux_syscalls.sh](install32_64/gen_linux_syscalls.sh)
- [install32_64/pin_attach.bat](install32_64/pin_attach.bat)
- [install32_64/run_me.bat](install32_64/run_me.bat)
- [install32_64/run_me_benchmark.bat](install32_64/run_me_benchmark.bat)
- [install32_64/tiny_runner.sh](install32_64/tiny_runner.sh)
- [make_linux.sh](make_linux.sh)
- [make_mingw.sh](make_mingw.sh)

</details>



This document provides a comprehensive guide to building, installing, and running TinyTracer on both Windows and Linux platforms. It covers the deployment architecture, build processes, execution scripts, and platform-specific integration features. For configuration details of TinyTracer's settings and monitoring capabilities, see [Configuration and Settings](#4). For information about building the core components, see [Building TinyTracer](#6.1).

## Deployment Architecture

TinyTracer follows a structured deployment model designed to work seamlessly with Intel PIN across multiple platforms and architectures.

### Deployment Directory Structure

```mermaid
graph TB
    subgraph "install32_64 Directory"
        SCRIPTS["Execution Scripts<br/>run_me.bat<br/>tiny_runner.sh<br/>pin_attach.bat"]
        TOOLS32["32-bit Tools<br/>TinyTracer32.dll<br/>TinyTracer32.so"]
        TOOLS64["64-bit Tools<br/>TinyTracer64.dll<br/>TinyTracer64.so"]
        CONFIG["Configuration Files<br/>TinyTracer.ini<br/>params.txt<br/>excluded.txt"]
        UTILS["Utility Programs<br/>pe_check.exe<br/>kdb_check.exe<br/>syscall_extract.exe<br/>dll_load32.exe<br/>dll_load64.exe"]
        SUPPORT["Support Scripts<br/>sudo.vbs"]
    end
    
    subgraph "PIN Framework Integration"
        PIN_DIR["PIN_DIR<br/>C:\\pin\\"]
        PIN_TOOLS["PIN_TOOLS_DIR<br/>C:\\pin\\source\\tools\\tiny_tracer\\install32_64\\"]
        PIN_EXE["pin.exe<br/>PIN Engine"]
    end
    
    subgraph "Build System"
        MAKE_LINUX["make_linux.sh<br/>Linux Orchestrator"]
        MAKE_MINGW["make_mingw.sh<br/>MinGW Orchestrator"]
        VS_PROJ["Visual Studio Projects<br/>Windows Build"]
    end
    
    PIN_DIR --> PIN_TOOLS
    PIN_EXE --> TOOLS32
    PIN_EXE --> TOOLS64
    SCRIPTS --> PIN_EXE
    
    MAKE_LINUX --> TOOLS32
    MAKE_LINUX --> TOOLS64
    MAKE_MINGW --> TOOLS32
    MAKE_MINGW --> TOOLS64
    VS_PROJ --> TOOLS32
    VS_PROJ --> TOOLS64
```

Sources: [install32_64/run_me.bat:23-54](), [install32_64/tiny_runner.sh:52-75](), [make_linux.sh:3-9]()

### Execution Flow and Script Architecture

```mermaid
flowchart TD
    subgraph "User Interface"
        USER["User Input<br/>Target Application"]
        CONTEXT["Windows Context Menu<br/>Registry Integration"]
        CMDLINE["Command Line<br/>Direct Script Execution"]
    end
    
    subgraph "Platform Detection"
        PE_CHECK["pe_check.exe<br/>Windows Arch Detection"]
        FILE_CMD["file command<br/>Linux ELF Detection"]
    end
    
    subgraph "Script Selection"
        RUN_ME["run_me.bat<br/>Windows Main Runner"]
        TINY_RUNNER["tiny_runner.sh<br/>Linux Main Runner"]
        PIN_ATTACH["pin_attach.bat<br/>Windows Attach Mode"]
        RUN_BENCH["run_me_benchmark.bat<br/>Performance Profiling"]
    end
    
    subgraph "Pre-execution Checks"
        KDB_CHECK["kdb_check.exe<br/>Kernel Debugger Check"]
        SYSCALL_EXT["syscall_extract.exe<br/>Windows Syscall Dump"]
        GEN_LINUX["gen_linux_syscalls.sh<br/>Linux Syscall Dump"]
        ADMIN_CHECK["Admin Rights<br/>sudo.vbs Elevation"]
    end
    
    subgraph "PIN Tool Selection"
        TOOL32["TinyTracer32.dll/.so<br/>32-bit PIN Tool"]
        TOOL64["TinyTracer64.dll/.so<br/>64-bit PIN Tool"]
    end
    
    subgraph "PIN Execution"
        PIN_ENGINE["pin.exe<br/>Intel PIN Framework"]
        DLL_LOAD["dll_load32/64.exe<br/>DLL Loader Helper"]
        TARGET_APP["Target Application<br/>Instrumented Execution"]
    end
    
    USER --> CONTEXT
    USER --> CMDLINE
    CONTEXT --> RUN_ME
    CMDLINE --> RUN_ME
    CMDLINE --> TINY_RUNNER
    CMDLINE --> PIN_ATTACH
    CMDLINE --> RUN_BENCH
    
    RUN_ME --> PE_CHECK
    TINY_RUNNER --> FILE_CMD
    PIN_ATTACH --> PE_CHECK
    RUN_BENCH --> PE_CHECK
    
    PE_CHECK --> TOOL32
    PE_CHECK --> TOOL64
    FILE_CMD --> TOOL32
    FILE_CMD --> TOOL64
    
    RUN_ME --> KDB_CHECK
    RUN_ME --> SYSCALL_EXT
    RUN_ME --> ADMIN_CHECK
    TINY_RUNNER --> GEN_LINUX
    
    TOOL32 --> PIN_ENGINE
    TOOL64 --> PIN_ENGINE
    DLL_LOAD --> TARGET_APP
    PIN_ENGINE --> TARGET_APP
```

Sources: [install32_64/run_me.bat:71-81](), [install32_64/tiny_runner.sh:77-93](), [install32_64/pin_attach.bat:63-71](), [install32_64/run_me_benchmark.bat:71-81]()

## Build Process

TinyTracer supports cross-platform builds with architecture-specific outputs for both 32-bit and 64-bit systems.

### Linux and MinGW Build System

The build process uses standard makefiles orchestrated by shell scripts to generate both architectures. For details, see [Building TinyTracer](#6.1).

| Build Target | Output File | Script |
|-------------|-------------|---------------|
| Linux 32-bit | `TinyTracer32.so` | `make_linux.sh` |
| Linux 64-bit | `TinyTracer64.so` | `make_linux.sh` |
| Windows (MinGW) 32-bit | `TinyTracer32.dll` | `make_mingw.sh` |
| Windows (MinGW) 64-bit | `TinyTracer64.dll` | `make_mingw.sh` |

The `make_linux.sh` script invokes `make all TARGET=ia32` and `make all TARGET=intel64` [make_linux.sh:25-26](), then verifies the ELF bitness of the resulting binaries [make_linux.sh:31-57]().

Sources: [make_linux.sh:1-57](), [make_mingw.sh:1-57]()

### Windows Build System

Windows builds primarily utilize Visual Studio projects. These generate the `TinyTracer32.dll` and `TinyTracer64.dll` files required for the PIN engine.

## Execution Scripts

TinyTracer provides platform-specific execution scripts that handle the complexity of Intel PIN integration and parameter management. For details, see [Running TinyTracer](#6.3).

### Windows Execution Scripts

#### Primary Runner: `run_me.bat`
The main runner handles both EXE and DLL tracing. It sets the `PIN_DIR` [install32_64/run_me.bat:24]() and `PIN_TOOLS_DIR` [install32_64/run_me.bat:27](), detects architecture via `pe_check.exe` [install32_64/run_me.bat:71](), and executes PIN with the `-follow_execv` flag [install32_64/run_me.bat:97-98]().

#### Performance Profiling: `run_me_benchmark.bat`
A specialized version of the runner that calculates execution time using `%time%` snapshots [install32_64/run_me_benchmark.bat:100-119]() and outputs the total duration in seconds [install32_64/run_me_benchmark.bat:136-137]().

#### Attach Mode: `pin_attach.bat`
Allows tracing a live process by specifying a PID [install32_64/pin_attach.bat:5](). It uses the `-pid` parameter in the PIN command line [install32_64/pin_attach.bat:79]().

Sources: [install32_64/run_me.bat:1-126](), [install32_64/run_me_benchmark.bat:1-148](), [install32_64/pin_attach.bat:1-88]()

### Linux Execution Scripts

#### Primary Runner: `tiny_runner.sh`
The Linux runner detects architecture using the `file` command [install32_64/tiny_runner.sh:77](). It supports tracing the main module or a specific sub-module [install32_64/tiny_runner.sh:31-36]().

Sources: [install32_64/tiny_runner.sh:1-103]()

## Pre-execution Validation

TinyTracer performs several validation steps before execution to ensure proper environment setup. For details, see [Installation and Setup](#6.2).

### System Compatibility Checks

- **Kernel Debugger**: Scripts call `kdb_check.exe` to ensure no kernel debugger is active, which would interfere with PIN [install32_64/run_me.bat:56-63]().
- **Syscall Tables**: If `syscalls.txt` is missing, the scripts attempt to generate it using `syscall_extract.exe` (Windows) [install32_64/run_me.bat:65-69]() or `gen_linux_syscalls.sh` (Linux) [install32_64/tiny_runner.sh:95-99]().

Sources: [install32_64/run_me.bat:56-69](), [install32_64/tiny_runner.sh:95-99]()

## Command Line Parameter Structure

The runners construct a complex command for the PIN engine. Key parameters include:

| Parameter | Script Variable | Purpose |
|-----------|-----------------|---------|
| `-t` | `%PINTOOL%` | Path to the TinyTracer DLL/SO |
| `-m` | `%TRACED_MODULE%` | Module to instrument |
| `-o` | `%OUT_PATH%` | Destination `.tag` file |
| `-s` | `%SETTINGS_FILE%` | Path to `TinyTracer.ini` |
| `-b` | `%WATCH_ARGS%` | List of functions to log (params.txt) |
| `-x` | `%EXCLUDED_FUNC%` | Functions to ignore (excluded.txt) |
| `-l` | `%SYSCALLS_TABLE%` | Mapping of syscall IDs to names |

Sources: [install32_64/run_me.bat:97-98](), [install32_64/tiny_runner.sh:101]()

## Windows Integration Features

TinyTracer provides enhanced Windows integration through context menu setup and privilege elevation. For details, see [Windows Integration](#6.4).

- **Elevation**: Uses `sudo.vbs` to request administrative privileges when `IS_ADMIN` is set to `A` [install32_64/run_me.bat:91-95]().
- **DLL Tracing**: Uses `dll_load32.exe` or `dll_load64.exe` as a host process to load and execute specific exports of a target DLL [install32_64/run_me.bat:53-54, 97]().
- **Syscall Generation**: The `gen_linux_syscalls.sh` script uses the C preprocessor to evaluate `__NR_*` macros and generate a CSV table [install32_64/gen_linux_syscalls.sh:24-42]().

Sources: [install32_64/run_me.bat:91-97](), [install32_64/gen_linux_syscalls.sh:1-50]()

---

