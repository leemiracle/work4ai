<!-- source: DeepWiki mcp.deepwiki.com · repo coreemu/core · page 3 Installation and Setup · fetched 2026-11-22 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/daemon-checks.yml](.github/workflows/daemon-checks.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [Makefile.am](Makefile.am)
- [README.md](README.md)
- [configure.ac](configure.ac)
- [daemon/.pre-commit-config.yaml](daemon/.pre-commit-config.yaml)
- [daemon/core/constants.py.in](daemon/core/constants.py.in)
- [daemon/poetry.lock](daemon/poetry.lock)
- [daemon/pyproject.toml](daemon/pyproject.toml)
- [docs/install.md](docs/install.md)
- [setup.sh](setup.sh)
- [tasks.py](tasks.py)

</details>



This document covers the complete build and installation process for CORE (Common Open Research Emulator). It explains the build system architecture, available installation methods, and post-installation configuration steps needed to deploy CORE in various environments.

For information about the Docker-specific deployment strategies, see [Docker Deployment](#3.3). For details about the underlying build infrastructure and component compilation, see [Build System](#3.1).

## Build System Architecture

CORE uses a multi-component build system that combines autotools for C components with Poetry for Python dependency management. The build process is orchestrated through Python invoke tasks that handle system dependencies, compilation, and installation.

```mermaid
graph TB
    subgraph "Build Configuration"
        CONFIGURE["configure.ac<br/>Autotools Configuration"]
        MAKEFILE["Makefile.am<br/>Build Rules"]
        PYPROJECT["pyproject.toml<br/>Poetry Dependencies"]
        TASKS["tasks.py<br/>Invoke Automation"]
    end
    
    subgraph "Component Builds"
        NETNS_BUILD["C Components<br/>vnoded/vcmd"]
        DAEMON_BUILD["Python Daemon<br/>core-daemon"]
        PROTO_BUILD["gRPC Stubs<br/>Protocol Buffers"]
        GUI_BUILD["GUI Application<br/>core-gui"]
    end
    
    subgraph "Package Targets"
        DEB["Debian Package<br/>.deb"]
        RPM["RPM Package<br/>.rpm"]
        WHEEL["Python Wheel<br/>.whl"]
        VENV["Virtual Environment<br/>/opt/core/venv"]
    end
    
    CONFIGURE --> NETNS_BUILD
    MAKEFILE --> NETNS_BUILD
    PYPROJECT --> DAEMON_BUILD
    PYPROJECT --> GUI_BUILD
    TASKS --> PROTO_BUILD
    
    NETNS_BUILD --> DEB
    NETNS_BUILD --> RPM
    DAEMON_BUILD --> WHEEL
    DAEMON_BUILD --> VENV
    GUI_BUILD --> VENV
    PROTO_BUILD --> DAEMON_BUILD
    
    TASKS -.-> CONFIGURE
    TASKS -.-> MAKEFILE
    TASKS -.-> PYPROJECT
```

**Build System Components**

The build system consists of four main configuration files that control different aspects of compilation and packaging:

| Component | Purpose | Key Functions |
|-----------|---------|---------------|
| `configure.ac` | Autotools configuration | System dependency checks, C compiler setup |
| `Makefile.am` | Build rules and targets | Component compilation, package generation |
| `pyproject.toml` | Python dependencies | Poetry-managed virtual environment |
| `tasks.py` | Installation automation | Orchestrates entire build process |

Sources: [configure.ac:1-246](), [Makefile.am:1-197](), [daemon/pyproject.toml:1-64](), [tasks.py:1-573]()

## Installation Methods

CORE supports three primary installation approaches, each suited for different deployment scenarios and user requirements.

```mermaid
graph LR
    subgraph "Installation Methods"
        PACKAGE["Package Install<br/>Pre-built deb/rpm"]
        SCRIPT["Script Install<br/>Source compilation"]
        DOCKER["Docker Install<br/>Container deployment"]
    end
    
    subgraph "System Requirements"
        PYTHON["Python 3.10+<br/>pip, venv, tk"]
        NETTOOLS["Network Tools<br/>iproute2, nftables"]
        BUILDTOOLS["Build Tools<br/>gcc, make, autotools"]
    end
    
    subgraph "Output Locations"
        BINARIES["/usr/bin/<br/>vnoded, vcmd"]
        VENV_LOC["/opt/core/venv<br/>Python environment"]
        CONFIG["/opt/core/etc<br/>Configuration"]
        DATA["/opt/core/share<br/>Examples, templates"]
    end
    
    PACKAGE --> BINARIES
    PACKAGE --> VENV_LOC
    SCRIPT --> BINARIES
    SCRIPT --> VENV_LOC
    DOCKER --> VENV_LOC
    
    PYTHON --> PACKAGE
    PYTHON --> SCRIPT
    NETTOOLS --> PACKAGE
    NETTOOLS --> SCRIPT
    BUILDTOOLS --> SCRIPT
    
    PACKAGE --> CONFIG
    SCRIPT --> CONFIG
    PACKAGE --> DATA
    SCRIPT --> DATA
```

**Package-Based Installation**

Pre-built packages are available for supported distributions and handle all system dependencies automatically. The packages include post-install scripts that configure the Python virtual environment.

```bash
# Download from releases page
sudo apt install -y ./core_9.2.1_amd64.deb
# or
sudo yum install -y ./core-9.2.1-1.x86_64.rpm
```

Package installation variables control the installation behavior:

| Variable | Effect | Default |
|----------|--------|---------|
| `NO_VENV=1` | Install to system Python instead of venv | venv install |
| `PYTHON=python3.x` | Specify Python executable | python3 |
| `NO_PYTHON=1` | Skip Python installation entirely | install Python |

**Script-Based Installation**

The script-based method builds from source and provides maximum flexibility for customization. It uses invoke tasks to automate the complex build process.

```bash
git clone https://github.com/coreemu/core.git
cd core
./setup.sh                    # Install build dependencies
source ~/.bashrc              # Reload PATH for pipx tools
inv install                   # Build and install CORE
```

The `install` task in [tasks.py:350-391]() orchestrates the entire process including system dependency installation, compilation, and configuration.

Sources: [docs/install.md:100-168](), [tasks.py:350-391](), [setup.sh:1-38]()

## Installation Workflow

The installation process follows a structured sequence that ensures all dependencies are satisfied before building and installing components.

```mermaid
graph TB
    START[("Start Installation")]
    
    subgraph "Dependency Phase"
        CHECK_DEPS["check_existing_core()<br/>Verify clean system"]
        INSTALL_SYS["install_system()<br/>Package manager deps"]
        SETUP_TOOLS["Setup Build Tools<br/>pipx, poetry, invoke"]
    end
    
    subgraph "Build Phase"
        BUILD_CORE["build_core()<br/>autotools compilation"]
        BUILD_PROTO["Build gRPC Stubs<br/>protoc generation"]
        BUILD_POETRY["install_poetry()<br/>Python environment"]
    end
    
    subgraph "Install Phase"
        INSTALL_CORE["install_core()<br/>make install"]
        INSTALL_FILES["install_core_files()<br/>configs, examples"]
        INSTALL_SERVICE["install_service()<br/>systemd unit"]
        INSTALL_OSPF["install_ospf_mdr()<br/>routing daemon"]
    end
    
    END[("Installation Complete")]
    
    START --> CHECK_DEPS
    CHECK_DEPS --> INSTALL_SYS
    INSTALL_SYS --> SETUP_TOOLS
    SETUP_TOOLS --> BUILD_CORE
    BUILD_CORE --> BUILD_PROTO
    BUILD_PROTO --> BUILD_POETRY
    BUILD_POETRY --> INSTALL_CORE
    INSTALL_CORE --> INSTALL_FILES
    INSTALL_FILES --> INSTALL_SERVICE
    INSTALL_SERVICE --> INSTALL_OSPF
    INSTALL_OSPF --> END
```

**Dependency Verification**

The installation process begins with comprehensive dependency checking implemented in [tasks.py:153-163](). This includes verifying that no conflicting CORE installations exist and that all required system tools are available.

**Build Configuration**

The autotools configuration in [configure.ac:48-134]() performs extensive system capability detection:

- Python 3.10+ with grpc-tools in virtual environment
- Network utilities: `sysctl`, `nft`, `ip`, `tc`, `ethtool`
- Mount utilities for namespace management
- Optional tools: ImageMagick, Open vSwitch

**Component Installation**

Each component has specific installation requirements managed by dedicated functions:

| Component | Function | Purpose |
|-----------|----------|---------|
| C binaries | `install_core()` | vnoded/vcmd to system paths |
| Python environment | `install_poetry()` | Virtual environment at `/opt/core/venv` |
| Configuration | `install_core_files()` | Default configs and examples |
| System service | `install_service()` | systemd unit for daemon |

Sources: [tasks.py:153-163](), [configure.ac:48-134](), [tasks.py:196-244]()

## File System Layout

After installation, CORE components are distributed across the system following standard filesystem hierarchy conventions with a centralized installation under `/opt/core`.

```mermaid
graph TB
    subgraph "System Binaries"
        USR_BIN["/usr/bin/<br/>vnoded, vcmd"]
        USR_LOCAL["/usr/local/bin/<br/>symlinks to venv"]
    end
    
    subgraph "CORE Installation"
        CORE_ROOT["/opt/core/"]
        VENV["/opt/core/venv/<br/>Python environment"]
        ETC["/opt/core/etc/<br/>core.conf, logging.conf"]
        SHARE["/opt/core/share/<br/>examples, tutorials"]
    end
    
    subgraph "Virtual Environment"
        VENV_BIN["/opt/core/venv/bin/<br/>core-daemon, core-gui"]
        VENV_LIB["/opt/core/venv/lib/<br/>Python packages"]
        CORE_PYTHON["/opt/core/venv/bin/python<br/>CORE Python interpreter"]
    end
    
    subgraph "System Integration"
        SYSTEMD["/lib/systemd/system/<br/>core-daemon.service"]
        BIN_HELPER["/usr/local/bin/core-python<br/>venv helper script"]
    end
    
    CORE_ROOT --> VENV
    CORE_ROOT --> ETC
    CORE_ROOT --> SHARE
    VENV --> VENV_BIN
    VENV --> VENV_LIB
    VENV --> CORE_PYTHON
    
    USR_LOCAL -.-> VENV_BIN
    BIN_HELPER -.-> CORE_PYTHON
```

**Installation Paths**

The file layout is configured during the autotools build process and can be customized with prefix options:

| Path | Contents | Configurable |
|------|----------|-------------|
| `/usr/bin` | vnoded, vcmd binaries | No (system path) |
| `/opt/core/venv` | Python virtual environment | No (fixed location) |
| `/opt/core/etc` | Configuration files | Via `CORE_CONF_DIR` |
| `/opt/core/share` | Examples and data files | Via `CORE_DATA_DIR` |
| `/usr/local/bin` | Script symlinks | Via `--prefix` |

**Configuration Files**

The primary configuration files are installed to `/opt/core/etc/`:

- `core.conf` - Main daemon configuration
- `logging.conf` - Python logging configuration

These locations are defined in [configure.ac:20-27]() and substituted throughout the build system.

**Script Integration**

The installation creates a helper script `core-python` that provides access to the CORE virtual environment from system scripts, implemented in [tasks.py:291-304]().

Sources: [configure.ac:20-27](), [tasks.py:283-309](), [tasks.py:291-304]()

## Post-Installation Configuration

After successful installation, several configuration steps ensure CORE operates correctly in the target environment.

### Service Management

CORE includes a systemd service unit for daemon management. The service configuration is generated during installation based on the installation prefix.

```bash
# Enable and start the CORE daemon service
sudo systemctl enable core-daemon
sudo systemctl start core-daemon

# Check service status
sudo systemctl status core-daemon
```

The service unit is created by [tasks.py:246-281]() and installed to the appropriate systemd directory based on the distribution type.

### Docker Integration Issues

Docker's default iptables configuration conflicts with CORE networking. This requires manual resolution:

```bash
# Temporary fix
sudo iptables --policy FORWARD ACCEPT

# Permanent fix - add to /etc/docker/daemon.json
{
  "iptables": false
}
```

### Environment Setup

For script-based installations, the shell environment may need updates to include the pipx-installed tools:

```bash
# Reload shell to pick up pipx PATH changes
source ~/.bashrc

# Verify invoke is available
which inv
```

### Verification

Confirm installation success by checking component availability:

```bash
# Check daemon can start
core-daemon --help

# Check GUI can launch
core-gui --help

# Verify C utilities are installed
which vnoded vcmd
```

Sources: [tasks.py:246-281](), [docs/install.md:310-353]()

---

