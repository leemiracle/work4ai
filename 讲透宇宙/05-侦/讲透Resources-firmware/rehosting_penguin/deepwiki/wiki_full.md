# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test_schema.yaml](.github/workflows/test_schema.yaml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docs/schema_doc.md](docs/schema_doc.md)
- [penguin](penguin)
- [pyplugins/analysis/indiv_debug.py](pyplugins/analysis/indiv_debug.py)
- [src/penguin/__main__.py](src/penguin/__main__.py)
- [src/penguin/common.py](src/penguin/common.py)
- [src/penguin/gen_image.py](src/penguin/gen_image.py)
- [src/penguin/manager.py](src/penguin/manager.py)
- [src/penguin/penguin_config/__init__.py](src/penguin/penguin_config/__init__.py)
- [src/penguin/penguin_config/gen_docs.py](src/penguin/penguin_config/gen_docs.py)
- [src/penguin/penguin_config/structure.py](src/penguin/penguin_config/structure.py)
- [src/penguin/penguin_run.py](src/penguin/penguin_run.py)
- [src/penguin/utils.py](src/penguin/utils.py)
- [src/resources/banner.sh](src/resources/banner.sh)
- [src/resources/penguin_install](src/resources/penguin_install)
- [src/resources/penguin_install.local](src/resources/penguin_install.local)

</details>



## Purpose and Scope

This page provides an architectural overview of the Penguin firmware rehosting system. It introduces the system's purpose, major components, and how they interact to enable automated firmware analysis and emulation. For detailed information on specific subsystems, refer to:

- Configuration system details: [Configuration System](#3.1)
- Plugin architecture: [Plugin System](#3.5) and [Plugin Ecosystem](#5)
- Search strategies: [Configuration Exploration and Optimization](#6)
- Build and deployment: [Development and Deployment](#8)

**Sources:** [Dockerfile:1-603](), [src/penguin/__main__.py:1-710](), [src/penguin/penguin_run.py:1-595]()

## What is Penguin?

Penguin is a PANDA-based firmware analysis platform that automates the process of rehosting embedded Linux firmware for dynamic analysis. The system accepts a firmware root filesystem archive as input and generates a validated configuration through static analysis. This configuration drives QEMU-based emulation with extensive instrumentation via a plugin architecture, enabling analysis of firmware behavior including code coverage, system calls, network activity, and device interactions.

The system is designed for target-centric rehosting, where specific rehosting details are stored in a human-readable and editable configuration file [README.md:4-9](). It supports multiple optimization strategies to explore configuration spaces and improve rehosting quality by discovering optimal mitigations for execution failures.

**Sources:** [src/penguin/__main__.py:560-603](), [README.md:1-12]()

## System Architecture

```mermaid
graph TB
    subgraph "Host System"
        WrapperScript["penguin Bash Wrapper<br/>/usr/local/bin/penguin"]
        Docker["Docker Engine"]
        HostFS["Host Filesystem<br/>Project Directories"]
    end
    
    subgraph "Container: rehosting/penguin"
        CLI["Python CLI Entry Point<br/>penguin.__main__.main()"]
        
        subgraph "Configuration Subsystem"
            ConfigLoader["load_config()<br/>penguin_config/__init__.py"]
            GenConfig["fakeroot_gen_config()<br/>gen_config.py"]
            Pydantic["Pydantic Models<br/>penguin_config/structure.py"]
        end
        
        subgraph "Execution Subsystem"
            PandaRunner["PandaRunner.run()<br/>manager.py"]
            RunConfig["run_config()<br/>penguin_run.py"]
            Panda["pandare2.Panda"]
            QEMU["QEMU Process"]
        end
        
        subgraph "Plugin Subsystem"
            PluginMgr["plugins.initialize()<br/>plugins.load_plugins()"]
            Portal["Portal Plugin<br/>pyplugins/portal.py"]
            KFFI["KFFI Plugin<br/>pyplugins/kffi.py"]
            Analysis["Analysis Plugins<br/>pyplugins/analysis/"]
        end
        
        subgraph "Search Subsystem"
            GraphSearch["graph_search()<br/>graph_search.py"]
            GeneticAlg["ga_search()<br/>genetic.py"]
            PatchSearch["patch_search()<br/>patch_search.py"]
            Minimize["minimize()<br/>patch_minimizer.py"]
        end
        
        subgraph "Scoring"
            CalcScore["calculate_score()<br/>manager.py"]
        end
        
        StaticAssets["/igloo_static/<br/>Kernels, Binaries, Libraries"]
    end
    
    WrapperScript -->|"docker run"| Docker
    Docker -->|"mounts volumes"| HostFS
    Docker -->|"starts container"| CLI
    
    CLI -->|"init command"| GenConfig
    CLI -->|"run command"| PandaRunner
    CLI -->|"explore commands"| GraphSearch
    CLI -->|"explore commands"| GeneticAlg
    CLI -->|"explore commands"| PatchSearch
    CLI -->|"minimize command"| Minimize
    
    GenConfig --> ConfigLoader
    PandaRunner --> RunConfig
    RunConfig --> ConfigLoader
    RunConfig --> PluginMgr
    RunConfig --> Panda
    Panda --> QEMU
    
    PluginMgr --> Portal
    PluginMgr --> KFFI
    PluginMgr --> Analysis
    
    RunConfig --> StaticAssets
    QEMU --> StaticAssets
    
    GraphSearch --> PandaRunner
    GeneticAlg --> PandaRunner
    PatchSearch --> PandaRunner
    Minimize --> PandaRunner
    
    PandaRunner --> CalcScore
    
    Portal -.->|"hypercalls"| QEMU
```

**Diagram: High-Level System Architecture**

The Penguin system operates across two execution contexts: the host system and a Docker container. The `penguin` bash wrapper script handles Docker orchestration, volume mounting, and network setup before invoking the containerized Python CLI. The CLI dispatches commands to various subsystems: configuration generation (`fakeroot_gen_config`), direct execution (`PandaRunner.run`), or search strategies (`graph_search`, `ga_search`, `patch_search`, `minimize`). All execution paths converge on `run_config()` which initializes PANDA, loads plugins, and launches QEMU emulation with instrumentation.

**Sources:** [penguin:1-651](), [src/penguin/__main__.py:560-710](), [src/penguin/penguin_run.py:68-534](), [src/penguin/manager.py:158-327]()

## Core Components

### User Interface Layer

The system provides two levels of command-line interface:

1. **Bash Wrapper** (`/usr/local/bin/penguin`): The host-side wrapper script handles Docker operations including volume mapping, network creation, and container lifecycle management [penguin:72-155](). It automatically maps project directories to `/host_projects` paths within the container and rewrites command arguments accordingly [penguin:176-183]().

2. **Python CLI** (`penguin.__main__.main()`): The containerized entry point implements subcommands (`init`, `run`, `explore`, `ga_explore`, `patch_explore`, `minimize`, `guest_cmd`, `shell`, `docs`) and dispatches to appropriate handlers.

**Key Functions:**
- `run_from_config()` at [src/penguin/__main__.py:52-115]()
- `explore_from_config()` at [src/penguin/__main__.py:116-150]()
- `_setup_explore_dirs()` at [src/penguin/__main__.py:164-195]()

**Sources:** [penguin:1-651](), [src/penguin/__main__.py:1-710]()

### Configuration System

The configuration system uses Pydantic models for schema validation and supports a patching mechanism for configuration composition:

```mermaid
graph LR
    RawYAML["config.yaml<br/>User Configuration"]
    Patches["patch_*.yaml<br/>Overlay Patches"]
    Loader["load_config()"]
    Models["Pydantic Models<br/>structure.Main<br/>structure.Patch"]
    Validator["_validate_config()"]
    MergedConfig["Validated Config Dict"]
    
    RawYAML --> Loader
    Patches --> Loader
    Loader --> Models
    Models --> Validator
    Validator --> MergedConfig
```

**Diagram: Configuration Loading Pipeline**

The `load_config()` function in [src/penguin/penguin_config/__init__.py:194-254]() orchestrates the loading process:

1. Parse base `config.yaml` using `CoreLoader` [src/penguin/penguin_config/__init__.py:196-197]().
2. Discover and apply `patch_*.yaml` files if `core.auto_patching` is enabled [src/penguin/penguin_config/__init__.py:204-213]().
3. Validate against Pydantic schema (`structure.Main`) [src/penguin/penguin_config/__init__.py:181-182]().
4. Resolve kernel path via `get_kernel()` [src/penguin/penguin_config/__init__.py:236]().

The `patch_config()` function at [src/penguin/common.py:57-182]() implements recursive dictionary merging with conflict detection and provenance tracking via an `origin_map`.

**Sources:** [src/penguin/penguin_config/__init__.py:1-283](), [src/penguin/common.py:57-182](), [src/penguin/penguin_config/structure.py:97-226]()

### Execution Environment

The execution environment consists of the PANDA emulator, QEMU backend, and guest filesystem provisioning:

```mermaid
graph TB
    RunConfig["run_config()<br/>penguin_run.py:68"]
    LoadConfig["load_config()"]
    HashImage["hash_image_inputs()"]
    
    subgraph "Image Generation"
        CheckCache{"Image<br/>Cached?"}
        MakeImage["make_image()<br/>gen_image.py"]
        QCOW["image_HASH.qcow2"]
    end
    
    subgraph "PANDA Setup"
        PandaInit["Panda()<br/>pandare2"]
        LoadOSI["load_plugin('osi')"]
        LoadOSILinux["load_plugin('osi_linux')"]
        PluginInit["plugins.initialize()"]
    end
    
    subgraph "QEMU Execution"
        BuildArgs["Build QEMU Args<br/>Kernel, Append, Devices"]
        PandaRun["panda.run()"]
    end
    
    RunConfig --> LoadConfig
    LoadConfig --> HashImage
    HashImage --> CheckCache
    CheckCache -->|No| MakeImage
    CheckCache -->|Yes| QCOW
    MakeImage --> QCOW
    
    RunConfig --> PandaInit
    PandaInit --> LoadOSI
    LoadOSI --> LoadOSILinux
    LoadOSILinux --> PluginInit
    
    PluginInit --> BuildArgs
    QCOW --> BuildArgs
    BuildArgs --> PandaRun
```

**Diagram: Execution Flow**

The `run_config()` function at [src/penguin/penguin_run.py:68-534]() manages the complete execution lifecycle:

1. **Configuration Loading**: Load and validate configuration with `load_config()` at [src/penguin/penguin_run.py:111-115]().
2. **Image Caching**: Hash input configuration via `hash_image_inputs()` and check for cached QCOW2 image at [src/penguin/penguin_run.py:164-166]().
3. **Image Generation**: If not cached, `make_image()` creates a padded ext4 filesystem populated from the tarball with `/igloo/` infrastructure added [src/penguin/gen_image.py:119-179]().
4. **PANDA Initialization**: Create `Panda` instance and load plugins via `plugins.initialize()` [src/penguin/penguin_run.py:422-457]().
5. **Execution**: Launch QEMU via `panda.run()` [src/penguin/penguin_run.py:516-533]().

**Sources:** [src/penguin/penguin_run.py:68-595](), [src/penguin/gen_image.py:60-179]()

### Search and Optimization

Penguin implements multiple strategies for configuration space exploration:

```mermaid
graph TB
    BaseConfig["Base Configuration<br/>config.yaml"]
    
    subgraph "Search Strategies"
        GraphSearch["graph_search()<br/>ConfigurationGraph<br/>Failure → Mitigation"]
        GASearch["ga_search()<br/>ConfigPopulation<br/>Genetic Operators"]
        PatchSearch["patch_search()<br/>Multi-Armed Bandit<br/>Thompson Sampling"]
        Minimize["minimize()<br/>Binary Search<br/>Patch Removal"]
    end
    
    subgraph "Shared Infrastructure"
        ConfigSearchBase["ConfigSearch<br/>Base Class"]
        PandaRunner2["PandaRunner.run()"]
        FailureAnalysis["analyze_failures()<br/>find_mitigations()"]
        ScoreCalc["calculate_score()"]
    end
    
    Optimized["Optimized Configurations<br/>Best/Minimal Results"]
    
    BaseConfig --> GraphSearch
    BaseConfig --> GASearch
    BaseConfig --> PatchSearch
    BaseConfig --> Minimize
    
    GraphSearch --> ConfigSearchBase
    GASearch --> ConfigSearchBase
    PatchSearch --> ConfigSearchBase
    Minimize --> ConfigSearchBase
    
    ConfigSearchBase --> FailureAnalysis
    ConfigSearchBase --> PandaRunner2
    PandaRunner2 --> ScoreCalc
    ScoreCalc --> FailureAnalysis
    
    GraphSearch --> Optimized
    GASearch --> Optimized
    PatchSearch --> Optimized
    Minimize --> Optimized
```

**Diagram: Search Strategy Architecture**

Search strategies are dispatched from the CLI [src/penguin/__main__.py:125-147]() and evaluate results using a multi-dimensional scoring system defined in `SCORE_CATEGORIES` [src/penguin/manager.py:28-38]():

- **Scoring Dimensions**: `execs`, `bound_sockets`, `devices_accessed`, `processes_run`, `modules_loaded`, `blocks_covered`, `script_lines_covered`, `nopanic`, and `blocked_signals` [src/penguin/manager.py:138-148]().
- **PandaRunner**: Manages subprocess execution of `penguin_run.py` with timeouts and signal forwarding [src/penguin/manager.py:156-327]().

**Sources:** [src/penguin/__main__.py:116-150](), [src/penguin/manager.py:28-153](), [src/penguin/manager.py:156-327]()

## Key Technologies

### Docker Containerization

The entire system runs in a Docker container built from [Dockerfile:1-603]() using a multi-stage build process. Key stages include:

- **rust_builder**: Compiles `fw2tar` and `vhost-device-vsock` [Dockerfile:28-47]().
- **downloader**: Fetches PANDA binaries, Linux kernels, and statically linked utilities like `busybox` [Dockerfile:52-160]().
- **cross_builder**: Compiles native guest utilities using embedded toolchains [Dockerfile:177-182]().

### Guest Filesystem Provisioning

The `make_image` function in [src/penguin/gen_image.py:119-179]() ensures the guest has necessary instrumentation:
- **IGLOO Directory**: Creates `/igloo/boot/` containing `preinit`, `busybox`, `hyp_file_op`, and the `igloo.ko` kernel module [src/penguin/gen_image.py:71-117]().
- **Preinit**: The `default_preinit_script` handles initial guest setup before passing control to the firmware's init process [src/penguin/gen_image.py:88-95]().

**Sources:** [Dockerfile:1-603](), [src/penguin/gen_image.py:60-179](), [src/penguin/utils.py:1-240]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test_schema.yaml](.github/workflows/test_schema.yaml)
- [Dockerfile](Dockerfile)
- [docs/schema_doc.md](docs/schema_doc.md)
- [penguin](penguin)
- [pyplugins/analysis/indiv_debug.py](pyplugins/analysis/indiv_debug.py)
- [src/penguin/__main__.py](src/penguin/__main__.py)
- [src/penguin/common.py](src/penguin/common.py)
- [src/penguin/gen_image.py](src/penguin/gen_image.py)
- [src/penguin/manager.py](src/penguin/manager.py)
- [src/penguin/penguin_config/__init__.py](src/penguin/penguin_config/__init__.py)
- [src/penguin/penguin_config/gen_docs.py](src/penguin/penguin_config/gen_docs.py)
- [src/penguin/penguin_config/structure.py](src/penguin/penguin_config/structure.py)
- [src/penguin/penguin_run.py](src/penguin/penguin_run.py)
- [src/penguin/utils.py](src/penguin/utils.py)
- [src/resources/banner.sh](src/resources/banner.sh)
- [src/resources/penguin_install](src/resources/penguin_install)
- [src/resources/penguin_install.local](src/resources/penguin_install.local)

</details>



This page guides you through installing Penguin and running your first firmware rehosting session. Penguin is a Docker-based firmware rehosting system that uses PANDA/QEMU emulation with automated configuration generation and multi-strategy optimization.

## Overview

Penguin operates as a two-component system:

1.  **Docker Container** (`rehosting/penguin`) - Contains QEMU, PANDA, analysis tools, kernels, and the Python execution environment [Dockerfile:1-200]().
2.  **Wrapper Script** (`penguin`) - Runs on the host, orchestrates Docker lifecycle, handles path mapping, and manages networking [penguin:72-658]().

The typical workflow involves extracting a firmware filesystem, generating an initial configuration through static analysis, running the firmware in emulation, and iteratively refining the configuration based on results.

**System Architecture**

```mermaid
graph TB
    User["User"] --> Wrapper["penguin wrapper<br/>penguin:72-658"]
    Wrapper --> Docker["Docker Engine"]
    Docker --> Container["penguin container<br/>rehosting/penguin"]
    
    subgraph Container["Container Environment"]
        CLI["Python CLI<br/>src/penguin/__main__.py"]
        Config["Configuration System<br/>src/penguin/penguin_config/"]
        Runner["PandaRunner<br/>src/penguin/manager.py:156-327"]
        Plugins["Plugin System<br/>pyplugins/"]
        QEMU["PANDA/QEMU"]
    end
    
    CLI --> Config
    CLI --> Runner
    Runner --> Plugins
    Runner --> QEMU
    
    Wrapper -.->|"Path mappings<br/>Network setup"| Container
```

Sources: [penguin:72-658](), [src/penguin/__main__.py:1-100](), [src/penguin/manager.py:156-327]()

## Prerequisites

Before starting, ensure you have:

| Requirement | Purpose | Notes |
| :--- | :--- | :--- |
| Docker | Container execution | Version 20.10+ recommended |
| Bash shell | Wrapper script execution | Standard on Linux/macOS [penguin:1]() |
| User permissions | Docker command execution | User must be in `docker` group or use `sudo` |

Sources: [penguin:1-8]()

## Installation Overview

Installation requires pulling the Docker container and installing the wrapper script on your host system. The wrapper script extracts from the container and can be installed system-wide or locally.

**Quick Installation**

```bash
# Pull container
docker pull rehosting/penguin

# Install wrapper (system-wide)
docker run rehosting/penguin penguin_install | sudo sh

# Verify
penguin --help
```

The installation process involves:

1.  **Container Pull**: Downloads the `rehosting/penguin` image defined in the multi-stage [Dockerfile:1-200]().
2.  **Wrapper Extraction**: The `penguin_install` script [src/resources/penguin_install:1-21]() outputs shell commands that install the wrapper.
3.  **Path Setup**: The wrapper is placed in `/usr/local/bin/penguin` (system-wide) or `~/.local/bin/penguin` (local) [src/resources/penguin_install.local:1-32]().

For details, see [Installation and Setup](#2.1).

Sources: [src/resources/penguin_install:1-21](), [src/resources/penguin_install.local:1-32](), [penguin:1-658](), [Dockerfile:1-200]()

## Basic Workflow

The complete firmware rehosting workflow consists of four phases:

**High-Level Workflow**

```mermaid
graph LR
    FW["Firmware<br/>Binary"] --> Extract["1. Extract<br/>fw2tar"]
    Extract --> FS["Filesystem<br/>Tarball"]
    FS --> Init["2. Generate Config<br/>penguin init"]
    Init --> Config["config.yaml"]
    Config --> Run["3. Run Emulation<br/>penguin run"]
    Run --> Results["Results<br/>Directory"]
    Results --> Refine["4. Refine<br/>Manual or explore"]
    Refine -.->|"Iterate"| Config
```

Sources: [src/penguin/__main__.py:52-149](), [src/penguin/gen_config.py:19](), [src/penguin/penguin_run.py:68-116]()

### Phase 1: Filesystem Extraction

Extract the firmware filesystem using `fw2tar` (installed via the Docker image [Dockerfile:38-41]()):

```bash
fw2tar firmware.bin
# Creates firmware.rootfs.tar.gz
```

### Phase 2: Configuration Generation

Generate an initial configuration via static analysis:

```bash
penguin init firmware.rootfs.tar.gz --output projects/firmware
```

This invokes `fakeroot_gen_config()` [src/penguin/__main__.py:19](), which performs static analysis to identify init candidates [src/penguin/common.py:18]() and architecture [src/penguin/penguin_config/structure.py:102-109]().

### Phase 3: Rehosting Execution

Run the firmware in QEMU/PANDA emulation:

```bash
penguin run projects/firmware/config.yaml
```

This triggers `run_config()` [src/penguin/penguin_run.py:68](). The execution flow:
1.  **Validate**: Configuration is validated using Pydantic models [src/penguin/penguin_config/__init__.py:51-65]().
2.  **Image Creation**: A QCOW2 image is generated, injecting the `/igloo/` boot structure [src/penguin/gen_image.py:60-117]().
3.  **Launch**: PANDA is initialized via `PandaRunner` [src/penguin/manager.py:156-250]().
4.  **Scoring**: After the run, `calculate_score()` evaluates metrics like `execs`, `bound_sockets`, and `blocks_covered` [src/penguin/manager.py:41-153]().

### Phase 4: Refinement

Refine the configuration through manual editing or automated exploration [src/penguin/__main__.py:116-149]():

```bash
# Automated exploration: Graph-based search
penguin explore projects/firmware/config.yaml --niters 50

# Patch minimization
penguin minimize projects/firmware/config.yaml
```

For details, see [Basic Workflow Tutorial](#2.3).

Sources: [src/penguin/penguin_run.py:68-190](), [src/penguin/manager.py:41-153](), [src/penguin/gen_image.py:60-117]()

## Command-Line Interface

Penguin provides multiple commands for different stages of rehosting:

**Primary Commands**

| Command | Function | Primary Handler |
| :--- | :--- | :--- |
| `init` | Generate configuration | `fakeroot_gen_config()` [src/penguin/__main__.py:19]() |
| `run` | Execute emulation | `run_from_config()` [src/penguin/__main__.py:52-113]() |
| `explore` | Graph-based search | `graph_search()` [src/penguin/__main__.py:125-129]() |
| `ga_explore` | Genetic algorithm search | `ga_search()` [src/penguin/__main__.py:131-135]() |
| `minimize` | Find minimal patch set | `patch_minimize()` [src/penguin/__main__.py:143-147]() |
| `shell` | Container shell | Wrapper logic [penguin:150-155]() |

**CLI Argument Flow**

```mermaid
graph TB
    User["User Command"] --> WrapperParse["penguin wrapper<br/>penguin:88-154"]
    WrapperParse --> WrapperFlags{"Wrapper<br/>Flags?"}
    WrapperFlags -->|"Yes"| WrapperProcess["Process wrapper flags<br/>--build, --pydev, --subnet, etc."]
    WrapperFlags -->|"No"| DockerSetup["Setup Docker environment<br/>penguin:212-541"]
    WrapperProcess --> DockerSetup
    DockerSetup --> ContainerExec["Execute in container"]
    ContainerExec --> SubCmd{"Subcommand"}
    SubCmd --> init["fakeroot_gen_config()"]
    SubCmd --> run["run_from_config()"]
    SubCmd --> explore["explore_from_config()"]
```

Sources: [penguin:88-154](), [src/penguin/__main__.py:1-149]()

### Wrapper-Specific Flags

The wrapper script [penguin:1-658]() accepts flags before the penguin command:
*   `--build`: Build the container before running [penguin:114]().
*   `--pydev`: Map local Python code for development [penguin:122]().
*   `--subnet`: Specify a custom IP subnet [penguin:126]().
*   `--image`: Specify an alternative Docker image [penguin:134]().

For details, see [Command Line Interface](#2.2).

Sources: [penguin:88-154]()

## Next Steps

1.  **Learn CLI Commands**: See [Command Line Interface](#2.2) for detailed command documentation.
2.  **Understand Configuration**: Review [Configuration System](#3.1) for Pydantic-based schema details.
3.  **Explore Plugins**: See [Plugin Ecosystem](#5) to understand analysis capabilities like `IndivDebug` [pyplugins/analysis/indiv_debug.py:15]().
4.  **Optimize Results**: Use [Configuration Exploration and Optimization](#6) for improving rehosting quality.

Sources: [src/penguin/penguin_config/structure.py:97-226](), [pyplugins/analysis/indiv_debug.py:15-23]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test_schema.yaml](.github/workflows/test_schema.yaml)
- [Dockerfile](Dockerfile)
- [docs/schema_doc.md](docs/schema_doc.md)
- [penguin](penguin)
- [src/penguin/penguin_config/gen_docs.py](src/penguin/penguin_config/gen_docs.py)
- [src/penguin/penguin_config/structure.py](src/penguin/penguin_config/structure.py)
- [src/penguin/penguin_run.py](src/penguin/penguin_run.py)
- [src/resources/banner.sh](src/resources/banner.sh)
- [src/resources/penguin_install](src/resources/penguin_install)
- [src/resources/penguin_install.local](src/resources/penguin_install.local)
- [src/setup.cfg](src/setup.cfg)
- [src/setup.py](src/setup.py)

</details>



This document covers the installation and setup of Penguin, including container image preparation, host system installation, and configuration options. It focuses on getting Penguin ready to run firmware rehosting tasks.

For information about running Penguin commands after installation, see [Command Line Interface](#2.2).

## Overview

Penguin installation involves two main components: a Docker container image that contains the emulation environment and analysis tools, and a host wrapper script (`penguin`) that manages container execution. The installation process sets up both components and configures networking for firmware-host communication.

### Installation Architecture

```mermaid
graph TB
    subgraph HostSystem["Host System"]
        WrapperScript["penguin wrapper<br/>bash script"]
        DockerEngine["Docker Engine"]
        ProjectsDir["./projects/<br/>User Projects"]
    end
    
    subgraph ContainerRegistry["Container Registry"]
        DockerHub["docker.io/rehosting/penguin"]
    end
    
    subgraph ContainerRuntime["Container Runtime"]
        PenguinImage["rehosting/penguin<br/>Ubuntu 22.04 base"]
        PandaDeb["PANDA<br/>pandare.deb"]
        PyPlugins["Plugin System<br/>/pyplugins/"]
        IglooStatic["/igloo_static/<br/>kernels/, vpn/, busybox/"]
        PenguinPkg["penguin package<br/>/usr/local/src/penguin/"]
    end
    
    WrapperScript -->|"docker run"| DockerEngine
    DockerEngine -->|pull| DockerHub
    DockerEngine -->|instantiate| PenguinImage
    PenguinImage --> PandaDeb
    PenguinImage --> PyPlugins
    PenguinImage --> IglooStatic
    PenguinImage --> PenguinPkg
    
    ProjectsDir -.->|"volume mount"| PenguinImage
```

**Sources:** [Dockerfile:1-603](), [penguin:1-658](), [src/resources/banner.sh:1-44]()

## Container Image Setup

### Pre-built Image Installation

The recommended approach is to use the pre-built container image from Docker Hub:

```bash
# Pull the latest image
docker pull rehosting/penguin

# Verify installation
docker run rehosting/penguin penguin --help
```

**Sources:** [src/resources/banner.sh:35-36]()

### Building from Source

For development or when using local modifications, build the container from source using the `--build` flag:

```bash
# Clone the repository
git clone https://github.com/rehosting/penguin
cd penguin

# Build the container
./penguin --build
```

The build script verifies the current directory is named "penguin" and contains a `Dockerfile` before proceeding [penguin:551-559]().

**Sources:** [penguin:114-117](), [penguin:547-573]()

### Container Build Process

The multi-stage build process compiles and assembles components:

```mermaid
graph TD
    subgraph BuildStages["Multi-Stage Build"]
        rust_builder["rust_builder<br/>FROM rust:1.86"]
        downloader["downloader<br/>FROM ubuntu:22.04"]
        cross_builder["cross_builder<br/>FROM embedded-toolchains"]
        nmap_builder["nmap_builder<br/>FROM ubuntu:22.04"]
        python_builder["python_builder<br/>FROM ubuntu:22.04"]
        e2fsprogs_builder["e2fsprogs_builder<br/>FROM ubuntu:22.04"]
    end
    
    subgraph FinalImageComponents["penguin (Final Stage)"]
        PandaDeb["pandare.deb<br/>pandare-plugins.deb"]
        IglooStatic["/igloo_static/<br/>kernels, vpn, busybox"]
        PythonWheels["/wheels/<br/>angr, pandare2"]
        SystemTools["System packages:<br/>fakeroot, nmap"]
        PenguinSrc["/usr/local/src/penguin/"]
    end
    
    rust_builder -->|"binwalk, fw2tar<br/>vhost-device-vsock"| IglooStatic
    downloader -->|"kernels, libnvram<br/>vpn, busybox"| IglooStatic
    downloader -->|"PANDA debs"| PandaDeb
    cross_builder -->|"send_hypercall<br/>guest-utils"| IglooStatic
    nmap_builder -->|"Custom nmap"| SystemTools
    python_builder -->|"Wheel files"| PythonWheels
    
    PandaDeb --> FinalImage["rehosting/penguin"]
    IglooStatic --> FinalImage
    PythonWheels --> FinalImage
    SystemTools --> FinalImage
    PenguinSrc --> FinalImage
```

**Sources:** [Dockerfile:23-603]()

| Stage | Purpose | Key Outputs |
|-------|---------|-------------|
| `rust_builder` | Compile Rust tools | `binwalk`, `fw2tar`, `vhost-device-vsock` [Dockerfile:28-48]() |
| `downloader` | Fetch external dependencies | PANDA debs, kernels, busybox, vpn [Dockerfile:52-171]() |
| `cross_builder` | Cross-compile guest utilities | `send_hypercall`, guest-utils [Dockerfile:177-181]() |
| `nmap_builder` | Build custom nmap | Modified nmap [Dockerfile:184-215]() |
| `python_builder` | Build Python packages | Wheel files for angr, pandare2 [Dockerfile:218-273]() |
| `e2fsprogs_builder` | Build mke2fs with libarchive | Custom e2fsprogs for tarball support [Dockerfile:311-333]() |

**Sources:** [Dockerfile:23-603]()

## Host System Installation

### System-wide Installation

Install Penguin for all users with administrative privileges:

```bash
# Install penguin and fw2tar to /usr/local/bin
docker run rehosting/penguin penguin_install | sudo sh
```

The `penguin_install` script writes the wrapper from `/usr/local/src/penguin_wrapper` to `/usr/local/bin/penguin` [src/resources/penguin_install:8-13]().

**Sources:** [src/resources/penguin_install:1-21]()

### User-local Installation

Install Penguin for the current user:

```bash
# Install to ~/.local/bin and update PATH
docker run rehosting/penguin penguin_install.local | sh

# Reload shell to update PATH
source ~/.bashrc
```

The `penguin_install.local` script installs to `~/.local/bin/penguin` and updates `~/.bashrc` [src/resources/penguin_install.local:6-17]().

**Sources:** [src/resources/penguin_install.local:1-32]()

## Wrapper Script Configuration

### Execution Flow

The `penguin` wrapper script manages the container lifecycle, volume mappings, and networking.

```mermaid
graph TD
    PenguinCmd["penguin [FLAGS] COMMAND ARGS"]
    ParseArgs["penguin_run()<br/>Parse wrapper flags"]
    BuildCheck{"--build?"}
    BuildContainer["DOCKER_BUILDKIT=1<br/>docker build"]
    PydevCheck{"--pydev?"}
    CreateMappings["Create volume mappings<br/>Rewrite args"]
    NetworkSetup{"subnet != 'none'?"}
    FindSubnet["find_available_subnet()<br/>192.168.x.0/24"]
    CreateNetwork["docker network create"]
    RunContainer["docker run"]
    
    PenguinCmd --> ParseArgs
    ParseArgs --> BuildCheck
    BuildCheck -->|Yes| BuildContainer
    BuildCheck -->|No| PydevCheck
    PydevCheck -->|Yes| CreateMappings
    PydevCheck -->|No| CreateMappings
    CreateMappings --> NetworkSetup
    NetworkSetup -->|Yes| FindSubnet
    NetworkSetup -->|No| RunContainer
    FindSubnet --> CreateNetwork
    CreateNetwork --> RunContainer
```

**Sources:** [penguin:72-658]()

### Key Wrapper Features

**Path Mapping**: Automatically maps host filesystem paths to container paths [penguin:212-274]().
- Arguments that are existing files or directories are mapped to `/host_*` inside the container.
- The `projects` directory is auto-created and mapped for `init` commands [penguin:176-183]().

**Network Configuration**: Creates isolated Docker networks for firmware communication [penguin:434-468]().
- `find_available_subnet()` scans for unused subnets in the `192.168.x.0/24` range [penguin:44-70]().
- Sets up the `CONTAINER_IP` environment variable for guest-host communication [penguin:452]().

**Development Mode**: Supports live code development with the `--pydev` flag [penguin:122-125]().
- Maps the local source directory to `/pkg` in the container [penguin:224-227]().
- Reinstalls the package in editable mode within the container [penguin:590-616]().

**Sources:** [penguin:26-658]()

## Initial Environment Configuration

### Configuration Loading

The Penguin runtime uses a Pydantic-based configuration system defined in `src/penguin/penguin_config/structure.py` [src/penguin/penguin_config/structure.py:97-226]().

When a configuration is loaded via `load_config`, the following occurs:
1. Validation of the `config.yaml` against the schema [src/penguin/penguin_run.py:113-116]().
2. Resolution of the kernel path [src/penguin/penguin_run.py:117]().
3. Verification of the `igloo_init` binary [src/penguin/penguin_run.py:123-143]().

**Sources:** [src/penguin/penguin_run.py:68-164](), [src/penguin/penguin_config/structure.py:97-226]()

### Static Resources

The container includes pre-compiled static resources in `/igloo_static/`:

| Resource | Purpose | Source |
|----------|---------|--------|
| Kernels | Architecture-specific Linux kernels | [Dockerfile:102-104]() |
| Busybox | Static shell and utilities | [Dockerfile:107-111]() |
| VPN | vsock-based network bridge | [Dockerfile:138-140]() |
| Guesthopper | Guest command execution daemon | [Dockerfile:151-154]() |
| libnvram | NVRAM emulation library | [Dockerfile:119-122]() |

**Sources:** [Dockerfile:97-167]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyplugins/analysis/indiv_debug.py](pyplugins/analysis/indiv_debug.py)
- [src/penguin/__main__.py](src/penguin/__main__.py)
- [src/penguin/common.py](src/penguin/common.py)
- [src/penguin/gen_image.py](src/penguin/gen_image.py)
- [src/penguin/manager.py](src/penguin/manager.py)
- [src/penguin/penguin_config/__init__.py](src/penguin/penguin_config/__init__.py)
- [src/penguin/utils.py](src/penguin/utils.py)

</details>



This document covers the Penguin command line interface (CLI), which serves as the primary user entry point for firmware rehosting operations. The CLI provides commands for initializing projects, running configurations, exploring alternatives, and accessing documentation.

For information about the underlying orchestration system that executes these commands, see [3.4](). For details about the configuration files that these commands create and modify, see [3.1]().

## CLI Architecture

The Penguin CLI is implemented using the `click` library in `src/penguin/__main__.py`. Each command corresponds to a distinct workflow in the firmware rehosting process.

### Natural Language to Code Entity Mapping

The following diagram maps high-level CLI actions to the specific Python functions and classes that implement them.

```mermaid
graph TD
    subgraph "CLI Layer (click)"
        CLI["main() [__main__.py:560]"] --> InitCmd["init [__main__.py:576]"]
        CLI --> RunCmd["run [__main__.py:650]"]
        CLI --> ExploreCmd["explore [__main__.py:750]"]
        CLI --> MinCmd["minimize [__main__.py:814]"]
    end

    subgraph "Logic Layer"
        InitCmd --> F_Gen["fakeroot_gen_config() [gen_config.py:34]"]
        RunCmd --> R_Config["run_from_config() [__main__.py:52]"]
        ExploreCmd --> E_Config["explore_from_config() [__main__.py:116]"]
        MinCmd --> E_Config
    end

    subgraph "Execution Layer"
        R_Config --> P_Runner["PandaRunner.run() [manager.py:228]"]
        E_Config --> G_Search["graph_search() [graph_search.py]"]
        E_Config --> GA_Search["ga_search() [genetic.py]"]
        E_Config --> P_Minimize["patch_minimize() [patch_minimizer.py]"]
    end
```

**Sources:** [src/penguin/__main__.py:560-850](), [src/penguin/manager.py:228-250]()

## Core Commands

### init - Project Initialization

The `init` command creates a new Penguin project from a firmware root filesystem archive. It performs static analysis to identify architectures and potential init scripts.

**Usage:**
```bash
penguin init <rootfs.tar.gz> [options]
```

**Implementation Detail:**
The command calls `fakeroot_gen_config()` [src/penguin/__main__.py:646](), which uses `fakeroot` to simulate a root environment while analyzing the provided tarball. This ensures that file permissions and ownership are handled correctly during the initial configuration generation.

**Sources:** [src/penguin/__main__.py:576-648](), [src/penguin/gen_config.py:34-50]()

### run - Configuration Execution

The `run` command executes a firmware rehosting session based on a YAML configuration.

**Usage:**
```bash
penguin run <project_dir> [options]
```

**Execution Flow:**
1.  **Validation:** `_validate_project()` is called to ensure the directory and `config.yaml` exist and are valid [src/penguin/__main__.py:53]().
2.  **Init Resolution:** If no init script is specified in the config, `get_inits_from_proj()` attempts to find a default [src/penguin/__main__.py:64]().
3.  **Execution:** `PandaRunner().run()` starts the PANDA/QEMU instance [src/penguin/__main__.py:81]().
4.  **Scoring:** After execution, `calculate_score()` parses the results (e.g., `health_final.yaml`, `coverage.csv`) to generate metrics [src/penguin/manager.py:41-153]().

**Sources:** [src/penguin/__main__.py:52-114](), [src/penguin/manager.py:41-153](), [src/penguin/manager.py:156-250]()

## Search and Exploration Commands

Penguin provides several commands for automated configuration optimization. These are dispatched via `explore_from_config()` [src/penguin/__main__.py:116]().

| Command | Function Called | Description |
| :--- | :--- | :--- |
| `explore` | `graph_search()` | Walks a `ConfigurationGraph` to mitigate failures [src/penguin/__main__.py:126](). |
| `ga_explore` | `ga_search()` | Uses a genetic algorithm to evolve successful configs [src/penguin/__main__.py:131](). |
| `patch_explore` | `patch_search()` | Explores the space of available patches [src/penguin/__main__.py:137](). |
| `minimize` | `patch_minimize()` | Reduces a working config to its smallest set of patches [src/penguin/__main__.py:143](). |

### Exploration Data Flow

The diagram below shows how the CLI coordinates parallel workers and scoring during exploration.

```mermaid
graph TD
    subgraph "Orchestrator"
        E_DISP["explore_from_config() [__main__.py:116]"]
    end

    subgraph "Search Strategies"
        GS["graph_search()"]
        GA["ga_search()"]
        PM["patch_minimize()"]
    end

    subgraph "Worker Pool"
        W1["PandaRunner (Thread 1)"]
        W2["PandaRunner (Thread 2)"]
    end

    E_DISP --> GS & GA & PM
    GS & GA & PM -->|nworkers| W1 & W2
    W1 & W2 -->|Results| SC["calculate_score() [manager.py:41]"]
    SC -->|Metric Dict| GS & GA & PM
```

**Sources:** [src/penguin/__main__.py:116-149](), [src/penguin/manager.py:41-53]()

## Utility and Debugging Commands

### guest_cmd - Guest Execution

The `guest_cmd` command allows execution of commands within the guest environment via the `RemoteCtrl` / `Portal` mechanism.

**Usage:**
```bash
penguin guest_cmd "ls /etc"
```

**Implementation:**
This command triggers a subprocess call to `/igloo_static/guesthopper/guest_cmd.py` [pyplugins/analysis/indiv_debug.py:12](). It is often used by the `IndivDebug` plugin to attach `strace` or `gdbserver` to specific guest processes [pyplugins/analysis/indiv_debug.py:76-102]().

**Sources:** [pyplugins/analysis/indiv_debug.py:9-13](), [pyplugins/analysis/indiv_debug.py:76-102]()

### Image Generation

While often called internally, the `gen_image` module provides CLI-like functionality for creating QCOW2 images from rootfs tarballs.

**Key Functions:**
- `make_image()`: Orchestrates the creation of a raw image, formatting it as ext4, and converting it to qcow2 [src/penguin/gen_image.py:119]().
- `tar_add_min_files()`: Injects the `/igloo/` directory, including `busybox`, `preinit`, and the `igloo.ko` kernel module into the filesystem [src/penguin/gen_image.py:60-117]().

**Sources:** [src/penguin/gen_image.py:60-117](), [src/penguin/gen_image.py:119-182]()

## Scoring Metrics

The CLI reports a multi-dimensional score after each run. These metrics are defined in `SCORE_CATEGORIES` [src/penguin/manager.py:28-38]().

| Metric | Source File | Description |
| :--- | :--- | :--- |
| `execs` | `health_final.yaml` | Number of successful `execve` calls. |
| `bound_sockets` | `health_final.yaml` | Number of unique network sockets bound. |
| `devices_accessed` | `health_final.yaml` | Number of unique `/dev/` nodes accessed. |
| `blocks_covered` | `coverage.csv` | Unique basic blocks executed in guest. |
| `nopanic` | `console.log` | 1 if no "Kernel panic" detected, else 0. |
| `blocked_signals` | `core_config.yaml` | Penalty (negative) for each signal blocked to prevent crashes. |

**Sources:** [src/penguin/manager.py:28-38](), [src/penguin/manager.py:138-148]()

---

# Page: Basic Workflow Tutorial

# Basic Workflow Tutorial

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/dev.md](docs/dev.md)
- [docs/playbook.md](docs/playbook.md)
- [docs/plugins.md](docs/plugins.md)
- [docs/workflow.md](docs/workflow.md)
- [pyplugins/analysis/indiv_debug.py](pyplugins/analysis/indiv_debug.py)
- [src/penguin/__main__.py](src/penguin/__main__.py)
- [src/penguin/arch.py](src/penguin/arch.py)
- [src/penguin/common.py](src/penguin/common.py)
- [src/penguin/config_patchers.py](src/penguin/config_patchers.py)
- [src/penguin/defaults.py](src/penguin/defaults.py)
- [src/penguin/gen_config.py](src/penguin/gen_config.py)
- [src/penguin/gen_image.py](src/penguin/gen_image.py)
- [src/penguin/manager.py](src/penguin/manager.py)
- [src/penguin/penguin_config/__init__.py](src/penguin/penguin_config/__init__.py)
- [src/penguin/penguin_prep.py](src/penguin/penguin_prep.py)
- [src/penguin/static_analyses.py](src/penguin/static_analyses.py)
- [src/penguin/utils.py](src/penguin/utils.py)

</details>



**Purpose**: This page walks through a complete end-to-end example of rehosting firmware with Penguin, from a raw firmware tarball to analyzing execution results. For detailed command references, see [Command Line Interface](#2.2). For automated refinement, see [Configuration Exploration and Optimization](#6).

## Overview

The Penguin workflow consists of four main phases:

1.  **Initialize project** - Generate initial configuration via static analysis of a root filesystem.
2.  **Run rehosting** - Execute firmware in the PANDA environment.
3.  **Analyze Results** - Interpret health scores and logs to identify failures.
4.  **Iterate** - Refine the configuration manually or via automated exploration.

## Phase 1: Initialize Project

### Running penguin init

Assuming you have a root filesystem tarball (e.g., created via `fw2tar`), initialize a new Penguin project:

```bash
penguin init firmware.rootfs.tar.gz --output projects/my_firmware
```

The `penguin_init()` function in `src/penguin/__main__.py` [src/penguin/__main__.py:185-255]() handles this command by invoking `fakeroot_gen_config` [src/penguin/__main__.py:352-353]().

### Project Directory Structure

Initialization creates a structured project directory [src/penguin/gen_config.py:45-83]():

| Directory/File | Description |
| :--- | :--- |
| `config.yaml` | Main configuration file (Pydantic-based `Main` model) |
| `base/fs.tar.gz` | A copy of the original filesystem tarball |
| `static/` | YAML/JSON results from static analysis modules |
| `static_patches/` | Automatically generated configuration fragments |

**Sources**: [src/penguin/gen_config.py:45-83](), [src/penguin/__main__.py:185-255]()

### Static Analysis Pipeline

The `ConfigBuilder` class [src/penguin/gen_config.py:38-83]() orchestrates the extraction and analysis.

```mermaid
graph TD
    A["penguin init"] --> B["ConfigBuilder.__init__"]
    B --> C["Extract FS to /base/extracted"]
    C --> D["run_static_analyses()"]
    D --> E1["ArchId: Identify CPU Arch"]
    D --> E2["InitFinder: Locate /sbin/init, etc."]
    D --> E3["KernelVersionFinder: Match Kernel"]
    D --> E4["LibrarySymbols: Extract ELF symbols"]
    E1 & E2 & E3 & E4 --> F["Save results to /static/*.yaml"]
    F --> G["create_patches()"]
    G --> H["Generate config.yaml"]
    
    subgraph "Static Analysis Modules (src/penguin/static_analyses.py)"
    E1
    E2
    E3
    E4
    end
```
**Diagram: Static Analysis Pipeline**

1.  **ArchId** [src/penguin/static_analyses.py:167-268](): Scans ELF headers to determine the dominant architecture (e.g., `mipseb`, `armel`).
2.  **InitFinder** [src/penguin/static_analyses.py:270-393](): Searches for common entry points like `/sbin/init` or scripts containing `mount`.
3.  **LibrarySymbols** [src/penguin/static_analyses.py:724-812](): Uses `elftools` to find exported symbols (e.g., `nvram_get`) for library injection.

**Sources**: [src/penguin/gen_config.py:85-143](), [src/penguin/static_analyses.py:167-812]()

## Phase 2: Run Rehosting

### Execution Flow

Run the project using the `run` command:

```bash
penguin run projects/my_firmware
```

This triggers `run_from_config` [src/penguin/__main__.py:52-113](), which uses `PandaRunner` [src/penguin/manager.py:156-326]() to manage the PANDA subprocess.

```mermaid
sequenceDiagram
    participant CLI as __main__.py
    participant MGR as PandaRunner (manager.py)
    participant IMG as gen_image.py
    participant PANDA as PANDA/QEMU

    CLI->>MGR: run(config_path, proj_dir)
    MGR->>IMG: make_image()
    Note over IMG: Create QCOW2 with /igloo injection
    IMG-->>MGR: image.qcow2
    MGR->>PANDA: Spawn subprocess (penguin_run.py)
    PANDA->>PANDA: Boot Kernel
    PANDA->>PANDA: Execute /igloo/boot/preinit
    PANDA->>PANDA: Run igloo_init
    MGR->>CLI: Execution Finished
```
**Diagram: Execution Runtime Flow**

### Image Generation
Before PANDA starts, `gen_image.py` [src/penguin/gen_image.py:119-182]() creates a bootable disk image. It injects the `igloo` directory containing:
*   `preinit`: The initial guest script [src/penguin/gen_image.py:88-95]().
*   `busybox`: Static binary for guest utilities [src/penguin/gen_image.py:96-98]().
*   `igloo.ko`: The guest kernel module [src/penguin/gen_image.py:114-116]().

**Sources**: [src/penguin/gen_image.py:60-117](), [src/penguin/manager.py:203-326]()

## Phase 3: Analyze Results

### Interpreting Scores
After a run, Penguin calculates scores based on metrics collected by plugins [src/penguin/manager.py:41-153]().

| Metric | Code Symbol | Meaning |
| :--- | :--- | :--- |
| **Execs** | `nexecs` | Total processes spawned (via `health` plugin) |
| **Sockets** | `nbound_sockets` | Unique network ports opened |
| **Devices** | `nuniquedevs` | Number of `/dev` or `/proc` nodes accessed |
| **Panic** | `nopanic` | Binary (1 if no "Kernel panic" in `console.log`) |
| **Coverage** | `blocks_covered` | Basic blocks executed (via PANDA coverage) |

Scores are written to `score.txt` and `scores.txt` in the output directory [src/penguin/__main__.py:107-113]().

**Sources**: [src/penguin/manager.py:41-153](), [src/penguin/__main__.py:100-113]()

### Log Inspection
*   **`console.log`**: Contains all serial output. Search for "No such file" or "segmentation fault".
*   **`health_final.yaml`**: Detailed counts of syscalls and resource usage [src/penguin/manager.py:84-91]().
*   **`coverage.csv`**: List of executed `(module, offset)` pairs [src/penguin/manager.py:114-131]().

## Phase 4: Iterate

### Manual Refinement
If the firmware fails to boot (e.g., due to missing NVRAM), you can manually patch `config.yaml`. Penguin uses `patch_config` [src/penguin/common.py:57-182]() to merge YAML fragments.

**Example Patch**:
```yaml
nvram:
  lan_ipaddr: "192.168.1.1"
  board_id: "U12H123T00"
```

### Automated Exploration
If manual refinement is insufficient, use the `explore` command to start a graph-based search for missing configurations [src/penguin/__main__.py:125-129]():

```bash
penguin explore projects/my_firmware --niters 50
```

This calls `graph_search` [src/penguin/graph_search.py:517-609](), which iteratively tries different mitigations (pseudofile models, NVRAM values) to maximize the score calculated in `manager.py`.

**Sources**: [src/penguin/__main__.py:116-149](), [src/penguin/common.py:57-182](), [src/penguin/manager.py:41-53]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test_schema.yaml](.github/workflows/test_schema.yaml)
- [Dockerfile](Dockerfile)
- [docs/schema_doc.md](docs/schema_doc.md)
- [docs/scripts.md](docs/scripts.md)
- [pyplugins/analysis/indiv_debug.py](pyplugins/analysis/indiv_debug.py)
- [pyplugins/testing/scripting2_test.py](pyplugins/testing/scripting2_test.py)
- [pyplugins/testing/scripting_test.py](pyplugins/testing/scripting_test.py)
- [src/penguin/__init__.py](src/penguin/__init__.py)
- [src/penguin/__main__.py](src/penguin/__main__.py)
- [src/penguin/common.py](src/penguin/common.py)
- [src/penguin/gen_image.py](src/penguin/gen_image.py)
- [src/penguin/manager.py](src/penguin/manager.py)
- [src/penguin/penguin_config/__init__.py](src/penguin/penguin_config/__init__.py)
- [src/penguin/penguin_config/gen_docs.py](src/penguin/penguin_config/gen_docs.py)
- [src/penguin/penguin_config/structure.py](src/penguin/penguin_config/structure.py)
- [src/penguin/penguin_run.py](src/penguin/penguin_run.py)
- [src/penguin/plugin_manager.py](src/penguin/plugin_manager.py)
- [src/penguin/utils.py](src/penguin/utils.py)
- [tests/unit_tests/test_target/patches/tests/scripting.yaml](tests/unit_tests/test_target/patches/tests/scripting.yaml)

</details>



This page describes Penguin's layered architecture and how its major subsystems interact to transform firmware into an instrumented, running guest system. The architecture follows a clear separation of concerns across seven distinct layers, bridging the gap between high-level user commands and low-level PANDA/QEMU instrumentation.

For detailed information about specific subsystems, see:
- [Configuration System](#3.1) — Pydantic-based schema, YAML structure, and hierarchical patching.
- [Static Analysis and Configuration Generation](#3.2) — Automated firmware information extraction.
- [Image Generation and Caching](#3.3) — QCOW2 creation and hash-based optimization.
- [Orchestration and Runtime](#3.4) — PANDA initialization and execution management.
- [Plugin System](#3.5) — Extensibility framework and event pub/sub system.

## Layered Architecture

Penguin is structured into seven cooperating layers, each with distinct responsibilities:

```mermaid
graph TB
    subgraph "Layer 1: User Interface [CLI Space]"
        CLI["penguin CLI<br/>src/penguin/__main__.py"]
        Wrapper["Docker Wrapper<br/>penguin script"]
    end
    
    subgraph "Layer 2: Configuration [Data Space]"
        GenConfig["fakeroot_gen_config()<br/>src/penguin/gen_config.py"]
        ConfigSchema["Main Model<br/>src/penguin/penguin_config/structure.py"]
        PatchSystem["patch_config()<br/>src/penguin/common.py"]
    end
    
    subgraph "Layer 3: Execution Orchestration [Process Space]"
        PandaRunner["PandaRunner<br/>src/penguin/manager.py"]
        RunConfig["run_config()<br/>src/penguin/penguin_run.py"]
    end
    
    subgraph "Layer 4: Image Management [Storage Space]"
        GenImage["make_image()<br/>src/penguin/gen_image.py"]
        ImageCache["QCOW2 Cache<br/>qcows/image_HASH.qcow2"]
    end
    
    subgraph "Layer 5: Plugin System [Instrumentation Space]"
        PluginMgr["IGLOOPluginManager<br/>src/penguin/plugin_manager.py"]
        BasePlugin["Plugin Class<br/>src/penguin/plugin_manager.py"]
        PluginsDir["pyplugins/"]
    end
    
    subgraph "Layer 6: Guest-Host Communication [Bridge Space]"
        Portal["Portal Plugin<br/>pyplugins/core/portal.py"]
        GuestHopper["guesthopper daemon<br/>guest-utils/guesthopper/"]
    end
    
    subgraph "Layer 7: Exploration [Search Space]"
        GraphSearch["graph_search()<br/>src/penguin/graph_search.py"]
        GeneticAlg["ga_search()<br/>src/penguin/genetic.py"]
        Minimizer["patch_minimize()<br/>src/penguin/patch_minimizer.py"]
    end
    
    CLI --> GenConfig
    CLI --> PandaRunner
    CLI --> GraphSearch
    GenConfig --> ConfigSchema
    PandaRunner --> RunConfig
    RunConfig --> GenImage
    RunConfig --> PluginMgr
    GenImage --> ImageCache
    PluginMgr --> BasePlugin
    GraphSearch --> PandaRunner
```

**Penguin's Seven-Layer Architecture**

Sources: [src/penguin/__main__.py:32-149](), [src/penguin/penguin_run.py:68-206](), [src/penguin/plugin_manager.py:142-212](), [src/penguin/manager.py:156-200]()

### Layer Responsibilities

| Layer | Primary Components | Key Responsibilities |
|-------|-------------------|---------------------|
| **User Interface** | `__main__.py`, `penguin` script | Command routing (`init`, `run`, `explore`), environment setup. |
| **Configuration** | `structure.py`, `common.py` | Firmware analysis, patch merging via `patch_config`, schema validation. |
| **Execution Orchestration** | `manager.py`, `penguin_run.py` | PANDA lifecycle, subprocess management, `calculate_score` logic. |
| **Image Management** | `gen_image.py`, `make_image` | QCOW2 creation, `/igloo/` injection, hash-based caching. |
| **Plugin System** | `plugin_manager.py` | Sorted loading, event pub/sub, `ArgsBox` configuration delivery. |
| **Guest-Host Communication** | `portal.py`, `guesthopper` | Hypercalls, `PortalCmd` execution, guest command bridging. |
| **Exploration** | `genetic.py`, `graph_search.py` | Iterative optimization, fitness-based configuration search. |

## Core Data Flow

The system processes firmware through distinct phases, transforming raw files into instrumented results:

```mermaid
graph TD
    Start["Firmware Tarball<br/>fs.tar.gz"] --> Init["penguin init"]
    Init --> StaticPhase["Static Analysis"]
    
    subgraph "Static Analysis Phase"
        ArchId["ArchId"]
        InitFinder["InitFinder"]
        LibSymbols["LibrarySymbols"]
    end
    
    StaticPhase --> PatchGen["Patch Generation"]
    
    subgraph "Patch Generation"
        BasePatch["base.yaml"]
        LibInject["lib_inject.yaml"]
    end
    
    PatchGen --> Config["config.yaml"]
    
    Config --> Run["penguin run"]
    Run --> HashInputs["hash_image_inputs()"]
    HashInputs --> CheckCache{Cached?}
    CheckCache -->|No| MakeImage["make_image()"]
    CheckCache -->|Yes| UseCache["Reuse QCOW2"]
    
    MakeImage --> QCow["image_HASH.qcow2"]
    UseCache --> QCow
    
    QCow --> RunConfig["run_config()"]
    RunConfig --> LoadPlugins["plugins.load_plugins()"]
    LoadPlugins --> PANDArun["panda.run()"]
    
    PANDArun --> Results["output/"]
    Results --> Score["calculate_score()"]
    
    Score --> Decision{Satisfactory?}
    Decision -->|No| Explore["Exploration Search"]
    Decision -->|Yes| Done["Complete"]
    
    Explore --> NewPatches["patch_*.yaml"]
    NewPatches --> Run
```

**End-to-End Data Flow**

Sources: [src/penguin/penguin_run.py:111-166](), [src/penguin/gen_image.py:119-182](), [src/penguin/manager.py:41-153](), [src/penguin/utils.py:129-142]()

## Major Subsystems

### Configuration System (Page 3.1)
The configuration system uses Pydantic models defined in `src/penguin/penguin_config/structure.py` to enforce strict typing for firmware parameters. It supports a recursive patching mechanism where `patch_config` merges multiple YAML files into a single `Main` configuration object [src/penguin/common.py:57-153]().
For details, see [Configuration System](#3.1).

### Static Analysis and Configuration Generation (Page 3.2)
The `init` command triggers `fakeroot_gen_config`, which executes a suite of `PenguinAnalysis` modules. These modules identify the CPU architecture, search for the `init` binary, and locate library symbols to generate initial configuration patches [src/penguin/__main__.py:19-21]().
For details, see [Static Analysis and Configuration Generation](#3.2).

### Image Generation and Caching (Page 3.3)
Penguin creates bootable images using `make_image` [src/penguin/gen_image.py:119-182](). It extracts the firmware tarball, injects the `/igloo/` directory containing static utilities (busybox, portal drivers), and formats the result into a QCOW2 file. The system uses `hash_image_inputs` to skip regeneration if the filesystem and core configuration haven't changed [src/penguin/penguin_run.py:164-166]().
For details, see [Image Generation and Caching](#3.3).

### Orchestration and Runtime (Page 3.4)
Execution is managed by `run_config` [src/penguin/penguin_run.py:68-206](). This function initializes the `Panda` object, configures machine arguments (CPU, memory, networking), and manages the lifecycle of the guest process. It also handles redirection of serial output and error logging [src/penguin/penguin_run.py:40-67]().
For details, see [Orchestration and Runtime](#3.4).

### Plugin System (Page 3.5)
The plugin infrastructure is centered around `IGLOOPluginManager` [src/penguin/plugin_manager.py:142-212](). It discovers plugins in the `/pyplugins` directory, resolves dependencies, and initializes them in the correct order. Plugins communicate via an event system and access configuration through `ArgsBox` [src/penguin/plugin_manager.py:78-140]().
For details, see [Plugin System](#3.5).

## Runtime Execution Detail

The `run_config` function orchestrates the complete runtime environment:

| Phase | Code Entity | Key Operations |
|-------|-------------|----------------|
| **Config Load** | `load_config()` | Load YAML, apply patches, validate version [src/penguin/penguin_config/__init__.py:194-213](). |
| **Image Prep** | `make_image()` | Inject `/igloo/boot/preinit` and `igloo.ko` [src/penguin/gen_image.py:60-117](). |
| **PANDA Init** | `Panda()` | Construct QEMU arguments, set architecture [src/penguin/penguin_run.py:12-13](). |
| **Plugin Load** | `load_plugins()` | Load core and analysis plugins in dependency order [src/penguin/plugin_manager.py:8-13](). |
| **Scoring** | `calculate_score()` | Aggregate metrics like `execs`, `bound_sockets`, and `blocks_covered` [src/penguin/manager.py:28-38](). |

Sources: [src/penguin/penguin_run.py:68-206](), [src/penguin/manager.py:41-153](), [src/penguin/gen_image.py:60-117]()

## State and Artifacts

Penguin maintains state across several key directories:

*   **`qcows/`**: Stores cached disk images named `image_[HASH].qcow2` [src/penguin/penguin_run.py:165-166]().
*   **`output/`**: Contains execution results including `console.log`, `health_final.yaml`, and `coverage.csv` [src/penguin/manager.py:83-114]().
*   **`base/`**: Holds the primary `fs.tar.gz` and static analysis results [src/penguin/penguin_run.py:128-132]().
*   **`.ran`**: A marker file indicating a successful completion of a PANDA run [src/penguin/manager.py:55-59]().

Sources: [src/penguin/penguin_run.py:96-106](), [src/penguin/manager.py:41-153]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test_schema.yaml](.github/workflows/test_schema.yaml)
- [Dockerfile](Dockerfile)
- [docs/schema_doc.md](docs/schema_doc.md)
- [pyplugins/analysis/indiv_debug.py](pyplugins/analysis/indiv_debug.py)
- [src/penguin/__main__.py](src/penguin/__main__.py)
- [src/penguin/common.py](src/penguin/common.py)
- [src/penguin/gen_image.py](src/penguin/gen_image.py)
- [src/penguin/manager.py](src/penguin/manager.py)
- [src/penguin/penguin_config/__init__.py](src/penguin/penguin_config/__init__.py)
- [src/penguin/penguin_config/gen_docs.py](src/penguin/penguin_config/gen_docs.py)
- [src/penguin/penguin_config/structure.py](src/penguin/penguin_config/structure.py)
- [src/penguin/penguin_config/versions/__init__.py](src/penguin/penguin_config/versions/__init__.py)
- [src/penguin/penguin_config/versions/v2.py](src/penguin/penguin_config/versions/v2.py)
- [src/penguin/penguin_run.py](src/penguin/penguin_run.py)
- [src/penguin/utils.py](src/penguin/utils.py)
- [tests/unit_tests/test_target/patches/tests/proc_mtd_dynamic.yaml](tests/unit_tests/test_target/patches/tests/proc_mtd_dynamic.yaml)

</details>



## Purpose and Scope

The Configuration System provides a structured, validated approach to defining firmware rehosting parameters through YAML configuration files. It uses Pydantic models to define the schema, supports incremental modifications through a patching mechanism, and includes version management for forward compatibility. This document covers the configuration schema definition, file format, loading and validation process, patching system, and schema generation.

For information about static analysis that generates initial configurations, see [3.2 Static Analysis and Configuration Generation](). For information about how configurations are used during execution, see [3.4 Orchestration and Runtime]().

---

## Configuration Schema Architecture

The configuration schema is defined using Pydantic models in [src/penguin/penguin_config/structure.py](). The schema supports both complete configurations and partial configurations (patches) through the `PartialModelMixin` pattern.

### Code Entity Space to Configuration Space

The following diagram maps internal Pydantic classes to the resulting configuration sections.

```mermaid
graph TB
    subgraph "Schema Definition Layer (src/penguin/penguin_config/structure.py)"
        Main["Main (structure.Main)"]
        Patch["Patch (create_partial_model)"]
        Core["Core (structure.Core)"]
        
        subgraph "Top-Level Sections"
            Env["Env (dict[str, str])"]
            Pseudofiles["Pseudofiles (dict[str, Pseudofile])"]
            StaticFiles["StaticFiles (dict[str, StaticFileAction])"]
            LibInject["LibInject"]
            NVRAM["NVRAM (dict[str, str/int])"]
            Plugins["Plugins (dict[str, Plugin])"]
        end
        
        subgraph "Special Types"
            StrLines["StrLines (separator='\n')"]
            StrSepSpace["StrSepSpace (separator=' ')"]
            GDBServerPrograms["GDBServerPrograms (dict[str, int])"]
        end
    end
    
    Main --> Core
    Main --> Env
    Main --> Pseudofiles
    Main --> StaticFiles
    Main --> LibInject
    Main --> NVRAM
    Main --> Plugins
    
    Patch -.->|"create_partial_model(Main)"| Main
    
    Core --> GDBServerPrograms
    Core --> StrLines
    Core --> StrSepSpace
```

**Sources:** [src/penguin/penguin_config/structure.py:1-258]()

### Core Configuration Model

The `Core` class defines fundamental rehosting parameters. It uses `Annotated` types with `Field` metadata to provide titles, descriptions, and examples for documentation generation.

| Field | Type | Purpose |
|-------|------|---------|
| `arch` | `Literal` | Guest architecture (armel, aarch64, mipsel, etc.) [src/penguin/penguin_config/structure.py:102-109]() |
| `kernel` | `str` | Path to kernel image [src/penguin/penguin_config/structure.py:110-124]() |
| `fs` | `str` | Path to filesystem tarball [src/penguin/penguin_config/structure.py:126-133]() |
| `version` | `Literal` | Config format version (currently 2) [src/penguin/penguin_config/structure.py:225-231]() |
| `auto_patching`| `bool` | Enable automatic patch discovery [src/penguin/penguin_config/structure.py:232-239]() |
| `strace` | `Union[bool, list]`| Enable strace (system-wide or per-process) [src/penguin/penguin_config/structure.py:147-158]() |
| `ltrace` | `Union[bool, list]`| Enable ltrace (system-wide or per-process) [src/penguin/penguin_config/structure.py:159-170]() |
| `guest_cmd` | `bool` | Enable guesthopper for host-guest commands [src/penguin/penguin_config/structure.py:299-307]() |
| `mem` | `str` | Guest memory allocation (default "2G") [src/penguin/penguin_config/structure.py:330-341]() |

**Sources:** [src/penguin/penguin_config/structure.py:97-341]()

---

## Configuration Loading and Validation

The loading process is managed by `load_config` in [src/penguin/penguin_config/__init__.py](). It transforms raw YAML into a validated dictionary.

### Data Flow: From File to Validated Object

```mermaid
sequenceDiagram
    participant User as CLI (penguin run)
    participant LC as load_config()
    participant PC as patch_config()
    participant VS as _validate_config_schema()
    participant VO as _validate_config_options()

    User->>LC: proj_dir, config_path
    LC->>LC: yaml.load(config_path)
    Note over LC: Initial config as Patch model
    
    opt core.auto_patching == True
        LC->>LC: Discover patch_*.yaml
        loop For each patch
            LC->>PC: Apply patch to base
        end
    end

    LC->>VS: Validate against structure.Main
    VS->>VS: jsonschema.validate()
    
    LC->>VO: Check compatibility (ptrace, arch)
    VO->>VO: _validate_config_ptrace()
    
    LC-->>User: Validated config dict
```

**Sources:** [src/penguin/penguin_config/__init__.py:194-254](), [src/penguin/penguin_run.py:113-115]()

### Validation Logic

1.  **Schema Validation**: `_validate_config_schema` uses Pydantic's `model_dump` and `jsonschema.validate` to ensure types and required fields match [src/penguin/penguin_config/__init__.py:51-65]().
2.  **Ptrace Conflicts**: `_validate_config_ptrace` prevents using multiple debuggers (strace, ltrace, gdbserver) on the same process, which would cause ptrace attachment failures [src/penguin/penguin_config/__init__.py:67-113]().
3.  **Architecture Compatibility**: Specific checks, such as ensuring `ltrace` is not used on `mips64` (unsupported), are performed in `_validate_config_options` [src/penguin/penguin_config/__init__.py:118-120]().

**Sources:** [src/penguin/penguin_config/__init__.py:51-123]()

---

## Patching Mechanism

Penguin uses a recursive patching system to allow configuration overrides. This is critical for automated exploration where mitigations are applied as patches.

### Merge Behavior

The `patch_config` function in [src/penguin/common.py]() implements the following logic:

*   **Dictionaries**: Recursively merged [src/penguin/common.py:135-153]().
*   **Lists**: Appended (e.g., adding a new environment variable or plugin) [src/penguin/common.py:131-133]().
*   **Special Types**: Classes like `StrLines` and `StrSepSpace` implement a `merge()` method to concatenate strings with specific separators (newlines or spaces) [src/penguin/penguin_config/structure.py:15-33]().
*   **Conflicts**: If a scalar value is overwritten, the system logs the conflict and the source of the new value [src/penguin/common.py:158-180]().

### Provenance Tracking

The system maintains an `origin_map` to track which file (base or specific patch) defined each configuration key [src/penguin/common.py:59-75]().

**Sources:** [src/penguin/common.py:57-180](), [src/penguin/penguin_config/structure.py:15-33]()

---

## Version Management

Penguin supports configuration versioning to allow for non-breaking updates to the schema.

### Version Migration Flow

When a configuration with an older version is loaded, `_validate_config_version` is triggered:

1.  **Detection**: Compares `core.version` to `penguin.defaults.default_version` [src/penguin/penguin_config/__init__.py:128-131]().
2.  **Changelog**: Displays changes from `versions.CHANGELOG` [src/penguin/penguin_config/__init__.py:134-163]().
3.  **Auto-Fix**: Prompts the user to apply automatic fixes defined in the version modules (e.g., `v2.py`) [src/penguin/penguin_config/__init__.py:165-177]().
4.  **Persistence**: Saves the updated configuration and creates a `.old` backup [src/penguin/penguin_config/__init__.py:166-171]().

**Sources:** [src/penguin/penguin_config/__init__.py:125-179](), [src/penguin/penguin_config/versions/v2.py:1-20]()

---

## Schema and Documentation Generation

The documentation for the configuration system is generated directly from the Pydantic models to ensure it never goes out of date.

### Generation Pipeline

The script `gen_docs.py` uses reflection on the Pydantic classes to produce:
1.  **Markdown Documentation**: A human-readable guide (stored in `docs/schema_doc.md`).
2.  **JSON Schema**: A machine-readable schema for IDE validation.

A CI workflow `.github/workflows/test_schema.yaml` ensures that the committed documentation matches the current state of the code [src/penguin/penguin_config/gen_docs.py:1-321](), [.github/workflows/test_schema.yaml:1-22]().

**Sources:** [src/penguin/penguin_config/gen_docs.py:1-321](), [.github/workflows/test_schema.yaml:1-22]()

---

# Page: Static Analysis and Configuration Generation

# Static Analysis and Configuration Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/penguin/arch.py](src/penguin/arch.py)
- [src/penguin/config_patchers.py](src/penguin/config_patchers.py)
- [src/penguin/defaults.py](src/penguin/defaults.py)
- [src/penguin/gen_config.py](src/penguin/gen_config.py)
- [src/penguin/penguin_prep.py](src/penguin/penguin_prep.py)
- [src/penguin/static_analyses.py](src/penguin/static_analyses.py)

</details>



## Purpose and Scope

This document explains how Penguin analyzes extracted firmware filesystems to automatically generate initial configurations. The static analysis phase examines the firmware before any execution occurs, identifying architectural characteristics, init systems, library dependencies, device files, and environment variables. These findings inform the automatic generation of configuration patches that prepare the firmware for rehosting.

For information about the configuration schema and patch system, see [Configuration System](3.1). For runtime image generation, see [Image Generation and Caching](3.3). For iterative configuration refinement after execution, see [Configuration Exploration and Optimization](6).

---

## Static Analysis and Configuration Generation Pipeline

The configuration generation process consists of three sequential phases: static analysis, patch generation, and configuration assembly. The `ConfigBuilder` class in [src/penguin/gen_config.py:38-84]() orchestrates this entire workflow.

**ConfigBuilder Pipeline Diagram:**

```mermaid
flowchart TD
    Input["fs.tar.gz"]
    Extract["ConfigBuilder.__init__()<br/>Extract to base/extracted/"]
    
    subgraph Phase1["Phase 1: run_static_analyses()"]
        SA1["STATIC.ArchId"]
        SA2["STATIC.InitFinder"]
        SA3["STATIC.EnvFinder"]
        SA4["STATIC.PseudofileFinder"]
        SA5["STATIC.InterfaceFinder"]
        SA6["STATIC.ClusterCollector"]
        SA7["STATIC.LibrarySymbols"]
        SA8["STATIC.KernelVersionFinder"]
        
        SA1 --> SA2
        SA2 --> SA3
        SA3 --> SA4
        SA4 --> SA5
        SA5 --> SA6
        SA6 --> SA7
        SA7 --> SA8
    end
    
    subgraph Phase2["Phase 2: create_patches()"]
        PG1["CP.BasePatch"]
        PG2["CP.LibInjectSymlinks"]
        PG3["CP.LibInjectTailoredAliases"]
        PG4["CP.NetdevsTailored"]
        PG5["CP.PseudofilesTailored"]
        PG6["CP.NvramLibraryRecovery"]
        PG7["CP.GenerateMissingDirs"]
        PG8["CP.KernelModules"]
        
        SA8 --> PG1
        SA8 --> PG2
        SA8 --> PG3
        SA8 --> PG4
        SA8 --> PG5
        SA8 --> PG6
        SA8 --> PG7
        SA8 --> PG8
    end
    
    subgraph Phase3["Phase 3: Config Assembly"]
        Render["render_patches()<br/>Write to static_patches/"]
        InitConfig["generate_initial_config()<br/>Create config.yaml"]
    end
    
    Input --> Extract
    Extract --> SA1
    PG8 --> Render
    Render --> InitConfig
    
    InitConfig --> Output["Output Directory<br/>config.yaml<br/>static_patches/*.yaml<br/>base/static/*.yaml"]
```

**Sources:** [src/penguin/gen_config.py:38-84](), [src/penguin/gen_config.py:85-143](), [src/penguin/gen_config.py:218-286]()

---

## Static Analysis Execution

The `ConfigBuilder.run_static_analyses()` method executes a pipeline of analysis classes in a specific order, where later analyses may depend on results from earlier ones.

### Analysis Execution Flow

```mermaid
flowchart TD
    Start["run_static_analyses()"]
    ResultsDir["Create results_dir/<br/>output_dir/static/"]
    
    StaticList["static_analyses list:<br/>STATIC.ArchId,<br/>STATIC.InitFinder,<br/>STATIC.EnvFinder,<br/>STATIC.PseudofileFinder,<br/>STATIC.InterfaceFinder,<br/>STATIC.ClusterCollector,<br/>STATIC.LibrarySymbols,<br/>STATIC.KernelVersionFinder"]
    
    Loop["for analysis in static_analyses"]
    RunAnalysis["this_result = analysis().run()<br/>extracted_dir, results"]
    StoreDict["results[analysis.__name__] = this_result"]
    
    CheckFormat{{"analysis in<br/>USE_JSON_XZ?"}}
    SaveJSON["Save to<br/>{analysis.__name__}.json.xz<br/>with lzma compression"]
    SaveYAML["Save to<br/>{analysis.__name__}.yaml"]
    
    ReturnDict["return results dict"]
    
    Start --> ResultsDir
    ResultsDir --> StaticList
    StaticList --> Loop
    Loop --> RunAnalysis
    RunAnalysis --> StoreDict
    StoreDict --> CheckFormat
    CheckFormat -->|"Yes<br/>(LibrarySymbols)"| SaveJSON
    CheckFormat -->|No| SaveYAML
    SaveJSON --> Loop
    SaveYAML --> Loop
    Loop --> ReturnDict
```

| Order | Analysis Class | Purpose | Output Format |
|-------|---------------|---------|---------------|
| 1 | `ArchId` | Identify CPU architecture and endianness | String (e.g., "mipsel", "armel") |
| 2 | `InitFinder` | Locate init scripts and binaries | List of paths (e.g., `["/init", "/sbin/init"]`) |
| 3 | `EnvFinder` | Extract environment variable references | Dict of var names to possible values |
| 4 | `PseudofileFinder` | Find `/dev/*` and `/proc/*` references | Dict with "dev" and "proc" lists |
| 5 | `InterfaceFinder` | Identify network interface names | Dict with "sysfs" and "commands" lists |
| 6 | `ClusterCollector` | Collect file hashes for clustering | Dict with files, executables, hashes |
| 7 | `LibrarySymbols` | Extract library symbols and NVRAM keys | Dict with "symbols" and "nvram" (JSON.xz) |
| 8 | `KernelVersionFinder` | Detect kernel version from `/lib/modules` | Dict with potential and selected kernels |

**Sources:** [src/penguin/gen_config.py:85-143](), [src/penguin/gen_config.py:109-122]()

---

## Core Static Analyses

### ArchId: Architecture Identification

The `ArchId` analysis examines ELF binaries in standard directories to identify the target architecture through voting.

**ArchId.run() Workflow:**

```mermaid
flowchart TD
    Start["ArchId.run(extracted_fs, prior_results)"]
    InitCounters["arch_counts = {32: Counter(), 64: Counter(), 'unknown': 0}"]
    
    Walk["os.walk(extracted_fs)"]
    Filter["_binary_filter()<br/>Check if in /bin, /sbin, /usr/bin, /usr/sbin<br/>or .so, .ko files"]
    
    CheckELF["Read first 4 bytes<br/>== b'\\x7fELF'?"]
    ParseELF["ELFFile(f)"]
    ArchFilter["info = arch_filter(ef)"]
    
    CountArch["arch_counts[info.bits][info.arch] += 1"]
    
    FilterIntel["Remove intel/intel64<br/>if non-intel present"]
    SelectBest["best_64 = arch_counts[64].most_common(1)<br/>best_32 = arch_counts[32].most_common(1)<br/>Prefer 64-bit over 32-bit"]
    
    ValidateUnknown{{"unknown count ><br/>best_count?"}}
    RaiseError["raise ValueError<br/>'Failed to determine architecture'"]
    ReturnArch["return best architecture string<br/>(e.g., 'mipsel', 'armel')"]
    
    Start --> InitCounters
    InitCounters --> Walk
    Walk --> Filter
    Filter -->|Pass| CheckELF
    CheckELF -->|Yes| ParseELF
    ParseELF --> ArchFilter
    ArchFilter --> CountArch
    CountArch --> Walk
    
    Walk -->|Done| FilterIntel
    FilterIntel --> SelectBest
    SelectBest --> ValidateUnknown
    ValidateUnknown -->|Yes| RaiseError
    ValidateUnknown -->|No| ReturnArch
```

**Sources:** [src/penguin/static_analyses.py:167-268](), [src/penguin/arch.py:178-226]()

The `arch_filter()` function in [src/penguin/arch.py:178-226]() handles architecture-specific logic:

- **ARM**: Distinguishes hard float vs soft float by examining `.ARM.attributes` section via `_identify_arm_arch` [src/penguin/arch.py:76-95]().
- **MIPS**: Extracts ABI (o32/n32/n64) from ELF flags and handles endianness via `_identify_mips_arch` [src/penguin/arch.py:98-175]().
- **Other**: Maps `e_machine` field to architecture name with endianness suffix [src/penguin/arch.py:190-203]().

**Key Implementation Details:**
- Ignores broken symlinks: [src/penguin/static_analyses.py:192]()
- Filters out x86_64 build artifacts if other architectures are present: [src/penguin/static_analyses.py:220-226]()
- Raises `ValueError` if architecture cannot be determined: [src/penguin/static_analyses.py:246]()

**Sources:** [src/penguin/static_analyses.py:167-268](), [src/penguin/arch.py:178-226]()

### InitFinder: Init Script Discovery

The `InitFinder` analysis locates potential init programs by examining filenames and file permissions.

**Matching Criteria:**
1. Filename contains "init" or "start" (excluding "inittab", "telinit", "initd") [src/penguin/static_analyses.py:284-285]().
2. Filename is "rcS" [src/penguin/static_analyses.py:285]().
3. File has executable permission bits set [src/penguin/static_analyses.py:307]().
4. Symlink targets must exist in the filesystem [src/penguin/static_analyses.py:369-379]().

**Prioritization Strategy:**
```python
# From src/penguin/static_analyses.py:318-331
target_inits = ["preinit", "init", "rcS"]
# Reorder results to prioritize: preinit > init > rcS > others
```

**Sources:** [src/penguin/static_analyses.py:270-393]()

### LibrarySymbols: Symbol and NVRAM Extraction

The `LibrarySymbols` analysis examines `.so` files to extract exported symbols and NVRAM key definitions.

```mermaid
flowchart TD
    Walk["Walk filesystem<br/>for .so files"]
    OpenELF["Open with ELFFile"]
    
    subgraph "Symbol Extraction"
        FindSymtab["Find .symtab or .dynsym"]
        IterSyms["Iterate symbols"]
        CheckBind["Check STB_GLOBAL or<br/>STB_WEAK binding"]
        StoreSyms["Store exported<br/>function names"]
    end
    
    subgraph "NVRAM Key Extraction"
        FindData["Find .rodata section"]
        LocateKeys["Locate 'Nvrams' or<br/>'router_defaults' structs"]
        ParseStruct["Parse key-value pairs<br/>using struct.unpack"]
        DecodeStrings["Decode strings<br/>from .rodata offsets"]
        StoreNvram["Store NVRAM<br/>key-value pairs"]
    end
    
    Walk --> OpenELF
    OpenELF --> FindSymtab
    OpenELF --> FindData
    
    FindSymtab --> IterSyms
    IterSyms --> CheckBind
    CheckBind --> StoreSyms
    
    FindData --> LocateKeys
    LocateKeys --> ParseStruct
    ParseStruct --> DecodeStrings
    DecodeStrings --> StoreNvram
```

**NVRAM Key Detection:**

The analysis searches for specific symbol names in the `.rodata` section:
- `Nvrams`: Used by some vendors [src/penguin/static_analyses.py:1015]().
- `router_defaults`: Used by others [src/penguin/static_analyses.py:1015]().

**Sources:** [src/penguin/static_analyses.py:898-1046]()

### PseudofileFinder: Device and Proc File Detection

The `PseudofileFinder` uses regex to locate references to `/dev/*` and `/proc/*` files, then filters out standard kernel-provided entries.

```mermaid
flowchart TD
    Search["ripgrep for patterns:<br/>/dev/[a-zA-Z0-9_/]+<br/>/proc/[a-zA-Z0-9_/]+"]
    
    subgraph "Device Filtering"
        DevIgnore["Remove IGLOO_ADDED_DEVICES<br/>(console, null, zero, etc.)"]
        DevResult["Remaining /dev/ entries"]
    end
    
    subgraph "Proc Filtering"
        ProcIgnore["Remove IGLOO_PROCFS<br/>(cmdline, cpuinfo, meminfo, etc.)<br/>and PROC_IGNORE<br/>(irq, self, device-tree)"]
        ProcResult["Remaining /proc/ entries"]
    end
    
    Search --> DevIgnore
    Search --> ProcIgnore
    DevIgnore --> DevResult
    ProcIgnore --> ProcResult
```

**Ignore Lists:**

- `IGLOO_ADDED_DEVICES`: Standard devices that Penguin provides [src/penguin/static_analyses.py:530-560]().
- `IGLOO_PROCFS`: Standard `/proc` entries [src/penguin/static_analyses.py:562-663]().
- `PROC_IGNORE`: Directories to skip entirely (irq, self, device-tree) [src/penguin/static_analyses.py:668]().

**Sources:** [src/penguin/static_analyses.py:526-775]()

### KernelVersionFinder: Kernel Selection

The `KernelVersionFinder` examines `/lib/modules/` to detect kernel versions present in the firmware, then selects the closest available Penguin kernel using `get_available_kernel_versions` [src/penguin/static_analyses.py:433]().

**Version Distance Calculation:**
```python
# From src/penguin/static_analyses.py:440-444
def version_distance(v):
    maxlen = max(len(v), len(guest_version))
    v_pad = v + (0,) * (maxlen - len(v))
    g_pad = guest_version + (0,) * (maxlen - len(guest_version))
    return sum(abs(a - b) for a, b in zip(v_pad, g_pad))
```

**Sources:** [src/penguin/static_analyses.py:396-478]()

---

## Configuration Patch Generation

Patch generators transform static analysis results into YAML configuration patches. Each `PatchGenerator` subclass implements a `generate()` method [src/penguin/config_patchers.py:48]().

### Patch Generator Architecture

**PatchGenerator Class Hierarchy:**

```mermaid
classDiagram
    class PatchGenerator {
        <<abstract>>
        +enabled: bool
        +patch_name: str | None
        +generate(patches: dict) dict | None*
    }
    
    class BasePatch {
        +patch_name: "base"
        +generate(patches) dict
    }
    
    class LibInjectSymlinks {
        +patch_name: "lib_inject.core"
        +generate(patches) dict
    }
    
    class LibInjectTailoredAliases {
        +patch_name: "lib_inject.dynamic_models"
        +generate(patches) dict | None
    }
    
    class NetdevsTailored {
        +patch_name: "netdevs.dynamic"
        +generate(patches) dict | None
    }
    
    class PseudofilesTailored {
        +patch_name: "pseudofiles.dynamic"
        +generate(patches) dict
    }
    
    class NvramLibraryRecovery {
        +patch_name: "nvram.library_recovery"
        +generate(patches) dict | None
    }
    
    class GenerateMissingDirs {
        +patch_name: "static.missing_dirs"
        +generate(patches) dict
    }
    
    class KernelModules {
        +patch_name: "kernel_modules"
        +generate(patches) dict
    }
    
    PatchGenerator <|-- BasePatch
    PatchGenerator <|-- LibInjectSymlinks
    PatchGenerator <|-- LibInjectTailoredAliases
    PatchGenerator <|-- NetdevsTailored
    PatchGenerator <|-- PseudofilesTailored
    PatchGenerator <|-- NvramLibraryRecovery
    PatchGenerator <|-- GenerateMissingDirs
    PatchGenerator <|-- KernelModules
```

**Sources:** [src/penguin/config_patchers.py:42-57](), [src/penguin/config_patchers.py:371-556](), [src/penguin/config_patchers.py:758-808](), [src/penguin/config_patchers.py:831-860]()

### BasePatch: Core Configuration

The `BasePatch` generator creates the fundamental configuration structure including architecture, kernel, init script, and static files.

**Architecture-Specific Serial Device Configuration:**

```python
# From src/penguin/config_patchers.py:442-456
if 'mips' in self.arch_name or self.arch_name == "x86_64":
    igloo_serial_major = 4
    igloo_serial_minor = 65
elif self.arch_name in ['armel', 'aarch64']:
    igloo_serial_major = 204
    igloo_serial_minor = 65
elif "powerpc" in self.arch_name:
    igloo_serial_major = 229
    igloo_serial_minor = 1
```

**Sources:** [src/penguin/config_patchers.py:371-556]()

### LibInjectSymlinks: Library Injection Setup

The `LibInjectSymlinks` generator creates symlinks to architecture-specific `lib_inject.so` files next to every `libc.so` in the filesystem. It uses `arch_filter` to determine the ABI for each binary [src/penguin/config_patchers.py:781]().

**Sources:** [src/penguin/config_patchers.py:758-808]()

### LibInjectTailoredAliases: Function Symbol Aliasing

The `LibInjectTailoredAliases` generator creates function aliases for library interception, mapping vendor-specific NVRAM functions to Penguin's implementations using `default_lib_aliases` [src/penguin/config_patchers.py:831-860]().

**Default Alias Mappings:**
The `default_lib_aliases` dictionary in [src/penguin/defaults.py:281-289]() combines mappings for various vendors like Realtek, Netgear ACOS, and Zyxel.

**Sources:** [src/penguin/config_patchers.py:831-860](), [src/penguin/defaults.py:135-289]()

### PseudofilesTailored: Device Model Generation

The `PseudofilesTailored` generator creates pseudofile models for device and proc files found by `PseudofileFinder` [src/penguin/config_patchers.py:1056-1083]().

**Default Models:**
Models are derived from `_default_pseudo_model` and `_default_dev_model` in [src/penguin/defaults.py:69-84]().

**Sources:** [src/penguin/config_patchers.py:1056-1083](), [src/penguin/defaults.py:69-132]()

---

## ConfigBuilder Orchestration

The `ConfigBuilder` class ties together static analysis and patch generation into a complete configuration generation workflow.

**Method Invocation Sequence:**

| Step | Method | Purpose |
|------|--------|---------|
| 1 | `__init__()` | Copy archive, extract filesystem, chmod permissions [src/penguin/gen_config.py:45-64]() |
| 2 | `run_static_analyses()` | Execute all `STATIC.*` analysis classes [src/penguin/gen_config.py:85-143]() |
| 3 | `create_patches()` | Instantiate and run all `CP.*` patch generators [src/penguin/gen_config.py:218-286]() |
| 4 | `render_patches()` | Write patches to `static_patches/*.yaml` [src/penguin/gen_config.py:145-180]() |
| 5 | `generate_initial_config()` | Create `config.yaml` with patch list [src/penguin/gen_config.py:182-216]() |

**Sources:** [src/penguin/gen_config.py:38-287]()

### Patch Generator Instantiation Order

The `create_patches()` method instantiates generators in a specific order. Later patches override earlier ones when keys conflict.

```python
# From src/penguin/gen_config.py:242-274
patch_generators = [
    CP.BasePatch(...),
    CP.RootShell(),
    CP.NetdevsTailored(...),
    CP.PseudofilesTailored(...),
    CP.LibInjectSymlinks(...),
    CP.LibInjectTailoredAliases(...),
    CP.GenerateMissingDirs(...),
    CP.KernelModules(...),
    CP.NvramLibraryRecovery(...),
]
```

**Sources:** [src/penguin/gen_config.py:218-286]()

---

## Helper Classes and Utilities

### TarHelper: Archive Operations

The `TarHelper` class provides static methods for examining tar archives without full extraction [src/penguin/config_patchers.py:60-110]().

**Sources:** [src/penguin/config_patchers.py:60-110]()

### FileHelper: Filesystem Analysis

The `FileHelper` class provides utilities for analyzing extracted filesystems, including finding executables [src/penguin/config_patchers.py:113-131]() and resolving symlinks during path existence checks [src/penguin/config_patchers.py:155-199]().

**Sources:** [src/penguin/config_patchers.py:112-200]()

### FileSystemHelper: Regex Search

The `FileSystemHelper` class in `static_analyses.py` uses ripgrep (`rg`) for fast filesystem-wide regex searches [src/penguin/static_analyses.py:34-93](), with a pure Python fallback [src/penguin/static_analyses.py:95-144]().

**Sources:** [src/penguin/static_analyses.py:32-144]()

### NvramHelper: NVRAM Value Parsing

The `NvramHelper` class extracts NVRAM key-value pairs from configuration files found in the firmware filesystem [src/penguin/config_patchers.py:202-368]().

**Sources:** [src/penguin/config_patchers.py:202-368]()

---

## Entry Points and CLI Integration

### Command Line Entry Point

The `initialize_and_build_config()` function [src/penguin/gen_config.py:388-438]() serves as the high-level entry point for configuration generation, wrapping the `ConfigBuilder` logic and handling errors such as unsupported architectures.

**Sources:** [src/penguin/gen_config.py:388-438]()

### Fakeroot Execution

For filesystems with special permissions, `fakeroot_gen_config()` [src/penguin/gen_config.py:352-386]() wraps the configuration generation in a fakeroot environment to preserve file ownership and special device nodes.

**Sources:** [src/penguin/gen_config.py:352-386]()

---

# Page: Image Generation and Caching

# Image Generation and Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyplugins/analysis/indiv_debug.py](pyplugins/analysis/indiv_debug.py)
- [pyplugins/apis/portalcall.py](pyplugins/apis/portalcall.py)
- [pyplugins/core/live_image.py](pyplugins/core/live_image.py)
- [src/penguin/__main__.py](src/penguin/__main__.py)
- [src/penguin/common.py](src/penguin/common.py)
- [src/penguin/gen_image.py](src/penguin/gen_image.py)
- [src/penguin/manager.py](src/penguin/manager.py)
- [src/penguin/penguin_config/__init__.py](src/penguin/penguin_config/__init__.py)
- [src/penguin/utils.py](src/penguin/utils.py)
- [src/resources/init.sh](src/resources/init.sh)
- [src/resources/preinit.sh](src/resources/preinit.sh)
- [src/resources/source.d/10_setup_mounts.sh](src/resources/source.d/10_setup_mounts.sh)
- [src/resources/source.d/20_populate_nvram.sh](src/resources/source.d/20_populate_nvram.sh)
- [src/resources/source.d/30_seed_random.sh](src/resources/source.d/30_seed_random.sh)
- [src/resources/source.d/40_mount_shared_dir.sh](src/resources/source.d/40_mount_shared_dir.sh)
- [src/resources/source.d/50_launch_root_shell.sh](src/resources/source.d/50_launch_root_shell.sh)
- [src/resources/source.d/55_force_www.sh](src/resources/source.d/55_force_www.sh)
- [src/resources/source.d/60_launch_vpn.sh](src/resources/source.d/60_launch_vpn.sh)
- [src/resources/source.d/70_make_devs.sh](src/resources/source.d/70_make_devs.sh)
- [tests/unit_tests/test_target/patches/tests/core_dumps.yaml](tests/unit_tests/test_target/patches/tests/core_dumps.yaml)
- [tests/unit_tests/test_target/patches/tests/devfs_passthrough.yaml](tests/unit_tests/test_target/patches/tests/devfs_passthrough.yaml)
- [tests/unit_tests/test_target/patches/tests/proc_self.yaml](tests/unit_tests/test_target/patches/tests/proc_self.yaml)
- [tests/unit_tests/test_target/scripts/init.sh](tests/unit_tests/test_target/scripts/init.sh)
- [tests/unit_tests/test_target/scripts/run_tests.sh](tests/unit_tests/test_target/scripts/run_tests.sh)

</details>



## Purpose and Scope

This document explains Penguin's filesystem image generation and hash-based caching system. When a configuration is run, Penguin generates a QCOW2 disk image containing the guest filesystem and Penguin infrastructure files. The caching system ensures that identical filesystem configurations reuse the same image, avoiding redundant generation overhead.

For information about how images are used during QEMU execution, see [Orchestration and Runtime](3.4). For guest filesystem provisioning that occurs at boot time inside the guest, see [Guest Filesystem Provisioning](4.2).

## Image Generation Overview

Penguin transforms a compressed filesystem tarball into a bootable QCOW2 disk image through a multi-stage process:

1.  **Hash Calculation**: Compute a deterministic hash from filesystem tarball modification time and Penguin infrastructure file contents.
2.  **Cache Lookup**: Check if an image with this hash already exists in `qcows/image_HASH.qcow2`.
3.  **Generation** (if cache miss): Decompress tarball, add Penguin files, create ext4 filesystem, convert to QCOW2.
4.  **Lock Management**: Use lock files to prevent concurrent generation of the same image.

The generated images are stored in the project's `qcows/` directory and are immutable—once created, they are never modified.

**Sources**: [src/penguin/gen_image.py:119-190](), [src/penguin/manager.py:81-90]()

## Hash-Based Caching System

### Cache Key Computation

The function `hash_image_inputs()` (located in `utils.py`) computes a SHA-256 hash that uniquely identifies an image based on:

| Input | Purpose |
| :--- | :--- |
| `default_preinit_script` contents | Boot initialization script that loads Penguin kernel module [src/penguin/defaults.py:19-19]() |
| Filesystem tarball mod timestamp | Detects changes to the base firmware filesystem |
| `busybox` binary hash | Static busybox used for early boot [src/penguin/gen_image.py:96-98]() |
| `hyp_file_op` binary hash | Utility for hypercall-based file operations [src/penguin/gen_image.py:99-101]() |
| `send_portalcall` binary hash | Utility for sending portal commands [src/penguin/gen_image.py:102-104]() |
| `igloo.ko` kernel module hash | Penguin's kernel driver for guest-host communication [src/penguin/gen_image.py:114-116]() |
| Filesystem type string | Typically "ext4" |

This hash ensures that any change to the filesystem or Penguin infrastructure files results in a new image, while identical configurations share the same cached image.

**Sources**: [src/penguin/utils.py:129-142](), [src/penguin/gen_image.py:60-117]()

### Cache Location and Naming

Images are cached in the project directory at `<project_dir>/qcows/image_<HASH>.qcow2`. The hash is a hexadecimal SHA-256 digest.

```
project_dir/
├── base/
│   ├── config.yaml
│   └── fs.tar.gz
└── qcows/
    ├── image_a3f5b2c1...qcow2  (cached image 1)
    └── image_d8e9a7f4...qcow2  (cached image 2)
```

**Sources**: [src/penguin/__main__.py:164-194]()

### Lock Mechanism for Concurrent Access

To prevent multiple processes (e.g., in a multi-worker `ga_search` or `graph_search`) from simultaneously generating the same image, Penguin uses a lock file mechanism.

| Entity Name | Code Identifier | Role |
| :--- | :--- | :--- |
| Runner Manager | `PandaRunner` | Orchestrates the run and checks for image existence [src/penguin/manager.py:156-168]() |
| Search Logic | `graph_search` | Spawns multiple workers that may compete for image generation [src/penguin/__main__.py:125-129]() |
| Image Generator | `make_image` | Performs the actual heavy lifting of QCOW2 creation [src/penguin/gen_image.py:119-120]() |

**Sources**: [src/penguin/manager.py:156-168](), [src/penguin/__main__.py:125-149]()

## Image Generation Process

### High-Level Pipeline

The `make_image` function follows this sequence:

1.  **Decompression**: Uses `pigz -dc` to decompress the input tarball to a temporary location [src/penguin/gen_image.py:144-144]().
2.  **Injection**: Calls `tar_add_min_files` to append Penguin-specific binaries to the archive [src/penguin/gen_image.py:146-146]().
3.  **Sizing**: Calculates the required size including a 4GB padding to allow for runtime file creation [src/penguin/gen_image.py:151-158]().
4.  **Inodes**: Calculates the number of inodes (1 per 8KB + 1000 buffer) [src/penguin/gen_image.py:161-165]().
5.  **Creation**: Uses `truncate` to create a raw file, `mke2fs` to format it with the injected tarball, and `qemu-img convert` to produce the final QCOW2 [src/penguin/gen_image.py:168-179]().

**Sources**: [src/penguin/gen_image.py:142-189]()

### Penguin Infrastructure Files (/igloo/ structure)

The function `tar_add_min_files` injects the following files into the tarball:

| Guest Path | Source Binary | Purpose |
| :--- | :--- | :--- |
| `/igloo/boot/preinit` | `default_preinit_script` | Initial script that runs before standard init [src/penguin/gen_image.py:87-95]() |
| `/igloo/boot/busybox` | `arch_dir/busybox` | Statically-linked utilities [src/penguin/gen_image.py:96-98]() |
| `/igloo/boot/hyp_file_op` | `arch_dir/hyp_file_op` | Hypercall-based file transfer [src/penguin/gen_image.py:99-101]() |
| `/igloo/boot/send_portalcall` | `arch_dir/send_portalcall` | Trigger host-side plugin logic [src/penguin/gen_image.py:102-104]() |
| `/igloo/boot/sh` | Symlink to `busybox` | Early boot shell [src/penguin/gen_image.py:105-113]() |
| `/igloo/boot/igloo.ko` | `get_driver_kmod_path` | Penguin kernel module [src/penguin/gen_image.py:114-116]() |

**Sources**: [src/penguin/gen_image.py:60-117](), [src/resources/preinit.sh:1-9]()

### Filesystem Sizing and mke2fs Optimization

Penguin uses a specific optimization where `mke2fs` populates the filesystem directly from a tarball:

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Firmware Tarball"]
        B["Penguin Tools"]
        C["Virtual Disk"]
    end

    subgraph "Code Entity Space"
        D["uncompressed_tar"]
        E["tar_add_min_files()"]
        F["mke2fs -d"]
        G["qemu-img convert"]
        H["QCOW2 Image"]
    end

    A --> D
    B --> E
    E --> D
    D -- "Direct Population" --> F
    F --> G
    G --> H
    C -. "Abstracts" .-> H
```

This avoids mounting the image on the host (which requires root/sudo) and instead uses `mke2fs`'s ability to read an archive directly into a new filesystem.

**Sources**: [src/penguin/gen_image.py:172-177](), [src/penguin/gen_image.py:146-146]()

## Implementation Details

### The `make_image()` Function

The implementation handles different mount types. If the output path is on a **Lustre** filesystem, it performs the raw image creation and QCOW2 conversion in a local temporary directory before copying the final result out to avoid Lustre performance bottlenecks.

**Sources**: [src/penguin/gen_image.py:184-189]()

### Architecture-Specific Binary Selection

The generator selects binaries based on the `arch` specified in the configuration.

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Arch["Target Architecture"]
        Kernel["Guest Kernel"]
    end

    subgraph "Code Entity Space"
        Config["structure.Main.core.arch"]
        GDir["get_arch_dir()"]
        GKM["get_driver_kmod_path()"]
        Static["/igloo_static/"]
    end

    Arch --> Config
    Config --> GDir
    Config --> GKM
    GDir --> Static
    GKM --> Kernel
    Static -- "Provides" --> B1["busybox"]
    Static -- "Provides" --> B2["hyp_file_op"]
```

**Sources**: [src/penguin/utils.py:20-20](), [src/penguin/gen_image.py:69-70]()

## CLI and Invocation Patterns

### Programmatic Invocation

The `PandaRunner.run` method is the primary entry point for image generation during analysis. It resolves the kernel and passes the project directory to the underlying generation logic.

**Sources**: [src/penguin/manager.py:81-90](), [src/penguin/__main__.py:81-90]()

### fakeroot Usage

When `gen_config` or `gen_image` is invoked via the CLI, it is often wrapped in `fakeroot`. This allows the creation of files with `root:root` ownership inside the tarball/image without requiring actual root privileges on the host machine.

**Sources**: [src/penguin/__main__.py:19-19]()

## Integration with LiveImage

While the QCOW2 image contains the base filesystem and minimal Penguin boot tools, the **LiveImage** plugin handles more complex filesystem mutations (like `binary_patch`, `symlink`, or `inline_file`) at runtime. 

1.  **Static Image**: Contains `/igloo/boot/` files and base firmware.
2.  **Runtime Script**: `_generate_setup_script` in `live_image.py` creates a shell script (`gen_live_image.sh`).
3.  **Boot Execution**: The `preinit` script in the QCOW2 image fetches this script via `hyp_file_op` and executes it to finalize the guest environment.

**Sources**: [pyplugins/core/live_image.py:107-136](), [src/resources/preinit.sh:3-4]()

---

# Page: Orchestration and Runtime

# Orchestration and Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test_schema.yaml](.github/workflows/test_schema.yaml)
- [Dockerfile](Dockerfile)
- [docs/schema_doc.md](docs/schema_doc.md)
- [pyplugins/analysis/indiv_debug.py](pyplugins/analysis/indiv_debug.py)
- [pyplugins/core/core.py](pyplugins/core/core.py)
- [pyplugins/core/igloodriver.py](pyplugins/core/igloodriver.py)
- [pyplugins/interventions/kmods.py](pyplugins/interventions/kmods.py)
- [src/penguin/__main__.py](src/penguin/__main__.py)
- [src/penguin/common.py](src/penguin/common.py)
- [src/penguin/gen_image.py](src/penguin/gen_image.py)
- [src/penguin/manager.py](src/penguin/manager.py)
- [src/penguin/penguin_config/__init__.py](src/penguin/penguin_config/__init__.py)
- [src/penguin/penguin_config/gen_docs.py](src/penguin/penguin_config/gen_docs.py)
- [src/penguin/penguin_config/structure.py](src/penguin/penguin_config/structure.py)
- [src/penguin/penguin_run.py](src/penguin/penguin_run.py)
- [src/penguin/q_config.py](src/penguin/q_config.py)
- [src/penguin/utils.py](src/penguin/utils.py)

</details>



This document covers Penguin's orchestration and runtime system, which manages the complete lifecycle of firmware rehosting execution. This includes configuration processing, disk image generation, QEMU/PANDA setup, plugin coordination, and execution management.

For information about the configuration system itself, see [Configuration System](#3.1). For details about the plugin architecture, see [Plugin System](#3.5).

## Overview

The orchestration and runtime system coordinates all components necessary to execute firmware rehosting. The primary orchestrator is the `run_config()` function in `penguin_run.py`, which manages the entire process from configuration loading through execution completion.

### Execution Flow Diagram
The following diagram illustrates the high-level execution flow within `penguin_run.py`.

```mermaid
graph TD
    A["run_config()"] --> B["load_config()"]
    B --> C["hash_image_inputs()"]
    C --> D{"Image Exists?"}
    D -- "No" --> E["make_image()"]
    D -- "Yes" --> F["load_q_config()"]
    E --> F
    F --> G["Panda() Initialization"]
    G --> H["plugins.initialize()"]
    H --> I["plugins.load_plugins()"]
    I --> J["panda.run()"]
    J --> K["Cleanup & Score"]
    
    subgraph "Image Generation"
    E1["tar_add_min_files()"]
    E2["mke2fs -d"]
    E3["qemu-img convert"]
    end
```

Sources: [src/penguin/penguin_run.py:68-230](), [src/penguin/gen_image.py:119-182]()

## Configuration Processing and Architecture Setup

The runtime system begins by loading and validating the configuration, then determining architecture-specific parameters for QEMU execution.

### Architecture Configuration

Penguin supports a wide range of architectures. The `structure.py` file defines the allowed `arch` values in the `Core` Pydantic model: `armel`, `aarch64`, `mipsel`, `mipseb`, `mips64el`, `mips64eb`, `powerpc`, `powerpc64`, `powerpc64le`, `riscv64`, `loongarch64`, and `intel64` [src/penguin/penguin_config/structure.py:102-108]().

### Kernel Selection and Validation

The orchestrator ensures a valid kernel is present. If `resolved_kernel` is not provided, `load_config` handles the resolution [src/penguin/penguin_run.py:111-115](). The system checks for the existence of the kernel file before proceeding [src/penguin/penguin_run.py:159-160]().

### Init Binary Resolution
The runtime requires an `igloo_init` binary to start the guest environment. If not explicitly set in the config's `env` section, the system attempts to find candidates from `base/env.yaml` [src/penguin/penguin_run.py:123-137]().

Sources: [src/penguin/penguin_run.py:111-142](), [src/penguin/penguin_config/structure.py:102-108]()

## Image Generation Pipeline

The image generation process transforms the base filesystem tarball and configuration into a bootable QCOW2 disk image. This is handled by `src/penguin/gen_image.py`.

### Image Generation Flow

```mermaid
graph TD
    M["make_image()"] --> T["tar_add_min_files()"]
    T --> P["pigz compression"]
    P --> R["truncate (raw image)"]
    R --> E["mke2fs (ext4)"]
    E --> Q["qemu-img convert (qcow2)"]
    
    subgraph "Files Injected via tar_add_min_files"
    F1["/igloo/boot/preinit"]
    F2["/igloo/boot/busybox"]
    F3["/igloo/boot/hyp_file_op"]
    F4["/igloo/boot/send_portalcall"]
    F5["/igloo/boot/igloo.ko"]
    end
```

### Minimal Guest Environment
The `tar_add_min_files` function injects the Penguin-specific runtime environment into the guest filesystem [src/penguin/gen_image.py:60-117](). This includes:
* **Preinit**: The initial script that sets up the Penguin environment [src/penguin/gen_image.py:88-95]().
* **Static Binaries**: `busybox`, `hyp_file_op`, and `send_portalcall` [src/penguin/gen_image.py:96-104]().
* **Kernel Module**: The `igloo.ko` driver required for host-guest communication [src/penguin/gen_image.py:114-116]().

### Image Caching and Locking
To optimize performance, images are cached based on a hash of the inputs generated by `hash_image_inputs()` [src/penguin/penguin_run.py:164-166](). A file-based locking mechanism (`.lock`) prevents multiple processes from generating the same image simultaneously [src/penguin/penguin_run.py:177-185]().

Sources: [src/penguin/gen_image.py:60-117](), [src/penguin/gen_image.py:168-182](), [src/penguin/penguin_run.py:164-185]()

## QEMU/PANDA Runtime Setup

The runtime system configures QEMU arguments and initializes the PANDA framework.

### QEMU Argument Construction
The orchestrator uses `load_q_config` to translate the Penguin configuration into a set of QEMU command-line arguments [src/penguin/penguin_run.py:145](). Key parameters include:
* **Memory**: Configurable via `core.mem` (defaulting to 2G) [src/penguin/penguin_config/structure.py:330-336]().
* **CPU/SMP**: Supports custom CPU models and SMP counts [src/penguin/penguin_config/structure.py:181-188](), [src/penguin/penguin_config/structure.py:372-379]().
* **Storage**: Mounts the generated QCOW2 as a virtio-blk device.
* **Extra Args**: Users can pass arbitrary strings via `core.extra_qemu_args` [src/penguin/penguin_config/structure.py:316-324]().

### PANDA Framework Initialization
The system instantiates the `Panda` object from the `pandare2` library [src/penguin/penguin_run.py:12](). This initialization consumes the generated QEMU arguments.

Sources: [src/penguin/penguin_run.py:12](), [src/penguin/penguin_run.py:145](), [src/penguin/penguin_config/structure.py:181-379]()

## Plugin Integration and Lifecycle Management

Plugins are the primary mechanism for analysis and guest intervention.

### Plugin Loading
The runtime initializes the plugin system using `plugins.initialize()` and then loads specific plugins via `plugins.load_plugins()` [src/penguin/penguin_run.py:204-205](). Plugins are discovered in the path specified by `core.plugin_path` [src/penguin/penguin_config/structure.py:134-137]().

### IndivDebug and Guest Commands
Plugins like `IndivDebug` leverage the `guest_cmd` functionality to run commands inside the guest [pyplugins/analysis/indiv_debug.py:9-13](). This is used to attach tools like `strace`, `ltrace`, or `gdbserver` to specific processes at runtime [pyplugins/analysis/indiv_debug.py:62-104]().

Sources: [src/penguin/penguin_run.py:204-205](), [pyplugins/analysis/indiv_debug.py:15-105]()

## Execution Management and Scoring

Execution is managed by `PandaRunner` and `run_config`.

### Subprocess Management
`PandaRunner` wraps the execution of `penguin_run` in a subprocess to manage timeouts and signals [src/penguin/manager.py:156-162](). It handles `SIGINT` forwarding and `SIGUSR1` for graceful termination [src/penguin/manager.py:170-210]().

### Output Redirection
The system can redirect `stdout` and `stderr` to files using the `redirect_stdout_stderr` context manager [src/penguin/penguin_run.py:39-67](). This is controlled by the `core.show_output` config option [src/penguin/penguin_config/structure.py:189-197]().

### Scoring and Fitness
After a run completes, `calculate_score` processes the resulting artifacts (e.g., `health_final.yaml`, `coverage.csv`, `console.log`) to generate a fitness profile [src/penguin/manager.py:41-53](). 

| Metric | Source File | Category |
| :--- | :--- | :--- |
| `execs` | `health_final.yaml` | Health |
| `bound_sockets` | `health_final.yaml` | Health |
| `blocks_covered` | `coverage.csv` | Coverage |
| `nopanic` | `console.log` | Health |
| `blocked_signals` | `core_config.yaml` | Mitigation Cost |

Sources: [src/penguin/manager.py:41-153](), [src/penguin/manager.py:156-210](), [src/penguin/penguin_run.py:39-67]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/local_plugins.md](docs/local_plugins.md)
- [docs/portal.md](docs/portal.md)
- [docs/pyplugin_architecture.md](docs/pyplugin_architecture.md)
- [docs/scripts.md](docs/scripts.md)
- [pyplugins/README.md](pyplugins/README.md)
- [pyplugins/analysis/__init__.py](pyplugins/analysis/__init__.py)
- [pyplugins/core/__init__.py](pyplugins/core/__init__.py)
- [pyplugins/testing/hypercall_test.py](pyplugins/testing/hypercall_test.py)
- [pyplugins/testing/scripting2_test.py](pyplugins/testing/scripting2_test.py)
- [pyplugins/testing/scripting_test.py](pyplugins/testing/scripting_test.py)
- [src/penguin/__init__.py](src/penguin/__init__.py)
- [src/penguin/plugin_manager.py](src/penguin/plugin_manager.py)
- [tests/unit_tests/test_target/patches/tests/scripting.yaml](tests/unit_tests/test_target/patches/tests/scripting.yaml)

</details>



This document covers the plugin architecture in Penguin, including plugin lifecycle management, event-driven communication, and the mechanisms for loading and coordinating plugins during firmware rehosting. The plugin system provides a modular framework that allows different analysis, intervention, and actuation capabilities to be combined and configured for specific firmware targets.

For information about specific plugin categories and their implementations, see [Plugin Ecosystem](#5). For configuration of plugins within the broader system, see [Configuration System](#3.1).

## Architecture Overview

The plugin system is built around the `IGLOOPluginManager` singleton class, which coordinates plugin discovery, loading, lifecycle management, and inter-plugin communication through an event system.

### Core Plugin System Architecture

```mermaid
graph TB
    subgraph "Plugin_Manager_Core"
        PM["IGLOOPluginManager<br/>(singleton)"]
        Args["ArgsBox<br/>args access wrapper"]
        Logger["getColoredLogger<br/>plugins.{snake_case}"]
    end
    
    subgraph "Plugin_Base_Classes"
        Plugin["Plugin<br/>base class"]
        ScriptingPlugin["ScriptingPlugin<br/>script loader"]
        PyPlugin["PyPlugin<br/>legacy support"]
    end
    
    subgraph "Plugin_Discovery"
        Discovery["find_plugin_by_name()"]
        SearchLocs["gen_search_locations()"]
        LoadAll["load_all()"]
    end
    
    subgraph "Event_System"
        Register["register()"]
        Subscribe["subscribe()"]
        Publish["publish()"]
        PortalPublish["portal_publish()"]
    end
    
    subgraph "Plugin_Lifecycle"
        Load["load()"]
        LoadPlugin["load_plugin()"]
        Unload["unload()"]
        UnloadAll["unload_all()"]
    end
    
    PM --> Args
    PM --> Logger
    PM --> Plugin
    PM --> ScriptingPlugin
    PM --> Discovery
    PM --> Register
    PM --> Load
    
    Discovery --> SearchLocs
    Discovery --> LoadAll
    
    Plugin --> Args
    Plugin --> Logger
    
    Load --> LoadPlugin
    Load --> Unload
```

Sources: [src/penguin/plugin_manager.py:344-824]()

## Plugin Types and Lifecycle

The plugin system supports two primary plugin types: class-based plugins that inherit from `Plugin`, and script-based plugins that are loaded through the `ScriptingPlugin` wrapper.

### Plugin Loading and Initialization Flow

```mermaid
graph TD
    Start["Plugin Load Request<br/>load_plugin(name)"] --> FindFile["find_plugin_by_name()<br/>searches multiple locations"]
    
    FindFile --> CheckDisabled{"Plugin enabled?<br/>args.plugins[name].enabled"}
    CheckDisabled -->|False| Skip["Skip loading"]
    CheckDisabled -->|True| LoadFile["load_all(path, args)"]
    
    LoadFile --> ScanClasses["Scan for Plugin classes<br/>inspect.getmembers()"]
    
    ScanClasses --> HasClasses{"Plugin classes found?"}
    HasClasses -->|Yes| CreateInstances["Create plugin instances"]
    HasClasses -->|No| CreateScripting["Create ScriptingPlugin<br/>wrapper"]
    
    CreateInstances --> PreInit["__preinit__(plugins, args)"]
    CreateScripting --> PreInit
    
    PreInit --> SetupLogger["Setup logger<br/>camel_to_snake(name)"]
    SetupLogger --> SetupArgs["Setup ArgsBox<br/>argument access"]
    SetupArgs --> CallInit["Call __init__()"]
    
    CallInit --> Register["Add to plugins dict<br/>self.plugins[name]"]
    Register --> SetLoadTime["Set load_time<br/>datetime.now()"]
    
    SetLoadTime --> Ready["Plugin Ready"]
```

Sources: [src/penguin/plugin_manager.py:430-485](), [src/penguin/plugin_manager.py:552-615]()

### Plugin Class Structure

| Component | Class-based Plugin | Scripting Plugin |
|-----------|-------------------|------------------|
| Base Class | `Plugin` | `ScriptingPlugin` |
| Entry Point | `__init__()` method | Top-level script code |
| Arguments | `self.get_arg()` or `self.args` | `args` global |
| Logger | `self.logger` | `logger` global |
| Plugin Manager | `self.plugins` | `plugins` global |
| Cleanup | `uninit()` method | `uninit()` function |
| Panda Access | `self.panda` property | `panda` global |

Sources: [src/penguin/plugin_manager.py:142-212](), [src/penguin/plugin_manager.py:213-268](), [docs/scripts.md:8-18]()

## Event System

The plugin system provides an event-driven communication mechanism that allows plugins to register events, subscribe to events from other plugins, and publish events to subscribers.

### Event Communication Flow

```mermaid
graph LR
    subgraph "Event_Registration"
        PluginA["Plugin A"] --> RegisterEvent["register(plugin, event)"]
        RegisterEvent --> EventMap["plugin_cbs[plugin][event] = []"]
    end
    
    subgraph "Event_Subscription"
        PluginB["Plugin B"] --> Subscribe["subscribe(plugin, event, callback)"]
        Subscribe --> AddCallback["plugin_cbs[plugin][event].append(cb)"]
    end
    
    subgraph "Event_Publishing"
        PluginA --> PublishEvent["publish(plugin, event, *args)"]
        PublishEvent --> CallCallbacks["Call all registered callbacks"]
        CallCallbacks --> PluginB
    end
    
    subgraph "Special_Portal_Events"
        PortalPlugin["Portal Plugin"] --> PortalPublish["portal_publish()"]
        PortalPublish --> HandleGenerators["Handle generator callbacks"]
        HandleGenerators --> YieldResults["yield from results"]
    end
```

The event system supports both regular callbacks and generator-based callbacks through `portal_publish()` for plugins that need to yield results incrementally.

Sources: [src/penguin/plugin_manager.py:651-707](), [src/penguin/plugin_manager.py:742-781]()

## Plugin Discovery and Loading

The plugin manager uses a flexible discovery system that searches multiple locations and supports various naming conventions to locate plugin files.

### Plugin Search Locations

The `find_plugin_by_name()` function searches for plugins in the following order:

1. `{plugin_path}/**/{plugin_name}`
2. `{plugin_path}/**/{plugin_name}.py`
3. `{proj_dir}/{plugin_name}`
4. `{proj_dir}/{plugin_name}.py`
5. `{proj_dir}/plugins/{plugin_name}`
6. `{proj_dir}/plugins/{plugin_name}.py`

The search supports multiple naming conventions through `camel_to_snake()` and `snake_to_camel()` conversions, allowing plugins to be found regardless of whether they're requested in CamelCase or snake_case format.

Sources: [src/penguin/plugin_manager.py:270-341](), [src/penguin/plugin_manager.py:313-339]()

### Plugin Loading Process

When `load_plugin(name)` is called:

1. **Check if already loaded**: Uses `get_plugin_by_name()` to avoid duplicate loading [src/penguin/plugin_manager.py:433-435]().
2. **Check configuration**: Verifies plugin is enabled in configuration [src/penguin/plugin_manager.py:441-443]().
3. **Discover plugin file**: Uses `find_plugin_by_name()` with multiple search patterns [src/penguin/plugin_manager.py:445-452]().
4. **Merge arguments**: Combines global args with plugin-specific configuration [src/penguin/plugin_manager.py:461-464]().
5. **Load classes**: Uses `load_all()` to import and instantiate plugin classes [src/penguin/plugin_manager.py:470-474]().
6. **Handle aliases**: Creates name aliases for different naming conventions [src/penguin/plugin_manager.py:476-480]().
7. **Copy local plugins**: Copies project-local plugins to output directory [src/penguin/plugin_manager.py:482-484]().

## Configuration and Arguments

Plugins receive configuration through the `ArgsBox` wrapper class, which provides convenient access to both global and plugin-specific arguments.

### Argument Access Patterns

```python
# Through ArgsBox in Plugin base class
self.args.get("arg_name", default_value)
self.args.get_bool("flag_name", False)
self.get_arg("arg_name")  # Legacy method
self.get_arg_bool("flag_name")  # Legacy method

# In scripting plugins
args.get("arg_name", default_value)
args.get_bool("flag_name", False)
```

The `ArgsBox` class supports both dictionary-style and attribute-style access, with special handling for boolean interpretation through the `interpret_bool()` function.

Sources: [src/penguin/plugin_manager.py:78-141](), [src/penguin/plugin_manager.py:175-211]()

### Plugin Manager Singleton

The plugin system uses a singleton pattern through the global `plugins` object, which provides access to:

- Plugin loading and management: `plugins.load()`, `plugins.unload()` [src/penguin/plugin_manager.py:430-485]().
- Plugin access: `plugins["plugin_name"]`, `plugins.plugin_name` [src/penguin/plugin_manager.py:519-550]().
- Event system: `plugins.register()`, `plugins.subscribe()`, `plugins.publish()` [src/penguin/plugin_manager.py:651-781]().
- Configuration access: `plugins.get_arg()`, `plugins.resources` [src/penguin/plugin_manager.py:551-615]().

Sources: [src/penguin/plugin_manager.py:824](), [src/penguin/__init__.py:6-6]()

---

# Page: Guest-Host Communication

# Guest-Host Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [guest-utils/native/Makefile](guest-utils/native/Makefile)
- [guest-utils/native/hyp_file_op.c](guest-utils/native/hyp_file_op.c)
- [guest-utils/native/portal_call.h](guest-utils/native/portal_call.h)
- [guest-utils/native/send_hypercall_raw.c](guest-utils/native/send_hypercall_raw.c)
- [guest-utils/native/send_portalcall.c](guest-utils/native/send_portalcall.c)
- [guest-utils/native/send_syscall.c](guest-utils/native/send_syscall.c)
- [guest-utils/native/test_nvram.c](guest-utils/native/test_nvram.c)
- [pyplugins/apis/events.py](pyplugins/apis/events.py)
- [pyplugins/apis/execs.py](pyplugins/apis/execs.py)
- [pyplugins/apis/fs.py](pyplugins/apis/fs.py)
- [pyplugins/apis/kffi.py](pyplugins/apis/kffi.py)
- [pyplugins/apis/mem.py](pyplugins/apis/mem.py)
- [pyplugins/apis/osi.py](pyplugins/apis/osi.py)
- [pyplugins/apis/send_hypercall.py](pyplugins/apis/send_hypercall.py)
- [pyplugins/apis/signals.py](pyplugins/apis/signals.py)
- [pyplugins/apis/syscalls.py](pyplugins/apis/syscalls.py)
- [pyplugins/apis/uprobes.py](pyplugins/apis/uprobes.py)
- [pyplugins/hyper/__init__.py](pyplugins/hyper/__init__.py)
- [pyplugins/hyper/consts.py](pyplugins/hyper/consts.py)
- [pyplugins/hyper/portal.py](pyplugins/hyper/portal.py)
- [pyplugins/interventions/__init__.py](pyplugins/interventions/__init__.py)
- [tests/unit_tests/test_target/patches/tests/nvram.yaml](tests/unit_tests/test_target/patches/tests/nvram.yaml)

</details>



Guest-host communication in Penguin enables bidirectional data transfer and control between the emulated guest system and the host hypervisor. This page documents the communication mechanisms that allow plugins to interact with the guest, provision filesystems, intercept operations, and monitor execution.

For details on specific plugins that use these communication channels, see [Plugin Ecosystem](#5). For information on the boot sequence and runtime orchestration, see [Orchestration and Runtime](#3.4).

## Communication Architecture

Penguin provides five primary communication channels between guest and host:

| Channel | Direction | Purpose | Implementation |
|---------|-----------|---------|----------------|
| **Portal** | Bidirectional | Memory-mapped hypercall interface for structured commands | `igloo.ko` kernel module + `Portal` plugin |
| **Hypercalls** | Guest → Host | Custom event-driven callbacks | PANDA hypercall API + `SendHypercall` plugin |
| **VPN/vsock** | Bidirectional | Network tunnel for guest networking | `vhost-device-vsock` + `VPN` plugin |
| **Shared Directory** | Bidirectional | Filesystem sharing via virtfs | QEMU `-virtfs` with 9P protocol |
| **Serial Console** | Bidirectional | Console output and root shell access | QEMU serial devices (ttyS0/ttyAMA0) |

**Overall Communication Architecture**

```mermaid
graph TB
    subgraph "Guest System"
        GuestProc["Guest Process<br/>(userspace)"]
        IglooKO["igloo.ko<br/>Kernel Module"]
        Kernel["Linux Kernel"]
        
        GuestProc -->|"syscall/ioctl"| IglooKO
        GuestProc -->|"syscall"| Kernel
        IglooKO -->|"hypercall"| Kernel
    end
    
    subgraph "QEMU/PANDA Layer"
        PANDA["PANDA<br/>Hypercall Handler"]
        VirtFS["9P Server<br/>(virtfs)"]
        VsockDev["vsock Device<br/>(vhost-user)"]
        SerialDev["Serial Device<br/>(ttyS0/ttyAMA0)"]
    end
    
    subgraph "Host Plugins"
        Portal["Portal Plugin<br/>portal.py"]
        LiveImage["LiveImage Plugin<br/>live_image.py"]
        Uprobes["Uprobes Plugin<br/>uprobes.py"]
        PortalCall["PortalCall Plugin<br/>portalcall.py"]
        SendHyper["SendHypercall Plugin<br/>send_hypercall.py"]
        VPN["VPN Plugin"]
    end
    
    subgraph "Host Infrastructure"
        SharedDir["Shared Directory<br/>results/N/shared_dir"]
        VhostVsock["vhost-device-vsock<br/>Process"]
        ConsoleLog["console.log"]
    end
    
    Kernel -->|"IGLOO_HYPER_*"| PANDA
    PANDA -->|"callback"| Portal
    PANDA -->|"callback"| SendHyper
    
    Portal -->|"register interrupts"| Uprobes
    Portal -->|"provides API"| LiveImage
    Portal -->|"provides API"| PortalCall
    
    Kernel -->|"9P protocol"| VirtFS
    VirtFS -->|"mount"| SharedDir
    
    Kernel -->|"vsock packets"| VsockDev
    VsockDev -->|"unix socket"| VhostVsock
    VhostVsock -->|"network tunnel"| VPN
    
    Kernel -->|"serial output"| SerialDev
    SerialDev -->|"write"| ConsoleLog
```

Sources: [pyplugins/hyper/portal.py:1-129](), [pyplugins/apis/send_hypercall.py:44-75](), [pyplugins/apis/uprobes.py:47-55]()

---

## Portal System

The `Portal` plugin provides the foundational memory-mapped communication mechanism. It manages memory regions registered via `IGLOO_HYPER_REGISTER_MEM_REGION` [pyplugins/hyper/portal.py:181-182]() and handles structured commands via `PortalCmd` [pyplugins/hyper/portal.py:55-126]().

For details, see [Portal Plugin and Memory Regions](#4.1).

### Architecture

The Portal system uses a per-CPU memory region containing a `region_header` [pyplugins/hyper/portal.py:174-175]().

**Portal Memory Region Structure**

```mermaid
graph LR
    subgraph "Guest Memory"
        MemRegion["Memory Region<br/>(per-CPU)"]
        Header["region_header<br/>32 bytes"]
        DataArea["Data Area<br/>(variable size)"]
        
        MemRegion --> Header
        MemRegion --> DataArea
    end
    
    subgraph "region_header Fields"
        Op["op: u32<br/>(operation code)"]
        Size["size: u32<br/>(data size)"]
        Addr["addr: u64<br/>(address/value)"]
        Pid["pid: u64<br/>(process ID)"]
    end
    
    Header --> Op
    Header --> Size
    Header --> Addr
    Header --> Pid
    
    subgraph "Host Access"
        Portal["Portal Plugin"]
        ReadState["_read_memregion_state()"]
        WriteState["_write_memregion_state()"]
    end
    
    Portal --> ReadState
    Portal --> WriteState
    
    ReadState -.->|"read"| Header
    WriteState -.->|"write"| Header
```

Sources: [pyplugins/hyper/portal.py:173-176](), [pyplugins/hyper/portal.py:286-300]()

### PortalCmd Protocol

The `PortalCmd` class encapsulates operations defined in the `HYPER_OP` enum [pyplugins/hyper/consts.py:52-64]().

**Key Operations:**
- `HYPER_OP_READ`: Read memory from guest [pyplugins/apis/mem.py:198-203]().
- `HYPER_OP_WRITE`: Write data to guest [pyplugins/apis/mem.py:153-154]().
- `HYPER_OP_OSI_PROC`: Query process info [pyplugins/apis/osi.py:179-180]().

Sources: [pyplugins/hyper/portal.py:55-113](), [pyplugins/hyper/consts.py:51-64]()

---

## Communication Channels

Penguin uses multiple hypercall-based channels to bridge the guest and host.

For details, see [Communication Channels](#4.3).

### Custom Hypercalls (SendHypercall)

The `SendHypercall` plugin handles custom commands from the guest utility `send_hypercall` [guest-utils/native/Makefile:63-65]().

**Hypercall Flow:**
1. Guest prepares a pointer array containing command and arguments.
2. Guest issues `IGLOO_SEND_HYPERCALL` (0xB335A535) [pyplugins/apis/events.py:78]().
3. Host `on_send_hypercall` reads the pointers and dispatches to registered callbacks [pyplugins/apis/send_hypercall.py:116-179]().

### PortalCall (Syscall Interception)

The `PortalCall` plugin intercepts `sendto` syscalls with a magic number to execute host-side functions without a dedicated hypercall instruction.

### Event System

The `Events` plugin maps hypercall magic numbers to named events like `igloo_open` or `igloo_shell` [pyplugins/apis/events.py:57-81](). It uses `panda.arch.get_arg` to extract parameters from CPU registers [pyplugins/apis/events.py:128-129]().

Sources: [pyplugins/apis/send_hypercall.py:74-75](), [pyplugins/apis/events.py:57-81](), [pyplugins/apis/events.py:123-149]()

---

## Guest Filesystem Provisioning

Penguin dynamically constructs the guest environment using the `LiveImage` plugin and a set of static utilities.

For details, see [Guest Filesystem Provisioning](#4.2).

### /igloo Directory Structure

The guest environment is centered around the `/igloo/` directory, which contains:
- `boot/`: Boot scripts like `preinit.sh`.
- `static/`: Static binaries including `busybox`, `hyp_file_op`, and `send_portalcall` [guest-utils/native/Makefile:67-73]().
- `igloo.ko`: The kernel module enabling Portal communication.

### File Transfer (hyp_file_op)

The `hyp_file_op` utility allows the guest to request files from the host via Portal commands [guest-utils/native/Makefile:67-69](). The host `LiveImage` plugin serves these requests, providing the root filesystem tarball and configuration patches.

Sources: [pyplugins/core/live_image.py:46-54](), [guest-utils/native/Makefile:67-73]()

---

# Page: Portal Plugin and Memory Regions

# Portal Plugin and Memory Regions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyplugins/apis/portalcall.py](pyplugins/apis/portalcall.py)
- [pyplugins/core/live_image.py](pyplugins/core/live_image.py)
- [pyplugins/hyper/__init__.py](pyplugins/hyper/__init__.py)
- [pyplugins/hyper/consts.py](pyplugins/hyper/consts.py)
- [pyplugins/hyper/portal.py](pyplugins/hyper/portal.py)
- [pyplugins/interventions/__init__.py](pyplugins/interventions/__init__.py)
- [src/resources/preinit.sh](src/resources/preinit.sh)

</details>



This document describes the Portal plugin, which provides the fundamental mechanism for guest-host communication in Penguin through memory-mapped regions and hypercalls. The Portal plugin enables efficient bidirectional data transfer and implements a generator-based protocol for stateful command processing.

For information about how the Portal is used by specific plugins for filesystem provisioning, see [Guest Filesystem Provisioning](#4.2). For details about other communication channels like vsock and serial consoles, see [Communication Channels](#4.3). For the broader plugin architecture, see [Plugin System](#3.5).

---

## Architecture Overview

The Portal plugin serves as the foundation for all guest-host communication by providing a memory-mapped interface that guest code can access via hypercalls. It manages shared memory regions, processes commands from the guest, and coordinates interrupt-based notifications to multiple plugins.

**Diagram: Portal Plugin Architecture**

```mermaid
graph TB
    subgraph Guest["Guest Environment"]
        GuestCode["Guest Code<br/>(C code in igloo.ko)"]
        Hypercall["Hypercall Interface<br/>(IGLOO_HYPER_PORTAL_INTERRUPT)"]
        MemRegion["Memory Region<br/>(region_header + data)"]
    end
    
    subgraph Portal["Portal Plugin<br/>(pyplugins/hyper/portal.py)"]
        PortalClass["Portal class"]
        WrapMethod["wrap()<br/>Generator management"]
        InterruptSystem["Interrupt System<br/>_interrupt_handlers<br/>_pending_interrupts"]
        MemOps["Memory Operations<br/>_read_memregion_state()<br/>_write_memregion_state()"]
    end
    
    subgraph HostPlugins["Host Plugins"]
        LiveImage["LiveImage"]
        Uprobes["Uprobes"]
        Pseudofiles["Pseudofiles"]
        OtherPlugins["Other Plugins..."]
    end
    
    subgraph PANDA["PANDA API"]
        HypercallReg["panda.hypercall()"]
        VirtMem["panda.virtual_memory_read()<br/>panda.virtual_memory_write()"]
        KFFI["plugins.kffi<br/>(Kernel FFI)"]
    end
    
    GuestCode -->|"Makes hypercall"| Hypercall
    Hypercall -->|"Triggers callback"| PortalClass
    GuestCode -->|"Writes to"| MemRegion
    MemRegion -->|"Reads from"| MemOps
    
    PortalClass -->|"Registers hypercalls"| HypercallReg
    MemOps -->|"Accesses guest memory"| VirtMem
    MemOps -->|"Reads region_header"| KFFI
    
    PortalClass -->|"Uses"| WrapMethod
    PortalClass -->|"Manages"| InterruptSystem
    
    LiveImage -->|"register_interrupt_handler()"| InterruptSystem
    Uprobes -->|"register_interrupt_handler()"| InterruptSystem
    Pseudofiles -->|"register_interrupt_handler()"| InterruptSystem
    OtherPlugins -->|"register_interrupt_handler()"| InterruptSystem
    
    InterruptSystem -->|"queue_interrupt()"| PortalClass
    PortalClass -->|"Calls handler"| LiveImage
    PortalClass -->|"Calls handler"| Uprobes
```

**Sources:** [pyplugins/hyper/portal.py:1-539]()

---

## Memory Region Structure

The Portal plugin communicates with the guest through memory-mapped regions that follow a specific structure. Each region consists of a header followed by a data payload.

**Diagram: Memory Region Layout**

```mermaid
graph TB
    subgraph MemoryLayout["Memory Region Layout"]
        Header["region_header<br/>(32 bytes)"]
        Data["Data Payload<br/>(up to regions_size bytes)"]
        
        Header --> Data
    end
    
    subgraph HeaderFields["region_header Structure"]
        Op["op: uint64_t<br/>(Operation code from HYPER_OP)"]
        Addr["addr: uint64_t<br/>(Address field)"]
        Size["size: uint64_t<br/>(Data size in bytes)"]
        Pid["pid: uint64_t<br/>(Process ID or CURRENT_PID_NUM)"]
        
        Op --> Addr
        Addr --> Size
        Size --> Pid
    end
    
    subgraph Operations["HYPER_OP Constants"]
        Read["HYPER_OP_READ<br/>(Read memory request)"]
        Write["HYPER_OP_WRITE<br/>(Write memory request)"]
        ReadOK["HYPER_RESP_READ_OK<br/>(Successful read)"]
        WriteOK["HYPER_RESP_WRITE_OK<br/>(Successful write)"]
        None["HYPER_OP_NONE<br/>(No operation)"]
    end
    
    MemoryLayout --> HeaderFields
    HeaderFields --> Operations
```

The memory region is accessed through these key methods:

| Method | Purpose | Source |
|--------|---------|--------|
| `_read_memregion_state()` | Reads `region_header` fields (op, addr, size) | [pyplugins/hyper/portal.py:286-300]() |
| `_read_memregion_data()` | Reads data payload following the header | [pyplugins/hyper/portal.py:302-324]() |
| `_write_memregion_state()` | Writes `region_header` fields to guest memory | [pyplugins/hyper/portal.py:325-370]() |
| `_write_memregion_data()` | Writes data payload following the header | [pyplugins/hyper/portal.py:371-391]() |

The header is read using the KFFI (Kernel FFI) system at [pyplugins/hyper/portal.py:297](), which provides access to the `region_header` C structure. The size of the memory region is registered by the guest via the `IGLOO_HYPER_REGISTER_MEM_REGION` hypercall and stored in `self.regions_size` at [pyplugins/hyper/portal.py:529-530]().

**Sources:** [pyplugins/hyper/portal.py:286-391](), [pyplugins/hyper/consts.py:51-64]()

---

## PortalCmd Object

The `PortalCmd` class encapsulates commands sent through the portal mechanism, centralizing the logic for constructing portal commands and reducing complexity in command handling.

**Diagram: PortalCmd Class Structure**

```mermaid
classDiagram
    class PortalCmd {
        +int op
        +int addr
        +int size
        +int pid
        +bytes data
        +__init__(op, addr, size, pid, data)
        +none() PortalCmd
    }
    
    class HYPER_OP {
        <<enumeration>>
        HYPER_OP_NONE
        HYPER_OP_READ
        HYPER_OP_WRITE
        HYPER_RESP_READ_OK
        HYPER_RESP_WRITE_OK
    }
    
    PortalCmd --> HYPER_OP : uses
```

| Field | Type | Purpose | Default |
|-------|------|---------|---------|
| `op` | `int` | Operation code from `HYPER_OP` enum | Required |
| `addr` | `int` | Memory address for operation | `0` |
| `size` | `int` | Size of data in bytes | `len(data)` or `0` |
| `pid` | `int` | Process ID or `CURRENT_PID_NUM` (0xffffffff) | `CURRENT_PID_NUM` |
| `data` | `bytes` | Optional data payload | `None` |

The `PortalCmd` constructor at [pyplugins/hyper/portal.py:72-114]() supports both integer and string operation codes. When a string is provided, it is resolved to the corresponding `HYPER_OP` constant at [pyplugins/hyper/portal.py:95-101](). The `none()` class method at [pyplugins/hyper/portal.py:116-126]() creates a command representing no operation, used to signal completion or errors.

**Sources:** [pyplugins/hyper/portal.py:55-128]()

---

## Portal Plugin Class

The `Portal` class (defined at [pyplugins/hyper/portal.py:129-539]()) is the main plugin that manages all portal communication and interrupts.

**Key Attributes:**

| Attribute | Type | Purpose |
|-----------|------|---------|
| `portal_interrupt` | `int` | Guest memory address for interrupt flag | 
| `_interrupt_handlers` | `dict[str, Callable]` | Maps plugin names to handler functions |
| `_pending_interrupts` | `set[str]` | Set of plugin names with pending work |
| `regions_size` | `int` | Size of memory region data area |
| `endian_format` | `str` | Struct format character (`'<'` or `'>'`) |

**Initialization and Hypercall Registration:**

The Portal plugin registers three hypercalls during initialization at [pyplugins/hyper/portal.py:181-187]():

```mermaid
graph LR
    Init["Portal.__init__()"] --> RegMem["IGLOO_HYPER_REGISTER_MEM_REGION<br/>_register_cpu_memregion()"]
    Init --> EnableInt["IGLOO_HYPER_ENABLE_PORTAL_INTERRUPT<br/>_register_portal_interrupt()"]
    Init --> HandleInt["IGLOO_HYPER_PORTAL_INTERRUPT<br/>_portal_interrupt()"]
    
    RegMem -->|"Sets"| RegSize["regions_size"]
    EnableInt -->|"Sets"| IntAddr["portal_interrupt address"]
    HandleInt -->|"Processes"| Interrupts["Plugin interrupts"]
```

**Sources:** [pyplugins/hyper/portal.py:129-188](), [pyplugins/hyper/consts.py:1-64]()

---

## Communication Protocol

The Portal implements a bidirectional command-response protocol between the guest and host plugins.

**Diagram: Command Flow Protocol**

```mermaid
sequenceDiagram
    participant Guest as Guest Code
    participant MemRegion as Memory Region
    participant Portal as Portal Plugin
    participant Handler as Plugin Handler
    
    Guest->>MemRegion: Write command to region_header<br/>(op, addr, size, pid)
    Guest->>MemRegion: Write data payload (if any)
    Guest->>Portal: Hypercall: IGLOO_HYPER_PORTAL_INTERRUPT
    
    Portal->>MemRegion: _read_memregion_state()
    Portal->>MemRegion: _read_memregion_data() (if needed)
    
    Portal->>Handler: Invoke generator handler<br/>(wrapped function)
    Handler-->>Portal: Yield PortalCmd
    
    Portal->>MemRegion: _write_memregion_state()<br/>(response op, addr, size, pid)
    Portal->>MemRegion: _write_memregion_data() (if needed)
    Portal-->>Guest: Return from hypercall
    
    Guest->>MemRegion: Read response from region_header
    Guest->>MemRegion: Read response data (if any)
```

**Operation Code Classification:**

The `_handle_input_state()` method at [pyplugins/hyper/portal.py:392-431]() processes incoming commands and classifies them:

| Operation Code | Category | Handling |
|----------------|----------|----------|
| `HYPER_OP_NONE` | No operation | Skip processing |
| `HYPER_RESP_READ_OK` | Successful read | Read data, send to generator |
| `HYPER_RESP_READ_PARTIAL` | Partial read | Read data, send to generator |
| `HYPER_RESP_READ_NUM` | Numeric result | Send size value to generator |
| `HYPER_RESP_WRITE_OK` | Successful write | Continue generator |
| `HYPER_RESP_READ_FAIL` | Read failure | Log error |
| `HYPER_RESP_WRITE_FAIL` | Write failure | Log error |

Commands must have the `HYPER_RESP_NONE` bit cleared to be valid responses (checked at [pyplugins/hyper/portal.py:406]()).

**Sources:** [pyplugins/hyper/portal.py:392-431]()

---

## Generator-Based Handler Mechanism

The Portal plugin uses a sophisticated generator-based mechanism to manage stateful command processing across multiple hypercalls. This is implemented through the `wrap()` method at [pyplugins/hyper/portal.py:447-518]().

**Diagram: Generator State Management**

```mermaid
graph TB
    subgraph WrapFunction["wrap() Method"]
        CheckIterator["Check if iterator exists<br/>for cpu_memregion"]
        CreateIterator["Create new iterator<br/>from handler function"]
        ReadInput["_handle_input_state()<br/>Read guest response"]
        
        CheckIterator -->|"No iterator"| CreateIterator
        CheckIterator -->|"Iterator exists"| ReadInput
    end
    
    subgraph IteratorOps["Iterator Operations"]
        NextOp["next(iterator)<br/>(Initial call)"]
        SendData["iterator.send(data)<br/>(With guest response)"]
        StopIter["StopIteration<br/>(Handler complete)"]
        
        CreateIterator --> NextOp
        ReadInput --> SendData
        SendData --> StopIter
    end
    
    subgraph StateStorage["State Storage"]
        Iterators["iterators = {}<br/>cpu_memregion -> Iterator"]
        IterTime["iteration_time = {}<br/>cpu_memregion -> timestamp"]
    end
    
    subgraph OutputHandling["Output Handling"]
        YieldCmd["Yield PortalCmd"]
        WriteCmd["_write_portalcmd()<br/>Write to memory region"]
        
        NextOp --> YieldCmd
        SendData --> YieldCmd
        YieldCmd --> WriteCmd
    end
    
    WrapFunction --> StateStorage
    IteratorOps --> OutputHandling
```

**Key Features:**

1. **Iterator Storage:** Each `cpu_memregion` address gets its own iterator stored in the `iterators` dictionary at [pyplugins/hyper/portal.py:457]().

2. **State Persistence:** Iterators persist across hypercalls, maintaining state between guest requests at [pyplugins/hyper/portal.py:471-482]().

3. **Data Flow:**
   - Initial call: `next(iterator)` to start the generator at [pyplugins/hyper/portal.py:489]()
   - Subsequent calls: `iterator.send(data)` to resume with response data at [pyplugins/hyper/portal.py:491-495]()
   - Completion: `StopIteration` exception signals end, return value is in `e.value` at [pyplugins/hyper/portal.py:499-503]()

4. **Command Validation:** The wrapper checks that yielded values are `PortalCmd` instances at [pyplugins/hyper/portal.py:508-516]().

**Example Handler Pattern:**

```python
@portal.wrap
def my_handler(cpu):
    # Yield a read command
    data = yield PortalCmd("READ", addr=0x1000, size=256)
    
    # Process received data
    result = process(data)
    
    # Yield a write command
    yield PortalCmd("WRITE", addr=0x2000, data=result)
    
    # Return value when complete
    return True
```

**Sources:** [pyplugins/hyper/portal.py:447-518]()

---

## Interrupt System

The Portal plugin implements an interrupt queuing system that allows multiple plugins to register handlers and receive notifications when work is pending.

**Diagram: Interrupt Handler Architecture**

```mermaid
graph TB
    subgraph Registration["Handler Registration"]
        RegMethod["register_interrupt_handler()<br/>(plugin_name, handler_fn)"]
        Handlers["_interrupt_handlers dict<br/>{plugin_name: handler_fn}"]
        
        RegMethod -->|"Stores"| Handlers
    end
    
    subgraph Queueing["Interrupt Queueing"]
        QueueMethod["queue_interrupt()<br/>(plugin_name)"]
        Pending["_pending_interrupts set<br/>{plugin_name, ...}"]
        SetInt["_portal_set_interrupt()<br/>Write 1 to portal_interrupt"]
        
        QueueMethod -->|"Adds to"| Pending
        QueueMethod --> SetInt
    end
    
    subgraph Processing["Interrupt Processing"]
        PortalInt["_portal_interrupt()<br/>Hypercall handler"]
        CopyPending["Copy _pending_interrupts"]
        ClearPending["Clear _pending_interrupts"]
        ClearInt["_portal_clear_interrupt()<br/>Write 0 to portal_interrupt"]
        InvokeHandler["Invoke handler_fn()<br/>yield from handler_fn()"]
        
        PortalInt --> CopyPending
        CopyPending --> ClearPending
        ClearPending --> ClearInt
        ClearInt --> InvokeHandler
    end
    
    subgraph MemoryOps["Memory Operations"]
        IntAddr["portal_interrupt address<br/>(Guest memory)"]
        WriteMem["panda.virtual_memory_write()"]
        
        SetInt --> WriteMem
        ClearInt --> WriteMem
        WriteMem -->|"Updates"| IntAddr
    end
    
    Registration --> Queueing
    Queueing --> Processing
    Processing --> MemoryOps
```

**Interrupt Lifecycle:**

1. **Registration:** Plugins call `register_interrupt_handler()` at [pyplugins/hyper/portal.py:193-212]() to register a handler function. The handler must be a generator that can be used with `yield from`.

2. **Queueing:** When a plugin has work to do, it calls `queue_interrupt()` at [pyplugins/hyper/portal.py:213-234](). This:
   - Adds the plugin name to `_pending_interrupts` set
   - Writes `1` to the `portal_interrupt` address in guest memory via `_portal_set_interrupt()` at [pyplugins/hyper/portal.py:264-270]()

3. **Guest Detection:** The guest kernel module monitors the `portal_interrupt` address and makes a hypercall when it detects a change.

4. **Processing:** The `_portal_interrupt()` handler at [pyplugins/hyper/portal.py:172-191]():
   - Copies the set of pending interrupts
   - Clears the `_pending_interrupts` set
   - Writes `0` to the `portal_interrupt` address via `_portal_clear_interrupt()` at [pyplugins/hyper/portal.py:272-278]()
   - Invokes each registered handler using `yield from handler_fn()`

5. **Re-triggering:** The `wrap()` method checks for pending interrupts at [pyplugins/hyper/portal.py:462-464]() and re-triggers the interrupt if needed.

**Sources:** [pyplugins/hyper/portal.py:172-278]()

---

## Memory Region Access Methods

The Portal plugin provides a comprehensive set of methods for reading and writing to memory regions, handling endianness and size constraints.

**Method Reference Table:**

| Method | Parameters | Returns | Purpose |
|--------|-----------|---------|---------|
| `_read_memregion_state()` | `cpum: tuple` | `tuple[int, int, int]` | Reads (op, addr, size) from region_header |
| `_read_memregion_data()` | `cpum: tuple, size: int` | `Optional[bytes]` | Reads data payload |
| `_write_memregion_state()` | `cpum: tuple, op: int, addr: int, size: int, pid: Optional[int]` | `None` | Writes region_header fields |
| `_write_memregion_data()` | `cpum: tuple, data: bytes` | `None` | Writes data payload |
| `_write_portalcmd()` | `cpum: tuple, cmd: PortalCmd` | `None` | Writes complete PortalCmd |

**Special Handling:**

1. **Endianness:** The plugin uses `self.endian_format` (set at [pyplugins/hyper/portal.py:172]()) to correctly pack/unpack data based on the target architecture's endianness.

2. **Size Validation:** Methods check that data size doesn't exceed `regions_size` at [pyplugins/hyper/portal.py:314-317](), [pyplugins/hyper/portal.py:341-347](), and [pyplugins/hyper/portal.py:382-385]().

3. **Address Conversion:** Negative addresses are converted to unsigned at [pyplugins/hyper/portal.py:348-352]() to handle sign extension issues.

4. **KFFI Integration:** The `_read_memregion_state()` uses `kffi.read_type_panda()` at [pyplugins/hyper/portal.py:297]() to read the structured header, while `_write_memregion_state()` uses `kffi.new()` at [pyplugins/hyper/portal.py:360]() to construct the header structure.

5. **Error Handling:** All memory operations are wrapped in try-except blocks to catch `ValueError` exceptions from PANDA's memory access functions at [pyplugins/hyper/portal.py:318-323](), [pyplugins/hyper/portal.py:366-369](), and [pyplugins/hyper/portal.py:386-390]().

**Sources:** [pyplugins/hyper/portal.py:286-446]()

---

## Integration with Other Plugins

The Portal plugin provides APIs that other plugins use to implement their functionality. This enables a modular architecture where specialized plugins build on the portal foundation.

**Diagram: Plugin Integration Pattern**

```mermaid
graph TB
    subgraph CoreInfra["Core Infrastructure"]
        Portal["Portal Plugin"]
        KFFI["KFFI Plugin<br/>(Kernel FFI)"]
        Syscalls["Syscalls Plugin"]
    end
    
    subgraph HigherLevel["Higher-Level Plugins"]
        LiveImage["LiveImage<br/>(Filesystem provisioning)"]
        Uprobes["Uprobes<br/>(Function instrumentation)"]
        Pseudofiles["Pseudofiles<br/>(Device emulation)"]
        Portalcall["Portalcall<br/>(API wrapper)"]
    end
    
    subgraph APIs["Portal APIs Used"]
        RegInt["register_interrupt_handler()<br/>Register generator handler"]
        QueueInt["queue_interrupt()<br/>Trigger plugin interrupt"]
        WrapGen["wrap()<br/>Wrap generator function"]
    end
    
    LiveImage -->|"Uses"| RegInt
    LiveImage -->|"Uses"| QueueInt
    Uprobes -->|"Uses"| RegInt
    Uprobes -->|"Uses"| QueueInt
    Pseudofiles -->|"Uses"| RegInt
    Pseudofiles -->|"Uses"| QueueInt
    Portalcall -->|"Uses"| WrapGen
    
    APIs -->|"Provided by"| Portal
    
    Portal -->|"Depends on"| KFFI
    Syscalls -->|"May use"| Portal
```

**Common Integration Patterns:**

1. **Generator-Based Command Processing:**
   - Plugins wrap their handler functions with `@portal.wrap` or manually call `portal.wrap()`
   - Handlers yield `PortalCmd` objects to communicate with guest
   - Data is sent back to handler via `yield` expressions

2. **Interrupt-Driven Notifications:**
   - Plugins register an interrupt handler during initialization
   - When the plugin has work for the guest, it calls `queue_interrupt()`
   - The Portal invokes the handler when the guest is ready

3. **Constants Access:**
   - All plugins import operation codes from `hyper.consts` at [pyplugins/hyper/consts.py:1-64]()
   - The `HYPER_OP` enum provides operation codes
   - The `igloo_hypercall_constants` enum provides hypercall numbers

**Plugin Dependencies:**

The Portal plugin depends on:
- `plugins.kffi` for kernel FFI types (accessed at [pyplugins/hyper/portal.py:48]())
- PANDA's hypercall registration system
- PANDA's virtual memory read/write functions

Other plugins depend on Portal for:
- Memory-mapped guest communication
- Interrupt-driven notification system
- Stateful command processing via generators

**Sources:** [pyplugins/hyper/portal.py:1-539](), [pyplugins/hyper/consts.py:1-64]()

---

## Cleanup and Lifecycle

The Portal plugin implements proper cleanup to ensure resources are released when the plugin is unloaded.

**Cleanup Methods:**

| Method | Called When | Purpose |
|--------|-------------|---------|
| `_cleanup_all_interrupts()` | On demand or during uninit | Clears all interrupt handlers and pending interrupts |
| `uninit()` | Plugin unload | Calls `_cleanup_all_interrupts()` |

The `uninit()` method at [pyplugins/hyper/portal.py:532-538]() ensures that:
- All registered interrupt handlers are removed from `_interrupt_handlers`
- All pending interrupts are cleared from `_pending_interrupts`
- No stale handlers remain that could be called after plugin unload

This cleanup pattern is important because the Portal plugin can have many registered handlers from other plugins, and proper cleanup prevents dangling references or callbacks to unloaded code.

**Sources:** [pyplugins/hyper/portal.py:236-244](), [pyplugins/hyper/portal.py:532-538]()

---

# Page: Guest Filesystem Provisioning

# Guest Filesystem Provisioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [get_release.sh](get_release.sh)
- [guest-utils/native/Makefile](guest-utils/native/Makefile)
- [guest-utils/native/hyp_file_op.c](guest-utils/native/hyp_file_op.c)
- [guest-utils/native/portal_call.h](guest-utils/native/portal_call.h)
- [guest-utils/native/send_hypercall.c](guest-utils/native/send_hypercall.c)
- [guest-utils/native/send_hypercall_raw.c](guest-utils/native/send_hypercall_raw.c)
- [guest-utils/native/send_portalcall.c](guest-utils/native/send_portalcall.c)
- [guest-utils/native/send_syscall.c](guest-utils/native/send_syscall.c)
- [guest-utils/native/test_nvram.c](guest-utils/native/test_nvram.c)
- [guest-utils/scripts/bash](guest-utils/scripts/bash)
- [guest-utils/scripts/exit0.sh](guest-utils/scripts/exit0.sh)
- [guest-utils/scripts/fw_printenv](guest-utils/scripts/fw_printenv)
- [guest-utils/scripts/igloo_profile](guest-utils/scripts/igloo_profile)
- [guest-utils/scripts/openssl](guest-utils/scripts/openssl)
- [guest-utils/scripts/random_seed](guest-utils/scripts/random_seed)
- [guest-utils/scripts/ssh-keygen](guest-utils/scripts/ssh-keygen)
- [pyplugins/apis/portalcall.py](pyplugins/apis/portalcall.py)
- [pyplugins/core/live_image.py](pyplugins/core/live_image.py)
- [src/resources/init.sh](src/resources/init.sh)
- [src/resources/preinit.sh](src/resources/preinit.sh)
- [src/resources/source.d/10_setup_mounts.sh](src/resources/source.d/10_setup_mounts.sh)
- [src/resources/source.d/20_populate_nvram.sh](src/resources/source.d/20_populate_nvram.sh)
- [src/resources/source.d/30_seed_random.sh](src/resources/source.d/30_seed_random.sh)
- [src/resources/source.d/40_mount_shared_dir.sh](src/resources/source.d/40_mount_shared_dir.sh)
- [src/resources/source.d/50_launch_root_shell.sh](src/resources/source.d/50_launch_root_shell.sh)
- [src/resources/source.d/55_force_www.sh](src/resources/source.d/55_force_www.sh)
- [src/resources/source.d/60_launch_vpn.sh](src/resources/source.d/60_launch_vpn.sh)
- [src/resources/source.d/70_make_devs.sh](src/resources/source.d/70_make_devs.sh)
- [tests/unit_tests/test_target/patches/tests/core_dumps.yaml](tests/unit_tests/test_target/patches/tests/core_dumps.yaml)
- [tests/unit_tests/test_target/patches/tests/devfs_passthrough.yaml](tests/unit_tests/test_target/patches/tests/devfs_passthrough.yaml)
- [tests/unit_tests/test_target/patches/tests/nvram.yaml](tests/unit_tests/test_target/patches/tests/nvram.yaml)
- [tests/unit_tests/test_target/patches/tests/proc_self.yaml](tests/unit_tests/test_target/patches/tests/proc_self.yaml)
- [tests/unit_tests/test_target/scripts/init.sh](tests/unit_tests/test_target/scripts/init.sh)
- [tests/unit_tests/test_target/scripts/run_tests.sh](tests/unit_tests/test_target/scripts/run_tests.sh)

</details>



## Purpose and Scope

This page documents the guest filesystem provisioning system in Penguin, specifically the `/igloo/` directory structure injected into guest disk images. This infrastructure provides the minimal userspace and kernel components necessary for guest-host communication, environment setup, and automated patching during emulation.

For information about runtime communication mechanisms, see [Communication Channels](#4.3). For details about the Portal plugin managing hypervisor-level interaction, see [Portal Plugin and Memory Regions](#4.1).

## Overview

The guest filesystem provisioning system creates a special `/igloo/` directory tree containing:
- A custom `preinit.sh` script that serves as the guest's initial entry point.
- Essential static binaries (busybox, communication utilities).
- The `igloo.ko` kernel module for hypervisor communication.
- A `live_image` system for dynamic file patching and deployment.

These components are injected into the disk image during the image generation phase and are configured to run before the firmware's native init system.

Sources: [src/resources/preinit.sh:1-9](), [pyplugins/core/live_image.py:5-15](), [guest-utils/native/Makefile:1-58]()

## /igloo/ Directory Structure

The `/igloo/` directory is organized into functional subdirectories to separate boot logic, utilities, and configuration.

### Directory Layout

```text
/igloo/
├── boot/
│   ├── preinit.sh       # Initial boot script
│   ├── busybox          # Static multi-call binary
│   ├── igloo.ko         # Hypervisor interface module
│   └── gen_live_image.sh # Script generated by LiveImage plugin
├── utils/
│   ├── hyp_file_op      # File transfer utility (Hypercall-based)
│   ├── send_portalcall  # Portal communication utility (Syscall-based)
│   ├── send_hypercall   # Raw hypercall utility
│   └── sh -> busybox    # Shell symlink
├── init.d/              # User-supplied initialization scripts
├── source.d/            # Modular shell snippets (mounts, networking)
└── libnvram/            # Staging for NVRAM emulation files
```

### Component Roles

| Component | Path | Description |
|-----------|------|-------------|
| **Busybox** | `/igloo/boot/busybox` | Provides `sh`, `mount`, `insmod`, `tar`, etc. [src/resources/preinit.sh:2-4]() |
| **hyp_file_op** | `/igloo/utils/hyp_file_op` | Uses hypercalls to `get` or `put` files from the host. [src/resources/preinit.sh:3]() |
| **send_portalcall** | `/igloo/utils/send_portalcall` | Wraps `SYS_sendto` with `PORTAL_MAGIC` to trigger host handlers. [guest-utils/native/portal_call.h:13-15]() |
| **igloo.ko** | `/igloo/boot/igloo.ko` | Kernel module enabling hypervisor communication. [src/resources/preinit.sh:2]() |

Sources: [src/resources/preinit.sh:1-9](), [guest-utils/native/portal_call.h:7-15](), [src/resources/init.sh:1-24]()

## Boot Sequence and Preinit

The boot process uses a multi-stage script approach to transition from the Penguin environment to the firmware's native init.

### Preinit Logic (`preinit.sh`)

The `preinit.sh` script is the first process run by the kernel. It sets up the communication bridge before anything else.

```mermaid
graph TD
    Kernel["Kernel Boot"] --> PID1["/igloo/boot/preinit.sh"]
    PID1 --> Insmod["insmod igloo.ko"]
    Insmod --> GetLive["hyp_file_op get gen_live_image.sh"]
    GetLive --> RunLive["sh gen_live_image.sh"]
    RunLive --> FinalInit["exec /igloo/init"]
```

Sources: [src/resources/preinit.sh:1-9]()

### The Init Wrapper (`init.sh`)

After `preinit.sh` completes the basic bridge and filesystem patching, it executes `/igloo/init` (usually `src/resources/init.sh`), which modularizes the remaining setup.

1. **Source Scripts**: Iterates through `/igloo/source.d/*` to set up mounts, NVRAM, and networking. [src/resources/init.sh:4-6]()
2. **User Scripts**: Executes executable scripts in `/igloo/init.d/*`. [src/resources/init.sh:9-16]()
3. **Transition**: Executes the binary path defined in the `igloo_init` environment variable. [src/resources/init.sh:18-21]()

Sources: [src/resources/init.sh:1-24](), [src/resources/source.d/10_setup_mounts.sh:1-10]()

## LiveImage Provisioning

The `LiveImage` plugin (`pyplugins/core/live_image.py`) is responsible for generating the `gen_live_image.sh` script and associated file blobs that `preinit.sh` fetches.

### Action Planning

The plugin plans filesystem actions in a specific order to ensure dependencies (like directories) exist before files are placed.

```mermaid
graph LR
    subgraph "Order of Operations"
        A["delete"] --> B["move"]
        B --> C["shim"]
        C --> D["dir"]
        D --> E["host_file"]
        E --> F["inline_file"]
        F --> G["binary_patch"]
        G --> H["dev"]
        H --> I["symlink"]
    end
```

Sources: [pyplugins/core/live_image.py:93-105]()

### Data Flow: Host to Guest

The `LiveImage` plugin stages files in a temporary directory and uses a tarball for deployment.

1. **Staging**: Files defined in `static_files` are copied to a host-side temporary directory. [pyplugins/core/live_image.py:142-165]()
2. **Script Generation**: `_generate_setup_script` creates a shell script that uses `hyp_file_op` to pull the tarball and extract it. [pyplugins/core/live_image.py:107-130]()
3. **Binary Patching**: Patches are queued and applied via a single batched hypercall `BATCH_PATCH_FILES_ACTION_MAGIC` (0xf113c0e0) for efficiency. [pyplugins/core/live_image.py:48](), [pyplugins/core/live_image.py:111]()

Sources: [pyplugins/core/live_image.py:62-115](), [pyplugins/core/live_image.py:137-175]()

## Guest Utilities (Native)

Penguin provides a suite of C utilities cross-compiled for multiple architectures (MIPS, ARM, x86_64, PPC, RISC-V).

### send_portalcall

This utility allows userspace programs to trigger Penguin host plugins. It uses the `sendto` syscall with a specific `PORTAL_MAGIC` value.

- **Magic Value**: `0xc1d1e1f1`. [guest-utils/native/portal_call.h:8-10]()
- **Implementation**: It packages up to 10 arguments into a `uint64_t` array and passes them via the `dest_addr` parameter of `sendto`. [guest-utils/native/portal_call.h:37-46]()
- **Host Handling**: The `PortalCall` plugin intercepts this syscall, reads the arguments from guest memory, and dispatches to the registered Python handler. [pyplugins/apis/portalcall.py:51-68]()

Sources: [guest-utils/native/send_portalcall.c:19-43](), [guest-utils/native/portal_call.h:1-46](), [pyplugins/apis/portalcall.py:38-54]()

### hyp_file_op

Used for high-speed file transfer between the guest and host. It bypasses standard networking or disk emulation by using hypercalls directly.

- **Usage**: `hyp_file_op get <remote_path> <local_path>` or `hyp_file_op put <local_path> <remote_path>`. [src/resources/preinit.sh:3]()
- **Mechanism**: Invokes the `IGLOO_HYPER_FILE_OP` hypercall.

Sources: [guest-utils/native/hyp_file_op.c:1-50](), [src/resources/preinit.sh:3]()

## Modular Initialization (`source.d`)

The initialization process is broken into small, functional scripts located in `/igloo/source.d/`. This allows for flexible configuration.

| Script | Purpose |
|--------|---------|
| `10_setup_mounts.sh` | Mounts `/proc`, `/sys`, and `/dev` (via `devtmpfs`). [tests/unit_tests/test_target/scripts/init.sh:4-9]() |
| `20_populate_nvram.sh` | Copies staged NVRAM files into a `tmpfs` for the `libnvram` shim. [tests/unit_tests/test_target/scripts/init.sh:38-39]() |
| `30_seed_random.sh` | Feeds a host-provided seed into `/dev/random` and `/dev/urandom`. [tests/unit_tests/test_target/scripts/init.sh:41-44]() |
| `40_mount_shared_dir.sh` | Mounts the VirtIO 9p shared directory at `/igloo/shared`. [src/resources/source.d/40_mount_shared_dir.sh:1-5]() |
| `60_launch_vpn.sh` | Starts the `vpn` guest utility for network bridging. [tests/unit_tests/test_target/scripts/init.sh:77-81]() |

Sources: [src/resources/init.sh:4-6](), [src/resources/source.d/40_mount_shared_dir.sh:1-20](), [tests/unit_tests/test_target/scripts/init.sh:1-152]()

---

# Page: Communication Channels

# Communication Channels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyplugins/analysis/netbinds.py](pyplugins/analysis/netbinds.py)
- [pyplugins/hyper/__init__.py](pyplugins/hyper/__init__.py)
- [pyplugins/hyper/bash_command.py](pyplugins/hyper/bash_command.py)
- [pyplugins/hyper/canary.py](pyplugins/hyper/canary.py)
- [pyplugins/hyper/consts.py](pyplugins/hyper/consts.py)
- [pyplugins/hyper/portal.py](pyplugins/hyper/portal.py)
- [pyplugins/hyper/shell.py](pyplugins/hyper/shell.py)
- [pyplugins/hyper/uboot.py](pyplugins/hyper/uboot.py)
- [pyplugins/interventions/__init__.py](pyplugins/interventions/__init__.py)
- [pyplugins/interventions/hyperfile.py](pyplugins/interventions/hyperfile.py)
- [pyplugins/interventions/kernelversion.py](pyplugins/interventions/kernelversion.py)
- [pyplugins/interventions/nvram2.py](pyplugins/interventions/nvram2.py)
- [src/penguin/abi_info.py](src/penguin/abi_info.py)
- [tests/unit_tests/test_target/patches/tests/uboot_env_cmp.yaml](tests/unit_tests/test_target/patches/tests/uboot_env_cmp.yaml)

</details>



This page documents the low-level communication mechanisms between the Python host, QEMU/PANDA hypervisor, and the guest kernel/userspace. These channels form the foundation for all plugin functionality in Penguin, enabling event notification, data transfer, and remote control.

## Overview of Communication Mechanisms

Penguin provides two primary low-level communication channels between the host and guest:

| Mechanism | Direction | Trigger | Use Case | Defined In |
|-----------|-----------|---------|----------|------------|
| **Hypercalls** | Guest → Host | Guest executes hypercall instruction | Event notification, status updates, script coverage | [pyplugins/hyper/consts.py:51-64]() |
| **Portal Commands** | Host ↔ Guest | Host yields `PortalCmd`, guest responds | Memory access, FFI calls, data transfer | [pyplugins/hyper/portal.py:55-127]() |

Both mechanisms often interact with the memory-mapped region established by the `igloo` kernel module to pass structured data and state.

Sources: [pyplugins/hyper/portal.py:1-36](), [pyplugins/hyper/consts.py:1-65]()

## Communication Architecture

The following diagram illustrates the relationship between host-side Python plugins and guest-side utilities/kernel modules.

```mermaid
graph TB
    subgraph "Python Host (pyplugins/)"
        Portal["Portal Plugin<br/>hyper/portal.py"]
        KFFI["KFFI Plugin<br/>apis/kffi.py"]
        Mem["Mem Plugin<br/>apis/mem.py"]
        Syscalls["Syscalls Plugin<br/>apis/syscalls.py"]
        ShellCov["BBCov Plugin<br/>hyper/shell.py"]
    end
    
    subgraph "QEMU/PANDA Layer"
        HypercallHandler["Hypercall Callbacks<br/>panda.hypercall()"]
        MemRegion["Memory-Mapped Region<br/>region_header + data"]
    end
    
    subgraph "Guest Kernel Space (igloo.ko)"
        IglooModule["Igloo Kernel Module"]
        HypercallInterface["Hypercall Interface<br/>IGLOO_HYPER_* constants"]
    end
    
    subgraph "Guest User Space"
        SendHypercall["send_hypercall utility"]
        SendPortalcall["send_portalcall utility"]
        ShellShim["Shell/Bash Shims"]
    end
    
    Portal -->|"Register handlers"| HypercallHandler
    Portal -->|"Read/Write"| MemRegion
    
    KFFI -->|"yield PortalCmd"| Portal
    Mem -->|"yield PortalCmd"| Portal
    
    ShellCov -->|"Subscribe 'igloo_shell'"| HypercallHandler
    
    HypercallHandler -->|"Callback dispatch"| Portal
    HypercallHandler -->|"Callback dispatch"| ShellCov
    
    IglooModule -->|"Execute"| HypercallInterface
    HypercallInterface -->|"Trap to QEMU"| HypercallHandler
    
    SendHypercall -->|"ioctl()"| IglooModule
    SendPortalcall -->|"ioctl()"| IglooModule
    ShellShim -->|"Hypercall"| HypercallInterface
```

**Code Entity Mapping:**
- **Portal**: `Portal` class in [pyplugins/hyper/portal.py:129-143]()
- **Hypercall Constants**: `igloo_hypercall_constants` in [pyplugins/hyper/consts.py:54-54]()
- **Shell Coverage**: `BBCov` class in [pyplugins/hyper/shell.py:49-57]()

Sources: [pyplugins/hyper/portal.py:177-188](), [pyplugins/hyper/shell.py:95-96](), [pyplugins/hyper/consts.py:51-64]()

## Hypercalls (IGLOO_HYPER_*)

Hypercalls are synchronous traps from the guest to the host. They are used for lightweight notifications or when the guest needs to request an action from the hypervisor.

### Core Hypercall Constants
The `hyper.consts` module loads these from the kernel FFI and exposes them via `ConstDictWrapper`.

| Constant | Value (Example) | Purpose |
|----------|-----------------|---------|
| `IGLOO_HYPER_REGISTER_MEM_REGION` | 0x100 | Guest informs host of DMA buffer address. |
| `IGLOO_HYPER_ENABLE_PORTAL_INTERRUPT` | 0x101 | Guest registers an interrupt vector for host-to-guest signals. |
| `IGLOO_HYPER_PORTAL_INTERRUPT` | 0x102 | Guest acknowledges or triggers portal processing. |
| `IGLOO_HYPERFS_MAGIC` | 0x1337 | Magic used by `HyperFile` plugin for file operations. |

Sources: [pyplugins/hyper/consts.py:51-65](), [pyplugins/hyper/portal.py:181-188](), [pyplugins/interventions/hyperfile.py:181-182]()

### High-Level Hypercall Subscriptions
Many plugins use a higher-level subscription model provided by `plugins.SendHypercall.subscribe(name)`. This allows passing strings and integers directly from the guest.

- **Bash/Shell Coverage**: The `BBCov` and `BashCommand` plugins listen for `igloo_shell` and `bash_command` events to track script execution line-by-line. [pyplugins/hyper/shell.py:95-97](), [pyplugins/hyper/bash_command.py:73-74]()
- **U-Boot Environment**: The `UBoot` plugin simulates U-Boot variables by handling `fw_setenv` and `fw_getenv` calls. [pyplugins/hyper/uboot.py:73-94]()
- **System Identity**: The `KernelVersion` plugin intercepts `igloo_uname` to provide custom kernel strings to the guest. [pyplugins/interventions/kernelversion.py:69-70]()

## Portal Commands (HYPER_OP_*)

The Portal mechanism is a more complex, bidirectional channel. It uses a shared memory region (DMA buffer) and a command-response protocol.

### Portal Command Structure
The `PortalCmd` class encapsulates the fields used in this protocol.

```python
class PortalCmd:
    def __init__(self, op, addr=0, size=0, pid=None, data=None):
        self.op = op      # Operation code (HYPER_OP_*)
        self.addr = addr  # Target address in guest memory
        self.size = size  # Size of data to read/write
        self.pid = pid    # Process context (PID)
        self.data = data  # Optional payload
```
Sources: [pyplugins/hyper/portal.py:55-79]()

### Common Portal Operations
Portal operations are defined in `hyper.consts.HYPER_OP`.

| Operation | Code | Role |
|-----------|------|------|
| `HYPER_OP_READ` | 1 | Read memory from the guest at `addr`. |
| `HYPER_OP_WRITE` | 2 | Write `data` to guest memory at `addr`. |
| `HYPER_OP_FFI_EXEC` | 3 | Execute a guest function (trampoline) for KFFI. |
| `HYPER_OP_NONE` | 0 | No-operation / Heartbeat. |

Sources: [pyplugins/hyper/consts.py:52-52](), [pyplugins/hyper/portal.py:115-126]()

### Request-Response Flow

The Portal uses a "Host-Driven" flow where the host places a command in the memory region and then interrupts the guest to process it.

```mermaid
sequenceDiagram
    participant Host as "Python Plugin"
    participant Portal as "Portal Plugin"
    participant Guest as "Guest (igloo.ko)"

    Host->>Portal: yield PortalCmd(OP_READ, addr=0x4000)
    Portal->>Portal: Write PortalCmd to region_header
    Portal->>Guest: Trigger Portal Interrupt
    Note over Guest: igloo.ko interrupt handler runs
    Guest->>Guest: Read command from region_header
    Guest->>Guest: Perform operation (e.g., copy mem)
    Guest->>Portal: Execute IGLOO_HYPER_PORTAL_INTERRUPT
    Portal->>Host: Resume plugin coroutine with data
```

Sources: [pyplugins/hyper/portal.py:129-143](), [pyplugins/hyper/portal.py:181-188]()

## Virtual File Operations (HyperFile)

The `HyperFile` plugin implements a specialized channel for virtual devices (e.g., `/dev/nvram`). It maps guest file operations to host Python functions.

### Operation Mapping
The plugin maps `hyperfs_file_ops` (fops) to Python methods:

| Guest Op | HyperFile Constant | Host Handler |
|----------|-------------------|--------------|
| `read()` | `fops.HYP_READ` | `read_unhandled` (default) |
| `write()` | `fops.HYP_WRITE` | `write_discard` or `write_unhandled` |
| `ioctl()` | `fops.HYP_IOCTL` | `ioctl` |
| `getattr()` | `fops.HYP_GETATTR` | `getattr` |

Sources: [pyplugins/interventions/hyperfile.py:83-115](), [pyplugins/interventions/hyperfile.py:169-175]()

### HyperFile Dispatch
When the guest performs an operation on a registered "hyperfile", it triggers a hypercall with magic `IGLOO_HYPERFS_MAGIC`. The host then dispatches to `handle_file_op`.

Sources: [pyplugins/interventions/hyperfile.py:181-188]()

## Network Event Channels

The `NetBinds` plugin monitors network activity by subscribing to low-level guest events. It serves as a bridge between guest kernel networking and host analysis plugins (like VPN or Nmap).

### Observed Events
- `igloo_ipv4_bind` / `igloo_ipv6_bind`: Triggered when a socket is bound to a port.
- `igloo_ipv4_setup` / `igloo_ipv6_setup`: Triggered during socket initialization.
- `igloo_ipv4_release` / `igloo_ipv6_release`: Triggered when a socket is closed.

Sources: [pyplugins/analysis/netbinds.py:72-77]()

### Cross-Plugin Notification
When a bind is detected, `NetBinds` publishes an `on_bind` event. Other plugins (e.g., `FetchWeb`) subscribe to this to perform actions like automated HTTP requests as soon as a service starts.

Sources: [pyplugins/analysis/netbinds.py:64-64](), [pyplugins/analysis/netbinds.py:168-175]()

## Implementation Summary

### Key Classes
- **`Portal`**: Manages the memory-mapped command interface and interrupts. [pyplugins/hyper/portal.py:129]()
- **`PortalCmd`**: Data container for portal requests. [pyplugins/hyper/portal.py:55]()
- **`HyperFile`**: Implements hypercall-backed virtual files. [pyplugins/interventions/hyperfile.py:118]()
- **`BBCov`**: Captures shell execution events. [pyplugins/hyper/shell.py:49]()

### Key Constants
- **`HYPER_OP`**: Portal operation codes. [pyplugins/hyper/consts.py:52]()
- **`igloo_hypercall_constants`**: Base hypercall numbers. [pyplugins/hyper/consts.py:54]()
- **`hyperfs_ops`**: High-level file operation types. [pyplugins/hyper/consts.py:56]()

Sources: [pyplugins/hyper/portal.py:55-143](), [pyplugins/hyper/consts.py:51-64](), [pyplugins/interventions/hyperfile.py:118-132]()

---

# Page: Plugin Ecosystem

# Plugin Ecosystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyplugins/apis/events.py](pyplugins/apis/events.py)
- [pyplugins/apis/execs.py](pyplugins/apis/execs.py)
- [pyplugins/apis/fs.py](pyplugins/apis/fs.py)
- [pyplugins/apis/kffi.py](pyplugins/apis/kffi.py)
- [pyplugins/apis/mem.py](pyplugins/apis/mem.py)
- [pyplugins/apis/osi.py](pyplugins/apis/osi.py)
- [pyplugins/apis/send_hypercall.py](pyplugins/apis/send_hypercall.py)
- [pyplugins/apis/signals.py](pyplugins/apis/signals.py)
- [pyplugins/apis/syscalls.py](pyplugins/apis/syscalls.py)
- [pyplugins/apis/uprobes.py](pyplugins/apis/uprobes.py)
- [pyplugins/hyper/__init__.py](pyplugins/hyper/__init__.py)
- [pyplugins/hyper/consts.py](pyplugins/hyper/consts.py)
- [pyplugins/hyper/portal.py](pyplugins/hyper/portal.py)
- [pyplugins/interventions/__init__.py](pyplugins/interventions/__init__.py)
- [src/penguin/graphs.py](src/penguin/graphs.py)

</details>



This page provides a comprehensive overview of Penguin's plugin architecture and the complete catalog of plugins that enable firmware analysis and interaction. The plugin ecosystem is organized into functional categories that work together to provide comprehensive firmware rehosting capabilities.

For detailed information about specific plugin implementations, see:
- [Core Infrastructure Plugins](#5.1) — Portal, KFFI, Syscalls, and Mem plugins.
- [Device and Filesystem Emulation](#5.2) — Pseudofiles, mount, and kernel module loading.
- [Analysis and Monitoring Plugins](#5.3) — Health, IndivDebug, Interfaces, and the logging subsystem.
- [Intervention and Control Plugins](#5.4) — Shell, Lifeguard, Env, RemoteCtrl, and HookLogger.
- [Network and External Interaction Plugins](#5.5) — VPN, FetchWeb, nmap, and netbinds.
- [API Wrappers and Utilities](#5.6) — PtRegsWrapper, OSI wrappers, and constant loaders.

For configuration and orchestration details, see [Core Architecture](3) and [Guest-Host Communication](4).

## Plugin Architecture Overview

Penguin's plugin system is built around the `Plugin` base class and the `Portal` communication layer. All plugins inherit from `Plugin` and access each other through the `plugins` registry.

### Plugin Architecture and Dependency Flow

```mermaid
graph TB
    subgraph "Plugin Base Infrastructure"
        [PluginBase] --> [PluginsRegistry]
    end
    
    subgraph "Core Communication Layer"
        [Portal] --> [PortalCmd]
        [Portal] --> [MemRegions]
        [Portal] --> [Interrupts]
    end
    
    subgraph "Kernel Interface Layer"
        [KFFI] --> [Portal]
        [Mem] --> [Portal]
        [Syscalls] --> [Portal]
        [Syscalls] --> [KFFI]
    end
    
    subgraph "Analysis & Control Layer"
        [HighLevelAnalysis] --> [Syscalls]
        [HighLevelAnalysis] --> [Portal]
        [HighLevelAnalysis] --> [KFFI]
        [EmulationPlugins] --> [Syscalls]
        [EmulationPlugins] --> [Portal]
    end
```
**Sources:** [pyplugins/hyper/portal.py:129-187](), [pyplugins/apis/kffi.py:58-105](), [pyplugins/apis/syscalls.py:25-55](), [pyplugins/apis/mem.py:45-94]()

### Portal Communication Mechanism

The `Portal` plugin manages all guest-host communication through memory-mapped regions and hypercalls. Plugins use the `Portal.wrap()` decorator to create generator-based coroutines that communicate via `PortalCmd` objects.

```mermaid
sequenceDiagram
    participant P as "Plugin Generator"
    participant W as "Portal.wrap()"
    participant M as "Memory Region"
    participant G as "Guest Kernel (igloo.ko)"
    
    P->>W: yield PortalCmd(op, addr, size, data)
    W->>M: Write region_header + data
    Note over M: op, pid, addr, size
    M->>G: Hypercall triggers handler
    G->>M: Write HYPER_RESP_*
    M->>W: Read response data
    W->>P: iterator.send(data)
```
**Sources:** [pyplugins/hyper/portal.py:55-127](), [pyplugins/hyper/portal.py:145-187](), [pyplugins/hyper/portal.py:380-461]()

## Plugin Categories and Dependencies

The Penguin plugin ecosystem consists of approximately 30+ plugins organized into functional categories.

### Complete Plugin Dependency Graph

```mermaid
graph TB
    subgraph "Layer 1: Core Infrastructure"
        [Portal]
        [KFFI]
        [Mem]
        [Syscalls]
    end
    
    subgraph "Layer 2: Extended APIs"
        [OSI] --> [Portal]
        [Execs] --> [Syscalls]
        [Uprobes] --> [KFFI]
        [Signals] --> [Portal]
        [Events] --> [Mem]
    end
    
    subgraph "Layer 3: Device Emulation"
        [Pseudofiles] --> [Syscalls]
        [Nvram] --> [Portal]
    end
    
    subgraph "Layer 4: Analysis & Control"
        [Health] --> [Portal]
        [Shell] --> [Portal]
        [Lifeguard] --> [Signals]
        [SendHypercall] --> [Events]
    end
```
**Sources:** [pyplugins/apis/osi.py:44-55](), [pyplugins/apis/execs.py:41-74](), [pyplugins/apis/uprobes.py:22-54](), [pyplugins/apis/signals.py:81-88](), [pyplugins/apis/events.py:53-109](), [pyplugins/apis/send_hypercall.py:49-75]()

## Core Plugin API Surface

| Plugin | Primary Methods | Purpose |
|--------|----------------|---------|
| **Portal** | `wrap()`, `register_interrupt_handler()`, `queue_interrupt()` | Guest-host communication hub [pyplugins/hyper/portal.py:129-143]() |
| **KFFI** | `call_function()`, `cdef()`, `read_type()`, `new()` | Kernel FFI and type marshalling [pyplugins/apis/kffi.py:58-70]() |
| **Mem** | `read_bytes()`, `write_bytes()`, `read_ptr()`, `read_str()` | Optimized guest memory access [pyplugins/apis/mem.py:45-57]() |
| **Syscalls** | `register_hook()`, `unregister_hook()`, `ValueFilter` | Syscall interception and filtering [pyplugins/apis/syscalls.py:25-61]() |
| **OSI** | `get_proc_name()`, `get_args()`, `get_fds()`, `get_mappings()` | OS-level state introspection [pyplugins/apis/osi.py:55-65]() |
| **Execs** | Subscribes to `exec_event` | Process execution tracking [pyplugins/apis/execs.py:51-66]() |
| **Uprobes** | `register_uprobe()`, `_uprobe_interrupt_handler()` | User-space instrumentation [pyplugins/apis/uprobes.py:22-29]() |

## Plugin Initialization and Lifecycle

Plugins are instantiated during the PANDA initialization phase. Each plugin's `__init__()` method performs registration of hypercalls and internal state setup.

1.  **Instantiation**: The plugin manager creates the instance.
2.  **Argument Retrieval**: Plugins use `self.get_arg("conf")` to access the Pydantic configuration [pyplugins/apis/kffi.py:72-75]().
3.  **Hypercall Registration**: Plugins register magic numbers for guest interaction via `self.panda.hypercall()` [pyplugins/apis/events.py:123-124]().
4.  **Interrupt Setup**: Plugins register handlers with `plugins.portal.register_interrupt_handler()` for asynchronous processing [pyplugins/apis/uprobes.py:48-49]().

## Common Plugin Patterns

### Generator-Based Portal Communication
Most operations that require guest interaction are implemented as generators. This allows the `Portal` plugin to manage the state machine of sending a command and waiting for a response without blocking the host thread.
**Sources:** [pyplugins/apis/mem.py:114-154](), [pyplugins/apis/osi.py:98-119]()

### Event-Driven Architecture
Penguin uses a pub/sub system for inter-plugin communication. For example, the `Events` plugin parses raw hypercalls and publishes them as named events (e.g., `igloo_open`), which other plugins like `SendHypercall` subscribe to.
**Sources:** [pyplugins/apis/events.py:57-81](), [pyplugins/apis/send_hypercall.py:74-75]()

### ISF-Based Kernel Introspection
The `KFFI` plugin leverages ISF (Intermediate Symbol Format) files to understand kernel structures and function signatures. This allows plugins to read complex C-structs like `pt_regs` or `osi_proc` directly from memory as Python objects.
**Sources:** [pyplugins/apis/kffi.py:80-88](), [pyplugins/apis/osi.py:179-184]()

---
**Child Pages:**
- [Core Infrastructure Plugins](#5.1)
- [Device and Filesystem Emulation](#5.2)
- [Analysis and Monitoring Plugins](#5.3)
- [Intervention and Control Plugins](#5.4)
- [Network and External Interaction Plugins](#5.5)
- [API Wrappers and Utilities](#5.6)

---

# Page: Core Infrastructure Plugins

# Core Infrastructure Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyplugins/apis/events.py](pyplugins/apis/events.py)
- [pyplugins/apis/execs.py](pyplugins/apis/execs.py)
- [pyplugins/apis/fs.py](pyplugins/apis/fs.py)
- [pyplugins/apis/kffi.py](pyplugins/apis/kffi.py)
- [pyplugins/apis/mem.py](pyplugins/apis/mem.py)
- [pyplugins/apis/osi.py](pyplugins/apis/osi.py)
- [pyplugins/apis/send_hypercall.py](pyplugins/apis/send_hypercall.py)
- [pyplugins/apis/signals.py](pyplugins/apis/signals.py)
- [pyplugins/apis/static_fs.py](pyplugins/apis/static_fs.py)
- [pyplugins/apis/symbols.py](pyplugins/apis/symbols.py)
- [pyplugins/apis/syscalls.py](pyplugins/apis/syscalls.py)
- [pyplugins/apis/unwind.py](pyplugins/apis/unwind.py)
- [pyplugins/apis/uprobes.py](pyplugins/apis/uprobes.py)
- [pyplugins/hyper/__init__.py](pyplugins/hyper/__init__.py)
- [pyplugins/hyper/consts.py](pyplugins/hyper/consts.py)
- [pyplugins/hyper/portal.py](pyplugins/hyper/portal.py)
- [pyplugins/interventions/__init__.py](pyplugins/interventions/__init__.py)
- [pyplugins/wrappers/__init__.py](pyplugins/wrappers/__init__.py)
- [pyplugins/wrappers/generic.py](pyplugins/wrappers/generic.py)
- [pyplugins/wrappers/ptregs_wrap.py](pyplugins/wrappers/ptregs_wrap.py)

</details>



This page documents the four foundational plugins that enable all guest-host interaction in the Penguin framework: **Portal** (memory-mapped communication), **KFFI** (kernel FFI with ISF types), **Syscalls** (system call interception), and **Mem** (optimized memory access). These plugins form the primitive communication and introspection layer upon which all other plugins are built.

The Portal plugin provides the underlying coroutine-based communication mechanism. KFFI enables direct kernel function invocation and type-aware memory access. Syscalls provides flexible system call interception with filtering. Mem provides optimized guest memory access with automatic chunking and backend selection.

## Portal Plugin - Memory-Mapped Communication Foundation

The `Portal` plugin (defined in [pyplugins/hyper/portal.py:129-135]()) provides the fundamental communication mechanism between guest and host, using memory-mapped regions and interrupt-driven command processing. All guest-host interaction flows through Portal's coroutine-based API.

### Portal Architecture and Command Flow

The Portal plugin manages bidirectional communication through memory regions and hypercalls:

```mermaid
graph TB
    subgraph "Guest Kernel"
        IglooKO["igloo.ko module"]
        Hypercall["IGLOO_HYPER_PORTAL_INTERRUPT"]
        MemRegions["Memory Regions"]
    end
    
    subgraph "Portal Plugin (Host)"
        Portal["Portal class"]
        Wrap["Portal.wrap()"]
        RegMemregion["_register_cpu_memregion()"]
        WritePortalcmd["_write_portalcmd()"]
        HandleInput["_handle_input_state()"]
    end
    
    subgraph "Command Processing"
        PortalCmd["PortalCmd class"]
        OpCodes["HYPER_OP_READ, WRITE, FFI_EXEC, etc"]
        Response["HYPER_RESP_READ_OK, etc"]
    end
    
    subgraph "Plugin Consumers"
        KFFI["KFFI Plugin"]
        Mem["Mem Plugin"]
        Syscalls["Syscalls Plugin"]
    end
    
    IglooKO --> Hypercall
    IglooKO <--> MemRegions
    
    Hypercall --> Portal
    RegMemregion --> MemRegions
    
    Portal --> Wrap
    Wrap --> WritePortalcmd
    Wrap --> HandleInput
    
    WritePortalcmd --> PortalCmd
    PortalCmd --> OpCodes
    HandleInput --> Response
    
    KFFI --> Wrap
    Mem --> Wrap
    Syscalls --> Wrap
```

**Sources:** [pyplugins/hyper/portal.py:129-188](), [pyplugins/hyper/portal.py:55-127]()

### PortalCmd Structure and Operations

The `PortalCmd` class encapsulates commands sent through the portal mechanism:

| Field | Type | Purpose |
|-------|------|---------|
| `op` | `int` | Operation code from `HYPER_OP` enum [pyplugins/hyper/portal.py:63-63]() |
| `addr` | `int` | Memory address for operation [pyplugins/hyper/portal.py:64-64]() |
| `size` | `int` | Data size for operation [pyplugins/hyper/portal.py:65-65]() |
| `pid` | `int` | Process ID (or `CURRENT_PID_NUM` = 0xffffffff) [pyplugins/hyper/portal.py:66-66]() |
| `data` | `bytes` | Optional payload data [pyplugins/hyper/portal.py:67-67]() |

**Common Operation Codes:**

Exposed via `HYPER_OP` constants [pyplugins/hyper/consts.py:51-64]():

| Operation | Constant | Purpose |
|-----------|----------|---------|
| Read memory | `HYPER_OP_READ` | Read bytes from guest |
| Write memory | `HYPER_OP_WRITE` | Write bytes to guest |
| FFI execution | `HYPER_OP_FFI_EXEC` | Call kernel function |
| Kallsyms lookup | `HYPER_OP_KALLSYMS_LOOKUP` | Resolve symbol address |
| Trampoline generation | `HYPER_OP_TRAMP_GENERATE` | Create callback trampoline |
| Register syscall hook | `HYPER_OP_REGISTER_SYSCALL_HOOK` | Setup syscall interception |

**Sources:** [pyplugins/hyper/portal.py:55-127](), [pyplugins/hyper/consts.py:51-65]()

### Coroutine Wrapping with Portal.wrap()

The `Portal.wrap()` method transforms generator functions into stateful portal command handlers:

```mermaid
graph LR
    subgraph "Function Call"
        PluginFunc["Plugin function with 'yield PortalCmd'"]
        WrapDecorator["@portal.wrap()"]
        Iterator["Generator iterator"]
    end
    
    subgraph "Portal.wrap() State Machine"
        CreateIter["Create/Resume iterator"]
        SendCmd["Send PortalCmd to guest"]
        ReadResp["Read response from memory region"]
        SendResult["Send result to iterator"]
        CheckDone["Check StopIteration"]
    end
    
    subgraph "Memory Region State"
        RegionHeader["region_header (op, pid, addr, size)"]
        RegionData["Data buffer"]
        WriteState["_write_memregion_state()"]
        ReadState["_read_memregion_state_and_data()"]
    end
    
    PluginFunc --> WrapDecorator
    WrapDecorator --> Iterator
    
    Iterator --> CreateIter
    CreateIter --> SendCmd
    SendCmd --> WriteState
    WriteState --> RegionHeader
    WriteState --> RegionData
    
    ReadResp --> ReadState
    ReadState --> RegionHeader
    ReadState --> RegionData
    ReadResp --> SendResult
    
    SendResult --> CreateIter
    CreateIter --> CheckDone
```

The wrapper maintains per-memory-region iterator state in `iterators` dict and processes commands until `StopIteration` [pyplugins/hyper/portal.py:474-556]().

**Sources:** [pyplugins/hyper/portal.py:474-556](), [pyplugins/hyper/portal.py:316-379](), [pyplugins/hyper/portal.py:381-422]()

### Interrupt Handler Registration

Portal provides a generic interrupt mechanism for plugins to register asynchronous event handlers:

```mermaid
graph TB
    subgraph "Plugin Registration"
        Plugin["Plugin (e.g., Syscalls)"]
        RegHandler["portal.register_interrupt_handler(name, handler_fn)"]
        QueueInt["portal.queue_interrupt(name)"]
    end
    
    subgraph "Portal Internal State"
        InterruptHandlers["_interrupt_handlers dict"]
        PendingInterrupts["_pending_interrupts set"]
        PortalInterrupt["portal_interrupt address"]
    end
    
    subgraph "Interrupt Processing"
        PortalSetInt["_portal_set_interrupt()"]
        HypercallTrigger["IGLOO_HYPER_PORTAL_INTERRUPT hypercall"]
        PortalIntHandler["_portal_interrupt()"]
        CallHandlers["Iterate and call handlers"]
    end
    
    Plugin --> RegHandler
    Plugin --> QueueInt
    
    RegHandler --> InterruptHandlers
    QueueInt --> PendingInterrupts
    QueueInt --> PortalSetInt
    
    PortalSetInt --> PortalInterrupt
    PortalInterrupt --> HypercallTrigger
    HypercallTrigger --> PortalIntHandler
    
    PortalIntHandler --> PendingInterrupts
    PortalIntHandler --> CallHandlers
    CallHandlers --> InterruptHandlers
```

Plugins register generator-based handlers that are invoked when `queue_interrupt()` is called [pyplugins/hyper/portal.py:224-266]().

**Sources:** [pyplugins/hyper/portal.py:224-266](), [pyplugins/hyper/portal.py:189-223](), [pyplugins/hyper/portal.py:276-309]()

## KFFI Plugin - Kernel Foreign Function Interface

The `KFFI` plugin (defined in [pyplugins/apis/kffi.py:58-69]()) enables type-safe interaction with kernel memory and functions using ISF (Intermediate Symbol Format) type definitions. It provides direct kernel function invocation and type-aware memory reading.

### ISF Type System and DFFI

KFFI loads kernel type information from compressed ISF JSON files and uses `DFFI` for management [pyplugins/apis/kffi.py:71-91]():

```mermaid
graph LR
    subgraph "Type Sources"
        KernelISF["cosi.{arch}.json.xz"]
        IglooISF["igloo.ko.{arch}.json.xz"]
    end
    
    subgraph "KFFI Type Management"
        DFFI["DFFI Instance"]
        GetType["_get_type() via DFFI"]
    end
    
    subgraph "Type Operations"
        New["new(type_name)"]
        FromBuffer["from_buffer(type_, buf)"]
        ReadType["read_type_panda(cpu, addr, type_)"]
        Sizeof["sizeof(struct_name)"]
        Cdef["cdef(source_c_code)"]
    end
    
    KernelISF --> DFFI
    IglooISF --> DFFI
    
    DFFI --> GetType
    
    GetType --> New
    GetType --> FromBuffer
    GetType --> ReadType
    GetType --> Sizeof
    GetType --> Cdef
```

**Type System Methods:**

| Method | Purpose | Source |
|--------|---------|--------|
| `new(type_)` | Allocate zeroed type instance | [pyplugins/apis/kffi.py:174-188]() |
| `from_buffer(type_, buf)` | Parse type from bytes | [pyplugins/apis/kffi.py:190-205]() |
| `read_type_panda(cpu, addr, type_)` | Read type from guest memory using PANDA | [pyplugins/apis/kffi.py:249-262]() |
| `sizeof(struct_name)` | Get structure size | [pyplugins/apis/kffi.py:214-228]() |
| `cdef(source)` | Compile C definitions on the fly | [pyplugins/apis/kffi.py:107-172]() |

**Sources:** [pyplugins/apis/kffi.py:48-262]()

### Trampoline and Callback System

KFFI provides a trampoline mechanism for receiving callbacks from kernel code, integrating with the Portal interrupt system [pyplugins/apis/kffi.py:93-106]().

**Sources:** [pyplugins/apis/kffi.py:93-106]()

## Syscalls Plugin - System Call Interception

The `Syscalls` plugin (defined in [pyplugins/apis/syscalls.py:314-332]()) provides comprehensive system call monitoring with flexible filtering on syscall name, arguments, return values, process name, and PID.

### Syscall Hook Registration and Filtering

Hooks are registered via the `syscall` decorator [pyplugins/apis/syscalls.py:863-875]():

```mermaid
graph TB
    subgraph "Decorator Interface"
        SyscallDec["@syscalls.syscall(...)"]
        HookConfig["Hook configuration dict"]
        PendingHooks["_pending_hooks list"]
    end
    
    subgraph "Hook Configuration"
        NameFilter["name: 'sys_open'"]
        OnEnter["on_enter: bool"]
        OnReturn["on_return: bool"]
        CommFilter["comm_filter: 'busybox'"]
        ArgFilters["arg_filters: [ValueFilter(...), ...]"]
        RetvalFilter["retval_filter: ValueFilter(...)"]
    end
    
    subgraph "Registration Flow"
        IntHandler["_syscall_interrupt_handler()"]
        RegisterHook["_register_syscall_hook()"]
        SendPortal["yield PortalCmd('register_syscall_hook', ...)"]
    end
    
    SyscallDec --> HookConfig
    HookConfig --> PendingHooks
    PendingHooks --> IntHandler
    IntHandler --> RegisterHook
    RegisterHook --> SendPortal
```

**Sources:** [pyplugins/apis/syscalls.py:863-927](), [pyplugins/apis/syscalls.py:748-861]()

### ValueFilter System

The `ValueFilter` class provides rich filtering capabilities for arguments and return values [pyplugins/apis/syscalls.py:62-82]():

| Filter Type | Factory Method | Source |
|-------------|----------------|--------|
| Exact match | `ValueFilter.exact(value)` | [pyplugins/apis/syscalls.py:121-135]() |
| Range | `ValueFilter.range(min, max)` | [pyplugins/apis/syscalls.py:223-240]() |
| Success | `ValueFilter.success()` | [pyplugins/apis/syscalls.py:242-249]() |
| Bitmask set | `ValueFilter.bitmask_set(mask)` | [pyplugins/apis/syscalls.py:251-267]() |

**Sources:** [pyplugins/apis/syscalls.py:62-267]()

## Mem Plugin - Optimized Memory Access

The `Mem` plugin (defined in [pyplugins/apis/mem.py:45-57]()) provides efficient guest memory access with automatic chunking and backend selection (PANDA vs Portal).

### Memory Access Architecture

```mermaid
graph TB
    subgraph "Public Interface"
        ReadBytes["read_bytes(addr, size)"]
        WriteBytes["write_bytes(addr, data)"]
        ReadPtr["read_ptr(addr)"]
    end
    
    subgraph "Backend Selection"
        TryPanda["try_panda flag"]
        PandaRead["read_bytes_panda()"]
        PortalRead["yield PortalCmd(HYPER_OP_READ)"]
    end
    
    subgraph "PANDA Optimization"
        VirtualMemRead["panda_virtual_memory_read_external"]
        VirtualMemWrite["panda_virtual_memory_write_external"]
    end
    
    ReadBytes --> TryPanda
    TryPanda -->|Success| PandaRead
    TryPanda -->|Fail| PortalRead
    
    PandaRead --> VirtualMemRead
```

**Sources:** [pyplugins/apis/mem.py:45-112](), [pyplugins/apis/mem.py:114-183](), [pyplugins/apis/mem.py:198-259]()

### Architecture and Endianness Handling

The Mem plugin configures itself based on PANDA architecture information:

| Configuration | Source |
|---------------|--------|
| `endian_format` | Derived from `panda.endianness` [pyplugins/apis/mem.py:65-70]() |
| `ptr_size` | Derived from `panda.bits` [pyplugins/apis/mem.py:85-85]() |
| `addr_mask` | Derived from `panda.bits` [pyplugins/apis/mem.py:81-81]() |

**Sources:** [pyplugins/apis/mem.py:59-93]()

## PtRegs Integration

Handlers receive a `PtRegsWrapper` object for architecture-agnostic register access [pyplugins/wrappers/ptregs_wrap.py:102-109]():

```mermaid
graph LR
    subgraph "PtRegsWrapper"
        Wrapper["PtRegsWrapper base"]
        GetReg["get_register(name)"]
        SetReg["set_register(name, val)"]
        GetSyscallArg["get_syscall_arg(num)"]
    end
    
    subgraph "Architecture Wrappers"
        X86_64["X86_64PtRegsWrapper"]
        ARM["ArmPtRegsWrapper"]
        AArch64["AArch64PtRegsWrapper"]
    end
    
    Wrapper --> X86_64
    Wrapper --> ARM
    Wrapper --> AArch64
```

**Sources:** [pyplugins/wrappers/ptregs_wrap.py:102-343](), [pyplugins/wrappers/ptregs_wrap.py:56-60]()

---

# Page: Device and Filesystem Emulation

# Device and Filesystem Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyplugins/analysis/ficd.py](pyplugins/analysis/ficd.py)
- [pyplugins/analysis/health.py](pyplugins/analysis/health.py)
- [pyplugins/analysis/interfaces.py](pyplugins/analysis/interfaces.py)
- [pyplugins/interventions/lifeguard.py](pyplugins/interventions/lifeguard.py)
- [pyplugins/interventions/mount.py](pyplugins/interventions/mount.py)
- [pyplugins/interventions/pseudofiles.py](pyplugins/interventions/pseudofiles.py)
- [tests/unit_tests/test_target/patches/tests/pseudofile_devfs.yaml](tests/unit_tests/test_target/patches/tests/pseudofile_devfs.yaml)
- [tests/unit_tests/test_target/patches/tests/pseudofile_ioctl.yaml](tests/unit_tests/test_target/patches/tests/pseudofile_ioctl.yaml)
- [tests/unit_tests/test_target/patches/tests/pseudofile_missing.yaml](tests/unit_tests/test_target/patches/tests/pseudofile_missing.yaml)
- [tests/unit_tests/test_target/patches/tests/pseudofile_mmap_shared.yaml](tests/unit_tests/test_target/patches/tests/pseudofile_mmap_shared.yaml)
- [tests/unit_tests/test_target/patches/tests/pseudofile_sysfs.yaml](tests/unit_tests/test_target/patches/tests/pseudofile_sysfs.yaml)

</details>



## Purpose and Scope

This document explains the `Pseudofiles` plugin and configuration system for emulating device files and filesystem interactions during firmware rehosting. The system enables the emulation of character devices, block devices, and special files (such as MTD flash devices) that firmware expects to interact with, without requiring actual hardware. It provides multiple modeling strategies for read, write, and ioctl operations, alongside tracking for mounts and network interfaces.

For information about the broader plugin architecture, see [3.5 Plugin System](). For details on other analysis plugins, see [5.3 Analysis and Monitoring Plugins]().

Sources: [pyplugins/interventions/pseudofiles.py:1-33](), [pyplugins/interventions/mount.py:1-30]()

## Overview

Embedded firmware frequently interacts with device files in `/dev/`, `/proc/`, and `/sys/` to access hardware peripherals or kernel state. During rehosting, these devices do not exist. The `Pseudofiles` system addresses this by:

1.  **Intercepting file operations** on specified paths in the guest filesystem using the hyperfile mechanism [pyplugins/interventions/pseudofiles.py:261-275]().
2.  **Modeling device behavior** using configurable strategies for read, write, and ioctl commands [pyplugins/interventions/pseudofiles.py:11-13]().
3.  **Monitoring for missing files** and suggesting new pseudofiles when the guest attempts to access non-existent paths [pyplugins/interventions/pseudofiles.py:245-246]().
4.  **Handling mounts and interfaces** via specialized sub-plugins like `MountTracker` and `Interfaces` [pyplugins/interventions/mount.py:38-60](), [pyplugins/analysis/interfaces.py:57-71]().

Sources: [pyplugins/interventions/pseudofiles.py:239-266](), [pyplugins/interventions/mount.py:38-60]()

## Pseudofiles Plugin Implementation

The `Pseudofiles` class inherits from `Plugin` and serves as the central manager for device emulation. It registers hyperfiles for all modeled paths defined in the configuration.

### Interaction Logic

```mermaid
graph TD
    subgraph "Guest Space"
        Process["Guest Process"]
        Syscall["Syscall (read/write/ioctl)"]
    end

    subgraph "Host Space (Penguin)"
        Plugin["Pseudofiles Plugin"]
        Config["Configuration (YAML)"]
        Handlers["Model Handlers"]
    end

    Process --> Syscall
    Syscall --> Plugin
    Config --> Plugin
    Plugin --> Handlers
    Handlers --> Result["Return to Guest"]

    subgraph "Code Entities"
        Plugin -- "init" --> CreateHF["create_hyperfile()"]
        Handlers -- "read" --> R_Model["_handle_read()"]
        Handlers -- "write" --> W_Model["_handle_write()"]
        Handlers -- "ioctl" --> I_Model["_handle_ioctl()"]
    end
```

### Key Functions and Behavior
*   **Path Filtering**: The plugin uses `path_interesting()` [pyplugins/interventions/pseudofiles.py:75-105]() and `proc_interesting()` [pyplugins/interventions/pseudofiles.py:108-131]() to determine which guest access attempts should be logged as potential missing pseudofiles.
*   **Failure Logging**: Accesses to missing files are logged to `pseudofiles_failures.yaml` [pyplugins/interventions/pseudofiles.py:69](), which is used by the orchestration layer to suggest new mitigations.
*   **Ioctl Filtering**: Common TTY ioctls (0x5400-0x54FF) are ignored to reduce noise [pyplugins/interventions/pseudofiles.py:133-149]().

Sources: [pyplugins/interventions/pseudofiles.py:239-286](), [pyplugins/interventions/pseudofiles.py:75-149]()

## Modeling Strategies

The `Pseudofiles` plugin supports several models for different operations.

### Read and Write Models
| Model | Type | Description |
|-------|------|-------------|
| `zero` | Read | Returns null bytes (0x00) [pyplugins/interventions/pseudofiles.py:25](). |
| `const_buf` | Read | Returns a fixed string/buffer [tests/unit_tests/test_target/patches/tests/pseudofile_sysfs.yaml:18-19](). |
| `discard` | Write | Accepts data but ignores it [pyplugins/interventions/pseudofiles.py:27](). |
| `from_file` | Read/Write | Proxies operations to a file on the host. |

### Ioctl Models
*   **return_const**: Returns a fixed integer value (e.g., 0 for success) [pyplugins/interventions/pseudofiles.py:30-31]().
*   **symex**: Uses symbolic execution to determine a valid return value (returns magic value 999) [pyplugins/interventions/pseudofiles.py:72]().

Sources: [pyplugins/interventions/pseudofiles.py:20-33](), [tests/unit_tests/test_target/patches/tests/pseudofile_sysfs.yaml:13-22]()

## Mount and Filesystem Tracking

The `MountTracker` plugin passively monitors and optionally intervenes in filesystem mount operations.

```mermaid
graph LR
    subgraph "Guest Execution"
        MountCmd["/bin/mount exec"]
        MountSys["sys_mount()"]
    end

    subgraph "MountTracker (Plugin)"
        FindMount["find_mount()"]
        PostMount["post_mount()"]
        LogMount["log_mount()"]
    end

    MountCmd -- "exec_event" --> FindMount
    MountSys -- "on_sys_mount_return" --> PostMount
    FindMount --> LogMount
    PostMount --> LogMount
    LogMount -- "Write" --> CSV["mounts.csv"]
```

### Features
*   **Success Faking**: Can be configured via `fake_mounts` or `all_succeed` to force the mount syscall to return 0 (success) even if it failed in the guest [pyplugins/interventions/mount.py:123-135]().
*   **Unsupported FS Detection**: Records when `mount` returns `EINVAL` to identify missing kernel module support [pyplugins/interventions/mount.py:12-14]().

Sources: [pyplugins/interventions/mount.py:38-60](), [pyplugins/interventions/mount.py:83-136]()

## Network Interface Emulation

The `Interfaces` plugin tracks network interface discovery and failing configuration attempts.

*   **Interface Detection**: Hooks `exec` events for `ip` and `ifconfig` to detect which interfaces the firmware expects [pyplugins/analysis/interfaces.py:124-149]().
*   **Ioctl Monitoring**: Intercepts `sys_ioctl` returns in the range `0x8000-0x8FFF` (standard socket ioctls) [pyplugins/analysis/interfaces.py:104-111]().
*   **Missing Device Logging**: If an ioctl returns `-ENODEV` (19), the plugin logs the interface name to `iface.log` [pyplugins/analysis/interfaces.py:112-122]().

Sources: [pyplugins/analysis/interfaces.py:57-71](), [pyplugins/analysis/interfaces.py:104-122]()

## Signal Interception (Lifeguard)

The `Lifeguard` plugin prevents processes from being terminated by specific signals, which is often necessary when emulating devices that might trigger watchdog timers or error-handling signals.

*   **Blocking Logic**: Replaces `sys_kill` attempts with a `skip_syscall` action and returns 0 [pyplugins/interventions/lifeguard.py:147-151]().
*   **Logging**: Records all signal delivery attempts to `lifeguard.csv` [pyplugins/interventions/lifeguard.py:106-107]().

Sources: [pyplugins/interventions/lifeguard.py:75-85](), [pyplugins/interventions/lifeguard.py:112-151]()

## Analysis Metrics (Health and FICD)

These plugins monitor the "liveness" and progress of the emulated system.

*   **Health Plugin**: Tracks unique devices opened (`nuniquedevs`) and sockets bound (`nbound_sockets`) [pyplugins/analysis/health.py:14-24](). It logs every `/dev` access to `health_devices_accessed.txt` [pyplugins/analysis/health.py:121-124]().
*   **FICD Plugin**: Implements the "Firmware Image Completion Detection" metric. It considers the system "booted" if no new unique tasks are launched within a specified `time_frame` (default 300s) [pyplugins/analysis/ficd.py:12-28]().

Sources: [pyplugins/analysis/health.py:6-24](), [pyplugins/analysis/ficd.py:7-28]()

---

# Page: Analysis and Monitoring Plugins

# Analysis and Monitoring Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.flake8](.flake8)
- [pyplugins/analysis/env.py](pyplugins/analysis/env.py)
- [pyplugins/analysis/ficd.py](pyplugins/analysis/ficd.py)
- [pyplugins/analysis/health.py](pyplugins/analysis/health.py)
- [pyplugins/analysis/interfaces.py](pyplugins/analysis/interfaces.py)
- [pyplugins/interventions/lifeguard.py](pyplugins/interventions/lifeguard.py)
- [pyplugins/interventions/mount.py](pyplugins/interventions/mount.py)
- [pyplugins/interventions/pseudofiles.py](pyplugins/interventions/pseudofiles.py)
- [pyplugins/loggers/db.py](pyplugins/loggers/db.py)
- [pyplugins/loggers/exec_logger.py](pyplugins/loggers/exec_logger.py)
- [pyplugins/loggers/rw_logger.py](pyplugins/loggers/rw_logger.py)
- [pyplugins/loggers/syscalls_logger.py](pyplugins/loggers/syscalls_logger.py)

</details>



## Purpose and Scope

Analysis and monitoring plugins form the observational layer of the Penguin framework. Their primary purpose is to provide deep visibility into guest execution without altering its behavior (passive monitoring) or by providing minimal shims to facilitate data extraction. These plugins track process lifecycles, network interface discovery, system call activity, and environment variable usage. The data collected by these plugins is persisted to a centralized SQLite database or specialized log files, which are subsequently used by exploration algorithms to score rehosting success and identify missing dependencies.

---

## Logging Subsystem and Event Database

The logging subsystem is centered around the `DB` plugin, which provides a high-performance, buffered interface for persisting guest events.

### DB Logger Plugin
The `DB` plugin [pyplugins/loggers/db.py:47-51]() utilizes SQLAlchemy to manage a SQLite database (`plugins.db`). To minimize the performance impact on the PANDA execution loop, it implements an asynchronous architecture:
- **Buffering**: Events are queued in memory [pyplugins/loggers/db.py:68-69]().
- **Background Worker**: A dedicated thread (`_flush_worker`) [pyplugins/loggers/db.py:89-105]() periodically flushes the buffer to disk.
- **Batch Inserts**: It performs bulk inserts grouped by table class to optimize SQLite transaction overhead [pyplugins/loggers/db.py:140-146]().
- **Data Sanitization**: It automatically handles 64-bit integer overflows for SQLite by converting large unsigned integers to signed two's complement representations [pyplugins/loggers/db.py:160-169]().

### Specialized Loggers
Several plugins inherit from the base `Plugin` class to feed data into the `DB` system:

| Plugin | Source File | Event Type | Description |
| :--- | :--- | :--- | :--- |
| `PyPandaSysLog` | [pyplugins/loggers/syscalls_logger.py:54]() | `Syscall` | Records syscall arguments, return values, and decoded error names [pyplugins/loggers/syscalls_logger.py:12-14](). |
| `RWLog` | [pyplugins/loggers/rw_logger.py:30]() | `Read`, `Write` | Captures buffer contents for file/socket I/O operations [pyplugins/loggers/rw_logger.py:5-7](). |
| `ExecLog` | [pyplugins/loggers/exec_logger.py:28]() | `Exec` | Records `argv`, `envp`, and process credentials during `execve` [pyplugins/loggers/exec_logger.py:12-14](). |

**Sources:** [pyplugins/loggers/db.py:47-169](), [pyplugins/loggers/syscalls_logger.py:5-30](), [pyplugins/loggers/rw_logger.py:5-22](), [pyplugins/loggers/exec_logger.py:5-22]()

---

## Health and Liveness Detection

The `Health` plugin [pyplugins/analysis/health.py:6]() is responsible for calculating metrics that define the "vitality" of the rehosted firmware.

### Metrics Collection
It subscribes to multiple event streams to aggregate liveness data:
- **Process Activity**: Tracks unique process names and argument combinations via `exec_event` [pyplugins/analysis/health.py:42-53]().
- **Network Binds**: Monitors IPv4/IPv6 port bindings to identify active services [pyplugins/analysis/health.py:55-68]().
- **Device Access**: Detects attempts to open files in `/dev` [pyplugins/analysis/health.py:70-74]().

### Output and Scoring
Upon termination (`uninit`), the plugin generates `health_final.yaml` [pyplugins/analysis/health.py:117-119](), which contains final counts for `nexecs`, `nbound_sockets`, and `nuniquedevs`. These values are consumed by the Penguin scoring engine to evaluate configuration fitness.

**Sources:** [pyplugins/analysis/health.py:6-135]()

---

## Network and Interface Discovery

The `Interfaces` plugin [pyplugins/analysis/interfaces.py:57]() detects network-related failures that indicate missing hardware or configuration.

### Detection Strategies
1. **Ioctl Monitoring**: It hooks `on_sys_ioctl_return` [pyplugins/analysis/interfaces.py:104-112](). If an ioctl targeting network range (`0x8000-0x8FFF`) returns `ENODEV` (19), it flags the interface as missing [pyplugins/analysis/interfaces.py:116-118]().
2. **Exec Sniffing**: It monitors execution of utilities like `ip` or `ifconfig` [pyplugins/analysis/interfaces.py:123-148](). By parsing the `argv` of these commands, it extracts interface names the guest expects to exist (e.g., `eth0`, `br0`).

### Failure Logging
Missing interfaces are logged to `iface.log`, and failing ioctls are recorded in `iface_ioctl.log` [pyplugins/analysis/interfaces.py:47-48]().

**Sources:** [pyplugins/analysis/interfaces.py:43-149]()

---

## Analysis Data Flow

The following diagram illustrates how raw guest events are transformed into structured analysis data through the plugin ecosystem.

**Diagram: Guest Event to Analysis Store**
```mermaid
graph TD
    subgraph "Guest Execution Space"
        Syscall["Syscall Trap"]
        Exec["Exec Event"]
    end

    subgraph "Penguin Plugin Space"
        SysLogger["PyPandaSysLog<br/>(syscalls_logger.py)"]
        Health["Health Plugin<br/>(health.py)"]
        Intf["Interfaces Plugin<br/>(interfaces.py)"]
        DBPlugin["DB Plugin<br/>(db.py)"]
    end

    subgraph "Code Entity Space (Data Models)"
        SysModel["pengutils.events.Syscall"]
        ExecModel["pengutils.events.Exec"]
        HealthYAML["health_final.yaml"]
        IfaceLog["iface.log"]
    end

    Syscall -- "on_all_sys_return" --> SysLogger
    Exec -- "exec_event" --> Health
    Exec -- "exec_event" --> Intf
    Syscall -- "on_sys_ioctl_return" --> Intf

    SysLogger -- "add_event" --> DBPlugin
    DBPlugin -- "SQL INSERT" --> SysModel
    DBPlugin -- "SQL INSERT" --> ExecModel
    Health -- "write" --> HealthYAML
    Intf -- "write" --> IfaceLog
```

**Sources:** [pyplugins/loggers/db.py:175-180](), [pyplugins/loggers/syscalls_logger.py:99-113](), [pyplugins/analysis/health.py:36-40](), [pyplugins/analysis/interfaces.py:104-123]()

---

## Environment and NVRAM Analysis

### EnvTracker
The `EnvTracker` plugin [pyplugins/analysis/env.py:41]() identifies missing environment variables by hooking libc functions:
- **`getenv`**: Directly captures the key being requested [pyplugins/analysis/env.py:105-107]().
- **`strstr`**: Used to detect searches within `/proc/cmdline` or U-Boot environment strings [pyplugins/analysis/env.py:63-88]().
- **Missing Detection**: Variables not found in the current configuration are dumped to `env_missing.yaml` [pyplugins/analysis/env.py:131-134]().

### Pseudofiles (NVRAM Modeling)
While primarily an intervention plugin, `Pseudofiles` [pyplugins/interventions/pseudofiles.py:239]() performs critical analysis by:
- **Failure Tracking**: Recording attempts to access non-existent files in `/proc`, `/sys`, or `/dev` into `pseudofiles_failures.yaml` [pyplugins/interventions/pseudofiles.py:68-69]().
- **Sorting**: It sorts failures by access frequency [pyplugins/interventions/pseudofiles.py:211-236](), allowing developers to prioritize which devices to model first.

**Sources:** [pyplugins/analysis/env.py:41-143](), [pyplugins/interventions/pseudofiles.py:68-236]()

---

## FICD (Firmware Integrity Criteria for Deployment)

The `FICD` plugin [pyplugins/analysis/ficd.py:7]() implements a metric derived from the Pandawan project. It measures the time until the system reaches a "stable" state where no new unique processes are launched.

### Implementation Details
- **Uniqueness Check**: Uses Levenshtein distance [pyplugins/analysis/ficd.py:4]() to determine if a new `execve` call represents a truly unique task or just a repeated invocation of a known service [pyplugins/analysis/ficd.py:67-69]().
- **Stability Window**: If no unique process is seen for a defined `time_frame` (default 300s), the system is considered to have reached `ifin` (initialization finished) [pyplugins/analysis/ficd.py:17, 73-76]().
- **Auto-Stop**: If `stop_on_if` is enabled, the plugin will terminate the PANDA analysis once stability is reached [pyplugins/analysis/ficd.py:79-81]().

**Sources:** [pyplugins/analysis/ficd.py:7-105]()

---

## Analysis Infrastructure Mapping

The following diagram maps the logical analysis functions to their specific code implementations and output artifacts.

**Diagram: Monitoring Subsystem Components**
```mermaid
classDiagram
    class Plugin {
        <<Base>>
        +get_arg()
        +logger
    }

    class DB {
        +add_event(table_cls, data)
        +_flush_worker()
        -engine : SQLAlchemy
    }

    class PyPandaSysLog {
        +all_sys_ret()
        +sys_record_enter()
        -handlers : dict
    }

    class Health {
        +health_exec_event()
        +health_on_bind()
        -final_events : dict
    }

    class FICD {
        +on_exec()
        -seen_procs : set
        -time_frame : int
    }

    Plugin <|-- DB
    Plugin <|-- PyPandaSysLog
    Plugin <|-- Health
    Plugin <|-- FICD

    PyPandaSysLog ..> DB : "Logs Syscall Events"
    Health ..> "health_final.yaml" : "Writes Metrics"
    FICD ..> "ficd.yaml" : "Writes Stability Info"
```

**Sources:** [pyplugins/loggers/db.py:47](), [pyplugins/loggers/syscalls_logger.py:54](), [pyplugins/analysis/health.py:6](), [pyplugins/analysis/ficd.py:7]()

---

# Page: Intervention and Control Plugins

# Intervention and Control Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pengutils/pengutils/utils/cli_db.py](pengutils/pengutils/utils/cli_db.py)
- [pengutils/pengutils/utils/cli_plugins.py](pengutils/pengutils/utils/cli_plugins.py)
- [pyplugins/analysis/ficd.py](pyplugins/analysis/ficd.py)
- [pyplugins/analysis/health.py](pyplugins/analysis/health.py)
- [pyplugins/analysis/hooklogger.py](pyplugins/analysis/hooklogger.py)
- [pyplugins/analysis/interfaces.py](pyplugins/analysis/interfaces.py)
- [pyplugins/interventions/lifeguard.py](pyplugins/interventions/lifeguard.py)
- [pyplugins/interventions/mount.py](pyplugins/interventions/mount.py)
- [pyplugins/interventions/pseudofiles.py](pyplugins/interventions/pseudofiles.py)
- [pyplugins/interventions/remotectrl.py](pyplugins/interventions/remotectrl.py)
- [src/penguin/graphs.py](src/penguin/graphs.py)

</details>



## Purpose and Scope

Intervention and control plugins provide mechanisms for directly interacting with and managing guest system execution. Unlike passive analysis plugins or device emulation plugins, these plugins enable active control, debugging, and dynamic instrumentation of the guest system during emulation.

The primary intervention and control plugins include:
- **Shell plugin**: Provides interactive shell access to the guest for manual debugging and intervention.
- **Lifeguard plugin**: Monitors signal delivery and blocks specific termination signals (e.g., SIGKILL, SIGTERM) to keep processes alive [pyplugins/interventions/lifeguard.py:5-14]().
- **RemoteCtrl plugin**: Acts as a runtime control plane, accepting JSON commands via a Unix socket to manage plugins and instrumentation [pyplugins/interventions/remotectrl.py:5-7]().
- **HookLogger plugin**: Provides "easy mode" dynamic binary instrumentation using format-string "actions" for uprobes and syscalls [pyplugins/analysis/hooklogger.py:5-6]().
- **Pseudofiles plugin**: Emulates hardware device files and /proc interfaces, modeling read/write/ioctl behaviors [pyplugins/interventions/pseudofiles.py:11-13]().

---

## Plugin Architecture Overview

Intervention and control plugins integrate with the PANDA callback system and the Penguin `Plugin` base class. They often collaborate: `RemoteCtrl` serves as the external interface, while `HookLogger` performs the actual instrumentation.

**Diagram: Control Plane Data Flow**
```mermaid
graph TD
    subgraph "Host (External Tools)"
        CLI["pengutils CLI<br/>(e.g. cli_breakpoint.py)"]
    end

    subgraph "Penguin Host Process"
        RC["RemoteCtrl Plugin<br/>pyplugins/interventions/remotectrl.py"]
        HL["HookLogger Plugin<br/>pyplugins/analysis/hooklogger.py"]
        PF["Pseudofiles Plugin<br/>pyplugins/interventions/pseudofiles.py"]
        LG["Lifeguard Plugin<br/>pyplugins/interventions/lifeguard.py"]
        
        RC_Sock["Unix Socket Server<br/>_socket_server_loop()"]
        RC_Proc["_process_message()"]
    end

    subgraph "Hypervisor / Guest"
        PANDA["PANDA Engine"]
        Guest["Guest Userspace / Kernel"]
    end

    CLI -- "JSON Commands" --> RC_Sock
    RC_Sock --> RC_Proc
    RC_Proc -- "register_uprobe()" --> HL
    RC_Proc -- "load_plugin()" --> RC
    
    HL -- "panda.add_hook()" --> PANDA
    LG -- "@plugins.syscalls.syscall" --> PANDA
    PF -- "hypercall / ioctl hook" --> PANDA
    
    PANDA -- "Events / Callbacks" --> Guest
```

**Sources:** RemoteCtrl architecture [pyplugins/interventions/remotectrl.py:84-115](); HookLogger role [pyplugins/analysis/hooklogger.py:114-129](); Lifeguard implementation [pyplugins/interventions/lifeguard.py:75-86]().

---

## RemoteCtrl and HookLogger

The `RemoteCtrl` plugin provides a dynamic interface to Penguin. It listens on a Unix domain socket (defaulting to `remotectrl.sock` in the output directory) and processes JSON commands [pyplugins/interventions/remotectrl.py:14-16]().

### Supported Commands
- **Instrumentation**: `uprobe`, `syscall`, `list`, and `disable` commands are delegated to `HookLogger` [pyplugins/interventions/remotectrl.py:21-40]().
- **Plugin Management**: `load_plugin`, `enable_plugin`, and `disable_plugin` allow runtime modification of the analysis pipeline [pyplugins/interventions/remotectrl.py:42-50]().

### HookLogger "Action Strings"
`HookLogger` simplifies instrumentation by parsing "Action Strings" into complex probes. These strings define what to capture and how to format it [pyplugins/analysis/hooklogger.py:17-23]().

| Specifier | Description | Implementation Detail |
| :--- | :--- | :--- |
| `%s` | String | Dereferences pointer at Entry [pyplugins/analysis/hooklogger.py:38]() |
| `%s:out` | Deferred String | Captures pointer at Entry, reads at Exit [pyplugins/analysis/hooklogger.py:49-51]() |
| `%fd` | File Descriptor | Resolves FD to filename via OSI [pyplugins/analysis/hooklogger.py:41]() |
| `%proc` | Process Name | Current process name via OSI [pyplugins/analysis/hooklogger.py:42]() |

**Diagram: HookLogger Action Resolution**
```mermaid
sequenceDiagram
    participant RC as RemoteCtrl
    participant HL as HookLogger
    participant P as PANDA
    participant M as MemPlugin

    RC->>HL: register_uprobe(path, symbol, "print %s:out")
    HL->>HL: _parse_print_formats()
    HL->>P: Register Entry Hook
    HL->>P: Register Exit Hook
    
    Note over P: Guest hits symbol
    P->>HL: Entry Callback
    HL->>M: Read pointer value from Regs
    HL->>HL: Save pointer to call_stacks[tid]
    
    Note over P: Guest returns from symbol
    P->>HL: Exit Callback
    HL->>M: read_str(saved_pointer)
    HL->>HL: Log formatted string
```

**Sources:** RemoteCtrl implementation [pyplugins/interventions/remotectrl.py:196-215](); HookLogger action parsing [pyplugins/analysis/hooklogger.py:191-205](); HookLogger context management [pyplugins/analysis/hooklogger.py:132-135]().

---

## Lifeguard Plugin

The `Lifeguard` plugin prevents guest processes from terminating prematurely by intercepting `sys_kill` syscalls. If a signal is in the `blocked_signals` list (configured in `config.yaml`), the plugin skips the syscall and returns success (0) to the caller [pyplugins/interventions/lifeguard.py:101-104, 147-150]().

### Key Logic
- **Syscall Hook**: Hooks `sys_kill` on entry [pyplugins/interventions/lifeguard.py:112-116]().
- **Logging**: Every signal attempt is logged to `lifeguard.csv` with the target PID and a "blocked" status [pyplugins/interventions/lifeguard.py:131-133]().
- **OSI Integration**: Uses `plugins.osi` to resolve the names of both the sender and the target process [pyplugins/interventions/lifeguard.py:135-141]().

**Sources:** Lifeguard initialization [pyplugins/interventions/lifeguard.py:87-111](); Signal blocking logic [pyplugins/interventions/lifeguard.py:117-151]().

---

## Pseudofiles Plugin

The `Pseudofiles` plugin is a critical intervention tool for rehosting. It creates "hyperfiles" that intercept guest I/O to specific paths (e.g., `/dev/`, `/proc/`, `/sys/`) [pyplugins/interventions/pseudofiles.py:44-65]().

### Capabilities
- **Modeling**: Provides models for `read`, `write`, and `ioctl` (e.g., `zero`, `discard`, `return_const`) [pyplugins/interventions/pseudofiles.py:23-32]().
- **Failure Detection**: Monitors for access to missing files and logs them to `pseudofiles_failures.yaml` to suggest new candidates for modeling [pyplugins/interventions/pseudofiles.py:68-69, 245]().
- **Dynamic Configuration**: Loads models directly from the Penguin project configuration [pyplugins/interventions/pseudofiles.py:280-283]().

**Sources:** Pseudofiles purpose [pyplugins/interventions/pseudofiles.py:8-13](); Configuration structure [pyplugins/interventions/pseudofiles.py:239-266]().

---

## Integration with Exploration and Scoring

Intervention plugins directly influence the `ConfigurationGraph` and health scoring.

### Mitigation Weights
The system prioritizes different intervention types during automated exploration. For example, `pseudofiles` are often prioritized over `env` variables because they resolve fundamental hardware dependencies [src/penguin/graphs.py:21-32]().

```python
def get_global_mitigation_weight(mitigation_type: str) -> float:
    return {
        "init": 1,
        "pseudofiles": 1,
        "env": 1,
    }[mitigation_type]
```
[src/penguin/graphs.py:34-40]()

### Health Metrics
The `Health` plugin tracks the impact of interventions by monitoring:
- `nuniquedevs`: Count of unique `/dev` nodes successfully opened [pyplugins/analysis/health.py:18, 86-92]().
- `nexecs`: Number of successful process executions [pyplugins/analysis/health.py:21, 42-49]().
- `nbound_sockets`: Network services that successfully bound to ports [pyplugins/analysis/health.py:19, 61-69]().

**Sources:** Mitigation weights [src/penguin/graphs.py:13-41](); Health metrics [pyplugins/analysis/health.py:14-24]().

---

## Command Line Interface (pengutils)

Users interact with these plugins via `pengutils` CLI tools, which communicate with the `RemoteCtrl` socket.

| CLI Tool | Plugin Target | Primary Function |
| :--- | :--- | :--- |
| `cli_breakpoint.py` | HookLogger | Register uprobes/syscall hooks [pyplugins/interventions/remotectrl.py:9]() |
| `cli_plugins.py` | RemoteCtrl | Load/Enable/Disable plugins at runtime [pengutils/pengutils/utils/cli_plugins.py:5-7]() |
| `cli_db.py` | RemoteCtrl/DB | Query events (execs, reads, writes) captured by plugins [pengutils/pengutils/utils/cli_db.py:5-7]() |

**Sources:** CLI Plugins utility [pengutils/pengutils/utils/cli_plugins.py:1-20](); Database CLI [pengutils/pengutils/utils/cli_db.py:1-36]().

---

# Page: Network and External Interaction Plugins

# Network and External Interaction Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyplugins/actuation/__init__.py](pyplugins/actuation/__init__.py)
- [pyplugins/actuation/fetch_web.py](pyplugins/actuation/fetch_web.py)
- [pyplugins/actuation/nmap.py](pyplugins/actuation/nmap.py)
- [pyplugins/actuation/vpn.py](pyplugins/actuation/vpn.py)
- [pyplugins/testing/vpn_test.py](pyplugins/testing/vpn_test.py)
- [tests/unit_tests/test_target/patches/tests/netbinds.yaml](tests/unit_tests/test_target/patches/tests/netbinds.yaml)

</details>



## Purpose and Scope

This document describes the network-related plugins in the Penguin system that enable external network interaction, service discovery, and automated security analysis during firmware emulation. These plugins facilitate communication between the emulated guest and the host, bridge network traffic, and analyze application-layer responses.

Key plugins covered in this section:
- **VPN Plugin**: Manages `vsock` bridging, port mapping, and source IP spoofing [pyplugins/actuation/vpn.py:5-17]().
- **FetchWeb Plugin**: Automates HTTP/HTTPS response retrieval and entropy analysis [pyplugins/actuation/fetch_web.py:5-13]().
- **Nmap Plugin**: Performs automated service and vulnerability scanning on exposed guest ports [pyplugins/actuation/nmap.py:5-15]().
- **NetBinds**: (Internal to `VPN`) Tracks guest socket bindings to trigger host-side actions [pyplugins/actuation/vpn.py:189-190]().

## Architecture and Data Flow

The network subsystem bridges the isolated PANDA guest environment to the host network. It relies on `vhost-vsock` for low-overhead communication [pyplugins/actuation/vpn.py:109-112]().

```mermaid
graph TB
    subgraph "Guest Space (QEMU/PANDA)"
        GuestApp["Guest Process<br/>(e.g., httpd)"]
        NetBinds["NetBinds Plugin<br/>(Monitors bind syscalls)"]
    end
    
    subgraph "Penguin Plugin Host"
        VPN["VPN Plugin<br/>(vpn.py)"]
        FetchWeb["FetchWeb Plugin<br/>(fetch_web.py)"]
        Nmap["Nmap Plugin<br/>(nmap.py)"]
    end
    
    subgraph "External Processes"
        VsockBridge["vsock-bridge<br/>(Static Binary)"]
        HostVPN["host-vpn<br/>(Source Spoofing)"]
        Wget["wget<br/>(HTTP Fetcher)"]
    end

    GuestApp -- "bind()" --> NetBinds
    NetBinds -- "on_bind event" --> VPN
    
    VPN -- "Spawns" --> VsockBridge
    VPN -- "Spawns" --> HostVPN
    
    VPN -- "on_bind event" --> FetchWeb
    VPN -- "on_bind event" --> Nmap
    
    FetchWeb -- "Executes" --> Wget
    Nmap -- "Executes" --> nmap_bin["nmap binary"]
```
**Sources:** [pyplugins/actuation/vpn.py:114-190](), [pyplugins/actuation/fetch_web.py:73-82](), [pyplugins/actuation/nmap.py:47-53]()

## VPN Plugin (`vpn.py`)

The VPN plugin is the core of Penguin's networking. It establishes a `vsock` bridge between the guest and the host, allowing the host to "see" and interact with guest network services as if they were local.

### Implementation Details
- **Vsock Validation**: Ensures PANDA is started with `vhost-vsock` or `vhost-user-vsock` arguments [pyplugins/actuation/vpn.py:109-112]().
- **Dynamic Bridging**: Subscribes to `NetBinds` events. When a guest process binds to a port, `VPN` automatically maps a host port to that guest service [pyplugins/actuation/vpn.py:190-210]().
- **Source IP Spoofing**: Supports configuring specific source IPs for guest traffic using the `spoof` argument, which requires `guest_cmd` to be enabled for internal routing adjustments [pyplugins/actuation/vpn.py:179-182]().

### Key Functions
- `launch_host_vpn`: Spawns the host-side VPN process and vsock bridge [pyplugins/actuation/vpn.py:122-126]().
- `on_bind`: The callback triggered when a guest service starts listening. It calculates a unique `host_port` and records the mapping in `vpn_bridges.csv` [pyplugins/actuation/vpn.py:190-230]().
- `kill_vpn`: Registered via `atexit` to ensure all bridge processes are terminated when Penguin exits [pyplugins/actuation/vpn.py:68-75]().

### Port Mapping Logic
Users can define explicit maps via the `IGLOO_VPN_PORT_MAPS` environment variable or config [pyplugins/actuation/vpn.py:152-162]().
Format: `<proto>:<host_port>:<guest_ip>:<guest_port>` (e.g., `TCP:80:192.168.0.1:80`) [pyplugins/actuation/vpn.py:27-30]().

**Sources:** [pyplugins/actuation/vpn.py:100-185](), [pyplugins/actuation/vpn.py:190-230]()

## FetchWeb Plugin (`fetch_web.py`)

The `FetchWeb` plugin performs automated application-layer verification of web servers (ports 80 and 443).

### Workflow
1. **Subscription**: Listens for `on_bind` events from the `VPN` plugin [pyplugins/actuation/fetch_web.py:74]().
2. **Task Queue**: Enqueues a fetch task if the bound port is 80 or 443 [pyplugins/actuation/fetch_web.py:97-101]().
3. **Execution**: A background worker thread executes `wget` against the host-mapped port [pyplugins/actuation/fetch_web.py:103-118]().
4. **Analysis**: Calculates the **Shannon Entropy** of the retrieved buffer to distinguish between real content and repeated error strings [pyplugins/actuation/fetch_web.py:45-57]().

### Entropy Calculation
The entropy is used as a scoring metric in the optimization loop to determine if a web server is serving valid, complex data [pyplugins/actuation/fetch_web.py:164-165]().

**Sources:** [pyplugins/actuation/fetch_web.py:45-132]()

## Nmap Plugin (`nmap.py`)

The `Nmap` plugin automates security scanning of services exposed via the VPN.

### Features
- **Service Discovery**: Runs `nmap -sV` to identify service versions [pyplugins/actuation/nmap.py:106]().
- **Vulnerability Scripting**: Executes NSE (Nmap Scripting Engine) scripts including `default`, `vuln`, and `version` [pyplugins/actuation/nmap.py:108]().
- **Unprivileged Scanning**: Uses `-unprivileged` and `-sT` (TCP Connect) to operate without requiring root on the host [pyplugins/actuation/nmap.py:103-105]().
- **Output**: Saves results as XML files (e.g., `nmap_tcp_80_8080.xml`) in the output directory [pyplugins/actuation/nmap.py:71]().

**Sources:** [pyplugins/actuation/nmap.py:42-126]()

## Testing and Verification

The `VPNTest` plugin is used in the integration test suite to verify that the entire network stack (Guest Kernel -> `igloo.ko` -> `vsock` -> `VPN Plugin` -> Host Network) is functional.

```mermaid
sequenceDiagram
    participant Guest as Guest (busybox httpd)
    participant VPN as VPN Plugin (Host)
    participant Test as VPNTest Plugin
    
    Guest->>Guest: bind(8000)
    Note over Guest: Trigger on_bind
    VPN->>Test: on_bind(proto="tcp", guest_port=8000)
    Test->>Test: Start scan_thread
    loop Retry until success
        Test->>VPN: HTTP GET /igloo/boot/preinit (via host_port)
        VPN-->>Guest: Forward request via vsock
        Guest-->>VPN: Return preinit file content
        VPN-->>Test: HTTP 200 OK
    end
    Test->>Test: Write vpn_test.txt "SUCCESS"
```
**Sources:** [pyplugins/testing/vpn_test.py:18-51](), [tests/unit_tests/test_target/patches/tests/netbinds.yaml:22-34]()

### Network Scoring Metrics
The performance of these plugins contributes to the following scoring dimensions:
- **Bound Sockets**: Count of unique `on_bind` events recorded in `vpn_bridges.csv` [pyplugins/actuation/vpn.py:221]().
- **Web Response**: Success of `FetchWeb` and the entropy of the resulting page [pyplugins/actuation/fetch_web.py:165]().

**Sources:** [pyplugins/actuation/vpn.py:186-187](), [pyplugins/actuation/fetch_web.py:162-166]()

---

# Page: API Wrappers and Utilities

# API Wrappers and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyplugins/wrappers/__init__.py](pyplugins/wrappers/__init__.py)
- [pyplugins/wrappers/generic.py](pyplugins/wrappers/generic.py)
- [pyplugins/wrappers/ptregs_wrap.py](pyplugins/wrappers/ptregs_wrap.py)

</details>



## Purpose and Scope

This page documents utility wrapper classes that provide convenient, type-safe interfaces for working with low-level data structures in Penguin plugins. These wrappers abstract architecture-specific details, provide Pythonic access patterns, and optimize performance-critical operations.

The wrappers covered include:
- **PtRegsWrapper** - Architecture-agnostic register access for `pt_regs` structures. [pyplugins/wrappers/ptregs_wrap.py:102-165]()
- **Generic Wrappers** - Base classes for wrapping C structs, arrays, and dictionaries. [pyplugins/wrappers/generic.py:49-150]()
- **Constant Loaders** - Read-only dictionary wrappers optimized for maximum read speed. [pyplugins/wrappers/generic.py:152-207]()

For information about core infrastructure plugins that use these wrappers, see [Core Infrastructure Plugins](5.1). For the Portal communication mechanism, see [Portal Plugin and Memory Regions](4.1).

---

## PtRegsWrapper: Architecture-Agnostic Register Access

### Overview

The `PtRegsWrapper` class hierarchy provides a unified interface for accessing CPU register state across multiple architectures. It abstracts the raw `pt_regs` structure layout and provides methods for reading registers, extracting syscall arguments, and handling calling conventions. [pyplugins/wrappers/ptregs_wrap.py:1-58]()

### Supported Architectures

| Architecture | Wrapper Class | Key Features |
|--------------|---------------|--------------|
| x86 (32-bit) | `X86PtRegsWrapper` | Stack-based userland args, 6 syscall arg registers. [pyplugins/wrappers/ptregs_wrap.py:345-400]() |
| x86_64 | `X86_64PtRegsWrapper` | 32-bit compatibility mode detection via CS register. [pyplugins/wrappers/ptregs_wrap.py:402-467]() |
| ARM | `ArmPtRegsWrapper` | 13 general-purpose registers, CPSR access. [pyplugins/wrappers/ptregs_wrap.py:469-530]() |
| AArch64 | `AArch64PtRegsWrapper` | AArch32 compatibility mode, 31 x-registers. [pyplugins/wrappers/ptregs_wrap.py:532-603]() |
| MIPS | `MipsPtRegsWrapper` | Special register handling (hi, lo, badvaddr). [pyplugins/wrappers/ptregs_wrap.py:605-685]() |
| PowerPC | `PowerPCPtRegsWrapper` | Link register, condition register. [pyplugins/wrappers/ptregs_wrap.py:687-766]() |
| LoongArch64 | `LoongArch64PtRegsWrapper` | 32 general-purpose registers. [pyplugins/wrappers/ptregs_wrap.py:849-928]() |
| RISC-V | `RiscVPtRegsWrapper` | 32 x-registers, RV64/RV32 support. [pyplugins/wrappers/ptregs_wrap.py:930-1009]() |

Sources: [pyplugins/wrappers/ptregs_wrap.py:345-1009]()

### Factory Pattern

The `get_pt_regs_wrapper` function serves as a factory to select the appropriate architecture-specific wrapper based on the PANDA architecture name. [pyplugins/wrappers/ptregs_wrap.py:1356-1439]()

```mermaid
graph TB
    Plugin["Plugin Code"]
    Factory["get_pt_regs_wrapper(panda, regs)"]
    ArchCheck{"panda.arch_name"}
    X86["X86PtRegsWrapper"]
    X86_64["X86_64PtRegsWrapper"]
    ARM["ArmPtRegsWrapper"]
    AArch64["AArch64PtRegsWrapper"]
    MIPS["MipsPtRegsWrapper"]
    PPC["PowerPCPtRegsWrapper"]
    LA64["LoongArch64PtRegsWrapper"]
    RISCV["RiscVPtRegsWrapper"]
    Wrapper["PtRegsWrapper instance"]
    
    Plugin -->|"yield from kffi.read_type(addr, 'pt_regs')"| Factory
    Factory --> ArchCheck
    ArchCheck -->|"i386"| X86
    ArchCheck -->|"x86_64"| X86_64
    ArchCheck -->|"arm"| ARM
    ArchCheck -->|"aarch64"| AArch64
    ArchCheck -->|"mips/mipsel/mips64"| MIPS
    ArchCheck -->|"ppc"| PPC
    ArchCheck -->|"loongarch64"| LA64
    ArchCheck -->|"riscv32/riscv64"| RISCV
    X86 --> Wrapper
    X86_64 --> Wrapper
    ARM --> Wrapper
    AArch64 --> Wrapper
    MIPS --> Wrapper
    PPC --> Wrapper
    LA64 --> Wrapper
    RISCV --> Wrapper
```

**Diagram: PtRegsWrapper Factory Pattern**

Sources: [pyplugins/wrappers/ptregs_wrap.py:1356-1439]()

### Core Interface

The base `PtRegsWrapper` class defines the common interface:

| Method | Return Type | Description |
|--------|-------------|-------------|
| `get_register(name)` | `Optional[int]` | Get register value by name (Optimized). [pyplugins/wrappers/ptregs_wrap.py:129-135]() |
| `set_register(name, value)` | `bool` | Set register value by name (Optimized). [pyplugins/wrappers/ptregs_wrap.py:137-143]() |
| `get_pc()` | `Optional[int]` | Get program counter. [pyplugins/wrappers/ptregs_wrap.py:186-187]() |
| `set_pc(value)` | `None` | Set program counter. [pyplugins/wrappers/ptregs_wrap.py:189-190]() |
| `get_sp()` | `Optional[int]` | Get stack pointer. [pyplugins/wrappers/ptregs_wrap.py:192-193]() |
| `get_retval()` | `Optional[int]` | Get return value register. [pyplugins/wrappers/ptregs_wrap.py:198-199]() |
| `set_retval(value)` | `None` | Set return value register. [pyplugins/wrappers/ptregs_wrap.py:201-202]() |
| `get_syscall_number()` | `Optional[int]` | Get syscall number. [pyplugins/wrappers/ptregs_wrap.py:204-205]() |
| `get_syscall_arg(num)` | `Optional[int]` | Get syscall argument. [pyplugins/wrappers/ptregs_wrap.py:207-208]() |
| `dump()` | `Dict[str, int]` | Dump all registers to dictionary. [pyplugins/wrappers/ptregs_wrap.py:314-319]() |

Sources: [pyplugins/wrappers/ptregs_wrap.py:102-343]()

### Optimization Techniques

The wrapper uses several optimization strategies to minimize overhead during frequent register access:

```mermaid
graph TB
    Access["Register Access Request"]
    Cache["_ACCESSORS Class Dict"]
    Lookup["Dictionary Lookup O(1)"]
    Getter["Pre-compiled Getter Lambda"]
    DirectAccess["Direct Attribute Access"]
    Result["Register Value"]
    
    Access --> Cache
    Cache --> Lookup
    Lookup --> Getter
    Getter --> DirectAccess
    DirectAccess --> Result
    
    Note1["__slots__ for memory efficiency"]
    Note2["Pre-computed lambdas avoid runtime parsing"]
    Note3["No __getattr__ overhead for known registers"]
    
    Cache -.-> Note1
    Getter -.-> Note2
    DirectAccess -.-> Note3
```

**Diagram: PtRegsWrapper Optimization Strategy**

Key optimizations:
1. **Slots**: `__slots__ = ('_panda', '_obj')` reduces memory overhead. [pyplugins/wrappers/ptregs_wrap.py:111]()
2. **Accessor Cache**: Pre-compiled getter/setter functions in `_ACCESSORS` class attribute. [pyplugins/wrappers/ptregs_wrap.py:115]()
3. **Lambda Factories**: Helper functions like `_make_attr_getter` create optimized accessors at class definition time. [pyplugins/wrappers/ptregs_wrap.py:86-100]()
4. **Direct Dictionary Lookup**: Fast path in `get_register` avoids string parsing and attribute resolution. [pyplugins/wrappers/ptregs_wrap.py:129-135]()

Sources: [pyplugins/wrappers/ptregs_wrap.py:86-143]()

### Portal-Compatible Coroutines

For memory operations that may fail (e.g., reading stack arguments), portal-compatible generator versions are provided. These use `yield from` to retry failed memory reads using the Portal mechanism. [pyplugins/wrappers/ptregs_wrap.py:215-252]()

| Method | Regular Version | Portal Version |
|--------|-----------------|----------------|
| Get arguments | `get_args(count, convention)` | `get_args_portal(count, convention)` |
| Get single arg | `get_arg(num, convention)` | `get_arg_portal(num, convention)` |

If a memory read fails, it raises `PandaMemReadFail`, which is caught to trigger a retry via the `mem` plugin. [pyplugins/wrappers/ptregs_wrap.py:67-80](), [pyplugins/wrappers/ptregs_wrap.py:239-247]()

Sources: [pyplugins/wrappers/ptregs_wrap.py:67-252]()

---

## Generic Wrappers

### Wrapper Class

The `Wrapper` class provides a universal interface for accessing struct-like objects, whether they are raw C structs from FFI, dictionaries, or standard Python objects. [pyplugins/wrappers/generic.py:49-56]()

```mermaid
graph TB
    Object["Wrapped Object<br/>(struct/dict/object)"]
    WrapperInit["Wrapper.__init__(obj)"]
    TypeCheck["isinstance(obj, dict)?"]
    SetFlag["_is_dict = True/False"]
    Access["Attribute Access"]
    GetAttr["__getattr__(name)"]
    CheckExtra["name in _extra_attrs?"]
    DictAccess["obj[name]"]
    ObjAccess["getattr(obj, name)"]
    Result["Value"]
    
    Object --> WrapperInit
    WrapperInit --> TypeCheck
    TypeCheck --> SetFlag
    SetFlag --> Access
    Access --> GetAttr
    GetAttr --> CheckExtra
    CheckExtra -->|"Yes"| Result
    CheckExtra -->|"No"| TypeCheck
    TypeCheck -->|"_is_dict"| DictAccess
    TypeCheck -->|"not _is_dict"| ObjAccess
    DictAccess --> Result
    ObjAccess --> Result
```

**Diagram: Wrapper Access Path**

The wrapper uses a cached `_is_dict` flag to optimize the access path and avoid repeated `isinstance` calls. [pyplugins/wrappers/generic.py:60](), [pyplugins/wrappers/generic.py:70]()

Sources: [pyplugins/wrappers/generic.py:49-119]()

### ArrayWrapper Class

`ArrayWrapper` provides lazy wrapping for sequences of objects. Elements are only wrapped using the specified `wrapper_cls` when they are actually accessed. [pyplugins/wrappers/generic.py:121-133]()

```python
# Implementation of lazy access
def __getitem__(self, idx: int) -> T:
    return self._wrapper_cls(self._data[idx])
```

Sources: [pyplugins/wrappers/generic.py:121-150]()

### ConstDictWrapper Class

`ConstDictWrapper` provides ultra-fast, read-only access to constant dictionaries by injecting keys directly into the instance's `__dict__` at initialization. [pyplugins/wrappers/generic.py:152-170]()

```mermaid
graph LR
    ConstDict["Constants Dictionary"]
    Init["ConstDictWrapper.__init__"]
    Inject["self.__dict__.update(data)"]
    Access["obj.CONSTANT_NAME"]
    DirectLookup["Native __dict__ access<br/>(C-speed)"]
    Value["Constant Value"]
    
    ConstDict --> Init
    Init --> Inject
    Inject --> Access
    Access --> DirectLookup
    DirectLookup --> Value
    
    Note["No __getattr__ overhead<br/>No method calls<br/>Direct attribute access"]
    DirectLookup -.-> Note
```

**Diagram: ConstDictWrapper Fast Path**

This pattern eliminates all Python-level `__getattr__` overhead for constant access, making it as fast as native attribute access. [pyplugins/wrappers/generic.py:167-170]()

Sources: [pyplugins/wrappers/generic.py:152-207]()

---

## Performance Considerations

### Optimization Summary

| Component | Technique | Impact |
|-----------|-----------|--------|
| **PtRegsWrapper** | Pre-compiled accessor lambdas | Avoids runtime string parsing. [pyplugins/wrappers/ptregs_wrap.py:86-100]() |
| **PtRegsWrapper** | `__slots__` | Memory efficiency. [pyplugins/wrappers/ptregs_wrap.py:111]() |
| **PtRegsWrapper** | Direct dict lookup for registers | O(1) access for known registers. [pyplugins/wrappers/ptregs_wrap.py:129-135]() |
| **Wrapper** | Cached `_is_dict` flag | Avoids repeated `isinstance` checks. [pyplugins/wrappers/generic.py:60]() |
| **ArrayWrapper** | Lazy wrapping | O(1) access, avoids O(n) upfront cost. [pyplugins/wrappers/generic.py:131-133]() |
| **ConstDictWrapper** | Direct `__dict__` injection | Native C-speed attribute access. [pyplugins/wrappers/generic.py:170]() |

Sources: [pyplugins/wrappers/ptregs_wrap.py:81-143](), [pyplugins/wrappers/generic.py:49-207]()

---

# Page: Configuration Exploration and Optimization

# Configuration Exploration and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyplugins/analysis/indiv_debug.py](pyplugins/analysis/indiv_debug.py)
- [src/penguin/__main__.py](src/penguin/__main__.py)
- [src/penguin/common.py](src/penguin/common.py)
- [src/penguin/gen_image.py](src/penguin/gen_image.py)
- [src/penguin/genetic.py](src/penguin/genetic.py)
- [src/penguin/graph_search.py](src/penguin/graph_search.py)
- [src/penguin/graphs.py](src/penguin/graphs.py)
- [src/penguin/manager.py](src/penguin/manager.py)
- [src/penguin/patch_minimizer.py](src/penguin/patch_minimizer.py)
- [src/penguin/patch_search.py](src/penguin/patch_search.py)
- [src/penguin/penguin_config/__init__.py](src/penguin/penguin_config/__init__.py)
- [src/penguin/search_utils.py](src/penguin/search_utils.py)
- [src/penguin/utils.py](src/penguin/utils.py)

</details>



## Purpose and Scope

This document describes Penguin's automated configuration exploration and optimization strategies. These systems enable automatic discovery of optimal firmware configurations through failure-mitigation loops, where the system iteratively runs configurations, identifies failures through plugin-based analysis, generates potential mitigations, and evaluates new configurations.

For information about the Plugin System that provides failure detection and mitigation capabilities, see [Plugin System](#3.5). For details on Configuration System fundamentals including schemas and patches, see [Configuration System](#3.1). For execution mechanics, see [Orchestration and Runtime](#3.4).

## Overview of Search Strategies

Penguin provides four distinct configuration optimization strategies, each with different search heuristics and convergence properties:

| Strategy | Class | File | Search Heuristic | Primary Use Case |
|----------|-------|------|------------------|------------------|
| Graph-Based Search | `ConfigurationManager` | [src/penguin/graph_search.py]() | Weighted directed graph with learned edge weights | General exploration with dependency tracking |
| Patch Search | `PatchSearch` | [src/penguin/patch_search.py]() | Multi-Armed Bandit with Thompson Sampling | Probabilistic patch combination discovery |
| Genetic Algorithm | `ConfigPopulation` | [src/penguin/genetic.py]() | Population-based evolution with crossover/mutation | Parallel exploration of solution space |
| Patch Minimizer | `PatchMinimizer` | [src/penguin/patch_minimizer.py]() | Binary/exhaustive search for minimal patch set | Reducing working configurations |

All strategies share common infrastructure for executing configurations via `PandaRunner` ([src/penguin/manager.py:156-162]()), calculating multi-dimensional scores via `calculate_score` ([src/penguin/manager.py:41-53]()), and analyzing failures through plugin-based `mitigation_providers`.

**Sources:** [src/penguin/graph_search.py:517-523](), [src/penguin/patch_search.py:14-28](), [src/penguin/genetic.py:38-54](), [src/penguin/patch_minimizer.py:35-60](), [src/penguin/manager.py:41-162]()

## Core Concepts

### Graph Node Types

The search strategies model configurations, failures, and mitigations as graph nodes with specific relationships:

```mermaid
graph LR
    Configuration["Configuration<br/>(GraphNode)"]
    Failure["Failure<br/>(GraphNode)"]
    Mitigation["Mitigation<br/>(GraphNode)"]
    
    Configuration -->|"CF: observes"| Failure
    Failure -->|"FM: mitigated by"| Mitigation
    Mitigation -->|"MC: produces"| Configuration
    Configuration -->|"CC: parent-child"| Configuration
```

**Diagram: Graph Node Relationships and Edge Types**

- **Configuration** ([src/penguin/graphs.py:106-130]()): Represents a complete system configuration with `info` dictionary containing patches, env vars, plugins, etc. Has `run` flag, `health_score`, and optional `exclusive` flag for learning runs.
- **Failure** ([src/penguin/graphs.py:132-149]()): Represents an observed problem with `type` field matching a mitigation provider (e.g., "pseudofiles", "env", "interfaces") and `info` dictionary containing failure-specific details.
- **Mitigation** ([src/penguin/graphs.py:152-167]()): Represents a potential solution with `type` matching provider, optional `exclusive` flag indicating expensive learning runs, and `patch` dictionary to apply to configuration.

**Sources:** [src/penguin/graphs.py:43-167]()

### Failure Detection and Mitigation Pipeline

```mermaid
flowchart TD
    RunConfig["PandaRunner.run()<br/>Execute Configuration"]
    AnalyzeFailures["analyze_failures()<br/>Query Mitigation Providers"]
    ParseFailures["plugin.parse_failures()<br/>Examine Output Files"]
    FindMits["find_mitigations()<br/>Query Provider"]
    GetMits["plugin.get_potential_mitigations()<br/>Generate Mitigations"]
    ImplMits["plugin.implement_mitigation()<br/>Create New Configs"]
    
    RunConfig --> AnalyzeFailures
    AnalyzeFailures --> ParseFailures
    ParseFailures -->|"List[Failure]"| FindMits
    FindMits --> GetMits
    GetMits -->|"List[Mitigation]"| ImplMits
    ImplMits -->|"List[Configuration]"| RunConfig
    
    subgraph "Plugin Interface (PenguinAnalysis)"
        ParseFailures
        GetMits
        ImplMits
    end
```

**Diagram: Failure-Mitigation Pipeline with Plugin Integration**

The pipeline operates through `mitigation_providers` obtained via `get_mitigation_providers(config)` ([src/penguin/utils.py:241-255]()), which returns a dictionary mapping failure types to plugin analysis objects implementing the `PenguinAnalysis` interface ([src/penguin/utils.py:21]()).

**Sources:** [src/penguin/search_utils.py:223-272](), [src/penguin/graph_search.py:338-384](), [src/penguin/utils.py:21-255]()

## Shared Infrastructure

### ConfigSearch Base Class

The `ConfigSearch` base class ([src/penguin/search_utils.py:214-273]()) provides shared logic for search strategies like `PatchSearch` ([src/penguin/patch_search.py:14]()) and `Genetic Algorithm` ([src/penguin/genetic.py:20]()):

- **find_mitigations()**: Looks up mitigation provider by `failure.type`, calls `get_potential_mitigations()`, and validates return types.
- **analyze_failures()**: Iterates through all mitigation providers, calls `parse_failures()` on the output directory, and aggregates results.

**Sources:** [src/penguin/search_utils.py:214-273](), [src/penguin/patch_search.py:14](), [src/penguin/genetic.py:20]()

### Configuration Execution

All strategies execute configurations through `PandaRunner().run()` ([src/penguin/manager.py:156-224]()):

1. Load and validate configuration with patches applied using `load_config` ([src/penguin/penguin_config/__init__.py:194]()).
2. Generate or retrieve cached QCOW2 image via `make_image()` ([src/penguin/gen_image.py:119]()).
3. Initialize plugins via the plugin manager.
4. Build QEMU arguments and execute via subprocess management.

**Sources:** [src/penguin/manager.py:156-224](), [src/penguin/penguin_config/__init__.py:194](), [src/penguin/gen_image.py:119]()

### Score Calculation

The `calculate_score()` function ([src/penguin/manager.py:41-153]()) computes multi-dimensional fitness from output files:

| Metric | Source File | Description |
|--------|-------------|-------------|
| `execs` | `health_final.yaml` | Number of process executions (`nexecs`) |
| `bound_sockets` | `health_final.yaml` | Network sockets bound (`nbound_sockets`) |
| `devices_accessed` | `health_final.yaml` | Unique device files accessed (`nuniquedevs`) |
| `processes_run` | `coverage.csv` | Unique processes executed |
| `modules_loaded` | `coverage.csv` | Kernel modules loaded |
| `blocks_covered` | `coverage.csv` | Code blocks covered (module/offset pairs) |
| `script_lines_covered` | `shell_cov.csv` | Init script lines executed |
| `nopanic` | `console.log` | Binary: 1 if no "Kernel panic" found |
| `blocked_signals` | `core_config.yaml` | Negative count of signals blocked |

**Sources:** [src/penguin/manager.py:28-153](), [src/penguin/patch_minimizer.py:312-316]()

## Graph-Based Search

### ConfigurationGraph Structure

`ConfigurationGraph` ([src/penguin/graphs.py:170-224]()) maintains a directed graph using NetworkX with four edge types: CC (Configuration→Configuration), CF (Configuration→Failure), FM (Failure→Mitigation), and MC (Mitigation→Configuration).

```mermaid
graph TD
    Base["Configuration<br/>baseline<br/>run=True, health=1000"]
    InitFail["Failure<br/>missing init"]
    InitMit1["Mitigation<br/>init=/sbin/init"]
    Config1["Configuration<br/>init=/sbin/init<br/>run=True, health=5200"]
    Fail1["Failure<br/>missing /dev/mtd0"]
    Mit1["Mitigation<br/>add pseudofile"]
    NewConfig["Configuration<br/>with mtd0<br/>run=False"]
    
    Base -->|"CF"| InitFail
    InitFail -->|"FM<br/>weight=4200"| InitMit1
    InitMit1 -->|"MC"| Config1
    Base -->|"CC"| Config1
    
    Config1 -->|"CF"| Fail1
    Fail1 -->|"FM"| Mit1
    Mit1 -->|"MC"| NewConfig
    Config1 -->|"CC"| NewConfig
```

**Diagram: ConfigurationGraph Structure with Edge Weights**

**Sources:** [src/penguin/graphs.py:170-224](), [src/penguin/graphs.py:305-431]()

### Weight Learning and Selection

The graph learns edge weights from observed health scores. Selection of the next configuration uses `calculate_expected_config_health()` ([src/penguin/graphs.py:1078-1160]()), factoring in learned `fm_weight`, `global_mitigation_weight` ([src/penguin/graphs.py:13-40]()), and bonuses for new failures or exclusive configurations.

**Sources:** [src/penguin/graphs.py:1078-1160](), [src/penguin/graphs.py:13-40]()

## Patch Search with Multi-Armed Bandit

### MABWeightedSet Implementation

`MABWeightedSet` ([src/penguin/search_utils.py:10-32]()) models patch selection using Thompson Sampling with a Beta distribution. Each solution tracks `alpha` (success) and `beta` (failure) parameters ([src/penguin/search_utils.py:70-76]()).

### Selection and Updates

`probabilistic_mitigation_selection()` ([src/penguin/search_utils.py:78-129]()) selects solutions probabilistically. After a run, `report_result()` ([src/penguin/search_utils.py:166-202]()) updates parameters based on whether the final score exceeded the `observed_scores` average.

**Sources:** [src/penguin/search_utils.py:10-202]()

## Genetic Algorithm Search

### Chromosome and Gene Pool

A `ConfigChromosome` ([src/penguin/genetic.py:333-398]()) is a set of `MitigationPatch` genes. The `GenePool` ([src/penguin/genetic.py:287-331]()) tracks all discovered mitigations categorized by the failure they address.

### Genetic Operators

`ga_search` ([src/penguin/genetic.py:38-197]()) implements the evolution loop:
- **Selection**: Rank-based selection of parent configurations ([src/penguin/genetic.py:588-626]()).
- **Crossover**: Mixing genes from two parents to create children ([src/penguin/genetic.py:628-678]()).
- **Mutation**: Randomly replacing genes with others from the pool ([src/penguin/genetic.py:680-734]()).

**Sources:** [src/penguin/genetic.py:38-734]()

## Patch Minimizer

### Minimization Strategies

`PatchMinimizer` ([src/penguin/patch_minimizer.py:35-116]()) reduces a working configuration to its minimal necessary components. It supports binary search ([src/penguin/patch_minimizer.py:700-739]()) and exhaustive search ([src/penguin/patch_minimizer.py:741-763]()) modes.

### Verification Targets

Minimization is guided by `minimization_target` ([src/penguin/patch_minimizer.py:32]()), verifying viability through methods like `verify_www_started` ([src/penguin/patch_minimizer.py:418]()) or `verify_coverage` ([src/penguin/patch_minimizer.py:473]()).

**Sources:** [src/penguin/patch_minimizer.py:32-763]()

---

# Page: Graph-Based Search

# Graph-Based Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/penguin/genetic.py](src/penguin/genetic.py)
- [src/penguin/graph_search.py](src/penguin/graph_search.py)
- [src/penguin/graphs.py](src/penguin/graphs.py)
- [src/penguin/patch_minimizer.py](src/penguin/patch_minimizer.py)
- [src/penguin/patch_search.py](src/penguin/patch_search.py)
- [src/penguin/search_utils.py](src/penguin/search_utils.py)

</details>



Graph-Based Search is an automatic configuration exploration strategy that builds a directed graph of configurations, failures, and mitigations. The system learns edge weights based on observed health scores and uses these weights to guide exploration toward optimal configurations. This approach systematically discovers and mitigates failures through iterative execution cycles, with support for parallel exploration across multiple worker threads.

For patch-level optimization using Multi-Armed Bandit algorithms, see [6.3 Patch Search and Minimization](). For evolutionary approaches, see [6.2 Genetic Algorithm Search](). For multi-dimensional evaluation metrics, see [6.4 Scoring and Fitness Metrics]().

## Graph Structure

The graph consists of three node types and four edge types that form a Configuration→Failure→Mitigation→Configuration exploration cycle.

### Node Types

| Node Class | Purpose | Key Properties |
|------------|---------|----------------|
| `Configuration` | Represents a specific configuration to test | `run`, `health_score`, `run_idx`, `exclusive`, `dependencies` |
| `Failure` | Represents an observed failure from running a configuration | `type`, `info`, `patch_name` |
| `Mitigation` | Represents a potential fix for a failure | `type`, `info`, `exclusive`, `patch`, `failure_name` |

All nodes inherit from `GraphNode` [src/penguin/graphs.py:43-104](), which provides:
- `gid`: Globally unique UUID identifier [src/penguin/graphs.py:49-49]()
- `friendly_name`: Human-readable name [src/penguin/graphs.py:50-50]()
- `info`: Dictionary storing node-specific data [src/penguin/graphs.py:51-51]()
- Custom `__eq__` and `__hash__` implementations for graph deduplication [src/penguin/graphs.py:57-66]()

```mermaid
graph TB
    subgraph "Node Classes"
        GraphNode["GraphNode<br/>(Base Class)<br/>gid: UUID<br/>friendly_name: str<br/>info: dict"]
        Configuration["Configuration<br/>run: bool<br/>health_score: float<br/>run_idx: int<br/>exclusive: str?<br/>dependencies: Set"]
        Failure["Failure<br/>type: str<br/>patch_name: str"]
        Mitigation["Mitigation<br/>exclusive: str?<br/>patch: dict<br/>failure_name: str"]
    end
    
    GraphNode --> Configuration
    GraphNode --> Failure
    GraphNode --> Mitigation
```

**Sources**: [src/penguin/graphs.py:43-168]()

### Edge Types and Properties

The `ConfigurationGraph` class enforces strict typing for edges between nodes:

| Edge Type | From | To | Properties | Purpose |
|-----------|------|----|-----------|------------|
| CF | Configuration | Failure | `weight`, `unknown` | Records that a config produced a failure |
| FM | Failure | Mitigation | `weight`, `unknown`, `weights` (list) | Links failure to potential fix, accumulates weight history |
| MC | Mitigation | Configuration | `weight`, `unknown` | Creates new config from mitigation |
| CC | Configuration | Configuration | `weight`, `unknown`, `delta` | Direct parent-child relationship with config diff |

Edge types are validated at insertion time in `add_edge` [src/penguin/graphs.py:226-237]():

```mermaid
graph LR
    Config1["Configuration<br/>(parent)"]
    Failure1["Failure"]
    Mitigation1["Mitigation"]
    Config2["Configuration<br/>(child)"]
    
    Config1 -->|"CF<br/>weight=1.0<br/>unknown=false"| Failure1
    Failure1 -->|"FM<br/>weight=avg(deltas)<br/>weights=[...]"| Mitigation1
    Mitigation1 -->|"MC<br/>weight=1.0"| Config2
    Config1 -.->|"CC<br/>delta='key:old->new'"| Config2
```

**Sources**: [src/penguin/graphs.py:202-237](), [src/penguin/graphs.py:433-465]()

### Graph Construction and Deduplication

The `ConfigurationGraph` class [src/penguin/graphs.py:170-176]() uses a NetworkX `DiGraph` internally and enforces node uniqueness. When adding nodes, existing nodes with identical properties are reused via `get_existing_node` [src/penguin/graphs.py:1017-1023]():

```mermaid
graph TB
    AddNode["add_node(node)"]
    CheckExists{"get_existing_node(node)<br/>!= None?"}
    RaiseError["Raise ValueError:<br/>'Refusing to replace'"]
    CheckGID{"graph.has_node<br/>(node.gid)?"}
    RaiseError2["Raise ValueError:<br/>'Node already exists'"]
    InsertNode["graph.add_node<br/>(node.gid, object=node)"]
    
    AddNode --> CheckExists
    CheckExists -->|"Yes"| RaiseError
    CheckExists -->|"No"| CheckGID
    CheckGID -->|"Yes"| RaiseError2
    CheckGID -->|"No"| InsertNode
```

**Sources**: [src/penguin/graphs.py:177-193](), [src/penguin/graphs.py:1003-1023]()

## Weight Learning and Edge Updates

The graph learns from execution results by updating edge weights based on health score deltas. This enables the system to prioritize configurations and mitigations that have historically improved health scores.

### Weight Update Mechanism

When a configuration completes execution, `report_config_run()` [src/penguin/graphs.py:305-352]() performs two weight updates:

1. **CC Edge (parent config → child config)**: Direct weight assignment based on child's health score [src/penguin/graphs.py:328-328]().
2. **FM Edge (parent failure → parent mitigation)**: Accumulates health deltas and updates weight to running average [src/penguin/graphs.py:344-350]().

```mermaid
sequenceDiagram
    participant Run as "PandaRunner"
    participant Graph as "ConfigurationGraph"
    participant CCEdge as "CC Edge<br/>(parent->child)"
    participant FMEdge as "FM Edge<br/>(failure->mitigation)"
    
    Run->>Graph: "report_config_run(config, health_score)"
    Graph->>Graph: "config.run = True<br/>config.health_score = health_score"
    Graph->>Graph: "parent_cc = get_parent_config(config)"
    Graph->>CCEdge: "set_cc_edge_weight(parent_cc, config, health_score)"
    CCEdge->>CCEdge: "edge['weight'] = health_score"
    Graph->>Graph: "parent_fail = get_parent_failure(config)"
    Graph->>Graph: "parent_mit = get_parent_mitigation(config)"
    Graph->>Graph: "health_delta = health_score - parent_cc.health_score"
    Graph->>FMEdge: "edge['weights'].append(health_delta)"
    Graph->>FMEdge: "edge['weight'] = avg(edge['weights'])"
    Graph->>FMEdge: "edge['unknown'] = False"
```

**Sources**: [src/penguin/graphs.py:305-352](), [src/penguin/graphs.py:398-431]()

### Expected Health Score Calculation

For unexplored configurations, the system estimates expected health using `calculate_expected_config_health()` [src/penguin/graphs.py:1078-1160]():

**Formula**: `expected = parent_health + mitigation_weight + global_weight + mitigation_info_weight + bonuses`

**Bonuses**:
- **+500**: New failure bonus - if this config mitigates a failure no ancestor had [src/penguin/graphs.py:1145-1150]().
- **+100**: Exclusive config bonus - for first-time learning configs [src/penguin/graphs.py:1152-1155]().
- **+mitigation.info['weight']**: Plugin-specified mitigation ranking [src/penguin/graphs.py:1141-1143]().

```mermaid
graph TB
    CalcExpected["calculate_expected_config_health(cc)"]
    GetParent["parent_cc = get_parent_config(cc)"]
    IsRoot{"parent_cc<br/>== None?"}
    ReturnScore["return cc.health_score"]
    GetFail["parent_fail = get_parent_failure(cc)"]
    GetMit["parent_mit = get_parent_mitigation(cc)"]
    GetWeight["mitigation_weight = graph[parent_fail][parent_mit]['weight']"]
    CalcBase["expected = parent_cc.health_score<br/>+ mitigation_weight<br/>+ global_weight(parent_mit.type)"]
    AddInfo{"parent_mit.info<br/>has 'weight'?"}
    AddInfoWeight["expected += parent_mit.info['weight']"]
    CheckNew["Check if failure is new<br/>(no grandparent has this failure)"]
    AddNewBonus["expected += 500"]
    CheckExclusive{"cc.exclusive<br/>&& !cc.run?"}
    AddExclusiveBonus["expected += 100"]
    Return["return expected"]
    
    CalcExpected --> GetParent
    GetParent --> IsRoot
    IsRoot -->|"Yes"| ReturnScore
    IsRoot -->|"No"| GetFail
    GetFail --> GetMit
    GetMit --> GetWeight
    GetWeight --> CalcBase
    CalcBase --> AddInfo
    AddInfo -->|"Yes"| AddInfoWeight
    AddInfo -->|"No"| CheckNew
    AddInfoWeight --> CheckNew
    CheckNew -->|"New"| AddNewBonus
    CheckNew -->|"Not New"| CheckExclusive
    AddNewBonus --> CheckExclusive
    CheckExclusive -->|"Yes"| AddExclusiveBonus
    CheckExclusive -->|"No"| Return
    AddExclusiveBonus --> Return
```

**Sources**: [src/penguin/graphs.py:1078-1160](), [src/penguin/graphs.py:13-40]()

## Configuration Manager and Exploration Cycles

The `ConfigurationManager` class [src/penguin/graphs.py:1163-1175]() orchestrates the exploration process by maintaining the graph and coordinating with plugin providers.

### Exploration Cycle Flow

Each exploration cycle follows this pattern in `run_exploration_cycle()` [src/penguin/graphs.py:1356-1451]():

1. **Select Best Config**: Choose unexplored config with highest expected health [src/penguin/graphs.py:1364-1364]().
2. **Run Config**: Execute via `run_config_f` callback [src/penguin/graphs.py:1375-1375]().
3. **Report Results**: Update graph weights via `report_config_run()` [src/penguin/graphs.py:1376-1376]().
4. **Analyze Failures**: For each failure, call `find_mitigations_f` callback [src/penguin/graphs.py:1385-1385]().
5. **Generate New Configs**: For each mitigation, call `find_new_configs_f` callback and add to graph [src/penguin/graphs.py:1396-1396]().

```mermaid
graph TB
    Start["run_exploration_cycle()"]
    SelectBest["select_best_config()"]
    HasConfig{"config<br/>!= None?"}
    ReturnNone["return None"]
    CheckDeps["Check dependencies"]
    DepsReady{"All deps<br/>completed?"}
    MarkPending["pending_runs.add(config)"]
    RunConfig["run_config_f(config)"]
    ReportRun["report_config_run(config, health_score)"]
    LoopFailures["For each failure in failures"]
    AddFailure["Add failure node to graph<br/>Add CF edge"]
    FindMits["find_mitigations_f(failure, config)"]
    LoopMits["For each mitigation"]
    AddMit["Add mitigation node<br/>Add FM edge (unknown=exclusive)"]
    GetMits["mitigations_for(failure)"]
    LoopMits2["For each mitigation"]
    FindConfigs["find_new_configs_f(failure, mit, config)"]
    LoopConfigs["For each new_config"]
    AddDerived["add_derived_configuration<br/>(new_config, config, mitigation)"]
    RemovePending["pending_runs.remove(config)"]
    ReturnConfig["return config"]
    
    Start --> SelectBest
    SelectBest --> HasConfig
    HasConfig -->|"No"| ReturnNone
    HasConfig -->|"Yes"| CheckDeps
    CheckDeps --> DepsReady
    DepsReady -->|"No"| SelectBest
    DepsReady -->|"Yes"| MarkPending
    MarkPending --> RunConfig
    RunConfig --> ReportRun
    ReportRun --> LoopFailures
    LoopFailures --> AddFailure
    AddFailure --> FindMits
    FindMits --> LoopMits
    LoopMits --> AddMit
    AddMit --> GetMits
    GetMits --> LoopMits2
    LoopMits2 --> FindConfigs
    FindConfigs --> LoopConfigs
    LoopConfigs --> AddDerived
    AddDerived --> RemovePending
    RemovePending --> ReturnConfig
```

**Sources**: [src/penguin/graphs.py:1356-1451]()

### Configuration Selection Algorithm

The `select_best_config()` method [src/penguin/graphs.py:1407-1432]() finds the unexplored configuration with the highest expected health score while respecting dependencies:

| Step | Action | Code Reference |
|------|--------|----------------|
| 1 | Get all unexplored configs | `find_unexplored_configurations()` [src/penguin/graphs.py:903-935]() |
| 2 | Filter by pending status | Exclude `pending_runs` set [src/penguin/graphs.py:1416-1416]() |
| 3 | Filter by dependencies | Check `config.dependencies` all have `run=True` [src/penguin/graphs.py:1419-1422]() |
| 4 | Sort by expected health | `calculate_expected_config_health()` [src/penguin/graphs.py:1428-1428]() |

**Sources**: [src/penguin/graphs.py:903-935](), [src/penguin/graphs.py:1407-1432]()

### Dependency Management

Dependencies prevent premature exploration of child configurations before sibling configurations from the same parent failure have been tested. This is managed by `add_dependencies()` [src/penguin/graphs.py:354-396]():

When adding a new child config derived from parent config:
1. Identify grandparent config and parent failure [src/penguin/graphs.py:365-373]().
2. Locate "uncle" configs (siblings of parent config under same grandparent) [src/penguin/graphs.py:377-380]().
3. Filter uncles to those that are unexplored AND whose parent mitigation has no weight history [src/penguin/graphs.py:382-390]().
4. Add these uncles as dependencies of the new child config [src/penguin/graphs.py:393-394]().

**Sources**: [src/penguin/graphs.py:354-396]()

## Worker Thread Architecture

The `Worker` class [src/penguin/graph_search.py:28-56]() encapsulates the execution logic for running configurations in parallel threads.

### Worker Execution Loop

```mermaid
graph TB
    Start["Worker.run()"]
    CheckIters{"run_index < max_iters<br/>or max_iters == -1?"}
    Exit["return (exit thread)"]
    IncrementActive["active_worker_count.increment()"]
    TryCycle["Try: run_exploration_cycle()"]
    DecrementActive["Finally: active_worker_count.decrement()"]
    GotConfig{"config<br/>!= None?"}
    Sleep["time.sleep(1)"]
    CheckAllIdle{"active_worker_count<br/>== 0?"}
    LogExit["logger.info('All workers waiting')"]
    
    Start --> CheckIters
    CheckIters -->|"No"| Exit
    CheckIters -->|"Yes"| IncrementActive
    IncrementActive --> TryCycle
    TryCycle --> DecrementActive
    DecrementActive --> GotConfig
    GotConfig -->|"Yes"| CheckIters
    GotConfig -->|"No"| Sleep
    Sleep --> CheckAllIdle
    CheckAllIdle -->|"Yes"| LogExit
    CheckAllIdle -->|"No"| CheckIters
    LogExit --> Exit
```

**Sources**: [src/penguin/graph_search.py:57-78]()

### Configuration Execution and Failure Analysis

The `run_config_f()` method [src/penguin/graph_search.py:139-183]() executes the configuration and performs post-run analysis:

**Execution Steps**:
1. Create run directory: `{run_base}/{run_index}/` [src/penguin/graph_search.py:144-148]().
2. Generate `config.yaml` combining node info with global state [src/penguin/graph_search.py:151-153]().
3. Execute via `PandaRunner().run()` [src/penguin/graph_search.py:158-159]().
4. Calculate scores via `calculate_score(output_dir)` [src/penguin/graph_search.py:193-193]().
5. Analyze failures via plugin providers [src/penguin/graph_search.py:220-220]().

**Sources**: [src/penguin/graph_search.py:139-298]()

## Integration with Plugin System

The graph search relies on plugin-provided analysis to identify failures and generate mitigations.

### Mitigation Provider Interface

Plugins register as mitigation providers by implementing these methods, accessed via `get_mitigation_providers()` [src/penguin/utils.py:185-214]():

| Method | Purpose | Code Reference |
|--------|---------|----------------|
| `parse_failures(output_dir)` | Identify failures from run output | [src/penguin/graph_search.py:350-350]() |
| `get_potential_mitigations(config, failure)` | Suggest fixes for a failure | [src/penguin/graph_search.py:130-130]() |
| `implement_mitigation(config, failure, mitigation)` | Apply mitigation to create new config | [src/penguin/graph_search.py:98-100]() |

```mermaid
graph TB
    Worker["Worker Thread"]
    GetProviders["get_mitigation_providers(config.info)"]
    
    subgraph "Plugin Providers"
        Pseudofiles["Pseudofiles Plugin"]
        Env["Env Plugin"]
        Interfaces["Interfaces Plugin"]
        Core["Core Plugin"]
    end
    
    subgraph "Provider Methods"
        Parse["parse_failures(output_dir)"]
        GetMits["get_potential_mitigations(config, failure)"]
        Implement["implement_mitigation(config, failure, mitigation)"]
    end
    
    Worker --> GetProviders
    GetProviders --> Pseudofiles
    GetProviders --> Env
    GetProviders --> Interfaces
    GetProviders --> Core
    
    Pseudofiles --> Parse
    Pseudofiles --> GetMits
    Pseudofiles --> Implement
    
    Parse -.-> Failure["Failure Objects"]
    GetMits -.-> Mitigation["Mitigation Objects"]
    Implement -.-> Configuration["Configuration Objects"]
```

**Sources**: [src/penguin/utils.py:185-214](), [src/penguin/graph_search.py:86-137]()

### Initialization Handling

The graph search has special logic to handle initialization binary selection [src/penguin/graph_search.py:428-487](). When no `igloo_init` is set in the base config:

1. Load potential init binaries from `static/InitFinder.yaml` [src/penguin/graph_search.py:438-439]().
2. Create fake `Failure("init", "init")` node [src/penguin/graph_search.py:452-452]().
3. For each potential init binary, create a mitigation and derived configuration [src/penguin/graph_search.py:456-483]().

**Sources**: [src/penguin/graph_search.py:428-487](), [src/penguin/common.py:256-264]()

## Multi-Threaded Execution

The `graph_search()` entrypoint [src/penguin/graph_search.py:517-609]() supports parallel exploration with multiple worker threads sharing a single `ConfigurationManager`:

**Thread Safety**:
- `ConfigurationGraph` uses `RLock` for all graph operations [src/penguin/graphs.py:172-172]().
- `ConfigurationManager` uses `Lock` for `pending_runs` set access [src/penguin/graphs.py:1200-1200]().
- `AtomicCounter` provides thread-safe increment for `run_index` [src/penguin/utils.py:26-36]().

```mermaid
graph TB
    Main["graph_search() entrypoint"]
    CreateManager["ConfigurationManager(base_config)"]
    AddInits["add_init_options_to_graph()"]
    CreateWorkers["Create Worker instances"]
    SpawnThreads["Spawn Thread for each Worker"]
    
    subgraph "Thread 0"
        W0["Worker.run()"]
        Cycle0["run_exploration_cycle()"]
        W0 --> Cycle0
        Cycle0 --> W0
    end
    
    subgraph "Thread 1"
        W1["Worker.run()"]
        Cycle1["run_exploration_cycle()"]
        W1 --> Cycle1
        Cycle1 --> W1
    end
    
    SharedState["Shared State:<br/>ConfigurationManager<br/>AtomicCounter run_index<br/>AtomicCounter active_worker_count"]
    
    Main --> CreateManager
    CreateManager --> AddInits
    AddInits --> CreateWorkers
    CreateWorkers --> SpawnThreads
    SpawnThreads --> W0
    SpawnThreads --> W1
    
    W0 -.-> SharedState
    W1 -.-> SharedState
```

**Sources**: [src/penguin/graph_search.py:517-609](), [src/penguin/graphs.py:172](), [src/penguin/graphs.py:1200]()

## Graph Visualization and Export

The `ConfigurationGraph` class provides methods for exporting the graph structure.

| Method | Output | Purpose |
|--------|--------|---------|
| `create_html(file_path)` | Interactive HTML with pyvis | Navigate full graph in browser [src/penguin/graphs.py:632-720]() |
| `save_graph(file_path)` | Pickled NetworkX graph | Save/restore graph state [src/penguin/graphs.py:592-595]() |
| `stringify_state()` | Text hierarchy | Human-readable run summary [src/penguin/graphs.py:1025-1076]() |

**Sources**: [src/penguin/graphs.py:592-720](), [src/penguin/graphs.py:1025-1076]()

---

# Page: Genetic Algorithm Search

# Genetic Algorithm Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/penguin/genetic.py](src/penguin/genetic.py)
- [src/penguin/graph_search.py](src/penguin/graph_search.py)
- [src/penguin/patch_minimizer.py](src/penguin/patch_minimizer.py)
- [src/penguin/patch_search.py](src/penguin/patch_search.py)
- [src/penguin/search_utils.py](src/penguin/search_utils.py)

</details>



## Purpose and Scope

This page documents the genetic algorithm-based configuration exploration system in Penguin. This search strategy treats firmware configurations as evolving populations, using biological metaphors (chromosomes, genes, alleles) to iteratively discover optimal configurations that maximize firmware health scores.

For information about the alternative graph-based search strategy, see [Graph-Based Search](#6.1). For details on patch minimization, see [Patch Search and Minimization](#6.3). For information about how fitness is calculated, see [Scoring and Fitness Metrics](#6.4).

**Sources:** [src/penguin/genetic.py:1-35](), [src/penguin/patch_search.py:14-124]()

---

## Overview

The genetic algorithm search (`ga_search`) implements an evolutionary optimization strategy where:

- **Configurations are chromosomes**: Each firmware configuration is represented as a chromosome composed of genes [src/penguin/genetic.py:30-31]().
- **Failures map to genes**: Each type of failure (missing pseudofile, library symbol, network interface, etc.) corresponds to a gene [src/penguin/genetic.py:32-32]().
- **Mitigations are alleles**: Different ways to address a failure are alternative alleles for that gene [src/penguin/genetic.py:33-33]().
- **Fitness is health score**: The sum of execution metrics (processes, sockets, coverage) determines fitness [src/penguin/genetic.py:34-34]().

The algorithm starts with a base configuration, runs it to identify failures, and then evolves a population of configurations through selection, crossover, and mutation operations to maximize the overall fitness score [src/penguin/genetic.py:63-196]().

**Sources:** [src/penguin/genetic.py:26-36](), [src/penguin/manager.py:41-145]()

---

## Data Structure Architecture

### Core Classes and Relationships

```mermaid
classDiagram
    class ConfigChromosome {
        +frozenset~MitigationPatch~ genes
        +int hash
        +__init__(parent, new_gene)
        +to_dict() dict
        +get_mitigation(failure_name) MitigationPatch
        +mitigations_to_str() str
    }
    
    class MitigationPatch {
        +str failure_name
        +frozenset patch
    }
    
    class MitigationAlleleSet {
        +str failure_name
        +frozenset mitigations
    }
    
    class GenePool {
        +dict genes
        +update(new_gene)
        +get_mitigations(failure) frozenset
        +failure_to_genename(failure) str
        +get_names() keys
    }
    
    class ConfigPopulation {
        +set~ConfigChromosome~ chromosomes
        +GenePool pool
        +dict fitnesses
        +list parents
        +AtomicCounter run_index
        +extend_genome(parent, new_gene)
        +run_configs(nthreads, chromosomes)
        +selection(nparents)
        +crossover(p1_prob)
        +mutation(nmuts)
        +record_fitness(config, fitness)
    }
    
    ConfigChromosome "1" --o "*" MitigationPatch : contains
    GenePool "1" --o "*" MitigationAlleleSet : stores
    ConfigPopulation "1" --o "*" ConfigChromosome : manages
    ConfigPopulation "1" --> "1" GenePool : uses
```

**Diagram: Class Structure of Genetic Algorithm Components**

This diagram shows how genetic algorithm components relate. `ConfigChromosome` represents individual configurations containing genes (`MitigationPatch` objects) [src/penguin/genetic.py:333-398](). `GenePool` maintains the universe of possible alleles for each gene [src/penguin/genetic.py:287-331](). `ConfigPopulation` orchestrates the entire evolutionary process [src/penguin/genetic.py:400-420]().

**Sources:** [src/penguin/genetic.py:268-285](), [src/penguin/genetic.py:287-331](), [src/penguin/genetic.py:333-398](), [src/penguin/genetic.py:400-420]()

---

## Genetic Algorithm Execution Flow

### Main Algorithm Loop

```mermaid
flowchart TD
    Start["ga_search()"] --> Init["Initialize ConfigPopulation<br/>with base_config"]
    Init --> CreateInitGene["create_init_gene()<br/>Generate init options gene"]
    CreateInitGene --> ExtendGenome["population.extend_genome()<br/>Add init chromosomes"]
    ExtendGenome --> GenLoop{"generation < max_iters?"}
    
    GenLoop -->|Yes| RunConfigs["population.run_configs()<br/>Execute all chromosomes<br/>in parallel"]
    RunConfigs --> AnalyzeResults["Analyze results:<br/>record_fitness()<br/>extract failures"]
    AnalyzeResults --> FindMits["find_mitigations()<br/>Get mitigations for failures"]
    FindMits --> LearnExclusive["Run learning configs<br/>for exclusive mitigations"]
    LearnExclusive --> UpdatePool["Update GenePool<br/>with new mitigations"]
    UpdatePool --> Selection["selection(pop_size/2)<br/>Choose parents"]
    Selection --> Crossover["crossover(0.5)<br/>Breed children"]
    Crossover --> Mutation["mutation(nmuts)<br/>Introduce diversity"]
    Mutation --> Increment["generation++"]
    Increment --> GenLoop
    
    GenLoop -->|No| FindBest["Find best configuration<br/>by fitness score"]
    FindBest --> WriteBest["Write best.txt<br/>and finished.txt"]
    
    style RunConfigs fill:#f9f9f9
    style Selection fill:#f9f9f9
    style Crossover fill:#f9f9f9
    style Mutation fill:#f9f9f9
```

**Diagram: Genetic Algorithm Generation Loop**

The algorithm iterates through generations, running configurations in parallel using `ThreadPoolExecutor` [src/penguin/genetic.py:431-495](), analyzing failures to discover new mitigations (genes) [src/penguin/genetic.py:90-130](), and then applying genetic operators (selection, crossover, mutation) to evolve the population [src/penguin/genetic.py:588-734]().

**Sources:** [src/penguin/genetic.py:38-196](), [src/penguin/genetic.py:431-495]()

---

### Chromosome Construction and Evolution

```mermaid
flowchart LR
    subgraph "Gene Pool"
        Gene1["init gene<br/>{init1.yaml, init2.yaml}"]
        Gene2["pseudofile gene<br/>{pf_mit1.yaml, pf_mit2.yaml}"]
        Gene3["library gene<br/>{lib_mit1.yaml}"]
    end
    
    subgraph "Parent Chromosomes"
        P1["Parent 1<br/>genes: {init1, pf_mit1, lib_mit1}"]
        P2["Parent 2<br/>genes: {init2, pf_mit2, lib_mit1}"]
    end
    
    subgraph "Genetic Operators"
        direction TB
        Cross["Crossover<br/>Mix parent genes"]
        Mut["Mutation<br/>Replace random gene<br/>with different allele"]
    end
    
    subgraph "Child Chromosome"
        C1["Child<br/>genes: {init1, pf_mit2, lib_mit1}"]
    end
    
    Gene1 --> P1
    Gene2 --> P1
    Gene3 --> P1
    Gene1 --> P2
    Gene2 --> P2
    Gene3 --> P2
    
    P1 --> Cross
    P2 --> Cross
    Cross --> Mut
    Mut --> C1
```

**Diagram: Chromosome Construction Through Genetic Operators**

Chromosomes are constructed by selecting one allele (mitigation) for each gene (failure type) [src/penguin/genetic.py:333-350](). Crossover combines genes from two parents [src/penguin/genetic.py:628-678](), while mutation randomly replaces alleles to introduce diversity [src/penguin/genetic.py:680-734]().

**Sources:** [src/penguin/genetic.py:628-678](), [src/penguin/genetic.py:680-734]()

---

## Key Components

### ConfigChromosome Class

The `ConfigChromosome` class represents a single configuration as a genetic chromosome. Each chromosome is an immutable collection of `MitigationPatch` objects (genes), where each patch addresses a specific failure type [src/penguin/genetic.py:333-335]().

**Key Methods:**

| Method | Purpose | Returns |
|--------|---------|---------|
| `__init__(parent, new_gene)` | Create chromosome from parent + new gene [src/penguin/genetic.py:341-350]() | `ConfigChromosome` |
| `to_dict()` | Convert genes to configuration dict [src/penguin/genetic.py:352-359]() | `dict` |
| `get_mitigation(failure_name)` | Retrieve gene for specific failure [src/penguin/genetic.py:374-378]() | `MitigationPatch` or `None` |
| `mitigations_to_str()` | Human-readable representation [src/penguin/genetic.py:380-386]() | `str` |

The hash of the gene frozenset serves as a unique identifier, cached in `self.hash` for efficient lookup and deduplication [src/penguin/genetic.py:362-364]().

**Sources:** [src/penguin/genetic.py:333-398]()

---

### GenePool Class

The `GenePool` maintains the universe of discovered mitigations, organizing them by failure type [src/penguin/genetic.py:287-290]():

```python
# Internal structure:
self.genes = {
    "pseudofile_/dev/mtd0": frozenset([patch1, patch2, ...]),
    "library_nvram_get": frozenset([patch3, patch4, ...]),
    "init": frozenset([init_patch1, init_patch2, ...])
}
```

**Key Operations:**

- `update(new_gene)`: Add new mitigation to pool, maintaining separate allele sets per failure [src/penguin/genetic.py:302-311]().
- `get_mitigations(failure)`: Retrieve all known mitigations for a failure type [src/penguin/genetic.py:313-317]().
- `failure_to_genename(failure)`: Convert `Failure` object to gene name string [src/penguin/genetic.py:319-328]().

**Sources:** [src/penguin/genetic.py:287-331]()

---

### ConfigPopulation Class

`ConfigPopulation` orchestrates the entire evolutionary process, extending the base `ConfigSearch` class [src/penguin/genetic.py:400]():

**State Management:**

```python
self.chromosomes = set()           # Current population
self.attempted_configs = set()     # Prevent re-running configs
self.pool = GenePool()             # All known mitigations
self.fitnesses = dict()            # config.hash -> fitness score
self.parents = []                  # Selected for breeding
```

**Critical Parameters:**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `pop_size` | 8 | Population size per generation [src/penguin/genetic.py:403]() |
| `nelites` | 1 | Number of top configs preserved unchanged [src/penguin/genetic.py:408]() |
| `nmuts` | 1 | Mutations per chromosome during mutation phase [src/penguin/genetic.py:410]() |
| `timeout` | 300s | Execution timeout per configuration [src/penguin/genetic.py:405]() |

**Sources:** [src/penguin/genetic.py:400-420]()

---

## Genetic Operators

### Selection Strategy

The `selection(nparents)` method implements **ranked-based selection** with elitism [src/penguin/genetic.py:588-590]():

1. **Sort chromosomes** by fitness (higher fitness = better) [src/penguin/genetic.py:592-595]().
2. **Calculate selection probabilities** using ranked weighting [src/penguin/genetic.py:603-608]():
   ```
   P(rank_i) = (i+1) / (n*(n+1)/2)
   ```
3. **Always preserve top `nelites` chromosomes** [src/penguin/genetic.py:597-601]().
4. **Stochastically select remaining parents** based on probability distribution [src/penguin/genetic.py:614-624]().

**Sources:** [src/penguin/genetic.py:588-626]()

---

### Crossover Operation

The `crossover(p1_prob=0.5)` method breeds new children from parent pairs [src/penguin/genetic.py:628]():

**Algorithm:**
1. Elites pass through unmodified to next generation [src/penguin/genetic.py:633-636]().
2. For each pair of remaining parents [src/penguin/genetic.py:643-645]():
   For each gene in gene pool:
     - With probability `p1_prob`: take allele from parent 1 [src/penguin/genetic.py:656-658]().
     - Otherwise: take allele from parent 2 [src/penguin/genetic.py:659-661]().
3. Add child if unique and has all required genes [src/penguin/genetic.py:672-678]().

**Sources:** [src/penguin/genetic.py:628-678]()

---

### Mutation Operation

The `mutation(nmuts=1)` method introduces diversity by modifying chromosomes [src/penguin/genetic.py:680]():

**Algorithm:**
1. While population < `pop_size` [src/penguin/genetic.py:685]():
   a. Select random parent chromosome [src/penguin/genetic.py:686-687]().
   b. For `i` in range(`nmuts`) [src/penguin/genetic.py:706]():
      - Select random gene [src/penguin/genetic.py:708]().
      - Replace its allele with different option from pool [src/penguin/genetic.py:710-720]().
   c. Add mutated child if unique and not previously tried [src/penguin/genetic.py:726-734]().

**Sources:** [src/penguin/genetic.py:680-734]()

---

## Parallel Execution Architecture

### Thread Worker Pattern

The `run_configs()` method executes configurations in parallel using `ThreadPoolExecutor` [src/penguin/genetic.py:431-433]():

```mermaid
flowchart TD
    Main["ConfigPopulation.run_configs()"] --> CreateQueue["create_work_queue()<br/>Add chromosomes tasks"]
    CreateQueue --> SpawnWorkers["Spawn ThreadPoolExecutor<br/>with nthreads workers"]
    
    SpawnWorkers --> W1["Worker 1:<br/>run_worker()"]
    SpawnWorkers --> W2["Worker 2:<br/>run_worker()"]
    
    W1 --> Loop1["Loop: work_queue.get()"]
    W2 --> Loop2["Loop: work_queue.get()"]
    
    Loop1 --> Run1["run_config()<br/>Execute via PandaRunner"]
    Loop2 --> Run2["run_config()<br/>Execute via PandaRunner"]
    
    Run1 --> Store1["Store results<br/>with RLock"]
    Run2 --> Store2["Store results<br/>with RLock"]
    
    Main --> Join["work_queue.join()"]
    Join --> Return["Return results dict"]
```

**Diagram: Parallel Configuration Execution with Thread Workers**

Multiple worker threads concurrently execute configurations, using a shared work queue and synchronized result storage with `RLock` for thread safety [src/penguin/genetic.py:440-495]().

**Sources:** [src/penguin/genetic.py:431-495]()

---

### Configuration Execution Flow

Individual configuration runs follow this sequence within `run_config()` [src/penguin/genetic.py:515]():

```mermaid
sequenceDiagram
    participant Worker as Worker Thread
    participant Config as ConfigChromosome
    participant FS as Filesystem
    participant PR as PandaRunner
    participant Score as calculate_score
    
    Worker->>Config: get_full_config(config)
    Worker->>FS: dump_config() to run_dir/config.yaml
    Worker->>PR: PandaRunner().run(conf_yaml, ...)
    PR-->>Worker: Execution complete
    Worker->>Score: calculate_score(out_dir)
    Score-->>Worker: scores dict
    Worker->>Worker: analyze_failures(run_dir)
```

**Diagram: Single Configuration Execution Sequence**

Each configuration is dumped to disk, executed via `PandaRunner`, scored, and analyzed for failures [src/penguin/genetic.py:515-572](). Results are cached in `self.fitnesses` to avoid duplicate runs [src/penguin/genetic.py:574-583]().

**Sources:** [src/penguin/genetic.py:515-572](), [src/penguin/manager.py:41-145]()

---

## Integration with Failure Analysis

### Learning from Exclusive Mitigations

Some mitigations require exclusive execution to gather additional information. The algorithm handles these specially [src/penguin/genetic.py:93-105]():

**Process:**
1. **Detect exclusive mitigations** during normal run failure analysis [src/penguin/genetic.py:93-94]().
2. **Create learning configurations** that apply only the exclusive mitigation [src/penguin/genetic.py:96-102]().
3. **Run learning configs in parallel** to gather specialized failure data [src/penguin/genetic.py:111]().
4. **Extract new mitigations** from learning results [src/penguin/genetic.py:123-130]().

**Sources:** [src/penguin/genetic.py:90-130](), [src/penguin/search_utils.py:45-60]()

---

### Initialization and Gene Creation

The algorithm starts by creating a special gene for init binary selection via `create_init_gene()` [src/penguin/genetic.py:199]():

**Logic:**
1. Check if `base_config["env"]["igloo_init"]` is set [src/penguin/genetic.py:204-205]().
2. If unset, load init options from `InitFinder.yaml` [src/penguin/genetic.py:210-211]().
3. For each init option, create a patch file and add to the `MitigationAlleleSet` [src/penguin/genetic.py:218-245]().

**Sources:** [src/penguin/genetic.py:199-248]()

---

## Fitness Tracking and Scoring

### Fitness Score Management

The `ConfigPopulation` maintains fitness scores to avoid redundant executions [src/penguin/genetic.py:574-575]().

**Fitness Calculation:**
Fitness is the sum of all score components from `calculate_score()` [src/penguin/manager.py:41-145]():
- `execs`: Number of binaries executed.
- `bound_sockets`: Network sockets bound.
- `devices_accessed`: Unique pseudofiles accessed.
- `processes_run`: Distinct process names.
- `blocks_covered`: Instruction coverage.
- `nopanic`: 1 if no kernel panic, else 0.

**Sources:** [src/penguin/genetic.py:574-583](), [src/penguin/manager.py:41-145]()

---

## Implementation Notes

### Immutability and Hashing

`ConfigChromosome` uses `frozenset` for genes to ensure [src/penguin/genetic.py:345-348]():
1. **Immutability**: Chromosomes cannot be modified after creation.
2. **Hashability**: Efficient deduplication via `config.hash` [src/penguin/genetic.py:362-364]().

**Hash Calculation:**
```python
self.hash = hash(self.genes) & (1 << sys.hash_info.width) - 1
```
The bitwise AND ensures a positive integer hash for consistent indexing [src/penguin/genetic.py:364]().

**Sources:** [src/penguin/genetic.py:362-364]()

---

# Page: Patch Search and Minimization

# Patch Search and Minimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/penguin/genetic.py](src/penguin/genetic.py)
- [src/penguin/graph_search.py](src/penguin/graph_search.py)
- [src/penguin/patch_minimizer.py](src/penguin/patch_minimizer.py)
- [src/penguin/patch_search.py](src/penguin/patch_search.py)
- [src/penguin/search_utils.py](src/penguin/search_utils.py)

</details>



This page covers two distinct configuration optimization strategies: **Patch Search** and **Patch Minimization**. Patch Search uses a Multi-Armed Bandit algorithm with Thompson Sampling to probabilistically explore patch combinations and learn which patches address which failures. Patch Minimization takes a working configuration and removes unnecessary patches while maintaining desired functionality, using either binary search or exhaustive testing.

Both strategies complement the graph-based and genetic algorithm approaches ([Graph-Based Search](#6.1), [Genetic Algorithm Search](#6.2)) by providing different trade-offs between exploration efficiency and convergence guarantees.

## Multi-Armed Bandit Patch Search

### Overview

The `PatchSearch` class in [src/penguin/patch_search.py:14-118]() implements a probabilistic patch selection strategy using the Multi-Armed Bandit (MAB) algorithm. Unlike deterministic approaches, MAB learns which patches (solutions) successfully address which failures by maintaining Beta distributions for each failure-solution pair and using Thompson Sampling to balance exploration and exploitation.

The search treats each potential failure as a "bandit arm" with multiple potential solutions (patches). Through iterative runs, the algorithm updates belief distributions based on observed scores, progressively favoring successful patch combinations while maintaining exploration of unproven solutions.

**Key Concepts:**
- **Failure**: A detected problem (e.g., missing device file, unbound network interface, kernel panic) [src/penguin/search_utils.py:34-40]().
- **Solution**: A patch YAML file that potentially mitigates a failure [src/penguin/search_utils.py:61-76]().
- **Thompson Sampling**: Probabilistic selection by sampling from Beta distributions [src/penguin/search_utils.py:144-164]().
- **Exclusive Solutions**: Special patches requiring dedicated learning runs to evaluate their effectiveness [src/penguin/search_utils.py:45-59]().

**Sources**: [src/penguin/patch_search.py:14-118](), [src/penguin/search_utils.py:10-20]()

### MABWeightedSet Data Structure

The `MABWeightedSet` class in [src/penguin/search_utils.py:10-212]() manages the failure-solution relationships and Beta distribution parameters. It is designed to be thread-safe for use with `ThreadPoolExecutor` [src/penguin/search_utils.py:19-32]().

**Diagram: MABWeightedSet Logic and Code Entities**

```mermaid
classDiagram
    class MABWeightedSet {
        +dict failures
        +float alpha_init
        +float beta_init
        +list observed_scores
        +list selections
        +dict learning_queue
        +set already_learned
        +threading.Lock lock
        +add_failure(failure_name, allow_none)
        +add_solution(failure_name, solution, exclusive)
        +probabilistic_mitigation_selection()
        +report_result(selected_failures, final_score)
        +queue_learning(failure_name, mitigation, config, exclusive)
    }
    
    class FailureRecord {
        +list solutions
    }
    
    class SolutionRecord {
        +str solution
        +float alpha
        +float beta
        +str exclusive
    }
    
    MABWeightedSet "1" --> "*" FailureRecord : "failures dict [search_utils.py:24]"
    FailureRecord "1" --> "*" SolutionRecord : "solutions list [search_utils.py:71]"
```

The `failures` dictionary maps failure names to records containing lists of potential solutions. Each solution maintains:
- `alpha`: Success parameter (initialized to `alpha_init`, default 5) [src/penguin/search_utils.py:73]().
- `beta`: Failure parameter (initialized to `beta_init`, default 5) [src/penguin/search_utils.py:74]().
- `exclusive`: Optional string indicating exclusive mitigation provider [src/penguin/search_utils.py:75]().
- `solution`: Path to patch YAML file or `None` (representing "no mitigation") [src/penguin/search_utils.py:72]().

**Sources**: [src/penguin/search_utils.py:22-32](), [src/penguin/search_utils.py:34-77]()

### Thompson Sampling Algorithm

Thompson Sampling selects solutions by sampling from Beta distributions and choosing the highest sampled value for each failure. This is implemented in `probabilistic_mitigation_selection` [src/penguin/search_utils.py:78-129]().

**Diagram: Thompson Sampling Selection Process**

```mermaid
flowchart TD
    Start["probabilistic_mitigation_selection() [search_utils.py:78]"] --> CheckQueue{"learning_queue not empty? [search_utils.py:82]"}
    
    CheckQueue -->|Yes| PopQueue["Pop exclusive config from queue [search_utils.py:86]"]
    PopQueue --> ReturnExclusive["Return exclusive config [search_utils.py:90]"]
    
    CheckQueue -->|No| InitLoop["For each failure in failures dict [search_utils.py:99]"]
    InitLoop --> Epsilon{"random() < 0.05? [search_utils.py:107]"}
    
    Epsilon -->|Yes| Random["_select_solution_random() [search_utils.py:130]"]
    Epsilon -->|No| Thompson["_select_solution() [search_utils.py:144]"]
    
    Random --> Sample["Select random solution from available [search_utils.py:139]"]
    Thompson --> BetaSample["For each solution: sample ~ Beta(alpha, beta) [src/penguin/search_utils.py:155]"]
    BetaSample --> MaxSample["Select solution with max(sampled values) [src/penguin/search_utils.py:157]"]
    
    Sample --> CheckExclusive{"Selected exclusive and have_exclusive=True? [search_utils.py:123]"}
    MaxSample --> CheckExclusive
    
    CheckExclusive -->|Yes| Skip["Skip this solution"]
    CheckExclusive -->|No| AddSelection["Add (failure, solution) to selected_failures [search_utils.py:120]"]
    
    Skip --> MoreFailures{"More failures?"}
    AddSelection --> MoreFailures
    
    MoreFailures -->|Yes| InitLoop
    MoreFailures -->|No| CheckSeen{"Config seen before? [patch_search.py:90]"}
    
    CheckSeen -->|Yes| Retry["Retry up to 1000 times [search_utils.py:92]"]
    CheckSeen -->|No| Return["Return selected_failures"]
    
    Retry --> InitLoop
```

The algorithm implements epsilon-greedy exploration (5% random selection) combined with Thompson Sampling. The `have_exclusive` flag ensures at most one exclusive solution is selected per configuration to avoid expensive multi-exclusive runs [src/penguin/search_utils.py:123]().

**Sources**: [src/penguin/search_utils.py:78-164]()

### Beta Distribution Updates

After each configuration run, the algorithm updates Beta parameters based on the observed score in `report_result` [src/penguin/search_utils.py:166-202]().

**Diagram: Beta Distribution Update Process**

```mermaid
flowchart TD
    Start["report_result() [search_utils.py:166]"] --> CheckExclusive{"All failures start with 'exclusive_'? [search_utils.py:167]"}
    
    CheckExclusive -->|Yes| Ignore["Ignore result (learning run) [search_utils.py:168]"]
    CheckExclusive -->|No| UpdateAvg["Append final_score to observed_scores [search_utils.py:175]"]
    
    UpdateAvg --> ForEach["For each (failure, solution) in selected_failures [search_utils.py:178]"]
    ForEach --> FindSolution["Locate solution in failures dict [search_utils.py:180]"]
    
    FindSolution --> CalcWeight["weight = decay_factor * weighted_likelihood() [search_utils.py:187]"]
    CalcWeight --> Compare{"final_score > avg_score? [search_utils.py:189]"}
    
    Compare -->|Yes| IncrAlpha["solution['alpha'] += weight [search_utils.py:190]"]
    Compare -->|No| IncrBeta["solution['beta'] += weight [search_utils.py:192]"]
    
    IncrAlpha --> Next["Continue to next solution"]
    IncrBeta --> Next
    Next --> Done["All solutions updated"]
    
    Ignore --> Done
```

The `weighted_likelihood()` method calculates weight based on deviation from the average score, capping at 1.0 [src/penguin/search_utils.py:204-212](). This allows larger updates for configurations that significantly outperform or underperform the average, while maintaining stability through a decay factor (default 0.9) [src/penguin/search_utils.py:187]().

**Sources**: [src/penguin/search_utils.py:166-212]()

### PatchSearch Workflow

The `PatchSearch` class in [src/penguin/patch_search.py:14-118]() orchestrates the MAB-based exploration.

**Diagram: PatchSearch Sequence**

```mermaid
sequenceDiagram
    participant CLI as penguin explore
    participant PS as PatchSearch [patch_search.py]
    participant MAB as MABWeightedSet [search_utils.py]
    participant PR as PandaRunner [manager.py]
    
    CLI->>PS: __init__(proj_dir, config_path, ...)
    PS->>PS: Load base_config [patch_search.py:28]
    PS->>MAB: Initialize MABWeightedSet() [patch_search.py:30]
    
    PS->>PS: For each static patch in config['patches']
    PS->>MAB: add_failure(static.potential.{patch_name}) [patch_search.py:52]
    PS->>MAB: add_solution(failure_name, patch_path) [patch_search.py:53]
    
    PS->>PS: run() loop [patch_search.py:96]
    loop For max_iters
        PS->>PS: generate_new_config() [patch_search.py:74]
        PS->>MAB: probabilistic_mitigation_selection() [patch_search.py:79]
        MAB-->>PS: selected_results [(failure, solution), ...]
        
        PS->>PR: PandaRunner().run() [patch_search.py:158]
        PR-->>PS: Execution complete
        
        PS->>PS: calculate_score() [patch_search.py:165]
        PS->>MAB: report_result(selection, total_score) [patch_search.py:170]
    end
    
    PS->>PS: Report best solutions for each failure [patch_search.py:120]
```

**Sources**: [src/penguin/patch_search.py:14-170]()

## Patch Minimization

### Overview

The patch minimization system is implemented in the `PatchMinimizer` class [src/penguin/patch_minimizer.py:35-116](). It supports four minimization targets: `webserver_start`, `coverage`, `network_traffic`, and `network_entropy` [src/penguin/patch_minimizer.py:32]().

**Sources**: [src/penguin/patch_minimizer.py:32-50]()

### Minimization Algorithm Architecture

The algorithm operates in three phases: preprocessing, binary search, and iterative removal [src/penguin/patch_minimizer.py:687-773]().

**Diagram: Patch Minimization Algorithm Flow**

```mermaid
flowchart TD
    Start["minimize() [patch_minimizer.py:776]"] --> Init["PatchMinimizer.__init__()"]
    Init --> ShadowCheck["remove_shadowed_options() [patch_minimizer.py:106]"]
    ShadowCheck --> OverlapCheck["split_overlapping_patches() [patch_minimizer.py:107]"]
    
    OverlapCheck --> Baseline["establish_baseline() [patch_minimizer.py:688]"]
    Baseline --> StaticMin["Remove unused pseudofiles [patch_minimizer.py:633]"]
    
    StaticMin --> BinarySearch{"binary_search mode? [patch_minimizer.py:700]"}
    BinarySearch -->|Yes| BinarySplit["Split patches in half [patch_minimizer.py:703]"]
    BinarySplit --> RunHalves["run_configs(halves) [patch_minimizer.py:709]"]
    
    RunHalves --> CheckHalves["config_still_viable() [patch_minimizer.py:716]"]
    
    CheckHalves --> BothPass{"Both halves pass? [patch_minimizer.py:724]"}
    BothPass -->|Yes| SlowMode["Switch to iterative [patch_minimizer.py:726]"]
    BothPass -->|No| OnePasses{"One half passes? [patch_minimizer.py:729]"}
    OnePasses -->|Yes| UpdatePatches["Update patches_to_test [patch_minimizer.py:731]"]
    OnePasses -->|No| SlowMode
    
    SlowMode --> Iterative["Iterative Removal Loop [patch_minimizer.py:741]"]
    Iterative --> RemoveOne["Remove one patch each [patch_minimizer.py:743]"]
    RemoveOne --> RunAll["run_configs(all_variants) [patch_minimizer.py:749]"]
    RunAll --> RemoveUnnecessary["Remove patches where removal passes [patch_minimizer.py:756]"]
```

**Sources**: [src/penguin/patch_minimizer.py:687-773]()

### Patch Preprocessing

The `PatchMinimizer` constructor performs several preprocessing steps to ensure patches can be tested independently:
- **`remove_shadowed_options()`**: Identifies options that would be overridden by the final configuration and removes them from consideration [src/penguin/patch_minimizer.py:201-227]().
- **`split_overlapping_patches()`**: Detects shared configuration options between patches and creates new shared patches to maintain orthogonality [src/penguin/patch_minimizer.py:229-280]().

**Sources**: [src/penguin/patch_minimizer.py:106-107](), [src/penguin/patch_minimizer.py:201-280]()

### Baseline Establishment

Before minimization begins, `establish_baseline()` validates the initial configuration [src/penguin/patch_minimizer.py:554-685]().

**Diagram: Baseline Establishment Sequence**

```mermaid
sequenceDiagram
    participant PM as PatchMinimizer [patch_minimizer.py]
    participant RC as run_config() [patch_minimizer.py:282]
    participant PR as PandaRunner [manager.py]
    
    PM->>RC: run_config(all_patches, 0)
    RC->>PR: PandaRunner().run()
    PR-->>RC: Execution complete
    
    RC-->>PM: Return scores
    PM->>PM: calculate_network_data(0) [patch_minimizer.py:573]
    PM->>PM: config_still_viable(0) [patch_minimizer.py:576]
```

**Sources**: [src/penguin/patch_minimizer.py:554-685]()

### Verification Methods

The `config_still_viable()` method determines if a configuration meets the minimization target [src/penguin/patch_minimizer.py:509-527]().

| Target | Description | Logic Site |
|--------|-------------|------------|
| `webserver_start` | Checks for port 80/443 binds in `netbinds_summary.csv` | [patch_minimizer.py:495]() |
| `coverage` | Maintains `blocks_covered` >= 95% of baseline | [patch_minimizer.py:473]() |
| `network_traffic` | Maintains mean bytes from guest >= 95% of baseline | [patch_minimizer.py:454]() |
| `network_entropy` | Maintains response entropy >= 95% of baseline | [patch_minimizer.py:454]() |

**Sources**: [src/penguin/patch_minimizer.py:454-527]()

## Command-Line Integration

Patch Search and Minimization are integrated into the Penguin CLI:

- **Patch Search**: Invoked via `penguin explore --search-type patch` [src/penguin/__main__.py:445-481]().
- **Patch Minimization**: Invoked via `penguin minimize` [src/penguin/__main__.py:646-649]().

**Sources**: [src/penguin/__main__.py:142-147](), [src/penguin/__main__.py:445-481](), [src/penguin/__main__.py:646-649]()

---

# Page: Scoring and Fitness Metrics

# Scoring and Fitness Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyplugins/analysis/indiv_debug.py](pyplugins/analysis/indiv_debug.py)
- [pyplugins/compat/__init__.py](pyplugins/compat/__init__.py)
- [pyplugins/compat/coverage.py](pyplugins/compat/coverage.py)
- [src/penguin/__main__.py](src/penguin/__main__.py)
- [src/penguin/common.py](src/penguin/common.py)
- [src/penguin/gen_image.py](src/penguin/gen_image.py)
- [src/penguin/manager.py](src/penguin/manager.py)
- [src/penguin/penguin_config/__init__.py](src/penguin/penguin_config/__init__.py)
- [src/penguin/utils.py](src/penguin/utils.py)

</details>



## Purpose and Scope

This document details the multi-dimensional scoring system used to evaluate configuration quality during automated exploration. Penguin computes nine distinct metrics that quantify system health, code coverage, and execution progress. These scores drive optimization decisions in graph-based search ([6.1]()), genetic algorithms ([6.2]()), and patch search ([6.3]()).

For information about how scores are used within specific search strategies, see the individual search algorithm pages. For details on the plugins that generate the underlying data, see [5.3]() (Analysis and Monitoring Plugins).

---

## Score Categories

The scoring system evaluates configurations across nine dimensions defined in `SCORE_CATEGORIES`:

| Category | Data Source | Description | Optimization Goal |
|----------|-------------|-------------|-------------------|
| `execs` | `health_final.yaml` | Number of unique executables run | Maximize |
| `bound_sockets` | `health_final.yaml` | Number of bound network sockets | Maximize |
| `devices_accessed` | `health_final.yaml` | Number of unique device files accessed | Maximize |
| `processes_run` | `coverage.csv` | Number of distinct processes with coverage | Maximize |
| `modules_loaded` | `coverage.csv` | Number of distinct modules/libraries loaded | Maximize |
| `blocks_covered` | `coverage.csv` | Number of unique (module, offset) basic blocks | Maximize |
| `script_lines_covered` | `shell_cov.csv` | Number of shell script lines executed | Maximize |
| `nopanic` | `console.log` | Binary: 1 if no kernel panic, 0 otherwise | Maximize |
| `blocked_signals` | `core_config.yaml` | Negative count of blocked signals | Minimize (negative) |

**Sources:** [src/penguin/manager.py:28-38]()

---

## Score Calculation Architecture

### Data Flow from Execution to Scores

```mermaid
graph TB
    subgraph "Execution Output"
        Console["console.log<br/>(Guest Console)"]
        Health["health_final.yaml<br/>(Health Plugin)"]
        Coverage["coverage.csv<br/>(Coverage Plugin)"]
        ShellCov["shell_cov.csv<br/>(Execs Plugin)"]
        Config["core_config.yaml<br/>(Configuration)"]
        RanFile[".ran<br/>(Completion Flag)"]
    end
    
    subgraph "calculate_score Function"
        Validate["Validate .ran exists"]
        LoadHealth["Load health metrics"]
        CheckPanic["Scan console for<br/>Kernel panic"]
        CountShell["Count shell script lines"]
        ParseCoverage["Parse coverage data:<br/>processes, modules,<br/>blocks"]
        ReadSignals["Read blocked_signals<br/>from config"]
    end
    
    subgraph "Score Dictionary"
        ScoreDict["scores = {<br/>execs: int,<br/>bound_sockets: int,<br/>devices_accessed: int,<br/>processes_run: int,<br/>modules_loaded: int,<br/>blocks_covered: int,<br/>script_lines_covered: int,<br/>nopanic: 0 or 1,<br/>blocked_signals: -int<br/>}"]
    end
    
    subgraph "Consumers"
        TotalScore["total_score =<br/>sum(scores.values())"]
        ScoresFile["scores.txt<br/>(CSV output)"]
        SearchAlgo["Search Algorithms:<br/>Graph, GA, Patch"]
    end
    
    RanFile --> Validate
    Health --> LoadHealth
    Console --> CheckPanic
    ShellCov --> CountShell
    Coverage --> ParseCoverage
    Config --> ReadSignals
    
    Validate --> ScoreDict
    LoadHealth --> ScoreDict
    CheckPanic --> ScoreDict
    CountShell --> ScoreDict
    ParseCoverage --> ScoreDict
    ReadSignals --> ScoreDict
    
    ScoreDict --> TotalScore
    ScoreDict --> ScoresFile
    TotalScore --> SearchAlgo
```

**Sources:** [src/penguin/manager.py:41-145]()

---

## Score Calculation Implementation

### The calculate_score Function

The `calculate_score` function in [src/penguin/manager.py:41-153]() implements the scoring logic. It requires a result directory containing execution outputs and returns a dictionary mapping score categories to numeric values.

**Function Signature:**
```python
def calculate_score(result_dir: str, have_console: bool = True) -> dict[str, int]
```

**Validation and Input Loading:**

```mermaid
graph TD
    Start["calculate_score<br/>(result_dir, have_console)"]
    CheckRan["Check .ran file exists"]
    LoadConfig["Load core_config.yaml"]
    LoadHealth["Load health_final.yaml"]
    CheckConsole["Check console.log exists"]
    LoadShell["Load shell_cov.csv"]
    LoadCoverage["Load coverage.csv<br/>(optional)"]
    
    Return["Return score dict"]
    Error["Raise RuntimeError or Warning"]
    
    Start --> CheckRan
    CheckRan -->|Missing| Error
    CheckRan -->|Exists| LoadConfig
    LoadConfig --> LoadHealth
    LoadHealth -->|Missing| Error
    LoadHealth -->|Exists| CheckConsole
    CheckConsole --> LoadShell
    LoadShell --> LoadCoverage
    LoadCoverage --> Return
```

**Sources:** [src/penguin/manager.py:54-134]()

### Health-Based Metrics

The Health plugin writes `health_final.yaml` containing counters tracked during execution. The scorer extracts:
* `nexecs`: Number of unique executions.
* `nbound_sockets`: Number of network sockets successfully bound.
* `nuniquedevs`: Number of unique hardware/virtual device files accessed.

These values are read directly into the score dictionary at [src/penguin/manager.py:139-141]().

**Sources:** [src/penguin/manager.py:83-91](), [src/penguin/manager.py:139-141]()

### Kernel Panic Detection

If `console.log` is available (`have_console=True`), the scorer scans for the string "Kernel panic" while ignoring encoding errors to handle binary blobs in console output:

```python
if have_console and os.path.isfile(console_log_path):
    try:
        with open(console_log_path, "r", encoding="utf-8", errors="ignore") as f:
            if any("Kernel panic" in line for line in f):
                panic = True
    except IOError as e:
        logger.error(f"Could not read {console_log_path}: {e}")
```

The `nopanic` score is 1 if no panic occurred, 0 otherwise. This is implemented at [src/penguin/manager.py:93-103]().

**Sources:** [src/penguin/manager.py:93-103](), [src/penguin/manager.py:146]()

### Coverage Metrics

The system processes `coverage.csv` which contains entries for every unique basic block hit. The file structure is expected to be `process,module,offset` [src/penguin/manager.py:122-123]().

The scorer computes three metrics from this file:

1. **processes_run**: Count of unique process names (column 0).
2. **modules_loaded**: Count of unique module paths (column 1).
3. **blocks_covered**: Count of unique (module, offset) pairs.

This parsing occurs at [src/penguin/manager.py:114-133]().

**Sources:** [src/penguin/manager.py:114-133]()

### Shell Script Coverage

The `shell_cov.csv` file contains execution traces of shell scripts. The scorer counts the number of lines (representing executed statements) and subtracts 1 for the header:

```python
if os.path.isfile(shell_cov_path):
    try:
        with open(shell_cov_path) as f:
            shell_cov = len(f.readlines()) - 1
    except IOError as e:
        logger.error(f"Could not read {shell_cov_path}: {e}")
```

This is at [src/penguin/manager.py:105-111]().

**Sources:** [src/penguin/manager.py:105-111](), [src/penguin/manager.py:145]()

### Blocked Signals Penalty

The `blocked_signals` configuration option specifies signals that are prevented from reaching guest processes. To encourage the exploration to find configurations that don't require signal suppression, this metric is **negative**:

```python
if config:
    blocked_signals = -len(config.get("blocked_signals", []))
```

This appears at [src/penguin/manager.py:135-136]().

**Sources:** [src/penguin/manager.py:135-136](), [src/penguin/manager.py:147]()

---

## Score Output and Storage

### Writing Scores to Disk

After calculation, scores are written to the output directory in two formats:

1. **scores.txt** - A CSV breakdown of all metrics:
```csv
score_type,score
execs,12.00
bound_sockets,3.00
...
```

2. **score.txt** - The total aggregate sum of all metrics:
```
45.00
```

This logic is found in the CLI entry point at [src/penguin/__main__.py:100-113]().

**Sources:** [src/penguin/__main__.py:100-113]()

---

## Score Aggregation for Fitness

### Total Score Computation

Search algorithms aggregate the multi-dimensional score into a single fitness value by summing all components. This sum is the primary metric for comparing different configurations during exploration.

```python
total_score = sum(best_scores.values())
```

**Sources:** [src/penguin/__main__.py:112](), [src/penguin/manager.py:138-148]()

### Fitness in Different Search Strategies

```mermaid
graph TB
    subgraph "Score Calculation"
        CalcScore["calculate_score(output_dir)"]
        ScoreDict["scores: dict[str, float]"]
        TotalScore["total_score = sum(scores.values())"]
    end
    
    subgraph "Graph Search (6.1)"
        GraphScore["calculate_score()"]
        GraphIter["explore_from_config('explore')"]
    end
    
    subgraph "Genetic Algorithm (6.2)"
        GAScore["ga_search()"]
        GAFitness["fitness = sum(scores)"]
    end
    
    subgraph "Patch Search (6.3)"
        PatchScore["patch_search()"]
        MABUpdate["Update Thompson Sampling<br/>using total score"]
    end
    
    CalcScore --> ScoreDict
    ScoreDict --> TotalScore
    
    TotalScore --> GraphScore
    TotalScore --> GAFitness
    TotalScore --> PatchScore
```

**Sources:** [src/penguin/__main__.py:116-149](), [src/penguin/manager.py:101-113]()

---

## Score Category Validation

The scoring system validates that all returned scores match the official `SCORE_CATEGORIES` list to prevent configuration corruption or data inconsistencies:

```python
for k in score.keys():
    if k not in SCORE_CATEGORIES:
        raise ValueError(f"BUG: score type {k} is unknown")
```

**Sources:** [src/penguin/manager.py:150-152]()

---

# Page: Testing and Validation

# Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [.github/workflows/publish.yaml](.github/workflows/publish.yaml)
- [pyplugins/testing/verifier.py](pyplugins/testing/verifier.py)
- [src/resources/testinit.sh](src/resources/testinit.sh)
- [tests/unit_tests/basic_target/patch.yaml](tests/unit_tests/basic_target/patch.yaml)
- [tests/unit_tests/basic_target/test.py](tests/unit_tests/basic_target/test.py)
- [tests/unit_tests/test_target/patches/tests/live_image.yaml](tests/unit_tests/test_target/patches/tests/live_image.yaml)
- [tests/unit_tests/test_target/patches/tests/syscalls_logger.yaml](tests/unit_tests/test_target/patches/tests/syscalls_logger.yaml)
- [tests/unit_tests/test_target/test.py](tests/unit_tests/test_target/test.py)

</details>



The Penguin rehosting system includes a comprehensive testing framework that validates functionality across 10 different architectures using automated CI/CD pipelines. This document describes the test infrastructure, execution strategies, and validation mechanisms used to ensure correctness across the diverse set of supported architectures and configurations. The testing framework validates both basic functionality and comprehensive multi-kernel scenarios through automated matrix testing with JUnit reporting.

For information about the build pipeline that executes these tests, see [Docker Multi-Stage Build](#8.1) and [CI/CD Pipeline](#8.2). For details on the code quality standards enforced during testing, see [Code Quality and Testing Standards](#8.5).

---

## Test Infrastructure Overview

The Penguin test infrastructure is organized into a layered architecture that separates test orchestration, execution, and validation. Tests are defined as Python scripts that invoke the Penguin system with specific configurations and validate the results against expected outcomes.

### Test Organization Structure

The testing system is organized into distinct test suites located in `tests/unit_tests/`:

| Test Suite | Purpose | Architecture Coverage | Validation Strategy |
|------------|---------|----------------------|---------------------|
| `basic_target/` | Minimal functionality validation | Single architecture per run | Basic boot and execution checks |
| `test_target/` | Comprehensive multi-kernel testing | All available kernels per architecture | Full health metrics, coverage, and output validation |

Tests are executed through Python scripts (`test.py`) that:
1. Generate or load test configurations [tests/unit_tests/test_target/test.py:79-100]()
2. Invoke Penguin through the Docker wrapper [tests/unit_tests/test_target/test.py:23-36]()
3. Collect execution artifacts (logs, coverage, health metrics) [pyplugins/testing/verifier.py:182-191]()
4. Validate results against expected criteria [pyplugins/testing/verifier.py:192-200]()
5. Generate JUnit XML reports for CI/CD integration [pyplugins/testing/verifier.py:8-10]()

**Sources:** [tests/unit_tests/test_target/test.py:1-160](), [pyplugins/testing/verifier.py:1-200]()

---

## CI/CD Test Execution Pipeline

The testing pipeline is triggered on pull requests and validates changes through a multi-stage workflow implemented in GitHub Actions. The pipeline enforces quality gates before allowing code to merge.

### System Flow: CI to Code Execution
The following diagram maps the GitHub Actions workflow stages to the specific Python scripts and parameters used to execute the test suite.

```mermaid
flowchart TB
    subgraph "GitHub Actions (YAML Space)"
        Trigger["PR Triggered"]
        Matrix["Matrix Strategy<br/>arch: 10 types"]
        Build["build_container job"]
    end
    
    subgraph "Python Test Runner (Code Space)"
        BasicPy["tests/unit_tests/basic_target/test.py"]
        TargetPy["tests/unit_tests/test_target/test.py"]
        
        InitCmd["penguin init"]
        RunCmd["penguin run"]
    end

    Trigger --> Build
    Build --> Matrix
    Matrix -->|"executes"| BasicPy
    Matrix -->|"executes"| TargetPy
    
    BasicPy -->|"calls"| InitCmd
    BasicPy -->|"calls"| RunCmd
    TargetPy -->|"calls"| RunCmd
```
**Sources:** [.github/workflows/build.yaml:130-200](), [tests/unit_tests/basic_target/test.py:32-75](), [tests/unit_tests/test_target/test.py:23-41]()

### Pipeline Stages

**1. Change Detection** [.github/workflows/build.yaml:16-38]()

The `changes` job uses `dorny/paths-filter@v3` to determine what needs testing:
- `run_lint`: Set to `true` if any Python files changed
- `run_tests`: Set to `true` if any code outside documentation changed

**2. Linting** [.github/workflows/build.yaml:39-74]()

The `lint` job runs `flake8` for code quality validation. It integrates with `lintly` to post inline PR comments [.github/workflows/build.yaml:60-70]().

**3. Container Build** [.github/workflows/build.yaml:76-128]()

The `build_container` job uses Docker Buildx with BuildKit for efficient caching and tags images with commit SHA [.github/workflows/build.yaml:113-129]().

**4. Matrix Testing** [.github/workflows/build.yaml:130-228]()

The `run_tests` job executes tests across 10 architectures in parallel: `armel`, `mipsel`, `mipseb`, `mips64el`, `mips64eb`, `powerpc64`, `loongarch64`, `aarch64`, `x86_64`, `riscv64` [.github/workflows/build.yaml:136-137]().

---

## Test Script Architecture

Test scripts follow a standardized pattern for configuration, execution, and validation.

### Test Execution Flow

**1. Configuration Loading**
Tests load a `base_config.yaml` and apply architecture-specific and test-specific patches [.tests/unit_tests/test_target/test.py:79-86]().

**2. Penguin Invocation**
Tests invoke the Penguin wrapper script via `subprocess.run` [.tests/unit_tests/test_target/test.py:25-36]().

**3. Artifact Collection**
After execution, tests collect artifacts from the output directory, including `console.log` and the `plugins.db` SQLite database [pyplugins/testing/verifier.py:132-135]().

**Sources:** [tests/unit_tests/test_target/test.py:23-106](), [pyplugins/testing/verifier.py:132-180]()

---

## Basic Target Tests

The `basic_target` test suite provides minimal validation that Penguin can boot and execute on each architecture.

### Basic Test Characteristics
The script `tests/unit_tests/basic_target/test.py` performs a `penguin init` followed by a `penguin run` on an empty filesystem containing only a busybox binary [.tests/unit_tests/basic_target/test.py:78-105]().

| Aspect | Configuration |
|--------|---------------|
| Execution time | ~10 minutes timeout [.github/workflows/build.yaml:195]() |
| Scope | Single kernel per architecture [.tests/unit_tests/basic_target/test.py:108]() |
| Validation | `file_contains` check for "ran" string [tests/unit_tests/basic_target/patch.yaml:11-13]() |

**Sources:** [tests/unit_tests/basic_target/test.py:1-152](), [tests/unit_tests/basic_target/patch.yaml:1-25]()

---

## Comprehensive Target Tests

The `test_target` test suite performs exhaustive validation across multiple kernels for each architecture.

### Multi-Kernel Testing Strategy
The script `tests/unit_tests/test_target/test.py` iterates through a list of kernels (e.g., `4.10`, `6.13`) and architectures, enforcing kernel-architecture compatibility restrictions [.tests/unit_tests/test_target/test.py:107-116]().

**Sources:** [tests/unit_tests/test_target/test.py:107-157]()

---

## Test Plugins and Verification

Validation is handled by specialized plugins, primarily the `Verifier` plugin, which checks for specific conditions after or during execution.

### Verification Logic Mapping
The following diagram bridges the natural language "Conditions" defined in YAML patches to the internal Python methods in the `Verifier` class.

```mermaid
graph LR
    subgraph "YAML Condition (Natural Language)"
        C1["type: file_contains"]
        C2["type: syscall_log_contains"]
        C3["type: yaml_contains"]
    end
    
    subgraph "Verifier Plugin (Code Space)"
        V1["test_file_contains()"]
        V2["test_syscall_log_contains()"]
        V3["test_yaml_contains()"]
        DB["syscall_filter()"]
    end

    C1 --> V1
    C2 --> V2
    C3 --> V3
    V2 --> DB
```
**Sources:** [pyplugins/testing/verifier.py:47-66](), [pyplugins/testing/verifier.py:90-118](), [pyplugins/testing/verifier.py:119-181]()

### Verifier Plugin Capabilities
- **Continuous Evaluation**: Can monitor for success conditions in a background thread and terminate analysis early if all tests pass [pyplugins/testing/verifier.py:32-41]().
- **Syscall Validation**: Queries the `plugins.db` using `pengutils.utils.cli_db.syscall_filter` to verify that specific syscalls (like `sys_write` or `sys_execve`) were called with expected arguments [pyplugins/testing/verifier.py:119-181]().
- **File Validation**: Checks for strings within guest logs or generated artifacts [pyplugins/testing/verifier.py:47-66]().

**Sources:** [pyplugins/testing/verifier.py:17-181](), [tests/unit_tests/test_target/patches/tests/syscalls_logger.yaml:1-24]()

---

## Child Pages

For more granular technical details, refer to the following sub-pages:

- **[Test Architecture and Execution](#7.1)**: Detailed documentation of the test structure, architecture matrix (10 arches), and JUnit reporting.
- **[Test Plugins and Verification](#7.2)**: Deep dive into the `Verifier` plugin, syscall/uprobe/portal test plugins, and specific verification strategies.

---

# Page: Test Architecture and Execution

# Test Architecture and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [pyplugins/testing/verifier.py](pyplugins/testing/verifier.py)
- [src/resources/testinit.sh](src/resources/testinit.sh)
- [tests/comprehensive/README.md](tests/comprehensive/README.md)
- [tests/comprehensive/test.sh](tests/comprehensive/test.sh)
- [tests/unit_tests/README.md](tests/unit_tests/README.md)
- [tests/unit_tests/basic_target/patch.yaml](tests/unit_tests/basic_target/patch.yaml)
- [tests/unit_tests/basic_target/test.py](tests/unit_tests/basic_target/test.py)
- [tests/unit_tests/test_target/patches/arches/aarch64.yaml](tests/unit_tests/test_target/patches/arches/aarch64.yaml)
- [tests/unit_tests/test_target/patches/arches/armel.yaml](tests/unit_tests/test_target/patches/arches/armel.yaml)
- [tests/unit_tests/test_target/patches/arches/loongarch64.yaml](tests/unit_tests/test_target/patches/arches/loongarch64.yaml)
- [tests/unit_tests/test_target/patches/arches/mips64eb.yaml](tests/unit_tests/test_target/patches/arches/mips64eb.yaml)
- [tests/unit_tests/test_target/patches/arches/mips64el.yaml](tests/unit_tests/test_target/patches/arches/mips64el.yaml)
- [tests/unit_tests/test_target/patches/arches/mipseb.yaml](tests/unit_tests/test_target/patches/arches/mipseb.yaml)
- [tests/unit_tests/test_target/patches/arches/mipsel.yaml](tests/unit_tests/test_target/patches/arches/mipsel.yaml)
- [tests/unit_tests/test_target/patches/arches/powerpc.yaml](tests/unit_tests/test_target/patches/arches/powerpc.yaml)
- [tests/unit_tests/test_target/patches/arches/powerpc64.yaml](tests/unit_tests/test_target/patches/arches/powerpc64.yaml)
- [tests/unit_tests/test_target/patches/arches/riscv64.yaml](tests/unit_tests/test_target/patches/arches/riscv64.yaml)
- [tests/unit_tests/test_target/patches/arches/x86_64.yaml](tests/unit_tests/test_target/patches/arches/x86_64.yaml)
- [tests/unit_tests/test_target/patches/tests/live_image.yaml](tests/unit_tests/test_target/patches/tests/live_image.yaml)
- [tests/unit_tests/test_target/patches/tests/syscalls_logger.yaml](tests/unit_tests/test_target/patches/tests/syscalls_logger.yaml)
- [tests/unit_tests/test_target/test.py](tests/unit_tests/test_target/test.py)

</details>



## Purpose and Scope

This document describes Penguin's test infrastructure, which validates core functionality across 10 CPU architectures through two complementary test suites: a lightweight `basic_target` for quick sanity checks and a comprehensive `test_target` for thorough validation. The system uses patch-based test isolation and generates JUnit-compatible XML reports for CI/CD integration.

The test architecture executes in a matrix configuration across multiple kernel versions (4.10, 6.13) and CPU architectures (armel, aarch64, mipsel, mipseb, mips64el, mips64eb, x86_64, powerpc64, loongarch64, riscv64), ensuring cross-platform compatibility.

**Sources:** [tests/unit_tests/test_target/test.py:107-115](), [tests/unit_tests/basic_target/test.py:108-117]()

## Test Suite Overview

Penguin's test infrastructure consists of two primary test suites with distinct purposes, along with a comprehensive rehosting simulation:

| Test Suite | Purpose | Execution Time | Test Count |
|------------|---------|----------------|------------|
| `basic_target` | Minimal sanity check validating `penguin init`, boot sequence, and basic guest execution. | ~1-2 minutes | 1 test per architecture |
| `test_target` | Comprehensive validation of all plugins, guest-host communication, and advanced features like uprobes. | ~5-10 minutes | 30+ tests per architecture-kernel combination |
| `comprehensive` | Validates multi-run search strategies, pseudofile modeling, and environment variable optimization. | ~15-30 minutes | 6 complex search scenarios |

```mermaid
graph TB
    TestRoot["tests/unit_tests/"]
    
    BasicTarget["basic_target/<br/>Quick sanity test"]
    TestTarget["test_target/<br/>Comprehensive test suite"]
    CompTests["tests/comprehensive/<br/>Search & Optimization tests"]
    
    BasicScript["test.py<br/>Minimal orchestrator"]
    BasicConfig["patch.yaml<br/>Simple boot test"]
    
    TestScript["test.py<br/>Matrix orchestrator"]
    TestConfig["base_config.yaml<br/>Full plugin suite"]
    TestPatches["patches/tests/<br/>30+ test definitions"]
    
    TestRoot --> BasicTarget
    TestRoot --> TestTarget
    CompTests --> CompScript["test.sh<br/>Search orchestrator"]
    
    BasicTarget --> BasicScript
    BasicTarget --> BasicConfig
    
    TestTarget --> TestScript
    TestTarget --> TestConfig
    TestTarget --> TestPatches
```

**Sources:** [tests/unit_tests/test_target/test.py:17-20](), [tests/unit_tests/basic_target/test.py:16-22](), [tests/comprehensive/test.sh:4-42]()

## Basic Target Test Suite

The `basic_target` suite provides a minimal test that validates Penguin can initialize a project from a tarball, boot a guest system, and execute a simple script.

### Basic Target Execution Flow

The `run_test` function in `basic_target/test.py` performs the following steps:
1. **FS Preparation**: Extracts `busybox.{arch}` from the Docker image and creates `empty_fs.tar.gz` [tests/unit_tests/basic_target/test.py:78-84]().
2. **Project Initialization**: Calls `penguin init` on the tarball to create a standard project structure [tests/unit_tests/basic_target/test.py:87]().
3. **Patch Application**: Copies `patch.yaml` into the project and appends it to the generated `config.yaml` [tests/unit_tests/basic_target/test.py:91-97]().
4. **Execution**: Invokes `penguin run` to verify the guest boots and executes the configured init script [tests/unit_tests/basic_target/test.py:103]().

**Sources:** [tests/unit_tests/basic_target/test.py:78-105]()

## Test Target Organization Structure

The comprehensive test suite resides in `tests/unit_tests/test_target/` and uses a matrix orchestrator to validate complex interactions.

```mermaid
graph TB
    TestDir["tests/unit_tests/test_target/"]
    TestScript["test.py<br/>Matrix orchestrator"]
    BaseConfig["base_config.yaml<br/>Base test configuration"]
    PatchesDir["patches/"]
    TestPatches["patches/tests/<br/>Individual test definitions"]
    ArchPatches["patches/arches/<br/>Architecture configs"]
    
    TestDir --> TestScript
    TestDir --> BaseConfig
    TestDir --> PatchesDir
    
    PatchesDir --> TestPatches
    PatchesDir --> ArchPatches
    
    TestPatches --> LiveImageYAML["live_image.yaml"]
    TestPatches --> SyscallsYAML["syscalls_logger.yaml"]
    TestPatches --> MoreTests["... 30+ test patches"]
```

**Sources:** [tests/unit_tests/test_target/test.py:17-20](), [tests/unit_tests/test_target/base_config.yaml:1-12]()

### Multi-Architecture Matrix

The `test_target` suite supports a wide range of architectures, with specific kernel requirements enforced by the `NONDEFAULT_KERNEL_ARCHES` mapping [tests/unit_tests/test_target/test.py:113-115]().

| Architecture | Kernel 4.10 | Kernel 6.13 | Config Patch |
|--------------|-------------|-------------|--------------|
| `armel` | Yes | Yes | `patches/arches/armel.yaml` |
| `aarch64` | Yes | Yes | `patches/arches/aarch64.yaml` |
| `mipsel` | Yes | Yes | `patches/arches/mipsel.yaml` |
| `mipseb` | Yes | Yes | `patches/arches/mipseb.yaml` |
| `x86_64` | Yes | Yes | `patches/arches/x86_64.yaml` |
| `riscv64` | No | Yes | `patches/arches/riscv64.yaml` |
| `loongarch64` | No | Yes | `patches/arches/loongarch64.yaml` |

**Sources:** [tests/unit_tests/test_target/test.py:107-115](), [tests/unit_tests/test_target/patches/arches/aarch64.yaml:1-2](), [tests/unit_tests/test_target/patches/arches/loongarch64.yaml:1-2]()

## Patch-Based Test Isolation

Individual tests are defined as YAML patches that extend the `base_config.yaml`. This enables isolated testing of specific features while sharing common architecture definitions.

### Example: Live Image Test Patch

The `live_image.yaml` patch validates the static file provisioning system by testing various file types:

*   **Inline Files**: Validates content and mode [tests/unit_tests/test_target/patches/tests/live_image.yaml:13-16]().
*   **Symlinks**: Validates link targets [tests/unit_tests/test_target/patches/tests/live_image.yaml:17-19]().
*   **Device Nodes**: Validates character and block device creation [tests/unit_tests/test_target/patches/tests/live_image.yaml:20-25]().
*   **Binary Patches**: Validates in-place hex patching of binaries [tests/unit_tests/test_target/patches/tests/live_image.yaml:73-76]().
*   **Shims**: Validates file content redirection [tests/unit_tests/test_target/patches/tests/live_image.yaml:85-87]().

**Sources:** [tests/unit_tests/test_target/patches/tests/live_image.yaml:10-90]()

## Comprehensive Search Testing

The `tests/comprehensive/test.sh` script validates Penguin's automated rehosting strategies. It simulates "failures" and verifies that the system can find mitigations through its exploration loops.

### Search Assertions

The script uses specialized assertion functions to verify search outcomes:
*   **`assert_pseudofiles`**: Verifies the system successfully modeled a device file to allow `ps` to run [tests/comprehensive/test.sh:45-58]().
*   **`assert_combined`**: Verifies that the genetic algorithm or graph search successfully combined multiple environment variables and init script selections to reach a high-coverage state [tests/comprehensive/test.sh:75-100]().

**Sources:** [tests/comprehensive/test.sh:45-100]()

## Verification Framework

The `Verifier` plugin [pyplugins/testing/verifier.py:17]() is the primary entity responsible for determining test success or failure. It runs as a plugin within the Penguin runtime and checks configured conditions.

### Verifier Implementation

```mermaid
classDiagram
    class Verifier {
        +outdir: str
        +conditions: dict
        +continuous_eval: bool
        +eval_thread()
        +check_test_cases()
        +test_file_contains()
        +test_syscall_log_contains()
        +test_yaml_contains()
    }
    class Plugin {
        <<base>>
    }
    Verifier --|> Plugin
```

Key features include:
*   **Continuous Evaluation**: If `continuous_eval` is enabled, the verifier runs in a background thread and calls `self.panda.end_analysis()` immediately once all conditions are met [pyplugins/testing/verifier.py:22-41]().
*   **Syscall Log Verification**: The `test_syscall_log_contains` method queries the `plugins.db` SQLite database using `pengutils.utils.cli_db.syscall_filter` to verify that specific system calls were executed with expected arguments [pyplugins/testing/verifier.py:119-180]().
*   **File Assertions**: Supports `file_contains`, `file_not_contains`, and `csv_contains` for validating console logs and plugin outputs [pyplugins/testing/verifier.py:47-89]().

**Sources:** [pyplugins/testing/verifier.py:17-46](), [pyplugins/testing/verifier.py:119-144]()

## JUnit Reporting

The `Verifier` plugin integrates with the `junit_xml` library to generate standard test reports. This allows Penguin's internal verification logic to be surfaced in CI/CD dashboards.

1.  **Result Collection**: The `check_test_cases` method iterates through all conditions defined in the configuration [pyplugins/testing/verifier.py:192-194]().
2.  **JUnit Assembly**: It constructs `TestCase` objects for each condition, capturing pass/fail status and debug information [pyplugins/testing/verifier.py:8-10]().
3.  **XML Output**: The results are serialized to a JUnit XML file in the project's output directory, enabling integration with tools like GitHub Actions' test reporters.

**Sources:** [pyplugins/testing/verifier.py:8-10](), [pyplugins/testing/verifier.py:192-194]()

---

# Page: Test Plugins and Verification

# Test Plugins and Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [guest-utils/native/test_executable.c](guest-utils/native/test_executable.c)
- [pyplugins/testing/ioctl_interaction_test.py](pyplugins/testing/ioctl_interaction_test.py)
- [pyplugins/testing/kffi_test.py](pyplugins/testing/kffi_test.py)
- [pyplugins/testing/portal_test.py](pyplugins/testing/portal_test.py)
- [pyplugins/testing/portalcall_test.py](pyplugins/testing/portalcall_test.py)
- [pyplugins/testing/static_fs_test.py](pyplugins/testing/static_fs_test.py)
- [pyplugins/testing/syscall_test.py](pyplugins/testing/syscall_test.py)
- [pyplugins/testing/uprobes_test.py](pyplugins/testing/uprobes_test.py)
- [pyplugins/testing/vpn_test.py](pyplugins/testing/vpn_test.py)
- [tests/unit_tests/test_target/base_config.yaml](tests/unit_tests/test_target/base_config.yaml)
- [tests/unit_tests/test_target/patches/tests/kffi.yaml](tests/unit_tests/test_target/patches/tests/kffi.yaml)
- [tests/unit_tests/test_target/patches/tests/netbinds.yaml](tests/unit_tests/test_target/patches/tests/netbinds.yaml)
- [tests/unit_tests/test_target/patches/tests/portal.yaml](tests/unit_tests/test_target/patches/tests/portal.yaml)
- [tests/unit_tests/test_target/patches/tests/portalcall.yaml](tests/unit_tests/test_target/patches/tests/portalcall.yaml)
- [tests/unit_tests/test_target/patches/tests/static_fs.yaml](tests/unit_tests/test_target/patches/tests/static_fs.yaml)
- [tests/unit_tests/test_target/patches/tests/syscall.yaml](tests/unit_tests/test_target/patches/tests/syscall.yaml)
- [tests/unit_tests/test_target/patches/tests/uprobes.yaml](tests/unit_tests/test_target/patches/tests/uprobes.yaml)

</details>



## Purpose and Scope

This document describes the specialized test plugins used to validate Penguin's core functionality and the verification mechanisms that check test outcomes. These plugins exercise specific features like syscall interception, uprobes, kernel FFI, and guest-host communication by hooking into guest execution and writing results to output files. The verifier plugin then validates test success by checking for expected strings and conditions in these files.

For information about test organization and base configuration, see [Test Architecture and Execution](7.1).

## Test Plugin Architecture

Test plugins follow the standard plugin interface but are specifically designed to validate functionality during test runs. They typically:
1. Register callbacks for specific events (syscalls, uprobes, hypercalls).
2. Perform assertions on intercepted data.
3. Write success/failure markers to files in `outdir`.
4. Report results in the `uninit` lifecycle method.

### Test Workflow Diagram

The following diagram illustrates how a test configuration flows from YAML definitions to guest execution and finally to host-side verification.

**Title: Penguin Test Verification Data Flow**
```mermaid
graph TB
    subgraph "Test Configuration Space"
        PatchYAML["patches/tests/*.yaml"]
        TestPlugin["plugins:<br/>  uprobes_test: {}"]
        VerifierConfig["plugins:<br/>  verifier:<br/>    conditions: {...}"]
        StaticFiles["static_files:<br/>  /tests/test.sh"]
    end
    
    subgraph "Guest Execution Space"
        GuestBinary["/igloo/utils/test_executable<br/>/tests/test.sh"]
        EventTrigger["Syscall/Uprobe/Hypercall"]
    end

    subgraph "Host Plugin Space"
        PluginCallback["Test Plugin Callback<br/>validate_data()"]
        Assertion["Assert Expected Values"]
        WriteResult["Write to outdir/<br/>test_result.txt"]
    end
    
    subgraph "Verification Space"
        VerifierPlugin["Verifier Plugin"]
        CheckConditions["Check Conditions:<br/>file_contains,<br/>file_not_contains"]
        VerifierXML["verifier.xml<br/>JUnit format"]
    end
    
    PatchYAML --> TestPlugin
    PatchYAML --> VerifierConfig
    PatchYAML --> StaticFiles
    
    StaticFiles --> GuestBinary
    GuestBinary --> EventTrigger
    EventTrigger --> PluginCallback
    PluginCallback --> Assertion
    Assertion --> WriteResult
    
    WriteResult --> VerifierPlugin
    VerifierConfig --> VerifierPlugin
    VerifierPlugin --> CheckConditions
    CheckConditions --> VerifierXML
```
**Sources:** [tests/unit_tests/test_target/patches/tests/uprobes.yaml:1-57](), [pyplugins/testing/uprobes_test.py:15-43]()

## Core Test Plugins

### UprobesTest Plugin

The `UprobesTest` plugin validates uprobe functionality by instrumenting library functions and executables. It tests both entry and return probes on various libc functions and verifies that unregistration logic works correctly.

**Key Features:**
- Extracts symbol addresses from shared libraries using the `nm` command [pyplugins/testing/uprobes_test.py:113-122]().
- Registers uprobes on `printf`, `strncmp`, `fopen`, and `getenv` [pyplugins/testing/uprobes_test.py:22-27]().
- Validates function arguments (e.g., `strncmp` strings) and return values [pyplugins/testing/uprobes_test.py:151-179]().
- Tests unregistration by handle [pyplugins/testing/uprobes_test.py:49-53]() and by name [pyplugins/testing/uprobes_test.py:56-60]().

**Title: UprobesTest Symbol and Hook Management**
```mermaid
graph LR
    subgraph "Symbol Resolution"
        StaticFiles["static_files config"]
        FindLib["_lookup_lib()<br/>glob dylibs"]
        NmCommand["nm -D --defined-only"]
        SymbolDict["symbols dict:<br/>{name: offset}"]
    end
    
    subgraph "Uprobe Registration"
        UprobeDecorator["@uprobes.uprobe<br/>path, symbol, process_filter"]
        UretprobeDecorator["@uprobes.uretprobe<br/>path, symbol, process_filter"]
        CallbackFn["uprobe_printf()<br/>uprobe_printf_ret()"]
    end
    
    subgraph "Guest Execution"
        GuestCall["libc.printf(...)"]
        EntryHook["uprobe_printf:<br/>validate args"]
        ReturnHook["uprobe_printf_ret:<br/>validate retval"]
        WriteFile["write to<br/>uprobe_printf_test.txt"]
    end
    
    StaticFiles --> FindLib
    FindLib --> NmCommand
    NmCommand --> SymbolDict
    
    SymbolDict --> UprobeDecorator
    UprobeDecorator --> CallbackFn
    UretprobeDecorator --> CallbackFn
    
    GuestCall --> EntryHook
    EntryHook --> ReturnHook
    ReturnHook --> WriteFile
```
**Sources:** [pyplugins/testing/uprobes_test.py:15-182](), [tests/unit_tests/test_target/patches/tests/uprobes.yaml:58-99]()

### KFFITest Plugin

The `KFFITest` plugin validates kernel function foreign interface (KFFI) capabilities, testing the ability to call kernel functions, read complex types, and register callbacks from host-side Python.

**Key Operations:**
1. **Direct Calls:** Invokes kernel functions like `igloo_test_function` and `igloo_printk` [pyplugins/testing/kffi_test.py:49-53]().
2. **Type Marshalling:** Tests deep initialization of nested structs and arrays (e.g., `struct list_head[2]`) [pyplugins/testing/kffi_test.py:60-67]().
3. **Memory Management:** Verifies auto-marshalling of `BoundTypeInstance` to kernel functions [pyplugins/testing/kffi_test.py:79-85]().
4. **Host Callbacks:** Registers host callbacks using `kffi.callback` and verifies they receive correct arguments when invoked from the guest [pyplugins/testing/kffi_test.py:113-120]().
5. **Deref and Casting:** Explicitly casts integers to pointers and dereferences them using `kffi.deref` [pyplugins/testing/kffi_test.py:136-145]().

**Sources:** [pyplugins/testing/kffi_test.py:21-160](), [tests/unit_tests/test_target/patches/tests/kffi.yaml:1-34]()

### SyscallTest Plugin

The `SyscallTest` plugin validates syscall interception capabilities, including argument filtering, return value modification, and syscall skipping.

**Test Coverage:**
- **Filtering:** Uses `ValueFilter` for exact matches, ranges, and bitmasks [pyplugins/testing/syscall_test.py:111-140]().
- **String Filtering:** Validates `string_exact`, `string_contains`, and `startswith` filters on syscall path arguments [pyplugins/testing/syscall_test.py:47-68]().
- **Intervention:** Tests skipping syscall execution by setting `syscall.skip_syscall = True` and providing a custom `syscall.retval` [pyplugins/testing/syscall_test.py:105-110]().
- **Unregistration:** Verifies that hooks can be unregistered by handle [pyplugins/testing/syscall_test.py:92-98]() or by function name [pyplugins/testing/syscall_test.py:88-90]().

**Sources:** [pyplugins/testing/syscall_test.py:18-155](), [tests/unit_tests/test_target/patches/tests/syscall.yaml:1-107]()

### PortalTest and PortalcallTest

These plugins validate the low-level communication channels between the guest and host.

- **PortalTest:** Exercises the `osi` and `mem` APIs to walk process callstacks [pyplugins/testing/portal_test.py:23-48](), validate memory read/write consistency [pyplugins/testing/portal_test.py:60-88](), and inspect process mappings [pyplugins/testing/portal_test.py:109-126]().
- **PortalcallTest:** Specifically validates the `portalcall` mechanism (hypercall-like interface) by verifying that magic numbers and multiple arguments are passed correctly from guest to host [pyplugins/testing/portalcall_test.py:22-58]().

**Sources:** [pyplugins/testing/portal_test.py:9-179](), [pyplugins/testing/portalcall_test.py:16-83]()

### VPN and Network Verification

The `VPNTest` plugin validates that the `VPN` plugin correctly bridges guest traffic. It listens for `on_bind` events [pyplugins/testing/vpn_test.py:25]() and attempts to connect to the guest's HTTP and UDP services from the host side [pyplugins/testing/vpn_test.py:41-74]().

**Sources:** [pyplugins/testing/vpn_test.py:18-87](), [tests/unit_tests/test_target/patches/tests/netbinds.yaml:1-20]()

## Verifier Plugin and Strategies

The `verifier` plugin provides a declarative way to assert test success. It is configured in the test patches and runs after the guest execution ends.

### Condition Types
The verifier supports several condition types:
- `file_contains`: Asserts that a specific string exists in a file [tests/unit_tests/test_target/patches/tests/syscall.yaml:6-8]().
- `file_not_contains`: Asserts that a string does NOT exist (e.g., verifying a failure path was not taken) [tests/unit_tests/test_target/patches/tests/syscall.yaml:21-24]().
- `file_exists` / `file_not_exists`: Checks for the presence of output artifacts.

### Configuration Example
```yaml
# From tests/unit_tests/test_target/patches/tests/syscall.yaml:3-12
plugins:
  verifier:
    conditions:
      syscall_hypervisor_test:
        type: file_contains
        file: syscall_test.txt
        string: "Syscall clone test: passed"
      syscall_getpid_test:
        type: file_contains
        file: syscall_test.txt
        string: "Syscall getpid test: passed"
```

### Verification Logic Flow
1. **Test Plugin Execution:** During the run, plugins like `SyscallTest` write status strings to files in the `outdir` [pyplugins/testing/syscall_test.py:117-119]().
2. **Post-Run Check:** Once PANDA exits, the `verifier` plugin iterates through its configured `conditions`.
3. **Result Generation:** It checks the files in the output directory against the conditions and generates a JUnit-compatible XML report.

**Sources:** [tests/unit_tests/test_target/patches/tests/syscall.yaml:3-61](), [tests/unit_tests/test_target/patches/tests/uprobes.yaml:3-56](), [tests/unit_tests/test_target/base_config.yaml:57-71]()

---

# Page: Development and Deployment

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [.github/workflows/publish.yaml](.github/workflows/publish.yaml)
- [.github/workflows/test_schema.yaml](.github/workflows/test_schema.yaml)
- [Dockerfile](Dockerfile)
- [docs/schema_doc.md](docs/schema_doc.md)
- [src/penguin/penguin_config/gen_docs.py](src/penguin/penguin_config/gen_docs.py)
- [src/penguin/penguin_config/structure.py](src/penguin/penguin_config/structure.py)
- [src/penguin/penguin_run.py](src/penguin/penguin_run.py)

</details>



This document provides a comprehensive guide for developers contributing to the Penguin firmware rehosting platform. It covers the Docker multi-stage build system, CI/CD pipelines, documentation generation, local development workflows, and code quality practices.

The build system uses Docker BuildKit with sophisticated caching strategies, tests across 10 CPU architectures, automatically generates configuration schema documentation from Pydantic models, and supports local package overrides for development. Understanding these systems is essential for contributing to Penguin or deploying custom builds.

## Docker Multi-Stage Build

The Penguin container uses a multi-stage Dockerfile with several distinct build stages, each responsible for compiling or fetching specific dependencies. The final `penguin` stage assembles all artifacts into a single container image. For detailed stage definitions, see [Docker Multi-Stage Build](#8.1).

### Multi-Stage Build Pipeline

**Build Stage Flow**

```mermaid
graph TD
    subgraph rust_builder["rust_builder (FROM rust:1.86)"]
        vhost["vhost-device-vsock<br/>/usr/local/bin/vhost-device-vsock"]
        binwalk_rust["binwalk<br/>/usr/local/bin/binwalk"]
        fw2tar_bin["fw2tar<br/>/usr/local/bin/fw2tar"]
    end
    
    subgraph downloader["downloader (FROM ubuntu:22.04)"]
        get_release["get_release.sh script"]
        panda_debs["pandare.deb + pandare-plugins.deb<br/>from GitHub releases"]
        kernels["kernels-latest.tar.gz<br/>→ /igloo_static/kernels/"]
        busybox["busybox-latest.tar.gz<br/>→ /igloo_static/"]
        console_pkg["console.tar.gz<br/>→ /igloo_static/console/"]
        libnvram_pkg["libnvram source<br/>→ /igloo_static/libnvram/"]
        vpn_pkg["vpn.tar.gz<br/>→ /igloo_static/vpn/"]
        hyperfs_pkg["hyperfs.tar.gz<br/>→ /igloo_static/dylibs/"]
        guesthopper_pkg["guesthopper.tar.gz<br/>→ /igloo_static/guesthopper/"]
        igloo_driver["igloo_driver.tar.gz<br/>→ /igloo_static/kernels/*/"]
        musl_headers["musl-headers<br/>for cross-compilation"]
        ltrace_proto["ltrace prototypes<br/>→ /tmp/ltrace/"]
    end
    
    subgraph cross_builder["cross_builder (FROM rehosting/embedded-toolchains)"]
        hypercall["send_hypercall<br/>guest-utils/native/out/"]
        native_utils["Native guest utilities<br/>compiled for 14 architectures"]
    end
    
    subgraph nmap_builder["nmap_builder (FROM ubuntu:22.04)"]
        nmap_build["nmap custom build"]
    end
    
    subgraph penguin["penguin (FROM ubuntu:22.04)"]
        final_assembly["Final assembly:<br/>/igloo_static/<br/>/pkg/ (penguin module)<br/>/pyplugins/<br/>/docs/"]
    end
    
    vhost --> penguin
    binwalk_rust --> penguin
    fw2tar_bin --> penguin
    
    get_release --> kernels
    get_release --> busybox
    get_release --> console_pkg
    get_release --> vpn_pkg
    get_release --> hyperfs_pkg
    get_release --> guesthopper_pkg
    get_release --> igloo_driver
    
    panda_debs --> penguin
    kernels --> penguin
    busybox --> penguin
    console_pkg --> penguin
    libnvram_pkg --> penguin
    vpn_pkg --> penguin
    hyperfs_pkg --> penguin
    guesthopper_pkg --> penguin
    igloo_driver --> penguin
    musl_headers --> penguin
    ltrace_proto --> penguin
    
    hypercall --> penguin
    native_utils --> penguin
    nmap_build --> penguin
```

**Sources:** [Dockerfile:23-607]()

### Build Stages and Dependencies

Each build stage has a specific purpose and produces distinct artifacts:

| Stage | Base Image | Purpose | Key Outputs | Line Reference |
|-------|------------|---------|-------------|----------------|
| `rust_builder` | `rust:1.86` | Compile Rust tools with static linking | `vhost-device-vsock`, `binwalk`, `fw2tar` | [Dockerfile:28-48]() |
| `downloader` | `ubuntu:22.04` | Fetch pre-built dependencies from CI releases | Kernels, busybox, vpn, hyperfs, guesthopper, libnvram | [Dockerfile:52-175]() |
| `cross_builder` | `rehosting/embedded-toolchains` | Cross-compile guest utilities | `send_hypercall` binaries for 14 architectures | [Dockerfile:177-182]() |
| `nmap_builder` | `ubuntu:22.04` | Build custom nmap (optional, requires SSH) | Enhanced nmap with custom features | [Dockerfile:184-220]() |
| `penguin` | `ubuntu:22.04` | Final assembly stage | Complete Penguin container | [Dockerfile:340-607]() |

**Sources:** [Dockerfile:23-607]()

### Dependency Versioning System

Build arguments define pinned versions for all major dependencies:

```dockerfile
ARG VPN_VERSION="1.0.25"
ARG BUSYBOX_VERSION="0.0.15"
ARG LINUX_VERSION="3.5.18-beta"
ARG IGLOO_DRIVER_VERSION="0.0.44"
ARG LIBNVRAM_VERSION="0.0.23"
ARG CONSOLE_VERSION="1.0.7"
ARG GUESTHOPPER_VERSION="1.0.20"
ARG HYPERFS_VERSION="0.0.44"
ARG PANDA_VERSION="pandav0.0.49"
ARG PANDANG_VERSION="0.0.38"
ARG FW2TAR_TAG="v2.0.6"
```

The `get_release.sh` helper script fetches these versioned artifacts from GitHub releases, enabling reproducible builds while allowing version bumps through build arguments.

**Sources:** [Dockerfile:1-21](), [Dockerfile:68]()

## CI/CD Pipeline

Penguin uses three GitHub Actions workflows to manage code quality, testing, and releases. All workflows run on custom `rehosting-arc` runners that have access to an internal Harbor registry for caching. For details, see [CI/CD Pipeline](#8.2).

### Pull Request Testing Workflow (build.yaml)

**Workflow: Complete Testing Pipeline**

```mermaid
graph TD
    subgraph trigger["Trigger"]
        pr["Pull request to main<br/>(non-draft)"]
    end
    
    subgraph changes_job["changes job"]
        paths_filter["dorny/paths-filter@v3"]
        run_lint["outputs.run_lint"]
        run_tests["outputs.run_tests"]
    end
    
    subgraph lint_job["lint job (needs: changes)"]
        setup_python["Setup Python 3.10.12"]
        install_flake8["Install flake8, lintly"]
        flake8_cmd["flake8 | lintly"]
    end
    
    subgraph build_container_job["build_container job (needs: changes, lint)"]
        trust_cert["Trust Harbor self-signed cert"]
        buildx_setup["Docker Buildx with BuildKit"]
        harbor_login["Login to Harbor registry"]
        build_push["Build and push SHA-tagged image"]
    end
    
    subgraph run_tests_job["run_tests job matrix (needs: changes, build_container)"]
        test_matrix["Matrix: 10 architectures<br/>armel, mipsel, mipseb, mips64el,<br/>mips64eb, powerpc64, loongarch64,<br/>aarch64, x86_64, riscv64"]
        pull_image["Pull SHA-tagged image via Buildx"]
        basic_test["tests/unit_tests/basic_target/test.py"]
        kernel_test["tests/unit_tests/test_target/test.py"]
    end
    
    pr --> paths_filter
    paths_filter --> run_lint
    paths_filter --> run_tests
    
    run_lint --> setup_python
    setup_python --> install_flake8
    install_flake8 --> flake8_cmd
    
    flake8_cmd --> trust_cert
    trust_cert --> buildx_setup
    buildx_setup --> harbor_login
    harbor_login --> build_push
    
    build_push --> test_matrix
    test_matrix --> pull_image
    pull_image --> basic_test
    basic_test --> kernel_test
```

**Sources:** [.github/workflows/build.yaml:1-230]()

### Release Publishing Workflow (publish.yaml)

The `publish.yaml` workflow triggers on pushes to `main`. It increments the semantic version, builds the production container, and deploys documentation.

**Sources:** [.github/workflows/publish.yaml:1-175]()

## Schema Generation and Documentation

Penguin automatically generates configuration schema documentation from Pydantic models. This ensures the documentation stays synchronized with code changes and provides machine-readable schema for validation. For details, see [Schema Generation and Documentation](#8.3).

### Schema Documentation Generator (gen_docs.py)

**Documentation Generation Flow**

```mermaid
graph TD
    subgraph pydantic_models["Pydantic Models (structure.py)"]
        Main["Main"]
        Core["Core"]
        Pseudofile["Pseudofile"]
        Plugin["Plugin"]
    end
    
    subgraph gen_docs_module["gen_docs.py"]
        DocsField["DocsField dataclass"]
        from_type["DocsField.from_type()"]
        from_field["DocsField.from_field()"]
        gen_docs_func["gen_docs() recursive"]
        gen_docs_field["gen_docs_field()"]
    end
    
    subgraph output["Output Formats"]
        markdown_docs["schema_doc.md<br/>(Markdown documentation)"]
        yaml_schema["config_schema.yaml<br/>(JSON Schema as YAML)"]
    end
    
    Main --> from_type
    Core --> from_type
    Pseudofile --> from_type
    Plugin --> from_type
    
    from_type --> DocsField
    from_field --> DocsField
    DocsField --> gen_docs_func
    gen_docs_func --> gen_docs_field
    
    gen_docs_func --> markdown_docs
    Main --> yaml_schema
```

**Sources:** [src/penguin/penguin_config/gen_docs.py:1-210](), [src/penguin/penguin_config/structure.py:1-226]()

### Schema Validation Workflow (test_schema.yaml)

The `test_schema.yaml` workflow ensures `docs/schema_doc.md` is always up-to-date with the code in `src/penguin/penguin_config/structure.py`.

**Sources:** [.github/workflows/test_schema.yaml:1-22]()

## Development Mode and Debugging

Penguin supports local development workflows through editable Python installations and local package overrides. For details, see [Development Mode and Debugging](#8.4).

### Local Package Override System

Developers can override specific components (like kernels or the VPN) by placing them in a `local_packages/` directory before building the Docker image. The build process detects these and appends a `+localpackages` suffix to the version string.

**Sources:** [Dockerfile:516-582]()

### Editable Python Installation

The penguin Python package is installed in editable mode (`pip install -e /pkg`), allowing developers to mount their host `src` directory into the container for live code updates.

**Sources:** [Dockerfile:494-496]()

## Code Quality and Testing Standards

Penguin enforces strict linting and testing standards through CI/CD gates. For details, see [Code Quality and Testing Standards](#8.5).

- **Linting:** Uses `flake8` and `lintly` for automated PR feedback.
- **Testing:** Comprehensive test suite in `tests/unit_tests/` executed across multiple architectures.

**Sources:** [.github/workflows/build.yaml:39-75](), [.github/workflows/build.yaml:130-230]()

---

# Page: Docker Multi-Stage Build

# Docker Multi-Stage Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test_schema.yaml](.github/workflows/test_schema.yaml)
- [Dockerfile](Dockerfile)
- [docs/schema_doc.md](docs/schema_doc.md)
- [src/penguin/penguin_config/gen_docs.py](src/penguin/penguin_config/gen_docs.py)
- [src/penguin/penguin_config/structure.py](src/penguin/penguin_config/structure.py)
- [src/penguin/penguin_run.py](src/penguin/penguin_run.py)
- [tests/comprehensive/.gitignore](tests/comprehensive/.gitignore)
- [tests/comprehensive/_in_container_run.sh](tests/comprehensive/_in_container_run.sh)
- [tests/perf-regress.sh](tests/perf-regress.sh)
- [tests/unit_tests/.gitignore](tests/unit_tests/.gitignore)

</details>



The Penguin Docker container uses a sophisticated multi-stage build architecture defined in [Dockerfile:1-607]() to assemble the complete firmware rehosting environment. This design compartmentalizes build responsibilities, optimizes for both build time and final image size, and manages complex dependencies across multiple toolchains.

The build process assembles components from 9 distinct stages before producing the final `penguin` image. For information about CI/CD workflows that use this build system, see page 8.2. For runtime execution details, see page 3.4.

## Build Stage Architecture

The Dockerfile defines 9 build stages that execute in parallel where possible, then combine their outputs into the final `penguin` stage:

```mermaid
graph TD
    rust_builder["rust_builder<br/>Lines 28-48"]
    downloader["downloader<br/>Lines 52-175"]
    python_builder["python_builder<br/>Lines 223-277"]
    version_generator["version_generator<br/>Lines 279-290"]
    fw2tar_dep_builder["fw2tar_dep_builder<br/>Lines 293-312"]
    e2fsprogs_builder["e2fsprogs_builder<br/>Lines 315-337"]
    nmap_builder["nmap_builder<br/>Lines 184-220"]
    cross_builder["cross_builder<br/>Lines 177-182"]
    go_builder["go (dwarf2json)<br/>Lines 23-26"]
    
    penguin["penguin<br/>Lines 340-607<br/>Final Assembly"]
    
    rust_builder -->|"COPY --from"| penguin
    downloader -->|"COPY --from"| penguin
    python_builder -->|"COPY --from"| penguin
    version_generator -->|"COPY --from"| penguin
    fw2tar_dep_builder -->|"COPY --from"| penguin
    e2fsprogs_builder -->|"COPY --from"| penguin
    nmap_builder -->|"COPY --from"| penguin
    cross_builder -->|"COPY --from"| penguin
    go_builder -->|"COPY --from"| penguin
```

Each stage is based on specific base images and produces artifacts that are selectively copied into the final container, minimizing image size by excluding build tools and intermediate files.

**Sources:** [Dockerfile:23-607]()

## Rust Builder Stage

The `rust_builder` stage compiles statically-linked Rust binaries using the `rust:1.86` base image [Dockerfile:28]():

```mermaid
graph TD
    base["FROM rust:1.86"]
    
    binwalk["cargo install binwalk<br/>x86_64-unknown-linux-gnu"]
    fw2tar["cargo install fw2tar<br/>Tag: FW2TAR_TAG"]
    vhost["cargo build vhost-device-vsock<br/>Tag: VHOST_DEVICE_VERSION<br/>Target: release/vhost-device-vsock"]
    
    base --> binwalk
    base --> fw2tar
    base --> vhost
    
    final_binwalk["/usr/local/bin/binwalk"]
    final_fw2tar["/usr/local/bin/fw2tar"]
    final_vhost["/usr/local/bin/vhost-device-vsock"]
    
    binwalk --> final_binwalk
    fw2tar --> final_fw2tar
    vhost --> final_vhost
```

Build configuration details:

| Binary | Source | Build Flags | Destination in Final Image |
|--------|--------|-------------|---------------------------|
| `binwalk` | crates.io | `--target x86_64-unknown-linux-gnu --locked` [Dockerfile:36]() | `/usr/local/bin/binwalk` [Dockerfile:436]() |
| `fw2tar` | github.com/rehosting/fw2tar | `--tag ${FW2TAR_TAG}` [Dockerfile:39-41]() | `/usr/local/bin/fw2tar` [Dockerfile:435]() |
| `vhost-device-vsock` | github.com/rust-vmm/vhost-device | `RUSTFLAGS="-C target-feature=+crt-static"` [Dockerfile:43-47]() | `/usr/local/bin/vhost-device-vsock` [Dockerfile:446]() |

The `vhost-device-vsock` binary enables VSOCK communication for the VPN plugin at runtime. Static linking ensures these tools work regardless of host libc version.

**Sources:** [Dockerfile:28-48](), [Dockerfile:435-446]()

## Downloader Stage

The `downloader` stage fetches pre-built dependencies from GitHub releases and external repositories [Dockerfile:52](). It uses the helper script `/get_release.sh` to download artifacts from CI builds [Dockerfile:68]():

```mermaid
graph TD
    base["FROM ubuntu:22.04<br/>+ wget, curl, bzip2, ca-certificates"]
    
    get_release["/get_release.sh<br/>rehosting/{repo} {version} {artifact}"]
    
    subgraph "PANDA Components"
        panda_deb["pandare.deb<br/>PANDA_VERSION"]
        panda_plugins["pandare-plugins.deb<br/>PANDANG_VERSION"]
    end
    
    subgraph "Penguin CI Artifacts"
        kernels["/igloo_static/kernels<br/>LINUX_VERSION"]
        busybox["/igloo_static/utils.bin<br/>BUSYBOX_VERSION"]
        console["/igloo_static/console<br/>CONSOLE_VERSION"]
        libnvram["/igloo_static/libnvram<br/>LIBNVRAM_VERSION"]
        vpn["/igloo_static/vpn<br/>VPN_VERSION"]
        hyperfs["/igloo_static/hyperfs<br/>HYPERFS_VERSION"]
        guesthopper["/igloo_static/guesthopper<br/>GUESTHOPPER_VERSION"]
        igloo_driver["/igloo_static/igloo_driver<br/>IGLOO_DRIVER_VERSION"]
    end
    
    subgraph "External Tools"
        ripgrep["/tmp/ripgrep.deb<br/>RIPGREP_VERSION"]
        glow["/tmp/glow.deb<br/>GLOW_VERSION"]
        gum["/tmp/gum.deb<br/>GUM_VERSION"]
    end
    
    subgraph "Build Resources"
        musl["/igloo_static/musl-headers<br/>MUSL_VERSION"]
        ltrace["/tmp/ltrace<br/>LTRACE_PROTOTYPES_VERSION"]
    end
    
    base --> get_release
    get_release --> kernels
    get_release --> busybox
    get_release --> console
    get_release --> vpn
```

Version management via ARG directives:

| Component | Version ARG | Download Method | Destination |
|-----------|-------------|-----------------|-------------|
| Kernels | `LINUX_VERSION` [Dockerfile:102]() | get_release.sh → rehosting/linux_builder [Dockerfile:103]() | `/igloo_static/kernels/` |
| BusyBox | `BUSYBOX_VERSION` [Dockerfile:107]() | get_release.sh → rehosting/busybox [Dockerfile:108]() | `/igloo_static/utils.bin/` |
| PANDA | `PANDA_VERSION` [Dockerfile:81]() | Direct download from panda-re/qemu [Dockerfile:84-85]() | `/tmp/pandare.deb` |
| VPN | `VPN_VERSION` [Dockerfile:138]() | get_release.sh → rehosting/vpnguin [Dockerfile:139]() | `/igloo_static/vpn/` |
| libnvram | `LIBNVRAM_VERSION` [Dockerfile:119]() | GitHub archive [Dockerfile:120]() | `/igloo_static/libnvram/` |

The `get_release.sh` script queries GitHub's API to download specific tagged releases from the rehosting organization's CI artifacts.

**Sources:** [Dockerfile:52-175]()

## Python Builder Stage

The `python_builder` stage pre-builds Python wheels to accelerate final image installation and enable build caching [Dockerfile:223](). It uses `pip wheel` with a cache mount for efficiency [Dockerfile:276]():

```mermaid
graph LR
    base["FROM ubuntu:22.04<br/>python3-pip, liblzo2-dev"]
    
    pandang["pandare2-PANDANG_VERSION.whl<br/>Downloaded from panda-ng releases"]
    
    wheel_cmd["pip wheel --wheel-dir /app/wheels"]
    
    dependencies["angr<br/>beautifulsoup4<br/>coloredlogs<br/>angr-targets<br/>pandare2<br/>pydantic<br/>pyelftools<br/>binwalk<br/>python-magic<br/>+30 more packages"]
    
    wheels["/app/wheels/<br/>*.whl files"]
    
    base --> pandang
    base --> wheel_cmd
    wheel_cmd --> dependencies
    dependencies --> wheels
```

Key Python dependencies built as wheels [Dockerfile:234-275]():

| Package Category | Examples | Purpose in Penguin |
|-----------------|----------|-------------------|
| Binary Analysis | `angr`, `pyelftools`, `lief` | Static analysis, ELF parsing |
| PANDA Integration | `pandare2` | Python bindings to QEMU/PANDA |
| Configuration | `pydantic`, `pyyaml`, `yamlcore` | Config schema validation |
| Firmware Extraction | `binwalk`, `jefferson`, `ubi_reader` | Filesystem extraction |
| Utilities | `coloredlogs`, `click`, `art` | CLI interface, logging |

The `--no-cache-dir` flag combined with Docker's `--mount=type=cache,target=/root/.cache/pip` allows pip's download cache to persist across builds while preventing cache from bloating the final image [Dockerfile:276]().

**Sources:** [Dockerfile:223-277](), [Dockerfile:413-420]()

## Additional Build Stages

### Version Generator Stage

Derives version information from Git metadata or `OVERRIDE_VERSION` build arg [Dockerfile:279-290]():

```mermaid
graph LR
    python_builder["FROM python_builder"]
    
    git_dir["COPY .git /app/.git"]
    
    override_check{"OVERRIDE_VERSION<br/>set?"}
    
    use_override["echo OVERRIDE_VERSION<br/>> /app/version.txt"]
    
    use_scm["setuptools_scm<br/>Extract from git tags"]
    
    version_file["/app/version.txt"]
    
    python_builder --> git_dir
    git_dir --> override_check
    override_check -->|Yes| use_override
    override_check -->|No| use_scm
    use_override --> version_file
    use_scm --> version_file
```

**Sources:** [Dockerfile:279-290](), [Dockerfile:493]()

### FW2TAR Dependency Builder

Builds firmware extraction tool dependencies including cramfs tools, unblob, and optionally custom fakeroot [Dockerfile:293-312]():

```mermaid
graph TD
    base["FROM ubuntu:22.04<br/>+ extraction tools"]
    
    fw2tar_clone["git clone fw2tar<br/>Tag: FW2TAR_TAG"]
    cramfs["git clone davidribyrne/cramfs<br/>make && make install"]
    unblob["git clone rehosting/unblob"]
    fakeroot["git clone rehosting/fakeroot<br/>Optional with SSH keys"]
    
    base --> fw2tar_clone
    base --> cramfs
    base --> unblob
    base --> fakeroot
```

**Sources:** [Dockerfile:293-312](), [Dockerfile:447-480]()

### E2fsprogs Builder

Compiles a modern version of e2fsprogs with `--with-libarchive` support for `mke2fs -d` (tarball population) [Dockerfile:315-337]():

```mermaid
graph LR
    base["FROM ubuntu:22.04<br/>build-essential<br/>libarchive-dev"]
    
    e2fs_git["git clone<br/>kernel.org/e2fsprogs"]
    
    configure["./configure<br/>--prefix=/opt/e2fsprogs<br/>--with-libarchive"]
    
    make["make && make install"]
    
    output["/opt/e2fsprogs/bin/mke2fs<br/>/opt/e2fsprogs/sbin/"]
    
    base --> e2fs_git
    e2fs_git --> configure
    configure --> make
    make --> output
```

This newer e2fsprogs is required for creating ext4 images directly from tarballs in `gen_image.py`, avoiding the need to mount filesystems.

**Sources:** [Dockerfile:315-337](), [Dockerfile:398-401]()

### Cross Builder Stage

Compiles guest utilities for multiple architectures using cross-compilation toolchains [Dockerfile:177]():

```mermaid
graph LR
    toolchains["FROM rehosting/embedded-toolchains:latest"]
    
    source["COPY guest-utils/native/ /source"]
    
    hypercall_h["wget hypercall.h<br/>from panda-re/libhc"]
    
    make["make all<br/>Cross-compile for all archs"]
    
    output["/source/out/<br/>send_hypercall.*"]
    
    toolchains --> source
    source --> hypercall_h
    hypercall_h --> make
    make --> output
```

The `embedded-toolchains` container provides cross-compilers. The Makefile in `guest-utils/native/` builds `send_hypercall` for each target architecture [Dockerfile:181]().

**Sources:** [Dockerfile:177-182](), [Dockerfile:433-434]()

### Nmap Builder Stage

Optionally builds a custom nmap version if SSH credentials are available [Dockerfile:184-220]():

```mermaid
graph TD
    base["FROM ubuntu:22.04"]
    
    ssh_check{"SSH keys<br/>available?"}
    
    clone["git clone<br/>git@github.com:rehosting/nmap"]
    
    deps["apt-get build-dep nmap"]
    
    build["./configure --prefix=/build/nmap<br/>make && make install"]
    
    marker["touch /build/nmap/etc/nmap/.custom"]
    
    fallback["mkdir /build/nmap<br/>Use system nmap"]
    
    base --> ssh_check
    ssh_check -->|Yes| clone
    clone --> deps
    deps --> build
    build --> marker
    ssh_check -->|No| fallback
```

The build uses `RUN --mount=type=ssh` to access private repositories [Dockerfile:195](). If unavailable, the final image falls back to system nmap from apt.

**Sources:** [Dockerfile:184-220](), [Dockerfile:427-428]()

## Final Assembly: Penguin Stage

The `penguin` stage assembles all components into the final container image [Dockerfile:340]():

```mermaid
graph TD
    base["FROM ubuntu:22.04<br/>BASE_IMAGE"]
    
    apt_install["apt-get install<br/>- PANDA runtime deps<br/>- fw2tar runtime deps<br/>- Python 3, pip<br/>- Development tools"]
    
    copy_debs["COPY --from=downloader<br/>/tmp/*.deb"]
    install_debs["dpkg -i pandare.deb<br/>pandare-plugins.deb<br/>ripgrep.deb glow.deb gum.deb"]
    
    copy_e2fs["COPY --from=e2fsprogs_builder<br/>/opt/e2fsprogs"]
    copy_wheels["COPY --from=python_builder<br/>/app/wheels"]
    install_wheels["pip install /wheels/*"]
    
    copy_static["COPY --from=downloader<br/>/igloo_static"]
    copy_nmap["COPY --from=nmap_builder<br/>/build/nmap"]
    copy_binaries["COPY --from=rust_builder<br/>binwalk, fw2tar, vhost-device-vsock"]
    copy_cross["COPY --from=cross_builder<br/>/source/out"]
    
    copy_source["COPY src/, pyplugins/, docs/"]
    copy_version["COPY --from=version_generator<br/>/app/version.txt"]
    
    install_penguin["pip install -e /pkg"]
    
    symlinks["Create /igloo_static symlinks<br/>for arch-specific binaries"]
    
    base --> apt_install
    apt_install --> copy_debs
    copy_debs --> install_debs
    install_debs --> copy_e2fs
    copy_e2fs --> copy_wheels
    copy_wheels --> install_wheels
    install_wheels --> copy_static
    copy_static --> copy_nmap
    copy_nmap --> copy_binaries
    copy_binaries --> copy_cross
    copy_cross --> copy_source
    copy_source --> copy_version
    copy_version --> install_penguin
    install_penguin --> symlinks
```

The assembly process follows this order to optimize layer caching:
1. Install system packages (changes infrequently) [Dockerfile:342-383]()
2. Install Python dependencies (wheels change when requirements change) [Dockerfile:413-420]()
3. Copy static resources (kernels, busybox, etc.) [Dockerfile:422-426]()
4. Copy source code (changes frequently) [Dockerfile:485-491]()
5. Create runtime symlink structure [Dockerfile:583-605]()

**Sources:** [Dockerfile:340-607]()

### Static Resource Organization

The final stage creates symlink structures for architecture-specific binaries [Dockerfile:583-605]():

```bash
# Lines 583-605: Create symlinks for each architecture
for arch in "aarch64" "armel" "loongarch64" "mipsel" ...; do
    for file in /igloo_static/"$arch"/* ; do
        ln -s "$file" /igloo_static/utils.bin/"$(basename "$file")"."$arch"
    done
done
```

This allows runtime code to select binaries by architecture.

**Sources:** [Dockerfile:583-605]()

## Local Package Override System

The build supports rapid development iteration via `./local_packages/` directory [Dockerfile:510](). When present, specific components are replaced during the build:

```mermaid
graph TD
    check["COPY ./local_package[s] /tmp/local_packages<br/>Optional - fails gracefully"]
    
    subgraph "Supported Overrides"
        console["console.tar.gz<br/>→ /igloo_static/console"]
        kernels["kernels-latest.tar.gz<br/>→ /igloo_static/kernels"]
        pandare["pandare_22.04.deb<br/>→ dpkg -i"]
        plugins["pandare-plugins_22.04.deb<br/>→ dpkg -i"]
        vpn["vpn.tar.gz<br/>→ /igloo_static/vpn"]
        busybox["busybox-latest.tar.gz<br/>→ /igloo_static/utils.bin"]
        hyperfs["hyperfs.tar.gz<br/>→ /igloo_static/hyperfs"]
        libnvram["libnvram-latest.tar.gz<br/>→ /igloo_static/libnvram"]
        pandare2["pandare2-*.whl<br/>→ pip install"]
        guesthopper["guesthopper.tar.gz<br/>→ /igloo_static/guesthopper"]
        igloo_driver["igloo_driver.tar.gz<br/>→ /igloo_static/kernels"]
        nmap["nmap.tar.gz<br/>→ /build/nmap"]
    end
    
    version_tag["Used packages appended to<br/>/pkg/penguin/version.txt<br/>+localpackages=console,kernels,..."]
    
    check --> console
    check --> kernels
    check --> pandare
    check --> vpn
    console --> version_tag
    kernels --> version_tag
```

Example workflow:
1. Build modified console: `tar cvzf console.tar.gz -C /console/build .`
2. Place in `./local_packages/console.tar.gz`
3. Rebuild container: `docker build -t penguin:dev .`
4. The version string becomes `v1.2.3+localpackages=console` [Dockerfile:511-581]()

**Sources:** [Dockerfile:510-582]()

## Performance Optimization

### Build Cache Strategy

The multi-stage build is optimized for Docker layer caching:

1. **Stable base layers**: OS packages and external dependencies change infrequently [Dockerfile:342-383]()
2. **Intermediate caching**: Python wheels are built in a dedicated stage with cache mounts [Dockerfile:276]()
3. **Local development**: `local_packages` override system for rapid iteration without downloading from CI [Dockerfile:510-582]()

### Resource Management

The build process manages large binary dependencies efficiently:

- **Parallel downloads**: External resources fetched concurrently in the `downloader` stage [Dockerfile:52-175]()
- **Staged assembly**: Components built independently then combined [Dockerfile:422-480]()
- **Size optimization**: Multi-stage build discards intermediate build tools by only copying required artifacts into the final stage [Dockerfile:340-607]()

**Sources:** [Dockerfile:1-607]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [.github/workflows/publish.yaml](.github/workflows/publish.yaml)

</details>



This document describes the Continuous Integration and Continuous Deployment (CI/CD) pipeline implemented through GitHub Actions workflows. The pipeline validates pull requests, runs multi-architecture tests, and publishes versioned releases with documentation. For details on the Docker build stages themselves, see [8.1 Docker Multi-Stage Build](). For information about the test architecture, see [7.1 Test Architecture and Execution]().

## Overview

The CI/CD pipeline consists of two primary GitHub Actions workflows:

| Workflow | File | Trigger | Purpose |
|----------|------|---------|---------|
| Test Container | `.github/workflows/build.yaml` | Pull requests to `main` | Lint code, build container, run tests across 10 architectures |
| Release Container | `.github/workflows/publish.yaml` | Push to `main` | Build and publish release, generate documentation, create GitHub release |

Both workflows use a Harbor registry for internal caching and build artifacts, with the publish workflow additionally pushing to Docker Hub for public distribution.

**Workflow Relationships**

```mermaid
graph TB
    PR["Pull Request<br/>to main"]
    Push["Push to<br/>main branch"]
    
    subgraph "build.yaml"
        Changes["changes job<br/>paths-filter"]
        Lint["lint job<br/>flake8 + lintly"]
        BuildContainer["build_container job<br/>Docker build + push"]
        RunTests["run_tests job<br/>Matrix: 10 archs"]
    end
    
    subgraph "publish.yaml"
        Version["Get version<br/>version-increment"]
        BuildRelease["build_container job<br/>Build + tag + push"]
        Schema["Generate schema<br/>gen_docs.py"]
        Docs["Build docs<br/>Sphinx"]
        Release["Create release<br/>GitHub Release"]
        Pages["deploy_static job<br/>GitHub Pages"]
    end
    
    subgraph "Registries"
        Harbor["Harbor Registry<br/>harbor.harbor.svc.cluster.local<br/>Caching + Internal"]
        DockerHub["Docker Hub<br/>rehosting/penguin<br/>Public Release"]
        GHPages["GitHub Pages<br/>Documentation Site"]
    end
    
    PR --> Changes
    Changes -->|run_lint| Lint
    Changes -->|run_tests| BuildContainer
    Lint --> BuildContainer
    BuildContainer --> Harbor
    BuildContainer --> RunTests
    RunTests -->|JUnit XML| RunTests
    
    Push --> Version
    Version --> BuildRelease
    BuildRelease --> Harbor
    BuildRelease --> DockerHub
    BuildRelease --> Schema
    BuildRelease --> Docs
    Schema --> Release
    Docs --> Release
    Docs --> Pages
    Pages --> GHPages
```

Sources: [.github/workflows/build.yaml:1-230](), [.github/workflows/publish.yaml:1-208]()

## Build Workflow (build.yaml)

The build workflow validates pull requests through linting, container building, and comprehensive multi-architecture testing. It runs only for non-draft pull requests [.github/workflows/build.yaml:17]().

### Triggers and Change Detection

The workflow triggers on pull requests targeting the `main` branch [.github/workflows/build.yaml:3-6](). The `changes` job uses `dorny/paths-filter@v3` to determine what changed and conditionally execute downstream jobs [.github/workflows/build.yaml:16-38]():

| Output | Condition | Purpose |
|--------|-----------|---------|
| `run_lint` | Any `.py` file changed | Enable linting job |
| `run_tests` | Any file changed except docs, `.github`, `README.md`, `LICENSE`, `.gitignore` | Enable build and test jobs |

This optimization prevents unnecessary work when only documentation changes [.github/workflows/build.yaml:29-36]().

### Linting Job

The `lint` job runs on the `rehosting-arc` runner and executes `flake8` with `lintly` integration for inline PR comments [.github/workflows/build.yaml:39-74]():

**Linting Process**

```mermaid
graph LR
    Setup["Setup Python 3.10.12"]
    Install["pip install<br/>flake8 lintly markupsafe"]
    Internal["Internal PR?<br/>head.repo == repository"]
    Flake8Internal["flake8 | lintly"]
    Flake8External["flake8 only"]
    
    Setup --> Install
    Install --> Internal
    Internal -->|Yes| Flake8Internal
    Internal -->|No| Flake8External
    
    Flake8Internal -.->|Uses| GHToken["GITHUB_TOKEN<br/>for PR comments"]
```

The job handles large diffs gracefully by bypassing failures when `lintly` reports that the "diff exceeded the maximum number of lines" [.github/workflows/build.yaml:60-68]().

Sources: [.github/workflows/build.yaml:39-74]()

### Container Build Job

The `build_container` job builds the Docker image and pushes it to Harbor with the tag `rehosting/penguin:${{ github.sha }}` [.github/workflows/build.yaml:76-128]().

**Registry Configuration**

The workflow uses environment variables to configure registry access [.github/workflows/build.yaml:8-13]():

```yaml
REGISTRY: harbor.harbor.svc.cluster.local
USER: external
CACHE: harbor.harbor.svc.cluster.local/proxy
TARGET: harbor.harbor.svc.cluster.local/external
```

**Build Process with Caching**

```mermaid
graph TB
    Checkout["Checkout code<br/>actions/checkout@v4"]
    Trust["Trust Harbor cert<br/>openssl + update-ca-certificates"]
    Buildx["Setup Docker Buildx<br/>docker/setup-buildx-action@v3<br/>BuildKit with insecure registry"]
    Login["Login to Harbor<br/>docker/login-action@v3"]
    Build["Build and Push<br/>docker/build-push-action@v6"]
    
    subgraph "Cache Strategy"
        CacheFrom1["cache (main builds)"]
        CacheFrom2["cache-PR-N (this PR)"]
        CacheFrom3["cache_last_published"]
        CacheTo1["cache (update main)"]
        CacheTo2["cache-PR-N (update PR)"]
    end
    
    Checkout --> Trust
    Trust --> Buildx
    Buildx --> Login
    Login --> Build
    
    CacheFrom1 --> Build
    CacheFrom2 --> Build
    CacheFrom3 --> Build
    Build --> CacheTo1
    Build --> CacheTo2
```

The build uses a sophisticated multi-level caching strategy:
- `cache`: Main cache updated by all PR builds [.github/workflows/build.yaml:123]().
- `cache-PR-{number}`: Per-PR cache for incremental builds [.github/workflows/build.yaml:124]().
- `cache_last_published`: Last successful publish as fallback [.github/workflows/build.yaml:125]().

Sources: [.github/workflows/build.yaml:76-128]()

### Multi-Architecture Testing

The `run_tests` job executes tests across a matrix of 10 architectures in parallel with `fail-fast: false` to collect results from all architectures [.github/workflows/build.yaml:130-229]().

**Test Matrix Architecture**

| Architecture | Description |
|--------------|-------------|
| `armel`, `mipsel`, `mipseb`, `mips64el`, `mips64eb`, `powerpc64`, `loongarch64`, `aarch64`, `x86_64`, `riscv64` | Full matrix of supported PANDA/QEMU guest architectures |

**Test Execution Flow**

```mermaid
sequenceDiagram
    participant GHA as GitHub Actions
    participant Setup as Setup Steps
    participant Buildx as Docker Buildx
    participant Harbor as Harbor Registry
    participant Docker as Local Docker
    participant BasicTest as basic_target/test.py
    participant FullTest as test_target/test.py
    participant Reporter as test-reporter
    
    GHA->>Setup: Setup Python 3.10.12
    GHA->>Setup: pip install click pyyaml
    GHA->>Setup: Checkout code
    GHA->>Setup: Trust Harbor certificate
    GHA->>Buildx: Setup with insecure registry
    GHA->>Harbor: Login (docker/login-action)
    
    Note over Buildx,Docker: Pull via Buildx to bypass SSL
    Buildx->>Harbor: Pull image:SHA via BuildKit
    Buildx->>Docker: Load as rehosting/penguin:latest
    
    GHA->>BasicTest: timeout 10m test.py --arch ARCH
    BasicTest-->>GHA: Basic test results
    
    GHA->>FullTest: timeout 10m test.py --arch ARCH
    FullTest-->>GHA: All kernels test results
    
    GHA->>GHA: Remove results/latest symlink
    
    GHA->>Reporter: dorny/test-reporter@v2.1.1
    Reporter->>Reporter: Parse verifier.xml
    Reporter-->>GHA: JUnit report on PR
    
    alt Test failure
        GHA->>GHA: Upload artifacts
    end
```

The test execution involves two stages [.github/workflows/build.yaml:194-200]():
1. **Basic test**: `tests/unit_tests/basic_target/test.py --arch {arch}`
2. **Full test**: `tests/unit_tests/test_target/test.py --arch {arch}` (all kernels)

Both tests have a 10-minute timeout. After tests complete, the workflow removes the `results/latest` symlink to prevent double-counting when aggregating results [.github/workflows/build.yaml:202-206]().

**Test Reporting**

The workflow uses `dorny/test-reporter@v2.1.1` to generate JUnit test reports for each architecture [.github/workflows/build.yaml:208-214](). Reports are parsed from `tests/unit_tests/test_target/results/*/verifier.xml` and displayed as `{arch}-test-results` checks on the pull request.

On test failure, artifacts are uploaded with the pattern `{arch}-artifacts` containing the entire results directory [.github/workflows/build.yaml:216-228]().

Sources: [.github/workflows/build.yaml:130-229]()

## Publish Workflow (publish.yaml)

The publish workflow builds and releases the Penguin container to public registries, generates versioned documentation, and deploys to GitHub Pages. It runs on every push to `main` [.github/workflows/publish.yaml:3-6]().

### Versioning and Registry Push

The workflow uses `reecetech/version-increment@2023.10.1` to automatically determine the next semantic version based on GitHub releases [.github/workflows/publish.yaml:30-34]().

**Multi-Registry Push Strategy**

```mermaid
graph TB
    Version["Get next version<br/>reecetech/version-increment"]
    Login1["Login to Docker Hub<br/>rehosting account"]
    Login2["Login to Harbor<br/>Internal registry"]
    Build["Build with tags:<br/>- SHA<br/>- vX.Y.Z<br/>- latest<br/>- Harbor:SHA"]
    
    subgraph "Push Targets"
        DH1["rehosting/penguin:SHA"]
        DH2["rehosting/penguin:vX.Y.Z"]
        DH3["rehosting/penguin:latest"]
        H1["Harbor:SHA"]
    end
    
    subgraph "Cache Strategy"
        CF1["cache"]
        CF2["cache_last_published"]
        CT1["cache (updated)"]
        CT2["cache_last_published (updated)"]
    end
    
    Version --> Login1
    Login1 --> Login2
    Login2 --> Build
    
    CF1 --> Build
    CF2 --> Build
    
    Build --> DH1
    Build --> DH2
    Build --> DH3
    Build --> H1
    Build --> CT1
    Build --> CT2
```

The build produces four tags [.github/workflows/publish.yaml:87]():
- `rehosting/penguin:{github.sha}`
- `rehosting/penguin:{v-version}` (Semantic version)
- `rehosting/penguin:latest`
- `{harbor}/rehosting/penguin:{github.sha}` (Internal Harbor)

The `OVERRIDE_VERSION` build argument embeds the version into the image [.github/workflows/publish.yaml:89]().

Sources: [.github/workflows/publish.yaml:20-90]()

### Configuration Schema Generation

After building the container, the workflow generates the JSON schema for the configuration system using the Pydantic models [.github/workflows/publish.yaml:92-109]().

**Schema Generation Process**

```mermaid
graph LR
    Setup["Setup Python 3.10"]
    Install["pip install pydantic<br/>pydantic-partial<br/>pyyaml yamlcore"]
    Generate["python3 src/penguin/<br/>penguin_config/gen_docs.py<br/>schema"]
    Upload["SSH deploy to<br/>rehosti.ng:/var/www/igloo"]
    
    Setup --> Install
    Install --> Generate
    Generate -->|config_schema.yaml| Upload
```

The schema is generated by running `gen_docs.py schema` which introspects the Pydantic models [.github/workflows/publish.yaml:99](). The resulting `config_schema.yaml` is then uploaded to `rehosti.ng` via SSH [.github/workflows/publish.yaml:101-109]().

Sources: [.github/workflows/publish.yaml:92-109]()

### Documentation Generation

The workflow builds comprehensive documentation using Sphinx by creating a temporary `docs` Docker target [.github/workflows/publish.yaml:116-149]().

**Documentation Build Pipeline**

```mermaid
graph TB
    BaseImage["penguin image<br/>(just built)"]
    AddDeps["Add Dockerfile target:<br/>sphinx, sphinx-rtd-theme<br/>myst-parser, furo<br/>texlive packages"]
    BuildDocs["Build docs target<br/>docker/build-push-action"]
    RunTests["Run test.py --docs-only<br/>Generates Sphinx docs"]
    
    subgraph "Generated Artifacts"
        HTML["HTML documentation<br/>sphinx/html/"]
        PDF["PDF documentation<br/>sphinx/latex/penguin.pdf"]
        Tarball["docs.tar.gz"]
    end
    
    BaseImage --> AddDeps
    AddDeps --> BuildDocs
    BuildDocs --> RunTests
    RunTests --> HTML
    RunTests --> PDF
    HTML --> Tarball
    PDF --> Tarball
```

The process:
1. Appends a `docs` stage to the Dockerfile with Sphinx and LaTeX dependencies [.github/workflows/publish.yaml:117-134]().
2. Builds the docs image using the same cache [.github/workflows/publish.yaml:135-149]().
3. Runs `tests/unit_tests/test_target/test.py --docs-only` to generate documentation [.github/workflows/publish.yaml:156]().
4. Copies the PDF into the HTML output directory [.github/workflows/publish.yaml:157]().
5. Creates `docs.tar.gz` from the HTML directory [.github/workflows/publish.yaml:158]().

Sources: [.github/workflows/publish.yaml:111-158]()

### GitHub Release Creation and Pages Deployment

The workflow creates a GitHub release with automatically generated release notes and attached artifacts [.github/workflows/publish.yaml:166-182]().

**Release Artifacts**
- `config_schema.yaml`: JSON schema for configuration validation [.github/workflows/publish.yaml:174]().
- `penguin.pdf`: PDF documentation [.github/workflows/publish.yaml:175]().
- `docs.tar.gz`: Compressed HTML documentation [.github/workflows/publish.yaml:176]().

The `deploy_static` job runs after `build_container` completes and deploys the HTML documentation to GitHub Pages [.github/workflows/publish.yaml:184-208]().

**Pages Deployment Flow**

```mermaid
graph TB
    Download["Download html artifact<br/>actions/download-artifact"]
    Unzip["Unzip docs.tar.gz<br/>to html_content/"]
    Upload["Upload pages artifact<br/>actions/upload-pages-artifact"]
    Deploy["Deploy to GitHub Pages<br/>actions/deploy-pages"]
    
    URL["Published at:<br/>github.io/penguin"]
    
    Download --> Unzip
    Unzip --> Upload
    Upload --> Deploy
    Deploy --> URL
```

The deployment extracts `docs.tar.gz` into `html_content/` [.github/workflows/publish.yaml:197-200]() and uses `actions/deploy-pages` to publish the site [.github/workflows/publish.yaml:206-208]().

Sources: [.github/workflows/publish.yaml:166-208]()

## Registry Configuration and Caching

Both workflows use a sophisticated registry configuration to support internal Harbor registries with self-signed certificates while maintaining Docker Hub compatibility.

**Registry Hierarchy**

```mermaid
graph TB
    subgraph "Internal Harbor"
        H1["harbor.harbor.svc.cluster.local"]
        H2["harbor.../external<br/>(TARGET)"]
        H3["harbor.../proxy<br/>(CACHE)"]
    end
    
    subgraph "Public Registries"
        DH["docker.io<br/>(Docker Hub)"]
        DHRepo["rehosting/penguin"]
    end
    
    Workflow["GitHub Actions<br/>Workflow"]
    
    Workflow -->|Build images| H2
    Workflow -->|Pull base images| H3
    H3 -->|Proxy| DH
    
    Workflow -->|Publish release| DHRepo
```

**SSL Certificate Handling**

Both workflows trust Harbor's self-signed certificate by fetching and installing it [.github/workflows/build.yaml:86-91](), [.github/workflows/publish.yaml:41-45](). The workflows also configure BuildKit to allow insecure registries via `buildkitd-config-inline` [.github/workflows/build.yaml:100-103](), [.github/workflows/publish.yaml:71-74]().

Sources: [.github/workflows/build.yaml:86-103](), [.github/workflows/publish.yaml:41-75]()

## Permissions and Concurrency

The workflows use different permission models based on their purpose.

**Publish Workflow (publish.yaml)**

Requires elevated permissions for release creation and Pages deployment [.github/workflows/publish.yaml:9-12]():

```yaml
permissions:
  contents: write    # Create releases
  pages: write       # Deploy to Pages
  id-token: write    # Pages identity token
```

The workflow also uses concurrency control to prevent simultaneous releases [.github/workflows/publish.yaml:16-18]():

```yaml
concurrency:
  group: "release"
  cancel-in-progress: false  # Let in-progress releases complete
```

Sources: [.github/workflows/publish.yaml:9-18]()

---

# Page: Schema Generation and Documentation

# Schema Generation and Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test_schema.yaml](.github/workflows/test_schema.yaml)
- [Dockerfile](Dockerfile)
- [docs/schema_doc.md](docs/schema_doc.md)
- [pyplugins/__init__.py](pyplugins/__init__.py)
- [src/penguin/penguin_config/gen_docs.py](src/penguin/penguin_config/gen_docs.py)
- [src/penguin/penguin_config/structure.py](src/penguin/penguin_config/structure.py)
- [src/penguin/penguin_run.py](src/penguin/penguin_run.py)

</details>



## Purpose and Scope

This page documents the automated schema generation and documentation system for Penguin's configuration format. The system automatically generates both a JSON schema file (`config_schema.yaml`) and human-readable markdown documentation (`docs/schema_doc.md`) from Pydantic model definitions. This ensures that configuration documentation remains synchronized with the actual code implementation.

Additionally, the project utilizes `pdoc` to generate API documentation for the plugin ecosystem, ensuring that the internal Python APIs used by developers to extend Penguin are well-documented.

## System Overview

The schema generation system uses Python's Pydantic library to define the configuration format as strongly-typed models. A custom documentation generator traverses these models and produces both machine-readable JSON schema and human-readable markdown documentation. This approach ensures that the configuration specification, validation logic, and documentation all derive from a single source of truth.

### Documentation Data Flow

The following diagram bridges the "Natural Language Space" (Documentation) to the "Code Entity Space" (Generators and Models).

**Documentation Generation Pipeline**
```mermaid
graph TB
    subgraph "Code Entity Space: Source Definitions"
        Structure["structure.py<br/>Pydantic Models"]
        Main["class Main(BaseModel)"]
        Core["class Core(BaseModel)"]
    end
    
    subgraph "Code Entity Space: Generator"
        GenDocs["gen_docs.py"]
        DocsField["class DocsField<br/>(dataclass)"]
        GenFunc["gen_docs()<br/>recursive traversal"]
        TypeName["gen_docs_type_name()"]
    end
    
    subgraph "Natural Language Space: Outputs"
        JSONSchema["config_schema.yaml<br/>(Machine Readable)"]
        MarkdownDocs["docs/schema_doc.md<br/>(Human Readable)"]
    end
    
    subgraph "CI/CD Validation"
        TestWorkflow["test_schema.yaml<br/>GitHub Actions"]
        DiffCheck["diff command"]
    end
    
    Structure --> Main
    Structure --> Core
    Main --> GenDocs
    Core --> GenDocs
    
    GenDocs --> DocsField
    GenDocs --> GenFunc
    GenDocs --> TypeName
    
    GenFunc -->|Introspects| Main
    
    GenDocs -->|"--subcommand schema"| JSONSchema
    GenDocs -->|"--subcommand docs"| MarkdownDocs
    
    TestWorkflow --> GenDocs
    GenDocs --> DiffCheck
    DiffCheck -->|Validates| MarkdownDocs
```

**Sources:** [src/penguin/penguin_config/gen_docs.py:1-321](), [src/penguin/penguin_config/structure.py:1-874](), [.github/workflows/test_schema.yaml:1-22]()

## Configuration Schema Definition

The configuration schema is defined using Pydantic models in `structure.py`. This file is designed to be self-contained and cannot import other Penguin modules to avoid circular dependencies during schema generation [src/penguin/penguin_config/structure.py:6-10]().

### Core Model Hierarchy

The primary model is `Main`, which represents the complete configuration file structure. It uses `PartialModelMixin` to support patch-based configuration merging.

| Model Class | Purpose | Key Fields |
|-------------|---------|------------|
| `Main` | Root configuration model | `core`, `patches`, `env`, `plugins` |
| `Core` | Core execution options | `arch`, `kernel`, `fs`, `network`, `immutable` |
| `Env` | Environment variables | Root model of `dict[str, EnvVal]` |
| `Plugin` | Plugin configuration | `description`, `depends_on`, `enabled` |

**Sources:** [src/penguin/penguin_config/structure.py:97-295](), [src/penguin/penguin_config/structure.py:854-873]()

### Type Construction Utilities

The schema definition uses helper functions to construct complex types programmatically:

- **`_newtype()`** [src/penguin/penguin_config/structure.py:35-48](): Creates a `RootModel` subclass with specified title, description, and examples.
- **`_variant()`** [src/penguin/penguin_config/structure.py:51-66](): Creates a variant for discriminated unions with a discriminator field.
- **`_union()`** [src/penguin/penguin_config/structure.py:69-79](): Combines multiple variants into a discriminated union.

**Sources:** [src/penguin/penguin_config/structure.py:35-79]()

### Special String Types

The schema includes custom string types with merge behavior for patch application:

| Type | Separator | Merge Behavior | Usage |
|------|-----------|----------------|-------|
| `StrLines` | `"\n"` | Concatenate with newlines | `lib_inject.extra` code blocks |
| `StrSepSpace` | `" "` | Concatenate with spaces | `core.extra_qemu_args` |

These types inherit from `StrSep` [src/penguin/penguin_config/structure.py:15-32]() and define a `merge()` method that concatenates strings with the appropriate separator when patches are applied.

**Sources:** [src/penguin/penguin_config/structure.py:15-32](), [src/penguin/penguin_config/structure.py:316-328]()

## Documentation Generator Implementation

The `gen_docs.py` script implements a recursive documentation generator that traverses Pydantic models and produces formatted output.

### DocsField Data Structure

The `DocsField` dataclass [src/penguin/penguin_config/gen_docs.py:127-199]() encapsulates metadata about a configuration field, providing factory methods:
- **`from_type()`** [src/penguin/penguin_config/gen_docs.py:138-170](): Extracts metadata from a Pydantic model class.
- **`from_field()`** [src/penguin/penguin_config/gen_docs.py:172-182](): Extracts metadata from a Pydantic field.
- **`merge()`** [src/penguin/penguin_config/gen_docs.py:184-199](): Combines two `DocsField` instances.

**Sources:** [src/penguin/penguin_config/gen_docs.py:127-199]()

### Recursive Documentation Generation

The `gen_docs()` function [src/penguin/penguin_config/gen_docs.py:202-299]() recursively traverses the model structure. It handles different type patterns including `RootModel` with discriminated unions [src/penguin/penguin_config/gen_docs.py:231-246](), `BaseModel` [src/penguin/penguin_config/gen_docs.py:254-273](), and `dict[K, V]` [src/penguin/penguin_config/gen_docs.py:274-286]().

**Sources:** [src/penguin/penguin_config/gen_docs.py:202-299]()

## Plugin API Documentation (pdoc)

In addition to configuration schema generation, Penguin uses `pdoc` to document the Plugin API. The `pyplugins/__init__.py` file contains logic to facilitate this when `pdoc` is detected in the environment.

**Plugin Documentation Discovery**
```mermaid
graph LR
    subgraph "Code Entity Space: pyplugins"
        Init["pyplugins/__init__.py"]
        Glob["glob.glob('**/*.py')"]
        ImportLib["importlib.import_module()"]
    end
    
    subgraph "Process"
        CheckPdoc{"'pdoc' in sys.modules?"}
        Walk["Walk subdirectories"]
        Register["Register modules for pdoc"]
    end
    
    subgraph "Natural Language Space: Developer API"
        APIDocs["HTML/Markdown API Docs"]
    end
    
    Init --> CheckPdoc
    CheckPdoc -->|Yes| Walk
    Walk --> Glob
    Glob --> ImportLib
    ImportLib --> Register
    Register --> APIDocs
```

When `pdoc` is running, `pyplugins/__init__.py` [pyplugins/__init__.py:23-50]() automatically discovers and imports all Python modules in the `pyplugins` subdirectories. This ensures that dynamically loaded plugins are included in the generated API documentation.

**Sources:** [pyplugins/__init__.py:23-50]()

## CI/CD Integration

The schema generation system is integrated into the CI/CD pipeline through the `test_schema.yaml` workflow.

### Schema Validation Workflow

The workflow performs these steps:
1. **Install Dependencies** [.github/workflows/test_schema.yaml:14](): Installs `pydantic`, `pydantic-partial`, `pyyaml`, and `yamlcore`.
2. **Generate Documentation** [.github/workflows/test_schema.yaml:15](): Runs `gen_docs.py docs` to produce `schema_doc.md`.
3. **Compare Output** [.github/workflows/test_schema.yaml:17-21](): Uses `diff` to compare generated documentation with the version committed in the repository.

This ensures that any changes to the Pydantic models in `structure.py` are accompanied by updated documentation in the `docs/` folder.

**Sources:** [.github/workflows/test_schema.yaml:1-22]()

## Usage and Maintenance

### Manual Regeneration

Developers can manually regenerate the schema documentation using the command-line interface provided by `gen_docs.py` [src/penguin/penguin_config/gen_docs.py:302-320]():

```bash
# Generate markdown documentation
python3 src/penguin/penguin_config/gen_docs.py docs > docs/schema_doc.md

# Generate JSON schema
python3 src/penguin/penguin_config/gen_docs.py schema > config_schema.yaml
```

**Sources:** [src/penguin/penguin_config/gen_docs.py:302-320]()

### Adding New Configuration Fields

To add a new configuration field, define the field in the appropriate Pydantic model in `structure.py` [src/penguin/penguin_config/structure.py:102-295](). Use `Annotated` with a `Field()` descriptor to provide metadata like `title`, `description`, and `examples`.

**Sources:** [src/penguin/penguin_config/structure.py:102-295]()

---

# Page: Development Mode and Debugging

# Development Mode and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/dev.md](docs/dev.md)
- [docs/playbook.md](docs/playbook.md)
- [docs/plugins.md](docs/plugins.md)
- [docs/workflow.md](docs/workflow.md)
- [pyplugins/analysis/indiv_debug.py](pyplugins/analysis/indiv_debug.py)
- [src/penguin/__main__.py](src/penguin/__main__.py)
- [src/penguin/common.py](src/penguin/common.py)
- [src/penguin/gen_image.py](src/penguin/gen_image.py)
- [src/penguin/manager.py](src/penguin/manager.py)
- [src/penguin/penguin_config/__init__.py](src/penguin/penguin_config/__init__.py)
- [src/penguin/utils.py](src/penguin/utils.py)

</details>



This page documents Penguin's development workflow features that enable rapid iteration on the codebase and its dependencies. It details the `--pydev` mode for live code mounting, the local package override mechanism, and the interactive debugging tools available to developers.

## Development Mode (`--pydev`)

The `--pydev` flag enables development mode for the Python codebase, allowing developers to modify Python source code and plugins without rebuilding the Docker container. Changes are reflected immediately on the next execution.

### Mechanism and Implementation

When `--pydev` is specified, the Penguin wrapper script performs the following orchestration:

1.  **Source Mounting**: It mounts the local source directories as Docker volumes [src/penguin/__main__.py:209-212]().
    *   `./src` is mounted to `/pkg` (the main Python package).
    *   `./pyplugins` is mounted to `/pandata` (the plugin directory).
2.  **Editable Installation**: On container startup, it reinstalls the package in "editable" mode using `pip install -e /pkg` [src/penguin/__main__.py:520](). This creates symlinks from the Python site-packages to the mounted source, ensuring changes on the host are reflected in the container's Python environment.
3.  **User Context Management**: To avoid permission issues with mounted volumes, the wrapper creates a temporary user context [src/penguin/__main__.py:500-516]().
    *   It copies `/etc/passwd` and `/etc/group` from the container.
    *   It appends an entry matching the host user's UID and GID.
    *   It mounts these temporary files back into the container, allowing the container to run as the host user while still having a valid system identity [src/penguin/__main__.py:514-516]().

### Development Mode Workflow

```mermaid
flowchart TD
    Start["penguin --pydev run ..."] --> ParseFlag["Parse --pydev flag [__main__.py:111]"]
    ParseFlag --> SetupMounts["Setup volume mounts [__main__.py:209]"]
    
    subgraph SetupMounts["Volume Mount Setup"]
        SrcMount["Mount ./src → /pkg"]
        PyPluginMount["Mount ./pyplugins → /pandata"]
        SrcMount --> PyPluginMount
    end
    
    SetupMounts --> CreateTempFiles["Create temp user files [__main__.py:500]"]
    
    subgraph CreateTempFiles["Temporary User Context"]
        CopyPasswd["Copy /etc/passwd"]
        AddUser["Add host UID/GID entry"]
        VersionFile["Create version.txt with .dev0+pydev [__main__.py:512]"]
        
        CopyPasswd --> AddUser
        AddUser --> VersionFile
    end
    
    CreateTempFiles --> DockerRun["docker run with volumes [__main__.py:520]"]
    DockerRun --> PipInstall["pip install -e /pkg"]
    PipInstall --> RunCommand["Execute penguin command"]
```

Sources: [src/penguin/__main__.py:111-113](), [src/penguin/__main__.py:209-212](), [src/penguin/__main__.py:500-520]()

## Local Package Overrides

The `local_packages/` directory allows developers to override prebuilt dependencies (kernels, binaries, PANDA debians) without modifying the Dockerfile.

### Supported Overrides

The build process checks for specific filenames in `local_packages/` and prioritizes them over standard versions [docs/dev.md:50-58]().

| Filename | Component Overridden |
| :--- | :--- |
| `kernels-latest.tar.gz` | Linux kernel images and modules [docs/dev.md:54]() |
| `busybox-latest.tar.gz` | Static busybox binaries [docs/dev.md:52]() |
| `hyperfs.tar.gz` | HyperFS/igloo filesystem utilities [docs/dev.md:53]() |
| `pandare_22.04.deb` | Core PANDA/PyPANDA installation [docs/dev.md:55]() |
| `penguin_plugins.tar.gz` | C-based PANDA plugins [docs/dev.md:57]() |

### Workflow: Local Kernel Development

A common developer task is testing changes to the Penguin Linux kernel:

1.  **Build Artifacts**: Build the kernel using the external `linux_builder` tool [docs/dev.md:68-78]().
2.  **Stage Artifacts**: Copy the resulting `kernels-latest.tar.gz` into the Penguin `local_packages/` directory [docs/dev.md:83-85]().
3.  **Rebuild Container**: Run `./penguin --build` [docs/dev.md:91](). The Dockerfile will detect the file and inject it into `/igloo_static/kernels/`.

Sources: [docs/dev.md:43-95]()

## Interactive Debugging and REPL

Penguin provides several mechanisms for inspecting guest and host state during emulation.

### IndivDebug Plugin

The `IndivDebug` plugin allows developers to run standard Linux debugging tools on specific guest processes rather than tracing the entire system [pyplugins/analysis/indiv_debug.py:15-23]().

*   **Supported Tools**: `strace`, `ltrace`, and `gdbserver` [pyplugins/analysis/indiv_debug.py:54-56]().
*   **Trigger Mechanism**: It subscribes to `exec_event` [pyplugins/analysis/indiv_debug.py:36](). When a target process (defined in `core.strace` or `core.ltrace` lists in `config.yaml`) starts, the plugin pauses it using `SIGSTOP` [pyplugins/analysis/indiv_debug.py:60]().
*   **Attachment**: It uses `guest_cmd` to launch the debugger in the guest, attaching it to the paused PID [pyplugins/analysis/indiv_debug.py:76-80](). It then polls `/proc/PID/stat` until the process state changes to `t` (tracing stop) before sending `SIGCONT` [pyplugins/analysis/indiv_debug.py:85-89]().

### Guest Command Execution (`guest_cmd`)

Developers can execute arbitrary commands inside the running guest via the CLI:
```bash
penguin guest_cmd "ls -la /etc"
```
This leverages the `guesthopper` daemon and the `IndivDebug` infrastructure to bridge the host-guest boundary [pyplugins/analysis/indiv_debug.py:9-13]().

### System Scoring for Debugging

The `calculate_score` function in `manager.py` provides a quantitative way to debug rehosting progress [src/penguin/manager.py:41-53](). It aggregates data from several sources:
*   **`health_final.yaml`**: Provides counts for `nexecs`, `nbound_sockets`, and `nuniquedevs` [src/penguin/manager.py:139-141]().
*   **`coverage.csv`**: Used to count `processes_run`, `modules_loaded`, and `blocks_covered` [src/penguin/manager.py:114-131]().
*   **`console.log`**: Scanned for "Kernel panic" strings to set the `nopanic` metric [src/penguin/manager.py:93-103]().

Sources: [pyplugins/analysis/indiv_debug.py:15-92](), [src/penguin/manager.py:41-153]()

## Code Entity Mapping

**System Logic to Code Entities**

```mermaid
graph TD
    subgraph "CLI Entry"
        Main["__main__.py"]
    end

    subgraph "Development Mode"
        PyDevFlag["--pydev flag [__main__.py:111]"]
        UserContext["_setup_user_context [__main__.py:500]"]
        EditableInstall["pip install -e [__main__.py:520]"]
    end

    subgraph "Debugging Infrastructure"
        IndivDebug["IndivDebug Plugin [indiv_debug.py:15]"]
        GuestCmd["guest_cmd() [indiv_debug.py:9]"]
        ScoreCalc["calculate_score() [manager.py:41]"]
    end

    subgraph "Image Generation"
        GenImage["gen_image.py"]
        TarAdd["tar_add_min_files [gen_image.py:60]"]
    end

    Main --> PyDevFlag
    PyDevFlag --> UserContext
    UserContext --> EditableInstall

    Main --> GuestCmd
    GuestCmd --> IndivDebug
    
    Main --> ScoreCalc
    
    Main --> GenImage
    GenImage --> TarAdd
```

Sources: [src/penguin/__main__.py:111](), [src/penguin/__main__.py:500](), [src/penguin/__main__.py:520](), [pyplugins/analysis/indiv_debug.py:9-15](), [src/penguin/manager.py:41](), [src/penguin/gen_image.py:60]()

---

# Page: Code Quality and Testing Standards

# Code Quality and Testing Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [.github/workflows/publish.yaml](.github/workflows/publish.yaml)
- [src/setup.cfg](src/setup.cfg)
- [src/setup.py](src/setup.py)

</details>



This page documents the quality assurance infrastructure that validates Penguin across 10 CPU architectures. It covers flake8 linting configuration, the comprehensive test framework built on top of the plugin system, test reporting via JUnit XML, and the GitHub Actions workflows that orchestrate multi-architecture validation.

The testing strategy combines static analysis (linting), functional validation (test plugins with assertions), and cross-architecture compatibility testing. Every pull request triggers linting and full multi-architecture test execution to catch regressions early.

For CI/CD pipeline orchestration, see page 8.2. For Docker build stages, see page 8.1.

## Static Analysis and Linting

Penguin uses `flake8` for Python linting with project-specific rules, integrated with `lintly` for PR feedback. The linting job in GitHub Actions installs these dependencies and executes them on all Python files modified in a pull request [[.github/workflows/build.yaml:39-74]]().

### Linting Workflow

The CI pipeline uses a path filter to determine if linting is required based on whether any `.py` files have changed [[.github/workflows/build.yaml:20-21]]().

**Linting Execution Flow:**

```mermaid
graph LR
    subgraph "CI Trigger"
        PR["Pull Request"] --> Filter["dorny/paths-filter"]
    end

    subgraph "Linting Logic"
        Filter -->|python: true| Setup["Set up Python 3.10.12"]
        Setup --> Deps["Install flake8, lintly"]
        Deps --> Run["(flake8 | lintly)"]
        
        Run -->|Internal PR| LintlyAPI["Post inline comments via GITHUB_TOKEN"]
        Run -->|External PR| StdOut["Output to console only"]
    end

    subgraph "Quality Gate"
        Run --> Success["Exit 0"]
        Run --> LargeDiff["Check: 'diff exceeded max lines'"]
        LargeDiff -->|Yes| Bypass["Bypass failure (Exit 0)"]
        LargeDiff -->|No| Fail["Exit 1"]
    end
```

### Configuration and Exceptions
The linting process is designed to be pragmatic, allowing for certain patterns common in plugin-based architectures. While the repository contains a `.flake8` configuration, the CI environment specifically handles large diffs to prevent blocking architectural refactors [[.github/workflows/build.yaml:61-63]]().

Sources: [[.github/workflows/build.yaml:15-75]]()

## Test Framework Architecture

### Test Execution Standards
The primary entry point for validation is the `penguin_run` command [[src/setup.cfg:34-34]](). Testing is conducted by orchestrating Penguin instances that execute specific test payloads.

**Code-to-System Mapping (Test Execution):**

| System Concept | Code Entity / Path | Role |
| :--- | :--- | :--- |
| **Test Runner** | `penguin.penguin_run:main` | Primary entry point for executing analysis/tests [[src/setup.cfg:34-34]]() |
| **CLI Interface** | `penguin.__main__:cli` | Click-based CLI for manual test triggering [[src/setup.cfg:35-35]]() |
| **Config Generator** | `penguin.gen_config:main` | Generates the YAML configs used in test matrices [[src/setup.cfg:38-38]]() |
| **Image Creator** | `penguin.gen_image:makeImage` | Constructs the QCOW2 test volumes [[src/setup.cfg:37-37]]() |

### Multi-Architecture Validation Matrix
To ensure the PANDA-based rehosting remains stable across different target hardwares, the CI pipeline executes a test matrix across 10 architectures [[.github/workflows/build.yaml:134-137]]():

1.  **ARM**: `armel`, `aarch64`
2.  **MIPS**: `mipsel`, `mipseb`, `mips64el`, `mips64eb`
3.  **PowerPC**: `powerpc64`
4.  **RISC-V**: `riscv64`
5.  **x86**: `x86_64`
6.  **LoongArch**: `loongarch64`

### Quality Gates in CI/CD
The `run_tests` job in the build workflow enforces several quality gates before a PR can be merged [[.github/workflows/build.yaml:130-138]]():

*   **Container Build Gate**: Tests only run if the Docker image builds successfully [[.github/workflows/build.yaml:131-131]]().
*   **Linting Gate**: Linting must pass (or be bypassed for large diffs) [[.github/workflows/build.yaml:78-78]]().
*   **Architecture Gate**: Failures in any specific architecture in the matrix will flag the PR, though `fail-fast: false` is used to ensure all architectures are checked [[.github/workflows/build.yaml:135-135]]().

Sources: [[.github/workflows/build.yaml:130-183]](), [[src/setup.cfg:32-39]]()

## Automated Documentation and Schema Validation

Quality is also maintained through automated schema generation and documentation sync, ensuring that the configuration system remains type-safe and documented.

**Documentation Sync Flow:**

```mermaid
graph TD
    subgraph "Source of Truth"
        Pydantic["Pydantic Models<br/>(penguin_config)"]
    end

    subgraph "Generation Tools"
        GenDocs["gen_docs.py"]
        Sphinx["Sphinx / MyST"]
    end

    subgraph "Artifacts"
        Schema["config_schema.yaml"]
        PDF["penguin.pdf"]
        HTML["GitHub Pages"]
    end

    Pydantic --> GenDocs
    GenDocs --> Schema
    Schema -->|SSH Deploy| WebServer["rehosti.ng"]
    
    Pydantic --> Sphinx
    Sphinx --> PDF
    Sphinx --> HTML
```

The `publish.yaml` workflow automates this by:
1.  Running `src/penguin/penguin_config/gen_docs.py` to produce `config_schema.yaml` [[.github/workflows/publish.yaml:98-99]]().
2.  Deploying the schema to the central web server [[.github/workflows/publish.yaml:101-110]]().
3.  Building a specialized `docs` Docker stage to generate PDF and HTML documentation using Sphinx and TeX Live [[.github/workflows/publish.yaml:118-134]]().

Sources: [[.github/workflows/publish.yaml:92-165]]()

---

# Page: Pengutils: Analysis Utilities and CLI Tools

# Pengutils: Analysis Utilities and CLI Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pengutils/pengutils/__init__.py](pengutils/pengutils/__init__.py)
- [pengutils/pengutils/events/__init__.py](pengutils/pengutils/events/__init__.py)
- [pengutils/pengutils/events/base.py](pengutils/pengutils/events/base.py)
- [pengutils/pengutils/events/types.py](pengutils/pengutils/events/types.py)
- [pengutils/pengutils/utils/__init__.py](pengutils/pengutils/utils/__init__.py)
- [pengutils/pengutils/utils/cli_breakpoint.py](pengutils/pengutils/utils/cli_breakpoint.py)
- [pengutils/pengutils/utils/cli_db.py](pengutils/pengutils/utils/cli_db.py)
- [pengutils/pengutils/utils/cli_guest_cmd.py](pengutils/pengutils/utils/cli_guest_cmd.py)
- [pengutils/pengutils/utils/cli_pengutils.py](pengutils/pengutils/utils/cli_pengutils.py)
- [pengutils/pengutils/utils/cli_plugins.py](pengutils/pengutils/utils/cli_plugins.py)
- [pengutils/pengutils/utils/util_events.py](pengutils/pengutils/utils/util_events.py)
- [pengutils/setup.cfg](pengutils/setup.cfg)
- [pyplugins/analysis/hooklogger.py](pyplugins/analysis/hooklogger.py)
- [pyplugins/interventions/remotectrl.py](pyplugins/interventions/remotectrl.py)

</details>



The `pengutils` package is a standalone Python library and toolset designed for post-analysis and runtime interaction with the Penguin rehosting system [pengutils/pengutils/__init__.py:1-25](). It provides a suite of Command Line Interface (CLI) tools that communicate with a running Penguin instance or query the SQLite-backed event database generated during emulation.

`pengutils` is architected to be used both inside the Penguin Docker container and as a standalone package installed via `pip` on a host machine [pengutils/pengutils/events/__init__.py:9-22]().

### System Interaction Overview

The following diagram illustrates how `pengutils` CLI tools bridge the gap between the host user and the internal Penguin/PANDA execution state.

**Figure 1: Pengutils to Penguin Communication Flow**
```mermaid
graph TD
    subgraph "Host Space (Pengutils)"
        [peng_meta_cli] --> [cli_breakpoint.py]
        [peng_meta_cli] --> [cli_plugins.py]
        [peng_meta_cli] --> [cli_db.py]
        [cli_guest_cmd.py]
    end

    subgraph "Penguin Runtime (PANDA)"
        [RemoteCtrl_Plugin] -- "Unix Socket" --- [cli_breakpoint.py]
        [RemoteCtrl_Plugin] -- "Unix Socket" --- [cli_plugins.py]
        [HookLogger_Plugin] -- "Internal API" --- [RemoteCtrl_Plugin]
        [DBLogger_Plugin] -- "SQLAlchemy" --> [plugins_db]
    end

    subgraph "Guest Space"
        [vhost_device_vsock] -- "VSOCK" --- [cli_guest_cmd.py]
    end

    [cli_db.py] -- "Read-Only" --> [plugins_db]
```
**Sources:** [pengutils/pengutils/utils/cli_pengutils.py:13-48](), [pyplugins/interventions/remotectrl.py:5-11](), [pengutils/pengutils/utils/cli_guest_cmd.py:5-21](), [pengutils/pengutils/utils/cli_db.py:5-36]()

---

### CLI Tools and Remote Control
The primary interface for runtime interaction is the `remotectrl.sock` Unix domain socket, managed by the `RemoteCtrl` plugin [pyplugins/interventions/remotectrl.py:14-16](). `pengutils` provides several specialized CLI tools to send JSON-formatted commands to this socket:

*   **Breakpoint Management**: `cli_breakpoint.py` allows users to dynamically set `uprobes` and `syscall` traces using "Action Strings" [pengutils/pengutils/utils/cli_breakpoint.py:1-31](). These are handled by the `HookLogger` plugin [pyplugins/analysis/hooklogger.py:5-13]().
*   **Plugin Management**: `cli_plugins.py` provides commands to `load`, `enable`, and `disable` Penguin plugins while the emulator is running [pengutils/pengutils/utils/cli_plugins.py:1-20]().
*   **Guest Execution**: `cli_guest_cmd.py` uses `vhost-device-vsock` to execute shell commands directly inside the rehosted guest environment [pengutils/pengutils/utils/cli_guest_cmd.py:96-103]().

For details on the socket protocol and available instrumentation commands, see **[CLI Tools and Remote Control (#9.1)]**.

**Sources:** [pengutils/pengutils/utils/cli_breakpoint.py:38-41](), [pyplugins/interventions/remotectrl.py:84-115](), [pengutils/pengutils/utils/cli_plugins.py:99-139]()

---

### Event Database and Data Models
Penguin records high-fidelity execution data into a SQLite database named `plugins.db`, typically located in the `results/latest/` directory [pengutils/pengutils/utils/__init__.py:23-29](). `pengutils` provides SQLAlchemy ORM models to interact with this data programmatically or via the `db` CLI.

**Core Data Entities:**
| Entity | Code Class | Description |
| :--- | :--- | :--- |
| **Event** | `Event` | Base class for all recorded telemetry [pengutils/pengutils/events/base.py](). |
| **Syscall** | `Syscall` | Captured system call entries, arguments, and return values [pengutils/pengutils/events/types.py](). |
| **Exec** | `Exec` | Process execution events (execve) [pengutils/pengutils/events/types.py](). |
| **Read/Write** | `Read`, `Write` | File I/O operations including filename and file descriptor [pengutils/pengutils/events/types.py](). |

The `cli_db.py` tool provides subcommands like `tasks`, `execs`, `syscalls`, `reads`, and `writes` to filter and export this data [pengutils/pengutils/utils/cli_db.py:107-200]().

For details on the database schema and query utilities, see **[Event Database and Data Models (#9.2)]**.

**Sources:** [pengutils/pengutils/events/__init__.py:53-61](), [pengutils/pengutils/utils/cli_db.py:38-47]()

---

### Package Architecture
`pengutils` is structured as a standard Python package with entry points defined in `setup.cfg` to provide the `peng` meta-CLI [pengutils/setup.cfg:32-38]().

**Figure 2: Code Entity Mapping**
| System Concept | Implementation Entity | File Path |
| :--- | :--- | :--- |
| **Meta-CLI** | `PenguinCLI(click.MultiCommand)` | [pengutils/pengutils/utils/cli_pengutils.py:13]() |
| **Socket Client** | `send_command(data, sock)` | [pengutils/pengutils/utils/util_events.py:20]() |
| **Socket Server** | `RemoteCtrl(Plugin)` | [pyplugins/interventions/remotectrl.py:84]() |
| **Instrumentation** | `HookLogger(Plugin)` | [pyplugins/analysis/hooklogger.py:114]() |
| **ORM Session** | `Session(engine)` | [pengutils/pengutils/utils/cli_db.py:140]() |

**Sources:** [pengutils/pengutils/utils/cli_pengutils.py:13-48](), [pengutils/pengutils/utils/util_events.py:20-40](), [pyplugins/interventions/remotectrl.py:84-93](), [pengutils/pengutils/utils/cli_db.py:139-141]()

---

# Page: CLI Tools and Remote Control

# CLI Tools and Remote Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pengutils/pengutils/utils/cli_breakpoint.py](pengutils/pengutils/utils/cli_breakpoint.py)
- [pengutils/pengutils/utils/cli_db.py](pengutils/pengutils/utils/cli_db.py)
- [pengutils/pengutils/utils/cli_guest_cmd.py](pengutils/pengutils/utils/cli_guest_cmd.py)
- [pengutils/pengutils/utils/cli_pengutils.py](pengutils/pengutils/utils/cli_pengutils.py)
- [pengutils/pengutils/utils/cli_plugins.py](pengutils/pengutils/utils/cli_plugins.py)
- [pengutils/pengutils/utils/util_base.py](pengutils/pengutils/utils/util_base.py)
- [pengutils/pengutils/utils/util_events.py](pengutils/pengutils/utils/util_events.py)
- [pengutils/setup.cfg](pengutils/setup.cfg)
- [pyplugins/analysis/hooklogger.py](pyplugins/analysis/hooklogger.py)
- [pyplugins/interventions/remotectrl.py](pyplugins/interventions/remotectrl.py)

</details>



The Penguin system provides a suite of command-line interface (CLI) tools under the `pengutils` package to facilitate real-time interaction with a running emulation and post-analysis of recorded events. These tools communicate with the **RemoteCtrl** plugin via a Unix Domain Socket, allowing researchers to inject instrumentation, manage plugins, and query execution data without pausing the hypervisor.

## Architecture Overview

The remote control architecture consists of three layers:
1.  **CLI Clients**: Python scripts (e.g., `cli_breakpoint.py`, `cli_plugins.py`) that use the `pengutils.utils.util_events` module to send JSON commands [pengutils/pengutils/utils/util_events.py:20-40]().
2.  **RemoteCtrl Plugin**: A PANDA plugin running in a background `asyncio` loop within the emulation process, listening on `remotectrl.sock` [pyplugins/interventions/remotectrl.py:136-174]().
3.  **Instrumentation Engine**: The `HookLogger` plugin, which receives delegated commands from `RemoteCtrl` to set up uprobes or syscall hooks [pyplugins/interventions/remotectrl.py:21-41]().

### Data Flow: CLI to Guest Instrumentation

The following diagram illustrates how a CLI command to set a breakpoint travels through the system to become an active hook in the PANDA environment.

**CLI to Instrumentation Engine Flow**
```mermaid
graph TD
    subgraph "CLI Space (pengutils)"
        A["cli_breakpoint.py"] -- "JSON Cmd" --> B["send_command()"]
    end

    subgraph "Host Plugin Space (PANDA)"
        B -- "Unix Socket (remotectrl.sock)" --> C["RemoteCtrl Plugin"]
        C -- "asyncio _handle_client" --> D["_process_message()"]
        D -- "Delegation" --> E["HookLogger Plugin"]
        E -- "Register" --> F["uprobes/syscalls plugins"]
    end

    subgraph "Guest Space"
        F -- "Trap/Callback" --> G["Guest Binary Execution"]
    end

    style A stroke-width:2px
    style C stroke-width:2px
    style E stroke-width:2px
```
Sources: [pengutils/pengutils/utils/cli_breakpoint.py:133-168](), [pyplugins/interventions/remotectrl.py:175-195](), [pyplugins/interventions/remotectrl.py:81-84](), [pyplugins/analysis/hooklogger.py:114-129]()

## RemoteCtrl Plugin

The `RemoteCtrl` class serves as the backend server for the CLI tools. It initializes a Unix socket (defaulting to `results/latest/remotectrl.sock`) and processes incoming JSON payloads [pyplugins/interventions/remotectrl.py:93-105]().

### Command Handlers
The plugin dynamically maps JSON `type` fields to internal handler methods prefixed with `_handle_` [pyplugins/interventions/remotectrl.py:108-114]().

| Command Type | Handler Method | Description |
| :--- | :--- | :--- |
| `uprobe` | `_handle_uprobe` | Registers a function-level probe in a binary/library [pyplugins/interventions/remotectrl.py:25-30](). |
| `syscall` | `_handle_syscall` | Registers a hook on a specific system call [pyplugins/interventions/remotectrl.py:32-35](). |
| `list` | `_handle_list` | Returns all active hooks managed by `HookLogger` [pyplugins/interventions/remotectrl.py:36-37](). |
| `disable` | `_handle_disable` | Unregisters a specific hook by ID or all hooks [pyplugins/interventions/remotectrl.py:39-40](). |
| `load_plugin` | `_handle_load_plugin` | Dynamically imports and initializes a new plugin [pyplugins/interventions/remotectrl.py:46-48](). |

Sources: [pyplugins/interventions/remotectrl.py:21-51](), [pyplugins/interventions/remotectrl.py:108-114]()

## Instrumentation CLI (cli_breakpoint.py)

The `breakpoint` CLI (aliased from `cli_breakpoint.py`) allows users to define "Action Strings" that `HookLogger` parses to capture data [pyplugins/analysis/hooklogger.py:14-28]().

### Action String Syntax
Action strings use a format-string style to define what to print when a hook is hit:
*   `%s`: Dereference a pointer as a string at entry [pyplugins/analysis/hooklogger.py:38]().
*   `%fd`: Resolve a file descriptor to a filename via OSI [pyplugins/analysis/hooklogger.py:41]().
*   `%s:out`: Deferred resolution; captures the pointer at entry but reads the string at function exit (useful for buffers filled by the guest) [pyplugins/analysis/hooklogger.py:45-53]().

### CLI Commands
*   **`syscall`**: Hooks a system call by name.
    *   Example: `peng breakpoint syscall --name sys_open --action "print %s"` [pengutils/pengutils/utils/cli_breakpoint.py:125-133]().
*   **`uprobe`**: Hooks a symbol in a specific binary path.
    *   Example: `peng breakpoint uprobe --path /lib/libc.so.6 --symbol malloc --action "print %d"` [pengutils/pengutils/utils/cli_breakpoint.py:171-180]().
*   **`list`**: Displays active hooks, their IDs, targets, and output destinations [pengutils/pengutils/utils/cli_breakpoint.py:44-51]().

Sources: [pyplugins/analysis/hooklogger.py:14-59](), [pengutils/pengutils/utils/cli_breakpoint.py:1-31]()

## Plugin Management CLI (cli_plugins.py)

The `plugins` CLI enables dynamic modification of the Penguin analysis pipeline at runtime. It supports three primary actions: `load`, `enable`, and `disable` [pengutils/pengutils/utils/cli_plugins.py:103-138]().

The CLI supports key-value argument parsing for plugin configuration:
*   `key=value`: Passes a specific argument to the plugin [pengutils/pengutils/utils/cli_plugins.py:36-45]().
*   `flag`: Passes a boolean `True` for the specified key [pengutils/pengutils/utils/cli_plugins.py:46-48]().

Sources: [pengutils/pengutils/utils/cli_plugins.py:27-49](), [pengutils/pengutils/utils/cli_plugins.py:70-90]()

## Database Query Tools (cli_db.py)

The `db` CLI provides utilities to query the SQLite `plugins.db` generated during analysis. It utilizes SQLAlchemy models (e.g., `Exec`, `Read`, `Write`, `Syscall`) to filter and display events [pengutils/pengutils/utils/cli_db.py:45-47]().

### Query Entity Mapping
The following diagram maps CLI commands to their corresponding SQLAlchemy models and filter logic.

**CLI to Data Model Mapping**
```mermaid
graph LR
    subgraph "CLI Commands"
        CMD_EXEC["db execs"]
        CMD_READ["db reads"]
        CMD_WRITE["db writes"]
        CMD_SYSCALL["db syscalls"]
    end

    subgraph "Filter Functions (cli_db.py)"
        F_EXEC["exec_filter()"]
        F_READ["read_filter()"]
        F_WRITE["write_filter()"]
        F_SYS["syscall_filter()"]
    end

    subgraph "SQLAlchemy Models (pengutils.events)"
        M_EXEC["Exec"]
        M_READ["Read"]
        M_WRITE["Write"]
        M_SYS["Syscall"]
    end

    CMD_EXEC --> F_EXEC --> M_EXEC
    CMD_READ --> F_READ --> M_READ
    CMD_WRITE --> F_WRITE --> M_WRITE
    CMD_SYSCALL --> F_SYS --> M_SYS
```
Sources: [pengutils/pengutils/utils/cli_db.py:51-94](), [pengutils/pengutils/utils/cli_db.py:107-200]()

### Common Features
*   **`--follow`**: Continuously polls the database for new events, printing them as they are committed [pengutils/pengutils/utils/util_base.py:96-115]().
*   **`--procname`**: Filters results by process name substring [pengutils/pengutils/utils/cli_db.py:109]().
*   **`--results`**: Specifies the path to the analysis results directory (defaults to `results/latest`) [pengutils/pengutils/utils/util_base.py:38-54]().

Sources: [pengutils/pengutils/utils/cli_db.py:1-36](), [pengutils/pengutils/utils/util_base.py:57-116]()

## Guest Command Execution (cli_guest_cmd.py)

The `guest_cmd` utility allows running shell commands inside the rehosted guest via a vsock-based Unix socket [pengutils/pengutils/utils/cli_guest_cmd.py:1-21]().

1.  **Socket Resolution**: It searches `/tmp/*/vsocket` to find the communication channel created by the hypervisor [pengutils/pengutils/utils/cli_guest_cmd.py:31-52]().
2.  **Handshake**: It sends a `CONNECT <port>` command to the vsock proxy [pengutils/pengutils/utils/cli_guest_cmd.py:62-67]().
3.  **Execution**: The command string is sent, and the guest's `stdout`, `stderr`, and `exit_code` are returned as a JSON object [pengutils/pengutils/utils/cli_guest_cmd.py:68-79]().

Sources: [pengutils/pengutils/utils/cli_guest_cmd.py:55-91](), [pengutils/pengutils/utils/cli_guest_cmd.py:100-120]()

---

# Page: Event Database and Data Models

# Event Database and Data Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pengutils/pengutils/__init__.py](pengutils/pengutils/__init__.py)
- [pengutils/pengutils/events/__init__.py](pengutils/pengutils/events/__init__.py)
- [pengutils/pengutils/events/base.py](pengutils/pengutils/events/base.py)
- [pengutils/pengutils/events/types.py](pengutils/pengutils/events/types.py)
- [pengutils/pengutils/utils/__init__.py](pengutils/pengutils/utils/__init__.py)
- [pyplugins/loggers/db.py](pyplugins/loggers/db.py)
- [pyplugins/loggers/exec_logger.py](pyplugins/loggers/exec_logger.py)
- [pyplugins/loggers/rw_logger.py](pyplugins/loggers/rw_logger.py)
- [pyplugins/loggers/syscalls_logger.py](pyplugins/loggers/syscalls_logger.py)

</details>



The Penguin system utilizes a SQLite-backed database to record and persist guest events during analysis. This database, typically named `plugins.db`, serves as the primary data source for post-analysis utilities and scoring metrics. The system uses SQLAlchemy ORM to map high-level Python objects to the underlying relational schema.

## The DB Logger Plugin

The `DB` plugin is the central orchestrator for data persistence [pyplugins/loggers/db.py:47-51](). It provides a buffered, asynchronous interface for other plugins to record events without stalling the PANDA execution loop.

### Implementation Details
- **Asynchronous Flushing**: Events are added to an in-memory queue and flushed to disk by a background `_flush_worker` thread [pyplugins/loggers/db.py:89-105](). This thread triggers every 2 seconds or when the `buffer_size` (default 100,000) is reached [pyplugins/loggers/db.py:69-71]().
- **Polymorphic Mapping**: Penguin uses SQLAlchemy's joined table inheritance. All events are stored in a base `event` table, with specific details stored in specialized child tables (e.g., `syscall`, `read`) [pengutils/pengutils/events/base.py:44-71]().
- **Integer Sanitization**: Since SQLite's `INTEGER` type is signed 64-bit, the `DB` plugin automatically sanitizes large unsigned 64-bit values (like kernel addresses or large pointers) by converting them to their two's complement signed representation before insertion [pyplugins/loggers/db.py:160-169]().
- **Bulk Inserts**: To maximize performance, the plugin groups events by their table type and performs bulk inserts within a single transaction [pyplugins/loggers/db.py:140-158]().

### Data Flow: Event Logging
The following diagram illustrates how a guest event is captured by a logger plugin and persisted via the `DB` plugin.

**Guest Event Persistence Flow**
```mermaid
graph TD
    subgraph "PANDA / Guest Space"
        A["Guest Syscall/Event"]
    end

    subgraph "Logger Plugins (pyplugins/loggers/)"
        B["SysLog (PyPandaSysLog)"]
        C["RWLog (RWLog)"]
        D["ExecLog (ExecLog)"]
    end

    subgraph "Core Persistence (pyplugins/loggers/db.py)"
        E["DB.add_event()"]
        F["queued_events (List)"]
        G["_flush_worker (Thread)"]
        H["SQLAlchemy Engine"]
    end

    subgraph "Storage"
        I[("plugins.db (SQLite)")]
    end

    A --> B & C & D
    B -- "Syscall Model" --> E
    C -- "Read/Write Models" --> E
    D -- "Exec Model" --> E
    E --> F
    F --> G
    G --> H
    H --> I
```
**Sources:** [pyplugins/loggers/db.py:47-105](), [pyplugins/loggers/syscalls_logger.py:54-94](), [pyplugins/loggers/rw_logger.py:30-49](), [pyplugins/loggers/exec_logger.py:28-47]()

## Data Models (ORM)

Penguin defines its data models in the `pengutils` package, allowing them to be used both during execution (for logging) and offline (for analysis).

### Base Models
All events inherit from the `Event` class, which contains common metadata:
- `id`: Primary key [pengutils/pengutils/events/base.py:62]().
- `type`: Polymorphic identifier (e.g., "syscall", "read") [pengutils/pengutils/events/base.py:63]().
- `procname`: Name of the process that triggered the event [pengutils/pengutils/events/base.py:64]().
- `proc_id`: The process ID [pengutils/pengutils/events/base.py:65]().

### Specialized Event Types
| Model | Table | Purpose | Key Fields |
| :--- | :--- | :--- | :--- |
| `Syscall` | `syscall` | Records system call details [pengutils/pengutils/events/types.py:120](). | `name`, `retno`, `arg0`-`arg5` (and their string representations) |
| `Read` | `read` | Records file/socket read operations [pengutils/pengutils/events/types.py:40](). | `fd`, `fname`, `buffer` (bytes) |
| `Write` | `write` | Records file/socket write operations [pengutils/pengutils/events/types.py:80](). | `fd`, `fname`, `buffer` (bytes) |
| `Exec` | `exec` | Records process execution [pengutils/pengutils/events/types.py:180](). | `argv`, `envp`, `argc`, `euid`, `egid` |

**Code Entity Mapping: Models to Tables**
```mermaid
classDiagram
    class Base {
        <<DeclarativeBase>>
    }
    class Event {
        +Integer id
        +String type
        +String procname
        +Integer proc_id
    }
    class Syscall {
        +String name
        +Integer retno
        +String retno_repr
        +Integer arg0
        +String arg0_repr
    }
    class Read {
        +Integer fd
        +String fname
        +LargeBinary buffer
    }
    class Write {
        +Integer fd
        +String fname
        +LargeBinary buffer
    }
    class Exec {
        +String argv
        +String envp
        +Integer euid
    }

    Base <|-- Event
    Event <|-- Syscall : Joined Table Inheritance
    Event <|-- Read : Joined Table Inheritance
    Event <|-- Write : Joined Table Inheritance
    Event <|-- Exec : Joined Table Inheritance

    style Event fill:none,stroke-dasharray: 5 5
```
**Sources:** [pengutils/pengutils/events/base.py:37-71](), [pengutils/pengutils/events/types.py:40-213]()

## Event Logging Implementation

### Syscall Logging
The `PyPandaSysLog` plugin hooks into syscall returns and specific entries (like `execve`) [pyplugins/loggers/syscalls_logger.py:89-114](). It uses specialized handlers to resolve arguments like file descriptors or strings from guest memory before passing them to the `DB` plugin [pyplugins/loggers/syscalls_logger.py:121-157]().

### Read/Write Logging
The `RWLog` plugin hooks `on_sys_read_return` and `on_sys_write_return` [pyplugins/loggers/rw_logger.py:51-54](). It captures the actual data buffer using `plugins.mem.read_bytes` and resolves the file descriptor name via `plugins.OSI.get_fd_name` [pyplugins/loggers/rw_logger.py:83-85]().

### Exec Logging
The `ExecLog` plugin does not hook syscalls directly. Instead, it subscribes to the `exec_event` published by the `Execs` plugin [pyplugins/loggers/exec_logger.py:45-47](). This allows it to record high-level process metadata like the full argument vector (`argv`) and environment variables (`envp`) [pyplugins/loggers/exec_logger.py:63-65]().

## Post-Analysis with Pengutils

The `pengutils` package provides a suite of CLI tools and programmatic interfaces to query the `plugins.db` [pengutils/pengutils/__init__.py:1-7]().

### Querying the Database
Users can perform analysis using standard SQLAlchemy queries:
```python
from pengutils.events import Read, Syscall
# Example: Find all reads to a specific file
results = session.query(Read).filter(Read.fname == "/etc/passwd").all()
```
[pengutils/pengutils/events/__init__.py:31-39]()

### CLI Tools
Pengutils includes several standalone tools for inspecting results:
- `syscalls`: Filter and view system call logs with error code explanations [pengutils/pengutils/utils/__init__.py:44]().
- `reads` / `writes`: Extract and view buffer contents from I/O operations [pengutils/pengutils/utils/__init__.py:42-43]().
- `execs`: View the process execution tree and arguments [pengutils/pengutils/utils/__init__.py:41]().
- `tasks`: List all processes that ran during the session [pengutils/pengutils/utils/__init__.py:46]().

**Sources:** [pengutils/pengutils/__init__.py:1-25](), [pengutils/pengutils/utils/__init__.py:1-49](), [pengutils/pengutils/events/__init__.py:1-67]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test_schema.yaml](.github/workflows/test_schema.yaml)
- [Dockerfile](Dockerfile)
- [docs/schema_doc.md](docs/schema_doc.md)
- [pyplugins/analysis/indiv_debug.py](pyplugins/analysis/indiv_debug.py)
- [pyplugins/apis/events.py](pyplugins/apis/events.py)
- [pyplugins/apis/execs.py](pyplugins/apis/execs.py)
- [pyplugins/apis/fs.py](pyplugins/apis/fs.py)
- [pyplugins/apis/kffi.py](pyplugins/apis/kffi.py)
- [pyplugins/apis/mem.py](pyplugins/apis/mem.py)
- [pyplugins/apis/osi.py](pyplugins/apis/osi.py)
- [pyplugins/apis/send_hypercall.py](pyplugins/apis/send_hypercall.py)
- [pyplugins/apis/signals.py](pyplugins/apis/signals.py)
- [pyplugins/apis/syscalls.py](pyplugins/apis/syscalls.py)
- [pyplugins/apis/uprobes.py](pyplugins/apis/uprobes.py)
- [pyplugins/hyper/__init__.py](pyplugins/hyper/__init__.py)
- [pyplugins/hyper/consts.py](pyplugins/hyper/consts.py)
- [pyplugins/hyper/portal.py](pyplugins/hyper/portal.py)
- [pyplugins/interventions/__init__.py](pyplugins/interventions/__init__.py)
- [src/penguin/__main__.py](src/penguin/__main__.py)
- [src/penguin/arch.py](src/penguin/arch.py)
- [src/penguin/common.py](src/penguin/common.py)
- [src/penguin/config_patchers.py](src/penguin/config_patchers.py)
- [src/penguin/defaults.py](src/penguin/defaults.py)
- [src/penguin/gen_config.py](src/penguin/gen_config.py)
- [src/penguin/gen_image.py](src/penguin/gen_image.py)
- [src/penguin/genetic.py](src/penguin/genetic.py)
- [src/penguin/graph_search.py](src/penguin/graph_search.py)
- [src/penguin/manager.py](src/penguin/manager.py)
- [src/penguin/patch_minimizer.py](src/penguin/patch_minimizer.py)
- [src/penguin/patch_search.py](src/penguin/patch_search.py)
- [src/penguin/penguin_config/__init__.py](src/penguin/penguin_config/__init__.py)
- [src/penguin/penguin_config/gen_docs.py](src/penguin/penguin_config/gen_docs.py)
- [src/penguin/penguin_config/structure.py](src/penguin/penguin_config/structure.py)
- [src/penguin/penguin_prep.py](src/penguin/penguin_prep.py)
- [src/penguin/penguin_run.py](src/penguin/penguin_run.py)
- [src/penguin/search_utils.py](src/penguin/search_utils.py)
- [src/penguin/static_analyses.py](src/penguin/static_analyses.py)
- [src/penguin/utils.py](src/penguin/utils.py)

</details>



This glossary defines technical terms, domain-specific jargon, and architectural concepts used throughout the Penguin codebase.

## Core Concepts

### Igloo
The internal name for the guest-side environment and the associated kernel module. It refers to the isolated "cold" environment where the firmware is rehosted.
*   **igloo.ko**: The guest kernel module providing hypercall wrappers and memory-mapped communication support. [src/penguin/gen_image.py:114-116]()
*   **igloo_init**: The entry point binary or script for the guest system (e.g., `/sbin/init` or a custom setup script). [src/penguin/penguin_run.py:123-125]()
*   **/igloo**: The directory on the guest filesystem containing Penguin-specific utilities and configuration. [src/penguin/gen_image.py:71-78]()

### Portal
The primary communication bridge between the Python host (running PANDA) and the guest system. It uses memory-mapped I/O (MMIO) regions and hypercalls to pass commands and data.
*   **Portal Plugin**: Manages interrupt handling and memory region state. [pyplugins/hyper/portal.py:129-143]()
*   **PortalCmd**: A structured object encapsulating an operation (OP), address, size, and PID for guest-host requests. [pyplugins/hyper/portal.py:55-70]()

### ISF (Intermediate Symbol Format)
A JSON-based format (often compressed as `.json.xz`) containing type definitions, struct layouts, and function signatures extracted from DWARF debugging information.
*   **Implementation**: Used by **KFFI** to provide type-safe access to kernel memory and functions. [pyplugins/apis/kffi.py:80-88]()

---

## Technical Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Cosi** | Context-sensitive ISF. A version of ISF mapping specifically to a kernel build. | [pyplugins/apis/kffi.py:80]() |
| **Hypercall** | A software instruction used by the guest to request services from the hypervisor (PANDA). | [pyplugins/hyper/portal.py:181-187]() |
| **KFFI** | Kernel Foreign Function Interface. Allows Python plugins to call guest kernel functions. | [pyplugins/apis/kffi.py:58-69]() |
| **Patch** | A YAML file containing modifications to the base configuration (e.g., adding a pseudofile). | [src/penguin/gen_config.py:145-154]() |
| **Pseudofile** | An emulated file in the guest `/dev` or `/proc` that intercepts I/O to provide mock data. | [src/penguin/config_patchers.py:31]() |
| **Uprobe** | User-space probe. A mechanism to hook functions inside guest user-space binaries. | [pyplugins/apis/uprobes.py:22-28]() |

---

## Architecture Diagrams

### From Natural Language to Code: System Initialization
This diagram maps the high-level concept of "Starting an Analysis" to the specific classes and files responsible for the lifecycle.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Run the firmware'"]
        B["'Generate Disk Image'"]
        C["'Start PANDA'"]
    end

    subgraph "Code Entity Space"
        D["penguin_run.py:run_config()"]
        E["gen_image.py:make_image()"]
        F["PandaRunner:run()"]
        G["Panda(arch=...)"]
    end

    A --> D
    D --> E
    D --> F
    F --> G
    
    style D ffill:#fff,stroke-dasharray: 5 5
    style E ffill:#fff,stroke-dasharray: 5 5
    style F ffill:#fff,stroke-dasharray: 5 5
```
**Sources**: [src/penguin/penguin_run.py:68-115](), [src/penguin/gen_image.py:119-131](), [src/penguin/manager.py:156-168]()

### From Natural Language to Code: Guest-Host Communication
This diagram maps "Requesting Data from Guest" to the underlying Portal implementation.

```mermaid
graph LR
    subgraph "Natural Language Space"
        H["'Call Kernel Function'"]
        I["'Handle Interrupt'"]
    end

    subgraph "Code Entity Space"
        J["KFFI:call_function()"]
        K["Portal:queue_interrupt()"]
        L["PortalCmd(op, addr, ...)"]
        M["IGLOO_HYPER_PORTAL_INTERRUPT"]
    end

    H --> J
    J --> L
    L --> K
    I --> M
    M --> K
```
**Sources**: [pyplugins/apis/kffi.py:68](), [pyplugins/hyper/portal.py:55-68](), [pyplugins/hyper/portal.py:186-187]()

---

## Domain Concepts

### Scoring Categories
Penguin uses a multi-dimensional scoring system to evaluate the "health" of a rehosted firmware instance.
*   **execs**: Number of successful `execve` calls.
*   **bound_sockets**: Number of network sockets bound to ports.
*   **nopanic**: Boolean (1 or 0) indicating if the kernel crashed.
*   **blocks_covered**: Unique basic blocks executed in the guest.
*   **Implementation**: Calculated in `manager.py`. [src/penguin/manager.py:28-38]()

### Search Strategies
Algorithms used to explore the configuration space to find a working emulation.
*   **Graph Search**: Explores a dependency graph of mitigations. [src/penguin/__main__.py:125-129]()
*   **Genetic Algorithm (GA)**: Evolves configurations using mutation and crossover. [src/penguin/__main__.py:131-135]()
*   **Patch Minimizer**: Reduces a working configuration to the smallest set of necessary patches. [src/penguin/__main__.py:143-147]()

### Static Analysis Modules
Modules that run before emulation to gather facts about the firmware filesystem.
*   **ArchId**: Identifies CPU architecture and endianness. [src/penguin/gen_config.py:114]()
*   **InitFinder**: Locates potential init binaries. [src/penguin/gen_config.py:115]()
*   **LibrarySymbols**: Extracts exported symbols from shared objects. [src/penguin/gen_config.py:120]()

---

## Abbreviations

*   **ABI**: Application Binary Interface (e.g., `mips-o32`, `arm-hf`). [pyplugins/apis/kffi.py:120-123]()
*   **MMIO**: Memory Mapped Input/Output. [pyplugins/hyper/portal.py:5]()
*   **NVRAM**: Non-Volatile RAM. Emulated via `libnvram` and pseudofiles. [Dockerfile:8]()
*   **QCOW2**: QEMU Copy-On-Write version 2. The disk image format used for guests. [src/penguin/penguin_run.py:165]()
*   **SMP**: Symmetric Multi-Processing (Number of CPUs). [pyplugins/hyper/portal.py:161-162]()

**Sources**:
*   [src/penguin/penguin_run.py]()
*   [src/penguin/manager.py]()
*   [pyplugins/hyper/portal.py]()
*   [pyplugins/apis/kffi.py]()
*   [src/penguin/gen_config.py]()
*   [src/penguin/gen_image.py]()
*   [src/penguin/__main__.py]()