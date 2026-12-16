<!-- source: DeepWiki mcp.deepwiki.com · repo firmadyne/firmadyne · page 2 Installation and Setup · fetched 2026-11-16 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [download.sh](download.sh)
- [setup.sh](setup.sh)
- [startup.sh](startup.sh)

</details>



This document covers the installation and initial configuration of FIRMADYNE, including system dependencies, database setup, and binary downloads required for firmware emulation. For detailed configuration options, see [System Configuration](#3). For information about the firmware processing workflow that follows setup, see [Firmware Processing Pipeline](#4).

## Prerequisites

FIRMADYNE requires a Linux environment with the following minimum specifications:

| Requirement | Specification |
|-------------|---------------|
| Operating System | Ubuntu 18.04+ or compatible Debian-based distribution |
| Architecture | x86_64 (amd64) |
| RAM | Minimum 4GB, recommended 8GB+ |
| Storage | Minimum 20GB free space |
| Privileges | Root/sudo access required |

## Installation Methods

FIRMADYNE supports two primary installation methods: native installation using the provided setup script, and containerized installation using Docker.

### Installation Process Flow

```mermaid
flowchart TD
    START["Start Installation"]
    METHOD{"Choose Method"}
    NATIVE["Native Installation"]
    DOCKER["Docker Installation"]
    
    subgraph "Native Setup Process"
        DEPS["Install System Dependencies"]
        BINWALK["Setup Binwalk"]
        POSTGRES["Configure PostgreSQL"]
        DOWNLOAD["Download Binaries"]
        CONFIG["Configure firmadyne.config"]
    end
    
    subgraph "Docker Setup Process"
        BUILD["Build Docker Image"]
        RUN["Run Container"]
        VERIFY_DOCKER["Verify Installation"]
    end
    
    subgraph "Common Components"
        DB_SCHEMA["Load Database Schema"]
        KERNEL_BINS["Download Kernel Binaries"]
        CONSOLE_BINS["Download Console Binaries"]
        LIBNV_BINS["Download libnvram Libraries"]
    end
    
    START --> METHOD
    METHOD --> NATIVE
    METHOD --> DOCKER
    
    NATIVE --> DEPS
    DEPS --> BINWALK
    BINWALK --> POSTGRES
    POSTGRES --> DOWNLOAD
    DOWNLOAD --> CONFIG
    
    DOCKER --> BUILD
    BUILD --> RUN
    RUN --> VERIFY_DOCKER
    
    DOWNLOAD --> KERNEL_BINS
    DOWNLOAD --> CONSOLE_BINS
    DOWNLOAD --> LIBNV_BINS
    BUILD --> DB_SCHEMA
    POSTGRES --> DB_SCHEMA
```

Sources: [setup.sh:1-45](), [Dockerfile:1-52](), [download.sh:1-29]()

### Native Installation

The native installation process is automated through the `setup.sh` script, which handles all dependencies and configuration.

#### System Dependencies

The installation requires numerous system packages for firmware analysis and emulation:

```mermaid
graph TB
    subgraph "Core Dependencies"
        BUSYBOX["busybox-static"]
        FAKEROOT["fakeroot"]
        GIT["git"]
        PYTHON["python3"]
    end
    
    subgraph "Filesystem Tools"
        DMSETUP["dmsetup"]
        KPARTX["kpartx"]
        UTIL_LINUX["util-linux"]
        UML["uml-utilities"]
    end
    
    subgraph "Network Tools"
        NETCAT["netcat-openbsd"]
        NMAP["nmap"]
        VLAN["vlan"]
        SNMP["snmp"]
    end
    
    subgraph "QEMU Emulators"
        QEMU_ARM["qemu-system-arm"]
        QEMU_MIPS["qemu-system-mips"]
        QEMU_X86["qemu-system-x86"]
        QEMU_UTILS["qemu-utils"]
    end
    
    subgraph "Database"
        POSTGRESQL["postgresql"]
        PSYCOPG2["python3-psycopg2"]
    end
    
    subgraph "Analysis Tools"
        BINWALK["binwalk"]
        PYTHON_MAGIC["python-magic"]
        JEFFERSON["jefferson"]
    end
```

Sources: [setup.sh:6](), [Dockerfile:14-18]()

#### Installation Steps

Execute the automated setup process:

```bash
chmod +x setup.sh
./setup.sh
```

The setup process performs the following operations:

1. **Package Installation**: Installs all required system packages via `apt-get` [setup.sh:6]()
2. **Directory Creation**: Creates the installation directory at `/firmadyne` [setup.sh:9-11]()
3. **Repository Cloning**: Clones binwalk and firmadyne repositories [setup.sh:14-15]()
4. **Binwalk Setup**: Installs binwalk with dependencies [setup.sh:18-21]()
5. **Python Dependencies**: Installs additional Python packages [setup.sh:24-25]()
6. **Database Configuration**: Sets up PostgreSQL with firmadyne user and schema [setup.sh:28-32]()
7. **Binary Downloads**: Downloads required kernel and library binaries [setup.sh:36]()
8. **Configuration**: Updates `firmadyne.config` with installation path [setup.sh:38-41]()

### Docker Installation

For containerized deployment, use the provided Dockerfile:

```bash
docker build -t firmadyne .
docker run -v $(pwd)/images:/firmadyne/images -it --privileged firmadyne
```

The Docker installation includes the same components as native installation but runs in an isolated container environment [Dockerfile:2]().

Sources: [Dockerfile:1-52]()

## Database Configuration

FIRMADYNE uses PostgreSQL to store firmware metadata and analysis results. The database setup involves:

### Database Setup Process

```mermaid
sequenceDiagram
    participant Setup as "setup.sh"
    participant PostgreSQL as "postgresql"
    participant Database as "firmware database"
    participant Schema as "database/schema"
    
    Setup->>PostgreSQL: "Start postgresql service"
    Setup->>PostgreSQL: "Create user 'firmadyne'"
    Setup->>Database: "Create database 'firmware'"
    Setup->>Database: "Grant ownership to firmadyne"
    Setup->>Schema: "Load database schema"
    Setup->>PostgreSQL: "Set password 'firmadyne'"
```

Sources: [setup.sh:28-32](), [Dockerfile:36-40]()

The database configuration creates:
- User: `firmadyne` with password `firmadyne`
- Database: `firmware` owned by the firmadyne user
- Schema: Loaded from `database/schema` file

## Binary Downloads

FIRMADYNE requires pre-compiled binaries for different architectures. The `download.sh` script retrieves these from GitHub releases:

### Binary Components

| Component | Architectures | Purpose |
|-----------|---------------|---------|
| Kernels | mipsel, mipseb, armel | QEMU emulation kernels |
| Console | armel, mipseb, mipsel | Interactive console access |
| libnvram | armel, mipseb, mipsel | NVRAM emulation library |

### Download Process

```mermaid
flowchart LR
    subgraph "GitHub Releases"
        KERNEL_REPO["firmadyne/kernel-v2.6<br/>firmadyne/kernel-v4.1"]
        CONSOLE_REPO["firmadyne/console"]
        LIBNVRAM_REPO["firmadyne/libnvram"]
    end
    
    subgraph "Local Storage"
        BINARIES_DIR["./binaries/"]
    end
    
    subgraph "Downloaded Files"
        VMLINUX_MIPSEL["vmlinux.mipsel"]
        VMLINUX_MIPSEB["vmlinux.mipseb"]
        ZIMAGE_ARMEL["zImage.armel"]
        CONSOLE_FILES["console.{armel,mipseb,mipsel}"]
        LIBNVRAM_FILES["libnvram.so.{armel,mipseb,mipsel}"]
    end
    
    KERNEL_REPO --> VMLINUX_MIPSEL
    KERNEL_REPO --> VMLINUX_MIPSEB
    KERNEL_REPO --> ZIMAGE_ARMEL
    CONSOLE_REPO --> CONSOLE_FILES
    LIBNVRAM_REPO --> LIBNVRAM_FILES
    
    VMLINUX_MIPSEL --> BINARIES_DIR
    VMLINUX_MIPSEB --> BINARIES_DIR
    ZIMAGE_ARMEL --> BINARIES_DIR
    CONSOLE_FILES --> BINARIES_DIR
    LIBNVRAM_FILES --> BINARIES_DIR
```

Sources: [download.sh:11-27]()

The download script uses `wget` with continuation support to fetch binaries [download.sh:6]():
- Kernel 2.6 for MIPS architectures [download.sh:12-13]()
- Kernel 4.1 for ARM architecture [download.sh:16]()
- Console binaries for all supported architectures [download.sh:19-21]()
- libnvram libraries for NVRAM emulation [download.sh:24-26]()

## Configuration Setup

The installation process automatically configures the `firmadyne.config` file with the correct installation path:

```bash
#!/bin/sh
FIRMWARE_DIR=/firmadyne/
```

This configuration file is created by [setup.sh:39-41]() and contains the base directory path used by all FIRMADYNE components.

## Service Management

For Docker deployments, the `startup.sh` script manages the PostgreSQL service:

```mermaid
flowchart TD
    STARTUP["startup.sh"]
    ENV_VARS["Set Environment Variables"]
    START_DB["Start PostgreSQL Service"]
    WAIT["Wait for Database"]
    EXEC["Execute Command"]
    
    STARTUP --> ENV_VARS
    ENV_VARS --> START_DB
    START_DB --> WAIT
    WAIT --> EXEC
```

Sources: [startup.sh:1-14]()

The startup script sets the `PGPASSWORD` environment variable and starts the PostgreSQL service before executing the main command [startup.sh:5-12]().

## Verification

After installation, verify the setup by checking:

1. **Database Connectivity**: Ensure PostgreSQL is running and accessible
2. **Binary Availability**: Confirm all required binaries are downloaded to `./binaries/`
3. **Configuration**: Verify `firmadyne.config` contains the correct installation path
4. **Dependencies**: Test that QEMU emulators and analysis tools are properly installed

The installation creates a complete FIRMADYNE environment ready for firmware analysis and emulation workflows.

Sources: [setup.sh:1-45](), [download.sh:1-29](), [Dockerfile:1-52](), [startup.sh:1-14]()

---

