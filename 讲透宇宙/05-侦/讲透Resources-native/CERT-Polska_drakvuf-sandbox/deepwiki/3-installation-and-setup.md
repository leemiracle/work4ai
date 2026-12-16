<!-- source: DeepWiki mcp.deepwiki.com · repo CERT-Polska/drakvuf-sandbox · page 3 Installation and Setup · fetched 2026-11-16 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/usage/getting_started.rst](docs/usage/getting_started.rst)
- [test/requirements.txt](test/requirements.txt)
- [test/vm-runner-client/.gitignore](test/vm-runner-client/.gitignore)
- [test/vm-runner-client/pyproject.toml](test/vm-runner-client/pyproject.toml)

</details>



## Overview

This document provides comprehensive instructions for installing and configuring DRAKVUF Sandbox, an automated black-box malware analysis system built on the DRAKVUF engine. It covers system requirements, installation steps, and basic setup procedures. For detailed configuration options after installation, refer to [Configuration](#3.1), and for managing VM snapshots, see [Snapshot Management](#3.2).

## System Requirements

Before beginning installation, ensure your system meets these requirements:

### Hardware Requirements

- **Processor**: Intel processor with Intel Virtualization Technology (VT-x) and Extended Page Tables (EPT) features
- **System Resources**: At least 2 core CPU and 5 GB RAM

### Software Requirements

- **Host Operating System** (running GRUB as bootloader):
  - Debian 10 Buster
  - Ubuntu 18.04 Bionic
  - Ubuntu 20.04 Focal
- **Guest Operating System**:
  - Windows 7 (x64)
  - Windows 10 build 2004 (x64)

### Virtualization Compatibility

```mermaid
flowchart TD
    subgraph "Virtualization Platform Compatibility"
        V1["Xen"] -->|"Works out of the box"| C1["Compatible"]
        V2["VMware Workstation Player"] -->|"Requires Virtualize EPT option"| C1
        V3["KVM"] -->|"Experimental support"| C1
        V4["AWS/GCP/Azure"] -->|"Lack of exposed CPU features"| N1["Not Compatible"]
        V5["Hyper-V"] --> N1
        V6["VMWare Fusion (Mac)"] --> N1
    end
```

Sources: [README.md:19-41]()

## Installation Process Overview

The installation process consists of three main phases:

```mermaid
flowchart LR
    S1["Step 1: DRAKVUF Engine<br>& Dependencies"] --> S2["Step 2: Redis, MinIO &<br>Configuration"]
    S2 --> S3["Step 3: Windows VM<br>Installation"]
    
    subgraph "draksetup Commands"
        cmd1["draksetup test"]
        cmd2["draksetup init"]
        cmd3["draksetup install"]
        cmd4["draksetup postinstall"]
    end
```

Sources: [docs/usage/getting_started.rst:29-36]()

### Step 1: Installing DRAKVUF Engine and Dependencies

1. Download the latest release assets from the project's GitHub releases page.

2. Install the DRAKVUF bundle:
   ```bash
   apt update
   apt install ./drakvuf-bundle*.deb
   reboot
   ```

3. Install system dependencies:
   ```bash
   apt install tcpdump genisoimage qemu-utils bridge-utils dnsmasq libmagic1
   ```

4. Install DRAKVUF Sandbox Python package (using virtualenv is recommended):
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install ./drakvuf_sandbox*.whl
   ```

5. Verify your Xen installation compatibility:
   ```bash
   draksetup test
   ```
   You should see "All tests passed" if everything is configured correctly.

Sources: [docs/usage/getting_started.rst:36-66]()

### Step 2: Redis, MinIO and DRAKVUF Sandbox Configuration

DRAKVUF Sandbox is built on the Karton framework and requires:
- Redis server for messaging
- S3-compatible object storage (MinIO recommended)

1. Install Redis:
   ```bash
   apt install redis-server
   ```

2. Install MinIO with one of these options:
   - **Recommended**: Follow MinIO's official documentation for single-node deployment
   - **Quick setup** (for testing/development only):
     ```bash
     draksetup install-minio
     ```

3. Configure DRAKVUF Sandbox:
   ```bash
   draksetup init
   ```
   You'll be prompted for Redis and MinIO connection details:
   ```
   Provide redis hostname [localhost]:
   Provide redis port [6379]:
   Provide S3 (MinIO) address [localhost:9000]:
   Provide S3 (MinIO) access key [minioadmin]:
   Provide S3 (MinIO) secret key [minioadmin]:
   ```

4. For secure S3 connections (TLS), use:
   ```bash
   draksetup init --s3-secure
   ```

5. Review configuration:
   ```bash
   cat /etc/drakrun/config.ini
   ```

Sources: [docs/usage/getting_started.rst:67-102]()

### Step 3: Windows VM Installation

1. Start Windows installation in a VM:
   ```bash
   draksetup install /path/to/windows.iso
   ```

2. Resource customization options:
   - Set vCPUs: `--vcpus <number>`
   - Set memory: `--memory <num_mbytes>`

   | Windows Version | Minimum vCPUs | Minimum RAM (MB) |
   |-----------------|---------------|------------------|
   | Windows 7 x64   | 1             | 1536             |
   | Windows 10 x64  | 2             | 3072             |

3. Connect to the installation process via VNC:
   ```bash
   vncviewer localhost:5900
   ```

4. Complete Windows installation until you reach the desktop.

5. Optional: Mount additional software installation media:
   ```bash
   draksetup mount /path/to/additional-software.iso
   ```

6. Optional: Generate .NET Framework native image cache (run in administrative command prompt in VM):
   ```
   cd C:\Windows\Microsoft.NET\Framework\v4.0.30319
   ngen.exe executeQueuedItems
   cd C:\Windows\Microsoft.NET\Framework64\v4.0.30319
   ngen.exe executeQueuedItems
   ```

7. Finalize VM setup:
   ```bash
   draksetup postinstall
   ```
   Add `--no-report` if you don't want to send basic usage statistics.

```mermaid
sequenceDiagram
    participant "Host" as Host
    participant "draksetup" as Draksetup
    participant "Windows VM" as VM
    participant "User" as User
    
    Host->>Draksetup: draksetup install /path/to/windows.iso
    Draksetup->>VM: Start VM with Windows installer
    User->>VM: Connect via VNC
    User->>VM: Complete Windows installation
    Note over VM: Windows desktop ready
    User->>Draksetup: draksetup postinstall
    Draksetup->>VM: Configure VM for sandboxing
    Draksetup->>Host: Installation complete
```

Sources: [docs/usage/getting_started.rst:112-172]()

## Testing Your Installation

After completing all installation steps:

1. Access the web interface at http://localhost:6300/
2. Upload a test sample for analysis
3. Default analysis time is 10 minutes

Sources: [docs/usage/getting_started.rst:173-175]()

## Building from Sources

For developers or users who need to build from source:

1. Clone the repository with submodules:
   ```bash
   git clone --recursive git@github.com:CERT-Polska/drakvuf-sandbox.git
   ```

2. Build and install DRAKVUF from sources using the official documentation.

3. Install system dependencies:
   ```bash
   apt install tcpdump genisoimage qemu-utils bridge-utils dnsmasq libmagic1
   ```

4. Install web interface build dependencies:
   ```bash
   apt install nodejs npm
   ```

5. Build and install the Python package:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   cd drakrun
   make
   make install
   ```

6. Follow the standard installation process from Step 2 (Redis, MinIO and configuration).

Sources: [docs/usage/getting_started.rst:175-209]()

## DRAKVUF Sandbox Component Architecture

This diagram shows the key components installed and how they interact:

```mermaid
graph TB
    subgraph "Host System"
        draksetup["draksetup CLI<br>Installation Tool"]
        drakrun["drakrun Service<br>Analysis Manager"]
        drakcore["drakcore Service<br>Web UI & API"]
    end
    
    subgraph "Infrastructure"
        xen["Xen Hypervisor"]
        drakvuf["DRAKVUF Engine"]
        redis["Redis Server<br>Message Queue"]
        minio["MinIO<br>Object Storage"]
    end
    
    subgraph "Guest Environment"
        vm["Windows VM<br>Analysis Target"]
    end
    
    draksetup -->|"manages"| drakrun
    draksetup -->|"manages"| drakcore
    drakrun -->|"uses"| drakvuf
    drakrun -->|"stores data"| minio
    drakrun -->|"communicates via"| redis
    drakcore -->|"reads from"| minio
    drakcore -->|"communicates via"| redis
    drakvuf -->|"introspects"| vm
    xen -->|"runs"| vm
```

Sources: [README.md:6-10](), [docs/usage/getting_started.rst:14-18]()

## Troubleshooting Common Issues

- **Xen compatibility issues**: Ensure your processor supports VT-x/EPT and these features are enabled in BIOS
- **VM fails to start**: Check `/var/log/xen/qemu-dm-*.log` for errors
- **Analysis fails**: Verify network connectivity and Redis/MinIO services are running

## Next Steps

After successful installation:
- Configure additional options - see [Configuration](#3.1)
- Set up VM snapshots - see [Snapshot Management](#3.2)
- Start using the system - see [User Guide](#4)

Sources: [README.md:12-15]()

---

