<!-- source: DeepWiki mcp.deepwiki.com · repo rehosting/penguin · page 3 Core Architecture · fetched 2026-11-16 -->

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

