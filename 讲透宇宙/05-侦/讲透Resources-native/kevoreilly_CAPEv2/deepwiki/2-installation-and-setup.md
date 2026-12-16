<!-- source: DeepWiki mcp.deepwiki.com · repo kevoreilly/CAPEv2 · page 2 Installation and Setup · fetched 2026-11-16 -->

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

