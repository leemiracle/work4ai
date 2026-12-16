# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Noriben.config](Noriben.config)
- [README.md](README.md)
- [images/noriben_logo.png](images/noriben_logo.png)

</details>



This document provides an overview of how to begin using Noriben for malware analysis. It covers the two primary operational modes, core components required, and guides you to the appropriate detailed setup instructions based on your use case.

For detailed installation steps and system requirements, see [Installation and Prerequisites](#2.1). For step-by-step execution tutorials, see [Quick Start - Manual Analysis](#2.2) or [Quick Start - Automated Sandbox](#2.3).

---

## Operational Modes

Noriben supports two distinct operational modes, each suited to different analysis scenarios:

| Mode | Primary Script | Use Case | VM Required |
|------|---------------|----------|-------------|
| **Manual Analysis** | `Noriben.py` | Interactive malware analysis, debugging, single samples | No |
| **Automated Sandbox** | `NoribenSandbox.py`, `NoribenSandbox.sh`, `NoribenSandbox.bat` | Bulk processing, unattended analysis, multiple samples | Yes |

**Manual Analysis** executes `Noriben.py` directly on a system (typically a Windows VM where you're working interactively). This mode is appropriate when you need to:
- Step through malware in a debugger
- Provide specific command-line arguments or user interaction
- Analyze a single sample with full control

**Automated Sandbox** uses wrapper scripts (`NoribenSandbox.py` or platform-specific alternatives) to orchestrate VM lifecycle management, file transfers, and `Noriben.py` execution without manual intervention. This mode is appropriate when you need to:
- Process multiple samples sequentially
- Maintain consistent analysis environments through snapshot reversion
- Retrieve results automatically to the host machine

Sources: [README.md:13-16](), [README.md:32-36]()

---

## Mode Selection Decision Flow

```mermaid
flowchart TD
    START["Analysis Task"] --> Q1{"Analyzing multiple<br/>samples?"}
    
    Q1 -->|Yes| Q2{"Need VM<br/>automation?"}
    Q1 -->|No| Q3{"Interactive<br/>debugging needed?"}
    
    Q2 -->|Yes| AUTO["Automated Mode"]
    Q2 -->|No| MANUAL_BATCH["Manual Mode<br/>with --timeout"]
    
    Q3 -->|Yes| MANUAL_INT["Manual Mode<br/>Interactive"]
    Q3 -->|No| Q4{"Sample needs<br/>specific arguments?"}
    
    Q4 -->|Yes| MANUAL_CMD["Manual Mode<br/>with --cmd"]
    Q4 -->|No| AUTO_SIMPLE["Either Mode<br/>Auto recommended"]
    
    AUTO --> SCRIPT_CHOICE{"Host OS?"}
    SCRIPT_CHOICE -->|"Windows/Mac/Linux"| SANDBOX_PY["NoribenSandbox.py<br/>Python Script"]
    SCRIPT_CHOICE -->|"macOS/Linux"| SANDBOX_SH["NoribenSandbox.sh<br/>Shell Script"]
    SCRIPT_CHOICE -->|"Windows"| SANDBOX_BAT["NoribenSandbox.bat<br/>Batch Script"]
    
    MANUAL_INT --> NORIBEN["Noriben.py<br/>Direct execution"]
    MANUAL_CMD --> NORIBEN
    MANUAL_BATCH --> NORIBEN
    AUTO_SIMPLE --> SANDBOX_PY
    
    SANDBOX_PY --> SETUP_AUTO["Setup: VM snapshot,<br/>config file"]
    SANDBOX_SH --> SETUP_AUTO
    SANDBOX_BAT --> SETUP_AUTO
    
    NORIBEN --> SETUP_MANUAL["Setup: Procmon,<br/>Noriben.config"]
    
    style AUTO fill:#f9f9f9
    style MANUAL_INT fill:#f9f9f9
    style MANUAL_CMD fill:#f9f9f9
    style SANDBOX_PY fill:#e0e0e0
    style NORIBEN fill:#e0e0e0
```

Sources: [README.md:13-16](), [README.md:32-36](), [README.md:48-51]()

---

## Core Components

Regardless of operational mode, Noriben requires these core components:

### Essential Components

```mermaid
graph TB
    subgraph "Always Required"
        PROCMON["procmon.exe or procmon64.exe<br/>SysInternals Process Monitor"]
        NORIBEN_PY["Noriben.py<br/>Core analysis engine"]
        PYTHON["Python 3.x<br/>Runtime environment"]
    end
    
    subgraph "Configuration Files"
        CONFIG["Noriben.config<br/>[Noriben] section"]
        PMC["ProcmonConfiguration.pmc<br/>Procmon filter presets"]
    end
    
    subgraph "Optional Integrations"
        YARA["YARA Rules<br/>--yara parameter"]
        VT_API["virustotal.api<br/>API key file"]
        HASH["Hash whitelist<br/>--hash parameter"]
    end
    
    NORIBEN_PY --> PROCMON
    NORIBEN_PY --> CONFIG
    PROCMON --> PMC
    
    NORIBEN_PY -.->|Optional| YARA
    NORIBEN_PY -.->|Optional| VT_API
    NORIBEN_PY -.->|Optional| HASH
    
    PYTHON --> NORIBEN_PY
```

### Automated Mode Additional Requirements

```mermaid
graph TB
    subgraph "Automation Scripts"
        SANDBOX_PY["NoribenSandbox.py<br/>Main automation script"]
        SANDBOX_SH["NoribenSandbox.sh<br/>Unix alternative"]
        SANDBOX_BAT["NoribenSandbox.bat<br/>Windows alternative"]
    end
    
    subgraph "Hypervisor Layer"
        VMRUN["vmrun executable<br/>VMware CLI tool"]
        VBOXMANAGE["VBoxManage executable<br/>VirtualBox CLI tool"]
    end
    
    subgraph "Configuration"
        CONFIG_HOST["Noriben.config<br/>[Noriben_host] section"]
        SNAPSHOT["VM Snapshot<br/>Clean baseline state"]
    end
    
    subgraph "Guest VM Components"
        GUEST_WIN["Windows Guest OS"]
        GUEST_NORIBEN["Noriben.py in guest"]
        GUEST_PROCMON["procmon.exe in guest"]
    end
    
    SANDBOX_PY --> CONFIG_HOST
    SANDBOX_PY -->|"vm_hypervisor='vmw'"| VMRUN
    SANDBOX_PY -->|"vm_hypervisor='vbox'"| VBOXMANAGE
    
    SANDBOX_SH --> VMRUN
    SANDBOX_BAT --> VMRUN
    
    VMRUN --> SNAPSHOT
    VBOXMANAGE --> SNAPSHOT
    
    SNAPSHOT --> GUEST_WIN
    GUEST_WIN --> GUEST_NORIBEN
    GUEST_WIN --> GUEST_PROCMON
    
    CONFIG_HOST --> VMRUN
    CONFIG_HOST --> VBOXMANAGE
```

Sources: [README.md:25](), [Noriben.config:1-16](), [Noriben.config:18-52]()

---

## Configuration File Structure

The `Noriben.config` file contains two primary sections:

| Section | Used By | Purpose | Key Settings |
|---------|---------|---------|--------------|
| `[Noriben]` | `Noriben.py` | Core analysis settings | `procmon`, `timeout_seconds`, `generalize_paths`, `yara_folder`, `virustotal_api_key` |
| `[Noriben_host]` | `NoribenSandbox.py` | VM automation settings | `vm_user`, `vm_pass`, `vmrun`, `vmx`, `vboxmanage`, `vbox_uuid` |
| `[Filters]` | `Noriben.py` | Event filtering rules | `global_approvelist`, `cmd_approvelist`, `file_approvelist`, `reg_approvelist`, `net_approvelist`, `hash_approvelist` |

### Configuration Loading Precedence

```mermaid
flowchart LR
    DEFAULT["Default Values<br/>Noriben.config<br/>[Noriben] section"] --> OVERRIDE1["User Config File<br/>--filter parameter<br/>Custom .config"]
    
    OVERRIDE1 --> OVERRIDE2["Command-Line Arguments<br/>--timeout, --yara, etc."]
    
    OVERRIDE2 --> RUNTIME["Runtime Configuration<br/>Used by Noriben.py"]
    
    NOTE1["Lowest Priority"] -.-> DEFAULT
    NOTE2["Highest Priority"] -.-> OVERRIDE2
    
    style OVERRIDE2 fill:#e0e0e0
```

Sources: [Noriben.config:1-16](), [Noriben.config:18-39](), [Noriben.config:55-336]()

---

## Minimum Requirements Summary

### For Manual Analysis

| Component | Location | Reference |
|-----------|----------|-----------|
| **Operating System** | Windows VM or physical system | Guest environment |
| **Python** | 3.x interpreter | Runtime for `Noriben.py` |
| **Procmon** | `procmon.exe` or `procmon64.exe` | [Noriben.config:2]() |
| **Noriben Script** | `Noriben.py` | Core analysis engine |
| **Configuration** | `Noriben.config` | [Noriben] section required |

### For Automated Sandbox Analysis

All manual analysis requirements plus:

| Component | Location | Reference |
|-----------|----------|-----------|
| **Host OS** | Windows, macOS, or Linux | Where automation scripts run |
| **Hypervisor** | VMware Workstation/Fusion or VirtualBox | VM management |
| **Automation Script** | `NoribenSandbox.py` (recommended) | Cross-platform automation |
| **VM Configuration** | `Noriben.config` [Noriben_host] section | [Noriben.config:18-52]() |
| **VM Snapshot** | Clean baseline snapshot name | Referenced in config |
| **Guest Setup** | Noriben.py + Procmon installed in VM | Same as manual requirements |

Sources: [README.md:25](), [README.md:32-36](), [Noriben.config:1-52]()

---

## Execution Entry Points

The following table maps user actions to the actual script entry points:

| Scenario | Script to Execute | Typical Command |
|----------|-------------------|-----------------|
| Manual interactive analysis | `Noriben.py` | `python Noriben.py` (then Ctrl-C to stop) |
| Manual timed analysis | `Noriben.py` | `python Noriben.py --cmd "malware.exe" -t 300` |
| Automated single sample | `NoribenSandbox.py` | `python NoribenSandbox.py -f malware.exe` |
| Automated batch processing | `NoribenSandbox.py` | `python NoribenSandbox.py -d malware_folder/` |
| Unix shell automation | `NoribenSandbox.sh` | `./NoribenSandbox.sh malware.exe` |
| Windows batch automation | `NoribenSandbox.bat` | `NoribenSandbox.bat malware.exe` |

Sources: [README.md:54-80]()

---

## Basic Execution Flow

### Manual Mode Execution Sequence

```mermaid
sequenceDiagram
    participant User
    participant Noriben["Noriben.py"]
    participant Config["Noriben.config<br/>[Noriben]"]
    participant Procmon["procmon.exe"]
    participant Malware
    
    User->>Config: Read configuration
    Config-->>User: timeout_seconds, procmon path
    
    User->>Noriben: Execute: python Noriben.py --cmd "malware.exe"
    activate Noriben
    
    Noriben->>Config: Load settings
    Config-->>Noriben: generalize_paths, yara_folder, etc.
    
    Noriben->>Procmon: Launch with filters
    Note over Procmon: ProcmonConfiguration.pmc applied
    activate Procmon
    
    Noriben->>Malware: Execute via --cmd parameter
    Note over Malware,Procmon: Activity captured for timeout_seconds
    
    Procmon->>Procmon: Capture system events
    
    Noriben->>Procmon: Terminate capture
    deactivate Procmon
    
    Procmon-->>Noriben: Noriben_*.pml file
    
    Noriben->>Noriben: Convert PML to CSV
    Noriben->>Noriben: Parse and filter events
    Noriben->>Noriben: Apply approvelists
    
    Noriben->>User: Generate reports:<br/>Noriben_*.txt<br/>Noriben_*.csv<br/>Noriben_*_timeline.csv
    deactivate Noriben
```

### Automated Mode Execution Sequence

```mermaid
sequenceDiagram
    participant User
    participant Sandbox["NoribenSandbox.py"]
    participant Config["Noriben.config<br/>[Noriben_host]"]
    participant Hypervisor["vmrun or VBoxManage"]
    participant VM["Guest VM"]
    participant Noriben["Noriben.py in guest"]
    
    User->>Sandbox: Execute: python NoribenSandbox.py -f malware.exe
    activate Sandbox
    
    Sandbox->>Config: Load VM configuration
    Config-->>Sandbox: vmrun path, vmx path, vm_user, vm_pass
    
    Sandbox->>Hypervisor: Revert to snapshot
    Hypervisor->>VM: Restore clean state
    
    Sandbox->>Hypervisor: Start VM
    activate VM
    
    Sandbox->>VM: Copy malware.exe via vmrun copyFileFromHostToGuest
    
    Sandbox->>VM: Execute Noriben.py via vmrun runProgramInGuest
    activate Noriben
    
    Note over Noriben,VM: Noriben.py runs malware<br/>and captures activity
    
    Noriben->>VM: Generate reports
    deactivate Noriben
    
    VM->>VM: Create _NoribenReport.zip
    
    Sandbox->>VM: Copy ZIP to host via vmrun copyFileFromGuestToHost
    VM-->>Sandbox: _NoribenReport.zip
    
    Sandbox->>User: Report available on host
    deactivate VM
    deactivate Sandbox
```

Sources: [README.md:32-36](), [README.md:48-51]()

---

## Quick Reference: What Goes Where

### File Locations for Manual Analysis

| File | Location | Purpose |
|------|----------|---------|
| `Noriben.py` | Same directory as malware (or specify path) | Main analysis script |
| `Noriben.config` | Same directory as `Noriben.py` | Configuration file read by script |
| `procmon.exe` | Path specified in [Noriben.config:2]() | System monitoring tool |
| `ProcmonConfiguration.pmc` | Path specified via `--filter` or default | Procmon filter presets |
| Malware sample | Specified via `--cmd` parameter | File to analyze |
| Output reports | Current directory or `--output` parameter | Results destination |

### File Locations for Automated Sandbox

| File | Host or Guest | Location | Purpose |
|------|---------------|----------|---------|
| `NoribenSandbox.py` | Host | Anywhere on host | Automation orchestrator |
| `Noriben.config` | Host | Same directory as `NoribenSandbox.py` | Both [Noriben] and [Noriben_host] sections |
| `Noriben.py` | Guest | Specified in [Noriben.config:24-25]() | Copied to guest if using --update |
| `procmon.exe` | Guest | Path in guest's `Noriben.config` | Must be pre-installed in VM |
| `ProcmonConfiguration.pmc` | Guest | Specified in [Noriben.config:27]() | Pre-configured in VM |
| Malware sample | Host initially | Specified via `-f` or `-d` parameter | Copied to guest automatically |
| Output ZIP | Guest → Host | Retrieved to malware directory on host | `_NoribenReport.zip` |

Sources: [Noriben.config:2](), [Noriben.config:24-35]()

---

## Next Steps

Choose your path based on your operational mode:

1. **New Installation**: Start with [Installation and Prerequisites](#2.1) to set up your environment
2. **Manual Analysis**: Proceed to [Quick Start - Manual Analysis](#2.2) for interactive single-sample analysis
3. **Automated Sandbox**: Proceed to [Quick Start - Automated Sandbox](#2.3) for VM-based batch processing

For detailed configuration options after initial setup, see [Configuration System](#4).

Sources: [README.md:1-105](), [Noriben.config:1-336]()

---

# Page: Installation and Prerequisites

# Installation and Prerequisites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Noriben.config](Noriben.config)
- [Noriben.py](Noriben.py)
- [README.md](README.md)
- [images/noriben_logo.png](images/noriben_logo.png)

</details>



This document covers the system requirements, dependencies, and installation procedures for Noriben. It explains both **manual analysis mode** (running Noriben.py directly in a Windows environment) and **automated sandbox mode** (using NoribenSandbox scripts to orchestrate VM-based analysis). For operational details on actually running analyses, see [Quick Start - Manual Analysis](#2.2) and [Quick Start - Automated Sandbox](#2.3).

---

## System Requirements

Noriben operates in two distinct modes with different requirements:

| Component | Manual Mode | Automated Mode |
|-----------|-------------|----------------|
| **Guest OS** | Windows (any version with Procmon support) | Windows (any version with Procmon support) |
| **Host OS** | Windows only | Windows, macOS, or Linux |
| **Python Version** | 3.x (required) | 3.x (required) |
| **Virtualization** | Not required | VMware or VirtualBox |
| **Network Access** | Optional (for VirusTotal/YARA) | Optional (for VirusTotal/YARA) |

**Sources:** [Noriben.py:1-5](), [Noriben.py:169-171](), [README.md:13-14]()

---

## Core Dependencies

### Python 3.x

Noriben requires Python 3.x. Python 2.x support was removed in version 1.8.0.

```mermaid
graph TD
    subgraph "Python Version Check"
        MAIN["main()"]
        CHECK["sys.version_info check"]
        TERMINATE["terminate_self(10)"]
        CONTINUE["Continue execution"]
    end
    
    MAIN --> CHECK
    CHECK -->|"< Python 3.0"| TERMINATE
    CHECK -->|">= Python 3.0"| CONTINUE
    
    style TERMINATE fill:#ffcccc
```

**Version Validation Location:** The check occurs at [Noriben.py:1169-1171]() where the script verifies `sys.version_info < (3, 0)` and exits with error code 10 if using Python 2.

**Sources:** [Noriben.py:1169-1171](), [Noriben.py:202]()

### Procmon.exe (SysInternals Process Monitor)

Process Monitor is the core capture engine that Noriben orchestrates. It must be present on the Windows system where analysis occurs.

```mermaid
graph LR
    subgraph "Procmon Discovery Process"
        CONFIG["config['procmon']"]
        CHECK_FUNC["check_procmon()"]
        LOC1["Configured Path"]
        LOC2["System PATH"]
        LOC3["script_cwd"]
        FOUND["Procmon executable"]
        ERROR["Error 2: Unable to find procmon.exe"]
    end
    
    CHECK_FUNC --> LOC1
    CHECK_FUNC --> LOC2
    CHECK_FUNC --> LOC3
    CONFIG --> LOC1
    
    LOC1 -->|"file_exists()"| FOUND
    LOC2 -->|"file_exists()"| FOUND
    LOC3 -->|"file_exists()"| FOUND
    
    LOC1 -->|"Not found"| LOC2
    LOC2 -->|"Not found"| LOC3
    LOC3 -->|"Not found"| ERROR
```

**Discovery Logic:** The function `check_procmon()` [Noriben.py:679-701]() searches for Procmon in the following order:
1. Path specified in `config['procmon']` (default: `procmon.exe`)
2. All directories in system `PATH` environment variable
3. Script's current working directory (`script_cwd`)

**Configuration:** The executable name is configurable via [Noriben.config:2]():
```
procmon = procmon.exe     # Change this if you have a renamed procmon.exe
```

**Download:** Procmon is available from Microsoft SysInternals: https://docs.microsoft.com/en-us/sysinternals/downloads/procmon

**Sources:** [Noriben.py:679-701](), [Noriben.config:2](), [README.md:25]()

### Python Standard Library Modules

The following standard library modules are required and automatically available in Python 3:

| Module | Purpose | Import Location |
|--------|---------|-----------------|
| `argparse` | Command-line argument parsing | [Noriben.py:127]() |
| `csv` | CSV file processing | [Noriben.py:129]() |
| `hashlib` | File hashing (MD5/SHA1/SHA256) | [Noriben.py:131]() |
| `subprocess` | Process execution (Procmon control) | [Noriben.py:137]() |
| `configparser` | Configuration file parsing | [Noriben.py:161-164]() |
| `logging` | Debug logging system | [Noriben.py:133]() |

**Error Handling:** If `configparser` is missing, Noriben exits with error code 11 [Noriben.py:163-164]().

**Sources:** [Noriben.py:127-164]()

---

## Optional Dependencies

### YARA (Pattern Matching)

YARA enables signature-based scanning of created files during analysis.

**Installation:**
```bash
pip install yara-python
```

**Module Detection:** [Noriben.py:143-149]() attempts to import `yara` and sets `has_yara` flag:
```python
try:
    import yara  # pip yara-python
    has_yara = True
except ImportError:
    yara = None
    has_yara = False
```

**Graceful Degradation:** If YARA is not available, Noriben continues execution without signature scanning. The `yara_rules` variable is set to empty string [Noriben.py:870]().

**Configuration:** Specify YARA rules directory in [Noriben.config:10]():
```
yara_folder =
```

**Sources:** [Noriben.py:143-149](), [Noriben.py:560-641](), [README.md:42]()

### Requests Library (VirusTotal Integration)

The `requests` library enables VirusTotal API queries for file reputation.

**Installation:**
```bash
pip install requests
```

**Module Detection:** [Noriben.py:151-158]() handles import:
```python
try:
    import requests
    import json
    has_internet = True
except ImportError:
    json = None
    has_internet = False
```

**API Key Configuration:** Set your VirusTotal API key in [Noriben.config:8]():
```
virustotal_api_key =
```

**Rate Limiting:** The implementation [Noriben.py:514-517]() handles HTTP 204 rate limit responses by sleeping 60 seconds before retrying.

**Sources:** [Noriben.py:151-158](), [Noriben.py:434-558](), [README.md:44]()

### PyAutoGUI (Human Emulation)

Optional library for basic human interaction emulation to bypass anti-analysis checks.

**Installation:**
```bash
pip install pyautogui
```

**Usage:** The `human()` function [Noriben.py:274-302]() attempts to import PyAutoGUI dynamically and performs mouse movements if available.

**Sources:** [Noriben.py:274-302]()

---

## Hypervisor Setup (Automated Mode Only)

For automated sandbox operation using NoribenSandbox scripts, a hypervisor is required on the host system.

```mermaid
graph TB
    subgraph "Supported Hypervisors"
        VMWARE["VMware Workstation/Fusion"]
        VBOX["VirtualBox"]
    end
    
    subgraph "Control CLIs"
        VMRUN["vmrun executable"]
        VBOXMANAGE["VBoxManage executable"]
    end
    
    subgraph "Configuration Points"
        CONFIG_VMW["Noriben.config<br/>[vmrun, vmx paths]"]
        CONFIG_VBOX["Noriben.config<br/>[vboxmanage, vbox_uuid]"]
    end
    
    VMWARE --> VMRUN
    VBOX --> VBOXMANAGE
    
    VMRUN --> CONFIG_VMW
    VBOXMANAGE --> CONFIG_VBOX
```

### VMware Workstation / Fusion

**Windows Configuration** [Noriben.config:41-43]():
```
vmrun = C:\Program Files (x86)\VMware\VMware Workstation\vmrun.exe
vmx = E:\VMs\Windows.vmwarevm\Windows.vmx
```

**macOS Configuration** [Noriben.config:45-47]():
```
vmrun = /Applications/VMware Fusion.app/Contents/Library/vmrun
vmx = ~/VMs/Win10\ Malware.vmwarevm/Win10\ Malware.vmx
```

**Required Settings:**
- `vmrun`: Path to vmrun CLI executable
- `vmx`: Path to virtual machine configuration file

### VirtualBox

**Configuration** [Noriben.config:49-51]():
```
vboxmanage = /usr/local/bin/VBoxManage
vbox_uuid = c9a4e740-ed5f-42ae-ae31-e753319e3cc2
```

**Finding VM UUID:**
```bash
VBoxManage list vms
```

**Required Settings:**
- `vboxmanage`: Path to VBoxManage CLI executable
- `vbox_uuid`: UUID of the target virtual machine

**Sources:** [Noriben.config:40-51]()

---

## Installation Process

### Manual Analysis Mode Setup

This setup allows running Noriben directly on a Windows system to analyze malware interactively.

```mermaid
graph TD
    subgraph "Guest VM File Structure"
        DESKTOP["Desktop or Working Directory"]
        NORIBEN_PY["Noriben.py"]
        PROCMON_EXE["procmon.exe"]
        CONFIG["Noriben.config<br/>(optional)"]
        PMC["ProcmonConfiguration.pmc<br/>(optional)"]
    end
    
    DESKTOP --> NORIBEN_PY
    DESKTOP --> PROCMON_EXE
    DESKTOP --> CONFIG
    DESKTOP --> PMC
    
    style NORIBEN_PY fill:#e8f5e9
    style PROCMON_EXE fill:#e8f5e9
```

**Step 1: Download Procmon**
- Download from SysInternals: https://docs.microsoft.com/en-us/sysinternals/downloads/procmon
- Extract `procmon.exe` or `procmon64.exe`

**Step 2: Copy Files to Windows System**
- Copy `Noriben.py` to target Windows system (e.g., Desktop)
- Copy `procmon.exe` to same directory
- Optionally copy `Noriben.config` for custom settings
- Optionally copy `ProcmonConfiguration.pmc` for custom Procmon filters

**Step 3: Install Python Dependencies (if needed)**
```bash
pip install yara-python requests
```

**Step 4: Verify Installation**
```bash
python Noriben.py -h
```

Expected output should show version and help text [Noriben.py:1167]():
```
--===[ Noriben v2.0.1
```

**Sources:** [Noriben.py:1-8](), [README.md:13-14]()

### Automated Sandbox Mode Setup

This setup enables VM-based automated analysis using NoribenSandbox scripts.

```mermaid
graph TB
    subgraph "Host System"
        SANDBOX_PY["NoribenSandbox.py"]
        SANDBOX_CONFIG["Noriben.config<br/>[Noriben_host] section"]
        MALWARE_DIR["Malware Samples Directory"]
    end
    
    subgraph "Guest VM (Windows)"
        GUEST_NORIBEN["Noriben.py"]
        GUEST_PROCMON["procmon.exe"]
        GUEST_CONFIG["Noriben.config<br/>[Noriben] section"]
        GUEST_PMC["ProcmonConfiguration.pmc"]
        GUEST_PYTHON["Python 3.x"]
    end
    
    subgraph "Snapshot State"
        CLEAN_SNAPSHOT["Clean Baseline Snapshot"]
    end
    
    SANDBOX_PY -->|"Controls via vmrun/VBoxManage"| GUEST_NORIBEN
    SANDBOX_CONFIG -->|"Configures VM paths"| GUEST_NORIBEN
    MALWARE_DIR -->|"Copied during analysis"| GUEST_NORIBEN
    
    GUEST_NORIBEN --> GUEST_PROCMON
    GUEST_NORIBEN --> GUEST_CONFIG
    GUEST_NORIBEN --> GUEST_PMC
    GUEST_PYTHON -->|"Executes"| GUEST_NORIBEN
    
    CLEAN_SNAPSHOT -->|"Revert before each run"| GUEST_NORIBEN
    
    style SANDBOX_PY fill:#ffe8e8
    style CLEAN_SNAPSHOT fill:#fff8e1
```

**Host System Setup:**

**Step 1: Install Python 3 and Dependencies**
```bash
pip install requests  # For VirusTotal if used
```

**Step 2: Download Noriben Scripts**
- `NoribenSandbox.py` (primary automation script)
- `Noriben.config` (configuration file)

**Step 3: Install and Configure Hypervisor**
- Install VMware Workstation/Fusion or VirtualBox
- Note the paths to `vmrun` or `VBoxManage` executables

**Guest VM Setup:**

**Step 4: Create Windows VM**
- Install Windows (any version supported by Procmon)
- Install Python 3.x in guest
- Download and place `procmon.exe` in guest

**Step 5: Deploy Noriben Files in Guest**

Default paths from [Noriben.config:24-27]():
```
noriben_path = C:\Users\{}\Desktop
guest_noriben_path = C:\Users\{}\Desktop\
procmon_config_path = C:\Users\{}\Desktop\ProcmonConfiguration.pmc
```

Copy to guest VM:
- `Noriben.py` → `C:\Users\Admin\Desktop\Noriben.py`
- `procmon.exe` → `C:\Users\Admin\Desktop\procmon.exe`
- `Noriben.config` → `C:\Users\Admin\Desktop\Noriben.config`
- `ProcmonConfiguration.pmc` → `C:\Users\Admin\Desktop\ProcmonConfiguration.pmc` (optional)

**Step 6: Configure Guest Python Path**

Verify Python installation path in guest and set in [Noriben.config:34]():
```
guest_python_path = C:\Users\Admin\AppData\Local\Programs\Python\Python39\python.exe
```

**Step 7: Create Baseline Snapshot**

Create a clean VM snapshot that will be reverted to before each analysis:
- **VMware**: Use VMware GUI or specify in [Noriben.config:38]()
- **VirtualBox**: Create snapshot via VirtualBox Manager

**Step 8: Configure Host Settings**

Edit `Noriben.config` on host system [Noriben.config:18-38]():
```
vm_user = Admin
vm_pass = password
timeout_seconds = 300
vmrun = /Applications/VMware Fusion.app/Contents/Library/vmrun
vmx = ~/VMs/Win10\ Malware.vmwarevm/Win10\ Malware.vmx
```

**Step 9: Verify Automation Setup**
```bash
python NoribenSandbox.py --malware test_sample.exe
```

**Sources:** [Noriben.config:18-51](), [README.md:32-36]()

---

## Configuration Files

### Noriben.config Structure

The configuration file contains two primary sections with distinct purposes:

```mermaid
graph LR
    subgraph "Noriben.config"
        NORIBEN_SECTION["[Noriben]<br/>Lines 1-16"]
        HOST_SECTION["[Noriben_host]<br/>Lines 18-51"]
        FILTERS_SECTION["[Filters]<br/>Lines 55-336"]
    end
    
    subgraph "Consumed By"
        NORIBEN_PY["Noriben.py<br/>(Guest execution)"]
        SANDBOX_PY["NoribenSandbox.py<br/>(Host automation)"]
    end
    
    NORIBEN_SECTION --> NORIBEN_PY
    HOST_SECTION --> SANDBOX_PY
    FILTERS_SECTION --> NORIBEN_PY
```

**[Noriben] Section** [Noriben.config:1-16]():
- Controls `Noriben.py` behavior
- Used in both manual and automated modes
- Key settings: `procmon`, `timeout_seconds`, `virustotal_api_key`, `yara_folder`

**[Noriben_host] Section** [Noriben.config:18-51]():
- Controls `NoribenSandbox.py` automation
- Only used in automated mode
- Key settings: VM credentials, paths, hypervisor configuration

**[Filters] Section** [Noriben.config:55-336]():
- Defines approvelist patterns for filtering noise
- Applies to `Noriben.py` processing
- See [Approvelist System](#4.2) for detailed filter documentation

**Configuration Precedence:** Command-line arguments override configuration file values [Noriben.py:225-271]().

**Sources:** [Noriben.config:1-336](), [Noriben.py:225-271]()

### ProcmonConfiguration.pmc

Optional Procmon filter configuration file that applies capture-time filtering.

**Location Discovery:** [Noriben.py:794-795]() checks for PMC file existence before applying:
```python
if use_pmc and file_exists(pmc_file):
    cmdline += ' /LoadConfig "{}"'.format(pmc_file)
```

**Benefits:**
- Reduces PML file size by filtering at capture time
- Improves performance for long-running captures
- Complements post-processing filters in `Noriben.config`

**Default Path:** If not specified, Noriben searches the script's working directory for default PMC files.

For detailed PMC configuration, see [Procmon Filter Configuration](#4.3).

**Sources:** [Noriben.py:794-821](), [README.md:25]()

---

## Post-Installation Verification

### Verify Manual Mode

```bash
python Noriben.py --cmd "calc.exe" -t 10
```

Expected behavior:
1. Procmon launches and begins capturing
2. Calculator executes
3. After 10 seconds, Procmon terminates
4. Report files generated in current directory

### Verify Automated Mode

```bash
python NoribenSandbox.py --malware test_sample.exe --dontrun
```

Expected behavior with `--dontrun`:
1. VM reverts to snapshot
2. VM starts
3. Files copied to guest (without execution)
4. Allows manual verification of setup

**Troubleshooting:** If errors occur, enable debug mode in [Noriben.config:4]() and [Noriben.config:19]():
```
debug = True
```

Debug logs provide detailed execution traces for diagnosing configuration issues.

**Sources:** [Noriben.py:1156-1159](), [Noriben.py:321-354]()

---

## Dependency Summary Table

| Dependency | Required For | Installation Method | Detection Logic |
|------------|-------------|---------------------|-----------------|
| Python 3.x | All modes | Download from python.org | [Noriben.py:1169-1171]() |
| Procmon.exe | All modes | SysInternals download | [Noriben.py:679-701]() |
| configparser | Configuration parsing | Standard library (Python 3) | [Noriben.py:161-164]() |
| yara-python | YARA scanning | `pip install yara-python` | [Noriben.py:143-149]() |
| requests | VirusTotal queries | `pip install requests` | [Noriben.py:151-158]() |
| VMware/VBox | Automated mode | Download hypervisor | Configuration check |
| pyautogui | Human emulation | `pip install pyautogui` | [Noriben.py:285-287]() |

**Sources:** [Noriben.py:127-164]()

---

# Page: Quick Start - Manual Analysis

# Quick Start - Manual Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Noriben.py](Noriben.py)
- [README.md](README.md)
- [images/noriben_logo.png](images/noriben_logo.png)

</details>



## Purpose and Scope

This guide covers **manual analysis** using Noriben—running `Noriben.py` directly on a Windows system to monitor malware or application behavior in real-time. Manual analysis is appropriate when you need:

- Interactive control over malware execution (e.g., providing specific inputs, clicking through prompts)
- The ability to debug or single-step through malware while monitoring system activity
- Analysis on your primary analysis machine without VM automation overhead
- Custom execution scenarios that require human intervention

For automated, VM-based batch processing of samples, see [Quick Start - Automated Sandbox](#2.3). For detailed configuration options, see [Configuration System](#4).

---

## Prerequisites

Manual analysis requires the following components on a Windows system:

| Component | Requirement | Notes |
|-----------|-------------|-------|
| **Operating System** | Windows (7, 8, 10, 11) | Must be Windows due to Procmon dependency |
| **Python** | Python 3.x | Python 2 is no longer supported [Noriben.py:1169-1171]() |
| **Procmon** | Sysinternals Procmon.exe or Procmon64.exe | Available from Microsoft Sysinternals suite |
| **Noriben Files** | `Noriben.py`, `Noriben.config` | Both should be in the same directory |
| **Optional: PMC Filter** | `ProcmonConfiguration.pmc` | Pre-configured Procmon filters to reduce noise |

**Installation Steps:**

1. Download Procmon from [Microsoft Sysinternals](https://docs.microsoft.com/sysinternals/downloads/procmon)
2. Place `procmon.exe` in the same directory as `Noriben.py`, or ensure it's in your system PATH
3. Download `Noriben.py` and `Noriben.config` from the repository
4. (Optional) Install additional dependencies:
   - `pip install yara-python` for YARA scanning capabilities
   - `pip install requests` for VirusTotal integration

**Sources:** [Noriben.py:1-9](), [Noriben.py:143-165](), [README.md:25-26]()

---

## Basic Manual Analysis Workflow

```mermaid
flowchart TD
    START[/"Analyst starts Noriben.py"/]
    CONFIG["Load Configuration<br/>(Noriben.config)"]
    PROCMON_CHECK["Check for Procmon<br/>(check_procmon)"]
    LAUNCH["Launch Procmon Capture<br/>(launch_procmon_capture)"]
    
    MODE{Execution Mode?}
    
    INTERACTIVE["Interactive Mode<br/>Analyst manually runs malware"]
    AUTOMATED["Automated Mode<br/>--cmd flag executes malware"]
    
    WAIT["Wait for timeout or Ctrl-C"]
    TERMINATE["Terminate Procmon<br/>(terminate_procmon)"]
    CONVERT["Convert PML to CSV<br/>(process_pml_to_csv)"]
    PARSE["Parse CSV Events<br/>(parse_csv)"]
    GENERATE["Generate Reports<br/>(TXT, CSV, Timeline)"]
    OUTPUT[/"Analysis Reports Ready"/]
    
    START --> CONFIG
    CONFIG --> PROCMON_CHECK
    PROCMON_CHECK --> LAUNCH
    LAUNCH --> MODE
    
    MODE -->|"No --cmd"| INTERACTIVE
    MODE -->|"--cmd specified"| AUTOMATED
    
    INTERACTIVE --> WAIT
    AUTOMATED --> WAIT
    
    WAIT --> TERMINATE
    TERMINATE --> CONVERT
    CONVERT --> PARSE
    PARSE --> GENERATE
    GENERATE --> OUTPUT
    
    style LAUNCH fill:#f9f9f9
    style PARSE fill:#f9f9f9
    style GENERATE fill:#f9f9f9
```

**Diagram: Manual Analysis Execution Flow**

The workflow follows these function calls in `Noriben.py`:
1. `main()` initializes configuration and validates prerequisites [Noriben.py:1156-1195]()
2. `check_procmon()` locates the Procmon executable [Noriben.py:679-701]()
3. `launch_procmon_capture()` starts system monitoring [Noriben.py:805-824]()
4. Execution occurs (interactive or via `subprocess.Popen()`) [Noriben.py:1386-1400]()
5. `terminate_procmon()` stops data collection [Noriben.py:827-847]()
6. `process_pml_to_csv()` converts binary logs [Noriben.py:774-803]()
7. `parse_csv()` extracts and filters events [Noriben.py:850-1153]()
8. Results are written to output files [Noriben.py:1448-1452]()

**Sources:** [Noriben.py:1156-1456](), [README.md:13-16]()

---

## Interactive Analysis Mode

In interactive mode, Noriben monitors system activity while you manually control malware execution. This is ideal for samples requiring user interaction or debugging.

### Running Interactive Analysis

```bash
python Noriben.py
```

**Execution Sequence:**

```mermaid
sequenceDiagram
    participant Analyst
    participant Noriben.py as Noriben.py<br/>(main)
    participant Procmon as procmon.exe
    participant Malware
    
    Analyst->>Noriben.py: Execute Noriben.py
    Noriben.py->>Procmon: launch_procmon_capture()<br/>Start monitoring
    activate Procmon
    Procmon-->>Noriben.py: Monitoring active
    
    Noriben.py->>Analyst: "[*] Procmon is running.<br/>Run your executable now."
    
    Analyst->>Malware: Manually execute malware<br/>(double-click, command line, debugger)
    activate Malware
    
    Malware->>Procmon: System events (file, registry, network, process)
    Note over Procmon: Events written to PML file
    
    Malware-->>Analyst: Malware runs until completion
    deactivate Malware
    
    Analyst->>Noriben.py: Press Ctrl-C
    Noriben.py->>Procmon: terminate_procmon()<br/>Stop monitoring
    deactivate Procmon
    
    Procmon-->>Noriben.py: PML file created
    
    Noriben.py->>Noriben.py: process_pml_to_csv()<br/>Convert PML to CSV
    Noriben.py->>Noriben.py: parse_csv()<br/>Filter and analyze events
    Noriben.py->>Analyst: Reports generated
```

**Diagram: Interactive Analysis Sequence**

Key message printed: `"[*] Procmon is running. Run your executable now."` [Noriben.py:1403]()

The analyst has full control over:
- When to execute the malware
- What command-line arguments to provide
- Whether to use a debugger
- When to stop monitoring (via Ctrl-C)

**Wait Loop Implementation:**
```python
# From Noriben.py lines 1424-1430
else:
    print('[*] When runtime is complete, press CTRL+C to stop logging.')
    try:
        while True:
            time.sleep(100)
    except KeyboardInterrupt:
        pass
```

**Sources:** [Noriben.py:1402-1430](), [README.md:16-17]()

---

## Automated Execution Mode

For samples that don't require interaction, use the `--cmd` flag to automatically execute the malware and collect data for a specified duration.

### Basic Command Structure

```bash
python Noriben.py --cmd "C:\path\to\malware.exe" --timeout 60
```

### Command-Line Syntax Components

```mermaid
graph LR
    CMD["python Noriben.py"]
    CMDARG["--cmd 'malware.exe'"]
    TIMEOUT["--timeout 60"]
    OUTPUT["--output C:\reports"]
    YARA["--yara C:\rules"]
    
    CMD --> CMDARG
    CMD --> TIMEOUT
    CMD --> OUTPUT
    CMD --> YARA
    
    CMDARG -.->|"Parsed by main()"| EXEC["subprocess.Popen()"]
    TIMEOUT -.->|"Controls sleep duration"| WAIT["time.sleep() loop"]
    OUTPUT -.->|"Sets config['output_folder']"| FILES["Report file paths"]
    YARA -.->|"Sets config['yara_folder']"| SCAN["yara_filescan()"]
```

**Diagram: Command-Line Argument Flow**

### Execution with Arguments

The `--cmd` flag accepts full command lines with arguments. Use quotes to encapsulate the entire command:

```bash
# Single executable
python Noriben.py --cmd "malware.exe" --timeout 120

# Executable with arguments
python Noriben.py --cmd "malware.exe -install -silent" --timeout 180

# Full path with arguments and special characters
python Noriben.py --cmd "C:\samples\dropper.exe -k 'decrypt_key' -o C:\temp" --timeout 60

# Non-executable files (opened with associated application)
python Noriben.py --cmd "malicious_document.doc" --timeout 300
```

**Command Parsing:** The `--cmd` value is stored in `exe_cmdline` and parsed using `shlex.split()` [Noriben.py:1360-1363, 1378-1381]()

**Execution Logic:**
```python
# From Noriben.py lines 1386-1400
if exe_cmdline:
    print('[*] Launching command line: {}'.format(exe_cmdline))
    try:
        subprocess.Popen(exe_cmdline)
    except OSError as e:
        # If execution fails, try opening with associated application
        print('[*] Attempting to open with associated application...')
        try:
            open_file_with_assoc(exe_cmdline)
        except OSError:
            print('[!] Error executing file.')
            terminate_procmon(procmonexe)
            terminate_self(4)
```

**Non-Executable Files:** If `subprocess.Popen()` fails (e.g., for `.doc`, `.pdf` files), Noriben attempts to open the file with its associated application via `open_file_with_assoc()` [Noriben.py:643-662]()

**Sources:** [Noriben.py:1360-1363](), [Noriben.py:1378-1400](), [Noriben.py:643-662](), [README.md:11-14]()

---

## Timeout Control

### Using the --timeout Flag

```bash
# Run for 60 seconds, then automatically stop
python Noriben.py --cmd "malware.exe" --timeout 60
```

**Timeout Implementation:**

```mermaid
graph TD
    START["Malware Execution Starts"]
    CHECK{timeout_seconds<br/>== '0'?}
    INFINITE["Infinite Mode<br/>Wait for Ctrl-C"]
    TIMED["Timed Mode"]
    
    LOOP["for i in range(timeout_seconds):<br/>    progress = (100/timeout) * i<br/>    print progress<br/>    sleep(1)"]
    INTERRUPT{KeyboardInterrupt?}
    
    COMPLETE["Timeout Complete"]
    EARLY["Early Stop"]
    TERMINATE["terminate_procmon()"]
    
    START --> CHECK
    CHECK -->|Yes| INFINITE
    CHECK -->|No| TIMED
    
    INFINITE --> TERMINATE
    
    TIMED --> LOOP
    LOOP --> INTERRUPT
    INTERRUPT -->|No| LOOP
    INTERRUPT -->|Yes| EARLY
    LOOP -->|Timeout reached| COMPLETE
    
    COMPLETE --> TERMINATE
    EARLY --> TERMINATE
```

**Diagram: Timeout Control Flow**

**Code Implementation:**
```python
# From Noriben.py lines 1411-1422
if not config['timeout_seconds'] == '0':
    print('[*] Running for {} seconds. Press Ctrl-C to stop logging early.'.format(config['timeout_seconds']))
    try:
        timeout_seconds = int(config['timeout_seconds'])
        for i in range(timeout_seconds):
            progress = round((100 / timeout_seconds) * i)
            sys.stdout.write('\r{}% complete'.format(progress))
            sys.stdout.flush()
            time.sleep(1)
    except KeyboardInterrupt:
        pass
```

**Key Behaviors:**
- Setting `--timeout 0` disables automatic termination (wait for Ctrl-C)
- Progress indicator displays percentage completion
- Ctrl-C can interrupt at any time to stop early
- Default timeout is configured in `Noriben.config` as `timeout_seconds`

**Sources:** [Noriben.py:1357-1430](), [README.md:48]()

---

## Essential Command-Line Options

### Option Reference Table

| Option | Argument | Purpose | Example |
|--------|----------|---------|---------|
| `--cmd` | Command line | Execute specified command automatically | `--cmd "malware.exe -v"` |
| `-t, --timeout` | Seconds | Duration to collect activity | `--timeout 120` |
| `--output` | Directory path | Specify output folder for reports | `--output C:\analysis\reports` |
| `--yara` | Directory path | Folder containing YARA rules for file scanning | `--yara C:\rules` |
| `--hash` | File path | Hash approvelist file (MD5/SHA1/SHA256) | `--hash system_hashes.txt` |
| `--hashtype` | MD5\|SHA1\|SHA256 | Hash algorithm for file identification | `--hashtype SHA256` |
| `-f, --filter` | PMC file path | Custom Procmon filter configuration | `--filter custom.pmc` |
| `--headless` | None | Don't auto-open report after completion | `--headless` |
| `-d, --debug` | None | Enable verbose debug logging | `--debug` |

### Configuration Loading Priority

```mermaid
graph TB
    DEFAULT["Noriben.config<br/>(Default Configuration)"]
    CUSTOM["Custom Config File<br/>(--config argument)"]
    CMDLINE["Command-Line Arguments"]
    
    RUNTIME["Runtime Configuration<br/>(config dictionary)"]
    
    DEFAULT -->|"Lowest Priority"| RUNTIME
    CUSTOM -->|"Medium Priority<br/>Overrides defaults"| RUNTIME
    CMDLINE -->|"Highest Priority<br/>Overrides all"| RUNTIME
    
    RUNTIME --> EXEC["Script Execution"]
```

**Diagram: Configuration Precedence**

**Loading Sequence in main():**
```python
# From Noriben.py lines 1195-1202
default_config_location = os.path.join(script_cwd, 'Noriben.config')
config = read_config(default_config_location)
if args.config:
    if file_exists(args.config):
        config = read_config(args.config)
    else:
        print('[!] Config file {} not found.'.format(args.config))
```

Command-line arguments then override loaded configuration values [Noriben.py:1204-1294]()

**Sources:** [Noriben.py:1173-1190](), [Noriben.py:1195-1294](), [README.md:53-80]()

---

## Understanding Output Files

After analysis completes, Noriben generates multiple output files with timestamped names:

### Output File Structure

```mermaid
graph TD
    SESSION["Session Timestamp<br/>get_session_name()"]
    
    PML["Noriben_DD_MMM_YY__HH_MM_MS.pml<br/>Binary Procmon Log"]
    CSV["Noriben_DD_MMM_YY__HH_MM_MS.csv<br/>Converted Event Data"]
    TXT["Noriben_DD_MMM_YY__HH_MM_MS.txt<br/>Human-Readable Report"]
    TIMELINE["Noriben_DD_MMM_YY__HH_MM_MS_timeline.csv<br/>Chronological Event List"]
    LOG["Noriben_DD_MMM_YY__HH_MM_MS.log<br/>Debug Log (if --debug)"]
    
    SESSION --> PML
    SESSION --> CSV
    SESSION --> TXT
    SESSION --> TIMELINE
    SESSION --> LOG
    
    PML -.->|"Converted by<br/>process_pml_to_csv()"| CSV
    CSV -.->|"Parsed by<br/>parse_csv()"| TXT
    CSV -.->|"Parsed by<br/>parse_csv()"| TIMELINE
```

**Diagram: Output File Generation Flow**

### File Descriptions

| File Type | Extension | Content | Primary Use |
|-----------|-----------|---------|-------------|
| **PML** | `.pml` | Binary Procmon log format | Raw capture; can be re-analyzed with `--pml` |
| **CSV** | `.csv` | Comma-separated event data | Structured data for custom parsing |
| **TXT** | `.txt` (configurable) | Human-readable analysis report | Primary analysis document |
| **Timeline** | `_timeline.csv` | Chronological event listing | Temporal analysis, correlation |
| **Debug Log** | `.log` | Verbose execution details | Troubleshooting, development |

**File Path Construction:**
```python
# From Noriben.py lines 1367-1373
session_id = get_session_name()
pml_file = os.path.join(config['output_folder'], 'Noriben_{}.pml'.format(session_id))
csv_file = os.path.join(config['output_folder'], 'Noriben_{}.csv'.format(session_id))
txt_file = os.path.join(config['output_folder'], 'Noriben_{}.{}'.format(session_id, config['txt_extension']))
debug_file = os.path.join(config['output_folder'], 'Noriben_{}.log'.format(session_id))
timeline_file = os.path.join(config['output_folder'], 'Noriben_{}_timeline.csv'.format(session_id))
```

**Session Name Format:** `DD_MMM_YY__HH_MM_MICROSECONDS` [Noriben.py:723-730]()

### Text Report Structure

The TXT report is organized into sections populated by `parse_csv()`:

```
-=] Sandbox Analysis Report generated by Noriben v2.0.1
-=] https://github.com/Rurik/Noriben

-=] Analysis of command line: malware.exe
-=] Execution time: 60.00 seconds
-=] Processing time: 5.23 seconds
-=] Analysis time: 2.15 seconds

Processes Created:
==================
[CreateProcess] malware.exe:1234 > "malware_child.exe -arg"    [Child PID: 5678]

File Activity:
==================
[CreateFile] malware.exe:1234 > C:\Users\user\AppData\Local\Temp\malware.dat    [SHA256: abc123...]
[DeleteFile] malware.exe:1234 > C:\temp\original.exe

Registry Activity:
==================
[RegSetValue] malware.exe:1234 > HKLM\Software\Microsoft\Windows\CurrentVersion\Run\Malware  =  C:\malware.exe

Network Traffic:
==================
[TCP] malware.exe:1234 > 192.168.1.100:443

Unique Hosts:
==================
192.168.1.100
```

**Report Generation:** [Noriben.py:1083-1144]()

For detailed report interpretation, see [Report Formats](#6.1) and [Interpreting Results](#6.3).

**Sources:** [Noriben.py:723-730](), [Noriben.py:1367-1373](), [Noriben.py:1083-1144]()

---

## Practical Examples

### Example 1: Basic Interactive Analysis

**Scenario:** Analyze an unknown executable with full control

```bash
# Start monitoring
python Noriben.py

# Noriben output:
# [*] Procmon is running. Run your executable now.

# In another window or via Explorer, execute the malware
# Let it run to completion or until suspicious activity is observed

# Press Ctrl-C in Noriben window
# Reports are generated automatically
```

**Use Case:** Malware that requires installation steps, specific click sequences, or files to be present.

### Example 2: Automated Analysis with Timeout

**Scenario:** Analyze a dropper that executes quickly

```bash
python Noriben.py --cmd "C:\samples\dropper.exe" --timeout 90
```

**Expected Output:**
```
--===[ Noriben v2.0.1
[*] Using procmon EXE: C:\Tools\procmon.exe
[*] Procmon session saved to: C:\Noriben\Noriben_15_Nov_23__14_23_456789.pml
[*] Launching Procmon ...
[*] Launching command line: C:\samples\dropper.exe
[*] Running for 90 seconds. Press Ctrl-C to stop logging early.
0% complete
...
100% complete
[*] Termination of Procmon commencing... please wait
[*] Procmon terminated
[*] Saving report to: C:\Noriben\Noriben_15_Nov_23__14_23_456789.txt
```

### Example 3: Analysis with YARA Scanning

**Scenario:** Scan created files against YARA rules for known malware families

```bash
python Noriben.py --cmd "malware.exe" --timeout 120 --yara "C:\rules\malware"
```

**YARA Integration:** Files created during execution are scanned by `yara_filescan()` [Noriben.py:615-640]()

**Report Enhancement:**
```
[CreateFile] malware.exe:1234 > C:\temp\payload.dll    [SHA256: def456...]    [YARA: Emotet_Dropper, Generic_Packer]
```

### Example 4: Custom Output Location

**Scenario:** Store reports in a case-specific directory

```bash
python Noriben.py --cmd "malware.exe" --timeout 60 --output "C:\cases\case_2023_11_15"
```

**Directory Creation:** If the output directory doesn't exist, Noriben creates it [Noriben.py:1265-1272]()

### Example 5: Re-analyzing Existing Logs

**Scenario:** Re-process a PML with updated filters or YARA rules

```bash
# Re-analyze PML file
python Noriben.py --pml "Noriben_15_Nov_23__14_23_456789.pml" --yara "C:\updated_rules"

# Re-analyze CSV file (faster, no PML conversion)
python Noriben.py --csv "Noriben_15_Nov_23__14_23_456789.csv"
```

**Workflow:** Re-analysis skips Procmon capture and directly processes the existing log [Noriben.py:1297-1355]()

**Use Cases:**
- Applying new approvelists to reduce noise
- Adding YARA rules after initial analysis
- Testing filter configurations without re-running malware

**Sources:** [Noriben.py:1297-1355](), [Noriben.py:1377-1455](), [Noriben.py:615-640](), [README.md:42-50]()

---

## Common Workflow Patterns

### Pattern 1: Initial Triage

```bash
# Quick 60-second automated analysis
python Noriben.py --cmd "suspicious.exe" --timeout 60 --headless

# Review the TXT report
# If interesting, re-run with longer timeout and additional features
python Noriben.py --cmd "suspicious.exe" --timeout 300 --yara "C:\rules"
```

### Pattern 2: Debugger-Assisted Analysis

```bash
# Start Noriben in interactive mode
python Noriben.py

# In debugger (x64dbg, WinDbg, etc):
# 1. Load malware
# 2. Set breakpoints on interesting functions (CreateFile, RegSetValue, etc)
# 3. Step through execution
# 4. Observe Procmon capturing all events in real-time

# When debugging complete, press Ctrl-C in Noriben
```

**Advantage:** Full control over execution flow while maintaining complete system monitoring.

### Pattern 3: Document Analysis

```bash
# For malicious Office documents, PDFs, etc.
python Noriben.py --cmd "malicious_invoice.docx" --timeout 180
```

**Behavior:** Noriben detects that `.docx` is not executable and opens it with the associated application (Microsoft Word), capturing all spawned processes [Noriben.py:1390-1400]()

### Pattern 4: Batch Analysis with Custom Filters

```bash
# Create custom PMC filter for specific malware family
# Run multiple samples with consistent filtering
python Noriben.py --cmd "sample1.exe" --timeout 60 --filter "custom_family.pmc"
python Noriben.py --cmd "sample2.exe" --timeout 60 --filter "custom_family.pmc"
python Noriben.py --cmd "sample3.exe" --timeout 60 --filter "custom_family.pmc"
```

**Custom Filters:** PMC files define Procmon-level filters to reduce captured events at the source. See [Procmon Filter Configuration](#4.3).

**Sources:** [Noriben.py:1232-1255](), [README.md:16-17](), [README.md:48-51]()

---

## Next Steps

After completing a manual analysis:

1. **Review Reports:** Examine the TXT file for malicious behavior patterns ([Interpreting Results](#6.3))
2. **Analyze Timeline:** Use the Timeline CSV for temporal correlation ([Report Formats](#6.1))
3. **Extract IOCs:** Identify file paths, registry keys, network addresses for threat intelligence
4. **Configure Filters:** Refine approvelists to reduce false positives ([Approvelist System](#4.2))
5. **Scale Up:** For batch processing, transition to automated sandbox mode ([Quick Start - Automated Sandbox](#2.3))

For advanced usage patterns, see [Advanced Topics](#8).

**Sources:** [Noriben.py:1-1461](), [README.md:1-105]()

---

# Page: Quick Start - Automated Sandbox

# Quick Start - Automated Sandbox

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NoribenSandbox.py](NoribenSandbox.py)
- [README.md](README.md)
- [images/noriben_logo.png](images/noriben_logo.png)

</details>



## Purpose and Scope

This guide walks through running your first automated malware analysis using NoribenSandbox automation scripts. Automated sandbox mode allows you to analyze malware samples in a virtual machine with minimal manual intervention—the system automatically reverts the VM to a clean snapshot, executes the sample, collects results, and packages them for retrieval on the host.

This page focuses on practical usage of the automation layer. For manual analysis using `Noriben.py` directly within a VM, see [Quick Start - Manual Analysis](#2.2). For comprehensive documentation of all automation features and options, see [Automated Sandbox System](#5) and [NoribenSandbox.py](#5.1). For configuration details, see [Noriben.config Reference](#4.1).

---

## Prerequisites

Before running automated analysis, ensure you have completed the installation steps from [Installation and Prerequisites](#2.1), including:

- Python 3.x installed on your host machine
- VMware Workstation/Fusion or VirtualBox installed and configured
- A Windows guest VM with Procmon and Noriben.py installed
- A clean snapshot of the guest VM created
- `Noriben.config` file configured with VM paths and credentials

**Sources:** [README.md:32-32]()

---

## Automation Workflow Overview

The automated sandbox executes the following workflow when analyzing a malware sample:

```mermaid
flowchart TD
    START["User executes:<br/>NoribenSandbox.py -f sample.exe"] --> REVERT["Revert VM to<br/>baseline snapshot"]
    REVERT --> POWER["Power on VM"]
    POWER --> COPY_MALWARE["Copy malware sample<br/>to guest VM"]
    COPY_MALWARE --> UPDATE{"--update flag?"}
    UPDATE -->|Yes| COPY_NORIBEN["Copy latest Noriben.py<br/>from host to guest"]
    UPDATE -->|No| LAUNCH
    COPY_NORIBEN --> LAUNCH["Launch Noriben.py<br/>in guest with --cmd"]
    LAUNCH --> EXECUTE["Malware executes<br/>for timeout_seconds"]
    EXECUTE --> PROCMON["Procmon captures<br/>system activity"]
    PROCMON --> ANALYZE["Noriben processes<br/>PML to reports"]
    ANALYZE --> ZIP["Create _NoribenReport.zip<br/>in guest"]
    ZIP --> RETRIEVE["Copy ZIP to host<br/>at malware location"]
    RETRIEVE --> CLEANUP{"Post-execution?"}
    CLEANUP -->|Yes| POSTEXEC["Execute postexec.txt<br/>commands"]
    CLEANUP -->|No| DONE
    POSTEXEC --> DONE["Analysis complete"]
    
    style START fill:#f9f9f9
    style DONE fill:#f9f9f9
```

**Sources:** [NoribenSandbox.py:24-28](), [NoribenSandbox.py:203-443]()

---

## Basic Command Line Usage

The primary automation script is `NoribenSandbox.py`. The minimal command to analyze a single malware sample:

```bash
python NoribenSandbox.py -f malware_sample.exe
```

This command will:
1. Read configuration from `Noriben.config` in the current directory
2. Revert the configured VM to its baseline snapshot
3. Copy `malware_sample.exe` into the guest VM
4. Execute Noriben.py in the guest, which will run the malware
5. Wait for the configured timeout period (default from config)
6. Retrieve the analysis report as `malware_sample_NoribenReport.zip`

**Sources:** [NoribenSandbox.py:599-629](), [README.md:32-36]()

---

## Step-by-Step Execution Example

### Step 1: Prepare Your Environment

Ensure your `Noriben.config` file contains valid settings. Key configuration values:

| Configuration Key | Description | Example Value |
|------------------|-------------|---------------|
| `vmrun` | Path to vmrun executable | `C:\Program Files\VMware\vmrun.exe` |
| `vmx` | Path to guest VM VMX file | `C:\VMs\Windows10\Windows10.vmx` |
| `vm_snapshot` | Snapshot name to revert to | `Clean_Baseline` |
| `vm_user` | Guest VM username | `analyst` |
| `vm_pass` | Guest VM password | `P@ssw0rd` |
| `timeout_seconds` | Analysis duration | `300` |

**Sources:** [NoribenSandbox.py:127-158](), [NoribenSandbox.py:631-642]()

### Step 2: Execute the Sample

Run NoribenSandbox with your malware sample:

```bash
python NoribenSandbox.py -f samples/suspicious.exe -d
```

The `-d` flag enables debug mode, showing all commands being executed:

```
[*] Executing: "C:\Program Files\VMware\vmrun.exe" -T ws revertToSnapshot "C:\VMs\Win10\Win10.vmx" "Clean_Baseline"
[*] Executing: "C:\Program Files\VMware\vmrun.exe" -T ws start "C:\VMs\Win10\Win10.vmx"
[*] Processing sample: samples/suspicious.exe
[*] Executing: "C:\Program Files\VMware\vmrun.exe" -gu analyst -gp P@ssw0rd copyFileFromHostToGuest ...
```

**Sources:** [NoribenSandbox.py:110-124](), [NoribenSandbox.py:601-602]()

### Step 3: Monitor Execution

The script provides status updates during execution:

```
[*] Processing sample: samples/suspicious.exe
[*] Execution completed for samples/suspicious.exe
[*] Logs stored at: samples/suspicious_NoribenReport.zip
```

If errors occur, they are reported with error codes:

```
[!] Error trying to copy file to guest. Error 0x1: PML file was not found
```

**Sources:** [NoribenSandbox.py:46-62](), [NoribenSandbox.py:440-443]()

### Step 4: Retrieve and Extract Results

The analysis report is automatically copied to the host at the same location as the malware sample:

```
samples/
├── suspicious.exe
└── suspicious_NoribenReport.zip
```

Extract the ZIP file to examine the reports:

```
suspicious_NoribenReport.zip
├── Noriben_2024-01-15_143022.txt        # Human-readable report
├── Noriben_2024-01-15_143022.csv        # Structured event data
├── Noriben_2024-01-15_143022_timeline.csv  # Chronological timeline
└── Noriben_2024-01-15_143022.pml        # Raw Procmon log
```

For detailed information on report formats, see [Report Formats](#6.1).

**Sources:** [NoribenSandbox.py:403-411](), [README.md:13-13]()

---

## Common Command Line Options

### Essential Options

```bash
# Specify a custom configuration file
python NoribenSandbox.py -f sample.exe --config custom.config

# Override timeout duration (in seconds)
python NoribenSandbox.py -f sample.exe -t 600

# Use VirtualBox instead of VMware
python NoribenSandbox.py -f sample.exe --vbox

# Specify a different snapshot
python NoribenSandbox.py -f sample.exe --snapshot "PreInfection_State"

# Update Noriben.py in the guest before execution
python NoribenSandbox.py -f sample.exe --update
```

**Sources:** [NoribenSandbox.py:599-628]()

### VM Control Options

```bash
# Do not revert to snapshot (use current VM state)
python NoribenSandbox.py -f sample.exe --norevert

# Shutdown VM after execution
python NoribenSandbox.py -f sample.exe --shutdown

# Suspend VM after execution
python NoribenSandbox.py -f sample.exe --suspend

# Take screenshot after execution
python NoribenSandbox.py -f sample.exe --screenshot
```

**Sources:** [NoribenSandbox.py:618-627]()

### Execution Control Options

```bash
# Stage files but don't execute anything (manual analysis)
python NoribenSandbox.py -f sample.exe --dontrunanything

# Execute Noriben but don't run the sample (monitoring only)
python NoribenSandbox.py -f sample.exe -x

# Remove Procmon filters for raw capture
python NoribenSandbox.py -f sample.exe --raw

# Execute post-analysis script
python NoribenSandbox.py -f sample.exe --post postexec.txt
```

**Sources:** [NoribenSandbox.py:604-619](), [NoribenSandbox.py:335-357]()

---

## Batch Processing Multiple Samples

Process all executables in a directory:

```bash
# Analyze all files in a directory
python NoribenSandbox.py --dir malware_samples/

# Recursively process subdirectories
python NoribenSandbox.py --dir malware_samples/ --recursive

# Skip already-analyzed files
python NoribenSandbox.py --dir malware_samples/ --skip

# Ignore files/folders containing specific terms
python NoribenSandbox.py --dir malware_samples/ --ignore "benign,test,backup"
```

The directory mode uses the `magic` library to identify PE32 executables automatically, skipping non-executable files:

```
[*] Directory parsing. File skipped as not an EXE or DLL: sample.txt (ASCII text...)
[*] Processing sample: sample1.exe
[*] Execution completed for sample1.exe
[*] Processing sample: sample2.exe
```

**Sources:** [NoribenSandbox.py:611-622](), [NoribenSandbox.py:713-764]()

---

## Execution Flow Diagram with Code References

This diagram maps the automation workflow to specific functions in `NoribenSandbox.py`:

```mermaid
flowchart TB
    MAIN["main()<br/>[NoribenSandbox.py:576-768]"] --> PARSE["argparse.ArgumentParser()<br/>Parse command line"]
    PARSE --> READCONF["read_config()<br/>[NoribenSandbox.py:127-158]"]
    READCONF --> FILEMODE{"args.file or<br/>args.dir?"}
    
    FILEMODE -->|Single File| GETMAGIC["get_magic(magic_handle, filename)<br/>[NoribenSandbox.py:446-469]"]
    FILEMODE -->|Directory| DIRLOOP["Directory enumeration loop<br/>[NoribenSandbox.py:713-764]"]
    
    GETMAGIC --> RUNFILE["run_file(args, magic_result, malware_file)<br/>[NoribenSandbox.py:160-443]"]
    DIRLOOP --> GETMAGIC
    
    RUNFILE --> REVERT["VM revert via execute()<br/>[NoribenSandbox.py:203-230]"]
    REVERT --> START["VM start via execute()<br/>[NoribenSandbox.py:232-247]"]
    START --> COPY["File copy via execute()<br/>[NoribenSandbox.py:249-263]"]
    COPY --> UPDATE{"args.update?"}
    UPDATE -->|Yes| COPYPY["Copy Noriben files<br/>[NoribenSandbox.py:268-333]"]
    UPDATE -->|No| BUILDCMD
    COPYPY --> BUILDCMD["Build Noriben command<br/>[NoribenSandbox.py:358-383]"]
    BUILDCMD --> EXEC["execute(cmd)<br/>Run Noriben in guest<br/>[NoribenSandbox.py:110-124]"]
    EXEC --> POST{"args.post?"}
    POST -->|Yes| POSTEXEC["run_postexec_script()<br/>[NoribenSandbox.py:472-532]"]
    POST -->|No| ZIPRES
    POSTEXEC --> ZIPRES["Zip and retrieve results<br/>[NoribenSandbox.py:395-443]"]
    ZIPRES --> DONE["Return to main()"]
```

**Sources:** [NoribenSandbox.py:160-443](), [NoribenSandbox.py:576-768]()

---

## VM Hypervisor Command Translation

NoribenSandbox abstracts hypervisor differences through the `execute()` function and conditional command building:

```mermaid
flowchart LR
    RUNFILE["run_file()<br/>Function Call"] --> CHECK{"vm_hypervisor<br/>value?"}
    
    CHECK -->|"vmw"| VMW_REVERT["vmrun -T ws revertToSnapshot"]
    CHECK -->|"vmw"| VMW_START["vmrun -T ws start"]
    CHECK -->|"vmw"| VMW_COPY["vmrun copyFileFromHostToGuest"]
    CHECK -->|"vmw"| VMW_RUN["vmrun runProgramInGuest"]
    
    CHECK -->|"vbox"| VBOX_REVERT["vboxmanage snapshot restore"]
    CHECK -->|"vbox"| VBOX_START["vboxmanage startvm"]
    CHECK -->|"vbox"| VBOX_COPY["vboxmanage guestcontrol copyto"]
    CHECK -->|"vbox"| VBOX_RUN["vboxmanage guestcontrol start"]
    
    VMW_REVERT --> EXECUTE["execute(cmd)<br/>[NoribenSandbox.py:110-124]"]
    VMW_START --> EXECUTE
    VMW_COPY --> EXECUTE
    VMW_RUN --> EXECUTE
    VBOX_REVERT --> EXECUTE
    VBOX_START --> EXECUTE
    VBOX_COPY --> EXECUTE
    VBOX_RUN --> EXECUTE
    
    EXECUTE --> SUBPROCESS["subprocess.Popen(cmd, shell=True)<br/>[NoribenSandbox.py:122]"]
    SUBPROCESS --> WAIT["stdout.wait()<br/>[NoribenSandbox.py:123]"]
```

The `vm_hypervisor` global variable is set based on the `--vbox` flag or configuration:

- **VMware mode** (`vm_hypervisor = 'vmw'`): Uses `vmrun` CLI with `-T ws` workspace flag
- **VirtualBox mode** (`vm_hypervisor = 'vbox'`): Uses `VBoxManage` CLI with UUID-based VM identification

**Sources:** [NoribenSandbox.py:174-177](), [NoribenSandbox.py:206-230](), [NoribenSandbox.py:233-247](), [NoribenSandbox.py:250-263](), [NoribenSandbox.py:661-664]()

---

## File Magic Detection and Execution Control

The automation script uses the `python-magic` library to identify file types and control execution behavior:

| Magic Result Pattern | Execution Behavior | File Extension Used |
|---------------------|-------------------|---------------------|
| Starts with `PE32`, no `DLL` | Automatic execution | `.exe` |
| Contains `DOS batch` | Automatic execution | `.bat` |
| Contains `DLL` | `dontrun = True` | `.exe` |
| Other file types | `dontrun = True` | N/A |

When `dontrun` is set to `True`, Noriben launches but the sample is not executed (monitoring mode only):

```python
# Sample staging logic
if dontrun:
    filename = '{}{}'.format(config['guest_malware_path'], host_malware_name_base)
elif 'DOS batch' in magic_result:
    filename = '{}{}.bat'.format(config['guest_malware_path'], host_malware_name_base)
else:
    filename = '{}{}.exe'.format(config['guest_malware_path'], host_malware_name_base)
```

**Sources:** [NoribenSandbox.py:183-189](), [NoribenSandbox.py:446-469](), [NoribenSandbox.py:700-707](), [NoribenSandbox.py:751-758]()

---

## Error Handling and Tolerance

NoribenSandbox tracks errors through the `error_count` global variable and the `noriben_errors` dictionary:

```python
noriben_errors = {
    1: 'PML file was not found',
    2: 'Unable to find procmon.exe',
    3: 'Unable to create output directory',
    4: 'Windows is refusing execution based upon permissions',
    # ... additional error codes
}
```

The `error_tolerance` configuration setting (default in config) controls batch processing behavior:

```python
if error_count >= int(config['error_tolerance']):
    print('[!] Too many errors encountered in this run. Exiting.')
    sys.exit(100)
```

Error messages include both hexadecimal return codes and human-readable descriptions:

```
[!] Error trying to copy file to guest. Error 0x6: Could not find malware file
```

**Sources:** [NoribenSandbox.py:46-62](), [NoribenSandbox.py:64](), [NoribenSandbox.py:172-173](), [NoribenSandbox.py:742-744]()

---

## Understanding the Output Archive

Each successful execution produces a ZIP archive named `<sample_name>_NoribenReport.zip`:

```mermaid
graph TB
    ANALYSIS["Malware Analysis<br/>Completes in Guest"] --> GUESTZIP["guest_temp_zip location<br/>(config: guest_temp_zip)"]
    GUESTZIP --> ZIP["ZIP Archive Created<br/>Contains all log files<br/>[NoribenSandbox.py:396-401]"]
    ZIP --> COPY["copyFileFromGuestToHost<br/>[NoribenSandbox.py:405-410]"]
    COPY --> HOST["Host Location:<br/>report_path_structure<br/>(default: malware_dir/name_NoribenReport.zip)"]
    
    HOST --> EXTRACT["User Extracts ZIP"]
    EXTRACT --> TXT["Noriben_*.txt<br/>Human-readable analysis"]
    EXTRACT --> CSV["Noriben_*.csv<br/>Filtered event data"]
    EXTRACT --> TIMELINE["Noriben_*_timeline.csv<br/>Chronological view"]
    EXTRACT --> PML["Noriben_*.pml<br/>Raw Procmon log"]
```

The report path is constructed using the `report_path_structure` configuration value (default: `{0}\\{1}_NoribenReport.zip`), where `{0}` is the malware directory and `{1}` is the base filename.

**Sources:** [NoribenSandbox.py:403-411](), [NoribenSandbox.py:395-401]()

---

## Troubleshooting Common Issues

### VM Not Reverting or Starting

**Symptom:** Error messages like "Error trying to start VM. Error 0x1"

**Solution:** Verify configuration values:
```bash
# Check vmrun path exists
ls "C:\Program Files\VMware\vmrun.exe"

# Check VMX path is correct
cat Noriben.config | grep vmx

# Verify snapshot name matches VM snapshot
vmrun listSnapshots "path\to\vm.vmx"
```

**Sources:** [NoribenSandbox.py:211-213](), [NoribenSandbox.py:245-247]()

### File Copy Failures

**Symptom:** "Error trying to copy file to guest"

**Solution:** Ensure VM credentials are correct and VMware Tools / VirtualBox Guest Additions are installed:
```bash
# Test credentials manually
vmrun -gu username -gp password listProcessesInGuest "path\to\vm.vmx"
```

**Sources:** [NoribenSandbox.py:259-263]()

### Magic Library Not Found

**Symptom:** "could not find any magic files!"

**Solution:** Install python-magic and libmagic dependencies:
```bash
pip install python-magic
# On Windows, also install: pip install python-magic-bin
```

Or specify magic file location explicitly:
```bash
python NoribenSandbox.py -f sample.exe --magic C:\path\to\magic.mgc
```

**Sources:** [NoribenSandbox.py:670-686]()

### Missing Python Module Error

**Symptom:** Script exits with error code 11

**Solution:** Install required dependencies:
```bash
pip install python-magic
```

**Sources:** [NoribenSandbox.py:43](), [NoribenSandbox.py:57]()

---

## Next Steps

After successfully running your first automated analysis:

1. **Review Report Contents:** See [Report Formats](#6.1) to understand the output files
2. **Customize Configuration:** See [Noriben.config Reference](#4.1) for detailed configuration options
3. **Batch Process Samples:** Use directory mode for analyzing multiple samples efficiently
4. **Customize Filtering:** See [Approvelist System](#4.2) to reduce false positives
5. **Advanced Features:** Explore post-execution scripts ([Post-Execution Scripts](#5.5)) for custom data collection
6. **Alternative Platforms:** Try [Platform-Specific Scripts](#5.4) for shell-based automation

For comprehensive automation documentation, see [Automated Sandbox System](#5).

**Sources:** [NoribenSandbox.py:1-768](), [README.md:1-105]()

---

# Page: Core Analysis Engine

# Core Analysis Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Noriben.py](Noriben.py)
- [README.md](README.md)
- [images/noriben_logo.png](images/noriben_logo.png)

</details>



The Core Analysis Engine is the central component of Noriben, implemented in `Noriben.py`. This script orchestrates Procmon to capture system activity, processes the resulting logs, applies filtering rules, enriches data with external intelligence sources, and generates comprehensive analysis reports. It serves as both a standalone malware analysis tool for interactive use and as the execution engine called by automation scripts.

For information about automated VM-based execution using this engine, see [Automated Sandbox System](#5). For configuration details, see [Configuration System](#4). For understanding the generated output files, see [Analysis Output and Reports](#6).

## Architecture Overview

The Core Analysis Engine follows a linear pipeline architecture where each stage transforms data from one format to another, progressively refining raw system events into actionable intelligence.

**Primary Execution Flow**

```mermaid
flowchart TD
    Start["main()"] --> ConfigLoad["read_config()<br/>Load configuration"]
    ConfigLoad --> ArgParse["Parse command-line<br/>arguments"]
    ArgParse --> Mode{Execution<br/>Mode?}
    
    Mode -->|Reanalyze PML| PMLMode["Process existing<br/>PML file"]
    Mode -->|Reanalyze CSV| CSVMode["Process existing<br/>CSV file"]
    Mode -->|Live Capture| LiveMode["Launch new<br/>capture"]
    
    PMLMode --> PMLConvert["process_pml_to_csv()"]
    PMLConvert --> ParseStage
    
    CSVMode --> ParseStage
    
    LiveMode --> CheckProcmon["check_procmon()<br/>Locate executable"]
    CheckProcmon --> LaunchCapture["launch_procmon_capture()<br/>Start Procmon"]
    LaunchCapture --> ExecMalware{Execute<br/>Malware?}
    ExecMalware -->|Yes| RunCmd["subprocess.Popen()<br/>Execute --cmd"]
    ExecMalware -->|No| ManualExec["Wait for manual<br/>execution"]
    RunCmd --> Wait["Sleep for<br/>timeout_seconds"]
    ManualExec --> Wait
    Wait --> Terminate["terminate_procmon()"]
    Terminate --> Convert["process_pml_to_csv()"]
    Convert --> ParseStage["parse_csv()"]
    
    ParseStage --> Generate["Generate report<br/>and timeline"]
    Generate --> Output["Write TXT and CSV<br/>output files"]
    Output --> Done["terminate_self()"]
```

**Sources:** [Noriben.py:1156-1460]()

The engine supports three distinct operational modes:

| Mode | Trigger | Purpose | Function Entry Point |
|------|---------|---------|---------------------|
| Live Capture | Default execution | Monitor malware execution in real-time | `main()` → `launch_procmon_capture()` |
| PML Reanalysis | `--pml <file>` | Reprocess existing Procmon binary log | `main()` → `process_pml_to_csv()` |
| CSV Reanalysis | `--csv <file>` | Reparse existing CSV with updated filters | `main()` → `parse_csv()` |

**Sources:** [Noriben.py:1297-1355]()

## Core Components

### Configuration Management

The engine uses a hierarchical configuration system where settings cascade from multiple sources with increasing precedence:

```mermaid
flowchart LR
    Default["Noriben.config<br/>(default location)"] --> ConfigDict["config dictionary"]
    UserConfig["--config <file><br/>(user-specified)"] -.->|Override| ConfigDict
    CLIArgs["Command-line<br/>arguments"] -.->|Override| ConfigDict
    
    ConfigDict --> GlobalApprove["global_approvelist"]
    ConfigDict --> RegApprove["reg_approvelist"]
    ConfigDict --> FileApprove["file_approvelist"]
    ConfigDict --> CmdApprove["cmd_approvelist"]
    ConfigDict --> NetApprove["net_approvelist"]
    ConfigDict --> HashApprove["hash_approvelist"]
    
    ConfigDict --> ProcmonPath["procmon executable path"]
    ConfigDict --> OutputPath["output_folder"]
    ConfigDict --> YaraPath["yara_folder"]
    ConfigDict --> VTKey["virustotal_api_key"]
    ConfigDict --> Timeout["timeout_seconds"]
    ConfigDict --> HashType["hash_type"]
```

**Sources:** [Noriben.py:225-271](), [Noriben.py:1195-1295]()

The `read_config()` function parses the configuration file and populates six global approvelist variables along with operational parameters. Configuration sections include:

- **[Noriben]**: Core operational settings (procmon path, output folder, timeout, debug mode)
- **[Filters]**: Six category-specific approvelist arrays for filtering events

**Sources:** [Noriben.py:225-271]()

### Procmon Orchestration

The engine controls the Procmon executable through three primary functions that manage its lifecycle:

```mermaid
sequenceDiagram
    participant Main as main()
    participant Launch as launch_procmon_capture()
    participant Procmon as Procmon.exe
    participant Term as terminate_procmon()
    participant Convert as process_pml_to_csv()
    
    Main->>Launch: Start capture
    Launch->>Procmon: /BackingFile /Quiet /Minimized
    Note over Launch: Sleep 3 seconds
    Launch-->>Main: Process started
    
    Note over Main: Malware execution<br/>+ timeout period
    
    Main->>Term: Stop capture
    Term->>Procmon: /Terminate
    Procmon-->>Term: Graceful shutdown
    Note over Term: timeout=600s
    Term-->>Main: Capture complete
    
    Main->>Convert: Convert PML to CSV
    Convert->>Procmon: /OpenLog /SaveApplyFilter /saveas
    Procmon-->>Convert: CSV file created
    Convert-->>Main: Conversion complete
```

**Sources:** [Noriben.py:805-848](), [Noriben.py:774-803]()

**Function: `launch_procmon_capture(procmonexe, pml_file, pmc_file)`**

Initiates Procmon with a backing file for event capture. The command line constructed is:

```
"{procmon}" /BackingFile "{pml_file}" /Quiet /Minimized [/LoadConfig "{pmc_file}"]
```

The function starts the process asynchronously using `subprocess.Popen()` and sleeps for 3 seconds to ensure Procmon initializes before returning control.

**Sources:** [Noriben.py:805-824]()

**Function: `terminate_procmon(procmonexe)`**

Cleanly terminates Procmon capture using the `/Terminate` flag. Implements a 600-second timeout to prevent indefinite hangs. If the timeout expires, the process is forcibly killed using `process.kill()`.

**Sources:** [Noriben.py:827-848]()

**Function: `process_pml_to_csv(procmonexe, pml_file, pmc_file, csv_file)`**

Converts the binary PML format to CSV for parsing. The command line is:

```
"{procmon}" /OpenLog "{pml_file}" /SaveApplyFilter /saveas "{csv_file}" [/LoadConfig "{pmc_file}"]
```

The `/SaveApplyFilter` flag ensures that any PMC filter rules are applied during conversion. This function is synchronous and waits for completion.

**Sources:** [Noriben.py:774-803]()

### Event Processing Pipeline

The `parse_csv()` function is the heart of the analysis engine, transforming raw Procmon events into categorized, enriched intelligence.

```mermaid
flowchart TD
    Start["parse_csv(csv_file, report, timeline)"] --> Init["Initialize output lists:<br/>process_output[]<br/>file_output[]<br/>reg_output[]<br/>net_output[]<br/>error_output[]"]
    
    Init --> YaraCheck{yara_folder<br/>configured?}
    YaraCheck -->|Yes| YaraLoad["yara_import_rules()<br/>Load YARA rules"]
    YaraCheck -->|No| StartParse
    YaraLoad --> StartParse["Open CSV with<br/>csv.DictReader()"]
    
    StartParse --> LoopStart["For each row<br/>in CSV"]
    LoopStart --> EventType{Operation<br/>Type?}
    
    EventType -->|Process Create| ProcCreate["Check cmd_approvelist<br/>Extract cmdline & PID<br/>generalize_var() if enabled"]
    EventType -->|CreateFile| FileCreate["Check file_approvelist<br/>hash_file()<br/>yara_filescan()<br/>virustotal_query_hash()"]
    EventType -->|SetDispositionInformationFile| FileDelete["Check file_approvelist<br/>Extract path"]
    EventType -->|SetRenameInformationFile| FileRename["Check file_approvelist<br/>Extract from/to paths"]
    EventType -->|RegCreateKey| RegCreate["Check reg_approvelist<br/>Deduplicate entries"]
    EventType -->|RegSetValue| RegSet["Check reg_approvelist<br/>Parse Length & Data fields"]
    EventType -->|RegDeleteValue/Key| RegDelete["Check reg_approvelist"]
    EventType -->|UDP Send/Receive| UDPNet["Check net_approvelist<br/>protocol_replace()"]
    EventType -->|TCP Send/Receive| TCPNet["Check net_approvelist<br/>protocol_replace()"]
    
    ProcCreate --> Append["Append to process_output[]<br/>& timeline[]"]
    FileCreate --> Append
    FileDelete --> Append
    FileRename --> Append
    RegCreate --> Append
    RegSet --> Append
    RegDelete --> Append
    UDPNet --> Append
    TCPNet --> Append
    
    Append --> LoopStart
    LoopStart -->|Done| BuildReport["Build report sections:<br/>Header, Processes,<br/>Files, Registry,<br/>Network, Unique Hosts"]
    BuildReport --> Return["Return via<br/>report[] and timeline[]"]
```

**Sources:** [Noriben.py:850-1153]()

#### Event Categories and Operations

The parser recognizes and processes nine distinct Procmon operation types:

| Category | Operations Monitored | Approvelist Applied | Enrichment |
|----------|---------------------|--------------------|--------------|
| Process | `Process Create` | `cmd_approvelist` | Command line, PIDs |
| File | `CreateFile`, `SetDispositionInformationFile`, `SetRenameInformationFile` | `file_approvelist` | MD5/SHA1/SHA256, YARA, VirusTotal |
| Registry | `RegCreateKey`, `RegSetValue`, `RegDeleteValue`, `RegDeleteKey` | `reg_approvelist` | Data values (if Length > 0) |
| Network | `UDP Send`, `UDP Receive`, `TCP Send`, `TCP Receive` | `net_approvelist` | Protocol resolution, unique hosts |

**Sources:** [Noriben.py:885-1067]()

#### Filtering Mechanism

The `approvelist_scan()` function implements the filtering system:

```python
def approvelist_scan(approvelist, data):
    for event in data.values():
        for good_item in approvelist + global_approvelist:
            good_item = os.path.expandvars(good_item).replace('\\', '\\\\')
            search_result = re.search(good_item, event, flags=re.IGNORECASE)
            if search_result:
                return True
    return False
```

This function:
1. Merges category-specific approvelist with `global_approvelist`
2. Expands environment variables in patterns (e.g., `%WinDir%`)
3. Performs case-insensitive regex matching against all event fields
4. Returns `True` if any pattern matches (event is filtered out)

**Sources:** [Noriben.py:750-771]()

### Path Generalization

The engine can transform absolute Windows paths into portable environment variable representations:

```mermaid
flowchart LR
    Init["generalize_vars_init()"] --> BuildList["Build path_general_list[]<br/>from environment variables"]
    BuildList --> Vars["Environment variables:<br/>%AllUsersProfile%<br/>%LocalAppData%<br/>%AppData%<br/>%ProgramFiles%<br/>%ProgramData%<br/>%Public%<br/>%Temp%<br/>%UserProfile%<br/>%WinDir%"]
    
    Vars --> Expand["os.path.expandvars()<br/>Resolve to actual paths"]
    Expand --> Store["Store as [var, path] tuples"]
    
    Parse["parse_csv() encounters path"] --> Check{generalize_paths<br/>enabled?}
    Check -->|Yes| GenFunc["generalize_var(path_string)"]
    Check -->|No| Output
    GenFunc --> Replace["re.sub() replace each<br/>resolved path with variable"]
    Replace --> Output["Generalized path"]
```

**Sources:** [Noriben.py:356-412](), [Noriben.py:890-891](), [Noriben.py:925-926]()

This feature is particularly valuable for IOC (Indicator of Compromise) generation, as it makes file paths portable across different systems. For example:

- `C:\Users\analyst\AppData\Roaming\malware.exe` → `%AppData%\malware.exe`
- `C:\Windows\System32\cmd.exe` → `%WinDir%\System32\cmd.exe`

## External Service Integrations

### YARA Pattern Matching

The engine integrates YARA for signature-based file detection:

```mermaid
flowchart TD
    Config{yara_folder<br/>specified?} -->|Yes| Import["yara_import_rules(yara_path)"]
    Config -->|No| Skip["Skip YARA scanning"]
    
    Import --> ListFiles["os.listdir()<br/>Find .yar files"]
    ListFiles --> Validate["yara_rule_check()<br/>Compile & validate each"]
    Validate --> CompileAll["yara.compile(filepaths=yara_files)"]
    CompileAll --> RulesObj["Return yara.Rules object"]
    
    RulesObj --> UsedIn["Used in parse_csv()"]
    UsedIn --> FileEvent["CreateFile event<br/>SUCCESS result"]
    FileEvent --> ScanCall["yara_filescan(path, rules)"]
    ScanCall --> Match["rules.match(file_path)"]
    Match --> Result{Matches<br/>found?}
    Result -->|Yes| Format["Format as:<br/>[YARA: rule1, rule2]"]
    Result -->|No| Empty["Return empty string"]
    Format --> AppendOutput
    Empty --> AppendOutput["Append to file_output[]"]
```

**Sources:** [Noriben.py:560-641](), [Noriben.py:904-905]()

**Function: `yara_import_rules(yara_path)`**

Scans a directory for `.yar` files, validates each through compilation, and returns a unified `yara.Rules` object. Invalid rules are logged to debug output but do not halt execution.

**Sources:** [Noriben.py:580-612]()

**Function: `yara_filescan(file_path, rules)`**

Scans a single file against loaded rules. Returns a formatted string like `[YARA: Trojan.Generic, Backdoor.RAT]` if matches are found, or an empty string otherwise. Handles `yara.Error` exceptions gracefully (e.g., file access denied).

**Sources:** [Noriben.py:615-640]()

### VirusTotal Intelligence

When a valid API key is configured, the engine queries VirusTotal for file reputation data:

```mermaid
flowchart TD
    Start["CreateFile event detected"] --> Hash["hash_file(path)<br/>Compute hash"]
    Hash --> ApproveCheck{Hash in<br/>hash_approvelist?}
    ApproveCheck -->|Yes| Skip["Skip VirusTotal query"]
    ApproveCheck -->|No| VTEnabled{use_virustotal<br/>enabled?}
    VTEnabled -->|No| Continue["Continue without VT"]
    VTEnabled -->|Yes| Cache{Hash in<br/>vt_results?}
    Cache -->|Yes| UseCached["Return cached result"]
    Cache -->|No| Query["virustotal_query_hash(hash, path)"]
    
    Query --> HTTPReq["requests.post()<br/>VT API v2"]
    HTTPReq --> Status{HTTP Status}
    
    Status -->|200 OK| ParseResp["Parse JSON response"]
    Status -->|204 Rate Limit| Sleep["Sleep 60s<br/>Retry"]
    Status -->|404 Not Found| Upload["virustotal_upload_file(path)<br/>Submit sample"]
    
    ParseResp --> RespCode{response_code}
    RespCode -->|1 SUCCESS| Format["Format as:<br/>[VT: X/Y]"]
    RespCode -->|-2 IN_QUEUE| WaitRetry["Sleep 30s<br/>Retry query"]
    RespCode -->|0 NOT_EXIST| Upload
    
    Upload --> RetryQuery["Recursive call:<br/>virustotal_query_hash()"]
    
    Format --> StoreCache["vt_results[hash] = result<br/>vt_dump.append(data)"]
    StoreCache --> Return["Return result string"]
    UseCached --> Return
    Skip --> Return
    Continue --> Return
```

**Sources:** [Noriben.py:434-558](), [Noriben.py:922-923]()

**Function: `virustotal_query_hash(hashval, path)`**

Implements intelligent caching and rate limiting:

1. **Cache Check**: First checks `vt_results` dictionary for previous queries
2. **Rate Limiting**: Automatically sleeps 60 seconds on HTTP 204 responses
3. **Auto-Upload**: Submits files not in VT database using `virustotal_upload_file()`
4. **Queue Handling**: Retries after 30 seconds for samples in analysis queue
5. **Result Format**: Returns `[VT: positives/total]` (e.g., `[VT: 42/70]`)

The function also populates the `vt_dump` list with full JSON responses for debug logging.

**Sources:** [Noriben.py:460-557]()

### Hash Whitelisting

The engine supports MD5/SHA1/SHA256 hash whitelists to filter known-good files:

```mermaid
flowchart LR
    CLI["--hash <file>"] --> Read["read_hash_file(hash_filename)"]
    Read --> Parse["csv.DictReader()<br/>Parse file"]
    Parse --> Validate["Validate hex format<br/>& length (32/40/64)"]
    Validate --> Append["Append to<br/>hash_approvelist[]"]
    
    FileEvent["CreateFile event"] --> HashCalc["hash_file(path)"]
    HashCalc --> HashCheck{Hash in<br/>hash_approvelist?}
    HashCheck -->|Yes| Skip["Skip event<br/>(filtered)"]
    HashCheck -->|No| Process["Process normally<br/>with VT/YARA"]
```

**Sources:** [Noriben.py:415-431](), [Noriben.py:917-919]()

This feature is particularly useful for filtering out legitimate system files when analyzing malware that touches many Windows components.

## Error Handling

The engine uses a centralized error code system defined in the `noriben_errors` dictionary:

| Code | Error Name | Description |
|------|-----------|-------------|
| 0 | Successful execution | Normal termination |
| 1 | PML file was not found | Procmon log missing after capture |
| 2 | Unable to find procmon.exe | Procmon executable not in path or script directory |
| 3 | Unable to create output directory | Filesystem permissions issue |
| 4 | Windows refusing execution | File permissions or policy block |
| 5 | Could not create CSV | PML conversion failure |
| 6 | Could not find malware file | `--cmd` target doesn't exist |
| 7 | Error converting PML to CSV | Procmon conversion error |
| 8 | Error creating PML | Procmon capture failure |
| 10 | Invalid arguments given | Command-line argument error |
| 11 | Missing Python module | Required library not installed |
| 12 | Error in host module configuration | Config file parse error |
| 13 | Required file not found | General file not found |
| 14 | Configuration issue | Invalid configuration value |
| 50 | General error | Catch-all error code |

**Sources:** [Noriben.py:191-222]()

The `terminate_self(error)` function provides graceful shutdown:

1. Prints error code and message using `get_error(code)`
2. If `troubleshoot` mode is enabled, pauses for user input
3. Calls `sys.exit(error)` with the appropriate code

**Sources:** [Noriben.py:304-318]()

## Logging and Debugging

The engine implements a two-phase logging system through the `log_debug()` function:

**Phase 1: Pre-initialization**
- Debug messages append to `debug_messages[]` list
- File path not yet determined

**Phase 2: Post-initialization**
- `debug_file` path is set (e.g., `Noriben_<timestamp>.log`)
- Buffer is flushed to file using `logging.basicConfig()`
- Subsequent messages write directly to log file

**Sources:** [Noriben.py:321-353]()

When `debug` mode is enabled, the engine logs:
- Configuration values loaded
- Each Procmon command line executed
- Each event type encountered during parsing
- YARA and VirusTotal query details
- Full VirusTotal JSON responses (saved as `.vt.json` file)

## Output Generation

The engine produces three primary output formats:

```mermaid
flowchart TD
    ParseComplete["parse_csv() complete"] --> BuildReport["Build report[] list"]
    BuildReport --> Sections["Add sections:<br/>Header w/ timing<br/>Processes Created<br/>File Activity<br/>Registry Activity<br/>Network Traffic<br/>Unique Hosts<br/>Errors (if any)"]
    
    Sections --> WriteTXT["Write TXT file:<br/>codecs.open().write()<br/>Join with \\r\\n"]
    Sections --> WriteTimeline["Write Timeline CSV:<br/>csv.writer()<br/>Chronological events"]
    Sections --> WriteVT["Write VT JSON:<br/>json.dump()<br/>(if debug enabled)"]
    
    WriteTXT --> Files["Noriben_<timestamp>.txt<br/>Noriben_<timestamp>.csv<br/>Noriben_<timestamp>_timeline.csv<br/>Noriben_<timestamp>.log"]
    WriteTimeline --> Files
    WriteVT --> Files
    
    Files --> Open{headless<br/>mode?}
    Open -->|No| Launch["open_file_with_assoc()<br/>Open TXT in default app"]
    Open -->|Yes| Skip["Skip opening"]
    
    Launch --> Done
    Skip --> Done["terminate_self(0)"]
```

**Sources:** [Noriben.py:1083-1150](), [Noriben.py:1448-1455]()

**Text Report Structure:**
```
-=] Sandbox Analysis Report generated by Noriben v2.0.1
-=] https://github.com/Rurik/Noriben

-=] Analysis of command line: <cmd>
-=] Execution time: X.XX seconds
-=] Processing time: X.XX seconds
-=] Analysis time: X.XX seconds

Processes Created:
==================
[CreateProcess] process.exe:1234 > "C:\path\to\child.exe --arg"  [Child PID: 5678]

File Activity:
==================
[CreateFile] process.exe:1234 > C:\path\to\file.dat  [SHA256: abc...] [YARA: rule] [VT: 5/70]
[DeleteFile] process.exe:1234 > C:\temp\victim.txt
[RenameFile] process.exe:1234 > C:\old.dat => C:\new.dat

Registry Activity:
==================
[RegCreateKey] process.exe:1234 > HKLM\Software\Malware\Key
[RegSetValue] process.exe:1234 > HKCU\...\Value  =  Data

Network Traffic:
==================
[TCP] process.exe:1234 > 192.168.1.1:443
[UDP] process.exe:1234 > 8.8.8.8:53

Unique Hosts:
==================
192.168.1.1
8.8.8.8
malicious-domain.com
```

**Timeline CSV Format:**
```
Timestamp,Category,Operation,Process,PID,Details,...
13:45:22.123,Process,CreateProcess,malware.exe,1234,"cmd.exe",5678
13:45:23.456,File,CreateFile,malware.exe,1234,C:\temp\payload.dll,SHA256,abc123...
13:45:24.789,Registry,RegSetValue,malware.exe,1234,HKCU\Run\Startup,=,payload.dll
13:45:25.012,Network,TCP Send,malware.exe,1234,192.168.1.1:443
```

**Sources:** [Noriben.py:1083-1150]()

## Session Management

The engine uses timestamp-based session identifiers generated by `get_session_name()`:

```python
datetime.datetime.now().strftime('%d_%b_%y__%H_%M_%f')
# Example: 15_Nov_23__14_23_456789
```

This identifier prefixes all output files for a given execution, enabling correlation of TXT, CSV, PML, and log files from the same analysis session.

**Sources:** [Noriben.py:723-730](), [Noriben.py:1367-1373]()

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Noriben.py](Noriben.py)

</details>



## Purpose and Scope

This page documents all command-line arguments, options, and usage patterns for `Noriben.py`, the core malware analysis engine. It covers argument syntax, execution modes, and how command-line options interact with configuration files.

For information about automated sandbox execution, see [NoribenSandbox.py](#5.1). For configuration file settings, see [Noriben.config Reference](#4.1).

---

## CLI Execution Modes

Noriben.py supports three distinct execution modes based on command-line arguments:

```mermaid
flowchart TD
    START["Noriben.py Execution"]
    
    CHECK_PML{"--pml specified?"}
    CHECK_CSV{"--csv specified?"}
    CHECK_CMD{"--cmd specified?"}
    
    MODE_REPARSE_PML["Re-analysis Mode:<br/>Parse existing PML"]
    MODE_REPARSE_CSV["Re-analysis Mode:<br/>Parse existing CSV"]
    MODE_LIVE_CMD["Live Analysis Mode:<br/>Execute malware automatically"]
    MODE_LIVE_MANUAL["Live Analysis Mode:<br/>Manual execution"]
    
    CONVERT_PML["process_pml_to_csv()"]
    PARSE["parse_csv()"]
    
    START --> CHECK_PML
    CHECK_PML -->|Yes| MODE_REPARSE_PML
    CHECK_PML -->|No| CHECK_CSV
    
    CHECK_CSV -->|Yes| MODE_REPARSE_CSV
    CHECK_CSV -->|No| CHECK_CMD
    
    CHECK_CMD -->|Yes| MODE_LIVE_CMD
    CHECK_CMD -->|No| MODE_LIVE_MANUAL
    
    MODE_REPARSE_PML --> CONVERT_PML
    CONVERT_PML --> PARSE
    MODE_REPARSE_CSV --> PARSE
    
    MODE_LIVE_CMD --> LAUNCH["launch_procmon_capture()"]
    MODE_LIVE_MANUAL --> LAUNCH
    LAUNCH --> EXEC["Execute malware"]
    EXEC --> TERM["terminate_procmon()"]
    TERM --> CONVERT_PML
    
    PARSE --> OUTPUT["Generate Reports"]
```

**Sources:** [Noriben.py:1156-1460]()

---

## Complete Argument Reference

The following table documents all command-line arguments accepted by `Noriben.py`:

| Argument | Short Form | Type | Default | Description |
|----------|------------|------|---------|-------------|
| `--csv` | `-c` | String | None | Path to existing CSV file for re-analysis |
| `--pml` | `-p` | String | None | Path to existing PML file for re-analysis |
| `--filter` | `-f` | String | `ProcmonConfiguration.PMC` | Path to Procmon filter configuration file |
| `--config` | None | String | `Noriben.config` | Path to configuration file |
| `--hash` | None | String | None | Path to hash approvelist file |
| `--hashtype` | None | Choice | `SHA256` | Hash algorithm: `MD5`, `SHA1`, or `SHA256` |
| `--headless` | None | Boolean | `False` | Do not open results after processing |
| `--human` | None | Boolean | `False` | Perform human mouse emulation |
| `--timeout` | `-t` | Integer | `120` | Number of seconds to collect activity |
| `--output` | None | String | `''` | Folder to store output files |
| `--yara` | None | String | None | Folder containing YARA rules |
| `--cmd` | None | String | None | Command line to execute (in quotes) |
| `--debug` | `-d` | Boolean | `False` | Enable debug logging |
| `--troubleshoot` | None | Boolean | `False` | Pause before exit for troubleshooting |

**Sources:** [Noriben.py:1173-1190](), [Noriben.py:187]()

---

## Argument Categories

### Re-analysis Arguments

These arguments enable re-processing of previously captured data without running new malware:

```mermaid
graph LR
    subgraph "Re-analysis Flow"
        PML["--pml<br/>existing.pml"]
        CSV["--csv<br/>existing.csv"]
        
        PML_PROC["process_pml_to_csv()"]
        CSV_PARSE["parse_csv()"]
        
        PML --> PML_PROC
        PML_PROC --> CSV_PARSE
        CSV --> CSV_PARSE
    end
    
    subgraph "Optional Modifiers"
        OUTPUT["--output<br/>Report destination"]
        YARA["--yara<br/>YARA rules folder"]
        HASH["--hash<br/>Hash approvelist"]
    end
    
    OUTPUT -.->|"Modifies"| CSV_PARSE
    YARA -.->|"Modifies"| CSV_PARSE
    HASH -.->|"Modifies"| CSV_PARSE
```

**Usage Examples:**

```bash
# Re-analyze existing PML with new filters
Noriben.py --pml Noriben_capture.pml --yara C:\rules

# Re-analyze CSV with hash approvelist
Noriben.py --csv Noriben_capture.csv --hash known_good.txt

# Re-analyze PML to different output directory
Noriben.py --pml old_capture.pml --output C:\new_analysis
```

**Implementation Details:**
- When `--pml` is specified, code checks [Noriben.py:1298-1330]()
- When `--csv` is specified, code checks [Noriben.py:1333-1355]()
- Both modes skip Procmon launching and go directly to parsing

**Sources:** [Noriben.py:1298-1355]()

---

### Live Analysis Arguments

These arguments control real-time malware execution and monitoring:

```mermaid
graph TB
    subgraph "Execution Control"
        CMD["--cmd 'malware.exe -arg'<br/>Automatic execution"]
        TIMEOUT["--timeout 300<br/>Duration in seconds"]
        HUMAN["--human<br/>Mouse emulation"]
    end
    
    subgraph "Monitoring Configuration"
        FILTER["--filter custom.pmc<br/>Procmon filters"]
    end
    
    subgraph "Analysis Enhancement"
        YARA["--yara C:\rules<br/>Pattern matching"]
        HASH["--hash known_good.txt<br/>Hash filtering"]
        HASHTYPE["--hashtype SHA256<br/>Hash algorithm"]
    end
    
    subgraph "Output Control"
        OUTPUT["--output C:\reports<br/>Output directory"]
        HEADLESS["--headless<br/>No GUI opening"]
    end
    
    subgraph "Procmon Execution"
        LAUNCH["launch_procmon_capture()"]
        EXEC["Execute Malware"]
        WAIT["Sleep timeout_seconds"]
        TERM["terminate_procmon()"]
    end
    
    CMD --> EXEC
    TIMEOUT --> WAIT
    HUMAN --> EXEC
    FILTER --> LAUNCH
    
    LAUNCH --> EXEC
    EXEC --> WAIT
    WAIT --> TERM
    
    YARA -.->|"parse_csv()"| TERM
    HASH -.->|"parse_csv()"| TERM
    HASHTYPE -.->|"hash_file()"| TERM
    
    OUTPUT -.->|"File paths"| TERM
    HEADLESS -.->|"Suppress GUI"| TERM
```

**Usage Examples:**

```bash
# Basic live analysis with 5 minute timeout
Noriben.py --cmd malware.exe --timeout 300

# Live analysis with command arguments
Noriben.py --cmd "malware.exe -install C:\temp"

# Live analysis with YARA scanning
Noriben.py --cmd malware.exe --yara C:\rules --timeout 180

# Live analysis with human emulation
Noriben.py --cmd document.docx --human --timeout 120

# Manual execution mode (no --cmd)
Noriben.py --timeout 300
```

**Implementation Details:**
- `--cmd` argument parsing at [Noriben.py:1360-1363]()
- Command execution via `subprocess.Popen()` at [Noriben.py:1389]()
- Fallback to `open_file_with_assoc()` at [Noriben.py:1395]() for non-executables
- Timeout loop with progress indicator at [Noriben.py:1411-1422]()

**Sources:** [Noriben.py:1360-1430](), [Noriben.py:643-662](), [Noriben.py:274-302]()

---

### Configuration Arguments

These arguments control configuration loading and debugging:

| Argument | Purpose | Code Reference |
|----------|---------|----------------|
| `--config` | Load alternate configuration file | [Noriben.py:1198-1202]() |
| `--debug` | Enable debug logging to `.log` file | [Noriben.py:1204-1205]() |
| `--troubleshoot` | Pause before exit for error inspection | [Noriben.py:1214-1215]() |

**Configuration Priority:**

```mermaid
flowchart LR
    DEFAULT["Noriben.config<br/>Default settings"]
    USER_CONFIG["--config file<br/>User-specified"]
    CLI_ARGS["CLI Arguments<br/>Highest priority"]
    
    FINAL["Final Configuration"]
    
    DEFAULT -->|"Lowest priority"| USER_CONFIG
    USER_CONFIG --> CLI_ARGS
    CLI_ARGS -->|"Highest priority"| FINAL
```

**Configuration Override Examples:**

```bash
# Use custom configuration
Noriben.py --config production.config --cmd malware.exe

# Override config with CLI arguments
Noriben.py --config base.config --timeout 600 --yara C:\custom_rules
```

**Implementation Details:**
- Default config loaded at [Noriben.py:1196-1197]()
- User config loaded at [Noriben.py:1198-1202]()
- CLI arguments override config values at [Noriben.py:1204-1225]()

**Sources:** [Noriben.py:1196-1225](), [Noriben.py:225-271]()

---

## Argument Processing Flow

The following diagram shows how command-line arguments flow through the `main()` function:

```mermaid
flowchart TD
    START["main() entry"]
    
    PARSE["argparse.ArgumentParser()<br/>Parse CLI arguments"]
    
    LOAD_DEFAULT["read_config('Noriben.config')"]
    LOAD_USER{"--config<br/>specified?"}
    USER_CONFIG["read_config(args.config)"]
    
    OVERRIDE["Apply CLI overrides:<br/>--debug, --timeout,<br/>--output, --yara, etc"]
    
    MODE_CHECK{"Execution<br/>mode?"}
    
    PML_MODE["--pml mode"]
    CSV_MODE["--csv mode"]
    LIVE_MODE["Live analysis mode"]
    
    PML_FLOW["process_pml_to_csv()<br/>pml -> csv"]
    CSV_FLOW["Skip to parse_csv()"]
    LIVE_FLOW["launch_procmon_capture()<br/>Execute malware<br/>terminate_procmon()"]
    
    PARSE_ALL["parse_csv()<br/>Apply filters, YARA,<br/>VirusTotal, hashing"]
    
    OUTPUT["Generate reports:<br/>.txt, .csv, timeline"]
    
    START --> PARSE
    PARSE --> LOAD_DEFAULT
    LOAD_DEFAULT --> LOAD_USER
    LOAD_USER -->|Yes| USER_CONFIG
    LOAD_USER -->|No| OVERRIDE
    USER_CONFIG --> OVERRIDE
    
    OVERRIDE --> MODE_CHECK
    
    MODE_CHECK -->|"args.pml"| PML_MODE
    MODE_CHECK -->|"args.csv"| CSV_MODE
    MODE_CHECK -->|"Live"| LIVE_MODE
    
    PML_MODE --> PML_FLOW
    CSV_MODE --> CSV_FLOW
    LIVE_MODE --> LIVE_FLOW
    
    PML_FLOW --> PARSE_ALL
    CSV_FLOW --> PARSE_ALL
    LIVE_FLOW --> PML_FLOW
    
    PARSE_ALL --> OUTPUT
```

**Sources:** [Noriben.py:1156-1460]()

---

## Special Argument Behaviors

### Command Line Execution (`--cmd`)

The `--cmd` argument was enhanced in version 2.0.1 to support full command lines with arguments:

```python
# Original behavior (v1.x): Only executable path
--cmd malware.exe

# Enhanced behavior (v2.0.1+): Full command line with arguments
--cmd "malware.exe -install C:\temp\data -silent"
```

**Implementation:**
- Command line stored in global `exe_cmdline` at [Noriben.py:1360-1363]()
- Parsed using `shlex.split()` at [Noriben.py:1378]() to extract base file
- Executed via `subprocess.Popen()` at [Noriben.py:1389]()
- Error handling for non-executables at [Noriben.py:1390-1400]()

**Sources:** [Noriben.py:1360-1400](), [Noriben.py:13-14]()

---

### Filter File Handling (`--filter`)

Filter file resolution follows a specific search order:

```mermaid
flowchart TD
    FILTER_ARG{"--filter<br/>specified?"}
    
    USE_DEFAULT["Use default:<br/>'ProcmonConfiguration.PMC'"]
    CHECK_EXACT["file_exists(filter_path)"]
    CHECK_CWD["file_exists(script_cwd + filter)"]
    
    USE_EXACT["Use specified path"]
    USE_CWD["Use script directory path"]
    NO_FILTER["Set use_pmc = False<br/>Continue without filters"]
    
    FILTER_ARG -->|No| USE_DEFAULT
    FILTER_ARG -->|Yes| CHECK_EXACT
    
    USE_DEFAULT --> CHECK_CWD
    CHECK_EXACT -->|Found| USE_EXACT
    CHECK_EXACT -->|Not found| NO_FILTER
    
    CHECK_CWD -->|Found| USE_CWD
    CHECK_CWD -->|Not found| NO_FILTER
```

**Implementation Details:**
- Filter argument parsing at [Noriben.py:1232-1255]()
- Filter applied during PML to CSV conversion at [Noriben.py:794-795]()
- Filter applied during Procmon launch at [Noriben.py:820-821]()

**Sources:** [Noriben.py:1232-1255](), [Noriben.py:774-803](), [Noriben.py:805-824]()

---

### Hash Type Selection (`--hashtype`)

Hash type can be specified via CLI or configuration file:

| Hash Type | Length | Use Case |
|-----------|--------|----------|
| `MD5` | 32 hex chars | Legacy compatibility |
| `SHA1` | 40 hex chars | Moderate security |
| `SHA256` | 64 hex chars | Default, recommended |

**Implementation:**
- Valid types defined at [Noriben.py:187]()
- CLI argument at [Noriben.py:1179]()
- Override applied at [Noriben.py:1224-1225]()
- Used by `hash_file()` function at [Noriben.py:704-720]()

**Usage Example:**
```bash
# Use MD5 hashing for legacy tool compatibility
Noriben.py --cmd malware.exe --hashtype MD5

# SHA256 is default if not specified
Noriben.py --cmd malware.exe
```

**Sources:** [Noriben.py:187](), [Noriben.py:1224-1225](), [Noriben.py:704-720]()

---

### Output Directory Creation (`--output`)

If the specified output directory doesn't exist, Noriben attempts to create it:

```mermaid
flowchart TD
    OUTPUT_ARG{"--output<br/>specified?"}
    
    USE_DEFAULT["Use config['output_folder']"]
    SET_FOLDER["config['output_folder'] = args.output"]
    
    CHECK_EXISTS{"Directory<br/>exists?"}
    
    TRY_CREATE["os.mkdir(output_folder)"]
    
    CREATE_SUCCESS["Use directory"]
    CREATE_FAIL["terminate_self(3)<br/>Error code: 3"]
    
    OUTPUT_ARG -->|No| USE_DEFAULT
    OUTPUT_ARG -->|Yes| SET_FOLDER
    
    USE_DEFAULT --> CHECK_EXISTS
    SET_FOLDER --> CHECK_EXISTS
    
    CHECK_EXISTS -->|Yes| CREATE_SUCCESS
    CHECK_EXISTS -->|No| TRY_CREATE
    
    TRY_CREATE -->|Success| CREATE_SUCCESS
    TRY_CREATE -->|OSError| CREATE_FAIL
```

**Implementation:**
- Output directory handling at [Noriben.py:1265-1273]()
- Error code 3 defined in `noriben_errors` at [Noriben.py:196]()

**Sources:** [Noriben.py:1265-1273](), [Noriben.py:191-208]()

---

## Argument Combinations and Usage Patterns

### Pattern 1: Basic Live Analysis

```bash
Noriben.py --cmd malware.exe --timeout 180
```

**Effect:**
- Launches Procmon
- Executes `malware.exe`
- Monitors for 180 seconds
- Generates reports in current directory

**Sources:** [Noriben.py:1383-1430]()

---

### Pattern 2: Enhanced Live Analysis

```bash
Noriben.py --cmd malware.exe --timeout 300 --yara C:\rules --output C:\analysis --debug
```

**Effect:**
- Launches Procmon with default filters
- Executes malware
- Monitors for 5 minutes
- Scans files with YARA rules from `C:\rules`
- Saves reports to `C:\analysis`
- Creates debug log file

**Sources:** [Noriben.py:1383-1430](), [Noriben.py:867-870]()

---

### Pattern 3: Re-analysis with New Intelligence

```bash
Noriben.py --pml old_capture.pml --yara new_rules --hash updated_allowlist.txt
```

**Effect:**
- Skips Procmon execution
- Converts existing PML to CSV
- Applies new YARA rules
- Applies updated hash approvelist
- Generates new reports with updated analysis

**Sources:** [Noriben.py:1298-1330]()

---

### Pattern 4: Batch Re-analysis

```bash
# First analysis with minimal features
Noriben.py --cmd malware.exe --timeout 120 --headless

# Later re-analysis with additional context
Noriben.py --pml Noriben_capture.pml --yara C:\rules --output detailed_analysis
```

**Effect:**
- First run captures raw data quickly
- Second run processes with additional intelligence
- Useful for incremental analysis workflows

**Sources:** [Noriben.py:1298-1330](), [Noriben.py:1383-1430]()

---

### Pattern 5: Manual Execution Mode

```bash
Noriben.py --timeout 600
```

**Effect:**
- Launches Procmon
- Waits for user to manually execute malware
- Monitors for 10 minutes
- Useful for complex malware requiring user interaction

**Sources:** [Noriben.py:1402-1403](), [Noriben.py:1424-1430]()

---

## Error Handling and Exit Codes

Noriben.py uses the `terminate_self()` function to exit with specific error codes:

```mermaid
flowchart LR
    subgraph "Error Codes"
        E0["0: Success"]
        E1["1: PML not found"]
        E2["2: Procmon not found"]
        E3["3: Cannot create output dir"]
        E4["4: Windows permission denied"]
        E5["5: Cannot create CSV"]
        E6["6: Malware file not found"]
        E7["7: Error converting PML to CSV"]
        E8["8: Error creating PML"]
        E10["10: Invalid arguments"]
    end
    
    subgraph "Error Function"
        TERM["terminate_self(code)"]
        GET_ERR["get_error(code)"]
        TROUBLESHOOT{"config['troubleshoot']?"}
        PAUSE["input() - Wait for user"]
        EXIT["sys.exit(code)"]
    end
    
    TERM --> GET_ERR
    GET_ERR --> TROUBLESHOOT
    TROUBLESHOOT -->|Yes| PAUSE
    TROUBLESHOOT -->|No| EXIT
    PAUSE --> EXIT
```

**Implementation:**
- Error dictionary at [Noriben.py:191-208]()
- `get_error()` function at [Noriben.py:211-222]()
- `terminate_self()` function at [Noriben.py:304-318]()

**Troubleshooting Mode:**

```bash
# Enable pause before exit to read errors
Noriben.py --cmd malware.exe --troubleshoot
```

**Sources:** [Noriben.py:191-222](), [Noriben.py:304-318]()

---

## Argument-to-Function Mapping

This diagram shows which command-line arguments affect which internal functions:

```mermaid
graph TB
    subgraph "CLI Arguments"
        ARG_CMD["--cmd"]
        ARG_TIMEOUT["--timeout"]
        ARG_FILTER["--filter"]
        ARG_YARA["--yara"]
        ARG_HASH["--hash"]
        ARG_HASHTYPE["--hashtype"]
        ARG_CONFIG["--config"]
        ARG_OUTPUT["--output"]
        ARG_HUMAN["--human"]
        ARG_HEADLESS["--headless"]
        ARG_DEBUG["--debug"]
    end
    
    subgraph "Core Functions"
        LAUNCH["launch_procmon_capture()"]
        EXEC["subprocess.Popen()"]
        TERM["terminate_procmon()"]
        CONVERT["process_pml_to_csv()"]
        PARSE["parse_csv()"]
        HASH_FUNC["hash_file()"]
        YARA_FUNC["yara_filescan()"]
        HUMAN_FUNC["human()"]
        OPEN_FUNC["open_file_with_assoc()"]
    end
    
    subgraph "Global State"
        GLOBAL_CONFIG["config dictionary"]
        GLOBAL_CMDLINE["exe_cmdline"]
        GLOBAL_HASH_AL["hash_approvelist"]
    end
    
    ARG_CMD --> GLOBAL_CMDLINE
    ARG_CMD --> EXEC
    
    ARG_TIMEOUT --> GLOBAL_CONFIG
    
    ARG_FILTER --> LAUNCH
    ARG_FILTER --> CONVERT
    
    ARG_YARA --> GLOBAL_CONFIG
    ARG_YARA --> PARSE
    ARG_YARA --> YARA_FUNC
    
    ARG_HASH --> GLOBAL_HASH_AL
    ARG_HASH --> PARSE
    
    ARG_HASHTYPE --> GLOBAL_CONFIG
    ARG_HASHTYPE --> HASH_FUNC
    
    ARG_CONFIG --> GLOBAL_CONFIG
    
    ARG_OUTPUT --> GLOBAL_CONFIG
    
    ARG_HUMAN --> GLOBAL_CONFIG
    ARG_HUMAN --> HUMAN_FUNC
    
    ARG_HEADLESS --> GLOBAL_CONFIG
    ARG_HEADLESS --> OPEN_FUNC
    
    ARG_DEBUG --> GLOBAL_CONFIG
```

**Sources:** [Noriben.py:1156-1460]()

---

## Version-Specific Features

### Version 2.0.1 Changes

The `--cmd` argument was significantly enhanced to support full command lines:

```bash
# Old limitation (v1.x)
--cmd malware.exe
# Arguments had to be part of the malware itself

# New capability (v2.0.1+)
--cmd "malware.exe -install C:\windows\temp -silent"
# Full command line with arguments supported
```

**Implementation:**
- Changelog entry at [Noriben.py:13-14]()
- Command line parsing with `shlex.split()` at [Noriben.py:1378]()

**Sources:** [Noriben.py:13-14](), [Noriben.py:1378-1381]()

---

# Page: Analysis Pipeline

# Analysis Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Noriben.py](Noriben.py)

</details>



## Purpose and Scope

This page documents the step-by-step execution flow of Noriben's core analysis engine, from the initial launch of Process Monitor through the final generation of analysis reports. It covers the orchestration logic that controls data capture, processing, and output generation.

For information about the command-line arguments that control this pipeline, see [Command-Line Interface](#3.1). For details on how individual events are categorized and filtered during CSV parsing, see [Event Processing and Filtering](#3.3). For information on YARA scanning and VirusTotal integration that occurs during parsing, see [External Service Integrations](#3.4).

---

## Pipeline Overview

The Noriben analysis pipeline consists of seven distinct phases that transform raw system activity into structured reports:

```mermaid
flowchart TD
    START["main() Entry"] --> INIT["Phase 1: Initialization<br/>Configuration, validation, setup"]
    INIT --> LAUNCH["Phase 2: Procmon Launch<br/>launch_procmon_capture()"]
    LAUNCH --> EXEC["Phase 3: Malware Execution<br/>subprocess.Popen() or open_file_with_assoc()"]
    EXEC --> CAPTURE["Phase 4: Capture Duration<br/>time.sleep() or KeyboardInterrupt"]
    CAPTURE --> TERM["Phase 5: Procmon Termination<br/>terminate_procmon()"]
    TERM --> CONVERT["Phase 6: PML to CSV Conversion<br/>process_pml_to_csv()"]
    CONVERT --> PARSE["Phase 7: CSV Parsing<br/>parse_csv()"]
    PARSE --> OUTPUT["Phase 8: Report Generation<br/>codecs.open().write()"]
    OUTPUT --> END["terminate_self(0)"]
    
    INIT -.->|Error paths| TERMERR["terminate_self(error_code)"]
    LAUNCH -.->|Error paths| TERMERR
    EXEC -.->|Error paths| TERMERR
    CONVERT -.->|Error paths| TERMERR
    PARSE -.->|Error paths| TERMERR
```

**Sources:** [Noriben.py:1156-1460]()

---

## Phase 1: Initialization and Setup

The pipeline begins in the `main()` function with configuration loading, path validation, and environment preparation.

### Configuration Loading Sequence

```mermaid
flowchart LR
    START["argparse.ArgumentParser()"] --> DEFCONFIG["read_config()<br/>'Noriben.config'"]
    DEFCONFIG --> USERCONFIG{"args.config<br/>specified?"}
    USERCONFIG -->|Yes| READUSER["read_config()<br/>custom config"]
    USERCONFIG -->|No| OVERRIDE
    READUSER --> OVERRIDE["Command-line<br/>argument overrides"]
    OVERRIDE --> VALIDATE["Path validation:<br/>check_procmon()<br/>file_exists()"]
    VALIDATE --> INITDONE["Initialization Complete"]
```

**Key Operations:**

| Operation | Function | Purpose |
|-----------|----------|---------|
| Parse arguments | `argparse.ArgumentParser()` | Extract CLI parameters |
| Load default config | `read_config('Noriben.config')` | Read base configuration |
| Load user config | `read_config(args.config)` | Override with user settings |
| Apply CLI overrides | Direct assignment to `config` dict | Highest precedence settings |
| Validate Procmon | `check_procmon()` | Locate procmon.exe in PATH |
| Create output dir | `os.mkdir()` | Ensure output folder exists |
| Initialize paths | Variable assignments | Set PML, CSV, TXT file paths |

**Sources:** [Noriben.py:1156-1294](), [Noriben.py:1367-1373]()

### Session File Path Generation

Each analysis session generates a unique identifier and corresponding file paths:

```python
session_id = get_session_name()  # Returns: 'dd_Mon_yy__HH_MM_ffffff'
pml_file = 'Noriben_{}.pml'.format(session_id)
csv_file = 'Noriben_{}.csv'.format(session_id)
txt_file = 'Noriben_{}.{}'.format(session_id, config['txt_extension'])
timeline_file = 'Noriben_{}_timeline.csv'.format(session_id)
debug_file = 'Noriben_{}.log'.format(session_id)
```

**Sources:** [Noriben.py:723-730](), [Noriben.py:1367-1373]()

---

## Phase 2: Procmon Launch and Capture Initialization

The `launch_procmon_capture()` function starts Process Monitor in background capture mode.

### Procmon Launch Command Construction

```mermaid
flowchart LR
    BASE["Base command:<br/>'procmon.exe /BackingFile pml_file<br/>/Quiet /Minimized'"] --> PMCCHECK{"use_pmc &&<br/>file_exists(pmc_file)?"}
    PMCCHECK -->|Yes| ADDPMC["Append:<br/>'/LoadConfig pmc_file'"]
    PMCCHECK -->|No| EXEC["subprocess.Popen(cmdline)"]
    ADDPMC --> EXEC
    EXEC --> SLEEP["time.sleep(3)"]
    SLEEP --> DONE["Procmon capturing to PML"]
```

**Command Line Flags:**

| Flag | Purpose |
|------|---------|
| `/BackingFile` | Specifies output PML file path |
| `/Quiet` | Suppresses confirmation dialogs |
| `/Minimized` | Runs Procmon in minimized window |
| `/LoadConfig` | Applies PMC filter file (optional) |

**Sources:** [Noriben.py:805-824]()

---

## Phase 3: Malware Execution

After Procmon begins capturing, the target executable is launched (if specified via `--cmd`).

### Execution Flow

```mermaid
flowchart TD
    CHECK{"exe_cmdline<br/>specified?"} -->|No| MANUAL["Print:<br/>'Run your executable now'"]
    CHECK -->|Yes| VALIDATE{"file_exists()<br/>base executable?"}
    VALIDATE -->|No| ERROR["terminate_self(6)<br/>'Malware executable does not exist'"]
    VALIDATE -->|Yes| TRY["Try: subprocess.Popen(exe_cmdline)"]
    TRY -->|Success| WAIT["Proceed to Phase 4"]
    TRY -->|OSError| ASSOC["open_file_with_assoc()"]
    ASSOC -->|Success| WAIT
    ASSOC -->|OSError| CLEANUP["terminate_procmon()<br/>terminate_self(4)"]
    MANUAL --> WAIT
```

**Execution Methods:**

1. **Direct execution** via `subprocess.Popen()` for standard executables
2. **Associated application** via `open_file_with_assoc()` for documents or non-PE files

**Sources:** [Noriben.py:1377-1401](), [Noriben.py:643-662]()

---

## Phase 4: Capture Duration Control

The pipeline waits for a configured duration while Procmon captures system activity.

### Timeout Mechanisms

```mermaid
stateDiagram-v2
    [*] --> CheckTimeout
    CheckTimeout --> Countdown: timeout_seconds != '0'
    CheckTimeout --> InfiniteLoop: timeout_seconds == '0'
    
    Countdown --> ProgressLoop: for i in range(timeout_seconds)
    ProgressLoop --> Sleep1Sec: time.sleep(1)
    Sleep1Sec --> UpdateProgress: print progress %
    UpdateProgress --> ProgressLoop: Continue
    ProgressLoop --> Phase5: Loop complete
    
    InfiniteLoop --> Sleep100: while True
    Sleep100 --> InfiniteLoop: time.sleep(100)
    
    ProgressLoop --> KeyboardInt: Ctrl+C
    InfiniteLoop --> KeyboardInt: Ctrl+C
    KeyboardInt --> Phase5: Break loop
    
    Phase5 --> [*]
```

**Timeout Configuration:**

| Timeout Value | Behavior |
|---------------|----------|
| `0` | Infinite capture until Ctrl+C pressed |
| `> 0` | Fixed duration in seconds with progress indicator |
| N/A | Can be interrupted early with `KeyboardInterrupt` |

**Sources:** [Noriben.py:1411-1430]()

---

## Phase 5: Procmon Termination

The `terminate_procmon()` function cleanly stops Process Monitor and finalizes the PML file.

### Termination Process

```mermaid
sequenceDiagram
    participant Pipeline as Pipeline
    participant Procmon as procmon.exe
    participant PML as PML File
    
    Pipeline->>Procmon: Execute: procmon.exe /Terminate
    Note over Pipeline: Record time_exec = time.time() - time_exec
    activate Procmon
    Procmon->>PML: Flush buffer and close
    Procmon->>Procmon: Clean shutdown
    Note over Pipeline: process.wait(timeout=600)
    Procmon-->>Pipeline: Exit code 0
    deactivate Procmon
    
    alt Timeout (>600s)
        Pipeline->>Procmon: process.kill()
        Note over Pipeline: Force termination
    end
    
    Pipeline->>PML: Verify file_exists(pml_file)
    alt PML not created
        Pipeline->>Pipeline: terminate_self(8)
    end
```

**Sources:** [Noriben.py:827-848](), [Noriben.py:1432-1438]()

---

## Phase 6: PML to CSV Conversion

The `process_pml_to_csv()` function uses Procmon's built-in conversion capability to transform the binary PML into a parseable CSV.

### Conversion Command Construction

```mermaid
flowchart LR
    BASE["Base command:<br/>'procmon.exe /OpenLog pml_file<br/>/SaveApplyFilter /saveas csv_file'"] --> PMCCHECK{"use_pmc &&<br/>file_exists(pmc_file)?"}
    PMCCHECK -->|Yes| ADDPMC["Append:<br/>'/LoadConfig pmc_file'"]
    PMCCHECK -->|No| EXEC["subprocess.Popen(cmdline)"]
    ADDPMC --> EXEC
    EXEC --> WAIT["process.communicate()"]
    WAIT --> VALIDATE{"file_exists(csv_file)?"}
    VALIDATE -->|No| ERROR["terminate_self(7)<br/>'Error creating CSV'"]
    VALIDATE -->|Yes| DONE["Record time_process"]
```

**Command Line Flags:**

| Flag | Purpose |
|------|---------|
| `/OpenLog` | Open existing PML file |
| `/SaveApplyFilter` | Apply filters during save |
| `/saveas` | Output CSV file path |
| `/LoadConfig` | Apply PMC filters (optional) |

**Sources:** [Noriben.py:774-803](), [Noriben.py:1441-1444]()

---

## Phase 7: CSV Parsing and Event Extraction

The `parse_csv()` function is the most complex phase, reading the CSV line-by-line and categorizing events into process, file, registry, and network activities.

### CSV Processing Architecture

```mermaid
flowchart TD
    OPEN["open(csv_file)<br/>csv.DictReader()"] --> INIT["Initialize output lists:<br/>process_output<br/>file_output<br/>reg_output<br/>net_output<br/>error_output<br/>remote_servers"]
    INIT --> YARA{"config['yara_folder']<br/>&& has_yara?"}
    YARA -->|Yes| LOADYARA["yara_import_rules()"]
    YARA -->|No| LOOP
    LOADYARA --> LOOP["for original_line in reader:"]
    
    LOOP --> EXTRACT["Extract field = original_line<br/>date_stamp = field['Time of Day']"]
    EXTRACT --> DISPATCH{"field['Operation']"}
    
    DISPATCH -->|"'Process Create'"| PROCCHECK["approvelist_scan(cmd_approvelist)"]
    DISPATCH -->|"'CreateFile'"| FILECHECK["approvelist_scan(file_approvelist)"]
    DISPATCH -->|"'RegSetValue'"| REGCHECK["approvelist_scan(reg_approvelist)"]
    DISPATCH -->|"'TCP Send'"| NETCHECK["approvelist_scan(net_approvelist)"]
    DISPATCH -->|Other ops| OTHEROPS["Handle 15+ other operations"]
    
    PROCCHECK -->|Not approved| PROCOUT["process_output.append()"]
    FILECHECK -->|Not approved| FILEPROC["hash_file()<br/>yara_filescan()<br/>virustotal_query_hash()"]
    REGCHECK -->|Not approved| REGOUT["reg_output.append()"]
    NETCHECK -->|Not approved| NETOUT["net_output.append()"]
    
    FILEPROC --> FILEOUT["file_output.append()"]
    PROCOUT --> LOOP
    FILEOUT --> LOOP
    REGOUT --> LOOP
    NETOUT --> LOOP
    OTHEROPS --> LOOP
    
    LOOP -->|EOF| AGGREGATE["Aggregate outputs into report[]"]
    AGGREGATE --> RETURN["Return report, timeline"]
```

### Event Operation Handlers

The CSV parser handles multiple Procmon operation types, each with specialized processing:

| Operation | Approvelist | Enrichment | Output Format |
|-----------|-------------|------------|---------------|
| `Process Create` | `cmd_approvelist` | Path generalization | `[CreateProcess] proc:pid > "cmdline" [Child PID: X]` |
| `CreateFile` | `file_approvelist` | Hash, YARA, VirusTotal | `[CreateFile] proc:pid > path [HASH: X][YARA: Y][VT: Z]` |
| `SetDispositionInformationFile` | `file_approvelist` | Path generalization | `[DeleteFile] proc:pid > path` |
| `SetRenameInformationFile` | `file_approvelist` | Path generalization | `[RenameFile] proc:pid > from => to` |
| `RegCreateKey` | `reg_approvelist` | Deduplication | `[RegCreateKey] proc:pid > path` |
| `RegSetValue` | `reg_approvelist` | Data extraction | `[RegSetValue] proc:pid > path = data` |
| `RegDeleteValue` | `reg_approvelist` | None | `[RegDeleteValue] proc:pid > path` |
| `RegDeleteKey` | `reg_approvelist` | None | `[RegDeleteKey] proc:pid > path` |
| `TCP Send` | `net_approvelist` | Protocol replacement | `[TCP] proc:pid > server:port` |
| `TCP Receive` | `net_approvelist` | Protocol replacement | `[TCP] server:port > proc:pid` |
| `UDP Send` | `net_approvelist` | Protocol replacement | `[UDP] proc:pid > server:port` |
| `UDP Receive` | `net_approvelist` | Protocol replacement | `[UDP] server:port > proc:pid` |

**Sources:** [Noriben.py:850-1153]()

### File Event Processing Detail

File creation events undergo the most complex enrichment:

```mermaid
flowchart TD
    CREATEFILE["Operation: CreateFile<br/>Result: SUCCESS"] --> APPROVE{"approvelist_scan()<br/>matches?"}
    APPROVE -->|Yes| SKIP["Continue to next line"]
    APPROVE -->|No| DIRCHECK{"os.path.isdir(path)?"}
    
    DIRCHECK -->|Yes| FOLDER["Output: [CreateFolder]"]
    DIRCHECK -->|No| HASH["hashval = hash_file(path)"]
    
    HASH --> HASHCHECK{"hashval in<br/>hash_approvelist?"}
    HASHCHECK -->|Yes| SKIP
    HASHCHECK -->|No| YARA{"yara_rules<br/>loaded?"}
    
    YARA -->|Yes| YARASCAN["yara_hits = yara_filescan(path, rules)"]
    YARA -->|No| VT
    YARASCAN --> VT{"use_virustotal<br/>&& has_internet?"}
    
    VT -->|Yes| VTQUERY["av_hits = virustotal_query_hash()"]
    VT -->|No| GENPATH
    VTQUERY --> GENPATH{"config['generalize_paths']?"}
    
    GENPATH -->|Yes| GENERALIZEVAR["path = generalize_var(path)"]
    GENPATH -->|No| OUTPUT
    GENERALIZEVAR --> OUTPUT["file_output.append()<br/>timeline.append()"]
    FOLDER --> OUTPUT
    OUTPUT --> DONE["Continue parsing"]
```

**Sources:** [Noriben.py:899-944]()

---

## Phase 8: Report Generation

After CSV parsing completes, the aggregated event lists are formatted into multiple output files.

### Output File Generation Sequence

```mermaid
sequenceDiagram
    participant Parse as parse_csv()
    participant Report as report[]
    participant Timeline as timeline[]
    participant TXT as TXT File
    participant CSV as Timeline CSV
    participant VT as VT JSON
    participant Debug as Debug Log
    
    Parse->>Report: Append header
    Parse->>Report: Append execution time
    Parse->>Report: Append "Processes Created:"
    Parse->>Report: Extend with process_output
    Parse->>Report: Append "File Activity:"
    Parse->>Report: Extend with file_output
    Parse->>Report: Append "Registry Activity:"
    Parse->>Report: Extend with reg_output
    Parse->>Report: Append "Network Traffic:"
    Parse->>Report: Extend with net_output
    Parse->>Report: Append "Unique Hosts:"
    Parse->>Report: Extend with remote_servers
    
    Note over Parse,Timeline: Timeline populated during parsing
    
    Parse-->>Parse: Return report, timeline
    
    Note over TXT: main() writes outputs
    TXT->>TXT: codecs.open().write('\r\n'.join(report))
    CSV->>CSV: codecs.open().write('\r\n'.join(timeline))
    
    opt Debug enabled and VT results
        VT->>VT: json.dump(vt_dump)
    end
    
    opt Debug enabled
        Debug->>Debug: Write debug_messages[]
    end
    
    Note over TXT: open_file_with_assoc(txt_file)
```

### Report Structure

The text report follows a fixed structure with timing metadata:

```
-=] Sandbox Analysis Report generated by Noriben v2.0.1
-=] https://github.com/Rurik/Noriben

-=] Analysis of command line: <exe_cmdline>
-=] Execution time: X.XX seconds
-=] Processing time: X.XX seconds
-=] Analysis time: X.XX seconds

Processes Created:
==================
[CreateProcess] proc:pid > "cmdline" [Child PID: X]
...

File Activity:
==================
[CreateFile] proc:pid > path [HASH: X][YARA: Y][VT: Z/W]
[DeleteFile] proc:pid > path
...

Registry Activity:
==================
[RegCreateKey] proc:pid > path
[RegSetValue] proc:pid > path = data
...

Network Traffic:
==================
[TCP] proc:pid > server:port
[UDP] proc:pid > server:port
...

Unique Hosts:
==================
192.168.1.1
malware.example.com
...
```

**Sources:** [Noriben.py:1083-1151](), [Noriben.py:1447-1454]()

---

## Alternative Entry Points

The pipeline can be invoked through two alternative modes that bypass the capture phases:

### PML Re-analysis Mode

```mermaid
flowchart LR
    ARGS["--pml existing.pml"] --> VALIDATE{"file_exists()?"}
    VALIDATE -->|No| ERROR["terminate_self(1)"]
    VALIDATE -->|Yes| SETPATHS["Derive csv_file, txt_file<br/>from PML basename"]
    SETPATHS --> CONVERT["process_pml_to_csv()"]
    CONVERT --> PARSE["parse_csv()"]
    PARSE --> WRITE["Write TXT and Timeline"]
    WRITE --> OPEN["open_file_with_assoc()"]
    OPEN --> EXIT["terminate_self(0)"]
```

**Sources:** [Noriben.py:1298-1330]()

### CSV Re-analysis Mode

```mermaid
flowchart LR
    ARGS["--csv existing.csv"] --> VALIDATE{"file_exists()?"}
    VALIDATE -->|No| ERROR["terminate_self(10)"]
    VALIDATE -->|Yes| SETPATHS["Derive txt_file<br/>from CSV basename"]
    SETPATHS --> PARSE["parse_csv()"]
    PARSE --> WRITE["Write TXT and Timeline"]
    WRITE --> OPEN["open_file_with_assoc()"]
    OPEN --> EXIT["terminate_self(0)"]
```

**Sources:** [Noriben.py:1333-1355]()

---

## Error Handling and Termination

Throughout the pipeline, errors trigger controlled termination via `terminate_self(error_code)`.

### Error Code Mapping

```mermaid
flowchart TD
    ERRORS["noriben_errors dictionary"] --> E0["0: Successful execution"]
    ERRORS --> E1["1: PML file not found"]
    ERRORS --> E2["2: Unable to find procmon.exe"]
    ERRORS --> E3["3: Unable to create output directory"]
    ERRORS --> E4["4: Windows refusing execution (permissions)"]
    ERRORS --> E5["5: Could not create CSV"]
    ERRORS --> E6["6: Malware file not found"]
    ERRORS --> E7["7: Error converting PML to CSV"]
    ERRORS --> E8["8: Error creating PML"]
    ERRORS --> E10["10: Invalid arguments given"]
    
    E0 --> NORMAL["Normal exit"]
    E1 --> ABORT["Print error, optional pause, sys.exit()"]
    E2 --> ABORT
    E3 --> ABORT
    E4 --> ABORT
    E5 --> ABORT
    E6 --> ABORT
    E7 --> ABORT
    E8 --> ABORT
    E10 --> ABORT
```

**Sources:** [Noriben.py:191-223](), [Noriben.py:304-318]()

---

## Timing and Performance Tracking

The pipeline tracks three timing metrics stored in global variables:

| Variable | Tracks | Calculation |
|----------|--------|-------------|
| `time_exec` | Malware execution duration | `terminate_procmon()` time - `launch_procmon_capture()` time |
| `time_process` | PML to CSV conversion | End of `process_pml_to_csv()` - start |
| `time_analyze` | CSV parsing duration | End of `parse_csv()` - start |

These metrics appear in the report header to provide performance visibility.

**Sources:** [Noriben.py:174-175](), [Noriben.py:816](), [Noriben.py:786-802](), [Noriben.py:1089-1095]()

---

## Data Flow Summary

The complete data transformation path through the pipeline:

```mermaid
flowchart LR
    MALWARE["Malware<br/>Executable"] --> PROCMON["procmon.exe<br/>/BackingFile"]
    PROCMON --> PML["Binary PML<br/>File"]
    PML --> CONVERT["procmon.exe<br/>/OpenLog /saveas"]
    CONVERT --> CSV["CSV File<br/>(utf-8-sig)"]
    CSV --> DICTREADER["csv.DictReader<br/>Line-by-line"]
    DICTREADER --> APPROVE["approvelist_scan()<br/>Filtering"]
    APPROVE --> ENRICH["Enrichment:<br/>hash_file()<br/>yara_filescan()<br/>virustotal_query_hash()<br/>generalize_var()"]
    ENRICH --> LISTS["Output Lists:<br/>process_output<br/>file_output<br/>reg_output<br/>net_output<br/>remote_servers"]
    LISTS --> REPORT["report[] list<br/>timeline[] list"]
    REPORT --> FILES["TXT Report<br/>Timeline CSV<br/>Debug Log<br/>VT JSON"]
```

**Sources:** [Noriben.py:1156-1460](), [Noriben.py:774-1153]()

---

# Page: Event Processing and Filtering

# Event Processing and Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Noriben.config](Noriben.config)
- [Noriben.py](Noriben.py)

</details>



## Purpose and Scope

This page documents how Noriben processes and filters system events captured by Procmon. It covers the categorization of events into process, file, registry, and network activities, and explains how approvelist filters are applied to reduce noise and focus on malicious behavior. 

For information about the overall analysis workflow, see [Analysis Pipeline](#3.2). For detailed configuration of approvelist filters, see [Approvelist System](#4.2). For external data enrichment (YARA, VirusTotal), see [External Service Integrations](#3.4).

---

## Event Categorization System

Noriben categorizes all captured system events into five primary types, each stored in separate output lists during processing:

| Category | Output List | Description | Report Section |
|----------|-------------|-------------|----------------|
| Process | `process_output` | Process creation events | "Processes Created" |
| File | `file_output` | File system operations (create, delete, rename) | "File Activity" |
| Registry | `reg_output` | Registry key/value operations | "Registry Activity" |
| Network | `net_output` | TCP/UDP network communications | "Network Traffic" |
| Error | `error_output` | Events that failed to parse correctly | "ERRORS DETECTED" |

Additionally, a `remote_servers` list tracks unique remote hosts contacted during execution for the "Unique Hosts" report section.

**Sources:** [Noriben.py:861-866](), [Noriben.py:1098-1137]()

---

## Event Type Detection and Operations

### Procmon Operation Field Mapping

Noriben identifies event types by examining the `Operation` field in the Procmon CSV output. Each operation maps to a specific event handler:

```mermaid
flowchart TD
    CSV["CSV Row<br/>(DictReader)"] --> FIELD["field['Operation']"]
    
    FIELD --> PC["'Process Create'"]
    FIELD --> CF["'CreateFile'"]
    FIELD --> SD["'SetDispositionInformationFile'"]
    FIELD --> SR["'SetRenameInformationFile'"]
    FIELD --> RCK["'RegCreateKey'"]
    FIELD --> RSV["'RegSetValue'"]
    FIELD --> RDV["'RegDeleteValue'"]
    FIELD --> RDK["'RegDeleteKey'"]
    FIELD --> US["'UDP Send'"]
    FIELD --> UR["'UDP Receive'"]
    FIELD --> TS["'TCP Send'"]
    FIELD --> TR["'TCP Receive'"]
    
    PC --> PROC["process_output"]
    CF --> FILE["file_output"]
    SD --> FILE
    SR --> FILE
    RCK --> REG["reg_output"]
    RSV --> REG
    RDV --> REG
    RDK --> REG
    US --> NET["net_output"]
    UR --> NET
    TS --> NET
    TR --> NET
```

**Sources:** [Noriben.py:877-1072]()

### Process Events

**Operation:** `Process Create`

**Fields Extracted:**
- Command line: `field['Detail'].split('Command line: ')[1]`
- Child PID: `field['Detail'].split('PID: ')[1].split(',')[0]`
- Parent process name: `field['Process Name']`
- Parent PID: `field['PID']`

**Approvelist Applied:** `cmd_approvelist` + `global_approvelist`

**Output Format:**
```
[CreateProcess] parent.exe:1234 > "malware.exe -arg value"  [Child PID: 5678]
```

**Sources:** [Noriben.py:885-897]()

### File Events

#### CreateFile Operation

**Operation:** `CreateFile`

**Behavior:**
- If path is directory: logs as `[CreateFolder]`
- If path is file: computes hash, checks hash approvelist, performs YARA scan, queries VirusTotal

**Fields Extracted:**
- Path: `field['Path']`
- File hash (SHA256/SHA1/MD5 based on configuration)

**Approvelist Applied:** `file_approvelist` + `global_approvelist`

**Output Format (File):**
```
[CreateFile] process.exe:1234 > C:\path\file.exe  [SHA256: abc...def][YARA: rule1, rule2] [VT: 45/70]
```

**Output Format (Directory):**
```
[CreateFolder] process.exe:1234 > C:\path\folder
```

**Sources:** [Noriben.py:899-944]()

#### DeleteFile Operation

**Operation:** `SetDispositionInformationFile`

**Fields Extracted:**
- Path: `field['Path']`

**Approvelist Applied:** `file_approvelist` + `global_approvelist`

**Output Format:**
```
[DeleteFile] process.exe:1234 > C:\path\file.exe
```

**Sources:** [Noriben.py:946-956]()

#### RenameFile Operation

**Operation:** `SetRenameInformationFile`

**Fields Extracted:**
- Source path: `field['Path']`
- Destination path: `field['Detail'].split('FileName: ')[1].strip('"')`

**Approvelist Applied:** `file_approvelist` + `global_approvelist`

**Output Format:**
```
[RenameFile] process.exe:1234 > C:\old.exe => C:\new.exe
```

**Sources:** [Noriben.py:958-969]()

### Registry Events

#### RegCreateKey Operation

**Operation:** `RegCreateKey`

**Fields Extracted:**
- Registry path: `field['Path']`

**Deduplication:** Multiple CreateKey operations to the same path are ignored; only the first is logged.

**Approvelist Applied:** `reg_approvelist` + `global_approvelist`

**Output Format:**
```
[RegCreateKey] process.exe:1234 > HKLM\Software\Malware\Config
```

**Sources:** [Noriben.py:971-981]()

#### RegSetValue Operation

**Operation:** `RegSetValue`

**Fields Extracted:**
- Registry path: `field['Path']`
- Data length: `field['Detail'].split('Length:')[1].split(',')[0]`
- Data value (if present): `field['Detail'].split('Data:')[1]`

**Special Handling:**
- Only logged if `Length > 0`
- Data field truncated at 16 hex values with "..." appended

**Approvelist Applied:** `reg_approvelist` + `global_approvelist`

**Output Format:**
```
[RegSetValue] process.exe:1234 > HKCU\Software\Key  =  Value Data
```

**Sources:** [Noriben.py:983-1005]()

#### RegDelete Operations

**Operations:** `RegDeleteValue`, `RegDeleteKey`

**Result Filtering:** Both successful and failed deletion attempts are logged (Result field not checked).

**Approvelist Applied:** `reg_approvelist` + `global_approvelist`

**Output Formats:**
```
[RegDeleteValue] process.exe:1234 > HKLM\Software\Key\Value
[RegDeleteKey] process.exe:1234 > HKLM\Software\Key
```

**Sources:** [Noriben.py:1007-1023]()

### Network Events

Network events are deduplicated - each unique connection is logged only once.

#### UDP Operations

**Operations:** `UDP Send`, `UDP Receive`

**Fields Extracted:**
- Server endpoint: `field['Path'].split('-> ')[1]`

**Protocol Resolution:** Port names are converted to numbers via `protocol_replace()`:
- `:https` → `:443`
- `:http` → `:80`
- `:domain` → `:53`

**Approvelist Applied:** `net_approvelist` + `global_approvelist`

**Output Formats:**
```
[UDP] process.exe:1234 > 192.168.1.1:53
[UDP] 192.168.1.1:53 > process.exe:1234
```

**Sources:** [Noriben.py:1025-1047](), [Noriben.py:733-747]()

#### TCP Operations

**Operations:** `TCP Send`, `TCP Receive`

**Fields Extracted:**
- Server endpoint: `field['Path'].split('-> ')[1]`

**Approvelist Applied:** `net_approvelist` + `global_approvelist`

**Output Formats:**
```
[TCP] process.exe:1234 > 10.0.0.1:443
[TCP] 10.0.0.1:443 > process.exe:1234
```

**Sources:** [Noriben.py:1049-1067]()

---

## Approvelist Filtering Architecture

### Approvelist Hierarchy

```mermaid
flowchart TB
    CONFIG["Noriben.config<br/>[Filters] Section"]
    
    CONFIG --> GLOBAL["global_approvelist<br/>(Applied to ALL events)"]
    CONFIG --> CMD["cmd_approvelist<br/>(Process creation)"]
    CONFIG --> FILE["file_approvelist<br/>(File operations)"]
    CONFIG --> REG["reg_approvelist<br/>(Registry operations)"]
    CONFIG --> NET["net_approvelist<br/>(Network operations)"]
    CONFIG --> HASH["hash_approvelist<br/>(File hashes)"]
    
    GLOBAL --> SCAN["approvelist_scan()"]
    CMD --> SCAN
    FILE --> SCAN
    REG --> SCAN
    NET --> SCAN
    
    HASH --> DIRECT["Direct hash comparison<br/>(not regex)"]
    
    SCAN --> FILTER_OUT["Filter Out Event<br/>(Not in Report)"]
    DIRECT --> SKIP["Skip Event<br/>(Continue to next)"]
```

**Sources:** [Noriben.py:179-185](), [Noriben.py:253-258](), [Noriben.config:55-336]()

### Filter Application Function

The `approvelist_scan()` function implements the core filtering logic:

```mermaid
flowchart TD
    START["approvelist_scan(approvelist, data)"] --> LOOP["For each field value in data"]
    LOOP --> INNER["For each pattern in<br/>(approvelist + global_approvelist)"]
    INNER --> EXPAND["Expand environment variables<br/>os.path.expandvars()"]
    EXPAND --> ESCAPE["Escape backslashes<br/>.replace('\\\\', '\\\\\\\\')"]
    ESCAPE --> REGEX["re.search(pattern, value, IGNORECASE)"]
    
    REGEX --> MATCH{"Match found?"}
    MATCH -->|Yes| TRUE["Return True<br/>(Filter out event)"]
    MATCH -->|No| NEXT["Next pattern"]
    
    NEXT --> MORE{"More patterns?"}
    MORE -->|Yes| INNER
    MORE -->|No| NEXTVAL["Next field"]
    
    NEXTVAL --> MOREVALS{"More fields?"}
    MOREVALS -->|Yes| LOOP
    MOREVALS -->|No| FALSE["Return False<br/>(Keep event)"]
```

**Key Implementation Details:**

1. **Combined Approvelist:** Category-specific approvelist is merged with `global_approvelist` for every check
2. **Environment Variable Expansion:** Patterns like `%%SystemRoot%%` are expanded before regex matching
3. **Case-Insensitive:** All regex searches use `re.IGNORECASE` flag
4. **Any Field Match:** Event is filtered if ANY field value matches ANY pattern
5. **Error Handling:** Regex errors are logged but return False (event is kept)

**Sources:** [Noriben.py:750-771]()

### Hash-Based Filtering

Hash filtering operates independently from regex-based approvelist scanning:

```mermaid
flowchart LR
    FILE["File Created"] --> HASH["hash_file()"]
    HASH --> HASHVAL["hashval"]
    HASHVAL --> CHECK{"hashval in<br/>hash_approvelist?"}
    CHECK -->|Yes| SKIP["log_debug('Skipping hash')<br/>continue"]
    CHECK -->|No| PROCESS["Process file<br/>(YARA, VT, output)"]
```

**Characteristics:**
- **Exact Match:** Direct string comparison, not regex
- **Any Hash Type:** Supports MD5, SHA1, SHA256 (configurable via `hash_type`)
- **Early Exit:** Files matching hash approvelist skip all enrichment (YARA, VT)
- **Loaded from Config:** Populated from `[Filters] hash_approvelist` section
- **External Files:** Additional hashes can be loaded via `--hash` argument

**Sources:** [Noriben.py:415-431](), [Noriben.py:917-919](), [Noriben.config:325-335]()

---

## Event Processing Pipeline

### Complete Processing Flow

```mermaid
flowchart TD
    START["parse_csv() Invoked"] --> INIT["Initialize:<br/>- process_output = []<br/>- file_output = []<br/>- reg_output = []<br/>- net_output = []<br/>- error_output = []<br/>- remote_servers = []"]
    
    INIT --> YARA_LOAD{"yara_folder<br/>configured?"}
    YARA_LOAD -->|Yes| YARA_RULES["yara_import_rules()"]
    YARA_LOAD -->|No| YARA_EMPTY["yara_rules = ''"]
    
    YARA_RULES --> OPEN
    YARA_EMPTY --> OPEN["csv.DictReader(csv_file)"]
    
    OPEN --> READ_LOOP["For each row in CSV"]
    
    READ_LOOP --> EXTRACT["Extract:<br/>- operation = field['Operation']<br/>- result = field['Result']<br/>- date_stamp = field['Time of Day']"]
    
    EXTRACT --> OPERATION{"Operation Type?"}
    
    OPERATION -->|Process Create| PROC_CHECK["approvelist_scan(<br/>cmd_approvelist, field)"]
    OPERATION -->|CreateFile| FILE_CHECK["approvelist_scan(<br/>file_approvelist, field)"]
    OPERATION -->|Registry Op| REG_CHECK["approvelist_scan(<br/>reg_approvelist, field)"]
    OPERATION -->|Network Op| NET_CHECK["approvelist_scan(<br/>net_approvelist, field)"]
    
    PROC_CHECK --> PROC_FILTER{"Filtered?"}
    FILE_CHECK --> FILE_FILTER{"Filtered?"}
    REG_CHECK --> REG_FILTER{"Filtered?"}
    NET_CHECK --> NET_FILTER{"Filtered?"}
    
    PROC_FILTER -->|No| PROC_EXTRACT["Extract command line,<br/>child PID"]
    FILE_FILTER -->|No| FILE_EXTRACT["Extract path"]
    REG_FILTER -->|No| REG_EXTRACT["Extract registry path,<br/>data"]
    NET_FILTER -->|No| NET_EXTRACT["Extract server endpoint"]
    
    PROC_EXTRACT --> PROC_GEN["generalize_var()<br/>(if enabled)"]
    FILE_EXTRACT --> FILE_TYPE{"File or<br/>Directory?"}
    REG_EXTRACT --> REG_GEN["Format output string"]
    NET_EXTRACT --> NET_PROTO["protocol_replace()"]
    
    PROC_GEN --> PROC_OUT["Append to<br/>process_output"]
    
    FILE_TYPE -->|Directory| DIR_GEN["generalize_var()<br/>(if enabled)"]
    FILE_TYPE -->|File| FILE_HASH["hash_file()"]
    
    DIR_GEN --> DIR_OUT["Append to<br/>file_output"]
    
    FILE_HASH --> HASH_CHECK{"Hash in<br/>hash_approvelist?"}
    HASH_CHECK -->|Yes| PROC_FILTER
    HASH_CHECK -->|No| YARA_SCAN["yara_filescan()<br/>(if enabled)"]
    
    YARA_SCAN --> VT_QUERY["virustotal_query_hash()<br/>(if enabled)"]
    VT_QUERY --> FILE_GEN["generalize_var()<br/>(if enabled)"]
    FILE_GEN --> FILE_OUT["Append to<br/>file_output"]
    
    REG_GEN --> REG_OUT["Append to<br/>reg_output"]
    
    NET_PROTO --> NET_DEDUP{"Already in<br/>net_output?"}
    NET_DEDUP -->|No| NET_OUT["Append to<br/>net_output"]
    NET_DEDUP -->|Yes| PROC_FILTER
    
    NET_OUT --> SERVER_TRACK["Track unique<br/>remote_servers"]
    
    PROC_OUT --> TIMELINE_PROC["Append to timeline"]
    DIR_OUT --> TIMELINE_FILE["Append to timeline"]
    FILE_OUT --> TIMELINE_FILE2["Append to timeline"]
    REG_OUT --> TIMELINE_REG["Append to timeline"]
    SERVER_TRACK --> TIMELINE_NET["Append to timeline"]
    
    TIMELINE_PROC --> NEXT
    TIMELINE_FILE --> NEXT
    TIMELINE_FILE2 --> NEXT
    TIMELINE_REG --> NEXT
    TIMELINE_NET --> NEXT
    
    PROC_FILTER -->|Yes| NEXT["Next CSV row"]
    FILE_FILTER -->|Yes| NEXT
    REG_FILTER -->|Yes| NEXT
    NET_FILTER -->|Yes| NEXT
    
    NEXT --> MORE{"More rows?"}
    MORE -->|Yes| READ_LOOP
    MORE -->|No| BUILD["Build report:<br/>- Header<br/>- Process section<br/>- File section<br/>- Registry section<br/>- Network section<br/>- Unique hosts<br/>- Errors (if any)"]
    
    BUILD --> RETURN["Return via<br/>report & timeline lists"]
```

**Sources:** [Noriben.py:850-1153]()

### Timeline Generation

Every processed event generates two outputs:

1. **Report Output:** Human-readable text string appended to category-specific list
2. **Timeline Output:** CSV-formatted string appended to `timeline` list

**Timeline Format:**
```
{date_stamp},{category},{operation},{process_name},{pid},{additional_fields}
```

**Example Timeline Entries:**
```csv
2023-11-15 10:30:45,Process,CreateProcess,parent.exe,1234,malware.exe -arg,5678
2023-11-15 10:30:46,File,CreateFile,malware.exe,5678,C:\temp\payload.dll,SHA256,abc123...,
2023-11-15 10:30:47,Registry,RegSetValue,malware.exe,5678,HKLM\Software\Key,  =  Value
2023-11-15 10:30:48,Network,TCP Send,malware.exe,5678,192.168.1.1:443
```

**Sources:** [Noriben.py:895-896](), [Noriben.py:910-943](), [Noriben.py:978-1066]()

---

## Filter Configuration and Syntax

### Configuration File Structure

Approvelist filters are defined in `Noriben.config` under the `[Filters]` section:

```
[Filters]
global_approvelist =
    pattern1,
    pattern2,
    pattern3

cmd_approvelist =
    cmd_pattern1,
    cmd_pattern2

file_approvelist =
    file_pattern1,
    file_pattern2
    
... (continued)
```

**Sources:** [Noriben.config:55-336]()

### Filter Syntax Rules

| Rule | Description | Example |
|------|-------------|---------|
| **Environment Variables** | Double percentage signs (`%%`) for Windows variables | `%%SystemRoot%%\system32\` |
| **No Trailing Backslashes** | Truncate or use `\*` for "zero or more slashes" | `C:\Windows` or `C:\Windows\*` |
| **Regex Support** | All patterns are treated as Python regex | `.*\.tmp$` matches files ending in .tmp |
| **Case-Insensitive** | Matching ignores case automatically | `PROCMON` matches "procmon", "Procmon", "PROCMON" |
| **Multi-line Values** | Comma-separated, each on new line | See config file examples |

**Special Pattern Examples:**

```python
# Match any registry key ending with specific pattern:
HKCU\Software\Microsoft\Windows\.*\SessionInfo

# Match temporary file patterns:
Google\Chrome\User Data\.*.tmp

# Match specific desired access patterns:
Desired Access: Generic Read.* Write Attributes

# Block entire registry hive queries:
HKCR$

# Match process paths with variables:
%%WinDir%%\System32\mobsync.exe
```

**Sources:** [Noriben.config:56-61](), [Noriben.py:762-763]()

### Dynamic Filter Loading

Filters are loaded and processed during configuration initialization:

1. **Configuration Read:** [Noriben.py:225-271]()
   - `read_config()` parses `Noriben.config` using `configparser`
   - Each approvelist is read from `[Filters]` section
   - Newlines are stripped and comma-split into lists

2. **Automatic Additions:**
   - Configured procmon executable name is auto-added to `global_approvelist`
   - 64-bit procmon variant (e.g., `procmon64.exe`) is also auto-added

3. **Environment Variable Expansion:**
   - Occurs at runtime during `approvelist_scan()` execution
   - Uses `os.path.expandvars()` for each pattern before regex matching

**Sources:** [Noriben.py:253-262]()

---

## Path Generalization System

When `generalize_paths` is enabled, file paths and registry keys are transformed to use environment variable placeholders, creating portable indicators of compromise (IOCs).

### Generalization Process

```mermaid
flowchart LR
    INPUT["Raw Path<br/>C:\Users\Admin\AppData\file.exe"] --> CHECK{"generalize_paths<br/>enabled?"}
    CHECK -->|Yes| INIT["generalize_vars_init()<br/>(on first call)"]
    CHECK -->|No| OUTPUT_RAW["Use raw path in output"]
    
    INIT --> BUILD["Build path_general_list:<br/>[['%%UserProfile%%', 'C:\\\\Users\\\\Admin'],<br/>['%%AppData%%', 'C:\\\\Users\\\\Admin\\\\AppData\\\\Roaming'],<br/>...]"]
    
    BUILD --> REPLACE["generalize_var(path):<br/>For each [var, resolved] in list:<br/>  path = re.sub(resolved, var, path)"]
    
    REPLACE --> OUTPUT_GEN["Generalized Path<br/>%%UserProfile%%\AppData\file.exe"]
```

**Environment Variables Tracked:**

| Variable | Typical Value | Priority |
|----------|---------------|----------|
| `%AllUsersProfile%` | C:\ProgramData | 1 |
| `%LocalAppData%` | C:\Users\User\AppData\Local | 2 |
| `%AppData%` | C:\Users\User\AppData\Roaming | 3 |
| `%CommonProgramFiles%` | C:\Program Files\Common Files | 4 |
| `%ProgramData%` | C:\ProgramData | 5 |
| `%ProgramFiles%` | C:\Program Files | 6 |
| `%ProgramFiles(x86)%` | C:\Program Files (x86) | 7 |
| `%Public%` | C:\Users\Public | 8 |
| `%Temp%` | C:\Users\User\AppData\Local\Temp | 9 |
| `%UserProfile%` | C:\Users\User | 10 |
| `%WinDir%` | C:\Windows | 11 |

**Ordered Resolution:** Variables are resolved in order (as listed), allowing more specific paths to be matched before generic ones.

**Special Handling:** `%ProgramFiles%` uses `%ProgramW6432%` on 64-bit systems to ensure correct resolution.

**Sources:** [Noriben.py:356-412](), [Noriben.py:890-891](), [Noriben.py:908](), [Noriben.py:925-926]()

---

## Error Handling and Edge Cases

### Parse Error Collection

Events that fail to parse are collected in `error_output` and reported separately:

```python
try:
    # Event processing logic
    ...
except IndexError:
    log_debug(original_line)
    log_debug(traceback.format_exc())
    error_output.append(original_line)
```

**Common Error Scenarios:**
- Malformed CSV rows with unexpected field counts
- Binary data in registry values causing encoding issues
- Missing expected fields in Detail column
- Errant tick marks in data fields (addressed in v1.8.5)

**Sources:** [Noriben.py:1069-1072](), [Noriben.py:1004-1005]()

### Deduplication Logic

**Registry CreateKey:** Only the first occurrence of creating a specific registry key is logged:
```python
if outputtext not in reg_output:  # Ignore multiple CreateKeys
    reg_output.append(outputtext)
```

**Network Operations:** Each unique TCP/UDP connection is logged only once:
```python
if outputtext not in net_output:
    net_output.append(outputtext)
```

**Sources:** [Noriben.py:977](), [Noriben.py:1033-1036]()

### Result Code Handling

Most operations require `Result == 'SUCCESS'`, but registry deletion operations log both successful and failed attempts:

```python
# RegDeleteValue and RegDeleteKey
# SUCCESS is commented out to allow all attempted deletions
elif field['Operation'] == 'RegDeleteValue':  # and field['Result'] == 'SUCCESS':
```

This captures malware attempting to delete registry keys/values even when they don't exist, which can be valuable behavioral intelligence.

**Sources:** [Noriben.py:1007-1008](), [Noriben.py:1016-1017]()

---

## Performance Characteristics

### Processing Statistics

The `parse_csv()` function tracks and reports timing metrics:

| Metric | Description | Reported in Output |
|--------|-------------|-------------------|
| `time_exec` | Malware execution duration | "-=] Execution time: X seconds" |
| `time_process` | PML to CSV conversion time | "-=] Processing time: X seconds" |
| `time_analyze` | CSV parsing and analysis time | "-=] Analysis time: X seconds" |

**Calculation:**
```python
time_parse_csv_start = time.time()
# ... CSV processing loop ...
time_parse_csv_end = time.time()
time_analyze = time_parse_csv_end - time_parse_csv_start
```

**Sources:** [Noriben.py:872](), [Noriben.py:1081-1095]()

### Optimization Techniques

1. **Early Continue:** Hash approvelist matches skip all enrichment processing
2. **Network Deduplication:** List membership checks prevent duplicate network entries
3. **Regex Compilation:** Environment variable expansion happens once per pattern per event
4. **YARA Rule Compilation:** Rules are compiled once at start, not per-file
5. **VirusTotal Caching:** Results stored in `vt_results` dict to avoid redundant API calls

**Sources:** [Noriben.py:917-920](), [Noriben.py:1033](), [Noriben.py:494-499]()

---

# Page: External Service Integrations

# External Service Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Noriben.py](Noriben.py)
- [README.md](README.md)
- [images/noriben_logo.png](images/noriben_logo.png)

</details>



## Purpose and Scope

This page documents Noriben's integration with external services and data sources that enrich the malware analysis process. Noriben supports three primary external integrations: **YARA pattern matching** for signature-based file scanning, **VirusTotal API** for querying hash reputation, and **hash approvelist files** for filtering known-good files.

These integrations are optional features that enhance analysis quality but are not required for basic operation. For information about configuring these features, see [Noriben.config Reference](#4.1). For details on how events are filtered and processed, see [Event Processing and Filtering](#3.3).

---

## Integration Architecture Overview

Noriben's external service integrations operate during the CSV parsing phase, enriching file creation events with additional intelligence. All integrations are designed to fail gracefully if unavailable, allowing analysis to continue without external dependencies.

```mermaid
graph TB
    subgraph "Analysis Pipeline"
        CSV["parse_csv()<br/>CSV Processing"]
        FILE_EVENT["File Creation Event<br/>(CreateFile Operation)"]
    end
    
    subgraph "External Services"
        YARA["YARA Scanner<br/>yara_filescan()"]
        VT["VirusTotal API<br/>virustotal_query_hash()"]
        HASH["Hash Approvelist<br/>hash_approvelist[]"]
    end
    
    subgraph "Gating Flags"
        HAS_YARA["has_yara<br/>(Import Check)"]
        HAS_INTERNET["has_internet<br/>(Import Check)"]
        USE_VT["use_virustotal<br/>(Config + API Key)"]
        CONFIG_YARA["config['yara_folder']"]
    end
    
    subgraph "Output Enrichment"
        FILE_OUTPUT["file_output[]<br/>Enriched Event String"]
        REPORT["Final Report<br/>TXT/CSV/Timeline"]
    end
    
    CSV --> FILE_EVENT
    
    FILE_EVENT --> HASH
    HASH -->|Hash Match| SKIP["Skip Event<br/>(continue)"]
    HASH -->|No Match| YARA
    
    CONFIG_YARA -->|Enabled| YARA
    HAS_YARA -->|True| YARA
    YARA -->|"Pattern Match"| FILE_OUTPUT
    
    FILE_EVENT --> VT
    USE_VT -->|True| VT
    HAS_INTERNET -->|True| VT
    VT -->|"Reputation Score"| FILE_OUTPUT
    
    FILE_OUTPUT --> REPORT
    
    style FILE_EVENT fill:#f9f9f9
    style FILE_OUTPUT fill:#f9f9f9
    style SKIP fill:#d0d0d0
```

**Sources:** [Noriben.py:850-1153]()

---

## YARA Pattern Matching

### Overview

YARA integration enables signature-based detection of known malware families and behaviors by scanning files created during malware execution. When enabled, every file creation event triggers a YARA scan against a directory of rule files.

### Configuration

YARA functionality requires:
- **Python library:** `yara-python` must be installed (`pip install yara-python`)
- **Rule directory:** Specified via `--yara <path>` or `config['yara_folder']`
- **Import check:** The `has_yara` flag indicates if the library is available

```mermaid
graph LR
    subgraph "Initialization"
        IMPORT["import yara"]
        CHECK["has_yara = True/False"]
        CONFIG["config['yara_folder']"]
    end
    
    subgraph "Runtime Check"
        LOAD_RULES["yara_import_rules()<br/>Load .yar files"]
        VALIDATE["yara_rule_check()<br/>Validate syntax"]
        RULES_OBJ["yara.Rules object"]
    end
    
    subgraph "Per-File Scan"
        FILE_CREATE["CreateFile Event"]
        SCAN["yara_filescan(file_path, rules)"]
        MATCH["matches[]"]
        OUTPUT["[YARA: rule1, rule2]"]
    end
    
    IMPORT -->|Success| CHECK
    IMPORT -->|Failure| DISABLED["YARA Disabled"]
    CONFIG --> LOAD_RULES
    LOAD_RULES --> VALIDATE
    VALIDATE --> RULES_OBJ
    
    FILE_CREATE --> SCAN
    RULES_OBJ --> SCAN
    SCAN --> MATCH
    MATCH -->|Hits Found| OUTPUT
    MATCH -->|No Hits| EMPTY["''"]
    
    style DISABLED fill:#d0d0d0
```

**Sources:** [Noriben.py:143-149](), [Noriben.py:1276-1284]()

### Rule Loading Process

The `yara_import_rules()` function loads and compiles all YARA rules from the specified directory:

| Function | Purpose | Location |
|----------|---------|----------|
| `yara_import_rules(yara_path)` | Load all `.yar` files from directory | [Noriben.py:580-612]() |
| `yara_rule_check(yara_files)` | Validate rule syntax before compilation | [Noriben.py:560-577]() |
| `yara_filescan(file_path, rules)` | Scan single file against compiled rules | [Noriben.py:615-640]() |

**Rule Loading Workflow:**

1. **Directory Enumeration:** All files with `.yar` extension are discovered [Noriben.py:594-599]()
2. **Syntax Validation:** Each rule file is tested for compilation errors [Noriben.py:572-576]()
3. **Compilation:** Valid rules are compiled into a `yara.Rules` object [Noriben.py:604-606]()
4. **Error Handling:** Files with syntax errors are logged and excluded [Noriben.py:574-576]()

```python
# Example rule loading at line 593-606
print('[*] Loading YARA rules from folder: {}'.format(yara_path))
files = os.listdir(yara_path)

for file_name in files:
    file_extension = os.path.splitext(file_name)[1]
    if '.yar' in file_extension:
        yara_files[file_name.split(os.sep)[-1]] = os.path.join(yara_path, file_name)

yara_files = yara_rule_check(yara_files)
rules = ''
if yara_files:
    try:
        rules = yara.compile(filepaths=yara_files)
```

**Sources:** [Noriben.py:580-612]()

### Scanning Workflow

YARA scans occur during CSV parsing for each `CreateFile` operation with `SUCCESS` result:

1. **Event Detection:** `parse_csv()` identifies file creation [Noriben.py:899]()
2. **Path Validation:** Directories are excluded from scanning [Noriben.py:906-913](), [Noriben.py:628-629]()
3. **Scan Execution:** `yara_filescan()` is called with file path [Noriben.py:903-905]()
4. **Result Formatting:** Matches are formatted as `\t[YARA: rule1, rule2, ...]` [Noriben.py:637]()
5. **Report Integration:** YARA hits are appended to the output event string [Noriben.py:927-929]()

```mermaid
sequenceDiagram
    participant CSV as parse_csv()
    participant Filter as approvelist_scan()
    participant Hash as hash_file()
    participant YARA as yara_filescan()
    participant VT as virustotal_query_hash()
    participant Output as file_output[]
    
    CSV->>CSV: Detect CreateFile SUCCESS
    CSV->>Filter: Check file_approvelist
    Filter-->>CSV: Not filtered
    CSV->>Hash: Calculate file hash
    CSV->>YARA: Scan file (if enabled)
    YARA-->>CSV: Pattern matches string
    CSV->>VT: Query hash (if enabled)
    VT-->>CSV: Reputation string
    CSV->>Output: Append enriched event
    
    Note over CSV,Output: Event format:<br/>[CreateFile] process:pid > path [hash][YARA: ...][VT: ...]
```

**Sources:** [Noriben.py:899-945]()

### Error Handling

YARA integration includes robust error handling:

- **Import Failure:** If `yara` module is unavailable, `has_yara` is set to `False` and scanning is disabled [Noriben.py:147-149]()
- **Syntax Errors:** Invalid rules are caught during compilation and logged to debug output [Noriben.py:574-576]()
- **File Access Errors:** Files that cannot be opened (locked, deleted, permissions) return empty string [Noriben.py:633-635]()
- **Unknown Errors:** General YARA exceptions are caught and logged [Noriben.py:607-611]()

**Sources:** [Noriben.py:143-149](), [Noriben.py:560-640]()

---

## VirusTotal API Integration

### Overview

VirusTotal integration provides automated reputation checks for files created during analysis. Noriben queries the VirusTotal API using file hashes to retrieve detection counts from multiple antivirus engines. The system includes intelligent rate limiting, automatic uploads for unknown files, and result caching.

### Configuration

VirusTotal requires configuration of an API key through multiple possible methods:

| Configuration Method | Priority | Location |
|---------------------|----------|----------|
| `config['virustotal_api_key']` in Noriben.config | 1 (Default) | [Noriben.py:225-271]() |
| `virustotal.api` file in script directory | 2 (Override) | [Noriben.py:1208-1210]() |
| Direct embedding in script (deprecated) | 3 (Legacy) | N/A |

The `use_virustotal` flag gates all VT functionality and requires both:
- Valid API key present
- `has_internet` flag is True (requests library available)

**Sources:** [Noriben.py:1208-1212](), [Noriben.py:151-158]()

### Query Flow

The `virustotal_query_hash()` function implements a multi-stage query process with intelligent handling of various API responses:

```mermaid
flowchart TD
    START["virustotal_query_hash(hashval, path)"]
    CACHE_CHECK{"Check vt_results<br/>cache"}
    CACHED["Return cached result"]
    
    API_QUERY["POST to /vtapi/v2/file/report"]
    RESPONSE{"HTTP Status"}
    
    RATE_LIMIT["Status 204<br/>Rate Limited"]
    SLEEP["Sleep 60 seconds"]
    RETRY1["Recursive retry"]
    
    NOT_FOUND["Status 404<br/>File Not Found"]
    UPLOAD["virustotal_upload_file(path)"]
    WAIT["Sleep 10 seconds"]
    RETRY2["Recursive retry"]
    
    SUCCESS["Status 200"]
    PARSE_JSON["Parse JSON response"]
    
    CODE_CHECK{"response_code?"}
    VT_IN_QUEUE["-2: In Queue"]
    SLEEP2["Sleep 30 seconds"]
    RETRY3["Recursive retry"]
    
    VT_NOT_EXIST["0: Not Exist"]
    VT_SUCCESS["1: Success"]
    FORMAT["Format: [VT: positives/total]"]
    
    CACHE_STORE["Store in vt_results{}"]
    DEBUG_DUMP["Append to vt_dump[]"]
    RETURN["Return result string"]
    
    START --> CACHE_CHECK
    CACHE_CHECK -->|Found| CACHED
    CACHE_CHECK -->|Not Found| API_QUERY
    
    API_QUERY --> RESPONSE
    
    RESPONSE -->|204| RATE_LIMIT
    RATE_LIMIT --> SLEEP
    SLEEP --> RETRY1
    
    RESPONSE -->|404| NOT_FOUND
    NOT_FOUND --> UPLOAD
    UPLOAD --> WAIT
    WAIT --> RETRY2
    
    RESPONSE -->|200| SUCCESS
    SUCCESS --> PARSE_JSON
    PARSE_JSON --> CODE_CHECK
    
    CODE_CHECK -->|-2| VT_IN_QUEUE
    VT_IN_QUEUE --> SLEEP2
    SLEEP2 --> RETRY3
    
    CODE_CHECK -->|0| VT_NOT_EXIST
    VT_NOT_EXIST --> UPLOAD
    
    CODE_CHECK -->|1| VT_SUCCESS
    VT_SUCCESS --> FORMAT
    FORMAT --> CACHE_STORE
    CACHE_STORE --> DEBUG_DUMP
    DEBUG_DUMP --> RETURN
    
    RETRY1 --> START
    RETRY2 --> START
    RETRY3 --> START
```

**Sources:** [Noriben.py:460-557]()

### Response Code Handling

VirusTotal API returns specific response codes that guide Noriben's behavior:

| Response Code | Meaning | Action | Code Location |
|--------------|---------|--------|---------------|
| `1` (VT_SUCCESS) | File analyzed successfully | Extract positives/total counts | [Noriben.py:544-549]() |
| `0` (VT_NOT_EXIST) | File not in database | Upload file and retry query | [Noriben.py:538-542]() |
| `-2` (VT_IN_QUEUE) | File queued for analysis | Sleep 30s and retry | [Noriben.py:533-536]() |
| HTTP 204 | Rate limit exceeded | Sleep 60s and retry | [Noriben.py:514-517]() |
| HTTP 404 | File not found | Upload file | [Noriben.py:519-525]() |

**Sources:** [Noriben.py:471-557]()

### Upload Functionality

When a file is not in VirusTotal's database, Noriben can automatically upload it:

1. **Trigger:** Configured via `config['virustotal_upload']` setting
2. **Function:** `virustotal_upload_file(path)` handles the upload [Noriben.py:434-457]()
3. **Endpoint:** POST to `https://www.virustotal.com/vtapi/v2/file/scan` [Noriben.py:447]()
4. **Retry:** After successful upload, original query is retried [Noriben.py:521-525]()

**Sources:** [Noriben.py:434-457](), [Noriben.py:1211-1212]()

### Caching and Performance

To minimize redundant API queries and improve performance, Noriben implements a session-level cache:

- **Cache Structure:** `vt_results = {}` dictionary with hash as key [Noriben.py:170]()
- **Cache Check:** Performed before every API query [Noriben.py:494-497]()
- **Cache Population:** Results stored after successful queries [Noriben.py:551]()
- **Scope:** Cache persists only for current analysis session

**Cache Lookup Example:**
```python
# Lines 494-497
try:
    previous_result = vt_results[hashval]
    log_debug('[*] VT scan already performed for {}. Returning previous: {}'.format(hashval, previous_result))
    return previous_result
except KeyError:
    pass
```

**Sources:** [Noriben.py:494-497](), [Noriben.py:551]()

### Debug Output

When debug mode is enabled, complete VirusTotal JSON responses are saved:

- **Collection:** Full API responses appended to `vt_dump[]` list [Noriben.py:546]()
- **Export:** Written to `<session>.vt.json` file [Noriben.py:1139-1144]()
- **Format:** Standard JSON array with all metadata from VT
- **Purpose:** Enables detailed post-analysis investigation of detection patterns

**Sources:** [Noriben.py:1139-1144](), [Noriben.py:171]()

### Result Format

VirusTotal results are appended to file output events in the format:

```
[CreateFile] process.exe:1234 > C:\file.exe [SHA256: abc123...][YARA: ...] [VT: 45/67]
```

Where `45/67` indicates 45 positive detections out of 67 engines queried. If the query fails or times out, an empty string is returned to avoid breaking the report [Noriben.py:512]().

**Sources:** [Noriben.py:547](), [Noriben.py:927-929]()

---

## Hash Approvelist System

### Overview

The hash approvelist (historically called whitelist) enables filtering of known-good files by comparing file hashes against a pre-computed list. This significantly reduces false positives from system files and legitimate software. Files matching the approvelist are completely excluded from the report.

### Purpose and Use Cases

| Use Case | Description | Example |
|----------|-------------|---------|
| System File Filtering | Exclude Windows system binaries | `md5deep -r C:\Windows > system_hashes.txt` |
| Baseline Environment | Filter VM baseline installation | Hash clean snapshot before malware |
| Software Inventory | Ignore legitimate applications | Pre-hash authorized software |
| Reduce Noise | Focus analysis on unknown files | Filter out Chrome, Office, etc. |

**Sources:** [Noriben.py:415-431](), [README.md:46]()

### File Format Support

The `read_hash_file()` function accepts two hash file formats:

1. **Flat Format:** One hash per line
   ```
   abc123def456...
   789def012abc...
   ```

2. **md5deep/hashdeep Format:** CSV with hash in first column
   ```
   %%%% HASHDEEP-1.0
   abc123def456,C:\path\to\file.exe
   789def012abc,C:\path\to\other.dll
   ```

The parser validates hashes by checking:
- **Hex validity:** Must be parseable as hexadecimal [Noriben.py:428]()
- **Length validation:** Must be 32 (MD5), 40 (SHA1), or 64 (SHA256) characters [Noriben.py:428]()
- **Auto-detection:** Format automatically determined from first valid field

**Sources:** [Noriben.py:415-431]()

### Loading Process

Hash approvelists are loaded during initialization:

```mermaid
graph TD
    CLI["--hash <filename>"]
    FILE_CHECK["file_exists(args.hash)"]
    READ_FUNC["read_hash_file(hash_filename)"]
    
    OPEN["open(hash_filename, newline='', encoding='utf-8')"]
    CSV_READER["csv.DictReader(hash_file_handle)"]
    
    LOOP["For each line"]
    EXTRACT["hashval = hash_line[0]"]
    VALIDATE{"Valid hex?<br/>Correct length?"}
    APPEND["hash_approvelist.append(hashval)"]
    SKIP["Skip invalid line"]
    
    GLOBAL["hash_approvelist[]<br/>Global List"]
    
    CLI --> FILE_CHECK
    FILE_CHECK -->|Exists| READ_FUNC
    READ_FUNC --> OPEN
    OPEN --> CSV_READER
    CSV_READER --> LOOP
    LOOP --> EXTRACT
    EXTRACT --> VALIDATE
    VALIDATE -->|Valid| APPEND
    VALIDATE -->|Invalid| SKIP
    APPEND --> GLOBAL
    SKIP --> LOOP
    
    style SKIP fill:#d0d0d0
```

**Sources:** [Noriben.py:1228-1229](), [Noriben.py:415-431]()

### Filtering Mechanism

Hash filtering occurs during file creation event processing:

1. **Hash Calculation:** File is hashed using configured algorithm [Noriben.py:916]()
2. **Approvelist Check:** Hash is compared against `hash_approvelist[]` [Noriben.py:917]()
3. **Skip Event:** If match found, event is skipped with `continue` statement [Noriben.py:918-919]()
4. **Logging:** Debug message logged for filtered hashes [Noriben.py:918]()

```python
# Lines 916-919
hashval = hash_file(path)
if hashval in hash_approvelist:
    log_debug('[_] Skipping hash: {}'.format(hashval))
    continue
```

This check occurs **before** YARA scanning and VirusTotal queries, optimizing performance by avoiding unnecessary external service calls for known-good files.

**Sources:** [Noriben.py:916-919]()

### Configuration Integration

The hash approvelist is stored in the global variable `hash_approvelist` and integrates with:

- **Command Line:** `--hash <file>` specifies approvelist file [Noriben.py:1178]()
- **Hash Type:** Must match `config['hash_type']` setting (MD5/SHA1/SHA256) [Noriben.py:1179]()
- **Config File:** While not directly in Noriben.config, the hash type setting affects approvelist usage

**Sources:** [Noriben.py:1224-1229](), [Noriben.py:184]()

---

## Integration Points in Analysis Pipeline

All external service integrations converge during the `parse_csv()` function's processing of file creation events. The following table shows the execution order and conditional logic:

| Step | Function/Check | Condition | Location |
|------|----------------|-----------|----------|
| 1 | Event Detection | `Operation == 'CreateFile'` AND `Result == 'SUCCESS'` | [Noriben.py:899]() |
| 2 | Approvelist Filter | `approvelist_scan(file_approvelist, field)` | [Noriben.py:900]() |
| 3 | Directory Check | `os.path.isdir(path)` - skip if true | [Noriben.py:906]() |
| 4 | Hash Calculation | `hash_file(path)` | [Noriben.py:916]() |
| 5 | Hash Approvelist | `hashval in hash_approvelist` - skip if true | [Noriben.py:917]() |
| 6 | YARA Scan | `yara_filescan(path, yara_rules)` | [Noriben.py:903-905]() |
| 7 | VirusTotal Query | `virustotal_query_hash(hashval, path)` | [Noriben.py:921-923]() |
| 8 | Path Generalization | `generalize_var(path)` if enabled | [Noriben.py:925-926]() |
| 9 | Output Formatting | Concatenate all enrichment strings | [Noriben.py:927-929]() |
| 10 | Event Storage | Append to `file_output[]` | [Noriben.py:934]() |

### Integration Flow Diagram

```mermaid
flowchart TD
    EVENT["CreateFile Event<br/>(Result: SUCCESS)"]
    APPROVELIST_CHK{"approvelist_scan()?"}
    SKIP1["Skip Event"]
    
    IS_DIR{"os.path.isdir()?"}
    FOLDER["CreateFolder Logic"]
    
    FILE["CreateFile Logic"]
    HASH["hashval = hash_file(path)"]
    HASH_CHK{"hashval in<br/>hash_approvelist?"}
    SKIP2["Skip Event<br/>(continue)"]
    
    YARA_CHK{"config['yara_folder']<br/>AND has_yara?"}
    YARA_SCAN["yara_hits = yara_filescan(path, yara_rules)"]
    YARA_EMPTY["yara_hits = ''"]
    
    VT_CHK{"use_virustotal<br/>AND has_internet?"}
    VT_QUERY["av_hits = virustotal_query_hash(hashval, path)"]
    VT_EMPTY["av_hits = ''"]
    
    GEN_CHK{"config['generalize_paths']?"}
    GENERALIZE["path = generalize_var(path)"]
    
    FORMAT["outputtext =<br/>[CreateFile] proc:pid > path<br/>[hash_type: hashval]<br/>yara_hits<br/>av_hits"]
    
    APPEND["file_output.append(outputtext)<br/>timeline.append(tl_text)"]
    
    EVENT --> APPROVELIST_CHK
    APPROVELIST_CHK -->|Match| SKIP1
    APPROVELIST_CHK -->|No Match| IS_DIR
    
    IS_DIR -->|True| FOLDER
    IS_DIR -->|False| FILE
    
    FILE --> HASH
    HASH --> HASH_CHK
    HASH_CHK -->|Match| SKIP2
    HASH_CHK -->|No Match| YARA_CHK
    
    YARA_CHK -->|True| YARA_SCAN
    YARA_CHK -->|False| YARA_EMPTY
    
    YARA_SCAN --> VT_CHK
    YARA_EMPTY --> VT_CHK
    
    VT_CHK -->|True| VT_QUERY
    VT_CHK -->|False| VT_EMPTY
    
    VT_QUERY --> GEN_CHK
    VT_EMPTY --> GEN_CHK
    
    GEN_CHK -->|True| GENERALIZE
    GEN_CHK -->|False| FORMAT
    GENERALIZE --> FORMAT
    
    FORMAT --> APPEND
    
    style SKIP1 fill:#d0d0d0
    style SKIP2 fill:#d0d0d0
```

**Sources:** [Noriben.py:899-945]()

---

## Configuration Reference

### External Service Settings in Noriben.config

The following configuration options control external service integrations:

| Setting | Type | Default | Description | Code Reference |
|---------|------|---------|-------------|----------------|
| `virustotal_api_key` | string | `''` | VirusTotal API key (v2) | [Noriben.py:502]() |
| `virustotal_upload` | boolean | `False` | Enable automatic file uploads | [Noriben.py:1211]() |
| `yara_folder` | string | `''` | Path to YARA rules directory | [Noriben.py:1276-1284]() |
| `hash_type` | enum | `'SHA256'` | Hash algorithm (MD5/SHA1/SHA256) | [Noriben.py:187]() |
| `debug` | boolean | `False` | Enable debug logging and VT JSON export | [Noriben.py:1139-1144]() |

### Command Line Overrides

External service integrations can be configured via command-line arguments:

| Argument | Purpose | Overrides Config | Code Reference |
|----------|---------|------------------|----------------|
| `--hash <file>` | Specify hash approvelist file | N/A (additive) | [Noriben.py:1178]() |
| `--hashtype {MD5,SHA1,SHA256}` | Set hash algorithm | `config['hash_type']` | [Noriben.py:1179]() |
| `--yara <path>` | Set YARA rules directory | `config['yara_folder']` | [Noriben.py:1185]() |
| `-d, --debug` | Enable debug mode | `config['debug']` | [Noriben.py:1187]() |

**Sources:** [Noriben.py:1173-1189](), [Noriben.py:225-271]()

### Dependency Checks

External service availability is determined by import-time checks:

```python
# Lines 143-158
try:
    import yara  # pip yara-python
    has_yara = True
except ImportError:
    yara = None
    has_yara = False

try:
    import requests
    import json
    has_internet = True
except ImportError:
    json = None
    has_internet = False
```

These flags are checked at runtime to conditionally enable features without causing errors if dependencies are missing.

**Sources:** [Noriben.py:143-158]()

---

## Error Handling and Graceful Degradation

Noriben's external service integrations are designed to fail gracefully, ensuring analysis continues even when external services are unavailable:

| Failure Scenario | Detection | Behavior | Code Reference |
|------------------|-----------|----------|----------------|
| YARA not installed | `ImportError` during import | `has_yara = False`, scanning skipped | [Noriben.py:147-149]() |
| YARA syntax error | Exception during compilation | Invalid rule excluded, others continue | [Noriben.py:574-576]() |
| YARA file access error | Exception during scan | Return empty string `''` | [Noriben.py:633-635]() |
| Requests not installed | `ImportError` during import | `has_internet = False`, VT disabled | [Noriben.py:156-158]() |
| No VT API key | Empty config value | `use_virustotal = False` | [Noriben.py:1210]() |
| VT rate limit | HTTP 204 response | Sleep 60s and retry recursively | [Noriben.py:514-517]() |
| VT query failure | Exception in requests | Return empty string `''` | [Noriben.py:511-512]() |
| Hash file not found | `file_exists()` check | Error message, continue without hashes | [Noriben.py:1228-1229]() |
| Invalid hash format | Validation failure | Skip invalid line, continue parsing | [Noriben.py:428-431]() |

All enrichment functions (`yara_filescan()`, `virustotal_query_hash()`) return empty strings on failure, which concatenate harmlessly into output without disrupting the report format.

**Sources:** [Noriben.py:143-158](), [Noriben.py:560-640](), [Noriben.py:460-557]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Noriben.config](Noriben.config)
- [Noriben.py](Noriben.py)

</details>



## Purpose and Scope

The Configuration System is the central mechanism by which Noriben and its automation components are customized for different environments, analysis scenarios, and operational requirements. This page provides an architectural overview of how configuration data flows through the system, how different configuration sources interact, and how configuration values are consumed by the core analysis engine and automation scripts.

For detailed information about specific configuration settings, see [Noriben.config Reference](#4.1). For filtering rules specifically, see [Approvelist System](#4.2) and [Procmon Filter Configuration](#4.3).

---

## Configuration Architecture Overview

Noriben's configuration system is organized into three distinct layers that serve different components of the analysis workflow:

```mermaid
graph TB
    subgraph "Configuration Sources"
        DEFAULT["Noriben.config<br/>(Default Location)"]
        USER["--config<br/>(User-Specified File)"]
        CLI["Command-Line<br/>Arguments"]
    end
    
    subgraph "Configuration Sections"
        NORIBEN_SECT["[Noriben]<br/>Core Analysis Settings"]
        HOST_SECT["[Noriben_host]<br/>Sandbox VM Settings"]
        FILTER_SECT["[Filters]<br/>Approvelist Rules"]
    end
    
    subgraph "Loading Process"
        READ_CONFIG["read_config()<br/>Noriben.py:225-271"]
        PARSE["configparser.ConfigParser"]
        GLOBAL_VARS["Global Variables<br/>config, *_approvelist"]
    end
    
    subgraph "Consuming Components"
        NORIBEN_PY["Noriben.py<br/>Analysis Engine"]
        SANDBOX_PY["NoribenSandbox.py<br/>Automation Layer"]
        INTEGRATIONS["External Integrations<br/>(Procmon, YARA, VT)"]
    end
    
    DEFAULT --> READ_CONFIG
    USER -.->|"Override"| READ_CONFIG
    CLI -.->|"Override"| GLOBAL_VARS
    
    READ_CONFIG --> PARSE
    PARSE --> NORIBEN_SECT
    PARSE --> HOST_SECT
    PARSE --> FILTER_SECT
    
    NORIBEN_SECT --> GLOBAL_VARS
    HOST_SECT --> GLOBAL_VARS
    FILTER_SECT --> GLOBAL_VARS
    
    GLOBAL_VARS --> NORIBEN_PY
    GLOBAL_VARS --> SANDBOX_PY
    NORIBEN_PY --> INTEGRATIONS
```

**Sources:** [Noriben.py:225-271](), [Noriben.py:1196-1202](), [Noriben.config:1-337]()

---

## Configuration Sources and Precedence

Configuration values are obtained from three sources with increasing precedence:

| Precedence | Source | File Path | When Applied |
|------------|--------|-----------|--------------|
| 1 (Lowest) | Default Config | `Noriben.config` (script directory) | Always loaded first |
| 2 | User Config | Path specified via `--config` | Overrides default values |
| 3 (Highest) | CLI Arguments | Command-line flags | Overrides all file-based config |

### Configuration Loading Flow

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant Parser as "argparse.ArgumentParser"
    participant ReadCfg as "read_config()"
    participant CfgParser as "configparser.ConfigParser"
    participant Globals as "Global Variables"
    
    Main->>Main: "Determine script_cwd"
    Main->>ReadCfg: "read_config('Noriben.config')"
    activate ReadCfg
    
    ReadCfg->>CfgParser: "ConfigParser(inline_comment_prefixes)"
    ReadCfg->>CfgParser: "read_file(config_filename)"
    CfgParser-->>ReadCfg: "file_config object"
    
    ReadCfg->>ReadCfg: "Parse [Noriben] section"
    ReadCfg->>ReadCfg: "Parse [Filters] section"
    ReadCfg->>Globals: "Set global_approvelist"
    ReadCfg->>Globals: "Set reg_approvelist"
    ReadCfg->>Globals: "Set file_approvelist"
    ReadCfg->>Globals: "Set cmd_approvelist"
    ReadCfg->>Globals: "Set net_approvelist"
    ReadCfg->>Globals: "Set hash_approvelist"
    ReadCfg-->>Main: "config dict"
    deactivate ReadCfg
    
    Main->>Parser: "parse_args()"
    Parser-->>Main: "args"
    
    alt args.config exists
        Main->>ReadCfg: "read_config(args.config)"
        ReadCfg-->>Main: "Updated config dict"
    end
    
    Main->>Main: "Apply CLI overrides<br/>(debug, timeout, output, etc.)"
    Main->>Globals: "Update config dict"
```

**Sources:** [Noriben.py:1156-1295](), [Noriben.py:225-271]()

---

## Configuration Sections

### Section Structure

The configuration file is divided into three INI-style sections:

```mermaid
graph LR
    CONFIG["Noriben.config"]
    
    CONFIG --> NORIBEN["[Noriben]"]
    CONFIG --> HOST["[Noriben_host]"]
    CONFIG --> FILTERS["[Filters]"]
    
    NORIBEN --> N1["procmon"]
    NORIBEN --> N2["timeout_seconds"]
    NORIBEN --> N3["debug"]
    NORIBEN --> N4["generalize_paths"]
    NORIBEN --> N5["virustotal_api_key"]
    NORIBEN --> N6["yara_folder"]
    NORIBEN --> N7["hash_type"]
    NORIBEN --> N8["output_folder"]
    
    HOST --> H1["vm_user"]
    HOST --> H2["vm_pass"]
    HOST --> H3["vmrun"]
    HOST --> H4["vmx"]
    HOST --> H5["vboxmanage"]
    HOST --> H6["guest_python_path"]
    HOST --> H7["noriben_path"]
    
    FILTERS --> F1["global_approvelist"]
    FILTERS --> F2["file_approvelist"]
    FILTERS --> F3["reg_approvelist"]
    FILTERS --> F4["cmd_approvelist"]
    FILTERS --> F5["net_approvelist"]
    FILTERS --> F6["hash_approvelist"]
```

**Sources:** [Noriben.config:1-337]()

### Configuration Section Mapping

| Section | Purpose | Consumed By | Key Settings |
|---------|---------|-------------|--------------|
| `[Noriben]` | Core analysis engine behavior | `Noriben.py` | `procmon`, `timeout_seconds`, `debug`, `generalize_paths`, `virustotal_api_key`, `yara_folder`, `hash_type`, `output_folder` |
| `[Noriben_host]` | VM automation and sandbox orchestration | `NoribenSandbox.py` | `vm_user`, `vm_pass`, `vmrun`, `vmx`, `vboxmanage`, `guest_python_path`, `noriben_path` |
| `[Filters]` | Event filtering and noise reduction | `Noriben.py` via approvelist globals | Six approvelist types (global, file, reg, cmd, net, hash) |

**Sources:** [Noriben.config:1-16](), [Noriben.config:18-52](), [Noriben.config:55-336]()

---

## Configuration Loading Implementation

### The read_config() Function

The `read_config()` function is responsible for parsing configuration files and populating global variables:

```mermaid
graph TB
    ENTRY["read_config(config_filename)"]
    
    ENTRY --> OPEN["Open file with UTF-8 encoding<br/>Noriben.py:241"]
    OPEN --> PARSER["ConfigParser with inline comments<br/>Noriben.py:240"]
    PARSER --> READ["read_file() to parse INI<br/>Noriben.py:242"]
    
    READ --> NORIBEN_OPT["Process [Noriben] options<br/>Noriben.py:245-251"]
    READ --> FILTER_OPT["Process [Filters] options<br/>Noriben.py:253-258"]
    
    NORIBEN_OPT --> BOOL_CONV["Convert 'true'/'false' strings<br/>to boolean<br/>Noriben.py:248-249"]
    NORIBEN_OPT --> CONFIG_DICT["Build config dictionary"]
    
    FILTER_OPT --> SPLIT["Split comma-separated lists<br/>Noriben.py:253-258"]
    FILTER_OPT --> GLOBALS["Set global approvelist variables<br/>global_approvelist, etc."]
    
    GLOBALS --> APPEND["Append procmon executable<br/>to global_approvelist<br/>Noriben.py:261-262"]
    
    CONFIG_DICT --> RETURN["Return config dict"]
    GLOBALS --> RETURN
    
    READ --> ERROR_HANDLER["Exception Handlers<br/>Noriben.py:264-270"]
    ERROR_HANDLER --> EXIT["sys.exit(12)"]
```

**Sources:** [Noriben.py:225-271]()

### Global Configuration Variables

The configuration system maintains several global variables that are accessed throughout the codebase:

| Variable | Type | Purpose | Initialized At |
|----------|------|---------|----------------|
| `config` | `dict` | Core configuration settings from `[Noriben]` section | [Noriben.py:178]() |
| `global_approvelist` | `list[str]` | Universal filter rules applied to all event types | [Noriben.py:179]() |
| `reg_approvelist` | `list[str]` | Registry-specific filter rules | [Noriben.py:180]() |
| `file_approvelist` | `list[str]` | File system filter rules | [Noriben.py:181]() |
| `cmd_approvelist` | `list[str]` | Process/command filter rules | [Noriben.py:182]() |
| `net_approvelist` | `list[str]` | Network activity filter rules | [Noriben.py:183]() |
| `hash_approvelist` | `list[str]` | File hash filter rules | [Noriben.py:184]() |

**Sources:** [Noriben.py:178-184](), [Noriben.py:234-236]()

---

## Command-Line Override System

Command-line arguments provide the highest precedence configuration mechanism, allowing runtime customization without modifying configuration files:

```mermaid
graph TB
    CLI["Command-Line Arguments"]
    
    CLI --> CONFIG_FILE["--config<br/>Specify alternate config file<br/>Noriben.py:1177"]
    CLI --> CSV_FILE["--csv<br/>Re-analyze existing CSV<br/>Noriben.py:1174"]
    CLI --> PML_FILE["--pml<br/>Re-analyze existing PML<br/>Noriben.py:1175"]
    CLI --> FILTER["--filter<br/>Alternate Procmon PMC filter<br/>Noriben.py:1176"]
    CLI --> HASH["--hash<br/>Hash approvelist file<br/>Noriben.py:1178"]
    CLI --> HASHTYPE["--hashtype<br/>Hash algorithm (MD5/SHA1/SHA256)<br/>Noriben.py:1179"]
    CLI --> TIMEOUT["--timeout<br/>Analysis duration in seconds<br/>Noriben.py:1183"]
    CLI --> OUTPUT["--output<br/>Output directory path<br/>Noriben.py:1184"]
    CLI --> YARA["--yara<br/>YARA rules directory<br/>Noriben.py:1185"]
    CLI --> CMD["--cmd<br/>Command line to execute<br/>Noriben.py:1186"]
    CLI --> DEBUG["--debug<br/>Enable debug logging<br/>Noriben.py:1187"]
    CLI --> HEADLESS["--headless<br/>No GUI on VM<br/>Noriben.py:1180"]
    CLI --> HUMAN["--human<br/>Emulate human activity<br/>Noriben.py:1182"]
    CLI --> TROUBLE["--troubleshoot<br/>Pause before exit<br/>Noriben.py:1188"]
    
    CONFIG_FILE --> OVERRIDE1["Replaces entire config<br/>Noriben.py:1198-1202"]
    DEBUG --> OVERRIDE2["config['debug'] = True<br/>Noriben.py:1204-1205"]
    HEADLESS --> OVERRIDE3["config['headless'] = True<br/>Noriben.py:1221-1222"]
    HASHTYPE --> OVERRIDE4["config['hash_type'] = args.hashtype<br/>Noriben.py:1224-1225"]
    TIMEOUT --> OVERRIDE5["config['timeout_seconds'] = args.timeout<br/>Noriben.py:1357-1358"]
    OUTPUT --> OVERRIDE6["config['output_folder'] = args.output<br/>Noriben.py:1265-1272"]
    YARA --> OVERRIDE7["config['yara_folder'] = args.yara<br/>Noriben.py:1276-1284"]
```

**Sources:** [Noriben.py:1173-1190](), [Noriben.py:1196-1284](), [Noriben.py:1357-1363]()

---

## Configuration Usage by Components

### Noriben.py Core Engine

The core analysis engine accesses configuration through the global `config` dictionary and approvelist variables:

| Configuration Key | Usage Location | Purpose |
|-------------------|----------------|---------|
| `config['procmon']` | [Noriben.py:686](), [Noriben.py:1260]() | Locate Procmon executable |
| `config['debug']` | [Noriben.py:339](), [Noriben.py:1289]() | Control debug logging |
| `config['timeout_seconds']` | [Noriben.py:1411-1430]() | Set analysis duration |
| `config['generalize_paths']` | [Noriben.py:890](), [Noriben.py:925]() | Enable path generalization |
| `config['output_folder']` | [Noriben.py:1267-1272](), [Noriben.py:1368]() | Set output directory |
| `config['yara_folder']` | [Noriben.py:867-870](), [Noriben.py:904-905]() | Enable YARA scanning |
| `config['virustotal_api_key']` | [Noriben.py:451](), [Noriben.py:502]() | Enable VirusTotal queries |
| `config['hash_type']` | [Noriben.py:713-719](), [Noriben.py:928]() | Select hash algorithm |
| `config['troubleshoot']` | [Noriben.py:315-317]() | Pause on exit for debugging |
| `config['headless']` | Referenced in automation | Suppress GUI output |

**Sources:** [Noriben.py:339](), [Noriben.py:686](), [Noriben.py:713-719](), [Noriben.py:867-870](), [Noriben.py:1411-1430]()

### Approvelist Filter System

Approvelist configuration is consumed by the `approvelist_scan()` function:

```mermaid
graph TB
    PARSE_CSV["parse_csv()<br/>Noriben.py:850"]
    
    PARSE_CSV --> PROC_CHECK["Process Create Event<br/>Noriben.py:885-897"]
    PARSE_CSV --> FILE_CHECK["File Events<br/>Noriben.py:899-944"]
    PARSE_CSV --> REG_CHECK["Registry Events<br/>Noriben.py:971-1023"]
    PARSE_CSV --> NET_CHECK["Network Events<br/>Noriben.py:1025-1067"]
    
    PROC_CHECK --> AL_SCAN1["approvelist_scan(cmd_approvelist)<br/>Noriben.py:886"]
    FILE_CHECK --> AL_SCAN2["approvelist_scan(file_approvelist)<br/>Noriben.py:900"]
    REG_CHECK --> AL_SCAN3["approvelist_scan(reg_approvelist)<br/>Noriben.py:972"]
    NET_CHECK --> AL_SCAN4["approvelist_scan(net_approvelist)<br/>Noriben.py:1026"]
    
    AL_SCAN1 --> AL_FUNC["approvelist_scan()<br/>Noriben.py:750-771"]
    AL_SCAN2 --> AL_FUNC
    AL_SCAN3 --> AL_FUNC
    AL_SCAN4 --> AL_FUNC
    
    AL_FUNC --> COMBINE["Combine specific + global_approvelist<br/>Noriben.py:761"]
    COMBINE --> REGEX["Regex match each filter<br/>Noriben.py:764-766"]
    REGEX --> RESULT["Return True if match found"]
```

**Sources:** [Noriben.py:750-771](), [Noriben.py:886](), [Noriben.py:900](), [Noriben.py:972](), [Noriben.py:1026]()

### NoribenSandbox.py Automation

The automation layer uses configuration from the `[Noriben_host]` section. While NoribenSandbox.py is not shown in the provided files, the configuration structure indicates it consumes these settings:

| Configuration Key | Purpose |
|-------------------|---------|
| `vm_user` | Guest VM username for authentication |
| `vm_pass` | Guest VM password for authentication |
| `vmrun` | Path to VMware vmrun executable |
| `vmx` | Path to VMware .vmx file |
| `vboxmanage` | Path to VirtualBox VBoxManage executable |
| `vbox_uuid` | VirtualBox VM UUID |
| `guest_python_path` | Python interpreter path in guest VM |
| `noriben_path` | Noriben installation path in guest |
| `guest_malware_path` | Temporary malware storage path |
| `error_tolerance` | Maximum errors before abort |

**Sources:** [Noriben.config:18-52]()

---

## Configuration File Format

### INI-Style Syntax

Configuration files use standard INI format with special handling:

```mermaid
graph LR
    FORMAT["INI File Format"]
    
    FORMAT --> SECTIONS["[Section] Headers"]
    FORMAT --> KEYVAL["key = value pairs"]
    FORMAT --> COMMENTS["# and ; inline comments<br/>Noriben.py:240"]
    FORMAT --> MULTILINE["Multiline values<br/>(comma-separated)"]
    
    SECTIONS --> VALIDATION["Section validation"]
    KEYVAL --> EXPANSION["os.path.expandvars()<br/>for %% variables<br/>Noriben.py:762"]
    MULTILINE --> SPLIT["split(',') processing<br/>Noriben.py:253-258"]
```

**Key Syntax Features:**

- **Section Headers:** `[Noriben]`, `[Noriben_host]`, `[Filters]`
- **Inline Comments:** Both `#` and `;` prefixes supported [Noriben.py:240]()
- **Environment Variables:** Double percent signs `%%` are expanded (e.g., `%%WinDir%%`) [Noriben.py:762]()
- **Boolean Values:** Strings `"true"` and `"false"` converted to Python booleans [Noriben.py:248-249]()
- **List Values:** Comma-separated strings split into Python lists [Noriben.py:253-258]()
- **Regex Patterns:** Filter values treated as regular expressions [Noriben.py:764]()

**Sources:** [Noriben.py:240](), [Noriben.py:248-249](), [Noriben.py:253-258](), [Noriben.py:762]()

---

## Error Handling

Configuration errors are handled with specific exit codes:

| Error Code | Condition | Location |
|------------|-----------|----------|
| 12 | Missing section header in config file | [Noriben.py:264-266]() |
| 12 | Generic config parsing exception | [Noriben.py:267-270]() |
| 14 | Configuration issue (general) | [Noriben.py:206]() |

```mermaid
graph TB
    READ["read_config()"]
    
    READ --> TRY["try: Parse config file"]
    TRY --> SUCCESS["Return config dict"]
    
    TRY --> CATCH1["except MissingSectionHeaderError<br/>Noriben.py:264"]
    TRY --> CATCH2["except Exception<br/>Noriben.py:267"]
    
    CATCH1 --> PRINT1["Print error message"]
    CATCH2 --> PRINT2["Print exception"]
    
    PRINT1 --> EXIT1["sys.exit(12)"]
    PRINT2 --> SLEEP["time.sleep(5)"]
    SLEEP --> EXIT2["sys.exit(12)"]
```

**Sources:** [Noriben.py:191-208](), [Noriben.py:264-270]()

---

## Configuration Validation

### Procmon Executable Validation

The `check_procmon()` function validates the configured Procmon path:

```mermaid
graph TB
    CHECK["check_procmon()<br/>Noriben.py:679-701"]
    
    CHECK --> TEST1["Test config['procmon'] path<br/>Noriben.py:686-690"]
    TEST1 -->|"exists"| RETURN1["Return path"]
    
    TEST1 -->|"not found"| TEST2["Search PATH environment<br/>Noriben.py:692-696"]
    TEST2 -->|"found"| RETURN2["Return path"]
    
    TEST2 -->|"not found"| TEST3["Check script_cwd<br/>Noriben.py:698-699"]
    TEST3 -->|"found"| RETURN3["Return path"]
    
    TEST3 -->|"not found"| RETURN_EMPTY["Return empty string"]
    RETURN_EMPTY --> ERROR["Error 2: Unable to find procmon.exe<br/>Noriben.py:1260-1261"]
```

**Sources:** [Noriben.py:679-701](), [Noriben.py:1258-1261]()

### Output Folder Validation

Output directory validation with automatic creation:

```mermaid
graph TB
    MAIN["main()"]
    
    MAIN --> CHECK_ARG["args.output specified?<br/>Noriben.py:1265"]
    CHECK_ARG -->|"yes"| OVERRIDE["config['output_folder'] = args.output<br/>Noriben.py:1266"]
    
    OVERRIDE --> EXISTS["os.path.exists()?<br/>Noriben.py:1267"]
    EXISTS -->|"no"| MKDIR["os.mkdir()<br/>Noriben.py:1269"]
    MKDIR --> SUCCESS["Continue"]
    
    EXISTS -->|"yes"| SUCCESS
    
    MKDIR --> OSERROR["except OSError"]
    OSERROR --> EXIT["Error 3: Unable to create directory<br/>Noriben.py:1271-1272"]
```

**Sources:** [Noriben.py:1265-1273]()

---

## Best Practices

### Configuration File Management

1. **Keep Default Clean:** Maintain `Noriben.config` with environment-agnostic defaults
2. **Use Custom Configs:** Create environment-specific config files (e.g., `Noriben.lab.config`, `Noriben.prod.config`)
3. **Version Control:** Track configuration files separately from code to preserve custom filter rules
4. **Document Customizations:** Add comments explaining non-obvious filter rules

### Command-Line Usage

1. **One-Off Changes:** Use CLI arguments for temporary overrides (e.g., `--timeout 600`)
2. **Persistent Changes:** Modify configuration files for repeated use
3. **Testing:** Use `--debug` and `--troubleshoot` flags when developing new configurations

### Filter Development

1. **Start Broad:** Begin with permissive filters and tighten based on results
2. **Test Incrementally:** Add filters one at a time to identify which reduces desired events
3. **Use Regex Carefully:** Test regex patterns to avoid unintended matches
4. **Environment Variables:** Prefer `%%Variable%%` format over hardcoded paths for portability

**Sources:** [Noriben.config:56-61]()

---

# Page: Noriben.config Reference

# Noriben.config Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Noriben.config](Noriben.config)

</details>



**Purpose**: This document provides a complete reference for all configuration options available in the `Noriben.config` file, the primary configuration mechanism for both the core Noriben analysis engine and the NoribenSandbox automation system. This configuration file uses INI format and is organized into three sections: `[Noriben]` for core analysis settings, `[Noriben_host]` for sandbox automation settings, and `[Filters]` for approvelist definitions.

**Scope**: This page covers the structure, syntax, and detailed reference of every configuration parameter. For in-depth explanation of the approvelist filtering system and customization strategies, see [Approvelist System](#4.2). For guidance on using these settings within the sandbox automation context, see [NoribenSandbox.py](#5.1).

---

## Configuration File Structure

The `Noriben.config` file is structured as a standard INI configuration file with three distinct sections, each serving a different subsystem within the Noriben ecosystem.

```mermaid
graph TB
    CONFIG["Noriben.config<br/>INI Configuration File"]
    
    subgraph "Section 1: Core Analysis"
        NORIBEN_SECT["[Noriben] Section<br/>Lines 1-15"]
        CORE_ENGINE["Noriben.py<br/>Core Analysis Engine"]
    end
    
    subgraph "Section 2: Sandbox Automation"
        HOST_SECT["[Noriben_host] Section<br/>Lines 18-51"]
        SANDBOX["NoribenSandbox.py<br/>Automation Layer"]
    end
    
    subgraph "Section 3: Filtering Rules"
        FILTER_SECT["[Filters] Section<br/>Lines 55-336"]
        FILTER_LISTS["Approvelist Dictionaries<br/>global, cmd, file, reg, net, hash"]
    end
    
    CONFIG --> NORIBEN_SECT
    CONFIG --> HOST_SECT
    CONFIG --> FILTER_SECT
    
    NORIBEN_SECT -.->|"Configures"| CORE_ENGINE
    HOST_SECT -.->|"Configures"| SANDBOX
    FILTER_SECT -.->|"Defines"| FILTER_LISTS
    
    CORE_ENGINE -->|"Applies"| FILTER_LISTS
    SANDBOX -->|"Passes to"| CORE_ENGINE
```

**Sources**: [Noriben.config:1-336]()

---

## Configuration Loading and Precedence

Configuration values are loaded with the following precedence (highest to lowest):

1. **Command-line arguments** - Override all other sources
2. **User-specified config file** - Passed via `--config` argument
3. **Default `Noriben.config`** - Located in same directory as script
4. **Hardcoded defaults** - Built into the application

```mermaid
flowchart LR
    DEFAULT["Default Config<br/>Noriben.config"]
    USER["User Config<br/>--config custom.cfg"]
    CLI["Command-Line Args<br/>--timeout 300"]
    RUNTIME["Runtime Configuration<br/>Effective Settings"]
    
    DEFAULT -->|"Base Settings"| RUNTIME
    USER -.->|"Override"| RUNTIME
    CLI -.->|"Final Override"| RUNTIME
    
    RUNTIME --> NORIBEN["Noriben.py Execution"]
    RUNTIME --> SANDBOX["NoribenSandbox.py Execution"]
```

**Sources**: [Noriben.config:1-336]()

---

## [Noriben] Section Reference

The `[Noriben]` section configures the core analysis engine (`Noriben.py`). These settings control Procmon integration, output formatting, external service integrations, and operational behavior.

### Core Operational Settings

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `procmon` | String | `procmon.exe` | Path or filename of Process Monitor executable. Change if renamed. |
| `timeout_seconds` | Integer | `0` | Analysis duration in seconds. `0` means manual termination with Ctrl-C. |
| `debug` | Boolean | `False` | Enable verbose logging for troubleshooting. Collects additional diagnostic information. |
| `headless` | Boolean | `False` | Reserved for future use. Intended for GUI-less execution. |
| `troubleshoot` | Boolean | `False` | Pause before all exit points to allow debugging inspection. |
| `output_folder` | String | *(empty)* | Directory for output files. If empty, uses current directory. |

**Sources**: [Noriben.config:2-7, 14]()

### Path and Output Settings

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `generalize_paths` | Boolean | `True` | Convert absolute paths to environment variable forms (e.g., `%SystemRoot%`) for portable IOCs. |
| `txt_extension` | String | `txt` | File extension for human-readable text reports. |
| `human` | Boolean | `True` | Generate human-readable text report in addition to CSV. |
| `output_folder` | String | *(empty)* | Base directory for all output files. |

**Sources**: [Noriben.config:3, 12-14]()

### External Service Integrations

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `virustotal_api_key` | String | *(empty)* | VirusTotal API key for hash reputation lookups. |
| `virustotal_upload` | Boolean | `False` | Automatically upload all created files to VirusTotal for scanning. |
| `yara_folder` | String | *(empty)* | Path to directory containing YARA rule files for pattern matching. |
| `hash_type` | String | `SHA256` | Hash algorithm for file identification. Options: `MD5`, `SHA1`, `SHA256`. |

**Sources**: [Noriben.config:8-11]()

### Approvelist Augmentation

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `global_approvelist_append` | String | *(empty)* | Additional entries to append to `global_approvelist` without modifying the config file. Comma-separated. |

**Sources**: [Noriben.config:15]()

```mermaid
graph TB
    subgraph "Noriben Core Settings"
        PROCMON_PATH["procmon<br/>procmon.exe"]
        TIMEOUT["timeout_seconds<br/>0 = manual"]
        DEBUG["debug<br/>False"]
        GENERALIZE["generalize_paths<br/>True"]
    end
    
    subgraph "External Services"
        VT_KEY["virustotal_api_key"]
        VT_UPLOAD["virustotal_upload<br/>False"]
        YARA["yara_folder"]
        HASH["hash_type<br/>SHA256"]
    end
    
    subgraph "Output Control"
        TXT_EXT["txt_extension<br/>txt"]
        HUMAN["human<br/>True"]
        OUT_FOLDER["output_folder"]
    end
    
    PROCMON_PATH --> PROCMON_EXEC["Procmon.exe Launch"]
    TIMEOUT --> EXECUTION["Analysis Duration"]
    DEBUG --> LOGGING["Verbose Logging"]
    GENERALIZE --> PATH_TRANSFORM["Path Normalization"]
    
    VT_KEY --> VT_API["VirusTotal API Calls"]
    VT_UPLOAD --> VT_SUBMIT["File Upload"]
    YARA --> YARA_SCAN["Pattern Matching"]
    HASH --> FILE_HASH["File Identification"]
    
    TXT_EXT --> REPORT_GEN["Report Generation"]
    HUMAN --> REPORT_GEN
    OUT_FOLDER --> REPORT_GEN
```

**Sources**: [Noriben.config:1-15]()

---

## [Noriben_host] Section Reference

The `[Noriben_host]` section is consumed by `NoribenSandbox.py` and its platform-specific variants (`NoribenSandbox.sh`, `NoribenSandbox.bat`). These settings control VM lifecycle management, file transfer operations, and sandbox orchestration.

### Sandbox Operational Settings

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `debug` | Boolean | `False` | Enable verbose logging for sandbox operations. |
| `timeout_seconds` | Integer | `10` | Analysis duration passed to Noriben.py inside the VM. |
| `error_tolerance` | Integer | `5` | Maximum number of errors before aborting the analysis workflow. |
| `dontrun` | Boolean | `False` | Dry-run mode. Perform all steps except actual VM execution. |

**Sources**: [Noriben.config:19-21, 36-37]()

### VM Authentication and Paths

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `vm_user` | String | `Admin` | Username for guest VM authentication. |
| `vm_pass` | String | `password` | Password for guest VM authentication. |
| `vm_snapshot` | String | *(commented)* | Name of VM snapshot to revert to before analysis. If unset, uses current state. |

**Sources**: [Noriben.config:22-23, 38]()

### Guest VM File Paths

These settings define file locations within the Windows guest VM. The `{}` placeholder is replaced with `vm_user` at runtime using Python's `.format()` method.

| Parameter | Type | Example | Description |
|-----------|------|---------|-------------|
| `noriben_path` | String | `C:\Users\{}\Desktop` | Directory containing Noriben.py on guest. `{}` expands to `vm_user`. |
| `guest_noriben_path` | String | `C:\Users\{}\Desktop\` | Alternate reference to Noriben installation directory. |
| `procmon_config_path` | String | `C:\Users\{}\Desktop\ProcmonConfiguration.pmc` | Path to Procmon filter configuration file. |
| `guest_log_path` | String | `C:\Noriben_Logs` | Directory for storing analysis output before archiving. |
| `guest_zip_path` | String | `C:\Tools\UnixUtils\zip.exe` | Path to zip executable for creating report archives. |
| `guest_temp_zip` | String | `C:\Noriben_Logs\NoribenReports.zip` | Temporary location for ZIP archive before host transfer. |
| `guest_python_path` | String | `C:\Users\Admin\AppData\Local\Programs\Python\Python39\python.exe` | Path to Python interpreter on guest. |
| `guest_malware_path` | String | `C:\Malware\malware_` | Base path for copied malware samples. Appended with timestamp. |

**Sources**: [Noriben.config:24-35]()

### Host Machine Paths

| Parameter | Type | Description |
|-----------|------|-------------|
| `host_noriben_path` | String | Path to Noriben installation on host machine. Used for synchronizing files to guest. |
| `report_path_structure` | String | Template for report archive filename. Default: `{}/{}_NoribenReport.zip` where placeholders are malware path and base filename. |
| `host_screenshot_path_structure` | String | Template for screenshot filename. Default: `{}/{}.png` where placeholders are malware path and base filename. |

**Sources**: [Noriben.config:26, 28-29]()

### VMware Workstation / Fusion Settings

VMware integration uses the `vmrun` command-line tool to control VMs.

| Parameter | Type | Platform Example | Description |
|-----------|------|------------------|-------------|
| `vmrun` | String | Windows: `C:\Program Files (x86)\VMware\VMware Workstation\vmrun.exe`<br/>macOS: `/Applications/VMware Fusion.app/Contents/Library/vmrun` | Path to `vmrun` executable. |
| `vmx` | String | Windows: `E:\VMs\Windows.vmwarevm\Windows.vmx`<br/>macOS: `~/VMs/Win10\ Malware.vmwarevm/Win10\ Malware.vmx` | Path to VMware virtual machine configuration file. |

**Sources**: [Noriben.config:40-47]()

### VirtualBox Settings

VirtualBox integration uses the `VBoxManage` command-line tool.

| Parameter | Type | Example | Description |
|-----------|------|---------|-------------|
| `vboxmanage` | String | `/usr/local/bin/VBoxManage` | Path to `VBoxManage` executable. |
| `vbox_uuid` | String | `c9a4e740-ed5f-42ae-ae31-e753319e3cc2` | UUID of the VirtualBox VM. Obtain with `VBoxManage list vms`. |

**Sources**: [Noriben.config:49-51]()

```mermaid
graph TB
    subgraph "Authentication"
        VM_USER["vm_user<br/>Admin"]
        VM_PASS["vm_pass<br/>password"]
        VM_SNAP["vm_snapshot<br/>Optional baseline"]
    end
    
    subgraph "Guest Paths"
        NORIBEN_PATH["noriben_path<br/>C:\Users\{}\Desktop"]
        LOG_PATH["guest_log_path<br/>C:\Noriben_Logs"]
        ZIP_PATH["guest_zip_path<br/>zip.exe location"]
        PYTHON_PATH["guest_python_path<br/>python.exe"]
        MALWARE_PATH["guest_malware_path<br/>C:\Malware\malware_"]
    end
    
    subgraph "Host Paths"
        HOST_PATH["host_noriben_path<br/>Host installation"]
        REPORT_STRUCT["report_path_structure<br/>_NoribenReport.zip template"]
    end
    
    subgraph "Hypervisor Control"
        VMRUN["vmrun<br/>VMware CLI"]
        VMX["vmx<br/>VM config path"]
        VBOX["vboxmanage<br/>VirtualBox CLI"]
        UUID["vbox_uuid<br/>VM identifier"]
    end
    
    VM_USER --> AUTH["Guest Authentication"]
    VM_PASS --> AUTH
    VM_SNAP --> REVERT["VM Reset Operation"]
    
    NORIBEN_PATH --> FILE_OPS["File Transfer Operations"]
    LOG_PATH --> FILE_OPS
    HOST_PATH --> FILE_OPS
    
    ZIP_PATH --> ARCHIVE["Report Archiving"]
    LOG_PATH --> ARCHIVE
    REPORT_STRUCT --> ARCHIVE
    
    PYTHON_PATH --> EXEC["Script Execution"]
    MALWARE_PATH --> EXEC
    
    VMRUN --> VMWARE_CTRL["VMware Control"]
    VMX --> VMWARE_CTRL
    VBOX --> VBOX_CTRL["VirtualBox Control"]
    UUID --> VBOX_CTRL
```

**Sources**: [Noriben.config:18-51]()

---

## [Filters] Section Overview

The `[Filters]` section defines six types of approvelists (whitelists) that filter benign system activity from analysis reports. Each approvelist is a multi-line, comma-separated list of patterns matched against Procmon events.

### Approvelist Types

| Approvelist | Lines | Purpose |
|-------------|-------|---------|
| `global_approvelist` | 66-91 | Applied to all event types. Matches process names appearing in any context. |
| `cmd_approvelist` | 95-108 | Filters process creation events. Ignores process trees spawned by these executables. |
| `file_approvelist` | 111-169 | Filters file system operations. Includes paths, file patterns, and requested access types. |
| `reg_approvelist` | 174-312 | Filters registry operations. Matches registry key paths and patterns. |
| `net_approvelist` | 316-321 | Filters network activity. Matches process names, IP ranges, or domains. |
| `hash_approvelist` | 325-336 | Filters files by hash. Any file matching these hashes is ignored regardless of name. |

**Detailed Coverage**: For comprehensive documentation of approvelist syntax, pattern matching rules, customization strategies, and examples, see [Approvelist System](#4.2).

**Sources**: [Noriben.config:55-336]()

---

## Pattern Matching Syntax Rules

The `[Filters]` section uses specific syntax rules for pattern definitions:

### Syntax Guidelines

1. **Double Percent Signs**: Python's configparser requires escaping `%` characters. Always use `%%` for literal percent signs.
   - ✅ Correct: `%%SystemRoot%%\system32\`
   - ❌ Incorrect: `%SystemRoot%\system32\`

2. **No Trailing Backslashes**: Patterns cannot end with a single backslash.
   - ✅ Correct: `%%WinDir%%\Prefetch\*` (use wildcard)
   - ✅ Correct: `%%WinDir%%\Prefetch` (truncate backslash)
   - ❌ Incorrect: `%%WinDir%%\Prefetch\`

3. **Regex Support**: Patterns support regular expressions for advanced matching.
   - Example: `Desired Access: Generic Read.* Write Attributes` matches variations with any text between "Read" and "Write"

4. **Environment Variables**: Reference Windows environment variables using double percent notation.
   - Common variables: `%%SystemRoot%%`, `%%WinDir%%`, `%%ProgramFiles%%`, `%%AppData%%`, `%%LocalAppData%%`, `%%UserProfile%%`, `%%AllUsersProfile%%`, `%%SystemDrive%%`

**Sources**: [Noriben.config:56-61]()

```mermaid
flowchart LR
    RAW["Raw Filter Entry"]
    ESCAPE["Escape Processing<br/>%% → %"]
    EXPAND["Environment Variable<br/>Expansion"]
    REGEX["Regex Pattern<br/>Compilation"]
    MATCH["Event Matching"]
    
    RAW -->|"configparser.read()"| ESCAPE
    ESCAPE -->|"os.path.expandvars()"| EXPAND
    EXPAND -->|"re.compile()"| REGEX
    REGEX -->|"re.match() or re.search()"| MATCH
    
    MATCH -->|"Match Found"| IGNORE["Ignore Event"]
    MATCH -->|"No Match"| INCLUDE["Include in Report"]
```

**Sources**: [Noriben.config:55-61]()

---

## Configuration File Location

The configuration file is located by the following search order:

1. **Explicit path**: Specified via `--config <path>` command-line argument
2. **Same directory as script**: `Noriben.config` in the directory containing the executing script
3. **Current working directory**: `Noriben.config` in the directory where the script was invoked

If no configuration file is found, the application runs with hardcoded defaults.

**Sources**: [Noriben.config:1-336]()

---

## Platform-Specific Configuration Examples

### Windows Host with VMware Workstation

```ini
[Noriben_host]
vmrun = C:\Program Files (x86)\VMware\VMware Workstation\vmrun.exe
vmx = E:\VMs\Windows.vmwarevm\Windows.vmx
guest_python_path = C:\Python39\python.exe
```

### macOS Host with VMware Fusion

```ini
[Noriben_host]
vmrun = /Applications/VMware Fusion.app/Contents/Library/vmrun
vmx = ~/VMs/Win10\ Malware.vmwarevm/Win10\ Malware.vmx
guest_python_path = C:\Users\Admin\AppData\Local\Programs\Python\Python39\python.exe
```

### Linux Host with VirtualBox

```ini
[Noriben_host]
vboxmanage = /usr/bin/VBoxManage
vbox_uuid = c9a4e740-ed5f-42ae-ae31-e753319e3cc2
guest_python_path = C:\Python39\python.exe
```

**Sources**: [Noriben.config:40-51]()

---

## Reserved and Deprecated Parameters

| Parameter | Status | Notes |
|-----------|--------|-------|
| `headless` | Reserved | Intended for future GUI-less execution mode. Currently unused. |
| `troubleshoot` | Debug-only | Pauses before exits for debugging. Not recommended for production. |
| `dontrun` | Testing-only | Dry-run mode for sandbox testing. Does not execute malware. |

**Sources**: [Noriben.config:5-6, 37]()

---

## Common Configuration Patterns

### Minimal Interactive Analysis

For manual, interactive malware analysis without automation:

```ini
[Noriben]
procmon = procmon.exe
timeout_seconds = 0
debug = False
generalize_paths = True
human = True
```

### Automated Batch Processing

For unattended sandbox analysis with external service integrations:

```ini
[Noriben]
timeout_seconds = 300
virustotal_api_key = YOUR_API_KEY_HERE
yara_folder = C:\Analysis\yara-rules
output_folder = C:\Analysis\Reports

[Noriben_host]
timeout_seconds = 300
vm_snapshot = CleanBaseline
error_tolerance = 5
```

### High-Security Environment

For air-gapped or restricted environments without external service access:

```ini
[Noriben]
virustotal_api_key = 
virustotal_upload = False
yara_folder = 
generalize_paths = False  # Preserve exact paths for forensic analysis
debug = True
```

**Sources**: [Noriben.config:1-51]()

---

## Related Configuration Topics

- **Approvelist Customization**: See [Approvelist System](#4.2) for detailed filter customization
- **Procmon Filters**: See [Procmon Filter Configuration](#4.3) for capture-level filtering
- **Sandbox Automation**: See [NoribenSandbox.py](#5.1) for automation workflow configuration
- **Command-Line Overrides**: See [Command-Line Interface](#3.1) for runtime parameter overrides
- **Path Generalization**: See [Path Generalization](#8.3) for environment variable substitution details

---

# Page: Approvelist System

# Approvelist System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Noriben.config](Noriben.config)
- [Noriben.py](Noriben.py)

</details>



The Approvelist System is Noriben's filtering mechanism for removing benign system activity from malware analysis reports. By defining patterns for known-good processes, files, registry keys, and network connections, analysts can eliminate false positives and focus exclusively on suspicious behavior generated by malware samples.

This page documents the six approvelist types, their configuration format, pattern matching rules, and how they integrate into the analysis pipeline. For information about Procmon-level filtering (which occurs before Noriben processes events), see [Procmon Filter Configuration](#4.3). For details on re-analyzing data with updated filters, see [Re-analyzing Existing Logs](#8.4).

---

## System Architecture

The approvelist system operates as a post-capture filter that processes events after Procmon has recorded them to CSV format. It uses regular expression matching against configurable patterns to determine which events should be excluded from final reports.

### Approvelist Data Flow

```mermaid
flowchart TB
    subgraph "Configuration Loading"
        CONFIG["Noriben.config\n[Filters] section"]
        READ_CONFIG["read_config()\nNoriben.py:225-271"]
        GLOBALS["Global Variables\nglobal_approvelist\nreg_approvelist\nfile_approvelist\ncmd_approvelist\nnet_approvelist\nhash_approvelist"]
    end
    
    subgraph "CSV Parsing"
        CSV_INPUT["Procmon CSV\nEvent Stream"]
        PARSE_CSV["parse_csv()\nNoriben.py:850-1153"]
    end
    
    subgraph "Event Filtering"
        PROCESS_EVENT["Process Create Event"]
        FILE_EVENT["File System Event"]
        REG_EVENT["Registry Event"]
        NET_EVENT["Network Event"]
        
        CMD_CHECK["approvelist_scan()\ncmd_approvelist\nLine 886"]
        FILE_CHECK["approvelist_scan()\nfile_approvelist\nLine 900"]
        REG_CHECK["approvelist_scan()\nreg_approvelist\nLines 972,984,1009,1018"]
        NET_CHECK["approvelist_scan()\nnet_approvelist\nLines 1026,1040,1050,1060"]
        HASH_CHECK["Hash Comparison\nhash_approvelist\nLine 917"]
    end
    
    subgraph "Output Generation"
        INCLUDE["Include in Report"]
        EXCLUDE["Exclude from Report"]
    end
    
    CONFIG --> READ_CONFIG
    READ_CONFIG --> GLOBALS
    
    CSV_INPUT --> PARSE_CSV
    GLOBALS --> PARSE_CSV
    
    PARSE_CSV --> PROCESS_EVENT
    PARSE_CSV --> FILE_EVENT
    PARSE_CSV --> REG_EVENT
    PARSE_CSV --> NET_EVENT
    
    PROCESS_EVENT --> CMD_CHECK
    FILE_EVENT --> FILE_CHECK
    FILE_EVENT --> HASH_CHECK
    REG_EVENT --> REG_CHECK
    NET_EVENT --> NET_CHECK
    
    CMD_CHECK -->|Match| EXCLUDE
    CMD_CHECK -->|No Match| INCLUDE
    FILE_CHECK -->|Match| EXCLUDE
    FILE_CHECK -->|No Match| HASH_CHECK
    HASH_CHECK -->|Match| EXCLUDE
    HASH_CHECK -->|No Match| INCLUDE
    REG_CHECK -->|Match| EXCLUDE
    REG_CHECK -->|No Match| INCLUDE
    NET_CHECK -->|Match| EXCLUDE
    NET_CHECK -->|No Match| INCLUDE
```

**Sources:** [Noriben.py:179-184](), [Noriben.py:225-271](), [Noriben.py:750-771](), [Noriben.py:850-1153]()

---

## Six Approvelist Types

Noriben implements six distinct approvelist categories, each targeting specific event types in the analysis pipeline. All approvelists support regular expression patterns and Windows environment variable expansion.

### Approvelist Type Reference

| Approvelist Variable | Event Type | Applied At | Purpose |
|---------------------|------------|------------|---------|
| `global_approvelist` | All | Every event type | Universal filter applied across all categories |
| `cmd_approvelist` | Process Creation | `Process Create` operations | Filters command-line execution and process spawning |
| `file_approvelist` | File System | `CreateFile`, `DeleteFile`, `RenameFile` | Filters file and folder operations |
| `reg_approvelist` | Registry | `RegCreateKey`, `RegSetValue`, `RegDeleteKey`, `RegDeleteValue` | Filters registry modifications |
| `net_approvelist` | Network | `TCP Send/Receive`, `UDP Send/Receive` | Filters network connections |
| `hash_approvelist` | File Hashing | File creation events | Filters files by MD5/SHA1/SHA256 hash values |

**Sources:** [Noriben.py:179-184](), [Noriben.config:55-336]()

### Global Approvelist

The global approvelist is the most powerful filter type, automatically applied to **all** event categories. When a pattern from `global_approvelist` matches any field in an event, that event is excluded regardless of type.

**Key Characteristics:**
- Applied first before type-specific approvelists (see `approvelist_scan()` logic at [Noriben.py:761]())
- Includes the Procmon executable itself (auto-appended at [Noriben.py:261-262]())
- Ideal for filtering system utilities, monitoring tools, and analysis infrastructure

**Common Patterns:**
```ini
global_approvelist =
    VMwareUser.exe,      # VM infrastructure
    SearchIndexer.exe,   # Windows indexing
    consent.exe,         # UAC prompts
    ngen.exe,            # .NET optimization
    /Processid:{GUID}    # COM/DCOM server processes
```

**Sources:** [Noriben.config:66-91](), [Noriben.py:261-262](), [Noriben.py:761]()

### Command Approvelist

Filters process creation events and command-line executions. Particularly useful for eliminating scheduled tasks, system maintenance processes, and monitoring agents that frequently spawn child processes.

**Application Point:** [Noriben.py:886]() during `Process Create` event parsing

**Example Patterns:**
```ini
cmd_approvelist =
    %%SystemRoot%%\system32\wbem\wmiprvse.exe,  # WMI Provider
    wuauclt.exe,                                 # Windows Update
    \??\%%WinDir%%\system32\conhost.exe         # Console Host
```

**Sources:** [Noriben.config:95-108](), [Noriben.py:886-897]()

### File Approvelist

Filters file system operations including file creation, deletion, renaming, and folder creation. This is typically the largest approvelist due to the high volume of benign file activity in Windows.

**Application Point:** [Noriben.py:900]() during `CreateFile`, `SetDispositionInformationFile`, and `SetRenameInformationFile` event parsing

**Special Features:**
- Supports filtering by `Desired Access` permissions (e.g., `Desired Access: Execute/Traverse`)
- Can filter by file extension patterns (e.g., `desktop.ini$`, `Thumbs.db$`)
- Supports wildcard directory matching with `*`

**Example Patterns:**
```ini
file_approvelist =
    %%LocalAppData%%\GDIPFONTCACHEV1.DAT,
    %%SystemRoot%%\Prefetch\*,
    %%WinDir%%\System32\spool\drivers\*,
    Desired Access: Generic Read/Execute,
    desktop.ini$,
    Thumbs.db$
```

**Sources:** [Noriben.config:111-170](), [Noriben.py:900-969]()

### Registry Approvelist

Filters registry operations across all registry hives. Windows generates extensive registry activity for legitimate operations, making this approvelist critical for reducing noise.

**Application Points:** 
- [Noriben.py:972]() - `RegCreateKey` events
- [Noriben.py:984]() - `RegSetValue` events  
- [Noriben.py:1009]() - `RegDeleteValue` events
- [Noriben.py:1018]() - `RegDeleteKey` events

**Example Patterns:**
```ini
reg_approvelist =
    HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\RunMRU,
    HKLM\Software\Microsoft\Cryptography\RNG\Seed,
    HKLM\System\CurrentControlSet\Services\Tcpip\Parameters,
    }\LocalState\SessionSummaryData\.*\*,  # Relative key path
```

**Sources:** [Noriben.config:174-312](), [Noriben.py:972-1023]()

### Network Approvelist

Filters network connections for known-good applications or specific IP addresses/ports. Less commonly used but effective for environments with predictable network infrastructure.

**Application Points:**
- [Noriben.py:1026]() - `UDP Send` events
- [Noriben.py:1040]() - `UDP Receive` events
- [Noriben.py:1050]() - `TCP Send` events
- [Noriben.py:1060]() - `TCP Receive` events

**Example Patterns:**
```ini
net_approvelist =
    hasplms.exe,      # Process-based filtering
    192.168.2.,       # IP range filtering (commented example)
    -> .*\..*\..*\..*:1900  # Port-based filtering
```

**Sources:** [Noriben.config:316-321](), [Noriben.py:1026-1067]()

### Hash Approvelist

Filters files based on cryptographic hash values (MD5, SHA1, or SHA256). Hash-based filtering is resilient to file renames and path changes, making it ideal for filtering known Windows system files.

**Application Point:** [Noriben.py:917]() during file hash calculation

**Configuration:** Hash type is controlled by `hash_type` setting (default: `SHA256`, [Noriben.config:11]())

**Example Hashes:**
```ini
hash_approvelist =
    f8f0d25ca553e39dde485d8fc7fcce89,  # WinXP ntdll.dll (MD5)
    6fe42512ab1b89f32a7407f261b1d2d0,  # kernel32.dll (MD5)
    b26b135ff1b9f60c9388b4a7d16f600b   # user32.dll (MD5)
```

**External Hash Files:** Additional hashes can be loaded from external files using `--hash` command-line argument, processed by `read_hash_file()` at [Noriben.py:415-431]()

**Sources:** [Noriben.config:325-336](), [Noriben.py:415-431](), [Noriben.py:704-720](), [Noriben.py:917-919]()

---

## Pattern Matching Engine

### Core Filtering Logic

The `approvelist_scan()` function at [Noriben.py:750-771]() implements the pattern matching engine. It performs case-insensitive regex matching against all fields in an event record.

```mermaid
flowchart TD
    START["approvelist_scan(approvelist, data)"]
    ITERATE_EVENTS["Iterate through event fields\n(Process Name, PID, Path, Detail, etc.)"]
    ITERATE_FILTERS["For each filter in\napprovelist + global_approvelist"]
    EXPAND_ENV["Expand environment variables\nos.path.expandvars()"]
    ESCAPE_BACKSLASH["Escape backslashes\nreplace('\\', '\\\\')"]
    REGEX_SEARCH["re.search(filter, event_field,\nflags=re.IGNORECASE)"]
    
    MATCH_FOUND{Match Found?}
    ERROR{Regex Error?}
    
    RETURN_TRUE["return True\n(Exclude Event)"]
    RETURN_FALSE["return False\n(Include Event)"]
    LOG_ERROR["Log regex error\nlog_debug()"]
    
    START --> ITERATE_EVENTS
    ITERATE_EVENTS --> ITERATE_FILTERS
    ITERATE_FILTERS --> EXPAND_ENV
    EXPAND_ENV --> ESCAPE_BACKSLASH
    ESCAPE_BACKSLASH --> REGEX_SEARCH
    REGEX_SEARCH --> ERROR
    ERROR -->|Yes| LOG_ERROR
    LOG_ERROR --> RETURN_FALSE
    ERROR -->|No| MATCH_FOUND
    MATCH_FOUND -->|Yes| RETURN_TRUE
    MATCH_FOUND -->|No| ITERATE_FILTERS
    ITERATE_FILTERS -->|All filters checked| RETURN_FALSE
```

**Sources:** [Noriben.py:750-771]()

### Pattern Syntax Rules

The approvelist system supports Python regular expressions with specific handling for Windows paths and environment variables.

**Syntax Rules** (from [Noriben.config:56-61]()):

1. **Double Percent Signs:** Windows environment variables must use `%%` (e.g., `%%SystemRoot%%`)
   - Required due to ConfigParser's interpolation syntax
   
2. **Trailing Backslashes:** Do not end patterns with a single `\`
   - Option A: Truncate the backslash entirely
   - Option B: Use `\*` to indicate "zero or more slashes"
   
3. **Regex Metacharacters:** Standard regex special characters are supported
   - `.` matches any character
   - `*` matches zero or more of preceding
   - `$` matches end of string
   - `.*` matches any characters (commonly used)

**Environment Variable Expansion:**
- Performed by `os.path.expandvars()` at [Noriben.py:762]()
- Supports all standard Windows environment variables
- List of recognized variables: [Noriben.py:366-376]()

**Examples:**

| Pattern | Matches | Notes |
|---------|---------|-------|
| `%%WinDir%%\System32\*` | `C:\Windows\System32\...` | Wildcard directory match |
| `HKLM\Software$` | `HKLM\Software` only | Exact match (not subkeys) |
| `HKCU\Software\Microsoft\.*\Window_Placement` | `HKCU\Software\Microsoft\Office\Window_Placement` | Regex wildcard |
| `desktop.ini$` | Any file ending in `desktop.ini` | End-of-string anchor |
| `Desired Access: Generic Read/Execute` | Access permission string | Literal substring match |

**Sources:** [Noriben.config:56-61](), [Noriben.py:366-395](), [Noriben.py:750-771]()

---

## Configuration Loading

### Initialization Sequence

```mermaid
sequenceDiagram
    participant MAIN as "main()"
    participant READ as "read_config()"
    participant PARSER as "configparser.ConfigParser"
    participant GLOBALS as "Global Variables"
    
    MAIN->>READ: Call with config file path
    Note over READ: Noriben.py:225-271
    
    READ->>PARSER: Create ConfigParser instance
    READ->>PARSER: read_file(config_filename)
    
    PARSER-->>READ: Config sections loaded
    
    READ->>READ: Parse [Noriben] options
    Note over READ: Lines 244-251
    
    READ->>READ: Parse [Filters] section
    Note over READ: Lines 253-258
    
    READ->>GLOBALS: global_approvelist = split(',')
    READ->>GLOBALS: reg_approvelist = split(',')
    READ->>GLOBALS: file_approvelist = split(',')
    READ->>GLOBALS: cmd_approvelist = split(',')
    READ->>GLOBALS: net_approvelist = split(',')
    READ->>GLOBALS: hash_approvelist = split(',')
    
    READ->>GLOBALS: Append procmon executable names
    Note over READ: Lines 261-262
    
    READ-->>MAIN: Return config dictionary
```

**Sources:** [Noriben.py:225-271](), [Noriben.py:1196-1202]()

### Configuration File Structure

The approvelist configuration resides in the `[Filters]` section of `Noriben.config`. Each approvelist is defined as a comma-separated list that spans multiple lines.

**File Format:**
```ini
[Filters]
# Comments use hash symbols
global_approvelist =
    pattern1,
    pattern2,
    pattern3

file_approvelist =
    pattern1,
    pattern2
```

**Parsing Behavior:**
- Newlines within lists are removed: `replace('\n','')` at [Noriben.py:253-258]()
- Values split on commas: `.split(',')` creates list elements
- Whitespace is preserved (patterns should be trimmed if needed)

**Auto-Appended Entries:**
The Procmon executable and its 64-bit variant are automatically added to `global_approvelist` to prevent Procmon from appearing in its own logs:
- `config['procmon']` (e.g., `procmon.exe`)
- `config['procmon'].split('.')[0] + '64.exe'` (e.g., `procmon64.exe`)

**Sources:** [Noriben.config:55-336](), [Noriben.py:253-262]()

---

## Application During Analysis

### Event Processing Flow

Each event type in the CSV file is checked against its corresponding approvelist during the `parse_csv()` function execution.

```mermaid
flowchart LR
    subgraph "CSV Event Stream"
        E1["Process Create"]
        E2["CreateFile"]
        E3["RegSetValue"]
        E4["TCP Send"]
    end
    
    subgraph "Approvelist Checks"
        C1["approvelist_scan(\ncmd_approvelist, field)"]
        C2["approvelist_scan(\nfile_approvelist, field)"]
        C3["approvelist_scan(\nreg_approvelist, field)"]
        C4["approvelist_scan(\nnet_approvelist, field)"]
    end
    
    subgraph "Report Lists"
        R1["process_output[]"]
        R2["file_output[]"]
        R3["reg_output[]"]
        R4["net_output[]"]
    end
    
    E1 -->|Line 886| C1
    E2 -->|Line 900| C2
    E3 -->|Line 984| C3
    E4 -->|Line 1050| C4
    
    C1 -->|Not Filtered| R1
    C2 -->|Not Filtered| R2
    C3 -->|Not Filtered| R3
    C4 -->|Not Filtered| R4
    
    C1 -.->|Filtered| SKIP1[Skip Event]
    C2 -.->|Filtered| SKIP2[Skip Event]
    C3 -.->|Filtered| SKIP3[Skip Event]
    C4 -.->|Filtered| SKIP4[Skip Event]
```

**Sources:** [Noriben.py:850-1153]()

### Event Field Matching

The `approvelist_scan()` function receives event data as a dictionary containing all CSV columns. Patterns are matched against **all fields**, not just specific ones.

**CSV Fields Available for Matching:**
- `Time of Day`
- `Process Name`
- `PID`
- `Operation`
- `Path`
- `Result`
- `Detail`

**Example:** A `global_approvelist` pattern like `VMwareUser.exe` would match if it appears in the `Process Name` field, `Path` field, or anywhere in the `Detail` field.

**Code Reference:**
```python
for event in data.values():  # Iterate all field values
    for good_item in approvelist + global_approvelist:
        good_item = os.path.expandvars(good_item).replace('\\', '\\\\')
        search_result = re.search(good_item, event, flags=re.IGNORECASE)
        if search_result:
            return True  # Event matches, should be filtered
return False  # Event doesn't match any pattern
```

**Sources:** [Noriben.py:750-771]()

### Multi-Stage Filtering

Some event types undergo multiple filtering stages:

**File Events:**
1. `file_approvelist` check at [Noriben.py:900]()
2. If not filtered, calculate file hash at [Noriben.py:916]()
3. `hash_approvelist` check at [Noriben.py:917-919]()
4. If hash matches, skip to next event (continue)

**Registry Events:**
Different operations checked at different locations:
- `RegCreateKey` at [Noriben.py:972]()
- `RegSetValue` at [Noriben.py:984]()
- `RegDeleteValue` at [Noriben.py:1009]()
- `RegDeleteKey` at [Noriben.py:1018]()

**Network Events:**
Separate checks for each direction:
- `UDP Send` at [Noriben.py:1026]()
- `UDP Receive` at [Noriben.py:1040]()
- `TCP Send` at [Noriben.py:1050]()
- `TCP Receive` at [Noriben.py:1060]()

**Sources:** [Noriben.py:886-1067]()

---

## Environment Variable Support

### Path Generalization System

Noriben supports Windows environment variable expansion to create portable, system-independent filter patterns. This allows the same configuration to work across different Windows installations with varying path structures.

**Supported Environment Variables** (from [Noriben.py:366-376]()):

| Variable | Typical Resolution | Usage |
|----------|-------------------|--------|
| `%AllUsersProfile%` | `C:\ProgramData` | System-wide application data |
| `%LocalAppData%` | `C:\Users\{user}\AppData\Local` | User-specific local data |
| `%AppData%` | `C:\Users\{user}\AppData\Roaming` | User-specific roaming data |
| `%ProgramData%` | `C:\ProgramData` | Application data for all users |
| `%ProgramFiles%` | `C:\Program Files` | Installed applications (64-bit) |
| `%ProgramFiles(x86)%` | `C:\Program Files (x86)` | Installed applications (32-bit) |
| `%Public%` | `C:\Users\Public` | Public user folder |
| `%Temp%` | `C:\Users\{user}\AppData\Local\Temp` | Temporary files |
| `%UserProfile%` | `C:\Users\{user}` | Current user's home directory |
| `%WinDir%` / `%SystemRoot%` | `C:\Windows` | Windows installation directory |

**Resolution Logic:**
1. Patterns from configuration use doubled percent signs: `%%WinDir%%`
2. During filtering, `os.path.expandvars()` resolves them to actual paths
3. Backslashes are escaped for regex: `replace('\\', '\\\\')`

**Special Case - ProgramFiles:**
On 64-bit systems, `%ProgramFiles%` is resolved using `%ProgramW6432%` to handle path redirection properly ([Noriben.py:385-386]()).

**Sources:** [Noriben.py:366-395](), [Noriben.py:762]()

### Generalize Paths Feature

When the `generalize_paths` configuration option is enabled ([Noriben.config:3]()), output paths in reports are converted back to environment variable format, creating machine-independent Indicators of Compromise (IOCs).

**Example:**
- Actual path: `C:\Users\Admin\AppData\Local\malware.exe`
- Generalized: `%LocalAppData%\malware.exe`

This feature is implemented by the `generalize_var()` function at [Noriben.py:397-412](), which performs reverse substitution of known paths.

**Sources:** [Noriben.config:3](), [Noriben.py:356-412](), [Noriben.py:890-891]()

---

## External Hash Files

### Loading Additional Hashes

The `--hash` command-line argument allows loading additional hash values from external files, supplementing the `hash_approvelist` defined in the configuration file.

**Usage:**
```bash
python Noriben.py --hash known_good_hashes.txt --cmd malware.exe
```

**Supported Formats:**
1. **Flat Hash List:** One hash per line
2. **sha256deep Format:** Comma-separated with metadata

**Processing Logic** ([Noriben.py:415-431]()):
```python
def read_hash_file(hash_filename):
    hash_file_handle = open(hash_filename, newline='', encoding='utf-8')
    reader = csv.DictReader(hash_file_handle)
    for hash_line in reader:
        hashval = hash_line[0]  # First column
        try:
            # Validate hex format and length
            if int(hashval, 16) and (len(hashval) == 32 or len(hashval) == 40 or len(hashval) == 64):
                hash_approvelist.append(hashval)
        except (TypeError, ValueError):
            pass  # Skip invalid entries
```

**Hash Length Detection:**
- 32 characters = MD5
- 40 characters = SHA1
- 64 characters = SHA256

**Integration:** Loaded hashes are appended to `hash_approvelist` at [Noriben.py:1228-1229]() and checked during file event processing.

**Sources:** [Noriben.py:415-431](), [Noriben.py:1178](), [Noriben.py:1228-1229]()

---

## Best Practices

### Filter Design Guidelines

**1. Start Broad, Refine Iteratively**
- Begin with default configuration from `Noriben.config`
- Analyze reports to identify noise patterns
- Add specific filters for your environment

**2. Use Environment Variables**
- Prefer `%%SystemRoot%%` over `C:\Windows`
- Ensures portability across different Windows installations
- Supports both testing and production environments

**3. Leverage Global Approvelist**
- Place universal filters (VM tools, monitoring agents) in `global_approvelist`
- Reduces redundancy across type-specific approvelists
- Automatically applies to all event types

**4. Test Regex Patterns**
- Use online regex testers before deployment
- Remember case-insensitive matching is default
- Escape special regex characters when needed (`. * + ? [ ] { } ( ) | ^ $`)

**5. Anchor Appropriately**
- Use `$` to match end of string (e.g., `desktop.ini$`)
- Use `\*` for directory wildcards (e.g., `%%Temp%%\*`)
- Avoid overly broad patterns that might filter malicious activity

**6. Document Custom Filters**
- Add inline comments explaining why filters exist
- Reference specific malware families or system behaviors
- Helps future analysts understand filter rationale

### Common Pitfalls

**Overly Aggressive Filtering:**
- Pattern `malware` would filter any file containing that substring
- Use more specific patterns with path context

**Incorrect Backslash Handling:**
- ❌ `%%WinDir%%\System32\` (trailing backslash causes issues)
- ✅ `%%WinDir%%\System32` or `%%WinDir%%\System32\*`

**Single Percent Signs:**
- ❌ `%SystemRoot%` (ConfigParser interpolation error)
- ✅ `%%SystemRoot%%` (escaped for ConfigParser)

**Filtering Security-Critical Keys:**
- Be cautious filtering Run keys, Services, or startup locations
- These are common malware persistence mechanisms

### Performance Considerations

**Filter Ordering:**
- More specific patterns should appear first in lists
- Generic patterns at the end to maximize early exits
- However, ConfigParser maintains insertion order

**Regex Complexity:**
- Simple substring matches are faster than complex regex
- Avoid nested groups or lookaheads when possible
- Use `.*` sparingly as it can be computationally expensive

**Hash Approvelist Size:**
- Hash comparison is O(n) lookup against list
- For large hash sets, consider external hash database solutions
- Each file creation event triggers hash calculation and comparison

**Sources:** [Noriben.py:750-771](), [Noriben.config:56-61]()

---

## Integration with Analysis Pipeline

### Relationship to Procmon Filters

Noriben's approvelist system operates **after** Procmon-level filtering:

1. **Procmon PMC Filters:** Applied during capture (see [Procmon Filter Configuration](#4.3))
   - Events never recorded to PML/CSV
   - Reduces file size and processing time
   - Cannot be changed during re-analysis

2. **Noriben Approvelists:** Applied during CSV parsing
   - Events exist in CSV but excluded from reports
   - Can be modified and re-applied to existing CSV files (see [Re-analyzing Existing Logs](#8.4))
   - More flexible for iterative refinement

**Recommended Strategy:**
- Use PMC filters for high-volume, definitively benign activity
- Use approvelists for environment-specific tuning and analysis refinement

**Sources:** [Noriben.py:774-803](), [Noriben.py:850-1153]()

### Re-Analysis Workflow

Approvelists can be modified and re-applied to existing analysis data without re-running malware:

```mermaid
flowchart LR
    MALWARE["Malware\nExecution"]
    PROCMON["Procmon\nCapture"]
    PML["PML File"]
    CSV["CSV File"]
    PARSE1["Initial\nparse_csv()"]
    REPORT1["Report v1"]
    
    EDIT["Edit\nNoriben.config\n[Filters]"]
    REPARSE["Re-run with\n--csv flag"]
    PARSE2["Re-parse\nparse_csv()"]
    REPORT2["Report v2\nNew Filters"]
    
    MALWARE --> PROCMON
    PROCMON --> PML
    PML --> CSV
    CSV --> PARSE1
    PARSE1 --> REPORT1
    
    REPORT1 --> EDIT
    EDIT --> REPARSE
    CSV --> REPARSE
    REPARSE --> PARSE2
    PARSE2 --> REPORT2
```

**Commands:**
```bash
# Initial analysis
python Noriben.py --cmd malware.exe

# After editing filters in Noriben.config
python Noriben.py --csv Noriben_<session>.csv
```

**Benefits:**
- No need to re-execute malware samples
- Safe refinement of filters without re-infection risk
- Rapid iteration on filter effectiveness

**Sources:** [Noriben.py:1333-1355](), See also [Re-analyzing Existing Logs](#8.4)

---

## Configuration Reference Summary

### Complete Approvelist Configuration Map

```mermaid
graph TB
    subgraph "Noriben.config File"
        FILTERS["[Filters] Section\nLines 55-336"]
        
        GLOBAL["global_approvelist\nLines 66-91"]
        CMD["cmd_approvelist\nLines 95-108"]
        FILE["file_approvelist\nLines 111-170"]
        REG["reg_approvelist\nLines 174-312"]
        NET["net_approvelist\nLines 316-321"]
        HASH["hash_approvelist\nLines 325-336"]
    end
    
    subgraph "Noriben.py Global Variables"
        G_GLOBAL["global_approvelist"]
        G_CMD["cmd_approvelist"]
        G_FILE["file_approvelist"]
        G_REG["reg_approvelist"]
        G_NET["net_approvelist"]
        G_HASH["hash_approvelist"]
    end
    
    subgraph "Application Points in parse_csv()"
        A_CMD["Line 886\nProcess Create"]
        A_FILE["Line 900\nCreateFile"]
        A_REG["Lines 972,984,1009,1018\nRegistry Ops"]
        A_NET["Lines 1026,1040,1050,1060\nNetwork Ops"]
        A_HASH["Line 917\nFile Hash Check"]
    end
    
    FILTERS --> GLOBAL
    FILTERS --> CMD
    FILTERS --> FILE
    FILTERS --> REG
    FILTERS --> NET
    FILTERS --> HASH
    
    GLOBAL -->|read_config()| G_GLOBAL
    CMD -->|read_config()| G_CMD
    FILE -->|read_config()| G_FILE
    REG -->|read_config()| G_REG
    NET -->|read_config()| G_NET
    HASH -->|read_config()| G_HASH
    
    G_GLOBAL --> A_CMD
    G_GLOBAL --> A_FILE
    G_GLOBAL --> A_REG
    G_GLOBAL --> A_NET
    
    G_CMD --> A_CMD
    G_FILE --> A_FILE
    G_REG --> A_REG
    G_NET --> A_NET
    G_HASH --> A_HASH
```

**Sources:** [Noriben.config:55-336](), [Noriben.py:179-184](), [Noriben.py:225-271](), [Noriben.py:850-1153]()

---

# Page: Procmon Filter Configuration

# Procmon Filter Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Noriben.py](Noriben.py)
- [ProcmonConfiguration.pmc](ProcmonConfiguration.pmc)

</details>



This page documents how Noriben uses Process Monitor (Procmon) filter configuration files to control data capture at the collection stage. PMC (Procmon Configuration) files define which system events Procmon records before data ever reaches Noriben's analysis pipeline.

For information about filtering events during analysis (after capture), see [Approvelist System](#4.2). For general Noriben configuration settings, see [Noriben.config Reference](#4.1).

---

## Overview of PMC Files

Procmon Configuration (PMC) files are binary configuration files created by Sysinternals Process Monitor. These files control Procmon's behavior during capture, including:

- **Event filtering** - Which operations to exclude from capture entirely
- **Process exclusions** - Which executables to ignore during monitoring
- **Column configuration** - What data fields to display
- **Display settings** - Visual presentation options

Unlike Noriben's approvelist system (which filters already-captured data during analysis), PMC filters prevent events from being captured in the first place, reducing log file size and processing overhead.

**Sources:** [ProcmonConfiguration.pmc:1-3]()

---

## PMC Usage in Noriben Architecture

```mermaid
flowchart TB
    subgraph "Capture Phase"
        PMC["ProcmonConfiguration.pmc<br/>(Binary Filter File)"]
        PROCMON_EXE["procmon.exe"]
        PROCMON_FILTER["Procmon Capture Filter<br/>(Applied at kernel level)"]
    end
    
    subgraph "Noriben Control Flow"
        LAUNCH["launch_procmon_capture()<br/>[Noriben.py:805-824]"]
        CONVERT["process_pml_to_csv()<br/>[Noriben.py:774-803]"]
        CHECK["File Detection Logic<br/>[Noriben.py:1232-1256]"]
    end
    
    subgraph "Configuration Variables"
        USE_PMC["use_pmc<br/>(global bool)<br/>[Noriben.py:168]"]
        PMC_FILE["pmc_file<br/>(file path string)"]
    end
    
    subgraph "Captured Data"
        PML["Noriben_*.pml<br/>(Binary Log)"]
        CSV["Noriben_*.csv<br/>(Filtered Events)"]
    end
    
    CHECK --> USE_PMC
    CHECK --> PMC_FILE
    
    PMC --> PROCMON_FILTER
    PMC_FILE --> LAUNCH
    PMC_FILE --> CONVERT
    USE_PMC --> LAUNCH
    USE_PMC --> CONVERT
    
    LAUNCH --> PROCMON_EXE
    PROCMON_FILTER --> PROCMON_EXE
    PROCMON_EXE --> PML
    
    CONVERT --> CSV
    PML --> CONVERT
```

**Diagram: PMC File Integration in Noriben Execution**

The `use_pmc` global flag determines whether a PMC file is applied. If enabled, the PMC file path is passed to Procmon via command-line arguments during both capture launch and PML-to-CSV conversion.

**Sources:** [Noriben.py:168](), [Noriben.py:774-824](), [Noriben.py:1232-1256]()

---

## PMC File Detection Logic

Noriben searches for PMC files in the following order:

| Priority | Source | Code Location |
|----------|--------|---------------|
| 1 | `--filter` command-line argument (custom path) | [Noriben.py:1232-1236]() |
| 2 | `ProcmonConfiguration.PMC` in current directory | [Noriben.py:1238-1252]() |
| 3 | `ProcmonConfiguration.PMC` in script directory | [Noriben.py:1239-1252]() |
| 4 | None (proceed without filters) | [Noriben.py:1245-1246]() |

```mermaid
flowchart TD
    START["PMC File Detection Starts"]
    ARG_CHECK{"args.filter<br/>provided?"}
    ARG_EXISTS{"File exists?"}
    
    DEFAULT_NAME["Set pmc_file =<br/>'ProcmonConfiguration.PMC'"]
    CWD_CHECK{"File exists in<br/>current directory?"}
    SCRIPT_CHECK{"File exists in<br/>script directory?"}
    
    SET_ARG["pmc_file = args.filter<br/>use_pmc = True"]
    SET_CWD["pmc_file = cwd path<br/>use_pmc = True"]
    SET_SCRIPT["pmc_file = script_cwd path<br/>use_pmc = True"]
    NO_PMC["use_pmc = False<br/>Print warning"]
    
    LAUNCH["Procmon Launch<br/>with PMC"]
    
    START --> ARG_CHECK
    ARG_CHECK -->|Yes| ARG_EXISTS
    ARG_EXISTS -->|Yes| SET_ARG
    ARG_EXISTS -->|No| NO_PMC
    
    ARG_CHECK -->|No| DEFAULT_NAME
    DEFAULT_NAME --> CWD_CHECK
    CWD_CHECK -->|Yes| SET_CWD
    CWD_CHECK -->|No| SCRIPT_CHECK
    SCRIPT_CHECK -->|Yes| SET_SCRIPT
    SCRIPT_CHECK -->|No| NO_PMC
    
    SET_ARG --> LAUNCH
    SET_CWD --> LAUNCH
    SET_SCRIPT --> LAUNCH
    NO_PMC --> LAUNCH
```

**Diagram: PMC File Resolution Process**

If no PMC file is found, Noriben continues without capture-level filtering and prints: `[!] Filter file ProcmonConfiguration.PMC not found. Continuing without filters.`

**Sources:** [Noriben.py:1232-1256]()

---

## PMC Integration Points

### Procmon Launch Command

When launching Procmon for capture, the PMC file is applied via the `/LoadConfig` parameter:

```python
# [Noriben.py:819-821]
cmdline = '"{}" /BackingFile "{}" /Quiet /Minimized'.format(procmonexe, pml_file)
if use_pmc and file_exists(pmc_file):
    cmdline += ' /LoadConfig "{}"'.format(pmc_file)
```

This command tells Procmon to:
- Start monitoring in the background (`/Quiet /Minimized`)
- Save events to the specified PML file (`/BackingFile`)
- Apply the filter configuration from the PMC file (`/LoadConfig`)

**Sources:** [Noriben.py:805-824]()

### PML to CSV Conversion

The PMC file is also used during log conversion to ensure consistent filtering:

```python
# [Noriben.py:793-795]
cmdline = '"{}" /OpenLog "{}" /SaveApplyFilter /saveas "{}"'.format(procmonexe, pml_file, csv_file)
if use_pmc and file_exists(pmc_file):
    cmdline += ' /LoadConfig "{}"'.format(pmc_file)
```

The `/SaveApplyFilter` flag applies the PMC filters during the PML-to-CSV conversion process, ensuring that only pre-filtered events are exported.

**Sources:** [Noriben.py:774-803]()

---

## Default PMC Filter Rules

The provided `ProcmonConfiguration.pmc` file contains filter rules that exclude common benign operations. While PMC files are binary and not human-readable, analysis reveals the following filter patterns:

### Operation Exclusions

The PMC file excludes numerous low-value operations from capture:

| Operation Category | Examples | Rationale |
|-------------------|----------|-----------|
| Read-only file access | `QueryOpen`, `QueryStandardInformationFile`, `QueryBasicInformationFile` | Reduces noise from file enumeration |
| Registry queries | `RegQueryValue`, `RegOpenKey`, `RegCloseKey`, `RegEnumValue` | Filters benign configuration reads |
| Metadata operations | `SetBasicInformationFile`, `QueryAttributeInformationVolume` | Excludes timestamp/attribute checks |
| File system control | `FileSystemControl`, `NotifyChangeDirectory` | Removes low-level FS operations |
| Network metadata | `IRP_MJ_*`, `FASTIO_*` | Filters driver-level I/O |

**Sources:** [ProcmonConfiguration.pmc:1-3]()

### Process Exclusions

The default configuration excludes common Windows system processes:

```
C:\Windows\system32\taskeng.exe
C:\Windows\system32\wermgr.exe
C:\Windows\CarbonBlack\cb.exe
C:\Windows\system32\SearchProtocolHost.exe
C:\Program Files\VMware\VMware Tools\TPAutoConnect.exe
C:\Windows\System32\spoolsv.exe
C:\Windows\system32\wbem\WmiApSrv.exe
C:\Program Files\VMware\VMware Tools\vmtoolsd.exe
C:\Windows\system32\wbem\wmiprvse.exe
C:\Program Files (x86)\Notepad++\notepad++.exe
C:\Windows\system32\SearchIndexer.exe
C:\Tools\SysinternalsSuite\
```

These exclusions prevent legitimate system services and VM tools from cluttering the analysis logs.

**Sources:** [ProcmonConfiguration.pmc:1-3]()

### Access Pattern Exclusions

The PMC filters out specific access patterns that generate excessive benign events:

```
Desired Access: Read Data/List Directory, Execute/Traverse, Read Attributes, Synchronize, Disposition
Desired Access: Synchronize, Disposition
Desired Access: Execute/Traverse, Synchronize, Disposition
Desired Access: Generic Read, Disposition
Desired Access: Read Attributes, Disposition
Desired Access: Read Control, Disposition
```

These patterns typically represent file existence checks, directory traversals, and metadata queries that rarely indicate malicious behavior.

**Sources:** [ProcmonConfiguration.pmc:1-3]()

### Path Exclusions

System paths commonly accessed by legitimate processes are excluded:

```
C:\WINDOWS\system32\wbem\Logs\wmiprov.log
C:\Documents and Settings\Administrator\NTUSER.DAT
C:\WINDOWS\Prefetch\
C:\System Volume Information\Syscache.hve
C:\Windows\System32\config\
C:\$LogFile
C:\$Mft
C:\$Directory
C:\Boot\BCD
```

These exclusions prevent capture of routine Windows system file accesses that generate massive event volumes.

**Sources:** [ProcmonConfiguration.pmc:1-3]()

---

## PMC vs. Approvelist Filtering

```mermaid
graph TB
    subgraph "Capture Phase (Kernel Level)"
        MALWARE["Malware<br/>Execution"]
        KERNEL["Windows Kernel<br/>Event Generation"]
        PMC_FILTER["PMC Filters<br/>(Applied by Procmon)"]
        PML["PML File<br/>(Reduced Event Set)"]
    end
    
    subgraph "Analysis Phase (User Space)"
        CSV["CSV File<br/>(Filtered Events)"]
        APPROVELIST["Approvelist Filters<br/>[Noriben.py:750-771]"]
        REPORT["Final Report<br/>(Malicious Events)"]
    end
    
    MALWARE --> KERNEL
    KERNEL --> PMC_FILTER
    PMC_FILTER --> PML
    PML --> CSV
    CSV --> APPROVELIST
    APPROVELIST --> REPORT
    
    PMC_CONFIG["ProcmonConfiguration.pmc<br/>(Binary File)"]
    AL_CONFIG["Noriben.config<br/>[Filters] Section"]
    
    PMC_CONFIG -.->|"Controls"| PMC_FILTER
    AL_CONFIG -.->|"Controls"| APPROVELIST
```

**Diagram: Two-Stage Filtering Architecture**

| Aspect | PMC Filtering | Approvelist Filtering |
|--------|---------------|----------------------|
| **Stage** | Capture (before logging) | Analysis (after logging) |
| **Location** | Procmon driver (kernel) | Noriben.py (user space) |
| **Format** | Binary PMC file | Text in Noriben.config |
| **Granularity** | Operation type, process name | Regex patterns on event data |
| **Performance** | Reduces disk I/O and log size | Reduces analysis output |
| **Flexibility** | Requires PMC file editing | Easily edited config file |
| **When Applied** | During `launch_procmon_capture()` | During `parse_csv()` |

PMC filters are **coarse-grained** and prevent data capture entirely, while approvelists are **fine-grained** and filter specific patterns in already-captured data.

**Sources:** [Noriben.py:168](), [Noriben.py:750-771](), [Noriben.py:805-824]()

---

## Using Custom PMC Files

### Command-Line Specification

To use a custom PMC file, specify it with the `--filter` argument:

```bash
python Noriben.py --filter "C:\custom\MyFilters.pmc" --cmd malware.exe
```

**Code Reference:** [Noriben.py:1176]()

### Creating Custom PMC Files

PMC files must be created using Procmon's GUI:

1. **Open Process Monitor** from Sysinternals
2. **Configure filters** via Filter → Filter menu
3. **Add/remove operations** based on analysis needs
4. **Save configuration** via Filter → Save Filter
5. **Place the PMC file** in script directory or specify path

Custom PMC files are useful for:
- **Specialized malware families** that require specific operation monitoring
- **Performance tuning** for resource-constrained environments
- **Focused analysis** on specific attack vectors (e.g., only file operations)

**Sources:** [Noriben.py:1232-1256]()

---

## PMC File Validation

Noriben validates PMC file existence but not contents:

```python
# [Noriben.py:1241-1252]
if pmc_file:
    if not file_exists(pmc_file):
        if not file_exists(pmc_file_cwd):
            use_pmc = False
            print('[!] Filter file {} not found. Continuing without filters.'.format(pmc_file))
        else:
            use_pmc = True
            pmc_file = pmc_file_cwd
            print('[*] Using filter file: {}'.format(pmc_file))
    else:
        use_pmc = True
        print('[*] Using filter file: {}'.format(pmc_file))
```

If a specified PMC file doesn't exist, Noriben **does not fail** but continues without capture-level filtering. This ensures analysis can proceed even with misconfigured filter paths.

**Sources:** [Noriben.py:1241-1256]()

---

## Variable Reference

| Variable | Type | Scope | Purpose |
|----------|------|-------|---------|
| `use_pmc` | `bool` | Global | Flag indicating whether PMC filtering is enabled |
| `pmc_file` | `str` | Local (main) | Path to the PMC file to use |
| `pmc_file_cwd` | `str` | Local (main) | PMC file path in script's current directory |

**Code Locations:**
- Global declaration: [Noriben.py:168]()
- Usage in launch: [Noriben.py:820-821]()
- Usage in conversion: [Noriben.py:794-795]()
- Detection logic: [Noriben.py:1232-1256]()

**Sources:** [Noriben.py:168](), [Noriben.py:1232-1256]()

---

## Best Practices

### When to Use PMC Filters

- **High-volume environments** where log sizes become problematic
- **Automated batch processing** where consistent filtering is needed
- **Specialized malware analysis** requiring focused event capture
- **VM resource constraints** where disk I/O must be minimized

### When to Rely on Approvelists

- **Iterative analysis** where filter criteria change frequently
- **Unknown malware samples** where behavior is unpredictable
- **Research scenarios** where maximum event capture is preferred
- **Pattern-based filtering** requiring regex or complex matching

### Recommended Configuration

For most malware analysis scenarios:

1. Use the **default PMC file** to exclude obvious benign operations
2. Customize **approvelists** in Noriben.config for environment-specific tuning
3. Keep the PMC filters **conservative** (exclude only obviously benign events)
4. Use **re-analysis** capabilities (`--pml`, `--csv`) to test different filtering strategies

**Sources:** [Noriben.py:1174-1176](), [Noriben.py:1232-1256]()

---

# Page: Automated Sandbox System

# Automated Sandbox System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NoribenSandbox.py](NoribenSandbox.py)
- [README.md](README.md)
- [images/noriben_logo.png](images/noriben_logo.png)

</details>



## Purpose and Scope

The Automated Sandbox System is Noriben's orchestration layer that manages virtual machine lifecycles and automates malware analysis workflows. This system enables hands-free processing of malware samples by controlling hypervisors, managing snapshots, transferring files between host and guest, executing analysis tasks, and retrieving results.

For information about the core analysis engine that runs within the guest VM, see [Core Analysis Engine](#3). For details about specific automation scripts, see [NoribenSandbox.py](#5.1), [VM Lifecycle Management](#5.2), [Hypervisor Support](#5.3), and [Platform-Specific Scripts](#5.4).

---

## Architecture Overview

The automation layer sits between the host operating system and the guest VM, providing an abstraction layer over hypervisor-specific commands. The primary automation script is `NoribenSandbox.py`, which supports both VMware and VirtualBox across multiple host platforms.

```mermaid
graph TB
    subgraph "Host System"
        CLI["Command Line Interface<br/>argparse arguments"]
        CONFIG["Configuration<br/>read_config()"]
        MAIN["main()<br/>Entry Point"]
        RUN_FILE["run_file()<br/>Core Execution Logic"]
        EXECUTE["execute()<br/>Command Wrapper"]
        POSTEXEC["run_postexec_script()<br/>Post-Processing"]
        MAGIC["get_magic()<br/>File Type Detection"]
    end
    
    subgraph "Hypervisor Layer"
        VMRUN["vmrun CLI<br/>VMware Interface"]
        VBOX["VBoxManage CLI<br/>VirtualBox Interface"]
    end
    
    subgraph "Guest VM"
        NORIBEN["Noriben.py<br/>Analysis Engine"]
        PROCMON["Procmon.exe<br/>System Monitor"]
        MALWARE["Malware Sample<br/>Target Executable"]
        ZIP["7za.exe<br/>Report Archiver"]
    end
    
    CLI --> MAIN
    CONFIG --> MAIN
    MAIN --> RUN_FILE
    RUN_FILE --> MAGIC
    RUN_FILE --> EXECUTE
    EXECUTE --> VMRUN
    EXECUTE --> VBOX
    VMRUN --> NORIBEN
    VBOX --> NORIBEN
    RUN_FILE --> POSTEXEC
    POSTEXEC --> EXECUTE
    NORIBEN --> PROCMON
    NORIBEN --> MALWARE
    NORIBEN --> ZIP
```

**Sources:** [NoribenSandbox.py:576-768](), [NoribenSandbox.py:160-443](), [NoribenSandbox.py:110-124]()

---

## Core Components and Data Flow

The automation system consists of several key components that work together to orchestrate the analysis workflow:

| Component | File/Function | Purpose |
|-----------|---------------|---------|
| Entry Point | `main()` | Parses arguments, loads configuration, initiates execution |
| Configuration Parser | `read_config()` | Loads settings from `Noriben.config` |
| File Type Detector | `get_magic()` | Identifies file type using python-magic library |
| Execution Engine | `run_file()` | Orchestrates VM operations and analysis |
| Command Executor | `execute()` | Wraps subprocess calls with debugging and error handling |
| Post-Execution Handler | `run_postexec_script()` | Processes post-analysis automation scripts |
| File Collector | `copy_file_to_zip()` | Adds files from guest to result archive |
| Error Mapper | `get_error()` | Translates error codes to descriptions |

**Sources:** [NoribenSandbox.py:576-768](), [NoribenSandbox.py:127-158](), [NoribenSandbox.py:446-469](), [NoribenSandbox.py:160-443](), [NoribenSandbox.py:110-124](), [NoribenSandbox.py:472-533](), [NoribenSandbox.py:534-573](), [NoribenSandbox.py:72-83]()

---

## Execution Workflow

The automation system follows a deterministic workflow for each malware sample. This sequence ensures consistent, reproducible analysis results:

```mermaid
sequenceDiagram
    participant User as User/Host Script
    participant Main as main()
    participant Config as read_config()
    participant Magic as get_magic()
    participant RunFile as run_file()
    participant Execute as execute()
    participant Hypervisor as vmrun/VBoxManage
    participant Guest as Guest VM
    participant PostExec as run_postexec_script()
    
    User->>Main: Launch with arguments
    Main->>Config: Load Noriben.config
    Config-->>Main: Configuration dict
    
    alt Single File Mode
        Main->>Magic: Determine file type
        Magic-->>Main: Magic signature
        Main->>RunFile: Process sample
    else Directory Mode
        loop For each file in directory
            Main->>Magic: Determine file type
            Magic-->>Main: Magic signature
            Main->>RunFile: Process sample
        end
    end
    
    activate RunFile
    
    alt --norevert not specified
        RunFile->>Execute: revertToSnapshot command
        Execute->>Hypervisor: Revert VM
        Hypervisor->>Guest: Restore snapshot
    end
    
    RunFile->>Execute: start VM command
    Execute->>Hypervisor: Power on VM
    Hypervisor->>Guest: Boot guest OS
    
    RunFile->>Execute: copyFileFromHostToGuest
    Execute->>Hypervisor: Transfer malware
    Hypervisor->>Guest: Write to guest_malware_path
    
    opt --update flag
        RunFile->>Execute: Copy Noriben.py
        Execute->>Hypervisor: Transfer script
        Hypervisor->>Guest: Update analysis files
    end
    
    opt --raw flag
        RunFile->>Execute: Delete Procmon filter
        Execute->>Hypervisor: Remove PMC file
    end
    
    RunFile->>Execute: runProgramInGuest Noriben.py
    Execute->>Hypervisor: Execute in guest
    Hypervisor->>Guest: Run Noriben + malware
    Note over Guest: Analysis runs for<br/>timeout_seconds
    Guest-->>Hypervisor: Analysis complete
    
    opt --post script
        RunFile->>PostExec: Execute postexec.txt
        loop For each script command
            PostExec->>Execute: exec/collect/sleep
            Execute->>Hypervisor: Run command
        end
    end
    
    RunFile->>Execute: Create ZIP archive
    Execute->>Hypervisor: Package results
    Guest-->>Hypervisor: _NoribenReport.zip
    
    RunFile->>Execute: copyFileFromGuestToHost
    Execute->>Hypervisor: Transfer ZIP
    Hypervisor-->>RunFile: ZIP on host
    
    opt --screenshot
        RunFile->>Execute: captureScreen
        Execute->>Hypervisor: Screenshot VM
        Hypervisor-->>RunFile: PNG file
    end
    
    opt --shutdown or --suspend
        RunFile->>Execute: stop/suspend VM
        Execute->>Hypervisor: Power off/suspend
    end
    
    deactivate RunFile
    
    RunFile-->>Main: Return code
    Main-->>User: Execution complete
```

**Sources:** [NoribenSandbox.py:576-768](), [NoribenSandbox.py:160-443](), [NoribenSandbox.py:472-533]()

---

## Configuration System

The automation system uses a dual-source configuration approach: default values from `Noriben.config` combined with command-line overrides. Configuration parsing occurs in `read_config()`:

### Configuration Loading Process

```mermaid
flowchart TD
    START["Script Launch"] --> ARGS["Parse Command Line<br/>argparse.parse_args()"]
    ARGS --> CHECK_CONFIG{"--config<br/>specified?"}
    
    CHECK_CONFIG -->|Yes| CHECK_ARG_PATH{"File exists at<br/>args.config?"}
    CHECK_CONFIG -->|No| CHECK_DEFAULT{"Noriben.config<br/>in script_cwd?"}
    
    CHECK_ARG_PATH -->|Yes| READ_ARG["read_config(args.config)"]
    CHECK_ARG_PATH -->|No| CHECK_DEFAULT
    
    CHECK_DEFAULT -->|Yes| READ_DEFAULT["read_config('Noriben.config')"]
    CHECK_DEFAULT -->|No| ERROR["Exit with error 14"]
    
    READ_ARG --> PARSE["ConfigParser.read_file()"]
    READ_DEFAULT --> PARSE
    
    PARSE --> ITERATE["Iterate options in<br/>[Noriben_host] section"]
    ITERATE --> CONVERT{"Value type?"}
    
    CONVERT -->|"'true'/'false'"| BOOL["config[option] = getboolean()"]
    CONVERT -->|Other| STRING["config[option] = get()"]
    
    BOOL --> STORE["Store in global config dict"]
    STRING --> STORE
    
    STORE --> OVERRIDE{"Command line<br/>overrides?"}
    OVERRIDE -->|--timeout| SET_TIMEOUT["config['timeout_seconds'] = args.timeout"]
    OVERRIDE -->|--vmx| SET_VMX["config['vmx'] = args.vmx"]
    OVERRIDE -->|--snapshot| SET_SNAP["config['vm_snapshot'] = args.snapshot"]
    OVERRIDE -->|None| VALIDATE
    
    SET_TIMEOUT --> VALIDATE["Validation Checks"]
    SET_VMX --> VALIDATE
    SET_SNAP --> VALIDATE
    
    VALIDATE --> READY["Configuration Ready"]
```

### Key Configuration Parameters

| Parameter | Type | Purpose | Override |
|-----------|------|---------|----------|
| `vmrun` | Path | VMware vmrun executable location | N/A |
| `vboxmanage` | Path | VirtualBox VBoxManage executable | N/A |
| `vmx` | Path | VMware .vmx file location | `--vmx` |
| `vbox_uuid` | String | VirtualBox VM UUID | N/A |
| `vm_snapshot` | String | Snapshot name to revert to | `--snapshot` |
| `vm_user` | String | Guest OS username | N/A |
| `vm_pass` | String | Guest OS password (required) | N/A |
| `timeout_seconds` | Integer | Analysis duration | `--timeout` |
| `guest_noriben_path` | Path | Noriben.py location in guest | N/A |
| `guest_malware_path` | Path | Malware staging directory | N/A |
| `guest_log_path` | Path | Output directory in guest | N/A |
| `guest_temp_zip` | Path | ZIP archive path in guest | N/A |
| `guest_python_path` | Path | Python interpreter in guest | N/A |
| `guest_zip_path` | Path | 7za.exe location in guest | N/A |
| `report_path_structure` | String | Host output path template | N/A |
| `debug` | Boolean | Enable verbose output | `--debug` |
| `error_tolerance` | Integer | Max errors before abort | N/A |

**Sources:** [NoribenSandbox.py:127-158](), [NoribenSandbox.py:632-695]()

---

## Hypervisor Integration

The automation system abstracts hypervisor-specific commands through conditional logic based on the `vm_hypervisor` global variable. This variable is set to either `'vmw'` (VMware) or `'vbox'` (VirtualBox).

### Hypervisor Command Mapping

```mermaid
graph LR
    subgraph "High-Level Operations"
        REVERT["Revert to Snapshot"]
        START["Start VM"]
        STOP["Stop VM"]
        SUSPEND["Suspend VM"]
        COPY_TO["Copy to Guest"]
        COPY_FROM["Copy from Guest"]
        EXEC["Execute in Guest"]
        CAPTURE["Capture Screen"]
    end
    
    subgraph "VMware Commands"
        VMW_REVERT["vmrun revertToSnapshot"]
        VMW_START["vmrun start"]
        VMW_STOP["vmrun stop"]
        VMW_SUSPEND["vmrun suspend"]
        VMW_COPY_TO["vmrun copyFileFromHostToGuest"]
        VMW_COPY_FROM["vmrun copyFileFromGuestToHost"]
        VMW_EXEC["vmrun runProgramInGuest"]
        VMW_CAPTURE["vmrun captureScreen"]
    end
    
    subgraph "VirtualBox Commands"
        VBOX_REVERT["VBoxManage snapshot restore"]
        VBOX_POWEROFF["VBoxManage controlvm poweroff"]
        VBOX_START["VBoxManage startvm"]
        VBOX_COPY_TO["VBoxManage guestcontrol copyto"]
        VBOX_COPY_FROM["VBoxManage guestcontrol copyfrom"]
        VBOX_EXEC["VBoxManage guestcontrol start"]
    end
    
    REVERT -.->|vm_hypervisor='vmw'| VMW_REVERT
    REVERT -.->|vm_hypervisor='vbox'| VBOX_POWEROFF
    REVERT -.->|vm_hypervisor='vbox'| VBOX_REVERT
    
    START -.->|vm_hypervisor='vmw'| VMW_START
    START -.->|vm_hypervisor='vbox'| VBOX_START
    
    STOP -.->|vm_hypervisor='vmw'| VMW_STOP
    
    SUSPEND -.->|vm_hypervisor='vmw'| VMW_SUSPEND
    
    COPY_TO -.->|vm_hypervisor='vmw'| VMW_COPY_TO
    COPY_TO -.->|vm_hypervisor='vbox'| VBOX_COPY_TO
    
    COPY_FROM -.->|vm_hypervisor='vmw'| VMW_COPY_FROM
    COPY_FROM -.->|vm_hypervisor='vbox'| VBOX_COPY_FROM
    
    EXEC -.->|vm_hypervisor='vmw'| VMW_EXEC
    EXEC -.->|vm_hypervisor='vbox'| VBOX_EXEC
    
    CAPTURE -.->|vm_hypervisor='vmw'| VMW_CAPTURE
```

### VMware Implementation Details

VMware operations use the `vmrun` command-line utility with the `-T ws` (Workstation) product type. Guest operations require `-gu` (guest username) and `-gp` (guest password) authentication:

**Snapshot Revert:**
```
vmrun -T ws revertToSnapshot <vmx_path> <snapshot_name>
```
[NoribenSandbox.py:207-210]()

**Start VM:**
```
vmrun -T ws start <vmx_path>
```
[NoribenSandbox.py:234]()

**Copy File to Guest:**
```
vmrun -gu <user> -gp <pass> copyFileFromHostToGuest <vmx_path> <host_file> <guest_file>
```
[NoribenSandbox.py:251-253]()

**Execute Program in Guest:**
```
vmrun -T ws -gu <user> -gp <pass> runProgramInGuest <vmx_path> [-activeWindow] -interactive <program> <args>
```
[NoribenSandbox.py:365-369]()

### VirtualBox Implementation Details

VirtualBox operations use the `VBoxManage` command-line utility, addressing VMs by UUID. Guest operations use `guestcontrol` with `--username` and `--password` flags:

**Snapshot Revert (Two Steps):**
```
VBoxManage controlvm <uuid> poweroff
VBoxManage snapshot <uuid> restore <snapshot_name>
```
[NoribenSandbox.py:217-226]()

**Start VM:**
```
VBoxManage startvm <uuid>
```
[NoribenSandbox.py:236]()

**Copy File to Guest:**
```
VBoxManage guestcontrol <uuid> copyto --username <user> --password <pass> <host_file> <guest_file>
```
[NoribenSandbox.py:255-257]()

**Execute Program in Guest:**
```
VBoxManage guestcontrol <uuid> start --username <user> --password <pass> --exe <program> -- <args>
```
[NoribenSandbox.py:371-376]()

**Sources:** [NoribenSandbox.py:206-230](), [NoribenSandbox.py:233-247](), [NoribenSandbox.py:250-263](), [NoribenSandbox.py:359-389]()

---

## Batch Processing and Directory Mode

The automation system supports processing multiple malware samples through directory mode (`--dir`). This mode iterates over files in a specified directory, optionally recursing into subdirectories (`--recursive`).

### Directory Processing Flow

```mermaid
flowchart TD
    START["--dir specified"] --> EXISTS{"Directory<br/>exists?"}
    EXISTS -->|No| ERROR["Print error, exit"]
    EXISTS -->|Yes| START_TIMER["exec_time = time.time()"]
    
    START_TIMER --> BUILD_LIST["files = []"]
    BUILD_LIST --> GLOB["glob.iglob(args.dir)"]
    
    GLOB --> WALK["os.walk(result)"]
    WALK --> ITERATE["For each filename"]
    
    ITERATE --> CHECK_IGNORE{"--ignore<br/>keywords?"}
    CHECK_IGNORE -->|Yes| MATCH{"Keyword in<br/>path/name?"}
    CHECK_IGNORE -->|No| ADD_FILE
    
    MATCH -->|Yes| SKIP["Skip file"]
    MATCH -->|No| ADD_FILE["files.append(path)"]
    
    ADD_FILE --> CHECK_RECURSIVE{"--recursive<br/>flag?"}
    CHECK_RECURSIVE -->|No| BREAK["break (stop at current dir)"]
    CHECK_RECURSIVE -->|Yes| CONTINUE["Continue to subdirs"]
    
    SKIP --> CHECK_RECURSIVE
    BREAK --> PROCESS_LIST
    CONTINUE --> MORE{"More<br/>files?"}
    MORE -->|Yes| ITERATE
    MORE -->|No| PROCESS_LIST
    
    PROCESS_LIST --> LOOP["For each file in files"]
    LOOP --> CHECK_ERRORS{"error_count >=<br/>error_tolerance?"}
    CHECK_ERRORS -->|Yes| ABORT["Exit with code 100"]
    CHECK_ERRORS -->|No| CHECK_SKIP
    
    CHECK_SKIP{"--skip and<br/>report exists?"}
    CHECK_SKIP -->|Yes| SKIP_FILE["Print 'already performed'"]
    CHECK_SKIP -->|No| GET_MAGIC["get_magic(filename)"]
    
    GET_MAGIC --> CHECK_TYPE{"PE32 and<br/>not DLL?"}
    CHECK_TYPE -->|No| SKIP_TYPE["Print 'skipped as not EXE'"]
    CHECK_TYPE -->|Yes| RUN["run_file(filename)"]
    
    SKIP_FILE --> NEXT
    SKIP_TYPE --> NEXT
    RUN --> NEXT{"More files?"}
    NEXT -->|Yes| LOOP
    NEXT -->|No| CALC_TIME
    
    CALC_TIME["exec_time_diff = time.time() - exec_time"]
    CALC_TIME --> DONE["Print total execution time"]
```

### Directory Mode Options

| Flag | Purpose | Implementation |
|------|---------|----------------|
| `--dir <path>` | Specify directory to process | `args.dir` drives execution mode [NoribenSandbox.py:713-764]() |
| `--recursive` | Process subdirectories | Controls `os.walk()` break condition [NoribenSandbox.py:737-738]() |
| `--skip` | Skip files with existing reports | Checks for `*_NoribenReport.zip` [NoribenSandbox.py:746-748]() |
| `--ignore <terms>` | Exclude files/folders by keyword | Comma-delimited exclusion list [NoribenSandbox.py:727-733]() |

### File Type Filtering

Directory mode automatically filters files using the `python-magic` library. Only files matching PE32 executables (excluding DLLs) are processed by default:

```python
if magic_result and magic_result.startswith('PE32') and 'DLL' not in magic_result:
    run_file(args, magic_result, filename)
```
[NoribenSandbox.py:752-755]()

DOS batch files are also supported when explicitly specified as a single file [NoribenSandbox.py:186-189]().

**Sources:** [NoribenSandbox.py:713-764](), [NoribenSandbox.py:446-469](), [NoribenSandbox.py:751-758]()

---

## Error Handling and Tolerance

The automation system implements a comprehensive error handling mechanism with predefined error codes, soft error counting, and configurable tolerance thresholds.

### Error Code Dictionary

The `noriben_errors` dictionary maps error codes to descriptions:

```python
noriben_errors = {
    1: 'PML file was not found',
    2: 'Unable to find procmon.exe',
    3: 'Unable to create output directory',
    4: 'Windows is refusing execution based upon permissions',
    5: 'Could not create CSV',
    6: 'Could not find malware file',
    7: 'Error creating CSV',
    8: 'Error creating PML',
    9: 'Unknown error',
    10: 'Invalid arguments given',
    11: 'Missing Python module',
    12: 'Error in host module configuration',
    13: 'Required file not found',
    14: 'Configuration issue',
    50: 'General error'
}
```
[NoribenSandbox.py:46-62]()

### Error Tolerance Mechanism

The `error_count` global variable tracks cumulative errors during batch processing. When `error_count` exceeds the `error_tolerance` configuration value, execution terminates:

```mermaid
stateDiagram-v2
    [*] --> Normal: error_count = 0
    
    Normal --> ErrorOccurred: Operation fails
    ErrorOccurred --> IncrementCount: error_count += 1
    IncrementCount --> CheckThreshold: Compare to error_tolerance
    
    CheckThreshold --> Normal: error_count < error_tolerance
    CheckThreshold --> AbortExecution: error_count >= error_tolerance
    
    AbortExecution --> [*]: Exit with code 100
```

**Soft Error Handling:** Non-critical errors increment `error_count` but allow execution to continue:

- Failed screenshot capture [NoribenSandbox.py:417-421]()
- Missing Procmon filter file [NoribenSandbox.py:352-356]()
- Failed file collection in post-execution [NoribenSandbox.py:553-572]()
- ZIP creation failures [NoribenSandbox.py:399-401]()

**Hard Error Handling:** Critical errors cause immediate exit:

- Configuration file not found: exit code 14 [NoribenSandbox.py:641-642]()
- Invalid arguments: exit code 13 [NoribenSandbox.py:647-652]()
- Missing vmrun executable: exit code 1 [NoribenSandbox.py:654-656]()
- Missing VM password: exit code 1 [NoribenSandbox.py:666-668]()

**Sources:** [NoribenSandbox.py:46-62](), [NoribenSandbox.py:742-744](), [NoribenSandbox.py:172-247](), [NoribenSandbox.py:386-389]()

---

## Command-Line Interface

The automation system provides extensive command-line options for controlling execution behavior. Argument parsing uses the `argparse` library:

### Core Arguments

| Argument | Type | Default | Purpose |
|----------|------|---------|---------|
| `-f, --file` | String | None | Path to single malware file to analyze |
| `-d, --debug` | Flag | False | Enable verbose command output |
| `-t, --timeout` | Integer | Config value | Override analysis duration in seconds |
| `-x, --dontrun` | Flag | False | Execute Noriben but not the malware sample |
| `-xx, --dontrunanything` | Flag | False | Stage files only, do not execute anything |

### VM Control Arguments

| Argument | Type | Default | Purpose |
|----------|------|---------|---------|
| `--config` | String | 'Noriben.config' | Path to configuration file |
| `--vmx` | String | Config value | Override VMX file path |
| `--snapshot` | String | Config value | Override snapshot name to revert to |
| `--norevert` | Flag | False | Skip snapshot revert step |
| `--shutdown` | Flag | False | Power off VM after execution |
| `--suspend` | Flag | False | Suspend VM after execution |
| `--vbox` | Flag | False | Use VirtualBox instead of VMware |

### Processing Arguments

| Argument | Type | Default | Purpose |
|----------|------|---------|---------|
| `--dir` | String | None | Process all executables in directory |
| `--recursive` | Flag | False | Recursively process subdirectories |
| `--skip` | Flag | False | Skip files with existing reports |
| `--ignore` | String | None | Comma-delimited exclusion keywords |
| `--magic` | String | None | Path to magic file database |

### Output Arguments

| Argument | Type | Default | Purpose |
|----------|------|---------|---------|
| `--nolog` | Flag | False | Do not retrieve logs from guest |
| `--screenshot` | Flag | False | Capture desktop screenshot (PNG) |
| `--post` | String | None | Path to post-execution script |

### Special Modes

| Argument | Type | Default | Purpose |
|----------|------|---------|---------|
| `--raw` | Flag | False | Delete Procmon filter for unfiltered capture |
| `--update` | Flag | False | Copy newest Noriben.py to guest before execution |

**Sources:** [NoribenSandbox.py:599-628](), [NoribenSandbox.py:631-695]()

---

## File Operations and Path Handling

The automation system manages file transfers between host and guest environments, constructing paths appropriately for Windows guests regardless of host OS.

### Path Construction Strategy

Guest paths are manually constructed as Windows paths to ensure cross-platform compatibility:

```python
guest_noriben_path_script = '{}\\{}'.format(guest_noriben_path, 'Noriben.py')
guest_noriben_path_config = '{}\\{}'.format(guest_noriben_path, 'Noriben.config')
guest_noriben_path_vt = '{}\\{}'.format(guest_noriben_path, 'virustotal.api')
```
[NoribenSandbox.py:196-198]()

### File Transfer Operations

```mermaid
flowchart LR
    subgraph "Host File System"
        HOST_MALWARE["Malware Sample<br/>User-specified path"]
        HOST_NORIBEN["Noriben.py<br/>host_noriben_path"]
        HOST_CONFIG["Noriben.config<br/>host_noriben_path"]
        HOST_VT["virustotal.api<br/>host_noriben_path"]
        HOST_REPORT["Report Archive<br/>report_path_structure"]
        HOST_SCREENSHOT["Screenshot<br/>host_screenshot_path_structure"]
    end
    
    subgraph "Guest File System"
        GUEST_MALWARE["Malware Copy<br/>guest_malware_path"]
        GUEST_NORIBEN["Noriben.py<br/>guest_noriben_path"]
        GUEST_CONFIG["Noriben.config<br/>guest_noriben_path"]
        GUEST_VT["virustotal.api<br/>guest_noriben_path"]
        GUEST_ZIP["_NoribenReport.zip<br/>guest_temp_zip"]
    end
    
    HOST_MALWARE -->|"copyFileFromHostToGuest<br/>[251-253]()"| GUEST_MALWARE
    HOST_NORIBEN -->|"--update flag<br/>[281-288]()"| GUEST_NORIBEN
    HOST_CONFIG -->|"--update flag<br/>[300-307]()"| GUEST_CONFIG
    HOST_VT -->|"--update flag<br/>[318-325]()"| GUEST_VT
    
    GUEST_ZIP -->|"copyFileFromGuestToHost<br/>[405-410]()"| HOST_REPORT
    GUEST_ZIP -.->|"captureScreen<br/>[414-421]()"| HOST_SCREENSHOT
```

### File Naming and Extension Handling

The system determines target filenames based on magic signatures:

```python
host_malware_name_base = os.path.split(malware_file)[-1].split('.')[0]

if 'DOS batch' in magic_result:
    filename = '{}{}.bat'.format(config['guest_malware_path'], host_malware_name_base)
else:
    filename = '{}{}.exe'.format(config['guest_malware_path'], host_malware_name_base)
```
[NoribenSandbox.py:182-189]()

### Report Archive Structure

The output ZIP file follows a naming convention based on the malware filename:

```
<host_malware_path>/<host_malware_name_base>_NoribenReport.zip
```

This is constructed using `report_path_structure` format string: `'{}\{}_NoribenReport.zip'` [NoribenSandbox.py:403]()

**Sources:** [NoribenSandbox.py:182-198](), [NoribenSandbox.py:251-263](), [NoribenSandbox.py:268-333](), [NoribenSandbox.py:405-410]()

---

## Post-Execution Scripting

The automation system supports extensible post-execution scripts via the `--post` argument. Scripts are plain text files with one command per line, processed by `run_postexec_script()`.

### Supported Commands

```mermaid
flowchart TD
    START["Parse postexec.txt<br/>line by line"] --> CHECK_EMPTY{"Line length<br/><= 1?"}
    CHECK_EMPTY -->|Yes| SKIP_EMPTY["Skip line"]
    CHECK_EMPTY -->|No| CHECK_COMMENT{"Line starts<br/>with '#'?"}
    
    CHECK_COMMENT -->|Yes| SKIP_COMMENT["Skip comment"]
    CHECK_COMMENT -->|No| PARSE_CMD{"Parse command<br/>type"}
    
    PARSE_CMD -->|"collect"| COLLECT["collect <file_path>"]
    PARSE_CMD -->|"sleep"| SLEEP["sleep <seconds>"]
    PARSE_CMD -->|"exec"| EXEC["exec <program> <args>"]
    PARSE_CMD -->|"execwait"| EXECWAIT["execwait <program> <args>"]
    
    COLLECT --> COPY_FILE["copy_file_to_zip()"]
    COPY_FILE --> FILE_EXISTS{"File exists<br/>in guest?"}
    FILE_EXISTS -->|Yes| XCOPY["xcopy to guest_log_path"]
    FILE_EXISTS -->|No| ERROR1["Increment error_count"]
    XCOPY --> ZIP_ADD["Add to guest_temp_zip"]
    
    SLEEP --> PAUSE["time.sleep(seconds)"]
    
    EXEC --> BUILD_CMD["cmd_nowait = '-noWait'"]
    EXECWAIT --> BUILD_CMD2["cmd_nowait = ''"]
    BUILD_CMD --> RUN["execute(cmd_base + cmd_nowait)"]
    BUILD_CMD2 --> RUN
    
    ERROR1 --> NEXT
    ZIP_ADD --> NEXT
    PAUSE --> NEXT
    RUN --> NEXT{"More<br/>lines?"}
    
    SKIP_EMPTY --> NEXT
    SKIP_COMMENT --> NEXT
    
    NEXT -->|Yes| START
    NEXT -->|No| COMPLETE["Script complete"]
```

### Command Details

**collect <file_path>**
- Copies a file from the guest VM into the report ZIP archive
- Uses two-step process: xcopy to `guest_log_path`, then add to ZIP
- Example: `collect C:\Users\User\AppData\Roaming\malware.log`
- Implementation: [NoribenSandbox.py:495-500](), [NoribenSandbox.py:534-573]()

**sleep <seconds>**
- Pauses script execution for specified duration
- Example: `sleep 30`
- Implementation: [NoribenSandbox.py:502-509]()

**exec <program> <args>**
- Executes a program in the guest without waiting for completion
- Uses `-noWait` flag for asynchronous execution
- Example: `exec C:\Windows\System32\ipconfig.exe /all > C:\output.txt`
- Implementation: [NoribenSandbox.py:511-530]()

**execwait <program> <args>**
- Executes a program in the guest and waits for completion
- Blocks until program exits
- Example: `execwait C:\Tools\collector.exe --dump-memory`
- Implementation: [NoribenSandbox.py:511-530]()

### Script Parsing

Commands are parsed using `shlex.split()` with `posix=False` to handle Windows-style paths:

```python
items = shlex.split(line, posix=False)
cmd_type = items[0]      # 'exec' or 'execwait'
cmd_path = items[1]      # Program path
cmd_args = ' '.join(items[2::])  # Arguments
```
[NoribenSandbox.py:513-516]()

**Sources:** [NoribenSandbox.py:472-533](), [NoribenSandbox.py:534-573](), [NoribenSandbox.py:392-393]()

---

## Update Mode and Version Synchronization

The `--update` flag enables automatic synchronization of analysis components from host to guest before execution. This eliminates the need to create new snapshots when Noriben is modified.

### Update Process

```mermaid
flowchart TD
    START["--update flag specified"] --> DETERMINE{"host_noriben_path<br/>in config?"}
    DETERMINE -->|Yes| USE_CONFIG["host_noriben_path = config value"]
    DETERMINE -->|No| USE_SCRIPT["host_noriben_path = sys.argv[0] dir"]
    
    USE_CONFIG --> CHECK_NORIBEN
    USE_SCRIPT --> CHECK_NORIBEN{"Noriben.py<br/>exists?"}
    
    CHECK_NORIBEN -->|Yes| COPY_NORIBEN["copyFileFromHostToGuest<br/>Noriben.py"]
    CHECK_NORIBEN -->|No| ERROR_NORIBEN["Print error<br/>Increment error_count"]
    
    COPY_NORIBEN --> CHECK_CONFIG{"Noriben.config<br/>exists?"}
    CHECK_CONFIG -->|Yes| COPY_CONFIG["copyFileFromHostToGuest<br/>Noriben.config"]
    CHECK_CONFIG -->|No| SKIP_CONFIG["Print notice<br/>Continue"]
    
    COPY_CONFIG --> CHECK_VT
    SKIP_CONFIG --> CHECK_VT{"virustotal.api<br/>exists?"}
    
    CHECK_VT -->|Yes| COPY_VT["copyFileFromHostToGuest<br/>virustotal.api"]
    CHECK_VT -->|No| SKIP_VT["Silent skip<br/>Expected"]
    
    ERROR_NORIBEN --> FAIL["Return with error"]
    COPY_VT --> SUCCESS["Update complete"]
    SKIP_VT --> SUCCESS
```

### Files Updated

| File | Required | Behavior if Missing |
|------|----------|---------------------|
| `Noriben.py` | Yes | Error, increment `error_count`, return [NoribenSandbox.py:293-296]() |
| `Noriben.config` | No | Print notice, continue [NoribenSandbox.py:312-314]() |
| `virustotal.api` | No | Silent skip (expected in most cases) [NoribenSandbox.py:330-333]() |

### Host Path Resolution

```python
if config['host_noriben_path']:
    host_noriben_path = config['host_noriben_path']
else:
    host_noriben_path = sys.argv[0]
host_noriben_path = os.path.dirname(os.path.abspath(host_noriben_path))

host_noriben_path_script = os.path.join(host_noriben_path, 'Noriben.py')
host_noriben_path_config = os.path.join(host_noriben_path, 'Noriben.config')
host_noriben_path_vt     = os.path.join(host_noriben_path, 'virustotal.api')
```
[NoribenSandbox.py:269-277]()

### Guest Path Targets

Files are copied to their configured guest locations:

```python
guest_noriben_path = os.path.expanduser(config['guest_noriben_path'].format(config['vm_user']))
guest_noriben_path_script = '{}\\{}'.format(guest_noriben_path, 'Noriben.py')
guest_noriben_path_config = '{}\\{}'.format(guest_noriben_path, 'Noriben.config')
guest_noriben_path_vt = '{}\\{}'.format(guest_noriben_path, 'virustotal.api')
```
[NoribenSandbox.py:180](), [NoribenSandbox.py:196-198]()

**Sources:** [NoribenSandbox.py:268-333](), [NoribenSandbox.py:609]()

---

## Special Execution Modes

### Raw Capture Mode (`--raw`)

Deletes the Procmon filter configuration file in the guest before analysis, causing Procmon to capture all events with default filters. This is useful for comprehensive data collection when approvelists are too aggressive.

```python
if args.raw:
    procmon_config_path = config['procmon_config_path'].format(config['vm_user'])
    cmd = '"{}" -T ws -gu {} -gp {} deleteFileInGuest {} "{}"'.format(
        config['vmrun'], config['vm_user'], config['vm_pass'], 
        os.path.expanduser(config['vmx']), procmon_config_path)
    return_code = execute(cmd)
```
[NoribenSandbox.py:345-349]()

Errors from this operation are soft errors (filter file may not exist) [NoribenSandbox.py:352-356]().

### Don't Run Modes

**`--dontrun` (Execute Noriben but not malware):**
- Sets `dontrun = True` global variable [NoribenSandbox.py:659]()
- Noriben executes but `--cmd` argument is omitted [NoribenSandbox.py:377-378]()
- Useful for testing Noriben installation in guest
- Filename changes to not include extension [NoribenSandbox.py:184-185]()

**`--dontrunanything` (Stage files only):**
- Copies malware and optional updates to guest
- Exits before any execution [NoribenSandbox.py:337-339]()
- Enables manual takeover for interactive analysis
- Useful for setting up debugging sessions

### No Revert Mode (`--norevert`)

Skips snapshot revert step, starting analysis in the current VM state. Useful when:
- VM is manually prepared for specific execution scenario
- Snapshot doesn't exist or is invalid
- Iterative testing without full resets

```python
if not args.norevert and not config['vm_snapshot'] == 'NO_SNAPSHOT_SPECIFIED':
    # Perform revert operations
```
[NoribenSandbox.py:205]()

### Screenshot Mode (`--screenshot`)

Captures desktop image after execution completes:

```python
if args.screenshot:
    host_screenshot_path = config['host_screenshot_path_structure'].format(
        host_malware_path, host_malware_name_base)
    cmd = '"{}" -gu {} -gp {} captureScreen {} "{}"'.format(
        config['vmrun'], config['vm_user'], config['vm_pass'], 
        config['vmx'], host_screenshot_path)
```
[NoribenSandbox.py:412-415]()

Screenshot failures are soft errors [NoribenSandbox.py:417-421]().

**Note:** Screenshots use VMware-specific `captureScreen` command [NoribenSandbox.py:360-363](). Requires `activeWindow` flag to be disabled.

**Sources:** [NoribenSandbox.py:345-356](), [NoribenSandbox.py:337-339](), [NoribenSandbox.py:604-607](), [NoribenSandbox.py:205](), [NoribenSandbox.py:412-421]()

---

## Platform-Specific Scripts

While `NoribenSandbox.py` is the recommended cross-platform solution, platform-specific shell and batch scripts provide alternatives for Unix and Windows hosts respectively.

### NoribenSandbox.sh (Unix/macOS)

Shell script for VMware automation on Unix-like systems. Supports basic operations:
- VMware Fusion/Workstation integration via `vmrun`
- Snapshot revert and VM power control
- File transfers between host and guest
- Basic error handling

**Limitations:**
- VMware only (no VirtualBox support)
- Reduced command-line flexibility compared to Python version
- No batch processing or directory mode
- No post-execution scripting

### NoribenSandbox.bat (Windows)

Batch script for VMware automation on Windows hosts. Provides:
- VMware Workstation integration via `vmrun.exe`
- Basic VM lifecycle management
- File copy operations
- Command-line execution in guest

**Limitations:**
- VMware only (no VirtualBox support)
- Minimal error handling
- No advanced features (update mode, post-exec scripts, etc.)
- Limited to single-file execution

### Feature Comparison

| Feature | NoribenSandbox.py | NoribenSandbox.sh | NoribenSandbox.bat |
|---------|-------------------|-------------------|---------------------|
| Platform Support | Windows, macOS, Linux | macOS, Linux | Windows |
| VMware Support | ✓ | ✓ | ✓ |
| VirtualBox Support | ✓ | ✗ | ✗ |
| Configuration File | ✓ | Partial | Partial |
| Directory Mode | ✓ | ✗ | ✗ |
| Recursive Processing | ✓ | ✗ | ✗ |
| Update Mode | ✓ | ✗ | ✗ |
| Post-Exec Scripts | ✓ | ✗ | ✗ |
| Screenshot Capture | ✓ | ✗ | ✗ |
| Error Tolerance | ✓ | ✗ | ✗ |
| Magic File Detection | ✓ | ✗ | ✗ |

### Recommendation

The Python script (`NoribenSandbox.py`) is the canonical implementation and should be preferred for all automation tasks. Platform-specific scripts are maintained primarily for legacy compatibility and simple use cases where Python dependencies are unavailable.

**Sources:** [README.md:32](), High-level diagrams (Diagram 6)

---

# Page: NoribenSandbox.py

# NoribenSandbox.py

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NoribenSandbox.py](NoribenSandbox.py)

</details>



## Purpose and Scope

NoribenSandbox.py is the Python-based automation wrapper that orchestrates VM-based malware analysis workflows. It manages the complete lifecycle of automated sandbox execution: reverting VM snapshots, copying malware samples into guest VMs, executing Noriben.py remotely, and retrieving analysis results back to the host system.

This document covers the internal architecture, command-line interface, configuration integration, and execution logic of the automation script. For details on VM lifecycle stages and hypervisor-specific commands, see [VM Lifecycle Management](#5.2). For post-execution scripting capabilities, see [Post-Execution Scripts](#5.5). For platform-specific shell/batch alternatives, see [Platform-Specific Scripts](#5.4).

**Sources**: [NoribenSandbox.py:1-31]()

---

## Architecture Overview

NoribenSandbox.py serves as the control plane for automated malware analysis, sitting between the host system and guest VMs. It abstracts hypervisor-specific commands (vmrun for VMware, VBoxManage for VirtualBox) into a unified workflow.

### System Context

```mermaid
graph TB
    subgraph "Host System"
        CLI["Command-Line<br/>Interface"]
        CONFIG_FILE["Noriben.config"]
        MALWARE_FILE["Malware Sample<br/>(Filesystem)"]
        MAGIC_LIB["python-magic<br/>Library"]
    end
    
    subgraph "NoribenSandbox.py"
        MAIN["main()"]
        READ_CONFIG["read_config()"]
        RUN_FILE["run_file()"]
        EXECUTE["execute()"]
        GET_MAGIC["get_magic()"]
        POST_EXEC["run_postexec_script()"]
        
        MAIN --> READ_CONFIG
        MAIN --> GET_MAGIC
        MAIN --> RUN_FILE
        RUN_FILE --> EXECUTE
        RUN_FILE --> POST_EXEC
    end
    
    subgraph "Hypervisor Control"
        VMRUN["vmrun.exe<br/>(VMware)"]
        VBOXMANAGE["VBoxManage<br/>(VirtualBox)"]
    end
    
    subgraph "Guest VM"
        PYTHON["python.exe"]
        NORIBEN["Noriben.py"]
        PROCMON["Procmon.exe"]
        PYTHON --> NORIBEN
        NORIBEN --> PROCMON
    end
    
    subgraph "Output"
        ZIP["_NoribenReport.zip"]
        SCREENSHOT["_screenshot.png"]
    end
    
    CLI --> MAIN
    CONFIG_FILE --> READ_CONFIG
    MALWARE_FILE --> GET_MAGIC
    MAGIC_LIB --> GET_MAGIC
    
    EXECUTE --> VMRUN
    EXECUTE --> VBOXMANAGE
    
    VMRUN --> PYTHON
    VBOXMANAGE --> PYTHON
    
    PYTHON --> ZIP
    EXECUTE --> SCREENSHOT
    
    style MAIN fill:#f9f9f9
    style RUN_FILE fill:#f9f9f9
    style EXECUTE fill:#f9f9f9
```

**Sources**: [NoribenSandbox.py:576-768]()

---

## Command-Line Interface

NoribenSandbox.py provides extensive command-line options for controlling analysis behavior, VM management, and output handling.

### Argument Categories

| Category | Arguments | Description |
|----------|-----------|-------------|
| **Input** | `--file`, `--dir` | Specify single file or directory for batch analysis |
| **VM Control** | `--norevert`, `--snapshot`, `--vmx`, `--vbox` | Control VM snapshot and hypervisor selection |
| **Execution** | `--timeout`, `--dontrun`, `--dontrunanything` | Control malware execution behavior |
| **Processing** | `--raw`, `--update`, `--post` | Modify capture filters, update scripts, run post-exec |
| **Batch Mode** | `--recursive`, `--skip`, `--ignore` | Directory traversal and filtering options |
| **Output** | `--nolog`, `--screenshot`, `--shutdown`, `--suspend` | Control result retrieval and VM state |
| **Configuration** | `--config`, `--magic` | Specify configuration and magic database files |
| **Debugging** | `--debug` | Enable verbose command output |

### Key Arguments Detail

**File Selection**:
- `--file FILENAME`: Execute a single malware sample [NoribenSandbox.py:600]()
- `--dir DIRECTORY`: Process all executables in a directory [NoribenSandbox.py:611]()
- `--recursive`: Recursively traverse subdirectories [NoribenSandbox.py:612]()

**VM Management**:
- `--norevert`: Skip snapshot revert (use existing VM state) [NoribenSandbox.py:618]()
- `--snapshot NAME`: Override config snapshot setting [NoribenSandbox.py:620]()
- `--vmx PATH`: Override VMX file path [NoribenSandbox.py:621]()
- `--vbox`: Use VirtualBox instead of VMware [NoribenSandbox.py:625]()

**Execution Control**:
- `--timeout SECONDS`: Override default execution timeout [NoribenSandbox.py:603]()
- `--dontrun`: Run Noriben but don't execute the sample [NoribenSandbox.py:604]()
- `--dontrunanything`: Copy files to VM and stop (manual analysis) [NoribenSandbox.py:606]()
- `--raw`: Remove Procmon filters for unfiltered capture [NoribenSandbox.py:608]()
- `--update`: Copy latest Noriben.py/config to guest [NoribenSandbox.py:609]()

**Post-Processing**:
- `--post SCRIPT`: Execute post-execution script [NoribenSandbox.py:619]()
- `--screenshot`: Capture desktop screenshot after execution [NoribenSandbox.py:626-627]()
- `--shutdown`: Power down VM after execution [NoribenSandbox.py:623]()
- `--suspend`: Suspend VM after execution [NoribenSandbox.py:624]()

**Batch Processing**:
- `--skip`: Skip files with existing `_NoribenReport.zip` [NoribenSandbox.py:613]()
- `--ignore TERMS`: Exclude files/folders containing comma-delimited terms [NoribenSandbox.py:622]()

**Sources**: [NoribenSandbox.py:599-628]()

---

## Configuration Integration

NoribenSandbox.py relies on `Noriben.config` for default settings, which can be overridden by command-line arguments. Configuration is loaded from the `Noriben_host` section.

### Configuration Loading Process

```mermaid
flowchart TD
    START["main() entry"]
    PARSE_ARGS["Parse command-line<br/>arguments"]
    CHECK_CONFIG{"--config<br/>specified?"}
    DEFAULT_PATH["Use default:<br/>Noriben.config"]
    CUSTOM_PATH["Use custom path"]
    
    EXISTS1{"File exists?"}
    EXISTS2{"File exists?"}
    
    READ["read_config()<br/>Parse INI file"]
    CONFIG_DICT["Global config{}<br/>dictionary"]
    
    OVERRIDE["Override with<br/>CLI arguments"]
    
    VALIDATE{"Validate<br/>required<br/>settings"}
    
    ERROR["Print error<br/>sys.exit(14)"]
    CONTINUE["Continue execution"]
    
    START --> PARSE_ARGS
    PARSE_ARGS --> CHECK_CONFIG
    
    CHECK_CONFIG -->|No| DEFAULT_PATH
    CHECK_CONFIG -->|Yes| CUSTOM_PATH
    
    DEFAULT_PATH --> EXISTS1
    CUSTOM_PATH --> EXISTS2
    
    EXISTS1 -->|Yes| READ
    EXISTS1 -->|No| ERROR
    EXISTS2 -->|Yes| READ
    EXISTS2 -->|No| ERROR
    
    READ --> CONFIG_DICT
    CONFIG_DICT --> OVERRIDE
    
    OVERRIDE --> VALIDATE
    VALIDATE -->|Invalid| ERROR
    VALIDATE -->|Valid| CONTINUE
```

### Configuration Variables Used

The script accesses these configuration keys from the global `config` dictionary:

| Key | Usage Location | Purpose |
|-----|----------------|---------|
| `vmrun` | [NoribenSandbox.py:654-656]() | Path to vmrun executable |
| `vboxmanage` | [NoribenSandbox.py:217]() | Path to VBoxManage executable |
| `vmx` | [NoribenSandbox.py:208]() | Path to VMX file (VMware) |
| `vbox_uuid` | [NoribenSandbox.py:217]() | VirtualBox VM UUID |
| `vm_snapshot` | [NoribenSandbox.py:205]() | Snapshot name to revert to |
| `vm_user`, `vm_pass` | [NoribenSandbox.py:251]() | Guest VM credentials |
| `guest_noriben_path` | [NoribenSandbox.py:180]() | Noriben.py location in guest |
| `guest_malware_path` | [NoribenSandbox.py:184]() | Malware staging directory in guest |
| `guest_python_path` | [NoribenSandbox.py:367]() | Python interpreter path in guest |
| `guest_log_path` | [NoribenSandbox.py:369]() | Output directory in guest |
| `guest_zip_path` | [NoribenSandbox.py:396]() | zip.exe path in guest |
| `guest_temp_zip` | [NoribenSandbox.py:396]() | Temporary ZIP file path in guest |
| `timeout_seconds` | [NoribenSandbox.py:369]() | Malware execution timeout |
| `error_tolerance` | [NoribenSandbox.py:742]() | Max errors before batch abort |
| `report_path_structure` | [NoribenSandbox.py:403]() | Host output path template |
| `procmon_config_path` | [NoribenSandbox.py:346]() | Procmon filter file path |

**Sources**: [NoribenSandbox.py:127-158](), [NoribenSandbox.py:631-695]()

---

## Execution Flow

The `run_file()` function orchestrates the complete execution workflow for a single malware sample.

### Complete Execution Sequence

```mermaid
sequenceDiagram
    participant Main as main()
    participant RF as run_file()
    participant EXE as execute()
    participant HV as Hypervisor<br/>(vmrun/VBoxManage)
    participant VM as Guest VM
    participant NB as Noriben.py
    
    Main->>RF: Call with args, magic_result, malware_file
    
    opt Revert VM
        RF->>EXE: revertToSnapshot command
        EXE->>HV: Execute revert
        HV->>VM: Restore snapshot
        HV-->>EXE: Return code
        EXE-->>RF: Return code
    end
    
    RF->>EXE: Start VM command
    EXE->>HV: startvm / start
    HV->>VM: Power on
    HV-->>EXE: Return code
    EXE-->>RF: Return code
    
    RF->>EXE: copyFileFromHostToGuest
    EXE->>HV: Copy malware
    HV->>VM: Transfer file
    HV-->>EXE: Return code
    EXE-->>RF: Return code
    
    opt Update Noriben
        RF->>EXE: Copy Noriben.py
        EXE->>HV: Transfer
        HV->>VM: Write file
        RF->>EXE: Copy Noriben.config
        EXE->>HV: Transfer
        HV->>VM: Write file
        RF->>EXE: Copy virustotal.api
        EXE->>HV: Transfer
        HV->>VM: Write file
    end
    
    opt Raw mode
        RF->>EXE: deleteFileInGuest (PMC)
        EXE->>HV: Delete filter
        HV->>VM: Remove file
    end
    
    RF->>EXE: runProgramInGuest (Noriben)
    EXE->>HV: Execute command
    HV->>VM: Launch Python
    VM->>NB: python Noriben.py --cmd malware.exe
    Note over NB,VM: Analysis runs for timeout_seconds
    NB-->>VM: Generate reports
    VM-->>HV: Execution complete
    HV-->>EXE: Return code
    EXE-->>RF: Return code
    
    opt Post-Execution Script
        RF->>RF: run_postexec_script()
        Note over RF: Execute collect/exec/sleep commands
    end
    
    RF->>EXE: Zip results
    EXE->>HV: zip.exe command
    HV->>VM: Create archive
    VM-->>HV: ZIP created
    HV-->>EXE: Return code
    EXE-->>RF: Return code
    
    RF->>EXE: copyFileFromGuestToHost
    EXE->>HV: Copy ZIP
    HV->>VM: Read file
    VM-->>HV: ZIP data
    HV-->>Main: ZIP saved to host
    
    opt Screenshot
        RF->>EXE: captureScreen
        EXE->>HV: Capture command
        HV-->>RF: PNG saved
    end
    
    opt Shutdown/Suspend
        RF->>EXE: stop/suspend
        EXE->>HV: Power control
        HV->>VM: Change state
    end
    
    RF-->>Main: Return code 0
```

**Sources**: [NoribenSandbox.py:160-443]()

---

## Hypervisor Abstraction

NoribenSandbox.py supports both VMware (via `vmrun`) and VirtualBox (via `VBoxManage`) through conditional command construction based on the `vm_hypervisor` global variable.

### Command Mapping

The script abstracts hypervisor operations by building different command strings based on `vm_hypervisor` value:

```mermaid
graph LR
    subgraph "Operation Types"
        REVERT["Revert Snapshot"]
        START["Start VM"]
        COPY_TO["Copy to Guest"]
        COPY_FROM["Copy from Guest"]
        EXEC["Run Program"]
        FILE_EXISTS["Check File"]
        STOP["Stop VM"]
    end
    
    subgraph "VMware (vmrun)"
        VMW_REVERT["vmrun revertToSnapshot"]
        VMW_START["vmrun start"]
        VMW_COPY_TO["vmrun copyFileFromHostToGuest"]
        VMW_COPY_FROM["vmrun copyFileFromGuestToHost"]
        VMW_EXEC["vmrun runProgramInGuest"]
        VMW_EXISTS["vmrun fileExistsInGuest"]
        VMW_STOP["vmrun stop"]
    end
    
    subgraph "VirtualBox (VBoxManage)"
        VBOX_REVERT["VBoxManage snapshot restore"]
        VBOX_START["VBoxManage startvm"]
        VBOX_COPY_TO["VBoxManage guestcontrol copyto"]
        VBOX_COPY_FROM["VBoxManage guestcontrol copyfrom"]
        VBOX_EXEC["VBoxManage guestcontrol start"]
        VBOX_EXISTS["Not implemented"]
        VBOX_STOP["VBoxManage controlvm poweroff"]
    end
    
    REVERT --> VMW_REVERT
    REVERT --> VBOX_REVERT
    START --> VMW_START
    START --> VBOX_START
    COPY_TO --> VMW_COPY_TO
    COPY_TO --> VBOX_COPY_TO
    COPY_FROM --> VMW_COPY_FROM
    COPY_FROM --> VBOX_COPY_FROM
    EXEC --> VMW_EXEC
    EXEC --> VBOX_EXEC
    FILE_EXISTS --> VMW_EXISTS
    FILE_EXISTS --> VBOX_EXISTS
    STOP --> VMW_STOP
    STOP --> VBOX_STOP
```

### VMware Command Construction

Example of conditional VMware commands in [NoribenSandbox.py:206-213]():

```
if vm_hypervisor == 'vmw':
    cmd = '"{}" -T ws revertToSnapshot {} "{}"'.format(
        config['vmrun'],
        os.path.expanduser(config['vmx']),
        os.path.expanduser(config['vm_snapshot'])
    )
```

Key VMware command patterns:
- VM identification: Uses VMX file path (`config['vmx']`)
- Workspace type: Always uses `-T ws` for workstation
- Guest authentication: `-gu {} -gp {}` for username/password
- Interactive execution: `-interactive` flag for GUI programs

**Sources**: [NoribenSandbox.py:206-213](), [NoribenSandbox.py:233-234](), [NoribenSandbox.py:250-253](), [NoribenSandbox.py:280-283](), [NoribenSandbox.py:359-369](), [NoribenSandbox.py:405-410]()

### VirtualBox Command Construction

Example of conditional VirtualBox commands in [NoribenSandbox.py:215-230]():

```
elif vm_hypervisor == 'vbox':
    cmd = '"{}" controlvm {} poweroff'.format(
        config['vboxmanage'], 
        config['vbox_uuid']
    )
```

Key VirtualBox command patterns:
- VM identification: Uses UUID (`config['vbox_uuid']`)
- Guest authentication: `--username {} --password {}`
- Subcommands: `controlvm`, `snapshot`, `startvm`, `guestcontrol`
- Poweroff before snapshot: Required step [NoribenSandbox.py:217-224]()

**Sources**: [NoribenSandbox.py:215-230](), [NoribenSandbox.py:235-236](), [NoribenSandbox.py:254-257](), [NoribenSandbox.py:284-288](), [NoribenSandbox.py:370-376]()

### Hypervisor Selection

The `vm_hypervisor` global is set based on the `--vbox` flag in [NoribenSandbox.py:661-664]():

```python
if args.vbox:
    vm_hypervisor = 'vbox'
else:
    vm_hypervisor = 'vmw'
```

All command construction logic checks this variable: [NoribenSandbox.py:175-177]()

**Sources**: [NoribenSandbox.py:661-664](), [NoribenSandbox.py:175-177]()

---

## File Processing Modes

NoribenSandbox.py supports three execution modes: single file, directory batch processing, and recursive directory traversal.

### Processing Decision Flow

```mermaid
flowchart TD
    START["Command-line parsing"]
    
    CHECK_FILE{"--file<br/>specified?"}
    CHECK_DIR{"--dir<br/>specified?"}
    
    SINGLE["Single File Mode"]
    BATCH["Directory Batch Mode"]
    ERROR["Error: No input<br/>sys.exit(13)"]
    
    FILE_EXISTS{"File exists?"}
    DIR_EXISTS{"Directory exists?"}
    
    GET_MAGIC_SINGLE["get_magic(file)"]
    MAGIC_CHECK{"Magic is PE32<br/>executable?"}
    
    SET_DONTRUN["Set dontrun=True"]
    EXECUTE_SINGLE["run_file(file)"]
    
    GLOB["glob.iglob(dir)"]
    WALK["os.walk(result)"]
    RECURSIVE{"--recursive?"}
    BREAK["Break after<br/>first level"]
    CONTINUE_WALK["Continue to<br/>subdirectories"]
    
    BUILD_LIST["Build file list"]
    FILTER_IGNORE["Apply --ignore filter"]
    
    LOOP_START["For each file in list"]
    ERROR_CHECK{"error_count >=<br/>error_tolerance?"}
    EXIT_ERROR["sys.exit(100)"]
    
    SKIP_CHECK{"--skip and<br/>ZIP exists?"}
    SKIP_FILE["Skip file"]
    
    GET_MAGIC_BATCH["get_magic(file)"]
    MAGIC_BATCH{"PE32 executable<br/>and not DLL?"}
    SKIP_NON_EXE["Skip file"]
    EXECUTE_BATCH["run_file(file)"]
    
    LOOP_NEXT["Next file"]
    DONE["Execution complete"]
    
    START --> CHECK_FILE
    CHECK_FILE -->|Yes| SINGLE
    CHECK_FILE -->|No| CHECK_DIR
    CHECK_DIR -->|Yes| BATCH
    CHECK_DIR -->|No| ERROR
    
    SINGLE --> FILE_EXISTS
    FILE_EXISTS -->|No| ERROR
    FILE_EXISTS -->|Yes| GET_MAGIC_SINGLE
    GET_MAGIC_SINGLE --> MAGIC_CHECK
    MAGIC_CHECK -->|No| SET_DONTRUN
    MAGIC_CHECK -->|Yes| EXECUTE_SINGLE
    SET_DONTRUN --> EXECUTE_SINGLE
    EXECUTE_SINGLE --> DONE
    
    BATCH --> DIR_EXISTS
    DIR_EXISTS -->|No| ERROR
    DIR_EXISTS -->|Yes| GLOB
    GLOB --> WALK
    WALK --> RECURSIVE
    RECURSIVE -->|No| BREAK
    RECURSIVE -->|Yes| CONTINUE_WALK
    BREAK --> BUILD_LIST
    CONTINUE_WALK --> BUILD_LIST
    
    BUILD_LIST --> FILTER_IGNORE
    FILTER_IGNORE --> LOOP_START
    
    LOOP_START --> ERROR_CHECK
    ERROR_CHECK -->|Yes| EXIT_ERROR
    ERROR_CHECK -->|No| SKIP_CHECK
    
    SKIP_CHECK -->|Yes| SKIP_FILE
    SKIP_CHECK -->|No| GET_MAGIC_BATCH
    
    SKIP_FILE --> LOOP_NEXT
    
    GET_MAGIC_BATCH --> MAGIC_BATCH
    MAGIC_BATCH -->|No| SKIP_NON_EXE
    MAGIC_BATCH -->|Yes| EXECUTE_BATCH
    
    SKIP_NON_EXE --> LOOP_NEXT
    EXECUTE_BATCH --> LOOP_NEXT
    
    LOOP_NEXT --> LOOP_START
    LOOP_NEXT --> DONE
```

### Single File Mode

Activated with `--file FILENAME`. The script performs magic analysis and executes the file if it's a PE32 executable or DOS batch file [NoribenSandbox.py:698-710]():

1. Check file existence
2. Run `get_magic()` to determine file type
3. If not PE32 executable or DOS batch, set `dontrun = True` [NoribenSandbox.py:703-706]()
4. Call `run_file()` with magic result

**Sources**: [NoribenSandbox.py:698-710]()

### Directory Batch Mode

Activated with `--dir DIRECTORY`. The script enumerates executables and processes them sequentially [NoribenSandbox.py:713-764]():

1. Start execution timer [NoribenSandbox.py:718]()
2. Use `glob.iglob()` and `os.walk()` to enumerate files [NoribenSandbox.py:722-738]()
3. Apply `--ignore` filter to exclude files/folders [NoribenSandbox.py:728-734]()
4. Check `--recursive` to determine if subdirectories are traversed [NoribenSandbox.py:737-738]()
5. For each file:
   - Check error tolerance threshold [NoribenSandbox.py:742-744]()
   - Skip if `--skip` and `_NoribenReport.zip` exists [NoribenSandbox.py:746-748]()
   - Check magic signature (must be PE32, not DLL) [NoribenSandbox.py:751-758]()
   - Execute `run_file()`
6. Report total execution time [NoribenSandbox.py:761-762]()

**Sources**: [NoribenSandbox.py:713-764]()

### File Type Detection

The `get_magic()` function uses the `python-magic` library to identify file types [NoribenSandbox.py:446-469]():

```python
def get_magic(magic_handle, filename):
    try:
        magic_result = magic_handle.from_file(filename)
    except magic.MagicException as err:
        magic_result = ''
        # Handle errors
```

Magic results inform execution decisions:
- `'PE32'` prefix: Windows executable (allowed)
- `'DLL'` in result: Dynamic library (blocked in batch mode)
- `'DOS batch'`: Batch script (allowed with `.bat` extension)
- Other: Blocked or `dontrun = True` set

**Sources**: [NoribenSandbox.py:446-469](), [NoribenSandbox.py:186-189](), [NoribenSandbox.py:703-706]()

---

## Post-Execution Script System

The `run_postexec_script()` function processes a text file containing commands to execute after malware analysis completes. This enables custom data collection and cleanup operations.

### Script Command Types

```mermaid
flowchart TD
    START["run_postexec_script(file, cmd_base)"]
    OPEN["Open script file"]
    
    READ_LINE["Read next line"]
    CHECK_EMPTY{"Line length <= 1<br/>or starts with #?"}
    SKIP["Skip line"]
    
    PARSE{"Parse command"}
    
    COLLECT["collect SOURCE"]
    SLEEP["sleep SECONDS"]
    EXEC["exec PROGRAM ARGS"]
    EXECWAIT["execwait PROGRAM ARGS"]
    UNKNOWN["Unknown command"]
    
    COLLECT_FLOW["copy_file_to_zip(cmd_base, source)"]
    
    SLEEP_FLOW["time.sleep(seconds)"]
    
    EXEC_FLOW["Build command with -noWait"]
    EXECWAIT_FLOW["Build command without -noWait"]
    
    EXECUTE["execute(cmd)"]
    
    NEXT{"More lines?"}
    DONE["Return"]
    
    START --> OPEN
    OPEN --> READ_LINE
    
    READ_LINE --> CHECK_EMPTY
    CHECK_EMPTY -->|Yes| SKIP
    CHECK_EMPTY -->|No| PARSE
    
    SKIP --> NEXT
    
    PARSE -->|"collect"| COLLECT
    PARSE -->|"sleep"| SLEEP
    PARSE -->|"exec"| EXEC
    PARSE -->|"execwait"| EXECWAIT
    PARSE -->|Other| UNKNOWN
    
    COLLECT --> COLLECT_FLOW
    SLEEP --> SLEEP_FLOW
    EXEC --> EXEC_FLOW
    EXECWAIT --> EXECWAIT_FLOW
    UNKNOWN --> SKIP
    
    COLLECT_FLOW --> NEXT
    SLEEP_FLOW --> NEXT
    EXEC_FLOW --> EXECUTE
    EXECWAIT_FLOW --> EXECUTE
    EXECUTE --> NEXT
    
    NEXT -->|Yes| READ_LINE
    NEXT -->|No| DONE
```

### Command Syntax

The script supports four command types [NoribenSandbox.py:485-532]():

#### `collect SOURCE_PATH`

Copies a file from the guest VM to the analysis ZIP archive [NoribenSandbox.py:495-500]():

```
collect C:\Windows\System32\drivers\etc\hosts
```

Internally calls `copy_file_to_zip()` which:
1. Checks if file exists in guest [NoribenSandbox.py:549-555]()
2. Copies to `guest_log_path` using `xcopy.exe` [NoribenSandbox.py:557-563]()
3. Adds to ZIP using `guest_zip_path` [NoribenSandbox.py:565-572]()

#### `sleep SECONDS`

Pauses execution for specified duration [NoribenSandbox.py:502-509]():

```
sleep 30
```

Converts string to integer and calls `time.sleep()`.

#### `exec PROGRAM [ARGS]`

Executes a program in the guest without waiting for completion [NoribenSandbox.py:511-530]():

```
exec "C:\Windows\System32\notepad.exe" "C:\temp\readme.txt"
```

Uses `shlex.split()` to parse arguments and adds `-noWait` flag to command.

#### `execwait PROGRAM [ARGS]`

Executes a program and waits for completion [NoribenSandbox.py:511-530]():

```
execwait "C:\Windows\System32\ipconfig.exe" /flushdns
```

Same as `exec` but without `-noWait` flag, blocking until program exits.

### Script Parsing Logic

The parser handles comments and blank lines [NoribenSandbox.py:485-493]():

```python
for line in post_script:
    if len(line) <= 1:
        continue
    if line.startswith('#'):
        continue
```

Uses `shlex.split(line, posix=False)` to properly handle quoted arguments [NoribenSandbox.py:513]().

**Sources**: [NoribenSandbox.py:472-573]()

---

## Error Handling and Tolerance

NoribenSandbox.py implements a comprehensive error tracking system to handle failures gracefully during batch processing.

### Error Code Dictionary

The `noriben_errors` dictionary maps error codes to descriptions [NoribenSandbox.py:46-62]():

| Code | Description | Usage Context |
|------|-------------|---------------|
| 1 | PML file was not found | Procmon log missing |
| 2 | Unable to find procmon.exe | Procmon not installed |
| 3 | Unable to create output directory | Filesystem error |
| 4 | Windows refusing execution (permissions) | UAC/permissions issue |
| 5 | Could not create CSV | Conversion failure |
| 6 | Could not find malware file | Sample not found |
| 7 | Error creating CSV | Processing error |
| 8 | Error creating PML | Capture error |
| 9 | Unknown error | Generic failure |
| 10 | Invalid arguments given | Bad cmdline args |
| 11 | Missing Python module | Import failure |
| 12 | Error in host module configuration | Config parse error |
| 13 | Required file not found | Missing dependency |
| 14 | Configuration issue | Invalid config |
| 50 | General error | Catch-all |

The `get_error()` function looks up error descriptions [NoribenSandbox.py:72-83]():

```python
def get_error(code):
    if code in noriben_errors:
        return noriben_errors[code]
    return 'Unexpected Error'
```

**Sources**: [NoribenSandbox.py:46-83]()

### Error Tracking

The global `error_count` variable accumulates non-fatal errors during execution [NoribenSandbox.py:64]():

```python
error_count = 0
```

Incremented in multiple locations:
- VM start failure [NoribenSandbox.py:246]()
- File copy failure [NoribenSandbox.py:262]()
- Noriben.py update failure [NoribenSandbox.py:295]()
- Procmon filter deletion failure [NoribenSandbox.py:356]()
- Noriben execution failure [NoribenSandbox.py:388]()
- VM shutdown failure [NoribenSandbox.py:428](), [NoribenSandbox.py:436]()
- Post-exec script errors [NoribenSandbox.py:554](), [NoribenSandbox.py:562](), [NoribenSandbox.py:571]()

### Error Tolerance in Batch Mode

During directory processing, the script checks if error count exceeds `error_tolerance` from config [NoribenSandbox.py:742-744]():

```python
if error_count >= int(config['error_tolerance']):
    print('[!] Too many errors encountered in this run. Exiting.')
    sys.exit(100)
```

This prevents infinite retries when VM infrastructure is broken.

**Sources**: [NoribenSandbox.py:64](), [NoribenSandbox.py:742-744]()

### Return Code Handling

The `execute()` function captures subprocess return codes [NoribenSandbox.py:110-124]():

```python
def execute(cmd):
    stdout = subprocess.Popen(cmd, shell=True)
    stdout.wait()
    return stdout.returncode
```

Non-zero return codes trigger error messages and increment `error_count`. Special handling exists for VirtualBox return code 1, which is normal for "VM already running" [NoribenSandbox.py:240-243]():

```python
if return_code == 1 and vm_hypervisor == 'vbox':
    # This is the standard response for a VBox VM that is already running
    print('[*] The above VBoxManage error is from trying to start a VM that is already running. This will be ignored.')
```

**Sources**: [NoribenSandbox.py:110-124](), [NoribenSandbox.py:240-247]()

---

## Key Functions Reference

### `main()`

Entry point that parses arguments, loads configuration, initializes magic library, and dispatches to execution modes [NoribenSandbox.py:576-768]().

**Flow**:
1. Parse command-line arguments with `argparse` [NoribenSandbox.py:599-629]()
2. Load configuration file via `read_config()` [NoribenSandbox.py:632-642]()
3. Validate input (file or directory required) [NoribenSandbox.py:645-652]()
4. Validate `vmrun` path exists [NoribenSandbox.py:654-656]()
5. Set global variables (`debug`, `dontrun`, `vm_hypervisor`) [NoribenSandbox.py:658-668]()
6. Initialize `magic.Magic()` library [NoribenSandbox.py:670-685]()
7. Override config with command-line arguments [NoribenSandbox.py:687-695]()
8. Execute single file or directory batch mode [NoribenSandbox.py:698-764]()

**Sources**: [NoribenSandbox.py:576-768]()

---

### `run_file(args, magic_result, malware_file)`

Orchestrates the complete VM lifecycle for analyzing a single malware sample [NoribenSandbox.py:160-443]().

**Parameters**:
- `args`: Parsed command-line arguments object
- `magic_result`: String from magic library describing file type
- `malware_file`: Path to malware sample on host

**Execution Stages**:
1. Validate `vm_hypervisor` setting [NoribenSandbox.py:175-177]()
2. Normalize guest/host paths [NoribenSandbox.py:180-198]()
3. Revert VM to snapshot (unless `--norevert`) [NoribenSandbox.py:205-230]()
4. Start VM [NoribenSandbox.py:232-247]()
5. Copy malware to guest [NoribenSandbox.py:249-263]()
6. Update Noriben scripts if `--update` [NoribenSandbox.py:268-333]()
7. Exit early if `--dontrunanything` [NoribenSandbox.py:337-339]()
8. Delete Procmon filter if `--raw` [NoribenSandbox.py:345-356]()
9. Build and execute Noriben command [NoribenSandbox.py:359-389]()
10. Run post-execution script if `--post` [NoribenSandbox.py:392-393]()
11. ZIP analysis results [NoribenSandbox.py:395-401]()
12. Copy ZIP to host (unless `--nolog`) [NoribenSandbox.py:404-410]()
13. Capture screenshot if `--screenshot` [NoribenSandbox.py:412-421]()
14. Shutdown/suspend VM if requested [NoribenSandbox.py:423-437]()

**Return**: Integer return code (0 for success)

**Sources**: [NoribenSandbox.py:160-443]()

---

### `execute(cmd)`

Wrapper for executing commands on the host system, with debug output and error handling [NoribenSandbox.py:110-124]().

**Parameters**:
- `cmd`: String command to execute

**Behavior**:
1. Print command if `debug = True` [NoribenSandbox.py:119-120]()
2. Sleep 2 seconds to avoid vmrun race conditions [NoribenSandbox.py:121]()
3. Execute via `subprocess.Popen(shell=True)` [NoribenSandbox.py:122]()
4. Wait for completion [NoribenSandbox.py:123]()
5. Return subprocess return code [NoribenSandbox.py:124]()

**Sources**: [NoribenSandbox.py:110-124]()

---

### `read_config(config_filename)`

Parses INI-format configuration file and populates global `config` dictionary [NoribenSandbox.py:127-158]().

**Parameters**:
- `config_filename`: Path to configuration file

**Behavior**:
1. Create `ConfigParser` with inline comment support [NoribenSandbox.py:139]()
2. Open file with UTF-8 encoding [NoribenSandbox.py:140-141]()
3. Read `Noriben_host` section options [NoribenSandbox.py:144-146]()
4. Convert boolean strings to actual booleans [NoribenSandbox.py:148-149]()
5. Handle missing section header error [NoribenSandbox.py:152-154]()
6. Print error for invalid options [NoribenSandbox.py:156-157]()

**Sources**: [NoribenSandbox.py:127-158]()

---

### `get_magic(magic_handle, filename)`

Uses python-magic library to determine file type [NoribenSandbox.py:446-469]().

**Parameters**:
- `magic_handle`: Initialized `magic.Magic()` object
- `filename`: Path to file to analyze

**Returns**: String description of file type (e.g., "PE32 executable")

**Error Handling**: Catches `MagicException` and provides guidance for Windows users about magic file location [NoribenSandbox.py:458-464]().

**Sources**: [NoribenSandbox.py:446-469]()

---

### `run_postexec_script(postexec_script, cmd_base)`

Parses and executes post-execution script file [NoribenSandbox.py:472-532]().

**Parameters**:
- `postexec_script`: Path to script file
- `cmd_base`: Command prefix for VM execution

**Supported Commands**: `collect`, `sleep`, `exec`, `execwait`

**Parsing**: Uses `shlex.split(posix=False)` to handle Windows paths with spaces [NoribenSandbox.py:513]().

**Sources**: [NoribenSandbox.py:472-532]()

---

### `copy_file_to_zip(cmd_base, filename)`

Adds a file from guest VM to the analysis ZIP archive [NoribenSandbox.py:534-573]().

**Parameters**:
- `cmd_base`: Command prefix for VM execution
- `filename`: Path to file within guest VM

**Process**:
1. Check if file exists in guest [NoribenSandbox.py:549-555]()
2. Copy to log directory using `xcopy.exe` [NoribenSandbox.py:557-563]()
3. Add to ZIP archive [NoribenSandbox.py:565-572]()

**Return**: Integer return code

**Sources**: [NoribenSandbox.py:534-573]()

---

### `file_exists(path)` and `dir_exists(path)`

Helper functions to check filesystem paths [NoribenSandbox.py:86-107]().

**`file_exists(path)`**:
- Checks `os.path.exists()`, `os.access()`, and `not os.path.isdir()`
- Returns boolean

**`dir_exists(path)`**:
- Checks `os.path.exists()` and `os.path.isdir()`
- Returns boolean

**Sources**: [NoribenSandbox.py:86-107]()

---

## Global Variables

The script maintains several global state variables:

| Variable | Type | Purpose | Set Location |
|----------|------|---------|--------------|
| `config` | dict | Configuration settings from INI file | [NoribenSandbox.py:66]() |
| `error_count` | int | Accumulated error count for batch processing | [NoribenSandbox.py:64]() |
| `vm_hypervisor` | str | Hypervisor type: 'vmw' or 'vbox' | [NoribenSandbox.py:65]() |
| `debug` | bool | Enable verbose command output | [NoribenSandbox.py:67]() |
| `dontrun` | bool | Stage files but don't execute malware | [NoribenSandbox.py:68]() |
| `script_cwd` | str | Script's directory path | [NoribenSandbox.py:597]() |
| `noriben_errors` | dict | Error code to message mapping | [NoribenSandbox.py:46-62]() |

**Sources**: [NoribenSandbox.py:46-68](), [NoribenSandbox.py:597]()

---

## Integration with Noriben.py

NoribenSandbox.py executes Noriben.py remotely in the guest VM with specific command-line arguments.

### Command Construction

The script builds the Noriben.py command line based on hypervisor type:

**VMware** [NoribenSandbox.py:359-369]():
```
vmrun runProgramInGuest {vmx} -interactive {python_path} {noriben_script} 
    -t {timeout} --headless --output {log_path} --cmd {malware_file}
```

**VirtualBox** [NoribenSandbox.py:370-376]():
```
VBoxManage guestcontrol {uuid} start --exe {python_path} 
    -- {noriben_script} -t {timeout} --headless --output {log_path} 
    --cmd {malware_file}
```

### Arguments Passed to Noriben.py

| Argument | Value | Purpose |
|----------|-------|---------|
| `-t` / `--timeout` | `config['timeout_seconds']` | Malware execution duration |
| `--headless` | (flag) | Suppress GUI, run in background |
| `--output` | `config['guest_log_path']` | Output directory for reports |
| `--cmd` | `filename` (malware path) | Malware sample to execute |
| `-d` | (optional) | Debug mode if host debug enabled |

### Headless Execution

The `--headless` flag is always set when executing via sandbox [NoribenSandbox.py:369](), [NoribenSandbox.py:375](), ensuring Noriben.py runs without user interaction.

**Sources**: [NoribenSandbox.py:359-382]()

---

# Page: VM Lifecycle Management

# VM Lifecycle Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Noriben.config](Noriben.config)
- [NoribenSandbox.py](NoribenSandbox.py)

</details>



## Purpose and Scope

This page documents how NoribenSandbox manages the complete lifecycle of virtual machines during automated malware analysis. It covers VM state management (snapshot reversion, power operations), file transfers between host and guest, execution orchestration, result collection, and cleanup operations.

For details on the NoribenSandbox.py script itself and its command-line options, see [NoribenSandbox.py](#5.1). For hypervisor-specific command implementations, see [Hypervisor Support](#5.3). For post-execution script functionality, see [Post-Execution Scripts](#5.5).

---

## Lifecycle Overview

The VM lifecycle consists of distinct, sequential phases managed by the `run_file()` function in NoribenSandbox.py. Each phase performs specific operations and error handling to ensure reliable malware analysis.

### Complete Lifecycle Sequence

```mermaid
sequenceDiagram
    participant Script as NoribenSandbox.py
    participant Hypervisor as vmrun/VBoxManage
    participant VM as Guest VM
    participant Noriben as Noriben.py (Guest)
    
    Note over Script: Phase 1: VM Preparation
    Script->>Hypervisor: Revert to snapshot
    Hypervisor->>VM: Restore clean state
    Script->>Hypervisor: Start VM
    Hypervisor->>VM: Power on
    
    Note over Script: Phase 2: File Staging
    Script->>Hypervisor: copyFileFromHostToGuest (malware)
    Hypervisor->>VM: Transfer malware sample
    
    opt --update flag set
        Script->>Hypervisor: copyFileFromHostToGuest (Noriben.py)
        Hypervisor->>VM: Transfer Noriben.py
        Script->>Hypervisor: copyFileFromHostToGuest (Noriben.config)
        Hypervisor->>VM: Transfer Noriben.config
        Script->>Hypervisor: copyFileFromHostToGuest (virustotal.api)
        Hypervisor->>VM: Transfer virustotal.api
    end
    
    opt --raw flag set
        Script->>Hypervisor: deleteFileInGuest (ProcmonConfiguration.pmc)
        Hypervisor->>VM: Remove Procmon filter
    end
    
    Note over Script: Phase 3: Analysis Execution
    Script->>Hypervisor: runProgramInGuest (Noriben.py)
    Hypervisor->>VM: Execute command
    VM->>Noriben: Start Noriben with malware
    Noriben->>Noriben: Run analysis (timeout_seconds)
    Noriben->>VM: Generate reports
    
    Note over Script: Phase 4: Post-Execution
    opt --post specified
        Script->>Hypervisor: Execute postexec commands
        Hypervisor->>VM: Run custom scripts
    end
    
    Note over Script: Phase 5: Result Collection
    Script->>Hypervisor: runProgramInGuest (zip.exe)
    Hypervisor->>VM: Create NoribenReports.zip
    Script->>Hypervisor: copyFileFromGuestToHost (zip)
    Hypervisor->>Script: Transfer report archive
    
    opt --screenshot flag set
        Script->>Hypervisor: captureScreen
        Hypervisor->>Script: Screenshot PNG
    end
    
    Note over Script: Phase 6: Cleanup
    alt --shutdown flag
        Script->>Hypervisor: stop VM
        Hypervisor->>VM: Power off
    else --suspend flag
        Script->>Hypervisor: suspend VM
        Hypervisor->>VM: Suspend state
    else default
        Note over VM: VM remains running
    end
```

**Sources:** [NoribenSandbox.py:160-443]()

---

## VM State Management

### Snapshot Reversion

The first lifecycle phase restores the VM to a known clean state using snapshots. This ensures each analysis starts from an identical baseline, eliminating contamination from previous executions.

#### VMware Snapshot Revert

```mermaid
flowchart TD
    Start["run_file() invoked"] --> CheckRevert{"args.norevert?"}
    CheckRevert -->|True| SkipRevert["Skip snapshot revert"]
    CheckRevert -->|False| CheckSnapshot{"vm_snapshot == 'NO_SNAPSHOT_SPECIFIED'?"}
    CheckSnapshot -->|True| SkipRevert
    CheckSnapshot -->|False| CheckHypervisor{"vm_hypervisor == 'vmw'?"}
    
    CheckHypervisor -->|True| VMWRevert["Execute vmrun revertToSnapshot"]
    CheckHypervisor -->|False| VBoxPowerOff["Execute VBoxManage controlvm poweroff"]
    
    VMWRevert --> VMWCheck{"return_code == 0?"}
    VMWCheck -->|False| VMWError["Print error, sys.exit()"]
    VMWCheck -->|True| StartVM["Proceed to VM start"]
    
    VBoxPowerOff --> VBoxPowerOffCheck{"return_code == 1?"}
    VBoxPowerOffCheck -->|True| VBoxExpected["Normal: VM not running"]
    VBoxPowerOffCheck -->|False| VBoxPowerOffCheck2{"return_code == 0?"}
    VBoxPowerOffCheck2 -->|False| VBoxError1["Print error, sys.exit()"]
    VBoxPowerOffCheck2 -->|True| VBoxExpected
    VBoxExpected --> VBoxRestore["Execute VBoxManage snapshot restore"]
    
    VBoxRestore --> VBoxRestoreCheck{"return_code == 0?"}
    VBoxRestoreCheck -->|False| VBoxError2["Print error, sys.exit()"]
    VBoxRestoreCheck -->|True| StartVM
    
    SkipRevert --> StartVM
```

**Implementation Details:**

| Operation | VMware Command | VirtualBox Command |
|-----------|----------------|-------------------|
| Revert Snapshot | `vmrun -T ws revertToSnapshot {vmx} {snapshot}` | `VBoxManage controlvm {uuid} poweroff` then `VBoxManage snapshot {uuid} restore {snapshot}` |
| Configuration | `config['vmx']`, `config['vm_snapshot']` | `config['vbox_uuid']`, `config['vm_snapshot']` |
| Skip Condition | `--norevert` flag or `vm_snapshot == 'NO_SNAPSHOT_SPECIFIED'` | Same |

**Sources:** [NoribenSandbox.py:203-230](), [Noriben.config:38]()

---

### Power Operations

#### VM Startup

After snapshot reversion, the VM must be powered on before any operations can occur.

```mermaid
stateDiagram-v2
    [*] --> Powered_Off: After snapshot revert
    Powered_Off --> Starting: Execute start command
    Starting --> Running: return_code == 0
    Starting --> Already_Running: return_code == 1 (VBox only)
    Already_Running --> Running: Ignore error, continue
    Starting --> Error: Other return codes
    Error --> [*]: sys.exit()
    Running --> Analysis_Ready
```

**Commands:**

- **VMware:** `vmrun -T ws start {vmx}` [NoribenSandbox.py:234]()
- **VirtualBox:** `VBoxManage startvm {uuid}` [NoribenSandbox.py:236]()

**Error Handling:** VirtualBox returns error code 1 when attempting to start an already-running VM. This is detected and treated as non-fatal [NoribenSandbox.py:240-243]().

**Sources:** [NoribenSandbox.py:232-247]()

---

#### VM Shutdown and Suspension

After analysis completes, the VM can be optionally shut down or suspended based on command-line flags.

| Operation | Flag | VMware Command | VirtualBox Support | Exit State |
|-----------|------|----------------|-------------------|------------|
| Shutdown | `--shutdown` | `vmrun -T ws stop {vmx}` | Not implemented | Powered off |
| Suspend | `--suspend` | `vmrun -T ws suspend {vmx}` | Not implemented | Suspended |
| None (default) | - | No command | - | Running |

**Implementation Notes:**

- Both operations use VMware-specific commands [NoribenSandbox.py:423-437]()
- VirtualBox equivalents are not implemented in the current codebase
- If neither flag is specified, the VM remains running for manual inspection

**Sources:** [NoribenSandbox.py:423-437]()

---

## File Transfer Operations

### Host-to-Guest Transfers

File transfer is the mechanism for deploying malware samples and updating Noriben components within the guest VM.

#### Transfer Flow

```mermaid
flowchart LR
    subgraph Host["Host Filesystem"]
        MalwareSample["Malware Sample<br/>(user-specified path)"]
        NoribenPy["Noriben.py<br/>(host_noriben_path)"]
        NoribenConfig["Noriben.config<br/>(host_noriben_path)"]
        VTAPI["virustotal.api<br/>(host_noriben_path)"]
    end
    
    subgraph Hypervisor["Hypervisor Layer"]
        VMRunCopy["vmrun copyFileFromHostToGuest"]
        VBoxCopy["VBoxManage guestcontrol copyto"]
    end
    
    subgraph Guest["Guest VM Filesystem"]
        GuestMalware["C:\Malware\malware_{base}.exe"]
        GuestNoribenPy["guest_noriben_path\Noriben.py"]
        GuestNoribenConfig["guest_noriben_path\Noriben.config"]
        GuestVTAPI["guest_noriben_path\virustotal.api"]
    end
    
    MalwareSample --> VMRunCopy
    MalwareSample --> VBoxCopy
    VMRunCopy --> GuestMalware
    VBoxCopy --> GuestMalware
    
    NoribenPy -.->|--update flag| VMRunCopy
    NoribenPy -.->|--update flag| VBoxCopy
    VMRunCopy -.-> GuestNoribenPy
    VBoxCopy -.-> GuestNoribenPy
    
    NoribenConfig -.->|--update flag| VMRunCopy
    NoribenConfig -.->|--update flag| VBoxCopy
    VMRunCopy -.-> GuestNoribenConfig
    VBoxCopy -.-> GuestNoribenConfig
    
    VTAPI -.->|--update flag| VMRunCopy
    VTAPI -.->|--update flag| VBoxCopy
    VMRunCopy -.-> GuestVTAPI
    VBoxCopy -.-> GuestVTAPI
```

#### Malware Sample Transfer

The malware sample is always transferred, with the filename determined by magic analysis:

| Magic Result | Guest Filename Format |
|--------------|----------------------|
| Contains "DOS batch" | `{guest_malware_path}{base}.bat` |
| Default (PE32, etc.) | `{guest_malware_path}{base}.exe` |
| `--dontrun` flag | `{guest_malware_path}{base}` (no extension) |

**Implementation:**

```
VMware:  vmrun -gu {user} -gp {pass} copyFileFromHostToGuest {vmx} "{host_path}" "{guest_path}"
VBox:    VBoxManage guestcontrol {uuid} copyto --username {user} --password {pass} "{host_path}" "{guest_path}"
```

**Sources:** [NoribenSandbox.py:249-263](), [NoribenSandbox.py:182-189]()

---

#### Noriben Component Updates

The `--update` flag enables dynamic updating of Noriben components in the guest VM, eliminating the need to create new snapshots for script updates.

**Update Sequence:**

1. **Determine Host Paths:** Uses `config['host_noriben_path']` or derives from script location [NoribenSandbox.py:269-273]()
2. **Transfer Noriben.py:** Required, errors if missing [NoribenSandbox.py:279-296]()
3. **Transfer Noriben.config:** Optional, no error if missing [NoribenSandbox.py:298-314]()
4. **Transfer virustotal.api:** Optional, silent if missing [NoribenSandbox.py:316-333]()

**Guest Paths Construction:**

```python
guest_noriben_path = config['guest_noriben_path'].format(config['vm_user'])
guest_noriben_path_script = '{}\\{}'.format(guest_noriben_path, 'Noriben.py')
guest_noriben_path_config = '{}\\{}'.format(guest_noriben_path, 'Noriben.config')
guest_noriben_path_vt = '{}\\{}'.format(guest_noriben_path, 'virustotal.api')
```

**Sources:** [NoribenSandbox.py:180-198](), [NoribenSandbox.py:268-333]()

---

### Guest-to-Host Transfers

After analysis completes, results must be transferred back to the host for storage and further processing.

#### Result Archive Transfer

```mermaid
flowchart TD
    AnalysisComplete["Noriben analysis completes"] --> CreateZip["Execute zip.exe in guest"]
    CreateZip --> ZipCmd["zip -j guest_temp_zip guest_log_path\*.*"]
    ZipCmd --> ZipCheck{"return_code == 0?"}
    
    ZipCheck -->|False| ZipError["zip_failed = True<br/>Print error"]
    ZipCheck -->|True| ZipSuccess["zip_failed = False"]
    
    ZipError --> CheckNoLog{"args.nolog?"}
    ZipSuccess --> CheckNoLog
    
    CheckNoLog -->|True| SkipTransfer["Skip file transfer"]
    CheckNoLog -->|False| CheckZipFailed{"zip_failed?"}
    
    CheckZipFailed -->|True| SkipTransfer
    CheckZipFailed -->|False| TransferZip["copyFileFromGuestToHost"]
    
    TransferZip --> HostPath["Save to:<br/>report_path_structure"]
    HostPath --> TransferCheck{"return_code == 0?"}
    
    TransferCheck -->|False| TransferError["Print error<br/>Continue execution"]
    TransferCheck -->|True| Success["Transfer complete"]
    
    SkipTransfer --> End["Continue to cleanup"]
    TransferError --> End
    Success --> End
```

**Archive Creation Command:**

```
VMware:  vmrun runProgramInGuest {params} C:\Path\to\zip.exe -j "{guest_temp_zip}" "{guest_log_path}\\*.*"
VBox:    VBoxManage guestcontrol start {params} --exe C:\Path\to\zip.exe -- -j "{guest_temp_zip}" "{guest_log_path}\\*.*"
```

**Transfer Command (VMware only):**

```
vmrun -gu {user} -gp {pass} copyFileFromGuestToHost {vmx} "{guest_temp_zip}" "{host_report_path}"
```

**Host Report Path:** Formatted as `{malware_path}/{malware_base}_NoribenReport.zip` using `config['report_path_structure']` [NoribenSandbox.py:403]()

**Sources:** [NoribenSandbox.py:395-410](), [Noriben.config:28-32]()

---

#### Screenshot Capture

When `--screenshot` is specified, a PNG screenshot of the guest desktop is captured after execution completes.

| Hypervisor | Command | Output Path Format |
|------------|---------|-------------------|
| VMware | `vmrun -gu {user} -gp {pass} captureScreen {vmx} "{path}"` | `{malware_path}/{malware_base}.png` |
| VirtualBox | Not implemented | - |

**Implementation:** [NoribenSandbox.py:412-421]()

**Sources:** [NoribenSandbox.py:412-421](), [Noriben.config:29]()

---

## Execution Orchestration

### Command Construction

The execution phase builds and executes a command line that runs Noriben.py inside the guest VM with appropriate parameters.

#### Command Structure by Hypervisor

```mermaid
flowchart LR
    subgraph VMware["VMware Command Structure"]
        VMW_Base["vmrun -T ws -gu {user} -gp {pass}<br/>runProgramInGuest {vmx}"]
        VMW_Active["-activeWindow or empty"]
        VMW_Interactive["-interactive"]
        VMW_Python["{guest_python_path}"]
        VMW_Script["{guest_noriben_path_script}"]
        VMW_Args["-t {timeout} --headless<br/>--output {guest_log_path}"]
        VMW_Cmd["--cmd {filename}"]
        
        VMW_Base --> VMW_Active
        VMW_Active --> VMW_Interactive
        VMW_Interactive --> VMW_Python
        VMW_Python --> VMW_Script
        VMW_Script --> VMW_Args
        VMW_Args --> VMW_Cmd
    end
    
    subgraph VBox["VirtualBox Command Structure"]
        VBox_Base["VBoxManage guestcontrol {uuid} start<br/>--username {user} --password {pass}"]
        VBox_Exe["--exe {guest_python_path}"]
        VBox_Sep["--"]
        VBox_Script["{guest_noriben_path_script}"]
        VBox_Args["-t {timeout} --headless<br/>--output {guest_log_path}"]
        VBox_Cmd["--cmd {filename}"]
        
        VBox_Base --> VBox_Exe
        VBox_Exe --> VBox_Sep
        VBox_Sep --> VBox_Script
        VBox_Script --> VBox_Args
        VBox_Args --> VBox_Cmd
    end
```

#### Command Components

| Component | VMware Value | VirtualBox Value | Configuration Source |
|-----------|--------------|------------------|---------------------|
| Base Command | `vmrun -T ws -gu {user} -gp {pass} runProgramInGuest {vmx}` | `VBoxManage guestcontrol {uuid} start --username {user} --password {pass}` | `config['vmrun']`, `config['vboxmanage']` |
| Python Path | `{guest_python_path}` | `--exe {guest_python_path}` | `config['guest_python_path']` |
| Script Path | `{guest_noriben_path}\Noriben.py` | `-- {guest_noriben_path}\Noriben.py` | `config['guest_noriben_path']` |
| Timeout | `-t {timeout_seconds}` | `-t {timeout_seconds}` | `config['timeout_seconds']` or `--timeout` |
| Output Path | `--output {guest_log_path}` | `--output {guest_log_path}` | `config['guest_log_path']` |
| Malware | `--cmd {filename}` | `--cmd {filename}` | Derived from input file |
| Debug Mode | `-d` | `-d` | `--debug` flag |

**Window Visibility (VMware):**

- Default: `-activeWindow` flag sets VM window to active [NoribenSandbox.py:361]()
- `--screenshot` mode: No window flag, allows background execution [NoribenSandbox.py:360-363]()

**Sources:** [NoribenSandbox.py:358-382](), [Noriben.config:20-35]()

---

### Special Execution Modes

#### Raw Procmon Mode

The `--raw` flag removes the Procmon filter configuration file before execution, causing Procmon to capture all events without filtering.

```mermaid
flowchart TD
    CheckRaw{"args.raw?"}
    CheckRaw -->|True| BuildDelCmd["Build deleteFileInGuest command"]
    CheckRaw -->|False| SkipDel["Skip filter deletion"]
    
    BuildDelCmd --> GetPath["procmon_config_path =<br/>config['procmon_config_path'].format(vm_user)"]
    GetPath --> ExecDel["Execute vmrun deleteFileInGuest"]
    ExecDel --> CheckReturn{"return_code == 0?"}
    
    CheckReturn -->|False| PrintError["Print error message<br/>error_count += 1<br/>Continue execution"]
    CheckReturn -->|True| Success["Filter deleted"]
    
    PrintError --> Continue["Proceed to Noriben execution"]
    Success --> Continue
    SkipDel --> Continue
```

**Command:** `vmrun -T ws -gu {user} -gp {pass} deleteFileInGuest {vmx} "{procmon_config_path}"`

**Filter Path:** `config['procmon_config_path']` formatted as `C:\Users\{vm_user}\Desktop\ProcmonConfiguration.pmc`

**Error Tolerance:** If the filter file doesn't exist, the error is logged but execution continues [NoribenSandbox.py:352-356]()

**Sources:** [NoribenSandbox.py:343-356](), [Noriben.config:27]()

---

#### Don't Run Modes

Two modes prevent automatic malware execution for manual analysis scenarios:

| Flag | Behavior | Use Case |
|------|----------|----------|
| `--dontrun` (`-x`) | Transfers malware, executes Noriben without `--cmd` flag | Manual triggering of malware after Noriben starts |
| `--dontrunanything` (`-xx`) | Transfers files only, exits before Noriben execution | Manual control of entire analysis process |

**Implementation:**

```python
if dontrun:
    filename = '{}{}'.format(config['guest_malware_path'], host_malware_name_base)
    # No file extension added
    
if args.dontrunanything:
    # After file transfers complete
    sys.exit(return_code)  # Line 339
    
if not dontrun:
    cmd = '{} --cmd "{}" '.format(cmd, filename)  # Line 378
```

**Sources:** [NoribenSandbox.py:183-189](), [NoribenSandbox.py:337-339](), [NoribenSandbox.py:377-378]()

---

## Error Handling and Recovery

### Error Tracking System

The global `error_count` variable tracks non-fatal errors throughout the lifecycle. When the count exceeds `config['error_tolerance']`, the script terminates to prevent cascading failures.

```mermaid
stateDiagram-v2
    [*] --> error_count_0: Initialization
    error_count_0 --> error_count_n: Error occurs
    error_count_n --> Check_Tolerance: After each operation
    Check_Tolerance --> Continue: error_count < error_tolerance
    Check_Tolerance --> Exit: error_count >= error_tolerance
    Continue --> error_count_n: Next error
    Exit --> [*]: sys.exit(100)
```

**Error Tolerance Configuration:** `config['error_tolerance']` defaults to 5 [Noriben.config:36]()

**Error Increment Locations:**

| Operation | Line | Fatal? |
|-----------|------|--------|
| VM start failure | [NoribenSandbox.py:246]() | Yes (immediate exit) |
| File copy to guest | [NoribenSandbox.py:262]() | Yes (immediate exit) |
| Noriben execution | [NoribenSandbox.py:388]() | Yes (immediate exit) |
| Procmon filter deletion | [NoribenSandbox.py:356]() | No (continues) |
| Post-exec file copy | [NoribenSandbox.py:554]() | No (continues) |
| Zip creation | [NoribenSandbox.py:400]() | No (sets flag, continues) |
| Result transfer | [NoribenSandbox.py:410]() | No (continues) |
| Directory processing | [NoribenSandbox.py:742]() | No (continues, checks tolerance) |

**Sources:** [NoribenSandbox.py:64](), [NoribenSandbox.py:595](), [NoribenSandbox.py:742-744]()

---

### Error Code System

The `noriben_errors` dictionary maps numeric codes to error descriptions for consistent error reporting.

**Error Codes Used in VM Lifecycle:**

| Code | Description | Usage Context |
|------|-------------|---------------|
| 1 | "PML file was not found" | Generic file not found |
| 6 | "Could not find malware file" | Input file validation |
| 12 | "Error in host module configuration" | Config parsing errors |
| 13 | "Required file not found" | Missing required files |
| 50 | "General error" | Unknown hypervisor or generic failures |
| 100 | Error tolerance exceeded | Used as exit code [NoribenSandbox.py:744]() |

**Error Retrieval Function:**

```python
def get_error(code):
    if code in noriben_errors:
        return noriben_errors[code]
    return 'Unexpected Error'
```

**Sources:** [NoribenSandbox.py:46-83]()

---

## Configuration Reference

### Key Configuration Parameters

The following configuration settings directly control VM lifecycle operations:

#### VM Identity and Access

| Parameter | Purpose | Example Value |
|-----------|---------|---------------|
| `vm_user` | Guest OS username | `Admin` |
| `vm_pass` | Guest OS password (required by VMware) | `password` |
| `vmx` | VMware VMX file path | `~/VMs/Win10.vmx` |
| `vbox_uuid` | VirtualBox VM UUID | `c9a4e740-ed5f-42ae-ae31-e753319e3cc2` |
| `vm_snapshot` | Snapshot name to revert to | `YourVMSnapshotNameHere` or `NO_SNAPSHOT_SPECIFIED` |

**Sources:** [Noriben.config:22-51]()

---

#### File Paths (Guest)

| Parameter | Purpose | Example Value |
|-----------|---------|---------------|
| `guest_noriben_path` | Noriben installation directory | `C:\Users\{}\Desktop\` (uses format substitution) |
| `guest_malware_path` | Malware staging directory | `C:\Malware\malware_` |
| `guest_log_path` | Analysis output directory | `C:\Noriben_Logs` |
| `guest_temp_zip` | Temporary report archive | `C:\Noriben_Logs\NoribenReports.zip` |
| `guest_python_path` | Python interpreter path | `C:\Users\Admin\AppData\Local\Programs\Python\Python39\python.exe` |
| `guest_zip_path` | Zip utility path | `C:\Tools\UnixUtils\zip.exe` |

**Sources:** [Noriben.config:24-35]()

---

#### File Paths (Host)

| Parameter | Purpose | Example Value |
|-----------|---------|---------------|
| `host_noriben_path` | Host Noriben location (for --update) | Empty (uses script location) |
| `report_path_structure` | Output path template | `{}/{}_NoribenReport.zip` |
| `host_screenshot_path_structure` | Screenshot path template | `{}/{}.png` |

**Path Structure Templates:** Use `{}` placeholders that are formatted with `(malware_path, malware_base)` at runtime [NoribenSandbox.py:403](), [NoribenSandbox.py:413]()

**Sources:** [Noriben.config:26-29]()

---

#### Operational Parameters

| Parameter | Purpose | Default Value | Override |
|-----------|---------|---------------|----------|
| `timeout_seconds` | Analysis duration | `10` | `--timeout` flag |
| `error_tolerance` | Max non-fatal errors before exit | `5` | No override |
| `debug` | Enable debug output | `False` | `--debug` flag |

**Sources:** [Noriben.config:19-36](), [NoribenSandbox.py:658](), [NoribenSandbox.py:694-695]()

---

# Page: Hypervisor Support

# Hypervisor Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Noriben.config](Noriben.config)
- [NoribenSandbox.py](NoribenSandbox.py)

</details>



## Purpose and Scope

This document details how Noriben's automated sandbox system integrates with hypervisor platforms to manage virtual machines. It covers the supported hypervisors (VMware and VirtualBox), their configuration requirements, and how NoribenSandbox.py abstracts hypervisor-specific commands into a unified interface. For the overall automation workflow, see [NoribenSandbox.py](#5.1). For details on VM lifecycle operations (snapshot management, file transfers, etc.), see [VM Lifecycle Management](#5.2).

---

## Hypervisor Selection

NoribenSandbox supports two hypervisor platforms: **VMware Workstation/Fusion** and **VirtualBox**. The selection is controlled by the global variable `vm_hypervisor`, which is set based on command-line arguments and defaults to VMware.

### Selection Logic

```mermaid
flowchart TD
    START["main()"] --> PARSE["Parse command-line arguments"]
    PARSE --> CHECK_VBOX{"args.vbox flag?"}
    CHECK_VBOX -->|"True"| SET_VBOX["vm_hypervisor = 'vbox'"]
    CHECK_VBOX -->|"False"| SET_VMW["vm_hypervisor = 'vmw'"]
    SET_VBOX --> VALIDATE
    SET_VMW --> VALIDATE
    VALIDATE["run_file() validates hypervisor"]
    VALIDATE --> CHECK_VALID{"vm_hypervisor in ['vmw', 'vbox']?"}
    CHECK_VALID -->|"No"| ERROR["Error: Unknown VM Hypervisor<br/>Exit code 50"]
    CHECK_VALID -->|"Yes"| PROCEED["Proceed with VM operations"]
```

**Sources:** [NoribenSandbox.py:661-664](), [NoribenSandbox.py:174-177]()

The `--vbox` command-line flag switches to VirtualBox mode. Without this flag, the system defaults to VMware:

| Flag | Hypervisor | Value Set |
|------|-----------|-----------|
| None (default) | VMware | `vm_hypervisor = 'vmw'` |
| `--vbox` | VirtualBox | `vm_hypervisor = 'vbox'` |

All VM operations check this variable to determine which command syntax to use.

---

## VMware Workstation/Fusion Support

### Configuration Requirements

VMware integration requires the following configuration entries in `Noriben.config`:

| Setting | Description | Example (Windows) | Example (macOS) |
|---------|-------------|-------------------|-----------------|
| `vmrun` | Path to vmrun executable | `C:\Program Files (x86)\VMware\VMware Workstation\vmrun.exe` | `/Applications/VMware Fusion.app/Contents/Library/vmrun` |
| `vmx` | Path to VM configuration file | `E:\VMs\Windows.vmwarevm\Windows.vmx` | `~/VMs/Win10\ Malware.vmwarevm/Win10\ Malware.vmx` |
| `vm_snapshot` | Snapshot name to revert to | `Clean_State` | `Baseline` |
| `vm_user` | Guest OS username | `Admin` | `Admin` |
| `vm_pass` | Guest OS password | `password` | `password` |

**Sources:** [Noriben.config:40-47]()

### VMware Command Patterns

VMware operations use the `vmrun` command-line tool with specific syntax patterns. The general structure is:

```
vmrun -T ws <operation> <vmx_path> [options]
```

For guest operations that require authentication:

```
vmrun -T ws -gu <username> -gp <password> <operation> <vmx_path> [arguments]
```

### Supported Operations

```mermaid
graph TB
    subgraph "VMware Operations via vmrun"
        REVERT["revertToSnapshot<br/>[NoribenSandbox.py:207-213]"]
        START["start<br/>[NoribenSandbox.py:234]"]
        STOP["stop<br/>[NoribenSandbox.py:424]"]
        SUSPEND["suspend<br/>[NoribenSandbox.py:432]"]
        COPY_TO["copyFileFromHostToGuest<br/>[NoribenSandbox.py:251-253]"]
        COPY_FROM["copyFileFromGuestToHost<br/>[NoribenSandbox.py:405-407]"]
        RUN_PROG["runProgramInGuest<br/>[NoribenSandbox.py:365-369]"]
        DELETE["deleteFileInGuest<br/>[NoribenSandbox.py:347-348]"]
        FILE_EXISTS["fileExistsInGuest<br/>[NoribenSandbox.py:549-550]"]
        SCREENSHOT["captureScreen<br/>[NoribenSandbox.py:414-415]"]
    end
    
    VMRUN["vmrun.exe / vmrun"] --> REVERT
    VMRUN --> START
    VMRUN --> STOP
    VMRUN --> SUSPEND
    VMRUN --> COPY_TO
    VMRUN --> COPY_FROM
    VMRUN --> RUN_PROG
    VMRUN --> DELETE
    VMRUN --> FILE_EXISTS
    VMRUN --> SCREENSHOT
```

**Sources:** [NoribenSandbox.py:206-437]()

#### Example Command Construction

For copying a malware sample to the guest:

```python
cmd = '"{}" -gu {} -gp {} copyFileFromHostToGuest {} "{}" "{}"'.format(
    config['vmrun'],           # Path to vmrun
    config['vm_user'],         # Guest username
    config['vm_pass'],         # Guest password
    os.path.expanduser(config['vmx']),  # VMX file path
    malware_file,              # Source on host
    filename                   # Destination in guest
)
```

**Sources:** [NoribenSandbox.py:251-253]()

For running Noriben inside the guest:

```python
cmd_base = '"{}" -T ws -gu {} -gp {} runProgramInGuest {} {} -interactive'.format(
    config['vmrun'],
    config['vm_user'],
    config['vm_pass'],
    os.path.expanduser(config['vmx']),
    active  # -activeWindow or empty
)
cmd = '{} "{}" "{}" -t {} --headless --output "{}"'.format(
    cmd_base,
    config['guest_python_path'],
    guest_noriben_path_script,
    config['timeout_seconds'],
    config['guest_log_path']
)
```

**Sources:** [NoribenSandbox.py:365-369]()

---

## VirtualBox Support

### Configuration Requirements

VirtualBox integration requires the following configuration entries:

| Setting | Description | Example |
|---------|-------------|---------|
| `vboxmanage` | Path to VBoxManage executable | `/usr/local/bin/VBoxManage` |
| `vbox_uuid` | UUID of the virtual machine | `c9a4e740-ed5f-42ae-ae31-e753319e3cc2` |
| `vm_snapshot` | Snapshot name to restore | `Clean_State` |
| `vm_user` | Guest OS username | `Admin` |
| `vm_pass` | Guest OS password | `password` |

**Sources:** [Noriben.config:49-51]()

The VM UUID can be obtained by running:
```bash
VBoxManage list vms
```

### VirtualBox Command Patterns

VirtualBox operations use the `VBoxManage` command-line tool. Unlike VMware's consistent syntax, VirtualBox uses different subcommands for different operations:

| Operation Type | VBoxManage Subcommand |
|----------------|----------------------|
| VM power control | `controlvm` |
| Snapshot management | `snapshot` |
| VM startup | `startvm` |
| Guest execution | `guestcontrol <uuid> start` |
| Guest file operations | `guestcontrol <uuid> copyto` |

### Supported Operations

```mermaid
graph TB
    subgraph "VirtualBox Operations via VBoxManage"
        POWEROFF["controlvm poweroff<br/>[NoribenSandbox.py:217]"]
        SNAPSHOT["snapshot restore<br/>[NoribenSandbox.py:226]"]
        START["startvm<br/>[NoribenSandbox.py:236]"]
        COPY_TO["guestcontrol copyto<br/>[NoribenSandbox.py:255-257]"]
        RUN_PROG["guestcontrol start<br/>[NoribenSandbox.py:371-376]"]
    end
    
    VBOXMANAGE["VBoxManage"] --> POWEROFF
    VBOXMANAGE --> SNAPSHOT
    VBOXMANAGE --> START
    VBOXMANAGE --> COPY_TO
    VBOXMANAGE --> RUN_PROG
```

**Sources:** [NoribenSandbox.py:215-376]()

#### Example Command Construction

For copying a file to the guest:

```python
cmd = '"{}" guestcontrol {} copyto --username {} --password {} "{}" "{}"'.format(
    config['vboxmanage'],      # Path to VBoxManage
    config['vbox_uuid'],       # VM UUID
    config['vm_user'],         # Guest username
    config['vm_pass'],         # Guest password
    malware_file,              # Source on host
    filename                   # Destination in guest
)
```

**Sources:** [NoribenSandbox.py:255-257]()

For running a program in the guest:

```python
cmd_base = '"{}" guestcontrol {} start --username {} --password {}'.format(
    config['vboxmanage'],
    config['vbox_uuid'],
    config['vm_user'],
    config['vm_pass']
)
cmd = '{} --exe "{}" -- "{}" -t {} --headless --output "{}"'.format(
    cmd_base,
    config['guest_python_path'],
    guest_noriben_path_script,
    config['timeout_seconds'],
    config['guest_log_path']
)
```

**Sources:** [NoribenSandbox.py:371-376]()

---

## Command Abstraction Layer

The abstraction layer in `run_file()` dynamically constructs commands based on the active hypervisor. This eliminates code duplication and provides a consistent interface.

### Abstraction Pattern

```mermaid
flowchart TD
    OPERATION["VM Operation Request"] --> CHECK{"vm_hypervisor == ?"}
    CHECK -->|"'vmw'"| VMW_CMD["Build VMware command<br/>vmrun -T ws ..."]
    CHECK -->|"'vbox'"| VBOX_CMD["Build VirtualBox command<br/>VBoxManage ..."]
    VMW_CMD --> EXECUTE["execute(cmd)"]
    VBOX_CMD --> EXECUTE
    EXECUTE --> RESULT["Return code check"]
    RESULT --> ERROR_CHECK{"return_code != 0?"}
    ERROR_CHECK -->|"Yes"| HANDLE_ERROR["Print error<br/>Increment error_count"]
    ERROR_CHECK -->|"No"| SUCCESS["Continue execution"]
```

**Sources:** [NoribenSandbox.py:160-443]()

### Command Building Locations

Each VM operation has conditional logic to select the appropriate command format:

| Operation | VMware Lines | VirtualBox Lines |
|-----------|--------------|------------------|
| Snapshot Revert | [206-213]() | [226-230]() |
| VM Start | [233-234]() | [235-236]() |
| File Copy to Guest | [251-253]() | [255-257]() |
| File Copy from Guest | [405-407]() | Not implemented |
| Program Execution | [365-369]() | [371-376]() |
| VM Stop | [424]() | Not implemented |
| VM Suspend | [432]() | Not implemented |

**Sources:** [NoribenSandbox.py:206-437]()

---

## Operation-Specific Differences

### Snapshot Restoration

**VMware:** Single-step operation that can be performed while the VM is running.

```python
cmd = '"{}" -T ws revertToSnapshot {} "{}"'.format(
    config['vmrun'],
    os.path.expanduser(config['vmx']),
    os.path.expanduser(config['vm_snapshot'])
)
```

**VirtualBox:** Two-step operation requiring the VM to be powered off first.

```python
# Step 1: Power off
cmd = '"{}" controlvm {} poweroff'.format(
    config['vboxmanage'],
    config['vbox_uuid']
)
# Step 2: Restore snapshot
cmd = '"{}" snapshot {} restore "{}"'.format(
    config['vboxmanage'],
    config['vbox_uuid'],
    os.path.expanduser(config['vm_snapshot'])
)
```

**Sources:** [NoribenSandbox.py:206-230]()

### VM Start Error Handling

```mermaid
flowchart TD
    START_VM["Execute VM start command"] --> GET_CODE["Get return code"]
    GET_CODE --> CHECK_CODE{"return_code == 0?"}
    CHECK_CODE -->|"Yes"| SUCCESS["Continue"]
    CHECK_CODE -->|"No"| CHECK_VBOX{"vm_hypervisor == 'vbox'<br/>AND return_code == 1?"}
    CHECK_VBOX -->|"Yes"| IGNORE["VM already running<br/>Ignore error<br/>[NoribenSandbox.py:240-243]"]
    CHECK_VBOX -->|"No"| ERROR["Real error<br/>Print message<br/>Increment error_count<br/>[NoribenSandbox.py:245-247]"]
    IGNORE --> SUCCESS
```

**Sources:** [NoribenSandbox.py:238-247]()

VirtualBox returns error code 1 when attempting to start a VM that is already running, which is a normal condition. This is explicitly handled and ignored.

### File Transfer Implementation Status

| Operation | VMware | VirtualBox | Notes |
|-----------|--------|------------|-------|
| Copy file to guest | ✓ Implemented | ✓ Implemented | Both fully functional |
| Copy file from guest | ✓ Implemented | ✗ Not implemented | Only VMware supports retrieval |
| Update Noriben.py | ✓ Implemented | ✓ Implemented | Uses copy to guest |

**Sources:** [NoribenSandbox.py:249-333](), [NoribenSandbox.py:404-411]()

VirtualBox support for copying files from guest to host is **not implemented** in the current codebase. The report retrieval logic at [NoribenSandbox.py:404-411]() only implements VMware's `copyFileFromGuestToHost` command and will fail silently for VirtualBox environments.

### Screenshot Capability

Screenshot capture is **only supported on VMware**:

```python
if args.screenshot:
    host_screenshot_path = config['host_screenshot_path_structure'].format(
        host_malware_path,
        host_malware_name_base
    )
    cmd = '"{}" -gu {} -gp {} captureScreen {} "{}"'.format(
        config['vmrun'],
        config['vm_user'],
        config['vm_pass'],
        config['vmx'],
        host_screenshot_path
    )
```

**Sources:** [NoribenSandbox.py:412-421]()

The `--screenshot` flag is processed without checking the hypervisor type, which will cause errors if used with VirtualBox.

---

## Error Handling

### Return Code Processing

All hypervisor commands are executed through the `execute()` function, which returns the subprocess return code:

```python
def execute(cmd):
    if debug:
        print('[*] Executing: {}'.format(cmd))
    time.sleep(2)  # Buffer to prevent vmrun race conditions
    stdout = subprocess.Popen(cmd, shell=True)
    stdout.wait()
    return stdout.returncode
```

**Sources:** [NoribenSandbox.py:110-124]()

### Error Tolerance

The global `error_count` variable tracks cumulative errors. If errors exceed the configured `error_tolerance` setting, batch processing terminates:

```python
if error_count >= int(config['error_tolerance']):
    print('[!] Too many errors encountered in this run. Exiting.')
    sys.exit(100)
```

**Sources:** [NoribenSandbox.py:742-744]()

### Hypervisor-Specific Error Codes

| Error Code | Hypervisor | Meaning | Handling |
|------------|-----------|---------|----------|
| 1 | VirtualBox | VM already running (start) | Ignored as normal [240-243]() |
| 1 | VirtualBox | VM not running (poweroff) | Ignored as normal [219-221]() |
| Non-zero | VMware | Various errors | Printed and counted |

**Sources:** [NoribenSandbox.py:219-247]()

### Debug Mode

When `debug = True`, all constructed commands are printed before execution:

```python
if debug:
    print('[*] Executing: {}'.format(cmd))
```

This is invaluable for troubleshooting hypervisor integration issues, as it reveals the exact command-line syntax being used.

**Sources:** [NoribenSandbox.py:119-120]()

---

## Configuration Matrix

### Complete Hypervisor Configuration Reference

```mermaid
graph TB
    subgraph "VMware Configuration"
        VMW_VMRUN["vmrun<br/>Path to vmrun executable"]
        VMW_VMX["vmx<br/>Path to .vmx file"]
        VMW_SNAP["vm_snapshot<br/>Snapshot name"]
        VMW_USER["vm_user<br/>Guest username"]
        VMW_PASS["vm_pass<br/>Guest password"]
    end
    
    subgraph "VirtualBox Configuration"
        VBOX_MANAGE["vboxmanage<br/>Path to VBoxManage executable"]
        VBOX_UUID["vbox_uuid<br/>VM UUID"]
        VBOX_SNAP["vm_snapshot<br/>Snapshot name"]
        VBOX_USER["vm_user<br/>Guest username"]
        VBOX_PASS["vm_pass<br/>Guest password"]
    end
    
    subgraph "Shared Guest Configuration"
        GUEST_PYTHON["guest_python_path"]
        GUEST_NORIBEN["guest_noriben_path"]
        GUEST_LOG["guest_log_path"]
        GUEST_ZIP["guest_zip_path"]
        GUEST_MALWARE["guest_malware_path"]
    end
    
    VMW_VMRUN --> OPERATIONS["VM Operations"]
    VMW_VMX --> OPERATIONS
    VBOX_MANAGE --> OPERATIONS
    VBOX_UUID --> OPERATIONS
    
    OPERATIONS --> GUEST_PYTHON
    OPERATIONS --> GUEST_NORIBEN
    OPERATIONS --> GUEST_LOG
```

**Sources:** [Noriben.config:18-51]()

All guest-side configuration is shared between hypervisors because they both manage Windows guest VMs. The difference lies entirely in how the host communicates with the guest through the respective hypervisor APIs.

---

# Page: Platform-Specific Scripts

# Platform-Specific Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NoribenSandbox.bat](NoribenSandbox.bat)
- [NoribenSandbox.sh](NoribenSandbox.sh)

</details>



## Purpose and Scope

This document covers the platform-specific automation scripts `NoribenSandbox.sh` (Unix/macOS) and `NoribenSandbox.bat` (Windows), which provide native shell alternatives to the cross-platform Python automation script. These scripts offer simplified VMware-only automation for users who prefer platform-native scripting languages or have environments where Python dependencies are challenging to install on the host system.

For the full-featured cross-platform automation script with VirtualBox support, see [NoribenSandbox.py](#5.1). For details on VM lifecycle management concepts that apply to all automation scripts, see [VM Lifecycle Management](#5.2).

---

## Overview

Both platform-specific scripts implement the same core workflow: revert VM to baseline, copy malware to guest, execute Noriben.py, compress results, and retrieve the archive. They share several design principles:

- **VMware-only support**: Both scripts use `vmrun` exclusively and do not support VirtualBox
- **Simple configuration**: Settings are defined via environment variables at the top of each script
- **Single-file execution**: Process one malware sample per invocation
- **Minimal dependencies**: Require only the shell interpreter and VMware installation
- **Direct vmrun calls**: No abstraction layer—vmrun commands are invoked directly

The scripts serve as lightweight alternatives when the full Python environment is unavailable or unnecessary for basic automation needs.

**Sources:** [NoribenSandbox.sh:1-55](), [NoribenSandbox.bat:1-50]()

---

## Script Comparison Matrix

The following table compares key characteristics of both platform-specific scripts:

| Feature | NoribenSandbox.sh | NoribenSandbox.bat |
|---------|-------------------|-------------------|
| **Platform** | macOS, Linux | Windows |
| **Shell Interpreter** | Bash (`/bin/bash`) | Windows Command Prompt |
| **VMware Product** | VMware Fusion (macOS) or Workstation (Linux) | VMware Workstation |
| **vmrun Path** | `/Applications/VMware Fusion.app/Contents/Library/vmrun` | `C:\Program Files (x86)\VMware\VMware Workstation\vmrun.exe` |
| **Debug Mode** | Optional via `NORIBEN_DEBUG` variable | None (uses `echo` for one command) |
| **Error Handling** | Exit code checks with `$?` | `ERRORLEVEL` checks with `goto` |
| **Malware Argument** | `$1` (positional parameter) | `%1` (batch parameter) |
| **ZIP Command** | `zip.exe` (GnuWin32 on Windows guest) | `zip.exe` (typically from Tools directory) |
| **Configuration Method** | Environment variables in script header | Environment variables in script header |

**Sources:** [NoribenSandbox.sh:1-55](), [NoribenSandbox.bat:1-50]()

---

## NoribenSandbox.sh - Unix/macOS Shell Script

### Script Structure

The bash script [NoribenSandbox.sh:1-55]() is designed for Unix-like environments, with default paths configured for VMware Fusion on macOS.

```mermaid
graph TB
    subgraph "Script Configuration [Lines 9-18]"
        NORIBEN_DEBUG["NORIBEN_DEBUG<br/>Debug flag"]
        DELAY["DELAY<br/>Execution timeout (seconds)"]
        VMRUN["VMRUN<br/>Path to vmrun executable"]
        VMX["VMX<br/>Path to .vmx file"]
        VM_SNAPSHOT["VM_SNAPSHOT<br/>Snapshot name"]
        VM_USER["VM_USER<br/>Guest username"]
        VM_PASS["VM_PASS<br/>Guest password"]
        NORIBEN_PATH["NORIBEN_PATH<br/>Noriben.py path in guest"]
        ZIP_PATH["ZIP_PATH<br/>zip.exe path in guest"]
        LOG_PATH["LOG_PATH<br/>Output directory in guest"]
    end
    
    subgraph "Main Execution Flow [Lines 21-52]"
        ARG_CHECK["Argument Validation<br/>$1 malware file"]
        REVERT["vmrun revertToSnapshot<br/>Line 31"]
        START["vmrun start<br/>Line 34"]
        COPY_IN["vmrun copyFileFromHostToGuest<br/>Line 37"]
        EXECUTE["vmrun runProgramInGuest<br/>Python + Noriben.py<br/>Line 40"]
        ZIP["vmrun runProgramInGuest<br/>zip.exe compression<br/>Line 47"]
        COPY_OUT["vmrun copyFileFromGuestToHost<br/>Line 52"]
    end
    
    ARG_CHECK --> REVERT
    REVERT --> START
    START --> COPY_IN
    COPY_IN --> EXECUTE
    EXECUTE --> ZIP
    ZIP --> COPY_OUT
    
    NORIBEN_DEBUG -.->|"Enables debug output"| EXECUTE
    DELAY -.->|"-t argument"| EXECUTE
    VMRUN -.->|"Used by all"| REVERT
    VMX -.->|"VM identifier"| REVERT
```

**Sources:** [NoribenSandbox.sh:9-52]()

### Configuration Variables

All configuration is performed by editing environment variables at [NoribenSandbox.sh:9-18]():

| Variable | Default Value | Purpose |
|----------|---------------|---------|
| `NORIBEN_DEBUG` | Empty string | When set (non-empty), prints debug commands before execution |
| `DELAY` | `10` | Timeout in seconds passed to Noriben.py `-t` argument |
| `VMRUN` | `/Applications/VMware Fusion.app/Contents/Library/vmrun` | Full path to vmrun executable (macOS default) |
| `VMX` | `~/VMs/Win7_VICTIM.vmwarevm/Win7_VICTIM.vmx` | Path to target VM configuration file |
| `VM_SNAPSHOT` | `"Baseline"` | Name of clean snapshot to revert to |
| `VM_USER` | `Admin` | Guest OS username for authentication |
| `VM_PASS` | `password` | Guest OS password for authentication |
| `NORIBEN_PATH` | `C:\\Documents and Settings\\$VM_USER\\Desktop\\Noriben.py` | Location of Noriben.py in guest |
| `ZIP_PATH` | `C:\\gnuwin32\\bin\\zip.exe` | Location of zip utility in guest |
| `LOG_PATH` | `C:\\Noriben_Logs` | Output directory for Noriben results in guest |

**Note:** Linux users must update `VMRUN` to point to VMware Workstation's vmrun location (typically `/usr/bin/vmrun` or `/usr/lib/vmware/bin/vmrun`).

**Sources:** [NoribenSandbox.sh:9-18]()

### Key Implementation Details

#### Argument Handling
[NoribenSandbox.sh:21-27]() validates that a malware file path is provided and exists:

```bash
MALWAREFILE=$1
if [ ! -f $1 ]; then
    echo "Please provide executable filename as an argument."
    echo "For example:"
    echo "$0 ~/malware/ef8188aa1dfa2ab07af527bab6c8baf7"
    exit
fi
```

#### Debug Mode
When `NORIBEN_DEBUG` is set to any non-empty value, the script prints each vmrun command before execution [NoribenSandbox.sh:30]():

```bash
if [ ! -z $NORIBEN_DEBUG ]; then echo "$VMRUN" -T ws revertToSnapshot "$VMX" $VM_SNAPSHOT; fi
```

#### Error Detection
The script checks exit codes after critical operations [NoribenSandbox.sh:41-44](), [NoribenSandbox.sh:48-51]():

```bash
if [ $? -gt 0 ]; then
    echo "[!] File did not execute in VM correctly."
    exit
fi
```

The ZIP operation specifically checks for exit code 12 (no files found) to detect analysis failures.

**Sources:** [NoribenSandbox.sh:21-52]()

---

## NoribenSandbox.bat - Windows Batch Script

### Script Structure

The Windows batch script [NoribenSandbox.bat:1-50]() provides equivalent functionality using Windows Command Prompt syntax.

```mermaid
graph TB
    subgraph "Script Configuration [Lines 12-22]"
        DELAY_BAT["DELAY<br/>Execution timeout"]
        CWD["CWD<br/>Current working directory"]
        VMRUN_BAT["VMRUN<br/>vmrun.exe path"]
        VMX_BAT["VMX<br/>.vmx file path"]
        VM_SNAPSHOT_BAT["VM_SNAPSHOT<br/>Snapshot name"]
        VM_USER_BAT["VM_USER<br/>Guest username"]
        VM_PASS_BAT["VM_PASS<br/>Guest password"]
        FILENAME["FILENAME<br/>%~nx1 (name+ext)"]
        NORIBEN_PATH_BAT["NORIBEN_PATH<br/>Noriben.py path"]
        LOG_PATH_BAT["LOG_PATH<br/>Output directory"]
        ZIP_PATH_BAT["ZIP_PATH<br/>zip.exe path"]
    end
    
    subgraph "Main Execution [Lines 26-36]"
        ARG_CHECK_BAT["Argument Check<br/>%1 validation"]
        REVERT_BAT["vmrun revertToSnapshot<br/>Line 26"]
        START_BAT["vmrun start<br/>Line 27"]
        COPY_IN_BAT["vmrun copyFileFromHostToGuest<br/>Line 28"]
        EXECUTE_BAT["vmrun runProgramInGuest<br/>Python + Noriben.py<br/>Line 30"]
        ZIP_BAT["vmrun runProgramInGuest<br/>zip.exe compression<br/>Line 35"]
        COPY_OUT_BAT["vmrun copyFileFromGuestToHost<br/>Line 36"]
    end
    
    subgraph "Error Handling [Lines 31, 39-41]"
        ERROR_CHECK["ERRORLEVEL check"]
        ERROR_LABEL[":ERROR1 label<br/>Error message"]
    end
    
    ARG_CHECK_BAT --> REVERT_BAT
    REVERT_BAT --> START_BAT
    START_BAT --> COPY_IN_BAT
    COPY_IN_BAT --> EXECUTE_BAT
    EXECUTE_BAT --> ERROR_CHECK
    ERROR_CHECK -->|"ERRORLEVEL==1"| ERROR_LABEL
    ERROR_CHECK -->|"Success"| ZIP_BAT
    ZIP_BAT --> COPY_OUT_BAT
```

**Sources:** [NoribenSandbox.bat:8-50]()

### Configuration Variables

Configuration variables are set at [NoribenSandbox.bat:12-22]():

| Variable | Default Value | Purpose |
|----------|---------------|---------|
| `DELAY` | `10` | Timeout in seconds for Noriben execution |
| `CWD` | `%CD%` | Current working directory (captured at runtime) |
| `VMRUN` | `"C:\Program Files (x86)\VMware\VMware Workstation\vmrun.exe"` | Path to vmrun executable |
| `VMX` | `"e:\VMs\WinXP_Malware\WinXP_Malware.vmx"` | Path to VM configuration file |
| `VM_SNAPSHOT` | `"Baseline"` | Clean snapshot name |
| `VM_USER` | `Administrator` | Guest username |
| `VM_PASS` | `password` | Guest password |
| `FILENAME` | `%~nx1` | Extracted filename from argument (name + extension) |
| `NORIBEN_PATH` | `"C:\Documents and Settings\%VM_USER%\Desktop\Noriben.py"` | Noriben.py location in guest |
| `LOG_PATH` | `"C:\Noriben_Logs"` | Output directory in guest |
| `ZIP_PATH` | `"C:\Tools\zip.exe"` | zip utility location in guest |

**Sources:** [NoribenSandbox.bat:12-22]()

### Key Implementation Details

#### Argument Validation and Help
[NoribenSandbox.bat:9-10]() checks for argument presence and file existence, directing to help text at [NoribenSandbox.bat:43-47]() if invalid:

```batch
if "%1"=="" goto HELP
if not exist "%1" goto HELP
```

#### Label-Based Flow Control
The script uses batch labels for flow control [NoribenSandbox.bat:39-49]():

- `:ERROR1` - Displays error message when Noriben execution fails
- `:HELP` - Shows usage instructions
- `:END` - Script termination point

#### Error Detection
[NoribenSandbox.bat:31]() checks `ERRORLEVEL` after Noriben execution:

```batch
if %ERRORLEVEL%==1 goto ERROR1
```

This captures failures in the guest execution and prevents attempting to retrieve non-existent results.

#### Echo Statement
[NoribenSandbox.bat:29]() includes a single `echo` statement that displays the Noriben execution command, providing visibility into the most critical operation.

**Sources:** [NoribenSandbox.bat:9-10](), [NoribenSandbox.bat:29-47]()

---

## Execution Workflow Comparison

Both scripts implement the same six-step workflow with platform-specific syntax:

```mermaid
sequenceDiagram
    participant User as "User<br/>(Host)"
    participant Script as "NoribenSandbox<br/>(.sh or .bat)"
    participant vmrun as "vmrun<br/>(VMware CLI)"
    participant VM as "Guest VM<br/>(Windows)"
    participant Noriben as "Noriben.py<br/>(in Guest)"
    
    User->>Script: "Execute with malware path"
    activate Script
    
    Note over Script: "Parse argument<br/>Extract filename"
    
    Script->>vmrun: "revertToSnapshot [Line 31 .sh / Line 26 .bat]"
    vmrun->>VM: "Reset to Baseline snapshot"
    
    Script->>vmrun: "start [Line 34 .sh / Line 27 .bat]"
    vmrun->>VM: "Power on VM"
    
    Script->>vmrun: "copyFileFromHostToGuest [Line 37 .sh / Line 28 .bat]"
    vmrun->>VM: "Transfer to C:\\Malware\\malware.exe"
    
    Script->>vmrun: "runProgramInGuest<br/>Python.exe + Noriben.py<br/>[Line 40 .sh / Line 30 .bat]"
    vmrun->>VM: "Execute command"
    VM->>Noriben: "Launch with --cmd C:\\Malware\\Malware.exe"
    activate Noriben
    
    Note over Noriben,VM: "Analysis runs for DELAY seconds<br/>Results written to LOG_PATH"
    
    Noriben-->>VM: "Analysis complete"
    deactivate Noriben
    VM-->>vmrun: "Exit code"
    vmrun-->>Script: "Return status"
    
    alt "Execution Failed"
        Script-->>User: "Error message + exit"
    end
    
    Script->>vmrun: "runProgramInGuest zip.exe<br/>[Line 47 .sh / Line 35 .bat]"
    vmrun->>VM: "Compress LOG_PATH to C:\\NoribenReports.zip"
    
    Script->>vmrun: "copyFileFromGuestToHost<br/>[Line 52 .sh / Line 36 .bat]"
    vmrun->>VM: "Retrieve ZIP archive"
    VM-->>Script: "NoribenReports_<filename>.zip"
    
    deactivate Script
    Script-->>User: "ZIP file in current directory"
```

**Sources:** [NoribenSandbox.sh:31-52](), [NoribenSandbox.bat:26-36]()

---

## vmrun Command Mapping

Both scripts use identical vmrun command patterns with different syntax. The following table maps the operations to actual commands:

| Operation | Shell Script Syntax | Batch Script Syntax | vmrun Arguments |
|-----------|---------------------|---------------------|-----------------|
| **Revert Snapshot** | `"$VMRUN" -T ws revertToSnapshot "$VMX" $VM_SNAPSHOT` | `%VMRUN% -T ws revertToSnapshot %VMX% %VM_SNAPSHOT%` | `-T ws`: VMware Workstation type |
| **Start VM** | `"$VMRUN" -T ws start "$VMX"` | `%VMRUN% -T ws start %VMX%` | Boots the VM to GUI mode |
| **Copy to Guest** | `"$VMRUN" -gu $VM_USER -gp $VM_PASS copyFileFromHostToGuest "$VMX" "$MALWAREFILE" C:\\Malware\\malware.exe` | `%VMRUN% -gu %VM_USER% -gp %VM_PASS% copyFileFromHostToGuest %VMX% "%1" C:\Malware\malware.exe` | `-gu`: guest username<br/>`-gp`: guest password |
| **Execute Program** | `"$VMRUN" -T ws -gu $VM_USER -gp $VM_PASS runProgramInGuest "$VMX" -activeWindow -interactive C:\\Python27\\Python.exe ...` | `%VMRUN% -T ws -gu %VM_USER% -gp %VM_PASS% runProgramInGuest %VMX% C:\Python27\Python.exe ...` | `-activeWindow -interactive`: visible execution (.sh only)<br/>Without these flags: hidden execution (.bat) |
| **Execute ZIP** | `"$VMRUN" -T ws -gu $VM_USER -gp $VM_PASS runProgramInGuest "$VMX" -activeWindow -interactive "$ZIP_PATH" -j C:\\NoribenReports.zip ...` | `%VMRUN% -T ws -gu %VM_USER% -gp %VM_PASS% runProgramInGuest %VMX% %ZIP_PATH% -j C:\NoribenReports.zip ...` | `-j`: junk paths (don't store directory structure) |
| **Copy from Guest** | `"$VMRUN" -gu $VM_USER -gp $VM_PASS copyFileFromGuestToHost "$VMX" C:\\NoribenReports.zip $PWD/...` | `%VMRUN% -gu %VM_USER% -gp %VM_PASS% copyFileFromGuestToHost %VMX% C:\NoribenReports.zip %CWD%\...` | Destination uses current directory |

**Key Differences:**
- **Shell script** [NoribenSandbox.sh:40]() uses `-activeWindow -interactive` flags for visible execution
- **Batch script** [NoribenSandbox.bat:30]() omits these flags, resulting in hidden execution
- **Shell script** [NoribenSandbox.sh:52]() uses `$PWD` for output path
- **Batch script** [NoribenSandbox.bat:36]() uses `%CWD%` captured at script start [NoribenSandbox.bat:13]()

**Sources:** [NoribenSandbox.sh:31-52](), [NoribenSandbox.bat:26-36]()

---

## Noriben.py Invocation

Both scripts invoke Noriben.py with identical command-line arguments. The complete command structure:

```
C:\Python27\Python.exe <NORIBEN_PATH> -d -t <DELAY> --cmd "C:\Malware\Malware.exe" --output <LOG_PATH>
```

**Argument breakdown:**
- `-d` - Debug mode (enables verbose logging in Noriben)
- `-t <DELAY>` - Timeout in seconds for malware execution
- `--cmd "C:\Malware\Malware.exe"` - Command to execute (the malware)
- `--output <LOG_PATH>` - Directory for output files

This maps to Noriben.py command-line interface documented in [Command-Line Interface](#3.1). Note that neither script supports additional Noriben arguments like `--yara`, `--hash`, or `--generalize` - users requiring these features should use [NoribenSandbox.py](#5.1).

**Sources:** [NoribenSandbox.sh:39-40](), [NoribenSandbox.bat:29-30]()

---

## Limitations and Trade-offs

### Feature Comparison with NoribenSandbox.py

The following features available in NoribenSandbox.py are **not available** in platform-specific scripts:

| Feature | NoribenSandbox.py | .sh / .bat Scripts |
|---------|-------------------|-------------------|
| VirtualBox support | ✓ (via `vm_hypervisor='vbox'`) | ✗ (VMware only) |
| Configuration file | ✓ (Noriben.config) | ✗ (edit script variables) |
| Recursive directory processing | ✓ (`--recursive` flag) | ✗ (single file only) |
| Custom Noriben arguments | ✓ (via `--nori_args`) | ✗ (fixed arguments) |
| Network share support | ✓ (`--server` flag) | ✗ (local file required) |
| Time-based naming | ✓ (`--time-based` flag) | ✗ (malware filename used) |
| Magic file handling | ✓ (`--magic` flag) | ✗ (no file type detection) |
| Screenshot capture | ✓ (`--screenshot` flag) | ✗ |
| Custom snapshot names | ✓ (multiple defined in config) | ✗ (single snapshot variable) |
| Error reporting | ✓ (noriben_errors dictionary) | ✗ (basic exit codes) |

**Sources:** [NoribenSandbox.sh:1-55](), [NoribenSandbox.bat:1-50]()

### When to Use Platform-Specific Scripts

**Advantages:**
- **Minimal dependencies**: No Python installation required on host system
- **Platform-native**: Use familiar shell syntax for system administrators
- **Simplicity**: Fewer lines of code, easier to understand and modify
- **Quick deployment**: Edit variables and run—no configuration file parsing

**Disadvantages:**
- **Limited functionality**: Single-file processing only
- **No VirtualBox**: VMware infrastructure required
- **Hard-coded arguments**: Cannot pass custom Noriben flags without editing script
- **No batch processing**: Must be called repeatedly for multiple samples

**Recommended use cases:**
- Quick one-off analysis when Python is unavailable
- Integration into existing shell-based automation
- Environments where Python dependencies are restricted
- Learning/understanding the VM automation workflow

For production deployments, recurring analysis workflows, or multi-sample processing, [NoribenSandbox.py](#5.1) is strongly recommended.

**Sources:** [NoribenSandbox.sh:1-55](), [NoribenSandbox.bat:1-50]()

---

## Configuration Best Practices

### Security Considerations

Both scripts store VM credentials in plaintext at [NoribenSandbox.sh:14-15]() and [NoribenSandbox.bat:17-18]():

```bash
VM_USER=Admin
VM_PASS=password
```

**Recommendations:**
1. Use dedicated analysis accounts with minimal privileges
2. Restrict script file permissions (`chmod 700` on Unix, NTFS ACLs on Windows)
3. Do not commit scripts with real credentials to version control
4. Consider using environment variables external to the script for sensitive values
5. Use snapshot isolation—even if credentials are compromised, reverting destroys the breach

### Path Configuration

**Windows Guest Paths** require proper escaping in shell scripts [NoribenSandbox.sh:16-18]():

```bash
NORIBEN_PATH="C:\\Documents and Settings\\$VM_USER\\Desktop\\Noriben.py"
ZIP_PATH=C:\\gnuwin32\\bin\\zip.exe
LOG_PATH=C:\\Noriben_Logs
```

**Batch script** [NoribenSandbox.bat:20-22]() uses native Windows path syntax:

```batch
set NORIBEN_PATH="C:\Documents and Settings\%VM_USER%\Desktop\Noriben.py"
set LOG_PATH="C:\Noriben_Logs"
set ZIP_PATH="C:\Tools\zip.exe"
```

Ensure paths match the actual locations in your guest VM. The `$VM_USER` / `%VM_USER%` variable allows dynamic path construction based on the configured username.

### VMX File Paths

**macOS** (VMware Fusion) [NoribenSandbox.sh:12]():
```bash
VMX=~/VMs/Win7_VICTIM.vmwarevm/Win7_VICTIM.vmx
```

**Windows** (VMware Workstation) [NoribenSandbox.bat:15]():
```batch
set VMX="e:\VMs\WinXP_Malware\WinXP_Malware.vmx"
```

Use absolute paths or paths relative to the user's home directory. Avoid spaces in VM names where possible, or ensure proper quoting.

**Sources:** [NoribenSandbox.sh:14-18](), [NoribenSandbox.bat:17-22]()

---

## Example Execution

### Unix/macOS Shell Script

```bash
# Set execute permissions (first time only)
chmod +x NoribenSandbox.sh

# Run analysis
./NoribenSandbox.sh ~/malware/sample.exe

# With debug output
NORIBEN_DEBUG=1 ./NoribenSandbox.sh ~/malware/sample.exe

# Output
NoribenReports_sample.exe.zip
```

The output ZIP archive is created in the current working directory (`$PWD`) and named `NoribenReports_<filename>.zip` based on [NoribenSandbox.sh:52]().

### Windows Batch Script

```batch
REM Run analysis
NoribenSandbox.bat C:\Malware\sample.exe

REM Output
NoribenReports_sample.exe.zip
```

The output ZIP archive is created in the current working directory (`%CWD%`) and named `NoribenReports_<filename>.zip` based on [NoribenSandbox.bat:36]().

### Output Archive Contents

The retrieved ZIP file contains all Noriben output files from the guest's `LOG_PATH` directory (see [Report Archives](#6.2) for detailed structure):

- `Noriben_<timestamp>.txt` - Human-readable report
- `Noriben_<timestamp>.csv` - Filtered CSV events
- `Noriben_<timestamp>_timeline.csv` - Chronological timeline
- `Noriben_<timestamp>.pml` - Raw Procmon log (if preserved)

**Sources:** [NoribenSandbox.sh:52](), [NoribenSandbox.bat:36]()

---

## Troubleshooting

### Common Issues

**Issue:** "Please provide executable filename as an argument"
- **Cause:** Script invoked without argument or file doesn't exist
- **Solution:** Verify file path and ensure file exists: `ls -l <path>` (Unix) or `dir <path>` (Windows)

**Issue:** "[!] File did not execute in VM correctly"
- **Cause:** Noriben.py execution failed in guest [NoribenSandbox.sh:41-44](), [NoribenSandbox.bat:39-41]()
- **Solution:** Check VM credentials, Python installation in guest, Noriben.py path
- **Debug:** Enable `NORIBEN_DEBUG` (.sh) or check the echoed command (.bat) to verify paths

**Issue:** "[!] ERROR: No files found in Noriben output folder to ZIP"
- **Cause:** ZIP operation returned exit code 12 [NoribenSandbox.sh:48-51]()
- **Solution:** Verify `LOG_PATH` directory exists and Noriben produced output files
- **Check:** Log into guest manually and inspect the output directory

**Issue:** "vmrun: command not found" or "'vmrun.exe' is not recognized"
- **Cause:** `VMRUN` path incorrect or VMware not installed
- **Solution:** Update `VMRUN` variable to point to correct vmrun location
- **Verify:** Run `"$VMRUN" list` (Unix) or `%VMRUN% list` (Windows) directly

**Issue:** ZIP file not created in current directory
- **Cause:** `copyFileFromGuestToHost` failed or path incorrect
- **Solution:** Check write permissions in current directory, verify guest ZIP was created

**Sources:** [NoribenSandbox.sh:21-52](), [NoribenSandbox.bat:9-46]()

---

## Migration Path to NoribenSandbox.py

Users starting with platform-specific scripts can migrate to the Python version for additional features:

**Configuration mapping:**

| Script Variable | Noriben.config Setting |
|-----------------|------------------------|
| `VMX` | `vmx = <path>` |
| `VM_SNAPSHOT` | `vm_snapshot = <name>` |
| `VM_USER` | `vm_user = <username>` |
| `VM_PASS` | `vm_pass = <password>` |
| `NORIBEN_PATH` | `guest_noriben_path = <path>` |
| `LOG_PATH` | `guest_log_path = <path>` |
| `DELAY` | Use `--timeout` flag on command line |
| N/A | `vm_hypervisor = vmw` (for VMware) |

**Equivalent command:**

```bash
# Shell/Batch script
./NoribenSandbox.sh ~/malware/sample.exe
NoribenSandbox.bat C:\Malware\sample.exe

# Python equivalent
python NoribenSandbox.py --file ~/malware/sample.exe
python NoribenSandbox.py --file C:\Malware\sample.exe
```

For recursive directory processing (not available in shell/batch scripts):

```bash
python NoribenSandbox.py --folder ~/malware --recursive
```

See [NoribenSandbox.py](#5.1) for complete command-line options.

**Sources:** [NoribenSandbox.sh:9-18](), [NoribenSandbox.bat:12-22]()

---

# Page: Post-Execution Scripts

# Post-Execution Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NoribenSandbox.py](NoribenSandbox.py)
- [postexec.txt](postexec.txt)

</details>



Post-execution scripts provide a mechanism for executing custom commands and collecting additional artifacts from the guest VM after malware analysis completes. This scripting system enables analysts to gather supplementary data, execute cleanup tasks, or perform environment-specific actions that extend beyond Noriben's core analysis capabilities.

**Scope**: This page documents the post-execution script format, available commands, execution workflow, and integration with the NoribenSandbox automation layer. For information about the broader sandbox automation system, see [Automated Sandbox System](#5). For details on the primary VM lifecycle, see [VM Lifecycle Management](#5.2).

---

## Overview

The post-execution script system executes a series of user-defined commands within the guest VM immediately after Noriben completes malware analysis but before results are retrieved. Scripts are plain text files containing one command per line, executed sequentially in the order specified.

**Key Characteristics**:
- Commands execute in the guest VM context with VM user credentials
- Execution occurs after Noriben analysis but before ZIP retrieval
- Script path specified via `--post` command-line argument
- Supports file collection, program execution, and timing control
- Failed commands generate warnings but do not halt execution

**Sources**: [NoribenSandbox.py:392-393](), [NoribenSandbox.py:472-533]()

---

## Command Reference

Post-execution scripts support four command types, each serving distinct purposes in the post-analysis workflow.

### Command Types

| Command | Syntax | Purpose | Wait Behavior |
|---------|--------|---------|---------------|
| `collect` | `collect <filepath>` | Copy file from guest to report archive | Synchronous |
| `exec` | `exec <executable> [args]` | Launch program in guest | Asynchronous (no wait) |
| `execwait` | `execwait <executable> [args]` | Launch program in guest | Synchronous (waits) |
| `sleep` | `sleep <seconds>` | Pause execution | Blocks for duration |

### Comment Support

Lines beginning with `#` are treated as comments and ignored during processing. Empty lines are also skipped.

**Sources**: [NoribenSandbox.py:472-533](), [postexec.txt:1-18]()

---

## Command Syntax and Behavior

### collect Command

The `collect` command extracts files from the guest VM and adds them to the analysis report archive. This is a multi-step process due to Windows security restrictions on direct ZIP operations against certain system files.

```mermaid
flowchart TD
    START["collect command parsed"] --> CHECK["fileExistsInGuest check"]
    CHECK -->|Not Found| ERROR1["Print warning, increment error_count"]
    CHECK -->|Found| COPY["xcopy to guest_log_path"]
    COPY -->|Failure| ERROR2["Print error, increment error_count"]
    COPY -->|Success| ZIP["Add to guest_temp_zip using guest_zip_path"]
    ZIP -->|Failure| ERROR3["Print error, increment error_count"]
    ZIP -->|Success| DONE["File included in report"]
    
    ERROR1 --> CONTINUE["Continue to next command"]
    ERROR2 --> CONTINUE
    ERROR3 --> CONTINUE
    DONE --> CONTINUE
```

**Execution Flow**:
1. Verify file exists in guest using `fileExistsInGuest` API
2. Copy file to `guest_log_path` using `xcopy.exe`
3. Add copied file to `guest_temp_zip` using `guest_zip_path` (zip.exe)

**Path Requirements**:
- Must specify absolute Windows path (e.g., `C:\windows\system32\drivers\etc\hosts`)
- Supports environment variables if they resolve in guest context
- Cannot collect directories directly (only individual files)

**Sources**: [NoribenSandbox.py:495-500](), [NoribenSandbox.py:534-573](), [postexec.txt:18]()

---

### exec and execwait Commands

Both commands launch executables in the guest VM but differ in their synchronization behavior.

```mermaid
flowchart LR
    PARSE["Parse command line<br/>(shlex.split)"] --> EXTRACT["Extract:<br/>cmd_type, cmd_path, cmd_args"]
    EXTRACT --> CHECK{"cmd_type?"}
    CHECK -->|"exec"| NOWAIT["Set -noWait flag"]
    CHECK -->|"execwait"| WAIT["No -noWait flag"]
    NOWAIT --> BUILD["Build: cmd_base + flag + path + args"]
    WAIT --> BUILD
    BUILD --> EXEC["execute() via vmrun/VBoxManage"]
    EXEC --> RETURN["Check return_code"]
```

**exec Behavior**:
- Launches program asynchronously
- Script continues immediately to next command
- Useful for starting background processes
- No guarantee program completes before VM snapshot/shutdown

**execwait Behavior**:
- Launches program synchronously
- Script waits for program exit (best effort)
- Blocks subsequent commands until completion
- Suitable for sequential operations or cleanup tasks

**Argument Parsing**:
- Uses `shlex.split()` for proper quote handling
- Supports paths with spaces when quoted
- Arguments passed directly to guest program

**Sources**: [NoribenSandbox.py:511-530](), [postexec.txt:12-13]()

---

### sleep Command

The `sleep` command introduces a delay in script execution, allowing time for background processes to complete or system state to stabilize.

**Syntax**: `sleep <seconds>`

**Behavior**:
- Blocks execution for specified duration
- Duration must be integer value
- Invalid durations (non-numeric) generate warning and are skipped
- Executes on host system (not guest)

**Common Use Cases**:
- Allow background malware processes to complete
- Wait for network connections to establish
- Let system settle before file collection
- Synchronize with time-based malware behavior

**Sources**: [NoribenSandbox.py:502-509](), [postexec.txt:15]()

---

## Integration with NoribenSandbox

The post-execution script system integrates into the NoribenSandbox workflow at a specific point in the analysis pipeline.

```mermaid
sequenceDiagram
    participant Script as NoribenSandbox.py
    participant VM as Guest VM
    participant Noriben as Noriben.py
    participant PostExec as postexec.txt
    
    Script->>VM: Copy malware sample
    Script->>VM: Execute Noriben.py
    activate Noriben
    Noriben->>Noriben: Run malware analysis
    Noriben->>VM: Write reports to guest_log_path
    deactivate Noriben
    
    alt --post specified
        Script->>PostExec: Open and parse script
        activate PostExec
        loop For each command
            PostExec->>Script: Parse command type
            alt collect
                Script->>VM: fileExistsInGuest check
                Script->>VM: xcopy to log path
                Script->>VM: Add to ZIP archive
            else exec/execwait
                Script->>VM: runProgramInGuest
                opt execwait
                    Script->>Script: Wait for completion
                end
            else sleep
                Script->>Script: time.sleep(N)
            end
        end
        deactivate PostExec
    end
    
    Script->>VM: ZIP all reports
    Script->>VM: Copy ZIP to host
```

**Execution Context**:
- Runs after Noriben analysis completes
- Executes before final ZIP creation and retrieval
- Uses same `cmd_base` as Noriben execution (includes VM credentials)
- Has access to all files created during analysis

**Command-Line Integration**:
```
--post <script_path>    Specify post-execution script file
```

**Sources**: [NoribenSandbox.py:392-393](), [NoribenSandbox.py:619]()

---

## Script Format and Processing

### File Format Specification

Post-execution scripts are UTF-8 encoded text files with the following characteristics:

```mermaid
flowchart TD
    START["Open script file<br/>(UTF-8 encoding)"] --> READ["Read line by line"]
    READ --> CHECKLEN{"Length > 1?"}
    CHECKLEN -->|No| SKIP1["Skip empty line"]
    CHECKLEN -->|Yes| CHECKCOM{"Starts with #?"}
    CHECKCOM -->|Yes| SKIP2["Skip comment"]
    CHECKCOM -->|No| PARSE["Parse command type"]
    
    PARSE --> ISCOLLECT{"collect?"}
    PARSE --> ISSLEEP{"sleep?"}
    PARSE --> ISEXEC{"exec/execwait?"}
    
    ISCOLLECT -->|Yes| DOCOLLECT["Execute collect"]
    ISSLEEP -->|Yes| DOSLEEP["Execute sleep"]
    ISEXEC -->|Yes| DOEXEC["Execute program"]
    
    PARSE --> UNKNOWN{"Unknown?"}
    UNKNOWN -->|Yes| SKIP3["Skip/Continue"]
    
    DOCOLLECT --> NEXT["Next line"]
    DOSLEEP --> NEXT
    DOEXEC --> NEXT
    SKIP1 --> NEXT
    SKIP2 --> NEXT
    SKIP3 --> NEXT
    
    NEXT --> READ
```

**Processing Rules**:
1. Lines processed sequentially from top to bottom
2. Empty lines (length ≤ 1) are skipped
3. Lines starting with `#` are treated as comments
4. Invalid command syntax generates warning but does not halt execution
5. Each command executes independently with individual error handling

**Sources**: [NoribenSandbox.py:485-532]()

---

## Error Handling and Tolerance

The post-execution script system implements resilient error handling to ensure partial failures do not prevent analysis completion.

### Error Handling Strategy

| Error Type | Behavior | Impact on `error_count` | Execution Flow |
|------------|----------|------------------------|----------------|
| File not found (collect) | Print warning | Increment | Continue |
| Copy failure (collect) | Print error | Increment | Continue |
| ZIP failure (collect) | Print error | Increment | Continue |
| Invalid sleep syntax | Print warning | No change | Skip command |
| Invalid exec syntax | Print warning | No change | Skip command |
| Program execution failure | Print error | No change | Continue |

**Global Error Tolerance**:
- `error_count` variable tracks cumulative errors across analysis
- Compared against `config['error_tolerance']` threshold
- Exceeding threshold terminates entire sandbox session
- Post-execution errors contribute to this count

**Sources**: [NoribenSandbox.py:46-62](), [NoribenSandbox.py:547-573]()

---

## Use Cases and Examples

### Example 1: Basic File Collection

This example demonstrates collecting common forensic artifacts from a Windows system:

```
# Collect network configuration artifacts
collect C:\windows\system32\drivers\etc\hosts
collect C:\windows\system32\config\sam
collect C:\windows\prefetch\malware.exe-*.pf

# Collect browser history
collect C:\Users\analyst\AppData\Local\Microsoft\Windows\History\History.IE5\index.dat
```

**Sources**: [postexec.txt:18]()

---

### Example 2: Sequential Program Execution

This example shows using `execwait` for sequential operations:

```
# Run system information gathering
execwait C:\windows\system32\ipconfig.exe /all > C:\output\ipconfig.txt
sleep 2
execwait C:\windows\system32\netstat.exe -ano > C:\output\netstat.txt
sleep 2

# Collect output files
collect C:\output\ipconfig.txt
collect C:\output\netstat.txt
```

---

### Example 3: Background Process Management

This example demonstrates launching cleanup processes without blocking:

```
# Start background cleanup
exec C:\windows\system32\cleanmgr.exe /sagerun:1

# Let process initialize
sleep 5

# Continue with other operations
execwait C:\tools\dump_memory.exe
collect C:\tools\memory.dmp

# Note: cleanmgr continues running in background
```

**Sources**: [postexec.txt:12-13]()

---

### Example 4: Registry Export

```
# Export registry keys of interest
execwait C:\windows\regedit.exe /e C:\output\run_keys.reg "HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Run"
sleep 1
collect C:\output\run_keys.reg
```

---

## Implementation Details

### Code Entities and Functions

The post-execution script system is implemented through two primary functions in `NoribenSandbox.py`:

```mermaid
graph TB
    subgraph "Entry Point"
        RUNFILE["run_file()<br/>[NoribenSandbox.py:160-443]"]
    end
    
    subgraph "Script Processing"
        RUNPOSTEXEC["run_postexec_script()<br/>[NoribenSandbox.py:472-532]"]
        COPYFILE["copy_file_to_zip()<br/>[NoribenSandbox.py:534-573]"]
    end
    
    subgraph "Execution Helpers"
        EXECUTE["execute()<br/>[NoribenSandbox.py:110-124]"]
        FILEEXISTS["file_exists()<br/>[NoribenSandbox.py:86-95]"]
    end
    
    subgraph "Configuration"
        CONFIG["config dict<br/>global variable"]
        CMDBASE["cmd_base<br/>vmrun/VBoxManage prefix"]
    end
    
    RUNFILE -->|"args.post exists"| RUNPOSTEXEC
    RUNPOSTEXEC -->|"collect command"| COPYFILE
    RUNPOSTEXEC -->|"exec/execwait"| EXECUTE
    COPYFILE --> EXECUTE
    COPYFILE --> CONFIG
    RUNPOSTEXEC --> CMDBASE
    RUNFILE --> FILEEXISTS
```

**Key Variables**:
- `cmd_base`: String containing hypervisor command prefix with VM credentials
- `config`: Global dictionary containing all configuration values from `Noriben.config`
- `error_count`: Global integer tracking cumulative errors across operations

**Configuration Dependencies**:
- `config['guest_log_path']`: Target directory for collected files
- `config['guest_temp_zip']`: Path to report ZIP archive in guest
- `config['guest_zip_path']`: Path to zip.exe in guest
- `config['vm_user']`, `config['vm_pass']`: Guest credentials for command execution

**Sources**: [NoribenSandbox.py:392-393](), [NoribenSandbox.py:472-532]()

---

## Command-Line Argument Parsing

The `shlex.split()` function handles complex command-line parsing for `exec` and `execwait` commands:

```mermaid
flowchart LR
    INPUT["exec or execwait line"] --> SHLEX["shlex.split(line, posix=False)"]
    SHLEX --> ITEMS["items list"]
    ITEMS --> IDX0["items[0] = cmd_type<br/>(exec or execwait)"]
    ITEMS --> IDX1["items[1] = cmd_path<br/>(executable path)"]
    ITEMS --> IDX2["items[2:] = cmd_args<br/>(space-joined arguments)"]
    
    IDX0 --> CHECK{"cmd_type?"}
    CHECK -->|exec| FLAG1["-noWait flag set"]
    CHECK -->|execwait| FLAG2["No -noWait flag"]
    
    IDX1 --> BUILD["Build command string"]
    IDX2 --> BUILD
    FLAG1 --> BUILD
    FLAG2 --> BUILD
```

**Parsing Example**:
```
Input:  execwait "C:\Program Files\Tool.exe" -arg1 "value with spaces"
Parse:  ['execwait', 'C:\\Program Files\\Tool.exe', '-arg1', 'value with spaces']
Result: cmd_type='execwait', cmd_path='C:\\Program Files\\Tool.exe', cmd_args='-arg1 "value with spaces"'
```

**Sources**: [NoribenSandbox.py:513-516]()

---

## Hypervisor Compatibility

Post-execution scripts execute commands using the same hypervisor abstraction layer as the main Noriben execution:

### VMware Execution

```
"{vmrun}" -T ws -gu {user} -gp {pass} runProgramInGuest {vmx} [-noWait] -interactive "{executable}" "{args}"
```

### VirtualBox Execution

```
"{vboxmanage}" guestcontrol {uuid} start --username {user} --password {pass} --exe "{executable}" -- "{args}"
```

**Note**: VirtualBox does not support the `-noWait` flag distinction. The `exec` vs `execwait` behavior may differ on VirtualBox platforms.

**Sources**: [NoribenSandbox.py:359-376](), [NoribenSandbox.py:521-526]()

---

## Best Practices

### Timing Considerations
- Use `sleep` commands between resource-intensive operations
- Allow 2-5 seconds after launching background processes
- Consider malware behavior timings when collecting artifacts

### Path Specifications
- Always use absolute paths in guest VM
- Escape backslashes properly in Windows paths
- Test file paths exist before deployment

### Error Recovery
- Design scripts to be idempotent where possible
- Critical collections should appear early in script
- Non-critical operations can use `exec` to avoid blocking

### Security Implications
- Scripts execute with VM user credentials
- Avoid exposing sensitive paths in script files
- Consider malware anti-analysis when executing additional tools

**Sources**: [NoribenSandbox.py:472-532](), [postexec.txt:1-18]()

---

# Page: Analysis Output and Reports

# Analysis Output and Reports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Noriben.py](Noriben.py)
- [Sample/Noriben_09_Apr_13__20_16_13_368000.csv](Sample/Noriben_09_Apr_13__20_16_13_368000.csv)
- [Sample/Noriben_09_Apr_13__20_16_13_368000.pml](Sample/Noriben_09_Apr_13__20_16_13_368000.pml)
- [Sample/Noriben_09_Apr_13__20_16_13_368000.txt](Sample/Noriben_09_Apr_13__20_16_13_368000.txt)

</details>



This document describes the output files generated by Noriben during malware analysis, their formats, structure, and how to interpret the results. It covers the transformation of raw Procmon data into human-readable reports, enrichment with external intelligence, and the packaging of results for distribution.

For information about configuring output settings (paths, file naming, enrichment options), see [Configuration System](#4). For details on the analysis pipeline that produces these outputs, see [Analysis Pipeline](#3.2).

---

## Output Generation Overview

Noriben transforms raw Procmon capture data through multiple stages to produce structured, filtered, and enriched analysis reports. The process generates several complementary output formats, each optimized for different analysis workflows.

### Report Generation Pipeline

```mermaid
flowchart LR
    subgraph Procmon["Procmon Output"]
        PML["PML File<br/>(Binary Format)<br/>Noriben_*.pml"]
    end
    
    subgraph Conversion["process_pml_to_csv()"]
        PROCMON_EXE["procmon.exe<br/>/OpenLog /SaveAs"]
        CSV_RAW["Raw CSV<br/>All Events"]
    end
    
    subgraph Parsing["parse_csv()"]
        CSV_READER["csv.DictReader<br/>Line-by-line"]
        FILTER["approvelist_scan()<br/>Filter Events"]
        CATEGORIZE["Categorize by<br/>Operation Type"]
    end
    
    subgraph Enrichment["Data Enrichment"]
        HASH["hash_file()<br/>MD5/SHA1/SHA256"]
        YARA_SCAN["yara_filescan()<br/>Pattern Matching"]
        VT["virustotal_query_hash()<br/>Reputation Check"]
    end
    
    subgraph Outputs["Final Reports"]
        TXT["Text Report<br/>Noriben_*.txt"]
        CSV_OUT["Timeline CSV<br/>Noriben_*_timeline.csv"]
        VT_JSON["VirusTotal Data<br/>Noriben_*.vt.json"]
        DEBUG["Debug Log<br/>Noriben_*_debug.txt"]
    end
    
    PML --> PROCMON_EXE
    PROCMON_EXE --> CSV_RAW
    CSV_RAW --> CSV_READER
    CSV_READER --> FILTER
    FILTER --> CATEGORIZE
    
    CATEGORIZE --> HASH
    CATEGORIZE --> YARA_SCAN
    CATEGORIZE --> VT
    
    HASH --> TXT
    YARA_SCAN --> TXT
    VT --> TXT
    
    CATEGORIZE --> CSV_OUT
    VT --> VT_JSON
    CATEGORIZE --> DEBUG
```

**Sources:** [Noriben.py:774-803](), [Noriben.py:850-1153]()

---

## Report Formats

### File Naming Convention

All output files follow a consistent naming pattern generated by the `get_session_name()` function:

```
Noriben_<timestamp>.ext
```

Where `<timestamp>` format is: `DD_Mon_YY__HH_MM_FFFFFF` (e.g., `09_Apr_13__20_16_13_368000`)

**Sources:** [Noriben.py:723-730]()

### Core Output Files

| File Type | Extension | Description | Generator |
|-----------|-----------|-------------|-----------|
| **Binary Log** | `.pml` | Raw Procmon binary capture | Procmon.exe |
| **CSV Log** | `.csv` | Converted event log (all fields) | `process_pml_to_csv()` |
| **Text Report** | `.txt` | Human-readable analysis summary | `parse_csv()` |
| **Timeline CSV** | `_timeline.csv` | Chronological event sequence | `parse_csv()` |
| **VirusTotal Data** | `.vt.json` | Full VT API responses (debug mode) | `parse_csv()` |
| **Debug Log** | `_debug.txt` | Execution trace (debug mode) | `log_debug()` |

**Sources:** [Noriben.py:1083-1151]()

---

## Text Report Structure

The primary analysis output is a structured text file with multiple sections. Each section aggregates related events and presents them in a readable format.

### Report Header

```mermaid
graph TD
    HEADER["Report Header"]
    VERSION["Version Banner<br/>-=] Sandbox Analysis Report<br/>generated by Noriben vX.X.X"]
    GITHUB["Repository Link<br/>-=] github.com/Rurik/Noriben"]
    CMDLINE["Command Line<br/>-=] Analysis of command line: ___"]
    TIMING["Timing Statistics"]
    EXEC_TIME["Execution time: X.XX seconds"]
    PROC_TIME["Processing time: X.XX seconds"]
    ANAL_TIME["Analysis time: X.XX seconds"]
    
    HEADER --> VERSION
    HEADER --> GITHUB
    HEADER --> CMDLINE
    HEADER --> TIMING
    TIMING --> EXEC_TIME
    TIMING --> PROC_TIME
    TIMING --> ANAL_TIME
```

**Sources:** [Noriben.py:1083-1096]()

### Report Sections

The text report is divided into five primary sections, each generated from categorized event lists:

```mermaid
graph TB
    subgraph Variables["Output Variables"]
        PROCESS_OUT["process_output[]<br/>Process execution events"]
        FILE_OUT["file_output[]<br/>File system operations"]
        REG_OUT["reg_output[]<br/>Registry modifications"]
        NET_OUT["net_output[]<br/>Network communications"]
        SERVERS["remote_servers[]<br/>Unique remote hosts"]
    end
    
    subgraph Sections["Report Sections"]
        PROC_SEC["Processes Created<br/>=================="]
        FILE_SEC["File Activity<br/>=================="]
        REG_SEC["Registry Activity<br/>=================="]
        NET_SEC["Network Traffic<br/>=================="]
        HOST_SEC["Unique Hosts<br/>=================="]
    end
    
    PROCESS_OUT --> PROC_SEC
    FILE_OUT --> FILE_SEC
    REG_OUT --> REG_SEC
    NET_OUT --> NET_SEC
    SERVERS --> HOST_SEC
```

**Sources:** [Noriben.py:861-866](), [Noriben.py:1098-1130]()

---

## Event Type Categorization

The `parse_csv()` function processes events based on the `Operation` field from Procmon and categorizes them into distinct output formats.

### Process Events

Captured when malware spawns child processes:

```mermaid
graph LR
    DETECT["Operation ==<br/>'Process Create'"]
    CHECK["Result == 'SUCCESS'"]
    FILTER["approvelist_scan()<br/>cmd_approvelist"]
    EXTRACT["Extract:<br/>- Command line<br/>- Child PID<br/>- Parent Process"]
    GENERALIZE["generalize_var()<br/>(if enabled)"]
    FORMAT["Format:<br/>[CreateProcess] parent:pid<br/>> 'cmdline' [Child PID: X]"]
    
    DETECT --> CHECK
    CHECK --> FILTER
    FILTER -->|Not Filtered| EXTRACT
    EXTRACT --> GENERALIZE
    GENERALIZE --> FORMAT
    FORMAT --> process_output
```

**Example Output:**
```
[CreateProcess] Explorer.EXE:1432 > "C:\Documents and Settings\Administrator\Desktop\hehda.exe" [Child PID: 2520]
[CreateProcess] hehda.exe:2520 > "C:\WINDOWS\system32\cmd.exe" [Child PID: 3444]
```

**Sources:** [Noriben.py:885-897]()

### File System Events

Captured operations include file creation, deletion, and modification:

```mermaid
graph TB
    subgraph Operations["File Operations"]
        CREATE["CreateFile<br/>(Result: SUCCESS)"]
        DELETE["SetDispositionInformationFile<br/>(Result: SUCCESS)"]
        RENAME["SetRenameInformationFile<br/>(Any Result)"]
    end
    
    subgraph Processing["Event Processing"]
        FILTER_FILE["approvelist_scan()<br/>file_approvelist"]
        TYPE_CHECK["os.path.isdir()<br/>Folder vs File"]
        HASH_CALC["hash_file()<br/>config['hash_type']"]
        HASH_CHECK["hashval in<br/>hash_approvelist"]
        YARA["yara_filescan()<br/>(if enabled)"]
        VT["virustotal_query_hash()<br/>(if enabled)"]
    end
    
    subgraph Output["Output Formats"]
        FOLDER["[CreateFolder]<br/>process:pid > path"]
        FILE["[CreateFile]<br/>process:pid > path<br/>[HASH: value][YARA][VT]"]
        DEL["[DeleteFile]<br/>process:pid > path"]
        REN["[RenameFile]<br/>process:pid > from => to"]
    end
    
    CREATE --> FILTER_FILE
    DELETE --> FILTER_FILE
    RENAME --> FILTER_FILE
    
    FILTER_FILE --> TYPE_CHECK
    TYPE_CHECK -->|Directory| FOLDER
    TYPE_CHECK -->|File| HASH_CALC
    HASH_CALC --> HASH_CHECK
    HASH_CHECK -->|Not in Approvelist| YARA
    YARA --> VT
    VT --> FILE
    
    FILTER_FILE -->|Delete| DEL
    FILTER_FILE -->|Rename| REN
```

**Example Output:**
```
[CreateFolder] hehda.exe:2520 > C:\RECYCLER\S-1-5-21-861567501-412668190-725345543-500\$fab110457830839344b58457ddd1f357\L
[CreateFile] hehda.exe:2520 > C:\RECYCLER\...\n [MD5: cfaddbb43ba973f8d15d7d2e50c63476]
[DeleteFile] cmd.exe:3444 > C:\Documents and Settings\Administrator\Desktop\hehda.exe
[RenameFile] malware.exe:1234 > C:\temp\original.dll => C:\temp\renamed.dll
```

**Sources:** [Noriben.py:899-969]()

### Registry Events

Captures registry modifications that indicate persistence mechanisms or configuration changes:

```mermaid
graph TB
    subgraph Operations["Registry Operations"]
        CREATE_KEY["RegCreateKey<br/>(Result: SUCCESS)"]
        SET_VALUE["RegSetValue<br/>(Result: SUCCESS)"]
        DELETE_VALUE["RegDeleteValue<br/>(Any Result)"]
        DELETE_KEY["RegDeleteKey<br/>(Any Result)"]
    end
    
    subgraph Processing["Filtering"]
        FILTER["approvelist_scan()<br/>reg_approvelist"]
    end
    
    subgraph Validation["RegSetValue Validation"]
        LENGTH_CHECK["Extract Length<br/>from Detail field"]
        LENGTH_INT["int(float(reg_length))<br/>> 0"]
        DATA_CHECK["'Data:' in Detail"]
        DATA_EXTRACT["Extract up to<br/>16 hex bytes"]
    end
    
    subgraph Output["Output Formats"]
        KEY["[RegCreateKey]<br/>process:pid > key_path"]
        VALUE["[RegSetValue]<br/>process:pid > key = data"]
        DEL_VAL["[RegDeleteValue]<br/>process:pid > key"]
        DEL_KEY["[RegDeleteKey]<br/>process:pid > key"]
    end
    
    CREATE_KEY --> FILTER
    SET_VALUE --> FILTER
    DELETE_VALUE --> FILTER
    DELETE_KEY --> FILTER
    
    FILTER -->|CreateKey| KEY
    FILTER -->|SetValue| LENGTH_CHECK
    LENGTH_CHECK --> LENGTH_INT
    LENGTH_INT --> DATA_CHECK
    DATA_CHECK --> DATA_EXTRACT
    DATA_EXTRACT --> VALUE
    
    FILTER -->|DeleteValue| DEL_VAL
    FILTER -->|DeleteKey| DEL_KEY
```

**Example Output:**
```
[RegCreateKey] hehda.exe:2520 > HKCU\Software\Classes\CLSID\{fbeb8a05-beee-4442-804e-409d6c4515e9}\InprocServer32
[RegSetValue] hehda.exe:2520 > HKCU\...\ThreadingModel = Both
[RegSetValue] hehda.exe:2520 > HKCU\...\(Default) = C:\RECYCLER\...\n.
[RegDeleteKey] services.exe:680 > HKLM\System\CurrentControlSet\Services\wscsvc
```

**Sources:** [Noriben.py:971-1023]()

### Network Events

Captures network communications including DNS queries and TCP/UDP connections:

```mermaid
graph LR
    subgraph Operations["Network Operations"]
        UDP_SEND["UDP Send"]
        UDP_RECV["UDP Receive"]
        TCP_SEND["TCP Send"]
        TCP_RECV["TCP Receive"]
    end
    
    subgraph Processing["Processing"]
        FILTER["approvelist_scan()<br/>net_approvelist"]
        PARSE["Parse server from<br/>Path field"]
        PROTO["protocol_replace()<br/>:https → :443<br/>:http → :80<br/>:domain → :53"]
        DEDUP["Check if outputtext<br/>not in net_output"]
        SERVER_EXTRACT["Extract IP/hostname<br/>before ':' port"]
        SERVER_DEDUP["server not in<br/>remote_servers"]
    end
    
    subgraph Output["Output Formats"]
        UDP_OUT["[UDP] process:pid<br/>> server:port"]
        TCP_OUT["[TCP] process:pid<br/>> server:port"]
        HOSTS["Unique Hosts List<br/>(sorted)"]
    end
    
    UDP_SEND --> FILTER
    UDP_RECV --> FILTER
    TCP_SEND --> FILTER
    TCP_RECV --> FILTER
    
    FILTER --> PARSE
    PARSE --> PROTO
    PROTO --> DEDUP
    DEDUP -->|Unique| UDP_OUT
    DEDUP -->|Unique| TCP_OUT
    
    UDP_OUT --> SERVER_EXTRACT
    TCP_OUT --> SERVER_EXTRACT
    SERVER_EXTRACT --> SERVER_DEDUP
    SERVER_DEDUP -->|New| HOSTS
```

**Example Output:**
```
[UDP] hehda.exe:2520 > google-public-dns-a.google.com:53
[TCP] hehda.exe:2520 > 50.22.196.70-static.reverse.softlayer.com:80
[UDP] services.exe:680 > 206.254.253.254:16471

Unique Hosts:
==================
50.22.196.70-static.reverse.softlayer.com
83.133.123.20
google-public-dns-a.google.com
```

**Sources:** [Noriben.py:1025-1078](), [Noriben.py:1125-1130]()

---

## CSV Output Format

The raw CSV file converted from PML contains all Procmon events with the following structure:

### CSV Schema

| Column | Description | Source |
|--------|-------------|--------|
| `Time of Day` | Timestamp with microsecond precision | Procmon capture time |
| `Process Name` | Executable filename | Monitored process |
| `PID` | Process identifier | Operating system |
| `Operation` | Procmon operation type | Procmon categorization |
| `Path` | Target of operation (file/registry/network) | Operation target |
| `Result` | Operation result status | API return value |
| `Detail` | Additional operation details | API parameters/data |

**Example:**
```csv
"Time of Day","Process Name","PID","Operation","Path","Result","Detail"
"8:16:15.6369170 PM","Explorer.EXE","1432","Process Create","C:\...\hehda.exe","SUCCESS","PID: 2520, Command line: ""C:\...\hehda.exe"" "
"8:16:19.3786343 PM","hehda.exe","2520","CreateFile","C:\RECYCLER\...\@","SUCCESS","Desired Access: Generic Write, Disposition: OpenIf..."
```

**Sources:** [Sample/Noriben_09_Apr_13__20_16_13_368000.csv:1]()

---

## Timeline CSV Format

The timeline CSV provides a chronological view optimized for temporal analysis. It is generated simultaneously with the text report.

### Timeline Schema

```mermaid
graph LR
    subgraph Columns["CSV Columns"]
        TIME["Timestamp<br/>(date_stamp)"]
        CATEGORY["Event Category<br/>Process/File/Registry/Network"]
        OPERATION["Operation Type<br/>CreateProcess/CreateFile/etc"]
        PROCESS["Process Name"]
        PID["Process ID"]
        DETAILS["Operation Details<br/>(varies by type)"]
    end
    
    TIME --> CATEGORY
    CATEGORY --> OPERATION
    OPERATION --> PROCESS
    PROCESS --> PID
    PID --> DETAILS
```

**Timeline Entry Examples:**

```csv
8:16:15.6369170,Process,CreateProcess,Explorer.EXE,1432,"C:\...\hehda.exe",2520
8:16:19.3786343,File,CreateFile,hehda.exe,2520,C:\RECYCLER\...\@,MD5,cfaddbb43ba973f8d15d7d2e50c63476,,
8:16:19.4170616,Registry,RegSetValue,hehda.exe,2520,HKCU\...\InprocServer32\(Default),= C:\RECYCLER\...\n.
8:16:19.2066062,Network,UDP Send,hehda.exe,2520,google-public-dns-a.google.com:53
```

**Generation Code Flow:**

```mermaid
graph TD
    PARSE_EVENT["Parse CSV event"]
    EXTRACT_TIME["Extract date_stamp<br/>from 'Time of Day'<br/>.split()[0].split('.')[0]"]
    CATEGORY["Determine category<br/>based on Operation"]
    BUILD_TL["Construct tl_text:<br/>'timestamp,category,operation,<br/>process,pid,details'"]
    APPEND["timeline.append(tl_text)"]
    
    PARSE_EVENT --> EXTRACT_TIME
    EXTRACT_TIME --> CATEGORY
    CATEGORY --> BUILD_TL
    BUILD_TL --> APPEND
```

**Sources:** [Noriben.py:882](), [Noriben.py:895-896](), [Noriben.py:910-913](), [Noriben.py:979-981](), [Noriben.py:1034-1037]()

---

## Enrichment Data

Noriben enhances raw event data with external intelligence sources. The enrichment process adds context that helps identify malicious behavior.

### Hash Calculation

Every created file is hashed using the configured algorithm:

```mermaid
graph LR
    FILE_EVENT["CreateFile<br/>Operation"]
    CHECK_EXISTS["File still exists?"]
    HASH_FUNC["hash_file()<br/>config['hash_type']"]
    HASH_TYPES["MD5/SHA1/SHA256<br/>hashlib.md5/sha1/sha256"]
    HASH_AL["Check against<br/>hash_approvelist"]
    FORMAT["Format: [HASH_TYPE: value]"]
    
    FILE_EVENT --> CHECK_EXISTS
    CHECK_EXISTS -->|Yes| HASH_FUNC
    HASH_FUNC --> HASH_TYPES
    HASH_TYPES --> HASH_AL
    HASH_AL -->|Not in list| FORMAT
    CHECK_EXISTS -->|No| NO_EXIST["[File no longer exists]"]
```

**Output Examples:**
```
[CreateFile] malware.exe:1234 > C:\temp\dropped.dll [MD5: 5d41402abc4b2a76b9719d911017c592]
[CreateFile] malware.exe:1234 > C:\temp\config.dat [SHA256: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855]
```

**Sources:** [Noriben.py:704-720](), [Noriben.py:916-929]()

### YARA Scanning

If YARA rules are configured, Noriben scans created files for pattern matches:

```mermaid
graph TB
    YARA_CHECK["config['yara_folder']<br/>and has_yara"]
    IMPORT["yara_import_rules()<br/>Load .yar files"]
    VALIDATE["yara_rule_check()<br/>Compile validation"]
    SCAN_FILE["yara_filescan()<br/>rules.match(file_path)"]
    MATCHES["matches found?"]
    FORMAT["Format: [YARA: rule1, rule2]"]
    
    YARA_CHECK -->|True| IMPORT
    IMPORT --> VALIDATE
    VALIDATE --> SCAN_FILE
    SCAN_FILE --> MATCHES
    MATCHES -->|Yes| FORMAT
```

**Output Example:**
```
[CreateFile] malware.exe:1234 > C:\temp\payload.exe [MD5: abc...] [YARA: Trojan_Generic, Ransomware_Wannacry]
```

**Sources:** [Noriben.py:580-641](), [Noriben.py:903-905]()

### VirusTotal Integration

If enabled, Noriben queries VirusTotal's API for reputation data:

```mermaid
graph TB
    VT_ENABLED["use_virustotal<br/>and has_internet"]
    VT_QUERY["virustotal_query_hash()<br/>hashval, path"]
    CACHED["hashval in<br/>vt_results?"]
    API_CALL["requests.post()<br/>VT API v2"]
    RATE_LIMIT["Status 204:<br/>Rate Limited"]
    NOT_FOUND["Status 404:<br/>Not in VT DB"]
    SUCCESS["Status 200:<br/>Response Code 1"]
    UPLOAD["virustotal_upload_file()<br/>Submit sample"]
    FORMAT["Format: [VT: X/Y]<br/>X=positives, Y=total"]
    RETRY["time.sleep(60)<br/>Retry"]
    
    VT_ENABLED -->|True| VT_QUERY
    VT_QUERY --> CACHED
    CACHED -->|Yes| RETURN_CACHED["Return cached result"]
    CACHED -->|No| API_CALL
    API_CALL --> RATE_LIMIT
    API_CALL --> NOT_FOUND
    API_CALL --> SUCCESS
    RATE_LIMIT --> RETRY
    NOT_FOUND --> UPLOAD
    UPLOAD --> RETRY
    SUCCESS --> FORMAT
```

**Output Example:**
```
[CreateFile] malware.exe:1234 > C:\temp\evil.exe [SHA256: abc...] [VT: 42/67]
```

**Sources:** [Noriben.py:434-557](), [Noriben.py:922-923]()

---

## Debug and Diagnostic Outputs

### Debug Log File

When `config['debug']` is enabled, Noriben generates a comprehensive debug log:

```mermaid
graph LR
    DEBUG_MODE["config['debug'] = True"]
    LOG_FUNC["log_debug(msg)"]
    BUFFER["debug_messages[]<br/>(before file set)"]
    DEBUG_FILE["debug_file variable<br/>set by main()"]
    LOGGING["logging.debug()<br/>writes to file"]
    
    DEBUG_MODE --> LOG_FUNC
    LOG_FUNC --> BUFFER
    BUFFER --> DEBUG_FILE
    DEBUG_FILE --> LOGGING
```

The debug log contains:
- Function entry/exit points
- Configuration values loaded
- Filter matching decisions
- YARA rule loading status
- VirusTotal API interactions
- Error tracebacks

**Sources:** [Noriben.py:321-354](), [Noriben.py:1146-1150]()

### VirusTotal JSON Dump

When debug mode is active and VirusTotal is enabled, full API responses are saved:

```mermaid
graph LR
    VT_SUCCESS["VirusTotal API<br/>successful query"]
    VT_DATA["data from<br/>http_response.json()"]
    VT_DUMP_LIST["vt_dump.append(data)"]
    DEBUG_CHECK["config['debug']<br/>and vt_dump"]
    JSON_FILE["Noriben_*.vt.json"]
    JSON_WRITE["json.dump()<br/>vt_dump to file"]
    
    VT_SUCCESS --> VT_DATA
    VT_DATA --> VT_DUMP_LIST
    VT_DUMP_LIST --> DEBUG_CHECK
    DEBUG_CHECK -->|True| JSON_FILE
    JSON_FILE --> JSON_WRITE
```

**Content:** Complete VirusTotal response objects including scan dates, scanner results, file metadata, and detection names.

**Sources:** [Noriben.py:544-546](), [Noriben.py:1139-1144]()

---

## Report Archive Structure

In automated sandbox mode, all outputs are packaged into a ZIP archive for retrieval from the guest VM.

### Archive Contents

```mermaid
graph TB
    ZIP["_NoribenReport.zip"]
    
    subgraph Contents["Archive Contents"]
        TXT_FILE["Noriben_*.txt<br/>Primary text report"]
        CSV_FILE["Noriben_*.csv<br/>Full event log"]
        TIMELINE["Noriben_*_timeline.csv<br/>Chronological view"]
        PML_FILE["Noriben_*.pml<br/>Binary Procmon log"]
        VT_FILE["Noriben_*.vt.json<br/>(if debug enabled)"]
        DEBUG_FILE["Noriben_*_debug.txt<br/>(if debug enabled)"]
    end
    
    ZIP --> TXT_FILE
    ZIP --> CSV_FILE
    ZIP --> TIMELINE
    ZIP --> PML_FILE
    ZIP --> VT_FILE
    ZIP --> DEBUG_FILE
```

### Archive Naming Convention

The archive is named using the malware sample's base filename:

```
<malware_basename>_NoribenReport.zip
```

Example: For malware file `suspicious.exe`, the archive is named `suspicious_NoribenReport.zip`

**Usage Context:** This archive is created by automation scripts (NoribenSandbox.py) and retrieved from the guest VM to the host system for analysis.

**Sources:** Based on automation layer behavior described in diagram annotations

---

## Error Reporting

### Error Accumulation

Events that cannot be properly parsed are captured in the error section:

```mermaid
graph LR
    PARSE_ERROR["Exception during<br/>event parsing"]
    INDEX_ERROR["IndexError"]
    CATCH["except IndexError:<br/>error_output.append()"]
    REPORT_CHECK["if error_output:"]
    ERROR_SECTION["ERRORS DETECTED section<br/>in text report"]
    
    PARSE_ERROR --> INDEX_ERROR
    INDEX_ERROR --> CATCH
    CATCH --> REPORT_CHECK
    REPORT_CHECK -->|Has errors| ERROR_SECTION
```

**Example Error Section:**
```
ERRORS DETECTED
The following items could not be parsed correctly:
"8:16:20.5260213 PM","services.exe","680","WriteFile","C:\WINDOWS\system32\config\AppEvent.Evt",...
```

**Sources:** [Noriben.py:1069-1072](), [Noriben.py:1132-1137]()

---

## Interpreting Report Output

### Identifying Malicious Indicators

The structured report format facilitates rapid identification of suspicious behavior patterns:

#### Process Injection/Hollowing
Look for unexpected child processes:
```
[CreateProcess] malware.exe:1234 > "C:\Windows\System32\svchost.exe -k netsvcs" [Child PID: 5678]
[CreateProcess] malware.exe:1234 > "C:\Windows\System32\cmd.exe /c taskkill..." [Child PID: 9012]
```

#### Persistence Mechanisms
Registry modifications in autorun locations:
```
[RegCreateKey] malware.exe:1234 > HKCU\Software\Microsoft\Windows\CurrentVersion\Run
[RegSetValue] malware.exe:1234 > HKCU\...\Run\UpdateService = C:\Users\Public\svchost.exe
```

#### File System Changes
Dropped files in suspicious locations:
```
[CreateFile] malware.exe:1234 > %AppData%\Microsoft\Windows\Templates\payload.dll [MD5: abc123...]
[CreateFile] malware.exe:1234 > %Temp%\~tmp8A3F.tmp [SHA256: def456...] [YARA: Trojan_Banker]
```

#### Network Communications
C2 beacon behavior:
```
[TCP] malware.exe:1234 > 192.0.2.42:8080
[UDP] malware.exe:1234 > 198.51.100.17:53
[TCP] malware.exe:1234 > malicious-domain.example.com:443
```

**Sources:** [Sample/Noriben_09_Apr_13__20_16_13_368000.txt:1-220]()

### Correlating Events

Use the timeline CSV to understand temporal relationships:

1. **Initial Execution:** Process Create event with original malware filename
2. **Immediate Actions:** Registry/File operations within first few seconds
3. **Staged Behavior:** Delayed execution via scheduled tasks or services
4. **Persistence Check:** Registry modifications after file drops

**Sources:** Based on analysis methodology

---

## Output File Locations

### Default Output Paths

By configuration, outputs are written to:

```
config['output_folder']  (default: script directory)
```

### Customizing Output Location

Set via configuration file or command-line:
```ini
[Noriben]
output_folder = C:\Analysis\Reports
```

Or via command-line argument (implementation-dependent):
```bash
python Noriben.py --output C:\Analysis\Reports --cmd malware.exe
```

**Sources:** [Noriben.py:1140-1144]() (file path construction)

---

## Working with Reports

### Batch Analysis with NoribenRead.py

For searching across multiple report archives, use the NoribenRead.py utility. See [NoribenRead.py](#7.1) for complete documentation.

### Re-analysis from Existing Logs

Noriben supports re-processing previously captured data with updated filters or enrichment settings:

```bash
# Re-analyze existing CSV with new filters
python Noriben.py --csv Noriben_existing.csv

# Re-analyze PML with updated Procmon filters
python Noriben.py --pml Noriben_existing.pml --filter new_filters.pmc
```

This regenerates reports without re-executing malware. See [Re-analyzing Existing Logs](#8.4) for details.

**Sources:** Command-line functionality from [Noriben.py:1174-1175]()

---

## Report Completeness Considerations

### Events Not Captured

Noriben relies on Procmon's capability. Events typically **not** captured:
- Kernel-mode driver operations (below Procmon's filter level)
- Direct hardware access (GPU, specialized peripherals)
- Memory-only operations (process memory writes without API calls)
- Cross-VM or network-level lateral movement

### Filter Impact

Approvelist filters reduce report size but may exclude legitimate malware activity if filters are too aggressive. Balance between:
- **Precision:** Fewer false positives (aggressive filtering)
- **Recall:** Fewer false negatives (minimal filtering)

See [Approvelist System](#4.2) for filter tuning guidance.

**Sources:** Based on system design limitations

---

## Summary

Noriben generates multiple output formats serving different analytical workflows:

| Format | Primary Use |
|--------|-------------|
| **Text Report** | Human analysis, initial triage |
| **Timeline CSV** | Temporal correlation, chronological analysis |
| **Raw CSV** | Custom parsing, integration with other tools |
| **PML File** | Re-analysis with Procmon GUI, archival |
| **VirusTotal JSON** | Detailed threat intelligence, IOC enrichment |
| **Debug Log** | Troubleshooting, development |

All outputs use consistent naming based on execution timestamps, facilitating correlation across files from the same analysis session.

---

# Page: Report Formats

# Report Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Noriben.py](Noriben.py)
- [Sample/Noriben_09_Apr_13__20_16_13_368000.csv](Sample/Noriben_09_Apr_13__20_16_13_368000.csv)
- [Sample/Noriben_09_Apr_13__20_16_13_368000.pml](Sample/Noriben_09_Apr_13__20_16_13_368000.pml)
- [Sample/Noriben_09_Apr_13__20_16_13_368000.txt](Sample/Noriben_09_Apr_13__20_16_13_368000.txt)

</details>



## Purpose and Scope

This document describes the structure and content of all output file formats generated by Noriben during malware analysis. Noriben produces multiple complementary report formats from the same Procmon capture, each optimized for different analysis workflows.

For information about how reports are packaged and retrieved in automated mode, see [Report Archives](#6.2). For guidance on analyzing report contents, see [Interpreting Results](#6.3).

---

## Overview of Output Formats

Noriben generates four primary output formats from a single analysis session:

| Format | Extension | Purpose | Primary Audience |
|--------|-----------|---------|------------------|
| Text Report | `.txt` | Human-readable structured summary | Analysts performing manual review |
| Filtered CSV | `.csv` | Procmon events after approvelist filtering | Tool integration and bulk processing |
| Timeline CSV | `_timeline.csv` | Chronological event sequence | Temporal analysis and correlation |
| Procmon Log | `.pml` | Raw binary capture from Procmon | Re-analysis with different filters |

All files share a common naming pattern: `Noriben_<timestamp>.<extension>` where timestamp follows the format `DD_MMM_YY__HH_MM_microseconds`.

**Sources:** [Noriben.py:723-731](), [Noriben.py:850-1153]()

---

## Report Generation Pipeline

```mermaid
flowchart TB
    subgraph "Procmon Capture"
        PM["Procmon.exe"]
        PML["PML File<br/>(Binary Log)"]
    end
    
    subgraph "Conversion Layer"
        CONV["process_pml_to_csv()<br/>Line 774"]
        RAWCSV["Raw CSV<br/>(All Events)"]
    end
    
    subgraph "Processing Layer"
        PARSE["parse_csv()<br/>Line 850"]
        FILTER["approvelist_scan()<br/>Line 750"]
        ENRICH["YARA + VT Integration"]
    end
    
    subgraph "Data Aggregation"
        PROC["process_output[]"]
        FILE["file_output[]"]
        REG["reg_output[]"]
        NET["net_output[]"]
        TL["timeline[]"]
    end
    
    subgraph "Output Generation"
        TXTGEN["Report Assembly<br/>Lines 1083-1137"]
        TXT[".txt Report"]
        CSV[".csv Report"]
        TIMELINE["_timeline.csv"]
    end
    
    PM -->|"Writes"| PML
    PML -->|"--OpenLog --saveas"| CONV
    CONV --> RAWCSV
    RAWCSV --> PARSE
    PARSE --> FILTER
    PARSE --> ENRICH
    
    PARSE -->|"Process Create"| PROC
    PARSE -->|"File Operations"| FILE
    PARSE -->|"Registry Operations"| REG
    PARSE -->|"Network Traffic"| NET
    PARSE -->|"All Events"| TL
    
    PROC --> TXTGEN
    FILE --> TXTGEN
    REG --> TXTGEN
    NET --> TXTGEN
    
    TXTGEN --> TXT
    RAWCSV --> CSV
    TL --> TIMELINE
```

**Sources:** [Noriben.py:774-803](), [Noriben.py:850-1153]()

---

## Text Report Format

The text report (`.txt`) is a structured, human-readable summary organized into thematic sections. This is the primary format for manual analysis.

### Report Structure

```mermaid
graph TB
    TXT["Text Report (.txt)"]
    
    HEADER["Header Section<br/>Lines 1083-1096"]
    PROC["Processes Created<br/>Lines 1098-1102"]
    FILE["File Activity<br/>Lines 1104-1109"]
    REG["Registry Activity<br/>Lines 1111-1116"]
    NET["Network Traffic<br/>Lines 1118-1123"]
    HOSTS["Unique Hosts<br/>Lines 1125-1130"]
    ERROR["Errors Section<br/>Lines 1132-1137"]
    
    TXT --> HEADER
    TXT --> PROC
    TXT --> FILE
    TXT --> REG
    TXT --> NET
    TXT --> HOSTS
    TXT --> ERROR
    
    HEADER --> META["Version Info<br/>Execution Time<br/>Processing Time<br/>Analysis Time"]
    
    PROC --> PCREATE["[CreateProcess] entries"]
    
    FILE --> FCREATE["[CreateFile]<br/>[CreateFolder]<br/>[DeleteFile]<br/>[RenameFile]"]
    
    REG --> ROPS["[RegCreateKey]<br/>[RegSetValue]<br/>[RegDeleteKey]<br/>[RegDeleteValue]"]
    
    NET --> NOPS["[TCP] [UDP]<br/>Send/Receive"]
```

### Header Section

The report begins with metadata about the analysis session:

```
-=] Sandbox Analysis Report generated by Noriben v{VERSION}
-=] https://github.com/Rurik/Noriben

-=] Analysis of command line: {exe_cmdline}
-=] Execution time: {time_exec} seconds
-=] Processing time: {time_process} seconds
-=] Analysis time: {time_analyze} seconds
```

**Sources:** [Noriben.py:1083-1096]()

### Event Sections

Each event type is presented in its own section with a consistent format:

#### Process Creation Format
```
[CreateProcess] {process_name}:{pid} > "{command_line}"	[Child PID: {child_pid}]
```

**Example:**
```
[CreateProcess] hehda.exe:2520 > "C:\WINDOWS\system32\cmd.exe"	[Child PID: 3444]
```

**Sources:** [Noriben.py:885-897]()

#### File Operations Format
```
[CreateFile] {process_name}:{pid} > {path}	[{hash_type}: {hash}]{yara_hits}{vt_results}
[CreateFolder] {process_name}:{pid} > {path}
[DeleteFile] {process_name}:{pid} > {path}
[RenameFile] {process_name}:{pid} > {from_path} => {to_path}
```

**Example:**
```
[CreateFile] hehda.exe:2520 > C:\RECYCLER\...\n	[MD5: cfaddbb43ba973f8d15d7d2e50c63476]
[CreateFile] malware.exe:1234 > C:\temp\evil.dll	[SHA256: abc123...] [YARA: Trojan.Generic] [VT: 45/70]
```

**Sources:** [Noriben.py:899-969]()

#### Registry Operations Format
```
[RegCreateKey] {process_name}:{pid} > {key_path}
[RegSetValue] {process_name}:{pid} > {key_path}  =  {data_preview}
[RegDeleteKey] {process_name}:{pid} > {key_path}
[RegDeleteValue] {process_name}:{pid} > {key_path}
```

**Example:**
```
[RegSetValue] hehda.exe:2520 > HKCU\Software\Classes\CLSID\...\ThreadingModel  =  Both
```

**Sources:** [Noriben.py:971-1023]()

#### Network Traffic Format
```
[TCP] {process_name}:{pid} > {remote_host}:{port}
[TCP] {remote_host}:{port} > {process_name}:{pid}
[UDP] {process_name}:{pid} > {remote_host}:{port}
[UDP] {remote_host}:{port} > {process_name}:{pid}
```

**Example:**
```
[TCP] hehda.exe:2520 > 50.22.196.70-static.reverse.softlayer.com:80
[UDP] hehda.exe:2520 > google-public-dns-a.google.com:53
```

**Sources:** [Noriben.py:1025-1067]()

#### Unique Hosts Section

A deduplicated, sorted list of all remote hosts contacted during analysis:

```
Unique Hosts:
==================
50.22.196.70-static.reverse.softlayer.com
83.133.123.20
google-public-dns-a.google.com
```

**Sources:** [Noriben.py:1074-1078](), [Noriben.py:1126-1130]()

---

## Filtered CSV Report Format

The CSV report contains Procmon events that passed through approvelist filtering but retains the original Procmon column structure for tool compatibility.

### CSV Structure

The filtered CSV uses the standard Procmon format with UTF-8 BOM encoding:

| Column | Description | Example |
|--------|-------------|---------|
| `Time of Day` | Event timestamp | `8:16:19.2066062 PM` |
| `Process Name` | Executing process | `hehda.exe` |
| `PID` | Process identifier | `2520` |
| `Operation` | Procmon operation type | `CreateFile`, `RegSetValue`, `TCP Send` |
| `Path` | Target path or endpoint | `C:\RECYCLER\...`, `HKLM\SOFTWARE\...` |
| `Result` | Operation result | `SUCCESS`, `NAME NOT FOUND` |
| `Detail` | Additional operation details | `Length: 31`, `Type: REG_SZ, Data: ...` |

### CSV Generation

Unlike the text report, the CSV is generated directly by Procmon's export functionality with approvelist filters applied:

```mermaid
flowchart LR
    PML["PML File"]
    PMC["ProcmonConfiguration.pmc<br/>(Optional Filters)"]
    PROCMON["Procmon.exe<br/>/OpenLog /SaveAs"]
    CSV["Filtered CSV"]
    
    PML -->|"Input"| PROCMON
    PMC -.->|"LoadConfig"| PROCMON
    PROCMON -->|"Export"| CSV
```

**Command line used:**
```
"{procmon}" /OpenLog "{pml_file}" /SaveApplyFilter /saveas "{csv_file}" /LoadConfig "{pmc_file}"
```

**Sources:** [Noriben.py:774-803](), [Noriben.py:793-795]()

### CSV Parsing

The CSV is read using Python's `csv.DictReader` for field access by column name:

```python
csv_file_handle = open(csv_file, newline='', encoding='utf-8-sig')
reader = csv.DictReader(csv_file_handle)

for original_line in reader:
    field = original_line
    date_stamp = field['Time of Day'].split()[0].split('.')[0]
    
    if field['Operation'] == 'Process Create' and field['Result'] == 'SUCCESS':
        cmdline = field['Detail'].split('Command line: ')[1]
        # ... process event
```

**Sources:** [Noriben.py:874-877]()

---

## Timeline CSV Report Format

The timeline report (`_timeline.csv`) provides a chronological view of all filtered events in a simplified, parser-friendly format.

### Timeline Structure

```mermaid
graph TB
    subgraph "Timeline CSV Columns"
        TS["Timestamp<br/>(Date only)"]
        CAT["Category<br/>(Process/File/Registry/Network)"]
        OP["Operation Type"]
        PROC["Process Name"]
        PID["Process ID"]
        DATA["Operation-Specific Data"]
    end
    
    TL["Timeline Entry"] --> TS
    TL --> CAT
    TL --> OP
    TL --> PROC
    TL --> PID
    TL --> DATA
    
    DATA --> PDATA["Process: Command line, Child PID"]
    DATA --> FDATA["File: Path, Hash, YARA, VT"]
    DATA --> RDATA["Registry: Key/Value Path, Data"]
    DATA --> NDATA["Network: Remote endpoint"]
```

### Timeline Format Examples

Each event type has a specific CSV format:

**Process Creation:**
```csv
8:16:15,Process,CreateProcess,Explorer.EXE,1432,"C:\...\hehda.exe",2520
```
Format: `{timestamp},Process,CreateProcess,{proc_name},{pid},{cmdline},{child_pid}`

**File Operations:**
```csv
8:16:19,File,CreateFile,hehda.exe,2520,C:\RECYCLER\...\n,MD5,cfaddbb43ba973f8d15d7d2e50c63476,,
```
Format: `{timestamp},File,{operation},{proc_name},{pid},{path},{hash_type},{hash},{yara},{vt}`

**Registry Operations:**
```csv
8:16:19,Registry,RegSetValue,hehda.exe,2520,HKCU\Software\...,  =  Both
```
Format: `{timestamp},Registry,{operation},{proc_name},{pid},{path},{data}`

**Network Operations:**
```csv
8:16:19,Network,TCP Send,hehda.exe,2520,50.22.196.70-static.reverse.softlayer.com:80
```
Format: `{timestamp},Network,{operation},{proc_name},{pid},{endpoint}`

**Sources:** [Noriben.py:895-896](), [Noriben.py:930-933](), [Noriben.py:999-1000](), [Noriben.py:1054-1055]()

### Timeline Generation Code

Timeline entries are appended throughout the parsing process:

```python
timeline = []

# Process event
tl_text = '{},Process,CreateProcess,{},{},{},{}'.format(
    date_stamp, field['Process Name'], field['PID'], cmdline.replace('"', ''), child_pid)
timeline.append(tl_text)

# File event
tl_text = '{},File,CreateFile,{},{},{},{},{},{},{}'.format(
    date_stamp, field['Process Name'], field['PID'], path,
    config['hash_type'], hashval, yara_hits, av_hits)
timeline.append(tl_text)
```

**Sources:** [Noriben.py:865](), [Noriben.py:895-896](), [Noriben.py:910-912]()

---

## Raw Procmon Log Format

The PML (Process Monitor Log) file is Procmon's native binary format containing the complete, unfiltered event stream.

### PML Characteristics

| Property | Description |
|----------|-------------|
| Format | Proprietary binary format |
| Size | Can range from MB to GB depending on capture duration |
| Contents | All system events captured by Procmon driver |
| Filtering | No filtering applied; raw kernel-level data |
| Tools | Only readable by Procmon.exe or ProcDOT |

### PML Generation

The PML is created during live capture:

```python
def launch_procmon_capture(procmonexe, pml_file, pmc_file):
    cmdline = '"{}" /BackingFile "{}" /Quiet /Minimized'.format(procmonexe, pml_file)
    if use_pmc and file_exists(pmc_file):
        cmdline += ' /LoadConfig "{}"'.format(pmc_file)
    subprocess.Popen(cmdline)
```

**Sources:** [Noriben.py:805-824]()

### PML to CSV Conversion

Procmon's command-line interface converts PML to CSV:

```mermaid
flowchart LR
    PML["PML File<br/>(Binary)"]
    PROCMON["Procmon.exe<br/>/OpenLog"]
    PMC["ProcmonConfiguration.pmc<br/>(Optional)"]
    CSV["CSV File<br/>(UTF-8)"]
    
    PML --> PROCMON
    PMC -.->|"Apply Filters"| PROCMON
    PROCMON --> CSV
    
    style PML fill:#f9f9f9
    style CSV fill:#f9f9f9
```

**Conversion command:**
```
"{procmon}" /OpenLog "{pml_file}" /SaveApplyFilter /saveas "{csv_file}" /LoadConfig "{pmc_file}"
```

**Sources:** [Noriben.py:774-803]()

### Re-analysis with PML Files

PML files enable re-analysis with different filters or enrichment options using the `--pml` flag:

```bash
python Noriben.py --pml existing_capture.pml --output new_output_dir
```

This regenerates all report formats without re-executing malware.

**Sources:** [Noriben.py:175]() (command-line argument), [Noriben.py:774-803]()

---

## Additional Debug Outputs

### VirusTotal JSON Dump

When `debug = True` and VirusTotal integration is enabled, full VT API responses are saved:

**Filename:** `Noriben_{timestamp}.vt.json`

**Structure:**
```json
[
  {
    "scan_id": "abc123...",
    "sha256": "def456...",
    "positives": 45,
    "total": 70,
    "scans": {
      "Kaspersky": {"detected": true, "result": "Trojan.Win32.Generic"},
      "Microsoft": {"detected": true, "result": "Trojan:Win32/Wacatac"}
    }
  }
]
```

**Generation code:**
```python
if config['debug'] and vt_dump:
    vt_file = os.path.join(config['output_folder'], os.path.splitext(csv_file)[0] + '.vt.json')
    vt_out = open(vt_file, 'w', encoding='utf-8')
    json.dump(vt_dump, vt_out)
    vt_out.close()
```

**Sources:** [Noriben.py:1139-1144](), [Noriben.py:170-171](), [Noriben.py:441-442]()

### Debug Log File

When debug mode is enabled, all `log_debug()` messages are written to a debug log:

**Filename:** Configurable via `debug_file` variable

**Content:** Timestamped diagnostic messages including:
- Configuration loading steps
- File hash operations
- YARA scanning results
- VirusTotal query details
- Filter matching decisions
- Error stack traces

**Sources:** [Noriben.py:321-354](), [Noriben.py:1146-1150]()

---

## File Naming and Location

### Naming Convention

All output files follow this pattern:

```
Noriben_{DD}_{MMM}_{YY}__{HH}_{MM}_{microseconds}.{extension}
```

**Example set:**
```
Noriben_09_Apr_13__20_16_13_368000.txt
Noriben_09_Apr_13__20_16_13_368000.csv
Noriben_09_Apr_13__20_16_13_368000_timeline.csv
Noriben_09_Apr_13__20_16_13_368000.pml
Noriben_09_Apr_13__20_16_13_368000.vt.json
```

**Generation function:**
```python
def get_session_name():
    return datetime.datetime.now().strftime('%d_%b_%y__%H_%M_%f')
```

**Sources:** [Noriben.py:723-731]()

### Output Location

Output location is determined by:

1. **Command-line `--output` flag** (highest priority)
2. **Configuration file `output_folder` setting**
3. **Current working directory** (default)

Path generalization applies to paths in reports when `generalize_paths = True`, replacing absolute paths with environment variables like `%TEMP%`, `%AppData%`, etc.

**Sources:** [Noriben.py:356-413]() (path generalization), Configuration file settings

---

## Report Format Comparison

```mermaid
graph TB
    subgraph "Format Characteristics"
        TXT["Text Report<br/>.txt"]
        CSV["Filtered CSV<br/>.csv"]
        TIMELINE["Timeline CSV<br/>_timeline.csv"]
        PML["Procmon Log<br/>.pml"]
    end
    
    subgraph "Use Cases"
        MANUAL["Manual Analysis"]
        TOOLS["Tool Integration"]
        TEMPORAL["Timeline Analysis"]
        REPROCESS["Re-processing"]
    end
    
    subgraph "Properties"
        HUMAN["Human Readable"]
        MACHINE["Machine Parseable"]
        COMPACT["Compact Size"]
        COMPLETE["Complete Data"]
    end
    
    TXT --> MANUAL
    TXT --> HUMAN
    TXT --> COMPACT
    
    CSV --> TOOLS
    CSV --> MACHINE
    CSV --> COMPLETE
    
    TIMELINE --> TEMPORAL
    TIMELINE --> MACHINE
    TIMELINE --> COMPACT
    
    PML --> REPROCESS
    PML --> COMPLETE
```

| Feature | Text Report | Filtered CSV | Timeline CSV | PML |
|---------|------------|--------------|--------------|-----|
| **Human Readable** | ✓ High | ○ Medium | ○ Medium | ✗ Binary |
| **Machine Parseable** | ○ Medium | ✓ High | ✓ High | ✗ Requires Procmon |
| **Event Filtering** | ✓ Applied | ✓ Applied | ✓ Applied | ✗ Raw |
| **Enrichment Data** | ✓ Hash, YARA, VT | ✗ None | ✓ Hash, YARA, VT | ✗ None |
| **File Size** | Small | Medium | Small | Large |
| **Chronological Order** | ✗ By Category | ✓ By Timestamp | ✓ By Timestamp | ✓ By Timestamp |
| **Re-analysis** | ✗ No | ○ Limited | ○ Limited | ✓ Full |

**Sources:** [Noriben.py:850-1153]() (all report generation logic)

---

# Page: Report Archives

# Report Archives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NoribenRead.py](NoribenRead.py)
- [NoribenSandbox.py](NoribenSandbox.py)

</details>



## Purpose and Scope

This page documents the ZIP archive format used by Noriben's automated sandbox system to package and retrieve analysis results from guest VMs. After malware execution completes in the guest environment, all output files (reports, logs, and supplementary data) are compressed into a single `_NoribenReport.zip` archive for efficient transfer to the host system.

For details on the individual report file formats contained within these archives, see [Report Formats](#6.1). For guidance on analyzing the contents of these reports, see [Interpreting Results](#6.3).

---

## Archive Creation Workflow

The report archive is created through a multi-step process that occurs at the end of each automated analysis session. The workflow coordinates between the host system, guest VM, and hypervisor control interfaces.

### Archive Generation Sequence

```mermaid
sequenceDiagram
    participant Host as "Host System<br/>(NoribenSandbox.py)"
    participant HV as "Hypervisor CLI<br/>(vmrun/VBoxManage)"
    participant Guest as "Guest VM"
    participant Noriben as "Noriben.py"
    participant Files as "Report Files<br/>(guest_log_path)"
    participant Zip as "Archive<br/>(guest_temp_zip)"
    
    Noriben->>Files: "Generate reports:<br/>TXT, CSV, Timeline, PML"
    Note over Files: "Files written to<br/>guest_log_path directory"
    
    Host->>HV: "Execute zip command via<br/>runProgramInGuest"
    HV->>Guest: "Start guest_zip_path<br/>(7za.exe)"
    Guest->>Zip: "Create archive from<br/>guest_log_path\\*.*"
    Note over Zip: "_NoribenReport.zip<br/>created at guest_temp_zip"
    
    Host->>HV: "copyFileFromGuestToHost"
    HV->>Zip: "Retrieve archive"
    Zip-->>Host: "Transfer ZIP to<br/>report_path_structure"
    
    Note over Host: "Archive stored as:<br/>{malware_path}/{malware_name}_NoribenReport.zip"
```

**Sources:** [NoribenSandbox.py:395-410]()

### Code Implementation

The archive creation occurs in the `run_file` function after malware execution completes:

**ZIP Creation Command** [NoribenSandbox.py:395-401]()
```python
cmd = '{} "{}" -j "{}" "{}\\\\*.*"'.format(
    cmd_base, 
    config['guest_zip_path'],      # Path to 7za.exe in guest
    config['guest_temp_zip'],       # Target ZIP location
    config['guest_log_path']        # Source directory
)
```

The `-j` flag ensures files are stored without directory paths (flattened structure).

**Host Retrieval** [NoribenSandbox.py:403-410]()
```python
host_report_path = config['report_path_structure'].format(
    host_malware_path, 
    host_malware_name_base
)
cmd = '"{}" -gu {} -gp {} copyFileFromGuestToHost {} "{}" "{}"'.format(
    config['vmrun'], config['vm_user'], config['vm_pass'], 
    config['vmx'], config['guest_temp_zip'], host_report_path
)
```

**Sources:** [NoribenSandbox.py:395-410]()

---

## Archive Structure and Contents

Each report archive contains all analysis artifacts generated during a single malware execution session. The archive uses a flat structure with no subdirectories.

### Standard Archive Contents

```mermaid
graph TB
    subgraph "Archive: sample_NoribenReport.zip"
        TXT["Noriben_[timestamp].txt<br/>Human-readable report"]
        CSV["Noriben_[timestamp].csv<br/>Filtered event data"]
        TIMELINE["Noriben_[timestamp]_timeline.csv<br/>Chronological events"]
        PML["Noriben_[timestamp].pml<br/>Raw Procmon binary log"]
    end
    
    subgraph "Optional Supplementary Files"
        YARA["YARA scan results<br/>(if enabled)"]
        POSTEXEC["Files collected via<br/>postexec.txt collect"]
        CUSTOM["Custom artifacts<br/>(user-defined)"]
    end
    
    TXT -.-> Archive
    CSV -.-> Archive
    TIMELINE -.-> Archive
    PML -.-> Archive
    YARA -.-> Archive
    POSTEXEC -.-> Archive
    CUSTOM -.-> Archive
```

**Sources:** [NoribenSandbox.py:396]()

### Naming Convention

| Component | Pattern | Example |
|-----------|---------|---------|
| **Archive Name** | `{malware_base}_NoribenReport.zip` | `malware_NoribenReport.zip` |
| **Text Report** | `Noriben_{timestamp}.txt` | `Noriben_20230815_143022.txt` |
| **CSV Report** | `Noriben_{timestamp}.csv` | `Noriben_20230815_143022.csv` |
| **Timeline** | `Noriben_{timestamp}_timeline.csv` | `Noriben_20230815_143022_timeline.csv` |
| **PML Log** | `Noriben_{timestamp}.pml` | `Noriben_20230815_143022.pml` |

The timestamp format is `YYYYMMDD_HHMMSS` and is generated by Noriben.py when analysis begins. All files from a single analysis session share the same timestamp.

**Sources:** [NoribenSandbox.py:182-189]()

---

## Archive Storage Locations

### Host File System Paths

Archives are stored on the host system using a configurable path structure defined by the `report_path_structure` configuration parameter.

**Default Path Pattern:**
```
{malware_directory}/{malware_name}_NoribenReport.zip
```

**Path Construction** [NoribenSandbox.py:403]()
```python
host_report_path = config['report_path_structure'].format(
    host_malware_path,      # Directory containing original sample
    host_malware_name_base  # Filename without extension
)
```

**Examples:**

| Original Sample Path | Archive Storage Path |
|---------------------|---------------------|
| `/samples/malware.exe` | `/samples/malware_NoribenReport.zip` |
| `C:\Malware\ransomware.bin` | `C:\Malware\ransomware_NoribenReport.zip` |
| `./sample123.exe` | `./sample123_NoribenReport.zip` |

This co-location strategy keeps archives adjacent to their source samples for easy correlation during batch processing.

**Sources:** [NoribenSandbox.py:403-410]()

### Guest VM Temporary Paths

Before transfer to the host, archives exist temporarily in the guest VM at paths defined by these configuration keys:

| Configuration Key | Purpose | Typical Value |
|------------------|---------|---------------|
| `guest_log_path` | Source directory for reports | `C:\Noriben_Logs` |
| `guest_temp_zip` | Temporary archive location | `C:\NoribenReports.zip` |
| `guest_zip_path` | 7-Zip executable path | `C:\Program Files\7-Zip\7za.exe` |

The `guest_temp_zip` file is deleted after successful transfer to the host (handled by VM snapshot reversion).

**Sources:** [NoribenSandbox.py:396]()

---

## Working with Archives

### Extracting Archive Contents

Report archives are standard ZIP files and can be extracted using any ZIP-compatible tool:

**Command-Line Extraction:**
```bash
# Linux/macOS
unzip malware_NoribenReport.zip -d output_directory

# Windows
7z x malware_NoribenReport.zip -o"output_directory"
```

**Programmatic Access:**
```python
import zipfile

archive = zipfile.ZipFile('malware_NoribenReport.zip')
for filename in archive.namelist():
    print(filename)
    content = archive.read(filename)
```

**Sources:** [NoribenRead.py:25-40]()

### Searching Archives with NoribenRead.py

The `NoribenRead.py` utility provides efficient search capabilities across multiple report archives without manual extraction. For comprehensive documentation of this tool, see [NoribenRead.py](#7.1).

```mermaid
flowchart LR
    subgraph Input
        ARCHIVE["_NoribenReport.zip<br/>Archive(s)"]
    end
    
    subgraph "NoribenRead.py"
        OPEN["zipfile.ZipFile()<br/>Open archive"]
        FILTER["archive.namelist()<br/>Filter by extension"]
        SEARCH["Search for term<br/>(case-sensitive or -i)"]
    end
    
    subgraph Output
        RESULTS["Matching lines<br/>with archive context"]
    end
    
    ARCHIVE --> OPEN
    OPEN --> FILTER
    FILTER --> SEARCH
    SEARCH --> RESULTS
```

**Sources:** [NoribenRead.py:10-73]()

### Archive Validation

**Identifying Valid Archives** [NoribenRead.py:21-27]()
```python
# Check filename pattern
if '_NoribenReport.zip' not in args.file:
    return

# Validate ZIP integrity
try:
    archive = zipfile.ZipFile(args.file)
except zipfile.BadZipfile:
    return
```

Archives that fail validation are silently skipped during batch processing.

**Sources:** [NoribenRead.py:21-27]()

---

## Post-Execution Archive Augmentation

Archives can be augmented with additional files beyond the standard reports through the post-execution scripting system.

### Adding Files via postexec.txt

The `collect` command in post-execution scripts adds arbitrary files from the guest VM to the report archive.

**Script Syntax:**
```
collect C:\Windows\System32\drivers\etc\hosts
collect C:\Users\Public\malware.log
```

**Implementation Flow** [NoribenSandbox.py:534-573]()

```mermaid
flowchart TD
    SCRIPT["postexec.txt<br/>collect command"]
    CHECK["fileExistsInGuest<br/>Validate file exists"]
    COPY["xcopy to guest_log_path<br/>Stage file"]
    ZIP["7za.exe<br/>Add to archive"]
    
    SCRIPT --> CHECK
    CHECK -->|"File exists"| COPY
    CHECK -->|"File missing"| ERROR["Error: File not found<br/>Continue execution"]
    COPY --> ZIP
    COPY -->|"Copy failed"| ERROR
    ZIP -->|"Add failed"| ERROR
```

**Sources:** [NoribenSandbox.py:495-500](), [NoribenSandbox.py:534-573]()

**Two-Step Process:**

1. **Copy to Log Directory** [NoribenSandbox.py:557-563]()
   ```python
   cmd = '{} C:\\\\windows\\\\system32\\\\xcopy.exe "{}" "{}"'.format(
       cmd_base, filename, config['guest_log_path']
   )
   ```
   Files are first copied to the log directory because 7-Zip cannot directly access certain system-protected files.

2. **Add to Archive** [NoribenSandbox.py:565-572]()
   ```python
   cmd = '{} "{}" -j "{}" "{}"'.format(
       cmd_base, config['guest_zip_path'], 
       config['guest_temp_zip'], filename
   )
   ```

**Sources:** [NoribenSandbox.py:534-573]()

---

## Archive Retrieval Control

### Disabling Archive Retrieval

The `--nolog` flag prevents archive transfer from guest to host, useful when:
- Testing VM configuration without collecting results
- Performing interactive manual analysis
- Debugging automation issues

**Usage:**
```bash
python NoribenSandbox.py -f malware.exe --nolog
```

**Implementation** [NoribenSandbox.py:404]()
```python
if not args.nolog and not zip_failed:
    cmd = '"{}" -gu {} -gp {} copyFileFromGuestToHost {} "{}" "{}"'.format(...)
```

When enabled, the analysis still executes normally in the guest VM, but no files are copied back to the host.

**Sources:** [NoribenSandbox.py:404-410]()

### Handling Retrieval Failures

Archive retrieval failures do not terminate execution. The script continues processing and increments the `error_count` for tracking:

[NoribenSandbox.py:408-410]()
```python
if return_code:
    print('[!] Error trying to copy file from guest. Continuing. Error {}: {}'.format(
        hex(return_code), get_error(return_code)))
```

This allows batch processing to continue even when individual archives fail to transfer.

**Sources:** [NoribenSandbox.py:408-410]()

---

## Batch Processing Considerations

### Skip Already-Analyzed Samples

The `--skip` flag checks for existing archives to avoid redundant analysis:

[NoribenSandbox.py:746-748]()
```python
if args.skip and file_exists(filename + '_NoribenReport.zip'):
    print('[!] Detonation already performed for file: {}'.format(filename))
    continue
```

This optimizes large-scale analysis campaigns by skipping samples that have already been processed.

**Sources:** [NoribenSandbox.py:746-748]()

### Archive Naming Conflicts

When processing files with identical base names from different directories, archives may overwrite each other if using the default `report_path_structure`. Consider:

- Organizing samples in unique subdirectories
- Modifying `report_path_structure` to include unique identifiers
- Using timestamps in archive names

---

## Archive File Format Details

### Compression Method

Archives use the ZIP format created by 7-Zip (`7za.exe`) with default compression settings. The `-j` flag creates a flat archive structure without preserving directory hierarchies.

**Command Pattern** [NoribenSandbox.py:396]()
```python
cmd = '{} "{}" -j "{}" "{}\\\\*.*"'.format(
    cmd_base, 
    config['guest_zip_path'],    # 7za.exe
    config['guest_temp_zip'],    # Output: _NoribenReport.zip
    config['guest_log_path']     # Input: C:\Noriben_Logs\*.*
)
```

**Sources:** [NoribenSandbox.py:396]()

### Supported Archive Readers

Archives are compatible with:
- Standard ZIP utilities (unzip, 7-Zip, WinZip, etc.)
- Python's `zipfile` module (as used by NoribenRead.py)
- Archive managers (WinRAR, The Unarchiver, etc.)

---

## Configuration Parameters

The following configuration keys control archive behavior:

| Parameter | Section | Purpose | Example Value |
|-----------|---------|---------|---------------|
| `guest_log_path` | Noriben_host | Report output directory in guest | `C:\Noriben_Logs` |
| `guest_temp_zip` | Noriben_host | Temporary archive path in guest | `C:\NoribenReports.zip` |
| `guest_zip_path` | Noriben_host | 7-Zip executable in guest | `C:\Program Files\7-Zip\7za.exe` |
| `report_path_structure` | Noriben_host | Host archive storage pattern | `{0}/{1}_NoribenReport.zip` |

These parameters are defined in `Noriben.config` and can be customized per deployment environment.

**Sources:** [NoribenSandbox.py:396](), [NoribenSandbox.py:403]()

---

# Page: Interpreting Results

# Interpreting Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Noriben.py](Noriben.py)
- [Sample/Noriben_09_Apr_13__20_16_13_368000.csv](Sample/Noriben_09_Apr_13__20_16_13_368000.csv)
- [Sample/Noriben_09_Apr_13__20_16_13_368000.pml](Sample/Noriben_09_Apr_13__20_16_13_368000.pml)
- [Sample/Noriben_09_Apr_13__20_16_13_368000.txt](Sample/Noriben_09_Apr_13__20_16_13_368000.txt)

</details>



This page provides guidance on analyzing and interpreting Noriben's analysis reports to identify malicious behavior patterns and extract actionable intelligence. This covers understanding event types, recognizing common malware techniques, and using enrichment data to assess threats.

For details on report file formats and structure, see [Report Formats](#6.1). For a complete step-by-step analysis example, see [Example Analysis Walkthrough](#6.4).

---

## Report Structure Overview

Noriben organizes analysis results into five primary sections, each focusing on a specific category of system activity. Understanding this structure helps analysts quickly locate relevant information during investigations.

```mermaid
graph TB
    subgraph Report["Noriben Analysis Report"]
        Header["Report Header<br/>Version, Execution Time, Timing Stats"]
        Process["Processes Created<br/>Process spawning and command lines"]
        File["File Activity<br/>File/folder creation, deletion, modification"]
        Registry["Registry Activity<br/>Key/value creation, modification, deletion"]
        Network["Network Traffic<br/>TCP/UDP connections with remote hosts"]
        Hosts["Unique Hosts<br/>Deduplicated list of remote endpoints"]
    end
    
    Header --> Process
    Process --> File
    File --> Registry
    Registry --> Network
    Network --> Hosts
    
    style Report fill:#f9f9f9
```

**Sources:** [Noriben.py:1083-1145](), [Sample/Noriben_09_Apr_13__20_16_13_368000.txt:1-220]()

---

## Event Type Analysis

### Process Creation Events

Process creation events reveal execution chains and command-line arguments used by malware. These events are captured from Procmon's `Process Create` operations with `SUCCESS` results.

| Field | Description | Significance |
|-------|-------------|--------------|
| **Parent Process** | The process that spawned the child | Identifies execution origin and chain |
| **Command Line** | Full command with arguments | Reveals malware parameters, scripts, or target files |
| **Child PID** | Process ID of spawned process | Enables correlation with subsequent events |

**Format:** `[CreateProcess] ParentName:ParentPID > "CommandLine" [Child PID: ChildPID]`

**Example from Sample:**
```
[CreateProcess] hehda.exe:2520 > "C:\WINDOWS\system32\cmd.exe" [Child PID: 3444]
```

This indicates the malware spawned a command shell, suggesting script execution or additional commands will follow.

**Suspicious Patterns:**
- Spawning interpreters: `cmd.exe`, `powershell.exe`, `wscript.exe`, `cscript.exe`
- Unusual parent processes (e.g., `excel.exe` spawning `cmd.exe`)
- Encoded or obfuscated command lines
- Processes with SYSTEM privileges from user-level parents
- Unsigned binaries spawning signed system processes

**Sources:** [Noriben.py:885-897](), [Sample/Noriben_09_Apr_13__20_16_13_368000.txt:3-5]()

---

### File System Events

File system events track malware's interaction with the file system, including creation, modification, deletion, and renaming operations. These are critical for identifying persistence mechanisms and payload delivery.

```mermaid
graph LR
    subgraph Event_Types["File System Event Types"]
        CreateFile["CreateFile<br/>New file creation with hash"]
        CreateFolder["CreateFolder<br/>Directory creation"]
        DeleteFile["DeleteFile<br/>File removal"]
        RenameFile["RenameFile<br/>File path modification"]
    end
    
    subgraph Enrichment["Enrichment Data"]
        Hash["File Hash<br/>MD5/SHA1/SHA256"]
        YARA["YARA Matches<br/>Pattern detection"]
        VT["VirusTotal Score<br/>AV detection ratio"]
    end
    
    CreateFile --> Hash
    Hash --> YARA
    Hash --> VT
```

**Event Formats:**

| Event Type | Format | Hash Included |
|------------|--------|---------------|
| CreateFile | `[CreateFile] Process:PID > Path [HashType: HashValue][YARA: Rules][VT: X/Y]` | Yes |
| CreateFolder | `[CreateFolder] Process:PID > Path` | No |
| DeleteFile | `[DeleteFile] Process:PID > Path` | No |
| RenameFile | `[RenameFile] Process:PID > OldPath => NewPath` | No |

**File No Longer Exists:** When a file is deleted before hash calculation, the report shows `[File no longer exists]` instead of hash data.

**Example from Sample:**
```
[CreateFile] hehda.exe:2520 > C:\RECYCLER\S-1-5-21-861567501-412668190-725345543-500\$fab110457830839344b58457ddd1f357\n
    [MD5: cfaddbb43ba973f8d15d7d2e50c63476]
```

**Suspicious Locations:**
- `%AppData%`, `%LocalAppData%`, `%Temp%` - Common for malware persistence
- `%ProgramFiles%`, `%WinDir%\System32` - Requires elevation, indicates rootkit behavior
- `C:\RECYCLER`, `C:\$Recycle.Bin` - Hidden file storage
- User startup folders - Autorun mechanisms
- Randomly named directories in root drives

**Sources:** [Noriben.py:899-969](), [Sample/Noriben_09_Apr_13__20_16_13_368000.txt:8-70]()

---

### Registry Events

Registry modifications are primary indicators of persistence, configuration storage, and system modification. Malware frequently uses registry keys for autorun, configuration, and to disable security features.

**Event Types:**

| Operation | Description | Typical Malware Use |
|-----------|-------------|---------------------|
| **RegCreateKey** | Create new registry key | Establish persistence location |
| **RegSetValue** | Write or modify value | Store configuration, disable security |
| **RegDeleteValue** | Remove specific value | Disable security software |
| **RegDeleteKey** | Remove entire key | Clean up or disable services |

**Format:** `[OperationType] Process:PID > RegistryPath [ = ValueData]`

**Critical Persistence Keys:**

```mermaid
graph TB
    subgraph Persistence_Mechanisms["Common Persistence Registry Locations"]
        Run["HKLM/HKCU\Software\Microsoft\Windows\CurrentVersion\Run<br/>Executes on user logon"]
        RunOnce["HKLM/HKCU\...\RunOnce<br/>Executes once on next logon"]
        Services["HKLM\System\CurrentControlSet\Services<br/>Windows service registration"]
        Winlogon["HKLM\Software\Microsoft\Windows NT\CurrentVersion\Winlogon<br/>Shell and userinit modifications"]
        CLSID["HKCU/HKLM\Software\Classes\CLSID<br/>COM object hijacking"]
        InprocServer["CLSID\{GUID}\InprocServer32<br/>DLL loading via COM"]
    end
    
    Run --> Winlogon
    Services --> Winlogon
    CLSID --> InprocServer
```

**Example from Sample - COM Object Hijacking:**
```
[CreateKey] hehda.exe:2520 > HKCU\Software\Classes\CLSID\{fbeb8a05-beee-4442-804e-409d6c4515e9}\InprocServer32
[Set Value] hehda.exe:2520 > HKCU\Software\Classes\CLSID\{fbeb8a05-beee-4442-804e-409d6c4515e9}\InprocServer32\(Default)
    = C:\RECYCLER\S-1-5-21-861567501-412668190-725345543-500\$fab110457830839344b58457ddd1f357\n.
```

This demonstrates COM hijacking where malware registers a malicious DLL to be loaded when the COM object is instantiated.

**Suspicious Patterns:**
- Registry entries pointing to `%Temp%`, `%AppData%`, or hidden folders
- Modifications to security software registry keys
- Service creation with unusual names or descriptions
- Firewall or Windows Defender disabling attempts
- Large binary data in registry values (stored payloads)

**Sources:** [Noriben.py:971-1023](), [Sample/Noriben_09_Apr_13__20_16_13_368000.txt:72-177]()

---

### Network Events

Network traffic events reveal command-and-control (C2) communications, data exfiltration, and lateral movement attempts. Noriben captures both UDP and TCP connections with protocol replacement for common ports.

**Event Types:**

| Protocol | Operation | Format |
|----------|-----------|--------|
| TCP | Send | `[TCP] Process:PID > RemoteHost:Port` |
| TCP | Receive | `[TCP] RemoteHost:Port > Process:PID` |
| UDP | Send | `[UDP] Process:PID > RemoteHost:Port` |
| UDP | Receive | `[UDP] RemoteHost:Port > Process:PID` |

**Protocol Name Resolution:** Noriben automatically replaces well-known port names with numbers for consistency:
- `:https` → `:443`
- `:http` → `:80`
- `:domain` → `:53`

**Example from Sample:**
```
[UDP] hehda.exe:2520 > google-public-dns-a.google.com:53
[TCP] hehda.exe:2520 > 50.22.196.70-static.reverse.softlayer.com:80
```

**Analysis Indicators:**

```mermaid
graph TB
    subgraph Network_Analysis["Network Event Analysis"]
        DNS["DNS Queries<br/>UDP port 53<br/>Domain resolution"]
        HTTP["HTTP Traffic<br/>TCP port 80<br/>C2 or downloads"]
        HTTPS["HTTPS Traffic<br/>TCP port 443<br/>Encrypted C2"]
        Unusual["Non-Standard Ports<br/>Custom protocols or evasion"]
        Volume["Connection Volume<br/>Frequency and pattern"]
    end
    
    DNS --> Beaconing["Regular intervals = Beaconing"]
    HTTP --> Downloads["Large transfers = Downloads"]
    HTTPS --> C2["Encrypted C2 channels"]
    Unusual --> Custom["Custom malware protocols"]
    Volume --> DDoS["High volume = DDoS or scanning"]
```

**Suspicious Patterns:**
- DNS queries to dynamically generated domains (DGA)
- Connections to IP addresses without domain names
- Traffic to unusual geographic locations
- Beaconing (regular, periodic connections)
- High-numbered ports (>10000) indicating custom protocols
- Large upload volumes suggesting data exfiltration
- Connections from unexpected processes (e.g., `notepad.exe` making network calls)

**Unique Hosts Section:** The report deduplicates and lists all contacted remote hosts, providing a clean IOC list for blocking or threat intelligence enrichment.

**Sources:** [Noriben.py:1025-1078](), [Noriben.py:1126-1130](), [Noriben.py:733-747](), [Sample/Noriben_09_Apr_13__20_16_13_368000.txt:178-220]()

---

## Identifying Malicious Patterns

### Persistence Mechanisms

Persistence ensures malware survives reboots and continues execution. Multiple techniques exist, and sophisticated malware often employs redundant methods.

**Registry-Based Persistence:**

| Location | Execution Trigger | Privilege Required |
|----------|-------------------|-------------------|
| `HKCU\...\Run` | User logon | User |
| `HKLM\...\Run` | Any user logon | Administrator |
| `...\Winlogon\Shell` | Desktop startup | System/Admin |
| `...\Winlogon\Userinit` | User initialization | System/Admin |
| `HKLM\...\Services` | System boot | Administrator |
| `CLSID\{GUID}\InprocServer32` | COM object load | User |

**File-Based Persistence:**

```mermaid
graph TB
    StartupFolder["Startup Folder<br/>%AppData%\Microsoft\Windows\Start Menu\Programs\Startup"]
    ScheduledTask["Scheduled Tasks<br/>C:\Windows\System32\Tasks"]
    ServiceBinary["Service Binary<br/>Custom Windows Service"]
    DLLHijack["DLL Hijacking<br/>System32 or application folder"]
    
    StartupFolder --> UserLogon["Executes at user logon"]
    ScheduledTask --> Scheduled["Executes at specified time/event"]
    ServiceBinary --> BootTime["Executes at system boot"]
    DLLHijack --> AppLoad["Executes when legitimate app loads"]
```

**Detection in Reports:**
- File creation in startup folders
- Registry writes to Run keys with executable paths
- Service creation (registry path: `HKLM\System\CurrentControlSet\Services\{ServiceName}`)
- COM object registration pointing to malicious DLLs
- DLL files dropped in `%WinDir%\System32` or application directories

**Sources:** [Sample/Noriben_09_Apr_13__20_16_13_368000.txt:84-88](), [Sample/Noriben_09_Apr_13__20_16_13_368000.txt:122-125]()

---

### Code Injection Indicators

Code injection allows malware to execute within legitimate processes, evading detection and gaining privileges.

**Common Injection Techniques:**

| Technique | Registry Evidence | File Evidence | Process Evidence |
|-----------|-------------------|---------------|------------------|
| **DLL Injection** | `HKLM\...\AppInit_DLLs` | DLL in System32 | Unexpected modules loaded |
| **COM Hijacking** | `CLSID\{GUID}\InprocServer32` | DLL in hidden location | COM objects loading malicious DLLs |
| **Process Hollowing** | None | None | Process with mismatched executable path |
| **APC Injection** | None | None | Unusual thread creation in target process |

**Example - COM Hijacking from Sample:**
The hehda.exe malware demonstrates COM hijacking by:
1. Creating a custom CLSID: `{fbeb8a05-beee-4442-804e-409d6c4515e9}`
2. Registering malicious DLL: `C:\RECYCLER\...\n.`
3. Later hijacking system CLSID: `{5839FCA9-774D-42A1-ACDA-D6A79037F57F}`

When Windows or applications attempt to load these COM objects, the malicious DLL executes instead.

**Sources:** [Sample/Noriben_09_Apr_13__20_16_13_368000.txt:84-88](), [Sample/Noriben_09_Apr_13__20_16_13_368000.txt:125]()

---

### Data Exfiltration Signs

```mermaid
graph LR
    subgraph Exfiltration_Indicators["Data Exfiltration Detection"]
        LargeUploads["Large Outbound Transfers<br/>Sustained TCP Send operations"]
        SuspiciousFiles["File Access to Sensitive Locations<br/>Documents, Desktop, Downloads"]
        Compression["Archive Creation<br/>.zip, .rar, .7z files"]
        Staging["Staging Directory<br/>Temporary folder with copied files"]
        Encryption["Encrypted Uploads<br/>HTTPS to unusual destinations"]
    end
    
    SuspiciousFiles --> Compression
    Compression --> Staging
    Staging --> LargeUploads
    LargeUploads --> Encryption
```

**Indicators in Reports:**
- CreateFile events accessing user documents (Desktop, Documents, Downloads)
- Creation of archive files in temporary directories
- Sequential file reads followed by network uploads
- Large TCP Send operations (check raw CSV for Length field)
- HTTPS connections to file sharing services or cloud storage
- Unusual processes accessing files (e.g., `svchost.exe` reading documents)

**Sources:** [Noriben.py:899-944](), [Noriben.py:1049-1067]()

---

### Anti-Analysis Techniques

Malware often detects or evades analysis environments. These techniques may appear as specific patterns in reports.

**Common Techniques:**

| Technique | Observable Behavior | Report Evidence |
|-----------|---------------------|-----------------|
| **Sandbox Detection** | Registry queries for VM artifacts | `RegQueryValue` on VMware/VirtualBox keys |
| **Timing Delays** | Sleep operations | Long time gaps between events |
| **Process Termination** | Killing AV/analysis tools | Process termination events for known tools |
| **Self-Deletion** | Deleting own executable | DeleteFile event for the analyzed sample |
| **Privilege Checks** | Querying user privileges | Registry reads of user/security keys |

**Example from Sample:**
```
[DeleteFile] cmd.exe:3444 > C:\Documents and Settings\Administrator\Desktop\hehda.exe
```

The malware deleted its original executable, attempting to remove forensic evidence.

**Sources:** [Sample/Noriben_09_Apr_13__20_16_13_368000.txt:23]()

---

## Enrichment Data Interpretation

### YARA Rule Matches

YARA scanning provides pattern-based identification of malware families, packers, and specific behaviors. YARA results appear inline with file creation events.

**Format:** `[YARA: RuleName1, RuleName2, ...]`

**Configuration:** The YARA folder is specified in `Noriben.config` via the `yara_folder` parameter. Rules are loaded from `.yar` files in this directory.

**Interpretation Guidelines:**

| Match Type | Significance | Action |
|------------|--------------|--------|
| **Family Name** | Known malware family | Research family TTPs and IOCs |
| **Packer Detection** | Obfuscation technique | Binary requires unpacking for analysis |
| **Capability Detection** | Specific behavior (keylogger, backdoor) | Understand threat capabilities |
| **Multiple Matches** | Polymorphic or multi-stage malware | Indicates sophisticated threat |

**No Matches:** Absence of YARA hits does not indicate benign files; it may represent unknown or custom malware.

**Sources:** [Noriben.py:560-612](), [Noriben.py:615-640](), [Noriben.py:903-905]()

---

### VirusTotal Results

VirusTotal integration provides automated multi-AV scanning results and reputation scoring. Results appear as inline annotations on file creation events.

**Format:** `[VT: Positives/Total]`

**Example:** `[VT: 42/67]` indicates 42 out of 67 antivirus engines detected the file as malicious.

**Interpretation Matrix:**

| Detection Ratio | Classification | Interpretation |
|-----------------|----------------|----------------|
| **0/XX** | Clean or Unknown | Potentially new malware or false negative |
| **1-5/XX** | Suspicious | Low-confidence detection, requires manual review |
| **6-15/XX** | Likely Malicious | Multiple vendors agree, probably malicious |
| **16+/XX** | Confirmed Malicious | High confidence in malicious nature |

**Rate Limiting:** VirusTotal API has rate limits. When exceeded, Noriben automatically sleeps for 60 seconds before retrying.

**Configuration:**
- Enable via `virustotal` = `True` in `Noriben.config`
- Provide API key via `virustotal_api_key` parameter
- Automatic submission occurs if hash not found in VT database

**Debug Data:** When debug mode is enabled, full VirusTotal JSON responses are saved to `.vt.json` files for detailed analysis.

**Sources:** [Noriben.py:434-557](), [Noriben.py:1139-1144](), [Noriben.py:920-923]()

---

### Hash Analysis

File hashes serve as unique identifiers for threat intelligence correlation and deduplication.

**Hash Configuration:**

The hash algorithm is configurable via the `hash_type` parameter in `Noriben.config`. Valid options: `MD5`, `SHA1`, `SHA256` (default).

```mermaid
graph TB
    subgraph Hash_Workflow["Hash-Based Analysis Workflow"]
        FileCreated["File Creation Event"]
        HashCalc["Calculate Hash<br/>hash_file function"]
        ApproveCheck["Check Against Approvelist<br/>hash_approvelist"]
        VTQuery["Query VirusTotal<br/>If enabled"]
        Report["Include in Report<br/>With enrichment data"]
    end
    
    FileCreated --> HashCalc
    HashCalc --> ApproveCheck
    ApproveCheck -->|Not Approved| VTQuery
    ApproveCheck -->|Approved| Skip["Skip - Known Good"]
    VTQuery --> Report
```

**Hash Approvelist:**

Known-good file hashes can be excluded from reports to reduce noise. Hashes are specified in:
- `Noriben.config` under `hash_approvelist` (comma-separated)
- External files loaded via `--hash` command-line argument

**Format:** Flat text files or sha256deep format, one hash per line. Supports MD5 (32 hex), SHA1 (40 hex), and SHA256 (64 hex).

**Use Cases:**
- Search VirusTotal or threat intelligence platforms
- Correlate with other incidents via hash matching
- Submit to sandboxes for deeper analysis
- Create detection rules based on hash IOCs
- Cross-reference with known malware databases

**Sources:** [Noriben.py:704-720](), [Noriben.py:415-431](), [Noriben.py:916-919]()

---

## Extracting Indicators of Compromise (IOCs)

IOCs enable detection, blocking, and threat hunting across the enterprise. Noriben reports contain multiple IOC categories.

**IOC Extraction Matrix:**

| IOC Type | Location in Report | Format | Use Case |
|----------|-------------------|--------|----------|
| **File Hashes** | File Activity section | MD5/SHA1/SHA256 | File blocking, threat intel |
| **IP Addresses** | Unique Hosts section | IPv4 addresses | Network blocking, firewall rules |
| **Domain Names** | Network Traffic section | FQDNs | DNS sinkholing, proxy blocking |
| **File Paths** | File Activity section | Full paths | Host-based detection |
| **Registry Keys** | Registry Activity section | Full registry paths | Host-based indicators |
| **Mutex Names** | Not directly captured | N/A | Requires process memory analysis |
| **Command Lines** | Processes Created section | Full command strings | SIEM detection rules |

**Path Generalization Feature:**

When `generalize_paths` is enabled in configuration, Noriben converts absolute paths to environment variables:

```
C:\Documents and Settings\Administrator\AppData\Roaming\malware.exe
→ %AppData%\malware.exe
```

This creates portable IOCs that work across different systems and user profiles.

**Building Detection Rules:**

```mermaid
graph TB
    subgraph Detection_Rule_Types["Detection Rule Creation"]
        FileHash["File Hash Rules<br/>Exact match detection"]
        Network["Network Rules<br/>IP/Domain blocking"]
        Registry["Registry Rules<br/>Key monitoring"]
        Behavior["Behavioral Rules<br/>Event sequence patterns"]
    end
    
    FileHash --> SIEM["SIEM/EDR Rules"]
    Network --> Firewall["Firewall/IDS Rules"]
    Registry --> HostBased["Host-Based Monitoring"]
    Behavior --> AdvancedDetection["Advanced Threat Detection"]
    
    SIEM --> ThreatHunting["Proactive Threat Hunting"]
    Firewall --> ThreatHunting
    HostBased --> ThreatHunting
    AdvancedDetection --> ThreatHunting
```

**Example IOC Set from Sample:**

**File Hashes:**
- `cfaddbb43ba973f8d15d7d2e50c63476` (MD5 of malicious DLL)
- `1a2bb299acc354c42a8f05307e6de78c` (MD5 of configuration file)

**Network IOCs:**
- `50.22.196.70` (C2 server IP)
- `83.133.123.20` (Secondary C2 or nameserver)
- Multiple .254.253.254 IPs (likely DGA domains resolved)

**Registry IOCs:**
- `HKCU\Software\Classes\CLSID\{fbeb8a05-beee-4442-804e-409d6c4515e9}\InprocServer32`
- `HKCR\CLSID\{5839FCA9-774D-42A1-ACDA-D6A79037F57F}\InprocServer32`

**File Path IOCs:**
- `C:\RECYCLER\S-1-5-*\$fab110457830839344b58457ddd1f357\*` (malware staging directory)

**Sources:** [Noriben.py:356-412](), [Noriben.py:890-891](), [Sample/Noriben_09_Apr_13__20_16_13_368000.txt]()

---

## Common Analysis Workflows

### Triage Workflow

```mermaid
graph TB
    Start["Open Report"] --> Header["Review Header<br/>Check execution time and stats"]
    Header --> Processes["Scan Processes Created<br/>Unusual parent-child relationships?"]
    Processes --> Network["Check Network Traffic<br/>External connections?"]
    Network -->|Yes| Malicious["Likely Malicious<br/>Proceed to deep analysis"]
    Network -->|No| Registry["Check Registry Activity<br/>Persistence mechanisms?"]
    Registry -->|Yes| Malicious
    Registry -->|No| Files["Check File Activity<br/>System modifications?"]
    Files -->|Minimal| Benign["Likely Benign or Unsuccessful<br/>Document and close"]
    Files -->|Significant| Suspicious["Suspicious<br/>Requires deeper investigation"]
```

**Sources:** [Noriben.py:1083-1095]()

---

### Deep Analysis Workflow

For confirmed malicious samples:

1. **Establish Timeline:**
   - Use the timeline CSV ([Report Formats](#6.1)) to see chronological event order
   - Identify initial actions vs. later-stage behaviors
   - Map the infection chain from initial execution to persistence

2. **Identify Capabilities:**
   - Network traffic → C2 communication, exfiltration, scanning
   - Registry modifications → Persistence, configuration, AV evasion
   - File operations → Payload drops, lateral movement tools, data collection

3. **Extract IOCs:**
   - Create comprehensive IOC list from all sections
   - Prioritize network IOCs (IPs, domains) for immediate blocking
   - Document file hashes for threat intelligence platforms

4. **Correlate with Enrichment:**
   - Review YARA matches to identify malware family
   - Check VirusTotal results for vendor detection names
   - Research hash values in threat intelligence databases

5. **Document Findings:**
   - Malware family and variant
   - Infection vector (if determinable from initial process)
   - Capabilities and severity assessment
   - Recommended response actions

**Sources:** [Noriben.py:850-1153](), [Sample/Noriben_09_Apr_13__20_16_13_368000.txt]()

---

### Comparing Multiple Reports

When analyzing multiple samples or tracking malware evolution:

**Use NoribenRead.py:** For batch searching across multiple report archives, see [NoribenRead.py](#7.1).

**Manual Comparison Approach:**

```mermaid
graph LR
    Sample1["Sample 1 Report"]
    Sample2["Sample 2 Report"]
    Sample3["Sample 3 Report"]
    
    Sample1 --> CommonHosts["Common Network IOCs"]
    Sample2 --> CommonHosts
    Sample3 --> CommonHosts
    
    Sample1 --> CommonRegistry["Common Registry Keys"]
    Sample2 --> CommonRegistry
    Sample3 --> CommonRegistry
    
    Sample1 --> CommonFiles["Common File Names"]
    Sample2 --> CommonFiles
    Sample3 --> CommonFiles
    
    CommonHosts --> Campaign["Campaign Attribution"]
    CommonRegistry --> Campaign
    CommonFiles --> Campaign
```

**Comparison Points:**
- Identical file hashes → Same binary or component
- Similar registry keys → Same persistence method or family
- Common C2 infrastructure → Same campaign or threat actor
- Identical YARA rule matches → Same malware family
- Similar process chains → Related variants

**Tools:**
- Use `diff` or file comparison tools on TXT reports
- Parse CSV reports for programmatic comparison
- Build IOC correlation matrix across samples

**Sources:** The NoribenSandbox automation layer supports batch processing multiple samples ([NoribenSandbox.py](#5.1)), and NoribenRead.py enables searching across archived results ([NoribenRead.py](#7.1)).

---

## Summary

Effective interpretation of Noriben results requires understanding:

1. **Event types** and their significance in malware behavior
2. **Malicious patterns** common to different malware categories
3. **Enrichment data** from YARA and VirusTotal for threat classification
4. **IOC extraction** for detection and response
5. **Analysis workflows** for efficient triage and investigation

This systematic approach enables analysts to quickly identify threats, understand capabilities, and extract actionable intelligence from Noriben's comprehensive system activity reports.

For working through a complete analysis example with detailed annotations, proceed to [Example Analysis Walkthrough](#6.4).

**Sources:** [Noriben.py:850-1153](), [Sample/Noriben_09_Apr_13__20_16_13_368000.txt](), [Sample/Noriben_09_Apr_13__20_16_13_368000.csv]()

---

# Page: Example Analysis Walkthrough

# Example Analysis Walkthrough

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Sample/Noriben_09_Apr_13__20_16_13_368000.csv](Sample/Noriben_09_Apr_13__20_16_13_368000.csv)
- [Sample/Noriben_09_Apr_13__20_16_13_368000.pml](Sample/Noriben_09_Apr_13__20_16_13_368000.pml)
- [Sample/Noriben_09_Apr_13__20_16_13_368000.txt](Sample/Noriben_09_Apr_13__20_16_13_368000.txt)

</details>



This page demonstrates how to analyze and interpret Noriben output by walking through a real malware analysis session of `hehda.exe`, a sample malware specimen captured on April 9, 2013. This walkthrough shows how to read the text report, correlate findings with the CSV event log, and identify malicious behavior patterns.

For information about report format specifications, see [Report Formats](#6.1). For guidance on interpreting malicious indicators in general, see [Interpreting Results](#6.3).

---

## Analysis Session Overview

The sample files represent a complete Noriben analysis run where `hehda.exe` was executed on a Windows XP VM. The analysis produced two primary outputs:

| File | Purpose | Size |
|------|---------|------|
| `Noriben_09_Apr_13__20_16_13_368000.txt` | Human-readable summary report | ~6 KB |
| `Noriben_09_Apr_13__20_16_13_368000.csv` | Detailed event log with 363 filtered entries | ~45 KB |

The timestamp `20_16_13_368000` indicates execution began at 8:16:13 PM on April 9th, 2013. Analysis captured approximately 8 seconds of activity before the malware self-deleted.

```mermaid
sequenceDiagram
    participant User
    participant Noriben as Noriben.py
    participant Procmon as Procmon.exe
    participant Malware as hehda.exe:2520
    participant CMD as cmd.exe:3444
    
    User->>Noriben: Execute hehda.exe
    Noriben->>Procmon: Start capture
    Noriben->>Malware: Launch malware
    
    Note over Malware: 8:16:15 PM - Start
    Malware->>Malware: Registry persistence
    Malware->>Malware: Drop files to C:\RECYCLER
    Malware->>Malware: Network DNS/HTTP
    Malware->>Malware: Disable security services
    Malware->>CMD: Spawn cmd.exe
    Note over Malware: 8:16:21 PM - Exit
    
    CMD->>CMD: Delete hehda.exe
    CMD->>CMD: Exit
    
    Noriben->>Procmon: Stop capture
    Noriben->>Noriben: Generate reports
    Noriben->>User: TXT + CSV outputs
```

**Sources:** [Sample/Noriben_09_Apr_13__20_16_13_368000.txt:1-220](), [Sample/Noriben_09_Apr_13__20_16_13_368000.csv:1-363]()

---

## Report Structure and Sections

The text report organizes events into four primary categories:

```mermaid
graph TD
    Report["Noriben Text Report"]
    
    Report --> Processes["Processes Created<br/>Lines 1-5"]
    Report --> Files["File Activity<br/>Lines 7-70"]
    Report --> Registry["Registry Activity<br/>Lines 72-176"]
    Report --> Network["Network Traffic<br/>Lines 178-202"]
    Report --> Hosts["Unique Hosts<br/>Lines 204-220"]
    
    Processes --> P1["Explorer.EXE → hehda.exe"]
    Processes --> P2["hehda.exe → cmd.exe"]
    Processes --> P3["services.exe → svchost.exe"]
    
    Files --> F1["Dropped to C:\RECYCLER"]
    Files --> F2["Self-deletion"]
    Files --> F3["IE cache creation"]
    
    Registry --> R1["COM object registration"]
    Registry --> R2["Service manipulation"]
    Registry --> R3["Persistence keys"]
    
    Network --> N1["DNS queries"]
    Network --> N2["HTTP C2 communication"]
    Network --> N3["UDP scanning"]
```

**Sources:** [Sample/Noriben_09_Apr_13__20_16_13_368000.txt:1-220]()

---

## Process Creation Analysis

The malware created three distinct process chains:

### Primary Execution Chain

[Sample/Noriben_09_Apr_13__20_16_13_368000.txt:3]() shows the initial execution:

```
[CreateProcess] Explorer.EXE:1432 > "C:\Documents and Settings\Administrator\Desktop\hehda.exe"	[Child PID: 2520]
```

The user double-clicked `hehda.exe` from the Desktop, spawning PID 2520. This process performed all malicious file drops and registry modifications.

### Self-Deletion Mechanism

[Sample/Noriben_09_Apr_13__20_16_13_368000.txt:4]() reveals the cleanup process:

```
[CreateProcess] hehda.exe:2520 > "C:\WINDOWS\system32\cmd.exe"	[Child PID: 3444]
```

The malware spawned `cmd.exe` (PID 3444) to delete its own executable after establishing persistence. Cross-referencing with [Sample/Noriben_09_Apr_13__20_16_13_368000.csv:335-356]() shows the timeline:

| Time | Process | Operation | Detail |
|------|---------|-----------|--------|
| 8:16:21.0729646 PM | hehda.exe:2520 | Process Create | Spawn cmd.exe:3444 |
| 8:16:21.0734074 PM | hehda.exe:2520 | CreateFile | Open hehda.exe for deletion |
| 8:16:21.0762068 PM | hehda.exe:2520 | Process Exit | Terminate (Exit Status: 0) |
| 8:16:22.2149834 PM | cmd.exe:3444 | SetDispositionInformationFile | Delete hehda.exe |
| 8:16:22.2172112 PM | cmd.exe:3444 | Process Exit | Terminate |

This demonstrates a common anti-forensics technique where malware self-deletes after payload delivery.

### HTTP Filter Service

[Sample/Noriben_09_Apr_13__20_16_13_368000.txt:5]() shows system service modification:

```
[CreateProcess] services.exe:680 > "C:\WINDOWS\System32\svchost.exe -k HTTPFilter"	[Child PID: 3512]
```

The malware triggered Windows to start an HTTPFilter service (PID 3512), indicating HTTP-related functionality was registered.

**Sources:** [Sample/Noriben_09_Apr_13__20_16_13_368000.txt:1-5](), [Sample/Noriben_09_Apr_13__20_16_13_368000.csv:12-13,335-356]()

---

## File System Modifications

### Malware Payload Drops

The malware created a hidden directory structure in `C:\RECYCLER` with obfuscated naming:

```mermaid
graph TD
    Root["C:\RECYCLER"]
    
    Root --> User1["S-1-5-21-861567501-412668190-725345543-500<br/>(Administrator SID)"]
    Root --> User2["S-1-5-18<br/>(SYSTEM SID)"]
    
    User1 --> Hash1["$fab110457830839344b58457ddd1f357"]
    User2 --> Hash2["$fab110457830839344b58457ddd1f357"]
    
    Hash1 --> L1["L/<br/>(Empty directory)"]
    Hash1 --> U1["U/<br/>(Empty directory)"]
    Hash1 --> At1["@<br/>(Config file)<br/>MD5: 1a2bb299acc354c42a8f05307e6de78c"]
    Hash1 --> N1["n<br/>(DLL payload)<br/>MD5: cfaddbb43ba973f8d15d7d2e50c63476"]
    
    Hash2 --> L2["L/<br/>(Empty directory)"]
    Hash2 --> U2["U/<br/>(Empty directory)"]
    Hash2 --> At2["@<br/>(Config file)<br/>MD5: 1a2bb299acc354c42a8f05307e6de78c"]
    Hash2 --> N2["n<br/>(DLL payload)<br/>MD5: cfaddbb43ba973f8d15d7d2e50c63476"]
    
    style At1 fill:#ffcccc
    style N1 fill:#ffcccc
    style At2 fill:#ffcccc
    style N2 fill:#ffcccc
```

Key dropped files from [Sample/Noriben_09_Apr_13__20_16_13_368000.txt:9-19]():

| File | Type | MD5 Hash | Size |
|------|------|----------|------|
| `@` | Configuration | 1a2bb299acc354c42a8f05307e6de78c | 2,048 bytes |
| `n` | DLL Payload | cfaddbb43ba973f8d15d7d2e50c63476 | 28,672 bytes |
| `L/` | Directory | N/A | Empty |
| `U/` | Directory | N/A | Empty |

The hexadecimal GUID `$fab110457830839344b58457ddd1f357` appears to be a campaign or variant identifier. Files were dropped under both the Administrator SID (`S-1-5-21-...`) and SYSTEM SID (`S-1-5-18`) for privilege escalation.

### File Drop Timeline

[Sample/Noriben_09_Apr_13__20_16_13_368000.csv:35-50]() shows the precise creation sequence:

```
8:16:19.3786343 PM | hehda.exe:2520 | CreateFile | $fab110457830839344b58457ddd1f357 [OpenResult: Created]
8:16:19.3944578 PM | hehda.exe:2520 | CreateFile | L [OpenResult: Created]
8:16:19.3950640 PM | hehda.exe:2520 | CreateFile | U [OpenResult: Created]
8:16:19.4124651 PM | hehda.exe:2520 | CreateFile | @ [OpenResult: Created]
8:16:19.4135593 PM | hehda.exe:2520 | WriteFile | @ [Offset: 0, Length: 2,048]
8:16:19.4149457 PM | hehda.exe:2520 | CreateFile | n [OpenResult: Created]
8:16:19.4152378 PM | hehda.exe:2520 | WriteFile | n [Offset: 0, Length: 28,672]
```

The entire payload deployment occurred within 30 milliseconds (3:16:19.378 to 3:16:19.415 PM).

**Sources:** [Sample/Noriben_09_Apr_13__20_16_13_368000.txt:7-23](), [Sample/Noriben_09_Apr_13__20_16_13_368000.csv:32-50]()

---

## Registry Persistence Mechanisms

### COM Object Hijacking

The malware registered two malicious COM objects pointing to the dropped DLL:

**Administrator Context** - [Sample/Noriben_09_Apr_13__20_16_13_368000.txt:85-88]():

```
[CreateKey] hehda.exe:2520 > HKCU\Software\Classes\CLSID\{fbeb8a05-beee-4442-804e-409d6c4515e9}\InprocServer32
[Set Value] hehda.exe:2520 > ...InprocServer32\ThreadingModel = Both
[Set Value] hehda.exe:2520 > ...InprocServer32\(Default) = C:\RECYCLER\...\n.
```

**SYSTEM Context** - [Sample/Noriben_09_Apr_13__20_16_13_368000.txt:125]():

```
[Set Value] hehda.exe:2520 > HKCR\CLSID\{5839FCA9-774D-42A1-ACDA-D6A79037F57F}\InprocServer32\(Default) = C:\RECYCLER\S-1-5-18\...\n.
```

The corresponding CSV events [Sample/Noriben_09_Apr_13__20_16_13_368000.csv:46-50,219]() show the precise registry writes:

```
8:16:19.4156809 PM | hehda.exe:2520 | RegCreateKey | HKCU\Software\Classes\clsid
8:16:19.4157175 PM | hehda.exe:2520 | RegCreateKey | HKCU\...\{fbeb8a05-beee-4442-804e-409d6c4515e9}
8:16:19.4169213 PM | hehda.exe:2520 | RegCreateKey | ...InprocServer32
8:16:19.4170161 PM | hehda.exe:2520 | RegSetValue | ThreadingModel = "Both"
8:16:19.4170616 PM | hehda.exe:2520 | RegSetValue | (Default) = "C:\RECYCLER\...\n."
```

These CLSIDs provide automatic execution when any application loads COM objects, achieving persistence without traditional Run keys.

### Security Service Disablement

The malware disabled Windows Security Center and Firewall services:

**SharedAccess (Windows Firewall)** - [Sample/Noriben_09_Apr_13__20_16_13_368000.txt:94-98]():

```
[Set Value] services.exe:680 > HKLM\...\SharedAccess\Type = 32
[Set Value] services.exe:680 > HKLM\...\SharedAccess\Start = 4
[Set Value] services.exe:680 > HKLM\...\SharedAccess\DeleteFlag = 1
```

**wscsvc (Security Center)** - [Sample/Noriben_09_Apr_13__20_16_13_368000.txt:103-105,113-114]():

```
[Set Value] services.exe:680 > HKLM\...\wscsvc\Type = 32
[Set Value] services.exe:680 > HKLM\...\wscsvc\Start = 4
[Set Value] services.exe:680 > HKLM\...\wscsvc\DeleteFlag = 1
```

Setting `Start = 4` configures services to "Disabled" state. The `DeleteFlag = 1` marks services for deletion on next boot.

```mermaid
graph LR
    Malware["hehda.exe:2520"]
    Services["services.exe:680"]
    
    Malware -->|"Triggers service<br/>state changes"| Services
    
    Services --> Firewall["SharedAccess Service<br/>Type=32 Start=4<br/>DeleteFlag=1"]
    Services --> SecCenter["wscsvc Service<br/>Type=32 Start=4<br/>DeleteFlag=1"]
    
    Firewall --> FW_Result["Windows Firewall<br/>DISABLED"]
    SecCenter --> SC_Result["Security Center<br/>DISABLED"]
```

**Sources:** [Sample/Noriben_09_Apr_13__20_16_13_368000.txt:72-176](), [Sample/Noriben_09_Apr_13__20_16_13_368000.csv:46-50,94-118,219]()

---

## Network Communications

### DNS Resolution Activity

The malware performed DNS queries to multiple nameservers:

| Time | Source | Destination | Query |
|------|--------|-------------|-------|
| 8:16:19.2066062 PM | hehda.exe:2520 | google-public-dns-a.google.com:53 | UDP Send (31 bytes) |
| 8:16:19.2279930 PM | google-public-dns-a.google.com:53 | hehda.exe:2520 | UDP Receive (47 bytes) |
| 8:16:19.3828909 PM | hehda.exe:2520 | 83.133.123.20:53 | UDP Send (20 bytes) |

From [Sample/Noriben_09_Apr_13__20_16_13_368000.txt:180-181,184](), the resolved names were used for:
- Initial C2 communication via Google DNS (8.8.8.8)
- Secondary DNS queries to 83.133.123.20 (likely European DNS server)

### HTTP Command and Control

The primary C2 communication occurred via HTTP:

[Sample/Noriben_09_Apr_13__20_16_13_368000.csv:30-33]() shows the HTTP session:

```
8:16:19.3574826 PM | hehda.exe:2520 | TCP Send | 50.22.196.70-static.reverse.softlayer.com:http | Length: 70
8:16:19.3587682 PM | hehda.exe:2520 | TCP Receive | 50.22.196.70:http | Length: 706
8:16:19.3770971 PM | hehda.exe:2520 | TCP Disconnect | 50.22.196.70:http
```

The C2 server `50.22.196.70-static.reverse.softlayer.com` responded with 706 bytes, likely containing configuration data or additional payloads. This IP is hosted on SoftLayer infrastructure (IBM Cloud).

### Additional Network Indicators

[Sample/Noriben_09_Apr_13__20_16_13_368000.txt:187-202]() reveals suspicious UDP traffic:

```
[UDP] services.exe:680 > 206.254.253.254:16471
[UDP] services.exe:680 > 190.254.253.254:16471
[UDP] services.exe:680 > 182.254.253.254:16471
...
```

Multiple UDP packets sent to port 16471 across different IPs suggest scanning or beaconing activity. The pattern of sequential IP ranges indicates potential DDoS bot functionality or peer discovery.

**Unique Host Summary** from [Sample/Noriben_09_Apr_13__20_16_13_368000.txt:204-220]():

| Host | Purpose |
|------|---------|
| `google-public-dns-a.google.com` | Initial DNS resolution |
| `50.22.196.70-static.reverse.softlayer.com` | C2 server |
| `83.133.123.20` | Secondary DNS queries |
| `239.255.255.250` | SSDP multicast (UPnP discovery) |
| `*.254.253.254` ranges | UDP scanning/beaconing targets |

```mermaid
sequenceDiagram
    participant M as hehda.exe:2520
    participant DNS1 as Google DNS<br/>8.8.8.8:53
    participant DNS2 as 83.133.123.20:53
    participant C2 as 50.22.196.70:80
    participant Targets as Scan Targets<br/>*.254.253.254:16471
    
    M->>DNS1: DNS Query (31 bytes)
    DNS1->>M: DNS Response (47 bytes)
    
    M->>DNS2: DNS Query (20 bytes)
    Note over DNS2: No response captured
    
    M->>C2: HTTP GET (70 bytes)
    C2->>M: HTTP Response (706 bytes)
    M->>C2: Disconnect
    
    Note over M: Spawn cmd.exe
    Note over M: Self-delete
    
    M->>Targets: UDP Scan<br/>Multiple IPs:16471
```

**Sources:** [Sample/Noriben_09_Apr_13__20_16_13_368000.txt:178-220](), [Sample/Noriben_09_Apr_13__20_16_13_368000.csv:22-33,36-37,53-56,220-221,287-292]()

---

## Behavior Classification and IOCs

### Malware Capabilities Summary

Based on the captured activity, `hehda.exe` exhibits the following capabilities:

```mermaid
graph TB
    Malware["hehda.exe<br/>Trojan/Backdoor"]
    
    Malware --> Persist["Persistence"]
    Malware --> AntiForensics["Anti-Forensics"]
    Malware --> Defense["Defense Evasion"]
    Malware --> C2["Command & Control"]
    Malware --> Discovery["Network Discovery"]
    
    Persist --> P1["COM Object Hijacking<br/>2 CLSIDs registered"]
    Persist --> P2["DLL payload in C:\RECYCLER<br/>Hidden directory"]
    
    AntiForensics --> AF1["Self-deletion via cmd.exe"]
    AntiForensics --> AF2["Uses SYSTEM and User SIDs"]
    
    Defense --> D1["Disable Windows Firewall"]
    Defense --> D2["Disable Security Center"]
    Defense --> D3["Delete security services"]
    
    C2 --> C1["HTTP C2: 50.22.196.70"]
    C2 --> C2_1["DNS via Google Public DNS"]
    
    Discovery --> Disc1["UDP port scanning"]
    Discovery --> Disc2["SSDP/UPnP discovery"]
```

### Indicators of Compromise

**File System IOCs:**

| Indicator Type | Value |
|----------------|-------|
| Dropped File | `C:\RECYCLER\*\$fab110457830839344b58457ddd1f357\@` |
| Dropped File | `C:\RECYCLER\*\$fab110457830839344b58457ddd1f357\n` |
| MD5 (Config) | `1a2bb299acc354c42a8f05307e6de78c` |
| MD5 (Payload) | `cfaddbb43ba973f8d15d7d2e50c63476` |
| Directory Pattern | `C:\RECYCLER\S-1-5-*\$fab110457830839344b58457ddd1f357\` |

**Registry IOCs:**

| Indicator Type | Value |
|----------------|-------|
| COM CLSID | `{fbeb8a05-beee-4442-804e-409d6c4515e9}` |
| COM CLSID | `{5839FCA9-774D-42A1-ACDA-D6A79037F57F}` |
| Registry Path | `HKCU\Software\Classes\CLSID\{fbeb8a05-beee-4442-804e-409d6c4515e9}\InprocServer32` |
| Registry Path | `HKCR\CLSID\{5839FCA9-774D-42A1-ACDA-D6A79037F57F}\InprocServer32` |

**Network IOCs:**

| Indicator Type | Value | Notes |
|----------------|-------|-------|
| C2 IP | `50.22.196.70` | SoftLayer/IBM Cloud hosting |
| C2 Hostname | `50.22.196.70-static.reverse.softlayer.com` | HTTP traffic |
| DNS Server | `83.133.123.20` | Secondary DNS queries |
| Scan Port | `16471/UDP` | Beacon/scanning activity |
| IP Range | `*.254.253.254` | Scanning targets |

**Sources:** [Sample/Noriben_09_Apr_13__20_16_13_368000.txt:1-220](), [Sample/Noriben_09_Apr_13__20_16_13_368000.csv:1-363]()

---

## Using CSV Data for Deep Dive Analysis

While the text report provides a high-level summary, the CSV file contains granular event details essential for forensic investigation.

### Timing Analysis Example

The CSV timestamp precision allows reconstruction of exact execution sequences. For instance, examining the DLL registration:

[Sample/Noriben_09_Apr_13__20_16_13_368000.csv:46-50]():

```csv
"8:16:19.4156809 PM","hehda.exe","2520","RegCreateKey","HKCU\Software\Classes\clsid","SUCCESS","..."
"8:16:19.4157175 PM","hehda.exe","2520","RegCreateKey","HKCU\...\{fbeb8a05-beee-4442-804e-409d6c4515e9}","SUCCESS","..."
"8:16:19.4169213 PM","hehda.exe","2520","RegCreateKey","...InprocServer32","SUCCESS","..."
"8:16:19.4170161 PM","hehda.exe","2520","RegSetValue","...ThreadingModel","SUCCESS","Type: REG_SZ, Length: 10, Data: Both"
"8:16:19.4170616 PM","hehda.exe","2520","RegSetValue","...(Default)","SUCCESS","Type: REG_SZ, Length: 184, Data: C:\RECYCLER\..."
```

This sequence occurred in **1.38 milliseconds** (4156809 to 4170616 microseconds), demonstrating rapid automation.

### Detail Field Analysis

The CSV `Detail` column provides information not present in the text report. For example, [Sample/Noriben_09_Apr_13__20_16_13_368000.csv:43]():

```csv
"8:16:19.4135593 PM","hehda.exe","2520","WriteFile","C:\RECYCLER\...\@","SUCCESS","Offset: 0, Length: 2,048"
```

This reveals the configuration file (`@`) is exactly 2,048 bytes, while the DLL payload (`n`) is 28,672 bytes [Sample/Noriben_09_Apr_13__20_16_13_368000.csv:45]().

### Result Code Analysis

Failed operations often reveal anti-analysis checks. For instance, [Sample/Noriben_09_Apr_13__20_16_13_368000.csv:51]():

```csv
"8:16:19.4270537 PM","hehda.exe","2520","RegDeleteValue","HKLM\...\Run\Windows Defender","NAME NOT FOUND",""
```

The malware attempted to delete a Windows Defender Run key that didn't exist, suggesting it targets specific security products.

### Process Exit Analysis

[Sample/Noriben_09_Apr_13__20_16_13_368000.csv:338]() provides forensic detail about malware termination:

```csv
"8:16:21.0762068 PM","hehda.exe","2520","Process Exit","","SUCCESS","Exit Status: 0, User Time: 3.5000000 seconds, Kernel Time: 0.0937500 seconds, Private Bytes: 1,036,288, Peak Private Bytes: 3,268,608, Working Set: 2,650,112, Peak Working Set: 2,715,648"
```

Key observations:
- **Exit Status: 0** - Clean exit (not crashed)
- **User Time: 3.5s** - CPU time spent in user mode
- **Peak Private Bytes: 3,268,608** (~3.1 MB) - Maximum memory allocation
- **Total Runtime: ~6 seconds** (8:16:15 to 8:16:21)

### CSV Query Patterns

Analysts can use CSV filtering to answer specific questions:

| Question | CSV Filter Pattern |
|----------|-------------------|
| "What files did hehda.exe create?" | `Process Name == "hehda.exe" AND Operation CONTAINS "CreateFile"` |
| "What registry keys persist after reboot?" | `Operation CONTAINS "RegSetValue" AND Path CONTAINS "Run"` |
| "Did malware inject into other processes?" | `Operation == "WriteProcessMemory"` |
| "What was the first network connection?" | `Process Name == "hehda.exe" AND Operation CONTAINS "TCP"` |

**Sources:** [Sample/Noriben_09_Apr_13__20_16_13_368000.csv:1-363]()

---

## Correlating Text Report with Raw CSV Events

Understanding the transformation from raw CSV to summarized text helps analysts validate findings:

```mermaid
flowchart LR
    CSV["CSV Events<br/>363 filtered entries"]
    
    CSV --> Parse["Noriben Processing"]
    
    Parse --> Cat1["Process Events<br/>Filter: CreateProcess<br/>Lines 12-13, 335, etc."]
    Parse --> Cat2["File Events<br/>Filter: CreateFile, WriteFile<br/>Lines 32-50, etc."]
    Parse --> Cat3["Registry Events<br/>Filter: Reg*<br/>Lines 46-51, etc."]
    Parse --> Cat4["Network Events<br/>Filter: TCP, UDP<br/>Lines 22-33, etc."]
    
    Cat1 --> TXT1["Text: Processes Created<br/>3 entries"]
    Cat2 --> TXT2["Text: File Activity<br/>70 entries"]
    Cat3 --> TXT3["Text: Registry Activity<br/>176 entries"]
    Cat4 --> TXT4["Text: Network Traffic<br/>44 entries"]
    
    TXT1 --> Report["Noriben Text Report"]
    TXT2 --> Report
    TXT3 --> Report
    TXT4 --> Report
```

### Example Correlation: File Creation

**CSV Event** [Sample/Noriben_09_Apr_13__20_16_13_368000.csv:38]():
```csv
"8:16:19.3944578 PM","hehda.exe","2520","CreateFile","C:\RECYCLER\...\L","SUCCESS","Desired Access: Generic Write, Disposition: OpenIf, Options: Directory, Attributes: HS, ShareMode: None, AllocationSize: 0, OpenResult: Created"
```

**Text Report Entry** [Sample/Noriben_09_Apr_13__20_16_13_368000.txt:10]():
```
[New Folder] hehda.exe:2520 > C:\RECYCLER\S-1-5-21-861567501-412668190-725345543-500\$fab110457830839344b58457ddd1f357\L
```

The text report labels this as `[New Folder]` based on the CSV fields:
- `Options: Directory` - Indicates folder creation
- `OpenResult: Created` - Confirms new creation (not opened existing)
- `Attributes: HS` - Hidden + System attributes

### Example Correlation: Network Communication

**CSV Events** [Sample/Noriben_09_Apr_13__20_16_13_368000.csv:30-31]():
```csv
"8:16:19.3574826 PM","hehda.exe","2520","TCP Send","VM-XP-Test.home:1226 -> 50.22.196.70-static.reverse.softlayer.com:http","SUCCESS","Length: 70"
"8:16:19.3587682 PM","hehda.exe","2520","TCP Receive","VM-XP-Test.home:1226 -> 50.22.196.70-static.reverse.softlayer.com:http","SUCCESS","Length: 706"
```

**Text Report Entries** [Sample/Noriben_09_Apr_13__20_16_13_368000.txt:182-183]():
```
[TCP] hehda.exe:2520 > 50.22.196.70-static.reverse.softlayer.com:80
[TCP] 50.22.196.70-static.reverse.softlayer.com:80 > hehda.exe:2520
```

The report pairs bi-directional traffic (Send + Receive) into two lines showing both directions of the TCP session.

**Sources:** [Sample/Noriben_09_Apr_13__20_16_13_368000.txt:1-220](), [Sample/Noriben_09_Apr_13__20_16_13_368000.csv:1-363]()

---

## Analysis Best Practices Demonstrated

This walkthrough illustrates several key analysis techniques:

1. **Timeline Reconstruction** - Use CSV timestamps to understand attack sequence and timing
2. **Persistence Identification** - Look for registry modifications, dropped files, and service changes
3. **Anti-Forensics Detection** - Identify self-deletion, service disablement, and cleanup attempts
4. **Network IOC Extraction** - Document C2 infrastructure, DNS servers, and scanning behavior
5. **Cross-Reference Validation** - Correlate text report findings with detailed CSV events
6. **Memory/Performance Analysis** - Examine process exit statistics for resource usage patterns

For additional analysis techniques and interpretation guidance, see [Interpreting Results](#6.3). For information on batch processing multiple samples, see [Batch Processing](#8.1).

**Sources:** [Sample/Noriben_09_Apr_13__20_16_13_368000.txt:1-220](), [Sample/Noriben_09_Apr_13__20_16_13_368000.csv:1-363]()

---

# Page: Utilities and Helper Tools

# Utilities and Helper Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NoribenRead.py](NoribenRead.py)

</details>



This document covers auxiliary tools that complement the core Noriben analysis functionality. These utilities provide post-analysis capabilities such as searching, querying, and aggregating results across multiple malware analysis sessions.

**Scope**: This page documents standalone helper scripts included in the Noriben distribution. For the core analysis engine, see [Core Analysis Engine](#3). For automated sandbox orchestration, see [Automated Sandbox System](#5). For understanding output formats that these utilities process, see [Analysis Output and Reports](#6).

## Overview

Noriben includes supplementary utilities designed to work with analysis outputs after execution completes. The primary utility is **NoribenRead.py**, which provides search and aggregation capabilities across multiple Noriben report archives.

| Utility | Purpose | Primary Use Case |
|---------|---------|------------------|
| `NoribenRead.py` | Search and query Noriben ZIP archives | Batch analysis, IOC hunting, pattern detection across multiple samples |

These tools are particularly valuable when processing large sets of malware samples, enabling analysts to identify patterns, search for specific indicators, and correlate behaviors across multiple analysis sessions.

Sources: [NoribenRead.py:1-112]()

## NoribenRead.py - Report Search Utility

### Purpose and Functionality

`NoribenRead.py` is a command-line utility that extracts and searches content within `_NoribenReport.zip` archives produced by Noriben analysis sessions. It provides grep-like functionality specifically tailored for Noriben's output format, enabling efficient searching across single archives or entire directories of analysis results.

**Key Capabilities:**
- Extract and search TXT or CSV reports from ZIP archives without manual extraction
- Search individual archives or recursively scan directory trees
- Case-sensitive or case-insensitive pattern matching
- Optional filename display for context or clean output
- Support for searching specific files within archives by name

Sources: [NoribenRead.py:1-112]()

### Architecture and Workflow

#### Search Process Flow

```mermaid
flowchart TD
    START["User Executes NoribenRead.py"] --> ARGS["Parse Command-Line Arguments"]
    ARGS --> MODE{Input Mode?}
    
    MODE -->|"--file"| SINGLE["Process Single Archive"]
    MODE -->|"--dir"| MULTI["Build File List from Directory"]
    
    MULTI --> RECURSIVE{Recursive?}
    RECURSIVE -->|"--recursive"| WALK["os.walk() through subdirectories"]
    RECURSIVE -->|No| TOP["Process only top-level files"]
    
    WALK --> FILELIST["Compiled file list"]
    TOP --> FILELIST
    FILELIST --> LOOP["Iterate over each file"]
    
    SINGLE --> VALIDATE["Validate ZIP filename"]
    LOOP --> VALIDATE
    
    VALIDATE --> CHECK{"Contains '_NoribenReport.zip'?"}
    CHECK -->|No| SKIP["Skip file"]
    CHECK -->|Yes| OPEN["zipfile.ZipFile(archive)"]
    
    OPEN --> ERROR{Valid ZIP?}
    ERROR -->|"BadZipfile"| SKIP
    ERROR -->|Valid| FIND["Find matching file in archive.namelist()"]
    
    FIND --> MATCH{Match found?}
    MATCH -->|No| SKIP
    MATCH -->|Yes| READ["archive.open(filename, 'r')"]
    
    READ --> EXTRACT["txt.readlines()"]
    EXTRACT --> SEARCH["Search each line"]
    
    SEARCH --> PATTERN{Search term provided?}
    PATTERN -->|No| PRINTALL["Print all lines"]
    PATTERN -->|Yes| COMPARE["Line matching logic"]
    
    COMPARE --> CASE{Case sensitivity?}
    CASE -->|"--insensitive"| LOWER["line.lower() comparison"]
    CASE -->|Sensitive| EXACT["Exact string match"]
    
    LOWER --> FOUND{Match?}
    EXACT --> FOUND
    
    FOUND -->|Yes| DISPLAY{Hide filename?}
    FOUND -->|No| NEXT["Next line"]
    
    DISPLAY -->|"--hide"| LINEONLY["Print line only"]
    DISPLAY -->|Show| CONTEXT["Print 'archive_name: line'"]
    
    LINEONLY --> NEXT
    CONTEXT --> NEXT
    PRINTALL --> NEXT
    NEXT --> SEARCH
    
    SKIP --> END["Complete"]
    SEARCH --> END
```

**Process Description:**

1. **Input Selection** - User specifies either a single archive (`--file`) or directory (`--dir`)
2. **File Discovery** - For directory mode, `os.walk()` builds a list of all files, respecting `--recursive` flag
3. **Archive Validation** - Each file is checked for `_NoribenReport.zip` substring [NoribenRead.py:21-22]()
4. **ZIP Processing** - Archives are opened using `zipfile.ZipFile()` with error handling for corrupt files [NoribenRead.py:25-27]()
5. **File Extraction** - Specified log type (`txt`, `csv`, or custom filename) is located in `archive.namelist()` [NoribenRead.py:30-40]()
6. **Line-by-Line Search** - Each line is compared against search pattern if provided [NoribenRead.py:46-65]()
7. **Result Output** - Matching lines are printed with optional archive context

Sources: [NoribenRead.py:10-107]()

#### File Matching Logic

```mermaid
flowchart LR
    LOGARG["--log argument"] --> TYPE{Argument Type?}
    
    TYPE -->|"'txt'"| FINDTXT["Match: startswith('Noriben') AND endswith('txt')"]
    TYPE -->|"'csv'"| FINDCSV["Match: startswith('Noriben') AND endswith('csv')"]
    TYPE -->|"filename"| EXACT["Match: filename == argument"]
    
    FINDTXT --> NAMELIST["Iterate archive.namelist()"]
    FINDCSV --> NAMELIST
    EXACT --> NAMELIST
    
    NAMELIST --> MATCH["Return first match"]
```

The `--log` parameter uses different matching strategies based on input:
- **Extension-based** (`txt`, `csv`): Searches for files starting with `Noriben` and ending with the specified extension [NoribenRead.py:12-13, 32-35]()
- **Exact match** (any other string): Matches the exact filename within the archive [NoribenRead.py:36-40]()

This allows flexibility to extract standard report formats or custom files included in the archive.

Sources: [NoribenRead.py:8-40]()

### Command-Line Interface

#### Arguments Reference

| Argument | Short | Required | Description | Example |
|----------|-------|----------|-------------|---------|
| `--file` | `-f` | No* | Path to single `_NoribenReport.zip` archive | `-f malware123_NoribenReport.zip` |
| `--dir` | `-d` | No* | Directory containing Noriben archives | `-d ./results/` |
| `--recursive` | - | No | Recursively search subdirectories | `--recursive` |
| `--log` | `-l` | **Yes** | Log type to search: `txt`, `csv`, or specific filename | `-l txt` |
| `--search` | `-s` | No | Search pattern to match within logs | `-s "CreateProcess"` |
| `--hide` | - | No | Hide archive filename from output (show only matching lines) | `--hide` |
| `--insensitive` | `-i` | No | Case-insensitive search | `-i` |

\* Either `--file` or `--dir` must be specified [NoribenRead.py:88-90]()

Sources: [NoribenRead.py:76-84]()

#### Usage Patterns

**Pattern 1: Search Single Archive**
```bash
# Search for "CreateProcess" events in text report
python NoribenRead.py --file sample_NoribenReport.zip --log txt --search "CreateProcess"

# Case-insensitive search for registry modifications
python NoribenRead.py -f sample_NoribenReport.zip -l txt -s "regsetvalue" -i
```

**Pattern 2: Batch Search Across Directory**
```bash
# Search all archives in directory for network activity
python NoribenRead.py --dir ./results/ --log txt --search "UDP Send"

# Recursively search for file creation events, hide filenames
python NoribenRead.py -d ./archive/ --recursive -l csv -s "CreateFile" --hide
```

**Pattern 3: Extract Full Reports**
```bash
# Dump entire text report from archive
python NoribenRead.py -f sample_NoribenReport.zip -l txt

# Extract custom file from archive
python NoribenRead.py -f sample_NoribenReport.zip -l "postexec_output.txt"
```

Sources: [NoribenRead.py:75-107]()

### Internal Implementation

#### Core Functions

```mermaid
graph TB
    MAIN["main()"] --> PARSE["argparse.ArgumentParser()"]
    PARSE --> VALIDATE{"--file or --dir?"}
    
    VALIDATE -->|"Neither"| EXIT["print('You're holding it wrong')<br/>sys.exit(1)"]
    VALIDATE -->|"--file"| DIRECT["search_archive(args)<br/>Process single file"]
    VALIDATE -->|"--dir"| BUILD["Build file list"]
    
    BUILD --> GLOB["glob.iglob(args.dir)"]
    GLOB --> WALK["os.walk(result)"]
    WALK --> RECCHECK{args.recursive?}
    RECCHECK -->|No| BREAK["break after first level"]
    RECCHECK -->|Yes| CONTINUE["Continue walking subdirectories"]
    
    BREAK --> FILELIST["files.append(fname)"]
    CONTINUE --> FILELIST
    
    FILELIST --> ITERATE["for file in files"]
    ITERATE --> CALL["search_archive(args)"]
    
    CALL --> SEARCHFUNC["search_archive(args)"]
    SEARCHFUNC --> EXTRACT["Extract archive_name<br/>from file path"]
    EXTRACT --> ZIPOPEN["zipfile.ZipFile(args.file)"]
    ZIPOPEN --> FINDFILE["Locate file in archive"]
    FINDFILE --> READLINES["txt.readlines()"]
    READLINES --> LINELOOP["for line in contents"]
    
    LINELOOP --> SEARCHTERM{args.search?}
    SEARCHTERM -->|No| PRINTLINE["print(line)"]
    SEARCHTERM -->|Yes| MATCHLOGIC["Case-sensitive/insensitive match"]
    
    MATCHLOGIC --> FOUND{Match?}
    FOUND -->|Yes| HIDECHECK{args.hide?}
    FOUND -->|No| NEXTLINE["Continue to next line"]
    
    HIDECHECK -->|Yes| PRINTBARE["print(line)"]
    HIDECHECK -->|No| PRINTCONTEXT["print(archive_name: line)"]
    
    PRINTLINE --> NEXTLINE
    PRINTBARE --> NEXTLINE
    PRINTCONTEXT --> NEXTLINE
    NEXTLINE --> LINELOOP
    
    DIRECT --> DONE["sys.exit(0)"]
    EXIT --> DONE
```

**Function: `search_archive(args)`** [NoribenRead.py:10-72]()

This function performs the core archive search logic:

1. **Archive Name Extraction** - Parses file path to create friendly display name [NoribenRead.py:15-19]()
   - Format: `parent_dir/filename_prefix` (strips `_NoribenReport.zip` suffix)
   - Example: `malware/sample123` from `results/malware/sample123_NoribenReport.zip`

2. **ZIP Validation** - Checks filename contains `_NoribenReport.zip` to avoid processing unrelated files [NoribenRead.py:21-22]()

3. **Archive Opening** - Opens ZIP with exception handling for `BadZipfile` errors [NoribenRead.py:24-27]()

4. **File Location** - Searches `archive.namelist()` for target file [NoribenRead.py:30-43]()
   - If `--log` is `txt` or `csv`: matches files starting with `Noriben` and ending with extension
   - Otherwise: matches exact filename

5. **Content Reading** - Extracts file contents as line list [NoribenRead.py:38-40]()

6. **Search Execution** - Iterates through lines performing pattern matching [NoribenRead.py:46-72]()
   - Unicode handling with error suppression [NoribenRead.py:47-50]()
   - Case-sensitive or insensitive comparison based on `--insensitive` flag [NoribenRead.py:52-65]()
   - Output includes archive context unless `--hide` is specified

**Function: `main()`** [NoribenRead.py:75-107]()

Entry point that orchestrates file discovery and search execution:

1. **Argument Parsing** - Validates required parameters [NoribenRead.py:76-90]()
2. **File Collection** - Builds list based on input mode:
   - Single file: Direct call to `search_archive()`
   - Directory: Uses `glob.iglob()` + `os.walk()` for file discovery [NoribenRead.py:96-102]()
3. **Batch Processing** - Iterates collected files, updating `args.file` for each [NoribenRead.py:104-106]()

Sources: [NoribenRead.py:10-112]()

### Integration with Noriben Workflow

```mermaid
sequenceDiagram
    participant Analyst
    participant NoribenSandbox as NoribenSandbox.py
    participant VM as Guest VM
    participant Noriben as Noriben.py
    participant FS as File System
    participant NoribenRead as NoribenRead.py
    
    Note over Analyst,NoribenRead: Analysis Phase (Multiple Samples)
    
    loop For each malware sample
        Analyst->>NoribenSandbox: Execute with sample
        NoribenSandbox->>VM: Deploy and execute
        VM->>Noriben: Run analysis
        Noriben->>VM: Generate reports
        Noriben->>VM: Create ZIP archive
        VM->>NoribenSandbox: Return _NoribenReport.zip
        NoribenSandbox->>FS: Store in results directory
    end
    
    Note over Analyst,NoribenRead: Post-Analysis Phase (Aggregation)
    
    Analyst->>NoribenRead: python NoribenRead.py --dir results/ --log txt --search "pattern"
    activate NoribenRead
    
    NoribenRead->>FS: os.walk(results/)
    FS-->>NoribenRead: File list
    
    loop For each ZIP archive
        NoribenRead->>NoribenRead: zipfile.ZipFile(archive)
        NoribenRead->>NoribenRead: Extract and search contents
        NoribenRead->>Analyst: Print matching lines with context
    end
    
    deactivate NoribenRead
    
    Note over Analyst: Analyst reviews aggregated results,<br/>identifies patterns across samples
```

**Workflow Context:**

NoribenRead.py operates in the **post-analysis aggregation phase**, after multiple Noriben analysis sessions have completed. It serves as a bridge between individual analysis artifacts and higher-level threat intelligence:

1. **Batch Analysis Storage** - Automated sandbox runs produce multiple `_NoribenReport.zip` files in a results directory
2. **Cross-Sample Analysis** - Analyst uses NoribenRead.py to search for specific indicators across all samples
3. **Pattern Detection** - Common behaviors, IOCs, or techniques are identified through aggregated searches
4. **Report Filtering** - Specific event types or artifacts can be extracted without manually opening each archive

Sources: [NoribenRead.py:1-112]()

### Practical Use Cases

#### Use Case 1: IOC Hunting Across Sample Set

**Scenario**: Security team receives 50 suspicious executables. After analysis, they want to identify which samples attempt to modify registry run keys.

```bash
# Search for registry persistence mechanisms
python NoribenRead.py --dir ./malware_batch/ --recursive \
  --log txt --search "RegSetValue" -i | grep -i "run"

# Example output:
# malware/sample01: RegSetValue,HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Run,Updater
# malware/sample07: RegSetValue,HKCU\Software\Microsoft\Windows\CurrentVersion\Run,svchost
# malware/sample23: RegSetValue,HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\RunOnce,loader
```

#### Use Case 2: Network Communication Analysis

**Scenario**: Analyst needs to extract all network destinations contacted by analyzed samples to update firewall rules.

```bash
# Extract UDP communications, hide archive names for clean list
python NoribenRead.py -d ./results/ -l csv -s "UDP Send" --hide | \
  cut -d',' -f4 | sort -u

# Example output:
# 192.168.1.100:53
# 8.8.8.8:53
# 45.33.32.156:8080
# 185.243.218.27:443
```

#### Use Case 3: File System Activity Correlation

**Scenario**: Identify samples that drop files in temporary directories with executable extensions.

```bash
# Search for CreateFile events in temp directories
python NoribenRead.py --dir ./archives/ -l txt -s "CreateFile" | \
  grep -E "Temp.*\.(exe|dll|bat)" -i

# Example output:
# ransomware/variant_a: CreateFile,C:\Users\Admin\AppData\Local\Temp\setup.exe
# ransomware/variant_b: CreateFile,C:\Windows\Temp\payload.dll
```

#### Use Case 4: Custom Report Extraction

**Scenario**: Extract post-execution script outputs from multiple analysis sessions.

```bash
# Extract custom postexec output file from archives
for archive in results/*_NoribenReport.zip; do
  echo "=== $archive ==="
  python NoribenRead.py -f "$archive" -l "postexec_output.txt"
done
```

Sources: [NoribenRead.py:1-112]()

### Error Handling and Edge Cases

#### Error Conditions

| Condition | Detection | Behavior |
|-----------|-----------|----------|
| **No input specified** | Neither `--file` nor `--dir` provided | Prints `"You're holding it wrong"` and exits [NoribenRead.py:88-90]() |
| **Invalid ZIP file** | `zipfile.BadZipfile` exception | Silently skips file and continues [NoribenRead.py:26-27]() |
| **File not in archive** | Filename not found in `namelist()` | Returns `1` and continues to next archive [NoribenRead.py:41-43]() |
| **Unicode decode error** | Line contains invalid UTF-8 | Suppressed with `pass`, line processing continues [NoribenRead.py:49-50]() |
| **Path parsing error** | `IndexError` when splitting path | Prints error with filename, exits [NoribenRead.py:17-19]() |

#### Design Considerations

**Silent Failures**: The utility employs permissive error handling to enable batch processing:
- Invalid ZIP files don't halt execution [NoribenRead.py:26-27]()
- Missing files within archives are skipped [NoribenRead.py:41-43]()
- Unicode errors in content don't prevent searching remaining lines [NoribenRead.py:49-50]()

This design prioritizes completing searches across large sample sets over strict error reporting, allowing analysts to review partial results even when some archives are corrupted.

**Archive Name Formatting**: The archive name extraction attempts to preserve directory structure context [NoribenRead.py:16]():
```
Input:  results/campaign_x/sample123_NoribenReport.zip
Output: campaign_x/sample123
```

This helps analysts understand sample organization when reviewing aggregated search results.

Sources: [NoribenRead.py:10-72]()

### Limitations and Future Enhancements

**Current Limitations:**

1. **No Structured Output** - Results are printed as plain text; no JSON/CSV export option for programmatic processing
2. **Simple Pattern Matching** - Only supports literal string search; no regex support [NoribenRead.py:51-65]()
3. **Sequential Processing** - Processes archives one at a time; no parallel processing for large datasets
4. **Memory Loading** - Entire file contents loaded into memory via `readlines()` [NoribenRead.py:34, 39]()
5. **Limited File Type Support** - Hardcoded to search `txt` and `csv` extensions [NoribenRead.py:8]()

**Workarounds:**

- **Regex Support**: Pipe output to `grep -E` for regex patterns
- **Structured Data**: Pipe to `jq`, `csvkit`, or custom parsers for further processing
- **Parallel Processing**: Use GNU `parallel` to run multiple NoribenRead.py instances

Sources: [NoribenRead.py:1-112]()

## Summary

NoribenRead.py provides essential post-analysis capabilities for working with Noriben report archives:

- **Efficient Search**: Extracts and searches ZIP archives without manual extraction overhead
- **Batch Analysis**: Recursive directory scanning enables searching across hundreds of analysis sessions
- **Flexible Output**: Configurable filename display and case sensitivity adapt to different analysis workflows
- **Integration-Friendly**: Text-based output pipes cleanly to Unix tools for further processing

This utility complements Noriben's core analysis capabilities by enabling cross-sample analysis, IOC aggregation, and pattern detection across malware campaigns. For detailed information on the report formats that NoribenRead.py processes, see [Report Formats](#6.1). For guidance on interpreting search results, see [Interpreting Results](#6.3).

Sources: [NoribenRead.py:1-112]()

---

# Page: NoribenRead.py

# NoribenRead.py

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NoribenRead.py](NoribenRead.py)

</details>



## Purpose and Scope

NoribenRead.py is a report search and analysis utility designed to query across multiple Noriben analysis archives. This tool enables analysts to efficiently search for specific indicators, patterns, or behaviors across dozens or hundreds of malware analysis reports without manually extracting and reviewing each ZIP archive individually.

This document covers:
- Command-line interface and search options
- Archive processing workflow
- Search capabilities and filtering
- Output formatting and presentation

For information about the structure of Noriben report archives themselves, see [Report Archives](#6.2). For understanding what data is contained in the reports being searched, see [Report Formats](#6.1).

---

## Overview

NoribenRead.py serves as a batch analysis tool for Noriben's output. When NoribenSandbox.py completes an automated analysis, it creates a `_NoribenReport.zip` archive containing multiple report files (TXT, CSV, timeline, and PML). Manually extracting and searching through these archives becomes impractical when analyzing multiple samples. NoribenRead.py solves this problem by:

1. **Opening ZIP archives** without extraction to temporary files
2. **Searching specific report types** (TXT or CSV files) within the archives
3. **Pattern matching** with optional case-insensitive search
4. **Batch processing** entire directories of report archives
5. **Context-aware output** that identifies which archive contained each match

The tool is particularly valuable for:
- Searching for specific file paths, registry keys, or network indicators across many analyses
- Identifying samples that exhibit similar behaviors
- Building datasets of malware families based on common IOCs
- Validating detection rules across a corpus of samples

**Sources:** [NoribenRead.py:1-112]()

---

## Command-Line Interface

### Argument Reference

| Argument | Short | Type | Required | Description |
|----------|-------|------|----------|-------------|
| `--file` | `-f` | String | Conditional* | Path to a single `_NoribenReport.zip` archive |
| `--dir` | `-d` | String | Conditional* | Path to directory containing report archives |
| `--recursive` | | Flag | No | Traverse subdirectories when using `--dir` |
| `--log` | `-l` | String | Yes | Report type to search: `"txt"`, `"csv"`, or specific filename |
| `--search` | `-s` | String | No | Search pattern to match within the report |
| `--hide` | | Flag | No | Suppress archive name prefix in output |
| `--insensitive` | `-i` | Flag | No | Perform case-insensitive search |

\* Either `--file` or `--dir` must be specified

### Argument Flow and Validation

```mermaid
flowchart TD
    START[["main()"]] --> PARSE["argparse.ArgumentParser()"]
    PARSE --> VALIDATE{{"args.file OR args.dir?"}}
    
    VALIDATE -->|"Neither provided"| ERROR["Print error message<br/>'You're holding it wrong'"]
    ERROR --> EXIT1["sys.exit(1)"]
    
    VALIDATE -->|"args.file provided"| SINGLE["search_archive(args)"]
    SINGLE --> EXIT2["sys.exit(0)"]
    
    VALIDATE -->|"args.dir provided"| GLOB["glob.iglob(args.dir)"]
    GLOB --> WALK["os.walk(result)"]
    WALK --> COLLECT["Collect filenames<br/>into files list"]
    
    COLLECT --> RECURSIVE{{"args.recursive?"}}
    RECURSIVE -->|"False"| BREAK["break after<br/>first level"]
    RECURSIVE -->|"True"| CONTINUE["Continue walking<br/>subdirectories"]
    
    BREAK --> ITERATE
    CONTINUE --> ITERATE["Iterate over<br/>files list"]
    ITERATE --> PROCESS["args.file = file<br/>search_archive(args)"]
    PROCESS --> NEXT{{"More files?"}}
    NEXT -->|"Yes"| ITERATE
    NEXT -->|"No"| DONE[["Exit"]]
    
    style START fill:#e1f5ff
    style ERROR fill:#ffe1e1
    style VALIDATE fill:#fff4e1
    style RECURSIVE fill:#fff4e1
```

**Diagram: Command-Line Argument Processing Flow**

The script implements mutual exclusivity between single-file and directory modes through conditional logic rather than argparse mutual exclusion groups. The `--recursive` flag only affects directory mode, controlling whether `os.walk()` continues beyond the first directory level.

**Sources:** [NoribenRead.py:75-107]()

---

## Archive Processing Workflow

### Core Processing Function

The `search_archive()` function implements the complete workflow for processing a single ZIP archive:

```mermaid
flowchart TD
    ENTRY["search_archive(args)"] --> VALIDATE_EXT{{"args.log in exts?"}}
    VALIDATE_EXT -->|"No (specific filename)"| SET_FNAME["fname = args.log"]
    VALIDATE_EXT -->|"Yes (txt or csv)"| NO_FNAME["fname = ''"]
    
    SET_FNAME --> EXTRACT
    NO_FNAME --> EXTRACT["Extract archive_name<br/>from args.file path"]
    
    EXTRACT --> SPLIT["Split by os.sep<br/>[-2] and [-1]"]
    SPLIT --> FORMAT["Format as<br/>'folder/filename'"]
    FORMAT --> CHECK_NAME{{"Contains<br/>'_NoribenReport.zip'?"}}
    
    CHECK_NAME -->|"No"| RETURN1["return (skip)"]
    CHECK_NAME -->|"Yes"| OPEN_ZIP["zipfile.ZipFile(args.file)"]
    
    OPEN_ZIP --> BAD_ZIP{{"BadZipfile<br/>exception?"}}
    BAD_ZIP -->|"Yes"| RETURN2["return (skip)"]
    BAD_ZIP -->|"No"| ITERATE["Iterate archive.namelist()"]
    
    ITERATE --> FNAME_CHECK{{"fname set?"}}
    FNAME_CHECK -->|"No (by extension)"| EXT_MATCH["Match 'Noriben*' + extension"]
    FNAME_CHECK -->|"Yes (specific file)"| EXACT_MATCH["Match fn == fname"]
    
    EXT_MATCH --> FOUND1{{"Match found?"}}
    EXACT_MATCH --> FOUND1
    FOUND1 -->|"No"| RETURN3["return 1 (not found)"]
    FOUND1 -->|"Yes"| OPEN_FILE["archive.open(fn, 'r')"]
    
    OPEN_FILE --> READLINES["contents = txt.readlines()"]
    READLINES --> SEARCH["Search through<br/>contents"]
    
    SEARCH --> PROCESS[["Process lines<br/>(see Search Operations)"]]
    
    style ENTRY fill:#e1f5ff
    style CHECK_NAME fill:#fff4e1
    style BAD_ZIP fill:#fff4e1
    style FNAME_CHECK fill:#fff4e1
    style FOUND1 fill:#fff4e1
```

**Diagram: Archive Processing Pipeline**

### Archive Name Extraction

The script extracts a human-readable archive identifier from the file path to provide context in search results:

```
Input path:  /path/to/reports/sample_folder/malware_NoribenReport.zip
Extraction:  args.file.split(os.sep)[-2]  →  "sample_folder"
             args.file.split(os.sep)[-1].split('_Noriben')[0]  →  "malware"
Output:      "sample_folder/malware"
```

This naming scheme appears in output lines as: `sample_folder/malware: <matched line>`

**Sources:** [NoribenRead.py:10-43]()

---

## File Type Resolution

### Report Type Selection Logic

The `--log` parameter supports three modes:

1. **Extension-based (txt)**: Searches for any file matching pattern `Noriben*.txt`
2. **Extension-based (csv)**: Searches for any file matching pattern `Noriben*.csv`
3. **Filename-based**: Searches for exact filename match (e.g., `Noriben_20231015_143022_timeline.csv`)

```mermaid
flowchart LR
    INPUT["args.log parameter"] --> CHECK{{"Value in<br/>('txt', 'csv')?"}}
    
    CHECK -->|"Yes"| EXT_MODE["Extension Mode:<br/>fname = ''"]
    CHECK -->|"No"| FILE_MODE["Filename Mode:<br/>fname = args.log"]
    
    EXT_MODE --> SEARCH_EXT["Search for files:<br/>startswith('Noriben')<br/>endswith(args.log)"]
    FILE_MODE --> SEARCH_FILE["Search for file:<br/>fn == fname"]
    
    SEARCH_EXT --> FIRST["Use first match<br/>(break after first)"]
    SEARCH_FILE --> EXACT["Use exact match"]
    
    style INPUT fill:#e1f5ff
    style CHECK fill:#fff4e1
```

**Diagram: File Type Resolution Strategy**

The extension-based approach is more flexible, automatically finding the report file regardless of its timestamp suffix. The filename-based approach provides precision when multiple reports exist in a single archive or when analyzing specific output files.

**Sources:** [NoribenRead.py:8-40]()

---

## Search Operations

### Pattern Matching Implementation

The search functionality processes each line of the extracted report content with configurable matching behavior:

```mermaid
flowchart TD
    READLINES["contents = txt.readlines()"] --> ITERATE["for line in contents"]
    ITERATE --> DECODE["Decode line<br/>handle UnicodeDecodeError"]
    
    DECODE --> SEARCH_CHECK{{"args.search<br/>provided?"}}
    SEARCH_CHECK -->|"No"| PRINT_ALL["print(line)"]
    
    SEARCH_CHECK -->|"Yes"| CASE_CHECK{{"args.insensitive?"}}
    CASE_CHECK -->|"Yes"| LOWER["Compare:<br/>args.search.lower()<br/>in line.lower()"]
    CASE_CHECK -->|"No"| EXACT["Compare:<br/>args.search in line"]
    
    LOWER --> MATCH1{{"Match found?"}}
    EXACT --> MATCH1
    
    MATCH1 -->|"No"| NEXT["Continue to<br/>next line"]
    MATCH1 -->|"Yes"| SET_FLAG["resultsFound = True"]
    
    SET_FLAG --> HIDE_CHECK{{"args.hide?"}}
    HIDE_CHECK -->|"Yes"| PRINT_SIMPLE["print(line)"]
    HIDE_CHECK -->|"No"| PRINT_PREFIX["print(archive_name:<br/>line.strip())"]
    
    PRINT_ALL --> NEXT
    PRINT_SIMPLE --> NEXT
    PRINT_PREFIX --> NEXT
    NEXT --> MORE{{"More lines?"}}
    MORE -->|"Yes"| ITERATE
    MORE -->|"No"| DONE[["Return"]]
    
    style SEARCH_CHECK fill:#fff4e1
    style CASE_CHECK fill:#fff4e1
    style MATCH1 fill:#fff4e1
    style HIDE_CHECK fill:#fff4e1
```

**Diagram: Line-by-Line Search Processing**

### Search Modes

| Mode | Condition | Behavior |
|------|-----------|----------|
| **Display All** | No `--search` provided | Print every line in the report |
| **Case-Sensitive** | `--search` provided, no `--insensitive` | Exact substring match |
| **Case-Insensitive** | `--search` + `--insensitive` | Lowercase comparison match |

### Output Formatting

The `--hide` flag controls output verbosity:

- **Without `--hide`**: `sample_folder/malware: RegSetValue HKLM\Software\Malware\Config`
- **With `--hide`**: `RegSetValue HKLM\Software\Malware\Config`

The hide mode is useful when:
- Piping output to another tool that doesn't need archive context
- Searching a single archive where context is obvious
- Creating clean IOC lists

**Sources:** [NoribenRead.py:44-71]()

---

## Batch Processing

### Directory Traversal Strategy

When using `--dir` mode, the tool implements flexible directory traversal:

```mermaid
flowchart TD
    DIR_MODE["--dir specified"] --> GLOB["glob.iglob(args.dir)"]
    GLOB --> WALK_START["for result in glob results"]
    WALK_START --> WALK["os.walk(result)"]
    
    WALK --> ITERATE_ROOT["for (root, subdirs, filenames)"]
    ITERATE_ROOT --> FILE_LOOP["for fname in filenames"]
    FILE_LOOP --> APPEND["files.append(<br/>os.path.join(root, fname))"]
    
    APPEND --> MORE_FILES{{"More filenames?"}}
    MORE_FILES -->|"Yes"| FILE_LOOP
    MORE_FILES -->|"No"| RECURSIVE{{"args.recursive?"}}
    
    RECURSIVE -->|"No"| BREAK["break<br/>(stop after first level)"]
    RECURSIVE -->|"Yes"| CONTINUE["Continue to subdirs"]
    
    BREAK --> PROCESS_LIST
    CONTINUE --> MORE_ROOTS{{"More directories?"}}
    MORE_ROOTS -->|"Yes"| ITERATE_ROOT
    MORE_ROOTS -->|"No"| PROCESS_LIST["Process collected files"]
    
    PROCESS_LIST --> PROCESS_LOOP["for file in files:<br/>args.file = file<br/>search_archive(args)"]
    
    style DIR_MODE fill:#e1f5ff
    style RECURSIVE fill:#fff4e1
```

**Diagram: Directory Traversal and File Collection**

The recursive mode enables deep scanning of nested directory structures, which is common when organizing malware samples by family, campaign, or date:

```
reports/
├── 2023-10/
│   ├── sample1_NoribenReport.zip    ← Processed
│   └── sample2_NoribenReport.zip    ← Processed
└── 2023-11/
    ├── banking/
    │   ├── sample3_NoribenReport.zip  ← Processed (if --recursive)
    │   └── sample4_NoribenReport.zip  ← Processed (if --recursive)
    └── ransomware/
        └── sample5_NoribenReport.zip  ← Processed (if --recursive)
```

**Sources:** [NoribenRead.py:95-106]()

---

## Error Handling

### Exception Management

The script implements defensive error handling for common failure scenarios:

| Exception | Location | Behavior | Impact |
|-----------|----------|----------|--------|
| `IndexError` | Archive name extraction | Print error message, `sys.exit(1)` | Terminates entire operation |
| `zipfile.BadZipfile` | ZIP file opening | Silent return | Skips file, continues processing |
| `UnicodeDecodeError` | Line decoding | Pass (ignore line) | Skips problematic line, continues |

### Archive Validation

The script performs two validation checks before processing:

1. **Filename validation** [NoribenRead.py:21-22](): Ensures `'_NoribenReport.zip'` appears in filename
2. **ZIP integrity validation** [NoribenRead.py:24-27](): Attempts to open as valid ZIP archive

These checks prevent processing non-Noriben files and corrupted archives, which could occur when scanning a directory containing mixed file types.

**Sources:** [NoribenRead.py:15-50]()

---

## Integration with Noriben Ecosystem

### Position in Analysis Workflow

```mermaid
flowchart LR
    subgraph "Sample Analysis"
        SAMPLE["Malware Sample"] --> SANDBOX["NoribenSandbox.py"]
        SANDBOX --> VM["VM Analysis"]
        VM --> NORIBEN["Noriben.py"]
    end
    
    subgraph "Report Generation"
        NORIBEN --> TXT["TXT Report"]
        NORIBEN --> CSV["CSV Report"]
        NORIBEN --> TIMELINE["Timeline CSV"]
        NORIBEN --> PML["PML Log"]
        
        TXT --> ZIP["_NoribenReport.zip"]
        CSV --> ZIP
        TIMELINE --> ZIP
        PML --> ZIP
    end
    
    subgraph "Report Storage"
        ZIP --> HOST["Host Filesystem"]
        HOST --> DIR["Report Directory"]
    end
    
    subgraph "Batch Analysis"
        DIR --> NORIBENREAD["NoribenRead.py"]
        NORIBENREAD --> SEARCH["Search Results"]
    end
    
    style NORIBENREAD fill:#e1f5ff
    style ZIP fill:#ffe1e1
```

**Diagram: NoribenRead.py in Analysis Pipeline**

### Common Usage Patterns

#### 1. Search for Specific Registry Key

```bash
python NoribenRead.py --dir /reports/malware_campaign --log txt \
    --search "HKLM\\Software\\Microsoft\\Windows\\CurrentVersion\\Run" \
    --insensitive --recursive
```

Finds all samples that modify a common persistence registry location.

#### 2. Extract Network Indicators

```bash
python NoribenRead.py --dir /reports/2023-11 --log csv \
    --search "UDP Send" --hide > network_iocs.txt
```

Extracts network activity lines without archive context for IOC list generation.

#### 3. Find Command-Line Patterns

```bash
python NoribenRead.py --file sample_NoribenReport.zip --log txt \
    --search "cmd.exe" --insensitive
```

Identifies command execution patterns in a single analysis report.

#### 4. Timeline Analysis Across Samples

```bash
python NoribenRead.py --dir /reports/banking_malware \
    --log "Noriben_timeline.csv" --recursive
```

Displays all timeline events from multiple samples (no search filter).

**Sources:** [NoribenRead.py:1-112]()

---

## Implementation Details

### Data Structures and State

| Variable | Type | Scope | Purpose |
|----------|------|-------|---------|
| `exts` | Tuple | Global | Valid extension identifiers: `('txt', 'csv')` |
| `fname` | String | Function | Specific filename to search, or empty for extension mode |
| `archive_name` | String | Function | Human-readable archive identifier for output |
| `contents` | List | Function | Decoded lines from extracted report file |
| `files` | List | Function | Collected file paths in directory mode |
| `resultsFound` | Boolean | Function | Tracks if any search matches occurred (currently unused) |

### File Path Handling

The script uses `os.sep` for cross-platform compatibility when parsing file paths. This ensures correct operation on Windows (`\`), Linux/macOS (`/`) systems:

```python
# Windows: C:\reports\folder\sample_NoribenReport.zip
# Linux:   /home/user/reports/folder/sample_NoribenReport.zip
args.file.split(os.sep)[-2]  # Returns "folder" on both platforms
```

### ZIP Archive Handling

The script uses Python's `zipfile` module in read-only mode (`'r'`), opening files directly from the compressed archive without extraction. This provides:
- **Performance**: No disk I/O for temporary extraction
- **Security**: No risk of executing malicious content
- **Efficiency**: Process hundreds of archives without filling disk space

**Sources:** [NoribenRead.py:1-112]()

---

## Limitations and Considerations

### Current Limitations

1. **Unicode Handling**: Unicode decode errors are silently ignored, potentially missing some lines in reports with unusual encodings [NoribenRead.py:47-50]()

2. **Archive Name Extraction**: The extraction logic assumes a specific path structure and may fail or produce unexpected results with non-standard paths [NoribenRead.py:16-19]()

3. **Single Report Per Search**: Only the first matching file in extension mode is processed, even if multiple files match the pattern [NoribenRead.py:30-40]()

4. **Unused State Tracking**: The `resultsFound` variable is tracked but never used for output or return values [NoribenRead.py:45,69-70]()

### Best Practices

- **Organize archives hierarchically** to leverage recursive search effectively
- **Use consistent naming** for report archives to ensure proper archive name extraction
- **Specify exact filenames** when searching timeline CSV files to avoid ambiguity
- **Pipe output** to text processing tools (grep, awk, sed) for complex filtering
- **Use `--hide` mode** when generating machine-readable IOC lists

**Sources:** [NoribenRead.py:1-112]()

---

## Function Reference

### `search_archive(args)`

Processes a single Noriben report archive and searches for specified patterns.

**Parameters:**
- `args` (argparse.Namespace): Parsed command-line arguments

**Returns:**
- `1`: File not found in archive
- `None`: Archive processed successfully or skipped

**Behavior:**
1. Determines target filename from `args.log`
2. Extracts archive name from `args.file` path
3. Opens ZIP archive with error handling
4. Searches for matching file in archive namespace
5. Reads and searches file contents line by line
6. Prints matching lines with optional archive context

**Sources:** [NoribenRead.py:10-72]()

### `main()`

Entry point that parses arguments and orchestrates single-file or directory processing.

**Behavior:**
1. Initializes argument parser with all CLI options
2. Validates that either `--file` or `--dir` is provided
3. Single-file mode: Calls `search_archive()` once and exits
4. Directory mode: Collects all files (with optional recursion) and processes each

**Sources:** [NoribenRead.py:75-107]()

---

## Related Pages

- [Report Formats](#6.1): Details on TXT, CSV, and Timeline file structures
- [Report Archives](#6.2): Structure of `_NoribenReport.zip` files
- [NoribenSandbox.py](#5.1): Automation script that generates report archives
- [Interpreting Results](#6.3): Guide to analyzing Noriben output data

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Noriben.py](Noriben.py)
- [NoribenSandbox.py](NoribenSandbox.py)

</details>



This section covers advanced usage patterns, optimization techniques, and power-user features that extend beyond basic malware analysis workflows. These capabilities enable analysts to process samples at scale, customize analysis behavior, reduce false positives through refined filtering, and efficiently re-analyze previously captured data.

For basic usage patterns, see [Quick Start - Manual Analysis](#2.2) and [Quick Start - Automated Sandbox](#2.3). For detailed configuration reference, see [Configuration System](#4).

---

## Overview of Advanced Capabilities

Noriben provides several advanced features for analysts who need more control over the analysis process or need to handle large-scale malware processing:

| Feature | Primary Use Case | Key Files |
|---------|-----------------|-----------|
| **Batch Processing** | Analyzing multiple samples automatically with minimal intervention | [NoribenSandbox.py:611-764]() |
| **Custom Filtering** | Reducing false positives by tailoring approvelists to specific environments | [Noriben.py:225-271](), [Noriben.config]() |
| **Path Generalization** | Creating portable IOCs that work across different system configurations | [Noriben.py:356-412]() |
| **Log Re-analysis** | Re-processing existing PML/CSV files with updated filters or integrations | [Noriben.py:1298-1355]() |
| **Dynamic Script Updates** | Updating analysis scripts in the guest VM without recreating snapshots | [NoribenSandbox.py:268-333]() |
| **Post-Execution Automation** | Collecting additional artifacts or running cleanup commands | [NoribenSandbox.py:472-533]() |

---

## Batch Processing Architecture

The `NoribenSandbox.py` automation layer supports analyzing entire directories of malware samples through its `--dir` and `--recursive` options. This enables unattended processing of sample collections.

### Batch Processing Workflow

```mermaid
flowchart TD
    START[["--dir specified"]] --> GLOB["glob.iglob(args.dir)"]
    GLOB --> WALK["os.walk() directory tree"]
    WALK --> FILTER{{"Apply --ignore filters"}}
    
    FILTER -->|"Skip ignored files"| WALK
    FILTER -->|"Accept file"| MAGIC["get_magic() analysis"]
    
    MAGIC --> CHECKTYPE{{"PE32 EXE?<br/>(not DLL)"}}
    CHECKTYPE -->|"No"| SKIP1["Skip file"]
    CHECKTYPE -->|"Yes"| CHECKSKIP{{"--skip flag set?"}}
    
    CHECKSKIP -->|"Yes"| EXISTS{{"*_NoribenReport.zip<br/>exists?"}}
    EXISTS -->|"Yes"| SKIP2["Skip already processed"]
    EXISTS -->|"No"| EXECUTE
    
    CHECKSKIP -->|"No"| EXECUTE["run_file()"]
    
    EXECUTE --> CHECKERR{{"error_count >=<br/>error_tolerance?"}}
    CHECKERR -->|"Yes"| ABORT["Exit with code 100"]
    CHECKERR -->|"No"| NEXT{{"More files?"}}
    
    NEXT -->|"Yes"| WALK
    NEXT -->|"No"| COMPLETE["Report total execution time"]
    
    SKIP1 --> NEXT
    SKIP2 --> NEXT
    
    style EXECUTE fill:#f9f9f9
    style ABORT fill:#f9f9f9
    style COMPLETE fill:#f9f9f9
```

**Sources:** [NoribenSandbox.py:713-764]()

### Key Command-Line Options for Batch Processing

The following flags control batch processing behavior:

**`--dir <directory>`** - Specifies the directory containing malware samples to process. Without `--recursive`, only processes files in the specified directory.

**`--recursive`** - When combined with `--dir`, recursively processes all subdirectories. The walk operation at [NoribenSandbox.py:723-738]() will traverse the entire directory tree unless this flag is omitted.

**`--skip`** - Checks for existing `*_NoribenReport.zip` files and skips samples that have already been processed. Implemented at [NoribenSandbox.py:746-748](). Useful for resuming interrupted batch runs.

**`--ignore <terms>`** - Comma-delimited list of terms to exclude files/folders from processing. For example, `--ignore benign,test,sample` will skip any file or folder containing these strings (case-insensitive). Logic at [NoribenSandbox.py:728-733]().

**Error Tolerance:** The `error_tolerance` configuration value in `Noriben.config` determines how many errors can occur before batch processing aborts. Checked at [NoribenSandbox.py:742-744]().

**Sources:** [NoribenSandbox.py:599-628](), [NoribenSandbox.py:742-764]()

---

## Advanced Filtering Techniques

Noriben implements a six-tier approvelist system to filter benign system activity. Understanding and customizing these filters is critical for reducing analyst workload in specific environments.

### Approvelist Architecture

```mermaid
graph TB
    subgraph "Filter Configuration"
        CONFIG["Noriben.config<br/>[Filters] section"]
        GLOBAL["global_approvelist"]
        REG["reg_approvelist"]
        FILE["file_approvelist"]
        CMD["cmd_approvelist"]
        NET["net_approvelist"]
        HASH["hash_approvelist"]
    end
    
    subgraph "Runtime Filter Application"
        PARSE["parse_csv()<br/>Main parsing loop"]
        PROC_EVENT["Process Event"]
        FILE_EVENT["File Event"]
        REG_EVENT["Registry Event"]
        NET_EVENT["Network Event"]
    end
    
    subgraph "Filtering Functions"
        APPROVE["approvelist_scan()<br/>line 750-771"]
        REGEX["re.search()<br/>Regex matching"]
    end
    
    CONFIG --> GLOBAL
    CONFIG --> REG
    CONFIG --> FILE
    CONFIG --> CMD
    CONFIG --> NET
    CONFIG --> HASH
    
    PARSE --> PROC_EVENT
    PARSE --> FILE_EVENT
    PARSE --> REG_EVENT
    PARSE --> NET_EVENT
    
    PROC_EVENT --> APPROVE
    FILE_EVENT --> APPROVE
    REG_EVENT --> APPROVE
    NET_EVENT --> APPROVE
    
    GLOBAL --> APPROVE
    REG --> APPROVE
    FILE --> APPROVE
    CMD --> APPROVE
    NET --> APPROVE
    HASH --> APPROVE
    
    APPROVE --> REGEX
    REGEX -->|"Match found"| DROP["Drop event"]
    REGEX -->|"No match"| INCLUDE["Include in report"]
    
    style APPROVE fill:#f9f9f9
    style PARSE fill:#f9f9f9
```

**Sources:** [Noriben.py:225-271](), [Noriben.py:750-771]()

### Approvelist Types and Application

Each approvelist type applies to specific event categories during CSV parsing:

| Approvelist | Applied To | Configuration Lines | Usage Example |
|-------------|-----------|-------------------|---------------|
| `global_approvelist` | All events | [Noriben.py:253]() | System processes: `explorer.exe`, `svchost.exe` |
| `cmd_approvelist` | Process Create events | [Noriben.py:256]() | Benign command patterns: `WerFault.exe` |
| `file_approvelist` | File operations | [Noriben.py:255]() | Temporary directories: `C:\\Windows\\Temp` |
| `reg_approvelist` | Registry operations | [Noriben.py:254]() | System keys: `HKLM\\SOFTWARE\\Microsoft\\Windows NT` |
| `net_approvelist` | Network operations | [Noriben.py:257]() | Microsoft domains: `microsoft.com`, `windowsupdate.com` |
| `hash_approvelist` | File hashes | [Noriben.py:258]() | Known-good file hashes (SHA256/SHA1/MD5) |

The `approvelist_scan()` function at [Noriben.py:750-771]() performs regex matching against event data. Each entry in an approvelist is treated as a regular expression pattern, allowing for flexible matching:

```python
# Example approvelist patterns (from Noriben.config)
global_approvelist = [
    'procmon\.exe',           # Literal match
    'C:\\\\Windows\\\\System32\\\\.*',  # Wildcard match
    '.*\.mui$'                # Extension match
]
```

**Critical:** The procmon executable itself is automatically added to `global_approvelist` at [Noriben.py:261-262]() to prevent recursive logging.

**Sources:** [Noriben.py:253-262](), [Noriben.py:750-771](), [Noriben.config:Filters]()

### Strategy: Environment-Specific Filters

To create custom filters for a specific analysis environment:

1. **Baseline the environment:** Run Noriben without a malware sample (`--timeout 60` with no `--cmd`) to capture normal system activity
2. **Identify noise patterns:** Review the resulting report for repetitive, benign activity
3. **Create regex patterns:** Add patterns to the appropriate approvelist in `Noriben.config`
4. **Re-analyze:** Use `--csv` to re-process the baseline capture with new filters
5. **Iterate:** Repeat until the baseline report is minimal

This is covered in depth in [Custom Filtering Strategies](#8.2).

**Sources:** [Noriben.py:1333-1355]()

---

## Path Generalization System

The `generalize_paths` feature replaces absolute Windows paths with environment variable representations, making IOCs portable across different system configurations and languages.

### Generalization Function Flow

```mermaid
flowchart LR
    subgraph Initialization
        INIT["generalize_vars_init()<br/>line 356-394"]
        ENVLIST["envvar_list<br/>11 environment variables"]
        EXPAND["os.path.expandvars()<br/>Resolve actual paths"]
        PATHLIST["path_general_list<br/>Global mapping"]
    end
    
    subgraph "Event Processing"
        FIELD["CSV field value"]
        GENERAL["generalize_var()<br/>line 397-412"]
        REGEX["re.sub() replacement"]
        OUTPUT["Generalized output"]
    end
    
    INIT --> ENVLIST
    ENVLIST --> EXPAND
    EXPAND --> PATHLIST
    
    FIELD --> GENERAL
    PATHLIST --> GENERAL
    GENERAL --> REGEX
    REGEX --> OUTPUT
    
    style GENERAL fill:#f9f9f9
    style INIT fill:#f9f9f9
```

**Sources:** [Noriben.py:356-412]()

### Environment Variable Mapping

The system resolves and maps the following Windows environment variables:

| Environment Variable | Typical Resolution | Usage |
|---------------------|-------------------|-------|
| `%UserProfile%` | `C:\Users\analyst` | User home directory |
| `%AppData%` | `C:\Users\analyst\AppData\Roaming` | Application data |
| `%LocalAppData%` | `C:\Users\analyst\AppData\Local` | Local application data |
| `%Temp%` | `C:\Users\analyst\AppData\Local\Temp` | Temporary files |
| `%ProgramFiles%` | `C:\Program Files` | 64-bit programs |
| `%ProgramFiles(x86)%` | `C:\Program Files (x86)` | 32-bit programs on 64-bit Windows |
| `%WinDir%` | `C:\Windows` | Windows directory |
| `%ProgramData%` | `C:\ProgramData` | Shared application data |
| `%Public%` | `C:\Users\Public` | Public user directory |
| `%CommonProgramFiles%` | `C:\Program Files\Common Files` | Common program files |
| `%AllUsersProfile%` | `C:\ProgramData` | All users profile |

**Special Case:** On 64-bit systems, `%ProgramFiles%` is resolved from `%ProgramW6432%` at [Noriben.py:385-386]() to ensure correct path mapping regardless of process bitness.

### Example Transformation

Without generalization:
```
[CreateFile] malware.exe:1234 > C:\Users\analyst\AppData\Local\Temp\evil.dll
```

With generalization enabled (`generalize_paths = True`):
```
[CreateFile] malware.exe:1234 > %LocalAppData%\Temp\evil.dll
```

This transformation occurs during CSV parsing at multiple points:
- Process command lines: [Noriben.py:890-891]()
- File paths: [Noriben.py:907-908, 925-926, 937-938, 950-951, 963-964]()

**Configuration:** Set `generalize_paths = True` in the `[Noriben]` section of `Noriben.config` to enable this feature globally. The initialization occurs at [Noriben.py:1218-1219]() when this option is set.

**Sources:** [Noriben.py:356-412](), [Noriben.py:1218-1219](), [Noriben.config:generalize_paths]()

---

## Re-analyzing Previously Captured Data

Noriben supports re-processing existing log files without re-executing malware. This is valuable when filters need refinement, new YARA rules become available, or VirusTotal integration is added post-capture.

### Re-analysis Architecture

```mermaid
flowchart TD
    subgraph "Input Options"
        PML_FLAG["--pml <file.pml>"]
        CSV_FLAG["--csv <file.csv>"]
    end
    
    subgraph "PML Re-analysis Path"
        PML_CHECK{"file_exists()"}
        CONVERT["process_pml_to_csv()<br/>line 774-803"]
        CSV_CREATE["Generate new CSV"]
    end
    
    subgraph "CSV Processing Path"
        CSV_CHECK{"file_exists()"}
        PARSE["parse_csv()<br/>line 850-1153"]
        APPLY["Apply current filters"]
        ENRICH["Apply YARA/VT if configured"]
    end
    
    subgraph "Output Generation"
        REPORT["Generate TXT report"]
        TIMELINE["Generate timeline CSV"]
        OPEN["open_file_with_assoc()"]
    end
    
    PML_FLAG --> PML_CHECK
    PML_CHECK -->|"Exists"| CONVERT
    PML_CHECK -->|"Missing"| ERROR1["Exit code 1"]
    CONVERT --> CSV_CREATE
    CSV_CREATE --> PARSE
    
    CSV_FLAG --> CSV_CHECK
    CSV_CHECK -->|"Exists"| PARSE
    CSV_CHECK -->|"Missing"| ERROR2["Exit code 10"]
    
    PARSE --> APPLY
    APPLY --> ENRICH
    ENRICH --> REPORT
    REPORT --> TIMELINE
    TIMELINE --> OPEN
    
    style PARSE fill:#f9f9f9
    style CONVERT fill:#f9f9f9
```

**Sources:** [Noriben.py:1298-1355]()

### PML Re-analysis

Process Monitor's native PML (Process Monitor Log) format is binary and must be converted to CSV before analysis. The `--pml` flag triggers this workflow:

```bash
python Noriben.py --pml "C:\logs\Noriben_01_Jan_24__10_30_000000.pml"
```

**Workflow:**
1. Validate PML file exists at [Noriben.py:1299]()
2. Determine output directory from PML location at [Noriben.py:1302]() (or use `--output` override)
3. Construct output filenames from PML basename at [Noriben.py:1303-1307]()
4. Convert PML to CSV using `process_pml_to_csv()` at [Noriben.py:1309]()
5. Parse CSV with current configuration at [Noriben.py:1314]()
6. Generate reports and timeline at [Noriben.py:1316-1323]()

**Conversion Details:** The PML-to-CSV conversion at [Noriben.py:774-803]() invokes Procmon's command-line interface:
```
procmon.exe /OpenLog "file.pml" /SaveApplyFilter /saveas "file.csv" [/LoadConfig "filter.pmc"]
```

The PMC filter file is applied during conversion if `use_pmc` is enabled and the filter file exists.

**Sources:** [Noriben.py:1298-1330](), [Noriben.py:774-803]()

### CSV Re-analysis

Re-analyzing CSV files is faster than PML re-analysis because conversion is skipped. This is ideal for iterating on filter configurations:

```bash
python Noriben.py --csv "C:\logs\Noriben_01_Jan_24__10_30_000000.csv"
```

**Workflow:**
1. Validate CSV file exists at [Noriben.py:1334]()
2. Determine output directory from CSV location at [Noriben.py:1337]()
3. Construct output filenames from CSV basename at [Noriben.py:1338-1341]()
4. Parse CSV with current configuration at [Noriben.py:1343]()
5. Generate reports and timeline at [Noriben.py:1345-1349]()

**Use Cases for Re-analysis:**
- **Filter refinement:** Add new patterns to approvelists in `Noriben.config`, then re-run to see impact
- **YARA rule updates:** Add `--yara <folder>` to scan files against new rules without re-executing malware
- **VirusTotal integration:** Enable VT API key in config to query hashes from existing logs
- **Hash whitelisting:** Add known-good hashes with `--hash <file>` to filter false positives
- **Output format changes:** Modify report structure by changing `generalize_paths` or `hash_type` settings

**Performance Note:** CSV re-analysis at [Noriben.py:1343]() processes the entire CSV line-by-line using `csv.DictReader` at [Noriben.py:874-875](). Large CSV files (>100MB) may take several minutes to process, especially with VirusTotal integration enabled due to API rate limiting.

**Sources:** [Noriben.py:1333-1355](), [Noriben.py:850-1153]()

---

## Dynamic Script Updates

The `--update` flag in `NoribenSandbox.py` automatically copies the latest version of `Noriben.py`, `Noriben.config`, and `virustotal.api` from the host to the guest VM before analysis. This eliminates the need to recreate VM snapshots when scripts are updated.

### Update Mechanism

```mermaid
flowchart TD
    UPDATE_FLAG["--update flag specified"]
    
    subgraph "Host Path Resolution"
        HOST_CONFIG{"config['host_noriben_path']<br/>specified?"}
        USE_CONFIG["Use configured path"]
        USE_SCRIPT["Use sys.argv[0] directory"]
        HOST_DIR["Resolve absolute path"]
    end
    
    subgraph "File Transfer Operations"
        SCRIPT_CHECK{"Noriben.py<br/>exists?"}
        CONFIG_CHECK{"Noriben.config<br/>exists?"}
        VT_CHECK{"virustotal.api<br/>exists?"}
        
        COPY_SCRIPT["copyFileFromHostToGuest<br/>Noriben.py"]
        COPY_CONFIG["copyFileFromHostToGuest<br/>Noriben.config"]
        COPY_VT["copyFileFromHostToGuest<br/>virustotal.api"]
    end
    
    UPDATE_FLAG --> HOST_CONFIG
    HOST_CONFIG -->|"Yes"| USE_CONFIG
    HOST_CONFIG -->|"No"| USE_SCRIPT
    USE_CONFIG --> HOST_DIR
    USE_SCRIPT --> HOST_DIR
    
    HOST_DIR --> SCRIPT_CHECK
    SCRIPT_CHECK -->|"Yes"| COPY_SCRIPT
    SCRIPT_CHECK -->|"No"| ERROR["Error and continue"]
    
    COPY_SCRIPT --> CONFIG_CHECK
    CONFIG_CHECK -->|"Yes"| COPY_CONFIG
    CONFIG_CHECK -->|"No"| WARN1["Warn and continue"]
    
    COPY_CONFIG --> VT_CHECK
    COPY_VT --> CONTINUE["Continue analysis"]
    VT_CHECK -->|"Yes"| COPY_VT
    VT_CHECK -->|"No"| CONTINUE
    WARN1 --> VT_CHECK
    
    style COPY_SCRIPT fill:#f9f9f9
    style COPY_CONFIG fill:#f9f9f9
    style COPY_VT fill:#f9f9f9
```

**Sources:** [NoribenSandbox.py:268-333]()

### Implementation Details

**Host Path Determination:** At [NoribenSandbox.py:269-273](), the script determines the source directory:
- If `host_noriben_path` is configured in `Noriben.config`, use that path
- Otherwise, use the directory containing `NoribenSandbox.py` itself

**File Transfer Commands:**

For **VMware** hypervisor (lines [NoribenSandbox.py:280-283](), [300-303](), [318-321]()):
```bash
vmrun -gu <user> -gp <pass> copyFileFromHostToGuest <vmx> "host_file" "guest_file"
```

For **VirtualBox** hypervisor (lines [NoribenSandbox.py:284-288](), [304-308](), [322-326]()):
```bash
VBoxManage guestcontrol <uuid> copyto --username <user> --password <pass> "host_file" "guest_file"
```

**Error Handling:**
- Missing `Noriben.py`: Error printed at [NoribenSandbox.py:294-296](), execution continues (may fail later)
- Missing `Noriben.config`: Warning printed at [NoribenSandbox.py:314](), not critical
- Missing `virustotal.api`: Silently skipped at [NoribenSandbox.py:331-333](), expected in most cases

**Guest Paths:** Constructed using the `guest_noriben_path` configuration value, formatted with `vm_user`:
- `guest_noriben_path_script`: `{guest_noriben_path}\Noriben.py` (line [NoribenSandbox.py:196]())
- `guest_noriben_path_config`: `{guest_noriben_path}\Noriben.config` (line [NoribenSandbox.py:197]())
- `guest_noriben_path_vt`: `{guest_noriben_path}\virustotal.api` (line [NoribenSandbox.py:198]())

**Typical Usage:**
```bash
python NoribenSandbox.py --update -f malware.exe
```

This ensures the guest VM has the latest analysis logic before detonation, without requiring snapshot maintenance.

**Sources:** [NoribenSandbox.py:268-333](), [NoribenSandbox.py:196-198]()

---

## Post-Execution Scripting

The `--post` flag allows execution of a custom script after malware analysis completes but before the VM is reverted. This enables collection of additional artifacts, execution of cleanup commands, or custom data processing.

### Post-Execution Script Format

Post-execution scripts are text files with one command per line. Four command types are supported:

| Command | Syntax | Purpose | Implementation |
|---------|--------|---------|---------------|
| `collect` | `collect <guest_path>` | Copy file to report archive | [NoribenSandbox.py:495-500]() |
| `exec` | `exec "<path>" "<args>"` | Execute command without waiting | [NoribenSandbox.py:511-530]() |
| `execwait` | `execwait "<path>" "<args>"` | Execute command and wait for completion | [NoribenSandbox.py:511-530]() |
| `sleep` | `sleep <seconds>` | Pause execution | [NoribenSandbox.py:502-509]() |

Lines starting with `#` are treated as comments and ignored (line [NoribenSandbox.py:492-493]()).

### Script Processing Flow

```mermaid
flowchart TD
    START["--post <script> specified"] --> OPEN["io.open() with UTF-8"]
    OPEN --> READLINE["Read line"]
    
    READLINE --> CHECKEMPTY{{"len(line) <= 1?"}}
    CHECKEMPTY -->|"Yes"| READLINE
    CHECKEMPTY -->|"No"| CHECKCOMMENT{{"Starts with #?"}}
    
    CHECKCOMMENT -->|"Yes"| READLINE
    CHECKCOMMENT -->|"No"| PARSECMD{{"Parse command type"}}
    
    PARSECMD -->|"collect"| COLLECT["copy_file_to_zip()"]
    PARSECMD -->|"sleep"| SLEEP["time.sleep()"]
    PARSECMD -->|"exec"| EXEC["execute() with -noWait"]
    PARSECMD -->|"execwait"| EXECWAIT["execute() blocking"]
    
    COLLECT --> MORE{{"More lines?"}}
    SLEEP --> MORE
    EXEC --> MORE
    EXECWAIT --> MORE
    
    MORE -->|"Yes"| READLINE
    MORE -->|"No"| COMPLETE["Continue to ZIP creation"]
    
    style COLLECT fill:#f9f9f9
    style EXEC fill:#f9f9f9
    style EXECWAIT fill:#f9f9f9
```

**Sources:** [NoribenSandbox.py:472-533]()

### Collect Command Implementation

The `collect` command copies a file from the guest VM's filesystem to the analysis report archive. Implementation at [NoribenSandbox.py:534-573]():

1. **Verify file exists** in guest using `fileExistsInGuest` (lines [549-556]())
2. **Copy to log folder** using `xcopy.exe` (lines [557-563]()) - required because some system files cannot be directly zipped
3. **Add to ZIP** using `guest_zip_path` (lines [565-572]())

**Example:**
```
collect C:\Windows\System32\drivers\etc\hosts
collect C:\Users\analyst\AppData\Roaming\malware_config.dat
```

### Exec Command Implementation

The `exec` and `execwait` commands execute arbitrary programs in the guest VM. The distinction is whether the script waits for completion:

**Command Parsing:** Uses `shlex.split()` at [NoribenSandbox.py:513]() to properly handle quoted arguments:
```
execwait "C:\Program Files\Tool\scanner.exe" "--scan C:\Users --output C:\scan.txt"
```

This parses to:
- `cmd_type`: "execwait"
- `cmd_path`: "C:\Program Files\Tool\scanner.exe"  
- `cmd_args`: "--scan C:\Users --output C:\scan.txt"

**VMware Execution:** Constructed at [NoribenSandbox.py:526]():
```bash
vmrun -gu <user> -gp <pass> runProgramInGuest <vmx> [-noWait] "<cmd_path>" "<cmd_args>"
```

The `-noWait` flag is added for `exec` commands but omitted for `execwait`.

**Example Script:**
```bash
# Post-execution script example
sleep 5
execwait "C:\Windows\System32\reg.exe" "export HKCU\Software\malware C:\logs\registry.reg"
collect C:\logs\registry.reg
exec "C:\Windows\System32\shutdown.exe" "/r /t 0"
```

**Sources:** [NoribenSandbox.py:472-533](), [NoribenSandbox.py:534-573]()

---

## Advanced Configuration Options

Several configuration values in `Noriben.config` enable advanced behaviors:

### Host-Level Configuration

| Parameter | Section | Purpose | Default |
|-----------|---------|---------|---------|
| `error_tolerance` | `[Noriben_host]` | Maximum errors before batch abort | 5 |
| `debug` | `[Noriben_host]` | Enable verbose logging | False |
| `host_noriben_path` | `[Noriben_host]` | Override default script location for `--update` | (empty) |
| `report_path_structure` | `[Noriben_host]` | Format string for report paths | `{0}\\{1}_NoribenReport.zip` |

### Guest-Level Configuration

| Parameter | Section | Purpose | Default |
|-----------|---------|---------|---------|
| `timeout_seconds` | `[Noriben]` | Default analysis duration | 300 |
| `generalize_paths` | `[Noriben]` | Enable environment variable substitution | True |
| `hash_type` | `[Noriben]` | Hash algorithm (MD5/SHA1/SHA256) | SHA256 |
| `debug` | `[Noriben]` | Enable guest debugging | False |
| `headless` | `[Noriben]` | Suppress GUI output | False |
| `output_folder` | `[Noriben]` | Default output directory | `C:\Noriben_Logs` |

### Integration Configuration

| Parameter | Section | Purpose | Usage |
|-----------|---------|---------|-------|
| `yara_folder` | `[Noriben]` | Path to YARA rules | Scan created files against signatures |
| `virustotal_api_key` | `[Noriben]` | VT API key | Query hash reputation |
| `virustotal_upload` | `[Noriben]` | Upload unknown files | Submit new samples to VT |

**Sources:** [Noriben.config](), [Noriben.py:225-271](), [NoribenSandbox.py:127-158]()

---

## Integration with External Tools

### YARA Signature Scanning

When `yara_folder` is configured, Noriben scans each created file against loaded YARA rules. Implementation spans [Noriben.py:560-640]():

**Rule Loading:** The `yara_import_rules()` function at [Noriben.py:580-612]() loads all `.yar` files from the specified folder, validates syntax with `yara_rule_check()` at [Noriben.py:560-577](), and compiles them into a `yara.Rules` object.

**File Scanning:** During CSV parsing, each `CreateFile` event triggers `yara_filescan()` at [Noriben.py:615-640]() if the file still exists on disk. Matches are appended to the file output line at [Noriben.py:905]().

**Output Format:**
```
[CreateFile] malware.exe:1234 > %Temp%\dropper.dll  [SHA256: abc123...]  [YARA: Win32.Trojan.Generic, Persistence.AutoRun]
```

### VirusTotal Integration

When `virustotal_api_key` is configured and `has_internet` is True, Noriben queries VirusTotal for file reputation. Implementation at [Noriben.py:434-557]():

**Hash Querying:** The `virustotal_query_hash()` function at [Noriben.py:460-557]() submits SHA256 hashes to VT's `/file/report` endpoint. 

**Rate Limiting:** HTTP 204 responses trigger 60-second sleeps at [Noriben.py:514-517]() to respect API limits.

**Automatic Upload:** If a hash is not found (response code 0), and `virustotal_upload` is enabled, `virustotal_upload_file()` at [Noriben.py:434-457]() submits the file to VT.

**Output Format:**
```
[CreateFile] malware.exe:1234 > %Temp%\payload.exe  [SHA256: def456...]  [VT: 45/68]
```

The `[VT: 45/68]` indicates 45 out of 68 AV engines flagged the file as malicious.

**Sources:** [Noriben.py:560-640](), [Noriben.py:434-557]()

---

## Staging and Non-Execution Modes

Two flags allow analysts to prepare the VM environment without executing malware:

**`--dontrun` (NoribenSandbox.py):** Executes Noriben in the guest, but does not execute the malware sample. The `--cmd` argument is omitted from the Noriben invocation at [NoribenSandbox.py:377-378](). Useful for:
- Testing Noriben configuration changes
- Collecting baseline system activity
- Verifying VM connectivity and file transfer

**`--dontrunanything` (NoribenSandbox.py):** Copies files to the guest VM and exits at [NoribenSandbox.py:337-339]() without running Noriben or malware. Useful for:
- Manual analysis preparation
- Troubleshooting VM configuration
- Setting up custom analysis environments

**Sources:** [NoribenSandbox.py:183-185](), [NoribenSandbox.py:337-339](), [NoribenSandbox.py:377-378]()

---

## Summary

This section introduced the advanced capabilities of Noriben that extend beyond basic single-sample analysis:

- **Batch Processing** enables unattended processing of malware collections with error tolerance and resume capability
- **Advanced Filtering** reduces false positives through six-tier approvelist customization with regex patterns  
- **Path Generalization** creates portable IOCs by substituting environment variables for absolute paths
- **Log Re-analysis** allows iterative refinement of filters and integration of new intelligence sources
- **Dynamic Updates** eliminate snapshot recreation by copying latest scripts before each run
- **Post-Execution Scripts** collect additional artifacts and perform cleanup operations

For detailed implementation guidance on each topic, see the subsections:
- [Batch Processing](#8.1)
- [Custom Filtering Strategies](#8.2)
- [Path Generalization](#8.3)
- [Re-analyzing Existing Logs](#8.4)

---

# Page: Batch Processing

# Batch Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NoribenSandbox.py](NoribenSandbox.py)

</details>



## Purpose and Scope

Batch Processing in Noriben enables efficient analysis of multiple malware samples by processing entire directories of files automatically. This feature is implemented in `NoribenSandbox.py` and handles file discovery, type detection, filtering, and sequential execution of samples through the VM-based sandbox.

This page covers directory mode operation, recursive processing, file filtering strategies, and error handling during bulk analysis. For information about analyzing individual samples, see [Quick Start - Automated Sandbox](#2.3). For re-processing existing logs without re-execution, see [Re-analyzing Existing Logs](#8.4).

**Sources:** [NoribenSandbox.py:1-768]()

---

## Overview

Batch processing allows analysts to submit an entire directory of malware samples for automated analysis rather than executing samples one at a time. The system automatically:

1. Discovers executable files within the specified directory
2. Filters files based on type (PE32 executables) and exclusion patterns
3. Skips previously analyzed samples (optional)
4. Executes each sample in sequence through the VM sandbox
5. Tracks errors and halts if tolerance threshold is exceeded
6. Measures total execution time for performance metrics

The batch processing workflow reuses the same VM lifecycle management as single-file execution but orchestrates multiple iterations with file discovery and filtering logic.

**Sources:** [NoribenSandbox.py:712-764]()

---

## Command-Line Options for Batch Processing

The following command-line arguments control batch processing behavior:

| Argument | Type | Description | Required |
|----------|------|-------------|----------|
| `--dir` | string | Directory path containing malware samples to analyze | Yes (for batch mode) |
| `--recursive` | flag | Process subdirectories recursively | No |
| `--skip` | flag | Skip files with existing `_NoribenReport.zip` outputs | No |
| `--ignore` | string | Comma-delimited keywords to exclude files/folders | No |
| `--magic` | string | Path to magic database file (required on Windows) | No |

These options work in combination with standard execution options like `--timeout`, `--debug`, `--update`, and VM configuration flags.

**Usage Examples:**

```bash
# Analyze all files in a directory
python NoribenSandbox.py --dir /path/to/samples

# Recursive analysis with skip logic
python NoribenSandbox.py --dir /path/to/samples --recursive --skip

# Filter out specific folders and files
python NoribenSandbox.py --dir /path/to/samples --ignore test,debug,sample

# Specify custom timeout for bulk analysis
python NoribenSandbox.py --dir /path/to/samples --timeout 120
```

**Sources:** [NoribenSandbox.py:599-627](), [NoribenSandbox.py:645-652]()

---

## File Discovery and Selection Process

### Discovery Workflow

The batch processing system uses a two-phase approach: first discovering all candidate files, then filtering them based on type and exclusion criteria before execution.

```mermaid
flowchart TD
    START["--dir argument provided"]
    DIRCHECK{"dir_exists(args.dir)?"}
    ERROR1["Exit: Directory not found"]
    GLOBWALK["glob.iglob(args.dir)<br/>os.walk(result)"]
    
    CHECKRECURSIVE{"--recursive flag?"}
    WALKALL["Process all subdirectories"]
    WALKONE["Process only root directory"]
    
    BUILDLIST["Build files[] list"]
    CHECKIGNORE{"--ignore keywords<br/>match file/folder?"}
    ADDFILE["files.append(os.path.join(root, fname))"]
    SKIPFILE["Skip file"]
    
    MAGICCHECK["get_magic(magic_handle, filename)"]
    TYPECHECK{"magic_result.startswith('PE32')<br/>AND 'DLL' not in magic_result?"}
    SKIPCHECK{"--skip AND<br/>_NoribenReport.zip exists?"}
    
    RUNFILE["run_file(args, magic_result, filename)"]
    SKIPEXEC["Skip: Already analyzed"]
    SKIPNONEXE["Skip: Not executable"]
    
    START --> DIRCHECK
    DIRCHECK -->|No| ERROR1
    DIRCHECK -->|Yes| GLOBWALK
    GLOBWALK --> CHECKRECURSIVE
    CHECKRECURSIVE -->|Yes| WALKALL
    CHECKRECURSIVE -->|No| WALKONE
    WALKALL --> BUILDLIST
    WALKONE --> BUILDLIST
    
    BUILDLIST --> CHECKIGNORE
    CHECKIGNORE -->|Match| SKIPFILE
    CHECKIGNORE -->|No match| ADDFILE
    ADDFILE --> MAGICCHECK
    
    MAGICCHECK --> TYPECHECK
    TYPECHECK -->|No| SKIPNONEXE
    TYPECHECK -->|Yes| SKIPCHECK
    SKIPCHECK -->|Yes| SKIPEXEC
    SKIPCHECK -->|No| RUNFILE
```

**File Discovery Process (Code Level)**

The discovery phase iterates through directories and builds a candidate list:

```mermaid
flowchart LR
    subgraph "Phase 1: Discovery"
        GLOB["glob.iglob(args.dir)"]
        WALK["os.walk(result)"]
        FILES["files = []"]
    end
    
    subgraph "Phase 2: Filtering"
        IGNORE["--ignore pattern matching"]
        MAGIC["get_magic(magic_handle, filename)"]
        PE32["Check: magic_result.startswith('PE32')"]
        DLL["Check: 'DLL' not in magic_result"]
    end
    
    subgraph "Phase 3: Execution"
        SKIP["Check: _NoribenReport.zip exists"]
        RUN["run_file(args, magic_result, filename)"]
    end
    
    GLOB --> WALK
    WALK --> FILES
    FILES --> IGNORE
    IGNORE --> MAGIC
    MAGIC --> PE32
    PE32 --> DLL
    DLL --> SKIP
    SKIP --> RUN
```

**Sources:** [NoribenSandbox.py:713-764]()

### File Type Detection with Magic

The system uses the `python-magic` library to identify executable files. Only PE32 executables (excluding DLLs) are automatically executed. The magic database must be available and properly configured.

**Magic Check Logic:**

1. Call `get_magic(magic_handle, filename)` for each candidate file [NoribenSandbox.py:751]()
2. Check if result starts with `'PE32'` [NoribenSandbox.py:752]()
3. Verify `'DLL'` is NOT in the result [NoribenSandbox.py:752]()
4. Skip non-matching files with informative message [NoribenSandbox.py:757]()

**Sources:** [NoribenSandbox.py:446-469](), [NoribenSandbox.py:751-758]()

---

## Filtering Mechanisms

### Ignore Pattern Filtering

The `--ignore` flag accepts comma-delimited keywords that are matched (case-insensitive) against both directory paths and filenames. Any match causes the file to be excluded from analysis.

**Implementation:**

```python
# Parse ignore keywords and compare against current file/folder
ignore = False
if args.ignore:
    for ignore_item in args.ignore.split(','):
        if (ignore_item.lower() in root.lower()) or (ignore_item.lower() in fname.lower()):
            ignore = True
```

**Example Usage:**

```bash
# Exclude any files/folders containing "test", "debug", or "backup"
python NoribenSandbox.py --dir /samples --ignore test,debug,backup
```

**Sources:** [NoribenSandbox.py:726-733]()

### Skip Previously Analyzed Files

When `--skip` is specified, the system checks for the existence of `filename_NoribenReport.zip` before processing. This prevents redundant analysis and allows resuming interrupted batch runs.

**Skip Logic:**

```python
if args.skip and file_exists(filename + '_NoribenReport.zip'):
    print('[!] Detonation already performed for file: {}'.format(filename))
    continue
```

The skip check occurs after magic filtering to avoid unnecessary file system operations on non-executables.

**Sources:** [NoribenSandbox.py:746-748]()

---

## Error Tolerance and Handling

### Error Counter Mechanism

The global `error_count` variable tracks the cumulative number of errors encountered during batch processing. This counter increments whenever a non-critical error occurs during VM operations, file transfers, or command execution.

**Error Count Increments:**

| Location | Trigger Condition |
|----------|-------------------|
| [NoribenSandbox.py:246]() | VM start failure |
| [NoribenSandbox.py:262]() | File copy to guest failure |
| [NoribenSandbox.py:295]() | Noriben.py update failure |
| [NoribenSandbox.py:356]() | Procmon filter deletion failure |
| [NoribenSandbox.py:388]() | Noriben execution failure |
| [NoribenSandbox.py:428]() | VM shutdown failure |
| [NoribenSandbox.py:436]() | VM suspend failure |
| [NoribenSandbox.py:554]() | Post-exec file collection failure |
| [NoribenSandbox.py:562]() | Post-exec file copy failure |
| [NoribenSandbox.py:571]() | Post-exec zip operation failure |

### Error Tolerance Threshold

The `error_tolerance` configuration parameter (set in `Noriben.config`) defines the maximum number of errors allowed before batch processing terminates. This prevents runaway executions when systematic issues exist.

**Threshold Check:**

```python
if error_count >= int(config['error_tolerance']):
    print('[!] Too many errors encountered in this run. Exiting.')
    sys.exit(100)
```

The check occurs at the beginning of each file's processing loop, ensuring timely termination before attempting to process additional samples.

**Sources:** [NoribenSandbox.py:742-744](), [NoribenSandbox.py:64](), [NoribenSandbox.py:547-573]()

---

## Execution Timing and Metrics

Batch processing includes built-in execution time tracking to help analysts assess performance and identify anomalies.

### Time Measurement Implementation

```mermaid
flowchart LR
    START["exec_time = time.time()"]
    LOOP["for filename in files:<br/>  run_file(args, magic_result, filename)"]
    END["exec_time_diff = time.time() - exec_time"]
    PRINT["Print completion message with duration"]
    
    START --> LOOP
    LOOP --> END
    END --> PRINT
```

**Timing Workflow:**

1. Record start time: `exec_time = time.time()` [NoribenSandbox.py:718]()
2. Execute all files in sequence
3. Calculate duration: `exec_time_diff = time.time() - exec_time` [NoribenSandbox.py:761]()
4. Display result: `print('[*] Completed. Execution Time: {}'.format(exec_time_diff))` [NoribenSandbox.py:762]()

**Performance Analysis:**

- **Very short duration**: May indicate early termination due to errors or file filtering
- **Expected duration**: `(number_of_samples × timeout_seconds) + (VM_overhead × number_of_samples)`
- **Excessive duration**: May indicate VM performance issues or hanging malware

**Sources:** [NoribenSandbox.py:718](), [NoribenSandbox.py:761-762]()

---

## Complete Batch Processing Flow

### End-to-End Execution Sequence

```mermaid
sequenceDiagram
    participant User
    participant Main as main()
    participant Glob as File Discovery
    participant Magic as Magic Detection
    participant RunFile as run_file()
    participant VM as VM Operations
    
    User->>Main: NoribenSandbox.py --dir /samples --recursive
    activate Main
    
    Main->>Main: Parse args, load config
    Main->>Main: exec_time = time.time()
    
    Main->>Glob: glob.iglob(args.dir)
    activate Glob
    loop For each directory/subdirectory
        Glob->>Glob: os.walk(result)
        loop For each file
            Glob->>Glob: Check --ignore patterns
            Glob->>Glob: Append to files[]
        end
    end
    Glob-->>Main: Return files[] list
    deactivate Glob
    
    loop For each filename in files[]
        Main->>Main: Check error_count vs error_tolerance
        
        Main->>Main: Check --skip flag
        alt Skip flag and ZIP exists
            Main->>Main: continue (skip file)
        else Process file
            Main->>Magic: get_magic(magic_handle, filename)
            activate Magic
            Magic-->>Main: magic_result
            deactivate Magic
            
            alt Not PE32 or is DLL
                Main->>Main: Print skip message, continue
            else Valid executable
                Main->>RunFile: run_file(args, magic_result, filename)
                activate RunFile
                
                RunFile->>VM: Revert to snapshot
                RunFile->>VM: Start VM
                RunFile->>VM: Copy malware to guest
                RunFile->>VM: Execute Noriben with --cmd
                RunFile->>VM: Wait for completion
                RunFile->>VM: Copy ZIP to host
                
                RunFile-->>Main: return_code
                deactivate RunFile
            end
        end
    end
    
    Main->>Main: exec_time_diff = time.time() - exec_time
    Main->>User: Print completion message
    deactivate Main
```

**Sources:** [NoribenSandbox.py:576-768]()

---

## Practical Usage Scenarios

### Scenario 1: Basic Directory Analysis

Analyze all executables in a single directory without recursion:

```bash
python NoribenSandbox.py --dir /malware_samples/batch_001 --timeout 180
```

**Expected Behavior:**
- Discovers all PE32 executables in `/malware_samples/batch_001`
- Ignores subdirectories
- Executes each sample for 180 seconds
- Generates `filename_NoribenReport.zip` for each sample

### Scenario 2: Recursive Analysis with Resume Capability

Process a directory tree and resume if interrupted:

```bash
# Initial run
python NoribenSandbox.py --dir /malware_samples --recursive --skip

# If interrupted, re-run with same command
# Already processed files will be skipped
python NoribenSandbox.py --dir /malware_samples --recursive --skip
```

**Expected Behavior:**
- First run: Processes all subdirectories, creates ZIP for each
- Second run: Skips files where `_NoribenReport.zip` exists, processes only new files

### Scenario 3: Filtered Analysis with Exclusions

Analyze a directory while excluding test and debug samples:

```bash
python NoribenSandbox.py --dir /malware_samples --recursive \
    --ignore test,debug,sample,clean \
    --skip --timeout 120
```

**Expected Behavior:**
- Recursively walks directory tree
- Excludes any files/folders containing "test", "debug", "sample", or "clean"
- Skips previously analyzed files
- Executes remaining samples for 120 seconds each

### Scenario 4: Update Noriben and Process Directory

Update the guest VM's Noriben installation before batch processing:

```bash
python NoribenSandbox.py --dir /new_samples --update --recursive
```

**Expected Behavior:**
- Copies latest `Noriben.py`, `Noriben.config`, and `virustotal.api` to guest for each sample
- Ensures consistent analysis with latest features
- Processes all subdirectories

**Sources:** [NoribenSandbox.py:268-333](), [NoribenSandbox.py:713-764]()

---

## Configuration Considerations for Batch Processing

### Relevant Configuration Parameters

The following `Noriben.config` settings significantly impact batch processing:

| Parameter | Purpose | Batch Processing Impact |
|-----------|---------|-------------------------|
| `timeout_seconds` | Malware execution duration | Multiplied by number of samples for total time |
| `error_tolerance` | Maximum errors before halt | Critical for unattended runs |
| `vm_snapshot` | Snapshot name to revert | Ensures clean state between samples |
| `report_path_structure` | Output file path pattern | Determines where batch results are stored |

### Optimizing for Batch Performance

**Reduce Per-Sample Overhead:**
- Use `--norevert` if VM state is already clean (saves snapshot revert time)
- Use `--update` to sync Noriben.py once per run rather than updating snapshot
- Adjust `timeout_seconds` based on malware complexity

**Error Handling Strategy:**
- Set `error_tolerance` high enough to handle transient VM issues
- Monitor `error_count` in output to identify systematic problems
- Use `--debug` flag initially to identify configuration issues

**Storage Management:**
- Pre-allocate disk space for ZIP archives (approximately 1-10 MB per sample)
- Use `report_path_structure` to organize results by date or campaign
- Consider using `--nolog` for test runs to skip archive creation

**Sources:** [NoribenSandbox.py:127-158](), [NoribenSandbox.py:403]()

---

## Integration with Other Noriben Features

### Post-Execution Scripts in Batch Mode

The `--post` flag works with batch processing, executing the specified post-execution script after each sample completes:

```bash
python NoribenSandbox.py --dir /samples --post postexec.txt --recursive
```

Each sample execution receives the same post-execution script, allowing consistent artifact collection across all analyses. See [Post-Execution Scripts](#5.5) for script syntax.

### Batch Result Analysis with NoribenRead.py

After batch processing completes, use `NoribenRead.py` to search across all generated archives:

```bash
# Process directory
python NoribenSandbox.py --dir /samples --recursive

# Search all results for network indicators
python NoribenRead.py --dir /samples --search "TCP.*443"
```

See [NoribenRead.py](#7.1) for complete documentation on batch result analysis.

**Sources:** [NoribenSandbox.py:392-393](), [NoribenSandbox.py:403-442]()

---

## Troubleshooting Batch Processing Issues

### Common Issues and Solutions

| Issue | Symptoms | Solution |
|-------|----------|----------|
| Magic library not found | `could not find any magic files!` | Install `python-magic` and `libmagic`, or use `--magic` to specify database path |
| All files skipped | "File skipped as not an EXE or DLL" for every file | Verify files are PE32 executables, check magic database installation |
| Early termination | Stops after a few samples | Check `error_count` in output, increase `error_tolerance` in config |
| VM not reverting | Dirty state between samples | Remove `--norevert` flag, verify snapshot name in config |
| No ZIP files created | Files execute but no archives | Check `report_path_structure` permissions, verify disk space |

### Debug Mode for Troubleshooting

Enable debug output to trace the exact commands being executed:

```bash
python NoribenSandbox.py --dir /samples --debug --recursive
```

Debug mode prints:
- All vmrun/VBoxManage commands [NoribenSandbox.py:119-120]()
- Magic detection results [NoribenSandbox.py:466-467]()
- File processing decisions [NoribenSandbox.py:753-754]()

**Sources:** [NoribenSandbox.py:110-124](), [NoribenSandbox.py:658](), [NoribenSandbox.py:670-685]()

---

# Page: Custom Filtering Strategies

# Custom Filtering Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Noriben.config](Noriben.config)
- [Noriben.py](Noriben.py)

</details>



## Purpose and Scope

This page covers advanced techniques for customizing Noriben's approvelist filtering system to reduce false positives and create environment-specific filters. It assumes familiarity with the basic approvelist system described in [Approvelist System](#4.2) and event processing covered in [Event Processing and Filtering](#3.3).

Topics covered include:
- Advanced regex pattern construction
- Environment-specific filter design
- Performance optimization strategies
- Iterative filter refinement workflows
- Common pitfalls and anti-patterns

For information on re-analyzing existing data with updated filters, see [Re-analyzing Existing Logs](#8.4).

---

## Filter Evaluation Architecture

Noriben's filtering system uses a hierarchical approach where multiple approvelist types are evaluated against captured events. Understanding this architecture is essential for creating effective custom filters.

### Filter Evaluation Flow

```mermaid
flowchart TD
    Event["Event from CSV<br/>(Process/File/Registry/Network)"]
    DetermineType["Determine Event Type<br/>Based on Operation field"]
    
    ProcessCheck["Operation == 'Process Create'?"]
    FileCheck["Operation in CreateFile/Delete/Rename?"]
    RegCheck["Operation in RegCreateKey/SetValue/DeleteKey?"]
    NetCheck["Operation in UDP/TCP Send/Receive?"]
    
    GlobalScan["approvelist_scan()<br/>with global_approvelist"]
    CmdScan["approvelist_scan()<br/>with cmd_approvelist"]
    FileScan["approvelist_scan()<br/>with file_approvelist"]
    RegScan["approvelist_scan()<br/>with reg_approvelist"]
    NetScan["approvelist_scan()<br/>with net_approvelist"]
    HashCheck["hash in hash_approvelist?"]
    
    Ignore["Ignore Event<br/>(Return True)"]
    Include["Include in Report<br/>(Add to output lists)"]
    
    Event --> DetermineType
    DetermineType --> ProcessCheck
    DetermineType --> FileCheck
    DetermineType --> RegCheck
    DetermineType --> NetCheck
    
    ProcessCheck -->|Yes| CmdScan
    FileCheck -->|Yes| FileScan
    RegCheck -->|Yes| RegScan
    NetCheck -->|Yes| NetScan
    
    CmdScan -->|Match Found| Ignore
    CmdScan -->|No Match| GlobalScan
    
    FileScan -->|Match Found| Ignore
    FileScan -->|No Match| HashCheck
    HashCheck -->|Match Found| Ignore
    HashCheck -->|No Match| GlobalScan
    
    RegScan -->|Match Found| Ignore
    RegScan -->|No Match| GlobalScan
    
    NetScan -->|Match Found| Ignore
    NetScan -->|No Match| GlobalScan
    
    GlobalScan -->|Match Found| Ignore
    GlobalScan -->|No Match| Include
```

**Sources:** [Noriben.py:750-772](), [Noriben.py:850-1079]()

### Approvelist Hierarchy

The filtering system uses a two-tier hierarchy where category-specific approvelists are checked first, followed by the global approvelist:

| Priority | Approvelist Type | Variable Name | Applies To | Line Reference |
|----------|------------------|---------------|------------|----------------|
| 1 | Command | `cmd_approvelist` | Process Create events | [Noriben.py:886-897]() |
| 1 | File | `file_approvelist` | File creation/modification/deletion | [Noriben.py:899-969]() |
| 1 | Registry | `reg_approvelist` | Registry key/value operations | [Noriben.py:971-1023]() |
| 1 | Network | `net_approvelist` | TCP/UDP network activity | [Noriben.py:1025-1067]() |
| 1 | Hash | `hash_approvelist` | File hash matching | [Noriben.py:916-919]() |
| 2 | Global | `global_approvelist` | All event types (fallback) | [Noriben.py:761]() |

**Key Behavior:** The `approvelist_scan()` function combines both the category-specific list and global list: `for good_item in approvelist + global_approvelist`.

**Sources:** [Noriben.py:750-772](), [Noriben.config:55-336]()

---

## Filter Design Principles

### Regular Expression Matching

All filter entries are treated as regular expressions and matched case-insensitively. This provides flexibility but requires careful pattern construction.

```mermaid
flowchart LR
    FilterString["Filter String from Config"]
    ExpandVars["os.expandvars()<br/>Expand environment variables"]
    EscapeBackslash["Replace '\' with '\\\\'<br/>Escape backslashes for regex"]
    RegexSearch["re.search()<br/>flags=re.IGNORECASE"]
    EventField["Event Field Value<br/>(Path, Process Name, Detail)"]
    
    FilterString --> ExpandVars
    ExpandVars --> EscapeBackslash
    EscapeBackslash --> RegexSearch
    EventField --> RegexSearch
    RegexSearch -->|Match Found| Return["Return True<br/>(Ignore Event)"]
    RegexSearch -->|No Match| Continue["Continue to Next Filter"]
```

**Critical Implementation Detail:** Environment variables are expanded at runtime (`os.expandvars()`) and backslashes are automatically escaped for regex compatibility.

**Sources:** [Noriben.py:762-770](), [Noriben.config:56-61]()

### Environment Variable Expansion

Filters can use Windows environment variables that are expanded at runtime. This makes filters portable across different system configurations.

**Commonly Used Variables:**

| Variable | Typical Expansion | Use Case |
|----------|-------------------|----------|
| `%%SystemRoot%%` | `C:\Windows` | System directory paths |
| `%%WinDir%%` | `C:\Windows` | Alternative system directory reference |
| `%%AppData%%` | `C:\Users\{user}\AppData\Roaming` | User application data |
| `%%LocalAppData%%` | `C:\Users\{user}\AppData\Local` | Local user data |
| `%%UserProfile%%` | `C:\Users\{user}` | User profile directory |
| `%%ProgramFiles%%` | `C:\Program Files` | Program installation directory |
| `%%ProgramFiles(x86)%%` | `C:\Program Files (x86)` | 32-bit programs on 64-bit systems |
| `%%AllUsersProfile%%` | `C:\ProgramData` | Shared application data |

**Example from Configuration:**
```
%%SystemRoot%%\system32\wbem\wmiprvse.exe
```
Expands to: `C:\\Windows\\system32\\wbem\\wmiprvse.exe` (with escaped backslashes for regex)

**Sources:** [Noriben.py:762](), [Noriben.config:62]()

---

## Advanced Filtering Techniques

### Technique 1: Wildcards and Partial Matching

Since filters are regular expressions, you can use various wildcard patterns:

**End-of-String Matching:**
```
desktop.ini$         # Only matches files named exactly "desktop.ini"
%%UserProfile%%$     # Matches the profile directory itself, not subdirectories
```

**Asterisk Wildcards (Zero or More):**
```
%%AppData%%\Microsoft\Proof\*                    # Any file in Proof directory
HKCU\Software\Microsoft\Windows\CurrentVersion\* # Any subkey
```

**Regex Special Characters:**
```
Desired Access: Generic Read.* Write Attributes  # Matches "Generic Read" followed by anything, then "Write Attributes"
HKLM\System\CurrentControlSet\Control\Class\{.*-E325-11CE-BFC1-08002BE10318}  # Matches GUID pattern
```

**Backslash Handling:**
Per the configuration guidelines, filters should NOT end with a single backslash. Use one of these approaches:

```
# Incorrect:
%%WinDir%%\System32\                 # Problematic trailing backslash

# Correct options:
%%WinDir%%\System32                  # Truncate the backslash
%%WinDir%%\System32\*                # Use \* for "zero or more slashes"
```

**Sources:** [Noriben.config:56-61](), [Noriben.config:160-169]()

### Technique 2: Multi-Field Filtering

The `approvelist_scan()` function checks the filter against ALL fields in the event dictionary. This enables sophisticated filtering based on any event attribute.

```mermaid
graph TB
    Event["CSV Event Row Dictionary"]
    Field1["'Process Name': 'chrome.exe'"]
    Field2["'Operation': 'CreateFile'"]
    Field3["'Path': 'C:\\Users\\Admin\\file.txt'"]
    Field4["'Detail': 'Desired Access: Read Data/List'"]
    
    Filter["Filter Pattern:<br/>'Desired Access: Read Data/List Directory'"]
    
    Scan["approvelist_scan()"]
    Loop["Iterate through event.values()"]
    
    Event --> Field1
    Event --> Field2
    Event --> Field3
    Event --> Field4
    
    Event --> Scan
    Filter --> Scan
    Scan --> Loop
    Loop --> Field1
    Loop --> Field2
    Loop --> Field3
    Loop --> Field4
    Loop -->|Match in Field4| Return["Return True"]
```

**Practical Example - Filtering Read-Only File Access:**

Instead of filtering specific file paths, filter based on the access type in the `Detail` field:

```
Desired Access: Read Data/List Directory
Desired Access: Read Attributes
Desired Access: Generic Read/Execute
```

This single filter applies to ALL read-only file operations regardless of path.

**Sources:** [Noriben.py:760-771](), [Noriben.config:151-158]()

### Technique 3: Process-Based Filtering Hierarchy

Process filtering in `cmd_approvelist` has a cascading effect: filtering a parent process also filters all its child processes.

```mermaid
flowchart TD
    ProcCreate["Process Create Event"]
    CheckCmd["Check cmd_approvelist"]
    CheckDetail["Extract Command Line from Detail field"]
    CheckParent["Check Parent Process"]
    
    MatchFound["Match Found"]
    NoMatch["No Match"]
    
    ExtractChild["Extract Child PID"]
    RecordProcess["Record in process_output"]
    SkipProcess["Skip Event<br/>(Not recorded)"]
    
    ProcCreate --> CheckCmd
    CheckCmd --> CheckDetail
    CheckDetail --> CheckParent
    CheckParent --> MatchFound
    CheckParent --> NoMatch
    
    MatchFound --> SkipProcess
    NoMatch --> ExtractChild
    ExtractChild --> RecordProcess
    
    Note1["Note: Future events from<br/>child PID will also be visible"]
    Note2["Note: If parent is filtered,<br/>child processes are implicitly filtered"]
    
    RecordProcess -.-> Note1
    SkipProcess -.-> Note2
```

**Strategic Application:**

Filter noisy parent processes to eliminate entire process trees:

```ini
[Filters]
cmd_approvelist =
    %%SystemRoot%%\system32\wbem\wmiprvse.exe,  # Filters WMI Provider Host and all children
    wuauclt.exe,                                 # Filters Windows Update and spawned processes
```

**Sources:** [Noriben.py:885-897](), [Noriben.config:95-108]()

### Technique 4: Hash-Based Filtering

The `hash_approvelist` provides file-content-based filtering independent of file name or location.

```mermaid
flowchart LR
    FileCreate["CreateFile Event"]
    CalcHash["hash_file()<br/>Calculate hash"]
    CheckHashList["hash in hash_approvelist?"]
    
    InList["In Approvelist"]
    NotInList["Not in Approvelist"]
    
    Skip["Skip Event<br/>log_debug: 'Skipping hash'"]
    Continue["Continue Processing<br/>Check VT, YARA, etc."]
    
    FileCreate --> CalcHash
    CalcHash --> CheckHashList
    CheckHashList --> InList
    CheckHashList --> NotInList
    
    InList --> Skip
    NotInList --> Continue
```

**Use Cases:**

1. **Whitelist Known System Files:** Add hashes of legitimate system DLLs
2. **Filter Analysis Tools:** Add hashes of your own analysis tools
3. **Reduce Noise from Common Files:** Add hashes of frequently-created temp files

**Hash Type Configuration:**
```ini
[Noriben]
hash_type = SHA256  # Options: MD5, SHA1, SHA256
```

**Adding Hashes:**

Option 1 - Directly in config:
```ini
[Filters]
hash_approvelist =
    f8f0d25ca553e39dde485d8fc7fcce89,  # Known good DLL
    d4502f124289a31976130cccb014c9aa,  # Another known file
```

Option 2 - External file with `--hash` argument:
```bash
python Noriben.py --hash known_good_hashes.txt --cmd malware.exe
```

**Sources:** [Noriben.py:704-720](), [Noriben.py:916-919](), [Noriben.py:1178-1179](), [Noriben.config:325-336]()

---

## Environment-Specific Filter Strategies

### Strategy 1: Clean System Baselining

Before adding malware-specific filters, establish a baseline of your analysis environment's normal activity.

**Baselining Workflow:**

```mermaid
sequenceDiagram
    participant User
    participant VM as "Clean VM"
    participant Noriben
    participant Reports as "Baseline Reports"
    
    User->>VM: Revert to clean snapshot
    User->>Noriben: Run with minimal filters
    Note over Noriben: --timeout 300 (no malware)
    Noriben->>Reports: Generate baseline report
    
    User->>Reports: Analyze common noise
    Note over User,Reports: Identify recurring patterns:<br/>- System processes<br/>- Background tasks<br/>- Update services
    
    User->>User: Create filters for noise
    Note over User: Add to appropriate approvelists
    
    User->>Noriben: Re-run with new filters
    User->>Reports: Verify noise reduction
```

**Example Baseline Analysis:**

After running on a clean system for 5 minutes, you might observe:
```
[CreateProcess] SearchIndexer.exe:1234 > "C:\Windows\system32\SearchProtocolHost.exe"
[CreateProcess] SearchIndexer.exe:1234 > "C:\Windows\system32\SearchFilterHost.exe"
[RegSetValue] svchost.exe:890 > HKLM\System\CurrentControlSet\Services\W32Time\...
```

**Appropriate Filters:**
```ini
[Filters]
global_approvelist =
    SearchIndexer.exe,
    SearchProtocolHost.exe,
    SearchFilterHost.exe,
    
reg_approvelist =
    HKLM\System\CurrentControlSet\Services\W32Time\*,
```

**Sources:** [Noriben.config:66-91]()

### Strategy 2: Analysis Tool Filtering

Analysis environments often contain tools that generate noise. Filter these systematically.

**Common Analysis Tools:**

| Tool Category | Examples | Filter Strategy |
|--------------|----------|-----------------|
| Network Simulators | FakeNet, INetSim | Add to `global_approvelist` |
| Debuggers | IDA Pro, x64dbg | Add to `global_approvelist` |
| Capture Tools | CaptureBAT, Wireshark | Add to `global_approvelist` |
| Monitoring Tools | TCPView, RegShot | Add to `global_approvelist` |
| VM Tools | VMwareUser.exe, VBoxTray.exe | Add to `global_approvelist` |

**Example Configuration:**
```ini
[Filters]
global_approvelist =
    VMwareUser.exe,      # VMware User Tools
    CaptureBAT.exe,      # CaptureBAT Malware Tool
    Fakenet.exe,         # Mandiant FakeNET
    idaq.exe,            # IDA Pro
    TCPView.exe,         # Sysinternals TCPView
```

**Sources:** [Noriben.config:67-74]()

### Strategy 3: Application-Specific Filtering

When analyzing malware that interacts with specific applications (e.g., Office documents, PDF readers), filter the host application's normal behavior.

**Microsoft Office Example:**

```ini
[Filters]
file_approvelist =
    %%AllUsersProfile%%\Application Data\Microsoft\OFFICE\DATA,
    %%AppData%%\Microsoft\Templates\*,
    
reg_approvelist =
    HKCU\Software\Microsoft\Office,
    HKCU\Software\Microsoft\Shared Tools,
```

**Browser Analysis Example:**

```ini
[Filters]
file_approvelist =
    Google\Chrome\User Data\.*.tmp,
    %%LocalAppData%%\Google\Chrome\User Data\*\Cache,
    
reg_approvelist =
    HKCU\Software\Google\Chrome\*,
```

**Sources:** [Noriben.config:112](), [Noriben.config:161]()

---

## Performance Optimization

### Filter Ordering and Specificity

While Noriben evaluates all filters sequentially, strategic ordering can improve filter maintainability (though not runtime performance due to Python's iteration characteristics).

**Best Practice - Most Common to Least Common:**

```ini
[Filters]
# Place most frequently-matched filters first for readability
reg_approvelist =
    # High-frequency noise
    HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\*,
    HKLM\System\CurrentControlSet\Services\*,
    
    # Medium-frequency noise
    HKCU\Software\Microsoft\Office,
    
    # Low-frequency but important filters
    HKCU\Software\Microsoft\VisualStudio\*,
```

### Regex Optimization

```mermaid
flowchart TD
    BadRegex["Inefficient Pattern:<br/>'.*\\\\System32\\\\.*'"]
    GoodRegex["Optimized Pattern:<br/>'%%SystemRoot%%\\\\System32'"]
    
    Issue1["Issue: Leading .* causes backtracking"]
    Issue2["Issue: Trailing .* is unnecessary"]
    
    Benefit1["Benefit: Environment var expansion"]
    Benefit2["Benefit: No unnecessary wildcards"]
    Benefit3["Benefit: Matches full path efficiently"]
    
    BadRegex --> Issue1
    BadRegex --> Issue2
    
    GoodRegex --> Benefit1
    GoodRegex --> Benefit2
    GoodRegex --> Benefit3
```

**Optimization Guidelines:**

1. **Avoid Leading Wildcards:** `.*something` is inefficient
2. **Use Anchors:** `$` for end-of-string matching reduces false positives
3. **Leverage Environment Variables:** More readable and portable
4. **Avoid Overly Broad Patterns:** `.*` matches everything

**Sources:** [Noriben.py:764-769]()

---

## Testing and Refining Filters

### Iterative Refinement Workflow

```mermaid
flowchart TD
    Start["Initial Analysis<br/>Basic Filters"]
    Analyze["Review Report"]
    Identify["Identify False Positives"]
    
    Decision{"Legitimate<br/>System Activity?"}
    
    CreateFilter["Create Specific Filter"]
    AddToConfig["Add to Noriben.config"]
    
    Reprocess["Re-analyze CSV with --csv<br/>python Noriben.py --csv report.csv"]
    
    Compare["Compare Old vs New Report"]
    Success{"Noise Reduced?<br/>No False Negatives?"}
    
    Done["Filters Optimized"]
    Adjust["Adjust Filter Pattern"]
    
    Start --> Analyze
    Analyze --> Identify
    Identify --> Decision
    
    Decision -->|Yes| CreateFilter
    Decision -->|No| Analyze
    
    CreateFilter --> AddToConfig
    AddToConfig --> Reprocess
    Reprocess --> Compare
    Compare --> Success
    
    Success -->|Yes| Done
    Success -->|No| Adjust
    Adjust --> Reprocess
```

**Practical Example:**

```bash
# Initial run with default filters
python Noriben.py --cmd malware.exe --timeout 300

# Review output, identify noise
# Add filters to Noriben.config

# Re-analyze same PML with new filters (much faster)
python Noriben.py --csv Noriben_01_Jan_23__14_30_123456.csv
```

**Benefits of CSV Re-processing:**
- No need to re-execute malware
- Instant feedback on filter changes
- Preserves original PML for future analysis
- Can test multiple filter configurations

**Sources:** [Noriben.py:1333-1355](), [Noriben.py:1174-1175]()

### Filter Validation Checklist

Before deploying new filters in production, validate them:

| Validation Check | Method | Risk if Skipped |
|------------------|--------|-----------------|
| No False Negatives | Compare filtered vs unfiltered reports | May miss malicious activity |
| Pattern Correctness | Test regex on sample strings | Filter may not match intended events |
| Performance Impact | Time analysis with/without filter | Slow processing |
| Environment Portability | Test on different VM configurations | Filters may fail in other environments |
| Maintenance Burden | Document filter purpose | Future confusion about filter intent |

**Example Validation Script Concept:**

```python
# Pseudo-code for validation
original_events = parse_csv("report_no_filters.csv")
filtered_events = parse_csv("report_with_filters.csv")

ignored_events = original_events - filtered_events

# Manual review of ignored_events to ensure all are legitimate noise
for event in ignored_events:
    print(f"Filtered out: {event}")
    # Verify each is expected
```

---

## Common Filtering Scenarios

### Scenario 1: Filtering Windows Update Noise

Windows Update and related services generate significant activity during analysis.

```ini
[Filters]
cmd_approvelist =
    wuauclt.exe,                    # Windows Update client
    
file_approvelist =
    %%WinDir%%\SoftwareDistribution\DataStore\DataStore.edb,
    %%WinDir%%\SoftwareDistribution\DataStore\Logs\edb....,
    %%WinDir%%\SoftwareDistribution\ReportingEvents.log,
    
reg_approvelist =
    HKLM\Software\Microsoft\Windows\CurrentVersion\WindowsUpdate\*,
```

**Why This Works:**
- `wuauclt.exe` in cmd_approvelist filters the entire process tree
- File filters target Update database and logs
- Registry filters target Update configuration keys

**Sources:** [Noriben.config:99](), [Noriben.config:140-142]()

### Scenario 2: Filtering Explorer Shell Activity

Windows Explorer generates extensive registry and file activity during normal operation.

```ini
[Filters]
reg_approvelist =
    HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\MountPoints2,
    HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\RunMRU,
    HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\SessionInfo,
    HKCU\Software\Microsoft\Windows\Shell\BagMRU,
    HKCU\Software\Microsoft\Windows\Shell\Bags,
    Software\Microsoft\Windows\CurrentVersion\Explorer\RecentDocs,
    Software\Microsoft\Windows\CurrentVersion\Explorer\Shell Folders,
    
file_approvelist =
    %%UserProfile%%\Recent\*,
    %%AppData%%\Microsoft\Windows\Recent\AutomaticDestinations\*,
    desktop.ini$,
    Thumbs.db$,
```

**Pattern:** Combine multiple filter types to comprehensively filter a single subsystem.

**Sources:** [Noriben.config:210-217](), [Noriben.config:135](), [Noriben.config:160-166]()

### Scenario 3: Filtering Printer Subsystem

Printer-related activity rarely relates to malware behavior but generates significant noise.

```ini
[Filters]
reg_approvelist =
    HKCU\Printers\DevModePerUse,
    HKCU\Software\Microsoft\Windows NT\CurrentVersion\Devices,
    HKCU\Software\Microsoft\Windows NT\CurrentVersion\PrinterPorts\*,
    HKU\.DEFAULT\Printers\*,
    HKLM\System\CurrentControlSet\Control\Print\Environments\*,
    HKLM\Software\Microsoft\Windows NT\CurrentVersion\Print\*,
```

**Sources:** [Noriben.config:189](), [Noriben.config:228-229](), [Noriben.config:293](), [Noriben.config:256]()

### Scenario 4: Filtering Network Service Management

Service Control Manager and network services create registry noise.

```ini
[Filters]
reg_approvelist =
    HKLM\System\CurrentControlSet\Services\Eventlog\*,
    HKLM\System\CurrentControlSet\Services\Tcpip\Parameters,
    HKLM\System\CurrentControlSet\Services\Tcpip6\Parameters,
    HKLM\System\CurrentControlSet\Services\WinSock2\Parameters,
    HKLM\System\CurrentControlSet\Services\RasMan\*,
    HKLM\System\CurrentControlSet\Services\SharedAccess\Epoch2,
```

**Sources:** [Noriben.config:278](), [Noriben.config:284-288]()

---

## Anti-Patterns and Pitfalls

### Anti-Pattern 1: Overly Broad Global Filters

**Problem:**
```ini
[Filters]
global_approvelist =
    .*\.exe,        # Filters ALL executables!
    C:\\Users\\.*,  # Filters ALL user directory activity!
```

**Why It's Bad:** May filter legitimate malware activity.

**Better Approach:**
```ini
[Filters]
global_approvelist =
    VMwareUser.exe,              # Specific executable
    SearchIndexer.exe,           # Specific executable
    
file_approvelist =
    %%UserProfile%%\Recent\*,    # Specific subdirectory
```

### Anti-Pattern 2: Ignoring Filter Cascading Effects

**Problem:**

Adding `chrome.exe` to `global_approvelist` will filter ALL Chrome activity, including potential malicious extensions or downloads triggered by malware.

**Better Approach:**

Use category-specific filters:
```ini
[Filters]
file_approvelist =
    Google\Chrome\User Data\.*\Cache\*,     # Filter cache only
    Google\Chrome\User Data\.*.tmp,         # Filter temp files
    
# Leave chrome.exe OUT of global_approvelist to see malware-initiated Chrome activity
```

### Anti-Pattern 3: Regex Special Character Confusion

**Problem:**
```ini
[Filters]
file_approvelist =
    C:\Program Files\MyApp,      # Backslashes not properly escaped
    *.tmp,                        # Wildcard at start inefficient
```

**Why It's Bad:** 
- Single backslashes in config are automatically escaped by the code, BUT...
- Leading wildcards cause performance issues
- May not match as intended

**Better Approach:**
```ini
[Filters]
file_approvelist =
    %%ProgramFiles%%\MyApp,      # Use environment variable
    \.tmp$,                       # Anchor at end, escape period
```

**Sources:** [Noriben.py:762](), [Noriben.config:57-60]()

### Anti-Pattern 4: Not Testing Filter Changes

**Problem:** Adding filters without verification and discovering later that important malware activity was filtered.

**Better Approach:**

```bash
# 1. Initial run saves PML and CSV
python Noriben.py --cmd malware.exe --timeout 300

# 2. Make backup of original report
cp Noriben_report.txt Noriben_report_original.txt

# 3. Modify filters in config

# 4. Re-process with new filters
python Noriben.py --csv Noriben_report.csv

# 5. Compare reports
diff Noriben_report_original.txt Noriben_report.txt
```

### Anti-Pattern 5: Single $ in Regex Without Intent

**Problem:**
```ini
[Filters]
reg_approvelist =
    HKCU\Software$,    # Only matches exact key, not subkeys!
```

**Why It's Bad:** The `$` anchor means "end of string", so this only filters the exact key `HKCU\Software` but not `HKCU\Software\SubKey`.

**Better Approach:**
```ini
[Filters]
reg_approvelist =
    HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\*,  # Use * for subkeys
    HKCU\Software$,                                              # Or use $ intentionally for exact match
```

**When $ Is Correct:**
```ini
file_approvelist =
    desktop.ini$,      # Match ONLY files named desktop.ini (not desktop.ini.bak)
    %%UserProfile%%$,  # Match the profile directory itself, not subdirectories
```

**Sources:** [Noriben.config:160](), [Noriben.config:132]()

---

## Advanced Pattern Examples

### Pattern 1: GUID Matching

Many Windows registry keys use GUIDs. Use regex to match GUID patterns:

```ini
[Filters]
reg_approvelist =
    HKLM\System\CurrentControlSet\Control\Class\{.*-.*-.*-.*-.*},
    HKLM\System\CurrentControlSet\Control\DeviceContainers\{.*}\Properties\{.*}\*,
```

**Explanation:**
- `{.*-.*-.*-.*-.*}` matches standard GUID format: `{12345678-1234-1234-1234-123456789012}`
- Useful for filtering device-related registry activity with dynamic GUIDs

**Sources:** [Noriben.config:266-269]()

### Pattern 2: Version-Agnostic Filtering

Filter paths that contain version numbers:

```ini
[Filters]
file_approvelist =
    %%ProgramFiles%%\Microsoft Visual Studio\.*\Common7,
    %%LocalAppData%%\Packages\Microsoft.Windows.Photos_.*\*,
```

**Explanation:**
- `\.*\` matches any version number or identifier between path segments
- Filters work across software updates without modification

**Sources:** [Noriben.config:81](), [Noriben.config:123]()

### Pattern 3: Multiple Field Matching in Detail

Filter based on complex Detail field patterns:

```ini
[Filters]
file_approvelist =
    Desired Access: Generic Read.* Write Attributes,
```

**Explanation:**
- Matches Detail fields like: `Desired Access: Generic Read, Write Attributes`
- The `.*` handles variable middle content (commas, spaces, etc.)
- Very specific filtering without needing to know file paths

**Sources:** [Noriben.config:156]()

---

## Creating a Custom Filter Template

For team or organizational use, create a standardized filter template:

```ini
[Filters]
# ========================================
# ORGANIZATION: YourOrgName
# ENVIRONMENT: Windows 10 x64 Analysis VM
# UPDATED: 2024-01-15
# MAINTAINER: Security Team
# ========================================

# Global Approvelists - Apply to all event types
# ----------------------------------------------
global_approvelist =
    # VM Tools
    VMwareUser.exe,
    VBoxTray.exe,
    
    # Analysis Tools (Add your tools here)
    procmon.exe,
    procmon64.exe,
    
    # Organization-specific tools
    YourCustomTool.exe,

# Command Approvelists - Process Creation
# ----------------------------------------
cmd_approvelist =
    # System Maintenance
    %%SystemRoot%%\system32\wbem\wmiprvse.exe,
    wuauclt.exe,
    
    # Add environment-specific noisy processes

# File Approvelists - File Operations
# ------------------------------------
file_approvelist =
    # Windows Search
    %%AppData%%\Microsoft\Search\*,
    
    # Organization-specific exclusions
    %%ProgramFiles%%\YourOrgSoftware\*,

# Registry Approvelists - Registry Operations
# --------------------------------------------
reg_approvelist =
    # Windows Explorer
    HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\SessionInfo\*,
    
    # Add your registry noise patterns

# Network Approvelists - Network Activity
# ----------------------------------------
net_approvelist =
    # Known-good internal services
    # 10.0.0.*,
    
# Hash Approvelists - File Content Filtering
# -------------------------------------------
hash_approvelist =
    # Add known-good file hashes
```

**Sources:** [Noriben.config:55-336]()

---

## Summary: Filter Strategy Decision Tree

```mermaid
flowchart TD
    Start["Identify Noisy Event"]
    
    Q1{"Applies to<br/>multiple event types?"}
    Q2{"Process-related<br/>noise?"}
    Q3{"File content<br/>identifiable?"}
    Q4{"Path-based<br/>pattern?"}
    Q5{"Detail field<br/>specific?"}
    
    UseGlobal["Use global_approvelist"]
    UseCmd["Use cmd_approvelist"]
    UseHash["Use hash_approvelist"]
    UseFile["Use file_approvelist"]
    UseReg["Use reg_approvelist"]
    UseNet["Use net_approvelist"]
    UseDetail["Add Detail field pattern<br/>to file_approvelist"]
    
    Start --> Q1
    Q1 -->|Yes| UseGlobal
    Q1 -->|No| Q2
    
    Q2 -->|Yes| UseCmd
    Q2 -->|No| Q3
    
    Q3 -->|Yes| UseHash
    Q3 -->|No| Q4
    
    Q4 -->|File| UseFile
    Q4 -->|Registry| UseReg
    Q4 -->|Network| UseNet
    Q4 -->|No| Q5
    
    Q5 -->|Yes| UseDetail
```

**Sources:** [Noriben.py:750-772](), [Noriben.config:55-336]()

---

# Page: Path Generalization

# Path Generalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Noriben.config](Noriben.config)
- [Noriben.py](Noriben.py)

</details>



This page explains Noriben's path generalization feature, which transforms system-specific file paths into portable representations using Windows environment variables. This feature creates reusable Indicators of Compromise (IOCs) that can be applied across different Windows systems regardless of username, drive letter, or Windows version.

For information about filtering paths from reports entirely, see [Custom Filtering Strategies](#8.2). For details on re-analyzing logs with different settings, see [Re-analyzing Existing Logs](#8.4).

---

## Purpose and Scope

Path generalization converts absolute file paths into environment variable-based representations, replacing system-specific components with standardized variables. For example, `C:\Users\John\AppData\Roaming\malware.exe` becomes `%UserProfile%\AppData\Roaming\malware.exe`. This transformation enables:

- **Cross-system IOC matching**: Indicators work regardless of username or installation paths
- **Reduced false negatives**: Same malware behavior detected on different configurations
- **Cleaner reporting**: Paths are easier to read and understand
- **Threat intelligence sharing**: IOCs can be shared without exposing specific system details

---

## Configuration

Path generalization is controlled by the `generalize_paths` configuration option in `Noriben.config`.

| Configuration Key | Type | Default | Description |
|------------------|------|---------|-------------|
| `generalize_paths` | Boolean | `True` | Enable/disable path generalization for all output |

[Noriben.config:3]()

```ini
[Noriben]
generalize_paths = True   # Generalize paths to their base environment variable
```

When enabled, all file paths, registry paths, and command lines in Noriben's output reports are transformed to use environment variables instead of absolute paths.

**Sources:** [Noriben.config:1-4]()

---

## System Architecture

### Path Generalization Data Flow

```mermaid
flowchart LR
    subgraph "Initialization Phase"
        CONFIG["Configuration Load<br/>generalize_paths=True"]
        INIT["generalize_vars_init()"]
        ENVVARS["Environment<br/>Variable List"]
        RESOLVE["Path Resolution<br/>os.expandvars()"]
        PATHLIST["path_general_list<br/>Global Mapping"]
    end
    
    subgraph "Processing Phase"
        CSVPARSE["parse_csv()<br/>Event Processing"]
        RAWPATH["Raw Path<br/>C:\Users\Admin\..."]
        GENVAR["generalize_var()"]
        REGEX["Regex Substitution<br/>re.sub()"]
        GENPATH["Generalized Path<br/>%UserProfile%\..."]
    end
    
    subgraph "Output Phase"
        REPORT["Text Report"]
        TIMELINE["Timeline CSV"]
    end
    
    CONFIG --> INIT
    INIT --> ENVVARS
    ENVVARS --> RESOLVE
    RESOLVE --> PATHLIST
    
    CSVPARSE --> RAWPATH
    RAWPATH --> GENVAR
    PATHLIST --> GENVAR
    GENVAR --> REGEX
    REGEX --> GENPATH
    
    GENPATH --> REPORT
    GENPATH --> TIMELINE
```

**Sources:** [Noriben.py:356-412](), [Noriben.py:1218-1219]()

---

## Implementation Details

### Environment Variable Mapping

Path generalization uses a predefined list of Windows environment variables that are resolved at runtime and stored as search-and-replace pairs.

#### Supported Environment Variables

The following environment variables are mapped during initialization:

| Environment Variable | Typical Resolution | Purpose |
|---------------------|-------------------|---------|
| `%AllUsersProfile%` | `C:\ProgramData` | System-wide application data |
| `%LocalAppData%` | `C:\Users\{user}\AppData\Local` | User-specific local application data |
| `%AppData%` | `C:\Users\{user}\AppData\Roaming` | User-specific roaming application data |
| `%CommonProgramFiles%` | `C:\Program Files\Common Files` | Shared program files |
| `%ProgramData%` | `C:\ProgramData` | System-wide program data |
| `%ProgramFiles%` | `C:\Program Files` | 64-bit program installation directory |
| `%ProgramFiles(x86)%` | `C:\Program Files (x86)` | 32-bit program installation directory |
| `%Public%` | `C:\Users\Public` | Public user directory |
| `%Temp%` | `C:\Users\{user}\AppData\Local\Temp` | Temporary files directory |
| `%UserProfile%` | `C:\Users\{user}` | User home directory |
| `%WinDir%` | `C:\Windows` | Windows installation directory |

[Noriben.py:366-376]()

**Sources:** [Noriben.py:356-395]()

### Initialization Process

```mermaid
flowchart TD
    START["generalize_vars_init()"]
    ENVLIST["Environment Variable List<br/>11 standard Windows paths"]
    LOOP["For each environment variable"]
    SPECIAL{"Is %ProgramFiles%?"}
    EXPAND_W6432["os.expandvars('%ProgramW6432%')"]
    EXPAND_NORMAL["os.expandvars(env)"]
    ESCAPE["Replace '\' with '\\\\'<br/>for regex compatibility"]
    APPEND["Append [env, resolved]<br/>to path_general_list"]
    ERROR_HANDLE["TypeError Exception Handler"]
    DONE["path_general_list populated"]
    
    START --> ENVLIST
    ENVLIST --> LOOP
    LOOP --> SPECIAL
    SPECIAL -->|Yes| EXPAND_W6432
    SPECIAL -->|No| EXPAND_NORMAL
    EXPAND_W6432 --> ESCAPE
    EXPAND_NORMAL --> ESCAPE
    ESCAPE --> APPEND
    APPEND --> ERROR_HANDLE
    ERROR_HANDLE --> LOOP
    LOOP --> DONE
```

**Special Handling for 64-bit Systems:**

On 64-bit Windows, `%ProgramFiles%` is aliased to `%ProgramW6432%` to ensure consistent behavior. This handles the Windows-on-Windows-64 (WOW64) subsystem's path redirection.

[Noriben.py:383-388]()

**Sources:** [Noriben.py:356-395]()

### Generalization Function

The `generalize_var()` function performs the actual path transformation:

```mermaid
flowchart LR
    INPUT["Input Path String<br/>path_string"]
    CHECK{"path_general_list<br/>populated?"}
    INIT_EDGE["Call generalize_vars_init()"]
    LOOP["For each [env, resolved]<br/>in path_general_list"]
    REGEX["re.sub(resolved, env,<br/>path_string)"]
    OUTPUT["Return Generalized<br/>Path String"]
    
    INPUT --> CHECK
    CHECK -->|No| INIT_EDGE
    INIT_EDGE --> LOOP
    CHECK -->|Yes| LOOP
    LOOP --> REGEX
    REGEX --> LOOP
    LOOP --> OUTPUT
```

The function iterates through all environment variable mappings in order, using regex substitution to replace resolved paths with their variable equivalents. The order of the list matters: more specific paths should be replaced before more general ones.

[Noriben.py:397-412]()

**Sources:** [Noriben.py:397-412]()

---

## When Generalization Occurs

Path generalization is applied selectively during CSV parsing, only when the `generalize_paths` configuration option is enabled.

### Event Type Coverage

| Event Type | Field Generalized | Code Location |
|------------|------------------|---------------|
| Process Create | Command line arguments | [Noriben.py:890-891]() |
| CreateFile (folder) | Folder path | [Noriben.py:907-908]() |
| CreateFile (file) | File path | [Noriben.py:925-926]() |
| CreateFile (deleted) | File path | [Noriben.py:937-938]() |
| DeleteFile | File path | [Noriben.py:950-951]() |
| RenameFile | Source and destination paths | [Noriben.py:962-964]() |

### Processing Sequence

```mermaid
sequenceDiagram
    participant CSV as CSV Parser
    participant EVENT as Event Handler
    participant CHECK as Config Check
    participant GEN as generalize_var()
    participant OUTPUT as Report Output
    
    CSV->>EVENT: Process CreateFile event
    EVENT->>EVENT: Extract path field
    EVENT->>CHECK: if config['generalize_paths']
    CHECK->>GEN: generalize_var(path)
    GEN->>GEN: Apply regex substitutions
    GEN->>EVENT: Return generalized path
    EVENT->>OUTPUT: Write to report/timeline
    
    Note over CSV,OUTPUT: Registry operations are NOT generalized<br/>as they use symbolic registry hive names
```

**Important:** Registry paths are not generalized because they already use symbolic hive names (`HKCU`, `HKLM`, etc.) which are system-independent.

**Sources:** [Noriben.py:850-1072]()

---

## Example Transformations

### File System Operations

| Original Path | Generalized Path | Context |
|--------------|------------------|---------|
| `C:\Users\Admin\AppData\Roaming\evil.exe` | `%AppData%\Roaming\evil.exe` | Malware dropped in roaming profile |
| `C:\Users\Admin\AppData\Local\Temp\payload.dll` | `%Temp%\payload.dll` | Temporary file creation |
| `C:\ProgramData\Microsoft\Windows\config.dat` | `%ProgramData%\Microsoft\Windows\config.dat` | System-wide configuration |
| `C:\Windows\System32\drivers\rootkit.sys` | `%WinDir%\System32\drivers\rootkit.sys` | Kernel driver installation |
| `C:\Program Files\Legit App\hijacked.dll` | `%ProgramFiles%\Legit App\hijacked.dll` | DLL hijacking |

### Process Creation

**Before Generalization:**
```
[CreateProcess] malware.exe:1234 > "C:\Users\Admin\AppData\Local\Temp\dropper.exe -install"
```

**After Generalization:**
```
[CreateProcess] malware.exe:1234 > "%Temp%\dropper.exe -install"
```

### File Rename Operations

**Before Generalization:**
```
[RenameFile] ransomware.exe:5678 > C:\Users\Admin\Documents\report.docx => C:\Users\Admin\Documents\report.docx.encrypted
```

**After Generalization:**
```
[RenameFile] ransomware.exe:5678 > %UserProfile%\Documents\report.docx => %UserProfile%\Documents\report.docx.encrypted
```

**Sources:** [Noriben.py:886-969]()

---

## Technical Considerations

### Regex Pattern Escaping

All resolved paths have backslashes doubled (`\\` becomes `\\\\`) to ensure proper regex matching. This prevents regex interpretation errors when paths contain special characters.

[Noriben.py:388](), [Noriben.py:762]()

### Edge Case: Path Not Initialized

The `generalize_var()` function includes a safety check: if `path_general_list` is empty when called, it automatically invokes `generalize_vars_init()` to populate the mapping. This handles edge cases where the function might be called before initialization.

[Noriben.py:406-407]()

```python
if path_general_list:
    generalize_vars_init()  # For edge cases when this isn't previously called.
```

### Order of Substitution

The order of environment variables in the mapping list is critical. More specific paths must be processed before more general ones to avoid incorrect substitutions. For example:

1. `%LocalAppData%` (`C:\Users\Admin\AppData\Local`) should be processed before
2. `%UserProfile%` (`C:\Users\Admin`)

Otherwise, `%UserProfile%` would match first and produce `%UserProfile%\AppData\Local` instead of the more specific `%LocalAppData%`.

[Noriben.py:366-376]()

### Performance Impact

Path generalization adds minimal overhead:
- **Initialization**: One-time cost at startup (~11 environment variable resolutions)
- **Per-event cost**: Single regex substitution loop per path (11 iterations maximum)
- **No file I/O**: All operations are in-memory string manipulations

**Sources:** [Noriben.py:356-412]()

---

## Integration with Other Features

### Interaction with Hash Calculation

Path generalization occurs **after** file hash calculation. This ensures that hashes are computed on the actual file path, not the generalized version, preventing file access errors.

[Noriben.py:915-926]()

```python
try:
    hashval = hash_file(path)  # Hash computed on real path
    # ... hash approvelist check ...
    
    if config['generalize_paths']:
        path = generalize_var(path)  # Generalize AFTER hashing
    
    outputtext = '[CreateFile] {}:{} > {}\t[{}: {}]'.format(
        field['Process Name'], field['PID'], path, config['hash_type'], hashval)
```

### Interaction with YARA Scanning

Similar to hash calculation, YARA file scanning uses the original path before generalization:

[Noriben.py:903-908]()

```python
yara_hits = ''
if config['yara_folder'] and yara_rules:
    yara_hits = yara_filescan(path, yara_rules)  # Scan real path
    
if config['generalize_paths']:
    path = generalize_var(path)  # Generalize for output
```

### Interaction with Approvelist Filtering

Approvelist filtering operates on raw CSV event data before path generalization. This means approvelist patterns must be written using environment variables or regex patterns that match pre-generalized paths.

[Noriben.config:66-170](), [Noriben.py:750-771]()

**Sources:** [Noriben.py:850-969]()

---

## Limitations and Known Issues

### 1. Registry Paths Not Generalized

Registry paths maintain their symbolic hive names (`HKCU`, `HKLM`, `HKCR`, `HKU`) and are not generalized. These names are already system-independent.

### 2. Network Paths

UNC network paths (e.g., `\\server\share\file.exe`) are not generalized as there are no standard environment variables for network locations.

### 3. Non-Standard Installation Paths

If Windows or user profiles are installed in non-standard locations, environment variable resolution may not work as expected. The function relies on `os.expandvars()` which queries the actual system environment.

### 4. Case Sensitivity

The regex substitution is case-insensitive ([Noriben.py:764]()), but path comparison in Windows is also case-insensitive, so this should not cause issues in practice.

### 5. Portable Paths vs. Resolved Paths in Approvelist

Approvelist entries can use environment variables ([Noriben.py:762]()), but these are expanded before comparison. To filter generalized paths in output, you must account for both raw and generalized forms.

**Sources:** [Noriben.py:356-412](), [Noriben.py:750-771]()

---

## Command-Line Control

Path generalization is configured through `Noriben.config` and cannot be overridden via command-line arguments. To enable or disable the feature, modify the configuration file before execution:

```bash
# Edit configuration
notepad Noriben.config

# Run with custom config
python Noriben.py --config my_custom.config --cmd malware.exe
```

For re-analyzing existing logs with different generalization settings:

```bash
# Re-analyze with updated config (generalize_paths=True)
python Noriben.py --csv Noriben_original.csv
```

**Sources:** [Noriben.py:1173-1203](), [Noriben.py:1333-1355]()

---

## Code References

### Primary Functions

| Function | Location | Purpose |
|----------|----------|---------|
| `generalize_vars_init()` | [Noriben.py:356-395]() | Initialize environment variable mapping |
| `generalize_var()` | [Noriben.py:397-412]() | Apply generalization to a path string |
| `read_config()` | [Noriben.py:225-271]() | Load configuration including `generalize_paths` |

### Global Variables

| Variable | Location | Purpose |
|----------|----------|---------|
| `path_general_list` | [Noriben.py:185]() | Stores environment variable mappings |
| `config['generalize_paths']` | [Noriben.py:178]() | Configuration flag |

### Usage Sites in parse_csv()

| Event Type | Code Location | Description |
|------------|---------------|-------------|
| Process Create | [Noriben.py:890-891]() | Generalize command line |
| CreateFile (folder) | [Noriben.py:907-908]() | Generalize folder path |
| CreateFile (file) | [Noriben.py:925-926]() | Generalize file path (post-hash) |
| CreateFile (missing) | [Noriben.py:937-938]() | Generalize path when file no longer exists |
| DeleteFile | [Noriben.py:950-951]() | Generalize deleted file path |
| RenameFile | [Noriben.py:962-964]() | Generalize both source and destination |

**Sources:** [Noriben.py:356-412](), [Noriben.py:850-1072]()

---

# Page: Re-analyzing Existing Logs

# Re-analyzing Existing Logs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Noriben.py](Noriben.py)

</details>



## Purpose and Scope

This page documents Noriben's capability to re-process previously captured Procmon logs without re-executing malware. The `--csv` and `--pml` command-line flags allow analysts to apply updated filters, YARA rules, VirusTotal queries, or configuration settings to existing analysis data.

For information about initial capture and analysis workflows, see [Quick Start - Manual Analysis](#2.2). For batch processing of multiple samples, see [Batch Processing](#8.1).

---

## Overview

Noriben supports re-analysis of two types of previously captured logs:

| Log Type | Flag | File Extension | Re-processing Capabilities |
|----------|------|----------------|----------------------------|
| **PML (Process Monitor Log)** | `--pml` | `.pml` | Full re-conversion and re-analysis with updated filters and integrations |
| **CSV (Converted Log)** | `--csv` | `.csv` | Re-analysis with updated approvelists, YARA rules, VirusTotal queries, and path generalization |

Re-analysis is particularly useful when:
- Configuration settings have changed (e.g., new approvelist entries)
- YARA rules have been updated
- VirusTotal API access becomes available
- Different hash types are needed
- Path generalization settings need adjustment
- Output format requirements change

**Sources:** [Noriben.py:1174-1175](), [Noriben.py:1298-1356]()

---

## Re-analysis Workflow

```mermaid
flowchart TD
    EXISTING["Existing Log Files"]
    PML["PML File<br/>(Binary Procmon Log)"]
    CSV["CSV File<br/>(Converted Log)"]
    
    EXISTING --> PML
    EXISTING --> CSV
    
    PML --> PML_CMD["noriben.py --pml file.pml"]
    CSV --> CSV_CMD["noriben.py --csv file.csv"]
    
    PML_CMD --> CONVERT["process_pml_to_csv()<br/>Convert PML to CSV"]
    CONVERT --> PARSE["parse_csv()<br/>Apply Filters & Enrichment"]
    
    CSV_CMD --> PARSE
    
    PARSE --> YARA["yara_filescan()<br/>Apply YARA Rules"]
    PARSE --> VT["virustotal_query_hash()<br/>Query VirusTotal"]
    PARSE --> FILTER["approvelist_scan()<br/>Apply Filters"]
    PARSE --> GENERALIZE["generalize_var()<br/>Path Generalization"]
    
    YARA --> OUTPUT["Output Generation"]
    VT --> OUTPUT
    FILTER --> OUTPUT
    GENERALIZE --> OUTPUT
    
    OUTPUT --> TXT["TXT Report"]
    OUTPUT --> CSV_OUT["CSV Report"]
    OUTPUT --> TIMELINE["Timeline CSV"]
    
    style PML_CMD fill:#e1f5ff
    style CSV_CMD fill:#e1f5ff
    style PARSE fill:#ffe1e1
    style OUTPUT fill:#e1ffe1
```

**Sources:** [Noriben.py:1298-1356](), [Noriben.py:774-803](), [Noriben.py:850-1153]()

---

## PML Re-analysis (`--pml`)

PML files are Procmon's native binary log format. Re-analyzing a PML file performs a complete conversion and processing cycle.

### Command Syntax

```bash
python Noriben.py --pml <path_to_pml_file> [options]
```

### Processing Steps

When re-analyzing a PML file, Noriben executes the following sequence:

```mermaid
sequenceDiagram
    participant User
    participant Noriben as Noriben.py
    participant Procmon as procmon.exe
    participant FS as File System
    
    User->>Noriben: --pml existing.pml
    activate Noriben
    
    Noriben->>Noriben: read_config()<br/>Load configuration
    Noriben->>Noriben: file_exists(args.pml)<br/>Validate PML file
    
    Noriben->>Procmon: process_pml_to_csv()<br/>/OpenLog /SaveAs
    activate Procmon
    Note over Procmon: Apply PMC filters<br/>if specified
    Procmon->>FS: Write CSV file
    deactivate Procmon
    
    Noriben->>FS: Read CSV file
    Noriben->>Noriben: parse_csv()<br/>Filter & Enrich
    
    loop For each event
        Noriben->>Noriben: approvelist_scan()<br/>Apply filters
        opt If file event
            Noriben->>Noriben: hash_file()<br/>Calculate hash
            Noriben->>Noriben: yara_filescan()<br/>YARA scan
            Noriben->>Noriben: virustotal_query_hash()<br/>VT query
        end
        opt If generalize_paths enabled
            Noriben->>Noriben: generalize_var()<br/>Generalize paths
        end
    end
    
    Noriben->>FS: Write TXT report
    Noriben->>FS: Write Timeline CSV
    Noriben->>User: open_file_with_assoc()<br/>Open report
    deactivate Noriben
```

### Code Entry Point

The PML re-analysis logic is implemented in [Noriben.py:1298-1331]():

```python
if args.pml:
    if file_exists(args.pml):
        # Reparse an existing PML
        pml_basename = os.path.splitext(os.path.basename(args.pml))[0]
        csv_file = os.path.join(config['output_folder'], pml_basename + '.csv')
        txt_file = os.path.join(config['output_folder'], pml_basename + '.' + config['txt_extension'])
        timeline_file = os.path.join(config['output_folder'], pml_basename + '_timeline.csv')
        
        process_pml_to_csv(procmonexe, args.pml, pmc_file, csv_file)
        parse_csv(csv_file, report, timeline)
```

### Key Functions

| Function | Location | Purpose |
|----------|----------|---------|
| `process_pml_to_csv()` | [Noriben.py:774-803]() | Invokes Procmon to convert PML to CSV format |
| `parse_csv()` | [Noriben.py:850-1153]() | Parses CSV, applies filters, enriches data |
| `file_exists()` | [Noriben.py:665-676]() | Validates input file existence |

**Sources:** [Noriben.py:1298-1331](), [Noriben.py:774-803]()

---

## CSV Re-analysis (`--csv`)

CSV files are Procmon logs already converted to comma-separated format. Re-analyzing a CSV file skips the conversion step and proceeds directly to parsing and enrichment.

### Command Syntax

```bash
python Noriben.py --csv <path_to_csv_file> [options]
```

### Processing Steps

```mermaid
flowchart LR
    INPUT["CSV File<br/>(Pre-converted)"]
    VALIDATE["file_exists()<br/>Validate CSV"]
    PARSE["parse_csv()<br/>Line-by-line Processing"]
    
    subgraph "Event Processing"
        READ["csv.DictReader<br/>Read CSV rows"]
        FILTER["approvelist_scan()<br/>Apply Filters"]
        HASH["hash_file()<br/>Calculate Hashes"]
        YARA["yara_filescan()<br/>YARA Scanning"]
        VT["virustotal_query_hash()<br/>VirusTotal Query"]
        PATH["generalize_var()<br/>Path Generalization"]
    end
    
    subgraph "Output Generation"
        AGGREGATE["Aggregate Events<br/>by Category"]
        FORMAT["Format Reports"]
        WRITE["Write Output Files"]
    end
    
    INPUT --> VALIDATE
    VALIDATE --> PARSE
    PARSE --> READ
    READ --> FILTER
    FILTER --> HASH
    HASH --> YARA
    YARA --> VT
    VT --> PATH
    PATH --> AGGREGATE
    AGGREGATE --> FORMAT
    FORMAT --> WRITE
    
    WRITE --> TXT["TXT Report"]
    WRITE --> CSV_OUT["CSV Report"]
    WRITE --> TIMELINE["Timeline CSV"]
```

### Code Entry Point

The CSV re-analysis logic is implemented in [Noriben.py:1333-1356]():

```python
if args.csv:
    if file_exists(args.csv):
        # Reparse an existing CSV
        csv_basename = os.path.splitext(os.path.basename(args.csv))[0]
        txt_file = os.path.join(config['output_folder'], csv_basename + '.' + config['txt_extension'])
        timeline_file = os.path.join(config['output_folder'], csv_basename + '_timeline.csv')
        
        parse_csv(args.csv, report, timeline)
```

### Performance Advantage

CSV re-analysis is significantly faster than PML re-analysis because it bypasses the PML-to-CSV conversion step performed by Procmon. This is beneficial when:
- Iterating on approvelist configurations
- Testing different YARA rule sets
- Experimenting with path generalization settings

**Sources:** [Noriben.py:1333-1356](), [Noriben.py:850-1153]()

---

## Configuration Options During Re-analysis

The following table shows which settings can be applied during re-analysis:

| Setting | PML | CSV | Configuration Method | Notes |
|---------|-----|-----|----------------------|-------|
| **Procmon PMC Filters** | ✓ | ✗ | `--filter` or `ProcmonConfiguration.PMC` | Applied during PML-to-CSV conversion |
| **Global Approvelist** | ✓ | ✓ | `Noriben.config` `[Filters]` section | Applied during CSV parsing |
| **Registry Approvelist** | ✓ | ✓ | `Noriben.config` `[Filters]` section | Applied during CSV parsing |
| **File Approvelist** | ✓ | ✓ | `Noriben.config` `[Filters]` section | Applied during CSV parsing |
| **Command Approvelist** | ✓ | ✓ | `Noriben.config` `[Filters]` section | Applied during CSV parsing |
| **Network Approvelist** | ✓ | ✓ | `Noriben.config` `[Filters]` section | Applied during CSV parsing |
| **Hash Approvelist** | ✓ | ✓ | `--hash` or `Noriben.config` | Applied during file hashing |
| **YARA Rules** | ✓ | ✓ | `--yara` or `config['yara_folder']` | Applied during file scanning |
| **VirusTotal API** | ✓ | ✓ | `config['virustotal_api_key']` | Applied during file hashing |
| **Path Generalization** | ✓ | ✓ | `config['generalize_paths']` | Applied during event output |
| **Hash Type** | ✓ | ✓ | `--hashtype` or `config['hash_type']` | Applied during file hashing |
| **Output Directory** | ✓ | ✓ | `--output` | Determines output file location |

### Code References for Configuration Loading

```mermaid
graph TB
    MAIN["main()"]
    DEFAULT_CONFIG["default_config_location<br/>Noriben.config"]
    USER_CONFIG["args.config<br/>User-specified config"]
    
    MAIN --> READ_CONFIG["read_config()"]
    DEFAULT_CONFIG --> READ_CONFIG
    USER_CONFIG -.->|Optional Override| READ_CONFIG
    
    READ_CONFIG --> PARSE_INI["configparser.ConfigParser<br/>Parse INI file"]
    PARSE_INI --> NORIBEN_SECTION["[Noriben] Section<br/>Operational Settings"]
    PARSE_INI --> FILTERS_SECTION["[Filters] Section<br/>Approvelist Definitions"]
    
    NORIBEN_SECTION --> CONFIG_DICT["config{} Dictionary"]
    FILTERS_SECTION --> APPROVELIST_VARS["global_approvelist<br/>reg_approvelist<br/>file_approvelist<br/>cmd_approvelist<br/>net_approvelist<br/>hash_approvelist"]
    
    CONFIG_DICT --> REANALYSIS["Re-analysis Functions"]
    APPROVELIST_VARS --> REANALYSIS
```

**Sources:** [Noriben.py:1196-1203](), [Noriben.py:225-272](), [Noriben.py:1264-1284]()

---

## Common Use Cases

### Use Case 1: Apply Updated Approvelist

**Scenario:** After initial analysis, you realize certain system events are cluttering the report. You want to filter them out without re-running the malware.

**Solution:**
1. Edit `Noriben.config` to add new approvelist entries
2. Re-analyze the CSV: `python Noriben.py --csv Noriben_20231115_120000.csv`

**Example:**
```ini
# Noriben.config [Filters] section
file_approvelist = 
    .*\\Windows\\Prefetch\\.*,
    .*\\Windows\\Temp\\myapp_temp_.*,
    .*\\AppData\\Local\\Microsoft\\Windows\\Explorer\\.*
```

### Use Case 2: Add YARA Rules to Existing Analysis

**Scenario:** New YARA rules are available that detect a specific malware family. You want to scan files captured in a previous analysis.

**Solution:**
1. Place YARA rules in a folder (e.g., `C:\yara_rules\`)
2. Re-analyze with YARA: `python Noriben.py --csv Noriben_20231115_120000.csv --yara C:\yara_rules\`

**Files Scanned:**
- All files referenced in `CreateFile` operations are scanned
- Results appear as `[YARA: rule_name]` annotations in the report

**Code Flow:**
```mermaid
flowchart TD
    CSV["CSV Re-analysis"]
    PARSE["parse_csv()"]
    CREATEFILE["CreateFile Event Detected"]
    EXISTS["File Still Exists?"]
    SCAN["yara_filescan(path, rules)"]
    MATCH["rules.match(file_path)"]
    ANNOTATE["Append [YARA: ...] to report"]
    
    CSV --> PARSE
    PARSE --> CREATEFILE
    CREATEFILE --> EXISTS
    EXISTS -->|Yes| SCAN
    EXISTS -->|No| PARSE
    SCAN --> MATCH
    MATCH --> ANNOTATE
    ANNOTATE --> PARSE
```

**Sources:** [Noriben.py:867-870](), [Noriben.py:903-905](), [Noriben.py:615-641]()

### Use Case 3: Enable VirusTotal Lookups Post-Analysis

**Scenario:** Initial analysis was performed without VirusTotal API access. After obtaining an API key, you want to enrich the report with reputation data.

**Solution:**
1. Add API key to `Noriben.config`: `virustotal_api_key = YOUR_API_KEY`
2. Re-analyze: `python Noriben.py --csv Noriben_20231115_120000.csv`

**Note:** Files must still exist on disk for hashing and VT queries. If files have been deleted, VT enrichment will not be possible.

**Code Flow:**
The VirusTotal integration is invoked during file event processing in [Noriben.py:922-923]():

```python
if use_virustotal and has_internet:
    av_hits = virustotal_query_hash(hashval, path)
```

**Sources:** [Noriben.py:1208-1212](), [Noriben.py:460-558](), [Noriben.py:922-923]()

### Use Case 4: Change Hash Type

**Scenario:** Initial analysis used MD5 hashes, but organizational policy requires SHA256.

**Solution:**
```bash
python Noriben.py --csv Noriben_20231115_120000.csv --hashtype SHA256
```

**Valid Hash Types:** `MD5`, `SHA1`, `SHA256` (defined in [Noriben.py:187]())

**Note:** This requires files to still exist on disk for re-hashing. Deleted files will show `[File no longer exists]`.

**Sources:** [Noriben.py:1224-1225](), [Noriben.py:704-721](), [Noriben.py:187]()

### Use Case 5: Apply Path Generalization

**Scenario:** You want to make IOCs portable across different Windows systems by generalizing paths with environment variables.

**Solution:**
1. Enable in `Noriben.config`: `generalize_paths = True`
2. Re-analyze: `python Noriben.py --csv Noriben_20231115_120000.csv`

**Example Transformations:**
- `C:\Users\analyst\AppData\Roaming\malware.exe` → `%AppData%\malware.exe`
- `C:\Program Files\app\file.dll` → `%ProgramFiles%\app\file.dll`
- `C:\Windows\System32\cmd.exe` → `%WinDir%\System32\cmd.exe`

**Implementation:**
Generalization is performed by [Noriben.py:397-412]() using a pre-populated list of environment variables initialized by [Noriben.py:356-395]().

**Sources:** [Noriben.py:1218-1219](), [Noriben.py:356-412](), [Noriben.py:890-891](), [Noriben.py:907-908]()

---

## Limitations and Considerations

### File System Dependencies

Re-analysis capabilities are limited by file availability:

| Operation | Requires Files on Disk | Workaround if Files Deleted |
|-----------|------------------------|----------------------------|
| **Event Filtering** | No | N/A - filters apply to CSV data |
| **Hashing** | Yes | Use existing CSV if hashes already computed |
| **YARA Scanning** | Yes | No workaround - requires file content |
| **VirusTotal Queries** | Yes (for initial hash) | Use existing CSV if hashes already computed |

### PML Conversion Behavior

When re-analyzing a PML file with `--pml`, Procmon is invoked to perform the conversion [Noriben.py:793-799]():

```python
cmdline = '"{}" /OpenLog "{}" /SaveApplyFilter /saveas "{}"'.format(procmonexe, pml_file, csv_file)
if use_pmc and file_exists(pmc_file):
    cmdline += ' /LoadConfig "{}"'.format(pmc_file)
```

**Important Notes:**
- PMC filters specified via `--filter` are applied during conversion
- PMC filters cannot be applied to CSV files (conversion already complete)
- The PML file itself is never modified; a new CSV is generated

### Output File Naming

Re-analysis generates output files based on the input filename [Noriben.py:1303-1307](), [Noriben.py:1338-1341]():

**For PML:**
```
Input:  Noriben_15_Nov_23__14_30_123456.pml
Output: Noriben_15_Nov_23__14_30_123456.txt
        Noriben_15_Nov_23__14_30_123456_timeline.csv
```

**For CSV:**
```
Input:  Noriben_15_Nov_23__14_30_123456.csv
Output: Noriben_15_Nov_23__14_30_123456.txt
        Noriben_15_Nov_23__14_30_123456_timeline.csv
```

To avoid overwriting, specify a custom output directory with `--output`.

**Sources:** [Noriben.py:1301-1307](), [Noriben.py:1336-1341](), [Noriben.py:1264-1273]()

---

## Complete Re-analysis Example

### Scenario

An analyst captured malware execution but wants to refine the analysis with:
1. Updated approvelist filters (reduce noise)
2. YARA rule scanning (detect known malware patterns)
3. Path generalization (create portable IOCs)

### Initial Capture

```bash
python Noriben.py --cmd "C:\samples\malware.exe" --timeout 60
```

**Generated Files:**
- `Noriben_15_Nov_23__14_30_123456.pml` (raw Procmon log)
- `Noriben_15_Nov_23__14_30_123456.csv` (converted log)
- `Noriben_15_Nov_23__14_30_123456.txt` (initial report)

### Configuration Updates

Edit `Noriben.config`:

```ini
[Noriben]
generalize_paths = True
yara_folder = C:\analysis\yara_rules\

[Filters]
file_approvelist = 
    .*\\Windows\\Prefetch\\.*,
    .*\\AppData\\Local\\Microsoft\\Windows\\WebCache\\.*,
    .*\\AppData\\Local\\Microsoft\\Windows\\INetCache\\.*
```

### Re-analysis Command

```bash
python Noriben.py --csv Noriben_15_Nov_23__14_30_123456.csv --output C:\analysis\refined\
```

### Output Files

```
C:\analysis\refined\
├── Noriben_15_Nov_23__14_30_123456.txt          (refined report)
├── Noriben_15_Nov_23__14_30_123456_timeline.csv (timeline)
└── Noriben_15_Nov_23__14_30_123456.log          (debug log, if --debug enabled)
```

### Report Differences

**Before Re-analysis:**
```
[CreateFile] malware.exe:1234 > C:\Users\analyst\AppData\Roaming\config.dat	[MD5: a1b2c3d4...]
[CreateFile] explorer.exe:5678 > C:\Users\analyst\AppData\Local\Microsoft\Windows\WebCache\cache.dat	[MD5: e5f6g7h8...]
```

**After Re-analysis:**
```
[CreateFile] malware.exe:1234 > %AppData%\config.dat	[SHA256: a1b2c3d4e5f6...]	[YARA: malware_family_x]
# WebCache entry filtered out by approvelist
```

**Sources:** [Noriben.py:1333-1356](), [Noriben.py:850-1153](), [Noriben.py:1083-1096]()

---

## Code Entity Reference

### Key Functions for Re-analysis

```mermaid
graph TB
    MAIN["main()<br/>Line 1156"]
    
    subgraph "Entry Points"
        PML_CHECK["if args.pml<br/>Line 1298"]
        CSV_CHECK["if args.csv<br/>Line 1333"]
    end
    
    subgraph "PML Processing"
        CONVERT["process_pml_to_csv()<br/>Line 774"]
        PROCMON["subprocess.Popen<br/>procmon.exe /OpenLog"]
    end
    
    subgraph "CSV Processing"
        PARSE["parse_csv()<br/>Line 850"]
        READER["csv.DictReader<br/>Line 874-875"]
    end
    
    subgraph "Filtering & Enrichment"
        APPROVELIST["approvelist_scan()<br/>Line 750"]
        HASH["hash_file()<br/>Line 704"]
        YARA["yara_filescan()<br/>Line 615"]
        VT["virustotal_query_hash()<br/>Line 460"]
        GENERALIZE["generalize_var()<br/>Line 397"]
    end
    
    subgraph "Output Generation"
        REPORT["report[] list<br/>Line 1191"]
        TIMELINE["timeline[] list<br/>Line 1192"]
        WRITE_TXT["codecs.open().write()<br/>Line 1317, 1346"]
        WRITE_CSV["csv.writer.writerows()<br/>Line 1322-1323"]
    end
    
    MAIN --> PML_CHECK
    MAIN --> CSV_CHECK
    
    PML_CHECK --> CONVERT
    CONVERT --> PROCMON
    PROCMON --> PARSE
    
    CSV_CHECK --> PARSE
    
    PARSE --> READER
    READER --> APPROVELIST
    APPROVELIST --> HASH
    HASH --> YARA
    YARA --> VT
    VT --> GENERALIZE
    
    GENERALIZE --> REPORT
    GENERALIZE --> TIMELINE
    
    REPORT --> WRITE_TXT
    TIMELINE --> WRITE_CSV
```

### Global Variables Used in Re-analysis

| Variable | Location | Purpose |
|----------|----------|---------|
| `config` | [Noriben.py:178]() | Dictionary containing all configuration settings |
| `global_approvelist` | [Noriben.py:179]() | List of regex patterns to filter from all event types |
| `reg_approvelist` | [Noriben.py:180]() | Registry-specific filters |
| `file_approvelist` | [Noriben.py:181]() | File operation filters |
| `cmd_approvelist` | [Noriben.py:182]() | Process execution filters |
| `net_approvelist` | [Noriben.py:183]() | Network activity filters |
| `hash_approvelist` | [Noriben.py:184]() | File hash filters |
| `path_general_list` | [Noriben.py:185]() | List of environment variable mappings for path generalization |
| `use_virustotal` | [Noriben.py:169]() | Boolean flag controlling VT integration |
| `vt_results` | [Noriben.py:170]() | Cache dictionary for VT query results |

**Sources:** [Noriben.py:166-186](), [Noriben.py:225-272](), [Noriben.py:1160-1165]()

---

## Integration with NoribenSandbox

When using the automated sandbox system (see [NoribenSandbox.py](#5.1)), re-analysis can be performed on archived reports:

```bash
# Extract report archive from sandbox
unzip _NoribenReport.zip

# Re-analyze with updated settings
python Noriben.py --csv Noriben_sample_20231115.csv --yara C:\rules\
```

For batch re-analysis across multiple reports, use [NoribenRead.py](#7.1) to search and filter events across multiple archives.

**Sources:** [Noriben.py:1298-1356]()

---

# Page: Troubleshooting and FAQ

# Troubleshooting and FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Noriben.py](Noriben.py)
- [NoribenSandbox.py](NoribenSandbox.py)
- [README.md](README.md)
- [images/noriben_logo.png](images/noriben_logo.png)

</details>



This page provides troubleshooting guidance for common issues encountered when using Noriben, including error codes, configuration problems, VM integration issues, and debugging techniques. It covers both manual analysis with [Noriben.py](#3) and automated sandbox operations with [NoribenSandbox.py](#5.1).

For information about configuring Noriben settings, see [Configuration System](#4). For VM lifecycle management details, see [VM Lifecycle Management](#5.2).

---

## Error Code Reference

Noriben uses a standardized error code system defined in `noriben_errors` dictionaries. Understanding these codes is essential for diagnosing execution failures.

### Error Code Table

| Code | Error Message | Component | Common Causes |
|------|---------------|-----------|---------------|
| 0 | Successful execution | Both | No error occurred |
| 1 | PML file was not found | Noriben.py | Procmon didn't create output file, destructive malware deleted it |
| 2 | Unable to find procmon.exe | Noriben.py | Procmon not in PATH or configured path |
| 3 | Unable to create output directory | Noriben.py | Insufficient permissions, invalid path |
| 4 | Windows refusing execution based upon permissions | Noriben.py | Running without admin rights, UAC blocking |
| 5 | Could not create CSV | Noriben.py | Procmon conversion failed, disk full |
| 6 | Could not find malware file | Noriben.py | Invalid file path specified |
| 7 | Error converting PML to CSV | Noriben.py | Corrupted PML file, Procmon process failed |
| 8 | Error creating PML | Noriben.py | Procmon failed to launch or write backing file |
| 9 | Unknown error | Both | Unhandled exception occurred |
| 10 | Invalid arguments given | Noriben.py | Incorrect command-line syntax |
| 11 | Missing Python module | Both | Required dependency not installed |
| 12 | Error in host module configuration | Both | Malformed Noriben.config file |
| 13 | Required file not found | NoribenSandbox.py | Missing VMX, malware file, or other required file |
| 14 | Configuration issue | Both | Invalid configuration values |
| 50 | General error | Both | Catch-all for unexpected errors |

**Error Code Lookup Flow**

```mermaid
flowchart TD
    ERROR["Error Occurs"] --> CHECK{"Check Return Code"}
    CHECK --> CODE0["Code 0"] --> SUCCESS["Execution Successful"]
    CHECK --> CODE1_8["Codes 1-8"] --> PROCMON_ISSUE["Procmon-Related Issue"]
    CHECK --> CODE9_14["Codes 9-14"] --> CONFIG_ISSUE["Configuration/Setup Issue"]
    CHECK --> CODE50["Code 50"] --> GENERAL["General Exception"]
    
    PROCMON_ISSUE --> PROC_CHECK{"Check Procmon"}
    PROC_CHECK --> PROC_EXISTS["Verify procmon.exe path"]
    PROC_CHECK --> PROC_PERMS["Check admin permissions"]
    PROC_CHECK --> PROC_FILES["Verify PML/CSV files"]
    
    CONFIG_ISSUE --> CONF_CHECK{"Check Configuration"}
    CONF_CHECK --> CONF_FILE["Validate Noriben.config syntax"]
    CONF_CHECK --> CONF_DEPS["Verify Python dependencies"]
    CONF_CHECK --> CONF_PATHS["Check file paths"]
    
    GENERAL --> DEBUG["Enable debug mode<br/>Review logs"]
```

**Sources:** [Noriben.py:191-222](), [NoribenSandbox.py:46-83]()

---

## Common Issues by Category

### Configuration Issues

#### Missing or Invalid Noriben.config

**Symptom:** Error code 12, exception when starting

**Diagnosis:**
- [Noriben.py:225-271]() parses configuration using `configparser`
- Syntax errors in INI format cause `MissingSectionHeaderError` at [Noriben.py:264-266]()

**Solution:**
1. Verify file exists in script directory or specified path
2. Check for proper `[Noriben]` and `[Filters]` section headers
3. Ensure no missing `=` signs in key-value pairs
4. Validate UTF-8 encoding (required at [Noriben.py:241]())

**Example Valid Configuration Structure:**
```
[Noriben]
procmon = Procmon.exe
timeout_seconds = 30
debug = False

[Filters]
global_approvelist = explorer.exe,chrome.exe
```

#### Python Module Dependencies

**Symptom:** Error code 11, ImportError messages

**Missing Module Matrix:**

| Module | Import Location | Required For | Optional |
|--------|----------------|--------------|----------|
| `configparser` | [Noriben.py:161-164]() | Configuration parsing | No |
| `yara` | [Noriben.py:144-149]() | YARA signature scanning | Yes |
| `requests` | [Noriben.py:152-158]() | VirusTotal integration | Yes |
| `magic` | [NoribenSandbox.py:43]() | File type detection | No (sandbox) |
| `pyautogui` | [Noriben.py:285-287]() | Human emulation | Yes |

**Solution:**
```bash
# Core dependencies
pip install configparser

# Optional dependencies
pip install yara-python requests python-magic pyautogui
```

**Sources:** [Noriben.py:143-165](), [NoribenSandbox.py:43]()

---

### Procmon Integration Issues

#### Procmon Not Found (Error Code 2)

**Symptom:** Script terminates immediately with "Unable to find procmon.exe"

**Diagnosis Flow:**

```mermaid
flowchart TD
    START["check_procmon() called"] --> CONFIG["Read config['procmon']"]
    CONFIG --> CHECK1["file_exists(procmon_exe)"]
    
    CHECK1 -->|Yes| FOUND["Return path"]
    CHECK1 -->|No| CHECK2["Search PATH environment"]
    
    CHECK2 -->|Found| FOUND
    CHECK2 -->|Not Found| CHECK3["Search script_cwd"]
    
    CHECK3 -->|Found| FOUND
    CHECK3 -->|Not Found| ERROR["Return empty string"]
    
    ERROR --> TERMINATE["terminate_self(2)"]
```

**Solution:**
1. Verify Procmon executable exists at configured path
2. Check `procmon` setting in Noriben.config
3. Place Procmon.exe in script directory
4. Ensure using correct architecture (Procmon.exe vs Procmon64.exe)

**Sources:** [Noriben.py:679-701]()

#### PML File Not Created (Error Code 8)

**Symptom:** Procmon appears to run but no PML file generated

**Common Causes:**
- Insufficient disk space
- Anti-malware blocking Procmon driver installation
- Corrupted Procmon installation
- Running in incompatible Windows environment (e.g., Windows PE)

**Debug Commands:**

At [Noriben.py:819-823](), Procmon is launched with:
```
procmon.exe /BackingFile "path\to.pml" /Quiet /Minimized [/LoadConfig "filter.pmc"]
```

**Troubleshooting Steps:**
1. Run Procmon manually to verify driver installation
2. Check Event Viewer for driver loading errors
3. Ensure running with Administrator privileges
4. Verify backing file path is writable

#### PML to CSV Conversion Fails (Error Code 7)

**Symptom:** PML file exists but CSV conversion fails

**Process:** [Noriben.py:774-803]() executes:
```
procmon.exe /OpenLog "file.pml" /SaveApplyFilter /saveas "file.csv"
```

**Common Issues:**
- PML file corrupted by destructive malware
- Procmon process timeout (handled at [Noriben.py:844-847]())
- Insufficient memory for large PML files
- Disk space exhausted during conversion

**Solution:**
1. Try opening PML manually in Procmon GUI
2. Increase timeout if large file (default 600 seconds at [Noriben.py:844]())
3. Check available disk space
4. Re-run analysis with shorter timeout to reduce PML size

**Sources:** [Noriben.py:774-848]()

---

### VM Automation Issues

#### VM Snapshot Not Found

**Symptom:** Error during revert operation, "Possible unknown snapshot"

**Affected Code:** [NoribenSandbox.py:203-230]()

**Hypervisor-Specific Handling:**

```mermaid
flowchart LR
    subgraph VMware
        VMW_REVERT["vmrun -T ws revertToSnapshot"] --> VMW_CHECK{"Return Code"}
        VMW_CHECK -->|0| VMW_SUCCESS["Snapshot Found"]
        VMW_CHECK -->|Non-zero| VMW_ERROR["Invalid Snapshot Name"]
    end
    
    subgraph VirtualBox
        VBOX_POWEROFF["VBoxManage controlvm poweroff"] --> VBOX_RESTORE["VBoxManage snapshot restore"]
        VBOX_RESTORE --> VBOX_CHECK{"Return Code"}
        VBOX_CHECK -->|0| VBOX_SUCCESS["Snapshot Found"]
        VBOX_CHECK -->|1| VBOX_NORMAL["VM Not Running<br/>(Normal)"]
        VBOX_CHECK -->|Other| VBOX_ERROR["Invalid Snapshot"]
    end
```

**Solution:**
1. List available snapshots:
   - VMware: `vmrun listSnapshots vm.vmx`
   - VirtualBox: `VBoxManage snapshot {UUID} list`
2. Update `vm_snapshot` in Noriben.config with exact name
3. Note: VirtualBox requires UUID instead of VM name
4. Snapshot names with spaces must be quoted in config

#### File Copy Operations Fail

**Symptom:** Errors when copying malware or retrieving reports

**VMware Copy Command:** [NoribenSandbox.py:249-263]()
```
vmrun -gu USER -gp PASS copyFileFromHostToGuest vmx.vmx "source" "dest"
```

**VirtualBox Copy Command:** [NoribenSandbox.py:254-257]()
```
VBoxManage guestcontrol UUID copyto --username USER --password PASS "source" "dest"
```

**Common Issues:**

| Issue | Diagnosis | Solution |
|-------|-----------|----------|
| Guest not fully booted | VM startup incomplete | Add sleep delay after VM start |
| VMware Tools not installed | Guest integration unavailable | Install/update VMware Tools |
| VirtualBox Guest Additions not installed | Guest control unavailable | Install Guest Additions |
| Incorrect credentials | Authentication failed | Verify `vm_user` and `vm_pass` in config |
| Path with spaces | Command parsing error | Ensure paths quoted in config |
| Windows network profile | Network location awareness blocks | Set network to Private |

**Debugging Path Issues:**

At [NoribenSandbox.py:180-199](), paths are constructed as:
```python
guest_noriben_path = os.path.expanduser(config['guest_noriben_path'].format(config['vm_user']))
guest_noriben_path_script = '{}\\{}'.format(guest_noriben_path, 'Noriben.py')
```

Verify path resolution with `--debug` flag.

**Sources:** [NoribenSandbox.py:203-263](), [NoribenSandbox.py:279-333]()

#### Guest VM Execution Fails

**Symptom:** VM powers on but Noriben doesn't execute

**Execution Command Structure:** [NoribenSandbox.py:359-383]()

**VMware:**
```
vmrun -T ws -gu USER -gp PASS runProgramInGuest vmx -activeWindow -interactive "python.exe" "Noriben.py" -t 300 --headless --output "C:\path"
```

**VirtualBox:**
```
VBoxManage guestcontrol UUID start --username USER --password USER --exe "python.exe" -- "Noriben.py" -t 300 --headless --output "C:\path"
```

**Troubleshooting Decision Tree:**

```mermaid
flowchart TD
    FAIL["Guest Execution Fails"] --> CHECK_VM{"VM Booted?"}
    
    CHECK_VM -->|No| BOOT["Increase wait time<br/>after VM start"]
    CHECK_VM -->|Yes| CHECK_PYTHON{"Python installed?"}
    
    CHECK_PYTHON -->|No| INSTALL_PY["Install Python in guest<br/>Update guest_python_path"]
    CHECK_PYTHON -->|Yes| CHECK_NORIBEN{"Noriben.py exists?"}
    
    CHECK_NORIBEN -->|No| COPY["Use --update flag<br/>or copy manually"]
    CHECK_NORIBEN -->|Yes| CHECK_PERMS{"Admin permissions?"}
    
    CHECK_PERMS -->|No| FIX_PERMS["Disable UAC<br/>or run as admin"]
    CHECK_PERMS -->|Yes| CHECK_PROCMON{"Procmon installed?"}
    
    CHECK_PROCMON -->|No| INSTALL_PM["Copy Procmon to guest"]
    CHECK_PROCMON -->|Yes| CHECK_NETWORK{"Network access needed?"}
    
    CHECK_NETWORK -->|Yes| FIX_NET["Check firewall<br/>Verify network adapter"]
    CHECK_NETWORK -->|No| DEBUG["Enable debug mode<br/>Check guest logs"]
```

**Sources:** [NoribenSandbox.py:359-389]()

---

### External Service Integration Issues

#### VirusTotal API Failures

**Symptom:** VT queries fail or timeout

**Integration Code:** [Noriben.py:460-557]()

**Rate Limiting Handling:**

At [Noriben.py:514-517](), HTTP 204 responses trigger:
```python
if http_response.status_code == 204:
    print('[!] VirusTotal Rate Limit Exceeded. Sleeping for 60 seconds.')
    time.sleep(60)
    return virustotal_query_hash(hashval, path)  # Retry
```

**Common Issues:**

| Status Code | Meaning | Handled At | Solution |
|-------------|---------|------------|----------|
| 204 | Rate limit exceeded | [Noriben.py:514-517]() | Automatic retry after 60s |
| 404 | File not found | [Noriben.py:519-525]() | Automatic upload attempted |
| 200 | Success | [Noriben.py:527-553]() | Parse response |
| Connection error | Network failure | [Noriben.py:510-512]() | Returns empty string |

**VT Queuing:** When `response_code == -2` (queued for analysis), [Noriben.py:533-536]() waits 30 seconds and retries.

**Disabling VT:**
- Remove `virustotal_api_key` from Noriben.config
- Set `use_virustotal = False` (determined at [Noriben.py:169]())

**Sources:** [Noriben.py:434-557]()

#### YARA Rule Errors

**Symptom:** "Syntax Error found in YARA file" messages

**Rule Loading Process:**

```mermaid
flowchart TD
    START["yara_import_rules(path)"] --> LIST["List .yar files in folder"]
    LIST --> CHECK["yara_rule_check(yara_files)"]
    
    CHECK --> COMPILE{"For each rule:<br/>yara.compile(filepath)"}
    COMPILE -->|Success| VALID["Add to valid_rules"]
    COMPILE -->|SyntaxError| LOG["log_debug() error<br/>Skip file"]
    
    VALID --> COMPILE_ALL["yara.compile(filepaths)"]
    LOG --> COMPILE_ALL
    
    COMPILE_ALL -->|Success| RULES["Return rules object"]
    COMPILE_ALL -->|Error| DISABLE["Disable YARA scanning"]
```

**Error Handling:** [Noriben.py:560-612]()
- Individual file syntax errors are caught and logged
- Script continues with remaining valid rules
- All syntax errors disable YARA entirely

**Common YARA Issues:**
- Incompatible YARA rule version
- Missing module dependencies in rules
- Invalid regular expressions
- Encoding issues in rule files

**Solution:**
1. Test rules with `yara-python` directly
2. Update to compatible YARA version
3. Remove or fix offending rule file
4. Check YARA module availability

**File Scanning:** [Noriben.py:615-640]() scans on `CreateFile` events

**Sources:** [Noriben.py:560-640]()

---

## Debugging Techniques

### Debug Mode

**Enabling Debug Output:**

| Method | Syntax | Scope |
|--------|--------|-------|
| Noriben.config | `debug = True` | Persistent |
| Command line | `--debug` or `-d` | Single run |
| NoribenSandbox | `--debug` or `-d` | Host operations |

**Debug Logging System:**

```mermaid
flowchart TD
    LOG_CALL["log_debug(msg, override)"] --> CHECK_DEBUG{"config['debug']<br/>or override?"}
    
    CHECK_DEBUG -->|No| SKIP["Skip logging"]
    CHECK_DEBUG -->|Yes| CHECK_FILE{"debug_file set?"}
    
    CHECK_FILE -->|No| BUFFER["Append to<br/>debug_messages[]"]
    CHECK_FILE -->|Yes| CHECK_BUFFER{"debug_messages<br/>has items?"}
    
    CHECK_BUFFER -->|Yes| INIT["Initialize logging.basicConfig"]
    INIT --> WRITE_BUFFER["Write buffered messages"]
    WRITE_BUFFER --> CLEAR["Clear debug_messages"]
    CLEAR --> WRITE_MSG["logging.debug(msg)"]
    
    CHECK_BUFFER -->|No| WRITE_MSG
```

**Debug Output Locations:**
- Standard output (console)
- Debug log file: `Noriben_<timestamp>_debug.txt` at [Noriben.py:1147-1150]()
- VT dump file: `Noriben_<timestamp>.vt.json` at [Noriben.py:1139-1144]()

**Sources:** [Noriben.py:321-354](), [Noriben.py:1139-1150]()

### Troubleshoot Mode

**Purpose:** Pause execution on exit to view error messages before window closes

**Enabling:** [Noriben.py:58-59]()
```python
# --troubleshoot option to pause the program upon exit
```

**Functionality:** [Noriben.py:315-318]()
```python
if config['troubleshoot']:
    errormsg = '[*] Configured to pause for troubleshooting. Press enter to close Noriben.'
    input(errormsg)
sys.exit(error)
```

**Use Cases:**
- Running from batch files or shortcuts
- Automated execution where console window closes immediately
- Capturing error messages before termination

### Re-analyzing Existing Data

**Symptom:** Need to adjust filters or test new YARA rules without re-executing malware

**CSV Re-analysis:** [Noriben.py:1174-1175]()
```bash
python Noriben.py --csv existing_file.csv
```

**PML Re-analysis:** [Noriben.py:1176-1177]()
```bash
python Noriben.py --pml existing_file.pml
```

**Process Flow:**

```mermaid
flowchart LR
    PML["Existing PML File"] --> CONVERT["process_pml_to_csv()"]
    CONVERT --> CSV["CSV File"]
    
    CSV --> PARSE["parse_csv()"]
    CSV_DIRECT["Existing CSV File"] --> PARSE
    
    PARSE --> FILTER["Apply Current Filters"]
    FILTER --> ENRICH["YARA + VT Enrichment"]
    ENRICH --> REPORT["Generate Reports"]
```

**Benefits:**
- Test filter modifications without malware execution
- Add YARA rules to existing analysis
- Update VirusTotal results for files that were queued
- Generate reports with different output options

**Sources:** [Noriben.py:1174-1177](), [Noriben.py:1241-1270]()

### Manual Intervention with --dontrun

**Purpose:** Stage VM and files without executing malware

**NoribenSandbox Usage:** [NoribenSandbox.py:604-605]()
```bash
python NoribenSandbox.py --file malware.exe -x
```

**Behavior:** [NoribenSandbox.py:183-189]()
- Copies malware to guest
- Launches Noriben without `--cmd` parameter
- Noriben monitors but doesn't execute anything
- Analyst can manually run malware with debugger attached

**Even More Control - --dontrunanything:** [NoribenSandbox.py:606-607]()
```bash
python NoribenSandbox.py --file malware.exe -xx
```

At [NoribenSandbox.py:337-339](), this stops execution before Noriben runs, allowing complete manual control.

**Sources:** [NoribenSandbox.py:183-189](), [NoribenSandbox.py:337-339](), [NoribenSandbox.py:604-607]()

---

## Platform-Specific Issues

### Windows-Specific

#### UAC and Permissions (Error Code 4)

**Symptom:** "Windows is refusing execution based upon permissions"

**Procmon Requirement:** Must run with Administrator privileges to load kernel driver

**Solutions:**
1. Run PowerShell/CMD as Administrator
2. Disable UAC (requires reboot)
3. Configure script to auto-elevate (not recommended for security)

#### Path with Spaces Issues

**Affected Operations:**
- Procmon command-line invocation
- File path parsing in CSV
- VMware/VirtualBox command construction

**Handling:** Paths are quoted at:
- [Noriben.py:793](): `'"{}" /OpenLog "{}"'`
- [NoribenSandbox.py:251](): `'"{}" -gu {} -gp {} copyFileFromHostToGuest'`

### macOS Host Issues

**NoribenSandbox.sh:** [NoribenSandbox.sh]() provides shell-based automation for macOS

**Common Issues:**
- VMware Fusion path differences from Workstation
- `vmrun` location not in PATH
- Case-sensitive filesystem affecting path resolution
- Permission issues with copied files

**VMware Fusion vmrun Location:**
```
/Applications/VMware Fusion.app/Contents/Library/vmrun
```

### Linux Host Issues

**Python Version:** Requires Python 3 (checked at [Noriben.py:1169-1171]())

**VMware Workstation Linux:**
- `vmrun` typically in `/usr/bin/vmrun` or `/usr/local/bin/vmrun`
- May require `vmware-vix` package installation

**VirtualBox Linux:**
- `VBoxManage` in `/usr/bin/VBoxManage`
- Guest Additions version must match host VirtualBox version

---

## Frequently Asked Questions

### Configuration and Setup

**Q: Where should I place Noriben.config?**

A: The configuration file is searched in order:
1. Path specified by `--config` argument
2. Script directory (same folder as Noriben.py)
3. Current working directory

Verified at [Noriben.py:1178-1187]() and [NoribenSandbox.py:632-642]()

**Q: Can I use Noriben without a configuration file?**

A: No. Since version 2.0, Noriben.config is required. The script will terminate with error code 12 if not found.

**Q: Do I need a VirusTotal API key?**

A: No. VirusTotal integration is optional. If `virustotal_api_key` is not set or `virustotal.api` file doesn't exist, VT queries are simply skipped.

**Q: How do I disable specific features?**

A: Set these in Noriben.config:
- YARA scanning: Leave `yara_folder` empty or set to non-existent path
- VirusTotal: Remove `virustotal_api_key`
- Path generalization: `generalize_paths = False`
- Debug output: `debug = False`

### Execution Issues

**Q: Why does Procmon capture too much noise?**

A: Two filtering stages exist:
1. **Capture-time filtering:** ProcmonConfiguration.pmc (see [Procmon Filter Configuration](#4.3))
2. **Post-processing filtering:** Approvelist in Noriben.config (see [Approvelist System](#4.2))

For cleaner output, customize both filter levels.

**Q: How long should timeout be?**

A: Depends on malware type:
- Simple droppers: 30-60 seconds
- Complex malware with C2: 300+ seconds (5 minutes)
- Ransomware: 60-120 seconds

Configured at `timeout_seconds` in Noriben.config or `-t` flag.

**Q: Can I interrupt execution early?**

A: Yes. Press Ctrl+C when running Noriben.py manually. In automated mode with `-t`, execution stops after timeout.

At [Noriben.py:1299-1305](), Ctrl+C is caught and Procmon is terminated gracefully.

**Q: What if malware deletes Noriben or Procmon during execution?**

A: Version 1.7.2+ includes protective checks:
- [Noriben.py:1312-1326]() verifies PML and PMC files still exist between timeout checks
- If files are deleted, analysis terminates with appropriate error
- Consider using VM snapshots to revert destructive changes

### VM Automation

**Q: Which hypervisor should I use?**

A: Both VMware and VirtualBox are supported:

| Feature | VMware | VirtualBox |
|---------|--------|------------|
| Maturity | More stable | Newer implementation |
| Snapshot handling | Direct revert | Requires poweroff first |
| Screenshot capture | Yes | No |
| Cross-platform | Windows, macOS, Linux | Windows, macOS, Linux |
| License | Commercial (Workstation/Fusion) | Open source |

Specify with `--vbox` flag or set `vm_hypervisor = vbox` in config.

**Q: Can I use snapshots with spaces in names?**

A: Yes. Ensure the name is quoted in the configuration file and command line. Fixed in version 1.2.1 at [NoribenSandbox.py:17-18]()

**Q: How do I automate multiple samples?**

A: Use `--dir` with optional `--recursive`:
```bash
python NoribenSandbox.py --dir /path/to/malware --recursive --skip
```

The `--skip` flag at [NoribenSandbox.py:746-748]() avoids re-running samples that already have `_NoribenReport.zip` files.

**Q: Why does --update fail to copy files?**

A: Common causes:
- `host_noriben_path` not set in config
- VMware Tools / Guest Additions not installed
- Incorrect guest path format
- Guest VM not fully booted

Debug at [NoribenSandbox.py:268-333]()

### Output and Analysis

**Q: Why are there no network events in the report?**

A: Possible reasons:
1. Malware didn't generate network traffic
2. Network adapter disabled in VM
3. Windows Firewall blocking connections
4. Procmon filter excluding network operations (check ProcmonConfiguration.pmc)
5. Network approvelist too aggressive

Network parsing at [Noriben.py:1025-1067]()

**Q: Can I modify reports after generation?**

A: Yes. Use `--csv` to re-process with updated:
- Approvelist filters
- YARA rules
- VirusTotal results (for previously queued files)
- Path generalization settings

**Q: What's the difference between TXT and CSV reports?**

A: Three output formats are generated:
- **TXT:** Human-readable, categorized by event type
- **CSV:** Machine-parsable, all events with timestamps
- **Timeline CSV:** Chronological view of all events

See [Report Formats](#6.1) for details.

**Q: How do I search across multiple reports?**

A: Use NoribenRead.py (see [NoribenRead.py](#7.1)):
```bash
python NoribenRead.py --dir /reports --txt "evil.exe"
```

### Performance and Limits

**Q: Why does conversion take so long?**

A: PML to CSV conversion time scales with capture duration:
- 1 minute capture: ~10-30 seconds conversion
- 5 minute capture: ~60-180 seconds conversion
- 10+ minute capture: Several minutes conversion

Timeout protection at [Noriben.py:844]() (default 600 seconds / 10 minutes)

**Q: What's the maximum file size for analysis?**

A: No hard limit, but practical constraints:
- Large PML files (>5GB) may cause memory issues during conversion
- CSV parsing loads line-by-line at [Noriben.py:874-875]() to handle large files
- VM disk space must accommodate PML, CSV, and ZIP outputs

**Q: Can I reduce output size?**

A: Yes:
1. Shorter timeout reduces capture volume
2. More aggressive approvelist filters
3. Use ProcmonConfiguration.pmc to filter at capture time
4. Disable YARA/VT to reduce report metadata

**Q: How many samples can I process in batch mode?**

A: Limited by:
- Disk space for reports
- Time constraints (each sample takes `timeout_seconds` + overhead)
- Error tolerance: [NoribenSandbox.py:742-744]() stops after `error_tolerance` failures (default 5)

**Error Tolerance Mechanism:**

```mermaid
flowchart TD
    START["Process Sample"] --> EXECUTE["run_file()"]
    EXECUTE --> CHECK{"Return Code = 0?"}
    
    CHECK -->|Yes| NEXT["Process Next Sample"]
    CHECK -->|No| INCREMENT["error_count += 1"]
    
    INCREMENT --> THRESHOLD{"error_count >=<br/>error_tolerance?"}
    THRESHOLD -->|No| NEXT
    THRESHOLD -->|Yes| STOP["Exit with code 100"]
```

**Sources:** [NoribenSandbox.py:742-744]()

---

## Error Resolution Quick Reference

**Quick Diagnosis Table:**

| Symptom | Most Likely Cause | Check | Fix |
|---------|-------------------|-------|-----|
| Immediate exit with code 2 | Procmon not found | Path to procmon.exe | Install Procmon, update config |
| No PML file created | Permission denied | Admin rights | Run as Administrator |
| CSV conversion timeout | Large PML file | File size | Reduce timeout, increase conversion timeout |
| VM won't start | Snapshot not found | Snapshot name | List snapshots, update config |
| File copy fails | Guest tools missing | VMware Tools / GA | Install guest integration tools |
| No output files | Wrong output path | `output_folder` config | Create directory, fix path |
| Empty network section | Firewall blocking | Windows Firewall | Disable temporarily or add rules |
| YARA errors | Incompatible rules | YARA version | Update rules or disable YARA |
| VT rate limit | Too many queries | API tier | Wait or upgrade API key |
| Error code 12 | Bad config syntax | Noriben.config format | Validate INI syntax |

---

**Sources:** [Noriben.py:191-318](), [Noriben.py:679-848](), [Noriben.py:1156-1326](), [NoribenSandbox.py:46-125](), [NoribenSandbox.py:160-443](), [NoribenSandbox.py:576-765]()

---

# Page: Architecture Reference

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

# Page: Core Data Structures

# Core Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Noriben.py](Noriben.py)

</details>



## Purpose and Scope

This page documents the fundamental data structures used throughout Noriben.py's core analysis engine. These structures manage configuration state, filtering rules, output collection, error handling, and caching. Understanding these data structures is essential for comprehending how Noriben processes Procmon events and generates reports.

For information about how these structures are populated during the analysis pipeline, see [Analysis Pipeline](#3.2). For details on how filtering lists are configured, see [Approvelist System](#4.2).

---

## Data Structure Organization

Noriben employs three categories of data structures:

1. **State Management**: Global variables tracking execution state, timing, and configuration
2. **Filtering and Processing**: Lists and dictionaries that control which events to include/exclude
3. **Output Accumulation**: Lists that collect processed events for final report generation

```mermaid
graph TB
    subgraph "State Management"
        CONFIG["config<br/>(dict)"]
        SCRIPT_CWD["script_cwd<br/>(string)"]
        DEBUG_FILE["debug_file<br/>(string)"]
        TIME_VARS["time_exec<br/>time_process<br/>(floats)"]
    end
    
    subgraph "Filtering Structures"
        GLOBAL_AL["global_approvelist<br/>(list)"]
        REG_AL["reg_approvelist<br/>(list)"]
        FILE_AL["file_approvelist<br/>(list)"]
        CMD_AL["cmd_approvelist<br/>(list)"]
        NET_AL["net_approvelist<br/>(list)"]
        HASH_AL["hash_approvelist<br/>(list)"]
        PATH_GEN["path_general_list<br/>(list of pairs)"]
    end
    
    subgraph "Output Accumulation"
        REPORT["report<br/>(list)"]
        TIMELINE["timeline<br/>(list)"]
        PROC_OUT["process_output<br/>(list)"]
        FILE_OUT["file_output<br/>(list)"]
        REG_OUT["reg_output<br/>(list)"]
        NET_OUT["net_output<br/>(list)"]
        ERROR_OUT["error_output<br/>(list)"]
        REMOTE["remote_servers<br/>(list)"]
    end
    
    subgraph "Caching & Tracking"
        VT_RESULTS["vt_results<br/>(dict)"]
        VT_DUMP["vt_dump<br/>(list)"]
        DEBUG_MSG["debug_messages<br/>(list)"]
        NORIBEN_ERR["noriben_errors<br/>(dict)"]
    end
    
    CONFIG --> GLOBAL_AL
    CONFIG --> REG_AL
    CONFIG --> FILE_AL
    CONFIG --> CMD_AL
    CONFIG --> NET_AL
    CONFIG --> HASH_AL
    
    PROC_OUT --> REPORT
    FILE_OUT --> REPORT
    REG_OUT --> REPORT
    NET_OUT --> REPORT
    ERROR_OUT --> REPORT
    REMOTE --> REPORT
    
    PROC_OUT --> TIMELINE
    FILE_OUT --> TIMELINE
    REG_OUT --> TIMELINE
    NET_OUT --> TIMELINE
```

**Sources:** [Noriben.py:166-186](), [Noriben.py:191-208](), [Noriben.py:861-866]()

---

## Global State Variables

### Configuration and Execution State

The primary state container is the `config` dictionary, populated from configuration files and command-line arguments. Additional global variables track execution context:

| Variable | Type | Purpose | Initialized |
|----------|------|---------|-------------|
| `config` | dict | Master configuration container | [Noriben.py:178]() |
| `script_cwd` | string | Script working directory path | [Noriben.py:176]() |
| `debug_file` | string | Path to debug log file | [Noriben.py:177]() |
| `exe_cmdline` | string | Command line being analyzed | [Noriben.py:173]() |
| `use_pmc` | bool | Whether PMC filter file is active | [Noriben.py:168]() |
| `use_virustotal` | bool | Whether VirusTotal integration is enabled | [Noriben.py:169]() |

**Sources:** [Noriben.py:166-186]()

### Timing Metrics

Three global float variables track execution duration for performance reporting:

```mermaid
graph LR
    START["Analysis Start"] --> TIME_EXEC["time_exec<br/>Malware execution duration"]
    TIME_EXEC --> TIME_PROC["time_process<br/>PML to CSV conversion"]
    TIME_PROC --> TIME_ANALYZE["time_analyze<br/>CSV parsing duration"]
    TIME_ANALYZE --> REPORT_GEN["Report Generation"]
    
    TIME_EXEC -.->|"Stored in"| REPORT["report list"]
    TIME_PROC -.->|"Stored in"| REPORT
    TIME_ANALYZE -.->|"Stored in"| REPORT
```

**Sources:** [Noriben.py:174-175](), [Noriben.py:816-817](), [Noriben.py:836-837](), [Noriben.py:1089-1095]()

---

## Configuration Dictionary

### Structure and Loading

The `config` dictionary is populated by `read_config()` from a ConfigParser file. It serves as the central repository for all operational parameters:

```mermaid
graph TB
    CONFIG_FILE["Noriben.config<br/>ConfigParser INI file"]
    
    subgraph "read_config() Processing"
        PARSER["configparser.ConfigParser"]
        NORIBEN_SEC["[Noriben] section"]
        FILTER_SEC["[Filters] section"]
    end
    
    subgraph "config Dictionary Keys"
        PROC["procmon<br/>timeout_seconds<br/>txt_extension"]
        PATH["output_folder<br/>yara_folder"]
        BOOL["debug<br/>headless<br/>troubleshoot<br/>generalize_paths"]
        HASH["hash_type<br/>virustotal_api_key<br/>virustotal_upload"]
    end
    
    subgraph "Approvelist Variables"
        GL_AL["global_approvelist"]
        RG_AL["reg_approvelist"]
        FL_AL["file_approvelist"]
        CM_AL["cmd_approvelist"]
        NT_AL["net_approvelist"]
        HS_AL["hash_approvelist"]
    end
    
    CONFIG_FILE --> PARSER
    PARSER --> NORIBEN_SEC
    PARSER --> FILTER_SEC
    
    NORIBEN_SEC --> PROC
    NORIBEN_SEC --> PATH
    NORIBEN_SEC --> BOOL
    NORIBEN_SEC --> HASH
    
    FILTER_SEC --> GL_AL
    FILTER_SEC --> RG_AL
    FILTER_SEC --> FL_AL
    FILTER_SEC --> CM_AL
    FILTER_SEC --> NT_AL
    FILTER_SEC --> HS_AL
```

**Configuration Loading Flow:**

1. Default config loaded from `Noriben.config` in script directory [Noriben.py:1196-1197]()
2. User config overrides defaults if `--config` specified [Noriben.py:1198-1202]()
3. Command-line arguments override config values [Noriben.py:1204-1229]()

**Key Configuration Keys:**

| Key | Type | Purpose | Default Source |
|-----|------|---------|----------------|
| `procmon` | string | Procmon executable name | [Noriben.py:261]() |
| `timeout_seconds` | int | Analysis duration | [Noriben.py:1358]() |
| `output_folder` | string | Report destination directory | [Noriben.py:1266]() |
| `debug` | bool | Enable debug logging | [Noriben.py:1204-1205]() |
| `generalize_paths` | bool | Enable path variable substitution | [Noriben.py:1218-1219]() |
| `yara_folder` | string | YARA rules directory | [Noriben.py:1276-1284]() |
| `virustotal_api_key` | string | VirusTotal API key | [Noriben.py:1208-1212]() |
| `hash_type` | string | Hash algorithm (MD5/SHA1/SHA256) | [Noriben.py:1224-1225]() |

**Sources:** [Noriben.py:225-271](), [Noriben.py:1196-1295]()

---

## Approvelist Filtering Structures

### Overview

Six global list variables contain regex patterns that filter out benign system activity. Events matching these patterns are excluded from final reports. The lists are loaded from the `[Filters]` section of the configuration file:

```mermaid
graph TB
    subgraph "Approvelist Hierarchy"
        GLOBAL["global_approvelist<br/>Applied to ALL events"]
        
        subgraph "Event-Specific Lists"
            FILE_AL["file_approvelist<br/>File operations"]
            REG_AL["reg_approvelist<br/>Registry operations"]
            CMD_AL["cmd_approvelist<br/>Process creation"]
            NET_AL["net_approvelist<br/>Network operations"]
            HASH_AL["hash_approvelist<br/>File hashes"]
        end
    end
    
    GLOBAL --> FILE_AL
    GLOBAL --> REG_AL
    GLOBAL --> CMD_AL
    GLOBAL --> NET_AL
    
    FILE_AL -.->|"Used in"| APPROVELIST_SCAN["approvelist_scan()"]
    REG_AL -.->|"Used in"| APPROVELIST_SCAN
    CMD_AL -.->|"Used in"| APPROVELIST_SCAN
    NET_AL -.->|"Used in"| APPROVELIST_SCAN
    HASH_AL -.->|"Direct comparison"| HASH_CHECK["Hash comparison<br/>in parse_csv()"]
```

**Approvelist Variables:**

| Variable | Scope | Applied To | Loaded From |
|----------|-------|------------|-------------|
| `global_approvelist` | All events | All Procmon operations | [Noriben.py:253]() |
| `file_approvelist` | File operations | CreateFile, DeleteFile, RenameFile | [Noriben.py:255]() |
| `reg_approvelist` | Registry operations | RegCreateKey, RegSetValue, RegDeleteKey/Value | [Noriben.py:254]() |
| `cmd_approvelist` | Process execution | Process Create operations | [Noriben.py:256]() |
| `net_approvelist` | Network activity | TCP/UDP Send/Receive | [Noriben.py:257]() |
| `hash_approvelist` | File hashes | SHA256/MD5/SHA1 hashes | [Noriben.py:258]() |

**Special Processing:**

The Procmon executable itself is dynamically added to `global_approvelist` to prevent self-logging:

```
global_approvelist.append(config['procmon'])
global_approvelist.append(config['procmon'].split('.')[0] + '64.exe')
```

**Sources:** [Noriben.py:179-184](), [Noriben.py:253-262]()

### Approvelist Scanning Function

The `approvelist_scan()` function implements the filtering logic:

```mermaid
sequenceDiagram
    participant CSV as "CSV Event Data"
    participant SCAN as "approvelist_scan()"
    participant LISTS as "Approvelist Lists"
    
    CSV->>SCAN: Pass event dictionary + specific approvelist
    SCAN->>SCAN: Iterate over all event values
    loop For each event value
        loop For each pattern in (specific + global)
        SCAN->>LISTS: Expand environment variables
        SCAN->>SCAN: Regex search (case-insensitive)
        alt Pattern matches
            SCAN-->>CSV: Return True (filtered out)
        end
        end
    end
    SCAN-->>CSV: Return False (include in report)
```

**Function Signature:** `approvelist_scan(approvelist, data)` [Noriben.py:750-771]()

**Parameters:**
- `approvelist`: Specific list to check (e.g., `file_approvelist`)
- `data`: Dictionary of CSV row fields to scan

**Behavior:**
1. Iterates through all values in the event data dictionary
2. For each value, checks against combined `approvelist` + `global_approvelist`
3. Expands environment variables in patterns (e.g., `%WinDir%`)
4. Performs case-insensitive regex matching
5. Returns `True` if ANY pattern matches (event is filtered out)

**Sources:** [Noriben.py:750-771]()

---

## Path Generalization Structure

### path_general_list

The `path_general_list` is a list of two-element lists (pairs) mapping environment variable names to their resolved paths. This enables path generalization in reports, making IOCs portable across systems:

```mermaid
graph LR
    subgraph "Initialization"
        ENVVARS["Environment Variable Names<br/>%WinDir%<br/>%ProgramFiles%<br/>%AppData%<br/>etc."]
        RESOLVE["os.path.expandvars()"]
        PATH_LIST["path_general_list"]
    end
    
    subgraph "path_general_list Structure"
        PAIR1["['%WinDir%', 'C:\\\\Windows']"]
        PAIR2["['%ProgramFiles%', 'C:\\\\Program Files']"]
        PAIR3["['%AppData%', 'C:\\\\Users\\\\...\\\\AppData\\\\Roaming']"]
        PAIRN["..."]
    end
    
    ENVVARS --> RESOLVE
    RESOLVE --> PATH_LIST
    PATH_LIST --> PAIR1
    PATH_LIST --> PAIR2
    PATH_LIST --> PAIR3
    PATH_LIST --> PAIRN
    
    subgraph "Usage"
        GENERALIZE["generalize_var(path_string)"]
        PARSE_CSV["parse_csv()"]
    end
    
    PATH_LIST --> GENERALIZE
    GENERALIZE --> PARSE_CSV
```

**Structure Details:**

```python
# Example content after initialization:
path_general_list = [
    ['%AllUsersProfile%', 'C:\\ProgramData'],
    ['%LocalAppData%', 'C:\\Users\\Analyst\\AppData\\Local'],
    ['%AppData%', 'C:\\Users\\Analyst\\AppData\\Roaming'],
    ['%WinDir%', 'C:\\Windows'],
    # ... additional pairs
]
```

**Initialization:** `generalize_vars_init()` [Noriben.py:356-394]()

**Environment Variables Tracked:**
- `%AllUsersProfile%`
- `%LocalAppData%`
- `%AppData%`
- `%CommonProgramFiles%`
- `%ProgramData%`
- `%ProgramFiles%` (special handling for 64-bit via `%ProgramW6432%`)
- `%ProgramFiles(x86)%`
- `%Public%`
- `%Temp%`
- `%UserProfile%`
- `%WinDir%`

**Usage:** The `generalize_var()` function iterates this list and performs regex substitution to replace resolved paths with their environment variable equivalents [Noriben.py:397-412]().

**Sources:** [Noriben.py:185](), [Noriben.py:356-412](), [Noriben.py:890-891](), [Noriben.py:925-926]()

---

## Output Collection Structures

### Report and Timeline Lists

Two primary output lists accumulate the final analysis results:

| Variable | Type | Scope | Purpose | Written To |
|----------|------|-------|---------|------------|
| `report` | list | Function parameter | Human-readable text report | `Noriben_*.txt` |
| `timeline` | list | Function parameter | Chronological CSV events | `Noriben_*_timeline.csv` |

These lists are passed as parameters to `parse_csv()` and populated during CSV processing [Noriben.py:850-858]().

**Sources:** [Noriben.py:1191-1192](), [Noriben.py:1314-1349](), [Noriben.py:1447-1452]()

### Event-Specific Output Lists

Within `parse_csv()`, five local lists categorize events by type before aggregation into `report`:

```mermaid
graph TB
    CSV_ROWS["CSV Rows<br/>(from Procmon)"]
    
    subgraph "Event Categorization in parse_csv()"
        PROC_OUT["process_output<br/>list"]
        FILE_OUT["file_output<br/>list"]
        REG_OUT["reg_output<br/>list"]
        NET_OUT["net_output<br/>list"]
        ERROR_OUT["error_output<br/>list"]
    end
    
    subgraph "Additional Tracking"
        REMOTE["remote_servers<br/>list"]
    end
    
    CSV_ROWS -->|"Process Create"| PROC_OUT
    CSV_ROWS -->|"CreateFile<br/>DeleteFile<br/>RenameFile"| FILE_OUT
    CSV_ROWS -->|"RegCreateKey<br/>RegSetValue<br/>RegDelete*"| REG_OUT
    CSV_ROWS -->|"TCP/UDP Send/Receive"| NET_OUT
    CSV_ROWS -->|"Parsing errors"| ERROR_OUT
    CSV_ROWS -->|"Extract IPs/domains"| REMOTE
    
    PROC_OUT --> REPORT_ASSEMBLY["Report Assembly"]
    FILE_OUT --> REPORT_ASSEMBLY
    REG_OUT --> REPORT_ASSEMBLY
    NET_OUT --> REPORT_ASSEMBLY
    ERROR_OUT --> REPORT_ASSEMBLY
    REMOTE --> REPORT_ASSEMBLY
    
    REPORT_ASSEMBLY --> REPORT["report list"]
```

**List Declarations:** [Noriben.py:861-866]()

**Output List Details:**

| List | Events Collected | Example Entry Format |
|------|------------------|---------------------|
| `process_output` | Process Create (SUCCESS) | `[CreateProcess] malware.exe:1234 > "cmd.exe /c del file" [Child PID: 5678]` |
| `file_output` | CreateFile, DeleteFile, RenameFile (SUCCESS) | `[CreateFile] malware.exe:1234 > C:\Temp\dropper.dll [SHA256: abc123...]` |
| `reg_output` | RegCreateKey, RegSetValue, RegDeleteKey/Value | `[RegSetValue] malware.exe:1234 > HKLM\...\Run = "C:\malware.exe"` |
| `net_output` | TCP/UDP Send/Receive (SUCCESS, deduplicated) | `[TCP] malware.exe:1234 > 192.168.1.100:443` |
| `error_output` | Events that failed to parse | Raw CSV line data |
| `remote_servers` | Unique remote IP addresses/domains | `192.168.1.100` |

**Deduplication:** `net_output` and `remote_servers` prevent duplicate entries using `if outputtext not in net_output` checks [Noriben.py:1033](), [Noriben.py:1043](), [Noriben.py:1053](), [Noriben.py:1063]().

**Sources:** [Noriben.py:861-866](), [Noriben.py:1098-1137]()

### Data Flow Through Output Structures

```mermaid
flowchart TD
    START["CSV DictReader"] --> PARSE["parse_csv() processing loop"]
    
    PARSE -->|"Process Create + !approvelist"| PROC_OUT["process_output.append()"]
    PARSE -->|"CreateFile + !approvelist"| FILE_OUT["file_output.append()"]
    PARSE -->|"RegSetValue + !approvelist"| REG_OUT["reg_output.append()"]
    PARSE -->|"TCP Send + !approvelist"| NET_OUT["net_output.append()"]
    PARSE -->|"Parse error"| ERROR_OUT["error_output.append()"]
    
    PARSE -->|"Extract server IP"| CHECK_REMOTE{"Server in<br/>remote_servers?"}
    CHECK_REMOTE -->|"No"| REMOTE["remote_servers.append()"]
    CHECK_REMOTE -->|"Yes"| SKIP["Skip (already tracked)"]
    
    PROC_OUT --> REPORT_SEC1["'Processes Created:' section"]
    FILE_OUT --> REPORT_SEC2["'File Activity:' section"]
    REG_OUT --> REPORT_SEC3["'Registry Activity:' section"]
    NET_OUT --> REPORT_SEC4["'Network Traffic:' section"]
    REMOTE --> REPORT_SEC5["'Unique Hosts:' section"]
    ERROR_OUT --> REPORT_SEC6["'ERRORS DETECTED' section"]
    
    REPORT_SEC1 --> REPORT_LIST["report list"]
    REPORT_SEC2 --> REPORT_LIST
    REPORT_SEC3 --> REPORT_LIST
    REPORT_SEC4 --> REPORT_LIST
    REPORT_SEC5 --> REPORT_LIST
    REPORT_SEC6 --> REPORT_LIST
    
    REPORT_LIST --> TXT_FILE["Noriben_*.txt"]
    
    PROC_OUT --> TL_LIST["timeline list"]
    FILE_OUT --> TL_LIST
    REG_OUT --> TL_LIST
    NET_OUT --> TL_LIST
    
    TL_LIST --> TIMELINE_FILE["Noriben_*_timeline.csv"]
```

**Sources:** [Noriben.py:877-1079](), [Noriben.py:1083-1137]()

---

## Error Tracking Structures

### noriben_errors Dictionary

A read-only dictionary mapping integer error codes to descriptive error messages. Used throughout the codebase for consistent error reporting:

```mermaid
graph TB
    subgraph "noriben_errors Dictionary"
        E0["0: 'Successful execution'"]
        E1["1: 'PML file was not found'"]
        E2["2: 'Unable to find procmon.exe'"]
        E3["3: 'Unable to create output directory'"]
        E4["4: 'Windows is refusing execution...'"]
        E5["5: 'Could not create CSV'"]
        E6["6: 'Could not find malware file'"]
        E7["7: 'Error converting PML to CSV'"]
        E8["8: 'Error creating PML'"]
        E9["9: 'Unknown error'"]
        E10["10: 'Invalid arguments given'"]
        E11["11: 'Missing Python module'"]
        E12["12: 'Error in host module configuration'"]
        E13["13: 'Required file not found'"]
        E14["14: 'Configuration issue'"]
        E50["50: 'General error'"]
    end
    
    subgraph "Usage"
        GET_ERROR["get_error(code)"]
        TERMINATE["terminate_self(error)"]
    end
    
    E0 --> GET_ERROR
    E1 --> GET_ERROR
    E2 --> GET_ERROR
    E3 --> GET_ERROR
    E4 --> GET_ERROR
    E5 --> GET_ERROR
    E6 --> GET_ERROR
    E7 --> GET_ERROR
    E8 --> GET_ERROR
    
    GET_ERROR --> TERMINATE
    TERMINATE --> SYS_EXIT["sys.exit(error)"]
```

**Dictionary Definition:** [Noriben.py:191-208]()

**Access Function:** `get_error(code)` returns the string description for a given error code [Noriben.py:211-222]().

**Usage Pattern:**
```python
if not file_exists(pml_file):
    print('[!] Error detected. PML file was not found: {}'.format(pml_file))
    terminate_self(1)  # Internally calls get_error(1)
```

**Error Code Categories:**

| Range | Category | Examples |
|-------|----------|----------|
| 0 | Success | Successful execution |
| 1-9 | File/Resource Errors | Missing PML, CSV creation failures |
| 10-14 | Configuration Errors | Invalid arguments, missing modules |
| 50+ | General Errors | Catch-all for unexpected failures |

**Sources:** [Noriben.py:191-222](), [Noriben.py:304-318]()

### debug_messages Buffer

A temporary list that buffers debug log entries before the debug file path is determined:

```mermaid
sequenceDiagram
    participant EARLY as "Early Execution"
    participant LOG as "log_debug()"
    participant BUFFER as "debug_messages list"
    participant FILE as "debug_file (unset)"
    participant LATE as "Later Execution"
    participant DISK as "Debug Log File"
    
    EARLY->>LOG: log_debug("Early message")
    LOG->>FILE: Check if debug_file set?
    FILE-->>LOG: Not set yet
    LOG->>BUFFER: Append to debug_messages
    
    LATE->>LOG: log_debug("Later message")
    LOG->>FILE: Check if debug_file set?
    FILE-->>LOG: Now set!
    LOG->>DISK: Open debug log file
    loop Flush buffer
        LOG->>BUFFER: Get buffered message
        BUFFER-->>LOG: Return message
        LOG->>DISK: Write to file
    end
    LOG->>BUFFER: Clear buffer (set to [])
    LOG->>DISK: Write current message
```

**Buffer Declaration:** [Noriben.py:172]()

**Buffering Logic:** [Noriben.py:337-353]()

**Behavior:**
1. If `debug_file` is not set, messages append to `debug_messages` list
2. When `debug_file` becomes set, all buffered messages flush to disk
3. Buffer is cleared and subsequent messages write directly to file

**Sources:** [Noriben.py:172](), [Noriben.py:321-353]()

---

## Caching and Optimization Structures

### VirusTotal Result Caching

Two global structures track VirusTotal API interactions to prevent redundant queries:

```mermaid
graph TB
    subgraph "VirusTotal Structures"
        VT_RESULTS["vt_results<br/>dict[hash: string]"]
        VT_DUMP["vt_dump<br/>list[json_response]"]
    end
    
    subgraph "Query Flow"
        HASH["File Hash<br/>(SHA256)"]
        CHECK{"Hash in<br/>vt_results?"}
        CACHED["Return cached result"]
        QUERY["virustotal_query_hash()"]
        API["VirusTotal API"]
        STORE_RESULT["Store in vt_results[hash]"]
        STORE_DUMP["Append to vt_dump"]
    end
    
    HASH --> CHECK
    CHECK -->|"Yes"| CACHED
    CHECK -->|"No"| QUERY
    QUERY --> API
    API --> STORE_RESULT
    API --> STORE_DUMP
    
    VT_RESULTS -.->|"Used by"| CHECK
    VT_RESULTS -.->|"Updated by"| STORE_RESULT
    VT_DUMP -.->|"Updated by"| STORE_DUMP
    VT_DUMP -.->|"Written to"| VT_JSON["*.vt.json debug file"]
```

**Structure Declarations:** [Noriben.py:170-171]()

**vt_results Dictionary:**
- **Key:** File hash string (SHA256/MD5/SHA1)
- **Value:** Formatted result string (e.g., `" [VT: 45/72]"`)
- **Purpose:** Cache VirusTotal query results to avoid duplicate API calls
- **Populated:** [Noriben.py:551]()
- **Checked:** [Noriben.py:495-497]()

**vt_dump List:**
- **Elements:** Full JSON response dictionaries from VirusTotal API
- **Purpose:** Store complete API responses for debugging and offline analysis
- **Populated:** [Noriben.py:546]()
- **Written:** [Noriben.py:1139-1144]() to `Noriben_*.vt.json` when debug mode enabled

**Caching Benefits:**
1. Reduces API calls (rate limit avoidance)
2. Improves processing speed for duplicate files
3. Preserves full API responses for post-analysis review

**Sources:** [Noriben.py:170-171](), [Noriben.py:460-557](), [Noriben.py:1139-1144]()

---

## Data Structure Lifecycle

### Initialization Flow

```mermaid
flowchart TD
    SCRIPT_START["Script Start"] --> GLOBALS["Global variables declared<br/>(empty/default values)"]
    
    GLOBALS --> MAIN["main() function entry"]
    
    MAIN --> READ_CONFIG["read_config()<br/>Populate config dict"]
    READ_CONFIG --> APPROVELISTS["Load approvelist variables<br/>from config file"]
    
    APPROVELISTS --> ARGS["Parse command-line args<br/>Override config values"]
    
    ARGS --> GENERALIZE_CHECK{"generalize_paths<br/>enabled?"}
    GENERALIZE_CHECK -->|"Yes"| GEN_INIT["generalize_vars_init()<br/>Populate path_general_list"]
    GENERALIZE_CHECK -->|"No"| SKIP_GEN["Skip path generalization"]
    
    GEN_INIT --> PROCMON_CHECK["check_procmon()<br/>Validate executable"]
    SKIP_GEN --> PROCMON_CHECK
    
    PROCMON_CHECK --> SESSION["Generate session_id<br/>Create output filenames"]
    
    SESSION --> LAUNCH["launch_procmon_capture()"]
    LAUNCH --> EXEC["Execute malware<br/>(if --cmd specified)"]
    EXEC --> WAIT["Wait for timeout"]
    WAIT --> TERMINATE["terminate_procmon()"]
    TERMINATE --> CONVERT["process_pml_to_csv()"]
    CONVERT --> PARSE["parse_csv()<br/>Initialize output lists"]
    
    PARSE --> PROCESS_LOOP["Process CSV rows<br/>Populate output lists"]
    PROCESS_LOOP --> ASSEMBLE["Assemble report and timeline"]
    ASSEMBLE --> WRITE["Write to disk"]
```

**Sources:** [Noriben.py:1156-1456]()

### Parse CSV Data Flow

The `parse_csv()` function demonstrates the lifecycle of output collection structures:

```mermaid
stateDiagram-v2
    [*] --> Initialize: parse_csv() called
    
    Initialize --> DeclareOutputs: Declare local lists
    DeclareOutputs --> LoadYARA: Load YARA rules (if configured)
    LoadYARA --> OpenCSV: Open CSV with DictReader
    
    OpenCSV --> ReadRow: Read next row
    
    state ProcessRow {
        [*] --> CheckOperation: Determine Operation type
        
        CheckOperation --> CheckProcess: Process Create?
        CheckProcess --> FilterProcess: approvelist_scan(cmd_approvelist)
        FilterProcess --> AppendProcess: process_output.append()
        
        CheckOperation --> CheckFile: CreateFile?
        CheckFile --> FilterFile: approvelist_scan(file_approvelist)
        FilterFile --> HashFile: hash_file()
        HashFile --> CheckVT: VirusTotal enabled?
        CheckVT --> QueryVT: virustotal_query_hash()
        QueryVT --> AppendFile: file_output.append()
        
        CheckOperation --> CheckReg: RegSetValue?
        CheckReg --> FilterReg: approvelist_scan(reg_approvelist)
        FilterReg --> AppendReg: reg_output.append()
        
        CheckOperation --> CheckNet: TCP/UDP?
        CheckNet --> FilterNet: approvelist_scan(net_approvelist)
        FilterNet --> CheckDupe: Already in net_output?
        CheckDupe --> AppendNet: net_output.append()
        AppendNet --> TrackServer: remote_servers.append()
        
        AppendProcess --> AddTimeline
        AppendFile --> AddTimeline
        AppendReg --> AddTimeline
        AppendNet --> AddTimeline
        
        AddTimeline --> [*]: timeline.append()
    }
    
    ReadRow --> ProcessRow
    ProcessRow --> ReadRow: More rows?
    
    ReadRow --> BuildReport: EOF reached
    
    state BuildReport {
        [*] --> AddHeader: Add version/timing header
        AddHeader --> AddProcesses: Append process_output
        AddProcesses --> AddFiles: Append file_output
        AddFiles --> AddRegistry: Append reg_output
        AddRegistry --> AddNetwork: Append net_output
        AddNetwork --> AddServers: Append remote_servers
        AddServers --> AddErrors: Append error_output
        AddErrors --> [*]
    }
    
    BuildReport --> [*]: return
```

**Sources:** [Noriben.py:850-1153]()

---

## Structure Size and Performance Considerations

### Memory Characteristics

The data structures exhibit varying memory profiles based on analysis workload:

| Structure | Growth Pattern | Typical Size | Notes |
|-----------|----------------|--------------|-------|
| `config` | Static | ~20-30 keys | Fixed after initialization |
| `*_approvelist` | Static | ~50-200 patterns | Loaded once from config |
| `path_general_list` | Static | 11 pairs | Fixed environment variables |
| `process_output` | Linear | 10-1000 entries | Depends on malware behavior |
| `file_output` | Linear | 100-5000 entries | Largest output list typically |
| `reg_output` | Linear | 50-2000 entries | Registry-heavy malware |
| `net_output` | Sub-linear | 10-100 entries | Deduplicated |
| `remote_servers` | Sub-linear | 5-50 entries | Unique IPs only |
| `vt_results` | Linear | Matches file_output | One per unique file |
| `timeline` | Linear | Sum of all outputs | Largest memory consumer |

**Performance Impact:**

1. **Approvelist Scanning:** Regex operations dominate CPU time during CSV parsing. Large approvelists increase per-event processing cost.

2. **Deduplication:** `net_output` and `remote_servers` use `in` operator for duplicate checking, which is O(n) for lists. For very large datasets, this could be optimized with sets.

3. **VirusTotal Caching:** The `vt_results` dictionary provides O(1) lookup, significantly reducing API calls for duplicate files.

4. **Memory Footprint:** The `timeline` list duplicates much of the data in event-specific output lists. For analysis sessions with 10,000+ events, this can consume several megabytes of RAM.

**Sources:** [Noriben.py:750-771](), [Noriben.py:850-1153]()

---

# Page: Error Handling System

# Error Handling System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Noriben.py](Noriben.py)
- [NoribenSandbox.py](NoribenSandbox.py)

</details>



## Purpose and Scope

This document describes Noriben's error handling architecture, including the centralized error code system, error tolerance mechanisms, and error propagation patterns used across both the core analysis engine and automation layer.

For general troubleshooting guidance and common error resolution, see [Troubleshooting and FAQ](#9). For information about the core analysis engine's overall architecture, see [Core Analysis Engine](#3).

---

## Error Code Dictionary

Both `Noriben.py` and `NoribenSandbox.py` maintain an identical `noriben_errors` dictionary that maps integer error codes to human-readable error messages. This dictionary serves as the single source of truth for all error conditions in the system.

### Error Code Structure

The error codes are organized into functional categories:

| Error Code | Category | Description |
|------------|----------|-------------|
| 0 | Success | Successful execution |
| 1-8 | Execution Errors | Runtime failures (missing PML, missing Procmon, CSV/PML creation) |
| 9 | Unknown | Catch-all for unclassified errors |
| 10-14 | Configuration Errors | Setup and initialization issues |
| 50 | General | Generic error fallback |

### Complete Error Code Reference

```
0:  Successful execution
1:  PML file was not found
2:  Unable to find procmon.exe
3:  Unable to create output directory
4:  Windows is refusing execution based upon permissions
5:  Could not create CSV
6:  Could not find malware file
7:  Error converting PML to CSV
8:  Error creating PML
9:  Unknown error
10: Invalid arguments given
11: Missing Python module
12: Error in host module configuration
13: Required file not found
14: Configuration issue
50: General error
```

**Sources:** [Noriben.py:191-208](), [NoribenSandbox.py:46-62]()

---

## Error Lookup Function

### `get_error()` Implementation

Both scripts implement an identical `get_error()` function that translates error codes into descriptive strings:

```mermaid
flowchart LR
    Input["error_code (int)"] --> Lookup["get_error()"]
    Lookup --> Check{"code in<br/>noriben_errors?"}
    Check -->|Yes| Return1["Return error message"]
    Check -->|No| Return2["Return 'Unexpected Error'"]
    Return1 --> Output["Error String"]
    Return2 --> Output
```

**Diagram: Error Code Lookup Flow**

The function provides a safe lookup mechanism with a fallback for undefined error codes:

- **Input**: Integer error code
- **Output**: String description from `noriben_errors` dictionary
- **Fallback**: Returns `"Unexpected Error"` if code not found in dictionary

**Sources:** [Noriben.py:211-222](), [NoribenSandbox.py:72-83]()

---

## Termination Handling in Noriben.py

### The `terminate_self()` Function

`Noriben.py` implements a controlled termination mechanism through the `terminate_self()` function, which provides consistent error reporting and optional troubleshooting support.

```mermaid
flowchart TD
    Start["terminate_self(error)"] --> CheckCode{"error != 0?"}
    CheckCode -->|Yes| Print["Print error code<br/>and message"]
    CheckCode -->|No| CheckTrouble
    Print --> CheckTrouble{"config['troubleshoot']?"}
    CheckTrouble -->|Yes| Pause["Display message<br/>Wait for user input"]
    CheckTrouble -->|No| Exit
    Pause --> Exit["sys.exit(error)"]
```

**Diagram: terminate_self() Execution Flow**

### Termination Behavior

The function exhibits two behaviors based on error severity:

1. **Non-zero error codes**: Prints formatted error message including both code and description
2. **Troubleshoot mode**: If `config['troubleshoot']` is enabled, pauses execution and waits for user input before exiting

### Usage Examples in Code

The function is called throughout `Noriben.py` at critical failure points:

| Call Location | Error Code | Condition |
|---------------|------------|-----------|
| Line 1171 | 10 | Python 2.x detected |
| Line 792 | 1 | PML file not found during conversion |
| Line 1261 | 2 | Procmon executable not found |
| Line 1272 | 3 | Unable to create output directory |
| Line 1381 | 6 | Malware file does not exist |
| Line 1400 | 4 | Windows refusing execution |
| Line 1438 | 8 | Error creating PML file |
| Line 1444 | 7 | Error converting PML to CSV |
| Line 1312, 1330, 1355 | 5/1/10 | Various CSV/PML parsing errors |

**Sources:** [Noriben.py:304-318](), [Noriben.py:1171](), [Noriben.py:792](), [Noriben.py:1261](), [Noriben.py:1272](), [Noriben.py:1381](), [Noriben.py:1400](), [Noriben.py:1438](), [Noriben.py:1444]()

---

## Error Tolerance Mechanism in NoribenSandbox.py

### Error Count Tracking

`NoribenSandbox.py` implements a soft error tolerance system designed for batch processing scenarios. Unlike `Noriben.py`'s immediate termination approach, the sandbox script accumulates errors and only terminates when a threshold is exceeded.

```mermaid
flowchart TD
    Init["error_count = 0"] --> Operation["VM Operation"]
    Operation --> Check{"Operation<br/>failed?"}
    Check -->|Yes| Increment["error_count += 1"]
    Check -->|No| Continue1["Continue"]
    Increment --> Print["Print error message"]
    Print --> Return["Return error code"]
    Return --> NextOp["Next Operation"]
    Continue1 --> NextOp
    NextOp --> CheckThreshold{"error_count >=<br/>error_tolerance?"}
    CheckThreshold -->|Yes| Abort["Print message<br/>sys.exit(100)"]
    CheckThreshold -->|No| MoreFiles{"More files<br/>to process?"}
    MoreFiles -->|Yes| Operation
    MoreFiles -->|No| Complete["Complete"]
```

**Diagram: Error Tolerance Flow in Batch Processing**

### Error Counter Variable

The global `error_count` variable is incremented whenever non-critical errors occur:

- **Initialization**: Set to 0 at module level [NoribenSandbox.py:64]()
- **Reset**: Set to 0 at start of `main()` [NoribenSandbox.py:595]()
- **Increment locations**: File copy failures, VM operation failures, post-execution script errors

### Tolerance Checking

Before processing each file in batch mode, the script checks if error count exceeds the configured tolerance:

```python
if error_count >= int(config['error_tolerance']):
    print('[!] Too many errors encountered in this run. Exiting.')
    sys.exit(100)
```

This check occurs at [NoribenSandbox.py:742-744]() in the directory processing loop.

### Error Count Increment Points

| Location | Condition | Error Type |
|----------|-----------|------------|
| Line 246 | VM start failure | Critical |
| Line 262 | File copy to guest failure | Critical |
| Line 295 | Update Noriben.py failure | Non-critical (continues) |
| Line 356 | Delete Procmon filter failure | Non-critical (allowed) |
| Line 388 | Noriben execution failure | Critical |
| Line 428, 436 | VM shutdown/suspend failure | Critical |
| Line 554, 562, 571 | Post-exec script failures | Non-critical |

**Sources:** [NoribenSandbox.py:64](), [NoribenSandbox.py:595](), [NoribenSandbox.py:742-744](), [NoribenSandbox.py:246](), [NoribenSandbox.py:262](), [NoribenSandbox.py:295](), [NoribenSandbox.py:356](), [NoribenSandbox.py:388](), [NoribenSandbox.py:428](), [NoribenSandbox.py:436](), [NoribenSandbox.py:554](), [NoribenSandbox.py:562](), [NoribenSandbox.py:571]()

---

## Exception Handling Patterns

### Configuration Loading Exception Handling

Both scripts implement structured exception handling during configuration file parsing:

```mermaid
flowchart TD
    Start["read_config()"] --> TryBlock["try:<br/>Parse config file"]
    TryBlock --> Success["Return config dict"]
    TryBlock --> CatchMissing["except<br/>MissingSectionHeaderError"]
    CatchMissing --> Print1["Print error message"]
    Print1 --> Exit1["sys.exit(12)"]
    TryBlock --> CatchGeneric["except Exception"]
    CatchGeneric --> Print2["Print exception"]
    Print2 --> Sleep["time.sleep(5)"]
    Sleep --> Exit2["sys.exit(12)"]
```

**Diagram: Configuration Exception Handling**

### Exception Categories

**1. Configuration Errors** [Noriben.py:264-271]()
- `configparser.MissingSectionHeaderError`: Invalid config file format → Error 12
- Generic `Exception`: Unexpected config parsing failure → Error 12

**2. Import Errors** [Noriben.py:143-164]()
- `ImportError` for `yara`: Sets `has_yara = False`, continues execution
- `ImportError` for `requests`: Sets `has_internet = False`, continues execution
- `ImportError` for `configparser`: Prints error, sets to `None`, continues

**3. File I/O Errors** [Noriben.py:936-944]()
- `IndexError`, `IOError` when hashing files: Reports "File no longer exists"

**4. CSV Parsing Errors** [Noriben.py:1004-1005]()
- `IndexError`, `ValueError` in registry value parsing: Adds to `error_output` list

**5. Magic Library Errors** [NoribenSandbox.py:456-464]()
- `magic.MagicException`: Reports error, returns empty string

**6. OS Execution Errors** [Noriben.py:1390-1400]()
- `OSError` when executing malware: Attempts to open with associated application
- Second `OSError`: Terminates with error code 4

### Error Recovery Strategies

| Exception Type | Recovery Strategy | Continues Execution? |
|----------------|-------------------|----------------------|
| Missing YARA module | Disable YARA features | Yes |
| Missing requests module | Disable VirusTotal features | Yes |
| Missing configparser | Print error, attempt to continue | Yes |
| Config parsing error | Exit immediately | No |
| File I/O error | Log to error_output, continue | Yes |
| CSV parsing error | Log to error_output, continue | Yes |
| Malware execution error | Try alternative execution method | Conditional |

**Sources:** [Noriben.py:143-164](), [Noriben.py:264-271](), [Noriben.py:936-944](), [Noriben.py:1004-1005](), [Noriben.py:1390-1400](), [NoribenSandbox.py:456-464]()

---

## Troubleshooting Mode

### Configuration and Activation

Troubleshooting mode is controlled by the `config['troubleshoot']` boolean flag and can be activated through:

1. Command-line argument: `--troubleshoot` [Noriben.py:1188-1189]()
2. Configuration file: `troubleshoot` setting in `Noriben.config`

### Behavior

When troubleshooting mode is enabled:

```mermaid
flowchart LR
    Error["Error Occurs"] --> Terminate["terminate_self(code)"]
    Terminate --> Check{"troubleshoot<br/>enabled?"}
    Check -->|Yes| Display["Display error details"]
    Display --> Pause["Wait for user input"]
    Pause --> Exit["sys.exit(code)"]
    Check -->|No| Exit
```

**Diagram: Troubleshooting Mode Activation**

The script displays:
```
[*] Configured to pause for troubleshooting. Press enter to close Noriben.
```

And waits for user acknowledgment before exiting, allowing time to:
- Read error messages
- Examine output files
- Check system state
- Capture screenshots

This is particularly valuable when running in automated environments (VMs, scheduled tasks) where output might be lost immediately upon termination.

**Sources:** [Noriben.py:1188-1189](), [Noriben.py:1214-1215](), [Noriben.py:315-317]()

---

## Error Propagation Flow

### Guest-to-Host Error Flow

```mermaid
sequenceDiagram
    participant S as NoribenSandbox.py
    participant V as VM / vmrun
    participant N as Noriben.py (Guest)
    participant P as Procmon.exe
    
    S->>V: Execute command
    V->>N: Start Noriben.py
    N->>P: Launch Procmon
    P-->>N: Return code
    
    alt Procmon Error
        N->>N: terminate_self(error_code)
        N->>V: sys.exit(error_code)
        V-->>S: Return error_code
        S->>S: Increment error_count
        S->>S: Print error message
    end
    
    N->>N: Process data
    
    alt Processing Error
        N->>N: terminate_self(error_code)
        N->>V: sys.exit(error_code)
        V-->>S: Return error_code
        S->>S: Check error_count
    end
    
    alt Error Tolerance Exceeded
        S->>S: sys.exit(100)
    else Within Tolerance
        S->>S: Continue to next file
    end
```

**Diagram: Error Propagation from Guest to Host**

### Return Code Handling

`NoribenSandbox.py` uses the `execute()` function to capture return codes from all subprocess operations:

```python
def execute(cmd):
    stdout = subprocess.Popen(cmd, shell=True)
    stdout.wait()
    return stdout.returncode
```

### Return Code Processing Pattern

```mermaid
flowchart TD
    Execute["return_code = execute(cmd)"] --> CheckCode{"return_code != 0?"}
    CheckCode -->|Yes| Special{"Special handling<br/>required?"}
    CheckCode -->|No| Continue["Continue execution"]
    Special -->|Yes| Handle["Custom logic<br/>(e.g., VBox VM already running)"]
    Special -->|No| Error["Print error message"]
    Error --> Increment["error_count += 1"]
    Increment --> Return["return return_code"]
    Handle --> CheckValid{"Valid special case?"}
    CheckValid -->|Yes| Continue
    CheckValid -->|No| Error
```

**Diagram: Return Code Processing Logic**

### Error Code Translation

When subprocess operations fail, `NoribenSandbox.py` translates return codes using `get_error()`:

```python
print('[!] Error trying to copy file to guest. Error {}: {}'.format(
    hex(return_code), get_error(return_code)))
```

This pattern appears at all VM operation points:
- VM revert: [NoribenSandbox.py:212-213]()
- VM start: [NoribenSandbox.py:245-246]()
- File copy: [NoribenSandbox.py:261-262]()
- Noriben execution: [NoribenSandbox.py:387-388]()
- ZIP creation: [NoribenSandbox.py:399-401]()
- File retrieval: [NoribenSandbox.py:408-410]()

**Sources:** [NoribenSandbox.py:110-124](), [NoribenSandbox.py:212-213](), [NoribenSandbox.py:245-246](), [NoribenSandbox.py:261-263](), [NoribenSandbox.py:387-389](), [NoribenSandbox.py:399-401](), [NoribenSandbox.py:408-410]()

---

## Soft vs. Hard Error Handling

### Comparison Table

| Aspect | Noriben.py | NoribenSandbox.py |
|--------|------------|-------------------|
| **Strategy** | Hard failure (immediate exit) | Soft failure (accumulate and continue) |
| **Primary Use Case** | Single sample analysis | Batch processing |
| **Error Function** | `terminate_self()` | `error_count` tracking |
| **Exit Behavior** | Immediate on any critical error | Only when tolerance exceeded |
| **Return Codes** | Direct `sys.exit(code)` | Returns codes to caller |
| **Troubleshooting** | Interactive pause option | No interactive pause |
| **Error Context** | Guest VM execution | Host automation |

### Design Rationale

**Noriben.py**: Designed for interactive single-sample analysis where immediate feedback on failures is critical. Analysts need to know immediately if Procmon failed to start or the malware couldn't be executed.

**NoribenSandbox.py**: Designed for unattended batch processing where transient errors (network glitches, temporary VM issues) shouldn't halt the entire batch. Accumulates errors and only aborts if systemic issues are detected.

**Sources:** [Noriben.py:304-318](), [NoribenSandbox.py:64](), [NoribenSandbox.py:742-744]()

---

## Error Output Accumulation

### The `error_output` List

`Noriben.py` maintains an `error_output` list to accumulate CSV parsing errors that don't warrant immediate termination:

```mermaid
flowchart LR
    Parse["Parse CSV line"] --> TryBlock["try:<br/>Process event"]
    TryBlock --> Success["Add to output lists"]
    TryBlock --> Catch["except IndexError"]
    Catch --> LogDebug["log_debug(line)"]
    LogDebug --> Append["error_output.append(line)"]
    Append --> Continue["Continue parsing"]
    Success --> Continue
    Continue --> CheckDone{"More lines?"}
    CheckDone -->|Yes| Parse
    CheckDone -->|No| Report["Write error_output<br/>to report"]
```

**Diagram: Error Output Accumulation During CSV Parsing**

### Error Output in Reports

If any errors are accumulated, they are appended to the final report:

```
ERRORS DETECTED
The following items could not be parsed correctly:
[list of problematic CSV lines]
```

This appears in the report at [Noriben.py:1132-1137]() and provides forensic evidence of parsing issues without halting analysis.

**Sources:** [Noriben.py:862](), [Noriben.py:865](), [Noriben.py:1005](), [Noriben.py:1069-1072](), [Noriben.py:1132-1137]()

---

## Configuration Error Handling

### Module-Level Configuration Errors

Both scripts handle configuration errors at two levels:

**1. Module Import Level**
```python
try:
    import configparser
except ImportError:
    print('[!] Python module "configparser" not found. Python 3 required.')
    configparser = None
```

**2. Configuration Parsing Level**
```python
try:
    file_config = configparser.ConfigParser(inline_comment_prefixes=('#', ';'))
    # ... parsing logic ...
except configparser.MissingSectionHeaderError:
    print('[!] Error found in reading config file. Invalid section header detected.')
    sys.exit(12)
```

### Configuration Value Validation

The `read_config()` function implements inline validation:

```python
if config[option] == -1:
    print('[*] Invalid configuration option detected: {}'.format(option))
```

This catches `configparser` internal errors for malformed values.

**Sources:** [Noriben.py:160-164](), [Noriben.py:264-271](), [NoribenSandbox.py:152-157]()

---

## Debug Logging and Error Context

### The `log_debug()` Function

`Noriben.py` implements a debug logging system that provides context for errors:

```python
def log_debug(msg, override=False):
    global debug_messages
    if msg and (config['debug'] or override):
        if debug_file:
            # Write to log file
            logging.debug(msg)
        else:
            # Buffer messages until debug_file is set
            debug_messages.append(msg)
```

### Error Context Logging

Error conditions trigger debug messages that provide context:

| Error Condition | Debug Message | Location |
|----------------|---------------|----------|
| Missing file | `[!] Error detected. PML file was not found: {file}` | Line 791 |
| Procmon not found | `[*] Checking for procmon in the following location: {path}` | Line 686 |
| Filter error | `[!] Error found while processing filters` | Line 768 |
| YARA error | `[!] YARA can't open file: {path}` | Line 634 |
| Exception traceback | `traceback.format_exc()` | Lines 576, 769, 1071 |

### Exception Stack Traces

When exceptions occur in non-critical paths, full stack traces are captured:

```python
except Exception as e:
    log_debug(traceback.format_exc())
```

This provides complete error context for post-mortem analysis while allowing execution to continue.

**Sources:** [Noriben.py:321-354](), [Noriben.py:686](), [Noriben.py:768-769](), [Noriben.py:791](), [Noriben.py:634](), [Noriben.py:1069-1071]()

---

## Summary: Error Handling Architecture

```mermaid
graph TB
    subgraph "Error Definition Layer"
        ErrorDict["noriben_errors Dictionary<br/>Shared by both scripts"]
        GetError["get_error() Function<br/>Translates codes to messages"]
    end
    
    subgraph "Noriben.py Error Handling"
        Terminate["terminate_self()<br/>Immediate exit on critical errors"]
        ErrorOutput["error_output List<br/>Non-critical parsing errors"]
        LogDebug["log_debug()<br/>Context logging"]
        Troubleshoot["Troubleshoot Mode<br/>Pause before exit"]
    end
    
    subgraph "NoribenSandbox.py Error Handling"
        ErrorCount["error_count Variable<br/>Cumulative error tracking"]
        Tolerance["Error Tolerance Check<br/>error_count >= tolerance"]
        ReturnCodes["Return Code Processing<br/>VM operation results"]
    end
    
    ErrorDict --> GetError
    GetError --> Terminate
    GetError --> ReturnCodes
    
    Terminate --> Troubleshoot
    ErrorOutput --> Terminate
    LogDebug --> ErrorOutput
    
    ReturnCodes --> ErrorCount
    ErrorCount --> Tolerance
    Tolerance -->|Exceeded| Exit["sys.exit(100)"]
    Tolerance -->|Within Limit| Continue["Continue Batch"]
```

**Diagram: Complete Error Handling Architecture**

### Key Design Principles

1. **Centralized Error Definitions**: Single `noriben_errors` dictionary shared across components
2. **Context-Appropriate Strategies**: Hard failures for single samples, soft failures for batches
3. **Error Accumulation**: Non-critical errors logged but don't halt execution
4. **Troubleshooting Support**: Interactive mode for debugging in automated environments
5. **Error Propagation**: Return codes flow from guest through VM layer to host
6. **Logging Integration**: Debug logging provides full context for error analysis

**Sources:** [Noriben.py:191-222](), [Noriben.py:304-318](), [Noriben.py:862-865](), [Noriben.py:1132-1137](), [NoribenSandbox.py:46-83](), [NoribenSandbox.py:64](), [NoribenSandbox.py:742-744]()