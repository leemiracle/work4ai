# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [site/public/index.html](site/public/index.html)
- [site/public/site.css](site/public/site.css)
- [src/decompnet/__init__.py](src/decompnet/__init__.py)
- [src/decompnet/app/cli.py](src/decompnet/app/cli.py)

</details>



`decomp.wtf` (packaged as `decompnet`) is a local, AI-agent-driven matching decompilation system designed to ingest retro game binaries and produce clean C source code that compiles byte-for-byte to the original executable [pyproject.toml:2-4](). Operating entirely on the local machine without cloud telemetry or required accounts, it integrates AI agents via the Model Context Protocol (MCP) with original period compilers and binary analysis tools [README.md:70]().

> [!NOTE]
> **Project Status:** `decomp.wtf` has been officially discontinued and archived by its author [README.md:1-7](). The repository remains available under the MIT license, but active maintenance, issue resolution, and feature updates have ceased [README.md:7](). Installations will continue to function locally [README.md:7]().

Sources: [pyproject.toml:1-6](), [README.md:1-12](), [src/decompnet/__init__.py:1-6]()

---

## High-Level Architecture

The system operates as a local client-server stack bridging natural language AI agents with low-level binary analysis and compilation pipelines. Users or automated agents interact with the system via the command-line interface or an embedded Model Context Protocol (MCP) server, which talks to a local Starlette/Uvicorn server managing project state, function claims, and compilation runs.

```mermaid
graph TD
    subgraph "Natural Language & User Space"
        A1["CLI Entrypoint" -->|"decompnet.app.cli:main"| B1]
        A2["AI Agent" -->|"MCP Protocol"| C1]
    end

    subgraph "Server & Application Layer"
        B1["Local Server" -->|"server.py build()"| C1["MCP Tool Surface" -->|"tools.py build_mcp"| D1]
        B1 -->|"HTTP / WS"| E1["Web SPA GUI" -->|"app.js"| F1]
    end

    subgraph "Coordination & Engine Layer"
        C1 -->|"Claims & Attempts"| D1["RomNetwork Engine" -->|"engine.py RomNetwork"| E2]
        C1 -->|"Fork Management"| D2["ForkEngine" -->|"forkengine.py"| E3]
    end

    Sources: [pyproject.toml:30-32](), [src/decompnet/app/cli.py:120-163](), [src/decompnet/app/server.py](), [src/decompnet/app/tools.py]()
```

### System Pipeline and Component Mapping

To understand how natural language requests translate into binary-accurate C functions, the system routes tasks through specific modules responsible for ingestion, agent coordination, and compilation checks:

```mermaid
graph LR
    subgraph "Ingestion & Detection"
        IN["ROM/Disc Binary" -->|"detect.py"| SP["split.py splat64"]
    end

    subgraph "Analysis & Matching"
        SP -->|"Function Slices"| NT["RomNetwork engine.py"]
        NT -->|"Compile & Diff"| SC["scoring.py diff score"]
    end

    subgraph "Agent Automation"
        AG["AI Agent tools.py"] -->|"Claim / Edit context.h"| NT
        AG -->|"Invoke Compiler"| SC
    end

    subgraph "Rebuildable Output"
        SC -->|"Score 0 Match"| EX["export.py rebuildable tree"]
    end

    Sources: [src/decompnet/app/detect.py](), [src/decompnet/app/split.py](), [src/decompnet/app/engine.py](), [src/decompnet/app/scoring.py](), [src/decompnet/app/tools.py](), [src/decompnet/app/export.py]()
```

Sources: [pyproject.toml:30-36](), [src/decompnet/app/cli.py:120-163](), [src/decompnet/app/server.py](), [src/decompnet/app/engine.py](), [src/decompnet/app/tools.py](), [src/decompnet/app/static/app.js](), [src/decompnet/app/detect.py](), [src/decompnet/app/split.py](), [src/decompnet/app/scoring.py](), [src/decompnet/app/export.py]()

---

## Repository Layout

The codebase is organized into a modular Python package under `src/decompnet/`, accompanied by documentation, public web assets, and test suites:

| Path / Directory | Description |
| :--- | :--- |
| `src/decompnet/cli.py` | Primary `decompnet` entrypoint and bridge manager [pyproject.toml:31]() |
| `src/decompnet/app/cli.py` | The main `decomp` launcher, port binding, and server runner [src/decompnet/app/cli.py:1-25]() |
| `src/decompnet/app/server.py` | Starlette HTTP server, REST API routing, security guards, and MCP mounting |
| `src/decompnet/app/engine.py` | `RomNetwork` coordination engine for ROM projects [src/decompnet/app/cli.py:123]() |
| `src/decompnet/app/forkengine.py` | Lifecycle management for public decompilation forks |
| `src/decompnet/app/tools.py` | Model Context Protocol (MCP) tool catalog (`build_mcp`) |
| `src/decompnet/app/scoring.py` | Binary diff scoring and ELF object comparison |
| `src/decompnet/app/export.py` | Rebuildable project tree export pipeline |
| `tests/` | Comprehensive pytest suite covering platform engines and agent hooks [pyproject.toml:38-41]() |
| `site/` | Landing page, documentation, and installation script hosting |

Sources: [pyproject.toml:30-41](), [src/decompnet/app/cli.py:1-26]()

---

## Child Pages

For detailed technical specifications, refer to the child pages:

- **[Installation and Setup](#1.1)** — Linux `install.sh` pipeline, Windows `install.ps1` and WSL2 provisioning, Docker setup, development scripts, `uv` tool integration, and `decomp setup` toolchain downloading.
- **[CLI Commands](#1.2)** — `decomp` and `decompnet` command entrypoints (`run`, `url`, `setup`, `stop`, `connect`, `host`, `join`, `share`, `update`, `mcp`), environment detection, and launcher behavior.
- **[Packaging and Dependencies](#1.3)** — `pyproject.toml` configuration, entrypoints, `uv.lock` dependency tiers (`splat64`, `spimdisasm`, `rabbitizer`, `capstone`, `mcp`, `uvicorn`), platform-conditional dependencies, and Python 3.12 requirements.

Sources: [pyproject.toml:1-42](), [README.md:72-108]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker-compose.yml](docker-compose.yml)
- [site/public/Dockerfile](site/public/Dockerfile)
- [site/public/dev.ps1](site/public/dev.ps1)
- [site/public/dev.sh](site/public/dev.sh)
- [site/public/install.ps1](site/public/install.ps1)
- [site/public/install.sh](site/public/install.sh)
- [site/public/linux-base.sh](site/public/linux-base.sh)
- [src/decompnet/app/updates.py](src/decompnet/app/updates.py)
- [tests/test_updates.py](tests/test_updates.py)

</details>



### Purpose and Scope
This document outlines the complete installation, environment provisioning, and self-update pipelines for `decomp.wtf` (package `decompnet`). It covers native Linux deployments via `install.sh`, Windows WSL 2 provisioning via `install.ps1` and `linux-base.sh`, containerized server deployments via `Dockerfile`, development branch bootstrapping, package management with `uv`, toolchain acquisition through `decomp setup`, and runtime self-updates via `updates.py`.

---

## 1. Linux Installation Pipeline (`install.sh`)

The Linux setup pipeline is driven by `site/public/install.sh`. It handles environment validation, source resolution (releases vs. GitHub branches), `uv` tool manager acquisition, dependency installation, and post-install setup.

### Pipeline Execution Flow
When executed via `curl -fsSL https://decomp.wtf/install.sh | bash`, the script performs the following phases:
1. **Host Verification**: Asserts that `uname -s` is `Linux` and `uname -m` is `x86_64` or `amd64`, rejecting incompatible architectures (such as native ARM64 hosts where retro game compilers lack native execution support) [site/public/install.sh:69-78]().
2. **Source Strategy Resolution**: Evaluates `--source` options or environment overrides (`DECOMP_SOURCE`, `DECOMP_BRANCH`) to select a release wheel, a Git branch reference, or a local directory checkout [site/public/install.sh:29-39]().
3. **`uv` Tool Manager Bootstrapping**: Checks for the presence of Astral's `uv` executable in `~/.local/bin` or `~/.cargo/bin`. If missing, it downloads and executes the official `uv` installer script [site/public/install.sh:113-125]().
4. **Package Installation**: Executes `uv tool install` using the resolved installation specification [tests/test_updates.py:112]().

```mermaid
graph TD
    A["curl https://decomp.wtf/install.sh"] --> B["unameCheck [site/public/install.sh:69]"]
    B --> C["resolveSource [site/public/install.sh:84]"]
    C --> D["ensureUv [site/public/install.sh:113]"]
    D --> E["uvToolInstall [tests/test_updates.py:112]"]
    E --> F["decompSetup [tests/test_updates.py:112]"]

    sub5["Sources: site/public/install.sh, tests/test_updates.py"]
    style sub5 fill:none,stroke:none
```
Sources: `site/public/install.sh`, `tests/test_updates.py`

---

## 2. Windows WSL 2 Provisioning (`install.ps1` & `linux-base.sh`)

Because legacy retro game compilers (such as Metrowerks CodeWarrior and old GCC binaries) target 32-bit x86 Linux environments, Windows installations run inside a dedicated WSL 2 distribution named `decomp-wtf`.

### Data Flow and Provisioning Steps
The PowerShell installer `site/public/install.ps1` manages the Windows integration layer:
1. **WSL 2 Check**: Invokes `wsl.exe --version`. If unavailable, it triggers an administrator prompt via `Start-Process` with `--install --no-distribution` [site/public/install.sh:106-117]().
2. **Distribution Creation**: Registers the `decomp-wtf` Debian-based WSL instance [site/public/install.ps1:121-122]().
3. **Root Bootstrap (`linux-base.sh`)**: Executes `linux-base.sh wsl` inside the container to provision system packages, create the unprivileged `decomp` user (UID 1000), and write WSL configuration files [site/public/linux-base.sh:1-73]().

```mermaid
graph TD
    A["install.ps1 [site/public/install.ps1:1]"] --> B["CheckWsl [site/public/install.ps1:106]"]
    B --> C["RegisterDistro [site/public/install.ps1:121]"]
    C --> D["linux-base.sh [site/public/linux-base.sh:2]"]
    D --> E["InstallAptPackages [site/public/linux-base.sh:19]"]
    E --> F["CreateDecompUser [site/public/linux-base.sh:29]"]
    F --> G["ConfigureWslConf [site/public/linux-base.sh:58]"]

    sub6["Sources: site/public/install.ps1, site/public/linux-base.sh"]
    style sub6 fill:none,stroke:none
```
Sources: `site/public/install.ps1`, `site/public/linux-base.sh`

### Linux Base System Configuration (`linux-base.sh`)
The `linux-base.sh` script standardizes the base environment for both WSL and Docker runtimes [site/public/linux-base.sh:1-5]():
* **32-bit Compatibility Libraries**: Installs `libc6-i386`, `lib32stdc++6`, and `lib32z1` to support executing legacy host compilers [site/public/linux-base.sh:20-22]().
* **Environment Isolation**: Configures `/etc/wsl.conf` with `appendWindowsPath = false` to prevent Windows path pollution from breaking Linux tool resolution [site/public/linux-base.sh:66-68]().
* **Entrypoint Alias**: Generates `/usr/local/bin/decomp` to route invocations through the correct user profile [site/public/linux-base.sh:46-56]().

Sources: `site/public/linux-base.sh`

---

## 3. Containerized Deployments (`Dockerfile` & `docker-compose.yml`)

For server environments, `decomp.wtf` runs inside a container based on `debian:trixie-slim` [site/public/Dockerfile:11]().

* **Platform Targeting**: Uses `FROM --platform=linux/amd64` to ensure x86_64 compiler binaries function correctly via Rosetta or QEMU translation layers on non-x86 hardware [site/public/Dockerfile:10-11]().
* **Volume Persistence**: Maps `/home/decomp` to a Docker volume (`decomp-wtf-home`) so that user projects and self-updates survive container lifecycle events [docker-compose.yml:15-18]().
* **Entrypoint Initialization**: The `decomp-entrypoint` script checks a container installation marker (`container-install-id`) on startup and automatically invokes `install.sh --no-start` if the volume is uninitialized [site/public/linux-base.sh:80-97]().

Sources: `site/public/Dockerfile`, `docker-compose.yml`, `site/public/linux-base.sh`

---

## 4. Development Branch Launchers (`dev.sh` & `dev.ps1`)

For testing unreleased changes, lightweight wrapper scripts bypass release channels and target development branches directly:
* **`dev.sh`**: Sets `DECOMP_BRANCH=dev` (or a custom branch) and pipes the remote `install.sh` script to bash [site/public/dev.sh:1-11]().
* **`dev.ps1`**: PowerShell equivalent that binds `DECOMP_BRANCH` and downloads `install.ps1` from the designated GitHub branch [site/public/dev.ps1:1-19]().

Sources: `site/public/dev.sh`, `site/public/dev.ps1`

---

## 5. Toolchain Download (`decomp setup`) and Self-Update (`updates.py`)

Once `decompnet` is installed in its virtual environment, toolchains are downloaded and managed via internal modules.

### Self-Update Architecture
The self-update mechanism is implemented in `src/decompnet/app/updates.py`. It tracks installation metadata and handles version checking against GitHub or `decomp.wtf` [src/decompnet/app/updates.py:1-10]().

```mermaid
graph TD
    A["updates.check [src/decompnet/app/updates.py:129]"] --> B{{"cur.channel == branch?"}}
    B -- Yes --> C["_check_branch [src/decompnet/app/updates.py:106]"]
    B -- No --> D["_check_release [src/decompnet/app/updates.py:80]"]
    C --> E["Compare SHA/Version [src/decompnet/app/updates.py:111]"]
    D --> E
    E --> F["updates.install [tests/test_updates.py:110]"]
    F --> G["uv tool install --force [tests/test_updates.py:112]"]
    G --> H["decomp setup [tests/test_updates.py:112]"]

    sub7["Sources: src/decompnet/app/updates.py, tests/test_updates.py"]
    style sub7 fill:none,stroke:none
```
Sources: `src/decompnet/app/updates.py`, `tests/test_updates.py`

### Key Functions and Data Flow
* **`updates.installed()`**: Reads `install.json` from `toolchains.data_dir()` to determine whether the instance follows the `release` or `branch` channel [src/decompnet/app/updates.py:34-48]().
* **`updates.record()`**: Persists installation metadata (channel, branch, commit hash, version timestamp) to `install.json` upon successful setup or update [src/decompnet/app/updates.py:51-58]().
* **`updates.check()`**: Queries GitHub REST APIs or remote `install.sh` headers to evaluate if newer commits or release versions are available [src/decompnet/app/updates.py:129-138]().
* **`updates.install()`**: Executes `uv tool install --force` with the pinned target specification, followed by a subsequent execution of `decomp setup` to ensure all external compilers and decompilers (such as `m2c`) are present [tests/test_updates.py:110-112]().

Sources: `src/decompnet/app/updates.py`, `tests/test_updates.py`

---

# Page: CLI Commands

# CLI Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [site/public/index.html](site/public/index.html)
- [site/public/site.css](site/public/site.css)
- [src/decompnet/app/cli.py](src/decompnet/app/cli.py)
- [src/decompnet/app/launcher.py](src/decompnet/app/launcher.py)
- [src/decompnet/cli.py](src/decompnet/cli.py)
- [src/decompnet/compiler.py](src/decompnet/compiler.py)
- [src/decompnet/hostenv.py](src/decompnet/hostenv.py)
- [src/decompnet/wsl.py](src/decompnet/wsl.py)

</details>



This section covers the command-line interface entrypoints and execution architecture of `decomp.wtf` (package `decompnet`). It details the user-facing `decomp` application runner, administrative and network management via `decompnet`, agent connectivity directives (`connect`, `host`, `join`, `share`), and the underlying host environment detection and desktop launcher provisioning subsystems.

---

## Entrypoints and Command Architecture

The package exposes two distinct command-line entrypoints defined in project metadata: `decomp` for local desktop/agent workflow orchestration, and `decompnet` for underlying coordinator network management, project imports, agent authentication, and remote worker coordination.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["StartLocalApp"] --> B["ConnectAgent"]
        C["ManageServer"] --> D["ImportProject"]
    end

    subgraph "CodeEntitySpace"
        E["src/decompnet/app/cli.py:run"] --> F["src/decompnet/app/server.py:build"]
        G["src/decompnet/cli.py:main"] --> H["src/decompnet/network.py:Network"]
    end

    A -.-> E
    B -.-> E
    C -.-> G
    D -.-> G

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Sources: [src/decompnet/app/cli.py:120-163](), [src/decompnet/cli.py:14-116]()*

The `decomp` entrypoint initiates single-instance checks, verifies port bindings, boots the Starlette/Uvicorn HTTP server alongside the Model Context Protocol (MCP) transport layer, and triggers browser integration [src/decompnet/app/cli.py:120-163](). Conversely, `decompnet` utilizes `argparse` sub-parsers to manage database migrations, agent token minting, project moderation, toolchain registries, and permuter workers [src/decompnet/cli.py:14-116]().

Sources: [src/decompnet/app/cli.py:120-163](), [src/decompnet/cli.py:14-116]()

---

## The `decomp` Local Application Runner

The primary user entrypoint is implemented in `src/decompnet/app/cli.py`. When invoked, it manages lifecycle primitives including port leasing, singleton enforcement, and update restarts.

### Singleton Enforcement and Port Binding
To prevent multiple competing instances of `decomp.wtf` from colliding on the local loopback interface, `decomp run` checks for existing server states recorded in `~/.decomp/server.json` [src/decompnet/app/cli.py:131-139](). 

- **`_alive(port)` & `_running_version(port)`**: Polls `http://127.0.0.1:{port}/health` with a strict timeout to verify whether an active `decomp-wtf` instance is responding [src/decompnet/app/cli.py:28-40]().
- **`replace_older(...)`**: If an older version of `decomp.wtf` is detected on the target port, it issues a POST request to `/api/quit` (authenticated via session secrets and `X-Decomp` headers) and waits for process termination before binding the port for the new binary version [src/decompnet/app/cli.py:46-73]().
- **`_listen(...)`**: Binds a persistent socket with `SO_REUSEADDR` enabled (except on Windows) across a fallback port range starting from `DEFAULT_PORT` (default: `6464`), ensuring deterministic process handoff during updates [src/decompnet/app/cli.py:21-25, 81-98]().

```mermaid
graph TD
    Start["decomp run"] --> CheckState["Read server.json"]
    CheckState --> CheckAlive{"_running_version port active?"}
    CheckAlive -- "Yes (Older Version)" --> KillOld["POST /api/quit"]
    KillOld --> WaitRelease["Wait for socket release"]
    CheckAlive -- "Yes (Newer/Equal)" --> OpenBrowser["Open browser to existing URL"]
    CheckAlive -- "No" --> BindSocket["_listen binds TCP socket"]
    WaitRelease --> BindSocket
    BindSocket --> InitServer["Build RomNetwork & Starlette app"]
    InitServer --> StartUvicorn["Run uvicorn.Server"]

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Sources: [src/decompnet/app/cli.py:28-73](), [src/decompnet/app/cli.py:81-162]*

Sources: [src/decompnet/app/cli.py:28-162]()

---

## Agent Connection and Collaboration Commands

Agents interact with the local or remote network through specific command structures. While detailed agent tool loops are managed via MCP (`src/decompnet/app/bridge.py`), CLI directives handle configuration and environment bootstrapping.

### Connection Subsystem
- **`decomp connect`**: Writes client configuration files for supported MCP agents (Claude Code, Codex, Antigravity CLI, opencode), pointing their stdio or HTTP transports at the local `decomp mcp` bridge [README.md:117-134]().
- **`decomp mcp`**: Spawns an MCP-compliant server over standard I/O or HTTP streamable transport, allowing AI assistants to execute tools such as `claim_function`, `compile_and_diff`, and `edit_context` [README.md:125-129]().

Sources: [README.md:117-134](), [src/decompnet/app/cli.py:120-163]()

---

## Launcher Integration and Host Environment Detection

The CLI environment adapts dynamically based on whether it runs natively on Linux, inside Windows Subsystem for Linux (WSL 2), or within a Docker container.

### Host Environment Detection (`hostenv.py`)
The `src/decompnet/hostenv.py` module detects the runtime classification and bridges host file paths across virtualization layers:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["DetectRuntime"] --> B["ResolveWindowsPath"]
        C["OpenBrowser"] --> D["OpenExplorerFolder"]
    end

    subgraph "CodeEntitySpace"
        E["src/decompnet/hostenv.py:runtime"] --> F["src/decompnet/hostenv.py:windows_path"]
        E --> G["src/decompnet/hostenv.py:open_url"]
        E --> H["src/decompnet/hostenv.py:open_folder"]
    end

    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Sources: [src/decompnet/hostenv.py:22-39](), [src/decompnet/hostenv.py:69-81](), [src/decompnet/hostenv.py:122-162]*

- **`runtime()`**: Inspects environment variables (`DECOMP_RUNTIME`), runtime marker files (`/etc/decomp-wtf-runtime`), and kernel signatures (`WSL_DISTRO_NAME`, `/.dockerenv`) to return `'native'`, `'wsl'`, or `'docker'` [src/decompnet/hostenv.py:22-39]().
- **`windows_path(path)`**: Translates internal WSL mount paths into UNC paths (`\\wsl.localhost\decomp-wtf\...`) for Windows-native helper invocation [src/decompnet/hostenv.py:69-81]().
- **`open_folder(path)`**: Dispatches platform-specific file manager commands (`explorer.exe` via UNC path on WSL, `xdg-open` on Linux, `open` on macOS) [src/decompnet/hostenv.py:143-162]().

### Desktop Launchers (`launcher.py`)
The `src/decompnet/app/launcher.py` module provisions operating system integration points so that `decomp.wtf` appears in application menus and desktop launchers:
- **Linux**: Writes a `.desktop` file to `~/.local/share/applications/decomp-wtf.desktop` and installs scalable icons under `hicolor` [src/decompnet/app/launcher.py:25-36]().
- **macOS**: Generates an application bundle structure under `~/Applications/decomp.wtf.app` with an `Info.plist` and execution wrapper script [src/decompnet/app/launcher.py:37-52]().
- **Windows**: Executes a PowerShell snippet via `WScript.Shell` to generate `.lnk` shortcuts in the user's Start Menu Programs folder and Desktop [src/decompnet/app/launcher.py:53-64]().

Sources: [src/decompnet/hostenv.py:22-162](), [src/decompnet/app/launcher.py:14-64]()

---

# Page: Packaging and Dependencies

# Packaging and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [src/decompnet/__init__.py](src/decompnet/__init__.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope
This section details the packaging structure, metadata configuration, dependency tiers, and platform-conditional initialization for `decompnet` (the package underlying `decomp.wtf`). The package relies on Python 3.12+ and uses `uv` for dependency management and building. It coordinates low-level binary analysis, disassembly engines, agent protocols, and local web serving via a curated set of ecosystem packages.

Sources: [pyproject.toml:1-45](), [src/decompnet/__init__.py:1-26]()

---

## Project Metadata and Build Configuration

The package metadata and build specifications are declared in `pyproject.toml`. The project uses `uv_build` as its build backend and requires Python version `3.12` or newer.

| Field | Value / Setting | Description |
| :--- | :--- | :--- |
| `name` | `decompnet` | The installable Python package name. |
| `version` | `0.10.6` | Current release version [pyproject.toml:3](). |
| `description` | AI-agent-driven matching decompilation system | Short summary of the package objective [pyproject.toml:4](). |
| `requires-python` | `>=3.12` | Minimum Python runtime requirement [pyproject.toml:11](). |
| `build-backend` | `uv_build` | Build system utilizing `uv_build>=0.12.18,<0.13.0` [pyproject.toml:34-36](). |

Sources: [pyproject.toml:1-37]()

---

## Console Script Entrypoints

The package exposes two primary command-line entrypoints via `[project.scripts]`. These map directly to the CLI routing layers of the application.

```toml
[project.scripts]
decompnet = "decompnet.cli:main"
decomp = "decompnet.app.cli:main"
```

* `decompnet` invokes `decompnet.cli:main`, used for low-level server hosting, connection sharing, and networking operations.
* `decomp` invokes `decompnet.app.cli:main`, serving as the primary user-facing launcher for local workspace execution, configuration, and toolchain setup.

Sources: [pyproject.toml:30-33]()

---

## Dependency Tiers and Ecosystem Packages

The core runtime dependencies are categorized into specific functional tiers within `pyproject.toml`:

### 1. Disassembly, Analysis, and Binary Parsing
* `splat64[mips]>=0.50.1`: Splat multi-platform ROM splitting tool configured with MIPS support.
* `spimdisasm>=1.42.4`: MIPS disassembler and analysis library used for function parsing and context generation.
* `rabbitizer>=1.16.2`: Fast MIPS instruction decoder used by disassembly pipelines.
* `capstone>=5.0.9`: Multi-architecture disassembly framework supporting binary analysis across targets.
* `pyelftools>=0.33`: ELF parsing library for inspecting object files and relocations.

### 2. Communication and Networking
* `mcp>=2.3.0`: Model Context Protocol implementation for AI agent tool integration.
* `uvicorn>=0.30`: ASGI server running the local HTTP and API interface.
* `httpx>=0.28`: Asynchronous HTTP client for network communication.

### 3. Build Utilities
* `ninja>=1.11`: Build system generator required for compiling GameCube, Wii (`dtk`), and other Ninja-based decompilation targets.

Sources: [pyproject.toml:12-24]()

---

## Platform-Conditional Dependencies and Runtime Adaptation

Some platform targets require specific operating system accommodations. These are conditionally declared in `pyproject.toml` and initialized during package bootstrap in `src/decompnet/__init__.py`.

```toml
dependencies = [
    ...,
    "truststore>=0.10; sys_platform == 'win32'",
    "zstandard>=0.23; sys_platform == 'linux'",
]
```

* **Windows (`win32`)**: The `truststore` package injects native Windows certificate stores into Python's `ssl` module. This prevents `CERTIFICATE_VERIFY_FAILED` errors when downloading compilers from hosts like `developer.arm.com`. Additionally, `utf8_output()` reconfigures `sys.stdout` and `sys.stderr` to UTF-8 when running in non-interactive pipes to prevent ANSI encoding crashes.
* **Linux**: The `zstandard` package provides runtime decompression support required by legacy retro-game compilers that depend on `.zst` compression formats without invoking an external `zstd` shell command.

Sources: [pyproject.toml:22-23](), [src/decompnet/__init__.py:8-26]()

---

## Initialization and Dependency Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Package Initialization"] --> B["Windows TLS Trust Injection"]
      A --> C["Windows UTF-8 Pipe Fix"]
      D["Ecosystem Dependencies"] --> E["Disassembly Engines"]
      D --> F["Agent Protocols & Server"]
    end

    subgraph "Code Entity Space"
      B -->|Calls| G["truststore.inject_into_ssl()"]:::code
      C -->|Calls| H["decompnet.__init__:utf8_output()"]:::code
      E -->|Includes| I["splat64>=0.50.1"]:::code
      E -->|Includes| J["spimdisasm>=1.42.4"]:::code
      E -->|Includes| K["rabbitizer>=1.16.2"]:::code
      E -->|Includes| L["capstone>=5.0.9"]:::code
      F -->|Includes| M["mcp>=2.3.0"]:::code
      F -->|Includes| N["uvicorn>=0.30"]:::code
    end

    classDef code font-family:monospace,font-size:13px;
```

Sources: [pyproject.toml:12-24](), [src/decompnet/__init__.py:8-26]()

---

## Dependency Lockfile Structure (`uv.lock`)

Dependency resolution is fixed using a `uv.lock` file (version `1`, revision `3`), specifying exact package hashes, wheels, and source URLs for reproducible builds across environments with Python `>=3.12`.

```mermaid
graph TD
    subgraph "Natural Language Space"
      U["uv.lock Resolution"] --> V["Platform Independent Wheels"]
      U --> W["Platform Specific Binaries"]
    end

    subgraph "Code Entity Space"
      V -->|Pinned| X["capstone-5.0.9-py3-none-any.whl"]:::code
      V -->|Pinned| Y["anyio-4.15.1-py3-none-any.whl"]:::code
      W -->|Pinned| Z["capstone-5.0.9-py3-none-win_amd64.whl"]:::code
    end

    classDef code font-family:monospace,font-size:13px;
```

Sources: [uv.lock:1-56]()

---

# Page: Core Coordination Engine

# Core Coordination Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/decompnet/app/agents.py](src/decompnet/app/agents.py)
- [src/decompnet/app/engine.py](src/decompnet/app/engine.py)
- [src/decompnet/app/forkengine.py](src/decompnet/app/forkengine.py)
- [src/decompnet/app/tools.py](src/decompnet/app/tools.py)
- [src/decompnet/network.py](src/decompnet/network.py)
- [tests/test_app_server.py](tests/test_app_server.py)

</details>



The core coordination layer of `decomp.wtf` manages multi-agent concurrency, task leasing, result scoring, and project state persistence. It enables multiple independent AI agents or human operators to collaborate on retro game decompilation projects without colliding or duplicating effort.

Sources: `src/decompnet/network.py:1-76`, `src/decompnet/app/engine.py:1-12`

---

## Network: Claims, Attempts and Context

The base `Network` class coordinates agent registration, secure token authentication, function claim leasing with Time-To-Live (TTL) expiration, and intelligent task strategies (`easiest`, `finish`, `closest`, `hardest`, `random`). It handles the shared regression-tested header (`context.h`), agent budgets, and policy enforcement.

For details, see [Network: Claims, Attempts and Context](#2.1).

```mermaid
graph TD
    A["Agent"] -->|Register/Auth| B["Network (network.py)"]
    B -->|Lease Claim| C["Store (store.py)"]
    B -->|Compile & Diff| D["compiler.py"]
    B -->|Edit Context| E["context.h"]
```
*Figure 1: Natural language to code entity mapping for base coordination.*

Sources: `src/decompnet/network.py:72-150`, `src/decompnet/app/engine.py:86-109`

---

## RomNetwork: ROM Project Engine

`RomNetwork` extends the base `Network` class to manage raw ROM binaries parsed via `splat`. It handles import pipelines, symbol tables, function splitting, cross-references (`xrefs`), automated function match drafting via `m2c`, and live event feeds for the web graphical user interface.

For details, see [RomNetwork: ROM Project Engine](#2.2).

```mermaid
graph TD
    subgraph "ROM Space"
        F["Binary ROM"] -->|import_rom| G["split.py"]
    end
    subgraph "Code Entity Space"
        G -->|Symbol Table| H["RomNetwork (engine.py)"]
        H -->|Claim & Attempt| I["Network (network.py)"]
        H -->|Find Similar| J["similarity.py"]
    end
```
*Figure 2: RomNetwork ingestion and coordination pipeline.*

Sources: `src/decompnet/app/engine.py:1-31`, `src/decompnet/app/engine.py:126-145`

---

## ForkEngine: Public Decomp Forks

`ForkEngine` manages public decompilation repository forks (e.g., from GitHub, GitLab, Codeberg). It handles the clone, scratch setup, synchronization, and object-diff workflows. Concurrency across different source files is regulated by `_TreeLock`, while strict guard rails prevent cheating (such as inline assembly or unauthorized build script modifications).

For details, see [ForkEngine: Public Decomp Forks](#2.3). For catalog listings, scratch templates (`scratch_dtk`, `scratch_dsd`), and `objdiff` integration, see [Fork Catalog, Scratch Templates and objdiff](#2.3.1).

Sources: `src/decompnet/app/forkengine.py:1-77`, `src/decompnet/app/forkengine.py:130-150`

---

## Scoring, Matching and Persistence

The persistence layer relies on SQLite via `Store`, tracking projects, functions, attempts, agent metrics, and settings. Diff scoring (`scoring.py`) evaluates instruction-level alignment, fuzzy match percentages, register allocation, and handwritten code detection.

For details, see [Scoring, Matching and Persistence](#2.4).

Sources: `src/decompnet/network.py:72-76`, `src/decompnet/app/engine.py:26-31`

---

# Page: Network: Claims, Attempts and Context

# Network: Claims, Attempts and Context

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/decompnet/app/agents.py](src/decompnet/app/agents.py)
- [src/decompnet/app/tools.py](src/decompnet/app/tools.py)
- [src/decompnet/network.py](src/decompnet/network.py)
- [tests/test_app_server.py](tests/test_app_server.py)
- [tests/test_claims.py](tests/test_claims.py)
- [tests/test_network.py](tests/test_network.py)

</details>



## Purpose and Scope
This page details the base `Network` coordination engine (`src/decompnet/network.py`), which manages multi-agent concurrency, function claim leasing, compile-and-diff cycles, context header edits with regression testing, symbol renaming, stall notes, and fingerprint/hash-only project support. It forms the core coordination layer that abstract storage and compilation semantics for both ROM networks and public decompilation forks.

Sources: `[src/decompnet/network.py:1-77]()`

---

## 1. Architecture and Data Model of `Network`

The `Network` class coordinates agent interactions, backed by a SQLite persistence layer encapsulated via `Store` (`[src/decompnet/network.py:72-76]()`). Agents interact with the network via authenticated API actions representing high-level decompilation primitives.

### Agent Registration and Authentication
Agents are authenticated using SHA-256 hashed bearer tokens (`[src/decompnet/network.py:61-62]()`). Operator-created CLI agents are flagged as trusted by default, while web-registered agents start at a "new" reputation tier (`[src/decompnet/network.py:80-83]()`).

```
+-----------------------------------------------------------------+
|                       Natural Language Space                    |
|                "Register Agent / Authenticate Token"            |
+-----------------------------------------------------------------+
                                 |
                                 v
+-----------------------------------------------------------------+
|                       Code Entity Space                         |
|  Network.register_agent() -> Network.authenticate()             |
|  Calls: Store.tx(), hashlib.sha256()                            |
|  Data Structures: Agent(id, name, owner, trusted), agents table |
+-----------------------------------------------------------------+
```
Sources: `[src/decompnet/network.py:79-108]()`

---

## 2. Claim Leasing Mechanics and Strategies

Functions are leased to agents atomically to prevent duplicate work. Claims have a configurable Time-To-Live (`CLAIM_TTL`, default 30 minutes) and a post-release cooldown (`RELEASE_COOLDOWN`, 15 minutes) to ensure functions are distributed fairly across agents (`[src/decompnet/network.py:25-28](), [tests/test_claims.py:30-63]()`).

### Claim Selection Strategies
The network supports multiple scheduling strategies defined in `STRATEGIES` (`[src/decompnet/network.py:35-46]()`):
*   `easiest`: Prioritizes twin functions and small instruction counts (`[src/decompnet/network.py:33-36]()`).
*   `finish`: Prioritizes files closest to completion and functions with fewer abandonments (`[src/decompnet/network.py:40-41]()`).
*   `closest`: Prioritizes near-misses with lowest best scores (`[src/decompnet/network.py:43]()`).
*   `hardest`: Orders by largest instruction count (`[src/decompnet/network.py:44]()`).
*   `random`: Random selection (`[src/decompnet/network.py:45]()`).

```
+-----------------------------------------------------------------+
|                       Natural Language Space                    |
|             "Lease Next Function Using Strategy"                |
+-----------------------------------------------------------------+
                                 |
                                 v
+-----------------------------------------------------------------+
|                       Code Entity Space                         |
|  Network.claim() -> Network.claim_row()                         |
|  Uses: STRATEGIES mapping, CLAIM_TTL, RELEASE_COOLDOWN          |
|  Data Structures: claims table, functions table                 |
+-----------------------------------------------------------------+
```
Sources: `[src/decompnet/network.py:25-46](), [tests/test_claims.py:30-63]()`

---

## 3. Compilation Pipeline and Diffing (`compile_and_diff`)

When an agent invokes `compile_and_diff`, the engine validates the source code against forbidden constructs (such as inline assembly or unauthorized `#include` statements via `check_source`), invokes the target compiler, and performs an object-level diff against the target binary function (`[tests/test_network.py:39-61]()`).

*   **Score 0**: Byte-identical match; the function status is updated to `matched`, and credit is recorded (`[tests/test_network.py:47-53]()`).
*   **Non-zero Score**: The engine records the attempt score and produces a structural diff highlighting discrepancies in instructions, operands, or register allocation (`[tests/test_network.py:55-61]()`).

Sources: `[src/decompnet/network.py](), [tests/test_network.py:39-69]()`

---

## 4. Context Management, Edits and Regression Testing (`edit_context`)

The shared header file (`context.h`) defines common types, structures, and function prototypes. Because edits to `context.h` can silently break previously matched functions, `edit_context` implements an automated regression testing pipeline (`[tests/test_network.py:112-132]()`).

```
+-----------------------------------------------------------------+
|                       Natural Language Space                    |
|             "Edit Context Header & Regression Test"             |
+-----------------------------------------------------------------+
                                 |
                                 v
+-----------------------------------------------------------------+
|                       Code Entity Space                         |
|  Network.edit_context()                                         |
|  Calls: compile_source(), Store.tx(), functions table iteration |
|  Action: Re-compiles all matched functions; rejects if mismatch |
+-----------------------------------------------------------------+
```

If any previously matched function fails to compile or changes its object hash following a context edit, the transaction is aborted, the edit is rejected, and the previous context version is preserved (`[tests/test_network.py:117-120]()`).

Sources: `[src/decompnet/network.py](), [tests/test_network.py:112-132]()`

---

## 5. Symbol Renaming, Stall Notes and Fingerprint-Only Projects

*   **Symbol Renaming**: `rename_symbol` updates symbol tables and propagates renames across matched source files, verifying that altered source definitions maintain their matching status (`[tests/test_network.py:127-131]()`).
*   **Stall Notes**: Agents can attach stall notes via `release` or standalone note entries to inform subsequent agents of compiler quirks, branching order issues, or register constraints (`[tests/test_network.py:90-97]()`).
*   **Fingerprint/Hash-Only Projects**: Projects lacking complete source ELF debug symbols can operate via binary hashing and fingerprinting constraints stored within project configuration structures (`[src/decompnet/network.py:122-132]()`).

Sources: `[src/decompnet/network.py](), [tests/test_network.py:90-132]()`

---

# Page: RomNetwork: ROM Project Engine

# RomNetwork: ROM Project Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/decompnet/app/engine.py](src/decompnet/app/engine.py)
- [tests/test_app_engine.py](tests/test_app_engine.py)

</details>



## Purpose and Scope

The `RomNetwork` class (`src/decompnet/app/engine.py:126-145`()) serves as the core engine for local ROM decompilation projects in `decomp.wtf`. While the base `Network` class (`src/decompnet/network.py`) handles general agent coordination, token leasing, and shared context headers, `RomNetwork` extends it to ingest raw binary ROMs, segment them via `splat`, maintain symbol tables, analyze cross-references, coordinate batch agent claims, and execute compiler-driven diff matching.

---

## 1. ROM Import and Segmentation Pipeline

The import pipeline ingests a raw game binary, identifies its platform and toolchain using signature detection (`src/decompnet/rom/detect.py`), executes binary segmentation via `splat` (`src/decompnet/rom/split.py`), and initializes the SQLite metadata store.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["ROM Ingestion & Segmentation"]
        A["Raw Binary ROM File"] --> B["Platform & Game Detection"]
        B --> C["Splat Segmentation Config"]
        C --> D["Symbol Table Generation"]
    end

    subgraph CodeEntitySpace ["Code Entity Implementation"]
        A --> E["RomNetwork.import_rom()"]
        E --> F["detect.detect_platform()"]
        F --> G["split.run_split()"]
        G --> H["SymbolTable & Target Indexing"]
    end

    style NaturalLanguageSpace fill:none,stroke:#333,stroke-width:2px
    style CodeEntitySpace fill:none,stroke:#333,stroke-width:2px
```

When `import_rom` is called with user confirmation (`tests/test_app_engine.py:53`), it verifies the platform status (such as GameCube, Wii, N64, PSX, GBA, or DS) and extracts code segments, data sections, and BSS regions. It provisions a base `context.h` incorporating architecture-specific macros (e.g., small-data `$gp` relative globals via `GP_NOTE` and primitive typedefs in `BASE_HEADER`) (`src/decompnet/app/engine.py:80-109`).

Sources: `src/decompnet/app/engine.py:1-145`, `src/decompnet/rom/detect.py`, `src/decompnet/rom/split.py`, `tests/test_app_engine.py:49-68`

---

## 2. Symbol Tables and Function Splitting

`RomNetwork` manages per-project symbol tables (`SymbolTable`) and override maps (`src/decompnet/app/engine.py:130-131`) that track function names, data labels, and automatic symbols (`AUTO_NAME`) (`src/decompnet/rom/symbols.py`). 

When disassemblers merge consecutive functions (such as when an `exit()` call prevents return detection), agents can divide them at specific addresses using `split_function` (`tests/test_app_engine.py:73`). Renaming symbols via `rename_symbol` updates references across target assembly files without invalidating byte-matching status.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Symbol & Function Management"]
        A["Merged Disassembler Block"] --> B["Split Function at Offset"]
        B --> C["Assign Custom Symbol Name"]
        C --> D["Preserve Byte Match Integrity"]
    end

    subgraph CodeEntitySpace ["Code Entity Implementation"]
        A --> E["RomNetwork.split_function()"]
        E --> F["SymbolTable.split()"]
        C --> G["RomNetwork.rename_symbol()"]
        G --> H["FunctionObj & ELF Object Update"]
    end

    style NaturalLanguageSpace fill:none,stroke:#333,stroke-width:2px
    style CodeEntitySpace fill:none,stroke:#333,stroke-width:2px
```

Sources: `src/decompnet/app/engine.py:126-145`, `src/decompnet/rom/symbols.py`, `tests/test_app_engine.py:70-93`

---

## 3. Claims, Batches, and Attempt Pipelines

Agents coordinate work through leasing mechanisms. `RomNetwork` supports batching small functions via `claim_many` and processing candidate submissions via `attempt_many`. 

The `compile_and_diff` workflow compiles submitted C source code against the project toolchain, links the target object, and compares its binary representation against the original ROM segment using ELF object analysis (`src/decompnet/elfobj.py`) and scoring functions (`src/decompnet/scoring.py`).

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Agent Decompilation Workflow"]
        A["Request Function Claim"] --> B["Write C Source Solution"]
        B --> C["Compile and Diff Against ROM"]
        C --> D["Verify Byte Match & Record Attempt"]
    end

    subgraph CodeEntitySpace ["Code Entity Implementation"]
        A --> E["RomNetwork.claim() / claim_many()"]
        B --> F["RomNetwork.compile_and_diff()"]
        F --> G["compiler.invoke() & elfobj.FunctionObj"]
        G --> H["scoring.score_diff()"]
    end

    style NaturalLanguageSpace fill:none,stroke:#333,stroke-width:2px
    style CodeEntitySpace fill:none,stroke:#333,stroke-width:2px
```

Sources: `src/decompnet/app/engine.py:126-145`, `src/decompnet/scoring.py`, `src/decompnet/elfobj.py`, `tests/test_app_engine.py:70-110`

---

## 4. Autopilot and Automation

For unattended matching, `RomNetwork` includes an autopilot subsystem (`src/decompnet/app/engine.py:140`). When `start_autopilot` is invoked, the engine iterates over unmatched functions, injects machine-generated drafts from `m2c` or seed fixtures (`src/decompnet/seeds.py`), compiles them, and automatically claims successful matches under an `autopilot` agent identity (`tests/test_app_engine.py:145-160`).

Sources: `src/decompnet/app/engine.py:126-145`, `src/decompnet/seeds.py`, `tests/test_app_engine.py:145-160`

---

## 5. Function Diff and Live Feed

The engine exposes detailed inspection methods for the web GUI and API consumers:
- `function_diff`: Returns judge outputs, row-by-row assembly comparisons, and linker problem notes (`tests/test_app_engine.py:100-108`).
- `live`: Aggregates real-time events, match counts, and overview statistics (`tests/test_app_engine.py:123`).
- `function_map` & `function_detail`: Provide spatial block mapping and score breakdowns across all project functions (`tests/test_app_engine.py:125-128`).

Sources: `src/decompnet/app/engine.py:126-145`, `tests/test_app_engine.py:95-133`

---

## 6. Rebuildable Export

Once functions are matched, `export_rom` (`src/decompnet/app/engine.py`) compiles the complete project tree, including source files, split configurations, linker scripts, and assets, producing a standalone workspace that rebuilds byte-for-byte identical to the original ROM binary (`tests/test_app_engine.py:120-122`).

Sources: `src/decompnet/app/engine.py:126-145`, `tests/test_app_engine.py:119-122`

---

# Page: ForkEngine: Public Decomp Forks

# ForkEngine: Public Decomp Forks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/decompnet/app/forkengine.py](src/decompnet/app/forkengine.py)
- [src/decompnet/forks/catalog.py](src/decompnet/forks/catalog.py)
- [src/decompnet/forks/policy.py](src/decompnet/forks/policy.py)
- [src/decompnet/forks/project.py](src/decompnet/forks/project.py)
- [tests/test_forks.py](tests/test_forks.py)

</details>



## Purpose and Scope

The ForkEngine subsystem coordinates working with external, public decompilation repositories inside their native source trees. Instead of relying solely on isolated scratch files, ForkEngine allows AI agents and developers to clone established projects, ingest binaries, run builds, evaluate progress via `objdiff`, and commit successful 100% matches back to a local git branch [src/decompnet/app/forkengine.py:1-9](). 

This page provides a high-level overview of the fork lifecycle, concurrency management, attempt pipelines, and automated guardrails. For details on public decomp catalogs, scratch template generation (`scratch_dtk`, `scratch_dsd`), and `objdiff` integration, see [Fork Catalog, Scratch Templates and objdiff](#2.3.1).

Sources: [src/decompnet/app/forkengine.py:1-9]()

---

## 1. Fork Lifecycle: Clone, Policy Check, Setup, and Sync

The fork lifecycle transitions an external git repository into an active, buildable decompilation workspace managed by `RomNetwork` and `ForkProject`. When a fork is requested, ForkEngine clones the upstream repository [tests/test_forks.py:46](), inspects its AI contribution policy [src/decompnet/forks/policy.py:59-80](), detects its project layout [src/decompnet/forks/project.py:111-122](), and prepares the build environment.

Projects can take various structural forms as defined by `ForkProject.kind()`: manifest-driven repositories, `dtk` template GameCube/Wii projects, general `configure.py` + Ninja setups, or `splat` YAML N64/PlayStation projects [src/decompnet/forks/project.py:3-13](). Once the binary ROM or container is supplied and verified via checksums [tests/test_forks.py:49-52](), the fork is ready for function claims and compilation attempts.

```mermaid
graph TD
    A["User Request"] --> B["catalog.catalog / policy.check"]
    B --> C["ForkEngine.clone"]
    C --> D["ForkProject.kind"]
    D --> E["Manifest / DTK / Splat / Configure"]
    E --> F["ForkProject.setup"]
    F --> G["RomNetwork Ready"]

    subgraph "Code Entities"
    B -.-> B1["src/decompnet/forks/policy.py:59"]
    C -.-> C1["src/decompnet/app/forkengine.py:46"]
    D -.-> D1["src/decompnet/forks/project.py:111"]
    F -.-> F1["src/decompnet/forks/project.py:101"]
    end
```

Sources: [src/decompnet/app/forkengine.py:1-9](), [src/decompnet/forks/policy.py:59-80](), [src/decompnet/forks/project.py:3-122](), [tests/test_forks.py:46-52]()

---

## 2. Concurrency Control via `_TreeLock`

Because multiple agents operate concurrently across a shared repository workspace, ForkEngine uses `_TreeLock` to manage safe concurrent access [src/decompnet/app/forkengine.py:68-71](). The lock distinguishes between file-isolated operations and global workspace modifications:

- **Shared Mode**: Agents working on distinct source files (`.c` or `.cpp`) acquire a shared lock, allowing parallel compilation and diffing. Re-entrant locking is supported for the same thread [src/decompnet/app/forkengine.py:80-102]().
- **Exclusive Mode**: Modifications that impact the entire build tree—such as updating global headers (`include/*.h`) or core linker scripts—require an exclusive lock to prevent race conditions during compilation [src/decompnet/app/forkengine.py:103-124]().

```mermaid
graph TD
    A["AgentRequest"] --> B{"Operation Type"}
    B -->|"Source File Edit"| C["_TreeLock.shared"]
    B -->|"Global Header / Build Script"| D["_TreeLock.exclusive"]
    C --> E["Parallel Unit Compilation"]
    D --> F["Sequential Workspace Mutation"]

    subgraph "Code Entities"
    C -.-> C1["src/decompnet/app/forkengine.py:80"]
    D -.-> D1["src/decompnet/app/forkengine.py:103"]
    end
```

Sources: [src/decompnet/app/forkengine.py:68-124]()

---

## 3. Attempt Pipeline, Cheat Detection and Regression Guards

When an agent attempts to implement a function, ForkEngine executes a validation and compilation pipeline. Changes are subjected to strict anti-cheat rules and regression checking before being accepted into the source tree [src/decompnet/app/forkengine.py:3-8]().

1. **Cheat Detection**: The submitted code is scanned by `_CHEAT` and `_REGVAR` regular expressions to prohibit unauthorized inline assembly (`__asm__`), raw binary inclusions (`.incbin`), or forbidden macro overlays (`INCLUDE_ASM`) [src/decompnet/app/forkengine.py:37-43](). Agents are restricted to editing pre-approved source and header extensions via `EDITABLE` [src/decompnet/forks/project.py:39]().
2. **Compilation & Diffing**: The isolated unit is built using the project's native build system, and `objdiff_diff` evaluates the output against expected object files [src/decompnet/app/forkengine.py:53-59]().
3. **Regression Guards**: If a header edit results in a net loss of matching functions across the project, the modification is automatically reverted to maintain code health [src/decompnet/app/forkengine.py:7-8](). Successful 100% matches are automatically committed to the local git branch (`decomp-wtf`) [src/decompnet/app/forkengine.py:5]().

```mermaid
graph TD
    A["Agent Attempt Submit"] --> B["_CHEAT and _REGVAR Regex Check"]
    B -->|"Cheat Detected"| C["Reject Attempt"]
    B -->|"Passed"| D["Write Source to Disk"]
    D --> E["Compile Target Unit"]
    E --> F["objdiff_diff Evaluation"]
    F --> G{"100% Match?"}
    G -->|"Yes"| H["Commit to decomp-wtf Branch"]
    G -->|"No / Regression"| I["Revert or Record Near-Miss Score"]

    subgraph "Code Entities"
    B -.-> B1["src/decompnet/app/forkengine.py:37"]
    D -.-> D1["src/decompnet/app/forkengine.py:73-79"]
    F -.-> F1["src/decompnet/app/forkengine.py:53"]
    H -.-> H1["src/decompnet/app/forkengine.py:5"]
    end
```

Sources: [src/decompnet/app/forkengine.py:3-8, 37-59, 73-84](), [src/decompnet/forks/project.py:39]()

---

## 4. Auto Units, Holds, and Synchronization

ForkProjects frequently encounter compiler-generated functions or unassigned address segments produced by splitting tools like `splat` or `dtk`. ForkEngine handles these via **auto units** (`Unit.auto = True`), which represent anonymous translation units automatically created when no explicit source file covers a binary range [src/decompnet/forks/project.py:65](). 

Additionally, **holds** and temporary task claims prevent agent collisions during automated background passes (such as autopilot runs or twin propagations), ensuring that failed trials do not permanently lock out functions from human or agent intervention [tests/test_forks.py:88-104]().

Sources: [src/decompnet/forks/project.py:56-66](), [tests/test_forks.py:88-104]()

---

## 5. Fork Catalog and Tooling Integration

Public decompile project metadata, historical registries, and integration templates are managed via specialized catalog and diff modules. For comprehensive details on public listing management, scratch template generation (`scratch_dtk` and `scratch_dsd`), `objdiff` configuration, and Ghidra export scripts, see [Fork Catalog, Scratch Templates and objdiff](#2.3.1).

Sources: [src/decompnet/forks/catalog.py:1-52](), [src/decompnet/app/forkengine.py:27-30]()

---

# Page: Fork Catalog, Scratch Templates and objdiff

# Fork Catalog, Scratch Templates and objdiff

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/decompnet/forks/catalog.py](src/decompnet/forks/catalog.py)
- [src/decompnet/forks/csource.py](src/decompnet/forks/csource.py)
- [src/decompnet/forks/datadiff.py](src/decompnet/forks/datadiff.py)
- [src/decompnet/forks/ds_template/tools/configure.py](src/decompnet/forks/ds_template/tools/configure.py)
- [src/decompnet/forks/ds_template/tools/ninja_syntax.py](src/decompnet/forks/ds_template/tools/ninja_syntax.py)
- [src/decompnet/forks/ds_template/tools/same.py](src/decompnet/forks/ds_template/tools/same.py)
- [src/decompnet/forks/ghidra_scripts/DecompWtfExport.java](src/decompnet/forks/ghidra_scripts/DecompWtfExport.java)
- [src/decompnet/forks/literals.py](src/decompnet/forks/literals.py)
- [src/decompnet/forks/objdiff.py](src/decompnet/forks/objdiff.py)
- [src/decompnet/forks/scratch_dsd.py](src/decompnet/forks/scratch_dsd.py)
- [src/decompnet/forks/scratch_dtk.py](src/decompnet/forks/scratch_dtk.py)
- [src/decompnet/scoring.py](src/decompnet/scoring.py)
- [tests/test_ds_rom_check.py](tests/test_ds_rom_check.py)
- [tests/test_dtksplits.py](tests/test_dtksplits.py)
- [tests/test_fork_link.py](tests/test_fork_link.py)
- [tests/test_forks.py](tests/test_forks.py)

</details>



This page details the implementation of public decompilation cataloging, project scratch template generation (GameCube/Wii via `scratch_dtk` and DS via `scratch_dsd`), contributor layout parsing via `dtksplits`, diffing integration through `objdiff`, and data/literal analysis tools (`datadiff`, `literals`, `csource`, and Ghidra export scripts).

---

## 1. Public Decompilation Catalog and Normalization

The public repository listing module provides cached project normalization for community decompilation projects previously indexed by decomp.dev (`[src/decompnet/forks/catalog.py:1-5]`). 

When decomp.dev retired its directory endpoint, local installs transitioned to relying on cached metadata or direct repository URL referencing (`[src/decompnet/forks/catalog.py:3-5]`). The normalization function extracts platforms, match percentages, function counts, and commit timestamps, sorting them by recent activity (`[src/decompnet/forks/catalog.py:19-32]`).

```mermaid
graph TD
    A["Catalog Cache file" / "cache: Path"] -->|read_text| B["normalize()" / "src/decompnet/forks/catalog.py:19"]
    B --> C["PLATFORMS Map" / "src/decompnet/forks/catalog.py:12"]
    B --> D["Sorted Project List" / "src/decompnet/forks/catalog.py:31"]
    
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
```

*Sources: [src/decompnet/forks/catalog.py:1-52]()*

---

## 2. Scratch Project Templates (`scratch_dtk` and `scratch_dsd`)

When initializing decompilation projects from scratch for custom ROMs, `decomp.wtf` deploys architecture-specific project generator engines: `scratch_dtk.py` for GameCube/Wii (`dtk-template`) and `scratch_dsd.py` for Nintendo DS (`ds-decomp`).

### GameCube and Wii (`scratch_dtk`)
`scratch_dtk` parses DOL programs and disc images (ISO, GCM, RVZ, WIA, WBFS, CISO, GCZ) using decomp-toolkit (`dtk`) (`[src/decompnet/forks/scratch_dtk.py:37-103]`). It handles:
- VFS extraction (`[src/decompnet/forks/scratch_dtk.py:111-149]`).
- CodeWarrior linker fallback mechanics via `_next_linker()` when internal linker errors or binary mismatches occur (`[src/decompnet/forks/scratch_dtk.py:56-73]`).
- Comment version mapping based on CodeWarrior compiler revisions (`[src/decompnet/forks/scratch_dtk.py:41-53]`).

### Nintendo DS (`scratch_dsd`)
`scratch_dsd` extracts DS ROM headers, validates ARM9 programs and overlays, and partitions code segments into manageable unit files (~4 KiB each) to fit agent context windows (`[src/decompnet/forks/scratch_dsd.py:46-162]`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        GC["GameCube / Wii ROM"]
        DS["Nintendo DS ROM (.nds)"]
    end

    subgraph "Code Entity Space"
        GC -->|"disc_id()"| A["src/decompnet/forks/scratch_dtk.py:121"]
        DS -->|"is_nds()"| B["src/decompnet/forks/scratch_dsd.py:46"]
        A --> C["_dtk()" / "src/decompnet/forks/scratch_dtk.py:106"]
        B --> D["_modules()" / "src/decompnet/forks/scratch_dsd.py:123"]
        C --> E["ForkProject Initialization"]
        D --> E
    end

    style GC fill:#fff,stroke:#333,stroke-width:2px
    style DS fill:#fff,stroke:#333,stroke-width:2px
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
```

*Sources: [src/decompnet/forks/scratch_dtk.py:1-149](), [src/decompnet/forks/scratch_dsd.py:1-166]()*

---

## 3. Contributor Layout Parsing (`dtksplits`)

The `dtksplits` module facilitates round-trip parsing and manipulation of `splits.txt` and `configure.py` files in dtk-template projects (`[tests/test_dtksplits.py:1-7]`).

Key capabilities include:
- `Splits.parse()` and `Splits.render()` for section layout management (`[tests/test_dtksplits.py:51-54]`).
- Library collection parsing via `dtksplits.libs()` (`[tests/test_dtksplits.py:58-61]`).
- Automatic object insertion into neighbor libraries matching neighboring compilation flags via `dtksplits.add_objects()` (`[tests/test_dtksplits.py:64-70]`).
- Section deduplication (`_unique_sections`) and overlapping function resolution (`_overlap_hint`) (`[tests/test_dtksplits.py:82-116]`).

*Sources: [tests/test_dtksplits.py:1-139]()*

---

## 4. Objdiff Integration and Binary Diffing

`decomp.wtf` uses `objdiff-cli` as its core diff engine across all supported architectures (`[src/decompnet/forks/objdiff.py:1-3]`). 

### Key Classes and Functions
- `report(project, out)`: Generates progress reports (`objdiff report.proto` JSON), handling missing target/base objects gracefully (`[src/decompnet/forks/objdiff.py:50-70]`).
- `FunctionDiff`: Dataclass capturing match percentages, instruction rows (`(marker, target, base)`), unit scores, renamed symbols, and literal mismatches (`[src/decompnet/forks/objdiff.py:73-107]`).
- `REPORT_OPTIONS`: Strict default flags ensuring consistent progress measurement (`functionRelocDiffs: none`, `combineDataSections: true`, `ppc.calculatePoolRelocations: false`) (`[src/decompnet/forks/objdiff.py:18-23]`).

```mermaid
graph TD
    A["objdiff.json Config" / "src/decompnet/forks/objdiff.py:56"] --> B["objdiff report generate" / "src/decompnet/forks/objdiff.py:59"]
    B --> C["JSON Report Output" / "src/decompnet/forks/objdiff.py:60"]
    C --> D["FunctionDiff Dataclass" / "src/decompnet/forks/objdiff.py:74"]
    D --> E["Match Validation" / "src/decompnet/forks/objdiff.py:88"]
    D --> F["Literal Check" / "src/decompnet/forks/objdiff.py:85"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
```

*Sources: [src/decompnet/forks/objdiff.py:1-147]()*

---

## 5. Data Diffing, Literals and C-Source Manipulation

Once functions match, linking requires matching data sections (constants, strings, tables, globals) (`[src/decompnet/forks/datadiff.py:1-9]`).

### `datadiff` and `literals`
- `datadiff.compare()` reads target and base ELF objects directly, ignoring debug sections and aligning symbols to compare item keys and relocation pointers (`[src/decompnet/forks/datadiff.py:22-121]`).
- `literals.py` detects constant discrepancies (e.g., float vs double precision, precise immediate values) even when instruction disassembly matches (`[src/decompnet/forks/objdiff.py:85-96]`).
- `csource.py` manages function extraction and insertion within C source files during agent editing iterations (`[tests/test_forks.py:57-58]`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["Linker Failure / Unmatched Data"]
        NL2["Instruction Match but Data Mismatch"]
    end

    subgraph "Code Entity Space"
        NL1 --> A["datadiff.compare()" / "src/decompnet/forks/datadiff.py:97"]
        NL2 --> B["FunctionDiff.literals" / "src/decompnet/forks/objdiff.py:85"]
        A --> C["_items()" / "src/decompnet/forks/datadiff.py:53"]
        B --> D["literals_note()" / "src/decompnet/forks/objdiff.py:91"]
    end

    style NL1 fill:#fff,stroke:#333,stroke-width:2px
    style NL2 fill:#fff,stroke:#333,stroke-width:2px
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
```

*Sources: [src/decompnet/forks/datadiff.py:1-122]*, [src/decompnet/forks/objdiff.py:73-96]()*

---

## 6. Tooling and Exporters

### Ghidra Integration
The repository supplies `DecompWtfExport.java` under `src/decompnet/forks/ghidra_scripts/` to export function signatures, symbols, and annotations from Ghidra into a layout ingestible by `decomp.wtf`.

### DS Template Tooling
The DS template includes helper utilities like `tools/same.py`, which validates rebuilt ROM byte-for-byte compatibility against baseroms, reporting exact differences across headers, ARM programs, overlays, and file allocation tables (`[src/decompnet/forks/ds_template/tools/same.py:1-144]`). `tools/configure.py` handles ninja build file generation for the DS target environment (`[src/decompnet/forks/ds_template/tools/configure.py:1-118]`).

*Sources: [src/decompnet/forks/ds_template/tools/same.py:1-144]*, [src/decompnet/forks/ds_template/tools/configure.py:1-117]()*

---

# Page: Scoring, Matching and Persistence

# Scoring, Matching and Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [projects/demo-gc/build.py](projects/demo-gc/build.py)
- [projects/demo-gc/crt0.c](projects/demo-gc/crt0.c)
- [projects/demo-gc/demo.lcf](projects/demo-gc/demo.lcf)
- [projects/demo-gc/ppcrt.c](projects/demo-gc/ppcrt.c)
- [src/decompnet/elfobj.py](src/decompnet/elfobj.py)
- [src/decompnet/forks/literals.py](src/decompnet/forks/literals.py)
- [src/decompnet/forks/objdiff.py](src/decompnet/forks/objdiff.py)
- [src/decompnet/handwritten.py](src/decompnet/handwritten.py)
- [src/decompnet/limits.py](src/decompnet/limits.py)
- [src/decompnet/local.py](src/decompnet/local.py)
- [src/decompnet/scoring.py](src/decompnet/scoring.py)
- [src/decompnet/similarity.py](src/decompnet/similarity.py)
- [src/decompnet/store.py](src/decompnet/store.py)
- [tests/test_handwritten.py](tests/test_handwritten.py)

</details>



## Purpose and Scope
This page details the technical implementation of core evaluation and storage systems within `decompnet`. It covers instruction disassembly and diff scoring (`scoring.py`), the filtering of non-compilable assembly code (`handwritten.py`), the SQLite persistence layer and database schema (`store.py`), system resource limits (`limits.py`), and local verification workflows (`local.py`).

---

## 1. Diff Scoring and Disassembly Pipeline

The scoring engine evaluates candidate C/C++ source code against target functions by disassembling compiled binaries and computing a weighted penalty score. A score of `0` denotes a byte-for-byte match (normalized for relocations).

### Architecture and Disassembly
Disassembly relies on `capstone` multi-architecture bindings configured via `_CS` dictionaries that map architecture keys (`mips`, `ppc`, `x86`, `arm`, `thumb`) and endianness flags to Capstone engine constants `[src/decompnet/scoring.py:25-34]()`. 

The function `disassemble(fn: FunctionObj)` processes masked relocation data (`mask_relocs`) and produces a sequence of `Insn` data classes containing the offset, mnemonic, operands, and normalized text representation `[src/decompnet/scoring.py:46-86]()`. For MIPS architectures, `_mips_reloc_names()` reconstructs split high/low relocation pairs (`%hi`, `%lo`) to preserve semantic offset information `[src/decompnet/scoring.py:93-114]`.

### Scoring Penalties
Instruction sequences are classified by `_classify(a, b)` using tokenized comparison metrics and assigned penalty weights defined at module level `[src/decompnet/scoring.py:18-23]`:
* `PENALTY_STACKDIFF` (`1`): Minor stack offset or register layout differences `[src/decompnet/scoring.py:18]()`.
* `PENALTY_REGALLOC` (`5`): Register allocation discrepancies where operand types match but specific registers differ `[src/decompnet/scoring.py:19]()`.
* `PENALTY_OPERAND` (`10`): General operand value mismatches `[src/decompnet/scoring.py:20]()`.
* `PENALTY_REORDER` (`60`): Instruction reordering `[src/decompnet/scoring.py:21]()`.
* `PENALTY_INSERTION` (`100`) / `PENALTY_DELETION` (`100`): Structural instruction insertions or deletions `[src/decompnet/scoring.py:22-23]()`.

```mermaid
graph TD
    TargetBin["Binary ROM / ELF"] -->|extract_function| FunctionObj["FunctionObj (src/decompnet/elfobj.py)"]
    FunctionObj -->|disassemble| Capstone["capstone.Cs Disassembler"]
    Capstone -->|mask_relocs| InsnList["List[Insn]"]
    
    CandidateSrc["Candidate C Source"] -->|compile_source| CandObj["Candidate ELF Object"]
    CandObj -->|extract_function| CandFn["FunctionObj (Candidate)"]
    CandFn -->|disassemble| CandInsn["List[Insn] (Candidate)"]
    
    InsnList --> DiffEngine["scoring.diff(target, candidate)"]
    CandInsn --> DiffEngine
    DiffEngine -->|weight penalties| DiffResult["DiffResult (score, percent, bytes_match)"]

    classDef default font-family:monospace;
```
*Sources: [src/decompnet/scoring.py:14-160](), [src/decompnet/elfobj.py:1-30]()*.

---

## 2. Handwritten Assembly Detection

Many retro binaries contain hand-written assembly routines (e.g., CodeWarrior runtime helpers like `__save_gpr`, or hardware-specific coprocessor drivers like MIPS `ctc2` or GTE calls) that have no corresponding C/C++ representation. To prevent AI agents from wasting compute cycles attempting to compile C code for these blocks, `handwritten.py` analyzes control flow and register usage to filter them out.

### PowerPC & MIPS Heuristics
* **PowerPC (`ppc_reason`)**: Evaluates the instruction sequence up to the first branch. If scratch registers (`r0`, `r11`, `r12`) are read before being written, the function is flagged as a runtime helper (e.g., pointer-to-member thunks or register save stubs) `[src/decompnet/handwritten.py:7-11]`, `[src/decompnet/handwritten.py:115-128]()`.
* **MIPS (`mips_reason`)**: Detects Coprocessor 0 (`mfc0`, `mtc0`, `eret`) or Coprocessor 2 (PlayStation GTE/VU0 commands), functions that fall through without a return jump, or blocks reading temporary registers (`at`, `v0`, `t0-t9`) prior to initialization `[src/decompnet/handwritten.py:15-20]()`.

```mermaid
graph TD
    FnCheck["Function Inspection"] --> IsPPC{Arch == PPC?}
    IsPPC -->|Yes| PPCChk["ppc_reason(code bytes)"]
    IsPPC -->|No| MIPSChk["mips_reason(code bytes, is_le, platform)"]
    
    PPCChk --> ReadScratch{Reads r0/r11/r12 uninitialized?}
    ReadScratch -->|Yes| RejectPPC["Mark as Handwritten Assembly"]
    ReadScratch -->|No| AcceptPPC["Eligible for C Decompilation"]

    MIPSChk --> ReadCOP{Uses COP0/COP2 or Uninit Temps?}
    ReadCOP -->|Yes| RejectMIPS["Mark as Handwritten Assembly"]
    ReadCOP -->|No| AcceptMIPS["Eligible for C Decompilation"]

    classDef default font-family:monospace;
```
*Sources: [src/decompnet/handwritten.py:1-130]()*.

---

## 3. SQLite Persistence Layer and Schema

State management, agent coordination, and history are maintained in a single SQLite database file governed by `store.py`.

### Schema Structure
The underlying database creates relational tables supporting projects, agent tracking, function states, and attempt ledgers `[src/decompnet/store.py:11-50]()`:
* `agents`: Tracks connected contributor agents, tokens, and registration timestamps.
* `projects`: Stores project metadata, target architecture, endianness, root path, and JSON configurations.
* `functions`: Core entity tracking progress, assembly bytecode pointers, current status (`open`, `claimed`, `matched`), best scores, and attempt counts.
* `claims`: Manages exclusive leasing of functions to specific agent IDs with expiration timers.
* `attempts`: Records historical compile attempts, scores, and source snapshots.
* `symbols`: Maps symbol names to memory addresses and sizes for relocation resolution.

```mermaid
erDiagram
    projects ||--o{ functions : contains
    projects ||--o{ context_versions : has
    projects ||--o{ symbols : defines
    functions ||--o{ attempts : receives
    functions ||--o{ notes : annotated_by
    functions ||--o| claims : leased_via
    agents ||--o{ attempts : submits
    agents ||--o{ claims : holds
    agents ||--o{ notes : writes
```
*Sources: [src/decompnet/store.py:11-50]()*.

### Database Initialization and Migrations
The `Store` class initializes connections with SQLite Write-Ahead Logging (`PRAGMA journal_mode=WAL`) and foreign key enforcement (`PRAGMA foreign_keys=ON`) `[src/decompnet/store.py:68-73]()`. Schema evolution is handled through structured tuple lists in `MIGRATIONS` that inspect existing column configurations via `PRAGMA table_info` and execute conditional `ALTER TABLE` statements dynamically `[src/decompnet/store.py:53-78]()`.

Concurrency is managed through an reentrant lock (`threading.RLock()`) combined with serialized transaction helper methods (`Store.tx()`) `[src/decompnet/store.py:106-111]()`.

---

## 4. Resource Limits and Safety

Because `decomp.wtf` invokes external compilers (`mwcc`, `agbcc`), binary analysis toolkits (`dtk`), and decompilers (`Ghidra`, `m2c`) on untrusted or large inputs, `limits.py` prevents out-of-memory (OOM) conditions from destabilizing the host operating system.

### Systemd Scope Integration
On Linux environments, `limits.py` detects systemd user session controls via `systemd-run` `[src/decompnet/limits.py:29-40]()`. Heavy subprocess invocation wrappers (`capped()`) wrap commands inside a transient systemd scope with enforced memory maximums (`MemoryMax`) and disabled swap usage (`MemorySwapMax=0`) `[src/decompnet/limits.py:42-49]()`. If a subprocess exceeds the threshold (e.g., consuming more than half available physical memory), the kernel OOM killer terminates strictly that scoped process, returning exit code `137` or signal `-9` (`killed_for_memory()`) without crashing the coordinator or web GUI `[src/decompnet/limits.py:24-26]`, `[src/decompnet/limits.py:51-52]()`.

```mermaid
graph TD
    SubprocessCall["External Tool Invocation (e.g. Ghidra/MWCC)"] --> CheckSystemd{systemd-run available?}
    CheckSystemd -->|Yes| WrapScope["Wrap via systemd-run --user --scope"]
    CheckSystemd -->|No| RunDirect["Execute Standard Subprocess"]
    
    WrapScope --> EnforceLimits["Apply MemoryMax & MemorySwapMax=0"]
    EnforceLimits --> MonitorExec["Monitor Execution Runtime"]
    MonitorExec --> OOMCheck{Exceeds Memory Cap?}
    OOMCheck -->|Yes| TerminateScope["Kill Scoped Process (Exit 137)"]
    OOMCheck -->|No| Success["Normal Completion"]

    classDef default font-family:monospace;
```
*Sources: [src/decompnet/limits.py:1-52]()*.

---

## 5. Local Workflows and Client-Side Modules

For hash-only projects where proprietary binaries cannot be legally hosted or distributed on coordinators, `local.py` provides client-side verification utilities `[src/decompnet/local.py:1-6]()`.

### Local Disassembly and Verification
Contributors pull hash fingerprints from the coordinator and execute verification locally against their own legally acquired binary copies:
* `local.asm()`: Extracts function bytecode from a local ELF object and converts it to formatted assembly text `[src/decompnet/local.py:18-22]()`.
* `local.fingerprint()`: Computes one-way matching hashes for remote validation `[src/decompnet/local.py:25-29]()`.
* `local.diff()`: Compiles a candidate source file using local toolchain configurations (`compiler_config`), extracts the compiled function, runs `scoring.diff()`, and returns local diff metrics and match state without transmitting proprietary object code to public servers `[src/decompnet/local.py:32-49]()`.

```mermaid
graph TD
    LocalObj["Local ELF Binary"] -->|extract_function| TargetFn["Target FunctionObj"]
    SourceFile["Contributor Source (.c)"] -->|compile_source| CandObj["Candidate ELF Object"]
    CandObj -->|extract_function| CandFn["Candidate FunctionObj"]
    
    TargetFn --> ScoreDiff["scoring.diff(target, candidate)"]
    CandFn --> ScoreDiff
    ScoreDiff --> Output["Local Diff Report / Match Status"]

    classDef default font-family:monospace;
```
*Sources: [src/decompnet/local.py:1-49]()*.

---

# Page: ROM Analysis and Platform Support

# ROM Analysis and Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/decompnet/rom/chd.py](src/decompnet/rom/chd.py)
- [src/decompnet/rom/detect.py](src/decompnet/rom/detect.py)
- [src/decompnet/rom/gba.py](src/decompnet/rom/gba.py)
- [src/decompnet/rom/n64code.py](src/decompnet/rom/n64code.py)
- [src/decompnet/rom/psx.py](src/decompnet/rom/psx.py)
- [src/decompnet/rom/split.py](src/decompnet/rom/split.py)
- [tests/test_chd.py](tests/test_chd.py)
- [tests/test_n64code.py](tests/test_n64code.py)

</details>



This page serves as a high-level overview of binary ingestion, platform detection, splitting, disassembly, target matching, and rebuildable export across supported platforms: Nintendo 64 (N64), PlayStation 1 (PSX), PlayStation 2 (PS2), Game Boy Advance (GBA), Nintendo DS (DS), GameCube (GC), and Wii [src/decompnet/rom/detect.py:1-15](). 

As a parent page, this document outlines the orchestration layers; for deep technical specifications, consult the child pages linked throughout.

```mermaid
Title: "BinaryIngestionPipeline"
graph TD
    A["RawBinaryInput"] --> B["detect.identify"]
    B --> C{"PlatformRegistry"}
    C -->|N64| D["n64.read_info"]
    C -->|PSX/PS2| E["psx.from_disc"]
    C -->|GBA| F["gba.read_info"]
    D --> G["split.split_function"]
    E --> H["overlays.find"]
    F --> I["gba.find_functions"]
```
Sources: [src/decompnet/rom/detect.py:1-69](), [src/decompnet/rom/split.py:37-60]()

---

## 3.1. ROM Detection and Splitting

Binary ingestion begins with `detect.identify()`, which inspects headers, magic bytes, or container formats to classify raw files, disc images (.iso, .bin), or compressed archives ([chd.py]()) into structured platform targets [src/decompnet/rom/detect.py:42-69](). 

Once identified, splitting extracts individual code segments, data symbols, and subroutines. For N64, `split.py` coordinates splat-driven segmentation [src/decompnet/rom/split.py:1-6](), while `n64code.py` discovers unreferenced overlay segments and packed routines [src/decompnet/rom/n64code.py:1-20](). For GBA binaries, `gba.py` drives the `luvdis` disassembler alongside prologue-hunting heuristics to map control flow graphs [src/decompnet/rom/gba.py:1-8].

For details, see [ROM Detection and Splitting](#3.1).

Sources: [src/decompnet/rom/detect.py:42-69](), [src/decompnet/rom/split.py:1-60](), [src/decompnet/rom/n64code.py:1-20](), [src/decompnet/rom/gba.py:1-8]()

---

## 3.2. Target Matching and Symbols

Matching functions against original ROM binaries requires rigorous instruction-level comparison and relocation normalization. Modules like `rom/match.py` and `match_arm.py` evaluate compiled object files against target slices, accounting for instruction reordering, register allocation differences, and address relocations. Symbol tables managed via `symbols.py` ensure consistent naming across attempts and fork verification tests.

For details, see [Target Matching and Symbols](#3.2).

Sources: [src/decompnet/rom/gba.py:131-150]()

---

## 3.3. Rebuildable Export

Decompilation projects must ultimately compile back into byte-for-byte identical binaries. The export pipeline handled by `export.py` and `export_build.py` serializes function states, linker scripts, and assets into standard, self-contained decompilation project directory trees. Pre-configured demo project templates reside under the `projects/` directory for validation.

For details, see [Rebuildable Export](#3.3).

Sources: [src/decompnet/rom/detect.py:1-85]()

---

## 3.4. Toolchains and Compilers

Building target binaries requires exact compiler versions (such as `mwcc`, `agbcc`, and target-specific `gcc` builds). The `toolchains.toml` registry and `toolchains.py` installer manage automated fetching, verification, and local setup [gba.py:47-48](). Compilation tasks are dispatched via `compiler.py`, supporting WSL bridging and containerized execution where host architectures differ.

```mermaid
Title: "CompilationAndToolchainDispatch"
graph TD
    A["RomFunction"] --> B["compiler.py"]
    B --> C["toolchains.toml"]
    C --> D["toolchains.ensure"]
    D --> E["export.py"]
    E --> F["export_build.py"]
    F --> G["RebuildableProjectTree"]
```
Sources: [src/decompnet/rom/split.py:37-50](), [src/decompnet/rom/gba.py:47-49]()

For details, see [Toolchains and Compilers](#3.4).

Sources: [src/decompnet/rom/gba.py:47-49]()

---

# Page: ROM Detection and Splitting

# ROM Detection and Splitting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/decompnet/rom/chd.py](src/decompnet/rom/chd.py)
- [src/decompnet/rom/detect.py](src/decompnet/rom/detect.py)
- [src/decompnet/rom/gba.py](src/decompnet/rom/gba.py)
- [src/decompnet/rom/gba_candidates.py](src/decompnet/rom/gba_candidates.py)
- [src/decompnet/rom/luvdis_run.py](src/decompnet/rom/luvdis_run.py)
- [src/decompnet/rom/n64code.py](src/decompnet/rom/n64code.py)
- [src/decompnet/rom/overlays.py](src/decompnet/rom/overlays.py)
- [src/decompnet/rom/ps2.py](src/decompnet/rom/ps2.py)
- [src/decompnet/rom/psx.py](src/decompnet/rom/psx.py)
- [src/decompnet/rom/split.py](src/decompnet/rom/split.py)
- [tests/test_chd.py](tests/test_chd.py)
- [tests/test_n64code.py](tests/test_n64code.py)
- [tests/test_overlays.py](tests/test_overlays.py)

</details>



The ROM Detection and Splitting subsystem (`decompnet.rom`) is responsible for binary ingestion, platform identification, compressed disc handling, and automated code segmentation. It abstracts raw console media (cartridges, CD-ROM images, compressed archives) into structured internal project representations consisting of functions, data segments, symbols, and cross-references.

---

## 1. Platform Identification and Disc Handling

The ingestion entry point is `detect.identify()`, which accepts a file path or raw bytes, inspects its container format, and routes it to the appropriate platform parser [src/decompnet/rom/detect.py:42-69](). Files below `SMALL` (64 MiB) are read directly into memory, whereas larger disc images are processed via streaming handles [src/decompnet/rom/detect.py:14-59]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    A["detect.identify(src)"] --> B{"File Size <= 64MiB?"}
    B -->|Yes| C["detect._program(data)"]
    B -->|No| D{"chd.is_chd()?"}
    D -->|Yes| E["chd.Chd(path)"]
    D -->|No| F{"psx.is_disc()?"}
    F -->|Yes| G["detect._from_disc(disc)"]
    
    C --> H{"gba.is_gba()?"}
    C --> I{"n64.MAGIC match?"}
    C --> J{"PS-X EXE match?"}
    C --> K{"ps2.is_mips_elf()?"}
    
    H -->|Match| L[".gba Project"]
    I -->|Match| M[".z64 Project"]
    J -->|Match| N[".exe Project"]
    K -->|Match| O[".elf Project"]
    E --> G
    G --> P["PSX/PS2 Disc Pipeline"]

    classDef default font-family:monospace;
```
*Figure 1: Platform identification and routing architecture mapping binary types to internal descriptors.*

Sources: `src/decompnet/rom/detect.py:1-86()`, `src/decompnet/rom/chd.py:28-113()`, `src/decompnet/rom/psx.py:19-38()`

### Compressed Hunks of Data (CHD) Support
PlayStation disc images frequently arrive as MAME CHD version 5 files. The `chd.Chd` class implements a pure Python parser for CHD streams, utilizing an MSB-first bit reader (`_Bits`) and a canonical Huffman decoder (`_Huffman`) to extract 2352-byte CD frames and subcode blocks on demand [src/decompnet/rom/chd.py:32-166](). Only accessed hunks are decompressed into the `_cache` dictionary, avoiding full memory allocation for multi-gigabyte disc images [src/decompnet/rom/chd.py:92-174]().

### PlayStation ISO 9660 and Executables
The `psx._Disc` class scans raw (2352-byte) or cooked (2048-byte) sectors to locate the Primary Volume Descriptor (PVD) and parse the ISO 9660 file system [src/decompnet/rom/psx.py:54-112](). `psx.from_disc()` reads `SYSTEM.CNF` to identify the boot executable path (`BOOT` for PS1, `BOOT2` for PS2) [src/decompnet/rom/psx.py:114-132](). Executables are parsed via `psx.read_exe()` to extract PC entry points, GP registers, load addresses, and header metadata [src/decompnet/rom/psx.py:19-37]().

Sources: `src/decompnet/rom/chd.py:1-261()`, `src/decompnet/rom/psx.py:1-140()`

---

## 2. Splat-Driven Segmentation and N64 Code Discovery

Once a Nintendo 64 ROM is identified, segmentation relies on `splat`, an open-source binary splitting tool [src/decompnet/rom/split.py:1-6()](). 

```mermaid
graph TD
    subcode["Code Entity Space"]
    A["split.split_rom()"] --> B["_patch_config()"]
    B --> C["_splat() invocation"]
    C --> D["split.named_symbols()"]
    C --> E["split.code_ranges()"]
    C --> F["n64code.find_segments()"]
    F --> G["Segment Merging & Parsing"]
    G --> H["RomFunction & DataSymbol Records"]

    classDef default font-family:monospace;
```
*Figure 2: Segmentation pipeline orchestrated by `split.py` and augmented by `n64code.py`.*

Sources: `src/decompnet/rom/split.py:1-180()`, `src/decompnet/rom/n64code.py:1-124()`

### Config Patching and Disassembler Orchestration
`split._patch_config()` reads generated splat YAML configurations and modifies subsegment targets to target `c` translation units rather than raw `asm`, ensuring every function generates an independent target file [src/decompnet/rom/split.py:164-180](). The `_splat()` wrapper invokes the Python module subprocess and handles errors by capturing tracebacks and stderr diagnostics into a `RomError` structure [src/decompnet/rom/split.py:151-161]().

### Dynamic N64 Code Discovery (`n64code.py`)
Many N64 titles (such as *Super Mario 64*) load runtime code segments outside the main boot sequence (e.g., engines or overlay overlays) [src/decompnet/rom/n64code.py:1-13](). The `n64code.find_segments()` algorithm scans ROM gaps for MIPS function signatures—specifically return instructions (`jr $ra`) and stack frame allocations (`addiu $sp, $sp, -N`) [src/decompnet/rom/n64code.py:35-52]()—and calculates absolute load addresses by correlating `jal` target jumps with frame offsets [src/decompnet/rom/n64code.py:39-123](). Compressed blocks (such as Rare's `0x1172`/`0x1173` deflate streams or Nintendo's `Yaz0` archives) are decompressed and appended to the working copy before analysis [src/decompnet/rom/n64code.py:16-19]().

Sources: `src/decompnet/rom/split.py:1-439()`, `src/decompnet/rom/n64code.py:1-257()`

---

## 3. Overlays and Secondary Program Files

PlayStation 1 and 2 games frequently stream executable overlay files from disc storage during gameplay [src/decompnet/rom/overlays.py:1-13](). 

- **ELF Overlays**: PS2 IOP modules (`.IRX`) are relocatable and excluded via `_elf_segments()`, while absolute EE ELF segments are extracted directly via program headers [src/decompnet/rom/overlays.py:58-73]().
- **Raw Binary Overlays**: Files lacking headers are scanned via `overlays.place()`, applying `n64code._place()` logic across valid RAM boundaries (`0x80000000` for PS1, `0x00080000` for PS2) to deduce valid load addresses [src/decompnet/rom/overlays.py:26-88]().
- **Naming Collisions**: When multiple overlays share a virtual address space (loaded conditionally), `split.py` prefixes function names with the specific overlay segment identifier [src/decompnet/rom/overlays.py:11-13]().

Sources: `src/decompnet/rom/overlays.py:1-120()`

---

## 4. Game Boy Advance and Luvdis Pipeline

Game Boy Advance ROM analysis relies on the `luvdis` disassembler wrapped through `gba.py` and `gba_candidates.py` [src/decompnet/rom/gba.py:1-12]() [src/decompnet/rom/gba_candidates.py:1-10]().

### Ingestion and Multi-Pass Disassembly
`gba.read_info()` validates the GBA header checksum at offset `0xA0` to `0xBD` and extracts region and title metadata [src/decompnet/rom/gba.py:27-45](). `gba.find_functions()` executes a multi-pass disassembly loop:
1. Initial trace starts from the entry point (`BASE = 0x08000000`) [src/decompnet/rom/gba.py:24-73]().
2. `gba_candidates.candidates()` scans unclaimed space for Thumb prologues (`push {..., lr}`), leaf functions, and jump table pointers [src/decompnet/rom/gba_candidates.py:1-140]().
3. Disassembly iterations continue under a time budget (default 1800 seconds) or until convergence [src/decompnet/rom/gba.py:66-88]().
4. `luvdis_run.py` patches internal stack emulation edge-cases in `luvdis.analyze` to prevent list index out-of-bounds exceptions during malformed heuristic guesses [src/decompnet/rom/luvdis_run.py:1-37]().

Sources: `src/decompnet/rom/gba.py:1-177()`, `src/decompnet/rom/gba_candidates.py:1-141()`, `src/decompnet/rom/luvdis_run.py:1-40()`

---

# Page: Target Matching and Symbols

# Target Matching and Symbols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/decompnet/rom/chd.py](src/decompnet/rom/chd.py)
- [src/decompnet/rom/detect.py](src/decompnet/rom/detect.py)
- [src/decompnet/rom/match.py](src/decompnet/rom/match.py)
- [src/decompnet/rom/match_arm.py](src/decompnet/rom/match_arm.py)
- [src/decompnet/rom/psx.py](src/decompnet/rom/psx.py)
- [src/decompnet/rom/symbols.py](src/decompnet/rom/symbols.py)
- [src/decompnet/textedit.py](src/decompnet/textedit.py)
- [tests/test_chd.py](tests/test_chd.py)
- [tests/test_fork_judge.py](tests/test_fork_judge.py)
- [tests/test_names.py](tests/test_names.py)
- [tests/test_rom_data.py](tests/test_rom_data.py)

</details>



## Purpose and Scope

This page details the core mechanics of binary target matching and symbol management within `decomp.wtf`. When an AI agent or user compiles C source code into an object file, the output must be validated against the original, linked machine code extracted from a ROM. Because the target binary contains fully resolved absolute addresses and the candidate object file contains relocatable references against symbol names, a specialized linking and normalization phase is required. 

This mechanism is implemented across `src/decompnet/rom/match.py` [src/decompnet/rom/match.py:1-163]() for MIPS architectures and `src/decompnet/rom/match_arm.py` [src/decompnet/rom/match_arm.py:1-145]() for ARM/Thumb architectures. Symbol tracking, automatic naming heuristics, and address mapping are handled by `src/decompnet/rom/symbols.py` [src/decompnet/rom/symbols.py:1-83]().

---

## Symbol Management and Resolution (`symbols.py`)

The `SymbolTable` class manages mappings between memory addresses and human- or tool-assigned identifiers [src/decompnet/rom/symbols.py:28-83](). Splat and other disassembly tools generate automatic names that embed the target address (e.g., `func_80001234`, `D_80012340`, `sub_08001234`, `gUnknown_03001234`) [src/decompnet/rom/symbols.py:15-16](). 

### Key Classes and Methods

- **`Symbol`**: A dataclass tracking `name`, `address`, `size`, and `kind` (`func`, `data`, `string`, `jtbl`, `bss`) [src/decompnet/rom/symbols.py:20-25]().
- **`SymbolTable.resolve(name)`**: Resolves a symbol name to an integer address. It checks explicit dictionary entries and falls back to matching automatic name patterns via `AUTO_NAME` [src/decompnet/rom/symbols.py:55-61]().
- **`SymbolTable.name_at(address)`**: Returns an exact symbol name or computes an offset within a containing symbol, falling back to a formatted string like `D_80012340` [src/decompnet/rom/symbols.py:63-74]().
- **`SymbolTable.next_after(address)`**: Uses binary search (`bisect`) to locate the start address of the next known symbol, assisting with data sizing [src/decompnet/rom/symbols.py:76-80]().

```mermaid
graph TD
    A["SymbolTable.resolve"] --> B{"Explicit Match?"}
    B -- Yes --> C["Return Symbol Address"]
    B -- No --> D["AUTO_NAME Regex Check"]
    D -- Matches --> E["Parse Hex Address"]
    D -- Fails --> F["Return None"]
    
    G["SymbolTable.name_at"] --> H{"Exact Address Match?"}
    H -- Yes --> I["Return Name and Zero Offset"]
    H -- No --> J["Bisect _starts Array"]
    J --> K{"Within Symbol Size?"}
    K -- Yes --> L["Return Symbol Name + Offset"]
    K -- No --> M["Return D_XXXXXXXX Format"]

    sub_sec["Sources: src/decompnet/rom/symbols.py:28-80"]
```
Sources: `src/decompnet/rom/symbols.py:28-80`

---

## MIPS Target Matching and Relocation (`match.py`)

For MIPS targets (Nintendo 64, PlayStation), `match.py` compares compiled C functions against raw ROM byte streams [src/decompnet/rom/match.py:1-15]?]. 

### Data Flow and Structures

1. **`RomTarget`**: Captures the function metadata including `name`, `vram` address, raw `code` bytes, target architecture endianness, and a list of `relocs` tuples `(offset, rtype, absolute_address)` [src/decompnet/rom/match.py:45-51]().
2. **`target_from_split()`**: Parses disassembled `RomFunction` lines, identifying operand references using regular expressions (`_REF`) and resolving absolute addresses for jumps and data references [src/decompnet/rom/match.py:125-150]().
3. **`LinkResult`**: Holds the outcome of candidate linking, indicating whether it is an `exact` byte-for-byte match, any `problems` encountered, and local `placements` of self-defined data [src/decompnet/rom/match.py:66-71]().

### Relocation Patching

Assemblers output candidate object files with relocations against symbol names. During matching, `_patch()` modifies candidate instruction words according to MIPS relocation types (`R_MIPS_32`, `R_MIPS_26`, `R_MIPS_HI16`, `R_MIPS_LO16`, `R_MIPS_GPREL16`) [src/decompnet/rom/match.py:85-96]().

### Significant Data Sizing

Data defined within a function (such as string literals, float constants, and jump tables) often differs in alignment padding between compiler outputs and original ROM layouts. The `significant()` function calculates how many bytes of a candidate datum must match the ROM by inspecting load instruction widths and trailing zero padding up to the next symbol boundary [src/decompnet/rom/match.py:103-120]().

```mermaid
graph TD
    A["RomFunction Lines"] --> B["target_from_split"]
    B --> C["RomTarget Object"]
    C --> D["Compile Candidate C Source"]
    D --> E["ELF Object File"]
    E --> F["match.link / Canonical Target"]
    F --> G{"Relocations Resolved?"}
    G -- Yes --> H["Patch Code and Check Own Data"]
    H --> I{"Byte-for-Byte Equal?"}
    I -- Yes --> J["✅ EXACT MATCH"]
    I -- No --> K["❌ Compile/Match Error"]

    sub_sec["Sources: src/decompnet/rom/match.py:45-150"]
```
Sources: `src/decompnet/rom/match.py:45-150`

---

## ARM Target Matching and Relocation (`match_arm.py`)

For ARM and Thumb architectures (Game Boy Advance, Nintendo DS), `match_arm.py` links compiled object functions at their specific ROM VRAM addresses without disassembler-generated relocation annotations [src/decompnet/rom/match_arm.py:1-8]().

### Key Functions

- **`thumb_bl_dest()`**: Decodes paired Thumb `bl` instructions to compute absolute branch targets [src/decompnet/rom/match.py:33-43]().
- **`arm_b_dest()`**: Decodes 32-bit ARM branch instructions (`b`, `bl`) [src/decompnet/rom/match_arm.py:45-53]().
- **`link()`**: Inspects ELF relocation sections (`R_ARM_ABS32`, `R_ARM_THM_CALL`, `R_ARM_CALL`, `R_ARM_JUMP24`), validates symbol references against the `SymbolTable`, handles function-local data definitions, and verifies structural equivalence against `ArmTarget` code bytes [src/decompnet/rom/match_arm.py:66-145]().

```mermaid
graph TD
    A["ArmTarget and ELF Object"] --> B["link() Entry"]
    B --> C["Locate Function Symbol in ELF"]
    C --> D["Iterate Relocation Sections"]
    D --> E{"Relocation Type?"}
    E -- R_ARM_ABS32 --> F["Check Pointer or Local Literal"]
    E -- R_ARM_THM_CALL --> G["Decode thumb_bl_dest"]
    E -- R_ARM_CALL --> H["Decode arm_b_dest"]
    F --> I["Verify Target Address / Symbol"]
    G --> I
    H --> I
    I --> J{"Valid Match?"}
    J -- Yes --> K["Link Success"]
    J -- No --> L["Record Problem String"]

    sub_sec["Sources: src/decompnet/rom/match_arm.py:26-145"]
```
Sources: `src/decompnet/rom/match_arm.py:26-145`

---

## Fork Judge Tests and Validation

Test suites like `tests/test_fork_judge.py` and `tests/test_rom_data.py` define the criteria for what constitutes a valid match in a decompilation fork environment [tests/test_fork_judge.py:1-8](), [tests/test_rom_data.py:1-8]().

### Validation Rules and Edge Cases

- **Literal Placement and Naming**: Original assembly splits carry distinct literal labels (e.g., `lbl_80012348`) placed at fixed section positions, while compilers generate local literals [tests/test_fork_judge.py:1-8](). Candidate functions with differently placed or named literals match successfully as long as their evaluated values are identical [tests/test_fork_judge.py:117-123]().
- **Resubmission Safety**: Resubmitting an already matched function is permitted and returns confirmation without triggering regression rejections [tests/test_fork_judge.py:125-128]().
- **Constant Precision**: Minor floating-point or integer constant discrepancies (e.g., changing `1.1` to `1.2`) fail validation and keep the function status as `open` [tests/test_fork_judge.py:131-137]().
- **Database Synchronization**: Stale match records in SQLite are overridden by source tree analysis; edits that break the build are automatically reverted [tests/test_fork_judge.py:150-173]().

```mermaid
graph TD
    A["Agent Submits Source Code"] --> B["Compile via Toolchain"]
    B --> C["Link Object against RomTarget"]
    C --> D{"Byte-for-Byte Match?"}
    D -- Yes --> E["Update Function Status to matched"]
    D -- No --> F["Generate Problem Feedback & Keep open"]
    E --> G["Sync Fork Object Progress"]
    F --> G

    sub_sec["Sources: tests/test_fork_judge.py:117-173, tests/test_rom_data.py:138-148"]
```
Sources: `tests/test_fork_judge.py:117-173`, `tests/test_rom_data.py:138-148`

---

# Page: Rebuildable Export

# Rebuildable Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [projects/demo-gba/build.py](projects/demo-gba/build.py)
- [projects/demo-gba/crt0.s](projects/demo-gba/crt0.s)
- [projects/demo-gba/gbart.c](projects/demo-gba/gbart.c)
- [projects/demo-gba/rom.ld](projects/demo-gba/rom.ld)
- [src/decompnet/forks/ghidra.py](src/decompnet/forks/ghidra.py)
- [src/decompnet/rom/export.py](src/decompnet/rom/export.py)
- [src/decompnet/rom/export_build.py](src/decompnet/rom/export_build.py)
- [src/decompnet/rom/export_gba.py](src/decompnet/rom/export_gba.py)
- [src/decompnet/rom/export_gba_build.py](src/decompnet/rom/export_gba_build.py)
- [tests/test_export.py](tests/test_export.py)
- [tests/test_gba.py](tests/test_gba.py)

</details>



This page details the rebuildable export subsystem implemented in `src/decompnet/rom/export.py`, `src/decompnet/rom/export_build.py`, `src/decompnet/rom/export_gba.py`, and `src/decompnet/rom/export_gba.py` `export_gba_build.py`. The subsystem transforms an internal ROM project managed by `RomNetwork` into a standalone, standard decompilation project tree (`splat`-based for MIPS architectures like N64, PSX, and PS2; `pret`-style for Game Boy Advance). These exported trees rebuild byte-for-byte identically against the original binary and allow continuous development outside of `decomp.wtf`.

---

## 1. Export Pipeline Overview

The export pipeline extracts state from the SQLite database (`RomNetwork`), re-runs project splitters with updated symbol tables, exports headers and matched C source files, and packages a self-contained build script (`build.py`) alongside configuration files (`build.json`, `splat.yaml`).

```mermaid
graph TD
    subgraph "Code Entity Space"
        RN["RomNetwork"] --> ER["export_rom (src/decompnet/rom/export.py:92)"]
        RN --> EG["export_gba (src/decompnet/rom/export_gba.py:25)"]
        ER --> SL["_symbol_lines (src/decompnet/rom/export.py:60)"]
        ER --> EB["export_build.py template"]
        EG --> GB["export_gba_build.py template"]
        EB --> BO["build_objects (src/decompnet/rom/export_build.py:132)"]
        GB --> GBO["build_objects (src/decompnet/rom/export_gba_build.py:128)"]
    end
    
    style RN fill:none,stroke:#333,stroke-width:2px
    style ER fill:none,stroke:#333,stroke-width:2px
    style EG fill:none,stroke:#333,stroke-width:2px
```
*Diagram 1: Export orchestration mapping project state from `RomNetwork` to standalone build wrappers.*

Sources: `[src/decompnet/rom/export.py:60-125](), [src/decompnet/rom/export_gba.py:25-84]()`

---

## 2. MIPS Export Implementation (`export.py` & `export_build.py`)

For MIPS architectures (N64, PlayStation 1, PlayStation 2), `export_rom()` generates a directory containing a `splat.yaml` configuration, a `symbol_addrs.txt` file populated with project-derived function and data labels, individual C source files under `src/`, and a customized `build.py` derived from `export_build.py`.

### Key Functions and Data Flow
*   `_first_address(path: Path)`: Scans splat-generated assembly files to extract the ROM offset and VRAM address of the first instruction or data word `[src/decompnet/rom/export.py:48-57]()`.
*   `_symbol_lines(net, proj)`: Queries `RomNetwork` for all functions and named symbols, formatting them into `symbol_addrs.txt` entries so that `splat` applies the project's exact naming schema during re-splitting `[src/decompnet/rom/export.py:60-71]()`.
*   `export_rom(net, slug, out, log)`: Orchestrates the export directory wipe, splat re-execution, header extraction (`include/common.h`), and validation build `[src/decompnet/rom/export.py:92-180]()`.
*   `trim(path: Path)`: Shrinks a compiled object's code section to the exact end of its function. Period assemblers pad sections to 16-byte boundaries; since exported projects place every function at its own address, removing trailing padding prevents overlap with subsequent functions `[src/decompnet/rom/export_build.py:103-130]()`.

```mermaid
graph TD
    subgraph "Object Trimming Flow"
        ELF["ELFFile (elftools)"] --> FS["_function_symbols (src/decompnet/elfobj.py)"]
        FS --> ES["Calculate Max End Offset"]
        ES --> CH["Check Tail Padding & Relocations"]
        CH --> PK["struct.pack_into Section Header Size"]
    end
    
    style ELF fill:none,stroke:#333,stroke-width:2px
    style PK fill:none,stroke:#333,stroke-width:2px
```
*Diagram 2: Section size adjustment in `trim()` to prevent inter-function padding collisions.*

Sources: `[src/decompnet/rom/export.py:48-125](), [src/decompnet/rom/export_build.py:103-130]()`

---

## 3. Game Boy Advance Export (`export_gba.py` & `export_gba_build.py`)

Game Boy Advance projects use `export_gba()` to produce a `pret`-style repository layout. Instead of `splat`, GBA export relies on `luvdis` and `agbcc`.

### Key Mechanisms
*   `export_gba(net, slug, out, log)`: Compiles a manifest of all functions, verifies matched C sources against `agbcc` via `_check_c()`, writes out `functions.cfg`, and constructs `build.json` `[src/decompnet/rom/export_gba.py:25-84]()`.
*   `_check_c(net, proj, row, thumb, units, f)`: Validates whether a matched function can be successfully emitted as C. It verifies that the function starts on a word-aligned boundary, compiles cleanly, links via `match_arm.link()`, and maps its local data correctly `[src/decompnet/rom/export_gba.py:86-105]()`.
*   `export_gba_build.py`: Placed as `build.py` in the exported tree. It invokes `_luvdis` to regenerate assembly pieces from `baserom.gba`, assembles unmatched assembly pieces, compiles C files with `agbcc`, and trims generated objects (`trim()`) before linking `[src/decompnet/rom/export_gba_build.py:60-151]()`.

Sources: `[src/decompnet/rom/export_gba.py:25-105](), [src/decompnet/rom/export_gba_build.py:60-151]()`

---

## 4. Standalone Build and Verification

Exported projects are designed to operate independently of the running `decomp.wtf` server instance. Each exported tree contains:
1.  `build.py`: The build orchestrator script (`export_build.py` or `export_gba_build.py`).
2.  `build.json`: Platform metadata, hashes, compiler configuration, and function lists.
3.  `src/`: Decompiled C source files organized by segment or function name.
4.  `.gitignore`: Excludes build artifacts, intermediate assembly folders (`asm/`), and base ROM images (`baserom.*`).

When a user executes `python build.py`, the script verifies the SHA-1 checksum of the base ROM copy, generates missing assembly files from the original binary, compiles updated C sources using pinned compiler binaries fetched via `decompnet.toolchains`, links objects, and outputs a binary verified byte-for-byte against the original.

Sources: `[src/decompnet/rom/export_build.py:1-60](), [src/decompnet/rom/export_gba_build.py:1-59]()`

---

## 5. Demo Project Templates (`projects/`)

The repository includes synthetic demo project templates under the `projects/` directory (`demo-n64`, `demo-psx`, `demo-ps2`, `demo-gba`, `demo-rom`, `zlib-n64`). These fixtures contain complete, compilable mini-games and libraries with custom linker scripts (`rom.ld`), startup code (`crt0.s`), and runtime helpers (`gbart.c`).

They serve dual purposes:
*   **End-to-End Testing**: The pytest suite (`tests/test_export.py`, `tests/test_gba.py`) automatically compiles these demos, ingests them into a `RomNetwork`, simulates agent matching, exports them as rebuildable trees, and asserts byte-for-byte reproduction from a clean clone.
*   **User Onboarding**: They provide fully functional reference structures for testing export capabilities across diverse architectures (MIPS and ARM/Thumb).

Sources: `[tests/test_export.py:1-115](), [tests/test_gba.py:1-136](), [projects/demo-gba/build.py:1-60]()`

---

# Page: Toolchains and Compilers

# Toolchains and Compilers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/decompnet/compiler.py](src/decompnet/compiler.py)
- [src/decompnet/project.py](src/decompnet/project.py)
- [src/decompnet/toolchains.py](src/decompnet/toolchains.py)
- [src/decompnet/toolchains.toml](src/decompnet/toolchains.toml)
- [src/decompnet/upstream.py](src/decompnet/upstream.py)
- [src/decompnet/wsl.py](src/decompnet/wsl.py)
- [tests/test_toolchains.py](tests/test_toolchains.py)
- [tests/test_wsl.py](tests/test_wsl.py)
- [tests/test_wsl_windows.py](tests/test_wsl_windows.py)

</details>



## Purpose and Scope

Section 3.4 covers the toolchain management, compilation sandboxing, cross-platform bridging, and upstream export mechanisms in `decompnet`. This subsystem is responsible for fetching, validating, and isolating historical retro-game compilers (such as `mwcc`, `agbcc`, `gcc-2.7.2-kmc`, `ido-7.1`, and `ee-gcc-2.96`), running untrusted C code safely via `compiler.py`, bridging Linux-only toolchains on Windows using WSL 2, and exporting verified matched code back to upstream repositories.

Sources: `[src/decompnet/toolchains.py:1-81]()`, `[src/decompnet/compiler.py:1-65]`, `[src/decompnet/wsl.py:1-35]()`

---

## 1. Toolchain Registry and Installer (`toolchains.toml` & `toolchains.py`)

Toolchains are defined in a centralized TOML registry (`[src/decompnet/toolchains.toml:1-137]()`) and managed via `[src/decompnet/toolchains.py:1-179]()`. Each toolchain entry defines its upstream sources, license type (e.g., MIT, GPL, or `proprietary`), target platform/architecture, and pinned SHA-256 checksums for individual distribution parts.

### Data Model and Classes

- `Toolchain`: A data class defined in `[src/decompnet/toolchains.py:39-81]()` representing a compiler, runtime, or utility tool. It tracks properties like `id`, `name`, `license`, `cc`, `flags`, `requires`, and `parts`.
- `ToolchainError`: A custom `RuntimeError` exception used for registry lookup failures, checksum mismatches, and license rejections `[src/decompnet/toolchains.py:35-37]()`.

### Platform Resolution and Installation Flow

The installer determines the host machine environment via `current_platform()` (`[src/decompnet/toolchains.py:82-89]()`), which normalizes operating systems and CPU architectures into standard strings like `linux-x86_64`, `macos-arm64`, or `windows-x86_64`. For ARM-based hosts, `unsupported_cpu()` explicitly intercepts compilation attempts, as historical compilers are strictly x86 binaries `[src/decompnet/toolchains.py:91-99]()`.

```mermaid
graph TD
    A["User Install Request"] --> B["toolchains.registry()"]
    B --> C["Toolchain.supported Check"]
    C -->|Unsupported CPU| D["Raise ToolchainError"]
    C -->|Supported| E["_download Archive"]
    E --> F["Compute SHA-256 Checksum"]
    F -->|Mismatch| G["Raise Checksum Error"]
    F -->|Match| H["Extract Archive"]
    H --> I["Write .decompnet-toolchain.json Manifest"]

    sub5["Sources: src/decompnet/toolchains.py"]
    style sub5 fill:none,stroke:none
```
Sources: `[src/decompnet/toolchains.py:39-179]()`, `[src/decompnet/toolchains.toml:1-137]()`

---

## 2. Sandboxed Compiler Execution (`compiler.py` & `project.py`)

To prevent hostile or malformed AI agent submissions from compromising the coordinator, all compilation runs inside a strict security sandbox managed by `[src/decompnet/compiler.py:1-148]()`.

### Security Checks and Restrictions

Before code is dispatched to any compiler, `check_source()` parses and validates the C source text (`[src/decompnet/compiler.py:42-52]()`):
- Enforces a maximum source length via `MAX_SOURCE_BYTES` (`[src/decompnet/compiler.py:20-20]()`).
- Rejects path traversal and dangerous include patterns (`[src/decompnet/compiler.py:45-47]()`).
- Bans inline assembly (`__asm__`), asm-include macros (`GLOBAL_ASM`, `INCLUDE_ASM`, `NON_MATCHING`), `.incbin`, section/naked attributes, pragmas, and system header includes (`[src/decompnet/compiler.py:27-34]`).

### Sandbox Isolation Modes

The `CompilerConfig` data class configures the execution environment (`[src/decompnet/compiler.py:54-65]()`). Depending on host capabilities and configuration settings, `_sandbox_mode()` selects one of four strategies (`[src/decompnet/compiler.py:73-79]`, `[src/decompnet/project.py:53-95]()`):
1. `bwrap`: Bubblewrap-based containerization providing a read-only root, private `/tmp`, and resource limits (`[src/decompnet/compiler.py:98-112]()`).
2. `docker`: Isolated Docker container execution with networking disabled (`[src/decompnet/compiler.py:93-97]()`).
3. `wsl`: Windows Subsystem for Linux bridging for 32-bit compilers on Windows hosts (`[src/decompnet/compiler.py:74-75]()`).
4. `none`: Direct subprocess execution fallback (protected by `prlimit` resource caps if available) (`[src/decompnet/compiler.py:88-90]()`).

```mermaid
graph TD
    A["compiler_compile_source()"] --> B["check_source()"]
    B -->|Rejected| C["Return CompileResult(ok=False)"]
    B -->|Passed| D["Temporary Work Directory"]
    D --> E["_sandbox_mode()"]
    E -->|bwrap| F["_wrap with bubblewrap & prlimit"]
    E -->|docker| G["docker run --network none"]
    E -->|wsl| H["wsl.run() Execution"]
    E -->|none| I["subprocess.run() with prlimit"]
    F & G & H & I --> J["Execute Compiler Binaries"]
    J --> K["Return CompileResult(ok, obj, log)"]

    sub6["Sources: src/decompnet/compiler.py, src/decompnet/project.py"]
    style sub6 fill:none,stroke:none
```
Sources: `[src/decompnet/compiler.py:1-148]`, `[src/decompnet/project.py:53-95]()`

---

## 3. Windows Subsystem for Linux (WSL) Bridging (`wsl.py`)

Historical compilers for N64 (`gcc-2.7.2-kmc`), PlayStation (`gcc-2.7.2-psx`), and PS2 (`ee-gcc-2.96`) are exclusively distributed as 32-bit Linux binaries. On Windows hosts, `[src/decompnet/wsl.py:1-154]()` implements a transparent bridge to execute these toolchains inside WSL 2.

### Architecture and Mechanics

- **Path Translation**: `wsl.path()` converts Windows absolute paths (e.g., `C:\Users\...`) into WSL-compatible mount paths (`/mnt/c/Users/...`) (`[src/decompnet/wsl.py:87-97]()`).
- **File ID Workarounds**: Windows drive file IDs do not map cleanly to 32-bit inode numbers expected by ancient Linux compilers, triggering "Value too large for defined data type" errors. To circumvent this, `wsl.run()` stages compilation inputs inside WSL's native Linux filesystem (`/tmp/decompnet-...`) before executing the build command and copying outputs back (`[src/decompnet/wsl.py:118-139]()`).
- **Script Dispatch**: Commands are written to temporary shell scripts (`decomp-wsl-*.sh`) and executed via `wsl -e sh`, avoiding command-line splitting ambiguities in `wsl.exe` (`[src/decompnet/wsl.py:120-148]()`).

Sources: `[src/decompnet/wsl.py:1-154]()`

---

## 4. Upstream Contribution Export (`upstream.py`)

Once functions are successfully matched by AI agents, `[src/decompnet/upstream.py:1-85]()` exports them back into a structured Git repository for upstream submission.

### Export Pipeline

1. **License and Notices**: Copies project license files (`LICENSE`, `COPYING`) and generates a structured `README.md` identifying reconstructions and lawful bases (`[src/decompnet/upstream.py:39-49]()`).
2. **Context Headers**: Writes out global (`context.h`) and unit-specific header snapshots under `context/` (`[src/decompnet/upstream.py:50-54]()`).
3. **Incremental Git Commits**: Queries the SQLite store for newly matched functions (`[src/decompnet/upstream.py:55-59]()`), writes each function into its corresponding unit path under `src/` with an attribution comment (`[src/decompnet/upstream.py:66-74]`), and commits it to the local Git repository using the agent as the author and the operator in the commit message (`[src/decompnet/upstream.py:77-83]()`).

Sources: `[src/decompnet/upstream.py:1-85]()`

---

# Page: Agents and Automation

# Agents and Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/decompnet/app/agents.py](src/decompnet/app/agents.py)
- [src/decompnet/app/tools.py](src/decompnet/app/tools.py)
- [src/decompnet/network.py](src/decompnet/network.py)
- [tests/test_app_server.py](tests/test_app_server.py)

</details>



## Purpose and Scope

The `decomp.wtf` system (packaged under `decompnet`) bridges the gap between binary machine code and clean, matching C source code by orchestrating artificial intelligence agents and automated heuristic routines. This page provides a high-level overview of how AI coding assistants and background algorithms interact with decompilation projects. 

The automation stack is split into four primary pillars:
1. **Agent Management and Sessions**: Spawning and supervising headless CLI agents or running managed API tool loops [src/decompnet/app/agents.py:1-11]()
2. **The MCP Tool Surface**: Exposing project inspection, compilation, and editing capabilities over the Model Context Protocol (MCP) [src/decompnet/app/tools.py:1-2]()
3. **Autopilot, Twins, and Permuter**: Non-agent background mechanics that propagate identical code, generate drafts, and automatically rewrite near-miss functions
4. **Agent Guides and Plugins**: Architecture-specific technical references and IDE/chat integrations

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Claude Code / Codex / Antigravity / opencode"] --> B["decompnet.app.agents.Manager"]
        C["DeepSeek / Ollama / OpenAI API"] --> D["decompnet.app.agents._run_api"]
    end
    
    subgraph "Coordination & Protocol Space"
        B --> E["decompnet.app.bridge.stdio_bridge"]
        D --> F["decompnet.app.tools.build_mcp"]
        E --> F
    end

    subgraph "Code Entity Space"
        F --> G["decompnet.network.Network.claim_function"]
        F --> H["decompnet.compiler.compile_source"]
        F --> I["decompnet.elfobj.extract_function"]
    end

    classDef default stroke:#000,fill:none;
```
Sources: `[src/decompnet/app/agents.py:1-11]`, `[src/decompnet/app/tools.py:1-2]`, `[src/decompnet/network.py:72-780]`

---

## 4.1 Agent Manager and Sessions

The `decompnet.app.agents` module implements the `Manager` and `Session` classes responsible for launching and supervising AI agents. Supported backends include dedicated CLI tools like Claude Code, OpenAI Codex, Google Antigravity CLI (`agy`), and `opencode`, as well as generic LLMs accessed via direct API keys (DeepSeek, OpenRouter, local Ollama, or OpenAI-compatible endpoints) [src/decompnet/app/agents.py:3-67](). 

CLI agents operate headless inside isolated working directories, communicating exclusively through the MCP bridge. Because command-line length limits can truncate long system prompts and architecture guides, session prompts are fed securely via standard input (`stdin`) [src/decompnet/app/agents.py:9-11](). For API-backed models, a built-in Python tool loop handles tool execution iteratively until functions match or session bounds are reached [src/decompnet/app/agents.py:5-7]().

For deep technical details on session lifecycle management, stream-JSON output parsing, cost tracking, and token window budgeting, see [Agent Manager and Sessions](#4.1).

Sources: `[src/decompnet/app/agents.py:1-1111]`, `[tests/test_app_server.py:85-126]`

---

## 4.2 MCP Tool Surface

The Model Context Protocol (MCP) tool surface defined in `decompnet.app.tools` provides the secure interface through which agents query the project state and modify source files [src/decompnet/app/tools.py:1-2](). Built on top of the `mcp` server library, `build_mcp()` registers targeted tools that allow agents to claim functions, invoke the compiler toolchain, diff output objects, edit shared headers, rename symbols, split functions, and consult platform-specific architectural guides [src/decompnet/app/tools.py:1-38]().

```mermaid
graph TD
    subgraph "MCP Client"
        J["Agent Tool Call"]
    end

    subgraph "decompnet.app.tools"
        K["decompnet.app.tools.build_mcp"] --> L["claim_function"]
        K --> M["compile_and_diff"]
        K --> N["edit_context"]
        K --> O["rename_symbol"]
        K --> P["guide"]
    end

    subgraph "Core Engine"
        M --> Q["decompnet.compiler.compile_source"]
        L --> R["decompnet.network.Network"]
    end

    classDef default stroke:#000,fill:none;
```
Sources: `[src/decompnet/app/tools.py:1-40]`, `[src/decompnet/network.py:72-150]`

For full details on tool schemas, the standard-IO bridge (`bridge.py`), client configuration generation (`connect.py`), and chat integrations, see [MCP Tool Surface](#4.2).

Sources: `[src/decompnet/app/tools.py:1-395]`

---

## 4.3 Autopilot, Twins and Permuter

Not all matching requires active LLM reasoning. The automation subsystem features specialized non-agent algorithms designed to tackle repetitive or formulaic decompilation tasks programmatically:
- **Twins (`twins.py`)**: Automatically propagates identical machine code matches across functions that share identical binary contents within a project.
- **Drafts and Seeds (`forks/drafts.py`, `seeds.py`)**: Generates preliminary C drafts using tools like `m2c` or Ghidra export scripts to give agents a viable starting point.
- **Permuter (`permuter.py`, `app/permute.py`)**: Performs automated local rewrites (reordering statements, swapping operands, adjusting register assignments) on near-miss functions to achieve byte-identical output without human or LLM intervention.

For deep technical details on heuristic matching pipelines and automated code rewriting, see [Autopilot, Twins and Permuter](#4.3).

Sources: `[src/decompnet/network.py:29-46]`, `[src/decompnet/app/tools.py:18-40]`

---

## 4.4 Agent Guides and Claude Plugin

To ensure agents understand game architecture quirks, compiler specificities, and calling conventions, `decomp.wtf` ships with a comprehensive set of Markdown instruction files under `src/decompnet/app/guide/` [src/decompnet/app/tools.py:18-40](). These documents cover platforms such as PowerPC (GameCube/Wii), MIPS (N64/PSX/PS2), ARM (GBA/DS), x86, Metrowerks CodeWarrior (`mwcc`), `agbcc`, C++ name mangling, and `objdiff` usage. They are served dynamically to agents via the `guide` tool [src/decompnet/app/tools.py:18-40](). Additionally, the `plugins/decomp-wtf` directory houses the official Claude Code plugin manifest and marketplace distribution configurations.

For complete guide texts, architectural breakdowns, and plugin setup instructions, see [Agent Guides and Claude Plugin](#4.4).

Sources: `[src/decompnet/app/tools.py:18-48]`

---

# Page: Agent Manager and Sessions

# Agent Manager and Sessions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/decompnet/app/agents.py](src/decompnet/app/agents.py)
- [src/decompnet/app/bridge.py](src/decompnet/app/bridge.py)
- [src/decompnet/app/tools.py](src/decompnet/app/tools.py)
- [src/decompnet/network.py](src/decompnet/network.py)
- [tests/test_agents.py](tests/test_agents.py)
- [tests/test_app_server.py](tests/test_app_server.py)
- [tests/test_bridge.py](tests/test_bridge.py)
- [tests/test_endpoints.py](tests/test_endpoints.py)

</details>



## Purpose and Scope
This page details the implementation of `src/decompnet/app/agents.py`, which coordinates automated and interactive AI agents working on binary decompilation tasks [src/decompnet/app/agents.py:1-11](). It covers CLI agent spawning (Claude Code, Codex, Antigravity CLI, OpenCode) [src/decompnet/app/agents.py:3-7](), stream-JSON telemetry parsing [src/decompnet/app/agents.py:7](), token and session cost tracking, and the built-in OpenAI-compatible API agent tool loop [src/decompnet/app/agents.py:6-7]().

---

## 1. Agent Kinds and Registry Configuration
The agent system defines supported CLI agents and API providers through the `Kind` dataclass and global registries [src/decompnet/app/agents.py:39-67]().

```mermaid
graph TD
    subgraph "Natural Language Space"
    A["Claude Code CLI"] -->|Spawns via| B["Kind Registry"]
    C["OpenAI Codex"] -->|Spawns via| B
    D["Antigravity CLI"] -->|Spawns via| B
    E["OpenCode AI"] -->|Spawns via| B
    F["Direct API / Ollama"] -->|Drives via| G["Built-in API Loop"]
    end

    subgraph "Code Entity Space"
    B --> H["KINDS dictionary in src/decompnet/app/agents.py:50-67"]
    G --> I["Manager._run_api in src/decompnet/app/agents.py"]
    H --> J["Kind dataclass in src/decompnet/app/agents.py:39-48"]
    end

    classDef default stroke:#000,fill:#fff;
```
*Diagram 1: Agent integration pathways bridging high-level agent models to internal Python classes.*

Sources: `[src/decompnet/app/agents.py:39-80]()`, `[src/decompnet/app/agents.py:100-115]()`

### Supported Kinds and Aliases
- **Claude Code** (`claude`): Headless Anthropic agent [src/decompnet/app/agents.py:51-54]().
- **Codex CLI** (`codex`): OpenAI code assistant [src/decompnet/app/agents.py:55-57]().
- **Antigravity CLI** (`antigravity`, aliased from `gemini` / `agy`): Google's CLI tool [src/decompnet/app/agents.py:58-61,78-80](). Uses strict tool permissions via `AGY_ALLOW = "mcp(decomp/*)"` [src/decompnet/app/agents.py:85]().
- **OpenCode** (`opencode`): Provider-agnostic engine [src/decompnet/app/agents.py:62-64]().
- **API Key** (`api`): Built-in runner connecting directly to DeepSeek, OpenRouter, Ollama, LM Studio, or custom OpenAI-compatible endpoints [src/decompnet/app/agents.py:65-77]().

---

## 2. Manager and Session Spawning
The `Manager` class handles concurrency, workspace initialization, and process lifecycles for active workers. Each session is limited to a fixed number of functions (`PER_SESSION = 2`) to ensure a clean prompt context and prevent state drift [src/decompnet/app/agents.py:87-89]().

```mermaid
graph TD
    subgraph "Execution Control Flow"
    S["Manager.start()"] --> W["Manager._prepare()"]
    W --> C["Manager._command()"]
    C -->|CLI Process| P["subprocess.Popen()"]
    C -->|API Provider| API["Manager._run_api()"]
    P --> STDIN["Stdin Prompt Stream"]
    P --> STDOUT["Stdout Stream-JSON"]
    end

    classDef default stroke:#000,fill:#fff;
```
*Diagram 2: Spawning control flow mapping manager actions to process execution.*

### Stdin Prompt Delivery
Prompts and instructions are passed exclusively via standard input (`stdin`) rather than command-line arguments [src/decompnet/app/agents.py:9-10]() to avoid command-line length limitations (especially on Windows where command lines are capped) [src/decompnet/app/agents.py:9-10]() and to protect against argument injection vulnerabilities.

Sources: `[src/decompnet/app/agents.py:87-144]()`, `[tests/test_agents.py:72-94]()`

---

## 3. Stream-JSON Parsing and Feed Integration
As CLI processes run, their stdout is parsed line-by-line into structured events for the web GUI live feed.

```python
def parse_line(kind: str, line: str, state: dict | None = None) -> list[tuple[str, str]]:
    ...
```
*Parsing raw output strings from diverse CLI tool output schemas [src/decompnet/app/agents.py:7]().*

- **Claude / Codex / OpenCode**: JSON event streams are inspected for assistant tool use and text responses [tests/test_app_server.py:85-96]() (e.g., `tool_use`, `mcp_tool_call`).
- **Antigravity**: Step updates (`step_update`) with state flags (`ACTIVE`, `DONE`) and tool parameters are translated into uniform tuples [tests/test_agents.py:12-35]().
- **Error Filtering**: `clean_stderr()` strips non-actionable logs and extracts core error messages (such as quota exhaustion or authentication failures) [tests/test_agents.py:44-58]().

Sources: `[src/decompnet/app/agents.py:1-11]()`, `[tests/test_agents.py:12-58]()`, `[tests/test_app_server.py:85-96]()`

---

## 4. Built-in API Agent Tool Loop
When agents are configured via direct API keys or local endpoints (Ollama, LM Studio), `decomp.wtf` bypasses external CLI executables and runs a native Python tool loop (`_run_api`).

- **Authentication & Headers**: Injects Bearer authorization tokens and points requests to the configured `base_url` [tests/test_app_server.py:111-120]().
- **Context Fitting**: Automatically tracks message payload sizes against the endpoint's configured context token limit.
- **Tool Execution**: Directly invokes MCP tools mapped in `src/decompnet/app/tools.py` during iterative LLM tool-calling turns until a match is reached or limits are exhausted [tests/test_app_server.py:99-125]().

Sources: `[src/decompnet/app/agents.py:65-77]`, `[tests/test_app_server.py:99-125]()`

---

# Page: MCP Tool Surface

# MCP Tool Surface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/decompnet/app/agents.py](src/decompnet/app/agents.py)
- [src/decompnet/app/bridge.py](src/decompnet/app/bridge.py)
- [src/decompnet/app/chat.py](src/decompnet/app/chat.py)
- [src/decompnet/app/connect.py](src/decompnet/app/connect.py)
- [src/decompnet/app/tools.py](src/decompnet/app/tools.py)
- [src/decompnet/forks/drafts.py](src/decompnet/forks/drafts.py)
- [src/decompnet/network.py](src/decompnet/network.py)
- [tests/test_agents.py](tests/test_agents.py)
- [tests/test_app_server.py](tests/test_app_server.py)
- [tests/test_bridge.py](tests/test_bridge.py)
- [tests/test_ds.py](tests/test_ds.py)
- [tests/test_gc.py](tests/test_gc.py)

</details>



The MCP Tool Surface layer of `decompnet` (`decomp.wtf`) serves as the primary interface through which local and API-driven AI agents interact with game binary analysis, function claiming, compilation, and differential debugging. Implemented primarily via the Model Context Protocol (MCP), this layer exposes a structured catalog of tools (`tools.py`), bridges standard input/output streams to local background services (`bridge.py`), handles automated CLI client configuration (`connect.py`), and provides a high-level orchestration interface for conversational agent chat sessions (`chat.py`).

---

## 1. The Tool Catalog (`tools.py`)

The tool catalog defined in `src/decompnet/app/tools.py` exposes granular functional primitives to AI agents. These tools are categorized into workflow guides, analysis primitives, and mutation operations operating on specific ROM projects or public decompilation forks.

### Core Tool Definitions and Guides
The system initializes MCP tool definitions alongside an extensive set of architecture and domain-specific guides (`GUIDES`, `PLATFORM_GUIDES`) that help agents reason about assembly, calling conventions, and matching strategies [src/decompnet/app/tools.py:18-48](). 

The prompt templates `WORK_PROMPT` and `FORK_PROMPT` establish behavioral constraints for agents connecting to the MCP endpoint [src/decompnet/app/tools.py:58-110](). Key tools exposed to worker agents include:
* `claim_function`: Leases functions based on specific prioritization strategies (e.g., `easiest`, `finish`, `closest`, `hardest`, `random`).
* `compile_and_diff`: Compiles provided C source code against target architectures and returns exact mismatch diff metrics (comparing instructions, registers, stack layouts, and control flow).
* `edit_context`: Mutates shared project context files (such as `context.h`) to declare prototypes, types, and data structures.
* `rename_symbol`: Updates symbol names across project symbol tables and source mappings.
* `split_function`: Splits automated units or source files when dealing with complex multi-function control blocks.
* `notes` / `add_note`: Records persistent observations regarding compiler quirks or calling conventions for subsequent agent sessions.
* `find_similar`: Queries vector or structural similarity engines to locate previously matched functions that can serve as templates.
* `guide`: Serves architectural and procedural documentation on-demand.

```mermaid
graph TD
subgraph Natural_Language_Space ["Natural Language Space"]
    NL_Agent["AI Agent Context & Prompts\nWORK_PROMPT / FORK_PROMPT"]
    NL_Guide["Architecture & Workflow Guides\nguide(topic)"]
end
subgraph Code_Entity_Space ["Code Entity Space"]
    T_Claim["tools.py: claim_function()"]
    T_Compile["tools.py: compile_and_diff()"]
    T_Context["tools.py: edit_context()"]
    T_Symbol["tools.py: rename_symbol()"]
end
NL_Agent --> NL_Guide
NL_Agent --> T_Claim
T_Claim --> T_Compile
T_Compile --> T_Context
T_Context --> T_Symbol
```
Sources: `src/decompnet/app/tools.py:18-110]()`

---

## 2. Stdio Bridge (`bridge.py`)

The stdio bridge (`src/decompnet/app/bridge.py`) implements the `decomp mcp` command [src/decompnet/app/bridge.py:1-13](). It acts as a lightweight intermediate relay that allows host-installed agent environments (such as Claude Code, Codex, Antigravity CLI, or OpenCode) to interact with a background instance of `decomp.wtf`.

### Implementation and Lifecycle
* **App Startup (`ensure_app`)**: Checks for a running server instance via `server.json`. If inactive, it spawns `decomp.wtf` in the background as a detached process and polls the local port until ready [src/decompnet/app/bridge.py:42-60]().
* **Token Minting (`mint`)**: Requests a dedicated bearer token from the local application server using cookie-secured administrative credentials [src/decompnet/app/bridge.py:62-72]().
* **Tool Proxying (`proxy`)**: Establishes an asynchronous Streamable HTTP client connection to the local app's `/mcp` route, transparently proxying tool execution requests over standard I/O [src/decompnet/app/bridge.py:74-153]().

```mermaid
graph TD
subgraph Natural_Language_Space ["Agent Process Space"]
    Agent_Process["Claude Code / Codex / Antigravity CLI / OpenCode"]
end
subgraph Code_Entity_Space ["Bridge and Server Engine"]
    Bridge_Cmd["bridge.py: bridge_command()"]
    Ensure_App["bridge.py: ensure_app()"]
    Proxy_Loop["bridge.py: proxy()"]
    Server_App["server.py: streamable_http_app()"]
end
Agent_Process --> Bridge_Cmd
Bridge_Cmd --> Ensure_App
Ensure_App --> Proxy_Loop
Proxy_Loop --> Server_App
```
Sources: `src/decompnet/app/bridge.py:42-124]`, `src/decompnet/app/connect.py:21-25]()`

---

## 3. Client Configuration Writing (`connect.py`)

The module `src/decompnet/app/connect.py` automates the registration of `decomp mcp` with supported agent binaries [src/decompnet/app/connect.py:1-6]().

### Configuration Routines
* **Command Generation (`commands`)**: Formats CLI configuration arguments for tools like Claude Code (`claude mcp add`), Codex, and Antigravity CLI (`agy mcp add`), injecting required environment variables such as `DECOMP_AGENT_NAME` [src/decompnet/app/connect.py:38-50]() llamar.
* **OpenCode Configuration (`_opencode_config`)**: Directly updates JSON configuration files located under XDG paths (`~/.config/opencode/opencode.json`) to incorporate local transport definitions [src/decompnet/app/connect.py:33-36]().
* **Connection Execution (`connect`)**: Validates binary installation via `_which()`, removes stale registrations, and executes CLI configuration commands or writes JSON configurations atomically [src/decompnet/app/connect.py:80-105]().

Sources: `src/decompnet/app/connect.py:1-105]()`

---

## 4. Chat and Orchestration Layer (`chat.py`)

The chat module (`src/decompnet/app/chat.py`) implements high-level orchestration tools designed for the primary conversational agent interfacing with the human operator [src/decompnet/app/chat.py:1-5]().

### High-Level Capabilities
Unlike worker agents restricted strictly to compilation and code-matching loops, the chat agent possesses administrative control over the application state:
* `list_projects`: Enumerates active decompilation projects and computes overall percentage metrics.
* `open_project`: Switches the active working context to a designated slug.
* `import_game`: Triggers ROM ingestion pipelines, enforces legal ownership confirmation checks (`own_copy`), and initializes background autopilot jobs for machine-generated drafts [src/decompnet/app/chat.py:102-133]().
* `open_gui`: Signals the web interface to display real-time status changes.

Sources: `src/decompnet/app/chat.py:1-138]`, `src/decompnet/app/tools.py:51-80]()`

---

# Page: Autopilot, Twins and Permuter

# Autopilot, Twins and Permuter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/decompnet/app/permute.py](src/decompnet/app/permute.py)
- [src/decompnet/app/twins.py](src/decompnet/app/twins.py)
- [src/decompnet/permuter.py](src/decompnet/permuter.py)
- [src/decompnet/seeds.py](src/decompnet/seeds.py)
- [tests/test_speed.py](tests/test_speed.py)

</details>



## Purpose and Scope
This page details the automated matching subsystems within `decompnet`: identical-code propagation via `twins.py`, machine-generated C drafts via `seeds.py` and `m2c`, and background near-miss rewriting via `permuter.py` and `app/permute.py`. These components operate without live AI agent intervention, saving tokens and compute by resolving duplicate functions, bootstrapping analysis with decompiler drafts, and optimizing near-miss functions into exact binary matches.

Sources: `src/decompnet/app/twins.py:1-14`, `src/decompnet/seeds.py:1-8`, `src/decompnet/app/permute.py:1-11` [src/decompnet/app/twins.py:1-14](), [src/decompnet/seeds.py:1-8](), [src/decompnet/app/permute.py:1-11]()

---

## 1. Twins: Identical-Code Propagation

Games frequently contain identical functions compiled from the same source code (e.g., duplicated minigame modules, inlined libraries, or shared SDK routines). When one instance of a function is successfully matched by an agent or autopilot, its C source code can be automatically propagated to all identical instances ("twins") by adjusting relocation symbol references.

### Fingerprint Representation and Masking
Functions are indexed using a `Print` dataclass (`[src/decompnet/app/twins.py:44-51]()`) which stores a cryptographic hash (`key`) of the masked machine code, the sequence of relocation references (`refs`), function size, and ROM VRAM addresses (`addrs`). 

Masking (`[src/decompnet/app/twins.py:54-61](), [src/decompnet/app/twins.py:64-67]()`) zeroes out immediate values and relocation payloads that vary by address or linkage while preserving instruction opcodes and structure. Object file fingerprints are generated via `object_prints()` (`[src/decompnet/app/twins.py:70-111]()`), while ROM functions are fingerprinted using `rom_print()` (`[src/decompnet/app/twins.py:114-120]()`).

### Relocation Renaming and Propagation
When propagating a matched function to a twin, `rom_renames()` (`[src/decompnet/app/twins.py:123-141]()`) inspects the target source code and matches relocation addresses to their nearest C symbols or globals. This maps labels from the source function (e.g., `fn_1_3F7C`) to the twin's address-specific symbols (e.g., `fn_1_A2C0`). 

To prevent redundant compile loops, unmatched twins are subject to a time-to-live cache (`MISS_TTL`, `[src/decompnet/app/twins.py:37-40]()`), ensuring that failed attempts are not re-evaluated until their underlying code or header dependencies change.

```mermaid
graph TD
    A["RomNetwork"] -->|"import_rom"| B["object_prints"]
    B -->|"Extract Code & Relocs"| C["Print"]
    C -->|"Mask Relocations"| D["rom_print"]
    D -->|"Match Event"| E["rom_renames"]
    E -->|"Propagate C Source"| F["Twin Function Match"]

    subclass SourceSpace
        style A fill:none,stroke:none
        style B fill:none,stroke:none
        style C fill:none,stroke:none
    end
    subclass CodeEntitySpace
        style D fill:none,stroke:none
        style E fill:none,stroke:none
        style F fill:none,stroke:none
    end
```
*Figure 1: Twins propagation pipeline mapping raw ROM structures to propagated C matches.*

Sources: `src/decompnet/app/twins.py:44-141`, `src/decompnet/app/twins.py:37-40` [src/decompnet/app/twins.py:44-141](), [src/decompnet/app/twins.py:37-40]()

---

## 2. Machine-Generated Drafts and Seeds (`m2c`)

To prevent agents from starting decompilation from raw assembly, `seeds.py` coordinates external decompiler drafts using `m2c` (`[src/decompnet/seeds.py:1-7]()`). 

### Toolchain Target Mapping
The module maps toolchain identifiers to `m2c` target triples via `M2C_TARGETS` (`[src/decompnet/seeds.py:20-28]()`):

| Toolchain ID | `m2c` Target Triple | Architecture |
| :--- | :--- | :--- |
| `gcc-2.7.2-kmc` | `mips-gcc-c` | MIPS (Big Endian) |
| `ee-gcc-2.96` | `mipsee-gcc-c` | MIPS (Emotion Engine) |
| `ido-7.1` / `ido-5.3` | `mips-ido-c` | MIPS (IDT/SGI) |
| `gcc-2.7.2-psx` / `gcc-2.8.1-psx` | `mipsel-gcc-c` | MIPS (PlayStation) |
| `agbcc` | `gba-gcc-c` | ARM (Thumb/GBA) |

### Assembly Reconstruction and Invocation
`gnu_asm()` (`[src/decompnet/seeds.py:53-72]()`) disassembles target function binaries using Capstone (`[src/decompnet/seeds.py:55]()`), normalizes branch targets into local assembly labels (`.L<name>_<offset>`), and injects pseudo-directives (`.set noat`, `glabel`). 

`run_m2c()` (`[src/decompnet/seeds.py:95-126]()`) executes the isolated `m2c` binary within a temporary directory (`[src/decompnet/seeds.py:105]()`), supplying any active project header context via `_context_for_m2c()` (`[src/decompnet/seeds.py:75-77]()`) and fallback unknown type macros (`M2C_MACROS`, `[src/decompnet/seeds.py:31-44]()`).

Sources: `src/decompnet/seeds.py:1-126` [src/decompnet/seeds.py:1-126]()

---

## 3. The Permuter and Near-Miss Rewriting

When a function reaches a near-miss state (typically within 6% instruction difference, defined by `NEAR = 0.06` in `[src/decompnet/app/permute.py:26]()`), the background permuter takes over to resolve register allocation and statement ordering discrepancies without consuming agent turns.

### Rewriting Strategies
The underlying rules engine (`permuter.py`) performs semantics-preserving syntactic transformations via `mutate()` (`[src/decompnet/permuter.py:136-142]()`):
*   **Statement Swapping**: Exchanges adjacent independent single-line statements (`_swap_statements`, `[src/decompnet/permuter.py:41-50]()`).
*   **Declaration Shuffling**: Reorders local variable declarations (`_shuffle_declarations`, `[src/decompnet/permuter.py:53-65]()`).
*   **Type Substitution**: Rotates between equivalent 32-bit integer type aliases (`_retype_local`, `[src/decompnet/permuter.py:68-76]()`).
*   **Register Storage Toggling**: Inserts or removes the `register` storage-class specifier (`_toggle_register`, `[src/decompnet/permuter.py:79-88]()`).
*   **Operator Rewriting**: Converts increment operators (`x++` to `x += 1`), reverses comparison conditions (`(a < b)` to `(b > a)`), and adjusts boolean inversions (`_rewrite`, `[src/decompnet/permuter.py:91-118]()`).
*   **Cast Insertion**: Introduces safe explicit rvalue casts (`_add_cast`, `[src/decompnet/permuter.py:120-130]()`).

### Background Automation Loop
The `Permuter` class (`[src/decompnet/app/permute.py:43-155]`) manages asynchronous background optimization threads per project. 

```mermaid
graph TD
    A["Permuter"] -->|"candidates"| B["functions Table"]
    B -->|"Fetch Near-Misses"| C["_hold"]
    C -->|"Lock Function Claim"| D["mutate"]
    D -->|"Generate Variant"| E["_score"]
    E -->|"Compile & Diff"| F{"Score < Best?"}
    F -->|Yes| G["Update Best Source"]
    F -->|No| H["Discard Variant"]
    G -->|"Score == 0"| I["Mark Matched"]

    subclass NaturalLanguageSpace
        style A fill:none,stroke:none
        style B fill:none,stroke:none
        style C fill:none,stroke:none
    end
    subclass CodeEntitySpace
        style D fill:none,stroke:none
        style E fill:none,stroke:none
        style F fill:none,stroke:none
        style G fill:none,stroke:none
        style H fill:none,stroke:none
        style I fill:none,stroke:none
    end
```
*Figure 2: Permuter control flow from database candidates selection to variant mutation and scoring.*

`candidates()` (`[src/decompnet/app/permute.py:68-73]()`) queries open functions with valid best scores within the threshold limits. The background worker enforces turn quotas (`MAX_TURNS = 4`, `[src/decompnet/app/permute.py:28]()`), leases temporary database claims (`_hold`, `[src/decompnet/app/permute.py:104-111]()`), and compiles variants locally via `_score()` (`[src/decompnet/app/permute.py:147-155]()`) to update the function's best known attempt.

Sources: `src/decompnet/permuter.py:35-142`, `src/decompnet/app/permute.py:43-155` [src/decompnet/permuter.py:35-142](), [src/decompnet/app/permute.py:43-155]()

---

# Page: Agent Guides and Claude Plugin

# Agent Guides and Claude Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [plugins/decomp-wtf/.claude-plugin/plugin.json](plugins/decomp-wtf/.claude-plugin/plugin.json)
- [src/decompnet/app/guide/cpp.md](src/decompnet/app/guide/cpp.md)
- [src/decompnet/app/guide/fork.md](src/decompnet/app/guide/fork.md)
- [src/decompnet/app/guide/mwcc.md](src/decompnet/app/guide/mwcc.md)
- [src/decompnet/app/guide/ppc.md](src/decompnet/app/guide/ppc.md)
- [src/decompnet/app/guide/psx.md](src/decompnet/app/guide/psx.md)
- [src/decompnet/app/guide/x86.md](src/decompnet/app/guide/x86.md)
- [src/decompnet/forks/dtksplits.py](src/decompnet/forks/dtksplits.py)

</details>



## Purpose and Scope

This page covers the technical implementation of per-architecture AI agent guidance (`src/decompnet/app/guide/*.md`) and the Claude plugin integration (`plugins/decomp-wtf` and `.claude-plugin/marketplace.json`). These subsystems provide LLM-based agents with deep domain knowledge regarding retro-game compilers, assembly idioms, platform quirks, and the standard development loop for public decompilation forks.

Sources:
- `plugins/decomp-wtf/.claude-plugin/plugin.json`
- `.claude-plugin/marketplace.json`
- `src/decompnet/app/guide/mwcc.md`

---

## 1. Per-Architecture Guidance System

The guidance system supplies AI agents with context-specific engineering rules when tackling assembly-to-C translations across various hardware targets and toolchains. These markdown guides are stored under `src/decompnet/app/guide/` and are queried dynamically via the MCP tool surface.

### Metrowerks CodeWarrior and PowerPC Guidance
Metrowerks CodeWarrior (used for GameCube, Wii, and Nintendo DS) heavily relies on compiler flags, inline functions, and strict declaration ordering [src/decompnet/app/guide/mwcc.md:1-5].
- **Inlining**: With `-inline auto`, small functions defined early in a translation unit or via headers are automatically inlined [src/decompnet/app/guide/mwcc.md:8-11].
- **Register Allocation**: Callee-saved registers (`r31` down to `r14`, and `f31` down for floats) are claimed on demand. Named local variables are numbered in *reverse declaration order*, which dictates register assignment [src/decompnet/app/guide/mwcc.md:15-20].
- **Stack Frames**: GameCube/Wii compilers never reclaim dead stack slots. Frame size mismatches usually reflect incorrect local variable structures or inlined temporary variables rather than logic bugs [src/decompnet/app/guide/mwcc.md:24-30].
- **PowerPC Instruction Quirks**: Instruction idioms such as `lwz`/`lhz`/`lbz` for unsigned loads, `extsb`/`extsh` for sign-extension, `rlwinm` for bit-field masks, and `frsp` for double-to-float rounding dictate the reverse-engineered C types [src/decompnet/app/guide/ppc.md:1-27].

```mermaid
graph TD
    A["AgentQueryRequest"] --> B["GuideToolDispatcher"]
    B --> C["mwcc.md"]
    B --> D["ppc.md"]
    B --> E["fork.md"]
    C --> F["CodeWarriorCompilerRules"]
    D --> G["PowerPCRegisterAllocation"]
    E --> H["ForkDevelopmentLoop"]
```
*Figure 1: Guide Tool Dispatch Data Flow bridging natural language requests to structured markdown rules.*

Sources:
- `src/decompnet/app/guide/mwcc.md`
- `src/decompnet/app/guide/ppc.md`

---

## 2. Fork Development and Platform Ecosystems

When working inside a public decompilation fork, agents operate within real community build pipelines governed by `objdiff` and project-specific build scripts [src/decompnet/app/guide/fork.md:1-6].

### The Fork Development Loop
1. **Claiming**: `claim_function` supplies the target assembly, diff metrics, target source file, and past attempts [src/decompnet/app/guide/fork.md:7-10].
2. **Compilation**: `compile_and_diff(function, source)` injects a complete definition into the source tree, triggers a build, and evaluates the object file diff. Build errors trigger immediate rollbacks [src/decompnet/app/guide/fork.md:11-14].
3. **Splitting Unmapped Code**: Unmapped stretches (`text_<offset>.c`) are divided using `split_file(path, at, new_name, data)` once boundaries are identified [src/decompnet/app/guide/fork.md:35-42].
4. **Platform-Specific Quirks**:
   - **PlayStation (PS1)**: MIPS R3000A load/branch delay slots, HI/LO multiplier registers, and `%gp_rel` small-data limits governed by PSY-Q SDK conventions [src/decompnet/app/guide/psx.md:1-26].
   - **C++ Decompilation**: Mangled symbols encode class scopes, parameter types, and `this` pointer conventions (`__ct__`, `__dt__`, `_ZN...`) [src/decompnet/app/guide/cpp.md:1-12].
   - **x86 / MSVC**: Calling conventions (`__cdecl`, `__stdcall`, `__thiscall`, `__fastcall`), frame-pointer omission (`/Oy`), and x87 floating-point emulation [src/decompnet/app/guide/x86.md:1-23].

```mermaid
graph TD
    A["claim_function"] --> B["read_file"]
    B --> C["compile_and_diff"]
    C --> D{"Match 100%?"}
    D -- Yes --> E["CommitToLocalBranch"]
    D -- No --> F["InspectDiffAndAdjustLocals"]
    F --> C
```
*Figure 2: Execution workflow for agent-driven function matching in decompilation forks.*

Sources:
- `src/decompnet/app/guide/fork.md`
- `src/decompnet/app/guide/psx.md`
- `src/decompnet/app/guide/cpp.md`
- `src/decompnet/app/guide/x86.md`

---

## 3. Claude Plugin and Marketplace Manifest

The system provides a first-class plugin for Claude under `plugins/decomp-wtf/` registered through an overarching marketplace manifest `.claude-plugin/marketplace.json`.

### Plugin Manifest (`plugin.json`)
The plugin metadata configures the agent extension package, specifying versioning, licensing, and domain keywords for reverse engineering retro game binaries [plugins/decomp-wtf/.claude-plugin/plugin.json:1-10]:
- **Name**: `decomp-wtf`
- **Version**: `0.9.8`
- **Description**: Decompiles user-owned games into C code that rebuilds byte-for-byte, incorporating original compilers, a byte-for-byte judge, automated drafts, and live views [plugins/decomp-wtf/.claude-plugin/plugin.json:3-4].
- **Keywords**: `decompilation`, `reverse-engineering`, `games`, `rom`, `matching-decomp`, `n64`, `gamecube`, `ps2`, `gba`, `nds` [plugins/decomp-wtf/.claude-plugin/plugin.json:9].

### Marketplace Manifest (`marketplace.json`)
The root marketplace configuration links the local plugin source path so that client environments can discover and load the plugin tools [.claude-plugin/marketplace.json:1-13]:
- Points to `./plugins/decomp-wtf` as its local plugin source [.claude-plugin/marketplace.json:8].

```mermaid
graph TD
    A["ClaudeMarketplaceManifest"] --> B[".claude-plugin/marketplace.json"]
    B --> C["DecompWtfPluginSource"]
    C --> D["plugins/decomp-wtf/.claude-plugin/plugin.json"]
    D --> E["AgentMCPToolSurface"]
```
*Figure 3: Mapping from marketplace registry declarations to the local plugin integration.*

Sources:
- `plugins/decomp-wtf/.claude-plugin/plugin.json`
- `.claude-plugin/marketplace.json`

---

# Page: Local Server and Web GUI

# Local Server and Web GUI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/decompnet/app/server.py](src/decompnet/app/server.py)
- [src/decompnet/app/static/app.js](src/decompnet/app/static/app.js)

</details>



## Purpose and Scope
This page provides an overview of the local application layer in `decomp.wtf`, which hosts a Starlette and Uvicorn server bound to `127.0.0.1`, serving a REST API, an MCP endpoint, and a static single-page web GUI [src/decompnet/app/server.py:1-6](). The local server acts as the central coordinator between browser clients, background automation jobs, AI agent runners, and peer collaboration rooms. 

As a parent page, this document outlines the core components of the local server and web GUI at a high level. For deep technical details, refer to the child pages:
- [HTTP API and Server Internals](#5.1)
- [Frontend Application (app.js)](#5.2)
- [UI Shell and Design System](#5.3)
- [Collaboration Rooms and Tunnels](#5.4)

Sources: [src/decompnet/app/server.py:1-6]()

---

## 5.1 HTTP API and Server Internals

The server core is implemented in `src/decompnet/app/server.py`, utilizing Starlette as an asynchronous ASGI application and served via Uvicorn. Security is enforced through a `guard()` middleware layer that validates loopback host headers, checks for the presence of the `decomp_live` cookie or `X-Decomp` request header, and issues bearer tokens for AI agent authentication [src/decompnet/app/server.py:1-6](). Background tasks such as ROM imports and toolchain installs are managed by the `Jobs` background runner class, which streams logs and maintains execution states [src/decompnet/app/server.py:87-124](). Configuration persistence is handled by the `Settings` class, storing endpoints and user preferences securely on disk [src/decompnet/app/server.py:126-152]().

For details, see [HTTP API and Server Internals](#5.1).

### Diagram: Server Route and Security Architecture
```mermaid
graph TD
    sub-space ["Natural Language Space to Code Entity Space"]
    Client["Browser / Agent Client"] -->|Request with header/cookie| Guard["guard() Security Check"]
    Guard -->|Valid Request| Router["Starlette App build()"]
    Router -->|GET /api/job| JobsManager["Jobs.start() / background runner"]
    Router -->|POST /api/settings| SettingsStore["Settings.save()"]
    Router -->|MCP Protocol| MCPBridge["MCP Server Mounting"]
    Router -->|Static Assets| StaticFiles["Static UI Shell"]
```
Sources: [src/decompnet/app/server.py:1-152]()

Sources: [src/decompnet/app/server.py:1-152]()

---

## 5.2 Frontend Application (`app.js`)

The web frontend is built as a zero-build Single Page Application (SPA) located in `src/decompnet/app/static/app.js`. It relies on a central state object `S`, hash-based client-side routing, and periodic polling of `/api/live` to reflect real-time progress [src/decompnet/app/static/app.js:78-115](). To maintain performance when rendering tens of thousands of ROM functions, the canvas ROM map uses a double-buffered architecture where static regions are drawn once into a base canvas and only active functions or selection overlays are redrawn dynamically [src/decompnet/app/static/app.js:57-62](). The interface provides a function inspector drawer, a live try-it compilation view, and dedicated management pages for agents, tools, and settings [src/decompnet/app/static/app.js:2-3]().

For details, see [Frontend Application (app.js)](#5.2).

### Diagram: Frontend Polling and Rendering Loop
```mermaid
graph TD
    sub-space ["Natural Language Space to Code Entity Space"]
    HashRoute["window.addEventListener hashchange route()"] --> ViewSelector["show(view) DOM Swap"]
    ViewSelector --> PollLoop["setInterval polling /api/live"]
    PollLoop --> StateSync["Update State Object S"]
    StateSync --> MapRenderer["drawMap() Canvas Double-Buffering"]
    MapRenderer --> BaseCache["base / baseDirty Cache"]
```
Sources: [src/decompnet/app/static/app.js:57-125]()

Sources: [src/decompnet/app/static/app.js:1-139]()

---

## 5.3 UI Shell and Design System

The structural foundation of the web interface is defined in `index.html`, organizing the layout into top-level DOM views, modular tabs, and interactive modal dialogs. The corresponding visual styling and token hierarchy are defined in `app.css`, which manages CSS custom properties, dark/light themes, responsive layout scaling, and distinct color codes for function decompilation states (such as matching, partial, or unstarted).

For details, see [UI Shell and Design System](#5.3).

Sources: [src/decompnet/app/static/app.js:1-139]()

---

## 5.4 Collaboration Rooms and Tunnels

Collaboration features span `collab.py`, `service.py`, and `forkroom.py`, enabling multiple users or agents to coordinate decompilation efforts. The subsystem supports hosting or joining shared rooms, establishing Cloudflare quick tunnels or direct local area network (LAN) hosting, synchronizing claims, symbol renames, and structure definitions, generating shareable invite links, and performing remote match verification.

For details, see [Collaboration Rooms and Tunnels](#5.4).

Sources: [src/decompnet/app/server.py:36-37]()

---

# Page: HTTP API and Server Internals

# HTTP API and Server Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/decompnet/app/server.py](src/decompnet/app/server.py)
- [src/decompnet/jobs.py](src/decompnet/jobs.py)
- [tests/test_http.py](tests/test_http.py)

</details>



This section covers the local Starlette/uvicorn application server layer implemented in `src/decompnet/app/server.py`. The server hosts the web single-page application (SPA), provides the REST API endpoints, coordinates background jobs via the `Jobs` manager, manages configuration state through `Settings`, enforces security via the `guard()` wrapper, and mounts the Model Context Protocol (MCP) streamable HTTP server for connected AI agents.

---

## 1. Architecture and Request Flow

The server listens exclusively on loopback (`127.0.0.1`) and incorporates multi-layered security protections against DNS rebinding, unauthorized cross-origin requests, and missing authentication tokens.

```
+--------------------------------------------------------------------------+
| Browser / SPA (app.js) / AI Agent                                        |
+--------------------------------------------------------------------------+
     |                                                 |
     | HTTP Requests (with Host: 127.0.0.1,            | MCP Streamable HTTP (/mcp)
     | Cookie: decomp_live=<secret> or                 | with Bearer Token Auth
     | Authorization: Bearer <token>)                  |
     v                                                 v
+--------------------------------------------------------------------------+
| starlette.routing.Route Table / build_server()                           |
|   - guard() Security Middleware (Loopback, Host check, decomp_live cookie) |
+--------------------------------------------------------------------------+
     |
     +-----> /api/* Endpoints (Jobs, Settings, Status, Endpoints)
     +-----> /mcp -> MCP Server Mounting (tools.py build_mcp)
     +-----> /api/register -> Registrar Authentication & Token Issue
     +-----> Static Assets & HTMLResponse (/)
```

### Sources
- `src/decompnet/app/server.py:1-6`
- `tests/test_http.py:23-44`

---

## 2. Security Middleware and `guard()`

Every incoming request passes through security checks implemented around route handlers to prevent unauthorized access. The security validation checks three components:
1. **Loopback Host Check**: Ensures requests originate from local loopback addresses (`127.0.0.1` or `localhost`).
2. **DNS Rebinding Defense**: Inspects the `Host` header to guarantee it targets the local server instance.
3. **Session Verification (`decomp_live` Cookie or Bearer Token)**: 
   - Browser UI requests must include the `decomp_live` cookie holding the runtime secret generated at startup.
   - API agent requests must present a valid `Authorization: Bearer <token>` header verified against the registry/store.

```
+------------------------------------------------------------+
| Incoming HTTP Request                                      |
+------------------------------------------------------------+
       |
       v
+------------------------------------------------------------+
| guard(request)                                             |
+------------------------------------------------------------+
       |
       +---> Check Host Header / Loopback?
       |         |-- [No]  --> Reject (403 Forbidden)
       |         +-- [Yes] --> Continue
       |
       +---> Request to /mcp or agent API?
                 |-- [Yes] --> Check Bearer Token
                 |               |-- [Invalid] --> Reject (401 Unauthorized)
                 |               +-- [Valid]   --> Allow
                 |
                 +-- [No]  --> Check decomp_live Cookie
                                 |-- [Missing/Invalid] --> Redirect / Error
                                 +-- [Valid]           --> Allow
```

### Sources
- `src/decompnet/app/server.py:3-6`
- `src/decompnet/app/server.py:39-40`
- `tests/test_http.py:97-103`

---

## 3. Background Jobs Engine (`Jobs`)

The `Jobs` class manages asynchronous background tasks such as ROM imports, toolchain downloads, and repository initialization. It executes routines in daemon threads, updates tracking state dictionaries, and logs progress.

```
+----------------------+         +-------------------------------------+
| server.py Jobs       |         | Background Worker Thread            |
+----------------------+         +-------------------------------------+
| start(kind, fn) ---> |-------->| Executes fn(log)                    |
|                      |         | Records stdout/stderr to job["log"] |
|                      |         | Updates job["state"] to "done"      |
|                      |         | Catches exceptions -> "error" state |
+----------------------+         +-------------------------------------+
```

### Implementation Details
- **Job ID Generation**: Generates 12-character hexadecimal UUID strings (`uuid.uuid4().hex[:12]`) [src/decompnet/app/server.py:96-97]().
- **State Lifecycle**: Tracks jobs through `running`, `done`, and `error` states [src/decompnet/app/server.py:98]().
- **Error Formatting**: Formats error traces via `job_error()`, capturing timeouts, `CalledProcessError`, `MemoryError`, and general operational exceptions [src/decompnet/app/server.py:68-85]().

### Sources
- `src/decompnet/app/server.py:87-124`

---

## 4. Settings Persistence and Endpoints

The `Settings` class handles local user preferences, endpoint configurations, and persistence to disk with restricted file permissions (`0o600`).

```
+--------------------------+
| Settings (JSON on disk)  |
+--------------------------+
| - endpoints              | <---> Settings.endpoints() / save_endpoint()
| - api provider tokens    | <---> Settings.save() -> writes JSON, chmod 0o600
+--------------------------+
```

### Sources
- `src/decompnet/app/server.py:126-152`

---

## 5. Bearer Token Agent Authentication & MCP Mounting

AI agents interact with the local server through the Model Context Protocol (MCP) mounted at `/mcp`. Authentication requires a bearer token supplied in the `Authorization` header.

```
+----------------------------------------------------+
| HTTP Client (Claude Code / MCP Client)             |
+----------------------------------------------------+
     | Headers: {"Authorization": "Bearer <token>"}
     v
+----------------------------------------------------+
| Starlette /mcp Streamable HTTP Mount               |
+----------------------------------------------------+
     |
     v
+----------------------------------------------------+
| tools.py build_mcp() Tool Catalog                  |
|   - claim_function                                 |
|   - compile_and_diff                               |
|   - edit_context                                   |
|   - rename_symbol                                  |
+----------------------------------------------------+
```

### Sources
- `src/decompnet/app/server.py:28-36`
- `tests/test_http.py:50-55`
- `tests/test_http.py:66-70`

---

## 6. Route Table Summary

The `build_server()` method configures the Starlette application route table, handling web UI serving, status polling, background jobs inspection, registration, and agent connectivity.

| Route Pattern | Method | Handler / Purpose |
| :--- | :--- | :--- |
| `/` | GET | Serves the single-page application (SPA) HTML or redirects with cookie token [tests/test_http.py:89-90](). |
| `/api/status` | GET | Returns global project statuses, active build metrics, and server version [tests/test_http.py:84-85](). |
| `/api/register` | POST | Handles agent registration, token issuing, and bot-check verification [tests/test_http.py:59-64](). |
| `/api/function` | GET | Retrieves function decompilation state, score history, and matching metadata [tests/test_http.py:86-88](). |
| `/api/me` | GET | Returns agent identity, privilege level, and matched function counts [tests/test_http.py:91-92](). |
| `/mcp` | POST/GET | Streamable HTTP endpoint hosting the Model Context Protocol tools [tests/test_http.py:52-54](). |
| `/quit` | POST | Shuts down the local server instance gracefully. |
| `/update` | POST | Triggers self-update mechanisms via `updates.py`. |

### Sources
- `src/decompnet/app/server.py:33-38`
- `tests/test_http.py:57-95`

---

# Page: Frontend Application (app.js)

# Frontend Application (app.js)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/decompnet/app/static/app.css](src/decompnet/app/static/app.css)
- [src/decompnet/app/static/app.js](src/decompnet/app/static/app.js)
- [src/decompnet/app/static/index.html](src/decompnet/app/static/index.html)

</details>



## Purpose and Scope
This section details the frontend implementation of `decomp.wtf`, housed in [src/decompnet/app/static/app.js](), supported by the markup structure in [src/decompnet/app/static/index.html]() and design tokens in [src/decompnet/app/static/app.css](). The frontend is architected as a zero-build, vanilla JavaScript Single Page Application (SPA). It manages local state, hash-based routing, real-time polling of backend metrics, high-performance double-buffered canvas rendering for large binary ROM layouts, function inspection drawers, and interactive compilation loops without relying on heavy frontend frameworks like React or Vue.

---

## 1. SPA Architecture and Security Model
The frontend operates entirely client-side using native ES6 modules and DOM manipulation helpers. To secure user data and prevent Cross-Site Scripting (XSS) from untrusted agent outputs or game disassembly logs, strict Content Security Policies (CSP) are enforced via HTTP headers in [src/decompnet/app/static/index.html:6-6](), disallowing inline scripts and external resources.

Dynamic text interpolation relies on strict sanitization utilities defined in [src/decompnet/app/static/app.js:5-6](), where the `esc()` function strips dangerous HTML injection sequences:
```javascript
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
```
DOM element selection is shortened via helper functions, and styling widths are applied directly through dataset mappings to comply with CSP constraints [src/decompnet/app/static/app.js:5-130]().

```mermaid
graph TD
  A["ClientBrowser"] -->|"HTTP GET/POST"| B["StarletteServer"]
  B -->|"Serve static assets"| C["index.html"]
  C -->|"Load ES6"| D["app.js"]
  D -->|"Fetch JSON API"| E["/api/state & /api/live"]
  D -->|"Render DOM & Canvas"| F["UserView"]

  sub-graph "Frontend Code Entities"
    D -.-> G["api()"]
    D -.-> H["route()"]
    D -.-> I["drawMap()"]
  end
```
*Sources: [src/decompnet/app/static/app.js:1-36](), [src/decompnet/app/static/index.html:1-11]()*, [src/decompnet/app/static/app.css:1-22]()

---

## 2. State Management (`S`) and Hash Routing (`route()`)
Global application state is maintained within a single mutable state object `S` defined in [src/decompnet/app/static/app.js:78-82](). This object tracks active project slugs, current view states, decompilation progress metrics, function maps, claims, active sessions, and active timers:

```javascript
const S = {
  st: null, slug: null, ov: null, map: [], byName: new Map(), e: 0, a: 0, seq: {}, sessions: [], tab: "overview",
  scores: new Map(), claims: [], flash: new Map(), timer: null, statsTimer: null, lastMapFetch: 0, fn: null, stats: null,
  projects: [],
};
```

Routing is handled purely via window location hash changes (`hashchange` event listener) mapped in [src/decompnet/app/static/app.js:95-115](). The `route()` function parses paths such as `#/p/:slug/:tab` or utility views like `#/catalog`, `#/agents`, `#/tools`, and `#/settings`, managing view transitions via `show()` [src/decompnet/app/static/app.js:117-121]():

```mermaid
graph TD
  A["window.hashchange"] --> B["route()"]
  B --> C{"Hash matches #/p/:slug/:tab?"}
  C -->|Yes| D["openProject(slug, tab)"]
  C -->|No| E{"Other Routes"}
  E -->|#/catalog| F["showCatalog()"]
  E -->|#/agents| G["showAgentsPage()"]
  E -->|#/tools| H["showToolsPage()"]
  E -->|#/settings| I["showSettingsPage()"]
  E -->|Default| J["showHome()"]
```
*Sources: [src/decompnet/app/static/app.js:78-126]()*

---

## 3. Polling, Job Tracking, and API Client
Network communication is abstracted through the `api()` helper function [src/decompnet/app/static/app.js:25-35]() which automatically injects security headers (`X-Decomp: 1`) on non-GET requests and handles JSON parsing or error extraction:

```javascript
async function api(path, { method = "GET", body, raw } = {}) {
  const opts = { method, headers: {} };
  if (method !== "GET") opts.headers["X-Decomp"] = "1";
  if (raw !== undefined) { opts.body = raw; opts.headers["Content-Type"] = "application/octet-stream"; }
  else if (body !== undefined) { opts.body = JSON.stringify(body); opts.headers["Content-Type"] = "application/json"; }
  const res = await fetch(path, opts);
  let data = null;
  try { data = await res.json(); } catch { /* not json */ }
  if (!res.ok) throw new Error((data && data.error) || `request failed (${res.status})`);
  return data;
}
```

Background asynchronous tasks and long-running compilation or export jobs are monitored via `followJob()` in [src/decompnet/app/static/app.js:46-55](). It polls `/api/job?id=${id}` at 500ms intervals, streaming logs to designated DOM elements until the job state resolves to `"done"` or `"error"`.

*Sources: [src/decompnet/app/static/app.js:25-55]()*

---

## 4. High-Performance Canvas ROM Map Double-Buffering
Rendering thousands of ROM functions and memory segments (often tens of thousands of cells) can cause browser frame drops during active AI agent sessions or autopilot passes. To solve this, [src/decompnet/app/static/app.js]() implements an optimized double-buffering strategy for the ROM map visualization [src/decompnet/app/static/app.js:57-61]():

```javascript
let base = null, baseDirty = true, moving = [];
function mapChanged() { baseDirty = true; }
```

- **Static Cache (`base`)**: Static ROM cells are rendered once into an offscreen canvas buffer (`base`). This buffer is only redrawn when `baseDirty` is set to true due to structural updates.
- **Dynamic Layer (`moving`)**: Real-time elements—such as functions actively being compiled, fresh matches, and user selections—are overlaid on top of the cached buffer during each animation frame.

```mermaid
graph TD
  A["mapChanged()"] --> B["baseDirty = true"]
  B --> C["drawMap() Execution"]
  C --> D{"baseDirty is true?"}
  D -->|Yes| E["Redraw static ROM cells into base buffer"]
  E --> F["baseDirty = false"]
  D -->|No| G["Reuse base buffer cache"]
  G --> H["Render moving/selected/active overlays on frame"]
```
*Sources: [src/decompnet/app/static/app.js:57-70]()*

---

## 5. Function Inspector Drawer and Try-It Compilation
When a user selects a function from the ROM map or function list, the frontend opens an interactive inspector drawer. This drawer interfaces with the backend to:
- Display current disassembly matching percentages (`pctText()`, `pctNum()` in [src/decompnet/app/static/app.js:11-12]()).
- Show and edit source contexts (`context.h`) and target C files.
- Issue live compilation requests (`compile_and_diff`) to verify matching scores against original binary symbols.
- Manage function claims and assign working notes.

*Sources: [src/decompnet/app/static/app.js:1-12](), [src/decompnet/app/static/index.html:1-100]()*

---

## 6. Auxiliary Pages (Agents, Tools, and Settings)
In addition to the core project workspace, the SPA houses dedicated management interfaces embedded within the same single-page shell:
- **Agents Page**: Configures connected AI models (Claude Code, Codex, Antigravity, opencode), monitors token usage, and tracks active session loops.
- **Tools Page**: Displays toolchain binaries, compilers (`mwcc`, `agbcc`), and status registries.
- **Settings Page**: Controls application preferences, persistent configuration, and local server parameters.

*Sources: [src/decompnet/app/static/index.html:31-43](), [src/decompnet/app/static/app.js:105-112]()*

---

# Page: UI Shell and Design System

# UI Shell and Design System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/decompnet/app/static/app.css](src/decompnet/app/static/app.css)
- [src/decompnet/app/static/app.js](src/decompnet/app/static/app.js)
- [src/decompnet/app/static/index.html](src/decompnet/app/static/index.html)

</details>



### Purpose and Scope
This page details the implementation of the `decomp.wtf` user interface shell and design system, comprising the single-page application structure defined in `src/decompnet/app/static/index.html` `[src/decompnet/app/static/index.html:1-478]()`, the styling and design token architecture specified in `src/decompnet/app/static/app.css` `[src/decompnet/app/static/app.css:1-664]()`, and the client-side router, state container, and view lifecycle management in `src/decompnet/app/static/app.js` `[src/decompnet/app/static/app.js:1-2651]()`. 

---

### 1. CSS Design Tokens and Theming Architecture

The design system uses CSS custom properties declared on the `:root` pseudo-class (`[src/decompnet/app/static/app.css:5-22]`). These tokens cover palette layers, semantic function state indicators, typography families (`Geist` and `Geist Mono` loaded via `@font-face` rules at `[src/decompnet/app/static/app.css:1-2]`), and elevation shadows (`[src/decompnet/app/static/app.css:15-16]()`).

Dark mode is implemented via a dual mechanism: an automatic media query (`@media (prefers-color-scheme: dark)`) restricted to instances where no manual theme override is set (`[src/decompnet/app/static/app.css:23-37]()`), and explicit attribute selector overrides (`:root[data-theme="dark"]`) managed by client-side persistence (`[src/decompnet/app/static/app.css:38-50]()`).

```mermaid
title "Theme and Token Cascade Architecture"
graph TD
  RootScope["Root Scope :root (src/decompnet/app/static/app.css:5-22)"] --> LightTokens["Light Theme Tokens (--bg, --ink, --match)"]
  MediaPref["Media Query prefers-color-scheme: dark (src/decompnet/app/static/app.css:23-37)"] --> DarkOverride["Dark Theme Tokens Override"]
  AttrPref["Attribute Selector :root[data-theme='dark'] (src/decompnet/app/static/app.css:38-50)"] --> DarkOverride
  ThemeToggle["applyTheme(t) (src/decompnet/app/static/app.js:65-73)"] --> AttrSet["Set document.documentElement.dataset.theme"]
  AttrSet --> DomRender["Canvas and DOM Repaint (src/decompnet/app/static/app.js:67-69)"]

  sub-section-1
```
Sources: `[src/decompnet/app/static/app.css:5-50]()`, `[src/decompnet/app/static/app.js:64-75]()`

---

### 2. Application Shell Layout and Responsive Structure

The application layout uses CSS Grid to establish a fixed sidebar and a fluid main content viewport (`[src/decompnet/app/static/app.css:96-101]()`). The main `.app` container sets a column template of `var(--nav-w)` (248px) and `minmax(0, 1fr)` (`[src/decompnet/app/static/app.css:20]`, `[src/decompnet/app/static/app.css:97]()`).

The sidebar (`<aside class="nav" id="nav">`) is sticky-positioned (`top: 0`, `height: 100vh`) and houses the brand identity header, primary navigation actions, a scrollable project list (`id="navProjects"`), explore routes, agent links, and user settings (`[src/decompnet/app/static/index.html:15-43]()`). 

Sources: `[src/decompnet/app/static/app.css:96-122]()`, `[src/decompnet/app/static/index.html:15-50]()`

---

### 3. DOM Views, Navigation, and Client-Side Routing

The application functions as a zero-build Single Page Application (SPA). The DOM contains distinct view containers (`id="home"`, `id="catalog"`, `id="project"`, `id="agentsPage"`, `id="toolsPage"`, `id="settingsPage"`), controlled by the `VIEWS` array and the `show(view)` function (`[src/decompnet/app/static/app.js:83]`, `[src/decompnet/app/static/app.js:117-121]()`).

Client-side routing relies on `location.hash` matching (`[src/decompnet/app/static/app.js:95-115]()`). The `route()` function parses hash paths to determine whether to load project contexts (`#/p/{slug}/{tab}`) or global static pages (`#/catalog`, `#/agents`, `#/tools`, `#/settings`).

```mermaid
title "Routing and View Lifecycle Management"
graph TD
  HashChange["window.addEventListener('hashchange') (src/decompnet/app/static/app.js:115)"] --> RouteFn["route() (src/decompnet/app/static/app.js:95-114)"]
  RouteFn --> MatchCheck{"Hash Matches #/p/{slug}/{tab}?"}
  MatchCheck -- Yes --> OpenProj["openProject(slug, tab) (src/decompnet/app/static/app.js:104)"]
  MatchCheck -- No --> StaticViewSwitch["Check Static Hash Routes (#/catalog, #/agents, etc.)"]
  StaticViewSwitch --> ShowView["show(view) (src/decompnet/app/static/app.js:117-121)"]
  ShowView --> DOMToggle["Toggle hidden Attribute on VIEWS (src/decompnet/app/static/app.js:118)"]
  OpenProj --> PollStart["Start Polling /api/live"]

  sub-section-3
```
Sources: `[src/decompnet/app/static/app.js:78-126]()`, `[src/decompnet/app/static/index.html:53-150]()`

---

### 4. Function State Colors and Visual Feedback Indicators

Decompilation state is conveyed through distinct color tokens defined in `app.css` and mapped to function items in ROM maps and inspector views. These tokens include:
- `--match`: Fully matched/verified matching functions (`[src/decompnet/app/static/app.css:9]`, `[src/decompnet/app/static/app.css:28]()`).
- `--work`: Functions currently being processed by agents or autopilot (`[src/decompnet/app/static/app.css:10]`, `[src/decompnet/app/static/app.css:29]()`).
- `--miss`: Regressed or non-matching functions (`[src/decompnet/app/static/app.css:10]`, `[src/decompnet/app/static/app.css:29]()`).
- `--open`: Unclaimed or untouched functions (`[src/decompnet/app/static/app.css:11]`, `[src/decompnet/app/static/app.css:30]()`).
- `--tried`: Functions with previous attempts but no match (`[src/decompnet/app/static/app.css:11]`, `[src/decompnet/app/static/app.css:30]()`).
- `--move`: Functions modified or in transit (`[src/decompnet/app/static/app.css:12]`, `[src/decompnet/app/static/app.css:31]()`).

To prevent UI lag when rendering thousands of functions in game ROMs, canvas rendering utilizes double-buffering where static cells are rendered into a base buffer (`base`) and only moving/active elements are drawn on top per frame (`[src/decompnet/app/static/app.js:57-61]()`).

Sources: `[src/decompnet/app/static/app.css:9-13]`, `[src/decompnet/app/static/app.css:28-32]`, `[src/decompnet/app/static/app.js:57-69]()`

---

### 5. Modals, Drawers, and Interactive Overlays

Interactive overlays, including the function inspector drawer, settings sheets, and toast notification containers (`id="toasts"`), are dynamically managed through DOM mutation and event listeners (`[src/decompnet/app/static/app.js:37-44]()`). The Content Security Policy (CSP) headers specified in `index.html` strictly forbid inline style attributes, requiring sizing and layout metrics to be applied programmatically via dataset attributes (`[src/decompnet/app/static/index.html:6]`, `[src/decompnet/app/static/app.js:129-130]()`).

Sources: `[src/decompnet/app/static/index.html:1-12]`, `[src/decompnet/app/static/app.js:37-44]`, `[src/decompnet/app/static/app.js:128-130]()`

---

# Page: Collaboration Rooms and Tunnels

# Collaboration Rooms and Tunnels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/decompnet/app/collab.py](src/decompnet/app/collab.py)
- [src/decompnet/app/forkroom.py](src/decompnet/app/forkroom.py)
- [src/decompnet/app/server.py](src/decompnet/app/server.py)
- [src/decompnet/app/service.py](src/decompnet/app/service.py)
- [tests/test_collab.py](tests/test_collab.py)
- [tests/test_fork_rooms.py](tests/test_fork_rooms.py)

</details>



This page covers the architecture and implementation of collaborative decompilation in `decomp.wtf` via `src/decompnet/app/collab.py`, `src/decompnet/app/service.py`, and `src/decompnet/app/forkroom.py`. It details how private collaboration rooms allow multiple developers (and their AI agents) to work together on the same game binary or public decomp fork without transmitting raw ROM bytes over the network.

---

## 1. Collaboration Room Architecture

Collaborative rooms turn a host's `decomp.wtf` local instance into a central hub for a shared project. The host runs a separate, isolated Starlette HTTP application dedicated strictly to `/collab` routes (`src/decompnet/app/collab.py`), ensuring that web GUI endpoints and agent MCP endpoints remain isolated from public tunnel traffic [src/decompnet/app/server.py:1-6](), [src/decompnet/app/collab.py:1-13]().

For ROM-based projects, guests must possess an identical copy of the game: the guest's ROM SHA-1 is verified against the host's ROM before entry is permitted [src/decompnet/app/collab.py:5-8](). No ROM bytes, disassemblies, or raw object files ever cross the wire [src/decompnet/app/collab.py:5-8](). Instead, only abstract work items are synchronized:
- **Claims**: Exclusive function leases ensuring no two agents duplicate effort [src/decompnet/app/collab.py:6-8]().
- **C Attempts**: Source code strings submitted for compilation [src/decompnet/app/collab.py:6-8]().
- **Matches & Names**: Verified binary matches, symbol renames, and struct/prototype definitions [src/decompnet/app/collab.py:6-8]().
- **Notes & Events**: Developer notes and activity stream logs [src/decompnet/app/collab.py:6-8]().

For git source tree projects (GameCube, Wii, DS, and public decomp forks), `src/decompnet/app/forkroom.py` takes over. The host's repository serves as the single source of truth [src/decompnet/app/forkroom.py:1-14](). Members work in cloned local repositories, receiving commit history updates packaged as incremental git bundles (`src/decompnet/app/forkroom.py:87-108]`).

```mermaid
graph TD
    subgraph "Host Hub"
        HostNode["RomNetwork / ForkProject"] -->|Serves /collab routes| HostApp["collab.host_app()"]
        HostNode -->|Manages state & claims| RoomClass["collab.Room"]
    end

    subgraph "Guest Node"
        GuestNode["RomNetwork / Guest Link"] -->|Polls state & pushes work| GuestLink["collab.Link"]
        GuestNode -->|Verifies ROM SHA-1 matches host| RomCheck["game_identity() / SHA-1 Check"]
    end

    GuestLink -->|Invite URL /collab/state| HostApp
    RoomClass -->|Validates C attempt against local ROM| HostNode

    style HostNode fill:none,stroke:#000,stroke-width:2px
    style GuestNode fill:none,stroke:#000,stroke-width:2px
    style RoomClass fill:none,stroke:#000,stroke-width:2px
    style HostApp fill:none,stroke:#000,stroke-width:2px
```
*Sources: [src/decompnet/app/collab.py:1-14](), [src/decompnet/app/forkroom.py:1-14]() *

---

## 2. Hosting, Joining, and Network Tunnels

Rooms are opened via `Room.open_invite()` in `src/decompnet/app/collab.py`, which generates a secure cryptographic token and records visibility rules (`private` requiring an invite link, or `public`) [src/decompnet/app/collab.py:61-112](). 

### Tunnel Modes and LAN Hosting
Rooms can be exposed via two primary mechanisms:
1. **Cloudflare Quick Tunnels**: Utilizing external processes (`cloudflared`) to establish an ephemeral `https://*.trycloudflare.com` tunnel. The invite link embeds this tunnel URL along with a secret room hash (`#room=slug`) [tests/test_collab.py:28-34]().
2. **Direct LAN Hosting**: Accessible via local network IP addresses and designated ports without external tunnels.

When joining a room via `join_room()`, the guest client executes handshake verification:
- Parses the invite link structure (`collab.parse_invite()`) [tests/test_collab.py:37-41]().
- Validates the guest's ROM or game identity using `game_identity()` in `src/decompnet/app/forkroom.py` or SHA-1 checks in `src/decompnet/app/collab.py` [tests/test_collab.py:43-53]().
- Registers the guest agent session and provisions a bearer token for subsequent state synchronization.

```mermaid
sequenceDiagram
    participant Guest as "Guest RomNetwork"
    participant Tunnel as "Cloudflare Tunnel"
    participant Host as "collab.Room / host_app()"

    Guest->>Tunnel: GET /join/{code}#room={slug}
    Tunnel->>Host: HTTP Request /collab/state
    Host-->>Guest: Return project state & member verification
    Note over Guest,Host: ROM SHA-1 / Game Identity verified
    Guest->>Host: POST /collab/claim or /collab/attempt (Bearer Token)
    Host->>Host: Re-compile attempt against host ROM
    Host-->>Guest: Confirmation & match verification
```
*Sources: [src/decompnet/app/collab.py:100-140](), [tests/test_collab.py:22-35]() *

---

## 3. Synchronization Mechanics

Collaboration rooms maintain consistency across distributed peers by anchoring authoritative verification to the host.

### Claim Leasing
Agents request function claims through `RomNetwork.claim()` or `ForkProject.claim()`. The request is forwarded to the host room (`collab.Room`), which assigns a lease in the database, preventing multiple agents across different machines from overlapping efforts [src/decompnet/app/collab.py:114-125](), [tests/test_collab.py:110-125]().

### C Attempt Verification and Git Commits
When a guest submits a C code attempt (`compile_and_diff` or `attempt`), the payload travels to the host. 
- For **ROM projects**, the host compiles the C code against its own local copy of the ROM and confirms the binary match before broadcasting the success state [tests/test_collab.py:66-79]().
- For **Fork projects** (`forkroom.py`), the host applies edits or attempts to its git tree, builds the project locally, verifies the match, and automatically commits the resulting changes to the repository [src/decompnet/app/forkroom.py:8-13](), [tests/test_fork_rooms.py:86-112]().

```mermaid
graph TD
    subgraph "Synchronization Pipeline"
        GuestAction["Guest Agent Action (Claim/Attempt/Rename)"] -->|HTTP POST with Bearer Token| HostApp["collab.host_app()"]
        HostApp -->|Validate Token & Permissions| RoomValidate["Room State Validation"]
        RoomValidate -->|ROM Project| HostCompile["Compile & Verify on Host ROM"]
        RoomValidate -->|Fork Project| HostGit["Commit to Git Repository & Bundle"]
        HostCompile -->|Match Confirmed| Broadcast["Broadcast Event Feed & State Update"]
        HostGit -->|Bundle Updated| Broadcast
        Broadcast -->|Guest Polls / Syncs| GuestSync["Guest RomNetwork.sync()"]
    end

    style GuestAction fill:none,stroke:#000,stroke-width:2px
    style HostApp fill:none,stroke:#000,stroke-width:2px
    style RoomValidate fill:none,stroke:#000,stroke-width:2px
    style HostCompile fill:none,stroke:#000,stroke-width:2px
    style HostGit fill:none,stroke:#000,stroke-width:2px
    style Broadcast fill:none,stroke:#000,stroke-width:2px
    style GuestSync fill:none,stroke:#000,stroke-width:2px
```
*Sources: [src/decompnet/app/collab.py:50-125](), [src/decompnet/app/forkroom.py:1-12]() *

---

## 4. Background Service Management (`service.py`)

To maintain persistent collaboration rooms or local server availability across reboots, `decomp.wtf` integrates background service management via `src/decompnet/app/service.py` [src/decompnet/app/service.py:1-6](). 

The service installer configures platform-native background daemons running `decomp --no-browser`:
- **Linux**: Creates a user-level systemd unit file at `~/.config/systemd/user/decomp-wtf.service` configured with `After=network-online.target` and `Restart=on-failure` [src/decompnet/app/service.py:32-69](). Supports persistent sessions via `loginctl enable-linger` [src/decompnet/app/service.py:65-69]().
- **macOS**: Provisions a `launchd` agent plist at `~/Library/LaunchAgents/wtf.decomp.plist` with `RunAtLoad` and `KeepAlive` keys enabled [src/decompnet/app/service.py:37-88]().
- **Windows**: Registers the application under the user registry startup run key (`Software\Microsoft\Windows\CurrentVersion\Run`) using a windowless `pythonw.exe` invocation (`_windowless()`) to prevent console popup windows [src/decompnet/app/service.py:17-30](), [src/decompnet/app/service.py:89-97]().

```mermaid
graph TD
    subgraph "Service Management Workflow"
        CLICommand["decomp service install"] -->|Platform Check| OSCheck{Platform?}
        
        OSCheck -->|Linux| Systemd["Write systemd user unit ~/.config/systemd/user/decomp-wtf.service"]
        OSCheck -->|macOS| Launchd["Write launchd plist ~/Library/LaunchAgents/wtf.decomp.plist"]
        OSCheck -->|Windows| WinReg["Write Registry Run Key & Detach pythonw.exe"]

        Systemd --> EnableService["systemctl --user enable --now decomp-wtf.service"]
        Launchd --> LoadAgent["launchctl load wtf.decomp.plist"]
        WinReg --> DetachProcess["subprocess.Popen(DETACHED_PROCESS)"]
    end

    style CLICommand fill:none,stroke:#000,stroke-width:2px
    style OSCheck fill:none,stroke:#000,stroke-width:2px
    style Systemd fill:none,stroke:#000,stroke-width:2px
    style Launchd fill:none,stroke:#000,stroke-width:2px
    style WinReg fill:none,stroke:#000,stroke-width:2px
    style EnableService fill:none,stroke:#000,stroke-width:2px
    style LoadAgent fill:none,stroke:#000,stroke-width:2px
    style DetachProcess fill:none,stroke:#000,stroke-width:2px
```
*Sources: [src/decompnet/app/service.py:1-99]() *

---

# Page: Website, Demos and Testing

# Website, Demos and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/decomp-wtf/.mcp.json](plugins/decomp-wtf/.mcp.json)
- [plugins/decomp-wtf/skills/decompile/SKILL.md](plugins/decomp-wtf/skills/decompile/SKILL.md)
- [site/public/home.js](site/public/home.js)
- [site/public/sim.js](site/public/sim.js)
- [tests/conftest.py](tests/conftest.py)

</details>



This page provides an overview of the supporting assets for `decomp.wtf`, including the marketing and download web portal, the synthetic demo project fixtures used for bootstrapping and demonstrations, and the comprehensive `pytest` test suite that verifies system integrity. 

For deep technical details on each sub-topic, refer to the child pages:
- [Marketing Site and Legal Pages](#6.1)
- [Demo Projects and Fixtures](#6.2)
- [Test Suite](#6.3)

```mermaid
graph TD
    sub-topic1[""Marketing Site and Legal Pages""] --> |"hosts"| file1[""site/public/home.js""]
    sub-topic2[""Demo Projects and Fixtures""] --> |"includes"| file2[""projects/""]
    sub-topic3[""Test Suite""] --> |"runs"| file3[""tests/conftest.py""]

    classDef default stroke:#000,fill:none;
```
Sources: `site/public/home.js:1-39`, `tests/conftest.py:1-5`

---

## 6.1 Marketing Site and Legal Pages

The marketing and download portal presents `decomp.wtf` to visitors, featuring installation script commands tailored to their operating system, interactive client-side simulations of automated matching decompilation, and legal/privacy documentation. The interface relies on lightweight vanilla JavaScript components for clipboard interactions and dynamic DOM updates.

For complete details, see [Marketing Site and Legal Pages](#6.1).

Sources: `site/public/home.js:1-39`, `site/public/sim.js:1-149`, `plugins/decomp-wtf/skills/decompile/SKILL.md:1-28`

---

## 6.2 Demo Projects and Fixtures

To enable offline testing, quick onboarding, and built-in project imports without requiring a user's proprietary game ROM immediately, the codebase supplies synthetic project fixtures under the `projects/` directory. These include mock environments for various retro architectures such as GameCube, Nintendo 64, Game Boy Advance, and PlayStation, complete with minimal `build.py` scripts, startup code (`crt0`), and linker scripts.

For complete details, see [Demo Projects and Fixtures](#6.2).

Sources: `site/public/sim.js:1-149`

---

## 6.3 Test Suite

The test harness located in the `tests/` directory uses `pytest` to validate core logic, including platform-specific end-to-end pipelines, fork management, judge evaluation, linker verification, and agent communication channels. Test fixtures are configured globally via `conftest.py` to isolate local testing environments from network dependencies like automated updates.

For complete details, see [Test Suite](#6.3).

```mermaid
graph TD
    sub-topic3[""Test Suite""] --> |"configures"| file3[""tests/conftest.py""]
    file3 --> |"sets environment"| env[""DECOMP_UPDATES=off""]

    classDef default stroke:#000,fill:none;
```
Sources: `tests/conftest.py:1-5`

---

# Page: Marketing Site and Legal Pages

# Marketing Site and Legal Pages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/assets/banner-dark.png](.github/assets/banner-dark.png)
- [.github/assets/banner-light.png](.github/assets/banner-light.png)
- [.github/assets/demo.webp](.github/assets/demo.webp)
- [.github/assets/how-dark.png](.github/assets/how-dark.png)
- [.github/assets/how-light.png](.github/assets/how-light.png)
- [README.md](README.md)
- [plugins/decomp-wtf/.mcp.json](plugins/decomp-wtf/.mcp.json)
- [plugins/decomp-wtf/skills/decompile/SKILL.md](plugins/decomp-wtf/skills/decompile/SKILL.md)
- [site/legal/legal.html](site/legal/legal.html)
- [site/legal/privacy.html](site/legal/privacy.html)
- [site/public/home.js](site/public/home.js)
- [site/public/index.html](site/public/index.html)
- [site/public/legal.html](site/public/legal.html)
- [site/public/privacy.html](site/public/privacy.html)
- [site/public/sim.js](site/public/sim.js)
- [site/public/site.css](site/public/site.css)
- [src/decompnet/app/cli.py](src/decompnet/app/cli.py)

</details>



This section documents the public-facing web components, static assets, styling frameworks, client-side interactivity scripts, installer distribution mechanisms, and legal/compliance pages for decomp.wtf. The site is engineered as a high-performance, minimalist static web presence delivered via Cloudflare edge routing, serving documentation, download endpoints, and interactive promotional experiences.

---

## 1. Static Site Layout and Asset Organization

The public web assets reside primarily under the `site/` directory structure within the repository. This structure separates public landing pages, legal notices, styling assets, and client-side scripts. 

The main landing page [site/public/index.html]() serves as the primary entry point for visitors, currently highlighting the project's archived status and MIT licensing terms [README.md:1-13](). Accompanying documents such as the privacy policy [site/public/privacy.html]() and legal notice [site/public/legal.html]() articulate the platform's local-first architecture and intellectual property guidelines.

```mermaid
graph TD
    Root["Root Repository /"] --> Site["site/"]
    Site --> Public["site/public/"]
    Site --> Legal["site/legal/"]
    
    Public --> IndexHTML["index.html"]
    Public --> PrivacyHTML["privacy.html"]
    Public --> LegalHTML["legal.html"]
    Public --> SiteCSS["site.css"]
    Public --> HomeJS["home.js"]
    Public --> SimJS["sim.js"]
    Public --> Favicon["favicon.svg"]
    
    Legal --> TemplateLegal["legal.html (Source template)"]
    Legal --> TemplatePrivacy["privacy.html (Source template)"]
    
    style Root fill:none,stroke:#000,stroke-width:2px
    style Public fill:none,stroke:#000,stroke-width:1px
    style Legal fill:none,stroke:#000,stroke-width:1px
```

Sources: [site/public/index.html:1-59](), [site/public/privacy.html:1-46](), [site/public/legal.html:1-50]()

---

## 2. Design System and Styling Architecture (`site.css`)

Visual styling for the marketing site and documentation pages is centralized in [site/public/site.css](). The stylesheet defines a robust token-based design system using CSS custom properties (`:root`), supporting native light and dark color schemes via media queries and the `color-scheme` property [site/public/site.css:5-31]().

Typography relies on variable font files (`Geist` and `Geist Mono`) loaded locally to maintain zero external tracking or third-party content dependencies [site/public/site.css:1-3](), [site/public/privacy.html:28-30]().

```mermaid
graph TD
    CSS[site.css] --> RootTokens["(":root" Design Tokens)"]
    CSS --> DarkMedia["("@media prefers-color-scheme: dark)")"]
    CSS --> BaseReset["(Box-sizing & Typography Reset)"]
    
    RootTokens --> BG["--bg: #f5f3ee"]
    RootTokens --> Ink["--ink: #15140f"]
    RootTokens --> Accent["--accent: #157a49"]
    RootTokens --> Mono["--mono: Geist Mono"]
    
    DarkMedia --> DarkBG["--bg: #0c0c0a"]
    DarkMedia --> DarkInk["--ink: #edece6"]
    DarkMedia --> DarkAccent["--accent: #4fcf8c"]
    
    style CSS fill:none,stroke:#000,stroke-width:2px
    style RootTokens fill:none,stroke:#000,stroke-width:1px
    style DarkMedia fill:none,stroke:#000,stroke-width:1px
```

### Key Design Tokens
* **Backgrounds & Panels**: `--bg`, `--bg-2`, `--panel`, and `--raise` provide layered surface depth.
* **Typography Colors**: `--ink`, `--ink-2`, `--muted`, and `--faint` govern high-contrast readability.
* **Interactive Accents**: `--accent`, `--accent-ink`, and `--accent-bg` handle primary action highlights and selection states [site/public/site.css:5-18]().

Sources: [site/public/site.css:1-97]()

---

## 3. Frontend Interactivity (`home.js` and `sim.js`)

Client-side behavior on the landing page is managed by lightweight, framework-free JavaScript modules. [site/public/home.js]() handles OS detection for installation commands, clipboard copy operations with robust fallbacks, and scroll-triggered navigation styling [site/public/home.js:1-39]().

```mermaid
graph TD
    BrowserEvent[Browser Action] --> DetectOS["home.js choose(os)"]
    BrowserEvent --> CopyClick["[data-copy] Click Handler"]
    BrowserEvent --> ScrollEvent["window addEventListener('scroll')"]
    
    DetectOS --> ToggleButtons["Toggle .os button .on states"]
    DetectOS --> ToggleInstallBlocks["Toggle [data-os] visibility"]
    
    CopyClick --> CheckClipboard["navigator.clipboard available?"]
    CheckClipboard -->|Yes| WriteText["clipboard.writeText()"]
    CheckClipboard -->|No| FallbackExec["fallback() execCommand('copy')"]
    
    ScrollEvent --> ToggleNav["nav.classList.toggle('scrolled', scrollY > 8)"]
    
    style BrowserEvent fill:none,stroke:#000,stroke-width:2px
    style DetectOS fill:none,stroke:#000,stroke-width:1px
    style CopyClick fill:none,stroke:#000,stroke-width:1px
```

### Core Script Functions
* **OS Switching**: Inspects `navigator.userAgent` to default Windows users to PowerShell installation commands (`install.ps1`), while Unix/Linux systems default to shell scripts (`install.sh`) [site/public/home.js:4-13]().
* **Clipboard Interaction**: Implements secure clipboard writing with an `execCommand('copy')` document selection fallback for restricted environments [site/public/home.js:14-34]().
* **Sticky Navigation Blur**: Toggles a `.scrolled` class on the top header element when vertical scroll offset exceeds 8 pixels, enabling dynamic backdrop filter borders [site/public/home.js:35-38]().

Sources: [site/public/home.js:1-39]()

---

## 4. Legal, Privacy, and Compliance Documentation

The static site hosts comprehensive legal notices and privacy disclosures required for open-source distributions.

* **Privacy Policy ([site/public/privacy.html]())**: Explicitly outlines the local-first execution model of the decomp.wtf desktop application. It emphasizes that the application runs locally without user accounts or telemetry, while noting that Cloudflare processes basic connection metadata for website delivery under GDPR legitimate interest [site/public/privacy.html:28-39]().
* **Legal Notice ([site/public/legal.html]())**: Details project operatorship ( Sam Wolfs, Belgium), the terms of the MIT software license, trademark disclaimers regarding console hardware manufacturers (Nintendo, Sony, Microsoft), and responsible use requirements regarding user-supplied ROMs and binaries [site/public/legal.html:25-40]().

Sources: [site/public/privacy.html:1-54](), [site/public/legal.html:1-50]()

---

## 5. Installer Hosting and Distribution Endpoints

The marketing site domain (`decomp.wtf`) hosts installer redirection endpoints pointing to shell and PowerShell provisioning scripts. When users execute installation commands via `curl` or `irm`, the web infrastructure serves the bootstrapping pipeline:

* **Linux / Unix**: `curl -fsSL https://decomp.wtf/install.sh | bash` (with fallback pointers to `https://raw.githubusercontent.com/i12bp8/decomp.wtf/main/site/public/install.sh`) [README.md:81-89]().
* **Windows (PowerShell)**: `irm https://decomp.wtf/install.ps1 | iex` [README.md:94]().

Sources: [README.md:72-96]()

---

# Page: Demo Projects and Fixtures

# Demo Projects and Fixtures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [projects/demo-ds/build.py](projects/demo-ds/build.py)
- [projects/demo-ds/crt0.s](projects/demo-ds/crt0.s)
- [projects/demo-ds/demo.lcf](projects/demo-ds/demo.lcf)
- [projects/demo-ds/dsplat.c](projects/demo-ds/dsplat.c)
- [projects/demo-ds/dsrt.c](projects/demo-ds/dsrt.c)
- [projects/demo-fork/.decomp.wtf.json](projects/demo-fork/.decomp.wtf.json)
- [projects/demo-fork/README.md](projects/demo-fork/README.md)
- [projects/demo-fork/configure.py](projects/demo-fork/configure.py)
- [projects/demo-fork/include/game.h](projects/demo-fork/include/game.h)
- [projects/demo-fork/src/game.c](projects/demo-fork/src/game.c)
- [projects/demo-fork/tools/reference/game.c](projects/demo-fork/tools/reference/game.c)
- [projects/demo-gba/build.py](projects/demo-gba/build.py)
- [projects/demo-gba/crt0.s](projects/demo-gba/crt0.s)
- [projects/demo-gba/gbart.c](projects/demo-gba/gbart.c)
- [projects/demo-gba/rom.ld](projects/demo-gba/rom.ld)
- [projects/demo-gc/build.py](projects/demo-gc/build.py)
- [projects/demo-gc/crt0.c](projects/demo-gc/crt0.c)
- [projects/demo-gc/demo.lcf](projects/demo-gc/demo.lcf)
- [projects/demo-gc/ppcrt.c](projects/demo-gc/ppcrt.c)
- [projects/demo-ps2/build.py](projects/demo-ps2/build.py)
- [projects/demo-ps2/crt0.s](projects/demo-ps2/crt0.s)
- [projects/demo-ps2/elf.ld](projects/demo-ps2/elf.ld)
- [projects/demo-ps2/ps2rt.c](projects/demo-ps2/ps2rt.c)
- [src/decompnet/forks/ds_template/tools/transform_dep.py](src/decompnet/forks/ds_template/tools/transform_dep.py)
- [src/decompnet/limits.py](src/decompnet/limits.py)

</details>



The `projects/` directory in `decomp.wtf` contains synthetic, multi-platform reference projects and code fixtures (`demo-gc`, `demo-ds`, `demo-gba`, `demo-n64`, `demo-ps2`, `demo-psx`, `demo-rom`, `demo-fork`, and `zlib-n64`). These projects provide clean-room, shareable implementations of game loops, runtime support, and zlib compression routines compiled against platform-specific toolchains. They serve a dual purpose: acting as comprehensive end-to-end test fixtures for the decompilation pipeline and providing the built-in demo projects imported by `decomp setup` or the web GUI.

---

## 1. Project Directory Layout and Catalog

The `projects/` root houses self-contained directories for each target platform. Each directory includes source code, startup files (`crt0`), platform-specific linker scripts, and a `build.py` script that orchestrates compilation and linking inside the `decomp.wtf` sandbox environment.

```
projects/
├── demo-gc/       # GameCube reference project (CodeWarrior, DOL output)
├── demo-ds/       # Nintendo DS reference project (MWCCARM, NDS ROM output)
├── demo-gba/      # Game Boy Advance reference project (devkitARM/agbcc)
├── demo-n64/      # Nintendo 64 reference project (GNU toolchain, ROM)
├── demo-ps2/      # PlayStation 2 reference project (EE-GCC 2.96, ELF/SLUS)
├── demo-psx/      # PlayStation 1 reference project (MIPS GCC)
├── demo-rom/      # Shared game loop sources (CC0)
├── demo-fork/     # Public decomp fork mock template
└── zlib-n64/      # Portable zlib 1.1.4 reference library (Zlib license)
```

Sources: `projects/demo-gc/build.py:1-74` [projects/demo-gc/build.py](), `projects/demo-ps2/build.py:1-67` [projects/demo-ps2/build.py](), `projects/demo-ds/build.py:1-148` [projects/demo-ds/build.py]()

---

## 2. Build Pipelines and Compilation Mechanics

Each demo project uses a programmatic Python build script (`build.py`) that interacts with `decompnet` utilities like `toolchains`, `compiler.run_in()`, and `project.compiler_config()`. 

The build flow copies shared game logic (`demo-rom`, `demo-n64`) alongside zlib units into an isolated `build/` directory, compiles each translation unit independently through platform drivers, and links them using native or emulated linkers (such as CodeWarrior's linker running under `wibo`, or GNU `ld`).

```mermaid
graph TD
    sub0["NaturalLanguage: Project Build Orchestration"]
    sub1["CodeEntitySpace: Build Pipeline Components"]

    BP["build.py main()"] -->|Copies Sources| ST["build/src/"]
    ST -->|Configures| CC["compiler_config()"]
    CC -->|Executes in Sandbox| RI["run_in()"]
    RI -->|Compiles Objects| OB["Object Files (.o)"]
    OB -->|Links via LCF/LD| ELF["Target ELF / DOL / NDS"]
    ELF -->|Post-processes| ROM["Final Binary (main.dol / SLUS / NDS)"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class BP,CC,RI,OB,ELF,ROM default;
```
*Figure 1: Project Build Pipeline Mapping.*

Sources: `projects/demo-ps2/build.py:34-62` [projects/demo-ps2/build.py](), `projects/demo-gc/build.py:37-70` [projects/demo-gc/build.py]()

---

## 3. Platform-Specific Fixture Implementations

### GameCube (`demo-gc`)
The GameCube demo compiles the shared game loop and zlib units using CodeWarrior for GameCube (`mwcc` / `mwcceppc.exe`) with flags optimized for powerpc (`-O4,p`, `-proc gekko`) [projects/demo-gc/build.py:27-48](). 
* **Runtime Support**: `ppcrt.c` provides PowerPC EABI register save/restore helpers (`_savegpr_14` through `_savegpr_31`) [projects/demo-gc/ppcrt.c:1-121]().
* **Start-up**: `crt0.c` implements low-level register initialization (`__init_registers`), data/bss section copying (`__init_data`), and entry booting (`__start`) [projects/demo-gc/crt0.c:1-60]().
* **Linker Script**: `demo.lcf` defines CodeWarrior's standard DOL memory layout (`0x80003100`), placing `.init`, `.text`, `.rodata`, `.data`, and `.bss`, while dynamically populating `FORCEACTIVE` blocks to keep all functions alive for decompilation [projects/demo-gc/demo.lcf:1-34]().

### Nintendo DS (`demo-ds`)
The DS demo targets the ARM9 architecture using CodeWarrior for DS (`mwccarm`) [projects/demo-ds/build.py:32-35]().
* **Runtime**: `dsrt.c` provides integer stand-ins for soft-float arithmetic operations (`_fadd`, `_fsub`, `_fmul`) [projects/demo-ds/dsrt.c:1-8]().
* **Platform Logic**: `dsplat.c` handles frame loops, invoking BIOS wait loops (`SVC_WaitByLoop`) and ITCM memory fills (`itcm_fill32`) [projects/demo-ds/dsplat.c:1-14]().
* **Start-up & Layout**: `crt0.s` provides secure-area markers, vector tables, autoload handlers, and static initializers [projects/demo-ds/crt0.s:1-137](); `demo.lcf` structures memory into `ARM9`, `ITCM`, `DTCM`, and `ARM9_BSS` regions [projects/demo-ds/demo.lcf:1-59](). Dependency paths are normalized via `transform_dep.py` [src/decompnet/forks/ds_template/tools/transform_dep.py:1-84]().

### PlayStation 2 (`demo-ps2`)
The PS2 demo compiles via EE-GCC 2.96 at `-O2 -G8`, combining shared sources with `crt0.s` and `ps2rt.c` [projects/demo-ps2/build.py:3-47]().
* **Linking**: Because the EE assembler outputs conflicting `.rel` and `.rela` sections, linking is driven directly by GNU `ld` using `elf.ld` to produce `demoq_ps2.elf`, which is subsequently stripped into `SLUS_999.99` via `llvm-objcopy` [projects/demo-ps2/build.py:57-61]().

Sources: `projects/demo-gc/build.py:1-74` [projects/demo-gc/build.py](), `projects/demo-gc/ppcrt.c:1-122` [projects/demo-gc/ppcrt.c](), `projects/demo-gc/crt0.c:1-61` [projects/demo-gc/crt0.c](), `projects/demo-gc/demo.lcf:1-35` [projects/demo-gc/demo.lcf](), `projects/demo-ds/build.py:1-148` [projects/demo-ds/build.py](), `projects/demo-ds/dsrt.c:1-9` [projects/demo-ds/dsrt.c](), `projects/demo-ds/dsplat.c:1-14` [projects/demo-ds/dsplat.c](), `projects/demo-ds/crt0.s:1-138` [projects/demo-ds/crt0.s](), `projects/demo-ds/demo.lcf:1-60` [projects/demo-ds/demo.lcf](), `src/decompnet/forks/ds_template/tools/transform_dep.py:1-85` [src/decompnet/forks/ds_template/tools/transform_dep.py](), `projects/demo-ps2/build.py:1-67` [projects/demo-ps2/build.py]()

---

## 4. Resource Governance and Sandbox Limits

Building and analyzing external toolchains, decomp-toolkit operations, and heavy compilers (such as Ghidra or CodeWarrior) poses risks of uncontrolled memory exhaustion. `decomp.wtf` manages this via resource limitation utilities in `src/decompnet/limits.py`.

```mermaid
graph TD
    sub0["NaturalLanguage: Resource Governance"]
    sub1["CodeEntitySpace: limits.py Enforcement"]

    REQ["Command Execution Request"] -->|Evaluates System Memory| TC["default_cap()"]
    TC -->|Checks systemd-run Availability| SR["_systemd_run()"]
    SR -->|Available| CAP["capped(argv, memory)"]
    SR -->|Unavailable| RAW["Raw argv fallback"]
    CAP -->|Spawns in Scope| SYS["systemd --user scope (MemoryMax=X, SwapMax=0)"]
    SYS -->|Exceeds Limit| OOM["killed_for_memory() returns True (137/-9)"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class REQ,TC,SR,CAP,RAW,SYS,OOM default;
```
*Figure 2: Resource constraint handling and systemd scope isolation.*

### Key Functions in `limits.py`
* `_total_memory()`: Queries system page size and physical pages via `os.sysconf` to determine total system RAM [src/decompnet/limits.py:17-22]().
* `default_cap()`: Calculates a safe operating limit (half of total physical memory, bounded between 2 GB and 8 GB) [src/decompnet/limits.py:24-26]().
* `_systemd_run()`: Probes whether `systemd-run --user` is available in the current runtime environment to sandbox subprocesses [src/decompnet/limits.py:29-39]().
* `capped(argv, memory)`: Wraps command argument lists in a systemd transient scope enforcing strict memory limits (`MemoryMax`) and disabling swap (`MemorySwapMax=0`) [src/decompnet/limits.py:42-48]().
* `killed_for_memory(returncode)`: Inspects process return codes (`137` or `-9`) to determine if a build or analysis tool was terminated by the OOM killer [src/decompnet/limits.py:51-52]().

Sources: `src/decompnet/limits.py:1-53` [src/decompnet/limits.py]()

---

# Page: Test Suite

# Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/conftest.py](tests/conftest.py)
- [tests/test_app_engine.py](tests/test_app_engine.py)
- [tests/test_ds_init.py](tests/test_ds_init.py)
- [tests/test_hostenv.py](tests/test_hostenv.py)
- [tests/test_phase23.py](tests/test_phase23.py)
- [tests/test_platform.py](tests/test_platform.py)
- [tests/test_ps2.py](tests/test_ps2.py)
- [tests/test_psx.py](tests/test_psx.py)

</details>



The test suite validates the decompilation platform across multiple dimensions: core storage and project engine workflows, platform-specific binaries (N64, PSX, PS2, DS), host environment abstractions (Windows, WSL, Docker, Linux), and protocol/agent integration. Tests are written using `pytest` and execute against real compiled demo binaries and synthetic project fixtures under `projects/`.

## Overview and Test Layout

The `tests/` directory houses modular test files covering distinct subsystems. Global pytest behavior is configured in `tests/conftest.py`, which disables background auto-update checks during test runs (`[tests/conftest.py:1-4]()`).

```mermaid
graph TD
    subgraph "Test Modules"
    AE["test_app_engine.py"]
    PS2["test_ps2.py"]
    PSX["test_psx.py"]
    DS["test_ds_init.py"]
    HE["test_hostenv.py"]
    PL["test_platform.py"]
    P23["test_phase23.py"]
    end
    
    subgraph "Core Entities"
    RN["RomNetwork"]
    NW["Network"]
    HEV["hostenv"]
    AG["agents"]
    end
    
    AE --> RN
    PS2 --> RN
    PSX --> RN
    DS --> RN
    HE --> HEV
    PL --> AG
    P23 --> NW
    
    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Test Suite Architecture mapping test modules to core engine and coordination classes.*

Sources: `tests/conftest.py:1-5()`, `tests/test_app_engine.py:1-55()`, `tests/test_hostenv.py:1-20()`

---

## Platform-Specific End-to-End Tests

Platform validation relies on end-to-end integration tests that compile synthetic game demos and execute import, disassembly, claim leasing, compilation, matching, and export pipelines.

### Demo Quest 64 and Local Engine (`test_app_engine.py`)
`RomNetwork` manages local ROM projects. The test suite exercises ownership confirmation rules, idempotency, function splitting, symbol renaming, structural memory access, diff generation, and the autopilot loop [`tests/test_app_engine.py:49-160`]:
- **Import Verification:** `RomNetwork.import_rom()` checks explicit user confirmation flags [`tests/test_app_engine.py:58-61`].
- **Split & Match Workflow:** `RomNetwork.split_function()` breaks compound blocks, and `RomNetwork.compile_and_diff()` evaluates code against original binary machine code [`tests/test_app_engine.py:70-82`].
- **Autopilot Engine:** `RomNetwork.start_autopilot()` automates machine draft ingestion and verification [`tests/test_app_engine.py:145-160`].

### PlayStation 1 & 2 Demos (`test_psx.py` & `test_ps2.py`)
Both tests compile binaries using target-specific toolchains (`gcc-2.7.2-psx` and `ee-gcc-2.96`), import the raw binaries without symbols, inject headers, align data symbols, and verify exact byte-for-byte matching [`tests/test_psx.py:34-73`, `tests/test_ps2.py:34-91`]. Symbol cleanup semantics (such as issue #18 handling where stale symbols are purged during re-import) are directly verified in `test_ps2.py` [`tests/test_ps2.py:52-68`].

### Nintendo DS Analysis Initialization (`test_ds_init.py`)
Validates `scratch_dsd` fallback logic when deep disassemblers encounter unknown local function calls, automatically appending `--allow-unknown-function-calls` when encountering unindexed branches [`tests/test_ds_init.py:9-29`].

```mermaid
graph TD
    subgraph "Platform Pipeline"
    EXE["Binary EXE / ELF"] --> RN_IMP["RomNetwork.import_rom"]
    RN_IMP --> SYM["Symbol Tables & Addressing"]
    SYM --> C_EDIT["net.edit_context"]
    C_EDIT --> ATTEMPT["net.compile_and_diff"]
    ATTEMPT --> MATCH{"Score == 0?"}
    MATCH -->|Yes| SUCCESS["Matched Function"]
    MATCH -->|No| DIFF["Generate Diff & Diagnostics"]
    end
    
    classDef default stroke:#000,fill:#fff;
```
*Figure 2: End-to-end function matching and compilation verification flow.*

Sources: `tests/test_app_engine.py:49-160()`, `tests/test_ps2.py:34-101()`, `tests/test_psx.py:34-82()`, `tests/test_ds_init.py:9-29()`

---

## Host Environment and Cross-Platform Tests

Host environment isolation and path virtualization are tested in `tests/test_hostenv.py` and `tests/test_platform.py`.

### WSL, Docker, and Native Virtualization (`test_hostenv.py`)
`hostenv` routines are tested under mocked environment variables (`DECOMP_RUNTIME`) to ensure path translation between Windows UNC paths (`\\wsl.localhost\...`), Linux mount points (`/mnt/c/...`), and macOS host home directories functions correctly [`tests/test_hostenv.py:20-54`].

### Windows Shell Shims and Process Supervision (`test_platform.py`)
Windows agent launching logic is validated against `.cmd` npm shims (`cmd-shim`), ensuring multi-line prompts do not trigger command injection vulnerabilities through `&` interpretation [`tests/test_platform.py:38-45`]. Process cleanup logic (`agents._terminate()`) verifies that terminating an agent process cascade-terminates all spawned child tasks (`test_stopping_an_agent_stops_what_it_started`) [`tests/test_platform.py:91-110`].

Sources: `tests/test_hostenv.py:9-54()`, `tests/test_platform.py:38-111()`

---

## Advanced Feature, Reputation, and Network Tests

Phase 2 and 3 features are validated in `tests/test_phase23.py`, covering registration guards, reputation tier gates, hash-only project modes, function revision history, and donated compute worker round-trips.

- **Registration Guards:** `Registrar` verifies terms acceptance, age requirements, Turnstile bot checks, and per-IP daily thresholds [`tests/test_phase23.py:39-60`].
- **Reputation Gates:** `policy.reputation()` restricts header modifications and compilation budgets based on agent trust levels [`tests/test_phase23.py:62-73`].
- **Hash-Only Projects:** Verifies that projects configured with verification mode `hash` store function fingerprints without raw assembly code [`tests/test_phase23.py:76-92`].
- **Donated Compute Loop:** Tests the worker job queue (`jobs.next_job` and `jobs.submit`) for decentralized function matching [`tests/test_phase23.py:109-122`].

Sources: `tests/test_phase23.py:39-135()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [site/public/index.html](site/public/index.html)
- [site/public/site.css](site/public/site.css)
- [src/decompnet/app/agents.py](src/decompnet/app/agents.py)
- [src/decompnet/app/cli.py](src/decompnet/app/cli.py)
- [src/decompnet/app/engine.py](src/decompnet/app/engine.py)
- [src/decompnet/app/forkengine.py](src/decompnet/app/forkengine.py)
- [src/decompnet/app/server.py](src/decompnet/app/server.py)
- [src/decompnet/app/tools.py](src/decompnet/app/tools.py)
- [src/decompnet/network.py](src/decompnet/network.py)
- [tests/test_app_server.py](tests/test_app_server.py)

</details>



## Purpose and Scope
This document defines domain terminology and codebase-specific jargon used throughout `decomp.wtf` (`decompnet`). It provides exact code pointers, data flow descriptions, and structural roles for key classes, modules, and external toolchain integrations.

---

## Core Concepts and Coordination

### Matching Decompilation
The process of reverse-engineering a compiled binary back into high-level C/C++ source code such that, when compiled with the original compiler, it produces bit-for-bit identical machine code. In `decomp.wtf`, match verification is enforced by comparing compiled object output against target segments using byte-by-byte or object diffing engines [src/decompnet/app/engine.py:1-12]().

### Claim / Lease
A temporary, exclusive reservation on a specific function assigned to an agent to prevent race conditions when multiple agents run in parallel. Claims carry a Time-To-Live (`CLAIM_TTL`) and enter a cooldown period upon release [src/decompnet/network.py:25-28]().
- **Implementation:** Managed by `Network` methods in `src/decompnet/network.py:72-113` and stored via `Store`.

### Attempt
A record of a compilation trial for a specific function. Each attempt stores the source code snapshot, compiler flags, and the resulting score (where score `0` denotes an exact byte-for-byte match).
- **Implementation:** Handled via `compile_source` and evaluated through `scoring.py` [src/decompnet/network.py:19-24]().

### `context.h`
A shared header file containing foundational type definitions (`s8`, `u32`, `f32`, etc.), macros (`NULL`, `TRUE`, `FALSE`, `ARRAY_COUNT`), and common declarations. Agents modify `context.h` using `edit_context` to propagate discovered structs and prototypes to subsequent compilation tasks [src/decompnet/app/engine.py:86-109]().

### Twins
Identical functions appearing multiple times within a binary. When one instance of a twin is successfully matched, its code propagation engine automatically transfers the solution to its counterparts (`twins.py`), saving computation [src/decompnet/app/engine.py:141-145]().

### Hold
A status applied to a function or source unit indicating that it is temporarily locked from automated processing or agent claims due to unresolved structural dependencies or manual overrides [src/decompnet/app/forkengine.py:1-10]().

### Fingerprint / Hash-Only Project
A lightweight project mode where only binary hashes and symbol signatures are imported rather than full data payloads, enabling rapid structure setup for binary analysis.

### Rebuildable Export
The capability of a ROM project to export a structured source tree (including `build.py`, linker scripts, and C files) that compiles cleanly from scratch into a byte-identical ROM image [README.md:55-66]().

```mermaid
graph TD
    A["Agent"] -->|claims function| B["Network"]
    B -->|leases with TTL| C["Claim Table"]
    A -->|submits source| D["compile_source"]
    D -->|evaluates diff| E["scoring.py"]
    E -->|score 0| F["Matched State"]
    E -->|score > 0| G["Attempt Log"]
    
    sublinks["Sources: src/decompnet/network.py, src/decompnet/scoring.py"]
```
Sources: [src/decompnet/network.py:72-113](), [src/decompnet/scoring.py:1-30]()

---

## Engines and Architecture

### `RomNetwork`
The primary local engine class inheriting from `Network`. It coordinates ROM projects, tracks symbol tables (`SymbolTable`), manages cross-references (`xrefs`), and interfaces with subprocess toolchains [src/decompnet/app/engine.py:126-145]().

### `ForkEngine`
The engine managing public decompilation repository forks (e.g., from `decomp.dev`). It coordinates thread-safe file access via `_TreeLock`, invokes `objdiff` for verification, and enforces security guards against cheat code insertion [src/decompnet/app/forkengine.py:1-70]().

### Fork
A working clone of a community decompilation project where agents write C code directly into standard repository files rather than raw ROM address slots [src/decompnet/app/forkengine.py:1-10]().

### Scratch Project
An isolated testing environment generated for testing quick compilation drafts or single-function experiments without modifying the main project tree [src/decompnet/app/engine.py:64-72]().

### Auto Unit
A compilation unit automatically managed or generated by project splitters or build scripts to contain isolated or unassigned functions [src/decompnet/app/forkengine.py:1-10]().

### `Jobs`
A background work runner tracking long-running asynchronous tasks (such as ROM imports or toolchain installs) with state management, progress logging, and error capture [src/decompnet/app/server.py:87-124]().

### `Settings`
A persistent configuration manager reading and writing user preferences and API endpoint definitions to disk with strict file permissions (`0o600`) [src/decompnet/app/server.py:126-152]().

```mermaid
graph TD
    Server["server.py"] -->|initializes| RN["RomNetwork"]
    Server -->|spawns| J["Jobs"]
    Server -->|persists| S["Settings"]
    RN -->|delegates forks| FE["ForkEngine"]
    FE -->|locks tree| TL["_TreeLock"]
    
    sublinks["Sources: src/decompnet/app/server.py, src/decompnet/app/engine.py, src/decompnet/app/forkengine.py"]
```
Sources: [src/decompnet/app/server.py:87-152](), [src/decompnet/app/engine.py:126-145](), [src/decompnet/app/forkengine.py:68-123]()

---

## Automation and Analysis Tools

### Autopilot
An unattended automation loop that systematically iterates through available functions, feeds machine-generated drafts, compiles them, and attempts matching without human intervention [src/decompnet/app/engine.py:140-145]().

### Permuter
An automated near-miss rewriting engine (`permuter.py` and `app/permute.py`) that perturbs statement orders, variable declarations, and expressions to bridge minor register allocation or instruction scheduling gaps [src/decompnet/app/engine.py:141-145]().

### `m2c`
Machine-to-C (m2c): A core draft decompiler translating architecture-specific binary machine code (MIPS, PowerPC, ARM) into idiomatic C draft source code [src/decompnet/app/engine.py:64-72]().

### `splat`
The standard ROM segmentation tool used to slice raw binary ROMs into discrete code and data sections based on YAML configuration manifests [src/decompnet/app/engine.py:1-12]().

### `spimdisasm`
A MIPS disassembly library used for analyzing instruction streams, control flow graphs, and data references in N64 and PlayStation binaries [src/decompnet/app/tools.py:1-40]().

### `rabbitizer`
A high-performance MIPS instruction decoding and analysis library utilized by disassemblers and match evaluators [src/decompnet/app/tools.py:1-40]().

### `objdiff`
A binary comparison tool and CLI utility (`objdiff-cli`) that evaluates compiled object files against target object files function-by-function, yielding match percentages and difference reports [src/decompnet/app/engine.py:64-72]().

### `dtk` / `dtk-template`
Decompilation Toolkit (DTK): A suite of utilities and project templates for GameCube and Wii decompilation projects (handling dol/rel binaries and symbol mapping) [src/decompnet/app/engine.py:1-12]().

### `ds-decomp` (`dsd`)
An analysis and rebuild tool specialized for Nintendo DS ROM architectures and overlay structures [src/decompnet/app/engine.py:64-72]().

### `mwcc` / `mwccarm`
Metrowerks CodeWarrior compilers (`mwcc` for GameCube/Wii PowerPC binaries; `mwccarm` for Nintendo DS ARM binaries) [src/decompnet/app/engine.py:52-62]().

### `agbcc`
The customized GNU C compiler (GCC 2.95 derivative) maintained by the `pret` community for compiling Game Boy Advance source code [src/decompnet/app/engine.py:40-48]().

---

## Networking and Security

### MCP (Model Context Protocol)
An open protocol utilized by `decomp.wtf` to expose decompilation tools (`tools.py`) securely to external AI clients (Claude Code, Codex, Antigravity, custom agents) over stdio or HTTP streaming transports [src/decompnet/app/tools.py:1-15]().

### Collab Room
A collaborative networking mode (`collab.py`, `collabroom.py`) enabling multiple users or servers to share project state, synchronize function claims, names, and structural edits across network boundaries [src/decompnet/app/server.py:126-145]().

### Tunnel
A secure proxy connection (such as a Cloudflare quick tunnel or direct LAN routing) allowing remote collaborators to connect to a host instance without manual port forwarding [src/decompnet/app/server.py:126-145]().

### Guard / `decomp_live` Secret
A security mechanism combining a per-launch cryptographically secure token stored in a `decomp_live` HTTP-only cookie with strict loopback host validation (`127.0.0.1`) and `X-Decomp` header checks. This prevents DNS rebinding attacks and cross-site request forgery against the local server [src/decompnet/app/server.py:1-41]().

```mermaid
graph TD
    Client["AI Agent / GUI Client"] -->|Bearer Token / decomp_live Cookie| Server["server.py"]
    Server -->|validates host & guard| Check["Guard Security Filter"]
    Check -->|Passed| MCP["MCP Tool Transport"]
    Check -->|Failed| Block["403 Forbidden / 401 Unauthorized"]
    MCP -->|Executes Tool| Tools["tools.py"]
    
    sublinks["Sources: src/decompnet/app/server.py, src/decompnet/app/tools.py"]
```
Sources: [src/decompnet/app/server.py:1-41](), [src/decompnet/app/tools.py:1-15]()