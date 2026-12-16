<!-- source: DeepWiki mcp.deepwiki.com · repo Rurik/Noriben · page 10 Architecture Reference · fetched 2026-11-16 -->

# Architecture Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Noriben.py](Noriben.py)
- [NoribenSandbox.py](NoribenSandbox.py)

</details>



This document provides a technical deep-dive into Noriben's internal architecture, focusing on module structure, data flow, state management, and integration patterns. It is intended for developers and contributors who need to understand the codebase's design decisions and implementation details.

For configuration options and user-facing settings, see [Configuration System](#4). For operational workflows and usage patterns, see [Core Analysis Engine](#3) and [Automated Sandbox System](#5).

---

## System Components Overview

Noriben consists of two primary execution contexts that operate independently but follow similar architectural patterns:

| Component | File | Primary Responsibility | Execution Context |
|-----------|------|----------------------|-------------------|
| **Core Analysis Engine** | `Noriben.py` | Procmon orchestration, log processing, report generation | Guest VM |
| **Automation Controller** | `NoribenSandbox.py` | VM lifecycle management, file transfer, remote execution | Host system |
| **Configuration Store** | `Noriben.config` | Centralized settings for both components | Both contexts |
| **Procmon Integration** | `Procmon.exe` + `ProcmonConfiguration.pmc` | System event capture and filtering | Guest VM |
| **Report Reader** | `NoribenRead.py` | Batch analysis and searching | Host system |

**Sources:** [Noriben.py:1-165](), [NoribenSandbox.py:1-44]()

---

## Module Structure and Entry Points

```mermaid
graph TB
    subgraph "Host System Execution"
        SANDBOX_MAIN["NoribenSandbox.py::main()"]
        SANDBOX_CONFIG["read_config()"]
        SANDBOX_RUNFILE["run_file()"]
        SANDBOX_EXECUTE["execute()"]
        SANDBOX_POSTEXEC["run_postexec_script()"]
    end
    
    subgraph "Guest VM Execution"
        NORIBEN_MAIN["Noriben.py::main()"]
        NORIBEN_CONFIG["read_config()"]
        NORIBEN_LAUNCH["launch_procmon_capture()"]
        NORIBEN_TERMINATE["terminate_procmon()"]
        NORIBEN_CONVERT["process_pml_to_csv()"]
        NORIBEN_PARSE["parse_csv()"]
    end
    
    subgraph "External Processes"
        PROCMON["Procmon.exe"]
        VMRUN["vmrun.exe / VBoxManage.exe"]
        MALWARE["Malware Sample"]
    end
    
    SANDBOX_MAIN --> SANDBOX_CONFIG
    SANDBOX_MAIN --> SANDBOX_RUNFILE
    SANDBOX_RUNFILE --> SANDBOX_EXECUTE
    SANDBOX_RUNFILE --> SANDBOX_POSTEXEC
    
    SANDBOX_EXECUTE --> VMRUN
    VMRUN --> NORIBEN_MAIN
    
    NORIBEN_MAIN --> NORIBEN_CONFIG
    NORIBEN_MAIN --> NORIBEN_LAUNCH
    NORIBEN_MAIN --> NORIBEN_TERMINATE
    NORIBEN_MAIN --> NORIBEN_CONVERT
    NORIBEN_MAIN --> NORIBEN_PARSE
    
    NORIBEN_LAUNCH --> PROCMON
    NORIBEN_MAIN -.->|subprocess.Popen| MALWARE
    PROCMON -.->|monitors| MALWARE
    NORIBEN_TERMINATE --> PROCMON
    
    style SANDBOX_MAIN fill:#f9f9f9
    style NORIBEN_MAIN fill:#f9f9f9
```

**Diagram: Module Entry Points and Primary Execution Flow**

The architecture separates concerns between host-side orchestration (NoribenSandbox.py) and guest-side analysis (Noriben.py). Communication occurs through VM control plane commands (`vmrun` or `VBoxManage`) rather than network protocols.

**Sources:** [Noriben.py:1156-1460](), [NoribenSandbox.py:576-768]()

---

## Global State Management

Both modules maintain global state for configuration and runtime data. This design choice enables state sharing across function boundaries without complex parameter passing, though it requires careful initialization ordering.

### Noriben.py Global Variables

```mermaid
graph LR
    subgraph "Configuration State"
        CONFIG["config: dict"]
        USE_PMC["use_pmc: bool"]
        USE_VT["use_virustotal: bool"]
        SCRIPT_CWD["script_cwd: str"]
        DEBUG_FILE["debug_file: str"]
    end
    
    subgraph "Approvelist State"
        GLOBAL_AL["global_approvelist: list"]
        REG_AL["reg_approvelist: list"]
        FILE_AL["file_approvelist: list"]
        CMD_AL["cmd_approvelist: list"]
        NET_AL["net_approvelist: list"]
        HASH_AL["hash_approvelist: list"]
    end
    
    subgraph "Runtime State"
        EXE_CMD["exe_cmdline: str"]
        TIME_EXEC["time_exec: float"]
        TIME_PROC["time_process: float"]
        DEBUG_MSG["debug_messages: list"]
        PATH_GEN["path_general_list: list"]
    end
    
    subgraph "Integration State"
        VT_RESULTS["vt_results: dict"]
        VT_DUMP["vt_dump: list"]
    end
    
    CONFIG -.->|"read_config()"| GLOBAL_AL
    CONFIG -.->|"read_config()"| REG_AL
    CONFIG -.->|"read_config()"| FILE_AL
    CONFIG -.->|"read_config()"| CMD_AL
    CONFIG -.->|"read_config()"| NET_AL
    CONFIG -.->|"read_config()"| HASH_AL
```

**Diagram: Noriben.py Global State Architecture**

| Variable Name | Type | Purpose | Initialized By |
|---------------|------|---------|----------------|
| `config` | dict | All configuration settings | `read_config()` [Noriben.py:225-271]() |
| `use_pmc` | bool | Whether Procmon filter is active | `main()` [Noriben.py:1241-1255]() |
| `use_virustotal` | bool | Whether VT integration is enabled | `main()` [Noriben.py:1208-1212]() |
| `global_approvelist` | list | Universal event filter | `read_config()` [Noriben.py:253]() |
| `*_approvelist` | list | Category-specific filters | `read_config()` [Noriben.py:254-258]() |
| `exe_cmdline` | str | Command line being analyzed | `main()` [Noriben.py:1360-1363]() |
| `vt_results` | dict | Cached VirusTotal responses | `virustotal_query_hash()` [Noriben.py:495-552]() |
| `debug_messages` | list | Pre-file logging buffer | `log_debug()` [Noriben.py:321-353]() |
| `path_general_list` | list | Environment variable mappings | `generalize_vars_init()` [Noriben.py:356-394]() |

**Sources:** [Noriben.py:166-188](), [Noriben.py:225-271]()

### NoribenSandbox.py Global Variables

```mermaid
graph LR
    subgraph "Sandbox Global State"
        SB_CONFIG["config: dict"]
        SB_VM["vm_hypervisor: str"]
        SB_DEBUG["debug: bool"]
        SB_DONTRUN["dontrun: bool"]
        SB_ERROR["error_count: int"]
    end
    
    SB_CONFIG -.->|"'vmw' or 'vbox'"| SB_VM
    SB_CONFIG -.->|"soft error limit"| SB_ERROR
```

**Diagram: NoribenSandbox.py Global State**

| Variable Name | Type | Purpose | Values |
|---------------|------|---------|--------|
| `config` | dict | Host and VM configuration | Loaded via `read_config()` [NoribenSandbox.py:127-158]() |
| `vm_hypervisor` | str | Active hypervisor | `'vmw'` or `'vbox'` [NoribenSandbox.py:661-664]() |
| `debug` | bool | Debug output toggle | Set from args or config [NoribenSandbox.py:658]() |
| `dontrun` | bool | Disable malware execution | Set from args [NoribenSandbox.py:659]() |
| `error_count` | int | Soft failure accumulator | Incremented on recoverable errors [NoribenSandbox.py:246]() |

**Sources:** [NoribenSandbox.py:64-68](), [NoribenSandbox.py:586-595]()

---

## Configuration Loading and Precedence

Both modules implement a three-tier configuration system with increasing precedence:

```mermaid
graph TB
    DEFAULT["Default Config File<br/>'Noriben.config'<br/>in script directory"]
    USER["User-Specified Config<br/>--config argument"]
    CMDLINE["Command-Line Arguments<br/>--timeout, --output, etc."]
    
    FINAL["Final Configuration<br/>config dict"]
    
    DEFAULT -->|"Baseline values"| FINAL
    USER -.->|"Override if specified"| FINAL
    CMDLINE -.->|"Highest precedence"| FINAL
    
    FINAL --> NORIBEN_EXEC["Noriben Execution Context"]
    FINAL --> SANDBOX_EXEC["Sandbox Execution Context"]
```

**Diagram: Configuration Precedence Model**

### Configuration Loading Process

**In Noriben.py:**
1. **Default location check:** `os.path.join(script_cwd, 'Noriben.config')` [Noriben.py:1196]()
2. **Load default:** `read_config(default_config_location)` [Noriben.py:1197]()
3. **Override with user config:** If `--config` specified and exists [Noriben.py:1198-1202]()
4. **Override with CLI args:** Individual settings like `--debug`, `--timeout`, `--output` [Noriben.py:1204-1273]()

**In NoribenSandbox.py:**
1. **Default location check:** `os.path.join(script_cwd, 'Noriben.config')` [NoribenSandbox.py:633]()
2. **Load specified config:** Either from arg path or script directory [NoribenSandbox.py:635-642]()
3. **Override with CLI args:** Settings like `--snapshot`, `--timeout`, `--vmx` [NoribenSandbox.py:687-695]()

The configuration file is parsed using `configparser.ConfigParser` with inline comment support (`#` and `;` prefixes). Boolean values are automatically detected and converted.

**Sources:** [Noriben.py:1195-1273](), [NoribenSandbox.py:127-158](), [NoribenSandbox.py:631-695]()

---

## Data Processing Pipeline Architecture

The core analysis workflow transforms binary Procmon logs through multiple processing stages:

```mermaid
flowchart TD
    START["Malware Execution<br/>subprocess.Popen()"]
    CAPTURE["Procmon Capture<br/>Procmon.exe /BackingFile"]
    PML["Binary Log<br/>Noriben_*.pml"]
    
    TERMINATE["terminate_procmon()<br/>Procmon.exe /Terminate"]
    
    CONVERT["process_pml_to_csv()<br/>Procmon.exe /SaveAs"]
    CSV["CSV Log<br/>Noriben_*.csv"]
    
    PARSE_INIT["parse_csv() initialization<br/>csv.DictReader()"]
    PARSE_LOOP["Event Processing Loop<br/>for row in reader:"]
    
    FILTER["approvelist_scan()<br/>regex matching"]
    CATEGORIZE["Event Type Classification"]
    
    PROC_OUT["process_output: list"]
    FILE_OUT["file_output: list"]
    REG_OUT["reg_output: list"]
    NET_OUT["net_output: list"]
    
    ENRICH_YARA["yara_filescan()<br/>optional"]
    ENRICH_VT["virustotal_query_hash()<br/>optional"]
    
    AGGREGATE["Event Aggregation<br/>by category"]
    
    REPORT["report: list<br/>Text format"]
    TIMELINE["timeline: list<br/>CSV format"]
    
    WRITE_TXT["Write TXT Report<br/>Noriben_*.txt"]
    WRITE_CSV["Write Timeline<br/>Noriben_*_timeline.csv"]
    
    START --> CAPTURE
    CAPTURE --> PML
    PML --> TERMINATE
    TERMINATE --> CONVERT
    CONVERT --> CSV
    
    CSV --> PARSE_INIT
    PARSE_INIT --> PARSE_LOOP
    
    PARSE_LOOP --> FILTER
    FILTER -->|"not in approvelist"| CATEGORIZE
    FILTER -.->|"in approvelist"| PARSE_LOOP
    
    CATEGORIZE -->|"Process Create"| PROC_OUT
    CATEGORIZE -->|"CreateFile/DeleteFile"| FILE_OUT
    CATEGORIZE -->|"RegCreateKey/RegSetValue"| REG_OUT
    CATEGORIZE -->|"TCP/UDP Send/Receive"| NET_OUT
    
    FILE_OUT --> ENRICH_YARA
    FILE_OUT --> ENRICH_VT
    
    ENRICH_YARA --> AGGREGATE
    ENRICH_VT --> AGGREGATE
    PROC_OUT --> AGGREGATE
    REG_OUT --> AGGREGATE
    NET_OUT --> AGGREGATE
    
    AGGREGATE --> REPORT
    AGGREGATE --> TIMELINE
    
    REPORT --> WRITE_TXT
    TIMELINE --> WRITE_CSV
```

**Diagram: Data Processing Pipeline with Function Names**

### Key Processing Stages

**Stage 1: Capture** [Noriben.py:805-824]()
- Function: `launch_procmon_capture(procmonexe, pml_file, pmc_file)`
- Creates subprocess: `subprocess.Popen()` with `/BackingFile` and `/Quiet` flags
- Records start time in `time_exec` global variable

**Stage 2: Termination** [Noriben.py:827-847]()
- Function: `terminate_procmon(procmonexe)`
- Issues `/Terminate` command with 600-second timeout
- Calculates execution duration: `time_exec = time.time() - time_exec`

**Stage 3: Conversion** [Noriben.py:774-803]()
- Function: `process_pml_to_csv(procmonexe, pml_file, pmc_file, csv_file)`
- Command: `/OpenLog /SaveApplyFilter /saveas`
- Applies PMC filter if `use_pmc` is True
- Tracks conversion time in `time_process` global variable

**Stage 4: Parsing** [Noriben.py:850-1153]()
- Function: `parse_csv(csv_file, report, timeline)`
- Uses `csv.DictReader` for forward/backward compatibility [Noriben.py:874-875]()
- Each row accessed as dictionary with field names: `Time of Day`, `Operation`, `Process Name`, `PID`, `Path`, `Result`, `Detail`

**Stage 5: Filtering** [Noriben.py:750-771]()
- Function: `approvelist_scan(approvelist, data)`
- Regex-based filtering against category-specific and global approvelists
- Returns boolean indicating whether event should be skipped

**Stage 6: Event Categorization**
Events are classified by `Operation` field and routed to category-specific output lists:

| Operation | Category | Output List | Lines |
|-----------|----------|-------------|-------|
| `Process Create` | Process | `process_output` | [Noriben.py:885-897]() |
| `CreateFile` | File | `file_output` | [Noriben.py:899-944]() |
| `SetDispositionInformationFile` | File Delete | `file_output` | [Noriben.py:946-956]() |
| `SetRenameInformationFile` | File Rename | `file_output` | [Noriben.py:958-969]() |
| `RegCreateKey` | Registry | `reg_output` | [Noriben.py:971-981]() |
| `RegSetValue` | Registry | `reg_output` | [Noriben.py:983-1005]() |
| `RegDeleteValue` / `RegDeleteKey` | Registry | `reg_output` | [Noriben.py:1007-1023]() |
| `UDP Send` / `UDP Receive` | Network | `net_output` | [Noriben.py:1025-1047]() |
| `TCP Send` / `TCP Receive` | Network | `net_output` | [Noriben.py:1049-1067]() |

**Stage 7: Enrichment (Optional)**
- **YARA Scanning:** `yara_filescan(path, rules)` [Noriben.py:615-640]()
  - Applied to `CreateFile` events
  - Returns formatted string: `\t[YARA: rule1, rule2]`
- **VirusTotal Queries:** `virustotal_query_hash(hashval, path)` [Noriben.py:460-557]()
  - Cached in `vt_results` dictionary to avoid duplicate queries
  - Returns formatted string: ` [VT: X/Y]`
  - Handles rate limiting (HTTP 204) with 60-second sleep

**Stage 8: Report Generation** [Noriben.py:1083-1150]()
- Aggregates category lists into `report` list (text format)
- Generates `timeline` list (CSV format with timestamp prefix)
- Both written to disk via `codecs.open()` with UTF-8 encoding

**Sources:** [Noriben.py:774-1153]()

---

## VM Control Integration Architecture

NoribenSandbox abstracts hypervisor-specific commands through a unified execution model:

```mermaid
graph TB
    subgraph "Command Construction Layer"
        RUN_FILE["run_file()<br/>Entry point for VM operations"]
        CMD_BASE_VMW["VMware cmd_base<br/>vmrun -T ws -gu user -gp pass"]
        CMD_BASE_VBOX["VirtualBox cmd_base<br/>VBoxManage guestcontrol UUID"]
    end
    
    subgraph "VM Lifecycle Operations"
        REVERT["Snapshot Revert"]
        START["VM Power On"]
        COPY_TO["Copy File to Guest"]
        EXEC["Execute in Guest"]
        COPY_FROM["Copy File from Guest"]
        SHUTDOWN["VM Power Off"]
    end
    
    subgraph "Hypervisor CLIs"
        VMRUN["vmrun.exe<br/>VMware Workstation"]
        VBOXMANAGE["VBoxManage.exe<br/>VirtualBox"]
    end
    
    RUN_FILE -->|"vm_hypervisor == 'vmw'"| CMD_BASE_VMW
    RUN_FILE -->|"vm_hypervisor == 'vbox'"| CMD_BASE_VBOX
    
    CMD_BASE_VMW --> REVERT
    CMD_BASE_VMW --> START
    CMD_BASE_VMW --> COPY_TO
    CMD_BASE_VMW --> EXEC
    CMD_BASE_VMW --> COPY_FROM
    CMD_BASE_VMW --> SHUTDOWN
    
    CMD_BASE_VBOX --> REVERT
    CMD_BASE_VBOX --> START
    CMD_BASE_VBOX --> COPY_TO
    CMD_BASE_VBOX --> EXEC
    CMD_BASE_VBOX --> COPY_FROM
    CMD_BASE_VBOX --> SHUTDOWN
    
    REVERT --> VMRUN
    REVERT --> VBOXMANAGE
    START --> VMRUN
    START --> VBOXMANAGE
    COPY_TO --> VMRUN
    COPY_TO --> VBOXMANAGE
    EXEC --> VMRUN
    EXEC --> VBOXMANAGE
    COPY_FROM --> VMRUN
    COPY_FROM --> VBOXMANAGE
    SHUTDOWN --> VMRUN
    SHUTDOWN --> VBOXMANAGE
```

**Diagram: Hypervisor Abstraction Layer**

### Command Pattern Implementation

All VM operations follow this pattern in `run_file()`:

1. **Check hypervisor type:** `if vm_hypervisor == 'vmw':` or `elif vm_hypervisor == 'vbox':` [NoribenSandbox.py:175-177]()
2. **Build command string:** Hypervisor-specific syntax
3. **Execute command:** `execute(cmd)` [NoribenSandbox.py:110-124]()
4. **Check return code:** Error handling and accumulation

### VMware Command Patterns

**Snapshot Revert:**
```
vmrun -T ws revertToSnapshot <vmx_path> <snapshot_name>
```
[NoribenSandbox.py:207-213]()

**Copy File to Guest:**
```
vmrun -gu <user> -gp <pass> copyFileFromHostToGuest <vmx> <src> <dst>
```
[NoribenSandbox.py:251-253]()

**Execute in Guest:**
```
vmrun -T ws -gu <user> -gp <pass> runProgramInGuest <vmx> -activeWindow -interactive <program> <args>
```
[NoribenSandbox.py:365-369]()

### VirtualBox Command Patterns

**Snapshot Revert:**
```
VBoxManage snapshot <uuid> restore <snapshot_name>
```
[NoribenSandbox.py:226-230]()

**Copy File to Guest:**
```
VBoxManage guestcontrol <uuid> copyto --username <user> --password <pass> <src> <dst>
```
[NoribenSandbox.py:255-257]()

**Execute in Guest:**
```
VBoxManage guestcontrol <uuid> start --username <user> --password <pass> --exe <program> -- <args>
```
[NoribenSandbox.py:371-376]()

### Execution Wrapper

The `execute()` function [NoribenSandbox.py:110-124]() provides:
- Debug output when `debug` global is True
- 2-second sleep buffer to prevent hypervisor race conditions
- Synchronous execution via `subprocess.Popen().wait()`
- Return code propagation for error handling

**Sources:** [NoribenSandbox.py:160-443]()

---

## Error Handling System Architecture

Both modules share an identical error code dictionary and implement soft-fail error accumulation:

```mermaid
graph TB
    subgraph "Error Code Dictionary"
        NERR["noriben_errors: dict<br/>Shared between modules"]
    end
    
    subgraph "Error Code Categories"
        FILE_ERR["File Errors<br/>1, 6, 13"]
        EXEC_ERR["Execution Errors<br/>2, 4, 10, 11"]
        PROC_ERR["Processing Errors<br/>5, 7, 8"]
        CONFIG_ERR["Configuration Errors<br/>3, 12, 14"]
        GEN_ERR["General Error<br/>9, 50"]
    end
    
    subgraph "Error Handling Functions"
        GET_ERR["get_error(code)<br/>Returns error message"]
        TERM_SELF["terminate_self(error)<br/>Noriben only"]
        ERR_COUNT["error_count accumulator<br/>Sandbox only"]
    end
    
    NERR --> FILE_ERR
    NERR --> EXEC_ERR
    NERR --> PROC_ERR
    NERR --> CONFIG_ERR
    NERR --> GEN_ERR
    
    FILE_ERR --> GET_ERR
    EXEC_ERR --> GET_ERR
    PROC_ERR --> GET_ERR
    CONFIG_ERR --> GET_ERR
    GEN_ERR --> GET_ERR
    
    GET_ERR --> TERM_SELF
    GET_ERR --> ERR_COUNT
```

**Diagram: Error Handling Architecture**

### Error Code Definitions

The `noriben_errors` dictionary [Noriben.py:191-208](), [NoribenSandbox.py:46-62]() defines:

| Code | Category | Meaning | Fatal? |
|------|----------|---------|--------|
| 0 | Success | Successful execution | No |
| 1 | File | PML file not found | Yes (Noriben) / No (Sandbox) |
| 2 | Execution | Cannot find procmon.exe | Yes |
| 3 | File System | Cannot create output directory | Yes |
| 4 | Permissions | Windows refusing execution | Yes |
| 5 | Processing | Could not create CSV | Yes |
| 6 | File | Malware file not found | Yes |
| 7 | Processing | Error converting PML to CSV | Yes |
| 8 | Processing | Error creating PML | Yes |
| 9 | Unknown | Unknown error | Varies |
| 10 | Arguments | Invalid arguments | Yes |
| 11 | Dependencies | Missing Python module | Yes |
| 12 | Configuration | Config parsing error | Yes |
| 13 | File | Required file not found | Yes |
| 14 | Configuration | Configuration issue | Yes |
| 50 | General | General error | Varies |

### Error Handling Patterns

**Noriben.py - Hard Failures:**
Uses `terminate_self(error_code)` [Noriben.py:304-318]() for immediate exit:
- Prints error message via `get_error(code)` [Noriben.py:211-222]()
- Optional pause if `config['troubleshoot']` is True [Noriben.py:315-317]()
- Calls `sys.exit(error)` with error code

**NoribenSandbox.py - Soft Failures:**
Uses `error_count` accumulator [NoribenSandbox.py:64]():
- Increments on recoverable errors [NoribenSandbox.py:246](), [NoribenSandbox.py:262](), [NoribenSandbox.py:295]()
- Checks against `config['error_tolerance']` threshold [NoribenSandbox.py:742-744]()
- Allows continuation of batch processing unless threshold exceeded

### Return Code Propagation

VM operations return codes immediately:
```python
return_code = execute(cmd)
if return_code:
    print('[!] Error message...')
    error_count += 1
    return return_code
```
[NoribenSandbox.py:238-247]()

Processing continues unless:
1. Error code indicates critical failure (e.g., VM cannot start)
2. `error_count >= error_tolerance` in batch mode [NoribenSandbox.py:742-744]()

**Sources:** [Noriben.py:191-222](), [Noriben.py:304-318](), [NoribenSandbox.py:46-83](), [NoribenSandbox.py:238-247]()

---

## External Service Integration Patterns

### YARA Integration

```mermaid
sequenceDiagram
    participant Main as "parse_csv()"
    participant Import as "yara_import_rules()"
    participant Check as "yara_rule_check()"
    participant Scan as "yara_filescan()"
    participant YARA as "yara.compile()"
    
    Main->>Import: yara_folder path
    Import->>Import: List .yar files
    Import->>Check: Dict of rule files
    Check->>YARA: Validate each file
    YARA-->>Check: Syntax errors
    Check-->>Import: Valid rules dict
    Import->>YARA: Compile valid rules
    YARA-->>Import: yara.Rules object
    Import-->>Main: rules object
    
    loop For each CreateFile event
        Main->>Scan: file_path, rules
        Scan->>YARA: rules.match(file_path)
        YARA-->>Scan: Match results
        Scan-->>Main: Formatted string
    end
```

**Diagram: YARA Integration Sequence**

**Implementation Details:**
- **Initialization:** `yara_import_rules(yara_path)` [Noriben.py:580-612]()
  - Scans folder for `.yar` files
  - Validates each file via `yara_rule_check()` [Noriben.py:560-577]()
  - Skips files with syntax errors (soft fail)
  - Compiles valid rules into single `yara.Rules` object
- **Scanning:** `yara_filescan(file_path, rules)` [Noriben.py:615-640]()
  - Called for each `CreateFile` event [Noriben.py:904-905]()
  - Catches `yara.Error` for inaccessible files
  - Returns formatted string: `\t[YARA: rule1, rule2]` or empty string
- **Error Handling:** Soft failures with debug logging [Noriben.py:575-576](), [Noriben.py:634]()

**Sources:** [Noriben.py:560-640]()

### VirusTotal Integration

```mermaid
sequenceDiagram
    participant Parse as "parse_csv()"
    participant Query as "virustotal_query_hash()"
    participant Cache as "vt_results dict"
    participant Upload as "virustotal_upload_file()"
    participant VT as "VirusTotal API"
    
    Parse->>Query: hashval, path
    Query->>Cache: Check if hash queried
    
    alt Hash in cache
        Cache-->>Query: Cached result
        Query-->>Parse: Return cached string
    else Hash not in cache
        Query->>VT: POST /file/report
        
        alt HTTP 204 Rate Limit
            VT-->>Query: 204 response
            Query->>Query: Sleep 60 seconds
            Query->>VT: Retry request
        end
        
        alt HTTP 404 Not Found
            VT-->>Query: 404 response
            Query->>Upload: Submit file
            Upload->>VT: POST /file/scan
            VT-->>Upload: Upload complete
            Upload-->>Query: Success
            Query->>Query: Sleep 10 seconds
            Query->>VT: Retry query
        end
        
        alt HTTP 200 Success
            VT-->>Query: Response JSON
            Query->>Query: Parse positives/total
            Query->>Cache: Store result
            Query->>Parse: Return formatted string
        end
    end
```

**Diagram: VirusTotal Integration with Rate Limiting**

**Implementation Details:**
- **Query Function:** `virustotal_query_hash(hashval, path)` [Noriben.py:460-557]()
  - Validates hash format (32, 40, or 64 hex chars) [Noriben.py:489-492]()
  - Checks cache first: `vt_results[hashval]` [Noriben.py:495-498]()
  - Rate limit handling: 60-second sleep on HTTP 204 [Noriben.py:514-517]()
  - Auto-submission: Calls `virustotal_upload_file()` on HTTP 404 [Noriben.py:519-525]()
  - Queue handling: 30-second sleep if analysis pending [Noriben.py:533-536]()
  - Result formatting: ` [VT: X/Y]` [Noriben.py:544-549]()
- **Upload Function:** `virustotal_upload_file(path)` [Noriben.py:434-457]()
  - Opens file in binary mode
  - POSTs to `/vtapi/v2/file/scan` endpoint
  - Returns boolean success indicator
- **Configuration:** Requires `config['virustotal_api_key']` [Noriben.py:1208-1212]()
  - Can be loaded from `virustotal.api` file
  - Sets `use_virustotal` global flag
- **Caching:** Two-level caching system
  - `vt_results` dict: Maps hash to formatted result string [Noriben.py:170]()
  - `vt_dump` list: Stores full JSON responses for debug output [Noriben.py:171](), [Noriben.py:1139-1144]()

**Sources:** [Noriben.py:434-557](), [Noriben.py:1208-1212]()

---

## Path Generalization System

The path generalization feature converts absolute paths to environment variable references for IOC portability:

```mermaid
graph LR
    subgraph "Initialization"
        INIT["generalize_vars_init()"]
        ENVLIST["envvar_list<br/>Predefined vars"]
        EXPAND["os.path.expandvars()"]
        PATHLIST["path_general_list<br/>Global state"]
    end
    
    subgraph "Application"
        CHECK["if config['generalize_paths']"]
        APPLY["generalize_var(path_string)"]
        REGEX["re.sub() replacement"]
    end
    
    subgraph "Example Transformation"
        BEFORE["C:\\Users\\Analyst\\AppData\\Roaming\\malware.exe"]
        AFTER["%UserProfile%\\AppData\\Roaming\\malware.exe"]
    end
    
    INIT --> ENVLIST
    ENVLIST --> EXPAND
    EXPAND --> PATHLIST
    
    PATHLIST --> CHECK
    CHECK -->|"True"| APPLY
    APPLY --> REGEX
    
    BEFORE --> REGEX
    REGEX --> AFTER
```

**Diagram: Path Generalization Mechanism**

### Implementation

**Initialization:** `generalize_vars_init()` [Noriben.py:356-394]()
- Builds `path_general_list` as ordered list of `[envvar, resolved_path]` tuples
- Environment variables: `%UserProfile%`, `%AppData%`, `%ProgramFiles%`, `%WinDir%`, etc.
- Special handling for `%ProgramFiles%`: Uses `%ProgramW6432%` on 64-bit systems [Noriben.py:385-386]()
- Escapes backslashes for regex: `.replace("\\", "\\\\")` [Noriben.py:388]()

**Application:** `generalize_var(path_string)` [Noriben.py:397-412]()
- Iterates through `path_general_list` in order (prioritized)
- Uses `re.sub()` to replace resolved paths with environment variables
- Called conditionally when `config['generalize_paths']` is True

**Usage Points in parse_csv():**
- Process command lines [Noriben.py:890-891]()
- File paths [Noriben.py:907-908](), [Noriben.py:925-926]()
- Renamed file paths [Noriben.py:962-964]()

**Rationale:**
Converts machine-specific paths to portable IOC format suitable for sharing across different analysis environments.

**Sources:** [Noriben.py:356-412](), [Noriben.py:890-964]()

---

## Post-Execution Script System

NoribenSandbox supports extensible post-execution scripts for custom data collection:

```mermaid
graph TB
    subgraph "Script Format"
        SCRIPT["postexec.txt<br/>UTF-8 text file"]
        COLLECT["collect <path><br/>Copy file to ZIP"]
        EXEC["exec <program> <args><br/>Run without waiting"]
        EXECWAIT["execwait <program> <args><br/>Run and wait"]
        SLEEP["sleep <seconds><br/>Delay execution"]
        COMMENT["# Comment<br/>Ignored lines"]
    end
    
    subgraph "Processing"
        PARSE["run_postexec_script()"]
        LINE_PROC["Line-by-line processing"]
        COPY_FUNC["copy_file_to_zip()"]
        EXEC_FUNC["execute()"]
    end
    
    SCRIPT --> PARSE
    PARSE --> LINE_PROC
    
    LINE_PROC --> COLLECT
    LINE_PROC --> EXEC
    LINE_PROC --> EXECWAIT
    LINE_PROC --> SLEEP
    LINE_PROC --> COMMENT
    
    COLLECT --> COPY_FUNC
    EXEC --> EXEC_FUNC
    EXECWAIT --> EXEC_FUNC
    SLEEP -.->|"time.sleep()"| LINE_PROC
    COMMENT -.->|"Skip"| LINE_PROC
```

**Diagram: Post-Execution Script Processing**

### Command Types

**`collect <file_path>`** [NoribenSandbox.py:495-500]()
- Extracts file from VM to analysis ZIP
- Two-step process: Copy to log folder, then add to ZIP [NoribenSandbox.py:557-563]()
- Handles system files that cannot be directly zipped

**`exec <program> <args>`** [NoribenSandbox.py:511-527]()
- Executes program in guest without waiting
- Uses `-noWait` flag for vmrun [NoribenSandbox.py:522]()
- Non-blocking execution

**`execwait <program> <args>`** [NoribenSandbox.py:511-527]()
- Executes program in guest and waits for completion
- Blocking execution [NoribenSandbox.py:523-524]()

**`sleep <seconds>`** [NoribenSandbox.py:502-509]()
- Pauses script processing
- Uses `time.sleep()` [NoribenSandbox.py:509]()

### Parser Implementation

**Function:** `run_postexec_script(postexec_script, cmd_base)` [NoribenSandbox.py:472-532]()
- Opens file with UTF-8 encoding [NoribenSandbox.py:485]()
- Skips empty lines and comments (lines starting with `#`) [NoribenSandbox.py:489-493]()
- Uses `shlex.split()` for proper argument parsing [NoribenSandbox.py:513]()
- Soft failure: Prints errors but continues processing [NoribenSandbox.py:499](), [NoribenSandbox.py:506](), [NoribenSandbox.py:518]()

### File Copy Mechanism

**Function:** `copy_file_to_zip(cmd_base, filename)` [NoribenSandbox.py:534-573]()
1. Verify file exists: `fileExistsInGuest` [NoribenSandbox.py:549-555]()
2. Copy to log folder: `xcopy.exe` [NoribenSandbox.py:557-563]()
3. Add to ZIP: Guest ZIP utility [NoribenSandbox.py:565-572]()

**Sources:** [NoribenSandbox.py:472-573]()

---

## Timing and Profiling Architecture

Both modules track execution metrics for performance analysis:

### Noriben.py Timing

```mermaid
graph LR
    subgraph "Time Tracking Variables"
        TIME_EXEC["time_exec<br/>Malware execution time"]
        TIME_PROC["time_process<br/>PML conversion time"]
        TIME_ANALYZE["time_analyze<br/>CSV parsing time"]
    end
    
    subgraph "Measurement Points"
        LAUNCH["launch_procmon_capture()<br/>time_exec = time.time()"]
        TERMINATE["terminate_procmon()<br/>time_exec = time.time() - time_exec"]
        CONV_START["process_pml_to_csv() start<br/>time_convert_start = time.time()"]
        CONV_END["process_pml_to_csv() end<br/>time_process = time.time() - time_convert_start"]
        PARSE_START["parse_csv() start<br/>time_parse_csv_start = time.time()"]
        PARSE_END["parse_csv() end<br/>time_analyze = time.time() - time_parse_csv_start"]
    end
    
    subgraph "Report Output"
        REPORT["report list<br/>-=] Execution time: X.XX seconds<br/>-=] Processing time: X.XX seconds<br/>-=] Analysis time: X.XX seconds"]
    end
    
    LAUNCH --> TIME_EXEC
    TERMINATE --> TIME_EXEC
    CONV_START --> TIME_PROC
    CONV_END --> TIME_PROC
    PARSE_START --> TIME_ANALYZE
    PARSE_END --> TIME_ANALYZE
    
    TIME_EXEC --> REPORT
    TIME_PROC --> REPORT
    TIME_ANALYZE --> REPORT
```

**Diagram: Noriben.py Timing Architecture**

**Global Variables:**
- `time_exec`: Duration of malware execution (PML capture active) [Noriben.py:174]()
- `time_process`: Duration of PML-to-CSV conversion [Noriben.py:175]()
- `time_analyze`: Duration of CSV parsing and event processing [Local variable in parse_csv]

**Measurement Points:**
1. Start: `launch_procmon_capture()` sets `time_exec = time.time()` [Noriben.py:817]()
2. Stop: `terminate_procmon()` calculates duration [Noriben.py:837]()
3. Conversion start: Local variable in `process_pml_to_csv()` [Noriben.py:787]()
4. Conversion end: Updates `time_process` global [Noriben.py:801-802]()
5. Parse start: Local variable in `parse_csv()` [Noriben.py:872]()
6. Parse end: Calculates `time_analyze` local [Noriben.py:1081](), [Noriben.py:1094-1095]()

**Report Output:** [Noriben.py:1089-1095]()
```
-=] Execution time: X.XX seconds
-=] Processing time: X.XX seconds
-=] Analysis time: X.XX seconds
```

### NoribenSandbox.py Timing

**Total Execution Timer:** [NoribenSandbox.py:718]()
- Measures total batch processing time in directory mode
- Starts: `exec_time = time.time()`
- Ends: `exec_time_diff = time.time() - exec_time` [Noriben.py:761-762]()
- Used for capacity planning and identifying execution issues

**Buffer Delays:**
- 2-second sleep in `execute()` to prevent hypervisor race conditions [NoribenSandbox.py:121]()
- 5-second sleep after file copy before Noriben execution [NoribenSandbox.py:341]()

**Sources:** [Noriben.py:174-175](), [Noriben.py:787-802](), [Noriben.py:817-837](), [Noriben.py:872-1095](), [NoribenSandbox.py:121](), [NoribenSandbox.py:341](), [NoribenSandbox.py:718-762]()

---

## Logging and Debug Architecture

### Debug Message Buffering System

```mermaid
sequenceDiagram
    participant Code as "Execution Code"
    participant LogFunc as "log_debug(msg)"
    participant Buffer as "debug_messages list"
    participant File as "debug_file (global)"
    participant Disk as "Noriben_*.log"
    
    Note over File: Initially None
    
    Code->>LogFunc: log_debug("Early message")
    LogFunc->>Buffer: Append to buffer
    
    Code->>LogFunc: log_debug("Another message")
    LogFunc->>Buffer: Append to buffer
    
    Note over Code: debug_file now set
    
    Code->>LogFunc: log_debug("First logged message")
    LogFunc->>File: Check if debug_file is set
    LogFunc->>Buffer: Check if buffer has messages
    LogFunc->>Disk: logging.basicConfig(filename=debug_file)
    
    loop For each buffered message
        LogFunc->>Disk: logging.debug(message)
    end
    
    LogFunc->>Buffer: Clear buffer (debug_messages = [])
    LogFunc->>Disk: logging.debug("First logged message")
    
    Code->>LogFunc: log_debug("Subsequent message")
    LogFunc->>Disk: logging.debug(message) directly
```

**Diagram: Debug Message Buffering Pattern**

### Implementation

**Function:** `log_debug(msg, override=False)` [Noriben.py:321-353]()

**Problem:** Debug filename not known until after initial logging calls during startup.

**Solution:** Buffering system with deferred file initialization
1. **Early Phase:** Messages appended to `debug_messages` list [Noriben.py:353]()
2. **Transition:** When `debug_file` is first set, initialize logging and flush buffer [Noriben.py:340-349]()
3. **Normal Phase:** Direct logging to file [Noriben.py:351]()

**Initialization Order:**
1. `main()` starts execution [Noriben.py:1156]()
2. Early `log_debug()` calls buffer messages [Noriben.py:1273](), [Noriben.py:1284]()
3. Session ID generated [Noriben.py:1367]()
4. `debug_file` path constructed [Noriben.py:1371]()
5. Next `log_debug()` call triggers buffer flush [Noriben.py:340-349]()

**Configuration:**
- Controlled by `config['debug']` flag [Noriben.py:339]()
- Can be overridden with `override=True` parameter [Noriben.py:339]()
- Uses standard `logging` library with UTF-8 encoding [Noriben.py:344]()

### Debug Output Destinations

**Noriben.py:**
- Standard output: Configuration summary [Noriben.py:1292-1294]()
- Debug log file: All debug messages [Noriben.py:344-351]()
- VirusTotal JSON dump: Full API responses [Noriben.py:1139-1144]()

**NoribenSandbox.py:**
- Standard output: Command execution if `debug` is True [NoribenSandbox.py:119-120]()
- Standard output: Magic results [NoribenSandbox.py:466-467]()
- Standard output: Post-exec script lines [NoribenSandbox.py:487-488]()

**Sources:** [Noriben.py:321-353](), [Noriben.py:1139-1144](), [Noriben.py:1292-1294](), [NoribenSandbox.py:119-120]()

---

