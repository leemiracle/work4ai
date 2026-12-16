<!-- source: DeepWiki mcp.deepwiki.com · repo glmcdona/Process-Dump · page 1 Process Dump Overview · fetched 2026-11-16 -->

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

