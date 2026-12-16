<!-- source: DeepWiki mcp.deepwiki.com · repo kevoreilly/CAPEv2 · page 1 Overview · fetched 2026-11-16 -->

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

