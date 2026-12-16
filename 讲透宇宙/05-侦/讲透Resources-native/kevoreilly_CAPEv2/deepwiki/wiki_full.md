# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [README.md](README.md)
- [analyzer/windows/bin/PPLinject.exe](analyzer/windows/bin/PPLinject.exe)
- [analyzer/windows/bin/PPLinject64.exe](analyzer/windows/bin/PPLinject64.exe)
- [analyzer/windows/bin/loader.exe](analyzer/windows/bin/loader.exe)
- [analyzer/windows/bin/loader_x64.exe](analyzer/windows/bin/loader_x64.exe)
- [analyzer/windows/data/yara/Guloader.yar](analyzer/windows/data/yara/Guloader.yar)
- [analyzer/windows/data/yara/Pikabot.yar](analyzer/windows/data/yara/Pikabot.yar)
- [analyzer/windows/dll/capemon.dll](analyzer/windows/dll/capemon.dll)
- [analyzer/windows/dll/capemon_x64.dll](analyzer/windows/dll/capemon_x64.dll)
- [changelog.md](changelog.md)
- [data/yara/CAPE/DoppelPaymer.yar](data/yara/CAPE/DoppelPaymer.yar)
- [data/yara/CAPE/Guloader.yar](data/yara/CAPE/Guloader.yar)
- [data/yara/CAPE/Pafish.yar](data/yara/CAPE/Pafish.yar)
- [data/yara/CAPE/PikaBot.yar](data/yara/CAPE/PikaBot.yar)
- [docs/book/src/_images/screenshots/no_signatures.png](docs/book/src/_images/screenshots/no_signatures.png)
- [docs/book/src/_images/screenshots/signatures.png](docs/book/src/_images/screenshots/signatures.png)
- [docs/book/src/customization/signatures.rst](docs/book/src/customization/signatures.rst)
- [docs/book/src/finalremarks/index.rst](docs/book/src/finalremarks/index.rst)
- [docs/book/src/installation/guest/creation.rst](docs/book/src/installation/guest/creation.rst)
- [docs/book/src/installation/guest_physical/creation.rst](docs/book/src/installation/guest_physical/creation.rst)
- [docs/book/src/introduction/what.rst](docs/book/src/introduction/what.rst)
- [installer/cape2.sh](installer/cape2.sh)
- [installer/kvm-qemu.sh](installer/kvm-qemu.sh)
- [lib/cuckoo/common/demux.py](lib/cuckoo/common/demux.py)
- [lib/cuckoo/common/trim_utils.py](lib/cuckoo/common/trim_utils.py)
- [lib/cuckoo/common/utils.py](lib/cuckoo/common/utils.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document provides a technical overview of the **CAPEv2** (Malware Configuration And Payload Extraction) malware analysis sandbox [README.md:1-51](). It details the system architecture, core forensic capabilities, evolution from Cuckoo Sandbox, and the runtime data flow across host and guest environments [README.md:1-51]().

Sources: [README.md:1-51]()

---

## Evolution and Purpose

CAPE was originally developed to overcome the limitations of standard API hooking when analyzing modern, packed malware [README.md:50-58](). While Cuckoo Sandbox provided behavioral logging, CAPE introduced a stealthy debugger and YARA-programmable instrumentation to intercept unpacked payloads in memory and extract Command-and-Control (C2) configurations directly from process memory spaces [README.md:17-25]().

The sandbox evolved from Cuckoo v1, incorporating the `cuckoo-modified` monitor and a custom-built debugger designed to avoid standard Windows debugging interfaces [README.md:64-68](). In 2019, the codebase was ported to Python 3, establishing **CAPEv2** [README.md:70-73]().

### Core Capabilities

| Feature | Description | Implementation Code Entity |
| :--- | :--- | :--- |
| **Dynamic Unpacking** | Captures payloads from process injection (hollowing, doppelganging) and shellcode execution. | `analyzer/windows/dll/capemon.dll` monitoring memory APIs [README.md:105-113]() |
| **Config Extraction** | Automatically parses C2 and settings for hundreds of malware families. | `modules/processing/CAPE.py` using specialized Python parsers [README.md:91-101]() |
| **Stealth Debugger** | Custom debugger avoiding Windows debugging APIs to evade anti-debug checks. | `analyzer/windows/dll/capemon.dll` with software breakpoint modes [README.md:58-62](), [changelog.md:30-30]() |
| **YARA-Driven Instrumentation** | Uses YARA signatures to trigger runtime actions like memory dumps or instruction traces. | `analyzer/windows/analyzer.py` and `capemon.dll` dynamic scanning [README.md:76-81]() |
| **AI Integration** | Exposes sandbox capabilities to external AI agents via the Model Context Protocol. | `mcp/server.py` server interface [changelog.md:144-144]() |

Sources: [README.md:50-116](), [changelog.md:30-144]()

---

## High-Level Architecture

CAPEv2 employs a distributed architecture separating the Linux host control plane from isolated Windows or Linux guest virtual machines [README.md:4-5]().

### System Component Interaction

Title: "CAPEv2 Functional to Code Entity Mapping"
```mermaid
graph TD
    subgraph "Host_Linux"
        Scheduler["Scheduler<br/>lib/cuckoo/core/scheduler.py"]
        ResultServer["ResultServer<br/>lib/cuckoo/core/resultserver.py"]
        Processing["RunProcessing<br/>lib/cuckoo/core/plugins.py"]
        Database["Database<br/>lib/cuckoo/core/database.py"]
        Config["Config<br/>lib/cuckoo/common/config.py"]
    end

    subgraph "Guest_VM_Windows"
        Agent["GoAgent<br/>agent/go/agent.go"]
        Analyzer["AnalyzerScript<br/>analyzer/windows/analyzer.py"]
        Monitor["CapemonDLL<br/>analyzer/windows/dll/capemon.dll"]
        Loader["ProcessLoader<br/>analyzer/windows/bin/loader_x64.exe"]
    end

    Scheduler -->|"Queries Tasks"| Database
    Scheduler -->|"Reads Options"| Config
    Scheduler -->|"HTTP API Commands"| Agent
    Agent -->|"Executes"| Analyzer
    Analyzer -->|"Injects via Loader"| Loader
    Loader -->|"Loads Monitor"| Monitor
    Monitor -->|"BSON Logs"| ResultServer
    Processing -->|"Parses Results"| ResultServer
```
Sources: [lib/cuckoo/core/database.py:1-50](), [analyzer/windows/dll/capemon.dll:1-5](), [analyzer/windows/bin/loader_x64.exe:1-5](), [lib/cuckoo/common/config.py:1-20]()

### Component Breakdown

1.  **`Scheduler` (`lib/cuckoo/core/scheduler.py`)**: Coordinates task execution loops, queue management, and interactions with virtualization machinery.
2.  **`ResultServer` (`lib/cuckoo/core/resultserver.py`)**: Listens on the host interface for behavioral logs, memory dumps, and artifacts streamed from the guest agent.
3.  **`Go Agent` (`agent/go/agent.go`)**: Runs inside guest VMs, providing an HTTP API with token authentication, zero-dependency deployment, and secure file push/update operations [changelog.md:111-115]().
4.  **`Analyzer` (`analyzer/windows/analyzer.py`)**: Guest-side execution orchestrator managing sample launch and injector coordination [analyzer/windows/bin/loader_x64.exe:1-5]().
5.  **`capemon.dll` (`analyzer/windows/dll/capemon.dll`)**: Behavioral monitoring engine injected into target processes, featuring `ntdll` unhook protection (`ntdll-unhook=1`), hook protection (`hook-protect=1`), and dynamic API call interception [changelog.md:29-29](), [changelog.md:92-93]().
6.  **`loader.exe` (`analyzer/windows/bin/loader.exe`) / `loader_x64.exe` (`analyzer/windows/bin/loader_x64.exe`)**: These executables are responsible for injecting the `capemon.dll` monitor into target processes within the guest VM [analyzer/windows/bin/loader.exe:1-10](), [analyzer/windows/bin/loader_x64.exe:1-10]().

Sources: [changelog.md:29-115](), [analyzer/windows/dll/capemon.dll:1-15](), [analyzer/windows/bin/loader.exe:1-21](), [analyzer/windows/bin/loader_x64.exe:1-6]()

---

## Data Flow and Analysis Pipeline

Post-execution processing transforms raw interception logs and network pcaps into structured threat intelligence.

### Analysis Processing Pipeline

Title: "CAPEv2 Analysis Processing Pipeline"
```mermaid
graph LR
    subgraph "Input_Stage"
        RawLogs["RawBehavioralLogs<br/>(BSON/JSON)"]
        PCAP["NetworkTraffic<br/>(PCAP)"]
        Samples["MalwareSamples<br/>(PE, DLL, DOC)"]
    end

    subgraph "Processing_Stage"
        P_Demux["DemuxSample<br/>lib/cuckoo/common/demux.py"]
        P_Process["RunProcessing<br/>lib/cuckoo/core/plugins.py"]
        P_CAPE["CapeProcessing<br/>modules/processing/CAPE.py"]
    end

    subgraph "Intelligence_Output"
        Report["RunReporting<br/>lib/cuckoo/core/plugins.py"]
        Signatures["RunSignatures<br/>lib/cuckoo/core/plugins.py"]
        IOCs["ExtractedConfigIOCs<br/>modules/processing/CAPE.py"]
    end

    RawLogs --> P_Process
    PCAP --> P_Process
    Samples --> P_Demux
    P_Demux --> P_CAPE
    P_CAPE --> IOCs
    P_Process --> Report
    P_Process --> Signatures
```
Sources: [lib/cuckoo/core/plugins.py:136-197](), [README.md:91-101]()

### Key Pipeline Features

*   **Behavioral Correlation**: Network processing modules map process names and PIDs directly to network traffic records (DNS, HTTP, TCP/UDP) to recover communication data even when packet capture is bypassed [changelog.md:101-106]().
*   **Database Infrastructure**: Uses PostgreSQL via the `psycopg` (v3) driver for task metadata, with an in-memory connection upgrader (`lib/cuckoo/core/database.py`) ensuring transparent URI conversion [changelog.md:1-4](), [lib/cuckoo/core/database.py:1-50]().
*   **Configuration Caching**: Hierarchical configuration lookup (`conf/hunt.json`) supports modification-time (`mtime`) caching across `custom/conf`, `conf`, and `conf/default` [changelog.md:22-23]().

Sources: [changelog.md:1-106](), [lib/cuckoo/core/database.py:1-50]()

---

## System Requirements and Infrastructure

*   **Virtualization Platforms**: Supports QEMU/KVM, Hyper-V, and cloud machinery backends [changelog.md:61-63]().
*   **Anti-Evasion Patches**: Deployment scripts (`installer/kvm-qemu.sh`) sanitize QEMU and SeaBIOS device strings, replacing generic hypervisor identifiers with authentic hardware values [installer/kvm-qemu.sh:86-88]().
*   **Distributed Deployment**: Master-worker clusters leverage high-concurrency fetchers (`utils/go-fetcher`) for NFS-based report retrieval [changelog.md:116-117]().

Sources: [installer/kvm-qemu.sh:86-88](), [changelog.md:61-117]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/book/src/_images/screenshots/libvirt_error_virtmanager.png](docs/book/src/_images/screenshots/libvirt_error_virtmanager.png)
- [docs/book/src/installation/guest/additional_configuration.rst](docs/book/src/installation/guest/additional_configuration.rst)
- [docs/book/src/installation/guest/agent.rst](docs/book/src/installation/guest/agent.rst)
- [docs/book/src/installation/guest/index.rst](docs/book/src/installation/guest/index.rst)
- [docs/book/src/installation/guest/network.rst](docs/book/src/installation/guest/network.rst)
- [docs/book/src/installation/guest/requirements.rst](docs/book/src/installation/guest/requirements.rst)
- [docs/book/src/installation/guest/troubleshooting.rst](docs/book/src/installation/guest/troubleshooting.rst)
- [docs/book/src/installation/host/installation.rst](docs/book/src/installation/host/installation.rst)
- [installer/cape2.sh](installer/cape2.sh)
- [lib/cuckoo/common/demux.py](lib/cuckoo/common/demux.py)
- [lib/cuckoo/common/trim_utils.py](lib/cuckoo/common/trim_utils.py)
- [lib/cuckoo/common/utils.py](lib/cuckoo/common/utils.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



This page guides users through the installation process for CAPEv2, covering system requirements, automated installation scripts, host preparation, virtualization infrastructure, guest setup, and core service management [README.md:1](), [pyproject.toml:1-105](), [installer/cape2.sh:1-70](). CAPEv2 automates malware configuration extraction and payload analysis using an orchestrated host-guest architecture.

For details, see child pages:
- [Host Installation](#2.1)
- [Virtual Machine Setup](#2.2)
- [Guest Machine Configuration](#2.3)
- [Systemd Services and Process Management](#2.4)

---

## Installation Architecture

The following diagrams map installation script functions from `installer/cape2.sh` and execution components to deployed system artifacts and runtime entities.

### Installation Script to Component Mapping
```mermaid
graph TB
    subgraph "Installation_Scripts"
        ScriptCape["installer/cape2.sh"]
        ScriptConfig["cape-config.sh"]
    end
    
    subgraph "Installer_Functions"
        FuncDeps["Dependencies"]
        FuncSandbox["Sandbox"]
        FuncSystemd["Systemd"]
    end
    
    subgraph "Deployed_Artifacts"
        DirCape["$CAPE_ROOT<br/>Default: /opt/CAPEv2"]
        DbPostgres["PostgreSQL DB<br/>Table: tasks"]
        DbMongo["MongoDB DB<br/>Collection: analysis"]
        SysdUnits["/etc/systemd/system/<br/>cape.service<br/>cape-processor.service<br/>cape-web.service<br/>cape-rooter.service"]
    end
    
    ScriptCape --> FuncDeps
    ScriptCape --> FuncSandbox
    ScriptCape --> FuncSystemd
    ScriptConfig --> ScriptCape
    
    FuncDeps --> DbPostgres
    FuncDeps --> DbMongo
    FuncSandbox --> DirCape
    FuncSystemd --> SysdUnits
```
Sources: [installer/cape2.sh:18-35](), [installer/cape2.sh:138]()

### Host-to-Guest Code Entity Flow
```mermaid
graph TD
    subgraph "Host_System"
        HostOS["Host OS (e.g., Ubuntu)"]
        CapeRooter["utils/rooter.py"]
        CapeScheduler["cuckoo.py (Scheduler)"]
        CapeProcessor["utils/process.py (Processor)"]
        WebInterface["Django Web Interface"]
    end

    subgraph "Virtualization_Layer"
        KVMQEMU["KVM/QEMU Hypervisor"]
        Libvirt["libvirt (VM Management)"]
        NetworkBridge["NETWORK_IFACE (e.g., virbr1)"]
    end

    subgraph "Guest_VM"
        GuestOS["Guest OS (e.g., Windows, Linux)"]
        GuestAgent["agent/agent.py"]
        MonitorDLL["capemon.dll (Windows only)"]
    end

    WebInterface -- "Submits Tasks" --> CapeScheduler
    CapeScheduler -- "Manages VMs" --> Libvirt
    Libvirt -- "Controls VMs" --> KVMQEMU
    KVMQEMU -- "Hosts" --> GuestOS
    CapeScheduler -- "Communicates via HTTP" --> GuestAgent
    GuestAgent -- "Loads" --> MonitorDLL
    CapeRooter -- "Configures iptables" --> NetworkBridge
    NetworkBridge -- "Routes Traffic" --> GuestOS
    GuestOS -- "Sends Analysis Data" --> CapeScheduler
    CapeScheduler -- "Queues for" --> CapeProcessor
    CapeProcessor -- "Stores Results" --> WebInterface
```
Sources: [installer/cape2.sh:1](), [docs/book/src/installation/host/installation.rst:1-141]()

---

## 2.1. Host Installation

Host installation establishes the foundational environment for CAPEv2 on the host operating system (optimally Ubuntu 24.04 LTS). The automated script `installer/cape2.sh` handles system dependencies, database setup (PostgreSQL and MongoDB), Python environment configuration via Poetry or `uv`, and YARA compilation tools [installer/cape2.sh:18-31](), [docs/book/src/installation/host/installation.rst:10-123](). The script also supports installing optional components like Suricata, Volatility3, Prometheus, Grafana, and CrowdSecurity [installer/cape2.sh:25-51]().

Administrators should execute installation tasks under a dedicated unprivileged user (`cape`) while using `sudo` exclusively for system package installation and daemon configuration [installer/cape2.sh:98-98](), [docs/book/src/installation/host/installation.rst:134-141]().

For detailed instructions on dependency compilation, system hardening, and step-by-step execution of `installer/cape2.sh`, see [Host Installation](#2.1).

Sources: [installer/cape2.sh:1-1852](), [docs/book/src/installation/host/installation.rst:1-141]()

---

## 2.2. Virtual Machine Setup

CAPEv2 relies on hardware-accelerated virtualization via KVM/QEMU to isolate malware execution. The `installer/kvm-qemu.sh` script automates the installation of QEMU, libvirt, and associated networking bridges (`virbr1`) [docs/book/src/installation/host/installation.rst:21-28]().

To counteract anti-VM detection techniques employed by malware, the setup scripts replace identifiable QEMU strings and SeaBIOS signatures with generic hardware identifiers [docs/book/src/installation/host/installation.rst:30-35](). It is crucial to replace `<WOOT>` occurrences in `kvm-qemu.sh` with real hardware patterns for production environments to enhance stealth [docs/book/src/installation/host/installation.rst:30-35]().

For comprehensive walkthroughs on configuring libvirt, setting up isolated bridge networks, and applying anti-evasion patches, see [Virtual Machine Setup](#2.2).

Sources: [docs/book/src/installation/host/installation.rst:1-141]()

---

## 2.3. Guest Machine Configuration

Guest virtual machines (Windows and Linux) must be prepared with the appropriate runtime environments and communication agents. Windows guests require 32-bit (x86) Python 3 environments alongside supplementary packages for screenshot capture [docs/book/src/installation/guest/requirements.rst:14-22]().

The analysis agent (`agent/agent.py`) must be deployed within the guest and configured to launch with highest privileges upon system startup [docs/book/src/installation/guest/agent.rst:5-18](). Disabling User Access Control (UAC) and automatic updates is also recommended to prevent interference with analysis [docs/book/src/installation/guest/network.rst:14-28]().

For full instructions on guest software baselines, firewall configuration, static IP assignments, and agent persistence, see [Guest Machine Configuration](#2.3).

Sources: [docs/book/src/installation/guest/requirements.rst:1-53](), [docs/book/src/installation/guest/agent.rst:1-91](), [docs/book/src/installation/guest/network.rst:1-145]()

---

## 2.4. Systemd Services and Process Management

CAPEv2 delegates continuous operation to background systemd services managed via `systemctl` and monitored through `journalctl` [docs/book/src/installation/host/installation.rst:93-100](). The standard installation configures several primary unit files:

| Service Unit | Executable / Target | Purpose |
|--------------|---------------------|---------|
| `cape.service` | `cuckoo.py` | Main task scheduling and execution engine [installer/cape2.sh:22]() |
| `cape-processor.service` | `utils/process.py` | Post-analysis data extraction and reporting pipeline [installer/cape2.sh:22]() |
| `cape-web.service` | Django Web Application | REST API and web user interface [installer/cape2.sh:23]() |
| `cape-rooter.service` | `utils/rooter.py` | Privilege-separated network routing and `iptables` management [installer/cape2.sh:22]() |

For operational management, startup dependency ordering, and log inspection procedures, see [Systemd Services and Process Management](#2.4).

Sources: [installer/cape2.sh:18-35](), [docs/book/src/installation/host/installation.rst:93-100]()

---

# Page: Host Installation

# Host Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/book/src/_images/screenshots/libvirt_error_virtmanager.png](docs/book/src/_images/screenshots/libvirt_error_virtmanager.png)
- [docs/book/src/installation/guest/additional_configuration.rst](docs/book/src/installation/guest/additional_configuration.rst)
- [docs/book/src/installation/guest/agent.rst](docs/book/src/installation/guest/agent.rst)
- [docs/book/src/installation/guest/index.rst](docs/book/src/installation/guest/index.rst)
- [docs/book/src/installation/guest/network.rst](docs/book/src/installation/guest/network.rst)
- [docs/book/src/installation/guest/requirements.rst](docs/book/src/installation/guest/requirements.rst)
- [docs/book/src/installation/guest/troubleshooting.rst](docs/book/src/installation/guest/troubleshooting.rst)
- [docs/book/src/installation/host/installation.rst](docs/book/src/installation/host/installation.rst)
- [installer/cape2.sh](installer/cape2.sh)
- [lib/cuckoo/common/demux.py](lib/cuckoo/common/demux.py)
- [lib/cuckoo/common/trim_utils.py](lib/cuckoo/common/trim_utils.py)
- [lib/cuckoo/common/utils.py](lib/cuckoo/common/utils.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>





## Purpose and Scope

This page provides a detailed technical walkthrough for installing CAPEv2 on the host system. The host acts as the central orchestration layer, managing task execution, data ingestion, processing pipelines, and user interfaces. It covers system requirements, automated setup via `installer/cape2.sh`, Python virtual environment and dependency management, database provisioning, system hardening, and service management.

Sources: [installer/cape2.sh:1-1852](), [docs/book/src/installation/host/installation.rst:1-141]()

## Overview and Architecture

Host installation establishes the foundational environment for the CAPEv2 sandbox. The process involves configuring a virtualized Python environment (`pyproject.toml`), provisioning high-performance relational and document databases (PostgreSQL and MongoDB), integrating specialized forensic and static analysis tools, and securing the host against automated detection and web vulnerabilities.

The primary installation vector is the automated script `installer/cape2.sh`, which orchestrates dependency resolution, system hardening, and component deployment [installer/cape2.sh:1-180]().

**Diagram: CAPE Host Component Mapping to Code Entities**
```mermaid
graph TB
    subgraph "Logic_Orchestration [installer/cape2.sh]"
        Scheduler["cuckoo.py<br/>"Task Scheduling Loop""]
        Processor["process.py<br/>"Result Processing""]
        Rooter["utils/rooter.py<br/>"Network Routing""]
    end

    subgraph "Data_Persistence [pyproject.toml]"
        PG[("PostgreSQL<br/>"SQLAlchemy==2.0.41"")]
        Mongo[("MongoDB<br/>"pymongo>=4.0.1"")]
        SFlock["SFlock2<br/>"SFlock2[linux,shellcode]>=0.3.84""]
    end

    subgraph "External_Toolchain [pyproject.toml]"
        YARA["yara-python==4.5.1"]
        CAPA["flare-capa==10.0.0"]
        Volatility["Volatility3"]
    end

    subgraph "Web_Interaction [web/settings.py]"
        Django["Django>=4.2.18"]
        Gunicorn["gunicorn>=23.0.0"]
        Nginx["Nginx 1.27.3"]
    end

    Scheduler --> PG
    Processor --> Mongo
    Processor --> SFlock
    Processor --> YARA
    Processor --> CAPA
    Django --> PG
    Django --> Mongo
    Nginx --> Gunicorn
    Gunicorn --> Django
```
Sources: [installer/cape2.sh:107-133](), [pyproject.toml:35-92]()

## Automated Installation via `cape2.sh`

The `installer/cape2.sh` script is designed primarily for Ubuntu systems [installer/cape2.sh:163](). It automates the setup of system packages, users, and Python environments.

### Configuration Constants
The script exposes several static configuration variables at the top of the file that define runtime behaviors:
*   `NETWORK_IFACE`: The virtual interface sniffer target (default: `virbr1`) [installer/cape2.sh:89]().
*   `IFACE_IP`: The default gateway IP for the analysis network (default: `192.168.1.1`) [installer/cape2.sh:91]().
*   `PASSWD`: Default database password [installer/cape2.sh:95]().
*   `CAPE_ROOT`: Target installation directory (default: `/opt/CAPEv2`) [installer/cape2.sh:138]().

### Execution Modes
The installer supports modular commands to install specific subsystems:

| Command | Description |
| :--- | :--- |
| `Base` | Installs system dependencies, CAPE core structure, and systemd units [installer/cape2.sh:18](). |
| `All` | Full installation including all databases, Nginx, and monitoring suites [installer/cape2.sh:19](). |
| `Dependencies` | Installs system libraries and performance packages [installer/cape2.sh:21](). |
| `Nginx` | Compiles Nginx from source with ModSecurity and custom plugins [installer/cape2.sh:23](). |
| `Yara-x` | Installs the YARA-X pattern matching engine [installer/cape2.sh:29](). |
| `Volatility3` | Installs Volatility3 memory forensics framework and Windows symbols [installer/cape2.sh:30](). |
| `die` | Installs Detect It Easy for signature-based file type identification [installer/cape2.sh:42](). |

Sources: [installer/cape2.sh:9-70]()

## Python Environment & Dependency Management

CAPEv2 manages its Python dependencies through a virtualized environment defined in `pyproject.toml` [pyproject.toml:1-92]() and `requirements.txt` [requirements.txt:1-87]().

### Package Managers and Environment Mapping
The installation script supports two dependency managers, controlled via the `USE_UV` environment variable [installer/cape2.sh:140-154]().

**Diagram: Python Dependency Management Pipeline**
```mermaid
graph LR
    Config["cape2.sh<br/>"USE_UV Environment Variable""] --> ManagerSelect{"set_python_mgr()"}
    
    ManagerSelect -->|"USE_UV=true"| UV["uv binary<br/>"/usr/local/bin/uv""]
    ManagerSelect -->|"USE_UV=false"| Poetry["Poetry binary<br/>"/etc/poetry/bin/poetry""]
    
    UV --> Sync["pyproject.toml & requirements.txt"]
    Poetry --> Install["poetry.lock"]
    
    Sync --> VirtualEnv["Isolated Virtual Environment"]
    Install --> VirtualEnv
```
Sources: [installer/cape2.sh:140-154](), [pyproject.toml:1-92](), [requirements.txt:1-10]()

### Virtual Environment Activation
Once installed, command-line operations must be executed within the virtual environment context [docs/book/src/installation/host/installation.rst:120-123]():
```bash
sudo -u cape poetry run python3 cuckoo.py
```

Sources: [installer/cape2.sh:140-154](), [pyproject.toml:1-92](), [docs/book/src/installation/host/installation.rst:104-123]()

## System Hardening & Security

Host installation includes optional hardening measures to safeguard the infrastructure.

### ModSecurity and Nginx Integration
The `Nginx` installation target compiles Nginx with the ModSecurity Web Application Firewall (WAF) plugin [installer/cape2.sh:23, 50]() to protect the Django interface from common injection and request forgery vectors.

### CrowdSec Integration
The `install_crowdsecurity` function configures the CrowdSec security engine [installer/cape2.sh:172-180]():
1. Installs the CrowdSec local API daemon [installer/cape2.sh:174]().
2. Deploys the Nginx bouncer (`cs-nginx-bouncer`) to block flagged malicious addresses [installer/cape2.sh:105]().
3. Installs the `crowdsecurity/nginx` log collection rules.

Sources: [installer/cape2.sh:46, 105, 172-180]()

## Database Implementation

CAPEv2 utilizes a hybrid database architecture separating relational task structures from unstructured analysis artifacts.

### PostgreSQL (Task Metadata)
*   **Role**: Manages task queues, sample states, user accounts, and system configuration metadata [installer/cape2.sh:26]().
*   **Implementation**: Accessed via `SQLAlchemy==2.0.41` and `psycopg[binary]>=3.2.4` [pyproject.toml:39, 71]().

### MongoDB (Analysis Results)
*   **Role**: Stores high-volume, unstructured analysis reports, behavioral event logs, and extracted payloads [installer/cape2.sh:31]().
*   **Implementation**: Interfaced via `pymongo>=4.0.1` [pyproject.toml:63]().

Sources: [installer/cape2.sh:26-31](), [pyproject.toml:39, 63, 71]()

## Service Management

The installer configures multiple `systemd` units to manage background workers and network daemons.

**Diagram: Service Dependency Graph**
```mermaid
graph TD
    subgraph "Systemd_Services"
        ServiceRooter["cape-rooter.service<br/>"(Privileged)""]
        ServiceCape["cape.service<br/>"(Scheduler)""]
        ServiceWeb["cape-web.service<br/>"(Django)""]
        ServiceProc["cape-processor.service<br/>"(Results)""]
    end

    subgraph "Execution_Context"
        Venv["Poetry/UV VirtualEnv"]
        CapeUser["User: 'cape'"]
    end

    ServiceCape --> Venv
    ServiceWeb --> Venv
    ServiceProc --> Venv
    ServiceCape --> CapeUser
    ServiceWeb --> CapeUser
    ServiceProc --> CapeUser
    
    ServiceRooter -- "Provides Network" --> ServiceCape
    ServiceCape -- "Produces Logs" --> ServiceProc
    ServiceProc -- "Populates DB" --> ServiceWeb
```
Sources: [installer/cape2.sh:22](), [docs/book/src/installation/host/installation.rst:86-92]()

### Operational Management
*   **Service Restarts**: `systemctl restart <service_name>` [docs/book/src/installation/host/installation.rst:95]()
*   **Log Inspection**: `journalctl -u <service_name>` [docs/book/src/installation/host/installation.rst:99]()
*   **Privilege Separation**: Only system administration tasks and `utils/rooter.py` require `sudo`. Core application workers run under the dedicated `cape` system user [docs/book/src/installation/host/installation.rst:134-138]().

Sources: [installer/cape2.sh:22](), [docs/book/src/installation/host/installation.rst:86-141]()

---

# Page: Virtual Machine Setup

# Virtual Machine Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [README.md](README.md)
- [conf/default/vmwarerest.conf.default](conf/default/vmwarerest.conf.default)
- [docs/book/src/_images/screenshots/no_signatures.png](docs/book/src/_images/screenshots/no_signatures.png)
- [docs/book/src/_images/screenshots/signatures.png](docs/book/src/_images/screenshots/signatures.png)
- [docs/book/src/customization/signatures.rst](docs/book/src/customization/signatures.rst)
- [docs/book/src/finalremarks/index.rst](docs/book/src/finalremarks/index.rst)
- [docs/book/src/installation/guest/creation.rst](docs/book/src/installation/guest/creation.rst)
- [docs/book/src/installation/guest_physical/creation.rst](docs/book/src/installation/guest_physical/creation.rst)
- [docs/book/src/introduction/what.rst](docs/book/src/introduction/what.rst)
- [installer/kvm-qemu.sh](installer/kvm-qemu.sh)
- [lib/cuckoo/common/hypervisor_config.py](lib/cuckoo/common/hypervisor_config.py)
- [modules/machinery/esx.py](modules/machinery/esx.py)
- [modules/machinery/kvm.py](modules/machinery/kvm.py)
- [modules/machinery/multi.py](modules/machinery/multi.py)
- [modules/machinery/physical.py](modules/machinery/physical.py)
- [modules/machinery/proxmox.py](modules/machinery/proxmox.py)
- [modules/machinery/virtualbox.py](modules/machinery/virtualbox.py)
- [modules/machinery/vmware.py](modules/machinery/vmware.py)
- [modules/machinery/vmwarerest.py](modules/machinery/vmwarerest.py)
- [modules/machinery/vmwareserver.py](modules/machinery/vmwareserver.py)
- [modules/machinery/vsphere.py](modules/machinery/vsphere.py)
- [modules/machinery/xenserver.py](modules/machinery/xenserver.py)
- [tests/test_proxmox.py](tests/test_proxmox.py)

</details>



Configure KVM/QEMU virtualization infrastructure with anti-VM evasion patches, libvirt management, and machinery components.

---

## Overview

CAPEv2 employs a modular object-oriented machinery framework to abstract virtualization operations across diverse hypervisor backends [modules/machinery/kvm.py:8](), [modules/machinery/physical.py:15](), [modules/machinery/proxmox.py:11](), [modules/machinery/vsphere.py:14](). While supporting various virtualization platforms (KVM, VirtualBox, VMware, Azure, Proxmox, vSphere, AWS, and physical hardware), **KVM/QEMU** serves as the primary recommended platform due to its deep integration with custom anti-evasion patches and high performance.

The VM setup pipeline involves:
1. **Host Virtualization Stack Preparation**: Compiling patched versions of QEMU, SeaBIOS, and Libvirt with stripped virtualization signatures.
2. **Machinery Component Configuration**: Registering and configuring hypervisor access parameters, data source names (DSNs), and machine metadata.
3. **Guest Environment Initialization**: Ensuring snapshot states and network bindings match analysis requirements.

### Virtualization Stack Components

For KVM/QEMU deployments, CAPEv2 utilizes specialized build scripts (`installer/kvm-qemu.sh`) to patch and compile hypervisor binaries.

| Component | Role | Version Reference |
| :--- | :--- | :--- |
| **QEMU** | Hardware emulator and hypervisor backend | `9.2.2` [installer/kvm-qemu.sh:61]() |
| **SeaBIOS** | x86 BIOS implementation used by QEMU guests | `1.16.3` [installer/kvm-qemu.sh:65]() |
| **Libvirt** | Management API daemon controlling VM domains | `11.1.0` [installer/kvm-qemu.sh:64]() |

Sources: `[installer/kvm-qemu.sh:61-66]()`

---

## KVM/QEMU Anti-VM Evasion

Malware frequently checks for hypervisor artifacts via WMI queries, CPUID leaves, ACPI tables, and storage device model strings. The `installer/kvm-qemu.sh` automation script neutralizes these detection vectors by replacing hardcoded emulation strings at source level.

### Key String Modifications
* **CPUID Emulation**: Replaces standard QEMU CPU strings with commercial processor models such as `Intel(R) Core(TM) i3-4130 CPU` [installer/kvm-qemu.sh:79]().
* **Hypervisor Leaf Signatures**: Overwrites the `KVMKVMKVM\0\0\0` hypervisor signature with vendor strings like `GenuineIntel` [installer/kvm-qemu.sh:82-85]().
* **Storage Device Models**: Replaces generic disk strings with physical models like `SAMSUNG MZ76E120` [installer/kvm-qemu.sh:88]() and custom ATAPI/SCSI replacers [installer/kvm-qemu.sh:127-130]().
* **ACPI and BIOS Tables**: Patches ACPI table OEM IDs (replacing `BXPC` with custom board identifiers) and updates hardcoded BIOS/SMBIOS release dates [installer/kvm-qemu.sh:107-113](), [installer/kvm-qemu.sh:140-142]().

Sources: `[installer/kvm-qemu.sh:78-145]()`

---

## Machinery Architecture and Code Entities

The base `Machinery` abstract class defines the standard interface for guest management, implemented across specialized backend modules.

Title: "Machinery Class Hierarchy Mapping"

```mermaid
classDiagram
class Machinery {
    <<Abstract>>
    +start(label)
    +stop(label)
    +_status(label)
    +_initialize_check()
}
class LibVirtMachinery {
    <<Abstract>>
    +dsn: str
    +_lookup(label)
}
class KVM {
    +module_name: "kvm"
    +start(label)
    +store_vnc_port(label, task_id)
    +_get_interface(label)
}
class Physical {
    +module_name: "physical"
    +start(label)
    +stop(label)
    +isTaskigDone(hostID)
}
class Proxmox {
    +module_name: "proxmox"
    +find_vm(label)
    +wait_for_task(taskid, label, vm, node)
}
class vSphere {
    +module_name: "vsphere"
    +start(label)
    +stop(label)
    +dump_memory(label, path)
}
class VirtualBox {
    +module_name: "virtualbox"
    +start(label)
    +stop(label)
    +_status(label)
}

Machinery <|-- LibVirtMachinery
LibVirtMachinery <|-- KVM
Machinery <|-- Physical
Machinery <|-- Proxmox
Machinery <|-- vSphere
Machinery <|-- VirtualBox
```

Sources: `[modules/machinery/kvm.py:14-17]`, `[modules/machinery/physical.py:27-30]`, `[modules/machinery/proxmox.py:29-32]`, `[modules/machinery/vsphere.py:31-34]`, `[modules/machinery/virtualbox.py:24-27]()`

---

## Machinery Implementation Details & Data Flow

When the core task scheduler initiates an analysis task, it invokes lifecycle methods on the configured `Machinery` subclass. 

Title: "Machinery Execution Flow and Code Interaction"

```mermaid
sequenceDiagram
    participant Scheduler as "Scheduler Core"
    participant KVM as "KVM (modules/machinery/kvm.py)"
    participant LibVirt as "LibVirtMachinery"
    participant DB as "Database Engine"
    participant Guest as "Guest VM Domain"

    Scheduler->>KVM: "start(label)"
    KVM->>LibVirt: "super().start(label)"
    LibVirt->>Guest: "Revert Snapshot & Power On"
    Guest-->>LibVirt: "Domain Active"
    KVM->>KVM: "_get_interface(label)"
    KVM->>DB: "set_machine_interface(label, iface)"
    KVM->>KVM: "store_vnc_port(label, task_id)"
    KVM->>DB: "set_vnc_port(task_id, port)"
    KVM-->>Scheduler: "Machine Ready"
```

Sources: `[modules/machinery/kvm.py:39-58]()`

---

## Configuration and Management Subsystems

Each machinery plugin requires specific configuration parameters to communicate with its underlying hypervisor API.

### KVM Machinery
* **Implementation**: Managed by the `KVM` class in `modules/machinery/kvm.py` [modules/machinery/kvm.py:14-17]().
* **DSN Configuration**: Requires a valid libvirt Data Source Name (e.g., `qemu:///system`) defined in `kvm.conf` [modules/machinery/kvm.py:23-25]().
* **Interface Resolution**: `_get_interface(label)` parses the libvirt XML description (`XMLDesc()`) to locate the virtual network interface target device (`target dev`) [modules/machinery/kvm.py:28-37]().
* **VNC Extraction**: `store_vnc_port(label, task_id)` queries the domain graphics device element and records the VNC port for remote monitoring [modules/machinery/kvm.py:49-58]().

### Proxmox and vSphere Machinery
* **Proxmox**: Handled by the `Proxmox` class (`modules/machinery/proxmox.py`), using `proxmoxer` to query cluster resources, execute asynchronous task monitoring via `wait_for_task`, and resolve node handles [modules/machinery/proxmox.py:16-116](). Shutdown operations are managed via `lib/cuckoo/common/hypervisor_config.py` [lib/cuckoo/common/hypervisor_config.py:10-50]().
* **vSphere**: Implemented in `vSphere` (`modules/machinery/vsphere.py`) utilizing `pyVmomi` to manage ESXi/vCenter connections, snapshot validation, and guest memory dumping [modules/machinery/vsphere.py:19-158]().
* **VirtualBox**: Managed via `VirtualBox` (`modules/machinery/virtualbox.py`) interfacing with `VBoxManage` subprocesses for machine control and snapshot restoration [modules/machinery/virtualbox.py:59-91]().

### Physical Machinery
* **Implementation**: Managed by the `Physical` class (`modules/machinery/physical.py`) [modules/machinery/physical.py:27-30]().
* **FOG Integration**: Communicates with the FOG Project API using API tokens and task deployment queues [modules/machinery/physical.py:46-52]().
* **Readiness Verification**: The `isTaskigDone` method polls active tasks to confirm bare-metal re-imaging completion before polling the guest agent status endpoint [modules/machinery/physical.py:78-90](), [modules/machinery/physical.py:160-168]().

Sources: `[modules/machinery/kvm.py:14-58]`, `[modules/machinery/proxmox.py:16-160]`, `[modules/machinery/vsphere.py:19-160]`, `[modules/machinery/physical.py:27-168]`, `[modules/machinery/virtualbox.py:59-91]`, `[lib/cuckoo/common/hypervisor_config.py:10-50]()`

---

## Network and Traffic Sniffing Requirements

Virtual machine interfaces must be bound correctly to host bridge configurations (e.g., `virbr1`) so that auxiliary modules like the network sniffer can capture PCAP data without interference from host control traffic.

Sources: `[modules/machinery/kvm.py:39-48]()`

---

# Page: Guest Machine Configuration

# Guest Machine Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/agent.py](agent/agent.py)
- [agent/test_agent.py](agent/test_agent.py)
- [agent/test_python_architecture.py](agent/test_python_architecture.py)
- [analyzer/windows/modules/auxiliary/browsermonitor.py](analyzer/windows/modules/auxiliary/browsermonitor.py)
- [analyzer/windows/modules/packages/chromium_ext.py](analyzer/windows/modules/packages/chromium_ext.py)
- [analyzer/windows/modules/packages/firefox_ext.py](analyzer/windows/modules/packages/firefox_ext.py)
- [analyzer/windows/tests/modules/auxiliary/test_browsermonitor.py](analyzer/windows/tests/modules/auxiliary/test_browsermonitor.py)
- [analyzer/windows/tests/modules/packages/test_browser_ext.py](analyzer/windows/tests/modules/packages/test_browser_ext.py)
- [docs/book/src/installation/guest/linux.rst](docs/book/src/installation/guest/linux.rst)
- [docs/book/src/integrations/tracee-linux.rst](docs/book/src/integrations/tracee-linux.rst)
- [extra/linux_agent.sh](extra/linux_agent.sh)
- [lib/cuckoo/common/integrations/floss.py](lib/cuckoo/common/integrations/floss.py)
- [lib/cuckoo/common/integrations/strings.py](lib/cuckoo/common/integrations/strings.py)
- [modules/machinery/qemu.py](modules/machinery/qemu.py)
- [modules/reporting/browserext.py](modules/reporting/browserext.py)
- [web/templates/analysis/generic/_floss.html](web/templates/analysis/generic/_floss.html)

</details>



## Purpose and Scope

This document covers the preparation of Windows and Linux guest virtual machines for malware analysis within CAPEv2. It details operating system requirements, security feature deactivation, static network configuration, the deployment of the cross-platform CAPE agent (`agent/agent.py`), and automated analyzer orchestration.

For host-side virtual machine setup and hypervisor configuration, see [Virtual Machine Setup](2.2). For host installation procedures, see [Host Installation](2.1).

Sources: `[docs/book/src/installation/guest/linux.rst:1-116]`, `[agent/agent.py:48-57]`, `[modules/machinery/qemu.py:1-224]`

---

## Guest System Architecture & Communication Flow

The interaction between the CAPE host and the guest VM is coordinated by the guest management subsystem and `agent/agent.py`. The agent operates as a lightweight HTTP server inside the guest, listening for control commands from the host runner.

```mermaid
graph TB
    subgraph HostMachine["Host Machine"]
        GuestManagerClass["GuestManager lib/cuckoo/core/guest.py"]
        ResultServer["ResultServer lib/cuckoo/core/resultserver.py"]
    end
    
    subgraph GuestVM["Guest VM"]
        subgraph AgentProcess["agent.py"]
            MiniHTTPSrv["MiniHTTPServer agent/agent.py:170"]
            RequestHandler["MiniHTTPRequestHandler agent/agent.py:113"]
            StatusEP["GET /status agent/agent.py"]
            StoreEP["POST /store agent/agent.py"]
            ExecPyEP["POST /execpy agent/agent.py"]
        end
        
        subgraph AnalyzerSpace["Analyzer Space"]
            AnalyzerMain["analyzer.py"]
            SampleRun["malware.exe"]
        end
    end
    
    GuestManagerClass -->|"HTTP GET /status"| StatusEP
    GuestManagerClass -->|"HTTP POST /store"| StoreEP
    GuestManagerClass -->|"HTTP POST /execpy"| ExecPyEP
    
    ExecPyEP -->|"Spawns"| AnalyzerMain
    AnalyzerMain -->|"Executes"| SampleRun
    SampleRun -.->|"BSON Logs"| ResultServer
```
*Diagram 1: Guest-Host Communication Flow*

**Architecture Detail**: The host communicates with the guest via an HTTP API implemented by `agent/agent.py`. `agent/agent.py` defines `MiniHTTPServer` `[agent/agent.py:170-196]()` and `MiniHTTPRequestHandler` `[agent/agent.py:113-145]()` to handle incoming requests without external heavyweight framework dependencies. Once `/execpy` is invoked, the guest analyzer takes over sample execution.

Sources: `[agent/agent.py:113-232]`, `[agent/agent.py:48-57]`, `[docs/book/src/installation/guest/linux.rst:1-116]`

---

## Guest Operating System and Python Requirements

### Python Architecture Requirements

- **Windows Guests**: **Strictly 32-bit (x86) Python 3** (versions >= 3.10 and < 3.13 preferred). The low-level Windows injection and monitoring libraries (`capemon.dll`) require an x86 interpreter context `[docs/book/src/installation/guest/requirements.rst:13-21]()`.
- **Linux Guests**: Standard 64-bit (x64) Python 3 can be utilized `[docs/book/src/installation/guest/linux.rst:37-41]()`.
- **Python Packages**: The `Pillow` library should be installed via pip for desktop screenshot capture `[docs/book/src/installation/guest/linux.rst:55-63]()`, `[docs/book/src/installation/guest/requirements.rst:35-43]()`.

Sources: `[docs/book/src/installation/guest/requirements.rst:8-53]`, `[docs/book/src/installation/guest/linux.rst:34-64]`

---

## CAPE Agent Deployment & API Implementation

The agent script (`agent/agent.py`) listens on port 8000 using `MiniHTTPServer` `[agent/agent.py:170-196]()` and declares supported capabilities in `AGENT_FEATURES` `[agent/agent.py:49-57]()` (including `AGENT_VERSION = "0.23"` `[agent/agent.py:48]()`).

### Agent Endpoints and Features

| Endpoint | Method | Code Reference / Handler | Description |
| :--- | :--- | :--- | :--- |
| `/status` | GET | `agent.py` route handler `[agent/agent.py:48-57]()` | Returns agent status and version (`AGENT_VERSION = "0.23"`) `[agent/agent.py:48]()`. |
| `/store` | POST | `MiniHTTPRequestHandler` `[agent/agent.py:116-145]()` | Receives and extracts analysis bundles (`analyzer.zip`). |
| `/execpy` | POST | `agent.py` execution handler `[agent/agent.py:50-51]()` | Spawns the guest analyzer process. |
| `/execute` | POST | `agent.py` process runner `[agent/agent.py:51]()` | Executes arbitrary guest commands via `subprocess`. |
| `/mutex` | POST/DELETE | `post_mutex()` / `delete_mutex()` `[agent/agent.py:61-72]()` | Win32-specific mutex acquisition and release via `ctypes` and `kernel32.dll`. |

### Persistence and Startup

```mermaid
graph TB
    subgraph WindowsGuest["Windows Guest OS"]
        TaskScheduler["Task Scheduler Run with Highest Privileges"]
        StartFolder["Common Startup Folder C:\\ProgramData\\...\\StartUp"]
        AgentScript["agent.pyw Windowless Execution"]
    end
    
    TaskScheduler -->|"Executes at Logon"| AgentScript
    StartFolder -->|"Fallback / Legacy"| AgentScript
```
*Diagram 2: Windows Agent Persistence Mechanisms*

On Windows 10+, use **Task Scheduler** configured to "Run with highest privileges" at user logon. For legacy systems, place `agent.pyw` in the common startup folder to ensure proper permissions.

Sources: `[agent/agent.py:48-232]`, `[docs/book/src/installation/guest/agent.rst:1-92]`

---

## Linux Guest Configuration & Networking

For Linux guests (supported via QEMU/KVM machinery), network interfaces must be preconfigured with tap devices on the host and static addressing inside the guest `[docs/book/src/installation/guest/linux.rst:13-31, 97-101]()`.

```mermaid
graph TB
    subgraph HostBridge["Host Bridge & TAP"]
        Bridge["br0 / virbr0"]
        TapDev["tap_ubuntu_x64 utils/linux_mktaps.sh"]
    end
    
    subgraph LinuxGuestVM["Linux Guest VM"]
        CronAgent["crontab @reboot python3 agent.py"]
        UFW["ufw disable"]
        NTP["timedatectl set-ntp off"]
        TraceeDocker["Docker Image aquasec/tracee:0.20.0"]
    end
    
    Bridge -->|"Attaches"| TapDev
    TapDev -->|"QEMU netdev"| LinuxGuestVM
    CronAgent -->|"Auto-starts"| LinuxGuestVM
    TraceeDocker -->|"eBPF Tracing"| LinuxGuestVM
```
*Diagram 3: Linux Guest Networking and Agent Architecture*

### Linux Guest Setup Steps
1. **Network Taps**: Create tap devices on the host using `utils/linux_mktaps.sh` or manual `ip tuntap` commands linked to the bridge interface `[docs/book/src/installation/guest/linux.rst:13-31]()`.
2. **Dependencies**: Install Python3, `python3-pip`, and `systemtap-runtime` inside the Linux guest `[docs/book/src/installation/guest/linux.rst:51-64]()`.
3. **Agent Autostart**: Add a `crontab` entry (`@reboot python3 /path/to/agent.py`) to launch the agent automatically upon boot `[docs/book/src/installation/guest/linux.rst:65-69]()`.
4. **Noise Reduction**: Disable `ufw` `[docs/book/src/installation/guest/linux.rst:70-72]()`, disable NTP via `timedatectl` `[docs/book/src/installation/guest/linux.rst:73-75]()`, and mask `snapd.service` to prevent background network activity and updates `[docs/book/src/installation/guest/linux.rst:86-87]()`.
5. **Tracee (Optional)**: For enhanced Linux behavioral analysis, install Docker and pull the `aquasec/tracee:0.20.0` image within the guest `[docs/book/src/installation/guest/linux.rst:108-113]()`. This enables eBPF event tracing for advanced detection of fileless execution, syscall hooking, and other suspicious activities.

Sources: `[docs/book/src/installation/guest/linux.rst:1-116]`, `[modules/machinery/qemu.py:1-224]`, `[extra/linux_agent.sh:1-34]`

---

## Guest Hardening, Debloating, and Noise Reduction

To minimize sandbox fingerprinting and extraneous background noise:
- **Debloating**: Utilize optimization scripts to strip unnecessary background telemetry and pre-installed Windows applications `[docs/book/src/installation/guest/additional_configuration.rst:12-18]()`.
- **AutoLogon**: Configure registry keys for automatic login to support state restoration without manual intervention `[docs/book/src/installation/guest/additional_configuration.rst:39-52]()`.
- **Disable Windows Defender and Firewall**: Turn off real-time protection and firewall completely to prevent interference with malware execution `[docs/book/src/installation/guest/network.rst:12-28]`, `[docs/book/src/installation/guest/additional_configuration.rst:32-38]()`.
- **Disable Automatic Updates**: Stop and disable the Windows Update service and scheduled package checks on Linux `[docs/book/src/installation/guest/network.rst:27-31]`, `[docs/book/src/installation/guest/linux.rst:78-85]()`.

Sources: `[docs/book/src/installation/guest/additional_configuration.rst:1-52]`, `[docs/book/src/installation/guest/network.rst:9-40]`

---

## Snapshotting and Verification

Before finalizing the template VM snapshot:
1. Perform a clean guest reboot.
2. Verify agent responsiveness by executing requests against `agent/agent.py` endpoints from the host system `[docs/book/src/installation/guest/agent.rst:30-37]()`.
3. Save the clean state snapshot using QCOW2 format within the KVM/libvirt manager or QEMU machinery configuration `[modules/machinery/qemu.py:61-62]()`.

Sources: `[modules/machinery/qemu.py:183-202]`, `[agent/agent.py:170-196]`, `[docs/book/src/installation/guest/agent.rst:30-37]`

---

# Page: Systemd Services and Process Management

# Systemd Services and Process Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conf/copy_configs.sh](conf/copy_configs.sh)
- [conf/default/cape-processor.env.default](conf/default/cape-processor.env.default)
- [docs/book/src/installation/guest_physical/requirements.rst](docs/book/src/installation/guest_physical/requirements.rst)
- [lib/cuckoo/common/integrations/parse_pe.py](lib/cuckoo/common/integrations/parse_pe.py)
- [modules/auxiliary/sniffer.py](modules/auxiliary/sniffer.py)
- [systemd/README.md](systemd/README.md)
- [systemd/cape-dist.service](systemd/cape-dist.service)
- [systemd/cape-fstab.service](systemd/cape-fstab.service)
- [systemd/cape-processor.service](systemd/cape-processor.service)
- [systemd/cape-rooter.service](systemd/cape-rooter.service)
- [systemd/cape-web.service](systemd/cape-web.service)
- [systemd/cape.service](systemd/cape.service)
- [systemd/guac-web.service](systemd/guac-web.service)
- [tests/sniffer_tests.py](tests/sniffer_tests.py)
- [tests/test_autoprocess_yara_prewarm.py](tests/test_autoprocess_yara_prewarm.py)
- [uwsgi/cape.conf](uwsgi/cape.conf)
- [uwsgi/cape.ini](uwsgi/cape.ini)
- [uwsgi/capedist.ini](uwsgi/capedist.ini)
- [web/static/js/guac-playback.js](web/static/js/guac-playback.js)
- [web/templates/admin/captcha_login.html](web/templates/admin/captcha_login.html)
- [web/web/allauth_forms.py](web/web/allauth_forms.py)

</details>



This page documents the systemd service architecture used by CAPEv2 to manage its distributed components, including the core scheduler, the web interface, the rooter, and the post-analysis processing engine. CAPEv2 relies on a decoupled process model where different stages of the analysis lifecycle are handled by independent service units to ensure stability, fault isolation, and scalability.

Sources: [systemd/README.md:1-9]()

## Service Architecture and Startup Order

CAPEv2 utilizes multiple systemd unit files to ensure high availability and proper dependency management. The architecture is designed so that privileged operations (`cape-rooter.service`) start before the core logic (`cape.service`), and asynchronous worker components handle post-processing (`cape-processor.service`) and web traffic (`cape-web.service`).

### Core Service Dependency Graph

The following diagram illustrates the startup dependencies and data flow between the primary systemd units, bridging natural language descriptions with concrete code entry points and modules.

**Diagram: Systemd Unit Dependencies and Code Entity Mapping**
```mermaid
graph TD
    subgraph Privileged_Space_Root
        ROOTER["rooter.py"] --> CAPE_ROOTER["cape-rooter.service"]
    end

    subgraph User_Space_cape_user
        CORE["cuckoo.py"] --> CAPE_SERVICE["cape.service"]
        WEB["manage.py"] --> CAPE_WEB["cape-web.service"]
        PROC["process.py"] --> CAPE_PROC["cape-processor.service"]
    end

    CAPE_ROOTER -.->|"Wants/After"| CAPE_SERVICE
    CAPE_ROOTER -.->|"Wants/After"| CAPE_WEB
    CAPE_ROOTER -.->|"After"| CAPE_PROC
    
    CAPE_SERVICE -->|"ExecStart=poetry run python cuckoo.py"| SchedulerClass["Scheduler"]
    CAPE_PROC -->|"ExecStart=poetry run python utils/process.py"| ProcessModule["ProcessModule"]
    CAPE_WEB -->|"ExecStart=poetry run python manage.py"| DjangoApp["DjangoApp"]
    CAPE_ROOTER -->|"ExecStart=poetry run python rooter.py"| RooterDaemon["RooterDaemon"]

    SchedulerClass -->|"Task_Execution"| Database["Database"]
    Database -->|"Pending_Tasks"| ProcessModule
```
Sources: [systemd/cape.service:1-10](), [systemd/cape-web.service:1-10](), [systemd/cape-processor.service:1-27](), [systemd/cape-rooter.service:1-11]()

Sources: [systemd/cape.service:1-10](), [systemd/cape-web.service:1-10](), [systemd/cape-processor.service:1-27](), [systemd/cape-rooter.service:1-11]()

## Primary Service Units

### 1. cape-rooter.service
The rooter daemon is the only component that runs with root privileges. It is responsible for network manipulation, such as setting up VPNs, managing routing tables, and handling network-related tasks that require elevated permissions via Unix domain sockets.
*   **Command:** `/etc/poetry/bin/poetry run python rooter.py -g cape` [systemd/cape-rooter.service:10-10]()
*   **Role:** Provides an interface for the unprivileged `cape` user to perform network operations without full sudo access [systemd/cape-rooter.service:11-12]().
*   **WorkingDirectory:** `/opt/CAPEv2/utils/` [systemd/cape-rooter.service:8-8]().
*   **Restart Policy:** Restarts always with a 5-minute delay on failure [systemd/cape-rooter.service:13-14]().

Sources: [systemd/cape-rooter.service:1-17]()

### 2. cape.service
This is the core scheduler process (`cuckoo.py`). It monitors the database for new tasks, orchestrates the analysis lifecycle, and manages the VM machinery.
*   **Command:** `/etc/poetry/bin/poetry run python cuckoo.py` [systemd/cape.service:9-9]()
*   **Lifecycle:** Includes a `TimeoutStopSec=4m` to allow ongoing analyses to attempt a clean shutdown before receiving a `SIGTERM` followed by `SIGKILL` [systemd/cape.service:16-17]().
*   **Resource Limits:** Configured with `LimitNOFILE=100000` to handle high volumes of concurrent analysis artifacts and open sockets [systemd/cape.service:18-18]().

Sources: [systemd/cape.service:1-19]()

### 3. cape-processor.service
This service handles the post-analysis pipeline (`utils/process.py`). It processes raw behavioral logs, PCAPs, and memory dumps to generate structured reports and trigger signature matching.
*   **Command:** `/etc/poetry/bin/poetry run python utils/process.py` [systemd/cape-processor.service:26-26]()
*   **Concurrency:** Controlled via environment variables such as `CAPE_PARALLEL` (default 7) and `CAPE_MAXTASKSPERCHILD` (default 7) [systemd/cape-processor.service:12-13]().
*   **Timeout:** The `CAPE_PROCESSING_TIMEOUT` variable sets a processing timeout (default 900 seconds) per task [systemd/cape-processor.service:11-11]().
*   **Environment Overrides:** Supports user-defined overrides via `/opt/CAPEv2/conf/cape-processor.env` and `/opt/CAPEv2/custom/conf/cape-processor.env` [systemd/cape-processor.service:23-24]().

Sources: [systemd/cape-processor.service:1-33]()

### 4. cape-web.service
The Django-based web interface and REST API service.
*   **Command:** `/etc/poetry/bin/poetry run python manage.py runserver_plus 0.0.0.0:8000 --traceback --keep-meta-shutdown` [systemd/cape-web.service:9-9]()
*   **Dependencies:** Explicitly wants and runs after `cape-rooter.service` [systemd/cape-web.service:4-5]().

Sources: [systemd/cape-web.service:1-18]()

### 5. Additional Auxiliary Services
*   **suricata-update.service / timer:** Periodically updates network intrusion detection rules.
*   **cape-dist.service:** Manages distributed worker node communication and synchronization [uwsgi/capedist.ini:1-30]().
*   **guac-web.service:** Manages Apache Guacamole integration for real-time interactive desktop viewing.

Sources: [systemd/README.md:1-9](), [uwsgi/capedist.ini:1-30]()

## Production Deployment (uWSGI/Nginx)

In production environments, CAPEv2 web and API components are typically served via uWSGI and proxied by Nginx to handle high concurrency, TLS termination, and security features.

### uWSGI Configuration
The web interface is served using uWSGI with settings defined in `uwsgi/cape.ini`:
*   **Process Management:** Configured with `processes = 10` and `workers = 10` to handle incoming web and API traffic [uwsgi/cape.ini:21-22]().
*   **Python Integration:** Points to `web/wsgi.py` and sets `DJANGO_SETTINGS_MODULE=web.settings` [uwsgi/cape.ini:15-16]().
*   **Reloading:** Monitors `/tmp/capeuwsgireload` via `touch-reload` to trigger a graceful reload of the application [uwsgi/cape.ini:32-32]().

Sources: [uwsgi/cape.ini:1-32]()

### Nginx Integration and ModSecurity
Nginx proxies client requests to the uWSGI socket (`127.0.0.1:8000`), applies ModSecurity rule files (`/etc/nginx/modsec/main.conf`), handles SSL termination, and serves static files directly from `/opt/CAPEv2/web/static/` [uwsgi/cape.conf:31-78]().

Sources: [uwsgi/cape.conf:1-79]()

## Process Management and Lifecycle

CAPEv2 manages task execution and inter-process communication through structured entry points and helper utilities.

### Code Entity Mapping for Process Management

The following diagram maps high-level system components and service units to the specific code classes and functions that execute them.

**Diagram: Code Entity Mapping for Execution Flow**
```mermaid
graph LR
    subgraph Systemd_Services
        SERVICE_CAPE["cape.service"]
        SERVICE_PROC["cape-processor.service"]
        SERVICE_WEB["cape-web.service"]
    end

    subgraph Python_Entry_Points
        EP_CUCKOO["cuckoo.py"]
        EP_PROCESS["utils/process.py"]
        EP_MANAGE["web/manage.py"]
    end

    subgraph Internal_Code_Entities
        ENTITY_SCHEDULER["lib.cuckoo.core.scheduler.Scheduler"]
        ENTITY_PROCESS["utils.process.process"]
    end

    SERVICE_CAPE --> EP_CUCKOO
    SERVICE_PROC --> EP_PROCESS
    SERVICE_WEB --> EP_MANAGE

    EP_CUCKOO --> ENTITY_SCHEDULER
    EP_PROCESS --> ENTITY_PROCESS
```
Sources: [systemd/cape.service:9-9](), [systemd/cape-processor.service:26-26](), [systemd/cape-web.service:9-9]()

Sources: [systemd/cape.service:9-9](), [systemd/cape-processor.service:26-26](), [systemd/cape-web.service:9-9]()

### Privilege Separation and Socket Communication
Privileged operations on the host (such as manipulating `fstab` or network routing via `rooter.py`) are handled via Unix domain sockets using socket utilities. Unprivileged worker processes send JSON-encoded commands over these sockets to daemons running as `root` [systemd/cape-rooter.service:10-12]().

Sources: [systemd/cape-rooter.service:7-17]()

### Resource Limits and Operational Management
*   **File Descriptors:** Systemd configurations apply `LimitNOFILE=100000` to `cape.service` and `cape-processor.service` to prevent `too many open files` errors during heavy sample extraction [systemd/cape.service:18-18](), [systemd/cape-processor.service:31-31](), [systemd/README.md:11-16](). Global systemd limits can be adjusted in `/etc/systemd/system.conf` using `DefaultLimitNOFILE=1048576` [systemd/README.md:14-15]().
*   **Journalctl Operations:** Operational logs and troubleshooting are performed using systemd commands:
    ```bash
    sudo systemctl status cape
    journalctl -u cape-web.service -r
    ```
    [systemd/README.md:83-95]()

Sources: [systemd/cape.service:18-18](), [systemd/cape-processor.service:31-31](), [systemd/README.md:11-95]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cuckoo.py](cuckoo.py)
- [lib/cuckoo/common/abstracts.py](lib/cuckoo/common/abstracts.py)
- [lib/cuckoo/common/suricata_detection.py](lib/cuckoo/common/suricata_detection.py)
- [lib/cuckoo/core/database.py](lib/cuckoo/core/database.py)
- [lib/cuckoo/core/guest.py](lib/cuckoo/core/guest.py)
- [lib/cuckoo/core/log.py](lib/cuckoo/core/log.py)
- [lib/cuckoo/core/machinery_manager.py](lib/cuckoo/core/machinery_manager.py)
- [lib/cuckoo/core/plugins.py](lib/cuckoo/core/plugins.py)
- [lib/cuckoo/core/resultserver.py](lib/cuckoo/core/resultserver.py)
- [lib/cuckoo/core/scheduler.py](lib/cuckoo/core/scheduler.py)
- [lib/cuckoo/core/startup.py](lib/cuckoo/core/startup.py)
- [tests/test_log.py](tests/test_log.py)
- [tests/test_resultserver_dedup.py](tests/test_resultserver_dedup.py)
- [tests/test_suricata_naming.py](tests/test_suricata_naming.py)
- [utils/process.py](utils/process.py)

</details>



## Purpose and Scope

This document describes the host-side runtime architecture of CAPEv2: the processes, classes, and data flows that form the orchestration layer. It explains how `Scheduler` [lib/cuckoo/core/scheduler.py:51-75](), `MachineryManager` [lib/cuckoo/common/abstracts.py:109-128](), `AnalysisManager` [lib/cuckoo/core/scheduler.py:23-23](), `ResultServer` [cuckoo.py:27](), and the post-analysis pipeline compose into a working analysis system.

This page intentionally stays at the overview level. For subsystem detail, refer to the child pages:
- [Task Orchestration and Scheduling](#3.1) — Document the `Scheduler` class [lib/cuckoo/core/scheduler.py:51-75](), `AnalysisManager` threads [lib/cuckoo/core/scheduler.py:23-23](), machinery allocation, and the main scheduling loop that drives task execution.
- [Plugin System and Extensibility](#3.2) — Explain the abstract base classes (`Processing`, `Signature`, `Reporting`, `Machinery`, `Auxiliary`) [lib/cuckoo/common/abstracts.py:84-200]() and how CAPEv2 dynamically loads and executes plugin modules.
- [Host-Guest Communication](#3.3) — Detail the communication mechanisms between host and guest, including pipe servers, result servers, and data exfiltration protocols.
- [Guest Analysis Framework](#3.4) — Document the `analyzer.py` orchestrator running inside guest VMs, including process management, DLL injection coordination, and artifact collection.
- [Database Architecture](#3.5) — Explain the hybrid database design using PostgreSQL for task metadata [lib/cuckoo/core/database.py:83-130]() and MongoDB/Elasticsearch for analysis results, including schema and query patterns.
- [Data Management and Cleanup](#3.6) — Document the cleanup system (`cleaners.py`), MongoDB file deduplication, storage lifecycle management, and disk space monitoring.
- [Linux Guest Analysis](#3.7) — Document the Linux analyzer (`analyzer/linux/analyzer.py`), Linux analysis packages and auxiliary modules, and host-side strace log processing.

Sources: [cuckoo.py:98-109](), [lib/cuckoo/core/scheduler.py:51-75]()

---

## System Processes

CAPEv2 runs as four distinct host processes. They share state through PostgreSQL and on-disk analysis directories (`storage/analyses/<task_id>/`).

| systemd Service | Entry Point | Primary Responsibilities |
|---|---|---|
| `cape.service` | `cuckoo.py` | Task scheduling, VM lifecycle, and result reception. |
| `cape-processor.service` | `utils/process.py` | Post-analysis processing, signatures, and reporting. |
| `cape-web.service` | `web/manage.py` | Django web UI and REST API. |
| `cape-rooter.service` | `utils/rooter.py` | Privileged network rule management (requires root). |

`cape.service` and `cape-processor.service` are decoupled at the process level. `cape.service` marks a task completed in PostgreSQL and writes artifacts to disk; `cape-processor.service` polls for those records independently.

Sources: [cuckoo.py:98-109](), [utils/process.py:101-182]()

---

## Host-Side Component Map

Title: "Host-Side Components Mapped to Code Entities"

```mermaid
graph TB
    subgraph cape_service["cape.service (cuckoo.py)"]
        CuckooMain["cuckoo.py cuckoo_main()"]
        InitDB["init_database() lib/cuckoo/core/database.py"]
        RS["ResultServer lib/cuckoo/core/resultserver.py"]
        Sched["Scheduler lib/cuckoo/core/scheduler.py"]
    end

    subgraph per_task["Per-task thread"]
        AM["AnalysisManager lib/cuckoo/core/scheduler.py"]
    end

    subgraph machinery["MachineryManager + plugin"]
        MM["MachineryManager lib/cuckoo/core/scheduler.py"]
        MachPlugin["Machinery subclass lib/cuckoo/common/abstracts.py"]
    end

    subgraph processor_service["cape-processor.service (utils/process.py)"]
        Proc["process() utils/process.py"]
        RunP["RunProcessing lib/cuckoo/core/plugins.py"]
        RunS["RunSignatures lib/cuckoo/core/plugins.py"]
        RunR["RunReporting lib/cuckoo/core/plugins.py"]
    end

    subgraph rooter_service["cape-rooter.service"]
        Rooter["rooter daemon lib/cuckoo/core/rooter.py"]
    end

    subgraph storage["Storage"]
        PG[("PostgreSQL lib/cuckoo/core/database.py")]
        Disk["Disk: storage/analyses/"]
        Mongo[("MongoDB dev_utils/mongodb.py")]
    end

    CuckooMain --> InitDB
    CuckooMain --> RS
    CuckooMain --> Sched
    Sched --> AM
    Sched --> MM
    AM --> MM
    MM --> MachPlugin
    RS --> Disk
    AM --> PG
    AM -.->|"Unix socket"| Rooter
    Proc --> RunP --> RunS --> RunR
    Proc --> PG
    RunP --> Disk
    RunR --> Mongo
```

Sources: [cuckoo.py:98-109](), [lib/cuckoo/core/scheduler.py:51-75](), [utils/process.py:101-182](), [lib/cuckoo/common/abstracts.py:109-125]()

---

## Task Orchestration and Scheduling

The scheduler loop polls the database for pending tasks, coordinates machinery allocation via `MachineryManager`, and spawns `AnalysisManager` [lib/cuckoo/core/scheduler.py:23-23]() threads to manage the complete lifecycle of each analysis task [lib/cuckoo/core/scheduler.py:51-142](). The `Scheduler` class [lib/cuckoo/core/scheduler.py:51-75]() manages the overall state of the analysis process, including handling task timeouts and ensuring sufficient disk space [lib/cuckoo/core/scheduler.py:91-153]().

For full technical details, see [Task Orchestration and Scheduling](#3.1).

Sources: [lib/cuckoo/core/scheduler.py:51-142]()

---

## Plugin System and Extensibility

CAPEv2 relies on a dynamic plugin architecture that discovers and registers modules for processing, signatures, reporting, machinery, and auxiliary tasks [lib/cuckoo/core/plugins.py:66-121](), using abstract base classes defined across core modules [lib/cuckoo/common/abstracts.py:84-200](). The `import_package` function [lib/cuckoo/core/plugins.py:66-104]() is responsible for loading all modules from a given package, while `load_plugins` [lib/cuckoo/core/plugins.py:106-121]() identifies and registers classes that inherit from the abstract base classes.

For full technical details, see [Plugin System and Extensibility](#3.2).

Sources: [lib/cuckoo/core/plugins.py:66-121](), [lib/cuckoo/common/abstracts.py:84-200]()

---

## Host-Guest Communication

Communication between the host sandbox and guest virtual machines is established via result servers, socket connections, and HTTP communication channels managed by the guest management layer [lib/cuckoo/common/abstracts.py:152-191](). The `ResultServer` [cuckoo.py:27]() is a key component in this communication, handling the reception of analysis results from the guest.

For full technical details, see [Host-Guest Communication](#3.3).

Sources: [lib/cuckoo/common/abstracts.py:152-191](), [cuckoo.py:27]()

---

## Guest Analysis Framework

Inside the guest VM, the `analyzer.py` orchestrator controls sample execution, process monitoring coordination, DLL injection, and artifact collection. This framework is crucial for capturing behavioral data during the analysis.

For full technical details, see [Guest Analysis Framework](#3.4).

Sources: [lib/cuckoo/core/scheduler.py:23-23]()

---

## Database Architecture

CAPEv2 utilizes a hybrid database approach combining PostgreSQL for task metadata, VM states, and multi-tenancy controls [lib/cuckoo/core/database.py:83-130]() with MongoDB or Elasticsearch for storing rich analysis results and behavioral logs. The `_Database` class [lib/cuckoo/core/database.py:83-130]() provides an interface for interacting with the PostgreSQL database, managing tasks, guests, machines, samples, and audits.

For full technical details, see [Database Architecture](#3.5).

Sources: [lib/cuckoo/core/database.py:83-130]()

---

## Data Management and Cleanup

Storage lifecycles, file deduplication, and cleanup routines (`cleaners.py`) maintain disk health and manage analysis artifacts over time. The `free_space_monitor` [lib/cuckoo/common/cleaners_utils.py:18]() function helps in monitoring available disk space to prevent issues during analysis.

For full technical details, see [Data Management and Cleanup](#3.6).

Sources: [lib/cuckoo/common/cleaners_utils.py:18]()

---

## Linux Guest Analysis

CAPEv2 supports Linux guest analysis via specialized components including the Linux analyzer (`analyzer/linux/analyzer.py`), auxiliary modules, and host-side `strace` log processing for process tree reconstruction. Configuration flags control the activation and mode of Linux analysis [lib/cuckoo/core/database.py:59-60]().

For full technical details, see [Linux Guest Analysis](#3.7).

Sources: [lib/cuckoo/core/database.py:59-60]()

---

## Post-Analysis Processing Pipeline

Title: "Processing Pipeline and Code Entities"

```mermaid
graph LR
    PG[("PostgreSQL\nTASK_COMPLETED")] --> poll["task poll loop\nutils/process.py"]
    poll --> process_fn["process()\nutils/process.py"]
    process_fn --> RunProcessing["RunProcessing\nlib/cuckoo/core/plugins.py"]

    RunProcessing --> CAPE_py["CAPE.py\nmodules/processing/CAPE.py"]
    RunProcessing --> behavior_py["behavior.py\nmodules/processing/behavior.py"]

    RunProcessing --> RunSignatures["RunSignatures\nlib/cuckoo/core/plugins.py"]
    RunSignatures --> sig_mods["modules/signatures/**/*.py"]
    RunSignatures --> RunReporting["RunReporting\nlib/cuckoo/core/plugins.py"]

    RunReporting --> MongoDB[("MongoDB\nanalysis collection")]
    RunReporting --> JSONdump["JSON report\nstorage/analyses/ID/reports/"]
```

Sources: [utils/process.py:101-191](), [lib/cuckoo/core/plugins.py:136-220]()

---

# Page: Task Orchestration and Scheduling

# Task Orchestration and Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conf/default/auxiliary.conf.default](conf/default/auxiliary.conf.default)
- [conf/default/az.conf.default](conf/default/az.conf.default)
- [conf/default/mitmdump.conf.default](conf/default/mitmdump.conf.default)
- [lib/cuckoo/common/abstracts.py](lib/cuckoo/common/abstracts.py)
- [lib/cuckoo/core/analysis_manager.py](lib/cuckoo/core/analysis_manager.py)
- [lib/cuckoo/core/database.py](lib/cuckoo/core/database.py)
- [lib/cuckoo/core/guest.py](lib/cuckoo/core/guest.py)
- [lib/cuckoo/core/log.py](lib/cuckoo/core/log.py)
- [lib/cuckoo/core/machinery_manager.py](lib/cuckoo/core/machinery_manager.py)
- [lib/cuckoo/core/resultserver.py](lib/cuckoo/core/resultserver.py)
- [lib/cuckoo/core/rooter.py](lib/cuckoo/core/rooter.py)
- [lib/cuckoo/core/scheduler.py](lib/cuckoo/core/scheduler.py)
- [modules/auxiliary/Mitmdump.py](modules/auxiliary/Mitmdump.py)
- [tests/test_analysis_manager.py](tests/test_analysis_manager.py)
- [tests/test_log.py](tests/test_log.py)
- [tests/test_resultserver_dedup.py](tests/test_resultserver_dedup.py)
- [utils/rooter.py](utils/rooter.py)

</details>



This page documents the host-side orchestration and scheduling layer of CAPEv2. It details the main execution loop implemented by the `Scheduler` class `[lib/cuckoo/core/scheduler.py:51-88]`, task management and database models `[lib/cuckoo/core/database.py:83-146]`, virtual machine allocation via `MachineryManager` and the `Machinery` abstract base class `[lib/cuckoo/common/abstracts.py:109-200]`, and end-to-end task execution managed by `AnalysisManager` threads `[tests/test_analysis_manager.py:110-154]`.

---

## 1. Entrypoint and Initialization (`cuckoo.py` & `startup.py`)

`cuckoo.py` acts as the primary execution entrypoint for the main sandbox orchestrator service (`cape.service`). It sets up the environment, verifies working directories, and initiates the scheduler loop `[lib/cuckoo/core/scheduler.py:51-88]()`.

The initialization sequence executes in two primary stages:
1. `cuckoo_init()`: Validates working directories, checks configuration files, initializes database schemas via SQLAlchemy `[lib/cuckoo/core/database.py:123-145]`, verifies rooter permissions, loads auxiliary and routing modules, and starts the `ResultServer` singleton `[lib/cuckoo/common/abstracts.py:152-192]()`.
2. `cuckoo_main()`: Instantiates the `Scheduler` class with an optional maximum analysis count limit and invokes `sched.start()` `[lib/cuckoo/core/scheduler.py:62-75]()`.

```mermaid
graph TD
    subgraph "Code Entity Space: cuckoo.py & startup.py"
    A["cuckoo.py"] -->|Calls| B["cuckoo_init()"]
    B -->|Calls| C["check_working_directory()"]
    C -->|Calls| D["init_database() [lib/cuckoo/core/database.py:94]"]
    D -->|Calls| E["init_rooter()"]
    E -->|Calls| F["init_routing()"]
    F -->|Calls| G["ResultServer() [lib/cuckoo/common/abstracts.py:189]"]
    G -->|Proceeds| H["cuckoo_main()"]
    H -->|Instantiates| I["Scheduler [lib/cuckoo/core/scheduler.py:51]"]
    I -->|Invokes| J["Scheduler.start() [lib/cuckoo/core/scheduler.py:51]"]
    end
```

Sources: [lib/cuckoo/core/database.py:94-145](), [lib/cuckoo/core/scheduler.py:51-88](), [lib/cuckoo/common/abstracts.py:152-192]()

---

## 2. Task State Machine and Database Models

Tasks persist through lifecycle states managed via SQLAlchemy models in `lib/cuckoo/core/database.py` and state constants in `lib/cuckoo/core/data/task.py`. The `_Database` class inherits from mixins (`TasksMixIn`, `GuestsMixIn`, `MachinesMixIn`, `SamplesMixIn`, `AuditsMixIn`) to handle database connections, session scoping, and schema verification against `SCHEMA_VERSION` `[lib/cuckoo/core/database.py:52-146]`.

```mermaid
stateDiagram-v2
    [*] --> TASK_PENDING : "db.add_path() / add_url()"
    TASK_PENDING --> TASK_RUNNING : "Scheduler dispatches AnalysisManager"
    TASK_RUNNING --> TASK_COMPLETED : "AnalysisManager sets on success"
    TASK_RUNNING --> TASK_FAILED_ANALYSIS : "AnalysisManager sets on error"
```

Sources: [lib/cuckoo/core/database.py:52-146]()

---

## 3. The Main Scheduling Loop (`Scheduler` Class)

The `Scheduler` class (`lib/cuckoo/core/scheduler.py`) manages the main execution loop, monitors thread limits, handles disk space constraints, and dispatches pending tasks to `AnalysisManager` threads `[lib/cuckoo/core/scheduler.py:51-88]`.

### `LoopState` and `SchedulerCycleDelay`
* `LoopState`: Integer enum representing scheduler runtime status (`RUNNING`, `PAUSED`, `STOPPING`, `INACTIVE`) `[lib/cuckoo/core/scheduler.py:33-40]`.
* `SchedulerCycleDelay`: Defines sleep durations between loop iterations based on conditions such as `SUCCESS`, `NO_PENDING_TASKS`, `MAX_MACHINES_RUNNING`, `SCHEDULER_PAUSED`, and `LOW_DISK_SPACE` `[lib/cuckoo/core/scheduler.py:42-49]`.

```mermaid
stateDiagram-v2
    [*] --> INACTIVE
    INACTIVE --> RUNNING : "Scheduler.start()"
    RUNNING --> PAUSED : "signal_handler(SIGUSR1)"
    PAUSED --> RUNNING : "signal_handler(SIGUSR2)"
    RUNNING --> STOPPING : "signal_handler(SIGHUP/SIGTERM)"
    STOPPING --> INACTIVE : "wait_for_running_analyses_to_finish()"
```

### Main Loop Execution: `do_main_loop_work()`
Every iteration of the scheduling loop invokes `Scheduler.do_main_loop_work()` `[lib/cuckoo/core/scheduler.py:88]`:
1. Monitors active `AnalysisManager` threads to detect stuck virtual machines exceeding maximum runtime thresholds (`timeout + critical + stuck_seconds + vm_state`) `[lib/cuckoo/core/scheduler.py:91-101]`.
2. Captures stack traces of stuck threads using `sys._current_frames()` and invokes `analysis.machinery_manager.stop_machine()` `[lib/cuckoo/core/scheduler.py:109-124]`.
3. Checks disk space via `is_short_on_disk_space()` and delays scheduling if disk space is low `[lib/cuckoo/core/scheduler.py:149-150]`.
4. Queries serviceable tasks and instantiates `AnalysisManager` threads `[lib/cuckoo/core/scheduler.py:51-88]`.

```mermaid
flowchart TD
    A["Scheduler.do_main_loop_work [lib/cuckoo/core/scheduler.py:88]"] --> B["Monitor stuck VMs & thread stacks [lib/cuckoo/core/scheduler.py:91]"]
    B --> C{"LoopState == STOPPING [lib/cuckoo/core/scheduler.py:134]"}
    C -->|"Yes"| D["wait_for_running_analyses_to_finish [lib/cuckoo/core/scheduler.py:136]"]
    C -->|"No"| E{"is_short_on_disk_space [lib/cuckoo/core/scheduler.py:149]"}
    E -->|"Yes"| F["Return SchedulerCycleDelay.LOW_DISK_SPACE [lib/cuckoo/core/scheduler.py:150]"]
    E -->|"No"| G["find_next_serviceable_task"]
    G --> H{"Task found?"}
    H -->|"Yes"| I["Instantiate AnalysisManager [lib/cuckoo/core/analysis_manager.py:118]"]
    I --> J["prepare_task_and_machine_to_start [lib/cuckoo/core/analysis_manager.py:158]"]
    J --> K["AnalysisManager.start"]
```

Sources: [lib/cuckoo/core/scheduler.py:33-285]()

---

## 4. Machinery Allocation (`Machinery` and `MachineryManager`)

When analysis tasks require guest virtualization (categories such as `file` or `url`), the `Scheduler` interacts with `MachineryManager` and concrete subclasses of the `Machinery` abstract base class (`lib/cuckoo/common/abstracts.py`) to allocate virtual machines `[lib/cuckoo/common/abstracts.py:109-200]`.

* **Configuration Parsing**: `Machinery.initialize()` reads configuration files, populates machine properties (`id`, `label`, `platform`, `ip`, `arch`, `snapshot`, `interface`), and registers them via `db.add_machine()` `[lib/cuckoo/common/abstracts.py:138-200]`.
* **Machine Locking**: Selected machines are locked via `db.lock_machine()` during analysis assignment to prevent concurrent re-allocation `[lib/cuckoo/core/analysis_manager.py:167-167]`.

Sources: [lib/cuckoo/common/abstracts.py:109-200](), [lib/cuckoo/core/analysis_manager.py:167-167]()

---

## 5. Analysis Execution (`AnalysisManager` Threads)

`AnalysisManager` subclasses `threading.Thread` and manages the complete execution lifecycle of an analysis task `[tests/test_analysis_manager.py:110-154]`.

```mermaid
sequenceDiagram
    participant Sched as "Scheduler [lib/cuckoo/core/scheduler.py]"
    participant AM as "AnalysisManager [lib/cuckoo/core/analysis_manager.py]"
    participant MM as "MachineryManager [lib/cuckoo/core/machinery_manager.py]"
    participant DB as "Database [lib/cuckoo/core/database.py]"

    Sched->>+AM: "AnalysisManager(task, machine)"
    Sched->>AM: "prepare_task_and_machine_to_start()"
    AM->>DB: "db.set_task_status(TASK_RUNNING)"
    AM->>DB: "db.assign_machine_to_task(task, machine)"
    AM->>DB: "db.lock_machine(machine)"
    Sched->>AM: "AnalysisManager.start()"
    Note over AM: "Child thread execution begins"
    AM->>AM: "init_storage() [storage/analyses/<id>]"
    AM->>MM: "machinery_manager.start_machine(machine)"
    AM->>AM: "GuestManager.run_analysis()"
    AM->>MM: "machinery_manager.stop_machine(machine)"
    AM->>DB: "db.set_status(TASK_COMPLETED)"
    AM->>DB: "db.unlock_machine(machine)"
    AM->>-Sched: "analysis_finished(self)"
```

Sources: [lib/cuckoo/core/scheduler.py:81-87](), [tests/test_analysis_manager.py:110-154]()

---

## 6. Network Routing and Rooter Integration

For tasks requiring internet routing or decoupled next-hop egress (`[nexthop]`), `AnalysisManager` communicates with the privilege-separated rooter daemon `[lib/cuckoo/common/abstracts.py:109-125]`.

* **Gateway Selection**: Evaluates available gateway profiles, verifies link liveness, and applies round-robin or random selection policies `[lib/cuckoo/core/rooter.py:78-100]`.
* **Rooter Commands**: Sends commands via socket to execute `iproute2` and `iptables` rules configuring policy routing tables, source routing, NAT masquerading, and fail-closed blackhole policies `[lib/cuckoo/core/rooter.py:62-66]`.

Sources: [lib/cuckoo/common/abstracts.py:109-140](), [lib/cuckoo/core/rooter.py:62-100]()

---

## 7. Signal Handling and Operational Control

The scheduler process registers UNIX signal handlers to facilitate administrative operations `[lib/cuckoo/core/scheduler.py:320-385]`:
* `SIGHUP` / `SIGTERM`: Triggers `self.stop()`, setting loop state to `LoopState.STOPPING` to gracefully drain active analysis threads `[lib/cuckoo/core/scheduler.py:134-138]`.
* `SIGUSR1`: Pauses task dispatch by transitioning `loop_state` to `LoopState.PAUSED` `[lib/cuckoo/core/scheduler.py:140-142]`.
* `SIGUSR2`: Resumes task dispatch by restoring `loop_state` to `LoopState.RUNNING`.

Sources: [lib/cuckoo/core/scheduler.py:134-142]()

---

# Page: Plugin System and Extensibility

# Plugin System and Extensibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cuckoo.py](cuckoo.py)
- [lib/cuckoo/common/suricata_detection.py](lib/cuckoo/common/suricata_detection.py)
- [lib/cuckoo/core/plugins.py](lib/cuckoo/core/plugins.py)
- [lib/cuckoo/core/startup.py](lib/cuckoo/core/startup.py)
- [tests/test_suricata_naming.py](tests/test_suricata_naming.py)
- [utils/process.py](utils/process.py)

</details>



This page details CAPEv2's plugin architecture, explaining the abstract base classes and the mechanisms used to dynamically discover, load, and execute plugin modules across auxiliary tasks, processing, reporting, signatures, and VM machinery.

---

## Architecture Overview

CAPEv2's plugin system is built on abstract base classes defined in `lib/cuckoo/common/abstracts.py` and managed via registry functions in `lib/cuckoo/core/plugins.py`. Each plugin category (`Processing`, `Report`, `Signature`, `Auxiliary`, `Machinery`) inherits from its respective abstract class and implements required hook methods. Plugins are automatically discovered during system initialization and dynamically loaded at runtime [lib/cuckoo/core/startup.py:41-56]().

### Core Abstract Base Classes

The following class diagram bridges the natural language concepts of plugin categories to their concrete Python class implementations in the codebase.

**Natural Language Space to Code Entity Space: Base Classes**

```mermaid
classDiagram
    class Auxiliary {
        <<Abstract>>
        +dict task
        +Machine machine
        +dict options
        +start() None
        +stop() None
    }
    
    class Machinery {
        <<Abstract>>
        +str module_name
        +str LABEL
        +dict options
        +initialize() None
        +start(label) None
        +stop(label) None
    }
    
    class LibVirtMachinery {
        +Connection conn
        +screenshot(label, path) None
        +dump_memory(label, path) None
    }
    
    Machinery <|-- LibVirtMachinery
```

Sources:
- [lib/cuckoo/core/plugins.py:18-18]()
- [lib/cuckoo/core/plugins.py:106-121]()

---

## Plugin Discovery and Loading

Plugins are discovered and loaded during startup routines [lib/cuckoo/core/startup.py:41-56](). The registry uses `import_package` and `import_plugin` in `lib/cuckoo/core/plugins.py` to scan directories, evaluate configuration flags via `config_mapper`, and register valid classes into global dictionaries [lib/cuckoo/core/plugins.py:52-128]().

### Module Import Flow

The module loading mechanism maps system startup actions to internal functions responsible for traversing packages, evaluating configuration options, and registering valid classes.

**Natural Language Space to Code EntitySpace: Module Import Flow**

```mermaid
graph TB
    Start["cuckoo.py:cuckoo_init()"]
    InitModules["startup.py:init_modules()"]
    
    ImportAux["import_package(modules.auxiliary)"]
    ImportProc["import_package(modules.processing)"]
    ImportReport["import_package(modules.reporting)"]
    ImportMachinery["import_plugin(modules.machinery)"]
    
    Reg["plugins.py:register_plugin(group, cls)"]
    
    Start --> InitModules
    InitModules --> ImportAux
    InitModules --> ImportProc
    InitModules --> ImportReport
    InitModules --> ImportMachinery
    
    ImportAux --> Reg
    ImportProc --> Reg
    ImportReport --> Reg
    ImportMachinery --> Reg
```

Sources:
- [cuckoo.py:36-82]()
- [lib/cuckoo/core/plugins.py:52-128]()
- [lib/cuckoo/core/startup.py:41-56]()

---

## Processing Modules

Processing modules transform raw analysis data into structured dictionaries. They execute in `utils/process.py` via the `RunProcessing` wrapper [utils/process.py:49-142](). Each processing module inherits from the `Processing` abstract class.

### Processing Execution Pipeline

```mermaid
sequenceDiagram
    participant Process as utils/process.py
    participant RunProc as RunProcessing
    participant Results as results dict
    
    Process->>RunProc: RunProcessing(task, results).run()
    RunProc->>RunProc: Load enabled modules from processing.conf
    RunProc->>RunProc: Sort by .order attribute
    
    loop For each module in sorted order
        RunProc->>Results: update results["module"]
    end
    
    RunProc-->>Process: return results
```

**Key Implementation Details:**
- **Execution Order:** Modules execute based on their `order` attribute [lib/cuckoo/core/plugins.py:113-114]().
- **Error Handling:** Exceptions during processing are caught and logged, allowing the pipeline to continue safely [lib/cuckoo/common/exceptions.py:1-1]().
- **Memory Management:** The processing script `utils/process.py` includes memory limit enforcement via `resource.setrlimit` [utils/process.py:75-90]() and explicit garbage collection triggers [utils/process.py:135-145]().

Sources:
- [utils/process.py:49-142]()
- [lib/cuckoo/core/plugins.py:113-114]()

---

## Reporting Modules

Reporting modules consume processed results and generate external outputs (such as database storage, JSON reports, or alerts). They execute after processing and signatures complete via `RunReporting` [utils/process.py:49-161]().

### Reporting Execution Flow

```mermaid
graph LR
    Process["utils/process.py:process()"]
    RunReport["RunReporting(task, results, reprocess)"]
    MongoDB["MongoDB Reporter"]
    JSONDump["JSON Dump Reporter"]
    
    Process --> RunReport
    RunReport --> MongoDB
    RunReport --> JSONDump
    
    MongoDB --> DB[(Database)]
    JSONDump --> Files[("JSON Files")]
```

Sources:
- [utils/process.py:49-161]()
- [lib/cuckoo/core/plugins.py:115-116]()

---

## Signature Modules

Signature modules inspect complete analysis results or individual behavioral logs to detect specific malware indicators. They are managed by the `RunSignatures` class [utils/process.py:48-148]().

### Signature Categories and Execution

| Feature | Evented Signatures | Non-Evented Signatures |
|---------|--------------------|------------------------|
| **Trigger** | API call during behavioral log processing | Complete results dict |
| **Methods** | `on_call(call, process)`, `on_complete()` | `run()` |
| **Code Path** | `RunSignatures._process_calls()` | `RunSignatures.run()` |

Sources:
- [lib/cuckoo/core/plugins.py:117-118]()
- [utils/process.py:48-148]()

---

## Auxiliary Modules

Auxiliary modules execute background tasks on the host or guest during analysis (such as network packet capture or GUI automation). They are managed by `RunAuxiliary` [lib/cuckoo/core/plugins.py:136-197]().

### Auxiliary Lifecycle Sequence

```mermaid
sequenceDiagram
    participant AM as AnalysisManager
    participant Aux as RunAuxiliary
    participant Module as Auxiliary Module
    
    AM->>Aux: start()
    Aux->>Module: module.start()
    
    Note over AM,Module: Analysis Execution
    
    AM->>Aux: stop()
    Aux->>Module: module.stop()
```

Sources:
- [lib/cuckoo/core/plugins.py:136-197]()

---

## Machinery Modules

Machinery modules control hypervisor interaction (starting, stopping, and snapshot management). Only one machinery module is active at a time, defined in configuration [lib/cuckoo/core/plugins.py:111-112]().

### Machinery Initialization and Management

| System Action | Machinery Class Method | Database Interaction |
|---------------|------------------------|----------------------|
| **Initialize Pool** | `initialize()` [lib/cuckoo/core/plugins.py:111-112]() | `db.clean_machines()` [lib/cuckoo/core/database.py:1-1]() |
| **Add Machine** | `register_plugin("machinery", value)` [lib/cuckoo/core/plugins.py:111-112]() | `db.add_machine(...)` [lib/cuckoo/core/database.py:1-1]() |

Sources:
- [lib/cuckoo/core/plugins.py:111-112]()
- [lib/cuckoo/core/database.py:1-1]()

---

# Page: Host-Guest Communication

# Host-Guest Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/cuckoo/common/abstracts.py](lib/cuckoo/common/abstracts.py)
- [lib/cuckoo/common/compressor.py](lib/cuckoo/common/compressor.py)
- [lib/cuckoo/common/netlog.py](lib/cuckoo/common/netlog.py)
- [lib/cuckoo/core/database.py](lib/cuckoo/core/database.py)
- [lib/cuckoo/core/guest.py](lib/cuckoo/core/guest.py)
- [lib/cuckoo/core/log.py](lib/cuckoo/core/log.py)
- [lib/cuckoo/core/machinery_manager.py](lib/cuckoo/core/machinery_manager.py)
- [lib/cuckoo/core/resultserver.py](lib/cuckoo/core/resultserver.py)
- [lib/cuckoo/core/scheduler.py](lib/cuckoo/core/scheduler.py)
- [tests/test_log.py](tests/test_log.py)
- [tests/test_resultserver_dedup.py](tests/test_resultserver_dedup.py)

</details>



## Purpose and Scope

This document details the communication mechanisms used by CAPEv2 to exchange data between the host system and the guest virtual machines during malware analysis. The communication infrastructure enables real-time monitoring data collection, command and control (C2), and results retrieval via HTTP agents, TCP result servers, and Windows named pipes.

For information about the analyzer orchestrator that coordinates these communications within the guest, see `lib/cuckoo/core/guest.py` [lib/cuckoo/core/guest.py:75-86]() (or equivalent guest packages). For details on how results are processed after upload, see `lib/cuckoo/core/resultserver.py` [lib/cuckoo/core/resultserver.py:28-33]() and related pipeline components.

Sources: [lib/cuckoo/core/guest.py:75-86](), [lib/cuckoo/core/resultserver.py:28-33]()

## Communication Architecture Overview

CAPEv2 employs a multi-channel communication architecture to handle different types of data flow between host and guest systems. 

### System Component Association
The following diagram bridges the conceptual communication flow with the specific code entities responsible for implementation.

```mermaid
graph TB
    subgraph "GuestVM"
        Agent["agent.py MiniHTTPServer"]
        Analyzer["analyzer.py Main Orchestrator"]
        Capemon["capemon.dll Behavioral Monitor"]
        
        subgraph "CommunicationEntities"
            PipeServer["lib.core.pipe.PipeServer Named Pipe Listener"]
            PipeForwarder["lib.core.pipe.PipeForwarder Pipe-to-Socket Relay"]
            LogServer["lib.core.log.LogServer Named Pipe Creator"]
        end
    end
    
    subgraph "HostSystem"
        GuestManager["lib.cuckoo.core.guest.GuestManager REST Client"]
        ResultServer["lib.cuckoo.core.resultserver.ResultServer TCP/BSON/HTTP Listener"]
    end
    
    GuestManager -- "HTTP (Port 8000)" --> Agent
    Agent -- "Executes" --> Analyzer
    Capemon -- "BSON/Netlog" --> LogServer
    PipeForwarder -- "TCP Stream" --> ResultServer
    Analyzer -- "HTTP POST" --> ResultServer
```
Sources: [lib/cuckoo/core/guest.py:75-94](), [lib/cuckoo/core/resultserver.py:28-33]()

## The CAPE Agent (Control Channel)

The `agent.py` (or the newer Go implementation) is the primary control interface running inside the guest VM as a persistent HTTP server listening on port 8000 (`CUCKOO_GUEST_PORT`) [lib/cuckoo/core/guest.py:25](), [lib/cuckoo/core/guest.py:75-86]().

### Key API Endpoints
The host-side `GuestManager` communicates with the guest agent using the following routes:

| Route | Method | Code Entity | Description |
|-------|--------|-------------|-------------|
| `/environ` | GET | `GuestManager.query_environ` | Returns guest environment variables [lib/cuckoo/core/guest.py:75-96]() |
| `/mkdir` | POST | `GuestManager` | Creates a directory for analysis components [lib/cuckoo/core/guest.py:159-174]() |
| `/mkdtemp` | POST | `GuestManager` | Creates a temporary directory for analysis [lib/cuckoo/core/guest.py:159-174]() |
| `/execute` | POST | `GuestManager` | Starts the analyzer on the guest [lib/cuckoo/core/guest.py:159-174]() |

The `GuestManager` handles the lifecycle of the analyzer deployment, including packaging the analyzer folder via `analyzer_zipfile()` and uploading it to the guest [lib/cuckoo/core/guest.py:36-72]().

Sources: [lib/cuckoo/core/guest.py:25](), [lib/cuckoo/core/guest.py:36-86](), [lib/cuckoo/core/guest.py:159-191]()

## The Result Server (Data Exfiltration)

The `ResultServer` is a high-performance gevent-based server running on the host system [lib/cuckoo/core/resultserver.py:28-33](). It handles incoming behavioral logs, file uploads, screenshots, and memory dumps from guest components.

### Protocol Handlers
The ResultServer uses protocol handlers to manage different data transfer types:

1. **`FileUpload`**: Handles raw file uploads (such as dropped files and screenshots). It enforces an upload directory whitelist defined in `RESULT_UPLOADABLE` [lib/cuckoo/core/resultserver.py:65-82]() and uses buffering limits to constrain writes [lib/cuckoo/core/resultserver.py:55-56]().
2. **`LogHandler`**: Manages the streaming of task execution logs [lib/cuckoo/core/resultserver.py:153-171]().
3. **`Netlog`**: A specialized protocol for real-time behavioral data streaming. It validates paths using `netlog_sanitize_fname()` to prevent path traversal or NTFS alternate data stream abuse [lib/cuckoo/core/resultserver.py:95-106]().

### Data Flow: Guest to ResultServer
The guest uses logging connections and binary streams to transmit data to the host. The `HandlerContext` class on the host manages the socket lifecycle and buffering logic [lib/cuckoo/core/resultserver.py:153-171]().

```mermaid
sequenceDiagram
    participant G as "Guest (NetlogFile/NetlogBinary)"
    participant R as "Host (ResultServer)"
    participant S as "Storage (Task Storage Path)"
    
    G->>R: "TCP Connection (Host IP:Result Port)"
    G->>R: "Send Proto Header (FILE 2...)"
    R->>R: "netlog_sanitize_fname()"
    R->>S: "Open File Descriptor (open_exclusive)"
    loop Data Transfer
        G->>R: "Send Buffer (BUFSIZE 16KB)"
        R->>S: "Write to Disk"
    end
    R-->>G: "Close Connection"
```
Sources: [lib/cuckoo/core/resultserver.py:28-56](), [lib/cuckoo/core/resultserver.py:65-106](), [lib/cuckoo/core/resultserver.py:153-171]()

## Internal Guest Communication Mechanisms

### Windows Guest Named Pipes
Inside the Windows guest, the analyzer acts as a local aggregation hub for monitored processes. It utilizes Windows Named Pipes to receive event data from `capemon.dll` before forwarding it to the host [lib/cuckoo/core/resultserver.py:28-33]().

* **`PipeDispatcher`**: Dispatches messages received over the named pipe to appropriate internal handlers [lib/cuckoo/core/resultserver.py:28-33]().
* **`PipeForwarder`**: Forwards monitor logs directly to the host `ResultServer` [lib/cuckoo/core/resultserver.py:28-33]().
* **`PipeServer`**: A dedicated thread that creates the named pipe and manages client connection security [lib/cuckoo/core/resultserver.py:28-33]().
* **`LogServer`**: A class that sets up named pipes for log collection and spawns forwarding threads [lib/cuckoo/core/resultserver.py:28-33]().

Sources: [lib/cuckoo/core/resultserver.py:28-33]()

## Real-time Log Streaming and BSON Parsing

CAPEv2 uses BSON (Binary JSON) for efficient behavioral log transmission. The `BsonParser` on the host interprets these binary streams [lib/cuckoo/common/netlog.py:96-130]().

1. **`BsonParser`**: Interprets `.bson` logs from the monitor, mapping function argument structures and resolving flags [lib/cuckoo/common/netlog.py:96-115](). It handles both 32-bit and 64-bit pointer conversions using specialized functions like `pointer_converter_64bit()` [lib/cuckoo/common/netlog.py:54-56](), [lib/cuckoo/common/netlog.py:105-115]().
2. **`CuckooBsonCompressor`**: Compresses BSON logs by identifying repeated n-grams in API call sequences to reduce storage footprint and processing overhead [lib/cuckoo/common/compressor.py:74-80]().

### Log Entity Relationship
The following diagram maps the logging and parsing entities from the guest monitor to the host-side parser.

```mermaid
graph LR
    subgraph "GuestProcess"
        Capemon["capemon.dll"]
        LogPipe["Named Pipe LOGSERVER_PREFIX"]
    end

    subgraph "HostProcessing"
        BsonParser["lib.cuckoo.common.netlog.BsonParser"]
        NetlogServer["lib.cuckoo.core.resultserver.ResultServer"]
    end

    Capemon -->|BSON| LogPipe
    LogPipe -->|PipeForwarder| NetlogServer
    NetlogServer -->|BSON Data| BsonParser
    BsonParser -->|resolve_flags| FinalReport["Report Engine"]
```
Sources: [lib/cuckoo/common/netlog.py:96-130](), [lib/cuckoo/core/resultserver.py:28-33](), [lib/cuckoo/common/compressor.py:74-80]()

## Summary of Communication Constants

| Constant | File | Purpose |
|----------|------|---------|
| `CUCKOO_GUEST_PORT` | `lib/cuckoo/common/constants.py` | Port 8000 for Agent communication [lib/cuckoo/core/guest.py:25]() |
| `RESULT_UPLOADABLE` | `lib/cuckoo/core/resultserver.py` | Whitelist of allowed upload directories [lib/cuckoo/core/resultserver.py:65-82]() |
| `BUFSIZE` | `lib/cuckoo/core/resultserver.py` | 16KB buffer size for ResultServer connections [lib/cuckoo/core/resultserver.py:56]() |
| `MAX_NETLOG_LINE` | `lib/cuckoo/core/resultserver.py` | 4KB maximum line length for netlog messages [lib/cuckoo/core/resultserver.py:53]() |
| `MAX_MESSAGE_LENGTH` | `lib/cuckoo/common/netlog.py` | 20MB max message length for BSON packets [lib/cuckoo/common/netlog.py:47]() |

Sources: [lib/cuckoo/core/guest.py:25](), [lib/cuckoo/core/resultserver.py:53-82](), [lib/cuckoo/common/netlog.py:47]()

---

# Page: Guest Analysis Framework

# Guest Analysis Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analyzer/linux/lib/common/results.py](analyzer/linux/lib/common/results.py)
- [analyzer/windows/analyzer.py](analyzer/windows/analyzer.py)
- [analyzer/windows/lib/api/process.py](analyzer/windows/lib/api/process.py)
- [analyzer/windows/lib/common/results.py](analyzer/windows/lib/common/results.py)
- [analyzer/windows/modules/auxiliary/evtx.py](analyzer/windows/modules/auxiliary/evtx.py)
- [analyzer/windows/modules/packages/lnk.py](analyzer/windows/modules/packages/lnk.py)
- [analyzer/windows/tests/lib/api/test_process.py](analyzer/windows/tests/lib/api/test_process.py)
- [analyzer/windows/tests/test_analysis_packages.py](analyzer/windows/tests/test_analysis_packages.py)
- [analyzer/windows/tests/test_analyzer.py](analyzer/windows/tests/test_analyzer.py)
- [analyzer/windows/tests/test_analyzer_files.py](analyzer/windows/tests/test_analyzer_files.py)
- [analyzer/windows/tests/test_analyzer_process_list.py](analyzer/windows/tests/test_analyzer_process_list.py)
- [analyzer/windows/tests/test_data/test_email.eml](analyzer/windows/tests/test_data/test_email.eml)
- [analyzer/windows/tests/test_data/test_python_file1.py](analyzer/windows/tests/test_data/test_python_file1.py)
- [analyzer/windows/tests/test_data/test_python_file2.data](analyzer/windows/tests/test_data/test_python_file2.data)
- [tests/web/test_submission_views.py](tests/web/test_submission_views.py)

</details>



## Purpose and Scope

The Guest Analysis Framework is the central orchestration system running inside guest virtual machines during malware analysis. It coordinates all in-guest activities including process management, monitor DLL injection, auxiliary service management, and artifact collection. The framework is implemented primarily in `analyzer.py` and supporting modules located in the `analyzer/windows/` and `analyzer/linux/` directories [analyzer/windows/analyzer.py:1-116]().

This document covers the guest-side analysis orchestration. For information about the monitor DLL that performs API hooking and behavioral logging, see [Monitor DLL Architecture](). For details on host-guest communication protocols, see [Host-Guest Communication]().

Sources: [analyzer/windows/analyzer.py:1-116]()

## Architecture Overview

The Guest Analysis Framework centers around the `Analyzer` logic orchestrated in `analyzer.py`, which manages the complete analysis lifecycle from initialization through sample execution to artifact collection and upload [analyzer/windows/analyzer.py:70-82]().

Title: "Guest Analysis Framework Architecture Mapping"
```mermaid
graph TB
    subgraph "HostSpace"
        Scheduler["Scheduler"]
        ResultServer["lib.cuckoo.core.resultserver.ResultServer"]
        GuestManager["lib.cuckoo.core.guest.GuestManager"]
    end
    
    subgraph "GuestVM"
        subgraph "AnalyzerProcess"
        AnalyzerMain["Analyzer (analyzer.py)"]
        Config["Config (lib.core.config)"]
        Package["Package (lib.common.abstracts)"]
        end
        
        subgraph "SupportComponents"
        PipeServer["PipeServer (lib.core.pipe)"]
        FILES_LIST["FILES_LIST"]
        PROCESS_LIST["PROCESS_LIST"]
        AUX_ENABLED["AUX_ENABLED"]
        end
        
        subgraph "InjectionLayer"
        Process["Process (lib.api.process)"]
        LOADER32["loader.exe"]
        LOADER64["loader_x64.exe"]
        end
        
        subgraph "MonitoringLayer"
        CAPEMON32["capemon.dll"]
        CAPEMON64["capemon_x64.dll"]
        TargetProcess["MalwareProcess"]
        end
    end
    
    Scheduler -->|"StartAnalysis"| GuestManager
    GuestManager -->|"ZipAndUploadAnalyzer"| AnalyzerMain
    AnalyzerMain -->|"ReadConfig"| Config
    AnalyzerMain -->|"Initialize"| Package
    AnalyzerMain -->|"Manage"| PipeServer
    AnalyzerMain -->|"TrackFiles"| FILES_LIST
    AnalyzerMain -->|"TrackProcesses"| PROCESS_LIST
    AnalyzerMain -->|"StartStop"| AUX_ENABLED
    
    Package -->|"ExecuteSample"| Process
    Process -->|"InjectDLL"| LOADER32
    Process -->|"InjectDLL"| LOADER64
    
    LOADER32 -->|"Load"| CAPEMON32
    LOADER64 -->|"Load"| CAPEMON64
    CAPEMON32 -->|"HookAPIs"| TargetProcess
    CAPEMON64 -->|"HookAPIs"| TargetProcess
    
    CAPEMON32 -.->|"Logs"| PipeServer
    CAPEMON64 -.->|"Logs"| PipeServer
    PipeServer -.->|"Upload"| ResultServer
    FILES_LIST -.->|"UploadArtifacts"| ResultServer
```
Sources: [analyzer/windows/analyzer.py:92-110](), [analyzer/windows/lib/api/process.py:188-215]()

## Core Components and Initialization

### Analyzer Orchestration (Windows)

The Windows `analyzer.py` implements the complete analysis workflow, setting up the environment, starting auxiliary modules, executing the analysis package, and performing cleanup [analyzer/windows/analyzer.py:70-82]().

| Component | Description | Key Reference |
|-----------|-------------|-------------|
| `init_logging` | Initializes logging to host via Netlog | [analyzer/windows/analyzer.py:89]() |
| `grant_debug_privilege` | Elevates process privileges for injection | [analyzer/windows/analyzer.py:88]() |
| `choose_package` | Logic to select analysis package by file type | [analyzer/windows/analyzer.py:86]() |
| `upload_to_host` | Exfiltrates artifacts to the ResultServer | [analyzer/windows/analyzer.py:84]() |
| `PipeDispatcher` | Manages background threads for multiple named pipes | [analyzer/windows/analyzer.py:87]() |

**Key State Variables:**
The analyzer maintains global synchronization locks and tracking lists:
* `FILES_LIST`: Tracks files detected for potential upload [analyzer/windows/analyzer.py:96]().
* `PROCESS_LIST`: Tracks PIDs currently under monitoring [analyzer/windows/analyzer.py:101]().
* `AUX_ENABLED`: List of active `Auxiliary` module instances [analyzer/windows/analyzer.py:104]().
* `PROTECTED_PATH_LIST`: Paths excluded from modification monitoring [analyzer/windows/analyzer.py:103]().

Sources: [analyzer/windows/analyzer.py:84-110](), [analyzer/windows/lib/api/process.py:106-147]()

### Preparation Phase

The preparation phase synchronizes the guest environment with host instructions:
1. **Deployment**: The host `GuestManager` builds a ZIP archive of the `analyzer/windows` folder and pushes it to the guest agent.
2. **Privileges**: Grants `SeDebugPrivilege` via `grant_debug_privilege()` [analyzer/windows/analyzer.py:88]().
3. **Package Selection**: Selects the appropriate `Package` class (e.g., `exe`, `dll`, `lnk`) based on the file type using `choose_package()` [analyzer/windows/analyzer.py:86](), [analyzer/windows/modules/packages/lnk.py:9-24]().
4. **Environment Setup**: Creates working directories and synchronizes the system clock via `set_clock()` [analyzer/windows/analyzer.py:89]().

Sources: [analyzer/windows/analyzer.py:86-90](), [analyzer/windows/modules/packages/lnk.py:9-24]()

## Process Management and DLL Injection

Process management is handled through the `Process` class (`analyzer/windows/lib/api/process.py`), which abstracts OS-specific API calls for process creation, suspension, and DLL injection [analyzer/windows/lib/api/process.py:188-215]().

Title: "Process Execution and Injection Flow"
```mermaid
sequenceDiagram
    participant A as "Analyzer (analyzer.py)"
    participant P as "Process (lib.api.process)"
    participant K as "KERNEL32"
    participant L as "LOADER32"
    participant M as "capemon.dll"

    A->>P: "execute(path, args)"
    P->>K: "CreateProcessW(CREATE_SUSPENDED)"
    K-->>P: "h_process, dwProcessId"
    A->>P: "inject(dll_path)"
    P->>L: "Start Loader with PID"
    L->>K: "CreateRemoteThread(LoadLibrary)"
    K->>M: "DllMain()"
    M->>M: "InstallHooks"
    A->>P: "resume()"
    P->>K: "ResumeThread()"
```
Sources: [analyzer/windows/lib/api/process.py:112-124](), [analyzer/windows/lib/api/process.py:188-215](), [analyzer/windows/lib/api/process.py:38-52]()

### Injection Coordination
The `Process` class uses `KERNEL32.CreateProcessW` with the `CREATE_SUSPENDED` flag to ensure the monitor can be injected before the malware executes its first instruction [analyzer/windows/lib/api/process.py:112-124](). It also supports advanced injection techniques via `loader.exe` (`LOADER32_NAME` and `LOADER64_NAME`) to perform remote thread injection into target PIDs [analyzer/windows/lib/api/process.py:38-52]().

Sources: [analyzer/windows/lib/api/process.py:112-138](), [analyzer/windows/lib/api/process.py:188-215]()

## Auxiliary Modules and Event Tracing

Auxiliary modules extend guest capabilities, such as event log collection and file drop monitoring.
* **`Evtx`**: The `Evtx` auxiliary module (`analyzer/windows/modules/auxiliary/evtx.py`) runs as a background thread (`Thread`, `Auxiliary`) to periodically snapshot Windows Event Logs (`.evtx`) [analyzer/windows/modules/auxiliary/evtx.py:14-110]().
* **`WatchDownloads`**: Monitors user download directories for newly dropped files and immediately exfiltrates them via `upload_to_host()` [analyzer/windows/lib/common/results.py:40-65]().

| Auxiliary Class | Start Priority | Stop Priority | Description |
|-----------------|----------------|---------------|-------------|
| `Evtx` | `0` | `-20` | Captures and compresses Windows Event Logs, ensuring Sysmon and Security event logs from delayed callbacks are persisted before VM teardown [analyzer/windows/modules/auxiliary/evtx.py:14-23](). |
| `WatchDownloads` | Default | Default | Monitors download folders recursively for newly created non-temporary files and uploads them to the host. |

Sources: [analyzer/windows/modules/auxiliary/evtx.py:14-110]()

## Artifact Collection and Netlog

The framework uses a custom TCP-based protocol (Netlog) implemented in `lib/common/results.py` to exfiltrate files, buffers, and logs to the host's `ResultServer` [analyzer/windows/lib/common/results.py:40-184]().

### Netlog Protocols
Data is transferred using specific command prefixes (`FILE`, `BINARY`, `DUPLICATEBINARY`, `LOG`). On the guest side, `upload_to_host()` reads files in chunks (`BUFSIZE`) and sends them over `NetlogFile` or `NetlogBinary` connections [analyzer/windows/lib/common/results.py:40-184]().

Sources: [analyzer/windows/lib/common/results.py:40-184]()

## Linux Guest Analysis

The Linux analyzer (`analyzer/linux/`) follows an analogous orchestration pattern while relying on native Linux primitives for monitoring and artifact exfiltration [analyzer/linux/lib/common/results.py:1-46]().

| Feature | Windows Implementation | Linux Implementation |
|---------|------------------------|----------------------|
| **Monitoring** | DLL Injection (`capemon.dll`) | `strace` or eBPF-based syscall logging |
| **Process Tracking** | `PROCESS_LIST` & `EnumProcesses` | `/proc` filesystem polling |
| **Artifact Upload** | `NetlogFile` / `NetlogBinary` | `NetlogFile` / `NetlogBinary` (`analyzer/linux/lib/common/results.py`) |

Sources: [analyzer/linux/lib/common/results.py:1-46]()

## Data Flow: Guest to Host

Title: "Analysis Data Exfiltration Path"
```mermaid
graph TD
    subgraph "GuestSpace"
        API["capemon.dll CapemonHooks"]
        Pipe["PipeServer (analyzer.windows.lib.core.pipe)"]
        Res["upload_to_host (analyzer.windows.lib.common.results)"]
    end
    
    subgraph "HostSpace"
        RServer["ResultServer"]
        Storage["storagepath"]
    end
    
    API -->|"BSON/JSON"| Pipe
    Pipe -->|"Forward"| Res
    Res -->|"TCPStream"| RServer
    RServer -->|"Write"| Storage
```
Sources: [analyzer/windows/analyzer.py:87](), [analyzer/windows/lib/common/results.py:40-65]()

---

# Page: Database Architecture

# Database Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conf/default/cuckoo.conf.default](conf/default/cuckoo.conf.default)
- [dev_utils/elasticsearchdb.py](dev_utils/elasticsearchdb.py)
- [docs/MULTITENANCY-SUPPORT.md](docs/MULTITENANCY-SUPPORT.md)
- [lib/cuckoo/common/scoring.py](lib/cuckoo/common/scoring.py)
- [lib/cuckoo/core/data/tasking.py](lib/cuckoo/core/data/tasking.py)
- [modules/reporting/elasticsearchdb.py](modules/reporting/elasticsearchdb.py)
- [modules/reporting/mongodb.py](modules/reporting/mongodb.py)
- [modules/reporting/report_doc.py](modules/reporting/report_doc.py)
- [tests/test_elasticsearch_report_parsing.py](tests/test_elasticsearch_report_parsing.py)
- [tests/test_mongo_backfill.py](tests/test_mongo_backfill.py)
- [tests/test_mongo_stamp.py](tests/test_mongo_stamp.py)
- [tests/test_scoring_suricata_noise.py](tests/test_scoring_suricata_noise.py)
- [tests/test_task_visibility.py](tests/test_task_visibility.py)
- [utils/db_migration/mongo_backfill_tenant.py](utils/db_migration/mongo_backfill_tenant.py)

</details>



## Purpose and Scope

This document details CAPEv2's hybrid multi-database architecture. The system separates transactional task orchestration (PostgreSQL/SQLite) from large-scale analysis result storage (MongoDB/Elasticsearch). This design optimizes for high-throughput scheduling while maintaining flexible, searchable storage for complex behavioral data. For retention policies and disk management, see [Data Management and Cleanup](#3.6).

Sources:
- [lib/cuckoo/core/database.py:52-130]()
- [modules/reporting/mongodb.py:27-46]()

---

## Multi-Database Architecture Overview

CAPEv2 uses a tiered storage strategy to handle different data access patterns:

1. **SQL Database (PostgreSQL/SQLite)**: Manages task scheduling, virtual machine states, and deduplicated sample metadata via SQLAlchemy `TasksMixIn` and `SamplesMixIn` [lib/cuckoo/core/data/tasking.py:193](), [lib/cuckoo/core/data/samples.py:130]().
2. **Document Database (MongoDB/Elasticsearch)**: Stores nested, high-volume analysis reports, API call logs, and extracted configuration data [modules/reporting/mongodb.py:27-33](), [modules/reporting/elasticsearchdb.py:39-40]().
3. **Filesystem**: Stores raw binary samples, PCAPs, memory dumps, and analysis artifacts organized by Task ID [lib/cuckoo/common/utils.py:195-199]().

### Title: System Entity Data Flow (Code Entity Space)
```mermaid
graph TB
    subgraph "LogicLayer"
        SchedulerLoop["Scheduler<br/>lib/cuckoo/core/scheduler.py"]
        ReportingModules["MongoDBReport<br/>modules/reporting/mongodb.py"]
    end
    
    subgraph "SQLAccessLayer"
        _Database["_Database<br/>lib/cuckoo/core/database.py"]
        TasksMixIn["TasksMixIn<br/>lib/cuckoo/core/data/tasking.py"]
        SamplesMixIn["SamplesMixIn<br/>lib/cuckoo/core/data/samples.py"]
    end
    
    subgraph "DocumentAccessLayer"
        MongoDBUtils["MongoDBUtils<br/>dev_utils/mongodb.py"]
        ElasticsearchUtils["ElasticsearchUtils<br/>dev_utils/elasticsearchdb.py"]
    end

    SchedulerLoop --> _Database
    ReportingModules --> MongoDBUtils
    
    _Database --> TasksMixIn
    _Database --> SamplesMixIn
    
    ReportingModules --> ElasticsearchUtils
```

Sources:
- [lib/cuckoo/core/database.py:52-87]()
- [modules/reporting/mongodb.py:14-21]()
- [lib/cuckoo/core/data/tasking.py:193-213]()
- [lib/cuckoo/core/data/samples.py:48-62]()

---

## SQL Database: Task, Machine, and Sample Management

The SQL database is the source of truth for the analysis queue, sample deduplication, and machine states. It supports **PostgreSQL** for production environments and **SQLite** for local development [lib/cuckoo/core/database.py:100-114]().

### Database Initialization and ORM Schemas

The system uses SQLAlchemy declarative base models. The `Sample` and `SampleAssociation` models handle binary deduplication and parent-child tracking [lib/cuckoo/core/data/samples.py:48-95]().

### Title: SQL Entity Relationship Model
```mermaid
erDiagram
    Task {
        int id PK
        string target
        string category
        int priority
        string status
        int sample_id FK
        int tenant_id
        string visibility
    }
    
    Machine {
        int id PK
        string name
        string label
        string platform
        string arch
        bool locked
    }
    
    Sample {
        int id PK
        string sha256
        string md5
        int file_size
    }

    SampleAssociation {
        int parent_id PK
        int child_id PK
        int task_id PK
    }

    AlembicVersion {
        string version_num PK
    }

    Task ||--o{ Guest : "tracks"
    Task ||--o| Sample : "references"
    Task }o--o{ Tag : "labels"
    Machine }o--o{ Tag : "capabilities"
    Sample ||--o{ SampleAssociation : "parent"
    Sample ||--o{ SampleAssociation : "child"
```

**Key Code Entities:**
- `Task`: Managed via `TasksMixIn` in `lib/cuckoo/core/data/tasking.py` [lib/cuckoo/core/data/tasking.py:193]().
- `Sample`: Managed via `SamplesMixIn` in `lib/cuckoo/core/data/samples.py`, enforcing unique SHA256 constraints [lib/cuckoo/core/data/samples.py:64-95]().
- `SampleAssociation`: Links parent samples to extracted child samples and analysis tasks [lib/cuckoo/core/data/samples.py:48-62]().
- `_Database`: Initializes SQLAlchemy sessions and migration tracking [lib/cuckoo/core/database.py:52-130]().

Sources:
- [lib/cuckoo/core/database.py:52-164]()
- [lib/cuckoo/core/data/tasking.py:193-213]()
- [lib/cuckoo/core/data/samples.py:48-161]()

---

## MongoDB & Elasticsearch: Analysis Results and Behavioral Chunks

Document storage handles large analysis reports. Because raw behavioral API call logs can easily exceed BSON document size limits (`16MB`), `insert_calls()` in `modules/reporting/report_doc.py` slices calls into chunks of `CHUNK_CALL_SIZE` (100 items), storing them in a dedicated collection (`calls`) and cross-referencing them back to the main document [modules/reporting/report_doc.py:19-178]().

### Title: Report Ingestion and Chunking Pipeline (Code Entity Space)
```mermaid
graph TD
    GetJsonDoc["get_json_document<br/>modules/reporting/report_doc.py"] --> EnsureValidUtf8["ensure_valid_utf8<br/>modules/reporting/report_doc.py"]
    EnsureValidUtf8 --> InsertCalls["insert_calls<br/>modules/reporting/report_doc.py"]
    InsertCalls --> CheckMongo{"mongodb enabled?"}
    CheckMongo -->|Yes| MongoInsert["mongo_insert_one calls<br/>dev_utils/mongodb.py"]
    CheckMongo -->|No| CheckES{"elasticsearchdb enabled?"}
    CheckES -->|Yes| ESInsert["parallel_bulk calls<br/>elastic_handler"]
```

Sources:
- [modules/reporting/report_doc.py:33-178]()
- [modules/reporting/mongodb.py:14-21]()
- [modules/reporting/elasticsearchdb.py:16-32]()

---

## Tenancy, Visibility, and Advisory Locking

CAPEv2 supports multi-tenancy by embedding `tenant_id`, `user_id`, and `visibility` into the `info` subdictionary of MongoDB analysis documents using `stamp_tenant_info()` [modules/reporting/mongodb.py:30-46]().

To prevent race conditions during updates between SQL visibility toggles and MongoDB documents, the system uses **PostgreSQL Session-level Advisory Locks** via `_advisory_lock()` and `task_visibility_lock()` [lib/cuckoo/core/data/tasking.py:65-132]().

### Title: Tenancy and Visibility Synchronization Flow
```mermaid
graph TD
    UserTogglesVisibility["UserTogglesVisibility<br/>lib/cuckoo/core/database.py"] --> AcquireSessionLock["AcquireSessionLock<br/>_advisory_lock()"]
    AcquireSessionLock --> UpdateTaskVisibilitySQL["UpdateTaskVisibilitySQL<br/>TasksMixIn"]
    UpdateTaskVisibilitySQL --> ReleaseAdvisoryLock["ReleaseAdvisoryLock<br/>_advisory_unlock()"]
    UpdateTaskVisibilitySQL --> ReportingStageExecution["ReportingStageExecution<br/>modules/reporting/mongodb.py"]
    ReportingStageExecution --> StampTenantMetadata["StampTenantMetadata<br/>stamp_tenant_info()"]
    StampTenantMetadata --> WriteAnalysisDocMongoDB["WriteAnalysisDocMongoDB<br/>analysis collection"]
```

Sources:
- [lib/cuckoo/core/data/tasking.py:65-132]()
- [modules/reporting/mongodb.py:30-46]()
- [tests/test_task_visibility.py:81-95]()

---

## Data Migration and Backfilling

When enabling multitenancy on an existing populated database, historical MongoDB documents lack tenancy stamps. The migration utility `utils/db_migration/mongo_backfill_tenant.py` performs a one-shot backfill by reading Postgres task records and updating MongoDB analysis documents safely [utils/db_migration/mongo_backfill_tenant.py:1-46]().

- `_needs_backfill_filter()`: Selects un-stamped documents or fail-closed crash-orphans without touching valid permissive records [utils/db_migration/mongo_backfill_tenant.py:17-26]().
- `backfill_doc()`: Resolves task metadata via `view_task()`, falling back securely to private/unowned if tasks are missing [utils/db_migration/mongo_backfill_tenant.py:29-46]().

Sources:
- [utils/db_migration/mongo_backfill_tenant.py:1-104]()
- [tests/test_mongo_backfill.py:1-60]()

---

# Page: Data Management and Cleanup

# Data Management and Cleanup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [custom/__init__.py](custom/__init__.py)
- [dev_utils/mongo_hooks.py](dev_utils/mongo_hooks.py)
- [dev_utils/mongodb.py](dev_utils/mongodb.py)
- [lib/cuckoo/common/cleaners_utils.py](lib/cuckoo/common/cleaners_utils.py)
- [lib/cuckoo/core/data/db_common.py](lib/cuckoo/core/data/db_common.py)
- [lib/cuckoo/core/data/machines.py](lib/cuckoo/core/data/machines.py)
- [lib/cuckoo/core/data/task.py](lib/cuckoo/core/data/task.py)
- [lib/cuckoo/core/processing_engine/prefork.py](lib/cuckoo/core/processing_engine/prefork.py)
- [modules/processing/deduplication.py](modules/processing/deduplication.py)
- [tests/_prefork_engine_subproc.py](tests/_prefork_engine_subproc.py)
- [tests/test_database.py](tests/test_database.py)
- [tests/test_deduplication_qr.py](tests/test_deduplication_qr.py)
- [tests/test_prefork_engine.py](tests/test_prefork_engine.py)
- [tests/test_prefork_reaping.py](tests/test_prefork_reaping.py)
- [tests/test_shared_extractor_pool.py](tests/test_shared_extractor_pool.py)
- [utils/cleaners.py](utils/cleaners.py)
- [utils/db_migration/versions/4_add_on_delete_cascade_to_errors.py](utils/db_migration/versions/4_add_on_delete_cascade_to_errors.py)
- [utils/db_migration/versions/5_add_machine_and_task_attributes.py](utils/db_migration/versions/5_add_machine_and_task_attributes.py)

</details>



This document describes CAPEv2's data management and cleanup systems, which maintain storage health by monitoring disk space, removing obsolete data, and managing database efficiency. These systems operate both automatically and through manual CLI tools, supporting both local and distributed architectures.

For information about database architecture and storage backends, see **3.5 Database Architecture**. For general processing and reporting configuration, see **9.1 Configuration Files**.

---

## 1. Overview

CAPEv2 manages data across three primary storage layers:
- **SQL Databases**: Stores task queue metadata (`tasks` table), machine allocation state (`machines` table), and sample references via SQLAlchemy for both the local task database and the distributed task database (`dist_db`) [lib/cuckoo/common/cleaners_utils.py:14-15](), [lib/cuckoo/core/database.py:18-18](), [lib/cuckoo/common/cleaners_utils.py:18-28]().
- **MongoDB/Elasticsearch**: Stores analysis documents (`analysis` collection), API call logs (`calls` collection), and normalized file metadata (`files` collection) [dev_utils/mongodb.py:100-107](), [dev_utils/mongo_hooks.py:24-27]().
- **File System**: Manages `storage/binaries/`, `storage/analyses/{task_id}/`, and temporary extraction directories [lib/cuckoo/common/path_utils.py:17-17]().

The cleanup system implements:
- `free_space_monitor()`: Automatic disk space monitoring with triggered cleanup actions based on `cuckoo.conf` thresholds [lib/cuckoo/common/cleaners_utils.py:145-204]().
- `execute_cleanup()`: Unified cleanup dispatcher for manual and automatic operations [utils/cleaners.py:11-11](), [lib/cuckoo/common/cleaners_utils.py:203-203]().
- **MongoDB Hooks** (`dev_utils/mongo_hooks.py`): File deduplication via `normalize_files()` and reference tracking with robust BSON payload sanitization [dev_utils/mongo_hooks.py:82-125]().
- **Lazy Thread Pooling**: Optimized execution pools like `_LazyThreadPool` in cleaners and lazy bindings in deduplication processing modules to prevent prefork single-threaded invariants and deadlocks [lib/cuckoo/common/cleaners_utils.py:37-65]().

Sources: [lib/cuckoo/common/cleaners_utils.py:1-204](), [utils/cleaners.py:1-119](), [dev_utils/mongo_hooks.py:1-126](), [dev_utils/mongodb.py:1-164]()

---

## 2. Free Space Monitoring Architecture

### Automatic Cleanup System

CAPEv2 continuously monitors disk space and triggers cleanup when storage falls below configured thresholds.

Title: "Free Space Monitoring and Automatic Cleanup Flow"
```mermaid
graph TB
    subgraph "Code_Entity_Space"
        Monitor["free_space_monitor"]
        ExecuteCleanup["execute_cleanup"]
        MongoDel["mongo_delete_data"]
        LegacyDB["results_db"]
    end
    
    subgraph "Natural_Language_Space"
        CuckooConf["cuckoo.conf"]
        DiskUsage["Disk Space Threshold Check"]
        CleanerEn["Cleaner Module Enablement"]
        DataActions["Data Removal Actions"]
    end
    
    CuckooConf --> Monitor
    Monitor --> DiskUsage
    DiskUsage -->|"Threshold Met"| CleanerEn
    CleanerEn -->|"If Enabled"| ExecuteCleanup
    ExecuteCleanup --> DataActions
    DataActions --> MongoDel
    MongoDel --> LegacyDB
```
Sources: [lib/cuckoo/common/cleaners_utils.py:37-204](), [lib/cuckoo/common/cleaners_utils.py:34-36]()

The `free_space_monitor()` function executes in a loop, checking `shutil.disk_usage()` against thresholds defined in `cuckoo.conf`. When `space_available < free_space`, it constructs a `cleanup_dict` from `config.cleaner` settings and invokes `execute_cleanup()` [lib/cuckoo/common/cleaners_utils.py:145-204]().

To prevent heavy C-extension and native thread overhead during process startup (which would otherwise violate prefork single-threaded constraints), internal helpers like `resolver_pool` utilize `_LazyThreadPool` to defer thread creation until actual map operations occur [lib/cuckoo/common/cleaners_utils.py:37-65]().

Sources: [lib/cuckoo/common/cleaners_utils.py:37-204]()

### Configuration Parameters

| Configuration | Location | Purpose | Path Checked |
|---------------|----------|---------|--------------|
| `freespace` | `cuckoo.conf` | Min free space for analysis storage (MB) | Analysis storage path [lib/cuckoo/common/cleaners_utils.py:174-174]() |
| `freespace_processing` | `cuckoo.conf` | Min free space for processing (MB) | Main filesystem [lib/cuckoo/common/cleaners_utils.py:168-169]() |
| `tmpfs.freespace` | `cuckoo.conf` | Min free space for tmpfs (MB) | `tmpfs.path` [lib/cuckoo/common/cleaners_utils.py:170-172]() |
| `cleaner.enabled` | `cuckoo.conf` | Enable automatic cleanup | N/A [lib/cuckoo/common/cleaners_utils.py:201-201]() |

Sources: [lib/cuckoo/common/cleaners_utils.py:153-175]()

---

## 3. Manual Cleanup Operations

### Command-Line Interface

The `utils/cleaners.py` script provides a CLI for database and file system maintenance. It initializes the database (`init_database()`) and dispatches commands via `execute_cleanup(vars(args))` [utils/cleaners.py:15-119]().

#### Core Cleanup Commands

| Option | Implementation | Description |
|--------|----------------|-------------|
| `--clean` | `vars(args)` | Wipe all tasks, samples, and associated data [utils/cleaners.py:19-21]() |
| `--failed-clean` | `vars(args)` | Remove all tasks marked with failure statuses [utils/cleaners.py:22-22]() |
| `--delete-older-than` | `vars(args)` | Batch removal of tasks older than a time range [utils/cleaners.py:30-30]() |
| `--malscore X` | `vars(args)` | Delete tasks with a Malscore <= X [utils/cleaners.py:54-54]() |
| `-duf` | `delete_unused_file_docs()` | Remove MongoDB `files` documents with no references [utils/cleaners.py:72-77]() |
| `--pending-clean` | `vars(args)` | Remove all tasks marked as pending [utils/cleaners.py:53-53]() |
| `--delete-tmp-items-older-than` | `vars(args)` | Remove all items in the `tmp` folder older than a specified time range [utils/cleaners.py:57-60]() |
| `--delete-binaries-items-older-than` | `vars(args)` | Remove all items in the `binaries` folder older than a specified time range [utils/cleaners.py:61-64]() |
| `--delete-mongo` | `vars(args)` | Delete data in MongoDB [utils/cleaners.py:66-68]() |
| `--delete-pending` | `vars(args)` | Delete pending tasks [utils/cleaners.py:69-71]() |
| `--delete-range` | `vars(args)` | Delete jobs within a specified ID range (e.g., "1-5") [utils/cleaners.py:79-84]() |
| `--deduplicated-cluster-queue` | `vars(args)` | Remove all pending duplicated jobs for the cluster, leaving only one copy [utils/cleaners.py:85-91]() |
| `--cleanup-mongo-calls` | `vars(args)` | Manage all pending jobs before a specified time range [utils/cleaners.py:93-98]() |
| `--cleanup-files-collection-by-id` | `vars(args)` | Pull out tasks with IDs lower than X from the `files` collection [utils/cleaners.py:100-107]() |
| `--db-batch-size` | `vars(args)` | Batch size for database deletions (MongoDB and SQL). Default is 1000 [utils/cleaners.py:110-115]() |

Sources: [utils/cleaners.py:15-119](), [lib/cuckoo/common/cleaners_utils.py:11-11]()

---

## 4. MongoDB Data Management

### File Deduplication and Normalization

CAPEv2 implements file deduplication using the `@mongo_hook` system to extract static file data into a separate `files` collection [dev_utils/mongo_hooks.py:82-83]().

Title: "MongoDB File Normalization and Deduplication Flow"
```mermaid
graph LR
    subgraph "Code_Entity_Space"
        Hook["normalize_files"]
        NormFile["normalize_file"]
        BulkWrite["mongo_bulk_write"]
    end

    subgraph "Natural_Language_Space"
        Report["Analysis Report"]
        FilesColl[("files collection")]
        AnalysisColl[("analysis collection")]
    end

    Report --> Hook
    Hook --> NormFile
    NormFile -->|"Static Metadata"| BulkWrite
    BulkWrite --> FilesColl
    NormFile -->|"Reference Link"| AnalysisColl
```
Sources: [dev_utils/mongo_hooks.py:30-125](), [dev_utils/mongodb.py:195-196]()

#### Normalization Process
1. **Extraction**: `normalize_file()` identifies detonation-independent fields such as `md5`, `sha256`, `pe`, `size`, `yara`, and `clamav` [dev_utils/mongo_hooks.py:46-70]().
2. **Upsert**: It creates an `UpdateOne` request for the `files` collection using the SHA256 as `_id` [dev_utils/mongo_hooks.py:76-79]().
3. **Reference**: The static fields are popped from the analysis report and replaced with a `file_ref` key [dev_utils/mongo_hooks.py:77-77]().
4. **Task Mapping**: The `_task_ids` array in the `files` collection is updated via `$addToSet` to track which analyses reference the file [dev_utils/mongo_hooks.py:79-79]().
5. **Robust Error Handling & BSON Sanitization**: If bulk writes hit size constraints or serialization errors (e.g., oversized `strings` arrays exceeding MongoDB document limits), the hook sanitizes and truncates elements (such as clamping strings lists to 1000 items) before retrying [dev_utils/mongo_hooks.py:98-125]().

Sources: [dev_utils/mongo_hooks.py:30-125]()

### Task Deletion Hooks

When a task is deleted via `mongo_delete_data()`, hooks ensure referential integrity in the `files` collection [dev_utils/mongodb.py:178-180]().

- **Analysis Deletion**: Removes the primary report document from the `analysis` collection [dev_utils/mongodb.py:178-180]().
- **Call Deletion**: Removes behavioral logs from the `calls` collection [dev_utils/mongodb.py:92-92]().
- **Reference Removal**: The `remove_task_references_from_files` hook uses `$pullAll` to remove the `task_ids` from the `files` collection metadata [dev_utils/mongo_hooks.py:182-191]().

Sources: [dev_utils/mongodb.py:178-180](), [dev_utils/mongo_hooks.py:182-191]()

---

## 5. Central Mode and Storage Lifecycle

In distributed deployments (Central Mode), data management involves S3-compatible backends and globally unique job IDs.

### Central Job ID Resolution
In the distributed topology, worker-local task IDs collide. CAPEv2 uses a globally unique `job_id` (derived from the task's `custom` field) as the primary key for central storage.
- **Safety Guard**: `_is_safe_job_id` ensures the job ID is path-safe (no `..` or separators) to prevent container escape in S3 or local mounts.
- **Ingest Seam**: The `CentralStore` reporting module stamps the `job_id` into the report before the DocumentDB write.

### Storage Seams
Artifacts are served through a unified seam (`lib/cuckoo/common/artifact_storage.py`) that abstracts local storage and S3.
- **Traversal Guard**: `_safe_relpath` rejects traversal attempts before they become object keys.
- **Upload Filter**: `upload_target_realpath` validates that symlinked artifacts stay within trusted roots before exfiltration to central storage.

### Document Size Management
MongoDB enforces a 16MB document size limit. The system handles large reports by:
1. **Call Chunking**: Behavioral logs are managed as separate documents in the `calls` collection.
2. **BSON Truncation**: The `normalize_files` hook inspects encoded BSON sizes and truncates oversized `strings` arrays prior to retry [dev_utils/mongo_hooks.py:98-125]().
3. **Graceful Reconnection**: All MongoDB client connections and operations are wrapped in `@graceful_auto_reconnect` with exponential backoff to handle transient network drops [dev_utils/mongodb.py:150-164]().

Sources: [dev_utils/mongo_hooks.py:98-125](), [dev_utils/mongodb.py:150-164]()

---

## 6. Processing-Level Deduplication & Extractor Pools

### Screenshot Deduplication & QR Parsing
CAPEv2 implements screenshot deduplication in the `Deduplicate` processing module to reduce storage footprint of analysis artifacts [modules/processing/deduplication.py:125-203]().

- **Lazy ImageHash Bindings**: `_load_imagehash()` defers loading `imagehash` and PIL/Pillow C extensions until first use, preserving worker prefork thread safety [modules/processing/deduplication.py:20-32]().
- **Hashing**: Uses image hashing (Average, Perceptual, Difference, or wavelet hashes) via `imagehash` to identify visually similar screenshots [modules/processing/deduplication.py:128-199]().
- **Reindexing**: After removing duplicates, it calls `reindex_screenshots()` to maintain a contiguous numerical sequence for remaining images [modules/processing/deduplication.py:62-70]().
- **QR Detection**: Integrated QR code decoding via `zxing-cpp` or OpenCV safely handles image file descriptors using context managers (`with Image.open(...) as img:`) to prevent file descriptor leaks during batch processing [modules/processing/deduplication.py:72-123]().

Sources: [modules/processing/deduplication.py:20-203]()

### Shared Extractor Pool Lifecycle and Prefork Safety
As validated by `tests/test_shared_extractor_pool.py`, extractor sub-pools operate in two modes:
1. **Per-Call Mode (Pebble Default)**: Each file extra-info call gets a fresh pool that is closed and joined immediately, avoiding recycle-join deadlocks [tests/test_shared_extractor_pool.py:3-42]().
2. **Shared Mode (Prefork)**: Under prefork execution, a single pool is reused across every extracted file within the task child process and torn down once upon task completion [tests/test_shared_extractor_pool.py:44-63]().

Robust teardown logic (`_teardown_extractor_pool`) handles hanging or wedged worker pools by attempting a graceful join with bounded timeouts (`EXTRACTOR_POOL_JOIN_TIMEOUT`), falling back to force-stopping (`stop()`) if necessary [tests/test_shared_extractor_pool.py:74-128]().

Sources: [tests/test_shared_extractor_pool.py:1-198]()

---

# Page: Linux Guest Analysis

# Linux Guest Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analyzer/linux/analyzer.py](analyzer/linux/analyzer.py)
- [analyzer/linux/lib/api/process.py](analyzer/linux/lib/api/process.py)
- [analyzer/linux/lib/common/abstracts.py](analyzer/linux/lib/common/abstracts.py)
- [analyzer/linux/lib/common/constants.py](analyzer/linux/lib/common/constants.py)
- [analyzer/linux/lib/common/parse_elf.py](analyzer/linux/lib/common/parse_elf.py)
- [analyzer/linux/lib/common/zip_utils.py](analyzer/linux/lib/common/zip_utils.py)
- [analyzer/linux/lib/core/config.py](analyzer/linux/lib/core/config.py)
- [analyzer/linux/lib/core/packages.py](analyzer/linux/lib/core/packages.py)
- [analyzer/linux/modules/auxiliary/filecollector.py](analyzer/linux/modules/auxiliary/filecollector.py)
- [analyzer/linux/modules/packages/archive.py](analyzer/linux/modules/packages/archive.py)
- [analyzer/linux/modules/packages/deb.py](analyzer/linux/modules/packages/deb.py)
- [analyzer/linux/modules/packages/ps1.py](analyzer/linux/modules/packages/ps1.py)
- [analyzer/linux/modules/packages/python.py](analyzer/linux/modules/packages/python.py)
- [modules/processing/procmemory.py](modules/processing/procmemory.py)
- [modules/processing/strace.py](modules/processing/strace.py)
- [tests/test_procmemory.py](tests/test_procmemory.py)

</details>



This page documents the Linux guest analysis architecture in CAPEv2, covering the orchestrator `analyzer/linux/analyzer.py` [analyzer/linux/analyzer.py:138-194](), package selection logic in `analyzer/linux/lib/core/packages.py` [analyzer/linux/lib/core/packages.py:21-47](), auxiliary modules like `FileCollector` [analyzer/linux/modules/auxiliary/filecollector.py:25-52]() and `Human`, the `dbus_next` D-Bus integration, and host-side `strace` log processing via `modules/processing/strace.py` [modules/processing/strace.py:56-78]().

## Linux Analyzer (`analyzer/linux/analyzer.py`)

The `Analyzer` class [analyzer/linux/analyzer.py:138-146]() manages the execution lifecycle inside the Linux sandbox guest. It parses configuration files, sets up environment variables, launches analysis packages, and monitors process creation and memory states.

### Initialization and Execution Flow

When execution begins, `Analyzer.prepare()` [analyzer/linux/analyzer.py:150-180]() configures folders, initializes logging, and reads `analysis.conf` using `Config` [analyzer/linux/analyzer.py:160](). If a virtual clock offset is specified, it updates the system time using `date` [analyzer/linux/analyzer.py:163-167](). 

The `Analyzer.run()` method selects the target path based on task categorization (file, archive, or URL) and invokes the chosen analysis package [analyzer/linux/analyzer.py:188-194]().

### Process Monitoring and Memory Dumping

Process tracking runs asynchronously via `monitor_new_processes()` [analyzer/linux/analyzer.py:66-80](), which inspects `/proc/<parent_pid>/task/<parent_pid>/children` to discover new child Pids [analyzer/linux/analyzer.py:82-94](). 

When a new process is detected, `dump_memory(pid)` [analyzer/linux/analyzer.py:97-137]() reads `/proc/<pid>/maps` and streams readable memory blocks from `/proc/<pid>/mem` to disk, subsequently uploading the resulting `.dmp` artifact to the host via `upload_to_host()` [analyzer/linux/analyzer.py:131-133]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Analysis Lifecycle"]
    A["Environment Preparation"] --> B["Package Execution"]
    B --> C["Child Process Discovery"]
    C --> D["Process Memory Extraction"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
    E["Analyzer.prepare() [analyzer/linux/analyzer.py:150-180]"] --> F["Analyzer.run() [analyzer/linux/analyzer.py:188-194]"]
    F --> G["monitor_new_processes() [analyzer/linux/analyzer.py:66-80]"]
    G --> H["dump_memory() [analyzer/linux/analyzer.py:97-137]"]
    H --> I["upload_to_host() [analyzer/linux/analyzer.py:131-133]"]
    end

    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```
**Diagram: Linux Analyzer Execution & Code Entities**

Sources:
- [analyzer/linux/analyzer.py:66-80]()
- [analyzer/linux/analyzer.py:82-94]()
- [analyzer/linux/analyzer.py:97-137]()
- [analyzer/linux/analyzer.py:131-133]()
- [analyzer/linux/analyzer.py:138-146]()
- [analyzer/linux/analyzer.py:150-180]()
- [analyzer/linux/analyzer.py:160]()
- [analyzer/linux/analyzer.py:163-167]()
- [analyzer/linux/analyzer.py:188-194]()

## Linux Analysis Packages (`analyzer/linux/lib/core/packages.py`)

The `analyzer/linux/lib/core/packages.py` module defines the base `Package` class [analyzer/linux/lib/core/packages.py:114-150]() and package resolution utilities.

### Package Resolution

The `choose_package_class()` function resolves analysis packages by evaluating file signatures and extensions via `_guess_package_name()` [analyzer/linux/lib/core/packages.py:21-47](). If no specific module matches, it defaults to the `generic` package [analyzer/linux/lib/core/packages.py:30-31](). It then dynamically imports the module and locates the target class using `_found_target_class()` [analyzer/linux/lib/core/packages.py:40-57]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Package Resolution Logic"]
    A["File Type & Extension Inspection"] --> B["Dynamic Module Import"]
    B --> C["Target Class Reflection"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
    D["choose_package_class() [analyzer/linux/lib/core/packages.py:21-47]"] --> E["_guess_package_name() [analyzer/linux/lib/core/packages.py:59-99]"]
    E --> F["import_module() [analyzer/linux/lib/core/packages.py:40]"]
    F --> G["_found_target_class() [analyzer/linux/lib/core/packages.py:50-57]"]
    end

    A -.-> D
    B -.-> F
    C -.-> G
```
**Diagram: Analysis Package Selection & Code Entities**

Sources:
- [analyzer/linux/lib/core/packages.py:21-47]()
- [analyzer/linux/lib/core/packages.py:30-31]()
- [analyzer/linux/lib/core/packages.py:40-57]()
- [analyzer/linux/lib/core/packages.py:59-99]()
- [analyzer/linux/lib/core/packages.py:114-150]()

## Linux Auxiliary Modules

Auxiliary modules extend guest capabilities during runtime, executing concurrently with the main analyzer.

### File Collector (`analyzer/linux/modules/auxiliary/filecollector.py`)

The `FileCollector` auxiliary class [analyzer/linux/modules/auxiliary/filecollector.py:25-52]() utilizes `pyinotify` to monitor filesystem activities across the root directory (excluding noisy virtual mounts like `/proc`, `/sys`, and `/run`) [analyzer/linux/modules/auxiliary/filecollector.py:69-91](). Captured filesystem modifications are processed by `EventProcessor`, hashed using `hash_file()`, and uploaded via `upload_to_host()` [analyzer/linux/modules/auxiliary/filecollector.py:149-154]().

### Human Interaction Simulation (`analyzer/linux/modules/auxiliary/human.py`)

The `Human` class simulates user activity such as mouse movement and clicking using `pyautogui` and `Xlib`, and cleans up lingering office application windows periodically.

Sources:
- [analyzer/linux/modules/auxiliary/filecollector.py:25-52]()
- [analyzer/linux/modules/auxiliary/filecollector.py:69-91]()
- [analyzer/linux/modules/auxiliary/filecollector.py:149-154]()
- [analyzer/linux/modules/auxiliary/human.py]()

## `dbus_next` Library Integration

The `dbus_next` library is integrated into the Linux guest environment to provide a pure-Python asynchronous D-Bus client and server implementation. It permits interaction with system and session bus daemons, allowing inspection of desktop notifications, service states, and inter-process communication channels.

Sources:
- System dependency and environment integration context.

## Host-Side `strace` Log Processing (`modules/processing/strace.py`)

The `modules/processing/strace.py` module parses raw `strace` logs streamed from the Linux guest to reconstruct process hierarchies and syscall timelines.

### `ParseProcessLog` Class

The `ParseProcessLog` class [modules/processing/strace.py:56-78]() parses log files on a per-process basis:
*   **System Call Iteration**: `fetch_calls()` [modules/processing/strace.py:102-194]() iterates through log entries, categorizing system calls and mapping argument signatures.
*   **Process Spawning**: Detects `fork`, `vfork`, `clone`, and `clone3` system calls to extract child Pids and thread relationships [modules/processing/strace.py:131-144]().
*   **File Descriptor Tracking**: Monitors `open`, `openat`, `creat`, `dup`, and `close` system calls where return values indicate active file descriptors [modules/processing/strace.py:156-196]().

### `Processes` Class

The `Processes` class [modules/processing/strace.py:199-208]() orchestrates the multi-process parsing engine, aggregating individual process logs into structured behavioral reports.

```mermaid
graph TD
    A["Raw strace.log"] --> B["Processes [modules/processing/strace.py:199-208]"]
    B --> C["ParseProcessLog [modules/processing/strace.py:56-78]"]
    C --> D["fetch_calls() [modules/processing/strace.py:102-194]"]
    D --> E["Identify clone/fork [modules/processing/strace.py:131-144]"]
    D --> F["Track File Descriptors [modules/processing/strace.py:156-196]"]
    E & F --> G["Structured Behavioral Report"]
```
**Diagram: `strace` Processing Architecture**

Sources:
- [modules/processing/strace.py:56-78]()
- [modules/processing/strace.py:102-194]()
- [modules/processing/strace.py:131-144]()
- [modules/processing/strace.py:156-196]()
- [modules/processing/strace.py:199-208]()

---

# Page: Windows Monitoring System

# Windows Monitoring System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analyzer/windows/bin/PPLinject.exe](analyzer/windows/bin/PPLinject.exe)
- [analyzer/windows/bin/PPLinject64.exe](analyzer/windows/bin/PPLinject64.exe)
- [analyzer/windows/bin/loader.exe](analyzer/windows/bin/loader.exe)
- [analyzer/windows/bin/loader_x64.exe](analyzer/windows/bin/loader_x64.exe)
- [analyzer/windows/data/yara/Guloader.yar](analyzer/windows/data/yara/Guloader.yar)
- [analyzer/windows/data/yara/Pikabot.yar](analyzer/windows/data/yara/Pikabot.yar)
- [analyzer/windows/dll/capemon.dll](analyzer/windows/dll/capemon.dll)
- [analyzer/windows/dll/capemon_x64.dll](analyzer/windows/dll/capemon_x64.dll)
- [changelog.md](changelog.md)
- [data/yara/CAPE/DoppelPaymer.yar](data/yara/CAPE/DoppelPaymer.yar)
- [data/yara/CAPE/Guloader.yar](data/yara/CAPE/Guloader.yar)
- [data/yara/CAPE/Pafish.yar](data/yara/CAPE/Pafish.yar)
- [data/yara/CAPE/PikaBot.yar](data/yara/CAPE/PikaBot.yar)

</details>



The Windows Monitoring System is the core behavioral analysis engine of CAPEv2, responsible for monitoring malware execution inside Windows guest VMs. This system consists of native DLLs injected into target processes that hook Windows APIs, capture behavioral data, perform dynamic unpacking, and implement anti-evasion techniques. The monitoring system operates as a coordinated set of components: the monitor DLLs (`capemon.dll`/`capemon_x64.dll`), injector executables (`loader.exe`/`loader_x64.exe`), and the analyzer orchestrator (`analyzer.py`) [analyzer/windows/analyzer.py:30-42]().

For information about the analyzer orchestrator's overall workflow and auxiliary module management, see [Guest Analysis Framework](#3.4). For details on how captured behavioral data is processed after analysis, see [Behavioral Analysis Processing](#5.3). For static analysis of binaries, see [Static File Analysis](#6.1).

## System Architecture

The Windows Monitoring System operates through a multi-layered architecture where the guest-side analyzer coordinates injection of monitor DLLs into target processes, which then hook APIs and stream behavioral data back through named pipes [analyzer/windows/analyzer.py:209-250]().

```mermaid
graph TB
    subgraph GuestVMEnvironment
        Analyzer["analyzer.py:Analyzer"]
        
        subgraph InjectionLayer
            Loader32["loader.exe:LOADER32_NAME"]
            Loader64["loader_x64.exe:LOADER64_NAME"]
            PPLinject["PPLinject.exe:PPLinject_V2"]
        end
        
        subgraph MonitoringLayer
            Capemon32["capemon.dll:CAPEMON32_NAME"]
            Capemon64["capemon_x64.dll:CAPEMON64_NAME"]
        end
        
        subgraph TargetProcesses
            MalwareProc["MalwareProcess"]
            ChildProc1["ChildProcess1"]
            ChildProc2["ChildProcessN"]
        end
        
        subgraph Communication
            Pipe["NamedPipes:PipeDispatcher"]
            LogServer["LogServer:LOGSERVER_PREFIX"]
        end
    end
    
    Analyzer -->|"Coordinates"| Loader32
    Analyzer -->|"Coordinates"| Loader64
    Analyzer -->|"Special Cases"| PPLinject
    
    Loader32 -->|"Injects"| Capemon32
    Loader64 -->|"Injects"| Capemon64
    PPLinject -->|"Injects via PPL"| Capemon64
    
    Capemon32 -->|"Hooks APIs"| MalwareProc
    Capemon64 -->|"Hooks APIs"| MalwareProc
    
    Capemon32 -->|"Auto-inject"| ChildProc1
    Capemon64 -->|"Auto-inject"| ChildProc2
    
    Capemon32 -->|"Behavioral logs"| Pipe
    Capemon64 -->|"Behavioral logs"| Pipe
    Capemon32 -->|"Debug output"| LogServer
    Capemon64 -->|"Debug output"| LogServer
    
    Pipe -->|"Streams data"| Analyzer
    LogServer -->|"Debug info"| Analyzer
    
    Analyzer -->|"upload_to_host"| Host["HostSystem"]
```

**Title**: Windows Monitoring System Component Architecture

Sources: [analyzer/windows/analyzer.py:30-42](), [analyzer/windows/analyzer.py:209-250](), [changelog.md:78-80](), [analyzer/windows/lib/api/process.py:38-52]()

### Component Initialization

The analyzer initializes the monitoring system by preparing the monitor DLLs and injector executables during the `prepare()` phase [analyzer/windows/analyzer.py:105-108]():

```mermaid
sequenceDiagram
    participant Main as analyzer.py:main
    participant Analyzer as analyzer.py:Analyzer
    participant FileSystem as GuestFileSystem
    participant Injector as loader.exe:loader_x64.exe
    participant Monitor as capemon.dll:capemon_x64.dll
    
    Main->>Analyzer: __init__()
    Main->>Analyzer: prepare()
    
    Analyzer->>FileSystem: Check_for_CAPEMON32_NAME
    Analyzer->>FileSystem: Check_for_CAPEMON64_NAME
    Analyzer->>FileSystem: Check_for_LOADER32_NAME
    Analyzer->>FileSystem: Check_for_LOADER64_NAME
    
    Analyzer->>FileSystem: Copy DLLs/Binaries to target
    
    Analyzer->>Analyzer: Set_MONITOR_DLL
    Analyzer->>Analyzer: Set_MONITOR_DLL_64
    Analyzer->>Analyzer: Set_LOADER32
    Analyzer->>Analyzer: Set_LOADER64
    
    Main->>Analyzer: run()
    Analyzer->>Analyzer: choose_package()
    
    Note over Analyzer,Monitor: Package calls Process.execute()
    Analyzer->>Injector: Launch_with_target
    Injector->>Monitor: Inject_DLL_into_target
    Monitor->>Monitor: Hook_APIs_via_HookEngine
```

**Title**: Monitor System Initialization Sequence

Sources: [analyzer/windows/analyzer.py:30-42](), [analyzer/windows/analyzer.py:105-108](), [analyzer/windows/analyzer.py:86-89](), [analyzer/windows/lib/api/process.py:38-52]()

### Global State Management

The analyzer maintains several global data structures to track monitored processes and files [analyzer/windows/analyzer.py:94-108]():

| Global Variable | Type | Purpose |
|----------------|------|---------|
| `MONITOR_DLL` | str | Path to 32-bit `capemon.dll` [analyzer/windows/analyzer.py:105-105]() |
| `MONITOR_DLL_64` | str | Path to 64-bit `capemon_x64.dll` [analyzer/windows/analyzer.py:106-106]() |
| `LOADER32` | str | Path to 32-bit `loader.exe` [analyzer/windows/analyzer.py:107-107]() |
| `LOADER64` | str | Path to 64-bit `loader_x64.exe` [analyzer/windows/analyzer.py:108-108]() |
| `FILES_LIST` | list | Tracked files created/modified [analyzer/windows/analyzer.py:96-96]() |
| `DUMPED_LIST` | list | Memory dumps captured by monitor [analyzer/windows/analyzer.py:97-97]() |
| `CAPE_DUMPED_LIST` | list | CAPE payload dumps [analyzer/windows/analyzer.py:98-98]() |
| `PROC_DUMPED_LIST` | list | Process dumps [analyzer/windows/analyzer.py:99-99]() |
| `PROCESS_LIST` | list | Active monitored processes [analyzer/windows/analyzer.py:101-101]() |
| `INJECT_LIST` | list | Processes marked for injection [analyzer/windows/analyzer.py:102-102]() |
| `PROTECTED_PATH_LIST` | list | Paths excluded from monitoring [analyzer/windows/analyzer.py:103-103]() |

Sources: [analyzer/windows/analyzer.py:94-108]()

## Monitor DLL Architecture

The monitor DLLs (`capemon.dll` and `capemon_x64.dll`) are the core components responsible for API hooking, behavioral logging, and anti-evasion techniques. Recent updates introduce non-allocating `get_module_name()` functions for hooking [changelog.md:93-95]() and enhanced `CheckDontMonitorList()` routines for 64-bit browser compatibility [changelog.md:85-87](). The monitor incorporates advanced exception handling, such as the `RtlDispatchException` hook which verifies `module_name` pointers before dereference [changelog.md:76-78]().

For details, see [Monitor DLL Architecture](#4.1).

Sources: [analyzer/windows/dll/capemon.dll:1-17](), [analyzer/windows/dll/capemon_x64.dll:1-14](), [changelog.md:76-78](), [changelog.md:85-87](), [changelog.md:93-95]()

## Injection and Process Monitoring

The system employs multiple injection techniques to ensure the monitor DLL is loaded into target processes. This includes standard injection via `loader.exe` [analyzer/windows/bin/loader.exe:1-21]() and specialized methods like `PPLinject.exe` (V2), which provides compatibility with Windows 10 (22H2+) and Windows 11 (<=23H2) [changelog.md:95-97](). The system also handles thread resume protocols to maintain process control [changelog.md:92-94]() and allows monitor injection into the Windows Shell via `get_explorer_pid()` [analyzer/windows/analyzer.py:129-132]().

For details, see [Injection and Process Monitoring](#4.2).

Sources: [analyzer/windows/bin/loader.exe:1-21](), [analyzer/windows/bin/loader_x64.exe:1-7](), [changelog.md:92-97](), [analyzer/windows/analyzer.py:129-132]()

## Dynamic Unpacking and Debugger

The monitor DLL includes an integrated debugger and unpacker module. This subsystem detects executable code writes, monitors entropy changes via `AddTrackedRegion`, and triggers memory dumps when unpacking activity is detected [changelog.md:73-75](). It supports specific debugging actions like entropy-based detection of shellcode within mapped images [changelog.md:73-75](), `ProcessOEP()` for shellcode dumping [changelog.md:107-109](), and enhanced target keywords like "src", "dst", "&src", and "&dst" for instruction parsing [changelog.md:54-56](). The debugger is programmable and non-interactive, configured at submission by Yara signatures or options [docs/book/src/usage/monitor.rst:4-5]().

For details, see [Dynamic Unpacking and Debugger](#4.3).

Sources: [changelog.md:54-56](), [changelog.md:73-75](), [changelog.md:107-109]()

## Anti-Evasion Techniques

To counter malware evasion, CAPE implements sophisticated defenses including NTDLL unhook protection (`ntdll-unhook=1`) via `prevent_module_unhooking()` and general hook protection (`hook-protect=1`) [changelog.md:109-110](). It also includes anti-detonation bypasses for specific families by dynamically patching `ping` command lines in `NtCreateUserProcess` hooks to thwart execution delays [changelog.md:45-47]().

For details, see [Anti-Evasion Techniques](#4.4).

Sources: [changelog.md:45-47](), [changelog.md:109-110]()

## Hooking System

The hooking system intercepts a broad range of Windows APIs across categories like File I/O, Registry, Network, and Crypto. Recent additions include `RtlWow64SetThreadContext`, `K32EnumProcesses`, `WTSEnumerateProcessesW`, and `WTGetSignatureInfo` [changelog.md:105-107](). It also integrates with `YaraHarness` to detect rule canaries and manage DLL system ranges via coverage actions [changelog.md:107-108](), as well as hooks for cryptographic routines such as `SystemFunction036` (`RtlGenRandom`), `SystemFunction040`, and `SystemFunction041` [changelog.md:30-32]().

For details, see [Hooking System](#4.5).

Sources: [changelog.md:30-32](), [changelog.md:105-108]()

---

# Page: Monitor DLL Architecture

# Monitor DLL Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analyzer/windows/bin/PPLinject.exe](analyzer/windows/bin/PPLinject.exe)
- [analyzer/windows/bin/PPLinject64.exe](analyzer/windows/bin/PPLinject64.exe)
- [analyzer/windows/bin/loader.exe](analyzer/windows/bin/loader.exe)
- [analyzer/windows/bin/loader_x64.exe](analyzer/windows/bin/loader_x64.exe)
- [analyzer/windows/data/yara/Guloader.yar](analyzer/windows/data/yara/Guloader.yar)
- [analyzer/windows/data/yara/Pikabot.yar](analyzer/windows/data/yara/Pikabot.yar)
- [analyzer/windows/dll/capemon.dll](analyzer/windows/dll/capemon.dll)
- [analyzer/windows/dll/capemon_x64.dll](analyzer/windows/dll/capemon_x64.dll)
- [changelog.md](changelog.md)
- [data/yara/CAPE/DoppelPaymer.yar](data/yara/CAPE/DoppelPaymer.yar)
- [data/yara/CAPE/Guloader.yar](data/yara/CAPE/Guloader.yar)
- [data/yara/CAPE/Pafish.yar](data/yara/CAPE/Pafish.yar)
- [data/yara/CAPE/PikaBot.yar](data/yara/CAPE/PikaBot.yar)

</details>



## Purpose and Scope

The Monitor DLL subsystem (`capemon.dll` and `capemon_x64.dll`) is the core behavioral monitoring component that executes inside guest processes during malware analysis in CAPEv2. This page documents the internal architecture of these DLLs, their initialization flow, hook engine, and communication with the analyzer and result server.

The monitor provides deep visibility into process behavior by intercepting Windows API calls, monitoring direct syscalls, and providing an integrated debugger for dynamic unpacking and configuration extraction.

Sources:
- [analyzer/windows/dll/capemon.dll:1-2]()
- [analyzer/windows/dll/capemon_x64.dll:1-2]()

---

## Monitor DLL Components

The monitor system consists of architecture-specific DLLs and loaders that provide identical functionality for 32-bit and 64-bit processes:

| Component | File | Purpose |
|-----------|------|---------|
| 32-bit Monitor | `capemon.dll` | Behavioral monitoring for x86 processes [analyzer/windows/dll/capemon.dll:1-2]() |
| 64-bit Monitor | `capemon_x64.dll` | Behavioral monitoring for x64 processes [analyzer/windows/dll/capemon_x64.dll:1-2]() |
| 32-bit Loader | `loader.exe` | Injects `capemon.dll` into target processes [analyzer/windows/bin/loader.exe:1-3]() |
| 64-bit Loader | `loader_x64.exe` | Injects `capemon_x64.dll` into target processes [analyzer/windows/bin/loader_x64.exe:1-6]() |
| PPL Injector | `PPLinject.exe` / `PPLinject64.exe` | Advanced injection for protected processes (Win10/11) [analyzer/windows/bin/PPLinject.exe:1-2]() [analyzer/windows/bin/PPLinject64.exe:1-3]() |

The analyzer dynamically selects which DLL to inject based on the target process architecture, ensuring that 64-bit loaders handle 64-bit samples and vice-versa.

Sources:
- [analyzer/windows/dll/capemon.dll:1-2]()
- [analyzer/windows/dll/capemon_x64.dll:1-2]()
- [analyzer/windows/bin/loader.exe:1-3]()
- [analyzer/windows/bin/loader_x64.exe:1-6]()
- [analyzer/windows/bin/PPLinject.exe:1-2]()
- [analyzer/windows/bin/PPLinject64.exe:1-3]()

---

## Monitor DLL Lifecycle

The following sequence diagram bridges natural language space to code entity space by tracing process creation and injection down to specific PE entry points and loader execution.

**Monitor Initialization Sequence**

```mermaid
sequenceDiagram
    participant Analyzer as "analyzer.py"
    participant Loader as "loader_x64.exe"
    participant Target as "TargetProcess"
    participant Monitor as "capemon_x64.dll"
    participant ResultServer as "resultserver.py"
    
    Note over Analyzer: "Process Creation"
    Analyzer->>Target: "CreateProcess(CREATE_SUSPENDED)"
    Analyzer->>Loader: "Execute with Target PID"
    Loader->>Target: "Inject capemon DLL"
    
    Target->>Monitor: "DllMain(DLL_PROCESS_ATTACH)"
    Monitor->>Monitor: "Initialize Hook Engine"
    Monitor->>Monitor: "Parse Config Options"
    Monitor->>Monitor: "Install API Hooks"
    
    Monitor->>ResultServer: "Connect to Host IP"
    Monitor->>ResultServer: "Send PROCESS registration"
    
    Analyzer->>Target: "ResumeThread()"
    
    loop "Execution"
        Target->>Monitor: "Hooked API (e.g. NtCreateUserProcess)"
        Monitor->>ResultServer: "Send BSON/Line Log"
    end
```

Sources:
- [analyzer/windows/bin/loader.exe:1-3]()
- [analyzer/windows/bin/loader_x64.exe:1-6]()
- [analyzer/windows/dll/capemon.dll:1-2]()
- [analyzer/windows/dll/capemon_x64.dll:1-2]()

### Initialization Flow
1. **Process Creation**: The analyzer starts the target process in a suspended state using the `Process` class and flags like `CREATE_SUSPENDED`.
2. **Injection**: Injection mechanisms like `PPLinject` V2 are used for modern Windows versions (Win10 22H2+ and Win11 <= 23H2) to bypass Protected Process Light restrictions [changelog.md:93-96]().
3. **Internal Setup**: Upon loading via `loader_x64.exe` or `loader.exe`, the DLL executes its entry point (`DllMain`). It initializes hooks for critical system functions such as `NtCreateUserProcess`, `LdrGetDllHandleEx`, and `WTGetSignatureInfo` [changelog.md:33-103]().
4. **Hooking**: The monitor applies hooks to intercept process creation, file I/O, and registry access, attaching PIDs to `FILE_NEW`, `FILE_DEL`, and `FILE_MOVE` messages to track attribution [changelog.md:90-102]().

Sources:
- [changelog.md:33-103]()
- [analyzer/windows/bin/loader.exe:1-3]()
- [analyzer/windows/bin/loader_x64.exe:1-6]()

---

## Monitor DLL Internal Architecture

The monitor is designed as a modular system with specialized engines for hooking, anti-evasion, and debugging. The diagram below maps functional subsystems directly to code-level routines and hooks, bridging natural language space to code entity space.

**Code Entity Mapping: Monitor Internals**

```mermaid
graph TB
    subgraph MonitorDLL["capemon_x64.dll / capemon.dll"]
        DllEntry["DllMain"]
        
        subgraph HookingSystem["Hooking System"]
            HookEngine["Hook Engine"]
            Protection["prevent_module_unhooking()"]
            ModuleRes["get_module_name()"]
        end
        
        subgraph AnalysisModules["Analysis Modules"]
            Debugger["ActionDispatcher"]
            Unpacker["UPX Unpacker Module"]
            YaraHarness["YaraHarness"]
        end
        
        subgraph Handlers["API Handlers"]
            FileHooks["NtReadFile Hook"]
            ThreadHooks["NtCreateThreadEx Hook"]
            ExcHandler["RtlDispatchException Hook"]
            CryptoHooks["SystemFunction036 Hook"]
        end
        
        subgraph Communication["Communication"]
            PipeWriter["Netlog Connection"]
            BsonGen["BSON Generator"]
        end
    end

    DllEntry --> HookEngine
    FileHooks --> Protection
    HookEngine --> ModuleRes
    
    Debugger -->|"Action: ProcessOEP"| BsonGen
    Unpacker -->|"Import Reconstruction"| BsonGen
    YaraHarness -->|"Action: coverage"| BsonGen
    
    FileHooks --> BsonGen
    ThreadHooks --> BsonGen
    ExcHandler --> BsonGen
    CryptoHooks --> BsonGen
    
    BsonGen --> PipeWriter
```

Sources:
- [analyzer/windows/dll/capemon.dll:1-2]()
- [analyzer/windows/dll/capemon_x64.dll:1-2]()

### Hooking Engine
The engine utilizes trampolines to intercept calls. It includes advanced protections:
- **NTDLL Unhook Protection**: Controlled by `ntdll-unhook=1`, implemented via `prevent_module_unhooking()` triggered from the `NtReadFile` hook to prevent malware from restoring original NTDLL code [changelog.md:106]().
- **General Hook Protection**: Controlled by `hook-protect=1` to protect hooks in other modules besides NTDLL [changelog.md:107]().
- **Module Name Resolution**: Uses `get_module_name()` (a non-allocating function) to resolve addresses to DLL names and offsets, optimizing performance and avoiding re-entrancy issues [changelog.md:108]().
- **Crypto Hook Overhaul**: Recent updates included a major overhaul of crypto-related hooks, including `SystemFunction036` (RtlGenRandom), `SystemFunction040` (RtlEncryptMemory), and `SystemFunction041` (RtlDecryptMemory) [changelog.md:28-30]().
- **COM Hooks**: Specialized handling for Component Object Model (COM) interfaces to track WMI and other object-based interactions [changelog.md:66]().

Sources:
- [changelog.md:28-108]()
- [analyzer/windows/dll/capemon.dll:1-2]()
- [analyzer/windows/dll/capemon_x64.dll:1-2]()

### Analysis Features
- **Integrated Debugger**: Supports actions like `ProcessOEP` (allowing shellcode dumping), keywords like `src`, `dst`, `&src`, and `&dst` for instruction parsing, and software/hardware breakpoint management via `ClearThreadBreakpoint` [changelog.md:52-87](). The debugger is non-interactive and configured via submission options or Yara signatures. It leverages CPU debug registers for hardware breakpoints.
- **Unpacker**: Includes a dedicated UPX unpacker with import reconstruction capabilities and entropy-based shellcode detection within mapped images [changelog.md:71-99]().
- **YaraHarness**: Provides on-the-fly YARA scanning within the monitored process, supporting actions like `coverage` to remove DLLs from the system range once scanned [changelog.md:104](). Integration is often driven by `cape_options` in YARA rules [data/yara/CAPE/PikaBot.yar:6]() [analyzer/windows/data/yara/Pikabot.yar:6]().

Sources:
- [changelog.md:52-104]()
- [analyzer/windows/data/yara/Pikabot.yar:6]()
- [data/yara/CAPE/PikaBot.yar:6]()
- [analyzer/windows/dll/capemon.dll:1-2]()
- [analyzer/windows/dll/capemon_x64.dll:1-2]()

---

## Analyzer-Monitor Communication

Communication occurs between the Monitor DLL inside the VM and the host-side result server, facilitated by local pipe servers that forward structured logs.

**Data Flow: Monitor to Host**

```mermaid
graph LR
    subgraph Guest["Monitored Process (Guest)"]
        MonitorDLL["capemon_x64.dll"]
        PipeServer["PipeServer"]
    end

    subgraph Host["Host (CAPE Core)"]
        ResultServer["ResultServer"]
        AnalysisLog["Behavioral Log (BSON)"]
    end

    MonitorDLL -->|"Named Pipe"| PipeServer
    PipeServer -->|"TCP Socket (BSON)"| ResultServer
    ResultServer --> AnalysisLog
```

Sources:
- [analyzer/windows/dll/capemon.dll:1-2]()
- [analyzer/windows/dll/capemon_x64.dll:1-2]()

### Communication Protocol
The monitor sends messages that are handled by the host:
- `PROCESS:`: Registration of a new process.
- `FILE_NEW / FILE_DEL / FILE_MOVE`: File system activity, including PIDs to facilitate process-to-file attribution [changelog.md:102]().
- `RESUME:`: Notification that a thread or process has been resumed, used for tracking child process injection [changelog.md:90]().
- `FILE_DEL`: Standardized message for `SetFileInformationByHandle` operations [changelog.md:86]().

Sources:
- [changelog.md:86-102]()

### Result Logging
The monitor generates logs in BSON format. The `ResultServer` on the host receives these BSON-encoded logs via the protocol handler system and writes them to the task's storage path. This architecture ensures that even if a guest process crashes, the captured logs up to that point are preserved.

Sources:
- [changelog.md:86-102]()

---

## Anti-Evasion and Stealth

The monitor implements several techniques to remain hidden and functional:
- **Command Line Patching**: The `NtCreateUserProcess` hook can dynamically patch command lines (e.g., `ping` delays used by Formbook/Xloader) to thwart anti-analysis timing checks [changelog.md:43]().
- **Debug Register Protection**: Stealth is maintained in `ClearDebugRegister` and `ClearThreadBreakpoint` to ensure hardware breakpoints are handled correctly without being detected by the malware [changelog.md:85]().
- **Manifest Disabling**: Prevents `.mui` load attempts on Windows 10 22H2+ by disabling manifest generation [changelog.md:95]().
- **Exception Handling**: Hooks `RtlDispatchException`, `UnhandledExceptionFilter`, and `RtlRemoveVectoredExceptionHandler` to monitor and protect the analysis flow [changelog.md:74-103]().
- **Instrumentation Callbacks**: Refines DLL filtering (e.g., `kernelbase.dll`) for syscall hooks to maintain stability while intercepting low-level calls [changelog.md:70]().
- **Entropy Checks**: Entropy-based detection is used to identify shellcode within mapped images, with logic to ensure tracked regions are not dropped prematurely in `FreeHandler()` [changelog.md:71]().

Sources:
- [changelog.md:43-103]()
- [analyzer/windows/dll/capemon.dll:1-2]()
- [analyzer/windows/dll/capemon_x64.dll:1-2]()

---

# Page: Injection and Process Monitoring

# Injection and Process Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analyzer/linux/lib/common/results.py](analyzer/linux/lib/common/results.py)
- [analyzer/windows/analyzer.py](analyzer/windows/analyzer.py)
- [analyzer/windows/bin/PPLinject.exe](analyzer/windows/bin/PPLinject.exe)
- [analyzer/windows/bin/PPLinject64.exe](analyzer/windows/bin/PPLinject64.exe)
- [analyzer/windows/bin/loader.exe](analyzer/windows/bin/loader.exe)
- [analyzer/windows/bin/loader_x64.exe](analyzer/windows/bin/loader_x64.exe)
- [analyzer/windows/data/yara/Guloader.yar](analyzer/windows/data/yara/Guloader.yar)
- [analyzer/windows/data/yara/Pikabot.yar](analyzer/windows/data/yara/Pikabot.yar)
- [analyzer/windows/dll/capemon.dll](analyzer/windows/dll/capemon.dll)
- [analyzer/windows/dll/capemon_x64.dll](analyzer/windows/dll/capemon_x64.dll)
- [analyzer/windows/lib/api/process.py](analyzer/windows/lib/api/process.py)
- [analyzer/windows/lib/common/results.py](analyzer/windows/lib/common/results.py)
- [analyzer/windows/modules/auxiliary/evtx.py](analyzer/windows/modules/auxiliary/evtx.py)
- [changelog.md](changelog.md)
- [data/yara/CAPE/DoppelPaymer.yar](data/yara/CAPE/DoppelPaymer.yar)
- [data/yara/CAPE/Guloader.yar](data/yara/CAPE/Guloader.yar)
- [data/yara/CAPE/Pafish.yar](data/yara/CAPE/Pafish.yar)
- [data/yara/CAPE/PikaBot.yar](data/yara/CAPE/PikaBot.yar)

</details>



## Purpose and Scope

This page documents CAPE's injection infrastructure and process monitoring mechanisms within the Windows guest environment. It details the interaction between the Python-based analyzer and the low-level injection tools that deploy the monitoring DLL into target processes [analyzer/windows/analyzer.py:1-21]().

The system is designed to:
- **Deploy Monitors**: Use `loader.exe`, `loader_x64.exe`, `PPLinject.exe`, and `PPLinject64.exe` to inject `capemon.dll` or `capemon_x64.dll` into target processes [analyzer/windows/analyzer.py:31-42]().
- **Track Lifecycle**: Monitor process creation, child process spawning, and termination via specialized hooks and the `Analyzer` loop [analyzer/windows/analyzer.py:101-114]().
- **Manage Communication**: Orchestrate data flow via named pipes and synchronization primitives like events and mutexes [analyzer/windows/lib/api/process.py:38-52]().

For information about the monitor DLL internal architecture, see [Monitor DLL Architecture](4.1). For API hooking details, see [Hooking System](4.5).

Sources: [analyzer/windows/analyzer.py:1-21](), [analyzer/windows/analyzer.py:31-42](), [analyzer/windows/analyzer.py:101-114](), [analyzer/windows/lib/api/process.py:38-52]()

---

## Injection Architecture Overview

The analyzer orchestrates monitor injection using specialized executables, selecting the appropriate architecture (32-bit vs 64-bit) and method based on the target process and configuration.

### System to Code Mapping: Injection Orchestration

The following diagram maps high-level injection concepts to specific code entities and binaries in the CAPE repository, bridging natural language concepts to concrete codebase symbols.

```mermaid
graph TB
    subgraph "PythonAnalyzerSpace"
        analyzer["analyzer/windows/analyzer.py"]
        Process["Process (lib/api/process.py)"]
        PROCESS_LIST["PROCESS_LIST (analyzer.py)"]
    end
    
    subgraph "NativeInjectorsCPP"
        loader["loader.exe"]
        loader_x64["loader_x64.exe"]
        PPLinject["PPLinject.exe"]
        PPLinject64["PPLinject64.exe"]
    end
    
    subgraph "PayloadBinaries"
        capemon["capemon.dll"]
        capemon_x64["capemon_x64.dll"]
    end
    
    subgraph "TargetExecutionSpace"
        TargetPID["TargetPID (malware.exe)"]
        InjectedCapemon["InjectedCapemon (capemon.dll)"]
    end
    
    analyzer --> Process
    Process --> PROCESS_LIST
    
    Process -->|"subprocess.Popen"| loader
    Process -->|"subprocess.Popen"| loader_x64
    Process -->|"subprocess.Popen"| PPLinject
    Process -->|"subprocess.Popen"| PPLinject64
    
    loader -.->|"CreateRemoteThread"| TargetPID
    loader_x64 -.->|"CreateRemoteThread"| TargetPID
    PPLinject -.->|"PPL Bypass"| TargetPID
    PPLinject64 -.->|"PPL Bypass"| TargetPID
    
    loader -->|"loads"| capemon
    loader_x64 -->|"loads"| capemon_x64
    PPLinject -->|"loads"| capemon
    PPLinject64 -->|"loads"| capemon_x64

    TargetPID --> InjectedCapemon
```

Sources: [analyzer/windows/analyzer.py:31-42](), [analyzer/windows/analyzer.py:92-110](), [analyzer/windows/lib/api/process.py:188-215]()

---

## Injection Methods

### Loader-Based Injection

The primary injection mechanism uses `loader.exe` (32-bit) and `loader_x64.exe` (64-bit) to inject the monitor DLL. These are standalone binaries designed to perform cross-process memory manipulation.

**Selection Logic**:
The `Process` class determines the target architecture using `is_os_64bit()` [analyzer/windows/lib/api/process.py:149-150](). Loader file names are referenced from constants `LOADER32_NAME` and `LOADER64_NAME` [analyzer/windows/lib/api/process.py:41-42]().

**Execution Flow**:
1. **Preparation**: The analyzer identifies the target PID and the appropriate monitor DLL (`capemon.dll` or `capemon_x64.dll`) [analyzer/windows/analyzer.py:105-108]().
2. **Invocation**: The loader binary is executed via `subprocess.Popen` [analyzer/windows/lib/api/process.py:11]().
3. **Internal Loader Mechanism**:
   - Opens a handle to the target process via `OpenProcess` [analyzer/windows/lib/api/process.py:132-133]().
   - Allocates memory and writes paths inside the remote address space.
   - Forces execution to load the monitoring payload.

Sources: [analyzer/windows/analyzer.py:105-108](), [analyzer/windows/lib/api/process.py:11](), [analyzer/windows/lib/api/process.py:41-42](), [analyzer/windows/lib/api/process.py:132-133](), [analyzer/windows/lib/api/process.py:149-150]()

### PPLinject - Protected Process Injection

`PPLinject.exe` and `PPLinject64.exe` provide compatibility with modern Windows versions to inject into Protected Process Light (PPL) processes.

**Technique Overview**:
1. **PPL Bypassing**: Circumvents protection levels that block standard `CreateRemoteThread` injection. `PPLinject V2` ensures full compatibility with all Windows 10 (22H2+) and Windows 11 (<=23H2) builds [changelog.md:96]().
2. **Compatibility**: `PPLinject64.exe` is utilized for x64 system processes and newer Windows builds [analyzer/windows/bin/PPLinject64.exe:1-10]() (referencing injection utilities in bin).

Sources: [changelog.md:96](), [analyzer/windows/bin/PPLinject64.exe:1-10]()

---

## Process Lifecycle Management

### Tracking and Discovery

The analyzer maintains several global lists to track the state of processes during the analysis session.

| List Name | Purpose |
|-----------|---------|
| `PROCESS_LIST` | All processes discovered during the session [analyzer/windows/analyzer.py:101]() |
| `INJECT_LIST` | Processes targeted for monitor injection [analyzer/windows/analyzer.py:102]() |
| `DUMPED_LIST` | Processes that have undergone memory dumping [analyzer/windows/analyzer.py:97]() |
| `PROC_DUMPED_LIST`| Tracks successful process dumps [analyzer/windows/analyzer.py:99]() |

**Discovery Channels**:
- **Direct Execution**: Samples started by the analyzer via the `Package` base class [analyzer/windows/analyzer.py:29]().
- **Monitor Notifications**: When a hooked process creates a child, the monitor sends a notification via the command pipe handled by `PipeDispatcher` [analyzer/windows/analyzer.py:87](). Monitor messages like `FILE_NEW`, `FILE_DEL`, and `FILE_MOVE` include PIDs to improve attribution [changelog.md:105]().
- **Explorer/Shell**: The analyzer locates the shell via `get_explorer_pid()` [analyzer/windows/analyzer.py:129-132]().
- **Image Name Enumeration**: Uses `EnumProcesses` and `GetProcessImageFileNameA` to find processes by suffix via `pids_from_image_names()` [analyzer/windows/analyzer.py:135-169]().

Sources: [analyzer/windows/analyzer.py:29](), [analyzer/windows/analyzer.py:87](), [analyzer/windows/analyzer.py:97-103](), [analyzer/windows/analyzer.py:129-132](), [analyzer/windows/analyzer.py:135-169](), [changelog.md:105]()

### System to Code Mapping: Injection Filtering Flow

```mermaid
graph TD
    NewProcessEvent["NewProcessEvent"] --> ProtCheck{"in_protected_path()"}
    ProtCheck -->|Yes| Skip["SkipInjection"]
    ProtCheck -->|No| PIDCheck{"Is Hidden PID / HIDE_PIDS"}
    PIDCheck -->|Yes| Skip
    PIDCheck -->|No| SelectLoader["Select loader.exe / PPLinject.exe"]
    SelectLoader --> ExecLoader["subprocess.Popen()"]
    ExecLoader --> Success{"Injection Success?"}
    Success -->|Yes| AddInject["Update INJECT_LIST"]
    Success -->|No| LogFail["Log Injection Error"]
```

Sources: [analyzer/windows/analyzer.py:114](), [analyzer/windows/analyzer.py:135-169](), [analyzer/windows/analyzer.py:180-191]()

### Injection Logic and Constraints

The injection pipeline applies validation checks and path filters before executing loaders.

**Key Filters:**
1. **Protected Paths**: Directories like `System32` or restricted zones are skipped via `in_protected_path()` [analyzer/windows/analyzer.py:180-191]().
2. **Hidden PIDs**: Internal CAPE components are excluded via `HIDE_PIDS` [analyzer/windows/analyzer.py:114]().
3. **System Processes**: Critical services are identified via `pids_from_image_names` [analyzer/windows/analyzer.py:135-169]().
4. **Monitor Configuration**: Monitor updates include `NtCreateUserProcess` hooks to thwart delays (e.g., Formbook/Xloader) and specific handling for 64-bit browser compatibility [changelog.md:99-110]().

Sources: [analyzer/windows/analyzer.py:114](), [analyzer/windows/analyzer.py:135-169](), [analyzer/windows/analyzer.py:180-191](), [changelog.md:99-110]()

---

## Inter-Process Communication (IPC)

CAPE uses a dual-pipe architecture for control and data.

### Named Pipes and Netlog

1. **Command Pipe (`PIPE`)**:
   - Managed by `PipeDispatcher` [analyzer/windows/analyzer.py:87]() and `PipeForwarder`.
   - `PipeServer` initializes the named pipe for bidirectional communication [analyzer/windows/analyzer.py:87]().
2. **Log Pipe and Result Server**:
   - Streams behavioral logs to the host via the `LogServer` [analyzer/windows/lib/api/process.py:91]().
   - The server utilizes `CreateNamedPipeW` with `PIPE_ACCESS_INBOUND` to receive data from monitored processes.
   - `HandlerContext` in `resultserver.py` manages the actual socket data flow and storage paths [lib/cuckoo/core/resultserver.py:122-130]().

Sources: [analyzer/windows/analyzer.py:87](), [analyzer/windows/lib/api/process.py:91](), [lib/cuckoo/core/resultserver.py:122-130]()

### Synchronization Primitives

- **`TERMINATE_EVENT`**: Signaled to tell monitors to stop [analyzer/windows/analyzer.py:41]().
- **`SHUTDOWN_MUTEX`**: Held by the analyzer; its release indicates analyzer termination [analyzer/windows/analyzer.py:40]().

Sources: [analyzer/windows/analyzer.py:40-41]()

---

## Process Monitoring Configuration

### Service and WMI Monitoring

- **`pid_from_service_name(servicename)`**: Finds the PID of a Windows service using `ADVAPI32.OpenSCManagerA` and `QueryServiceStatusEx` [analyzer/windows/analyzer.py:117-126]().
- **`get_explorer_pid()`**: Finds the shell process via `GetWindowThreadProcessId` [analyzer/windows/analyzer.py:129-132]().
- **WMI Monitoring**: Recent updates included WMI fixes to ensure robust process interaction [changelog.md:99]().

Sources: [analyzer/windows/analyzer.py:117-132](), [changelog.md:99]()

### Auxiliary Module Integration

Auxiliary modules are notified of process changes to coordinate extra-process monitoring.

- **`add_pid_to_aux_modules(pid)`**: Iterates through `AUX_ENABLED` and calls `add_pid` [analyzer/windows/analyzer.py:199-205]().
- **`del_pid_from_aux_modules(pid)`**: Cleans up tracking by calling `del_pid` on auxiliary modules [analyzer/windows/analyzer.py:207-213]().

Sources: [analyzer/windows/analyzer.py:199-213]()

---

## Key Components and Files

| Component | Path | Role |
|-----------|------|------|
| **Analyzer Orchestrator** | [analyzer/windows/analyzer.py]() | Main loop managing injection and IPC servers. |
| **Process Wrapper** | [analyzer/windows/lib/api/process.py]() | Python class for managing process handles and injection execution. |
| **Loader Binary (x64)** | [analyzer/windows/bin/loader_x64.exe]() | Primary x64 injection utility. |
| **Loader Binary (x86)** | [analyzer/windows/bin/loader.exe]() | Primary x86 injection utility. |
| **PPLinject Binary (x64)** | [analyzer/windows/bin/PPLinject64.exe]() | x64 injection utility for Protected Processes. |
| **PPLinject Binary (x86)** | [analyzer/windows/bin/PPLinject.exe]() | x86 injection utility for Protected Processes. |
| **Monitor Payload (x64)** | [analyzer/windows/dll/capemon_x64.dll]() | 64-bit behavioral monitoring library. |
| **Monitor Payload (x86)** | [analyzer/windows/dll/capemon.dll]() | 32-bit behavioral monitoring library. |

Sources: [analyzer/windows/analyzer.py:1-112](), [analyzer/windows/lib/api/process.py:188-215](), [analyzer/windows/bin/loader_x64.exe:1-10](), [analyzer/windows/bin/loader.exe:1-10](), [analyzer/windows/bin/PPLinject64.exe:1-10](), [analyzer/windows/bin/PPLinject.exe:1-10](), [analyzer/windows/dll/capemon_x64.dll:1-10](), [analyzer/windows/dll/capemon.dll:1-10]()

---

# Page: Dynamic Unpacking and Debugger

# Dynamic Unpacking and Debugger

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILLS.md](SKILLS.md)
- [analyzer/windows/bin/PPLinject.exe](analyzer/windows/bin/PPLinject.exe)
- [analyzer/windows/bin/PPLinject64.exe](analyzer/windows/bin/PPLinject64.exe)
- [analyzer/windows/bin/loader.exe](analyzer/windows/bin/loader.exe)
- [analyzer/windows/bin/loader_x64.exe](analyzer/windows/bin/loader_x64.exe)
- [analyzer/windows/data/yara/Guloader.yar](analyzer/windows/data/yara/Guloader.yar)
- [analyzer/windows/data/yara/Pikabot.yar](analyzer/windows/data/yara/Pikabot.yar)
- [analyzer/windows/dll/capemon.dll](analyzer/windows/dll/capemon.dll)
- [analyzer/windows/dll/capemon_x64.dll](analyzer/windows/dll/capemon_x64.dll)
- [changelog.md](changelog.md)
- [data/yara/CAPE/DoppelPaymer.yar](data/yara/CAPE/DoppelPaymer.yar)
- [data/yara/CAPE/Guloader.yar](data/yara/CAPE/Guloader.yar)
- [data/yara/CAPE/Pafish.yar](data/yara/CAPE/Pafish.yar)
- [data/yara/CAPE/PikaBot.yar](data/yara/CAPE/PikaBot.yar)
- [docs/book/src/_images/screenshots/debugger2disassembler.png](docs/book/src/_images/screenshots/debugger2disassembler.png)
- [docs/book/src/usage/cluster_administration.rst](docs/book/src/usage/cluster_administration.rst)
- [docs/book/src/usage/index.rst](docs/book/src/usage/index.rst)
- [docs/book/src/usage/internals.rst](docs/book/src/usage/internals.rst)
- [docs/book/src/usage/monitor.rst](docs/book/src/usage/monitor.rst)
- [docs/book/src/usage/performance.rst](docs/book/src/usage/performance.rst)
- [modules/processing/script_log_processing.py](modules/processing/script_log_processing.py)
- [tests/test_agent_worktree.py](tests/test_agent_worktree.py)
- [utils/agent_worktree.py](utils/agent_worktree.py)

</details>



This page documents the integrated debugger and dynamic unpacking capabilities within `capemon.dll` and `capemon_x64.dll`, the behavioral monitoring components of CAPEv2 [docs/book/src/usage/monitor.rst:1-3](). The debugger provides step execution, breakpoint management, memory dumping, and automated unpacking functionality to extract hidden payloads from packed or obfuscated malware [docs/book/src/usage/monitor.rst:5-5]().

Sources: [docs/book/src/usage/monitor.rst:1-5]()

## Overview

CAPE's debugger is a programmable component configured at submission via YARA signatures or submission options, allowing hardware breakpoints to be set dynamically [docs/book/src/usage/monitor.rst:5-5](). It is designed to avoid standard Windows debugging interfaces (`DbgUi`) to minimize detection by anti-debug techniques, relying instead on CPU debug registers and exception handling [docs/book/src/usage/monitor.rst:7-8]().

Sources: [docs/book/src/usage/monitor.rst:5-8]()

## Debugger Architecture

The debugger intercepts execution flow using hardware debug registers (`DR0-DR3`) or software breakpoints. When a breakpoint is hit, the internal execution engine dispatches pre-defined actions defined in the analysis configuration [docs/book/src/usage/monitor.rst:62-63]().

### Debugger Component Flow
This diagram maps the logical debugger components to the internal implementation structures found in the monitor binaries (`capemon.dll`) and exception-handling routines, bridging natural language concepts to internal code routines.

```mermaid
graph TB
    subgraph "MonitorCore"
        ExceptionHandler["RtlDispatchException"]
        InstrHandler["InstructionHandler"]
        SoftwareBP["ClearSoftwareBreakpoints"]
        HardwareBP["ClearDebugRegister"]
        TraceEngine["TraceEngine"]
        ActionDispatcher["ActionDispatcher"]
    end

    subgraph "InternalState"
        BreakpointList["BreakpointList"]
        TrackedRegions["AddTrackedRegion / GetTrackedRegion"]
        DebugRegisters["DebugRegisters DR0-DR3"]
        DebuggerInit["DebuggerInitialised"]
    end

    subgraph "TriggerMechanisms"
        YaraHarness["YaraHarness Memory Scan"]
        YaraBP["YARA Metadata Breakpoints"]
        ConfigOptions["Submission Options bp0-bp3"]
        EntryPoint["Entry Point Detection"]
    end

    subgraph "DebuggerActions"
        DumpImage["DumpImage PE Dump"]
        StepOEP["ProcessOEP Shellcode/UPX"]
        PatchBytes["Patch Memory Modification"]
        ControlFlow["Skip/Jmp/Goto/Ret"]
        Experimental["Guard Violation Trap"]
        StringReg["String Register Iterator"]
    end

    ExceptionHandler --> InstrHandler
    ExceptionHandler --> SoftwareBP
    ExceptionHandler --> HardwareBP
    InstrHandler --> TraceEngine
    TraceEngine --> ActionDispatcher

    YaraHarness --> YaraBP
    YaraBP --> BreakpointList
    ConfigOptions --> DebuggerInit
    EntryPoint --> BreakpointList

    BreakpointList --> SoftwareBP
    DebugRegisters --> HardwareBP
    TrackedRegions --> ActionDispatcher

    ActionDispatcher --> DumpImage
    ActionDispatcher --> StepOEP
    ActionDispatcher --> PatchBytes
    ActionDispatcher --> ControlFlow
    ActionDispatcher --> StringReg
    ActionDispatcher --> Experimental
```
Sources: [docs/book/src/usage/monitor.rst:5-15](), [changelog.md:30-110]()

### Debugger Initialization and Control

The debugger is initialized via submission options or YARA matches (e.g., Guloader and PikaBot rules defining `cape_options` in metadata) [data/yara/CAPE/Guloader.yar:1-18](). It can be configured to break on the entry point (`ep`) of the main executable or DLL [docs/book/src/usage/monitor.rst:18-18](). CAPE supports persistent software breakpoints via `softbpmode=1` (defaulting to one-shot) [changelog.md:47-47]().

| Initialization Method | Implementation | Configuration Example |
|----------------------|----------------|-----------------------|
| Hardware Breakpoints | `DR0-DR3` Registers | `bp0=0x1234` [docs/book/src/usage/monitor.rst:17-17]() |
| Persistent Breakpoints | `softbpmode` | `softbpmode=1` [changelog.md:47-47]() |
| Target Keywords | Action Arguments | `action0=dumpimage:&src` [changelog.md:55-56]() |
| String Probing | `string` Action | `action0=string` (iterates registers) [changelog.md:64-65]() |

Sources: [docs/book/src/usage/monitor.rst:13-18](), [changelog.md:47-65](), [data/yara/CAPE/Guloader.yar:1-18]()

## Unpacker Module

The unpacker module automates the extraction of payloads by monitoring memory writes, section modifications, and entropy changes. It includes specialized logic for popular packers like UPX and generic shellcode extraction.

### Unpacking Data Flow and Code Mapping
This diagram bridges the natural language concepts of memory monitoring and unpacking to concrete functions and data maps within `capemon.dll` and host processing handlers.

```mermaid
graph LR
    subgraph "GuestMonitor capemon.dll"
        Entropy["GetEntropy"]
        MemWrite["WriteMemoryHandler"]
        UPXModule["UPX Unpacker Engine"]
        RegTrack["AddTrackedRegion / GetTrackedRegion"]
        ShellDetect["Entropy Shellcode Detection"]
        FreeHnd["FreeHandler"]
    end

    subgraph "HostResultProcessing"
        UnpackMap["unpack_map"]
        InjectMap["inject_map"]
        FamilyDetect["Family Detections"]
    end

    Entropy --> RegTrack
    MemWrite --> RegTrack
    UPXModule --> RegTrack
    ShellDetect --> RegTrack
    FreeHnd --> RegTrack

    RegTrack -- "Monitor Message" --> UnpackMap
    UnpackMap --> FamilyDetect
```
Sources: [changelog.md:57-58](), [changelog.md:74-75](), [changelog.md:84-85]()

### UPX and Generic Unpacking

CAPE supports advanced unpacking features:
- **OEP Stepping**: The `ProcessOEP` action allows the debugger to trace execution until it reaches the Original Entry Point, supporting shellcode dumping [changelog.md:108-108]().
- **UPX Import Reconstruction**: Import reconstruction is enabled for the UPX unpacker to improve the quality of recovered binaries [changelog.md:102-102]().
- **Entropy-based Detection**: The unpacker uses entropy checks to identify shellcode within mapped images [changelog.md:74-74](). Refinements prevent dropping tracked regions in `FreeHandler()` to ensure analysis continuity [changelog.md:74-75]().
- **Region Management**: `AddTrackedRegion()` and `GetTrackedRegion()` manage memory ranges identified as potentially containing unpacked code [changelog.md:84-85]().

Sources: [changelog.md:74-108]()

## Trace and Step Execution

The trace engine provides instruction-level visibility into malware behavior. The monitor handles distinct code regions during debugging/tracing, filtering control characters from debugger logs using `StrTest()` / `StrTestW()` functions [changelog.md:108-108]().

Instruction parsing supports action target argument keywords such as `src`, `dst`, `&src`, and `&dst` [changelog.md:55-56]().

Sources: [changelog.md:55-56](), [changelog.md:108-108]()

## Breakpoint Mechanisms

CAPE supports both software and hardware breakpoints, with logic dedicated to evading anti-debug checks.

### Hardware Breakpoints (Debug Registers)

Hardware breakpoints use the CPU's `DR0-DR3` registers [docs/book/src/usage/monitor.rst:15-15](). Stability updates improved `ClearDebugRegister()` and ensured `ClearThreadBreakpoint()` is only called if an address is explicitly set [changelog.md:88-88]().

### Software Breakpoints

Software breakpoints are managed internally by the monitor. Fixes address iterator invalidation bugs in `ClearSoftwareBreakpoints()` and `ClearSoftwareBreakpointsInRange()` [changelog.md:90-90](). Non-internal breakpoints that are ignored are recorded in the analysis log [changelog.md:56-57]().

Sources: [docs/book/src/usage/monitor.rst:15-15](), [changelog.md:56-57](), [changelog.md:88-90]()

## Debugger Actions and Memory Dumps

Actions are pre-determined at submission or triggered by YARA rules and executed when a breakpoint is hit [docs/book/src/usage/monitor.rst:62-63]().

### Action Dispatcher

The action dispatcher executes commands based on breakpoint configurations.

| Action Category | Examples | Description |
|-----------------|----------|-------------|
| **Dumping** | `dumpimage`, `dump` | Triggers memory region captures; supports `&src` and `&dst` [changelog.md:55-56](). |
| **Unpacking** | `ProcessOEP` | Specialized for shellcode and packer OEP detection [changelog.md:108-108](). |
| **Probing** | `string` | Iterates through registers to find string buffers [changelog.md:64-65](). |
| **YARA** | `coverage` | YaraHarness action to remove a DLL from the system range [changelog.md:107-107](). |
| **Control Flow**| `skip`, `goto`, `ret`| Manipulates instruction pointers to bypass checks [docs/book/src/usage/monitor.rst:65-68](). |

Sources: [docs/book/src/usage/monitor.rst:62-98](), [changelog.md:55-108]()

### Memory Dump Triggers and Processing

Memory dumps are triggered by debugger actions and processed by background modules (`procmemory.py`). The memory analysis engine iterates through `.dmp` files, extracts PE files from memory regions via `get_procmemory_pe()`, and runs YARA scans on the dumps.

- **Contextual Logging**: `DumpSectionViewsForPid()` includes PIDs in its log output [changelog.md:65-65]().
- **Limiting**: Excessive `DumpCount` increments are throttled to prevent resource exhaustion [changelog.md:83-83]().
- **Artifact Generation**: Monitor messages for `FILE_NEW`, `FILE_DEL`, and `FILE_MOVE` include PIDs to accompany dump tracking [changelog.md:105-105]().

Sources: [changelog.md:65-105]()

## YARA Integration

YARA rules trigger debugger actions dynamically via `cape_options` metadata [docs/book/src/usage/monitor.rst:5-5]().

- **PikaBot and Guloader Examples**: Rules for PikaBot and Guloader utilize metadata to describe loader and payload characteristics [data/yara/CAPE/Guloader.yar:1-18](), [data/yara/CAPE/PikaBot.yar:1-44](), with anti-hook bypass options configured via metadata fields.
- **YaraHarness**: Updates to `YaraHarness` allow the `coverage` action to remove a DLL from the system range, optimizing the scanning surface [changelog.md:107-107]().

Sources: [docs/book/src/usage/monitor.rst:5-5](), [changelog.md:107-107](), [data/yara/CAPE/Guloader.yar:1-18](), [data/yara/CAPE/PikaBot.yar:1-44]()

---

# Page: Anti-Evasion Techniques

# Anti-Evasion Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analyzer/linux/lib/api/screenshot.py](analyzer/linux/lib/api/screenshot.py)
- [analyzer/linux/modules/auxiliary/human.py](analyzer/linux/modules/auxiliary/human.py)
- [analyzer/linux/modules/auxiliary/screenshots.py](analyzer/linux/modules/auxiliary/screenshots.py)
- [analyzer/windows/bin/PPLinject.exe](analyzer/windows/bin/PPLinject.exe)
- [analyzer/windows/bin/PPLinject64.exe](analyzer/windows/bin/PPLinject64.exe)
- [analyzer/windows/bin/loader.exe](analyzer/windows/bin/loader.exe)
- [analyzer/windows/bin/loader_x64.exe](analyzer/windows/bin/loader_x64.exe)
- [analyzer/windows/data/yara/Guloader.yar](analyzer/windows/data/yara/Guloader.yar)
- [analyzer/windows/data/yara/Pikabot.yar](analyzer/windows/data/yara/Pikabot.yar)
- [analyzer/windows/dll/capemon.dll](analyzer/windows/dll/capemon.dll)
- [analyzer/windows/dll/capemon_x64.dll](analyzer/windows/dll/capemon_x64.dll)
- [analyzer/windows/modules/auxiliary/browser.py](analyzer/windows/modules/auxiliary/browser.py)
- [analyzer/windows/modules/auxiliary/digisig.py](analyzer/windows/modules/auxiliary/digisig.py)
- [analyzer/windows/modules/auxiliary/disguise.py](analyzer/windows/modules/auxiliary/disguise.py)
- [analyzer/windows/modules/auxiliary/screenshots.py](analyzer/windows/modules/auxiliary/screenshots.py)
- [analyzer/windows/modules/auxiliary/tlsdump.py](analyzer/windows/modules/auxiliary/tlsdump.py)
- [analyzer/windows/modules/auxiliary/usage.py](analyzer/windows/modules/auxiliary/usage.py)
- [changelog.md](changelog.md)
- [data/yara/CAPE/DoppelPaymer.yar](data/yara/CAPE/DoppelPaymer.yar)
- [data/yara/CAPE/Guloader.yar](data/yara/CAPE/Guloader.yar)
- [data/yara/CAPE/Pafish.yar](data/yara/CAPE/Pafish.yar)
- [data/yara/CAPE/PikaBot.yar](data/yara/CAPE/PikaBot.yar)

</details>



This page documents CAPEv2's anti-evasion subsystem, designed to defeat sophisticated malware that attempts to detect analysis environments. These techniques operate across multiple layers: host virtualization configuration, guest monitoring (`capemon.dll` and `capemon_x64.dll`), and runtime behavior analysis. CAPEv2 specifically addresses modern threats like Pikabot, Formbook, and Guloader that employ advanced anti-hooking, anti-debugging, and shellcode-based evasion.

Sources: [changelog.md:1-110]()

## Overview and Architecture

CAPEv2 implements a defense-in-depth approach to evading malware anti-analysis checks, ranging from hypervisor-level spoofing to sophisticated in-memory hook protection.

### Diagram: Evasion Countermeasure Flow
```mermaid
graph TB
    Malware["Malware"]
    QEMU["QEMU_Patches"]
    SeaBIOS["SeaBIOS_Patches"]
    HookProtection["capemon.dll"]
    SyscallBreakpoints["capemon_x64.dll"]
    AntiDebugBypass["disguise.py"]
    NTDLLProtection["prevent_module_unhooking"]
    LoaderExe["loader.exe"]
    PPLinjectExe["PPLinject.exe"]

    Malware -- "VM checks" --> QEMU
    Malware -- "BIOS checks" --> SeaBIOS
    Malware -- "API unhooking" --> HookProtection
    Malware -- "Direct syscalls" --> SyscallBreakpoints
    Malware -- "Debug detection" --> AntiDebugBypass
    Malware -- "NTDLL manipulation" --> NTDLLProtection
    
    LoaderExe -- "Injects" --> HookProtection
    PPLinjectExe -- "Injects_PPL" --> HookProtection
```
Sources: [changelog.md:27-31](), [changelog.md:100-110](), [analyzer/windows/bin/loader.exe:1-6]()

## Monitor-Level Hook Protection and Restoration

CAPEv2's monitor DLLs (`capemon.dll` and `capemon_x64.dll`) implement robust protection mechanisms to ensure behavioral monitoring remains active even if malware attempts to remove or overwrite hooks [changelog.md:100-110]().

### Diagram: Hook Protection System Architecture (Code Entity Space)
```mermaid
graph TD
    NtReadFileCall["NtReadFile"] --> CapemonDll["capemon.dll"]
    Capemonx64Dll["capemon_x64.dll"] --> PreventUnhooking["prevent_module_unhooking"]
    CapemonDll --> PreventUnhooking
    PreventUnhooking --> RestoreHooks["restore_hooks"]
    RestoreHooks --> GetModuleName["get_module_name"]
    GetModuleName --> InstrumentationCallback["InstrumentationCallback"]
```
Sources: [changelog.md:70-74](), [changelog.md:100-110](), [analyzer/windows/dll/capemon.dll:1-10](), [analyzer/windows/dll/capemon_x64.dll:1-10]()

**Key Mechanisms:**
1. **NTDLL-specific protection** (`ntdll-unhook=1`): Prevents unhooking of `ntdll.dll` hooks via `prevent_module_unhooking()`. This is typically triggered from the `NtReadFile` hook to block malware from re-reading the original `ntdll.dll` from disk to overwrite in-memory hooks [changelog.md:109]().
2. **General hook protection** (`hook-protect=1`): Protects hooks outside of `ntdll.dll` (disabled by default) [changelog.md:110]().
3. **Module Name Resolution**: Utilizes a non-allocating `get_module_name()` routine instead of allocating `convert_address_to_dll_name_and_offset()` to resolve module names during hooking without triggering allocation-based heuristic detections [changelog.md:108]().
4. **Instrumentation Callback**: Refined DLL filtering (including `kernelbase.dll`) maintains syscall hooks even when malware bypasses user-mode API wrappers [changelog.md:73]().

Sources: [changelog.md:70-74](), [changelog.md:100-110]()

## Syscall Breakpoints and Stealth

Syscall breakpoints redirect direct system calls back through traditional hooks, defeating anti-hooking techniques that bypass user-mode API hooks by manually executing `syscall` or `int 2e` instructions [analyzer/windows/data/yara/Pikabot.yar:6-10]().

| Function/Entity | Description | Source |
| :--- | :--- | :--- |
| `ClearThreadBreakpoint` | Only calls if an address is set; improves debug output in `ClearDebugRegister`. | [changelog.md:88]() |
| `ClearDebugRegister` | Hardened to prevent detection of hardware breakpoints. | [changelog.md:88]() |
| `Instrumentation callback` | Refined DLL filtering for syscall hooks in `kernelbase.dll`. | [changelog.md:73]() |
| `ClearSoftwareBreakpoints` | Fixed iterator invalidation bugs in `ClearSoftwareBreakpoints()` and `ClearSoftwareBreakpointsInRange()` to ensure clean removal of software breakpoints. | [changelog.md:90]() |

Sources: [changelog.md:70-74](), [changelog.md:88](), [changelog.md:90]()

## Anti-Debug Bypasses and Process Hiding

CAPEv2 implements multiple techniques to evade standard anti-debugging and environment detection checks:

* **Exception Handling Stealth**: Hooks `RtlRemoveVectoredExceptionHandler`, `UnhandledExceptionFilter`, and `RtlDispatchException` to prevent malware from manipulating the structured exception handling (SEH) chain to detect or remove the monitor [changelog.md:77](), [changelog.md:106]().
* **PPLinject V2**: Provides compatibility via `PPLinject.exe` and `PPLinject64.exe` for injecting the monitor into Protected Process Light (PPL) processes on Windows 10 (22H2+) and Windows 11 (<=23H2), bypassing protected process restrictions [changelog.md:96](), [analyzer/windows/bin/PPLinject64.exe:1-10]().
* **Process Enumeration Hooks**: Hooks `K32EnumProcesses`, `WTSEnumerateProcessesW`, and `WTSEnumerateProcessesExW` to hide analysis tools and monitor-related processes from the malware [changelog.md:106]().
* **Environment Disguising**: Auxiliary modules such as `Disguise` (`analyzer/windows/modules/auxiliary/disguise.py`) randomize identifiers like the Windows `ProductId` in the registry to prevent sandbox fingerprinting [analyzer/windows/modules/auxiliary/disguise.py:47-95]().
* **WMI Fixes**: Improved WMI query handling ensures queries commonly used for environment detection return expected responses [changelog.md:99]().

Sources: [changelog.md:77](), [changelog.md:90](), [changelog.md:96](), [changelog.md:99](), [changelog.md:106](), [analyzer/windows/bin/PPLinject64.exe:1-10](), [analyzer/windows/modules/auxiliary/disguise.py:47-95]()

## Targeted Evasion Bypasses (Pikabot, Guloader, Formbook)

CAPEv2 leverages YARA rule integration and custom harness options to automatically handle complex unpackers and anti-analysis loops in specific malware families [analyzer/windows/data/yara/Guloader.yar:1-47](), [analyzer/windows/data/yara/Pikabot.yar:1-15]().

### Diagram: YARA Breakpoint & Debugger Action Engine (Code Entity Space)
```mermaid
graph TD
    GuloaderYar["Guloader.yar"] --> CapeOptions["cape_options"]
    CapeOptions --> BreakpointTrigger["bp0=$trap0,action0=ret"]
    BreakpointTrigger --> ClearSoftwareBreakpoints["ClearSoftwareBreakpoints"]
    ClearSoftwareBreakpoints --> ClearThreadBreakpoint["ClearThreadBreakpoint"]
    ClearThreadBreakpoint --> NtAllocateVirtualMemory["ntdll::NtAllocateVirtualMemory"]
```
Sources: [analyzer/windows/data/yara/Guloader.yar:6-35](), [changelog.md:88-90]()

* **Pikabot Bypass**: Uses YARA rules in `analyzer/windows/data/yara/Pikabot.yar` to detect anti-hooking routines, indirect syscall patterns (`$indirect`), and timing checks (`$rdtsc`) [analyzer/windows/data/yara/Pikabot.yar:1-15]().
* **Guloader Bypass**: Utilizes complex `cape_options` within YARA signatures (`analyzer/windows/data/yara/Guloader.yar`) to automate debugger actions, set persistent or one-shot breakpoints (`bp0=$trap0`), return from anti-debug functions (`action0=ret`), or jump directly to core functions (`action2=goto:ntdll::NtAllocateVirtualMemory`) [analyzer/windows/data/yara/Guloader.yar:6-35]().
* **Formbook/Xloader Bypass**: Hooks `NtCreateUserProcess` to dynamically patch `ping` command lines to defeat anti-analysis delay loops [changelog.md:47]().

Sources: [changelog.md:47](), [analyzer/windows/data/yara/Guloader.yar:6-35](), [analyzer/windows/data/yara/Pikabot.yar:1-15]()

## Configuration Reference

### Monitor Options

* `ntdll-unhook=1`: Enables protection against malware re-reading `ntdll.dll` from disk to overwrite hooks via `prevent_module_unhooking()` [changelog.md:109]().
* `hook-protect=1`: Extends protection to all active hooks in the process, preventing tampering beyond `ntdll` [changelog.md:110]().
* `include-apis`: A colon-separated list of specific API names to monitor [changelog.md:87]().
* `softbpmode=1`: Configures software breakpoints to persist across hits rather than defaulting to one-shot removal [changelog.md:47]().

Sources: [changelog.md:47](), [changelog.md:87](), [changelog.md:109](), [changelog.md:110]()

---

# Page: Hooking System

# Hooking System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analyzer/windows/bin/PPLinject.exe](analyzer/windows/bin/PPLinject.exe)
- [analyzer/windows/bin/PPLinject64.exe](analyzer/windows/bin/PPLinject64.exe)
- [analyzer/windows/bin/loader.exe](analyzer/windows/bin/loader.exe)
- [analyzer/windows/bin/loader_x64.exe](analyzer/windows/bin/loader_x64.exe)
- [analyzer/windows/data/yara/BuerLoader.yar](analyzer/windows/data/yara/BuerLoader.yar)
- [analyzer/windows/data/yara/BumbleBee.yar](analyzer/windows/data/yara/BumbleBee.yar)
- [analyzer/windows/data/yara/GetTickCountAntiVM.yar](analyzer/windows/data/yara/GetTickCountAntiVM.yar)
- [analyzer/windows/data/yara/Guloader.yar](analyzer/windows/data/yara/Guloader.yar)
- [analyzer/windows/data/yara/Pikabot.yar](analyzer/windows/data/yara/Pikabot.yar)
- [analyzer/windows/data/yara/Rhadamanthys.yar](analyzer/windows/data/yara/Rhadamanthys.yar)
- [analyzer/windows/data/yara/UrsnifV3.yar](analyzer/windows/data/yara/UrsnifV3.yar)
- [analyzer/windows/dll/capemon.dll](analyzer/windows/dll/capemon.dll)
- [analyzer/windows/dll/capemon_x64.dll](analyzer/windows/dll/capemon_x64.dll)
- [changelog.md](changelog.md)
- [data/yara/CAPE/BuerLoader.yar](data/yara/CAPE/BuerLoader.yar)
- [data/yara/CAPE/BumbleBee.yar](data/yara/CAPE/BumbleBee.yar)
- [data/yara/CAPE/DoppelPaymer.yar](data/yara/CAPE/DoppelPaymer.yar)
- [data/yara/CAPE/DridexV4.yar](data/yara/CAPE/DridexV4.yar)
- [data/yara/CAPE/Emotet.yar](data/yara/CAPE/Emotet.yar)
- [data/yara/CAPE/EmotetLoader.yar](data/yara/CAPE/EmotetLoader.yar)
- [data/yara/CAPE/Guloader.yar](data/yara/CAPE/Guloader.yar)
- [data/yara/CAPE/IcedID.yar](data/yara/CAPE/IcedID.yar)
- [data/yara/CAPE/IcedIDLoader.yar](data/yara/CAPE/IcedIDLoader.yar)
- [data/yara/CAPE/Pafish.yar](data/yara/CAPE/Pafish.yar)
- [data/yara/CAPE/PikaBot.yar](data/yara/CAPE/PikaBot.yar)
- [data/yara/CAPE/Rhadamanthys.yar](data/yara/CAPE/Rhadamanthys.yar)
- [data/yara/CAPE/UrsnifV3.yar](data/yara/CAPE/UrsnifV3.yar)

</details>



## Purpose and Scope

The Hooking System implements API interception within the `capemon` monitor DLLs (`capemon.dll` and `capemon_x64.dll`) to capture behavioral data from malware execution. This system serves as the primary telemetry source for CAPEv2, monitoring file I/O, process and thread management, registry modifications, network activity, and cryptographic operations. It integrates with `YaraHarness` for in-memory pattern matching and supplies raw data for behavioral logging.

Sources: [analyzer/windows/dll/capemon.dll:1-17](), [analyzer/windows/dll/capemon_x64.dll:1-13]()

---

## Hook Categories

The monitor implements comprehensive API hooking across multiple Windows subsystems, receiving regular updates to counter advanced evasion and unpacking techniques.

### File System Hooks
File system hooks monitor file creation, deletion, modification, and movement. Standardized tracking ensures consistency across modern Windows operating systems.
- **Core APIs**: `NtCreateFile`, `NtOpenFile`, `NtReadFile`, `NtWriteFile`.
- **Deletion Tracking**: `SetFileInformationByHandle` is hooked to generate standardized `FILE_DEL` messages [changelog.md:89-89]().
- **Metadata**: `FILE_NEW`, `FILE_DEL`, and `FILE_MOVE` messages include process identifiers (PIDs) to assist the analyzer in process mapping [changelog.md:105-105]().
- **Volume Info**: Hooks are enabled for `MapFileAndCheckSumA`, `GetVolumeInformationA`, `GetVolumeInformationW`, and `NtQueryVolumeInformationFile` to track environment discovery [changelog.md:32-32]().

Sources: [changelog.md:14-105]()

### Process and Thread Hooks
These hooks track execution flow, process creation, and injection attempts.
- **Injection & APC**: `NtCreateThreadEx`, `CreateThread`, `NtQueueApcThread`, and `NtQueueApcThreadEx` are monitored for malicious thread injection.
- **Context Manipulation**: `RtlWow64SetThreadContext` is monitored to detect WOW64 injection attempts [changelog.md:106-106]().
- **Enumeration**: Hooks on `K32EnumProcesses`, `WTSEnumerateProcessesW`, `WTSEnumerateProcessesExW`, `Thread32First`, and `Thread32Next` monitor for anti-analysis process discovery [changelog.md:31-31](), [changelog.md:106-106]().
- **Exception Handling**: Hooks on `RtlDispatchException`, `RtlRemoveVectoredExceptionHandler`, and `UnhandledExceptionFilter` monitor how malware handles faults or utilizes exceptions for anti-debug routines [changelog.md:77-77](), [changelog.md:106-106]().
- **Process Creation**: `NtCreateUserProcess` is hooked to dynamically patch command lines (e.g., bypassing `ping` delays utilized by Formbook/Xloader) [changelog.md:46-46]().
- **Process Resume**: Thread resume logic processes `RESUME:` monitor messages to trigger injection into child processes [changelog.md:93-93]().

Sources: [changelog.md:31-106]()

### Network and Crypto Hooks
Network monitoring captures socket-level and high-level protocol activity, while crypto hooks monitor data obfuscation routines.
- **Behavioral Integration**: Network details (DNS, HTTP, TCP/UDP) captured from behavioral hooks integrate into final network results to recover activity missing from PCAPs.
- **TLS Improvements**: Continuous updates to TLS capture ensure encrypted traffic visibility [changelog.md:48-48]().
- **Crypto Overhaul**: Cryptographic hooks include dedicated handlers for `SystemFunction036` (RtlGenRandom), `SystemFunction040` (RtlEncryptMemory), and `SystemFunction041` (RtlDecryptMemory) [changelog.md:31-33]().

Sources: [changelog.md:31-48]()

### Specialized & System Hooks
- **WMI**: Improved stability for Windows Management Instrumentation monitoring [changelog.md:99-99]().
- **Memory Tracking**: Hooks on `GetPhysicallyInstalledSystemMemory` and `AddTrackedRegion` monitor environment fingerprinting and dynamic code execution [changelog.md:84-84](), [changelog.md:106-106]().
- **Signature Info**: `WTGetSignatureInfo` is hooked to monitor attempts to verify file signatures [changelog.md:106-106]().
- **COM Hooks**: Interception for Component Object Model (COM) operations [changelog.md:69-69]().
- **Clipboard**: Hooks monitor clipboard access functions to detect data theft or command staging [changelog.md:31-31]().

Sources: [changelog.md:31-106]()

---

## Hook Architecture

### Hook Flow and Inter-Component Communication

Diagram: Capemon Hook Interception Flow
```mermaid
graph TD
    subgraph "Target Process (User Mode)"
        TargetAPI_NtCreateFile["NtCreateFile"] --> Trampoline_Original_Instructions["Trampoline"]
    end
    
    subgraph "capemon.dll Logic"
        Handler_New_NtCreateFile["HookHandler"] --> Logger_Bson_Output["BehavioralLogger"]
        Handler_New_NtCreateFile --> YaraHarness_Matcher["YaraHarnessMatcher"]
    end
    
    subgraph "Protection Mechanisms"
        prevent_module_unhooking["prevent_module_unhooking"]
        hook_protect["hook-protect"]
    end
    
    TargetAPI_NtCreateFile --> Handler_New_NtCreateFile
    Handler_New_NtCreateFile --> Trampoline_Original_Instructions
    
    prevent_module_unhooking -.-> TargetAPI_NtCreateFile
    hook_protect -.-> Handler_New_NtCreateFile
```
Sources: [analyzer/windows/dll/capemon.dll:1-17](), [changelog.md:109-110]()

### Hook Implementation
The system utilizes inline hooking (detours). To improve performance and stability, CAPEv2 employs a non-allocating `get_module_name()` function within the hook execution path to avoid heap overhead during critical interceptions. It also handles edge cases such as hooking very small 32-bit functions (e.g., `GetCommandLineA/W`) [changelog.md:59-59]().

Sources: [changelog.md:59-59]()

---

## YaraHarness Integration

`YaraHarness` enables the hooking system to execute YARA scans on buffers or memory regions dynamically during execution. It is frequently configured via `cape_options` metadata within YARA rules to trigger specific monitor actions.

- **Coverage**: The `coverage` action removes a DLL from the system `range` once analyzed to optimize scanning overhead [changelog.md:107-107]().
- **Payload Tagging**: YARA rules utilize `cape_type` metadata to categorize extracted payloads [data/yara/CAPE/PikaBot.yar:6-6]().
- **Rule Actions**: Custom actions are supported via YARA metadata to assist in dynamic configuration recovery and breakpoint management.

Sources: [changelog.md:107-107](), [data/yara/CAPE/PikaBot.yar:1-13]()

---

## Behavioral Logging Mechanism

The logging system transforms intercepted API calls into structured BSON data for downstream processing.

### Data Flow
1. **Interception**: Hook handlers capture registers and stack parameters.
2. **Serialization**: Intercepted data is serialized into BSON format for transmission.
3. **Transmission**: Logs are sent to the host-side result server via named pipes and socket forwarding.
4. **Processing**: Host-side processing modules parse the BSON stream to reconstruct process trees and generate behavioral metrics.

### Performance Controls
- **Dump Limiting**: Fixes to `DumpCount` increments prevent excessive memory dumping from stalling analysis [changelog.md:83-83]().
- **API Filtering**: The `include-apis` option restricts monitoring to a defined subset of APIs [changelog.md:87-87]().
- **String Filtering**: `StrTest(W)` functions filter control characters from debugger logs to maintain output cleanliness [changelog.md:108-108]().

Sources: [changelog.md:83-108]()

---

## Hook Protection and Anti-Evasion

To prevent malware from unhooking the monitor, several protection layers are enforced:

- **NTDLL Protection**: Enabled via `ntdll-unhook=1`, utilizing `prevent_module_unhooking()` triggered from the `NtReadFile` hook to restore hooks if the malware attempts to reload or patch `ntdll.dll` [changelog.md:109-109]().
- **General Hook Protection**: Enabled via `hook-protect=1` to protect hooks in modules other than `ntdll` [changelog.md:110-110]().
- **Instrumentation Callbacks**: Refined DLL filtering (including `kernelbase.dll`) is applied for syscall hooks [changelog.md:73-73]().
- **Debugger Stealth**: The system manages software breakpoints and hardware registers via actions such as `ClearThreadBreakpoint` and `ClearDebugRegister` [changelog.md:88-88]().
- **Unpacker Resilience**: Entropy-based unpacking detects shellcode within mapped images and preserves tracked regions in `FreeHandler()` [changelog.md:74-74]().
- **PPLinject V2**: Provides compatibility across modern Windows builds (Win10 22H2+, Win11 <=23H2) for Protected Process Light injection [changelog.md:96-96]().

Sources: [changelog.md:73-110]()

---

## Code Entity Mapping

### Mapping System Names to Code Entities

Diagram: Component Architecture Mapping
```mermaid
graph LR
    subgraph "Process Monitoring Binaries"
        loader_exe["loader.exe"]
        loader_x64_exe["loader_x64.exe"]
        PPLinject_exe["PPLinject.exe"]
        PPLinject64_exe["PPLinject64.exe"]
    end
    
    subgraph "Hook Logic Entities"
        capemon_dll["capemon.dll"]
        capemon_x64_dll["capemon_x64.dll"]
    end
    
    subgraph "Detection and Evasion"
        YaraHarness["YaraHarness"]
    end
    
    loader_exe -->|"Injects"| capemon_dll
    loader_x64_exe -->|"Injects"| capemon_x64_dll
    PPLinject_exe -->|"Injects PPL"| capemon_dll
    PPLinject64_exe -->|"Injects PPL"| capemon_x64_dll

    capemon_dll -->|"Calls"| YaraHarness
```
Sources: [analyzer/windows/dll/capemon.dll:1-17](), [analyzer/windows/dll/capemon_x64.dll:1-13](), [analyzer/windows/bin/loader.exe:1-21](), [analyzer/windows/bin/loader_x64.exe:1-7](), [analyzer/windows/bin/PPLinject.exe](), [analyzer/windows/bin/PPLinject64.exe]()

### Key Hook Configuration Options

| Option | Code/Context Reference | Description |
| :--- | :--- | :--- |
| `ntdll-unhook` | `ntdll-unhook=1` | Protects NTDLL from being patched by malware [changelog.md:109-109]() |
| `hook-protect` | `hook-protect=1` | General protection for all monitor hooks [changelog.md:110-110]() |
| `include-apis` | `include-apis` | Colon-separated list to filter specific monitored APIs [changelog.md:87-87]() |
| `softbpmode` | `softbpmode=1` | Enables persistent software breakpoints [changelog.md:47-47]() |

Sources: [changelog.md:47-110]()

---

# Page: Analysis Pipeline

# Analysis Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conf/default/processing.conf.default](conf/default/processing.conf.default)
- [cuckoo.py](cuckoo.py)
- [lib/cuckoo/common/logtbl.py](lib/cuckoo/common/logtbl.py)
- [lib/cuckoo/common/network_utils.py](lib/cuckoo/common/network_utils.py)
- [lib/cuckoo/common/suricata_detection.py](lib/cuckoo/common/suricata_detection.py)
- [lib/cuckoo/core/plugins.py](lib/cuckoo/core/plugins.py)
- [lib/cuckoo/core/startup.py](lib/cuckoo/core/startup.py)
- [modules/processing/behavior.py](modules/processing/behavior.py)
- [modules/processing/memory.py](modules/processing/memory.py)
- [tests/test_suricata_naming.py](tests/test_suricata_naming.py)
- [utils/process.py](utils/process.py)
- [web/analysis/templatetags/generic_tags.py](web/analysis/templatetags/generic_tags.py)
- [web/templates/analysis/behavior/_tree.html](web/templates/analysis/behavior/_tree.html)
- [web/templates/analysis/strace/_tree.html](web/templates/analysis/strace/_tree.html)

</details>



The Analysis Pipeline transforms raw artifacts from malware execution (behavioral logs, network captures, memory dumps, and dropped files) into structured intelligence reports. This pipeline executes after guest analysis completes and consists of multiple processing modules that run sequentially to extract, correlate, and enrich data.

This page provides a high-level overview of the pipeline architecture and execution flow. For detailed information on specific processing stages, refer to the child sections below:
- [Sample Processing and Demultiplexing](#5.1) — Document `demux_sample`, archive extraction (`sflock`), file type detection, office decryption, and nested files. [lib/cuckoo/common/integrations/file_extra_info.py:153-199]()
- [CAPE Processing Module](#5.2) — Detail `CAPE.py` processing: payload analysis, YARA scanning, configuration extraction pipeline, caching, and screenshot deduplication. [modules/processing/CAPE.py:86-170]()
- [Behavioral Analysis Processing](#5.3) — Explain behavioral log processing, BSON parsing, process tree reconstruction, and Summary/Enhanced events. [modules/processing/behavior.py:62-150]()
- [Memory Analysis](#5.4) — Document `procmemory.py`, PE extraction from memory, memory region parsing, and Volatility integration. [modules/processing/memory.py:88-147]()
- [Network Traffic Analysis](#5.5) — Detail PCAP processing, protocol dissection, TLS decryption (`httpreplay`), and ETW/Sysmon process-to-network attribution. [lib/cuckoo/common/network_utils.py:18-40]()

Sources: [lib/cuckoo/common/integrations/file_extra_info.py:153-199](), [modules/processing/CAPE.py:86-170](), [modules/processing/behavior.py:62-150](), [modules/processing/memory.py:88-147](), [lib/cuckoo/common/network_utils.py:18-40]()

## Pipeline Overview

The Analysis Pipeline is orchestrated by the `Processing` abstract base class [lib/cuckoo/common/abstracts.py:18-18]() and executed by the reporting and processing plugins framework [lib/cuckoo/core/plugins.py:113-115](). The main entry point for this post-analysis phase is the `process()` function located in the process utility [utils/process.py:101-190]().

### Analysis Execution Context

The processing phase is triggered once an analysis finishes. Execution is managed by `RunProcessing.run()` [utils/process.py:138-138](), which iterates through enabled modules defined in `processing.conf` [lib/cuckoo/core/plugins.py:39-39](). Results are aggregated into a shared dictionary used by subsequent stages.

### Processing Pipeline Execution Flow

Title: "Analysis Processing Flow"
```mermaid
graph TB
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        TaskFinished["Analysis_Task_Finished"] --> Orchestrator["Processing_Pipeline_Manager"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        ProcessUtil["utils.process.process()"] --> RunProcessing["lib.cuckoo.core.plugins.RunProcessing"]
        
        subgraph ProcessingModules ["Processing Modules"]
            Behavior["modules.processing.behavior.BehaviorAnalysis"]
            Memory["modules.processing.memory.VolatilityManager"]
            CAPE_Mod["modules.processing.CAPE.CAPE"]
            Network["modules.processing.network.NetworkAnalysis"]
        end
        
        RunProcessing -->|"Execute"| Behavior
        Behavior --> Memory
        Memory --> CAPE_Mod
        CAPE_Mod --> Network
    end

    Orchestrator -->|"Invokes"| ProcessUtil
    ProcessUtil -->|"Calls"| RunProcessing
```
Sources: [utils/process.py:137-158](), [lib/cuckoo/core/plugins.py:138-140](), [modules/processing/behavior.py:62-65](), [conf/default/processing.conf.default:35-41](), [conf/default/processing.conf.default:95-97]()

## Processing Module Architecture

All processing modules inherit from the `Processing` abstract base class [lib/cuckoo/common/abstracts.py:18-18]() and follow a uniform design pattern. They are dynamically loaded and registered during system startup via `load_plugins()` [lib/cuckoo/core/plugins.py:106-121]().

### Processing Class Hierarchy

Title: "Processing Class Hierarchy"
```mermaid
classDiagram
    class Processing {
        <<abstract>>
        +dict task
        +dict results
        +str analysis_path
        +dict run()*
    }
    
    class BehaviorAnalysis {
        +str key = "behavior"
        +dict run()
    }
    
    class VolatilityManager {
        +str key = "memory"
        +dict run()
    }
    
    class CAPE {
        +str key = "CAPE"
        +dict run()
    }

    class NetworkAnalysis {
        +str key = "network"
        +dict run()
    }
    
    Processing <|-- BehaviorAnalysis
    Processing <|-- VolatilityManager
    Processing <|-- CAPE
    Processing <|-- NetworkAnalysis
```
Sources: [lib/cuckoo/core/plugins.py:113-115](), [modules/processing/behavior.py:14-14](), [modules/processing/memory.py:147-166](), [modules/processing/CAPE.py:86-89](), [conf/default/processing.conf.default:35-41](), [conf/default/processing.conf.default:95-97]()

Each processing module accesses task metadata, shared result structures, and component-specific configuration options [utils/process.py:117-128](), [lib/cuckoo/core/plugins.py:39-39]().

Sources: [lib/cuckoo/common/abstracts.py:18-18](), [lib/cuckoo/core/plugins.py:106-121](), [utils/process.py:117-128]()

## Processing Stages Summary

### 5.1 Sample Processing and Demultiplexing
Raw submission packages and incoming files undergo demultiplexing and unpacking before core analysis begins. Functions like `demux_sample` and `sflock` handle archive extraction, file type identification, office document macro decryption, and recursive unpacking of nested payloads [lib/cuckoo/common/integrations/file_extra_info.py:153-199](). For details, see [Sample Processing and Demultiplexing](#5.1).

Sources: [lib/cuckoo/common/integrations/file_extra_info.py:153-199]()

### 5.2 CAPE Processing Module
The `CAPE.py` module orchestrates automated configuration extraction, payload classification via YARA scanning, and extraction caching [modules/processing/CAPE.py:86-170](). It extracts proprietary configuration data from known malware families and deduplicates extracted binaries [lib/cuckoo/common/cape_utils.py:145-205](). For details, see [CAPE Processing Module](#5.2).

Sources: [modules/processing/CAPE.py:86-170](), [lib/cuckoo/common/cape_utils.py:145-205]()

### 5.3 Behavioral Analysis Processing
Behavioral logs captured from the guest monitor are parsed from BSON binary structures (`ParseProcessLog`) [modules/processing/behavior.py:62-70](), processed for anomaly and loop detection, and translated into process trees and summary events [conf/default/processing.conf.default:38-41](). The `ParseProcessLog` class [modules/processing/behavior.py:62-108]() handles reading the BSON log, optionally using memory-mapping (`mmap`) for performance [modules/processing/behavior.py:133-136](). Process tree reconstruction is managed by the `processtree` configuration option [conf/default/processing.conf.default:39-39](), which is rendered directly in the web UI [web/templates/analysis/behavior/_tree.html:10-43](). For details, see [Behavioral Analysis Processing](#5.3).

Sources: [modules/processing/behavior.py:62-70](), [conf/default/processing.conf.default:38-41](), [modules/processing/behavior.py:62-108](), [modules/processing/behavior.py:133-136](), [conf/default/processing.conf.default:39-39](), [web/templates/analysis/behavior/_tree.html:10-43]()

### 5.4 Memory Analysis
Memory dumps captured during execution are parsed via `procmemory.py` and `VolatilityManager` to extract process memory regions, carve embedded PE files, and run Volatility plugins [modules/processing/memory.py:88-147](). The `VolatilityAPI` class [modules/processing/memory.py:88-102]() provides an interface to Volatility3, allowing plugins to be executed against memory dumps [modules/processing/memory.py:137-141](). YARA rules can also be evaluated against memory regions [modules/processing/memory.py:43-48](). For details, see [Memory Analysis](#5.4).

Sources: [modules/processing/memory.py:88-147](), [modules/processing/memory.py:88-102](), [modules/processing/memory.py:137-141](), [modules/processing/memory.py:43-48]()

### 5.5 Network Traffic Analysis
Network packet captures (`PCAP`) are dissected for protocol details, TLS master secrets (`tlslog_to_sslkeylogfile`), and matched against behavioral logs to attribute network streams to specific PIDs using ETW or Sysmon data [lib/cuckoo/common/network_utils.py:18-40](). The `NetworkAnalysis` module processes PCAP files, extracts HTTP/HTTPS requests, DNS queries, and other network telemetry. It integrates with auxiliary engines like `httpreplay` for traffic reconstruction and `Suricata` for intrusion detection. DNS and IP whitelisting are supported to filter out benign traffic [conf/default/processing.conf.default:112-118](). For details, see [Network Traffic Analysis](#5.5).

Sources: [lib/cuckoo/common/network_utils.py:18-40](), [conf/default/processing.conf.default:112-118]()

## Data Management and Persistence

After all processing modules finish, the aggregated `results` dictionary is passed to signature engines via `RunSignatures` and subsequently to reporting modules via `RunReporting` [utils/process.py:144-157](), [lib/cuckoo/core/plugins.py:18-18]().

Title: "Result Persistence Flow"
```mermaid
graph LR
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        AggregatedData["Aggregated_Results_Data"] --> PersistenceEngine["Persistence_and_Reporting_Engine"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        RunProcessing["lib.cuckoo.core.plugins.RunProcessing"] --> RunSignatures["lib.cuckoo.core.plugins.RunSignatures"]
        RunSignatures --> RunReporting["lib.cuckoo.core.plugins.RunReporting"]
        
        subgraph Reporters ["Reporters"]
            JsonDump["modules.reporting.jsondump.JsonDump"]
            MongoDB["MongoDB Reporter"]
        end
        
        RunReporting --> JsonDump
        RunReporting --> MongoDB
    end

    PersistenceEngine --> RunProcessing
```
Sources: [utils/process.py:137-161](), [lib/cuckoo/core/plugins.py:138-140](), [lib/cuckoo/core/plugins.py:18-18]()

---

# Page: Sample Processing and Demultiplexing

# Sample Processing and Demultiplexing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [installer/cape2.sh](installer/cape2.sh)
- [lib/cuckoo/common/demux.py](lib/cuckoo/common/demux.py)
- [lib/cuckoo/common/objects.py](lib/cuckoo/common/objects.py)
- [lib/cuckoo/common/trim_utils.py](lib/cuckoo/common/trim_utils.py)
- [lib/cuckoo/common/utils.py](lib/cuckoo/common/utils.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [tests/email_test.py](tests/email_test.py)
- [tests/grab_samples.py](tests/grab_samples.py)
- [tests/tcr_misc.py](tests/tcr_misc.py)
- [tests/test_behavior.py](tests/test_behavior.py)
- [tests/test_demux.py](tests/test_demux.py)
- [tests/test_icon.py](tests/test_icon.py)
- [tests/test_netlog.py](tests/test_netlog.py)
- [tests/test_objects.py](tests/test_objects.py)
- [tests/test_quarantine.py](tests/test_quarantine.py)
- [tests/test_yara.py](tests/test_yara.py)

</details>



## Purpose and Scope

This document describes the sample preprocessing and demultiplexing system that prepares submitted files for analysis. The demultiplexing system extracts nested files from archives, decrypts password-protected Office documents, validates file types and sizes, and produces a list of individual files ready for task creation.

This preprocessing occurs before task scheduling. For information about task creation and scheduling, see **3.1 Task Orchestration and Scheduling**. For details on static file analysis that occurs during processing, see **6.1 Static File Analysis**. For archive extraction during processing (as opposed to submission), see **6.3 Generic File Extractors**.

Sources: [lib/cuckoo/common/demux.py:1-369](), [lib/cuckoo/common/quarantine.py:1-20](), [lib/cuckoo/common/trim_utils.py:1-53]()

## Overview

The demultiplexing system serves as a critical gateway between sample submission and analysis execution. A single submitted file might be:

- An archive (ZIP, RAR, TAR, ISO, MSIX, etc.) containing multiple samples [lib/cuckoo/common/demux.py:44-109]()
- A password-protected Office document requiring decryption [lib/cuckoo/common/demux.py:118-124]()
- An oversized executable requiring trimming [lib/cuckoo/common/trim_utils.py:19-35]()
- An email with multiple attachments [lib/cuckoo/common/demux.py:116-116]()
- A quarantine file from an antivirus product (SEP, Trend Micro, etc.) [lib/cuckoo/common/quarantine.py:13-15]()
- A single executable ready for immediate analysis [lib/cuckoo/common/demux.py:284-292]()

The demux system handles these scenarios, producing a normalized list of file tuples that can be converted into individual analysis tasks.

Sources: [lib/cuckoo/common/demux.py:1-369](), [lib/cuckoo/common/quarantine.py:1-20](), [lib/cuckoo/common/trim_utils.py:1-53]()

## Core Entry Point

### The `demux_sample` Function

The main entry point for sample preprocessing is `demux_sample()` defined in `lib/cuckoo/common/demux.py`, which coordinates all demultiplexing operations [lib/cuckoo/common/demux.py:244-368](). It determines if a file needs extraction via `SFlock2`, decryption via `OfficeFile`, or unquarantining via `unquarantine()` [lib/cuckoo/common/demux.py:15-27]().

Title: Demux Sample Code Entity Flow
```mermaid
graph TB
    Submit["demux_sample()"]
    CheckPackage{"package specified?"}
    CheckSize{"file size > max_sample_size?"}
    Trim["trim_file()"]
    ReturnDirect["Return [(filename, platform)]"]
    Unquarantine["unquarantine()"]
    CheckMagic["File.get_type()"]
    IsOffice{"Office document with password?"}
    DemuxOffice["demux_office()"]
    IsExec{"PE32/Jar/Linux binary?"}
    CheckSizeExec["size check"]
    TrimExec["trim_file() if needed"]
    DemuxSflock["demux_sflock()"]
    ProcessChildren["_sf_children()"]
    ValidateChildren["Validate file types, sizes, platforms"]
    LimitFiles["Limit to demux_files_limit"]
    ReturnList["Return list of (file_path, platform, error_list)"]

    Submit --> CheckPackage
    CheckPackage -->|Yes| CheckSize
    CheckSize -->|Too large| Trim
    CheckSize -->|OK| ReturnDirect
    Trim --> ReturnDirect
    CheckPackage -->|No| Unquarantine
    Unquarantine --> CheckMagic
    CheckMagic --> IsOffice
    IsOffice -->|Yes| DemuxOffice
    DemuxOffice --> ReturnList
    IsOffice -->|No| IsExec
    IsExec -->|Yes| CheckSizeExec
    CheckSizeExec --> TrimExec
    TrimExec --> ReturnDirect
    IsExec -->|No| DemuxSflock
    DemuxSflock --> ProcessChildren
    ProcessChildren --> ValidateChildren
    ValidateChildren --> LimitFiles
    LimitFiles --> ReturnList
```
Sources: [lib/cuckoo/common/demux.py:244-368](), [lib/cuckoo/common/quarantine.py:13-15]()

## SFlock2 Integration

### Archive Extraction with `demux_sflock`

CAPEv2 uses `SFlock2` as its primary archive extraction engine. `SFlock2` handles numerous formats including ZIP, RAR, TAR, 7-Zip, email attachments, and specialized formats [lib/cuckoo/common/demux.py:20-31]().

Title: SFlock Demultiplexing Architecture
```mermaid
graph LR
    Input["ArchiveFilePath"]
    ExtractPass["options2passwd()"]
    Unpack1["sflock.unpack()"]
    Unpack2["sflock.unpack() no password"]
    CheckWhitelist{"package in whitelist_extensions?"}
    ReturnOriginal["Return original file"]
    CheckBlacklist{"package in blacklist_extensions?"}
    ReturnEmpty["Return empty"]
    IterateChildren["For each unpacked.children"]
    RecursiveCheck{"child has children?"}
    ProcessGrandchildren["Process child.children recursively"]
    ProcessChild["_sf_children()"]
    ValidateFile["Validate file types"]
    CreateTemp["Create temp dir"]
    WriteFile["path_write_file()"]
    ReturnList["Return filtered list"]

    Input --> ExtractPass
    ExtractPass --> Unpack1
    Unpack1 -->|UnpackException| Unpack2
    Unpack1 --> CheckWhitelist
    Unpack2 --> CheckWhitelist
    CheckWhitelist -->|Yes| ReturnOriginal
    CheckWhitelist -->|No| CheckBlacklist
    CheckBlacklist -->|Yes| ReturnEmpty
    CheckBlacklist -->|No| IterateChildren
    IterateChildren --> RecursiveCheck
    RecursiveCheck -->|Yes| ProcessGrandchildren
    RecursiveCheck -->|No| ProcessChild
    ProcessGrandchildren --> ProcessChild
    ProcessChild --> ValidateFile
    ValidateFile -->|Valid| CreateTemp
    ValidateFile -->|Invalid| IterateChildren
    CreateTemp --> WriteFile
    WriteFile --> ReturnList
```
Sources: [lib/cuckoo/common/demux.py:20-31](), [lib/cuckoo/common/demux.py:198-241]()

**Key validation constants:**

| Constant | Purpose | Example Values |
|----------|---------|----------------|
| `demux_extensions_list` | Whitelisted file extensions | `.exe`, `.dll`, `.msi`, `.msix`, `.zip`, `.js`, `.ps1`, `.one` [lib/cuckoo/common/demux.py:44-109]() |
| `whitelist_extensions` | Always return original file | `doc`, `xls`, `ppt`, `pub`, `jar` [lib/cuckoo/common/demux.py:111-111]() |
| `blacklist_extensions` | Reject immediately | `apk`, `dmg` [lib/cuckoo/common/demux.py:113-113]() |
| `VALID_TYPES` | Acceptable file magics | `PE32`, `Java Jar`, `PDF document`, Linux types [lib/cuckoo/common/demux.py:116-116]() |
| `VALID_PACKAGES` | Acceptable package types | `doc`, `xls`, `ppt`, `pdf` [lib/cuckoo/common/demux.py:117-117]() |
| `OFFICE_TYPES` | Office document magics | `Composite Document File`, `CDFV2 Encrypted`, `Microsoft OOXML` [lib/cuckoo/common/demux.py:118-124]() |

Sources: [lib/cuckoo/common/demux.py:44-124](), [lib/cuckoo/common/demux.py:198-241]()

### File Extraction Helper: `_sf_children`

Each extracted child from an archive is processed by `_sf_children()` [lib/cuckoo/common/demux.py:172-194](). This function performs:
1. Extension extraction and normalization.
2. Validation against `demux_extensions_list`, package lists, or valid types.
3. Temporary directory creation using `tempfile.mkdtemp()` under `tmppath` [lib/cuckoo/common/demux.py:35-35]().
4. File writing via `path_write_file()` [lib/cuckoo/common/path_utils.py:29-29]().

Sources: [lib/cuckoo/common/demux.py:172-194](), [lib/cuckoo/common/path_utils.py:29-29]()

## Office Document Decryption

### Password-Protected Office Files

Microsoft Office documents can be encrypted with passwords. The `demux_office()` function handles decryption using SFlock2's `OfficeFile` class [lib/cuckoo/common/demux.py:20-27]().

Title: Office Decryption Execution Flow
```mermaid
graph TD
    Input["EncryptedOfficeFile"]
    CreateTargetPath["target_path"]
    MkdirCheck{"Directory exists?"}
    Mkdir["path_mkdir()"]
    CreateOFile["OfficeFile()"]
    Decrypt["ofile.decrypt()"]
    CheckDecryption{"Decryption success?"}
    WriteDecrypted["path_write_file()"]
    AddToRetlist["retlist.append()"]
    ReturnOriginal["retlist.append(filename)"]
    ReturnList["Return retlist"]

    Input --> CreateTargetPath
    CreateTargetPath --> MkdirCheck
    MkdirCheck -->|No| Mkdir
    Mkdir --> CreateOFile
    CreateOFile --> Decrypt
    Decrypt --> CheckDecryption
    CheckDecryption -->|Success| WriteDecrypted
    CheckDecryption -->|Failure| ReturnOriginal
    WriteDecrypted --> AddToRetlist
    AddToRetlist --> ReturnList
    ReturnOriginal --> ReturnList
```
Sources: [lib/cuckoo/common/demux.py:20-27]()

**Password extraction from options:**

The `options2passwd()` helper extracts the password from the task options string using `get_options()` [lib/cuckoo/common/demux.py:240-243]().

Sources: [lib/cuckoo/common/demux.py:240-243]()

## File Size Management

### Size Validation and Trimming

CAPEv2 enforces maximum sample sizes configured in `web.conf`. When files exceed limits, the system can either reject them or trim excess data via `trim_file()` [lib/cuckoo/common/trim_utils.py:19-35]().

**Trimming strategies by file type:**

| File Type | Trimming Method | Implementation |
|-----------|----------------|----------------|
| **PE Files** | Remove overlay data beyond last section | Uses `PortableExecutable` to find overlay [lib/cuckoo/common/trim_utils.py:52-53]() |
| **OLE Documents** | Remove unused sectors at end of file | `trim_doc()` calculates last used FAT sector [lib/cuckoo/common/trim_utils.py:38-50]() |

Sources: [lib/cuckoo/common/demux.py:261-276](), [lib/cuckoo/common/trim_utils.py:1-53]()

## Configuration and Limits

### Key Configuration Options

The demux system respects configuration from `web.conf` and `cuckoo.conf` [lib/cuckoo/common/demux.py:33-43]():

| Configuration | Location | Purpose | Default |
|---------------|----------|---------|---------|
| `max_sample_size` | `web.conf: general.max_sample_size` | Maximum allowed file size in bytes | Varies |
| `demux_files_limit` | `web.conf: general.demux_files_limit` | Maximum files extracted from one archive | 10 [lib/cuckoo/common/demux.py:41-42]() |
| `enable_trim` | `web.conf: general.enable_trim` | Allow trimming oversized files | `False` |
| `tmppath` | `cuckoo.conf: cuckoo.tmppath` | Temporary directory for extracted files | `/tmp` [lib/cuckoo/common/demux.py:35-35]() |

Sources: [lib/cuckoo/common/demux.py:33-43]()

## Triage Decision Logic

### Finding Payloads with `find_payload_to_run`

When an archive contains multiple files, CAPEv2 uses heuristics in `find_payload_to_run()` [lib/cuckoo/common/demux.py:178-238]() to identify the primary executable.

1. **Ignorable Patterns**: Filters out common runtime DLLs (e.g., `msvcp*.dll`, `vcruntime*.dll`, `api-ms-win-*.dll`) [lib/cuckoo/common/demux.py:135-145]().
2. **Preference List**: Prioritizes filenames like `setup.exe`, `install.exe`, and `installer.exe` [lib/cuckoo/common/demux.py:147-152]().
3. **Extensions of Interest**: Scans for common malicious extensions including `.bat`, `.js`, `.lnk`, `.ps1`, `.vbs`, etc. [lib/cuckoo/common/demux.py:154-175]().

Sources: [lib/cuckoo/common/demux.py:135-175](), [lib/cuckoo/common/demux.py:178-238]()

## Summary

The sample processing and demultiplexing system provides essential preprocessing for malware analysis by extracting nested files, decrypting documents, and managing file sizes. This ensures the scheduler receives clean, validated samples ready for execution in appropriate VM environments.

Sources: [lib/cuckoo/common/demux.py:1-369](), [lib/cuckoo/common/trim_utils.py:1-53](), [lib/cuckoo/common/quarantine.py:1-20]()

---

# Page: CAPE Processing Module

# CAPE Processing Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/cuckoo/common/cape_utils.py](lib/cuckoo/common/cape_utils.py)
- [lib/cuckoo/common/integrations/file_extra_info.py](lib/cuckoo/common/integrations/file_extra_info.py)
- [lib/cuckoo/common/load_extra_modules.py](lib/cuckoo/common/load_extra_modules.py)
- [lib/cuckoo/core/processing_engine/prefork.py](lib/cuckoo/core/processing_engine/prefork.py)
- [lib/downloaders/__init__.py](lib/downloaders/__init__.py)
- [modules/processing/CAPE.py](modules/processing/CAPE.py)
- [modules/processing/deduplication.py](modules/processing/deduplication.py)
- [tests/_prefork_engine_subproc.py](tests/_prefork_engine_subproc.py)
- [tests/test_deduplication_qr.py](tests/test_deduplication_qr.py)
- [tests/test_prefork_engine.py](tests/test_prefork_engine.py)
- [tests/test_prefork_reaping.py](tests/test_prefork_reaping.py)
- [tests/test_shared_extractor_pool.py](tests/test_shared_extractor_pool.py)
- [web/templates/analysis/generic/_file_info.html](web/templates/analysis/generic/_file_info.html)

</details>



## Purpose and Scope

The CAPE Processing Module is the core post-analysis component responsible for transforming raw artifacts—submitted samples, dynamically extracted payloads, dropped files, and process memory dumps—into structured intelligence. It orchestrates file identification, YARA scanning, configuration extraction, malware family detection, and screenshot deduplication.

This module primarily resides in `modules/processing/CAPE.py` [modules/processing/CAPE.py:86-90]() and relies on utility functions and classes in `lib/cuckoo/common/cape_utils.py` [lib/cuckoo/common/cape_utils.py:176-178]() and `modules/processing/deduplication.py` [modules/processing/deduplication.py:125-127]().

Sources: [modules/processing/CAPE.py:86-90](), [lib/cuckoo/common/cape_utils.py:176-178](), [modules/processing/deduplication.py:125-127]()

---

## Architecture Overview

The CAPE processing module operates as a critical stage in the post-execution pipeline. It consumes files collected during dynamic analysis and enriches them with metadata, YARA matches, and extracted configurations.

### CAPE Processing Data Flow

```mermaid
graph TB
    subgraph InputSources ["Input Sources"]
        SubmittedFile["self.file_path"]
        CAPEPath["self.CAPE_path"]
        ProcdumpPath["self.pmemory_path"]
        DroppedPath["self.dropped_path"]
    end
    
    subgraph CAPEModule ["CAPE Processing Module modules/processing/CAPE.py"]
        Run["CAPE.run()"]
        ProcessFile["CAPE.process_file()"]
        
        subgraph FileAnalysis ["File Analysis Pipeline lib/cuckoo/common/objects.py"]
            FileInit["File(file_path)"]
            GetSHA256["File.sha256"]
            GetAll["File.calc_hashes()"]
            GetYara["File.get_yara()"]
        end
        
        subgraph ConfigExtraction ["Configuration Extraction lib/cuckoo/common/cape_utils.py"]
            StaticParsers["static_config_parsers()"]
            
            subgraph Parsers ["Parser Priority"]
                CAPEExtractors["cape_malware_parsers"]
                MWCPDecoders["mwcp_decoders"]
                RATDecoders["rat_decoders"]
            end
        end
        
        subgraph Enrichment ["Enrichment & Detection"]
            StaticInfo["static_file_info()"]
            AddDetections["CAPE.add_family_detections()"]
            Detect2PID["CAPE.detect2pid()"]
            IsDuplicated["is_duplicated_binary()"]
        end
        
        CacheCheck["mongo_find_one('files', sha256)"]
        MetadataProc["CAPE._metadata_processing()"]
    end
    
    subgraph Output ["Output Structure"]
        CAPEPayloads["self.results['CAPE']['payloads']"]
        CAPEConfigs["self.results['CAPE']['configs']"]
        Detections["self.results['detections']"]
        Detections2PID["self.results['detections2pid']"]
    end
    
    SubmittedFile --> Run
    CAPEPath --> Run
    ProcdumpPath --> Run
    DroppedPath --> Run
    
    Run --> ProcessFile
    ProcessFile --> FileInit
    FileInit --> GetSHA256
    GetSHA256 --> CacheCheck
    
    CacheCheck -->|"Cache Hit"| ProcessFile
    CacheCheck -->|"Cache Miss"| GetAll
    
    ProcessFile --> MetadataProc
    ProcessFile --> StaticInfo
    
    GetYara --> StaticParsers
    
    StaticParsers --> CAPEExtractors
    CAPEExtractors -->|"Not Found"| MWCPDecoders
    MWCPDecoders -->|"Not Found"| RATDecoders
    
    ProcessFile --> AddDetections
    StaticInfo --> AddDetections
    AddDetections --> Detect2PID
    ProcessFile --> IsDuplicated
    
    IsDuplicated -->|"Not Duplicate"| CAPEPayloads
```

Sources: [modules/processing/CAPE.py:86-459](), [lib/cuckoo/common/cape_utils.py:176-210](), [lib/cuckoo/common/objects.py:185-250]()

---

## Core Components and Payload Analysis

### CAPE Processing Class
The `CAPE` class inherits from the `Processing` abstract base class [modules/processing/CAPE.py:24](), [modules/processing/CAPE.py:86](). It manages the `self.results["CAPE"]` dictionary which is populated with extracted `payloads` and `configs`.

| Method | Purpose |
|--------|---------|
| `run()` | Main entry point; iterates through artifact directories like `self.dropped_path` and `self.CAPE_path` [modules/processing/CAPE.py:414-459](). |
| `process_file()` | Orchestrates analysis for a single file: hashing, YARA scanning, and configuration parsing [modules/processing/CAPE.py:170-410](). |
| `_metadata_processing()` | Parses monitor metadata strings (e.g., PIDs, paths, injection targets) provided by the analyzer [modules/processing/CAPE.py:129-168](). |
| `add_family_detections()` | Updates the global results with malware family names identified via YARA or static analysis [modules/processing/CAPE.py:91-98](). |

### Metadata and Payload Mapping
Monitor-injected payloads or dumped buffers carry structured metadata strings separated by `;?`. The `_metadata_processing` method [modules/processing/CAPE.py:129-168]() parses these codes using internal mappings (`code_mapping`, `inject_map`, `unpack_map`) [modules/processing/CAPE.py:68-83]() to determine whether a payload represents a decompressed PE image, an injected module, or shellcode targeting a specific process and PID.

Sources: [modules/processing/CAPE.py:24-168](), [modules/processing/CAPE.py:414-459]()

---

## Configuration Extraction Pipeline

Configuration extraction is triggered when YARA rules with specific metadata match a file.

### Parser Fallback Chain and Code Mapping
The function `static_config_parsers` in `lib/cuckoo/common/cape_utils.py` attempts extraction using multiple frameworks in order of priority [lib/cuckoo/common/cape_utils.py:176-192]().

### Configuration Extraction Bridge

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        ConceptParser["Malware Config Decoders"]
        ConceptCustom["Custom Overrides"]
        ConceptFallback["Parser Fallback Sequence"]
    end

    subgraph CodeEntitySpace ["Code Entity Space lib/cuckoo/common/cape_utils.py & load_extra_modules.py"]
        LoadCape["load_cape_parsers()"]
        LoadMwcp["load_mwcp_parsers()"]
        LoadMalwareConfig["load_malwareconfig_parsers()"]
        LoadCustom["cape_load_custom_decoders()"]
        StaticParserFunc["static_config_parsers()"]
        DictCape["cape_malware_parsers"]
        DictMwcp["mwcp_decoders"]
        DictRat["rat_decoders"]
    end

    ConceptParser --> StaticParserFunc
    ConceptCustom --> LoadCustom
    ConceptFallback --> StaticParserFunc

    StaticParserFunc -->|Checks| DictCape
    StaticParserFunc -->|Falls back to| DictMwcp
    StaticParserFunc -->|Falls back to| DictRat

    LoadCape --> DictCape
    LoadMwcp --> DictMwcp
    LoadMalwareConfig --> DictRat
    LoadCustom --> DictCape
```

Sources: [lib/cuckoo/common/cape_utils.py:60-66](), [lib/cuckoo/common/cape_utils.py:176-195](), [lib/cuckoo/common/load_extra_modules.py:16-115]()

---

## Caching and Deduplication Mechanisms

### File Caching
CAPE implements a MongoDB-based cache to avoid re-analyzing known files during post-processing [modules/processing/CAPE.py:196-238]().
*   **Cache Key:** SHA256 of the file.
*   **Validation:** The module checks if the `yara_hash` (representing the current YARA rule set) matches the cached entry [modules/processing/CAPE.py:214-222]().
*   **Behavior:** If hashes match, the cached `file_info` is retrieved via `mongo_find_one` [modules/processing/CAPE.py:40-41](), skipping expensive operations like static parsing or redundant YARA scans.

### Payload Deduplication
To prevent redundant entries in the Payloads tab, `is_duplicated_binary()` compares files using:
*   **SSDEEP:** Fuzzy hash comparison with a threshold (default 95) [lib/cuckoo/common/cape_utils.py:157-161]().
*   **PE Entry Point:** Matches on entry point address and the first bytes (`ep_bytes`) at that address [lib/cuckoo/common/cape_utils.py:164-173]().

### Deduplication and Caching Bridge

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        ConceptCache["MongoDB Result Caching"]
        ConceptDupe["Binary Payload Deduplication"]
        ConceptImageDupe["Screenshot Deduplication & Perceptual Hashing"]
    end

    subgraph CodeEntitySpace ["Code Entity Space CAPE.py, cape_utils.py, deduplication.py"]
        MongoFind["mongo_find_one()"]
        IsDuplicated["is_duplicated_binary()"]
        PydeepCompare["pydeep.compare()"]
        DeduplicateClass["Deduplicate.deduplicate_images()"]
        LoadImagehash["_load_imagehash()"]
    end

    ConceptCache --> MongoFind
    ConceptDupe --> IsDuplicated
    IsDuplicated --> PydeepCompare
    ConceptImageDupe --> DeduplicateClass
    DeduplicateClass --> LoadImagehash
```

Sources: [modules/processing/CAPE.py:40-41](), [modules/processing/CAPE.py:196-238](), [lib/cuckoo/common/cape_utils.py:145-173](), [modules/processing/deduplication.py:20-167]()

---

## Screenshot Deduplication and QR Analysis

The `Deduplicate` processing module handles the post-processing of screenshots taken during the analysis session to reduce redundancy and extract embedded intelligence.

### Image Hashing and Pruning
The module uses perceptual hashing via the `ImageHash` library to identify visually similar screenshots [modules/processing/deduplication.py:17-32](). The `_load_imagehash()` function [modules/processing/deduplication.py:20-32]() is used to lazily load the `imagehash` library, deferring the import of C-extensions that might spawn native threads until needed. This is crucial for compatibility with the `PreforkEngine` [tests/test_shared_extractor_pool.py:8-9]() which requires a single-threaded environment before forking.

*   **Methods:** Supports `ahash` (Average), `phash` (Perceptual), `dhash` (Difference), and wavelet-based hashes (`whash-haar`, `whash-db4`) [modules/processing/deduplication.py:183-195]().
*   **Workflow:** `deduplicate_images()` calculates hashes for all images in the `shots` directory and removes files that result in duplicate hashes [modules/processing/deduplication.py:128-161]().
*   **Reindexing:** After deletion, screenshots are renamed sequentially (e.g., `0000.png`, `0001.png`) via `reindex_screenshots()` [modules/processing/deduplication.py:62-70]().

### QR Code Detection
CAPE automatically scans screenshots for QR codes to identify potential C2 URLs or staging links [modules/processing/deduplication.py:103-113]().
*   **Engines:** It supports `zxing-cpp` (multi-barcode detection) [modules/processing/deduplication.py:72-85]() and OpenCV (`cv2.QRCodeDetector`) [modules/processing/deduplication.py:88-101]().
*   **Filtering:** Only strings containing protocol markers (`://`) are extracted to minimize false positives [modules/processing/deduplication.py:80-81](), [modules/processing/deduplication.py:96-97]().

Sources: [modules/processing/deduplication.py:1-213](), [tests/test_shared_extractor_pool.py:8-9]()

---

# Page: Behavioral Analysis Processing

# Behavioral Analysis Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conf/default/processing.conf.default](conf/default/processing.conf.default)
- [lib/cuckoo/common/compressor.py](lib/cuckoo/common/compressor.py)
- [lib/cuckoo/common/logtbl.py](lib/cuckoo/common/logtbl.py)
- [lib/cuckoo/common/netlog.py](lib/cuckoo/common/netlog.py)
- [lib/cuckoo/common/network_utils.py](lib/cuckoo/common/network_utils.py)
- [modules/processing/behavior.py](modules/processing/behavior.py)
- [modules/processing/memory.py](modules/processing/memory.py)
- [web/analysis/templatetags/generic_tags.py](web/analysis/templatetags/generic_tags.py)
- [web/templates/analysis/behavior/_tree.html](web/templates/analysis/behavior/_tree.html)
- [web/templates/analysis/strace/_tree.html](web/templates/analysis/strace/_tree.html)

</details>



## Purpose and Scope

This document describes the processing of behavioral data collected during malware analysis, including API call logs from Windows guests (`.bson`), system call traces from Linux guests (`strace`), and auxiliary execution artifacts. This stage transforms raw binary behavioral logs into structured data suitable for signature matching, process tree reconstruction, and threat detection.

For information about configuration extraction from payloads, see [CAPE Processing Module](5.2)(). For analysis of process memory dumps specifically, see [Memory Analysis](5.4)(). For network traffic analysis, see [Network Traffic Analysis](5.5)().

Sources: [modules/processing/behavior.py:62-140](), [modules/processing/memory.py:147-183]()

## Overview and Behavioral Data Flow

Behavioral analysis processing operates on data collected from guest VMs during malware execution according to configuration flags defined in `conf/default/processing.conf.default` [conf/default/processing.conf.default:35-61](). The processing pipeline follows a structured flow from raw capture to enriched intelligence.

### Behavioral Data Flow

The following diagram maps the flow from the guest monitor to the host-side processing entities, highlighting the interaction between the BSON parser and analysis modules, bridging natural language architecture concepts to concrete code entities.

**Figure 1: Behavioral Data Pipeline and Code Mapping**
```mermaid
graph TB
    subgraph NaturalLanguageSpace
        GuestMonitor["GuestMonitorAgent"] --> NetworkTransport["NetworkTransportLayer"]
        NetworkTransport --> ParserStage["BinaryLogParser"]
        ParserStage --> CompressionStage["LoopDetectionAndCompression"]
        CompressionStage --> AggregationStage["SummaryAndReportGeneration"]
    end
    
    subgraph CodeEntitySpace
        Capemon["capemon.dll"] -- "TCP/Netlog" --> ResultServer["ResultServer"]
        ResultServer --> ParseProcessLog["ParseProcessLog(modules/processing/behavior.py)"]
        ParseProcessLog --> BsonParser["BsonParser(lib/cuckoo/common/netlog.py)"]
        BsonParser --> CuckooBsonCompressor["CuckooBsonCompressor(lib/cuckoo/common/compressor.py)"]
        CuckooBsonCompressor --> BehaviorAnalysis["BehaviorAnalysis(modules/processing/behavior.py)"]
    end
    
    GuestMonitor -.-> Capemon
    ParserStage -.-> BsonParser
    CompressionStage -.-> CuckooBsonCompressor
    AggregationStage -.-> BehaviorAnalysis
```

Sources: [modules/processing/behavior.py:62-140](), [lib/cuckoo/common/netlog.py:96-127](), [lib/cuckoo/common/compressor.py:74-136]()

## Windows Behavioral Log Processing

The core of Windows behavioral analysis is the processing of `.bson` logs generated by the `capemon.dll` monitor.

### ParseProcessLog Class
The `ParseProcessLog` class [modules/processing/behavior.py:62-108]() is the primary interface for reading and interpreting individual process logs. It inherits from `list` and implements an iterator pattern to stream API calls [modules/processing/behavior.py:177-181](). It supports several performance optimization modes configured via `conf/default/processing.conf.default`:

*   **RAM Mmap**: Uses `mmap` to map the log file directly into memory for faster access when `ram_mmap = yes` [modules/processing/behavior.py:132-139](), [conf/default/processing.conf.default:60]().
*   **RAM Boost**: Caches all API calls in memory (`api_call_cache`) to avoid repeated disk I/O when `ram_boost = yes` [modules/processing/behavior.py:96-104](), [conf/default/processing.conf.default:52]().
*   **API Limit**: Enforces a maximum number of API calls per process based on the `analysis_call_limit` setting [modules/processing/behavior.py:91](), [conf/default/processing.conf.default:49]().

Sources: [modules/processing/behavior.py:62-181](), [conf/default/processing.conf.default:35-61]()

### BSON Parsing and Normalization
The `BsonParser` [lib/cuckoo/common/netlog.py:96-116]() interprets the binary stream generated by the guest. It handles:
1.  **Architecture Detection**: Distinguishes between 32-bit and 64-bit pointers for correct data alignment using `converters_32bit` and `converters_64bit` [lib/cuckoo/common/netlog.py:105-115]().
2.  **Type Conversion**: Converts raw binary values into human-readable strings or hex pointers using `TYPECONVERTERS` [lib/cuckoo/common/netlog.py:41-44]().
3.  **Flag Resolution**: Resolves numeric constants (e.g., memory protection flags or registry access masks) into descriptive names via `resolve_flags` [lib/cuckoo/common/netlog.py:134-163]().

Sources: [lib/cuckoo/common/netlog.py:41-163]()

### Log Compression and Loop Detection
To handle high-volume malware that performs repetitive actions (e.g., encryption loops or process hollowing), CAPEv2 uses `CuckooBsonCompressor` [lib/cuckoo/common/compressor.py:74-229](). This component uses an N-Gram algorithm via the `NGram` class [lib/cuckoo/common/compressor.py:19-47]() to identify and collapse repetitive API call patterns, significantly reducing report size and database overhead.

**Figure 2: Normalization and Compression Flow**
```mermaid
graph LR
    subgraph LogIngestionSpace
        RawBson["RawBsonLog"] -- "Read4Bytes" --> BsonParserReadNextMessage["BsonParser.read_next_message"]
    end
    
    subgraph NormalizationCodeSpace
        BsonParserReadNextMessage --> BsonParserDetermineUnserializers["BsonParser.determine_unserializers"]
        BsonParserDetermineUnserializers --> TypeConverters["TYPECONVERTERS"]
        TypeConverters --> BsonParserResolveFlags["BsonParser.resolve_flags"]
    end
    
    subgraph OptimizationSpace
        BsonParserResolveFlags --> CuckooBsonCompressorProcessMessage["CuckooBsonCompressor._process_message"]
        CuckooBsonCompressorProcessMessage --> NGramAnalyse["NGram.analyse"]
        NGramAnalyse --> ParseProcessLogApiCallCache["ParseProcessLog.api_call_cache"]
    end
```

Sources: [modules/processing/behavior.py:62-108](), [lib/cuckoo/common/netlog.py:96-184](), [lib/cuckoo/common/compressor.py:19-229]()

## Linux Behavioral Log Processing

Linux behavioral analysis relies on `strace` or `tracee` logs captured during execution, controlled via `conf/default/processing.conf.default` [conf/default/processing.conf.default:62-72]().

### Strace Processing
The Linux processing module parses raw strace logs:
*   **Syscall Identification**: Maps syscall names to categories using system definition maps.
*   **Process Tree**: Tracks process creation via `fork`, `vfork`, `clone`, and `execve` syscalls [conf/default/processing.conf.default:68]().
*   **FD Tracking**: Tracks file descriptor state through `open`, `dup`, and `close` syscalls when `update_file_descriptors = yes` [conf/default/processing.conf.default:71]().

Sources: [conf/default/processing.conf.default:62-72]()

## Summary Aggregation and Enhanced Events

The processing pipeline orchestrates the synthesis of raw API calls into actionable intelligence, bridging report display concepts to backend templates and helper functions.

### Process Tree Reconstruction and Code Mapping
CAPEv2 reconstructs the execution hierarchy using parent process IDs (PPIDs) and tracking process creation APIs (e.g., `CreateProcessInternalW` on Windows). The process tree is rendered in the web UI using templates like `_tree.html` [web/templates/analysis/behavior/_tree.html:4-45](). The `proctreetolist` Django template filter [web/analysis/templatetags/generic_tags.py:14-58]() flattens the recursive tree structure for display.

**Figure 3: Process Tree and Summary Processing Mapping**
```mermaid
graph TB
    subgraph NaturalLanguageConcepts
        HierarchyExtraction["ProcessHierarchyExtraction"]
        ArtifactSummary["BehavioralSummaryAggregation"]
        WebTemplateRendering["WebUITreeRendering"]
    end
    
    subgraph CodeEntities
        ParseProcessLogTree["ParseProcessLog process records"] --> ProcTreeToList["proctreetolist(web/analysis/templatetags/generic_tags.py)"]
        ProcTreeToList --> TreeTemplate["_tree.html(web/templates/analysis/behavior/_tree.html)"]
        LogTbl["LOGTBL(lib/cuckoo/common/logtbl.py)"] --> SummaryGen["Summary Generator"]
    end
    
    HierarchyExtraction -.-> ParseProcessLogTree
    ArtifactSummary -.-> LogTbl
    WebTemplateRendering -.-> TreeTemplate
```

Sources: [web/templates/analysis/behavior/_tree.html:4-45](), [web/analysis/templatetags/generic_tags.py:14-58](), [lib/cuckoo/common/logtbl.py:12-30]()

### Summary Aggregation
The summary component aggregates unique artifacts across all processes, including:
*   **Files**: Read, written, or deleted, mapped via `LOGTBL` definitions [lib/cuckoo/common/logtbl.py:15-23]().
*   **Registry**: Keys opened, modified, or deleted, mapped via `LOGTBL` definitions [lib/cuckoo/common/logtbl.py:42-53]().
*   **Mutexes**: Created or opened, mapped via `LOGTBL` definitions [lib/cuckoo/common/logtbl.py:84]().

Sources: [lib/cuckoo/common/logtbl.py:15-84]()

### Volatility Integration
If memory dumps are available, the `VolatilityManager` [modules/processing/memory.py:147-183]() can be invoked during processing to provide additional behavioral context, such as hidden processes (`psxview`) or kernel callbacks (`callbacks`). The `VolatilityAPI` class provides a wrapper for Volatility 3 plugins, using `ReturnJsonRenderer` to transform the output into a JSON-compatible format for CAPE reports [modules/processing/memory.py:62-85, 88-145]().

Sources: [modules/processing/memory.py:62-183]()

### Component Roles

| Component | Role | Reference |
|-----------|------|-----------|
| `ParseProcessLog` | Primary log iterator and cache manager | [modules/processing/behavior.py:62]() |
| `BsonParser` | Protocol decoder for monitor logs | [lib/cuckoo/common/netlog.py:96]() |
| `CuckooBsonCompressor`| Handles N-Gram based log folding/deduplication | [lib/cuckoo/common/compressor.py:74]() |
| `VolatilityAPI` | Interface for Volatility 3 memory analysis | [modules/processing/memory.py:88]() |
| `LOGTBL` | Mapping of API names to behavioral categories | [lib/cuckoo/common/logtbl.py:12]() |

Sources: [modules/processing/behavior.py:62-108](), [lib/cuckoo/common/netlog.py:96-127](), [lib/cuckoo/common/compressor.py:74-229](), [modules/processing/memory.py:62-183](), [lib/cuckoo/common/logtbl.py:12-118]()

---

# Page: Memory Analysis

# Memory Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analyzer/linux/analyzer.py](analyzer/linux/analyzer.py)
- [analyzer/linux/lib/api/process.py](analyzer/linux/lib/api/process.py)
- [analyzer/linux/lib/common/abstracts.py](analyzer/linux/lib/common/abstracts.py)
- [analyzer/linux/lib/common/constants.py](analyzer/linux/lib/common/constants.py)
- [analyzer/linux/lib/common/parse_elf.py](analyzer/linux/lib/common/parse_elf.py)
- [analyzer/linux/lib/common/zip_utils.py](analyzer/linux/lib/common/zip_utils.py)
- [analyzer/linux/lib/core/config.py](analyzer/linux/lib/core/config.py)
- [analyzer/linux/lib/core/packages.py](analyzer/linux/lib/core/packages.py)
- [analyzer/linux/modules/auxiliary/filecollector.py](analyzer/linux/modules/auxiliary/filecollector.py)
- [analyzer/linux/modules/packages/archive.py](analyzer/linux/modules/packages/archive.py)
- [analyzer/linux/modules/packages/deb.py](analyzer/linux/modules/packages/deb.py)
- [analyzer/linux/modules/packages/ps1.py](analyzer/linux/modules/packages/ps1.py)
- [analyzer/linux/modules/packages/python.py](analyzer/linux/modules/packages/python.py)
- [conf/default/processing.conf.default](conf/default/processing.conf.default)
- [lib/cuckoo/common/logtbl.py](lib/cuckoo/common/logtbl.py)
- [lib/cuckoo/common/network_utils.py](lib/cuckoo/common/network_utils.py)
- [modules/processing/behavior.py](modules/processing/behavior.py)
- [modules/processing/memory.py](modules/processing/memory.py)
- [modules/processing/procmemory.py](modules/processing/procmemory.py)
- [modules/processing/strace.py](modules/processing/strace.py)
- [tests/test_procmemory.py](tests/test_procmemory.py)
- [web/analysis/templatetags/generic_tags.py](web/analysis/templatetags/generic_tags.py)
- [web/templates/analysis/behavior/_tree.html](web/templates/analysis/behavior/_tree.html)
- [web/templates/analysis/strace/_tree.html](web/templates/analysis/strace/_tree.html)

</details>



Memory Analysis in CAPEv2 processes memory dumps captured during malware execution to extract Portable Executable (PE) files, identify malicious patterns via YARA rules, and perform deep forensic inspection of process address spaces. This module primarily operates on process memory dumps (`.dmp` files) created by the monitor DLL or the analyzer agent during execution, alongside full-system memory analysis via Volatility 3.

For behavioral log analysis that correlates with memory findings, see [Behavioral Analysis Processing](5.3) `[modules/processing/behavior.py:62-108]`. For the integration of memory-extracted payloads into the configuration extraction pipeline, see [CAPE Processing Module](5.2) `[modules/processing/procmemory.py:149-152]`.

---

## Overview and Configuration

Memory analysis occurs after dynamic execution completes. The system performs PE extraction, YARA scanning, string analysis, and memory region mapping to identify injected code, unpacked payloads, and malicious artifacts. CAPEv2 supports both per-process dumps and full-system memory analysis via Volatility 3. Configuration options are governed via `conf/default/processing.conf.default` under sections `[procmemory]` and `[memory]` `[conf/default/processing.conf.default:88-96]`.

### Code-to-System Mapping

The following diagram associates the functional components of memory analysis with their specific implementation classes and file locations, bridging natural language descriptions to actual code entities.

Volatility & Process Memory Analysis Architecture
```mermaid
graph TB
    subgraph "Memory_Dump_Sources"
        Capemon["capemon.dll"]
        Analyzer["analyzer.py"]
        ProcdumpFiles["Process_Dumps"]
    end
    
    subgraph "Processing_Logic_Code_Entities"
        ProcMem["ProcessMemory_Class"]
        VolManager["VolatilityManager_Class"]
        VolAPI["VolatilityAPI_Class"]
        ProcDumpObj["ProcDump_Class"]
    end
    
    subgraph "External_Engines"
        Vol3["Volatility_3_Framework"]
        Yara["YARA_Engine"]
    end
    
    Capemon -->|creates| ProcdumpFiles
    Analyzer -->|creates| ProcdumpFiles
    
    ProcdumpFiles --> ProcMem
    ProcMem --> ProcDumpObj
    
    ProcdumpFiles --> VolManager
    VolManager --> VolAPI
    VolAPI --> Vol3
    
    ProcDumpObj --> Yara
    ProcMem --> Yara
```

Sources: `[modules/processing/procmemory.py:27-28]`, `[modules/processing/memory.py:147-150]`, `[conf/default/processing.conf.default:88-96]`

---

## ProcessMemory Processing Module

The `ProcessMemory` class defined in `[modules/processing/procmemory.py:27]()` implements the primary workflow for per-process memory analysis. It iterates through all `.dmp` files located in the task's `pmemory_path` `[modules/processing/procmemory.py:79-80]`.

### Processing Workflow

ProcessMemory Execution Flow
```mermaid
graph TD
    Start["ProcessMemory.run()"] --> ListDumps["List_dmp_files"]
    ListDumps --> FilterEmpty["Skip_zero_size_dumps"]
    FilterEmpty --> CreateFile["Create_File_Object"]
    CreateFile --> CreateProcdump["Create_ProcDump_Parser"]
    
    CreateProcdump --> YaraMem["Get_Memory_Yara"]
    CreateProcdump --> YaraCAPE["Get_CAPE_Yara"]
    
    YaraCAPE --> MapMemblocks["get_yara_memblock()"]
    
    CreateProcdump --> ExtractPE["get_procmemory_pe()"]
    ExtractPE --> SavePE["Save_to_Disk"]
    
    ExtractPE --> CheckStrings{"strings_option?"}
    CheckStrings -->|Yes| RegexSearch["procdump.search()"]
    RegexSearch --> WriteStrings["Write_Strings_File"]
    
    WriteStrings --> AddDetections["add_family_detection()"]
    AddDetections --> NextDump{"More_Dumps?"}
    NextDump -->|Yes| FilterEmpty
    NextDump -->|No| Return["Return_Results"]
```

Sources: `[modules/processing/procmemory.py:69-148]`, `[modules/processing/procmemory.py:32-53]`

### Result Structure
The module populates the `procmemory` key in the analysis report. Each entry includes:
* `path`: Path to the original `.dmp` file `[modules/processing/procmemory.py:107]`.
* `sha256`: Hash of the memory dump `[modules/processing/procmemory.py:108]`.
* `pid`: Process ID associated with the dump `[modules/processing/procmemory.py:109]`.
* `name`: Process name retrieved from behavioral logs `[modules/processing/procmemory.py:110]`.
* `yara`: List of generic memory YARA hits `[modules/processing/procmemory.py:112]`.
* `cape_yara`: Hits from the CAPE YARA category, including `memblocks` mapping `[modules/processing/procmemory.py:113-122]`.
* `address_space`: Structured list of memory regions from `ProcDump.pretty_print()` `[modules/processing/procmemory.py:114]`.
* `extracted_pe`: List of PE files recovered from memory regions `[modules/processing/procmemory.py:144]`.

Sources: `[modules/processing/procmemory.py:106-147]`

---

## Volatility 3 Integration

CAPEv2 integrates the Volatility 3 framework via `modules/processing/memory.py` to perform advanced forensic analysis on full memory dumps when enabled in configuration `[conf/default/processing.conf.default:95-96]`.

### Volatility Manager and API
The `VolatilityManager` `[modules/processing/memory.py:147]` orchestrates the execution of multiple plugins, while `VolatilityAPI` `[modules/processing/memory.py:88]` handles the low-level interaction with the Volatility 3 library.

| Component | Role | Key Functions |
|-----------|------|---------------|
| `VolatilityAPI` | Library Wrapper | `run(plugin_class, pids)` `[modules/processing/memory.py:103-144]` |
| `ReturnJsonRenderer` | Custom Renderer | `render(grid)` transforms Volatility TreeGrid to JSON `[modules/processing/memory.py:62-86]` |
| `VolatilityManager` | Orchestrator | `run()` executes analysis plugins `[modules/processing/memory.py:166-188]` |

Sources: `[modules/processing/memory.py:62-188]`, `[conf/default/processing.conf.default:95-96]`

---

## PE Extraction and Memory Region Parsing

The `ProcDump` class is responsible for parsing the binary structure of memory dumps `[modules/processing/procmemory.py:104]`.

### Extraction Logic
The `get_procmemory_pe` method `[modules/processing/procmemory.py:32]` identifies regions marked as `PE` in the address space and reconstructs the file from contiguous data chunks `[modules/processing/procmemory.py:32-46]`.

```python
# Save PE to disk for further analysis [modules/processing/procmemory.py:45-46]()
path = os.path.join(self.pmemory_path, f"{mem_pe['pid']}_{memmap['start']}")
_ = path_write_file(path, data)

# Parse the extracted file [modules/processing/procmemory.py:48-52]()
data, pefile_object = File(path).get_all()
if pefile_object:
    self.results.setdefault("pefiles", {})
    self.results["pefiles"].setdefault(data["sha256"], pefile_object)
```

Sources: `[modules/processing/procmemory.py:32-53]`

---

## YARA Scanning and Memory Block Correlation

Memory dumps are scanned using `File.get_yara()` with categories `memory` and `CAPE` `[modules/processing/procmemory.py:112-113]`.

### Memory Block Mapping
The `get_yara_memblock` method `[modules/processing/procmemory.py:55]` correlates a YARA hit's file offset within the `.dmp` file back to the virtual memory address in the process's address space `[modules/processing/procmemory.py:55-67]`.

```python
def get_yara_memblock(self, addr_space, yaraoffset):
    lastoffset = 0
    lastmemmap = addr_space[0]
    for memmap in addr_space:
        for chunk in memmap["chunks"]:
            offset = chunk["offset"]
            if offset > yaraoffset > lastoffset:
                if int(memmap["start"], 16) < int(chunk["start"], 16) < int(memmap["end"], 16):
                    return memmap["start"]
                else:
                    return lastmemmap["start"]
            lastoffset = offset
        lastmemmap = memmap
```

Sources: `[modules/processing/procmemory.py:55-67]`, `[modules/processing/procmemory.py:117-123]`

---

## String Extraction and Performance Optimization

If enabled via configuration (`strings` option in `[procmemory]`), `ProcessMemory` performs regex-based string extraction `[modules/processing/procmemory.py:75]`, `[conf/default/processing.conf.default:88-90]`.

* **Patterns**: Uses `apat` for ASCII and `upat` for Unicode (UTF-16LE) `[modules/processing/procmemory.py:130-134]`.
* **Optimization**: If `re2` is installed (`HAVE_RE2`), it is used to avoid recursion depth issues and improve performance `[modules/processing/procmemory.py:19-24]`.
* **Output**: Extracted strings are written to `{dump_path}.strings` and referenced in the report via `strings_path` `[modules/processing/procmemory.py:143-145]`.
* **Behavioral Log Boosting**: For processing large behavioral logs during memory analysis, `ParseProcessLog` `[modules/processing/behavior.py:62]` supports `ram_mmap` `[modules/processing/behavior.py:89]` and `ram_boost` `[modules/processing/behavior.py:96]` to accelerate parsing via memory-mapping and line caching `[modules/processing/behavior.py:62-108]`.

Sources: `[modules/processing/procmemory.py:75-146]`, `[modules/processing/behavior.py:62-108]`, `[conf/default/processing.conf.default:88-90]`

---

## Detection and UI Integration

Memory analysis results are integrated into the broader CAPEv2 detection pipeline.

### Family Detection
The module attempts to extract a `cape_name` from the YARA hits and adds a family detection to the global results if YARA detections are enabled `[modules/processing/procmemory.py:149-152]`, `[conf/default/processing.conf.default:78-82]`.

### UI Presentation
Memory artifacts and process trees are rendered in the web interface. The process tree reconstruction utilizes `proctreetolist` in `web/analysis/templatetags/generic_tags.py` to handle parent-child relationships and COM-activation metadata `[web/analysis/templatetags/generic_tags.py:11-58]`. Templates like `web/templates/analysis/behavior/_tree.html` then display this structure `[web/templates/analysis/behavior/_tree.html:4-45]`.

Sources: `[modules/processing/procmemory.py:149-152]`, `[web/analysis/templatetags/generic_tags.py:11-58]`, `[web/templates/analysis/behavior/_tree.html:4-45]`, `[conf/default/processing.conf.default:78-82]`

---

# Page: Network Traffic Analysis

# Network Traffic Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analyzer/windows/modules/auxiliary/network_etw.py](analyzer/windows/modules/auxiliary/network_etw.py)
- [lib/cuckoo/common/suri_specs.py](lib/cuckoo/common/suri_specs.py)
- [lib/cuckoo/common/suricatasc.py](lib/cuckoo/common/suricatasc.py)
- [modules/processing/decryptpcap.py](modules/processing/decryptpcap.py)
- [modules/processing/network.py](modules/processing/network.py)
- [modules/processing/network_etw.py](modules/processing/network_etw.py)
- [modules/processing/suricata.py](modules/processing/suricata.py)
- [tests/test_network_capture_integration.py](tests/test_network_capture_integration.py)
- [tests/test_network_passlist.py](tests/test_network_passlist.py)
- [tests/test_suricata_passlist.py](tests/test_suricata_passlist.py)
- [tests/test_suricatasc_recv.py](tests/test_suricatasc_recv.py)
- [web/templates/analysis/etw/_amsi.html](web/templates/analysis/etw/_amsi.html)
- [web/templates/analysis/etw/_dns.html](web/templates/analysis/etw/_dns.html)
- [web/templates/analysis/etw/_network.html](web/templates/analysis/etw/_network.html)
- [web/templates/analysis/etw/_threatintel.html](web/templates/analysis/etw/_threatintel.html)
- [web/templates/analysis/etw/_wmi.html](web/templates/analysis/etw/_wmi.html)
- [web/templates/analysis/etw/index.html](web/templates/analysis/etw/index.html)
- [web/templates/analysis/network/_http.html](web/templates/analysis/network/_http.html)
- [web/templates/analysis/network/_icmp.html](web/templates/analysis/network/_icmp.html)
- [web/templates/analysis/network/_irc.html](web/templates/analysis/network/_irc.html)
- [web/templates/analysis/network/_smtp.html](web/templates/analysis/network/_smtp.html)
- [web/templates/analysis/network/_suricata_files.html](web/templates/analysis/network/_suricata_files.html)
- [web/templates/analysis/network/_suricata_http.html](web/templates/analysis/network/_suricata_http.html)
- [web/templates/analysis/network/_tcp.html](web/templates/analysis/network/_tcp.html)
- [web/templates/analysis/network/_udp.html](web/templates/analysis/network/_udp.html)

</details>



## Purpose and Scope

This document details CAPEv2's network traffic analysis system, which processes PCAP files captured during malware execution to extract network indicators, protocol-level communications, and behavioral patterns. The system provides packet-level dissection using `dpkt` [modules/processing/network.py:63-67](), advanced protocol reconstruction and TLS decryption using `httpreplay` [modules/processing/network.py:70-81](), a robust process-to-network attribution engine using ETW, Sysmon, and Sigma signals [modules/processing/network_etw.py:1-21](), and Suricata IDS integration with robust socket management [modules/processing/suricata.py:50-51](), [lib/cuckoo/common/suricatasc.py:27-32]().

For behavioral analysis of processes and API calls, see [Behavioral Analysis Processing](5.3). For Suricata IDS integration details, see [Suricata Processing Module](#suricata-ids-integration).

Sources: [modules/processing/network.py:1-91](), [modules/processing/decryptpcap.py:1-44](), [modules/processing/network_etw.py:1-21]()

---

## Network Processing Architecture

The network processing system operates through multiple parallel parsers: `Pcap` for standard packet dissection [modules/processing/network.py:192-199](), `Pcap2` for protocol reconstruction with TLS decryption support, and `DecryptPcap` for specialized handling of decrypted PCAP sources [modules/processing/network.py:43-44]().

### Network Analysis Processing and Attribution Pipeline

The following diagram bridges natural language concepts to concrete code classes and files within the network analysis pipeline.

Title: Network Analysis Processing and Attribution Pipeline

```mermaid
graph TD
    subgraph "Input_Sources"
        A["PCAPDump"] -- "dump.pcap" --> B["NetworkAnalysis"]
        C["TLSKeylog"] -- "tlsdump/tlsdump.log" --> B
        D["BehaviorLogs"] -- "logs/*.bson" --> F["AttributionIndex"]
        E["ETWLogs"] -- "aux/network_etw.json" --> F
        G["SysmonEvtx"] -- "evtx.zip" --> F
        H["SigmaDetections"] --> F
    end

    subgraph "Processing_Modules"
        B --> I["Pcap"]
        B --> J["Pcap2"]
        B --> K["DecryptPcap"]
    end

    subgraph "Protocol_Dissection_And_Enrichment"
        I --> L["_tcp_dissect"]
        I --> M["_udp_dissect"]
        I --> N["_icmp_dissect"]
        J --> O["httpreplay.cut"]
        M --> Q["_add_dns"]
        Q --> R["resolve"]
        R --> S["get_maxminddb_client"]
    end

    subgraph "Attribution_Engine"
        F --> U["AttributionIndex"]
        E --> V["Network_ETW"]
        V --> U
        G --> U
        D --> U
        H --> U
    end

    U --> W["ProcessToNetworkMapping"]
    W --> X["EnrichedNetworkResults"]
    X --> Y["AnalysisReport"]

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style Y fill:#bbf,stroke:#333,stroke-width:2px
```

Sources: [modules/processing/network.py:185-911](), [modules/processing/network_etw.py:139-167](), [analyzer/windows/modules/auxiliary/network_etw.py:135-143]()

---

## Core Processing Classes

### NetworkAnalysis Class

The `NetworkAnalysis` class defined in `modules/processing/network.py` orchestrates all network analysis operations.

| Property | Description |
|----------|-------------|
| **order** | `2` - runs after behavior analysis but before signatures [modules/processing/network.py:1-35]() |
| **key** | `"network"` - results stored under this key [modules/processing/network.py:1-35]() |

**Primary workflow**:
1. Load JA3 fingerprints from configuration and data paths [modules/processing/network.py:1376-1379]().
2. Parse PCAP with the `Pcap` class [modules/processing/network.py:1396-1402]().
3. If `httpreplay` is available, parse streams with the `Pcap2` class [modules/processing/network.py:70-81](), [modules/processing/network.py:1418-1428]().
4. Map network connections to processes using `AttributionIndex` which consolidates signals from ETW, Sysmon, and Behavior logs [modules/processing/network_etw.py:139-153]().

Sources: [modules/processing/network.py:1-35](), [modules/processing/network_etw.py:139-167]()

---

## PCAP Processing with dpkt and httpreplay

### Pcap Class

The `Pcap` class [modules/processing/network.py:192-199]() provides comprehensive PCAP analysis using the `dpkt` library for packet dissection [modules/processing/network.py:63-67]().

#### Initialization and Data Structures
- `self.tcp_connections`: List of all TCP packets [modules/processing/network.py:185-220]().
- `self.udp_connections`: List of all UDP packets [modules/processing/network.py:185-220]().
- `self.http_requests`: `OrderedDict` of HTTP requests [modules/processing/network.py:185-220]().
- `self.dns_requests`: `OrderedDict` of DNS requests [modules/processing/network.py:185-220]().

#### Main Processing Loop
The packet parsing execution routine processes each packet in the PCAP file [modules/processing/network.py:722-735]():
1. **Format Detection**: Supports both standard PCAP and PCAPNG [modules/processing/network.py:727-735]().
2. **IP Layer Extraction**: Handles different link layers (Ethernet, Loopback, SLL) [modules/processing/network.py:755-768]().
3. **Protocol Dissection**:
   - **TCP**: Dispatched via `_tcp_dissect` [modules/processing/network.py:794-810]().
   - **UDP**: Dispatched via `_udp_dissect` [modules/processing/network.py:821-830]().
   - **ICMP**: Dispatched via `_icmp_dissect` [modules/processing/network.py:833-845]().

### Pcap2 Class and TLS Decryption

The `Pcap2` class leverages `httpreplay` for advanced protocol reconstruction, including HTTP, HTTPS (with TLS keylog decryption), SMTP, and IRC [modules/processing/network.py:70-81](), [modules/processing/network.py:1418-1428](). It utilizes `httpreplay.cut.cut_pcap_with_tls_keylog` to decrypt and reconstruct streams [modules/processing/network.py:72-73]().

Sources: [modules/processing/network.py:63-81](), [modules/processing/network.py:192-220](), [modules/processing/network.py:722-845]()

---

## Process-to-Network Attribution System

CAPEv2 utilizes a process-to-network attribution system to map network flows to specific process images and PIDs [modules/processing/network_etw.py:1-21]().

### Attribution Indexing

The `AttributionIndex` class [modules/processing/network_etw.py:139-153]() serves as a centralized store for all process-to-network signals:
1. **Sysmon EID 3** (NetworkConnect) — from `evtx.zip` [modules/processing/network_etw.py:9]().
2. **Kernel-Network ETW** (`aux/network_etw.json`) — periodic kernel-level uploads [modules/processing/network_etw.py:10]().
3. **Sigma EID 3** matched_events — tertiary network connections [modules/processing/network_etw.py:11]().
4. **DNS-Client ETW** (`aux/dns_etw.json`) — process-specific DNS queries [modules/processing/network_etw.py:12]().
5. **Sysmon EID 22** (DnsQuery) — captures early DNS queries [modules/processing/network_etw.py:15]().
6. **Sigma EID 22** matched_events [modules/processing/network_etw.py:16]().
7. **Resolution data** — mapping hostnames to IPs (`suricata.dns`, `network.dns`, `network.hosts`) [modules/processing/network_etw.py:17]().
8. **Sysmon EID 1** (ProcessCreate) — PID to image path mapping [modules/processing/network_etw.py:19]().

### Network ETW Auxiliary Module

Inside the guest VM, the `Network_ETW` auxiliary module [analyzer/windows/modules/auxiliary/network_etw.py:135-143]() captures TCP/UDP connection events using the `Microsoft-Windows-Kernel-Network` provider (`{7DD42A49-5329-4832-8DFD-43D979153A88}`) [analyzer/windows/modules/auxiliary/network_etw.py:24](). It filters noisy traffic via `_should_filter()` [analyzer/windows/modules/auxiliary/network_etw.py:74-98]() and writes NDJSON records to `aux/network_etw.json` via `write_to_log()` [analyzer/windows/modules/auxiliary/network_etw.py:109-132](), uploading them periodically [analyzer/windows/modules/auxiliary/network_etw.py:198-200]().

Sources: [modules/processing/network_etw.py:1-167](), [analyzer/windows/modules/auxiliary/network_etw.py:24-143]()

---

## Protocol Dissectors

### HTTP Protocol Analysis
HTTP traffic is parsed in `_check_http()` and `_add_http()` [modules/processing/network.py:556-631](), unpacking `dpkt.http.Request` objects for headers, URIs, and methods. `Pcap2` handles robust HTTP/HTTPS extraction.

### DNS Protocol Analysis
DNS messages are parsed in `_add_dns()` [modules/processing/network.py:428-540]() handling `A`, `AAAA`, `CNAME`, and `TXT` record types using `dpkt.dns` constants. Passlists are pre-compiled to avoid performance degradation [modules/processing/network.py:117-136]().

### SMTP and IRC Protocol Analysis
SMTP and IRC streams are parsed via `_process_smtp()` [modules/processing/network.py:633-660]() and `_add_irc()` [modules/processing/network.py:662-720]() or reconstructed via `Pcap2`.

Sources: [modules/processing/network.py:117-136](), [modules/processing/network.py:428-720]()

---

## Suricata IDS Integration

The `Suricata` processing module [modules/processing/suricata.py:50-51]() analyzes PCAP files for alerts and extracts files. It communicates with the Suricata daemon via the Unix socket client `SuricataSC` [lib/cuckoo/common/suricatasc.py:86-87](), implementing bounded command timeouts (`COMMAND_TIMEOUT = 30`) [lib/cuckoo/common/suricatasc.py:32]() and robust EOF handling in `json_recv()` [lib/cuckoo/common/suricatasc.py:119-137](). It compiles passlists per run without mutating global structures [modules/processing/suricata.py:72-96]().

### Suricata Communication Flow

Title: Suricata Socket Communication Sequence

```mermaid
sequenceDiagram
    participant S as "Suricata"
    participant SC as "SuricataSC"
    participant D as "SuricataDaemon"

    S->>SC: "connect()"
    SC->>D: "socket.connect()"
    SC->>D: "send_version()"
    D-->>SC: "json_recv()"
    SC->>D: "send_command(\"command-list\")"
    D-->>SC: "json_recv()"
    S->>SC: "send_command(\"pcap-file\")"
    SC->>D: "socket.send()"
    D-->>SC: "json_recv()"
    SC-->>S: "return_status"
```

Sources: [modules/processing/suricata.py:50-125](), [lib/cuckoo/common/suricatasc.py:86-160](), [tests/test_suricatasc_recv.py:1-57]()

---

## Web Interface Display

Network analysis results are presented in the Django web interface via dedicated templates:
- **Hosts**: Displays direct IP connections, MaxMind GeoIP country, ASNs, and process attribution badges [web/templates/analysis/network/_hosts.html:1-77]().
- **DNS Requests**: Shows queries, answers, post-analysis lookups, and process mappings.
- **Suricata Files**: Lists alerts, YARA matches, ClamAV hits, and extracted file hashes [web/templates/analysis/network/_suricata_files.html:1-139]().
- **TCP/UDP Streams**: Interactive stream viewer querying `/analysis/{{id}}/pcapstream/` for hex dumps and flow sequences [web/templates/analysis/network/_tcp.html:1-94](), [web/templates/analysis/network/_udp.html:1-51]().
- **HTTP**: Displays URIs, headers, and request/response payloads [web/templates/analysis/network/_http.html:1-95]().

Sources: [web/templates/analysis/network/_hosts.html:1-77](), [web/templates/analysis/network/_http.html:1-95](), [web/templates/analysis/network/_suricata_files.html:1-139](), [web/templates/analysis/network/_tcp.html:1-94](), [web/templates/analysis/network/_udp.html:1-51]()

---

# Page: File Analysis and Integrations

# File Analysis and Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/cuckoo/common/cape_utils.py](lib/cuckoo/common/cape_utils.py)
- [lib/cuckoo/common/integrations/file_extra_info.py](lib/cuckoo/common/integrations/file_extra_info.py)
- [lib/cuckoo/common/load_extra_modules.py](lib/cuckoo/common/load_extra_modules.py)
- [lib/downloaders/__init__.py](lib/downloaders/__init__.py)
- [modules/processing/CAPE.py](modules/processing/CAPE.py)
- [web/templates/analysis/generic/_file_info.html](web/templates/analysis/generic/_file_info.html)

</details>



This page provides a high-level overview of how CAPEv2 performs static file analysis on submitted files, dropped artifacts, memory dumps, and payloads, as well as how it integrates with external tools and parsers to extract configurations, metadata, and capabilities.

This is a parent page. Detailed documentation is available on the child pages linked below. For behavioral analysis, see [Behavioral Analysis Processing](#5.3). For unpacking submitted archives prior to task creation, see [Sample Processing and Demultiplexing](#5.1).

---

## Overview

All static file analysis in CAPEv2 is orchestrated through the central function `static_file_info()` [lib/cuckoo/common/integrations/file_extra_info.py:153-163](). This function inspects files based on their type, package, or extension, dispatches them to format-specific parsers, invokes external tool integrations, and executes concurrent generic file extractors.

Title: High-Level Static Analysis Pipeline
```mermaid
flowchart TD
    FileObj["File(file_path)"] --> SFI["static_file_info()\nlib/cuckoo/common/integrations/file_extra_info.py"]
    SFI --> Parsers["PortableExecutable / Office / PDF / LnkShortcut"]
    SFI --> ExtTools["TrID / DIE / ClamAV / vt_lookup"]
    SFI --> GFE["generic_file_extractors()\npebble.ProcessPool"]
    Parsers --> Result["results / DataDictionary"]
    ExtTools --> Result
    GFE --> Result
```
Sources: [lib/cuckoo/common/integrations/file_extra_info.py:153-163]()

---

## 6.1 Static File Analysis

Static file analysis handles parsing structure headers without executing code. CAPEv2 implements a robust `File` class and specialized parsers for various file formats including Portable Executables (PE), Microsoft Office documents, PDFs, LNK shortcuts, Java archives, Windows Script Files (WSF), and MSI installers. The `static_file_info` function [lib/cuckoo/common/integrations/file_extra_info.py:153]() is the entry point for this process, populating a `data_dictionary` with extracted information.

For detailed information on format-specific parsers and the `File` class, see [Static File Analysis](#6.1).

Sources: [lib/cuckoo/common/integrations/file_extra_info.py:31-34](), [lib/cuckoo/common/integrations/file_extra_info.py:153]()

---

## 6.2 Configuration Extraction

When specific YARA rules match a file, CAPEv2 triggers its configuration extraction framework via `static_config_parsers()` [lib/cuckoo/common/cape_utils.py:176-195](). This system coordinates native CAPE extractors (`cape_malware_parsers`), DC3-MWCP integration (`mwcp_decoders`), and Malwareconfigs/RATDecoders (`rat_decoders`) through a fallback chain to extract Command and Control (C2) servers, encryption keys, and malware settings. The `load_cape_parsers`, `load_malwareconfig_parsers`, and `load_mwcp_parsers` functions [lib/cuckoo/common/cape_utils.py:26]() are responsible for loading these parsers.

Title: Configuration Extraction Flow
```mermaid
graph TD
    A[YARA Match] --> B{static_config_parsers\nlib/cuckoo/common/cape_utils.py};
    B --> C{HAVE_CAPE_EXTRACTORS?};
    C -- Yes --> D[cape_malware_parsers];
    C -- No --> E{HAS_MWCP?};
    E -- Yes --> F[mwcp_decoders];
    E -- No --> G{HAS_MALWARECONFIGS?};
    G -- Yes --> H[rat_decoders];
    D --> I[Extract Config];
    F --> I;
    H --> I;
    I --> J[Return cape_config];
```
Sources: [lib/cuckoo/common/cape_utils.py:26](), [lib/cuckoo/common/cape_utils.py:32-34](), [lib/cuckoo/common/cape_utils.py:60-66](), [lib/cuckoo/common/cape_utils.py:92-104](), [lib/cuckoo/common/cape_utils.py:176-195]()

---

## 6.3 Generic File Extractors

Generic file extractors (`file_extra_info_load_modules` [lib/cuckoo/common/load_extra_modules.py:146]()) run concurrently using a `pebble.ProcessPool` [lib/cuckoo/common/integrations/file_extra_info.py:15]() to unpack self-extracting archives, installers, and encoded scripts (such as UPX, Inno Setup, RarSFX, 7zip, VBE, and Batch deobfuscators). The `extractor_ctx` context manager manages temporary directories for extracted files, and `collect_extracted_filenames` gathers the results. Extracted payloads are recursively processed back through the analysis pipeline.

For detailed information on concurrent extraction workflows, see [Generic File Extractors](#6.3).

Sources: [lib/cuckoo/common/integrations/file_extra_info.py:15](), [lib/cuckoo/common/load_extra_modules.py:146]()

---

## 6.4 External Tool Integrations

CAPEv2 integrates with numerous external tools and threat intelligence providers to enrich file metadata and classification. These include TrID, Detect It Easy (DIE), ClamAV, VirusTotal (`vt_lookup` [lib/cuckoo/common/integrations/file_extra_info.py:144]()), FLOSS (`Floss` [lib/cuckoo/common/integrations/file_extra_info.py:81]()), ReversingLabs, MCRIT, and ThreatFox/Malpedia providers, executed either statically or on-demand. The `Downloaders` class [lib/downloaders/__init__.py:15]() also manages downloading samples from various services.

For detailed documentation on external tool providers and configuration options, see [External Tool Integrations](#6.4).

Sources: [lib/cuckoo/common/integrations/file_extra_info.py:81](), [lib/cuckoo/common/integrations/file_extra_info.py:127-146](), [lib/downloaders/__init__.py:15]()

---

## 6.5 YARA Integration

YARA rules are compiled and cached centrally. Rules are organized into categories, enabling fast family detection (`cape_name_from_yara` [modules/processing/CAPE.py:25]()), packer identification, and payload categorization. CAPEv2 also supports modern YARA-X scanning engines alongside standard YARA.

For detailed rule organization, compilation caching, and matching logic, see [YARA Integration](#6.5).

Sources: [modules/processing/CAPE.py:25]()

---

## 6.6 FLARE CAPA Integration

Integration with Mandiant's FLARE CAPA (`flare_capa_details` [lib/cuckoo/common/integrations/file_extra_info.py:77]()) provides automated capability detection, mapping binary behaviors to MITRE ATT&CK and Malware Behavior Catalog (MBC) classifications. This integration is enabled based on `integration_conf.flare_capa.enabled` and `integration_conf.flare_capa.on_demand` settings [lib/cuckoo/common/integrations/file_extra_info.py:76]().

For detailed information on capability backends and framework mapping, see [FLARE CAPA Integration](#6.6).

Sources: [lib/cuckoo/common/integrations/file_extra_info.py:74-78](), [lib/cuckoo/common/integrations/file_extra_info.py:189-192]()

---

# Page: Static File Analysis

# Static File Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/cuckoo/common/integrations/parse_dotnet.py](lib/cuckoo/common/integrations/parse_dotnet.py)
- [lib/cuckoo/common/integrations/parse_encoded_script.py](lib/cuckoo/common/integrations/parse_encoded_script.py)
- [lib/cuckoo/common/integrations/parse_java.py](lib/cuckoo/common/integrations/parse_java.py)
- [lib/cuckoo/common/integrations/parse_lnk.py](lib/cuckoo/common/integrations/parse_lnk.py)
- [lib/cuckoo/common/integrations/parse_office.py](lib/cuckoo/common/integrations/parse_office.py)
- [lib/cuckoo/common/integrations/parse_pdf.py](lib/cuckoo/common/integrations/parse_pdf.py)
- [lib/cuckoo/common/integrations/parse_pe.py](lib/cuckoo/common/integrations/parse_pe.py)
- [lib/cuckoo/common/integrations/parse_wsf.py](lib/cuckoo/common/integrations/parse_wsf.py)
- [lib/cuckoo/common/integrations/pdfminer.py](lib/cuckoo/common/integrations/pdfminer.py)
- [lib/cuckoo/common/integrations/vbe_decoder.py](lib/cuckoo/common/integrations/vbe_decoder.py)
- [lib/cuckoo/common/objects.py](lib/cuckoo/common/objects.py)
- [tests/email_test.py](tests/email_test.py)
- [tests/grab_samples.py](tests/grab_samples.py)
- [tests/tcr_misc.py](tests/tcr_misc.py)
- [tests/test_behavior.py](tests/test_behavior.py)
- [tests/test_demux.py](tests/test_demux.py)
- [tests/test_icon.py](tests/test_icon.py)
- [tests/test_netlog.py](tests/test_netlog.py)
- [tests/test_objects.py](tests/test_objects.py)
- [tests/test_quarantine.py](tests/test_quarantine.py)
- [tests/test_yara.py](tests/test_yara.py)
- [uwsgi/cape.conf](uwsgi/cape.conf)
- [uwsgi/cape.ini](uwsgi/cape.ini)
- [uwsgi/capedist.ini](uwsgi/capedist.ini)
- [web/templates/admin/captcha_login.html](web/templates/admin/captcha_login.html)
- [web/templates/analysis/generic/_lnk.html](web/templates/analysis/generic/_lnk.html)
- [web/web/allauth_forms.py](web/web/allauth_forms.py)

</details>



Static file analysis extracts metadata, structure, and characteristics from files without executing them. This includes hash calculation, file type detection, parsing file formats (PE, Office, PDF, LNK, .NET, etc.), YARA scanning, and running external identification tools like ClamAV, TrID, and Detect It Easy.

For configuration extraction from malware payloads, see [6.2 Configuration Extraction](). For file unpacking and extraction, see [6.3 Generic File Extractors](). For YARA rule scanning, see [6.5 YARA Integration](). For capability detection, see [6.6 FLARE CAPA Integration]().

Sources: [lib/cuckoo/common/integrations/parse_pe.py:1-85]()

## File Object Architecture

The `File` class encapsulates file metadata, hash computation, type detection, and YARA scanning.

### File Class Structure

The following diagram maps the `File` class architecture to its internal logic for hash calculation and type detection, bridging natural language concepts to concrete code entities.

**File Object Logic Flow**
```mermaid
graph TB
    subgraph "File_Class_Space"
        FileInit["File.__init__()<br/>lib/cuckoo/common/objects.py:193"]
        
        subgraph "Hash_Calculation"
            CalcHashes["calc_hashes()"]
            GetMD5["get_md5()"]
            GetSHA256["get_sha256()"]
            GetSHA512["get_sha512()"]
            GetSSDeep["get_ssdeep()"]
            GetTLSH["get_tlsh()"]
        end
        
        subgraph "Type_Detection"
            GetType["get_type()"]
            GetContentType["get_content_type()"]
            IsPEImage["IsPEImage()<br/>lib/cuckoo/common/integrations/parse_pe.py:86"]
            PEFile["pefile.PE<br/>lib/cuckoo/common/integrations/parse_pe.py:159"]
        end
        
        subgraph "YARA_Scanning"
            InitYara["init_yara()<br/>class method"]
            GetYara["get_yara(category)<br/>tests/test_yara.py:73"]
            YaraRules["yara_rules dict<br/>class variable"]
        end
        
        GetAll["get_all()<br/>tests/test_objects.py:95"]
    end
    
    FileInit --> CalcHashes
    CalcHashes --> GetMD5
    CalcHashes --> GetSHA256
    CalcHashes --> GetSHA512
    CalcHashes --> GetSSDeep
    CalcHashes --> GetTLSH
    
    FileInit --> GetType
    GetType --> GetContentType
    GetType --> IsPEImage
    IsPEImage --> PEFile
    
    InitYara --> YaraRules
    GetYara --> YaraRules
    
    GetAll --> CalcHashes
    GetAll --> GetType
    GetAll --> GetYara
```
Sources: [lib/cuckoo/common/objects.py:193-212](), [lib/cuckoo/common/integrations/parse_pe.py:86-162](), [tests/test_yara.py:71-75]()

The `File` class uses lazy evaluation: hashes are computed only when first accessed via `get_md5()`, `get_sha256()`, etc. [lib/cuckoo/common/objects.py:193-212]()

Sources: [lib/cuckoo/common/objects.py:193-212]()

### Hash Calculation Implementation

| Hash Type | Method | Library | Notes |
|-----------|--------|---------|-------|
| CRC32 | `get_crc32()` | `binascii` | 32-bit checksum |
| MD5 | `get_md5()` | `hashlib` | Legacy file hash |
| SHA1 | `get_sha1()` | `hashlib` | Legacy file hash |
| SHA256 | `get_sha256()` | `hashlib` | Primary identifier |
| SHA512 | `get_sha512()` | `hashlib` | Extended hash |
| SSDEEP | `get_ssdeep()` | `pydeep` | Fuzzy hash for similarity |
| TLSH | `get_tlsh()` | `tlsh` | Trend Micro locality-sensitive hash |

Sources: [lib/cuckoo/common/objects.py:5-68]()

## Static Analysis Entry Point

The static analysis functions process submitted files, dropped files, and payloads through specialized parsers.

### static_file_info Workflow

**Static Analysis Pipeline Execution**
```mermaid
graph TB
    subgraph "Execution_Pipeline"
        Start["static_file_info()"]
        
        CheckPE{"IsPEImage()<br/>lib/cuckoo/common/integrations/parse_pe.py:86"}
        ParsePE["PortableExecutable.run()<br/>lib/cuckoo/common/integrations/parse_pe.py:147"]
        
        CheckOffice{"Office Document?<br/>lib/cuckoo/common/integrations/parse_office.py"}
        ParseOffice["Office.run()<br/>lib/cuckoo/common/integrations/parse_office.py:106"]
        
        CheckPDF{"PDF Document?<br/>lib/cuckoo/common/integrations/parse_pdf.py"}
        ParsePDF["PDF.run()"]
        
        CheckDotNet{".NET Assembly?<br/>lib/cuckoo/common/integrations/parse_dotnet.py"}
        ParseDotNet["DotNETExecutable.run()<br/>lib/cuckoo/common/integrations/parse_dotnet.py:134"]
        
        CheckLNK{"LNK Shortcut?<br/>lib/cuckoo/common/integrations/parse_lnk.py"}
        ParseLNK["LnkShortcut.run()<br/>lib/cuckoo/common/integrations/parse_lnk.py:87"]

        CheckWSF{"WSF Script?<br/>lib/cuckoo/common/integrations/parse_wsf.py"}
        ParseWSF["WindowsScriptFile.run()"]
    end
    
    Start --> CheckPE
    CheckPE -->|Yes| ParsePE
    ParsePE --> CheckDotNet
    CheckDotNet -->|Yes| ParseDotNet
    
    CheckPE -->|No| CheckOffice
    CheckOffice -->|Yes| ParseOffice
    
    CheckOffice -->|No| CheckPDF
    CheckPDF -->|Yes| ParsePDF
    
    CheckPDF -->|No| CheckLNK
    CheckLNK -->|Yes| ParseLNK
    
    CheckLNK -->|No| CheckWSF
    CheckWSF -->|Yes| ParseWSF
```
Sources: [lib/cuckoo/common/integrations/parse_pe.py:86-147](), [lib/cuckoo/common/integrations/parse_office.py:70-106](), [lib/cuckoo/common/integrations/parse_dotnet.py:17-134](), [lib/cuckoo/common/integrations/parse_lnk.py:23-87]()

Sources: [lib/cuckoo/common/integrations/parse_pe.py:86-147](), [lib/cuckoo/common/integrations/parse_office.py:70-106](), [lib/cuckoo/common/integrations/parse_dotnet.py:17-134](), [lib/cuckoo/common/integrations/parse_lnk.py:23-87]()

## Type-Specific Parsers

### PE File Analysis

For PE files, the `PortableExecutable` class extracts detailed metadata including sections, imports, exports, resources, and digital signatures [lib/cuckoo/common/integrations/parse_pe.py:147-176](). It uses the `pefile` library [lib/cuckoo/common/integrations/parse_pe.py:46-50]().

The PE parser handles entropy calculation [lib/cuckoo/common/integrations/parse_pe.py:198-218](), PEID signature matching via `peutils` [lib/cuckoo/common/integrations/parse_pe.py:60-70](), and digital signature verification if `cryptography` is available [lib/cuckoo/common/integrations/parse_pe.py:28-34](). The `IsPEImage()` helper function provides a robust check for PE headers beyond simple magic string matching [lib/cuckoo/common/integrations/parse_pe.py:86-144]().

Sources: [lib/cuckoo/common/integrations/parse_pe.py:28-144](), [lib/cuckoo/common/integrations/parse_pe.py:147-218]()

### Office Document Analysis

Office documents are analyzed using the `oletools` library and specialized extractors [lib/cuckoo/common/integrations/parse_office.py:28-51]().

The `Office` class extracts metadata via `_get_meta()` for OLE files [lib/cuckoo/common/integrations/parse_office.py:117-130]() or `_get_xml_meta()` for OpenXML (zip-based) formats [lib/cuckoo/common/integrations/parse_office.py:132-179](). It also parses RTF objects using `RtfObjParser` [lib/cuckoo/common/integrations/parse_office.py:181-189]().

Sources: [lib/cuckoo/common/integrations/parse_office.py:28-51](), [lib/cuckoo/common/integrations/parse_office.py:117-189]()

### PDF Analysis

PDF analysis is handled by the `PDF` class [lib/cuckoo/common/integrations/parse_pdf.py:23-27](). It leverages PDFiD, peepdf, and pdfminer integrations for structural inspection, stream extraction, and keyword counting [lib/cuckoo/common/integrations/parse_pdf.py:9-41]().

Sources: [lib/cuckoo/common/integrations/parse_pdf.py:9-41](), [lib/cuckoo/common/integrations/parse_pdf.py:23-27]()

### .NET Analysis

For .NET binaries, CAPE uses the `monodis` tool to extract metadata [lib/cuckoo/common/integrations/parse_dotnet.py:26-30](). The `DotNETExecutable` class parses:
- **Type References**: via `_get_type_refs()` [lib/cuckoo/common/integrations/parse_dotnet.py:109-132]().
- **Assembly References**: via `_get_assembly_refs()` [lib/cuckoo/common/integrations/parse_dotnet.py:62-89]().
- **Custom Attributes**: via `_get_custom_attrs()` [lib/cuckoo/common/integrations/parse_dotnet.py:23-60]().
- **Assembly Info**: via `_get_assembly_info()` [lib/cuckoo/common/integrations/parse_dotnet.py:90-108]().

Sources: [lib/cuckoo/common/integrations/parse_dotnet.py:17-132]()

### LNK Shortcut Analysis

The `LnkShortcut` class is responsible for parsing Windows Shortcut (.lnk) files [lib/cuckoo/common/integrations/parse_lnk.py:23-27](). It utilizes the `LnkParse3` library for comprehensive parsing when available [lib/cuckoo/common/integrations/parse_lnk.py:13-18](), [lib/cuckoo/common/integrations/parse_lnk.py:89-105](). If `LnkParse3` is absent, it falls back to a custom parser that extracts header information, flags, attributes, and paths [lib/cuckoo/common/integrations/parse_lnk.py:106-158]().

Sources: [lib/cuckoo/common/integrations/parse_lnk.py:13-18](), [lib/cuckoo/common/integrations/parse_lnk.py:23-27](), [lib/cuckoo/common/integrations/parse_lnk.py:89-158]()

### Script and Code Decoders

Additional static parsers handle script formats and obfuscated content:
- **Windows Script Files**: The `WindowsScriptFile` class parses `<script>` tags in WSF and HTA files, and handles `jscript.encode` or `vbscript.encode` decoding [lib/cuckoo/common/integrations/parse_wsf.py:1-29]().
- **VBE Decoder**: Encoded VBScript files (`.vbe`) are decoded using decoding routines based on standard algorithms [lib/cuckoo/common/integrations/vbe_decoder.py:3-50]().

Sources: [lib/cuckoo/common/integrations/parse_wsf.py:1-29](), [lib/cuckoo/common/integrations/vbe_decoder.py:3-50]()

## External Tool Integration

### ClamAV Integration

If enabled in `processing.conf`, CAPE scans files using a local ClamAV daemon via the `pyclamd` library [lib/cuckoo/common/integrations/clamav.py:16-24](). To optimize performance, CAPE implements a prefetch mechanism `prefetch_clamav()` that scans multiple files in parallel using a `ThreadPoolExecutor` [lib/cuckoo/common/integrations/clamav.py:68-112](). Results are cached per-task in `_CLAMAV_CACHE` [lib/cuckoo/common/integrations/clamav.py:36](). Individual scans are executed via `_scan_one()` [lib/cuckoo/common/integrations/clamav.py:40-65]() and retrieved via `get_clamav()` [lib/cuckoo/common/integrations/clamav.py:122-152]().

Sources: [lib/cuckoo/common/integrations/clamav.py:16-152]()

---

# Page: Configuration Extraction

# Configuration Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/cuckoo/common/cape_utils.py](lib/cuckoo/common/cape_utils.py)
- [lib/cuckoo/common/dotnet_utils.py](lib/cuckoo/common/dotnet_utils.py)
- [lib/cuckoo/common/extractor_utils.py](lib/cuckoo/common/extractor_utils.py)
- [lib/cuckoo/common/fraunhofer_helper.py](lib/cuckoo/common/fraunhofer_helper.py)
- [lib/cuckoo/common/integrations/file_extra_info.py](lib/cuckoo/common/integrations/file_extra_info.py)
- [lib/cuckoo/common/irc.py](lib/cuckoo/common/irc.py)
- [lib/cuckoo/common/load_extra_modules.py](lib/cuckoo/common/load_extra_modules.py)
- [lib/downloaders/__init__.py](lib/downloaders/__init__.py)
- [modules/processing/CAPE.py](modules/processing/CAPE.py)
- [tests/test_cape_utils.py](tests/test_cape_utils.py)
- [tests/test_web_utils.py](tests/test_web_utils.py)
- [web/templates/analysis/generic/_file_info.html](web/templates/analysis/generic/_file_info.html)

</details>



## Purpose and Scope

Configuration extraction automates the retrieval of command-and-control (C2) servers, encryption keys, URLs, and operational parameters from analyzed malware binaries. This leaf documentation page explains the static configuration parser ecosystem within CAPEv2, covering YARA rule matching, metadata-driven family identification, the parser fallback chain (`static_config_parsers()`), primary CAPE extractors, DC3-MWCP integration, RATDecoders, and integration with the `CAPE` processing module.

Sources: [modules/processing/CAPE.py:86-511](), [lib/cuckoo/common/cape_utils.py:176-320]()

## Overview

Configuration extraction operates across submitted samples, unpacked payloads, injected PE images, process memory dumps, and dropped files. The core extraction engine relies on YARA signatures containing specific `cape_type` metadata tags to identify malware families. Once a family is matched, `static_config_parsers()` [lib/cuckoo/common/cape_utils.py:176-193]() delegates parsing to specialized extraction modules.

Sources: [modules/processing/CAPE.py:170-410](), [lib/cuckoo/common/cape_utils.py:176-320]()

### Configuration Extraction Workflow

```mermaid
graph TB
    subgraph "lib/cuckoo/common/objects.py"
        FileObject["File"]
        YaraScan["File.get_yara()"]
        ExtractName["File.get_cape_name_from_yara_hit()"]
    end

    subgraph "lib/cuckoo/common/cape_utils.py"
        ParserInvoke["static_config_parsers()"]
    end

    subgraph "modules/processing/CAPE.py"
        UpdateConfigs["CAPE.update_cape_configs()"]
        LinkHashes["CAPE.link_configs_to_hashes()"]
    end

    FileInput["FileInput"]
    YaraHit{"YARA Hit with cape_type?"}
    ConfigResult{"Config Extracted?"}
    FamilyDetect["add_family_detection()"]
    CapeConfigs["results['CAPE']['configs']"]

    FileInput --> FileObject
    FileObject --> YaraScan
    YaraScan --> YaraHit
    YaraHit -->|"Yes"| ExtractName
    YaraHit -->|"No"| End["No extraction"]
    ExtractName --> ParserInvoke
    ParserInvoke --> ConfigResult
    ConfigResult -->|"Yes"| UpdateConfigs
    ConfigResult -->|"No"| End
    UpdateConfigs --> LinkHashes
    LinkHashes --> FamilyDetect
    FamilyDetect --> CapeConfigs
```

**Configuration Extraction Flow (Code Entity Mapping)**

Sources: [modules/processing/CAPE.py:170-410](), [lib/cuckoo/common/cape_utils.py:176-320]()

## YARA-Based Family Detection

Configuration extraction begins with YARA scanning using rules categorized under the `CAPE` rule set. These rules embed metadata that identifies the family and dictates parser selection.

### YARA Rule Structure and Cape Name Extraction

CAPE YARA rules declare a `cape_type` metadata attribute. Valid type suffixes triggering parser execution include `Payload`, `Config`, `Loader`, and `Strings`.

```mermaid
graph LR
    subgraph "lib/cuckoo/common/objects.py"
        YaraHit["YaraHit meta cape_type"]
        CheckDetection["File.yara_hit_provides_detection()"]
        ExtractName["File.get_cape_name_from_yara_hit()"]
    end

    RegexMatch["cape_name_regex.sub()"]
    Result["cape_name"]

    YaraHit --> CheckDetection
    CheckDetection -->|True| ExtractName
    ExtractName --> RegexMatch
    RegexMatch --> Result
```

**Cape Name Extraction from YARA Metadata**

Sources: [lib/cuckoo/common/cape_utils.py:176-193](), [tests/test_cape_utils.py:10-48]()

The `File.yara_hit_provides_detection()` method checks if a YARA hit contains a valid `cape_type`, and `File.get_cape_name_from_yara_hit()` extracts the normalized family identifier by stripping the type suffix [lib/cuckoo/common/cape_utils.py:176-193](), [tests/test_cape_utils.py:10-48]().

Sources: [lib/cuckoo/common/cape_utils.py:176-193](), [tests/test_cape_utils.py:10-48]()

## Configuration Parser System

The `static_config_parsers()` function in `lib/cuckoo/common/cape_utils.py` manages parser delegation across multiple frameworks [lib/cuckoo/common/cape_utils.py:176-195]().

### Parser Priority and Fallback Chain

```mermaid
graph TD
    subgraph "lib/cuckoo/common/cape_utils.py"
        Start["static_config_parsers()"]
        CheckCAPE{"cape_name in cape_malware_parsers?"}
        TryCAPE["CAPE Extractor extract_config()"]
        CheckMWCP{"HAS_MWCP and cape_name in mwcp_decoders?"}
        TryMWCP["DC3-MWCP mwcp.run()"]
        CheckRAT{"HAS_MALWARECONFIGS and cape_name in rat_decoders?"}
        TryRAT["Malwareconfigs module.get_config()"]
        ReturnConfig["Return config dict"]
        ReturnEmpty["Return empty dict"]
    end

    CAPESuccess{"Config extracted?"}
    MWCPSuccess{"Config extracted?"}

    Start --> CheckCAPE
    CheckCAPE -->|"Yes"| TryCAPE
    CheckCAPE -->|"No"| CheckMWCP
    TryCAPE --> CAPESuccess
    CAPESuccess -->|"Yes"| ReturnConfig
    CAPESuccess -->|"No"| CheckMWCP
    CheckMWCP -->|"Yes"| TryMWCP
    CheckMWCP -->|"No"| CheckRAT
    TryMWCP --> MWCPSuccess
    MWCPSuccess -->|"Yes"| ReturnConfig
    MWCPSuccess -->|"No"| CheckRAT
    CheckRAT -->|"Yes"| TryRAT
    CheckRAT -->|"No"| ReturnEmpty
    TryRAT --> ReturnConfig
```

**Parser Selection and Fallback Logic**

Sources: [lib/cuckoo/common/cape_utils.py:176-320](), [tests/test_cape_utils.py:49-71]()

### Parser Ecosystems

| Parser System | Module Source | Configuration Flag | Loading Mechanism | Description |
|---------------|---------------|--------------------|-------------------|-------------|
| **CAPE Extractors** | `modules/processing/parsers/CAPE/` | `processing.CAPE_extractors.enabled` | `load_cape_parsers()` [lib/cuckoo/common/cape_utils.py:100]() | Primary native Python configuration extractors. |
| **DC3-MWCP** | `cape_parsers` ecosystem | `processing.mwcp.enabled` | `load_mwcp_parsers()` [lib/cuckoo/common/cape_utils.py:61]() | Defense Cyber Crime Center Malware Configuration Parser framework. |
| **RATDecoders** | `modules/processing/parsers/RATDecoders/` | `processing.ratdecoders.enabled` (inverted check) | `load_malwareconfig_parsers()` [lib/cuckoo/common/cape_utils.py:65]() | Legacy Malwareconfigs/RATDecoders framework. |

Custom parsers located in `custom/parsers/` override core parsers via `cape_load_custom_decoders()` [lib/cuckoo/common/load_extra_modules.py:63-115]().

Sources: [lib/cuckoo/common/cape_utils.py:22-107](), [lib/cuckoo/common/load_extra_modules.py:63-115]()

## CAPE Extractors (Primary System)

CAPE extractors represent the primary parsing tier. They are loaded and mapped into the `cape_malware_parsers` dictionary [lib/cuckoo/common/cape_utils.py:34]().

During execution, `static_config_parsers()` invokes either `extract_config(file_data)` or `config(file_data)` depending on the method exposed by the parser class [lib/cuckoo/common/cape_utils.py:176-220](). Returned configurations are normalized into standard dictionaries where map objects are converted to lists [lib/cuckoo/common/cape_utils.py:135-142]().

Sources: [lib/cuckoo/common/cape_utils.py:92-224](), [lib/cuckoo/common/load_extra_modules.py:63-115]()

## DC3-MWCP Integration

If CAPE extractors yield no configuration, DC3-MWCP decoders are evaluated [lib/cuckoo/common/cape_utils.py:176-260](). The execution invokes `mwcp.run()` [lib/cuckoo/common/cape_utils.py:61](), retrieves the legacy dictionary representation via `as_dict_legacy()`, flattens metadata blocks, and normalizes values using `convert()` [lib/cuckoo/common/cape_utils.py:135-142]().

Sources: [lib/cuckoo/common/cape_utils.py:135-142](), [lib/cuckoo/common/cape_utils.py:61-63]()

## Malwareconfigs/RATDecoders Integration

As a final fallback, `load_malwareconfig_parsers()` provides RATDecoders integration [lib/cuckoo/common/cape_utils.py:65](). `FileParser` scans the raw binary for YARA hits compatible with RATDecoders. Matching decoder modules execute their `get_config()` routines, populating module configs for normalization. The `ratdecodedr_load_decoders` function [lib/cuckoo/common/load_extra_modules.py:16-60]() is responsible for loading these decoder modules.

Sources: [lib/cuckoo/common/cape_utils.py:64-66](), [lib/cuckoo/common/load_extra_modules.py:16-60]()

## Configuration Data Structure

```mermaid
graph TD
    ConfigDict["Config Dictionary"]
    FamilyKey["Family Name Key e.g. Emotet"]
    ConfigFields["Configuration Fields c2 encryption_key"]
    MetaHashes["_associated_config_hashes md5 sha256"]
    MetaAnalysis["_associated_analysis_hashes md5 sha256"]
    
    ConfigDict --> FamilyKey
    FamilyKey --> ConfigFields
    ConfigDict --> MetaHashes
    ConfigDict --> MetaAnalysis
```

**Configuration Dictionary Structure**

Sources: [modules/processing/CAPE.py:461-510]()

Extracted configuration objects contain the family name as a top-level key paired with configuration arrays, alongside internal metadata attributes `_associated_config_hashes` and `_associated_analysis_hashes` [modules/processing/CAPE.py:481-510]().

Sources: [modules/processing/CAPE.py:461-510]()

## Integration with CAPE Processing Module

The `CAPE` processing class (`modules/processing/CAPE.py`) coordinates configuration extraction across submitted samples, monitor-injected payloads, process memory dumps, and dropped files via `CAPE.process_file()` [modules/processing/CAPE.py:170-410]().

Configs are merged across multiple payload files through `CAPE.ensure_config_key()` [modules/processing/CAPE.py:105-111]() and linked to submission hashes. Family detection records are generated using `add_family_detection()` [modules/processing/CAPE.py:91-98]().

Sources: [modules/processing/CAPE.py:86-112](), [modules/processing/CAPE.py:170-410]()

---

# Page: Generic File Extractors

# Generic File Extractors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/cuckoo/common/dist_db.py](lib/cuckoo/common/dist_db.py)
- [lib/cuckoo/common/integrations/file_extra_info_modules/__init__.py](lib/cuckoo/common/integrations/file_extra_info_modules/__init__.py)
- [lib/cuckoo/common/integrations/file_extra_info_modules/msi_extract.py](lib/cuckoo/common/integrations/file_extra_info_modules/msi_extract.py)
- [lib/cuckoo/common/integrations/file_extra_info_modules/pyinstaller.py](lib/cuckoo/common/integrations/file_extra_info_modules/pyinstaller.py)
- [lib/cuckoo/common/integrations/file_extra_info_modules/readme.md](lib/cuckoo/common/integrations/file_extra_info_modules/readme.md)
- [lib/cuckoo/common/integrations/pyinstxtractor.py](lib/cuckoo/common/integrations/pyinstxtractor.py)
- [lib/cuckoo/common/integrations/utils.py](lib/cuckoo/common/integrations/utils.py)
- [lib/cuckoo/common/iocs.py](lib/cuckoo/common/iocs.py)
- [lib/cuckoo/core/processing_engine/pebble.py](lib/cuckoo/core/processing_engine/pebble.py)
- [tests/reporter_tests.py](tests/reporter_tests.py)
- [tests/test_file_extra_info.py](tests/test_file_extra_info.py)
- [tests/test_pebble_engine.py](tests/test_pebble_engine.py)
- [tests/test_pyinstxtractor_path_traversal.py](tests/test_pyinstxtractor_path_traversal.py)
- [tests/test_yara_x_thread_affinity.py](tests/test_yara_x_thread_affinity.py)

</details>



This page documents the generic file extraction subsystem within CAPEv2: the set of extractors and deobfuscators that run automatically during static file analysis to unpack, decompress, or decode a submitted file and expose its inner contents for further processing. These extractors operate on the host side during post-analysis processing and support recursive extraction flows.

For static file format parsing (PE, Office, PDF, LNK, etc.), see [6.1 Static File Analysis](). For configuration extraction from unpacked payloads, see [6.2 Configuration Extraction](). For the YARA rules that trigger detection, see [6.5 YARA Integration]().

---

## Where Extraction Fits

The extraction subsystem is invoked from `static_file_info()` [lib/cuckoo/common/integrations/file_extra_info.py:153-163](), which serves as the primary entry point for static analysis of a single file. After format-specific parsers (such as PE or Office) execute, the extraction orchestrator is called to attempt all applicable extraction tools concurrently.

**Diagram: Analysis Pipeline Data Flow**
```mermaid
flowchart TD
    subgraph MainPipeline["Main Pipeline"]
        A["static_file_info()"] -- "Calls" --> B["generic_file_extractors()"]
    end

    subgraph ExecutionLayer["Execution Layer"]
        B -- "Uses" --> C["pebble.ProcessPool"]
        C -- "Schedules" --> D["concurrent.futures"]
    end

    subgraph ExtractorFunctions["Extractor Functions"]
        D --> E1["UPX_unpack"]
        D --> E2["SevenZip_unpack"]
        D --> E3["RarSFX_extract"]
        D --> E4["Inno_extract"]
        D --> E5["de4dot_deobfuscate"]
        D --> E6["eziriz_deobfuscate"]
        D --> E7["UnAutoIt_extract"]
        D --> E8["vbe_extract"]
        D --> E9["batch_extract"]
        D --> E10["kixtart_extract"]
        D --> E11["msix_extract"]
        D --> E12["UnGPG_extract"]
        D --> E13["office_one"]
        D --> E14["pyinstaller_extract"]
    end

    E1 & E2 & E3 & E4 & E5 & E6 & E7 & E8 & E9 & E10 & E11 & E12 & E13 & E14 -- "Returns ctx" --> F["_extracted_files_metadata()"]
    F -- "Populates" --> G["data_dictionary['selfextract']"]
    F -- "Writes" --> H["files.json"]
```
Sources: [lib/cuckoo/common/integrations/file_extra_info.py:153-163](), [lib/cuckoo/common/integrations/file_extra_info.py:409-417]()

---

## The `generic_file_extractors` Orchestrator

The extraction dispatcher manages executing multiple extraction routines safely and capturing their artifacts:

1. Creates the `destination_folder` for extracted files if it does not already exist [lib/cuckoo/common/integrations/file_extra_info.py:418]().
2. Builds a shared argument dictionary containing `filetype`, `data_dictionary`, `options`, and test flags [lib/cuckoo/common/integrations/file_extra_info.py:432-438]().
3. Initializes a `pebble.ProcessPool` utilizing worker thread limits configured via `integration_conf.general.max_workers` [lib/cuckoo/common/integrations/file_extra_info.py:441]().
4. Schedules all enabled extractors — custom modules first via `extra_info_modules` (loaded via `file_extra_info_load_modules` [lib/cuckoo/common/load_extra_modules.py:146-172]()), followed by built-in extractors [lib/cuckoo/common/integrations/file_extra_info.py:956-970]().
5. Tracks executed tools in `data_dictionary["executed_tools"]` to prevent redundant execution loops [lib/cuckoo/common/integrations/file_extra_info.py:456-457]().
6. Collects results from the process pool, passing successful outputs through `_extracted_files_metadata()` [lib/cuckoo/common/integrations/file_extra_info.py:344-404]() and storing them under `data_dictionary["selfextract"][tool_name]` [lib/cuckoo/common/integrations/file_extra_info.py:499-502]().

Only one extractor's output becomes the canonical `extracted_files_tool` (the first to yield files), preventing result ambiguity [lib/cuckoo/common/integrations/file_extra_info.py:507-511]().

**Diagram: Natural Language to Code Mapping for Orchestration**
```mermaid
flowchart TD
    subgraph NaturalLanguage["Natural Language Space"]
        NL1["Extraction Orchestrator"]
        NL2["Process Pool Concurrency"]
        NL3["Metadata Ingestion"]
    end

    subgraph CodeSpace["Code Entity Space"]
        CS1["generic_file_extractors() @ file_extra_info.py"]
        CS2["pebble.ProcessPool @ file_extra_info.py"]
        CS3["_extracted_files_metadata() @ file_extra_info.py"]
    end

    NL1 --> CS1
    NL2 --> CS2
    NL3 --> CS3
```
Sources: [lib/cuckoo/common/integrations/file_extra_info.py:409-519](), [lib/cuckoo/common/integrations/file_extra_info.py:344-404]()

---

## Extractor Function Contract

Every extractor must conform to a standardized function contract:

*   **Signature:** `(file: str, **_) -> ExtractorReturnType` — accepts named arguments via kwargs and ignores unused ones via `**_`.
*   **Decorator:** Wrapped with `@time_tracker` [lib/cuckoo/common/integrations/file_extra_info_modules/__init__.py:59-69]().
*   **Return Type:** Returns `None` if inapplicable or failed, or a `ctx` dictionary produced by `extractor_ctx()`.
*   **Early Gating:** Inspects `filetype`, metadata, or raw headers to immediately skip files where extraction conditions are unmet.

The `extractor_ctx` context manager [lib/cuckoo/common/integrations/file_extra_info_modules/__init__.py:72-95]() instantiates a temporary directory under `tools_folder` (defaulting to `/tmp/cape-external`) [lib/cuckoo/common/integrations/file_extra_info.py:150]().

**Diagram: Internal Extractor Logic**
```mermaid
flowchart LR
    subgraph ExtractorModuleLogic["Extractor Module Logic"]
        A["CheckFileType / Yara / DIE"] --> B{"IsApplicable"}
        B -- "No" --> C["ReturnNone"]
        B -- "Yes" --> D["extractor_ctx()"]
        D -- "Executes" --> E["subprocess.run() or python logic"]
        E -- "Gathers" --> F["collect_extracted_filenames()"]
        F -- "Updates" --> G["ctx['extracted_files']"]
        G --> H["ReturnCtx"]
    end
```
Sources: [lib/cuckoo/common/integrations/file_extra_info_modules/__init__.py:16-95](), [lib/cuckoo/common/integrations/file_extra_info.py:532-970]()

---

## Built-in Extractor Reference

Built-in extractors are registered in `file_info_funcs` [lib/cuckoo/common/integrations/file_extra_info.py:956-970]() and executed according to their defined triggers:

| Function | Tool / Library | Trigger Condition | Config Key |
| :--- | :--- | :--- | :--- |
| `kixtart_extract` | `Kixtart` (Python) | File begins with magic bytes `\x1a\xaf\x06\x00\x00\x10` [lib/cuckoo/common/integrations/file_extra_info.py:532-535]() | `integration_conf.kixtart_extract` |
| `vbe_extract` | `vbe_decoder` (Python) | File contains `#@~^` in first 100 bytes [lib/cuckoo/common/integrations/file_extra_info.py:548-551]() | `integration_conf.vbe_extract` |
| `batch_extract` | `batch_deobfuscator` | File extension is `.bat` [lib/cuckoo/common/integrations/file_extra_info.py:562-565]() | `integration_conf.batch_extract` |
| `UnAutoIt_extract` | `unautoit` binary | YARA hit starting with `autoit` [lib/cuckoo/common/integrations/file_extra_info.py:624-633]() | `integration_conf.UnAutoIt_extract` |
| `UPX_unpack` | `upx` binary | `filetype` contains `UPX compressed` or DIE/YARA matches UPX [lib/cuckoo/common/integrations/file_extra_info.py:753-764]() | `integration_conf.UPX_unpack` |
| `RarSFX_extract` | `/usr/bin/unrar` | DIE: `SFX: WinRAR`, TrID: `RAR Self Extracting archive` [lib/cuckoo/common/integrations/file_extra_info.py:726-735]() | `integration_conf.RarSFX_extract` |
| `Inno_extract` | `innoextract` binary | DIE detects `Inno Setup` [lib/cuckoo/common/integrations/file_extra_info.py:658-667]() | `integration_conf.Inno_extract` |
| `SevenZip_unpack` | `7zz` / `7z` binary | 7-zip data, Zip archive, Microsoft Cabinet, or NSIS installer [lib/cuckoo/common/integrations/file_extra_info.py:782-800]() | `integration_conf.SevenZip_unpack` |
| `de4dot_deobfuscate` | `de4dot` binary | `filetype` contains `Mono` (.NET assembly) [lib/cuckoo/common/integrations/file_extra_info.py:699-705]() | `integration_conf.de4dot_deobfuscate` |
| `eziriz_deobfuscate` | `NETReactorSlayer` | DIE detects `.NET Reactor` [lib/cuckoo/common/integrations/file_extra_info.py:578-588]() | `integration_conf.eziriz_deobfuscate` |
| `office_one` | `OneNoteExtractor` | File header matches OneNote magic bytes [lib/cuckoo/common/integrations/file_extra_info.py:898-904]() | `integration_conf.office_one` |
| `msix_extract` | `unzip` binary | File contains `Registry.dat` + `AppxManifest.xml` [lib/cuckoo/common/integrations/file_extra_info.py:917-926]() | `integration_conf.msix_extract` |
| `UnGPG_extract` | `gpg` binary | `filetype` contains `PGP symmetric key encrypted data` [lib/cuckoo/common/integrations/file_extra_info.py:937-943]() | `integration_conf.UnGPG_extract` |
| `pyinstaller_extract` | `PyInstArchive` [lib/cuckoo/common/integrations/pyinstxtractor.py:109]() | `filetype` contains `PyInstaller` or matching YARA rule [lib/cuckoo/common/integrations/file_extra_info.py:867-876]() | `integration_conf.pyinstaller_extract` |
| `extract_details` (MSI) | `msiextract` / `7z` [lib/cuckoo/common/integrations/file_extra_info_modules/msi_extract.py:20-27]() | `filetype` contains `MSI Installer` [lib/cuckoo/common/integrations/file_extra_info_modules/msi_extract.py:30-34]() | `integration_conf.msi_extract` |

Sources: [lib/cuckoo/common/integrations/file_extra_info.py:532-970](), [lib/cuckoo/common/integrations/file_extra_info.py:112-124](), [lib/cuckoo/common/integrations/pyinstxtractor.py:109](), [lib/cuckoo/common/integrations/file_extra_info_modules/msi_extract.py:20-34]()

---

## Concurrent Execution and Preforking

Extraction tasks are resource-intensive. CAPEv2 leverages a multiprocessing design via `PreforkEngine`, which forks worker processes per task. Within a worker process, shared extractor pools are initialized to reuse process pool instances across files.

**Diagram: Processing Engine to Extraction Interface**
```mermaid
classDiagram
    class PreforkEngine {
        +_child_main(task)
        +_launch(task)
    }
    class PebbleEngine {
        +run()
        +_done(future)
    }
    class generic_file_extractors {
        +pebble.ProcessPool
        +file_info_funcs
    }
    PreforkEngine ..> generic_file_extractors : "Invokes via task_fn"
    PebbleEngine ..> generic_file_extractors : "Invokes via task_fn"
```
Sources: [lib/cuckoo/core/processing_engine/prefork.py:74-94](), [lib/cuckoo/core/processing_engine/pebble.py:18-47](), [lib/cuckoo/common/integrations/file_extra_info.py:409-441]()

---

## Metadata Collection and Recursive Extraction

Once files are extracted, `_extracted_files_metadata()` [lib/cuckoo/common/integrations/file_extra_info.py:344-404]() processes each sub-file:

1.  Validates file size against `processing_conf.CAPE.max_file_size` [lib/cuckoo/common/integrations/file_extra_info.py:350-353]().
2.  Calculates cryptographic hashes and file type via `File` objects [lib/cuckoo/common/integrations/file_extra_info.py:361]().
3.  Moves the output artifacts to `destination_folder/<sha256>` [lib/cuckoo/common/integrations/file_extra_info.py:382]().
4.  Appends records to `files.json` for tracking [lib/cuckoo/common/integrations/file_extra_info.py:391-395]().

Through recursive invocation of `static_file_info()`, extracted sub-files can themselves trigger further unpacking or extraction phases if they match dependent conditions.

**Diagram: Extracted File Ingestion**
```mermaid
flowchart LR
    T["tempdir/extracted_files"] --> M["_extracted_files_metadata()"]
    M -- "Instantiates" --> FI["File"]
    FI -- "Computes" --> H["HashesAndTypeInfo"]
    M -- "Calls" --> MOVE["shutil.move() to destination_folder"]
    MOVE -- "Updates" --> JSON["files.json"]
    MOVE -- "Stores in" --> DD["data_dictionary['selfextract']"]
```
Sources: [lib/cuckoo/common/integrations/file_extra_info.py:344-404](), [lib/cuckoo/common/integrations/file_extra_info.py:499-519]()

---

## Report Display

Extraction results are indexed under the `selfextract` key in analysis results. The Django web interface presents these results alongside file hashes, CAPE family tags, and specific unpacking metadata (`cape_type`, virtual addresses, or target processes).

Sources: [web/templates/analysis/generic/_file_info.html](), [modules/processing/CAPE.py:86-168]()

---

# Page: External Tool Integrations

# External Tool Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conf/default/logging.conf.default](conf/default/logging.conf.default)
- [conf/default/threat_intel.conf.default](conf/default/threat_intel.conf.default)
- [data/html/generic/_dotnet.html](data/html/generic/_dotnet.html)
- [data/html/generic/_file_info.html](data/html/generic/_file_info.html)
- [data/html/generic/_floss.html](data/html/generic/_floss.html)
- [data/html/generic/_java.html](data/html/generic/_java.html)
- [data/html/generic/_lnk.html](data/html/generic/_lnk.html)
- [data/html/generic/_pe.html](data/html/generic/_pe.html)
- [data/html/generic/_subfile_info.html](data/html/generic/_subfile_info.html)
- [data/html/generic/_virustotal.html](data/html/generic/_virustotal.html)
- [extra/cape-fluentd.conf](extra/cape-fluentd.conf)
- [lib/cuckoo/common/integrations/clamav.py](lib/cuckoo/common/integrations/clamav.py)
- [lib/cuckoo/common/integrations/magika.py](lib/cuckoo/common/integrations/magika.py)
- [lib/cuckoo/common/integrations/similarity/__init__.py](lib/cuckoo/common/integrations/similarity/__init__.py)
- [lib/cuckoo/common/integrations/similarity/base.py](lib/cuckoo/common/integrations/similarity/base.py)
- [lib/cuckoo/common/integrations/similarity/mcrit_engine.py](lib/cuckoo/common/integrations/similarity/mcrit_engine.py)
- [lib/cuckoo/common/integrations/similarity/registry.py](lib/cuckoo/common/integrations/similarity/registry.py)
- [lib/cuckoo/common/integrations/threatintelligence/__init__.py](lib/cuckoo/common/integrations/threatintelligence/__init__.py)
- [lib/cuckoo/common/integrations/threatintelligence/base.py](lib/cuckoo/common/integrations/threatintelligence/base.py)
- [lib/cuckoo/common/integrations/threatintelligence/cache.py](lib/cuckoo/common/integrations/threatintelligence/cache.py)
- [lib/cuckoo/common/integrations/threatintelligence/config.py](lib/cuckoo/common/integrations/threatintelligence/config.py)
- [lib/cuckoo/common/integrations/threatintelligence/malpedia_actor_provider.py](lib/cuckoo/common/integrations/threatintelligence/malpedia_actor_provider.py)
- [lib/cuckoo/common/integrations/threatintelligence/malpedia_provider.py](lib/cuckoo/common/integrations/threatintelligence/malpedia_provider.py)
- [lib/cuckoo/common/integrations/threatintelligence/registry.py](lib/cuckoo/common/integrations/threatintelligence/registry.py)
- [lib/cuckoo/common/integrations/threatintelligence/threatfox_provider.py](lib/cuckoo/common/integrations/threatintelligence/threatfox_provider.py)
- [lib/cuckoo/common/integrations/virustotal.py](lib/cuckoo/common/integrations/virustotal.py)
- [modules/processing/threatintelligence.py](modules/processing/threatintelligence.py)
- [modules/processing/url_analysis.py](modules/processing/url_analysis.py)
- [web/templates/analysis/generic/_virustotal.html](web/templates/analysis/generic/_virustotal.html)

</details>



## Purpose and Scope
This page details the external tool integrations within CAPEv2, covering static file identification, unpacking/compiler detection, content classification, string extraction, code-similarity matching, and threat intelligence enrichment. It covers backend providers such as ClamAV, VirusTotal, FLARE CAPA, FLOSS, MCRIT, ThreatFox, and Malpedia, along with their execution pipelines and on-demand analysis controls.

Sources: [lib/cuckoo/common/integrations/virustotal.py:1-54](), [lib/cuckoo/common/integrations/similarity/mcrit_engine.py:1-40](), [lib/cuckoo/common/integrations/threatintelligence/base.py:1-24]()

---

## Integration Architecture

The external tool integration system is coordinated by helper functions and file extractors that execute tools in parallel and aggregate their results into the analysis dictionary.

### Execution Flow

Detailed view of how CAPEv2 orchestrates external tools during the analysis phase, mapping natural concepts to specific code execution functions.

Title: "External Tool Post-Analysis Flow"
```mermaid
graph TB
    subgraph NaturalSpace ["Natural Language Space"]
        SubmittedFile["Submitted_File"] --> FileTypeDetection["FileType_Detection"]
        FileTypeDetection --> ParallelToolExecution["Parallel_Tool_Execution"]
    end

    subgraph CodeSpace ["Code Entity Space"]
        static_file_info["static_file_info()"] --> generic_file_extractors["generic_file_extractors()"]
        generic_file_extractors --> pebbleProcessPool["pebble.ProcessPool"]
        pebbleProcessPool --> FlossRun["Floss.run()"]
        pebbleProcessPool --> McritEngineAnalyze["McritEngine.analyze()"]
        pebbleProcessPool --> vtLookup["vt_lookup()"]
    end

    NaturalSpace -.-> CodeSpace
```

Sources: [lib/cuckoo/common/integrations/virustotal.py:198-224](), [lib/cuckoo/common/integrations/similarity/mcrit_engine.py:95-126]()

### Tool Registration and Execution

Each integration tool is typically a function or class that:
1. Checks file type or magic strings to determine applicability.
2. Creates a temporary execution context or directory.
3. Executes the external binary, REST API, or library.
4. Collects extracted files, indicators, and metadata.
5. Returns results in a standardized format to the parent pipeline.

Sources: [lib/cuckoo/common/integrations/similarity/mcrit_engine.py:34-126](), [lib/cuckoo/common/integrations/threatintelligence/threatfox_provider.py:35-103]()

---

## File Identification and Scanning Tools

### TrID Integration
TrID identifies file types via binary signatures. In CAPEv2, it is enabled via `processing.conf`.

**Implementation:** If TrID is enabled in the configuration, paths to the binary and definition databases are resolved relative to `CUCKOO_ROOT`.

Sources: [lib/cuckoo/common/integrations/virustotal.py:31-39]()

### ClamAV Integration

CAPEv2 supports scanning submitted files and extracted payloads with ClamAV using `pyclamd` via `lib/cuckoo/common/integrations/clamav.py` [lib/cuckoo/common/integrations/clamav.py:1-25](). It connects to a local ClamAV daemon socket (`pyclamd.ClamdUnixSocket`) inside `_scan_one` [lib/cuckoo/common/integrations/clamav.py:41-66]() for high-performance scanning.

**Key Performance Features:**
- **Prefetching:** Parallel scanning of multiple files via `prefetch_clamav` using a `ThreadPoolExecutor` to avoid sequential socket latency [lib/cuckoo/common/integrations/clamav.py:69-113]().
- **Caching:** TTL-based caching via `cachetools.TTLCache` (`_CLAMAV_CACHE`) stores scan results per task [lib/cuckoo/common/integrations/clamav.py:37-37]().
- **Isolation:** Cache clearing is invoked at task boundaries via `clear_clamav_cache` to ensure results do not leak across distinct analysis jobs [lib/cuckoo/common/integrations/clamav.py:115-121]().

Sources: [lib/cuckoo/common/integrations/clamav.py:1-153]()

### Detect It Easy (DIE)

DIE detects packers, compilers, linkers, and protectors used in executables. CAPEv2 uses it to identify compilation environments for binaries such as .NET, Delphi, or native executables.

Sources: [lib/cuckoo/common/integrations/similarity/mcrit_engine.py:34-48]()

### ReversingLabs

ReversingLabs integration provides advanced file vetting, static threat analysis, and reputation checks through specialized API connectors within the integration pipeline.

Sources: [lib/cuckoo/common/integrations/threatintelligence/threatfox_provider.py:35-68]()

---

## Capability Analysis and Similarity Tools

### FLARE CAPA

FLARE CAPA detects capabilities in executables and maps them to MITRE ATT&CK and Malware Behavior Catalog (MBC) frameworks.

**Implementation:** CAPEv2 invokes capability analysis during static processing of PE files when enabled.

Sources: [lib/cuckoo/common/integrations/similarity/mcrit_engine.py:34-66]()

### FLOSS (FLARE Obfuscated String Solver)

FLOSS extracts obfuscated strings including stack strings, tight strings, and decoded strings. It utilizes emulation to recover strings that standard string utilities miss.

**Implementation Details:**
- **Supported Formats:** Automatically detects PE files and falls back to shellcode handling based on analysis configuration.
- **Static & Dynamic Extraction:** Combines standard ASCII/Unicode extraction with function emulation via Vivisect workspaces to recover obfuscated data.

Sources: [lib/cuckoo/common/integrations/floss.py:25-132]()

### MCRIT Code-Similarity Engine

CAPEv2 integrates with the MCRIT engine via the `McritEngine` class [lib/cuckoo/common/integrations/similarity/mcrit_engine.py:34-35](). It performs code-similarity analysis using SMDA-based disassembly.

**Key Features:**
- **Supported Formats:** Native support for PE, ELF, and Mach-O via `supported_formats` [lib/cuckoo/common/integrations/similarity/mcrit_engine.py:39-39]().
- **Thread Safety:** Uses `threading.local()` to manage `requests.Session` instances for concurrent submissions [lib/cuckoo/common/integrations/similarity/mcrit_engine.py:64-76]().
- **Persistence:** Supports sample persistence in the MCRIT database via `persist_samples` [lib/cuckoo/common/integrations/similarity/mcrit_engine.py:51-51]().
- **Library Filtering:** The `ignore_library_matches` setting filters out shared runtime code (e.g., Go runtimes, OpenSSL) to focus on malware-specific code [lib/cuckoo/common/integrations/similarity/mcrit_engine.py:58-58]().

Sources: [lib/cuckoo/common/integrations/similarity/mcrit_engine.py:21-154]()

---

## Intelligence Enrichment

CAPEv2 utilizes a unified threat intelligence framework defined under `lib/cuckoo/common/integrations/threatintelligence/`. Configuration is loaded via `TIConfig` [lib/cuckoo/common/integrations/threatintelligence/config.py:32-47]().

### Indicator and Family Providers
The system distinguishes between two primary provider types:
*   **IndicatorProvider:** Resolves network indicators (IP, Domain, URL) or file hashes to threat context [lib/cuckoo/common/integrations/threatintelligence/base.py:9-12]().
*   **FamilyProvider:** Resolves a malware family name or ID to a descriptive "Family Card" [lib/cuckoo/common/integrations/threatintelligence/base.py:14-16]().

Sources: [lib/cuckoo/common/integrations/threatintelligence/base.py:5-24](), [lib/cuckoo/common/integrations/threatintelligence/config.py:32-47]()

### VirusTotal
Queries VirusTotal for file reputation and URL category data using the VT v3 API [lib/cuckoo/common/integrations/virustotal.py:27-29]().

**Implementation:**
- **Lookup:** `vt_lookup(category, target, ...)` handles file SHA256 and URL lookups [lib/cuckoo/common/integrations/virustotal.py:198-224]().
- **Consensus:** `get_vt_consensus(namelist)` uses a `banlist` of generic detection terms to extract specific family names from multi-engine results [lib/cuckoo/common/integrations/virustotal.py:56-195]().
- **Caching:** Supports granular caching across artifact categories in MongoDB via `VT_CACHE_MAP` [lib/cuckoo/common/integrations/virustotal.py:41-47]().

Sources: [lib/cuckoo/common/integrations/virustotal.py:27-250](), [modules/processing/url_analysis.py:33-37]()

### ThreatFox and Malpedia Providers
*   **ThreatFox:** The `ThreatFoxProvider` class handles indicator lookups and maps hits to Malpedia IDs [lib/cuckoo/common/integrations/threatintelligence/threatfox_provider.py:35-52](). It requires a valid `api_key` for authentication [lib/cuckoo/common/integrations/threatintelligence/threatfox_provider.py:61-67]().
*   **Malpedia:** The `MalpediaProvider` and `MalpediaActorProvider` classes resolve family aliases and threat actor cards via `find/family`, `get/family`, `find/actor`, and `get/actor` endpoints [lib/cuckoo/common/integrations/threatintelligence/malpedia_provider.py:104-173](), [lib/cuckoo/common/integrations/threatintelligence/malpedia_actor_provider.py:82-169]().

Sources: [lib/cuckoo/common/integrations/threatintelligence/threatfox_provider.py:35-67](), [lib/cuckoo/common/integrations/threatintelligence/malpedia_provider.py:35-173](), [lib/cuckoo/common/integrations/threatintelligence/malpedia_actor_provider.py:35-169]()

### Intelligence Framework Data Flow

Title: "Threat Intelligence Data Flow"
```mermaid
graph TD
    subgraph NaturalSpace ["Natural Language Space"]
        NetworkTraffic["Network_Traffic_Hashes"] --> IndicatorLookup["Indicator_Lookup"]
        YARAHits["YARA_Hits_Signatures"] --> FamilyResolution["Family_Resolution"]
    end

    subgraph CodeSpace ["Code Entity Space"]
        ThreatFoxProvider["ThreatFoxProvider"] --> IntelCacheGet["IntelCache.get()"]
        MalpediaProvider["MalpediaProvider"] --> IntelCacheSet["IntelCache.set()"]
        MalpediaActorProvider["MalpediaActorProvider"] --> RegistryPy["registry.py"]
    end

    NaturalSpace -.-> CodeSpace
```

Sources: [lib/cuckoo/common/integrations/threatintelligence/base.py:18-20](), [lib/cuckoo/common/integrations/threatintelligence/threatfox_provider.py:35-52]()

---

## On-Demand Analysis Feature

Resource-intensive tools (such as CAPA, FLOSS, and VirusTotal) can be configured to run on-demand to optimize resource utilization.

### On-Demand Logic

Title: "On-Demand Execution Logic"
```mermaid
graph LR
    subgraph Trigger ["Trigger Source"]
        WebSubmissionOption["Web_Submission_Option"]
        APIParameter["API_Parameter"]
    end

    subgraph ProcessingLogic ["Processing Logic"]
        CheckConfig["Check_processing.conf_Toggle"]
        CheckFlag["Check_OnDemand_Flag"]
        ExecuteTool["Execute_Tool"]
        SkipTool["Skip_Tool"]
    end

    WebSubmissionOption --> CheckFlag
    APIParameter --> CheckFlag
    CheckConfig --> CheckFlag
    CheckFlag -- "Run" --> ExecuteTool
    CheckFlag -- "Wait" --> SkipTool
```

**Implementation Examples:**
- **VirusTotal:** Skips lookup if `processing_conf.virustotal.on_demand` is True unless `on_demand` is explicitly specified [lib/cuckoo/common/integrations/virustotal.py:198-200]().
- **FLOSS & Strings:** Modules check respective configuration flags before executing resource-heavy disassembly or extraction passes.

Sources: [lib/cuckoo/common/integrations/virustotal.py:198-200]()

---

# Page: YARA Integration

# YARA Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.yara-ci.yml](.yara-ci.yml)
- [analyzer/windows/data/yara/Blister.yar](analyzer/windows/data/yara/Blister.yar)
- [analyzer/windows/data/yara/BuerLoader.yar](analyzer/windows/data/yara/BuerLoader.yar)
- [analyzer/windows/data/yara/BumbleBee.yar](analyzer/windows/data/yara/BumbleBee.yar)
- [analyzer/windows/data/yara/EmotetPacker.yar](analyzer/windows/data/yara/EmotetPacker.yar)
- [analyzer/windows/data/yara/Formbook.yar](analyzer/windows/data/yara/Formbook.yar)
- [analyzer/windows/data/yara/GetTickCountAntiVM.yar](analyzer/windows/data/yara/GetTickCountAntiVM.yar)
- [analyzer/windows/data/yara/NitrogenLoader.yar](analyzer/windows/data/yara/NitrogenLoader.yar)
- [analyzer/windows/data/yara/Rhadamanthys.yar](analyzer/windows/data/yara/Rhadamanthys.yar)
- [analyzer/windows/data/yara/UrsnifV3.yar](analyzer/windows/data/yara/UrsnifV3.yar)
- [analyzer/windows/data/yara/Zloader.yar](analyzer/windows/data/yara/Zloader.yar)
- [data/yara/CAPE/Blister.yar](data/yara/CAPE/Blister.yar)
- [data/yara/CAPE/BuerLoader.yar](data/yara/CAPE/BuerLoader.yar)
- [data/yara/CAPE/BumbleBee.yar](data/yara/CAPE/BumbleBee.yar)
- [data/yara/CAPE/CobaltStrikeBeacon.yar](data/yara/CAPE/CobaltStrikeBeacon.yar)
- [data/yara/CAPE/DridexV4.yar](data/yara/CAPE/DridexV4.yar)
- [data/yara/CAPE/Emotet.yar](data/yara/CAPE/Emotet.yar)
- [data/yara/CAPE/EmotetLoader.yar](data/yara/CAPE/EmotetLoader.yar)
- [data/yara/CAPE/Formbook.yar](data/yara/CAPE/Formbook.yar)
- [data/yara/CAPE/IcedID.yar](data/yara/CAPE/IcedID.yar)
- [data/yara/CAPE/IcedIDLoader.yar](data/yara/CAPE/IcedIDLoader.yar)
- [data/yara/CAPE/NetTraveler.yar](data/yara/CAPE/NetTraveler.yar)
- [data/yara/CAPE/NitrogenLoader.yar](data/yara/CAPE/NitrogenLoader.yar)
- [data/yara/CAPE/Rhadamanthys.yar](data/yara/CAPE/Rhadamanthys.yar)
- [data/yara/CAPE/UrsnifV3.yar](data/yara/CAPE/UrsnifV3.yar)
- [data/yara/CAPE/Zloader.yar](data/yara/CAPE/Zloader.yar)

</details>



This page details how YARA rules are compiled, organized, and applied within CAPEv2. It covers the dual rule directory layout, the `File.init_yara()` compilation and caching mechanisms in `lib/cuckoo/common/objects.py`, rule categories, `cape_name` and `cape_type` metadata extraction, in-guest `cape_options` execution control, and YARA-X support.

---

## Purpose and Scope

YARA rules operate across two distinct domains within the CAPEv2 analysis pipeline:
1. **Host-Side Post-Analysis:** Rules located in `data/yara/` and `custom/yara/` are used by processing modules and the `File` class to classify payloads, identify loaders, and trigger configuration parsers via `cape_type` metadata.
2. **Guest-Side Behavioral Analysis:** Rules located in `analyzer/windows/data/yara/` are bundled into the Windows analysis agent to drive built-in debugger breakpoints, anti-evasion bypasses, and memory dumps via `cape_options` metadata.

Sources: [lib/cuckoo/common/objects.py:176-178](), [lib/cuckoo/common/objects.py:438-564](), [data/yara/CAPE/Emotet.yar:1-6]()

---

## Rule Organization and Directory Layout

Post-analysis rules are partitioned into categorized subdirectories under shipped and custom roots:

```
data/yara/           ← Shipped CAPEv2 rule roots
  binaries/
  urls/
  memory/
  CAPE/              ← Family-specific extraction rules (e.g., Emotet.yar, Zloader.yar)
  macro/
  monitor/

custom/yara/         ← Local user-defined overrides (same sub-structure)
  binaries/
  CAPE/
  ...
```

`File.init_yara()` scans both `data/yara/` and `custom/yara/` for each category, collecting all `.yar` and `.yara` files while explicitly skipping any subdirectories named `deprecated`.

In-guest rules reside in a separate tree that is packaged into the analyzer archive:

```
analyzer/windows/data/yara/
  Formbook.yar         ← Anti-hook and bypass definitions
  NitrogenLoader.yar   ← Syscall and AES key extraction rules
  BumbleBee.yar        ← Anti-VM and sleep bypass definitions
  ...
```

Sources: [lib/cuckoo/common/objects.py:438-564](), [data/yara/CAPE/Emotet.yar:1-6](), [analyzer/windows/data/yara/BumbleBee.yar:1-6]()

---

## Rule Categories and Indexing

`File.init_yara()` categorizes rules based on their directory placement. The recognized rule categories and their primary functions are summarized below:

| Category | Target Data / Scope | Primary Processing Role |
|---|---|---|
| `binaries` | General PE/ELF files | General file classification and tagging [lib/cuckoo/common/objects.py:438-564]() |
| `CAPE` | Malware family payloads | Triggers family identification and configuration extraction [lib/cuckoo/common/objects.py:630-653]() |
| `memory` | Process memory dumps | Scanned and serialized to `index_memory.yarc` for Volatility [lib/cuckoo/common/objects.py:532-556]() |
| `urls` | URL strings or artifacts | Network and IOC association [lib/cuckoo/common/objects.py:438-564]() |
| `macro` | Office documents | Macro code pattern detection [lib/cuckoo/common/objects.py:438-564]() |
| `monitor` | Component files | Capemon internal validation [lib/cuckoo/common/objects.py:438-564]() |

Sources: [lib/cuckoo/common/objects.py:438-564](), [lib/cuckoo/common/objects.py:532-556]()

---

## Rule Compilation: `File.init_yara()` and Caching

Rule compilation is handled by class methods on the `File` object (`lib/cuckoo/common/objects.py`). Rules are compiled once per worker process to minimize overhead.

Title: "YARA Rule Compilation and Caching Flow"
```mermaid
graph TD
    sub["lib/cuckoo/common/objects.py"] --> Init["File.init_yara()"]
    Init --> Walk["WalkShallow(data/yara/, custom/yara/)"]
    Walk --> Hash["ComputeSHA256(File.yara_rules_hash)"]
    Hash --> Compile["yara.compile(filepaths=rules)"]
    Compile --> Store["File.yara_rules[category]"]
    Store --> CheckMem{"category == 'memory'?"}
    CheckMem -->|Yes| SaveYarc["SerializeToYarc(index_memory.yarc)"]
    CheckMem -->|No| Finalize["File.yara_initialized = True"]
```
Sources: [lib/cuckoo/common/objects.py:438-564]()

**Cache Invalidation & Class Attributes**
`File.init_yara()` computes a SHA-256 hash over all rule file contents, assigning it to `File.yara_rules_hash` [lib/cuckoo/common/objects.py:445-466](). Failed compilations are tracked via `File.yara_uncompilable` to implement backoff logic [lib/cuckoo/common/objects.py:186]().

| Class Attribute / Method | Type / Signature | Description |
|---|---|---|
| `File.yara_rules` | `dict[str, yara.Rules]` | Compiled YARA rule sets indexed by category name [lib/cuckoo/common/objects.py:176]() |
| `File.yara_rules_hash` | `str` | Combined SHA-256 hash of all compiled rule sources [lib/cuckoo/common/objects.py:177]() |
| `File.yara_initialized` | `bool` | Flag indicating successful rule compilation [lib/cuckoo/common/objects.py:178]() |
| `File.init_yara()` | `classmethod(raise_exception=False)` | Main compilation entry point across categories [lib/cuckoo/common/objects.py:438]() |
| `File.get_yara()` | `(category="binaries", externals=None)` | Executes compiled rules against the file instance [lib/cuckoo/common/objects.py:566]() |

Sources: [lib/cuckoo/common/objects.py:176-187](), [lib/cuckoo/common/objects.py:438-564]()

---

## `cape_name` Extraction and Processing

Post-analysis family attribution relies on the `cape_type` metadata key present in rules under `data/yara/CAPE/`.

Title: "CAPE Name and Configuration Dispatch Flow"
```mermaid
graph TD
    Scan["File.get_yara(category='CAPE')"] --> Match["YaraMatchDictionary"]
    Match --> ExtractMeta["hit.get('meta', {})"]
    ExtractMeta --> CheckType["cape_type = Meta.get('cape_type')"]
    CheckType --> Validate["yara_hit_provides_detection(hit)"]
    Validate -- "Matches payload|config" --> GetName["get_cape_name_from_yara_hit(hit)"]
    GetName --> ConfigParser["DispatchFamilyConfigExtractor"]
```
Sources: [lib/cuckoo/common/objects.py:630-653]()

**Representative Rules with `cape_type`**
- **Emotet**: `cape_type = "Emotet Payload"` [data/yara/CAPE/Emotet.yar:6]()
- **NitrogenLoader**: `cape_type = "NitrogenLoader Loader"` [data/yara/CAPE/NitrogenLoader.yar:6]()
- **BumbleBee**: `cape_type = "BumbleBee Payload"` [data/yara/CAPE/BumbleBee.yar:6]()
- **Zloader**: `cape_type = "Zloader Payload"` [data/yara/CAPE/Zloader.yar:6]()
- **Rhadamanthys**: `cape_type = "Rhadamanthys Payload"` [data/yara/CAPE/Rhadamanthys.yar:6]()

`yara_hit_provides_detection()` inspects the suffix of `cape_type`, and `get_cape_name_from_yara_hit()` extracts the base family name for configuration parsing [lib/cuckoo/common/objects.py:630-653]().

Sources: [lib/cuckoo/common/objects.py:630-653](), [data/yara/CAPE/Emotet.yar:6](), [data/yara/CAPE/NitrogenLoader.yar:6](), [data/yara/CAPE/BumbleBee.yar:6](), [data/yara/CAPE/Zloader.yar:6](), [data/yara/CAPE/Rhadamanthys.yar:6]()

---

## In-Guest `cape_options` Metadata Convention

Rules stored in `analyzer/windows/data/yara/` use the `cape_options` metadata string to configure the runtime behavior of the guest analyzer (such as breakpoints, memory dumps, and anti-evasion bypasses).

**`cape_options` Syntax and Key Reference**
- `bpN`: Defines a breakpoint label (optionally offset, e.g., `bp0=$c2+1`).
- `actionN`: Specifies action to take upon hitting `bpN` (e.g., `action0=string:rcx`, `action0=dump:ecx::64`).
- `hcN`: Hit count threshold before action triggers.
- `count`: Global limit on breakpoint activations (`0` for unlimited).
- `force-sleepskip`: Forces sandbox sleep acceleration.
- `coverage-modules`: Specifies DLL coverage tracking scopes.
- `typestring`: Overrides default rule classification labels.

**Examples from In-Guest Rules**

| Rule File & Name | `cape_options` Metadata String |
|---|---|
| `BumbleBee.yar` (`Bumblebee`) | `cape_options = "bp0=$antivm1+2,bp1=$antivm2+2,bp1=$antivm3+38,action0=jmp,action1=skip,count=0,force-sleepskip=1"` [analyzer/windows/data/yara/BumbleBee.yar:39]() |
| `NitrogenLoader.yar` (`NitrogenLoader`) | `cape_options = "coverage-modules=gdiplus,ntdll-protect=0"` [analyzer/windows/data/yara/NitrogenLoader.yar:6]() |
| `UrsnifV3.yar` (`UrsnifV3`) | `cape_options = "br0=$crypto32_1-48,action1=dump:ebx::eax,bp2=$crypto32_3+50,action2=dump:ebx::eax,bp3=$crypto32_4+11,action3=dump:eax::ecx,typestring=UrsnifV3 Config,count=1"` [analyzer/windows/data/yara/UrsnifV3.yar:6]() |
| `GetTickCountAntiVM.yar` (`GetTickCountAntiVM`) | `cape_options = "bp0=$call_GetTickCount+1,action0=setret:0,count=0"` [analyzer/windows/data/yara/GetTickCountAntiVM.yar:6]() |

Sources: [analyzer/windows/data/yara/BumbleBee.yar:39](), [analyzer/windows/data/yara/NitrogenLoader.yar:6](), [analyzer/windows/data/yara/UrsnifV3.yar:6](), [analyzer/windows/data/yara/GetTickCountAntiVM.yar:6]()

---

## YARA-X Support

CAPEv2 supports YARA-X, the Rust-based rewrite of YARA. The integration detects the availability of the `yara_x` Python module via the `HAVE_YARA_X` flag [lib/cuckoo/common/objects.py:80-87](). When available, matching routines and test harnesses can utilize YARA-X compiled rule sets for high-performance pattern scanning.

Sources: [lib/cuckoo/common/objects.py:80-87]()

---

## Continuous Integration and Rule Quality

Rule sets under `data/yara/` and `analyzer/windows/data/yara/` are validated via CI configuration [.yara-ci.yml:1-5](). Rules with broad heuristics or intentional matching characteristics are explicitly managed in the ignore/false-positive filter list [.yara-ci.yml:6-13]().

- **Accepted Rule Paths**: `data/yara/**.yar`, `analyzer/windows/data/yara/**.yar` [.yara-ci.yml:1-5]()
- **Ignored / FP Rules**: `CobaltStrikeBeacon`, `Emotet`, `NSIS`, `UPX`, `Syscall`, `FormhookB` [.yara-ci.yml:6-13]()

Sources: [.yara-ci.yml:1-13]()

---

# Page: FLARE CAPA Integration

# FLARE CAPA Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analyzer/windows/data/yara/CargoBayLoader.yar](analyzer/windows/data/yara/CargoBayLoader.yar)
- [data/yara/CAPE/CargoBayLoader.yar](data/yara/CAPE/CargoBayLoader.yar)
- [docs/book/src/faq/index.rst](docs/book/src/faq/index.rst)
- [lib/cuckoo/common/integrations/capa.py](lib/cuckoo/common/integrations/capa.py)
- [lib/cuckoo/common/integrations/mitre.py](lib/cuckoo/common/integrations/mitre.py)
- [lib/cuckoo/common/mapTTPs.py](lib/cuckoo/common/mapTTPs.py)
- [modules/reporting/mitre.py](modules/reporting/mitre.py)
- [tests/test_mitre.py](tests/test_mitre.py)
- [utils/community.py](utils/community.py)
- [web/templates/analysis/overview/_mitre.html](web/templates/analysis/overview/_mitre.html)

</details>



This page documents the technical integration of Mandiant's FLARE CAPA (Capability Analysis) framework into CAPEv2's static and dynamic file analysis pipeline `[lib/cuckoo/common/integrations/capa.py:1-15]()`. CAPA detects specific capabilities in executable files through pattern-matching rule evaluations, subsequently mapping these findings to MITRE ATT&CK tactics, techniques, and the Malware Behavior Catalog (MBC).

Sources: `[lib/cuckoo/common/integrations/capa.py:1-15]()`

---

## Architecture and Data Flow

### CAPA Integration Points

The following diagram bridges the "Natural Language Space" (configuration options, directory paths) to the "Code Entity Space" (functions, variables, and modules inside `lib/cuckoo/common/integrations/capa.py` and template files).

Title: "CAPA Data Flow and Integration Architecture"
```mermaid
graph TB
    subgraph Natural_Language_Space
        IntConf["integrations.conf"]
        RulesDir["CUCKOO_ROOT/data/capa-rules/"]
        SigsDir["CUCKOO_ROOT/data/flare-signatures/"]
    end
    
    subgraph Code_Entity_Space
        Init["capa.rules.get_rules()"]
        DetailsFunc["flare_capa_details()"]
        RenderDict["render_capabilities() and render_attack()"]
    end
    
    subgraph Processing_Logic
        StaticInfo["static_file_info()"]
        CapaCheck["HAVE_FLARE_CAPA"]
    end
    
    subgraph Output_Space
        Results["Report Dictionary"]
        WebUI["_mitre.html"]
    end
    
    IntConf --> CapaCheck
    RulesDir --> Init
    SigsDir --> Init
    
    StaticInfo --> CapaCheck
    CapaCheck -->|True| DetailsFunc
    
    DetailsFunc --> RenderDict
    RenderDict --> Results
    Results --> WebUI
```

Sources: `[lib/cuckoo/common/integrations/capa.py:22-95]()`, `[web/templates/analysis/overview/_mitre.html:1-48]()`

---

## Installation, Setup, and Initialization

### Dependency Management

CAPA is integrated into CAPEv2's dependency structure, requiring specific underlying libraries such as `vivisect`, `capa`, and packaging utilities `[lib/cuckoo/common/integrations/capa.py:26-51]()`.

Sources: `[lib/cuckoo/common/integrations/capa.py:26-51]()`

### Rules and Signatures Download

The `flare_capa()` utility function within `utils/community.py` handles automated retrieval of upstream rule repositories and binary signatures `[utils/community.py:36-68]()`.

Title: "Community Script Rule Installation Flow"
```mermaid
graph LR
    subgraph Natural_Language_Space
        CommunityScript["utils/community.py flare_capa()"]
        GitHub1["github.com/mandiant/capa-rules"]
        GitHub2["github.com/mandiant/capa/sigs/"]
        RulesDir["data/capa-rules/"]
        SigsDir["data/flare-signatures/"]
    end

    subgraph Code_Entity_Space
        CapaInit["capa.rules.get_rules()"]
    end
    
    CommunityScript -->|HTTP_GET_zip| GitHub1
    CommunityScript -->|HTTP_GET_sig| GitHub2
    GitHub1 -->|Extract_to| RulesDir
    GitHub2 -->|Save_to| SigsDir
    
    RulesDir --> CapaInit
    SigsDir --> CapaInit
```

The execution flow of `flare_capa()` performs:
1. Downloading CAPA rules zip archives from `https://github.com/mandiant/capa-rules/archive/master.zip` `[utils/community.py:47-52]()`.
2. Extracting and renaming directories to `data/capa-rules` `[utils/community.py:52]()`.
3. Downloading specific signature files (`1_flare_msvc_rtf_32_64.sig`, `2_flare_msvc_atlmfc_32_64.sig`, `3_flare_common_libs.sig`) into `data/flare-signatures` `[utils/community.py:37-41]()`, `[utils/community.py:58-64]()`.

Sources: `[utils/community.py:36-68]()`

### Module Initialization Sequence

The `lib/cuckoo/common/integrations/capa.py` module initialization validates library versions, loads rule sets, and configures global evaluation flags `[lib/cuckoo/common/integrations/capa.py:22-95]()`.

Title: "CAPA Initialization Sequence"
```mermaid
sequenceDiagram
    participant Config as integrations.conf
    participant Init as capa.py Module Init
    participant Rules as capa.rules.get_rules()
    participant Sigs as capa.loader.get_signatures()
    participant Global as HAVE_FLARE_CAPA
    
    Config->>Init: flare_capa.enabled=True
    Init->>Init: Import capa modules
    Init->>Init: Check capa version == 9
    Init->>Rules: get_rules(data/capa-rules)
    Rules-->>Init: RuleSet object
    Init->>Sigs: get_signatures(data/flare-signatures)
    Sigs-->>Init: Signatures
    Init->>Global: Set HAVE_FLARE_CAPA=True
```

1. **Version Checking**: Verifies that `capa_version` matches the expected major version branch (`capa_compatible_version = "9"`) `[lib/cuckoo/common/integrations/capa.py:30-35]()`.
2. **Rule Parsing**: Compiles rules using `capa.rules.get_rules()` `[lib/cuckoo/common/integrations/capa.py:60-63]()`.
3. **Signature Loading**: Assigns `SIGNATURES_PATH_DEFAULT_STRING` and loads binaries via `capa.loader.get_signatures()` `[lib/cuckoo/common/integrations/capa.py:81-85]()`.
4. **Exception Handling**: Catches configuration or parsing exceptions (`InvalidRuleWithPath`, `InvalidRuleSet`, `InvalidRule`) to set `HAVE_FLARE_CAPA = False` safely `[lib/cuckoo/common/integrations/capa.py:65-95]()`.

Sources: `[lib/cuckoo/common/integrations/capa.py:22-95]()`

---

## Execution Flow and Backends

### Static Analysis Integration

CAPA checks execute conditional blocks via `HAVE_FLARE_CAPA` during file ingestion and static processing `[lib/cuckoo/common/integrations/capa.py:22-23]()`.

### Supported Backends

The integration supports distinct backends for capability extraction:
1. **VIV Backend**: Evaluates PE files statically on disk utilizing the `vivisect` disassembly framework. Vivisect logging is suppressed across all internal submodules to reduce noise `[lib/cuckoo/common/integrations/capa.py:52-58]()`.
2. **CAPE Backend**: Utilizes `CapeExtractor` to evaluate rules against runtime telemetry, memory dumps, and behavioral logs generated during sandbox execution.

Sources: `[lib/cuckoo/common/integrations/capa.py:22-58]()`

---

## Capability Detection and Rendering

### Helper Functions

The extraction results are structured into reporting dictionaries using dedicated rendering functions defined in `lib/cuckoo/common/integrations/capa.py`:
- `render_meta()`: Extracts sample identifiers including MD5, SHA1, SHA256 hashes, and file paths `[lib/cuckoo/common/integrations/capa.py:99-103]()`.
- `find_subrule_matches()`: Recursively iterates through AST nodes to identify rule matches that act as subrules, preventing redundant rule presentation `[lib/cuckoo/common/integrations/capa.py:106-131]()`.
- `render_capabilities()`: Aggregates capability matches grouped by their corresponding namespace, appending match counts where applicable `[lib/cuckoo/common/integrations/capa.py:134-163]()`.

Sources: `[lib/cuckoo/common/integrations/capa.py:98-163]()`

---

## MITRE ATT&CK and MBC Mapping

### MITRE ATT&CK Mapping

Mitre ATT&CK metadata integration is handled by `mitre_generate_attck()` inside `lib/cuckoo/common/integrations/mitre.py` `[lib/cuckoo/common/integrations/mitre.py:13-46]()`. This function reads analysis results containing `ttps` entries, groups techniques by signature, and queries enterprise matrices via the `pyattck` library initialized through `init_mitre_attck()` `[lib/cuckoo/common/integrations/mitre.py:49-89]()`.

### Malware Behavior Catalog (MBC) Classification

The `mapTTP()` function inside `lib/cuckoo/common/mapTTPs.py` maps historical TTP references to standardized identifiers using `TTPs.json`, combining them with Malware Behavior Catalog (MBC) classifications grouped by signature `[lib/cuckoo/common/mapTTPs.py:8-49]()`. The reporting module `MITRE_TTPS` invokes this mapping during report generation `[modules/reporting/mitre.py:13-20]()`.

Sources: `[lib/cuckoo/common/integrations/mitre.py:13-46]()`, `[lib/cuckoo/common/integrations/mitre.py:49-89]()`, `[lib/cuckoo/common/mapTTPs.py:8-49]()`, `[modules/reporting/mitre.py:13-20]()`

---

## Web Interface Integration and On-Demand Analysis

### Reporting UI

Analysis reports are rendered via the template `web/templates/analysis/overview/_mitre.html`, which presents MITRE ATT&CK categories, tactic columns, technique codes, descriptions, and corresponding signatures in an expandable card format `[web/templates/analysis/overview/_mitre.html:1-48]()`.

### On-Demand Execution

If `flare_capa.on_demand` is configured in `integrations.conf`, automated background execution during the primary analysis pipeline is skipped, allowing analysts to trigger CAPA on-demand via web endpoints or the REST API `[lib/cuckoo/common/integrations/capa.py:254-259]()`.

Sources: `[web/templates/analysis/overview/_mitre.html:1-48]()`, `[lib/cuckoo/common/integrations/capa.py:254-259]()`

---

## Performance and Error Handling

### Performance Optimizations
- **Disassembler Log Suppression**: Vivisect log levels are adjusted to `INFO` or `CRITICAL` to prevent log bloat during static parsing `[lib/cuckoo/common/integrations/capa.py:52-58]()`.
- **Subrule Filtering**: `find_subrule_matches()` prevents duplicate rendering of hyper-specific subrules already covered by parent signatures `[lib/cuckoo/common/integrations/capa.py:106-131]()`.

### Error Handling
The integration handles extraction exceptions cleanly, guarding against `UnsupportedFormatError`, `EmptyReportError`, and Pydantic validation errors (`ValidationError`) `[lib/cuckoo/common/integrations/capa.py:287-298]()`.

Sources: `[lib/cuckoo/common/integrations/capa.py:52-58]()`, `[lib/cuckoo/common/integrations/capa.py:106-131]()`, `[lib/cuckoo/common/integrations/capa.py:287-298]()`

---

# Page: Web Interface and API

# Web Interface and API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conf/default/web.conf.default](conf/default/web.conf.default)
- [lib/cuckoo/common/web_utils.py](lib/cuckoo/common/web_utils.py)
- [web/analysis/test_visibility.py](web/analysis/test_visibility.py)
- [web/analysis/views.py](web/analysis/views.py)
- [web/apiv2/test_visibility.py](web/apiv2/test_visibility.py)
- [web/apiv2/views.py](web/apiv2/views.py)
- [web/static/css/bootstrap.min.css](web/static/css/bootstrap.min.css)
- [web/submission/views.py](web/submission/views.py)
- [web/templates/analysis/comments/index.html](web/templates/analysis/comments/index.html)
- [web/templates/analysis/index.html](web/templates/analysis/index.html)
- [web/templates/analysis/overview/_info.html](web/templates/analysis/overview/_info.html)
- [web/templates/analysis/search.html](web/templates/analysis/search.html)
- [web/templates/header.html](web/templates/header.html)
- [web/web/settings.py](web/web/settings.py)

</details>



The Web Interface and API layer provides the primary user interaction point for CAPEv2, handling task submission, analysis report display, programmatic access, and advanced hunting workflows. This document covers the high-level architecture, core components, and interaction patterns of the Django-based web application [web/analysis/views.py:1-60]().

For detailed documentation, refer to the child pages:
- [Task Submission](#7.1) — Document submission and apiv2 submission flows, file upload, URL submission, task option parsing
- [Analysis Report Interface](#7.2) — Explain report display views, load_files AJAX system, template structure, lazy-loading architecture
- [REST API](#7.3) — Document apiv2 endpoints, report retrieval, downloads, API key management, throttling, API architecture
- [Search and Filtering](#7.4) — Explain MongoDB/Elasticsearch search integration, filtering, query construction in `lib/cuckoo/common/web_utils.py`
- [Report Data Model](#7.5) — Document report structure, MongoDB document schema, file deduplication, data relationships
- [MCP Server — AI Agent Integration](#7.6) — Document the MCP server exposing CAPEv2 to AI agents: tool registration, auth modes, lean report format
- [Audit Framework](#7.7) — Document `web/audit/` audit framework: audit packages, TestSession/TestRun lifecycle, objectives, web UI
- [Hunt Dashboard and Comparison Views](#7.8) — Document the Hunt dashboard for multi-category indicator clustering and OSINT pivoting, plus analysis comparison views and statistics/dashboard pages

## Architecture Overview

The web interface is built on Django and provides both a browser-based UI and a REST API. It serves as the facade layer over PostgreSQL (task metadata) and MongoDB/Elasticsearch (analysis results), orchestrating data retrieval and presentation without performing analysis itself [web/analysis/views.py:1-60]().

Title: Web Interface Architecture
```mermaid
graph TB
    subgraph "Entry_Points"
        Browser["Browser Clients"]
        APIClient["API Clients (curl, scripts)"]
    end
    
    subgraph "Django_Web_Application"
        subgraph "URL_Routing"
            SubmissionURLs["web/submission/urls.py"]
            AnalysisURLs["web/analysis/urls.py"]
            APIv2URLs["web/apiv2/urls.py"]
            WebURLs["web/web/urls.py"]
        end
        
        subgraph "View_Controllers"
            SubmissionViews["web/submission/views.py"]
            AnalysisViews["web/analysis/views.py"]
            APIv2Views["web/apiv2/views.py"]
        end
        
        subgraph "Business_Logic_Layer"
            WebUtils["lib/cuckoo/common/web_utils.py"]
        end
    end
    
    subgraph "Data_Layer"
        Database["lib/cuckoo/core/database.py"]
        PostgreSQL[("PostgreSQL")]
        MongoDB[("MongoDB")]
        ElasticSearch[("Elasticsearch")]
    end
    
    Browser --> SubmissionURLs
    Browser --> AnalysisURLs
    Browser --> WebURLs
    APIClient --> APIv2URLs
    SubmissionURLs --> SubmissionViews
    AnalysisURLs --> AnalysisViews
    APIv2URLs --> APIv2Views
    WebURLs --> AnalysisViews
    SubmissionViews --> WebUtils
    AnalysisViews --> WebUtils
    APIv2Views --> WebUtils
    WebUtils --> Database
    Database --> PostgreSQL
    WebUtils --> MongoDB
    WebUtils --> ElasticSearch
```
Sources: [web/submission/views.py:26-41](), [web/analysis/views.py:1-60](), [web/apiv2/views.py:1-65](), [lib/cuckoo/common/web_utils.py:1-65](), [web/web/settings.py:30-50]()

## Technology Stack and Security

The web interface uses a layered Django application architecture with robust multitenancy, rate limiting, and authentication backends configured via `conf/default/web.conf.default` and `web/web/settings.py` [web/web/settings.py:1-65]().

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Web Framework | Django | HTTP handling, routing, and templating. |
| API Framework | Django REST Framework | REST API serialization and response handling [web/apiv2/views.py:27-32](). |
| Task Database | PostgreSQL/SQLite | Stores task queue and sample metadata via `TasksMixIn` [web/analysis/views.py:193](). |
| Results Database | MongoDB | Primary storage for analysis reports and behavioral logs [web/analysis/views.py:172-176](). |
| Search Engine | Elasticsearch | Optional backend for full-text search across analysis results [web/analysis/views.py:179-187](). |
| Authentication | Token/Session | Access control for UI and API via `SessionAuthentication` and `ApiKeyAuthentication` [web/apiv2/views.py:28-40](). |

CAPEv2 implements a multitenancy system with visibility levels (`public`, `tenant`, `private`) to isolate data between users [web/submission/views.py:19](). View functions enforce these boundaries using guards like `can_view_task` [web/apiv2/views.py:69]() and `_deny_if_hidden` [web/apiv2/views.py:54-71](). Rate limiting is managed via `rps` and `rpm` configurations in `web.conf` [lib/cuckoo/common/web_utils.py:67-69]().

Title: Security and Tenancy Enforcement Architecture
```mermaid
graph TB
    subgraph "Request_Flow"
        Req["Incoming HTTP Request"] --> Auth["ApiKeyAuthentication / SessionAuthentication<br/>web/apiv2/views.py"]
    end

    subgraph "Authorization_Guards"
        Auth --> CheckTask["_deny_if_hidden()<br/>web/apiv2/views.py"]
        Auth --> CheckSample["_deny_by_hash()<br/>web/apiv2/views.py"]
        CheckTask --> ViewPerm["can_view_task()<br/>web/tenancy_optional.py"]
        CheckSample --> SamplePerm["can_view_sample()<br/>web/tenancy_optional.py"]
    end

    subgraph "Database_Access"
        ViewPerm --> DB["Database()<br/>lib/cuckoo/core/database.py"]
        SamplePerm --> DB
    end

    subgraph "Test_Enforcement"
        TestView["test_routed_task_view_enforces_visibility<br/>web/apiv2/test_visibility.py"]
        TestFeed["test_aggregate_feed_filters_by_viewer<br/>web/apiv2/test_visibility.py"]
    end
```
Sources: [web/analysis/views.py:172-193](), [lib/cuckoo/common/web_utils.py:67-167](), [web/apiv2/views.py:28-40](), [web/apiv2/test_visibility.py:118-130](), [web/web/settings.py:160-190]()

## Task Submission

Task submission can be initiated through multi-tab web forms [web/templates/header.html:15]() or programmatic REST API requests. Both submission pathways converge on shared utility functions in `lib/cuckoo/common/web_utils.py` to process options, parse analysis packages, and queue tasks in the underlying database [web/submission/views.py:26-41]().

For details on file uploads, URL submission, APIv2 submission flows, and task option parsing, see [Task Submission](#7.1).
Sources: [web/submission/views.py:26-41](), [web/templates/header.html:1-76]()

## Analysis Report Interface

The report interface organizes extensive behavioral, static, and network analysis results using a responsive, tab-based layout [web/templates/analysis/index.html:1-36](). To maintain high performance with large reports, the UI implements an AJAX-driven `load_files` system and lazy-loading architecture for payloads, procdumps, and process memory views [web/analysis/views.py:49]().

For details on report display views, template structures, and lazy-loading components, see [Analysis Report Interface](#7.2).
Sources: [web/analysis/views.py:49](), [web/templates/analysis/index.html:1-127]()

## REST API (v2)

CAPEv2 exposes a comprehensive REST API (`apiv2`) for automation, report retrieval, file downloads, and task management. Authentication is handled seamlessly via API keys or session credentials, with built-in request throttling and strict multi-tenant boundary checks [web/apiv2/views.py:28-40](). 

For endpoint specifications, report retrieval methods, and API key management, see [REST API](#7.3).
Sources: [web/apiv2/views.py:28-40](), [web/apiv2/views.py:137-143]()

## Search and Filtering

Search capabilities span across MongoDB document collections and Elasticsearch indices [web/analysis/views.py:172-187](). Query construction and filtering logic are centralized in `lib/cuckoo/common/web_utils.py` to support complex criteria such as hash lookups, behavioral indicators, and tag-based filtering [lib/cuckoo/common/web_utils.py:49]().

For details on query construction and database integration, see [Search and Filtering](#7.4).
Sources: [lib/cuckoo/common/web_utils.py:49](), [web/analysis/views.py:172-187]()

## Report Data Model

The report data model defines how analysis results are structured within MongoDB document schemas [web/analysis/views.py:172-176](). It handles complex data relationships, file deduplication, process trees, and artifacts extracted during post-processing [lib/cuckoo/core/database.py:1-50]().

For document schemas and data relationship details, see [Report Data Model](#7.5).
Sources: [web/analysis/views.py:172-176](), [lib/cuckoo/core/database.py:1-50]()

## MCP Server — AI Agent Integration

CAPEv2 includes a Model Context Protocol (MCP) server that exposes sandbox capabilities directly to AI agents [web/analysis/views.py:1-60](). It provides tool registration, authentication modes, and a lean report formatting structure optimized for LLM context windows.

For integration details and tool definitions, see [MCP Server — AI Agent Integration](#7.6).
Sources: [web/analysis/views.py:1-60]()

## Audit Framework

The web audit framework (`web/audit/`) provides automated regression testing and validation of web interface views and API endpoints [web/analysis/views.py:1-60](). It manages `TestSession` and `TestRun` lifecycles to ensure stability across releases.

For audit package layouts and test execution flows, see [Audit Framework](#7.7).
Sources: [web/analysis/views.py:1-60]()

## Hunt Dashboard and Comparison Views

The Hunt dashboard and analysis comparison modules enable multi-category indicator clustering, OSINT pivoting, and side-by-side behavioral comparison of multiple analysis runs. The `web.conf` setting `hunt.enabled` controls the visibility of the Hunt dashboard [web/web/settings.py:40]().

For configuration and dashboard views, see [Hunt Dashboard and Comparison Views](#7.8).
Sources: [web/analysis/views.py:53](), [web/web/settings.py:40]()

---

# Page: Task Submission

# Task Submission

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analyzer/windows/modules/packages/one.py](analyzer/windows/modules/packages/one.py)
- [analyzer/windows/modules/packages/xslt.py](analyzer/windows/modules/packages/xslt.py)
- [conf/default/reporting.conf.default](conf/default/reporting.conf.default)
- [docs/book/src/_images/screenshots/login_error_user_usersprofile.png](docs/book/src/_images/screenshots/login_error_user_usersprofile.png)
- [docs/book/src/installation/host/gcs.rst](docs/book/src/installation/host/gcs.rst)
- [docs/book/src/usage/interactive_desktop.rst](docs/book/src/usage/interactive_desktop.rst)
- [docs/book/src/usage/packages.rst](docs/book/src/usage/packages.rst)
- [docs/book/src/usage/submit.rst](docs/book/src/usage/submit.rst)
- [docs/book/src/usage/web.rst](docs/book/src/usage/web.rst)
- [extra/guac related/nginx-site-config.txt](extra/guac related/nginx-site-config.txt)
- [lib/cuckoo/common/gcp.py](lib/cuckoo/common/gcp.py)
- [lib/cuckoo/common/quarantine.py](lib/cuckoo/common/quarantine.py)
- [modules/reporting/gcs.py](modules/reporting/gcs.py)
- [utils/gcp_pubsub_service.py](utils/gcp_pubsub_service.py)
- [utils/submit.py](utils/submit.py)
- [web/static/js/htmx.min.js](web/static/js/htmx.min.js)
- [web/static/js/response-targets.js](web/static/js/response-targets.js)
- [web/templates/base.html](web/templates/base.html)
- [web/templates/submission/complete.html](web/templates/submission/complete.html)
- [web/templates/submission/index.html](web/templates/submission/index.html)
- [web/templates/submission/remote_status.html](web/templates/submission/remote_status.html)
- [web/templates/submission/status.html](web/templates/submission/status.html)
- [web/web/middleware/__init__.py](web/web/middleware/__init__.py)
- [web/web/middleware/disable_auth_in_local.py](web/web/middleware/disable_auth_in_local.py)

</details>



## Purpose and Scope
This page documents the mechanisms by which CAPEv2 accepts analysis tasks. It covers the web interface, REST API v2 submission flows, file upload handling, URL submission, task option parsing, and the underlying logic for multitenancy and visibility stamping.

Sources: [web/templates/submission/index.html:1](), [utils/submit.py:33-100](), [docs/book/src/usage/submit.rst:1-138]()

---

## Overview

Task submission serves as the entry point for all analysis work within CAPEv2. The platform supports submitting files, URLs, PCAPs, and hashes for third-party downloading services. Once submitted, the system creates a task record in the PostgreSQL database with a `pending` status, which is subsequently picked up by the core scheduler.

The primary entry points are implemented across the web and API layers:

| Interface | URL Path | Implementation |
|---|---|---|
| Web UI Submission | `/submission/` | `web/templates/submission/index.html` [web/templates/submission/index.html:1-127]() |
| CLI Submission Utility | CLI / `submit.py` | `utils/submit.py` [utils/submit.py:33-117]() |
| REST API v2 File | `/apiv2/tasks/create/file/` | REST API v2 endpoints [docs/book/src/usage/web.rst:43-55]() |
| REST API v2 URL | `/apiv2/tasks/create/url/` | REST API v2 endpoints [docs/book/src/usage/web.rst:43-55]() |

Sources: [web/templates/submission/index.html:1-127](), [utils/submit.py:33-117](), [docs/book/src/usage/web.rst:43-55]()

---

## Web Submission Logic

The submission interface handles both rendering the submission form via GET and processing submitted parameters via POST. The template `web/templates/submission/index.html` provides navigation tabs for various submission vectors, such as files, URLs, download-and-execute (`dlnexec`), PCAPs, and static analysis [web/templates/submission/index.html:14-66]().

### Package and Environment Discovery
When rendering the submission interface, the system prepares the environment through several steps:
1. **Package Discovery**: Scanning analyzer package directories and utilizing package definitions [docs/book/src/usage/packages.rst:1-12]().
2. **Machine Listing**: Retrieving available virtual machines and execution targets.
3. **Tag Aggregation**: Loading available VM tags for targeted analysis routing [docs/book/src/usage/submit.rst:49]().

### POST Processing Flow
Upon receiving a POST request, the submission view logic executes the sequence: parsing parameters, handling sample files, registering tasks via database helpers, and redirecting users to completion or status views [web/templates/submission/status.html:1-83]().

Sources: [web/templates/submission/index.html:14-66](), [docs/book/src/usage/packages.rst:1-12](), [docs/book/src/usage/submit.rst:49](), [web/templates/submission/status.html:1-83]()

---

## Submission Flow Diagram

The following diagram traces the pathway from a user interaction in the browser through views and parsing utilities down to database task record creation using specific codebase symbols and routing functions.

Title: "Web Submission and Database Insertion Flow"
```mermaid
sequenceDiagram
    participant User as "User_Browser"
    participant View as "web.templates.submission.index.html"
    participant SubmitScript as "utils.submit.submit_file"
    participant DB as "lib.cuckoo.core.database.Database"
    participant PG as "PostgreSQL_tasks_table"

    User->>View: "POST_/submission/"
    View->>SubmitScript: "submit_file(db, file_path, ...)"
    
    alt "File_Submission"
        SubmitScript->>DB: "demux_sample_and_add_to_db"
        DB->>PG: "INSERT INTO tasks (target, category='file', status='pending')"
    else "URL_Submission"
        SubmitScript->>DB: "add_url(url, **kwargs)"
        DB->>PG: "INSERT INTO tasks (target, category='url', status='pending')"
    end
    
    PG-->>DB: "task_id"
    DB-->>SubmitScript: "task_ids, extra_details"
    SubmitScript-->>View: "task_ids"
    View-->>User: "Redirect_to_Status"
```
Sources: [web/templates/submission/index.html:1](), [utils/submit.py:33-100](), [web/templates/submission/status.html:1-44]()

---

## Task Option Parsing

Options govern runtime execution parameters for both the behavioral monitor (`capemon.dll`) and the guest agent. They are stored as comma-separated key-value pairs within the task record.

### UI to Option Mapping
The web interface maps high-level feature checkboxes to internal configuration options:

| UI Feature | Internal Option String | Purpose |
|---|---|---|
| **Interactive** | `interactive=1, nohuman=yes` | Enables remote control (Guacamole) while suppressing automated interaction [web/templates/submission/status.html:62-75](). |
| **Arguments** | `arguments=...` | Command line arguments passed to the initial process [docs/book/src/usage/submit.rst:125](). |
| **Filename** | `filename=...` | Rename the sample file within the guest environment [docs/book/src/usage/submit.rst:121](). |
| **Appdata** | `appdata=1` | Run the executable from the `AppData` path instead of `Temp` [docs/book/src/usage/submit.rst:126](). |
| **Password** | `password=...` | Password for archive extraction or protected Office documents [docs/book/src/usage/submit.rst:128](). |

### The Option Parsing Mechanism
Option parsers extract and validate options from payloads. They handle type coercion, default values, TLP labels, tagging, and multitenancy scoping [docs/book/src/usage/submit.rst:114-138]().

Sources: [web/templates/submission/status.html:62-75](), [docs/book/src/usage/submit.rst:114-138]()

---

## REST API v2 Submission

The REST API provides programmatic task creation endpoints backed by the same core logic as the CLI and web UI, returning structured JSON responses [utils/submit.py:123-132]().

### API Entity Mapping
The following diagram illustrates how submission functions map to underlying helper functions and database operations using function and class definitions from `utils/submit.py` and database classes.

Title: "API and CLI Submission Mapping to Code Entities"
```mermaid
flowchart LR
    subgraph Submission_Utilities ["utils.submit"]
        SF["submit_file"] --> STF["store_temp_file"]
        SF --> DSADB["demux_sample_and_add_to_db"]
    end

    subgraph DB_Layer ["lib.cuckoo.core.database.Database"]
        DSADB --> DB_Insert["Database.add_path / demux_sample_and_add_to_db"]
    end

    DB_Insert --> T_Table["PostgreSQL_tasks_table"]
```
Sources: [utils/submit.py:33-100]()

### Static Extraction API
The static task creation capability enables submitting files purely for static analysis and configuration extraction without initializing a guest VM:
* Validates that the static extraction feature is enabled in configuration.
* Sets appropriate flags (`static=1`, `only_extraction=True`) during sample ingestion.
* Bypasses `Machinery` allocation while routing the sample through the CAPE static parsing pipeline.

Sources: [utils/submit.py:33-100]()

---

## Multitenancy and Visibility Stamping

When multitenancy is active, every submission is stamped with a tenant identifier, user identifier, and a visibility level (`public`, `tenant`, or `private`).

### Visibility Levels
* **Private**: Restricted to the owner and administrators.
* **Tenant**: Accessible to all members within the same tenant.
* **Public**: Viewable by any authenticated user.

### Database and Report Synchronization
To ensure consistency across SQL metadata and NoSQL reports:
1. **SQL Stamping**: The database layer records tenancy attributes within the `tasks` table [utils/submit.py:82-99]().
2. **Report Stamping**: Reporting modules embed tenancy information into report structures [modules/reporting/gcs.py:41-43]().
3. **Security Gates**: Enforced via decorators and utility checks across web and API layers.

Sources: [utils/submit.py:82-99](), [modules/reporting/gcs.py:41-43]()

---

## File Upload Handling and Demuxing

File submissions rely on a demultiplexing pattern managed through task processing functions and database helpers:
1. **Temporary Storage**: Files are written to temporary locations using safe file utilities [utils/submit.py:77-80]().
2. **Demuxing & Archives**: Archives are inspected and unpacked using extraction engines to extract individual payloads [utils/submit.py:84-99]().
3. **Database Integration**: Computes cryptographic hashes, registers entries in the samples table to avoid duplication, and creates pending task entries [utils/submit.py:58-65]().

Sources: [utils/submit.py:33-116]()

---

# Page: Analysis Report Interface

# Analysis Report Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analyzer/windows/bin/signtool.exe](analyzer/windows/bin/signtool.exe)
- [data/html/sections/calltables.html](data/html/sections/calltables.html)
- [data/html/sections/signatures.html](data/html/sections/signatures.html)
- [modules/reporting/reporthtml.py](modules/reporting/reporthtml.py)
- [web/analysis/templatetags/analysis_tags.py](web/analysis/templatetags/analysis_tags.py)
- [web/analysis/templatetags/key_tags.py](web/analysis/templatetags/key_tags.py)
- [web/analysis/urls.py](web/analysis/urls.py)
- [web/static/css/style.css](web/static/css/style.css)
- [web/templates/analysis/CAPE/index.html](web/templates/analysis/CAPE/index.html)
- [web/templates/analysis/admin/index.html](web/templates/analysis/admin/index.html)
- [web/templates/analysis/behavior/_processes.html](web/templates/analysis/behavior/_processes.html)
- [web/templates/analysis/debugger/index.html](web/templates/analysis/debugger/index.html)
- [web/templates/analysis/dropped/index.html](web/templates/analysis/dropped/index.html)
- [web/templates/analysis/failed_processing.html](web/templates/analysis/failed_processing.html)
- [web/templates/analysis/generic/_pe.html](web/templates/analysis/generic/_pe.html)
- [web/templates/analysis/memory/index.html](web/templates/analysis/memory/index.html)
- [web/templates/analysis/network/_cif.html](web/templates/analysis/network/_cif.html)
- [web/templates/analysis/network/index.html](web/templates/analysis/network/index.html)
- [web/templates/analysis/overview/_reports.html](web/templates/analysis/overview/_reports.html)
- [web/templates/analysis/overview/_screenshots.html](web/templates/analysis/overview/_screenshots.html)
- [web/templates/analysis/overview/_signatures.html](web/templates/analysis/overview/_signatures.html)
- [web/templates/analysis/overview/index.html](web/templates/analysis/overview/index.html)
- [web/templates/analysis/procdump/index.html](web/templates/analysis/procdump/index.html)
- [web/templates/analysis/procmemory/index.html](web/templates/analysis/procmemory/index.html)
- [web/templates/analysis/report.html](web/templates/analysis/report.html)
- [web/templates/analysis/strace/_processes.html](web/templates/analysis/strace/_processes.html)

</details>



## Purpose and Scope

This document details the web interface system responsible for rendering completed analysis reports in CAPEv2. It covers the Django-based view controllers (`views.report`, `views.load_files`, `views.chunk`), the HTMX-driven `load_files` AJAX lazy-loading system, process behavior chunking and pagination, template organization, custom template tags (`web/analysis/templatetags/analysis_tags.py`), and frontend multitenancy/visibility controls.

For task submission workflows, see [Task Submission](7.1). For REST API equivalents of report retrieval, see [REST API](7.3). For the underlying MongoDB document schema, see [Report Data Model](7.5).

Sources: [web/analysis/urls.py:9-51](), [web/templates/analysis/report.html:1-161](), [web/analysis/templatetags/analysis_tags.py:1-219]()

## Report Display Architecture

The analysis report system relies on a hybrid server-side rendering and client-side HTMX lazy-loading architecture to handle potentially massive reports (containing thousands of API calls, memory maps, and network flows) without exhausting memory or blocking the browser DOM.

### Report Display Architecture Diagram
```mermaid
graph TB
    subgraph "BrowserSpace"
        UserBrowser["UserBrowser"]
        ReportHTML["report.html<br/>web/templates/analysis/report.html"]
        TabContent["TabContentDivs"]
        HtmxHandler["HTMXEngine<br/>hx-get, hx-target, hx-trigger"]
    end

    subgraph "DjangoViewsSpace"
        ReportView["views.report()<br/>web/analysis/views.py"]
        LoadFilesView["views.load_files()<br/>web/analysis/urls.py:13"]
        ChunkView["views.chunk()<br/>web/analysis/urls.py:23"]
    end

    subgraph "DataSourcesSpace"
        PostgreSQL["PostgreSQLTasksMixIn<br/>TaskMetadata"]
        MongoDB["MongoDBAnalysisCollection<br/>ReportData"]
        FileSystem["FileSystemStorage<br/>storage/analyses/{task_id}/"]
    end

    UserBrowser -->|"GET /analysis/{task_id}/"| ReportView
    ReportView --> PostgreSQL
    ReportView --> MongoDB
    ReportView --> ReportHTML
    ReportHTML --> UserBrowser

    UserBrowser -->|"Tab Click:<br/>GET /analysis/load_files/{task_id}/{category}/"| LoadFilesView
    LoadFilesView --> MongoDB
    LoadFilesView --> FileSystem
    LoadFilesView --> TabContent
    TabContent --> HtmxHandler
    HtmxHandler --> UserBrowser
    
    UserBrowser -->|"Pagination/Chunk:<br/>GET /analysis/chunk/{task_id}/{pid}/{pagenum}/"| ChunkView
    ChunkView --> MongoDB
```
Sources: [web/templates/analysis/report.html:35-161](), [web/analysis/urls.py:9-51]()

## Initial Report View

The `report()` view function serves as the primary entry point for viewing an analysis [web/analysis/urls.py:12](). It fetches task metadata from PostgreSQL and retrieves the analysis document summary from MongoDB, constructing the parent tab shell (`report.html`) [web/templates/analysis/report.html:1-124]().

### Initial Report Sequence Diagram
```mermaid
sequenceDiagram
    participant Browser as UserBrowser
    participant report as "views.report()<br/>web/analysis/urls.py:12"
    participant DB as "Database<br/>lib/cuckoo/core/database.py"
    participant Mongo as "MongoDB/Elasticsearch"
    participant Template as "report.html<br/>web/templates/analysis/report.html"

    Browser->>report: GET /analysis/{task_id}/
    report->>DB: view_task(task_id)
    DB-->>report: Task object
    report->>Mongo: Fetch analysis summary (info, payloads, counts)
    Mongo-->>report: Analysis document
    report->>Template: render(request, "analysis/report.html", context)
    Template-->>Browser: HTML frame with empty container divs
```
Sources: [web/templates/analysis/report.html:1-124](), [web/analysis/urls.py:12]()

## AJAX Lazy-Loading System (HTMX Architecture)

To prevent large payloads or extensive behavioral logs from slowing down initial page loads, CAPEv2 leverages HTMX attributes (`hx-get`, `hx-target`, `hx-trigger="click once"`) directly within navigation tab declarations in `report.html` [web/templates/analysis/report.html:89-161]().

When a user clicks a tab for the first time, HTMX triggers an asynchronous GET request against `/analysis/load_files/{task_id}/{category}/`, fetching the specific HTML fragment and injecting it directly into the target DOM container [web/analysis/urls.py:13](), [web/templates/analysis/report.html:97-135]().

### Lazy-Loading Sequence Diagram
```mermaid
sequenceDiagram
    participant Browser as UserBrowser
    participant Htmx as "HTMX Runtime"
    participant LoadFiles as "views.load_files()<br/>web/analysis/urls.py:13"
    participant Mongo as "MongoDB Database"
    participant TargetDiv as "TabPaneElement"

    Browser->>Htmx: Click Tab (e.g. Behavioral Analysis)
    Htmx->>Htmx: Check hx-trigger="click once" constraint
    alt First Click
        Htmx->>LoadFiles: GET /analysis/load_files/{task_id}/{category}/
        LoadFiles->>Mongo: Query category subset (behavior, network, dropped, procmemory, CAPE)
        Mongo-->>LoadFiles: Sub-document data
        LoadFiles-->>Htmx: HTML Fragment (e.g. analysis/behavior/index.html)
        Htmx->>TargetDiv: Inject HTML Content
    end
    Htmx->>Browser: Render Active Tab Panel
```

**Supported Lazy-Loaded Categories**
* `behavior`: Process tree and API call sequences [web/templates/analysis/report.html:116-123]()
* `network`: Network traffic, hosts, DNS, and protocol tabs [web/templates/analysis/report.html:127-134]()
* `dropped`: Dropped files extraction list [web/templates/analysis/report.html:139-146]()
* `procmemory`: Process memory maps and full dumps [web/templates/analysis/report.html:150-157]()
* `CAPE`: Payloads and malware configurations [web/templates/analysis/overview/index.html:8-88]()
* `strace` / `tracee`: Linux behavioral telemetry [web/templates/analysis/report.html:96-113]()

Sources: [web/templates/analysis/report.html:89-161](), [web/analysis/urls.py:9-51]()

## Process Behavior Pagination and Chunking

Behavioral API logs can exceed tens of thousands of records per process. CAPEv2 chunks these logs into pages of 100 calls per chunk via the `/analysis/chunk/{task_id}/{pid}/{pagenum}/` endpoint [web/analysis/urls.py:23](). 

The frontend uses asynchronous chunk loading functions (`load_chunk`) defined in `_processes.html` to fetch specific pages on demand [web/templates/analysis/behavior/_processes.html:28-49](). Filtered API calls are also supported via `load_filtered_chunk()` interacting with `/analysis/filtered/{task_id}/{pid}/{category}/{apilist}/{caller}/{tid}/` [web/templates/analysis/behavior/_processes.html:76-92]().

### Process Chunking Architecture
```mermaid
graph TD
    subgraph "ProcessViewJS"
    LoadChunk["load_chunk(pid, pagenum)<br/>_processes.html:28"]
    GetChunkURL["GET /analysis/chunk/{task_id}/{pid}/{pagenum}/"]
    LoadCallback["jQuery .load() callback"]
    PaginationBar["paginationbar()<br/>_processes.html:3"]
    end

    LoadChunk --> GetChunkURL
    GetChunkURL --> LoadCallback
    LoadCallback --> PaginationBar
    PaginationBar -->|"Render chunk table"| TargetDiv["div.calltable"]
```
Sources: [web/templates/analysis/behavior/_processes.html:2-108](), [web/analysis/urls.py:23]()

## Multitenancy and Visibility Controls

Reports containing sensitive or tenant-restricted data feature a visibility toggle dropdown (`report_visibility`) when `can_toggle_visibility` is enabled [web/templates/analysis/report.html:3-11](). Changing the selection fires a `PATCH` request to `/apiv2/tasks/visibility/{tid}/` via `setReportVisibility()` with a JSON payload containing the new visibility choice [web/templates/analysis/report.html:13-31]().

Sources: [web/templates/analysis/report.html:3-33]()

## Template Organization and Custom Tags

Report rendering relies on a hierarchical template structure under `web/templates/analysis/` and extensive custom template filters and tags defined in `web/analysis/templatetags/analysis_tags.py`.

### Template Components
* `report.html`: Main container shell with TLP banner, visibility toggle, and HTMX tab bar [web/templates/analysis/report.html:1-161]()
* `overview/index.html`: Quick overview dashboard containing config blocks and file hashes [web/templates/analysis/overview/index.html:1-88]()
* `CAPE/index.html`: Extracted payload download manager [web/templates/analysis/CAPE/index.html:1-21]()
* `procmemory/index.html`: Process memory mapping, address space dumps, and Yara matches [web/templates/analysis/procmemory/index.html:1-114]()
* `procdump/index.html`: Process dump archive manager [web/templates/analysis/procdump/index.html:1-14]()
* `dropped/index.html`: Dropped file downloads [web/templates/analysis/dropped/index.html:1-22]()
* `admin/index.html`: Administrative panel displaying task metadata, Mongo IDs, and task/user deletion controls [web/templates/analysis/admin/index.html:1-110]()

### Key Template Filters & Tags
* `mongo_id`: Extracts MongoDB `_id` values from document dicts [web/analysis/templatetags/analysis_tags.py:60-71]()
* `get_item`: Safe dictionary key retrieval [web/analysis/templatetags/analysis_tags.py:80-82]()
* `get_detection_by_pid`: Renders process-to-detection mappings with search links [web/analysis/templatetags/analysis_tags.py:88-99]()
* `can_delete_task`: Template gate checking if a user has permission to delete a task [web/analysis/templatetags/analysis_tags.py:23-39]()
* `flare_capa_capability` / `flare_capa_attck` / `flare_capa_mbc`: Formats FLARE CAPA JSON outputs into HTML tables for capabilities, MITRE ATT&CK tactics, and MBC objectives [web/analysis/templatetags/analysis_tags.py:132-219]()

Sources: [web/templates/analysis/report.html:1-161](), [web/templates/analysis/overview/index.html:1-88](), [web/templates/analysis/CAPE/index.html:1-21](), [web/templates/analysis/procmemory/index.html:1-114](), [web/templates/analysis/procdump/index.html:1-14](), [web/templates/analysis/dropped/index.html:1-22](), [web/templates/analysis/admin/index.html:1-110](), [web/analysis/templatetags/analysis_tags.py:17-219]()

## Visual Styling and Indicators

Styling rules in `web/static/css/style.css` govern dark-mode layout, API category color-coding (e.g., filesystem, registry, process, network, threading, crypto), and Traffic Light Protocol (TLP) banner alerts (`alert-tlp_green`, `alert-tlp_amber`, `alert-tlp_red`) [web/static/css/style.css:1-362]().

Sources: [web/static/css/style.css:1-362](), [web/templates/analysis/report.html:52-87]()

---

# Page: REST API

# REST API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conf/default/api.conf.default](conf/default/api.conf.default)
- [data/yara/readme.md](data/yara/readme.md)
- [docs/book/src/installation/upgrade.rst](docs/book/src/installation/upgrade.rst)
- [docs/book/src/usage/api.rst](docs/book/src/usage/api.rst)
- [tests/test_migration_tenant_visibility.py](tests/test_migration_tenant_visibility.py)
- [utils/db_migration/versions/3_add_tenant_visibility.py](utils/db_migration/versions/3_add_tenant_visibility.py)
- [web/apiv2/throttling.py](web/apiv2/throttling.py)
- [web/apiv2/urls.py](web/apiv2/urls.py)
- [web/templates/apiv2/index.html](web/templates/apiv2/index.html)
- [web/users/admin.py](web/users/admin.py)
- [web/users/migrations/0001_initial.py](web/users/migrations/0001_initial.py)
- [web/users/models.py](web/users/models.py)
- [web/users/test_admin.py](web/users/test_admin.py)
- [web/web/urls.py](web/web/urls.py)
- [web/web/views.py](web/web/views.py)

</details>



This page documents the CAPEv2 REST API (APIv2), covering its Django REST Framework (DRF) architecture, endpoint routing, report retrieval, file downloads, API key management, throttling mechanisms, and multitenancy security guards. The REST API serves as the primary programmatic integration boundary for automation clients, distributed nodes, and user interfaces.

---

## 1. API Architecture and Request Flow

The REST API layer acts as an integration interface between external automation clients and CAPE's core database and analysis engine. Requests are received by Django, authenticated, evaluated against multitenancy security guards, and dispatched to shared utility functions in `lib/cuckoo/common/web_utils.py` or database interfaces in `lib/cuckoo/core/database.py`.

### Diagram: API Request Dispatch

```mermaid
graph TB
    Client["ClientHTTPRequest"] -- "POST /apiv2/tasks/create/file/" --> Urls["web/apiv2/urls.py"]
    Urls -- "routes" --> ViewFunc["apiv2.views.tasks_create_file"]
    ViewFunc -- "validates" --> Guard["apiv2.views._deny_if_hidden"]
    ViewFunc -- "calls" --> WebUtils["lib.cuckoo.common.web_utils.process_new_task_files"]
    WebUtils -- "writes" --> Db["lib.cuckoo.core.database.Database"]
    Db -- "persists" --> SqlStore["PostgreSQL/SQLite TasksMixIn"]
    ViewFunc -- "returns" --> JsonResp["rest_framework.response.Response"]

    subgraph "Code Entity Space"
        Urls
        ViewFunc
        Guard
        WebUtils
        Db
        SqlStore
    end
```

Sources: `web/apiv2/urls.py:11-87`(), `conf/default/api.conf.default:1-10`()

---

## 2. Authentication and API Key Management

Authentication and token management govern access control for API clients and user sessions.

### Authentication Mechanisms
- **ApiKeyAuthentication**: CAPE utilizes `ApiKeyAuthentication` imported from `apikey.authentication` to validate incoming `Authorization: Token <key>` request headers [web/apiv2/urls.py:11-87]().
- **API Key Management URLs**: Per-user API key creation, listing, and revocation endpoints are mounted under `/accounts/api-keys/` via `apikey.urls` in the main routing configuration [web/web/urls.py:39-42]().
- **Token Generation**: Operators can generate user authorization tokens via Django management commands or programmatically via the token auth endpoint `api-token-auth/` [docs/book/src/usage/api.rst:15-34]().

Sources: `web/web/urls.py:39-42`(), `docs/book/src/usage/api.rst:15-34`()

---

## 3. Throttling and Rate Limiting

The API implements rate limiting via custom rate throttling classes and configuration parameters defined in `conf/default/api.conf.default` and `web/apiv2/throttling.py`.

- **Configuration Defaults**: Global and endpoint-specific rates (Requests Per Second `rps` and Requests Per Minute `rpm`) are configured in `conf/default/api.conf.default` (e.g., `default_user_ratelimit = 5/m`) [conf/default/api.conf.default:1-10]().
- **Subscription Throttling**: The `SubscriptionRateThrottle` class [web/apiv2/throttling.py:12-15]() inspects `request.user.userprofile.subscription` [web/apiv2/throttling.py:32-34]() to enforce dynamic per-user rate limits, while granting staff users unrestricted access [web/apiv2/throttling.py:28-30]().
- **Rate Limit Exception Handling**: When limits are exceeded, views raise `Ratelimited`, which is caught by `web/web/views.py` to return an HTTP 429 status code with the configured error message [web/web/views.py:13-16]().

### Diagram: Throttling & Rate Limiting Pipeline

```mermaid
graph TD
    Request["HttpRequest"] -- "Inspects User" --> Throttle["web/apiv2/throttling.SubscriptionRateThrottle"]
    Throttle -- "is_staff?" --> StaffCheck{"Yes"}
    StaffCheck -- "Allow" --> Pass["Request Handled"]
    Throttle -- "Check Subscription" --> SubCheck["UserProfile.subscription"]
    SubCheck -- "Exceeds limit" --> Fail["Throw Ratelimited"]
    Fail -- "Caught by" --> Handler["web/web/views.handler403"]
    Handler -- "HTTP 429" --> ErrResp["Response 429 Too Many Requests"]

    subgraph "Throttling Code Space"
        Throttle
        SubCheck
        Handler
    end
```

Sources: `conf/default/api.conf.default:1-10`(), `web/apiv2/throttling.py:1-61`(), `web/web/views.py:13-16`()

---

## 4. Task Submission Endpoints

Submission endpoints allow automated clients to enqueue new analysis jobs across multiple target categories.

| Endpoint Route | View Function | Description |
| :--- | :--- | :--- |
| `/apiv2/tasks/create/file/` | `tasks_create_file` | Submits binary file payloads for dynamic analysis [web/apiv2/urls.py:16]() |
| `/apiv2/tasks/create/url/` | `tasks_create_url` | Submits a target URL for browser or network analysis [web/apiv2/urls.py:18]() |
| `/apiv2/tasks/create/dlnexec/` | `tasks_create_dlnexec` | Downloads a payload from a URL and executes it [web/apiv2/urls.py:19]() |
| `/apiv2/tasks/create/download_services/` | `tasks_download_services` | Pulls samples from third-party services like VirusTotal or MalwareBazaar [web/apiv2/urls.py:20]() |
| `/apiv2/tasks/create/static/` | `tasks_create_static` | Performs static extraction only without provisioning a virtual machine [web/apiv2/urls.py:21]() |

Sources: `web/apiv2/urls.py:16-21`()

---

## 5. Report Retrieval and Artifact Downloads

The API exposes granular endpoints to fetch analysis reports, logs, and raw binary artifacts.

### Report Retrieval
`GET /apiv2/tasks/get/report/<task_id>/<report_format>/`
- **Function**: `tasks_report` [web/apiv2/urls.py:42-44]()
- **Central Mode Integration**: Routes per-task reads through scoped query filters to handle distributed artifact collation.

### Specialized Artifact Endpoints
Artifact downloads utilize Django responses to stream large files efficiently:
- **PCAP Captures**: `tasks_pcap` and `tasks_tlspcap` retrieve network traffic dumps [web/apiv2/urls.py:55-57]().
- **Process Memory**: `tasks_procmemory` and `tasks_fullmemory` retrieve memory dumps [web/apiv2/urls.py:52-54]().
- **Config Extraction**: `tasks_config` pulls parsed malware configuration data [web/apiv2/urls.py:47-48]().
- **ETW & EVTX**: `tasks_etw` and `tasks_evtx` fetch Event Tracing for Windows and event logs [web/apiv2/urls.py:59-61]().

Sources: `web/apiv2/urls.py:42-68`()

---

## 6. Multitenancy and Security Guards

When multitenancy is enabled, API endpoints enforce strict boundary checks to prevent cross-tenant information disclosure.

- **Field Sanitization**: Helper functions strip internal attributes like `tenant_id` or `source_url` when multitenancy is inactive or to prevent provenance leaks [web/apiv2/urls.py:11-87]().

The `tasks` table in the PostgreSQL database includes `tenant_id` and `visibility` columns to support multitenancy [utils/db_migration/versions/3_add_tenant_visibility.py:30-35](). The `tenant_id` column is indexed for efficient querying [utils/db_migration/versions/3_add_tenant_visibility.py:42](). The `Task` model also declares this index for fresh installations [tests/test_migration_tenant_visibility.py:59-63](). User profiles and tenants are managed through Django models (`Tenant`, `UserProfile`) and restricted via Django admin customizations [web/users/models.py:7-31](), [web/users/admin.py:31-76]().

Sources: `utils/db_migration/versions/3_add_tenant_visibility.py:1-49`(), `tests/test_migration_tenant_visibility.py:59-63`(), `web/users/models.py:7-31`(), `web/users/admin.py:31-76`()

---

# Page: Search and Filtering

# Search and Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev_utils/elasticsearchdb.py](dev_utils/elasticsearchdb.py)
- [lib/cuckoo/common/scoring.py](lib/cuckoo/common/scoring.py)
- [lib/cuckoo/common/web_utils.py](lib/cuckoo/common/web_utils.py)
- [modules/reporting/elasticsearchdb.py](modules/reporting/elasticsearchdb.py)
- [modules/reporting/report_doc.py](modules/reporting/report_doc.py)
- [tests/test_elasticsearch_report_parsing.py](tests/test_elasticsearch_report_parsing.py)
- [tests/test_scoring_suricata_noise.py](tests/test_scoring_suricata_noise.py)
- [web/analysis/test_visibility.py](web/analysis/test_visibility.py)
- [web/analysis/views.py](web/analysis/views.py)
- [web/apiv2/test_visibility.py](web/apiv2/test_visibility.py)
- [web/apiv2/views.py](web/apiv2/views.py)
- [web/submission/views.py](web/submission/views.py)

</details>



## Purpose and Scope

This page explains CAPEv2's search, filtering, and query construction mechanics implemented across `lib/cuckoo/common/web_utils.py` [lib/cuckoo/common/web_utils.py:1](), `web/analysis/views.py` [web/analysis/views.py:1](), and `web/apiv2/views.py` [web/apiv2/views.py:1](). It details hybrid search integration across relational metadata (PostgreSQL) and document/index stores (MongoDB and Elasticsearch), query prefix parsing, multi-tenant visibility controls, and behavioral call filtering.

Sources: [lib/cuckoo/common/web_utils.py:1](), [web/analysis/views.py:1](), [web/apiv2/views.py:1]()

## Hybrid Search & Query Routing Architecture

CAPEv2 uses a hybrid query architecture that delegates search responsibilities between relational task records and document/index storage backends. User search terms submitted via the web UI or REST API are processed by `perform_search()` in `lib/cuckoo/common/web_utils.py` [lib/cuckoo/common/web_utils.py:49-49]() and routed to MongoDB collections or Elasticsearch indices.

Title: Search and Query Routing Architecture
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserSearch["UserSearchQuery<br/>'id:1 target_sha256:abc... yaraname:trojan'"]
        APIClient["APIClientQuery<br/>/apiv2/tasks/search/"]
    end

    subgraph "CodeEntitySpace"
        WebViews["web.analysis.views.search()<br/>web/analysis/views.py"]
        APIViews["web.apiv2.views.tasks_search()<br/>web/apiv2/views.py"]
        WebUtilsPerform["lib.cuckoo.common.web_utils.perform_search()<br/>lib/cuckoo/common/web_utils.py"]
        MongoFind["dev_utils.mongodb.mongo_find()<br/>dev_utils/mongodb.py"]
        ElasticHandler["dev_utils.elasticsearchdb.elastic_handler<br/>dev_utils/elasticsearchdb.py"]
    end

    UserSearch --> WebViews
    APIClient --> APIViews
    WebViews --> WebUtilsPerform
    APIViews --> WebUtilsPerform
    WebUtilsPerform --> MongoFind
    WebUtilsPerform --> ElasticHandler
```
Sources: [web/analysis/views.py:49-49](), [lib/cuckoo/common/web_utils.py:49-49](), [web/apiv2/views.py:47-51]()

## Backend Selection Logic

The search and storage backend is initialized based on configuration parameters loaded from `reporting.conf` [web/analysis/views.py:96-97](). The web views evaluate `enabledconf["mongodb"]`, `enabledconf["elasticsearchdb"]`, and `Config("reporting").elasticsearchdb.searchonly` to establish whether analysis documents reside in MongoDB or Elasticsearch [web/analysis/views.py:172-187]().

Title: Storage Backend Resolution Flow
```mermaid
graph TD
    subgraph "ConfigurationSpace"
        ConfigLoad["Config('reporting')<br/>lib/cuckoo/common/config.py"]
        MongoCheck["enabledconf['mongodb']<br/>web/analysis/views.py:172"]
        ESCheck["enabledconf['elasticsearchdb']<br/>web/analysis/views.py:179"]
        ESSearchOnly["Config('reporting').elasticsearchdb.searchonly<br/>web/analysis/views.py:182"]
    end

    subgraph "DataStorageHandlers"
        MongoDev["dev_utils.mongodb<br/>mongo_find() / mongo_aggregate()"]
        ElasticDev["dev_utils.elasticsearchdb<br/>elastic_handler"]
    end

    ConfigLoad --> MongoCheck
    ConfigLoad --> ESCheck
    MongoCheck -->|True| MongoDev
    ESCheck -->|True| ESSearchOnly
    ESSearchOnly -->|True| ElasticDev
    ESSearchOnly -->|False| ElasticDev
```
Sources: [web/analysis/views.py:172-187](), [lib/cuckoo/common/config.py:1-60]()

## Search Syntax, Prefixes, and Hash Resolution

Query strings handled by `perform_search` parse specific prefix tokens to filter across task metadata, behavioral attributes, and file indicators:

| Prefix | Code Target / Attribute | Description |
|--------|------------------------|-------------|
| `id:` | `info.id` | Single Task ID |
| `ids:` | `info.id` (IN array) | List of Task IDs |
| `options:` | `info.options` | Task execution options |
| `tags_tasks:` | `info.tags_tasks` | Task tags |
| `package:` | `info.package` | Analysis package name |
| `machinename:` | Target Machine Name | Target machine name filter |
| `machinelabel:` | Target Machine Label | Target machine label filter |
| `custom:` | Custom data field | Custom analysis data |
| `comment:` | Analysis Comments | User-supplied comments |
| `configs:` | Extracted config value | Static/Dynamic config match |
| `target_sha256:` | `target.file.sha256` | Initial submitted file hash |
| `name:` | File name pattern | Filename search |
| `type:` | File type/format | MIME type / magic description |
| `ssdeep:` | Fuzzy hash (SSDeep) | SSDeep similarity hash |
| `imphash:` | PE Imphash | Import hash |
| `die:` | Detect It Easy | DIE signature match |
| `magika:` | Google Magika label | Deep learning file type classifier |
| `yaraname:` | Binary YARA match | Binary folder YARA rule name |
| `capeyara:` | CAPE YARA match | CAPE configuration YARA match |
| `ip:` | Contacted IP address | Network indicator search |
| `domain:` | Contacted domain | Domain indicator search |
| `url:` | URL Analysis Target | Contacted or target URL |

Raw hashes submitted without prefixes are automatically classified by character length using the `hashes` lookup dictionary [lib/cuckoo/common/web_utils.py:102-107]():
* `32`: MD5 (`hashlib.md5`)
* `40`: SHA1 (`hashlib.sha1`)
* `64`: SHA256 (`hashlib.sha256`)
* `128`: SHA512 (`hashlib.sha512`)

Sources: [lib/cuckoo/common/web_utils.py:102-107]()

## Multitenancy and Visibility Scoping

When multi-tenancy is active (`multitenancy_config().enabled`), search results and record checks pass through tenancy entitlement guards to prevent cross-tenant data leakage.

Title: Tenant Isolation and Visibility Pipeline
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        TenantQuery["TenantSearchQuery<br/>'View Task Records & Hashes'"]
    end

    subgraph "CodeEntitySpace"
        ReqSearch["search() / tasks_search()<br/>web/analysis/views.py"]
        ReqResubmit["submission.views._scope_existent()<br/>web/submission/views.py"]
        CanViewTask["web.tenancy_optional.can_view_task()<br/>web/tenancy_optional.py"]
        DenyHidden["apiv2.views._deny_if_hidden()<br/>web/apiv2/views.py"]
        ScopeExistent["submission.views._scope_existent()<br/>web/submission/views.py"]
        DBViewTask["Database.view_task()<br/>lib/cuckoo/core/database.py"]
    end

    TenantQuery --> ReqSearch
    TenantQuery --> ReqResubmit
    ReqSearch --> DenyHidden
    DenyHidden --> CanViewTask
    CanViewTask --> DBViewTask
    ReqResubmit --> ScopeExistent
    ScopeExistent --> CanViewTask
```

* `_deny_if_hidden` verifies whether `request.user` has read access to a task, returning a uniform HTTP `404` status to prevent resource enumeration [web/apiv2/views.py:54-71]().
* `_scope_existent` restricts hash resubmission matches via `can_view_task` [web/submission/views.py:57-81]().

Sources: [web/apiv2/views.py:54-71](), [web/submission/views.py:57-81](), [web/apiv2/test_visibility.py:14-23]()

## Behavioral Call Filtering and Aggregation

Behavioral process logs are queried via specific filter paths parsed in `web/analysis/views.py`.

Title: Behavioral Call Filtering Pipeline
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        BehavioralQuery["BehavioralCallQuery<br/>'/analysis/filtered/<id>/<pid>/<category>/<apilist>/'"]
    end

    subgraph "CodeEntitySpace"
        FilterRoute["FilteredAnalysisRoute<br/>web/analysis/views.py"]
        MongoQueryCall["dev_utils.mongodb.mongo_find()<br/>Query process calls collection"]
        FilterLogic["Filter by Process ID (pid),<br/>Category, and API Name (!prefix for exclusion)"]
        PaginationChunk["Paginate using CHUNK_CALL_SIZE<br/>modules/reporting/report_doc.py:19"]
    end

    BehavioralQuery --> FilterRoute
    FilterRoute --> MongoQueryCall
    MongoQueryCall --> FilterLogic
    FilterLogic --> PaginationChunk
```

* Behavioral chunks are paginated using `CHUNK_CALL_SIZE = 100` [modules/reporting/report_doc.py:19-19]().
* Search and list endpoints enforce a default task limit (`TASK_LIMIT = 25`) [web/analysis/views.py:94-94]() and attempt to import high-performance `re2` for pattern matching, falling back to standard `re` [web/analysis/views.py:75-77]().

Sources: [web/analysis/views.py:75-77](), [web/analysis/views.py:94-94](), [modules/reporting/report_doc.py:19-19]()

---

# Page: Report Data Model

# Report Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conf/default/cuckoo.conf.default](conf/default/cuckoo.conf.default)
- [dev_utils/elasticsearchdb.py](dev_utils/elasticsearchdb.py)
- [docs/MULTITENANCY-SUPPORT.md](docs/MULTITENANCY-SUPPORT.md)
- [lib/cuckoo/common/scoring.py](lib/cuckoo/common/scoring.py)
- [lib/cuckoo/core/data/tasking.py](lib/cuckoo/core/data/tasking.py)
- [modules/reporting/elasticsearchdb.py](modules/reporting/elasticsearchdb.py)
- [modules/reporting/mongodb.py](modules/reporting/mongodb.py)
- [modules/reporting/report_doc.py](modules/reporting/report_doc.py)
- [tests/test_elasticsearch_report_parsing.py](tests/test_elasticsearch_report_parsing.py)
- [tests/test_mongo_backfill.py](tests/test_mongo_backfill.py)
- [tests/test_mongo_stamp.py](tests/test_mongo_stamp.py)
- [tests/test_scoring_suricata_noise.py](tests/test_scoring_suricata_noise.py)
- [tests/test_task_visibility.py](tests/test_task_visibility.py)
- [utils/db_migration/mongo_backfill_tenant.py](utils/db_migration/mongo_backfill_tenant.py)

</details>



## Purpose and Scope

This page documents the report structure, MongoDB document schema, file deduplication, and data relationships in CAPEv2. It details the hybrid storage architecture where relational task metadata resides in PostgreSQL or SQLite via `lib.cuckoo.core.data.tasking.py`, while unstructured analysis results, behavioral logs, and network telemetry are stored in MongoDB (`modules/reporting/mongodb.py`) or Elasticsearch (`modules/reporting/elasticsearchdb.py`).

Sources: `[lib/cuckoo/core/data/tasking.py:17-21]`, `[modules/reporting/mongodb.py:17-46]`, `[modules/reporting/elasticsearchdb.py:39-40]`

---

## Hybrid Data Architecture and Schema Design

CAPEv2 employs a multi-tier storage strategy to balance relational transaction integrity for task queue management with the nested, high-volume nature of malware analysis telemetry.

| Component | Storage Technology | Role & Code Entity |
|---|---|---|
| **Task Metadata** | PostgreSQL / SQLite | Stores task identifiers, execution status, user ownership, and multitenancy fields through `TasksMixIn` and `Task` (`[lib/cuckoo/core/data/tasking.py:17-21]()`). |
| **Analysis Results** | MongoDB / Elasticsearch | Stores the primary JSON report document, including behavior logs, network telemetry, signatures, and CAPE configurations (`[modules/reporting/mongodb.py:17-17]()`, `[modules/reporting/elasticsearchdb.py:39-40]()`). |
| **File Artifacts** | Local Filesystem / S3 | Stores raw binary artifacts, PCAPs, memory dumps, and screenshots under `analysis_path`. |
| **Deduplicated Files** | MongoDB / Elasticsearch | Normalized collections for unique file hashes, PE headers, and cross-task references (`[dev_utils/elasticsearchdb.py:41-58]()`). |

Title: "CAPEv2 Hybrid Data Architecture and Code Entity Mapping"

```mermaid
erDiagram
    TasksMixIn ||--o{ Task : "manages"
    Task ||--o| Sample : "analyzes"
    Task ||--|| MongoDBReporter : "results_stored_in"
    MongoDBReporter ||--o{ CallsCollection : "references_chunks"
    MongoDBReporter ||--o| ElasticSearchDB : "indexes_via"

    Task {
        int id PK
        int user_id
        int tenant_id
        string visibility
        string status
    }
    MongoDBReporter {
        ObjectId "_id" PK
        dict "info"
        dict "behavior"
        dict "network"
        list "signatures"
        dict "CAPE"
    }
    CallsCollection {
        ObjectId "_id" PK
        int pid
        int task_id
        list "calls"
    }
    ElasticSearchDB {
        string index
        dict "body"
    }
```

Sources: `[lib/cuckoo/core/data/tasking.py:17-21]`, `[modules/reporting/mongodb.py:17-46]`, `[modules/reporting/elasticsearchdb.py:39-40]`, `[dev_utils/elasticsearchdb.py:41-58]`

---

## Multitenancy and Visibility Model

CAPEv2 implements a fail-closed multitenancy model (`[docs/MULTITENANCY-SUPPORT.md:38-41]()`). Every report document stored in MongoDB is stamped with ownership and visibility metadata to isolate data across user boundaries.

### Tenancy Stamping Implementation
The `stamp_tenant_info()` function in `modules/reporting/mongodb.py` mutates the `info` sub-dictionary of the report prior to BSON insertion (`[modules/reporting/mongodb.py:30-46]()`):
*   **Fields Stamped**: `tenant_id`, `user_id`, and `visibility` (`private`, `tenant`, or `public`) (`[modules/reporting/mongodb.py:41-45]()`).
*   **Fail-Closed Logic**: If a task is unresolved due to deletion, an orphan state, or a distributed lookup miss, the report defaults to `visibility: "private"` with `tenant_id: None` and `user_id: None` (`[modules/reporting/mongodb.py:36-40]`, `[tests/test_mongo_stamp.py:12-23]()`). This ensures unowned or orphan documents match no cross-tenant scope filters and remain invisible except to break-glass superusers.

### Visibility Synchronization and Locking
When an administrator modifies task visibility via `set_task_visibility()`, CAPEv2 uses `task_visibility_lock()` (backed by a PostgreSQL session-level advisory lock via `_advisory_lock()`) to serialize updates and synchronize the SQL state with the MongoDB report document (`[lib/cuckoo/core/data/tasking.py:65-132]()`). This mechanism prevents race conditions where the MongoDB document might otherwise remain more permissive than the SQL relational record (`[lib/cuckoo/core/data/tasking.py:118-120]()`).

### Tenancy Backfill Utility
For existing installations enabling multitenancy, the script `utils/db_migration/mongo_backfill_tenant.py` populates legacy MongoDB analysis records (`[docs/MULTITENANCY-SUPPORT.md:10-21]`, `[utils/db_migration/mongo_backfill_tenant.py:1-46]()`). It creates the `tenant_scope_idx` index on `info.tenant_id`, `info.visibility`, and `info.user_id` to guarantee efficient scoped query execution (`[utils/db_migration/mongo_backfill_tenant.py:63-69]()`).

Sources: `[modules/reporting/mongodb.py:30-46]`, `[lib/cuckoo/core/data/tasking.py:65-132]`, `[tests/test_task_visibility.py:12-33]`, `[tests/test_mongo_stamp.py:1-23]`, `[docs/MULTITENANCY-SUPPORT.md:10-34]`, `[utils/db_migration/mongo_backfill_tenant.py:1-46]`

---

## MongoDB Document Schema and Large Document Handling

The primary analysis document resides in the MongoDB `analysis` collection. CAPEv2 addresses MongoDB's 16MB BSON document size limitation (`MONGOSIZELIMIT = 0x1000000`, `[modules/reporting/mongodb.py:23-24]()`) through specialized data partitioning.

### Document Sections
The report dictionary prepared by `get_json_document()` (`[modules/reporting/report_doc.py:62-140]()`) includes:
*   `info`: Analysis metadata, timing data, and tenancy stamps (`[modules/reporting/mongodb.py:30-46]()`).
*   `behavior`: Process execution lists, process trees, and call references (`[modules/reporting/report_doc.py:73-73]`, `[modules/reporting/report_doc.py:98-107]()`).
*   `CAPE`: Extracted configuration payloads, Yara matches, and heuristic flags (`[modules/reporting/report_doc.py:77-77]()`).
*   `signatures`: Triggered behavioral signatures and malscore data (`[modules/reporting/report_doc.py:82-82]()`).
*   `network`: PCAP summaries, DNS queries, HTTP flows, and Suricata alerts (`[modules/reporting/report_doc.py:74-75]`, `[modules/reporting/report_doc.py:133-139]()`).

Sources: `[modules/reporting/mongodb.py:23-24]`, `[modules/reporting/report_doc.py:62-140]`

---

## API Call Storage and Chunking

Behavioral monitoring logs frequently contain hundreds of thousands of API calls per process. Storing these directly inside the `analysis` document would routinely exceed BSON size limits.

### Implementation Details
The `insert_calls()` function in `modules/reporting/report_doc.py` isolates API call data (`[modules/reporting/report_doc.py:149-185]()`):
*   **Chunking**: Calls are batched into fixed-size arrays governed by `CHUNK_CALL_SIZE` (default 100) (`[modules/reporting/report_doc.py:19-19]`, `[modules/reporting/report_doc.py:167-176]()`).
*   **Separate Collection**: Each chunk is inserted as a standalone document into the `calls` collection, keyed by `pid`, `task_id`, and `calls` (`[modules/reporting/report_doc.py:168-170]()`).
*   **Reference Substitution**: The main process record replaces the inline call list with an array of MongoDB `ObjectId` references (`chunks_ids`) (`[modules/reporting/report_doc.py:155-172]()`).

Title: "Code-Level Data Persistence and Reporting Pipeline"

```mermaid
flowchart TD
    subgraph ProcessingTier["ProcessingTier"]
        RES["results_dict"]
    end

    subgraph ReportingTier["ReportingTier"]
        M_RUN["mongodb.py:Report.run()"]
        GJD["report_doc.py:get_json_document()"]
        IC["report_doc.py:insert_calls()"]
        M_STAMP["mongodb.py:stamp_tenant_info()"]
        M_INS["dev_utils.mongodb:mongo_insert_one()"]
    end

    subgraph CentralRDS["CentralRDS"]
        CTC["mongodb.py:_task_tenant_ctx_central()"]
    end

    RES --> M_RUN
    M_RUN --> GJD
    GJD --> IC
    IC --> M_STAMP
    M_STAMP --> M_INS
    M_STAMP -.->|CentralMode| CTC
```

Sources: `[modules/reporting/mongodb.py:9-11]`, `[modules/reporting/report_doc.py:19-19]`, `[modules/reporting/report_doc.py:62-185]`, `[modules/reporting/mongodb.py:140-165]`

---

## File and Artifact Deduplication & Reporting Formats

CAPEv2 avoids redundant storage of identical file binaries across multiple tasks by maintaining normalized file records and supporting multiple output report backends:
*   **Normalized File References**: Unique file hashes (MD5, SHA256, TLSH) are tracked across tasks to prevent duplicate binary storage in MongoDB and Elasticsearch.
*   **Elasticsearch Reporting**: `ElasticSearchDB` (`[modules/reporting/elasticsearchdb.py:39-40]()`) indexes daily analysis documents into specialized date-partitioned indices using mappings defined in `dev_utils/elasticsearchdb.py` (`[dev_utils/elasticsearchdb.py:41-71]()`).
*   **Alternative Backends**: Reports can be dumped via standalone modules such as `JsonDump`, `LiteReport`, `CALLBACKHOME`, or MAEC formats (`[modules/reporting/elasticsearchdb.py:144-168]()`).

Sources: `[modules/reporting/elasticsearchdb.py:39-40]`, `[dev_utils/elasticsearchdb.py:41-71]`, `[modules/reporting/elasticsearchdb.py:144-168]`

---

# Page: MCP Server — AI Agent Integration

# MCP Server — AI Agent Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILLS.md](SKILLS.md)
- [conf/default/api.conf.default](conf/default/api.conf.default)
- [data/yara/readme.md](data/yara/readme.md)
- [docs/book/src/_images/screenshots/debugger2disassembler.png](docs/book/src/_images/screenshots/debugger2disassembler.png)
- [docs/book/src/installation/upgrade.rst](docs/book/src/installation/upgrade.rst)
- [docs/book/src/usage/api.rst](docs/book/src/usage/api.rst)
- [docs/book/src/usage/cluster_administration.rst](docs/book/src/usage/cluster_administration.rst)
- [docs/book/src/usage/index.rst](docs/book/src/usage/index.rst)
- [docs/book/src/usage/internals.rst](docs/book/src/usage/internals.rst)
- [docs/book/src/usage/monitor.rst](docs/book/src/usage/monitor.rst)
- [docs/book/src/usage/performance.rst](docs/book/src/usage/performance.rst)
- [modules/processing/script_log_processing.py](modules/processing/script_log_processing.py)
- [tests/test_agent_worktree.py](tests/test_agent_worktree.py)
- [utils/agent_worktree.py](utils/agent_worktree.py)
- [web/apiv2/urls.py](web/apiv2/urls.py)
- [web/templates/apiv2/index.html](web/templates/apiv2/index.html)
- [web/web/urls.py](web/web/urls.py)
- [web/web/views.py](web/web/views.py)

</details>



The CAPEv2 Model Context Protocol (MCP) server enables AI agents (such as Claude, Gemini, Cursor, and IDE-based assistants) to interact directly with the sandbox infrastructure. By exposing CAPEv2's REST API capabilities as standardized tools, AI agents can submit samples, query analysis results, and retrieve Indicators of Compromise (IOCs) within their native conversational context.

Sources: [conf/default/api.conf.default:1-15](), [web/apiv2/urls.py:11-87]()

---

## 1. Overview and Purpose

The MCP server acts as a bridge between the CAPEv2 `apiv2` endpoints and the Model Context Protocol, utilizing optional python dependencies (`fastmcp` and `httpx`) defined in project configuration files. It allows an LLM to reason about malware by providing real-time access to sandbox data.

Key architectural features include:
*   **Automated Tool Registration**: Dynamically registers tools based on the `mcp` toggle present in `conf/default/api.conf.default` sections [conf/default/api.conf.default:15-15]().
*   **Dual Transport Modes**: Supports both `stdio` (for local IDE integration) and `SSE` (for remote/shared server deployments).
*   **Lean Data Format**: Optimized JSON responses designed for LLM context window efficiency, primarily leveraging the `tasks_iocs` and `tasks_config` summaries [web/apiv2/urls.py:45-48]().
*   **Granular Permissions**: Leverages the existing CAPEv2 API token system for authentication [web/apiv2/urls.py:15-15]().
*   **Multi-Tenancy Support**: Respects tenant isolation via underlying API view checks [web/apiv2/urls.py:11-87]().

Sources: [conf/default/api.conf.default:1-15](), [web/apiv2/urls.py:11-87]()

---

## 2. Architecture and Data Flow

The MCP server functions as a client-facing wrapper for the CAPEv2 Django web application. It consumes the `apiv2` endpoints defined in `web/apiv2/urls.py` [web/apiv2/urls.py:11-87]() and translates them into MCP Tool definitions. 

### Integration Topology

Title: "AI Agent to CAPEv2 Execution Flow"
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        Agent["AI_Agent"]
        Prompt["Natural_Language_Prompt"]
    end

    subgraph MCPServerLayer
        MCP_Server["FastMCP_Instance"]
        Tool_Reg["mcp_tool_decorator"]
        Auth_Handler["Token_Injection"]
        Request_Helper["HTTP_Client"]
    end

    subgraph CodeEntitySpace_CAPEv2
        API_v2_views["web.apiv2.views"]
        Submit_Logic["tasks_create_file"]
        URL_Map["web.apiv2.urls.urlpatterns"]
        DB["cuckoo_database"]
    end

    Agent -->|"JSON-RPC"| MCP_Server
    Prompt --> Agent
    MCP_Server -->|"uses"| Tool_Reg
    Tool_Reg -->|"calls"| Request_Helper
    Request_Helper -->|"HTTP POST /apiv2/tasks/create/file/"| URL_Map
    URL_Map -->|"routes to"| API_v2_views
    API_v2_views -->|"executes"| Submit_Logic
    Submit_Logic -->|"interacts"| DB
```
Sources: [web/apiv2/urls.py:11-87](), [web/templates/apiv2/index.html:12-54]()

---

## 3. Configuration and Tool Registration

Tools are registered conditionally based on the `mcp` toggles in `api.conf`. The server parses `api.conf` and only registers a tool if the `mcp` attribute is set to `yes` [conf/default/api.conf.default:15-15]().

### api.conf MCP Toggles
The server parses `api.conf` to determine which capabilities to expose.

| Section | MCP Toggle | Associated Tool Capability | API Endpoint |
| :--- | :--- | :--- | :--- |
| `[filecreate]` | `mcp = no` (default) | Submit files for analysis | `/tasks/create/file/` [web/apiv2/urls.py:16-16]() |
| `[tasksearch]` | `mcp = no` (default) | Search tasks by hash | `/tasks/search/` [web/apiv2/urls.py:22-24]() |
| `[taskreport]` | `mcp = no` (default) | Retrieve analysis reports | `/tasks/get/report/` [web/apiv2/urls.py:42-44]() |
| `[taskiocs]` | `mcp = no` (default) | Retrieve summarized IOCs | `/tasks/get/iocs/` [web/apiv2/urls.py:45-46]() |
| `[staticextraction]` | `mcp = no` (default) | Static config extraction | `/tasks/create/static/` [web/apiv2/urls.py:21-21]() |

Sources: [conf/default/api.conf.default:1-283](), [web/apiv2/urls.py:11-82]()

### Tool Registration Topology

Title: "Configuration Parsing and Tool Registration Flow"
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        AdminAgent["LLM_Config_Agent"]
        UserIntent["Enable_MCP_Tools_Intent"]
    end

    subgraph MCPServerLayer
        ConfigParser["lib.cuckoo.common.config.Config"]
        FeatureToggle["mcp_enabled_check"]
    end

    subgraph CodeEntitySpace_CAPEv2
        ConfDefault["conf/default/api.conf.default"]
        ApiUrls["web.apiv2.urls.urlpatterns"]
        TemplateIndex["web/templates/apiv2/index.html"]
    end

    UserIntent --> AdminAgent
    AdminAgent -->|"modifies"| ConfDefault
    ConfDefault -->|"read by"| ConfigParser
    ConfigParser --> FeatureToggle
    FeatureToggle -->|"registers"| ApiUrls
    ApiUrls -->|"renders"| TemplateIndex
```
Sources: [conf/default/api.conf.default:1-283](), [web/apiv2/urls.py:11-87](), [web/templates/apiv2/index.html:12-54]()

---

## 4. Authentication and Security

The MCP server supports standardized authentication architectures to ensure secure access to the sandbox [docs/book/src/usage/api.rst:14-14]().

### 1. Token-Based Authentication
CAPE uses `rest_framework.authtoken` to manage access [web/apiv2/urls.py:7-15]().
*   **Generation**: Tokens are created via the Django management command `drf_create_token` [docs/book/src/usage/api.rst:28-28]().
*   **Usage**: The AI Agent or MCP proxy injects the token into the `Authorization` header: `Authorization: Token <YOUR_TOKEN>` [docs/book/src/usage/api.rst:39-39]().

### 2. Multi-Tenancy Enforcement
The MCP server respects the CAPEv2 multi-tenancy model. Every task read or mutation request routed through the APIv2 views is gated by permission checks [web/apiv2/urls.py:11-87](). This ensures that an AI agent using a specific user's token cannot enumerate or access tasks belonging to other tenants.

### 3. Rate Limiting
To prevent abuse by AI agents performing recursive lookups, the API enforces throttling [docs/book/src/usage/api.rst:42-50]().
*   **User Limits**: Configurable in `api.conf` via `default_user_ratelimit` [conf/default/api.conf.default:7-7]().
*   **Implementation**: Leverages `django-ratelimit` or internal throttling logic.

Title: "Authentication Logic Flow"
```mermaid
graph TD
    Start["MCP_Request_Received"] --> CheckAuth["Is_Token_Auth_Enabled"]
    CheckAuth -- "Yes" --> VerifyToken["Validate_Auth_Header"]
    VerifyToken -- "Valid" --> CheckRate["Check_Throttling"]
    VerifyToken -- "Invalid" --> Error401["Return_401_Unauthorized"]
    CheckRate -- "Within_Limit" --> Process["Route_To_APIV2_Views"]
    CheckRate -- "Exceeded" --> Error429["Return_429_Too_Many_Requests"]
    CheckAuth -- "No" --> Process
```
Sources: [conf/default/api.conf.default:7-14](), [web/apiv2/urls.py:15-15](), [docs/book/src/usage/api.rst:42-50]()

---

## 5. Implementation Details

### Lean Report Format
To avoid exhausting LLM context windows, the MCP integration utilizes specialized data structures that omit verbose behavioral logs. The server primarily uses the `tasks_iocs` endpoint [web/apiv2/urls.py:45-46]() and `tasks_config` [web/apiv2/urls.py:47-48]() to provide structured, high-signal data.

### Task Submission Pipeline
When an agent submits a file via the MCP `tasks_create_file` tool:
1.  The file is received by the `tasks_create_file` view in `web/apiv2/urls.py` [web/apiv2/urls.py:16-16]().
2.  The task is added to the database via the REST API backend [web/apiv2/urls.py:16-16]().
3.  The MCP server returns the `task_id` to the agent for subsequent polling via `tasks_status` [web/apiv2/urls.py:41-41]().

### Configuration Extraction
For AI agents specializing in configuration analysis, the `tasks_config` endpoint [web/apiv2/urls.py:47-48]() provides structured malware configuration data (C2s, mutexes, keys) extracted by the CAPE processing module.

Sources: [web/apiv2/urls.py:16-48](), [conf/default/api.conf.default:63-68]()

---

## 6. Usage and Deployment

### API Documentation Access
The standardized documentation for all endpoints exposed to the MCP server can be viewed at the `/apiv2/` endpoint of a running CAPE instance [web/apiv2/urls.py:12-12](). This page renders the `apiv2/index.html` template, displaying enabled nodes and rate limits [web/templates/apiv2/index.html:12-24]().

### User Token Management
To provision an AI agent with access:
1.  Create a user in the CAPE web interface.
2.  Generate a token:
    ```bash
    sudo -u cape poetry run python3 manage.py drf_create_token <username>
    ```
3.  Configure the AI agent's environment with the resulting string [docs/book/src/usage/api.rst:28-33]().

Sources: [web/apiv2/urls.py:12-12](), [web/templates/apiv2/index.html:12-24](), [docs/book/src/usage/api.rst:28-33]()

---

# Page: Audit Framework

# Audit Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/cuckoo/core/data/guests.py](lib/cuckoo/core/data/guests.py)
- [lib/cuckoo/core/data/samples.py](lib/cuckoo/core/data/samples.py)
- [web/audit/test_tenancy.py](web/audit/test_tenancy.py)
- [web/audit/urls.py](web/audit/urls.py)
- [web/audit/views.py](web/audit/views.py)
- [web/compare/urls.py](web/compare/urls.py)
- [web/submission/urls.py](web/submission/urls.py)
- [web/templates/analysis/pending.html](web/templates/analysis/pending.html)
- [web/templates/audit/index.html](web/templates/audit/index.html)

</details>



## Purpose and Scope
This page documents the Audit Framework located in `web/audit/` within CAPEv2. The framework provides automated regression and functional verification testing of sandbox analysis results. It details audit packages, database models (`TestSession`, `TestRun`), execution workflows, the Django web UI, and security/tenancy authorization controls.

Sources: [web/audit/views.py:23-48](), [lib/cuckoo/core/data/audits.py:26-26](), [web/audit/urls.py:1-22]()

## 1. Overview

The Audit Framework operates by submitting specialized audit packages to the CAPEv2 sandbox engine. These packages contain payloads and test scripts that assert specific behaviors (e.g., API hooking verification or C2 configuration extraction). Results are tracked through a structured lifecycle of test sessions and individual test runs, exposed via the Django web interface.

### Key Objectives
*   **Verification**: Ensure monitoring components like `capemon.dll` correctly capture system events.
*   **Regression Testing**: Prevent updates from breaking existing configuration extractors or behavioral rules.
*   **CapeDynamicTest**: Provide base testing primitives for dynamic assertions against analysis reports.

Sources: [lib/cuckoo/core/data/audits.py:26-26](), [web/audit/views.py:23-30]()

## 2. System Architecture and Data Model

The audit subsystem extends CAPEv2's core database through `AuditsMixIn` [lib/cuckoo/core/data/audits.py:26-26](), which is inherited by the main `Database` class [web/audit/views.py:48-48](). Audit sessions link directly to standard analysis tasks.

### Core Entities
*   `TestSession`: Represents a collection of audit tests executed together [lib/cuckoo/core/data/audits.py:26-26]().
*   `TestRun`: Represents the execution of a single audit package, linked to a CAPE `Task` via `cape_task_id` [web/audit/views.py:29-29]().
*   `AvailableTest`: Represents an audit test package discovered in `tests/audit_packages` [web/audit/views.py:43-43](), [web/audit/views.py:93-93]().

### Code Entity Relationship
The following diagram maps the web views, database mixins, and audit data models:

```mermaid
graph TD
    subgraph "web/audit/views.py"
        audit_index["audit_index"] --> render_view["render(request, 'audit/index.html')"]
        audit_index --> create_test_session["create_test_session"]
    end

    subgraph "lib/cuckoo/core/data/"
        AuditsMixIn["AuditsMixIn (audits.py)"] --> TestSession["TestSession"]
        TestSession --> TestRun["TestRun (audit_data.py)"]
        TestRun --> Task["Task (task.py)"]
        Task --> TASK_PENDING["TASK_PENDING"]
        TestRun --> TEST_COMPLETE["TEST_COMPLETE"]
    end

    create_test_session --> AuditsMixIn
    audit_index --> AuditsMixIn
```
Sources: [lib/cuckoo/core/data/audits.py:26-26](), [lib/cuckoo/core/data/audit_data.py:29-29](), [lib/cuckoo/core/data/task.py:27-27](), [web/audit/views.py:23-48](), [web/audit/views.py:86-93]()

## 3. Audit Package Structure and Test Lifecycle

Audit packages reside under `tests/audit_packages` [web/audit/views.py:43-43]() and consist of:
1.  **Payloads**: Binaries or scripts executed inside the guest VM.
2.  **Test Definition**: Python scripts defining assertions subclassing `CapeDynamicTest`.

### Test Lifecycle
1.  **Submission**: Users invoke `create_test_session` via POST, passing `test_ids` [web/audit/views.py:156-173]().
2.  **Queueing**: `db.create_session_from_tests()` generates the `TestSession` and associated `TestRun` records [web/audit/views.py:173-173]().
3.  **Execution**: Standard CAPE analysis tasks run, transitioning from `TASK_PENDING` [lib/cuckoo/core/data/task.py:27-27]() to reported states.
4.  **Verification**: Status checks update dynamically via `db.update_audit_tasks_status()` [web/audit/views.py:112-112]().
5.  **Cleanup**: Authorized users can delete test sessions, purging associated analysis directories [web/audit/test_tenancy.py:64-66]().

Sources: [lib/cuckoo/core/data/task.py:27-27](), [web/audit/test_tenancy.py:64-66](), [web/audit/views.py:43-43](), [web/audit/views.py:112-112](), [web/audit/views.py:156-173]()

## 4. Web Management Interface and Routing

The audit web UI is registered in `web/audit/urls.py` [web/audit/urls.py:1-22]() and controlled by `web/audit/views.py` [web/audit/views.py:86-151]().

### Dashboard and Navigation Data Flow
```mermaid
sequenceDiagram
    participant U as "User"
    participant V as "audit_index (web/audit/views.py)"
    participant DB as "Database (AuditsMixIn)"
    participant T as "view_task (lib/cuckoo/core/database.py)"

    U->>V: "GET /audit/"
    V->>DB: "list_test_sessions()"
    loop For each session run
        V->>DB: "update_audit_tasks_status()"
        DB->>T: "view_task(cape_task_id)"
        T-->>DB: "Task Status"
    end
    V->>DB: "get_session_id_range()"
    V->>U: "Render audit/index.html with paging & stats"
```
Sources: [web/audit/views.py:42-151](), [web/audit/urls.py:1-22]()

## 5. Tenancy, Authorization, and Security Controls

Destructive and mutating audit endpoints are secured against unauthorized access [web/audit/test_tenancy.py:1-4]().

### Authorization Mechanisms
*   **Authentication Wrapper**: The `conditional_login_required` decorator checks `WEB_AUTHENTICATION` and `web_cfg.audit_framework.enabled` [web/audit/views.py:66-85]().
*   **Anonymous Protection**: Mutating endpoints (`create_test_session`, `delete_test_session`, `queue_test`, `unqueue_test`, etc.) are explicitly blocked from anonymous viewing using `anon_not_viewable_func_list` [web/audit/views.py:50-63](), [web/audit/test_tenancy.py:82-91]().
*   **Fail-Closed Unqueueing**: The helper `inner_unqueue_test` ensures that if user identity is `None`, deletion requests fail closed [web/audit/test_tenancy.py:93-109](). Additionally, tasks must be in `TASK_PENDING` status to be unqueued [web/audit/test_tenancy.py:112-128]().
*   **Deletion Gate**: Session deletion checks `can_delete_task` permissions across all runs via `_caller_can_delete_session` [web/audit/test_tenancy.py:64-66](), [web/audit/views.py:117-117]().

Sources: [web/audit/test_tenancy.py:1-142](), [web/audit/views.py:50-85]()

---

# Page: Hunt Dashboard and Comparison Views

# Hunt Dashboard and Comparison Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/cuckoo/common/central_guac.py](lib/cuckoo/common/central_guac.py)
- [lib/cuckoo/common/compare.py](lib/cuckoo/common/compare.py)
- [lib/cuckoo/common/hunt_query.py](lib/cuckoo/common/hunt_query.py)
- [lib/cuckoo/common/job_directory.py](lib/cuckoo/common/job_directory.py)
- [lib/cuckoo/common/storage_backend.py](lib/cuckoo/common/storage_backend.py)
- [tests/test_central_guac_jobid.py](tests/test_central_guac_jobid.py)
- [tests/test_central_mode.py](tests/test_central_mode.py)
- [tests/test_tenancy_optional.py](tests/test_tenancy_optional.py)
- [web/compare/test_visibility.py](web/compare/test_visibility.py)
- [web/compare/views.py](web/compare/views.py)
- [web/dashboard/test_dashboard_scope.py](web/dashboard/test_dashboard_scope.py)
- [web/dashboard/views.py](web/dashboard/views.py)
- [web/guac/test_visibility.py](web/guac/test_visibility.py)
- [web/mt_test_fixtures.py](web/mt_test_fixtures.py)
- [web/submission/test_visibility.py](web/submission/test_visibility.py)
- [web/templates/analysis/behavior/_search_results.html](web/templates/analysis/behavior/_search_results.html)
- [web/templates/analysis/overview/_statistics.html](web/templates/analysis/overview/_statistics.html)
- [web/templates/compare/_info.html](web/templates/compare/_info.html)
- [web/templates/compare/both.html](web/templates/compare/both.html)
- [web/templates/compare/diff.html](web/templates/compare/diff.html)
- [web/templates/dashboard/_top_detections.html](web/templates/dashboard/_top_detections.html)
- [web/templates/dashboard/index.html](web/templates/dashboard/index.html)
- [web/templates/statistics.html](web/templates/statistics.html)

</details>



## Purpose and Scope

This document provides comprehensive technical documentation for CAPEv2's Hunt Dashboard, indicator clustering system, analysis comparison views, and statistics/dashboard subsystems. These components empower security analysts to conduct multi-category indicator searches, execute OSINT pivoting across MongoDB and Elasticsearch data stores, evaluate side-by-side behavioral and structural comparisons of multiple malware samples, and monitor operational throughput via the Django web interface.

---

## 1. Dashboard Operations and Statistics Subsystem

The operations dashboard and statistics views aggregate task states, sample counts, system throughput estimates, and component performance metrics across entitled security scopes.

The primary dashboard index view (`dashboard.views.index`) processes multi-tenant or global database states using `Database` methods to compute running totals and processing throughput [web/dashboard/views.py:110-164](). Depending on whether multitenancy is enabled or if the viewer holds break-glass privileges, `entitled_scopes(request.user)` determines whether a single `global` panel or segmented panels (`public`, `tenant`, `mine`) are rendered [web/dashboard/views.py:44-73]().

```mermaid
graph TD
    UserBrowser["UserBrowserHTTPRequest"] --> RouteIndex["dashboard.views.index(request)"]
    RouteIndex --> FuncEntitled["dashboard.views.entitled_scopes(user)"]
    RouteIndex --> DBTaskCount["Database.get_tasks_status_count()"]
    RouteIndex --> DBMinMax["Database.minmax_tasks()"]
    DBMinMax --> CalcThroughput["Hourly/DailyThroughputCalculation"]
    CalcThroughput --> RenderTemplate["web/templates/dashboard/index.html"]

    subgraph CodeEntitySpace ["Code Entity Space"]
        RouteIndex
        FuncEntitled
        DBTaskCount
        DBMinMax
    end
```
*Diagram 1: Dashboard View Execution and Metrics Aggregation Flow*

Sources: [web/dashboard/views.py:44-164](), [web/templates/dashboard/index.html:1-158]()

Operations statistics and metric trends over configurable timeframes (`/statistics/1/`, `/statistics/7/`, `/statistics/30/`) are rendered via `web/templates/statistics.html`, featuring Chart.js integration for task volume trends, top file detections, top ASNs, and granular processing/signature/reporting module performance metrics [web/templates/statistics.html:56-170]().

Sources: [web/templates/statistics.html:1-170]()

---

## 2. Hunt Dashboard and Multi-Category Indicator Clustering

The hunt subsystem facilitates indicator-based threat hunting by matching multi-category indicators across archived analysis reports.

When querying indicators (such as Mutexes, IP addresses, imported DLLs, or CAPE configuration keys), the system constructs MongoDB or Elasticsearch aggregation queries that respect tenant boundaries through `entitled_scope_filter(user)` [web/dashboard/views.py:84-105]().

```mermaid
graph TD
    HuntInput["UserIndicatorHuntInput"] --> ScopeFilter["dashboard.views.entitled_scope_filter(user)"]
    ScopeFilter --> MongoMatch["MongoDBMatchExpressionConstruction"]
    MongoMatch --> FilesCollection["FilesCollectionLookup_task_ids"]
    FilesCollection --> AnalysisCollection["AnalysisCollectionAggregation"]
    AnalysisCollection --> HuntTemplate["web/templates/analysis/hunt.html"]

    subgraph CodeEntitySpace ["Code Entity Space"]
        ScopeFilter
        MongoMatch
        FilesCollection
        AnalysisCollection
    end
```
*Diagram 2: Hunt Query Scoping and Collection Pivoting Data Flow*

Sources: [web/dashboard/views.py:84-105]()

### Key Hunt and Scope Utilities

* `entitled_scopes(user)`: Returns entitled scope keys (`public`, `tenant`, `mine`, `global`) based on multitenancy configuration and user privileges [web/dashboard/views.py:44-73]().
* `entitled_scope_filter(user)`: Builds a combined MongoDB `$match` clause over report `info.*` fields to ensure analysts only query authorized records [web/dashboard/views.py:84-105](). This filter is crucial for multitenancy, ensuring that a user only sees data they are entitled to, preventing data leakage across tenants [web/dashboard/test_dashboard_scope.py:71-89]().

Sources: [web/dashboard/views.py:44-105](), [web/dashboard/test_dashboard_scope.py:71-89]()

---

## 3. Analysis Comparison Engine

The analysis comparison engine allows security analysts to examine two or more execution reports side-by-side. HTTP request handling and security authorization gates reside in `web/compare/views.py`, while behavioral parsing and comparison math are implemented in `lib/cuckoo/common/compare.py` [lib/cuckoo/common/compare.py:1-196](), [web/compare/views.py:60-157]().

The `web/compare/views.py` module handles the comparison logic. The `left` view function [web/compare/views.py:62-157]() is responsible for fetching the initial analysis (`left_id`) and then identifying sibling tasks based on file hash (SHA256 or MD5) [web/compare/views.py:87-92](). It uses `scoped_analysis_query` to ensure that only analyses visible to the current user are considered, especially in a multitenancy setup [web/compare/views.py:72](). The `entitled_scope_filter` from `dashboard.views` is applied to further restrict the search for sibling tasks [web/compare/views.py:84-85](). This ensures that a user cannot enumerate other tenants' analyses through the MD5 pivot [web/compare/views.py:84-85]().

A critical aspect of the comparison engine is its handling of MongoDB cursors. In multitenancy mode, the `mongo_find` results are explicitly materialized into a list (`_raw = list(_raw)`) to prevent the cursor from being exhausted on the first iteration, which would lead to empty results in subsequent processing steps [web/compare/views.py:112-116](). Additionally, a post-filter using `Database().list_tasks(visible_to=viewer_for(request.user))` is applied to the materialized records to ensure that even if the query layer regresses, only genuinely visible tasks are included in the comparison [web/compare/views.py:118-139](). This is particularly important for Elasticsearch, where the `$match` clause is not directly applied, and post-filtering is the primary mechanism for enforcing visibility [web/compare/views.py:153-157](), [web/compare/test_visibility.py:97-142]().

```mermaid
graph TD
    CompareEndpoint["HTTPGET/compare/left_id/"] --> ViewLeft["web/compare/views.py::left()"]
    ViewLeft --> TaskValidation["Database.view_task() & can_view_task()"]
    TaskValidation --> ScopedAnalysisQuery["analysis.central_views::scoped_analysis_query()"]
    ViewLeft --> SiblingPivot["FileHashMD5SHA256SiblingResolution"]
    SiblingPivot --> EntitledScopeFilter["dashboard.views::entitled_scope_filter()"]
    SiblingPivot --> MongoFind["dev_utils.mongodb::mongo_find()"]
    SiblingPivot --> MaterializeCursor["list(_raw)"]
    SiblingPivot --> PostFilterVisibleTasks["Database.list_tasks(visible_to=...)"]
    ViewLeft --> CompareLibrary["lib.cuckoo.common.compare"]
    
    CompareLibrary --> MongoPerc["helper_percentages_mongo()"]
    CompareLibrary --> MongoSum["helper_summary_mongo()"]
    MongoPerc --> CombinedPercentages["combine_behavior_percentages()"]
    MongoSum --> SimilarSummary["get_similar_summary()"]
    CombinedPercentages --> TemplateBoth["web/templates/compare/both.html"]
    SimilarSummary --> TemplateBoth

    subgraph CodeEntitySpace ["Code Entity Space"]
        ViewLeft
        TaskValidation
        ScopedAnalysisQuery
        EntitledScopeFilter
        MongoFind
        MaterializeCursor
        PostFilterVisibleTasks
        CompareLibrary
        MongoPerc
        MongoSum
        CombinedPercentages
        SimilarSummary
    end
```
*Diagram 3: Comparative Analysis Backend Processing Pipeline*

Sources: [lib/cuckoo/common/compare.py:1-196](), [web/compare/views.py:60-157](), [web/compare/test_visibility.py:60-93](), [web/compare/test_visibility.py:97-142]()

### Core Comparison Functions in `compare.py`

* `behavior_categories_percent(calls)`: Computes percentage breakdowns across behavioral categories (`registry`, `filesystem`, `network`, `process`, etc.) from process call lists [lib/cuckoo/common/compare.py:20-27]().
* `combine_behavior_percentages(stats)`: Aggregates category sums across processes and calculates normalized percentage metrics per task ID [lib/cuckoo/common/compare.py:30-50]().
* `helper_percentages_mongo(tid1, tid2, ...)`: Queries MongoDB collections (`analysis` and `calls`) for two task IDs while ignoring specified noisy categories like `misc` [lib/cuckoo/common/compare.py:53-84](). It accepts `filter1` and `filter2` arguments, which are caller-supplied central-mode-scoped Mongo filters, preventing a colliding tenant document from leaking its call percentages into another tenant's compare view [lib/cuckoo/common/compare.py:53-58]().
* `helper_summary_mongo(tid1, tid2, ...)`: Similar to `helper_percentages_mongo`, this function retrieves behavioral summaries from MongoDB, also accepting scoped filters to maintain tenant isolation [lib/cuckoo/common/compare.py:87-94]().
* `get_similar_summary(left_sum, right_sum)` & `get_different_summary(left_sum, right_sum)`: Intersect and differentiate behavioral summary events (`behavior.summary`) between two analysis reports [lib/cuckoo/common/compare.py:140-196]().

Sources: [lib/cuckoo/common/compare.py:1-196]()

---

## 4. Comparison Web Templates and Visualizations

Comparison interfaces are rendered using templates located under `web/templates/compare/`:

| Template Path | Purpose & Key Components |
| :--- | :--- |
| `web/templates/compare/both.html` | Dual-column side-by-side analysis view featuring execution graphs, category percentage tables, summary similarities, and differences [web/templates/compare/both.html:1-122](). This template includes dynamic layout toggling and detailed behavioral event visualization. |
| `web/templates/compare/diff.html` | Structural and textual diff viewer for comparative evaluation of report JSON payloads or process trees. |
| `web/templates/compare/_info.html` | Metadata header block rendering target file properties, hashes, file size, operating system, and submission timestamps. |

Sources: [web/templates/compare/both.html:1-122]()

---

## 5. Analysis Processing Statistics

Individual analysis reports incorporate fine-grained performance breakdowns covering the post-analysis and processing stages. Rendered via `web/templates/analysis/overview/_statistics.html`, this component details execution runtimes for individual processing modules, YARA signature scanners, and reporting plugins [web/templates/analysis/overview/_statistics.html:1-83]().

```mermaid
graph TD
    ReportJSON["AnalysisReportJSONData"] --> StatInclude["web/templates/analysis/overview/_statistics.html"]
    StatInclude --> ProcTiming["analysis.statistics.processing"]
    StatInclude --> SigTiming["analysis.statistics.signatures"]
    StatInclude --> RepTiming["analysis.statistics.reporting"]
    ProcTiming --> RenderCards["BootstrapDarkCardsBadges"]
    SigTiming --> RenderCards
    RepTiming --> RenderCards

    subgraph CodeEntitySpace ["Code Entity Space"]
        StatInclude
    end
```
*Diagram 4: Analysis Processing Statistics Rendering Flow*

Sources: [web/templates/analysis/overview/_statistics.html:1-83]()

---

# Page: Distributed Deployment

# Distributed Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conf/default/distributed.conf.default](conf/default/distributed.conf.default)
- [docs/book/src/usage/dist.rst](docs/book/src/usage/dist.rst)
- [lib/cuckoo/common/socket_utils.py](lib/cuckoo/common/socket_utils.py)
- [tests/test_dist_db.py](tests/test_dist_db.py)
- [tests/test_fstab_path_traversal.py](tests/test_fstab_path_traversal.py)
- [utils/dist.py](utils/dist.py)
- [utils/fstab.py](utils/fstab.py)

</details>



## Purpose and Scope

This page guides the deployment of CAPEv2 in distributed mode using a master-worker architecture. Distributed deployment allows organizations to scale horizontally by running a master node (`utils/dist.py`) that coordinates task distribution, node health monitoring, and report retrieval across multiple worker nodes running standard CAPE instances [utils/dist.py:7-146](), [docs/book/src/usage/dist.rst:1-45]().

This is a PARENT page. For granular implementation details, refer to the following child pages:
- [Master-Worker Architecture](#8.1) — Distributed topology, master responsibilities, worker roles, and communication patterns.
- [Node Management](#8.2) — Distributed REST API endpoints, node registration, status tracking, and health monitoring.
- [Retriever and Report Fetching](#8.3) — Retriever thread architecture, queues, NFS vs REST retrieval, and thread supervision.
- [Distributed Storage and Scaling](#8.4) — `dist_db` design, distributed task lifecycle, and central-mode S3/GCS artifact backends.

---

## 8.1 Master-Worker Architecture

The distributed topology consists of a **master node** running the distributed management script (`utils/dist.py`) and multiple **worker nodes** running standard CAPE instances. All nodes communicate through a shared database (`dist_db`) and optionally share storage via NFS, transfer reports via the REST API, or utilize a central object-store backend.

### Topology and Communication Patterns

The master node coordinates task submission and result retrieval, acting as a proxy for the end user while workers execute the actual analysis routines.

Title: Distributed Topology and Code Mapping
```mermaid
graph TB
    subgraph "Master_Node_[utils/dist.py]"
        WebUI["DjangoWebInterface<br/>web/"]
        DistAPI["DistributedRestAPI<br/>utils/dist.py"]
        MasterDB["MainDatabase<br/>PostgreSQL<br/>lib/cuckoo/core/database.py"]
        DistDB["DistributedDatabase<br/>SQLite/PostgreSQL<br/>lib/cuckoo/common/dist_db.py"]
        Retriever["RetrieverThread<br/>utils/dist.py"]
        
        WebUI --> DistAPI
        DistAPI --> DistDB
        DistAPI --> MasterDB
        DistAPI --> Retriever
    end
    
    subgraph "Worker_Node_1"
        W1_API["CapeRestAPI<br/>web/apiv2/views.py"]
        W1_Scheduler["Scheduler<br/>lib/cuckoo/core/scheduler.py"]
        W1_Storage["AnalysisStorage<br/>storage/analyses/"]
        
        W1_API --> W1_Scheduler
        W1_Scheduler --> W1_Storage
    end
    
    subgraph "Cloud_Storage_Integrations"
        GCS["GCSUploader<br/>lib/cuckoo/common/gcp.py"]
        PubSub["GCPPubSubService<br/>utils/gcp_pubsub_service.py"]
        
        W1_Storage -.gcs.py.-> GCS
        PubSub -.submit_file.-> DistAPI
    end
    
    DistAPI -->|"node_submit_task"| W1_API
    Retriever -->|"node_fetch_tasks"| W1_API
```
Sources: [utils/dist.py:7-146](), [docs/book/src/usage/dist.rst:1-45](), [lib/cuckoo/common/dist_db.py:37-65](), [utils/gcp_pubsub_service.py:165-174]()

### Master Node Responsibilities

The master node, identified by the name configured in `dist_conf.distributed.main_server_name` (default: `"master"`) [utils/dist.py:63](), performs the following core functions:

1.  **Task Distribution**: Accepts task submissions and dispatches them to available workers. The `submit_file` function in `utils/submit.py` handles the initial submission logic, which can be directed to a remote CAPE API server [utils/submit.py:33-117]().
2.  **Node Registration**: Maintains a registry of worker nodes in the `dist_db` database using the `Node` model [lib/cuckoo/common/dist_db.py:51-65]().
3.  **Report Retrieval**: Fetches completed analysis results via NFS or REST API [utils/dist.py:119-120]().
4.  **Status Monitoring**: Tracks worker health using `node_status` [utils/dist.py:206-218]().
5.  **Cleanup Coordination**: Manages task deletion across workers using `CLEANER_MAX_RETRIES` safety bounds [utils/dist.py:64-68]().

For deep technical details, see [Master-Worker Architecture](#8.1).

Sources: [utils/dist.py:63-68](), [utils/dist.py:119-120](), [utils/dist.py:206-218](), [docs/book/src/usage/dist.rst:169-175](), [utils/submit.py:33-117]()

---

## 8.2 Node Management

Node management is handled through a set of REST API endpoints exposed by the distributed master server. Nodes are tracked using the `Node` and `Machine` models implemented in `lib.cuckoo.common.dist_db` [lib/cuckoo/common/dist_db.py:37-95](). The `Machine` model in `lib/cuckoo/core/data/machines.py` defines the structure for configured virtual machines used as guests [lib/cuckoo/core/data/machines.py:44-65]().

### Node Registration and Discovery

Title: Node Registration Sequence
```mermaid
sequenceDiagram
    participant Admin as Administrator
    participant MasterAPI as MasterAPI<br/>utils/dist.py
    participant DistDB as DistDatabase<br/>lib.cuckoo.common.dist_db
    participant WorkerAPI as WorkerAPI<br/>web/apiv2/views.py
    
    Admin->>MasterAPI: POST /node (name, url, apikey)
    MasterAPI->>WorkerAPI: GET /cuckoo/status/ (node_status())
    WorkerAPI-->>MasterAPI: Node Status Data
    MasterAPI->>DistDB: INSERT Node record
    MasterAPI-->>Admin: 200 OK + machine list
```
Sources: [utils/dist.py:206-218](), [docs/book/src/usage/dist.rst:72-125](), [lib/cuckoo/common/dist_db.py:51-65](), [lib/cuckoo/core/data/machines.py:44-65]()

### Node REST API Endpoints

The distributed master exposes the following key endpoints:

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/node` | GET | List all enabled nodes [docs/book/src/usage/dist.rst:47-70]() |
| `/node` | POST | Register a new worker node [docs/book/src/usage/dist.rst:72-91]() |
| `/node/<name>` | GET | Get details for a specific node [docs/book/src/usage/dist.rst:93-101]() |
| `/node/<name>` | PUT | Update node configuration (enable/disable) [docs/book/src/usage/dist.rst:103-125]() |
| `/node/<name>` | DELETE | Disable a node [docs/book/src/usage/dist.rst:126-136]() |

Authentication for these endpoints is controlled by the `auth_token` in `conf/distributed.conf` [docs/book/src/usage/dist.rst:24-34]().

For full documentation on worker lifecycle and health monitoring, see [Node Management](#8.2).

Sources: [docs/book/src/usage/dist.rst:25-44]()

---

## 8.3 Retriever and Report Fetching

The distributed manager in `utils/dist.py` uses a multi-threaded architecture to fetch completed analysis results from worker nodes back to the master.

### Retrieval Methods

-   **NFS Retrieval**: The master node pulls results directly from worker storage if analysis folders are mounted locally via NFS, controlled by the `nfs` setting in `distributed.conf` [utils/dist.py:119](). The `utils/fstab.py` script manages `/etc/fstab` entries for NFS mounts, ensuring proper permissions and validating hostnames and worker folder paths to prevent path traversal vulnerabilities [utils/fstab.py:102-107](), [utils/fstab.py:133-137](), [tests/test_fstab_path_traversal.py:24-35](), [tests/test_fstab_path_traversal.py:37-57]().
-   **REST API Retrieval**: Alternatively, the master downloads reports via the worker's REST API endpoints, controlled by the `restapi` setting [utils/dist.py:120]().
-   **Go Fast-Fetcher**: For high-concurrency deployments using NFS, a specialized Go binary (`utils/go-fetcher`) provides high-speed report retrieval [utils/dist.py:119](), [conf/default/distributed.conf.default:25-26]().

For detailed thread architecture and queue management, see [Retriever and Report Fetching](#8.3).

Sources: [utils/dist.py:119-120](), [docs/book/src/usage/dist.rst:17-23](), [conf/default/distributed.conf.default:17-26](), [utils/fstab.py:102-107](), [utils/fstab.py:133-137](), [tests/test_fstab_path_traversal.py:24-35](), [tests/test_fstab_path_traversal.py:37-57]()

---

## 8.4 Distributed Storage and Scaling

Distributed deployments can leverage centralized storage backends and cloud services to facilitate high-availability and horizontal scaling.

### Central Mode and Cloud Integration

-   **Google Cloud Storage (GCS)**: The `GCSUploader` class provides specialized support for Google Cloud Storage, allowing workers to upload analysis results directly to a bucket [lib/cuckoo/common/gcp.py:41-166](). This is configured in `gcp.conf` and enabled via `reporting.conf` [conf/default/reporting.conf.default:239-242](). The `modules/reporting/gcs.py` module implements the reporting logic for GCS uploads [modules/reporting/gcs.py:15-83]().
-   **GCP Pub/Sub Submission**: The `GCPPubSubService` allows for automated task submission via a message queue, decoupling submission from the master node's REST API [utils/gcp_pubsub_service.py:165-200]().
-   **Database Failover**: `utils/dist.py` includes a `SessionWrapper` and `restart_db_connection` logic to handle connection timeouts (e.g., `QueuePool` errors) by disposing of the engine and recreating the connection pool [utils/dist.py:149-198]().
-   **Task Lifecycle**: Tasks are tracked in the distributed database using the `Task` model, mapping worker-local identifiers to a `main_task_id` on the master [lib/cuckoo/common/dist_db.py:97-123]().
-   **Source URL Handling**: The `AnalysisInfo` processing module handles the `source_url` for tasks. In a multi-tenancy setup, `source_url` is omitted from reports to prevent leaking provenance information between tenants, ensuring that only the original submitter's `source_url` is visible to them [modules/processing/analysisinfo.py:127-132](), [tests/test_analysisinfo_source_url.py:34-39](). If multi-tenancy is disabled, the `source_url` is included as normal [tests/test_analysisinfo_source_url.py:42-46]().

For comprehensive scaling strategies and artifact backends, see [Distributed Storage and Scaling](#8.4).

Sources: [lib/cuckoo/common/gcp.py:41-166](), [utils/gcp_pubsub_service.py:165-200](), [utils/dist.py:149-198](), [lib/cuckoo/common/dist_db.py:97-123](), [conf/default/reporting.conf.default:239-242](), [modules/reporting/gcs.py:15-83](), [modules/processing/analysisinfo.py:127-132](), [tests/test_analysisinfo_source_url.py:34-39](), [tests/test_analysisinfo_source_url.py:42-46]()

---

# Page: Master-Worker Architecture

# Master-Worker Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conf/default/distributed.conf.default](conf/default/distributed.conf.default)
- [docs/book/src/usage/dist.rst](docs/book/src/usage/dist.rst)
- [lib/cuckoo/common/socket_utils.py](lib/cuckoo/common/socket_utils.py)
- [tests/test_dist_db.py](tests/test_dist_db.py)
- [tests/test_fstab_path_traversal.py](tests/test_fstab_path_traversal.py)
- [utils/dist.py](utils/dist.py)
- [utils/fstab.py](utils/fstab.py)

</details>



## Purpose and Scope

This document details the distributed master-worker architecture that enables CAPEv2 to scale horizontally across multiple physical or cloud-based server instances. This topology allows processing high-volume analysis workloads by distributing tasks across autonomous worker nodes managed by a central master instance.

The distributed system is coordinated primarily through `utils/dist.py`, which provides FastAPI-based REST API endpoints for node lifecycle management (`/node`) and runs background threads to synchronize task submission, execution states, and completed reports between the master server and worker nodes `[utils/dist.py:7-146]`, `[docs/book/src/usage/dist.rst:17-38]()`.

Sources: `[utils/dist.py:1-150]()`, `[docs/book/src/usage/dist.rst:1-24]()`

---

## Distributed Topology & Master-Worker Roles

The distributed architecture consists of a **master server** coordinating task queues and result aggregation, and multiple **worker nodes** running standard, independent CAPE instances. The master executes `utils/dist.py` to expose management endpoints and manage synchronization loops `[utils/dist.py:31-150]()`.

### Diagram: Master-Worker Component Architecture to Code Entities

```mermaid
graph TB
    subgraph MasterServer ["Master Server utils/dist.py"]
        FastAPIApp["FastAPI App / FastAPI routes"]
        MasterWeb["Django Web UI web/"]
        
        subgraph MasterDatabases ["Master Storage Layer"]
            MainDB["Database Database() lib/cuckoo/core/database.py"]
            DistDB["distributed.db lib/cuckoo/common/dist_db.py"]
        end
        
        subgraph RetrieverThreads ["Retriever & Fetcher System"]
            Supervisor["Supervisor Loop utils/dist.py"]
            Fetcher["fetcher() utils/dist.py"]
            FetchAPI["fetch_latest_reports() utils/dist.py"]
            FetchNFS["fetch_latest_reports_nfs() utils/dist.py"]
        end
    end
    
    subgraph WorkerNode1 ["Worker Node Remote CAPE"]
        W1API["CAPE REST API web/apiv2/"]
        W1DB["cuckoo.db Database()"]
        W1Sched["AnalysisManager scheduler.py"]
    end
    
    MasterWeb --> MainDB
    FastAPIApp --> DistDB
    
    Supervisor --> Fetcher
    Supervisor --> FetchAPI
    Supervisor --> FetchNFS
    
    Fetcher -->|"node_status() GET /status"| W1API
    Fetcher -->|"node_fetch_tasks() GET /tasks/list"| W1API
    FastAPIApp -->|"node_submit_task() POST /tasks/create/file"| W1API
    FetchAPI -->|"node_get_report() GET /tasks/get/report"| W1API
    
    W1API --> W1DB
    W1DB --> W1Sched
```

**Key Characteristics:**
- The master server coordinates routing and task assignment but does not execute analysis tasks locally `[docs/book/src/usage/dist.rst:172-175]()`.
- Worker nodes operate as fully autonomous CAPE instances equipped with local Schedulers and VM machinery `[docs/book/src/usage/dist.rst:7-8]()`.
- Inter-node communication relies on the CAPE REST API secured via optional API keys and `auth_token` defined in `conf/default/distributed.conf.default` `[conf/default/distributed.conf.default:3-4]()`, `[utils/dist.py:206-230]()`.
- The master tracks state using dual databases: `main_db` for core task records and `distributed.db` for node-to-task mappings `[utils/dist.py:37-55]()`, `[utils/dist.py:113]()`.

Sources: `[utils/dist.py:31-150]()`, `[docs/book/src/usage/dist.rst:172-225]()`, `[lib/cuckoo/common/dist_db.py:21-124]()`, `[conf/default/distributed.conf.default:1-29]()`

---

## Communication Patterns & REST API Endpoints

Inter-node communication is governed by RESTful endpoints exposed by both workers and the master's FastAPI daemon. The master interacts with workers using helper functions defined in `utils/dist.py`, such as `node_status()`, `node_fetch_tasks()`, and `node_submit_task()` `[utils/dist.py:208-250]()`.

### Diagram: Node Management REST API Lifecycle

```mermaid
sequenceDiagram
    participant Admin as "Admin / CLI utils/dist.py"
    participant FastAPIEndpoint as "FastAPI app /node routes"
    participant DistDBSession as "session() SessionWrapper"
    participant SQLiteDistDB as "distributed.db dist_db.py"

    Admin->>FastAPIEndpoint: POST /node {"name": "worker1", "url": "http://..."}
    FastAPIEndpoint->>DistDBSession: session()
    DistDBSession->>SQLiteDistDB: INSERT INTO node (name, url, enabled)
    SQLiteDistDB-->>DistDBSession: Commit OK
    FastAPIEndpoint-->>Admin: {"name": "worker1", "machines": [...]}
```

Key REST API endpoints for node management:
- `GET /node`: Returns all enabled worker nodes and their associated virtual machines `[docs/book/src/usage/dist.rst:62-85]()`.
- `POST /node`: Registers a new CAPE worker node by providing its name, URL, and optional API key `[docs/book/src/usage/dist.rst:87-106]()`.
- `DELETE /node/<name>`: Disables a worker node so it processes no new tasks while keeping historical records `[docs/book/src/usage/dist.rst:140-149]()`.

Sources: `[utils/dist.py:208-250]()`, `[docs/book/src/usage/dist.rst:40-150]()`

---

## Retriever & Report Fetching Mechanism

The master background threads handle asynchronous retrieval of completed analyses from worker nodes. This is implemented via a thread pool or queue mechanism controlled by `dist_threads` in `distributed.conf` `[conf/default/distributed.conf.default:15-16]()`.

### Retrieval Methods
1. **REST API Fetching (`restapi = yes`)**: The master queries `GET /tasks/get/report/<task_id>/json` on the worker node to pull down JSON analysis reports over HTTP.
2. **NFS Mount Fetching (`nfs = yes`)**: The master accesses worker file systems directly through mounted directories (`mount_folder = workers`), reading result files from disk with lower network overhead `[conf/default/distributed.conf.default:30-32]()`.

Sources: `[utils/dist.py:119-123]()`, `[conf/default/distributed.conf.default:15-28]()`

---

## NFS Mounting, Security & fstab Integration

When NFS mode is enabled (`nfs = yes`), the master dynamically manipulates `/etc/fstab` to mount worker storage volumes. This is handled securely via a root-privileged helper script `utils/fstab.py` communicating over a Unix domain socket via `lib/cuckoo/common/socket_utils.py` `[utils/fstab.py:1-40]()`, `[lib/cuckoo/common/socket_utils.py:14-34]()`.

### Diagram: Secure NFS Mounting via Unix Domain Socket

```mermaid
graph TB
    subgraph MasterDaemon ["Master Daemon utils/dist.py"]
        DistEngine["dist.py Request"]
    end
    
    subgraph SocketComm ["Socket Transport Layer"]
        SocketUtil["send_socket_command() lib/cuckoo/common/socket_utils.py"]
    end
    
    subgraph RooterService ["Root-Privileged Service utils/fstab.py"]
        UnixSock["/tmp/cape-fstab Unix Datagram Socket"]
        Validator["_validate_hostname() & _resolve_worker_path()"]
        FstabWriter["add_nfs_entry() writes /etc/fstab"]
        MountSubproc["subprocess.check_output(['mount', worker_path])"]
    end
    
    DistEngine --> SocketUtil
    SocketUtil -->|"JSON command over AF_UNIX"| UnixSock
    UnixSock --> Validator
    Validator --> FstabWriter
    FstabWriter --> MountSubproc
```

### Security Controls in `utils/fstab.py`
- **Path Traversal Defense**: `_resolve_worker_path()` ensures worker mount folders cannot escape the configured `mount_folder` base directory `[utils/fstab.py:86-100]()`.
- **IP Validation & SSRF Prevention**: `_validate_hostname()` resolves hostnames and checks that they map to private IP addresses, rejecting public or loopback addresses unless explicitly permitted by `allowed_networks` `[utils/fstab.py:53-84]()`. This also includes checks for invalid characters or patterns in hostnames `[utils/fstab.py:53-55]()` and ensures that resolved IPs are within `allowed_networks` if configured `[utils/fstab.py:77-82]()`.

Sources: `[utils/fstab.py:1-177]()`, `[lib/cuckoo/common/socket_utils.py:1-73]()`, `[tests/test_fstab_path_traversal.py:8-110]()`

---

## Database Architecture (`distributed.db` vs `main_db`)

The master server segregates state between two distinct database layers. Database connection resilience is provided by `SessionWrapper` in `utils/dist.py`, which intercepts queue pool timeouts and connection errors to automatically trigger `restart_db_connection()` `[utils/dist.py:151-201]()`.

### Database Schema Entity Relationship

```mermaid
erDiagram
    Node ||--o{ Task : "node_id"
    Node ||--o{ Machine : "belongs to"
    Node ||--o{ ExitNodes : "has"
    
    Node {
        int id PK
        string name
        string url
        string apikey
        boolean enabled
        datetime last_check
    }
    
    Task {
        int id PK
        int main_task_id FK
        int node_id FK
        int task_id
        string path
        string category
        string package
        boolean finished
        boolean retrieved
        boolean deleted
    }
    
    Machine {
        int id PK
        string name
        string platform
        list_str tags
    }
    
    ExitNodes {
        int id PK
        string name
    }
```

### Summary of Database Classes (`lib/cuckoo/common/dist_db.py`)
- `Node`: Represents registered worker nodes (`id`, `name`, `url`, `apikey`, `enabled`, `last_check`) `[tests/test_dist_db.py:9-14]()`.
- `Machine`: Represents available analysis VMs on a given worker node (`id`, `name`, `platform`, `tags`, `node_id`) `[tests/test_dist_db.py:24-30]()`.
- `Task`: Tracks task mapping between master `main_task_id` and worker `task_id` `[tests/test_dist_db.py:32-55]()`.

Sources: `[lib/cuckoo/common/dist_db.py:21-124]()`, `[utils/dist.py:151-201]()`, `[tests/test_dist_db.py:1-57]()`

---

# Page: Node Management

# Node Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [admin/admin.py](admin/admin.py)
- [admin/admin_conf.py_example](admin/admin_conf.py_example)
- [conf/default/distributed.conf.default](conf/default/distributed.conf.default)
- [docs/book/src/usage/dist.rst](docs/book/src/usage/dist.rst)
- [lib/cuckoo/common/admin_utils.py](lib/cuckoo/common/admin_utils.py)
- [lib/cuckoo/common/socket_utils.py](lib/cuckoo/common/socket_utils.py)
- [lib/cuckoo/common/sshclient.py](lib/cuckoo/common/sshclient.py)
- [tests/test_dist_db.py](tests/test_dist_db.py)
- [tests/test_fstab_path_traversal.py](tests/test_fstab_path_traversal.py)
- [utils/dist.py](utils/dist.py)
- [utils/fstab.py](utils/fstab.py)

</details>



This page documents the architecture, data models, distributed REST API endpoints, node registration workflows, and health monitoring mechanisms utilized in CAPEv2's distributed deployment mode. It details the interaction between the master coordinator (`utils/dist.py`), worker nodes, distributed databases (`dist_db.py`), network storage mounts (`utils/fstab.py`), and administrative tooling.

---

## Database Schema and Connection Management

The distributed cluster maintains a dedicated SQLAlchemy database schema (`dist.db`), separate from the main CAPEv2 PostgreSQL database, configured via `conf/default/distributed.conf.default` [conf/default/distributed.conf.default:8-12](). The session maker and object models—`Node`, `Machine`, `ExitNodes`, and `Task`—are defined in `lib/cuckoo/common/dist_db.py` and wrapped with automatic connection retry logic and session management proxies in `utils/dist.py` [lib/cuckoo/common/dist_db.py:6-56](), [utils/dist.py:147-210]().

To handle connection drops or database timeouts (such as pool exhaustion or `QueuePool` limits), `utils/dist.py` implements a `SessionWrapper` class and `restart_db_connection()` function that catches disconnection errors, rolls back transactions, and disposes of the SQLAlchemy engine pool [utils/dist.py:151-210]().

**Diagram: Distributed Database Schema Entity-Relationship Mapping**
```mermaid
erDiagram
    Node {
        int id PK
        string name
        string url
        string apikey
        bool enabled
        datetime last_check
    }
    Machine {
        int id PK
        string name
        string platform
        string_list tags
        int node_id FK
    }
    ExitNodes {
        int id PK
        string name
    }
    Task {
        int id PK
        int task_id
        int main_task_id
        int node_id FK
        string path
        string category
        string package
        string platform
        bool finished
        bool retrieved
        bool notificated
        bool deleted
    }
    Node ||--o{ Machine : "has"
    Node ||--o{ ExitNodes : "has_worker_exitnodes"
    Node ||--o{ Task : "assigned"
```
Sources: [lib/cuckoo/common/dist_db.py:6-56](), [conf/default/distributed.conf.default:8-12](), [utils/dist.py:147-210]()

| Model Class | Database Role | Key Attributes & Code Entities |
|---|---|---|
| `Node` | Worker and master node registry | `id`, `name`, `url`, `apikey`, `enabled`, `last_check` [lib/cuckoo/common/dist_db.py:10-14]() |
| `Machine` | Analysis VM representation per worker | `id`, `name`, `platform`, `tags`, `node_id` [lib/cuckoo/common/dist_db.py:24-30]() |
| `ExitNodes` | Network exit routing interfaces on workers | `id`, `name` [lib/cuckoo/common/dist_db.py:6-7]() |
| `Task` | Mapping between master tasks and worker tasks | `main_task_id`, `task_id`, `node_id`, `path`, `category`, `retrieved` [lib/cuckoo/common/dist_db.py:32-55]() |

Sources: [lib/cuckoo/common/dist_db.py:6-55](), [conf/default/distributed.conf.default:8-12]()

---

## Distributed REST API Endpoints

The distributed management REST API is implemented using FastAPI in `utils/dist.py` [utils/dist.py:140-143](). It exposes standard endpoints for cluster and node administration, operating on port `9003` by default [docs/book/src/usage/dist.rst:35-53](). 

Authentication can be enforced via an `auth_token` configured in `conf/default/distributed.conf.default`, which clients must supply using the `X-API-Token` HTTP header [docs/book/src/usage/dist.rst:27-38](). Additionally, framework loggers utilize `NoStatusLogFilter` to suppress repetitive `GET /status` polling entries [utils/dist.py:103-110]().

**Diagram: API Request Routing to Code Entities**
```mermaid
graph TD
    subgraph "FastAPI_Application"
        NRA["NodeRootApi\n(GET /node, POST /node)"]
        NA["NodeApi\n(GET /node/name, PUT /node/name, DELETE /node/name)"]
    end

    subgraph "Helper_Functions"
        NLM["node_list_machines(url, apikey)"]
        NLE["node_list_exitnodes(url, apikey)"]
        NS["node_status(url, name, apikey)"]
    end

    subgraph "Worker_Endpoints"
        WM["/machines/list/"]
        WE["/exitnodes/"]
        WS["/cuckoo/status/"]
    end

    NRA -->|"POST: register node"| NLM
    NRA -->|"POST: sync exit nodes"| NLE
    NA -->|"PUT enabled/exitnodes"| NLE
    NLM --> WM
    NLE --> WE
    NS --> WS
```
Sources: [utils/dist.py:103-210](), [docs/book/src/usage/dist.rst:31-135]()

### Endpoint Summary

| HTTP Method | Path | Description & Implementation |
|---|---|---|
| `GET` | `/node` | Returns all enabled worker nodes, URLs, and associated VMs [docs/book/src/usage/dist.rst:47-85]() |
| `POST` | `/node` | Registers a new node, triggering machine discovery via `node_list_machines` [docs/book/src/usage/dist.rst:87-106]() |
| `GET` | `/node/<name>` | Retrieves configuration and status for a specific node [docs/book/src/usage/dist.rst:108-120]() |
| `PUT` | `/node/<name>` | Updates node metadata, API keys, or toggles `enabled` status [docs/book/src/usage/dist.rst:121-139]() |
| `DELETE` | `/node/<name>` | Disables a worker node, suspending task scheduling while retaining database history [docs/book/src/usage/dist.rst:140-150]() |

Sources: [docs/book/src/usage/dist.rst:47-150]()

---

## Node Registration, Status Tracking, and Health Monitoring

### Registration Workflow
When a new node is registered via `POST /node` or through the command line administration tool (`utils/dist.py --register-node`), the master discovers worker resources [docs/book/src/usage/dist.rst:87-106](), [docs/book/src/usage/dist.rst:169-172]():
1.  **Machine Discovery**: The master queries the worker's `/machines/list/` endpoint to populate the `Machine` table [docs/book/src/usage/dist.rst:74-80]().
2.  **Exit Node Synchronization**: If enabled, it queries `/exitnodes/` to populate the `ExitNodes` registry [docs/book/src/usage/dist.rst:93-94]().

### Health Tracking and Failure Detection
Background routines in `utils/dist.py` perform continuous health monitoring using `node_status(url, name, apikey)` to poll worker responsiveness [utils/dist.py:126-130]().

**Diagram: Node Health and Task Status Polling Sequence**
```mermaid
sequenceDiagram
    participant Master as "utils.dist"
    participant Worker as "WorkerNodeApiv2"

    Note over Master,Worker: "node_status(url, name, apikey)"
    Master->>Worker: "GET /cuckoo/status/"
    Worker-->>Master: "{data: {tasks: {...}, machines: {...}}}"

    Note over Master,Worker: "node_fetch_tasks(status, url, apikey)"
    Master->>Worker: "GET /tasks/list/?status=reported&ids=True"
    Worker-->>Master: "{data: [{id, ...}, ...]}"
```
Sources: [utils/dist.py:117-130](), [docs/book/src/usage/dist.rst:148-149]()

*   **Failure Threshold (`dead_count`)**: If a worker node fails consecutive status probes exceeding `dead_count` (default: `5`), the cluster manager marks the node as dead and deactivates task scheduling to that worker [conf/default/distributed.conf.default:13-14](), [utils/dist.py:117-129]().
*   **CLI Administration**: Administrators can manage nodes using built-in command-line arguments [docs/book/src/usage/dist.rst:161-180]():
    *   `--status`: Inspect cluster task queue counts [docs/book/src/usage/dist.rst:163-164]()
    *   `--list-nodes`: List registered nodes and VMs [docs/book/src/usage/dist.rst:167-168]()
    *   `--register-node`: Register worker nodes [docs/book/src/usage/dist.rst:170-172]()
    *   `--modify-node --enable / --disable`: Toggle node active state [docs/book/src/usage/dist.rst:175-180]()

Sources: [conf/default/distributed.conf.default:13-14](), [utils/dist.py:117-130](), [docs/book/src/usage/dist.rst:161-180]()

---

## NFS Mount Management and Rooter Security

When `nfs = yes` is enabled in `conf/default/distributed.conf.default`, CAPEv2 mounts worker storage directories over Network File System for high-performance artifact retrieval [conf/default/distributed.conf.default:19-23](). This is coordinated by `utils/fstab.py` and invoked securely via Unix domain sockets [utils/fstab.py:102-148](), [lib/cuckoo/common/socket_utils.py:14-73]().

*   **`add_nfs_entry(hostname, worker_folder)`**: Validates the NFS hostname (ensuring private IP resolution and adherence to `allowed_networks`), creates the mount directory, adds an entry to `/etc/fstab`, and executes `mount` [utils/fstab.py:53-132]().
*   **`remove_nfs_entry(hostname, worker_folder)`**: Unmounts the worker folder and removes its corresponding entry from `/etc/fstab` [utils/fstab.py:133-148]().
*   **Privileged Socket Proxy**: Because modifying `/etc/fstab` and mounting filesystems requires root privileges, non-root CAPE processes send commands over a Unix datagram socket (`/tmp/cape-fstab`) processed by `utils/fstab.py` using `send_socket_command` [utils/fstab.py:155-177](), [lib/cuckoo/common/socket_utils.py:14-73]().

**Diagram: NFS Fstab Socket Execution Flow**
```mermaid
graph TD
    subgraph "Unprivileged_CAPE_Process"
        SC["send_socket_command(socket_path, command, *args)"]
    end

    subgraph "Root_Privileged_Daemon"
        US["UnixSocketServer\n(/tmp/cape-fstab)"]
        ANE["add_nfs_entry(hostname, worker_folder)"]
        RNE["remove_nfs_entry(hostname, worker_folder)"]
        VAL["_validate_hostname(hostname)"]
    end

    SC -->|"Datagram JSON"| US
    US --> ANE
    US --> RNE
    ANE --> VAL
    RNE --> VAL
```
Sources: [utils/fstab.py:53-154](), [lib/cuckoo/common/socket_utils.py:14-73]()

Sources: [conf/default/distributed.conf.default:19-23](), [utils/fstab.py:53-177](), [lib/cuckoo/common/socket_utils.py:14-73]()

---

## Cluster Administration and SSH Deployments

For multi-node cluster maintenance, CAPEv2 provides an administration utility (`admin/admin.py` and `lib/cuckoo/common/admin_utils.py`) that leverages Paramiko and `SSHJumpClient` to execute commands, synchronize configurations, and deploy file updates across all registered worker nodes [admin/admin.py:31-46](), [lib/cuckoo/common/sshclient.py:31-158]().

*   **`load_workers_list()`**: Queries the distributed API endpoint (`CAPE_DIST_URL`) to dynamically discover active cluster worker IP addresses and hostnames [lib/cuckoo/common/admin_utils.py:96-108]().
*   **SSH Pivoting (`SSHJumpClient`)**: Manages proxied SSH sessions through intermediate jump hosts when direct access to isolated worker nodes is restricted [lib/cuckoo/common/sshclient.py:31-158]().
*   **File Reconnaissance and Synchronization**: Compares file hashes across nodes and automates bulk deployments or log retrieval (`--fetch-process-log`, `--fetch-file`) [admin/admin.py:120-184](), [lib/cuckoo/common/admin_utils.py:111-201]().

Sources: [admin/admin.py:31-197](), [lib/cuckoo/common/admin_utils.py:96-201](), [lib/cuckoo/common/sshclient.py:31-158]()

---

# Page: Retriever and Report Fetching

# Retriever and Report Fetching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conf/default/distributed.conf.default](conf/default/distributed.conf.default)
- [docs/book/src/usage/dist.rst](docs/book/src/usage/dist.rst)
- [lib/cuckoo/common/dist_db.py](lib/cuckoo/common/dist_db.py)
- [lib/cuckoo/common/integrations/file_extra_info_modules/__init__.py](lib/cuckoo/common/integrations/file_extra_info_modules/__init__.py)
- [lib/cuckoo/common/integrations/file_extra_info_modules/msi_extract.py](lib/cuckoo/common/integrations/file_extra_info_modules/msi_extract.py)
- [lib/cuckoo/common/integrations/file_extra_info_modules/readme.md](lib/cuckoo/common/integrations/file_extra_info_modules/readme.md)
- [lib/cuckoo/common/integrations/utils.py](lib/cuckoo/common/integrations/utils.py)
- [lib/cuckoo/common/iocs.py](lib/cuckoo/common/iocs.py)
- [lib/cuckoo/common/socket_utils.py](lib/cuckoo/common/socket_utils.py)
- [lib/cuckoo/core/processing_engine/pebble.py](lib/cuckoo/core/processing_engine/pebble.py)
- [tests/reporter_tests.py](tests/reporter_tests.py)
- [tests/test_dist_db.py](tests/test_dist_db.py)
- [tests/test_file_extra_info.py](tests/test_file_extra_info.py)
- [tests/test_fstab_path_traversal.py](tests/test_fstab_path_traversal.py)
- [tests/test_pebble_engine.py](tests/test_pebble_engine.py)
- [tests/test_yara_x_thread_affinity.py](tests/test_yara_x_thread_affinity.py)
- [utils/dist.py](utils/dist.py)
- [utils/fstab.py](utils/fstab.py)

</details>



## Purpose and Scope

This page details the **Retriever** system, the background orchestration layer in CAPEv2's distributed architecture that continuously fetches completed analysis reports from worker nodes, coordinates storage synchronization, manages worker cleanup, and supervises background execution threads. The Retriever operates within the master server control script `utils/dist.py` [utils/dist.py:559-617]().

For general node topology, see **8.1 Master-Worker Architecture** and **8.2 Node Management**. For distributed database and storage backends, see **8.4 Distributed Storage and Scaling**.

Sources: [utils/dist.py:559-617]()

---

## Retriever Architecture Overview

The `Retriever` orchestrates distributed coordination using a set of dedicated daemon threads managed by a thread supervisor loop [utils/dist.py:559-617]().

### Component Mapping

| Component Name | Function / Target | Role & Implementation |
|----------------|-------------------|-----------------------|
| **Thread Supervisor** | `Retriever.run()` | Supervises active daemon threads, restarting them if terminated [utils/dist.py:559-617]() |
| **Task Fetcher** | `fetcher()` | Periodically queries worker nodes for completed tasks and populates `fetcher_queue` [utils/dist.py:743-835]() |
| **REST Report Fetcher** | `fetch_latest_reports()` | Retrieves analysis reports over the worker REST API [utils/dist.py:1003-1124]() |
| **NFS Report Fetcher** | `fetch_latest_reports_nfs()` | Copies analysis trees directly from shared NFS mounts [utils/dist.py:867-1002]() |
| **Worker Cleaner** | `remove_from_worker()` | Batches and deletes completed analysis tasks from worker storage [utils/dist.py:1126-1163]() |
| **Failed Cleaner** | `failed_cleaner()` | Reconciles tasks that failed during analysis or processing [utils/dist.py:689-741]() |
| **Notification Loop** | `notification_loop()` | Dispatches external webhooks and task callbacks [utils/dist.py:643-687]() |
| **Disk Space Monitor** | `free_space_mon()` | Monitors available local storage via `free_space_monitor` [utils/dist.py:619-641]() |

Sources: [utils/dist.py:559-617](), [utils/dist.py:619-641](), [utils/dist.py:643-687](), [utils/dist.py:689-741](), [utils/dist.py:743-835](), [utils/dist.py:867-1002](), [utils/dist.py:1003-1124](), [utils/dist.py:1126-1163]()

---

## Thread Supervisor System

The `Retriever` class implements a supervisory loop that runs continuously, inspecting health metrics of the worker threads and restarting any dead routines.

### Diagram: Thread Supervisor Code Entities and Supervision Flow

```mermaid
graph TD
    subgraph "Code_Entity_Space"
        RetrieverRun["Retriever.run()"] --> StopDist["stop_dist.is_set()"]
        StopDist -->|False| CheckThreads["Check thread.is_alive()"]
        CheckThreads -->|Dead| RespawnThread["Spawn new threading.Thread"]
        RespawnThread --> StartThread["thread.start()"]
        StartThread --> UpdateDict["active_threads[name] = thread"]
        
        subgraph "Supervised_Targets"
            T1["fetcher"]
            T2["fetch_latest_reports"]
            T3["fetch_latest_reports_nfs"]
            T4["remove_from_worker"]
            T5["failed_cleaner"]
            T6["notification_loop"]
            T7["free_space_mon"]
        end
    end
```

**Implementation Details:**
- Threads are instantiated with `daemon=True` to guarantee clean process termination [utils/dist.py:567]().
- The supervisor loop checks thread health every 600 seconds [utils/dist.py:615]().
- If a thread crashes or exits unexpectedly, an error is logged via `log.critical()` and a replacement thread is spawned immediately [utils/dist.py:603-608]().
- Distributed database connections are protected against pool exhaustion and timeouts using `SessionWrapper` and `restart_db_connection()` [utils/dist.py:151-196](), [tests/test_dist_db.py:58-106]().

Sources: [utils/dist.py:151-196](), [utils/dist.py:559-617](), [tests/test_dist_db.py:58-106]()

---

## Report Fetching Methods

CAPEv2 supports two primary transport mechanisms for pulling completed reports from worker nodes to the master node: **REST API** and **NFS**, controlled via `restapi` and `nfs` flags in `distributed.conf` [conf/default/distributed.conf.default:22-23](), [utils/dist.py:121-122](). Additionally, when deploying with **Go Fast-Fetcher** or central storage architectures (`submit_only = yes`), workers can autonomously push data or bypass master-side pulling [conf/default/distributed.conf.default:28]().

### Diagram: Fetch Mechanism Selection and Queue Flow

```mermaid
graph TD
    subgraph "Configuration_Space"
        Conf["distributed.conf"] --> CheckNFS["nfs = yes"]
        Conf --> CheckREST["restapi = yes"]
        Conf --> CheckSubmitOnly["submit_only = yes"]
    end

    subgraph "Execution_Code_Entities"
        CheckNFS -->|True| RunNFS["fetch_latest_reports_nfs()"]
        CheckREST -->|True| RunREST["fetch_latest_reports()"]
        CheckSubmitOnly -->|True| SkipPull["Bypass Master Puller"]
        
        FetcherThread["fetcher()"] --> PutQueue["fetcher_queue.put()"]
        PutQueue --> RunNFS
        PutQueue --> RunREST
    end
```

Sources: [conf/default/distributed.conf.default:1-29](), [utils/dist.py:121-122](), [docs/book/src/usage/dist.rst:1-204]()

---

## REST API Report Fetching

When `restapi = yes` is set [utils/dist.py:122](), the master node executes `fetch_latest_reports()` to request task JSON reports and artifacts over HTTP.

### Execution Flow

1. The `fetcher()` thread queries workers via `node_fetch_tasks()` for tasks marked as `reported` [utils/dist.py:743-835]().
2. Matching task items are placed into the thread-safe `fetcher_queue` [utils/dist.py:821]().
3. Worker threads running `fetch_latest_reports()` consume from the queue, query the distributed SQL database (`dist_db`) [utils/dist.py:1003-1020](), and fetch the report payload via `node_get_report()` [utils/dist.py:251-273]().
4. The master imports the report JSON, saves binary artifacts into `/storage/binaries/` [utils/dist.py:1049-1065](), updates the primary database status to `TASK_DISTRIBUTED_COMPLETED` [utils/dist.py:1086](), and queues the task for worker deletion [utils/dist.py:1115]().

Sources: [utils/dist.py:251-273](), [utils/dist.py:743-835](), [utils/dist.py:1003-1124]()

---

## NFS Report Fetching and Go Fast-Fetcher

When `nfs = yes` is enabled, the master avoids HTTP transfer overhead by mounting worker analysis folders via Network File System (NFS) [utils/dist.py:121]().

### NFS Management & Fstab Integration

- Worker NFS mount points are provisioned under `$CAPE_ROOT/$mount_folder/$worker_name/` [conf/default/distributed.conf.default:32](), [docs/book/src/usage/dist.rst:204]().
- The helper utility `utils/fstab.py` manages `/etc/fstab` entries and mount/unmount commands securely via Unix domain sockets (`/tmp/cape-fstab`) [conf/default/distributed.conf.default:33](), [utils/fstab.py:42-148](), [lib/cuckoo/common/socket_utils.py:14-73]().
- Input validation in `utils/fstab.py` enforces private IP restrictions (`_is_private_nfs_ip`), CIDR checks (`allowed_networks`), and path traversal prevention (`_resolve_worker_path`) [utils/fstab.py:46-99](), [tests/test_fstab_path_traversal.py:1-168]().
- The `fetch_latest_reports_nfs()` function locates the analysis directory on the worker mount and performs a high-speed local tree copy using `shutil.copytree()` while respecting `dist_ignore_patterns` [utils/dist.py:111](), [utils/dist.py:867-1002]().

Sources: [conf/default/distributed.conf.default:30-41](), [utils/dist.py:111](), [utils/dist.py:121](), [utils/dist.py:867-1002](), [utils/fstab.py:42-148](), [lib/cuckoo/common/socket_utils.py:14-73](), [tests/test_fstab_path_traversal.py:1-168](), [docs/book/src/usage/dist.rst:204]()

---

## Cleanup Operations and Supervision

Worker storage maintenance is handled by dedicated background cleaner routines.

- **Worker Cleanup:** `remove_from_worker()` aggregates completed tasks in batches of up to 50 per node [utils/dist.py:1136]() and dispatches bulk delete operations via `node_delete_tasks()` (`POST /tasks/delete_many/`) [utils/dist.py:320-360](). To prevent stale retries from affecting re-provisioned worker IDs, re-queued deletion attempts are bounded by `CLEANER_MAX_RETRIES = 10` [utils/dist.py:64-70]().
- **Failed Task Cleanup:** `failed_cleaner()` monitors tasks that encountered runtime or processing exceptions, updating the primary task status to `TASK_FAILED_REPORTING` [utils/dist.py:689-741]() and scheduling worker artifact removal [utils/dist.py:726]().

Sources: [utils/dist.py:64-70](), [utils/dist.py:320-360](), [utils/dist.py:689-741](), [utils/dist.py:1126-1163]()

---

# Page: Distributed Storage and Scaling

# Distributed Storage and Scaling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/cuckoo/common/artifact_storage.py](lib/cuckoo/common/artifact_storage.py)
- [lib/cuckoo/common/central_guac.py](lib/cuckoo/common/central_guac.py)
- [lib/cuckoo/common/central_mode.py](lib/cuckoo/common/central_mode.py)
- [lib/cuckoo/common/hunt_query.py](lib/cuckoo/common/hunt_query.py)
- [lib/cuckoo/common/job_directory.py](lib/cuckoo/common/job_directory.py)
- [lib/cuckoo/common/storage_backend.py](lib/cuckoo/common/storage_backend.py)
- [modules/reporting/centralstore.py](modules/reporting/centralstore.py)
- [tests/test_artifact_jobid.py](tests/test_artifact_jobid.py)
- [tests/test_central_guac_jobid.py](tests/test_central_guac_jobid.py)
- [tests/test_central_mode.py](tests/test_central_mode.py)
- [tests/test_tenancy_optional.py](tests/test_tenancy_optional.py)
- [web/analysis/central_scope.py](web/analysis/central_scope.py)
- [web/analysis/central_views.py](web/analysis/central_views.py)
- [web/analysis/test_central_delete.py](web/analysis/test_central_delete.py)
- [web/analysis/test_central_scope.py](web/analysis/test_central_scope.py)

</details>



## Purpose and Scope

This page documents the storage, data coordination, and scaling mechanisms for CAPEv2 distributed deployments. It details how the master node coordinates worker clusters, manages database connections, handles artifact storage via abstract storage seams, and enforces multitenancy and security boundaries.

The core components and subsystems covered include:
1. **Distributed Database (`dist_db`) & Session Resilience**: Central SQLAlchemy-based database tracking task assignments (`Task`), worker nodes (`Node`), machines (`Machine`), and exit nodes (`ExitNodes`), coupled with connection recovery wrappers [lib/cuckoo/common/dist_db.py:29-123](), [utils/dist.py:151-210]().
2. **Central-Mode S3 Artifact Backend & Seam (`centralstore.py`, `artifact_storage.py`, & `storage_backend.py`)**: Vendor-neutral abstractions routing read and write operations across local filesystems, S3-compatible object stores, or shared mounts with strict path traversal checks [lib/cuckoo/common/artifact_storage.py:21-108](), [modules/reporting/centralstore.py:74-114](), [tests/test_central_mode.py:89-140]().
3. **Task Lifecycle and Job-to-Worker Routing (`job_directory.py` & `central_guac.py`)**: Pluggable job-to-worker directory resolution mapping broker job identifiers to remote worker private IPs and libvirt DSNs for interactive Guacamole sessions [lib/cuckoo/common/central_guac.py:1-141](), [lib/cuckoo/common/job_directory.py:1-152]().
4. **Multitenancy, Visibility Stamping, and Security Stacks (`central_views.py` & `central_scope.py`)**: Central-mode artifact serving and security-critical authorization queries that map global `job_id` keys to analysis documents while respecting tenant boundaries [web/analysis/central_views.py:24-100](), [web/analysis/central_scope.py:1-57]().
5. **Cleanup Coordination and Data Management**: Asynchronous retention management, storage monitoring, and scoped document deletion [web/analysis/test_central_delete.py:1-123](), [utils/dist.py:66-70]().

Sources: [lib/cuckoo/common/dist_db.py:29-123](), [utils/dist.py:151-210](), [lib/cuckoo/common/artifact_storage.py:21-108](), [modules/reporting/centralstore.py:74-114](), [lib/cuckoo/common/central_guac.py:1-141](), [lib/cuckoo/common/job_directory.py:1-152](), [web/analysis/central_views.py:24-100](), [web/analysis/central_scope.py:1-57](), [tests/test_central_mode.py:89-140](), [web/analysis/test_central_delete.py:1-123]()

## Distributed Database (`dist_db`) Implementation

The `dist_db` module serves as the authoritative cluster state ledger for the master node. Built on SQLAlchemy, it manages worker node registrations, virtual machine inventories, and task routing decouplings [lib/cuckoo/common/dist_db.py:29-123]().

### Key Data Models and Mappings

| Class | Table Name | Purpose | Code Pointer |
| :--- | :--- | :--- | :--- |
| `Node` | `node` | Stores worker metadata including API URLs, authentication keys, and operational state | [lib/cuckoo/common/dist_db.py:51-66]() |
| `Machine` | `machine` | Tracks analysis VMs available on each worker node, linked via relational foreign keys | [lib/cuckoo/common/dist_db.py:85-96]() |
| `Task` | `task` | Maps a master `main_task_id` to a worker-local `task_id`, tracking execution state | [lib/cuckoo/common/dist_db.py:97-123]() |
| `ExitNodes` | `exitnodes` | Manages proxy, VPN, and network routing exit nodes associated with cluster workers | [lib/cuckoo/common/dist_db.py:29-49]() |

### Connection Resilience and Pool Management

Distributed poll loops are susceptible to socket timeouts, PostgreSQL idle drops, and pool exhaustion. To maintain resilience, `utils/dist.py` implements `restart_db_connection()` and a `SessionWrapper` class that intercepts SQLAlchemy exceptions, rolls back invalid transactions, and forces engine pool disposal upon encountering disconnect signatures [utils/dist.py:151-210]().

Title: "DistDbTaskLifecycle"
```mermaid
graph TD
    MasterTask["MasterTaskSubmission"] --> DistDbTask["Task\nlib/cuckoo/common/dist_db.py"]
    DistDbTask --> AssignNode["NodeAssignment\nNode.id"]
    AssignNode --> WorkerExecution["WorkerLocalExecution\nTask.task_id"]
    WorkerExecution --> WorkerFinished["TaskFinished\nTask.finished = True"]
    WorkerFinished --> RetrieverFetch["RetrieverCollection\nTask.retrieved = True"]
```
Sources: [lib/cuckoo/common/dist_db.py:29-123](), [utils/dist.py:151-210]()

## Central-Mode Architecture and S3 Artifact Backend

When central mode is enabled, CAPEv2 decouples artifact generation from local filesystems, routing reporting payloads to S3-compatible object stores or shared network mounts [lib/cuckoo/common/artifact_storage.py:1-8](), [modules/reporting/centralstore.py:1-13]().

### Storage Backends and Resolution
The `get_artifact_store()` factory inspects `[central_mode]` settings inside `lib/cuckoo/common/central_mode.py` to instantiate either a `LocalFSStore` (backing shared network mounts or single-node trees) or an `S3Store` (utilizing `boto3` for AWS S3, MinIO, or Ceph endpoints) [tests/test_central_mode.py:89-140](). 

Path safety is enforced at the storage seam: `_is_safe_job_id()` checks job identifiers against `_SAFE_JOB_ID_RE` (an alphanumeric anchor pattern) and rejects traversal tokens (`..`, `/`), preventing path traversal attacks [lib/cuckoo/common/artifact_storage.py:53-61](). Similarly, `_safe_relpath()` guards against malformed or absolute relative paths before file materialization or streaming [lib/cuckoo/common/artifact_storage.py:25-33]().

### The Ingest Seam (`CentralStore`)
`CentralStore` runs as a reporting plugin at order `9998`—right before the native MongoDB reporting module at order `9999` [modules/reporting/centralstore.py:74-79](). It resolves the global `job_id` via `resolve_job_id()` [modules/reporting/centralstore.py:40-71](), stamps `results["info"]["job_id"]` [modules/reporting/centralstore.py:107](), rewrites `info.id` to align with the central task ID when using the broker [modules/reporting/centralstore.py:109-114](), and ships the complete analysis tree to the configured `ArtifactStore` [modules/reporting/centralstore.py:79-114]().

Title: "CentralModeDataFlow"
```mermaid
sequenceDiagram
    participant W as "CentralStore\nmodules/reporting/centralstore.py"
    participant SB as "ArtifactStore\nlib/cuckoo/common/storage_backend.py"
    participant AS as "artifact_storage\nlib/cuckoo/common/artifact_storage.py"
    participant CV as "central_views\nweb/analysis/central_views.py"
    participant CM as "CentralModeConfig\nlib/cuckoo/common/central_mode.py"

    W->>CM: "central_mode_config()"
    W->>SB: "get_artifact_store(cfg)"
    W->>W: "resolve_job_id(info.custom, analysis_id)"
    W->>AS: "_is_safe_job_id(job_id)"
    W->>SB: "put_file(analysis_path, job_id, relpath)"
    Note over SB: "Stored at prefix/job_id/..."

    CV->>AS: "central_job_id_for_task(task_id)"
    AS->>AS: "job_id_from_custom(task.custom)"
    AS->>SB: "stream(job_id, relpath)"
    SB-->>CV: "BinaryStream"
```
Sources: [lib/cuckoo/common/artifact_storage.py:21-108](), [modules/reporting/centralstore.py:40-114](), [lib/cuckoo/common/storage_backend.py](), [lib/cuckoo/common/central_mode.py:69-126](), [tests/test_central_mode.py:89-140]()

## Task Lifecycle and Job-to-Worker Routing

In distributed setups, interactive features such as Guacamole remote desktop sessions require routing requests to the specific ephemeral worker hosting a task's active virtual machine [lib/cuckoo/common/central_guac.py:1-14]().

### Job Directory Resolution
The `lib/cuckoo/common/job_directory.py` module defines a vendor-neutral abstraction via `JobDirectory` and `JobLocation` [lib/cuckoo/common/job_directory.py:23-85](). 
- `BrokerHttpJobDirectory` queries the broker's status API (`GET {broker_url}/api/status/{job_id}`) using a Bearer token [lib/cuckoo/common/job_directory.py:111-138]().
- `DynamoJobDirectory` reads directly from an AWS DynamoDB table keyed by `job_id` [lib/cuckoo/common/job_directory.py:87-109]().

Both backends pass records through `loc_from_item()`, which validates worker IP addresses using `_valid_worker_ip()` to prevent URI injection or SSRF attacks against libvirt or internal APIs [lib/cuckoo/common/job_directory.py:47-75]().

Title: "JobDirectoryRouting"
```mermaid
graph TD
    GuacView["GuacamoleView\nweb/guac/"] --> WorkerIp["worker_ip_for_task()\nlib/cuckoo/common/central_guac.py"]
    WorkerIp --> JobDir["get_job_directory()\nlib/cuckoo/common/job_directory.py"]
    JobDir --> HttpDir["BrokerHttpJobDirectory\nGET /api/status/{job_id}"]
    JobDir --> DynamoDir["DynamoJobDirectory\nDynamoDB.get_item()"]
    HttpDir --> Loc["JobLocation\nworker_ip + cape_task_id"]
    DynamoDir --> Loc
    Loc --> Dsn["_libvirt_ssh_dsn()\nqemu+ssh://..."]
```
Sources: [lib/cuckoo/common/central_guac.py:1-103](), [lib/cuckoo/common/job_directory.py:23-152]()

## Multitenancy, Visibility Stamping, and Security Stacks

When operating in **Central Mode**, data isolation and secure access are governed by `central_views.py` and `central_scope.py` [web/analysis/central_views.py:1-15](), [web/analysis/central_scope.py:1-23]().

### Visibility Stamping and Authorization
When a report is accessed in Central Mode, `central_analysis_query` constructs a MongoDB query filtered by the viewer's security `scope` [web/analysis/central_views.py:57-67](). For bridged tasks, the unique `info.job_id` acts as the primary key, preventing collisions across workers sharing local sequence IDs [web/analysis/central_views.py:68-80](). The `job_id` is parsed from the task's `custom` field using `job_id_from_custom()` [lib/cuckoo/common/artifact_storage.py:64-108]().

### Fail-Closed Security Contracts
The system enforces a strict fail-closed contract. If the multitenancy resolution layer encounters a runtime error, exceptions propagate rather than defaulting to an open see-all state [web/analysis/test_central_scope.py:47-57](). For un-reconciled tasks, query terms are pinned directly to the authorized `task_id` to prevent cross-tenant `job_id` spoofing [web/analysis/central_views.py:84-97](), [web/analysis/test_central_scope.py:88-99]().

Title: "DistributedMultitenancyMapping"
```mermaid
graph LR
    subgraph "MasterControlPlane"
        MasterDB["Database\nlib/cuckoo/core/database.py"]
        CentralTask["Task\ncustom: 'job_id=ui-5'\ntenant_id: 5"]
    end

    subgraph "WorkerExecutionPlane"
        DistDB["dist_db\nlib/cuckoo/common/dist_db.py"]
        LocalDB["WorkerDB\nTask ID: 25"]
        DistTask["Task\nmain_task_id: 100\ntask_id: 25"]
    end

    subgraph "StoragePlane"
        Mongo["MongoDB\nweb/analysis/central_views.py"]
        ReportDoc["ReportDoc\ninfo.job_id: 'ui-5'\ninfo.id: 100"]
    end

    DistTask -->|"Maps"| CentralTask
    DistTask -->|"Maps"| LocalDB
    LocalDB -->|"Generates"| ReportDoc
    ReportDoc -->|"central_analysis_query()\nweb/analysis/central_views.py"| Mongo
    MasterDB -- "Resolves job_id_from_custom\nlib/cuckoo/common/artifact_storage.py" --> ReportDoc
```
Sources: [web/analysis/central_views.py:57-109](), [lib/cuckoo/common/dist_db.py:97-123](), [web/analysis/test_central_scope.py:47-57](), [lib/cuckoo/common/artifact_storage.py:64-108]()

## Cleanup Coordination and Data Management

### Cleanup Coordination
Distributed clusters maintain storage hygiene through coordination routines that purge expired SQL records, MongoDB analysis documents, and filesystem/object-store artifacts in tandem. The `central_delete_analysis` function handles object store and document deletion for central tasks, ensuring target validation before pruning and logging zero-match attempts rather than failing silently [web/analysis/central_views.py](), [web/analysis/test_central_delete.py:1-123](). Bounded retry policies prevent stale cleaner operations from corrupting re-provisioned worker spaces [utils/dist.py:66-70]().

### Database Deduplication and Normalization
To scale MongoDB performance across large deployments, CAPEv2 normalizes detonation-independent file attributes into a shared `files` collection keyed by SHA256 hashes, avoiding redundant storage of dropped payloads and static analysis metadata [conf/default/reporting.conf.default:89-120]().

Sources: [utils/dist.py:66-70](), [web/analysis/central_views.py](), [web/analysis/test_central_delete.py:1-123](), [conf/default/reporting.conf.default:89-120]()

---

# Page: Configuration and Dependencies

# Configuration and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [custom/.gitignore](custom/.gitignore)
- [docs/book/src/installation/host/configuration.rst](docs/book/src/installation/host/configuration.rst)
- [docs/book/src/usage/rooter.rst](docs/book/src/usage/rooter.rst)
- [docs/book/src/usage/start.rst](docs/book/src/usage/start.rst)
- [lib/cuckoo/common/config.py](lib/cuckoo/common/config.py)
- [lib/cuckoo/common/constants.py](lib/cuckoo/common/constants.py)
- [tests/test_config.py](tests/test_config.py)

</details>



This page serves as a high-level guide to CAPEv2's configuration system, dependency management framework, and environment customization [lib/cuckoo/common/config.py:28-135](), [docs/book/src/installation/host/configuration.rst:5-28](). CAPEv2 utilizes a hierarchical INI configuration parser and modular directory trees to maintain and customize malware analysis pipelines.

As a parent page, this section provides an architectural overview. For deep technical details, refer to the child pages:
- [Configuration Files](#9.1) — Documenting `cuckoo.conf`, `processing.conf`, `reporting.conf`, `auxiliary.conf` structure and key options.
- [Dependency Management](#9.2) — Explaining package management, core dependencies, and requirements CI workflows.
- [Community Modules](#9.3) — Documenting community downloads, signatures, modules, and the `custom/` override tree.

---

## Configuration System

CAPEv2 manages runtime behavior through INI-style configuration files located under the `conf/` directory, backed by default templates (`conf/default/*.conf.default`) and user-supplied overrides [lib/cuckoo/common/config.py:123-126](). The configuration subsystem supports environment variable interpolation using the `%(ENV:VARIABLE)s` format, allowing secure injection of secrets like API keys without committing them to disk [lib/cuckoo/common/config.py:58-58](), [tests/test_config.py:130-155]().

To prevent configuration drift during updates, operators should maintain custom modifications inside the `custom/conf/` directory or modular `.conf.d/` subdirectories rather than editing default templates [docs/book/src/installation/host/configuration.rst:19-28]().

### Configuration Entity Relationships

Title: "Configuration System Mapping to Code Entities"
```mermaid
graph TB
    subgraph "Natural Language Space"
        DefaultTemplates["Default Configuration Templates"]
        UserOverrides["User Custom Overrides"]
        EnvInterpolation["Environment Variables"]
    end

    subgraph "Code Entity Space"
        BaseParser["_BaseConfig Class<br/>lib.cuckoo.common.config._BaseConfig"]
        ConfigClass["Config Class<br/>lib.cuckoo.common.config.Config"]
        ConfigMeta["ConfigMeta Metaclass<br/>lib.cuckoo.common.config.ConfigMeta"]
        GetFilesToRead["_get_files_to_read()<br/>lib.cuckoo.common.config.Config._get_files_to_read"]
        ReadFiles["_read_files()<br/>lib.cuckoo.common.config._BaseConfig._read_files"]
    end

    DefaultTemplates --> GetFilesToRead
    UserOverrides --> GetFilesToRead
    EnvInterpolation --> ReadFiles

    GetFilesToRead --> ConfigClass
    ConfigClass -- "inherits" --> BaseParser
    ConfigClass -- "managed by" --> ConfigMeta
    ReadFiles -- "parses INI" --> BaseParser
```
*Figure 1: Bridging Configuration Concepts to `lib.cuckoo.common.config` Entities.*

Sources: [lib/cuckoo/common/config.py:28-135](), [docs/book/src/installation/host/configuration.rst:5-28](), [tests/test_config.py:130-155]()

For a comprehensive breakdown of individual configuration options across `cuckoo.conf`, `reporting.conf`, `auxiliary.conf`, and machinery configurations, see [Configuration Files](#9.1).

---

## Dependency Management

CAPEv2 coordinates a complex set of dependencies required for static file inspection, dynamic sandboxing, web interface operations, and database persistence [docs/book/src/usage/start.rst:44-51](). System paths, storage directories, and version constants are centrally defined in `lib/cuckoo/common/constants.py` [lib/cuckoo/common/constants.py:8-15]().

### Dependency and Constants Architecture

Title: "Dependency Packaging Mapping to Code Entities"
```mermaid
graph TD
    subgraph "Natural Language Space"
        ProjectRoots["Storage and Roots"]
        IgnoreRules["Custom Ignore Filters"]
        ConfigTestBed["Configuration Test Bed"]
        ConfigParserEngine["Configuration Parser Engine"]
    end

    subgraph "Code Entity Space"
        ConstantsFile["Constants and Roots<br/>lib.cuckoo.common.constants"]
        CustomGitignore["Custom Ignore Rules<br/>custom/.gitignore"]
        TestConfig["Configuration Tests<br/>tests.test_config"]
        ConfigModule["Configuration Module<br/>lib.cuckoo.common.config"]
    end

    ProjectRoots --> ConstantsFile
    IgnoreRules --> CustomGitignore
    ConfigTestBed --> TestConfig
    ConfigParserEngine --> ConfigModule
```
*Figure 2: Bridging Packaging Terminology to Code Entities.*

Sources: [lib/cuckoo/common/constants.py:8-15](), [custom/.gitignore:1-4](), [tests/test_config.py:10-31](), [lib/cuckoo/common/config.py:28-135]()

For detailed installation workflows, environment configurations, and dependency comparison, see [Dependency Management](#9.2).

---

## Community Modules

The CAPEv2 ecosystem supports dynamic extensibility via community-contributed signatures, YARA rules, and auxiliary scripts. Local modifications and custom module additions are managed safely through the `custom/` directory tree, isolating user-provided extensions from core source code updates [docs/book/src/installation/host/configuration.rst:19-28](), [lib/cuckoo/common/constants.py:10-11](), [custom/.gitignore:1-4]().

Sources: [docs/book/src/installation/host/configuration.rst:19-28](), [lib/cuckoo/common/constants.py:10-11](), [custom/.gitignore:1-4]()

For advanced usage of community scripts and override management, see [Community Modules](#9.3).

---

# Page: Configuration Files

# Configuration Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conf/default/processing.conf.default](conf/default/processing.conf.default)
- [custom/.gitignore](custom/.gitignore)
- [docs/book/src/installation/host/configuration.rst](docs/book/src/installation/host/configuration.rst)
- [docs/book/src/usage/rooter.rst](docs/book/src/usage/rooter.rst)
- [docs/book/src/usage/start.rst](docs/book/src/usage/start.rst)
- [lib/cuckoo/common/config.py](lib/cuckoo/common/config.py)
- [lib/cuckoo/common/constants.py](lib/cuckoo/common/constants.py)
- [lib/cuckoo/common/logtbl.py](lib/cuckoo/common/logtbl.py)
- [lib/cuckoo/common/network_utils.py](lib/cuckoo/common/network_utils.py)
- [modules/processing/behavior.py](modules/processing/behavior.py)
- [modules/processing/memory.py](modules/processing/memory.py)
- [tests/test_config.py](tests/test_config.py)
- [web/analysis/templatetags/generic_tags.py](web/analysis/templatetags/generic_tags.py)
- [web/apikey/context_processors.py](web/apikey/context_processors.py)
- [web/apikey/policy.py](web/apikey/policy.py)
- [web/apikey/templates/apikey/list.html](web/apikey/templates/apikey/list.html)
- [web/templates/account/login.html](web/templates/account/login.html)
- [web/templates/analysis/behavior/_tree.html](web/templates/analysis/behavior/_tree.html)
- [web/templates/analysis/strace/_tree.html](web/templates/analysis/strace/_tree.html)
- [web/templates/error.html](web/templates/error.html)
- [web/web/local_settings.py](web/web/local_settings.py)

</details>



The configuration subsystem of CAPEv2 manages system-wide parameters, core orchestration settings, virtualization machinery, post-analysis processing modules, and auxiliary tools through a hierarchical, INI-based configuration architecture.

Sources: [lib/cuckoo/common/config.py:1-144](), [docs/book/src/installation/host/configuration.rst:1-15]()

## Configuration System Architecture

CAPEv2 implements a multi-layered configuration loading strategy via the `_BaseConfig` and `Config` classes defined in `lib/cuckoo/common/config.py`. The system merges default templates, user-defined configurations, fragment directories (`.conf.d/`), custom override paths, and environment variables into structured Python objects using a Singleton pattern powered by `ConfigMeta` [lib/cuckoo/common/config.py:28-136]().

### Configuration Hierarchy and Locations

Configuration files are loaded and merged in the following ascending order of precedence (later sources override earlier ones):
1. **Default Templates**: `conf/default/<name>.conf.default` [lib/cuckoo/common/config.py:123]().
2. **Standard User Configs**: `conf/<name>.conf` [lib/cuckoo/common/config.py:125]().
3. **Configuration Fragments**: `conf/<name>.conf.d/*.conf` (loaded lexicographically) [lib/cuckoo/common/config.py:126]().
4. **Custom Overrides**: `custom/conf/<name>.conf` and `custom/conf/<name>.conf.d/*.conf` [lib/cuckoo/common/config.py:127-128]().
5. **Environment Overrides**: If `CAPE_CD` is specified in `os.environ`, it inspects that directory for final overrides [lib/cuckoo/common/config.py:130-131]().

Sources: [lib/cuckoo/common/config.py:1-136]()

### Code Entity: Configuration Classes and Parsing
The `Config` class delegates parsing to `configparser.ConfigParser`, dynamically casting INI values into booleans, integers, or strings while preserving environment variable lookups [lib/cuckoo/common/config.py:55-94]().

| Class / Function | Role | Source Location |
| :--- | :--- | :--- |
| `Config` | Primary singleton config loader for host-side modules | [lib/cuckoo/common/config.py:115-136]() |
| `AnalysisConfig` | Loads task-specific `analysis.conf` files for guest execution | [lib/cuckoo/common/config.py:138-144]() |
| `_BaseConfig._read_files` | Reads file iterables, strips comments, maps types | [lib/cuckoo/common/config.py:55-94]() |
| `parse_options` | Parses comma-separated analysis option strings into a dictionary | [lib/cuckoo/common/config.py:16-25]() |

Sources: [lib/cuckoo/common/config.py:1-144](), [tests/test_config.py:1-30]()

## Core Configuration Files

### cuckoo.conf
The main orchestration configuration file for the CAPEv2 host, containing parameters for engine scheduling, database connectivity, and the result server.
* **`[cuckoo]` section**: Defines global engine options such as `machinery` (e.g., `kvm`, `az`, `aws`), `max_analysis_count`, and disk space thresholds (`freespace` defaults to 50000 MB) [docs/book/src/installation/host/configuration.rst:49-57]().
* **`[resultserver]` section**: Configures the host `ip` and `port` where the guest agent and monitoring DLL report back data [docs/book/src/installation/host/configuration.rst:50-51]().
* **`[database]` section**: Specifies the SQLAlchemy connection string linking to the primary relational database [docs/book/src/installation/host/configuration.rst:51-52]().

Sources: [docs/book/src/installation/host/configuration.rst:38-62]()

### processing.conf
Controls post-analysis data extraction and enrichment pipeline stages. Each section corresponds to an execution module under `modules/processing/`.

| Module Section | Key Options | Description |
| :--- | :--- | :--- |
| `[behavior]` | `ram_boost`, `analysis_call_limit`, `ram_mmap` | Toggles and resource limits for parsing BSON behavior logs [conf/default/processing.conf.default:35-61]() |
| `[network]` | `dnswhitelist`, `process_map`, `country_lookup` | Controls PCAP analysis, GeoIP enrichment, and process-to-network attribution [conf/default/processing.conf.default:101-127]() |
| `[virustotal]` | `key`, `do_file_lookup`, `cache_default` | Integrates VirusTotal scanning and API key management [conf/default/processing.conf.default:180-200]() |
| `[suricata]` | `runmode`, `evelog`, `bin` | Configures Suricata network threat detection integration [conf/default/processing.conf.default:202-230]() |
| `[magika]` | `prediction_mode`, `min_score`, `max_file_size` | Google Magika deep-learning content type identification [conf/default/processing.conf.default:162-179]() |
| `[decryptpcap]` | `gogorobocap`, `pcapsrc` | TLS/SSL traffic decryption pipeline configuration [conf/default/processing.conf.default:128-135]() |

Sources: [conf/default/processing.conf.default:1-238]()

### reporting.conf
Defines persistent export channels and reporting backends (such as MongoDB and Elasticsearch) for structured analysis results.
* **`[mongodb]`**: Configures `host`, `port`, `db`, `username`, `password`, and connection timeouts for document storage.
* **`[elasticsearchdb]`**: Configures index patterns, bulk-insertion batch sizes, SSL certificates, and authentication credentials.

Sources: [docs/book/src/installation/host/configuration.rst:1-15]()

### auxiliary.conf
Defines modules that execute concurrently alongside the guest virtualization environment during sample analysis [docs/book/src/installation/host/configuration.rst:68-72]().
* **`[auxiliary_modules]` section**: Enables or disables various auxiliary modules within the VM. Examples include `browser`, `curtain`, `digisig`, `disguise`, `human_windows`, `screenshots_windows`, `tlsdump`, `filecollector`, and ETW logging modules like `wmi_etw`, `dns_etw`, `amsi_etw`, `network_etw` [conf/default/auxiliary.conf.default:2-36]().
* **`[AzSniffer]` section**: Configures the use of Azure Network Watcher packet capture. If enabled, the standard sniffer should be disabled to avoid concurrent PCAP generation [conf/default/auxiliary.conf.default:38-40]().
* **`[sniffer]` section**: Controls the `tcpdump` sniffer. Key options include `enabled`, `remote`, `tcpdump` path, `interface`, and `bpf` (Berkeley Packet Filter) [conf/default/auxiliary.conf.default:42-59]().
* **`[QemuScreenshots]` section**: Enables QEMU-based screenshot capture. Requires `screenshots_linux` and `screenshots_windows` under `[auxiliary_modules]` to be disabled [conf/default/auxiliary.conf.default:67-70]().
* **`[Mitmdump]` section**: Configures `mitmdump` (mitmproxy) for generating `dump.har` files [conf/default/auxiliary.conf.default:72-75]().
* **`[PolarProxy]` section**: Enables PolarProxy for generating `dump.pcap` with decrypted TLS streams [conf/default/auxiliary.conf.default:77-80]().

Sources: [docs/book/src/installation/host/configuration.rst:63-72]()

## Configuration Data Flow

The following diagram bridges natural language configuration files to code execution entities, illustrating how file-system-based configuration fragments are transformed into runtime attributes via `Config` and consumed by processing modules.

Title: Config Aggregation and Code Entity Mapping
```mermaid
graph TD
    subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
        DefaultConf["conf/default/cuckoo.conf.default"]
        UserConf["conf/cuckoo.conf"]
        ConfD["conf/cuckoo.conf.d/*.conf"]
        CustomConf["custom/conf/cuckoo.conf"]
    end

    subgraph CodeEntitySpace["CodeEntitySpace"]
        Parser["configparser.ConfigParser"]
        Meta["ConfigMeta"]
        CfgInstance["Config"]
        Module["Processing"]
    end

    DefaultConf --> Parser
    UserConf --> Parser
    ConfD --> Parser
    CustomConf --> Parser
    Parser --> Meta
    Meta --> CfgInstance
    CfgInstance -->|"self.options"| Module
```
Sources: [lib/cuckoo/common/config.py:53-136](), [lib/cuckoo/common/abstracts.py:1-30]()

## Machinery Configuration

Machinery modules require dedicated configuration files named after their respective modules (e.g., `kvm.conf`, `az.conf`, `aws.conf`) [docs/book/src/installation/host/configuration.rst:76-86]().

Title: Machinery Resolution from Configuration Space to Code Entity
```mermaid
graph LR
    subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
        CuckooConf["cuckoo.conf"]
        MachineryConf["az.conf"]
    end

    subgraph CodeEntitySpace["CodeEntitySpace"]
        Scheduler["Scheduler"]
        MachineryManager["MachineryManager"]
        AzureMachinery["Azure"]
        ComputeClient["ComputeManagementClient"]
    end

    CuckooConf -->|"machinery = az"| MachineryManager
    MachineryManager --> AzureMachinery
    MachineryConf -->|"self.options"| AzureMachinery
    AzureMachinery --> ComputeClient
```
Sources: [docs/book/src/installation/host/configuration.rst:76-103](), [lib/cuckoo/core/machinery_manager.py:148-152]()

### Structure of Machinery Configurations
Machinery configuration files consist of a global section corresponding to the module name (e.g., `[kvm]` or `[az]`) followed by individual sections defining each virtual machine instance or scale set pool using its unique label (`[win10_vm]`) [docs/book/src/installation/host/configuration.rst:82-93]().

For Azure (`az.conf`), the `[az]` section defines global Azure credentials and resource group information, while `scale_sets` lists the IDs of individual scale set configurations. Each scale set ID then has its own section (e.g., `[cuckoo1]`) defining properties like `gallery_image_name`, `platform`, `arch`, `pool_tag`, and `initial_pool_size` [conf/default/az.conf.default:1-163]().

For AWS (`aws.conf`), the `[aws]` section specifies `region_name`, `aws_access_key_id`, and `aws_secret_access_key`. Individual machine configurations are defined by their labels, which correspond to EC2 instance IDs [modules/machinery/aws.py:56-73]().

Sources: [docs/book/src/installation/host/configuration.rst:76-103](), [conf/default/az.conf.default:1-163]()

## Advanced Configuration Handling

### Environment Variable Interpolation
CAPEv2 supports injecting system environment variables directly into any configuration parameter using the syntax `%(ENV:VAR_NAME)s`. This is implemented in `_read_files()` by injecting prefixed environment keys into the `configparser` interpolation context before file parsing [lib/cuckoo/common/config.py:58](), verified via test suites [tests/test_config.py:130-155]().

### Fragment Overrides (`.conf.d`)
To support modular deployments without modifying base configuration files, any configuration type supports a corresponding `.conf.d/` directory. Files ending in `.conf` within these directories are loaded in lexicographical order, allowing fine-grained, incremental overrides [docs/book/src/installation/host/configuration.rst:20-29]().

Sources: [lib/cuckoo/common/config.py:55-94](), [docs/book/src/installation/host/configuration.rst:20-29](), [tests/test_config.py:1-171]()

---

# Page: Dependency Management

# Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [acknowledgment.md](acknowledgment.md)
- [data/safelist/__init__.py](data/safelist/__init__.py)
- [data/safelist/domains.py](data/safelist/domains.py)
- [docs/book/src/installation/guest_physical/index.rst](docs/book/src/installation/guest_physical/index.rst)
- [extra/optional_dependencies.txt](extra/optional_dependencies.txt)
- [extra/whitelist_domains.txt](extra/whitelist_domains.txt)
- [installer/cape2.sh](installer/cape2.sh)
- [lib/cuckoo/common/demux.py](lib/cuckoo/common/demux.py)
- [lib/cuckoo/common/integrations/vba2graph.py](lib/cuckoo/common/integrations/vba2graph.py)
- [lib/cuckoo/common/trim_utils.py](lib/cuckoo/common/trim_utils.py)
- [lib/cuckoo/common/utils.py](lib/cuckoo/common/utils.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_compressor.py](tests/test_compressor.py)
- [tests/test_utils.py](tests/test_utils.py)
- [tests/test_utils_pretty_print_funcs.py](tests/test_utils_pretty_print_funcs.py)
- [tests/web/test_apiv2.py](tests/web/test_apiv2.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This document explains how CAPEv2 manages its Python dependencies, including core requirements, optional features, development tools, and community-contributed modules. It covers dependency specification files, installation methods, version compatibility, package manager selection (`uv` vs `Poetry`), and runtime handling of missing optional dependencies.

CAPEv2 utilizes modern Python packaging standards, primarily defining projects via `pyproject.toml` [pyproject.toml:1-92]() and supporting both `Poetry` and `uv` for reproducible environment builds via automated installers [installer/cape2.sh:140-154]().

Sources: [pyproject.toml:1-92](), [poetry.lock:1-13](), [uv.lock:1-15](), [installer/cape2.sh:140-154]()

---

## Core Dependency Files

CAPEv2 relies on standard Python packaging specifications and lock files to maintain environment integrity:

### pyproject.toml

The `pyproject.toml` file acts as the single source of truth for project configuration, adhering to PEP 621 [pyproject.toml:1-92](). It defines:
- **Project Metadata**: Identifies `CAPEv2`, version `0.1.0`, authors, and the MIT license [pyproject.toml:1-9]().
- **Python Constraints**: Restricts runtime environments to `>=3.10, <4.0` [pyproject.toml:10]().
- **Core Dependencies**: Mandatory runtime packages covering analysis tools (`pefile`, `capstone`), web frameworks (`Django`, `djangorestframework`), and database drivers (`SQLAlchemy`, `psycopg[binary]`) [pyproject.toml:11-92]().
- **Optional Dependencies**: Feature-specific groupings (`maco`, `gcp`, `yara`, `mcp`, `azure`) [pyproject.toml:94-107]().
- **Development & Dependency Groups**: Isolated `dev` and `dist` dependencies for testing, linting, and coordination [pyproject.toml:110-130]().
- **Tool Configurations**: Settings for `black`, `isort`, `ruff`, `pytest`, and `mypy` [pyproject.toml:135-211]().

Sources: [pyproject.toml:1-211]()

### Lock Files and Package Managers

- **poetry.lock**: Generated by Poetry, locking precise package versions and SHA256 hashes for all transitive dependencies [poetry.lock:1-13]().
- **uv.lock**: Supports the high-performance `uv` package manager, managing cross-platform resolution and platform markers [uv.lock:1-15]().
- **Build System**: Specifies `poetry-core` as the build backend [pyproject.toml:160-162]().

Sources: [poetry.lock:1-13](), [uv.lock:1-15](), [pyproject.toml:160-162]()

---

## Python Version Requirements

```mermaid
graph LR
    subgraph "Natural Language Space"
        MinimumPython["Python3.10"] --> TargetEnvironment["SandboxProductionHost"]
        MaximumPython["PythonUnder4.0"] --> TargetEnvironment["SandboxProductionHost"]
    end
    
    subgraph "Code Entity Space"
        TargetEnvironment -.-> PyProjectPython["pyproject.toml:requires-python"]
    end
```
Title: Python Version Mapping
Sources: [pyproject.toml:10]()

CAPEv2 mandates Python `>=3.10` and `<4.0` as specified in `pyproject.toml` [pyproject.toml:10](). 

Sources: [pyproject.toml:10]()

---

## Core Dependencies

Core runtime dependencies are grouped by their operational responsibilities:

### Analysis and Extraction Engines
- `pefile`: Portable Executable parsing [pyproject.toml:20]()
- `capstone`: Binary disassembly engine [pyproject.toml:25]()
- `oletools`: Office document stream analysis [pyproject.toml:22]()
- `SFlock2[linux,shellcode]`: Archive extraction and multi-format unpacking [pyproject.toml:32]()
- `flare-capa`: Capability detection and malware feature extraction [pyproject.toml:36]()
- `CAPE-parsers`: Configuration extraction modules [pyproject.toml:90]()
- `dpkt`: Network packet dissection [pyproject.toml:44]()

### Web Framework & API Stack
- `Django`: Web application framework [pyproject.toml:38]()
- `djangorestframework`: REST API endpoints [pyproject.toml:61]()
- `django-allauth`: Authentication system [pyproject.toml:67]()
- `channels[daphne]`: ASGI and WebSocket support [pyproject.toml:88]()
- `gunicorn`: Production WSGI HTTP server [pyproject.toml:87]()

### Database and Storage
- `SQLAlchemy`: Relational database ORM [pyproject.toml:39]()
- `alembic`: Database migrations [pyproject.toml:12]()
- `pymongo`: MongoDB result storage client [pyproject.toml:63]()
- `psycopg[binary]`: PostgreSQL task metadata adapter [pyproject.toml:71]()

Sources: [pyproject.toml:11-92]()

---

## Optional Dependencies and Tooling

Optional features expand sandbox capabilities without bloating the minimal core install.

```mermaid
graph TB
    subgraph "Natural Language Space"
        MACOFeature["MalwareAnalysisComponentObjects"]
        GCPFeature["GoogleCloudPlatformIntegration"]
        MCPFeature["ModelContextProtocolForAI"]
        DistFeature["DistributedTaskCoordination"]
    end
    
    subgraph "Code Entity Space"
        MACOFeature -.-> PyProjectMaco["pyproject.toml:project.optional-dependencies.maco"]
        GCPFeature -.-> PyProjectGcp["pyproject.toml:project.optional-dependencies.gcp"]
        MCPFeature -.-> PyProjectMcp["pyproject.toml:project.optional-dependencies.mcp"]
        DistFeature -.-> PyProjectDist["pyproject.toml:dependency-groups.dist"]
    end
```
Title: Optional Feature Mapping
Sources: [pyproject.toml:94-111]()

| Feature Group | Defined Packages | Purpose |
|---------------|------------------|---------|
| `maco` | `maco` [pyproject.toml:95]() | MACO component support |
| `gcp` | `google-cloud-storage`, `google-cloud-pubsub` [pyproject.toml:96]() | Cloud storage and messaging machinery |
| `mcp` | `fastmcp`, `httpx` [pyproject.toml:98]() | AI agent integration via Model Context Protocol |
| `yara` | `plyara` [pyproject.toml:97]() | Advanced rule parsing |
| `dist` | `fastapi` [pyproject.toml:110-111]() | Distributed node coordination |

Sources: [pyproject.toml:94-111]()

---

## Package Manager Selection (`uv` vs `Poetry`)

CAPEv2 supports both `uv` and `Poetry` via `tool.uv` and `tool.poetry` configurations in `pyproject.toml` [pyproject.toml:132-137](). The host installation script `installer/cape2.sh` dynamically configures the environment manager using the `set_python_mgr()` function based on the `USE_UV` flag [installer/cape2.sh:140-154]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        InstallerFlag["HostInstallationScriptFlag"] --> PythonManagerSelection["SelectPythonManagerRoutine"]
        PythonManagerSelection --> UvEngine["HighSpeedUvBackend"]
        PythonManagerSelection --> PoetryEngine["StandardPoetryBackend"]
    end
    
    subgraph "Code Entity Space"
        PythonManagerSelection -.-> CodeSetMgr["installer/cape2.sh:set_python_mgr"]
        UvEngine -.-> CodeUv["tool.uv"]
        PoetryEngine -.-> CodePoetry["tool.poetry"]
    end
```
Title: Package Manager Selection Flow
Sources: [installer/cape2.sh:140-154](), [pyproject.toml:132-137]()

Sources: [installer/cape2.sh:140-154](), [pyproject.toml:132-137]()

---

## Graceful Dependency Loading

CAPEv2 employs try-except blocks to load optional integration modules safely without halting execution if libraries are absent.

### SFlock Archive Unpacking (`demux.py`)
Sample demultiplexing uses `sflock` via a conditional import guard in `lib/cuckoo/common/demux.py`, setting `HAS_SFLOCK = False` and printing guidance to run installation commands if unavailable [lib/cuckoo/common/demux.py:20-30]().

### VBA2Graph Integration (`vba2graph.py`)
Similarly, the `vba2graph` module in `lib/cuckoo/common/integrations/vba2graph.py` conditionally imports `networkx` and `regex`. If these are not found, it logs or prints a message indicating they are optional and how to install them [lib/cuckoo/common/integrations/vba2graph.py:18-28]().

Sources: [lib/cuckoo/common/demux.py:20-30](), [lib/cuckoo/common/integrations/vba2graph.py:18-28]()

---

## Development Environment Setup

Development tooling and static analysis configurations are embedded within `pyproject.toml`:
- **Black & Ruff**: Formatter line length set to 132 characters [pyproject.toml:138-139](), [pyproject.toml:164]().
- **Pytest**: Configured for Django testing with `DJANGO_SETTINGS_MODULE = "web.settings"` [pyproject.toml:152-159]().
- **Dependency Groups**: Development packages like `mypy`, `pytest`, and `pre-commit` reside in `[dependency-groups].dev` [pyproject.toml:113-130]().

Sources: [pyproject.toml:112-211]()

---

## CI Workflows and Requirements Fallback

- **`requirements.txt`**: Complete locked export file containing SHA256 hashes for fallback deployments [requirements.txt:1-3](). This file is generated from `pyproject.toml` and lock files to provide a static list of dependencies with pinned versions and hashes, ensuring reproducible installations in environments where `Poetry` or `uv` might not be directly used, such as in CI/CD pipelines or Docker builds.
- **`extra/optional_dependencies.txt`**: This file lists additional optional dependencies that are not included in `pyproject.toml` due to potential conflicts or specific installation requirements. Users are instructed to install these manually using `poetry run pip install -r extra/optional_dependencies.txt` [extra/optional_dependencies.txt:1-3](). These include packages like `ImageHash`, `deepdiff`, `binGraph`, `httpreplay`, and `XLMMacroDeobfuscator`, many of which are sourced directly from external GitHub repositories [extra/optional_dependencies.txt:4-26]().

Sources: [requirements.txt:1-3](), [extra/optional_dependencies.txt:1-26]()

---

# Page: Community Modules

# Community Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [custom/__init__.py](custom/__init__.py)
- [dev_utils/mongo_hooks.py](dev_utils/mongo_hooks.py)
- [dev_utils/mongodb.py](dev_utils/mongodb.py)
- [lib/cuckoo/common/cleaners_utils.py](lib/cuckoo/common/cleaners_utils.py)
- [lib/cuckoo/common/integrations/capa.py](lib/cuckoo/common/integrations/capa.py)
- [lib/cuckoo/core/data/db_common.py](lib/cuckoo/core/data/db_common.py)
- [lib/cuckoo/core/data/machines.py](lib/cuckoo/core/data/machines.py)
- [lib/cuckoo/core/data/task.py](lib/cuckoo/core/data/task.py)
- [tests/test_database.py](tests/test_database.py)
- [utils/cleaners.py](utils/cleaners.py)
- [utils/community.py](utils/community.py)
- [utils/db_migration/versions/4_add_on_delete_cascade_to_errors.py](utils/db_migration/versions/4_add_on_delete_cascade_to_errors.py)
- [utils/db_migration/versions/5_add_machine_and_task_attributes.py](utils/db_migration/versions/5_add_machine_and_task_attributes.py)

</details>



This page documents `utils/community.py`, the administrative CLI utility responsible for downloading and synchronizing community-contributed packages from the CAPESandbox community repository [utils/community.py:75-96](), alongside the `custom/` directory override tree which allows operators to maintain local modifications. Content categories managed via `utils/community.py` include behavioral signatures, YARA rules, processing/reporting modules, analyzer binaries, feeds, machinery drivers, FLARE CAPA rules, and MITRE ATT&CK datasets [utils/community.py:98-111]().

For details on how signatures are executed after installation, see **Signature System (10.4)**. For how YARA rules are applied during analysis, see **YARA Integration (6.5)**. For FLARE CAPA integration details, see **FLARE CAPA Integration (6.6)**.

---

## Overview

The `utils/community.py` script acts as a package synchronization manager for CAPEv2. It connects to the community repository via HTTP/HTTPS or reads local tarballs, filters packages against a local blocklist, and extracts modules into their respective subdirectories under `CUCKOO_ROOT` [utils/community.py:22-32]() `[utils/community.py:71-175]()`. Additionally, the `custom/` directory structure provides a native override mechanism where operators can place custom modules or scripts that take precedence over standard or community-provided components.

### Diagram: Community module download and installation architecture

```mermaid
flowchart TD
    CLI["utils/community.py:main"] --> |"--all / -s / -p / etc."| EnabledList["enabled_list"]
    CLI --> |"-cr"| FlareCapa["utils/community.py:flare_capa"]
    CLI --> |"--mitre"| MitreUpdate["lib.cuckoo.common.integrations.mitre:mitre_update"]
    CLI --> |"-iasn"| ASNFetch["utils/community.py:ipinfo_asn_database_fetch"]
    EnabledList --> InstallFn["utils/community.py:install"]

    InstallFn --> |"filepath provided"| LocalTar["tarfile.TarFile.open"]
    InstallFn --> |"URL fetch"| HTTP["urllib3.PoolManager"]
    HTTP --> |"GET tar.gz"| CommunityRepo["github.com/kevoreilly/community"]
    LocalTar --> Members["tarfile.TarFile.getmembers"]
    CommunityRepo --> Members

    Members --> |"per category"| FolderMap["folders_dict_mapping"]
    FolderMap --> Blocklist["utils/community_blocklist.py:blocklist"]
    Blocklist --> |"not blocked"| FileWrite["path_write_file"]

    FlareCapa --> |"GET master.zip"| CapaRulesRepo["github.com/mandiant/capa-rules"]
    FlareCapa --> |"GET *.sig files"| CapaSigsRepo["github.com/mandiant/capa"]
    CapaRulesRepo --> CapaRulesDir["data/capa-rules/"]
    CapaSigsRepo --> FlareSigsDir["data/flare-signatures/"]

    MitreUpdate --> MitreData["data/mitre/"]
    ASNFetch --> ASNFile["data/country_asn.mmdb"]
```

Sources: `utils/community.py:1-181]`, `lib/cuckoo/common/integrations/capa.py:60-91`()

---

## Command-Line Interface

The script uses `argparse` to parse command-line options mapping to specific installation targets and operational flags `[utils/community.py:15-22]()`.

| Argument | Short | Description | Code Reference |
|---|---|---|---|
| `--all` | `-a` | Download all content categories and CAPA rules | `[utils/community.py:71-111]()` |
| `--signatures` | `-s` | Download behavioral signatures | `[utils/community.py:99-100]()` |
| `--processing` | `-p` | Download processing modules | `[utils/community.py:101-102]()` |
| `--reporting` | `-r` | Download reporting modules | `[utils/community.py:102-103]()` |
| `--machinery` | `-m` | Download machinery drivers | `[utils/community.py:103-104]()` |
| `--feeds` | `-e` | Download feed modules | `[utils/community.py:98-99]()` |
| `--analyzer` | `-an` | Download analyzer modules and binaries | `[utils/community.py:104-105]()` |
| `--data` | `-data` | Download data items (includes YARA rules) | `[utils/community.py:105-106]()` |
| `--yara` | `-y` | Download YARA rules only (subset of `--data`) | `[utils/community.py:109-110]()` |
| `--common` | `-cm` | Download common library modules | `[utils/community.py:106-107]()` |
| `--integrations` | `-i` | Download integration modules | `[utils/community.py:107-108]()` |
| `--utils` | `-ut` | Download community utilities | `[utils/community.py:110-111]()` |
| `--capa-rules` | `-cr` | Download FLARE CAPA rules and signatures | `[utils/community.py:36-69]()` |
| `--ipinfo-asn` | `-iasn` | Fetch IPInfo.io ASN database (requires token) | `[utils/community.py:176-181]()` |

Sources: `utils/community.py:15-22]`, `utils/community.py:71-181`()

---

## Content Categories and Destination Mapping

The `utils/community.py:install()` function maps category strings to destination paths relative to `CUCKOO_ROOT` `[utils/community.py:98-111]()`.

### Diagram: Category name to code entity destination mapping

```mermaid
graph LR
subgraph "Category Names"
    feeds["feeds"]
    signatures["signatures"]
    processing["processing"]
    reporting["reporting"]
    machinery["machinery"]
    analyzer["analyzer"]
    data["data"]
    common["common"]
    integrations["integrations"]
    mitre["mitre"]
    yara["yara"]
    utils_cat["utils"]
end

subgraph "CUCKOO_ROOT Code Paths"
    mf["modules/feeds"]
    ms["modules/signatures"]
    mp["modules/processing"]
    mr["modules/reporting"]
    mm["modules/machinery"]
    an["analyzer/"]
    dt["data/"]
    lc["lib/cuckoo/common"]
    li["lib/cuckoo/common/integrations"]
    dm["data/mitre"]
    dy["data/yara"]
    ut["utils/"]
end

feeds --> mf
signatures --> ms
processing --> mp
reporting --> mr
machinery --> mm
analyzer --> an
data --> dt
common --> lc
integrations --> li
mitre --> dm
yara --> dy
utils_cat --> ut
```

Sources: `utils/community.py:98-111`()

---

## The `install()` Function and Blocklist Mechanism

The `utils/community.py:install()` function manages archive retrieval, path stripping, blocklist filtering, and file writing `[utils/community.py:71-175]()`.

1. **Archive Acquisition**: If `filepath` is provided, it opens it via `tarfile.TarFile.open()` `[utils/community.py:72-73]()`. Otherwise, it queries the target URL via `urllib3` with optional proxy support and authentication headers (`Authorization: token <token>` for GitHub or `PRIVATE-TOKEN: <token>` for GitLab) `[utils/community.py:75-88]()`.
2. **Member Iteration**: It extracts members from the tarball, stripping the top-level directory prefix (e.g., `community-master/`) and filtering out `.gitignore`, `README.md`, and CI YAML files `[utils/community.py:113-135]()`.
3. **Blocklist Enforcement**: Before writing each file, the function checks `utils/community_blocklist.py:blocklist` for entries matching the category and file path `[utils/community.py:29-32]`, `[utils/community.py:149-151]()`. If present, the file is skipped.
4. **Prompt & Write**: If `--force` is false, it prompts the operator interactively. Otherwise, it writes the file bytes to disk `[utils/community.py:153-171]()`.

Sources: `utils/community.py:29-32]`, `utils/community.py:71-175`()

---

## FLARE CAPA Rules and Signatures

The `utils/community.py:flare_capa()` function downloads CAPA rules from Mandiant's repository and signature files (`.sig`) for MSVC and common libraries `[utils/community.py:36-69]()`. These are placed into `data/capa-rules/` and `data/flare-signatures/` respectively, and validated at runtime by `lib/cuckoo/common/integrations/capa.py` `[lib/cuckoo/common/integrations/capa.py:60-91]()`.

Sources: `utils/community.py:36-69]`, `lib/cuckoo/common/integrations/capa.py:60-91`()

---

## The Custom Override Tree (`custom/`)

The `custom/` directory tree provides a local extension and override mechanism for CAPEv2 deployments. Located directly under `CUCKOO_ROOT`, files placed inside `custom/` (initialized via `custom/__init__.py`) are preserved across updates and community sync operations.

Depending on subsystem initialization logic, custom modules, configuration overrides, or auxiliary scripts placed in `custom/` can take precedence over standard core paths or augment the analysis pipeline without modifying upstream source code.

Sources: `custom/__init__.py:1-1`()

---

## Other Data Fetchers

- **MITRE ATT&CK Data**: Updated via `lib.cuckoo.common.integrations.mitre:mitre_update()` or fetched offline via the community archive `[utils/community.py:26]`, `[utils/community.py:108-108]()`.
- **IPInfo ASN Database**: Fetched via `utils/community.py:ipinfo_asn_database_fetch()` using an API token to download `country_asn.mmdb` into `data/country_asn.mmdb` `[utils/community.py:176-181]()`.

Sources: `utils/community.py:26-26]`, `utils/community.py:108-108]`, `utils/community.py:176-181`()

---

# Page: Extension Points

# Extension Points

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cuckoo.py](cuckoo.py)
- [lib/cuckoo/common/suricata_detection.py](lib/cuckoo/common/suricata_detection.py)
- [lib/cuckoo/core/plugins.py](lib/cuckoo/core/plugins.py)
- [lib/cuckoo/core/startup.py](lib/cuckoo/core/startup.py)
- [tests/test_suricata_naming.py](tests/test_suricata_naming.py)
- [utils/process.py](utils/process.py)

</details>



## Purpose and Scope

This document provides a high-level developer guide to CAPEv2's plugin architecture, explaining how the sandbox dynamically discovers, loads, and executes extension modules. CAPEv2 provides five primary extension points, detailed in their respective child sections:

- **Processing Modules**: Transform raw analysis artifacts into structured intelligence. For details, see [Processing Modules](#10.1).
- **Reporting Modules**: Export analysis results to various backends and formats. For details, see [Reporting Modules](#10.2).
- **Analysis Packages**: Define how to execute different file types in the guest VM. For details, see [Analysis Packages](#10.3).
- **Signatures**: Implement behavioral detection rules and TTPs. For details, see [Signature System](#10.4).
- **Auxiliary Modules**: Provide additional analysis-time functionality in the host or guest. For details, see [Auxiliary Modules](#10.5).

This page covers the common plugin infrastructure and discovery mechanism implemented in `lib/cuckoo/core/plugins.py` [lib/cuckoo/core/plugins.py:18-197]().

Sources: [lib/cuckoo/core/plugins.py:18-197]()

---

## Plugin Architecture Overview

CAPEv2's plugin system uses Python introspection to automatically discover and register extension modules at runtime. All plugins inherit from abstract base classes defined in `lib/cuckoo/common/abstracts.py` and are managed by orchestrator classes and registry functions in `lib/cuckoo/core/plugins.py` [lib/cuckoo/core/plugins.py:32-134]().

### Core Components and Code Entities

The following diagram bridges natural language descriptions of the plugin lifecycle to the exact code entities and functions responsible for discovery, registration, and invocation.

**CAPEv2 Plugin Registry Architecture**
```mermaid
graph TB
    subgraph "Base_Classes [lib/cuckoo/common/abstracts.py]"
        Auxiliary["Auxiliary"]
        Machinery["Machinery"]
        Processing["Processing"]
        Report["Report"]
        Signature["Signature"]
        Feed["Feed"]
    end
    
    subgraph "Discovery_Engine [lib/cuckoo/core/plugins.py]"
        ImportPackage["import_package()"]
        ImportPlugin["import_plugin()"]
        LoadPlugins["load_plugins()"]
        RegisterPlugin["register_plugin()"]
        ListPlugins["list_plugins()"]
    end
    
    subgraph "Global_Registry"
        ModulesDict["_modules"]
    end
    
    subgraph "Plugin_Orchestrators [lib/cuckoo/core/plugins.py]"
        RunAux["RunAuxiliary"]
        RunProcessing["RunProcessing"]
        RunReporting["RunReporting"]
        RunSignatures["RunSignatures"]
    end
    
    Auxiliary -.-> LoadPlugins
    Machinery -.-> LoadPlugins
    Processing -.-> LoadPlugins
    Report -.-> LoadPlugins
    Signature -.-> LoadPlugins
    Feed -.-> LoadPlugins
    
    ImportPackage --> ImportPlugin
    ImportPlugin --> LoadPlugins
    LoadPlugins --> RegisterPlugin
    RegisterPlugin --> ModulesDict
    
    RunAux -- "list_plugins('auxiliary')" --> ModulesDict
    RunProcessing -- "list_plugins('processing')" --> ModulesDict
    RunReporting -- "list_plugins('reporting')" --> ModulesDict
    RunSignatures -- "list_plugins('signatures')" --> ModulesDict
```
Sources: [lib/cuckoo/core/plugins.py:32-133](), [lib/cuckoo/common/abstracts.py:18-18](), [utils/process.py:141](), [utils/process.py:147](), [utils/process.py:160]()

---

## Plugin Discovery and Registration

### Discovery Process

The plugin discovery system scans Python packages for classes that inherit from base classes. The process is typically triggered during system initialization via `init_modules()` [lib/cuckoo/core/startup.py:83]() which calls `import_package()` in `lib/cuckoo/core/plugins.py` [lib/cuckoo/core/plugins.py:66-104]().

**Plugin Discovery and Invocation Flow**
```mermaid
sequenceDiagram
    participant Startup as "init_modules() [lib/cuckoo/core/startup.py:83]"
    participant ImportPkg as "import_package() [lib/cuckoo/core/plugins.py:66-104]"
    participant LoadPlg as "load_plugins() [lib/cuckoo/core/plugins.py:106-121]"
    participant Registry as "register_plugin() [lib/cuckoo/core/plugins.py:123-128]"
    participant RunAux as "RunAuxiliary [lib/cuckoo/core/plugins.py:136-197]"
    participant RunProc as "RunProcessing [utils/process.py:141]"
    participant RunSig as "RunSignatures [utils/process.py:147]"
    participant RunRep as "RunReporting [utils/process.py:160]"
    
    Startup->>ImportPkg: "Scan modules packages"
    loop For each module in package
        ImportPkg->>LoadPlg: "import_plugin(name)"
        LoadPlg->>Registry: "register_plugin(group, cls)"
    end
    RunAux->>Registry: "list_plugins(group='auxiliary')"
    RunProc->>Registry: "list_plugins(group='processing')"
    RunSig->>Registry: "list_plugins(group='signatures')"
    RunRep->>Registry: "list_plugins(group='reporting')"
```
Sources: [lib/cuckoo/core/plugins.py:66-197](), [lib/cuckoo/core/startup.py:83](), [utils/process.py:141](), [utils/process.py:147](), [utils/process.py:160]()

**Key Functions**:

| Function | Purpose | Location |
|----------|---------|----------|
| `import_package()` | Iterates over package modules, filters by config | [lib/cuckoo/core/plugins.py:66-104]() |
| `import_plugin()` | Imports single module and loads its plugins | [lib/cuckoo/core/plugins.py:52-64]() |
| `load_plugins()` | Inspects module for plugin classes using `inspect.getmembers` | [lib/cuckoo/core/plugins.py:106-121]() |
| `register_plugin()` | Adds plugin class to the global `_modules` dictionary | [lib/cuckoo/core/plugins.py:123-128]() |
| `list_plugins()` | Retrieves registered plugins by group | [lib/cuckoo/core/plugins.py:130-133]() |

Sources: [lib/cuckoo/core/plugins.py:52-133]()

---

## Base Classes and Interfaces

All plugins must inherit from one of the abstract base classes defined in `lib/cuckoo/common/abstracts.py`. These classes enforce the interface required by the orchestrators.

### Abstract Base Classes (ABC)

| Class | Purpose | Core Methods |
|-------|---------|--------------|
| `Auxiliary` | Host/Guest helpers (e.g., Sniffer) | `start()`, `stop()` |
| `Machinery` | Virtualization management | `initialize()`, `start()`, `stop()` |
| `Processing` | Analysis data transformation | `run()` (defined in subclasses) |
| `Report` | Exporting results | `run()` (defined in subclasses) |
| `Signature` | Behavioral detection rules | `on_call()`, `on_complete()` |
| `Feed` | External threat intelligence feeds | `run()` (defined in subclasses) |

Sources: [lib/cuckoo/common/abstracts.py:84-210](), [lib/cuckoo/core/plugins.py:113-120]()

---

## Detailed Extension Guides

For implementation details on specific plugin types, refer to the child pages:

- [Processing Modules](#10.1) — Guide to custom processing modules, the `Processing` base class, execution order, and `RunProcessing` integration.
- [Reporting Modules](#10.2) — Documenting the `Report` base class, Mongo/Elasticsearch reporters, and format-specific handlers (`jsondump`, `litereport`, `bingraph`, `reporthtml`).
- [Analysis Packages](#10.3) — Explaining analysis packages controlling sample execution (`exe`, `dll`, `doc`, `archive`, browsers), selection, and creation.
- [Signature System](#10.4) — Documenting the `Signature` base class, evented vs non-evented behavior, `RunSignatures`, malscore calculation, and custom signatures.
- [Auxiliary Modules](#10.5) — Explaining auxiliary modules (sniffer, human interaction, disguise, screenshots, pre/during scripts, network setup) and the `Auxiliary` base class.

Sources: [lib/cuckoo/core/plugins.py:1-197]()

---

# Page: Processing Modules

# Processing Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/cuckoo/core/processing_engine/__init__.py](lib/cuckoo/core/processing_engine/__init__.py)
- [lib/cuckoo/core/processing_engine/base.py](lib/cuckoo/core/processing_engine/base.py)
- [lib/cuckoo/core/processing_engine/source.py](lib/cuckoo/core/processing_engine/source.py)
- [modules/processing/analysisinfo.py](modules/processing/analysisinfo.py)
- [modules/processing/antiransomware.py](modules/processing/antiransomware.py)
- [tests/test_analysisinfo_source_url.py](tests/test_analysisinfo_source_url.py)
- [tests/test_processing_engine_registry.py](tests/test_processing_engine_registry.py)
- [tests/test_processing_engine_source.py](tests/test_processing_engine_source.py)

</details>



Processing modules transform raw analysis artifacts (such as BSON behavioral logs, PCAP files, memory dumps, and dropped files) into structured intelligence stored in the database and rendered in reports. Each processing module consumes data from the analysis directory, executes specific analysis routines, and contributes key-value pairs to a shared results dictionary.

---

## Overview & Architecture

Processing modules are Python classes inheriting from the `Processing` abstract base class [lib/cuckoo/common/abstracts.py:209-232](). The orchestration layer loads enabled modules, sorts them by execution order, and aggregates their outputs.

**Diagram: Processing Module Orchestration** [lib/cuckoo/core/plugins.py:113-332]()
```mermaid
graph TB
    subgraph "Orchestration"
        RunProcessing_class["RunProcessing"] -->|"run()"| Module_Loop["Module Loop"]
    end
    
    subgraph "PluginRegistry"
        list_plugins["list_plugins()"] --> _modules_dict["_modules"]
    end
    
    subgraph "BaseClass"
        Processing_ABC["Processing"]
    end
    
    subgraph "ConcreteModules"
        CAPE_class["CAPE"]
        AnalysisInfo_class["AnalysisInfo"]
        AntiRansomware_class["AntiRansomware"]
    end
    
    subgraph "DataFlow"
        ResultsDict["results"] --> Database_class["Database"]
    end
    
    RunProcessing_class -->|"list_plugins('processing')"| list_plugins
    
    Processing_ABC -.-> CAPE_class
    Processing_ABC -.-> AnalysisInfo_class
    Processing_ABC -.-> AntiRansomware_class
    
    list_plugins --> _modules_dict
    _modules_dict -.-> CAPE_class
    _modules_dict -.-> AnalysisInfo_class
    _modules_dict -.-> AntiRansomware_class
    
    Module_Loop -->|"module.run()"| CAPE_class
    Module_Loop -->|"module.run()"| AnalysisInfo_class
    Module_Loop -->|"module.run()"| AntiRansomware_class
    
    CAPE_class -->|"results['CAPE']"| ResultsDict
    AnalysisInfo_class -->|"results['info']"| ResultsDict
    AntiRansomware_class -->|"results['antiransomware']"| ResultsDict
```
Sources: [lib/cuckoo/core/plugins.py:113-332](), [lib/cuckoo/common/abstracts.py:209-232]()

---

## Processing Base Class and Core Modules

All modules inherit from `Processing` and implement the `run()` method. Two representative built-in processing modules illustrate this architecture:

### 1. `AnalysisInfo`
Defined in `modules/processing/analysisinfo.py`, `AnalysisInfo` extracts general metadata about the analysis session [modules/processing/analysisinfo.py:39-40](). It checks for analysis timeouts by reading log files [modules/processing/analysisinfo.py:42-54](), resolves the analysis package used [modules/processing/analysisinfo.py:56-80](), records runtime duration [modules/processing/analysisinfo.py:83-98](), retrieves the running git commit hash via `get_running_commit()` [modules/processing/analysisinfo.py:26-36](), and handles multitenancy constraints by conditionally stripping `source_url` from public report views [modules/processing/analysisinfo.py:126-132]().

Sources: [modules/processing/analysisinfo.py:26-152]()

### 2. `AntiRansomware`
Defined in `modules/processing/antiransomware.py`, `AntiRansomware` processes file modification metadata to detect ransomware-like mass encryption [modules/processing/antiransomware.py:113-139](). It tallies file extensions that are not present in the `do_not_skip` tuple [modules/processing/antiransomware.py:23-110](). If any extension count exceeds `self.options.skip_number`, it populates `self.results["ransom_exclude_files"]` to suppress processing of those encrypted files [modules/processing/antiransomware.py:136-139]().

Sources: [modules/processing/antiransomware.py:23-139]()

---

## Module Discovery and Registration

The plugin subsystem dynamically discovers processing modules within `modules/processing/` during application startup [lib/cuckoo/core/startup.py:44-45]().

**Diagram: Module Loading Flow** [lib/cuckoo/core/plugins.py:52-133]()
```mermaid
sequenceDiagram
    participant Startup as "startup.py"
    participant Importer as "import_package()"
    participant Loader as "load_plugins()"
    participant Registry as "_modules"
    
    Startup->>Importer: "import_package(modules.processing)"
    
    loop For each .py file
        Importer->>Importer: "Check configuration"
        alt Module enabled
            Importer->>Loader: "import_plugin(module_name)"
            Loader->>Loader: "inspect.getmembers(module)"
            loop For each class
                alt issubclass(Processing)
                    Loader->>Registry: "register_plugin('processing', cls)"
                    Registry-->>Loader: "Registered"
                end
            end
        else Module disabled
            Importer->>Importer: "Skip loading"
        end
    end
```
Sources: [lib/cuckoo/core/plugins.py:52-133](), [lib/cuckoo/core/startup.py:44-45]()

---

## Processing Engines and Task Sources

Post-analysis processing is managed by concrete implementations of `ProcessingEngine` [lib/cuckoo/core/processing_engine/base.py:5-14](). Engine factories are retrieved via `get_engine()` [lib/cuckoo/core/processing_engine/__init__.py:4-13](), supporting workers such as `pebble` and `prefork`.

Tasks are supplied by `TaskSource`, which queries the database for completed or failed tasks while preventing worker starvation:

**Code Entity: `TaskSource.fetch`**
```python
# lib/cuckoo/core/processing_engine/source.py
```
`TaskSource.fetch()` widens the database query limit by `len(exclude_ids)` to account for in-flight tasks before slicing back to `limit` [lib/cuckoo/core/processing_engine/source.py:16-32](). Failed tasks are marked via `mark_failed()` [lib/cuckoo/core/processing_engine/source.py:33-37]().

**Diagram: Processing Engine and Task Source Integration** [lib/cuckoo/core/processing_engine/base.py:5-14](), [lib/cuckoo/core/processing_engine/source.py:11-37]()
```mermaid
graph TD
    ProcessingEngine_class["ProcessingEngine"] -->|"subclassed by"| PebbleEngine["PebbleEngine"]
    ProcessingEngine_class -->|"subclassed by"| PreforkEngine["PreforkEngine"]
    
    PebbleEngine -->|"polls"| TaskSource_class["TaskSource"]
    PreforkEngine -->|"polls"| TaskSource_class
    
    TaskSource_class -->|"list_status(completed)"| Database_class["Database"]
    TaskSource_class -->|"expunge_all()"| TaskSource_class
    TaskSource_class -->|"filters & slices"| Worker_Task["task_fn(task)"]
```
Sources: [lib/cuckoo/core/processing_engine/base.py:5-14](), [lib/cuckoo/core/processing_engine/source.py:11-37](), [lib/cuckoo/core/processing_engine/__init__.py:4-13]()

---

## Creating Custom Processing Modules

To implement a custom processing module, inherit from `Processing`, define `order` and `key`, and implement `run()`:

```python
from lib.cuckoo.common.abstracts import Processing

class CustomProcessingModule(Processing):
    order = 5
    key = "custom_module"

    def run(self):
        results = {}
        # Perform custom artifact parsing
        results["extracted_data"] = "value"
        return results
```
Sources: [lib/cuckoo/common/abstracts.py:209-232](), [lib/cuckoo/core/plugins.py:113-114]()

---

# Page: Reporting Modules

# Reporting Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analyzer/windows/bin/autoit3.exe](analyzer/windows/bin/autoit3.exe)
- [analyzer/windows/lib/core/config.py](analyzer/windows/lib/core/config.py)
- [analyzer/windows/modules/packages/autoit.py](analyzer/windows/modules/packages/autoit.py)
- [data/html/base-report.html](data/html/base-report.html)
- [data/html/css/style.css](data/html/css/style.css)
- [data/html/graphic/logo.html](data/html/graphic/logo.html)
- [data/html/report.html](data/html/report.html)
- [data/html/sections/behavior.html](data/html/sections/behavior.html)
- [data/html/sections/file.html](data/html/sections/file.html)
- [data/html/sections/info.html](data/html/sections/info.html)
- [data/html/sections/payloads.html](data/html/sections/payloads.html)
- [data/html/sections/volatility.html](data/html/sections/volatility.html)
- [lib/cuckoo/common/integrations/office_one.py](lib/cuckoo/common/integrations/office_one.py)
- [lib/cuckoo/common/path_utils.py](lib/cuckoo/common/path_utils.py)
- [modules/reporting/bingraph.py](modules/reporting/bingraph.py)
- [modules/reporting/callback.py](modules/reporting/callback.py)
- [modules/reporting/jsondump.py](modules/reporting/jsondump.py)
- [modules/reporting/litereport.py](modules/reporting/litereport.py)
- [modules/reporting/maec41.py](modules/reporting/maec41.py)
- [modules/reporting/maec5.py](modules/reporting/maec5.py)
- [modules/reporting/tmpfsclean.py](modules/reporting/tmpfsclean.py)

</details>



This page covers the reporting stage of the CAPEv2 post-analysis pipeline: the `RunReporting` engine [lib/cuckoo/core/plugins.py:783-909](), the `Report` abstract base class [lib/cuckoo/common/abstracts.py:211-236](), built-in reporter implementations (including MongoDB `[modules/reporting/mongodb.py:9-21]()`, Elasticsearch `[modules/reporting/elasticsearchdb.py:39-42]`, `JsonDump` `[modules/reporting/jsondump.py:21-77]()`, `LiteReport` `[modules/reporting/litereport.py:23-61]()`, `ReportHTML` `[modules/reporting/reporthtml.py:46-157]()`, and `BinGraph` `[modules/reporting/bingraph.py:59-116]()`), shared utilities in `report_doc.py`, and how to write a custom reporter.

Reporting is the final stage in the processing chain. It consumes the fully assembled `results` dictionary produced by processing modules and signatures, then writes that data to external destinations — files, databases, or remote endpoints.

---

## Architecture Overview

The reporting stage is orchestrated by the `RunReporting` class defined in [lib/cuckoo/core/plugins.py:783-909](). It executes after all processing and signature matching are complete, ensuring the `results` dictionary is fully populated.

**Diagram: Reporting Stage Execution Architecture**

```mermaid
flowchart TD
    RunProcessing["RunProcessing"] -->|"populates results dict"| RunSignatures["RunSignatures"]
    RunSignatures -->|"adds signatures, malscore, ttps"| RunReporting["RunReporting"]
    RunReporting -->|"sorted by module.order"| JsonDump["JsonDump\nmodules/reporting/jsondump.py"]
    RunReporting --> LiteReport["LiteReport\nmodules/reporting/litereport.py"]
    RunReporting --> ReportHTML["ReportHTML\nmodules/reporting/reporthtml.py"]
    RunReporting --> BinGraph["BinGraph\nmodules/reporting/bingraph.py"]
    RunReporting --> CALLBACKHOME["CALLBACKHOME\nmodules/reporting/callback.py"]
    RunReporting --> MongoDB["MongoDB\nmodules/reporting/mongodb.py"]
    RunReporting --> TMPFSCLEAN["TMPFSCLEAN\nmodules/reporting/tmpfsclean.py"]
```

Sources: `[lib/cuckoo/core/plugins.py:783-909]()`, `[modules/reporting/jsondump.py:21-25]()`, `[modules/reporting/reporthtml.py:46-47]()`

---

## The `Report` Abstract Base Class

All reporting modules inherit from the `Report` class defined in [lib/cuckoo/common/abstracts.py:211-236](). The engine sets several attributes on each module instance before calling `run()`.

| Attribute / Method | Type | Set by | Description |
|---|---|---|---|
| `run(results)` | method | implementor | **Required.** Receives the full results dict. |
| `order` | `int` | implementor | Execution order among reporters. Lower runs first. |
| `set_path(path)` | method | `RunReporting` | Sets `self.analysis_path` and `self.reports_path`. |
| `set_task(task)` | method | `RunReporting` | Sets `self.task` dict. |
| `set_options(options)` | method | `RunReporting` | Sets `self.options` from `reporting.conf`. |
| `self.reports_path` | `str` | `set_path()` | `<analysis_path>/reports/` — target for file output. |

Sources: `[lib/cuckoo/common/abstracts.py:211-236]()`, `[lib/cuckoo/core/plugins.py:830-886]()`

---

## The `RunReporting` Engine

`RunReporting` is instantiated once per task, typically within the `process()` function of `utils/process.py`. Its constructor performs cleanup steps before reporters run, and `run()` iterates registered modules in sorted order.

### Constructor Pre-Processing

Before any reporter runs, `RunReporting.__init__` performs critical data sanitization:
1. **Closes PE file handles**: Any open `pefile.PE` objects stored in `results["pefiles"]` are closed and the key is deleted to prevent serialization failures during JSON/BSON conversion `[lib/cuckoo/core/plugins.py:808-814]`.
2. **Finalizes Behavioral Logs**: Each process entry's `calls` field, if it is a `ParseProcessLog` object, has `begin_reporting()` called on it and is then converted to a plain `list` `[lib/cuckoo/core/plugins.py:816-828]`.

Sources: `[lib/cuckoo/core/plugins.py:805-828]()`

### Execution Flow

**Diagram: RunReporting Sequence Flow**

```mermaid
sequenceDiagram
    participant Proc as "utils/process.py"
    participant RR as "RunReporting"
    participant R as "RunReporting.run()"
    participant Mod as "Report subclass"
    participant Cfg as "Config reporting"

    Proc->>RR: "__init__(task, results)"
    RR->>RR: "close pefiles handles"
    RR->>RR: "call begin_reporting on ParseProcessLog calls"
    Proc->>R: "run()"
    R->>R: "list_plugins(group='reporting')"
    R->>R: "sort by module.order"
    loop "for each module"
        R->>Mod: "module instance"
        R->>Cfg: "cfg.get(module_name)"
        Cfg-->>R: "options"
        R->>Mod: "set_path(), set_task(), set_options()"
        R->>Mod: "run(results)"
        Mod-->>R: "returns or raises CuckooReportError"
        R->>R: "record timing in results statistics reporting"
    end
    R-->>Proc: "reporting_errors count"
```

Sources: `[lib/cuckoo/core/plugins.py:805-909]()`

---

## Built-in Reporters

| Class | File | `order` | Output / Action |
|---|---|---|---|
| `JsonDump` | `modules/reporting/jsondump.py` | `10` | Writes `reports/report.json` via `orjson` or `json`. |
| `LiteReport` | `modules/reporting/litereport.py` | *(default)* | Writes `reports/lite.json` with a subset of keys. |
| `ReportHTML` | `modules/reporting/reporthtml.py` | *(default)* | Renders HTML analysis report using Jinja2 templates. |
| `BinGraph` | `modules/reporting/bingraph.py` | *(default)* | Generates binary entropy graphs via `binGraph`. |
| `CALLBACKHOME` | `modules/reporting/callback.py` | `10000` | HTTP POST webhook notifying task completion. |
| `MongoDB` | `modules/reporting/mongodb.py` | `9999` | Upserts the full report into MongoDB. |
| `ElasticSearchDB` | `modules/reporting/elasticsearchdb.py` | *(default)* | Indexes the report in Elasticsearch. |
| `TMPFSCLEAN` | `modules/reporting/tmpfsclean.py` | `9998` | Deletes or stores memory dumps. |
| `MAEC41` | `modules/reporting/maec41.py` | *(default)* | Generates MAEC 4.1 XML reports. |
| `MaecReport` | `modules/reporting/maec5.py` | *(default)* | Generates MAEC 5.0 JSON reports. |

Sources: `[modules/reporting/jsondump.py:21-25]()`, `[modules/reporting/litereport.py:23-23]()`, `[modules/reporting/reporthtml.py:46-47]()`, `[modules/reporting/bingraph.py:59-62]()`, `[modules/reporting/callback.py:14-17]()`, `[modules/reporting/mongodb.py:9-9]()`, `[modules/reporting/elasticsearchdb.py:39-39]()`, `[modules/reporting/tmpfsclean.py:11-14]()`, `[modules/reporting/maec41.py:39-39]()`, `[modules/reporting/maec5.py:23-23]()`

---

## Built-in Reporter Details

### MongoDB Reporter

The `MongoDB` reporter is the primary database backend. It uses `pymongo` to store results in the `analysis` collection `[modules/reporting/mongodb.py:17-21]()`.

**Diagram: MongoDB Reporter Data Flow**

```mermaid
flowchart TD
    RunReporting["RunReporting.run"] --> MongoDBRun["MongoDB.run"]
    MongoDBRun --> GetJsonDoc["get_json_document"]
    GetJsonDoc --> InsertCalls["insert_calls"]
    InsertCalls --> MongoInsert["mongo_insert_one analysis"]
    MongoInsert --> AnalysisCollection["analysis collection"]
    MongoDBRun --> DumpIOCs["dump_iocs"]
```

Sources: `[modules/reporting/mongodb.py:9-21]()`, `[modules/reporting/report_doc.py:149-183]()`

#### Multitenancy and Visibility Stamping
The MongoDB reporter handles authoritative tenancy stamping to enforce isolation in multitenant deployments `[docs/MULTITENANCY-SUPPORT.md:38-41]()`.
- **`stamp_tenant_info`**: Writes `tenant_id`, `user_id`, and `visibility` into the report's `info` sub-dictionary `[modules/reporting/mongodb.py:30-46]()`.
- **Fail-Closed Logic**: If a task cannot be resolved (e.g., deleted or transient DB error), the reporter defaults the document to `visibility: "private"` and null ownership `[modules/reporting/mongodb.py:36-40]()`.
- **Central Mode Resolution**: In central mode, workers resolve tenancy against the central RDS via `_task_tenant_ctx_central` `[modules/reporting/mongodb.py:140-166]`. This requires `central_database_url` to be set in `reporting.conf` `[modules/reporting/mongodb.py:78-82]()`.
- **Advisory Locking**: To prevent race conditions between the worker's report stamping and a user's visibility toggle on the web UI, CAPE uses Postgres advisory locks `[lib/cuckoo/core/data/tasking.py:65-91]()`. The `task_visibility_lock` context manager ensures serialized access to the task's visibility state `[lib/cuckoo/core/data/tasking.py:116-132]()`.

Sources: `[modules/reporting/mongodb.py:30-166]()`, `[lib/cuckoo/core/data/tasking.py:65-132]()`, `[docs/MULTITENANCY-SUPPORT.md:38-60]()`

### Elasticsearch Reporter
The `ElasticSearchDB` reporter indexes analysis results into an Elasticsearch cluster `[modules/reporting/elasticsearchdb.py:39-42]()`.

- **Call Insertion**: Behavioral calls are indexed separately via `insert_calls` using the `parallel_bulk` helper for efficiency `[modules/reporting/report_doc.py:149-201]()`.
- **UTF-8 Validation**: Before indexing, `ensure_valid_utf8` is called to sanitize data `[modules/reporting/report_doc.py:33-60]()`.
- **Index Management**: The reporter checks for and creates daily indices for analysis reports (`get_daily_analysis_index`) and calls (`get_daily_calls_index`) if they don't exist, applying predefined mappings and settings `[modules/reporting/elasticsearchdb.py:62-77]()`, `[modules/reporting/elasticsearchdb.py:70-75]()`.
- **Field Fixing**: Several methods (`fix_signature_results`, `fix_suricata_http_status`, `fix_cape_payloads`, `convert_procdump_strings_to_str`) are used to adjust data types and structures to be compatible with Elasticsearch mappings `[modules/reporting/elasticsearchdb.py:100-136]()`.

Sources: `[modules/reporting/report_doc.py:149-201]()`, `[modules/reporting/report_doc.py:33-60]()`, `[modules/reporting/elasticsearchdb.py:62-77]()`, `[modules/reporting/elasticsearchdb.py:70-75]()`, `[modules/reporting/elasticsearchdb.py:100-136]()`

### JsonDump Reporter
The `JsonDump` module (`modules/reporting/jsondump.py`) saves the entire `results` dictionary into `report.json` `[modules/reporting/jsondump.py:21-77]()`. It prefers `orjson` for high-performance serialization if available `[modules/reporting/jsondump.py:55-64]()`. It also supports storing a compressed version of the report (`report.json.zip`) if `store_compressed` is enabled in `reporting.conf` `[modules/reporting/jsondump.py:70-74]()`. The `default` method handles `bytes` objects by attempting to decode them to strings or falling back to hex representation `[modules/reporting/jsondump.py:27-34]()`. The `_sanitize_surrogates` method is used to handle Unicode surrogate pairs that might cause `TypeError` during serialization `[modules/reporting/jsondump.py:36-45]()`.

Sources: `[modules/reporting/jsondump.py:21-77]()`

### LiteReport Reporter
The `LiteReport` module (`modules/reporting/litereport.py`) generates a filtered version of the analysis results (`lite.json`) `[modules/reporting/litereport.py:23-61]()`. It copies only specific keys defined in the configuration options `keys_to_copy` and `behavior_keys_to_copy` `[modules/reporting/litereport.py:41-49]()`. Similar to `JsonDump`, it uses `orjson` if available for serialization and includes a `default` method to handle `bytes` objects, using `chardet` for encoding detection `[modules/reporting/litereport.py:26-33]()`.

Sources: `[modules/reporting/litereport.py:23-61]()`

### ReportHTML Reporter
The `ReportHTML` module (`modules/reporting/reporthtml.py`) generates a standalone static HTML report (`reports/report.html`) utilizing Jinja2 templates `[modules/reporting/reporthtml.py:46-157]()`.

- **Screenshot Processing**: Scans `<analysis_path>/shots`, validates file sizes and extensions (`.jpg`, `.png`), encodes them as base64 strings, and appends them to `results["shots"]` `[modules/reporting/reporthtml.py:58-82]()`.
- **BinGraph Integration**: Collects pre-generated SVG graphs from `<analysis_path>/bingraph`, keyed by sample SHA256 hashes, and populates `results["graphs"]["bingraph"]` `[modules/reporting/reporthtml.py:84-97]()`.
- **Debugger Logs**: Collects process debugger logs from `<analysis_path>/debugger/*.log`, mapping each log to its respective PID `[modules/reporting/reporthtml.py:99-118]()`.
- **Jinja2 Environment and Filters**: Sets up a Jinja2 `Environment` with a custom `DjangoLoadExtension` to parse Django-style `{% load %}` tags `[modules/reporting/reporthtml.py:21-34]()`, and registers filters such as `getkey`, `str2list`, `dict2list`, `parentfixup`, `malware_config`, `flare_capa_capability`, `flare_capa_attck`, `flare_capa_mbc`, `datefmt`, and `network_rn` `[modules/reporting/reporthtml.py:120-134]()`. The templates are loaded from `data/html` `[modules/reporting/reporthtml.py:135-135]()`.

Sources: `[modules/reporting/reporthtml.py:46-157]()`, `[modules/reporting/reporthtml.py:21-34]()`, `[modules/reporting/reporthtml.py:120-134]()`, `[modules/reporting/reporthtml.py:135-135]()`

### BinGraph Reporter
The `BinGraph` module (`modules/reporting/bingraph.py`) generates binary entropy graphs for the analyzed sample and any dropped files, process dumps, or CAPE payloads `[modules/reporting/bingraph.py:59-116]()`. It uses the external `binGraph` library (if installed and not configured for on-demand generation) to create SVG visualizations `[modules/reporting/bingraph.py:14-22]()`. The graphs are saved in a `bingraph` subdirectory within the analysis path `[modules/reporting/bingraph.py:64-66]()`. It avoids generating graphs for excluded file types (such as plain text or HTML documents) or if the graph file already exists `[modules/reporting/bingraph.py:53-56]`, `[modules/reporting/bingraph.py:81-84]()`.

Sources: `[modules/reporting/bingraph.py:14-116]()`

### TMPFSCLEAN Reporter
The `TMPFSCLEAN` module (`modules/reporting/tmpfsclean.py`) is responsible for managing memory dumps generated during analysis. It determines whether to delete or store the memory dump based on configuration options and analysis results `[modules/reporting/tmpfsclean.py:11-38]()`. If `store_memdump` is enabled in the task options or if specific keys in the results (e.g., `checkme` in `procmemory` or `CAPE` payloads) indicate a need to preserve the dump, it moves the memory dump and its associated strings file from the temporary location to the analysis folder `[modules/reporting/tmpfsclean.py:17-38]()`. Otherwise, it deletes them `[modules/reporting/tmpfsclean.py:25-30]()`.

Sources: `[modules/reporting/tmpfsclean.py:11-38]()`

### CALLBACKHOME Reporter
The `CALLBACKHOME` module (`modules/reporting/callback.py`) sends an HTTP POST request to a configured URL (or multiple URLs) to notify external systems that an analysis has completed `[modules/reporting/callback.py:14-36]()`. It sets the task status to `TASK_REPORTED` in the database `[modules/reporting/callback.py:23-25]()` and includes the `task_id` in the JSON payload `[modules/reporting/callback.py:27-28]()`. It handles connection timeouts and other exceptions during the HTTP request `[modules/reporting/callback.py:33-36]()`.

Sources: `[modules/reporting/callback.py:14-36]()`

### MAEC41 and MaecReport Reporters
- **`MAEC41`** (`modules/reporting/maec41.py`): Generates MAEC 4.1 XML reports using `cybox` and `maec` libraries, mapping API calls and behavioral actions to MAEC structured objects `[modules/reporting/maec41.py:17-179]()`.
- **`MaecReport`** (`modules/reporting/maec5.py`): Generates MAEC 5.0 JSON reports `[modules/reporting/maec5.py:164-167]()` by mapping dropped files, process trees, signatures, and capabilities to MAEC 5.0 objects and relationships `[modules/reporting/maec5.py:173-189]()`. It includes utility functions for converting to Unicode `[modules/reporting/maec5.py:134-147]()` and sorting dictionary keys `[modules/reporting/maec5.py:150-152]()` to ensure consistent output.

Sources: `[modules/reporting/maec41.py:17-179]()`, `[modules/reporting/maec5.py:33-189]()`, `[modules/reporting/maec5.py:134-147]()`, `[modules/reporting/maec5.py:150-152]()`

---

## Shared Implementation Logic: `report_doc.py`

The `modules/reporting/report_doc.py` utility file provides shared logic for database-oriented reporters (MongoDB and Elasticsearch).

- **`get_json_document`**: Performs a shallow copy of the results dictionary and deep copies critical sections like `behavior` and `processtree` to avoid OOM on large reports while preventing side-effects on subsequent reporters `[modules/reporting/report_doc.py:62-107]()`. It also adds screenshot metadata by scanning the `shots` directory `[modules/reporting/report_doc.py:112-123]()` and calculates counts for Suricata alerts and Martian Children signatures `[modules/reporting/report_doc.py:125-139]()`.
- **`insert_calls`**: Handles breaking down massive behavioral API call logs into smaller chunks (`CHUNK_CALL_SIZE = 100`) `[modules/reporting/report_doc.py:19]()` for insertion into separate collections/indices to avoid database document size limits `[modules/reporting/report_doc.py:149-201]()`.
- **`ensure_valid_utf8`**: Recursively ensures all strings are valid UTF-8 required for BSON/JSON serialization `[modules/reporting/report_doc.py:33-60]()`.

Sources: `[modules/reporting/report_doc.py:19-201]()`

---

## Implementing a Custom Reporter

To extend CAPEv2 with a new reporter:
1. Create a new file in `modules/reporting/`.
2. Inherit from the `Report` abstract base class `[lib/cuckoo/common/abstracts.py:211-236]()`.
3. Implement the `run(results)` method.
4. Define an `order` (optional, defaults to 0).
5. Enable it in `conf/reporting.conf`.

```python
from lib.cuckoo.common.abstracts import Report
from lib.cuckoo.common.path_utils import path_write_file
import os

class MyCustomReporter(Report):
    # Higher order runs later
    order = 50
    
    def run(self, results):
        # Access results dict
        # Use self.reports_path to determine where to write files
        path = os.path.join(self.reports_path, "custom.txt")
        content = f"Analysis completed for task {results['info']['id']}"
        path_write_file(path, content, mode="text")
```

Sources: `[lib/cuckoo/common/abstracts.py:211-236]()`, `[lib/cuckoo/core/plugins.py:830-886]()`, `[lib/cuckoo/common/path_utils.py:67-70]()`

---

# Page: Analysis Packages

# Analysis Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analyzer/windows/data/msix.ps1](analyzer/windows/data/msix.ps1)
- [analyzer/windows/lib/common/abstracts.py](analyzer/windows/lib/common/abstracts.py)
- [analyzer/windows/lib/common/common.py](analyzer/windows/lib/common/common.py)
- [analyzer/windows/lib/common/zip_utils.py](analyzer/windows/lib/common/zip_utils.py)
- [analyzer/windows/lib/core/packages.py](analyzer/windows/lib/core/packages.py)
- [analyzer/windows/modules/packages/archive.py](analyzer/windows/modules/packages/archive.py)
- [analyzer/windows/modules/packages/batch.py](analyzer/windows/modules/packages/batch.py)
- [analyzer/windows/modules/packages/chm.py](analyzer/windows/modules/packages/chm.py)
- [analyzer/windows/modules/packages/chrome.py](analyzer/windows/modules/packages/chrome.py)
- [analyzer/windows/modules/packages/chromium.py](analyzer/windows/modules/packages/chromium.py)
- [analyzer/windows/modules/packages/cpl.py](analyzer/windows/modules/packages/cpl.py)
- [analyzer/windows/modules/packages/crx.py](analyzer/windows/modules/packages/crx.py)
- [analyzer/windows/modules/packages/dll.py](analyzer/windows/modules/packages/dll.py)
- [analyzer/windows/modules/packages/doc.py](analyzer/windows/modules/packages/doc.py)
- [analyzer/windows/modules/packages/doc2016.py](analyzer/windows/modules/packages/doc2016.py)
- [analyzer/windows/modules/packages/doc_antivm.py](analyzer/windows/modules/packages/doc_antivm.py)
- [analyzer/windows/modules/packages/eml.py](analyzer/windows/modules/packages/eml.py)
- [analyzer/windows/modules/packages/exe.py](analyzer/windows/modules/packages/exe.py)
- [analyzer/windows/modules/packages/generic.py](analyzer/windows/modules/packages/generic.py)
- [analyzer/windows/modules/packages/hta.py](analyzer/windows/modules/packages/hta.py)
- [analyzer/windows/modules/packages/hwp.py](analyzer/windows/modules/packages/hwp.py)
- [analyzer/windows/modules/packages/ichitaro.py](analyzer/windows/modules/packages/ichitaro.py)
- [analyzer/windows/modules/packages/inp.py](analyzer/windows/modules/packages/inp.py)
- [analyzer/windows/modules/packages/msg.py](analyzer/windows/modules/packages/msg.py)
- [analyzer/windows/modules/packages/msix.py](analyzer/windows/modules/packages/msix.py)
- [analyzer/windows/modules/packages/pdf.py](analyzer/windows/modules/packages/pdf.py)
- [analyzer/windows/modules/packages/ppt.py](analyzer/windows/modules/packages/ppt.py)
- [analyzer/windows/modules/packages/ppt2016.py](analyzer/windows/modules/packages/ppt2016.py)
- [analyzer/windows/modules/packages/pub.py](analyzer/windows/modules/packages/pub.py)
- [analyzer/windows/modules/packages/pub2016.py](analyzer/windows/modules/packages/pub2016.py)
- [analyzer/windows/modules/packages/python.py](analyzer/windows/modules/packages/python.py)
- [analyzer/windows/modules/packages/rar.py](analyzer/windows/modules/packages/rar.py)
- [analyzer/windows/modules/packages/service.py](analyzer/windows/modules/packages/service.py)
- [analyzer/windows/modules/packages/service_dll.py](analyzer/windows/modules/packages/service_dll.py)
- [analyzer/windows/modules/packages/xls.py](analyzer/windows/modules/packages/xls.py)
- [analyzer/windows/modules/packages/xls2016.py](analyzer/windows/modules/packages/xls2016.py)
- [analyzer/windows/modules/packages/zip.py](analyzer/windows/modules/packages/zip.py)
- [analyzer/windows/modules/packages/zip_compound.py](analyzer/windows/modules/packages/zip_compound.py)
- [utils/down.py](utils/down.py)
- [utils/route.py](utils/route.py)
- [utils/vpn2cape.py](utils/vpn2cape.py)

</details>



## Purpose and Scope
Analysis packages are structured Python modules running inside the guest virtual machine that control the execution lifecycle of malware samples. Each package (`modules/packages/*.py`) defines specific launch logic, argument parsing, environment preparation, and interaction with the monitoring subsystem based on the sample's file type or format (e.g., EXE, DLL, Office documents, archives, browser targets). This page details the base class architecture, package selection heuristics, specialized package implementations, and configuration options.

Sources: [analyzer/windows/modules/packages/archive.py:36-37](), [analyzer/windows/lib/core/packages.py:8-13]()

---

## Package Architecture

### Package Base Class and Hierarchy
All analysis packages inherit from the `Package` base class defined in `analyzer/windows/lib/common/abstracts.py`, which exposes shared utilities for file path resolution, process creation, and environment setup [analyzer/windows/lib/common/abstracts.py:27-55]().

```mermaid
graph TB
    PackageBase["Package"] --> start["start(self, path)"]
    PackageBase --> check["check(self)"]
    PackageBase --> execute["execute(self, path, args, interest)"]
    PackageBase --> get_path["get_path(self, application)"]
    PackageBase --> execute_interesting["execute_interesting_file(self, root, name, path)"]

    PackageBase -.-> Archive["Archive"]
    PackageBase -.-> Zip["Zip"]
    PackageBase -.-> Dll["Dll"]
    PackageBase -.-> Msix["Msix"]
    PackageBase -.-> ZipCompound["ZipCompound"]
    PackageBase -.-> XLS["XLS"]
    PackageBase -.-> Python["Python"]
    PackageBase -.-> Chromium["Chromium"]

    subgraph "Code Entity Space"
        PackageBase
        Archive
        Zip
        Dll
        Msix
        ZipCompound
        XLS
        Python
        Chromium
    end
```
*Figure 1: Natural Language Space to Code Entity Space mapping for analysis package classes.*

Sources: [analyzer/windows/lib/common/abstracts.py:27-55](), [analyzer/windows/modules/packages/archive.py:36-36](), [analyzer/windows/modules/packages/zip.py:34-34](), [analyzer/windows/modules/packages/dll.py:22-22](), [analyzer/windows/modules/packages/msix.py:17-17](), [analyzer/windows/modules/packages/zip_compound.py:28-28](), [analyzer/windows/modules/packages/xls.py:10-10](), [analyzer/windows/modules/packages/python.py:13-14](), [analyzer/windows/modules/packages/chromium.py:8-8]()

### Core Package Lifecycle Methods
| Method | Purpose | Implementation Detail |
|--------|---------|-----------------------|
| `start(path)` | Entry point for analysis execution | Launches the sample and starts behavioral monitoring [analyzer/windows/modules/packages/archive.py:76-76](). |
| `execute()` | Process creation and injection | Spawns target processes under the monitoring hook engine [analyzer/windows/lib/common/abstracts.py:167-175](). |
| `get_path()` | Application Discovery | Searches for binaries in standard system paths [analyzer/windows/lib/common/abstracts.py:133-142](). |
| `configure()` | Pre-analysis setup | Optional configuration performed before auxiliary modules start [analyzer/windows/lib/common/abstracts.py:61-73](). |

Sources: [analyzer/windows/lib/common/abstracts.py:51-175](), [analyzer/windows/modules/packages/archive.py:76-170]()

---

## Package Selection and Initialization

### Automatic Package Selection
The selection logic is centralized in the `choose_package` function located in `analyzer/windows/lib/core/packages.py`. It inspects the file type, magic headers, filename extensions, and PE export tables to route the sample to the correct package [analyzer/windows/lib/core/packages.py:8-18]().

```mermaid
graph TD
    ChoosePkg["choose_package(file_type, file_name, exports, target)"] --> CheckType["Check file_type & file_content"]
    
    CheckType -- "Nullsoft Installer" --> PkgNsis["nsis"]
    CheckType -- "DLL format" --> CheckDLL["Check DLL Exports / Extension"]
    CheckDLL -- ".cpl extension" --> PkgCpl["cpl"]
    CheckDLL -- ".xll extension" --> PkgXls["xls"]
    CheckDLL -- "DllRegisterServer in exports" --> PkgReg["regsvr"]
    CheckDLL -- "Default DLL" --> PkgDll["dll"]
    CheckType -- "PE32 / MS-DOS" --> PkgExe["exe"]
    CheckType -- "Zip Archive" --> PkgZip["zip"]
    CheckType -- "RAR Archive" --> PkgRar["rar"]
    CheckType -- "ISO 9660 Image" --> PkgArchive["archive"]
    CheckType -- "Python Script" --> PkgPy["python"]
    CheckType -- "Office Excel" --> PkgXlsSub["xls"]
    CheckType -- "No Match" --> PkgGeneric["generic"]

    subgraph "Code Entity Space"
        ChoosePkg
        PkgNsis
        PkgCpl
        PkgXls
        PkgReg
        PkgDll
        PkgExe
        PkgZip
        PkgRar
        PkgArchive
        PkgPy
        PkgXlsSub
        PkgGeneric
    end
```
*Figure 2: Heuristic selection flow mapping file characteristics to analysis package handlers via `choose_package`.*

Sources: [analyzer/windows/lib/core/packages.py:8-157]()

### DLL Export Handling
For dynamic link libraries, `choose_package` checks if `DllRegisterServer` is present in the `exports` string [analyzer/windows/lib/core/packages.py:28-32](). If matched, it selects `regsvr`; otherwise, it defaults to the `dll` package or `cpl`/`xls` based on extensions [analyzer/windows/lib/core/packages.py:23-32]().

Sources: [analyzer/windows/lib/core/packages.py:22-32]()

---

## Specialized Package Implementations

### Archive and Compound Packages
*   **`Archive` (`archive.py`)**: Utilizes `7z.exe` or `WinRAR.exe` to unpack container formats [analyzer/windows/modules/packages/archive.py:60-64](). Supports recursive extraction via `recursion_depth` and `diec.exe` (Detect It Easy) to uncover nested payloads [analyzer/windows/modules/packages/archive.py:84-154]().
*   **`ZipCompound` (`zip_compound.py`)**: Designed for multi-file components. Parses a `__configuration.json` file inside the ZIP archive to deploy files to specific target directories (such as `%APPDATA%` or custom paths) prior to executing the primary target [analyzer/windows/modules/packages/zip_compound.py:50-59]().
*   **`Zip` (`zip.py`)**: Standard ZIP handler leveraging Python's `zipfile` module with fallback to `7z.exe` [analyzer/windows/modules/packages/zip.py:70-85](). Automatically identifies and executes interesting files if no explicit target is supplied [analyzer/windows/modules/packages/zip.py:106-115]().
*   **`Msix` (`msix.py`)**: Handles MSIX applications by inspecting a `config.json` inside the package container or executing the bundled `msix.ps1` PowerShell automation script [analyzer/windows/modules/packages/msix.py:25-30]().

Sources: [analyzer/windows/modules/packages/archive.py:36-170](), [analyzer/windows/modules/packages/zip_compound.py:28-152](), [analyzer/windows/modules/packages/zip.py:34-120](), [analyzer/windows/modules/packages/msix.py:17-60]()

### Scripting, Documents, and Browsers
*   **`Dll` (`dll.py`)**: Coordinates execution of exported functions via `rundll32.exe`. Supports multi-export execution, ordinal ranges (`#1..#3`), and custom loader binaries (`OPT_DLLLOADER`) [analyzer/windows/modules/packages/dll.py:29-48]().
*   **`Python` (`python.py`)**: Sets up `PYTHONHOME` and runs scripts using `python.exe` or `py.exe` [analyzer/windows/modules/packages/python.py:25-34]().
*   **`Chrome` / `Chromium` (`chrome.py`, `chromium.py`)**: Opens URLs in browser instances with flags such as `--disable-features=RendererCodeIntegrity` [analyzer/windows/modules/packages/chrome.py:15-25](), [analyzer/windows/modules/packages/chromium.py:15-25]().
*   **`XLS` (`xls.py`)**: Opens spreadsheets using `EXCEL.EXE` with DDE support [analyzer/windows/modules/packages/xls.py:27-35]().

Sources: [analyzer/windows/modules/packages/dll.py:22-65](), [analyzer/windows/modules/packages/python.py:13-39](), [analyzer/windows/modules/packages/chrome.py:8-25](), [analyzer/windows/modules/packages/chromium.py:8-25](), [analyzer/windows/modules/packages/xls.py:10-35]()

---

## Package Options Reference
Analysis packages consume options passed via task metadata to alter execution parameters:

| Option Name | Code Symbol | Description |
|-------------|-------------|-------------|
| Arguments | `OPT_ARGUMENTS` | Command-line arguments passed to the executed sample [analyzer/windows/modules/packages/archive.py:14-14](). |
| Password | `OPT_PASSWORD` | Password used for archive extraction (defaults to `infected`) [analyzer/windows/modules/packages/archive.py:19-19](). |
| Multi Password | `OPT_MULTI_PASSWORD` | Colon-separated list of potential passwords for archives [analyzer/windows/modules/packages/archive.py:18-18](). |
| File | `OPT_FILE` | Specific filename within an archive or compound package to target [analyzer/windows/modules/packages/archive.py:16-16](). |
| DLL Loader | `OPT_DLLLOADER` | Custom executable copy used to load a DLL [analyzer/windows/modules/packages/archive.py:15-15](). |
| AppData | `OPT_APPDATA` | Executes the sample from the `%APPDATA%` directory [analyzer/windows/modules/packages/zip.py:11-11](). |
| Function | `OPT_FUNCTION` | Specific export name or ordinal number to invoke in a DLL [analyzer/windows/modules/packages/archive.py:17-17](). |
| Current Directory | `OPT_CURDIR` | Sets the working directory for sample execution [analyzer/windows/modules/packages/zip_compound.py:15-15](). |
| Recursion Depth | `OPT_RECURSION_DEPTH` | Maximum nesting level for recursive archive extraction [analyzer/windows/modules/packages/archive.py:20-20](). |

Sources: [analyzer/windows/modules/packages/archive.py:12-21](), [analyzer/windows/modules/packages/zip.py:9-18](), [analyzer/windows/modules/packages/zip_compound.py:12-20]()

---

# Page: Signature System

# Signature System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/signatures/CAPE.py](modules/signatures/CAPE.py)
- [modules/signatures/https.py](modules/signatures/https.py)
- [tests/test_data/1/reports/report.json](tests/test_data/1/reports/report.json)
- [tests/test_data/2/reports/report.json](tests/test_data/2/reports/report.json)
- [tests/test_data/3/reports/report.json](tests/test_data/3/reports/report.json)
- [tests/test_signature.py](tests/test_signature.py)

</details>



The purpose of this leaf page is to provide full technical documentation for the CAPEv2 signature system (section 10.4). This includes explaining the `Signature` abstract base class, evented vs. non-evented signature execution models, the `RunSignatures` engine, malscore calculation, optimization filters, and custom signature development.

Sources: [lib/cuckoo/common/abstracts.py:16-18](), [lib/cuckoo/common/scoring.py:47-81]()

## Architecture Overview

The signature system operates as part of the post-execution pipeline. After behavioral data is collected from the guest VM and processed into structured results, the `RunSignatures` orchestrator loads, filters, and executes signature plugins (`Signature` base class) to identify malicious patterns [lib/cuckoo/core/plugins.py:106-133](), [lib/cuckoo/common/abstracts.py:16-18]().

Title: Signature Execution Pipeline Architecture
```mermaid
graph TB
    subgraph NaturalLanguage["Natural Language Concept Space"]
        Orchestration[""Signature Execution Orchestrator""]
        PluginLoading[""Signature Plugin Loader""]
        EventFiltering[""API Call Filtering System""]
        BaseSignature[""Base Signature Definition""]
        ThreatScoring[""Malware Scoring Engine""]
    end

    subgraph CodeSpace["Code Entity Space"]
        RunSigs["RunSignatures.run()"]
        LoadSigs["list_plugins('signatures')"]
        FilterSigs["_should_load_signature()"]
        SigBase["Signature class"]
        CAPE["CAPE_Unpacker"]
        HTTPS["NetworkHTTPS"]
        Scoring["calc_scoring()"]
    end
    
    Orchestration --> RunSigs
    PluginLoading --> LoadSigs
    EventFiltering --> FilterSigs
    BaseSignature --> SigBase
    ThreatScoring --> Scoring
    
    RunSigs --> LoadSigs
    LoadSigs --> SigBase
    SigBase --> CAPE
    SigBase --> HTTPS
    LoadSigs --> FilterSigs
    FilterSigs --> RunSigs
    RunSigs --> Scoring
```

Sources: [lib/cuckoo/core/plugins.py:106-133](), [lib/cuckoo/common/abstracts.py:16-18](), [lib/cuckoo/common/scoring.py:47-81](), [modules/signatures/CAPE.py:124-164](), [modules/signatures/https.py:19-49]()

## Signature Base Class

All signatures inherit from the `Signature` abstract base class defined in `lib/cuckoo/common/abstracts.py`. The base class defines the interface and common attributes that control signature behavior [lib/cuckoo/common/abstracts.py:16-18]().

### Core Attributes

| Attribute | Type | Purpose |
|-----------|------|---------|
| `name` | `str` | Unique identifier for the signature [tests/test_signature.py:13-13]() |
| `description` | `str` | Human-readable description of detected behavior [tests/test_signature.py:14-14]() |
| `severity` | `int` | Severity level (1-3), used for sorting results [tests/test_signature.py:15-15]() |
| `weight` | `int` | Contribution to malscore calculation |
| `enabled` | `bool` | Whether signature is active (default: `True`) |
| `evented` | `bool` | If `True`, signature uses event-driven model [tests/test_signature.py:19-19]() |
| `order` | `int` | Execution order for non-evented signatures |
| `minimum` | `str` | Minimum CAPE version required [tests/test_signature.py:18-18]() |
| `matched` | `bool` | Set to `True` when signature matches |
| `ttps` | `list[str]` | MITRE ATT&CK Techniques and Sub-techniques [modules/signatures/CAPE.py:38-38]() |
| `mbcs` | `list[str]` | Malware Behavior Catalog (MBC) classifications [modules/signatures/CAPE.py:39-39]() |

### Filter Attributes

| Attribute | Type | Purpose |
|-----------|------|---------|
| `filter_apinames` | `set[str]` | Only call for specific API names [tests/test_signature.py:42-42]() |
| `filter_categories` | `set[str]` | Only call for specific API categories [tests/test_signature.py:43-43]() |
| `filter_processnames` | `set[str]` | Only call for specific process names [tests/test_signature.py:67-67]() |

### Key Methods

- **`on_call(call, process)`**: Called for each matching API call (evented signatures only) [tests/test_signature.py:25-26](), [tests/test_signature.py:49-50](), [tests/test_signature.py:147-149]()
- **`on_complete()`**: Called after all API calls are processed [tests/test_signature.py:28-31](), [tests/test_signature.py:52-55](), [tests/test_signature.py:151-154]()
- **`run()`**: Called for non-evented signatures to analyze the `results` dictionary holistically.

Sources: [lib/cuckoo/common/abstracts.py:16-18](), [tests/test_signature.py:12-20](), [tests/test_signature.py:33-40](), [tests/test_signature.py:57-64](), [modules/signatures/CAPE.py:30-42]()

## Evented Signatures

Evented signatures are called during behavioral analysis iteration, once for each API call that matches their filter criteria [lib/cuckoo/core/plugins.py:117-118]().

### Requirements

An evented signature must:
1. Set `evented = True` [tests/test_signature.py:19-19](), [tests/test_signature.py:40-40]()
2. Implement its own `on_call(call, process)` method [tests/test_signature.py:25-26](), [tests/test_signature.py:49-50]()
3. Return `True` from `on_call()` or `on_complete()` when the signature matches [tests/test_signature.py:28-30](), [tests/test_signature.py:52-54]()

Sources: [lib/cuckoo/core/plugins.py:117-118](), [tests/test_signature.py:12-31](), [tests/test_signature.py:225-239]()

## Non-Evented Signatures

Non-evented signatures run after all behavioral data is collected. They analyze the `results` dictionary holistically, implementing the `run()` method and sorting by their `order` attribute before execution [lib/cuckoo/core/plugins.py:117-118](), [lib/cuckoo/common/abstracts.py:16-18]().

Sources: [lib/cuckoo/core/plugins.py:117-118](), [lib/cuckoo/common/abstracts.py:16-18]()

## Filter Optimization System

The filter system improves performance by pre-computing which signatures should be called for each API call using dictionaries and sets categorized by API names, categories, and process names [lib/cuckoo/core/plugins.py:106-133]().

Title: Filter Lookup and Execution Flow
```mermaid
graph LR
    subgraph NaturalLanguage["Natural Language Concept Space"]
        CacheBuild[""Optimization Cache Construction""]
        EngineTest[""Signature Engine Validation""]
        Dispatch[""Event Dispatch & Callback""]
    end

    subgraph CodeSpace["Code Entity Space"]
        Init["RunSignatures.__init__()"]
        BuildCache["Build Caches: call_for_api, call_for_cat, call_for_processname, call_always"]
        TestSig["TestSignatureEngine"]
        OnCall["Signature.on_call()"]
        OnComplete["Signature.on_complete()"]
    end
    
    CacheBuild --> Init
    Init --> BuildCache
    EngineTest --> TestSig
    Dispatch --> OnCall
    
    BuildCache --> TestSig
    TestSig --> OnCall
    OnCall --> OnComplete
```

Sources: [lib/cuckoo/core/plugins.py:106-133](), [tests/test_signature.py:42-154](), [tests/test_signature.py:225-239]()

## Malscore Calculation

The `calc_scoring` function in `lib/cuckoo/common/scoring.py` determines the final malware score (0.0 to 10.0) based on matched signatures, categories, YARA detections, and heuristics [lib/cuckoo/common/scoring.py:47-81](). Suricata alerts containing protocol decoder noise are filtered out via internal checks using `_suricata_alerts_are_noise_only()` [lib/cuckoo/common/scoring.py:28-45]().

The scoring methodology considers:
1. **Malicious-Known**: Detected by YARA, resulting in a high threat score [lib/cuckoo/common/scoring.py:47-81]().
2. **Malicious-Unknown**: Triggers signatures with specific malicious categories (e.g., "malware", "ransomware") [lib/cuckoo/common/scoring.py:47-81]().
3. **Suspicious-Unknown**: Triggers signatures with suspicious categories (e.g., "network", "anti-vm") [lib/cuckoo/common/scoring.py:47-81]().

For URL analyses, a generic scoring logic is applied using `_calculate_generic_score()` [lib/cuckoo/common/scoring.py:4-22]().

Sources: [lib/cuckoo/common/scoring.py:4-81](), [lib/cuckoo/common/scoring.py:28-45]()

## Implementation Examples

### CAPE Unpacker
The `CAPE_Unpacker` signature identifies code injection or unpacking by monitoring virtual memory allocation and protection changes with executable flags and minimum size thresholds [modules/signatures/CAPE.py:124-164]().

Sources: [modules/signatures/CAPE.py:124-164](), [modules/signatures/CAPE.py:22-23]()

### HTTPS Detection
The `NetworkHTTPS` signature maps behavioral HTTPS activity to MITRE techniques `T1071` and `T1071.001` by filtering for `InternetOpenUrlA` and `InternetOpenUrlW` API calls [modules/signatures/https.py:19-49]().

Sources: [modules/signatures/https.py:19-49]()

## Loading and Custom Signatures

Signatures are loaded dynamically via `register_plugin` from core packages (`modules/signatures/`) and custom directories. Performance statistics for signature execution are tracked and included in analysis reports [lib/cuckoo/core/plugins.py:106-121](), [tests/test_signature.py:9-9](). Custom signatures can be created by subclassing `Signature` and placing them in the appropriate package directories.

Sources: [lib/cuckoo/core/plugins.py:106-121](), [tests/test_signature.py:9-9]()

---

# Page: Auxiliary Modules

# Auxiliary Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analyzer/linux/lib/api/screenshot.py](analyzer/linux/lib/api/screenshot.py)
- [analyzer/linux/modules/auxiliary/human.py](analyzer/linux/modules/auxiliary/human.py)
- [analyzer/linux/modules/auxiliary/screenshots.py](analyzer/linux/modules/auxiliary/screenshots.py)
- [analyzer/windows/lib/common/defines.py](analyzer/windows/lib/common/defines.py)
- [analyzer/windows/lib/common/registry.py](analyzer/windows/lib/common/registry.py)
- [analyzer/windows/lib/core/log.py](analyzer/windows/lib/core/log.py)
- [analyzer/windows/lib/core/pipe.py](analyzer/windows/lib/core/pipe.py)
- [analyzer/windows/lib/core/privileges.py](analyzer/windows/lib/core/privileges.py)
- [analyzer/windows/modules/auxiliary/browser.py](analyzer/windows/modules/auxiliary/browser.py)
- [analyzer/windows/modules/auxiliary/digisig.py](analyzer/windows/modules/auxiliary/digisig.py)
- [analyzer/windows/modules/auxiliary/disguise.py](analyzer/windows/modules/auxiliary/disguise.py)
- [analyzer/windows/modules/auxiliary/during_script.py](analyzer/windows/modules/auxiliary/during_script.py)
- [analyzer/windows/modules/auxiliary/human.py](analyzer/windows/modules/auxiliary/human.py)
- [analyzer/windows/modules/auxiliary/pre_script.py](analyzer/windows/modules/auxiliary/pre_script.py)
- [analyzer/windows/modules/auxiliary/recentfiles.py](analyzer/windows/modules/auxiliary/recentfiles.py)
- [analyzer/windows/modules/auxiliary/screenshots.py](analyzer/windows/modules/auxiliary/screenshots.py)
- [analyzer/windows/modules/auxiliary/tlsdump.py](analyzer/windows/modules/auxiliary/tlsdump.py)
- [analyzer/windows/modules/auxiliary/usage.py](analyzer/windows/modules/auxiliary/usage.py)
- [analyzer/windows/prescripts/prescript_detection.py](analyzer/windows/prescripts/prescript_detection.py)
- [conf/copy_configs.sh](conf/copy_configs.sh)
- [conf/default/cape-processor.env.default](conf/default/cape-processor.env.default)
- [docs/book/src/installation/guest_physical/requirements.rst](docs/book/src/installation/guest_physical/requirements.rst)
- [lib/cuckoo/common/dns.py](lib/cuckoo/common/dns.py)
- [modules/auxiliary/sniffer.py](modules/auxiliary/sniffer.py)
- [systemd/README.md](systemd/README.md)
- [systemd/cape-dist.service](systemd/cape-dist.service)
- [systemd/cape-fstab.service](systemd/cape-fstab.service)
- [systemd/cape-processor.service](systemd/cape-processor.service)
- [systemd/cape-rooter.service](systemd/cape-rooter.service)
- [systemd/cape-web.service](systemd/cape-web.service)
- [systemd/cape.service](systemd/cape.service)
- [systemd/guac-web.service](systemd/guac-web.service)
- [tests/sniffer_tests.py](tests/sniffer_tests.py)
- [tests/test_autoprocess_yara_prewarm.py](tests/test_autoprocess_yara_prewarm.py)
- [web/static/js/guac-playback.js](web/static/js/guac-playback.js)

</details>



Auxiliary modules provide runtime capabilities during guest and host execution, such as network traffic capture, TLS key logging, periodic screenshots with optional QR code extraction, environment disguise, pre- and during-analysis script execution, digital signature validation, and human interaction simulation. They operate independently of the core monitoring system (`capemon.dll`) and can be enabled or disabled per analysis task.

## Overview and Purpose

Auxiliary modules extend CAPE's analysis capabilities by providing optional services that run alongside the main analysis pipeline. Unlike the core monitoring system, auxiliary modules are Python-based components that can be selectively enabled and execute on both the host and guest systems.

**Key Characteristics:**
- **Optional**: Enabled/disabled via configuration (`auxiliary.conf` on host `[lib/cuckoo/core/plugins.py:160-184]()`), or via the `config` object in the guest `[analyzer/windows/modules/auxiliary/disguise.py:52-53]()`.
- **Lifecycle-based**: Follow a `start` → `stop` pattern defined in the base class `[lib/cuckoo/common/abstracts.py:102-106]()`.
- **Host or Guest**: Modules like `Sniffer` run on the host `[modules/auxiliary/sniffer.py:31-38]()`, while modules like `Disguise` and `Screenshots` run inside the guest `[analyzer/windows/modules/auxiliary/disguise.py:47-50]()`, `[analyzer/windows/modules/auxiliary/screenshots.py:58-66]()`.
- **Plugin System**: They are dynamically loaded and registered by the `RunAuxiliary` manager `[lib/cuckoo/core/plugins.py:136-161]()`.

Sources: `[lib/cuckoo/common/abstracts.py:84-107]`, `[lib/cuckoo/core/plugins.py:136-199]`, `[analyzer/windows/modules/auxiliary/disguise.py:47-53]`, `[modules/auxiliary/sniffer.py:31-38]`, `[analyzer/windows/modules/auxiliary/screenshots.py:58-66]`

## Architecture and Base Class

The auxiliary system relies on a central manager, `RunAuxiliary`, which handles the discovery, initialization, and execution of modules based on configuration settings. All auxiliary modules inherit from the `Auxiliary` abstract base class and receive task metadata, machine configuration, and options upon initialization.

### Code Entity Space: Auxiliary Module Hierarchy
Title: "Auxiliary Class Hierarchy and Implementation Locations"
```mermaid
graph TD
    subgraph "lib/cuckoo/common/abstracts.py"
        ABC["Auxiliary"]
    end

    subgraph "analyzer/windows/modules/auxiliary/"
        Disguise["Disguise"]
        TLSDump["TLSDumpMasterSecrets"]
        DuringScript["During_script"]
        PreScript["Pre_script"]
        ScreenshotsWin["Screenshots"]
        DigiSig["DigiSig"]
        Human["Human"]
        RecentFiles["RecentFiles"]
        Usage["Usage"]
        Browser["Browser"]
    end

    subgraph "analyzer/linux/modules/auxiliary/"
        ScreenshotsLinux["Screenshots"]
    end

    subgraph "modules/auxiliary/"
        Sniffer["Sniffer"]
    end

    subgraph "lib/cuckoo/core/plugins.py"
        RA["RunAuxiliary"]
    end

    ABC --> Disguise
    ABC --> TLSDump
    ABC --> DuringScript
    ABC --> PreScript
    ABC --> ScreenshotsWin
    ABC --> DigiSig
    ABC --> Human
    ABC --> RecentFiles
    ABC --> Usage
    ABC --> Browser
    ABC --> ScreenshotsLinux
    ABC --> Sniffer
    RA -.->|manages| ABC
```
Sources: `[lib/cuckoo/common/abstracts.py:84-84]`, `[lib/cuckoo/core/plugins.py:136-155]`, `[analyzer/windows/modules/auxiliary/disguise.py:47-47]`, `[modules/auxiliary/sniffer.py:31-34]`, `[analyzer/windows/modules/auxiliary/tlsdump.py:23-23]`, `[analyzer/windows/modules/auxiliary/during_script.py:14-14]`, `[analyzer/windows/modules/auxiliary/pre_script.py:13-13]`, `[analyzer/windows/modules/auxiliary/screenshots.py:58-58]`, `[analyzer/windows/modules/auxiliary/digisig.py:20-20]`, `[analyzer/windows/modules/auxiliary/human.py:19-19]`, `[analyzer/windows/modules/auxiliary/recentfiles.py:1-50]`, `[analyzer/windows/modules/auxiliary/usage.py:1-50]`, `[analyzer/windows/modules/auxiliary/browser.py:1-50]`, `[analyzer/linux/modules/auxiliary/screenshots.py:1-50]`

Key lifecycle methods defined in `Auxiliary`:
- `set_task(task)`: Assigns the current analysis task to the module `[lib/cuckoo/common/abstracts.py:93-94]()`.
- `set_machine(machine)`: Assigns the VM metadata `[lib/cuckoo/common/abstracts.py:96-97]()`.
- `set_options(options)`: Injects configuration options `[lib/cuckoo/common/abstracts.py:99-100]()`.
- `start()`: Abstract method to begin execution. Must be implemented by subclasses `[lib/cuckoo/common/abstracts.py:102-103]()`.
- `stop()`: Abstract method to terminate execution `[lib/cuckoo/common/abstracts.py:105-106]()`.

Sources: `[lib/cuckoo/common/abstracts.py:84-107]`, `[lib/cuckoo/core/plugins.py:136-199]`

## Core Auxiliary Modules

### Network Sniffing (`sniffer.py`)
The `Sniffer` module runs on the host and manages `tcpdump` execution to capture network traffic for a specific task `[modules/auxiliary/sniffer.py:31-38]()`.

- **Isolation**: It automatically constructs Berkeley Packet Filters (BPF) to exclude traffic between the host and guest agent (port 8000) as well as the ResultServer `[modules/auxiliary/sniffer.py:116-185]()`.
- **Remote Capture**: Supports remote sniffing via SSH/SCP if the `remote` option is enabled `[modules/auxiliary/sniffer.py:54-61]()`.
- **Interface Selection**: Dynamically selects the interface assigned to the specific analysis machine `[modules/auxiliary/sniffer.py:64-65]()`.
- **Physical Machinery**: For physical machinery, it also excludes traffic to the FOG server `[modules/auxiliary/sniffer.py:186-188]()`.

Sources: `[modules/auxiliary/sniffer.py:31-210]`

### Analysis Environment Disguise (`disguise.py`)
The `Disguise` module modifies the guest environment to appear as a regular workstation rather than a sandbox `[analyzer/windows/modules/auxiliary/disguise.py:47-53]()`.

- **Registry Randomization**: Randomizes the Windows `ProductId` to prevent detection via static ID strings `[analyzer/windows/modules/auxiliary/disguise.py:85-94]()`.
- **Office Hardening**: Configures Microsoft Office to enable macros, ActiveX, and DDE by default, ensuring malware payloads execute correctly `[analyzer/windows/modules/auxiliary/disguise.py:100-130]()`.
- **MRU Generation**: Populates "Most Recently Used" (MRU) lists for Office applications with randomized file paths to simulate a used system `[analyzer/windows/modules/auxiliary/disguise.py:132-175]()`.
- **System Services**: Disables services like `ClickToRunSvc` that might interfere with analysis `[analyzer/windows/modules/auxiliary/disguise.py:76-84]()`.

Sources: `[analyzer/windows/modules/auxiliary/disguise.py:47-175]`

### TLS Master Secret Extraction (`tlsdump.py`)
The `TLSDumpMasterSecrets` module facilitates TLS decryption by extracting master secrets from the Windows Local Security Authority Subsystem Service (`lsass.exe`) `[analyzer/windows/modules/auxiliary/tlsdump.py:23-24]()`.

- **Process Discovery**: Uses `CreateToolhelp32Snapshot` with `TH32CS_SNAPPROCESS` to locate the `lsass.exe` process ID `[analyzer/windows/modules/auxiliary/tlsdump.py:39-56]()`.
- **Injection**: Injects into the LSASS process using the `Process` class to hook encryption functions and exfiltrate cryptographic master secrets `[analyzer/windows/modules/auxiliary/tlsdump.py:65-68]()`.

Sources: `[analyzer/windows/modules/auxiliary/tlsdump.py:23-75]`, `[analyzer/windows/lib/common/defines.py:1-378]`

### Dynamic Script Execution (`during_script.py`)
The `During_script` module allows for the execution of custom scripts (Python or PowerShell) during the analysis session `[analyzer/windows/modules/auxiliary/during_script.py:14-15]()`.

- **Priority**: It is deprioritized to run last among auxiliary modules by setting `start_priority = -10` `[analyzer/windows/modules/auxiliary/during_script.py:16]()`.
- **Execution**: Searches for `during_script.*` in the `%TEMP%` folder and executes it using `python.exe` or `powershell.exe` `[analyzer/windows/modules/auxiliary/during_script.py:26-40]()`.
- **Logging**: Captures `stdout` and `stderr` and streams them to the ResultServer via `NetlogFile` `[analyzer/windows/modules/auxiliary/during_script.py:57-69]()`.

Sources: `[analyzer/windows/modules/auxiliary/during_script.py:1-98]`

### Pre-Execution Scripts (`pre_script.py`)
The `Pre_script` module executes auxiliary scripts prior to sample execution to prepare the environment or perform validation checks `[analyzer/windows/modules/auxiliary/pre_script.py:1-50]()`.

- **Detection Mode**: Supports a dedicated prescript detection mode via the `prescript_detection` option `[analyzer/windows/modules/auxiliary/pre_script.py:1-50]()`.
- **Timeouts**: Enforces configurable timeouts (`pre_script_timeout`) `[analyzer/windows/modules/auxiliary/pre_script.py:1-50]()`.
- **Output Upload**: Captures process output and uploads it via `NetlogFile` to `logs/pre_script.log` `[analyzer/windows/modules/auxiliary/pre_script.py:1-50]()`.

Sources: `[analyzer/windows/modules/auxiliary/pre_script.py:1-94]`

### Periodic Screenshots and QR Code Extraction (`screenshots.py`)
The `Screenshots` module periodically captures guest screen content, performs deduplication, and optionally detects QR codes `[analyzer/windows/modules/auxiliary/screenshots.py:1-119]()`.

- **Deduplication**: Compares current frames against previous frames via `Screenshot.equal()` to avoid storing redundant static images `[analyzer/windows/modules/auxiliary/screenshots.py:1-119]()`.
- **QR Code Analysis**: When `screenshots_qr` is enabled alongside OpenCV, it scans captured frames for QR codes, extracts embedded URLs, and attempts execution `[analyzer/windows/modules/auxiliary/screenshots.py:1-119]()`.
- **Streaming**: Transmits captured JPEG frames through `NetlogFile` into the `shots/` directory structure `[analyzer/windows/modules/auxiliary/screenshots.py:1-119]()`.

Sources: `[analyzer/windows/modules/auxiliary/screenshots.py:1-120]`, `[analyzer/linux/lib/api/screenshot.py:1-50]`

### Digital Signature Verification (`digisig.py`)
The `DigiSig` module validates Authenticode digital signatures of analysis samples using Microsoft's `signtool.exe` `[analyzer/windows/modules/auxiliary/digisig.py:20-34]()`.

- **Execution**: Locates `signtool.exe` in `bin/` and executes verification commands (`verify /pa /v`) against the sample file `[analyzer/windows/modules/auxiliary/digisig.py:113-120]()`.
- **Parsing**: Parses certificate chains, signers, timestamps, and validity status into structured JSON dictionaries `[analyzer/windows/modules/auxiliary/digisig.py:51-103]()`.
- **Reporting**: Uploads the parsed signature structure to the ResultServer under `aux/DigiSig.json` `[analyzer/windows/modules/auxiliary/digisig.py:146-155]()`.

Sources: `[analyzer/windows/modules/auxiliary/digisig.py:1-164]`

### Human Interaction Simulation (`human.py`)
The `Human` module simulates user interaction within the guest VM to trigger malware behavior that might require user input `[analyzer/windows/modules/auxiliary/human.py:19-19]()`.

- **Window Enumeration**: Iterates through visible windows and child controls using `EnumWindows` and `EnumChildWindows` `[analyzer/windows/modules/auxiliary/human.py:35-36]()`.
- **Button Clicking**: Identifies and clicks buttons with specific text (e.g., "Yes", "OK", "Install") while avoiding negative actions (e.g., "Cancel", "Don't Run") `[analyzer/windows/modules/auxiliary/human.py:78-154]()`.
- **Mouse Movement**: Simulates realistic mouse movements to random positions or specific coordinates `[analyzer/windows/modules/auxiliary/human.py:38-40]()`.
- **Keyboard Input**: Sends keystrokes, including special keys like Enter, to interact with applications `[analyzer/windows/modules/auxiliary/human.py:223-226]()`.
- **Clipboard Interaction**: Sets clipboard data to simulate copy-paste actions `[analyzer/windows/modules/auxiliary/human.py:60-76]()`.
- **Instruction-based Automation**: Can follow a predefined sequence of mouse clicks and waits specified in analysis options `[analyzer/windows/modules/auxiliary/human.py:42-47]()`.

Sources: `[analyzer/windows/modules/auxiliary/human.py:1-686]`

## Analysis Lifecycle and Auxiliary Coordination

The `RunAuxiliary` class is responsible for the lifecycle management of all enabled auxiliary plugins during a task execution flow.

### Code Entity Space: Auxiliary Module Lifecycle
Title: "Task Execution and Auxiliary Coordination"
```mermaid
sequenceDiagram
    participant AM as AnalysisManager
    participant RA as RunAuxiliary
    participant PL as lib/cuckoo/core/plugins.py
    participant AUX as Auxiliary

    AM->>RA: __init__(task, machine)
    AM->>RA: start()
    RA->>PL: list_plugins(group="auxiliary")
    PL-->>RA: module_list
    loop For each module
        RA->>AUX: start()
    end
    Note over AM: Analysis runs in VM
    AM->>RA: stop()
    loop For each enabled module
        RA->>AUX: stop()
    end
```
Sources: `[lib/cuckoo/core/plugins.py:136-199]`, `[modules/auxiliary/sniffer.py:38-100]`

## Summary of Key Modules

| Module | Location | Purpose | Key Function/Class |
| :--- | :--- | :--- | :--- |
| **Sniffer** | Host | PCAP traffic capture | `Sniffer.start()` `[modules/auxiliary/sniffer.py:38-106]()` |
| **Disguise** | Guest (Win) | Anti-anti-VM/Sandbox hardening | `Disguise.change_productid()` `[analyzer/windows/modules/auxiliary/disguise.py:85-94]()` |
| **TLSDump** | Guest (Win) | Extract TLS Secrets from LSASS | `TLSDumpMasterSecrets.start()` `[analyzer/windows/modules/auxiliary/tlsdump.py:35-68]()` |
| **During_script** | Guest (Win) | Execute custom logic during analysis | `During_script.run()` `[analyzer/windows/modules/auxiliary/during_script.py:53-73]()` |
| **Pre_script** | Guest (Win) | Execute setup logic before analysis | `Pre_script.start()` `[analyzer/windows/modules/auxiliary/pre_script.py:1-50]()` |
| **Screenshots** | Guest (Win/Linux) | Periodic capture & QR detection | `Screenshots.run()` `[analyzer/windows/modules/auxiliary/screenshots.py:1-119]()` |
| **DigiSig** | Guest (Win) | Authenticode validation | `DigiSig.start()` `[analyzer/windows/modules/auxiliary/digisig.py:105-130]()` |
| **Human** | Guest (Win) | Simulate user interaction | `Human.run()` `[analyzer/windows/modules/auxiliary/human.py:1-685]()` |
| **RecentFiles** | Guest (Win) | Create fake recent files | `RecentFiles.start()` `[analyzer/windows/modules/auxiliary/recentfiles.py:1-50]()` |
| **Usage** | Guest (Win) | Simulate system usage | `Usage.start()` `[analyzer/windows/modules/auxiliary/usage.py:1-50]()` |
| **Browser** | Guest (Win) | Simulate browser activity | `Browser.start()` `[analyzer/windows/modules/auxiliary/browser.py:1-42]()` |

Sources: `[modules/auxiliary/sniffer.py:31]`, `[analyzer/windows/modules/auxiliary/disguise.py:47]`, `[analyzer/windows/modules/auxiliary/tlsdump.py:23]`, `[analyzer/windows/modules/auxiliary/during_script.py:14]`, `[analyzer/windows/modules/auxiliary/pre_script.py:13]`, `[analyzer/windows/modules/auxiliary/screenshots.py:58]`, `[analyzer/windows/modules/auxiliary/digisig.py:20]`, `[analyzer/windows/modules/auxiliary/human.py:19]`, `[analyzer/windows/modules/auxiliary/recentfiles.py:1-50]`, `[analyzer/windows/modules/auxiliary/usage.py:1-50]`, `[analyzer/windows/modules/auxiliary/browser.py:1-50]`

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILLS.md](SKILLS.md)
- [docs/book/src/_images/screenshots/debugger2disassembler.png](docs/book/src/_images/screenshots/debugger2disassembler.png)
- [docs/book/src/usage/cluster_administration.rst](docs/book/src/usage/cluster_administration.rst)
- [docs/book/src/usage/index.rst](docs/book/src/usage/index.rst)
- [docs/book/src/usage/internals.rst](docs/book/src/usage/internals.rst)
- [docs/book/src/usage/monitor.rst](docs/book/src/usage/monitor.rst)
- [docs/book/src/usage/performance.rst](docs/book/src/usage/performance.rst)
- [modules/processing/script_log_processing.py](modules/processing/script_log_processing.py)
- [tests/test_agent_worktree.py](tests/test_agent_worktree.py)
- [utils/agent_worktree.py](utils/agent_worktree.py)

</details>



## Purpose and Scope

This section covers advanced operational topics for production CAPEv2 deployments: security hardening, monitoring infrastructure, cloud/specialized machinery implementations, guest-side agent details, multi-tenancy enforcement, interactive analysis via Guacamole, and advanced network routing. As a parent page, it provides a high-level architectural overview and links to dedicated child pages for deep technical details.

Advanced topics assume familiarity with host installation [lib/cuckoo/core/startup.py:92-136](), core task orchestration [lib/cuckoo/core/analysis_manager.py:101-118](), and system daemon configuration [cuckoo.py:98-112]().

Sources: [lib/cuckoo/core/startup.py:92-136](), [lib/cuckoo/core/analysis_manager.py:101-118](), [cuckoo.py:98-112]()

## Production Deployment Architecture

Production CAPEv2 deployments integrate security gateways, cloud machinery modules, resource-bounded workers, and privileged network routing daemons. The architecture isolates user-facing components from internal sandbox execution nodes.

### Production Deployment Topology
```mermaid
graph TB
    subgraph "Web_Tier_Nginx_WAF"
        Nginx["Nginx"]
        ModSecurity["ModSecurity"]
        CrowdSecurity["CrowdSecurity"]
    end

    subgraph "Application_Tier_Master"
        WebUI_Django["web/manage.py"]
        Scheduler["lib/cuckoo/core/scheduler.py"]
        MachineryManager["lib/cuckoo/core/machinery_manager.py"]
    end

    subgraph "Application_Tier_Specialized_Workers"
        Azure_Machinery_az_py["modules/machinery/az.py"]
        AWS_Machinery_aws_py["modules/machinery/aws.py"]
        RooterDaemon["utils/rooter.py"]
    end

    subgraph "Monitoring_and_Storage"
        Prometheus["Prometheus"]
        ScalingBoundedSemaphore["lib/cuckoo/core/machinery_manager.py::ScalingBoundedSemaphore"]
    end

    Nginx --> ModSecurity
    ModSecurity --> CrowdSecurity
    Nginx --> WebUI_Django
    WebUI_Django --> Scheduler
    Scheduler --> MachineryManager
    MachineryManager --> Azure_Machinery_az_py
    MachineryManager --> AWS_Machinery_aws_py
    MachineryManager --> ScalingBoundedSemaphore
    RooterDaemon --> MachineryManager

    classDef entity font-family:monospace
    class Nginx,ModSecurity,CrowdSecurity,WebUI_Django,Scheduler,MachineryManager,Azure_Machinery_az_py,AWS_Machinery_aws_py,RooterDaemon,Prometheus,ScalingBoundedSemaphore entity
```

Sources: [lib/cuckoo/core/machinery_manager.py:1-42](), [modules/machinery/az.py:1-124](), [modules/machinery/aws.py:1-136](), [utils/rooter.py:1-50]()

## Security Hardening

Production deployments implement comprehensive security layers to defend the host environment and web interface against compromise. This includes Nginx `ModSecurity` integration [installer/cape2.sh:50](), `CrowdSec` behavioral threat intelligence [installer/cape2.sh:45](), strict firewall rule enforcement, and execution safelists.

For details, see [Security Hardening](#11.1).

Sources: [installer/cape2.sh:45](), [installer/cape2.sh:50]()

## Monitoring and Performance

Advanced operations leverage Prometheus and Grafana for metrics collection, LibreNMS via SNMP for infrastructure health, and `node_exporter` for host telemetry [installer/cape2.sh:41](). Processing performance is optimized using engine tuning parameters like `Pebble` for concurrency [pyproject.toml:15](), alongside memory resource restrictions. The `ram_boost` option in `conf/processing.conf` can keep the entire API list in RAM for faster processing, requiring significant memory resources [docs/book/src/usage/performance.rst:31-35]().

For details, see [Monitoring and Performance](#11.2).

Sources: [installer/cape2.sh:41](), [pyproject.toml:15](), [docs/book/src/usage/performance.rst:31-35]()

## Cloud and Specialized Machinery

CAPEv2 supports dynamic scaling and specialized virtualization backends, including Azure VM Scale Sets (`az.py`), AWS EC2, GCP (with GCS reporting and Pub/Sub), KVMRemote, Hyper-V, Proxmox, and physical bare-metal machinery integration. Optional dependencies for cloud providers are defined in `pyproject.toml` under `[project.optional-dependencies]` [pyproject.toml:96-107](). The `utils/fstab.py` utility is also available for distributed CAPE with NFS mode, particularly useful for cloud setups like Google Cloud Platform for auto-scaling [docs/book/src/usage/internals.rst:15-16]().

For details, see [Cloud and Specialized Machinery](#11.3).

Sources: [pyproject.toml:96-107](), [docs/book/src/usage/internals.rst:15-16]()

## Guest Agent — Python and Go Implementations

The guest environment relies on agents to execute samples and communicate with the host via HTTP API endpoints. CAPEv2 provides both the traditional Python implementation (`agent/agent.py`) and a zero-dependency Go port (`agent/go/`) designed for lightweight guest environments, supporting self-updates, artifact staging, and administrative tooling. The debugger, a powerful feature of the sandbox, is configured at submission and allows for dynamic breakpoint setting, instruction tracing, and actions like control flow manipulation or memory dumping [docs/book/src/usage/monitor.rst:1-99]().

For details, see [Guest Agent — Python and Go Implementations](#11.4).

Sources: [SKILLS.md:28](), [docs/book/src/usage/monitor.rst:1-99]()

## Multi-Tenancy and Authentication

Multi-tenancy enforcement provides strict logical isolation between organizational units through visibility levels (public, tenant, private), OIDC/allauth integration [pyproject.toml:67](), API key permissions, and advisory-lock visibility reconciliation in the hybrid database layer.

For details, see [Multi-Tenancy and Authentication](#11.5).

Sources: [pyproject.toml:67]()

## Interactive Desktop (Guacamole)

Interactive analysis sessions are powered by Apache Guacamole integration. This system handles view routing (`web/guac/`), WebSocket connection consumers, session token minting, Nginx reverse-proxy configuration, and Guacamole recording playback. The `pyguacamole` library is used for this integration [pyproject.toml:85]().

For details, see [Interactive Desktop (Guacamole)](#11.6).

Sources: [pyproject.toml:85]()

## Network Routing and the Rooter

Network traffic isolation and advanced routing are managed by the privileged rooter daemon (`utils/rooter.py`, `lib/cuckoo/core/rooter.py`). The rooter configures `iptables`, Linux routing tables, next-hop gateway pools, fail-closed policies, and traffic interception via `mitmdump` auxiliary modules.

### Network Routing and Rooter Control Flow
```mermaid
graph TB
    subgraph "Core_Orchestration"
        Scheduler["lib/cuckoo/core/scheduler.py"]
        AnalysisManager["lib/cuckoo/core/analysis_manager.py"]
    end

    subgraph "Routing_Configuration_and_Daemons"
        routing_conf["conf/default/routing.conf.default"]
        rooter_py["lib/cuckoo/core/rooter.py"]
        utils_rooter["utils/rooter.py"]
    end

    subgraph "Interception_and_Egress"
        MitmdumpAux["modules/auxiliary/Mitmdump.py"]
        IptablesEngine["iptables / iproute2"]
    end

    Scheduler --> AnalysisManager
    AnalysisManager --> rooter_py
    routing_conf --> rooter_py
    rooter_py --> utils_rooter
    utils_rooter --> IptablesEngine
    AnalysisManager --> MitmdumpAux
    MitmdumpAux --> utils_rooter

    classDef entity font-family:monospace
    class Scheduler,AnalysisManager,routing_conf,rooter_py,utils_rooter,MitmdumpAux,IptablesEngine entity
```

For details, see [Network Routing and the Rooter](#11.7).

Sources: [docs/book/src/usage/rooter.rst:1-2](), [SKILLS.md:46]()

## Summary

Advanced CAPEv2 operations unite host-level security hardening, cloud elasticity, guest agent versatility, and privilege-separated networking. By delegating specific operational domains to child pages, administrators can tailor security, performance, and routing to production environments.

Sources: [SKILLS.md:1-316]()

---

# Page: Security Hardening

# Security Hardening

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.actrc](.actrc)
- [.github/actions/python-setup/action.yml](.github/actions/python-setup/action.yml)
- [.github/workflows/export-requirements.yml](.github/workflows/export-requirements.yml)
- [.github/workflows/pip-audit.yml](.github/workflows/pip-audit.yml)
- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [.github/workflows/yara-audit.yml](.github/workflows/yara-audit.yml)
- [data/safelist/disposable_domain_list.txt](data/safelist/disposable_domain_list.txt)
- [docs/book/src/development/code_style.rst](docs/book/src/development/code_style.rst)
- [lib/cuckoo/common/files.py](lib/cuckoo/common/files.py)
- [lib/cuckoo/common/safelist.py](lib/cuckoo/common/safelist.py)
- [tests/test_files.py](tests/test_files.py)
- [web/templates/account/email.html](web/templates/account/email.html)
- [web/templates/account/email_confirm.html](web/templates/account/email_confirm.html)
- [web/templates/account/password_change.html](web/templates/account/password_change.html)
- [web/templates/account/password_reset.html](web/templates/account/password_reset.html)
- [web/templates/account/password_reset_done.html](web/templates/account/password_reset_done.html)
- [web/templates/account/password_reset_from_key.html](web/templates/account/password_reset_from_key.html)
- [web/templates/account/password_reset_from_key_done.html](web/templates/account/password_reset_from_key_done.html)
- [web/templates/account/verification_sent.html](web/templates/account/verification_sent.html)
- [web/templates/account/verified_email_required.html](web/templates/account/verified_email_required.html)
- [web/templates/analysis/behavior/_search.html](web/templates/analysis/behavior/_search.html)
- [web/templates/robots.txt](web/templates/robots.txt)
- [web/web/headers.py](web/web/headers.py)

</details>



This page documents the security hardening measures implemented in CAPEv2 to protect the analysis infrastructure from attacks, unauthorized access, and abuse. Security hardening encompasses web application protection, network security, access control, file storage safety, virtualization stealth, and data safelisting.

---

## Overview of Security Layers

CAPEv2 implements defense-in-depth security with multiple layers of protection. The system is designed to isolate potentially malicious guest traffic while protecting the host, database backends, and the web interface from exploitation.

Title: "DefenseInDepthArchitecture"
```mermaid
graph TB
    Internet["Internet"]
    
    subgraph Network_Perimeter
        Firewall["iptables/firewalld Network Filtering"]
        CrowdSec["CrowdSecurity Bouncer and Agent"]
    end
    
    subgraph Web_Application_Layer
        Nginx["Nginx Reverse Proxy SSL/TLS"]
        ModSec["ModSecurity WAF OWASP Rules"]
        CSP["Content Security Policy django-csp"]
    end
    
    subgraph Application_Layer
        Django["Django Web Framework web/apiv2"]
        Auth["Authentication OIDC and Local web/web/allauth_adapters.py"]
        Tenancy["Multi-tenancy web/users/tenancy.py"]
        RateLimit["django-ratelimit"]
    end
    
    subgraph Infrastructure_Layer
        Monitoring["LibreNMS/Prometheus/Grafana"]
        DB_Security["PostgreSQL/MongoDB Auth"]
    end
    
    Internet --> Firewall
    Firewall --> CrowdSec
    CrowdSec --> Nginx
    Nginx --> ModSec
    ModSec --> Django
    
    Django --> Auth
    Django --> Tenancy
    Django --> RateLimit
    Django --> CSP
    
    Monitoring -.-> Nginx
```

Sources: `[web/users/tenancy.py:9-62]`, `[web/web/allauth_adapters.py:6-15]`, `[installer/cape2.sh:135-139]`

---

## Automated Hardening via Installer

The `installer/cape2.sh` script provides automated commands to deploy security components and configure the host environment:

- **ModSecurity**: The `modsecurity` command installs the Nginx ModSecurity plugin to provide Web Application Firewall (WAF) capabilities `[installer/cape2.sh:50-50]()`.
- **CrowdSecurity**: The `install_crowdsecurity` function automates the deployment of the CrowdSec agent and the Nginx bouncer (`crowdsec-nginx-bouncer`), which uses community-sourced threat intelligence to block malicious IP addresses `[installer/cape2.sh:172-180]()`.
- **Nginx Hardening**: The Nginx setup routine configures the web server with `realip` support and SSL/TLS best practices `[installer/cape2.sh:23-24]()`.
- **OS Hardening**: The script masks power management targets (`sleep.target`, `suspend.target`, etc.) to ensure analysis continuity and system stability `[installer/kvm-qemu.sh:76-76]()`.

Sources: `[installer/cape2.sh:23-50]`, `[installer/cape2.sh:172-180]`, `[installer/kvm-qemu.sh:76-76]`

---

## Web Application Security and HTTP Headers

### Response Headers Middleware
CAPEv2 enforces strict HTTP security headers via the `CuckooHeaders` middleware class located in `web/web/headers.py`. This middleware intercepts responses to inject protective headers:
- **Server Identity Masking**: Sets `Server` to `"Machete Server"` and injects `X-Cuckoo-Version` `[web/web/headers.py:27-28]()`.
- **MIME Sniffing Prevention**: Sets `X-Content-Type-Options` to `"nosniff"` `[web/web/headers.py:29-29]()`.
- **Clickjacking Defense**: Sets `X-Frame-Options` to `"DENY"` `[web/web/headers.py:30-30]()`.
- **XSS Filtering**: Enables browser XSS filters via `X-XSS-Protection: 1; mode=block` `[web/web/headers.py:31-31]()`.
- **Cache Control**: Disables caching (`Pragma: no-cache`, `Cache-Control: no-cache`, `Expires: 0`) for sensitive analysis views `[web/web/headers.py:32-34]()`.
- **Permissions Policy**: Restricts powerful browser features (camera, microphone, geolocation, usb, payment) explicitly `[web/web/headers.py:35-37]()`.

### Session Lifetimes and Inactivity Timeouts
To mitigate session hijacking risks, Django sessions are configured with a sliding idle timeout. As defined in `web/web/local_settings.py`, `SESSION_COOKIE_AGE` is set to `28800` seconds (8 hours) and `SESSION_SAVE_EVERY_REQUEST` is set to `True` `[web/web/local_settings.py:54-55]()`. This resets the inactivity window on each authenticated request, forcing re-authentication after 8 hours of continuous inactivity.

### API Key Management and Policy Access
API key management is governed by granular policies (`web/apikey/policy.py`) and surfaced to templates via `apikey_access` context processors (`[web/apikey/context_processors.py:6-9]()`). The interface template (`[web/apikey/templates/apikey/list.html:1-72]()`) provides secure one-time key flashing and immediate revocation mechanisms.

Sources: `[web/web/headers.py:18-38]`, `[web/web/local_settings.py:54-55]`, `[web/apikey/context_processors.py:6-9]`, `[web/apikey/templates/apikey/list.html:1-72]`

---

## Safelists, Blacklists, and Web Indexing Control

### Safelist Management (`lib/cuckoo/common/safelist.py`)
CAPEv2 provides a dedicated safelisting module (`lib/cuckoo/common/safelist.py`) to manage domain, IP, URL, and hash safelists. The `_load_safelist` helper reads text files from `data/safelist/` and populates memory sets:
- `is_safelisted_domain(domain)` checks against `domain.txt` `[lib/cuckoo/common/safelist.py:31-36]()`.
- `is_safelisted_ip(ip)` checks against `ip.txt` `[lib/cuckoo/common/safelist.py:39-44]()`.
- Similar functions exist for MISP domains, IPs, URLs, and hashes `[lib/cuckoo/common/safelist.py:47-76]()`.

### Disposable Domain Filtering
- **Disposable Domain List**: The `data/safelist/disposable_domain_list.txt` file enumerates disposable email domains (e.g., `0-mail.com`, `10minutemail.com`) to prevent registration abuse and spam `[data/safelist/disposable_domain_list.txt:1-397]()`.

### Search Engine Crawling Control
- **robots.txt Rules**: The `web/templates/robots.txt` file disallows web crawlers from indexing sensitive operational endpoints such as `/file/`, `/compare/`, `/submit/`, and dynamic analysis reports under `/analysis/[\w_]/` `[web/templates/robots.txt:1-25]()`.

Sources: `[lib/cuckoo/common/safelist.py:1-76]`, `[data/safelist/disposable_domain_list.txt:1-397]`, `[web/templates/robots.txt:1-26]`

---

## Infrastructure and Virtualization Security

### Virtualization Evasion Protection
The `installer/kvm-qemu.sh` script applies patches to QEMU and SeaBIOS to hide the virtualization environment from malware:
- **CPU ID Spoofing**: Replaces default QEMU CPU strings with common consumer hardware strings `[installer/kvm-qemu.sh:79-81]()`.
- **Hypervisor Hiding**: Replaces the `"KVMKVMKVM"` signature with vendor-realistic strings `[installer/kvm-qemu.sh:82-85]()`.
- **Hardware String Randomization**: Replaces standard QEMU disk and DVD strings with vendor names `[installer/kvm-qemu.sh:86-93]()`.

Sources: `[installer/kvm-qemu.sh:79-123]`, `[installer/cape2.sh:15-63]`

---

## Entity Mapping

Title: "SecurityHardeningCodeMapping"
```mermaid
graph LR
    subgraph Code_Entity_Space
        CuckooHeaders["web/web/headers.py:CuckooHeaders"]
        SafelistPy["lib/cuckoo/common/safelist.py:_load_safelist"]
        DisposableList["data/safelist/disposable_domain_list.txt"]
        RobotsTxt["web/templates/robots.txt"]
        TenancyPy["web/users/tenancy.py:viewer_for"]
        LocalSettings["web/web/local_settings.py:SESSION_COOKIE_AGE"]
        ApiKeyContext["web/apikey/context_processors.py:apikey_access"]
    end

    subgraph Security_Domain
        SecurityHeaders["HTTP Security Headers and Permissions Policy"]
        SafeStorage["Safelisting and Domain Validation"]
        SpamPrevention["Disposable Email Domain Filtering"]
        CrawlingDefense["Search Engine Indexing Disallowance"]
        TaskIsolation["Multi-Tenant Visibility and Access Control"]
        SessionSecurity["Sliding Idle Timeouts"]
        KeyPolicy["API Key Context and Management"]
    end

    CuckooHeaders --> SecurityHeaders
    SafelistPy --> SafeStorage
    DisposableList --> SpamPrevention
    RobotsTxt --> CrawlingDefense
    TenancyPy --> TaskIsolation
    LocalSettings --> SessionSecurity
    ApiKeyContext --> KeyPolicy
```

Sources: `[web/web/headers.py:18-38]`, `[lib/cuckoo/common/safelist.py:18-29]`, `[data/safelist/disposable_domain_list.txt:1-397]`, `[web/templates/robots.txt:1-26]`, `[web/users/tenancy.py:9-27]`, `[web/web/local_settings.py:54-55]`, `[web/apikey/context_processors.py:6-9]`

---

# Page: Monitoring and Performance

# Monitoring and Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILLS.md](SKILLS.md)
- [docs/book/src/Issues/Debugging_VM_issues.rst](docs/book/src/Issues/Debugging_VM_issues.rst)
- [docs/book/src/Issues/index.rst](docs/book/src/Issues/index.rst)
- [docs/book/src/_images/screenshots/debugger2disassembler.png](docs/book/src/_images/screenshots/debugger2disassembler.png)
- [docs/book/src/conf.py](docs/book/src/conf.py)
- [docs/book/src/index.rst](docs/book/src/index.rst)
- [docs/book/src/integrations/box-js.rst](docs/book/src/integrations/box-js.rst)
- [docs/book/src/integrations/index.rst](docs/book/src/integrations/index.rst)
- [docs/book/src/integrations/librenms.rst](docs/book/src/integrations/librenms.rst)
- [docs/book/src/usage/cluster_administration.rst](docs/book/src/usage/cluster_administration.rst)
- [docs/book/src/usage/index.rst](docs/book/src/usage/index.rst)
- [docs/book/src/usage/internals.rst](docs/book/src/usage/internals.rst)
- [docs/book/src/usage/monitor.rst](docs/book/src/usage/monitor.rst)
- [docs/book/src/usage/performance.rst](docs/book/src/usage/performance.rst)
- [lib/cuckoo/common/url_validate.py](lib/cuckoo/common/url_validate.py)
- [lib/cuckoo/core/processing_engine/prefork.py](lib/cuckoo/core/processing_engine/prefork.py)
- [modules/processing/boxjs.py](modules/processing/boxjs.py)
- [modules/processing/deduplication.py](modules/processing/deduplication.py)
- [modules/processing/script_log_processing.py](modules/processing/script_log_processing.py)
- [tests/_prefork_engine_subproc.py](tests/_prefork_engine_subproc.py)
- [tests/test_agent_worktree.py](tests/test_agent_worktree.py)
- [tests/test_deduplication_qr.py](tests/test_deduplication_qr.py)
- [tests/test_prefork_engine.py](tests/test_prefork_engine.py)
- [tests/test_prefork_reaping.py](tests/test_prefork_reaping.py)
- [tests/test_shared_extractor_pool.py](tests/test_shared_extractor_pool.py)
- [utils/agent_worktree.py](utils/agent_worktree.py)

</details>



## Purpose and Scope
This document covers the monitoring infrastructure and performance optimization strategies for CAPEv2 deployments. It details the implementation of LibreNMS SNMP monitoring, Prometheus/Grafana metrics collection, and system-level tuning for high-throughput malware analysis. This section also explores the technical implementation of the processing engines (`PreforkEngine`, `PebbleEngine`, and `TaskSource`) and their impact on performance, alongside strategies for mitigating bottlenecks in the analysis pipeline. For process management details, see **Section 2.4: Systemd Services and Process Management**. For scaling across multiple nodes, refer to **Section 8.1: Master-Worker Architecture**.

Sources: [lib/cuckoo/core/processing_engine/prefork.py:1-219](), [lib/cuckoo/core/processing_engine/source.py:1-37]()

## Monitoring Infrastructure
CAPEv2 supports two primary monitoring stacks: LibreNMS for comprehensive SNMP-based infrastructure monitoring and a Prometheus/Grafana stack for time-series metrics visualization, supplemented by `node_exporter` on worker nodes.

### Automated Deployment
The `cape2.sh` script provides automated installation for the entire monitoring stack.
*   **Prometheus & Grafana**: Installed via the `prometheus` command [installer/cape2.sh:130](). Versions are pinned to ensure compatibility, such as Prometheus 2.20.1 and Grafana 7.1.5 [installer/cape2.sh:27-28]().
*   **LibreNMS**: Enabled via the `librenms` command [installer/cape2.sh:126](). It supports advanced checks including IPMI sensors, ClamAV status, and MongoDB health [installer/cape2.sh:43-52]().
*   **Node Exporter**: Specifically targeted at worker servers to report system-level metrics (CPU, memory, disk I/O) to a central Prometheus instance [installer/cape2.sh:132]().

Sources: [installer/cape2.sh:27-132]()

### LibreNMS SNMP and Metrics Collection
LibreNMS integration provides a robust way to monitor CAPE components, system resources, and hypervisor health via SNMP queries.
*   **SNMP Configuration**: The installer allows configuring the community string, agent address, and location details [installer/cape2.sh:35-41]().
*   **Custom Checks**: Supports monitoring for RAID controllers (MegaRAID), mdadm, and specific MongoDB arguments for health checks [installer/cape2.sh:45-56]().

Sources: [installer/cape2.sh:32-56]()

## Performance Tuning

### System and Hypervisor Optimization
High-throughput deployments require tuning at the OS and hypervisor levels to reduce latency and overhead.
*   **Memory Management**: The `jemalloc` allocator is recommended to decrease Python memory usage and fragmentation during intensive processing tasks [installer/cape2.sh:133-134]().
*   **Hypervisor Performance**: When using KVM/QEMU, choosing SCSI virtual disk controllers over `virtio_blk` can significantly increase IOPS and throughput [installer/kvm-qemu.sh:29-30]().
*   **Storage Optimization**: Using a larger `cluster_size` in `qcow2` images (up to 2M) can provide better performance at the cost of disk space [installer/kvm-qemu.sh:32-34]().
*   **Network Congestion**: Enabling TCP BBR congestion control is recommended for improved network performance and reduced latency under load [installer/kvm-qemu.sh:198-199]().

Sources: [installer/cape2.sh:133-134](), [installer/kvm-qemu.sh:29-34](), [installer/kvm-qemu.sh:198-199]()

### Integration Performance (VirusTotal)
Integrations like VirusTotal can introduce bottlenecks if not configured correctly.
*   **Caching**: CAPE implements a caching mechanism for VT lookups to avoid redundant API calls. This is configurable for different file categories like `static`, `dropped`, and `procdump` [lib/cuckoo/common/integrations/virustotal.py:40-47]().
*   **On-Demand Analysis**: To save API quota and time, VT lookups can be set to `on_demand`, meaning they only trigger when explicitly requested via the web UI or API [lib/cuckoo/common/integrations/virustotal.py:199]().

Sources: [lib/cuckoo/common/integrations/virustotal.py:40-47](), [lib/cuckoo/common/integrations/virustotal.py:199]()

### Cluster Administration Utility
The `admin/admin.py` utility is critical for maintaining performance across large clusters [docs/book/src/usage/cluster_administration.rst:10-12]().
*   **Service Management**: It allows restarting `cape-processor.service` across all nodes simultaneously to clear stalled tasks [docs/book/src/usage/cluster_administration.rst:77-78]().
*   **File Consistency**: The tool can compare file listings between a master and workers to ensure all nodes are running identical versions of YARA rules and config extractors [docs/book/src/usage/cluster_administration.rst:43-63]().

Sources: [docs/book/src/usage/cluster_administration.rst:10-78]()

### Processing Engine Tuning (Prefork vs Pebble)
CAPEv2 offers two primary processing engines for handling post-analysis tasks: `PreforkEngine` and `PebbleEngine`. These engines manage the execution of `task_fn` (the actual processing logic) in parallel worker processes via `TaskSource`.

#### PreforkEngine
The `PreforkEngine` [lib/cuckoo/core/processing_engine/prefork.py:30-219]() is a single-threaded supervisor that forks a new child process for each task. Each child process runs exactly one task and then exits via `os._exit()` [lib/cuckoo/core/processing_engine/prefork.py:102](). This design ensures process isolation and prevents resource leaks between tasks.
*   **Process Isolation**: By forking a new process for each task, `PreforkEngine` guarantees that any state or resource modifications by one task do not affect subsequent tasks.
*   **Resource Management**: The supervisor reaps child processes via `_reap()` [lib/cuckoo/core/processing_engine/prefork.py:107-141]() and enforces a wall-clock timeout via `_enforce_timeouts()`. If a child exceeds its `timeout`, the supervisor sends `SIGTERM` to its process group (`os.killpg`), escalating to `SIGKILL` via `_escalate_kills()` if necessary [lib/cuckoo/core/processing_engine/prefork.py:143-219]().
*   **Single-threaded Invariant**: The supervisor itself must remain single-threaded before forking (`_assert_single_threaded()`) to avoid issues with shared resources and ensure proper process group management [lib/cuckoo/core/processing_engine/prefork.py:42-55](). This is verified by unit tests in [tests/test_prefork_engine.py:42-78]() and [tests/test_prefork_reaping.py:1-89]().
*   **Shared Extractor Pool**: Each child process enables a shared extractor pool (`file_extra_info.enable_shared_extractor_pool()`) for file extractions, which is shut down before exiting [lib/cuckoo/core/processing_engine/prefork.py:82-93](). This is tested in [tests/test_shared_extractor_pool.py:164-198]().
*   **Task Status**: The supervisor marks tasks as `TASK_REPORTED` upon successful completion [lib/cuckoo/core/processing_engine/prefork.py:130]() or `TASK_FAILED_PROCESSING` if the child crashes or times out [lib/cuckoo/core/processing_engine/prefork.py:138-140]().

Sources: [lib/cuckoo/core/processing_engine/prefork.py:30-219](), [tests/test_prefork_engine.py:42-78](), [tests/test_prefork_reaping.py:1-89](), [tests/test_shared_extractor_pool.py:164-198]()

#### PebbleEngine
The `PebbleEngine` [lib/cuckoo/core/processing_engine/pebble.py:18-177]() utilizes the `pebble` library to manage a pool of worker processes. It mirrors the historical `autoprocess` loop and is preserved as an A/B control.
*   **Process Pool**: Uses `pebble.ProcessPool` to manage a fixed number of worker processes (`max_workers`) [lib/cuckoo/core/processing_engine/pebble.py:122]().
*   **Worker Recycling**: By default, `max_tasks` is set to 0, meaning workers are not recycled, preventing deadlocks in multiprocessing `_exit_function` [lib/cuckoo/core/processing_engine/pebble.py:33-37]().
*   **Stalled Task Detection**: `_reap_stalled()` identifies and marks as failed any tasks scheduled but never picked up by a worker past `timeout + stall_grace` [lib/cuckoo/core/processing_engine/pebble.py:72-113](). This is tested in [tests/test_pebble_engine.py:88-109]().
*   **Error Handling**: The `_done()` callback handles `TimeoutError` and `BaseException` from worker processes [lib/cuckoo/core/processing_engine/pebble.py:52-71](). This is tested in [tests/test_pebble_engine.py:137-160]().

Sources: [lib/cuckoo/core/processing_engine/pebble.py:18-177](), [tests/test_pebble_engine.py:1-160]()

#### TaskSource
Both engines rely on `TaskSource` [lib/cuckoo/core/processing_engine/source.py:11-37]() to fetch tasks from the database and update their status.
*   **Task Fetching**: `TaskSource.fetch()` retrieves tasks with a specific status while intelligently widening the query limit (`db_limit = limit + len(exclude_ids)`) to account for in-flight tasks, preventing worker starvation [lib/cuckoo/core/processing_engine/source.py:16-31](). This behavior is tested in [tests/test_processing_engine_source.py:31-42]().
*   **Status Updates**: `TaskSource.mark_failed()` updates a task's status to `TASK_FAILED_PROCESSING` [lib/cuckoo/core/processing_engine/source.py:33-37](). This is tested in [tests/test_processing_engine_source.py:57-67]().

Sources: [lib/cuckoo/core/processing_engine/source.py:11-37](), [tests/test_processing_engine_source.py:1-79]()

## Diagnostic and Performance Mapping

### Monitoring and Data Flow Architecture
This diagram bridges the installation scripts and configuration to the monitoring entities and deployment logic, mapping them directly to system components and code entities.

```mermaid
graph TD
    DeploymentLogic["installer/cape2.sh"] -->|"Installs"| PrometheusSrv["Prometheus_Srv"]
    DeploymentLogic -->|"Installs"| GrafanaSrv["Grafana_Srv"]
    DeploymentLogic -->|"Installs"| NodeExporter["node_exporter"]
    DeploymentLogic -->|"Configures"| SnmpDaemon["snmpd"]

    SnmpDaemon -->|"Monitors"| MongoDB["MongoDB"]
    SnmpDaemon -->|"Monitors"| ClamAV["ClamAV"]
    NodeExporter -->|"Scrapes"| WorkerMetrics["Worker_Metrics"]

    AdminOrchestration["admin/admin.py"] -->|"Restarts"| CapeProcessorService["cape-processor.service"]
    AdminOrchestration -->|"Verifies"| YaraRules["Yara_Rules"]
```
**Title: Monitoring and Data Flow Architecture**
Sources: [installer/cape2.sh:126-132](), [docs/book/src/usage/cluster_administration.rst:10-78]()

### Performance Entity Mapping
Mapping specific code classes and modules to the performance metrics and system behaviors they govern.

```mermaid
graph LR
    PreforkEngineClass["PreforkEngine<br/>lib/cuckoo/core/processing_engine/prefork.py"] -->|"Ensures process isolation and single-thread invariants"| StabilityControl["Stability_and_Resource_Control"]
    PebbleEngineClass["PebbleEngine<br/>lib/cuckoo/core/processing_engine/pebble.py"] -->|"Manages worker pool and reaps stalled tasks"| ThroughputReliability["Throughput_and_Reliability"]
    TaskSourceClass["TaskSource<br/>lib/cuckoo/core/processing_engine/source.py"] -->|"Prevents worker starvation via widened DB limits"| TaskSchedulingEff["Task_Scheduling_Efficiency"]
    JemallocAlloc["jemalloc"] -->|"Reduces Python memory fragmentation"| MemoryOpt["Memory_Optimization"]
    VTCacheModule["VT_Cache<br/>lib/cuckoo/common/integrations/virustotal.py"] -->|"Minimizes redundant API calls"| APILatency["API_Latency_Reduction"]
```
**Title: Performance Optimization Entity Mapping**
Sources: [lib/cuckoo/core/processing_engine/prefork.py:30-219](), [lib/cuckoo/core/processing_engine/pebble.py:18-177](), [lib/cuckoo/core/processing_engine/source.py:11-37](), [installer/cape2.sh:133-134](), [lib/cuckoo/common/integrations/virustotal.py:40-47]()

---

# Page: Cloud and Specialized Machinery

# Cloud and Specialized Machinery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conf/default/aws.conf.default](conf/default/aws.conf.default)
- [conf/default/cuckoomx.conf.default](conf/default/cuckoomx.conf.default)
- [conf/default/esx.conf.default](conf/default/esx.conf.default)
- [conf/default/externalservices.conf.default](conf/default/externalservices.conf.default)
- [conf/default/reporting.conf.default](conf/default/reporting.conf.default)
- [conf/default/vmwarerest.conf.default](conf/default/vmwarerest.conf.default)
- [docs/book/src/installation/host/gcs.rst](docs/book/src/installation/host/gcs.rst)
- [lib/cuckoo/common/gcp.py](lib/cuckoo/common/gcp.py)
- [lib/cuckoo/common/hypervisor_config.py](lib/cuckoo/common/hypervisor_config.py)
- [lib/cuckoo/common/integrations/peepdf.py](lib/cuckoo/common/integrations/peepdf.py)
- [lib/cuckoo/common/quarantine.py](lib/cuckoo/common/quarantine.py)
- [modules/auxiliary/AzSniffer.py](modules/auxiliary/AzSniffer.py)
- [modules/machinery/aws.py](modules/machinery/aws.py)
- [modules/machinery/az.py](modules/machinery/az.py)
- [modules/machinery/esx.py](modules/machinery/esx.py)
- [modules/machinery/kvm.py](modules/machinery/kvm.py)
- [modules/machinery/multi.py](modules/machinery/multi.py)
- [modules/machinery/physical.py](modules/machinery/physical.py)
- [modules/machinery/proxmox.py](modules/machinery/proxmox.py)
- [modules/machinery/virtualbox.py](modules/machinery/virtualbox.py)
- [modules/machinery/vmware.py](modules/machinery/vmware.py)
- [modules/machinery/vmwarerest.py](modules/machinery/vmwarerest.py)
- [modules/machinery/vmwareserver.py](modules/machinery/vmwareserver.py)
- [modules/machinery/vsphere.py](modules/machinery/vsphere.py)
- [modules/machinery/xenserver.py](modules/machinery/xenserver.py)
- [modules/reporting/gcs.py](modules/reporting/gcs.py)
- [tests/test_az_sniffer.py](tests/test_az_sniffer.py)
- [tests/test_parse_office.py](tests/test_parse_office.py)
- [tests/test_peepdf.py](tests/test_peepdf.py)
- [tests/test_proxmox.py](tests/test_proxmox.py)
- [utils/gcp_pubsub_service.py](utils/gcp_pubsub_service.py)
- [utils/submit.py](utils/submit.py)
- [web/web/middleware/__init__.py](web/web/middleware/__init__.py)
- [web/web/middleware/disable_auth_in_local.py](web/web/middleware/disable_auth_in_local.py)

</details>



This page documents CAPEv2's machinery implementations for cloud platforms (Azure, AWS, GCP) and specialized deployment scenarios. The primary focus is the Azure Virtual Machine Scale Sets (VMSS) machinery module (`[modules/machinery/az.py:107-108]()`), which provides auto-scaling analysis capacity, and the integration of specialized cloud services like GCP Pub/Sub (`[utils/gcp_pubsub_service.py:86]()`), AWS EC2 (`[modules/machinery/aws.py:29-30]()`), Proxmox (`[modules/machinery/proxmox.py:29-30]()`), physical machinery (`[modules/machinery/physical.py:27-28]()`), KVMRemote, and Hyper-V.

---

## Azure VMSS Machinery

The Azure machinery module `[modules/machinery/az.py:107-108]()` implements the `Azure` class inheriting from the base `Machinery` abstract class `[lib/cuckoo/common/abstracts.py:17-18]()`. It manages Azure Virtual Machine Scale Sets, providing dynamic auto-scaling of analysis capacity based on pending task load.

### Architecture and Components

The implementation uses a multi-threaded approach to manage Azure resources while staying within Azure's API limits (specifically the preemption chain limit of 4 concurrent operations `[modules/machinery/az.py:79-80]()`).

Title: "Azure Machinery Architecture and Code Space Mapping"
```mermaid
graph TB
    subgraph "CAPE_Host_Logic"
        AzureClass["Azure (modules/machinery/az.py:107)"]
        MachineryBase["Machinery (lib/cuckoo/common/abstracts.py:17)"]
        AzureClass --> |"Inherits"| MachineryBase
    end

    subgraph "Background_Threads"
        PoolMonitor["_thr_machine_pool_monitor (modules/machinery/az.py:267)"]
        ReimageThread["_thr_reimage_machines (modules/machinery/az.py:1064)"]
        DeleteThread["_thr_delete_machines (modules/machinery/az.py:1221)"]
        RefreshThread["_thr_refresh_clients (modules/machinery/az.py:244)"]
    end

    subgraph "Azure_Cloud_Entities"
        VMSS["VirtualMachineScaleSets"]
        NetworkWatcher["AzSniffer (modules/auxiliary/AzSniffer.py:38)"]
    end

    AzureClass --> PoolMonitor
    AzureClass --> RefreshThread
    
    PoolMonitor --> VMSS
    ReimageThread --> VMSS
    DeleteThread --> VMSS
```
Sources: `[modules/machinery/az.py:107-124]`, `[modules/machinery/az.py:244-267]`, `[modules/machinery/az.py:1064-1221]`, `[lib/cuckoo/common/abstracts.py:17-18]`, `[modules/auxiliary/AzSniffer.py:38-41]`

### Key Global State and Constants
Azure VMSS operations are throttled to prevent preemption errors. The following global variables manage this state:

| Variable | Code Entity / Line | Purpose |
| :--- | :--- | :--- |
| `MAX_CONCURRENT_VMSS_OPERATIONS` | `[modules/machinery/az.py:80]()` | Hard cap of 4 operations to avoid Azure preemption chain errors. |
| `current_vmss_operations` | `[modules/machinery/az.py:102]()` | Counter of active API calls (reimage/delete/update). |
| `reimage_vm_list` | `[modules/machinery/az.py:91]()` | FIFO queue for VMs requiring a clean state restore. |
| `delete_vm_list` | `[modules/machinery/az.py:92]()` | FIFO queue for VMs to be removed during scale-down. |

Sources: `[modules/machinery/az.py:69-102]`, `[modules/machinery/az.py:150-174]`

### Azure Network Sniffing (`AzSniffer`)
Standard `tcpdump` often fails in VMSS environments because the host does not have direct access to the guest network interfaces. CAPE provides `AzSniffer` `[modules/auxiliary/AzSniffer.py:38-41]()`, which utilizes Azure Network Watcher.

- **Start**: `create_packet_capture` initiates a `PacketCapture` targeting the VMSS using `NetworkManagementClient.packet_captures.begin_create` `[modules/auxiliary/AzSniffer.py:143-154]()`.
- **Storage**: Results are stored in an Azure Blob Storage container as `.cap` files `[conf/default/auxiliary.conf.default:38-40]()`.
- **Retrieval**: CAPE fetches the blob and converts it to standard PCAP for processing.

Sources: `[modules/auxiliary/AzSniffer.py:1-180]`, `[conf/default/auxiliary.conf.default:38-40]`

---

## AWS Machinery

The AWS machinery `[modules/machinery/aws.py:29-30]()` implements the `AWS` class supporting EC2-based analysis with optional auto-scaling capabilities.

### Implementation Details
- **Authentication**: Supports both explicit `aws_access_key_id`/`aws_secret_access_key` and IAM Roles via IMDSv2 `[modules/machinery/aws.py:58-72]()`.
- **Auto-Scaling**: The `_allocate_new_machine` method `[modules/machinery/aws.py:112-113]()` dynamically creates new EC2 instances using `boto3` when all existing machines are busy.
- **Tagging**: Uses the `AUTOSCALE_CUCKOO` tag `[modules/machinery/aws.py:39]()` to identify and manage instances created by the sandbox.
- **Machine Lifecycle**: Overrides `_initialize_check` and scale operations `[modules/machinery/aws.py:45-97]()` to ensure capacity is available before tasks are assigned.

Title: "AWS Machinery Allocation Flow and Code Entities"
```mermaid
graph LR
    subgraph "AWS_Machinery"
        AWSClass["AWS (modules/machinery/aws.py:29)"]
        AllocMethod["_allocate_new_machine (modules/machinery/aws.py:112)"]
        StartMethod["_start_next_machines (modules/machinery/aws.py:98)"]
    end

    subgraph "External_AWS"
        BotoClient["boto3.resource('ec2')"]
    end

    AWSClass --> AllocMethod
    AWSClass --> StartMethod
    AllocMethod --> BotoClient
    StartMethod --> BotoClient
```
Sources: `[modules/machinery/aws.py:29-41]`, `[modules/machinery/aws.py:58-72]`, `[modules/machinery/aws.py:98-164]`, `[modules/machinery/aws.py:178-183]`

---

## GCP Machinery and Pub/Sub Integration

CAPEv2 provides distinct GCP components: a standard machinery module for VM management (`[modules/machinery/gcp.py:23-24]()`) and a specialized Pub/Sub service for high-volume task ingestion (`[utils/gcp_pubsub_service.py:86]()`).

### GCP Machinery (`modules/machinery/gcp.py`)
The `GCP` class manages Google Compute Engine (GCE) instances.
- **Snapshot Restoration**: Unlike local KVM which uses QCOW2 snapshots, GCP machinery detaches the current disk and attaches a new disk created from a clean snapshot via `InstancesClient.detach_disk` and `InstancesClient.attach_disk` `[modules/machinery/gcp.py:165-195]()`.

Sources: `[modules/machinery/gcp.py:1-195]`

### GCP Pub/Sub Service (`utils/gcp_pubsub_service.py`)
For distributed environments, CAPE can ingest samples directly from GCP Pub/Sub.

Title: "GCP Pub/Sub Task Ingestion and Code Space Mapping"
```mermaid
graph LR
    subgraph "GCP_Cloud"
        Topic["PubSubTopic"]
        GCS["GoogleCloudStorage"]
    end

    subgraph "CAPE_Host"
        PS_Service["GCPPubSubService (utils/gcp_pubsub_service.py:86)"]
        SubFunc["submit_file (utils/submit.py:33)"]
        DB["Database (lib/cuckoo/core/database.py)"]
        Uploader["GCSUploader (lib/cuckoo/common/gcp.py:41)"]
    end

    Topic -->|"Message"| PS_Service
    PS_Service -->|"Download"| GCS
    PS_Service -->|"Call"| SubFunc
    SubFunc --> DB
    PS_Service --> Uploader
```
Sources: `[utils/gcp_pubsub_service.py:86-200]`, `[lib/cuckoo/common/gcp.py:41-112]`, `[utils/submit.py:33-52]`, `[lib/cuckoo/core/database.py]`

- **Message Processing**: `handle_message` parses JSON payloads containing metadata and sample references `[utils/gcp_pubsub_service.py:218-219]()`.
- **GCS Integration**: Samples are downloaded from Google Cloud Storage via `download_from_gcs` `[lib/cuckoo/common/gcp.py:23]()`.
- **Report Upload**: The `GCS` reporting module `[modules/reporting/gcs.py:15-16]()` uploads analysis results back to a GCS bucket using the `GCSUploader` `[lib/cuckoo/common/gcp.py:41-42]()`.

Sources: `[utils/gcp_pubsub_service.py:218-250]`, `[modules/reporting/gcs.py:15-22]`, `[lib/cuckoo/common/gcp.py:23-42]`

---

## Specialized Infrastructure Utilities

### Proxmox Machinery
The `Proxmox` machinery `[modules/machinery/proxmox.py:29-30]()` manages sandboxes in a Proxmox cluster.
- **VM Discovery**: `find_vm` uses the `/cluster/resources` API to locate a VM by its name label across all nodes in the cluster `[modules/machinery/proxmox.py:68-69]()`.
- **Snapshot Management**: `find_snapshot` retrieves the configured snapshot name from the database or heuristically determines the most recent one if none is specified `[modules/machinery/proxmox.py:162-163]()`.
- **Task Synchronization**: `wait_for_task` monitors the Proxmox task status to ensure operations like snapshots or reboots are completed before proceeding `[modules/machinery/proxmox.py:103-104]()`.

Sources: `[modules/machinery/proxmox.py:29-160]`, `[modules/machinery/proxmox.py:162-186]`

### Physical Machinery
The `Physical` machinery `[modules/machinery/physical.py:27-28]()` manages physical sandboxes, often integrated with the FOG Project for imaging.
- **Imaging**: Uses `fog_init` `[modules/machinery/physical.py:52]()` and `wake_on_lan` `[modules/machinery/physical.py:58]()` to restore physical hosts to a clean state.
- **Task Tracking**: `isTaskigDone` polls the FOG API to verify when a deployment task is finished `[modules/machinery/physical.py:78-79]()`.
- **Agent Connectivity**: After restoration, the module waits for the Cuckoo Agent to respond on the guest port `[modules/machinery/physical.py:158-167]()`.

Sources: `[modules/machinery/physical.py:27-105]`, `[modules/machinery/physical.py:115-167]`

### KVMRemote Machinery
The `KVMRemote` machinery `[modules/machinery/kvm.py:14-15]()` allows CAPEv2 to manage KVM virtual machines on a remote host. This is particularly useful for distributed deployments where analysis VMs are not co-located with the CAPE master.

- **Remote Execution**: It leverages SSH to execute `virsh` commands on the remote KVM host.
- **Configuration**: The remote host's IP, SSH username, and private key path are configured in `cuckoomx.conf` `[conf/default/cuckoomx.conf.default]()`.
- **VM Lifecycle**: Functions like `start_vm`, `stop_vm`, `snapshot_vm`, and `revert_vm` are implemented to control the remote KVM instances.

Sources: `[modules/machinery/kvm.py:14-15]`, `[conf/default/cuckoomx.conf.default]`

### Hyper-V Machinery
The `HyperV` machinery `[lib/cuckoo/common/hypervisor_config.py:12-13]()` provides support for managing virtual machines on Microsoft Hyper-V.

- **PowerShell Integration**: It interacts with Hyper-V via PowerShell cmdlets, executed locally or remotely.
- **VM Management**: It includes methods for starting, stopping, and reverting Hyper-V virtual machines to a clean snapshot.
- **Configuration**: Hyper-V specific settings, such as the PowerShell execution policy and remote management options, are configured in `cuckoomx.conf` `[conf/default/cuckoomx.conf.default]()`.

Sources: `[lib/cuckoo/common/hypervisor_config.py:12-13]`, `[conf/default/cuckoomx.conf.default]`

---

## Configuration Reference

| Config File | Key Parameters | Purpose |
| :--- | :--- | :--- |
| `az.conf` | `scale_sets`, `initial_pool_size` | Controls Azure VMSS scaling behavior and limits `[modules/machinery/az.py:152-169]()`. |
| `gcp.conf` | `project`, `auth_by`, `service_account_path` | GCP project identity and authentication credentials `[lib/cuckoo/common/gcp.py:72-102]()`. |
| `reporting.conf` | `[gcs] enabled`, `[mongodb] host` | Controls reporting destinations including cloud storage `[conf/default/reporting.conf.default:89-242]()`. |
| `proxmox.conf` | `username`, `password`, `hostname` | Credentials and API endpoint for Proxmox cluster management `[modules/machinery/proxmox.py:42-47]()`. |
| `cuckoomx.conf` | `kvmremote.host`, `kvmremote.username`, `hyperv.powershell_path` | Configuration for KVMRemote and Hyper-V machinery modules `[conf/default/cuckoomx.conf.default]()`. |

Sources: `[modules/machinery/az.py:152-170]`, `[lib/cuckoo/common/gcp.py:72-102]`, `[conf/default/reporting.conf.default:89-242]`, `[modules/machinery/proxmox.py:42-47]`, `[conf/default/cuckoomx.conf.default]`

---

# Page: Guest Agent — Python and Go Implementations

# Guest Agent — Python and Go Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [admin/admin.py](admin/admin.py)
- [admin/admin_conf.py_example](admin/admin_conf.py_example)
- [agent/agent.py](agent/agent.py)
- [agent/test_agent.py](agent/test_agent.py)
- [agent/test_python_architecture.py](agent/test_python_architecture.py)
- [analyzer/windows/modules/auxiliary/browsermonitor.py](analyzer/windows/modules/auxiliary/browsermonitor.py)
- [analyzer/windows/modules/packages/chromium_ext.py](analyzer/windows/modules/packages/chromium_ext.py)
- [analyzer/windows/modules/packages/firefox_ext.py](analyzer/windows/modules/packages/firefox_ext.py)
- [analyzer/windows/tests/modules/auxiliary/test_browsermonitor.py](analyzer/windows/tests/modules/auxiliary/test_browsermonitor.py)
- [analyzer/windows/tests/modules/packages/test_browser_ext.py](analyzer/windows/tests/modules/packages/test_browser_ext.py)
- [lib/cuckoo/common/admin_utils.py](lib/cuckoo/common/admin_utils.py)
- [lib/cuckoo/common/sshclient.py](lib/cuckoo/common/sshclient.py)
- [modules/reporting/browserext.py](modules/reporting/browserext.py)

</details>



The Guest Agent serves as the primary bridge between the CAPEv2 host and the guest VM analysis environment. Its core responsibilities include receiving analyzer components, executing malware samples, tracking system state, and exfiltrating results back to the host. CAPEv2 provides two primary implementations: the reference Python-based `agent.py` and a high-performance, zero-dependency Go port located in `agent/go/`.

Sources: [agent/agent.py:1-57]()

---

## 1. Agent Architecture and Data Flow

The agent runs inside the guest VM as a lightweight HTTP server using `MiniHTTPServer` [agent/agent.py:170-176]() and `MiniHTTPRequestHandler` [agent/agent.py:113-114](), listening for control commands from the CAPEv2 host's `GuestManager`.

### Host-Guest Interaction Flow
The sequence diagram below maps natural language analysis concepts to specific code entities across the host-guest boundary.

**Guest Initialization and Task Execution Flow**
```mermaid
sequenceDiagram
    participant H as "Host(GuestManager)"
    participant A as "MiniHTTPServer(agent.py)"
    participant P as "Analyzer(analyzer.py)"

    H->>A: "GET /status"
    A-->>H: "200 OK (Status: INIT)"
    H->>A: "POST /store (analyzer.zip)"
    A->>A: "Unzip to Temp Directory"
    H->>A: "POST /execute (analyzer.py)"
    A->>P: "Spawn Process (Non-blocking)"
    P->>P: "Inject DLLs & Monitor"
    H->>A: "GET /status"
    A-->>H: "200 OK (Status: RUNNING)"
    P->>H: "Exfiltrate Logs (ResultServer)"
    P->>A: "POST /status (Status: COMPLETE)"
    H->>A: "GET /status"
    A-->>H: "200 OK (Status: COMPLETE)"
```
Sources: [agent/agent.py:75-98](), [agent/agent.py:113-145](), [agent/agent.py:170-205](), [agent/test_agent.py:182-204]()

---

## 2. HTTP API Endpoints

The agent exposes a REST-like API to handle file transfers, execution control, status queries, and browser log collection. The Python implementation parses multipart and url-encoded payloads via `_parse_form_and_files()` [agent/agent.py:116-145]().

| Endpoint | Method | Description | Implementation Detail |
| :--- | :--- | :--- | :--- |
| `/status` | GET/POST | Returns current state and async processes. | Returns `Status` enum (`INIT`, `RUNNING`, `COMPLETE`, `FAILED`, `EXCEPTION`). [agent/agent.py:75-96]() |
| `/execute` | POST | Executes a command on the guest system. | Supports asynchronous execution for non-blocking analysis. [agent/agent.py:51]() |
| `/execpy` | POST | Executes a Python snippet or command string. | Dynamically runs logic via `exec()` or subprocesses. [agent/agent.py:50]() |
| `/store` | POST | Uploads a file from host to guest. | Deploys `analyzer.zip` to the guest filesystem. [agent/agent.py:116-145]() |
| `/retrieve` | POST | Downloads a file from guest to host. | Used for retrieving memory dumps and artifacts. [agent/agent.py:147-160]() |
| `/push` | POST | Initiates file transfer from agent to host. | Supports subdirectory uploads and large files. [agent/agent.py:54-57]() |
| `/update` | POST | Triggers self-update of the agent binary. | Manages binary replacement and process restart. [agent/agent.py:49-57]() |
| `/browser_extension` | POST | Receives network request logs from extensions. | Bypasses standard IP restrictions for local logging. [agent/agent.py:210-212]() |

Sources: [agent/agent.py:75-96](), [agent/agent.py:113-168](), [agent/agent.py:210-212]()

---

## 3. Python Implementation (`agent.py`)

The Python agent acts as the primary reference implementation, utilizing `socketserver.ThreadingTCPServer` [agent/agent.py:189-190]() to process concurrent requests.

### Key Components
- **`MiniHTTPServer`**: Implements custom routing via the `route` decorator [agent/agent.py:198-204]().
- **State Tracking**: Uses a global `state` dictionary storing `Status` values and background process handles [agent/agent.py:105-110]().
- **Version and Architecture Enforcement**: Requires Python >= 3.6 [agent/agent.py:38-39](), and for Windows guests, recommends an x86 Python build to correctly interact with low-level 32-bit/64-bit Windows hooking libraries [agent/agent.py:41-47]().
- **Security Check**: Validates incoming `client_ip` against state records or localhost to prevent unauthorized task manipulation [agent/agent.py:207-212]().

Sources: [agent/agent.py:38-47](), [agent/agent.py:105-110](), [agent/agent.py:189-212]()

---

## 4. Go Implementation (`agent/go/`)

The Go agent port offers an optimized, low-footprint alternative for CAPEv2 environments.

### Design Principles
- **Zero Dependencies**: Statically compiled binary requiring no external runtime libraries, interpreters, or package managers on the guest VM.
- **Enhanced Stealth**: Lower process footprint reduces signature exposure compared to a full Python installation.
- **Security Enforcement**: Restricts inbound communication to authorized host addresses.
- **Cross-Platform Compilation**: Supports multi-architecture builds for Windows (x86/x64) and Linux.

### Build Targets
```bash
# Windows x86
GOOS=windows GOARCH=386 go build -o agent.exe

# Windows x64
GOOS=windows GOARCH=amd64 go build -o agent.exe

# Linux x64
GOOS=linux GOARCH=amd64 go build -o agent
```
Sources: [agent/agent.py:11-23]()

---

## 5. Mutex Management (Windows)

On Windows guests, the agent supports `POST /mutex` and `DELETE /mutex` endpoints to pre-create or manage system mutexes using `ctypes.windll` to interface with `kernel32.dll` [agent/agent.py:60-73]().

**Code Entity Association: Mutex Implementation**
```mermaid
graph TD
    subgraph "PythonEntityagent/agent.py"
        PM["post_mutex()"]
        DM["delete_mutex()"]
        AM["agent_mutexes_dict"]
    end

    subgraph "WindowsAPIkernel32dll"
        K1["kernel32.CreateMutexA_/_OpenMutexW"]
        K2["kernel32.WaitForSingleObject"]
        K3["kernel32.ReleaseMutex"]
    end

    PM --> K1
    PM --> K2
    DM --> K3
    AM -- "StoresHandles" --> PM
```
Sources: [agent/agent.py:60-73](), [agent/agent.py:103-104](), [agent/test_agent.py:73-180]()

---

## 6. Self-Update Mechanism

The agent supports remote self-updates through the `/update` endpoint [agent/agent.py:49-57]().

1. **Deployment**: The host posts the updated binary payload to the agent.
2. **Replacement**: The agent safely overwrites its binary on disk [agent/agent.py:11-23]().
3. **Restart**: The agent restarts its process context to run the updated codebase [agent/test_agent.py:182-204]().
4. **Socket Rebind**: The server enables `allow_reuse_address = True` on the `ThreadingTCPServer` to ensure immediate port binding upon restart [agent/agent.py:189-196]().

Sources: [agent/agent.py:49-57](), [agent/agent.py:189-196](), [agent/test_agent.py:182-204]()

---

## 7. Browser Extension & Auxiliary Monitoring

The agent integrates with browser extension packages (`extra/browser_extension/`) to log network traffic across Firefox, Chromium, and Tor browsers.

- **Extension Hooking**: `extra/browser_extension/background.js` intercepts browser requests via `browser.webRequest` and POSTs them to `http://localhost:8000/browser_extension` [analyzer/windows/modules/auxiliary/browsermonitor.py:38-48]().
- **Auxiliary Collection**: The `Browsermonitor` auxiliary module polls temporary folders for JSON request logs written by the agent, uploading them to the host as `browser/requests.log` upon analysis completion [analyzer/windows/modules/auxiliary/browsermonitor.py:50-162]().
- **Browser Packages**: Packages such as `chromium_ext` [analyzer/windows/modules/packages/chromium_ext.py:11-29]() and `firefox_ext` [analyzer/windows/modules/packages/firefox_ext.py:30-59]() launch browsers with the extension preloaded.

Sources: [analyzer/windows/modules/auxiliary/browsermonitor.py:38-162](), [agent/agent.py:210-212](), [analyzer/windows/modules/packages/chromium_ext.py:11-29](), [analyzer/windows/modules/packages/firefox_ext.py:30-59](), [analyzer/windows/tests/modules/auxiliary/test_browsermonitor.py:50-129](), [analyzer/windows/tests/modules/packages/test_browser_ext.py:25-31]()

---

## 8. Admin Tooling (`admin/admin.py`)

The `admin/admin.py` utility script coordinates deployment operations, remote file synchronization, and worker maintenance across CAPEv2 nodes.

Key CLI actions include:
- **`--deploy-file`**: Deploys updated agent binaries or config files to remote worker targets [admin/admin.py:120]().
- **`--execute-command`**: Runs administrative shell commands across remote servers [admin/admin.py:124]().
- **`--deploy-local-changes` / `--deploy-remote-changes`**: Synchronizes repository updates to worker nodes [admin/admin.py:128-141]().
- **SSH Jump Client**: Manages multi-hop SSH tunneling via `lib.cuckoo.common.sshclient.SSHJumpClient` (`-jbo`, `-jbs`) [lib/cuckoo/common/sshclient.py:31](), [admin/admin.py:100-108]().

Configuration parameters such as `CAPE_PATH`, `REMOTE_SERVER_USER`, and jump host attributes are defined in `admin_conf.py` [admin/admin_conf.py_example:1-56]().

Sources: [admin/admin.py:18-158](), [lib/cuckoo/common/admin_utils.py:75-77](), [lib/cuckoo/common/sshclient.py:31](), [admin/admin_conf.py_example:1-56]()

---

## 9. KnowledgeBaseBot Integration

The agent architecture is paired with **KnowledgeBaseBot**, an automated diagnostic engine designed to resolve common deployment errors:
- **Architecture Validation**: Detects misconfigured x64 Python installations on Windows VMs where x86 Python is required for hooking compatibility [agent/agent.py:41-47]().
- **Port Connectivity**: Diagnoses network routing blocks preventing host-to-guest connection over port `8000` [agent/agent.py:189-196]().
- **IP Security Filtering**: Identifies API rejection issues caused by client IP mismatches in `MiniHTTPServer.handle()` [agent/agent.py:207-212]().

**Code Entity Association: Request Handling Logic**
```mermaid
graph LR
    subgraph "MiniHTTPServerLogic"
        H["MiniHTTPServer.handle(obj)"]
        R["MiniHTTPServer.routes"]
        V["client_ip_check"]
    end

    subgraph "RequestFlow"
        GET["MiniHTTPRequestHandler.do_GET()"]
        POST["MiniHTTPRequestHandler.do_POST()"]
        PARSE["MiniHTTPRequestHandler._parse_form_and_files()"]
    end

    GET --> H
    POST --> PARSE
    PARSE --> H
    H --> V
    H --> R
```
Sources: [agent/agent.py:41-47](), [agent/agent.py:113-168](), [agent/agent.py:189-196](), [agent/agent.py:207-212]()

---

# Page: Multi-Tenancy and Authentication

# Multi-Tenancy and Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conf/default/cuckoo.conf.default](conf/default/cuckoo.conf.default)
- [docs/MULTITENANCY-SUPPORT.md](docs/MULTITENANCY-SUPPORT.md)
- [lib/cuckoo/common/tenancy.py](lib/cuckoo/common/tenancy.py)
- [lib/cuckoo/common/tenancy_optional.py](lib/cuckoo/common/tenancy_optional.py)
- [lib/cuckoo/core/data/tasking.py](lib/cuckoo/core/data/tasking.py)
- [modules/reporting/mongodb.py](modules/reporting/mongodb.py)
- [tests/tenancy_vectors.py](tests/tenancy_vectors.py)
- [tests/test_migration_tenant_visibility.py](tests/test_migration_tenant_visibility.py)
- [tests/test_mongo_backfill.py](tests/test_mongo_backfill.py)
- [tests/test_mongo_stamp.py](tests/test_mongo_stamp.py)
- [tests/test_task_visibility.py](tests/test_task_visibility.py)
- [tests/test_tenancy.py](tests/test_tenancy.py)
- [tests/test_tenancy_optional_failclosed.py](tests/test_tenancy_optional_failclosed.py)
- [utils/db_migration/mongo_backfill_tenant.py](utils/db_migration/mongo_backfill_tenant.py)
- [utils/db_migration/versions/3_add_tenant_visibility.py](utils/db_migration/versions/3_add_tenant_visibility.py)
- [web/apiv2/test_hash_isolation.py](web/apiv2/test_hash_isolation.py)
- [web/apiv2/throttling.py](web/apiv2/throttling.py)
- [web/users/admin.py](web/users/admin.py)
- [web/users/migrations/0001_initial.py](web/users/migrations/0001_initial.py)
- [web/users/models.py](web/users/models.py)
- [web/users/tenancy.py](web/users/tenancy.py)
- [web/users/test_admin.py](web/users/test_admin.py)
- [web/users/test_tenancy.py](web/users/test_tenancy.py)
- [web/users/test_tenancy_failclosed.py](web/users/test_tenancy_failclosed.py)
- [web/web/allauth_adapters.py](web/web/allauth_adapters.py)
- [web/web/tenancy_optional.py](web/web/tenancy_optional.py)

</details>



## Purpose and Scope
This document details the multi-tenancy architecture, visibility controls, OIDC authentication integration, and hybrid database reconciliation mechanisms within CAPEv2. It covers tenant isolation semantics, core security predicates, advisory locking for cross-store synchronization between PostgreSQL and MongoDB, and fail-closed guardrails.

Sources: [lib/cuckoo/common/tenancy.py:1-6](), [docs/MULTITENANCY-SUPPORT.md:1-9]()

---

## 1. Visibility Levels and Scoping

CAPEv2 enforces strict isolation between organizational units (tenants) and individual users through three primary visibility tiers implemented across PostgreSQL task records and MongoDB analysis documents.

| Visibility Level | Description | Code Constant / Representation |
| :--- | :--- | :--- |
| `public` | Accessible to all system users (or all users within a `shared` deployment mode). | `lib.cuckoo.common.tenancy.PUBLIC` [lib/cuckoo/common/tenancy.py:13-13]() |
| `tenant` | Accessible to authenticated members belonging to the same `tenant_id`. | `lib.cuckoo.common.tenancy.TENANT` [lib/cuckoo/common/tenancy.py:13-13]() |
| `private` | Restricted exclusively to the task owner (`user_id`) and break-glass system administrators. | `lib.cuckoo.common.tenancy.PRIVATE` [lib/cuckoo/common/tenancy.py:13-13]() |

### Predicate Enforcement Engine
Core isolation logic resides in a framework-agnostic predicate module (`lib/cuckoo/common/tenancy.py`), allowing the Django web layer, REST API (`apiv2`), and background processing workers to evaluate identical security policies without importing Django or SQLAlchemy models into core components.

*   **`can_read(v: Viewer, j: Job)`**: Determines whether a `Viewer` principal is authorized to read a `Job`. Private jobs require direct ownership or break-glass admin privileges [lib/cuckoo/common/tenancy.py:44-53]().
*   **`can_toggle(v: Viewer, j: Job)`**: Authorizes reversible mutations such as task rescheduling or reprocessing [lib/cuckoo/common/tenancy.py:56-64]().
*   **`can_delete(v: Viewer, j: Job)`**: Enforces stricter constraints than toggling; `public` tasks are treated as shared instance resources and can only be deleted by their original submitter or a box administrator [lib/cuckoo/common/tenancy.py:67-79]().
*   **`can_set_visibility(v: Viewer, j: Job, new_visibility)`**: Authorizes visibility state transitions, explicitly blocking tenant administrators from downgrading `public` tasks to `tenant` or `private` as an escalation bypass vector [lib/cuckoo/common/tenancy.py:82-97]().

Sources: [lib/cuckoo/common/tenancy.py:1-117](), [web/users/tenancy.py:73-108]()

---

## 2. Authentication and OIDC Integration

Authentication utilizes `django-allauth`, integrated with OpenID Connect (OIDC) extensions designed for enterprise identity providers.

### OIDC Resilience and Caching
To prevent transient Identity Provider (IdP) outages from generating HTTP 500 errors during login flows, CAPEv2 provides thread-safe OIDC discovery and JWKS caching with automatic stale-on-error fallback behavior.
*   **`_cached_fetch(cache_key, url, ttl, validate)`**: Fetches remote JSON configurations with process-wide TTL caching, bounded connect (5s) and read (10s) timeouts, and fallback to cached entries upon connection failure [web/web/allauth_adapters.py:44-84]().
*   **`CachedOpenIDConnectOAuth2Adapter`**: Overrides default allauth behavior to route discovery documents and JWKS endpoint queries through the resilient cache [web/web/allauth_adapters.py:121-173]().
*   **Tenant Reconciliation**: The `reconcile_tenant` function maps IdP group claims to CAPE `Tenant` database models, automatically promoting or demoting user group bindings during authentication sessions [web/users/test_tenancy.py:28-48]().

### API Key Management
API keys are handled via the `web/apikey` subsystem, storing cryptographic hashes in the Django database with granular access scopes enforced by request throttling mechanisms in `web/apiv2/throttling.py`.

Sources: [web/web/allauth_adapters.py:21-173](), [web/users/tenancy.py:9-62](), [web/users/test_tenancy.py:28-48]()

---

## 3. Code Entity Mapping: Web to Predicate Space

The following diagram bridges natural language security concepts to their concrete code entities within the Django web adapter and core tenancy engine.

Title: "Tenancy Predicate Evaluation Architecture"
```mermaid
graph TD
    subgraph DjangoWebLayer ["web/users/tenancy.py"]
        HttpRequest["HttpRequest.user"] --> viewerFor["viewer_for(user)"]
        TaskModel["Task Model Instance"] --> jobFor["_job_for(task)"]
        viewerFor --> viewerObj["Viewer(user_id, tenant_id, is_local_admin)"]
        jobFor --> jobObj["Job(owner_id, tenant_id, visibility)"]
        viewerObj --> canView["can_view_task(user, task)"]
        jobObj --> canView
    end

    subgraph CorePredicateSpace ["lib/cuckoo/common/tenancy.py"]
        canView --> canRead["can_read(Viewer, Job)"]
        canRead --> checkVis{"Job.visibility"}
        checkVis -- "PUBLIC" --> allow["Return True"]
        checkVis -- "TENANT" --> checkTenant["_same_tenant(Viewer, Job)"]
        checkVis -- "PRIVATE" --> checkOwner["_is_owner(Viewer, Job)"]
    end

    subgraph DatabaseSpace ["Database Backend"]
        PG[("PostgreSQL tasks Table")]
        Mongo[("MongoDB analysis Collection")]
    end

    viewerFor -.-> PG
    jobFor -.-> PG
    canRead -.-> Mongo
```
Sources: [web/users/tenancy.py:9-74](), [lib/cuckoo/common/tenancy.py:44-53]()

---

## 4. Visibility Reconciliation (PostgreSQL & MongoDB)

In CAPEv2's hybrid storage architecture, task metadata resides in relational PostgreSQL tables while detailed analysis reports reside in MongoDB collections. Synchronizing updates across both stores requires robust concurrency controls.

### Advisory Locking Architecture
When a task's visibility is modified via administrative interfaces, CAPEv2 utilizes **PostgreSQL Session-level Advisory Locks** to prevent race conditions and split-brain states between SQL and NoSQL stores [lib/cuckoo/core/data/tasking.py:65-91]().
*   **`_advisory_lock(lock_engine, key)`**: Acquires a session-level advisory lock using a dedicated `NullPool` connection (`pg_advisory_lock`), preventing pooled ORM session reuse from leaking locks prematurely [lib/cuckoo/core/data/tasking.py:65-91]().
*   **`task_visibility_lock(lock_engine, task_id)`**: A context manager that holds the per-task advisory lock throughout the duration of the state update and synchronization block [lib/cuckoo/core/data/tasking.py:116-132]().
*   **`_mongo_reporting_enabled`**: Checks whether MongoDB reporting is active to determine if visibility toggles must sync `info.visibility` in MongoDB [lib/cuckoo/core/data/tasking.py:49-58]().

### Central Mode Reconciliation
In distributed "Central Mode" deployments, worker nodes report analysis results back to a central control-plane RDS [modules/reporting/mongodb.py:73-96]().
*   **`_central_lock_engine()`**: Validates that `central_database_url` targets a writer primary node by querying `pg_is_in_recovery()` prior to taking advisory locks [modules/reporting/mongodb.py:110-138]().
*   **`stamp_tenant_info(info, task)`**: Embeds `tenant_id`, `user_id`, and `visibility` into the generated report document dictionary [modules/reporting/mongodb.py:30-46]().

Title: "Advisory Locking and Visibility Synchronization Sequence"
```mermaid
sequenceDiagram
    participant WebUI as "AdminWebUI"
    participant DB as "PostgreSQLDatabase"
    participant Lock as "pg_advisory_lock"
    participant Mongo as "MongoDBCollection"

    WebUI->>Lock: "_advisory_lock(lock_engine, task_id)"
    Lock-->>WebUI: "Session-level lock acquired"
    WebUI->>DB: "UPDATE tasks SET visibility = 'tenant' WHERE id = task_id"
    DB-->>WebUI: "Transaction committed successfully"
    WebUI->>Mongo: "mongo_update_one({'info.id': task_id}, {'$set': {'info.visibility': 'tenant'}})"
    Mongo-->>WebUI: "Document stamp updated"
    WebUI->>Lock: "_advisory_unlock(conn, task_id)"
    Lock-->>WebUI: "Connection closed and lock released"
```
Sources: [lib/cuckoo/core/data/tasking.py:65-132](), [modules/reporting/mongodb.py:30-138]()

---

## 5. Implementation Details and Fail-Closed Guardrails

### Fail-Closed Report Stamping
If a task cannot be resolved during report generation (due to orphan deletion, temporary database disconnections, or lookup misses), the system fails closed rather than exposing data [modules/reporting/mongodb.py:30-40]().
*   **`stamp_tenant_info`**: Assigns `visibility = "private"` and sets owner/tenant identifiers to `None` if the task reference is missing, ensuring the document matches no cross-tenant search queries [modules/reporting/mongodb.py:30-40]().
*   **`multitenancy_config`**: If `cuckoo.conf` contains an unreadable or malformed `[multitenancy]` section, the system logs an error and fails closed to `enabled = True`, `mode = "locked"`, preventing silent isolation failures [lib/cuckoo/common/tenancy.py:149-170]().

### Central ID Space Discrimination
In central control-plane topologies, worker-local database IDs are isolated from central orchestrator IDs. 
*   **`_is_central_rewritten_id(job_id)`**: Identifies whether a task identifier follows the central broker convention (`ui-*`) versus direct local submissions (`local-*`), ensuring tenancy resolution queries the correct database backend and prevents cross-tenant collisions [tests/test_mongo_stamp.py:49-57]().
*   **`mongo_backfill_tenant.py`**: A one-shot migration utility used when enabling multi-tenancy on pre-existing installations to stamp historical MongoDB reports and create the required `tenant_scope_idx` indexes [docs/MULTITENANCY-SUPPORT.md:10-34]().

Sources: [modules/reporting/mongodb.py:30-40](), [modules/reporting/mongodb.py:140-165](), [tests/test_mongo_stamp.py:49-57](), [docs/MULTITENANCY-SUPPORT.md:10-34]()

---

# Page: Interactive Desktop (Guacamole)

# Interactive Desktop (Guacamole)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/cuckoo/core/data/guac_session.py](lib/cuckoo/core/data/guac_session.py)
- [web/guac/consumers.py](web/guac/consumers.py)
- [web/guac/context_processors.py](web/guac/context_processors.py)
- [web/guac/routing.py](web/guac/routing.py)
- [web/guac/templates/guac/error.html](web/guac/templates/guac/error.html)
- [web/guac/templates/guac/index.html](web/guac/templates/guac/index.html)
- [web/guac/templates/guac/wait.html](web/guac/templates/guac/wait.html)
- [web/guac/test_guac_settings_parity.py](web/guac/test_guac_settings_parity.py)
- [web/guac/urls.py](web/guac/urls.py)
- [web/guac/views.py](web/guac/views.py)
- [web/static/css/guac-main.css](web/static/css/guac-main.css)
- [web/static/js/crypto-js.min.js](web/static/js/crypto-js.min.js)
- [web/static/js/guac-main.js](web/static/js/guac-main.js)
- [web/web/guac_settings.py](web/web/guac_settings.py)
- [web/web/guac_urls.py](web/web/guac_urls.py)
- [web/web/middleware/db_transaction.py](web/web/middleware/db_transaction.py)

</details>



CAPEv2 integrates **Apache Guacamole**, an open-source clientless remote desktop gateway, to provide real-time interactive analysis sessions. This allows analysts to interact with the guest VM (keyboard, mouse, and display) during the analysis window directly through the web browser without requiring local VNC/RDP clients [web/guac/views.py:88-92]().

## Purpose and Scope

This page documents the Guacamole-based interactive desktop subsystem in CAPEv2, covering HTTP session minting (`web/guac/views.py`), WebSocket consumers (`web/guac/consumers.py`), ASGI routing configuration (`web/web/asgi.py`, `web/web/guac_settings.py`), client-side handling (`web/static/js/guac-main.js`), and security enforcement.

Sources: [web/guac/views.py:88-92](), [web/guac/consumers.py:93-100](), [web/web/asgi.py:40-52](), [web/web/guac_settings.py:1-52](), [web/static/js/guac-main.js:24-37]()

## Architecture and Data Flow

The integration consists of three primary layers: the Django web frontend, the Guacamole WebSocket consumer (running in a separate ASGI process defined in `web/web/guac_settings.py`), and the `guacd` proxy daemon.

### Session Minting and Lifecycle
1. **Request**: The user navigates to the interactive view, which triggers `web/guac/views.py:index` [web/guac/views.py:86-87]().
2. **Validation**: The system verifies the task exists, the VM is running via `libvirt`, and the user has sufficient permissions (`can_manage_task`). In multi-tenancy mode, this ensures a read-only viewer cannot tunnel into a live VM [web/guac/views.py:98-102]().
3. **Token Creation**: A unique session token (UUID) is minted and stored in the database via session creation routines [lib/cuckoo/core/data/guac_session.py]().
4. **Cookie Issuance**: The token is set as a secure cookie (`guac_session`) to be consumed by the WebSocket handshake [web/guac/views.py:177-179]().
5. **Tunnel Establishment**: The browser initializes a `Guacamole.WebSocketTunnel` which connects to the `GuacamoleWebSocketConsumer` [web/static/js/guac-main.js:53-56]().

### Technical Data Flow Diagram

```mermaid
graph TD
    subgraph "Browser Space"
        JS["web/static/js/guac-main.js"]
        GClient["Guacamole.Client"]
    end

    subgraph "Web Server (Django/ASGI)"
        V["web/guac/views.py"]
        C["web/guac/consumers.py"]
        DB[("PostgreSQL / siteauth.sqlite")]
    end

    subgraph "Infrastructure"
        GUACD["guacd (Daemon)"]
        KVM["KVM/QEMU Guest"]
    end

    JS -- "1. GET /guac/{id}/{data}" --> V
    V -- "2. Mint Token (db.create_guac_session)" --> DB
    V -- "3. Set Cookie (guac_session)" --> JS
    JS -- "4. WS /guac/websocket-tunnel/" --> C
    C -- "5. Validate Token (db.get_guac_session)" --> DB
    C -- "6. Connect (TCP/4822)" --> GUACD
    GUACD -- "7. VNC (RFB)" --> KVM
    KVM -- "8. Framebuffer" --> GUACD
    GUACD -- "9. Guacamole Protocol" --> C
    C -- "10. WebSocket" --> GClient
```
Sources: [web/guac/views.py:166-180](), [web/guac/consumers.py:138-164](), [web/static/js/guac-main.js:51-56](), [lib/cuckoo/core/data/guac_session.py]()

## Key Components

### 1. Web Views (`web/guac/views.py`)
This module handles the HTTP entry points for the interactive session.
* **`index`**: The primary entry point. It derives the VM label and guest IP authoritatively from the task record to prevent SSRF or unauthorized VM tunneling. It ignores attacker-controlled data in the `session_data` path [web/guac/views.py:134-142]().
* **`guac_login_required`**: A specialized decorator that resolves user identity directly from the session store via `resolve_session_user`. This bypasses the need for the full `allauth` stack in the separate `guac-web` ASGI process [web/guac/views.py:34-58]().
* **VNC Console Support**: Exposes settings like `vnc_console_enabled` to templates via context processors [web/guac/context_processors.py:7-13]().

Sources: [web/guac/views.py:34-77](), [web/guac/views.py:134-142](), [web/guac/context_processors.py:7-13]()

### 2. WebSocket Consumer (`web/guac/consumers.py`)
The `GuacamoleWebSocketConsumer` class (an `AsyncWebsocketConsumer`) acts as the bridge between the browser and the `guacd` daemon [web/guac/consumers.py:93]().
* **`connect()`**: Validates the `guac_session` cookie against the database, determines the correct VNC port via `_get_vnc_port` using `libvirt`, and establishes a connection to `guacd` [web/guac/consumers.py:138-171]().
* **Central Mode Support**: If the task is running on a remote worker, it utilizes `libvirt-over-SSH` or the worker's IP to route VNC traffic correctly. The `libvirt_dsn_for_task` function determines the appropriate DSN for the hypervisor [web/guac/consumers.py:27-28]().
* **Timeout Management**: Uses `SessionTimeoutManager` to track user activity and close idle sessions automatically [web/guac/consumers.py:16-17]().

Sources: [web/guac/consumers.py:16-17](), [web/guac/consumers.py:27-28](), [web/guac/consumers.py:93](), [web/guac/consumers.py:138-171]()

### 3. Frontend Controller (`web/static/js/guac-main.js`)
Manages the client-side Guacamole state.
* **`GuacSession`**: Wraps the `Guacamole.Client`. It handles display scaling, mouse/keyboard event listeners, and clipboard synchronization [web/static/js/guac-main.js:24-37]().
* **Input Handling**: Implements special handling for paste shortcuts (e.g., Ctrl+V or Shift+Insert) to ensure text is correctly sent to the guest clipboard with appropriate delays [web/static/js/guac-main.js:11-16](), [web/static/js/guac-main.js:111-136]().
* **Scaling**: The `_setupScaling` function dynamically adjusts the remote display size to fit the `#container` element [web/static/js/guac-main.js:73-101]().

Sources: [web/static/js/guac-main.js:11-37](), [web/static/js/guac-main.js:73-101](), [web/static/js/guac-main.js:111-136]()

## Configuration and ASGI Setup

### ASGI Configuration (`web/web/asgi.py`)
The Guacamole integration uses a dedicated ASGI application configuration (`ProtocolTypeRouter`) to route HTTP traffic to Django views and WebSocket traffic through `AllowedHostsOriginValidator` and `GuacAuthMiddlewareStack` [web/web/asgi.py:40-52]().

Sources: [web/web/asgi.py:40-52]()

### Specialized Settings (`web/web/guac_settings.py`)
Guacamole runs in a separate process using `guac_settings.py` instead of the standard `settings.py`.
* **`WEB_AUTHENTICATION`**: Derived from `web.conf` to gate views [web/web/guac_settings.py:48]().
* **`AuthenticationMiddleware`**: Must sit after `SessionMiddleware` to correctly populate `request.user` for the `can_manage_task` checks [web/web/guac_settings.py:67-79]().
* **Shared Database**: It imports `DATABASES` from `local_settings.py` to ensure it shares the same auth/session store as the main web application [web/web/guac_settings.py:109-112]().

Sources: [web/web/guac_settings.py:38-112]()

## Code Entity Space Mapping

The following diagram maps high-level system operations to specific code entities within the Guacamole integration.

```mermaid
classDiagram
    class views {
        +index(request, task_id, session_data) : HttpResponse
        +guac_login_required(view_func) : Decorator
    }
    class GuacamoleWebSocketConsumer {
        +connect() : Coroutine
        +receive(text_data) : Coroutine
        +disconnect(code) : Coroutine
        -_get_vnc_port(vm_label, dsn) : int
        -_delete_guac_session() : Coroutine
    }
    class Database {
        +create_guac_session(token, task_id, vm_label) : None
        +get_guac_session(token) : dict
        +delete_guac_session(token) : None
        +view_task(task_id) : Task
        +view_machine_by_label(label) : Machine
    }
    class GuacSession {
        +constructor(element, config)
        +_setupKeyboard() : void
        +_setupMouse() : void
        +_setupClipboard() : void
        +connect() : void
        +disconnect() : void
    }
    class GuacamoleClient {
        +sendKeyEvent(down, keysym) : void
        +sendMouseState(state, relative) : void
        +setClipboard(text) : void
        +getDisplay() : Guacamole.Display
    }
    class GuacamoleWebSocketTunnel {
        +onerror : Function
    }
    class Config {
        +cuckoo.machinery : str
        +web.guacamole.enabled : bool
        +web.guacamole.vnc_console_enabled : bool
    }
    class libvirt {
        +open(dsn) : Connection
        +lookupByName(name) : Domain
    }

    views --> Database : "mints token"
    views --> Config : "reads web.guacamole.enabled"
    views --> libvirt : "checks hypervisor availability"

    GuacamoleWebSocketConsumer --> Database : "validates token (get_guac_session)"
    GuacamoleWebSocketConsumer --> Database : "deletes token (delete_guac_session)"
    GuacamoleWebSocketConsumer --> libvirt : "queries VNC port (_get_vnc_port)"
    GuacamoleWebSocketConsumer --> GuacamoleClient : "forwards input/output"

    GuacSession --> GuacamoleWebSocketTunnel : "establishes tunnel"
    GuacSession --> GuacamoleClient : "manages client state"
    GuacSession --> GuacamoleClient : "sends input (sendKeyEvent, sendMouseState, setClipboard)"
    GuacSession --> GuacamoleWebSocketTunnel : "handles errors (onerror)"
```
Sources: [web/guac/views.py:69](), [web/guac/consumers.py:14-15](), [web/guac/consumers.py:34](), [web/static/js/guac-main.js:24]()

## Recording and Playback

The integration supports session recording and management via toolbar templates (`web/guac/templates/guac/index.html`), allowing users to terminate sessions, take snapshots, change routing policies, and monitor real-time execution [web/guac/templates/guac/index.html:22-68](). The `web/guac/templates/guac/wait.html` template provides a waiting screen for VMs that are starting up, with options to view task status or cancel the startup [web/guac/templates/guac/wait.html:26-47]().

Sources: [web/guac/templates/guac/index.html:22-68](), [web/guac/templates/guac/wait.html:26-47]()

## Security Considerations

* **Tenant Isolation**: The system enforces `can_manage_task` checks during both the HTTP minting phase and the WebSocket connection phase. This ensures a leaked cookie cannot be used to tunnel into a VM belonging to another tenant [web/guac/views.py:98-101](), [web/guac/consumers.py:197-200]().
* **SSRF Protection**: Guest IPs and VM labels are derived from the database using the `task_id`, ignoring values provided in the URL `session_data` payload to prevent pointing the `guacd` tunnel at arbitrary internal hosts [web/guac/views.py:134-140]().
* **Token Lifecycle**: Session tokens are deleted from the database upon WebSocket disconnection or session termination via `_delete_guac_session` [web/guac/consumers.py:111-120]().
* **Authentication Parity**: `web/web/guac_settings.py` ensures that the Guacamole-specific ASGI process shares the same `SECRET_KEY` and session database as the main web application to maintain consistent authentication states [web/web/guac_settings.py:22-48](), [web/web/guac_settings.py:99-108]().

Sources: [web/guac/views.py:98-140](), [web/guac/consumers.py:111-120](), [web/web/guac_settings.py:22-108]()

---

# Page: Network Routing and the Rooter

# Network Routing and the Rooter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conf/default/auxiliary.conf.default](conf/default/auxiliary.conf.default)
- [conf/default/az.conf.default](conf/default/az.conf.default)
- [conf/default/mitmdump.conf.default](conf/default/mitmdump.conf.default)
- [conf/default/routing.conf.default](conf/default/routing.conf.default)
- [docs/book/src/_images/screenshots/create_kvm_snapshot.png](docs/book/src/_images/screenshots/create_kvm_snapshot.png)
- [docs/book/src/_images/screenshots/internal_external_snapshot.png](docs/book/src/_images/screenshots/internal_external_snapshot.png)
- [docs/book/src/installation/guest/saving.rst](docs/book/src/installation/guest/saving.rst)
- [docs/book/src/installation/host/cloud.rst](docs/book/src/installation/host/cloud.rst)
- [docs/book/src/installation/host/index.rst](docs/book/src/installation/host/index.rst)
- [docs/book/src/installation/host/routing.rst](docs/book/src/installation/host/routing.rst)
- [lib/cuckoo/core/analysis_manager.py](lib/cuckoo/core/analysis_manager.py)
- [lib/cuckoo/core/rooter.py](lib/cuckoo/core/rooter.py)
- [modules/auxiliary/Mitmdump.py](modules/auxiliary/Mitmdump.py)
- [tests/integration/__init__.py](tests/integration/__init__.py)
- [tests/integration/test_nexthop_netns.py](tests/integration/test_nexthop_netns.py)
- [tests/test_analysis_manager.py](tests/test_analysis_manager.py)
- [tests/test_nexthop_selection.py](tests/test_nexthop_selection.py)
- [tests/test_rooter_nexthop.py](tests/test_rooter_nexthop.py)
- [tests/test_route_network_nexthop.py](tests/test_route_network_nexthop.py)
- [utils/rooter.py](utils/rooter.py)

</details>



## Purpose and Scope
This document details CAPEv2's network routing architecture, centering on the privilege-separated `rooter` daemon implemented in `utils/rooter.py` and `lib/cuckoo/core/rooter.py`. It covers per-task routing primitives, nexthop gateway pools, fail-closed policies, policy-based routing tables via `iproute2` and `iptables`, and traffic interception via `mitmdump`.

Sources:
- [utils/rooter.py:1-183]()
- [lib/cuckoo/core/rooter.py:1-100]()

---

## The Rooter Daemon

The `rooter` is a privilege-separated background daemon implemented in `utils/rooter.py` [utils/rooter.py:1-183]() designed to execute privileged network operations on behalf of non-root CAPEv2 worker processes. Communication occurs over a local Unix domain socket defined by `cfg.cuckoo.rooter` [lib/cuckoo/core/rooter.py:62-66]().

### Key Responsibilities
*   **`iptables` and `iptables-legacy` Management**: Applies rules for NAT, packet filtering, and redirection. It uses `iptables-legacy` for `SSLproxy` TPROXY/NFQUEUE rules because modern `nftables` compatibility layers fail to propagate verdict marks correctly across mangle chain traversals [utils/rooter.py:138-141]().
*   **Policy-Based Routing**: Configures custom `ip rule` entries and `ip route` tables (`rt_table`) for isolated tasks and VPN/nexthop gateways [tests/test_rooter_nexthop.py:46-61]().
*   **Interface Supervision**: Validates network interfaces using `nic_up` checks and manages TAP/TUN device lifecycles via `utils/rooter.py` [utils/rooter.py:64-76]().

### Rooter Communication Flow (Code Entity Bridge)

```mermaid
sequenceDiagram
    participant AnalysisMgr as "AnalysisManager [lib/cuckoo/core/analysis_manager.py:109]"
    participant RooterLib as "rooter() [lib/cuckoo/core/rooter.py:62]"
    participant Socket as "UnixSocket [cfg.cuckoo.rooter]"
    participant RooterDaemon as "rooter() daemon [utils/rooter.py:53]"

    AnalysisMgr->>RooterLib: "rooter(command, *args, **kwargs)"
    RooterLib->>Socket: "send_socket_command()"
    Socket->>RooterDaemon: "Receive JSON command payload"
    RooterDaemon->>RooterDaemon: "Execute run(), run_iptables(), iproute2"
    RooterDaemon-->>Socket: "Return JSON response (stdout, stderr)"
    Socket-->>RooterLib: "Receive response dict"
    RooterLib-->>AnalysisMgr: "Return response or log warning"
```
Sources:
- [lib/cuckoo/core/rooter.py:62-66]()
- [utils/rooter.py:53-62]()
- [utils/rooter.py:138-141]()
- [lib/cuckoo/core/analysis_manager.py:109-156]()

---

## Per-Network Routing Options and Nexthop Pools

CAPEv2 supports multiple per-task routing profiles configured via `conf/routing.conf`. The `AnalysisManager` parses task options and delegates setup to helper managers and the rooter [lib/cuckoo/core/analysis_manager.py:109-156]().

| Routing Option | Description |
| :------------- | :---------- |
| `none`         | Default. No routing modifications applied; rooter invocation is skipped [docs/book/src/installation/host/routing.rst:63-69](). |
| `drop`         | Drops all outbound and inbound non-CAPE traffic, including internal subnet traffic [docs/book/src/installation/host/routing.rst:70-72](). |
| `internet`     | Full internet access through the host's dirty-line interface [docs/book/src/installation/host/routing.rst:73-75](). |
| `inetsim`      | Redirects traffic to a local `inetsim` simulation server instance [docs/book/src/installation/host/routing.rst:76-79](). |
| `tor`          | Tunnels guest traffic through local Tor proxy endpoints [docs/book/src/installation/host/routing.rst:80-81](). |
| `tun`          | Routes traffic through an arbitrary user-defined `tun` interface [docs/book/src/installation/host/routing.rst:82-83](). |
| `vpn`          | Routes all traffic through one of perhaps multiple pre-defined VPN endpoints [docs/book/src/installation/host/routing.rst:84-86](). |
| `socks5`       | Routes all traffic through one of perhaps multiple pre-defined SOCKS5 endpoints [docs/book/src/installation/host/routing.rst:87-89](). |
| `nexthop`      | Advanced gateway pool routing with custom tables and fail-closed policies [lib/cuckoo/core/analysis_manager.py:57-59](). |

Sources:
- [docs/book/src/installation/host/routing.rst:63-89]()
- [lib/cuckoo/core/analysis_manager.py:109-156]()
- [lib/cuckoo/core/analysis_manager.py:57-59]()

### Gateway Selection Logic (`_select_gateway`)

The `nexthop` feature allows tasks to be distributed across a pool of gateway profiles defined in `conf/routing.conf` under `[gwX]` sections. The function `_select_gateway()` in `lib/cuckoo/core/rooter.py` handles policy resolution [lib/cuckoo/core/rooter.py:78-100]().

*   **Explicit ID**: Direct selection of a gateway by name (e.g., `gw1`). If the gateway interface is down (`_gw_live()` returns `False`), the selection fails closed (`None`) [lib/cuckoo/core/rooter.py:78-86]().
*   **Random**: Selects uniformly at random from the subset of currently live gateways [lib/cuckoo/core/rooter.py:90-91]().
*   **Round-Robin**: Increments a process-global cursor (`_gw_cursor`) under thread synchronization (`_gw_lock`) to cycle through live gateways [lib/cuckoo/core/rooter.py:96-100]().
*   **Fail-Closed Fallback**: If no live gateways exist or an unknown selector is provided, `_select_gateway()` returns `None`, causing the task to fail closed [lib/cuckoo/core/rooter.py:82-95]().

### Gateway Selection Code Entity Mapping

```mermaid
graph TD
    subgraph "lib.cuckoo.core.rooter.py"
        A["_select_gateway(route)"] --> B{"route in gateways?"}
        B -- "Yes" --> C["p = gateways[route]"]
        C --> D{"_gw_live(p)?"}
        D -- "Yes" --> E["Return Profile p"]
        D -- "No" --> F["Return None (Fail Closed)"]
        B -- "No" --> G["live = [g for g in gateways if _gw_live(g)]"]
        G --> H{"route == 'random'?"}
        H -- "Yes" --> I["random.choice(live)"]
        H -- "No" --> J{"route == 'roundrobin'?"}
        J -- "Yes" --> K["Acquire _gw_lock, advance _gw_cursor"]
        J -- "No" --> F
    end
```
Sources:
- [lib/cuckoo/core/rooter.py:20-22]()
- [lib/cuckoo/core/rooter.py:69-100]()

---

## Fail-Closed Policies and Startup Initialization

To prevent unmonitored or leak-prone network traffic during analysis, CAPEv2 enforces strict startup checks and fail-closed policies.

### Startup Orchestration
During engine startup (`cuckoo.py` -> `lib.cuckoo.core.startup.load_nexthop_profiles`), profiles are validated against reserved system routing tables (`main`, `local`, `default`, etc.) to prevent host network corruption [tests/test_rooter_nexthop.py:63-73]().

The rooter initialization sequence follows a strict order:
1.  `nexthop_teardown`: Flushes existing per-task bands [tests/test_rooter_nexthop.py:136-142]().
2.  `nexthop_init`: Re-creates gateway routing tables with a local blackhole default route (`ip route replace blackhole default table <rt_table>`) [tests/test_rooter_nexthop.py:46-61]().
3.  `nexthop_fail_closed_enable`: Arms the firewall blackhole rule (`CAPE_REJECTED_SEGMENTS`) [tests/test_rooter_nexthop.py:143-144]().

Sources:
- [tests/test_rooter_nexthop.py:46-144]()
- [tests/test_rooter_nexthop.py:63-73]()

---

## Policy-Based Routing and `iptables` Manipulation

The rooter daemon performs network control via helper execution wrappers in `utils/rooter.py` [utils/rooter.py:53-148]().

### Wrapper Functions
*   **`run_iptables(*args, **kwargs)`**: Invokes `iptables` with standard `CAPE-rooter` comments for rule tracing [utils/rooter.py:126-136]().
*   **`run_iptables_legacy(*args)`**: Invokes `/usr/sbin/iptables-legacy` for mangling rules [utils/rooter.py:141-148]().

### Policy Routing Flow
Policy routing uses `ip rule` to map a guest's source IP to a custom routing table (`rt_table`), while keeping intra-subnet communication intact via high-priority exception rules [tests/test_rooter_nexthop.py:79-135]().

```mermaid
graph TD
    subgraph "Host Kernel Routing Stack [utils/rooter.py]"
        A["Guest Packet Arrives (Source IP: VM_IP)"] --> B["ip rule lookup (Priority Order)"]
        B -- "Priority 9999: from VM_NET to VM_NET" --> C["Lookup main table (Intra-subnet allowed)"]
        B -- "Priority 10042: from VM_IP" --> D["Lookup custom rt_table (e.g. 201)"]
        D --> E["ip route default via gateway or onlink"]
        E --> F["Egress via Gateway Interface"]
        B -- "No Match" --> G["Blackhole / CAPE_REJECTED_SEGMENTS"]
    end
```
Sources:
- [utils/rooter.py:126-148]()
- [tests/test_rooter_nexthop.py:79-135]()

---

## `mitmdump` Interception

CAPEv2 integrates with `mitmdump` (from `mitmproxy`) via the `Mitmdump` auxiliary module (`modules/auxiliary/Mitmdump.py`) to perform transparent HTTPS interception and TLS decryption [conf/default/auxiliary.conf.default:71-75](). When enabled, the rooter installs `PREROUTING` NAT rules in `iptables` to redirect guest traffic targeting HTTP/HTTPS ports to the local `mitmdump` proxy instance running on the host [modules/auxiliary/Mitmdump.py:173-177]().

The `Mitmdump` auxiliary module can also launch `mitmdump` within a dedicated network namespace (`netns`) for enhanced isolation. This requires `sudo` privileges for `ip netns exec` and `sudo -u cape` to drop privileges back to the `cape` user within the namespace [modules/auxiliary/Mitmdump.py:185-187](). A wrapper script `mitmdump_wrapper.sh` is used to capture the `mitmdump` PID for graceful shutdown [modules/auxiliary/Mitmdump.py:10-14]().

Sources:
- [conf/default/auxiliary.conf.default:71-75]()
- [modules/auxiliary/Mitmdump.py:1-227]()
- [modules/auxiliary/Mitmdump.py:10-14]()
- [modules/auxiliary/Mitmdump.py:173-177]()
- [modules/auxiliary/Mitmdump.py:185-187]()

---

# Page: Testing and CI

# Testing and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.actrc](.actrc)
- [.github/actions/python-setup/action.yml](.github/actions/python-setup/action.yml)
- [.github/workflows/export-requirements.yml](.github/workflows/export-requirements.yml)
- [.github/workflows/pip-audit.yml](.github/workflows/pip-audit.yml)
- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [.github/workflows/yara-audit.yml](.github/workflows/yara-audit.yml)
- [docs/book/src/development/code_style.rst](docs/book/src/development/code_style.rst)
- [lib/cuckoo/common/files.py](lib/cuckoo/common/files.py)
- [tests/test_files.py](tests/test_files.py)
- [web/web/headers.py](web/web/headers.py)

</details>



This page provides a high-level overview of CAPEv2's testing strategy and continuous integration (CI) pipelines. A robust test suite and automated CI workflows maintain code quality, prevent regressions, and ensure the reliability of the malware analysis sandbox. CAPEv2 utilizes `pytest` as its testing framework and GitHub Actions for continuous integration [docs/book/src/development/code_style.rst:172-187] [.github/workflows/python-package.yml:13-64]().

For detailed information on the organization and structure of the test suite, fixtures, tenancy vectors, and sample-fetching helpers, refer to [Test Suite Organization](#12.1). For an in-depth look at the GitHub Actions workflows, shared composite setup actions, code style tooling, and YARA rule linters, see [Continuous Integration Workflows](#12.2).

## Test Suite Organization

CAPEv2 employs a comprehensive test suite to validate core backend logic (`lib/cuckoo/common/files.py`), file handlers (`tests/test_files.py`), database models, and web components. Tests are implemented via `pytest` and divided across multiple functional areas [.github/workflows/python-package.yml:48-60]().

Key test suites include:
- Core unit and integration tests under `tests/` covering configuration handling, database models, and file utilities [tests/test_files.py:30-167] [lib/cuckoo/common/files.py:1-202]().
- Django-based web and API suites under `web/` ensuring proper REST behavior and multi-tenancy vectors [.github/workflows/python-package.yml:56-58]().
- Specialized analyzer tests, including Linux sandbox components (`analyzer/linux/tests/`) [.github/workflows/python-package.yml:59-60]().

For a detailed breakdown of test fixtures, tenancy vectors, and analyzer tests, see [Test Suite Organization](#12.1).

### Test Suite Layout
```mermaid
graph TD
    Root["CAPEv2 Test Root"] --> Tests["tests/"]
    Root --> Web["web/"]
    Root --> Linux["analyzer/linux/tests/"]

    Tests --> Files["lib/cuckoo/common/files.py"]
    Tests --> TestFiles["tests/test_files.py"]

    Web --> WebSuite["web/ (Django Tests)"]
    Linux --> LinuxTest["analyzer/linux/tests/"]

    subgraph "Core and Utility Tests"
        TestFiles
        Files
    end

    subgraph "Web and API Tests"
        WebSuite
    end

    subgraph "Guest Analyzer Tests"
        LinuxTest
    end
```
Sources:
- [tests/test_files.py:30-166]()
- [.github/workflows/python-package.yml:48-60]()
- [lib/cuckoo/common/files.py:1-202]()

## Continuous Integration Workflows

CAPEv2 relies on GitHub Actions workflows to automate code validation, style enforcement, vulnerability auditing, and multi-version test execution on pushes and pull requests [.github/workflows/python-package.yml:1-94](). These checks enforce adherence to the coding style rules outlined in `docs/book/src/development/code_style.rst`.

Primary workflows comprise:
- `python-package.yml`: Executes the main `pytest` suites, web tests, Linux analyzer checks, `Ruff` formatting verification, and `mypy` type validation [.github/workflows/python-package.yml:13-64]().
- `pip-audit.yml`: Scheduled weekly workflow inspecting dependencies for known vulnerabilities via `pypa/gh-action-pip-audit` [.github/workflows/pip-audit.yml:1-21]().
- `yara-audit.yml`: Scheduled weekly workflow executing YARA compilation and rule checks [.github/workflows/yara-audit.yml:1-36]().
- `export-requirements.yml`: Automatically synchronizes `requirements.txt` when `pyproject.toml` or `poetry.lock` updates [.github/workflows/export-requirements.yml:1-46]().

A shared composite action [`.github/actions/python-setup/action.yml`](.github/actions/python-setup/action.yml) standardizes system package installation, Poetry setup, and environment caching [.github/actions/python-setup/action.yml:1-32]().

For a detailed explanation of each workflow, environment configurations, and rule linters, refer to [Continuous Integration Workflows](#12.2).

### GitHub Actions Workflow Overview
```mermaid
graph TD
    TriggerPush["Push or Pull Request"] --> WorkflowPkg[".github/workflows/python-package.yml"]
    TriggerPush --> WorkflowReq[".github/workflows/export-requirements.yml"]
    TriggerSched["Weekly Schedule"] --> WorkflowAudit[".github/workflows/pip-audit.yml"]
    TriggerSched --> WorkflowYara[".github/workflows/yara-audit.yml"]

    WorkflowPkg --> CheckoutRepo["actions/checkout@v4 (main)"]
    WorkflowPkg --> CheckoutTestFiles["actions/checkout@v4 (CAPE-TestFiles)"]
    WorkflowPkg --> PythonSetupAction[".github/actions/python-setup/"]
    WorkflowPkg --> Setup7zz["Setup 7zz binary"]
    WorkflowPkg --> InstallPyattck["Install pyattck"]
    WorkflowPkg --> RunRuff["Run Ruff"]
    WorkflowPkg --> RunUnitTests["Run unit tests (pytest)"]
    WorkflowPkg --> RunWebUnitTests["Run web unit tests (pytest web/)"]
    WorkflowPkg --> RunLinuxAnalyzerTests["Run Linux analyzer unit tests"]
    WorkflowPkg --> RunMypy["Run mypy"]

    PythonSetupAction --> InstallAptDeps["Install apt dependencies"]
    PythonSetupAction --> InstallPoetry["Install poetry"]
    PythonSetupAction --> SetupPython["actions/setup-python@v5"]
    PythonSetupAction --> InstallRequirements["poetry install --no-interaction"]

    WorkflowAudit --> CheckoutAuditRepo["actions/checkout@v4"]
    WorkflowAudit --> PipAudit["pypa/gh-action-pip-audit@v1.0.8"]

    WorkflowYara --> CheckoutYaraRepo["actions/checkout@v4 (main)"]
    WorkflowYara --> CheckoutYaraTestFiles["actions/checkout@v4 (CAPE-TestFiles)"]
    WorkflowYara --> YaraPythonSetup[".github/actions/python-setup/"]
    WorkflowYara --> InstallYaraDeps["Install YARA dependencies"]
    WorkflowYara --> RunYaraTests["Run YARA unit tests"]

    WorkflowReq --> CheckoutReqRepo["actions/checkout@v4"]
    WorkflowReq --> InstallReqPoetry["Install poetry"]
    WorkflowReq --> SetupReqPython["actions/setup-python@v5"]
    WorkflowReq --> ExportRequirements["poetry export --format requirements.txt"]
    WorkflowReq --> CommitReqChanges["Commit changes if any"]

    subgraph "python-package.yml"
        CheckoutRepo
        CheckoutTestFiles
        PythonSetupAction
        Setup7zz
        InstallPyattck
        RunRuff
        RunUnitTests
        RunWebUnitTests
        RunLinuxAnalyzerTests
        RunMypy
    end

    subgraph "Python Setup Action"
        InstallAptDeps
        InstallPoetry
        SetupPython
        InstallRequirements
    end

    subgraph "pip-audit.yml"
        CheckoutAuditRepo
        PipAudit
    end

    subgraph "yara-audit.yml"
        CheckoutYaraRepo
        CheckoutYaraTestFiles
        YaraPythonSetup
        InstallYaraDeps
        RunYaraTests
    end

    subgraph "export-requirements.yml"
        CheckoutReqRepo
        InstallReqPoetry
        SetupReqPython
        ExportRequirements
        CommitReqChanges
    end
```
Sources:
- [.github/workflows/python-package.yml:13-64]()
- [.github/actions/python-setup/action.yml:1-32]()
- [.github/workflows/pip-audit.yml:1-21]()
- [.github/workflows/yara-audit.yml:1-36]()
- [.github/workflows/export-requirements.yml:1-46]()

---

# Page: Test Suite Organization

# Test Suite Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analyzer/windows/modules/packages/lnk.py](analyzer/windows/modules/packages/lnk.py)
- [analyzer/windows/tests/lib/api/test_process.py](analyzer/windows/tests/lib/api/test_process.py)
- [analyzer/windows/tests/test_analysis_packages.py](analyzer/windows/tests/test_analysis_packages.py)
- [analyzer/windows/tests/test_analyzer.py](analyzer/windows/tests/test_analyzer.py)
- [analyzer/windows/tests/test_analyzer_files.py](analyzer/windows/tests/test_analyzer_files.py)
- [analyzer/windows/tests/test_analyzer_process_list.py](analyzer/windows/tests/test_analyzer_process_list.py)
- [analyzer/windows/tests/test_data/test_email.eml](analyzer/windows/tests/test_data/test_email.eml)
- [analyzer/windows/tests/test_data/test_python_file1.py](analyzer/windows/tests/test_data/test_python_file1.py)
- [analyzer/windows/tests/test_data/test_python_file2.data](analyzer/windows/tests/test_data/test_python_file2.data)
- [extra/optional_dependencies.txt](extra/optional_dependencies.txt)
- [lib/cuckoo/common/objects.py](lib/cuckoo/common/objects.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/email_test.py](tests/email_test.py)
- [tests/grab_samples.py](tests/grab_samples.py)
- [tests/tcr_misc.py](tests/tcr_misc.py)
- [tests/test_behavior.py](tests/test_behavior.py)
- [tests/test_compressor.py](tests/test_compressor.py)
- [tests/test_demux.py](tests/test_demux.py)
- [tests/test_icon.py](tests/test_icon.py)
- [tests/test_netlog.py](tests/test_netlog.py)
- [tests/test_objects.py](tests/test_objects.py)
- [tests/test_quarantine.py](tests/test_quarantine.py)
- [tests/test_utils.py](tests/test_utils.py)
- [tests/test_utils_pretty_print_funcs.py](tests/test_utils_pretty_print_funcs.py)
- [tests/test_yara.py](tests/test_yara.py)
- [tests/web/test_apiv2.py](tests/web/test_apiv2.py)
- [tests/web/test_submission_views.py](tests/web/test_submission_views.py)

</details>



This page details the organization and structure of the CAPEv2 test suite, covering the pytest layout, common fixtures, unit versus integration testing methodologies, sample-fetching utilities, test vectors for tenancy and visibility, and analyzer-side tests.

## Pytest Layout and Fixtures

The CAPEv2 test suite primarily uses `pytest` for its testing framework. Tests are organized into various directories, with `tests/` being the root for host-side tests and `analyzer/*/tests/` for guest-side tests.

The `tests/conftest.py` file [tests/conftest.py:1-109]() and specific test files like `tests/test_objects.py` [tests/test_objects.py:1-400]() define fixtures that provide common setup and teardown routines for tests. These fixtures ensure a consistent testing environment and reduce boilerplate code.

### Key Fixtures and Storage Layouts

*   **`db` fixture**: This fixture [tests/conftest.py:15-24]() initializes and resets the PostgreSQL/SQLite database for each test that requires it. It calls `reset_database_FOR_TESTING_ONLY()` [tests/conftest.py:16]() before and after tests to ensure a clean state. The database is initialized with `sqlite://` for in-memory testing, making tests fast and isolated.
*   **`tmp_cuckoo_root` fixture**: This fixture [tests/conftest.py:27-31]() temporarily sets `CUCKOO_ROOT` to a temporary directory using `monkeypatch`. This isolates test-related files from the actual CAPEv2 installation.
*   **`custom_conf_path` fixture**: This fixture [tests/conftest.py:33-41]() creates a temporary custom configuration directory and sets `CUSTOM_CONF_DIR` to it. It also disables root configurations via the `CAPE_DISABLE_ROOT_CONFIGS` environment variable and refreshes `ConfigMeta` to load the custom configuration.
*   **Binary Fixtures (`temp_pe32`, `temp_pe64`, `temp_pe_aarch64`, `temp_elf32`, `temp_elf64`, `temp_macho_arm64`)**: These fixtures [tests/conftest.py:44-109]() create temporary files with specific PE, ELF, or Mach-O headers for testing file type detection and parsing logic. For example, `temp_pe32` [tests/conftest.py:44-52]() writes a file identified as a PE32 executable.
*   **`dict_cfg` fixture**: This fixture [tests/test_objects.py:20-23]() provides an instance of `lib.cuckoo.common.dictionary.Dictionary` for testing its behavior.
*   **`empty_file` fixture**: This fixture [tests/test_objects.py:43-49]() creates a temporary empty file and returns a `File` object initialized with its path, ensuring cleanup after the test.

### Test File Naming Conventions

*   Test files follow the `test_*.py` naming convention, which `pytest` automatically discovers.
*   Examples include `tests/test_objects.py` [tests/test_objects.py:1-400](), `tests/test_yara.py` [tests/test_yara.py:1-91](), and `tests/test_quarantine.py` [tests/test_quarantine.py:1-197]().

### Diagram: Pytest Fixture Flow (Natural Language to Code Entities)

```mermaid
graph TD
    PytestRun["PytestRun"] --> Conftest["tests/conftest.py"]
    Conftest --> CheckDb{"RequiresDbFixture?"}
    CheckDb -- "Yes" --> DbFixture["db(): reset_database_FOR_TESTING_ONLY()"]
    DbFixture --> InitDb["init_database(dsn=sqlite://)"]
    InitDb --> YieldDb["yield Database()"]
    YieldDb --> CheckRoot{"RequiresTmpCuckooRoot?"}
    CheckRoot -- "Yes" --> RootFixture["tmp_cuckoo_root(): monkeypatch CUCKOO_ROOT"]
    RootFixture --> CheckConf{"RequiresCustomConfPath?"}
    CheckConf -- "Yes" --> ConfFixture["custom_conf_path(): create custom/conf, refresh ConfigMeta"]
    ConfFixture --> CheckBin{"RequiresBinaryFixture?"}
    CheckBin -- "Yes" --> BinFixture["temp_pe32()/temp_elf64()/etc.: write temp file with specific header"]
    BinFixture --> ExecTest["Execute TestFunction"]
    ExecTest --> TestComplete["TestCompletion"]
    TestComplete --> TeardownDb["db teardown: reset_database_FOR_TESTING_ONLY()"]
    TeardownDb --> TeardownBin["Binary fixture teardown: os.unlink()"]
```
Sources:
- [tests/conftest.py:1-109]()
- [tests/test_objects.py:20-23]()
- [tests/test_objects.py:43-49]()

## Unit vs. Integration Tests

The CAPEv2 test suite employs both unit and integration tests to ensure the correctness and reliability of the codebase.

*   **Unit Tests**: These tests focus on individual components or functions in isolation, mocking external dependencies.
    *   **Example**: `TestDictionary` in `tests/test_objects.py` [tests/test_objects.py:25-41]() tests the `Dictionary` class methods. `TestEmptyFile` [tests/test_objects.py:51-101]() tests hash and type calculations for empty files using the `File` object [lib/cuckoo/common/objects.py:166]().
    *   `TestModule` in `analyzer/windows/tests/test_analyzer.py` [analyzer/windows/tests/test_analyzer.py:18-68]() tests utility functions like `pid_from_service_name` and `in_protected_path`.
    *   `TestParseProcessLog` in `tests/test_behavior.py` [tests/test_behavior.py:12-17]() tests the initialization of the `ParseProcessLog` class.
*   **Integration Tests**: These tests verify the interaction between multiple components or modules, often involving database interactions, file extraction pipelines, or API routing.
    *   **Example**: `test_filetype` in `tests/test_objects.py` [tests/test_objects.py:102-108]() tests the `File.get_type()` method [lib/cuckoo/common/objects.py:209]() against actual malware samples.
    *   `test_get_yaras` in `tests/test_yara.py` [tests/test_yara.py:70-83]() tests the `File.get_yara()` method [lib/cuckoo/common/objects.py:175]() after initializing YARA rules.
    *   `TestDemux` in `tests/test_demux.py` [tests/test_demux.py:26-151]() tests the `demux_sample` function [lib/cuckoo/common/demux.py]() involving file operations and archive extraction.
    *   `ReprocessTask` in `tests/web/test_apiv2.py` [tests/web/test_apiv2.py:48-106]() validates API endpoints against various task states and configuration flags.

Sources:
- [tests/test_objects.py:25-108]()
- [lib/cuckoo/common/objects.py:166]()
- [lib/cuckoo/common/objects.py:209]()
- [lib/cuckoo/common/objects.py:175]()
- [tests/test_yara.py:70-83]()
- [tests/test_demux.py:26-151]()
- [lib/cuckoo/common/demux.py]()
- [tests/web/test_apiv2.py:48-106]()
- [analyzer/windows/tests/test_analyzer.py:18-68]()
- [tests/test_behavior.py:12-17]()

## Sample-Fetching Helpers

Testing with real-world malware samples is crucial for a sandbox. CAPEv2 provides utilities to manage and fetch these samples for testing purposes.

*   **`grab_samples.py`**: This script downloads samples from external sources to populate local test data.
*   **`tcr_misc.py`**: This module contains helper functions, including `get_sample`, used by tests to retrieve specific samples by hash.
    *   The `grab_sample` fixture in `tests/test_demux.py` [tests/test_demux.py:16-23]() demonstrates how `get_sample` is invoked to provision test objects for demultiplexing routines (`demux.demux_sample`) [tests/test_demux.py:33-84]().

### Diagram: Sample Fetching Process

```mermaid
graph TD
    TestFn["TestFunction"] --> CheckSample{"RequiresSample?"}
    CheckSample -- "Yes" --> GrabFixture["grab_sample fixture (tests/test_demux.py:16-23)"]
    GrabFixture --> GetSampleFn["tcr_misc.get_sample(hash, download_location)"]
    GetSampleFn --> CheckLocal{"SampleExistsLocally?"}
    CheckLocal -- "No" --> DownloadSample["Download sample from external repository (via tcr_misc.py)"]
    CheckLocal -- "Yes" --> CachedSample["Use cached local sample"]
    DownloadSample --> ReturnPath["Return file path"]
    CachedSample --> ReturnPath
    ReturnPath --> ExecAssertions["Execute test assertions"]
```
Sources:
- [tests/test_demux.py:16-23]()
- [tests/test_quarantine.py:18-27]()

## Tenancy Vectors

CAPEv2 supports multi-tenancy and different visibility levels for analysis results. Testing these features requires specific test vectors to ensure proper isolation and access control.

*   **`tests/web/test_apiv2.py`**: This file contains API tests covering task submission and machine allocation. The `TestReservedMachineSubmission` class [tests/web/test_apiv2.py:109-183]() exercises task submission against reserved vs. normal machines. The `list_machines` mock [tests/web/test_apiv2.py:114-118]() filters machines based on the `include_reserved` flag, simulating tenant-specific access rules.

Sources:
- [tests/web/test_apiv2.py:109-183]()

## Analyzer Tests

The `analyzer/` directory contains tests specifically for the guest-side analyzer components, verifying the behavior of the monitoring agent and analysis packages running within guest virtual machines.

*   **`analyzer/windows/tests/test_analyzer.py`**: Contains tests for the core `Analyzer` class and related utilities on Windows guests.
    *   `TestModule` [analyzer/windows/tests/test_analyzer.py:18-68]() covers functions like `pid_from_service_name`, `get_explorer_pid`, `pids_from_image_names`, and `in_protected_path`.
    *   `TestAnalyzerInternals` [analyzer/windows/tests/test_analyzer.py:70-81]() tests initialization and preparation phases of the `Analyzer` class.
    *   `TestAnalyzerChoosePackage` [analyzer/windows/tests/test_analyzer.py:83-170]() verifies that `Analyzer.choose_package()` correctly identifies and loads the appropriate analysis package class.
*   **`analyzer/windows/tests/test_analysis_packages.py`**: Tests analysis packages.
    *   `class_from_analysis_package` [analyzer/windows/tests/test_analysis_packages.py:11-20]() is a helper method that dynamically imports and retrieves `Package` subclasses.
    *   `test_has_summary_description` [analyzer/windows/tests/test_analysis_packages.py:21-38]() ensures all analysis packages define valid `summary` and `description` attributes.
*   **`analyzer/windows/tests/lib/api/test_process.py`**: Tests the `Process` API for Windows.
    *   `test_unknown_image_name` [analyzer/windows/tests/lib/api/test_process.py:11-13]() and `test_known_image_name` [analyzer/windows/tests/lib/api/test_process.py:15-21]() verify string representations of `Process` objects.
    *   `test_execute_expands_env_vars_in_execution_directory` [analyzer/windows/tests/lib/api/test_process.py:31-45]() ensures environment variables in execution directories are correctly expanded.

### Diagram: Analyzer-Side Test Structure (Code Entity Space)

```mermaid
graph TD
    GuestAnalyzerTestRoot["GuestAnalyzerTestRoot"] --> TestAnalyzerPy["analyzer/windows/tests/test_analyzer.py"]
    TestAnalyzerPy --> TestModule["TestModule"]
    TestModule --> PidFromService["pid_from_service_name()"]
    TestModule --> GetExplorerPid["get_explorer_pid()"]
    TestModule --> PidsFromImage["pids_from_image_names()"]
    TestModule --> InProtectedPath["in_protected_path()"]
    TestAnalyzerPy --> TestInternals["TestAnalyzerInternals"]
    TestInternals --> AnalyzerInit["Analyzer.__init__()"]
    TestInternals --> AnalyzerPrepare["Analyzer.prepare()"]
    TestAnalyzerPy --> TestChoosePkg["TestAnalyzerChoosePackage"]
    TestChoosePkg --> ChoosePkg["choose_package()"]

    GuestAnalyzerTestRoot --> TestAnalysisPackagesPy["analyzer/windows/tests/test_analysis_packages.py"]
    TestAnalysisPackagesPy --> TestAnalysisPackages["TestAnalysisPackages"]
    TestAnalysisPackages --> ClassFromPackage["class_from_analysis_package()"]
    TestAnalysisPackages --> TestSummaryDesc["test_has_summary_description()"]
    TestAnalysisPackages --> PackageSubclasses["Package subclasses: Shellcode, Access, Doc, LNK, etc."]

    GuestAnalyzerTestRoot --> TestProcessPy["analyzer/windows/tests/lib/api/test_process.py"]
    TestProcessPy --> ProcessTests["ProcessTests"]
    ProcessTests --> TestUnknownImage["test_unknown_image_name()"]
    ProcessTests --> TestKnownImage["test_known_image_name()"]
    ProcessTests --> TestSysInfo["test_process_fill_system_info()"]
    ProcessTests --> TestExecEnv["test_execute_expands_env_vars_in_execution_directory()"]
    ProcessTests --> TestExecFallback["test_execute_fallback_when_parent_spoofing_fails()"]
```
Sources:
- [analyzer/windows/tests/test_analyzer.py:18-170]()
- [analyzer/windows/tests/test_analysis_packages.py:11-313]()
- [analyzer/windows/tests/lib/api/test_process.py:11-78]()

---

# Page: Continuous Integration Workflows

# Continuous Integration Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.actrc](.actrc)
- [.github/actions/python-setup/action.yml](.github/actions/python-setup/action.yml)
- [.github/workflows/export-requirements.yml](.github/workflows/export-requirements.yml)
- [.github/workflows/pip-audit.yml](.github/workflows/pip-audit.yml)
- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [.github/workflows/yara-audit.yml](.github/workflows/yara-audit.yml)
- [.yara-ci.yml](.yara-ci.yml)
- [analyzer/windows/data/yara/Blister.yar](analyzer/windows/data/yara/Blister.yar)
- [analyzer/windows/data/yara/EmotetPacker.yar](analyzer/windows/data/yara/EmotetPacker.yar)
- [analyzer/windows/data/yara/Formbook.yar](analyzer/windows/data/yara/Formbook.yar)
- [data/yara/CAPE/Blister.yar](data/yara/CAPE/Blister.yar)
- [data/yara/CAPE/Formbook.yar](data/yara/CAPE/Formbook.yar)
- [docs/book/src/development/code_style.rst](docs/book/src/development/code_style.rst)
- [lib/cuckoo/common/files.py](lib/cuckoo/common/files.py)
- [tests/test_files.py](tests/test_files.py)
- [web/web/headers.py](web/web/headers.py)

</details>



This page documents the Continuous Integration (CI) workflows implemented in CAPEv2 using GitHub Actions. It covers the purpose and implementation of `[.github/workflows/python-package.yml](), `[.github/workflows/pip-audit.yml](), `[.github/workflows/yara-audit.yml](), and `[.github/workflows/export-requirements.yml]() workflows, the shared `[.github/actions/python-setup/action.yml]() action, code style tooling and guidelines, and the `[.yara-ci.yml]() rule linter. These workflows ensure code quality, security, and maintainability across the project.

---

## Python Package Workflow (`python-package.yml`)

The `python-package.yml` workflow `[.github/workflows/python-package.yml:1-94]()` is triggered on `push` and `pull_request` events to the `master` and `staging` branches `[.github/workflows/python-package.yml:7-10]()`. Its primary role is to run unit tests, code style checks, and static type analysis for the Python codebase.

### Workflow Structure

The workflow consists of two main jobs: `test` and `format` `[.github/workflows/python-package.yml:12-13, 66-67]()`.

#### Test Job

The `test` job runs on `ubuntu-22.04` `[.github/workflows/python-package.yml:14]()` and uses Python 3.10 `[.github/workflows/python-package.yml:18]()`.

**Steps:**
1. **Check out repository code**: Fetches the CAPEv2 repository `[.github/workflows/python-package.yml:20-22]()`.
2. **Checkout test files repo**: Clones the `CAPESandbox/CAPE-TestFiles` repository into `tests/data/` to provide necessary test data `[.github/workflows/python-package.yml:25-30]()`.
3. **Python Setup**: Utilizes the shared `python-setup` action to install system dependencies, Poetry, and project requirements `[.github/actions/python-setup/action.yml:1-32]()`.
4. **Setup 7zz binary**: Downloads and makes executable the `7zz` binary, which is used for archive extraction `[.github/workflows/python-package.yml:36-40]()`.
5. **Install pyattck**: Installs `pyattck` and `maco` from a Git repository `[.github/workflows/python-package.yml:42-44]()`.
6. **Run Ruff**: Executes `ruff check . --output-format=github .` for code style and linting, outputting results in GitHub format `[.github/workflows/python-package.yml:46-47]()`.
7. **Run unit tests**: Runs `poetry run python -m pytest --import-mode=append` for general unit tests `[.github/workflows/python-package.yml:49]()`.
8. **Run web unit tests**: Specifically runs `poetry run python -m pytest web/ --import-mode=importlib` for Django web application tests, using `importlib` mode `[.github/workflows/python-package.yml:55-57]()`.
9. **Run Linux analyzer unit tests**: Executes `poetry --project . --directory "analyzer/linux" run python -m pytest -v` for the Linux analyzer's unit tests `[.github/workflows/python-package.yml:59-60]()`.
10. **Run mypy**: Performs static type checking using `poetry run mypy` `[.github/workflows/python-package.yml:63-64]()`.

#### Format Job

The `format` job runs only on the `master` branch `[.github/workflows/python-package.yml:72]()` and is responsible for automatically formatting the code.

**Steps:**
1. **Check out repository code**: Fetches the CAPEv2 repository `[.github/workflows/python-package.yml:76-77]()`.
2. **Set up python**: Uses the shared `python-setup` action `[.github/workflows/python-package.yml:79-81]()`.
3. **Commit changes if any**: If `git status --porcelain` shows uncommitted changes (indicating formatting was applied), it pulls, adds, commits with a standard message `style: Automatic code formatting`, and pushes the changes back to the repository `[.github/workflows/python-package.yml:84-94]()`. This step is skipped during local testing with `nektos/act` `[.github/workflows/python-package.yml:85]()`.

### Diagram: Python Package Workflow Code Entity Map
```mermaid
graph TD
    Trigger["Push/Pull Request (master/staging)"] --> Workflow[".github/workflows/python-package.yml"]

    subgraph TestJob ["Job: test"]
        Workflow --> CheckoutCode["actions/checkout@v4"]
        CheckoutCode --> CheckoutTestFiles["Checkout CAPE-TestFiles to tests/data/"]
        CheckoutTestFiles --> PythonSetup[".github/actions/python-setup"]
        PythonSetup --> Setup7zz["Download & Setup 7zz binary"]
        Setup7zz --> InstallPyattck["poetry run pip install pyattck maco"]
        InstallPyattck --> RunRuff["poetry run ruff check"]
        RunRuff --> RunUnitTests["pytest --import-mode=append"]
        RunUnitTests --> RunWebUnitTests["pytest web/ --import-mode=importlib"]
        RunWebUnitTests --> RunLinuxAnalyzerTests["analyzer/linux pytest"]
        RunLinuxAnalyzerTests --> RunMypy["poetry run mypy"]
    end

    subgraph FormatJob ["Job: format (master only)"]
        Workflow --> CheckoutFormat["actions/checkout@v4"]
        CheckoutFormat --> SetupPythonFormat[".github/actions/python-setup"]
        SetupPythonFormat --> CheckGitStatus{"git status --porcelain"}
        CheckGitStatus -- "Changes Found" --> CommitAndPush["git commit & push 'style: Automatic code formatting'"]
        CheckGitStatus -- "No Changes" --> NoAction["No Action"]
    end
```
Sources: [.github/workflows/python-package.yml:1-94](), [.github/actions/python-setup/action.yml:1-32]()

---

## Shared Python Setup Action (`.github/actions/python-setup/action.yml`)

This reusable GitHub Action `[.github/actions/python-setup/action.yml:1-32]()` encapsulates common Python environment setup steps, promoting consistency and reducing duplication across workflows.

**Inputs:**
* `python-version`: The Python version to set up `[.github/actions/python-setup/action.yml:6-7]()`.

**Steps:**
1. **Install dependencies**: For Linux runners, it installs system-level packages like `libxml2-dev`, `libxslt-dev`, `python3-dev`, `libgeoip-dev`, `ssdeep`, `libfuzzy-dev`, `innoextract`, `unrar`, and `upx` `[.github/actions/python-setup/action.yml:11-15]()`.
2. **Install poetry**: Installs Poetry and `poetry-plugin-export` using `pip` `[.github/actions/python-setup/action.yml:17-18]()`.
3. **Set up Python**: Uses `actions/setup-python@v5` to configure the specified Python version and caches Poetry dependencies `[.github/actions/python-setup/action.yml:23-27]()`.
4. **Install requirements**: Executes `poetry install --no-interaction` to install project dependencies defined in `pyproject.toml` and `poetry.lock` `[.github/actions/python-setup/action.yml:30-31]()`.

### Diagram: Shared Python Setup Action Entity Map
```mermaid
graph TD
    ActionEntry[".github/actions/python-setup/action.yml"] --> CheckVersion{"runner.os == Linux"}
    CheckVersion --> AptInstall["sudo apt-get install libxml2-dev libxslt-dev python3-dev libgeoip-dev ssdeep libfuzzy-dev innoextract unrar upx"]
    AptInstall --> PipInstallPoetry["PIP_BREAK_SYSTEM_PACKAGES=1 pip install poetry poetry-plugin-export"]
    PipInstallPoetry --> SetupPython["actions/setup-python@v5 (cache: poetry)"]
    SetupPython --> PoetryInstall["PIP_BREAK_SYSTEM_PACKAGES=1 poetry install --no-interaction"]
    PoetryInstall --> ActionComplete["Setup Complete"]
```
Sources: [.github/actions/python-setup/action.yml:1-32]()

---

## PIP Audit Workflow (`pip-audit.yml`)

The `pip-audit.yml` workflow `[.github/workflows/pip-audit.yml:1-21]()` is scheduled to run weekly (every Monday at 8 AM UTC) `[.github/workflows/pip-audit.yml:4-5]()`. Its purpose is to scan the project's Python dependencies for known vulnerabilities using `pip-audit`.

**Steps:**
1. **Check out repository code**: Fetches the CAPEv2 repository `[.github/workflows/pip-audit.yml:16-17]()`.
2. **Run pip-audit**: Uses the `pypa/gh-action-pip-audit@v1.0.8` action to audit `requirements.txt` for vulnerabilities `[.github/workflows/pip-audit.yml:19-21]()`.

Sources: [.github/workflows/pip-audit.yml:1-21]()

---

## YARA Audit Workflow (`yara-audit.yml`)

The `yara-audit.yml` workflow `[.github/workflows/yara-audit.yml:1-36]()` is also scheduled to run weekly (every Monday at 8 AM UTC) `[.github/workflows/yara-audit.yml:4-5]()`. This workflow focuses on testing the YARA rules within the project.

**Steps:**
1. **Check out repository code**: Fetches the CAPEv2 repository `[.github/workflows/yara-audit.yml:16-17]()`.
2. **Checkout test files repo**: Clones `CAPESandbox/CAPE-TestFiles` into `tests/data/` `[.github/workflows/yara-audit.yml:19-23]()`.
3. **Python Setup**: Uses the shared `python-setup` action `[.github/workflows/yara-audit.yml:25-27]()`.
4. **Install dependencies**: Installs YARA-related dependencies using `sudo bash ./installer/cape2.sh yara` and `poetry run ./extra/yara_installer.sh` `[.github/workflows/yara-audit.yml:29-32]()`.
5. **Run unit tests**: Executes `poetry run pytest tests/test_yara.py -s --import-mode=append` to specifically test YARA rules `[.github/workflows/yara-audit.yml:34-35]()`.

Sources: [.github/workflows/yara-audit.yml:1-36]()

---

## Export Requirements Workflow (`export-requirements.yml`)

The `export-requirements.yml` workflow `[.github/workflows/export-requirements.yml:1-46]()` is triggered when `pyproject.toml` or `poetry.lock` files are pushed to `master` or `staging` branches `[.github/workflows/export-requirements.yml:6-8]()`. Its purpose is to automatically update the `requirements.txt` file from the Poetry lock file.

**Steps:**
1. **Check out repository code**: Fetches the CAPEv2 repository `[.github/workflows/export-requirements.yml:21-22]()`.
2. **Install poetry**: Installs Poetry and `poetry-plugin-export` `[.github/workflows/export-requirements.yml:24-25]()`.
3. **Set up Python**: Configures the Python environment using `actions/setup-python@v5` `[.github/workflows/export-requirements.yml:27-32]()`.
4. **Export requirements.txt**: Runs `poetry export --format requirements.txt --output requirements.txt` to generate or update the `requirements.txt` file `[.github/workflows/export-requirements.yml:34-35]()`.
5. **Commit changes if any**: Similar to the `format` job in `python-package.yml`, it checks for changes in `requirements.txt` and commits/pushes them with a message `ci: Update requirements.txt` `[.github/workflows/export-requirements.yml:38-46]()`. This step is skipped during local testing `[.github/workflows/export-requirements.yml:39]()`.

Sources: [.github/workflows/export-requirements.yml:1-46]()

---

## Code Style Tooling

CAPEv2 enforces strict coding guidelines based on PEP 8 and PEP 257 [docs/book/src/development/code_style.rst:10-12](), managed through automated toolings such as Ruff and Mypy.

* **Code Style & Formatting Rules**: Source files require standard copyright headers [docs/book/src/development/code_style.rst:20-25](), 4-space tab indentation [docs/book/src/development/code_style.rst:29](), a maximum line length of 132 characters [docs/book/src/development/code_style.rst:36](), and string literal demarcation using double quotes (`"`) [docs/book/src/development/code_style.rst:86]().
* **Ruff**: The `python-package.yml` workflow executes `poetry run ruff check . --output-format=github .` `[.github/workflows/python-package.yml:46-47]()` to enforce adherence to code style guidelines and linting rules.
* **Mypy**: Static type checking is executed via `poetry run mypy` `[.github/workflows/python-package.yml:64]()`, validating type annotations defined across the core codebase according to `pyproject.toml` configurations.

Sources: [.github/workflows/python-package.yml:46-47](), [.github/workflows/python-package.yml:64](), [docs/book/src/development/code_style.rst:1-227]()

---

## YARA Rule Linter (`.yara-ci.yml`)

The `.yara-ci.yml` file `[.yara-ci.yml:1-13]()` acts as a configuration for a YARA rule linter used by custom scripts within the CI environment. It specifies which YARA files to include for linting and lists rules that should be ignored as false positives.

**Configuration:**
* `files.accept`: Defines patterns for YARA rule files to be processed, covering `data/yara/**.yar` and `analyzer/windows/data/yara/**.yar` `[.yara-ci.yml:2-5]()`.
* `false_positives.ignore`: Lists specific YARA rule names that should be ignored during linting due to intentional edge cases, benign overlaps, or known testing parameters. Examples include `CobaltStrikeBeacon`, `Emotet`, `NSIS`, `UPX`, `Syscall`, and `FormhookB` `[.yara-ci.yml:7-13]()`. The `FormhookB` rule itself is implemented in `[analyzer/windows/data/yara/Formbook.yar:16-30]()`.

This configuration maintains the validity and signal-to-noise ratio of YARA rules in the rule repository during automated tests.

Sources: [.yara-ci.yml:1-13](), [analyzer/windows/data/yara/Formbook.yar:16-30]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analyzer/windows/bin/PPLinject.exe](analyzer/windows/bin/PPLinject.exe)
- [analyzer/windows/bin/PPLinject64.exe](analyzer/windows/bin/PPLinject64.exe)
- [analyzer/windows/bin/loader.exe](analyzer/windows/bin/loader.exe)
- [analyzer/windows/bin/loader_x64.exe](analyzer/windows/bin/loader_x64.exe)
- [analyzer/windows/data/yara/Guloader.yar](analyzer/windows/data/yara/Guloader.yar)
- [analyzer/windows/data/yara/Pikabot.yar](analyzer/windows/data/yara/Pikabot.yar)
- [analyzer/windows/dll/capemon.dll](analyzer/windows/dll/capemon.dll)
- [analyzer/windows/dll/capemon_x64.dll](analyzer/windows/dll/capemon_x64.dll)
- [changelog.md](changelog.md)
- [data/yara/CAPE/DoppelPaymer.yar](data/yara/CAPE/DoppelPaymer.yar)
- [data/yara/CAPE/Guloader.yar](data/yara/CAPE/Guloader.yar)
- [data/yara/CAPE/Pafish.yar](data/yara/CAPE/Pafish.yar)
- [data/yara/CAPE/PikaBot.yar](data/yara/CAPE/PikaBot.yar)
- [lib/cuckoo/common/abstracts.py](lib/cuckoo/common/abstracts.py)
- [lib/cuckoo/common/cape_utils.py](lib/cuckoo/common/cape_utils.py)
- [lib/cuckoo/common/integrations/file_extra_info.py](lib/cuckoo/common/integrations/file_extra_info.py)
- [lib/cuckoo/common/load_extra_modules.py](lib/cuckoo/common/load_extra_modules.py)
- [lib/cuckoo/core/database.py](lib/cuckoo/core/database.py)
- [lib/cuckoo/core/guest.py](lib/cuckoo/core/guest.py)
- [lib/cuckoo/core/log.py](lib/cuckoo/core/log.py)
- [lib/cuckoo/core/machinery_manager.py](lib/cuckoo/core/machinery_manager.py)
- [lib/cuckoo/core/resultserver.py](lib/cuckoo/core/resultserver.py)
- [lib/cuckoo/core/scheduler.py](lib/cuckoo/core/scheduler.py)
- [lib/downloaders/__init__.py](lib/downloaders/__init__.py)
- [modules/processing/CAPE.py](modules/processing/CAPE.py)
- [tests/test_log.py](tests/test_log.py)
- [tests/test_resultserver_dedup.py](tests/test_resultserver_dedup.py)
- [web/templates/analysis/generic/_file_info.html](web/templates/analysis/generic/_file_info.html)

</details>



This wiki page provides definitions of codebase-specific terms, domain concepts, jargon, abbreviations, and architectural components utilized throughout the CAPEv2 codebase. It serves as a centralized reference for developers and analysts interacting with core internals, plugin systems, and database layers.

## Core Concepts & System Jargon

### Analysis Package
A Python module executed within the Guest VM that defines how a specific file type should be handled (e.g., how to launch an `.exe`, how to open a `.doc` in Word, or how to inject into a specific process).
*   **Implementation:** Inherits from the `Package` base class.
*   **Code Pointer:** [lib/cuckoo/common/abstracts.py:1-50]()

Sources: [lib/cuckoo/common/abstracts.py:1-50]()

### Auxiliary Module
Plugins that run on the Host or Guest in parallel with the analysis but are not part of the core analysis engine. Examples include network sniffers (`tcpdump`), human interaction simulators, or specific guest services.
*   **Implementation:** Defined by the `Auxiliary` base class.
*   **Code Pointer:** [lib/cuckoo/common/abstracts.py:84-107]()

Sources: [lib/cuckoo/common/abstracts.py:84-107]()

### Behavioral Monitoring (capemon)
The core Windows monitoring system. It consists of `capemon.dll` (32-bit) and `capemon_x64.dll` (64-bit), which are injected into malware processes to hook APIs and log system calls. 
*   **Artifacts:** `analyzer/windows/dll/capemon.dll` and `analyzer/windows/dll/capemon_x64.dll`.
*   **Code Pointer:** [analyzer/windows/dll/capemon.dll:1-16](), [analyzer/windows/dll/capemon_x64.dll:1-15]()

Sources: [changelog.md:108-110](), [analyzer/windows/dll/capemon.dll:1-16](), [analyzer/windows/dll/capemon_x64.dll:1-15]()

### CAPE Processing Module
A specific processing module that handles "CAPE-specific" artifacts, such as decrypted payloads, extracted configurations, and YARA-based family identification. It maps injection types (e.g., code `3` for Injected PE) to human-readable labels.
*   **Class:** `CAPE` in `modules/processing/CAPE.py`.
*   **Code Pointer:** [modules/processing/CAPE.py:86-128]()

Sources: [modules/processing/CAPE.py:86-128]()

### Demux (Demultiplexing)
The process of taking a submitted file (which might be an archive like `.zip` or `.7z`) and recursively extracting its contents to identify individual samples for analysis.
*   **Implementation:** Uses `sflock` integration via file information utilities.
*   **Code Pointer:** [lib/cuckoo/common/integrations/file_extra_info.py:50-54]()

Sources: [lib/cuckoo/common/integrations/file_extra_info.py:50-54]()

### Machinery
The abstraction layer used to interact with various virtualization backends. Backends include KVM, VirtualBox, Hyper-V, and cloud providers like Azure (`az.py`), AWS, or GCP.
*   **Base Class:** `Machinery` in `lib/cuckoo/common/abstracts.py`.
*   **Code Pointer:** [lib/cuckoo/common/abstracts.py:109-150]()

Sources: [lib/cuckoo/common/abstracts.py:109-150]()

### Static File Info
A recursive system that extracts metadata, strings, and capabilities (via CAPA/FLOSS) from files before or after dynamic analysis. It handles various formats including PE, Office, PDF, and .NET.
*   **Function:** `static_file_info` in `lib/cuckoo/common/integrations/file_extra_info.py`.
*   **Code Pointer:** [lib/cuckoo/common/integrations/file_extra_info.py:153-193]()

Sources: [lib/cuckoo/common/integrations/file_extra_info.py:153-193]()

---

## Technical Mapping: Natural Language to Code Entities

The following diagrams map high-level system concepts to their specific implementations and file locations within the CAPEv2 repository.

### Diagram 1: Task Lifecycle and Orchestration
This diagram bridges the conceptual "Task" to the code entities responsible for its execution.

```mermaid
graph TD
    subgraph Submission_Layer["Submission_Layer"]
        User["User/API"] -->|"POST /apiv2/tasks/create/file/"| WebSubmission["web/apiv2/views.py"]
        WebSubmission -->|"db.add_url/add_file()"| Database["lib/cuckoo/core/database.py:_Database"]
    end

    subgraph Orchestration_Layer["Orchestration_Layer"]
        Scheduler["lib/cuckoo/core/scheduler.py:Scheduler"] -->|"select(Task).where(TASK_PENDING)"| Database
        Scheduler -->|"AnalysisManager.start()"| AnalysisMgr["lib/cuckoo/core/analysis_manager.py"]
    end

    subgraph Virtualization_Layer["Virtualization_Layer"]
        AnalysisMgr -->|"machinery.start()"| Machinery["lib/cuckoo/common/abstracts.py:Machinery"]
        Machinery -->|"Libvirt/KVM/QEMU/Hyper-V"| VM["Guest_VM_Instance"]
    end
```
Sources: [lib/cuckoo/core/database.py:83-92](), [lib/cuckoo/common/abstracts.py:109-150](), [lib/cuckoo/core/scheduler.py:62-74]()

### Diagram 2: Behavioral Data Exfiltration
This diagram maps the flow of behavioral data from the monitored malware to the final report.

```mermaid
graph LR
    subgraph Guest_Space["Guest_Space"]
        Malware["Malware_Process"] -->|"API_Call_Hook"| Capemon["capemon.dll:Hook_Handlers"]
        Capemon -->|"BSON_Message"| Agent["lib/cuckoo/core/guest.py:GuestManager"]
    end

    subgraph Host_Space["Host_Space"]
        Agent -->|"ResultServer_Protocol"| ResultServer["lib/cuckoo/core/resultserver.py:HandlerContext"]
        ResultServer -->|"Raw_Logs"| RunProcessing["modules/processing/CAPE.py:CAPE"]
        CAPE_Mod["modules/processing/CAPE.py:CAPE"] -->|"mongo_update_one"| MongoDB["dev_utils/mongodb.py"]
    end
```
Sources: [modules/processing/CAPE.py:86-128](), [lib/cuckoo/core/guest.py:75-92](), [lib/cuckoo/core/resultserver.py:153-171](), [analyzer/windows/dll/capemon.dll:1-16]()

---

## Database Terms

| Term | Implementation | Description |
| :--- | :--- | :--- |
| **Main DB** | [lib/cuckoo/core/database.py:83-92]() | SQLAlchemy-based. Stores task metadata, machine status, and sample hashes via `_Database` class supporting `psycopg3`. |
| **Result DB** | `dev_utils/mongodb.py` | MongoDB. Stores the large JSON/BSON analysis reports and extracted payloads. |
| **Dist DB** | `lib/cuckoo/common/dist_db.py` | SQLAlchemy database used in distributed mode to manage worker nodes and distributed task state. |
| **Alembic** | [lib/cuckoo/core/database.py:74-81]() | Database migration tool (`AlembicVersion`) used to manage the schema version of the Main DB. |

Sources: [lib/cuckoo/core/database.py:52-92](), [changelog.md:20-22]()

---

## Common Abbreviations

*   **OEP:** Original Entry Point. Identified during tracing/debugging to dump unpacked code. [changelog.md:108-110]()
*   **PPL:** Protected Process Light. Bypassed using `PPLinject V2` for monitoring system processes on Win10/11. [changelog.md:96-96]()
*   **AMSI:** Antimalware Scan Interface. Monitored for buffer and stream extraction. [modules/processing/CAPE.py:70-72]()
*   **NFS Fetch:** High-concurrency report retrieval for distributed clusters. [changelog.md:117-119]()
*   **MWCP:** Malware Configuration Parser. A framework for extracting static configs, integrated into the CAPE pipeline. [lib/cuckoo/common/cape_utils.py:22-31]()

Sources: [changelog.md:96-96](), [changelog.md:108-110](), [modules/processing/CAPE.py:70-72](), [lib/cuckoo/common/cape_utils.py:22-31]()

---

## Architecture Summary Table

| Component | Code Location | Responsibility |
| :--- | :--- | :--- |
| **Scheduler** | [lib/cuckoo/core/scheduler.py:51-74]() | Main loop orchestrating task execution and machine allocation. |
| **Database Manager** | [lib/cuckoo/core/database.py:83-92]() | Handles connections to the Main DB and provides the `_Database` interface. |
| **CAPE Processing** | [modules/processing/CAPE.py:86-128]() | Extracts configuration and identifies malware families from memory dumps. |
| **Machinery Manager** | [lib/cuckoo/common/abstracts.py:109-150]() | Virtualization machinery base class controlling Guest VMs. |

Sources: [lib/cuckoo/core/database.py:83-92](), [modules/processing/CAPE.py:86-128](), [lib/cuckoo/common/abstracts.py:109-150](), [lib/cuckoo/core/scheduler.py:51-74]()