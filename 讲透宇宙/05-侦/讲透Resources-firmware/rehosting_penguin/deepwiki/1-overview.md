<!-- source: DeepWiki mcp.deepwiki.com · repo rehosting/penguin · page 1 Overview · fetched 2026-11-16 -->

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

