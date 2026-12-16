<!-- source: DeepWiki mcp.deepwiki.com · repo hasherezade/pe-sieve · page 10 Command Line Usage · fetched 2026-11-16 -->

# Command Line Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [main.cpp](main.cpp)
- [params.h](params.h)
- [params_info/pe_sieve_params_info.cpp](params_info/pe_sieve_params_info.cpp)
- [params_info/pe_sieve_params_info.h](params_info/pe_sieve_params_info.h)
- [pe_sieve.cpp](pe_sieve.cpp)

</details>



This document covers the command line interface of PE-sieve when built as an executable (`pe-sieve.exe`). It provides comprehensive documentation of all available parameters, their usage patterns, and configuration options for process scanning and output generation.

For information about the programmatic API interface, see [API Reference](#9). For details about the parameter parsing system implementation, see [Parameter System](#10.1).

## Overview

The PE-sieve command line tool provides a comprehensive interface for scanning Windows processes to detect various types of malware implants including process hollowing, reflective DLL injection, inline hooks, and shellcode injections. The tool accepts a process ID as the primary target and offers extensive configuration options for scan behavior, output filtering, and result formatting.

## Basic Syntax

```
pe-sieve.exe /pid <process_id> [options]
```

The only required parameter is the process ID (`/pid`). All other parameters are optional and modify the scanning behavior or output format.

## Parameter Categories

The command line parameters are organized into logical groups that control different aspects of the scanning process:

```mermaid
graph TB
    subgraph "Required"
        PID["/pid <process_id>"]
    end
    
    subgraph "Scanner Settings"
        QUIET["/quiet"]
        REFL["/refl"]
    end
    
    subgraph "Scan Exclusions"
        DNET["/dnet <policy>"]
        MIGNORE["/mignore <modules>"]
    end
    
    subgraph "Scan Options"
        DATA["/data <mode>"]
        IAT["/iat <mode>"]
        SHELLC["/shellc <mode>"]
        OBFUSC["/obfusc <mode>"]
        THREADS["/threads"]
        PATTERN["/pattern <file>"]
    end
    
    subgraph "Dump Options"
        MINIDMP["/minidmp"]
        IMP["/imp <mode>"]
        DMODE["/dmode <mode>"]
        REBASE["/rebase"]
    end
    
    subgraph "Output Options"
        DIR["/dir <path>"]
        JSON["/json"]
        JLVL["/jlvl <level>"]
        OFILTER["/ofilter <filter>"]
        REPORT["/report <filter>"]
    end
    
    PID --> QUIET
    PID --> REFL
    PID --> DNET
    PID --> MIGNORE
    PID --> DATA
    PID --> IAT
    PID --> SHELLC
    PID --> OBFUSC
    PID --> THREADS
    PID --> PATTERN
    PID --> MINIDMP
    PID --> IMP
    PID --> DMODE
    PID --> REBASE
    PID --> DIR
    PID --> JSON
    PID --> JLVL
    PID --> OFILTER
    PID --> REPORT
```

Sources: [params.h:12-35](), [params.h:216-248]()

### Required Parameters

| Parameter | Description | Example |
|-----------|-------------|---------|
| `/pid <process_id>` | Specifies the target process ID to scan | `/pid 1234` |

### Scanner Settings

| Parameter | Description | Default | Example |
|-----------|-------------|---------|---------|
| `/quiet` | Suppress console output during scan, show only summary | false | `/quiet` |
| `/refl` | Create process reflection before scanning (enables access to inaccessible pages) | false | `/refl` |

Sources: [params.h:111-112](), [params.h:161-165]()

### Scan Options

#### Shellcode Detection

| Parameter | Values | Description |
|-----------|---------|-------------|
| `/shellc <mode>` | `N` (none), `P` (patterns), `S` (stats), `A` (patterns or stats), `B` (patterns and stats) | Configure shellcode detection method |

#### Data Scanning

| Parameter | Values | Description |
|-----------|---------|-------------|
| `/data <mode>` | Various modes for scanning non-executable pages | Controls whether non-executable memory regions are scanned |

Available data scan modes:
- `PE_DATA_NO_SCAN`: Skip non-executable pages
- `PE_DATA_SCAN_DOTNET`: Scan non-executable pages in .NET processes only
- `PE_DATA_SCAN_NO_DEP`: Scan when DEP is disabled
- `PE_DATA_SCAN_ALWAYS`: Always scan non-executable pages
- `PE_DATA_SCAN_INACCESSIBLE`: Include inaccessible pages (requires reflection mode)
- `PE_DATA_SCAN_INACCESSIBLE_ONLY`: Scan only inaccessible pages

#### IAT Hook Detection

| Parameter | Values | Description |
|-----------|---------|-------------|
| `/iat <mode>` | Hook detection filtering options | Controls Import Address Table hook scanning |

#### Additional Detection Options

| Parameter | Description | Example |
|-----------|-------------|---------|
| `/threads` | Enable thread callstack scanning for shellcode detection | `/threads` |
| `/obfusc <mode>` | Detect obfuscated/encrypted content | `/obfusc S` |
| `/pattern <file>` | Load custom shellcode patterns from SIG format file | `/pattern custom.sig` |

Sources: [params.h:131-143](), [params.h:145-159](), [params.h:189-198]()

### Output and Dump Options

#### Output Control

| Parameter | Values | Description |
|-----------|---------|-------------|
| `/ofilter <filter>` | `OUT_FULL`, `OUT_NO_DUMPS`, `OUT_NO_DIR` | Control what files are written to disk |
| `/report <filter>` | `S` (suspicious), `SE` (suspicious+errors), `L` (all) | Control what results are included in reports |
| `/json` | - | Output results in JSON format instead of text |
| `/jlvl <level>` | Detail level for JSON output | Controls JSON verbosity |
| `/dir <path>` | Output directory path | Specify custom output directory |

#### Dump Configuration

| Parameter | Values | Description |
|-----------|---------|-------------|
| `/dmode <mode>` | `A` (auto), `V` (virtual), `U` (unmapped), `R` (realigned) | PE dump format mode |
| `/imp <mode>` | Import reconstruction options | Control how Import Address Tables are rebuilt |
| `/rebase` | - | Rebase dumped modules to original base addresses |
| `/minidmp` | - | Create process minidump when suspicious content found |

Sources: [params.h:77-85](), [params.h:200-209](), [params.h:128-129]()

## Command Line Processing Flow

```mermaid
graph TD
    START["main()"] --> PARSE["PEsieveParams::parse()"]
    PARSE --> FILL["fillStruct(args)"]
    FILL --> CHECK_REFL["Check inaccessible scan mode"]
    CHECK_REFL --> AUTO_REFL["Auto-enable reflection if needed"]
    AUTO_REFL --> PRINT_INFO["Print scan configuration"]
    PRINT_INFO --> SCAN["pesieve::scan_and_dump(args)"]
    SCAN --> PRINT_REPORT["print_report()"]
    PRINT_REPORT --> CLEANUP["free_params()"]
    CLEANUP --> RETURN["Return exit code"]
    
    style PARSE fill:#e1f5fe
    style SCAN fill:#f3e5f5
    style PRINT_REPORT fill:#e8f5e8
```

Sources: [main.cpp:48-100](), [params.h:270-297]()

## Parameter Processing Implementation

The command line parsing is implemented using the paramkit library through the `PEsieveParams` class:

```mermaid
graph LR
    subgraph "Parameter Definition"
        PESIEVE_PARAMS["PEsieveParams"]
        INT_PARAM["IntParam"]
        ENUM_PARAM["EnumParam"] 
        BOOL_PARAM["BoolParam"]
        STRING_PARAM["StringParam"]
    end
    
    subgraph "Parsing Process"
        PARSE_METHOD["parse(argc, argv)"]
        FILL_STRUCT["fillStruct(t_params)"]
    end
    
    subgraph "Internal Structure"
        T_PARAMS["t_params"]
        PARAM_STRING["PARAM_STRING"]
    end
    
    PESIEVE_PARAMS --> INT_PARAM
    PESIEVE_PARAMS --> ENUM_PARAM
    PESIEVE_PARAMS --> BOOL_PARAM
    PESIEVE_PARAMS --> STRING_PARAM
    
    PARSE_METHOD --> FILL_STRUCT
    FILL_STRUCT --> T_PARAMS
    FILL_STRUCT --> PARAM_STRING
```

Sources: [params.h:58-320](), [main.cpp:53-63]()

## Common Usage Examples

### Basic Process Scan
```bash
pe-sieve.exe /pid 1234
```

### Comprehensive Malware Detection
```bash
pe-sieve.exe /pid 1234 /shellc A /threads /iat 3 /data 4 /refl
```

### Silent Scan with JSON Output
```bash
pe-sieve.exe /pid 1234 /quiet /json /dir C:\analysis
```

### Custom Pattern Detection
```bash
pe-sieve.exe /pid 1234 /shellc P /pattern custom_patterns.sig
```

### Memory Dump with Reconstruction
```bash
pe-sieve.exe /pid 1234 /dmode U /imp A /rebase /minidmp
```

## Automatic Configuration Logic

PE-sieve includes automatic configuration adjustments for certain parameter combinations:

```mermaid
graph TD
    CHECK_DATA["Check data scan mode"] --> IS_INACCESSIBLE{"Mode includes inaccessible pages?"}
    IS_INACCESSIBLE -->|Yes| CHECK_REFLECTION{"Reflection enabled?"}
    IS_INACCESSIBLE -->|No| CONTINUE["Continue normal flow"]
    CHECK_REFLECTION -->|No| AUTO_ENABLE["Auto-enable reflection mode"]
    CHECK_REFLECTION -->|Yes| CONTINUE
    AUTO_ENABLE --> WARN["Print warning message"]
    WARN --> CONTINUE
```

Sources: [main.cpp:65-73]()

## Return Codes

The executable returns specific exit codes to indicate scan results:

| Code | Constant | Description |
|------|----------|-------------|
| 0 | `PESIEVE_NOT_DETECTED` | No suspicious content found |
| 1 | `PESIEVE_DETECTED` | Suspicious content detected |
| 2 | `PESIEVE_ERROR` | Error occurred during scanning |
| 3 | `PESIEVE_INFO` | Information/help displayed |

Sources: [main.cpp:82-99]()

## Integration with Build System

The executable is built conditionally based on CMake configuration:

```mermaid
graph TD
    CMAKE_CONFIG["CMake Configuration"] --> CHECK_LIB_MODE{"Library mode?"}
    CHECK_LIB_MODE -->|PESIEVE_AS_DLL or PESIEVE_AS_STATIC_LIB| BUILD_LIB["Build as library"]
    CHECK_LIB_MODE -->|Neither| BUILD_EXE["Build as executable"]
    BUILD_EXE --> ADD_PARAMKIT["Link with paramkit"]
    BUILD_EXE --> ADD_MAIN["Include main.cpp"]
    BUILD_LIB --> SKIP_PARAMKIT["Skip paramkit dependency"]
```

Sources: [CMakeLists.txt:270-325]()

Sources: [main.cpp:1-101](), [params.h:58-320](), [pe_sieve.cpp:198-272](), [params_info/pe_sieve_params_info.cpp:1-240](), [CMakeLists.txt:270-325]()

---

