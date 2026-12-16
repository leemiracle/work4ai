<!-- source: DeepWiki mcp.deepwiki.com · repo Rurik/Noriben · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Noriben.py](Noriben.py)
- [README.md](README.md)
- [images/noriben_logo.png](images/noriben_logo.png)

</details>



## Purpose and Scope

Noriben is a Python-based malware analysis sandbox that automates the collection, filtering, and reporting of Windows system activity. It orchestrates Sysinternals Procmon to capture runtime indicators of malware behavior and generates human-readable reports highlighting processes, files, registry modifications, and network connections.

This document provides a high-level overview of Noriben's architecture, core components, and execution workflows. For detailed information on specific subsystems:
- Installation and setup instructions: see [Installation and Prerequisites](#2.1)
- Core analysis engine internals: see [Core Analysis Engine](#3)
- Automation and VM management: see [Automated Sandbox System](#5)
- Configuration options: see [Configuration System](#4)
- Output formats and interpretation: see [Analysis Output and Reports](#6)

**Sources:** [README.md:1-105](), [Noriben.py:1-125]()

---

## System Architecture

Noriben consists of three operational layers that work together to provide comprehensive malware analysis capabilities:

```mermaid
graph TB
    subgraph "Core Analysis Layer"
        Noriben["Noriben.py<br/>Core Analysis Engine"]
        Procmon["Procmon.exe<br/>System Monitor"]
        PML["PML Files<br/>Binary Logs"]
        CSV["CSV Files<br/>Parsed Events"]
    end
    
    subgraph "Automation Layer"
        NoribenSandbox["NoribenSandbox.py"]
        ShellScript["NoribenSandbox.sh"]
        BatchScript["NoribenSandbox.bat"]
    end
    
    subgraph "Virtual Infrastructure"
        VMware["VMware Workstation"]
        VirtualBox["VirtualBox"]
        GuestVM["Windows Guest VM"]
    end
    
    subgraph "External Services"
        YARA["YARA Engine<br/>yara_import_rules()"]
        VirusTotal["VirusTotal API<br/>virustotal_query_hash()"]
    end
    
    subgraph "Configuration"
        NoribenConfig["Noriben.config"]
        ProcmonConfig["ProcmonConfiguration.pmc"]
    end
    
    subgraph "Output"
        TxtReport["Text Report<br/>*.txt"]
        CsvReport["CSV Report<br/>*.csv"]
        Timeline["Timeline<br/>*_timeline.csv"]
        ZipArchive["_NoribenReport.zip"]
    end
    
    NoribenConfig -.->|"read_config()"| Noriben
    ProcmonConfig -.->|Filters| Procmon
    
    NoribenSandbox -->|"VM Controls"| VMware
    NoribenSandbox -->|"VM Controls"| VirtualBox
    ShellScript -->|"vmrun"| VMware
    BatchScript -->|"vmrun"| VMware
    
    VMware --> GuestVM
    VirtualBox --> GuestVM
    
    GuestVM --> Noriben
    GuestVM --> Procmon
    
    Noriben -->|"launch_procmon_capture()"| Procmon
    Noriben -->|"terminate_procmon()"| Procmon
    Procmon --> PML
    
    Noriben -->|"process_pml_to_csv()"| CSV
    PML -.-> CSV
    
    Noriben -->|"yara_filescan()"| YARA
    Noriben -->|"virustotal_query_hash()"| VirusTotal
    
    Noriben -->|"parse_csv()"| TxtReport
    Noriben -->|"parse_csv()"| CsvReport
    Noriben -->|"parse_csv()"| Timeline
    
    TxtReport --> ZipArchive
    CsvReport --> ZipArchive
    Timeline --> ZipArchive
    PML --> ZipArchive
```

**Architecture Overview: Core Components and Data Flow**

This architecture separates concerns into distinct layers: the **Core Analysis Layer** performs actual monitoring and reporting, the **Automation Layer** manages VM lifecycle for unattended operation, the **Virtual Infrastructure** provides isolated execution environments, and **External Services** enrich analysis with threat intelligence.

**Sources:** [Noriben.py:1-1461](), [README.md:12-16]()

---

## Core Components

### Noriben.py - Core Analysis Engine

The primary analysis engine resides in `Noriben.py` and implements the complete monitoring and reporting pipeline. Key functional areas include:

| Component | Functions | Purpose |
|-----------|-----------|---------|
| **Procmon Orchestration** | `launch_procmon_capture()`, `terminate_procmon()`, `process_pml_to_csv()` | Controls Procmon lifecycle and log conversion |
| **CSV Parsing** | `parse_csv()` | Processes Procmon events and applies filtering |
| **Filtering System** | `approvelist_scan()`, multiple approvelist globals | Reduces noise from benign system activity |
| **Enrichment** | `yara_filescan()`, `virustotal_query_hash()`, `hash_file()` | Adds threat intelligence to findings |
| **Path Generalization** | `generalize_vars_init()`, `generalize_var()` | Converts absolute paths to environment variables |
| **Output Generation** | `parse_csv()` report generation | Creates TXT, CSV, and timeline reports |

**Sources:** [Noriben.py:774-1461](), [Noriben.py:127-188]()

### Configuration System

Configuration is managed through two primary files:

- **Noriben.config**: Runtime settings, paths, timeouts, and approvelist filters ([Noriben.py:225-272]())
- **ProcmonConfiguration.pmc**: Procmon-level event filters applied during capture ([Noriben.py:1232-1256]())

The `read_config()` function parses these files at startup, with command-line arguments taking precedence over configuration file values.

**Sources:** [Noriben.py:225-272]()

### Automation Scripts

Three automation scripts provide VM management across different platforms:

- **NoribenSandbox.py**: Cross-platform Python script supporting VMware and VirtualBox
- **NoribenSandbox.sh**: Unix shell script for VMware on macOS/Linux
- **NoribenSandbox.bat**: Windows batch script for VMware

All automation scripts implement the same workflow: revert VM snapshot, start VM, copy malware, execute Noriben, retrieve results, and capture screenshots.

**Sources:** [README.md:32-36]()

---

## Execution Modes

Noriben operates in two distinct modes depending on the analysis workflow:

```mermaid
flowchart TD
    Start([Malware Sample])
    
    Start --> ModeSelect{Execution Mode?}
    
    ModeSelect -->|Manual| ManualPath[Direct Noriben.py Execution]
    ModeSelect -->|Automated| AutoPath[NoribenSandbox Scripts]
    
    ManualPath --> ManualSetup["1. Install Procmon on Analysis System<br/>2. Configure Noriben.config<br/>3. Optionally configure PMC filters"]
    
    ManualSetup --> ManualExec["Execute: python Noriben.py --cmd malware.exe"]
    
    ManualExec --> ManualMonitor["main() -> launch_procmon_capture()<br/>Procmon captures system events"]
    
    ManualMonitor --> ManualWait["Timeout or Ctrl+C"]
    
    ManualWait --> ManualTerminate["terminate_procmon()"]
    
    ManualTerminate --> ManualProcess["process_pml_to_csv()<br/>parse_csv()"]
    
    ManualProcess --> ManualOutput["Local TXT/CSV/Timeline files"]
    
    AutoPath --> AutoSetup["1. Configure VM in hypervisor<br/>2. Create clean baseline snapshot<br/>3. Install Noriben + Procmon in guest<br/>4. Configure Noriben.config"]
    
    AutoSetup --> AutoExec["Execute: python NoribenSandbox.py -f malware.exe"]
    
    AutoExec --> AutoRevert["Revert VM to baseline snapshot"]
    
    AutoRevert --> AutoStart["Start VM via vmrun/VBoxManage"]
    
    AutoStart --> AutoCopy["Copy malware to guest VM"]
    
    AutoCopy --> AutoRun["Execute Noriben in guest via RunProgramInGuest"]
    
    AutoRun --> AutoWait["Wait for configured timeout_seconds"]
    
    AutoWait --> AutoRetrieve["Copy _NoribenReport.zip from guest"]
    
    AutoRetrieve --> AutoScreenshot["Capture VM screenshot"]
    
    AutoScreenshot --> AutoOutput["Host-side ZIP archive with all reports"]
    
    ManualOutput --> Analysis[Analyst Review]
    AutoOutput --> Analysis
```

**Execution Mode Comparison**

### Manual Mode
Used for interactive analysis where the analyst needs control over malware execution. Key characteristics:
- Direct execution of `Noriben.py` on the analysis system
- Analyst manually starts malware after Procmon begins capturing
- Suitable for debugging, testing command-line variations, or stepping through code
- Reports generated locally on the analysis system
- Entry point: `main()` function [Noriben.py:1156-1460]()

### Automated Mode
Used for high-volume batch processing with minimal human intervention. Key characteristics:
- Automation script manages entire workflow including VM lifecycle
- Malware copied to guest and executed automatically
- VM reverted to clean state between samples
- Results packaged as ZIP and retrieved to host
- Enables screenshot capture for visual confirmation
- Entry point: `NoribenSandbox.py` automation layer

**Sources:** [Noriben.py:1156-1460](), [README.md:32-36]()

---

## Data Processing Pipeline

The following diagram shows how raw system events flow through Noriben's processing stages:

```mermaid
flowchart LR
    subgraph "Capture Phase"
        Malware["Malware Execution"]
        ProcmonCapture["Procmon Capture<br/>launch_procmon_capture()"]
        PMLFile["Binary PML File<br/>Noriben_*.pml"]
    end
    
    subgraph "Conversion Phase"
        Convert["PML to CSV Conversion<br/>process_pml_to_csv()"]
        CSVFile["Parsed CSV File<br/>Noriben_*.csv"]
    end
    
    subgraph "Filtering Phase"
        ParseCSV["CSV Parsing<br/>parse_csv()"]
        ApprovelistScan["Event Filtering<br/>approvelist_scan()"]
        Categorize["Event Categorization<br/>process/file/reg/net"]
    end
    
    subgraph "Enrichment Phase"
        HashCalc["File Hashing<br/>hash_file()"]
        YARAScan["YARA Scanning<br/>yara_filescan()"]
        VTQuery["VirusTotal Query<br/>virustotal_query_hash()"]
    end
    
    subgraph "Output Phase"
        Aggregate["Aggregate Events"]
        Format["Format Reports"]
        TxtOut["Text Report<br/>*.txt"]
        CSVOut["CSV Report<br/>*.csv"]
        TimelineOut["Timeline<br/>*_timeline.csv"]
    end
    
    Malware --> ProcmonCapture
    ProcmonCapture --> PMLFile
    PMLFile --> Convert
    Convert --> CSVFile
    CSVFile --> ParseCSV
    ParseCSV --> ApprovelistScan
    ApprovelistScan --> Categorize
    Categorize --> HashCalc
    HashCalc --> YARAScan
    YARAScan --> VTQuery
    VTQuery --> Aggregate
    Aggregate --> Format
    Format --> TxtOut
    Format --> CSVOut
    Format --> TimelineOut
```

**Data Processing Pipeline Stages**

### 1. Capture Phase
Procmon monitors all system activity and writes binary event logs to a PML file. The `launch_procmon_capture()` function starts Procmon with the specified backing file and optional PMC filter configuration.

### 2. Conversion Phase
The `process_pml_to_csv()` function invokes Procmon's command-line conversion capability to transform the binary PML into CSV format suitable for parsing.

### 3. Filtering Phase
The `parse_csv()` function iterates through CSV rows and applies multiple approvelist filters to remove benign system activity. Events are categorized into process creation, file operations, registry modifications, and network activity.

### 4. Enrichment Phase
Remaining events are enriched with additional context:
- File hashes computed via `hash_file()` using configurable algorithm (MD5/SHA1/SHA256)
- YARA signature matches via `yara_filescan()` if rules are configured
- VirusTotal reputation scores via `virustotal_query_hash()` if API key is available

### 5. Output Phase
Enriched events are aggregated by type and formatted into three output files:
- Human-readable text report with categorized sections
- CSV file with all filtered events for machine processing
- Timeline CSV showing chronological event sequence

**Sources:** [Noriben.py:774-848](), [Noriben.py:850-1153](), [Noriben.py:704-721](), [Noriben.py:560-641](), [Noriben.py:434-558]()

---

## Key Features and Capabilities

### Approvelist Filtering System

Noriben implements a multi-tier filtering system to reduce false positives from legitimate system activity:

| Approvelist Type | Global Variable | Purpose |
|------------------|----------------|---------|
| `global_approvelist` | Applied to all events | Filters common Windows system processes |
| `file_approvelist` | File operations | Filters system file paths and directories |
| `reg_approvelist` | Registry operations | Filters benign registry keys |
| `cmd_approvelist` | Process creation | Filters legitimate command lines |
| `net_approvelist` | Network operations | Filters trusted network destinations |
| `hash_approvelist` | File hashes | Filters known-good file hashes |

Approvelists are defined in `Noriben.config` and can be extended via command-line arguments.

**Sources:** [Noriben.py:179-185](), [Noriben.py:253-263](), [Noriben.py:750-772]()

### Path Generalization

The path generalization feature converts absolute file paths to environment variable representations for portable Indicator of Compromise (IOC) development. For example:
- `C:\Users\analyst\AppData\Roaming\malware.exe` → `%AppData%\malware.exe`
- `C:\Program Files\Common Files\evil.dll` → `%CommonProgramFiles%\evil.dll`

This is implemented by `generalize_vars_init()` which builds a mapping table of environment variables, and `generalize_var()` which applies the substitutions.

**Sources:** [Noriben.py:356-413](), [README.md:50-51]()

### External Service Integration

#### YARA Pattern Matching
When a YARA rules folder is specified via `--yara` or in configuration:
1. `yara_import_rules()` loads and validates all `.yar` files [Noriben.py:580-613]()
2. `yara_filescan()` scans each created file against loaded rules [Noriben.py:615-641]()
3. Matches are appended to file event output with `[YARA: rule_name]` notation

#### VirusTotal Integration
When a VirusTotal API key is provided:
1. File hashes are computed for each created file [Noriben.py:704-721]()
2. `virustotal_query_hash()` queries VT API for detection counts [Noriben.py:460-558]()
3. Results are cached in `vt_results` dictionary to avoid duplicate queries
4. Detection ratios are appended to output as `[VT: positives/total]`
5. Rate limiting is automatically handled with 60-second sleep on HTTP 429

**Sources:** [Noriben.py:560-641](), [Noriben.py:434-558](), [README.md:42-46]()

### Re-analysis Capabilities

Noriben can re-analyze previously captured logs without re-executing malware:

- **PML Re-analysis**: `--pml <file>` converts and parses an existing PML file [Noriben.py:1297-1331]()
- **CSV Re-analysis**: `--csv <file>` re-parses an existing CSV with updated filters or enrichments [Noriben.py:1333-1356]()

This enables iterative filter refinement and integration of new YARA rules or VirusTotal results without recapturing system activity.

**Sources:** [Noriben.py:1297-1356]()

---

## Error Handling and Codes

Noriben implements a structured error handling system through the `noriben_errors` dictionary. Each error code corresponds to a specific failure condition:

```python
noriben_errors = {
    0: 'Successful execution',
    1: 'PML file was not found',
    2: 'Unable to find procmon.exe',
    3: 'Unable to create output directory',
    4: 'Windows is refusing execution based upon permissions',
    5: 'Could not create CSV',
    6: 'Could not find malware file',
    7: 'Error converting PML to CSV',
    8: 'Error creating PML',
    # ... additional codes
}
```

The `terminate_self()` function handles graceful shutdown with appropriate error codes and optional troubleshooting pause.

**Sources:** [Noriben.py:191-223](), [Noriben.py:304-319]()

---

## System Requirements

### Guest VM Requirements
- Windows operating system (any version supporting Procmon)
- Sysinternals Procmon.exe or Procmon64.exe
- Python 3.x with `configparser` module
- Optional: YARA-Python for signature scanning
- Optional: `requests` module for VirusTotal integration

### Host Requirements (for Automation)
- VMware Workstation/Fusion with `vmrun` CLI utility, or
- VirtualBox with `VBoxManage` CLI utility
- Python 3.x for running `NoribenSandbox.py`
- Baseline VM snapshot with Noriben and Procmon pre-installed

**Sources:** [README.md:25-26](), [Noriben.py:143-165](), [Noriben.py:1169-1171]()

---

## Next Steps

This overview establishes the foundational architecture and workflows. For detailed information on specific subsystems:

- **Getting Started**: [Installation and Prerequisites](#2.1), [Quick Start - Manual Analysis](#2.2), [Quick Start - Automated Sandbox](#2.3)
- **Core Engine Details**: [Command-Line Interface](#3.1), [Analysis Pipeline](#3.2), [Event Processing and Filtering](#3.3)
- **Configuration**: [Noriben.config Reference](#4.1), [Approvelist System](#4.2), [Procmon Filter Configuration](#4.3)
- **Automation**: [NoribenSandbox.py](#5.1), [VM Lifecycle Management](#5.2), [Hypervisor Support](#5.3)
- **Output Analysis**: [Report Formats](#6.1), [Interpreting Results](#6.3), [Example Analysis Walkthrough](#6.4)

**Sources:** [README.md:1-105](), [Noriben.py:1-1461]()

---

