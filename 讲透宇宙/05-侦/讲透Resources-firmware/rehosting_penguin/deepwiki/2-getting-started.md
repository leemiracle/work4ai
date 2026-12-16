<!-- source: DeepWiki mcp.deepwiki.com · repo rehosting/penguin · page 2 Getting Started · fetched 2026-11-16 -->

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

