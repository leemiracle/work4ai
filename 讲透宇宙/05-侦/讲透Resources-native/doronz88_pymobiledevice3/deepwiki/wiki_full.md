# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/markdown-lint.yml](.github/workflows/markdown-lint.yml)
- [AGENTS.md](AGENTS.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/guides/python-api.md](docs/guides/python-api.md)
- [docs/guides/writing-commands-with-service-provider.md](docs/guides/writing-commands-with-service-provider.md)
- [docs/index.md](docs/index.md)
- [docs/installation.md](docs/installation.md)
- [markdownlint-config.json](markdownlint-config.json)
- [misc/RemoteXPC.md](misc/RemoteXPC.md)
- [misc/pyinstaller.md](misc/pyinstaller.md)
- [misc/understanding_idevice_protocol_layers.md](misc/understanding_idevice_protocol_layers.md)
- [pymobiledevice3/bonjour.py](pymobiledevice3/bonjour.py)
- [pymobiledevice3/cli/bonjour.py](pymobiledevice3/cli/bonjour.py)

</details>



This page introduces `pymobiledevice3`, describes its purpose, features, supported platforms, high-level architecture, and provides a map to the rest of this documentation [README.md:11-18](). For installation steps and platform-specific requirements, see [Installation and Platform Requirements](#1.2) [README.md:38](). For project configuration and build details, see [Project Structure and Build System](#1.1) [README.md:45](). For hands-on usage examples, see [Quick Start Guide](#1.3) [README.md:39](). For supplementary deep-dive materials, reference the guides under `docs/guides/` (such as [Python API Guide](docs/guides/python-api.md) [README.md:41]() and [CLI Recipes](docs/guides/cli-recipes.md) [README.md:39]()) and the technical articles under `misc/` (such as [Understanding iDevice Protocol Layers](misc/understanding_idevice_protocol_layers.md) and [RemoteXPC](misc/RemoteXPC.md) [README.md:43]()).

Sources: [README.md:11-45](), [docs/index.md:3-56]()

---

## What Is pymobiledevice3?

`pymobiledevice3` is a pure-Python 3 implementation for interacting with iOS devices (iPhone, iPad, etc.) [README.md:11](). It implements device-side protocols entirely in Python, making it portable across Windows, Linux, and macOS without requiring native Apple frameworks [README.md:11-12]().

The project exposes both a comprehensive command-line tool and a Python API [README.md:11-12](). The CLI is powered by `typer` and `typer-injector`, utilizing dynamic command loading via command groups defined in the codebase [CONTRIBUTING.md:40-41](), [AGENTS.md:32-33]().

It is supported across major operating systems:
*   **Windows**: Uses "Apple Mobile Service" (iTunes) drivers to expose the `usbmuxd` daemon API over TCP port 27015 [misc/understanding_idevice_protocol_layers.md:78-81]().
*   **Linux**: Requires `usbmuxd` (USB only) or `usbmuxd2` (USB and Wi-Fi) [misc/understanding_idevice_protocol_layers.md:82-86]().
*   **macOS**: Uses the built-in `usbmuxd` daemon [misc/understanding_idevice_protocol_layers.md:76]().

Sources: [README.md:11-13](), [CONTRIBUTING.md:40-41](), [AGENTS.md:32-33](), [misc/understanding_idevice_protocol_layers.md:76-86]()

---

## Key Capabilities

| Category | Features |
|---|---|
| **Connectivity** | `usbmux` (USB), `bonjour` (Wi-Fi), TCP port forwarding [README.md:14-16](), [misc/understanding_idevice_protocol_layers.md:29-35]() |
| **Monitoring** | `syslog` and `oslog` streaming, Network sniffing (`pcap`) [README.md:14-16]() |
| **File Access** | `afc` file access, Crash report collection, App management [README.md:14-16]() |
| **Developer Tools** | DDI/DVT instruments, `webinspector` automation, Location simulation [README.md:14-16]() |
| **System Mgmt** | Profile management, SpringBoard options, Activation [README.md:14-16]() |
| **Maintenance** | Firmware update (`restore`), Recovery/DFU workflows, Backup [README.md:14-16]() |

Sources: [README.md:14-16](), [misc/understanding_idevice_protocol_layers.md:13-25]()

---

## High-Level Architecture

The architecture bridges high-level CLI commands and Python API callers to low-level device protocols via a layered stack [README.md:11-18]().

Title: Overall System Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
    CLI[""pymobiledevice3 CLI"<br/>"Pmd3TyperGroup""]
    PY_API[""Python API""]
    end
    
    subgraph "Connection Methods"
    USB[""usbmuxd daemon"<br/>"usbmux.py""]
    WiFi[""Bonjour mDNS"<br/>"bonjour.py""]
    Tunneld[""Tunnel Service"<br/>"TunneldRunner""]
    end
    
    subgraph "Core Services Layer"
    Lockdown[""LockdownClient"<br/>"Pairing & Session Mgmt""]
    ServiceConn[""ServiceConnection"<br/>"Socket/Plist Protocol""]
    
    subgraph "Specialized Services"
    AFC[""AFC File Access"<br/>"AfcService""]
    DVT[""DVT Instruments"<br/>"DvtProvider" / "DtxServiceProvider""]
    Syslog[""OS Trace"<br/>"OsTraceService""]
    Restore[""Firmware Restore"<br/>"restore" / "irecv""]
    end
    end
    
    subgraph "iOS Device"
    Device[""iOS Device"<br/>"lockdownd", "remoted""]
    end
    
    CLI --> USB
    CLI --> WiFi
    CLI --> Tunneld
    
    USB --> Lockdown
    WiFi --> Lockdown
    Tunneld --> Lockdown
    
    Lockdown --> ServiceConn
    
    ServiceConn --> AFC
    ServiceConn --> DVT
    ServiceConn --> Syslog
    ServiceConn --> Restore
    
    AFC --> Device
    DVT --> Device
    Syslog --> Device
    Restore --> Device
```

**Layer Responsibilities:**
1.  **User Interface Layer**: Typer-based CLI implemented via `InjectingTyper` and command dispatching modules [pymobiledevice3/cli/bonjour.py:5-16](), [AGENTS.md:32-33]().
2.  **Connection Methods**: Handles discovery via `usbmux` [misc/understanding_idevice_protocol_layers.md:29-35]() or `bonjour` [pymobiledevice3/bonjour.py:22-26](). iOS 17+ relies on secure tunneling for developer services [README.md:40-43]().
3.  **Core Services Layer**: `LockdownClient` manages the initial handshake and classic service spawning [misc/understanding_idevice_protocol_layers.md:92-98](). Remote Service Discovery (RSD) handles iOS 17+ service discovery [misc/RemoteXPC.md:43-54]().

Sources: [misc/understanding_idevice_protocol_layers.md:13-110](), [README.md:11-43](), [pymobiledevice3/bonjour.py:22-26](), [pymobiledevice3/cli/bonjour.py:5-16](), [misc/RemoteXPC.md:43-54](), [AGENTS.md:32-33]()

---

## iOS 17+ Tunneling Architecture

Modern iOS versions (17.0+) require a tunnel-based transport for developer services [misc/RemoteXPC.md:17-28](). This involves a complex handshake using Secure Remote Password (SRP), virtual network interfaces, and QUIC/TCP protocols [misc/RemoteXPC.md:17-28](), [misc/RemoteXPC.md:180-187]().

Title: Tunneling Bridge Architecture

```mermaid
graph LR
    subgraph "Host Code Space"
    TCORE[""TunneldCore"<br/>"pymobiledevice3.tunneld.api""]
    RPP[""RemotePairingProtocol"<br/>"SRP Handshake""]
    TUN[""Virtual Interface"<br/>"pytun-pmd3" / "TunTap""]
    end
    
    subgraph "Protocols"
    QUIC[""QUIC Transport"<br/>"qh3""]
    TCP[""TCP Transport"<br/>"sslpsk-pmd3""]
    end
    
    subgraph "Device System Space"
    REMOTED[""remoted Daemon"<br/>"Tunnel Endpoint""]
    RSD[""RemoteServiceDiscoveryService"<br/>"Discovery""]
    end
    
    TCORE --> RPP
    RPP --> QUIC
    RPP --> TCP
    QUIC --> TUN
    TCP --> TUN
    TUN -- "IPv6 Traffic" --> REMOTED
    REMOTED --> RSD
```

**Key Components:**
*   **`tunneld`**: Persistent server monitoring device availability via USB, WiFi, and usbmux to trigger tunnel creation [README.md:40-43]().
*   **`RemotePairingProtocol`**: Implements the SRP-based pairing and key exchange for secure tunnels [misc/RemoteXPC.md:180-187]().
*   **`RemoteServiceDiscoveryService`**: Discovers services available over the established tunnel by connecting to the RSD port [misc/RemoteXPC.md:43-54]().
*   **Userspace Tunneling**: A no-root option using `pymobiledevice3` internal stack to establish tunnels in-process [README.md:40-43](), [docs/guides/python-api.md:23-28]().

Sources: [README.md:40-43](), [misc/RemoteXPC.md:17-54](), [misc/RemoteXPC.md:180-187](), [docs/guides/python-api.md:23-28]()

---

## Documentation Map and Child Pages

For detailed technical specifications, explore the child pages and supplementary guides:

- **1.1. Project Structure and Build System**: For details on build configuration, dependencies, CI/CD, packaging via `pyproject.toml`, PyInstaller executable generation, and GitHub Actions workflows, see Project Structure and Build System and [misc/pyinstaller.md:1-37](), [README.md:45]().
- **1.2. Installation and Platform Requirements**: For installation methods, platform-specific notes (macOS `remoted`, Windows `wintun`, Linux `usbmuxd`), platform utilities (`osu/`), and system requirements, see Installation and Platform Requirements and [README.md:18-22]().
- **1.3. Quick Start Guide**: For quick examples of common operations (listing devices, accessing files, viewing logs), see Quick Start Guide, [README.md:38-41](), and [README.md:24-30]().
- **Supplementary Guides**: Explore Python API Guide (`docs/guides/python-api.md`) for programmatic usage [README.md:41]() and [Understanding iDevice Protocol Layers](misc/understanding_idevice_protocol_layers.md) for deep protocol internals [README.md:43]().

Sources: [README.md:18-45](), [misc/pyinstaller.md:1-37]()

---

# Page: Project Structure and Build System

# Project Structure and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/generate-executable.py](.github/workflows/generate-executable.py)
- [.github/workflows/python-app.yml](.github/workflows/python-app.yml)
- [.github/workflows/python-publish.yml](.github/workflows/python-publish.yml)
- [.gitignore](.gitignore)
- [docs/_hooks/gen_cli_reference.py](docs/_hooks/gen_cli_reference.py)
- [docs/guides/machine-readable-output.md](docs/guides/machine-readable-output.md)
- [docs/guides/restore.md](docs/guides/restore.md)
- [docs/guides/webdav-mounting.md](docs/guides/webdav-mounting.md)
- [mkdocs.yml](mkdocs.yml)
- [pymobiledevice3/py.typed](pymobiledevice3/py.typed)
- [pymobiledevice3/resources/webinspector/logo.png](pymobiledevice3/resources/webinspector/logo.png)
- [pyproject.toml](pyproject.toml)
- [pytest.ini](pytest.ini)
- [tests/services/test_web_protocol/test_element.py](tests/services/test_web_protocol/test_element.py)

</details>



This page describes the build configuration, dependency management, CI/CD pipeline, code quality tooling, and packaging strategies for PyMobileDevice3. It details how the project uses `pyproject.toml` for PEP 517/518 packaging, GitHub Actions for multi-platform continuous integration and publishing, and PyInstaller for generating standalone platform executables.

---

## Build System Overview

PyMobileDevice3 uses a modern Python build backend based on `setuptools` alongside `setuptools_scm` for automated, tag-based version derivation [pyproject.toml:157-162](). Dependency resolution and environment deployment across testing and packaging pipelines are accelerated using `uv` [.github/workflows/python-app.yml:42-46](), [.github/workflows/python-publish.yml:21-24]().

Title: "Build System Configuration and Artifact Flow"
```mermaid
graph TB
    subgraph "Build_Configuration"
        pyproject["pyproject.toml"]
        scm_ver["setuptools_scm"]
    end
    
    subgraph "Build_Backend"
        setuptools["setuptools.build_meta"]
    end
    
    subgraph "Outputs"
        wheel["Wheel_Package"]
        sdist["Source_Distribution"]
        exe["Standalone_Executable"]
    end
    
    pyproject --> setuptools
    scm_ver --> pyproject
    setuptools --> wheel
    setuptools --> sdist
    pyproject --> exe
```
Sources: [pyproject.toml:1-163](), [.github/workflows/python-publish.yml:21-24]()

---

## Project Metadata and Configuration

Project metadata, build configurations, and optional dependencies are declared using PEP 621 standards inside `pyproject.toml` [pyproject.toml:1-131]().

### Core Package Specifications

| Field | Value / Setting | Reference / Description |
|-------|-----------------|-------------------------|
| **name** | `pymobiledevice3` | Package identifier [pyproject.toml:2]() |
| **requires-python** | `>=3.9` | Minimum interpreter floor [pyproject.toml:5]() |
| **license** | `GPL-3.0-or-later` | Licensing term [pyproject.toml:6]() |
| **dynamic** | `["version"]` | Version populated via SCM [pyproject.toml:36]() |
| **console_script** | `pymobiledevice3 = pymobiledevice3.__main__:main` | CLI entry point [pyproject.toml:136-138]() |

### Resource Bundling

Static assets required by runtime modules (such as WebInspector client scripts, DSC UUID maps, notification definitions, and web viewer assets) are explicitly packaged using `package-data` definitions [pyproject.toml:139-149]():

```toml
[tool.setuptools]
package-data = { "pymobiledevice3" = [
    "py.typed",
    "resources/webinspector/*.js",
    "resources/webinspector/logo.png",
    "resources/dsc_uuid_map.json",
    "resources/notifications.txt",
    "resources/serve_web/viewer.html",
    "resources/serve_web/viewer.css",
    "resources/serve_web/viewer.js",
] }
```

Sources: [pyproject.toml:1-149]()

---

## Dependency Management

The project lists strict compatibility constraints and optional requirement sets in `pyproject.toml` [pyproject.toml:37-130](). Key technical dependencies include `pmd-pytcp` for userspace network tunneling stacks [pyproject.toml:108](), `pytun-pmd3` for virtual interfaces [pyproject.toml:75](), and `qh3` for QUIC transports [pyproject.toml:71]().

Title: "Dependency Resolution and Optional Groups"
```mermaid
graph LR
    subgraph "pyproject.toml"
        core["dependencies"]
        opt_test["optional-dependencies.test"]
        opt_docs["optional-dependencies.docs"]
    end
    
    subgraph "Environments"
        base_install["Core_Environment"]
        test_install["Test_Environment"]
        full_install["Full_Environment"]
    end
    
    core --> base_install
    core --> test_install
    core --> full_install
    opt_test --> test_install
    opt_test --> full_install
    opt_docs --> full_install
```
Sources: [pyproject.toml:37-130]()

### Optional Dependency Groups

- **`test`**: Installs `pytest`, `pytest-asyncio`, and `httpx` for test execution [pyproject.toml:122]().
- **`docs`**: Installs MkDocs toolchains (`mkdocs-material`, `mkdocstrings`, `mkdocs-llmstxt`) restricted to Python >= 3.10 [pyproject.toml:125-129]().
- **`full`**: Combines test and documentation requirements [pyproject.toml:130]().

Sources: [pyproject.toml:37-130]()

---

## CI/CD Pipeline

Continuous integration and automated publishing are handled via GitHub Actions workflow definitions under `.github/workflows/`.

### Test Automation (`python-app.yml`)

Triggered on pull requests to `master` and on release creation [.github/workflows/python-app.yml:3-13](), the `test` job evaluates a multi-platform and multi-version matrix:
- **Operating Systems**: `ubuntu-latest`, `macos-latest`, `windows-latest` [.github/workflows/python-app.yml:36]()
- **Python Versions**: `3.9`, `3.10`, `3.11`, `3.12`, `3.13`, `3.14`, `3.15` (where 3.15 specifically exercises PEP 810 lazy-import paths via `pymobiledevice3/_lazy_imports.py`) [.github/workflows/python-app.yml:34-35]()

**Workflow Pipeline Steps:**
1. Provisions managed interpreters using `astral-sh/setup-uv` with caching enabled [.github/workflows/python-app.yml:42-48]().
2. Executes pre-commit hooks via `uvx pre-commit run --all-files` (skipping pyright inside this worker) [.github/workflows/python-app.yml:49-53]().
3. Runs device-free unit tests: `uv run --extra test pytest -m "not device"` [.github/workflows/python-app.yml:54-55]().
4. Validates CLI responsiveness through a basic help invocation (`uv run pymobiledevice3 -h`) to catch import-time wheel or dependency regressions [.github/workflows/python-app.yml:56-61]().

Sources: [.github/workflows/python-app.yml:1-62]()

### PyPI Publishing (`python-publish.yml`)

Releases trigger the `deploy` workflow which checks out the full git repository history (required for `setuptools_scm` version derivation), builds distributions via `uv build`, and publishes securely to PyPI using OIDC trusted publishing via `pypa/gh-action-pypi-publish` [.github/workflows/python-publish.yml:1-29]().

Sources: [.github/workflows/python-publish.yml:1-29]()

---

## Standalone Executable Generation

Standalone binaries are compiled using PyInstaller through the helper script [.github/workflows/generate-executable.py:1-66](). This mechanism bridges natural language release building concepts to concrete Python script routines.

Title: "PyInstaller Packaging and Entity Mapping"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CLICommand["Standalone_CLI_Executable"]
        DynamicImport["Dynamic_Submodule_Discovery"]
        PlatformBinary["Platform_Specific_Binaries"]
    end
    
    subgraph "CodeEntitySpace"
        EntryPoint["pymobiledevice3.__main__:main"]
        ScriptFile[".github/workflows/generate-executable.py"]
        CliDir["pymobiledevice3/cli/"]
        PyI["PyInstaller.__main__.run"]
    end
    
    CLICommand --> EntryPoint
    DynamicImport --> CliDir
    CliDir --> ScriptFile
    PlatformBinary --> ScriptFile
    ScriptFile --> PyI
```
Sources: [.github/workflows/generate-executable.py:1-66]()

### Implementation Details

1. **Dynamic CLI Discovery**: Iterates over all files in `pymobiledevice3/cli/` to register hidden CLI submodules automatically [.github/workflows/generate-executable.py:28-33]().
2. **Explicit Hidden Imports**: Forces bundling of packages like `ipsw_parser`, `zeroconf`, `pyimg4`, and `readchar` [.github/workflows/generate-executable.py:34-45]().
3. **Platform-Specific Binaries**:
   - On Windows, bundles `pytun_pmd3/wintun` drivers [.github/workflows/generate-executable.py:46-52]().
   - On Unix/macOS, includes `pytun_pmd3` binaries [.github/workflows/generate-executable.py:53-59]().
4. **Single-File Output**: Generates a self-extracting single-file binary using `--onefile` [.github/workflows/generate-executable.py:44]().

Sources: [.github/workflows/generate-executable.py:1-66]()

---

## Optimization and Code Quality

### Static Typing with Pyright

Type safety is enforced using `pyright` under `standard` mode along with strict checks for unnecessary comparisons, casts, or `isinstance` checks [pyproject.toml:164-171](). Type checking runs in a dedicated GitHub Actions job on macOS (`python-app.yml` / `pyright` job) [.github/workflows/python-app.yml:63-84]().

### Security Scanning

Codebase security is monitored using CodeQL vulnerability scanning scheduled weekly and on pull requests to `master` [.github/workflows/codeql.yml:1-80]().

Sources: [pyproject.toml:164-171](), [.github/workflows/python-app.yml:63-84](), [.github/workflows/codeql.yml:1-80]()

---

# Page: Installation and Platform Requirements

# Installation and Platform Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/guides/python-api.md](docs/guides/python-api.md)
- [docs/installation.md](docs/installation.md)
- [pymobiledevice3/common.py](pymobiledevice3/common.py)
- [pymobiledevice3/osu/os_utils.py](pymobiledevice3/osu/os_utils.py)
- [pymobiledevice3/osu/posix_util.py](pymobiledevice3/osu/posix_util.py)
- [pymobiledevice3/osu/win_util.py](pymobiledevice3/osu/win_util.py)
- [tests/test_os_utils.py](tests/test_os_utils.py)

</details>



## Purpose and Scope

This document details installation procedures, system requirements, platform-specific drivers, and the underlying platform abstraction utilities (`pymobiledevice3.osu`) used across operating systems. It also documents the transport prerequisites required to communicate with iOS devices, including legacy lockdown connections and iOS 17+ tunnel-based architectures.

For information on packaging and build configuration, see [1.1 Project Structure and Build System](). For introductory CLI commands following setup, see [1.3 Quick Start Guide]().

Sources: [docs/guides/python-api.md:1-32](), [AGENTS.md:60-83]()

---

## Python Version Requirements

PyMobileDevice3 requires **Python 3.9 or higher**. The codebase is tested across Python versions 3.9 through 3.15 in CI workflows, maintaining compatibility with modern Python packaging and runtime features.

### Supported Python Versions & Features

| Python Version | Support Status | Notes |
|---------------|----------------|-------|
| `3.9` | Minimum supported | Base target for runtime annotations and compatibility [AGENTS.md:21-22]() |
| `3.10` - `3.14` | Fully supported | Primary development and testing targets |
| `3.15` | Prerelease / Lazy Imports | Exercises PEP 810 lazy-import paths (`pymobiledevice3/_lazy_imports.py`) [AGENTS.md:26-31]() |

Sources: [AGENTS.md:21-31]()

---

## Installation Methods

### Installation Decision Flow

The following diagram bridges natural language installation choices to the underlying codebase configuration and module initialization paths.

Title: "Installation Decision Flow"
```mermaid
graph TB
    subgraph "Code_Entity_Space"
        pyproject["pyproject.toml"]
        lazy["pymobiledevice3/_lazy_imports.py"]
        main_mod["pymobiledevice3/__main__"]
    end

    subgraph "Natural_Language_Space"
        Start["Start Installation"] --> PyPI_Installation["PyPI Installation"]
        Start --> Source_Installation["Source Installation"]
        
        PyPI_Installation --> PyPI_Cmd["pip install pymobiledevice3"]
        PyPI_Cmd -.->|configures| pyproject
        
        Source_Installation --> Source_Clone["git clone repository"]
        Source_Clone --> Source_Install["pip install -e .[test]"]
        Source_Install -.->|defines requirements| pyproject
        
        PyPI_Cmd --> EntryPoint["CLI Entry Point"]
        Source_Install --> EntryPoint
        EntryPoint -.->|triggers lazy imports| lazy
        EntryPoint -.->|dispatches group| main_mod
    end
```
Sources: [AGENTS.md:26-31]()

### PyPI Installation (Recommended)

To install the stable release from PyPI:

```shell
python3 -m pip install -U pymobiledevice3
```[docs/installation.md:5-7]()

### Source Installation

For development and access to unreleased features:

```shell
git clone https://github.com/doronz88/pymobiledevice3.git
cd pymobiledevice3
python3 -m pip install -U -e ".[test]"
```[docs/installation.md:9-15]()

Sources: [docs/installation.md:5-15]()

---

## Platform Abstraction Layer (`osu/`)

Operating system differences are encapsulated within the `pymobiledevice3.osu` package. The factory function `get_os_utils()` instantiates the correct subclass (`Win32`, `Darwin`, `Linux`, `Wsl`, or `Cygwin`) based on `sys.platform` [pymobiledevice3/osu/os_utils.py:37-58, 117-118]().

### OS Utilities Class Hierarchy

The relationship between the base abstraction class and platform-specific implementations is shown below, linking system names to code classes.

Title: "OS Utilities Class Hierarchy"
```mermaid
graph TD
    subgraph "Code_Entity_Space"
        OsUtils["OsUtils"]
        Posix["Posix"]
        Darwin["Darwin"]
        Linux["Linux"]
        Wsl["Wsl"]
        Win32["Win32"]
        Cygwin["Cygwin"]
        get_os_utils["get_os_utils()"]
    end

    subgraph "Natural_Language_Space"
        SysPlatform["sys.platform dispatch"]
    end

    SysPlatform -->|calls factory| get_os_utils
    get_os_utils -->|instantiates| OsUtils
    OsUtils --> Posix
    OsUtils --> Win32
    Posix --> Darwin
    Posix --> Linux
    Linux --> Wsl
    Posix --> Cygwin
```
Sources: [pymobiledevice3/osu/os_utils.py:32-118](), [pymobiledevice3/osu/posix_util.py:19-135](), [pymobiledevice3/osu/win_util.py:20-93]()

### Platform-Specific Utilities Summary

- **`Darwin` (`Posix`)**: Manages pair record paths at `/var/db/lockdown/`, defines Darwin-specific TCP keep-alive socket options (`_DARWIN_TCP_KEEPALIVE`), and uses Unix domain sockets for `usbmuxd` (`MuxConnection.USBMUXD_PIPE`) [pymobiledevice3/osu/posix_util.py:29-30, 65-85]().
- **`Linux` (`Posix`)**: Uses `/var/lib/lockdown/` (or XDG data home `$XDG_DATA_HOME/pymobiledevice3`) for pair records, configures standard Linux TCP keepalive socket flags, and handles `SUDO_USER` home resolution [pymobiledevice3/osu/posix_util.py:87-123](). Home directory creation automatically checks and corrects permissions via `chown_to_non_sudo_if_needed()` [pymobiledevice3/common.py:4-30]().
- **`Win32`**: Checks administrative membership using `win32security.CheckTokenMembership`, looks up pair records under `%ALLUSERSPROFILE%\Apple\Lockdown`, and uses loopback TCP (`127.0.0.1:27015` via `MuxConnection.ITUNES_HOST`) for usbmux connections [pymobiledevice3/osu/win_util.py:20-58]().
- **`Wsl` / `Cygwin`**: Subclass Linux/Posix behaviors while adjusting usbmux endpoints to communicate across host/guest boundaries via TCP [pymobiledevice3/osu/posix_util.py:126-135]().

Sources: [pymobiledevice3/osu/posix_util.py:19-135](), [pymobiledevice3/osu/win_util.py:20-93](), [pymobiledevice3/common.py:4-30]()

---

## Platform-Specific Requirements and System Dependencies

### System Dependency Mapping

Title: "Platform System Dependency Mapping"
```mermaid
graph TD
    subgraph "Code_Entity_Space"
        LockdownClient["LockdownClient"]
        UserspaceRsdTunnel["UserspaceRsdTunnel"]
        NativeRemotedTunnel["NativeRemotedTunnel"]
        TunneldRunner["TunneldRunner"]
        MuxConnection["MuxConnection"]
    end

    subgraph "System_Dependency_Space"
        AppleService["AppleMobileDeviceService"]
        usbmuxd["usbmuxd daemon"]
        wintun["wintun driver"]
        remotepairingd["remotepairingd service"]
        pytcp["pymobiledevice3 userspace TCP stack"]
    end

    LockdownClient -.->|requires| usbmuxd
    LockdownClient -.->|requires| AppleService
    UserspaceRsdTunnel -.->|uses| pytcp
    NativeRemotedTunnel -.->|piggybacks| remotepairingd
    TunneldRunner -.->|requires| wintun
    MuxConnection -.->|connects_to| AppleService
```
Sources: [docs/guides/python-api.md:20-30](), [AGENTS.md:66-82](), [pymobiledevice3/remote/native_tunnel.py:1-20]()

### Windows
- **Apple Mobile Device Service**: Required to supply usbmux functionality. Installing iTunes from the Microsoft Store provides this service [docs/installation.md:37-38]().
- **WSL2 Configuration**: When running inside WSL2, setting `networkingMode=mirrored` in `.wslconfig` ensures reliable connection routing [docs/installation.md:39-44]().
- **Wintun**: Kernel-level tunneling via `tunneld` requires administrative rights and the Wintun driver.

### macOS
- **Native Remoted Tunnel**: macOS (10.15+) exposes `remotepairingd` and `remoted`. `NativeRemotedTunnel` piggybacks these native services without requiring `sudo`, root privileges, or Xcode [AGENTS.md:66-71](), [docs/guides/python-api.md:24]().
- **remoted Management**: Kernel tunnels or conflicting instances may require suspending `remoted` via `stop_remoted()` to prevent device reset signals.

### Linux
- **usbmuxd**: Must be installed and running (e.g., `sudo systemctl start usbmuxd`) [docs/installation.md:48]().
- **Additional Libraries**: Recovery/DFU mode support requires `libusb`.

Sources: [docs/installation.md:33-58](), [AGENTS.md:60-83]()

---

## iOS 17+ Developer Services and Tunnel Requirements

Starting with iOS 17.0, developer and DVT services require a secure Remote Service Discovery (RSD) tunnel.

### Transport Selection Matrix

| Transport Mode | Python Entry Point / Flag | Root Required? | Target Platform / iOS Version |
| :--- | :--- | :--- | :--- |
| **Preferred Tunnel** | `PreferredRsdTunnel` | No | Auto-selects best transport [docs/guides/python-api.md:23]() |
| **Native Remoted** | `NativeRemotedTunnel` (`--native`) | No | macOS only (piggybacks `remoted`) [docs/guides/python-api.md:24]() |
| **Userspace PyTCP** | `UserspaceRsdTunnel` (`--userspace`) | No | Cross-platform in-process stack [docs/guides/python-api.md:25]() |
| **Tunneld Daemon** | `get_tunneld_devices` (`--tunnel`) | Yes (Daemon) | Shared multi-process daemon [docs/guides/python-api.md:26]() |

Sources: [docs/guides/python-api.md:20-27](), [AGENTS.md:66-82]()

---

## Verification

Verify installation and device connectivity with basic CLI commands:

```shell
# List connected devices over usbmux
pymobiledevice3 usbmux list

# Verify live system logs
pymobiledevice3 syslog live

# Check application listing
pymobiledevice3 apps list
```[docs/installation.md:21-25]()

Sources: [docs/installation.md:21-25]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.codex/skills/pymobiledevice3-device-operator/SKILL.md](.codex/skills/pymobiledevice3-device-operator/SKILL.md)
- [.codex/skills/pymobiledevice3-device-operator/references/python-scripting.md](.codex/skills/pymobiledevice3-device-operator/references/python-scripting.md)
- [.codex/skills/pymobiledevice3-device-operator/references/quick-recipes.md](.codex/skills/pymobiledevice3-device-operator/references/quick-recipes.md)
- [.codex/skills/pymobiledevice3-device-operator/references/task-map.md](.codex/skills/pymobiledevice3-device-operator/references/task-map.md)
- [.codex/skills/pymobiledevice3-device-operator/references/transport-and-safety.md](.codex/skills/pymobiledevice3-device-operator/references/transport-and-safety.md)
- [.markdownlintignore](.markdownlintignore)
- [MANIFEST.in](MANIFEST.in)
- [docs/guides/cli-recipes.md](docs/guides/cli-recipes.md)
- [docs/guides/codex-device-operator-skill.md](docs/guides/codex-device-operator-skill.md)
- [misc/claude-plugin/.claude-plugin/plugin.json](misc/claude-plugin/.claude-plugin/plugin.json)
- [misc/claude-plugin/skills/pymobiledevice3-device-operator/references/task-map.md](misc/claude-plugin/skills/pymobiledevice3-device-operator/references/task-map.md)
- [misc/claude-plugin/skills/pymobiledevice3-device-operator/references/transport-and-safety.md](misc/claude-plugin/skills/pymobiledevice3-device-operator/references/transport-and-safety.md)
- [pymobiledevice3/cli/developer/dvt/sysmon/process.py](pymobiledevice3/cli/developer/dvt/sysmon/process.py)
- [pymobiledevice3/services/dvt/instruments/activity_trace_tap.py](pymobiledevice3/services/dvt/instruments/activity_trace_tap.py)
- [pymobiledevice3/services/dvt/instruments/sysmontap.py](pymobiledevice3/services/dvt/instruments/sysmontap.py)
- [tests/cli/developer/dvt/sysmon/test_process.py](tests/cli/developer/dvt/sysmon/test_process.py)
- [tests/cli/developer/dvt/sysmon/test_process_unit.py](tests/cli/developer/dvt/sysmon/test_process_unit.py)
- [tests/cli/test_device_selection.py](tests/cli/test_device_selection.py)
- [tests/cli/test_remote.py](tests/cli/test_remote.py)
- [tests/services/test_house_arrest.py](tests/services/test_house_arrest.py)
- [tests/test_device_operator_skill.py](tests/test_device_operator_skill.py)

</details>



This page serves as the practical quick start guide for `pymobiledevice3`, detailing common operational patterns, CLI command dispatch structures, connection resolution flows, and fundamental code examples. It references supplementary documentation in `docs/guides/cli-recipes.md` and the repo-local device operator skills located under `.codex/` and `.claude/`.

Sources: [docs/guides/cli-recipes.md:1-10](), [.codex/skills/pymobiledevice3-device-operator/SKILL.md:1-15]()

---

## CLI Command Dispatch and Architecture

The CLI entry point utilizes a Typer-based command dispatch framework managed by `Pmd3TyperGroup` in `pymobiledevice3/__main__.py`. Commands are dynamically loaded into top-level groups defined in `CLI_GROUPS`.

**Diagram: Natural Language Space to Code Entity Space - CLI Dispatch**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        N1["ListUSBDevices: usbmux list"]
        N2["StreamLogs: syslog live"]
        N3["OpenAFCShell: afc shell"]
    end

    subgraph "Code_Entity_Space"
        C1["Pmd3TyperGroup: pymobiledevice3/__main__.py"]
        C2["CLI_GROUPS: pymobiledevice3/__main__.py"]
        C3["UsbmuxCli: pymobiledevice3/cli/usbmux.py"]
        C4["SyslogCli: pymobiledevice3/cli/syslog.py"]
        C5["AfcCli: pymobiledevice3/cli/afc.py"]
    end

    C1 --> C2
    C2 --> C3
    C2 --> C4
    C2 --> C5
    N1 --> C3
    N2 --> C4
    N3 --> C5
```

Sources: [pymobiledevice3/__main__.py:1-50](), [docs/guides/cli-recipes.md:10-50]()

---

## Connection Resolution and ServiceProviderDep

The library abstracts transport mechanisms through `ServiceProviderDep` defined in `pymobiledevice3/cli/cli_common.py`. This component automatically resolves whether to use a USB usbmux connection, an explicit `--rsd` endpoint, a running `tunneld` instance, or an automatic no-root tunnel (userspace or native).

**Diagram: Natural Language Space to Code Entity Space - Transport Resolution**
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        NL1["DefaultUSBConnection"]
        NL2["AutomaticNoRootTunnel"]
        NL3["ExplicitRsdEndpoint"]
    end

    subgraph "Code_Entity_Space"
        CE1["ServiceProviderDep: pymobiledevice3/cli/cli_common.py"]
        CE2["create_using_usbmux: pymobiledevice3/lockdown.py"]
        CE3["UserspaceRsdTunnel: pymobiledevice3/remote/userspace_tunnel.py"]
        CE4["RemoteServiceDiscoveryService: pymobiledevice3/services/remote_service_discovery.py"]
    end

    NL1 --> CE1
    NL2 --> CE1
    NL3 --> CE1
    CE1 --> CE2
    CE1 --> CE3
    CE1 --> CE4
```

Sources: [pymobiledevice3/cli/cli_common.py:1-50](), [.codex/skills/pymobiledevice3-device-operator/references/transport-and-safety.md:1-30]()

---

## Common CLI Operations and Recipes

Based on `docs/guides/cli-recipes.md`, common tasks are categorized into connectivity, diagnostics, file access, and backup management.

### Device Discovery and Connectivity
```shell
# List connected USB devices
pymobiledevice3 usbmux list

# Browse RemoteXPC devices over bonjour
pymobiledevice3 bonjour rsd

# Forward host port to device port
pymobiledevice3 usbmux forward 2222 22
```

### Logging and Diagnostics
```shell
# Stream all syslog entries live
pymobiledevice3 syslog live

# Filter syslog entries by subsystem/process
pymobiledevice3 syslog live -m SpringBoard

# Pull crash reports from device
pymobiledevice3 crash pull ./crash_reports
```

### Files, Apps, and Backup
```shell
# Open interactive Apple File Conduit (AFC) shell
pymobiledevice3 afc shell

# List installed applications
pymobiledevice3 apps list

# Perform full device backup
pymobiledevice3 backup2 backup --full ./backup_dir
```

Sources: [docs/guides/cli-recipes.md:10-104]()

---

## iOS 17+ Tunneling and Developer Operator Skills

For iOS 17+ devices, developer services require an RSD tunnel. The device-operator skills (`.codex/skills/pymobiledevice3-device-operator/SKILL.md` and `.codex/.../references/transport-and-safety.md`) define the correct operating pattern:

1. **Developer Mode:** Must be enabled via `amfi enable-developer-mode`.
2. **Developer Image:** Must be mounted or installed as a cryptex (`mounter auto-mount` or `cryptex auto-install`).
3. **Transport:** On iOS 17.4+, a no-root userspace or native tunnel is established automatically. Older iOS 17 versions or specific multi-process workflows rely on `tunneld`.

```shell
# Enable developer mode
pymobiledevice3 amfi enable-developer-mode

# Install developer disk image as a cryptex via cryptexd
pymobiledevice3 cryptex auto-install
```

Sources: [.codex/skills/pymobiledevice3-device-operator/SKILL.md:27-50](), [.codex/skills/pymobiledevice3-device-operator/references/transport-and-safety.md:28-50]()

---

## Python API Quick Start

When interacting with `pymobiledevice3` as a library rather than via the CLI, all operations are asynchronous and use `asyncio`.

### Basic Lockdown Script
```python
import asyncio
from pymobiledevice3.lockdown import create_using_usbmux

async def main():
    async with await create_using_usbmux() as lockdown:
        print("Device Name:", lockdown.device_name)
        print("Product Version:", lockdown.product_version)

asyncio.run(main())
```

### Userspace RSD Tunnel Script (iOS 17+)
```python
import asyncio
from pymobiledevice3.remote.userspace_tunnel import UserspaceRsdTunnel

async def main():
    async with UserspaceRsdTunnel(serial=None, autopair=True) as rsd:
        print("Connected to RSD at:", rsd.address)

asyncio.run(main())
```

Sources: [.codex/skills/pymobiledevice3-device-operator/SKILL.md:1-40]()

---

## Troubleshooting Checklist

When encountering errors during quick start operations:
1. **Connectivity Check:** Run `pymobiledevice3 usbmux list` to verify USB enumeration [docs/guides/cli-recipes.md:12-14]().
2. **Pairing Status:** Ensure the host is trusted and paired (`pymobiledevice3 lockdown info`) [.codex/skills/pymobiledevice3-device-operator/references/transport-and-safety.md:96-97]().
3. **Developer Prerequisites:** Verify Developer Mode and DDI/cryptex status before assuming a code defect [.codex/skills/pymobiledevice3-device-operator/references/transport-and-safety.md:28-50]().
4. **Syslog Investigation:** Reproduce opaque errors while monitoring `pymobiledevice3 syslog live` for device-side daemon logs [.codex/skills/pymobiledevice3-device-operator/references/transport-and-safety.md:87-93]().

Sources: [docs/guides/cli-recipes.md:12-14](), [.codex/skills/pymobiledevice3-device-operator/references/transport-and-safety.md:28-97]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/markdown-lint.yml](.github/workflows/markdown-lint.yml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/guides/writing-commands-with-service-provider.md](docs/guides/writing-commands-with-service-provider.md)
- [docs/index.md](docs/index.md)
- [markdownlint-config.json](markdownlint-config.json)
- [misc/RemoteXPC.md](misc/RemoteXPC.md)
- [misc/pyinstaller.md](misc/pyinstaller.md)
- [misc/understanding_idevice_protocol_layers.md](misc/understanding_idevice_protocol_layers.md)
- [pymobiledevice3/cli/lockdown.py](pymobiledevice3/cli/lockdown.py)
- [pymobiledevice3/lockdown.py](pymobiledevice3/lockdown.py)
- [pymobiledevice3/service_connection.py](pymobiledevice3/service_connection.py)
- [pymobiledevice3/tcp_forwarder.py](pymobiledevice3/tcp_forwarder.py)
- [pymobiledevice3/usbmux.py](pymobiledevice3/usbmux.py)
- [tests/test_service_connection.py](tests/test_service_connection.py)

</details>



This page describes the foundational components that underpin all device communication in `pymobiledevice3`: how connections are established, how the protocol layers are structured, and how the service abstraction model lets individual service implementations remain independent of transport details [pymobiledevice3/lockdown.py:92-108](), [pymobiledevice3/service_connection.py:100-134]().

For in-depth treatment of specific subsystems, see the child pages:
- [LockdownClient and Device Connection](#2.1) — Detail LockdownClient, factory functions, get/set value operations, TcpLockdownClient, and connection lifecycle.
- [ServiceConnection and Protocol Layer](#2.2) — Explain ServiceConnection socket abstraction, plist serialization, SSL/TLS upgrade, async stream interface, and LockdownService base classes.
- [Pairing and Certificate Management](#2.3) — Describe pairing, certificate generation via ca.py, pair record storage (pair_records.py), SSL session establishment, and supervised pairing.
- [USBMux Protocol and Device Discovery](#2.4) — Document usbmuxd protocol, Binary vs Plist mux connections, device enumeration, MuxDevice, Bonjour discovery, and TCP forwarding.
- [CLI Framework and Command Dispatch](#2.5) — Explain the Typer-based CLI, Pmd3TyperGroup lazy loading, CLI_GROUPS, dependency injection via ServiceProviderDep, environment variables, and JSON output.
- [Exception Handling and Connection Recovery](#2.6) — Detail the exception hierarchy, automatic reconnection, RSDRequiredError auto-tunneling, darwin errno mapping, and invoke_cli_with_error_handling.

---

## Protocol Stack Overview

iOS communication in `pymobiledevice3` is organized as a layered stack. Each layer depends on the abstraction provided by the one below it. Traditional devices use `usbmuxd` over USB, while modern iOS (17+) and Wi-Fi connections utilize RemoteXPC/QUIC or direct TCP/IP tunnels [misc/understanding_idevice_protocol_layers.md:13-36](), [misc/RemoteXPC.md:17-28]().

### Protocol Stack Layering

```mermaid
---
title: "Protocol Stack Layering"
---
graph TD
    subgraph "Application_Layer"
        TyperCommands["TyperCommands"] -- "pymobiledevice3/cli/*" --> LockdownClientDep["LockdownClientDep"]
    end

    subgraph "Provider_Layer"
        LockdownClient["LockdownClient"] -- "pymobiledevice3/lockdown.py" --> LockdownServiceProvider["LockdownServiceProvider"]
    end

    subgraph "Transport_Layer"
        ServiceConnection["ServiceConnection"] -- "pymobiledevice3/service_connection.py" --> SocketWrapper["SocketWrapper"]
    end

    subgraph "Multiplexing_Layer"
        PlistMuxConnection["PlistMuxConnection"] -- "pymobiledevice3/usbmux.py" --> MuxConnection["MuxConnection"]
        BinaryMuxConnection["BinaryMuxConnection"] -- "pymobiledevice3/usbmux.py" --> USBMUXD_Socket["USBMUXD_Socket"]
    end

    subgraph "Physical_Network"
        iOS_Device["iOS_Device"] -- "port 62078" --> lockdownd["lockdownd"]
    end

    TyperCommands --> LockdownClient
    LockdownClient --> ServiceConnection
    ServiceConnection --> MuxConnection
    MuxConnection --> USBMUXD_Socket
    USBMux_Socket --> iOS_Device
```

Sources: [pymobiledevice3/lockdown.py:92-105](), [pymobiledevice3/service_connection.py:100-134](), [pymobiledevice3/usbmux.py:154-170]()

---

## 2.1 LockdownClient and Device Connection

The `LockdownClient` class defined in `pymobiledevice3/lockdown.py` acts as the primary gateway to the iOS `lockdownd` daemon running on TCP port `62078` [pymobiledevice3/lockdown.py:92-147](). It manages device value queries, pairing state, secure SSL session establishment, and spawning on-device services. 

Concrete subclasses and factory methods such as `create_using_usbmux`, `create_using_tcp`, and `create` initialize the underlying transport and perform initial handshakes [pymobiledevice3/lockdown.py:97-170]().

For details, see [LockdownClient and Device Connection](#2.1).

Sources: [pymobiledevice3/lockdown.py:92-170]()

---

## 2.2 ServiceConnection and Protocol Layer

The `ServiceConnection` class in `pymobiledevice3/service_connection.py` provides an asynchronous wrapper around raw sockets, handling length-prefixed Plist serialization via `build_plist` and `parse_plist`, as well as TLS upgrades for encrypted communication [pymobiledevice3/service_connection.py:49-134](). It abstracts away socket details, allowing higher-level service classes to transmit structured configuration dictionaries and binary streams reliably.

### Transport and Service Abstraction Mapping

```mermaid
---
title: "Transport and Service Abstraction Mapping"
---
graph TD
    subgraph "CodeEntitySpace"
        ServiceConnectionEntity["ServiceConnection"] -- "pymobiledevice3/service_connection.py" --> BuildPlist["build_plist"]
        ServiceConnectionEntity --> ParsePlist["parse_plist"]
        LockdownServiceProviderEntity["LockdownServiceProvider"] -- "pymobiledevice3/lockdown_service_provider.py" --> LockdownClientEntity["LockdownClient"]
        TcpForwarderBaseEntity["TcpForwarderBase"] -- "pymobiledevice3/tcp_forwarder.py" --> UsbmuxTcpForwarderEntity["UsbmuxTcpForwarder"]
    end

    subgraph "NaturalLanguageSpace"
        SocketAbstraction["SocketAbstraction"] --> ServiceConnectionEntity
        PlistSerialization["PlistSerialization"] --> BuildPlist
        DeviceServiceProvider["DeviceServiceProvider"] --> LockdownServiceProviderEntity
    end

    SocketAbstraction --> ServiceConnectionEntity
    PlistSerialization --> BuildPlist
```

Sources: [pymobiledevice3/service_connection.py:49-134](), [pymobiledevice3/lockdown.py:92-105](), [pymobiledevice3/tcp_forwarder.py:12-33]()

For details, see [ServiceConnection and Protocol Layer](#2.2).

Sources: [pymobiledevice3/service_connection.py:49-134]()

---

## 2.3 Pairing and Certificate Management

Device pairing establishes a trusted cryptographic relationship between the host workstation and the iOS device. Certificates are generated via `pymobiledevice3/ca.py`, pair records are stored and managed through `pymobiledevice3/pair_records.py`, and supervised pairing workflows are supported via dedicated lockdown commands [pymobiledevice3/ca.py:31-31](), [pymobiledevice3/pair_records.py:61-65](), [pymobiledevice3/cli/lockdown.py:112-123]().

For details, see [Pairing and Certificate Management](#2.3).

Sources: [pymobiledevice3/ca.py:31-31](), [pymobiledevice3/pair_records.py:61-65](), [pymobiledevice3/cli/lockdown.py:112-123]()

---

## 2.4 USBMux Protocol and Device Discovery

The multiplexing layer implemented in `pymobiledevice3/usbmux.py` handles communication with the system `usbmuxd` daemon over Unix domain sockets or TCP pipes, supporting both legacy `BinaryMuxConnection` and modern `PlistMuxConnection` protocols to enumerate devices via `MuxDevice` and forward ports [pymobiledevice3/usbmux.py:44-207]().

For details, see [USBMux Protocol and Device Discovery](#2.4).

Sources: [pymobiledevice3/usbmux.py:44-207]()

---

## 2.5 CLI Framework and Command Dispatch

The command-line interface is built using `Typer` and `typer_injector` in `pymobiledevice3/cli/`, utilizing lazy command loading via `Pmd3TyperGroup` and automatic dependency injection (such as `ServiceProviderDep`) to supply initialized clients to commands [pymobiledevice3/cli/lockdown.py:12-67]().

For details, see [CLI Framework and Command Dispatch](#2.5).

Sources: [pymobiledevice3/cli/lockdown.py:12-67]()

---

## 2.6 Exception Handling and Connection Recovery

Errors across the library are structured around a hierarchy rooted at `PyMobileDevice3Exception`, enabling precise error handling for usbmux failures, lockdown errors, and abrupt connection terminations, alongside automatic reconnection routines [pymobiledevice3/exceptions.py:33-57](), [pymobiledevice3/service_connection.py:14-19]().

For details, see [Exception Handling and Connection Recovery](#2.6).

Sources: [pymobiledevice3/exceptions.py:33-57](), [pymobiledevice3/service_connection.py:14-19]()

---

# Page: LockdownClient and Device Connection

# LockdownClient and Device Connection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/cli/lockdown.py](pymobiledevice3/cli/lockdown.py)
- [pymobiledevice3/lockdown.py](pymobiledevice3/lockdown.py)
- [pymobiledevice3/service_connection.py](pymobiledevice3/service_connection.py)
- [pymobiledevice3/tcp_forwarder.py](pymobiledevice3/tcp_forwarder.py)
- [pymobiledevice3/usbmux.py](pymobiledevice3/usbmux.py)
- [tests/services/test_lockdown.py](tests/services/test_lockdown.py)
- [tests/test_service_connection.py](tests/test_service_connection.py)

</details>



## Purpose and Scope

This document details the `LockdownClient` class hierarchy, factory functions, get/set value operations, `TcpLockdownClient`, and the connection lifecycle within `pymobiledevice3`. The `LockdownClient` acts as the core client interface to the iOS `lockdownd` daemon, managing device pairing, session establishment with optional SSL, and starting specialized device services across USB, TCP, and remote transports.

For protocol-level service connections and stream management, see [2.2 ServiceConnection and Protocol Layer](). For pairing records and certificate generation, see [2.3 Pairing and Certificate Management](). For usbmux protocol details, see [2.4 USBMux Protocol and Device Discovery]().

Sources: [pymobiledevice3/lockdown.py:92-105]()

---

## LockdownClient Class Hierarchy

The `LockdownClient` is an abstract base class that inherits from `LockdownServiceProvider` [pymobiledevice3/lockdown.py:92-95](). Concrete subclasses implement transport-specific socket creation via `create_service_connection` while sharing common device interaction logic.

### Natural Language to Code Entity Space: Lockdown Hierarchy

The following diagram maps logical connection types to their respective codebase classes and factory entry points.

```mermaid
graph TD
    subgraph "Logical Connection Types"
        USB["USBConnection"]
        NET["NetworkConnection"]
        REMOTE["RemoteTunnel"]
    end

    subgraph "Code Entity Space"
        LC["LockdownClient"]
        ULC["UsbmuxLockdownClient"]
        PULC["PlistUsbmuxLockdownClient"]
        TLC["TcpLockdownClient"]
        RLC["RemoteLockdownClient"]
        
        LC_CREATE["LockdownClient.create"]
        SP["LockdownServiceProvider"]
    end

    USB --> PULC
    USB --> ULC
    NET --> TLC
    REMOTE --> RLC

    LC --> SP
    PULC --> ULC
    ULC --> LC
    TLC --> LC
    RLC --> LC
    
    LC_CREATE --> LC
```
Sources: [pymobiledevice3/lockdown.py:92-169]()

### Subclass Overview

| Class | Transport Type | Pairing Support | Role and Implementation |
|-------|----------------|-----------------|-------------------------|
| `UsbmuxLockdownClient` | USB via usbmuxd | Yes | Standard USB connection using binary usbmux protocol [pymobiledevice3/lockdown.py:726-757](). |
| `PlistUsbmuxLockdownClient` | USB via plist usbmux | Yes | Modern usbmuxd connection using plist usbmux protocol [pymobiledevice3/lockdown.py:760-783](). |
| `TcpLockdownClient` | Direct TCP/IP | Yes | WiFi-connected devices using direct TCP sockets [pymobiledevice3/lockdown.py:786-807](). |
| `RemoteLockdownClient` | RemoteXPC tunnel | No | iOS 17.0+ tunnel services where pairing is handled at the tunnel layer [pymobiledevice3/lockdown.py:809-851](). |

Sources: [pymobiledevice3/lockdown.py:726-851]()

---

## Factory Functions and Connection Lifecycle

The lockdown module provides factory functions that construct the correct `LockdownClient` subclass based on the underlying transport mechanism and protocol version.

### USB Connection via USBMux

The `create_using_usbmux()` factory function establishes communication through the usbmuxd daemon [pymobiledevice3/lockdown.py:853-912](). It inspects the usbmuxd capability to choose between binary and plist communication via `MuxConnection.create()` [pymobiledevice3/usbmux.py:188-206]().

### Diagram: USB Lockdown Connection Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Factory as "create_using_usbmux"
    participant Mux as "MuxConnection"
    participant Client as "PlistUsbmuxLockdownClient"
    participant Device as "lockdownd"

    App->>Factory: "UDID, port"
    Factory->>Mux: "create(usbmux_address)"
    Mux-->>Factory: "PlistMuxConnection instance"
    Factory->>Client: "create(ServiceConnection)"
    Client->>Device: "_initialize()"
    Client->>Device: "_handle_autopair()"
    Device-->>Client: "SessionID"
    Client-->>App: "LockdownClient instance"
```
Sources: [pymobiledevice3/lockdown.py:853-912](), [pymobiledevice3/usbmux.py:188-206]()

### TCP Connection (`TcpLockdownClient`)

The `create_using_tcp()` factory connects directly to a device IP address and port [pymobiledevice3/lockdown.py:937-982](). This is used for wireless device connections.
* **Requirements**: The device must have network connections enabled via `EnableWifiConnections` in the `com.apple.mobile.wireless_lockdown` domain [pymobiledevice3/lockdown.py:940-940]().
* **Implementation**: Uses `ServiceConnection.create_using_tcp()` to build the underlying network stream [pymobiledevice3/service_connection.py:136-168]().

Sources: [pymobiledevice3/lockdown.py:937-982](), [pymobiledevice3/service_connection.py:136-168]()

---

## Session Initialization and Authentication

Once the socket connection is established, `LockdownClient._initialize()` executes the initial handshake [pymobiledevice3/lockdown.py:201-220]():
1. **QueryType**: Sends a request to verify the lockdownd service identifier `com.apple.mobile.lockdown` [pymobiledevice3/lockdown.py:206-209]().
2. **GetValue**: Retrieves all system values from the device and populates `self.all_values` [pymobiledevice3/lockdown.py:216-216]().

### Pairing and SSL Handshake

The `validate_pairing()` method manages session validation and optional SSL/TLS upgrading [pymobiledevice3/lockdown.py:387-430]():
* **Fetch Record**: Locates the host pairing record in the local cache folder or via usbmuxd [pymobiledevice3/lockdown.py:390-391]().
* **StartSession**: Transmits the `HostID` and `SystemBUID` to establish an active session ID [pymobiledevice3/lockdown.py:408-409]().
* **SSL Upgrade**: If `EnableSessionSSL` is active, upgrades the connection to TLS using client certificates via `ServiceConnection.start_ssl()` [pymobiledevice3/lockdown.py:416-427](), [pymobiledevice3/service_connection.py:272-305]().

Sources: [pymobiledevice3/lockdown.py:201-220](), [pymobiledevice3/lockdown.py:387-430](), [pymobiledevice3/service_connection.py:272-305]()

---

## Get, Set, and Remove Value Operations

`LockdownClient` exposes methods to query and modify device properties managed by `lockdownd`.

* **`get_value(domain, key)`**: Requests a value from a specific domain and key [pymobiledevice3/lockdown.py:552-565](). If neither domain nor key is specified, returns all values.
* **`set_value(value, domain, key)`**: Writes a value to the device configuration database [pymobiledevice3/lockdown.py:567-578]().
* **`remove_value(domain, key)`**: Deletes a configuration key-value pair [pymobiledevice3/lockdown.py:580-588]().

CLI integration for these operations is provided in the `lockdown` command group (`info`, `get`, `set`, `remove`) [pymobiledevice3/cli/lockdown.py:64-96]().

Sources: [pymobiledevice3/lockdown.py:552-588](), [pymobiledevice3/cli/lockdown.py:64-96]()

---

## Service Management

`LockdownClient` implements `LockdownServiceProvider` to start auxiliary on-device services [pymobiledevice3/lockdown.py:92-95]().

* **`start_lockdown_service(name)`**: Sends a `StartService` request to `lockdownd`, receives an assigned port, and opens a new `ServiceConnection` to that port [pymobiledevice3/lockdown.py:590-610]().
* **SSL Security**: If the service requires SSL (`EnableServiceSSL`), the connection is automatically wrapped with TLS using the pairing credentials [pymobiledevice3/lockdown.py:615-621]().

Sources: [pymobiledevice3/lockdown.py:590-621]()

---

## Connection Recovery

When connections drop due to inactivity or network disruptions, `_reestablish_connection()` automates recovery [pymobiledevice3/lockdown.py:707-723]().

### Diagram: Lockdown Connection Recovery Flow (Code Entity Space)

```mermaid
graph TD
    subgraph "Execution Boundary"
        CALL["APICall"]
        ERR["CatchConnectionError"]
    end

    subgraph "Recovery Logic Space"
        RECON["_reestablish_connection"]
        CLOSE["close"]
        NEW["create_service_connection"]
        VALID["validate_pairing"]
        RETRY["RetryCall"]
    end

    CALL --> ERR
    ERR --> RECON
    RECON --> CLOSE
    CLOSE --> NEW
    NEW --> VALID
    VALID --> RETRY
```
Sources: [pymobiledevice3/lockdown.py:707-723](), [pymobiledevice3/service_connection.py:14-18]()

---

# Page: ServiceConnection and Protocol Layer

# ServiceConnection and Protocol Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/cli/lockdown.py](pymobiledevice3/cli/lockdown.py)
- [pymobiledevice3/lockdown.py](pymobiledevice3/lockdown.py)
- [pymobiledevice3/lockdown_service_provider.py](pymobiledevice3/lockdown_service_provider.py)
- [pymobiledevice3/remote/remote_service_discovery.py](pymobiledevice3/remote/remote_service_discovery.py)
- [pymobiledevice3/remote/remotexpc.py](pymobiledevice3/remote/remotexpc.py)
- [pymobiledevice3/remote/xpc_message.py](pymobiledevice3/remote/xpc_message.py)
- [pymobiledevice3/service_connection.py](pymobiledevice3/service_connection.py)
- [pymobiledevice3/services/heartbeat.py](pymobiledevice3/services/heartbeat.py)
- [pymobiledevice3/services/lockdown_service.py](pymobiledevice3/services/lockdown_service.py)
- [pymobiledevice3/tcp_forwarder.py](pymobiledevice3/tcp_forwarder.py)
- [pymobiledevice3/usbmux.py](pymobiledevice3/usbmux.py)
- [tests/test_remotexpc.py](tests/test_remotexpc.py)
- [tests/test_service_connection.py](tests/test_service_connection.py)

</details>



## Purpose and Scope

This document details the `ServiceConnection` class (`[pymobiledevice3/service_connection.py:100-134]()`) and the underlying protocol layer used for communicating with iOS device services in `pymobiledevice3`. `ServiceConnection` provides the foundational I/O primitives for all device communication, handling asynchronous stream management, length-prefixed plist serialization, SSL/TLS upgrades, and transaction locking. It also covers the `LockdownServiceProvider` base interface (`[pymobiledevice3/lockdown_service_provider.py:10-18]()`) and lazy connection proxies that build upon these protocol primitives.

For information about the higher-level `LockdownClient` that uses `ServiceConnection`, see [LockdownClient and Device Connection](2.1). For details on the underlying usbmux transport, see [USBMux Protocol and Device Discovery](2.4).

Sources: `[pymobiledevice3/service_connection.py:100-134]()`, `[pymobiledevice3/lockdown_service_provider.py:10-18]()`

---

## Architecture Overview

`ServiceConnection` acts as the protocol and transport abstraction layer between high-level service implementations and raw socket communication. It supports direct TCP connections, usbmux-multiplexed USB connections, and in-process relay stacks.

### Layer Position and Code Mapping

```mermaid
graph TB
    subgraph "ServiceLayer"
        LockdownServiceProvider["LockdownServiceProvider<br/>[pymobiledevice3/lockdown_service_provider.py:10]"]
    end
    
    subgraph "ProtocolAbstraction"
        ServiceConnection["ServiceConnection<br/>[pymobiledevice3/service_connection.py:100]"]
        AsyncStreams["asyncio.StreamReader / asyncio.StreamWriter"]
        Socket["socket.socket"]
    end
    
    subgraph "TransportOptions"
        TCP["create_using_tcp<br/>[pymobiledevice3/service_connection.py:136]"]
        USBMux["create_using_usbmux<br/>[pymobiledevice3/service_connection.py:173]"]
    end
    
    LockdownServiceProvider -->|"uses"| ServiceConnection
    ServiceConnection -->|"wraps"| Socket
    ServiceConnection -->|"manages"| AsyncStreams
    TCP -->|"creates"| Socket
    USBMux -->|"creates"| Socket
    
    AsyncStreams -.->|"bound to"| Socket
```

Sources: `[pymobiledevice3/service_connection.py:100-134]()`, `[pymobiledevice3/service_connection.py:136-185]()`, `[pymobiledevice3/lockdown_service_provider.py:10-18]()`

### Core Responsibilities

| Responsibility | Methods | Description |
|----------------|---------|-------------|
| **Connection Creation** | `create_using_tcp()`, `create_using_usbmux()` | Factory methods for establishing TCP and usbmux-backed service sockets `[pymobiledevice3/service_connection.py:136-185]()`. |
| **Plist Protocol** | `build_plist()`, `parse_plist()`, `send_plist()`, `recv_plist()` | Apple property list serialization with length-prefacing and robust Expat error recovery `[pymobiledevice3/service_connection.py:49-84]()`. |
| **SSL/TLS Upgrade** | `ssl_start()`, `create_ssl_context()` | In-place TLS upgrade supporting legacy iOS ciphers and versions `[pymobiledevice3/service_connection.py:366-454]()`. |
| **Async I/O** | `sendall()`, `recvall()`, `recv_any()` | Non-blocking stream operations over `asyncio` `[pymobiledevice3/service_connection.py:289-354]()`. |
| **Transaction Serialization** | `_transaction_lock` | Mutex ensuring atomic send-receive pairs in shared connection scenarios `[pymobiledevice3/service_connection.py:133]()`. |

Sources: `[pymobiledevice3/service_connection.py:49-185]()`, `[pymobiledevice3/service_connection.py:366-484]()`

---

## Connection Creation and Initialization

### Factory Methods and Data Flow

```mermaid
graph LR
    subgraph "ConnectionCreation"
        create_using_tcp["ServiceConnection.create_using_tcp<br/>[pymobiledevice3/service_connection.py:136]"]
        create_using_usbmux["ServiceConnection.create_using_usbmux<br/>[pymobiledevice3/service_connection.py:173]"]
    end
    
    subgraph "Initialization"
        asyncio_open["asyncio.open_connection"]
        select_device["usbmux.select_device<br/>[pymobiledevice3/usbmux.py:159]"]
        mux_connect["MuxDevice.connect<br/>[pymobiledevice3/usbmux.py:134]"]
    end
    
    subgraph "Result"
        SC_TCP["ServiceConnection<br/>reader/writer"]
        SC_USB["ServiceConnection<br/>mux_device"]
    end
    
    create_using_tcp --> asyncio_open
    asyncio_open --> SC_TCP
    
    create_using_usbmux --> select_device
    select_device --> mux_connect
    mux_connect --> SC_USB
```

Sources: `[pymobiledevice3/service_connection.py:136-185]()`, `[pymobiledevice3/usbmux.py:134-165]()`

#### TCP Connection Creation
The `create_using_tcp()` method establishes direct network sockets:
- Uses `asyncio.open_connection()` or an injected custom dialer to create reader and writer streams `[pymobiledevice3/service_connection.py:156-157]()`.
- Extracts the underlying socket for TCP keep-alive configuration via `OSUTIL.set_keepalive()` `[pymobiledevice3/service_connection.py:159-163]()`.
- Ensures cleanup of the writer stream if setup fails mid-flight `[pymobiledevice3/service_connection.py:165-168]()`.

#### USBMux Connection Creation
The `create_using_usbmux()` method targets devices attached via usbmuxd:
- Resolves the device via `select_device()` matching against a UDID and connection type `[pymobiledevice3/usbmux.py:159-161]()`.
- Opens a socket to the target service port through `MuxDevice.connect()` `[pymobiledevice3/usbmux.py:134-140]()`.

Sources: `[pymobiledevice3/service_connection.py:136-185]()`, `[pymobiledevice3/usbmux.py:134-165]()`

### Lazy Stream Initialization
`ServiceConnection` instances can be initialized with a raw socket while deferring `asyncio.StreamReader` and `StreamWriter` creation via `_ensure_started()` `[pymobiledevice3/service_connection.py:111-130]()`. A shared `_start_future` avoids duplicate startup coroutine interleaving during concurrent access `[pymobiledevice3/service_connection.py:127-129]()`.

Sources: `[pymobiledevice3/service_connection.py:111-130]()`

---

## Plist Protocol and Serialization

### Message Format
Lockdown services communicate using length-prefixed plist structures:

```mermaid
graph LR
    subgraph "WireFormat"
        Length["4-byte Length<br/>big-endian uint32"]
        Payload["Plist Payload<br/>XML or Binary"]
    end
    
    subgraph "DataStructure"
        Dict["PlistDict / dict"]
    end
    
    Length --> Payload
    Payload --> Dict
```

- **Length Prefix:** 4 bytes representing the payload length as a big-endian unsigned integer (`">L"`) `[pymobiledevice3/service_connection.py:61]()`.
- **Payload:** Serialized plist byte string (XML or binary) `[pymobiledevice3/service_connection.py:60]()`.

Sources: `[pymobiledevice3/service_connection.py:49-62]()`

### Serialization Functions
- `build_plist(d, endianity=">", fmt=plistlib.FMT_XML)`: Serializes a dictionary using `plistlib.dumps()` and prefixes it with its length `[pymobiledevice3/service_connection.py:49-62]()`.
- `parse_plist(payload)`: Loads a plist payload via `plistlib.loads()`. If an `xml.parsers.expat.ExpatError` occurs due to control characters, it filters out invalid tokens (preserving tabs, newlines, and printable characters `>= 0x20`) and retries parsing before raising a `PyMobileDevice3Exception` `[pymobiledevice3/service_connection.py:65-84]()`.

Sources: `[pymobiledevice3/service_connection.py:49-84]()`

---

## SSL/TLS Upgrade Mechanism

### SSL Context and Handshake

`ServiceConnection` supports upgrading plaintext sockets to TLS to secure sessions with lockdownd and other services:

```mermaid
graph TB
    create_ssl_context["ServiceConnection.create_ssl_context"]
    
    subgraph "ContextSettings"
        protocol["PROTOCOL_TLS_CLIENT"]
        min_version["min_ssl_proto<br/>TLSv1.2"]
        max_version["max_ssl_proto<br/>TLSv1.3"]
        ciphers["Cipher Suite<br/>ALL:!aNULL:!eNULL"]
        legacy["OP_LEGACY_SERVER_CONNECT<br/>option 0x4"]
        no_verify["check_hostname=False<br/>verify_mode=CERT_NONE"]
    end
    
    create_ssl_context --> protocol
    create_ssl_context --> min_version
    create_ssl_context --> max_version
    create_ssl_context --> ciphers
    create_ssl_context --> legacy
    create_ssl_context --> no_verify
```

- **Legacy Compatibility:** Configures cipher suites with `ALL:!aNULL:!eNULL` and sets `OP_LEGACY_SERVER_CONNECT` (`0x4`) to support older iOS device system daemons `[pymobiledevice3/service_connection.py:375-380]()`.
- **Verification Bypass:** Disables host and certificate verification (`check_hostname=False`, `verify_mode=ssl.CERT_NONE`) since iOS device certificates are self-signed and verified via pair records `[pymobiledevice3/service_connection.py:370-371]()`.

Sources: `[pymobiledevice3/service_connection.py:366-385]()`

---

## Async Stream Interface and Transaction Locking

### Stream Operations
- `sendall(payload)`: Writes bytes through the `StreamWriter` and invokes `writer.drain()` `[pymobiledevice3/service_connection.py:343-354]()`.
- `recvall(size)`: Reads an exact number of bytes via `reader.readexactly()` `[pymobiledevice3/service_connection.py:289-298]()`.
- `send_recv_plist(d)`: Acquires `self._transaction_lock` to execute atomic send and receive transactions, preventing interleaving when multiple coroutines share a single connection `[pymobiledevice3/service_connection.py:133, 477-484]()`.

### Teardown Robustness
The helper `close_stream_writer(writer)` attempts a graceful shutdown with a default 1-second timeout (`CLOSE_STREAM_WRITER_DEFAULT_TIMEOUT_SECONDS`). If `writer.wait_closed()` hangs, it aborts the underlying transport via `writer.transport.abort()` to prevent socket leaks `[pymobiledevice3/service_connection.py:30, 86-98]()`.

Sources: `[pymobiledevice3/service_connection.py:30-30]`, `[pymobiledevice3/service_connection.py:86-98]()`, `[pymobiledevice3/service_connection.py:289-354]`, `[pymobiledevice3/service_connection.py:477-484]()`

---

## LockdownServiceProvider and Service Abstractions

### Base Interface Architecture
Services wrapping specific device endpoints inherit from or implement `LockdownServiceProvider` (`[pymobiledevice3/lockdown_service_provider.py:10-18]()`), which defines core capabilities such as querying device values, managing localization, and starting lockdown services via `start_lockdown_service()` (`[pymobiledevice3/lockdown_service_provider.py:118-120]()`).

```mermaid
graph TB
    Provider["LockdownServiceProvider<br/>[pymobiledevice3/lockdown_service_provider.py:10]"]
    StartService["start_lockdown_service<br/>[pymobiledevice3/lockdown_service_provider.py:118]"]
    DevService["start_lockdown_developer_service<br/>[pymobiledevice3/lockdown_service_provider.py:147]"]
    Conn["ServiceConnection<br/>[pymobiledevice3/service_connection.py:100]"]
    
    Provider --> StartService
    Provider --> DevService
    StartService --> Conn
    DevService -->|wraps| StartService
```

Sources: `[pymobiledevice3/lockdown_service_provider.py:10-156]()`

- **Interface Contract:** Subclasses must implement methods for starting services (`start_lockdown_service`), creating low-level service connections (`create_service_connection`), and retrieving system attributes (`product_version`, `ecid`) `[pymobiledevice3/lockdown_service_provider.py:19-130]()`.
- **Developer Services:** `start_lockdown_developer_service()` wraps standard service startup to log descriptive troubleshooting hints if a developer disk image is missing (`[pymobiledevice3/lockdown_service_provider.py:147-156]()`).

Sources: `[pymobiledevice3/lockdown_service_provider.py:10-156]()`

---

# Page: Pairing and Certificate Management

# Pairing and Certificate Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/plugin-skill-sync.yml](.github/workflows/plugin-skill-sync.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [misc/claude-plugin/skills/pymobiledevice3-device-operator/SKILL.md](misc/claude-plugin/skills/pymobiledevice3-device-operator/SKILL.md)
- [misc/claude-plugin/skills/pymobiledevice3-device-operator/agents/openai.yaml](misc/claude-plugin/skills/pymobiledevice3-device-operator/agents/openai.yaml)
- [misc/claude-plugin/skills/pymobiledevice3-device-operator/references/python-scripting.md](misc/claude-plugin/skills/pymobiledevice3-device-operator/references/python-scripting.md)
- [misc/claude-plugin/skills/pymobiledevice3-device-operator/references/quick-recipes.md](misc/claude-plugin/skills/pymobiledevice3-device-operator/references/quick-recipes.md)
- [misc/claude-plugin/sync_skill.py](misc/claude-plugin/sync_skill.py)
- [pymobiledevice3/ca.py](pymobiledevice3/ca.py)
- [pymobiledevice3/pair_records.py](pymobiledevice3/pair_records.py)

</details>



This page documents the technical implementation of device pairing, X.509 certificate generation, and pair record management within PyMobileDevice3. It covers the cryptographic logic for establishing trust between a host and an iOS device via the `lockdownd` daemon, the certificate chain architecture, and the persistent storage layer for handling pair records.

Sources: [pymobiledevice3/ca.py:1-188](), [pymobiledevice3/pair_records.py:1-174]()

---

## Overview of Pairing and Trust

Pairing is the fundamental cryptographic handshake that binds a host machine to an iOS device, allowing secure, authenticated communication over lockdown services. Once a device is paired, subsequent connections can be upgraded to encrypted SSL/TLS sessions using the credentials stored in the pair record.

PyMobileDevice3 interacts with three primary pairing mechanisms:
1.  **Standard USB Pairing**: Interactive pairing initiated through `lockdownd`, requiring user authorization ("Trust") on the device screen.
2.  **Supervised Pairing**: Automated or enterprise pairing workflows utilizing supervision certificates and keybags.
3.  **Remote Pairing (iOS 17+)**: Secure Remote Pairing (SRP)-based flows for network-connected devices, frequently combined with Bonjour discovery and RSD (Remote Service Discovery).

Sources: [pymobiledevice3/ca.py:1-188](), [pymobiledevice3/pair_records.py:1-174]()

---

## Certificate Generation (`ca.py`)

The `pymobiledevice3/ca.py` module implements the X.509 certificate generation routines necessary to satisfy Apple's lockdown requirements, mirroring the behavior of `libimobiledevice` (`idevicepair`).

### The Pairing Certificate Chain

During pairing, a three-tier certificate hierarchy is constructed using empty Distinguished Names (`x509.Name([])`) and serial number `1` [pymobiledevice3/ca.py:13-13](), [pymobiledevice3/ca.py:79-86]():

| Certificate | Entity | Role / Constraints | Source |
| :--- | :--- | :--- | :--- |
| **Root CA** | Host | Self-signed trust anchor with `BasicConstraints(ca=True)` (critical). | [pymobiledevice3/ca.py:66-93]() |
| **Host Certificate** | Host | Leaf certificate identifying the host with `KeyUsage(digital_signature, key_encipherment)` (critical). | [pymobiledevice3/ca.py:95-144]() |
| **Device Certificate** | Device | Leaf certificate containing the device's public key, signed by the root CA. | [pymobiledevice3/ca.py:146-188]() |

**Code Entity Space: Certificate Generation Pipeline**

```mermaid
graph TD
    subgraph "pymobiledevice3/ca.py"
        SelectHash["select_hash_algorithm"]
        ValidBounds["get_validity_bounds"]
        BuildRoot["build_root_certificate"]
        BuildHost["build_host_certificate"]
        BuildDevice["build_device_certificate"]
        SerializeCert["serialize_cert_pem"]
        SerializeKey["serialize_private_key_pkcs8_pem"]
    end

    SelectHash -->|"alg (SHA-1 or SHA-256)"| BuildRoot
    ValidBounds -->|"not_before, not_after"| BuildRoot
    ValidBounds -->|"not_before, not_after"| BuildHost
    ValidBounds -->|"not_before, not_after"| BuildDevice
    
    BuildRoot -->|"root_key, alg"| RootCert["Root CA Certificate"]
    RootCert -->|"root_cert, root_key, alg"| BuildHost
    RootCert -->|"root_cert, root_key, alg"| BuildDevice
    
    BuildRoot -->|"BasicConstraints CA:TRUE"| ExtRoot["Root Extension"]
    BuildHost -->|"KeyUsage digitalSignature"| ExtHost["Host Extension"]
    BuildDevice -->|"SubjectKeyIdentifier"| ExtDev["Device Extension"]

    RootCert --> SerializeCert
    BuildHost --> SerializeCert
    BuildDevice --> SerializeCert
    BuildRoot --> SerializeKey
    BuildHost --> SerializeKey
```
Sources: [pymobiledevice3/ca.py:13-188]()

### Hash Algorithm Selection
The `select_hash_algorithm` function evaluates the target device version to select a compatible cryptographic digest [pymobiledevice3/ca.py:16-27]():
*   **iOS < 4.0.0**: Returns `hashes.SHA1()` for legacy device compatibility [pymobiledevice3/ca.py:27-27]().
*   **iOS >= 4.0.0**: Returns `hashes.SHA256()` for modern security standards [pymobiledevice3/ca.py:27-27]().

Validity bounds are calculated via `get_validity_bounds`, providing a 10-year expiration window offset by one minute into the past to account for minor clock drift [pymobiledevice3/ca.py:30-38]().

Sources: [pymobiledevice3/ca.py:16-39]()

---

## Pair Record Management (`pair_records.py`)

A **Pair Record** is a property list (`plist`) dictionary storing essential cryptographic credentials, including the host private key, host certificate, device certificate, `HostID`, and `SystemBUID`.

### Storage Backends and Retrieval Pipeline
When looking up pairing data for a device identifier, `get_preferred_pair_record` queries persistence backends in a strict fallback hierarchy [pymobiledevice3/pair_records.py:94-124]():

**Code Entity Space: Pair Record Retrieval Flow**

```mermaid
graph TD
    subgraph "pymobiledevice3/pair_records.py"
        Start["get_preferred_pair_record"]
        GetMux["get_usbmux_pairing_record"]
        GetItunes["get_itunes_pairing_record"]
        GetLocal["get_local_pairing_record"]
    end

    Start --> GetMux
    GetMux -->|"Not Found / MuxException"| GetItunes
    GetItunes -->|"FileNotFound / Invalid"| GetLocal
    
    subgraph "Backends"
        GetMux -->|"PlistMuxConnection.get_pair_record"| MuxBackend["usbmuxd Daemon Storage"]
        GetItunes -->|"OSUTILS.pair_record_path"| ItunesBackend["iTunes / System Pair Records"]
        GetLocal -->|"pairing_records_cache_folder"| LocalBackend["Local Cache Folder (.plist)"]
    end
```
Sources: [pymobiledevice3/pair_records.py:36-124]()

### Core Helper Functions
*   `generate_host_id`: Computes a deterministic host ID using a DNS namespace UUID derived from the local hostname [pymobiledevice3/pair_records.py:21-33]().
*   `create_pairing_records_cache_folder`: Initializes local caching directories and applies proper permission checks via OS utilities [pymobiledevice3/pair_records.py:126-141]().
*   `iter_remote_pair_records` / `iter_remote_paired_identifiers`: Utility generators that yield paths and identifiers for remote pairing records stored in the user home directory [pymobiledevice3/pair_records.py:156-174]().

Sources: [pymobiledevice3/pair_records.py:21-33](), [pymobiledevice3/pair_records.py:126-174]()

---

## SSL Session Establishment

Once pairing credentials are established and retrieved, communication with `lockdownd` and downstream services undergoes an SSL/TLS upgrade:
1.  **StartSession Request**: The host initiates a session request containing its `HostID` and `SystemBUID`.
2.  **Socket Layer Wrapping**: Upon acknowledgement from the device, the underlying transport socket is wrapped in an asynchronous `ssl.SSLContext` configured with the host's private key and certificate.
3.  **Encrypted Service Channel**: Subsequent RPC commands and auxiliary service connections (such as AFC, Syslog, and DVT) inherit this secure transport layer.

Sources: [pymobiledevice3/ca.py:1-188](), [pymobiledevice3/pair_records.py:1-174]()

---

# Page: USBMux Protocol and Device Discovery

# USBMux Protocol and Device Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pymobiledevice3/bonjour.py](pymobiledevice3/bonjour.py)
- [pymobiledevice3/cli/bonjour.py](pymobiledevice3/cli/bonjour.py)
- [pymobiledevice3/cli/developer/debugserver.py](pymobiledevice3/cli/developer/debugserver.py)
- [pymobiledevice3/cli/lockdown.py](pymobiledevice3/cli/lockdown.py)
- [pymobiledevice3/cli/usbmux.py](pymobiledevice3/cli/usbmux.py)
- [pymobiledevice3/lockdown.py](pymobiledevice3/lockdown.py)
- [pymobiledevice3/service_connection.py](pymobiledevice3/service_connection.py)
- [pymobiledevice3/services/debugserver_applist.py](pymobiledevice3/services/debugserver_applist.py)
- [pymobiledevice3/tcp_forwarder.py](pymobiledevice3/tcp_forwarder.py)
- [pymobiledevice3/usbmux.py](pymobiledevice3/usbmux.py)
- [tests/services/test_bonjour.py](tests/services/test_bonjour.py)
- [tests/services/test_start_tunnel.py](tests/services/test_start_tunnel.py)
- [tests/services/test_tcp_forwarder.py](tests/services/test_tcp_forwarder.py)
- [tests/test_service_connection.py](tests/test_service_connection.py)

</details>



## Purpose and Scope

This document details the USBMux protocol implementation, device enumeration, network-based Bonjour discovery, and TCP port forwarding mechanics in `pymobiledevice3`. USBMux (USB Multiplexing) is the underlying protocol mediated by the `usbmuxd` daemon (or alternative transport providers) to manage communication with iOS devices over USB or network links.

This page covers:
- The binary and plist protocol variants used to communicate with `usbmuxd` (`pymobiledevice3/usbmux.py`).
- Device enumeration and selection mechanisms via `MuxDevice` and `usbmux` module functions (`pymobiledevice3/usbmux.py`).
- Connection multiplexing and socket transition between `BinaryMuxConnection` and `PlistMuxConnection` (`pymobiledevice3/usbmux.py`).
- Network device discovery using asynchronous Bonjour (`pymobiledevice3/bonjour.py`).
- TCP port forwarding architecture (`TcpForwarderBase` and `UsbmuxTcpForwarder` in `pymobiledevice3/tcp_forwarder.py`).
- CLI commands for inspecting usbmuxd and bonjour devices (`pymobiledevice3/cli/usbmux.py`, `pymobiledevice3/cli/bonjour.py`).

Sources: [`pymobiledevice3/usbmux.py:1-228`](), [`pymobiledevice3/tcp_forwarder.py:1-170`](), [`pymobiledevice3/bonjour.py:1-200`](), [`pymobiledevice3/cli/usbmux.py:1-134`]()

## USBMux Protocol Overview

### Protocol Architecture and Connection Negotiation

The `usbmuxd` daemon acts as a multiplexer between client applications and iOS devices. It supports both a legacy binary protocol and a modern plist-based protocol. The `MuxConnection.create()` method probes the daemon by sending a `ReadBUID` plist packet wrapped in a `usbmuxd_request` structure, examining the response header version to instantiate either `BinaryMuxConnection` or `PlistMuxConnection` (`pymobiledevice3/usbmux.py:188-207`).

Title: "USBMux Connection Negotiation and Architecture"
```mermaid
graph TB
    subgraph "ClientApplication"
        PyMD3["pymobiledevice3"]
        MuxConn["MuxConnection.create()"]
    end
    
    subgraph "DaemonLayer"
        UsbmuxD["usbmuxd_daemon"]
        BinConn["BinaryMuxConnection"]
        PlistConn["PlistMuxConnection"]
    end
    
    subgraph "DeviceLayer"
        USBDev["MuxDevice_USB"]
        NetDev["MuxDevice_Network"]
    end
    
    PyMD3 --> MuxConn
    MuxConn -->|"Probe ReadBUID"| UsbmuxD
    UsbmuxD -->|"Version Response"| MuxConn
    MuxConn -->|"Version 0"| BinConn
    MuxConn -->|"Version 1"| PlistConn
    BinConn --> USBDev
    PlistConn --> NetDev
```
Sources: [`pymobiledevice3/usbmux.py:154-207`]()

### Protocol Message Structure

`usbmuxd` messages consist of a fixed binary header (`usbmuxd_header`) followed by a variable-length payload handled via Construct definitions [`pymobiledevice3/usbmux.py:71-95`].

| Field | Size | Type | Description |
|-------|------|------|-------------|
| Length | 4 bytes | `Int32ul` | Total message length including header |
| Version | 4 bytes | `usbmuxd_version` | Protocol version (`BINARY=0`, `PLIST=1`) |
| Message Type | 4 bytes | `usbmuxd_msgtype` | Message type (`CONNECT`, `LISTEN`, `ADD`, `REMOVE`, `PLIST`, etc.) |
| Tag | 4 bytes | `Int32ul` | Request/response correlation ID |
| Data | Variable | Binary/Plist | Payload structured according to message type |

Sources: [`pymobiledevice3/usbmux.py:44-95`]()

## Device Discovery and Enumeration

### MuxDevice and Enumeration Functions

Connected devices managed by `usbmuxd` are encapsulated in the `MuxDevice` dataclass, which provides properties like `is_usb`, `is_network`, and `matches_udid()`, along with an asynchronous `connect()` method [`pymobiledevice3/usbmux.py:128-153`]. Enumeration is handled via module-level helper functions in `pymobiledevice3/usbmux.py` and exposed through CLI commands in `pymobiledevice3/cli/usbmux.py`.

Title: "Device Enumeration Code Entities"
```mermaid
graph LR
    subgraph "CLI_Layer"
        ListCmd["usbmux_list()"]
    end
    
    subgraph "USBMux_Subsystem"
        ListDevs["list_devices()"]
        SelDev["select_device()"]
        MuxDev["MuxDevice"]
    end
    
    ListCmd --> ListDevs
    ListCmd --> SelDev
    ListDevs --> MuxDev
    SelDev --> MuxDev
```
Sources: [`pymobiledevice3/usbmux.py:128-153`](), [`pymobiledevice3/cli/usbmux.py:78-133`]()

## Bonjour Discovery

`pymobiledevice3` includes an asynchronous, dependency-light mDNS browser (`pymobiledevice3/bonjour.py`) that discovers iOS services across local networks without relying on `usbmuxd` [`pymobiledevice3/bonjour.py:1-200`].

### Supported Bonjour Services

| Service Constant | Name String | Description |
|------------------|-------------|-------------|
| `REMOTEPAIRING_SERVICE_NAME` | `_remotepairing._tcp.local.` | iOS 17+ remote pairing service |
| `REMOTEPAIRING_MANUAL_PAIRING_SERVICE_NAME` | `_remotepairing-manual-pairing._tcp.local.` | Manual pairing endpoint |
| `MOBDEV2_SERVICE_NAME` | `_apple-mobdev2._tcp.local.` | Mobile device 2 discovery |
| `REMOTED_SERVICE_NAME` | `_remoted._tcp.local.` | iOS 16+ remote daemon |

Key dataclasses in `pymobiledevice3/bonjour.py` include `Address` (mapping IP addresses to local interface names with scope ID support) and `ServiceInstance` (holding resolved SRV records, target hosts, ports, and TXT key-value properties) [`pymobiledevice3/bonjour.py:58-77`].

Sources: [`pymobiledevice3/bonjour.py:22-77`](), [`pymobiledevice3/cli/bonjour.py:1-79`](), [`tests/services/test_bonjour.py:1-35`]()

## TCP Forwarder Architecture

The `TcpForwarderBase` class in `pymobiledevice3/tcp_forwarder.py` handles forwarding local TCP sockets into remote device services by running an `asyncio.Server` listener and piping data bidirectionally [`pymobiledevice3/tcp_forwarder.py:12-32`].

### Implementation Classes
- `TcpForwarderBase`: Abstract base class implementing an `asyncio.Server` listener, client connection task tracking, and bidirectional data streaming via `_pipe()` [`pymobiledevice3/tcp_forwarder.py:12-125`].
- `UsbmuxTcpForwarder`: Subclass that selects a device via `usbmux.select_device()` and connects to a destination port through `usbmuxd` [`pymobiledevice3/tcp_forwarder.py:127-168`].

Title: "TCP Forwarding Data Flow"
```mermaid
sequenceDiagram
    participant LocalClient as "LocalClient"
    participant Forwarder as "UsbmuxTcpForwarder"
    participant MuxDev as "MuxDevice"
    participant DeviceService as "DeviceService"
    
    LocalClient->>Forwarder: "TCP Connect (src_port)"
    Forwarder->>MuxDev: "select_device() & connect(dst_port)"
    MuxDev-->>Forwarder: "ServiceConnection Socket"
    
    loop Bidirectional Piping
        LocalClient->>Forwarder: "Write Data"
        Forwarder->>DeviceService: "Pipe Client -> Remote"
        DeviceService->>Forwarder: "Write Data"
        Forwarder->>LocalClient: "Pipe Remote -> Client"
    end
```
Sources: [`pymobiledevice3/tcp_forwarder.py:34-113`](), [`pymobiledevice3/tcp_forwarder.py:157-166`](), [`tests/services/test_tcp_forwarder.py:23-60`]()

## Platform-Specific Socket Resolution and CLI Usage

### Socket Paths and Environment Variables
- **Windows**: Defaults to TCP loopback `127.0.0.1:27015` (`ITUNES_HOST`) [`pymobiledevice3/usbmux.py:39`].
- **macOS / Linux**: Defaults to Unix domain socket `/var/run/usbmuxd` (`USBMUXD_PIPE`) [`pymobiledevice3/usbmux.py:42`].
- **Environment Override**: Honored via the `USBMUXD_SOCKET_ADDRESS` environment variable checked by `MuxConnection._resolve_usbmux_address()` [`pymobiledevice3/usbmux.py:159-171`].

### CLI Commands
- `pymobiledevice3 usbmux list`: Enumerates connected devices and prints their JSON summary [`pymobiledevice3/cli/usbmux.py:78-133`].
- `pymobiledevice3 usbmux forward <src> <dst>`: Launches `UsbmuxTcpForwarder` to tunnel local traffic to a device port [`pymobiledevice3/cli/usbmux.py:24-75`].
- `pymobiledevice3 bonjour mobdev2`: Browses for `_apple-mobdev2._tcp.local.` services [`pymobiledevice3/cli/bonjour.py:19-39`].
- `pymobiledevice3 bonjour remotepairing`: Browses for iOS 17+ pairing endpoints [`pymobiledevice3/cli/bonjour.py:42-51`].

Sources: [`pymobiledevice3/usbmux.py:39-42`](), [`pymobiledevice3/usbmux.py:159-171`](), [`pymobiledevice3/cli/usbmux.py:24-133`](), [`pymobiledevice3/cli/bonjour.py:1-79`]()

---

# Page: CLI Framework and Command Dispatch

# CLI Framework and Command Dispatch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/__main__.py](pymobiledevice3/__main__.py)
- [pymobiledevice3/_lazy_imports.py](pymobiledevice3/_lazy_imports.py)
- [pymobiledevice3/cli/cli_common.py](pymobiledevice3/cli/cli_common.py)
- [pymobiledevice3/cli/developer/dvt/__init__.py](pymobiledevice3/cli/developer/dvt/__init__.py)
- [pymobiledevice3/exceptions.py](pymobiledevice3/exceptions.py)
- [pymobiledevice3/services/dvt/testmanaged/dtx_services.py](pymobiledevice3/services/dvt/testmanaged/dtx_services.py)
- [pymobiledevice3/services/dvt/testmanaged/xctest_types.py](pymobiledevice3/services/dvt/testmanaged/xctest_types.py)
- [pymobiledevice3/services/dvt/testmanaged/xcuitest.py](pymobiledevice3/services/dvt/testmanaged/xcuitest.py)
- [tests/cli/test_cli.py](tests/cli/test_cli.py)
- [tests/services/test_xcuitest.py](tests/services/test_xcuitest.py)
- [tests/test_lazy_imports.py](tests/test_lazy_imports.py)

</details>



## Purpose and Scope

This document details the Command Line Interface (CLI) framework used in `pymobiledevice3`, powered by `Typer` and extended with dependency injection via `typer_injector` [pymobiledevice3/__main__.py:15-19](). It covers custom command group lazy loading (`Pmd3TyperGroup`), the `CLI_GROUPS` command mapping, environment variable configurations, machine-readable JSON output serialization, and execution dispatch with error recovery.

Sources: [pymobiledevice3/__main__.py:15-19](), [pymobiledevice3/cli/cli_common.py:69-123]()

## CLI Framework Architecture

The CLI entry point uses an instance of `InjectingTyper` [pymobiledevice3/__main__.py:19]() configured with `Pmd3TyperGroup` [pymobiledevice3/__main__.py:196]() as its custom command group class. This architecture separates command-line parsing from underlying connection logic while ensuring fast startup through deferred module importing.

**CLI Framework Initialization Flow**
```mermaid
graph TB
    subgraph "ExecutionSpace"
        Main["main() Entrypoint<br/>__main__.py"]
        Invoke["invoke_cli_with_error_handling()<br/>__main__.py"]
    end

    subgraph "TyperApplicationSpace"
        App["app: InjectingTyper<br/>__main__.py:19"]
        Group["Pmd3TyperGroup<br/>__main__.py:196"]
    end

    Main --> Invoke
    Invoke --> App
    App --> Group
    Group -->|"list_commands()"| ListCmds["CLI_GROUPS.keys()<br/>__main__.py:123"]
    Group -->|"get_command()"| ImportCmd["import_and_get_command()<br/>__main__.py"]
```
Sources: [pymobiledevice3/__main__.py:1-20](), [pymobiledevice3/__main__.py:123-152](), [pymobiledevice3/__main__.py:196-198]()

The application context defines specific options such as custom help flags and high character width limits to handle complex subcommand trees [pymobiledevice3/__main__.py:120]().

Sources: [pymobiledevice3/__main__.py:120-120]()

## Command Groups and Code Entity Mapping

PyMobileDevice3 organizes its operational primitives into logical command groups defined in the `CLI_GROUPS` dictionary [pymobiledevice3/__main__.py:123-152](). This serves as a bridge between the natural language CLI commands and the physical Python module files in the codebase.

**Natural Language to Code Entity Space: Command Group Mapping**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        CLI_Activation["activation"]
        CLI_AFC["afc"]
        CLI_Apps["apps"]
        CLI_Developer["developer"]
        CLI_Remote["remote"]
        CLI_Restore["restore"]
        CLI_Syslog["syslog"]
        CLI_Webinspector["webinspector"]
    end

    subgraph "CodeEntitySpace"
        Mod_Activation["activation.py"]
        Mod_AFC["afc.py"]
        Mod_Apps["apps.py"]
        Mod_Developer["developer.py"]
        Mod_Remote["remote.py"]
        Mod_Restore["restore.py"]
        Mod_Syslog["syslog.py"]
        Mod_Webinspector["webinspector.py"]
    end

    CLI_Activation -->|"CLI_GROUPS['activation']"| Mod_Activation
    CLI_AFC -->|"CLI_GROUPS['afc']"| Mod_AFC
    CLI_Apps -->|"CLI_GROUPS['apps']"| Mod_Apps
    CLI_Developer -->|"CLI_GROUPS['developer']"| Mod_Developer
    CLI_Remote -->|"CLI_GROUPS['remote']"| Mod_Remote
    CLI_Restore -->|"CLI_GROUPS['restore']"| Mod_Restore
    CLI_Syslog -->|"CLI_GROUPS['syslog']"| Mod_Syslog
    CLI_Webinspector -->|"CLI_GROUPS['webinspector']"| Mod_Webinspector
```
Sources: [pymobiledevice3/__main__.py:123-152]()

## Command Loading and Dispatch

To prevent slow imports across dozens of device management modules (AFC, Diagnostics, Restore, WebInspector), `Pmd3TyperGroup` overrides standard command retrieval (`get_command`) to implement lazy loading.

**Lazy Loading Sequence**
```mermaid
sequenceDiagram
    participant User
    participant TyperCore as "Typer CLI Core"
    participant Group as "Pmd3TyperGroup"
    participant Loader as "import_and_get_command()"
    participant Imlib as "importlib"

    User->>TyperCore: pymobiledevice3 afc ls /
    TyperCore->>Group: get_command(ctx, "afc")
    Group->>Group: check CLI_GROUPS["afc"]
    Group->>Loader: import_and_get_command(ctx, "afc")
    Loader->>Imlib: import_module("pymobiledevice3.cli.afc")
    Imlib-->>Loader: Loaded module
    Loader-->>Group: Extracted Typer app / command
    Group-->>TyperCore: Command dispatch ready
    TyperCore->>User: Execute handler
```
Sources: [pymobiledevice3/__main__.py:4-5](), [pymobiledevice3/__main__.py:123-152](), [pymobiledevice3/__main__.py:196-198]()

If an invalid command or typo is entered, `Pmd3TyperGroup` catches the lookup failure and utilizes `difflib` to suggest valid alternatives [pymobiledevice3/__main__.py:2-2]().

Sources: [pymobiledevice3/__main__.py:2-2](), [pymobiledevice3/__main__.py:196-198]()

## Dependency Injection and ServiceProviderDep

Command parameters leverage `typer_injector` via `ServiceProviderDep` to seamlessly resolve device connections based on flags or environment variables.

**Natural/Configuration Space to Code Entity Space: Transport Resolution**
```mermaid
graph TB
    subgraph "ConfigurationSpace"
        OptRSD["--rsd <host> <port>"]
        OptTunnel["--tunnel <spec>"]
        OptUserspace["--userspace"]
        EnvUDID["PYMOBILEDEVICE3_UDID"]
        OptUDID["--udid <serial>"]
    end

    subgraph "CodeEntitySpace"
        RSDService["RemoteServiceDiscoveryService<br/>remote_service_discovery.py"]
        TunnelAPI["tunneld api<br/>pymobiledevice3/tunneld/api.py"]
        UserspaceTunnel["UserspaceRsdTunnel<br/>remote/userspace_tunnel.py"]
        UsbmuxClient["create_using_usbmux()<br/>lockdown.py"]
    end

    OptRSD -->|"Instantiates"| RSDService
    OptTunnel -->|"Queries"| TunnelAPI
    OptUserspace -->|"Spawns"| UserspaceTunnel
    OptUDID -->|"Targets serial"| UsbmuxClient
    EnvUDID -->|"Defaults UDID"| UsbmuxClient
```
Sources: [pymobiledevice3/cli/cli_common.py:21-36](), [pymobiledevice3/remote/remote_service_discovery.py]()

## Environment Variables

The CLI behavior can be driven and overridden through environment variables. Command-line options consistently take precedence over environment defaults.

| Environment Variable | Value Type | Purpose & Description |
|----------------------|------------|-----------------------|
| `PYMOBILEDEVICE3_UDID` | string | Default device UDID target when `--udid` is omitted [pymobiledevice3/cli/cli_common.py:38](). |
| `PYMOBILEDEVICE3_USBMUX` | path or `HOST:PORT` | Custom address for `usbmuxd` socket connection [pymobiledevice3/cli/cli_common.py:54](). |
| `USBMUXD_SOCKET_ADDRESS` | path or `HOST:PORT` | Fallback usbmuxd address variable for compatibility with `libimobiledevice` [pymobiledevice3/cli/cli_common.py:55](). |
| `PYMOBILEDEVICE3_DEFAULT_FALLBACK` | `native`, `userspace`, `tunneld` | Preferred automatic fallback transport for iOS 17+ connections [pymobiledevice3/cli/cli_common.py:48](). |
| `PYMOBILEDEVICE3_NATIVE` | `1` | Forces macOS native `remoted` piggyback via `remotepairingd` [pymobiledevice3/cli/cli_common.py:44](). |
| `PYMOBILEDEVICE3_USERSPACE` | `1` | Forces the pure-Python userspace tunnel implementation [pymobiledevice3/cli/cli_common.py:43](). |
| `PYMOBILEDEVICE3_TUNNEL` | UDID / specification | Connects through a running `tunneld` instance [pymobiledevice3/cli/cli_common.py:42](). |

Sources: [pymobiledevice3/cli/cli_common.py:38-56]()

## JSON Output and Machine-Readable Contract

Commands supporting structured output use `OutputFormatOption` to emit JSON data [pymobiledevice3/cli/cli_common.py:74-81](). To accommodate non-JSON-native objects commonly retrieved from device property lists, `default_json_encoder` handles serialization:
- **Bytes**: Converted to tagged dictionary format `{"$hex": "..."}` for unambiguous binary reconstruction via `bytes.fromhex` [pymobiledevice3/cli/cli_common.py:84-90]().
- **Datetimes**: Formatted using ISO 8601 strings [pymobiledevice3/cli/cli_common.py:91-94]().
- **UUIDs**: Converted to standard string representation [pymobiledevice3/cli/cli_common.py:95-96]().

```python
def default_json_encoder(obj: Any) -> Any:
    if isinstance(obj, bytes):
        return {"$hex": obj.hex()}
    if isinstance(obj, datetime.datetime):
        return obj.isoformat()
    if isinstance(obj, uuid.UUID):
        return str(obj)
    raise TypeError()
```
Sources: [pymobiledevice3/cli/cli_common.py:84-97]()

## Error Handling and Connection Recovery

The top-level execution runner wraps command execution to catch domain-specific errors defined in `pymobiledevice3.exceptions`. It provides contextual diagnostics—such as suggesting Developer Mode activation or Personalized Disk Image mounting when a service fails due to version constraints or missing privileges [pymobiledevice3/__main__.py:98-118]().

Sources: [pymobiledevice3/__main__.py:43-78](), [pymobiledevice3/__main__.py:98-118](), [pymobiledevice3/exceptions.py:84-260]()

---

# Page: Exception Handling and Connection Recovery

# Exception Handling and Connection Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/__main__.py](pymobiledevice3/__main__.py)
- [pymobiledevice3/cli/cli_common.py](pymobiledevice3/cli/cli_common.py)
- [pymobiledevice3/darwin_errno.py](pymobiledevice3/darwin_errno.py)
- [pymobiledevice3/exceptions.py](pymobiledevice3/exceptions.py)
- [tests/cli/test_cli.py](tests/cli/test_cli.py)
- [tests/test_darwin_errno.py](tests/test_darwin_errno.py)

</details>



## Purpose and Scope

This page details the exception handling architecture and connection recovery mechanisms in `pymobiledevice3`. It covers the exception hierarchy rooted at `PyMobileDevice3Exception` `[pymobiledevice3/exceptions.py:84-85]`, error categorization, automatic reconnection loops, `RSDRequiredError` auto-tunneling for iOS 17+ devices, the CLI error handling boundary (`invoke_cli_with_error_handling`), and device-side Darwin `errno` mapping via `[pymobiledevice3/darwin_errno.py:1-11]`.

---

## 1. Exception Hierarchy

`pymobiledevice3` defines a comprehensive custom exception hierarchy in `pymobiledevice3/exceptions.py`. All custom exceptions inherit from the base `PyMobileDevice3Exception` class `[pymobiledevice3/exceptions.py:84-85]`. This design enables library consumers and CLI entry points to distinguish between standard Python runtime errors and domain-specific lockdown, tunneling, or service failures.

### Exception Inheritance Structure

Title: "PyMobileDevice3 Exception Tree Mapping"
```mermaid
graph TB
    subgraph "Base_Exception"
        PMD3["PyMobileDevice3Exception\n[pymobiledevice3/exceptions.py:86-87]"]
    end

    subgraph "Connection_and_Mux"
        PMD3 --> MuxEx["MuxException\n[pymobiledevice3/exceptions.py:166-167]"]
        MuxEx --> ConnFail["ConnectionFailedError\n[pymobiledevice3/exceptions.py:182-183]"]
        ConnFail --> ConnUsbmux["ConnectionFailedToUsbmuxdError\n[pymobiledevice3/exceptions.py:186-187]"]
        PMD3 --> ConnTerm["ConnectionTerminatedError\n[pymobiledevice3/exceptions.py:260-261]"]
        PMD3 --> DevNotFound["DeviceNotFoundError\n[pymobiledevice3/exceptions.py:149-160]"]
    end

    subgraph "Pairing_and_Lockdown"
        PMD3 --> PairErr["PairingError\n[pymobiledevice3/exceptions.py:102-103]"]
        PairErr --> NotPaired["NotPairedError\n[pymobiledevice3/exceptions.py:106-107]"]
        PairErr --> PassReq["PasswordRequiredError\n[pymobiledevice3/exceptions.py:114-115]"]
        PMD3 --> StartServ["StartServiceError\n[pymobiledevice3/exceptions.py:122-127]"]
    end

    subgraph "iOS_17_and_Tunneling"
        PMD3 --> RSDReq["RSDRequiredError\n[pymobiledevice3/exceptions.py:64-64]"]
        PMD3 --> TunConn["TunneldConnectionError\n[pymobiledevice3/exceptions.py:162-163]"]
        PMD3 --> UserspaceUnavail["UserspaceTunnelUnavailableError\n[pymobiledevice3/exceptions.py:77-77]"]
    end

    subgraph "Service_Specific"
        PMD3 --> AfcEx["AfcException\n[pymobiledevice3/exceptions.py:194-200]"]
        AfcEx --> AfcFileErr["AfcFileNotFoundError\n[pymobiledevice3/exceptions.py:202-203]"]
        PMD3 --> DvtEx["DvtException\n[pymobiledevice3/exceptions.py:206-209]"]
        PMD3 --> DevMode["DeveloperModeError\n[pymobiledevice3/exceptions.py:19-19]"]
    end
```
Sources: `[pymobiledevice3/exceptions.py:1-263]`

### Key Exception Categories and Recovery Strategies

| Category | Primary Exception Types | Recovery Strategy |
|----------|-------------------------|-------------------|
| **Connection** | `NoDeviceConnectedError`, `ConnectionTerminatedError`, `ConnectionFailedError` | Retry loop via `--reconnect` flag handling |
| **Pairing** | `NotPairedError`, `UserDeniedPairingError`, `PairingDialogResponsePendingError` | Non-recoverable; requires manual user trust or authentication on the device |
| **Tunneling** | `RSDRequiredError`, `TunneldConnectionError` | Auto-retry via `tunneld` or userspace tunnels for iOS 17+ developer commands |
| **Lockdown** | `InvalidServiceError`, `StartServiceError` | Non-recoverable unless triggering RSD fallback |
| **Developer Mode**| `DeveloperModeIsNotEnabledError`, `DeveloperModeError` | Surface guidance message suggesting `amfi enable-developer-mode` |

Sources: `[pymobiledevice3/exceptions.py:1-78]`, `[pymobiledevice3/__main__.py:38-75]`

---

## 2. CLI Error Handling Boundary & `invoke_cli_with_error_handling`

The CLI framework uses central wrappers to intercept exceptions, render helpful guidance, and coordinate connection recoveries or automatic tunneling fallbacks.

### Error Dispatch Logic Flow

Title: "CLI Error Dispatch Logic and Code Mapping"
```mermaid
graph TD
    START["main() / CLI Dispatch\n[pymobiledevice3/__main__.py]"] --> TRY["invoke_cli_with_error_handling()"]
    TRY -->|Success| RET_FALSE["ExitCode.SUCCESS"]
    
    TRY -->|ConnectionTerminatedError / NoDeviceConnectedError| RET_TRUE["Return True (Signal Reconnect)"]
    
    TRY -->|InvalidServiceError / RSDRequiredError| TUNNEL_CHECK["Check device might need tunnel"]
    TUNNEL_CHECK -->|Yes| RECURSE["Set PYMOBILEDEVICE3_TUNNEL and re-invoke main()"]
    TUNNEL_CHECK -->|No| ERR_MSG["Log INVALID_SERVICE_MESSAGE\n[pymobiledevice3/__main__.py:99-118]"]
    
    TRY -->|PairingError| LOG_PAIR["Log Pairing Error and Exit"]
    
    RECURSE --> RET_FALSE
    LOG_PAIR --> RET_FALSE
    ERR_MSG --> RET_FALSE
```
Sources: `[pymobiledevice3/__main__.py:1-569]`, `[tests/cli/test_cli.py:1-506]`

---

## 3. RSDRequiredError and Auto-Tunneling

For iOS 17+ devices, developer and instrument services frequently require an active Remote Service Discovery (RSD) tunnel rather than a traditional lockdown connection. 

When an operation raises `InvalidServiceError` or `RSDRequiredError`, the error handler checks whether the target device version requires a tunnel (`device_might_need_tunneld`). If conditions are met, the runtime sets `PYMOBILEDEVICE3_TUNNEL` in the environment and transparently re-invokes `main()`, migrating the session from USB lockdown to a network-backed tunnel connection.

Sources: `[pymobiledevice3/__main__.py:1-569]`, `[pymobiledevice3/exceptions.py:63-69]`

---

## 4. Connection Recovery via `--reconnect`

The `--reconnect` flag enables persistent tool execution by waiting for a device to re-attach after sudden disconnection or device reboot.

### The Reconnect Loop Architecture
1. **Execution**: `main()` delegates command execution to error handling wrappers.
2. **Signal**: If a recoverable connection failure occurs (e.g., `ConnectionTerminatedError`), the handler signals a retry condition.
3. **Polling**: If `RECONNECT` is active, the runner enters a polling loop invoking `retry_create_using_usbmux(None)` `[pymobiledevice3/lockdown.py:76]` until an usbmux device is detected.
4. **Resumption**: Upon device discovery, temporary handles are cleaned up and the CLI command is re-dispatched.

Sources: `[pymobiledevice3/__main__.py:1-569]`, `[pymobiledevice3/lockdown.py:76]`

---

## 5. Darwin Errno Mapping (`darwin_errno.py`)

Certain low-level device services report errors as raw `errno` numbers generated directly by the device operating system (Darwin). 

Because host operating systems (Linux, Windows, macOS) diverge in their `errno` number assignments and string descriptions above value 34, `pymobiledevice3` includes a dedicated module `pymobiledevice3/darwin_errno.py` containing an exact replica of Darwin's `sys/errno.h` `[pymobiledevice3/darwin_errno.py:1-12]`.

### Errno Resolution Flow

Title: "Darwin Errno Resolution Code Mapping"
```mermaid
graph TD
    DEVICE["Device Error Code (e.g. EINVAL=22, ENOTSUP=45)"] --> DESC["describe_errno()\n[pymobiledevice3/darwin_errno.py:133-139]"]
    DESC --> LOOKUP["DARWIN_ERRNO_NAMES Table\n[pymobiledevice3/darwin_errno.py:17-125]"]
    LOOKUP -->|Match Found| FORMAT["Return NAME and code e.g. ENOTSUP (45)"]
    LOOKUP -->|Unrecognized| FALLBACK["Return 'errno {error}' fallback"]
```
Sources: `[pymobiledevice3/darwin_errno.py:1-139]`, `[tests/test_darwin_errno.py:1-47]`

---

## 6. Service-Specific Recovery Patterns and Async Cleanup

Services manage specific error states through dedicated exceptions:
* **Image Mounter**: Distinguishes between `AlreadyMountedError` and `NotMountedError` to guide mounting workflows `[pymobiledevice3/exceptions.py:224-233]`.
* **Async Command Cleanup**: Asynchronous CLI entries are wrapped by helper decorators ensuring that cancellation signals and keyboard interrupts cleanly cancel underlying tasks.

Sources: `[pymobiledevice3/exceptions.py:224-233]`, `[pymobiledevice3/cli/cli_common.py:1-731]`

---

# Page: Remote Access and Tunneling (iOS 17+)

# Remote Access and Tunneling (iOS 17+)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/environment-variables.md](docs/guides/environment-variables.md)
- [docs/guides/ios17-tunnels.md](docs/guides/ios17-tunnels.md)
- [pymobiledevice3/cli/remote.py](pymobiledevice3/cli/remote.py)
- [pymobiledevice3/remote/tunnel_service.py](pymobiledevice3/remote/tunnel_service.py)
- [pymobiledevice3/remote/utils.py](pymobiledevice3/remote/utils.py)
- [pymobiledevice3/tunneld/api.py](pymobiledevice3/tunneld/api.py)
- [pymobiledevice3/tunneld/server.py](pymobiledevice3/tunneld/server.py)
- [pymobiledevice3/tunneld/ws_bridge.py](pymobiledevice3/tunneld/ws_bridge.py)
- [tests/test_tunneld_connect.py](tests/test_tunneld_connect.py)
- [tests/test_tunneld_federation.py](tests/test_tunneld_federation.py)
- [tests/test_tunneld_remote_bridge.py](tests/test_tunneld_remote_bridge.py)
- [tests/test_tunneld_ws_bridge.py](tests/test_tunneld_ws_bridge.py)

</details>



This page covers `pymobiledevice3`'s remote infrastructure for iOS 17+ devices, explaining why tunneling is necessary, how the RemoteXPC architecture replaces traditional `lockdownd` access, and how the network tunneling system is organized. This is a parent page; detailed technical implementations are delegated to its child pages.

Sources: [docs/guides/ios17-tunnels.md:1-5](), [pymobiledevice3/remote/tunnel_service.py:1-51]()

## The iOS 17+ Paradigm Shift

Starting with iOS 17, Apple fundamentally changed how developer services are accessed. Traditional `lockdownd` connections via USB or Wi-Fi became insufficient for modern developer operations, requiring a transition to **RemoteXPC** communication over virtual network tunnels.

1. **Developer Services via RemoteXPC**: Services no longer respond to direct `lockdownd` `StartService` requests. Instead, a RemoteXPC handshake against the Remote Service Discovery (RSD) port yields `peer_info` describing available services and their dynamic TCP ports [pymobiledevice3/remote/remote_service_discovery.py:54-65]().
2. **IP-Layer Communication**: The device establishes an Ethernet-over-USB interface (USB CDC-NCM), requiring full IPv6 network routing over a tunnel interface [pymobiledevice3/remote/tunnel_service.py:118-120]().
3. **Enhanced Security**: Authentication utilizes Secure Remote Password (SRP) [pymobiledevice3/remote/tunnel_service.py:46-48]() handshakes and encrypted tunneling protocols (`QUIC` or `TLS-PSK`) [pymobiledevice3/remote/tunnel_service.py:40-61]().
4. **No-Root Evolution**: `pymobiledevice3` supports no-root tunnels by default via host native piggybacking (`remoted` on macOS) [docs/guides/ios17-tunnels.md:35-39]() or userspace network stacks (`pmd-pytcp` on Linux/Windows) [docs/guides/ios17-tunnels.md:40-41]().

Sources: [docs/guides/ios17-tunnels.md:3-45](), [pymobiledevice3/remote/remote_service_discovery.py:54-65](), [pymobiledevice3/remote/tunnel_service.py:40-61]()

---

## High-Level Tunnel Architecture

The tunneling subsystem bridges host-side socket connections to the device's RemoteXPC services through various transport layers, proxy helpers, and network stacks.

Titled: **End-to-End Tunnel Architecture and Code Entities**
```mermaid
graph TB
    subgraph CLI["CLI and Entrypoints"]
        cli_remote["pymobiledevice3.cli.remote"]
        cli_tunneld["cli_tunneld()"]
    end

    subgraph ServiceLayer["Tunnel Services"]
        TunneldRunner["TunneldRunner"]
        CoreDeviceTunnelService["CoreDeviceTunnelService"]
        RemotePairingTunnelService["RemotePairingTunnelService"]
        CoreDeviceTunnelProxy["CoreDeviceTunnelProxy"]
    end

    subgraph Discovery["Discovery and Handshake"]
        RemoteServiceDiscoveryService["RemoteServiceDiscoveryService"]
        RemotePairingProtocol["RemotePairingProtocol"]
    end

    subgraph NetworkStacks["Network Stacks"]
        TunTapDevice["TunTapDevice"]
        UserspaceTun["UserspaceTun"]
        UserspaceDialPlane["UserspaceDialPlane"]
    end

    cli_remote --> cli_tunneld
    cli_tunneld --> TunneldRunner
    TunneldRunner --> RemotePairingTunnelService
    cli_remote --> RemoteServiceDiscoveryService
    RemoteServiceDiscoveryService --> CoreDeviceTunnelService
    RemoteServiceDiscoveryService --> CoreDeviceTunnelProxy
    RemotePairingProtocol --> RemotePairingTunnelService
    RemotePairingTunnelService --> TunTapDevice
    CoreDeviceTunnelProxy --> UserspaceTun
    UserspaceDialPlane --> UserspaceTun
```
Sources: [pymobiledevice3/cli/remote.py:93-125](), [pymobiledevice3/remote/tunnel_service.py:35-43](), [pymobiledevice3/tunneld/server.py:134-145]()

---

## Mapping Natural Language Concepts to Code Entities

To bridge high-level system components with the underlying codebase, the following diagram maps functional tunneling concepts to their concrete Python modules and classes.

Titled: **Natural Language to Code Entity Mapping**
```mermaid
graph LR
    subgraph NaturalLanguage["Natural Language Space"]
        TunnelDaemon["Tunnel Daemon Server"]
        ServiceDiscovery["Remote Service Discovery"]
        PairingProtocol["Secure Pairing Protocol"]
        WebsocketBridge["Websocket /connect Bridge"]
    end

    subgraph CodeSpace["Code Entity Space"]
        TunneldRunner["pymobiledevice3.tunneld.server.TunneldRunner"]
        RemoteServiceDiscoveryService["pymobiledevice3.remote.remote_service_discovery.RemoteServiceDiscoveryService"]
        RemotePairingProtocol["pymobiledevice3.remote.tunnel_service.RemotePairingProtocol"]
        TunneldConnectDialer["pymobiledevice3.tunneld.api.TunneldConnectDialer"]
    end

    TunnelDaemon --> TunneldRunner
    ServiceDiscovery --> RemoteServiceDiscoveryService
    PairingProtocol --> RemotePairingProtocol
    WebsocketBridge --> TunneldConnectDialer
```
Sources: [pymobiledevice3/remote/remote_service_discovery.py:35](), [pymobiledevice3/remote/tunnel_service.py:39](), [pymobiledevice3/tunneld/api.py:22](), [pymobiledevice3/tunneld/server.py:134]()

---

## Child Pages Overview

For complete technical specifications, implementation details, and deep dives, refer to the following child sections:

- **Tunnel Service Architecture** (#3.1) — Covers tunnel creation flows, lifecycle management across `CoreDeviceTunnelService`, `RemotePairingTunnelService`, and `CoreDeviceTunnelProxy`, and the execution of `start_tunnel()` [pymobiledevice3/cli/remote.py:33]().
- **Remote Pairing Protocol (SRP-based)** (#3.2) — Details SRP authentication, multi-stage handshakes, X25519 key exchanges, HKDF derivation, ChaCha20Poly1305 encryption, and `serve_pairable_host()` [pymobiledevice3/remote/tunnel_service.py:42]().
- **Tunnel Protocols (QUIC and TCP)** (#3.3) — Compares QUIC (`qh3`) and TCP (`TLS-PSK`) tunnel implementations, data framing, and MTU / `CDTunnel` negotiation [pymobiledevice3/remote/tunnel_service.py:118-185]().
- **TunTap Virtual Network Interfaces** (#3.4) — Describes kernel `utun` interface creation via `pytun_pmd3`, IPv6 address assignment, routing tables, and tun read/write loops [pymobiledevice3/remote/tunnel_service.py:39]().
- **Tunneld Server and Device Monitoring** (#3.5) — Documents `TunneldRunner` and `TunneldCore` daemons, the FastAPI REST API, websocket `/connect` bridges [pymobiledevice3/tunneld/api.py:22-37](), and upstream federation [pymobiledevice3/tunneld/server.py:101-146]().
- **Remote Service Discovery (RSD)** (#3.6) — Explains the RSD protocol (`RemoteServiceDiscoveryService`), `peer_info` parsing, RemoteXPC message serialization, and the `LockdownServiceProvider` abstraction [pymobiledevice3/remote/remote_service_discovery.py:35]().
- **Device Discovery Methods** (#3.7) — Details discovery mechanisms including USB CDC-NCM monitoring, Bonjour (`_remotepairing._tcp`), usbmux events, `mobdev2`, and macOS `stop_remoted` conflict resolution [pymobiledevice3/remote/utils.py:93-121]().
- **Remote CLI Commands** (#3.8) — Documents CLI operations under `remote` (`browse`, `start-tunnel`, `pair`, `tunneld`, `rsd-info`, `service`), transport preferences, and `--rsd` options [pymobiledevice3/cli/remote.py:86-184]().
- **Userspace and Native Network Stacks** (#3.9) — Explains the root-free userspace PyTCP stack (`UserspaceRsdTunnel`, `UserspaceDialPlane`) and the macOS native `remoted`-piggyback tunnel [pymobiledevice3/remote/userspace_tunnel.py:1-31](), [docs/guides/ios17-tunnels.md:29-48]().
- **CoreDevice Services** (#3.10) — Documents remote `core_device` submodules (`app_service`, `device_info`, `diagnostics`, `file_service`, `configuration`, `icon`, `pasteboard`) operating over RemoteXPC.

Sources: [pymobiledevice3/cli/remote.py:54-184](), [pymobiledevice3/remote/tunnel_service.py:35-43](), [pymobiledevice3/remote/userspace_tunnel.py:1-31](), [docs/guides/ios17-tunnels.md:29-48]()

---

# Page: Tunnel Service Architecture

# Tunnel Service Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/cli/remote.py](pymobiledevice3/cli/remote.py)
- [pymobiledevice3/remote/common.py](pymobiledevice3/remote/common.py)
- [pymobiledevice3/remote/module_imports.py](pymobiledevice3/remote/module_imports.py)
- [pymobiledevice3/remote/tunnel_service.py](pymobiledevice3/remote/tunnel_service.py)
- [pymobiledevice3/remote/utils.py](pymobiledevice3/remote/utils.py)
- [pymobiledevice3/tunneld/server.py](pymobiledevice3/tunneld/server.py)
- [pymobiledevice3/tunneld/ws_bridge.py](pymobiledevice3/tunneld/ws_bridge.py)
- [tests/test_tunneld_connect.py](tests/test_tunneld_connect.py)
- [tests/test_tunneld_federation.py](tests/test_tunneld_federation.py)
- [tests/test_tunneld_ws_bridge.py](tests/test_tunneld_ws_bridge.py)

</details>



## Purpose and Scope

This document describes the architecture of the tunnel service system that enables network communication with iOS 17+ devices. The tunnel service creates virtual network interfaces (`TunTap` devices or pure-Python userspace stacks) that allow PyMobileDevice3 to communicate with iOS devices as if they were on the same local network.

This page covers the service provider hierarchy (`CoreDeviceTunnelService`, `RemotePairingTunnelService`, `CoreDeviceTunnelProxy`), tunnel protocol implementations (`RemotePairingQuicTunnel`, `RemotePairingTcpTunnel`), the userspace tunnel backend, and the tunnel creation flow via `start_tunnel()`. For details on specific protocols (QUIC and TCP), see [Tunnel Protocols (QUIC and TCP)](3.3). For TunTap interface management, see [TunTap Virtual Network Interfaces](3.4). For the persistent tunneld server implementation, see [Tunneld Server and Device Monitoring](3.5).

Sources: `[pymobiledevice3/remote/tunnel_service.py:1-193]`, `[pymobiledevice3/cli/remote.py:32-44]`, `[pymobiledevice3/remote/common.py:10-15]()`

## Service Provider Hierarchy

The tunnel service architecture is built around service providers that negotiate connection parameters and launch tunnels.

### Natural Language to Code Entity Space: Provider Mapping

```mermaid
classDiagram
    class StartTcpTunnel {
        <<abstract>>
        +remote_identifier: str
        +start_tcp_tunnel() AsyncGenerator~TunnelResult~
    }
    
    class RemotePairingProtocol {
        +hostname: str
        +identifier: str
        +encryption_key: bytes
        +connect(autopair: bool)
        +create_quic_listener(private_key: RSAPrivateKey) dict
        +create_tcp_listener() dict
        +start_quic_tunnel() AsyncGenerator~TunnelResult~
        +start_tcp_tunnel() AsyncGenerator~TunnelResult~
        +save_pair_record()
    }
    
    class CoreDeviceTunnelService {
        +SERVICE_NAME: "com.apple.internal.dt.coredevice.untrusted.tunnelservice"
        +rsd: RemoteServiceDiscoveryService
        +version: int
        +send_request(data: dict)
        +receive_response() dict
    }
    
    class RemotePairingTunnelService {
        +hostname: str
        +port: int
        -_reader: StreamReader
        -_writer: StreamWriter
        +send_request(data: dict)
        +receive_response() dict
    }
    
    class CoreDeviceTunnelProxy {
        +SERVICE_NAME: "com.apple.internal.devicecompute.CoreDeviceProxy"
        -_service: ServiceConnection
        +create(lockdown: LockdownServiceProvider)
        +start_tcp_tunnel() AsyncGenerator~TunnelResult~
    }
    
    StartTcpTunnel <|-- RemotePairingProtocol
    StartTcpTunnel <|-- CoreDeviceTunnelProxy
    RemotePairingProtocol <|-- CoreDeviceTunnelService
    RemotePairingProtocol <|-- RemotePairingTunnelService
```

Sources: `[pymobiledevice3/remote/tunnel_service.py:1-193]()`

### CoreDeviceTunnelService

`CoreDeviceTunnelService` operates through the RemoteServiceDiscovery (RSD) protocol. It connects to the service `com.apple.internal.dt.coredevice.untrusted.tunnelservice` on iOS 17+ devices discovered via Bonjour or USB CDC-NCM interfaces. This is the primary method for iOS 17+ devices.

The service inherits from both `RemoteService` (for RSD communication) and `RemotePairingProtocol` (for pairing and encryption). After establishing an RSD connection, it performs pairing verification or initiates new pairing if needed.

**Key Methods:**
- `connect(autopair: bool)`: Establishes RSD connection and performs pairing.
- `send_request(data: dict)`: Wraps requests in control channel message envelopes.
- `receive_response()`: Unwraps responses from RSD messages.

Sources: `[pymobiledevice3/remote/tunnel_service.py:1-193]`, `[pymobiledevice3/remote/remote_service_discovery.py:1-90]()`

### RemotePairingTunnelService

`RemotePairingTunnelService` connects directly to devices advertising the RemotePairing service via Bonjour (`_remotepairing._tcp`). It uses TCP sockets with JSON-encoded pairing protocol messages wrapped in `RPPairingPacket` structures.

This service is used for devices on the same Wi-Fi network or devices previously paired via RemotePairing. The service maintains async `StreamReader` and `StreamWriter` objects for communication and implements custom JSON encoding to handle binary data.

Sources: `[pymobiledevice3/remote/tunnel_service.py:1-193]()`

### CoreDeviceTunnelProxy

`CoreDeviceTunnelProxy` creates tunnels through an existing lockdown connection by starting the `com.apple.internal.devicecompute.CoreDeviceProxy` service. This is used when connecting via traditional usbmuxd or mobdev2. Unlike the other providers, `CoreDeviceTunnelProxy` only supports TCP tunnels and does not support QUIC.

Sources: `[pymobiledevice3/remote/tunnel_service.py:1-193]()`

Sources: `[pymobiledevice3/remote/tunnel_service.py:1-193]`, `[pymobiledevice3/remote/remote_service_discovery.py:1-90]()`

## Tunnel Protocol Implementations

Two concrete tunnel implementations handle the data transport layer:

### Natural Language to Code Entity Space: Tunnel Implementations

```mermaid
classDiagram
    class RemotePairingTunnel {
        <<abstract>>
        -_queue: asyncio.Queue
        -_tun_read_task: asyncio.Task
        +tun: TunTapDevice
        +send_packet_to_device(packet: bytes)*
        +request_tunnel_establish() dict*
        +wait_closed()*
        +tun_read_task()
        +start_tunnel(address: str, mtu: int, interface_name: str)
        +stop_tunnel()
    }
    
    class RemotePairingQuicTunnel {
        +MAX_QUIC_DATAGRAM: 14000
        +MAX_IDLE_TIMEOUT: 30.0
        +REQUESTED_MTU: 1420
        -_quic: QuicConnection
        -_keep_alive_task: asyncio.Task
        +send_packet_to_device(packet: bytes)
        +request_tunnel_establish() dict
        +quic_event_received(event: QuicEvent)
        +keep_alive_task()
    }
    
    class RemotePairingTcpTunnel {
        +REQUESTED_MTU: 16000
        -_reader: StreamReader
        -_writer: StreamWriter
        -_service: ServiceConnection
        -_sock_read_task: asyncio.Task
        +send_packet_to_device(packet: bytes)
        +request_tunnel_establish() dict
        +sock_read_task()
    }
    
    RemotePairingTunnel <|-- RemotePairingQuicTunnel
    RemotePairingTunnel <|-- RemotePairingTcpTunnel
    QuicConnectionProtocol <|-- RemotePairingQuicTunnel
```

Sources: `[pymobiledevice3/remote/tunnel_service.py:1-193]()`

### RemotePairingTunnel (Abstract Base)

The base class `RemotePairingTunnel` provides common functionality:
- **TunTap Management**: Creates and configures virtual network interfaces via `create_tun_device()` which returns a `pytun_pmd3.TunTapDevice` or a `UserspaceTun` if rootless mode is enabled.
- **Bidirectional I/O**: `tun_read_task()` reads packets from the virtual interface and sends them to the device.
- **Packet Encoding**: Encodes handshake and control messages using the `CDTunnelPacket` construct.

Sources: `[pymobiledevice3/remote/tunnel_service.py:1-193]()`

### RemotePairingQuicTunnel

QUIC tunnel implementation characteristics:
- **MTU**: 1420 bytes requested MTU.
- **Max Datagram**: 14000 bytes maximum QUIC datagram size.
- **Idle Timeout**: 30 seconds connection timeout without traffic.
- **Keep-Alive**: 15 seconds ping interval.
- Uses QUIC datagrams for data packets and QUIC streams for reliable control messages via `qh3`.

Sources: `[pymobiledevice3/remote/tunnel_service.py:1-193]`, `[pymobiledevice3/remote/module_imports.py:7-12]()`

### RemotePairingTcpTunnel

TCP tunnel implementation characteristics:
- **MTU**: 16000 bytes requested MTU.
- **Transport**: Reliable, ordered TCP stream via PSK-TLS 1.2.
- Supports both async streams and `ServiceConnection`, reading IPv6 packets by parsing header length fields in `sock_read_task()`.

Sources: `[pymobiledevice3/remote/tunnel_service.py:1-193]()`

Sources: `[pymobiledevice3/remote/tunnel_service.py:1-193]`, `[pymobiledevice3/remote/module_imports.py:7-12]()`

## Userspace Tunnel Backend

For environments where root access is unavailable (preventing kernel `utun` creation), PyMobileDevice3 provides a userspace backend:
- **UserspaceTun**: Drop-in replacement for `TunTapDevice` that bridges packets to a pure-Python TCP/IP stack.
- **UserspaceDialPlane**: An `asyncio.open_connection`-compatible dialer that relays connections through the PyTCP stack.
- **Throughput Tuning**: Configures sysctls for performance parity with kernel tunnels.

Sources: `[pymobiledevice3/remote/tunnel_service.py:39-40]()`

## Tunnel Creation Flow

The tunnel creation process follows this sequence:

### Tunnel Establishment Sequence

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Factory as "start_tunnel()"
    participant Provider as "Service Provider"
    participant Pairing as "RemotePairingProtocol"
    participant Tunnel as "RemotePairingTunnel"
    participant Device as "iOS Device"
    
    Client->>Factory: "start_tunnel(protocol_handler, protocol)"
    Factory->>Provider: "Determine provider type"
    
    alt CoreDeviceTunnelService
        Factory->>Factory: "stop_remoted_if_required()"
    end
    
    Factory->>Provider: "start_quic_tunnel() or start_tcp_tunnel()"
    
    Provider->>Pairing: "create_quic_listener() or create_tcp_listener()"
    Pairing->>Device: "Send encrypted request with RSA public key/PSK"
    Device-->>Pairing: "Return listener parameters (port)"
    
    Provider->>Tunnel: "Create QUIC/TCP connection"
    Tunnel->>Device: "Establish QUIC/TLS-PSK connection"
    
    Provider->>Tunnel: "request_tunnel_establish()"
    Tunnel->>Device: "CDTunnelPacket{'type': 'clientHandshakeRequest', 'mtu': ...}"
    Device-->>Tunnel: "CDTunnelPacket{'clientParameters': {'address': ..., 'mtu': ...}, ...}"
    
    Tunnel->>Tunnel: "start_tunnel(address, mtu)"
    Tunnel->>Tunnel: "Create TunTapDevice"
    Tunnel->>Tunnel: "Configure address and MTU"
    Tunnel->>Tunnel: "Start tun_read_task() and sock_read_task()"
    
    Tunnel-->>Provider: "Return TunnelResult"
    Provider-->>Factory: "Yield TunnelResult"
    Factory-->>Client: "Yield TunnelResult"
    
    Note over Tunnel,Device: "Bidirectional packet forwarding active"
    
    Client->>Factory: "Exit context manager"
    Factory->>Tunnel: "stop_tunnel()"
    Tunnel->>Tunnel: "Cancel tasks, close TunTap"
    Factory->>Provider: "close()"
```

Sources: `[pymobiledevice3/remote/tunnel_service.py:1-193]`, `[pymobiledevice3/cli/remote.py:32-33]`, `[pymobiledevice3/remote/utils.py:94-121]()`

## Data Structures and Protocols

- **TunnelResult**: Encapsulates a successfully established tunnel (`interface`, `address`, `port`, `protocol`, `client`).
- **CDTunnelPacketData / CDTunnelPacket**: Control message wrapper with `CDTUNNEL_MAGIC` (`b"CDTunnel"`) and length-prefixed body.
- **RPPairingPacketData / RPPairingPacket**: Direct pairing packet wrapper with `REPAIRING_PACKET_MAGIC` (`b"RPPairing"`).

Sources: `[pymobiledevice3/remote/tunnel_service.py:171-193]()`

## Helper Functions and Factory Methods

Discovery and service creation helpers include `get_core_device_tunnel_services()`, `get_remote_pairing_tunnel_services()`, and the context manager `start_tunnel()` which handles protocol dispatch, macOS `remoted` suspension via `stop_remoted()`, and cleanup.

Sources: `[pymobiledevice3/remote/tunnel_service.py:40-44]`, `[pymobiledevice3/remote/utils.py:18-42]()`

---

# Page: Remote Pairing Protocol (SRP-based)

# Remote Pairing Protocol (SRP-based)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/cli/remote.py](pymobiledevice3/cli/remote.py)
- [pymobiledevice3/remote/tunnel_service.py](pymobiledevice3/remote/tunnel_service.py)
- [pymobiledevice3/remote/utils.py](pymobiledevice3/remote/utils.py)
- [pymobiledevice3/tunneld/server.py](pymobiledevice3/tunneld/server.py)
- [pymobiledevice3/tunneld/ws_bridge.py](pymobiledevice3/tunneld/ws_bridge.py)
- [tests/test_remote_pairing_host.py](tests/test_remote_pairing_host.py)
- [tests/test_tunneld_connect.py](tests/test_tunneld_connect.py)
- [tests/test_tunneld_federation.py](tests/test_tunneld_federation.py)
- [tests/test_tunneld_ws_bridge.py](tests/test_tunneld_ws_bridge.py)

</details>



## Purpose and Scope

The Remote Pairing Protocol is the secure authentication and encryption framework used to establish trusted connections with iOS devices over RemoteXPC tunnels (introduced in iOS 17). At its core, this protocol uses **SRP-3072** (Secure Remote Password) for password-authenticated key agreement, combined with X25519 key exchange, Ed25519 identity verification, and ChaCha20-Poly1305 symmetric encryption.

This page documents the SRP-based pairing protocol specification, message formats, cryptographic operations, and implementation in the `RemotePairingProtocol` class hierarchy [pymobiledevice3/remote/tunnel_service.py:395-947](). For the tunnel transport layer (QUIC/TCP), see page 3.3. For service discovery mechanisms, see page 3.6.

Starting with iOS 18 (and specifically for macOS hosts), the protocol also supports a **device-initiated** pairing flow where the computer acts as a "pairable host" via `serve_pairable_host`, advertising itself via Bonjour and validating an `authTag` derived from SipHash-2-4.

Sources: [pymobiledevice3/remote/tunnel_service.py:395-947]()

---

## Protocol Architecture & Code Flow

The Remote Pairing Protocol operates in two distinct modes: **pairing setup** (establishing trust with a new device) and **pair verification** (proving an existing trust relationship). Both modes use the same underlying wire protocol but follow different cryptographic flows.

### Protocol State Machine & Code Entities

```mermaid
graph TB
    subgraph "Connection_Initiation"
        direction TB
        RemotePairingProtocol["RemotePairingProtocol"] --> _send_receive_handshake["_send_receive_handshake"]
    end
    
    subgraph "Verification_Path"
        direction TB
        _send_receive_handshake --> _validate_pairing["_validate_pairing"]
        _validate_pairing --> X25519_Exchange["X25519PrivateKey"]
        X25519_Exchange --> Ed25519_Verify["Ed25519PublicKey.verify"]
        Ed25519_Verify --> init_main_encryption_keys["_init_client_server_main_encryption_keys"]
    end
    
    subgraph "Pairing_Path"
        direction TB
        _validate_pairing -->|"PairingError / Not Paired"| _request_pair_consent["_request_pair_consent"]
        _request_pair_consent --> _init_srp_context["_init_srp_context"]
        _init_srp_context --> SRPClientSession["srptools.SRPClientSession"]
        SRPClientSession --> _verify_proof["_verify_proof"]
        _verify_proof --> _save_pair_record_on_peer["_save_pair_record_on_peer"]
        _save_pair_record_on_peer --> _create_remote_unlock["_create_remote_unlock"]
        _create_remote_unlock --> save_pair_record["save_pair_record"]
    end
```

The protocol begins with a version handshake in `_send_receive_handshake` [pymobiledevice3/remote/tunnel_service.py:443-467]() that exchanges device capabilities. If the device recognizes an existing pair record, verification proceeds using X25519 key exchange in `_validate_pairing` [pymobiledevice3/remote/tunnel_service.py:795-869](). Otherwise, the full pairing flow executes via `_pair` [pymobiledevice3/remote/tunnel_service.py:588-613](), which requires user consent via a Trust dialog and optionally a 6-digit PIN.

Sources: [pymobiledevice3/remote/tunnel_service.py:395-947](), [pymobiledevice3/remote/tunnel_service.py:443-467](), [pymobiledevice3/remote/tunnel_service.py:588-613](), [pymobiledevice3/remote/tunnel_service.py:795-869]()

---

## Cryptographic Primitives

### SRP-3072 Password Authentication

The Secure Remote Password (SRP) protocol provides password-authenticated key agreement without transmitting the password over the network. The implementation uses the `srptools` library.

| Parameter | Value | Source |
|-----------|-------|--------|
| Prime | `PRIME_3072` (3072-bit modulus) | [pymobiledevice3/remote/tunnel_service.py:48-48]() |
| Generator | `PRIME_3072_GEN` | [pymobiledevice3/remote/tunnel_service.py:48-48]() |
| Hash Function | SHA-512 | [pymobiledevice3/remote/tunnel_service.py:30-30]() |
| Username | `"Pair-Setup"` | [pymobiledevice3/remote/tunnel_service.py:663-663]() |
| Password | 6-digit PIN or `"000000"` | [pymobiledevice3/remote/tunnel_service.py:661-661]() |

**Implementation Details:**
The `_init_srp_context()` method initializes the SRP client session using `SRPClientSession` and `SRPContext`.

```mermaid
graph TD
    PIN_Input["PIN_Input"] --> SRPContext["srptools.SRPContext"]
    SRPContext --> SRPClientSession["srptools.SRPClientSession"]
    Server_Public_Key["Server_Public_Key"] --> SRPClientSession
    Server_Salt["Server_Salt"] --> SRPClientSession
    SRPClientSession -->|"process()"| Session_Key_Derived["Session_Key_Derived"]
```

Sources: [pymobiledevice3/remote/tunnel_service.py:30-30](), [pymobiledevice3/remote/tunnel_service.py:46-48](), [pymobiledevice3/remote/tunnel_service.py:661-669]()

### X25519 Key Exchange

Elliptic curve Diffie-Hellman (ECDH) using Curve25519 provides forward secrecy during pair verification. Ephemeral `X25519PrivateKey` and `X25519PublicKey` are generated for each connection in `_validate_pairing` [pymobiledevice3/remote/tunnel_service.py:804-805]().

Sources: [pymobiledevice3/remote/tunnel_service.py:35-35](), [pymobiledevice3/remote/tunnel_service.py:795-823]()

### Ed25519 Identity Keys

Long-term identity keys use `Ed25519PrivateKey` signatures to prove device ownership. These keys are stored in the pair record and used for subsequent verification exchanges. The host identity key is generated in `_save_pair_record_on_peer` [pymobiledevice3/remote/tunnel_service.py:701-702]().

Sources: [pymobiledevice3/remote/tunnel_service.py:33-33](), [pymobiledevice3/remote/tunnel_service.py:701-715](), [pymobiledevice3/remote/tunnel_service.py:832-832]()

### ChaCha20-Poly1305 and HKDF Derivation

Authenticated encryption uses `ChaCha20Poly1305` with 96-bit nonces. The protocol derives separate encryption keys for client-to-server and server-to-client communication using `HKDF` [pymobiledevice3/remote/tunnel_service.py:37-37](). Key derivation occurs in `_init_client_server_main_encryption_keys` [pymobiledevice3/remote/tunnel_service.py:871-889]() and during initial setup hashing.

Sources: [pymobiledevice3/remote/tunnel_service.py:36-37](), [pymobiledevice3/remote/tunnel_service.py:694-699](), [pymobiledevice3/remote/tunnel_service.py:760-775](), [pymobiledevice3/remote/tunnel_service.py:817-823](), [pymobiledevice3/remote/tunnel_service.py:872-873]()

---

## TLV8 Message Format

Protocol messages use Type-Length-Value encoding with 8-bit type and length fields. The `PairingDataComponentType` enum [pymobiledevice3/remote/tunnel_service.py:122-155]() defines message components.

| Component | Hex Code | Description |
|-----------|----------|-------------|
| METHOD | 0x00 | Pairing method selection |
| IDENTIFIER| 0x01 | Device or Host UUID |
| SALT | 0x02 | SRP Salt |
| PUBLIC_KEY| 0x03 | SRP or X25519 Public Key |
| PROOF | 0x04 | SRP Proof (M1/M2) |
| ENCRYPTED | 0x05 | ChaCha20-Poly1305 payload |
| STATE | 0x06 | Protocol step state |
| ERROR | 0x07 | Error code return |

Large values exceeding 255 bytes are automatically fragmented across multiple TLV entries. The `PairingDataComponentTLVBuf` construct handles serialization [pymobiledevice3/remote/tunnel_service.py:162-162]().

Sources: [pymobiledevice3/remote/tunnel_service.py:122-162]()

---

## Device-Initiated Pairing and `serve_pairable_host`

Starting with iOS 18, devices can initiate pairing to a computer. PyMobileDevice3 implements the host responder side via `PairableHost` and `serve_pairable_host`.

### SipHash-2-4 AuthTag
The computer advertises a `_remotepairing-pairable-host._tcp` service via Bonjour [pymobiledevice3/remote/tunnel_service.py:63-65](). To allow already-paired devices to recognize the host, it publishes an `authTag` in the TXT records.

This tag is computed as `SipHash-2-4(key=altIRK, msg=service_identifier)` [pymobiledevice3/remote/siphash.py:76-84](). The implementation takes the 8-byte little-endian output and returns the first 6 bytes in reverse order [pymobiledevice3/remote/siphash.py:83-84]().

### PairableHostInfo
The `PairableHostInfo` dataclass stores the host's identity, including its `altIRK` and `identifier`. It generates the required mDNS TXT records using `mdns_txt_records()`.

Sources: [pymobiledevice3/remote/siphash.py:1-95](), [pymobiledevice3/remote/tunnel_service.py:63-65](), [pymobiledevice3/remote/tunnel_service.py:1161-1282]()

---

## Pairing Setup Flow

### Stage 1: Request Pair Consent
The method `_request_pair_consent()` initiates pairing by sending a TLV with `METHOD=0x00` and `STATE=0x01`. The device displays a Trust dialog [pymobiledevice3/remote/tunnel_service.py:624-659]().

Sources: [pymobiledevice3/remote/tunnel_service.py:624-659]()

### Stage 2: SRP Authentication
After receiving server parameters, `_init_srp_context()` initializes the SRP session. The password defaults to `"000000"` unless a PIN is provided [pymobiledevice3/remote/tunnel_service.py:661-669]().

Sources: [pymobiledevice3/remote/tunnel_service.py:661-669]()

### Stage 3: Proof Verification
The `_verify_proof()` method completes the SRP exchange by sending the client's public key and session key proof (M1), and verifying the server's proof (M2) [pymobiledevice3/remote/tunnel_service.py:671-689]().

Sources: [pymobiledevice3/remote/tunnel_service.py:671-689]()

### Stage 4: Save Pair Record on Peer
The host generates an Ed25519 keypair, signs its identity, and sends it to the device encrypted with `ChaCha20Poly1305` using a key derived from the SRP session key in `_save_pair_record_on_peer` [pymobiledevice3/remote/tunnel_service.py:691-758]().

Sources: [pymobiledevice3/remote/tunnel_service.py:691-758]()

### Stage 5: Remote Unlock Key
The host requests a remote unlock key via `createRemoteUnlockKey` in `_create_remote_unlock`. tvOS devices do not support this [pymobiledevice3/remote/tunnel_service.py:777-783]().

Sources: [pymobiledevice3/remote/tunnel_service.py:777-783]()

---

## Pair Verification Flow

When a valid pair record exists, `_validate_pairing()` proves the host's identity without user interaction using X25519 and Ed25519 signatures [pymobiledevice3/remote/tunnel_service.py:795-869]().

Sources: [pymobiledevice3/remote/tunnel_service.py:795-869]()

---

## Implementation Classes

### RemotePairingProtocol (Abstract Base)
Defines the core protocol logic, including `connect()` [pymobiledevice3/remote/tunnel_service.py:417-441](), `_attempt_pair_verify()` [pymobiledevice3/remote/tunnel_service.py:469-487](), and `_pair()` [pymobiledevice3/remote/tunnel_service.py:588-613]().

Sources: [pymobiledevice3/remote/tunnel_service.py:395-947](), [pymobiledevice3/remote/tunnel_service.py:417-441](), [pymobiledevice3/remote/tunnel_service.py:469-487](), [pymobiledevice3/remote/tunnel_service.py:588-613]()

### CoreDeviceTunnelService
Implements `RemotePairingProtocol` over RemoteXPC using the `com.apple.internal.dt.coredevice.untrusted.tunnelservice` service [pymobiledevice3/remote/tunnel_service.py:949-1005]().

Sources: [pymobiledevice3/remote/tunnel_service.py:949-1005]()

### CoreDeviceTunnelProxy
Provides RemoteXPC tunneling over a traditional lockdown service connection for USB/Network lockdown devices. It wraps messages in `CDTunnelPacket` [pymobiledevice3/remote/tunnel_service.py:175-185](), [pymobiledevice3/remote/tunnel_service.py:1008-1077]().

Sources: [pymobiledevice3/remote/tunnel_service.py:175-185](), [pymobiledevice3/remote/tunnel_service.py:1008-1077]()

### RemotePairingTunnelService
Connects directly to WiFi-discovered devices using direct TCP sockets and `RPPairingPacket` framing [pymobiledevice3/remote/tunnel_service.py:1080-1158]().

Sources: [pymobiledevice3/remote/tunnel_service.py:1080-1158]()

---

## Pair Record Storage

Pair records are stored as plist files in the pairing records cache directory. Host certificates and keys are generated using `ca.py` [pymobiledevice3/ca.py:69-69]().

| Component | Code Reference |
|-----------|----------------|
| Storage Path | [pymobiledevice3/pair_records.py:81-83]() |
| Filename Logic | [pymobiledevice3/pair_records.py:85-85]() |
| Persistence | [pymobiledevice3/remote/tunnel_service.py:608-613]() |
| Cert Generation | [pymobiledevice3/ca.py:69-69]() |

Sources: [pymobiledevice3/ca.py:69-69](), [pymobiledevice3/pair_records.py:81-87](), [pymobiledevice3/remote/tunnel_service.py:608-613]()

---

## Usage Patterns

### Pairing Connection Flow

```mermaid
sequenceDiagram
    participant App as "App"
    participant RemotePairingProtocol as "RemotePairingProtocol"
    participant Device as "Device"
    
    App->>RemotePairingProtocol: "connect(autopair=True)"
    RemotePairingProtocol->>Device: "_send_receive_handshake"
    Device->>RemotePairingProtocol: "handshake_info"
    
    RemotePairingProtocol->>RemotePairingProtocol: "_validate_pairing"
    
    alt Verification Success
        RemotePairingProtocol->>App: "Ready"
    else Verification Failed
        RemotePairingProtocol->>RemotePairingProtocol: "_pair"
        RemotePairingProtocol->>App: "Raise RemotePairingCompletedError"
    end
```

Sources: [pymobiledevice3/remote/tunnel_service.py:417-441](), [pymobiledevice3/remote/tunnel_service.py:469-487](), [pymobiledevice3/remote/tunnel_service.py:588-613]()

### Encrypted Request/Response
Encrypted communication is handled by `_send_receive_encrypted_request()`, which uses `ChaCha20Poly1305` and sequential nonces [pymobiledevice3/remote/tunnel_service.py:428-441](), [pymobiledevice3/remote/tunnel_service.py:891-925]().

Sources: [pymobiledevice3/remote/tunnel_service.py:428-441](), [pymobiledevice3/remote/tunnel_service.py:891-925]()

---

# Page: Tunnel Protocols (QUIC and TCP)

# Tunnel Protocols (QUIC and TCP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/cli/remote.py](pymobiledevice3/cli/remote.py)
- [pymobiledevice3/remote/tunnel_service.py](pymobiledevice3/remote/tunnel_service.py)
- [pymobiledevice3/remote/utils.py](pymobiledevice3/remote/utils.py)
- [pymobiledevice3/tunneld/server.py](pymobiledevice3/tunneld/server.py)
- [pymobiledevice3/tunneld/ws_bridge.py](pymobiledevice3/tunneld/ws_bridge.py)
- [tests/test_tunneld_connect.py](tests/test_tunneld_connect.py)
- [tests/test_tunneld_federation.py](tests/test_tunneld_federation.py)
- [tests/test_tunneld_ws_bridge.py](tests/test_tunneld_ws_bridge.py)

</details>



## Purpose and Scope

This document details the two transport protocols used for RemoteXPC tunneling in `pymobiledevice3`: **QUIC** and **TCP**. Both protocols establish encrypted network tunnels over virtual network interfaces, enabling iOS developer services on iOS 17.0+. This page covers protocol implementations, packet handling, encryption configuration via TLS-PSK, and `CDTunnel` negotiation.

Sources: [pymobiledevice3/remote/tunnel_service.py:1-193](), [pymobiledevice3/remote/common.py:10-15]()

---

## Tunnel Protocol Abstraction and Configuration

RemoteXPC tunneling abstracts the underlying transport to support both UDP-based QUIC and TCP streams. Depending on the Python runtime version and target iOS version, `pymobiledevice3` selects between `TunnelProtocol.QUIC` and `TunnelProtocol.TCP`.

```python
class TunnelProtocol(str, Enum):
    TCP = "tcp"
    QUIC = "quic"
    DEFAULT = TCP if sys.version_info >= (3, 13) else QUIC
```

The iOS device operates with a standard MTU of 1500 bytes. To accommodate packet encapsulation, packet builders adjust maximum sizes accounting for IPv6 and UDP/TCP headers:

```python
IOS_DEVICE_MTU_SIZE = 1500
packet_builder.PACKET_MAX_SIZE = IOS_DEVICE_MTU_SIZE - IPV6_HEADER_SIZE - UDP_HEADER_SIZE
```

Sources: [pymobiledevice3/remote/tunnel_service.py:115-120](), [pymobiledevice3/remote/common.py:10-15]()

---

## CDTunnel Negotiation and Handshake

Both QUIC and TCP tunnels utilize the `CDTunnel` binary structure for the initial handshake after the secure transport layer is established. This negotiation establishes the virtual interface IPv6 address and MTU parameters.

```python
CDTUNNEL_MAGIC = b"CDTunnel"

@dataclasses.dataclass
class CDTunnelPacketData(DataclassMixin):
    magic: bytes = const_field(Bytes(len(CDTUNNEL_MAGIC)), CDTUNNEL_MAGIC)
    body: bytes = csfield(Prefixed(Int16ub, GreedyBytes))
```

Title: "CDTunnel Handshake Flow"
```mermaid
sequenceDiagram
    participant Host as "pymobiledevice3 Client"
    participant Device as "CoreDeviceTunnelService"

    Host->>Device: "CDTunnelPacketData (clientHandshakeRequest)"
    Device->>Host: "CDTunnelPacketData (serverHandshakeResponse)"
    Note over Host,Device: "Negotiates IPv6 Address, MTU, and RSD Port"
```

Sources: [pymobiledevice3/remote/tunnel_service.py:171-185]()

---

## Protocol Comparison

| Feature | QUIC | TCP |
|---------|------|-----|
| **iOS Version Support** | iOS 17.0 - 18.1 | iOS 17.0+ (Required for 18.2+) |
| **Python Dependency** | `qh3` library | Python 3.13+ or `sslpsk-pmd3` |
| **Transport Layer** | UDP Datagrams | TCP Stream |
| **Encryption** | QUIC Native (TLS 1.3) | TLS 1.2 with PSK |
| **Default Selection** | Python < 3.13 | Python >= 3.13 |

Sources: [pymobiledevice3/remote/tunnel_service.py:39-62](), [pymobiledevice3/remote/common.py:10-15]()

---

# Page: TunTap Virtual Network Interfaces

# TunTap Virtual Network Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/cli/remote.py](pymobiledevice3/cli/remote.py)
- [pymobiledevice3/common.py](pymobiledevice3/common.py)
- [pymobiledevice3/osu/os_utils.py](pymobiledevice3/osu/os_utils.py)
- [pymobiledevice3/osu/posix_util.py](pymobiledevice3/osu/posix_util.py)
- [pymobiledevice3/osu/win_util.py](pymobiledevice3/osu/win_util.py)
- [pymobiledevice3/remote/tunnel_service.py](pymobiledevice3/remote/tunnel_service.py)
- [pymobiledevice3/remote/utils.py](pymobiledevice3/remote/utils.py)
- [pymobiledevice3/tunneld/server.py](pymobiledevice3/tunneld/server.py)
- [pymobiledevice3/tunneld/ws_bridge.py](pymobiledevice3/tunneld/ws_bridge.py)
- [tests/test_os_utils.py](tests/test_os_utils.py)
- [tests/test_tunneld_connect.py](tests/test_tunneld_connect.py)
- [tests/test_tunneld_federation.py](tests/test_tunneld_federation.py)
- [tests/test_tunneld_ws_bridge.py](tests/test_tunneld_ws_bridge.py)

</details>



This page documents the virtual network interface layer that enables IP-level communication with iOS devices over tunneled connections. TunTap interfaces provide a Layer 3 (network layer) abstraction that allows `pymobiledevice3` to route IPv6 traffic between the host machine and remote iOS devices.

For information about the higher-level tunnel protocols that use these interfaces, see [3.3. Tunnel Protocols (QUIC and TCP)](). For the overall tunnel establishment flow, see [3.1. Tunnel Service Architecture]().

## Purpose and Role

The TunTap virtual network interface acts as a software-defined network adapter that:

1. **Presents an IPv6 interface** to the host operating system with a device-assigned address [pymobiledevice3/remote/tunnel_service.py:39]().
2. **Bridges network and application layers** by converting between socket data and raw IP packets [pymobiledevice3/remote/tunnel_service.py:39]().
3. **Enables standard network communication** allowing tools to connect to iOS services using IPv6 addresses [pymobiledevice3/remote/tunnel_service.py:39]().
4. **Isolates tunnel protocols** from the underlying transport mechanism (QUIC or TCP) [pymobiledevice3/remote/tunnel_service.py:39]().

The TunTap device is the lowest layer in the tunneling stack, sitting between the tunnel protocol handler and the OS network stack.

Sources: [pymobiledevice3/remote/tunnel_service.py:39](), [pymobiledevice3/remote/tunnel_service.py:110-121]()

## TunTap Device Abstraction

`pymobiledevice3` typically uses the `pytun-pmd3` library via `TunTapDevice` to create platform-independent TunTap devices [pymobiledevice3/remote/tunnel_service.py:39](). 

### Class Hierarchy (Code Entity Mapping)

```mermaid
graph TB
    subgraph "Interface Logic"
        RemotePairingTunnel["RemotePairingTunnel"]
        RemotePairingQuicTunnel["RemotePairingQuicTunnel"]
        RemotePairingTcpTunnel["RemotePairingTcpTunnel"]
    end

    subgraph "Backend Implementations"
        TunTapDevice["TunTapDevice (pytun_pmd3)"]
        UserspaceTun["UserspaceTun (pmd_pytcp)"]
    end
    
    RemotePairingTunnel --> RemotePairingQuicTunnel
    RemotePairingTunnel --> RemotePairingTcpTunnel
    RemotePairingTunnel -. "manages" .-> TunTapDevice
    RemotePairingTunnel -. "manages" .-> UserspaceTun
    
    RemotePairingTunnel -->|"start_tunnel()"| TunTapDevice
    RemotePairingTunnel -->|"tun_read_task()"| TunTapDevice
```

Sources: [pymobiledevice3/remote/tunnel_service.py:39](), [pymobiledevice3/remote/tunnel_service.py:166-184]()

## Interface Lifecycle

### State Transitions

```mermaid
stateDiagram-v2
    [*] --> Uninitialized
    Uninitialized --> Created: "start_tunnel()"
    Created --> Configured: "Set tun.addr, tun.mtu"
    Configured --> Active: "tun.up()"
    Active --> ReadTaskRunning: "tun_read_task()"
    ReadTaskRunning --> Closing: "stop_tunnel()"
    Closing --> TaskCancelled: "Cancel _tun_read_task"
    TaskCancelled --> InterfaceClosed: "tun.close()"
    InterfaceClosed --> [*]
    
    ReadTaskRunning --> ReadTaskRunning: "Continuous packet forwarding"
```

Sources: [pymobiledevice3/remote/tunnel_service.py:39]()

### Creation and Configuration

The tunnel initialization sequence configures the TunTap device properties:

| Step | Action | Code Location |
| :--- | :--- | :--- |
| 1. Create device | Instantiate `TunTapDevice` or `UserspaceTun` | [pymobiledevice3/remote/tunnel_service.py:39]() |
| 2. Set IPv6 address | Assign address from handshake | [pymobiledevice3/remote/tunnel_service.py:39]() |
| 3. Configure MTU | Set maximum transmission unit | [pymobiledevice3/remote/tunnel_service.py:115-120]() |
| 4. Bring interface up | Activate network interface via `tun.up()` | [pymobiledevice3/remote/tunnel_service.py:39]() |
| 5. Start read task | Spawn `tun_read_task()` | [pymobiledevice3/remote/tunnel_service.py:39]() |

Sources: [pymobiledevice3/remote/tunnel_service.py:39](), [pymobiledevice3/remote/tunnel_service.py:115-120]()

### Userspace (Root-free) Tunnels

`pymobiledevice3` supports a root-free tunnel mode using `UserspaceTun`. When enabled, the tunnel bypasses the kernel `utun` driver in favor of a pure-Python TCP/IP stack (`pmd-pytcp`). This allows non-privileged users to establish tunnels without requiring `sudo` or administrator privileges.

Sources: [pymobiledevice3/remote/tunnel_service.py:39]()

## Platform-Specific Implementations

### Interface Naming and OS Utilities

The `OSUTIL` singleton (retrieved via `get_os_utils()`) provides platform-specific constants and behavior such as loopback headers [pymobiledevice3/osu/os_utils.py:117-118]() and admin checks [pymobiledevice3/osu/os_utils.py:61-62]().

| Platform | Naming Strategy | Loopback Header | Code Reference |
| :--- | :--- | :--- | :--- |
| **Windows** | Custom name supported (`pymobiledevice3-tunnel`) | `b"\x00\x00\x86\xdd"` | [pymobiledevice3/osu/win_util.py:48-49]() |
| **macOS** | Auto-assigned (`utun`) | `struct.pack(">I", socket.AF_INET6)` | [pymobiledevice3/osu/posix_util.py:71-72]() |
| **Linux** | Auto-assigned (`tun`) | `b"\x00\x00\x86\xdd"` | [pymobiledevice3/osu/posix_util.py:93-94]() |

Sources: [pymobiledevice3/osu/posix_util.py:65-94](), [pymobiledevice3/osu/win_util.py:20-49](), [pymobiledevice3/osu/os_utils.py:117-118]()

### Read Operations (`tun_read_task`)

Platform differences dictate how packets are read from the underlying virtual interface:

```mermaid
graph LR
    subgraph "Unix-like (macOS, Linux)"
        UnixRead["asyncio.to_thread() tun.read()"]
        UnixStrip["Strip LOOPBACK_HEADER"]
        UnixSend["send_packet_to_device()"]
        UnixRead --> UnixStrip --> UnixSend
    end
    
    subgraph "Windows"
        WinRead["tun.async_read()"]
        WinFilter["Filter IPv6 only (packet[0] >> 4) == 6"]
        WinSend["send_packet_to_device()"]
        WinRead --> WinFilter --> WinSend
    end
```

Sources: [pymobiledevice3/remote/tunnel_service.py:39](), [pymobiledevice3/osu/posix_util.py:65-94]()

## Data Flow Architecture

### Bidirectional Packet Flow (Code Entity Mapping)

```mermaid
graph TB
    subgraph "Host OS Space"
        OSStack["OS Network Stack"]
        Apps["Applications"]
    end
    
    subgraph "TunTap Layer"
        TunDev["TunTapDevice / UserspaceTun"]
        ReadTask["tun_read_task()"]
        WriteOp["tun.write()"]
    end
    
    subgraph "Tunnel Protocol Layer"
        QuicSend["send_packet_to_device() (RemotePairingQuicTunnel)"]
        TcpSend["send_packet_to_device() (RemotePairingTcpTunnel)"]
        QuicRecv["quic_event_received() (DatagramFrameReceived)"]
        TcpRecv["sock_read_task()"]
    end
    
    subgraph "iOS Device Space"
        DeviceStack["iOS Network Stack"]
    end
    
    Apps --> OSStack
    OSStack -->|"OS Write"| TunDev
    TunDev -->|"tun.read()"| ReadTask
    ReadTask -->|"outbound"| QuicSend
    ReadTask -->|"outbound"| TcpSend
    
    QuicRecv -->|"inbound"| WriteOp
    TcpRecv -->|"inbound"| WriteOp
    WriteOp -->|"tun.write()"| TunDev
    TunDev --> OSStack
    OSStack --> Apps
    
    QuicSend -.->|"QUIC Datagram"| DeviceStack
    TcpSend -.->|"TLS-PSK Stream"| DeviceStack
    DeviceStack -.->|"response"| QuicRecv
    DeviceStack -.->|"response"| TcpRecv
```

Sources: [pymobiledevice3/remote/tunnel_service.py:39]()

## MTU Configuration

### MTU Values by Protocol

The iOS device uses a standard MTU of 1500 [pymobiledevice3/remote/tunnel_service.py:119](). For QUIC transport, `packet_builder.PACKET_MAX_SIZE` is adjusted by subtracting the IPv6 (40 bytes) and UDP (8 bytes) header sizes to prevent packet fragmentation [pymobiledevice3/remote/tunnel_service.py:115-120]().

Sources: [pymobiledevice3/remote/tunnel_service.py:115-120]()

## Summary

The TunTap virtual network interface layer abstracts platform-specific kernel interface mechanisms (`pytun-pmd3.TunTapDevice` and `UserspaceTun`), managing bidirectional packet routing between the host OS and iOS device tunnels. It handles loopback encapsulation via `OSUTIL` [pymobiledevice3/osu/os_utils.py:117-118](), background read loops (`tun_read_task`), and MTU constraints to ensure stable IPv6 connectivity.

Sources: [pymobiledevice3/remote/tunnel_service.py:39](), [pymobiledevice3/osu/os_utils.py:117-118](), [pymobiledevice3/osu/posix_util.py:65-94]()

---

# Page: Tunneld Server and Device Monitoring

# Tunneld Server and Device Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/environment-variables.md](docs/guides/environment-variables.md)
- [docs/guides/ios17-tunnels.md](docs/guides/ios17-tunnels.md)
- [pymobiledevice3/cli/remote.py](pymobiledevice3/cli/remote.py)
- [pymobiledevice3/remote/tunnel_service.py](pymobiledevice3/remote/tunnel_service.py)
- [pymobiledevice3/remote/utils.py](pymobiledevice3/remote/utils.py)
- [pymobiledevice3/tunneld/api.py](pymobiledevice3/tunneld/api.py)
- [pymobiledevice3/tunneld/server.py](pymobiledevice3/tunneld/server.py)
- [pymobiledevice3/tunneld/ws_bridge.py](pymobiledevice3/tunneld/ws_bridge.py)
- [tests/test_tunneld_connect.py](tests/test_tunneld_connect.py)
- [tests/test_tunneld_federation.py](tests/test_tunneld_federation.py)
- [tests/test_tunneld_remote_bridge.py](tests/test_tunneld_remote_bridge.py)
- [tests/test_tunneld_ws_bridge.py](tests/test_tunneld_ws_bridge.py)

</details>



This page documents the persistent `tunneld` server, its core architecture (`TunneldCore` and `TunneldRunner`), device monitoring tasks across USB, Wi-Fi, usbmuxd, and mobdev2, the FastAPI REST API, upstream federation, and the `/connect` WebSocket bridge used when tunnel interfaces are remote or unreachable.

Sources: [pymobiledevice3/cli/remote.py:93-150](), [pymobiledevice3/tunneld/server.py:1-120]()

## Architecture Overview & Code Entity Space

The `tunneld` server integrates multi-transport device discovery with automated tunnel provisioning and an HTTP/WebSocket interface. The diagram below bridges natural language concepts to code entities in `pymobiledevice3.tunneld.server` and `pymobiledevice3.cli.remote`.

**Title: Tunneld Core Entity Architecture**

```mermaid
graph TB
    CLI["cli_tunneld()<br/>remote.py:93"] --> Runner["TunneldRunner<br/>server.py:482"]
    Runner --> Core["TunneldCore<br/>server.py:97"]
    Runner --> FastAPIApp["FastAPI app<br/>server.py:530"]
    
    subgraph "Monitoring Loops"
        Core --> USBMon["monitor_usb_task()<br/>server.py:145"]
        Core --> WiFiMon["monitor_wifi_task()<br/>server.py:195"]
        Core --> UsbmuxMon["monitor_usbmux_task()<br/>server.py:233"]
        Core --> Mobdev2Mon["monitor_mobdev2_task()<br/>server.py:293"]
    end
    
    subgraph "Tunnel Provisioning"
        USBMon --> StartTask["start_tunnel_task()<br/>server.py:323"]
        WiFiMon --> StartTask
        UsbmuxMon --> StartTask
        Mobdev2Mon --> StartTask
        StartTask --> Registry["tunnel_tasks: dict<br/>server.py:109"]
    end
    
    subgraph "HTTP/WS Interface"
        FastAPIApp --> ConnectRoute["/connect endpoint<br/>server.py:680"]
        FastAPIApp --> UpstreamRoute["/upstream endpoint<br/>server.py:662"]
        ConnectRoute --> WSBridge["ws_bridge.py"]
    end
```

Sources: [pymobiledevice3/cli/remote.py:93-150](), [pymobiledevice3/tunneld/server.py:97-328](), [pymobiledevice3/tunneld/server.py:482-680]()

## TunneldCore and Task Management

`TunneldCore` manages the concurrency tasks for device monitoring and active tunnels. 

### Core Data Structures

| Field | Type | Code Reference / Purpose |
|-------|------|--------------------------|
| `tasks` | `list[asyncio.Task[None]]` | Active monitoring tasks [pymobiledevice3/tunneld/server.py:108-108]() |
| `tunnel_tasks` | `dict[str, TunnelTask]` | Mappings of active tunnel identifiers to `TunnelTask` instances [pymobiledevice3/tunneld/server.py:109-109]() |
| `protocol` | `TunnelProtocol` | Default tunneling transport protocol [pymobiledevice3/tunneld/server.py:107-107]() |
| `upstream_urls` | `set[str]` | Canonicalized upstream tunneld endpoints for federation [pymobiledevice3/tunneld/server.py:119-119]() |

Each `TunnelTask` dataclass wraps:
- `task`: The background coroutine running `start_tunnel_task()` [pymobiledevice3/tunneld/server.py:173-174]()
- `udid`: The target device UDID [pymobiledevice3/tunneld/server.py:173-174]()
- `tunnel`: The established `TunnelResult` object [pymobiledevice3/tunneld/server.py:173-174]()

Sources: [pymobiledevice3/tunneld/server.py:97-120](), [pymobiledevice3/tunneld/server.py:172-174]()

### Duplicate Prevention Logic

Before provisioning a new tunnel, `tunnel_exists_for_udid()` verifies whether an active tunnel already handles the requested device:

```python
def tunnel_exists_for_udid(self, udid: str) -> bool:
    for task in self.tunnel_tasks.values():
        task_udid = task.udid or ""
        if ((task_udid == udid) or (task_udid.replace("-", "") == udid)) and (task.tunnel is not None):
            return True
    return False
```

Sources: [pymobiledevice3/tunneld/server.py:133-142]()

## Device Monitoring Mechanisms

The server runs concurrent monitoring loops depending on CLI configuration flags (`usb`, `wifi`, `usbmux`, `mobdev2`) [pymobiledevice3/cli/remote.py:117-124]():

1. **USB CDC-NCM (`monitor_usb_task`)**: Polls IPv6 interface changes every 1 second via `OSUTILS.get_ipv6_ips()`, discovers RSD services via `browse_remoted()`, and invokes `handle_new_potential_usb_cdc_ncm_interface_task()` [pymobiledevice3/tunneld/server.py:145-192]().
2. **Wi-Fi Remote Pairing (`monitor_wifi_task`)**: Polls via `get_remote_pairing_tunnel_services()` every 5 seconds (`REMOTEPAIRING_INTERVAL`) [pymobiledevice3/tunneld/server.py:66-66, 195-231]().
3. **usbmuxd (`monitor_usbmux_task`)**: Interacts with usbmux via `usbmux.create_mux()` to provision `CoreDeviceTunnelProxy` instances for connected devices [pymobiledevice3/tunneld/server.py:233-290]().
4. **mobdev2 (`monitor_mobdev2_task`)**: Iterates through paired devices via `get_mobdev2_lockdowns()` every 5 seconds (`MOBDEV2_INTERVAL`) [pymobiledevice3/tunneld/server.py:67-67, 293-320]().

Sources: [pymobiledevice3/cli/remote.py:117-124](), [pymobiledevice3/tunneld/server.py:66-67](), [pymobiledevice3/tunneld/server.py:145-320]()

## FastAPI REST API and Upstream Federation

`TunneldRunner` configures a FastAPI application handling device queries, manual tunnel initiation, and upstream federation [pymobiledevice3/tunneld/server.py:530-664]().

### API Endpoints Reference

| Endpoint | Method | Parameters | Description |
|----------|--------|------------|-------------|
| `/` | GET | None | Lists all active tunnels grouped by UDID, merging local and federated upstream listings [pymobiledevice3/tunneld/server.py:536-550]() |
| `/connect` | GET | `udid`, `port`, `address` | WebSocket bridge endpoint forwarding raw TCP streams over WebSocket [pymobiledevice3/tunneld/server.py:680-680]() |
| `/start-tunnel` | GET | `udid`, `ip`, `connection_type` | Manually triggers tunnel creation for a target device [pymobiledevice3/tunneld/server.py:581-585]() |
| `/upstream` | POST | `url: str` | Registers an upstream `tunneld` instance for node federation [pymobiledevice3/tunneld/server.py:662-666]() |
| `/clear_tunnels` | GET | None | Cancels all active tunnel tasks [pymobiledevice3/tunneld/server.py:560-564]() |
| `/shutdown` | GET | None | Gracefully terminates the `tunneld` server [pymobiledevice3/tunneld/server.py:552-556]() |

Sources: [pymobiledevice3/tunneld/server.py:536-680]()

### Upstream Federation and Hop Budgeting

When a `tunneld` federates upstream nodes (`--upstream` or `POST /upstream`), listing requests traverse the federation graph [pymobiledevice3/cli/remote.py:98-105](), [pymobiledevice3/tunneld/server.py:662-666](). 

- **Hop Budgeting**: To prevent infinite recursion cycles (e.g., Node A $\rightarrow$ Node B $\rightarrow$ Node A), every federated listing request passes an `x-tunneld-hops-remaining` header [pymobiledevice3/tunneld/server.py:106-108]() initialized to `UPSTREAM_MAX_HOPS = 4` [pymobiledevice3/tunneld/server.py:107-107]().
- **URL Normalization**: `normalize_upstream_url()` canonicalizes upstream targets into `http://HOST:PORT` format [pymobiledevice3/tunneld/server.py:114-145]().
- **Threadpool Execution**: Upstream listings are fetched via `_fetch_upstream()` inside `asyncio.to_thread()` with an `_UPSTREAM_FETCH_TIMEOUT` of 2.0 seconds [pymobiledevice3/tunneld/server.py:99-100, 153-159]().

Sources: [pymobiledevice3/cli/remote.py:98-105](), [pymobiledevice3/tunneld/server.py:99-159](), [pymobiledevice3/tunneld/server.py:662-666]()

## WebSocket Bridge and Dialing (`/connect`)

When `tunneld` runs on a remote host or inside a restricted network namespace where its local utun interface is unreachable, clients connect via the `/connect` WebSocket endpoint [docs/guides/ios17-tunnels.md:106-111]().

**Title: Tunneld Connect Bridge Data Flow**

```mermaid
sequenceDiagram
    participant Client as "TunneldConnectDialer<br/>api.py:22"
    participant Tunneld as "connect_endpoint<br/>server.py:680"
    participant Device as "Device Tunnel Interface<br/>TCP / RSD Port"
    
    Client->>Tunneld: WS Handshake (/connect?udid=...&port=...)
    Tunneld-->>Client: Accept Connection
    
    Note over Client,Tunneld: socket.socketpair() created locally
    
    loop Stream Pumping
        Client->>Tunneld: send_bytes(data) [WebSocket Frame]
        Tunneld->>Device: socket.sendall(data)
        Device-->>Tunneld: TCP Read data
        Tunneld-->>Client: BytesMessage [WebSocket Frame]
    end
    
    alt Disconnection / Error
        Client->>Tunneld: CloseConnection / EOF
        Tunneld->>Device: Close TCP socket
    end
```

Sources: [pymobiledevice3/tunneld/api.py:22-141](), [pymobiledevice3/tunneld/server.py:680-680](), [pymobiledevice3/tunneld/ws_bridge.py:26-140]()

### Key Classes and Protocols

- **`TunneldConnectDialer`**: Implements an `asyncio.open_connection`-compatible dialer (`dial()`) that intercepts connections to the device's tunnel address and tunnels them through `ws_bridge.connect()` [pymobiledevice3/tunneld/api.py:22-87]().
- **`ConnectWebsocket`**: Manages binary message framing, chunked reads (`CHUNK_SIZE = 65536`), ping/pong keepalives, and application-specific close codes (e.g., `WS_CLOSE_NO_TUNNEL = 4404`, `WS_CLOSE_CONNECT_FAILED = 4502`) using `wsproto` [pymobiledevice3/tunneld/server.py:89-94](), [pymobiledevice3/tunneld/ws_bridge.py:26-89]().

Sources: [pymobiledevice3/tunneld/api.py:22-87](), [pymobiledevice3/tunneld/server.py:89-94](), [pymobiledevice3/tunneld/ws_bridge.py:26-89]()

---

# Page: Remote Service Discovery (RSD)

# Remote Service Discovery (RSD)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/lockdown_service_provider.py](pymobiledevice3/lockdown_service_provider.py)
- [pymobiledevice3/remote/remote_service_discovery.py](pymobiledevice3/remote/remote_service_discovery.py)
- [pymobiledevice3/remote/remotexpc.py](pymobiledevice3/remote/remotexpc.py)
- [pymobiledevice3/remote/xpc_message.py](pymobiledevice3/remote/xpc_message.py)
- [pymobiledevice3/services/lockdown_service.py](pymobiledevice3/services/lockdown_service.py)
- [tests/test_remotexpc.py](tests/test_remotexpc.py)

</details>



## Purpose and Scope

This document details the Remote Service Discovery (RSD) protocol used by iOS 17+ devices for network-based service management. It covers the `RemoteServiceDiscoveryService` implementation [pymobiledevice3/remote/remote_service_discovery.py:80-143](), the `LockdownServiceProvider` abstraction [pymobiledevice3/lockdown_service_provider.py:10-146](), peer metadata parsing (`deviceKVSData`) [pymobiledevice3/remote/remote_service_discovery.py:48-77](), and how `pymobiledevice3` interacts with the device's `remoted` listener via `RemoteXPCConnection` message encoding [pymobiledevice3/remote/remotexpc.py:132-162]() and `XpcWrapper` [pymobiledevice3/remote/xpc_message.py:131-142]().

RSD replaces legacy `lockdownd` StartService RPCs on modern network tunnels, advertising dynamic service ports over an HTTP/2-backed RemoteXPC protocol.

Sources: [pymobiledevice3/remote/remote_service_discovery.py:80-100](), [pymobiledevice3/lockdown_service_provider.py:10-17](), [pymobiledevice3/remote/remotexpc.py:132-140]()

---

## The RSD Protocol and Port Mechanics

RSD operates primarily over port `58783` (`RSD_PORT`) [pymobiledevice3/remote/remote_service_discovery.py:36-37](). On the device, this port is managed by `remoted`. Unlike legacy lockdown which uses plist framing over raw TCP, RSD uses **RemoteXPC** (HTTP/2 framing carrying custom XPC binary payloads).

### Protocol Handshake and Peer Info

When connecting to the RSD port, the client initiates an HTTP/2 connection and performs an initial XPC handshake (`INIT_HANDSHAKE`) [pymobiledevice3/remote/xpc_message.py:72](). The device responds with a `peer_info` dictionary containing:
1. **Properties**: Device metadata (`OSVersion`, `BuildVersion`, `UniqueChipID`, `UniqueDeviceID`).
2. **Services**: A mapping of service identifiers to their dynamically assigned TCP ports.

**Title: RSD Connection and Handshake Flow**

```mermaid
sequenceDiagram
    participant Client as "RemoteServiceDiscoveryService"
    participant RXPC as "RemoteXPCConnection"
    participant Device as "Device (port 58783)"

    Client->>RXPC: "__init__(address, open_connection)"
    RXPC->>Device: "asyncio.open_connection(address)"
    Client->>RXPC: "connect()"
    RXPC->>Device: "HTTP/2 Handshake & SETTINGS"
    Client->>RXPC: "send_device_handshake(handshake_uuid)"
    RXPC->>Device: "XPC Wrapper (INIT_HANDSHAKE, peer_uuid)"
    Device-->>RXPC: "XPC Response (peer_info dict)"
    RXPC-->>Client: "Populates peer_info & udid"
    
    rect fafafa
    Note right of Client: "Initialize Remote Lockdown Proxy if available"
    Client->>Device: "create_using_remote(self)"
    Device-->>Client: "LockdownClient instance"
    end
```

Sources: [pymobiledevice3/remote/remote_service_discovery.py:102-143](), [pymobiledevice3/remote/remotexpc.py:132-162](), [pymobiledevice3/remote/xpc_message.py:63-73]()

---

## LockdownServiceProvider Abstraction

To support both legacy USB-attached `LockdownClient` and modern network-attached `RemoteServiceDiscoveryService` without modifying high-level service code, `pymobiledevice3` defines the `LockdownServiceProvider` base class [pymobiledevice3/lockdown_service_provider.py:10-18]().

### Key Interface Methods

| Method | Role / Behavior |
|---|---|
| `get_value(domain, key)` | Read configuration from lockdownd or device properties [pymobiledevice3/lockdown_service_provider.py:133-135]() |
| `set_value(value, domain, key)` | Write configuration value [pymobiledevice3/lockdown_service_provider.py:138-140]() |
| `start_lockdown_service(name)` | Start a named service and return a `ServiceConnection` [pymobiledevice3/lockdown_service_provider.py:118-120]() |
| `get_service_connection_attributes(name)` | Retrieve service endpoint attributes (port, SSL requirements) [pymobiledevice3/lockdown_service_provider.py:123-125]() |

Sources: [pymobiledevice3/lockdown_service_provider.py:10-146]()

### Implementation Hierarchy

**Title: LockdownServiceProvider Class Hierarchy**

```mermaid
classDiagram
    class LockdownServiceProvider {
        <<abstract>>
        +str udid
        +str product_type
        +dict all_values
        +product_version() str
        +product_build_version() str
        +ecid() int
        +get_developer_mode_status() bool
        +start_lockdown_service(name) ServiceConnection
        +get_value(domain, key) Any
    }
    class LockdownClient {
        +start_service(name) ServiceConnection
        +get_value(domain, key) Any
    }
    class RemoteServiceDiscoveryService {
        +RemoteXPCConnection service
        +dict peer_info
        +LockdownClient lockdown
        +connect() void
        +start_lockdown_service(name) ServiceConnection
    }

    LockdownServiceProvider <|-- LockdownClient
    LockdownServiceProvider <|-- RemoteServiceDiscoveryService
```

Sources: [pymobiledevice3/lockdown_service_provider.py:10-17](), [pymobiledevice3/remote/remote_service_discovery.py:80-143]()

---

## RemoteServiceDiscoveryService Implementation

The `RemoteServiceDiscoveryService` class [pymobiledevice3/remote/remote_service_discovery.py:80-100]() implements `LockdownServiceProvider` over a `RemoteXPCConnection`.

### Auxiliary Metadata (`deviceKVSData`)
`parse_device_kvs_data()` decodes binary plist preference blobs (`deviceKVSData`) into structured `{domain: {key: value}}` mappings (e.g., inspecting `com.apple.WebInspector` enablement) from raw bytes or base64 strings [pymobiledevice3/remote/remote_service_discovery.py:48-77]().

### Connection and Dialer Injection
`RemoteServiceDiscoveryService` accepts an optional `open_connection` callable [pymobiledevice3/remote/remote_service_discovery.py:102-138](). When using userspace or tunneld network stacks, this dialer routes device-bound connections through the in-process virtual TCP stack rather than standard sockets.

Sources: [pymobiledevice3/remote/remote_service_discovery.py:48-143]()

---

## RemoteXPC Message Encoding

Communication with the RSD service relies on `RemoteXPCConnection` [pymobiledevice3/remote/remotexpc.py:132-140](), which maps XPC objects over HTTP/2 streams.

### XPC Message Structure (`xpc_message.py`)
Messages are serialized using construct definitions [pymobiledevice3/remote/xpc_message.py:120-142]() encapsulated in `XpcWrapper`:
* **Magic**: `0x29B00B92` [pymobiledevice3/remote/xpc_message.py:132]()
* **Flags**: `XpcFlags` such as `WANTING_REPLY`, `INIT_HANDSHAKE`, `FILE_TX_STREAM_REQUEST`, or `REPLY` [pymobiledevice3/remote/xpc_message.py:63-73]()
* **Payload**: An `XpcPayload` with magic `0x42133742`, protocol version `0x5`, containing an `XpcObject` (Dictionary, Array, String, Data, UUID, etc.) [pymobiledevice3/remote/xpc_message.py:126-130]()

Sources: [pymobiledevice3/remote/remotexpc.py:132-162](), [pymobiledevice3/remote/xpc_message.py:63-142]()

---

## Testing and Verification

Tests in `tests/test_remotexpc.py` validate RemoteXPC flow control, window updating (`_receive_next_data_frame`, `_replenish_receive_window`), and multipart file transfers (`send_file_transfer`) across interleaved HTTP/2 streams [tests/test_remotexpc.py:46-192]().

Sources: [tests/test_remotexpc.py:1-192]()

---

# Page: Device Discovery Methods

# Device Discovery Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pymobiledevice3/bonjour.py](pymobiledevice3/bonjour.py)
- [pymobiledevice3/cli/bonjour.py](pymobiledevice3/cli/bonjour.py)
- [pymobiledevice3/cli/remote.py](pymobiledevice3/cli/remote.py)
- [pymobiledevice3/remote/tunnel_service.py](pymobiledevice3/remote/tunnel_service.py)
- [pymobiledevice3/remote/utils.py](pymobiledevice3/remote/utils.py)
- [pymobiledevice3/tunneld/server.py](pymobiledevice3/tunneld/server.py)
- [pymobiledevice3/tunneld/ws_bridge.py](pymobiledevice3/tunneld/ws_bridge.py)
- [tests/services/test_bonjour.py](tests/services/test_bonjour.py)
- [tests/services/test_start_tunnel.py](tests/services/test_start_tunnel.py)
- [tests/test_tunneld_connect.py](tests/test_tunneld_connect.py)
- [tests/test_tunneld_federation.py](tests/test_tunneld_federation.py)
- [tests/test_tunneld_ws_bridge.py](tests/test_tunneld_ws_bridge.py)

</details>



This page details the discovery mechanisms used by PyMobileDevice3 to locate iOS devices for remote tunneling and connection: USB CDC-NCM interface monitoring, Bonjour service discovery (`_remotepairing._tcp`), usbmuxd event streaming, and mobdev2 device identification. It also explains macOS conflict resolution via `stop_remoted` during low-level Remote Service Discovery (RSD).

---

## Discovery Methods Overview

PyMobileDevice3 orchestrates several concurrent discovery mechanisms to resolve device endpoints across USB, Wi-Fi, and virtual network topologies.

| Method | Protocol | Connection Type | Use Case | Requirements |
|--------|----------|-----------------|----------|--------------|
| **USB CDC-NCM** | IPv6 + RSD | USB | iOS 17+ devices over USB NCM link | IPv6 interface monitoring, root/sudo on macOS (`remoted` suspension) |
| **Bonjour RSD** | mDNS + RSD | USB / Network | iOS 17+ RemoteXPC discovery | mDNS responder, `browse_remoted` |
| **Bonjour RemotePairing** | mDNS + SRP | WiFi | Network-connected remote pairing | `browse_remotepairing` service |
| **usbmuxd** | usbmuxd protocol | USB | Traditional USB enumeration & port forwarding | usbmuxd daemon |
| **mobdev2** | CoreDevice / Lockdown | USB / Network | Paired device discovery | `_apple-mobdev2._tcp.local.` service |

### Natural Language Space to Code Entity Space: Discovery Architecture

The following diagram bridges high-level discovery requirements to their concrete module and function implementations in the codebase.

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        NL_USB["USB_CDC_NCM_Monitor"]
        NL_BonjourRSD["Bonjour_RSD_Browser"]
        NL_BonjourRP["RemotePairing_mDNS"]
        NL_Mobdev2["mobdev2_Discovery"]
    end
    
    subgraph "Code_Entity_Space"
        BRSD_F["browse_remoted() [pymobiledevice3/bonjour.py:26-28]()"]
        BRP_F["browse_remotepairing() [pymobiledevice3/bonjour.py:22-24]()"]
        MOB_F["get_mobdev2_lockdowns() [pymobiledevice3/lockdown.py]()"]
        RSD_C["RemoteServiceDiscoveryService [pymobiledevice3/remote/remote_service_discovery.py]()"]
        STOP_REM["stop_remoted() [pymobiledevice3/remote/utils.py:93-121]()"]
    end
    
    NL_USB --> BRSD_F
    NL_BonjourRSD --> BRSD_F
    NL_BonjourRP --> BRP_F
    NL_Mobdev2 --> MOB_F
    
    BRSD_F -- "instantiates" --> RSD_C
    BRSD_F -- "managed by" --> STOP_REM
```

Sources: [pymobiledevice3/bonjour.py:22-28](), [pymobiledevice3/cli/bonjour.py:19-51](), [pymobiledevice3/remote/utils.py:18-41]()

---

## USB CDC-NCM Discovery and `stop_remoted` Conflict Resolution

When an iOS 17+ device connects via USB, the host kernel creates a virtual network interface (CDC-NCM) assigned an IPv6 link-local address. PyMobileDevice3 monitors these interfaces to locate the Remote Service Discovery (RSD) endpoint, which runs on TCP port `58783` (`RSD_PORT`) [pymobiledevice3/remote/utils.py:12-25]().

### The `get_rsds` Implementation Flow

The function `get_rsds()` in `pymobiledevice3/remote/utils.py` handles discovering and establishing connections to RSD endpoints [pymobiledevice3/remote/utils.py:18-41]():

```mermaid
graph TD
    Start["get_rsds(bonjour_timeout, udid)"] --> StopRemoted["with stop_remoted():"]
    StopRemoted --> BrowseRemoted["browse_remoted(timeout)"]
    BrowseRemoted --> ForEachAddress["For each Address in answer.addresses"]
    ForEachAddress --> InitRSD["rsd = RemoteServiceDiscoveryService((address.full_ip, RSD_PORT))"]
    InitRSD --> ConnectRSD["await rsd.connect()"]
    ConnectRSD --> MatchUDID{"udid is None or rsd.udid == udid?"}
    MatchUDID -- Yes --> AppendResult["result.append(rsd)"]
    MatchUDID -- No --> CloseRSD["await rsd.close()"]
```

Sources: [pymobiledevice3/remote/utils.py:18-41]()

### macOS Conflict Resolution: `stop_remoted`

On macOS (Darwin), Apple's system daemon `remoted` (`/usr/libexec/remoted`) constantly maintains an RSD connection to connected iOS 17+ devices over the USB NCM link [pymobiledevice3/remote/utils.py:14-116](). If PyMobileDevice3 attempts to open a competing RSD root channel while `remoted` is active, the device rejects or resets the stream (sending an HTTP/2 `RST_STREAM` with `error_code=5` or triggering a connection reset during check-in).

To resolve this conflict, `stop_remoted()` uses `psutil` to suspend `remoted` via `SIGSTOP` for the duration of the discovery and handshake phase, resuming it via `SIGCONT` in a `finally` block [pymobiledevice3/remote/utils.py:57-121]().

```mermaid
graph TD
    SubStart["stop_remoted() Context Manager"] --> CheckOS{"platform.system() == 'Darwin'?"}
    CheckOS -- Yes --> FindProcess["get_remoted_process() [psutil iteration]"]
    FindProcess --> CheckStatus{"remoted.status() == 'stopped'?"}
    CheckStatus -- No --> Suspend["remoted.suspend() [AccessDenied Error -> AccessDeniedError]"]
    Suspend --> Yield["yield control to RSD handshake"]
    CheckStatus -- Yes --> Yield
    CheckOS -- No --> Yield
    Yield --> Finally["finally: resume_remoted_if_required()"]
    Finally --> Resume["remoted.resume()"]
```

Sources: [pymobiledevice3/remote/utils.py:14-121]()

---

## Bonjour Discovery (`_remotepairing._tcp`)

PyMobileDevice3 features a lightweight, asynchronous mDNS parser implemented in `pymobiledevice3/bonjour.py` [pymobiledevice3/bonjour.py:1-4](). It decodes raw UDP multicast packets into strongly-typed `ServiceInstance` and `Address` dataclasses, supporting both IPv4 and IPv6 link-local scope IDs via `ifaddr` [pymobiledevice3/bonjour.py:58-77](), [pymobiledevice3/bonjour.py:192-210]().

### Monitored Service Types

The library queries and listens for the following zero-conf service types:
- `REMOTEPAIRING_SERVICE_NAME = "_remotepairing._tcp.local."` [pymobiledevice3/bonjour.py:22-22]()
- `REMOTEPAIRING_MANUAL_PAIRING_SERVICE_NAME = "_remotepairing-manual-pairing._tcp.local."` [pymobiledevice3/bonjour.py:23-23]()
- `REMOTEPAIRING_PAIRABLE_HOST_SERVICE_NAME = "_remotepairing-pairable-host._tcp.local."` [pymobiledevice3/bonjour.py:24-24]()
- `MOBDEV2_SERVICE_NAME = "_apple-mobdev2._tcp.local."` [pymobiledevice3/bonjour.py:25-25]()
- `REMOTED_SERVICE_NAME = "_remoted._tcp.local."` [pymobiledevice3/bonjour.py:26-26]()

### Data Flow: mDNS Parsing Pipeline

```mermaid
graph TD
    RawUDP["Raw_Multicast_UDP_Payload"] --> ParseMsg["parse_mdns_message(data)"]
    ParseMsg --> LoopRRs["Iterate_Answer_Records"]
    LoopRRs --> ParseRR["parse_rr()"]
    ParseRR --> DecodeName["decode_name() [Name pointer resolution]"]
    ParseRR --> BuildInstance["ServiceInstance(instance, host, port, addresses, properties)"]
```

Sources: [pymobiledevice3/bonjour.py:71-77](), [pymobiledevice3/bonjour.py:132-171](), [pymobiledevice3/bonjour.py:174-186]()

---

## usbmuxd and mobdev2 Discovery

### usbmuxd Events
Traditional USB attachment and removal events are tracked through the usbmuxd daemon protocol. The client communicates with the usbmux socket to enumerate connected devices, retrieve device metadata (such as `SerialNumber`, `DeviceID`, and `ProductID`), and establish multiplexed communication channels.

### mobdev2 Discovery Loop

Network-based paired device discovery relies on the `_apple-mobdev2._tcp.local.` service [pymobiledevice3/bonjour.py:25-25](). The CLI and API layer use `get_mobdev2_lockdowns()` to discover and verify pairings over the network.

```mermaid
graph LR
    subgraph "Execution_Flow"
        CLI_M2["cli_mobdev2() [pymobiledevice3/cli/bonjour.py:19-40]()"] --> AsyncGen["get_mobdev2_lockdowns()"]
        AsyncGen --> YieldIP["Yields (ip, lockdown)"]
        YieldIP --> ExtInfo["lockdown.short_info"]
        ExtInfo --> PrintJSON["print_json(output)"]
    end
```

Sources: [pymobiledevice3/bonjour.py:25-25](), [pymobiledevice3/cli/bonjour.py:19-40]()

---

## Summary of Discovery Code Mapping

To bridge discovery concepts to actual symbols in the repository, refer to the following code mapping:

```mermaid
graph TB
    subgraph "Module_Files"
        F_Bonjour["pymobiledevice3/bonjour.py"]
        F_Utils["pymobiledevice3/remote/utils.py"]
        F_CliBon["pymobiledevice3/cli/bonjour.py"]
        F_CliRemote["pymobiledevice3/cli/remote.py"]
    end
    
    subgraph "Key_Functions_and_Classes"
        C_ServiceInstance["ServiceInstance [pymobiledevice3/bonjour.py:71]()"]
        F_BrowseRemoted["browse_remoted() [pymobiledevice3/bonjour.py:26]()"]
        F_GetRsds["get_rsds() [pymobiledevice3/remote/utils.py:18]()"]
        CtxStopRemoted["stop_remoted() [pymobiledevice3/remote/utils.py:93]()"]
        CliBrowse["browse() [pymobiledevice3/cli/remote.py:160]()"]
    end
    
    F_Bonjour --> C_ServiceInstance
    F_Bonjour --> F_BrowseRemoted
    F_Utils --> F_GetRsds
    F_Utils --> CtxStopRemoted
    F_CliRemote --> CliBrowse
```

Sources: [pymobiledevice3/bonjour.py:26-71](), [pymobiledevice3/remote/utils.py:18-93](), [pymobiledevice3/cli/remote.py:160-182]()

---

# Page: Remote CLI Commands

# Remote CLI Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/__main__.py](pymobiledevice3/__main__.py)
- [pymobiledevice3/cli/cli_common.py](pymobiledevice3/cli/cli_common.py)
- [pymobiledevice3/cli/remote.py](pymobiledevice3/cli/remote.py)
- [pymobiledevice3/exceptions.py](pymobiledevice3/exceptions.py)
- [pymobiledevice3/remote/tunnel_service.py](pymobiledevice3/remote/tunnel_service.py)
- [pymobiledevice3/remote/utils.py](pymobiledevice3/remote/utils.py)
- [pymobiledevice3/tunneld/server.py](pymobiledevice3/tunneld/server.py)
- [pymobiledevice3/tunneld/ws_bridge.py](pymobiledevice3/tunneld/ws_bridge.py)
- [tests/cli/test_cli.py](tests/cli/test_cli.py)
- [tests/test_tunneld_connect.py](tests/test_tunneld_connect.py)
- [tests/test_tunneld_federation.py](tests/test_tunneld_federation.py)
- [tests/test_tunneld_ws_bridge.py](tests/test_tunneld_ws_bridge.py)

</details>



This page documents the CLI commands available in the `remote` command group for establishing and managing RemoteXPC tunnels to iOS 17+ devices. These commands provide user-facing interfaces for device discovery, tunnel creation, pairing, and tunneling daemon operations.

---

## Command Group Overview and Architecture

The `remote` command group is defined as an `InjectingTyper` instance in `pymobiledevice3/cli/remote.py` [pymobiledevice3/cli/remote.py:86-90](). It aggregates utilities to handle RemoteXPC connections using RSD (Remote Service Discovery) and `tunneld` protocols [pymobiledevice3/cli/remote.py:86-90]().

The following diagram bridges the natural language operations of the `remote` group to their underlying code entities:

```mermaid
graph TB
    subgraph NaturalLanguage["User Operations"]
        N1["Browse RSD and WiFi Devices"]
        N2["Run Persistent Tunneld Server"]
        N3["Perform Manual SRP Pairing"]
        N4["Establish Device Tunnel"]
    end

    subgraph CodeSpace["Code Entities in pymobiledevice3/cli/remote.py"]
        C1["cli (InjectingTyper)" ] --> C2["browse (browse)"]
        C1 --> C3["cli_tunneld (cli_tunneld)"]
        C1 --> C4["pair (cli_pair)"]
        C1 --> C5["start-tunnel (cli_start_tunnel)"]

        C2 --> D1["cli_browse() / browse_native_devices()"]
        C3 --> D2["TunneldRunner.create()"]
        C4 --> D3["RemotePairingManualPairingService"]
        C5 --> D4["tunnel_task() / native_tunnel_task()"]
    end

    N1 -.-> C2
    N2 -.-> C3
    N3 -.-> C4
    N4 -.-> C5
```
Sources: [pymobiledevice3/cli/remote.py:86-350](), [pymobiledevice3/cli/cli_common.py:21]()

---

## Detailed Command Reference

### browse
* **Purpose:** Discover iOS devices available for RemoteXPC connections over Bonjour or Apple's native pairing daemon [pymobiledevice3/cli/remote.py:160-181]().
* **Implementation:** [pymobiledevice3/cli/remote.py:160-181]()
* **Behavior:** On macOS, the command defaults to using the native `remoted` tunnel daemon via `browse_native_devices()` [pymobiledevice3/cli/remote.py:174-180](). On other platforms, or when `--no-native` is explicitly passed, it queries Bonjour for USB RSD devices via `browse_rsd()` [pymobiledevice3/cli/remote.py:54-65]() and Wi-Fi pairing services via `browse_remotepairing()` [pymobiledevice3/cli/remote.py:68-76]().

| Argument | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--timeout` | float | `DEFAULT_BONJOUR_TIMEOUT` | Bonjour discovery timeout in seconds [pymobiledevice3/cli/remote.py:163]() |
| `--native / --no-native` | bool | None | Use Apple's `remoted` (macOS default); `--no-native` forces Bonjour browse [pymobiledevice3/cli/remote.py:164-171]() |

Sources: [pymobiledevice3/cli/remote.py:54-83](), [pymobiledevice3/cli/remote.py:160-181]()

---

### start-tunnel
* **Purpose:** Create a RemoteXPC tunnel, establishing a virtual network interface (TUN/TAP) or native proxy.
* **Implementation:** [pymobiledevice3/cli/remote.py:246-301]()
* **Behavior:** Manages tunnel creation via `start_tunnel()` and underlying task dispatchers. Privileged operations require `sudo` unless using the macOS native path or the in-process userspace stack.

| Argument | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--connection-type`, `-t` | ConnectionType | USB | Connection interface (USB or WiFi) |
| `--udid` | str | None | Target device UDID |
| `--protocol`, `-p` | TunnelProtocol | DEFAULT | Transport protocol (QUIC or TCP) |
| `--userspace` | bool | False | Use in-process no-root tunnel stack |
| `--native` | bool | None | Use macOS native `remoted` tunnel |

Sources: [pymobiledevice3/cli/remote.py:246-301](), [pymobiledevice3/remote/module_imports.py:28]()

---

### tunneld
* **Purpose:** Start a persistent HTTP/WebSocket `tunneld` server that monitors and proxies tunnels for connected devices [pymobiledevice3/tunneld/server.py:121-131](), supporting upstream federation via `--upstream` [pymobiledevice3/cli/remote.py:98-106]() and canonical URL normalization via `normalize_upstream_url()` [pymobiledevice3/tunneld/server.py:114-145]().
* **Implementation:** [pymobiledevice3/cli/remote.py:93-158]()

| Argument | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `--host` | str | `127.0.0.1` | Address to bind the server to [pymobiledevice3/cli/remote.py:96]() |
| `--port` | int | `49151` | Port to bind the server to [pymobiledevice3/cli/remote.py:97]() |
| `--upstream` | list[str] | None | URL of another `tunneld` to federate (repeatable) [pymobiledevice3/cli/remote.py:98-106]() |
| `--daemonize`, `-d` | bool | False | Run `tunneld` in the background (Unix only) [pymobiledevice3/cli/remote.py:107]() |
| `--protocol`, `-p` | TunnelProtocol | DEFAULT | Transport protocol [pymobiledevice3/cli/remote.py:108-116]() |

Sources: [pymobiledevice3/cli/remote.py:93-158](), [pymobiledevice3/tunneld/server.py:114-145]()

---

### pair
* **Purpose:** Initiate manual remote pairing (SRP-based) for devices like Apple TV or Corellium instances that do not support standard USB pairing.
* **Implementation:** [pymobiledevice3/cli/remote.py:338-348]() (using `RemotePairingManualPairingService` [pymobiledevice3/remote/tunnel_service.py:38]()).

Sources: [pymobiledevice3/cli/remote.py:338-348](), [pymobiledevice3/remote/tunnel_service.py:38]()

---

### rsd-info
* **Purpose:** Display Remote Service Discovery peer information and advertised capabilities for a connected device.
* **Implementation:** [pymobiledevice3/cli/remote.py:184-190]()

Sources: [pymobiledevice3/cli/remote.py:184-190]()

---

### service
* **Purpose:** Interactively probe or interact with RemoteXPC services exposed by the device over an RSD tunnel.
* **Implementation:** [pymobiledevice3/cli/remote.py:350-360]()

Sources: [pymobiledevice3/cli/remote.py:350-360]()

---

## Transport Selection and `--rsd` Usage

`pymobiledevice3` determines how to reach iOS 17+ developer services through automatic transport selection:

* **Automatic No-Root Tunnel:** If a developer command requires an RSD tunnel and no transport flag is passed, pymobiledevice3 launches a no-root tunnel automatically (`native` on macOS, in-process `userspace` elsewhere).
* **Manual RSD (`--rsd HOST PORT`):** Directs the command to connect to an existing Remote Service Discovery endpoint.
* **Tunneld (`--tunnel UDID` / `--tunnel ''`):** Routes connections through a running `tunneld` server instance, using `TunneldConnectDialer` and `ws_bridge` when connecting across network boundaries [pymobiledevice3/tunneld/api.py:22-87]().
* **Environment Overrides:** Set `PYMOBILEDEVICE3_DEFAULT_FALLBACK` to `native`, `userspace`, or `tunneld` to customize fallback preferences.

Sources: [pymobiledevice3/cli/cli_common.py:42-53](), [pymobiledevice3/tunneld/api.py:22-87]()

---

## Platform-Specific Logic: macOS `remoted` Management

On macOS, system `remoted` manages the USB NCM link. To perform manual RSD discovery or start classic kernel tunnels without conflict, `remoted` is safely suspended and resumed using context managers [pymobiledevice3/remote/utils.py:57-121]().

```mermaid
graph TB
    subgraph NaturalLanguage["Platform Lifecycle Steps"]
        NL1["Acquire macOS remoted Context"]
        NL2["Suspend remoted Process"]
        NL3["Execute RSD / Tunnel Operation"]
        NL4["Resume remoted Process"]
    end

    subgraph CodeSpace["Code Entities in pymobiledevice3/remote/utils.py"]
        CS1["stop_remoted() Context Manager"] --> CS2["stop_remoted_if_required()"]
        CS2 --> CS3["get_remoted_process()"]
        CS3 --> CS4["remoted.suspend()"]
        CS4 --> CS5["Yield Control"]
        CS5 --> CS6["resume_remoted_if_required()"]
        CS6 --> CS7["remoted.resume()"]
    end

    NL1 -.-> CS1
    NL2 -.-> CS4
    NL3 -.-> CS5
    NL4 -.-> CS7
```
Sources: [pymobiledevice3/remote/utils.py:57-121]()

---

## CLI to Code Mapping Reference

| CLI Entity | Code Symbol | File Path |
| :--- | :--- | :--- |
| `remote` group | `cli` (`InjectingTyper`) | [pymobiledevice3/cli/remote.py:86]() |
| `tunneld` command | `cli_tunneld` | [pymobiledevice3/cli/remote.py:93]() |
| `browse` command | `browse` | [pymobiledevice3/cli/remote.py:160]() |
| `rsd-info` command | `rsd_info` | [pymobiledevice3/cli/remote.py:184]() |
| `start-tunnel` command | `cli_start_tunnel` | [pymobiledevice3/cli/remote.py:246]() |
| `pair` command | `cli_pair` | [pymobiledevice3/cli/remote.py:338]() |
| `service` command | `cli_service` | [pymobiledevice3/cli/remote.py:350]() |

Sources: [pymobiledevice3/cli/remote.py:86-360]()

---

# Page: Userspace and Native Network Stacks

# Userspace and Native Network Stacks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/network-stacks.md](docs/guides/network-stacks.md)
- [pymobiledevice3/remote/native_tunnel.py](pymobiledevice3/remote/native_tunnel.py)
- [pymobiledevice3/remote/userspace_tunnel.py](pymobiledevice3/remote/userspace_tunnel.py)
- [tests/remote/test_remote_service_discovery.py](tests/remote/test_remote_service_discovery.py)
- [tests/test_native_tunnel.py](tests/test_native_tunnel.py)
- [tests/test_userspace_tunnel.py](tests/test_userspace_tunnel.py)

</details>



## Purpose and Scope

This document details the architecture and implementation of the alternative networking backends used for iOS 17+ Remote Service Discovery (RSD) and CoreDevice tunneling in `pymobiledevice3`. By default, kernel-based tunnels (`start-tunnel` / `tunneld`) require root privileges to instantiate `utun` interfaces and frequently contend with the macOS system daemon `remoted` over the USB NCM link [docs/guides/network-stacks.md:39-94](). 

To bypass these administrative and platform constraints, `pymobiledevice3` incorporates two specialized stacks:
1. **Userspace PyTCP Stack (`UserspaceRsdTunnel`)**: A root-free, pure-asyncio TCP/IP stack (`pmd-pytcp`) running entirely in-process [pymobiledevice3/remote/userspace_tunnel.py:1-31]().
2. **macOS Native Piggyback Tunnel (`NativeRemotedTunnel`)**: A stock macOS mechanism that coordinates with `com.apple.CoreDevice.remotepairingd` via `libxpc` (`_LibXpc`) to ride Apple's active tunnel without requiring root or conflicting with Xcode/`devicectl` [pymobiledevice3/remote/native_tunnel.py:1-20]().

Sources: [docs/guides/network-stacks.md:39-94](), [pymobiledevice3/remote/userspace_tunnel.py:1-31](), [pymobiledevice3/remote/native_tunnel.py:1-20]()

---

## Userspace PyTCP Stack Architecture

The userspace tunnel replaces the kernel `utun` interface with a pure-Python network stack operating inside the process event loop [pymobiledevice3/remote/userspace_tunnel.py:1-31](). 

### Key Components

* `UserspaceRsdTunnel`: The top-level async context manager handle defined in `pymobiledevice3/remote/userspace_tunnel.py` that provisions the tunnel, initializes the stack, and exposes a connected instance of `RemoteServiceDiscoveryService` [pymobiledevice3/remote/userspace_tunnel.py:7-11]().
* `UserspaceTun`: A drop-in replacement for `pytun_pmd3.TunTapDevice` that bridges L2 packets via a datagram socketpair combined with a 14-byte Ethernet shim, feeding PyTCP's L2 layer directly [pymobiledevice3/remote/userspace_tunnel.py:11-17]().
* `UserspaceDialPlane`: An `asyncio.open_connection`-compatible dialer injected into the RSD service via `open_connection=`. It relays outbound service connections to the device's tunnel address through a Unix socket (or loopback TCP on Windows) into a `pytcp_socket` [pymobiledevice3/remote/userspace_tunnel.py:17-23]().
* `UserspaceUdp`: A UDP socket interface over the stack utilized for inbound device-initiated streams such as `display serve-web` media streams [pymobiledevice3/remote/userspace_tunnel.py:23-25]().

Diagram: Userspace PyTCP Stack Component Interaction
```mermaid
graph TB
    subgraph UserspaceRsdTunnel["UserspaceRsdTunnel"]
        rsd["RemoteServiceDiscoveryService"]
        dp["UserspaceDialPlane"]
        stack["pmd_pytcp.stack"]
        tun["UserspaceTun"]
    end
    dp -->|"pytcp_socket"| stack
    stack -->|"L2 packets"| tun
    tun -->|"datagram socketpair"| cdp["CoreDeviceProxy transport"]

    style UserspaceRsdTunnel fill:none,stroke:#000,stroke-width:2px
    style rsd fill:none,stroke:#000,stroke-width:1px
    style dp fill:none,stroke:#000,stroke-width:1px
    style stack fill:none,stroke:#000,stroke-width:1px
    style tun fill:none,stroke:#000,stroke-width:1px
    style cdp fill:none,stroke:#000,stroke-width:1px
```
Sources: [pymobiledevice3/remote/userspace_tunnel.py:1-60](), [tests/test_userspace_tunnel.py:64-132]()

### Dialing Flow and Port Framing

When a developer service initiates a connection, `UserspaceDialPlane` encodes the target port as a 2-byte header over a local Unix domain socket stream [docs/guides/network-stacks.md:121-146](). The relay listener reads this header, establishes a `pytcp_socket` to the device's IPv6 tunnel address, and bridges data bi-directionally without binding external system ports [docs/guides/network-stacks.md:121-146]().

Sources: [docs/guides/network-stacks.md:121-146](), [pymobiledevice3/remote/userspace_tunnel.py:115-125]()

---

## macOS Native Piggyback Tunnel Architecture

On macOS hosts, `NativeRemotedTunnel` (defined in `pymobiledevice3/remote/native_tunnel.py`) offers an alternative path that queries the OS pairing daemon `com.apple.CoreDevice.remotepairingd` directly through `libxpc` using `ctypes` [pymobiledevice3/remote/native_tunnel.py:1-20]().

### Implementation Mechanics

1. **XPC Communication**: `_LibXpc` binds to `/usr/lib/libSystem.B.dylib` to construct mach service connections against `com.apple.CoreDevice.remotepairingd` [pymobiledevice3/remote/native_tunnel.py:90-110]().
2. **Assertion Generation**: Invoking `RemotePairing.CreateAssertionCommand` returns the device's in-tunnel `tunnelIPAddress` and registers an assertion identifier keeping Apple's system tunnel active [pymobiledevice3/remote/native_tunnel.py:5-12]().
3. **TCP PCB Scanning**: To discover the dynamic RSD port allocated by `remoted`, `parse_tcp_pcbs()` reads `net.inet.tcp.pcblist_n` and matches active IPv6 connections tied to `remoted` targeting the tunnel IP [pymobiledevice3/remote/native_tunnel.py:12-16](), [tests/test_native_tunnel.py:13-37]().
4. **Handshake & Retry**: Connects a standard TCP socket to `[tunnelIPAddress]:rsd_port` and executes the RSD check-in handshake via `RemoteServiceDiscoveryService`, incorporating retries to handle post-tunnel connection resets [pymobiledevice3/remote/native_tunnel.py:14-16](), [tests/test_native_tunnel.py:111-164]().

Diagram: macOS Native Piggyback Tunnel Data Flow
```mermaid
graph TB
    subgraph NativeTunnel["NativeRemotedTunnel"]
        libxpc["_LibXpc"]
        daemon["com.apple.CoreDevice.remotepairingd"]
        pcb["parse_tcp_pcbs"]
        rsd["RemoteServiceDiscoveryService"]
    end
    libxpc -->|"XPC command"| daemon
    daemon -->|"tunnelIPAddress"| pcb
    pcb -->|"net.inet.tcp.pcblist_n"| rsd

    style NativeTunnel fill:none,stroke:#000,stroke-width:2px
    style libxpc fill:none,stroke:#000,stroke-width:1px
    style daemon fill:none,stroke:#000,stroke-width:1px
    style pcb fill:none,stroke:#000,stroke-width:1px
    style rsd fill:none,stroke:#000,stroke-width:1px
```
Sources: [pymobiledevice3/remote/native_tunnel.py:1-140](), [tests/test_native_tunnel.py:13-53]()

---

## Sysctl Tunings and Performance Profiles

The userspace PyTCP stack relies on specific sysctl configurations defined in `throughput_sysctls()` within `pymobiledevice3/remote/userspace_tunnel.py` to eliminate throughput bottlenecks typical of naive userspace network implementations [pymobiledevice3/remote/userspace_tunnel.py:76-125](), [tests/test_userspace_tunnel.py:35-61]().

| Sysctl Knob | Default / Value | Description |
| :--- | :--- | :--- |
| `tcp.rcv_wnd_max` | `4 * 1024 * 1024` (4 MiB) | Maximizes the bandwidth-delay product to allow high throughput during bulk downloads (e.g., DSC fetching). |
| `tcp.default.base_mss` | `1400` | Seeds host-to-device segment size at a safe baseline (`1400 - 60` payload) while allowing `tcp.mtu_probing` (PLPMTUD) to scale upwards safely. |
| `tcp.delayed_ack.delay_ms` | `1` | Reduces delayed ACK timeout from 100 ms to 1 ms to prevent Nagle-holding delays on command-response loops (e.g., DTX/RemoteXPC round trips). |
| `tcp.rto.min_ms` | `200` | Lowers retransmission timeout floor from 1000 ms to 200 ms to accelerate error recovery over low-latency USB/Wi-Fi tunnels. |

Sources: [pymobiledevice3/remote/userspace_tunnel.py:76-125](), [tests/test_userspace_tunnel.py:35-61]()

---

# Page: CoreDevice Services

# CoreDevice Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/remote/core_device/__init__.py](pymobiledevice3/remote/core_device/__init__.py)
- [pymobiledevice3/remote/core_device/app_service.py](pymobiledevice3/remote/core_device/app_service.py)
- [pymobiledevice3/remote/core_device/configuration_service.py](pymobiledevice3/remote/core_device/configuration_service.py)
- [pymobiledevice3/remote/core_device/core_device_service.py](pymobiledevice3/remote/core_device/core_device_service.py)
- [pymobiledevice3/remote/core_device/device_info.py](pymobiledevice3/remote/core_device/device_info.py)
- [pymobiledevice3/remote/core_device/diagnostics_service.py](pymobiledevice3/remote/core_device/diagnostics_service.py)
- [pymobiledevice3/remote/core_device/file_service.py](pymobiledevice3/remote/core_device/file_service.py)
- [pymobiledevice3/remote/core_device/icon_service.py](pymobiledevice3/remote/core_device/icon_service.py)
- [pymobiledevice3/remote/remote_service.py](pymobiledevice3/remote/remote_service.py)
- [tests/remote/core_device/test_app_service.py](tests/remote/core_device/test_app_service.py)
- [tests/remote/core_device/test_core_device_service.py](tests/remote/core_device/test_core_device_service.py)
- [tests/remote/core_device/test_display_service.py](tests/remote/core_device/test_display_service.py)
- [tests/remote/core_device/test_file_service.py](tests/remote/core_device/test_file_service.py)
- [tests/remote/core_device/test_icon_service.py](tests/remote/core_device/test_icon_service.py)

</details>



## Purpose and Scope

The `pymobiledevice3.remote.core_device` package implements high-level device interaction services running over RemoteXPC for modern iOS devices (iOS 17+ via Remote Service Discovery / RSD tunnels). These services wrap Xcode's CoreDevice DDI (Developer Disk Image) protocols, enabling application management, device inspection, diagnostics collection, remote filesystem access, configuration adjustments, display streaming, and icon extraction [pymobiledevice3/remote/core_device/core_device_service.py:1-43](), [pymobiledevice3/remote/core_device/display_service.py:48-57]().

Sources: `pymobiledevice3/remote/core_device/core_device_service.py:1-43`, `pymobiledevice3/remote/core_device/display_service.py:48-57`

---

## CoreDevice Protocol Infrastructure and Base Class

All CoreDevice services inherit from `CoreDeviceService`, which itself extends `RemoteService` [pymobiledevice3/remote/core_device/core_device_service.py:66-66](), [pymobiledevice3/remote/remote_service.py:9-10](). It standardizes the construction of RemoteXPC request dictionaries, including protocol versioning (`CoreDevice.CoreDeviceDDIProtocolVersion`), version dictionaries (`CoreDevice.coreDeviceVersion`), invocation identifiers, feature specifiers (`CoreDevice.featureIdentifier`), and input payloads (`CoreDevice.input`) [pymobiledevice3/remote/core_device/core_device_service.py:67-93](). Streaming features utilize side-channel XPC messaging via `stream_invoke()` with client-generated side-channel proxy structures [pymobiledevice3/remote/core_device/core_device_service.py:95-135](). Structured errors returned by the daemon are parsed into `CoreDeviceError` objects carrying error codes and descriptions via `_core_device_error()` [pymobiledevice3/remote/core_device/core_device_service.py:22-44]().

```mermaid
classDiagram
    class RemoteService {
        +str service_name
        +RemoteServiceDiscoveryService rsd
        +connect()
        +close()
    }
    class CoreDeviceService {
        +invoke(feature_identifier, input_, action_identifier)
        +stream_invoke(feature_identifier, input_)
    }
    class AppServiceService {
        +SERVICE_NAME = "com.apple.coredevice.appservice"
        +list_apps()
        +launch_application()
        +list_processes()
        +stream_apps()
        +stream_processes()
    }
    class DeviceInfoService {
        +SERVICE_NAME = "com.apple.coredevice.deviceinfo"
        +get_device_info()
        +get_display_info()
        +query_mobilegestalt()
        +get_lockstate()
    }
    class FileServiceService {
        +CTRL_SERVICE_NAME = "com.apple.coredevice.fileservice.control"
        +connect()
        +retrieve_directory_list()
        +retrieve_file()
        +propose_empty_file()
    }
    class ConfigurationService {
        +SERVICE_NAME = "com.apple.coredevice.configuration"
        +get_user_interface_style()
        +set_liquid_glass_opacity()
    }
    class DisplayService {
        +SERVICE_NAME = "com.apple.coredevice.displayservice"
        +get_media_support_info()
        +start_video_stream()
    }

    RemoteService <|-- CoreDeviceService
    CoreDeviceService <|-- AppServiceService
    CoreDeviceService <|-- DeviceInfoService
    CoreDeviceService <|-- FileServiceService
    CoreDeviceService <|-- ConfigurationService
    CoreDeviceService <|-- DisplayService
```

*Figure 1: Code Entity Space mapping for CoreDevice service base classes and implementations (`CoreDeviceService`, `AppServiceService`, `DeviceInfoService`, `FileServiceService`, `ConfigurationService`, `DisplayService`).*

Sources: `pymobiledevice3/remote/core_device/core_device_service.py:22-136`, `pymobiledevice3/remote/remote_service.py:9-41`, `pymobiledevice3/remote/core_device/app_service.py:13-165`, `pymobiledevice3/remote/core_device/device_info.py:7-42`, `pymobiledevice3/remote/core_device/file_service.py:42-121`, `pymobiledevice3/remote/core_device/configuration_service.py:22-38`, `pymobiledevice3/remote/core_device/display_service.py:48-57`

---

## Application Management (`AppServiceService`)

The `AppServiceService` class (`com.apple.coredevice.appservice`) handles application inventory, streaming application/process lists, application launching, executable spawning, and process token retrieval [pymobiledevice3/remote/core_device/app_service.py:13-165]().

| Method Name | Feature Identifier / Action | Description |
| :--- | :--- | :--- |
| `list_apps()` | `com.apple.coredevice.feature.listapps` / `streamapplist` | Retrieves installed applications with optional filtering (app clips, hidden, removable, default apps) [pymobiledevice3/remote/core_device/app_service.py:23-55](). |
| `launch_application()` | `com.apple.coredevice.feature.launchapplication` | Launches an app with specified arguments, environment variables, and execution options [pymobiledevice3/remote/core_device/app_service.py:57-84](). |
| `list_processes()` | `com.apple.coredevice.feature.listprocesses` | Queries active process tokens on the device [pymobiledevice3/remote/core_device/app_service.py:86-88](). |
| `stream_apps()` | `com.apple.coredevice.feature.streamapplist` | Streams app listings incrementally using side-channel XPC messaging [pymobiledevice3/remote/core_device/app_service.py:90-118](). |
| `stream_processes()` | `com.apple.coredevice.feature.streamprocesslist` | Streams the active process tokens incrementally [pymobiledevice3/remote/core_device/app_service.py:120-126](). |
| `spawn_executable()` | `com.apple.coredevice.feature.spawnexecutable` | Spawns a raw binary executable on permitted devices [pymobiledevice3/remote/core_device/app_service.py:136-164](). |

Sources: `pymobiledevice3/remote/core_device/app_service.py:13-165`

---

## Device Information and Gestalt Querying (`DeviceInfoService`)

The `DeviceInfoService` class (`com.apple.coredevice.deviceinfo`) exposes device hardware/software attributes, display parameters, MobileGestalt property queries, and screen lock state [pymobiledevice3/remote/core_device/device_info.py:7-41]().

| Method Name | Feature Identifier | Description |
| :--- | :--- | :--- |
| `get_device_info()` | `com.apple.coredevice.feature.getdeviceinfo` | Retrieves core hardware and OS metadata [pymobiledevice3/remote/core_device/device_info.py:17-21](). |
| `get_display_info()` | `com.apple.coredevice.feature.getdisplayinfo` | Queries screen geometry, scale, and resolution metrics [pymobiledevice3/remote/core_device/device_info.py:23-27](). |
| `query_mobilegestalt()` | `com.apple.coredevice.feature.querymobilegestalt` | Queries arbitrary MobileGestalt keys [pymobiledevice3/remote/core_device/device_info.py:29-35](). |
| `get_lockstate()` | `com.apple.coredevice.feature.getlockstate` | Returns whether the device screen is currently locked [pymobiledevice3/remote/core_device/device_info.py:37-41](). |

Sources: `pymobiledevice3/remote/core_device/device_info.py:7-42`

---

## Diagnostics and Sysdiagnose Capture (`DiagnosticsServiceService`)

The `DiagnosticsServiceService` class (`com.apple.coredevice.diagnosticsservice`) interfaces with device diagnostic features [pymobiledevice3/remote/core_device/diagnostics_service.py:15-34]().

- **`capture_sysdiagnose(is_dry_run: bool)`**: Invokes `com.apple.coredevice.feature.capturesysdiagnose` to initiate a sysdiagnose collection and returns a `SysDiagnoseResponse` wrapping expected length, preferred filename, and an asynchronous chunk generator (`iter_file_chunks`) for file retrieval [pymobiledevice3/remote/core_device/diagnostics_service.py:25-34]().

Sources: `pymobiledevice3/remote/core_device/diagnostics_service.py:15-34`

---

## Filesystem Control and Data Transfer (`FileServiceService`)

The `FileServiceService` class manages remote sandbox container filesystems across different security domains using a control session channel (`com.apple.coredevice.fileservice.control`) combined with a separate binary data channel (`com.apple.coredevice.fileservice.data`) [pymobiledevice3/remote/core_device/file_service.py:42-121]().

### Supported Domains (`Domain`)
- `APP_DATA_CONTAINER` (1) [pymobiledevice3/remote/core_device/file_service.py:22-23]()
- `APP_GROUP_DATA_CONTAINER` (2) [pymobiledevice3/remote/core_device/file_service.py:22-24]()
- `TEMPORARY` (3) [pymobiledevice3/remote/core_device/file_service.py:22-25]()
- `SYSTEM_CRASH_LOGS` (5) [pymobiledevice3/remote/core_device/file_service.py:22-26]()

```mermaid
sequenceDiagram
    participant Client as FileServiceService
    participant Ctrl as ControlService["com.apple.coredevice.fileservice.control"]
    participant Data as DataService["com.apple.coredevice.fileservice.data"]

    Client->>Ctrl: "connect() + CreateSession(Domain, Identifier)"
    Ctrl-->>Client: "NewSessionID"
    Client->>Ctrl: "RetrieveFile(Path, SessionID)"
    Ctrl-->>Client: "Response token + NewFileID"
    Client->>Data: "open_connection()"
    Client->>Data: "Send magic header (rwb!FILE + IDs)"
    Data-->>Client: "Stream binary file chunks"
```

*Figure 2: Data flow for file retrieval over control and data ports involving `FileServiceService`, `connect()`, and `retrieve_file()`.*

Sources: `pymobiledevice3/remote/core_device/file_service.py:22-121`

---

## Device Configuration and Accessibility (`ConfigurationService`)

The `ConfigurationService` class (`com.apple.coredevice.configuration`) reads and writes system configuration knobs and accessibility parameters via direct RemoteXPC actions [pymobiledevice3/remote/core_device/configuration_service.py:22-147](). Floating point parameters (such as liquid-glass opacity or color filter intensity) are normalized through `_to_float32()` to match binary32 precision expected by daemon Swift decoders [pymobiledevice3/remote/core_device/configuration_service.py:8-20]().

| Action Identifier | Method Name | Description |
| :--- | :--- | :--- |
| `getuserinterfacestyle` / `setuserinterfacestyle` | `get_user_interface_style()` / `set_user_interface_style()` | Toggles system appearance between `"dark"` and `"light"` [pymobiledevice3/remote/core_device/configuration_service.py:40-52](). |
| `setliquidglassconfiguration` | `set_liquid_glass_opacity()` | Adjusts system rendering opacity (`0.0..1.0`) using IEEE-754 binary32 float rounding [pymobiledevice3/remote/core_device/configuration_service.py:54-61](). |
| `getcolorfilter` / `setcolorfilter` | `get_color_filter()` / `set_color_filter()` | Configures display color filters and intensities [pymobiledevice3/remote/core_device/configuration_service.py:63-91](). |
| `getdevicetextsize` / `setdevicetextsize` | `get_device_text_size()` / `set_device_text_size()` | Manages dynamic text scaling sizes [pymobiledevice3/remote/core_device/configuration_service.py:93-104](). |
| `getreducemotion` / `setreducemotion` | `get_reduce_motion()` / `set_reduce_motion()` | Toggles accessibility reduce motion [pymobiledevice3/remote/core_device/configuration_service.py:106-116](). |
| `setdeviceincreasecontrast` | `set_increase_contrast()` | Toggles high contrast mode [pymobiledevice3/remote/core_device/configuration_service.py:118-123](). |
| `getshowborders` / `setshowborders` | `get_show_borders()` / `set_show_borders()` | Toggles layout debug borders overlay [pymobiledevice3/remote/core_device/configuration_service.py:125-135](). |
| `getreducetransparency` / `setreducetransparency` | `get_reduce_transparency()` / `set_reduce_transparency()` | Toggles reduce transparency setting [pymobiledevice3/remote/core_device/configuration_service.py:137-147](). |

Sources: `pymobiledevice3/remote/core_device/configuration_service.py:8-148`

---

## Application Icon Retrieval (`IconService`)

The `IconService` class (`com.apple.coredevice.iconservice`) fetches high-resolution application icons as rendered PNGs [pymobiledevice3/remote/core_device/icon_service.py:34-50]().

- **`fetch_icon()`**: Accepts either a `bundle_identifier` or an `app_path`, along with point dimensions (`width`, `height`), `scale` (normalized through float32 rounding), and `allow_placeholder` [pymobiledevice3/remote/core_device/icon_service.py:47-84](). Returns an `AppIcon` dataclass instance containing raw `png_data`, `pixel_size`, `size`, `scale`, and `is_placeholder` status [pymobiledevice3/remote/core_device/icon_service.py:54-65]().

Sources: `pymobiledevice3/remote/core_device/icon_service.py:34-97`, `tests/remote/core_device/test_icon_service.py:54-65`

---

## Display and Media Stream Service (`DisplayService`)

The `DisplayService` class (`com.apple.coredevice.displayservice`) manages media streaming capabilities, returning device media support info and server status, as well as initiating RTP video streams via `start_video_stream()` [pymobiledevice3/remote/core_device/display_service.py:48-147](). 

- **Camera/Microphone Conflicts**: When foreground applications (such as Camera or Voice Memos) hold device sensors, CoreDevice returns error code `9022` (`MEDIA_IN_USE_ERROR_CODE`) [pymobiledevice3/remote/core_device/display_service.py:15-37](). `is_media_in_use_error()` checks exceptions against this condition [pymobiledevice3/remote/core_device/display_service.py:35-37]().

Sources: `pymobiledevice3/remote/core_device/display_service.py:1-147`

---

# Page: Developer Tools and Instrumentation

# Developer Tools and Instrumentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/cli/developer/__init__.py](pymobiledevice3/cli/developer/__init__.py)
- [pymobiledevice3/dtx/README.md](pymobiledevice3/dtx/README.md)
- [pymobiledevice3/dtx/__init__.py](pymobiledevice3/dtx/__init__.py)
- [pymobiledevice3/dtx/channel.py](pymobiledevice3/dtx/channel.py)
- [pymobiledevice3/dtx/connection.py](pymobiledevice3/dtx/connection.py)
- [pymobiledevice3/dtx/context.py](pymobiledevice3/dtx/context.py)
- [pymobiledevice3/dtx/service.py](pymobiledevice3/dtx/service.py)
- [pymobiledevice3/dtx_service.py](pymobiledevice3/dtx_service.py)
- [pymobiledevice3/dtx_service_provider.py](pymobiledevice3/dtx_service_provider.py)
- [pymobiledevice3/services/dvt/instruments/__init__.py](pymobiledevice3/services/dvt/instruments/__init__.py)

</details>



This document covers the DVT (Developer Tools) protocol and Instruments-based developer services available through PyMobileDevice3. These tools provide access to profiling, process control, system monitoring, application management, screen streaming, and debugging facilities required during iOS development and analysis.

For XCUITest execution and UI automation, see [Testing and UI Automation](#5). For system logging and network packet capture, see [System Services and Diagnostics](#6).

## Overview

The DVT architecture provides programmatic access to Apple's Instruments framework and developer services. Communication is conducted primarily over the DTX protocol stack, targeting either the lockdown secure proxy or remote service discovery (RSD) endpoints on iOS 17+.

**Key Developer Service Categories:**

| Category | Primary Classes / Services | Purpose |
|----------|--------------------------|---------|
| Transport & Provider | `DvtProvider`, `DtxServiceProvider`, `DTXConnection` | Establishes multiplexed DTX channels and manages connection lifecycles [pymobiledevice3/dtx_service_provider.py:44-68](), [pymobiledevice3/dtx/connection.py:43-60]() |
| Profiling & Tracing | `CoreProfileSessionTap`, `KdBufStream` | Kernel debug tracing, stackshots, and CPU profiling [pymobiledevice3/dtx/__init__.py:53-54]() |
| System Monitoring | `Sysmontap`, `NetworkMonitor`, `EnergyMonitor` | Real-time process resource metrics, network sockets, energy cost [pymobiledevice3/cli/developer/__init__.py:110-118]() |
| Process & Apps | `ProcessControl`, `ApplicationListing`, `DeviceInfo` | Lifecycle control (launch, kill, signal), application metadata [pymobiledevice3/cli/developer/__init__.py:110-112]() |
| Diagnostics & UI | `ActivityTraceTap`, `Graphics`, `Screenshot`, `ConditionInducer` | oslog streaming, GPU stats, screenshots, network/thermal conditions [pymobiledevice3/cli/developer/__init__.py:113-118]() |

Sources: [pymobiledevice3/dtx_service_provider.py:44-68](), [pymobiledevice3/dtx/connection.py:43-60](), [pymobiledevice3/dtx/__init__.py:53-54](), [pymobiledevice3/cli/developer/__init__.py:110-118]()

---

## 4.1 DVT Provider and Service Architecture

The `DvtProvider` class establishes and manages the DTX connection to the remote instruments server. The underlying `DTXConnection` handles message framing, channel multiplexing, and capability exchanges [pymobiledevice3/dtx/connection.py:43-60](). `DtxServiceProvider` acts as the base class managing the connection lifecycle [pymobiledevice3/dtx_service_provider.py:44-68](), while `DTXService` wires decorators to channel callbacks [pymobiledevice3/dtx/service.py:15-18]().

Title: DTX Protocol Entity Mapping
```mermaid
graph TB
    subgraph "Natural Language Space"
        Conn["DTX Connection"]
        Chan["Logical Channel"]
        Svc["Developer Service"]
        Control["Control Service"]
        Provider["DVT Provider"]
    end

    subgraph "Code Entity Space"
        DTXConnection["DTXConnection<br/>'pymobiledevice3/dtx/connection.py'"]
        DTXChannel["DTXChannel<br/>'pymobiledevice3/dtx/channel.py'"]
        DTXService["DTXService<br/>'pymobiledevice3/dtx/service.py'"]
        DTXControlService["DTXControlService<br/>'pymobiledevice3/dtx/service.py'"]
        DtxServiceProvider["DtxServiceProvider<br/>'pymobiledevice3/dtx_service_provider.py'"]
    end

    Conn --- DTXConnection
    Chan --- DTXChannel
    Svc --- DTXService
    Control --- DTXControlService
    Provider --- DtxServiceProvider
    
    DtxServiceProvider -- "manages" --> DTXConnection
    DTXConnection -- "multiplexes" --> DTXChannel
    DTXChannel -- "wires to" --> DTXService
    DTXConnection -- "owns" --> DTXControlService
```
Sources: [pymobiledevice3/dtx/connection.py:43-60](), [pymobiledevice3/dtx_service_provider.py:44-68](), [pymobiledevice3/dtx/service.py:15-18]()

For details, see [DVT Provider and Service Architecture](#4.1).

Sources: [pymobiledevice3/dtx/connection.py:43-60](), [pymobiledevice3/dtx_service_provider.py:44-68](), [pymobiledevice3/dtx/service.py:15-18]()

---

## 4.2 Core Profile Session and CPU Tracing

Kernel-level profiling and tracing are driven by `CoreProfileSessionTap`. This component coordinates stackshots, `kdebug` recording, and kcdata parsing via `KdBufStream`, using a producer-consumer architecture over DTX queues [pymobiledevice3/dtx/__init__.py:53-54]().

For details, see [Core Profile Session and CPU Tracing](#4.2).

Sources: [pymobiledevice3/dtx/__init__.py:53-54]()

---

## 4.3 System Monitoring (Sysmontap)

`Sysmontap` enables real-time observation of process and system attributes, such as CPU consumption, memory footprints, and thread states. It integrates with the CLI through commands under `pymobiledevice3/cli/developer/dvt/sysmon.py` to stream metrics in text or NDJSON formats [pymobiledevice3/cli/developer/__init__.py:26]().

Title: Sysmon Tap Data Pipeline
```mermaid
graph TB
    subgraph "Natural Language Space"
        CLI["Sysmon CLI Command"]
        Tap["Sysmontap Instrument"]
        Parser["Plist / Archiver Decoder"]
        Stream["Async NDJSON Stream"]
    end

    subgraph "Code Entity Space"
        SysmonCLI["sysmon.py<br/>'pymobiledevice3/cli/developer/dvt/sysmon.py'"]
        SysmontapSvc["Sysmontap<br/>'pymobiledevice3/services/dvt/instruments/sysmontap.py'"]
        Unarchiver["archiver.unarchive<br/>'bpylist2/archiver.py'"]
        AsyncIter["AsyncIterator<br/>'collections.abc'"]
    end

    CLI --- SysmonCLI
    Tap --- SysmontapSvc
    Parser --- Unarchiver
    Stream --- AsyncIter

    SysmonCLI -- "consumes" --> AsyncIter
    SysmontapSvc -- "yields samples via" --> AsyncIter
    SysmontapSvc -- "decodes payloads using" --> Unarchiver
```
Sources: [pymobiledevice3/cli/developer/__init__.py:26]()

For details, see [System Monitoring (Sysmontap)](#4.3).

Sources: [pymobiledevice3/cli/developer/__init__.py:26]()

---

## 4.4 Process Control and Application Listing

Process management and application inventory queries are performed via `ProcessControl`, `DeviceInfo`, and `ApplicationListing` [pymobiledevice3/cli/developer/__init__.py:110-112](). These classes support launching apps, killing processes, sending signals, lifting memory limits (jetsam), and enumerating installed application bundles [pymobiledevice3/cli/developer/dvt/__init__.py:115-151]().

For details, see [Process Control and Application Listing](#4.4).

Sources: [pymobiledevice3/cli/developer/__init__.py:110-112]()

---

## 4.5 Activity Trace and Network Monitoring

Advanced diagnostics, such as unified logging (`ActivityTraceTap`), network socket monitoring (`NetworkMonitor`), power and energy profiling (`EnergyMonitor`), graphics metrics (`Graphics`), condition induction (`ConditionInducer`), screenshots, and location simulation, are exposed through specialized DVT instruments [pymobiledevice3/cli/developer/__init__.py:113-118]().

For details, see [Activity Trace and Network Monitoring](#4.5).

Sources: [pymobiledevice3/cli/developer/__init__.py:113-118]()

---

## 4.6 Developer Mode and Disk Images

Before any DVT or Instruments service can be reached, the target device must have Developer Mode enabled via AMFI and a matching Developer Disk Image (DDI) mounted using `MobileImageMounter`. On iOS 17+, cryptographic validation (`cryptexd`) and personalized DDIs are handled alongside network tunnel establishment [pymobiledevice3/cli/developer/__init__.py:61-71]().

For details, see [Developer Mode and Disk Images](#4.6).

Sources: [pymobiledevice3/cli/developer/__init__.py:61-71]()

---

## 4.7 Screen Streaming and Remote Display

The CoreDevice display stack provides remote screen viewing capabilities using HEVC/RTP streaming protocols. PyMobileDevice3 includes built-in servers such as `ScreenStreamServer` and `VncStreamServer`, alongside HID input injection, exposed via the `serve-web` and `serve-vnc` CLI commands [pymobiledevice3/cli/developer/__init__.py:80]().

For details, see [Screen Streaming and Remote Display](#4.7).

Sources: [pymobiledevice3/cli/developer/__init__.py:80]()

---

## 4.8 Symbol Fetching and Debugserver

Debugging and symbol resolution utilities (`dtfetchsymbols`, `remote_fetch_symbols`, and `dsc_uuid_map`) allow extraction and mapping of shared cache symbols. Furthermore, `debugserver` and `debugserver_applist` proxy management facilitate LLDB attachment for remote debugging sessions [pymobiledevice3/cli/developer/__init__.py:14]().

For details, see [Symbol Fetching and Debugserver](#4.8).

Sources: [pymobiledevice3/cli/developer/__init__.py:14]()

---

# Page: DVT Provider and Service Architecture

# DVT Provider and Service Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/construct_compat.py](pymobiledevice3/construct_compat.py)
- [pymobiledevice3/dtx/DEVELOPMENT.md](pymobiledevice3/dtx/DEVELOPMENT.md)
- [pymobiledevice3/dtx/README.md](pymobiledevice3/dtx/README.md)
- [pymobiledevice3/dtx/__init__.py](pymobiledevice3/dtx/__init__.py)
- [pymobiledevice3/dtx/_reader.py](pymobiledevice3/dtx/_reader.py)
- [pymobiledevice3/dtx/_sender.py](pymobiledevice3/dtx/_sender.py)
- [pymobiledevice3/dtx/channel.py](pymobiledevice3/dtx/channel.py)
- [pymobiledevice3/dtx/connection.py](pymobiledevice3/dtx/connection.py)
- [pymobiledevice3/dtx/context.py](pymobiledevice3/dtx/context.py)
- [pymobiledevice3/dtx/exceptions.py](pymobiledevice3/dtx/exceptions.py)
- [pymobiledevice3/dtx/fragment.py](pymobiledevice3/dtx/fragment.py)
- [pymobiledevice3/dtx/fragmenter.py](pymobiledevice3/dtx/fragmenter.py)
- [pymobiledevice3/dtx/message.py](pymobiledevice3/dtx/message.py)
- [pymobiledevice3/dtx/message_aux.py](pymobiledevice3/dtx/message_aux.py)
- [pymobiledevice3/dtx/ns_types.py](pymobiledevice3/dtx/ns_types.py)
- [pymobiledevice3/dtx/primitives.py](pymobiledevice3/dtx/primitives.py)
- [pymobiledevice3/dtx/service.py](pymobiledevice3/dtx/service.py)
- [pymobiledevice3/dtx/structs.py](pymobiledevice3/dtx/structs.py)
- [pymobiledevice3/dtx_service.py](pymobiledevice3/dtx_service.py)
- [pymobiledevice3/dtx_service_provider.py](pymobiledevice3/dtx_service_provider.py)
- [tests/dtx/test_sender.py](tests/dtx/test_sender.py)
- [tests/services/test_xctest_types.py](tests/services/test_xctest_types.py)

</details>



## Purpose and Scope

This page documents the DVT (Developer Tools eXchange) architecture in `pymobiledevice3`. It explains the `DvtProvider` (and its underlying lockdown/RSD service `DVTSecureSocketProxy`), `DtxServiceProvider`, the underlying DTX protocol implementation (`DTXConnection`, `DTXService`, `DTXChannel`, `DTXFragmenter`, message encoding, and primitive types), and the Instruments service ecosystem used for profiling, process control, and XCUITest execution.

Sources: [pymobiledevice3/dtx/connection.py:1-18](), [pymobiledevice3/dtx_service_provider.py:1-43]()

---

## Architecture Overview

The DVT stack is a layered architecture that bridges high-level Python APIs to Apple's binary `DTServiceHub` protocol and Instruments services.

### System Components Diagram

```mermaid
graph TD
    subgraph "Application_Space"
        CLI_developer_shell["CLI_developer_shell"] -- "uses" --> DtxServiceProvider["DtxServiceProvider"]
        Instruments_Services["Instruments_Services"] -- "subclass" --> DTXService["DTXService"]
    end

    subgraph "DVT_Service_Layer"
        DtxServiceProvider -- "manages" --> DTXConnection["DTXConnection"]
        DTXConnection -- "owns" --> DTXChannel["DTXChannel"]
        DTXConnection -- "uses" --> DTXContext["DTXContext"]
        DTXConnection -- "has" --> DTXControlService["DTXControlService"]
    end

    subgraph "DTX_Protocol_Internals"
        DTXConnection -- "mixes" --> _DTXReaderMixin["_DTXReaderMixin"]
        DTXConnection -- "mixes" --> _DTXSenderMixin["_DTXSenderMixin"]
        _DTXReaderMixin -- "reassembles" --> DTXFragmenter["DTXFragmenter"]
        DTXFragmenter -- "produces" --> DTXMessage["DTXMessage"]
    end

    subgraph "Transport"
        DTXConnection -- "wraps" --> asyncio_StreamWriter["asyncio.StreamWriter"]
        DTXConnection -- "wraps" --> asyncio_StreamReader["asyncio.StreamReader"]
    end
```

Sources: [pymobiledevice3/dtx/connection.py:43-146](), [pymobiledevice3/dtx/context.py:1-80](), [pymobiledevice3/dtx/service.py:15-18]()

---

## DTX Protocol Internals

The DTX protocol is a multiplexed, fragment-based binary protocol. Every exchange consists of one or more fragments sent over a reliable stream.

### Fragment and Message Structure

A **Fragment** is the atomic unit of transmission. If a message is larger than the maximum fragment size (`128 KiB`), it is split into multiple fragments [pymobiledevice3/dtx/structs.py:16-17]().

*   **Fragment Header:** A 32-byte header (minimum) containing magic (`0x1F3D5B79`), index, count, and channel code [pymobiledevice3/dtx/structs.py:57-77](), [pymobiledevice3/dtx/fragment.py:43-84]().
*   **Message Payload:** Fully assembled fragments reveal a **Payload Header** (16 bytes) followed by an auxiliary dictionary and the primary payload [pymobiledevice3/dtx/structs.py:87-100](), [pymobiledevice3/dtx/message.py:145-165]().

Sources: [pymobiledevice3/dtx/structs.py:1-107](), [pymobiledevice3/dtx/fragment.py:43-84](), [pymobiledevice3/dtx/message.py:145-165]()

### Fragment Reassembly Logic Flow

```mermaid
sequenceDiagram
    participant Stream as "asyncio.StreamReader"
    participant Reader as "_DTXReaderMixin"
    participant Frag as "DTXFragmenter"
    participant Dispatch as "DTXChannel"

    Stream->>Reader: "DTXFragment (index=0, count=N)"
    Reader->>Frag: "DTXFragmenter(fragment)"
    Note over Reader,Frag: "Buffer pre-allocated based on declared_size"
    Stream->>Reader: "DTXFragment (index=1..N-1)"
    Reader->>Frag: "add(fragment)"
    Frag-->>Reader: "assemble() -> (raw_bytes, metadata)"
    Reader->>Dispatch: "_handle_dispatch / _handle_data"
```

Sources: [pymobiledevice3/dtx/connection.py:83-84](), [pymobiledevice3/dtx/_reader.py:1-150](), [pymobiledevice3/dtx/fragment.py:69-84](), [pymobiledevice3/dtx/fragmenter.py:1-40]()

---

## Connection and Channel Management

### DTXConnection

`DTXConnection` manages the lifecycle of a DTX session, including the initial capability handshake.
- **Capability Handshake:** Upon connection, both sides exchange `_notifyOfPublishedCapabilities:`. PyMobileDevice3 identifies as `com.apple.private.DTXConnection` [pymobiledevice3/dtx/connection.py:61-64](), [pymobiledevice3/dtx/connection.py:128-142]().
- **Channel 0:** The implicit control channel used for opening and canceling other service channels via `DTXControlService` [pymobiledevice3/dtx/connection.py:116-121]().

Sources: [pymobiledevice3/dtx/connection.py:43-146]()

### DTXChannel and Method Invocation

Channels provide logical separation for different Instruments services.
- **Invoke:** Sends a `DISPATCH` message. Python names like `runningProcesses` are mapped to Objective-C selectors via `_python_name_to_objc_selector` [pymobiledevice3/dtx/service.py:128-149](), [pymobiledevice3/dtx/channel.py:76-87]().
- **Reply Handling:** The `_unwrap_reply` method awaits a correlated reply and unwraps `OK`, `OBJECT`, or `ERROR` (as `NSError`) payloads [pymobiledevice3/dtx/channel.py:109-131]().

Sources: [pymobiledevice3/dtx/channel.py:41-132](), [pymobiledevice3/dtx/service.py:115-150]()

---

## Service Implementation Pattern

Services are implemented using the `DTXService` base class and a set of decorators to handle different message types.

### Key Decorators and Types

| Decorator | Role | Implementation |
| :--- | :--- | :--- |
| `@dtx_method` | Outgoing RPC | Declares an outgoing ObjC selector call. [pymobiledevice3/dtx/service.py:188-212]() |
| `@dtx_on_invoke` | Incoming RPC | Registers a handler for a specific incoming selector. [pymobiledevice3/dtx/service.py:215-242]() |
| `@dtx_on_data` | Raw Data | Handles incoming `DATA` frames (raw bytes). [pymobiledevice3/dtx/service.py:245-253]() |
| `@dtx_on_notification` | Events | Handles incoming server-initiated `OBJECT/OK`. [pymobiledevice3/dtx/service.py:256-264]() |

Sources: [pymobiledevice3/dtx/service.py:1-264]()

### DtxServiceProvider and DvtProvider

`DtxServiceProvider` simplifies the process of starting a lockdown/RSD service and wrapping it in a `DTXConnection`. `DvtProvider` is the specific implementation for Instruments services, communicating via `com.apple.instruments.remoteserver.DVTSecureSocketProxy` [pymobiledevice3/dtx_service_provider.py:16-19](), [pymobiledevice3/dtx_service_provider.py:44-68]().

- **Service Name Selection:** `DvtProvider` targets `com.apple.instruments.remoteserver.DVTSecureSocketProxy` (modern), `com.apple.instruments.dtservicehub` (RSD), or `com.apple.instruments.remoteserver` (legacy) [pymobiledevice3/dtx_service_provider.py:16-19](), [pymobiledevice3/dtx_service_provider.py:79-97]().
- **Process Control:** `DtxServiceProvider` subclasses may override `connect` to register specific `REGISTER_SERVICES` subclasses that handle remote-initiated channels [pymobiledevice3/dtx_service_provider.py:149-166]().

Sources: [pymobiledevice3/dtx_service_provider.py:1-166]()

---

## Message Encoding and Auxiliary Arguments

DTX messages use two distinct payload sections: `aux_data` and `payload_data` [pymobiledevice3/dtx/message.py:64-65]().

### Primitive Encoding

DTX *auxiliary arguments* are encoded as primitive types. Every call-site value is encoded into one of six primitive wire types [pymobiledevice3/dtx/primitives.py:1-23]().

- **Positional Arguments:** Arguments are encoded into the `aux_data` buffer. Non-primitive types are automatically wrapped in `NSKeyedArchiver` blobs via `PBuf` [pymobiledevice3/dtx/message_aux.py:64-87](), [pymobiledevice3/dtx/primitives.py:20-22]().
- **Decoding:** The `aux` property on `DTXMessage` lazily decodes the auxiliary arguments using `MessageAux.parse` [pymobiledevice3/dtx/message.py:80-94]().

Sources: [pymobiledevice3/dtx/message.py:53-143](), [pymobiledevice3/dtx/message_aux.py:20-87](), [pymobiledevice3/dtx/primitives.py:1-23]()

### Primitive Types Table

| Python Class | Alias | Description |
| :--- | :--- | :--- |
| `PrimitiveNull` | `PNull` | Positional NULL marker (wire type 10). [pymobiledevice3/dtx/primitives.py:123-131]() |
| `PrimitiveString` | `PStr` | Length-prefixed UTF-8 (wire type 1). [pymobiledevice3/dtx/primitives.py:146-154]() |
| `PrimitiveBuffer` | `PBuf` | Raw bytes or NSKeyedArchive (wire type 2). [pymobiledevice3/dtx/primitives.py:211-218]() |
| `PrimitiveInt32` | `PInt32` | 32-bit signed integer (wire type 3). [pymobiledevice3/dtx/primitives.py:168-177]() |
| `PrimitiveInt64` | `PInt64` | 64-bit signed integer (wire type 6). [pymobiledevice3/dtx/primitives.py:188-197]() |

Sources: [pymobiledevice3/dtx/primitives.py:120-220]()

---

## Instruments Service Ecosystem

The DTX architecture powers a wide variety of developer tools. Services leverage the same underlying `DTXConnection` and `DTXChannel` abstractions to stream data and plists [pymobiledevice3/dtx/connection.py:14-18]().

### Instruments Service Association Diagram

```mermaid
graph LR
    subgraph "Instruments_Ecosystem"
        DtxServiceProvider["DtxServiceProvider"] -- "provides" --> TapService["TapService"]
        DtxServiceProvider -- "provides" --> ProcessControl["ProcessControl"]
        DtxServiceProvider -- "provides" --> DeviceInfo["DeviceInfo"]
    end

    subgraph "DTX_Entities"
        TapService -- "calls" --> DTXChannel_invoke["DTXChannel.invoke"]
        ProcessControl -- "calls" --> DTXChannel_invoke
        DeviceInfo -- "calls" --> DTXChannel_invoke
    end
```

Sources: [pymobiledevice3/dtx_service_provider.py:1-166](), [pymobiledevice3/dtx/channel.py:76-88]()

### Objective-C Type Mapping

Common Objective-C types received via `NSKeyedArchive` are mapped to Python proxy classes to facilitate transparent interaction [pymobiledevice3/dtx/ns_types.py:1-21]().

| Python Class | Objective-C Type | Role |
| :--- | :--- | :--- |
| `NSError` | `NSError` | Error representation with domain and code. [pymobiledevice3/dtx/ns_types.py:67-94]() |
| `NSUUID` | `NSUUID` | UUID representation. [pymobiledevice3/dtx/ns_types.py:110-127]() |
| `NSURL` | `NSURL` | URL representation. [pymobiledevice3/dtx/ns_types.py:129-146]() |
| `NSMutableArray` | `NSMutableArray` | Preserves mutable array encoding. [pymobiledevice3/dtx/ns_types.py:157-174]() |

Sources: [pymobiledevice3/dtx/ns_types.py:1-174](), [pymobiledevice3/dtx/message.py:109-129](), [pymobiledevice3/dtx/__init__.py:1-61]()

---

# Page: Core Profile Session and CPU Tracing

# Core Profile Session and CPU Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/cli/developer/dvt/core_profile_session.py](pymobiledevice3/cli/developer/dvt/core_profile_session.py)
- [pymobiledevice3/cli/developer/dvt/sysmon/__init__.py](pymobiledevice3/cli/developer/dvt/sysmon/__init__.py)
- [pymobiledevice3/services/dvt/instruments/core_profile_session_tap.py](pymobiledevice3/services/dvt/instruments/core_profile_session_tap.py)
- [pymobiledevice3/services/dvt/instruments/device_info.py](pymobiledevice3/services/dvt/instruments/device_info.py)
- [pymobiledevice3/services/dvt/instruments/dvt_provider.py](pymobiledevice3/services/dvt/instruments/dvt_provider.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/services/instruments/__init__.py](tests/services/instruments/__init__.py)
- [tests/services/instruments/test_core_profile_session.py](tests/services/instruments/test_core_profile_session.py)
- [tests/services/instruments/test_dvt_provider.py](tests/services/instruments/test_dvt_provider.py)

</details>



This document details the Core Profile Session Tap service, which provides CPU profiling and kernel-level tracing capabilities for iOS devices. The service captures kdebug events (including CPU scheduling, syscalls, and thread events) and stackshots (system-wide CPU state snapshots with thread stacks) from the device through the Instruments framework.

For broader information about the DVT/Instruments framework, see page 4.1. For system monitoring capabilities, see page 4.3.

## Overview

The `CoreProfileSessionTap` class provides a high-level interface for CPU profiling and kernel tracing:
- Capturing kernel debug (`kdebug`) events including CPU scheduling, syscalls, and thread activity.
- Acquiring stackshots: point-in-time CPU state snapshots containing all process/thread stacks and CPU time statistics.
- Streaming trace data for real-time CPU profiling and performance analysis via `KdBufStream`.
- Parsing `kcdata`-formatted kernel data structures containing CPU and thread state using a comprehensive set of `construct` structures.

The service communicates through the DTX protocol with the `com.apple.instruments.server.services.coreprofilesessiontap` service on the device via `DvtProvider` [pymobiledevice3/services/dvt/instruments/dvt_provider.py:8-35]().

**Key Classes:**
- `CoreProfileSessionTap`: Main interface for CPU profiling and tracing sessions defined in [pymobiledevice3/services/dvt/instruments/core_profile_session_tap.py]().
- `KdBufStream`: Stream interface for kdebug chunk data processing.

Sources: [pymobiledevice3/services/dvt/instruments/core_profile_session_tap.py:1-40](), [pymobiledevice3/services/dvt/instruments/dvt_provider.py:8-35]()

## CPU Tracing Architecture

The following diagram bridges natural language concepts of CPU tracing to the specific code entities used in `pymobiledevice3`.

### CPU Tracing Data Flow and Code Entity Mapping
```mermaid
graph TB
    subgraph "KDebug_Event_Structure [core_profile_session_tap.py]"
        DEBUGID["debugid"]
        EVENTID["eventid"]
        FUNC["func"]
        CLASS["class"]
        SUBCLASS["subclass"]
        CODE["code"]
        
        DEBUGID --> EVENTID
        DEBUGID --> FUNC
        EVENTID --> CLASS
        EVENTID --> SUBCLASS
        EVENTID --> CODE
    end
    
    subgraph "CoreProfileSessionTap_API [core_profile_session_tap.py]"
        INIT["CoreProfileSessionTap"]
        AENTER["__aenter__"]
        GET_STACKSHOT["get_stackshot"]
        PUMP["pump_kdbuf_chunks"]
        GET_STREAM["get_kdbuf_stream"]
        
        INIT --> AENTER
        AENTER --> GET_STACKSHOT
        AENTER --> PUMP
        PUMP --> GET_STREAM
    end
    
    subgraph "DTX_Message_Flow [tap.py]"
        SERVICE["TapMessageChannel"]
        ON_DATA["receive_message"]
        
        SERVICE --> ON_DATA
    end
    
    AENTER --> SERVICE
    SERVICE --> GET_STACKSHOT
    SERVICE --> PUMP
```

**KDebug Event Format**

The kdebug facility uses 32-bit `debugid` values to identify kernel events. The `PyKdebugParser` [pymobiledevice3/cli/developer/dvt/core_profile_session.py:13-13]() is used to decode these into classes and subclasses.

| Bits | Field | Description |
|------|-------|-------------|
| 31-24 | class | Component: 1=Mach, 2=Network, 3=FS, 4=BSD |
| 23-16 | subclass | Sub-component identification |
| 1-0 | func | Function qualifiers: 1=start, 2=end |

Sources: [pymobiledevice3/services/dvt/instruments/core_profile_session_tap.py:41-181](), [pymobiledevice3/cli/developer/dvt/core_profile_session.py:13-25]()

## CoreProfileSessionTap Class and Configuration

The `CoreProfileSessionTap` class configures the kernel trace facility and manages recording sessions via [pymobiledevice3/services/dvt/instruments/core_profile_session_tap.py]().

**Configuration Parameters:**
- `csd`: Callstack frame depth (default: 128)
- `kdf2`: Kdebug filter set (user-provided or all)
- `ta`: Actions array 
- `tk`: Trace kind 
- `rp`: Recording priority 
- `bm`: Buffer mode 

Sources: [pymobiledevice3/services/dvt/instruments/core_profile_session_tap.py:1-40]()

## CPU State Snapshots (Stackshots)

The `get_stackshot()` method retrieves a point-in-time CPU state snapshot. It parses the binary `kcdata` structures returned by the kernel.

### Stackshot Binary Mapping and Code Entity Association
```mermaid
graph LR
    subgraph "kcdata_types [core_profile_session_tap.py]"
        TASK["STACKSHOT_KCTYPE_TASK_SNAPSHOT"]
        THREAD["STACKSHOT_KCTYPE_THREAD_SNAPSHOT"]
        CPU["STACKSHOT_KCTYPE_CPU_TIMES"]
        KERN_LR["STACKSHOT_KCTYPE_KERN_STACKLR64"]
        USER_LR["STACKSHOT_KCTYPE_USER_STACKLR64"]
    end
    
    subgraph "Python_Representation"
        P_TASK["task_snapshots dict"]
        P_THREAD["thread_snapshots dict"]
        P_CPU["cpu_times dict"]
        P_STACK["stack_frames list"]
    end
    
    TASK --> P_TASK
    THREAD --> P_THREAD
    CPU --> P_CPU
    KERN_LR --> P_STACK
    USER_LR --> P_STACK
```

**Task Snapshot Fields:**
- `ts_pid`: Process ID.
- `ts_p_comm`: Process name.
- `ts_user_time_in_terminated_thre`: User CPU time (ns).
- `ts_system_time_in_terminated_th`: System CPU time (ns).

**Thread Snapshot Fields:**
- `ths_thread_id`: Mach thread ID.
- `ths_user_time`: User CPU time (ns).
- `ths_sys_time`: System CPU time (ns).
- `ths_state`: Thread state (running/waiting).

Sources: [pymobiledevice3/services/dvt/instruments/core_profile_session_tap.py:42-173](), [tests/services/instruments/test_core_profile_session.py:14-28]()

## KDebug Event Streaming and DTX Producer-Consumer Flow

`pymobiledevice3` implements a producer-consumer pattern for real-time tracing within [pymobiledevice3/services/dvt/instruments/core_profile_session_tap.py]() and [pymobiledevice3/cli/developer/dvt/core_profile_session.py]().

1. **Producer**: `pump_kdbuf_chunks()` continuously receives DTX messages and puts them into a `queue.Queue`.
2. **Stream Wrapper**: `KdBufStream` wraps this queue to provide a file-like interface. It automatically skips `bplist` heartbeats and headers.
3. **Consumer**: The message flow is managed via message channels which extract data from the underlying queues.

Sources: [pymobiledevice3/services/dvt/instruments/core_profile_session_tap.py:1-40](), [pymobiledevice3/cli/developer/dvt/core_profile_session.py:193-210]()

## kcdata Format and Parsing

The `kcdata` format is parsed using recursive dictionary builders and construct descriptors defined in [pymobiledevice3/services/dvt/instruments/core_profile_session_tap.py]().

- **Containers**: Identified by `KCDATA_TYPE_CONTAINER_BEGIN` [pymobiledevice3/services/dvt/instruments/core_profile_session_tap.py:52-53](). They use the `flags` field as a unique ID for the dictionary key.
- **Arrays**: Identified by `KCDATA_TYPE_ARRAY` [pymobiledevice3/services/dvt/instruments/core_profile_session_tap.py:50-50]() or padding types [pymobiledevice3/services/dvt/instruments/core_profile_session_tap.py:54-69]().
- **End Markers**: `KCDATA_TYPE_BUFFER_END` [pymobiledevice3/services/dvt/instruments/core_profile_session_tap.py:139-139]() terminates the buffer parsing.

Sources: [pymobiledevice3/services/dvt/instruments/core_profile_session_tap.py:42-139]()

## Time and Trace Code Synchronization

Before tracing begins, the tap retrieves synchronization data via `DeviceInfo` [pymobiledevice3/services/dvt/instruments/device_info.py:11-65]():

- **Time Sync**: `get_time_config()` queries `machTimeInfo` via the `DeviceInfo` instrument [pymobiledevice3/services/dvt/instruments/device_info.py:41-43]() and correlates it with system wall-clock time.
- **Trace Codes**: `get_trace_codes()` retrieves the mapping of hex codes to human-readable names using `traceCodesFile` [pymobiledevice3/services/dvt/instruments/device_info.py:50-52]().

Sources: [pymobiledevice3/services/dvt/instruments/device_info.py:41-52]()

## CLI Usage: live and save

The `core-profile-session` CLI group defined in [pymobiledevice3/cli/developer/dvt/core_profile_session.py]() provides commands to interact with this service.

- **live**: Prints kevents in real-time [pymobiledevice3/cli/developer/dvt/core_profile_session.py:135-210](). It uses `PyKdebugParser` to format the `KdBufStream`.
- **save**: Dumps the raw core profiling information to a file.
- **stackshot**: Captures a single stackshot and prints it as JSON.

Sources: [pymobiledevice3/cli/developer/dvt/core_profile_session.py:1-210]()

## Error Handling

- **Tap Start Failures**: Validates messages for non-zero status codes, raising `DvtException` upon recording failure notices [tests/services/instruments/test_core_profile_session.py:30-44]().
- **Stackshot Failures**: If `get_stackshot()` encounters a timeout or unexpected `RAW_VERSION2_BYTES`, it raises `ExtractingStackshotError` [tests/services/instruments/test_core_profile_session.py:47-56]().

Sources: [pymobiledevice3/exceptions.py](), [tests/services/instruments/test_core_profile_session.py:30-56]()

---

# Page: System Monitoring (Sysmontap)

# System Monitoring (Sysmontap)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/cli-recipes.md](docs/guides/cli-recipes.md)
- [pymobiledevice3/cli/developer/dvt/sysmon/process.py](pymobiledevice3/cli/developer/dvt/sysmon/process.py)
- [pymobiledevice3/services/dvt/instruments/activity_trace_tap.py](pymobiledevice3/services/dvt/instruments/activity_trace_tap.py)
- [pymobiledevice3/services/dvt/instruments/graphics.py](pymobiledevice3/services/dvt/instruments/graphics.py)
- [pymobiledevice3/services/dvt/instruments/network_monitor.py](pymobiledevice3/services/dvt/instruments/network_monitor.py)
- [pymobiledevice3/services/dvt/instruments/notifications.py](pymobiledevice3/services/dvt/instruments/notifications.py)
- [pymobiledevice3/services/dvt/instruments/process_control.py](pymobiledevice3/services/dvt/instruments/process_control.py)
- [pymobiledevice3/services/dvt/instruments/sysmontap.py](pymobiledevice3/services/dvt/instruments/sysmontap.py)
- [pymobiledevice3/services/dvt/instruments/tap.py](pymobiledevice3/services/dvt/instruments/tap.py)
- [tests/cli/developer/dvt/sysmon/test_process.py](tests/cli/developer/dvt/sysmon/test_process.py)
- [tests/cli/developer/dvt/sysmon/test_process_unit.py](tests/cli/developer/dvt/sysmon/test_process_unit.py)
- [tests/services/test_house_arrest.py](tests/services/test_house_arrest.py)

</details>



## Purpose and Scope

The Sysmontap service provides real-time monitoring of process-level and system-level performance metrics on iOS devices via the DVT Instruments framework. This service streams continuous telemetry data including CPU usage, memory footprint, and custom attributes for both individual processes and overall system state.

This page covers the `Sysmontap` class, its configuration model, the attribute-based telemetry system, and the CLI integration for process monitoring. For CPU profiling and kernel tracing capabilities, see [Core Profile Session and CPU Tracing](4.2). For general DVT architecture and service provider setup, see [DVT Provider and Service Architecture](4.1).

Sources: `[pymobiledevice3/services/dvt/instruments/sysmontap.py:10-19]`, `[pymobiledevice3/services/dvt/instruments/sysmontap.py:21-21]()`

## Architecture Overview

Sysmontap operates within the DVT Instruments ecosystem as a specialized tap service that delivers periodic performance snapshots. It follows the standard tap pattern: configuration, activation, and continuous message streaming via the DTX protocol.

Title: Sysmontap Service Architecture
```mermaid
graph TB
    subgraph "DVT Framework (pymobiledevice3.dtx)"
        DvtProvider["DvtProvider"]
        Tap["Tap"]
        TapService["TapService"]
        TapChannel["TapChannel"]
        TapMessageChannel["TapMessageChannel"]
    end

    subgraph "Sysmon Implementation (pymobiledevice3.services.dvt.instruments.sysmontap)"
        Sysmontap["Sysmontap"]
        DeviceInfo["DeviceInfo"]
    end
    
    DvtProvider --> TapChannel
    TapChannel --> TapService
    Tap --> TapChannel
    Sysmontap -.extends.-> Tap
    Sysmontap --> DeviceInfo
    Sysmontap --> TapMessageChannel
    
    TapService --> |"setConfig:"| Device["iOS Device"]
    TapService --> |"start"| Device
    TapService --> |"stop"| Device
    Device --> |"data messages"| TapService
```

Sources: `[pymobiledevice3/services/dvt/instruments/sysmontap.py:10-21]()`, `[pymobiledevice3/services/dvt/instruments/tap.py:14-39]()`, `[pymobiledevice3/services/dvt/instruments/tap.py:41-54]()`, `[pymobiledevice3/services/dvt/instruments/tap.py:85-121]()`

### Key Components

| Component | Type | Responsibility |
|-----------|------|----------------|
| `Sysmontap` | Service Class | High-level API, attribute management, data parsing. `[pymobiledevice3/services/dvt/instruments/sysmontap.py:10-19]()` |
| `Tap` | Base Class | Generic tap lifecycle (config, start, stop, iteration). `[pymobiledevice3/services/dvt/instruments/tap.py:85-121]()` |
| `DeviceInfo` | Helper Service | Queries available process and system attributes from the device. `[pymobiledevice3/services/dvt/instruments/device_info.py:6-6]()` |
| `TapMessageChannel` | Utility | Bridges raw DTX messages into plists or binary data for the `Tap` class. `[pymobiledevice3/services/dvt/instruments/tap.py:56-83]()` |

Sources: `[pymobiledevice3/services/dvt/instruments/sysmontap.py:10-54]()`, `[pymobiledevice3/services/dvt/instruments/tap.py:14-121]()`

## Service Configuration

### Configuration Structure

The Sysmontap service requires a configuration dictionary that specifies monitoring parameters and attribute selection:

Title: Sysmontap Configuration Model
```mermaid
graph LR
    Config["Configuration Dict"]
    
    Config --> UR["ur: MINIMUM_INTERVAL_MS"]
    Config --> BM["bm: 0"]
    Config --> ProcAttrs["procAttrs: list"]
    Config --> SysAttrs["sysAttrs: list"]
    Config --> CPU["cpuUsage: True"]
    Config --> Mem["physFootprint: True"]
    Config --> Sample["sampleInterval: interval_ms * 1,000,000"]
```

Sources: `[pymobiledevice3/services/dvt/instruments/sysmontap.py:41-49]()`

### Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `ur` | int | 1 | Output frequency in milliseconds (Minimum interval). `[pymobiledevice3/services/dvt/instruments/sysmontap.py:23-42]()` |
| `bm` | int | 0 | Buffer mode (0 = streaming). `[pymobiledevice3/services/dvt/instruments/sysmontap.py:43-43]()` |
| `procAttrs` | list[str] | (discovered) | Process attribute names to include in snapshots. `[pymobiledevice3/services/dvt/instruments/sysmontap.py:44-44]()` |
| `sysAttrs` | list[str] | (discovered) | System attribute names to include in snapshots. `[pymobiledevice3/services/dvt/instruments/sysmontap.py:45-45]()` |
| `cpuUsage` | bool | True | Enable CPU usage reporting. `[pymobiledevice3/services/dvt/instruments/sysmontap.py:46-46]()` |
| `physFootprint` | bool | True | Enable physical memory footprint reporting. `[pymobiledevice3/services/dvt/instruments/sysmontap.py:47-47]()` |
| `sampleInterval` | int | `interval_ms` * 1M | Sampling interval in nanoseconds. `[pymobiledevice3/services/dvt/instruments/sysmontap.py:48-48]()` |

Sources: `[pymobiledevice3/services/dvt/instruments/sysmontap.py:22-49]()`

## Attribute System

Sysmontap uses a dynamic attribute system where the available attributes are discovered at runtime from the device, then used to create structured data classes for type-safe access.

### Attribute Discovery Flow

Title: Sysmon Attribute Discovery Sequence
```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Sysmontap as "Sysmontap.create()"
    participant DeviceInfo as "DeviceInfo"
    participant Device as "iOS Device"
    
    Client->>Sysmontap: create(dvt, interval)
    Sysmontap->>DeviceInfo: sysmon_process_attributes()
    DeviceInfo->>Device: query available proc attrs
    Device-->>DeviceInfo: ['memVirtualSize', 'cpuUsage', ...]
    DeviceInfo-->>Sysmontap: process_attributes list
    
    Sysmontap->>DeviceInfo: sysmon_system_attributes()
    DeviceInfo->>Device: query available sys attrs
    Device-->>DeviceInfo: ['vmPageSize', 'physFootprint', ...]
    DeviceInfo-->>Sysmontap: system_attributes list
    
    Sysmontap->>Sysmontap: __init__(dvt, process_attrs, system_attrs)
    Sysmontap->>Sysmontap: make_dataclass("SysmonProcessAttributes", ...)
    Sysmontap->>Sysmontap: make_dataclass("SysmonSystemAttributes", ...)
    Sysmontap-->>Client: Sysmontap instance
```

Sources: `[pymobiledevice3/services/dvt/instruments/sysmontap.py:38-39]()`, `[pymobiledevice3/services/dvt/instruments/sysmontap.py:54-68]()`

### Dynamic Dataclass Generation

The `Sysmontap.__init__` method creates two dataclass types dynamically based on discovered attributes using `dataclasses.make_dataclass`:

- **`SysmonProcessAttributes`**: Structured representation of per-process metrics. `[pymobiledevice3/services/dvt/instruments/sysmontap.py:38-38]()`
- **`SysmonSystemAttributes`**: Structured representation of system-wide metrics. `[pymobiledevice3/services/dvt/instruments/sysmontap.py:39-39]()`

Sources: `[pymobiledevice3/services/dvt/instruments/sysmontap.py:38-39]()`

### Byte and Duration Field Formatting

The CLI provides human-readable formatting for specific telemetry keys:
- **Byte Fields:** Formatted using `_format_byte_count`. Includes keys like `physFootprint`, `memAnon`, and `diskBytesRead`. `[pymobiledevice3/cli/developer/dvt/sysmon/process.py:39-55]()`, `[pymobiledevice3/cli/developer/dvt/sysmon/process.py:169-179]()`
- **Nanosecond Fields:** Formatted using `_format_duration_ns`. Includes `cpuTotalUser`, `cpuTotalSystem`, and `procAge`. `[pymobiledevice3/cli/developer/dvt/sysmon/process.py:57-63]()`, `[pymobiledevice3/cli/developer/dvt/sysmon/process.py:181-190]()`

Sources: `[pymobiledevice3/cli/developer/dvt/sysmon/process.py:39-63]()`, `[pymobiledevice3/cli/developer/dvt/sysmon/process.py:169-190]()`

## Data Flow and Iteration

### Message Processing Architecture

Title: Sysmon Data Flow and Transformation
```mermaid
graph TB
    TapService["TapService"]
    Queue["DTXQueue"]
    TapMessageChannel["TapMessageChannel"]
    Tap["Tap.__aiter__()"]
    Sysmontap["Sysmontap.iter_processes()"]
    
    Device["iOS Device"] --> |"_on_data(payload)"| TapService
    Device --> |"_on_notification(payload)"| TapService
    
    TapService --> |"put(('data', bytes))"| Queue
    TapService --> |"put(('plist', obj))"| Queue
    
    Queue --> TapMessageChannel
    TapMessageChannel --> |"receive_plist()"| Tap
    Tap --> |"yield row dict"| Sysmontap
    
    Sysmontap --> |"extract 'Processes'"| ProcessDict["row['Processes']"]
    ProcessDict --> |"for pid, info in items()"| ProcessData["process_info array"]
    ProcessData --> |"SysmonProcessAttributes(*info)"| Dataclass["dataclass instance"]
    Dataclass --> |"dataclasses.asdict()"| DictEntry["dict entry"]
    DictEntry --> |"append to entries"| Result["yield entries list"]
```

Sources: `[pymobiledevice3/services/dvt/instruments/sysmontap.py:70-91]()`, `[pymobiledevice3/services/dvt/instruments/tap.py:15-39]()`, `[pymobiledevice3/services/dvt/instruments/tap.py:126-129]()`

### Iteration Pattern

The `iter_processes()` async generator provides a convenient interface for process-only monitoring. It extracts the `Processes` key from the raw tap row and yields a list of dictionaries representing individual processes. `[pymobiledevice3/services/dvt/instruments/sysmontap.py:70-91]()`

**Warm-up Requirement:**
The first sample yielded by `Sysmontap` often contains uninitialized values (e.g., CPU usage at 0). The CLI utility supports skipping the first snapshot via the `_should_skip_first_snapshot` logic. `[pymobiledevice3/cli/developer/dvt/sysmon/process.py:236-243]()`

Sources: `[pymobiledevice3/services/dvt/instruments/sysmontap.py:70-91]()`, `[pymobiledevice3/cli/developer/dvt/sysmon/process.py:236-243]()`

## CLI Interface: `sysmon`

The `sysmon` CLI group provides access to both system-wide and process-specific metrics.

### Commands

| Command | Module | Function | Description |
|---------|--------|----------|-------------|
| `process monitor` | `sysmon.process` | `monitor_cli` | Continuously streams process metrics with filtering and humanization. `[pymobiledevice3/cli/developer/dvt/sysmon/process.py:32-37]()` |
| `process single` | `sysmon.process` | `sysmon_process_single_task` | Captures a single snapshot of processes. `[pymobiledevice3/cli/developer/dvt/sysmon/process.py:307-320]()` |

Sources: `[pymobiledevice3/cli/developer/dvt/sysmon/process.py:32-37]()`

### Process Filtering and Selection

The CLI supports advanced filtering via `key=value` expressions and selection modes:
- **Filters:** Parsed by `_parse_process_filters` using regex to match keys against provided values. `[pymobiledevice3/cli/developer/dvt/sysmon/process.py:134-144]()`
- **Selection Modes:** Defined in `ProcessSelectionMode` as `prompt`, `first`, or `last`. `[pymobiledevice3/cli/developer/dvt/sysmon/process.py:68-71]()`
- **Derived Fields:** The CLI adds `cpuUsageLifetime` by calculating `(cpu_total_user + cpu_total_system) / proc_age * 100`. `[pymobiledevice3/cli/developer/dvt/sysmon/process.py:205-219]()`

Sources: `[pymobiledevice3/cli/developer/dvt/sysmon/process.py:68-71]()`, `[pymobiledevice3/cli/developer/dvt/sysmon/process.py:134-144]()`, `[pymobiledevice3/cli/developer/dvt/sysmon/process.py:205-219]()`

## Related Monitoring Taps

### Activity Trace Tap
The `ActivityTraceTap` (identifier `com.apple.instruments.server.services.activitytracetap`) monitors system logs and signposts. It implements a complex stack-based decoder for the Instruments trace format. `[pymobiledevice3/services/dvt/instruments/activity_trace_tap.py:81-92]()`

Title: ActivityTraceTap Decoding Logic
```mermaid
graph TD
    subgraph "ActivityTraceTap Decoding"
        Receive["receive_message()"]
        SetMsg["_set_current_message()"]
        Loop["Decoding Loop"]
        
        Push["_handle_push()"]
        Reset["_handle_table_reset()"]
        Struct["_handle_struct()"]
        Define["_handle_define_table()"]
        EndRow["_handle_end_row()"]
        
        Stack["Internal Stack"]
        Tables["Tables Registry"]
    end
    
    Receive --> SetMsg
    SetMsg --> Loop
    Loop --> |"CMD_PUSH_ITEM"| Push
    Loop --> |"CMD_TABLE_RESET"| Reset
    Loop --> |"CMD_STRUCT"| Struct
    Loop --> |"CMD_DEFINE_TABLE"| Define
    Loop --> |"CMD_END_ROW"| EndRow
    
    Push --> Stack
    Struct --> Stack
    Define --> Tables
    EndRow --> |"Lookup Table"| Tables
    EndRow --> |"Pop Columns"| Stack
```

Sources: `[pymobiledevice3/services/dvt/instruments/activity_trace_tap.py:81-216]()`

### Graphics Monitoring
The `Graphics` service (identifier `com.apple.instruments.server.services.graphics.opengl`) samples GPU and OpenGL performance counters. `[pymobiledevice3/services/dvt/instruments/graphics.py:8-10]()`

### Network Monitoring
The `NetworkMonitor` service (identifier `com.apple.instruments.server.services.networking`) tracks interface detection and connection updates. `[pymobiledevice3/services/dvt/instruments/network_monitor.py:112-113]()`

Sources: `[pymobiledevice3/services/dvt/instruments/graphics.py:8-10]()`, `[pymobiledevice3/services/dvt/instruments/network_monitor.py:112-113]()`

## Implementation Details

### Class Structure: `Sysmontap`

| Member | Type | Purpose |
|--------|------|---------|
| `IDENTIFIER` | str | Service identifier: `"com.apple.instruments.server.services.sysmontap"`. `[pymobiledevice3/services/dvt/instruments/sysmontap.py:21-21]()` |
| `process_attributes_cls` | type | Dynamically generated dataclass for process attributes. `[pymobiledevice3/services/dvt/instruments/sysmontap.py:38-38]()` |
| `system_attributes_cls` | type | Dynamically generated dataclass for system attributes. `[pymobiledevice3/services/dvt/instruments/sysmontap.py:39-39]()` |
| `create()` | classmethod | Factory method that initializes `DeviceInfo` to discover attributes before instantiation. `[pymobiledevice3/services/dvt/instruments/sysmontap.py:54-68]()` |
| `iter_processes()` | async generator | Filtered iteration over process data only, converting raw lists to dicts via dataclasses. `[pymobiledevice3/services/dvt/instruments/sysmontap.py:70-91]()` |

Sources: `[pymobiledevice3/services/dvt/instruments/sysmontap.py:10-91]()`

---

# Page: Process Control and Application Listing

# Process Control and Application Listing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/_lazy_imports.py](pymobiledevice3/_lazy_imports.py)
- [pymobiledevice3/cli/developer/dvt/__init__.py](pymobiledevice3/cli/developer/dvt/__init__.py)
- [pymobiledevice3/services/dvt/instruments/application_listing.py](pymobiledevice3/services/dvt/instruments/application_listing.py)
- [pymobiledevice3/services/dvt/instruments/condition_inducer.py](pymobiledevice3/services/dvt/instruments/condition_inducer.py)
- [pymobiledevice3/services/dvt/instruments/energy_monitor.py](pymobiledevice3/services/dvt/instruments/energy_monitor.py)
- [pymobiledevice3/services/dvt/instruments/graphics.py](pymobiledevice3/services/dvt/instruments/graphics.py)
- [pymobiledevice3/services/dvt/instruments/location_simulation.py](pymobiledevice3/services/dvt/instruments/location_simulation.py)
- [pymobiledevice3/services/dvt/instruments/network_monitor.py](pymobiledevice3/services/dvt/instruments/network_monitor.py)
- [pymobiledevice3/services/dvt/instruments/notifications.py](pymobiledevice3/services/dvt/instruments/notifications.py)
- [pymobiledevice3/services/dvt/instruments/process_control.py](pymobiledevice3/services/dvt/instruments/process_control.py)
- [pymobiledevice3/services/dvt/instruments/screenshot.py](pymobiledevice3/services/dvt/instruments/screenshot.py)
- [pymobiledevice3/services/dvt/instruments/tap.py](pymobiledevice3/services/dvt/instruments/tap.py)
- [pymobiledevice3/services/dvt/testmanaged/dtx_services.py](pymobiledevice3/services/dvt/testmanaged/dtx_services.py)
- [pymobiledevice3/services/dvt/testmanaged/xctest_types.py](pymobiledevice3/services/dvt/testmanaged/xctest_types.py)
- [pymobiledevice3/services/dvt/testmanaged/xcuitest.py](pymobiledevice3/services/dvt/testmanaged/xcuitest.py)
- [tests/services/test_xcuitest.py](tests/services/test_xcuitest.py)
- [tests/test_lazy_imports.py](tests/test_lazy_imports.py)

</details>



## Purpose and Scope

This document covers the process control, application listing, and related DVT-based developer instrumentation capabilities within `pymobiledevice3`. These services enable launching, terminating, signaling, and monitoring processes on iOS devices, querying installed applications, and interacting with developer tools via the DTX protocol and `DvtProvider`.

For details on the broader DVT architecture, see [DVT Provider and Service Architecture](#4.1). For system-level process monitoring and metrics, see [System Monitoring (Sysmontap)](#4.3).

Sources: [pymobiledevice3/services/dvt/instruments/process_control.py:42-43](), [pymobiledevice3/services/dvt/instruments/application_listing.py:7-8]()

## Architecture Overview and CLI Integration

Process control, application listing, and device information queries are implemented as DTX services managed through channels opened by `DvtProvider` [pymobiledevice3/cli/developer/dvt/__init__.py:94-149](). The `dvt` CLI group (`pymobiledevice3.cli.developer.dvt`) exposes these features via Typer commands such as `proclist`, `applist`, `signal`, `memlimitoff`, and condition management [pymobiledevice3/cli/developer/dvt/__init__.py:72-151]().

### Component Relationship

Title: "DvtProcessControlAndListingMapping"
```mermaid
graph TB
    subgraph "CLI_Layer"
        DvtCli["dvt CLI group\n pymobiledevice3/cli/developer/dvt/__init__.py:72"]
    end
    
    subgraph "Provider_Layer"
        DvtProvider["DvtProvider\n pymobiledevice3/services/dvt/instruments/dvt_provider.py"]
    end
    
    subgraph "Instruments_Services"
        ProcessControl["ProcessControl\n pymobiledevice3/services/dvt/instruments/process_control.py:93"]
        ApplicationListing["ApplicationListing\n pymobiledevice3/services/dvt/instruments/application_listing.py:16"]
        DeviceInfo["DeviceInfo\n pymobiledevice3/services/dvt/instruments/device_info.py"]
    end

    subgraph "DTX_Service_Identifiers"
        PC_ID["com.apple.instruments.server.services.processcontrol"]
        AL_ID["com.apple.instruments.server.services.device.applictionListing"]
        DI_ID["com.apple.instruments.server.services.deviceinfo"]
    end
    
    DvtCli --> DvtProvider
    DvtProvider --> ProcessControl
    DvtProvider --> ApplicationListing
    DvtProvider --> DeviceInfo
    
    ProcessControl -.-> PC_ID
    ApplicationListing -.-> AL_ID
    DeviceInfo -.-> DI_ID
```

Sources: [pymobiledevice3/cli/developer/dvt/__init__.py:72-151](), [pymobiledevice3/services/dvt/instruments/process_control.py:42-43](), [pymobiledevice3/services/dvt/instruments/application_listing.py:7-8]()

## Process Control Service

The `ProcessControl` class [pymobiledevice3/services/dvt/instruments/process_control.py:93-103]() wraps `ProcessControlService` [pymobiledevice3/services/dvt/instruments/process_control.py:42-43]() to provide high-level process lifecycle control.

### Service Identifier
* `com.apple.instruments.server.services.processcontrol` [pymobiledevice3/services/dvt/instruments/process_control.py:43-43]()

### Core Operations Implementation

| Logic Method | DTX Selector / Implementation | Description |
|--------------|------------------------------|-------------|
| `launch()` | `launchSuspendedProcessWithDevicePath:bundleIdentifier:environment:arguments:options:` | Launches an installed application with options like `KillExisting` and `StartSuspendedKey` [pymobiledevice3/services/dvt/instruments/process_control.py:65-73]() |
| `kill()` | `sendSignal:toPid:` | Terminates a process using `SIGKILL` (9). Uses round-trip confirmation via `signal()` rather than fire-and-forget `killPid:` to ensure the device executes the request before channel tear-down [pymobiledevice3/services/dvt/instruments/process_control.py:129-141]() |
| `signal()` | `sendSignal:toPid:` | Sends a POSIX signal to a specified PID [pymobiledevice3/services/dvt/instruments/process_control.py:110-117]() |
| `disable_memory_limit_for_pid()` | `requestDisableMemoryLimitsForPid:` | Lifts the jetsam memory limit for a process; raises `DisableMemoryLimitError` on refusal [pymobiledevice3/services/dvt/instruments/process_control.py:119-127]() |

### Output Redirection and Termination Events
* **Stdout/Stderr capture**: `_on_output_received` listens for `outputReceived:fromProcess:atTime:` and feeds `output_events` with `OutputReceivedEvent` objects [pymobiledevice3/services/dvt/instruments/process_control.py:21-39,75-77](). Timestamps are parsed using `OSUTIL.parse_timestamp` [pymobiledevice3/services/dvt/instruments/process_control.py:35-35]().
* **Termination monitoring**: `_on_process_terminated` handles `processWithPID:terminatedWithExitCode:orCrashingSignal:` to log process exits [pymobiledevice3/services/dvt/instruments/process_control.py:85-90]().

Sources: [pymobiledevice3/services/dvt/instruments/process_control.py:21-178]()

## Application Listing

The `ApplicationListing` class [pymobiledevice3/services/dvt/instruments/application_listing.py:16-23]() queries installed application metadata.

### Service Identifier
* `com.apple.instruments.server.services.device.applictionListing` [pymobiledevice3/services/dvt/instruments/application_listing.py:8-8]()

### Implementation Details
The `applist()` method invokes `installedApplicationsMatching:registerUpdateToken:` with empty matching filters and update tokens to fetch a list of dictionaries describing all installed packages [pymobiledevice3/services/dvt/instruments/application_listing.py:25-36]().

Sources: [pymobiledevice3/services/dvt/instruments/application_listing.py:7-36]()

## Device Information and Process Listing Integration

`DeviceInfo` provides diagnostic context such as running process queries (`proclist`) and PID validation (`is-running-pid`) [pymobiledevice3/cli/developer/dvt/__init__.py:115-134]().

### Process Listing Data Flow

Title: "DeviceInfoProcessListingFlow"
```mermaid
sequenceDiagram
    participant CLI as "dvt CLI proclist\n pymobiledevice3/cli/developer/dvt/__init__.py:115"
    participant DI as "DeviceInfo\n pymobiledevice3/services/dvt/instruments/device_info.py"
    participant DIS as "DeviceInfoService"
    
    CLI->>DI: "proclist()"
    DI->>DIS: "runningProcesses"
    DIS-->>DI: "list[dict]"
    loop "Normalization"
        DI->>DI: "Format startDate fields"
    end
    DI-->>CLI: "Process List JSON"
```

Sources: [pymobiledevice3/cli/developer/dvt/__init__.py:115-126](), [pymobiledevice3/services/dvt/instruments/device_info.py]()

## Advanced Instrumentation Services

The DVT ecosystem accessed via `dvt` commands includes several specialized instrumentation channels:

* **Condition Inducer**: Managed via `ConditionInducer` (`com.apple.instruments.server.services.ConditionInducer`), allowing simulation of network, thermal, or battery conditions [pymobiledevice3/cli/developer/dvt/__init__.py:82-113](), [pymobiledevice3/services/dvt/instruments/condition_inducer.py:10-22]().
* **Screenshot**: `Screenshot` (`com.apple.instruments.server.services.screenshot`) captures screen bytes via `takeScreenshot` [pymobiledevice3/services/dvt/instruments/screenshot.py:5-29]().
* **Network Monitor**: `NetworkMonitor` (`com.apple.instruments.server.services.networking`) streams socket connection events and interface packet metrics, parsing `SocketAddress` binary layouts for IPv4/IPv6 endpoints [pymobiledevice3/services/dvt/instruments/network_monitor.py:46-63](), [pymobiledevice3/services/dvt/instruments/network_monitor.py:112-135]().
* **Graphics**: `Graphics` (`com.apple.instruments.server.services.graphics.opengl`) samples GPU counters [pymobiledevice3/services/dvt/instruments/graphics.py:8-20]().
* **Notifications**: `Notifications` (`com.apple.instruments.server.services.mobilenotifications`) streams app state and memory notification events [pymobiledevice3/services/dvt/instruments/notifications.py:8-32]().

Sources: [pymobiledevice3/cli/developer/dvt/__init__.py:82-113](), [pymobiledevice3/services/dvt/instruments/condition_inducer.py:10-68](), [pymobiledevice3/services/dvt/instruments/screenshot.py:5-29](), [pymobiledevice3/services/dvt/instruments/network_monitor.py:46-135](), [pymobiledevice3/services/dvt/instruments/graphics.py:8-20](), [pymobiledevice3/services/dvt/instruments/notifications.py:8-32]()

---

# Page: Activity Trace and Network Monitoring

# Activity Trace and Network Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/cli-recipes.md](docs/guides/cli-recipes.md)
- [pymobiledevice3/cli/developer/condition.py](pymobiledevice3/cli/developer/condition.py)
- [pymobiledevice3/cli/developer/dvt/simulate_location.py](pymobiledevice3/cli/developer/dvt/simulate_location.py)
- [pymobiledevice3/cli/developer/dvt/sysmon/process.py](pymobiledevice3/cli/developer/dvt/sysmon/process.py)
- [pymobiledevice3/cli/developer/simulate_location.py](pymobiledevice3/cli/developer/simulate_location.py)
- [pymobiledevice3/services/dvt/instruments/activity_trace_tap.py](pymobiledevice3/services/dvt/instruments/activity_trace_tap.py)
- [pymobiledevice3/services/dvt/instruments/application_listing.py](pymobiledevice3/services/dvt/instruments/application_listing.py)
- [pymobiledevice3/services/dvt/instruments/condition_inducer.py](pymobiledevice3/services/dvt/instruments/condition_inducer.py)
- [pymobiledevice3/services/dvt/instruments/energy_monitor.py](pymobiledevice3/services/dvt/instruments/energy_monitor.py)
- [pymobiledevice3/services/dvt/instruments/location_simulation.py](pymobiledevice3/services/dvt/instruments/location_simulation.py)
- [pymobiledevice3/services/dvt/instruments/location_simulation_base.py](pymobiledevice3/services/dvt/instruments/location_simulation_base.py)
- [pymobiledevice3/services/dvt/instruments/screenshot.py](pymobiledevice3/services/dvt/instruments/screenshot.py)
- [pymobiledevice3/services/dvt/instruments/sysmontap.py](pymobiledevice3/services/dvt/instruments/sysmontap.py)
- [pymobiledevice3/services/simulate_location.py](pymobiledevice3/services/simulate_location.py)
- [tests/cli/developer/dvt/sysmon/test_process.py](tests/cli/developer/dvt/sysmon/test_process.py)
- [tests/cli/developer/dvt/sysmon/test_process_unit.py](tests/cli/developer/dvt/sysmon/test_process_unit.py)
- [tests/services/instruments/test_location.py](tests/services/instruments/test_location.py)
- [tests/services/instruments/test_screenshot.py](tests/services/instruments/test_screenshot.py)
- [tests/services/test_house_arrest.py](tests/services/test_house_arrest.py)

</details>



This page documents the instrumentation services for activity tracing, network monitoring, and system-wide environmental control via the DVT Instruments framework. These services enable high-fidelity logging (including HTTP archives), real-time network flow analysis, energy profiling, and simulation of device conditions like location or thermal state.

## Overview

The monitoring ecosystem in `pymobiledevice3` leverages the DTX protocol to interface with various Instruments services on the device. While `ActivityTraceTap` focuses on the unified logging system (`os_log`) and HTTP traffic (HAR), other specialized instruments provide process monitoring, energy tracking, screenshots, and condition induction.

Sources: [pymobiledevice3/services/dvt/instruments/activity_trace_tap.py:81-103]()

## ActivityTraceTap and HAR Logging

The `ActivityTraceTap` captures system-wide log messages and signposts. When configured with `enable_http_archive_logging=True`, it hooks into network stack signposts to generate data compatible with the HTTP Archive (HAR) format [pymobiledevice3/services/dvt/instruments/activity_trace_tap.py:94-115]().

### Service Architecture

```mermaid
graph TB
    subgraph "InstrumentsServiceSpace"
        S1["ActivityTraceTapService<br/>com.apple.instruments.server.services.activitytracetap"]
    end

    subgraph "PyMobileDevice3EntitySpace"
        E1["ActivityTraceTap<br/>activity_trace_tap.py"]
        E2["Tap<br/>tap.py"]
        E3["DTXConnection<br/>dtx/connection.py"]
    end

    E1 -->|"inherits"| E2
    E2 -->|"uses"| S1
    S1 -->|"transmitsVia"| E3
    
    E1 -->|"configures"| CFG["ConfigDict<br/>enableHTTPArchiveLogging: bool<br/>predicate: str"]
    E1 -->|"parses"| SM["StackMachine<br/>_handle_push<br/>_handle_struct"]
```

Sources: [pymobiledevice3/services/dvt/instruments/activity_trace_tap.py:81-121]()

### Binary Protocol Stack Machine
The service uses a stack-based binary protocol to encode log rows efficiently. The `ActivityTraceTap` parser maintains a `stack` and a list of `tables` (schemas) to reconstruct structured data from 16-bit command words. Opcodes split across DTX frames are reassembled using a `_carry` buffer [pymobiledevice3/services/dvt/instruments/activity_trace_tap.py:123-138]().

| Command | Value | Function |
| :--- | :--- | :--- |
| `CMD_DEFINE_TABLE` | `1` | Defines a new row schema (columns) [pymobiledevice3/services/dvt/instruments/activity_trace_tap.py:12-12](), [pymobiledevice3/services/dvt/instruments/activity_trace_tap.py:204-215]() |
| `CMD_END_ROW` | `2` | Flushes the current stack into a dataclass instance [pymobiledevice3/services/dvt/instruments/activity_trace_tap.py:13-13]() |
| `CMD_TABLE_RESET` | `0x64` | Clears the stack and increments the generation [pymobiledevice3/services/dvt/instruments/activity_trace_tap.py:15-15](), [pymobiledevice3/services/dvt/instruments/activity_trace_tap.py:182-186]() |
| `CMD_STRUCT` | `0x69` | Groups the last `N` stack items into a single tuple [pymobiledevice3/services/dvt/instruments/activity_trace_tap.py:18-18](), [pymobiledevice3/services/dvt/instruments/activity_trace_tap.py:192-202]() |

Sources: [pymobiledevice3/services/dvt/instruments/activity_trace_tap.py:12-20](), [pymobiledevice3/services/dvt/instruments/activity_trace_tap.py:158-180](), [pymobiledevice3/services/dvt/instruments/activity_trace_tap.py:192-202](), [pymobiledevice3/services/dvt/instruments/activity_trace_tap.py:204-215]()

## Energy Monitoring

- **EnergyMonitor**: Samples per-process energy usage from the Xcode debug-gauge energy provider (`com.apple.xcode.debug-gauge-data-providers.Energy`) [pymobiledevice3/services/dvt/instruments/energy_monitor.py:9-24](). It manages sampling sessions for specified PIDs, ensuring previous sampling loops are stopped upon entry, and exposes an async iterator yielding energy attribute samples [pymobiledevice3/services/dvt/instruments/energy_monitor.py:31-60]().

Sources: [pymobiledevice3/services/dvt/instruments/energy_monitor.py:9-60]()

## Environmental Control and Simulation

`pymobiledevice3` supports modifying the device's perceived environment through ConditionInducers, Location simulation, and Lockdown-level tools.

### ConditionInducer
Allows enabling specific system conditions such as Thermal States or Network Conditioning via the `com.apple.instruments.server.services.ConditionInducer` channel [pymobiledevice3/services/dvt/instruments/condition_inducer.py:10-32]().
- **Available Operations**: `list()` retrieves available profiles via `availableConditionInducers`, `set(profile_identifier)` activates a profile, and `clear()` disables the active condition via `disableActiveCondition` [pymobiledevice3/services/dvt/instruments/condition_inducer.py:13-68]().

### Location Simulation
The `LocationSimulation` service overrides the device GPS coordinates globally via the `com.apple.instruments.server.services.LocationSimulation` DTX channel [pymobiledevice3/services/dvt/instruments/location_simulation.py:7-24](). Alternatively, `DtSimulateLocation` provides a fallback mechanism using the `com.apple.dt.simulatelocation` lockdown developer service [pymobiledevice3/services/dvt/instruments/location_simulation.py:17-47](), [pymobiledevice3/services/simulate_location.py:8-40]().

Sources: [pymobiledevice3/services/dvt/instruments/condition_inducer.py:10-68](), [pymobiledevice3/services/dvt/instruments/location_simulation.py:7-47](), [pymobiledevice3/services/simulate_location.py:8-40]()

## Sysmon Monitoring

The `Sysmontap` service provides high-frequency system and process attribute monitoring (CPU, memory, etc.) over `com.apple.instruments.server.services.sysmontap` [pymobiledevice3/services/dvt/instruments/sysmontap.py:10-21](). It dynamically creates dataclasses for process and system telemetry based on attributes discovered via `DeviceInfo` [pymobiledevice3/services/dvt/instruments/sysmontap.py:38-68]().

### Sysmon Architecture

```mermaid
graph TB
    subgraph "CliSpace"
        C2["iter_processes<br/>cli/developer/dvt/sysmon/process.py"]
        T1["sysmon_process_monitor_threshold_task"]
    end

    subgraph "ServiceSpace"
        S2["Sysmontap<br/>services/dvt/instruments/sysmontap.py"]
        S3["DeviceInfo<br/>services/dvt/instruments/device_info.py"]
    end

    C2 -->|"consumes"| S2
    S2 -->|"initializesWith"| S3
    S3 -->|"provides"| ATTRS["sysmon_process_attributes<br/>sysmon_system_attributes"]
    S2 -->|"yields"| D["SysmonProcessAttributes<br/>dataclass"]
    T1 -->|"filtersVia"| F1["_matches_filters"]
```

The CLI implementation includes filtering logic (`_matches_filters`) [pymobiledevice3/cli/developer/dvt/sysmon/process.py:155-158]() and human-readable formatting for byte fields like `physFootprint` [pymobiledevice3/cli/developer/dvt/sysmon/process.py:169-178](). It supports derived fields such as `cpuUsageLifetime` to distinguish chronic hogs from momentary spikes [pymobiledevice3/cli/developer/dvt/sysmon/process.py:205-219]().

Sources: [pymobiledevice3/services/dvt/instruments/sysmontap.py:10-68](), [pymobiledevice3/cli/developer/dvt/sysmon/process.py:155-178](), [pymobiledevice3/cli/developer/dvt/sysmon/process.py:205-219]()

## Process Control, Application Listing, and Screenshots

Beyond monitoring, the Instruments stack provides primitives for managing process lifecycles, capturing screenshots, and discovering installed software.

- **ApplicationListing**: Enumerates installed applications using the `com.apple.instruments.server.services.device.applictionListing` channel via `installedApplicationsMatching:registerUpdateToken:` [pymobiledevice3/services/dvt/instruments/application_listing.py:7-36]().
- **Screenshot**: Captures the device screen using the `com.apple.instruments.server.services.screenshot` channel via `takeScreenshot` [pymobiledevice3/services/dvt/instruments/screenshot.py:5-29]().

Sources: [pymobiledevice3/services/dvt/instruments/application_listing.py:7-36](), [pymobiledevice3/services/dvt/instruments/screenshot.py:5-29]()

## Implementation Summary

All instrument services inherit from `DtxService` or the specialized `Tap` base class, providing a consistent async context manager interface.

```mermaid
graph LR
    subgraph "DtxServiceHierarchy"
        B1["DtxService<br/>dtx_service.py"]
    end

    subgraph "InstrumentsImplementations"
        I1["LocationSimulation<br/>location_simulation.py"]
        I2["EnergyMonitor<br/>energy_monitor.py"]
        I3["ConditionInducer<br/>condition_inducer.py"]
        I4["ActivityTraceTap<br/>activity_trace_tap.py"]
        I5["Sysmontap<br/>sysmontap.py"]
        I6["ApplicationListing<br/>application_listing.py"]
        I7["Screenshot<br/>screenshot.py"]
    end

    I1 -->|"inherits"| B1
    I2 -->|"inherits"| B1
    I3 -->|"inherits"| B1
    I6 -->|"inherits"| B1
    I7 -->|"inherits"| B1
    I4 -->|"inherits"| TAP["Tap<br/>tap.py"]
    I5 -->|"inherits"| TAP
    
    B1 -->|"manages"| DX["DTXService<br/>dtx.py"]
    DX -->|"selector"| DM["@dtx_method"]
```

Sources: [pymobiledevice3/services/dvt/instruments/activity_trace_tap.py:81-121](), [pymobiledevice3/services/dvt/instruments/application_listing.py:16-36](), [pymobiledevice3/services/dvt/instruments/condition_inducer.py:25-68](), [pymobiledevice3/services/dvt/instruments/energy_monitor.py:22-60](), [pymobiledevice3/services/dvt/instruments/location_simulation.py:17-47](), [pymobiledevice3/services/dvt/instruments/screenshot.py:12-29](), [pymobiledevice3/services/dvt/instruments/sysmontap.py:10-68]()

---

# Page: Developer Mode and Disk Images

# Developer Mode and Disk Images

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/cli/amfi.py](pymobiledevice3/cli/amfi.py)
- [pymobiledevice3/cli/cryptex.py](pymobiledevice3/cli/cryptex.py)
- [pymobiledevice3/cli/mounter.py](pymobiledevice3/cli/mounter.py)
- [pymobiledevice3/services/amfi.py](pymobiledevice3/services/amfi.py)
- [pymobiledevice3/services/cryptexd.py](pymobiledevice3/services/cryptexd.py)
- [pymobiledevice3/services/mobile_image_mounter.py](pymobiledevice3/services/mobile_image_mounter.py)
- [tests/services/test_cryptexd.py](tests/services/test_cryptexd.py)
- [tests/services/test_mobile_image_mounter.py](tests/services/test_mobile_image_mounter.py)

</details>



## Purpose and Scope
This page documents the technical implementation of developer mode enablement via AMFI (`AmfiService`), disk image mounting via `MobileImageMounterService`, personalized Developer Disk Images (DDIs) for iOS 17+, the `cryptexd` daemon service (`CryptexdService`), and their associated CLI commands (`mounter` and `cryptex`). These are mandatory prerequisites for all DVT-based instrumentation services and remote debugging.

Sources: [pymobiledevice3/services/amfi.py:1-30](), [pymobiledevice3/services/mobile_image_mounter.py:36-57](), [pymobiledevice3/services/cryptexd.py:1-50]()

---

## Developer Mode Enablement (AMFI)
On iOS 16+, Developer Mode must be explicitly enabled before any developer disk images can be mounted or instrumentation services can run. This is managed via the `com.apple.amfi.lockdown` service, implemented in `AmfiService` [pymobiledevice3/services/amfi.py:17-30]().

### Enablement Workflow
The process involves three distinct actions defined in the AMFI service [pymobiledevice3/services/amfi.py:26-28]():
1. **REVEAL** (`0`): Makes the "Developer Mode" toggle visible in the device's Settings UI by triggering AMFI to create an override path [pymobiledevice3/services/amfi.py:36-48]().
2. **ENABLE** (`1`): Requests the device to enable the mode. This triggers a system alert and requires a device reboot [pymobiledevice3/services/amfi.py:50-78](). If a passcode is set, it raises `DeviceHasPasscodeSetError` [pymobiledevice3/services/amfi.py:70-71]().
3. **ACCEPT** (`2`): Executed after reboot to confirm the user's intent and finalize enablement [pymobiledevice3/services/amfi.py:89-100]().

The `enable_developer_mode` method optionally uses `HeartbeatService` to maintain a connection until the reboot occurs, then utilizes `retry_create_using_usbmux` to re-establish lockdown and send the final confirmation [pymobiledevice3/services/amfi.py:81-87]().

### Code Entity Mapping: AMFI Service

Title: AMFI Service Enablement Architecture and Flow

```mermaid
graph TD
    subgraph CLI_Layer ["pymobiledevice3/cli/amfi.py"]
        CLI_Reveal["reveal_developer_mode"]
        CLI_Enable["enable_developer_mode"]
    end

    subgraph Service_Layer ["pymobiledevice3/services/amfi.py"]
        AmfiSvc["AmfiService"]
        LockdownProv["LockdownServiceProvider"]
        HB["HeartbeatService"]
    end

    subgraph Device_Side ["AMFI Daemon"]
        AMFI_DAEMON["com.apple.amfi.lockdown"]
    end

    CLI_Reveal -->|"reveal_developer_mode_option_in_ui()"| AmfiSvc
    CLI_Enable -->|"enable_developer_mode()"| AmfiSvc
    AmfiSvc -->|"start_lockdown_service()"| LockdownProv
    AmfiSvc -->|"action: 1 (DEVELOPER_MODE_ENABLE)"| AMFI_DAEMON
    AmfiSvc -->|"HeartbeatService.start()"| HB
    HB -.->|"Wait for disconnect"| DeviceReboot["Device Reboot"]
    DeviceReboot -->|"action: 2 (DEVELOPER_MODE_ACCEPT)"| AMFI_DAEMON
```
Sources: [pymobiledevice3/services/amfi.py:17-100](), [pymobiledevice3/cli/amfi.py:18-39](), [pymobiledevice3/services/heartbeat.py:14-15]()

---

## Mobile Image Mounter (`MobileImageMounterService`)
The `MobileImageMounterService` communicates with `/usr/libexec/mobile_storage_proxy` on the device to manage disk images [pymobiledevice3/services/mobile_image_mounter.py:36-49](). It supports both standard Lockdown and RSD (Remote Service Discovery) via the `com.apple.mobile.mobile_image_mounter.shim.remote` service name [pymobiledevice3/services/mobile_image_mounter.py:49-57]().

### Core Commands
The service implements several key commands via `_send_recv` (plist-based protocol) [pymobiledevice3/services/mobile_image_mounter.py:59-60]():
- **CopyDevices**: Lists currently mounted images [pymobiledevice3/services/mobile_image_mounter.py:75-87]().
- **LookupImage**: Checks if a specific `ImageType` (e.g., "Developer", "Personalized") is present and returns its signature [pymobiledevice3/services/mobile_image_mounter.py:88-108]().
- **UnmountImage**: Removes a mounted image from a specific path (iOS 14+) [pymobiledevice3/services/mobile_image_mounter.py:138-161]().

### Implementation: Image Mounter Logic

Title: Mobile Image Mounter Sequence

```mermaid
sequenceDiagram
    participant CLI as "mounter CLI [pymobiledevice3/cli/mounter.py]"
    participant MIM as "MobileImageMounterService [pymobiledevice3/services/mobile_image_mounter.py]"
    participant MSP as "mobile_storage_proxy (Device)"

    CLI->>MIM: upload_image(image_bytes, signature)
    MIM->>MSP: Command: "ReceiveBytes" (ImageType, ImageSize, ImageSignature)
    MSP-->>MIM: Status: "ReceiveBytesAck"
    MIM->>MSP: [Raw DMG Bytes]
    MSP-->>MIM: Status: "Complete"
    CLI->>MIM: mount_image(ImageType, signature)
    MIM->>MSP: Command: "MountImage" (ImageType, ImageSignature)
    MSP-->>MIM: Status: "Complete"
```
Sources: [pymobiledevice3/services/mobile_image_mounter.py:36-161](), [pymobiledevice3/cli/mounter.py:46-160]()

---

## Personalized DDIs and Cryptexd (`CryptexdService`)
On iOS 17+, developer disk images are delivered as Cryptex1 bundles managed by the `cryptexd` daemon over Remote Service Discovery (RSD) [pymobiledevice3/services/cryptexd.py:12-50]().

### `CryptexdService` Architecture
`CryptexdService` communicates with `com.apple.security.cryptexd.remote` over an RSD tunnel [tests/services/test_cryptexd.py:67](). It invokes routines such as `copy-installed`, `get-nonce`, `roll-nonce`, `uninstall`, and DDI installation routines [pymobiledevice3/services/cryptexd.py:1-50]().

Key classes and helper functions:
- `fetch_cryptex_ddi()`: Downloads and caches the Cryptex1 DDI `Restore` directory from the DeveloperDiskImage repository [pymobiledevice3/services/cryptexd.py:54-92]().
- `load_cryptex1_assets()`: Loads the four payloads (`image`, `trustcache`, `cryptex_info`, `root_hash`) and build identity parameters [pymobiledevice3/services/cryptexd.py:132-163]().
- `InstalledCryptex`: Dataclass representing an installed cryptex (e.g. `com.apple.MobileAsset.DDI`) [pymobiledevice3/services/cryptexd.py:123-129]().

Title: Cryptexd Service Component Mapping

```mermaid
graph TD
    subgraph CLI_Layer ["pymobiledevice3/cli/cryptex.py"]
        C_List["cryptex_list"]
        C_Install["cryptex_auto_install"]
        C_Nonce["cryptex_nonce"]
    end

    subgraph Service_Layer ["pymobiledevice3/services/cryptexd.py"]
        CryptexSvc["CryptexdService"]
        FetchDDI["fetch_cryptex_ddi()"]
        LoadAssets["load_cryptex1_assets()"]
    end

    subgraph Device_Side ["RSD"]
        CryptexdDaemon["com.apple.security.cryptexd.remote"]
    end

    C_List -->|"copy_installed()"| CryptexSvc
    C_Install -->|"auto_install_ddi()"| CryptexSvc
    C_Nonce -->|"get_nonce()"| CryptexSvc
    CryptexSvc -->|"invoke('copy-installed')"| CryptexdDaemon
    FetchDDI -->|"DeveloperDiskImageRepository"| LoadAssets
    LoadAssets -->|"Cryptex1Assets"| CryptexSvc
```
Sources: [pymobiledevice3/services/cryptexd.py:1-163](), [pymobiledevice3/cli/cryptex.py:32-117]()

---

## Mounter and Cryptex CLI Commands

### Mounter CLI (`pymobiledevice3/cli/mounter.py`)
| Command | Class/Function | Description |
|---------|----------------|-------------|
| `list` | `mounter_list` | List all mounted images and their signatures [pymobiledevice3/cli/mounter.py:46-60](). |
| `lookup` | `mounter_lookup` | Check if a specific image type is mounted [pymobiledevice3/cli/mounter.py:62-71](). |
| `mount-developer` | `mounter_mount_developer` | Manually mount a standard DDI with its signature [pymobiledevice3/cli/mounter.py:97-122](). |
| `mount-personalized`| `mounter_mount_personalized`| Mount personalized images using a build manifest and trust cache [pymobiledevice3/cli/mounter.py:124-159](). |
| `auto-mount` | `mounter_auto_mount` | Automatically detect, download (if needed), and mount the correct DDI [pymobiledevice3/cli/mounter.py:161-197](). |
| `umount-developer` | `mounter_umount_developer` | Unmount the developer partition [pymobiledevice3/cli/mounter.py:73-83](). |
| `umount-personalized` | `mounter_umount_personalized` | Unmount a personalized image [pymobiledevice3/cli/mounter.py:85-95](). |
| `query-developer-mode-status` | `mounter_query_developer_mode_status` | Query if developer mode is currently active [pymobiledevice3/cli/mounter.py:198-203](). |

Sources: [pymobiledevice3/cli/mounter.py:39-210]()

### Cryptex CLI (`pymobiledevice3/cli/cryptex.py`)
| Command | Class/Function | Description |
|---------|----------------|-------------|
| `list` | `cryptex_list` | List installed cryptexes (`com.apple.MobileAsset.DDI`) [pymobiledevice3/cli/cryptex.py:32-38](). |
| `auto-install` | `cryptex_auto_install` | Personalize and install the DeveloperDiskImage cryptex via `cryptexd` [pymobiledevice3/cli/cryptex.py:40-66](). |
| `personalization-identifiers` | `cryptex_personalization_identifiers` | Read AppleImage4 chip instance identifiers [pymobiledevice3/cli/cryptex.py:68-74](). |
| `nonce` | `cryptex_nonce` | Read the nonce for a nonce domain [pymobiledevice3/cli/cryptex.py:76-89](). |
| `roll-nonce` | `cryptex_roll_nonce` | Roll a nonce domain's nonce [pymobiledevice3/cli/cryptex.py:91-105](). |
| `uninstall` | `cryptex_uninstall` | Uninstall an installed cryptex by identifier [pymobiledevice3/cli/cryptex.py:107-117](). |

Sources: [pymobiledevice3/cli/cryptex.py:16-117]()

---

## Error Handling and Prerequisites
Before mounting or installing disk images, strict validations are performed:
1. **Mount Status**: If an image is already mounted, `AlreadyMountedError` is raised [pymobiledevice3/services/mobile_image_mounter.py:71-72]().
2. **Developer Mode**: On iOS 16+, `raise_if_cannot_mount()` checks `get_developer_mode_status()`. If disabled, `DeveloperModeIsNotEnabledError` is raised [pymobiledevice3/services/mobile_image_mounter.py:73-74]().
3. **Cryptex Errors**: `CryptexError` is raised when daemon routines return non-zero exit codes or `cferr` structures [tests/services/test_cryptexd.py:81-100]().

Sources: [pymobiledevice3/services/mobile_image_mounter.py:63-75](), [tests/services/test_cryptexd.py:81-100]()

---
Sources: [pymobiledevice3/services/amfi.py:1-100](), [pymobiledevice3/cli/amfi.py:1-39](), [pymobiledevice3/services/mobile_image_mounter.py:1-161](), [pymobiledevice3/cli/mounter.py:1-210](), [pymobiledevice3/services/cryptexd.py:1-163](), [pymobiledevice3/cli/cryptex.py:1-117](), [tests/services/test_cryptexd.py:1-100]()

---

# Page: Screen Streaming and Remote Display

# Screen Streaming and Remote Display

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/cli/developer/core_device.py](pymobiledevice3/cli/developer/core_device.py)
- [pymobiledevice3/remote/core_device/MOTION_TEAR_FINDINGS.md](pymobiledevice3/remote/core_device/MOTION_TEAR_FINDINGS.md)
- [pymobiledevice3/remote/core_device/audio_player.py](pymobiledevice3/remote/core_device/audio_player.py)
- [pymobiledevice3/remote/core_device/display_service.py](pymobiledevice3/remote/core_device/display_service.py)
- [pymobiledevice3/remote/core_device/hevc_av.py](pymobiledevice3/remote/core_device/hevc_av.py)
- [pymobiledevice3/remote/core_device/hevc_rps.py](pymobiledevice3/remote/core_device/hevc_rps.py)
- [pymobiledevice3/remote/core_device/hid_service.py](pymobiledevice3/remote/core_device/hid_service.py)
- [pymobiledevice3/remote/core_device/media_stream_offer.py](pymobiledevice3/remote/core_device/media_stream_offer.py)
- [pymobiledevice3/remote/core_device/pasteboard_service.py](pymobiledevice3/remote/core_device/pasteboard_service.py)
- [pymobiledevice3/remote/core_device/rfb_clipboard.py](pymobiledevice3/remote/core_device/rfb_clipboard.py)
- [pymobiledevice3/remote/core_device/screen_stream.py](pymobiledevice3/remote/core_device/screen_stream.py)
- [pymobiledevice3/remote/core_device/vnc_server.py](pymobiledevice3/remote/core_device/vnc_server.py)
- [pymobiledevice3/remote/core_device/vt_jpeg.py](pymobiledevice3/remote/core_device/vt_jpeg.py)
- [pymobiledevice3/resources/serve_web/viewer.css](pymobiledevice3/resources/serve_web/viewer.css)
- [pymobiledevice3/resources/serve_web/viewer.html](pymobiledevice3/resources/serve_web/viewer.html)
- [pymobiledevice3/resources/serve_web/viewer.js](pymobiledevice3/resources/serve_web/viewer.js)
- [tests/remote/core_device/test_media_stream_offer.py](tests/remote/core_device/test_media_stream_offer.py)
- [tests/remote/core_device/test_pasteboard_monitor.py](tests/remote/core_device/test_pasteboard_monitor.py)
- [tests/remote/core_device/test_rfb_clipboard.py](tests/remote/core_device/test_rfb_clipboard.py)
- [tests/remote/core_device/test_screen_stream_clipboard.py](tests/remote/core_device/test_screen_stream_clipboard.py)

</details>



PyMobileDevice3 provides a comprehensive implementation of the Apple **CoreDevice display stack**, enabling high-performance, low-latency screen mirroring and remote control for iOS 17+ devices. This stack leverages HEVC/RTP streaming for video, AAC-ELD for audio, and RemoteXPC-based HID services for user input.

## CoreDevice Display Stack Overview

The display architecture is built on the `DisplayService` (`com.apple.coredevice.displayservice`) RemoteXPC service `[pymobiledevice3/remote/core_device/display_service.py:53-56]()`. Unlike legacy screenshot methods, this stack provides a continuous hardware-accelerated video stream using standard protocols adapted for Apple's ecosystem.

### Data Flow and Layering
1. **Negotiation**: The host initiates a session via `DisplayService.start_video_stream()`, sending a `negotiatorOffer` `[pymobiledevice3/remote/core_device/display_service.py:74-89]()`. This offer is a complex bplist containing zlib-compressed protobufs describing codec parameters and feature strings `[pymobiledevice3/remote/core_device/media_stream_offer.py:1-14]()`.
2. **Transport**: The device begins pushing UDP RTP packets containing HEVC Access Units to the host's specified IP/Port `[pymobiledevice3/remote/core_device/screen_stream.py:1-13]()`.
3. **Depacketization**: The host receives RTP packets and reconstructs NAL units (RFC 7798) using `depacketize_hevc()` `[pymobiledevice3/remote/core_device/screen_stream.py:161-182]()`. Apple's stream includes a proprietary 14-byte trailer (`_DISPLAYSERVICE_NAL_TRAILER`) that is stripped to match Apple's own receiver behavior `[pymobiledevice3/remote/core_device/screen_stream.py:152-158]()`.
4. **Decoding/Viewing**:
   - **Web-based**: The NAL units are broadcast via HTTP chunked transfer to a browser, where **WebCodecs** handles hardware decoding `[pymobiledevice3/remote/core_device/screen_stream.py:1-13]()`.
   - **VNC-based**: The NAL units are decoded locally (via `VideoToolbox` in `vt_jpeg.py` on macOS or `libav` in `hevc_av.py` cross-platform) and served as raw RFB 3.8 frames `[pymobiledevice3/remote/core_device/vnc_server.py:9-23]()`.

### System Architecture Diagram
The following diagram maps the high-level display components to the specific code entities implementing the stack, bridging natural language spaces to code entities.

**Display Stack Entity Mapping**
```mermaid
graph TD
    subgraph "Host (PyMobileDevice3)"
        CLI["core_device.py CLI"] -- "invokes" --> SSS["ScreenStreamServer"]
        SSS -- "uses" --> DS["DisplayService"]
        DS -- "constructs offer" --> MSO["media_stream_offer.py"]
        
        UT["UdpMediaTransport"] -- "RTP Stream" --> DH["depacketize_hevc()"]
        DH -- "NAL Units" --> HRPS["HevcRpsTracker"]
        
        subgraph "Output Handlers"
            WCV["viewer.js (WebCodecs)"]
            VNC["VncStreamServer"]
        end
        
        HRPS -- "HTTP Broadcast" --> WCV
        HRPS -- "BGRA Frames" --> VNC
    end

    subgraph "iOS Device"
        DDS["com.apple.coredevice.displayservice"]
        ENC["Hardware HEVC Encoder"]
    end

    DS <--> DDS
    ENC -- "UDP RTP/HEVC" --> UT
```
Sources: `[pymobiledevice3/remote/core_device/screen_stream.py:1-182]`, `[pymobiledevice3/remote/core_device/display_service.py:48-64]`, `[pymobiledevice3/remote/core_device/media_stream_offer.py:1-77]`, `[pymobiledevice3/remote/core_device/vnc_server.py:9-23]`

---

## ScreenStreamServer (Web Viewer)

The `ScreenStreamServer` implements a browser-based viewer that requires no external dependencies like `ffmpeg`. It utilizes the browser's native HEVC decoding capabilities via the WebCodecs API.

### Implementation Details
* **Protocol**: Serves an HTML/JS frontend (`viewer.html`, `viewer.js`, `viewer.css`) and a chunked HTTP stream of HEVC NAL units `[pymobiledevice3/remote/core_device/screen_stream.py:1-13]()`.
* **Codec String**: Dynamically generates the WebCodecs codec string by parsing the Sequence Parameter Set (SPS) NAL unit `[pymobiledevice3/remote/core_device/screen_stream.py:1-13]()`.
* **Audio**: Supports AAC-ELD audio streaming via `AACELDDecoder` `[pymobiledevice3/remote/core_device/screen_stream.py:43-43]()`, which can be played back in the browser using audio handlers.
* **User Interface**: The browser viewer includes a cosmetic bezel, device-side hardware buttons, and a status panel showing frame counts and FPS `[pymobiledevice3/resources/serve_web/viewer.html:1-118]()`, `[pymobiledevice3/resources/serve_web/viewer.js:1-134]()`, `[pymobiledevice3/resources/serve_web/viewer.css:1-116]()`. It handles canvas rotation to match device orientation `[pymobiledevice3/resources/serve_web/viewer.js:1-134]()`.

### Key Functions
* `depacketize_hevc()`: Processes RFC 7798 RTP/HEVC payloads, handling Aggregation Packets (AP) and Fragmentation Units (FU) to emit complete NAL units `[pymobiledevice3/remote/core_device/screen_stream.py:161-182]()`.

Sources: `[pymobiledevice3/remote/core_device/screen_stream.py:1-182]`, `[pymobiledevice3/resources/serve_web/viewer.js:1-134]`, `[pymobiledevice3/resources/serve_web/viewer.html:1-118]`, `[pymobiledevice3/resources/serve_web/viewer.css:1-116]`

---

## VncStreamServer (RFB 3.8)

The `VncStreamServer` allows standard VNC clients (like macOS Screen Sharing) to connect to the device `[pymobiledevice3/remote/core_device/vnc_server.py:1-23]()`.

* **Decoding Architecture**: The server uses a pluggable decoder system resolved by `_resolve_decoder()` `[pymobiledevice3/remote/core_device/vnc_server.py:82-104]()`. On macOS, it defaults to `HevcToBgraTranscoder` from `vt_jpeg.py` (wrapping Apple's `VideoToolbox` via ctypes) `[pymobiledevice3/remote/core_device/vt_jpeg.py:1-1]()`. On other platforms, it uses `HevcToBgraTranscoder` from `hevc_av.py` (`libav`/PyAV) `[pymobiledevice3/remote/core_device/hevc_av.py:1-1]()`.
* **Zero-Loss Pipeline**: The server sends raw BGRA frames directly to the client using `_ENC_RAW` (0) encoding, skipping JPEG re-encoding to preserve quality and reduce CPU usage `[pymobiledevice3/remote/core_device/vnc_server.py:9-23]()`.
* **RPS Analysis**: Uses `HevcRpsTracker` to analyze HEVC slice headers `[pymobiledevice3/remote/core_device/vnc_server.py:46-46]()`. This allows the server to detect missing reference frames (due to UDP packet loss) and proactively request an I-frame (PLI) from the device to prevent visual tearing `[pymobiledevice3/remote/core_device/vnc_server.py:1-23]()`.

Sources: `[pymobiledevice3/remote/core_device/vnc_server.py:1-104]`, `[pymobiledevice3/remote/core_device/vt_jpeg.py:1-1]`, `[pymobiledevice3/remote/core_device/hevc_av.py:1-1]`, `[pymobiledevice3/remote/core_device/hevc_rps.py:1-1]`

---

## HID Input and Translation

Remote control is achieved via `UniversalHIDServiceService` (`com.apple.coredevice.hid.universalhidservice`) and `IndigoHIDService` (`com.apple.coredevice.hid.indigo`) RemoteXPC services `[pymobiledevice3/remote/core_device/hid_service.py:1-21]()`.

### Input Flow and Authentication
1. **Authentication Gate**: iOS only accepts HID reports if an active media stream (video or audio) is running. `dtuhidd` requires an active `action.mediastreamstart` session to flip authentication flags `[pymobiledevice3/remote/core_device/hid_service.py:101-110]()`.
2. **Touch Translation**: Browser pointer events are translated into 58-byte `TOUCHSCREEN_REPORT_ID` (0x09) reports for the `DIGITIZER_SURFACE_MAIN_TOUCHSCREEN` (ServiceID 257). Coordinates are normalized to a `0..65535` range `[pymobiledevice3/remote/core_device/hid_service.py:58-78]`, `[pymobiledevice3/remote/core_device/hid_service.py:118-118]()`.
3. **Keyboard Mapping**: Keystrokes are translated into a 240-bit usage bitmap (Report ID 0x01) covering the HID Keyboard usage page 0x07 `[pymobiledevice3/remote/core_device/hid_service.py:78-100]()`.
4. **Hardware Buttons**: Simulation of physical buttons (Home, Lock, Volume) is handled via `IndigoHIDService.send_button` using Consumer Page (0x0C) usages defined in `_NAMED_BUTTONS` `[pymobiledevice3/remote/core_device/screen_stream.py:115-122]()`.

**HID Entity Mapping**
```mermaid
graph LR
    subgraph "Web/VNC Frontend"
        PNT["PointerEvents"]
        KBD["KeyboardEvents"]
        BTN["HardwareButtonClicks"]
    end

    subgraph "PyMobileDevice3 Backend"
        UHS["UniversalHIDServiceService"]
        IHS["IndigoHIDService"]
        
        PNT -- "normalized 0..65535" --> UHS
        KBD -- "usage bitmap 0x07" --> UHS
        BTN -- "usage page 0x0C" --> IHS
    end

    subgraph "iOS dtuhidd"
        UHC["UniversalHIDClient"]
        IHC["IndigoHIDServer"]
    end

    UHS -- "rid=0x09/0x01" --> UHC
    IHS -- "IndigoButtonEvent" --> IHC
```
Sources: `[pymobiledevice3/remote/core_device/hid_service.py:1-130]`, `[pymobiledevice3/remote/core_device/screen_stream.py:115-122]`, `[pymobiledevice3/remote/core_device/vnc_server.py:142-192]`

### HID Translation Logic

| Input Category | Logic Handler | HID Report ID | Target Service |
| :--- | :--- | :--- | :--- |
| **Touch/Digitizer** | `mainTouchscreen` | `0x09` (58-byte) | `UniversalHIDServiceService` `[pymobiledevice3/remote/core_device/hid_service.py:58-78]()` |
| **Keyboard** | Usage Bitmap Builder | `0x01` (39-byte) | `UniversalHIDServiceService` `[pymobiledevice3/remote/core_device/hid_service.py:78-100]()` |
| **Hardware Buttons** | `_NAMED_BUTTONS` | `IndigoButtonEvent` | `IndigoHIDService` `[pymobiledevice3/remote/core_device/screen_stream.py:115-122]()` |

Sources: `[pymobiledevice3/remote/core_device/hid_service.py:1-130]`, `[pymobiledevice3/remote/core_device/screen_stream.py:115-122]`

---

## Clipboard Integration and Pasteboard Services

The display stream server integrates with the device pasteboard via `PasteboardService` (`com.apple.coredevice.pasteboardservice`) `[pymobiledevice3/remote/core_device/pasteboard_service.py:1-54]()`. 

* **PasteboardMonitor**: Watches for Darwin notifications (`com.apple.pasteboard.notify.changed`) to sync clipboard content bi-directionally between host and device `[pymobiledevice3/remote/core_device/pasteboard_service.py:46-54]()`.
* **Data Policies**: Supports inclusion policies such as `POLICY_ALL_RESOLVED`, `POLICY_ALL_PROMISED`, and `POLICY_PROMISE_SECONDARY` to manage payload size and avoid daemon stalls during large rich-text or image transfers `[pymobiledevice3/remote/core_device/pasteboard_service.py:108-123]()`.

Sources: `[pymobiledevice3/remote/core_device/pasteboard_service.py:1-54]`, `[tests/remote/core_device/test_pasteboard_monitor.py:1-506]`

---

## CLI Usage

The `core-device` CLI group provides commands for streaming and remote control `[pymobiledevice3/cli/developer/core_device.py:58-62]()`:

### Web Streaming
```shell
# Start the WebCodecs-based browser viewer
pymobiledevice3 developer core-device display serve-web
```
This command invokes `ScreenStreamServer`, providing a full-featured remote control interface including clipboard synchronization via `PasteboardService` and accessibility settings via `ConfigurationService` `[pymobiledevice3/cli/developer/core_device.py:15-54]()`.

### VNC Streaming
```shell
# Start the VNC (RFB) server
pymobiledevice3 developer core-device display serve-vnc
```
This command starts `VncStreamServer`. It is compatible with standard VNC clients and supports hardware-accelerated decoding on macOS via VideoToolbox `[pymobiledevice3/cli/developer/core_device.py:15-54]()`.

Sources: `[pymobiledevice3/cli/developer/core_device.py:15-62]`, `[pymobiledevice3/remote/core_device/screen_stream.py:1-13]`

---

# Page: Symbol Fetching and Debugserver

# Symbol Fetching and Debugserver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [misc/remotexpc_sniffer.py](misc/remotexpc_sniffer.py)
- [pymobiledevice3/cli/developer/debugserver.py](pymobiledevice3/cli/developer/debugserver.py)
- [pymobiledevice3/cli/developer/fetch_symbols.py](pymobiledevice3/cli/developer/fetch_symbols.py)
- [pymobiledevice3/cli/usbmux.py](pymobiledevice3/cli/usbmux.py)
- [pymobiledevice3/resources/__init__.py](pymobiledevice3/resources/__init__.py)
- [pymobiledevice3/resources/dsc_uuid_map.json](pymobiledevice3/resources/dsc_uuid_map.json)
- [pymobiledevice3/resources/dsc_uuid_map.py](pymobiledevice3/resources/dsc_uuid_map.py)
- [pymobiledevice3/resources/firmware_notifications.py](pymobiledevice3/resources/firmware_notifications.py)
- [pymobiledevice3/resources/notifications.txt](pymobiledevice3/resources/notifications.txt)
- [pymobiledevice3/services/debugserver_applist.py](pymobiledevice3/services/debugserver_applist.py)
- [pymobiledevice3/services/dtfetchsymbols.py](pymobiledevice3/services/dtfetchsymbols.py)
- [pymobiledevice3/services/remote_fetch_symbols.py](pymobiledevice3/services/remote_fetch_symbols.py)
- [tests/cli/developer/test_fetch_symbols.py](tests/cli/developer/test_fetch_symbols.py)
- [tests/services/instruments/test_fetch_symbols.py](tests/services/instruments/test_fetch_symbols.py)
- [tests/services/test_crash_reports.py](tests/services/test_crash_reports.py)
- [tests/services/test_remote_fetch_symbols.py](tests/services/test_remote_fetch_symbols.py)
- [tests/services/test_tcp_forwarder.py](tests/services/test_tcp_forwarder.py)

</details>



## Purpose and Scope
This document covers the technical architecture and implementation details for symbol fetching and debugserver integration in `pymobiledevice3`. It details how symbol files (Dyld Shared Cache / DSC and `dyld`) are retrieved across different iOS versions using `DtFetchSymbols` [pymobiledevice3/services/dtfetchsymbols.py:9-72]() and `RemoteFetchSymbolsService` [pymobiledevice3/services/remote_fetch_symbols.py:26-36](), how DSC UUID maps are parsed via `dsc_uuid_map.py` [pymobiledevice3/resources/dsc_uuid_map.py:45-110](), and how `debugserver` and `DebugServerAppList` [pymobiledevice3/services/debugserver_applist.py:10-33]() proxy debug traffic to enable external LLDB debugging sessions [pymobiledevice3/cli/developer/debugserver.py:43-156]().

---

## 1. Symbol Fetching Architecture (`dtfetchsymbols` & `remote_fetch_symbols`)

Symbol fetching is bifurcated by iOS version due to architectural changes introduced in iOS 17. For iOS versions prior to 17.0, `DtFetchSymbols` communicates with the `com.apple.dt.fetchsymbols` developer service over lockdown [pymobiledevice3/services/dtfetchsymbols.py:10-18](). For iOS 17 and later, symbol fetching leverages Remote Service Discovery (RSD) through `RemoteFetchSymbolsService` [pymobiledevice3/services/remote_fetch_symbols.py:26-36]() via RemoteXPC.

The CLI entry points are defined under the `fetch-symbols` command group (`pymobiledevice3/cli/developer/fetch_symbols.py`), which coordinates listing and downloading symbol files into the Xcode `DeviceSupport` layout [pymobiledevice3/cli/developer/fetch_symbols.py:21-115]().

### Symbol Fetching Data Flow

Title: "Symbol Fetching Architecture Data Flow"

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        CLI["CLI fetch-symbols download"]
    end

    subgraph CodeEntitySpace
        EntryPoint["fetch_symbols_download_task()\n[pymobiledevice3/cli/developer/fetch_symbols.py:43-97]"]
        CheckVer{"Product Version < 17.0?"}
        LegacyFetcher["DtFetchSymbols\n[pymobiledevice3/services/dtfetchsymbols.py:9-73]"]
        RemoteFetcher["RemoteFetchSymbolsService\n[pymobiledevice3/services/remote_fetch_symbols.py:26-36]"]
        Layout["create_device_support_layout()\n[pymobiledevice3/cli/developer/fetch_symbols.py:91-96]"]
    end

    CLI --> EntryPoint
    EntryPoint --> CheckVer
    CheckVer -- "Yes (iOS < 17)" --> LegacyFetcher
    CheckVer -- "No (iOS >= 17)" --> RemoteFetcher
    LegacyFetcher --> Layout
    RemoteFetcher --> Layout
```

Sources: [pymobiledevice3/cli/developer/fetch_symbols.py:21-115](), [pymobiledevice3/services/dtfetchsymbols.py:9-72](), [pymobiledevice3/services/remote_fetch_symbols.py:26-36]()

---

## 2. DSC UUID Mapping and Symbolication (`dsc_uuid_map`)

The `dsc_uuid_map.py` utility parses Dyld Shared Cache (DSC) binaries to build a mapping between image UUIDs, file paths, and the parent DSC UUID [pymobiledevice3/resources/dsc_uuid_map.py:45-110](). 

### Implementation Details
* **Magic Validation**: Validates the `dyld_v1` header and extracts the primary DSC UUID located at `DYLD_UUID_OFFSET` [pymobiledevice3/resources/dsc_uuid_map.py:19-63]().
* **Image Scanning**: Searches the binary for `MAGIC` (`\x0b\x10\x00\x00`) alignments to locate embedded image UUIDs and backward-scans for null-terminated image file paths [pymobiledevice3/resources/dsc_uuid_map.py:18-103]().
* **Sanitization**: Paths are normalized against standard partitions (`/System`, `/usr`, `/Applications`, `/private`) via `sanitize_path()` [pymobiledevice3/resources/dsc_uuid_map.py:21-43]().
* **Persistence**: Results are stored in `dsc_uuid_map.json` [pymobiledevice3/resources/dsc_uuid_map.py:20](), enabling debuggers to resolve memory addresses to symbol files without requiring full device volume copies.

Title: "DSC UUID Mapping Parse Flow"

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        UserScript["Run dsc_uuid_map.py CLI"]
    end

    subgraph CodeEntitySpace
        Main["main()\n[pymobiledevice3/resources/dsc_uuid_map.py:45-110]"]
        ReadDSC["dsc_path.read_bytes()\n[pymobiledevice3/resources/dsc_uuid_map.py:57]"]
        ParseUUID["UUID(bytes=dsc[DYLD_UUID_OFFSET])\n[pymobiledevice3/resources/dsc_uuid_map.py:63]"]
        ScanImages["Scan for MAGIC and Extract UUIDs\n[pymobiledevice3/resources/dsc_uuid_map.py:73-103]"]
        Store["json.dump(uuid_map)\n[pymobiledevice3/resources/dsc_uuid_map.py:104-105]"]
    end

    UserScript --> Main
    Main --> ReadDSC
    ReadDSC --> ParseUUID
    ParseUUID --> ScanImages
    ScanImages --> Store
```

Sources: [pymobiledevice3/resources/dsc_uuid_map.py:18-110]()

---

## 3. Debugserver Proxying and Application Listing

To attach debuggers like LLDB to running processes on iOS devices, `pymobiledevice3` proxies debugserver communication.

### Application Listing (`DebugServerAppList`)
The `DebugServerAppList` class connects to the `com.apple.debugserver.DVTSecureSocketProxy.applist` lockdown service to retrieve an XML/plist representation of installed applications visible to the debugserver subsystem [pymobiledevice3/services/debugserver_applist.py:10-33]().
* **Service Name**: `com.apple.debugserver.DVTSecureSocketProxy.applist` [pymobiledevice3/services/debugserver_applist.py:16]()
* **Parsing**: Reads chunks from the underlying service socket until `</plist>` is encountered, then deserializes via `plistlib.loads()` [pymobiledevice3/services/debugserver_applist.py:29-33]().

### Debugserver CLI & Service Proxying
The `debugserver` CLI group (`pymobiledevice3/cli/developer/debugserver.py`) provides commands to list apps, start debugserver instances, and automate LLDB attachment [pymobiledevice3/cli/developer/debugserver.py:43-156]().

Title: "Debugserver Start Server Proxy Selection"

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        User["User LLDB / CLI Invocation"]
    end

    subgraph CodeEntitySpace
        Cmd["debugserver_start_server()\n[pymobiledevice3/cli/developer/debugserver.py:59-100]"]
        VersionCheck{"Product Version < 17.0?"}
        LegacyService["com.apple.debugserver.DVTSecureSocketProxy\n[pymobiledevice3/cli/developer/debugserver.py:76]"]
        ModernService["com.apple.internal.dt.remote.debugproxy\n[pymobiledevice3/cli/developer/debugserver.py:78]"]
        Forwarder["LockdownTcpForwarder\n[pymobiledevice3/cli/developer/debugserver.py:84]"]
        RSDPort["Get Service Port via RSD\n[pymobiledevice3/cli/developer/debugserver.py:96]"]
    end

    User --> Cmd
    Cmd --> VersionCheck
    VersionCheck -- "Yes (< 17.0)" --> LegacyService
    VersionCheck -- "No (>= 17.0)" --> ModernService
    LegacyService --> Forwarder
    ModernService --> RSDPort
```

Sources: [pymobiledevice3/cli/developer/debugserver.py:43-100](), [pymobiledevice3/services/debugserver_applist.py:10-33]()

---

## 4. LLDB Integration & Data Flow

When executing `pymobiledevice3 developer debugserver lldb`, the tool orchestrates project building/unpacking, installation, and debugserver initialization [pymobiledevice3/cli/developer/debugserver.py:102-156]().

### Tunnel Constraints and Error Handling
* **Userspace Tunnel Restrictions**: If the service provider operates over an in-process userspace tunnel (`service_provider.is_in_process_tunnel`), launching external LLDB processes fails because the loopback/userspace endpoint is unreachable from outside the Python process [pymobiledevice3/cli/developer/debugserver.py:149-156](). This raises a `RoutableTunnelRequiredError` [pymobiledevice3/cli/developer/debugserver.py:152]().
* **RSD Requirements**: For iOS 17+, connections outside legacy lockdown require a valid Remote Service Discovery (RSD) channel (`RemoteServiceDiscoveryService`), otherwise a `RSDRequiredError` is raised [pymobiledevice3/cli/developer/debugserver.py:86-88]().

Sources: [pymobiledevice3/cli/developer/debugserver.py:75-156]()

---

# Page: Testing and UI Automation

# Testing and UI Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/_lazy_imports.py](pymobiledevice3/_lazy_imports.py)
- [pymobiledevice3/cli/developer/dvt/__init__.py](pymobiledevice3/cli/developer/dvt/__init__.py)
- [pymobiledevice3/cli/developer/dvt/core_profile_session.py](pymobiledevice3/cli/developer/dvt/core_profile_session.py)
- [pymobiledevice3/cli/developer/dvt/sysmon/__init__.py](pymobiledevice3/cli/developer/dvt/sysmon/__init__.py)
- [pymobiledevice3/services/dvt/instruments/dvt_provider.py](pymobiledevice3/services/dvt/instruments/dvt_provider.py)
- [pymobiledevice3/services/dvt/testmanaged/dtx_services.py](pymobiledevice3/services/dvt/testmanaged/dtx_services.py)
- [pymobiledevice3/services/dvt/testmanaged/xctest_types.py](pymobiledevice3/services/dvt/testmanaged/xctest_types.py)
- [pymobiledevice3/services/dvt/testmanaged/xcuitest.py](pymobiledevice3/services/dvt/testmanaged/xcuitest.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/services/instruments/__init__.py](tests/services/instruments/__init__.py)
- [tests/services/instruments/test_core_profile_session.py](tests/services/instruments/test_core_profile_session.py)
- [tests/services/instruments/test_dvt_provider.py](tests/services/instruments/test_dvt_provider.py)
- [tests/services/test_xcuitest.py](tests/services/test_xcuitest.py)
- [tests/test_lazy_imports.py](tests/test_lazy_imports.py)

</details>



## Purpose and Scope

This document covers `pymobiledevice3`'s capabilities for automated testing and UI interaction on iOS devices, as well as the repository's own internal testing infrastructure [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:1-8](). It focuses on the execution of XCTest-based test bundles using the DTX protocol, a system used by Xcode for UI automation, performance testing, and integration tests [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:1-8]().

The primary entry point for these capabilities is the `XCUITestService`, which orchestrates the complex multi-channel handshake required to run tests [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:94-110](). This service is used for:

1.  **XCUITest Execution** — Running native XCTest bundles (typically `.xctest` inside an `.app` runner) [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:119-133]().
2.  **WebDriverAgent (WDA) Integration** — Launching and managing WDA as an XCUITest runner to enable high-level UI automation [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:66]() / [tests/services/test_xcuitest.py:1-13]().

For iOS 17+, an active RemoteXPC tunnel is required to reach the `testmanagerd` service via Remote Service Discovery (RSD) [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:61-63]().

*   For details on the service architecture, multi-channel DTX communication, and `DvtSecureSocketProxy`, see [XCUITest Service Architecture](#5.1).
*   For the underlying testmanagerd protocol, `dtx_services.py` proxies, and lifecycle events, see [Test Manager Communication Protocol](#5.2).
*   For test configuration, execution sequence, and WDA integration, see [Test Configuration and Execution Flow](#5.3).
*   For details on `tests/` layout, fixtures, markers, and CI workflows, see [Repository Test Suite and CI](#5.4).

Sources: [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:1-133](), [tests/services/test_xcuitest.py:1-13]()

---

## XCUITest Service Architecture

The `XCUITestService` orchestrates the execution of XCTest-based test bundles through Apple's `testmanagerd` daemon [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:54-69](). It establishes multiple DTX (Developer Tools eXchange) channels—typically a control channel for session authorization and a main channel for test execution and reverse proxying from the runner [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:145-162]().

### High-Level Entity Mapping

The following diagram bridges the conceptual "Test Orchestration" space to the specific classes and services in the codebase.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        direction TB
        A["Test Execution Request"]
        B["Test Lifecycle Events"]
        C["Test Runner Process"]
    end

    subgraph "CodeEntitySpace_pymobiledevice3"
        direction TB
        D["XCUITestService"]
        E["_TestManagerProvider"]
        F["TestConfig"]
        G["XCUITestListener"]
        H["XCTestManager_IDEInterface"]
        I["XCTestManager_DaemonConnectionInterface"]
        J["XCTestDriverInterface"]
        K["ProcessControlChannel"]
    end

    A --> D
    D --> E
    D --> F
    E --> I
    E --> H
    J --> B
    B --> G
    D --> K
```
Sources: [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:54-110](), [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:145-162]()

### Key Components

| Component | File Location | Purpose |
| :--- | :--- | :--- |
| `XCUITestService` | [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:94-110]() | Main orchestrator for the XCUITest lifecycle. |
| `_TestManagerProvider` | [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:54-69]() | DTX transport provider for `testmanagerd` services. |
| `XCUITestListener` | [pymobiledevice3/services/dvt/testmanaged/dtx_services.py:56-61]() | Interface to receive lifecycle events (test suite/case start/finish). |
| `ProxyIdeToDriverService` | [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:75-88]() | Specialized proxy that waits for the runner to open a reverse channel. |
| `ProcessControlChannel` | [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:90-92]() | Opens the ProcessControl service channel on the DVT connection. |
| `XCTestCaseResult` | [pymobiledevice3/services/dvt/testmanaged/dtx_services.py:49-54]() | Result record for a single test case execution. |

Sources: [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:31-110](), [pymobiledevice3/services/dvt/testmanaged/dtx_services.py:49-165]()

For details, see [XCUITest Service Architecture](#5.1).

---

## Test Manager Communication Protocol

Communication with `testmanagerd` relies on the DTX protocol [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:1-8](). `pymobiledevice3` implements the `XCTestManager` interfaces used by Xcode to communicate with the device-side daemon and the test runner process [pymobiledevice3/services/dvt/testmanaged/dtx_services.py:1-11]().

### Protocol Interaction Diagram

This diagram maps the protocol interfaces to the `DTXService` subclasses that implement them during a typical handshake.

```mermaid
sequenceDiagram
    participant IDE as "XCUITestService"
    participant TM as "testmanagerd"
    participant Runner as "XCTest_Runner_App"

    Note over IDE, TM: "XCTestManager_DaemonConnectionInterface"
    IDE->>TM: "init_ctrl_session(product_major_version)"
    TM-->>IDE: "return confirmation"

    Note over IDE, Runner: "XCTestDriverInterface"
    Runner->>IDE: "_XCT_testRunnerReadyWithCapabilities"
    IDE-->>Runner: "return XCTestConfiguration"

    Note over IDE, Runner: "XCTestManager_IDEInterface"
    Runner->>IDE: "_XCT_testCase_didStart"
    Runner->>IDE: "_XCT_testCase_didFinish"
    IDE->>IDE: "Dispatch_to_XCUITestListener"
```
Sources: [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:173-190](), [pymobiledevice3/services/dvt/testmanaged/dtx_services.py:1-11]()

### Key Data Structures
*   **`XCTestConfiguration`**: The primary configuration archive (`NSKeyedArchive`) containing bundle IDs and environment variables [pymobiledevice3/services/dvt/testmanaged/xctest_types.py:51-101]().
*   **`XCTCapabilities`**: Negotiated feature sets between the IDE and the runner [pymobiledevice3/services/dvt/testmanaged/xctest_types.py:33-49]().
*   **`XCTTestIdentifier`**: Represents a specific test class and method, used for filtering tests to run [pymobiledevice3/services/dvt/testmanaged/xctest_types.py:125-151]().
*   **`register_xctest_classes`**: Ensures `NSKeyedArchive` proxy classes are registered to handle lazy import side effects [pymobiledevice3/services/dvt/testmanaged/dtx_services.py:31-36]() / [tests/test_lazy_imports.py:66-89]().

Sources: [pymobiledevice3/services/dvt/testmanaged/xctest_types.py:33-101](), [pymobiledevice3/services/dvt/testmanaged/dtx_services.py:31-36](), [tests/test_lazy_imports.py:66-89]()

For details, see [Test Manager Communication Protocol](#5.2).

---

## Test Configuration and Execution Flow

The execution flow involves preparing the environment, launching the runner process, and monitoring the DTX channels for test completion [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:119-162]().

### Test Execution Entity Mapping

The following diagram maps high-level test configuration and process control concepts to their underlying code entities.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        direction TB
        A["Test Configuration"]
        B["Runner Process Control"]
        C["Test Bundle Results"]
    end

    subgraph "CodeEntitySpace_pymobiledevice3"
        direction TB
        D["TestConfig"]
        E["ProcessControlChannel"]
        F["XCTestCaseResult"]
        G["XCUITestService"]
    end

    A --> D
    D --> G
    B --> E
    E --> G
    F --> G
```
Sources: [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:94-142](), [pymobiledevice3/services/dvt/testmanaged/dtx_services.py:49-54]()

### Execution Sequence
1.  **Preparation**: Generate `NSUUID` session identifier and construct `XCTestConfiguration` [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:136-143]().
2.  **Connection**: Open DTX connections to `com.apple.testmanagerd.lockdown.secure` (or RSD equivalent) via `_TestManagerProvider` [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:61-63]() / [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:145-148]().
3.  **Initialization**: Initialize control and main sessions on the daemon interface [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:149-165]().
4.  **Launch**: Start the runner application using `ProcessControlChannel` [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:159-160]().
5.  **Handshake**: Wait for the runner to signal it is ready via `XCTestDriverInterface` using `ProxyIdeToDriverService` [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:75-88]().
6.  **Monitoring**: Process incoming `_XCT_` calls until the test run completes [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:134-162]() / [tests/services/test_xcuitest.py:149-163]().

Sources: [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:61-162](), [tests/services/test_xcuitest.py:149-163]()

For details, see [Test Configuration and Execution Flow](#5.3).

---

## Repository Test Suite and CI

`pymobiledevice3` maintains a comprehensive test suite under `tests/` utilizing `pytest` and `pytest-asyncio` [tests/services/test_xcuitest.py:1-31](). The test harness supports both mocked/unit assertions and physical device testing [tests/test_lazy_imports.py:1-89]().

### Key Infrastructure Aspects
*   **Lazy Import Compatibility**: Tests include validation for PEP 810 lazy imports (`_lazy_imports.py`), ensuring module registrations for `NSKeyedArchive` types (`xctest_types.py`) remain correct under lazy evaluation [tests/test_lazy_imports.py:35-89]().
*   **Integration Tests**: Real device XCUITest validation suites are configured via JSON parameters to verify full runner handshakes and test plan completion [tests/services/test_xcuitest.py:1-163]().
*   **CI Workflows**: Automated checks execute `pytest`, type-checking (`pyright`), and style/linting (`ruff`).

Sources: [tests/test_lazy_imports.py:35-89](), [tests/services/test_xcuitest.py:1-163]()

For details, see [Repository Test Suite and CI](#5.4).

---

## Prerequisites and Requirements

*   **Developer Mode**: Must be enabled on iOS devices.
*   **DeveloperDiskImage**: Must be mounted to provide necessary developer services.
*   **Tunneling (iOS 17+)**: Requires a tunnel to access the RSD-based test manager service `com.apple.dt.testmanagerd.remote` [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:62]().
*   **DvtProvider**: Instrumentation services must be available to manage process control via `InstrumentsDvtProvider` [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:144]().

Sources: [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:61-144]()

---

# Page: XCUITest Service Architecture

# XCUITest Service Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/_lazy_imports.py](pymobiledevice3/_lazy_imports.py)
- [pymobiledevice3/cli/developer/dvt/__init__.py](pymobiledevice3/cli/developer/dvt/__init__.py)
- [pymobiledevice3/services/dvt/testmanaged/dtx_services.py](pymobiledevice3/services/dvt/testmanaged/dtx_services.py)
- [pymobiledevice3/services/dvt/testmanaged/xctest_types.py](pymobiledevice3/services/dvt/testmanaged/xctest_types.py)
- [pymobiledevice3/services/dvt/testmanaged/xcuitest.py](pymobiledevice3/services/dvt/testmanaged/xcuitest.py)
- [tests/services/test_xcuitest.py](tests/services/test_xcuitest.py)
- [tests/services/test_xcuitest_filter.py](tests/services/test_xcuitest_filter.py)
- [tests/services/xcuitest.example.json](tests/services/xcuitest.example.json)
- [tests/test_lazy_imports.py](tests/test_lazy_imports.py)

</details>



## Purpose and Scope

This document details the `XCUITestService` implementation and the multi-channel DTX communication pattern used for executing XCUITest-based test runners on iOS devices. It covers the interaction between the client, `testmanagerd`, and the test runner process, including the orchestration of session initialization, process authorization, and bidirectional event handling.

For higher-level WebDriverAgent automation commands, see section 10.5. For the underlying DTX protocol primitives, see section 4.1.

Sources:
- [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:1-8]()

## Overview

The XCUITest service provides programmatic access to Apple's XCTest framework. Unlike standard Instruments services that use a single DVT connection, XCUITest requires a complex multi-channel setup involving multiple connections to `testmanagerd`.

The implementation handles:
- **Multi-channel DTX establishment**: Managing control and main sessions simultaneously [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:143-161]().
- **XCTestConfiguration**: Generation and delivery of the test plan [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:135-142]().
- **Test Runner Lifecycle**: Launching the runner with specific environment variables and authorizing its PID [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:177-184]().
- **Bidirectional Event Handling**: Processing `_XCT_*` callbacks from the device while sending control commands [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:149-155]().

### System Entity to Code Mapping

The following diagram maps physical/system components to their corresponding Python classes and service identifiers in the codebase.

```mermaid
graph TD
    subgraph "PyMobileDevice3(IDE-Side)"
        XCUITestService["XCUITestService"]
        TMProvider["_TestManagerProvider"]
        ProxyIDE["ProxyIdeToDaemonService"]
        ProxyDriver["ProxyIdeToDriverService"]
        Listener["XCUITestListener"]
    end
    
    subgraph "iOS-Device"
        testmanagerd["testmanagerd"]
        TestRunner["TestRunnerProcess"]
    end
    
    XCUITestService --> TMProvider
    TMProvider --> ProxyIDE
    TMProvider --> ProxyDriver
    
    ProxyIDE -- "DTX-Control/Main" --> testmanagerd
    ProxyDriver -- "DTX-Reverse-Proxy" --> TestRunner
    testmanagerd -- "IPC" --> TestRunner
    
    Listener -. "receives-callbacks" .-> ProxyIDE
```

Sources:
- [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:54-88]()
- [pymobiledevice3/services/dvt/testmanaged/dtx_services.py:56-61]()

## Key Components and Classes

### XCUITestService
The primary orchestrator for the test run. It manages the lifecycle from configuration to cleanup [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:94-113]().

- **`run()`**: The main entry point. It generates a session ID (`NSUUID`), creates the `XCTestConfiguration`, initializes the DVT providers, and starts the test execution loop [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:119-143]().
- **Dual Providers**: It initializes two instances of `_TestManagerProvider` (control and main) to satisfy the protocol requirement of having separate channels for session management and test execution [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:145-146]().

### _TestManagerProvider and Proxy Services
A specialized `DtxServiceProvider` targeting `com.apple.testmanagerd`. It handles service name selection based on the connection type:
- **Tunnel (iOS 17+)**: `com.apple.dt.testmanagerd.remote` [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:62]()
- **Lockdown (iOS 14+)**: `com.apple.testmanagerd.lockdown.secure` [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:61]()
- **Legacy Lockdown**: `com.apple.testmanagerd.lockdown` [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:63]()

Proxy classes such as `ProxyIdeToDaemonService` and `ProxyIdeToDriverService` inherit from `DtxProxyService` to manage bidirectional channel bridging and reverse-channel acquisition (`wait_for_proxied_service`) [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:71-88]().

### XCUITestListener
A base class for handling lifecycle callbacks from the test runner. It implements the `XCTestManager_IDEInterface` logic to process incoming DTX messages. Users can override methods like `test_case_did_finish` to collect results [pymobiledevice3/services/dvt/testmanaged/dtx_services.py:56-61]().

### XCTTestIdentifier and Filtering
On iOS 17+, test filtering (running specific tests) requires the use of `XCTTestIdentifier` and `XCTTestIdentifierSet`. These objects represent structured test paths (e.g., `ClassName/methodName`) and are required by the runner to correctly apply `testsToRun` or `testsToSkip` filters [pymobiledevice3/services/dvt/testmanaged/xctest_types.py:125-184]().

Sources:
- [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:54-113]()
- [pymobiledevice3/services/dvt/testmanaged/dtx_services.py:56-61]()
- [pymobiledevice3/services/dvt/testmanaged/xctest_types.py:125-184]()

## Multi-Channel Communication Pattern

XCUITest execution relies on several DTX channels operating in parallel across multiple connections.

| Channel Type | Code Entity | Purpose |
|--------------|-------------|---------|
| **Control Daemon** | `ProxyIdeToDaemonService` | Session initialization (`init_ctrl_session`) and PID authorization [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:71-72](). |
| **Main Daemon** | `ProxyIdeToDaemonService` | Test session initiation (`init_session`) using the generated `XCTestConfiguration` [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:158](). |
| **Process Control** | `ProcessControlChannel` | Used to launch the test runner process on the device via DVT Instruments [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:90-91](). |
| **Test Driver** | `ProxyIdeToDriverService` | A reverse proxy channel where the **runner** connects back to the IDE to receive commands [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:75-88](). |

### Handshake and Data Flow

The sequence below illustrates the initialization of the `XCTestDriverInterface` and the reverse proxy mechanism.

```mermaid
sequenceDiagram
    participant IDE as "PyMobileDevice3"
    participant TM as "testmanagerd"
    participant Runner as "TestRunner"
    
    Note over IDE,TM: "Connection-1 (Control)"
    IDE->>TM: "init_ctrl_session(version)"
    
    Note over IDE,TM: "Connection-2 (Main)"
    IDE->>TM: "init_session(version, session_id, config)"
    
    Note over IDE,Runner: "Connection-3 (DVT Instruments)"
    IDE->>Runner: "Launch-Process (ProcessControlChannel)"
    
    IDE->>TM: "authorize_test_session(pid)"
    
    Runner->>IDE: "Reverse-DTX-Connection (ProxyIdeToDriverService)"
    Note right of IDE: "IDE waits via wait_for_proxied_service()"
    
    IDE->>Runner: "start_executing_test_plan()"
    Runner-->>IDE: "_XCT_testCaseDidStart"
```

Sources:
- [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:71-91]()
- [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:155-191]()

## Test Configuration and Environment

The `TestConfig` class (and its conversion to `XCTestConfiguration`) defines the parameters for the test run.

### XCTestConfiguration Data
This object is serialized using `NSKeyedArchiver` and sent to `testmanagerd`. Key fields include:
- `testBundleURL`: The path to the `.xctest` bundle within the runner app.
- `targetApplicationBundleID`: The bundle ID of the app being tested.
- `testsToRun` / `testsToSkip`: Sets of `XCTTestIdentifier` for selective execution (iOS 17+) [pymobiledevice3/services/dvt/testmanaged/xctest_types.py:51-101]().

### NSKeyedArchive Type Proxies
XCTest payloads travel over DTX as archived objects. `xctest_types.py` provides proxies for these types to ensure correct encoding/decoding. Note that these must be explicitly registered via `register_xctest_classes()` to avoid issues with lazy imports under Python 3.15+ [pymobiledevice3/services/dvt/testmanaged/dtx_services.py:31-36](), [tests/test_lazy_imports.py:66-89]().

Sources:
- [pymobiledevice3/services/dvt/testmanaged/xctest_types.py:51-117]()
- [pymobiledevice3/services/dvt/testmanaged/dtx_services.py:31-36]()
- [tests/test_lazy_imports.py:66-89]()

## Execution Flow Implementation

The `XCUITestService.run` method follows this precise sequence:

1. **Initialization**: Generate `NSUUID` and `XCTestConfiguration` [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:136-137]().
2. **Context Injection**: The `XCTestConfiguration` and `XCUITestListener` are injected into the DTX context (`tm_prov.dtx.ctx`) [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:150-154]().
3. **Session Init**: 
   - `init_ctrl_session` is called on the control daemon [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:173]().
   - `init_session` is called on the main daemon with the session ID and config [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:175]().
4. **Process Launch**: The runner app is launched via `ProcessControlChannel` [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:159]().
5. **Authorization**: The PID of the launched runner is authorized via the control daemon [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:184]().
6. **Driver Handshake**: The IDE waits for the runner to open a reverse channel (`XCTestDriverInterface`) using `wait_for_proxied_service` [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:81]().
7. **Test Execution**: Once the driver is ready, `start_executing_test_plan_with_protocol_version` is invoked to begin execution [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:191]().

Sources:
- [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:81-191]()

## CLI Commands and WDA Integration

The `xcuitest` execution primitives and underlying DVT instrumentation commands are organized under the developer CLI group (`pymobiledevice3/cli/developer/dvt/__init__.py`). They coordinate with `InstallationProxyService` and `XCUITestService` to inspect apps, verify runner deployment, and execute automated test suites [pymobiledevice3/cli/developer/dvt/__init__.py:39-44]().

Sources:
- [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:5-7]()
- [pymobiledevice3/cli/developer/dvt/__init__.py:39-44]()

---

# Page: Test Manager Communication Protocol

# Test Manager Communication Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/_lazy_imports.py](pymobiledevice3/_lazy_imports.py)
- [pymobiledevice3/cli/developer/dvt/__init__.py](pymobiledevice3/cli/developer/dvt/__init__.py)
- [pymobiledevice3/construct_compat.py](pymobiledevice3/construct_compat.py)
- [pymobiledevice3/dtx/fragment.py](pymobiledevice3/dtx/fragment.py)
- [pymobiledevice3/dtx/message.py](pymobiledevice3/dtx/message.py)
- [pymobiledevice3/dtx/message_aux.py](pymobiledevice3/dtx/message_aux.py)
- [pymobiledevice3/dtx/ns_types.py](pymobiledevice3/dtx/ns_types.py)
- [pymobiledevice3/dtx/structs.py](pymobiledevice3/dtx/structs.py)
- [pymobiledevice3/services/dvt/testmanaged/dtx_services.py](pymobiledevice3/services/dvt/testmanaged/dtx_services.py)
- [pymobiledevice3/services/dvt/testmanaged/xctest_types.py](pymobiledevice3/services/dvt/testmanaged/xctest_types.py)
- [pymobiledevice3/services/dvt/testmanaged/xcuitest.py](pymobiledevice3/services/dvt/testmanaged/xcuitest.py)
- [tests/services/test_xctest_types.py](tests/services/test_xctest_types.py)
- [tests/services/test_xcuitest.py](tests/services/test_xcuitest.py)
- [tests/test_lazy_imports.py](tests/test_lazy_imports.py)

</details>



## Purpose and Scope
This page details the implementation of the `testmanagerd` protocol within `pymobiledevice3`, focusing on the DTX-based communication between the host and iOS device during XCUITest execution. It covers service proxy classes in `pymobiledevice3/services/dvt/testmanaged/dtx_services.py`, payload serialization types in `pymobiledevice3/services/dvt/testmanaged/xctest_types.py`, and the lifecycle event dispatch mechanism. For high-level orchestration, see [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:1-8](); for test configuration and test plan execution, see [tests/services/test_xcuitest.py:1-14]().

Sources: [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:1-8](), [pymobiledevice3/services/dvt/testmanaged/dtx_services.py:1-12]()

## Protocol Overview
The `testmanagerd` protocol runs over DTX (Developer Tools Exchange) channels established via `DtxServiceProvider` subclasses. Communication relies on multi-channel multiplexing over a single secure connection (`com.apple.testmanagerd.lockdown.secure` or `com.apple.dt.testmanagerd.remote` for RSD) [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:61-62]().

Channels established during test execution:
1. **Control Channel**: Initializes control sessions and authorizes test runner PIDs via `XCTestManager_DaemonConnectionInterface` [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:66]() and `XCTestManager_IDEInterface` [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:65]().
2. **Main Channel**: Handles general session setup, capabilities negotiation, and receives runner lifecycle events.
3. **Driver Channel**: Uses a reverse proxy (`XCTestDriverInterface`) where the test runner connects back to the host to receive test execution commands [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:67](), [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:75-88]().
4. **Process Control Channel**: Launches the test runner process using DVT instruments (`ProcessControlService`) [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:90-91](), [pymobiledevice3/services/dvt/testmanaged/dtx_services.py:10]().

Sources: [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:54-91](), [pymobiledevice3/services/dvt/testmanaged/dtx_services.py:1-11]()

## DTX Service Classes and Proxies
Service classes define typed methods for incoming (`@dtx_on_invoke`) and outgoing (`@dtx_method`) invocations. These are registered via `_TestManagerProvider` [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:54-69]().

Title: "TestManagerDtxServiceMapping"
```mermaid
graph TB
    subgraph "HostSideProxies"
        IDE["XCTestManager_IDEInterface"]
        ProxyDaemon["ProxyIdeToDaemonService"]
        ProxyDriver["ProxyIdeToDriverService"]
    end
    
    subgraph "DeviceSideInterfaces"
        Daemon["XCTestManager_DaemonConnectionInterface"]
        Driver["XCTestDriverInterface"]
    end
    
    subgraph "Providers"
        TMProvider["_TestManagerProvider"]
        DvtProv["InstrumentsDvtProvider"]
        ProcCtrl["ProcessControlChannel"]
    end
    
    TMProvider --> IDE
    TMProvider --> Daemon
    TMProvider --> Driver
    ProxyDaemon --> Daemon
    ProxyDriver --> Driver
    DvtProv --> ProcCtrl
    
    IDE -. "receives callbacks" .-> Runner["TestRunnerProcess"]
    Driver -. "drives test plan" .-> Runner
    Daemon -. "manages session" .-> TestManagerD["testmanagerd"]
    ProcCtrl -. "launches" .-> Runner
```
Sources: [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:54-91](), [pymobiledevice3/services/dvt/testmanaged/dtx_services.py:1-11]()

### Proxy Implementation Details
- `ProxyIdeToDaemonService`: Inherits from `DtxProxyService` to proxy messages between `XCTestManager_IDEInterface` and `XCTestManager_DaemonConnectionInterface` [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:71-72]().
- `ProxyIdeToDriverService`: Manages the reverse proxy connection by awaiting `XCTestDriverInterface` from the remote test runner with a timeout [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:75-88]().

Sources: [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:71-88](), [pymobiledevice3/dtx_proxy_service.py:17-36]()

## Message Flow During Test Execution
The sequence of initialization, process launching, reverse proxy connection, and test plan execution follows a strict pipeline:

Title: "XCUITestProtocolMessageSequence"
```mermaid
sequenceDiagram
    participant Host as XCUITestService
    participant CP as ProxyIdeToDaemonService
    participant MP as ProxyIdeToDaemonService
    participant DP as ProxyIdeToDriverService
    participant PC as ProcessControlChannel
    participant TMD as testmanagerd
    participant Runner as TestRunnerProcess
    
    Note over Host,TMD: "1. Channel Setup & Session Init"
    Host->>CP: open control proxy
    Host->>MP: open main proxy
    Host->>PC: open process control channel
    
    Host->>CP: ctrl_daemon.init_ctrl_session(major_version)
    CP->>TMD: _IDE_initiateControlSessionWithCapabilities_
    
    Host->>MP: main_daemon.init_session(major_version, sid, config)
    MP->>TMD: _IDE_initiateSessionWithIdentifier_capabilities_
    
    Note over Host,Runner: "2. Process Launch & Authorization"
    Host->>PC: launch_suspended_process(...)
    PC-->>Host: pid
    Host->>CP: ctrl_daemon.authorize_test(major_version, pid)
    
    Note over Runner,Host: "3. Runner Reverse Connection"
    Runner->>MP: open reverse DTX channel (XCTestDriverInterface)
    Host->>DP: wait_for_proxied_service(XCTestDriverInterface)
    
    Note over Host,Runner: "4. Test Plan Execution"
    Host->>DP: driver_iface.start_executing_test_plan(XCODE_VERSION)
    Runner->>MP: _XCT_testCaseDidStart...
    Runner->>MP: _XCT_didFinishExecutingTestPlan
    MP->>Host: set test_done_event
```
Sources: [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:119-232](), [pymobiledevice3/services/dvt/testmanaged/dtx_services.py:241-256]()

## XCTest Payload Types and Serialization
Payloads exchanged over DTX channels rely on `NSKeyedArchive` serialization via `bpylist2.archiver` [pymobiledevice3/dtx/message.py:115](). These structures are defined in `xctest_types.py` [pymobiledevice3/services/dvt/testmanaged/xctest_types.py:1-19]() and explicitly registered via `register_xctest_classes()` to ensure correct deserialization under lazy import mechanisms [pymobiledevice3/services/dvt/testmanaged/dtx_services.py:28-36]().

| Proxy Class | Description | Implementation Source |
| :--- | :--- | :--- |
| `XCTestConfiguration` | Launch configuration dictionary sent to the test runner. | [pymobiledevice3/services/dvt/testmanaged/xctest_types.py:51-116]() |
| `XCTCapabilities` | Negotiated capability flags and feature sets. | [pymobiledevice3/services/dvt/testmanaged/xctest_types.py:33-49]() |
| `XCTTestIdentifier` | Structured representation of test class and method names. | [pymobiledevice3/services/dvt/testmanaged/xctest_types.py:125-183]() |

Auxiliary arguments (`MessageAux`) handle the encoding and decoding of these objects into primitive dictionaries for DTX transport [pymobiledevice3/dtx/message_aux.py:20-87]().

Sources: [pymobiledevice3/services/dvt/testmanaged/xctest_types.py:1-213](), [pymobiledevice3/services/dvt/testmanaged/dtx_services.py:28-36](), [pymobiledevice3/dtx/message_aux.py:20-87]()

## DTX Context and Lifecycle Event Signaling
Per-run context is injected into `DTXConnection.ctx` inside `XCUITestService.run()` [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:148-154](). This includes the `TestConfiguration`, `test_done_event` (`asyncio.Event`), and an optional `XCUITestListener` instance [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:151-154]().

Lifecycle callbacks are invoked as incoming DTX messages hit `XCTestManager_IDEInterface` handlers, triggering corresponding methods on `XCUITestListener` (e.g., `test_case_did_start`, `test_case_did_finish`, `did_finish_executing_test_plan`) [pymobiledevice3/services/dvt/testmanaged/dtx_services.py:56-165](). Once `_XCT_didFinishExecutingTestPlan` is received, the `test_done_event` is set to unblock the orchestrator [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:134](), [pymobiledevice3/services/dvt/testmanaged/dtx_services.py:248-256]().

Sources: [pymobiledevice3/services/dvt/testmanaged/xcuitest.py:134-155](), [pymobiledevice3/services/dvt/testmanaged/dtx_services.py:56-165]()

---

# Page: Test Configuration and Execution Flow

# Test Configuration and Execution Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/cli/developer/wda.py](pymobiledevice3/cli/developer/wda.py)
- [pymobiledevice3/services/wda.py](pymobiledevice3/services/wda.py)
- [pymobiledevice3/services/web_protocol/cdp_screencast.py](pymobiledevice3/services/web_protocol/cdp_screencast.py)
- [pymobiledevice3/services/web_protocol/inspector_session.py](pymobiledevice3/services/web_protocol/inspector_session.py)
- [tests/services/test_inspector_session.py](tests/services/test_inspector_session.py)
- [tests/services/test_xcuitest_filter.py](tests/services/test_xcuitest_filter.py)
- [tests/services/xcuitest.example.json](tests/services/xcuitest.example.json)

</details>



This page documents the creation of `TestConfig` objects and the complete test execution sequence for XCUITest runs. It covers configuration parameters, the conversion to `XCTestConfiguration`, launch argument generation, test filtering mechanisms, and the orchestrated sequence of service calls that execute a test plan, including integration with WebDriverAgent (WDA).

For the overall XCUITest service architecture and DTX communication channels, see [5.1](). For the testmanagerd protocol and lifecycle event handlers, see [5.2]().

---

## TestConfig Structure

The `TestConfig` dataclass encapsulates all parameters required to execute an XCUITest session. It is defined in `pymobiledevice3/services/dvt/testmanaged/xcuitest.py` and contains configuration for the runner application and optional target application (the App Under Test).

**Configuration Fields:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `runner_app_info` | `dict` | Yes | App metadata from InstallationProxy for the XCTest runner bundle |
| `runner_app_env` | `dict` | No | Environment variables passed to the test runner process |
| `runner_app_args` | `list` | No | Command-line arguments passed to the test runner process |
| `target_app_info` | `dict` | No | App metadata for the application under test (if different from runner) |
| `target_app_env` | `dict` | No | Environment variables passed to the target application |
| `target_app_args` | `list` | No | Command-line arguments passed to the target application |
| `tests_to_run` | `list` | No | Specific test identifiers to execute (default: all) |
| `tests_to_skip` | `list` | No | Test identifiers to skip during execution |

The `runner_app_info` dictionary must contain at minimum:
- `CFBundleIdentifier`: The runner bundle ID [pymobiledevice3/services/dvt/testmanaged/xcuitest.py]()
- `CFBundleExecutable`: Must end with `-Runner` suffix [pymobiledevice3/services/dvt/testmanaged/xcuitest.py]()
- `Path`: Absolute path to the app bundle on the device [pymobiledevice3/services/dvt/testmanaged/xcuitest.py]()
- `Container`: Path to the app's container directory [pymobiledevice3/services/dvt/testmanaged/xcuitest.py]()

Sources: [pymobiledevice3/services/dvt/testmanaged/xcuitest.py]()

---

## TestConfig Creation Process

### Factory Method: create_for()

The static factory method `TestConfig.create_for()` simplifies configuration creation by automatically querying app metadata from the device using the `InstallationProxyService`.

Title: "TestConfig Creation Flow"
```mermaid
graph TB
    Start[""TestConfig.create_for()""]
    
    OpenInstall[""InstallationProxyService()""]
    QueryApps[""InstallationProxyService.get_apps()""]
    CheckRunner{""runner_bundle_id found?""}
    CheckTarget{""target_bundle_id provided?""}
    ValidateTarget{""target found in apps?""}
    
    CreateConfig[""TestConfig(runner_app_info=...) ""]
    AddTarget[""TestConfig.target_app_info = ... ""]
    Return[""Return TestConfig instance""]
    
    ErrorRunner[""Raise AppNotInstalledError: runner not found""]
    ErrorTarget[""Raise AppNotInstalledError: target not found""]
    
    Start --> OpenInstall
    OpenInstall --> QueryApps
    QueryApps --> CheckRunner
    CheckRunner -->|No| ErrorRunner
    CheckRunner -->|Yes| CheckTarget
    CheckTarget -->|No| CreateConfig
    CheckTarget -->|Yes| ValidateTarget
    ValidateTarget -->|No| ErrorTarget
    ValidateTarget -->|Yes| AddTarget
    AddTarget --> CreateConfig
    CreateConfig --> Return
```
Sources: [pymobiledevice3/services/dvt/testmanaged/xcuitest.py]()

### Implementation Details

The factory method performs these steps:

1. **Query App Metadata** - Instantiates `InstallationProxyService` and calls `get_apps()` with the runner bundle ID (and optionally target bundle ID) [pymobiledevice3/services/dvt/testmanaged/xcuitest.py]().
2. **Validate Runner** - Ensures the runner app is installed, raising `AppNotInstalledError` if missing [pymobiledevice3/services/dvt/testmanaged/xcuitest.py]().
3. **Validate Target** - If a target bundle ID is provided, validates it exists [pymobiledevice3/services/dvt/testmanaged/xcuitest.py]().
4. **Construct TestConfig** - Creates a `TestConfig` instance with the retrieved metadata [pymobiledevice3/services/dvt/testmanaged/xcuitest.py]().

Sources: [pymobiledevice3/services/dvt/testmanaged/xcuitest.py]()

---

## XCTestConfiguration Generation

### Conversion to XCTestConfiguration

The `to_xctestconfiguration()` method converts a `TestConfig` into the `XCTestConfiguration` object expected by `testmanagerd`. This object is serialized via `NSKeyedArchive` (handled by `bpylist2`) [pymobiledevice3/services/dvt/testmanaged/xcuitest.py]().

Title: "XCTestConfiguration Generation Logic"
```mermaid
graph LR
    subgraph "InputSpace"
        TC[""TestConfig""]
        SessionID[""session_identifier: NSUUID""]
        SP[""LockdownServiceProvider""]
    end
    
    subgraph "CodeEntityProcessing"
        Extract[""TestConfig.to_xctestconfiguration()""]
        BuildBase[""XCTestConfiguration()""]
        CheckVer{""iOS >= 17?"}
        SetAuto17[""automationFrameworkPath = /System/Developer/...""]
        SetAuto16[""automationFrameworkPath = /Developer/...""]
        CheckTarget{""target_app_info provided?""}
        AddTarget[""Populate targetApplicationBundleID and paths""]
    end
    
    subgraph "OutputSpace"
        XCT[""XCTestConfiguration object""]
    end
    
    TC --> Extract
    SessionID --> BuildBase
    SP --> CheckVer
    Extract --> BuildBase
    BuildBase --> CheckVer
    CheckVer -->|Yes| SetAuto17
    CheckVer -->|No| SetAuto16
    SetAuto17 --> CheckTarget
    SetAuto16 --> CheckTarget
    CheckTarget -->|Yes| AddTarget
    CheckTarget -->|No| XCT
    AddTarget --> XCT
```
Sources: [pymobiledevice3/services/dvt/testmanaged/xcuitest.py]()

### Configuration Fields

The generated `XCTestConfiguration` contains:

- `testBundleURL`: `NSURL` pointing to `{runner_path}/PlugIns/{name}.xctest` [pymobiledevice3/services/dvt/testmanaged/xcuitest.py]().
- `sessionIdentifier`: Unique `NSUUID` for this test session [pymobiledevice3/services/dvt/testmanaged/xcuitest.py]().
- `automationFrameworkPath`: Framework path (version-dependent: `/System/Developer/...` for iOS 17+, else `/Developer/...`) [pymobiledevice3/services/dvt/testmanaged/xcuitest.py]().
- `IDECapabilities`: A set of enabled features like `XCTIssue capability` and `skipped test capability` [pymobiledevice3/services/dvt/testmanaged/xctest_types.py]().

Sources: [pymobiledevice3/services/dvt/testmanaged/xcuitest.py](), [pymobiledevice3/services/dvt/testmanaged/xctest_types.py]()

### Test Selection (iOS 17+)

On iOS 17+, filters for specific tests (`tests_to_run`) must be provided as `XCTTestIdentifierSet` containing `XCTTestIdentifier` objects [pymobiledevice3/services/dvt/testmanaged/xctest_types.py](). Plain strings are insufficient as the runner matches against archived `XCTTestIdentifier` structures [tests/services/test_xcuitest_filter.py](). 

`XCTTestIdentifier` objects include a components list (e.g., `["Class", "Method"]`) and an options integer (3 for class-level, 2 for leaf-level) [pymobiledevice3/services/dvt/testmanaged/xctest_types.py]().

Sources: [pymobiledevice3/services/dvt/testmanaged/xctest_types.py](), [tests/services/test_xcuitest_filter.py]()

---

## Complete Test Execution Flow

### Overview

The `XCUITestService.run()` method orchestrates the complete test execution sequence, coordinating DTX service providers such as `DvtProvider` (for process control) and TestManager channels [pymobiledevice3/services/dvt/testmanaged/xcuitest.py]().

Title: "XCUITest Execution Sequence"
```mermaid
sequenceDiagram
    participant CLI as ""CLI/Client""
    participant XCUITestService as ""XCUITestService.run()""
    participant DVT as ""DvtProvider""
    participant CtrlTM as ""Control _TestManagerProvider""
    participant MainTM as ""Main _TestManagerProvider""
    participant Runner as ""Test Runner Process""
    
    CLI->>XCUITestService: run(cfg, timeout, listener)
    
    Note over XCUITestService: 1. Prepare DTX Providers
    XCUITestService->>DVT: connect()
    XCUITestService->>CtrlTM: connect()
    XCUITestService->>MainTM: connect()
    
    Note over XCUITestService: 2. Inject Context
    XCUITestService->>CtrlTM: dtx.ctx[""xctest_config""] = xctest_config
    XCUITestService->>MainTM: dtx.ctx[""xctest_config""] = xctest_config
    
    Note over XCUITestService: 3. Open Service Channels
    XCUITestService->>CtrlTM: ProxyIdeToDaemonService
    XCUITestService->>MainTM: ProxyIdeToDaemonService
    XCUITestService->>DVT: ProcessControlChannel
    XCUITestService->>MainTM: ProxyIdeToDriverService
    
    Note over XCUITestService: 4. Initialize Sessions
    XCUITestService->>CtrlTM: init_ctrl_session(product_major_version)
    XCUITestService->>MainTM: init_session(version, session_id, xctest_config)
    
    Note over XCUITestService: 5. Launch Test Runner
    XCUITestService->>DVT: launch_suspended_process(bundle_id, env, args, options)
    DVT->>Runner: spawn process (suspended)
    
    Note over XCUITestService: 6. Authorize Test Process
    XCUITestService->>CtrlTM: authorize_test(version, pid)
    
    Note over Runner: 7. Runner Connects Back
    Runner->>MainTM: Open XCTestDriverInterface channel
    MainTM-->>XCUITestService: driver_iface acquired
    
    Note over XCUITestService: 8. Start Test Execution
    XCUITestService->>Runner: start_executing_test_plan(XCODE_VERSION)
    
    Note over Runner: 9. Test Plan Execution
    Runner->>MainTM: _XCT_didBeginExecutingTestPlan
    Runner->>MainTM: _XCT_didFinishExecutingTestPlan
    MainTM->>XCUITestService: test_done_event.set()
    
    XCUITestService-->>CLI: return (success)
```
Sources: [pymobiledevice3/services/dvt/testmanaged/xcuitest.py]()

### Execution Phases

1. **Context Injection**: Per-run context (including `xctest_config` and `xcuitest_listener`) is injected into both TestManager connections [pymobiledevice3/services/dvt/testmanaged/xcuitest.py]().
2. **Session Initialization**: Handshake with `testmanagerd` via `init_ctrl_session()` and `init_session()` [pymobiledevice3/services/dvt/testmanaged/xcuitest.py]().
3. **Test Runner Launch**: The test runner is launched in a suspended state using `ProcessControlChannel` [pymobiledevice3/services/dvt/testmanaged/xcuitest.py]().
4. **Authorization**: Authorizes the launched process via the control daemon [pymobiledevice3/services/dvt/testmanaged/xcuitest.py]().
5. **Driver Acquisition**: Waits for the runner to open the reverse `XCTestDriverInterface` channel via `ProxyIdeToDriverService` [pymobiledevice3/services/dvt/testmanaged/xcuitest.py]().
6. **Execution**: Signals the runner to begin via `start_executing_test_plan()` [pymobiledevice3/services/dvt/testmanaged/xcuitest.py]().

Sources: [pymobiledevice3/services/dvt/testmanaged/xcuitest.py]()

---

## Launch Arguments and Environment

The `_generate_launch_args()` function constructs the parameters for the test runner process, adjusting for iOS 17+ changes such as `XCTestManagerVariant = 'DDI'` [pymobiledevice3/services/dvt/testmanaged/xcuitest.py]().

Title: "Launch Parameter Generation"
```mermaid
graph TB
    Input[""Input: product_major_version, test_session_identifier, app_info, xctest_path, test_runner_env, test_runner_args""]
    
    ExtractPaths[""ExtractContainerPathAndExecutable(app_info)""]
    
    DeriveName[""Derive target_name from executable""]
    
    BuildEnv[""BuildEnvironmentVariablesDict()""]
    
    CheckV17{""iOS >= 17?"}
    AddV17[""ApplyiOS17DDIPathsAndVariant()""]
    
    MergeCustom[""MergeCustomEnvironmentVariables()""]
    
    BuildArgs[""BuildCommandLineArguments()""]
    
    Return[""Return (app_args, app_env, app_options)""]
    
    Input --> ExtractPaths
    ExtractPaths --> DeriveName
    DeriveName --> BuildEnv
    BuildEnv --> CheckV17
    CheckV17 -->|Yes| AddV17
    CheckV17 -->|No| MergeCustom
    AddV17 --> MergeCustom
    MergeCustom --> BuildArgs
    BuildArgs --> Return
```
Sources: [pymobiledevice3/services/dvt/testmanaged/xcuitest.py]()

---

## WDA Integration

The `wda` CLI and `WdaServiceClient` use `XCUITestService` to launch the `WebDriverAgentRunner` (WDA) on the device [pymobiledevice3/cli/developer/wda.py]().

### WDA Startup Sequence

1. **Wait for App**: `wait_for_xctest_app` creates a `TestConfig` for the WDA runner and invokes `XCUITestService.run()` in a background task [pymobiledevice3/cli/developer/wda.py]().
2. **Connectivity Check**: It polls the device connection to connect to the WDA port (default `8100`) until the server responds [pymobiledevice3/cli/developer/wda.py]().
3. **Command Dispatch**: Once reachable, commands like `tap`, `press`, or `launch` are sent via HTTP requests through `WdaServiceClient` [pymobiledevice3/cli/developer/wda.py]().

### WDA Client Architecture

The `WdaServiceClient` and `WdaClient` manage the lifecycle and interaction with WDA [pymobiledevice3/services/wda.py](). Commands are injected with dependencies like `WdaClientDep` and `WdaXcRunnerDep` [pymobiledevice3/cli/developer/wda.py]().

Title: "WDA Command Flow"
```mermaid
graph LR
    subgraph "CLISpace"
        CLI[""wda_launch() / wda_tap()""]
    end
    
    subgraph "CodeEntitySpace"
        WSVC[""WdaServiceClient""]
        WDC[""WdaClient._request_json()""]
        XTS[""XCUITestService.run()""]
    end
    
    subgraph "DeviceSpace"
        WDAR[""WebDriverAgentRunner Process""]
        AUT[""App Under Test""]
    end
    
    CLI --> XTS
    XTS -->|LaunchRunner| WDAR
    CLI --> WSVC
    WSVC --> WDC
    WDC -->|HTTP POST /session| WDAR
    WDAR -->|Accessibility/HID| AUT
```
Sources: [pymobiledevice3/cli/developer/wda.py](), [pymobiledevice3/services/wda.py](), [pymobiledevice3/services/dvt/testmanaged/xcuitest.py]()

---

# Page: Repository Test Suite and CI

# Repository Test Suite and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/python-app.yml](.github/workflows/python-app.yml)
- [misc/protocol/fetch_protocols.py](misc/protocol/fetch_protocols.py)
- [pymobiledevice3/cli/developer/dvt/core_profile_session.py](pymobiledevice3/cli/developer/dvt/core_profile_session.py)
- [pymobiledevice3/cli/developer/dvt/sysmon/__init__.py](pymobiledevice3/cli/developer/dvt/sysmon/__init__.py)
- [pymobiledevice3/py.typed](pymobiledevice3/py.typed)
- [pymobiledevice3/resources/webinspector/logo.png](pymobiledevice3/resources/webinspector/logo.png)
- [pymobiledevice3/services/dvt/instruments/dvt_provider.py](pymobiledevice3/services/dvt/instruments/dvt_provider.py)
- [pyproject.toml](pyproject.toml)
- [pytest.ini](pytest.ini)
- [tests/conftest.py](tests/conftest.py)
- [tests/services/__init__.py](tests/services/__init__.py)
- [tests/services/conftest.py](tests/services/conftest.py)
- [tests/services/instruments/__init__.py](tests/services/instruments/__init__.py)
- [tests/services/instruments/test_core_profile_session.py](tests/services/instruments/test_core_profile_session.py)
- [tests/services/instruments/test_dvt_provider.py](tests/services/instruments/test_dvt_provider.py)
- [tests/services/test_pcapd.py](tests/services/test_pcapd.py)
- [tests/services/test_springboard_services_relay.py](tests/services/test_springboard_services_relay.py)
- [tests/services/test_syslog_relay.py](tests/services/test_syslog_relay.py)
- [tests/services/test_web_protocol/golden/README.md](tests/services/test_web_protocol/golden/README.md)
- [tests/services/test_web_protocol/golden/chrome_remote_interface_stepping.jsonl](tests/services/test_web_protocol/golden/chrome_remote_interface_stepping.jsonl)
- [tests/services/test_web_protocol/golden/safari_page_stepping.jsonl](tests/services/test_web_protocol/golden/safari_page_stepping.jsonl)
- [tests/services/test_web_protocol/golden/webstorm_jscontext_stepping.jsonl](tests/services/test_web_protocol/golden/webstorm_jscontext_stepping.jsonl)
- [tests/services/test_web_protocol/golden_flow.py](tests/services/test_web_protocol/golden_flow.py)
- [tests/services/test_web_protocol/protocol/cdp_protocol.json](tests/services/test_web_protocol/protocol/cdp_protocol.json)
- [tests/services/test_web_protocol/protocol/node_protocol.json](tests/services/test_web_protocol/protocol/node_protocol.json)
- [tests/services/test_web_protocol/protocol/webkit_protocol.json](tests/services/test_web_protocol/protocol/webkit_protocol.json)
- [tests/services/test_web_protocol/protocol_inventory.py](tests/services/test_web_protocol/protocol_inventory.py)
- [tests/services/test_web_protocol/test_element.py](tests/services/test_web_protocol/test_element.py)
- [tests/services/test_web_protocol/test_protocol_conformance.py](tests/services/test_web_protocol/test_protocol_conformance.py)

</details>



## Purpose and Scope
This page details the testing architecture, test suite layout, configuration fixtures, markers, advanced test harnesses (lazy imports, protocol conformance, and golden flows), and continuous integration (CI) workflows for `pymobiledevice3`. It covers how `pytest` executes device-free and device-backed tests, how specialized test configurations (such as XCUITest settings) are dynamically generated, and how GitHub Actions enforce code quality, type safety via Pyright, and cross-platform compatibility across multiple Python versions and operating systems.

---

## 1. Test Suite Layout and pytest Configuration
The test suite is organized under the root `tests/` directory, mirroring the modular structure of the core codebase (e.g., `tests/services/`, `tests/cli/`). Pytest behavior is globally governed by `pytest.ini` at the repository root `[pytest:1-11]()`. 

Key configuration settings in `pytest.ini` include:
- `addopts = -p no:xonsh`: Disables the xonsh plugin during test collection to avoid shell interaction conflicts `[pytest:2-2]()`.
- `asyncio_mode = auto` and `asyncio_default_fixture_loop_scope = function`: Automatically treats async test functions as coroutines and scopes the event loop per test function `[pytest:3-4]()`.
- `filterwarnings = error`: Treats all warnings (including `ResourceWarning` `[pytest:5-7]()`) as test failures to maintain strict resource hygiene.

```mermaid
graph TD
    A["PytestRootConfiguration"] --> B["pytest.ini"]
    B --> C["AsyncioAutoMode"]
    B --> D["StrictWarningsFilter"]
    B --> E["MarkerRegistration"]
    E --> F["device_marker"]
    E --> G["cli_marker"]
```
Sources: `pytest.ini`

---

## 2. Test Markers and Device vs. Non-Device Separation
Tests are segregated based on whether they require physical hardware interaction:
- **Non-Device Tests (`-m "not device"`)**: These tests run entirely in CI without attached iOS hardware, validating pure logic, serialization, mocking, and CLI argument parsing.
- **Device Tests (`-m device`)**: Automatically or explicitly marked tests that require a connected physical iOS device via USB or network. 

The test collection mechanism automatically marks any test whose fixture closure reaches a physical device by inspecting `DEVICE_FIXTURES` (`lockdown`, `service_provider`, `dvt`, `xcuitest_service`) inside `tests/conftest.py` `[tests/conftest.py:47-61]()`:

```mermaid
graph TD
    H["pytest_collection_modifyitems"] --> I{FixtureNamesIntersectDeviceFixtures?}
    I -->|Yes| J["AddItemMarkerDevice"]
    I -->|No| K["LeaveUnmarkedDeviceFree"]
    J --> L["RunOnlyWithDevice"]
    K --> M["RunInCIWithoutHardware"]
```
Sources: `tests/conftest.py`

When running service-level integration tests, the `service_provider` fixture in `tests/conftest.py` handles transport selection (`--rsd`, `--tunnel`, or fallback to `PreferredRsdTunnel` / `UsbmuxLockdownClient`) `[tests/conftest.py:121-167]()` and gracefully skips tests if an RSD-requiring service is called without an available tunnel (`_skip_unless_tunneled`) `[tests/conftest.py:63-96]()`.

Sources: `tests/conftest.py`, `pytest.ini`

---

## 3. Advanced Test Harnesses: Lazy Imports, Protocol Conformance, and Golden Flows
Beyond standard unit tests, the test suite includes specialized validation harnesses for performance and protocol adherence.

### Lazy Import Verification
To exercise PEP 810 lazy-import pathways enabled on Python 3.15+, `tests/conftest.py` imports `pymobiledevice3._lazy_imports` as its very first statement (`# noqa: F401`), ensuring all test runs validate the lazy loading mechanics shipped in the CLI `[tests/conftest.py:8-10]()`.

### Protocol Conformance Harness
The WebInspector CDP bridge translates between Chrome's DevTools Protocol and WebKit's inspector protocol. `tests/services/test_web_protocol/test_protocol_conformance.py` paired with `protocol_inventory.py` uses Python's `ast` module to inspect bridge source files (`cdp_target.py`, `cdp_browser.py`, `cdp_server.py`) and verify that every handled CDP method, translated WebKit event, device-bound command, and emitted client event strictly conforms to vendored upstream protocol definitions (`tests/services/test_web_protocol/protocol/`) `[tests/services/test_web_protocol/protocol_inventory.py:1-160]()`.

### Golden-Flow Regression Harness
`tests/services/test_web_protocol/golden_flow.py` replays recorded JSON-lines traces (`*.jsonl` under `tests/services/test_web_protocol/golden/`) of real IDE sessions (WebStorm, VS Code) interacting with the CDP bridge (`replay_flat_session` / `replay_page_session`) to catch regressions in editor-visible behavior without requiring physical hardware `[tests/services/test_web_protocol/golden_flow.py:1-159]()`.

```mermaid
graph TD
    N["golden/*.jsonl"] --> O["golden_flow.replay_flat_session"]
    O --> P["CdpTarget"]
    P --> Q["AssertEditorVisibleOutput"]
    R["protocol_inventory.collect"] --> S["test_protocol_conformance.py"]
    S --> T["ValidateAgainstVendoredSpecs"]
```
Sources: `tests/services/test_web_protocol/golden_flow.py`, `tests/services/test_web_protocol/protocol_inventory.py`

---

## 4. Continuous Integration and Automated Workflows
The repository utilizes GitHub Actions defined in `.github/workflows/python-app.yml` `[.github/workflows/python-app.yml:1-84]()` and `.github/workflows/codeql.yml` `[.github/workflows/codeql.yml:1-80]()` to run tests, linting, and static analysis.

### The Test Job Matrix
The `test` workflow job runs on a matrix spanning multiple operating systems (`ubuntu-latest`, `macos-latest`, `windows-latest`) and Python versions (`3.9` through prerelease `3.15`) `[.github/workflows/python-app.yml:32-36]()`. 

To ensure hermetic environment provisioning, it uses `astral-sh/setup-uv` `[.github/workflows/python-app.yml:42-46]()` with `UV_PYTHON_PREFERENCE: only-managed` `[.github/workflows/python-app.yml:28-29]()` to prevent runner-specific library linking bugs.

```mermaid
graph TD
    U["GitHubActionsTrigger"] --> V["Job: test"]
    V --> W["MatrixOS: Ubuntu, MacOS, Windows"]
    V --> X["MatrixPython: 3.9 to 3.15"]
    V --> Y["InstallUvAndPython"]
    Y --> Z["RunPreCommitHooks"]
    Z --> AA["RunDeviceFreePytest"]
    AA --> AB["ExecuteCliSmokeTest"]
```
Sources: `.github/workflows/python-app.yml`

---

## 5. Static Analysis, Type Checking, and Linting
Static validation is enforced via dedicated jobs and pre-commit hooks:
- **Pyright**: Configured in `pyproject.toml` under `[tool.pyright]` `[pyproject.toml:163-171]()`, checking `pymobiledevice3` and `tests` with strict rules such as `reportUnnecessaryComparison = "error"` `[pyproject.toml:168-171]()`. It runs in a dedicated CI job (`pyright`) on Python 3.14 `[.github/workflows/python-app.yml:63-84]()`.
- **Pre-commit Hooks**: Enforces formatting, linting (Ruff), and syntax correctness across all files via `uvx pre-commit run --all-files` `[.github/workflows/python-app.yml:49-53]()`.
- **CodeQL Security Analysis**: Automatically scans Python code patterns on pull requests and weekly schedules `[.github/workflows/codeql.yml:14-41]()`.

```mermaid
graph TD
    AC["PullRequestEvent"] --> AD["Workflow: Python application"]
    AD --> AE["Job: pyright"]
    AE --> AF["Setup Python 3.14"]
    AF --> AG["Install Dependencies with uv"]
    AG --> AH["Run pyright Static Type Check"]
    AC --> AI["Workflow: CodeQL"]
    AI --> AJ["Analyze Python AST for Vulnerabilities"]
```
Sources: `.github/workflows/python-app.yml`, `.github/workflows/codeql.yml`, `pyproject.toml`

---

# Page: System Services and Diagnostics

# System Services and Diagnostics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/cli/pcap.py](pymobiledevice3/cli/pcap.py)
- [pymobiledevice3/cli/profile.py](pymobiledevice3/cli/profile.py)
- [pymobiledevice3/cli/springboard.py](pymobiledevice3/cli/springboard.py)
- [pymobiledevice3/cli/syslog.py](pymobiledevice3/cli/syslog.py)
- [pymobiledevice3/services/diagnostics.py](pymobiledevice3/services/diagnostics.py)
- [pymobiledevice3/services/mobile_config.py](pymobiledevice3/services/mobile_config.py)
- [pymobiledevice3/services/os_trace.py](pymobiledevice3/services/os_trace.py)
- [pymobiledevice3/services/pcapd.py](pymobiledevice3/services/pcapd.py)
- [pymobiledevice3/services/screenshot.py](pymobiledevice3/services/screenshot.py)
- [pymobiledevice3/services/springboard.py](pymobiledevice3/services/springboard.py)
- [tests/cli/test_syslog.py](tests/cli/test_syslog.py)

</details>



This page provides a high-level overview of diagnostic and monitoring services for system logs, processes, and network traffic within `pymobiledevice3`. These services enable real-time system introspection and debugging of iOS devices by wrapping Apple's internal diagnostic daemons.

For developer instrumentation services (such as DVT and process control via instruments), see [Developer Tools and Instrumentation](#4). For file system access and crash report retrieval, see [File System, Apps and Data Access](#7).

---

## Architecture Overview

System services follow a consistent structural pattern: a Python class inheriting from `LockdownService` wraps a named Apple daemon on the device, and a corresponding CLI module exposes the functionality via Typer commands.

**Service Architecture**

```mermaid
graph TD
    subgraph "CLI Layer (Natural Language Space)"
        CLI_Syslog["cli/syslog.py"]
        CLI_Proc["cli/processes.py"]
        CLI_Pcap["cli/pcap.py"]
        CLI_Profile["cli/profile.py"]
        CLI_SB["cli/springboard.py"]
    end

    subgraph "Service Layer (Code Entity Space)"
        OsTrace["OsTraceService\n(com.apple.os_trace_relay)"]
        Pcapd["PcapdService\n(com.apple.pcapd)"]
        MobileConfig["MobileConfigService\n(com.apple.mobile.MCInstall)"]
        Diagnostics["DiagnosticsService\n(com.apple.mobile.diagnostics_relay)"]
        SBService["SpringBoardServicesService\n(com.apple.springboardservices)"]
    end

    subgraph "Core Protocol Space"
        LP["LockdownServiceProvider"]
        LS["LockdownService"]
    end

    CLI_Syslog --> OsTrace
    CLI_Pcap --> Pcapd
    CLI_Profile --> MobileConfig
    CLI_Proc --> Diagnostics
    CLI_SB --> SBService

    OsTrace --"inherits"--> LS
    Pcapd --"inherits"--> LS
    MobileConfig --"inherits"--> LS
    Diagnostics --"inherits"--> LS
    SBService --"inherits"--> LS

    LS --"uses"--> LP
```

Sources: [pymobiledevice3/services/os_trace.py:14-16](), [pymobiledevice3/services/mobile_config.py:15-18](), [pymobiledevice3/services/diagnostics.py:4-7](), [pymobiledevice3/services/springboard.py:4-8](), [pymobiledevice3/cli/syslog.py:35-39](), [pymobiledevice3/cli/pcap.py:10-17](), [pymobiledevice3/cli/profile.py:18-22](), [pymobiledevice3/cli/springboard.py:16-20]()

---

## Service Summary

| Service Class | Daemon Name | RSD Name (iOS 17+) | Primary Purpose |
|---|---|---|---|
| `OsTraceService` | `com.apple.os_trace_relay` | `com.apple.os_trace_relay.shim.remote` | Syslog streaming, process listing, log archive collection [pymobiledevice3/services/os_trace.py:14-16]() |
| `PcapdService` | `com.apple.pcapd` | `com.apple.pcapd.shim.remote` | Network packet capture (RVI) [pymobiledevice3/cli/pcap.py:73-74]() |
| `MobileConfigService` | `com.apple.mobile.MCInstall` | `com.apple.mobile.MCInstall.shim.remote` | Profile management, supervision, and device erasure [pymobiledevice3/services/mobile_config.py:44-51]() |
| `DiagnosticsService` | `com.apple.mobile.diagnostics_relay` | N/A | Hardware info, MobileGestalt, and power management [pymobiledevice3/services/diagnostics.py:4-7]() |
| `SpringBoardServicesService`| `com.apple.springboardservices` | `com.apple.springboardservices.shim.remote` | UI state, wallpaper, and icon management [pymobiledevice3/services/springboard.py:27-34]() |
| `ScreenshotService` | `com.apple.mobile.screenshotr` | N/A | Device screen capture via DeviceLink [pymobiledevice3/services/screenshot.py:8-19]() |

Both `OsTraceService` and `PcapdService` support iOS 17+ remote connections by selecting between a standard lockdown service name and an RSD shim service name [pymobiledevice3/services/os_trace.py:14-16]().

Sources: [pymobiledevice3/services/os_trace.py:14-16](), [pymobiledevice3/services/mobile_config.py:44-51](), [pymobiledevice3/services/diagnostics.py:4-7](), [pymobiledevice3/services/springboard.py:27-34](), [pymobiledevice3/services/screenshot.py:8-19](), [pymobiledevice3/cli/pcap.py:73-74]()

---

## 6.1. Syslog and OS Trace Services

`OsTraceService` provides system log streaming and process enumeration by connecting to `com.apple.os_trace_relay` [pymobiledevice3/services/os_trace.py:14-16](). The service yields structured `SyslogEntry` objects [pymobiledevice3/services/os_trace.py:98-125]() parsed from binary data using `parse_syslog_entry` [pymobiledevice3/services/os_trace.py:128-213]().

The CLI implementation in `pymobiledevice3/cli/syslog.py` [pymobiledevice3/cli/syslog.py:35-39]() supports filtering by process name, log level, subsystem/category glob patterns, and regex matching. It also provides a legacy syslog service for older firmware versions [pymobiledevice3/cli/syslog.py:71-78]().

For details, see [Syslog and OS Trace Services](#6.1).

Sources: [pymobiledevice3/services/os_trace.py:98-213](), [pymobiledevice3/cli/syslog.py:35-78]()

---

## 6.2. Log Collection and Archives

Beyond live streaming, `OsTraceService` allows for historical log retrieval and archive collection [pymobiledevice3/services/os_trace.py:1-205](). It can request the device to package diagnostics data into an archive stream which is then saved as a `.logarchive` bundle compatible with Console.app.

For details, see [Log Collection and Archives](#6.2).

Sources: [pymobiledevice3/services/os_trace.py:1-205]()

---

## 6.3. Network Packet Capture (PCAP)

`PcapdService` handles network packet sniffing via the Remote Virtual Interface (RVI) daemon (`com.apple.pcapd`) [pymobiledevice3/cli/pcap.py:73-74](). Captured packets are wrapped with metadata such as PIDs, process names, and network interfaces, and can be exported directly to PCAPNG format [pymobiledevice3/cli/pcap.py:46-87]().

For details, see [Network Packet Capture (PCAP)](#6.3).

Sources: [pymobiledevice3/cli/pcap.py:46-87]()

---

## 6.4. Process Monitoring and Device Diagnostics

Process listing commands leverage `OsTraceService` [pymobiledevice3/services/os_trace.py:14-16](). Hardware and device information, such as MobileGestalt keys and power assertions, are queried via `DiagnosticsService` [pymobiledevice3/services/diagnostics.py:4-7](). UI state, icon layouts, and orientations are managed through `SpringBoardServicesService` [pymobiledevice3/services/springboard.py:19-35]() and its corresponding CLI commands [pymobiledevice3/cli/springboard.py:16-20]().

For details, see [Process Monitoring and Device Diagnostics](#6.4).

Sources: [pymobiledevice3/services/os_trace.py:14-16](), [pymobiledevice3/services/diagnostics.py:4-7](), [pymobiledevice3/services/springboard.py:19-35](), [pymobiledevice3/cli/springboard.py:16-20]()

---

# Page: Syslog and OS Trace Services

# Syslog and OS Trace Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/cli/pcap.py](pymobiledevice3/cli/pcap.py)
- [pymobiledevice3/cli/syslog.py](pymobiledevice3/cli/syslog.py)
- [pymobiledevice3/services/os_trace.py](pymobiledevice3/services/os_trace.py)
- [pymobiledevice3/services/pcapd.py](pymobiledevice3/services/pcapd.py)
- [pymobiledevice3/services/syslog.py](pymobiledevice3/services/syslog.py)
- [tests/cli/test_syslog.py](tests/cli/test_syslog.py)

</details>



## Purpose and Scope

This document details the syslog and system logging infrastructure provided by `OsTraceService` [pymobiledevice3/services/os_trace.py:26]() and the legacy `SyslogService` [pymobiledevice3/services/syslog.py:15](). These classes enable streaming live structured binary log records from iOS devices, collecting historical log archives, filtering records using glob patterns and regular expressions, and streaming raw text via the legacy syslog relay.

Sources: [pymobiledevice3/services/os_trace.py:1-406](), [pymobiledevice3/services/syslog.py:1-66](), [pymobiledevice3/cli/syslog.py:1-194]()

---

## Service Architecture

The syslog subsystem provides two complementary client implementations: `OsTraceService` [pymobiledevice3/services/os_trace.py:26]() for modern binary os_log activity streams, and `SyslogService` [pymobiledevice3/services/syslog.py:15]() for legacy raw text streaming over `com.apple.syslog_relay`.

### Title: Service Relationships and Protocol Mapping
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        ModernLogging[""Modern Binary OS Trace Streaming""]
        LegacyLogging[""Legacy Raw Text Syslog Relay""]
    end

    subgraph "CodeEntitySpace"
        OsTraceService[""OsTraceService (pymobiledevice3.services.os_trace)""]
        SyslogService[""SyslogService (pymobiledevice3.services.syslog)""]
        LockdownService[""LockdownService (pymobiledevice3.services.lockdown_service)""]
        
        com_apple_os_trace_relay[""com.apple.os_trace_relay""]
        com_apple_os_trace_relay_shim_remote[""com.apple.os_trace_relay.shim.remote""]
        com_apple_syslog_relay[""com.apple.syslog_relay""]
    end
    
    ModernLogging --> OsTraceService
    LegacyLogging --> SyslogService
    
    OsTraceService --> LockdownService
    SyslogService --> LockdownService
    
    OsTraceService -->|"uses"| com_apple_os_trace_relay
    OsTraceService -->|"RSD shim uses"| com_apple_os_trace_relay_shim_remote
    SyslogService -->|"uses"| com_apple_syslog_relay
```
Sources: [pymobiledevice3/services/os_trace.py:228-245](), [pymobiledevice3/services/syslog.py:15-31]()

---

## Syslog Entry Structure and Binary Parsing

The `OsTraceService` receives binary buffers representing system log records. Each record is parsed by `parse_syslog_entry` [pymobiledevice3/services/os_trace.py:128]() into a strongly-typed `SyslogEntry` [pymobiledevice3/services/os_trace.py:99]() dataclass.

### Title: Log Record Data Model Architecture
```mermaid
classDiagram
    class SyslogEntry {
        +int pid
        +datetime timestamp
        +SyslogLogLevel level
        +str image_name
        +int image_offset
        +str filename
        +str message
        +Optional~SyslogLabel~ label
        +Optional~int~ procid
        +Optional~int~ thread_id
        +Optional~UUID~ image_uuid
        +Optional~UUID~ process_image_uuid
        +Optional~int~ mach_timestamp
    }
    
    class SyslogLogLevel {
        <<enumeration>>
        NOTICE = 0x00
        INFO = 0x01
        DEBUG = 0x02
        USER_ACTION = 0x03
        ERROR = 0x10
        FAULT = 0x11
    }
    
    class SyslogLabel {
        +str category
        +str subsystem
    }
    
    SyslogEntry --> SyslogLogLevel
    SyslogEntry --> SyslogLabel
```
Sources: [pymobiledevice3/services/os_trace.py:77-126]()

### Syslog Entry Fields

| Field | Type | Description |
|-------|------|-------------|
| `pid` | `int` | Process identifier that generated the log entry [pymobiledevice3/services/os_trace.py:108]() |
| `timestamp` | `datetime` | Log entry timestamp with microsecond precision [pymobiledevice3/services/os_trace.py:109]() |
| `level` | `SyslogLogLevel` | Severity level of the entry [pymobiledevice3/services/os_trace.py:110]() |
| `image_name` | `str` | Binary image (executable/library) name [pymobiledevice3/services/os_trace.py:111]() |
| `image_offset` | `int` | Offset within the binary image [pymobiledevice3/services/os_trace.py:112]() |
| `filename` | `str` | Full executable filename [pymobiledevice3/services/os_trace.py:113]() |
| `message` | `str` | Decoded log message text [pymobiledevice3/services/os_trace.py:114]() |
| `label` | `Optional[SyslogLabel]` | Subsystem and category pair [pymobiledevice3/services/os_trace.py:115]() |
| `procid` | `Optional[int]` | Unique process ID in the activity stream [pymobiledevice3/services/os_trace.py:117]() |
| `thread_id` | `Optional[int]` | Emitting thread ID [pymobiledevice3/services/os_trace.py:119]() |
| `image_uuid` | `Optional[uuid.UUID]` | Sender image UUID [pymobiledevice3/services/os_trace.py:121]() |
| `process_image_uuid` | `Optional[uuid.UUID]` | Main process image UUID [pymobiledevice3/services/os_trace.py:123]() |
| `mach_timestamp` | `Optional[int]` | High-resolution mach monotonic ticks [pymobiledevice3/services/os_trace.py:125]() |

Sources: [pymobiledevice3/services/os_trace.py:77-126]()

### Title: Binary Stream Parsing Bridge to Code Entities
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        RawBinaryBuffer[""Raw Binary Stream Record Bytes""]
        ParsedSyslogObject[""Structured Python SyslogEntry Object""]
    end

    subgraph "CodeEntitySpace"
        parse_syslog_entry[""parse_syslog_entry(data: bytes) -> SyslogEntry (pymobiledevice3.services.os_trace)""]
        struct_unpack[""struct.unpack / struct.iter_unpack""]
        uuid_parse[""uuid.UUID(bytes=...)""]
    end

    RawBinaryBuffer --> parse_syslog_entry
    parse_syslog_entry --> struct_unpack
    parse_syslog_entry --> uuid_parse
    struct_unpack --> ParsedSyslogObject
    uuid_parse --> ParsedSyslogObject
```
Sources: [pymobiledevice3/services/os_trace.py:128-226]()

---

## Live Syslog Streaming (`OsTraceService.syslog`)

The `syslog()` method on `OsTraceService` [pymobiledevice3/services/os_trace.py:347]() establishes an activity stream with the device and yields `SyslogEntry` instances asynchronously.

### Title: Live Log Streaming Sequence
```mermaid
sequenceDiagram
    participant Client as "CLI / Caller"
    participant OsTraceService as "OsTraceService.syslog()"
    participant Device as "com.apple.os_trace_relay"
    
    Client->>OsTraceService: call syslog(pid=-1, stream_flags=...)
    OsTraceService->>Device: send_plist({"Request": "StartActivity", ...})
    Device->>OsTraceService: response plist (RequestSuccessful)
    
    loop Stream Records
        Device->>OsTraceService: magic byte 0x02 + length + binary record payload
        OsTraceService->>OsTraceService: parse_syslog_entry(data)
        OsTraceService->>Client: yield SyslogEntry
    end
```
Sources: [pymobiledevice3/services/os_trace.py:347-372]()

---

## Log Archive Collection (`OsTraceService.create_archive`)

Historical logs can be retrieved as `.logarchive` bundles using `create_archive()` [pymobiledevice3/services/os_trace.py:257]().

1. **Request Dispatch**: Sends the `CreateArchive` request dictionary containing optional limits (`size_limit`, `age_limit`, `start_time`) [pymobiledevice3/services/os_trace.py:264-275]().
2. **Acknowledgement**: Reads status acknowledgement from the service stream [pymobiledevice3/services/os_trace.py:279-281]().
3. **Data Blocks**: Consumes chunks prefixed with magic byte `0x03` and writes them into a temporary tar archive or destination path [pymobiledevice3/services/os_trace.py:285-289]().

Sources: [pymobiledevice3/services/os_trace.py:257-286]()

---

## Legacy Syslog Relay Service (`SyslogService`)

For older devices or environments requiring plain text relay, `SyslogService` [pymobiledevice3/services/syslog.py:15]() connects to `com.apple.syslog_relay` (or `com.apple.syslog_relay.shim.remote` under RSD) [pymobiledevice3/services/syslog.py:23-30]().

The `watch()` generator reads socket chunks, splits on `SYSLOG_LINE_SPLITTER` (`b"\n\x00"`), buffers incomplete segments, and decodes complete lines [pymobiledevice3/services/syslog.py:32-66]().

Sources: [pymobiledevice3/services/syslog.py:15-66]()

---

## CLI Commands and Filtering (`pymobiledevice3/cli/syslog.py`)

The `syslog` Typer application [pymobiledevice3/cli/syslog.py:35]() provides rich filtering, regex matching, glob-based subsystem/category filtering, and output formatting.

### Core Filtering Functions
- `_should_skip_line()`: Evaluates negative match constraints (`invert_match` and case-insensitive equivalents) [pymobiledevice3/cli/syslog.py:135-142]().
- `_should_keep_line()`: Validates positive match strings, case-insensitive tokens, and compiled regular expressions (`match_regex`) [pymobiledevice3/cli/syslog.py:166-181]().
- `_should_keep_label()`: Evaluates subsystem and category glob patterns against `SyslogLabel` metadata [pymobiledevice3/cli/syslog.py:149-163]().

Sources: [pymobiledevice3/cli/syslog.py:135-181]()

---

## Log Formatting and Display

`format_line()` [pymobiledevice3/cli/syslog.py:80]() and `format_json_line()` [pymobiledevice3/cli/syslog.py:47]() format log entries for console output or JSON serialization.

### Color Coding Mapping
- **Timestamp**: Green [pymobiledevice3/cli/syslog.py:104]()
- **Process Name / Image Name**: Magenta [pymobiledevice3/cli/syslog.py:105-107]()
- **Image Offset**: Blue [pymobiledevice3/cli/syslog.py:109]()
- **PID**: Cyan [pymobiledevice3/cli/syslog.py:110]()
- **DEBUG Level**: Green [pymobiledevice3/cli/syslog.py:84]()
- **ERROR / FAULT Level**: Red [pymobiledevice3/cli/syslog.py:85-86]()
- **NOTICE / INFO / USER_ACTION**: White [pymobiledevice3/cli/syslog.py:82-87]()

Sources: [pymobiledevice3/cli/syslog.py:47-132]()

---

# Page: Log Collection and Archives

# Log Collection and Archives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/cli/pcap.py](pymobiledevice3/cli/pcap.py)
- [pymobiledevice3/cli/syslog.py](pymobiledevice3/cli/syslog.py)
- [pymobiledevice3/services/dtfetchsymbols.py](pymobiledevice3/services/dtfetchsymbols.py)
- [pymobiledevice3/services/os_trace.py](pymobiledevice3/services/os_trace.py)
- [pymobiledevice3/services/pcapd.py](pymobiledevice3/services/pcapd.py)
- [tests/cli/test_syslog.py](tests/cli/test_syslog.py)
- [tests/services/instruments/test_fetch_symbols.py](tests/services/instruments/test_fetch_symbols.py)
- [tests/services/test_crash_reports.py](tests/services/test_crash_reports.py)

</details>



## Overview and Scope

This page documents the log archive collection functionality in `pymobiledevice3`, which allows capturing historical system logs from iOS devices and saving them in the `.logarchive` format. This format can be viewed on macOS using the Console app or the `log show` command-line utility.

Log archives provide a snapshot of system logs from an iOS device, packaged as a `.logarchive` directory that can be analyzed offline. Unlike live log streaming via `OsTraceService`, archive collection retrieves historical logs from the device's persistent storage [pymobiledevice3/services/os_trace.py:1-205]().

Sources: [pymobiledevice3/services/os_trace.py:1-205]()

---

## Log Archive Format and Transmission Protocol

A `.logarchive` is a directory structure containing binary log data, metadata, and index files. The archive is created on the device and transferred as a PAX-format tar stream, which is then extracted locally [pymobiledevice3/services/os_trace.py:1-205]().

The archive collection follows a specific byte-oriented protocol over the `com.apple.os_trace_relay` service:

Title: "OsTraceServiceArchiveProtocol"
```mermaid
sequenceDiagram
    participant Client as "OsTraceService"
    participant Device as "iOSDevice"
    
    Note over Client, Device: "Service Connection Established"
    Client->>Device: "send_plist({'Request': 'CreateArchive', ...})"
    Device->>Client: "0x01 byte (acknowledgment)"
    Device->>Client: "Prefixed plist {'Status': 'RequestSuccessful'}"
    
    loop "DataChunkTransfer"
        Device->>Client: "0x03 byte (chunk marker)"
        Device->>Client: "Length-prefixed data chunk"
    end
    
    Device->>Client: "Connection termination"
```

Sources: [pymobiledevice3/services/os_trace.py:1-205]()

---

## Service Implementation

### OsTraceService Class

The `OsTraceService` class [pymobiledevice3/services/os_trace.py:1-205]() manages the `com.apple.os_trace_relay` service (or its RSD counterpart `com.apple.os_trace_relay.shim.remote`).

- **Archive Collection Methods**:
  - `collect()`: Manages temporary storage, streams the archive into a temporary `.tar` file via `create_archive()`, and extracts it into the final `.logarchive` destination [pymobiledevice3/services/os_trace.py:1-205]().
  - `create_archive()`: Low-level communication method handling request parameters (`SizeLimit`, `AgeLimit`, `StartTime`) and parsing incoming chunks prefixed with magic byte `0x03` [pymobiledevice3/services/os_trace.py:1-205]().

Title: "LogCollectionCodeEntityMapping"
```mermaid
graph TB
    subgraph "CLI_Layer"
        CliSyslog["pymobiledevice3/cli/syslog.py"]
    end
    
    subgraph "Service_Layer"
        OsTrace["OsTraceService in pymobiledevice3/services/os_trace.py"]
    end
    
    subgraph "Methods"
        Collect["OsTraceService.collect()"]
        CreateArchive["OsTraceService.create_archive()"]
        Syslog["OsTraceService.syslog()"]
    end
    
    CliSyslog --> Collect
    CliSyslog --> Syslog
    Collect --> OsTrace
    OsTrace --> CreateArchive
```

Sources: [pymobiledevice3/services/os_trace.py:1-205](), [pymobiledevice3/cli/syslog.py:1-194]()

---

## Integration with Crash Report Watching

PyMobileDevice3 utilizes `OsTraceService` and crash reporting managers (`CrashReportsManager`) to monitor the creation of new crash reports and correlate them with system logs.

Title: "CrashWatchAndLogCollectionArchitecture"
```mermaid
graph TB
    subgraph "CLI_Layer"
        CrashCli["pymobiledevice3/cli/crash.py"]
    end
    
    subgraph "Service_Layer"
        OsTraceService["OsTraceService in pymobiledevice3/services/os_trace.py"]
        CrashReportsManager["CrashReportsManager in pymobiledevice3/services/crash_reports.py"]
        AfcService["AfcService in pymobiledevice3/services/afc.py"]
    end
    
    CrashCli --> OsTraceService
    CrashCli --> CrashReportsManager
    CrashReportsManager --> AfcService
```

Sources: [pymobiledevice3/services/os_trace.py:1-205](), [tests/services/test_crash_reports.py:1-166]()

---

# Page: Network Packet Capture (PCAP)

# Network Packet Capture (PCAP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [docs/_hooks/inject_external.py](docs/_hooks/inject_external.py)
- [docs/api/apps-files.md](docs/api/apps-files.md)
- [docs/api/backup-symbols.md](docs/api/backup-symbols.md)
- [docs/api/capture.md](docs/api/capture.md)
- [docs/api/connection.md](docs/api/connection.md)
- [docs/api/index.md](docs/api/index.md)
- [docs/api/services.md](docs/api/services.md)
- [misc/remotexpc_sniffer.py](misc/remotexpc_sniffer.py)
- [pymobiledevice3/cli/btlogger.py](pymobiledevice3/cli/btlogger.py)
- [pymobiledevice3/cli/pcap.py](pymobiledevice3/cli/pcap.py)
- [pymobiledevice3/cli/syslog.py](pymobiledevice3/cli/syslog.py)
- [pymobiledevice3/resources/__init__.py](pymobiledevice3/resources/__init__.py)
- [pymobiledevice3/resources/dsc_uuid_map.json](pymobiledevice3/resources/dsc_uuid_map.json)
- [pymobiledevice3/resources/dsc_uuid_map.py](pymobiledevice3/resources/dsc_uuid_map.py)
- [pymobiledevice3/resources/firmware_notifications.py](pymobiledevice3/resources/firmware_notifications.py)
- [pymobiledevice3/resources/notifications.txt](pymobiledevice3/resources/notifications.txt)
- [pymobiledevice3/services/bt_packet_logger.py](pymobiledevice3/services/bt_packet_logger.py)
- [pymobiledevice3/services/os_trace.py](pymobiledevice3/services/os_trace.py)
- [pymobiledevice3/services/pcapd.py](pymobiledevice3/services/pcapd.py)
- [tests/cli/test_syslog.py](tests/cli/test_syslog.py)
- [tests/services/test_bt_packet_logger.py](tests/services/test_bt_packet_logger.py)

</details>



This page details the `PcapdService` class, PCAPNG output generation, the `pcap` CLI command, the Bluetooth packet logger (`BtPacketLoggerService` and `btlogger` CLI), and specialized network sniffing tools in the `misc/` directory. These components together enable real-time network and Bluetooth packet capture from an iOS device over USB or remote tunnels, serialized into formats compatible with Wireshark and Apple's PacketLogger.

---

## Overview

Since iOS 5, Apple has exposed a Remote Virtual Interface (RVI) facility via the `com.apple.pcapd` lockdown service. `PcapdService` connects to this service, streams raw network packets from the device, parses them using construct layouts, and optionally serializes them to a pcapng file. Additionally, Apple exposes Bluetooth HCI tracing via `com.apple.bluetooth.BTPacketLogger`, wrapped by `BtPacketLoggerService`.

**Packet Capture Data Flow**

```mermaid
flowchart LR
    iOSDevice["iOS Device\n(com.apple.pcapd / BTPacketLogger)"] -->|"binary stream"| WatchMethod["PcapdService.watch() / BtPacketLoggerService.watch()"]
    WatchMethod -->|"parsing & filtering"| ParsedRecords["Parsed Records / Containers"]
    ParsedRecords -->|"write_to_pcap() / write_to_pcapng()"| FileWriter["FileWriter (pcapng)"]
    ParsedRecords -->|"print_packet()"| Stdout["stdout (hex dump)"]
```

Sources: [pymobiledevice3/services/pcapd.py:1-439](), [pymobiledevice3/cli/pcap.py:46-87](), [pymobiledevice3/services/bt_packet_logger.py:125-171]()

---

## Service Layer: `PcapdService`

`PcapdService` extends `LockdownService` and selects between two service names depending on the connection context [pymobiledevice3/services/pcapd.py:1-439]():

| Connection Type | Service Name |
|---|---|
| USB / usbmux (`LockdownClient`) | `com.apple.pcapd` |
| RSD / remote tunnel | `com.apple.pcapd.shim.remote` |

### Packet Binary Format

Packets streamed from the device are parsed using `construct` struct definitions [pymobiledevice3/services/pcapd.py:1-439]() into containers exposing:
- Header length and packet length
- Interface type, unit, and direction (`io`)
- Protocol family
- Interface name, process ID (`pid`), process communication name (`comm`)
- Timestamps (`seconds`, `microseconds`)
- Raw packet `data`

Sources: [pymobiledevice3/services/pcapd.py:1-439]()

---

## `watch()` — Packet Generator

`watch(packets_count=-1, process=None, interface_name=None) -> AsyncGenerator[Container, None]` [pymobiledevice3/services/pcapd.py:1-439]()

`watch()` is an asynchronous generator that continuously reads raw binary records, parses them against construct layouts, applies optional filters, and yields `Container` objects.

**Filtering Logic:**
- If `process` is specified, packets are filtered by `packet.pid` or `packet.comm` [pymobiledevice3/services/pcapd.py:1-439]().
- If `interface_name` is specified, packets are filtered by `packet.interface_name` [pymobiledevice3/services/pcapd.py:1-439]().
- The generator runs indefinitely if `packets_count == -1`, or terminates after yielding `packets_count` packets [pymobiledevice3/services/pcapd.py:1-439]().

Sources: [pymobiledevice3/services/pcapd.py:1-439]()

---

## `write_to_pcap()` — PCAPNG Serialization

`write_to_pcap(out: typing.BinaryIO, packet_generator: typing.AsyncIterable[Container]) -> None` [pymobiledevice3/services/pcapd.py:1-439]()

Serializes packets from `packet_generator` into a pcapng stream at `out` using the `pcapng` library (`FileWriter`, `blocks.SectionHeader`, `blocks.InterfaceDescription`, `blocks.EnhancedPacket`) [pymobiledevice3/services/pcapd.py:1-439]().

**PCAPNG Block Hierarchy**

```mermaid
flowchart TD
    SectionHeaderBlock["SectionHeader (shb)\nshb_hardware=artificial\nshb_os=iOS\nshb_userappl=pymobiledevice3"] --> InterfaceDescBlock["InterfaceDescription\nlink_type=1 (Ethernet)\nif_description=iOS Packet Capture\nif_os=iOS {product_version}"]
    SectionHeaderBlock --> EnhancedPacketBlock["EnhancedPacket (per packet)\nopt_comment: PID, ProcName, EPID, EProcName, SVC\ntimestamp_high / timestamp_low\npacket_data"]
```

Timestamps are reconstructed from `packet.seconds` and `packet.microseconds`, scaled to microseconds, and divided into `timestamp_high` and `timestamp_low` fields for each `EnhancedPacket` [pymobiledevice3/services/pcapd.py:1-439]().

Sources: [pymobiledevice3/services/pcapd.py:1-439]()

---

## CLI: `pcap` Command

Located in `pymobiledevice3/cli/pcap.py` [pymobiledevice3/cli/pcap.py:13-87]().

**Usage:**
```bash
pymobiledevice3 pcap [OPTIONS] [OUT]
```

| Option | Default | Description |
|---|---|---|
| `OUT` | `None` | Output `.pcap` file path. Omit for stdout hex dump. |
| `--count / -c` | `-1` | Number of packets to capture; `-1` for indefinite. |
| `--process` | `None` | Filter packets by process name or PID. |
| `--interface / -i` | `None` | Filter packets by interface name (e.g., `en0`). |

**Execution Flow:**
- When `out` is provided, packets are intercepted by a wrapper generator that invokes `print_packet()` before passing them to `write_to_pcap()` [pymobiledevice3/cli/pcap.py:76-84]().
- When `out` is omitted, packets are iterated and printed directly to stdout with hex dumps [pymobiledevice3/cli/pcap.py:86-87]().

Sources: [pymobiledevice3/cli/pcap.py:13-87]()

---

## Bluetooth Packet Logger (`BtPacketLoggerService`)

Located in `pymobiledevice3/services/bt_packet_logger.py` [pymobiledevice3/services/bt_packet_logger.py:1-171](), `BtPacketLoggerService` wraps `com.apple.bluetooth.BTPacketLogger` to capture live Bluetooth HCI traffic [pymobiledevice3/services/bt_packet_logger.py:125-131]().

### PacketLogger Record Structure

Records are length-prefixed blobs starting with a 13-byte header (`PACKETLOGGER_RECORD_HEADER_SIZE`) [pymobiledevice3/services/bt_packet_logger.py:14-63]`:
- `length` (4 bytes big-endian unsigned int) [pymobiledevice3/services/bt_packet_logger.py:53]()
- `seconds` (4 bytes big-endian unsigned int) [pymobiledevice3/services/bt_packet_logger.py:54]()
- `microseconds` (4 bytes big-endian unsigned int) [pymobiledevice3/services/bt_packet_logger.py:55]()
- `packet_type` (1 byte, indicating HCI command, event, ACL/SCO data) [pymobiledevice3/services/bt_packet_logger.py:20-27,61]()
- `payload` (remaining bytes) [pymobiledevice3/services/bt_packet_logger.py:56]()

### Conversion and PCAPNG Export

`write_to_pcapng()` converts incoming PacketLogger records into `DLT_BLUETOOTH_HCI_H4_WITH_PHDR` (`link-type 201`) frames by prepending a 4-byte direction pseudo-header and an HCI H4 type byte [pymobiledevice3/services/bt_packet_logger.py:16,66-78,86-122](). Timestamps are adjusted using the device's timezone offset [pymobiledevice3/services/bt_packet_logger.py:86-122]().

Sources: [pymobiledevice3/services/bt_packet_logger.py:1-171]()

---

## Specialized Sniffing Tools (`misc/remotexpc_sniffer.py`)

The `misc/` directory includes helper utilities like `misc/remotexpc_sniffer.py` for advanced protocol inspection [misc/remotexpc_sniffer.py:1-228]():
- `TCPStream`: Reassembles segmented TCP traffic across unique socket endpoints [misc/remotexpc_sniffer.py:47-90]().
- `H2Stream`: Parses HTTP/2 frames from reassembled TCP data streams [misc/remotexpc_sniffer.py:92-114]().
- `RemoteXPCSniffer`: Sniffs packets via `scapy`, sorts them into TCP streams, extracts HTTP/2 data frames, and decodes XPC message payloads [misc/remotexpc_sniffer.py:117-171]().

Sources: [misc/remotexpc_sniffer.py:1-228]()

---

## Class and Function Relationships

```mermaid
classDiagram
    class PcapdService {
        +watch(packets_count, process, interface_name) AsyncGenerator
        +write_to_pcap(out, packet_generator)
    }
    class BtPacketLoggerService {
        +watch(packets_count) AsyncGenerator
        +write_to_pcapng(out, packet_generator)
        +write_to_packetlogger(out, packet_generator)
    }
    class RemoteXPCSniffer {
        +process_packet(packet)
        +_process_tcp(pkt)
        +_handle_data_frame(stream, frame)
    }
    class H2Stream {
        +pop_frames() list
    }
    class TCPStream {
        +add(tcp_pkt) bool
    }

    PcapdService ..> PcapdService : "wraps com.apple.pcapd"
    BtPacketLoggerService ..> BtPacketLoggerService : "wraps BTPacketLogger"
    RemoteXPCSniffer --> H2Stream : "manages"
    H2Stream --|> TCPStream : "inherits"
```

Sources: [pymobiledevice3/services/pcapd.py:1-439](), [pymobiledevice3/cli/pcap.py:46-87](), [pymobiledevice3/services/bt_packet_logger.py:125-171](), [misc/remotexpc_sniffer.py:43-171]()

---

# Page: Process Monitoring and Device Diagnostics

# Process Monitoring and Device Diagnostics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/cli/diagnostics/battery.py](pymobiledevice3/cli/diagnostics/battery.py)
- [pymobiledevice3/cli/notification.py](pymobiledevice3/cli/notification.py)
- [pymobiledevice3/cli/power_assertion.py](pymobiledevice3/cli/power_assertion.py)
- [pymobiledevice3/cli/processes.py](pymobiledevice3/cli/processes.py)
- [pymobiledevice3/cli/profile.py](pymobiledevice3/cli/profile.py)
- [pymobiledevice3/cli/provision.py](pymobiledevice3/cli/provision.py)
- [pymobiledevice3/cli/springboard.py](pymobiledevice3/cli/springboard.py)
- [pymobiledevice3/services/device_arbitration.py](pymobiledevice3/services/device_arbitration.py)
- [pymobiledevice3/services/diagnostics.py](pymobiledevice3/services/diagnostics.py)
- [pymobiledevice3/services/misagent.py](pymobiledevice3/services/misagent.py)
- [pymobiledevice3/services/mobile_config.py](pymobiledevice3/services/mobile_config.py)
- [pymobiledevice3/services/notification_proxy.py](pymobiledevice3/services/notification_proxy.py)
- [pymobiledevice3/services/power_assertion.py](pymobiledevice3/services/power_assertion.py)
- [pymobiledevice3/services/screenshot.py](pymobiledevice3/services/screenshot.py)
- [pymobiledevice3/services/springboard.py](pymobiledevice3/services/springboard.py)
- [tests/cli/test_battery_monitor.py](tests/cli/test_battery_monitor.py)
- [tests/cli/test_notification_cli.py](tests/cli/test_notification_cli.py)
- [tests/cli/test_processes.py](tests/cli/test_processes.py)
- [tests/services/test_notification_proxy_remote.py](tests/services/test_notification_proxy_remote.py)

</details>



This page documents `pymobiledevice3`'s capabilities for monitoring running processes, managing power assertions, observing system notifications, querying MobileGestalt capabilities, and interacting with device diagnostics and SpringBoard services.

---

## 1. Overview and Architecture

Process monitoring and system diagnostics are implemented via specialized lockdown and RemoteXPC services communicating with device-side daemons like `diagnosticsd`, `assertion_agent`, and `notification_proxy`. 

Title: "Process Monitoring and Diagnostics Data Flow"
```mermaid
graph TB
    subgraph "CLI Layer"
        PS["processes_ps<br/>pymobiledevice3/cli/processes.py"]
        PGREP["processes_pgrep<br/>pymobiledevice3/cli/processes.py"]
        NOTIF["notification observe<br/>pymobiledevice3/cli/notification.py"]
        PWR["power_assertion<br/>pymobiledevice3/cli/power_assertion.py"]
    end
    
    subgraph "Service Layer"
        OSTrace["OsTraceService<br/>(com.apple.os_trace_relay)"]
        NotifProxy["NotificationProxyService<br/>(com.apple.mobile.notification_proxy)"]
        RemoteNotifProxy["RemoteNotificationProxyService<br/>(RemoteXPC)"]
        PowerAgent["PowerAssertionService<br/>pymobiledevice3/services/power_assertion.py"]
        DiagSvc["DiagnosticsService<br/>pymobiledevice3/services/diagnostics.py"]
    end
    
    subgraph "Provider Layer"
        Lockdown["LockdownServiceProvider<br/>pymobiledevice3/lockdown_service_provider.py"]
        RSD["RemoteServiceDiscoveryService<br/>pymobiledevice3/remote/remote_service_discovery.py"]
    end
    
    subgraph "Device Daemons"
        DiagD["diagnosticsd"]
        NotifD["notification_proxy"]
        AssertAgent["assertion_agent"]
    end
    
    PS --> OSTrace
    PGREP --> OSTrace
    NOTIF --> NotifProxy
    NOTIF --> RemoteNotifProxy
    PWR --> PowerAgent
    
    OSTrace --> Lockdown
    NotifProxy --> Lockdown
    RemoteNotifProxy --> RSD
    PowerAgent --> Lockdown
    DiagSvc --> Lockdown
    
    Lockdown -- "com.apple.os_trace_relay" --> DiagD
    Lockdown -- "com.apple.mobile.notification_proxy" --> NotifD
    Lockdown -- "com.apple.mobile.assertion_agent" --> AssertAgent
```
Sources: [pymobiledevice3/cli/processes.py:13-30](), [pymobiledevice3/services/notification_proxy.py:13-147](), [pymobiledevice3/services/power_assertion.py:10-54]()

---

## 2. Process Listing via `OsTraceService`

The `OsTraceService` communicates with the `diagnosticsd` daemon to fetch process execution lists via `com.apple.os_trace_relay` [pymobiledevice3/cli/processes.py:4-4]().

### Implementation of `get_pid_list()`
- **Connection**: Opens a service connection to `com.apple.os_trace_relay`.
- **Request**: Sends a dictionary requesting `PidList`.
- **Parsing**: Receives a binary plist response containing a `Payload` mapping PIDs to metadata such as `ProcessName` [pymobiledevice3/cli/processes.py:24-29]().

### CLI Commands
- `pymobiledevice3 processes ps`: Calls `OsTraceService(lockdown=service_provider).get_pid_list()` and pretty-prints the `Payload` dictionary [pymobiledevice3/cli/processes.py:13-18]().
- `pymobiledevice3 processes pgrep <expression>`: Filters the process list dictionary by matching `ProcessName` against a substring expression [pymobiledevice3/cli/processes.py:20-30]().

Sources: [pymobiledevice3/cli/processes.py:6-30]()

---

## 3. Diagnostics Relay and MobileGestalt

The `DiagnosticsService` queries hardware capabilities, battery metrics, and network interfaces using `com.apple.mobile.diagnostics_relay` [pymobiledevice3/services/diagnostics.py:1-10]().

### MobileGestalt Keys
`pymobiledevice3` defines extensive lists of `MobileGestaltKeys` for querying hardware capabilities, product types, chip identifiers, and operational statuses [pymobiledevice3/services/diagnostics.py:8-218]().

### Battery and Power Monitoring
Battery attributes like `BatteryCurrentCapacity`, `BatteryIsCharging`, and temperature/voltage are retrieved via MobileGestalt or the diagnostics relay, powering monitoring utilities [pymobiledevice3/services/diagnostics.py:81-84]().

Sources: [pymobiledevice3/services/diagnostics.py:1-218]()

---

## 4. Power Assertions

The `PowerAssertionService` manages IOKit power assertions via the `com.apple.mobile.assertion_agent` service or its RSD shim counterpart [pymobiledevice3/services/power_assertion.py:10-27]().

### `create_power_assertion` Context Manager
The `create_power_assertion()` async context manager sends `CommandCreateAssertion` with specified assertion types (e.g., `PreventUserIdleSystemSleep`, `PreventSystemSleep`), names, timeouts, and optional detail strings, holding the assertion open for the duration of the `with` block [pymobiledevice3/services/power_assertion.py:28-54]().

```python
async with PowerAssertionService(service_provider).create_power_assertion(
    assertion_type="PreventUserIdleSystemSleep",
    name="pymobiledevice3-hold",
    timeout=60
):
    # Device sleep is prevented while inside this block
    ...
```

Sources: [pymobiledevice3/services/power_assertion.py:1-54](), [pymobiledevice3/cli/power_assertion.py:1-27]()

---

## 5. Notification Proxy

Darwin system notifications are monitored and dispatched using the `NotificationProxyService` (for lockdown connections) or `RemoteNotificationProxyService` (for native iOS 17+ RemoteXPC connections) [pymobiledevice3/services/notification_proxy.py:13-147]().

### Key Operations
- **Post**: `notify_post(name)` broadcasts a Darwin notification on the device [pymobiledevice3/services/notification_proxy.py:56-64]().
- **Observe**: `notify_register_dispatch(name)` registers interest in a notification so the device relays occurrences back [pymobiledevice3/services/notification_proxy.py:66-77]().
- **Stream**: `receive_notification()` yields incoming notifications asynchronously [pymobiledevice3/services/notification_proxy.py:78-93]().

Sources: [pymobiledevice3/services/notification_proxy.py:1-147](), [pymobiledevice3/cli/notification.py:1-98]()

---

## 6. SpringBoard Services

The `SpringBoardServicesService` interacts with `com.apple.springboardservices` to query and mutate home screen layouts, wallpaper data, and device interface orientations [pymobiledevice3/services/springboard.py:19-35]().

### Key Methods
- `get_icon_state()` / `set_icon_state()`: Read or write the nested list/dictionary representing app icon and folder placements [pymobiledevice3/services/springboard.py:36-58]().
- `get_icon_pngdata(bundle_id)`: Retrieve PNG icon data for an installed bundle [pymobiledevice3/services/springboard.py:59-69]().
- `get_interface_orientation()`: Return current orientation via `InterfaceOrientation` enum [pymobiledevice3/services/springboard.py:71-78]().
- `get_wallpaper_pngdata()`: Fetch home screen wallpaper images [pymobiledevice3/services/springboard.py:80-88]().

Sources: [pymobiledevice3/services/springboard.py:1-131](), [pymobiledevice3/cli/springboard.py:1-96]()

---

## 7. Device Arbitration and Configuration

Diagnostics and process execution health often rely on device configuration, provisioning, and supervision states managed through companion services:

Title: "Diagnostic Service Class Relationships"
```mermaid
classDiagram
    class LockdownService {
        <<abstract>>
    }
    class OsTraceService {
        +get_pid_list()
    }
    class DiagnosticsService {
        +get_battery()
        +get_wifi()
    }
    class MobileConfigService {
        +get_profile_list()
        +install_profile()
        +erase_device()
        +escalate()
    }
    class MisagentService {
        +copy_all()
        +install(profile_file)
        +remove(profile_id)
    }
    class SpringBoardServicesService {
        +get_icon_state()
        +get_interface_orientation()
    }
    class PowerAssertionService {
        +create_power_assertion()
    }

    LockdownService <|-- OsTraceService
    LockdownService <|-- DiagnosticsService
    LockdownService <|-- MobileConfigService
    LockdownService <|-- MisagentService
    LockdownService <|-- SpringBoardServicesService
    LockdownService <|-- PowerAssertionService
```
Sources: [pymobiledevice3/services/springboard.py:19-34](), [pymobiledevice3/services/mobile_config.py:28-52](), [pymobiledevice3/services/power_assertion.py:10-27](), [pymobiledevice3/services/diagnostics.py:1-10]()

- **`MisagentService`**: Manages installation, dumping, and removal of `.mobileprovision` files via `com.apple.misagent` [pymobiledevice3/cli/provision.py:21-64]().
- **`MobileConfigService`**: Manages configuration profiles, cloud/supervision configurations, Wi-Fi states, and device erasures via `com.apple.mobile.MCInstall` [pymobiledevice3/services/mobile_config.py:28-153]().

Sources: [pymobiledevice3/services/mobile_config.py:28-153](), [pymobiledevice3/cli/provision.py:1-64]()

---

# Page: File System, Apps and Data Access

# File System, Apps and Data Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/cli/afc.py](pymobiledevice3/cli/afc.py)
- [pymobiledevice3/cli/apps.py](pymobiledevice3/cli/apps.py)
- [pymobiledevice3/cli/crash.py](pymobiledevice3/cli/crash.py)
- [pymobiledevice3/services/afc.py](pymobiledevice3/services/afc.py)
- [pymobiledevice3/services/crash_reports.py](pymobiledevice3/services/crash_reports.py)
- [pymobiledevice3/services/file_relay.py](pymobiledevice3/services/file_relay.py)
- [pymobiledevice3/services/house_arrest.py](pymobiledevice3/services/house_arrest.py)
- [pymobiledevice3/services/installation_proxy.py](pymobiledevice3/services/installation_proxy.py)
- [tests/services/test_apps.py](tests/services/test_apps.py)

</details>



This document covers file system access via Apple File Connection (AFC), application management, container sandboxing via house arrest, crash report handling, sysdiagnose collection, and device backups.

**Scope**: This is a parent page providing a high-level overview of file systems, apps, and data access mechanisms. For deep technical details, packet formats, and code implementations, refer to the child pages linked below.

## Child Pages

- [AFC Service and Protocol](#7.1) — Explain the AFC protocol, `AFCMAGIC` header, `AfcOpcode`, packet framing, `AfcError` codes, WebDAV mounting, and the async file API.
- [AFC Interactive Shell](#7.2) — Document `AfcShell`, xonsh-based command registration, the sync/async bridge pattern, and the afc CLI commands.
- [Crash Reports Management](#7.3) — Detail `CrashReportsManager` (clear, flush, watch), the crash mover service, IPS parsing, and the crash CLI commands.
- [Sysdiagnose Collection](#7.4) — Explain sysdiagnose archive monitoring, NotificationProxy waits, retrieval, and the crash sysdiagnose CLI command.
- [Application Management and House Arrest](#7.5) — Document `installation_proxy` (install/uninstall/list), `house_arrest` sandbox access, `install_coordination_proxy`, `misagent` provisioning profiles, and the apps CLI.
- [Device Backup (mobilebackup2)](#7.6) — Explain `Mobilebackup2Service`, the DeviceLink protocol, backup/restore/encryption commands, and the backup CLI.

---

## 7.1. AFC Service and Protocol

The Apple File Connection (AFC) service enables direct file system access to `/var/mobile/Media` on iOS devices [pymobiledevice3/services/afc.py:3-7](). The communication relies on a custom binary framing protocol defined by `AfcHeader` and `AfcOpcode` [pymobiledevice3/services/afc.py:96-126](), [pymobiledevice3/services/afc.py:198-202]().

Title: AFC Protocol and Service Stack
```mermaid
graph TB
    subgraph "Natural Language Space"
        ["AFC Binary Protocol"]
        ["File Operations"]
    end

    subgraph "Code Entity Space"
        [AfcService]
        [AfcHeader]
        [AfcOpcode]
        ["AFCMAGIC"]
    end

    [AfcService] --> [AfcHeader]
    [AfcHeader] --> ["magic: AFCMAGIC"]
    [AfcHeader] --> [AfcOpcode]
```
Sources: [pymobiledevice3/services/afc.py:96-126](), [pymobiledevice3/services/afc.py:194-202]()

For details on packet framing, error codes (`AfcError`), WebDAV mounting, and the asynchronous file API, see [AFC Service and Protocol](#7.1).

---

## 7.2. AFC Interactive Shell

PyMobileDevice3 includes an interactive xonsh-based shell environment (`AfcShell`) that bridges synchronous user commands with asynchronous AFC methods [pymobiledevice3/services/afc.py:33-35]().

Title: AFC Shell Architecture
```mermaid
graph TB
    subgraph "Natural Language Space"
        ["Interactive Shell"]
        ["Sync/Async Bridge"]
    end

    subgraph "Code Entity Space"
        [AfcShell]
        ["_SyncAfcProxy"]
        ["_AsyncRunner"]
    end

    [AfcShell] --> ["_SyncAfcProxy"]
    ["_SyncAfcProxy"] --> ["_AsyncRunner"]
```
Sources: [pymobiledevice3/services/afc.py:33-35](), [pymobiledevice3/cli/afc.py:26-30]()

For details on command registration, shell tools, and CLI integration, see [AFC Interactive Shell](#7.2).

---

## 7.3. Crash Reports Management

The `CrashReportsManager` class manages crash logs and diagnostic files using services like `com.apple.crashreportcopymobile` and `com.apple.crashreportmover` [pymobiledevice3/services/crash_reports.py:46-77]().

Title: Crash Reports Architecture
```mermaid
graph TB
    subgraph "Natural Language Space"
        ["Crash Management"]
        ["Log Watcher"]
    end

    subgraph "Code Entity Space"
        [CrashReportsManager]
        [OsTraceService]
        [AfcService]
    end

    [CrashReportsManager] --> [AfcService]
    [CrashReportsManager] --> [OsTraceService]
```
Sources: [pymobiledevice3/services/crash_reports.py:46-77](), [pymobiledevice3/cli/crash.py:22-26]()

For details on flushing pending reports, parsing `.ips` files, and watching live crashes, see [Crash Reports Management](#7.3).

---

## 7.4. Sysdiagnose Collection

Sysdiagnose archives contain comprehensive system diagnostics. The collection utility monitors progress directories and coordinates with the notification proxy [pymobiledevice3/services/crash_reports.py:38-44]().

Title: Sysdiagnose Workflow
```mermaid
graph TB
    subgraph "Natural Language Space"
        ["Archive Monitoring"]
        ["Notification Wait"]
    end

    subgraph "Code Entity Space"
        ["get_new_sysdiagnose"]
        [NotificationProxyService]
        [CrashReportsManager]
    end

    [CrashReportsManager] --> ["get_new_sysdiagnose"]
    ["get_new_sysdiagnose"] --> [NotificationProxyService]
```
Sources: [pymobiledevice3/services/crash_reports.py:38-44](), [pymobiledevice3/services/crash_reports.py:27-28]()

For details on polling temporary archives, handling iOS 17 delays, and CLI commands, see [Sysdiagnose Collection](#7.4).

---

## 7.5. Application Management and House Arrest

Application lifecycle and container sandboxing are managed via installation proxy and house arrest services [pymobiledevice3/services/house_arrest.py:12-26](), [pymobiledevice3/services/installation_proxy.py:73-81]().

Title: App Management and House Arrest Stack
```mermaid
graph TB
    subgraph "Natural Language Space"
        ["App Installation"]
        ["Sandbox Access"]
    end

    subgraph "Code Entity Space"
        [InstallationProxyService]
        [HouseArrestService]
        [InstallCoordinationProxyService]
    end

    [InstallationProxyService] --> ["com.apple.mobile.installation_proxy"]
    [HouseArrestService] --> ["com.apple.mobile.house_arrest"]
```
Sources: [pymobiledevice3/services/house_arrest.py:12-26](), [pymobiledevice3/services/installation_proxy.py:73-81]()

For details on app installation, uninstallation, container vended data, provisioning profiles (`misagent`), and the apps CLI, see [Application Management and House Arrest](#7.5).

---

## 7.6. Device Backup (mobilebackup2)

Device backups, restores, and encrypted backup management are handled through backup services using the DeviceLink protocol.

Title: Backup Architecture
```mermaid
graph TB
    subgraph "Natural Language Space"
        ["Backup Management"]
        ["DeviceLink Protocol"]
    end

    subgraph "Code Entity Space"
        [Mobilebackup2Service]
        [LockdownService]
    end

    [Mobilebackup2Service] --> [LockdownService]
```
Sources: [pymobiledevice3/services/lockdown_service.py:1-50]()

For details on backup flags, encryption options, password management, and the backup CLI, see [Device Backup (mobilebackup2)](#7.6).

---

## CLI Reference Summary

| Command Group | Description | Source |
|---------------|-------------|--------|
| `afc` | Browse, push, and pull files via AFC (`/var/mobile/Media`). | [pymobiledevice3/cli/afc.py:19-23]() |
| `crash` | Manage crash reports, watch live crashes, and trigger sysdiagnose. | [pymobiledevice3/cli/crash.py:22-26]() |
| `apps` | List, query, install, uninstall, and inspect apps and sandboxes. | [pymobiledevice3/cli/apps.py:25-29]() |

Sources: [pymobiledevice3/cli/afc.py:1-99](), [pymobiledevice3/cli/crash.py:1-211](), [pymobiledevice3/cli/apps.py:1-193]()

---

# Page: AFC Service and Protocol

# AFC Service and Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/cli/afc.py](pymobiledevice3/cli/afc.py)
- [pymobiledevice3/cli/crash.py](pymobiledevice3/cli/crash.py)
- [pymobiledevice3/services/afc.py](pymobiledevice3/services/afc.py)
- [pymobiledevice3/services/crash_reports.py](pymobiledevice3/services/crash_reports.py)
- [pymobiledevice3/services/webdav.py](pymobiledevice3/services/webdav.py)
- [pymobiledevice3/services/webdav_mount.py](pymobiledevice3/services/webdav_mount.py)
- [tests/services/test_afc.py](tests/services/test_afc.py)
- [tests/test_afc_webdav.py](tests/test_afc_webdav.py)

</details>



## Purpose and Scope

The AFC (Apple File Connection) service provides file system access to iOS devices via a custom binary protocol. AFC enables reading, writing, and managing files within the device's `/var/mobile/Media` directory (or crash report directories when using specialized AFC variants).

This page covers the AFC protocol specification, packet framing, error codes, the `AfcService` implementation in `pymobiledevice3/services/afc.py`, and the WebDAV mounting bridge. For information about the interactive AFC shell, see [7.2 AFC Interactive Shell](). For crash report management using AFC, see [7.3 Crash Reports Management]().

Sources: [pymobiledevice3/services/afc.py:1-8]()

---

## Protocol Specification

### Packet Structure

AFC uses a binary protocol with a fixed 40-byte header followed by variable-length payload data. All communication is packet-based with sequential numbering tracked via `packet_num`.

Title: AFC Packet Framing and Code Entities
```mermaid
graph TB
    subgraph "Packet Layout"
        AfcHeader[""AfcHeader (40 bytes)""] --> Payload[""Payload (variable bytes)""]
    end
    
    subgraph "AfcHeader Dataclass"
        Magic[""magic: bytes = AFCMAGIC (8 bytes)""]
        EntireLen[""entire_length: Int64ul""]
        ThisLen[""this_length: Int64ul""]
        PacketNum[""packet_num: Int64ul""]
        Operation[""operation: AfcOpcode (Int64ul)""]
    end
    
    AfcHeader -.-> Magic
    AfcHeader -.-> EntireLen
    AfcHeader -.-> ThisLen
    AfcHeader -.-> PacketNum
    AfcHeader -.-> Operation
```

Sources: [pymobiledevice3/services/afc.py:36-37](), [pymobiledevice3/services/afc.py:194-207]()

### Header Fields

| Field | Type | Description |
|-------|------|-------------|
| `magic` | 8 bytes | Fixed value `AFCMAGIC` (`b"CFA6LPAA"`) [pymobiledevice3/services/afc.py:194-202]() |
| `entire_length` | uint64 | Total packet size including header [pymobiledevice3/services/afc.py:36-37]() |
| `this_length` | uint64 | Typically equals `entire_length`, except for chunked writes (set to 48) [pymobiledevice3/services/afc.py:36-37]() |
| `packet_num` | uint64 | Sequential packet counter, incremented per request [pymobiledevice3/services/afc.py:36-37]() |
| `operation` | uint64 | Operation code from `AfcOpcode` enum [pymobiledevice3/services/afc.py:36-37]() |

The header is defined using the `construct` library with dataclass bindings in `AfcHeader`.

Sources: [pymobiledevice3/services/afc.py:36-37](), [pymobiledevice3/services/afc.py:194-207]()

### Operation Codes

AFC supports multiple operations defined in the `AfcOpcode` enum [pymobiledevice3/services/afc.py:96-126]():

| Opcode | Value | Purpose |
|--------|-------|---------|
| `STATUS` | `0x00000001` | Error/success response [pymobiledevice3/services/afc.py:97-97]() |
| `DATA` | `0x00000002` | Data payload response [pymobiledevice3/services/afc.py:98-98]() |
| `READ_DIR` | `0x00000003` | List directory contents [pymobiledevice3/services/afc.py:99-99]() |
| `READ_FILE` | `0x00000004` | Legacy file read (deprecated) [pymobiledevice3/services/afc.py:100-100]() |
| `WRITE_FILE` | `0x00000005` | Legacy file write (deprecated) [pymobiledevice3/services/afc.py:101-101]() |
| `MAKE_DIR` | `0x00000009` | Create directory [pymobiledevice3/services/afc.py:105-105]() |
| `GET_FILE_INFO` | `0x0000000A` | Get file metadata (`stat`) [pymobiledevice3/services/afc.py:106-106]() |
| `GET_DEVINFO` | `0x0000000B` | Get device filesystem info [pymobiledevice3/services/afc.py:107-107]() |
| `FILE_OPEN` | `0x0000000D` | Open file, returns handle [pymobiledevice3/services/afc.py:109-109]() |
| `FILE_OPEN_RES` | `0x0000000E` | File open response with handle [pymobiledevice3/services/afc.py:110-110]() |
| `READ` | `0x0000000F` | Read from file handle [pymobiledevice3/services/afc.py:111-111]() |
| `WRITE` | `0x00000010` | Write to file handle [pymobiledevice3/services/afc.py:112-112]() |
| `FILE_CLOSE` | `0x00000014` | Close file handle [pymobiledevice3/services/afc.py:116-116]() |
| `REMOVE_PATH` | `0x00000008` | Delete file/directory [pymobiledevice3/services/afc.py:104-104]() |
| `RENAME_PATH` | `0x00000018` | Rename/move file [pymobiledevice3/services/afc.py:120-120]() |
| `MAKE_LINK` | `0x0000001C` | Create symlink/hardlink [pymobiledevice3/services/afc.py:124-124]() |
| `FILE_LOCK` | `0x0000001B` | Advisory file locking [pymobiledevice3/services/afc.py:123-123]() |

Sources: [pymobiledevice3/services/afc.py:96-126]()

### Error Codes

The `AfcError` enum defines error codes returned in `STATUS` packets [pymobiledevice3/services/afc.py:128-157]():

| Error | Value | Description |
|-------|-------|-------------|
| `SUCCESS` | `0` | Operation successful [pymobiledevice3/services/afc.py:129-129]() |
| `UNKNOWN_ERROR` | `1` | Unknown error [pymobiledevice3/services/afc.py:130-130]() |
| `OBJECT_NOT_FOUND` | `8` | File/directory doesn't exist [pymobiledevice3/services/afc.py:137-137]() |
| `OBJECT_IS_DIR` | `9` | Path is a directory (expected file) [pymobiledevice3/services/afc.py:138-138]() |
| `PERM_DENIED` | `10` | Permission denied [pymobiledevice3/services/afc.py:139-139]() |
| `OBJECT_EXISTS` | `16` | File/directory already exists [pymobiledevice3/services/afc.py:145-145]() |
| `OBJECT_BUSY` | `17` | File is in use [pymobiledevice3/services/afc.py:146-146]() |
| `NO_SPACE_LEFT` | `18` | Insufficient storage [pymobiledevice3/services/afc.py:147-147]() |
| `DIR_NOT_EMPTY` | `33` | Cannot delete non-empty directory [pymobiledevice3/services/afc.py:156-156]() |

Sources: [pymobiledevice3/services/afc.py:128-157]()

---

## Service Architecture

### Class Hierarchy

Title: Code Entity Relationship for AFC Services
```mermaid
graph TB
    subgraph "Service Providers"
        LockdownClient[""LockdownClient""]
        LockdownServiceProvider[""LockdownServiceProvider (RSD)""]
    end

    subgraph "Core AFC Implementation"
        LockdownService[""LockdownService""]
        AfcService[""AfcService""]
        _SyncAfcProxy["""_SyncAfcProxy""]
    end

    subgraph "AFC Consumers"
        AfcShell[""AfcShell""]
        CrashReportsManager[""CrashReportsManager""]
    end
    
    LockdownClient --> LockdownService
    LockdownServiceProvider --> LockdownService
    LockdownService --> AfcService
    AfcService --> _SyncAfcProxy
    _SyncAfcProxy --> AfcShell
    AfcService --> CrashReportsManager
```

Sources: [pymobiledevice3/services/afc.py:51-53](), [pymobiledevice3/services/crash_reports.py:46-76]()

### AfcService Initialization

The `AfcService` class extends `LockdownService` and automatically selects the appropriate service name based on whether the provider is a `LockdownClient` or an RSD-based provider [pymobiledevice3/services/afc.py:51-53]().

Title: Service Name Resolution in AfcService
```mermaid
graph LR
    InitNode[""AfcService.__init__""] --> CheckTypeNode{""isinstance(lockdown, LockdownClient)?""}
    CheckTypeNode -->|Yes| UseLockdownNode[""service_name = 'com.apple.afc'""]
    CheckTypeNode -->|No| UseRSDNode[""service_name = 'com.apple.afc.shim.remote'""]
    UseLockdownNode --> InitBaseNode[""super().__init__""]
    UseRSDNode --> InitBaseNode
```

Sources: [pymobiledevice3/services/afc.py:51-53]()

### Service Variants

The AFC protocol is utilized by several specialized services within the ecosystem to access different logical partitions:

| Service Class | Service Name | Root Directory / Purpose |
|---------------|--------------|--------------------------|
| `AfcService` | `com.apple.afc` | `/var/mobile/Media` (General access) [pymobiledevice3/cli/afc.py:20-23]() |
| `CrashReportsManager` | `com.apple.crashreportcopymobile` | `/var/mobile/Library/Logs/CrashReporter` [pymobiledevice3/services/crash_reports.py:56-61]() |

The `CrashReportsManager` specifically wraps `com.apple.crashreportcopymobile` (or the RSD shim `com.apple.crashreportcopymobile.shim.remote`) to manage device logs [pymobiledevice3/services/crash_reports.py:56-61]().

Sources: [pymobiledevice3/cli/afc.py:20-23](), [pymobiledevice3/services/crash_reports.py:56-61]()

---

## Request and Response Protocol

### Communication Flow

Title: AFC Protocol Handshake and Dispatch Flow
```mermaid
sequenceDiagram
    participant Client as AfcService
    participant Device as iOS Device (afcd)
    
    Note over Client: Operation: READ_DIR
    Client->>Client: _dispatch_packet()<br/>Build AfcHeader<br/>packet_num++
    Client->>Device: Header (40 bytes) + Request Data
    
    Device->>Device: Process request
    
    alt Success
        Device->>Client: STATUS packet (AfcError.SUCCESS)
        Device->>Client: DATA packet with response
        Client->>Client: _receive_data()<br/>Parse response
    else Error
        Device->>Client: STATUS packet (AfcError code)
        Client->>Client: Raise AfcException
    end
```

Sources: [pymobiledevice3/services/afc.py:904-980]()

### Packet Dispatch Implementation

The `_dispatch_packet()` method constructs and sends packets, managing the `packet_num` state to ensure sequential communication [pymobiledevice3/services/afc.py:912-922]().

Sources: [pymobiledevice3/services/afc.py:904-922]()

### Response Reception

The `_receive_data()` method handles responses by reading the fixed 40-byte header, parsing `entire_length`, reading any status or data payload, and returning a `(status, data)` tuple [pymobiledevice3/services/afc.py:924-944]().

Sources: [pymobiledevice3/services/afc.py:924-944]()

---

## File Operations API

### File Handle Operations

Modern AFC uses integer file handles returned from `fopen()` for subsequent I/O operations such as `fread()`, `fwrite()`, `fseek()`, `ftell()`, and `fclose()` [pymobiledevice3/services/afc.py:109-116]().

Sources: [pymobiledevice3/services/afc.py:109-116]()

### Open Modes

AFC supports 6 file open modes mapped from textual mode strings to the `AfcFopenMode` enum [pymobiledevice3/services/afc.py:164-186]():

| Text Mode | AfcFopenMode | Flags Equivalent |
|-----------|--------------|------------------|
| `r` | `RDONLY` (1) | `O_RDONLY` [pymobiledevice3/services/afc.py:165-165]() |
| `r+` | `RW` (2) | `O_RDWR \| O_CREAT` [pymobiledevice3/services/afc.py:166-166]() |
| `w` | `WRONLY` (3) | `O_WRONLY \| O_CREAT \| O_TRUNC` [pymobiledevice3/services/afc.py:167-167]() |
| `w+` | `WR` (4) | `O_RDWR \| O_CREAT \| O_TRUNC` [pymobiledevice3/services/afc.py:168-168]() |
| `a` | `APPEND` (5) | `O_WRONLY \| O_APPEND \| O_CREAT` [pymobiledevice3/services/afc.py:169-169]() |
| `a+` | `RDAPPEND` (6) | `O_RDWR \| O_APPEND \| O_CREAT` [pymobiledevice3/services/afc.py:170-170]() |

Sources: [pymobiledevice3/services/afc.py:164-186]()

### Read Operation

The `fread()` method handles chunked reads for large files, limited by `MAXIMUM_READ_SIZE` (4 MB) [pymobiledevice3/services/afc.py:76](), [pymobiledevice3/services/afc.py:736-758]().

Sources: [pymobiledevice3/services/afc.py:736-758]()

### Write Operation

The `fwrite()` method splits large writes into chunks, requiring `this_length=48` for the header during chunked writes [pymobiledevice3/services/afc.py:760-788]().

Sources: [pymobiledevice3/services/afc.py:760-788]()

---

## High-Level File Operations

### Directory Listing

The `listdir()` operation uses `READ_DIR` to retrieve directory entries and parse null-terminated strings [pymobiledevice3/services/afc.py:572-583]().

Sources: [pymobiledevice3/services/afc.py:572-583]()

### File Metadata (`stat`)

The `stat()` method retrieves file attributes and returns a `StatResult` tuple containing size, mode, timestamps, and block information [pymobiledevice3/services/afc.py:80-93](), [pymobiledevice3/services/afc.py:610-636]().

Sources: [pymobiledevice3/services/afc.py:80-93](), [pymobiledevice3/services/afc.py:610-636]()

### Pull and Push Operations

The `pull()` and `push()` methods implement recursive directory transfers and single file transfers with error handling and optional best-effort continuation [pymobiledevice3/services/afc.py:310-400](), [pymobiledevice3/cli/afc.py:50-76]().

Sources: [pymobiledevice3/services/afc.py:310-400](), [pymobiledevice3/cli/afc.py:50-76]()

---

## Performance Considerations and Asynchronous API

### Chunk Sizes

- `MAXIMUM_READ_SIZE`: `4 * 1024**2` (4 MB) [pymobiledevice3/services/afc.py:76-76]()
- `MAXIMUM_WRITE_SIZE`: `1 << 30` (1 GB) [pymobiledevice3/services/afc.py:192-192]()

### Asynchronous Design

All file operations in `AfcService` are implemented as `async` methods. For synchronous contexts (such as `xonsh` shells), `_SyncAfcProxy` bridges the async event loop using `asyncio.run_coroutine_threadsafe` [pymobiledevice3/services/afc.py:1095-1124]().

Sources: [pymobiledevice3/services/afc.py:1095-1124]()

---

## WebDAV Bridge and Local Mounting

`pymobiledevice3` includes an async WebDAV bridge via `pymobiledevice3/services/webdav.py` that translates WebDAV requests into `AfcService` calls via `AfcDavProvider`, allowing devices to be mounted locally (e.g., in macOS Finder) [pymobiledevice3/services/webdav.py:1-10](), [pymobiledevice3/services/webdav.py:71-88]().

Title: WebDAV to AFC Bridge Architecture
```mermaid
graph LR
    WebDAVClient[""WebDAV Client (Finder)""] --> AfcDavProvider[""AfcDavProvider (ASGIWebDAV)""]
    AfcDavProvider --> AfcService[""AfcService""]
    AfcService --> iOSDevice[""iOS Device (afcd)""]
```

The bridge handles `Range` requests for partial file reads and maps WebDAV methods (`PROPFIND`, `GET`, `PUT`, `DELETE`, `MKCOL`) to corresponding AFC operations [pymobiledevice3/services/webdav.py:71-190]().

Cross-platform mounting is implemented in `pymobiledevice3/services/webdav_mount.py` using native OS mechanisms such as `mount_webdav` on macOS, `net use` on Windows, and `gio mount` on Linux via `mount_webdav_volume()` [pymobiledevice3/services/webdav_mount.py:68-108]().

Sources: [pymobiledevice3/services/webdav.py:1-10](), [pymobiledevice3/services/webdav.py:71-190](), [pymobiledevice3/services/webdav_mount.py:68-108]()

---

# Page: AFC Interactive Shell

# AFC Interactive Shell

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/cli/afc.py](pymobiledevice3/cli/afc.py)
- [pymobiledevice3/cli/crash.py](pymobiledevice3/cli/crash.py)
- [pymobiledevice3/services/afc.py](pymobiledevice3/services/afc.py)
- [pymobiledevice3/services/crash_reports.py](pymobiledevice3/services/crash_reports.py)

</details>



## Purpose and Scope

This page documents the Apple File Connection (AFC) Interactive Shell (`AfcShell`) and its associated command-line interface commands (`afc` group). It details how `pymobiledevice3` bridges an asynchronous file service (`AfcService`) into a synchronous, [xonsh](https://xonsh.org/)-powered interactive shell environment complete with command registration, tab completion, and sync/async bridging mechanisms.

Sources: [pymobiledevice3/services/afc.py:1](), [pymobiledevice3/cli/afc.py:1]()

## Architecture Overview

The AFC Interactive Shell bridges the asynchronous `AfcService` implementation with a synchronous shell environment by utilizing `xonsh` as the interactive shell framework and employing custom adapter classes for asynchronous coroutine execution and generator consumption.

### System Components Bridge
This diagram maps the natural language concepts of the interactive shell to specific code entities within the repository.

```mermaid
graph TB
    subgraph "ShellEntry"
        CLI["afc_shell<br/>[pymobiledevice3/cli/afc.py:26-30]"]
        AfcShellCreate["AfcShell.create()<br/>[pymobiledevice3/services/afc.py:1225-1261]"]
    end
    
    subgraph "XonshFramework"
        XonshMain["xonsh_main()<br/>[pymobiledevice3/services/afc.py:67]"]
        XonshContext["XSH.ctx<br/>Global_Context"]
    end
    
    subgraph "ShellCore"
        AfcShell["class AfcShell<br/>[pymobiledevice3/services/afc.py:1211]"]
        SyncAfcProxy["class _SyncAfcProxy<br/>[pymobiledevice3/services/afc.py:1096]"]
        AsyncRunner["class _AsyncRunner<br/>[pymobiledevice3/services/afc.py:1054]"]
        CompletionCache["_completion_cache<br/>[pymobiledevice3/services/afc.py:1279]"]
    end
    
    subgraph "CommandHandlers"
        RegisteredCmds["_setup_shell_commands()<br/>[pymobiledevice3/services/afc.py:1282]"]
        PathCompleter["path_completer()<br/>[pymobiledevice3/services/afc.py:1127]"]
    end
    
    subgraph "AFCBackend"
        AfcService["class AfcService<br/>[pymobiledevice3/services/afc.py:270]"]
    end
    
    CLI --> AfcShellCreate
    AfcShellCreate --> XonshMain
    XonshMain --> AfcShell
    
    AfcShell --> SyncAfcProxy
    SyncAfcProxy --> AsyncRunner
    SyncAfcProxy --> AfcService
    
    AfcShell --> RegisteredCmds
    RegisteredCmds --> PathCompleter
```

Sources: [pymobiledevice3/services/afc.py:67](), [pymobiledevice3/services/afc.py:1054-1125](), [pymobiledevice3/services/afc.py:1211-1282](), [pymobiledevice3/cli/afc.py:26-30]()

## Shell Initialization and Lifecycle

The interactive shell initializes via `AfcShell.create()`, setting up the `xonsh` environment, injecting session context, and transferring execution control to the shell event loop.

1. **Environment Configuration**: Configures `xonsh` color styles and manages warning suppressions.
2. **Context Setup**: Populates `XSH.ctx` with service provider handles, active AFC instances, and the working directory state.
3. **Execution Hand-off**: Invokes `xonsh_main()` to start the REPL.
4. **Command Registration**: Xonsh instantiates `AfcShell` and executes `_setup_shell_commands()` to register built-in shell aliases.

Sources: [pymobiledevice3/services/afc.py:1225-1282]()

## Async/Sync Bridging Mechanism

Because `AfcService` relies fully on `asyncio` while `xonsh` executes commands synchronously, an adapter bridge handles coroutine invocation and generator consumption.

### The Bridge Pattern
This sequence diagram illustrates how synchronous shell calls dispatch through the execution bridge to asynchronous underlying routines.

```mermaid
sequenceDiagram
    participant Shell as "Shell Command (Sync)"
    participant Proxy as "_SyncAfcProxy"
    participant Runner as "_AsyncRunner"
    participant Loop as "asyncio_loop"
    participant Service as "AfcService (Async)"

    Shell->>Proxy: getattr(method_name)
    Proxy->>Runner: run(coroutine)
    Runner->>Loop: run_until_complete()
    Loop->>Service: await method()
    Service-->>Loop: result
    Loop-->>Runner: result
    Runner-->>Proxy: result
    Proxy-->>Shell: result
```

### Bridge Classes
* **`_AsyncRunner`**: Wraps the asyncio event loop execution using a `threading.Lock` to guarantee serialized single-thread access from synchronous contexts.
* **`_SyncAfcProxy`**: Intercepts attribute lookups via `__getattr__` on `AfcService` methods and routes them through `_AsyncRunner`.
* **`_SyncAsyncGenIterator`**: Converts asynchronous generators (such as directory listings) into synchronous iterators for shell loops.

Sources: [pymobiledevice3/services/afc.py:1054-1125](), [pymobiledevice3/utils.py:54-54]()

## Command Registration System

Shell commands are registered using `xonsh`'s alias mapping mechanism within `_setup_shell_commands()`.

| Registration Method | Purpose | Implementation Detail |
|---------------------|---------|-----------------------|
| `_register_callable()` | Unparsed or simple commands | Assigns direct callables to `XSH.aliases[name]` |
| `_register_arg_parse_alias()` | Typed arguments and auto-completion | Uses `ArgParserAlias` to parse flags and arguments |

### Supported Shell Commands
* **Navigation**: `cd`, `pwd`, `ls`.
* **File Manipulation**: `cat`, `hexdump`, `rm`, `mv`, `mkdir`, `link`.
* **Transfers**: `pull`, `push`.
* **Device Inspection**: `devices`, `developer`.

Sources: [pymobiledevice3/services/afc.py:1282-1532]()

## Path Completion System

Tab completion for remote device paths is handled via `path_completer()` supported by a caching layer.

1. **Cache Lookup**: Evaluates `_completion_cache` entries for fast matching.
2. **Synchronous Refresh**: Performs blocking synchronous listing when invoked from the main thread if cache is invalid.
3. **Background Refresh**: Schedules an `asyncio.create_task` refresh when invoked from event loop worker threads to avoid UI stalls.

Sources: [pymobiledevice3/services/afc.py:1127-1209](), [pymobiledevice3/services/afc.py:1279-1279]()

## AFC CLI Commands and Integration

The `afc` Typer command group exposes non-interactive file management commands alongside shell and WebDAV services.

| CLI Command | Function Signature / Implementation | Description |
|-------------|---|---|
| `afc shell` | `afc_shell(service_provider: ServiceProviderDep)` | Launches the `AfcShell` interactive REPL rooted at `/var/mobile/Media`. |
| `afc webdav` | `afc_webdav(...)` | Serves `/var/mobile/Media` over a WebDAV server for local client mounting (e.g., Finder). |
| `afc pull` | `afc_pull(...)` | Downloads remote files or directory trees recursively to the local filesystem. |
| `afc push` | `afc_push(...)` | Uploads local files or folders into the remote device media store. |
| `afc ls` | `afc_ls(...)` | Lists directory contents under `/var/mobile/Media`, with optional recursive traversal. |
| `afc rm` | `afc_rm(...)` | Deletes remote files or directories from the device media store. |

Related shell interfaces (such as crash report management shells via `CrashReportsShell`) integrate similarly through specific service provider bindings.

Sources: [pymobiledevice3/cli/afc.py:19-99](), [pymobiledevice3/cli/crash.py:131-135](), [pymobiledevice3/services/crash_reports.py:46-77]()

---

# Page: Crash Reports Management

# Crash Reports Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/cli/afc.py](pymobiledevice3/cli/afc.py)
- [pymobiledevice3/cli/crash.py](pymobiledevice3/cli/crash.py)
- [pymobiledevice3/services/afc.py](pymobiledevice3/services/afc.py)
- [pymobiledevice3/services/crash_reports.py](pymobiledevice3/services/crash_reports.py)
- [pymobiledevice3/services/dtfetchsymbols.py](pymobiledevice3/services/dtfetchsymbols.py)
- [tests/services/instruments/test_fetch_symbols.py](tests/services/instruments/test_fetch_symbols.py)
- [tests/services/test_crash_reports.py](tests/services/test_crash_reports.py)

</details>



This document details the crash report management system in PyMobileDevice3. The `CrashReportsManager` class provides programmatic access to device crash reports, crash monitoring, and sysdiagnose archive retrieval. For general file system access, see [pymobiledevice3/services/afc.py](). For interactive crash report browsing, see [pymobiledevice3/services/crash_reports.py](). For sysdiagnose-specific details, see [pymobiledevice3/services/crash_reports.py]().

Sources: [pymobiledevice3/services/crash_reports.py:46-54](), [pymobiledevice3/cli/crash.py:16-20]()

## Overview

The crash reports management subsystem provides access to iOS device crash logs through a specialized Apple File Connection (AFC) service wrapper. It supports listing, downloading, clearing crash reports, triggering internal log movers, monitoring crash generation in real-time via `OsTraceService`, and retrieving sysdiagnose archives. It also integrates with the `pycrashreport` library for parsing `.ips` structured crash files.

Sources: [pymobiledevice3/services/crash_reports.py:46-54](), [pymobiledevice3/cli/crash.py:16-20]()

## Architecture

### Component Structure

The following diagram maps the high-level CLI commands to the underlying service implementation and device-side targets, bridging natural language concepts to concrete code entities.

**Natural Language Space to Code Entity Space: Crash Management**
```mermaid
graph TB
    subgraph "CLI Layer (pymobiledevice3/cli/crash.py)"
        CrashCLI["InjectingTyper(name='crash')"]
    end
    
    subgraph "Service Layer (pymobiledevice3/services/crash_reports.py)"
        CrashMgrEntity["CrashReportsManager"]
        CrashShellEntity["CrashReportsShell"]
    end
    
    subgraph "Dependencies"
        AFCEntity["AfcService"]
        CrashMoverEntity["LockdownService"]
        NotifProxyEntity["NotificationProxyService"]
        OsTraceEntity["OsTraceService"]
        PyCREntity["get_crash_report_from_buf"]
    end
    
    subgraph "iOS Device Paths"
        CrashDir["/var/mobile/Library/Logs/CrashReports"]
        SysdiagnoseDir["DiagnosticLogs/sysdiagnose"]
    end
    
    CrashCLI -->|"uses"| CrashMgrEntity
    CrashCLI -->|"uses"| CrashShellEntity
    CrashMgrEntity -->|"wraps"| AFCEntity
    CrashMgrEntity -->|"starts"| CrashMoverEntity
    CrashMgrEntity -->|"monitors"| NotifProxyEntity
    CrashMgrEntity -->|"streams"| OsTraceEntity
    CrashMgrEntity -->|"parses"| PyCREntity
    CrashShellEntity -->|"uses"| AFCEntity
    
    AFCEntity -->|"accesses"| CrashDir
    AFCEntity -->|"accesses"| SysdiagnoseDir
    CrashMoverEntity -->|"moves logs"| CrashDir
    NotifProxyEntity -->|"signals"| SysdiagnoseDir
    OsTraceEntity -->|"events"| CrashDir
```

Sources: [pymobiledevice3/services/crash_reports.py:46-76](), [pymobiledevice3/cli/crash.py:22-26](), [pymobiledevice3/services/crash_reports.py:421-436]()

### Service Names and Initialization

The `CrashReportsManager` selects different AFC and lockdown service names depending on whether the connection is established via a standard USB/Wi-Fi `LockdownClient` or a Remote Service Discovery (RSD) provider on iOS 17+:

| Connection Type | Copy Mobile Service Name | Crash Mover Service Name |
|----------------|--------------------------|--------------------------|
| USB/Wi-Fi (`LockdownClient`) | `com.apple.crashreportcopymobile` | `com.apple.crashreportmover` |
| Remote/RSD (`LockdownServiceProvider`) | `com.apple.crashreportcopymobile.shim.remote` | `com.apple.crashreportmover.shim.remote` |

The manager initializes with automatic service name resolution in `__init__()` [pymobiledevice3/services/crash_reports.py:65-76](). It must be used as an asynchronous context manager (`async with`) [pymobiledevice3/services/crash_reports.py:81-98]() to ensure proper cleanup of the underlying AFC socket via `aclose()` [pymobiledevice3/services/crash_reports.py:100-102]().

Sources: [pymobiledevice3/services/crash_reports.py:56-76](), [pymobiledevice3/services/crash_reports.py:81-102]()

## Core Operations

### Directory Listing

The `ls()` method lists files and folders within the crash report directory by calling `self.afc.dirlist(path, depth)` and stripping the root entry [pymobiledevice3/services/crash_reports.py:129-140]().

Sources: [pymobiledevice3/services/crash_reports.py:129-140](), [pymobiledevice3/cli/crash.py:155-170]()

### Parsing and Filtering

The manager supports parsing `.ips` crash logs into structured objects using `pycrashreport`:

*   **`parse(path)`**: Fetches file contents using `self.afc.get_file_contents(path)` and parses them via `get_crash_report_from_buf()` [pymobiledevice3/services/crash_reports.py:141-150]().
*   **`parse_latest(path, match, match_insensitive, count)`**: Scans the top-level directory entries, filters regular files by basename regular expressions, sorts results by modification time (`st_mtime`, newest first), and parses up to `count` reports [pymobiledevice3/services/crash_reports.py:151-210]().

Sources: [pymobiledevice3/services/crash_reports.py:141-210](), [pymobiledevice3/cli/crash.py:50-103]()

### Pulling Crash Reports

The `pull()` method downloads files and directories from the device, applying optional regex filtering and removal flags:

**Crash Pull Execution Flow**
```mermaid
graph TB
    pull["CrashReportsManager.pull"] --> compile["Compile regex if match provided"]
    compile --> afcpull["AfcService.pull"]
    afcpull --> callback["_callback"]
    callback --> log["Log transfer progress"]
    log --> erase_check{"erase == True?"}
    erase_check -->|Yes| rm["afc.rm_single"]
    erase_check -->|No| done["Done"]
    rm --> done
```

Sources: [pymobiledevice3/services/crash_reports.py:212-236](), [pymobiledevice3/cli/crash.py:104-130]()

### Clearing and Flushing

*   **`clear(path)`**: Iterates through immediate children and removes them recursively using `self.afc.rm(filename, force=True)` [pymobiledevice3/services/crash_reports.py:104-117](). It specifically tolerates failure to remove `/com.apple.appstored` because the operating system immediately recreates this directory [pymobiledevice3/services/crash_reports.py:119-127]().
*   **`flush()`**: Connects to the `com.apple.crashreportmover` service (`self.crash_mover_service_name`), which signals the device daemon to flush pending crash logs from internal buffers into the accessible `CrashReports` directory [pymobiledevice3/services/crash_reports.py:284-288]().

Sources: [pymobiledevice3/services/crash_reports.py:104-127](), [pymobiledevice3/services/crash_reports.py:284-288](), [pymobiledevice3/cli/crash.py:29-49](), [pymobiledevice3/cli/crash.py:171-178]()

## Crash Monitoring

### Real-Time Crash Watching

The `watch()` method connects to `OsTraceService` to monitor system logs in real time for new crash report creation events, reading and yielding the parsed or raw crash report contents [pymobiledevice3/services/crash_reports.py:290-328]().

**Real-Time Crash Watching Flow**
```mermaid
graph TB
    watch["CrashReportsManager.watch"] --> syslog["OsTraceService.syslog"]
    syslog --> filter1{"Check filename and message"}
    filter1 -->|No| syslog
    filter1 -->|Yes| extract["Extract filename"]
    extract --> ext_check{"Extension valid?"}
    ext_check -->|No| syslog
    ext_check -->|Yes| read_loop["Retry loop"]
    read_loop --> read["afc.get_file_contents"]
    read --> parse["get_crash_report_from_buf"]
    parse --> name_check{"Name filter matches?"}
    name_check -->|No| syslog
    name_check -->|Yes| raw_check{"raw == True?"}
    raw_check -->|Yes| yield_raw["Yield raw string"]
    raw_check -->|No| yield_parsed["Yield parsed object"]
    yield_raw --> syslog
    yield_parsed --> syslog
```

Sources: [pymobiledevice3/services/crash_reports.py:290-328](), [pymobiledevice3/cli/crash.py:179-210]()

## Sysdiagnose Archive Retrieval

### Sysdiagnose Collection Flow

The `get_new_sysdiagnose()` method orchestrates sysdiagnose archive acquisition by scanning for temporary files under `DiagnosticLogs/sysdiagnose`, waiting for completion notifications via `NotificationProxyService`, and pulling the final archive [pymobiledevice3/services/crash_reports.py:330-418]().

**Sysdiagnose Collection Flow**
```mermaid
graph TB
    start["CrashReportsManager.get_new_sysdiagnose"] --> find["_get_new_sysdiagnose_filename"]
    find --> search_loop["Search loop"]
    search_loop --> listdir["afc.dirlist"]
    listdir --> check_inprog{"Find IN_PROGRESS_*"}
    check_inprog -->|No| timeout1{"Timeout?"}
    timeout1 -->|Yes| raise1["Raise SysdiagnoseTimeoutError"]
    timeout1 -->|No| search_loop
    check_inprog -->|Yes| check_age{"Age valid?"}
    check_age -->|No| exclude["Exclude old file"]
    exclude --> search_loop
    check_age -->|Yes| found["Return filename"]
    found --> wait["_wait_for_sysdiagnose_to_finish"]
    wait --> notify["NotificationProxyService"]
    notify --> register["Register listener"]
    register --> listen["Listen for notification"]
    listen --> event{"Event received?"}
    event -->|No| timeout2{"Timeout?"}
    timeout2 -->|Yes| raise2["Raise SysdiagnoseTimeoutError"]
    timeout2 -->|No| listen
    event -->|Yes| delay["Sleep delay"]
    delay --> pull["pull archive"]
    pull --> done["Done"]
```

Sources: [pymobiledevice3/services/crash_reports.py:330-418](), [pymobiledevice3/cli/crash.py:212-226]()

## Interactive Shell

### CrashReportsShell

The `CrashReportsShell` class extends `AfcShell` with crash-specific interactive commands, wrapping `CrashReportsManager` operations [pymobiledevice3/services/crash_reports.py:421-436]().

| Command | Description | Implementation |
|---------|-------------|----------------|
| `parse <file>` | Parse and display a crash report using `pycrashreport` | `_do_parse()` |
| `clear` | Clear all crash reports | `_do_clear()` |
| All AFC commands | Standard directory and file browsing operations | Inherited from `AfcShell` |

Sources: [pymobiledevice3/services/crash_reports.py:421-436](), [pymobiledevice3/cli/crash.py:131-135]()

## CLI Command Reference

### Command-to-Method Mapping

**CLI Command Space to Service Method Space**
```mermaid
graph LR
    subgraph "CLI Commands (pymobiledevice3/cli/crash.py)"
        clear_cmd["crash_clear"]
        pull_cmd["crash_pull"]
        shell_cmd["crash_shell"]
        ls_cmd["crash_ls"]
        flush_cmd["crash_mover_flush"]
        watch_cmd["crash_watch"]
        parse_cmd["crash_parse"]
        parse_latest_cmd["crash_parse_latest"]
    end
    
    subgraph "CrashReportsManager (crash_reports.py)"
        flush_meth["flush"]
        clear_meth["clear"]
        pull_meth["pull"]
        ls_meth["ls"]
        watch_meth["watch"]
        parse_meth["parse"]
        parse_latest_meth["parse_latest"]
    end
    
    subgraph "Shell Implementation"
        shell_class["CrashReportsShell"]
    end
    
    clear_cmd -->|"calls"| flush_meth
    clear_cmd -->|"calls"| clear_meth
    pull_cmd -->|"calls"| pull_meth
    shell_cmd -->|"spawns"| shell_class
    ls_cmd -->|"calls"| ls_meth
    flush_cmd -->|"calls"| flush_meth
    watch_cmd -->|"calls"| watch_meth
    parse_cmd -->|"calls"| parse_meth
    parse_latest_cmd -->|"calls"| parse_latest_meth
```

Sources: [pymobiledevice3/cli/crash.py:29-210]()

## Exception Handling

The crash reports subsystem handles and raises several specialized exceptions:

| Exception | Condition | Source |
|-----------|-----------|--------|
| `AfcException` | General AFC protocol or file operation error | [pymobiledevice3/services/crash_reports.py:17]() |
| `AfcFileNotFoundError` | Target file or directory not found during watch/retry loops | [pymobiledevice3/services/crash_reports.py:18]() |
| `SysdiagnoseTimeoutError` | Timeout exceeded while waiting for sysdiagnose generation | [pymobiledevice3/services/crash_reports.py:21]() |
| `NotificationTimeoutError` | Timeout during notification proxy event waits | [pymobiledevice3/services/crash_reports.py:19]() |
| `JSONDecodeError` | Crash report decoding failure due to malformed or incomplete buffer | [pymobiledevice3/services/crash_reports.py:7]() |

Sources: [pymobiledevice3/services/crash_reports.py:7-22](), [pymobiledevice3/services/crash_reports.py:320-322](), [pymobiledevice3/services/crash_reports.py:369-381](), [pymobiledevice3/services/crash_reports.py:413-414]()

---

# Page: Sysdiagnose Collection

# Sysdiagnose Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/cli/afc.py](pymobiledevice3/cli/afc.py)
- [pymobiledevice3/cli/crash.py](pymobiledevice3/cli/crash.py)
- [pymobiledevice3/cli/notification.py](pymobiledevice3/cli/notification.py)
- [pymobiledevice3/services/afc.py](pymobiledevice3/services/afc.py)
- [pymobiledevice3/services/crash_reports.py](pymobiledevice3/services/crash_reports.py)
- [pymobiledevice3/services/notification_proxy.py](pymobiledevice3/services/notification_proxy.py)
- [tests/cli/test_notification_cli.py](tests/cli/test_notification_cli.py)
- [tests/services/test_notification_proxy_remote.py](tests/services/test_notification_proxy_remote.py)

</details>



## Purpose and Scope

This document details the sysdiagnose collection mechanisms implemented in PyMobileDevice3. A sysdiagnose is a comprehensive diagnostic archive generated by iOS containing system logs, crash data, profiling traces, and device state snapshots. 

The sysdiagnose collection pipeline coordinates user interaction detection, AFC file system monitoring for in-progress archives via `CrashReportsManager`, completion notification waiting via `NotificationProxyService`, and final archive retrieval using `AfcService`.

For related diagnostics and crash report handling, see [7.3 Crash Reports Management]() and [7.1 AFC Service and Protocol]().

Sources: [pymobiledevice3/services/crash_reports.py:1-103](), [pymobiledevice3/cli/crash.py:1-211]()

## Sysdiagnose Collection Workflow

Sysdiagnose collection bridges manual or automated triggers on the device with programmatic file detection and notification listening.

### Natural Language to Code Entity Space: Collection Sequence

The following sequence diagram maps the sysdiagnose collection process from physical triggers to the corresponding methods in `CrashReportsManager`, `AfcService`, and `NotificationProxyService`.

Title: "Sysdiagnose Collection Sequence"
```mermaid
sequenceDiagram
    participant User as "User"
    participant Device as "iOS Device"
    participant CLI as "crash_sysdiagnose (cli/crash.py)"
    participant Manager as "CrashReportsManager (services/crash_reports.py)"
    participant AFC as "AfcService (services/afc.py)"
    participant NotifProxy as "NotificationProxyService (services/notification_proxy.py)"

    User->>Device: "Trigger Sysdiagnose Combination"
    Device->>Device: "Initialize sysdiagnose daemon"
    Device->>AFC: "Create IN_PROGRESS_*.tmp file"
    
    CLI->>Manager: "get_new_sysdiagnose(out, erase, timeout)"
    Manager->>Manager: "_get_new_sysdiagnose_filename(end_time)"
    
    loop "Poll Directory"
        Manager->>AFC: "dirlist(SYSDIAGNOSE_DIR)"
        AFC-->>Manager: "filename list"
        Manager->>Manager: "Check IN_PROGRESS_*.tmp or .tar.gz"
        Manager->>AFC: "stat(file) verify TTL age"
    end
    
    Manager-->>CLI: "sysdiagnose_filename identified"
    
    Manager->>Manager: "_wait_for_sysdiagnose_to_finish(timeout)"
    Manager->>NotifProxy: "notify_register_dispatch('com.apple.sysdiagnose.sysdiagnoseStopped')"
    
    Device->>Device: "Finalize archive compression"
    Device->>NotifProxy: "com.apple.sysdiagnose.sysdiagnoseStopped"
    NotifProxy-->>Manager: "receive_notification() event"
    
    Manager->>Manager: "asyncio.sleep(IOS17_SYSDIAGNOSE_DELAY)"
    
    Manager->>AFC: "pull(sysdiagnose_filename, out)"
    AFC-->>Manager: "Stream archive data"
    
    alt "erase=True"
        Manager->>AFC: "rm(sysdiagnose_filename)"
    end
    
    Manager-->>CLI: "Retrieval Complete"
```

Sources: [pymobiledevice3/services/crash_reports.py:46-103](), [pymobiledevice3/cli/crash.py:1-211](), [pymobiledevice3/services/afc.py:1-120]()

## Core Components and Configuration

### CrashReportsManager

The `CrashReportsManager` class encapsulates interactions with the crash report and diagnostic collection daemons. It dynamically selects between standard lockdown service names and Remote Service Discovery (RSD) shims depending on the provided `LockdownServiceProvider` instance.

| Component | Description | Code Reference |
|-----------|-------------|----------------|
| **USB Copy-Mobile Service** | Standard lockdown service for crash report AFC access | `com.apple.crashreportcopymobile` [pymobiledevice3/services/crash_reports.py:56]() |
| **RSD Copy-Mobile Service** | Remote tunneling shim for iOS 17+ RSD connections | `com.apple.crashreportcopymobile.shim.remote` [pymobiledevice3/services/crash_reports.py:57]() |
| **AFC Integration** | Underlying file system client for diagnostic paths | `AfcService` [pymobiledevice3/services/crash_reports.py:76]() |

Sources: [pymobiledevice3/services/crash_reports.py:46-76]()

### Configuration Constants

Sysdiagnose monitoring relies on specific timeout boundaries, directory paths, and file extensions defined in the crash service module.

| Constant Name | Value | Role |
|---------------|-------|------|
| `SYSDIAGNOSE_DIR` | `"DiagnosticLogs/sysdiagnose"` | Target remote directory containing archives [pymobiledevice3/services/crash_reports.py:39]() |
| `SYSDIAGNOSE_IN_PROGRESS_MAX_TTL_SECS` | `600` | Maximum age threshold (10 minutes) for valid in-progress temp files [pymobiledevice3/services/crash_reports.py:40]() |
| `IOS17_SYSDIAGNOSE_DELAY` | `3` | Post-completion sleep duration (seconds) required on iOS 17+ before pulling archives [pymobiledevice3/services/crash_reports.py:43]() |
| `IN_PROGRESS_SYSDIAGNOSE_EXTENSIONS` | `[".tmp", ".tar.gz"]` | File extensions indicating an ongoing sysdiagnose session [pymobiledevice3/services/crash_reports.py:63]() |

Sources: [pymobiledevice3/services/crash_reports.py:38-63]()

## In-Progress File Detection

When sysdiagnose starts, the device creates a temporary file prefixed with `IN_PROGRESS_` under `DiagnosticLogs/sysdiagnose`. `CrashReportsManager._get_new_sysdiagnose_filename()` polls this directory until a matching active file is found or a timeout occurs.

Title: "Detection Logic Flow"
```mermaid
flowchart TD
    Start["_get_new_sysdiagnose_filename(end_time)"]
    Start --> Init["sysdiagnose_filename = None<br/>excluded_temp_files = []"]
    Init --> Loop{{"while sysdiagnose_filename is None"}}
    
    Loop --> ListDir["afc.dirlist(SYSDIAGNOSE_DIR)"]
    ListDir --> CheckFiles{{"for filename in dir"}}
    
    CheckFiles --> CheckExcluded["filename not in<br/>excluded_temp_files?"]
    CheckExcluded -->|No| CheckFiles
    CheckExcluded -->|Yes| CheckInProgress{"'IN_PROGRESS_'<br/>in filename?"}
    
    CheckInProgress -->|No| CheckFiles
    CheckInProgress -->|Yes| CheckExt{{"for ext in<br/>IN_PROGRESS_SYSDIAGNOSE_EXTENSIONS"}}
    
    CheckExt --> MatchExt["filename.endswith(ext)?"]
    MatchExt -->|No| CheckExt
    MatchExt -->|Yes| GetAge["delta = device_time - file_mtime"]
    
    GetAge --> CheckAge["delta < SYSDIAGNOSE_IN_PROGRESS_MAX_TTL_SECS?"]
    CheckAge -->|Yes| ParseName["Parse filename:<br/>remove 'IN_PROGRESS_'<br/>remove extension<br/>add '.tar.gz'"]
    ParseName --> Return["return sysdiagnose_filename"]
    
    CheckAge -->|No| Exclude["Add to excluded_temp_files<br/>Log warning"]
    Exclude --> CheckFiles
    
    CheckFiles -->|"End of files"| CheckTimeout["_check_timeout(end_time)?"]
    CheckTimeout -->|Yes| Error["raise SysdiagnoseTimeoutError"]
    CheckTimeout -->|No| Sleep["asyncio.sleep(0.1)"]
    Sleep --> Loop
```

Sources: [pymobiledevice3/services/crash_reports.py:38-76](), [pymobiledevice3/services/crash_reports.py:137-140]()

## Completion Notification Handling

Once the in-progress file is located, monitoring shifts to `NotificationProxyService` to intercept the termination signal broadcast by the device OS.

Title: "Completion Notification Logic"
```mermaid
flowchart LR
    Start["_wait_for_sysdiagnose_to_finish(end_time)"]
    Start --> CreateService["NotificationProxyService(lockdown, timeout=end_time)"]
    CreateService --> Register["notify_register_dispatch(<br/>'com.apple.sysdiagnose.sysdiagnoseStopped')"]
    
    Register --> ReceiveLoop{{"async for event in<br/>receive_notification()"}}
    ReceiveLoop --> CheckName["event['Name'] ==<br/>'com.apple.sysdiagnose.sysdiagnoseStopped'?"]
    
    CheckName -->|No| ReceiveLoop
    CheckName -->|Yes| Log["logger.debug(event)"]
    Log --> Delay["asyncio.sleep(IOS17_SYSDIAGNOSE_DELAY)"]
    Delay --> Break["break"]
    
    ReceiveLoop -->|"Timeout"| TimeoutError["raise NotificationTimeoutError"]
    TimeoutError --> Wrapped["raise SysdiagnoseTimeoutError"]
```

Sources: [pymobiledevice3/services/notification_proxy.py:13-93](), [pymobiledevice3/services/crash_reports.py:43-45]()

### Notification Parameters

*   **Notification Name:** `com.apple.sysdiagnose.sysdiagnoseStopped`
*   **Service Class:** `NotificationProxyService` [pymobiledevice3/services/notification_proxy.py:13]()
*   **Dispatch Method:** `notify_register_dispatch()` [pymobiledevice3/services/notification_proxy.py:66]()

Sources: [pymobiledevice3/services/notification_proxy.py:13-93](), [pymobiledevice3/services/crash_reports.py:43-45]()

## File Retrieval and CLI Integration

Following completion of the sysdiagnose run and expiration of the mandatory `IOS17_SYSDIAGNOSE_DELAY`, `AfcService.pull()` downloads the resulting tarball archive to the host machine. Chunked binary reading prevents memory exhaustion on large diagnostic packages.

Sources: [pymobiledevice3/services/afc.py:76-78](), [pymobiledevice3/services/crash_reports.py:100-118]()

## Exception Hierarchy

Sysdiagnose operations utilize specialized error types to distinguish network, timeout, and file system failures:

*   **`SysdiagnoseTimeoutError`**: Raised when collection or notification waiting exceeds allotted timeouts [pymobiledevice3/exceptions.py:21]().
*   **`NotificationTimeoutError`**: Raised by `NotificationProxyService` when notification streams time out [pymobiledevice3/exceptions.py:19]().
*   **`AfcException`**: Raised during AFC directory listing or file pull failures [pymobiledevice3/exceptions.py:17]().

Sources: [pymobiledevice3/exceptions.py:16-22](), [pymobiledevice3/services/crash_reports.py:16-22]()

---

# Page: Application Management and House Arrest

# Application Management and House Arrest

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/cli/apps.py](pymobiledevice3/cli/apps.py)
- [pymobiledevice3/cli/processes.py](pymobiledevice3/cli/processes.py)
- [pymobiledevice3/cli/provision.py](pymobiledevice3/cli/provision.py)
- [pymobiledevice3/services/file_relay.py](pymobiledevice3/services/file_relay.py)
- [pymobiledevice3/services/house_arrest.py](pymobiledevice3/services/house_arrest.py)
- [pymobiledevice3/services/installation_proxy.py](pymobiledevice3/services/installation_proxy.py)
- [pymobiledevice3/services/misagent.py](pymobiledevice3/services/misagent.py)
- [tests/cli/test_processes.py](tests/cli/test_processes.py)
- [tests/services/test_apps.py](tests/services/test_apps.py)

</details>



## Purpose and Scope
This section documents the subsystem responsible for application lifecycle management, sandbox container access, install coordination, and provisioning profile management in PyMobileDevice3. It covers the `InstallationProxyService` for app installation and removal [pymobiledevice3/services/installation_proxy.py:73-162](), `HouseArrestService` for sandboxed container file manipulation [pymobiledevice3/services/house_arrest.py:12-91](), `InstallCoordinationProxyService` for querying LaunchServices records over RemoteXPC, `MisagentService` for provisioning profiles [pymobiledevice3/services/misagent.py:24-93](), and their associated CLI commands in `pymobiledevice3/cli/apps.py` [pymobiledevice3/cli/apps.py:1-193]() and `pymobiledevice3/cli/provision.py` [pymobiledevice3/cli/provision.py:1-64]().

---

## 7.5.1 Installation Proxy Service

The `InstallationProxyService` class manages application installation, uninstallation, upgrading, and metadata queries by interfacing with the device's application database via lockdown or Remote Service Discovery (RSD) [pymobiledevice3/services/installation_proxy.py:73-91]().

### Service Resolution and Architecture
Depending on the connection type, `InstallationProxyService` selects either the traditional lockdown service name or its remote shim variant:
- USB/Lockdown: `com.apple.mobile.installation_proxy` [pymobiledevice3/services/installation_proxy.py:83-83]()
- iOS 17+ RSD: `com.apple.mobile.installation_proxy.shim.remote` [pymobiledevice3/services/installation_proxy.py:84-84]()

```mermaid
graph TD
    UserCLI["pymobiledevice3.cli.apps"] --> IPS["InstallationProxyService"]
    IPS -->|Lockdown| USBService["com.apple.mobile.installation_proxy"]
    IPS -->|RSD Tunnel| RSDService["com.apple.mobile.installation_proxy.shim.remote"]
    USBService --> DeviceDaemon["installd"]
    RSDService --> DeviceDaemon
```
Sources: [pymobiledevice3/cli/apps.py:1-193](), [pymobiledevice3/services/installation_proxy.py:73-91]()

### Core Methods and Progress Handling
- `get_apps(...)`: Queries installed applications filtered by type (`System`, `User`, `Hidden`, `Any`) with optional size calculation [pymobiledevice3/cli/apps.py:32-60]().
- `_watch_completion(...)`: Consumes stream responses from the device service, tracking `PercentComplete` and raising `AppInstallError` if a non-zero error code or failed status is returned [pymobiledevice3/services/installation_proxy.py:92-110]().
- `send_cmd_for_bundle_identifier(...)`: Dispatches commands like `Archive` or `Uninstall` targeting a specific bundle identifier [pymobiledevice3/services/installation_proxy.py:111-143]().
- `install_from_local(...)` / `upgrade(...)`: Packages local `.ipa`, `.ipcc`, or app directories for staging and installation [pymobiledevice3/services/installation_proxy.py:144-162]().

Sources: [pymobiledevice3/services/installation_proxy.py:1-163](), [pymobiledevice3/cli/apps.py:32-103]()

---

## 7.5.2 House Arrest Sandbox Access

The `HouseArrestService` class extends `AfcService` to provide sandboxed access to an installed application's container [pymobiledevice3/services/house_arrest.py:12-36]().

### Container Vending Mechanics
Because iOS sandboxing isolates application data directories, the `com.apple.mobile.house_arrest` (or `com.apple.mobile.house_arrest.shim.remote` over RSD) service must be commanded to vend a specific bundle ID's sandbox [pymobiledevice3/services/house_arrest.py:28-36]().

```mermaid
graph TD
    AppCli["pymobiledevice3.cli.apps"] --> HouseArrest["HouseArrestService.create()"]
    HouseArrest -->|SendVendCommand| VendLogic{"Vend Mode?"}
    VendLogic -->|VendDocuments| DocSubtree["VendDocuments (/Documents)"]
    VendLogic -->|VendContainer| FullContainer["VendContainer (/)"]
    DocSubtree --> AfcProtocol["AfcService / AfcShell"]
    FullContainer --> AfcProtocol
```
Sources: [pymobiledevice3/cli/apps.py:105-186](), [pymobiledevice3/services/house_arrest.py:38-91]()

### Key Methods
- `HouseArrestService.create(...)`: Factory method that instantiates the service and immediately issues either `VendContainer` (`VEND_CONTAINER`) or `VendDocuments` (`VEND_DOCUMENTS`) for the requested `bundle_id` [pymobiledevice3/services/house_arrest.py:38-64](). Raises `AppNotInstalledError` if the bundle ID is missing [pymobiledevice3/services/house_arrest.py:79-80]().
- `send_command(...)`: Sends the plist payload `{"Command": cmd, "Identifier": bundle_id}` [pymobiledevice3/services/house_arrest.py:66-83]().
- `shell()`: Launches an interactive `AfcShell` rooted at the container or its `Documents` folder [pymobiledevice3/services/house_arrest.py:84-91]().

Sources: [pymobiledevice3/services/house_arrest.py:1-91](), [pymobiledevice3/cli/apps.py:105-186]()

---

## 7.5.3 Install Coordination Proxy

The `InstallCoordinationProxyService` class queries LaunchServices install records via RemoteXPC on iOS 17+ devices.

### Protocol Details and Version Gates
Unlike lockdown services, remote install coordination requires strict request version headers:
- Request version and protocol version gates must be satisfied or the daemon silently drops the connection and tears it down without a response.

### URL Encoding & Record Querying
- URL encoding/decoding handles CoreFoundation NSURL serialization into XPC dictionaries.
- `query(bundle_identifier)` sends an `InstallRecord` query request and returns an `InstallRecord` dataclass containing database metadata and install paths [pymobiledevice3/cli/apps.py:188-193]().

Sources: [pymobiledevice3/cli/apps.py:188-193]()

---

## 7.5.4 Provisioning Profile Management

The `MisagentService` class manages provisioning profile installation, removal, and enumeration via the `com.apple.misagent` (or `com.apple.misagent.shim.remote`) service [pymobiledevice3/services/misagent.py:24-44]().

### Classes and Operations
- `ProvisioningProfile`: Parses raw `.mobileprovision` bytes, extracting the embedded plist payload between `<?xml` and `</plist>` [pymobiledevice3/services/misagent.py:10-22]().
- `MisagentService.install(plist)`: Sends `MessageType: Install` with `ProfileType: Provisioning` [pymobiledevice3/services/misagent.py:45-62]().
- `MisagentService.remove(profile_id)`: Deletes an installed profile by its UUID [pymobiledevice3/services/misagent.py:64-80]().
- `MisagentService.copy_all()`: Returns a list of all installed `ProvisioningProfile` instances [pymobiledevice3/services/misagent.py:82-93]().

Sources: [pymobiledevice3/services/misagent.py:1-93]()

---

## 7.5.5 Apps and Provisioning CLI Interface

The CLI groups `apps` and `provision` expose these capabilities directly to operators using Typer and dependency injection (`ServiceProviderDep`) [pymobiledevice3/cli/apps.py:5-29](), [pymobiledevice3/cli/provision.py:6-18]().

```mermaid
graph TD
    UserCmd["pmd3 apps list / install / afc"] --> AppsModule["pymobiledevice3.cli.apps"]
    AppsModule -->|Installation| IPSDep["InstallationProxyService"]
    AppsModule -->|Sandbox| HAPDep["HouseArrestService"]
    AppsModule -->|Coordination| ICPDep["InstallCoordinationProxyService"]
    
    ProvCmd["pmd3 provision list / install"] --> ProvModule["pymobiledevice3.cli.provision"]
    ProvModule --> MisDep["MisagentService"]
```
Sources: [pymobiledevice3/cli/apps.py:1-193](), [pymobiledevice3/cli/provision.py:1-64]()

### Command Summary Table

| CLI Command Group | Subcommand | Underlying Service Class | Core Action |
| :--- | :--- | :--- | :--- |
| `apps` | `list` / `query` | `InstallationProxyService` [pymobiledevice3/services/installation_proxy.py:73-91]() | Retrieve app metadata and install states [pymobiledevice3/cli/apps.py:32-78]() |
| `apps` | `install` / `uninstall` | `InstallationProxyService` [pymobiledevice3/services/installation_proxy.py:73-91]() | Install local `.ipa` or remove by bundle ID [pymobiledevice3/cli/apps.py:81-103]() |
| `apps` | `afc` / `webdav` / `pull` / `push` / `rm` | `HouseArrestService` [pymobiledevice3/services/house_arrest.py:12-36]() | Interact with app sandbox container files [pymobiledevice3/cli/apps.py:105-186]() |
| `apps` | `install-record` | `InstallCoordinationProxyService` | Query LaunchServices install record [pymobiledevice3/cli/apps.py:188-193]() |
| `provision` | `install` / `remove` / `clear` / `list` / `dump` | `MisagentService` [pymobiledevice3/services/misagent.py:24-44]() | Manage `.mobileprovision` profiles on device [pymobiledevice3/cli/provision.py:21-64]() |

Sources: [pymobiledevice3/cli/apps.py:1-193](), [pymobiledevice3/cli/provision.py:1-64](), [pymobiledevice3/services/installation_proxy.py:73-91](), [pymobiledevice3/services/house_arrest.py:12-36](), [pymobiledevice3/services/misagent.py:24-44]()

---

# Page: Device Backup (mobilebackup2)

# Device Backup (mobilebackup2)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/troubleshooting.md](docs/guides/troubleshooting.md)
- [pymobiledevice3/cli/backup.py](pymobiledevice3/cli/backup.py)
- [pymobiledevice3/services/device_link.py](pymobiledevice3/services/device_link.py)
- [pymobiledevice3/services/mobilebackup2.py](pymobiledevice3/services/mobilebackup2.py)
- [tests/cli/test_backup_cli.py](tests/cli/test_backup_cli.py)
- [tests/services/test_backup2.py](tests/services/test_backup2.py)

</details>



## Purpose and Scope
This page documents the implementation of iOS device backup, restore, and encryption management within `pymobiledevice3`. The module relies on the `com.apple.mobile.backup2` lockdown service and the underlying **DeviceLink** protocol to orchestrate file transfers, metadata syncing, incremental delta computations, and selective payload extraction.

Sources: `pymobiledevice3/services/mobilebackup2.py` [pymobiledevice3/services/mobilebackup2.py:37-82](), `pymobiledevice3/services/device_link.py` [pymobiledevice3/services/device_link.py:106-170]()

---

## 1. Mobilebackup2Service Architecture
`Mobilebackup2Service` is the primary high-level service wrapper for interacting with the device backup engine. It extends `LockdownService` and negotiates communication channels supporting backup versions `2.0` and `2.1` [pymobiledevice3/services/mobilebackup2.py:37-41]().

Key capabilities exposed by `Mobilebackup2Service`:
* **Backup and Restore Execution**: Initiates full or incremental backups (`backup()`) and restores (`restore()`) [pymobiledevice3/services/mobilebackup2.py]() via `DeviceLink`.
* **Encryption Management**: Queries and modifies backup encryption states and passwords via `change_password()` and `get_will_encrypt()`.
* **Notification Integration**: Listens to iTunes synchronization and backup lifecycle notifications such as `NP_SYNC_WILL_START` and `NP_BACKUP_DOMAIN_CHANGED` [pymobiledevice3/services/mobilebackup2.py:55-62]().

Sources: `pymobiledevice3/services/mobilebackup2.py` [pymobiledevice3/services/mobilebackup2.py:37-82]()

---

## 2. The DeviceLink Protocol
The **DeviceLink** protocol (`DeviceLink`) manages the bidirectional state machine and message exchange protocol used during backup and restore sessions [pymobiledevice3/services/device_link.py:106]().

### Message Loop and Handlers
`DeviceLink.dl_loop()` runs an asynchronous command dispatch loop that interprets incoming device control messages [pymobiledevice3/services/device_link.py:141-170](). Handlers are mapped in `self._dl_handlers` to handle directory creation, file uploads, file downloads, item moves, item removals, and disk space queries [pymobiledevice3/services/device_link.py:123-133]().

Diagram: DeviceLink Message Loop Architecture

```mermaid
graph TD
    subgraph "Code Entity Space"
        DeviceLink["DeviceLink"] --> dl_loop["dl_loop()"]
        dl_loop --> _dl_handlers["_dl_handlers"]
        _dl_handlers --> upload_files["upload_files()"]
        _dl_handlers --> download_files["download_files()"]
        _dl_handlers --> get_free_disk_space["get_free_disk_space()"]
    end
    subgraph "Natural Language Space"
        NL_MSG["Device Backup Command Message"] --> NL_LOOP["Async Message Dispatch"]
        NL_LOOP --> NL_EXEC["File and Directory Operations"]
    end
    NL_MSG -.-> DeviceLink
    NL_LOOP -.-> dl_loop
    NL_EXEC -.-> _dl_handlers
```

Sources: `pymobiledevice3/services/device_link.py` [pymobiledevice3/services/device_link.py:106-170]()

### Disk Space and Purge Management
The protocol queries host disk availability through `DLMessageGetFreeDiskSpace`. On macOS, `_darwin_important_available_capacity()` leverages the Objective-C runtime and `NSURLVolumeAvailableCapacityForImportantUsageKey` to query APFS purgeable space, preventing false-positive `NotEnoughDiskSpaceError` exceptions [pymobiledevice3/services/device_link.py:51-104]() due to local Time Machine snapshots or evictable cloud items.

Sources: `pymobiledevice3/services/device_link.py` [pymobiledevice3/services/device_link.py:51-170]()

---

## 3. Backup Filtering and Presets
`pymobiledevice3` supports granular backup filtering via preset categories and regular expressions [pymobiledevice3/services/mobilebackup2.py:84-170]().

### Backup Selection Rules
`BackupSelection` defines preset groups such as `SMS`, `CONTACTS`, `CALL_HISTORY`, `BOOKMARKS`, `MESSAGES`, and `WHATSAPP` [pymobiledevice3/services/mobilebackup2.py:127-136](). Each preset maps to a collection of `BackupSelectionRule` instances specifying target domains and relative paths (with optional recursive matching) [pymobiledevice3/services/mobilebackup2.py:85-111]().

| Preset Name | Target Domains | Relative Paths / Patterns |
| :--- | :--- | :--- |
| `SMS` | `HomeDomain` | `Library/SMS/sms.db` [pymobiledevice3/services/mobilebackup2.py:161]() |
| `CONTACTS` | `HomeDomain` | `Library/AddressBook/AddressBook.sqlitedb` [pymobiledevice3/services/mobilebackup2.py:153-156]() |
| `MESSAGES` | `HomeDomain`, `MediaDomain` | `Library/SMS` (Recursive) [pymobiledevice3/services/mobilebackup2.py:158-160]() |
| `WHATSAPP` | `AppDomain-net.whatsapp.WhatsApp`, `AppDomainGroup-group.net.whatsapp.WhatsApp.shared` | `Documents/ChatStorage.sqlite`, `ChatStorage.sqlite` [pymobiledevice3/services/mobilebackup2.py:163-169]() |

Sources: `pymobiledevice3/services/mobilebackup2.py` [pymobiledevice3/services/mobilebackup2.py:84-170](), `tests/services/test_backup2.py` [tests/services/test_backup2.py:87-147]()

---

## 4. Backup, Restore, and Encryption CLI
The `backup2` CLI group, implemented with Typer in `pymobiledevice3/cli/backup.py`, exposes commands for creating backups, restoring states, and managing encryption passwords [pymobiledevice3/cli/backup.py:16-20]().

### CLI Command Architecture

Diagram: CLI Command Execution and Service Dispatch

```mermaid
graph TD
    subgraph "Code Entity Space"
        cli["pymobiledevice3/cli/backup.py"] --> backup["backup()"]
        cli --> restore["restore()"]
        backup --> Mobilebackup2Service["Mobilebackup2Service"]
        restore --> Mobilebackup2Service
        Mobilebackup2Service --> DeviceLink["DeviceLink"]
    end
    subgraph "Natural Language Space"
        NC_BK["CLI Backup Execution"] --> NC_API["Service Method Invocation"]
        NC_API --> NC_DL["Device Protocol Link"]
    end
    NC_BK -.-> cli
    NC_API -.-> Mobilebackup2Service
    NC_DL -.-> DeviceLink
```

Sources: `pymobiledevice3/cli/backup.py` [pymobiledevice3/cli/backup.py:16-213](), `pymobiledevice3/services/mobilebackup2.py` [pymobiledevice3/services/mobilebackup2.py:37]()

### Key CLI Options
* `--full`: Forces a full backup, ignoring existing local backup state [pymobiledevice3/cli/backup.py:100-109]().
* `--only`: Filters backup payloads using `BackupSelection` presets (e.g., `--only sms --only contacts`) [pymobiledevice3/cli/backup.py:64-70]().
* `--only-regex`: Restricts backup operations to files matching specified regular expression patterns [pymobiledevice3/cli/backup.py:72-79]().
* `--patch-manifest`: Cleans up and modifies `Manifest.db` entries corresponding to filtered-out payloads [pymobiledevice3/cli/backup.py:112-120]().
* `--unback`: Unpacks completed backups locally using `pyiosbackup` post-transfer [pymobiledevice3/cli/backup.py:123-131]().
* `--password`: Supplies backup passwords for encrypted backups or manifest patching [pymobiledevice3/cli/backup.py:41-48, 117]().

Sources: `pymobiledevice3/cli/backup.py` [pymobiledevice3/cli/backup.py:1-213](), `tests/cli/test_backup_cli.py` [tests/cli/test_backup_cli.py:1-110]()

---

# Page: Web Debugging and Automation

# Web Debugging and Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/cli/webinspector.py](pymobiledevice3/cli/webinspector.py)
- [pymobiledevice3/services/webinspector.py](pymobiledevice3/services/webinspector.py)
- [tests/services/test_webinspector.py](tests/services/test_webinspector.py)

</details>



This document provides a high-level overview of `pymobiledevice3`'s web debugging and automation capabilities, enabling interaction with Safari and WebViews running on iOS devices. These features allow developers to inspect web pages, execute JavaScript remotely, automate browser actions, and bridge to Chrome DevTools.

**Scope**: This is a parent page covering the overarching architecture of Safari and WebView inspection. For deep technical details, refer to the respective child pages:
- [WebInspector Service Architecture](#8.1)
- [Inspector Session and Protocol](#8.2)
- [JavaScript Shells and Evaluation](#8.3)
- [WebDriver and Automation API](#8.4)
- [Chrome DevTools Protocol (CDP) Server](#8.5)

---

## Prerequisites and Device Configuration

Web debugging and automation features require specific device settings to be enabled depending on the iOS version. Without these flags enabled on the device, connections will raise exceptions such as `WebInspectorNotEnabledError` or `RemoteAutomationNotEnabledError` [pymobiledevice3/cli/webinspector.py:31-38]().

| Feature | iOS Version | Settings Path |
|---------|-------------|---------------|
| Web Inspector | iOS < 18 | Settings → Safari → Advanced → Web Inspector |
| Web Inspector | iOS ≥ 18 | Settings → Apps → Safari → Advanced → Web Inspector |
| Remote Automation | iOS < 18 | Settings → Safari → Advanced → Remote Automation |
| Remote Automation | iOS ≥ 18 | Settings → Apps → Safari → Advanced → Remote Automation |

Sources: [pymobiledevice3/cli/webinspector.py:31-38](), [pymobiledevice3/cli/webinspector.py:162-169]()

---

## High-Level Architecture

The web debugging subsystem bridges client-side tooling (`WebDriver`, interactive REPL shells, CDP servers) with the device daemon `webinspectord` via the `com.apple.webinspector` lockdown service [pymobiledevice3/services/webinspector.py:18-25]().

Title: Web Debugging High-Level Architecture
```mermaid
graph TB
    subgraph "Client Entity Space"
        CLI["InjectingTyper cli<br/>[pymobiledevice3/cli/webinspector.py]"]
        WDriver["WebDriver<br/>[pymobiledevice3/services/web_protocol/driver.py]"]
        CDP["CDP Server<br/>[pymobiledevice3/services/web_protocol/cdp_server.py]"]
    end

    subgraph "Session Entity Space"
        AutoSession["AutomationSession<br/>[automation_session.py]"]
        InspSession["InspectorSession<br/>[inspector_session.py]"]
    end

    subgraph "Service Entity Space"
        Service["WebinspectorService<br/>[pymobiledevice3/services/webinspector.py]"]
    end

    subgraph "Device Daemon"
        Daemon["webinspectord"]
    end

    CLI --> Service
    CLI --> WDriver
    CLI --> CDP
    WDriver --> AutoSession
    CDP --> InspSession
    AutoSession --> Service
    InspSession --> Service
    Service --> Daemon
```

Sources: [pymobiledevice3/cli/webinspector.py:162-169](), [pymobiledevice3/services/webinspector.py:18-25](), [pymobiledevice3/services/web_protocol/driver.py:43-45](), [pymobiledevice3/services/web_protocol/inspector_session.py:44-44]()

---

## Target Resolution and Data Flow

Applications and inspectable web pages or JavaScript contexts are discovered dynamically by querying `webinspectord`. The service parses raw dictionaries into strongly typed `Application` and `Page` data structures [pymobiledevice3/services/webinspector.py:71-118]().

Title: WebInspector Target Resolution Flow
```mermaid
sequenceDiagram
    participant CLI as "InjectingTyper cli<br/>[pymobiledevice3/cli/webinspector.py]"
    participant Service as "WebinspectorService<br/>[pymobiledevice3/services/webinspector.py]"
    participant Page as "Page<br/>[pymobiledevice3/services/webinspector.py]"
    participant Daemon as "webinspectord"

    CLI->>Service: "get_open_pages()"
    Service->>Daemon: "_rpc_reportCurrentState"
    Daemon-->>Service: "Application and Page Dictionaries"
    Service->>Page: "Page.from_page_dictionary()"
    Page-->>Service: "Parsed Page Objects"
    Service-->>CLI: "Open Applications and Pages"
```

Sources: [pymobiledevice3/cli/webinspector.py:162-169](), [pymobiledevice3/services/webinspector.py:71-118]()

---

## 8.1. WebInspector Service Architecture

The core communication layer relies on `WebinspectorService`, which manages connection initialization, the background receiving-task multiplexer, WIR (Web Inspector Remote) selectors and arguments, session management, and application/page discovery [pymobiledevice3/services/webinspector.py:18-25](). 

For details, see [WebInspector Service Architecture](#8.1).

Sources: [pymobiledevice3/services/webinspector.py:18-25]()

---

## 8.2. Inspector Session and Protocol

The `InspectorSession` class provides a direct interface to target domains, handling message ID correlation, asynchronous event loops, and expression execution via runtime evaluation [pymobiledevice3/services/web_protocol/inspector_session.py:44-44]().

For details, see [Inspector Session and Protocol](#8.2).

Sources: [pymobiledevice3/services/web_protocol/inspector_session.py:44-44]()

---

## 8.3. JavaScript Shells and Evaluation

Interactive evaluation is supported through dedicated shells (`InspectorJsShell` and `AutomationJsShell`), which utilize object property descriptors, handle `InspectorEvaluateError`, and provide prompt completion for REPL workflows [pymobiledevice3/cli/webinspector.py:31-46]().

For details, see [JavaScript Shells and Evaluation](#8.3).

Sources: [pymobiledevice3/cli/webinspector.py:31-46]()

---

## 8.4. WebDriver and Automation API

For full browser automation, `pymobiledevice3` provides a Selenium-compatible WebDriver API (`WebDriver`, `By`, `Cookie`) backed by `AutomationSession` and WebDriverAgent integration [pymobiledevice3/services/web_protocol/driver.py:43-45]().

For details, see [WebDriver and Automation API](#8.4).

Sources: [pymobiledevice3/services/web_protocol/driver.py:43-45]()

---

## 8.5. Chrome DevTools Protocol (CDP) Server

The CDP server (`cdp_server`, `ProtocolTrace`) bridges iOS web inspection directly to standard Chromium debugging tools (such as `chrome://inspect`), exposing a local websocket interface [pymobiledevice3/services/web_protocol/cdp_server.py:41-45]().

For details, see [Chrome DevTools Protocol (CDP) Server](#8.5).

Sources: [pymobiledevice3/services/web_protocol/cdp_server.py:41-45]()

---

# Page: WebInspector Service Architecture

# WebInspector Service Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/cli/webinspector.py](pymobiledevice3/cli/webinspector.py)
- [pymobiledevice3/services/webinspector.py](pymobiledevice3/services/webinspector.py)
- [tests/services/test_webinspector.py](tests/services/test_webinspector.py)

</details>



This document describes the architecture of the WebInspector service (`WebinspectorService`), which provides Safari and WebView debugging capabilities through the Web Inspector Remote (WIR) protocol (`pymobiledevice3/services/webinspector.py`). The service enables JavaScript evaluation, DOM inspection, automation (WebDriver-style), and Chrome DevTools Protocol (CDP) integration.

---

## Service Components Overview

The WebInspector service consists of three primary layers: the core service connection (`WebinspectorService`), application/page state tracking (`Application`, `Page`), and session management (`InspectorSession`, `AutomationSession`).

### Component Relationship Diagram
This diagram bridges the natural language concepts of "Inspecting" and "Automating" to the specific code entities in `pymobiledevice3`.

```mermaid
graph TB
    subgraph "CLI Layer"
        CLI["webinspector CLI<br/>(pymobiledevice3/cli/webinspector.py)"]
    end
    
    subgraph "Service Layer"
        WebInspector["WebinspectorService<br/>(pymobiledevice3/services/webinspector.py)"]
        ServiceConn["ServiceConnection<br/>(service_connection.py)"]
    end
    
    subgraph "Session Management"
        SessionProtocol["SessionProtocol<br/>(pymobiledevice3/services/web_protocol/session_protocol.py)"]
        InspectorSession["InspectorSession<br/>(pymobiledevice3/services/web_protocol/inspector_session.py)"]
        AutomationSession["AutomationSession<br/>(pymobiledevice3/services/web_protocol/automation_session.py)"]
    end
    
    subgraph "Application Entities"
        Application["Application<br/>(pymobiledevice3/services/webinspector.py)"]
        Page["Page<br/>(pymobiledevice3/services/webinspector.py)"]
        ApplicationPage["ApplicationPage<br/>(pymobiledevice3/services/webinspector.py)"]
    end
    
    subgraph "Protocol Handlers"
        WIRProtocol["WIR Message Handlers<br/>_rpc_* methods"]
        RuntimeEvaluate["Runtime.evaluate<br/>JS Execution"]
        TargetCommands["Target.* Commands<br/>Multi-page support"]
    end
    
    CLI --> WebInspector
    WebInspector --> ServiceConn
    WebInspector --> Application
    WebInspector --> Page
    WebInspector --> SessionProtocol
    
    SessionProtocol --> InspectorSession
    SessionProtocol --> AutomationSession
    
    InspectorSession --> RuntimeEvaluate
    InspectorSession --> TargetCommands
    
    WebInspector --> WIRProtocol
    WIRProtocol --> Application
    WIRProtocol --> Page
```

Sources:
- [pymobiledevice3/cli/webinspector.py:162-169]()
- [pymobiledevice3/services/webinspector.py:70-149]()

---

## WebinspectorService Class and Connection Lifecycle

The `WebinspectorService` class manages communication with the device's `com.apple.webinspector` service (or `com.apple.webinspector.shim.remote` for Remote Service Discovery connections) [pymobiledevice3/services/webinspector.py:18-20](). It inherits from `LockdownService` to handle connection lifecycle and lazy initialization.

### Connection Sequence Diagram

```mermaid
sequenceDiagram
    participant CLI as CLI Layer
    participant Service as WebinspectorService
    participant Lockdown as LockdownServiceProvider
    participant Device as webinspectord
    
    CLI->>Service: "__init__(lockdown)"
    Service->>Service: "Generate connection_id (UUID)"
    
    CLI->>Service: "connect()"
    Service->>Lockdown: "start_lockdown_service(service_name)"
    Lockdown-->>Service: "ServiceConnection"
    
    Service->>Device: "_rpc_reportIdentifier: {connection_id}"
    Device->>Service: "_rpc_reportCurrentState: {state}"
    Service->>Service: "_handle_report_current_state()"
    
    Service->>Service: "Create _recv_task (background multiplexer)"
    Service-->>CLI: "Connected"
    
    CLI->>Service: "close()"
    Service->>Service: "Cancel _recv_task"
    Service->>Lockdown: "service.close()"
```

Sources:
- [pymobiledevice3/services/webinspector.py:18-32]()
- [pymobiledevice3/cli/webinspector.py:210-217]()

---

## Application and Page Management

The service tracks applications and their inspectable pages through the `Application` and `Page` dataclasses defined in `pymobiledevice3/services/webinspector.py`.

### Application Discovery Flow

```mermaid
sequenceDiagram
    participant Client as WebinspectorService
    participant Device as webinspectord
    
    Client->>Device: "_rpc_getConnectedApplications:"
    Device->>Client: "_rpc_reportConnectedApplicationList:"
    Client->>Client: "_handle_report_connected_application_list()"
    loop For each application
        Client->>Device: "_rpc_forwardGetListing: (app_id)"
        Device->>Client: "_rpc_applicationSentListing:"
        Client->>Client: "_handle_application_sent_listing()"
    end
```

Sources:
- [pymobiledevice3/services/webinspector.py:34-167]()
- [tests/services/test_webinspector.py:39-49]()

### Data Structures

**Application Dataclass** (`pymobiledevice3/services/webinspector.py`):
- `id_`: Application identifier (format: `PID:<pid>`) [pymobiledevice3/services/webinspector.py:123-123]()
- `bundle`: Bundle identifier (e.g., `com.apple.mobilesafari`) [pymobiledevice3/services/webinspector.py:124-124]()
- `pid`: Process ID extracted via `key_to_pid()` [pymobiledevice3/services/webinspector.py:34-36]()
- `name`: Display name [pymobiledevice3/services/webinspector.py:126-126]()
- `availability`: Automation availability status (`AutomationAvailability`) [pymobiledevice3/services/webinspector.py:127-127]()
- `icon`: Process icon as PNG bytes (`WIRApplicationIconKey`) [pymobiledevice3/services/webinspector.py:134-134]()

**Page Dataclass** (`pymobiledevice3/services/webinspector.py`):
- `id_`: Page identifier (`WIRPageIdentifierKey`) [pymobiledevice3/services/webinspector.py:74-74]()
- `type_`: Page type (`WirTypes`) [pymobiledevice3/services/webinspector.py:75-75]()
- `web_url`: Document URL (`WIRURLKey`) [pymobiledevice3/services/webinspector.py:76-76]()
- `web_title`: Document title (`WIRTitleKey`) [pymobiledevice3/services/webinspector.py:77-77]()
- `web_connection_id`: Active debugger connection identifier (`WIRConnectionIdentifierKey`) [pymobiledevice3/services/webinspector.py:82-82]()

Sources:
- [pymobiledevice3/services/webinspector.py:34-149]()
- [tests/services/test_webinspector.py:51-133]()

---

## WIR Protocol Message Handling and Receiving-Task Multiplexer

The service communicates using a selector-based RPC protocol where incoming plist messages contain a `__selector` field and an `__argument` payload. The background task `_receiving_task()` acts as a multiplexer, continuously receiving messages and dispatching them to registered handlers [pymobiledevice3/services/webinspector.py:1-50]().

### Message Dispatch Architecture

```mermaid
graph TB
    RecvMessage["_recv_message()"]
    HandleRecv["_handle_recv(plist)"]
    Selector["plist['__selector']"]
    
    RecvMessage --> HandleRecv
    HandleRecv --> Selector
    
    Selector --> ReportState["_handle_report_current_state"]
    Selector --> AppList["_handle_report_connected_application_list"]
    Selector --> DriverList["_handle_report_connected_driver_list"]
    Selector --> AppListing["_handle_application_sent_listing"]
    Selector --> AppUpdated["_handle_application_updated"]
    Selector --> AppConnected["_handle_application_connected"]
    Selector --> AppSentData["_handle_application_sent_data"]
    Selector --> AppDisconnected["_handle_application_disconnected"]
```

Sources:
- [pymobiledevice3/services/webinspector.py:1-50]()

---

## Session Management and Protocol

The service supports `InspectorSession` for direct DevTools protocol communication and `AutomationSession` for WebDriver automation.

### Session Architecture and Code Entities
This diagram maps session creation paths to their respective implementation modules.

```mermaid
graph TB
    subgraph "Service Layer"
        WebInspector["WebinspectorService<br/>(pymobiledevice3/services/webinspector.py)"]
    end
    
    subgraph "Inspector Session Path"
        Inspector["inspector_session(app, page)<br/>(webinspector.py)"]
        SessionProto1["SessionProtocol<br/>(pymobiledevice3/services/web_protocol/session_protocol.py)"]
        InspectorCreate["InspectorSession.create()<br/>(inspector_session.py)"]
        SetupSocket["setup_inspector_socket()"]
    end
    
    subgraph "Automation Session Path"
        Automation["automation_session(app)<br/>(webinspector.py)"]
        SessionRequest["_forward_automation_session_request()<br/>(webinspector.py)"]
        SessionProto2["SessionProtocol<br/>(session_protocol.py)"]
        AutoCreate["AutomationSession<br/>(automation_session.py)"]
    end
    
    WebInspector --> Inspector
    WebInspector --> Automation
    
    Inspector --> SessionProto1
    SessionProto1 --> InspectorCreate
    InspectorCreate --> SetupSocket
    
    Automation --> SessionRequest
    SessionRequest --> SessionProto2
    SessionProto2 --> AutoCreate
```

Sources:
- [pymobiledevice3/services/webinspector.py:1-50]()
- [pymobiledevice3/services/web_protocol/inspector_session.py:50-138]()

---

## CLI Integration

The Typer-based CLI defined in `pymobiledevice3/cli/webinspector.py` exposes commands such as `opened-tabs`, `launch`, `shell`, `js-shell`, and `cdp`. Error handlers catch exceptions like `LaunchingApplicationError`, `WebInspectorNotEnabledError`, and `RemoteAutomationNotEnabledError` via the `catch_errors` decorator [pymobiledevice3/cli/webinspector.py:162-201]().

Sources:
- [pymobiledevice3/cli/webinspector.py:162-217]()

---

# Page: Inspector Session and Protocol

# Inspector Session and Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/cli/developer/wda.py](pymobiledevice3/cli/developer/wda.py)
- [pymobiledevice3/services/wda.py](pymobiledevice3/services/wda.py)
- [pymobiledevice3/services/web_protocol/alert.py](pymobiledevice3/services/web_protocol/alert.py)
- [pymobiledevice3/services/web_protocol/automation_session.py](pymobiledevice3/services/web_protocol/automation_session.py)
- [pymobiledevice3/services/web_protocol/cdp_screencast.py](pymobiledevice3/services/web_protocol/cdp_screencast.py)
- [pymobiledevice3/services/web_protocol/driver.py](pymobiledevice3/services/web_protocol/driver.py)
- [pymobiledevice3/services/web_protocol/element.py](pymobiledevice3/services/web_protocol/element.py)
- [pymobiledevice3/services/web_protocol/inspector_session.py](pymobiledevice3/services/web_protocol/inspector_session.py)
- [pymobiledevice3/services/web_protocol/selenium_api.py](pymobiledevice3/services/web_protocol/selenium_api.py)
- [pymobiledevice3/services/web_protocol/session_protocol.py](pymobiledevice3/services/web_protocol/session_protocol.py)
- [pymobiledevice3/services/web_protocol/switch_to.py](pymobiledevice3/services/web_protocol/switch_to.py)
- [tests/services/test_inspector_session.py](tests/services/test_inspector_session.py)

</details>



## Purpose and Scope

The `InspectorSession` class implements the WebKit Inspector Protocol handler for direct communication with Safari and WebView JavaScript contexts. It manages protocol-level message routing, event dispatching, and target context switching, providing the foundation for JavaScript debugging, evaluation, and runtime introspection [pymobiledevice3/services/web_protocol/inspector_session.py:94-121]().

The session sits between high-level consumers (such as `InspectorJsShell` or the Chrome DevTools Protocol bridge) and the low-level Web Inspector Remote (WIR) protocol managed by `WebinspectorService`. It handles asynchronous message passing, maps protocol methods to event handlers, and maintains execution context state through target identifiers [pymobiledevice3/services/web_protocol/inspector_session.py:94-118]().

**Key capabilities:**
- Protocol message routing and event dispatching via `response_methods` [pymobiledevice3/services/web_protocol/inspector_session.py:108-118]().
- Asynchronous message send/receive correlation using incrementing message IDs [pymobiledevice3/services/web_protocol/inspector_session.py:101]().
- Target context management (main page, subframes, workers) via the `Target` domain [pymobiledevice3/services/web_protocol/inspector_session.py:109-112]().
- JavaScript runtime interaction via the `Runtime` domain [pymobiledevice3/services/web_protocol/inspector_session.py:117]().
- Console message capture and heap profiling [pymobiledevice3/services/web_protocol/inspector_session.py:113-116]().

**Requirements:**
- Web Inspector must be enabled on the target iOS device (Settings → Safari → Advanced → Web Inspector) [pymobiledevice3/services/web_protocol/inspector_session.py:94-121]().

Sources: [pymobiledevice3/services/web_protocol/inspector_session.py:94-121]()

---

## Protocol Architecture

The `InspectorSession` implements the protocol handler layer between high-level operations and the WIR communication channel.

### System Components to Code Entities

| Logic Name | Code Entity | File Path |
| :--- | :--- | :--- |
| **Service Entry** | `WebinspectorService` | [pymobiledevice3/services/web_protocol/inspector_session.py:128]() |
| **Protocol Logic** | `InspectorSession` | [pymobiledevice3/services/web_protocol/inspector_session.py:94]() |
| **Transport Wrapper** | `SessionProtocol` | [pymobiledevice3/services/web_protocol/session_protocol.py:11]() |
| **Event Loop** | `_receive_loop` | [pymobiledevice3/services/web_protocol/inspector_session.py:120]() |
| **Result Parser** | `JSObjectProperties` | [pymobiledevice3/services/web_protocol/inspector_session.py:72]() |

**Architecture Diagram (Bridging Natural Language to Code Entities):**

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        JsShell["JavaScript Shell Interface"]
        CdpBridge["CDP FastAPI Bridge"]
        EvalEngine["Runtime Evaluation Engine"]
    end
    
    subgraph "CodeEntitySpace"
        InspectorSession["InspectorSession<br/>inspector_session.py:94"]
        SendCommand["send_command()<br/>session_protocol.py:30"]
        ReceiveLoop["_receive_loop()<br/>inspector_session.py:120"]
        ResponseMethods["response_methods<br/>inspector_session.py:108"]
        SessionProtocol["SessionProtocol<br/>session_protocol.py:11"]
    end
    
    JsShell --> EvalEngine
    CdpBridge --> InspectorSession
    EvalEngine --> InspectorSession
    
    InspectorSession --> SendCommand
    InspectorSession --> ReceiveLoop
    SendCommand --> SessionProtocol
    SessionProtocol -- "incoming events" --> ReceiveLoop
    ReceiveLoop --> ResponseMethods
```

Sources: [pymobiledevice3/services/web_protocol/inspector_session.py:94-121](), [pymobiledevice3/services/web_protocol/session_protocol.py:11-43]()

---

## Message Routing and Target Handling

### Target-Based Dispatching

The `InspectorSession` implements a dual-mode message routing system. If a `target_id` is present (representing a specific execution context like a subframe or worker), commands are wrapped in a target dispatch envelope [pymobiledevice3/services/web_protocol/inspector_session.py:95-100]().

| Mode | Condition | Implementation |
| :--- | :--- | :--- |
| **Direct** | `self.target_id is None` | Executes command directly against the session protocol [pymobiledevice3/services/web_protocol/inspector_session.py:99-100]() |
| **Targeted** | `self.target_id is not None` | Wraps command in target message payload with `targetId` [pymobiledevice3/services/web_protocol/inspector_session.py:130-140]() |

**Message Sequence Diagram:**

```mermaid
sequenceDiagram
    participant App as "InspectorJsShell"
    participant IS as "InspectorSession<br/>inspector_session.py:94"
    participant SP as "SessionProtocol<br/>session_protocol.py:11"
    participant Dev as "iOS Device Target"

    App->>IS: runtime_evaluate("1+1")
    IS->>IS: send_command()
    Note right of IS: Wraps JSON in Target envelope if targeted
    IS->>SP: send_command() / send_receive()
    SP->>Dev: Binary Plist / WIR Frame
    Dev-->>SP: Response frame
    SP->>IS: _receive_loop() detects event
    IS->>IS: _target_dispatch_message_from_target()
    Note right of IS: Unwraps message and correlates ID
    IS-->>App: Return evaluated result
```

Sources: [pymobiledevice3/services/web_protocol/inspector_session.py:94-140](), [pymobiledevice3/services/web_protocol/session_protocol.py:11-64]()

### Message Correlation via IDs

To support asynchronous communication and multiplexed requests over a single socket channel, `InspectorSession` and `SessionProtocol` maintain incrementing identifier counters (`message_id` and `_wir_messages_id`) [pymobiledevice3/services/web_protocol/inspector_session.py:101](), [pymobiledevice3/services/web_protocol/session_protocol.py:28]().

1. **Send**: Outgoing messages increment identifier trackers and attach the identifier to the JSON-RPC payload [pymobiledevice3/services/web_protocol/inspector_session.py:101](), [pymobiledevice3/services/web_protocol/session_protocol.py:30-43]().
2. **Dispatch**: When responses return, `_target_dispatch_message_from_target` correlates incoming IDs against active requests [pymobiledevice3/services/web_protocol/inspector_session.py:111]().
3. **Receive**: Callers wait on specific IDs using internal synchronization loops until matching responses arrive [pymobiledevice3/services/web_protocol/session_protocol.py:60-63]().

Sources: [pymobiledevice3/services/web_protocol/inspector_session.py:101-118](), [pymobiledevice3/services/web_protocol/session_protocol.py:28-64]()

---

## Event Handling and Receive Loop

The `_receive_loop` is an asynchronous background task initialized during `InspectorSession.__init__` [pymobiledevice3/services/web_protocol/inspector_session.py:120](). It consumes events from the underlying protocol queue and dispatches them according to `response_methods` [pymobiledevice3/services/web_protocol/inspector_session.py:108-118]().

### Response Method Mapping

| Protocol Method | Internal Handler | Description |
| :--- | :--- | :--- |
| `Target.targetCreated` | `_target_created` | Handles creation of new target contexts [pymobiledevice3/services/web_protocol/inspector_session.py:109]() |
| `Target.targetDestroyed` | `_target_destroyed` | Cleans up closed targets [pymobiledevice3/services/web_protocol/inspector_session.py:110]() |
| `Target.dispatchMessageFromTarget` | `_target_dispatch_message_from_target` | Unwraps targeted messages and dispatches responses [pymobiledevice3/services/web_protocol/inspector_session.py:111]() |
| `Console.messageAdded` | `_console_message_added` | Forwards console logs to logging handlers [pymobiledevice3/services/web_protocol/inspector_session.py:113]() |
| `Heap.garbageCollected` | `_heap_garbage_collected` | Tracks heap GC notifications [pymobiledevice3/services/web_protocol/inspector_session.py:116]() |

Sources: [pymobiledevice3/services/web_protocol/inspector_session.py:108-121]()

---

## JavaScript Runtime Evaluation

Runtime evaluation provides arbitrary code execution inside the inspected context via methods such as `runtime_enable` and expression evaluation helpers [pymobiledevice3/services/web_protocol/inspector_session.py:165-167]().

### Evaluation Flow and Parsing

1. **Command Generation**: Methods dispatch commands via `send_command` using the underlying `SessionProtocol` [pymobiledevice3/services/web_protocol/session_protocol.py:30-43]().
2. **Error Detection**: If evaluation fails or yields exception details, errors are mapped or raised via `InspectorEvaluateError` [pymobiledevice3/exceptions.py:7]().
3. **Value Unwrapping**: Remote objects are transformed into primitive Python types or wrapped via `JSObjectProperties` and `JSObjectPreview` [pymobiledevice3/services/web_protocol/inspector_session.py:63-92]().

Sources: [pymobiledevice3/exceptions.py:7](), [pymobiledevice3/services/web_protocol/inspector_session.py:63-92](), [pymobiledevice3/services/web_protocol/session_protocol.py:30-43]()

---

## Object Inspection Wrappers

To provide a Pythonic interface to remote JavaScript objects, the session defines specialized `UserDict` subclasses:

- `JSObjectPreview`: Maps properties from a lightweight `RemoteObject` preview structure [pymobiledevice3/services/web_protocol/inspector_session.py:63-70]().
- `JSObjectProperties`: Resolves prototype chains, getters/setters, and nested object previews into clean dictionary keys [pymobiledevice3/services/web_protocol/inspector_session.py:72-92]().

Utility helpers such as `_shorten()` and `_shorten_remote_object()` format complex remote structures into readable console strings [pymobiledevice3/services/web_protocol/inspector_session.py:37-61]().

Sources: [pymobiledevice3/services/web_protocol/inspector_session.py:37-92]()

---

# Page: JavaScript Shells and Evaluation

# JavaScript Shells and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/cli/webinspector.py](pymobiledevice3/cli/webinspector.py)
- [pymobiledevice3/services/webinspector.py](pymobiledevice3/services/webinspector.py)
- [tests/cli/test_webinspector_completion.py](tests/cli/test_webinspector_completion.py)
- [tests/services/test_webinspector.py](tests/services/test_webinspector.py)

</details>



This page documents the interactive JavaScript shell implementations that enable remote JavaScript evaluation on iOS Safari and WebView contexts. PyMobileDevice3 provides two JavaScript shell variants: one using the Inspector Protocol for direct WebView debugging (`InspectorJsShell`), and another using the Automation/WebDriver API for browser automation scenarios (`AutomationJsShell`), alongside object property parsing (`JSObjectProperties`), error handling (`InspectorEvaluateError`), and prompt completion (`JsShellCompleter`).

For details on the underlying WebInspector service, see [WebInspector Service Architecture](8.1). For details on the Inspector Protocol implementation, see [Inspector Session and Protocol](8.2). For the high-level WebDriver automation API, see [WebDriver and Automation API](8.4).

## JavaScript Shell Types

PyMobileDevice3 implements two distinct JavaScript shell classes that share a common interface but differ in their underlying communication mechanisms:

| Shell Type | Communication | Use Case | Remote Automation Required |
|------------|---------------|----------|----------------------------|
| `InspectorJsShell` | Inspector Protocol | Direct WebView debugging | No |
| `AutomationJsShell` | WebDriver API | Browser automation workflows | Yes |

`InspectorJsShell` communicates directly with the WebView through inspector runtime evaluation methods. This approach provides low-level access to the JavaScript runtime and does not require Remote Automation to be enabled on the device.

`AutomationJsShell` uses WebDriver execution methods through an automation session `[pymobiledevice3/cli/webinspector.py:1-229]()`. This requires the Remote Automation toggle to be enabled in Safari settings but integrates with browser automation workflows.

Sources: `[pymobiledevice3/cli/webinspector.py:1-229]()`, `[pymobiledevice3/services/webinspector.py:1-167]()`

## Shell Architecture

### JsShell Abstract Base Class

The JavaScript shell architecture provides a shared prompt session interface using `prompt_toolkit` with JavaScript syntax highlighting via `PygmentsLexer`, auto-suggestions from history, and async auto-completion `[pymobiledevice3/cli/webinspector.py:17-22]()`, `[pymobiledevice3/cli/webinspector.py:1-229]()`.

Title: "JS Shell Implementation Hierarchy"
```mermaid
classDiagram
    class JsShell {
        <<abstract>>
        +PromptSession prompt_session
        +create(lockdown, timeout, open_safari)* AsyncContextManager
        +evaluate_expression(exp, return_by_value)* Any
        +navigate(url)* None
        +js_iter() None
        +start(url) None
        +webinspector_history_path()$ str
    }
    
    class InspectorJsShell {
        +InspectorSession inspector_session
        +create(lockdown, timeout, open_safari) AsyncContextManager
        +evaluate_expression(exp, return_by_value) Any
        +navigate(url) None
        +query_page(inspector, bundle_identifier)$ ApplicationPage
    }
    
    class AutomationJsShell {
        +WebDriver driver
        +create(lockdown, timeout, open_safari) AsyncContextManager
        +evaluate_expression(exp, return_by_value) Any
        +navigate(url) None
    }
    
    class JsShellCompleter {
        +JsShell jsshell
        +aget_completions(document, complete_event) AsyncIterator
        +get_completions(document, complete_event) Iterable
    }
    
    JsShell <|-- InspectorJsShell
    JsShell <|-- AutomationJsShell
    JsShell --> JsShellCompleter : "uses"
```

Sources: `[pymobiledevice3/cli/webinspector.py:1-229]()`

## Expression Evaluation Flow

### InspectorJsShell Evaluation

The `InspectorSession` evaluation handles several preprocessing and execution steps:
1. **Expression Wrapping**: Braced expressions are wrapped to distinguish object literals from code blocks `[pymobiledevice3/cli/webinspector.py:1-229]()`.
2. **Command Parameters**: Sends `Runtime.evaluate` with parameters including command-line API inclusion and preview generation `[pymobiledevice3/cli/webinspector.py:1-229]()`.
3. **Result Parsing**: Extracts result values, utilizing `JSObjectProperties` for complex objects and raising `InspectorEvaluateError` on execution failures `[pymobiledevice3/cli/webinspector.py:31-38]()`.

Title: "JavaScript Evaluation Sequence via InspectorSession"
```mermaid
sequenceDiagram
    participant User as "User"
    participant JsShell as "InspectorJsShell"
    participant Session as "InspectorSession"
    participant Protocol as "SessionProtocol"
    participant WI as "WebinspectorService"
    participant Device as "iOS Device"
    
    User->>JsShell: "evaluate_expression(exp)"
    JsShell->>Session: "runtime_evaluate(exp, return_by_value)"
    
    Note over Session: "Wrap dict expressions in ()"
    Session->>Session: "send_command(Runtime.evaluate)"
    
    alt "Has target_id"
        Session->>Session: "send_and_receive(Runtime.evaluate)"
        Session->>Protocol: "send_receive(Target.dispatchMessageFromTarget)"
        Protocol->>WI: "send_socket_data()"
        WI->>Device: "_rpc_forwardSocketData"
        Device-->>WI: "Response via DTX"
        WI-->>Session: "_receive_loop dispatch"
    else "No target_id"
        Session->>Protocol: "send_receive(method, params)"
        Protocol->>WI: "send_socket_data()"
        WI->>Device: "Inspector Protocol Message"
        Device-->>Protocol: "Response"
        Protocol-->>Session: "Response"
    end
    
    Session->>Session: "_parse_runtime_evaluate(response)"
    
    alt "Error result"
        Session->>Session: "get_properties(objectId)"
        Session-->>JsShell: "raise InspectorEvaluateError"
    else "Success"
        Session-->>JsShell: "Formatted result"
    end
    
    JsShell-->>User: "Display result"
```

Sources: `[pymobiledevice3/cli/webinspector.py:1-229]()`, `[pymobiledevice3/exceptions.py:31-38]()`

## Auto-completion System

The JavaScript shell provides intelligent auto-completion via `JsShellCompleter` by introspecting the remote JavaScript runtime using injected helper scripts (`inspectedPage_evalResult_getCompletions`) `[pymobiledevice3/cli/webinspector.py:48-70]()`.

1. **Context Extraction**: Parses the cursor position to identify the object path `[pymobiledevice3/cli/webinspector.py:1-229]()`.
2. **Reserved Word Filtering**: Skips evaluation for reserved keywords defined in `JS_RESERVED_WORDS` `[pymobiledevice3/cli/webinspector.py:72-137]()`.
3. **Template Evaluation**: Evaluates the completion script asynchronously to fetch property descriptors `[pymobiledevice3/cli/webinspector.py:48-70]()`.

Title: "JavaScript Autocompletion Data Flow"
```mermaid
flowchart TD
    A["User types: document.body.s"] --> B["JsShellCompleter.aget_completions()"]
    B --> C["Extract: globalThis.document.body.s"]
    C --> D["Split on last dot: obj='document.body', prefix='s'"]
    D --> E["Check if obj in JS_RESERVED_WORDS"]
    E -->|No| F["Call get_js_completions()"]
    E -->|Yes| Z["Return empty"]
    
    F --> G["jsshell.evaluate_expression(SCRIPT)"]
    G --> H["Template substitutes: inspectedPage_evalResult_getCompletions(document.body)"]
    H --> I["Remote evaluation returns property dict"]
    I --> J["Filter keys starting with 's'"]
    J --> K["Yield Completion objects"]
    
    F -->|Exception| Z
    K --> L["Display: scrollTop, scrollLeft, style, ..."]
```

Sources: `[pymobiledevice3/cli/webinspector.py:48-137]()`, `[tests/cli/test_webinspector_completion.py:1-56]()`

## Result Formatting and Object Properties

The `InspectorSession` maps runtime responses using helper classes like `JSObjectProperties` and object previews `[pymobiledevice3/cli/webinspector.py:1-229]()`. 

- `JSObjectProperties`: Iterates through object properties and prototype chains, handling accessors (getters/setters), function descriptions, and nested previews.
- `InspectorEvaluateError`: Raised when JavaScript evaluation encounters an unhandled exception or runtime evaluation error, defined in `[pymobiledevice3/cli/webinspector.py:31-38]()`.

Sources: `[pymobiledevice3/cli/webinspector.py:31-38]()`, `[pymobiledevice3/services/webinspector.py:1-167]()`

## CLI Command Integration

The `js_shell` command integrates with `InjectingTyper` under the `webinspector` CLI group `[pymobiledevice3/cli/webinspector.py:162-169]()`.

Title: "CLI Command to JS Shell Dispatch"
```mermaid
flowchart LR
    A["cli = InjectingTyper() / webinspector"] --> B["js_shell() command"]
    B --> C{"automation flag?"}
    C -->|True| D["js_shell_class = AutomationJsShell"]
    C -->|False| E["js_shell_class = InspectorJsShell"]
    D --> F["run_js_shell()"]
    E --> F
    
    F --> G["async with js_shell_class.create()"]
    G --> H["InspectorJsShell: Create InspectorSession"]
    G --> I["AutomationJsShell: Create WebDriver"]
    
    H --> J["query_page() - Select page interactively"]
    I --> K["WebDriver setup"]
    
    J --> L["await shell.start(url)"]
    K --> L
    
    L --> M["REPL loop"]
    M --> N["Context manager cleanup"]
```

Sources: `[pymobiledevice3/cli/webinspector.py:162-169]()`

---

# Page: WebDriver and Automation API

# WebDriver and Automation API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/cli/developer/wda.py](pymobiledevice3/cli/developer/wda.py)
- [pymobiledevice3/services/wda.py](pymobiledevice3/services/wda.py)
- [pymobiledevice3/services/web_protocol/alert.py](pymobiledevice3/services/web_protocol/alert.py)
- [pymobiledevice3/services/web_protocol/automation_session.py](pymobiledevice3/services/web_protocol/automation_session.py)
- [pymobiledevice3/services/web_protocol/cdp_screencast.py](pymobiledevice3/services/web_protocol/cdp_screencast.py)
- [pymobiledevice3/services/web_protocol/driver.py](pymobiledevice3/services/web_protocol/driver.py)
- [pymobiledevice3/services/web_protocol/element.py](pymobiledevice3/services/web_protocol/element.py)
- [pymobiledevice3/services/web_protocol/inspector_session.py](pymobiledevice3/services/web_protocol/inspector_session.py)
- [pymobiledevice3/services/web_protocol/selenium_api.py](pymobiledevice3/services/web_protocol/selenium_api.py)
- [pymobiledevice3/services/web_protocol/session_protocol.py](pymobiledevice3/services/web_protocol/session_protocol.py)
- [pymobiledevice3/services/web_protocol/switch_to.py](pymobiledevice3/services/web_protocol/switch_to.py)
- [tests/services/test_inspector_session.py](tests/services/test_inspector_session.py)
- [tests/services/test_web_protocol/common.py](tests/services/test_web_protocol/common.py)
- [tests/services/test_web_protocol/conftest.py](tests/services/test_web_protocol/conftest.py)
- [tests/services/test_web_protocol/test_driver.py](tests/services/test_web_protocol/test_driver.py)

</details>



This page documents the Remote Automation subsystem in `pymobiledevice3`: the `AutomationSession`, `WebDriver`, `WebElement`, `SwitchTo`, and `Alert` classes, the WebDriverAgent client (`WdaClient`), session creation flow through `WebinspectorService`, and the shell/launch CLI commands. This system provides both a Selenium-compatible WebDriver API for Safari/WebViews and native UI automation via WDA.

---

## Device Opt-In Requirements

Remote Automation is an explicit opt-in setting on iOS devices. Without enabling it, attempting to start an automation session via `WebinspectorService.automation_session()` raises `WebInspectorNotEnabledError` or a related availability error `[tests/services/test_web_protocol/conftest.py:10-15]()`.

| iOS Version | Web Inspector path | Remote Automation path |
|---|---|---|
| iOS >= 18 | Settings → Apps → Safari → Advanced → Web Inspector | Settings → Apps → Safari → Advanced → Remote Automation |
| iOS < 18 | Settings → Safari → Advanced → Web Inspector | Settings → Safari → Advanced → Remote Automation |

The service verifies the configuration state at connection time `[tests/services/test_web_protocol/conftest.py:10-15]()`.

Sources: `[tests/services/test_web_protocol/conftest.py:3-26]()`

---

## Architecture and Class Structure

The web automation stack builds upon `WebinspectorService` and communicates using a specialized `SessionProtocol` wrapper over the Web Inspector Remote (WIR) protocol `[pymobiledevice3/services/web_protocol/session_protocol.py:11-28]()`.

### Code Entity Space Diagram: Web Automation Core

```mermaid
classDiagram
    class WebinspectorService {
        +automation_session(app) AutomationSession
        +open_app(bundle) Application
        +connect()
    }
    class SessionProtocol {
        +id_: str
        +app: Application
        +page: Page
        +inspector: WebinspectorService
        +send_receive(method, kwargs)
        +send_command(method, kwargs)
    }
    class AutomationSession {
        +protocol: SessionProtocol
        +start_session()
        +stop_session()
        +execute_script(script, args)
    }
    class WebDriver {
        +session: AutomationSession
        +switch_to: SwitchTo
        +get(url)
        +find_element(by, value)
    }
    class WebElement {
        +session: AutomationSession
        +id_: dict
        +node_id: str
        +click()
        +send_keys(value)
    }
    class SwitchTo {
        +session: AutomationSession
        +frame(frame_reference)
        +get_alert()
    }
    class Alert {
        +session: AutomationSession
        +accept()
        +dismiss()
        +get_text()
    }

    WebinspectorService --> SessionProtocol : "instantiates"
    SessionProtocol --> AutomationSession : "manages transport"
    AutomationSession --> WebDriver : "wrapped by"
    WebDriver --> SwitchTo : "contains"
    WebDriver --> WebElement : "returns"
    SwitchTo --> Alert : "returns"
```

Sources: `[pymobiledevice3/services/web_protocol/session_protocol.py:11-44]()`, `[pymobiledevice3/services/web_protocol/automation_session.py:160-178]()`, `[pymobiledevice3/services/web_protocol/driver.py:30-37]()`, `[pymobiledevice3/services/web_protocol/element.py:27-36]()`, `[pymobiledevice3/services/web_protocol/switch_to.py:6-23]()`, `[pymobiledevice3/services/web_protocol/alert.py:7-12]()`

---

## Automation Session Lifecycle

Establishing a browser automation session requires opening the target app, creating a browsing context via WIR messages, and wrapping the session in `WebDriver` `[tests/services/test_web_protocol/conftest.py:9-26]()`.

### Sequence Diagram: Session Initialization

```mermaid
sequenceDiagram
    participant Test as "test_driver.py"
    participant WIService as "WebinspectorService"
    participant SessionProto as "SessionProtocol"
    participant AutoSession as "AutomationSession"
    participant Driver as "WebDriver"

    Test->>WIService: connect()
    Test->>WIService: open_app(SAFARI)
    WIService->>AutoSession: automation_session(safari)
    AutoSession->>Driver: WebDriver(session)
    Test->>Driver: start_session()
    Driver->>AutoSession: start_session()
    AutoSession->>SessionProto: createBrowsingContext()
    SessionProto-->>AutoSession: handle
    AutoSession->>SessionProto: switch_to_browsing_context(handle)
```

Sources: `[pymobiledevice3/services/web_protocol/automation_session.py:176-178]()`, `[pymobiledevice3/services/web_protocol/session_protocol.py:30-58]()`, `[tests/services/test_web_protocol/conftest.py:9-26]()`

---

## WebDriver and Selenium-Compatible API

The `WebDriver` class `[pymobiledevice3/services/web_protocol/driver.py:30-37]()` provides top-level automation commands, matching standard Selenium WebDriver methods.

### Core WebDriver Methods
- **`get(url)`**: Navigates the browsing context to the specified URL `[pymobiledevice3/services/web_protocol/driver.py:107-111]()`.
- **`back()` / `forward()`**: Navigates browser history backward or forward `[pymobiledevice3/services/web_protocol/driver.py:44-49]()`, `[pymobiledevice3/services/web_protocol/driver.py:97-101]()`.
- **`execute_script(script, *args)`**: Executes JavaScript synchronously in the current context `[pymobiledevice3/services/web_protocol/driver.py:79-85]()`.
- **`find_element(by, value)` / `find_elements(by, value)`**: Locates DOM elements using strategies such as `By.ID`, `By.XPATH`, `By.CSS_SELECTOR`, etc. `[pymobiledevice3/services/web_protocol/driver.py:87-95]()`.

### WebElement Interaction
The `WebElement` class `[pymobiledevice3/services/web_protocol/element.py:27-36]()` wraps individual DOM nodes:
- **`click()`**: Computes the element's layout coordinates and sends a single-click interaction `[pymobiledevice3/services/web_protocol/element.py:46-59]()`.
- **`send_keys(value)`**: Focuses the element and types string values or virtual keys (`VIRTUAL_KEYS`) via keyboard interaction messages `[pymobiledevice3/services/web_protocol/element.py:118-142]()`.
- **`clear()`**: Clears text entry fields `[pymobiledevice3/services/web_protocol/element.py:37-44]()`.
- **`get_attribute(name)`**: Retrieves element attributes using script evaluation `[pymobiledevice3/services/web_protocol/element.py:71-73]()`.

### Context Switching (`SwitchTo`) and Dialogs (`Alert`)
The `SwitchTo` helper manages frames, windows, and alerts:
- **`frame(frame_reference)`**: Switches to an iframe by index, name, or `WebElement` `[pymobiledevice3/services/web_protocol/switch_to.py:29-50]()`.
- **`get_alert()`**: Returns an `Alert` instance to interact with JavaScript dialogs (`accept()`, `dismiss()`, `send_keys()`, `get_text()`) `[pymobiledevice3/services/web_protocol/alert.py:14-31]()`.

Sources: `[pymobiledevice3/services/web_protocol/driver.py:30-165]()`, `[pymobiledevice3/services/web_protocol/element.py:27-158]()`, `[pymobiledevice3/services/web_protocol/switch_to.py:6-68]()`, `[pymobiledevice3/services/web_protocol/alert.py:7-31]()`, `[tests/services/test_web_protocol/test_driver.py:5-37]()`

---

## WebDriverAgent (WDA) Client and CLI Integration

For native application UI automation, `pymobiledevice3` provides `WdaClient` `[pymobiledevice3/services/wda.py:26-38]()` which communicates with a running WebDriverAgent HTTP server on the device. Additionally, the Typer CLI in `[pymobiledevice3/cli/developer/wda.py:18-22]()` exposes commands for interacting with WDA (`launch`, `tap`, `press`, `unlock`).

### Architecture: WDA Client
```mermaid
flowchart TD
    subgraph ClientCode ["Client Code"]
        WdaClient ["WdaClient"]
    end
    subgraph TransportLayer ["Transport Layer"]
        HTTP ["HTTP Request / JSON"]
    end
    subgraph DeviceServer ["Device Server"]
        WDA ["WebDriverAgent Server Port 8100"]
    end

    WdaClient --> HTTP --> WDA
```

- **Session Management**: `start_session(bundle_id)` initializes testing sessions and optional app launches `[pymobiledevice3/services/wda.py:63-87]()`.
- **Element Finding**: `find_element(using, value)` resolves element identifiers via accessibility IDs, XPaths, etc. `[pymobiledevice3/services/wda.py:89-115]()`.
- **Device Control**: `press_button(name)` and `unlock()` handle hardware keys and device state `[pymobiledevice3/services/wda.py:129-168]()`.

Sources: `[pymobiledevice3/services/wda.py:26-168]()`, `[pymobiledevice3/cli/developer/wda.py:18-209]()`

---

## Shell and Launch CLI Commands

The CLI provides commands for interacting with WebInspector automation and WebDriver sessions:
- **`webinspector shell`**: Launches an interactive IPython shell pre-configured with an active `driver` instance (`WebDriver`), allowing real-time command execution and script evaluation against connected applications.
- **`webinspector cdp`**: Starts a Chrome DevTools Protocol server bridge, enabling standard Chromium browsers to inspect and debug iOS web views via `chrome://inspect`.
- **`wda launch` / `wda tap`**: Interacts with WebDriverAgent to launch bundles and tap elements via CLI options `[pymobiledevice3/cli/developer/wda.py:117-168]()`.

Sources: `[pymobiledevice3/services/web_protocol/driver.py:30-37]()`, `[pymobiledevice3/cli/developer/wda.py:117-209]()`, `[tests/services/test_web_protocol/conftest.py:5-26]()`

---

# Page: Chrome DevTools Protocol (CDP) Server

# Chrome DevTools Protocol (CDP) Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/webview-debugging.md](docs/guides/webview-debugging.md)
- [pymobiledevice3/services/web_protocol/cdp_browser.py](pymobiledevice3/services/web_protocol/cdp_browser.py)
- [pymobiledevice3/services/web_protocol/cdp_profiling.py](pymobiledevice3/services/web_protocol/cdp_profiling.py)
- [pymobiledevice3/services/web_protocol/cdp_server.py](pymobiledevice3/services/web_protocol/cdp_server.py)
- [pymobiledevice3/services/web_protocol/cdp_target.py](pymobiledevice3/services/web_protocol/cdp_target.py)
- [pymobiledevice3/services/web_protocol/cdp_trace.py](pymobiledevice3/services/web_protocol/cdp_trace.py)
- [tests/services/test_web_protocol/profiling/README.md](tests/services/test_web_protocol/profiling/README.md)
- [tests/services/test_web_protocol/profiling/webkit_heap_snapshot_jscontext.json](tests/services/test_web_protocol/profiling/webkit_heap_snapshot_jscontext.json)
- [tests/services/test_web_protocol/profiling/webkit_scriptprofiler_tracking_complete.json](tests/services/test_web_protocol/profiling/webkit_scriptprofiler_tracking_complete.json)
- [tests/services/test_web_protocol/profiling/webkit_timeline_events_page.json](tests/services/test_web_protocol/profiling/webkit_timeline_events_page.json)
- [tests/services/test_web_protocol/test_cdp_profiling.py](tests/services/test_web_protocol/test_cdp_profiling.py)
- [tests/services/test_web_protocol/test_cdp_server.py](tests/services/test_web_protocol/test_cdp_server.py)
- [tests/services/test_web_protocol/test_cdp_trace.py](tests/services/test_web_protocol/test_cdp_trace.py)
- [tests/services/test_web_protocol/test_cdp_wait_for_debugger.py](tests/services/test_web_protocol/test_cdp_wait_for_debugger.py)

</details>



The Chrome DevTools Protocol (CDP) Server provides a bridge between Apple's Web Inspector Remote (WIR) protocol and CDP clients such as Google Chrome DevTools, VS Code's JavaScript debugger, and automation frameworks (Playwright, Puppeteer). It runs a local HTTP/WebSocket server [tests/services/test_web_protocol/test_cdp_server.py:51-65]() that enables developers to inspect Safari tabs, webviews, and standalone JavaScript execution contexts (`JSContext`) on connected iOS devices [docs/guides/webview-debugging.md:1-20]().

---

## Overview and Architecture

The CDP server acts as a translation layer [docs/guides/webview-debugging.md:3-8](). It exposes a FastAPI-based server [pymobiledevice3/services/web_protocol/cdp_server.py:19-21]() that serves target lists (`/json/list`), protocol version metadata (`/json/version`), page-level debugging WebSockets (`/devtools/page/{page_id}`), and browser-level flat debugging sessions (`/devtools/browser/`) [tests/services/test_web_protocol/test_cdp_server.py:83]().

### CDP Server Architecture and Code Mapping

The following diagram bridges natural language system concepts to exact code entities within the package.

**CDP Translation Data Flow**
```mermaid
graph TB
    subgraph NaturalLanguage["Client Layer"]
        Chrome["Chrome DevTools / VS Code"]
    end
    
    subgraph CodeSpace["pymobiledevice3.services.web_protocol"]
        Server["cdp_server.py:app"]
        Browser["cdp_browser.py:CdpBrowser"]
        Target["cdp_target.py:CdpTarget"]
        Profiling["cdp_profiling.py:convert_heap_snapshot"]
        Trace["cdp_trace.py:ProtocolTrace"]
        Screencast["cdp_screencast.py:ScreenCast"]
    end
    
    subgraph DeviceLayer["Device Inspection Service"]
        Inspector["webinspector.py:WebinspectorService"]
    end
    
    Chrome -->|"HTTP / WS Requests"| Server
    Server -->|"Instantiates"| Browser
    Browser -->|"Manages"| Target
    Target -->|"Reshapes Data via"| Profiling
    Target -->|"Logs via"| Trace
    Target -->|"Renders via"| Screencast
    Target -->|"Drives Protocol via"| Inspector
```

Sources: [pymobiledevice3/services/web_protocol/cdp_server.py:19-51](), [pymobiledevice3/services/web_protocol/cdp_browser.py:10-16](), [pymobiledevice3/services/web_protocol/cdp_target.py:1-40](), [pymobiledevice3/services/web_protocol/cdp_profiling.py:1-17]()

---

## Server Implementation and Frontend Proxying (`cdp_server.py`)

The server is built on FastAPI and manages the lifecycle of the underlying `WebinspectorService` connection [tests/services/test_web_protocol/test_cdp_server.py:51-72](). 

### Frontend Management
Chrome's `chrome://inspect` relay can deadlock under heavy console traffic [pymobiledevice3/services/web_protocol/cdp_server.py:53-58](). To mitigate this, `cdp_server.py` proxies or fetches the DevTools frontend directly:
- It attempts to pull a pinned revision (`DEVTOOLS_FRONTEND_REV`) from the hosted Google CDN (`DEVTOOLS_FRONTEND_HOST`) [pymobiledevice3/services/web_protocol/cdp_server.py:59-61]().
- If offline or behind a restrictive proxy, it falls back to a locally installed Chrome or Chromium binary found via platform-specific paths (`_CHROME_DEFAULT_PATHS`) [pymobiledevice3/services/web_protocol/cdp_server.py:70-95]() using a direct network opener (`_DIRECT_OPENER`) [pymobiledevice3/services/web_protocol/cdp_server.py:68]().

Sources: [pymobiledevice3/services/web_protocol/cdp_server.py:53-95](), [tests/services/test_web_protocol/test_cdp_server.py:51-72]()

---

## Target Protocol Translation (`cdp_target.py`)

The `CdpTarget` class in `cdp_target.py` serves as the core translation engine between CDP protocol commands and WIR messages [pymobiledevice3/services/web_protocol/cdp_target.py:1-40]().

### Translation Lifecycle

```mermaid
graph LR
    subgraph Client["CDP Client"]
        Req["cdp_target.py:_handle()"]
    end
    
    subgraph Translation["CdpTarget Engine"]
        Translate["cdp_target.py:CdpTarget"]
        Timeout["cdp_target.py:WIR_RESULT_TIMEOUT"]
    end
    
    subgraph Device["iOS Device"]
        WIR["webinspectord"]
    end
    
    Req -->|"JSON Command"| Translate
    Translate -->|"WIR Forward Socket Data"| WIR
    WIR -->|"WIR Result"| Timeout
    Timeout -->|"Translated CDP Response"| Req
```

### Core Responsibilities
- **Message Routing and Timeouts**: Intercepts CDP requests, translates them into WIR commands, and manages timeouts (`WIR_RESULT_TIMEOUT`, `PROFILING_STOP_TIMEOUT`) [pymobiledevice3/services/web_protocol/cdp_target.py:30-102]().
- **State Recovery**: Handles process swaps and cross-origin navigations by re-establishing breakpoints, script configurations, and event subscriptions on newly spawned target processes.
- **Input Synthesis**: Maps browser mouse and keyboard events to touch and keystroke actions routed into WebKit [pymobiledevice3/services/web_protocol/cdp_target.py:75-98]().

Sources: [pymobiledevice3/services/web_protocol/cdp_target.py:1-139]()

---

## Browser and Flat Session Management (`cdp_browser.py`)

The `CdpBrowser` class implements root-level multiplexing and flat session support, allowing tools like Playwright and Puppeteer to manage multiple target pages over a single connection [pymobiledevice3/services/web_protocol/cdp_browser.py:1-135]().

### Target Discovery and Auto-Attach
- **`iter_inspectable`**: Enumerates inspectable targets across connected applications, mapping `JavaScript` contexts (`WirTypes.JAVASCRIPT`), standard web pages (`WirTypes.WEB_PAGE`), and web views (`WirTypes.WEB`) [pymobiledevice3/services/web_protocol/cdp_browser.py:32-110]().
- **Session Serialization**: Uses `PAGE_LOCKS` to ensure that only a single inspector session communicates with a specific page endpoint at any given time, avoiding race conditions in `webinspectord` [pymobiledevice3/services/web_protocol/cdp_browser.py:64-68]().

Sources: [pymobiledevice3/services/web_protocol/cdp_browser.py:1-135]()

---

## Profiling and Performance Conversions (`cdp_profiling.py`)

WebKit and V8 represent memory snapshots, performance profiles, and timelines in distinct formats. `cdp_profiling.py` provides pure conversion functions [pymobiledevice3/services/web_protocol/cdp_profiling.py:1-17]() to reshape WebKit payloads into V8 structures required by Chrome DevTools' Memory and Performance panels [docs/guides/webview-debugging.md:87-119]().

### Key Conversions
- **Memory Panel (`convert_heap_snapshot`)**: Transforms WebKit version-3 JSON heap snapshots into V8 heap snapshots [pymobiledevice3/services/web_protocol/cdp_profiling.py:7-9](). Node IDs and object references are preserved so the console can resolve objects selected in snapshots [docs/guides/webview-debugging.md:93-97]().
- **CPU Profiles (`convert_samples_to_profile`)**: Converts `ScriptProfiler.trackingComplete` samples into `Profiler.Profile` call trees with zero-based locations [pymobiledevice3/services/web_protocol/cdp_profiling.py:10-11](), stripping out internal inspector wrapper frames [tests/services/test_web_protocol/profiling/webkit_scriptprofiler_tracking_complete.json:1-192]().
- **Timeline Traces (`build_trace_events`)**: Converts `Timeline.eventRecorded` trees into Chrome trace events (`Tracing.dataCollected`), mapping rendering frames, script evaluations, timer installations, and throttled screenshots [tests/services/test_web_protocol/profiling/webkit_timeline_events_page.json:1-112]().

Sources: [pymobiledevice3/services/web_protocol/cdp_profiling.py:1-160](), [tests/services/test_web_protocol/profiling/README.md:1-13]()

---

## Tracing and Screencast (`cdp_trace.py`, `cdp_screencast.py`)

### Protocol Tracing (`cdp_trace.py`)
`ProtocolTrace` logs raw protocol exchanges between the bridge and editors using translation maps (`BRIDGE_TO_EDITOR`, `EDITOR_TO_BRIDGE`) [pymobiledevice3/services/web_protocol/cdp_trace.py:1-43](), allowing inspection and replay of CDP sessions for debugging and test harness verification [tests/services/test_web_protocol/test_cdp_server.py:44-46]().

### Screencast Support (`cdp_screencast.py`)
The `ScreenCast` class streams visual representations of device pages to the DevTools frontend [pymobiledevice3/services/web_protocol/cdp_screencast.py:16-38](). It periodically calls `Page.snapshotRect` via WIR, scales images using Pillow, and emits `Page.screencastFrame` events [pymobiledevice3/services/web_protocol/cdp_screencast.py:39-161]().

Sources: [pymobiledevice3/services/web_protocol/cdp_trace.py:1-43](), [pymobiledevice3/services/web_protocol/cdp_screencast.py:16-161]()

---

## CLI and Device Usage

### Starting the Server
The CDP server is launched via the `webinspector cdp` command group [docs/guides/webview-debugging.md:3-26]().

```bash
pymobiledevice3 webinspector cdp
```

### Device Prerequisites
To allow inspection, **Web Inspector** must be enabled on the target device [docs/guides/webview-debugging.md:9-20]():
- **iOS 18+**: `Settings -> Apps -> Safari -> Advanced -> Web Inspector` [docs/guides/webview-debugging.md:11-12]()
- **iOS < 18**: `Settings -> Safari -> Advanced -> Web Inspector` [docs/guides/webview-debugging.md:13-13]()

Sources: [docs/guides/webview-debugging.md:1-26](), [pymobiledevice3/services/web_protocol/cdp_server.py:1-51]()

---

# Page: Firmware Restoration and Recovery

# Firmware Restoration and Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/cli/restore.py](pymobiledevice3/cli/restore.py)
- [pymobiledevice3/irecv.py](pymobiledevice3/irecv.py)
- [pymobiledevice3/restore/base_restore.py](pymobiledevice3/restore/base_restore.py)
- [pymobiledevice3/restore/device.py](pymobiledevice3/restore/device.py)
- [pymobiledevice3/restore/img4.py](pymobiledevice3/restore/img4.py)
- [pymobiledevice3/restore/recovery.py](pymobiledevice3/restore/recovery.py)
- [pymobiledevice3/restore/restore.py](pymobiledevice3/restore/restore.py)
- [pymobiledevice3/restore/tss.py](pymobiledevice3/restore/tss.py)
- [tests/test_restore_device_repr.py](tests/test_restore_device_repr.py)

</details>



This page documents the firmware restoration and recovery system in `pymobiledevice3`, which enables updating, restoring, and erasing iOS devices using IPSW files. The system handles the complete restore workflow including TSS (Ticket Signing Service) communication with Apple for signature verification, recovery mode management, and personalized component delivery to the device [pymobiledevice3/restore/restore.py:121-131](), [pymobiledevice3/restore/tss.py:109-116](), [pymobiledevice3/restore/recovery.py:24-34]().

For application management operations, see [File System, Apps and Data Access](#7). For device pairing and connection establishment, see [LockdownClient and Device Connection](#2.1).

Sources: [pymobiledevice3/restore/restore.py:78-167](), [pymobiledevice3/restore/tss.py:109-115](), [pymobiledevice3/restore/recovery.py:24-31](), [pymobiledevice3/irecv.py:78-83](), [pymobiledevice3/restore/img4.py:129-132]()

---

## Purpose and Scope

The restore subsystem provides:
- **IPSW-based updates/restores**: Update devices in place or perform factory reset (erase) via the `Restore` class [pymobiledevice3/restore/restore.py:121-131]().
- **TSS communication**: Request signed SHSH blobs from Apple's TSS server for component personalization using `TSSRequest` [pymobiledevice3/restore/tss.py:109-116]().
- **Recovery mode management**: Enter/exit recovery mode, boot ramdisks, and interact with iBoot via the `Recovery` class [pymobiledevice3/restore/recovery.py:24-34]().
- **DFU mode handling**: Low-level USB communication for devices in DFU (Device Firmware Update) mode using `IRecv` [pymobiledevice3/irecv.py:78-83]().
- **Component personalization**: Stitch IMG4 tickets into firmware components for device-specific signing using `stitch_component` [pymobiledevice3/restore/img4.py:129-131]().
- **Data request dispatch**: Handle `restored` daemon requests for filesystem, baseband, NOR, and other data via message loops [pymobiledevice3/restore/restore.py:48-68]().

This system operates at a lower level than standard lockdown services and requires direct USB access. It supports both normal update workflows (preserving user data) and erase workflows (factory reset).

Sources: [pymobiledevice3/restore/restore.py:48-131](), [pymobiledevice3/restore/tss.py:109-116](), [pymobiledevice3/restore/recovery.py:24-34](), [pymobiledevice3/irecv.py:78-83](), [pymobiledevice3/restore/img4.py:129-131]()

---

## Architecture Overview

The restore system is organized into distinct layers handling workflow orchestration, device communication, TSS interaction, and component preparation.

### Restore System Architecture

```mermaid
graph TB
    subgraph "CLI Layer"
        RestoreCLI["pymobiledevice3.cli.restore"]
    end
    
    subgraph "Orchestration Layer"
        Restore["Restore Class<br/>restore.py:121"]
        Recovery["Recovery Class<br/>recovery.py:24"]
        BaseRestore["BaseRestore Class<br/>base_restore.py:24"]
    end
    
    subgraph "Device Communication"
        Device["Device Wrapper<br/>device.py:9"]
        IRecv["IRecv Interface<br/>irecv.py:78"]
        RestoredClient["RestoredClient<br/>restore.py:36"]
    end
    
    subgraph "Signature & Personalization"
        TSSRequest["TSSRequest<br/>tss.py:109"]
        TSSResponse["TSSResponse<br/>tss.py:87"]
        IMG4Stitch["stitch_component()<br/>img4.py:129"]
    end
    
    subgraph "Data Providers"
        ASRClient["ASRClient<br/>asr.py:22"]
        IPSW["IPSW Parser<br/>ipsw_parser.ipsw"]
    end
    
    RestoreCLI --> Restore
    RestoreCLI --> Recovery
    
    Restore --> BaseRestore
    Recovery --> BaseRestore
    
    Restore --> RestoredClient
    Restore --> ASRClient
    Recovery --> IRecv
    
    BaseRestore --> Device
    BaseRestore --> TSSRequest
    BaseRestore --> IMG4Stitch
    
    Device --> IRecv
    
    TSSRequest --> TSSResponse
    IMG4Stitch --> TSSResponse
    
    BaseRestore --> IPSW
```

Sources: [pymobiledevice3/restore/restore.py:36-131](), [pymobiledevice3/restore/recovery.py:24-34](), [pymobiledevice3/restore/base_restore.py:24-30](), [pymobiledevice3/restore/device.py:9-18](), [pymobiledevice3/cli/restore.py:51-55](), [pymobiledevice3/restore/asr.py:22]()

---

## Bridge to Code Entities

To map logical restoration concepts to concrete implementation code in the codebase, the following diagrams link system subsystems directly to their defining classes and modules.

### Component-to-Code Mapping

```mermaid
graph LR
    subgraph "Logical System"
        L_Restore["Restore Pipeline"]
        L_TSS["TSS Signing"]
        L_Recovery["Recovery & DFU"]
        L_IMG4["IMG4 Stitching"]
    end

    subgraph "Code Entities"
        C_Restore["Restore (restore.py:121)"]
        C_TSS["TSSRequest (tss.py:109)"]
        C_Recovery["Recovery (recovery.py:24)"]
        C_IRecv["IRecv (irecv.py:78)"]
        C_IMG4["stitch_component (img4.py:129)"]
    end

    L_Restore --> C_Restore
    L_TSS --> C_TSS
    L_Recovery --> C_Recovery
    L_Recovery --> C_IRecv
    L_IMG4 --> C_IMG4
```

Sources: [pymobiledevice3/restore/restore.py:121](), [pymobiledevice3/restore/tss.py:109](), [pymobiledevice3/restore/recovery.py:24](), [pymobiledevice3/irecv.py:78](), [pymobiledevice3/restore/img4.py:129]()

### Service State Machine Mapping

```mermaid
graph TD
    subgraph "Device Modes"
        Normal["Normal Mode<br/>(LockdownClient)"]
        RecoveryMode["Recovery Mode<br/>(IRecv)"]
        DFUMode["DFU Mode<br/>(IRecv)"]
        RestoreMode["Restore Mode<br/>(RestoredClient)"]
    end

    Normal -->|restore_update_task| RecoveryMode
    DFUMode -->|boot_ramdisk| RestoreMode
    RecoveryMode -->|boot_ramdisk| RestoreMode
    RestoreMode -->|StatusMsg 0| Normal
```

Sources: [pymobiledevice3/cli/restore.py:190-210](), [pymobiledevice3/restore/recovery.py:39-44](), [pymobiledevice3/restore/restore.py:121-135]()

---

## Sub-Topics and Child Pages

- **[Restore Process Overview](#9.1)** — High-level flow from CLI (`restore update/erase/ramdisk`) to the restored message loop, personalization pipeline, IPSW parsing, activation, and FDR/ASR helpers. For details, see [pymobiledevice3/restore/restore.py:121-151]().
- **[TSS Request and Response Handling](#9.2)** — Detail TSS communication for SHSH retrieval, APTicket/BBTicket signing, `TSSRequest` parameters, `RestoreRequestRules`, and batch prefetch tooling. For details, see [pymobiledevice3/restore/tss.py:109-173]().
- **[Recovery Mode and Device State Transitions](#9.3)** — Explain transitions from normal/DFU to recovery to restore mode, `boot_ramdisk()`, iBSS/iBEC upload, and restore constants. For details, see [pymobiledevice3/restore/recovery.py:24-34]().
- **[IMG4 Component Personalization](#9.4)** — Document IMG4 format (`IM4P`/`IM4M`/`IM4R`), the stitching pipeline, `ftab`, baseband MBN stitching, and firmware updater components. For details, see [pymobiledevice3/restore/img4.py:129-168]().
- **[Restore Message Handler System](#9.5)** — Explain `DataRequestMsg`/`ProgressMsg`/`StatusMsg` dispatch, handler tables, known errors, ASR streaming, and URL asset proxying. For details, see [pymobiledevice3/restore/restore.py:48-87]().
- **[IRecv Interface and DFU Mode](#9.6)** — Detail IRecv USB communication in DFU/recovery, PyUSB transfers, ECID/CPID/BDID identification, and the `irecv_devices` hardware database. For details, see [pymobiledevice3/irecv.py:78-138]().

Sources: [pymobiledevice3/restore/restore.py:48-151](), [pymobiledevice3/restore/tss.py:109-173](), [pymobiledevice3/restore/recovery.py:24-34](), [pymobiledevice3/restore/img4.py:129-168](), [pymobiledevice3/irecv.py:78-138]()

---

## Restore Workflow Summary

The typical restore pipeline involves a sequence of state transitions and data transfers coordinated across multiple classes.

### Restoration Pipeline Logic

```mermaid
sequenceDiagram
    participant CLI as restore.py CLI
    participant R as Restore Class
    participant REC as Recovery Class
    participant TSS as TSSRequest
    participant DEV as Device (iBoot/Restored)

    CLI->>R: update(ipsw, device)
    R->>REC: get_tss_response()
    REC->>TSS: send_receive()
    TSS-->>REC: TSSResponse (SHSH Blobs)
    REC->>DEV: upload_bootloaders(iBSS, iBEC)
    REC->>DEV: boot_ramdisk(RestoreRamDisk)
    DEV->>R: DataRequestMsg("SystemImageData")
    R->>DEV: send_filesystem(ASR)
    DEV->>R: StatusMsg(0)
    R->>CLI: Restore Finished
```

| Phase | Component | Action |
|---|---|---|
| **Preparation** | `BaseRestore` | Parse `BuildManifest.plist` to find the correct `BuildIdentity` based on `HardwareModel` and `Behavior` [pymobiledevice3/restore/base_restore.py:34-52](). |
| **Signing** | `TSSRequest` | Send device nonces and component digests to Apple for signing via TSS requests [pymobiledevice3/restore/tss.py:109-115](). |
| **Booting** | `Recovery` | Upload personalized iBSS/iBEC and boot the Restore Ramdisk via `reconnect_irecv()` [pymobiledevice3/restore/recovery.py:39-44](). |
| **Restore** | `Restore` | Respond to `restored` data requests for OS, Baseband, and Trust data [pymobiledevice3/restore/restore.py:48-68](). |
| **Finalize** | `RestoredClient` | Receive `StatusMsg` indicating completion or failure, mapping to `known_errors` [pymobiledevice3/restore/restore.py:78-87](). |

Sources: [pymobiledevice3/restore/restore.py:48-87](), [pymobiledevice3/restore/recovery.py:39-44](), [pymobiledevice3/restore/base_restore.py:34-52](), [pymobiledevice3/restore/tss.py:109-115]()

---

# Page: Restore Process Overview

# Restore Process Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/cli/activation.py](pymobiledevice3/cli/activation.py)
- [pymobiledevice3/cli/restore.py](pymobiledevice3/cli/restore.py)
- [pymobiledevice3/irecv.py](pymobiledevice3/irecv.py)
- [pymobiledevice3/restore/asr.py](pymobiledevice3/restore/asr.py)
- [pymobiledevice3/restore/base_restore.py](pymobiledevice3/restore/base_restore.py)
- [pymobiledevice3/restore/device.py](pymobiledevice3/restore/device.py)
- [pymobiledevice3/restore/fdr.py](pymobiledevice3/restore/fdr.py)
- [pymobiledevice3/restore/ftab.py](pymobiledevice3/restore/ftab.py)
- [pymobiledevice3/restore/img4.py](pymobiledevice3/restore/img4.py)
- [pymobiledevice3/restore/recovery.py](pymobiledevice3/restore/recovery.py)
- [pymobiledevice3/restore/restore.py](pymobiledevice3/restore/restore.py)
- [pymobiledevice3/restore/restored_client.py](pymobiledevice3/restore/restored_client.py)
- [pymobiledevice3/restore/tss.py](pymobiledevice3/restore/tss.py)
- [pymobiledevice3/services/mobile_activation.py](pymobiledevice3/services/mobile_activation.py)
- [pymobiledevice3/utils.py](pymobiledevice3/utils.py)
- [tests/test_restore_device_repr.py](tests/test_restore_device_repr.py)
- [tests/test_restore_fdr_retry.py](tests/test_restore_fdr_retry.py)

</details>



## Purpose and Scope

The restore process in `pymobiledevice3` is a high-level orchestration system responsible for firmware updates, device erasure, and recovery operations. It implements a message-driven, asynchronous state machine that communicates with the device's `restored` daemon (`RestoredClient`) `[pymobiledevice3/restore/restored_client.py:14-48]()`. This process handles the complex pipeline of component personalization via TSS (Ticket Submission Service), filesystem transfer via the ASR (Apple Software Restore) protocol (`ASRClient`) `[pymobiledevice3/restore/asr.py:22-137]()`, and coordination with FDR (`FDRClient`) `[pymobiledevice3/restore/fdr.py:44-77]()` and device activation services (`MobileActivationService`) `[pymobiledevice3/services/mobile_activation.py:57-75]()`.

Sources: `[pymobiledevice3/cli/restore.py:1-217]()`, `[pymobiledevice3/restore/restored_client.py:14-96]`, `[pymobiledevice3/restore/asr.py:22-137]`, `[pymobiledevice3/restore/fdr.py:44-220]`, `[pymobiledevice3/services/mobile_activation.py:57-75]()`

---

## Architecture and Class Hierarchy

The restore logic centers around the `Restore` class (in `pymobiledevice3/restore/restore.py`), which inherits from `BaseRestore` `[pymobiledevice3/restore/restore.py:121-131]()`. It coordinates with the `Recovery` class for low-level boot operations `[pymobiledevice3/restore/recovery.py:24-38]()`, `RestoredClient` for protocol messaging `[pymobiledevice3/restore/restored_client.py:14-48]()`, `ASRClient` for filesystem streaming `[pymobiledevice3/restore/asr.py:22-137]()`, and `FDRClient` for device repair services `[pymobiledevice3/restore/fdr.py:44-77]()`.

### Diagram: Restore Subsystem Architecture (Natural Language to Code Entity Space)

```mermaid
graph TB
    CLI["CLI Command Group<br/>pymobiledevice3/cli/restore.py:cli"] --> RestoreRunner["Restore Orchestrator<br/>pymobiledevice3/restore/restore.py:Restore"]
    RestoreRunner --> BaseRestore["Base Restore Logic<br/>pymobiledevice3/restore/base_restore.py:BaseRestore"]
    RestoreRunner --> RecoveryMgr["Recovery Controller<br/>pymobiledevice3/restore/recovery.py:Recovery"]
    RestoreRunner --> RestoredSvc["Restored Client<br/>pymobiledevice3/restore/restored_client.py:RestoredClient"]
    RestoreRunner --> AsrSvc["ASR Streaming Client<br/>pymobiledevice3/restore/asr.py:ASRClient"]
    RestoreRunner --> FdrSvc["FDR Service Client<br/>pymobiledevice3/restore/fdr.py:FDRClient"]
    BaseRestore --> IpswParser["IPSW Parser<br/>ipsw_parser/ipsw.py:IPSW"]
```

Sources: `[pymobiledevice3/cli/restore.py:51-217]`, `[pymobiledevice3/restore/restored_client.py:14-48]`, `[pymobiledevice3/restore/asr.py:22-45]`, `[pymobiledevice3/restore/fdr.py:44-77]`

**Key Class Roles:**
*   `Restore`: Main orchestrator managing the restore message loop and dispatching data requests `[pymobiledevice3/restore/restore.py:121-164]()`.
*   `BaseRestore`: Shared initialization base handling build identity scanning and validation `[pymobiledevice3/restore/base_restore.py:24-62]()`.
*   `Recovery`: Low-level recovery controller handling boot operations, nonce gathering, and TSS record acquisition `[pymobiledevice3/restore/recovery.py:24-38]()`.
*   `RestoredClient`: Manages connection to `com.apple.mobile.restored` service over port 62078 `[pymobiledevice3/restore/restored_client.py:14-48]()`.
*   `ASRClient`: Handles Apple Software Restore streaming, validation, and out-of-band data chunk requests `[pymobiledevice3/restore/asr.py:22-137]()`.
*   `FDRClient`: Manages Flash Device Record (FDR) control and connection handshakes `[pymobiledevice3/restore/fdr.py:44-77]()`.

Sources: `[pymobiledevice3/restore/restore.py:121-164]`, `[pymobiledevice3/restore/base_restore.py:24-62]`, `[pymobiledevice3/restore/recovery.py:24-38]`, `[pymobiledevice3/restore/restored_client.py:14-48]`, `[pymobiledevice3/restore/asr.py:22-138]`, `[pymobiledevice3/restore/fdr.py:44-77]`

---

## The Restore Message Loop and Message Dispatcher

Once the device boots the restore ramdisk, it starts the `restored` service on port 62078 (`RestoredClient.SERVICE_PORT`) `[pymobiledevice3/restore/restored_client.py:16-17]()`. The host enters a message loop, receiving Plist-encoded dictionaries via `RestoredClient.recv()` and dispatching them `[pymobiledevice3/restore/restored_client.py:92-96]()`.

| Message Type / Field | Handler Function / Mechanism | Description |
| :--- | :--- | :--- |
| `FirmwareUpdaterData` | `firmware_response_messages` | Splits firmware updater replies into ticket segments and chunks bounded by `FIRMWARE_DATA_MAX_CHUNK_SIZE` (`0x40000`) `[pymobiledevice3/restore/restore.py:48-68]()`. |
| `RestoredClient` Messaging | `RestoredClient.send()` / `RestoredClient.recv()` | Raw asynchronous dictionary transmission over the underlying `ServiceConnection` `[pymobiledevice3/restore/restored_client.py:92-96]()`. |
| Known Errors Table | `known_errors` | Maps critical error codes (e.g., `6` for disk failure, `27` for mount failure, `1015` for baseband update error) to human-readable descriptions `[pymobiledevice3/restore/restore.py:78-87]()`. |

Sources: `[pymobiledevice3/restore/restore.py:48-88]`, `[pymobiledevice3/restore/restored_client.py:79-96]`

---

## Component Personalization Pipeline

Firmware components require stitching with a TSS ticket (`ApImg4Ticket`) before transmission to the device `[pymobiledevice3/restore/img4.py:129-168]()`.

### Diagram: Personalization and TSS Data Flow (Natural Language to Code Entity Space)

```mermaid
graph LR
    subgraph "Code Entities"
        IpswExtract["IPSW.get_component<br/>ipsw_parser/ipsw.py"]
        TssClient["TSSRequest<br/>pymobiledevice3/restore/tss.py"]
        Stitcher["stitch_component<br/>pymobiledevice3/restore/img4.py"]
    end

    subgraph "External Targets"
        AppleTssServer["Apple TSS Controller<br/>gs.apple.com"]
        TargetDevice["Device Hardware<br/>DeviceDep"]
    end

    TargetDevice --> TssClient
    TssClient --> AppleTssServer
    AppleTssServer --> TssTicket["IM4M Ticket"]
    IpswExtract --> Stitcher
    TssTicket --> Stitcher
    Stitcher --> SignedComponent["Personalized IMG4"]
```

Sources: `[pymobiledevice3/cli/restore.py:51-173]`, `[pymobiledevice3/restore/asr.py:22-137]`, `[pymobiledevice3/restore/img4.py:129-168]`

**Implementation Details:**
*   `TSSRequest` builds signing requests containing host platform info, version strings, device ECID, nonces, and manifest tags `[pymobiledevice3/restore/tss.py:109-115]()`.
*   `TSSRequest.apply_restore_request_rules()` parses conditional rules from the build manifest to adapt signing entries based on production and security modes `[pymobiledevice3/restore/tss.py:118-155]()`.
*   Components are extracted from the `IPSW` bundle and signed using `stitch_component()` via `pyimg4` wrappers, injecting `IM4P` data, ticket hashes (`ApImg4Ticket`), and optional `IM4R` restore properties (`COMPONENT_FOURCC`) `[pymobiledevice3/restore/img4.py:129-168]()`.
*   Device capabilities and parameters are queried uniformly via the `Device` class supporting both lockdown and `irecv` transports `[pymobiledevice3/restore/device.py:9-112]()`.

Sources: `[pymobiledevice3/restore/tss.py:109-173]`, `[pymobiledevice3/restore/img4.py:129-168]`, `[pymobiledevice3/restore/device.py:9-112]`

---

## Specialized Data Handlers and ASR Streaming

When the device requests filesystem payload delivery during restore, `ASRClient` takes over network operations `[pymobiledevice3/restore/asr.py:22-137]()`.

*   `ASRClient.connect()` binds to the ASR sync port (default `DEFAULT_ASR_SYNC_PORT`) and receives initialization commands `[pymobiledevice3/restore/asr.py:22-60]()`.
*   `ASRClient.perform_validation()` sends payload metadata and handles `OOBData` (out-of-band data) requests by seeking into the filesystem image and streaming requested blocks `[pymobiledevice3/restore/asr.py:22-137]()`.
*   `ASRClient.send_payload()` reads payload chunks and streams them with progress bars and chunk management `[pymobiledevice3/restore/asr.py:22-137]()`.

Sources: `[pymobiledevice3/restore/asr.py:22-137]`

---

## Restore Options and Variants

Restore behaviors are determined by the `Behavior` enumeration (`Behavior.Update` vs. `Behavior.Erase`) which selects between `RESTORE_VARIANT_UPGRADE_INSTALL` and `RESTORE_VARIANT_ERASE_INSTALL` build identities `[pymobiledevice3/restore/base_restore.py:19-45]()`. `BaseRestore` extracts the appropriate `BuildIdentity` from the `BuildManifest.plist` matching the device's hardware model and target variant `[pymobiledevice3/restore/base_restore.py:24-62]()`.

Sources: `[pymobiledevice3/restore/base_restore.py:19-62]`

---

## CLI Entry Points

The `restore` command group provides access to core recovery and restoration workflows `[pymobiledevice3/cli/restore.py:51-55]()`:
*   `restore update` / `restore erase`: Invokes `restore_update_task()` to execute firmware upgrades or device wipes with optional TSS batching and FDR bypass flags `[pymobiledevice3/cli/restore.py:190-214]()`.
*   `restore shell`: Launches an interactive IPython shell preloaded with the `irecv` instance for low-level recovery command execution `[pymobiledevice3/cli/restore.py:43-47]()`.
*   `MobileActivationService`: Manages device activation against Apple's activation servers (`com.apple.mobileactivationd`), handling session creation, form submission, and DRM handshakes `[pymobiledevice3/services/mobile_activation.py:57-147]()`.

Sources: `[pymobiledevice3/cli/restore.py:43-214]`, `[pymobiledevice3/services/mobile_activation.py:57-147]`

---

# Page: TSS Request and Response Handling

# TSS Request and Response Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codex/skills/tss-batch-prefetch/SKILL.md](.codex/skills/tss-batch-prefetch/SKILL.md)
- [.codex/skills/tss-batch-prefetch/references/chip-stability-matrix.md](.codex/skills/tss-batch-prefetch/references/chip-stability-matrix.md)
- [.codex/skills/tss-batch-prefetch/references/diff-against-ramrod.py.template](.codex/skills/tss-batch-prefetch/references/diff-against-ramrod.py.template)
- [.codex/skills/tss-batch-prefetch/references/dryrun-batched.py.template](.codex/skills/tss-batch-prefetch/references/dryrun-batched.py.template)
- [pymobiledevice3/cli/restore.py](pymobiledevice3/cli/restore.py)
- [pymobiledevice3/irecv.py](pymobiledevice3/irecv.py)
- [pymobiledevice3/restore/base_restore.py](pymobiledevice3/restore/base_restore.py)
- [pymobiledevice3/restore/device.py](pymobiledevice3/restore/device.py)
- [pymobiledevice3/restore/img4.py](pymobiledevice3/restore/img4.py)
- [pymobiledevice3/restore/recovery.py](pymobiledevice3/restore/recovery.py)
- [pymobiledevice3/restore/restore.py](pymobiledevice3/restore/restore.py)
- [pymobiledevice3/restore/tss.py](pymobiledevice3/restore/tss.py)
- [tests/test_restore_device_repr.py](tests/test_restore_device_repr.py)
- [tests/test_restore_tss_batch.py](tests/test_restore_tss_batch.py)
- [tests/test_tss_cryptex1.py](tests/test_tss_cryptex1.py)

</details>



This document details the TSS (Tattletale Signature Server) request and response handling system used during iOS firmware restoration and component personalization. TSS is Apple's signing server that validates and personalizes firmware components for specific target devices. This page covers the mechanics of constructing TSS requests via `TSSRequest`, transmitting them to Apple's signing servers (`TSS_CONTROLLER_ACTION_URL`), applying conditional `RestoreRequestRules`, processing signed responses (SHSH blobs) via `TSSResponse`, and utilizing the batch prefetch tooling (`--tss-batch`) [pymobiledevice3/restore/tss.py:49-116](), [pymobiledevice3/restore/restore.py:90-159](). For the broader restore process, see [pymobiledevice3/restore/restore.py:78-150](). For how TSS responses are utilized in IMG4 personalization, see [pymobiledevice3/restore/img4.py:129-168]().

---

## Overview of TSS Request/Response Flow

TSS request and response handling acts as the cryptographic handshake between `pymobiledevice3` and Apple's authorization infrastructure. The lifecycle comprises:

1. **Request Construction** — Building plist dictionaries combining device identity parameters, build manifest components, and anti-replay nonces using `TSSRequest` [pymobiledevice3/restore/tss.py:109-116]().
2. **HTTP Transmission** — Posting serialized plists to `TSS_CONTROLLER_ACTION_URL` (`http://gs.apple.com/TSS/controller?action=2`) via `TSSRequest` methods [pymobiledevice3/restore/tss.py:49-49]().
3. **Response Parsing** — Wrapping the signed payload inside `TSSResponse` [pymobiledevice3/restore/tss.py:87-107]() to expose properties like `ap_img4_ticket` and `bb_ticket`.
4. **Ticket Storage & Caching** — Caching responses for individual components or batch-prefetched peripherals to prevent firmware downgrade attacks and satisfy runtime `DataRequestMsg` handlers [pymobiledevice3/restore/restore.py:90-119]().

Sources: [pymobiledevice3/restore/tss.py:49-54](), [pymobiledevice3/restore/tss.py:109-116](), [pymobiledevice3/restore/restore.py:90-119]()

---

## TSSRequest Class Architecture

### Request Construction Pipeline

The `TSSRequest` class [pymobiledevice3/restore/tss.py:109-173]() manages request building through an internal dictionary (`self._request`) initialized with standard headers [pymobiledevice3/restore/tss.py:111-115]() such as `@HostPlatformInfo`, `@VersionInfo` (`TSS_CLIENT_VERSION_STRING`), and a unique `@UUID`.

Title: TSSRequest Construction and Submission Pipeline
```mermaid
graph TB
    subgraph "Code Entity Space"
        Init["TSSRequest.__init__()<br/>pymobiledevice3/restore/tss.py"]
        ReqDict["self._request dict<br/>pymobiledevice3/restore/tss.py"]
        AddTags["TSSRequest.add_tags()<br/>pymobiledevice3/restore/tss.py"]
        SetDefault["TSSRequest.setdefault_tags()<br/>pymobiledevice3/restore/tss.py"]
        ApplyRules["TSSRequest.apply_restore_request_rules()<br/>pymobiledevice3/restore/tss.py"]
    end

    Init --> ReqDict
    ReqDict --> AddTags
    ReqDict --> SetDefault
    ReqDict --> ApplyRules

    subgraph "Natural Language Space"
        HostMeta["Platform & Version Headers"]
        DeviceAttrs["ECID, ChipID, BoardID"]
        ManifestComps["BuildManifest Components"]
        Nonces["ApNonce, ApSepNonce"]
        Rules["RestoreRequestRules Evaluation"]
    end

    HostMeta -.-> ReqDict
    DeviceAttrs -.-> AddTags
    ManifestComps -.-> SetDefault
    Rules -.-> ApplyRules
```
Sources: [pymobiledevice3/restore/tss.py:109-173](), [pymobiledevice3/restore/tss.py:118-155]()

### TSSResponse Wrapper

`TSSResponse` [pymobiledevice3/restore/tss.py:87-107]() subclasses `dict` to provide property-based accessors for signed tickets:
* **`ap_img4_ticket`** [pymobiledevice3/restore/tss.py:89-95]() — Retrieves `ApImg4Ticket` or raises `PyMobileDevice3Exception`.
* **`bb_ticket`** [pymobiledevice3/restore/tss.py:97-99]() — Retrieves `BBTicket` if present.
* **`get_path_by_entry(component)`** [pymobiledevice3/restore/tss.py:101-106]() — Looks up file paths associated with a signed component entry.

Title: TSSResponse Dictionary Wrapper
```mermaid
graph LR
    subgraph "Code Entity Space"
        TSSResp["TSSResponse(dict)<br/>pymobiledevice3/restore/tss.py"]
        ApProp["TSSResponse.ap_img4_ticket<br/>pymobiledevice3/restore/tss.py"]
        BbProp["TSSResponse.bb_ticket<br/>pymobiledevice3/restore/tss.py"]
        GetPath["TSSResponse.get_path_by_entry()<br/>pymobiledevice3/restore/tss.py"]
    end

    TSSResp --> ApProp
    TSSResp --> BbProp
    TSSResp --> GetPath

    subgraph "Data Access"
        GetAp["self.get('ApImg4Ticket')"]
        GetBb["self.get('BBTicket')"]
        GetComp["self.get(component).get('Path')"]
    end

    ApProp --> GetAp
    BbProp --> GetBb
    GetPath --> GetComp
```
Sources: [pymobiledevice3/restore/tss.py:87-107]()

---

## Tag Construction and Parameters

### Common Tags and Device Identity

The `add_common_tags()` method copies baseline device parameters into the request dictionary, including `ApECID`, `UniqueBuildID`, `ApChipID`, `ApBoardID`, and `ApSecurityDomain`.

Title: Common Tag Construction
```mermaid
graph LR
    Params["parameters dict<br/>pymobiledevice3/restore/recovery.py"] --> AddCommon["TSSRequest.add_common_tags()<br/>pymobiledevice3/restore/tss.py"]
    AddCommon --> Req["self._request<br/>pymobiledevice3/restore/tss.py"]
```
Sources: [pymobiledevice3/restore/tss.py:163-172](), [pymobiledevice3/restore/recovery.py:70-95]()

---

## Component-Specific TSS Requests

### Cryptex1 (iOS 16+) Subsystems
* **Cryptex1**: Built via dedicated request tags utilizing `cryptex1_udid()` (Chip ID + ECID big-endian concatenation) [pymobiledevice3/restore/tss.py:56-66]() and filtering for `Personalize: True` manifest items [tests/test_tss_cryptex1.py:92-100]().

Sources: [pymobiledevice3/restore/tss.py:56-66](), [tests/test_tss_cryptex1.py:92-100]()

---

## TSS Batch Prefetching (`--tss-batch`)

Starting with newer iOS versions, `pymobiledevice3` supports collapsing standalone TSS POSTs for peripheral updaters into a single batched network request sent alongside the AP TSS request [.codex/skills/tss-batch-prefetch/SKILL.md:10-31]().

* **TrackedPrefetch and PrefetchedTicket**: Dataclasses defined in `pymobiledevice3/restore/restore.py` that encapsulate peripheral updaters, nonces, and signed responses [pymobiledevice3/restore/restore.py:90-119]().
* **Execution Flow**: `Restore` prepares peripheral ticket requests from `PreflightInfo.DeviceInfo` before entering recovery, sending them as "riders" in the AP TSS request via `Recovery._send_tss_request()` [pymobiledevice3/restore/restore.py:146-159](), [pymobiledevice3/restore/recovery.py:32-37](), [pymobiledevice3/restore/recovery.py:159-169]().
* **Outcome Tracking**: During the restore phase, individual updater outcomes (`hit`, `miss-nodrift`, `miss-drift`) are tracked in `_tss_prefetch_outcomes` [pymobiledevice3/restore/restore.py:152-159]().

Sources: [.codex/skills/tss-batch-prefetch/SKILL.md:10-41](), [pymobiledevice3/restore/restore.py:90-159](), [pymobiledevice3/restore/recovery.py:32-37](), [pymobiledevice3/restore/recovery.py:159-169]()

---

## RestoreRequestRules Processing

The static method `apply_restore_request_rules()` [pymobiledevice3/restore/tss.py:118-155]() evaluates conditions against device parameters (`ApProductionMode`, `ApSecurityMode`, `ApSupportsImg4`, `DemotionPolicy`, `ApInRomDFU`) [pymobiledevice3/restore/tss.py:128-138]() and injects matching action key-values into TSS component entries [pymobiledevice3/restore/tss.py:147-154]().

Sources: [pymobiledevice3/restore/tss.py:118-155]()

---

## Related Code Entities

| Class / Function | File Path | Role |
| :--- | :--- | :--- |
| `TSSRequest` | [pymobiledevice3/restore/tss.py:109-116]() | Builder class for generating TSS payloads. |
| `TSSResponse` | [pymobiledevice3/restore/tss.py:87-87]() | Container for signed SHSH response tickets. |
| `Recovery.get_tss_response` | [pymobiledevice3/restore/recovery.py:69-158]() | Recovery mode orchestrator for gathering nonces and calling `_send_tss_request()`. |
| `Recovery._send_tss_request` | [pymobiledevice3/restore/recovery.py:159-169]() | Posts AP request carrying pending `tss_riders` for batch prefetch. |
| `stitch_component` | [pymobiledevice3/restore/img4.py:129-168]() | Personalizes IMG4 payloads using `TSSResponse.ap_img4_ticket`. |
| `apply_restore_request_rules` | [pymobiledevice3/restore/tss.py:118-155]() | Evaluates build manifest conditions against device capabilities. |
| `TrackedPrefetch` / `PrefetchedTicket` | [pymobiledevice3/restore/restore.py:90-119]() | Dataclasses for tracking batched peripheral TSS prefetch requests and responses. |

Sources: [pymobiledevice3/restore/tss.py](), [pymobiledevice3/restore/recovery.py](), [pymobiledevice3/restore/img4.py](), [pymobiledevice3/restore/restore.py]()

---

# Page: Recovery Mode and Device State Transitions

# Recovery Mode and Device State Transitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/cli/restore.py](pymobiledevice3/cli/restore.py)
- [pymobiledevice3/irecv.py](pymobiledevice3/irecv.py)
- [pymobiledevice3/restore/base_restore.py](pymobiledevice3/restore/base_restore.py)
- [pymobiledevice3/restore/consts.py](pymobiledevice3/restore/consts.py)
- [pymobiledevice3/restore/device.py](pymobiledevice3/restore/device.py)
- [pymobiledevice3/restore/img4.py](pymobiledevice3/restore/img4.py)
- [pymobiledevice3/restore/preflight.py](pymobiledevice3/restore/preflight.py)
- [pymobiledevice3/restore/recovery.py](pymobiledevice3/restore/recovery.py)
- [pymobiledevice3/restore/restore.py](pymobiledevice3/restore/restore.py)
- [pymobiledevice3/restore/tss.py](pymobiledevice3/restore/tss.py)
- [pymobiledevice3/services/restore_service.py](pymobiledevice3/services/restore_service.py)
- [tests/test_restore_device_repr.py](tests/test_restore_device_repr.py)
- [tests/test_restore_preflight.py](tests/test_restore_preflight.py)

</details>



## Purpose and Scope
This page details the low-level USB communication layer for iOS devices in DFU and recovery modes (`IRecv`), the `Device` abstraction layer, the `Recovery` orchestration class handling state transitions, `boot_ramdisk()`, iBSS/iBEC uploads, restore initialization constants, and device-side preflight interactions via `RestoreService`.

Sources: [pymobiledevice3/irecv.py:78-83](), [pymobiledevice3/restore/recovery.py:24-33](), [pymobiledevice3/restore/device.py:9-18](), [pymobiledevice3/services/restore_service.py:35-70]()

---

## Device Modes and USB Enumeration

An iOS device in a special boot state presents itself over USB with a specific product ID. The `Mode` enum in `pymobiledevice3/irecv.py` maps these USB product IDs to mode identifiers and provides recovery status properties.

| Mode Name | USB Product ID | `is_recovery` | Code Symbol |
|---|---|---|---|
| `RECOVERY_MODE_1` | `0x1280` | `True` | `Mode.RECOVERY_MODE_1` [pymobiledevice3/irecv.py:40]() |
| `RECOVERY_MODE_2` | `0x1281` | `True` | `Mode.RECOVERY_MODE_2` [pymobiledevice3/irecv.py:41]() |
| `RECOVERY_MODE_3` | `0x1282` | `True` | `Mode.RECOVERY_MODE_3` [pymobiledevice3/irecv.py:42]() |
| `RECOVERY_MODE_4` | `0x1283` | `True` | `Mode.RECOVERY_MODE_4` [pymobiledevice3/irecv.py:43]() |
| `WTF_MODE` | `0x1222` | `False` | `Mode.WTF_MODE` [pymobiledevice3/irecv.py:44]() |
| `DFU_MODE` | `0x1227` | `False` | `Mode.DFU_MODE` [pymobiledevice3/irecv.py:45]() |

Sources: [pymobiledevice3/irecv.py:39-46](), [pymobiledevice3/irecv.py:61-63]()

The `Mode.is_recovery` property evaluates to `True` for recovery variants and `False` for DFU/WTF. This controls whether `IRecv.send_buffer()` uses bulk or control transfers.

Title: "Device State Transition Architecture"
```mermaid
stateDiagram-v2
    direction LR
    NormalLockdown["LockdownClient (Normal)"] --> RecoveryMode["IRecv (Recovery)"]: "LockdownClient.enter_recovery()"
    RecoveryMode --> RecoveryMode: "IRecv.send_command('go')"
    DFUMode["IRecv (DFU_MODE)"] --> RecoveryMode: "Recovery.dfu_enter_recovery()\nsends iBSS via IRecv"
    RecoveryMode --> RestoreMode["RestoredClient (Restore)"]: "Recovery.enter_restore()\nsends ramdisk + kernelcache"
    RestoreMode --> NormalLockdown: "restore completes or reboots"
    RecoveryMode --> NormalLockdown: "IRecv.set_autoboot(True)\nIRecv.reboot()"
```
Sources: [pymobiledevice3/irecv.py:39-63](), [pymobiledevice3/restore/recovery.py:395-473]()

---

## The `IRecv` Class and Low-Level USB Interface

`IRecv` (`pymobiledevice3/irecv.py`) manages direct PyUSB (`usb.core`) communication with devices in DFU or recovery modes.

Title: "IRecv Class Structure and Hardware Mapping"
```mermaid
classDiagram
    class IRecv {
        +Mode mode
        +int ecid
        +int chip_id
        +int board_id
        +int ibfl
        +str iboot_version
        +bool is_image4_supported
        +str product_type
        +str hardware_model
        +int status
        +send_buffer(bytes buf)
        +reset()
        +ctrl_transfer(int bmRequestType, int bRequest)
        +set_interface_altsetting(int interface, int alternate_setting)
        -_reinit(int ecid, int timeout, bool is_recovery)
    }
    class Mode {
        <<enumeration>>
        RECOVERY_MODE_1
        RECOVERY_MODE_2
        RECOVERY_MODE_3
        RECOVERY_MODE_4
        WTF_MODE
        DFU_MODE
        +bool is_recovery
    }
    class IRecvDevice {
        +str product_type
        +str hardware_model
        +int board_id
        +int chip_id
        +str display_name
    }
    IRecv --> Mode : "uses"
    IRecv --> IRecvDevice : "_irecv_device lookup"
```
Sources: [pymobiledevice3/irecv.py:78-154](), [pymobiledevice3/irecv_devices.py:4-10](), [pymobiledevice3/irecv_devices.py:12-138]()

### Construction and Data Transfer
- `IRecv.__init__()`: Calls `_reinit()` which scans connected USB devices matching `APPLE_VENDOR_ID` (`0x05AC`) [pymobiledevice3/irecv.py:73-83]().
- `IRecv.send_buffer()`: Sends byte buffers using bulk endpoints (`0x8000` chunk size) for recovery mode, and control transfers (`0x800` chunk size) with state verification for DFU/WTF mode [pymobiledevice3/irecv.py:178-212]().

Sources: [pymobiledevice3/irecv.py:73-83](), [pymobiledevice3/irecv.py:178-212]()

---

## The `Device` Abstraction

`Device` (`pymobiledevice3/restore/device.py`) abstracts the underlying connection state, wrapping either a `LockdownClient` (normal mode) or an `IRecv` instance (recovery/DFU mode).

Title: "Device Abstraction Layer"
```mermaid
classDiagram
    class Device {
        -LockdownClient lockdown
        -IRecv irecv
        +get_is_lockdown() bool
        +get_is_irecv() bool
        +get_ecid() int
        +get_hardware_model() str
        +get_is_image4_supported() bool
        +get_ap_nonce() bytes
        +get_sep_nonce() bytes
    }
    Device --> LockdownClient : "normal mode"
    Device --> IRecv : "DFU or Recovery mode"
```
Sources: [pymobiledevice3/restore/device.py:9-163]()

---

## The `Recovery` Class and State Transitions

`Recovery` (`pymobiledevice3/restore/recovery.py`) inherits from `BaseRestore` and coordinates firmware uploads, component personalization, and state transitions.

Title: "Recovery Orchestration and Restore Pipeline"
```mermaid
classDiagram
    class BaseRestore {
        +IPSW ipsw
        +Device device
        +TSSResponse tss
        +BuildIdentity build_identity
        +get_personalized_data(str component_name, bytes data, TSSResponse tss, str path)
    }
    class Recovery {
        +TSSResponse tss_localpolicy
        +TSSResponse tss_recoveryos_root_ticket
        +str restore_boot_args
        +reconnect_irecv(bool is_recovery)
        +get_tss_response()
        +send_component(str name)
        +send_ibec()
        +send_ramdisk()
        +send_kernelcache()
        +enter_restore()
        +dfu_enter_recovery()
        +boot_ramdisk()
    }
    class Device {
        +IRecv irecv
        +LockdownClient lockdown
    }
    BaseRestore <|-- Recovery : "inherits"
    Recovery --> Device : "orchestrates"
    Recovery --> IRecv : "device.irecv"
```
Sources: [pymobiledevice3/restore/recovery.py:24-31](), [pymobiledevice3/restore/base_restore.py:24-30](), [pymobiledevice3/restore/device.py:9-18]()

---

## iBSS/iBEC Upload and `boot_ramdisk()`

The `Recovery.boot_ramdisk()` method orchestrates bringing a device from normal or DFU mode into a bootable state for the restore ramdisk.

Title: "Boot Ramdisk Sequence"
```mermaid
sequenceDiagram
    participant Caller as "Caller"
    participant Recovery as "Recovery"
    participant Lockdown as "LockdownClient"
    participant IRecv as "IRecv"

    Caller->>Recovery: boot_ramdisk()
    Recovery->>Recovery: get_tss_response()
    alt "Normal Mode"
        Recovery->>Lockdown: enter_recovery()
        Recovery->>IRecv: IRecv(ecid) reconnect
    end
    alt "DFU Mode"
        Recovery->>Recovery: dfu_enter_recovery()
        Recovery->>IRecv: send_buffer(iBSS)
        Recovery->>IRecv: reconnect_irecv()
        Recovery->>IRecv: send_buffer(iBEC)
        Recovery->>IRecv: reconnect_irecv(is_recovery=True)
    else "Recovery Mode"
        Recovery->>IRecv: send_ibec()
        Recovery->>IRecv: reconnect_irecv(is_recovery=True)
    end
    Recovery->>Recovery: enter_restore()
```
Sources: [pymobiledevice3/restore/recovery.py:395-473]()

---

## Apple Silicon LocalPolicy Injection and Restore Services

For Apple Silicon devices, `Recovery` manages `LocalPolicy` injection to authorize RestoreOS booting:
1. Generates a SHA384 hash of `lpol_file` [pymobiledevice3/restore/recovery.py:180](), [pymobiledevice3/restore/consts.py:1-24]().
2. Requests a specialized TSS ticket incorporating `Ap,LocalPolicy` and `Ap,NextStageIM4MHash` [pymobiledevice3/restore/recovery.py:184-190]().
3. Personalizes the component via `stitch_component()` [pymobiledevice3/restore/img4.py:129-168]().

Additionally, `RestoreService` (`pymobiledevice3/services/restore_service.py`) interacts with `restoreserviced` over RemoteXPC via Remote Service Discovery (RSD) to issue restore-time commands such as `recovery`, `reboot`, `getpreflightinfo`, `getdevicesidepreflightinfo`, and `getnonces` [pymobiledevice3/services/restore_service.py:35-112](). Preflight data collection for peripheral updaters (e.g. `T200`, `Rose`, `SE`, `Savage`) is coordinated via `collect_device_side_preflight` [pymobiledevice3/restore/preflight.py:57-88]().

Sources: [pymobiledevice3/restore/recovery.py:153-198](), [pymobiledevice3/restore/consts.py:1-24](), [pymobiledevice3/restore/img4.py:129-168](), [pymobiledevice3/services/restore_service.py:35-149](), [pymobiledevice3/restore/preflight.py:57-88]()

---

## Data Flow Summary

Title: "Data Flow Summary"
```mermaid
flowchart TD
    CLI["restore ramdisk / restore update"]
    DeviceObj["Device(irecv=IRecv(...))"]
    RecoveryObj["Recovery.boot_ramdisk()"]
    TssReq["Recovery.get_tss_response()"]
    Upload["send_component() / send_ibec()"]
    Stitch["stitch_component()"]
    USBTransfer["IRecv.send_buffer()"]
    TargetDevice["USB Device (DFU/Recovery)"]

    CLI --> DeviceObj
    DeviceObj --> RecoveryObj
    RecoveryObj --> TssReq
    TssReq --> RecoveryObj
    RecoveryObj --> Upload
    Upload --> Stitch
    Stitch --> Upload
    Upload --> USBTransfer
    USBTransfer --> TargetDevice
```
Sources: [pymobiledevice3/restore/recovery.py:251-262](), [pymobiledevice3/restore/base_restore.py:85-99](), [pymobiledevice3/restore/img4.py:129-168](), [pymobiledevice3/irecv.py:178-212]()

---

# Page: IMG4 Component Personalization

# IMG4 Component Personalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/cli/activation.py](pymobiledevice3/cli/activation.py)
- [pymobiledevice3/cli/restore.py](pymobiledevice3/cli/restore.py)
- [pymobiledevice3/irecv.py](pymobiledevice3/irecv.py)
- [pymobiledevice3/restore/base_restore.py](pymobiledevice3/restore/base_restore.py)
- [pymobiledevice3/restore/device.py](pymobiledevice3/restore/device.py)
- [pymobiledevice3/restore/ftab.py](pymobiledevice3/restore/ftab.py)
- [pymobiledevice3/restore/img4.py](pymobiledevice3/restore/img4.py)
- [pymobiledevice3/restore/recovery.py](pymobiledevice3/restore/recovery.py)
- [pymobiledevice3/restore/restore.py](pymobiledevice3/restore/restore.py)
- [pymobiledevice3/restore/tss.py](pymobiledevice3/restore/tss.py)
- [pymobiledevice3/services/mobile_activation.py](pymobiledevice3/services/mobile_activation.py)
- [pymobiledevice3/utils.py](pymobiledevice3/utils.py)
- [tests/test_restore_device_repr.py](tests/test_restore_device_repr.py)
- [tests/test_restore_firmware_updater_data.py](tests/test_restore_firmware_updater_data.py)
- [tests/test_restore_global_manifest.py](tests/test_restore_global_manifest.py)

</details>



## Purpose and Scope

This page describes the IMG4 binary container format used by Apple firmware components, the mapping of component names to their four-character identifiers (FourCC), and the process by which raw firmware payloads are combined with TSS-signed manifests to produce personalized components ready for device consumption.

This page covers the IMG4 wrapping and personalization logic implemented in `pymobiledevice3/restore/img4.py`, its integration via `BaseRestore`, and specialized stitching for baseband MBN files. For TSS ticket request details, see [9.2](). For transmission to the device, see [9.3]() and [9.5]().

Sources: [pymobiledevice3/restore/img4.py:1-168](), [pymobiledevice3/restore/base_restore.py:1-164]()

---

## IMG4 Structure Overview

IMG4 is Apple's signed firmware container format. A complete IMG4 object is an ASN.1 DER-encoded structure composed of three sub-objects handled by the `pyimg4` library classes (`IM4P`, `IM4M`, `IM4R`, `IMG4`, and `RestoreProperty`) [pymobiledevice3/restore/img4.py:5-5]():

| Sub-structure | Name | Role |
|---|---|---|
| `IM4P` | Image 4 Payload | Raw firmware component data with a FourCC type tag. |
| `IM4M` | Image 4 Manifest | TSS-signed manifest (the `ApImg4Ticket` from a TSS response). |
| `IM4R` | Image 4 Restore Info | Optional restore-time properties (nonce slot IDs, TBM entries). |

### Diagram: IMG4 Container Layout and Code Mapping
This diagram bridges natural language concepts of the IMG4 container format to the corresponding Python classes and attributes defined in `pymobiledevice3/restore/img4.py`.

```mermaid
block-beta
  columns 1
  block:IMG4["IMG4(im4p, im4m, im4r)"]
    columns 1
    block:IM4P["IM4P(data) / im4p.fourcc"]
      columns 2
      A["FourCC type tag\n(e.g. 'krnl', 'sepi')"] B["Raw component bytes\n(from IPSW)"]
    end
    block:IM4M["IM4M / tss.ap_img4_ticket"]
      columns 1
      C["ApImg4Ticket\n(from TSSResponse)"]
    end
    block:IM4R["IM4R / RestoreProperty — optional"]
      columns 2
      D["snid / anid\n(nonce slot ID)"] E["TBM properties\n(from TSS '-TBM' entry)"]
    end
  end
```
Sources: [pymobiledevice3/restore/img4.py:5-5](), [pymobiledevice3/restore/img4.py:129-168]()

---

## Component FourCC Mapping (`COMPONENT_FOURCC`)

The dictionary `COMPONENT_FOURCC` in `pymobiledevice3/restore/img4.py` maps string component names from `BuildManifest.plist` to four-character codes used inside `IM4P` payloads [pymobiledevice3/restore/img4.py:12-126]().

| Component Name | FourCC |
|---|---|
| `KernelCache` | `krnl` |
| `SEP` | `sepi` |
| `iBEC` | `ibec` |
| `iBSS` | `ibss` |
| `LLB` | `illb` |
| `DeviceTree` | `dtre` |
| `OS` | `OS\0\0` |
| `Ap,LocalPolicy` | `lpol` |
| `Ap,NextStageIM4MHash` | `nsih` |

This mapping is queried via `COMPONENT_FOURCC.get(name)` inside `stitch_component()` to patch the payload header [pymobiledevice3/restore/img4.py:137-139]() and by `TSSRequest` when constructing local signing manifests for preboarding [pymobiledevice3/restore/recovery.py:40-67]().

Sources: [pymobiledevice3/restore/img4.py:12-126](), [pymobiledevice3/restore/recovery.py:40-67]()

---

## The `stitch_component` Function

`stitch_component` is the core personalization function defined in `pymobiledevice3/restore/img4.py` [pymobiledevice3/restore/img4.py:129-168](). It takes a raw `IM4P` payload and wraps it in a complete `IMG4` object by embedding the TSS-signed manifest and required restore properties.

### Diagram: stitch_component Control Flow
This diagram maps the step-by-step execution flow of `stitch_component()` and its interaction with `BuildIdentity`, `TSSResponse`, and `RestoreProperty`.

```mermaid
flowchart TD
  START["stitch_component(name, im4p_data, tss, build_identity, ap_parameters)"]
  PARSE["IM4P(data=im4p_data)"]
  FCC["COMPONENT_FOURCC.get(name)\nim4p.fourcc = fourcc"]
  TBM_CHECK{"tss.get(f'{name}-TBM')\nOR RequiresNonceSlot?"}
  IM4R_NEW["IM4R()"]
  NONCE_CHECK{"RequiresNonceSlot\nAND name in SEP/LLB?"}
  SNID["im4r.add_property(RestoreProperty(fourcc='snid', value=snid))"]
  ANID["im4r.add_property(RestoreProperty(fourcc='anid', value=anid))"]
  TBM_ADD["im4r.add_property(RestoreProperty(fourcc=key, value=tbm_dict[key]))"]
  ASM["IMG4(im4p=im4p, im4m=tss.ap_img4_ticket, im4r=im4r)"]
  RET["IMG4.output()"]

  START --> PARSE --> FCC --> TBM_CHECK
  TBM_CHECK -- "Yes" --> IM4R_NEW --> NONCE_CHECK
  NONCE_CHECK -- "SEP" --> SNID --> TBM_ADD
  NONCE_CHECK -- "LLB" --> ANID --> TBM_ADD
  TBM_ADD --> ASM
  TBM_CHECK -- "No" --> ASM
  ASM --> RET
```
Sources: [pymobiledevice3/restore/img4.py:129-168]()

### IM4R and Nonce Slot Properties
If `RequiresNonceSlot` is set in the build identity `Info` dictionary [pymobiledevice3/restore/img4.py:145](), `stitch_component()` injects slot IDs into the `IM4R` object:
- **SEP / SepStage1**: Injects `snid` (defaulting to 2 or fetched from `ap_parameters` / build identity info) [pymobiledevice3/restore/img4.py:153-156]().
- **LLB**: Injects `anid` (defaulting to 0) [pymobiledevice3/restore/img4.py:158-160]().

Sources: [pymobiledevice3/restore/img4.py:144-161]()

---

## Baseband MBN Stitching

For Qualcomm-based baseband updates, the codebase provides specialized stitching for Modem Binary (MBN) formats in `pymobiledevice3/restore/mbn.py` [pymobiledevice3/restore/restore.py:32-33]().

- `mbn_stitch`: Handles MBN v1, v2, and BIN headers. It verifies headers, calculates data sizes, and appends the signature/ticket provided by TSS [pymobiledevice3/restore/restore.py:32-33]().
- `mbn_mav25_stitch`: Specifically handles the v7 trailer format used in newer baseband firmware (e.g., Mav25). It parses ELF headers to find the end of the last segment and appends the MBN v7 metadata and signature [pymobiledevice3/restore/restore.py:32-33]().

Sources: [pymobiledevice3/restore/restore.py:32-33]()

---

## Integration with `BaseRestore`

`BaseRestore.get_personalized_data` serves as the high-level API for component personalization, delegating to `BuildIdentity.get_component()` and `stitch_component()` [pymobiledevice3/restore/base_restore.py:85-99]().

### Diagram: Personalization Call Chain
This diagram connects high-level restore handlers to code entities responsible for fetching and stitching personalized components and baseband binaries.

```mermaid
flowchart LR
  subgraph RestoreHandlers ["Restore Handlers"]
    DRM["handle_data_request_msg"]
    SBO3["send_personalized_boot_object_v3"]
  end

  GPD["BaseRestore.get_personalized_data"]
  GC["BuildIdentity.get_component"]
  SC["stitch_component\n(img4.py)"]
  MBN_S["mbn_stitch\n(mbn.py)"]
  MBN_M["mbn_mav25_stitch\n(mbn.py)"]

  DRM --> GPD
  SBO3 --> GPD
  GPD --> GC
  GPD --> SC
  
  subgraph BBHandlers ["Baseband Handlers"]
    BBD["send_baseband_data"]
  end
  
  BBD --> MBN_S
  BBD --> MBN_M
```
Sources: [pymobiledevice3/restore/base_restore.py:85-99](), [pymobiledevice3/restore/restore.py:1-40]()

---

## Firmware Updater Components

The restore process involves personalizing components for various sub-processors via the `DataRequestMsg` handlers in `Restore` [pymobiledevice3/restore/restore.py:1-164](). These include:
- **SE (Secure Element)**: Handled during firmware updater data requests [pymobiledevice3/restore/restore.py:1-164]().
- **Savage / Rose / Veridian**: Peripherals that require specific TSS tickets [pymobiledevice3/restore/restore.py:1-164]().

The codebase supports tethered-preflight logic, pulling per-peripheral state (nonces, chip IDs) from `PreflightInfo.DeviceInfo` via `Device.get_preflight_info()` before entering recovery to prefetch TSS tickets in one burst (`TrackedPrefetch`, `PrefetchedTicket`) [pymobiledevice3/restore/restore.py:90-120](), [pymobiledevice3/restore/device.py:146-168]().

### Diagram: TSS Prefetch Pipeline Code Flow
This diagram illustrates the classes and functions involved in querying device preflight info and building batch TSS requests.

```mermaid
flowchart TD
    subgraph NormalMode ["Normal Mode (Lockdown)"]
        PI["Device.get_preflight_info"]
        DPI["Device.get_preflight_device_info"]
    end

    subgraph RestoreInit ["Restore.__init__"]
        TP["TrackedPrefetch"]
        PRE["_prefetched_updater_tss"]
    end

    subgraph TSSFlow ["TSS Request"]
        REQ["TSSRequest.add_tags"]
        POST["TSSRequest.send_receive"]
    end

    PI --> DPI
    DPI --> TP
    TP --> REQ
    REQ --> POST
    POST --> PRE
```
Sources: [pymobiledevice3/restore/restore.py:90-120](), [pymobiledevice3/restore/device.py:146-168](), [pymobiledevice3/restore/tss.py:109-173]()

---

# Page: Restore Message Handler System

# Restore Message Handler System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/restore/asr.py](pymobiledevice3/restore/asr.py)
- [pymobiledevice3/restore/fdr.py](pymobiledevice3/restore/fdr.py)
- [pymobiledevice3/restore/restore_options.py](pymobiledevice3/restore/restore_options.py)
- [pymobiledevice3/restore/restored_client.py](pymobiledevice3/restore/restored_client.py)
- [tests/test_restore_fdr_retry.py](tests/test_restore_fdr_retry.py)
- [tests/test_restore_message_handlers.py](tests/test_restore_message_handlers.py)

</details>



## Purpose and Scope

The restore message handler system is the request-response dispatch mechanism used during iOS and macOS device restoration. When a device enters restore mode, it runs the `restored` daemon via `RestoredClient` [pymobiledevice3/restore/restored_client.py:14-96](), which sends various message types to the host computer requesting data, reporting progress, or signaling errors. This page documents the message routing architecture, handler registration, error mapping, Apple Software Restore (ASR) streaming (`ASRClient` in [pymobiledevice3/restore/asr.py:25-137]()), Flexible Data Recovery (FDR) client handling (`FDRClient` in [pymobiledevice3/restore/fdr.py:44-195]()), and modern URL asset proxying.

For the overall restore process flow, see [9.1 Restore Process Overview](). For TSS request handling, see [9.2 TSS Request and Response Handling](). For component personalization details, see [9.4 IMG4 Component Personalization]().

Sources: [pymobiledevice3/restore/restored_client.py:14-96](), [pymobiledevice3/restore/asr.py:25-137](), [pymobiledevice3/restore/fdr.py:44-195]()

---

## Message Dispatch Architecture

The `Restore` class implements a multi-level message dispatch system. Top-level message handlers route by message type (`MsgType`), and data request handlers route by `DataType`.

### Message Dispatch Flow (Code Entity Space)

Title: Restore Message Dispatch Flow and Code Entities
```mermaid
graph TB
    subgraph "Device Layer"
        Device[DeviceRestoredDaemon]
    end
    subgraph "Transport & Client Layer"
        RestoredClient["RestoredClient.recv() / send() (pymobiledevice3/restore/restored_client.py:92-96)"]
    end
    subgraph "Dispatch & Handler Layer"
        RestoreClass["Restore (pymobiledevice3/restore/restore.py)"]
        MsgHandlers["_handlers dict"]
        DataHandlers["_data_request_handlers dict"]
        
        StatusHandler["handle_status_msg()"]
        ProgressHandler["handle_progress_msg()"]
        DataReqHandler["handle_data_request_msg()"]
        AsyncDataReqHandler["handle_async_data_request_msg()"]
    end
    subgraph "Service Executors"
        SendFS["ASRClient.perform_validation() / send_payload() (pymobiledevice3/restore/asr.py:84-133)"]
        SendBB["send_baseband_data()"]
        SendNOR["send_nor()"]
    end
    
    Device -->|"plist messages"| RestoredClient
    RestoredClient -->|"recv()"| RestoreClass
    RestoreClass -->|"msg['MsgType']"| MsgHandlers
    
    MsgHandlers -->|"StatusMsg"| StatusHandler
    MsgHandlers -->|"ProgressMsg"| ProgressHandler
    MsgHandlers -->|"DataRequestMsg"| DataReqHandler
    MsgHandlers -->|"AsyncDataRequestMsg"| AsyncDataReqHandler
    
    DataReqHandler -->|"msg['DataType']"| DataHandlers
    AsyncDataReqHandler -->|"spawn task"| DataReqHandler
    
    DataHandlers -->|"SystemImageData"| SendFS
    DataHandlers -->|"BasebandData"| SendBB
    DataHandlers -->|"NORData"| SendNOR
```

Sources: [pymobiledevice3/restore/restored_client.py:92-96](), [pymobiledevice3/restore/asr.py:84-133]()

---

## Handler Registration and Supported Types

Handlers are registered in primary dictionaries mapping string keys to bound instance methods. Supported data types and message types are defined in `pymobiledevice3/restore/restore_options.py:10-113]`, which includes legacy types alongside modern additions such as `URLAsset` and `AsyncDataRequestMsg`.

### Handler Mapping Architecture

Title: Restore Handler Mapping and Options
```mermaid
graph LR
    subgraph "pymobiledevice3/restore/restore_options.py"
        SupportedMsg["SUPPORTED_MESSAGE_TYPES (Line 86)"]
        SupportedData["SUPPORTED_DATA_TYPES (Line 10)"]
    end
    
    subgraph "_handlers (MsgType)"
        DataReq["DataRequestMsg"]
        AsyncDataReq["AsyncDataRequestMsg"]
        PrevLog["PreviousRestoreLogMsg"]
        Progress["ProgressMsg"]
        Status["StatusMsg"]
        Checkpoint["CheckpointMsg"]
        BBUpdate["BBUpdateStatusMsg"]
        Crash["RestoredCrash"]
        AsyncWait["AsyncWait"]
        Attestation["RestoreAttestation"]
    end
    
    subgraph "_data_request_handlers (DataType)"
        SysImg["SystemImageData"]
        BuildID["BuildIdentityDict"]
        BootV3["PersonalizedBootObjectV3"]
        BootV4["SourceBootObjectV4"]
        LocalPol["RecoveryOSLocalPolicy"]
        RootTkt["RootTicket"]
        NOR["NORData"]
        BB["BasebandData"]
        FDR["FDRTrustData"]
        FWUpd["FirmwareUpdaterData"]
        URLAst["URLAsset"]
    end
    
    SupportedMsg --> DataReq
    SupportedMsg --> AsyncDataReq
    SupportedData --> SysImg
    SupportedData --> URLAst
```

| Dictionary | Purpose | Key Type | Example Keys |
|------------|---------|----------|--------------|
| `_handlers` | Top-level message routing | `MsgType` value | `DataRequestMsg`, `StatusMsg`, `ProgressMsg` |
| `_data_request_handlers` | Data request routing | `DataType` value | `SystemImageData`, `BasebandData`, `URLAsset` |
| `_data_request_components` | Component-specific routing | Component name | `KernelCache`, `DeviceTree` |

Sources: [pymobiledevice3/restore/restore_options.py:10-113]()

---

## Message Types and Handlers

### Status, Progress, and Crash Messages

- **`handle_status_msg`**: Processes status updates from `restored` via `RestoredClient.recv()` [pymobiledevice3/restore/restored_client.py:95-96](). It checks the `Status` field for completion or errors against known restoration failure codes [pymobiledevice3/restore/restore.py:40-49]().
- **`handle_progress_msg`**: Handles progress notifications, managing `tqdm` progress bars for operations matching `PROGRESS_BAR_OPERATIONS`, and tracking `VerifyRestore` validation phases [pymobiledevice3/restore/restore.py:28-28]().
- **`handle_checkpoint_msg`**: Logs checkpoint notifications for tracking restore pipeline progression.
- **Crash Log Storage**: Crash logs transmitted via `RestoredCrash` or `CrashLog` messages are safely secured in temporary directories with traversal prevention tested in `tests/test_restore_message_handlers.py` [tests/test_restore_message_handlers.py:16-48]().

Sources: [pymobiledevice3/restore/restored_client.py:95-96](), [pymobiledevice3/restore/restore.py:28-49](), [tests/test_restore_message_handlers.py:16-48]()

### Data Request Message Handling

- **`handle_data_request_msg` & `handle_async_data_request_msg`**: Synchronous requests evaluate `DataType` and route to specific handlers. Asynchronous requests (`AsyncDataRequestMsg`, supported per `SUPPORTED_MESSAGE_TYPES` [pymobiledevice3/restore/restore_options.py:104-104]()) spawn concurrent `asyncio.Task` instances to service non-blocking device requests.

Sources: [pymobiledevice3/restore/restore_options.py:100-109]()

---

## ASR Streaming and Filesystem Delivery

The `ASRClient` class in `pymobiledevice3/restore/asr.py` handles Apple Software Restore protocol sessions on `DEFAULT_ASR_SYNC_PORT` (12345) [pymobiledevice3/restore/asr.py:15-47]().

### ASR Protocol Flow

Title: ASRClient Validation and Streaming Flow
```mermaid
graph TD
    Start["ASRClient.connect() (pymobiledevice3/restore/asr.py:46)"] --> RecvInit["recv_plist() Initiate command"]
    RecvInit --> ChecksumCheck{"Checksum Chunks Enabled?"}
    ChecksumCheck -->|Yes| SetChecksum["Set checksum_chunks = True (Line 58)"]
    ChecksumCheck -->|No| SendValidation["perform_validation() send packet info (Line 84)"]
    SetChecksum --> SendValidation
    
    SendValidation --> RecvPacket["recv_plist() packet"]
    RecvPacket --> CmdCheck{"packet['Command']"}
    
    CmdCheck -->|Payload| EndValidation["Break validation loop"]
    CmdCheck -->|OOBData| OOB["handle_oob_data_request() seek & send (Line 74)"]
    OOB --> RecvPacket
    
    EndValidation --> LoopChunk["send_payload() read ASR_PAYLOAD_CHUNK_SIZE (Line 121)"]
    LoopChunk --> HashChunk{"checksum_chunks?"}
    HashChunk -->|Yes| AppendSHA["Append sha1 digest (Line 130)"]
    HashChunk -->|No| SendBuf["send_buffer() chunk (Line 132)"]
    AppendSHA --> SendBuf
    SendBuf --> MoreChunks{"More data?"}
    MoreChunks -->|Yes| LoopChunk
    MoreChunks -->|No| Close["close() service connection (Line 134)"]
```

1. **Initiation**: Connects to the device port and parses the `Initiate` command and `Checksum Chunks` flag via `ASRClient.connect()` [pymobiledevice3/restore/asr.py:46-59]().
2. **Validation**: Sends payload size, FEC stride, and packet sizes via `ASRClient.perform_validation()` [pymobiledevice3/restore/asr.py:84-105](), responding to out-of-band (`OOBData`) offset requests via `ASRClient.handle_oob_data_request()` [pymobiledevice3/restore/asr.py:74-82]().
3. **Payload Streaming**: Streams chunks of size `ASR_PAYLOAD_CHUNK_SIZE` (0x20000) via `ASRClient.send_payload()` with optional SHA1 chunk checksums [pymobiledevice3/restore/asr.py:121-133]().

Sources: [pymobiledevice3/restore/asr.py:15-133]()

---

## FDR Client and Reverse Proxy System

`FDRClient` (`pymobiledevice3/restore/fdr.py`) manages Flexible Data Recovery services on `CTRL_PORT` (0x43A / 1082) [pymobiledevice3/restore/fdr.py:19-48]().

### FDR Control and Proxy Architecture

Title: FDRClient Control and Proxy Architecture
```mermaid
graph TD
    FDRInit["FDRClient.create(fdr_type.FDR_CTRL) (pymobiledevice3/restore/fdr.py:53)"] --> Handshake["ctrl_handshake() sends CTRLCMD (Line 86)"]
    Handshake --> GetPort["Receive ConnPort from plist response (Line 100)"]
    GetPort --> Listen["poll_and_handle_message() loop (Line 188)"]
    
    Listen --> MsgType{"command type received"}
    MsgType -->|FDR_SYNC_MSG| SyncCmd["handle_sync_cmd() spawns FDR-CONN listener (Line 118)"]
    MsgType -->|FDR_PROXY_MSG| ProxyCmd["handle_proxy_cmd() socket proxy (Line 139)"]
    MsgType -->|FDR_PLIST_MSG| PlistCmd["handle_plist_cmd() Ping/Pong (Line 179)"]
    
    ProxyCmd --> ParseProxy["Parse host and port from payload (Line 152)"]
    ParseProxy --> SockConnect["Connect to host socket (Line 160)"]
    SockConnect --> ProxyLoop["Async bidirectional proxy tasks _proxy_service_to_host / _proxy_host_to_service (Line 165)"]
```

- **Control Handshake**: Sends `CTRLCMD` (`BeginCtrl\0`) and negotiates control protocol version 2, capturing the dynamic `ConnPort` [pymobiledevice3/restore/fdr.py:86-102]().
- **Retry Logic**: Re-enumeration during early restore phases is handled by `run_fdr_listener` which retries FDR control connection creation up to `CTRL_CONNECT_ATTEMPTS` (10) times with `CTRL_CONNECT_RETRY_DELAY` [pymobiledevice3/restore/fdr.py:30-34](). Tested in `tests/test_restore_fdr_retry.py` [tests/test_restore_fdr_retry.py:25-64]().
- **Proxy Command**: Handles `FDR_PROXY_MSG` by establishing a raw TCP socket connection to a host/port tuple and running bidirectional asynchronous proxy tasks (`_proxy_service_to_host`, `_proxy_host_to_service`) [pymobiledevice3/restore/fdr.py:139-178]().

Sources: [pymobiledevice3/restore/fdr.py:19-195](), [tests/test_restore_fdr_retry.py:25-79]()

---

## Error Handling and Known Errors

The restore system maintains error mappings for status messages received from `restored`.

| Error Code | Description |
|------------|-------------|
| `0xFFFFFFFFFFFFFFFF` | verification error |
| `6` | disk failure |
| `14` | fail |
| `27` | failed to mount filesystems |
| `50` | failed to load SEP firmware |
| `51` | failed to load SEP firmware |
| `53` | failed to recover FDR data |
| `1015` | X-Gold Baseband Update Failed. Defective Unit? |

When `handle_status_msg` receives an error code, it performs a lookup and records the description [pymobiledevice3/restore/restore.py:40-49](). Crash logs transmitted via `RestoredCrash` or `CrashLog` messages are safely secured in temporary directories with traversal prevention tested in `tests/test_restore_message_handlers.py` [tests/test_restore_message_handlers.py:16-48]().

Sources: [pymobiledevice3/restore/restore.py:40-49](), [tests/test_restore_message_handlers.py:16-48]()

---

# Page: IRecv Interface and DFU Mode

# IRecv Interface and DFU Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/cli/restore.py](pymobiledevice3/cli/restore.py)
- [pymobiledevice3/irecv.py](pymobiledevice3/irecv.py)
- [pymobiledevice3/irecv_devices.py](pymobiledevice3/irecv_devices.py)
- [pymobiledevice3/restore/base_restore.py](pymobiledevice3/restore/base_restore.py)
- [pymobiledevice3/restore/device.py](pymobiledevice3/restore/device.py)
- [pymobiledevice3/restore/img4.py](pymobiledevice3/restore/img4.py)
- [pymobiledevice3/restore/recovery.py](pymobiledevice3/restore/recovery.py)
- [pymobiledevice3/restore/restore.py](pymobiledevice3/restore/restore.py)
- [pymobiledevice3/restore/tss.py](pymobiledevice3/restore/tss.py)
- [tests/test_irecv_devices.py](tests/test_irecv_devices.py)
- [tests/test_restore_device_repr.py](tests/test_restore_device_repr.py)

</details>



This document details the `IRecv` interface, the primary mechanism in `pymobiledevice3` for USB communication with iOS devices in pre-boot environments: Recovery mode, DFU (Device Firmware Update) mode, and WTF (WatchTower Firmware) mode. The `IRecv` class abstracts low-level PyUSB operations into high-level primitives for firmware deployment and device identification.

For the high-level orchestration of these modes during a restore, see [pymobiledevice3/restore/recovery.py:1](). For state transition logic, see [pymobiledevice3/restore/restore.py:1]().

---

## Purpose and Scope

The `IRecv` interface enables direct USB communication when the standard `usbmuxd` and lockdown services are unavailable because the device has not booted the full iOS kernel. Instead, the device exposes a minimal USB interface via **SecureROM** (in DFU mode) or **iBoot** (in Recovery mode).

**Key Technical Capabilities:**
- **Mode Detection:** Identifying the specific boot state via USB Product ID (PID) [pymobiledevice3/irecv.py:39-64]().
- **Hardware Identification:** Extracting ECID, CPID, BDID, and Nonces from the USB serial number string [pymobiledevice3/irecv.py:106-128]().
- **Data Transfer:** Implementing specialized protocols (Bulk for Recovery, Control for DFU) to upload images [pymobiledevice3/irecv.py:178-213]().
- **iBoot Control:** Executing commands and managing environment variables [pymobiledevice3/irecv.py:228-240]().

Sources: [pymobiledevice3/irecv.py:39-240]()

---

## Device Boot Modes and Identification

iOS devices utilize specific USB Product IDs to signal their current boot environment. The `Mode` enum maps these IDs to functional states.

### Mode Enumeration and PIDs

| Mode | PID (Hex) | Description | Environment |
| :--- | :--- | :--- | :--- |
| `DFU_MODE` | `0x1227` | Device Firmware Update. | SecureROM [pymobiledevice3/irecv.py:45]() |
| `WTF_MODE` | `0x1222` | WatchTower Firmware (Apple Watch). | SecureROM [pymobiledevice3/irecv.py:44]() |
| `RECOVERY_MODE_1` | `0x1280` | Standard Recovery Mode. | iBoot [pymobiledevice3/irecv.py:40]() |
| `RECOVERY_MODE_2` | `0x1281` | Recovery Mode variant. | iBoot [pymobiledevice3/irecv.py:41]() |
| `RECOVERY_MODE_3` | `0x1282` | Recovery Mode variant. | iBoot [pymobiledevice3/irecv.py:42]() |
| `RECOVERY_MODE_4` | `0x1283` | Recovery Mode variant. | iBoot [pymobiledevice3/irecv.py:43]() |

Sources: [pymobiledevice3/irecv.py:39-64]()

### Hardware Database (`irecv_devices.py`)

To map low-level hardware IDs to user-friendly names and product types, `pymobiledevice3` maintains a database of `IRecvDevice` named tuples [pymobiledevice3/irecv_devices.py:4-10](). This database maps `chip_id` (CPID) and `board_id` (BDID) to `product_type` (e.g., `iPhone13,2`) [pymobiledevice3/irecv_devices.py:12-249]().

**Hardware Database Structure**
```mermaid
classDiagram
    class "IRecvDevice" {
        +str product_type
        +str hardware_model
        +int board_id
        +int chip_id
        +str display_name
    }
    class "IRECV_DEVICES" {
        <<tuple>>
    }
    "IRecvDevice" --o "IRECV_DEVICES" : "contains many"
```

The `IRecv` class uses this database via the `_irecv_device` property to resolve properties like `product_type` by matching the `board_id` and `chip_id` retrieved from the device [pymobiledevice3/irecv.py:134-138]().

Sources: [pymobiledevice3/irecv_devices.py:4-249](), [pymobiledevice3/irecv.py:134-152]()

---

## IRecv Architecture and Data Flow

The `IRecv` class wraps `usb.core.Device` and parses the USB descriptor's serial number string to populate device metadata.

### System to Code Mapping: Device Discovery

This diagram illustrates how the natural language request for a device in a specific mode maps to the code entities responsible for finding and identifying it via PyUSB.

**Device Discovery Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["User requests DFU device"]
        NL2["USB Bus Enumerate"]
    end

    subgraph "CodeEntitySpace"
        CE1["IRecv.__init__"]
        CE2["IRecv._reinit"]
        CE3["usb.core.find"]
        CE4["IRecv._populate_device_info"]
        CE5["Mode.get_mode_from_value"]
    end

    NL1 --> CE1
    CE1 --> CE2
    CE2 --> CE3
    CE3 -- "Apple Vendor 0x05AC" --> CE5
    CE5 -- "Match PID e.g. 0x1227" --> CE4
    CE4 -- "Parse SRNM string" --> InfoDict["_device_info dict"]
```

Sources: [pymobiledevice3/irecv.py:79-84]()

### Device Property Extraction

The USB serial number string (accessible via `get_string()`) contains critical personalization data. `IRecv` parses this string into the `_device_info` dictionary.

| Code Property | SRNM Key | Description |
| :--- | :--- | :--- |
| `ecid` | `ECID` | Exclusive Chip ID (64-bit hex) [pymobiledevice3/irecv.py:106-107](). |
| `chip_id` | `CPID` | Chip ID (e.g., 0x8101 for A14) [pymobiledevice3/irecv.py:114-115](). |
| `board_id` | `BDID` | Board ID [pymobiledevice3/irecv.py:118-119](). |
| `ibfl` | `IBFL` | iBoot Flags (Security/Production mode) [pymobiledevice3/irecv.py:110-111](). |
| `iboot_version` | `SRTG` | iBoot version string [pymobiledevice3/irecv.py:126-127](). |

Sources: [pymobiledevice3/irecv.py:106-127]()

---

## USB Transfer Protocols

`IRecv` implements two distinct protocols for data transmission based on the active mode.

### Recovery Mode: Bulk Transfer

In Recovery mode, the device supports high-speed **USB Bulk Transfers**. Data is sent in chunks of `0x8000` bytes (defined by `IRECV_TRANSFER_SIZE_RECOVERY`) to endpoint `0x04` [pymobiledevice3/irecv.py:35]().

1. **Initiation:** Control transfer `(0x41, 0)` [pymobiledevice3/irecv.py:185]().
2. **Transmission:** Sequential `device.write(0x04, chunk)`.

Sources: [pymobiledevice3/irecv.py:35](), [pymobiledevice3/irecv.py:178-213]()

### DFU Mode: Control Transfer with CRC

DFU mode uses **USB Control Transfers** (Endpoint 0) with a smaller chunk size of `0x800` bytes (`IRECV_TRANSFER_SIZE_DFU`) and requires a specific CRC32 tail for validation [pymobiledevice3/irecv.py:36]().

**DFU Upload Sequence**
```mermaid
sequenceDiagram
    participant Host as "IRecv.send_buffer"
    participant Device as "SecureROM DFU"

    Host->>Device: ctrl_transfer(0xA1, 5) [Get Status]
    Device-->>Host: State: 2 (IDLE)
    
    loop "Every 0x800 byte chunk"
        Host->>Device: ctrl_transfer(0x21, 1, wValue=index, data=chunk)
    end

    Note over Host: "Calculate CRC32(data + dfu_xbuf salt)"
    Host->>Device: "Send final chunk + 16-byte CRC footer"
    
    loop "Wait for Status == 5"
        Host->>Device: ctrl_transfer(0xA1, 3) [Get Status]
    end
    
    Host->>Device: ctrl_transfer(0x21, 1, wValue=num_packets) [Finalize]
    Host->>Device: reset()
```

Sources: [pymobiledevice3/irecv.py:36](), [pymobiledevice3/irecv.py:186-213]()

---

## iBoot Command Interface

Once in Recovery mode, `IRecv` can execute iBoot commands and manipulate environment variables.

### Command Dispatch

Commands are sent via control transfers to request type `0x40`.

- `send_command(cmd)`: Sends a null-terminated string to iBoot.
- `getenv(name)`: Executes `getenv` and reads the response via control transfer `0xC0`.
- `set_autoboot(bool)`: Sets the `auto-boot` environment variable and calls `saveenv`.

### Nonce Retrieval

For IMG4 personalization (TSS), `IRecv` extracts nonces from the USB device descriptor. These are required to stitch the SHSH blob to the firmware component.

- `ap_nonce`: The Application Processor nonce.
- `sep_nonce`: The Secure Enclave Processor nonce.

Sources: [pymobiledevice3/irecv.py:228-271]()

---

## Restore Integration

The `Device` abstraction in the restore module bridges `LockdownClient` and `IRecv`. When a device is in Recovery or DFU mode, the `Device` object wraps an `IRecv` instance to provide hardware identifiers to the restore pipeline [pymobiledevice3/restore/device.py:59-60]().

### System to Code Mapping: Hardware Resolution

This diagram shows how the `Device` class resolves hardware information by delegating to either `LockdownClient` or `IRecv`.

**Hardware Resolution Mapping**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_HW["Query Device Hardware Model & ECID"]
    end

    subgraph "CodeEntitySpace"
        DevGetECID["Device.get_ecid_value"]
        DevGetHW["Device.get_hardware_model_value"]
        LockClient["LockdownClient"]
        IRecvClient["IRecv"]
    end

    NL_HW --> DevGetECID
    NL_HW --> DevGetHW
    DevGetECID -- "Normal Mode" --> LockClient
    DevGetECID -- "Recovery/DFU" --> IRecvClient
    DevGetHW -- "Normal Mode" --> LockClient
    DevGetHW -- "Recovery/DFU" --> IRecvClient
```

Sources: [pymobiledevice3/restore/device.py:53-75](), [pymobiledevice3/restore/recovery.py:33-37]()

---

# Page: CLI Command Reference

# CLI Command Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_hooks/gen_cli_reference.py](docs/_hooks/gen_cli_reference.py)
- [docs/guides/machine-readable-output.md](docs/guides/machine-readable-output.md)
- [docs/guides/restore.md](docs/guides/restore.md)
- [docs/guides/webdav-mounting.md](docs/guides/webdav-mounting.md)
- [mkdocs.yml](mkdocs.yml)
- [pymobiledevice3/__main__.py](pymobiledevice3/__main__.py)
- [pymobiledevice3/cli/cli_common.py](pymobiledevice3/cli/cli_common.py)
- [pymobiledevice3/exceptions.py](pymobiledevice3/exceptions.py)
- [tests/cli/test_cli.py](tests/cli/test_cli.py)

</details>



This page provides a high-level reference for the `pymobiledevice3` command-line interface, organized by functional category. Every command group is dispatched through the Typer-based entry point `pymobiledevice3/__main__.py` [pymobiledevice3/__main__.py:16-19] using lazy command loading via `Pmd3TyperGroup` [pymobiledevice3/__main__.py:195-195] and the `CLI_GROUPS` registry [pymobiledevice3/__main__.py:122-151]. For detailed command syntax, arguments, and options, refer to the child pages linked below.

---

## Entry Point and Dispatch Architecture

The CLI runner uses an `InjectingTyper` application structure that maps top-level group names to modular command definitions under `pymobiledevice3/cli/` using the `CLI_GROUPS` dictionary [pymobiledevice3/__main__.py:122-151]. When a command is invoked, options are parsed and dependency injection is handled via `cli_common.py` [pymobiledevice3/cli/cli_common.py:21-42].

```mermaid
flowchart TD
    CLI["pymobiledevice3\n(__main__.py:app)"] --> GroupRegistry["CLI_GROUPS\n(__main__.py:122-151)"]
    GroupRegistry --> TyperGroup["Pmd3TyperGroup\n(__main__.py:195)"]
    TyperGroup --> DynamicImport["importlib.import_module()\n(__main__.py:4)"]
    DynamicImport --> SubcommandModules["cli/*.py modules"]
```
Sources: [pymobiledevice3/__main__.py:4-19](), [pymobiledevice3/__main__.py:122-151](), [pymobiledevice3/__main__.py:195-195]()

---

## Global and Device Selection Options

All top-level commands accept global configuration flags (such as `--verbose`, `--color`, and `--reconnect`) alongside shared device selection options injected via `cli_common.py` [pymobiledevice3/cli/cli_common.py:21-42].

```mermaid
flowchart LR
    UserInvocation["pymobiledevice3 [OPTIONS] COMMAND"] --> GlobalOpts["Global Flags\n(--verbose, --color, --reconnect)"]
    UserInvocation --> DeviceOpts["Device Selection\n(--udid, --rsd, --tunnel, --userspace)"]
    DeviceOpts --> ServiceProvider["ServiceProviderDep\n(cli_common.py)"]
```
Sources: [pymobiledevice3/__main__.py:29-42](), [pymobiledevice3/cli/cli_common.py:21-42]()

---

## 10.1. Connection and Remote Commands

Commands for device discovery, usbmux daemon communication, pairing record handling, network tunneling, and mDNS browsing.

- **Key modules**: `pymobiledevice3/cli/usbmux.py`, `pymobiledevice3/cli/bonjour.py`, `pymobiledevice3/cli/remote.py`, `pymobiledevice3/cli/lockdown.py`
- **Capabilities**: Listing connected USB/network devices (`usbmux list`), port forwarding (`usbmux forward`), initiating pairing or trusted sessions, managing `tunneld` instances, and browsing Bonjour services.

For full parameter listings and execution examples, see [Connection and Remote Commands](#10.1).

Sources: [pymobiledevice3/__main__.py:129-143]()

---

## 10.2. Developer and Instrumentation Commands

DVT-based developer tools, performance tracing, process instrumentation, app execution control, screen streaming, and debugserver attachment.

- **Key modules**: `pymobiledevice3/cli/developer.py`, `pymobiledevice3/cli/mounter.py`, `pymobiledevice3/cli/amfi.py`, `pymobiledevice3/cli/cryptex.py`
- **Capabilities**: Enabling Developer Mode (`amfi enable-developer-mode`), mounting disk images (`mounter auto-mount`), running core-profile sessions, `sysmon` resource tracking, application launch/kill/signal controls, screen streaming, and debugserver management.

For full parameter listings and execution examples, see [Developer and Instrumentation Commands](#10.2).

Sources: [pymobiledevice3/__main__.py:125-146]()

---

## 10.3. File System and App Commands

Commands for accessing device filesystems via AFC, mounting volumes over WebDAV, managing application packages, sandboxed containers, and crash reports.

- **Key modules**: `pymobiledevice3/cli/afc.py`, `pymobiledevice3/cli/apps.py`, `pymobiledevice3/cli/crash.py`, `pymobiledevice3/cli/backup.py`
- **Capabilities**: Browsing/pulling/pushing files via AFC shell, exposing AFC/apps via WebDAV mounts [docs/guides/webdav-mounting.md:8-10] (`docs/guides/webdav-mounting.md`), installing/uninstalling apps (`apps install`), inspecting house_arrest containers, and cleaning/fetching crash reports.

For full parameter listings and execution examples, see [File System and App Commands](#10.3).

Sources: [pymobiledevice3/__main__.py:124-140](), [docs/guides/webdav-mounting.md:8-10]()

---

## 10.4. Diagnostics Commands

System diagnostics, real-time log streaming, packet capture, process listing, notification observation, SpringBoard interactions, and profile configuration.

- **Key modules**: `pymobiledevice3/cli/syslog.py`, `pymobiledevice3/cli/diagnostics.py`, `pymobiledevice3/cli/processes.py`, `pymobiledevice3/cli/pcap.py`, `pymobiledevice3/cli/profile.py`, `pymobiledevice3/cli/activation.py`
- **Capabilities**: Streaming device logs (`syslog live`), capturing network traffic (`pcap`), retrieving device diagnostics and MobileGestalt keys, listing running processes (`processes ps`), monitoring notifications, and managing configuration profiles.

For full parameter listings and execution examples, see [Diagnostics Commands](#10.4).

Sources: [pymobiledevice3/__main__.py:122-150]()

---

## 10.5. Web Debugging Commands

Safari and WebInspector automation, JavaScript shell evaluation, remote debugging proxies, and Chrome DevTools Protocol (CDP) server integration.

- **Key modules**: `pymobiledevice3/cli/webinspector.py`
- **Capabilities**: Listing open browser tabs (`webinspector opened-tabs`), opening an interactive JavaScript evaluation shell (`webinspector js-shell`), launching automation sessions, and running a CDP server for `chrome://inspect`.

For full parameter listings and execution examples, see [Web Debugging Commands](#10.5).

Sources: [pymobiledevice3/__main__.py:148-148]()

---

## 10.6. Restore and Recovery Commands

Firmware restoration, update/erase pipelines, personalized image stitching, DFU/recovery state management, and device backups.

- **Key modules**: `pymobiledevice3/cli/restore.py`, `pymobiledevice3/cli/backup.py`
- **Capabilities**: Flashing IPSW firmware packages (`restore update`, `restore erase`), interacting with recovery/DFU mode via `IRecv`, managing `mobilebackup2` archives, and handling device activation/provisioning.

For full parameter listings and execution examples, see [Restore and Recovery Commands](#10.6).

Sources: [pymobiledevice3/__main__.py:127-144]()

---

# Page: Connection and Remote Commands

# Connection and Remote Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pymobiledevice3/bonjour.py](pymobiledevice3/bonjour.py)
- [pymobiledevice3/cli/bonjour.py](pymobiledevice3/cli/bonjour.py)
- [pymobiledevice3/cli/developer/debugserver.py](pymobiledevice3/cli/developer/debugserver.py)
- [pymobiledevice3/cli/remote.py](pymobiledevice3/cli/remote.py)
- [pymobiledevice3/cli/usbmux.py](pymobiledevice3/cli/usbmux.py)
- [pymobiledevice3/remote/tunnel_service.py](pymobiledevice3/remote/tunnel_service.py)
- [pymobiledevice3/remote/utils.py](pymobiledevice3/remote/utils.py)
- [pymobiledevice3/services/debugserver_applist.py](pymobiledevice3/services/debugserver_applist.py)
- [pymobiledevice3/tunneld/server.py](pymobiledevice3/tunneld/server.py)
- [pymobiledevice3/tunneld/ws_bridge.py](pymobiledevice3/tunneld/ws_bridge.py)
- [tests/services/test_tcp_forwarder.py](tests/services/test_tcp_forwarder.py)
- [tests/test_tunneld_connect.py](tests/test_tunneld_connect.py)
- [tests/test_tunneld_federation.py](tests/test_tunneld_federation.py)
- [tests/test_tunneld_ws_bridge.py](tests/test_tunneld_ws_bridge.py)

</details>



## Purpose and Scope

This page documents the command-line interface (CLI) commands, underlying implementation, and architectural patterns used for discovering iOS devices, establishing network and USB connections, managing device pairing records, and orchestrating remote tunnels (`tunneld` and Remote Service Discovery). These utilities establish the core communication backbone for `pymobiledevice3`.

The primary command groups covered include:
- **`usbmux`** — Device enumeration and TCP port forwarding through `usbmuxd` [pymobiledevice3/cli/usbmux.py:17-21]().
- **`bonjour`** — Local network service browsing via mDNS [pymobiledevice3/cli/bonjour.py:12-16]().
- **`remote`** — RemoteXPC tunnel management, `tunneld` server execution, pairing, and RSD service browsing [pymobiledevice3/cli/remote.py:86-90]().

---

## Command Groups and Code Entities

The CLI framework uses `typer_injector.InjectingTyper` to expose modular command groups. Each command group maps to a dedicated CLI module and core service classes.

| CLI Group | Module File | Typer `cli` Object | Key Classes / Functions |
|-----------|------------|-------------------|-----------------|
| `usbmux` | `pymobiledevice3/cli/usbmux.py` | `InjectingTyper(name="usbmux")` | `UsbmuxTcpForwarder`, `usbmux.list_devices()` [pymobiledevice3/cli/usbmux.py:17-21](), [pymobiledevice3/cli/usbmux.py:115-115]() |
| `bonjour` | `pymobiledevice3/cli/bonjour.py` | `InjectingTyper(name="bonjour")` | `browse_remotepairing()`, `get_mobdev2_lockdowns()` [pymobiledevice3/cli/bonjour.py:12-16](), [pymobiledevice3/cli/bonjour.py:35-38]() |
| `remote` | `pymobiledevice3/cli/remote.py` | `InjectingTyper(name="remote")` | `TunneldRunner`, `RemoteServiceDiscoveryService`, `browse_rsd()` [pymobiledevice3/cli/remote.py:54-65](), [pymobiledevice3/cli/remote.py:86-90](), [pymobiledevice3/tunneld/server.py:134-145]() |

Sources: [pymobiledevice3/cli/usbmux.py:17-21](), [pymobiledevice3/cli/bonjour.py:12-16](), [pymobiledevice3/cli/remote.py:54-90](), [pymobiledevice3/tunneld/server.py:134-145]()

### Command to Implementation Mapping

The following diagram bridges the CLI command space to the underlying service providers and discovery logic using exact code identifiers.

```mermaid
graph TB
    subgraph "CLI_Layer_Typer"
        UsbmuxCmd["usbmux_list()"]
        BonjourCmd["cli_mobdev2()"]
        RemoteCmd["cli_tunneld()"]
    end

    subgraph "Service_Layer"
        MuxList["usbmux.list_devices()"]
        BonjourBrowser["get_mobdev2_lockdowns()"]
        TRunner["TunneldRunner.create"]
    end

    subgraph "Transport_Layer"
        MuxDev["MuxDevice"]
        RSD["RemoteServiceDiscoveryService"]
        SC["ServiceConnection"]
    end

    UsbmuxCmd --> MuxList
    BonjourCmd --> BonjourBrowser
    RemoteCmd --> TRunner

    MuxList --> MuxDev
    TRunner --> RSD
    TRunner --> SC
```

Sources: [pymobiledevice3/cli/usbmux.py:112-115](), [pymobiledevice3/cli/bonjour.py:33-39](), [pymobiledevice3/cli/remote.py:134-145]()

---

## Device Discovery via usbmuxd and Bonjour

### usbmux Commands

The `usbmux` module offers device enumeration and TCP socket tunneling over usbmux connections [pymobiledevice3/cli/usbmux.py:17-21]().

- **`usbmux list`**: Queries `usbmux.list_devices()` to enumerate connected hardware across USB and network transports [pymobiledevice3/cli/usbmux.py:113-115](). Filters can be applied via `--usb`, `--network`, or `--simple` (which bypasses lockdown queries) [pymobiledevice3/cli/usbmux.py:80-112]().
- **`usbmux forward`**: Instantiates `UsbmuxTcpForwarder` to bind a local TCP port and proxy traffic directly to a destination port on a specified device via usbmux [pymobiledevice3/cli/usbmux.py:24-59]().

### Bonjour Browsing

The `bonjour` module implements a lightweight, asynchronous mDNS browser (`pymobiledevice3/bonjour.py`) mapping service types to local network interfaces [pymobiledevice3/bonjour.py:1-4]().

| Command / Service Type | mDNS Service Name | Implementation / Handler |
|------------------------|-------------------|--------------------------|
| `mobdev2` | `_apple-mobdev2._tcp.local.` [pymobiledevice3/bonjour.py:25-25]() | `get_mobdev2_lockdowns()` [pymobiledevice3/cli/bonjour.py:35-35]() |
| `remotepairing` | `_remotepairing._tcp.local.` [pymobiledevice3/bonjour.py:22-22]() | `browse_remotepairing()` [pymobiledevice3/cli/bonjour.py:44-47]() |
| `remotepairing-manual-pairing` | `_remotepairing-manual-pairing._tcp.local.` [pymobiledevice3/bonjour.py:23-23]() | `browse_remotepairing_manual_pairing()` [pymobiledevice3/cli/bonjour.py:53-60]() |
| `rsd` | `_remoted._tcp.local.` [pymobiledevice3/bonjour.py:26-26]() | `browse_rsd()` [pymobiledevice3/cli/remote.py:54-65]() |

Sources: [pymobiledevice3/cli/usbmux.py:17-133](), [pymobiledevice3/cli/bonjour.py:12-78](), [pymobiledevice3/bonjour.py:22-26]()

---

## Remote Access and Tunnel Management (iOS 17+)

Modern iOS devices running iOS 17+ rely on RemoteXPC and Remote Service Discovery (RSD) over a dedicated network tunnel (QUIC or TCP).

### Tunneld Runner and Federation

`TunneldRunner` (defined in `pymobiledevice3/tunneld/server.py`) manages background device monitoring and exposes a FastAPI REST service along with a WebSocket `/connect` proxy endpoint [pymobiledevice3/cli/remote.py:93-145](), [pymobiledevice3/tunneld/server.py:114-158]().

- **Upstream Federation**: Tunneld instances can be federated using the `--upstream` argument. The function `normalize_upstream_url()` validates and canonicalizes upstream URLs into `http://HOST:PORT` form [pymobiledevice3/tunneld/server.py:114-146](). Listings are merged recursively up to `UPSTREAM_MAX_HOPS` (4) to prevent cycle recursion lockups [pymobiledevice3/tunneld/server.py:101-108]().
- **WebSocket Bridge**: The `/connect` endpoint proxies raw TCP byte streams from clients to device tunnels via `pymobiledevice3/tunneld/ws_bridge.py` [pymobiledevice3/tunneld/ws_bridge.py:1-7]().

Sources: [pymobiledevice3/cli/remote.py:93-145](), [pymobiledevice3/tunneld/server.py:114-158](), [pymobiledevice3/tunneld/ws_bridge.py:1-150]()

---

## Remote Service Discovery (RSD) and Conflict Resolution

### `RemoteServiceDiscoveryService` and macOS `remoted` Interception

Discovery of RSD endpoints over network or USB CDC-NCM interfaces involves connecting to `RSD_PORT` (`58783`) [pymobiledevice3/remote/remote_service_discovery.py:12-12](). 

On macOS hosts, Apple's system daemon `remoted` maintains an active RemoteXPC session over the USB interface. This causes direct RSD handshakes from `pymobiledevice3` to encounter stream resets (`RST_STREAM`) [pymobiledevice3/remote/utils.py:94-116](). To resolve this conflict, `stop_remoted` acts as a context manager that safely suspends `remoted` using `SIGSTOP` during discovery and handshake operations, resuming it afterwards [pymobiledevice3/remote/utils.py:94-121]().

Sources: [pymobiledevice3/remote/remote_service_discovery.py:12-12](), [pymobiledevice3/remote/utils.py:18-121]()

---

## Tunnel and Discovery Data Flow

The following sequence diagram maps out the component interactions when browsing and initiating tunnels via `remote` CLI commands and internal service providers.

```mermaid
sequenceDiagram
    participant CLI as "cli_browse()"
    participant Utils as "get_rsds()"
    participant StopRemoted as "stop_remoted()"
    participant Bonjour as "browse_remoted()"
    participant RSD as "RemoteServiceDiscoveryService"

    CLI->>Utils: "browse_rsd(timeout)"
    Utils->>StopRemoted: "with stop_remoted():"
    StopRemoted->>StopRemoted: "suspend remoted (macOS)"
    Utils->>Bonjour: "browse_remoted(timeout)"
    Bonjour-->>Utils: "ServiceInstance addresses"
    
    loop For each discovered endpoint
        Utils->>RSD: "RemoteServiceDiscoveryService((address, RSD_PORT))"
        RSD->>RSD: "connect() & handshake"
        RSD-->>Utils: "peer_info established"
    end
    
    StopRemoted->>StopRemoted: "resume remoted"
    Utils-->>CLI: "list of RSD descriptors"
```

Sources: [pymobiledevice3/cli/remote.py:54-65](), [pymobiledevice3/remote/utils.py:18-42](), [pymobiledevice3/remote/utils.py:94-121]()

---

# Page: Developer and Instrumentation Commands

# Developer and Instrumentation Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/cli/developer/__init__.py](pymobiledevice3/cli/developer/__init__.py)
- [pymobiledevice3/cli/developer/accessibility/__init__.py](pymobiledevice3/cli/developer/accessibility/__init__.py)
- [pymobiledevice3/cli/developer/condition.py](pymobiledevice3/cli/developer/condition.py)
- [pymobiledevice3/cli/developer/dvt/simulate_location.py](pymobiledevice3/cli/developer/dvt/simulate_location.py)
- [pymobiledevice3/cli/developer/simulate_location.py](pymobiledevice3/cli/developer/simulate_location.py)
- [pymobiledevice3/services/accessibilityaudit.py](pymobiledevice3/services/accessibilityaudit.py)
- [pymobiledevice3/services/dvt/instruments/__init__.py](pymobiledevice3/services/dvt/instruments/__init__.py)
- [tests/cli/developer/test_accessibility_notifications.py](tests/cli/developer/test_accessibility_notifications.py)
- [tests/services/instruments/test_location.py](tests/services/instruments/test_location.py)
- [tests/services/instruments/test_screenshot.py](tests/services/instruments/test_screenshot.py)
- [tests/services/test_accessibility.py](tests/services/test_accessibility.py)

</details>



This page documents the CLI commands and underlying service implementations for developer tools and instrumentation in `pymobiledevice3`. These capabilities provide access to profiling, system monitoring, process control, accessibility auditing, environment simulation, and debugging facilities through the DVT (Developer Tools) protocol and related lockdown/RSD services.

For architectural details about the DVT provider and service implementations, see [Developer Tools and Instrumentation](#4). For web debugging commands, see [Web Debugging Commands](#10.5). For system diagnostics commands, see [Diagnostics Commands](#10.4).

---

## 1. Command Structure & Overview

Developer and instrumentation commands are organized under the `developer` subcommand group. Every command is wired using Typer `[pymobiledevice3/cli/developer/__init__.py:58-82]()` and supports automatic tunneling via `--tunnel` for iOS 17+ devices where DVT services are exposed over RemoteXPC/RSD `[pymobiledevice3/cli/developer/__init__.py:63-71]()`.

| Command Group / Command | Purpose | Primary Python Class / Module |
|-------------------------|---------|--------------------------------|
| `developer dvt` | Instruments profiling and monitoring | `DvtProvider` `[pymobiledevice3/services/dvt/instruments/dvt_provider.py:4-4]()` |
| `developer kill` | Process termination | `ProcessControl` `[pymobiledevice3/services/dvt/instruments/process_control.py:1-43]()` |
| `developer signal` | Send Unix signals to a PID | `ProcessControl` `[pymobiledevice3/services/dvt/instruments/process_control.py:1-43]()` |
| `developer launch` | Application launcher | `ProcessControl` `[pymobiledevice3/services/dvt/instruments/process_control.py:1-43]()` |
| `developer applist` | Installed applications list | `ApplicationListing` `[pymobiledevice3/services/dvt/instruments/application_listing.py:8-8]()` |
| `developer screenshot` | Capture device screen | `Screenshot` / `ScreenshotService` `[pymobiledevice3/cli/developer/__init__.py:29-30]()` |
| `developer simulate-location` | GPS coordinate spoofing / GPX replay | `LocationSimulation` / `DtSimulateLocation` `[pymobiledevice3/cli/developer/dvt/simulate_location.py:9-9]`, `[pymobiledevice3/cli/developer/simulate_location.py:9-9]()` |
| `developer condition` | Condition Inducer (network/thermal/battery) | `ConditionInducer` `[pymobiledevice3/cli/developer/condition.py:4-4]()` |
| `developer accessibility` | Accessibility audits, settings, and events | `AccessibilityAudit` `[pymobiledevice3/cli/developer/accessibility/__init__.py:15-15]()` |
| `developer debugserver` | LLDB backend setup and proxying | `debugserver` `[pymobiledevice3/cli/developer/__init__.py:14-14]()` |
| `developer shell` | Interactive IPython R&D shell | `DtxServiceProvider` `[pymobiledevice3/cli/developer/__init__.py:36-36]()` |

Sources: `[pymobiledevice3/cli/developer/__init__.py:58-82]`, `[pymobiledevice3/cli/developer/debugserver.py:43-47]()`

---

## 2. DTX Protocol Architecture & Taps Data Flow

The instrumentation ecosystem relies on the Developer Tools Exchange (DTX) protocol. A `DvtProvider` manages the transport session, spawning channels for individual instrument modules.

### Code Entity Space to System Name Mapping

The following diagram bridges natural language instrumentation concepts to their concrete Python class implementations and backing DTX system service identifiers.

```mermaid
graph LR
    subgraph "PyMobileDevice3_Code_Entities"
        DvtProvider["DvtProvider"]
        ProcessControl["ProcessControl"]
        DeviceInfo["DeviceInfo"]
        ApplicationListing["ApplicationListing"]
        ConditionInducer["ConditionInducer"]
        LocationSimulation["LocationSimulation"]
        Screenshot["Screenshot"]
        EnergyMonitor["EnergyMonitor"]
        NetworkMonitor["NetworkMonitor"]
        AccessibilityAudit["AccessibilityAudit"]
    end

    subgraph "DTX_Service_Identifiers"
        ID_PC["com.apple.instruments.server.services.processcontrol"]
        ID_DI["com.apple.instruments.server.services.deviceinfo"]
        ID_AL["com.apple.instruments.server.services.device.applictionListing"]
        ID_CI["com.apple.instruments.server.services.ConditionInducer"]
        ID_LS["com.apple.instruments.server.services.LocationSimulation"]
        ID_SS["com.apple.instruments.server.services.screenshot"]
        ID_EM["com.apple.xcode.debug-gauge-data-providers.Energy"]
        ID_NM["com.apple.instruments.server.services.networking"]
    end

    DvtProvider --> ProcessControl
    DvtProvider --> DeviceInfo
    DvtProvider --> ApplicationListing
    DvtProvider --> ConditionInducer
    DvtProvider --> LocationSimulation
    DvtProvider --> Screenshot
    DvtProvider --> EnergyMonitor
    DvtProvider --> NetworkMonitor

    ProcessControl -.-> ID_PC
    DeviceInfo -.-> ID_DI
    ApplicationListing -.-> ID_AL
    ConditionInducer -.-> ID_CI
    LocationSimulation -.-> ID_LS
    Screenshot -.-> ID_SS
    EnergyMonitor -.-> ID_EM
    NetworkMonitor -.-> ID_NM
```

Sources: `[pymobiledevice3/services/dvt/instruments/process_control.py:43-43]`, `[pymobiledevice3/services/dvt/instruments/device_info.py:11-11]`, `[pymobiledevice3/services/dvt/instruments/application_listing.py:8-8]`, `[pymobiledevice3/services/dvt/instruments/condition_inducer.py:11-11]`, `[pymobiledevice3/services/dvt/instruments/location_simulation.py:8-8]`, `[pymobiledevice3/services/dvt/instruments/screenshot.py:6-6]`, `[pymobiledevice3/services/dvt/instruments/energy_monitor.py:10-10]`, `[pymobiledevice3/services/dvt/instruments/network_monitor.py:113-113]`, `[pymobiledevice3/services/accessibilityaudit.py:11-15]()`

### Instrumentation Taps Data Flow

```mermaid
graph TB
    CLI["CLI CommandDispatcher"]
    DvtProvider["DvtProvider"]

    subgraph "Instrumentation_Taps"
        Sysmontap["Sysmontap"]
        EnergyMonitor["EnergyMonitor"]
        NetworkMonitor["NetworkMonitor"]
        AccessibilityAudit["AccessibilityAudit"]
    end

    CLI --> DvtProvider
    DvtProvider --> Sysmontap
    DvtProvider --> EnergyMonitor
    DvtProvider --> NetworkMonitor
    DvtProvider --> AccessibilityAudit
```

Sources: `[pymobiledevice3/cli/developer/__init__.py:28-44]`, `[pymobiledevice3/services/dvt/instruments/energy_monitor.py:22-29]`, `[pymobiledevice3/services/dvt/instruments/network_monitor.py:138-146]`, `[pymobiledevice3/services/accessibilityaudit.py:11-15]()`

---

## 3. Core Profile and System Monitoring

- **Energy Monitoring:** `EnergyMonitor` samples per-process energy consumption using the Xcode debug-gauge energy provider selector `sampleAttributes:forPIDs:` `[pymobiledevice3/services/dvt/instruments/energy_monitor.py:18-57]`. The `developer dvt energy` command consumes this stream and emits NDJSON records.
- **Network Monitoring:** `NetworkMonitor` tracks socket connections and network interface states, decoding binary IPv4/IPv6 address structures from DTX message payloads `[pymobiledevice3/services/dvt/instruments/network_monitor.py:29-146]`.

Sources: `[pymobiledevice3/services/dvt/instruments/energy_monitor.py:1-60]`, `[pymobiledevice3/services/dvt/instruments/network_monitor.py:1-211]()`

---

## 4. Process Control, Application Management, and Accessibility

Process management and accessibility auditing bridge instrument services and lockdown services. The accessibility audit module defines structured classes such as `AXAuditInspectorFocus_v1`, `AXAuditElement_v1`, `AXAuditDeviceSetting_v1`, and `AXAuditIssue_v1` to parse auditing results and classifications (`AuditType`) `[pymobiledevice3/services/accessibilityaudit.py:16-209]`.

| Command / Group | Function / Method | Description |
|-----------------|-------------------|-------------|
| `developer dvt proclist` | `DeviceInfo.proclist()` | List running processes and their start times via DVT |
| `developer kill` | `ProcessControl.kill()` | Terminate a process by PID or bundle ID using `signal()` `[pymobiledevice3/services/dvt/instruments/process_control.py:129-142]` |
| `developer signal` | `ProcessControl.signal()` | Transmit a Unix signal (numeric or name) to a given PID `[pymobiledevice3/services/dvt/instruments/process_control.py:110-117]` |
| `developer applist` | `ApplicationListing.applist()` | Enumerate installed applications via DVT |
| `developer launch` | `ProcessControl.launch()` | Launch an application bundle with custom arguments and environment variables `[pymobiledevice3/services/dvt/instruments/process_control.py:152-176]` |
| `developer accessibility run-audit` | `AccessibilityAudit.run_audit()` | Execute accessibility test suites (contrast, hit region, dynamic text) `[pymobiledevice3/services/accessibilityaudit.py:32-33]`, `[pymobiledevice3/cli/developer/accessibility/__init__.py:28-33]` |
| `developer accessibility notifications` | `AccessibilityAudit.iter_events()` | Stream accessibility focus changes and app state transitions `[pymobiledevice3/services/accessibilityaudit.py:63-73]`, `[pymobiledevice3/cli/developer/accessibility/__init__.py:56-73]` |

Sources: `[pymobiledevice3/services/dvt/instruments/process_control.py:110-176]`, `[pymobiledevice3/services/accessibilityaudit.py:16-209]`, `[pymobiledevice3/cli/developer/accessibility/__init__.py:28-83]()`

---

## 5. Environment Simulation (Location & Condition Inducer)

### Location Simulation

- **iOS 17+:** Managed via `LocationSimulation` over the DVT provider (`simulate-location set`, `clear`, `play`) `[pymobiledevice3/cli/developer/dvt/simulate_location.py:18-60]`, `[tests/services/instruments/test_location.py:8-29]`. Replays GPX routes with optional timing randomness.
- **Legacy iOS (< 17):** Managed via `DtSimulateLocation` `[pymobiledevice3/cli/developer/simulate_location.py:9-54]`.

Sources: `[pymobiledevice3/cli/developer/dvt/simulate_location.py:11-60]`, `[tests/services/instruments/test_location.py:8-29]`, `[pymobiledevice3/cli/developer/simulate_location.py:1-54]()`

### Condition Inducer

The `condition` command group interacts with `ConditionInducer` to inject network bandwidth throttling, thermal spikes, or battery drain states `[pymobiledevice3/cli/developer/condition.py:7-37]`, `[pymobiledevice3/services/dvt/instruments/condition_inducer.py:10-68]`.
- `condition list`: Enumerates available profiles `[pymobiledevice3/cli/developer/condition.py:14-19]`.
- `condition set <profile>`: Applies a specific profile identifier `[pymobiledevice3/cli/developer/condition.py:30-36]`.
- `condition clear`: Restores the device to standard operational parameters `[pymobiledevice3/cli/developer/condition.py:22-27]`.

Sources: `[pymobiledevice3/cli/developer/condition.py:1-37]`, `[pymobiledevice3/services/dvt/instruments/condition_inducer.py:10-68]()`

---

## 6. Debugserver, Screenshots, and Interactive Shells

- **Debugserver:** `debugserver start-server` and `debugserver lldb` manage remote debugging backends and LLDB attachment proxies `[pymobiledevice3/cli/developer/debugserver.py:43-144]`.
- **Screenshots:** Captured via `Screenshot` instrument or legacy `ScreenshotService`, returning PNG or TIFF byte streams `[pymobiledevice3/cli/developer/__init__.py:125-130]`, `[pymobiledevice3/services/dvt/instruments/screenshot.py:5-29]`, `[tests/services/instruments/test_screenshot.py:11-21]`.
- **Interactive Shell:** `developer shell` opens an IPython environment pre-loaded with `DtxServiceProvider` and core instruments for runtime R&D `[pymobiledevice3/cli/developer/__init__.py:84-123]`.

Sources: `[pymobiledevice3/cli/developer/__init__.py:84-130]`, `[pymobiledevice3/services/dvt/instruments/screenshot.py:5-29]`, `[tests/services/instruments/test_screenshot.py:11-21]`, `[pymobiledevice3/cli/developer/debugserver.py:43-144]()`

---

# Page: File System and App Commands

# File System and App Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/cli/afc.py](pymobiledevice3/cli/afc.py)
- [pymobiledevice3/cli/apps.py](pymobiledevice3/cli/apps.py)
- [pymobiledevice3/cli/crash.py](pymobiledevice3/cli/crash.py)
- [pymobiledevice3/services/afc.py](pymobiledevice3/services/afc.py)
- [pymobiledevice3/services/crash_reports.py](pymobiledevice3/services/crash_reports.py)
- [pymobiledevice3/services/file_relay.py](pymobiledevice3/services/file_relay.py)
- [pymobiledevice3/services/house_arrest.py](pymobiledevice3/services/house_arrest.py)
- [pymobiledevice3/services/installation_proxy.py](pymobiledevice3/services/installation_proxy.py)
- [pymobiledevice3/services/webdav.py](pymobiledevice3/services/webdav.py)
- [pymobiledevice3/services/webdav_mount.py](pymobiledevice3/services/webdav_mount.py)
- [tests/services/test_afc.py](tests/services/test_afc.py)
- [tests/services/test_apps.py](tests/services/test_apps.py)
- [tests/test_afc_webdav.py](tests/test_afc_webdav.py)

</details>



## Purpose and Scope

This page documents the file system, crash reporting, application management, and sandbox access services and their associated command-line interfaces in PyMobileDevice3. These capabilities encompass Apple File Connection (AFC) interactions, application installation and inspection via `InstallationProxyService`, sandbox access via `HouseArrestService`, crash report collection and log parsing via `CrashReportsManager`, and local mounting via the WebDAV bridge.

Sources: [pymobiledevice3/services/afc.py:1-8](), [pymobiledevice3/cli/afc.py:19-23](), [pymobiledevice3/services/house_arrest.py:12-26](), [pymobiledevice3/services/crash_reports.py:46-54]()

---

## AFC Service Architecture and Protocol Implementation

The Apple File Connection (AFC) protocol provides structured binary-packet communication with the device file system, rooted by default at `/var/mobile/Media` via `com.apple.afc`.

### Packet Framing and Opcodes

Requests are framed using `AfcHeader`, containing the magic signature `CFA6LPAA` (`AFCMAGIC`) followed by operation opcodes defined in `AfcOpcode` (e.g., `READ_DIR`, `REMOVE_PATH`, `FILE_OPEN`). Error codes from `AfcError` (such as `OBJECT_NOT_FOUND = 8` or `PERM_DENIED = 10`) are mapped directly to custom exceptions like `AfcFileNotFoundError` and `AfcException`.

Title: "AFC Command and Protocol Flow"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CLIUser["UserCLICommand"]
    end

    subgraph "CodeEntitySpace"
        AfcCli["pymobiledevice3.cli.afc"]
        AfcSvc["pymobiledevice3.services.afc.AfcService"]
        OpDo["_do_operation()"]
        PacketDispatch["_dispatch_packet()"]
    end

    subgraph "ProtocolLayer"
        Header["AfcHeader"]
        Magic["AFCMAGIC:CFA6LPAA"]
        Opcodes["AfcOpcodeenum"]
        Errors["AfcErrormapping"]
    end

    subgraph "TransportLayer"
        Conn["ServiceConnection"]
    end

    CLIUser --> AfcCli
    AfcCli --> AfcSvc
    AfcSvc --> OpDo
    OpDo --> PacketDispatch
    PacketDispatch --> Header
    Header --> Magic
    Header --> Opcodes
    PacketDispatch --> Conn
    Conn --> Errors
```

Sources: [pymobiledevice3/services/afc.py:96-125](), [pymobiledevice3/services/afc.py:128-157](), [pymobiledevice3/services/afc.py:194-202](), [pymobiledevice3/cli/afc.py:19-99]()

---

## AFC Interactive Shell and Bridging Mechanism

The `afc shell` command opens an interactive session backed by `xonsh`. Because AFC operations are asynchronous coroutines while the xonsh REPL is synchronous, a bridging mechanism connects them.

Title: "AFC Shell Sync-Async Bridge Architecture"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        REPL["xonshInteractiveREPL"]
    end

    subgraph "CodeEntitySpace"
        Shell["pymobiledevice3.services.afc.AfcShell"]
        Proxy["_SyncAfcProxy"]
        Runner["_AsyncRunner"]
        Service["AfcService"]
    end

    subgraph "ExecutionRuntime"
        Lock["threading.Lock"]
        Loop["asyncioEventListener"]
    end

    REPL --> Shell
    Shell --> Proxy
    Proxy --> Lock
    Lock --> Runner
    Runner --> Loop
    Loop --> Service
```

Sources: [pymobiledevice3/services/afc.py:1054-1125](), [pymobiledevice3/cli/afc.py:26-29]()

---

## Crash Reports Management and Sysdiagnose

`CrashReportsManager` interfaces with `com.apple.crashreportcopymobile` (or its remote shim `com.apple.crashreportcopymobile.shim.remote` on iOS 17+) and `com.apple.crashreportmover` to manage crash reports.

### Crash Management Operations

| Method / Command | Target Service | Behavior |
|------------------|----------------|----------|
| `clear()` | `com.apple.crashreportcopymobile` | Deletes crash logs recursively, tolerating transient `com.apple.appstored` recreation [pymobiledevice3/services/crash_reports.py:104-127](). |
| `flush()` | `com.apple.crashreportmover` | Flushes pending staging reports into the main CrashReports directory [pymobiledevice3/cli/crash.py:171-177](). |
| `watch()` | `OsTraceService` | Subscribes to live OS trace streams to capture new crash reports in real time [pymobiledevice3/services/crash_reports.py:243-272](). |
| `parse_latest()` | AFC / `pycrashreport` | Scans top-level paths, filters by regex patterns, and parses crash log attributes [pymobiledevice3/services/crash_reports.py:151-166](). |

Sources: [pymobiledevice3/services/crash_reports.py:46-75](), [pymobiledevice3/services/crash_reports.py:104-127](), [pymobiledevice3/cli/crash.py:171-177]()

---

## Application Management (Installation Proxy & Install Coordination)

Application lifecycle management is handled via `InstallationProxyService` (`com.apple.mobile.installation_proxy` or its RSD remote shim).

### Core Installation Functions

- **`get_apps()`**: Queries installed application metadata, supporting filtering by `application_type` (`System`, `User`, `Hidden`, `Any`) and size calculations [pymobiledevice3/cli/apps.py:32-60]().
- **`install_from_local()`**: Packages or uploads `.ipa`, `.app`, or `.ipcc` files into `/PublicStaging/pymobiledevice3` and initiates remote installation [pymobiledevice3/cli/apps.py:88-103](), [pymobiledevice3/services/installation_proxy.py:27-27]().
- **`uninstall()`**: Removes target apps using their bundle identifier [pymobiledevice3/cli/apps.py:81-86]().
- **`InstallCoordinationProxyService`**: Queries LaunchServices installation records for targeted packages [pymobiledevice3/cli/apps.py:188-193]().

Sources: [pymobiledevice3/cli/apps.py:32-193](), [pymobiledevice3/services/installation_proxy.py:73-91]()

---

## House Arrest Sandbox Access

`HouseArrestService` wraps `com.apple.mobile.house_arrest` to vend application containers over the AFC protocol.

- **`VendContainer`**: Exposes the entire root container of the target bundle ID [pymobiledevice3/services/house_arrest.py:6](), [pymobiledevice3/services/house_arrest.py:66-83]().
- **`VendDocuments`**: Restricts access specifically to the `/Documents` subdirectory (`DOCUMENTS_ROOT = "/Documents"`) [pymobiledevice3/services/house_arrest.py:7](), [pymobiledevice3/services/house_arrest.py:9](), [pymobiledevice3/services/house_arrest.py:66-83]().
- **CLI Commands**: Accessible through `apps afc`, `apps pull`, `apps push`, `apps rm`, and `apps webdav` [pymobiledevice3/cli/apps.py:105-186]().

Sources: [pymobiledevice3/services/house_arrest.py:1-41](), [pymobiledevice3/cli/apps.py:105-186]()

---

## WebDAV Bridge and Mounting

PyMobileDevice3 embeds an ASGI-based WebDAV provider (`AfcDavProvider` in `pymobiledevice3/services/webdav.py`) that translates standard WebDAV requests (PROPFIND, GET, PUT, DELETE, MKCOL) into asynchronous `AfcService` calls.

- **Local Mounting**: Utilities in `pymobiledevice3/services/webdav_mount.py` allow mounting the translated AFC filesystem (or crash reports / app containers) as an active local file system volume (e.g., in macOS Finder) [pymobiledevice3/services/webdav.py:39-43](), [pymobiledevice3/cli/afc.py:32-47]().
- **Range Requests**: Supports HTTP `Range` headers to handle partial file reads efficiently for large file access and volume browsing [tests/test_afc_webdav.py:105-136]().

Sources: [pymobiledevice3/services/webdav.py:1-43](), [tests/test_afc_webdav.py:1-136](), [pymobiledevice3/cli/afc.py:32-47]()

---

# Page: Diagnostics Commands

# Diagnostics Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/cli/activation.py](pymobiledevice3/cli/activation.py)
- [pymobiledevice3/cli/idam.py](pymobiledevice3/cli/idam.py)
- [pymobiledevice3/cli/pcap.py](pymobiledevice3/cli/pcap.py)
- [pymobiledevice3/cli/profile.py](pymobiledevice3/cli/profile.py)
- [pymobiledevice3/cli/springboard.py](pymobiledevice3/cli/springboard.py)
- [pymobiledevice3/cli/syslog.py](pymobiledevice3/cli/syslog.py)
- [pymobiledevice3/restore/ftab.py](pymobiledevice3/restore/ftab.py)
- [pymobiledevice3/services/diagnostics.py](pymobiledevice3/services/diagnostics.py)
- [pymobiledevice3/services/idam.py](pymobiledevice3/services/idam.py)
- [pymobiledevice3/services/mobile_activation.py](pymobiledevice3/services/mobile_activation.py)
- [pymobiledevice3/services/mobile_config.py](pymobiledevice3/services/mobile_config.py)
- [pymobiledevice3/services/os_trace.py](pymobiledevice3/services/os_trace.py)
- [pymobiledevice3/services/pcapd.py](pymobiledevice3/services/pcapd.py)
- [pymobiledevice3/services/screenshot.py](pymobiledevice3/services/screenshot.py)
- [pymobiledevice3/services/springboard.py](pymobiledevice3/services/springboard.py)
- [pymobiledevice3/utils.py](pymobiledevice3/utils.py)
- [tests/cli/test_syslog.py](tests/cli/test_syslog.py)

</details>



## Purpose and Scope

This page documents the CLI commands and underlying service implementations for system diagnostics, including live log streaming, network traffic capture (`pcapd`), process listing, diagnostics relay, device activation, notification proxy interaction, springboard UI control, profile management (`MCInstall`), and IDAM configuration (`idamd`). These commands provide programmatic access to the device's diagnostic subsystems through specialized service classes such as `OsTraceService`, `PcapdService`, `MobileActivationService`, `MobileConfigService`, `SpringBoardServicesService`, and `DiagnosticsService`.

For developer instrumentation and profiling tools (DVT/Instruments), see [Developer and Instrumentation Commands](10.2). For crash report management and sysdiagnose, see [File System Commands (AFC)](10.3).

Sources: [pymobiledevice3/services/os_trace.py:237-250](), [pymobiledevice3/services/pcapd.py:12-15](), [pymobiledevice3/services/mobile_config.py:28-46](), [pymobiledevice3/services/mobile_activation.py:56-74]()

## Command Architecture and Service Mapping

The diagnostics commands are organized into functional Typer command groups, each mapping to a specific underlying lockdown or remote service provider.

| Command Group | CLI Module | Service Provider Class | Primary Use Case |
|--------------|------------|------------------------|------------------|
| `syslog` | [pymobiledevice3/cli/syslog.py:35-39]() | `OsTraceService` [pymobiledevice3/services/os_trace.py:237]() | Live unified log streaming, filtering, and symbolication metadata |
| `pcap` | [pymobiledevice3/cli/pcap.py:13-17]() | `PcapdService` [pymobiledevice3/services/pcapd.py:14]() | Network traffic capture via Remote Virtual Interface |
| `activation` | [pymobiledevice3/cli/activation.py:9-13]() | `MobileActivationService` [pymobiledevice3/services/mobile_activation.py:56]() | Device activation, deactivation, and activation lock handling |
| `profile` | [pymobiledevice3/cli/profile.py:18-22]() | `MobileConfigService` [pymobiledevice3/services/mobile_config.py:28]() | Configuration profile management, cloud configuration, and device supervision |
| `springboard` | [pymobiledevice3/cli/springboard.py:16-20]() | `SpringBoardServicesService` [pymobiledevice3/services/springboard.py:19]() | Home screen icon layout, wallpapers, metrics, and orientation |

Sources: [pymobiledevice3/cli/syslog.py:35-39](), [pymobiledevice3/cli/profile.py:18-22](), [pymobiledevice3/cli/springboard.py:16-20](), [pymobiledevice3/services/os_trace.py:237](), [pymobiledevice3/services/pcapd.py:14](), [pymobiledevice3/services/mobile_config.py:28](), [pymobiledevice3/services/springboard.py:19](), [pymobiledevice3/services/mobile_activation.py:56]()

Title: Diagnostics Natural Language to Code Entity Mapping
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        SyslogStreaming[""LiveSyslogStreaming""]
        TrafficSniffing[""NetworkPacketCapture""]
        SupervisionMgmt[""DeviceSupervisionAndProfiles""]
        UiSpringBoard[""SpringBoardUIAndIcons""]
        ActivationMgmt[""DeviceActivationHandshake""]
    end

    subgraph "CodeEntitySpace"
        OsTraceClass["OsTraceService<br/>[os_trace.py:237]"]
        PcapClass["PcapdService<br/>[pcapd.py:14]"]
        MobileConfigClass["MobileConfigService<br/>[mobile_config.py:28]"]
        SpringBoardClass["SpringBoardServicesService<br/>[springboard.py:19]"]
        ActivationClass["MobileActivationService<br/>[mobile_activation.py:56]"]
    end

    SyslogStreaming --> OsTraceClass
    TrafficSniffing --> PcapClass
    SupervisionMgmt --> MobileConfigClass
    UiSpringBoard --> SpringBoardClass
    ActivationMgmt --> ActivationClass
```

Sources: [pymobiledevice3/services/os_trace.py:237](), [pymobiledevice3/services/pcapd.py:14](), [pymobiledevice3/services/mobile_config.py:28](), [pymobiledevice3/services/springboard.py:19](), [pymobiledevice3/services/mobile_activation.py:56]()

## Syslog and Process Monitoring

The `OsTraceService` [pymobiledevice3/services/os_trace.py:237]() interfaces with `com.apple.os_trace_relay` to capture unified logging and process streams.

### Live Streaming and Parsing
- **Execution:** The `syslog` CLI commands invoke `OsTraceService.syslog()` to stream binary records [pymobiledevice3/services/os_trace.py:307]().
- **Decoding:** Individual records are parsed by `parse_syslog_entry()` [pymobiledevice3/services/os_trace.py:128]() into structured `SyslogEntry` data classes [pymobiledevice3/services/os_trace.py:99-126](). These contain PIDs, timestamps, log levels (`SyslogLogLevel` [pymobiledevice3/services/os_trace.py:77-88]()), image UUIDs, thread IDs, and subsystem/category labels (`SyslogLabel` [pymobiledevice3/services/os_trace.py:90-96]()).
- **Filtering & Matching:** The CLI module applies advanced filtering functions such as `_should_keep_line()` [pymobiledevice3/cli/syslog.py:166-181](), `_should_skip_line()` [pymobiledevice3/cli/syslog.py:135-141](), and glob-based label filtering `_should_keep_label()` [pymobiledevice3/cli/syslog.py:149-163]().
- **Output Formats:** Supports human-readable colored terminal output via `format_line()` [pymobiledevice3/cli/syslog.py:80-132]() and structured JSON output via `format_json_line()` [pymobiledevice3/cli/syslog.py:47-68]().

Sources: [pymobiledevice3/cli/syslog.py:47-181](), [pymobiledevice3/services/os_trace.py:77-126](), [pymobiledevice3/services/os_trace.py:128-212]()

Title: Syslog Processing Natural Language to Code Mapping
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        LogStreaming[""UnifiedLogStreaming""]
        RecordParsing[""BinaryRecordDecoding""]
        LineFiltering[""RegexpAndGlobFiltering""]
        ColorFormatting[""TerminalColorFormatting""]
    end

    subgraph "CodeEntitySpace"
        SyslogWatch["OsTraceService.syslog<br/>[os_trace.py:307]"]
        ParseEntry["parse_syslog_entry<br/>[os_trace.py:128]"]
        ShouldKeep["_should_keep_line<br/>[syslog.py:166]"]
        FormatLine["format_line<br/>[syslog.py:80]"]
    end

    LogStreaming --> SyslogWatch
    RecordParsing --> ParseEntry
    LineFiltering --> ShouldKeep
    ColorFormatting --> FormatLine
```

Sources: [pymobiledevice3/cli/syslog.py:80-181](), [pymobiledevice3/services/os_trace.py:128-315]()

## Network Packet Capture (PCAP)

Network traffic is monitored using `PcapdService` [pymobiledevice3/services/pcapd.py:14]() interacting with the `com.apple.pcapd` service.
- **Sniffing:** The `watch()` method yields packet containers filtered by interface name or process [pymobiledevice3/services/pcapd.py:283]().
- **PCAPNG Generation:** Captured packets are serialized and written into standard PCAPNG format using the `FileWriter` utility [pymobiledevice3/services/pcapd.py:10]() from the `pcapng` library.
- **Interface Mapping:** Interface types and families are mapped using the `INTERFACE_NAMES` enumeration [pymobiledevice3/services/pcapd.py:16-258]().

Sources: [pymobiledevice3/services/pcapd.py:10-258]()

## Device Activation

The `activation` command group uses `MobileActivationService` [pymobiledevice3/services/mobile_activation.py:56]() (bound to `com.apple.mobileactivationd`) to manage device activation states.
- **State Inquiry:** Queries activation status via `state()` [pymobiledevice3/services/mobile_activation.py:76-89]().
- **Activation Flow:** Requests session info, communicates with Apple activation servers, handles Activation Lock challenge forms (BuddyML), and uploads signed activation records back to the device [pymobiledevice3/services/mobile_activation.py:107-146]().

Sources: [pymobiledevice3/services/mobile_activation.py:56-146]()

## Profile Management and Supervision

The `profile` command group relies on `MobileConfigService` [pymobiledevice3/services/mobile_config.py:28]() (`com.apple.mobile.MCInstall`) to handle configuration profiles, cloud configuration, and device supervision.
- **Listing and Storing:** Profiles can be listed (`get_profile_list`) or stored via `store_profile()` [pymobiledevice3/services/mobile_config.py:97-104]().
- **Silent Installation & Escalation:** Silent profile installation requires prior authentication via `escalate()` [pymobiledevice3/services/mobile_config.py:61-86](), which uses a supervisor private key and certificate keybag file to complete a challenge-response handshake with `MCInstall`.
- **Cloud Configuration:** Fetches or applies MDM supervision cloud configurations via `get_cloud_configuration()` [pymobiledevice3/services/mobile_config.py:106-112]() and `set_cloud_configuration()` [pymobiledevice3/services/mobile_config.py:114-120]().
- **Device Wipe:** Triggers a remote factory reset via `erase_device()` [pymobiledevice3/services/mobile_config.py:138-153](), suppressing expected connection termination errors.

Sources: [pymobiledevice3/services/mobile_config.py:28-153](), [pymobiledevice3/cli/profile.py:18-118]()

## SpringBoard Services

### SpringBoard Services (`SpringBoardServicesService`)
- Manages UI states over `com.apple.springboardservices` [pymobiledevice3/services/springboard.py:19-28]().
- **Icon Layout:** Retrieves and updates home screen icon state via `get_icon_state()` [pymobiledevice3/services/springboard.py:36-47]() and `set_icon_state()` [pymobiledevice3/services/springboard.py:49-58]().
- **Orientation:** Queries display orientation returning an `InterfaceOrientation` enum value (`PORTRAIT`, `LANDSCAPE`, etc.) [pymobiledevice3/services/springboard.py:10-17]().
- **Media & Metrics:** Fetches application icon PNGs, homescreen wallpaper, preview images, and grid layout metrics [pymobiledevice3/services/springboard.py:59-131]().

Sources: [pymobiledevice3/services/springboard.py:10-131]()

## Diagnostics Relay and Hardware Capabilities

### Diagnostics Service (`DiagnosticsService`)
- Provides comprehensive hardware and system capability reporting via MobileGestalt keys (`MobileGestaltKeys` [pymobiledevice3/services/diagnostics.py:8-301]()).

Sources: [pymobiledevice3/services/diagnostics.py:6-301]()

---

# Page: Web Debugging Commands

# Web Debugging Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pymobiledevice3/cli/developer/wda.py](pymobiledevice3/cli/developer/wda.py)
- [pymobiledevice3/cli/webinspector.py](pymobiledevice3/cli/webinspector.py)
- [pymobiledevice3/services/wda.py](pymobiledevice3/services/wda.py)
- [pymobiledevice3/services/web_protocol/cdp_screencast.py](pymobiledevice3/services/web_protocol/cdp_screencast.py)
- [pymobiledevice3/services/web_protocol/inspector_session.py](pymobiledevice3/services/web_protocol/inspector_session.py)
- [pymobiledevice3/services/webinspector.py](pymobiledevice3/services/webinspector.py)
- [tests/services/test_inspector_session.py](tests/services/test_inspector_session.py)
- [tests/services/test_webinspector.py](tests/services/test_webinspector.py)

</details>



## Purpose and Scope

This page covers the technical implementation of web debugging, inspection, and automation features in `pymobiledevice3`. It documents the `webinspector` CLI command group [pymobiledevice3/cli/webinspector.py:162-169](), the underlying Apple Web Inspector Remote (WIR) protocol services (`WebinspectorService` [pymobiledevice3/services/webinspector.py:120-130](), `InspectorSession` [pymobiledevice3/services/web_protocol/inspector_session.py:94-95]()), the Chrome DevTools Protocol (CDP) server [pymobiledevice3/cli/webinspector.py:41-41](), WebDriverAgent (WDA) client helpers [pymobiledevice3/services/wda.py:26-34](), and accessibility audit integrations.

Sources: [pymobiledevice3/cli/webinspector.py:41-169](), [pymobiledevice3/services/webinspector.py:120-130](), [pymobiledevice3/services/web_protocol/inspector_session.py:94-95](), [pymobiledevice3/services/wda.py:26-34]()

---

## Device Prerequisites and Error Handling

Most web debugging commands communicate over the `com.apple.webinspector` lockdown service (or `com.apple.webinspector.shim.remote` for Remote Service Discovery connections) [pymobiledevice3/services/webinspector.py:18-20](). To use these features, specific settings must be enabled on the target iOS device. Failure to enable them raises explicit exceptions that are intercepted by the `catch_errors` decorator [pymobiledevice3/cli/webinspector.py:172-201]() in the CLI layer.

| Feature Required | iOS ≥ 18 | iOS < 18 | Corresponding Exception |
|---|---|---|---|
| **Web Inspector** | Settings → Apps → Safari → Advanced → **Web Inspector** | Settings → Safari → Advanced → **Web Inspector** | `WebInspectorNotEnabledError` [pymobiledevice3/cli/webinspector.py:36]() |
| **Remote Automation** | Settings → Apps → Safari → Advanced → **Remote Automation** | Settings → Safari → Advanced → **Remote Automation** | `RemoteAutomationNotEnabledError` [pymobiledevice3/cli/webinspector.py:35]() |

The `WebinspectorService` verifies state by listening for notifications such as `com.apple.webinspectord.disabled` via `NotificationProxyService` [pymobiledevice3/services/webinspector.py:21-27]().

Sources: [pymobiledevice3/cli/webinspector.py:35-36](), [pymobiledevice3/cli/webinspector.py:172-201](), [pymobiledevice3/services/webinspector.py:18-27]()

---

## Command Overview and CLI Architecture

The CLI framework for web inspection is driven by an `InjectingTyper` group named `webinspector` [pymobiledevice3/cli/webinspector.py:162-169](). 

### CLI Command Summary

| Command | Function / Implementation | Description |
|---|---|---|
| `opened-tabs` | `opened_tabs` [pymobiledevice3/cli/webinspector.py:200-206]() | Lists all inspectable pages and WebViews across open applications. |
| `launch` | `launch` [pymobiledevice3/cli/webinspector.py:225-230]() | Automates Safari to navigate to a target URL. |
| `js-shell` | `run_js_shell` [pymobiledevice3/cli/webinspector.py:605-610]() | Starts an interactive JavaScript REPL with auto-completion. |
| `shell` | `shell` [pymobiledevice3/cli/webinspector.py:357-362]() | Spawns an IPython shell with a pre-configured `WebDriver` instance. |
| `cdp` | `cdp` [pymobiledevice3/cli/webinspector.py:400-405]() | Launches the FastAPI CDP translation server for Chrome DevTools [pymobiledevice3/cli/webinspector.py:41-41](). |

### Natural Language to Code Entity Mapping: Web Inspector & CDP

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_TABS["List Open Safari Tabs"]
        NL_EVAL["Evaluate JavaScript Expression"]
        NL_CDP["Bridge to Chrome DevTools"]
        NL_LAUNCH["Launch URL in Safari"]
    end

    subgraph "CodeEntitySpace"
        CMD_TABS["pymobiledevice3.cli.webinspector:opened_tabs"]
        CMD_JS["pymobiledevice3.cli.webinspector:run_js_shell"]
        CMD_CDP["pymobiledevice3.cli.webinspector:cdp"]
        CMD_LAUNCH["pymobiledevice3.cli.webinspector:launch"]
        
        SVC_INSP["pymobiledevice3.services.webinspector:WebinspectorService"]
        SESS_INSP["pymobiledevice3.services.web_protocol.inspector_session:InspectorSession"]
        SRV_CDP["pymobiledevice3.services.web_protocol.cdp_server:app"]
        DRV_WEB["pymobiledevice3.services.web_protocol.driver:WebDriver"]
    end

    NL_TABS --> CMD_TABS --> SVC_INSP
    NL_EVAL --> CMD_JS --> SESS_INSP
    NL_CDP --> CMD_CDP --> SRV_CDP
    NL_LAUNCH --> CMD_LAUNCH --> DRV_WEB

    SRV_CDP --> SVC_INSP
    DRV_WEB --> SVC_INSP
```
Sources: [pymobiledevice3/cli/webinspector.py:41-405](), [pymobiledevice3/services/webinspector.py:120-160](), [pymobiledevice3/services/web_protocol/inspector_session.py:94-95]()

### Natural Language to Code Entity Mapping: WebDriverAgent & UI Automation

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_WDA_LAUNCH["Launch App via WDA"]
        NL_TAP["Tap UI Element by Selector"]
        NL_PRESS["Press Hardware Button"]
        NL_UNLOCK["Unlock Target Device"]
    end

    subgraph "CodeEntitySpace"
        CMD_LAUNCH["pymobiledevice3.cli.developer.wda:wda_launch"]
        CMD_TAP["pymobiledevice3.cli.developer.wda:wda_tap"]
        CMD_PRESS["pymobiledevice3.cli.developer.wda:wda_press"]
        CMD_UNLOCK["pymobiledevice3.cli.developer.wda:wda_unlock"]
        
        CLI_WDA["pymobiledevice3.services.wda:WdaClient"]
        SRV_WDA["pymobiledevice3.services.wda:WdaServiceClient"]
        SVC_XCUITest["pymobiledevice3.services.dvt.testmanaged.xcuitest:XCUITestService"]
    end

    NL_WDA_LAUNCH --> CMD_LAUNCH --> CLI_WDA
    NL_TAP --> CMD_TAP --> CLI_WDA
    NL_PRESS --> CMD_PRESS --> CLI_WDA
    NL_UNLOCK --> CMD_UNLOCK --> CLI_WDA

    CLI_WDA --> SRV_WDA
    CMD_LAUNCH --> SVC_XCUITest
```
Sources: [pymobiledevice3/cli/developer/wda.py:117-210](), [pymobiledevice3/services/wda.py:26-34]()

---

## Service Architecture and Protocol Layer

### WebinspectorService

`WebinspectorService` manages communication with the device daemon `webinspectord` over `com.apple.webinspector` [pymobiledevice3/services/webinspector.py:18-20](). 

* **Application and Page Tracking:** It decodes application listing dictionaries into `Application` instances and open documents into `Page` instances (categorized by `WirTypes` such as `WirTypes.WEB`, `WirTypes.WEB_PAGE`, or `WirTypes.JAVASCRIPT`) [pymobiledevice3/services/webinspector.py:53-108]().
* **Target Identification:** `make_target_id()` combines an application identifier and a page identifier (`app_id:page_id`) to ensure global uniqueness when dealing with multiple processes hosting `JSContext` debuggables [pymobiledevice3/services/webinspector.py:38-50]().
* **Background Task:** A background asyncio task processes incoming RPC notifications and synchronizes state dictionaries [pymobiledevice3/services/webinspector.py:156-159]().

Sources: [pymobiledevice3/services/webinspector.py:18-160]()

### InspectorSession

`InspectorSession` coordinates the exchange of debugging commands for a specific target ID [pymobiledevice3/services/web_protocol/inspector_session.py:94-100]().
* Handles protocol message dispatching for domains like `Target`, `Console`, `Heap`, and `Runtime` [pymobiledevice3/services/web_protocol/inspector_session.py:108-118]().
* Manages console message logging (`console_logger`, `heap_logger`) and decodes JavaScript object structures via `JSObjectProperties` and `JSObjectPreview` [pymobiledevice3/services/web_protocol/inspector_session.py:63-91]().

Sources: [pymobiledevice3/services/web_protocol/inspector_session.py:63-118]()

---

## Chrome DevTools Protocol (CDP) Server

The `cdp` command runs a FastAPI application [pymobiledevice3/cli/webinspector.py:41-41]() defined in `pymobiledevice3/services/web_protocol/cdp_server.py` that translates incoming Chrome DevTools Protocol requests into Apple Web Inspector Remote (WIR) primitives.

### Core CDP Modules

| Module | Core Class / Role | Description |
|---|---|---|
| `cdp_server.py` | FastAPI `app`, `find_chrome()` [pymobiledevice3/cli/webinspector.py:41-41]() | Serves HTTP endpoints (`/json/list`, `/json/version`), WebSocket proxying, and the DevTools frontend. |
| `cdp_browser.py` | `CdpBrowser` | Manages browser-level target discovery (`Target.setDiscoverTargets`), session multiplexing, and page locking. |
| `cdp_target.py` | `CdpTarget` | Translates per-page DOM, Page, Runtime, and Debugger domain messages between CDP and WIR [pymobiledevice3/services/web_protocol/cdp_target.py:13-63](). |
| `cdp_screencast.py` | `ScreenCast` [pymobiledevice3/services/web_protocol/cdp_screencast.py:16-17]() | Captures remote screen frames via `Page.snapshotRect`, scales them using Pillow (`Image`), and streams frames over CDP (`Page.screencastFrame`) [pymobiledevice3/services/web_protocol/cdp_screencast.py:53-160](). |

```mermaid
sequenceDiagram
    participant Chrome as "Chrome DevTools Frontend"
    participant FastAPI as "pymobiledevice3 cdp_server"
    participant Browser as "CdpBrowser / CdpTarget"
    participant WIR as "WebinspectorService"
    participant Device as "iOS Device (webinspectord)"

    Chrome->>FastAPI: "WebSocket Connection (/devtools/page/...)"
    FastAPI->>Browser: "Route to CdpTarget"
    Browser->>WIR: "Translate CDP Method -> WIR Plist"
    WIR->>Device: "Encrypted Service Connection"
    Device-->>WIR: "WIR Response / Event"
    WIR-->>Browser: "Decoded Notification"
    Browser-->>FastAPI: "Translate WIR -> CDP JSON Event"
    FastAPI-->>Chrome: "WebSocket TextMessage"
```
Sources: [pymobiledevice3/cli/webinspector.py:41-41](), [pymobiledevice3/services/web_protocol/cdp_screencast.py:16-160]()

---

## JavaScript Shells and Introspection

The `js-shell` command provides an interactive REPL supporting dynamic code evaluation and intelligent tab completion [pymobiledevice3/cli/webinspector.py:605-648]().

### REPL Backends and Class Hierarchy

```mermaid
classDiagram
    class JsShell {
        <<abstract>>
        +evaluate_expression(exp)
        +navigate(url)
    }
    class InspectorJsShell {
        +InspectorSession inspector_session
        +evaluate_expression()
    }
    class AutomationJsShell {
        +WebDriver driver
        +evaluate_expression()
    }
    class InspectorSession {
        +runtime_evaluate(exp)
        +send_command(method)
    }
    class WebDriver {
        +execute_script(script)
    }

    JsShell <|-- InspectorJsShell
    JsShell <|-- AutomationJsShell
    InspectorJsShell --> InspectorSession : "uses"
    AutomationJsShell --> WebDriver : "uses"
```
Sources: [pymobiledevice3/cli/webinspector.py:605-648](), [pymobiledevice3/services/web_protocol/inspector_session.py:94-171]()

### Auto-Completion Mechanism
1. **Script Injection:** A predefined template script (`SCRIPT`) is executed on the remote target [pymobiledevice3/cli/webinspector.py:48-70]().
2. **Prototype Traversal:** The injected script iterates through object properties using `Object.getOwnPropertyNames()` along the prototype chain [pymobiledevice3/cli/webinspector.py:49-65]().
3. **Filtering:** Retrieved property names are filtered locally against `JS_RESERVED_WORDS` before presenting completions in the `prompt_toolkit` session [pymobiledevice3/cli/webinspector.py:72-137]().

Sources: [pymobiledevice3/cli/webinspector.py:48-137](), [pymobiledevice3/cli/webinspector.py:605-648]()

---

## WebDriverAgent (WDA) & UI Automation Commands

The `wda` command group provides integration with WebDriverAgent for testing and UI automation tasks [pymobiledevice3/cli/developer/wda.py:18-22]().

### Core WDA Classes

* `WdaClient` [pymobiledevice3/services/wda.py:26-34](): Synchronous HTTP client communicating with a running WebDriverAgent instance over REST endpoints (default port `8100`) [pymobiledevice3/services/wda.py:21-22](). Handles sessions (`start_session`), finding elements (`find_element`), clicking (`click`), pressing buttons (`press_button`), and unlocking (`unlock`) [pymobiledevice3/services/wda.py:63-159]().
* `WdaServiceClient`: Async wrapper supporting routing requests through a `LockdownServiceProvider` connection without local port forwarding [pymobiledevice3/services/wda.py:5-7]().

Sources: [pymobiledevice3/cli/developer/wda.py:18-22](), [pymobiledevice3/services/wda.py:5-34](), [pymobiledevice3/services/wda.py:63-159]()

---

## Accessibility Audit Tools

UI accessibility analysis is performed using DTX-based diagnostic services.

* **Implementation:** The `AccessibilityAudit` service leverages the `DtxServiceProvider` base class to communicate with `axauditord` channels on the device.
* **Data Retrieval:** It evaluates system settings (`AXAuditDeviceSetting_v1`) and collects compliance issues (`AXAuditIssue_v1`).

Sources: [pymobiledevice3/dtx_service_provider.py]()

---

# Page: Restore and Recovery Commands

# Restore and Recovery Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/troubleshooting.md](docs/guides/troubleshooting.md)
- [pymobiledevice3/cli/amfi.py](pymobiledevice3/cli/amfi.py)
- [pymobiledevice3/cli/backup.py](pymobiledevice3/cli/backup.py)
- [pymobiledevice3/cli/mounter.py](pymobiledevice3/cli/mounter.py)
- [pymobiledevice3/cli/restore.py](pymobiledevice3/cli/restore.py)
- [pymobiledevice3/irecv.py](pymobiledevice3/irecv.py)
- [pymobiledevice3/restore/base_restore.py](pymobiledevice3/restore/base_restore.py)
- [pymobiledevice3/restore/device.py](pymobiledevice3/restore/device.py)
- [pymobiledevice3/restore/img4.py](pymobiledevice3/restore/img4.py)
- [pymobiledevice3/restore/recovery.py](pymobiledevice3/restore/recovery.py)
- [pymobiledevice3/restore/restore.py](pymobiledevice3/restore/restore.py)
- [pymobiledevice3/restore/tss.py](pymobiledevice3/restore/tss.py)
- [pymobiledevice3/services/amfi.py](pymobiledevice3/services/amfi.py)
- [pymobiledevice3/services/device_link.py](pymobiledevice3/services/device_link.py)
- [pymobiledevice3/services/mobile_image_mounter.py](pymobiledevice3/services/mobile_image_mounter.py)
- [pymobiledevice3/services/mobilebackup2.py](pymobiledevice3/services/mobilebackup2.py)
- [tests/cli/test_backup_cli.py](tests/cli/test_backup_cli.py)
- [tests/services/test_backup2.py](tests/services/test_backup2.py)
- [tests/services/test_mobile_image_mounter.py](tests/services/test_mobile_image_mounter.py)
- [tests/test_restore_device_repr.py](tests/test_restore_device_repr.py)

</details>



This page documents the `pymobiledevice3` restore and recovery command ecosystem, covering firmware restoration via IPSW, recovery and DFU mode operations (`IRecv`), SHSH blob management (`TSSRequest`), developer disk image mounting and cryptex management (`MobileImageMounterService`), AMFI developer mode enablement, and device backups (`Mobilebackup2Service`).

---

## Command Group Overview

The command groups responsible for firmware, recovery, image mounting, AMFI, and backups provide comprehensive management of device life-cycle states:

| Command Group | Purpose | Key Implementation Classes |
|---------------|---------|----------------------------|
| `restore` | IPSW updates/erase, blob fetching, recovery/DFU shell | `Restore`, `IRecv`, `TSSRequest` [pymobiledevice3/cli/restore.py:51-55]() |
| `mounter` | Mount/unmount Developer Disk Images and Personalized images | `MobileImageMounterService`, `DeveloperDiskImageMounter` [pymobiledevice3/services/mobile_image_mounter.py:36-52]() |
| `backup2` | Create, inspect, filter, and restore MobileBackup2 backups | `Mobilebackup2Service`, `DeviceLink` [pymobiledevice3/cli/backup.py:16-20]() |
| `amfi` | Reveal and enable Developer Mode on device | `AmfiService` [pymobiledevice3/services/amfi.py:17-34]() |

Sources: [pymobiledevice3/cli/restore.py:51-55](), [pymobiledevice3/services/mobile_image_mounter.py:36-52](), [pymobiledevice3/cli/backup.py:16-20](), [pymobiledevice3/services/amfi.py:17-34]()

---

## Device Detection and Connection

### Device Dependency Resolution

The restore CLI commands employ dependency injection via `device_dependency()` to resolve targets dynamically across Normal, Recovery, and DFU states [pymobiledevice3/cli/restore.py:101-110](). It first scans connected USB devices via `usbmux.list_devices()`, attempts to establish a `LockdownClient` connection, and checks the ECID [pymobiledevice3/cli/restore.py:74-91](). If no normal mode device matches or usbmuxd is unavailable, it instantiates an `IRecv` polling client for recovery/DFU mode [pymobiledevice3/cli/restore.py:97-98]().

**Diagram: Restore Device Dependency Resolution**
```mermaid
graph TB
    subgraph "Code Entity Space"
        Dep["device_dependency"]
        List["usbmux.list_devices"]
        Lock["create_using_usbmux"]
        Recv["IRecv"]
        DevClass["Device"]
    end

    subgraph "Natural Language Space"
        Start["StartCommand"]
        USB["ScanUSBHub"]
        CheckNormal["IsNormalMode"]
        CheckRecv["IsRecoveryDFU"]
        Final["TargetDeviceObject"]
    end

    Start --> Dep
    Dep --> List
    List --> USB
    USB --> Lock
    Lock --> CheckNormal
    CheckNormal -- "Yes" --> DevClass
    CheckNormal -- "No" --> Recv
    Recv --> CheckRecv
    CheckRecv -- "Yes" --> DevClass
    DevClass --> Final
```

Sources: [pymobiledevice3/cli/restore.py:58-110](), [pymobiledevice3/irecv.py:78-84]()

---

## Firmware Restoration Pipeline

### `update` and `erase` Execution

The `restore update` command invokes `restore_update_task()`, orchestrating firmware installation through the `Restore` state machine [pymobiledevice3/cli/restore.py:190-210](). It manages boot ramdisk deployment, ASR streaming, and response handling for firmware update messages [pymobiledevice3/restore/restore.py:48-68](). It supports TSS batching for peripherals via `_enable_tss_batch` [pymobiledevice3/restore/restore.py:121-152]().

Base restoration parameters and manifest parsing are handled by `BaseRestore`, which extracts build identities matching update or erase behaviors [pymobiledevice3/restore/base_restore.py:23-28]() and `Recovery` [pymobiledevice3/restore/recovery.py:24-37]().

**Diagram: Restore Message Dispatch Flow**
```mermaid
graph TB
    subgraph "Code Entity Space"
        Task["restore_update_task"]
        Rest["Restore.update"]
        Recv["Recovery"]
        ASR["ASRClient"]
    end

    subgraph "Natural Language Space"
        CLI["CLICommandInput"]
        StateM["RestoreStateMachine"]
        Dispatch["MessageDispatcher"]
        SendFS["TransmitFilesystem"]
    end

    CLI --> Task
    Task --> Rest
    Rest --> Recv
    Recv --> ASR
```

Sources: [pymobiledevice3/cli/restore.py:190-210](), [pymobiledevice3/restore/restore.py:48-152](), [pymobiledevice3/restore/recovery.py:24-37]()

---

## TSS Protocol & SHSH Blob Management

The TSS client infrastructure handles signing requests against Apple's signing server (`http://gs.apple.com/TSS/controller?action=2`) [pymobiledevice3/restore/tss.py:49](). `TSSRequest` constructs parameter dictionaries, applies `RestoreRequestRules` conditionally based on device parameters [pymobiledevice3/restore/tss.py:118-155](), and manages common tags [pymobiledevice3/restore/tss.py:157-172](). `TSSResponse` wraps the server reply, exposing properties like `ap_img4_ticket` and `bb_ticket` [pymobiledevice3/restore/tss.py:87-100]().

Sources: [pymobiledevice3/restore/tss.py:49-172]()

---

## IMG4 Personalization & Component Stitching

Firmware components are personalized using `stitch_component()` from `pymobiledevice3/restore/img4.py` [pymobiledevice3/restore/img4.py:129-168](). It maps component names to their four-character codes via `COMPONENT_FOURCC` [pymobiledevice3/restore/img4.py:12-126](), attaches appropriate nonce slots (`snid` / `anid`) when required [pymobiledevice3/restore/img4.py:145-161](), and combines the `IM4P` payload, `IM4M` ticket (`ApImg4Ticket`), and optional `IM4R` properties into a final `IMG4` container [pymobiledevice3/restore/img4.py:168]().

Sources: [pymobiledevice3/restore/img4.py:12-168]()

---

## Developer Disk Image Mounting and Cryptex (`mounter`)

The `mounter` group utilizes `MobileImageMounterService` and specialized subclasses (`DeveloperDiskImageMounter`, `PersonalizedImageMounter`) over `com.apple.mobile.mobile_image_mounter` [pymobiledevice3/services/mobile_image_mounter.py:36-57]().

- **Operations**: Supports `CopyDevices` (`copy_devices()`), `LookupImage` (`lookup_image()`), mounting (`mount()`), unmounting (`unmount_image()`), and developer mode status queries [pymobiledevice3/services/mobile_image_mounter.py:76-150]().
- **Validation**: `raise_if_cannot_mount()` verifies mount status and enforces Developer Mode prerequisites on iOS 16+ [pymobiledevice3/services/mobile_image_mounter.py:63-74]().

Sources: [pymobiledevice3/services/mobile_image_mounter.py:36-160](), [pymobiledevice3/cli/mounter.py:39-210]()

---

## Developer Mode & AMFI (`amfi`)

Developer mode is managed via `AmfiService` communicating over the `com.apple.amfi.lockdown` service [pymobiledevice3/services/amfi.py:17-34](). 

- `reveal_developer_mode_option_in_ui()` exposes the toggle in Settings [pymobiledevice3/services/amfi.py:36-48]().
- `enable_developer_mode()` enables developer mode, handles device reboots, and confirms prompts post-restart [pymobiledevice3/services/amfi.py:50-100]().

Sources: [pymobiledevice3/services/amfi.py:17-100]()

---

## Device Backups and Restores (`backup2`)

The `backup2` group utilizes `Mobilebackup2Service` over `com.apple.mobilebackup2` to manage encrypted or unencrypted backups [pymobiledevice3/cli/backup.py:16-20](), [pymobiledevice3/services/mobilebackup2.py:1-41]().

- **DeviceLink Protocol Integration**: Backups are driven by the `DeviceLink` engine (`dl_loop()`), which processes file creation, uploads, downloads, and disk space management callbacks [pymobiledevice3/services/device_link.py:106-169](). On macOS, `_darwin_important_available_capacity()` queries `NSURLVolumeAvailableCapacityForImportantUsageKey` via the Objective-C runtime to evaluate purgeable APFS space [pymobiledevice3/services/device_link.py:51-104]().
- **Filtering and Presets**: Backups can be filtered using preset selection rules (e.g., SMS, contacts, WhatsApp) or regular expressions via `BackupSelectionRule` and `BackupSelection` [pymobiledevice3/services/mobilebackup2.py:84-170](), [pymobiledevice3/cli/backup.py:139-143]().

Sources: [pymobiledevice3/cli/backup.py:16-167](), [pymobiledevice3/services/mobilebackup2.py:84-170](), [pymobiledevice3/services/device_link.py:51-169]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/markdown-lint.yml](.github/workflows/markdown-lint.yml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/guides/writing-commands-with-service-provider.md](docs/guides/writing-commands-with-service-provider.md)
- [docs/index.md](docs/index.md)
- [markdownlint-config.json](markdownlint-config.json)
- [misc/RemoteXPC.md](misc/RemoteXPC.md)
- [misc/pyinstaller.md](misc/pyinstaller.md)
- [misc/understanding_idevice_protocol_layers.md](misc/understanding_idevice_protocol_layers.md)
- [pymobiledevice3/cli/lockdown.py](pymobiledevice3/cli/lockdown.py)
- [pymobiledevice3/cli/remote.py](pymobiledevice3/cli/remote.py)
- [pymobiledevice3/cli/restore.py](pymobiledevice3/cli/restore.py)
- [pymobiledevice3/irecv.py](pymobiledevice3/irecv.py)
- [pymobiledevice3/lockdown.py](pymobiledevice3/lockdown.py)
- [pymobiledevice3/remote/tunnel_service.py](pymobiledevice3/remote/tunnel_service.py)
- [pymobiledevice3/remote/utils.py](pymobiledevice3/remote/utils.py)
- [pymobiledevice3/restore/base_restore.py](pymobiledevice3/restore/base_restore.py)
- [pymobiledevice3/restore/device.py](pymobiledevice3/restore/device.py)
- [pymobiledevice3/restore/img4.py](pymobiledevice3/restore/img4.py)
- [pymobiledevice3/restore/recovery.py](pymobiledevice3/restore/recovery.py)
- [pymobiledevice3/restore/restore.py](pymobiledevice3/restore/restore.py)
- [pymobiledevice3/restore/tss.py](pymobiledevice3/restore/tss.py)
- [pymobiledevice3/service_connection.py](pymobiledevice3/service_connection.py)
- [pymobiledevice3/tcp_forwarder.py](pymobiledevice3/tcp_forwarder.py)
- [pymobiledevice3/tunneld/server.py](pymobiledevice3/tunneld/server.py)
- [pymobiledevice3/tunneld/ws_bridge.py](pymobiledevice3/tunneld/ws_bridge.py)
- [pymobiledevice3/usbmux.py](pymobiledevice3/usbmux.py)
- [tests/test_restore_device_repr.py](tests/test_restore_device_repr.py)
- [tests/test_service_connection.py](tests/test_service_connection.py)
- [tests/test_tunneld_connect.py](tests/test_tunneld_connect.py)
- [tests/test_tunneld_federation.py](tests/test_tunneld_federation.py)
- [tests/test_tunneld_ws_bridge.py](tests/test_tunneld_ws_bridge.py)

</details>



## Purpose and Scope

This page serves as a comprehensive glossary for codebase-specific terms, technical jargon, architectural abbreviations, and domain concepts used throughout `pymobiledevice3`. It provides precise definitions and maps Apple's proprietary terminology to the exact classes, functions, and modules implemented in the codebase.

---

## Core Communication Concepts

### Usbmux / usbmuxd
The USB Multiplexor daemon responsible for coordinating multiple connections to an iOS device over a single USB cable or network link. In `pymobiledevice3`, it is the foundational entry point for device discovery and socket establishment.
*   **Implementation:** `PlistMuxConnection` and `BinaryMuxConnection` handle low-level communication with the host's usbmuxd daemon [pymobiledevice3/usbmux.py:154-205]().
*   **MuxDevice:** A data class representing a discovered device with its `devid`, `serial` (UDID), and `connection_type` ("USB" or "Network") [pymobiledevice3/usbmux.py:128-152]().
*   **Data Flow:** `MuxConnection.create()` establishes a socket connection to `/var/run/usbmuxd` on Unix-like systems or `127.0.0.1:27015` on Windows [pymobiledevice3/usbmux.py:39-42](), dispatching plist or binary request packets to enumerate devices or forward ports [pymobiledevice3/usbmux.py:188-207]().

Sources: [pymobiledevice3/usbmux.py:39-42](), [pymobiledevice3/usbmux.py:128-152](), [pymobiledevice3/usbmux.py:154-205](), [pymobiledevice3/usbmux.py:188-207]()

### Lockdown
The primary service daemon running on every iOS device (traditionally on TCP port 62078). It reports device inventory values, manages host-to-device pairing records, and initiates all auxiliary services (such as syslog, AFC, and debuggers).
*   **Implementation:** `LockdownClient` is the abstract/concrete interface for interacting with the `lockdownd` daemon [pymobiledevice3/lockdown.py:95-108]().
*   **StartService:** The mechanism by which a client requests Lockdown to spawn a specific service and return an open port or socket [pymobiledevice3/cli/lockdown.py:44-51](). Service starting is also supported via `LockdownServiceProvider` [pymobiledevice3/lockdown_service_provider.py:1-25]().

Sources: [pymobiledevice3/lockdown.py:95-108](), [pymobiledevice3/cli/lockdown.py:44-51](), [pymobiledevice3/lockdown_service_provider.py:1-25]()

### ServiceConnection
A socket abstraction wrapper that adds support for Apple's standard length-prefixed plist message framing (a 4-byte big-endian integer header followed by a plist payload).
*   **Implementation:** `ServiceConnection` in [pymobiledevice3/service_connection.py:100-133]().
*   **Serialization:** Uses `build_plist` for outgoing messages [pymobiledevice3/service_connection.py:49-62]() and `parse_plist` for robust XML/Binary decoding [pymobiledevice3/service_connection.py:65-84]().
*   **SSL/TLS Upgrade:** Many lockdown services require upgrading the raw connection to TLS after the initial handshake, handled via `ServiceConnection.upgrade_to_tls()` [pymobiledevice3/service_connection.py:220-252]().

Sources: [pymobiledevice3/service_connection.py:49-133](), [pymobiledevice3/service_connection.py:220-252]()

### Protocol to Code Entity Mapping

Diagram: Protocol to Code Entity Mapping
```mermaid
graph TD
    subgraph "Apple_Protocol_Space"
        USB["USB Physical Layer"]
        USBMux["usbmuxd Protocol"]
        Lockdown["Lockdown Protocol"]
        Service["Service Protocol (Plist/Raw)"]
    end

    subgraph "Code_Entity_Space"
        MuxConn["PlistMuxConnection"]
        LDClient["LockdownClient"]
        SConn["ServiceConnection"]
        MDevice["MuxDevice"]
    end

    USB --> MDevice
    USBMux --> MuxConn
    Lockdown --> LDClient
    Service --> SConn

    MuxConn -- "creates" --> SConn
    LDClient -- "uses" --> SConn
    MDevice -- "connects via" --> MuxConn
```
Sources: [pymobiledevice3/usbmux.py:128-152](), [pymobiledevice3/lockdown.py:95-108](), [pymobiledevice3/service_connection.py:100-133]()

---

## iOS 17+ Tunneling & Remote Pairing

### RemoteXPC / CoreDevice / RSD
Starting with iOS 17, many developer and management services shifted from Lockdown-initiated TCP connections to a network tunneling architecture based on RemoteXPC, QUIC/TCP, and Remote Service Discovery (RSD).
*   **Tunnel Service:** Managed by services such as `CoreDeviceTunnelProxy` and `RemotePairingLockdownService` [pymobiledevice3/cli/lockdown.py:24]() (and CLI commands under `pymobiledevice3.cli.remote`).
*   **RSD:** Replaces Lockdown for discovering services over the tunnel's IPv6 interface, implemented via `RemoteServiceDiscoveryService` [pymobiledevice3/remote/remote_service_discovery.py:80-143]().

Sources: [pymobiledevice3/cli/lockdown.py:24](), [pymobiledevice3/remote/remote_service_discovery.py:80-143]()

### SRP (Secure Remote Password)
A password-authenticated key exchange (PAKE) protocol used during the `pair` command for network-connected or iOS 17+ devices to establish cryptographic trust without transmitting credentials in cleartext.
*   **Implementation:** Leverages underlying SRP session classes during remote pairing handshakes and tunnel setup [pymobiledevice3/cli/lockdown.py:24]().

Sources: [pymobiledevice3/cli/lockdown.py:24]()

### TunTap / utun / Userspace Stack
Virtual network interfaces used to route IPv6 traffic between the host operating system and the iOS device tunnel.
*   **Implementation:** Utilizes `TunTapDevice` to instantiate virtual adapters alongside userspace TCP stacks (`UserspaceRsdTunnel`) to avoid root/administrator requirements [pymobiledevice3/tcp_forwarder.py:12-15]().

Sources: [pymobiledevice3/tcp_forwarder.py:12-15]()

### Tunneling Data Flow

Diagram: Tunneling Data Flow Sequence
```mermaid
sequenceDiagram
    participant CLI as "pymobiledevice3 remote start-tunnel"
    participant T as "CoreDeviceTunnelProxy"
    participant V as "TunTapDevice"
    participant D as "iOS Device"

    CLI->>T: "start_tunnel()"
    T->>D: "Handshake (SRP / X25519)"
    T->>V: "Create Virtual Interface"
    loop Packet Relay
        V->>T: "Read IPv6 Packet"
        T->>D: "Wrap & Send (CDTunnelPacket)"
        D->>T: "Receive Packet"
        T->>V: "Write to interface"
    end
```
Sources: [pymobiledevice3/cli/lockdown.py:196-202]()

---

## Instrumentation & Diagnostics

### DTX Protocol
A proprietary Apple RPC multiplexing protocol used by "Instruments" and developer tools (`dvt/`). It manages message framing, channels, and fragmented payloads over secure TCP sockets.
*   **Implementation:** Logic resides across the `dvt/` package and `DvtSecureSocketProxy` [pymobiledevice3/remote/remotexpc.py:132-140]().

Sources: [pymobiledevice3/remote/remotexpc.py:132-140]()

### AFC (Apple File Conduit)
The protocol used to access and manage the iOS device filesystem sandbox. It supports file reading, writing, directory listing, and metadata queries.
*   **Implementation:** Errors and response codes are encapsulated in `AfcError` and related service classes. Exposed via the `afc` CLI group.

Sources: [pymobiledevice3/service_connection.py:49-84]()

### Crash Reports
Management of device diagnostic logs, crash reports, and system diagnostics archives.
*   **Implementation:** `CrashReportsManager` interfaces with the `com.apple.crashreportcopymobile` service.

Sources: [pymobiledevice3/lockdown.py:95-108]()

---

## Restore & Recovery

### IRecv
The interface for communicating with Apple devices when they are operating in Recovery mode, DFU mode, or WTF mode, utilizing low-level USB control and bulk transfers via PyUSB.
*   **Implementation:** Encapsulated by the `IRecv` class [pymobiledevice3/irecv.py:78-84]() and backed by the `IRECV_DEVICES` hardware database [pymobiledevice3/lockdown.py:73-75]().

Sources: [pymobiledevice3/lockdown.py:73-75](), [pymobiledevice3/irecv.py:78-84]()

### TSS (Ticket Signing Server)
Apple's online authorization server (`gs.apple.com`) that validates and signs cryptographic tickets (such as `ApImg4Ticket`) required to boot or restore firmware components.
*   **Implementation:** `TSSRequest` constructs the plist payload sent to Apple's signing server [pymobiledevice3/restore/tss.py:109-115](), and `TSSResponse` processes the signed ticket [pymobiledevice3/restore/tss.py:87-96]().

Sources: [pymobiledevice3/restore/tss.py:87-96](), [pymobiledevice3/restore/tss.py:109-115]()

### IMG4
The container format used for secure firmware components (such as KernelCache, DeviceTree, and iBoot) containing encoded payloads (`IM4P`), cryptographic tickets (`IM4M`), and restore properties (`IM4R`).
*   **Implementation:** Handled by `stitch_component` and related classes in the restore pipeline [pymobiledevice3/restore/restore.py:121-136]().

Sources: [pymobiledevice3/restore/restore.py:121-136]()

### Restore State Transitions

Diagram: Restore State Transitions
```mermaid
stateDiagram-v2
    [*] --> NormalMode: "Device Connected"
    NormalMode --> RecoveryMode: "Recovery.enter_recovery()"
    RecoveryMode --> RestoreMode: "Recovery.boot_ramdisk()"
    RestoreMode --> Personalizing: "TSSRequest/Response"
    Personalizing --> Flashing: "ASR (Apple Software Restore)"
    Flashing --> [*]: "Success"
```
Sources: [pymobiledevice3/restore/restore.py:121-136](), [pymobiledevice3/restore/recovery.py:24-28]()

---

## Miscellaneous Abbreviations

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **UDID** | Unique Device Identifier (Serial Number) | `MuxDevice.serial` [pymobiledevice3/usbmux.py:128-133]() |
| **ECID** | Exclusive Chip ID (UniqueChipID) | `ApECID` in `TSSRequest` [pymobiledevice3/restore/tss.py:109-115]() |
| **BUID** | Boot Unique ID / System BUID | `SYSTEM_BUID` [pymobiledevice3/lockdown.py:76]() |
| **ASR** | Apple Software Restore (Imaging utility) | `ASRClient` [pymobiledevice3/restore/restore.py:22-28]() |
| **FDR** | Factory Data Recovery | `FDRClient` [pymobiledevice3/restore/restore.py:31-31]() |
| **IPSW** | iPhone Software (Firmware package) | `IPSW` parser [pymobiledevice3/restore/restore.py:17-19]() |
| **WIR** | Web Inspector Remote | `WebinspectorService` [pymobiledevice3/remote/remote_service_discovery.py:41-46]() |
| **CDP** | Chrome DevTools Protocol | `cdp_server` module |
| **DDI** | Developer Disk Image | Mounted via `MobileImageMounter` |
| **RSD** | Remote Service Discovery | `RemoteServiceDiscoveryService` [pymobiledevice3/remote/remote_service_discovery.py:80-93]() |

Sources: [pymobiledevice3/usbmux.py:128-133](), [pymobiledevice3/lockdown.py:76](), [pymobiledevice3/remote/remote_service_discovery.py:41-46](), [pymobiledevice3/remote/remote_service_discovery.py:80-93](), [pymobiledevice3/restore/restore.py:17-31](), [pymobiledevice3/restore/tss.py:109-115]()