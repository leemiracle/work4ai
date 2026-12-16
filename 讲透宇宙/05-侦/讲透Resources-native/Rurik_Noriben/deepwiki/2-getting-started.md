<!-- source: DeepWiki mcp.deepwiki.com · repo Rurik/Noriben · page 2 Getting Started · fetched 2026-11-16 -->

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

