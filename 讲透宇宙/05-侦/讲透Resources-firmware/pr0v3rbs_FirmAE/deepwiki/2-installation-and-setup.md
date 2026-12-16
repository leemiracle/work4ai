<!-- source: DeepWiki mcp.deepwiki.com · repo pr0v3rbs/FirmAE · page 2 Installation and Setup · fetched 2026-11-16 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [download.sh](download.sh)
- [install.sh](install.sh)

</details>



This page provides comprehensive instructions for installing and configuring the FirmAE framework on your system. It covers the complete setup process from initial dependencies to final verification. For Docker-specific environment configuration, see [Docker Environment Setup](#2.1), and for detailed configuration options, refer to [Configuration Options](#2.2).

## Prerequisites

Before installing FirmAE, ensure your system meets the following requirements:

- Ubuntu 18.04 or newer (recommended)
- At least 4GB RAM
- At least 20GB free disk space
- Administrative (sudo) privileges

## Installation Process Overview

FirmAE installation involves several key steps, from system preparation to binary tool acquisition. The process is managed by two main scripts: `install.sh` and `download.sh`.

```mermaid
flowchart TD
    start([Start Installation]) --> prerequisites["Install System Prerequisites"]
    prerequisites --> db["Configure PostgreSQL Database"]
    db --> tools["Install Analysis Tools"]
    tools --> qemu["Install QEMU"]
    qemu --> binaries["Download Binary Tools"]
    binaries --> docker["Configure Docker"]
    docker --> verify["Verify Installation"]
    verify --> end([Installation Complete])
```

Sources: [install.sh:1-60](), [download.sh:1-57]()

## Step 1: Clone the Repository

First, clone the FirmAE repository to your local system:

```bash
git clone https://github.com/pr0v3rbs/FirmAE.git
cd FirmAE
```

## Step 2: Run the Installation Script

The main installation script `install.sh` automates the setup of all required dependencies and tools:

```bash
./install.sh
```

This script performs the following operations:

| Operation | Description |
|-----------|-------------|
| System Packages | Installs base packages like git, Python, curl, etc. |
| Docker Setup | Installs Docker and adds your user to the docker group |
| PostgreSQL | Sets up the database used to track firmware analysis |
| Binwalk | Installs firmware extraction tool and its dependencies |
| QEMU | Installs emulation engines for supported architectures |
| Analysis Tools | Installs Chrome, Selenium, and other analysis dependencies |

Sources: [install.sh:3-59]()

### Database Configuration Details

The installation script configures PostgreSQL with the following settings:

- Creates a user `firmadyne` with password `firmadyne`
- Creates a database named `firmware`
- Loads the schema from `./database/schema`
- Configures PostgreSQL to listen on 172.17.0.1 (Docker bridge), 127.0.0.1, and localhost
- Allows connections from the Docker subnet (172.17.0.1/24)

Sources: [install.sh:14-20]()

## Step 3: Download Binary Tools

After the main installation, run the download script to fetch necessary binary tools:

```bash
./download.sh
```

The download script retrieves the following components:

```mermaid
graph TD
    subgraph "Downloaded Binary Components"
        direction LR
        
        subgraph "Kernel Images"
            k1["MIPS Little-Endian (v2.6/v4.1)"]
            k2["MIPS Big-Endian (v2.6/v4.1)"]
            k3["ARM Little-Endian (v4.1)"]
        end
        
        subgraph "System Tools"
            b1["Busybox Utilities"]
            b2["Console Tools"]
            b3["NVRAM Libraries"]
        end
        
        subgraph "Debugging Tools"
            d1["GDB"]
            d2["GDBServer"]
            d3["Strace"]
        end
    end
```

Sources: [download.sh:11-56]()

These binaries are essential for emulating different firmware architectures and providing necessary system functionalities within the emulated environment.

## Step 4: Restart System or Re-login

After installation, you need to restart your system or log out and log back in to ensure Docker permissions are applied correctly:

```bash
sudo reboot
```

Alternatively, you can reload your group memberships without logging out:

```bash
newgrp docker
```

## Installation Architecture

The following diagram illustrates the component relationships established during installation:

```mermaid
graph TB
    subgraph "Host System"
        install["install.sh"]
        download["download.sh"]
        docker_config["Docker Configuration"]
        postgres["PostgreSQL Database"]
        
        subgraph "Installed Tools"
            binwalk["Binwalk"]
            qemu["QEMU"]
            chromedriver["ChromeDriver"]
            python_deps["Python Dependencies"]
        end
        
        subgraph "Downloaded Binaries"
            kernels["Architecture-specific Kernels"]
            busybox["Busybox Utilities"]
            libnvram["NVRAM Libraries"]
            debug_tools["Debugging Tools"]
        end
    end
    
    install --> docker_config
    install --> postgres
    install --> binwalk
    install --> qemu
    install --> chromedriver
    install --> python_deps
    
    download --> kernels
    download --> busybox
    download --> libnvram
    download --> debug_tools
    
    postgres --> |"Used by"| docker_config
    kernels --> |"Used by"| qemu
```

Sources: [install.sh:1-60](), [download.sh:1-57]()

## Verifying Installation

After completing the installation process, verify that all components are properly installed:

1. **Check Docker installation**:
   ```bash
   docker --version
   ```

2. **Verify PostgreSQL configuration**:
   ```bash
   sudo -u postgres psql -c "\l" | grep firmware
   ```

3. **Check binary tools**:
   ```bash
   ls -la binaries/
   ```

All binary files should be present in the `binaries/` directory, and the PostgreSQL database should be configured correctly.

## Installation Components Relationship to Code

The installation process sets up several key components that interact with the FirmAE codebase:

```mermaid
graph LR
    subgraph "Installation Components"
        install["install.sh"]
        download["download.sh"]
        postgres["PostgreSQL"]
        binaries["Binary Tools"]
    end
    
    subgraph "Core FirmAE Components"
        extractor["extractor.py"]
        makeImage["makeImage.sh"]
        makeNetwork["makeNetwork.py"]
        run["run.sh"]
        analyses["analyses_all.sh"]
    end
    
    install --> postgres
    download --> binaries
    
    postgres --> |"Stores firmware metadata"| extractor
    binaries --> |"Provides kernels for"| makeImage
    binaries --> |"Provides utilities for"| run
    binaries --> |"Enables debugging in"| analyses
```

Sources: [install.sh:1-60](), [download.sh:1-57]()

## Troubleshooting Installation Issues

### Common Docker Issues

If you encounter Docker permission issues after installation:

```bash
# Check if your user is in the Docker group
groups | grep docker

# If not present, add your user and reload groups
sudo usermod -aG docker $USER
newgrp docker
```

### PostgreSQL Configuration Issues

If FirmAE cannot connect to the PostgreSQL database:

```bash
# Check if PostgreSQL is running
sudo systemctl status postgresql

# Verify the PostgreSQL configuration
sudo grep -A 3 "listen_addresses" /etc/postgresql/*/main/postgresql.conf
sudo grep -A 3 "172.17.0.1" /etc/postgresql/*/main/pg_hba.conf

# Restart PostgreSQL
sudo systemctl restart postgresql
```

### Missing Binaries

If you encounter "file not found" errors related to missing binaries:

```bash
# Re-run the download script
./download.sh

# Verify file permissions
chmod +x binaries/*
```

Sources: [install.sh:9-20](), [download.sh:1-57]()

## Next Steps

After completing installation, proceed to [Firmware Analysis Workflow](#3) to learn how to use FirmAE for analyzing firmware images.

---

