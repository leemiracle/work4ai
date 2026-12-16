# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python.yml](.github/workflows/python.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [ida-plugin.json](ida-plugin.json)
- [pyproject.toml](pyproject.toml)
- [resources/assets/disasmview_context_menu.png](resources/assets/disasmview_context_menu.png)
- [resources/assets/gui_plugin_configuration.png](resources/assets/gui_plugin_configuration.png)
- [resources/assets/gui_plugin_configuration_v2.png](resources/assets/gui_plugin_configuration_v2.png)
- [resources/assets/pseudocode_context_menu.png](resources/assets/pseudocode_context_menu.png)
- [resources/assets/test_chained_add_after.png](resources/assets/test_chained_add_after.png)
- [resources/assets/test_cst_simplification_after.png](resources/assets/test_cst_simplification_after.png)
- [resources/assets/test_cst_simplification_before.png](resources/assets/test_cst_simplification_before.png)
- [resources/assets/test_mba_guessing_after.png](resources/assets/test_mba_guessing_after.png)
- [resources/assets/test_mba_guessing_before.png](resources/assets/test_mba_guessing_before.png)
- [resources/assets/test_opaque_predicate_after.png](resources/assets/test_opaque_predicate_after.png)
- [resources/d810ng-logo.png](resources/d810ng-logo.png)
- [src/d810/__init__.py](src/d810/__init__.py)
- [src/d810/speedups/install.py](src/d810/speedups/install.py)
- [src/d810ng.py](src/d810ng.py)
- [tests/unit/optimizers/microcode/flow/flattening/__init__.py](tests/unit/optimizers/microcode/flow/flattening/__init__.py)
- [tools/install_speedups.py](tools/install_speedups.py)

</details>



D810-ng is an IDA Pro plugin that performs deobfuscation at the Hex-Rays decompiler microcode level. It intercepts and transforms microcode during decompilation to simplify obfuscated code patterns, making reverse engineering analysis more efficient. The plugin operates transparently within the decompilation workflow, applying configurable optimization rules to improve pseudocode readability.

**Scope**: This page provides a high-level architectural overview of D810-ng's core systems and how they interact. For installation and configuration details, see [Getting Started](#2). For implementation details of specific subsystems, see [Core Architecture](#3).

## Purpose and Design Philosophy

D810-ng (Next Generation) is designed around three core principles:

1. **Minimal Workflow Disruption**: The plugin integrates directly into IDA Pro's decompilation pipeline via `ida_hexrays` callbacks. Users enable deobfuscation via the `Ctrl-Shift-D` hotkey and decompile functions normally [README.md:7-11](), [src/d810ng.py:54-55]().
2. **Extensibility**: New deobfuscation rules can be added by creating subclasses of base rule types. The registry system automatically discovers rules, and a Domain Specific Language (DSL) allows for Z3-verified MBA rule creation without manual proofs [README.md:12-14](), [README.md:95-111]().
3. **Performance Transparency**: While deobfuscation adds overhead, the goal is to remain transparent. Performance is managed through Cython speedups and caching [README.md:15-17](), [src/d810/__init__.py:3-6]().

**Sources**: [README.md:3-18](), [src/d810ng.py:39-67](), [src/d810/__init__.py:1-10]()

## High-Level Architecture

The following diagram maps the high-level system components to their respective code entities and demonstrates the data flow from IDA Pro through the D810-ng optimization pipeline.

### System Entity Map

```mermaid
graph TB
    subgraph "IDA Pro & Hex-Rays"
        IDA["IDA Pro (idaapi)"]
        HEXRAYS["Hex-Rays Decompiler (ida_hexrays)"]
    end
    
    subgraph "Plugin Orchestration"
        PLUGIN["D810Plugin<br/>(src/d810ng.py)"]
        STATE["D810State<br/>(src/d810/manager.py)"]
        MANAGER["D810Manager<br/>(src/d810/manager.py)"]
    end
    
    subgraph "Optimization Engine"
        INS_OPT["InstructionOptimizerManager<br/>(src/d810/hexrays/hexrays_hooks.py)"]
        BLK_OPT["BlockOptimizerManager<br/>(src/d810/hexrays/hexrays_hooks.py)"]
        HOOK["HexraysDecompilationHook<br/>(src/d810/hexrays/hexrays_hooks.py)"]
    end
    
    subgraph "Analysis & Transformation"
        AST["AST System<br/>(src/d810/expr)"]
        Z3_UTIL["Z3 Utilities<br/>(src/d810/z3_utils.py)"]
        MBA_DSL["MBA DSL<br/>(src/d810/mba/dsl.py)"]
    end

    IDA -->|"loads"| PLUGIN
    PLUGIN -->|"manages"| STATE
    STATE -->|"orchestrates"| MANAGER
    MANAGER -->|"installs"| HOOK
    HOOK -->|"intercepts"| HEXRAYS
    
    HOOK -->|"dispatches to"| INS_OPT
    HOOK -->|"dispatches to"| BLK_OPT
    
    INS_OPT -->|"uses"| AST
    BLK_OPT -->|"uses"| AST
    AST -->|"verifies with"| Z3_UTIL
    MBA_DSL -->|"defines rules for"| AST
```

**Core Components**:
- **`D810Plugin`**: The main entry point inheriting from `idaapi.plugin_t`. It handles the IDA UI integration and hotkey registration [src/d810ng.py:39-67]().
- **`D810State`**: A singleton managing the global state of the plugin, including project loading and lifecycle hooks [src/d810ng.py:63]().
- **`D810Manager`**: Orchestrates the active optimization session, managing the start/stop of hooks and rule configuration.
- **`HexraysDecompilationHook`**: Inherits from `ida_hexrays.Hexrays_Hooks` to intercept microcode at various maturity levels.

**Sources**: [src/d810ng.py:39-155](), [README.md:42-84]()

## Plugin Lifecycle and Hot-Reloading

D810-ng features a robust lifecycle management system that supports hot-reloading without restarting IDA Pro.

```mermaid
sequenceDiagram
    participant User
    participant Plugin as D810Plugin (src/d810ng.py)
    participant Reloader as ida_reloader (d810._vendor)
    participant State as D810State (src/d810/manager.py)

    User->>Plugin: Press Ctrl-Shift-D
    Plugin->>State: late_init()
    Note over State: Discovers rules & configs
    
    User->>Plugin: Trigger "Reload" Action
    Plugin->>Reloader: reload_package(d810)
    Note over Reloader: Builds static import graph
    Note over Reloader: Topological sort of modules
    Reloader->>Plugin: Modules reloaded in order
    Plugin->>User: "D810 initialized"
```

The `D810Plugin` uses a custom vendorized `ida_reloader` to manage module dependencies during development. It builds a deterministic topological order of modules to ensure that all internal dependencies are reloaded before the code that relies on them [src/d810ng.py:126-151]().

**Sources**: [src/d810ng.py:83-151](), [pyproject.toml:30-31]()

## Microcode Transformation Pipeline

D810-ng operates at multiple microcode maturity levels, allowing it to perform different types of optimizations as the decompiler's understanding of the code evolves [README.md:44-45]().

### Maturity Levels and Optimization Categories

| Level | Maturity Name | Optimization Type | Examples |
|-------|---------------|-------------------|----------|
| **LOCOPT** | Local Optimization | Instruction-level simplification | MBA simplification, Constant folding [README.md:48-51]() |
| **CALLS** | Call Analysis | Control-flow & Inlining | Indirect call resolution, Helper inlining [README.md:81-82]() |
| **GLBOPT** | Global Optimization | Flow-level transformation | Control-flow unflattening, Opaque predicate removal [README.md:52, 63-72]() |

### Transformation Data Flow

```mermaid
graph LR
    subgraph "Hex-Rays Pipeline"
        M_IN["Native Microcode<br/>(mop_t / minsn_t)"]
        M_OUT["Optimized Microcode"]
    end

    subgraph "D810 Analysis"
        direction TB
        AST_CONV["mop_to_ast()<br/>(src/d810/expr/utils.py)"]
        RULE_MATCH["PatternMatchingRule<br/>(src/d810/mba/rules.py)"]
        Z3_PROVE["verify_rule()<br/>(Z3 Solver)"]
        MOP_GEN["create_mop()<br/>(AST to Microcode)"]
    end

    M_IN --> AST_CONV
    AST_CONV --> RULE_MATCH
    RULE_MATCH -->|"if MBA"| Z3_PROVE
    RULE_MATCH --> MOP_GEN
    MOP_GEN --> M_OUT
```

1. **Conversion**: Native Hex-Rays `mop_t` structures are converted into an internal AST representation [README.md:97]().
2. **Matching**: Rules (e.g., `VerifiableRule`) match patterns in the AST. MBA rules use a symbolic DSL [README.md:101-111]().
3. **Verification**: For MBA rules, the `VerificationEngine` (using Z3) ensures the `PATTERN` and `REPLACEMENT` are equivalent [README.md:113-115]().
4. **Generation**: If a match is found and verified, the AST is converted back into optimized microcode and returned to the decompiler.

**Sources**: [README.md:42-121](), [src/d810/speedups/install.py:16]()

## Optimization Rule Categories

D810-ng categorizes its deobfuscation capabilities into three main areas:

1. **Instruction-Level**: Simplifies expressions (MBA, Hacker's Delight, constant folding) [README.md:42-58]().
2. **Control-Flow Unflattening**: Restores natural control flow from dispatchers (O-LLVM, Tigress, Hodur) [README.md:59-72]().
3. **Flow Optimizations**: Non-unflattening transformations like block merging and indirect branch resolution [README.md:74-84]().

**Sources**: [README.md:42-94](), [ida-plugin.json:12-14]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python.yml](.github/workflows/python.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [ida-plugin.json](ida-plugin.json)
- [pyproject.toml](pyproject.toml)
- [src/d810/__init__.py](src/d810/__init__.py)
- [src/d810/conf/bogus_loops.json](src/d810/conf/bogus_loops.json)
- [src/d810/conf/default_unflattening_approov.json](src/d810/conf/default_unflattening_approov.json)
- [src/d810/conf/default_unflattening_ollvm.json](src/d810/conf/default_unflattening_ollvm.json)
- [src/d810/conf/default_unflattening_switch_case.json](src/d810/conf/default_unflattening_switch_case.json)
- [src/d810/conf/example_libobfuscated.json](src/d810/conf/example_libobfuscated.json)
- [src/d810/conf/flatfold.json](src/d810/conf/flatfold.json)
- [src/d810/speedups/install.py](src/d810/speedups/install.py)
- [tests/system/runtime/optimizers/microcode/flow/test_mba_state_preconditioner.py](tests/system/runtime/optimizers/microcode/flow/test_mba_state_preconditioner.py)
- [tests/unit/optimizers/microcode/flow/flattening/__init__.py](tests/unit/optimizers/microcode/flow/flattening/__init__.py)
- [tools/install_speedups.py](tools/install_speedups.py)

</details>



## Purpose and Scope

This section provides an overview of D810-ng and guides you through the initial setup and basic concepts needed to start using the plugin. For detailed installation instructions and requirements, see [Installation and Requirements](#2.1). For information about creating and managing configurations, see [Configuration System](#2.2). For step-by-step usage instructions, see [Basic Usage](#2.3).

**Sources:** [README.md:1-40]()

## What is D810-ng

D810-ng (Next Generation) is an IDA Pro plugin used to deobfuscate code at decompilation time by modifying IDA Pro microcode [README.md:5-7](). It hooks into the Hex-Rays decompiler's microcode generation pipeline and applies optimization rules to simplify obfuscated code patterns. The plugin operates transparently during decompilation, requiring minimal changes to your standard reverse engineering workflow [README.md:10-17]().

The plugin is designed with three primary goals:

1. **Minimal workflow impact** - Fully integrated into IDA Pro, activating automatically during decompilation [README.md:10-11]().
2. **Extensibility** - Fast creation of new deobfuscation rules through a plugin architecture [README.md:12-13]().
3. **Configurability** - Project-based configurations allow rule customization without modifying source code [README.md:14]().

**Supported Obfuscation Patterns:**
- **Instruction-Level**: MBA (Mixed Boolean-Arithmetic), Hacker's Delight bit-twiddling, O-LLVM patterns, constant folding, and predicate simplifications [README.md:42-58]().
- **Control-Flow**: Restoration of natural control flow from flattened dispatchers (O-LLVM, Tigress, Hodur/PlugX, Approov) [README.md:59-73]().
- **Flow Optimizations**: Block merging, opaque jump fixing, and indirect call/branch resolution [README.md:74-84]().

**Sources:** [README.md:5-17](), [README.md:42-84]()

## System Requirements

D810-ng requires:
- **IDA Pro version 9.0 or later** [ida-plugin.json:11-11]() (requires microcode Python API).
- **Python 3.10 or higher** [pyproject.toml:7-7]().
- **Z3 solver** (specifically `z3-solver>=4.13,<4.15.5` is recommended for symbolic analysis) [.github/workflows/python.yml:52-52]().

For complete installation instructions, see [Installation and Requirements](#2.1).

**Sources:** [ida-plugin.json:11-11](), [pyproject.toml:7-7](), [.github/workflows/python.yml:52-52]()

## Core Architecture Overview

D810-ng is built around a singleton state manager and a project-based configuration system.

### State Management

The plugin uses `D810State` as a singleton manager that controls the entire plugin lifecycle. This class coordinates:

- **Configuration Loading** - Loads settings and manages project profiles.
- **Rule Discovery** - Discovers and instantiates optimization rules from registries.
- **Lifecycle Control** - Manages plugin start/stop through orchestration logic.

**Key Entities:**
- `D810State`: The central singleton managing plugin lifecycle and project context.
- `D810Manager`: Orchestrates the actual hooking into Hex-Rays and optimization rule execution.
- `ProjectManager`: Handles discovery and loading of JSON configuration files.

**Sources:** [README.md:30-40](), [ida-plugin.json:5-5]()

### Plugin Lifecycle

```mermaid
stateDiagram-v2
    [*] --> "Uninitialized"
    "Uninitialized" --> "Initialized" : "D810State.__init__()"
    "Initialized" --> "Loaded" : "state.load()"
    "Loaded" --> "Started" : "state.start_d810()"
    "Started" --> "Deobfuscating" : "Hex-Rays_Event_Callback"
    "Deobfuscating" --> "Started" : "Decompilation_Complete"
    "Started" --> "Stopped" : "state.stop_d810()"
    "Stopped" --> "Loaded" : "Ready_to_restart"
    "Loaded" --> "Unloaded" : "state.unload()"
    "Unloaded" --> [*]
    
    note right of "Initialized"
        "ProjectManager_Created"
    end note
    
    note right of "Loaded"
        "Rules_Discovered"
        "GUI_Initialized"
    end note
    
    note right of "Started"
        "Hexrays_Hooks_Installed"
    end note
```

**Sources:** [README.md:31-40](), [ida-plugin.json:1-15]()

### Project-Based Configuration

D810-ng uses a project-based configuration system where each project defines active rule sets and parameters.

```mermaid
graph TB
    subgraph "Configuration_Discovery"
        PROJMGR["ProjectManager"]
        CONF_DIR["src/d810/conf/*.json"]
        USER_DIR["~/.d810/*.json"]
        
        CONF_DIR --> PROJMGR
        USER_DIR --> PROJMGR
    end
    
    subgraph "Runtime_Context"
        STATE["D810State"]
        CUR_PROJ["ProjectConfiguration"]
        INS_RULES["Instruction_Rules"]
        BLK_RULES["Block_Rules"]
        
        STATE -->|manages| CUR_PROJ
        CUR_PROJ -->|defines| INS_RULES
        CUR_PROJ -->|defines| BLK_RULES
    end
    
    PROJMGR -->|populates| STATE
```

**Sources:** [src/d810/conf/example_libobfuscated.json:1-10](), [src/d810/conf/flatfold.json:1-10](), [src/d810/conf/bogus_loops.json:1-5]()

### Configuration File Structure

Project configurations are stored as JSON files. Each configuration contains:

| Field | Type | Description |
|-------|------|-------------|
| `description` | string | Human-readable project description [src/d810/conf/flatfold.json:2-2]() |
| `ins_rules` | list | Instruction-level rules (e.g., `RotateHelperInlineRule`, `MBA` rules) [src/d810/conf/flatfold.json:3-10]() |
| `blk_rules` | list | Block-level rules (e.g., `Unflattener`, `JumpFixer`) [src/d810/conf/bogus_loops.json:4-11]() |

**Sources:** [src/d810/conf/flatfold.json:1-10](), [src/d810/conf/bogus_loops.json:1-11]()

## Quick Start Workflow

### Step 1: Load the Plugin
Press `Ctrl-Shift-D` in IDA Pro to load the D810-ng plugin and view the configuration GUI [README.md:31-34]().

### Step 2: Select a Project Configuration
Choose a configuration that matches your target's obfuscation:
- **`default_unflattening_ollvm.json`**: For O-LLVM flattened control flow [src/d810/conf/default_unflattening_ollvm.json:1-2]().
- **`bogus_loops.json`**: For Approov-style while-loop obfuscation [src/d810/conf/bogus_loops.json:1-2]().
- **`hodur_deobfuscation.json`**: For PlugX/Hodur malware patterns [README.md:92-92]().

### Step 3: Start Deobfuscation
Click the **Start** button to install Hex-Rays hooks. The plugin will now automatically process decompiled functions [README.md:38-40]().

### Step 4: Decompile Functions
Decompile any function (F5). D810-ng applies rules at multiple maturity levels, such as `MMAT_LOCOPT` or `MMAT_GLBOPT` [README.md:44-44]().

### Step 5: Stop Deobfuscation
Click **Stop** to remove hooks and return to IDA's default decompilation behavior [README.md:32-40]().

## Performance Speedups

D810-ng includes optional Cython-based speedups to improve performance during complex deobfuscation [pyproject.toml:18-19](). These can be installed using the helper script:
- `python -m d810.speedups.install` [src/d810/speedups/install.py:40-41]().

**Sources:** [pyproject.toml:18-19](), [src/d810/speedups/install.py:1-46]()

## Next Steps

1. **[Installation and Requirements](#2.1)** — Cover IDA version requirements, Python dependencies, and Z3 installation.
2. **[Configuration System](#2.2)** — Explain project configurations and rule activation.
3. **[Basic Usage](#2.3)** — Walk through starting/stopping and interpreting results.

**Sources:** Wiki Table of Contents structure.

---

# Page: Installation and Requirements

# Installation and Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python.yml](.github/workflows/python.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [docker-compose.yml](docker-compose.yml)
- [ida-plugin.json](ida-plugin.json)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [src/d810/__init__.py](src/d810/__init__.py)
- [src/d810/mba/backends/z3.py](src/d810/mba/backends/z3.py)
- [src/d810/optimizers/microcode/flow/flattening/loop_prover.py](src/d810/optimizers/microcode/flow/flattening/loop_prover.py)
- [src/d810/speedups/bootstrap.py](src/d810/speedups/bootstrap.py)
- [src/d810/speedups/install.py](src/d810/speedups/install.py)
- [src/include/d810_simd.h](src/include/d810_simd.h)
- [tests/unit/ctree/test_patterns.py](tests/unit/ctree/test_patterns.py)
- [tests/unit/optimizers/microcode/flow/flattening/__init__.py](tests/unit/optimizers/microcode/flow/flattening/__init__.py)
- [tools/install_speedups.py](tools/install_speedups.py)

</details>



This page covers the prerequisites, installation steps, and setup verification for D810-ng. For information about configuring the plugin after installation, see [Configuration System](#2.2). For initial usage, see [Basic Usage](#2.3).

## Prerequisites

D810-ng requires specific versions of IDA Pro and Python, along with the Hex-Rays Decompiler's microcode API. The Z3 theorem prover is optional but strongly recommended for symbolic analysis and rule verification features.

### Required Components

**IDA Pro Version**

D810-ng requires **IDA Pro 9.0 or later**. Earlier versions lack the necessary Python bindings and microcode API maturity levels required for the plugin's orchestration. The plugin is metadata-compatible with IDA 9.0+ and uses the modern entry point system [ida-plugin.json:1-15]().

**Python Version**

Python **3.10 or higher** is required [pyproject.toml:7-7](). The codebase utilizes modern features such as:
- Structural pattern matching (`match`/`case`)
- Advanced type hinting (`typing-extensions`) [pyproject.toml:16-16]()
- Modern asynchronous and concurrent testing utilities [pyproject.toml:25-25]()

**Hex-Rays Decompiler**

The Hex-Rays Decompiler must be licensed and functional, as D810-ng hooks into the decompilation pipeline to modify microcode instructions (`minsn_t`) and operands (`mop_t`) [README.md:7-17]().

Sources: [ida-plugin.json:11-12](), [pyproject.toml:7-16](), [README.md:7-17]()

### Installation Dependencies

```mermaid
graph TB
    subgraph Requirements["System Requirements"]
        IDA["IDA Pro 9.0+<br/>(ida-plugin.json)"]
        PYTHON["Python 3.10+<br/>(pyproject.toml)"]
        HEXRAYS["Hex-Rays Decompiler"]
    end
    
    subgraph Dependencies["Python Dependencies"]
        TYPING["typing-extensions<br/>(Required)"]
        Z3["z3-solver >=4.13, <4.15.5<br/>(Recommended)"]
        CYTHON["Cython >=3.0.0<br/>(Optional Speedups)"]
    end
    
    subgraph Plugin["D810-ng Architecture"]
        BOOTSTRAP["d810/speedups/bootstrap.py<br/>Path Management"]
        Z3_BACKEND["d810/mba/backends/z3.py<br/>Pure Symbolic Logic"]
        Z3_UTILS["d810/expr/z3_utils.py<br/>IDA-Specific Logic"]
    end
    
    IDA -->|executes| BOOTSTRAP
    PYTHON -->|interprets| BOOTSTRAP
    BOOTSTRAP -->|loads| TYPING
    BOOTSTRAP -->|optional load| Z3
    Z3 -->|powers| Z3_BACKEND
    Z3 -->|powers| Z3_UTILS
    
    style Requirements fill:#f9f9f9
    style Dependencies fill:#fff9e6
    style Plugin fill:#e6f3ff
```

**Dependency Resolution at Runtime**

The plugin uses a bootstrap mechanism to manage dependencies, especially for isolated environments. The `ensure_speedups_on_path` function [src/d810/speedups/bootstrap.py:21-39]() manages a private dependency directory, typically at `~/.d810-speedups`.

Sources: [src/d810/speedups/bootstrap.py:9-39](), [pyproject.toml:16-20]()

## Installing Z3 (Recommended)

Z3 enables symbolic analysis, SMT-based simplification, and the verification of MBA (Mixed Boolean-Arithmetic) rules.

### Installation via Internal Helper

D810-ng provides a helper to install Z3 into an isolated directory to avoid conflicts with other IDA plugins:

```bash
# Using the provided script
python -m d810.speedups.install
```
This script installs `z3-solver>=4.13,<4.15.5` into the directory returned by `get_speedups_dir()` [src/d810/speedups/install.py:22-37]().

### Manual Installation

Alternatively, you can install it via pip for the IDA Python environment:

```bash
pip install "z3-solver>=4.13,<4.15.5"
```

### Z3 Architecture in D810-ng

D810-ng maintains two distinct Z3 modules to allow for testing outside of IDA:
1. **`d810.mba.backends.z3`**: Pure symbolic logic for rule verification (IDA-independent) [src/d810/mba/backends/z3.py:15-32]().
2. **`d810.expr.z3_utils`**: IDA-specific logic for runtime microcode deobfuscation [src/d810/mba/backends/z3.py:33-43]().

Sources: [src/d810/speedups/install.py:16-37](), [src/d810/mba/backends/z3.py:10-56]()

## Optional Speedups (Cython)

For performance-critical deobfuscation, D810-ng supports Cython-based speedups. This requires the IDA SDK.

### Building Speedups

To build the Cython extensions, set the `D810_BUILD_SPEEDUPS` environment variable:

```bash
D810_BUILD_SPEEDUPS=1 pip install -e .[speedups]
```

The build process [setup.py:182-205]() will:
1. Locate or download the IDA SDK [setup.py:88-154]().
2. Detect the platform (Windows, Linux, Darwin) [setup.py:156-170]().
3. Compile the `d810.speedups.cythxr` module.

Sources: [setup.py:26-38](), [setup.py:88-154](), [setup.py:182-205]()

## Plugin Installation

### Directory Structure

D810-ng follows the modern IDA Pro plugin layout. The entry point is defined in `ida-plugin.json` as `src/d810ng.py` [ida-plugin.json:5-5]().

**Installation Steps**:
1. Clone the repository.
2. Install dependencies: `pip install .` or `pip install -e .[dev,speedups]`.
3. Link or copy the `src/` contents to your IDA `plugins` directory.

### File Entity Mapping

```mermaid
graph LR
    subgraph Repo["Repository Root"]
        PYPROJ["pyproject.toml<br/>Metadata & Deps"]
        IDA_JSON["ida-plugin.json<br/>IDA Plugin Info"]
        SRC["src/"]
    end
    
    subgraph SrcDir["src/"]
        LOADER["d810ng.py<br/>Entry Point"]
        D810_PKG["d810/"]
    end
    
    subgraph CorePkg["d810/"]
        INIT_PY["__init__.py<br/>Bootstrap Logic"]
        CONF["conf/<br/>JSON Configs"]
        MBA["mba/<br/>DSL & Rules"]
        OPTIMIZERS["optimizers/<br/>Microcode Rules"]
        SPEEDUPS["speedups/<br/>Bootstrap & Install"]
    end
    
    PYPROJ -->|defines| D810_PKG
    IDA_JSON -->|points to| LOADER
    SRC -->|contains| LOADER
    SRC -->|contains| D810_PKG
    D810_PKG -->|contains| INIT_PY
    D810_PKG -->|contains| CONF
    D810_PKG -->|contains| MBA
    D810_PKG -->|contains| OPTIMIZERS
    D810_PKG -->|contains| SPEEDUPS
    
    style Repo fill:#f0f0f0
    style SrcDir fill:#e6f3ff
    style CorePkg fill:#fff9e6
```

Sources: [ida-plugin.json:1-15](), [pyproject.toml:33-43](), [src/d810/__init__.py:1-10]()

## Verification and First Run

### Loading the Plugin

The plugin is loaded by IDA Pro on startup. It can be triggered manually via the UI or using the configured shortcut (default `Ctrl-Shift-D`) [README.md:30-32]().

### Verification Checklist

1. **Version Check**: Verify version `0.6.6` is displayed [src/d810/__init__.py:1-1]().
2. **Z3 Check**: Ensure Z3 is available. If not, the plugin will log a warning but continue with reduced functionality [src/d810/mba/backends/z3.py:87-89]().
3. **Speedups Check**: If built, the log should confirm `Cython speedups available` [src/d810/__init__.py:3-9]().
4. **Configuration Check**: Verify that default JSON configurations (e.g., `default_unflattening_ollvm.json`) are visible in the GUI [README.md:89-93]().

### Common Issues

| Symptom | Cause | Resolution |
|---------|-------|------------|
| `ImportError: z3` | Z3 not in `sys.path` | Run `python -m d810.speedups.install` [src/d810/speedups/install.py:40-45]() |
| Speedups not loading | Compilation failed | Check `D810_BUILD_SPEEDUPS=1` and IDA SDK path [setup.py:26-30]() |
| Plugin not appearing | IDA version < 9.0 | Upgrade IDA Pro [ida-plugin.json:11-11]() |

Sources: [src/d810/__init__.py:1-10](), [src/d810/mba/backends/z3.py:87-89](), [README.md:30-32](), [setup.py:26-30]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/d810/conf/bogus_loops.json](src/d810/conf/bogus_loops.json)
- [src/d810/conf/default_instruction_only.json](src/d810/conf/default_instruction_only.json)
- [src/d810/conf/default_unflattening_approov.json](src/d810/conf/default_unflattening_approov.json)
- [src/d810/conf/default_unflattening_ollvm.json](src/d810/conf/default_unflattening_ollvm.json)
- [src/d810/conf/default_unflattening_switch_case.json](src/d810/conf/default_unflattening_switch_case.json)
- [src/d810/conf/eidolon.json](src/d810/conf/eidolon.json)
- [src/d810/conf/example_hodur.json](src/d810/conf/example_hodur.json)
- [src/d810/conf/example_libobfuscated.json](src/d810/conf/example_libobfuscated.json)
- [src/d810/conf/example_libobfuscated_no_fixprecedessor.json](src/d810/conf/example_libobfuscated_no_fixprecedessor.json)
- [src/d810/conf/flatfold.json](src/d810/conf/flatfold.json)
- [src/d810/conf/flatfold_no_predicate_loop_fix.json](src/d810/conf/flatfold_no_predicate_loop_fix.json)
- [src/d810/conf/state_machine_loops.json](src/d810/conf/state_machine_loops.json)
- [src/d810/core/__init__.py](src/d810/core/__init__.py)
- [src/d810/core/persistence.py](src/d810/core/persistence.py)
- [src/d810/core/rule_scope.py](src/d810/core/rule_scope.py)
- [src/d810/core/tracker_components.py](src/d810/core/tracker_components.py)
- [src/d810/hexrays/block_helpers.py](src/d810/hexrays/block_helpers.py)
- [src/d810/optimizers/caching.py](src/d810/optimizers/caching.py)
- [src/d810/optimizers/microcode/instructions/analysis/pattern_guess.py](src/d810/optimizers/microcode/instructions/analysis/pattern_guess.py)
- [src/d810/optimizers/microcode/instructions/chain/chain_rules.py](src/d810/optimizers/microcode/instructions/chain/chain_rules.py)
- [tests/system/runtime/optimizers/microcode/flow/test_mba_state_preconditioner.py](tests/system/runtime/optimizers/microcode/flow/test_mba_state_preconditioner.py)
- [tests/system/runtime/test_netnode_wrapper.py](tests/system/runtime/test_netnode_wrapper.py)

</details>



## Purpose and Scope

The Configuration System manages D810's settings, project profiles, and optimization rule activation. It provides a multi-tier architecture: global plugin configuration (`D810Configuration`), per-project configurations (`ProjectConfiguration`), and fine-grained per-function rule overrides. Each project profile defines which optimization rules are active and their individual settings, allowing users to customize deobfuscation strategies for different obfuscation patterns without modifying code.

For information about the registry system that discovers available rules, see [Registry and Auto-Registration](#6.1). For details on creating custom project configurations, see [Configuration Profiles](#6.4).

---

## Architecture Overview

The configuration system consists of three primary components: `D810Configuration` for global settings, `ProjectManager` for project discovery and management, and `ProjectConfiguration` instances representing individual project profiles. These are coordinated by `D810State`, which maintains runtime state and interacts with a persistence layer (`SQLiteOptimizationStorage` or `NetnodeOptimizationStorage`) for per-function overrides.

### Configuration Class Hierarchy

```mermaid
graph TB
    subgraph "Runtime State"
        D810State["D810State<br/>(Singleton)"]
        RuleScope["RuleScopeService<br/>Rule filtering logic"]
    end
    
    subgraph "Global Configuration"
        D810Config["D810Configuration<br/>Global settings"]
        LogDir["log_dir: Path"]
        ConfigDir["config_dir: Path"]
        GlobalOpts["Global options<br/>dump_intermediate_microcode<br/>generate_z3_code<br/>erase_logs_on_reload"]
    end
    
    subgraph "Project Management"
        ProjectMgr["ProjectManager<br/>Discovery & CRUD"]
        ProjectDict["_projects: dict[str, ProjectConfiguration]"]
    end
    
    subgraph "Project Configuration"
        ProjectConf["ProjectConfiguration<br/>Rule activation profile"]
        ProjPath["path: Path<br/>JSON file"]
        ProjDesc["description: str"]
        InsRules["ins_rules: list[RuleConfig]"]
        BlkRules["blk_rules: list[RuleConfig]"]
    end
    
    subgraph "Persistence & Overrides"
        Storage["SupportsOptimizationStorage<br/>(SQLite/Netnode)"]
        FuncRules["FunctionRuleConfig<br/>enabled_rules/disabled_rules"]
        Recipe["ActiveRuleRecipeConfig<br/>Global recipe selector"]
    end
    
    D810State -->|"holds"| D810Config
    D810State -->|"manages via"| ProjectMgr
    D810State -->|"uses"| RuleScope
    RuleScope -->|"queries"| Storage
    
    D810Config -->|"contains"| LogDir
    D810Config -->|"contains"| ConfigDir
    D810Config -->|"contains"| GlobalOpts
    
    ProjectMgr -->|"stores"| ProjectDict
    ProjectDict -->|"values"| ProjectConf
    
    Storage -->|"manages"| FuncRules
    Storage -->|"manages"| Recipe
```

**Sources:** [src/d810/core/config.py:21-25](), [src/d810/core/project.py:73-74](), [src/d810/core/rule_scope.py:99-115](), [src/d810/core/persistence.py:114-144]()

---

## Configuration Classes

### D810Configuration

The `D810Configuration` class represents global plugin settings. It provides properties for key directories and options that persist across different IDA sessions via a global JSON file.

**Key Properties:**
- `log_dir`: Directory for log files. [src/d810/core/config.py:26-26]()
- `config_dir`: User configuration directory (typically `~/.d810`). [src/d810/core/config.py:26-26]()
- Options: `dump_intermediate_microcode`, `generate_z3_code`, `erase_logs_on_reload`.

### ProjectConfiguration

Each `ProjectConfiguration` represents a project profile stored as a JSON file. It defines the "base" activation state of rules.

**Structure:**

| Field | Type | Description |
|-------|------|-------------|
| `description` | `str` | Human-readable description. [src/d810/conf/flatfold.json:2-2]() |
| `ins_rules` | `list` | Instruction-level rule configurations. [src/d810/conf/flatfold.json:3-3]() |
| `blk_rules` | `list` | Block-level rule configurations. [src/d810/conf/bogus_loops.json:4-4]() |

Each rule entry contains:
- `name`: Rule class name (e.g., `RotateHelperInlineRule`). [src/d810/conf/flatfold.json:5-5]()
- `is_activated`: Boolean flag to enable/disable rule. [src/d810/conf/flatfold.json:6-6]()
- `config`: Dictionary of rule-specific options. [src/d810/conf/flatfold.json:7-9]()

### RuleScopeService and Overrides

The `RuleScopeService` manages the complex logic of determining if a rule should run on a specific function. It combines the project-wide configuration with several layers of overrides.

1.  **Project Base**: The `is_activated` flag in the JSON project file.
2.  **Function Rule Overlay**: Per-function rule activation stored in the IDB (via `FunctionRuleConfig`). [src/d810/core/persistence.py:84-99]()
3.  **Rule Recipes**: Global selectors that enable/disable rules based on function tags or addresses (via `ActiveRuleRecipeConfig`). [src/d810/core/persistence.py:102-112]()

**Sources:** [src/d810/core/rule_scope.py:99-115](), [src/d810/core/persistence.py:141-141]()

---

## Project Configuration File Format

D810-ng includes several pre-defined configurations for common obfuscators like O-LLVM, Tigress, and Approov.

### Example: O-LLVM Unflattening
The `default_unflattening_ollvm.json` config activates MBA simplification rules alongside the control flow unflattening logic.
[src/d810/conf/default_unflattening_ollvm.json:1-325]()

### Example: Bogus Loop Removal
The `bogus_loops.json` configuration specifically activates the `BadWhileLoop` block rule and configures `JumpFixer` with a set of Z3-backed comparison rules.
[src/d810/conf/bogus_loops.json:23-65]()

### Conditional Rule Configuration
Rules can have platform-specific configurations within the JSON. For example, `FoldReadonlyDataRule` allows different settings for `macho` binaries.
[src/d810/conf/flatfold.json:12-22]()

---

## Rule Activation and Selection Flow

When the decompiler requests an optimization, the `RuleScopeService` determines the active rule set for the current function `ea` and maturity level.

```mermaid
graph TD
    Start["Request Rules for (Func EA, Maturity)"]
    CheckCache["Check RuleScopeCaches.active_by_scope"]
    
    subgraph "Compilation (if cache miss)"
        Base["Load Base Rules from Project JSON"]
        Overlay["Fetch FunctionRuleOverlay from IDB"]
        Recipe["Apply ActiveRuleRecipe (if any)"]
        
        Combine["Merge Selectors:<br/>1. Project Base<br/>2. Recipe Overrides<br/>3. Function Overlays"]
    end
    
    FilterMaturity["Filter rules matching current Maturity"]
    Return["Return ActiveRuleBundle"]
    
    Start --> CheckCache
    CheckCache -->|"Miss"| Base
    Base --> Overlay
    Overlay --> Recipe
    Recipe --> Combine
    Combine --> FilterMaturity
    FilterMaturity --> Return
```

**Key Entities:**
- `RuleSelectorCompiled`: Internal representation of a rule's activation criteria (maturities, tags, EA ranges). [src/d810/core/rule_scope.py:43-51]()
- `ActiveRuleBundle`: A cached set of rule instances ready for execution for a specific scope. [src/d810/core/rule_scope.py:64-69]()
- `RuleScopeInvalidation`: Event-driven system to clear caches when project settings or function tags change. [src/d810/core/rule_scope.py:26-32]()

**Sources:** [src/d810/core/rule_scope.py:136-172](), [src/d810/core/rule_scope.py:183-210]()

---

## Persistence Layer

D810-ng uses a persistent storage layer to save optimization results and configuration overrides.

### Storage Backends
1.  **SQLite**: `SQLiteOptimizationStorage` stores data in an external database file. [src/d810/core/persistence.py:19-39]()
2.  **Netnode**: `NetnodeOptimizationStorage` uses IDA's internal `netnode` system to store data directly inside the IDB. [src/d810/core/persistence.py:185-201]()

### Persistent Data Types
- **FunctionFingerprint**: Used to validate if a cached optimization result is still valid for the current function bytes. [src/d810/core/persistence.py:57-68]()
- **FunctionRuleConfig**: Stores which rules the user manually enabled or disabled for a specific function via the GUI. [src/d810/core/persistence.py:84-99]()
- **ActiveRuleRecipeConfig**: Stores "recipes" which are named sets of rule overrides that can be applied globally. [src/d810/core/persistence.py:102-112]()

**Sources:** [src/d810/core/persistence.py:114-144](), [src/d810/core/__init__.py:76-85]()

---

## Configuration Discovery and Precedence

The system scans for `.json` files in the following order:
1.  **Internal Templates**: Located in the plugin's `conf/` directory. [src/d810/conf/default_instruction_only.json:1-1]()
2.  **User Configurations**: Located in `~/.d810/` (or the directory defined in `DEFAULT_IDA_USER_DIR`). [src/d810/core/config.py:26-26]()

### Precedence Logic
- **Global Settings**: The `d810.json` file in the user directory overrides default plugin settings.
- **Rule Configuration**: Per-rule `config` dictionaries in the project JSON are passed to the rule's `configure()` method. [src/d810/conf/bogus_loops.json:8-10]()
- **Runtime Overrides**: Manual overrides via the IDA GUI take highest precedence and are managed by the `RuleScopeService`. [src/d810/core/rule_scope.py:173-181]()

**Sources:** [src/d810/core/project.py:73-74](), [src/d810/core/rule_scope.py:78-93]()

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.isort.cfg](.isort.cfg)
- [rules/use-qt-dialog-exec-underscore.yml](rules/use-qt-dialog-exec-underscore.yml)
- [src/d810/qt_shim.py](src/d810/qt_shim.py)
- [src/d810/ui/actions/__init__.py](src/d810/ui/actions/__init__.py)
- [src/d810/ui/actions/export_disasm.py](src/d810/ui/actions/export_disasm.py)
- [src/d810/ui/actions/export_microcode.py](src/d810/ui/actions/export_microcode.py)
- [src/d810/ui/actions/function_rules.py](src/d810/ui/actions/function_rules.py)
- [src/d810/ui/actions/reload_d810ng.py](src/d810/ui/actions/reload_d810ng.py)
- [src/d810/ui/actions/start_d810ng.py](src/d810/ui/actions/start_d810ng.py)
- [src/d810/ui/actions/stop_d810ng.py](src/d810/ui/actions/stop_d810ng.py)
- [src/d810/ui/actions_logic.py](src/d810/ui/actions_logic.py)
- [src/d810/ui/context_menu.py](src/d810/ui/context_menu.py)
- [src/d810/ui/ida_ui.py](src/d810/ui/ida_ui.py)
- [src/d810/ui/stats_dialog.py](src/d810/ui/stats_dialog.py)
- [src/d810/ui/testbed.py](src/d810/ui/testbed.py)
- [tools/bisect_rule.py](tools/bisect_rule.py)
- [tools/bisect_rule_v2.py](tools/bisect_rule_v2.py)

</details>



This document explains the basic usage of the D810-ng plugin for IDA Pro. It covers how to start and stop deobfuscation, switch between project configurations, manage function-specific overrides, and interpret the results of the plugin's actions. The focus is on the user-facing workflow and the runtime state transitions that occur when using D810-ng in a typical reverse engineering session.

---

## Purpose and Scope

This page is intended for users who have already installed D810-ng and want to:

- Start or stop the deobfuscation process in IDA Pro.
- Switch between different project configurations.
- Manage rule overrides and metadata for specific functions.
- Inspect optimization statistics and export microcode for analysis.

For information about installation and requirements, see [Installation and Requirements](#2.1). For details on configuring projects and rules, see [Configuration System](#2.2).

---

## Overview of the User Workflow

The typical workflow for using D810-ng is as follows:

1. **Launch the Plugin**: Open the main D810-ng window (e.g., via the `Ctrl-Shift-D` shortcut).
2. **Select Project**: Choose a project configuration from the dropdown menu.
3. **Start Deobfuscation**: Click the "Start" button. This installs the Hex-Rays hooks [src/d810/manager.py:73-121]().
4. **Decompile**: Press `F5` on a function. D810-ng intercepts the decompilation and applies active rules.
5. **Analyze & Refine**: Use context menu actions (Right-click in Pseudocode) to tweak rules for specific functions or export data.
6. **Monitor**: Open the Statistics panel to see which rules are firing.

### Diagram: "D810-ng User Workflow and Code Entities"

```mermaid
flowchart TD
    subgraph "IDA Pro GUI"
        GUI["D810GUI [src/d810/ui/ida_ui.py]"]
        StartBtn["'Start' Action [src/d810/ui/actions/start_d810ng.py]"]
        StopBtn["'Stop' Action [src/d810/ui/actions/stop_d810ng.py]"]
        ContextMenu["D810ContextMenu [src/d810/ui/context_menu.py]"]
    end

    subgraph "Plugin State Management"
        D810State["D810State (Singleton) [src/d810/manager.py]"]
        D810Manager["D810Manager (Orchestrator) [src/d810/manager.py]"]
        ProjectManager["ProjectManager [src/d810/project_manager.py]"]
    end

    subgraph "Analysis Tools"
        Stats["DeobfuscationStatsPanel [src/d810/ui/stats_dialog.py]"]
        FuncRules["FunctionRulesDialog [src/d810/ui/actions/function_rules.py]"]
    end

    GUI -->|Triggers| StartBtn
    StartBtn -->|Calls| D810State
    D810State -->|Loads Config| ProjectManager
    D810State -->|Starts| D810Manager
    
    ContextMenu -->|Opens| FuncRules
    ContextMenu -->|Opens| Stats
    FuncRules -->|Updates| D810State
```
Sources: [src/d810/ui/ida_ui.py:22-115](), [src/d810/manager.py:143-313](), [src/d810/ui/context_menu.py:130-200](), [src/d810/ui/actions/function_rules.py:106-167]()

---

## Starting and Stopping Deobfuscation

### Starting Deobfuscation
When `D810State.start_d810()` is invoked, the plugin transitions from an idle state to an active state.

- **Configuration Loading**: The `ProjectManager` fetches the selected JSON configuration [src/d810/manager.py:199-237]().
- **Optimizer Setup**: The `D810Manager` initializes the `InstructionOptimizerManager` and `BlockOptimizerManager` with the rules defined in the project [src/d810/manager.py:240-251]().
- **Hook Installation**: D810-ng registers a `Hexrays_Hooks` subclass to listen for `optinsn` and `optblock` events [src/d810/manager.py:73-121]().

### Stopping Deobfuscation
Stopping via `D810State.stop_d810()` performs a clean teardown:
- **Hook Removal**: The `unhook()` method is called on the Hex-Rays and UI hooks [src/d810/manager.py:130-141]().
- **State Reset**: The `D810Manager` clears internal rule caches.

### Diagram: "Start/Stop Sequence"

```mermaid
sequenceDiagram
    participant User as User
    participant Handler as StartD810NG (Action)
    participant State as D810State
    participant Manager as D810Manager
    participant HR as Hex-Rays (IDA)

    User->>Handler: Trigger Start
    Handler->>State: start_d810()
    State->>State: load_project()
    State->>Manager: start()
    Manager->>HR: Install optinsn/optblock hooks
    Note over HR: Decompilation now filtered by D810-ng
    
    User->>State: stop_d810()
    State->>Manager: stop()
    Manager->>HR: unhook()
```
Sources: [src/d810/manager.py:238-259](), [src/d810/ui/actions/start_d810ng.py:1-20](), [src/d810/ui/actions/stop_d810ng.py:1-20]()

---

## Contextual Actions and Result Interpretation

D810-ng provides several specialized tools accessible via the right-click context menu in the Pseudocode or Disassembly views. These are managed by `D810ContextMenu` [src/d810/ui/context_menu.py:130-144]().

### Function Rules and Overrides
If a specific optimization causes issues in a single function, or if you want to document a function, use the **Function Rules...** dialog [src/d810/ui/actions/function_rules.py:106-167]().
- **Enable/Disable Rules**: Toggle specific rules for the current function only.
- **Tags & Notes**: Add metadata that persists in the IDA database via the `FunctionRuleConfig` persistence layer [src/d810/ui/actions/function_rules.py:10-14]().

### Statistics and Debugging
The **Deobfuscation Statistics** panel [src/d810/ui/stats_dialog.py:175-183]() allows you to:
- View a count of how many times each rule fired.
- Filter rules by name using a regex-capable filter bar [src/d810/ui/stats_dialog.py:73-128]().
- Export the statistics to CSV for external analysis.

### Microcode Export
For developers or advanced users, the **Export Microcode...** action [src/d810/ui/actions/export_microcode.py:149-158]() can dump the Hex-Rays microcode to a JSON file.
- **Maturity Levels**: Choose which stage of decompilation to export (e.g., `LOCOPT`, `GLBOPT`, `LVARS`) [src/d810/ui/actions/export_microcode.py:41-50]().
- **Pre/Post Snapshot**: Capture microcode before or after D810-ng optimizations are applied [src/d810/ui/actions/export_microcode.py:90-97]().

---

## Summary of Basic Actions

| Action | Code Handler | Scope | Purpose |
| :--- | :--- | :--- | :--- |
| **Start/Stop** | `StartD810NG` / `StopD810NG` | Global | Enable/Disable deobfuscation engine |
| **Switch Project** | `D810State.load_project` | Global | Change the set of active optimization rules |
| **Function Rules** | `FunctionRules` | Function | Override rules for a specific EA; add notes |
| **Show Stats** | `DeobfuscationStatsPanel` | Session | Monitor rule performance and firing counts |
| **Export Microcode**| `ExportMicrocode` | Function | Save microcode to JSON for debugging |
| **Export Disasm** | `ExportDisassembly` | Function | Save disassembly in ASM/LST/MAP/IDC formats |

Sources: [src/d810/ui/actions/function_rules.py:192-200](), [src/d810/ui/actions/export_microcode.py:149-158](), [src/d810/ui/actions/export_disasm.py:131-140](), [src/d810/ui/stats_dialog.py:175-183]()

---

**End of Basic Usage documentation.**

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/d810/core/project.py](src/d810/core/project.py)
- [src/d810/expr/utils.py](src/d810/expr/utils.py)
- [src/d810/hexrays/hexrays_formatters.py](src/d810/hexrays/hexrays_formatters.py)
- [src/d810/hexrays/hexrays_helpers.py](src/d810/hexrays/hexrays_helpers.py)
- [src/d810/hexrays/hexrays_hooks.py](src/d810/hexrays/hexrays_hooks.py)
- [src/d810/manager.py](src/d810/manager.py)
- [tests/unit/test_cache.py](tests/unit/test_cache.py)
- [tests/unit/test_loggers.py](tests/unit/test_loggers.py)
- [tests/unit/test_project_context.py](tests/unit/test_project_context.py)

</details>



This page documents the foundational architectural design of D810-ng, including the plugin structure, state management, configuration system, and extensibility infrastructure. It covers how major components are organized and interact at the framework level.

For details on specific subsystems:
- Plugin initialization and lifecycle management: see [Plugin Lifecycle and State Management](#3.1)
- Integration with Hex-Rays decompilation pipeline: see [Hex-Rays Integration](#3.2)
- AST representation and conversion: see [AST System](#3.3)
- Logging and diagnostics: see [Logging Framework](#3.4)

## Architectural Layers

D810-ng follows a layered architecture where each layer has distinct responsibilities and interacts through well-defined interfaces.

```mermaid
graph TB
    subgraph Layer1["Plugin Interface Layer"]
        D810Plugin["D810Plugin<br/>(D810.py)"]
        ReloadablePlugin["ReloadablePlugin<br/>base class"]
    end
    
    subgraph Layer2["State Management Layer"]
        D810State["D810State<br/>(manager.py:228-360)<br/>Singleton"]
        D810Manager["D810Manager<br/>(manager.py:114-225)<br/>Orchestrator"]
    end
    
    subgraph Layer3["Configuration Layer"]
        D810Configuration["D810Configuration<br/>(core/config.py)"]
        ProjectManager["ProjectManager<br/>(core/project.py:19-146)"]
        ProjectConfiguration["ProjectConfiguration<br/>(core/config.py)"]
    end
    
    subgraph Layer4["Extensibility Layer"]
        Registry["Registry Metaclass<br/>(core/registry.py)"]
        Registrant["Registrant Base<br/>(core/registry.py)"]
        EventEmitter["EventEmitter<br/>(core/registry.py)"]
    end
    
    subgraph Layer5["Optimization Layer"]
        InstructionOptimizerManager["InstructionOptimizerManager<br/>(hexrays/hexrays_hooks.py:136)"]
        BlockOptimizerManager["BlockOptimizerManager<br/>(hexrays/hexrays_hooks.py:532)"]
        HexraysDecompilationHook["HexraysDecompilationHook<br/>(hexrays/hexrays_hooks.py:1008)"]
    end
    
    D810Plugin -->|"inherits from"| ReloadablePlugin
    D810Plugin -->|"instantiates"| D810State
    
    D810State -->|"owns"| D810Manager
    D810State -->|"owns"| D810Configuration
    D810State -->|"owns"| ProjectManager
    
    ProjectManager -->|"manages"| ProjectConfiguration
    
    D810Manager -->|"instantiates"| InstructionOptimizerManager
    D810Manager -->|"instantiates"| BlockOptimizerManager
    D810Manager -->|"instantiates"| HexraysDecompilationHook
    D810Manager -->|"uses"| EventEmitter
    
    InstructionOptimizerManager -.->|"queries"| Registry
    BlockOptimizerManager -.->|"queries"| Registry
```

**Sources:**
- [src/d810/manager.py:114-360]()
- [src/d810/core/project.py:19-146]()
- [src/d810/hexrays/hexrays_hooks.py:136-1008]()

## State Management Architecture

The `D810State` class implements a singleton pattern via `SingletonMeta` to maintain global plugin state across the entire IDA session. It coordinates configuration loading, project management, rule discovery, and optimizer lifecycle.

```mermaid
graph TB
    subgraph Singleton["D810State Singleton"]
        D810State["D810State<br/>(manager.py:228-360)"]
        reset["reset()<br/>line 253"]
        load["load(gui=True)<br/>line 315"]
        load_project["load_project(index)<br/>line 279"]
        start_d810["start_d810()<br/>line 301"]
        stop_d810["stop_d810()<br/>line 311"]
    end
    
    subgraph StateFields["State Fields"]
        d810_config["d810_config:<br/>D810Configuration"]
        project_manager["project_manager:<br/>ProjectManager"]
        current_project["current_project:<br/>ProjectConfiguration"]
        manager["manager:<br/>D810Manager"]
        known_ins_rules["known_ins_rules:<br/>list"]
        known_blk_rules["known_blk_rules:<br/>list"]
    end
    
    D810State -->|"owns"| StateFields
```

**Sources:**
- [src/d810/manager.py:228-360]()
- [src/d810/core/singleton.py:1-20]()

## Orchestration Layer: D810Manager

The `D810Manager` orchestrates the optimization engines and coordinates decompilation event handling. It manages the lifecycle of the instruction, block, and ctree optimizers.

```mermaid
graph TB
    subgraph Manager["D810Manager Structure"]
        D810Manager["D810Manager<br/>(manager.py:114-225)"]
        
        subgraph InitFields["Internal Optimizers"]
            instruction_optimizer["instruction_optimizer:<br/>InstructionOptimizerManager"]
            block_optimizer["block_optimizer:<br/>BlockOptimizerManager"]
            ctree_optimizer["ctree_optimizer:<br/>CtreeOptimizerManager"]
            hx_decompiler_hook["hx_decompiler_hook:<br/>HexraysDecompilationHook"]
        end
    end
    
    subgraph Methods["Lifecycle Methods"]
        start["start()<br/>line 176"]
        stop["stop()<br/>line 220"]
        _install_hooks["_install_hooks()<br/>line 198"]
    end
    
    D810Manager -->|"instantiates"| InitFields
    D810Manager --> Methods
```

**Sources:**
- [src/d810/manager.py:114-225]()
- [src/d810/hexrays/hexrays_hooks.py:136-1008]()

## Configuration Architecture

D810-ng uses a tiered configuration system managed by `ProjectManager` and `D810Configuration`. Project files are discovered in both the user's configuration directory and the plugin's built-in template directory.

```mermaid
graph TB
    subgraph ConfigSystem["Configuration System"]
        PM["ProjectManager<br/>(core/project.py:19)"]
        PC["ProjectConfiguration<br/>(core/config.py)"]
        DC["D810Configuration<br/>(core/config.py)"]
    end
    
    subgraph Discovery["Project Discovery"]
        UserDir["{IDA_USER}/cfg/d810"]
        TemplateDir["plugin/conf"]
    end
    
    PM -->|"uses"| DC
    DC -->|"scans"| UserDir
    DC -->|"scans"| TemplateDir
    PM -->|"manages"| PC
```

**Sources:**
- [src/d810/core/project.py:19-80]()
- [src/d810/core/config.py:1-100]()

## Caching and Performance

To maintain performance during heavy decompilation cycles, D810 utilizes several caching mechanisms:
- **AST Caching**: `MOP_TO_AST_CACHE` stores the conversion results from micro-operands to AST nodes [src/d810/manager.py:19-19]().
- **Constant Caching**: `MOP_CONSTANT_CACHE` tracks constant values [src/d810/manager.py:19-19]().
- **Instruction Hashing**: Structural hashing of `minsn_t` instructions via `hash_minsn` (with Cython speedups if available) [src/d810/hexrays/hexrays_hooks.py:57-64]().
- **Cache Implementation**: A custom `CacheImpl` provides LRU/LFU eviction policies and weak reference support [src/d810/core/cache.py:1-200]().

**Sources:**
- [src/d810/manager.py:19-19]()
- [src/d810/hexrays/hexrays_hooks.py:48-64]()
- [src/d810/core/cache.py:7-100]()

## Summary

The D810-ng core architecture follows these key principles:
1. **Singleton State**: `D810State` centralizes global plugin configuration and rule status.
2. **Orchestrated Optimization**: `D810Manager` manages specialized managers for instruction and block-level rules.
3. **Event-Driven**: Hooks into the Hex-Rays pipeline trigger specific optimization phases based on microcode maturity.
4. **Extensible Registry**: Rules are automatically discovered and registered via the `Registrant` pattern.
5. **High Performance**: Heavy use of structural hashing and multi-level caching (AST, constants, and instruction representation).

---

# Page: Plugin Lifecycle and State Management

# Plugin Lifecycle and State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/d810/core/__init__.py](src/d810/core/__init__.py)
- [src/d810/core/config.py](src/d810/core/config.py)
- [src/d810/core/ctree_snapshot.py](src/d810/core/ctree_snapshot.py)
- [src/d810/core/cymode.py](src/d810/core/cymode.py)
- [src/d810/core/logging.py](src/d810/core/logging.py)
- [src/d810/core/merkle.py](src/d810/core/merkle.py)
- [src/d810/core/patching.py](src/d810/core/patching.py)
- [src/d810/core/persistence.py](src/d810/core/persistence.py)
- [src/d810/core/project.py](src/d810/core/project.py)
- [src/d810/core/rule_scope.py](src/d810/core/rule_scope.py)
- [src/d810/core/tracker_components.py](src/d810/core/tracker_components.py)
- [src/d810/hexrays/block_helpers.py](src/d810/hexrays/block_helpers.py)
- [src/d810/hexrays/hexrays_formatters.py](src/d810/hexrays/hexrays_formatters.py)
- [src/d810/hexrays/hexrays_hooks.py](src/d810/hexrays/hexrays_hooks.py)
- [src/d810/manager.py](src/d810/manager.py)
- [src/d810/optimizers/caching.py](src/d810/optimizers/caching.py)
- [tests/system/runtime/test_netnode_wrapper.py](tests/system/runtime/test_netnode_wrapper.py)
- [tests/unit/test_project_context.py](tests/unit/test_project_context.py)
- [tests/unit/test_singleton.py](tests/unit/test_singleton.py)

</details>



## Purpose and Scope

This document explains the lifecycle management and runtime state of the D810-ng plugin, covering initialization, configuration loading, project management, and shutdown sequences. It details the architecture of the `D810State` singleton and `D810Manager` orchestrator that control plugin behavior throughout its lifetime.

For information about the Hex-Rays integration hooks that `D810Manager` installs, see [Hex-Rays Integration](#3.2). For details about the registry system that discovers optimization rules, see [Registry and Auto-Registration](#6.1).

---

## Plugin Entry Point and Initialization Sequence

The D810 plugin enters through IDA's standard plugin interface. The `D810Plugin` class inherits from `ReloadablePlugin`, which provides hot-reload capabilities and deferred initialization.

**Plugin Initialization Sequence:**

```mermaid
sequenceDiagram
    participant IDA as "IDA Pro"
    participant Plugin as "D810Plugin"
    participant UIHooks as "_UIHooks"
    participant State as "D810State"
    participant Config as "D810Configuration"
    participant PM as "ProjectManager"
    
    IDA->>Plugin: PLUGIN_ENTRY()
    Plugin->>Plugin: __init__()
    Plugin->>Plugin: init()
    Plugin->>Plugin: init_hexrays()
    Plugin->>UIHooks: hook()
    Note over UIHooks: Wait for IDA ready_to_run
    IDA->>UIHooks: ready_to_run()
    UIHooks->>Plugin: late_init()
    Plugin->>Plugin: add_plugin_to_console()
    Plugin->>Plugin: register_reload_action()
    Plugin->>State: D810State()
    State->>State: reset()
    State->>Config: D810Configuration()
    State->>PM: ProjectManager(config)
    PM->>Config: discover_projects()
    State->>State: load()
    State->>State: load_project(index)
```

**Sources:** [src/D810.py:753-835](), [src/d810/manager.py:143-325](), [src/D810.py:631-671]()

The initialization proceeds in two phases:

| Phase | Method | Responsibility |
|-------|--------|----------------|
| **Early Init** | `D810Plugin.init()` | Verify Hex-Rays availability and IDA version |
| **Late Init** | `D810Plugin.late_init()` | Register actions, import plugin class, load state |

The `ReloadablePlugin` base class uses IDA's `UI_Hooks.ready_to_run` to defer initialization until the IDA environment is fully ready. This prevents race conditions with other plugins and ensures the Hex-Rays API is available.

**Sources:** [src/D810.py:651-671](), [src/D810.py:753-796]()

---

## D810State Singleton Architecture

The `D810State` class is a singleton that serves as the primary state container for the plugin. It manages configuration, project selection, rule instantiation, and the lifecycle of the `D810Manager` orchestrator.

**D810State Component Structure:**

```mermaid
graph TB
    subgraph "D810State Singleton"
        State[D810State]
        
        subgraph "Configuration Layer"
            D810Conf[D810Configuration]
            ProjMgr[ProjectManager]
            CurrProj[current_project]
        end
        
        subgraph "Rule Management"
            KnownIns[known_ins_rules<br/>List of all registered<br/>instruction rules]
            KnownBlk[known_blk_rules<br/>List of all registered<br/>block rules]
            CurrIns[current_ins_rules<br/>Active instruction rules]
            CurrBlk[current_blk_rules<br/>Active block rules]
        end
        
        subgraph "Runtime Components"
            Manager[D810Manager]
            GUI[D810GUI]
            LogDir[log_dir<br/>Path for logs]
        end
    end
    
    State --> D810Conf
    State --> ProjMgr
    State --> CurrProj
    State --> KnownIns
    State --> KnownBlk
    State --> CurrIns
    State --> CurrBlk
    State --> Manager
    State --> GUI
    State --> LogDir
    
    ProjMgr --> D810Conf
    CurrProj -.loaded from.-> ProjMgr
    CurrIns -.filtered from.-> KnownIns
    CurrBlk -.filtered from.-> KnownBlk
```

**Sources:** [src/d810/manager.py:143-187](), [src/d810/manager.py:260-305](), [src/d810/core/project.py:18-147]()

### State Initialization and Reset

The `D810State.__init__()` method calls `reset()` to establish the initial state. This method:

1. Creates a new `D810Configuration` instance
2. Initializes `ProjectManager` with the configuration
3. Sets default indices and empty rule lists
4. Configures logging based on configuration settings
5. Creates a `D810Manager` instance

The `reset()` method is idempotent and can be called multiple times to clear state.

**Sources:** [src/d810/manager.py:160-186]()

### Singleton Pattern Implementation

`D810State` uses the `SingletonMeta` metaclass to ensure only one instance exists per IDA session. This is critical because configuration must be shared across all parts of the plugin and multiple instances would create conflicting Hex-Rays hooks.

**Sources:** [src/d810/manager.py:143](), [src/d810/core/singleton.py:4-15](), [tests/unit/test_singleton.py:21-30]()

---

## D810Manager Orchestration

The `D810Manager` class orchestrates the optimization engines and manages their lifecycle. It coordinates between instruction-level, block-level, and ctree-level optimizers.

**D810Manager Architecture:**

```mermaid
graph TB
    subgraph "D810Manager Entity"
        Manager["D810Manager"]
        
        subgraph "Optimizer Engines"
            InsOpt["InstructionOptimizerManager"]
            BlkOpt["BlockOptimizerManager"]
            CtreeOpt["CtreeOptimizerManager"]
        end
        
        subgraph "Hook System"
            HxHook["HexraysDecompilationHook"]
            EventBus["EventEmitter"]
            Scope["RuleScopeService"]
        end
        
        subgraph "Storage and Stats"
            Storage["SupportsOptimizationStorage"]
            Stats["OptimizationStatistics"]
        end
    end
    
    Manager --> InsOpt
    Manager --> BlkOpt
    Manager --> CtreeOpt
    Manager --> HxHook
    Manager --> EventBus
    Manager --> Scope
    Manager --> Storage
    Manager --> Stats
    
    HxHook -.emits to.-> EventBus
    EventBus -.invalidates.-> Scope
```

**Sources:** [src/d810/manager.py:114-141](), [src/d810/hexrays/hexrays_hooks.py:136-164](), [src/d810/core/rule_scope.py:99-129]()

### Manager Lifecycle: Start and Stop

The `D810Manager.start()` method performs these operations:

1. **Stop existing instance** - Calls `stop()` if already started.
2. **Instantiate optimizers** - Creates `InstructionOptimizerManager`, `BlockOptimizerManager`, and `CtreeOptimizerManager`.
3. **Configure and Add rules** - Registers instruction, block, and ctree rules with their respective managers.
4. **Create and Install hooks** - Instantiates `HexraysDecompilationHook` with the manager's `event_emitter` and installs the hooks.

The `D810Manager.stop()` method reverses these operations by calling `remove()` on optimizer managers and `unhook()` on the Hex-Rays hook.

**Sources:** [src/d810/manager.py:143-325](), [src/d810/hexrays/hexrays_hooks.py:136-164]()

### Event-Driven Hook Installation

The `_install_hooks()` method establishes event listeners for decompilation lifecycle events. This decouples lifecycle management from optimization logic, allowing caches and statistics to be managed independently.

| Event | Subscribers | Purpose |
|-------|-------------|---------|
| `DecompilationEvent.STARTED` | `start_profiling`<br/>`reset_rule_usage_statistic`<br/>`MOP_CONSTANT_CACHE.clear`<br/>`MOP_TO_AST_CACHE.clear` | Initialize profiling and clear caches before each decompilation |
| `DecompilationEvent.FINISHED` | `stop_profiling`<br/>`show_rule_usage_statistic`<br/>Cache stats loggers | Report statistics and profiling results after decompilation |

**Sources:** [src/d810/manager.py:96-120](), [src/d810/core/__init__.py:170-191]()

---

## Project Lifecycle and Rule Activation

Projects define which optimization rules are active and their configurations. The `D810State` manages project selection and rule instantiation via the `ProjectManager`.

**Project Management Flow:**

```mermaid
graph TD
    PM["ProjectManager"]
    PC["ProjectConfiguration"]
    CTX["ProjectContext"]
    
    PM -- "discover_projects()" --> PC
    PM -- "get(identifier)" --> PC
    State -- "for_project(name)" --> CTX
    CTX -- "remove_rule(rule)" --> State
    CTX -- "restore()" --> State
```

**Sources:** [src/d810/core/project.py:19-147](), [src/d810/core/project.py:149-200](), [tests/unit/test_project_context.py:10-155]()

### Rule Discovery and Registration

During `D810State.load()`, the state discovers all available rules from the registry. These lists contain instances of all concrete rule classes discovered through the `Registrant` metaclass system.

**Sources:** [src/d810/manager.py:281-291](), [src/d810/core/registry.py:53-68]()

### Rule Scoping and Invalidation

The `RuleScopeService` provides high-performance rule lookup and filtering. It maintains `ActiveRuleBundle` caches per function and pipeline. When project rules or function tags change, it emits `RuleScopeInvalidation` events to clear affected caches.

**Sources:** [src/d810/core/rule_scope.py:99-172](), [src/d810/manager.py:149-165]()

---

## Persistent State and Caching

D810 uses a persistent storage layer to save optimization results and per-function configurations.

### Optimization Storage

The storage layer supports both SQLite and IDA netnode backends. It stores:
- **Function Fingerprints**: For cache validation [src/d810/core/persistence.py:56-69]().
- **Cached Results**: Optimization transformations per function and maturity [src/d810/core/persistence.py:71-81]().
- **Rule Recipes**: Persisted rule activation sets [src/d810/core/persistence.py:101-112]().

**Sources:** [src/d810/core/persistence.py:1-112](), [src/d810/optimizers/caching.py:57-102]()

### Cache Management

The `OptimizationCache` class wraps the storage backend and adds IDA-specific fingerprinting logic. It computes a fingerprint based on the microcode structure (`mba_t`) to validate if a cached result is still applicable.

**Sources:** [src/d810/optimizers/caching.py:114-171](), [src/d810/core/__init__.py:170-191]()

---

## Summary of Key Entities

| Code Entity | File | Role |
| :--- | :--- | :--- |
| `D810State` | `src/d810/manager.py` | Singleton orchestrator of plugin state and configuration. |
| `D810Manager` | `src/d810/manager.py` | Coordinates the lifecycle of optimization managers and hooks. |
| `ProjectManager` | `src/d810/core/project.py` | Manages discovery and lookup of `ProjectConfiguration` files. |
| `RuleScopeService` | `src/d810/core/rule_scope.py` | Efficiently serves active rules per function and pipeline. |
| `OptimizationCache` | `src/d810/optimizers/caching.py` | IDA-aware wrapper for persistent optimization results. |
| `Netnode` | `src/d810/core/persistence.py` | IDA9+ netnode key/value wrapper for IDB-local storage. |

**Sources:** [src/d810/manager.py:35-325](), [src/d810/core/project.py:19-80](), [src/d810/core/rule_scope.py:99-106](), [src/d810/optimizers/caching.py:57-75](), [src/d810/core/persistence.py:185-201]()

---

# Page: Hex-Rays Integration

# Hex-Rays Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/d810/core/project.py](src/d810/core/project.py)
- [src/d810/expr/utils.py](src/d810/expr/utils.py)
- [src/d810/hexrays/__init__.py](src/d810/hexrays/__init__.py)
- [src/d810/hexrays/hexrays_formatters.py](src/d810/hexrays/hexrays_formatters.py)
- [src/d810/hexrays/hexrays_helpers.py](src/d810/hexrays/hexrays_helpers.py)
- [src/d810/hexrays/hexrays_hooks.py](src/d810/hexrays/hexrays_hooks.py)
- [src/d810/manager.py](src/d810/manager.py)
- [tests/system/runtime/hexrays/__init__.py](tests/system/runtime/hexrays/__init__.py)
- [tests/system/runtime/hexrays/test_mop_snapshot.py](tests/system/runtime/hexrays/test_mop_snapshot.py)
- [tests/unit/test_cache.py](tests/unit/test_cache.py)
- [tests/unit/test_loggers.py](tests/unit/test_loggers.py)
- [tests/unit/test_project_context.py](tests/unit/test_project_context.py)

</details>



## Purpose and Scope

This page documents how D810 integrates with the Hex-Rays decompiler at the microcode level. It covers the hook registration mechanism, maturity-based optimization scheduling, and the two main optimization managers that intercept microcode generation. For details about the optimization rules themselves, see [Instruction-Level Optimization](#4.1) and [Block-Level Optimization](#4.2). For information about the AST representation used during optimization, see [AST System](#3.3).

---

## Integration Architecture

D810 integrates with Hex-Rays by registering callback objects that inherit from Hex-Rays base classes. The `D810Manager` orchestrates these hooks [src/d810/manager.py:134-137]().

- **`InstructionOptimizerManager`**: Inherits from `ida_hexrays.optinsn_t` to intercept individual microcode instruction generation [src/d810/hexrays/hexrays_hooks.py:136]().
- **`BlockOptimizerManager`**: Inherits from `ida_hexrays.optblock_t` to intercept basic block processing [src/d810/hexrays/hexrays_hooks.py:1260]().
- **`HexraysDecompilationHook`**: Inherits from `ida_hexrays.Hexrays_Hooks` to receive decompilation lifecycle events [src/d810/hexrays/hexrays_hooks.py:1342]().

### Code Entity Relationship

The following diagram maps the logical integration components to their corresponding classes in the codebase.

```mermaid
graph TB
    subgraph "Hex-Rays Decompiler Core"
        HEXRAYS["Hex-Rays Decompiler"]
        MCODE_GEN["Microcode Generator"]
        OPT_ENGINE["Optimization Engine"]
    end
    
    subgraph "D810 Hook Objects"
        DECOMP_HOOK["HexraysDecompilationHook<br/>(Hexrays_Hooks)"]
        INS_MGR["InstructionOptimizerManager<br/>(optinsn_t)"]
        BLK_MGR["BlockOptimizerManager<br/>(optblock_t)"]
        INS_VISITOR["InstructionVisitorManager<br/>(minsn_visitor_t)"]
    end
    
    subgraph "Optimization Rules"
        INS_OPTS["Instruction Optimizers<br/>Pattern/Chain/Z3/Early/Peephole"]
        BLK_RULES["Block Optimization Rules<br/>FlowOptimizationRule"]
    end
    
    HEXRAYS -->|"prolog() callback"| DECOMP_HOOK
    HEXRAYS -->|"structural() callback"| DECOMP_HOOK
    HEXRAYS -->|"glbopt() callback"| DECOMP_HOOK
    
    OPT_ENGINE -->|"func(blk, ins)"| INS_MGR
    OPT_ENGINE -->|"func(blk)"| BLK_MGR
    
    INS_MGR -->|"optimize()"| INS_OPTS
    INS_MGR -->|"for_all_insns()"| INS_VISITOR
    INS_VISITOR -->|"visit_minsn()"| INS_OPTS
    
    BLK_MGR -->|"optimize()"| BLK_RULES
    
    INS_OPTS -->|"modified minsn_t"| INS_MGR
    BLK_RULES -->|"CFG patches"| BLK_MGR
```

**Diagram 1: Hook Registration Architecture**

Sources: [src/d810/hexrays/hexrays_hooks.py:136-137](), [src/d810/hexrays/hexrays_hooks.py:1250-1260](), [src/d810/hexrays/hexrays_hooks.py:1342](), [src/d810/hexrays/hexrays_hooks.py:1240-1248]()

---

## Maturity Levels and Optimization Scheduling

Hex-Rays processes microcode through multiple maturity levels. D810 selectively activates different optimizer types at specific maturity levels to maximize effectiveness.

### Maturity Level Progression

| Maturity Level | Value | D810 Optimizers Active |
|----------------|-------|----------------------|
| `MMAT_GENERATED` | 0 | Early [src/d810/hexrays/hexrays_hooks.py:106]() |
| `MMAT_PREOPTIMIZED` | 1 | Pattern, Chain, Z3, Early, Peephole [src/d810/hexrays/hexrays_hooks.py:93-113]() |
| `MMAT_LOCOPT` | 2 | Pattern, Chain, Z3, Peephole [src/d810/hexrays/hexrays_hooks.py:93-113]() |
| `MMAT_CALLS` | 3 | Pattern, Chain, Z3, Peephole [src/d810/hexrays/hexrays_hooks.py:93-113]() |
| `MMAT_GLBOPT1` | 4 | Pattern, Chain, Z3, Peephole [src/d810/hexrays/hexrays_hooks.py:93-113]() |
| `MMAT_GLBOPT2` | 5 | Peephole [src/d810/hexrays/hexrays_hooks.py:112]() |

Sources: [src/d810/hexrays/hexrays_hooks.py:93-115]()

```mermaid
sequenceDiagram
    participant HX as Hex-Rays
    participant IM as InstructionOptimizerManager
    participant BM as BlockOptimizerManager
    participant DH as HexraysDecompilationHook
    
    Note over HX: Function Decompilation Starts
    HX->>DH: prolog(mba, fc, ...)
    Note over DH: DecompilationEvent.STARTED event fired
    
    loop For each maturity level
        Note over HX,BM: MMAT_GENERATED
        HX->>IM: func(blk, ins)
        Note over IM: EarlyOptimizer runs
        
        Note over HX,BM: MMAT_PREOPTIMIZED
        HX->>IM: func(blk, ins)
        Note over IM: Pattern, Chain, Early run
        
        Note over HX,BM: MMAT_LOCOPT
        HX->>IM: func(blk, ins)
        Note over IM: Pattern, Chain, Z3, Peephole run
        HX->>BM: func(blk)
        Note over BM: FlowOptimizationRules run
    end
    
    HX->>DH: glbopt(mba)
    Note over DH: Maturity tracking reset
    
    HX->>DH: structural(ct)
    Note over DH: DecompilationEvent.FINISHED event fired
```

**Diagram 2: Maturity-Based Optimization Sequence**

Sources: [src/d810/hexrays/hexrays_hooks.py:1342-1389](), [src/d810/hexrays/hexrays_hooks.py:136-247](), [src/d810/hexrays/hexrays_hooks.py:1260-1339]()

---

## InstructionOptimizerManager

The `InstructionOptimizerManager` class serves as the main entry point for instruction-level optimizations [src/d810/hexrays/hexrays_hooks.py:136]().

### Optimization Flow

The `func()` method is the primary entry point called by Hex-Rays. It includes a cycle detection mechanism using structural hashes to prevent infinite rewrite loops [src/d810/hexrays/hexrays_hooks.py:154-157]().

```mermaid
flowchart TD
    START["InstructionOptimizerManager.func(blk, ins)"]
    LOG["log_info_on_input()<br/>Update current_maturity"]
    OPT["optimize(blk, ins)"]
    CHECK_OPT{"optimization<br/>performed?"}
    VISITOR["ins.for_all_insns(visitor)"]
    CHECK_VISITOR{"optimization<br/>performed?"}
    SOLO["ins.optimize_solo()"]
    VERIFY["safe_verify(blk.mba)"]
    CYCLE["Cycle Detection<br/>hash_minsn()"]
    RETURN["return True"]
    RETURN_FALSE["return False"]
    
    START --> LOG
    LOG --> CYCLE
    CYCLE --> OPT
    OPT --> CHECK_OPT
    CHECK_OPT -->|No| VISITOR
    CHECK_OPT -->|Yes| SOLO
    VISITOR --> CHECK_VISITOR
    CHECK_VISITOR -->|No| RETURN_FALSE
    CHECK_VISITOR -->|Yes| SOLO
    SOLO --> VERIFY
    VERIFY --> RETURN
```

**Diagram 3: Instruction Optimization Logic Flow**

Sources: [src/d810/hexrays/hexrays_hooks.py:249-307](), [src/d810/hexrays/hexrays_hooks.py:154-157]()

### Optimizer Execution

The manager iterates through registered `instruction_optimizers` in `optimize()` [src/d810/hexrays/hexrays_hooks.py:349-385](). If an optimizer returns a new instruction, D810 performs size validation via `check_ins_mop_size_are_ok()` before swapping [src/d810/hexrays/hexrays_hooks.py:356-361]().

```python
# From src/d810/hexrays/hexrays_hooks.py:354-368
new_ins = ins_optimizer.get_optimized_instruction(blk, ins)
if new_ins is not None:
    if not check_ins_mop_size_are_ok(new_ins):
        optimizer_logger.error("Size mismatch in optimized instruction")
    else:
        ins.swap(new_ins)
        return True
```

Sources: [src/d810/hexrays/hexrays_hooks.py:349-385](), [src/d810/hexrays/hexrays_helpers.py:23]()

---

## BlockOptimizerManager

The `BlockOptimizerManager` class applies control-flow-level optimizations to entire basic blocks [src/d810/hexrays/hexrays_hooks.py:1260]().

### Optimization Flow

The `func()` method implements block-level optimization and returns the number of patches applied [src/d810/hexrays/hexrays_hooks.py:1269-1272]().

```python
# From src/d810/hexrays/hexrays_hooks.py:1302-1317
def optimize(self, blk: ida_hexrays.mblock_t) -> int:
    for cfg_rule in self.cfg_rules:
        cfg_rule.current_maturity = self.current_maturity
        if self.check_if_rule_is_activated_for_address(cfg_rule, blk.mba.entry_ea):
            nb_patch = cfg_rule.optimize(blk)
            if nb_patch > 0:
                self.stats.add_block_rule_match(cfg_rule.name, nb_patch)
                return nb_patch
    return 0
```

Sources: [src/d810/hexrays/hexrays_hooks.py:1302-1317]()

---

## Decompilation Lifecycle Events

The `HexraysDecompilationHook` receives notifications about the decompilation process [src/d810/hexrays/hexrays_hooks.py:1342]().

| Event Hook | Trigger Point | Action |
|------------|---------------|--------|
| `prolog` | Start of decompilation | Emits `DecompilationEvent.STARTED` [src/d810/hexrays/hexrays_hooks.py:1346]() |
| `glbopt` | After global optimizations | Resets maturity tracking [src/d810/hexrays/hexrays_hooks.py:1361]() |
| `structural` | After ctree generation | Emits `DecompilationEvent.FINISHED` [src/d810/hexrays/hexrays_hooks.py:1372]() |

Sources: [src/d810/hexrays/hexrays_hooks.py:1342-1389]()

---

## Microcode Utilities

D810 provides several helpers to handle microcode complexity.

### Structural Hashing
To detect infinite optimization loops, D810 implements `hash_minsn()`. It uses a Cython fast path if available, falling back to a string-based hash [src/d810/hexrays/hexrays_hooks.py:57-64]().

### Size Validation
The `check_ins_mop_size_are_ok()` function ensures that replacements maintain semantic correctness [src/d810/hexrays/hexrays_helpers.py:23]().

### Formatting
`format_minsn_t()` provides a printable representation of instructions, with an LRU cache to minimize the overhead of the expensive `minsn_t._print()` call [src/d810/hexrays/hexrays_formatters.py:43-53]().

Sources: [src/d810/hexrays/hexrays_hooks.py:57-64](), [src/d810/hexrays/hexrays_formatters.py:30-53]()

---

# Page: AST System

# AST System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.importlinter](.importlinter)
- [src/d810/expr/ast.py](src/d810/expr/ast.py)
- [src/d810/expr/p_ast.py](src/d810/expr/p_ast.py)
- [src/d810/expr/z3_utils.py](src/d810/expr/z3_utils.py)
- [src/d810/hexrays/mop_snapshot.py](src/d810/hexrays/mop_snapshot.py)
- [src/d810/optimizers/microcode/instructions/pattern_matching/handler.py](src/d810/optimizers/microcode/instructions/pattern_matching/handler.py)
- [src/d810/speedups/cythxr/mop_snapshot.pyx](src/d810/speedups/cythxr/mop_snapshot.pyx)
- [src/d810/speedups/expr/c_ast.pyx](src/d810/speedups/expr/c_ast.pyx)
- [tests/system/runtime/test_pattern_speedups.py](tests/system/runtime/test_pattern_speedups.py)
- [tests/unit/test_mop_snapshot_guard.py](tests/unit/test_mop_snapshot_guard.py)

</details>



The AST System is the foundational component of D810-ng, converting Hex-Rays microcode representations (`mop_t` and `minsn_t`) into a custom Abstract Syntax Tree that enables pattern matching, symbolic execution, and code generation. This system provides a cacheable, analyzable representation that underpins all optimization rules.

## Purpose and Design Philosophy

The AST System addresses three critical challenges:

1.  **Abstraction**: Hex-Rays' native microcode types (`mop_t`, `minsn_t`) are tightly coupled to C++ memory management and lack a clean Python interface for analysis.
2.  **Performance**: Converting microcode repeatedly is expensive; caching immutable templates avoids redundant computation.
3.  **Safety**: Hex-Rays may free or reuse microcode objects after optimization passes; the AST creates a stable, detached representation.

The system uses a **template-caching strategy**: ASTs are built once, frozen to immutable state, cached globally, and wrapped in copy-on-write proxies (`AstProxy`) for safe reuse across multiple optimization passes. To further enhance performance, the system utilizes Cython speedups for core AST operations and `MopSnapshot` for safe operand capture.

Sources: [src/d810/expr/ast.py:1-100](), [src/d810/hexrays/mop_snapshot.py:1-10]()

---

## Core AST Classes

### Class Hierarchy and Code Entities

The following diagram maps the logical AST components to their specific implementation classes in the codebase.

```mermaid
classDiagram
    class AstBaseProtocol {
        <<Protocol>>
        +mop: mop_t
        +ast_index: int
        +is_node() bool
        +is_leaf() bool
        +is_constant() bool
    }

    class AstBase {
        <<abstract>>
        +mop: mop_t | MopSnapshot
        +dest_size: int
        +ea: int
        +ast_index: int
        +sub_ast_info_by_index: dict
        +is_frozen: bool*
        +clone()*
        +freeze()*
        +compute_sub_ast()*
        +create_mop(ea)*
        +evaluate(dict)*
        +get_depth_signature(depth)*
    }
    
    class AstNode {
        +opcode: int
        +left: AstBase
        +right: AstBase
        +dst: AstBase
        +dst_mop: mop_t
        +leafs_by_name: dict
        +check_pattern_and_copy_mops()
        +create_minsn(ea)
    }
    
    class AstLeaf {
        +name: str
        +z3_var: BitVecRef
        +z3_var_name: str
        +value: int
        +size: int
    }
    
    class AstConstant {
        +expected_value: int
        +expected_size: int
    }
    
    class AstProxy {
        -_target: AstBase
        +_ensure_mutable()
    }
    
    AstBaseProtocol <|.. AstBase
    AstBase <|-- AstNode
    AstBase <|-- AstLeaf
    AstLeaf <|-- AstConstant
    AstBase <|-- AstProxy
    AstProxy o-- AstBase : wraps _target
```

Sources: [src/d810/expr/ast.py:17-101](), [src/d810/expr/p_ast.py:80-135](), [src/d810/expr/p_ast.py:136-170](), [src/d810/expr/p_ast.py:762-775](), [src/d810/expr/p_ast.py:993-1005](), [src/d810/expr/p_ast.py:1062-1080]()

### AstBase: Abstract Interface

`AstBase` defines the common interface for all AST elements. In production, this is often implemented by Cython-optimized classes in `d810.speedups.expr.c_ast`.

| Method | Purpose |
| :--- | :--- |
| `freeze()` | Recursively marks the AST as immutable by setting `_is_frozen = True`. |
| `compute_sub_ast()` | Populates `sub_ast_info_by_index` metadata for usage tracking. |
| `create_mop(ea)` | Generates Hex-Rays `mop_t` from AST, handling memory safety via cloning. |
| `evaluate(dict)` | Symbolically evaluates the expression using provided leaf values. |
| `get_depth_signature(depth)` | Returns hierarchical signature for O(1) indexing in `PatternStorage`. |

Sources: [src/d810/expr/p_ast.py:80-135](), [src/d810/speedups/expr/c_ast.pyx:81-152]()

### AstNode: Operations

`AstNode` represents operations with an `opcode` (e.g., `m_add`, `m_xor`). It supports recursive pattern matching via `check_pattern_and_copy_mops()`, which compares the template against a concrete instruction AST and copies `mop_t` pointers if they match.

The `evaluate()` method in `AstNode` implements the semantics for approximately 50 microcode opcodes, including flag-calculating operations like `m_cfadd` (carry flag) and `m_ofadd` (overflow flag).

Sources: [src/d810/expr/p_ast.py:136-760](), [src/d810/expr/p_ast.py:387-664]()

---

## MopSnapshot and Memory Safety

Because Hex-Rays may recycle `mop_t` pointers during optimization passes, accessing a stale `mop_t` leads to segmentation faults. D810-ng uses `MopSnapshot` to extract scalar values into an immutable Python/Cython object.

```mermaid
flowchart LR
    subgraph IDA_Space["IDA C++ Space"]
        MOP_T["mop_t<br/>(C++ Pointer)"]
    end

    subgraph D810_AST["D810 AST System"]
        SNAP["MopSnapshot<br/>(Value Type)"]
        AST["AstLeaf / AstNode<br/>(Refers to Snapshot)"]
    end

    MOP_T -- "MopSnapshot.from_mop()" --> SNAP
    SNAP -- "Owned Clone if complex" --> MOP_T
    SNAP -- "Used as" --> AST
```

**`MopSnapshot` Features:**
*   **Direct C++ Access**: The Cython implementation `src/d810/speedups/cythxr/mop_snapshot.pyx` reads C++ struct fields directly, bypassing SWIG overhead.
*   **Owned Clones**: For complex types (like `mop_d` nested instructions or `mop_f` argument lists), it maintains an `owned_mop` clone to ensure validity.
*   **Duck-Typing Proxies**: Includes `_NnnProxy`, `_StkvarProxy`, and `_LvarProxy` to mimic IDA's internal sub-structures like `mnumber_t` and `stkvar_ref_t`.

Sources: [src/d810/hexrays/mop_snapshot.py:1-40](), [src/d810/speedups/cythxr/mop_snapshot.pyx:90-150](), [src/d810/speedups/cythxr/mop_snapshot.pyx:37-88]()

---

## AST Construction and Caching

### Conversion Entry Points

The system provides two main entry points for building ASTs from microcode:

1.  **`minsn_to_ast(ins: minsn_t)`**: Converts an instruction. It filters for `MBA_RELATED_OPCODES` and handles "transparent" calls where the actual operation is hidden in a helper function.
2.  **`mop_to_ast(mop: mop_t)`**: Converts an operand. This function is the primary interface to the global cache.

Sources: [src/d810/expr/p_ast.py:1588-1680](), [src/d810/expr/p_ast.py:1549-1586]()

### Global Caching Architecture

ASTs are cached to avoid the high cost of microcode-to-AST translation.

*   **`MOP_TO_AST_CACHE`**: A global LRU cache that stores frozen `AstBase` templates.
*   **`MOP_CONSTANT_CACHE`**: Specifically caches `mop_t` objects for numeric constants via `get_constant_mop(value, size)`.
*   **`get_mop_key(mop)`**: Generates a hashable tuple key. Crucially, it omits SSA `valnum` for non-constants to allow matching different SSA versions of the same variable.

Sources: [src/d810/expr/p_ast.py:55-68](), [src/d810/expr/p_ast.py:1274-1334](), [src/d810/expr/p_ast.py:1549-1586]()

### AstProxy: Copy-on-Write (CoW)

To allow multiple optimization rules to share the same cached AST template safely, the system uses `AstProxy`.

*   **Behavior**: It wraps a `_target` AST. Read operations are forwarded to the target.
*   **CoW Trigger**: Any write operation (e.g., setting a `mop`) calls `_ensure_mutable()`.
*   **Cloning**: If the target is frozen, `_ensure_mutable()` creates a mutable `clone()` of the template, ensuring that modifications by one rule do not corrupt the global cache for others.

Sources: [src/d810/expr/p_ast.py:1062-1256](), [src/d810/expr/p_ast.py:1148-1160]()

---

## Z3 Integration

The AST System provides a bridge to Z3 symbolic analysis via `d810.expr.z3_utils`.

**`ast_to_z3_expression(ast)`**:
1.  **Leaf Conversion**: Non-constant leaves are converted to `z3.BitVec` variables using `create_z3_vars()`.
2.  **Constant Conversion**: `AstConstant` is converted to `z3.BitVecVal`.
3.  **Node Conversion**: `AstNode` opcodes are mapped to Z3 bit-vector operations (e.g., `m_add` → `+`, `m_xor` → `^`).
4.  **Verification**: Functions like `z3_check_mop_equality()` use these expressions to prove semantic equivalence of two microcode operands.

Sources: [src/d810/expr/z3_utils.py:149-173](), [src/d810/expr/z3_utils.py:173-240](), [src/d810/expr/z3_utils.py:31-33]()

---

## Pattern Matching Infrastructure

ASTs serve as the core representation for `PatternMatchingRule`.

*   **`PATTERN` and `REPLACEMENT_PATTERN`**: Rules define these as AST trees.
*   **`PatternStorage`**: Organizes patterns using `get_depth_signature()`. It uses an `OpcodeIndexedStorage` (with Cython speedups `COpcodeIndexedStorage`) for O(1) lookup of candidate rules based on the root opcode of an instruction.
*   **`match_pattern_nomut`**: A high-performance matching engine (available in Cython as `cython_match_pattern_nomut`) that checks if a pattern template matches a concrete AST without modifying the template.

Sources: [src/d810/optimizers/microcode/instructions/pattern_matching/handler.py:77-85](), [src/d810/optimizers/microcode/instructions/pattern_matching/handler.py:157-179](), [src/d810/optimizers/microcode/instructions/pattern_matching/handler.py:19-27](), [tests/system/runtime/test_pattern_speedups.py:39-49]()

---

# Page: Logging Framework

# Logging Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/src/c/ctree_optimizations.c](samples/src/c/ctree_optimizations.c)
- [src/d810/core/config.py](src/d810/core/config.py)
- [src/d810/core/ctree_snapshot.py](src/d810/core/ctree_snapshot.py)
- [src/d810/core/cymode.py](src/d810/core/cymode.py)
- [src/d810/core/logging.py](src/d810/core/logging.py)
- [src/d810/core/merkle.py](src/d810/core/merkle.py)
- [src/d810/core/patching.py](src/d810/core/patching.py)
- [src/d810/core/stats.py](src/d810/core/stats.py)
- [src/d810/expr/utils.py](src/d810/expr/utils.py)
- [src/d810/hexrays/hexrays_helpers.py](src/d810/hexrays/hexrays_helpers.py)
- [src/d810/speedups/cythxr/_chexrays_api.pxd](src/d810/speedups/cythxr/_chexrays_api.pxd)
- [src/d810/speedups/cythxr/_chexrays_api.pyx](src/d810/speedups/cythxr/_chexrays_api.pyx)
- [tests/unit/test_cache.py](tests/unit/test_cache.py)
- [tests/unit/test_cycle_detection.py](tests/unit/test_cycle_detection.py)
- [tests/unit/test_loggers.py](tests/unit/test_loggers.py)

</details>



## Purpose and Scope

This page documents D810's custom logging framework built on Python's standard `logging` module. The framework provides thread-safe contextual logging with performance optimizations for hot paths, hierarchical logger organization for different subsystems, and Mapped Diagnostic Context (MDC) support for tracking deobfuscation state across threads.

For information about the hot-reload system's module tracking, see [Hot Reloading](#7.3). For debugging techniques that leverage the logging system, see [Debugging Tips](#7.4).

---

## Architecture Overview

The logging framework consists of three layers: configuration, custom logger implementation, and performance utilities.

### Core Components Diagram

```mermaid
graph TB
    subgraph Configuration["Configuration Layer"]
        CONF["conf dictionary<br/>logging.py:16-109"]
        FORMATTERS["Formatters<br/>D810Formatter<br/>rawFormatter"]
        HANDLERS["Handlers<br/>consoleHandler<br/>defaultFileHandler<br/>z3FileHandler"]
    end
    
    subgraph LoggerClasses["Logger Implementation"]
        D810LOGGER["D810Logger<br/>logging.py:278-386"]
        MDC["Thread-local MDC<br/>_mdc_local"]
        MAKERCORD["makeRecord()<br/>MDC Injection"]
    end
    
    subgraph Utilities["Performance Utilities"]
        LEVELFLAG["LevelFlag<br/>logging.py:159-203"]
        CONFIGURATOR["LoggerConfigurator<br/>logging.py:205-276"]
        GETLOGGER["getLogger()<br/>logging.py:419-468"]
    end
    
    subgraph Output["Output Destinations"]
        CONSOLE["stdout"]
        LOGFILE["d810.log"]
        Z3FILE["z3_check_instructions<br/>_substitution.py"]
    end
    
    CONF -->|defines| FORMATTERS
    CONF -->|defines| HANDLERS
    HANDLERS -->|writes to| CONSOLE
    HANDLERS -->|writes to| LOGFILE
    HANDLERS -->|writes to| Z3FILE
    
    FORMATTERS -->|formats| HANDLERS
    
    GETLOGGER -->|creates/wraps| D810LOGGER
    D810LOGGER -->|stores context in| MDC
    D810LOGGER -->|injects MDC via| MAKERCORD
    D810LOGGER -->|uses| LEVELFLAG
    
    CONFIGURATOR -->|queries/modifies| D810LOGGER
    LEVELFLAG -->|caches state of| D810LOGGER
```

**Sources**: [src/d810/core/logging.py:1-468]()

---

## Logger Hierarchy

D810 organizes loggers hierarchically with specialized loggers for different subsystems. All loggers inherit from the root `D810` logger and can be configured independently.

### Logger Organization

```mermaid
graph TD
    ROOT["root logger<br/>DEBUG level"]
    D810["D810<br/>INFO level<br/>logging.py:49-53"]
    
    UI["D810.ui<br/>ERROR level<br/>logging.py:54-58"]
    OPTIMIZER["D810.optimizer<br/>INFO level<br/>logging.py:59-63"]
    CHAIN["D810.chain<br/>INFO level<br/>logging.py:64-68"]
    BRANCH["D810.branch_fixer<br/>INFO level<br/>logging.py:69-73"]
    UNFLAT["D810.unflat<br/>INFO level<br/>logging.py:74-78"]
    TRACKER["D810.tracker<br/>INFO level<br/>logging.py:79-83"]
    EMULATOR["D810.emulator<br/>WARNING level<br/>logging.py:84-88"]
    HELPER["D810.helper<br/>INFO level<br/>logging.py:89-93"]
    PATTERN["D810.pattern_search<br/>INFO level<br/>logging.py:94-98"]
    Z3TEST["D810.z3_test<br/>INFO level<br/>logging.py:99-103"]
    
    ROOT --> D810
    D810 --> UI
    D810 --> OPTIMIZER
    D810 --> CHAIN
    D810 --> BRANCH
    D810 --> UNFLAT
    D810 --> TRACKER
    D810 --> EMULATOR
    D810 --> HELPER
    D810 --> PATTERN
    D810 --> Z3TEST
    
    D810 -.->|console + file| HANDLERS["consoleHandler<br/>defaultFileHandler"]
    UI -.->|file only| FILEONLY["defaultFileHandler"]
    Z3TEST -.->|special file| Z3HANDLER["z3FileHandler"]
    OPTIMIZER -.->|file only| FILEONLY
    CHAIN -.->|file only| FILEONLY
    BRANCH -.->|file only| FILEONLY
    UNFLAT -.->|file only| FILEONLY
    TRACKER -.->|file only| FILEONLY
    EMULATOR -.->|file only| FILEONLY
    HELPER -.->|file only| FILEONLY
    PATTERN -.->|file only| FILEONLY
```

**Purpose by Logger**:

| Logger Name | Purpose | Default Level | Handler(s) |
|------------|---------|---------------|------------|
| `D810` | Main plugin logger | INFO | console + file |
| `D810.ui` | UI component errors | ERROR | file |
| `D810.optimizer` | Optimization engine | INFO | file |
| `D810.chain` | Chain optimization | INFO | file |
| `D810.branch_fixer` | Branch fixing | INFO | file |
| `D810.unflat` | Control flow unflattening | INFO | file |
| `D810.tracker` | Value tracking | INFO | file |
| `D810.emulator` | Microcode emulation | WARNING | file |
| `D810.helper` | Helper utilities | INFO | file |
| `D810.pattern_search` | Pattern matching | INFO | file |
| `D810.z3_test` | Z3 test generation | INFO | z3 file |

**Sources**: [src/d810/core/logging.py:48-104]()

---

## Configuration System

The logging configuration uses Python's `dictConfig` format and is initialized by `configure_loggers()`.

### Configuration Structure

```mermaid
graph LR
    subgraph ConfigDict["conf dictionary"]
        VERSION["version: 1"]
        FMTS["formatters"]
        HDLRS["handlers"]
        LGRS["loggers"]
    end
    
    subgraph Formatters
        D810FMT["D810Formatter<br/>custom class<br/>logging.py:115-133"]
        RAWFMT["rawFormatter<br/>simple format"]
    end
    
    subgraph Handlers
        CONSOLE["consoleHandler<br/>StreamHandler<br/>stdout, INFO level"]
        DEFFILE["defaultFileHandler<br/>FileHandler<br/>DEBUG level"]
        Z3FILE["z3FileHandler<br/>FileHandler<br/>INFO level"]
    end
    
    FMTS --> D810FMT
    FMTS --> RAWFMT
    
    HDLRS --> CONSOLE
    HDLRS --> DEFFILE
    HDLRS --> Z3FILE
    
    D810FMT -->|formats| CONSOLE
    D810FMT -->|formats| DEFFILE
    RAWFMT -->|formats| Z3FILE
    
    CONFIGURE["configure_loggers()<br/>logging.py:393-417"]
    CONFIGURE -->|sets file paths| DEFFILE
    CONFIGURE -->|sets file paths| Z3FILE
    CONFIGURE -->|applies| ConfigDict
```

### File Paths

The `configure_loggers()` function dynamically sets output file paths using the configured log directory [src/d810/core/config.py:40-43]():

```python
# From logging.py:393-417
conf["handlers"]["defaultFileHandler"]["filename"] = (log_dir / LOG_FILENAME).as_posix()
conf["handlers"]["z3FileHandler"]["filename"] = (log_dir / Z3_TEST_FILENAME).as_posix()
```

| Handler | File Name | Purpose |
|---------|-----------|---------|
| `defaultFileHandler` | `d810.log` | General logging |
| `z3FileHandler` | `z3_check_instructions_substitution.py` | Z3 test script generation |

**Sources**: [src/d810/core/logging.py:16-109](), [src/d810/core/logging.py:393-417](), [src/d810/core/config.py:40-43]()

---

## D810Logger Class

`D810Logger` extends Python's standard `logging.Logger` with thread-local MDC support and performance optimizations.

### Class Structure

```mermaid
graph TB
    subgraph LoggerClass["D810Logger class<br/>logging.py:278-386"]
        direction TB
        
        MDC_LOCAL["_mdc_local<br/>threading.local<br/>Thread-local storage"]
        
        subgraph MDCMethods["MDC Methods"]
            MDC_GET["mdc()<br/>Get current context"]
            SET_MDC["set_mdc()<br/>Set context dict"]
            ADD_MDC["add_mdc()<br/>Add key-value"]
            GET_MDC_KEY["get_mdc()<br/>Get specific key"]
            REMOVE_MDC["remove_mdc()<br/>Remove key"]
            CLEAN_MDC["clean_mdc()<br/>Clear all"]
        end
        
        subgraph MaturityMethods["Maturity Tracking"]
            UPDATE_MAT["update_maturity()<br/>Set current maturity"]
            RESET_MAT["reset_maturity()<br/>Clear maturity"]
        end
        
        subgraph LevelFlags["Level Check Properties"]
            DEBUG_ON["debug_on<br/>LevelFlag(DEBUG)"]
            INFO_ON["info_on<br/>LevelFlag(INFO)"]
            WARNING_ON["warning_on<br/>LevelFlag(WARNING)"]
            ERROR_ON["error_on<br/>LevelFlag(ERROR)"]
            CRITICAL_ON["critical_on<br/>LevelFlag(CRITICAL)"]
        end
        
        MAKERECORD["makeRecord()<br/>Inject MDC into LogRecord<br/>logging.py:357-386"]
    end
    
    BASE["logging.Logger<br/>Python stdlib"]
    
    BASE -->|extends| LoggerClass
    
    MDC_LOCAL -->|stores| MDC_GET
    MDC_GET -->|used by| SET_MDC
    MDC_GET -->|used by| ADD_MDC
    MDC_GET -->|used by| GET_MDC_KEY
    
    ADD_MDC -->|calls| UPDATE_MAT
    REMOVE_MDC -->|calls| RESET_MAT
    
    DEBUG_ON -.->|cached property| LevelFlags
    INFO_ON -.->|cached property| LevelFlags
    
    MAKERECORD -->|reads| MDC_LOCAL
    MAKERECORD -->|creates| LOGREC["LogRecord with MDC"]
```

**Sources**: [src/d810/core/logging.py:278-386]()

---

## Mapped Diagnostic Context (MDC)

MDC provides thread-local storage for contextual information that should appear in all log records from the current thread. The primary use case is tracking Hex-Rays microcode maturity level.

### MDC Flow

```mermaid
sequenceDiagram
    participant Optimizer as "Optimization Pass"
    participant D810Logger
    participant MDC as "thread-local MDC"
    participant Formatter as "D810Formatter"
    participant Output as "Log Output"
    
    Note over Optimizer: Maturity MMAT_LOCOPT
    Optimizer->>D810Logger: update_maturity("LOCOPT")
    D810Logger->>MDC: add_mdc("maturity", "LOCOPT")
    MDC-->>MDC: Store in thread-local
    
    Note over Optimizer: Perform optimization
    Optimizer->>D810Logger: logger.info("Processing block")
    D810Logger->>D810Logger: makeRecord()
    D810Logger->>MDC: mdc()
    MDC-->>D810Logger: {"maturity": "LOCOPT"}
    D810Logger->>D810Logger: Inject into LogRecord.extra
    D810Logger->>Formatter: LogRecord with maturity
    Formatter->>Formatter: format() adds " - LOCOPT"
    Formatter->>Output: "INFO - LOCOPT - Processing block"
    
    Note over Optimizer: Maturity changes
    Optimizer->>D810Logger: update_maturity("GLBOPT1")
    D810Logger->>MDC: add_mdc("maturity", "GLBOPT1")
    
    Optimizer->>D810Logger: logger.debug("Simplifying")
    D810Logger->>D810Logger: makeRecord()
    D810Logger->>MDC: mdc()
    MDC-->>D810Logger: {"maturity": "GLBOPT1"}
    D810Logger->>Formatter: LogRecord with maturity
    Formatter->>Output: "DEBUG - GLBOPT1 - Simplifying"
```

### MDC API Usage

The MDC API is accessed through class methods on `D810Logger` [src/d810/core/logging.py:320-353]():

```python
# Set maturity for current thread (most common use)
D810Logger.update_maturity("LOCOPT")

# Add custom context
D810Logger.add_mdc("function", "sub_401000")

# Retrieve context
maturity = D810Logger.get_mdc("maturity")

# Clear maturity
D810Logger.reset_maturity()

# Clear all context
D810Logger.clean_mdc()
```

**Sources**: [src/d810/core/logging.py:320-353](), [src/d810/core/logging.py:357-386]()

---

## Performance Optimization: LevelFlag

The `LevelFlag` class provides zero-allocation, cached boolean checks for whether a logger is enabled at a given level. This avoids repeated calls to `logger.isEnabledFor()` in performance-critical code [src/d810/core/logging.py:159-203]().

### LevelFlag Architecture

```mermaid
graph TB
    subgraph LevelFlagClass["LevelFlag dataclass<br/>logging.py:159-203"]
        LOGGER_NAME["_logger_name: str"]
        LEVEL["_level: int"]
        LAST_VERSION["_last_version: int<br/>init=-1"]
        CACHED["_cached: bool<br/>init=False"]
        
        BOOL["__bool__()<br/>logging.py:184-190"]
        BUMP["bump_config_version()<br/>static method<br/>logging.py:197-198"]
        GET_VERSION["get_config_version()<br/>static method<br/>logging.py:200-202"]
    end
    
    CONFIG_COUNTER["_config Counter<br/>version=0<br/>logging.py:112"]
    
    BOOL -->|checks| CONFIG_COUNTER
    BOOL -->|if version changed| RECALC["Recalculate<br/>isEnabledFor()"]
    BOOL -->|if version same| RETURN["Return _cached"]
    
    BUMP -->|increments| CONFIG_COUNTER
    GET_VERSION -->|reads| CONFIG_COUNTER
    
    CONFIGURATOR["LoggerConfigurator.set_level()"]
    CONFIGURATOR -->|calls| BUMP
```

### Usage Pattern

The pattern is used extensively in hot paths. The `debug_on` property is a cached `LevelFlag` instance created once per logger [src/d810/core/logging.py:296-299]():

```python
# From logging.py:296-299
@functools.cached_property
def debug_on(self) -> LevelFlag:
    """Fast flag: is DEBUG enabled for this logger?"""
    return LevelFlag(self.name, logging.DEBUG)
```

### Performance Benefit

| Approach | Cost per Check |
|----------|----------------|
| `if logger.isEnabledFor(logging.DEBUG):` | Function call + level comparison |
| `if logger.debug_on:` | Single boolean check (after cache) |

The cache is automatically invalidated when configuration changes via `LevelFlag.bump_config_version()` [src/d810/core/logging.py:197-198]().

**Sources**: [src/d810/core/logging.py:159-203](), [src/d810/core/logging.py:296-299]()

---

## D810Formatter

The custom formatter handles MDC injection and formats maturity information for display [src/d810/core/logging.py:115-133]().

### Formatter Logic

```mermaid
graph LR
    subgraph FormatMethod["D810Formatter.format()<br/>logging.py:118-132"]
        RECORD["LogRecord input"]
        GET_MAT["getattr(record, 'maturity', '')"]
        
        CHECK{"maturity<br/>empty?"}
        SET_EMPTY["record.maturity = ''"]
        SET_FORMATTED["record.maturity = ' - {maturity}'"]
        
        SUPER["super().format(record)"]
        OUTPUT["Formatted string"]
    end
    
    RECORD --> GET_MAT
    GET_MAT --> CHECK
    CHECK -->|yes| SET_EMPTY
    CHECK -->|no| SET_FORMATTED
    SET_EMPTY --> SUPER
    SET_FORMATTED --> SUPER
    SUPER --> OUTPUT
```

### Format String

The format string is defined in the configuration [src/d810/core/logging.py:20-23]():

```
"%(asctime)s - %(name)s - %(levelname)s%(maturity)s - %(message)s"
```

Example output with maturity:
`2024-01-15 10:23:45 - D810.optimizer - INFO - LOCOPT - Pattern matched: XOR simplification`

**Sources**: [src/d810/core/logging.py:115-133](), [src/d810/core/logging.py:20-23]()

---

## LoggerConfigurator

The `LoggerConfigurator` utility provides runtime inspection and modification of logger configuration [src/d810/core/logging.py:205-276]().

### Configurator API

```mermaid
graph TB
    subgraph LoggerConfigurator["LoggerConfigurator<br/>logging.py:205-276"]
        AVAILABLE["available_loggers()<br/>static method<br/>logging.py:211-257"]
        GET_LEVEL["get_level()<br/>static method<br/>logging.py:260-262"]
        SET_LEVEL["set_level()<br/>static method<br/>logging.py:264-276"]
    end
    
    subgraph Queries["Query Operations"]
        AVAILABLE -->|prefix filter| FILTERED["Filtered logger list"]
        AVAILABLE -->|case insensitive| NORMALIZED["Normalized names"]
        GET_LEVEL -->|returns| EFFECTIVE["Effective level"]
    end
    
    subgraph Modifications["Modification Operations"]
        SET_LEVEL -->|changes| LOGGER_LEVEL["Logger level"]
        SET_LEVEL -->|calls| BUMP["LevelFlag.bump_config_version()"]
    end
    
    MANAGER["logging.Logger.manager<br/>loggerDict"]
    CONF_LOGGERS["conf['loggers']"]
    
    AVAILABLE -->|queries| MANAGER
    AVAILABLE -->|queries| CONF_LOGGERS
    
    SET_LEVEL -.->|invalidates all| LEVELFLAGS["LevelFlag instances"]
```

**Sources**: [src/d810/core/logging.py:205-276]()

---

## getLogger() Factory Function

The `getLogger()` function is the primary entry point for obtaining logger instances. It wraps standard Python loggers with the `D810Logger` class [src/d810/core/logging.py:419-468]().

### Factory Function Flow

```mermaid
graph TB
    START["getLogger(name, default_level)"]
    
    GET_BASE["logging.getLogger(name)"]
    CHECK_TYPE{"isinstance<br/>(base, D810Logger)?"}
    
    RETURN_EXISTING["Return existing<br/>D810Logger"]
    
    CREATE_NEW["D810Logger(name, level)"]
    COPY_HANDLERS["Copy handlers, filters"]
    COPY_PARENT["Copy parent reference"]
    
    CHECK_HANDLERS{"Has handlers<br/>or propagate?"}
    ENABLE_PROP["Set propagate = True"]
    
    REGISTER["Register in<br/>Logger.manager.loggerDict"]
    RETURN_NEW["Return new D810Logger"]
    
    START --> GET_BASE
    GET_BASE --> CHECK_TYPE
    CHECK_TYPE -->|yes| RETURN_EXISTING
    CHECK_TYPE -->|no| CREATE_NEW
    
    CREATE_NEW --> COPY_HANDLERS
    COPY_HANDLERS --> COPY_PARENT
    COPY_PARENT --> CHECK_HANDLERS
    
    CHECK_HANDLERS -->|no| ENABLE_PROP
    CHECK_HANDLERS -->|yes| REGISTER
    ENABLE_PROP --> REGISTER
    REGISTER --> RETURN_NEW
```

**Sources**: [src/d810/core/logging.py:419-468]()

---

## Log File Management

### Clearing Logs

The `clear_logs()` function removes the entire log directory [src/d810/core/logging.py:388-390]():

```python
# From logging.py:388-390
def clear_logs(log_dir: str | pathlib.Path) -> None:
    """Removes the log directory."""
    shutil.rmtree(log_dir, ignore_errors=True)
```

### Initialization Sequence

```mermaid
sequenceDiagram
    participant Plugin as "D810 Plugin"
    participant ConfigFunc as "configure_loggers()"
    participant LogDir as "Log Directory"
    participant DictConfig as "logging.config.dictConfig()"
    participant Z3Logger as "D810.z3_test logger"
    
    Plugin->>ConfigFunc: configure_loggers(log_dir)
    ConfigFunc->>LogDir: Create directory
    LogDir-->>ConfigFunc: OK
    
    ConfigFunc->>ConfigFunc: Set file paths in conf dict
    Note over ConfigFunc: defaultFileHandler -> d810.log<br/>z3FileHandler -> z3_check_...py
    
    ConfigFunc->>DictConfig: Apply configuration
    DictConfig-->>ConfigFunc: Loggers configured
    
    ConfigFunc->>Z3Logger: Write Z3 imports header
    Z3Logger->>LogDir: Write to z3 file
    
    ConfigFunc->>ConfigFunc: LevelFlag.bump_config_version()
    ConfigFunc-->>Plugin: Complete
```

The Z3 test logger automatically writes Python imports at initialization [src/d810/core/logging.py:412-415]():

```python
# From logging.py:412-415
z3_file_logger = logging.getLogger("D810.z3_test")
z3_file_logger.info(
    "from z3 import BitVec, BitVecVal, UDiv, URem, LShR, UGT, UGE, ULT, ULE, prove\n\n"
)
```

**Sources**: [src/d810/core/logging.py:388-417]()

---

## Statistics Integration

The logging framework works in tandem with `OptimizationStatistics` to track rule firings and optimization events [src/d810/core/stats.py:11-128]().

```mermaid
graph LR
    STATS["OptimizationStatistics<br/>stats.py:57-234"]
    LGR["D810 Logger<br/>logging.py"]
    EVENT["OptimizationEvent<br/>stats.py:14-35"]
    
    STATS -->|uses| LGR
    STATS -->|emits| EVENT
    
    subgraph Tracking["Tracking APIs"]
        RECORD_RULE["record_rule_fired()"]
        RECORD_CYCLE["record_cycle_detected()"]
    end
    
    RECORD_RULE -->|logs via| LGR
    RECORD_CYCLE -->|logs via| LGR
```

**Sources**: [src/d810/core/stats.py:11-128]()

---

# Page: Optimization Framework

# Optimization Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/d810/core/project.py](src/d810/core/project.py)
- [src/d810/expr/emulator.py](src/d810/expr/emulator.py)
- [src/d810/hexrays/hexrays_formatters.py](src/d810/hexrays/hexrays_formatters.py)
- [src/d810/hexrays/hexrays_hooks.py](src/d810/hexrays/hexrays_hooks.py)
- [src/d810/hexrays/ida_utils.py](src/d810/hexrays/ida_utils.py)
- [src/d810/manager.py](src/d810/manager.py)
- [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py](src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py)
- [src/d810/optimizers/microcode/flow/handler.py](src/d810/optimizers/microcode/flow/handler.py)
- [src/d810/optimizers/microcode/flow/jumps/handler.py](src/d810/optimizers/microcode/flow/jumps/handler.py)
- [src/d810/optimizers/microcode/handler.py](src/d810/optimizers/microcode/handler.py)
- [src/d810/optimizers/microcode/instructions/early/mem_read.py](src/d810/optimizers/microcode/instructions/early/mem_read.py)
- [src/d810/optimizers/microcode/instructions/handler.py](src/d810/optimizers/microcode/instructions/handler.py)
- [src/d810/optimizers/microcode/instructions/peephole/fold_readonlydata.py](src/d810/optimizers/microcode/instructions/peephole/fold_readonlydata.py)
- [src/d810/optimizers/microcode/instructions/peephole/local_const_propagation.py](src/d810/optimizers/microcode/instructions/peephole/local_const_propagation.py)
- [tests/system/runtime/test_optimizer_prefiltering.py](tests/system/runtime/test_optimizer_prefiltering.py)
- [tests/unit/test_project_context.py](tests/unit/test_project_context.py)

</details>



## Purpose and Scope

This page provides an overview of D810's two-tier optimization framework that transforms Hex-Rays microcode to remove obfuscation patterns. The framework consists of **instruction-level optimizers** that simplify individual microcode instructions and **block-level optimizers** that perform dataflow analysis and control flow restructuring across entire basic blocks or functions.

For detailed information about specific optimizer types, see:
- [Instruction-Level Optimization](#4.1) for pattern matching, peephole rules, and Z3-based simplification
- [Block-Level Optimization](#4.2) for constant propagation and control flow unflattening
- [Pattern Matching System](#4.3) for signature-based rule matching
- [Peephole Optimization Rules](#4.4) for specific simplification rules

The integration with Hex-Rays is covered in [Hex-Rays Integration](#3.2). For information on how rules are discovered and registered, see [Registry and Auto-Registration](#6.1).

## Architecture Overview

The optimization framework is built on a **manager-orchestrated, rule-based architecture** where `D810Manager` coordinates two parallel optimization engines that hook into Hex-Rays decompilation pipeline at strategic maturity levels.

### Optimization System Entities
The following diagram maps high-level system components to their corresponding code entities within the `d810` codebase.

```mermaid
graph TB
    subgraph D810Manager_Space["D810Manager [src/d810/manager.py]"]
        MGR_CLASS["D810Manager"]
        MGR_STATS["stats: OptimizationStatistics"]
        MGR_INS["instruction_optimizer: InstructionOptimizerManager"]
        MGR_BLK["block_optimizer: BlockOptimizerManager"]
        MGR_CTREE["ctree_optimizer: CtreeOptimizerManager"]
    end
    
    subgraph Instruction_Space["Instruction Layer [src/d810/hexrays/hexrays_hooks.py]"]
        INS_MGR_CLASS["InstructionOptimizerManager"]
        INS_OPTS["instruction_optimizers: list[InstructionOptimizer]"]
        INS_REWRITE["_rewrite_seen: dict[int, set[int]]"]
    end
    
    subgraph Block_Space["Block Layer [src/d810/hexrays/hexrays_hooks.py]"]
        BLK_MGR_CLASS["BlockOptimizerManager"]
        BLK_RULES["cfg_rules: set[FlowOptimizationRule]"]
    end
    
    MGR_CLASS -- "orchestrates" --> INS_MGR_CLASS
    MGR_CLASS -- "orchestrates" --> BLK_MGR_CLASS
    INS_MGR_CLASS -- "manages" --> INS_OPTS
    BLK_MGR_CLASS -- "manages" --> BLK_RULES
```

**Sources:** [src/d810/manager.py:114-141](), [src/d810/hexrays/hexrays_hooks.py:136-165](), [src/d810/hexrays/hexrays_hooks.py:259-272]()

## Two-Tier Optimization Model

D810's optimization framework operates at two distinct levels, each addressing different types of obfuscation:

| Tier | Manager Class | Base Class | Granularity | Primary Use Cases |
|------|---------------|------------|-------------|-------------------|
| **Instruction-Level** | `InstructionOptimizerManager` | `ida_hexrays.optinsn_t` | Single `minsn_t` | Pattern matching, constant folding, expression simplification, MBA simplification |
| **Block-Level** | `BlockOptimizerManager` | `ida_hexrays.optblock_t` | Entire `mblock_t` or CFG | Constant propagation, control flow unflattening, dispatcher resolution |

### Instruction-Level Optimization

The instruction-level tier processes microcode instructions one at a time, applying transformations that simplify expressions without requiring broader context. This includes:

- **Pattern matching**: Signature-based detection of obfuscated expressions via `PatternOptimizer` [src/d810/hexrays/hexrays_hooks.py:127-129]().
- **Peephole optimization**: Local simplifications like constant folding via `PeepholeOptimizer` [src/d810/hexrays/hexrays_hooks.py:130-132]().
- **Z3 symbolic analysis**: Proving expression equivalence using SMT solving via `Z3Optimizer` [src/d810/hexrays/hexrays_hooks.py:133]().
- **Early optimization**: Transformations during initial maturity stages via `EarlyOptimizer` [src/d810/hexrays/hexrays_hooks.py:123-124]().

The `InstructionOptimizerManager` maintains a list of `instruction_optimizers` [src/d810/hexrays/hexrays_hooks.py:163](), each responsible for different transformation types.

**Sources:** [src/d810/hexrays/hexrays_hooks.py:117-133](), [src/d810/hexrays/hexrays_hooks.py:136-165]()

### Block-Level Optimization

The block-level tier analyzes control flow and data flow across basic blocks, enabling transformations that require broader context. These rules implement the `FlowOptimizationRule` base class [src/d810/optimizers/microcode/flow/handler.py:31]().

- **Constant propagation**: Tracking constant values through the function, such as `StackVariableConstantPropagationRule` [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py:36]().
- **Control flow unflattening**: Recovering natural control flow from dispatcher-based obfuscation.
- **CFG restructuring**: Modifying block successors and duplicating blocks.

**Sources:** [src/d810/hexrays/hexrays_hooks.py:259-339](), [src/d810/optimizers/microcode/flow/handler.py:31-71]()

## Optimization Managers

Both optimization managers follow the Hex-Rays extension pattern by inheriting from built-in optimizer base classes and implementing the `func()` callback method.

### Manager Responsibilities and Code Hooks

The following diagram bridges the functional responsibilities to the specific methods and data structures used to implement them.

```mermaid
graph LR
    subgraph InsMgr_Code["InstructionOptimizerManager [src/d810/hexrays/hexrays_hooks.py]"]
        INS_FUNC["func(blk, ins): int<br/>- Entry point for Hex-Rays"]
        INS_OPT["optimize(blk, ins): int<br/>- Dispatches to sub-optimizers"]
        INS_CYCLE["_rewrite_seen: dict<br/>- Prevents Rule A->B->A cycles"]
    end
    
    subgraph BlkMgr_Code["BlockOptimizerManager [src/d810/hexrays/hexrays_hooks.py]"]
        BLK_FUNC["func(blk): int<br/>- Entry point for Hex-Rays"]
        BLK_RULES_SET["cfg_rules: set[FlowOptimizationRule]"]
    end
    
    subgraph Stats_Code["OptimizationStatistics [src/d810/core/stats.py]"]
        STATS_OBJ["stats: OptimizationStatistics"]
    end

    INS_FUNC -- "calls" --> INS_OPT
    INS_OPT -- "updates" --> INS_CYCLE
    INS_OPT -- "records" --> STATS_OBJ
    BLK_FUNC -- "iterates" --> BLK_RULES_SET
    BLK_FUNC -- "records" --> STATS_OBJ
```

**Sources:** [src/d810/hexrays/hexrays_hooks.py:136-246](), [src/d810/hexrays/hexrays_hooks.py:259-338]()

## Maturity-Based Execution

D810 leverages Hex-Rays' **microcode maturity levels** to apply optimizations at strategic points. Different maturity levels represent progressive refinement stages.

### Maturity Level Constants

Hex-Rays defines key maturity levels used throughout the framework:

| Maturity | Value | Description | D810 Usage |
|----------|-------|-------------|------------|
| `MMAT_GENERATED` | 0 | Initial microcode generation | `DEFAULT_OPTIMIZATION_EARLY_MATURITIES` [src/d810/hexrays/hexrays_hooks.py:106]() |
| `MMAT_PREOPTIMIZED` | 1 | After initial cleanup | `DEFAULT_OPTIMIZATION_PATTERN_MATURITIES` [src/d810/hexrays/hexrays_hooks.py:93-98]() |
| `MMAT_LOCOPT` | 2 | Local optimization complete | Most instruction optimizations |
| `MMAT_CALLS` | 3 | Call analysis complete | Constant propagation [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py:97]() |
| `MMAT_GLBOPT1` | 10 | First global optimization | Pattern, peephole, Z3 |
| `MMAT_GLBOPT2` | 11 | Second global optimization | `DEFAULT_OPTIMIZATION_PEEPHOLE_MATURITIES` [src/d810/hexrays/hexrays_hooks.py:107-113]() |

### Maturity Tracking

The `InstructionOptimizerManager` tracks the current maturity level and updates the `current_maturity` attribute [src/d810/hexrays/hexrays_hooks.py:144](). When the maturity changes, it updates the `cur_maturity` of all registered `instruction_optimizers` [src/d810/hexrays/hexrays_hooks.py:199]().

**Sources:** [src/d810/hexrays/hexrays_hooks.py:93-115](), [src/d810/hexrays/hexrays_hooks.py:194-200]()

## Rule Discovery and Application

The optimization framework uses a **registry-based rule discovery system** combined with **project-based configuration**.

### Rule Application Sequence

When Hex-Rays invokes the optimization callbacks, the managers follow a defined sequence:

#### Instruction-Level Application
1. **Maturity Check**: `InstructionOptimizerManager.func` checks if the current maturity is tracked [src/d810/hexrays/hexrays_hooks.py:183-200]().
2. **Optimizer Iteration**: `InstructionOptimizerManager.optimize` iterates through `_active_optimizers` [src/d810/hexrays/hexrays_hooks.py:213]().
3. **Rule Execution**: Each optimizer calls `get_optimized_instruction` [src/d810/hexrays/hexrays_hooks.py:214]().
4. **Cycle Detection**: The manager uses `_rewrite_seen` and `hash_minsn` to detect and break infinite rewrite loops [src/d810/hexrays/hexrays_hooks.py:154-157]().
5. **Instruction Swap**: If a new instruction is returned, it is swapped into the microcode [src/d810/hexrays/hexrays_hooks.py:231]().

#### Block-Level Application
1. **Priority Sorting**: `FlowOptimizationRule` instances have a `priority` [src/d810/optimizers/microcode/flow/handler.py:76]().
2. **Rule Selection**: `BlockOptimizerManager.func` iterates through `cfg_rules` [src/d810/hexrays/hexrays_hooks.py:303]().
3. **Execution**: The manager calls `rule.optimize(blk)` [src/d810/hexrays/hexrays_hooks.py:310]().
4. **Termination**: If `nb_patches > 0`, the manager stops and returns the patch count to Hex-Rays [src/d810/hexrays/hexrays_hooks.py:311-316]().

**Sources:** [src/d810/hexrays/hexrays_hooks.py:213-243](), [src/d810/hexrays/hexrays_hooks.py:302-317](), [src/d810/optimizers/microcode/flow/handler.py:21-29]()

## Integration with Hex-Rays

The optimization framework integrates with Hex-Rays through three primary mechanisms:

### 1. Optimizer Base Classes
D810's managers extend Hex-Rays' built-in optimizer interfaces:
- `InstructionOptimizerManager` extends `ida_hexrays.optinsn_t` [src/d810/hexrays/hexrays_hooks.py:136]().
- `BlockOptimizerManager` extends `ida_hexrays.optblock_t` [src/d810/hexrays/hexrays_hooks.py:259]().

### 2. Installation and Removal
Managers are registered with Hex-Rays using the `install()` method:
```python
# From src/d810/manager.py:211-213
self.instruction_optimizer.install()
self.block_optimizer.install()
```
Removal is performed via `remove()` when the plugin is stopped [src/d810/manager.py:231-233]().

### 3. Decompilation Event Hooks
The `HexraysDecompilationHook` class [src/d810/hexrays/hexrays_hooks.py:346]() extends `ida_hexrays.Hexrays_Hooks` to receive notifications about decompilation lifecycle events, such as `maturity` changes [src/d810/hexrays/hexrays_hooks.py:377]().

**Sources:** [src/d810/manager.py:211-233](), [src/d810/hexrays/hexrays_hooks.py:346-388]()

## Usage Statistics and Profiling

The optimization framework maintains detailed usage statistics and optional profiling information:

- **Statistics Collection**: `D810Manager` initializes an `OptimizationStatistics` object [src/d810/manager.py:116](). Managers update this object during successful optimizations [src/d810/hexrays/hexrays_hooks.py:237]().
- **Performance Profiling**: `D810Manager` supports both `pyinstrument` and `cProfile` [src/d810/manager.py:128-133](). Profiling can be started and stopped via `start_profiling` and `stop_profiling` [src/d810/manager.py:176-191]().

**Sources:** [src/d810/manager.py:114-141](), [src/d810/manager.py:176-209]()

---

# Page: Instruction-Level Optimization

# Instruction-Level Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/d810/expr/emulator.py](src/d810/expr/emulator.py)
- [src/d810/hexrays/ida_utils.py](src/d810/hexrays/ida_utils.py)
- [src/d810/optimizers/microcode/__init__.py](src/d810/optimizers/microcode/__init__.py)
- [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py](src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py)
- [src/d810/optimizers/microcode/flow/flattening/__init__.py](src/d810/optimizers/microcode/flow/flattening/__init__.py)
- [src/d810/optimizers/microcode/flow/handler.py](src/d810/optimizers/microcode/flow/handler.py)
- [src/d810/optimizers/microcode/flow/jumps/handler.py](src/d810/optimizers/microcode/flow/jumps/handler.py)
- [src/d810/optimizers/microcode/flow/jumps/tricks.py](src/d810/optimizers/microcode/flow/jumps/tricks.py)
- [src/d810/optimizers/microcode/handler.py](src/d810/optimizers/microcode/handler.py)
- [src/d810/optimizers/microcode/instructions/analysis/__init__.py](src/d810/optimizers/microcode/instructions/analysis/__init__.py)
- [src/d810/optimizers/microcode/instructions/analysis/handler.py](src/d810/optimizers/microcode/instructions/analysis/handler.py)
- [src/d810/optimizers/microcode/instructions/chain/__init__.py](src/d810/optimizers/microcode/instructions/chain/__init__.py)
- [src/d810/optimizers/microcode/instructions/chain/handler.py](src/d810/optimizers/microcode/instructions/chain/handler.py)
- [src/d810/optimizers/microcode/instructions/early/handler.py](src/d810/optimizers/microcode/instructions/early/handler.py)
- [src/d810/optimizers/microcode/instructions/early/mem_read.py](src/d810/optimizers/microcode/instructions/early/mem_read.py)
- [src/d810/optimizers/microcode/instructions/egraph/egglog_handler.py](src/d810/optimizers/microcode/instructions/egraph/egglog_handler.py)
- [src/d810/optimizers/microcode/instructions/egraph/handler.py](src/d810/optimizers/microcode/instructions/egraph/handler.py)
- [src/d810/optimizers/microcode/instructions/handler.py](src/d810/optimizers/microcode/instructions/handler.py)
- [src/d810/optimizers/microcode/instructions/pattern_matching/experimental.py](src/d810/optimizers/microcode/instructions/pattern_matching/experimental.py)
- [src/d810/optimizers/microcode/instructions/peephole/constant_call.py](src/d810/optimizers/microcode/instructions/peephole/constant_call.py)
- [src/d810/optimizers/microcode/instructions/peephole/fold_readonlydata.py](src/d810/optimizers/microcode/instructions/peephole/fold_readonlydata.py)
- [src/d810/optimizers/microcode/instructions/peephole/fold_rotatehelper.py](src/d810/optimizers/microcode/instructions/peephole/fold_rotatehelper.py)
- [src/d810/optimizers/microcode/instructions/peephole/handler.py](src/d810/optimizers/microcode/instructions/peephole/handler.py)
- [src/d810/optimizers/microcode/instructions/peephole/local_const_propagation.py](src/d810/optimizers/microcode/instructions/peephole/local_const_propagation.py)
- [src/d810/optimizers/microcode/instructions/peephole/normalise_helpers.py](src/d810/optimizers/microcode/instructions/peephole/normalise_helpers.py)
- [src/d810/optimizers/microcode/instructions/z3/handler.py](src/d810/optimizers/microcode/instructions/z3/handler.py)
- [tests/system/runtime/test_optimizer_prefiltering.py](tests/system/runtime/test_optimizer_prefiltering.py)

</details>



## Purpose and Scope

Instruction-level optimization is one of the two primary optimization tiers in D810 (the other being block-level optimization, covered in [Block-Level Optimization](#4.2)). This optimization tier operates on individual microcode instructions (`minsn_t`) and their operands, applying transformations to simplify expressions, fold constants, and eliminate redundant operations.

This page covers:
- The `InstructionOptimizerManager` orchestrator and its architecture.
- Five distinct optimizer types (Pattern, Chain, Z3, Early, Peephole) and their purposes.
- Maturity-based execution strategy.
- Rule registration and usage tracking.
- Integration with Hex-Rays' microcode optimization callbacks.

For details on the AST representation used by these optimizers, see [AST System](#3.3). For information about specific pattern matching algorithms, see [Pattern Matching System](#4.3). For examples of peephole rules, see [Peephole Optimization Rules](#4.4).

**Sources:** [src/d810/hexrays/hexrays_hooks.py:68-247](), [src/d810/optimizers/microcode/instructions/handler.py:21-234]()

## Architecture Overview

The instruction-level optimization system is built around a central orchestrator (`InstructionOptimizerManager`) that manages multiple specialized optimizer types. Each optimizer type contains a collection of rules that can match and transform microcode instructions.

### InstructionOptimizerManager Class Hierarchy

```mermaid
classDiagram
    class optinsn_t {
        <<Hex-Rays Base>>
        +func(mblock_t, minsn_t) bool
    }
    
    class InstructionOptimizerManager {
        -list~InstructionOptimizer~ instruction_optimizers
        -dict optimizer_usage_info
        -InstructionVisitorManager instruction_visitor
        -int current_maturity
        -int current_blk_serial
        -Path log_dir
        +func(mblock_t, minsn_t) bool
        +optimize(mblock_t, minsn_t) bool
        +add_optimizer(InstructionOptimizer)
        +add_rule(InstructionOptimizationRule)
        +reset_rule_usage_statistic()
        +show_rule_usage_statistic()
        +configure(**kwargs)
    }
    
    class InstructionVisitorManager {
        <<minsn_visitor_t>>
        -InstructionOptimizerManager instruction_optimizer
        +visit_minsn() bool
    }
    
    class InstructionOptimizer {
        <<Generic~T_Rule~>>
        -set~T_Rule~ rules
        -OptimizationStatistics stats
        -list~int~ maturities
        -int cur_maturity
        +add_rule(T_Rule) bool
        +get_optimized_instruction(mblock_t, minsn_t) minsn_t
    }
    
    class PatternOptimizer {
        -PatternStorage pattern_storage
        +add_rule(PatternMatchingRule) bool
        +get_optimized_instruction() minsn_t
    }
    
    class ChainOptimizer {
        +get_optimized_instruction() minsn_t
    }
    
    class Z3Optimizer {
        +get_optimized_instruction() minsn_t
    }
    
    class EarlyOptimizer {
        +get_optimized_instruction() minsn_t
    }
    
    class PeepholeOptimizer {
        +get_optimized_instruction() minsn_t
    }
    
    class InstructionAnalyzer {
        +analyze(mblock_t, minsn_t)
    }
    
    optinsn_t <|-- InstructionOptimizerManager
    InstructionOptimizerManager --> InstructionVisitorManager : uses
    InstructionOptimizerManager --> InstructionOptimizer : manages
    InstructionOptimizer <|-- PatternOptimizer
    InstructionOptimizer <|-- ChainOptimizer
    InstructionOptimizer <|-- Z3Optimizer
    InstructionOptimizer <|-- EarlyOptimizer
    InstructionOptimizer <|-- PeepholeOptimizer
    InstructionOptimizer <|-- InstructionAnalyzer
```

**Sources:** [src/d810/hexrays/hexrays_hooks.py:68-120](), [src/d810/optimizers/microcode/instructions/handler.py:150-234]()

### Optimizer Initialization and Registration

The `InstructionOptimizerManager` initializes all optimizer types during construction and registers them in a specific order.

```mermaid
sequenceDiagram
    participant D810State
    participant Manager as InstructionOptimizerManager
    participant Registry as InstructionOptimizer Registry
    
    D810State->>Manager: __init__(log_dir)
    Manager->>Manager: create InstructionVisitorManager
    
    Note over Manager: Initialize optimizer types
    Manager->>Registry: get("ChainOptimizer")
    Registry-->>Manager: ChainOptimizer class
    Manager->>Registry: get("EarlyOptimizer")
    Registry-->>Manager: EarlyOptimizer class
    Manager->>Registry: get("InstructionAnalyzer")
    Registry-->>Manager: InstructionAnalyzer class
    Manager->>Registry: get("PatternOptimizer")
    Registry-->>Manager: PatternOptimizer class
    Manager->>Registry: get("PeepholeOptimizer")
    Registry-->>Manager: PeepholeOptimizer class
    Manager->>Registry: get("Z3Optimizer")
    Registry-->>Manager: Z3Optimizer class
    
    Note over Manager: Create and register optimizers
    Manager->>Manager: add_optimizer(PatternOptimizer)
    Manager->>Manager: add_optimizer(ChainOptimizer)
    Manager->>Manager: add_optimizer(Z3Optimizer)
    Manager->>Manager: add_optimizer(EarlyOptimizer)
    Manager->>Manager: add_optimizer(PeepholeOptimizer)
    Manager->>Manager: analyzer = InstructionAnalyzer
```

**Sources:** [src/d810/hexrays/hexrays_hooks.py:82-119]()

## Optimizer Types

The instruction optimization system uses five specialized optimizer types, each with a distinct purpose and operating at specific maturity levels.

### Optimizer Type Summary

| Optimizer Type | Purpose | Default Maturities | Rule Base Class |
|---------------|---------|-------------------|-----------------|
| **PatternOptimizer** | Signature-based pattern matching for complex expression simplification | PREOPTIMIZED, LOCOPT, CALLS, GLBOPT1 | `PatternMatchingRule` |
| **ChainOptimizer** | Sequential application of chained transformations | PREOPTIMIZED, LOCOPT, CALLS, GLBOPT1 | `ChainOptimizationRule` |
| **Z3Optimizer** | SMT solver-based symbolic equivalence checking | LOCOPT, CALLS, GLBOPT1 | `Z3OptimizationRule` |
| **EarlyOptimizer** | Very early-stage transformations before Hex-Rays optimizations | GENERATED, PREOPTIMIZED | `EarlyRule` |
| **PeepholeOptimizer** | Local peephole pattern simplifications | LOCOPT, CALLS, GLBOPT1, GLBOPT2 | `PeepholeSimplificationRule` |
| **InstructionAnalyzer** | Analysis-only pass (no transformations) | PREOPTIMIZED, LOCOPT, CALLS, GLBOPT1 | `InstructionAnalysisRule` |

**Sources:** [src/d810/hexrays/hexrays_hooks.py:30-50](), [src/d810/hexrays/hexrays_hooks.py:98-119]()

### PatternOptimizer

The `PatternOptimizer` uses a hierarchical signature-based storage system (`PatternStorage`) to efficiently match complex AST patterns against microcode instructions. It converts each instruction to an AST representation and searches for matching patterns in a depth-indexed tree.

**Key characteristics:**
- Most sophisticated pattern matching system.
- Uses AST conversion for all instructions.
- Hierarchical pattern storage for fast lookup.
- Supports pattern fuzzing to generate equivalent forms.
- Operates at: `MMAT_PREOPTIMIZED`, `MMAT_LOCOPT`, `MMAT_CALLS`, `MMAT_GLBOPT1`.

For detailed information about the pattern matching algorithm, see [Pattern Matching System](#4.3).

**Sources:** [src/d810/optimizers/microcode/instructions/handler.py:39-145]()

### PeepholeOptimizer

The `PeepholeOptimizer` applies local, context-free simplifications to individual instructions. Peephole rules directly examine the instruction and its operands without necessarily converting to AST.

**Example peephole rules:**
- **Read-only data folding**: Replaces loads from provably read-only segments (e.g., `.rodata`) with immediate `ldc` instructions [src/d810/optimizers/microcode/instructions/peephole/fold_readonlydata.py:114-126]().
- **Constant Call Result Folding**: Collapses helper calls (like rotates) whose results can be pre-calculated into constants [src/d810/optimizers/microcode/instructions/peephole/constant_call.py:32-37]().
- **Transparent Call Unwrap**: Removes helper calls that simply wrap another micro-instruction [src/d810/optimizers/microcode/instructions/peephole/normalise_helpers.py:31-44]().

**Key characteristics:**
- Lightweight, pattern-specific checks.
- Runs at later maturity levels including `GLBOPT2`.
- Operates at: `MMAT_LOCOPT`, `MMAT_CALLS`, `MMAT_GLBOPT1`, `MMAT_GLBOPT2`.

See [Peephole Optimization Rules](#4.4) for examples and implementation details.

**Sources:** [src/d810/hexrays/hexrays_hooks.py:44-49](), [src/d810/optimizers/microcode/instructions/peephole/fold_readonlydata.py:135-140]()

### EarlyOptimizer

The `EarlyOptimizer` runs at the earliest maturity levels (`MMAT_GENERATED`, `MMAT_PREOPTIMIZED`), before Hex-Rays has applied its own optimizations. This allows D810 to normalize or prepare microcode for subsequent analysis.

**Typical use cases:**
- Patching memory reads from specific global ranges to zero [src/d810/optimizers/microcode/instructions/early/mem_read.py:15-22]().
- Replacing address-of operations in read-only segments with immediate values [src/d810/optimizers/microcode/instructions/early/mem_read.py:129-132]().

**Key characteristics:**
- Runs before most Hex-Rays optimizations.
- Operates at: `MMAT_GENERATED`, `MMAT_PREOPTIMIZED`.

**Sources:** [src/d810/hexrays/hexrays_hooks.py:43](), [src/d810/optimizers/microcode/instructions/early/mem_read.py:87-88]()

### Z3Optimizer and ChainOptimizer

The `Z3Optimizer` and `ChainOptimizer` are specialized optimizer types that extend the base `InstructionOptimizer` class:

- **Z3Optimizer**: Uses the Z3 SMT solver to prove symbolic equivalence between expressions. See [Z3 Symbolic Analysis](#5.3) for details.
- **ChainOptimizer**: Applies sequences of transformations that build on each other within a single optimization pass.

**Sources:** [src/d810/hexrays/hexrays_hooks.py:82-108]()

## Maturity-Based Execution

Hex-Rays decompilation progresses through multiple maturity levels. D810's instruction-level optimizers execute at specific maturity levels based on their purpose and the state of the microcode.

### Maturity Level Execution Strategy

```mermaid
graph LR
    subgraph "MMAT_GENERATED"
        GEN["EarlyOptimizer<br/>Inline helpers<br/>Normalize patterns"]
    end
    
    subgraph "MMAT_PREOPTIMIZED"
        PREOPT_E["EarlyOptimizer"]
        PREOPT_P["PatternOptimizer"]
        PREOPT_C["ChainOptimizer"]
    end
    
    subgraph "MMAT_LOCOPT"
        LOC_PAT["PatternOptimizer<br/>Complex patterns"]
        LOC_CHAIN["ChainOptimizer"]
        LOC_Z3["Z3Optimizer<br/>Symbolic checks"]
        LOC_PEEP["PeepholeOptimizer<br/>Local simplifications"]
    end
    
    subgraph "MMAT_CALLS"
        CALLS_PAT["PatternOptimizer"]
        CALLS_CHAIN["ChainOptimizer"]
        CALLS_Z3["Z3Optimizer"]
        CALLS_PEEP["PeepholeOptimizer"]
    end
    
    subgraph "MMAT_GLBOPT1"
        GLB1_PAT["PatternOptimizer"]
        GLB1_CHAIN["ChainOptimizer"]
        GLB1_Z3["Z3Optimizer"]
        GLB1_PEEP["PeepholeOptimizer"]
    end
    
    subgraph "MMAT_GLBOPT2"
        GLB2_PEEP["PeepholeOptimizer<br/>Final cleanup"]
    end
    
    GEN --> PREOPT_E --> LOC_PAT --> CALLS_PAT --> GLB1_PAT --> GLB2_PEEP
```

**Default Maturity Configurations:**

| Constant | Value | Optimizer Types |
|----------|-------|-----------------|
| `DEFAULT_OPTIMIZATION_PATTERN_MATURITIES` | `[PREOPTIMIZED, LOCOPT, CALLS, GLBOPT1]` | PatternOptimizer |
| `DEFAULT_OPTIMIZATION_CHAIN_MATURITIES` | `[PREOPTIMIZED, LOCOPT, CALLS, GLBOPT1]` | ChainOptimizer |
| `DEFAULT_OPTIMIZATION_Z3_MATURITIES` | `[LOCOPT, CALLS, GLBOPT1]` | Z3Optimizer |
| `DEFAULT_OPTIMIZATION_EARLY_MATURITIES` | `[GENERATED, PREOPTIMIZED]` | EarlyOptimizer |
| `DEFAULT_OPTIMIZATION_PEEPHOLE_MATURITIES` | `[LOCOPT, CALLS, GLBOPT1, GLBOPT2]` | PeepholeOptimizer |

**Sources:** [src/d810/hexrays/hexrays_hooks.py:30-50](), [src/d810/optimizers/microcode/handler.py:24-30]()

## Optimization Pipeline

When Hex-Rays invokes the instruction optimization callback, the `InstructionOptimizerManager.func()` method orchestrates the optimization process.

### Single Instruction Optimization Flow

```mermaid
flowchart TD
    START["Hex-Rays calls<br/>func(blk, ins)"] --> LOG["log_info_on_input()<br/>Track maturity"]
    LOG --> TRY_TOP["Try optimize()<br/>at top level"]
    
    TRY_TOP --> CHECK_OPT{"Optimization<br/>performed?"}
    CHECK_OPT -->|Yes| SWAP["ins.swap(new_ins)<br/>Replace instruction"]
    CHECK_OPT -->|No| VISIT["ins.for_all_insns()<br/>Visit sub-instructions"]
    
    VISIT --> CHECK_SUB{"Sub-instruction<br/>optimized?"}
    CHECK_SUB -->|Yes| SOLO
    CHECK_SUB -->|No| DONE
    
    SWAP --> SOLO["ins.optimize_solo()<br/>Run Hex-Rays optimizer"]
    SOLO --> MARK["blk.mark_lists_dirty()<br/>Invalidate caches"]
    MARK --> VERIFY["safe_verify()<br/>Check CFG validity"]
    VERIFY --> DONE["Return true"]
    
    style START fill:#e1f5ff
    style SWAP fill:#ffe1e1
    style DONE fill:#e1ffe1
```

**Sources:** [src/d810/hexrays/hexrays_hooks.py:131-161]()

### Optimize Method: Trying Each Optimizer

The `optimize()` method iterates through all registered optimizers in order, stopping at the first successful match.

```mermaid
sequenceDiagram
    participant Manager as InstructionOptimizerManager
    participant Pattern as PatternOptimizer
    participant Chain as ChainOptimizer
    participant Z3 as Z3Optimizer
    participant Early as EarlyOptimizer
    participant Peephole as PeepholeOptimizer
    
    Manager->>Manager: optimize(blk, ins)
    
    loop for each optimizer in order
        Manager->>Pattern: get_optimized_instruction(blk, ins)
        alt maturity mismatch
            Pattern-->>Manager: None
        else
            Pattern->>Pattern: Try to match and transform
            alt match found
                Pattern-->>Manager: new_ins
                Manager->>Manager: ins.swap(new_ins)
                Manager-->>Manager: return True
            else
                Pattern-->>Manager: None
            end
        end
    end
```

**Sources:** [src/d810/hexrays/hexrays_hooks.py:211-246](), [src/d810/optimizers/microcode/instructions/handler.py:187-234]()

## Rule Management

Rules are added to the `InstructionOptimizerManager`, which distributes them to appropriate optimizer types based on their base class.

### Rule Type Filtering

Each `InstructionOptimizer` subclass declares which rule types it accepts via the `RULE_CLASSES` attribute.

| Optimizer | RULE_CLASSES | Description |
|-----------|-------------|-------------|
| `PatternOptimizer` | `[PatternMatchingRule]` | Signature-based matching |
| `PeepholeOptimizer` | `[PeepholeSimplificationRule]` | Local instruction simplifications |
| `EarlyOptimizer` | `[EarlyRule]` | Normalization before Hex-Rays passes |

**Sources:** [src/d810/optimizers/microcode/instructions/handler.py:151](), [src/d810/optimizers/microcode/instructions/peephole/handler.py:15](), [src/d810/optimizers/microcode/instructions/early/handler.py:11]()

### Usage Statistics Tracking

The system uses a centralized `OptimizationStatistics` object to track how many times each rule is used [src/d810/optimizers/microcode/instructions/handler.py:162]().

1. **Reset**: Called at the start of each function decompilation via `InstructionOptimizerManager.reset_rule_usage_statistic()`.
2. **Update**: Incremented when `get_optimized_instruction` succeeds.
3. **Report**: Statistics are logged when the decompilation session finishes.

**Sources:** [src/d810/hexrays/hexrays_hooks.py:163-178](), [src/d810/optimizers/microcode/instructions/handler.py:150-163]()

## Summary

The instruction-level optimization system provides a flexible, maturity-aware framework for transforming individual microcode instructions.

**Key Components:**
- **InstructionOptimizerManager**: Central orchestrator extending `optinsn_t`.
- **Specialized Optimizers**: Pattern, Chain, Z3, Early, Peephole.
- **Maturity Gates**: Rules only run when microcode is in a compatible state.
- **Recursive Visitor**: `InstructionVisitorManager` ensures nested expressions are optimized.
- **Validation**: Uses `safe_verify` and `optimize_solo` to maintain microcode integrity.

**Sources:** [src/d810/hexrays/hexrays_hooks.py:68-120](), [src/d810/optimizers/microcode/instructions/handler.py:150-234]()

---

# Page: Block-Level Optimization

# Block-Level Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/d810/expr/emulator.py](src/d810/expr/emulator.py)
- [src/d810/hexrays/arch_utils.py](src/d810/hexrays/arch_utils.py)
- [src/d810/hexrays/ida_utils.py](src/d810/hexrays/ida_utils.py)
- [src/d810/optimizers/__init__.py](src/d810/optimizers/__init__.py)
- [src/d810/optimizers/core.py](src/d810/optimizers/core.py)
- [src/d810/optimizers/extensions.py](src/d810/optimizers/extensions.py)
- [src/d810/optimizers/microcode/flow/constant_prop/_fast_dataflow.py](src/d810/optimizers/microcode/flow/constant_prop/_fast_dataflow.py)
- [src/d810/optimizers/microcode/flow/constant_prop/global_const_inline.py](src/d810/optimizers/microcode/flow/constant_prop/global_const_inline.py)
- [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py](src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py)
- [src/d810/optimizers/microcode/flow/handler.py](src/d810/optimizers/microcode/flow/handler.py)
- [src/d810/optimizers/microcode/flow/jumps/handler.py](src/d810/optimizers/microcode/flow/jumps/handler.py)
- [src/d810/optimizers/microcode/flow/jumps/indirect_branch.py](src/d810/optimizers/microcode/flow/jumps/indirect_branch.py)
- [src/d810/optimizers/microcode/flow/jumps/indirect_call.py](src/d810/optimizers/microcode/flow/jumps/indirect_call.py)
- [src/d810/optimizers/microcode/flow/loops/__init__.py](src/d810/optimizers/microcode/flow/loops/__init__.py)
- [src/d810/optimizers/microcode/handler.py](src/d810/optimizers/microcode/handler.py)
- [src/d810/optimizers/microcode/instructions/early/mem_read.py](src/d810/optimizers/microcode/instructions/early/mem_read.py)
- [src/d810/optimizers/microcode/instructions/handler.py](src/d810/optimizers/microcode/instructions/handler.py)
- [src/d810/optimizers/microcode/instructions/peephole/fold_readonlydata.py](src/d810/optimizers/microcode/instructions/peephole/fold_readonlydata.py)
- [src/d810/optimizers/microcode/instructions/peephole/local_const_propagation.py](src/d810/optimizers/microcode/instructions/peephole/local_const_propagation.py)
- [tests/system/runtime/optimizers/microcode/flow/test_global_const_inline.py](tests/system/runtime/optimizers/microcode/flow/test_global_const_inline.py)
- [tests/system/runtime/test_optimizer_prefiltering.py](tests/system/runtime/test_optimizer_prefiltering.py)

</details>



## Purpose and Scope

This page documents the block-level optimization subsystem in D810-ng, which operates on entire basic blocks and control flow graphs (CFGs) rather than individual instructions. Block-level optimizations perform whole-function analyses such as dataflow analysis, constant propagation across blocks, and control flow restructuring. This is distinct from instruction-level optimization ([Instruction-Level Optimization](4.1)), which rewrites individual microcode instructions.

For implementation details of specific block-level techniques, see:
- [Constant Propagation](5.1) - Function-wide dataflow analysis for stack variables
- [Control Flow Unflattening](5.2) - Dispatcher-based CFG recovery
- [CFG Utilities](5.5) - Low-level CFG manipulation primitives

For the theoretical foundation of dataflow analysis and emulation, see:
- [Microcode Emulation](5.4) - Symbolic execution of microcode instructions

---

## Architecture Overview

Block-level optimization in D810 is managed by the `BlockOptimizerManager` class, which implements Hex-Rays' `optblock_t` interface. Unlike instruction optimizers that operate at the single-instruction granularity, block optimizers can examine and modify entire basic blocks, successor/predecessor relationships, and the overall control flow structure.

### BlockOptimizerManager vs InstructionOptimizerManager

| Aspect | BlockOptimizerManager | InstructionOptimizerManager |
|--------|----------------------|----------------------------|
| **Base Class** | `optblock_t` | `optinsn_t` |
| **Granularity** | Basic block (`mblock_t`) | Single instruction (`minsn_t`) |
| **Typical Use Cases** | Dataflow analysis, CFG restructuring | Pattern matching, constant folding |
| **Access to CFG** | Full CFG visibility | Limited to current block |
| **Rule Type** | `FlowOptimizationRule` | `InstructionOptimizationRule` |
| **Maturity Levels** | Configurable, often `MMAT_CALLS`+ | Multiple stages |

**Diagram: Block-Level vs Instruction-Level Architecture**

```mermaid
graph TB
    subgraph HexRays["Hex-Rays Decompiler Hooks"]
        OPTBLOCK["optblock_t<br/>(per-block callback)"]
        OPTINSN["optinsn_t<br/>(per-instruction callback)"]
    end
    
    subgraph D810Managers["D810 Optimizer Managers"]
        BLKMGR["BlockOptimizerManager"]
        INSMGR["InstructionOptimizerManager"]
    end
    
    subgraph RuleBases["Rule Base Classes"]
        FLOWRULE["FlowOptimizationRule"]
        INSRULE["InstructionOptimizationRule"]
    end
    
    subgraph ConcreteRules["Concrete Rule Implementations"]
        CONSTPROP["StackVariableConstantPropagationRule"]
        UNFLATTEN["IndirectBranchResolver"]
        PATTERN["GenericPatternRule"]
        PEEPHOLE["PeepholeSimplificationRule"]
    end
    
    OPTBLOCK -->|"implements"| BLKMGR
    OPTINSN -->|"implements"| INSMGR
    
    BLKMGR -->|"contains set of"| FLOWRULE
    INSMGR -->|"contains list of"| INSRULE
    
    FLOWRULE -->|"subclassed by"| CONSTPROP
    FLOWRULE -->|"subclassed by"| UNFLATTEN
    INSRULE -->|"subclassed by"| PATTERN
    INSRULE -->|"subclassed by"| PEEPHOLE
```
Sources: [src/d810/optimizers/microcode/flow/handler.py:31-31](), [src/d810/optimizers/microcode/instructions/handler.py:21-21](), [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py:36-36]()

---

## BlockOptimizerManager and Rule Priorities

The manager handles rules inheriting from `FlowOptimizationRule`. Unlike instruction rules which are often applied in a fixed order, flow rules use a `priority` system to ensure complex transformations (like unflattening) happen after prerequisite analyses (like constant propagation).

### Flow Rule Priorities
The `FlowRulePriority` enum defines standard gates:
*   `PREPARE_CONSTANTS` (500): Early rules that feed data into later ones.
*   `UNFLATTEN` (300): Complex CFG reconstruction.
*   `CLEANUP_JUMPS` (200): Post-transformation branch simplification.

Sources: [src/d810/optimizers/microcode/flow/handler.py:21-29]()

### CFG Modification Safety
Flow rules must declare their safety regarding direct CFG modifications. Rules using the `DeferredGraphModifier` are generally safe at any maturity, while rules performing direct `mblock_t` manipulation must declare `SAFE_MATURITIES`.

Sources: [src/d810/optimizers/microcode/flow/handler.py:34-57]()

---

## Constant Propagation: A Case Study

The `StackVariableConstantPropagationRule` is a primary block-level optimization. It performs whole-function dataflow analysis to identify stack variables that hold constant values along all execution paths.

### Performance Optimization (Cython)
To handle large functions, the rule supports a Cython-accelerated fast path. It attempts to import `_fast_dataflow` and uses `cy_run_full_pass` for high-performance propagation. If unavailable, it falls back to a pure-Python `_slow_run_on_function`.

Sources: [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py:155-185](), [src/d810/optimizers/microcode/flow/constant_prop/_fast_dataflow.py:4-12]()

### Dataflow Analysis Logic
The rule implements classic forward dataflow (GEN/KILL) for stack variables. It specifically tracks opcodes that are safe for folding, such as `m_mov`, `m_add`, `m_xor`, and various `setcc` instructions.

**Diagram: Stack Constant Propagation Data Flow**

```mermaid
flowchart TD
    subgraph Analysis["_run_dataflow (Phase A)"]
        GEN["Identify GEN: Constant assignments to stack vars"]
        KILL["Identify KILL: Non-constant writes to stack vars"]
        MEET["Meet Operator: Intersection of constants at merge points"]
    end
    
    subgraph Rewriting["_run_on_function (Phase B)"]
        CY["_fast_dataflow.cy_run_full_pass"]
        PY["_slow_run_on_function"]
        VERIFY["safe_verify(mba, 'rewriting')"]
    end

    Analysis -->|"Fixed-point reached"| Rewriting
    Rewriting -->|"Success"| VERIFY
```
Sources: [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py:50-92](), [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py:187-200]()

---

## Indirect Call and Branch Resolution

D810 includes advanced flow rules for resolving obfuscated control flow targets.

### IndirectCallResolver
This rule scans for `m_icall` or `m_call` with computed targets. It uses strategies like:
1.  Tracing `m_ldx` to global tables.
2.  Detecting `add(base, mul(index, 8))` patterns.
3.  Validating resolved targets against code flags.

Sources: [src/d810/optimizers/microcode/flow/jumps/indirect_call.py:10-38](), [src/d810/optimizers/microcode/flow/jumps/indirect_call.py:140-160]()

### IndirectBranchResolver
Similar to call resolution, this rule targets `m_ijmp`. It analyzes jump table encodings (XOR, ADD, OFFSET) and converts resolved targets to `m_goto`.

Sources: [src/d810/optimizers/microcode/flow/jumps/indirect_branch.py:82-104](), [src/d810/optimizers/microcode/flow/jumps/indirect_branch.py:132-152]()

---

## Global Constant Inlining

The `GlobalConstantInliner` rule complements instruction-level peepholes. It targets `mop_v` (global variable) operands in `m_mov` and `m_ldx` instructions that reference read-only segments like `.rodata` or `.rdata`.

### Validation Logic
A global is considered constant if:
1.  It resides in a known read-only section (e.g., `__const`, `.rodata`).
2.  It resides in a writable section (e.g., `.data`) but has no write cross-references (`dr_W`).
3.  The value does not "look like a pointer" (to avoid inlining addresses that might change due to ASLR).

Sources: [src/d810/optimizers/microcode/flow/constant_prop/global_const_inline.py:44-60](), [src/d810/optimizers/microcode/flow/constant_prop/global_const_inline.py:167-197]()

---

## Microcode Emulation in Flow Rules

The `MicroCodeInterpreter` provides the execution engine for rules that need to resolve complex computed values, such as indirect jump targets.

### Synthetic Value Caching
The `SyntheticCallReturnCache` provides stable, synthetic return values for calls. This allows the emulator to propagate "symbolic" values through pointer chains while maintaining provenance tracking. It uses a high-tagged sentinel (default `0xD810000000000000`) to distinguish synthetic values from real memory addresses.

Sources: [src/d810/expr/emulator.py:88-103](), [src/d810/expr/emulator.py:188-207]()

**Diagram: Emulation Environment and Flow**

```mermaid
graph LR
    subgraph Engine["MicroCodeInterpreter"]
        EVAL["eval_instruction"]
        FETCH["fetch_idb_value"]
    end
    
    subgraph State["MicroCodeEnvironment"]
        ENV["Operand Values"]
        CACHE["SyntheticCallReturnCache"]
    end
    
    EVAL -->|"Reads"| ENV
    EVAL -->|"Uses"| CACHE
    EVAL -->|"IDB Access"| FETCH
    CACHE -->|"Provenance"| ENV
```
Sources: [src/d810/expr/emulator.py:59-84](), [src/d810/expr/emulator.py:132-150]()

---

## Summary of Key Flow Entities

| Entity | File | Role |
|--------|------|------|
| `FlowOptimizationRule` | [src/d810/optimizers/microcode/flow/handler.py:31-31]() | Base class for block/CFG level rules. |
| `StackVariableConstantPropagationRule` | [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py:36-36]() | Function-wide dataflow for stack constants. |
| `IndirectCallResolver` | [src/d810/optimizers/microcode/flow/jumps/indirect_call.py:89-89]() | Resolves computed calls via table analysis. |
| `IndirectBranchResolver` | [src/d810/optimizers/microcode/flow/jumps/indirect_branch.py:82-82]() | Resolves `m_ijmp` targets. |
| `GlobalConstantInliner` | [src/d810/optimizers/microcode/flow/constant_prop/global_const_inline.py:63-63]() | Inlines `.rodata` values. |
| `MicroCodeInterpreter` | [src/d810/expr/emulator.py:56-56]() | Core evaluation engine for symbolic resolution. |

Sources: [src/d810/optimizers/microcode/flow/handler.py:31-31](), [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py:36-36](), [src/d810/optimizers/microcode/flow/jumps/indirect_call.py:89-89](), [src/d810/optimizers/microcode/flow/jumps/indirect_branch.py:82-82](), [src/d810/optimizers/microcode/flow/constant_prop/global_const_inline.py:63-63]()

---

# Page: Pattern Matching System

# Pattern Matching System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/d810/expr/ast.py](src/d810/expr/ast.py)
- [src/d810/expr/p_ast.py](src/d810/expr/p_ast.py)
- [src/d810/expr/z3_utils.py](src/d810/expr/z3_utils.py)
- [src/d810/mba/backends/ida.py](src/d810/mba/backends/ida.py)
- [src/d810/optimizers/microcode/instructions/pattern_matching/engine.py](src/d810/optimizers/microcode/instructions/pattern_matching/engine.py)
- [src/d810/optimizers/microcode/instructions/pattern_matching/handler.py](src/d810/optimizers/microcode/instructions/pattern_matching/handler.py)
- [src/d810/optimizers/microcode/instructions/pattern_matching/pattern_speedups.py](src/d810/optimizers/microcode/instructions/pattern_matching/pattern_speedups.py)
- [src/d810/speedups/expr/c_ast.pyx](src/d810/speedups/expr/c_ast.pyx)
- [src/d810/speedups/optimizers/c_pattern_match.pyx](src/d810/speedups/optimizers/c_pattern_match.pyx)
- [tests/system/runtime/conftest.py](tests/system/runtime/conftest.py)
- [tests/system/runtime/test_bindings_proxy.py](tests/system/runtime/test_bindings_proxy.py)
- [tests/system/runtime/test_deferred_modifier.py](tests/system/runtime/test_deferred_modifier.py)
- [tests/system/runtime/test_nomut_matching.py](tests/system/runtime/test_nomut_matching.py)
- [tests/unit/test_pattern_engine_dispatcher.py](tests/unit/test_pattern_engine_dispatcher.py)
- [tests/unit/test_pattern_storage_switchover.py](tests/unit/test_pattern_storage_switchover.py)

</details>



## Purpose and Scope

The Pattern Matching System provides signature-based structural pattern recognition and replacement for microcode instructions. This system converts Hex-Rays microcode instructions into AST representations, indexes them hierarchically by structural signatures, and efficiently matches them against predefined patterns to apply simplification rules. It supports high-performance matching through an optional Cython-accelerated engine and a hierarchical lookup structure.

For emulation-based analysis, see [Microcode Emulation](5.4). For dataflow-based optimizations, see [Constant Propagation](5.1). For simple arithmetic simplifications, see [Peephole Optimization Rules](4.4).

**Sources:** [src/d810/optimizers/microcode/instructions/pattern_matching/handler.py:1-40](), [src/d810/optimizers/microcode/instructions/pattern_matching/engine.py:1-18]()

---

## System Overview

The pattern matching system operates in three phases:

1. **Registration Phase**: Rules define patterns as AST trees, which are fuzzed into equivalent variations and stored in `PatternStorage` or `OpcodeIndexedStorage` using hierarchical depth signatures or opcode-indexed fingerprints as keys.
2. **Lookup Phase**: During optimization, microcode instructions are converted to AST. Their structural features (signatures or fingerprints) are used to quickly retrieve candidate matching patterns.
3. **Match & Replace Phase**: Each candidate pattern is tested against the instruction AST. The system uses either a standard mutating match or a high-performance non-mutating match (`match_pattern_nomut`) to verify structural equality and variable bindings.

```mermaid
flowchart TD
    subgraph Registration["Registration Phase (Plugin Load)"]
        RULE["PatternMatchingRule"]
        FUZZ["ast_generator<br/>Pattern Fuzzing"]
        STORE["OpcodeIndexedStorage<br/>(or PatternStorage)"]
        
        RULE -->|"PATTERN property"| FUZZ
        FUZZ -->|"variations"| STORE
    end
    
    subgraph Runtime["Runtime Phase (Per Instruction)"]
        MINS["minsn_t<br/>Microcode Instruction"]
        AST["minsn_to_ast<br/>Convert to AST"]
        FP["compute_fingerprint<br/>Generate Fingerprint"]
        LOOKUP["OpcodeIndexedStorage.get_candidates"]
        CANDIDATES["List of RulePatternEntry"]
        
        MINS -->|"convert"| AST
        AST -->|"extract"| FP
        FP -->|"query"| LOOKUP
        LOOKUP -->|"retrieve"| CANDIDATES
    end
    
    subgraph Matching["Match & Replace Phase"]
        NOMUT["match_pattern_nomut<br/>Non-mutating Match"]
        VALID["check_candidate"]
        REPL["get_replacement"]
        NEWINS["New minsn_t"]
        
        CANDIDATES -->|"for each"| NOMUT
        NOMUT -->|"if match"| VALID
        VALID -->|"if valid"| REPL
        REPL -->|"creates"| NEWINS
    end
    
    STORE -.->|"indexed lookup"| LOOKUP
    
    style Registration fill:#f9f9f9
    style Runtime fill:#f0f0f0
    style Matching fill:#e8e8e8
```

**Sources:** [src/d810/optimizers/microcode/instructions/pattern_matching/handler.py:237-326](), [src/d810/optimizers/microcode/instructions/pattern_matching/engine.py:36-60](), [src/d810/optimizers/microcode/instructions/pattern_matching/pattern_speedups.py:177-205]()

---

## Core Components

### PatternMatchingRule

`PatternMatchingRule` is the base class for defining pattern-based optimization rules. Subclasses implement `PATTERN` and `REPLACEMENT_PATTERN` using the AST DSL.

| Property | Type | Purpose |
|----------|------|---------|
| `PATTERN` | `AstNode` | Abstract property returning the pattern AST to match against instructions. [line 79]() |
| `REPLACEMENT_PATTERN` | `AstNode` | Abstract property returning the simplified replacement AST. [line 84]() |
| `FUZZ_PATTERN` | `bool` | Flag controlling whether to generate equivalent pattern variations (default: `True`). [line 59]() |

**Key Methods:**
- **`check_pattern_and_replace(candidate_pattern, test_ast)`**: Standard matching path that uses `check_pattern_and_copy_mops` to bind operands to the pattern tree. [line 98-125]()
- **`check_candidate(candidate)`**: Hook for additional validation after structural matching (e.g., checking constant values). [line 127-128]()

**Sources:** [src/d810/optimizers/microcode/instructions/pattern_matching/handler.py:57-132]()

### High-Performance Matching Engine

The system features a dual-backend engine (`engine.py`) that selects between pure Python and Cython implementations based on availability and configuration (`D810_NO_CYTHON`).

```mermaid
classDiagram
    class OpcodeIndexedStorage {
        +add_pattern(pattern, rule)
        +get_candidates(ast_node) List
    }
    class MatchBindings {
        +names: list
        +mops: list
        +reset()
        +to_dict() dict
    }
    class PatternFingerprint {
        +opcode_hash: uint64
        +depth: uint16
        +node_count: uint16
        +compatible_with(other) bool
    }
    
    OpcodeIndexedStorage ..> PatternFingerprint : uses for rejection
    MatchBindings <.. match_pattern_nomut : populates
```

#### Pattern Fingerprints
`PatternFingerprint` provides O(1) structural rejection. It computes a 64-bit hash of the opcode tree and tracks node/leaf counts. If a candidate instruction's fingerprint is not `compatible_with` the pattern's fingerprint, the match is rejected instantly without tree traversal. [src/d810/optimizers/microcode/instructions/pattern_matching/pattern_speedups.py:28-106]()

#### Non-Mutating Matching
`match_pattern_nomut` performs structural matching without modifying the AST nodes. It populates a `MatchBindings` object with `MopSnapshot` instances, ensuring thread safety and preventing use-after-free issues when caching results. [src/d810/optimizers/microcode/instructions/pattern_matching/pattern_speedups.py:181-205]()

**Sources:** [src/d810/optimizers/microcode/instructions/pattern_matching/engine.py:36-60](), [src/d810/optimizers/microcode/instructions/pattern_matching/pattern_speedups.py:28-173]()

---

## Hierarchical Indexing (PatternStorage)

`PatternStorage` implements a hierarchical indexing structure based on depth signatures. This is the legacy indexing mechanism, still used when `D810_LEGACY_STORAGE=1`.

| Field | Type | Description |
|-------|------|-------------|
| `depth` | `int` | Current depth in the hierarchy (starts at 1). [line 164]() |
| `next_layer_patterns` | `dict` | Maps depth signatures (tuples) to the next `PatternStorage` layer. [line 166]() |
| `rule_resolved` | `list` | Rules fully resolved at this depth. [line 167]() |

**Signature Generation:**
Depth signatures are generated via `get_depth_signature(depth)` [src/d810/expr/p_ast.py:204-212](). They are comma-separated strings representing nodes at a specific depth:
- Specific opcodes: `"15"` (m_add), `"14"` (m_sub)
- Generic markers: `"L"` (leaf), `"C"` (constant), `"N"` (null)

**Sources:** [src/d810/optimizers/microcode/instructions/pattern_matching/handler.py:157-234](), [src/d810/expr/p_ast.py:204-212]()

---

## Pattern Fuzzing

Pattern fuzzing generates structural variations to handle mathematical properties like commutativity and associativity.

| Operation | Transformation |
|-----------|----------------|
| **Commutative** | `x + y` ⟷ `y + x` |
| **Associative** | `(x + y) + z` ⟷ `x + (y + z)` |
| **Add/Sub equivalence** | `x + (-y)` ⟷ `x - y` |

**Fuzzing Logic:**
- `ast_generator` recursively walks the AST and generates permutations for supported opcodes (add, sub, xor, or, and, mul). [src/d810/optimizers/microcode/instructions/pattern_matching/handler.py:448-518]()
- `get_all_binary_tree_representation` produces all possible groupings for associative operations. [src/d810/optimizers/microcode/instructions/pattern_matching/handler.py:357-359]()

**Sources:** [src/d810/optimizers/microcode/instructions/pattern_matching/handler.py:328-518]()

---

## Runtime Matching Process

The `PatternOptimizer` orchestrates the matching process during the Hex-Rays optimization callback.

```mermaid
sequenceDiagram
    participant IDA as Hex-Rays
    participant PO as PatternOptimizer
    participant ENG as Pattern Engine
    participant RULE as PatternMatchingRule
    
    IDA->>PO: get_optimized_instruction(blk, ins)
    PO->>PO: minsn_to_ast(ins)
    PO->>ENG: OpcodeIndexedStorage.get_candidates(ast)
    ENG-->>PO: List[RulePatternEntry]
    
    loop For each candidate
        PO->>ENG: match_pattern_nomut(pattern, ast, bindings)
        alt Match Success
            ENG-->>PO: True
            PO->>RULE: check_candidate(bindings)
            alt Valid
                PO->>RULE: get_replacement(bindings)
                RULE-->>PO: new_minsn_t
                PO-->>IDA: return new_minsn_t
            end
        end
    end
```

**Key Optimizations:**
- **Early Exit**: If no rules are configured, the optimizer returns `None` immediately. [src/d810/optimizers/microcode/instructions/pattern_matching/handler.py:274-279]()
- **Non-Mutating Hot Path**: When `D810_NOMUT_MATCHING=1`, the system uses `match_pattern_nomut` and `BindingsProxy` to avoid expensive AST cloning. [tests/system/runtime/test_nomut_matching.py:48-59]()

**Sources:** [src/d810/optimizers/microcode/instructions/pattern_matching/handler.py:237-326](), [src/d810/optimizers/microcode/instructions/pattern_matching/engine.py:36-60]()

---

## Z3 Verification Integration

For high-assurance rules, the system integrates with Z3 to verify that `PATTERN` and `REPLACEMENT_PATTERN` are semantically equivalent.

- **`ast_to_z3_expression`**: Converts an `AstNode` tree into a Z3 BitVector expression. [src/d810/expr/z3_utils.py:173-200]()
- **`z3_check_mop_equality`**: Proves equivalence between two microcode operands by checking if `Not(Pattern == Replacement)` is unsatisfiable. [src/d810/expr/z3_utils.py:49]()

This verification is used both at runtime in IDA and during CI/CD to ensure transformation correctness.

**Sources:** [src/d810/expr/z3_utils.py:1-73](), [src/d810/expr/z3_utils.py:173-200]()

---

# Page: Peephole Optimization Rules

# Peephole Optimization Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/d810/expr/emulator.py](src/d810/expr/emulator.py)
- [src/d810/hexrays/ida_utils.py](src/d810/hexrays/ida_utils.py)
- [src/d810/mba/rules/add.py](src/d810/mba/rules/add.py)
- [src/d810/mba/rules/and_.py](src/d810/mba/rules/and_.py)
- [src/d810/mba/rules/bnot.py](src/d810/mba/rules/bnot.py)
- [src/d810/mba/rules/cst.py](src/d810/mba/rules/cst.py)
- [src/d810/mba/rules/hodur.py](src/d810/mba/rules/hodur.py)
- [src/d810/mba/rules/misc.py](src/d810/mba/rules/misc.py)
- [src/d810/mba/rules/mov.py](src/d810/mba/rules/mov.py)
- [src/d810/mba/rules/mul.py](src/d810/mba/rules/mul.py)
- [src/d810/mba/rules/neg.py](src/d810/mba/rules/neg.py)
- [src/d810/mba/rules/or_.py](src/d810/mba/rules/or_.py)
- [src/d810/mba/rules/sub.py](src/d810/mba/rules/sub.py)
- [src/d810/mba/rules/xor.py](src/d810/mba/rules/xor.py)
- [src/d810/optimizers/microcode/__init__.py](src/d810/optimizers/microcode/__init__.py)
- [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py](src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py)
- [src/d810/optimizers/microcode/flow/flattening/__init__.py](src/d810/optimizers/microcode/flow/flattening/__init__.py)
- [src/d810/optimizers/microcode/flow/handler.py](src/d810/optimizers/microcode/flow/handler.py)
- [src/d810/optimizers/microcode/flow/jumps/handler.py](src/d810/optimizers/microcode/flow/jumps/handler.py)
- [src/d810/optimizers/microcode/handler.py](src/d810/optimizers/microcode/handler.py)
- [src/d810/optimizers/microcode/instructions/early/mem_read.py](src/d810/optimizers/microcode/instructions/early/mem_read.py)
- [src/d810/optimizers/microcode/instructions/handler.py](src/d810/optimizers/microcode/instructions/handler.py)
- [src/d810/optimizers/microcode/instructions/peephole/constant_call.py](src/d810/optimizers/microcode/instructions/peephole/constant_call.py)
- [src/d810/optimizers/microcode/instructions/peephole/fold_readonlydata.py](src/d810/optimizers/microcode/instructions/peephole/fold_readonlydata.py)
- [src/d810/optimizers/microcode/instructions/peephole/fold_rotatehelper.py](src/d810/optimizers/microcode/instructions/peephole/fold_rotatehelper.py)
- [src/d810/optimizers/microcode/instructions/peephole/local_const_propagation.py](src/d810/optimizers/microcode/instructions/peephole/local_const_propagation.py)
- [src/d810/optimizers/microcode/instructions/peephole/normalise_helpers.py](src/d810/optimizers/microcode/instructions/peephole/normalise_helpers.py)
- [tests/system/runtime/test_optimizer_prefiltering.py](tests/system/runtime/test_optimizer_prefiltering.py)

</details>



## Purpose and Scope

Peephole optimization rules perform simple, local transformations on individual microcode instructions to eliminate unnecessary complexity and expose constants. These rules focus on canonicalizing instruction representations, folding constant expressions, inlining helper function calls, and replacing memory loads from read-only data with immediate values.

For pattern-based structural matching and simplification of complex expressions, see [Peephole Optimization Rules](#4.4). For block-level dataflow analysis and control flow transformations, see [Block-Level Optimization](#4.2).

**Sources:**
- [src/d810/optimizers/microcode/instructions/peephole/handler.py:1-20]()
- [src/d810/optimizers/microcode/instructions/handler.py:21-26]()

---

## Overview of Peephole Optimizations

Peephole rules operate on single instructions or small instruction windows, performing transformations that:

1. **Canonicalize representations** - Convert various typed-immediate formats and helper call wrappers into standard forms.
2. **Fold constants** - Evaluate compile-time constant expressions into literal values.
3. **Inline helpers** - Replace helper function calls (e.g., `__ROL8__`, `__ROR4__`) with their computed results.
4. **Eliminate indirection** - Replace loads from read-only memory with immediate constants.

Unlike pattern matching rules that work with AST representations, peephole rules typically operate directly on `minsn_t` structures and perform simple rewrites without deep structural analysis.

### Peephole Rule Categories

| Category | Purpose | Examples |
|----------|---------|----------|
| **Normalization** | Canonicalize instruction formats | `TransparentCallUnwrapRule`, `TypedImmediateCanonicaliseRule` |
| **Constant Folding** | Evaluate constant expressions | `FoldReadonlyDataRule`, `ConstantCallResultFoldRule` |
| **Helper Inlining** | Inline compiler helper functions | `RotateHelperInlineRule` |
| **Memory Optimization** | Replace static loads with constants | `FoldReadonlyDataRule`, `SetGlobalVariablesToZero` |

**Sources:**
- [src/d810/optimizers/microcode/instructions/peephole/normalise_helpers.py:31-186]()
- [src/d810/optimizers/microcode/instructions/peephole/constant_call.py:32-163]()
- [src/d810/optimizers/microcode/instructions/peephole/fold_readonlydata.py:114-158]()
- [src/d810/optimizers/microcode/instructions/early/mem_read.py:15-64]()

---

## Integration with Optimization Pipeline

```mermaid
graph TB
    subgraph "InstructionOptimizerManager"
        MANAGER["InstructionOptimizerManager"]
        OPTIMIZER_LIST["instruction_optimizers[]"]
    end
    
    subgraph "Optimizer Types"
        PATTERN["PatternOptimizer"]
        CHAIN["ChainOptimizer"]
        Z3["Z3Optimizer"]
        EARLY["EarlyOptimizer"]
        PEEPHOLE["PeepholeOptimizer"]
    end
    
    subgraph "Peephole Rules"
        UNWRAP["TransparentCallUnwrapRule"]
        CANONICALIZE["TypedImmediateCanonicaliseRule"]
        CONST_CALL["ConstantCallResultFoldRule"]
        ROTATE["RotateHelperInlineRule"]
        READONLY["FoldReadonlyDataRule"]
    end
    
    MANAGER -->|"manages"| OPTIMIZER_LIST
    OPTIMIZER_LIST -->|"contains"| PATTERN
    OPTIMIZER_LIST -->|"contains"| CHAIN
    OPTIMIZER_LIST -->|"contains"| Z3
    OPTIMIZER_LIST -->|"contains"| EARLY
    OPTIMIZER_LIST -->|"contains"| PEEPHOLE
    
    PEEPHOLE -->|"applies"| UNWRAP
    PEEPHOLE -->|"applies"| CANONICALIZE
    PEEPHOLE -->|"applies"| CONST_CALL
    PEEPHOLE -->|"applies"| ROTATE
    PEEPHOLE -->|"applies"| READONLY
```

**Diagram: Peephole Optimizer Integration**

The `InstructionOptimizer` class serves as the container for these rules, managing their maturity levels and execution order [src/d810/optimizers/microcode/instructions/handler.py:150-185]().

### Maturity-Based Execution

Peephole rules run at specific microcode maturity stages:

- **MMAT_PREOPTIMIZED**: Early folding to enable MBA pattern recognition [src/d810/optimizers/microcode/instructions/peephole/fold_readonlydata.py:131-134]().
- **MMAT_LOCOPT**: Local optimization phase, where most helper inlining and constant folding occurs [src/d810/optimizers/microcode/instructions/peephole/constant_call.py:42-46]().
- **MMAT_CALLS**: After call analysis, when argument types and helper signatures are stable [src/d810/optimizers/microcode/instructions/peephole/fold_readonlydata.py:138]().

**Sources:**
- [src/d810/optimizers/microcode/instructions/handler.py:158-163]()
- [src/d810/optimizers/microcode/instructions/peephole/fold_readonlydata.py:131-140]()
- [src/d810/optimizers/microcode/instructions/peephole/constant_call.py:41-45]()

---

## Base Class: PeepholeSimplificationRule

All peephole rules extend `PeepholeSimplificationRule`, which provides the contract for instruction-level transformations.

```mermaid
graph TB
    BASE["InstructionOptimizationRule<br/>(abstract base)"]
    PEEPHOLE["PeepholeSimplificationRule<br/>(abstract base)"]
    
    subgraph "Concrete Rules"
        UNWRAP["TransparentCallUnwrapRule"]
        TYPED["TypedImmediateCanonicaliseRule"]
        CONSTCALL["ConstantCallResultFoldRule"]
        READONLY["FoldReadonlyDataRule"]
    end
    
    BASE -->|"extends"| PEEPHOLE
    PEEPHOLE -->|"implements"| UNWRAP
    PEEPHOLE -->|"implements"| TYPED
    PEEPHOLE -->|"implements"| CONSTCALL
    PEEPHOLE -->|"implements"| READONLY
```

**Diagram: Peephole Rule Class Hierarchy**

### Rule Contract

Each peephole rule must implement:

```python
def check_and_replace(
    self, 
    blk: ida_hexrays.mblock_t | None, 
    ins: ida_hexrays.minsn_t
) -> ida_hexrays.minsn_t | None
```

**Returns:**
- A new `minsn_t` to replace the original instruction [src/d810/optimizers/microcode/instructions/peephole/normalise_helpers.py:91-102]().
- `None` to keep the instruction unchanged [src/d810/optimizers/microcode/instructions/peephole/normalise_helpers.py:70-71]().

**Sources:**
- [src/d810/optimizers/microcode/instructions/peephole/handler.py:1-15]()
- [src/d810/optimizers/microcode/instructions/handler.py:34-37]()

---

## Normalization Rules

### TransparentCallUnwrapRule

Unwraps "transparent" helper calls that wrap another expression in their destination operand [src/d810/optimizers/microcode/instructions/peephole/normalise_helpers.py:31-42]().

**Pattern Matched:**
```
m_call  l=<helper>  r=<empty>  d=<mop_d expr>
```

**Transformation:**
Replaces the entire call instruction with the inner expression from the destination, preserving the original EA [src/d810/optimizers/microcode/instructions/peephole/normalise_helpers.py:91-102]().

**Sources:**
- [src/d810/optimizers/microcode/instructions/peephole/normalise_helpers.py:53-102]()

---

### TypedImmediateCanonicaliseRule

Converts typed immediate wrappers (`mop_f`) into plain numeric constants (`mop_n`) [src/d810/optimizers/microcode/instructions/peephole/normalise_helpers.py:105-119]().

**Patterns Handled:**
1. **m_ldc with mop_n:** Ensures the instruction is in canonical form [src/d810/optimizers/microcode/instructions/peephole/normalise_helpers.py:151-159]().
2. **Instruction operands wrapping literal in mop_f:** Normalizes operands in-place [src/d810/optimizers/microcode/instructions/peephole/normalise_helpers.py:162-186]().

**Sources:**
- [src/d810/optimizers/microcode/instructions/peephole/normalise_helpers.py:129-186]()

---

## Constant Folding Rules

### ConstantCallResultFoldRule

Folds helper calls whose *result* is already a literal into a constant [src/d810/optimizers/microcode/instructions/peephole/constant_call.py:32-37]().

**Pattern Matched:**
Specifically targets rotate helper calls (`__ROL*__`, `__ROR*__`) where the arguments can be resolved to literals [src/d810/optimizers/microcode/instructions/peephole/constant_call.py:73-82]().

**Transformation:**
1. Extracts literals using `extract_literal_from_mop` [src/d810/optimizers/microcode/instructions/peephole/constant_call.py:91]().
2. Computes the result using `rotate_helpers` [src/d810/optimizers/microcode/instructions/peephole/constant_call.py:115-130]().
3. Emits an `m_ldc` instruction with the result [src/d810/optimizers/microcode/instructions/peephole/constant_call.py:132-136]().

**Sources:**
- [src/d810/optimizers/microcode/instructions/peephole/constant_call.py:51-163]()

---

## Memory Optimization Rules

### FoldReadonlyDataRule

Replaces constant table look-ups (typically in `.rdata` or `.rodata`) with immediate loads (`ldc`) [src/d810/optimizers/microcode/instructions/peephole/fold_readonlydata.py:7-19]().

**Configuration Parameters:**
- `fold_writable_constants`: Allows folding from writable segments with no write xrefs [src/d810/optimizers/microcode/instructions/peephole/fold_readonlydata.py:119]().
- `allow_executable_readonly`: Allows folding from R+X segments (common in Mach-O) [src/d810/optimizers/microcode/instructions/peephole/fold_readonlydata.py:120]().

**Optimization Logic:**
The rule reconstructs the target address from `ldx` or `mov` instructions and verifies segment permissions via `_segment_is_read_only` [src/d810/optimizers/microcode/instructions/peephole/fold_readonlydata.py:164-180]().

**Sources:**
- [src/d810/optimizers/microcode/instructions/peephole/fold_readonlydata.py:114-160]()

### Early Memory Rules

Rules in the `early` category also perform memory folding before standard optimization passes:

- **SetGlobalVariablesToZeroIfDetectedReadOnly**: Replaces reads from read-only initialized variables with zero to defeat certain obfuscations [src/d810/optimizers/microcode/instructions/early/mem_read.py:69-126]().
- **ReplaceReadonlyAddressOfWithImmediate**: Replaces `mov &sym, dst` with an immediate address if the symbol is in a read-only segment [src/d810/optimizers/microcode/instructions/early/mem_read.py:129-183]().

**Sources:**
- [src/d810/optimizers/microcode/instructions/early/mem_read.py:15-183]()

---

## Execution Flow and Pre-filtering

D810-ng employs a three-layer pre-filtering system to ensure peephole rules run efficiently:

1. **Maturity Gate**: The `InstructionOptimizerManager` only iterates over optimizers active for the current maturity [tests/system/runtime/test_optimizer_prefiltering.py:102-141]().
2. **Optimizer Level Gate**: Individual optimizers check if the block maturity matches their requirements [tests/system/runtime/test_optimizer_prefiltering.py:47-64]().
3. **Operand Check**: Fast checks like `_has_potential_readonly_operand` prevent expensive rule processing for instructions that cannot possibly match [src/d810/optimizers/microcode/instructions/peephole/fold_readonlydata.py:101-111]().

**Sources:**
- [tests/system/runtime/test_optimizer_prefiltering.py:47-213]()
- [src/d810/optimizers/microcode/instructions/peephole/fold_readonlydata.py:101-111]()

---

# Page: Advanced Analysis Techniques

# Advanced Analysis Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/d810/expr/emulator.py](src/d810/expr/emulator.py)
- [src/d810/hexrays/cfg_utils.py](src/d810/hexrays/cfg_utils.py)
- [src/d810/hexrays/deferred_modifier.py](src/d810/hexrays/deferred_modifier.py)
- [src/d810/hexrays/ida_utils.py](src/d810/hexrays/ida_utils.py)
- [src/d810/hexrays/tracker.py](src/d810/hexrays/tracker.py)
- [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py](src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py)
- [src/d810/optimizers/microcode/flow/flattening/fix_pred_cond_jump_block.py](src/d810/optimizers/microcode/flow/flattening/fix_pred_cond_jump_block.py)
- [src/d810/optimizers/microcode/flow/flattening/generic.py](src/d810/optimizers/microcode/flow/flattening/generic.py)
- [src/d810/optimizers/microcode/flow/handler.py](src/d810/optimizers/microcode/flow/handler.py)
- [src/d810/optimizers/microcode/flow/jumps/handler.py](src/d810/optimizers/microcode/flow/jumps/handler.py)
- [src/d810/optimizers/microcode/handler.py](src/d810/optimizers/microcode/handler.py)
- [src/d810/optimizers/microcode/instructions/early/mem_read.py](src/d810/optimizers/microcode/instructions/early/mem_read.py)
- [src/d810/optimizers/microcode/instructions/handler.py](src/d810/optimizers/microcode/instructions/handler.py)
- [src/d810/optimizers/microcode/instructions/peephole/fold_readonlydata.py](src/d810/optimizers/microcode/instructions/peephole/fold_readonlydata.py)
- [src/d810/optimizers/microcode/instructions/peephole/local_const_propagation.py](src/d810/optimizers/microcode/instructions/peephole/local_const_propagation.py)
- [tests/system/runtime/test_optimizer_prefiltering.py](tests/system/runtime/test_optimizer_prefiltering.py)

</details>



## Purpose and Scope

This page provides an overview of D810-ng's sophisticated analysis capabilities that go beyond simple pattern matching. These techniques enable function-wide reasoning, symbolic execution, and complex control flow reconstruction. The advanced analysis methods covered here include:

- **Dataflow Analysis**: Forward propagation of constant values across basic blocks.
- **Symbolic Execution**: Using Z3 to reason about expression equivalence.
- **Microcode Emulation**: Simulating instruction execution to resolve dynamic values.
- **Control Flow Analysis**: Reconstructing obfuscated control flow graphs.

For implementation details of specific techniques, see:
- Constant propagation implementation: [Constant Propagation](#5.1)
- Control flow unflattening: [Control Flow Unflattening](#5.2)
- Z3 symbolic analysis: [Z3 Symbolic Analysis](#5.3)
- Microcode emulation: [Microcode Emulation](#5.4)
- CFG utilities: [CFG Utilities](#5.5)

---

## Analysis Technique Categories

D810-ng's advanced analyses fall into major categories addressing different aspects of deobfuscation:

| Category | Technique | Primary Class | Purpose |
|----------|-----------|---------------|---------|
| **Dataflow** | Constant Propagation | `StackVariableConstantPropagationRule` | Track constant values across blocks |
| **Symbolic** | Z3 Equivalence Checking | `z3_check_mop_equality` | Prove expression equivalence |
| **Symbolic** | Microcode Emulation | `MicroCodeInterpreter` | Simulate execution to resolve values |
| **Control Flow** | Dispatcher Unflattening | `GenericUnflatteningRule` | Recover original control flow |
| **Control Flow** | CFG Manipulation | `cfg_utils.py` functions | Safely modify control flow graphs |

Sources: [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py:36-40](), [src/d810/expr/emulator.py:35-56](), [src/d810/hexrays/cfg_utils.py:1-19](), [src/d810/optimizers/microcode/flow/flattening/generic.py:388-390]()

---

## Architecture Overview: Analysis Pipeline

The diagram below bridges the natural language concepts of deobfuscation to the specific code entities responsible for them.

Title: Analysis Pipeline Integration
```mermaid
graph TB
    subgraph Input["Hex-Rays Microcode"]
        MBA["mba_t<br/>Function"]
        BLK["mblock_t<br/>Basic Block"]
        INS["minsn_t<br/>Instruction"]
    end
    
    subgraph DataflowAnalysis["Dataflow Analysis Layer"]
        CPROP["StackVariableConstantPropagationRule"]
        GENSET["GEN/KILL Semantics"]
        FIXPOINT["_run_on_function fixed-point"]
    end
    
    subgraph SymbolicExecution["Symbolic Execution Layer"]
        EMULATOR["MicroCodeInterpreter"]
        ENV["MicroCodeEnvironment"]
        TRACKER["MopTracker / MopHistory"]
    end
    
    subgraph ControlFlowLayer["Control Flow Analysis"]
        CFGUTILS["cfg_utils.py"]
        UNFLATTEN["GenericUnflatteningRule"]
        DEFERRED["DeferredGraphModifier"]
    end
    
    subgraph Support["Supporting Infrastructure"]
        AST["AstNode System"]
        Z3CONV["z3_utils.py"]
        MOPMAP["MopMapping"]
    end
    
    MBA --> CPROP
    BLK --> CPROP
    INS --> EMULATOR
    
    CPROP --> GENSET
    GENSET --> FIXPOINT
    FIXPOINT --> ENV
    
    EMULATOR --> ENV
    ENV --> MOPMAP
    
    INS --> AST
    AST --> Z3CONV
    
    MBA --> CFGUTILS
    BLK --> UNFLATTEN
    UNFLATTEN --> DEFERRED
    DEFERRED --> CFGUTILS
    
    EMULATOR --> UNFLATTEN
    TRACKER --> UNFLATTEN
```

Sources: [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py:155-185](), [src/d810/expr/emulator.py:655-660](), [src/d810/hexrays/deferred_modifier.py:42-51](), [src/d810/hexrays/tracker.py:158-173]()

---

## Dataflow Analysis: Forward Constant Propagation

Dataflow analysis is implemented via `StackVariableConstantPropagationRule`, which performs function-wide propagation of stack variables that hold unique constants.

### GEN/KILL and Fixed-Point Iteration
The analysis performs a forward data-flow pass to discover constants. It uses a fixed-point iteration strategy in `_run_on_function` [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py:155-166]() to safely handle optimizations that might invalidate instruction iterators.

Title: Constant Propagation Dataflow
```mermaid
graph LR
    subgraph Logic["Transfer Function"]
        IN["IN[block] Constants"]
        GEN["GEN: mov %var, #const"]
        KILL["KILL: mop_def of %var"]
        OUT["OUT[block] Constants"]
    end

    IN --> GEN
    GEN --> KILL
    KILL --> OUT
```

- **GEN**: When an instruction assigns a constant to a stack variable [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py:7-13]().
- **KILL**: When a variable is redefined with a non-constant value.
- **Propagation**: Only specific opcodes in `ALLOW_PROPAGATION_OPCODES` are candidates for folding [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py:50-92]().

Sources: [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py:3-13](), [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py:187-195]()

---

## Control Flow Recovery

D810-ng provides specialized infrastructure for unflattening control flow, particularly targeting O-LLVM and similar obfuscators.

### Deferred Graph Modification
To prevent issues when modifying the CFG during iteration, D810-ng uses a `DeferredGraphModifier` [src/d810/hexrays/deferred_modifier.py:4-11](). This queues modifications (like `block_goto_change` or `block_convert_to_goto`) and applies them atomically after analysis.

### Dispatcher Resolution
Rules like `FixPredecessorOfConditionalJumpBlock` [src/d810/optimizers/microcode/flow/flattening/fix_pred_cond_jump_block.py:165-175]() analyze predecessors to determine if a conditional jump always takes a specific path. This uses `MopTracker` and `MopHistory` [src/d810/hexrays/tracker.py:34-45]() to trace the values of state variables back through the CFG.

Sources: [src/d810/hexrays/deferred_modifier.py:13-20](), [src/d810/optimizers/microcode/flow/flattening/generic.py:9-17](), [src/d810/optimizers/microcode/flow/flattening/fix_pred_cond_jump_block.py:1-14]()

---

## Microcode Emulation and Symbolic Analysis

### MicroCodeInterpreter
The `MicroCodeInterpreter` [src/d810/expr/emulator.py:655]() evaluates microcode instructions against a `MicroCodeEnvironment`. It handles arithmetic, bitwise operations, and control flow.

- **Synthetic Values**: `SyntheticCallReturnCache` [src/d810/expr/emulator.py:88-93]() provides stable return values for calls to enable symbolic propagation through pointer chains.
- **Read-only Folding**: `FoldReadonlyDataRule` [src/d810/optimizers/microcode/instructions/peephole/fold_readonlydata.py:114-126]() leverages segment information to replace loads from `.rodata` with immediate constants.

### Z3 Integration
D810-ng integrates Z3 to prove expression equivalence. This is primarily used in instruction-level rules to simplify complex MBA (Mixed Boolean-Arithmetic) expressions.

Sources: [src/d810/expr/emulator.py:174-185](), [src/d810/optimizers/microcode/instructions/peephole/fold_readonlydata.py:7-19](), [src/d810/expr/emulator.py:34-39]()

---

## CFG Utilities

The `cfg_utils.py` module contains critical helpers for manipulating the Microcode Block Graph (MBA).

| Function | Description |
|----------|-------------|
| `safe_verify` | Runs `mba.verify(True)` and captures diagnostic artifacts on failure [src/d810/hexrays/cfg_utils.py:133-142](). |
| `create_block` | Creates a new micro-block and handles serial assignment [src/d810/optimizers/microcode/flow/flattening/generic.py:38](). |
| `duplicate_block` | Clones an existing block for unflattening [src/d810/hexrays/tracker.py:15](). |
| `get_stack_var_name` | Returns a stable human-readable name for stack variables [src/d810/hexrays/cfg_utils.py:92-97](). |

Sources: [src/d810/hexrays/cfg_utils.py:133-152](), [src/d810/hexrays/cfg_utils.py:192-208](), [src/d810/hexrays/tracker.py:112-121]()

---

# Page: Constant Propagation

# Constant Propagation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/d810/expr/emulator.py](src/d810/expr/emulator.py)
- [src/d810/hexrays/ida_utils.py](src/d810/hexrays/ida_utils.py)
- [src/d810/optimizers/__init__.py](src/d810/optimizers/__init__.py)
- [src/d810/optimizers/core.py](src/d810/optimizers/core.py)
- [src/d810/optimizers/extensions.py](src/d810/optimizers/extensions.py)
- [src/d810/optimizers/microcode/flow/constant_prop/_fast_dataflow.py](src/d810/optimizers/microcode/flow/constant_prop/_fast_dataflow.py)
- [src/d810/optimizers/microcode/flow/constant_prop/global_const_inline.py](src/d810/optimizers/microcode/flow/constant_prop/global_const_inline.py)
- [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py](src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py)
- [src/d810/optimizers/microcode/flow/handler.py](src/d810/optimizers/microcode/flow/handler.py)
- [src/d810/optimizers/microcode/flow/jumps/handler.py](src/d810/optimizers/microcode/flow/jumps/handler.py)
- [src/d810/optimizers/microcode/flow/loops/__init__.py](src/d810/optimizers/microcode/flow/loops/__init__.py)
- [src/d810/optimizers/microcode/handler.py](src/d810/optimizers/microcode/handler.py)
- [src/d810/optimizers/microcode/instructions/early/mem_read.py](src/d810/optimizers/microcode/instructions/early/mem_read.py)
- [src/d810/optimizers/microcode/instructions/handler.py](src/d810/optimizers/microcode/instructions/handler.py)
- [src/d810/optimizers/microcode/instructions/peephole/fold_readonlydata.py](src/d810/optimizers/microcode/instructions/peephole/fold_readonlydata.py)
- [src/d810/optimizers/microcode/instructions/peephole/local_const_propagation.py](src/d810/optimizers/microcode/instructions/peephole/local_const_propagation.py)
- [tests/system/runtime/expr/test_fetch_idb_value.py](tests/system/runtime/expr/test_fetch_idb_value.py)
- [tests/system/runtime/expr/test_opaque_table_folding.py](tests/system/runtime/expr/test_opaque_table_folding.py)
- [tests/system/runtime/optimizers/microcode/flow/flattening/test_unflattener_fake_jump_real_microcode.py](tests/system/runtime/optimizers/microcode/flow/flattening/test_unflattener_fake_jump_real_microcode.py)
- [tests/system/runtime/optimizers/microcode/flow/test_global_const_inline.py](tests/system/runtime/optimizers/microcode/flow/test_global_const_inline.py)
- [tests/system/runtime/optimizers/test_dispatcher_resolve.py](tests/system/runtime/optimizers/test_dispatcher_resolve.py)
- [tests/system/runtime/optimizers_unit/test_is_never_written_var.py](tests/system/runtime/optimizers_unit/test_is_never_written_var.py)
- [tests/system/runtime/test_optimizer_prefiltering.py](tests/system/runtime/test_optimizer_prefiltering.py)

</details>



## Purpose and Scope

This page documents D810's **function-level constant propagation** system, which discovers stack variables that hold unique constant values across all control flow paths and folds those constants into the microcode. This is a sophisticated dataflow analysis implemented as a `FlowOptimizationRule` that operates globally across entire functions.

For **block-local** constant folding within single basic blocks, see [Peephole Optimization Rules](#4.4). For the emulation engine that powers value resolution, see [Microcode Emulation](#5.4). For control flow transformations that may benefit from constant propagation, see [Control Flow Unflattening](#5.2).

**Sources:** [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py:1-39]()

---

## Overview

The constant propagation pass performs a **forward dataflow analysis** to identify stack variables (and registers) that are assigned constant values which remain valid along all execution paths. Unlike simple peephole rules that operate within a single block, this implementation is **function-wide** and therefore safe at control flow merge points.

The optimization operates in two distinct phases:

1. **Phase A (Dataflow Analysis)**: Compute which constants are known at the entry of each basic block using standard GEN/KILL semantics with a meet operation that takes the intersection of predecessor states.
2. **Phase B (Rewriting)**: Iterate over each block and replace operands that reference known-constant variables with immediate constant values, using fixed-point iteration to handle destructive rewrites.

The rule activates at the **MMAT_CALLS** maturity level, after SSA names are fixed but before aggressive global optimizations potentially obscure the patterns.

**Sources:** [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py:3-13](), [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py:94-98]()

---

## System Architecture

```mermaid
graph TB
    subgraph "Hex-Rays Decompilation Pipeline"
        MBA["mba_t<br/>Function Microcode"]
        BLK["mblock_t<br/>Basic Blocks"]
        INS["minsn_t<br/>Instructions"]
        MOP["mop_t<br/>Operands"]
    end
    
    subgraph "Block Optimizer Integration"
        BLKMGR["BlockOptimizerManager"]
        FLOWRULE["FlowOptimizationRule<br/>(Base Class)"]
    end
    
    subgraph "StackVariableConstantPropagationRule"
        ENTRY["optimize(blk)"]
        RUN["_run_on_function(mba)"]
        
        subgraph "Phase A: Dataflow"
            DATAFLOW["_run_dataflow(mba)"]
            TRANSFER_BLK["_transfer_block(blk, in_map)"]
            TRANSFER_INS["_transfer_single(ins, env)"]
            MEET["_meet(pred_outs)"]
        end
        
        subgraph "Phase B: Rewriting"
            REWRITE_INS["_rewrite_instruction(ins, env)"]
            PROC_OP["_process_operand(op, consts)"]
        end
        
        subgraph "Acceleration"
            CY_PASS["_fast_dataflow.cy_run_full_pass"]
            CY_DF["_fast_dataflow.run_dataflow_cython"]
        end
    end
    
    subgraph "CFG Utilities"
        GET_NAME["get_stack_var_name(mop)"]
        EXTRACT_BASE["extract_base_and_offset(mop)"]
        VERIFY["safe_verify(mba)"]
    end
    
    MBA --> BLK
    BLK --> INS
    INS --> MOP
    
    BLKMGR -->|"calls"| FLOWRULE
    FLOWRULE -->|"implements"| ENTRY
    
    ENTRY -->|"delegates to"| RUN
    RUN -->|"Phase A"| DATAFLOW
    RUN -->|"Phase B"| REWRITE_INS
    
    RUN -.->|"optional fast path"| CY_PASS
    DATAFLOW -.->|"optional fast path"| CY_DF
    
    DATAFLOW -->|"for each block"| TRANSFER_BLK
    TRANSFER_BLK -->|"for each ins"| TRANSFER_INS
    DATAFLOW -->|"at merge points"| MEET
    
    REWRITE_INS -->|"for each operand"| PROC_OP
    
    PROC_OP -->|"name resolution"| GET_NAME
    PROC_OP -->|"address decomposition"| EXTRACT_BASE
    RUN -->|"validation"| VERIFY
    
    TRANSFER_INS -->|"updates"| CONSTMAP["ConstMap<br/>dict[str, tuple[int,int]]"]
    PROC_OP -->|"reads"| CONSTMAP
```

**Diagram: Constant Propagation System Architecture**

This diagram shows how `StackVariableConstantPropagationRule` integrates with the block optimization framework. It highlights the optional Cython acceleration layer provided by `_fast_dataflow` and the `ConstMap` type alias (`dict[str, tuple[int, int]]`) which maps variable names to (value, size) pairs.

**Sources:** [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py:36-153](), [src/d810/optimizers/microcode/flow/constant_prop/_fast_dataflow.py:4-12]()

---

## Dataflow Analysis Algorithm (Phase A)

The dataflow analysis computes **IN** and **OUT** sets for each basic block, where **IN[B]** represents the constant map valid at block B's entry, and **OUT[B]** represents the map valid at block B's exit.

### Cython Acceleration
If `cython_enabled` is set to `True` (the default if the module is available), the rule attempts to use `run_dataflow_cython` for Phase A and `cy_run_full_pass` for the entire optimization. This provides a significant speedup for large functions.

**Sources:** [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py:155-185](), [src/d810/optimizers/microcode/flow/constant_prop/_fast_dataflow.py:1-12]()

### Meet Operation (Intersection Semantics)
At control flow merge points, the **meet** operation computes the intersection of incoming constant maps, retaining only variables that have the **same** constant value along **all** predecessor paths:

```
IN[B] = meet(OUT[pred1], OUT[pred2], ..., OUT[predn])
      = { var: (val, size) | ∀ pred: OUT[pred][var] == (val, size) }
```

The implementation uses an optimized algorithm to avoid unnecessary allocations:
1. If 0 predecessors: return `{}`.
2. If 1 predecessor: return a copy of its map.
3. If multiple: iterate keys of the first map and verify they exist with the same value/size in all other predecessor maps.

**Sources:** [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py:207-242]()

---

## GEN/KILL Semantics

The transfer function `_transfer_single(ins, env)` implements dataflow semantics for each instruction:

### KILL Rules
A variable is **killed** (removed from the constant map) when:
1. **Side Effects**: The instruction has side effects (except `m_stx`, which is handled precisely). Calls generally kill all known stack constants unless they can be proven safe.
2. **Non-constant writes**: A variable is the destination of an instruction, but the value being written is not a unique constant.

### GEN Rules
A new constant is **generated** (added to the map) when the instruction is a constant assignment to a stack variable or register:
- `m_mov #const, dst` (where `dst` is `mop_S` or `mop_r`).
- `m_stx #const, dst` (where `dst` is a stack variable or a `base+offset` memory reference).

**Sources:** [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py:254-299](), [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py:378-417]()

---

## Rewriting Strategy (Phase B)

Phase B iterates over each block and applies constant folding using a **fixed-point iteration** strategy. This is necessary because the `optimize_solo` or `make_number` calls can invalidate microcode iterators.

```mermaid
graph TD
    START["_slow_run_on_function"]
    DATA["Run Phase A (Dataflow)"]
    LOOP_BLK["For each block in MBA"]
    INIT_MAP["consts = IN[blk.serial].copy()"]
    FIXED_START["Start Fixed-Point Loop"]
    SCAN["Scan instructions in block"]
    REWRITE["_rewrite_instruction(ins, consts)"]
    BRANCH{"Changed?"}
    RESTART["made_change = True<br/>Restart block scan"]
    TRANS["_transfer_single(ins, consts)"]
    END_FIXED["No more changes in block?"]
    END_BLK["Next block"]
    
    START --> DATA
    DATA --> LOOP_BLK
    LOOP_BLK --> INIT_MAP
    INIT_MAP --> FIXED_START
    FIXED_START --> SCAN
    SCAN --> REWRITE
    REWRITE --> BRANCH
    BRANCH -->|"yes"| RESTART
    BRANCH -->|"no"| TRANS
    RESTART --> FIXED_START
    TRANS --> SCAN
    SCAN --> END_FIXED
    END_FIXED --> END_BLK
```

**Diagram: Fixed-Point Rewriting Loop**

This diagram illustrates how the rewriter handles destructive changes by restarting the instruction scan within a block while maintaining the local dataflow state.

**Sources:** [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py:123-169]()

---

## Related Rules: Read-only Data Folding

While `StackVariableConstantPropagationRule` focuses on stack variables, D810 provides other rules for global constants:

### FoldReadonlyDataRule
A peephole rule that replaces loads from provably read-only segments (like `.rodata`) with immediate values. It handles:
- Direct global variable loads (`mop_v`).
- Displacement-based array accesses (`ldx`).

**Sources:** [src/d810/optimizers/microcode/instructions/peephole/fold_readonlydata.py:7-19]()

### GlobalConstantInliner
A flow-level rule that targets `mop_v` operands in `m_mov` and `m_ldx` instructions. It performs validation to ensure it does not inline pointer-like values or addresses from writable segments that have write cross-references.

**Sources:** [src/d810/optimizers/microcode/flow/constant_prop/global_const_inline.py:8-26]()

---

## Configuration and Priorities

The constant propagation rule is highly configurable and runs with high priority to enable subsequent optimizations.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `cython_enabled` | bool | True | Use optimized C-extension for dataflow |
| `priority` | int | 500 | `FlowRulePriority.PREPARE_CONSTANTS` |

The rule runs at `MMAT_CALLS` maturity. This is strategically chosen because SSA names are stable, but aggressive global optimizations have not yet moved variables around, making it easier to track assignments.

**Sources:** [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py:39-43](), [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py:94-97](), [src/d810/optimizers/microcode/flow/handler.py:21-24]()

---

## Emulation and Value Resolution

The propagation system leverages the `MicroCodeInterpreter` for evaluating expressions. When an instruction operand is a nested instruction (`mop_d`), the interpreter can evaluate the sub-expression using the currently known constants.

The `SyntheticCallReturnCache` is used during emulation to provide stable, non-zero synthetic values for function calls and unresolved operands, ensuring that symbolic propagation can continue even through opaque boundaries.

**Sources:** [src/d810/expr/emulator.py:88-104](), [src/d810/expr/emulator.py:132-150](), [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py:419-430]()

---

# Page: Control Flow Unflattening

# Control Flow Unflattening

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/d810/core/bits.py](src/d810/core/bits.py)
- [src/d810/hexrays/cfg_utils.py](src/d810/hexrays/cfg_utils.py)
- [src/d810/hexrays/deferred_modifier.py](src/d810/hexrays/deferred_modifier.py)
- [src/d810/hexrays/table_utils.py](src/d810/hexrays/table_utils.py)
- [src/d810/hexrays/tracker.py](src/d810/hexrays/tracker.py)
- [src/d810/optimizers/microcode/flow/analysis_stats.py](src/d810/optimizers/microcode/flow/analysis_stats.py)
- [src/d810/optimizers/microcode/flow/context.py](src/d810/optimizers/microcode/flow/context.py)
- [src/d810/optimizers/microcode/flow/flattening/abc_block_splitter.py](src/d810/optimizers/microcode/flow/flattening/abc_block_splitter.py)
- [src/d810/optimizers/microcode/flow/flattening/dispatcher_detection.py](src/d810/optimizers/microcode/flow/flattening/dispatcher_detection.py)
- [src/d810/optimizers/microcode/flow/flattening/fix_pred_cond_jump_block.py](src/d810/optimizers/microcode/flow/flattening/fix_pred_cond_jump_block.py)
- [src/d810/optimizers/microcode/flow/flattening/generic.py](src/d810/optimizers/microcode/flow/flattening/generic.py)
- [src/d810/optimizers/microcode/flow/flattening/safeguards.py](src/d810/optimizers/microcode/flow/flattening/safeguards.py)
- [src/d810/optimizers/microcode/flow/flattening/services.py](src/d810/optimizers/microcode/flow/flattening/services.py)
- [src/d810/optimizers/microcode/flow/flattening/unflattener.py](src/d810/optimizers/microcode/flow/flattening/unflattener.py)
- [src/d810/optimizers/microcode/flow/flattening/unflattener_badwhile_loop.py](src/d810/optimizers/microcode/flow/flattening/unflattener_badwhile_loop.py)
- [src/d810/optimizers/microcode/flow/flattening/unflattener_cf.py](src/d810/optimizers/microcode/flow/flattening/unflattener_cf.py)
- [src/d810/optimizers/microcode/flow/flattening/unflattener_fake_jump.py](src/d810/optimizers/microcode/flow/flattening/unflattener_fake_jump.py)
- [src/d810/optimizers/microcode/flow/flattening/unflattener_hodur.py](src/d810/optimizers/microcode/flow/flattening/unflattener_hodur.py)
- [src/d810/optimizers/microcode/flow/flattening/unflattener_indirect.py](src/d810/optimizers/microcode/flow/flattening/unflattener_indirect.py)
- [src/d810/optimizers/microcode/flow/flattening/unflattener_switch_case.py](src/d810/optimizers/microcode/flow/flattening/unflattener_switch_case.py)
- [tests/system/e2e/test_capture_pseudocode.py](tests/system/e2e/test_capture_pseudocode.py)
- [tests/system/runtime/optimizers/microcode/flow/flattening/test_dispatcher_detection.py](tests/system/runtime/optimizers/microcode/flow/flattening/test_dispatcher_detection.py)
- [tests/system/runtime/optimizers_unit/test_cfg_utils_regressions.py](tests/system/runtime/optimizers_unit/test_cfg_utils_regressions.py)
- [tests/unit/core/test_bits.py](tests/unit/core/test_bits.py)
- [tools/analyze_verify_failures.py](tools/analyze_verify_failures.py)

</details>



Control flow unflattening is an advanced deobfuscation technique that reverses control flow flattening obfuscation. This page covers the detection of dispatcher patterns, emulation-based resolution of control flow targets, and CFG reconstruction algorithms that recover the original program structure.

For general block-level optimization, see [4.2](). For constant propagation which supports unflattening, see [5.1](). For the microcode emulator used during unflattening, see [5.4]().

## Control Flow Flattening Obfuscation

Control flow flattening is an obfuscation technique that transforms a normal control flow graph into a flattened structure where all basic blocks are routed through a central dispatcher block. The dispatcher uses a state variable to determine which block should execute next.

### Normal vs Flattened Control Flow

```mermaid
flowchart TB
    subgraph Normal["Normal Control Flow"]
        A1["Block A"]
        B1["Block B"]
        C1["Block C"]
        D1["Block D"]
        
        A1 --> B1
        A1 --> C1
        B1 --> D1
        C1 --> D1
    end
    
    subgraph Flattened["Flattened Control Flow"]
        DISP["Dispatcher Block<br/>switch(state) {<br/>  case 0x1234: goto A<br/>  case 0x5678: goto B<br/>  case 0xABCD: goto C<br/>  case 0xDEF0: goto D<br/>}"]
        
        A2["Block A<br/>state = 0x5678"]
        B2["Block B<br/>state = 0xDEF0"]
        C2["Block C<br/>state = 0xDEF0"]
        D2["Block D"]
        
        DISP --> A2
        DISP --> B2
        DISP --> C2
        DISP --> D2
        
        A2 --> DISP
        B2 --> DISP
        C2 --> DISP
    end
```

In the flattened version, control flow is obscured because the dispatcher determines all transitions based on runtime state variable values. D810's unflattening system reverses this transformation.

**Sources:** [src/d810/optimizers/microcode/flow/flattening/generic.py:142-304]()

## Dispatcher Detection

The unflattening system identifies dispatcher blocks using the `DispatcherCache` and various `DispatcherStrategy` flags. A dispatcher is characterized by high fan-in, comparisons against state constants, or nested loop structures.

### Dispatcher Detection Strategies

The `DispatcherStrategy` enum defines several heuristics for identifying dispatchers:

| Strategy | Flag | Description |
|----------|------|-------------|
| `HIGH_FAN_IN` | `0x01` | Blocks with ≥5 predecessors [src/d810/optimizers/microcode/flow/flattening/dispatcher_detection.py:193](). |
| `STATE_COMPARISON` | `0x02` | Compares against constants >0x100 [src/d810/optimizers/microcode/flow/flattening/dispatcher_detection.py:194](). |
| `LOOP_HEADER` | `0x04` | Natural loop headers identified via dominators. |
| `SWITCH_JUMP` | `0x100` | Contains `m_jtbl` (jump table) or computed goto. |

**Sources:** [src/d810/optimizers/microcode/flow/flattening/dispatcher_detection.py:55-67]()

### Dispatcher Types

D810 classifies dispatchers into specific types to select the best unflattening strategy:

*   **`SWITCH_TABLE`**: Uses a central switch statement (often O-LLVM). [src/d810/optimizers/microcode/flow/flattening/dispatcher_detection.py:85]().
*   **`CONDITIONAL_CHAIN`**: Nested `jnz/jz` comparisons (often Hodur malware). [src/d810/optimizers/microcode/flow/flattening/dispatcher_detection.py:92]().
*   **`INDIRECT_JUMP`**: Target address is computed at runtime. [src/d810/optimizers/microcode/flow/flattening/dispatcher_detection.py:98]().

**Sources:** [src/d810/optimizers/microcode/flow/flattening/dispatcher_detection.py:69-99]()

## MopHistory Tracking

To resolve the state variable value, D810 uses the `MopTracker` to perform backward dataflow analysis. This produces `MopHistory` objects representing possible execution paths.

### Tracking Logic

```mermaid
flowchart TD
    MopTracker["MopTracker (tracker.py)"]
    MopHistory["MopHistory (tracker.py)"]
    Search["search_backward()"]
    Emulator["MicroCodeInterpreter (emulator.py)"]

    MopTracker -- "creates" --> MopHistory
    MopTracker -- "calls" --> Search
    MopHistory -- "uses" --> Emulator
    Search -- "resolves" --> Values["State Variable Values"]
```

The `MopHistory` tracks the state variable through assignments and operations. If a path is "resolved", it means a constant value for the state variable was found. [src/d810/hexrays/tracker.py:158-173]().

**Sources:** [src/d810/hexrays/tracker.py:34-46](), [src/d810/hexrays/tracker.py:158-173]()

## Emulation-Based Resolution

When control flow is complex, the `MicroCodeInterpreter` emulates the dispatcher's behavior.

### Emulation Flow

1.  **Environment Setup**: Initialize `MicroCodeEnvironment` with values from `MopHistory`. [src/d810/optimizers/microcode/flow/flattening/generic.py:203-256]().
2.  **Execution**: The `MicroCodeInterpreter` evaluates instructions starting from the dispatcher entry. [src/d810/optimizers/microcode/flow/flattening/generic.py:203-256]().
3.  **Exit Detection**: Emulation continues until a block outside the dispatcher is reached. [src/d810/optimizers/microcode/flow/flattening/generic.py:203-256]().

**Sources:** [src/d810/optimizers/microcode/flow/flattening/generic.py:203-256](), [src/d810/hexrays/tracker.py:165-167]()

## CFG Reconstruction and Deferred Modification

To maintain microcode integrity, D810 uses a **Deferred Modification** pattern. Instead of modifying the CFG during analysis (which invalidates pointers), changes are queued in a `DeferredGraphModifier` and applied atomically. [src/d810/hexrays/deferred_modifier.py:4-20]().

### CFG Modification Pipeline

```mermaid
flowchart LR
    Analysis["Analysis Phase<br/>(analyze_blk)"]
    Queue["Queue Changes<br/>(DeferredGraphModifier)"]
    Apply["Apply Phase<br/>(modifier.apply)"]
    Verify["Safety Verification<br/>(safe_verify)"]

    Analysis -- "serials only" --> Queue
    Queue --> Apply
    Apply --> Verify
```

**Sources:** [src/d810/hexrays/deferred_modifier.py:42-107](), [src/d810/hexrays/cfg_utils.py:133-171]()

### Key CFG Utilities

The `cfg_utils` module provides safe primitives for CFG manipulation:
*   `change_1way_block_successor()`: Redirects unconditional jumps. [src/d810/hexrays/cfg_utils.py:13-16]().
*   `duplicate_block()`: Clones a block to separate execution paths. [src/d810/hexrays/tracker.py:15-16]().
*   `safe_verify()`: Runs `mba.verify(True)` and captures diagnostic artifacts on failure. [src/d810/hexrays/cfg_utils.py:133-171]().

**Sources:** [src/d810/hexrays/cfg_utils.py:133-171](), [src/d810/hexrays/tracker.py:12-16]()

## Specialized Unflattening Rules

### Hodur Unflattener
The `HodurStateMachineDetector` identifies while-loop state machines where each state is handled by a specific nested loop. [src/d810/optimizers/microcode/flow/flattening/unflattener_hodur.py:144-160]().

### Fake Jump Unflattener
The `UnflattenerFakeJump` rule detects conditional jumps where the state variable always evaluates to a specific value from a given predecessor, rendering the jump "fake". [src/d810/optimizers/microcode/flow/flattening/unflattener_fake_jump.py:15-114]().

### Predecessor Fixer
`FixPredecessorOfConditionalJumpBlock` optimizes O-LLVM style flattening by resolving conditional jumps at the predecessor level and redirecting edges directly to the intended targets. [src/d810/optimizers/microcode/flow/flattening/fix_pred_cond_jump_block.py:165-184]().

**Sources:** [src/d810/optimizers/microcode/flow/flattening/unflattener_hodur.py:144-160](), [src/d810/optimizers/microcode/flow/flattening/unflattener_fake_jump.py:15-114](), [src/d810/optimizers/microcode/flow/flattening/fix_pred_cond_jump_block.py:165-184]()

## Performance and Safety

### Caching Mechanisms
*   **`DispatcherCache`**: Prevents redundant analysis of dispatcher structures within a maturity level. [src/d810/optimizers/microcode/flow/flattening/dispatcher_detection.py:17-26]().
*   **`PredecessorAnalysisCache`**: Caches state variable resolution results for predecessors across optimization passes. [src/d810/optimizers/microcode/flow/flattening/fix_pred_cond_jump_block.py:53-131]().

### Verification Failures
If a CFG modification results in an invalid state, `safe_verify()` triggers `capture_failure_artifact()`. These artifacts (JSON) can be analyzed using `tools/analyze_verify_failures.py` to identify root causes like orphaned blocks or incorrect successor counts. [src/d810/hexrays/cfg_utils.py:145-152](), [tools/analyze_verify_failures.py:1-13]().

**Sources:** [src/d810/optimizers/microcode/flow/flattening/dispatcher_detection.py:17-26](), [src/d810/optimizers/microcode/flow/flattening/fix_pred_cond_jump_block.py:53-131](), [src/d810/hexrays/cfg_utils.py:145-152](), [tools/analyze_verify_failures.py:1-13]()

---

# Page: Z3 Symbolic Analysis

# Z3 Symbolic Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/d810/expr/ast.py](src/d810/expr/ast.py)
- [src/d810/expr/p_ast.py](src/d810/expr/p_ast.py)
- [src/d810/expr/z3_utils.py](src/d810/expr/z3_utils.py)
- [src/d810/mba/__init__.py](src/d810/mba/__init__.py)
- [src/d810/mba/backends/README.md](src/d810/mba/backends/README.md)
- [src/d810/mba/backends/__init__.py](src/d810/mba/backends/__init__.py)
- [src/d810/mba/backends/egglog_backend.py](src/d810/mba/backends/egglog_backend.py)
- [src/d810/mba/backends/egraph.py](src/d810/mba/backends/egraph.py)
- [src/d810/mba/backends/z3.py](src/d810/mba/backends/z3.py)
- [src/d810/mba/constraints.py](src/d810/mba/constraints.py)
- [src/d810/mba/dsl.py](src/d810/mba/dsl.py)
- [src/d810/mba/rule_analysis.py](src/d810/mba/rule_analysis.py)
- [src/d810/mba/verifier.py](src/d810/mba/verifier.py)
- [src/d810/optimizers/microcode/flow/__init__.py](src/d810/optimizers/microcode/flow/__init__.py)
- [src/d810/optimizers/microcode/flow/flattening/loop_prover.py](src/d810/optimizers/microcode/flow/flattening/loop_prover.py)
- [src/d810/optimizers/microcode/flow/jumps/opaque.py](src/d810/optimizers/microcode/flow/jumps/opaque.py)
- [src/d810/optimizers/microcode/instructions/pattern_matching/handler.py](src/d810/optimizers/microcode/instructions/pattern_matching/handler.py)
- [src/d810/optimizers/microcode/instructions/z3/cst.py](src/d810/optimizers/microcode/instructions/z3/cst.py)
- [src/d810/optimizers/microcode/instructions/z3/predicates.py](src/d810/optimizers/microcode/instructions/z3/predicates.py)
- [src/d810/speedups/bootstrap.py](src/d810/speedups/bootstrap.py)
- [src/d810/speedups/expr/c_ast.pyx](src/d810/speedups/expr/c_ast.pyx)
- [tests/unit/mba/test_dsl_verification.py](tests/unit/mba/test_dsl_verification.py)
- [tests/unit/mba/test_z3_simplifications.py](tests/unit/mba/test_z3_simplifications.py)

</details>



## Purpose and Scope

This page documents D810's integration with the Z3 theorem prover for symbolic analysis of microcode expressions. Z3 enables the plugin to verify semantic equivalence between complex obfuscated expressions and their simplified forms, proving that optimizations are correct rather than relying on pattern matching alone.

The codebase maintains a strict separation between two Z3 modules:
1. **IDA-coupled Runtime Verification**: `d810.expr.z3_utils` for verifying actual Hex-Rays microcode during deobfuscation [src/d810/expr/z3_utils.py:23-33]().
2. **Pure Symbolic Verification**: `d810.mba.backends.z3` for unit testing and mathematical verification of MBA rules without requiring an IDA license [src/d810/mba/backends/z3.py:15-31]().

## Overview

The Z3 integration provides two key capabilities:

1. **Symbolic Equivalence Checking**: Proving that two microcode expressions are semantically equivalent for all possible input values [src/d810/expr/z3_utils.py:237-240]().
2. **Z3-Powered Optimization Rules**: Rules that leverage Z3 to simplify expressions that cannot be matched by static patterns, such as opaque predicates or obfuscated constants [src/d810/optimizers/microcode/instructions/z3/cst.py:16-17]().

The integration is optional—if Z3 is not installed, the plugin gracefully degrades and disables Z3-dependent features [src/d810/expr/z3_utils.py:115-117]().

**Sources**: [src/d810/expr/z3_utils.py:1-73](), [src/d810/mba/backends/z3.py:1-56]()

## Architecture and Data Flow

```mermaid
graph TB
    subgraph "Input Sources"
        MINSN["minsn_t<br/>(Microcode Instruction)"]
        MOP["mop_t<br/>(Microcode Operand)"]
    end
    
    subgraph "AST Layer"
        ASTNODE["AstNode<br/>(Operations)"]
        ASTLEAF["AstLeaf<br/>(Variables)"]
        CONV["minsn_to_ast()<br/>mop_to_ast()"]
    end
    
    subgraph "Z3 Conversion (d810.expr.z3_utils)"
        VARGEN["create_z3_vars()<br/>Generate BitVec Variables"]
        EXPRCONV["ast_to_z3_expression()<br/>Convert AST to Z3"]
        Z3EXPR["z3.BitVecRef<br/>(Symbolic Expression)"]
    end
    
    subgraph "Z3 Solver"
        SOLVER["get_solver()<br/>(50ms timeout)"]
        CHECK["solver.check()<br/>z3.sat/z3.unsat"]
    end
    
    subgraph "Applications"
        EQCHECK["z3_check_mop_equality()<br/>Prove Equivalence"]
        INEQCHECK["z3_check_mop_inequality()<br/>Prove Difference"]
        LOOPPROVE["prove_single_iteration_z3()<br/>Loop Analysis"]
    end
    
    MOP -->|convert| CONV
    MINSN -->|convert| CONV
    CONV -->|produces| ASTNODE
    CONV -->|produces| ASTLEAF
    
    ASTLEAF -->|extract leaves| VARGEN
    VARGEN -->|creates z3_var| ASTLEAF
    
    ASTNODE -->|convert| EXPRCONV
    ASTLEAF -->|convert| EXPRCONV
    EXPRCONV -->|produces| Z3EXPR
    
    Z3EXPR -->|add constraint| SOLVER
    SOLVER -->|sat/unsat| CHECK
    
    CHECK -->|powers| EQCHECK
    CHECK -->|powers| INEQCHECK
    CHECK -->|powers| LOOPPROVE
```

**Sources**: [src/d810/expr/z3_utils.py:7-33](), [src/d810/expr/z3_utils.py:131-146](), [src/d810/optimizers/microcode/flow/flattening/loop_prover.py:107-168]()

## Z3 Installation and Bootstrapping

The plugin includes a bootstrapping mechanism to handle isolated Z3 dependencies, especially for IDA Pro compatibility.

| Component | File Location | Description |
|-----------|---------------|-------------|
| Speedups Bootstrap | [src/d810/speedups/bootstrap.py:21-39]() | Prepends `.d810-speedups` to `sys.path` and sets `builtins.Z3_LIB_DIRS` to ensure the correct binary libraries are loaded. |
| Import Guard | [src/d810/expr/z3_utils.py:101-117]() | Attempts to import `z3` and sets `Z3_INSTALLED`. |
| IDA Encoding Fix | [src/d810/expr/z3_utils.py:108-114]() | Sets `sys.stdout.encoding = "utf-8"` because IDA's `IDAPythonStdOut` lacks this attribute, which Z3 requires since version 4.8.2. |
| Solver Timeout | [src/d810/expr/z3_utils.py:131-146]() | `get_solver()` sets a 50ms timeout per query to prevent pathological slowdowns in hot paths. |

**Sources**: [src/d810/speedups/bootstrap.py:21-39](), [src/d810/expr/z3_utils.py:101-146]()

## AST to Z3 Expression Conversion

The `ast_to_z3_expression` function recursively transforms D810 AST nodes into Z3 `BitVecRef` objects.

### Opcode Mapping and Logic

| Microcode Opcode | Z3 Expression Logic | Source Citation |
|------------------|---------------------|-----------------|
| `m_neg` | `-left` | [src/d810/expr/z3_utils.py:141]() |
| `m_lnot` | `z3.If(left == 0, 1, 0)` | [src/d810/expr/z3_utils.py:143]() |
| `m_add` / `m_sub` | `left + right` / `left - right` | [src/d810/expr/z3_utils.py:147-149]() |
| `m_setp` (Parity) | XOR reduction of bits 0-7 | [src/d810/expr/z3_utils.py:161-172]() |
| `m_low` | `z3.ZeroExt(32 - 8*size, z3.Extract(8*size-1, 0, left))` | [src/d810/expr/z3_utils.py:182-192]() |
| `m_high` | `z3.ZeroExt(32 - 8*size, z3.Extract(8*size-1, 0, z3.LShR(left, 8*size)))` | [src/d810/expr/z3_utils.py:194-206]() |

**Note on BitWidth**: To avoid Z3 sort mismatches during complex operations (like `XDU`), D810 standardizes on 32-bit `BitVec` for most runtime verification [src/d810/expr/z3_utils.py:163-166]().

**Sources**: [src/d810/expr/z3_utils.py:131-212]()

## Symbolic Equivalence and Predicates

### Equality Proving
The core of symbolic deobfuscation is proving that an obfuscated expression is equivalent to a simpler one.
*   **Method**: `z3_check_mop_equality(mop1, mop2)` [src/d810/expr/z3_utils.py:237-288]().
*   **Mechanism**: It adds the constraint `Not(expr1 == expr2)` to the solver. If the result is `unsat`, no counterexample exists, proving the expressions are identical for all inputs.

### Opaque Predicate Analysis
Z3 is used to resolve opaque predicates that are always true or always false.
*   **`Z3setzRuleGeneric`**: Matches `m_setz x_0, x_1`. It uses `z3_check_mop_equality` to determine if the result is always `1` or `0` [src/d810/optimizers/microcode/instructions/z3/predicates.py:13-54]().
*   **`Z3setnzRuleGeneric`**: Matches `m_setnz x_0, x_1` and performs similar symbolic verification [src/d810/optimizers/microcode/instructions/z3/predicates.py:57-98]().

**Sources**: [src/d810/expr/z3_utils.py:237-288](), [src/d810/optimizers/microcode/instructions/z3/predicates.py:13-98]()

## Z3-Powered Optimization Rules

### Obfuscated Constant Detection
The `Z3ConstantOptimization` rule detects complex arithmetic expressions that evaluate to a constant value.
1. It first performs a fast concrete evaluation with `val_0` and `val_1` (using inputs 0 and 0xFFFFFFFF) [src/d810/optimizers/microcode/instructions/z3/cst.py:59-64]().
2. If the concrete results match, it performs a formal `z3_check_mop_equality` against a `z3.BitVecVal` of that result [src/d810/optimizers/microcode/instructions/z3/cst.py:79-80]().
3. If proven, the entire instruction is replaced with a simple `m_mov` of the constant [src/d810/optimizers/microcode/instructions/z3/cst.py:30-31]().

### Loop Proving
In control flow unflattening, Z3 is used as a diagnostic tool to prove that a loop executes exactly once (single-iteration loop).
*   **Logic**: Proves `(init == check)` is `sat` AND `(update == check)` is `unsat` [src/d810/optimizers/microcode/flow/flattening/loop_prover.py:141-155]().

**Sources**: [src/d810/optimizers/microcode/instructions/z3/cst.py:16-90](), [src/d810/optimizers/microcode/flow/flattening/loop_prover.py:107-168]()

## Pure Symbolic Verification (MBA Backend)

For rule development and CI/CD, D810 provides a pure Z3 backend that does not require IDA Pro.

```mermaid
graph LR
    subgraph "Rule Definition (DSL)"
        EXPR["SymbolicExpression<br/>(d810.mba.dsl)"]
    end
    
    subgraph "Verification Visitor"
        VISITOR["Z3VerificationVisitor<br/>(d810.mba.backends.z3)"]
    end
    
    subgraph "Z3 Prover"
        PROVE["prove_equivalence()"]
        VERIFY["verify_rule()"]
    end
    
    EXPR --> VISITOR
    VISITOR -->|converts to BitVec| PROVE
    PROVE -->|result| VERIFY
```

This module implements the `VerificationEngine` protocol [src/d810/mba/backends/z3.py:108-121]() and is used to verify that a rule's `PATTERN` is mathematically equal to its `REPLACEMENT` [src/d810/mba/backends/z3.py:24-25]().

**Sources**: [src/d810/mba/backends/z3.py:1-25](), [src/d810/mba/backends/z3.py:108-186](), [src/d810/mba/backends/z3.py:193-200]()

---

# Page: Microcode Emulation

# Microcode Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/bins/libmba_hard.dylib](samples/bins/libmba_hard.dylib)
- [src/d810/expr/emulation_oracle.py](src/d810/expr/emulation_oracle.py)
- [src/d810/expr/emulator.py](src/d810/expr/emulator.py)
- [src/d810/hexrays/cfg_utils.py](src/d810/hexrays/cfg_utils.py)
- [src/d810/hexrays/deferred_modifier.py](src/d810/hexrays/deferred_modifier.py)
- [src/d810/hexrays/ida_utils.py](src/d810/hexrays/ida_utils.py)
- [src/d810/hexrays/tracker.py](src/d810/hexrays/tracker.py)
- [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py](src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py)
- [src/d810/optimizers/microcode/flow/flattening/fix_pred_cond_jump_block.py](src/d810/optimizers/microcode/flow/flattening/fix_pred_cond_jump_block.py)
- [src/d810/optimizers/microcode/flow/flattening/generic.py](src/d810/optimizers/microcode/flow/flattening/generic.py)
- [src/d810/optimizers/microcode/flow/handler.py](src/d810/optimizers/microcode/flow/handler.py)
- [src/d810/optimizers/microcode/flow/jumps/handler.py](src/d810/optimizers/microcode/flow/jumps/handler.py)
- [src/d810/optimizers/microcode/handler.py](src/d810/optimizers/microcode/handler.py)
- [src/d810/optimizers/microcode/instructions/early/mem_read.py](src/d810/optimizers/microcode/instructions/early/mem_read.py)
- [src/d810/optimizers/microcode/instructions/handler.py](src/d810/optimizers/microcode/instructions/handler.py)
- [src/d810/optimizers/microcode/instructions/peephole/fold_readonlydata.py](src/d810/optimizers/microcode/instructions/peephole/fold_readonlydata.py)
- [src/d810/optimizers/microcode/instructions/peephole/local_const_propagation.py](src/d810/optimizers/microcode/instructions/peephole/local_const_propagation.py)
- [tests/system/runtime/test_optimizer_prefiltering.py](tests/system/runtime/test_optimizer_prefiltering.py)

</details>



The microcode emulation subsystem provides concrete and symbolic execution of Hex-Rays microcode instructions. The `MicroCodeInterpreter` class evaluates individual instructions, tracks operand values in a `MicroCodeEnvironment`, and resolves control flow targets. This capability underpins dataflow analysis (particularly [Constant Propagation](#5.1)) and control flow recovery (particularly [Control Flow Unflattening](#5.2)).

For symbolic reasoning about instruction equivalence, see [Z3 Symbolic Analysis](#5.3). For the AST representation that supports symbolic evaluation, see the [AST System](#3.3).

---

## Architecture Overview

The emulation system consists of components that work together to execute microcode and track program state. It includes performance optimizations such as a `SyntheticCallReturnCache` to provide stable values for non-deterministic operations like function calls.

**Emulation Architecture**

```mermaid
graph TB
    subgraph "Emulation Components"
        INTERP["MicroCodeInterpreter<br/>Main Emulation Engine"]
        GLOBAL_ENV["global_environment<br/>Global MicroCodeEnvironment"]
        S_CACHE["SyntheticCallReturnCache<br/>Stable Call Results"]
    end
    
    subgraph "Environment State"
        ENV["MicroCodeEnvironment<br/>Value Tracking"]
        MOP_R["mop_r_record<br/>MopMapping<br/>Register Values"]
        MOP_S["mop_S_record<br/>MopMapping<br/>Stack Variable Values"]
        FLOW["cur_blk / cur_ins<br/>next_blk / next_ins<br/>Control Flow State"]
    end
    
    subgraph "Value Mapping"
        MOPMAPPING["MopMapping<br/>Custom Dict-like Container"]
        MOPS_LIST["mops: list[mop_t]<br/>Operand Keys"]
        VALUES_LIST["mops_values: list[int]<br/>Operand Values"]
    end
    
    subgraph "Input"
        MBA["mba_t<br/>Microcode Array"]
        BLK["mblock_t<br/>Basic Block"]
        INS["minsn_t<br/>Instruction"]
        MOP["mop_t<br/>Operand"]
    end
    
    INTERP -->|"has"| GLOBAL_ENV
    INTERP -->|"uses"| S_CACHE
    ENV -->|"contains"| MOP_R
    ENV -->|"contains"| MOP_S
    ENV -->|"tracks"| FLOW
    
    MOP_R -->|"is a"| MOPMAPPING
    MOP_S -->|"is a"| MOPMAPPING
    
    MOPMAPPING -->|"stores"| MOPS_LIST
    MOPMAPPING -->|"stores"| VALUES_LIST
    
    BLK -->|"eval_instruction"| INTERP
    INS -->|"_eval_instruction"| INTERP
    MOP -->|"eval"| INTERP
    
    INTERP -->|"updates"| ENV
    ENV -->|"lookup/assign"| MOPMAPPING
```

**Sources:** [src/d810/expr/emulator.py:56-773](), [src/d810/expr/emulator.py:88-210]()

### MicroCodeInterpreter

The `MicroCodeInterpreter` class is the main emulation engine. It evaluates microcode instructions and updates the environment with computed values. It can operate in a `symbolic_mode` which affects how it handles unknown or non-deterministic values.

| Component | Type | Purpose |
|-----------|------|---------|
| `global_environment` | `MicroCodeEnvironment` | Default environment for tracking values |
| `eval_instruction()` | Method | Public API to evaluate a single instruction [src/d810/expr/emulator.py:529-543]() |
| `eval_mop()` | Method | Public API to evaluate an operand [src/d810/expr/emulator.py:561-574]() |
| `_eval_instruction()` | Method | Internal dispatcher for instruction evaluation [src/d810/expr/emulator.py:83-251]() |
| `eval()` | Method | Resolves operand values from environment or literals [src/d810/expr/emulator.py:465-527]() |

**Sources:** [src/d810/expr/emulator.py:43-593]()

### Synthetic Value Resolution

To handle values that cannot be statically determined (like function call returns or memory loads from unknown addresses), the emulator uses `SyntheticCallReturnCache`. This provides stable, non-zero "sentinel" values tagged with `0xD810000000000000` to allow emulation to proceed without crashing or returning `None`.

| Method | Purpose |
|--------|---------|
| `get(ins)` | Returns a stable synthetic value for a call result based on EA and size [src/d810/expr/emulator.py:132-150]() |
| `chain(ins, from_addr)` | Propagates synthetic values through pointer dereferences (e.g., `ldx`) [src/d810/expr/emulator.py:174-208]() |
| `get_origin(val)` | Traces a chained synthetic value back to its root origin [src/d810/expr/emulator.py:209-210]() |

**Sources:** [src/d810/expr/emulator.py:88-210]()

---

## Instruction Evaluation

The emulator evaluates instructions by dispatching to specialized handlers based on opcode. The evaluation flow follows a consistent pattern: resolve operands, compute result, update environment.

**Instruction Evaluation Flow**

```mermaid
graph TD
    START["eval_instruction()<br/>Public Entry Point"]
    UPDATE["_eval_instruction_and_update_environment()<br/>Set cur_blk/cur_ins"]
    DISPATCH["_eval_instruction()<br/>Opcode Dispatcher"]
    
    CONTROL["_eval_control_flow_instruction()<br/>Jumps & Branches"]
    HELPER["_eval_call_helper()<br/>Helper Calls"]
    CALL["_eval_call()<br/>Function Calls"]
    LOAD["_eval_load()<br/>m_ldx Memory Loads"]
    STORE["_eval_store()<br/>m_stx Memory Stores"]
    ARITH["Arithmetic/Logic Operations<br/>m_add, m_sub, m_xor, etc."]
    
    ASSIGN["environment.assign()<br/>Store Result in d operand"]
    DONE["Return result or None"]
    
    START --> UPDATE
    UPDATE --> DISPATCH
    
    DISPATCH -->|"m_goto, m_jcnd, etc."| CONTROL
    DISPATCH -->|"m_call + mop_h"| HELPER
    DISPATCH -->|"m_call"| CALL
    DISPATCH -->|"m_ldx"| LOAD
    DISPATCH -->|"m_stx"| STORE
    DISPATCH -->|"m_add, m_sub, etc."| ARITH
    
    CONTROL --> DONE
    HELPER --> ASSIGN
    CALL --> ASSIGN
    LOAD --> ASSIGN
    STORE --> DONE
    ARITH --> ASSIGN
    
    ASSIGN --> DONE
```

**Sources:** [src/d810/expr/emulator.py:49-251]()

### Supported Instructions

The emulator supports a comprehensive set of microcode instructions.

| Category | Opcodes | Handler Behavior |
|----------|---------|------------------|
| **Data Movement** | `m_mov`, `m_xdu`, `m_xds`, `m_low`, `m_high` | Uses masking and sign extension [src/d810/expr/emulator.py:87-101]() |
| **Arithmetic** | `m_add`, `m_sub`, `m_mul`, `m_udiv`, `m_sdiv`, `m_umod`, `m_smod` | Binary operations with result masking [src/d810/expr/emulator.py:102-121]() |
| **Bitwise Logic** | `m_or`, `m_and`, `m_xor`, `m_bnot`, `m_shl`, `m_shr`, `m_sar` | Bitwise operations with sign handling [src/d810/expr/emulator.py:122-140]() |
| **Comparisons** | `m_setz`, `m_setnz`, `m_setae`, `m_setb`, `m_seta`, `m_setbe`, `m_setg`, `m_setge`, `m_setl`, `m_setle` | Boolean result (0 or 1) [src/d810/expr/emulator.py:141-171]() |
| **Flags** | `m_cfadd`, `m_ofadd`, `m_sets`, `m_seto`, `m_setp` | Flag computation helpers using `d810.core.bits` [src/d810/expr/emulator.py:172-192]() |
| **Control Flow** | `m_goto`, `m_jcnd`, `m_jz`, `m_jnz`, `m_ja`, `m_jae`, `m_jb`, `m_jbe`, `m_jg`, `m_jge`, `m_jl`, `m_jle`, `m_jtbl`, `m_ijmp` | Updates `next_blk`/`next_ins` [src/d810/expr/emulator.py:263-383]() |
| **Memory** | `m_ldx`, `m_stx` | `m_ldx` can use `SyntheticCallReturnCache.chain` [src/d810/expr/emulator.py:417-445]() |
| **Calls** | `m_call`, `m_icall` | Returns synthetic value or evaluates helper [src/d810/expr/emulator.py:405-415]() |

**Sources:** [src/d810/expr/emulator.py:62-251](), [src/d810/expr/emulator.py:405-445]()

---

## Operand Resolution

The `eval()` method resolves operand values. It supports standard operands and incorporates logic to read from the IDB for read-only data.

### Operand Type Handling

| Operand Type | Resolution Strategy | Notes |
|--------------|---------------------|-------|
| `mop_n` | Direct value | `mop.nnn.value` [src/d810/expr/emulator.py:466-467]() |
| `mop_r` | Environment lookup | Defined in `mop_r_record` [src/d810/expr/emulator.py:468-472]() |
| `mop_S` | Environment lookup | Defined in `mop_S_record` [src/d810/expr/emulator.py:473-477]() |
| `mop_d` | Recursive evaluation | Evaluate nested instruction `mop.d` [src/d810/expr/emulator.py:478-482]() |
| `mop_a` | Address extraction | For `mop_v`: `mop.a.g`, for `mop_S`: `mop.a.s.off` [src/d810/expr/emulator.py:483-492]() |
| `mop_v` | Global Read | Reads from IDB if read-only [src/d810/expr/emulator.py:493-527]() |

**Sources:** [src/d810/expr/emulator.py:465-527]()

### Read-Only Data Folding

The emulator and related peephole rules like `FoldReadonlyDataRule` identify loads from segments like `.rodata` or `.rdata`. If a segment is strictly read-only (R+!W), the value is fetched directly from the IDB using `fetch_idb_value`.

```python
# Read-only check in FoldReadonlyDataRule (lines 164-183)
def _segment_is_read_only(self, addr: int) -> bool:
    mem_seg = idaapi.getseg(addr)
    if mem_seg is None:
        return False
    seg_perm = mem_seg.perm
    if (seg_perm & idaapi.SEGPERM_WRITE) != 0:
        return False
    # Strict check: must not be executable unless configured otherwise
    if not self._allow_executable and (seg_perm & idaapi.SEGPERM_EXEC) != 0:
        return False
    return True
```

**Sources:** [src/d810/optimizers/microcode/instructions/peephole/fold_readonlydata.py:164-183](), [src/d810/expr/emulator.py:59-84]()

---

## Environment and Tracking

The `MicroCodeEnvironment` tracks variable values and control flow state. It is used extensively by the `MopTracker` and `MopHistory` classes to perform backward searches for operand definitions.

### MopHistory and Path Emulation

`MopHistory` represents a single execution path. It contains a `MicroCodeInterpreter` and an environment to evaluate instructions collected during a backward search.

| Component | Purpose |
|-----------|---------|
| `history` | List of `BlockInfo` objects representing the path [src/d810/hexrays/tracker.py:161]() |
| `_mc_interpreter` | Interpreter instance used for path emulation [src/d810/hexrays/tracker.py:165]() |
| `get_mop_constant_value()` | Emulates the path to find the constant value of a target mop [src/d810/hexrays/tracker.py:228-251]() |

**Sources:** [src/d810/hexrays/tracker.py:158-251]()

### MopMapping

The `MopMapping` class provides dictionary-like access to operand values but uses `get_mop_index` for comparison, ensuring that different `mop_t` instances representing the same register or stack slot are treated as identical.

**Sources:** [src/d810/expr/emulator.py:595-653](), [src/d810/hexrays/hexrays_helpers.py:55]()

---

## Control Flow Handling

The emulator evaluates control flow instructions to determine the next block to execute. This is critical for unflattening logic that needs to "trace" through a dispatcher.

### Conditional Jumps

The `_eval_conditional_jump()` method evaluates the jump condition. If the condition is true, it returns the target serial `ins.d.b`; otherwise, it returns the fallthrough serial (the next block in the MBA).

**Sources:** [src/d810/expr/emulator.py:263-314]()

### Indirect Jumps and Tables

*   **Switch Tables (`m_jtbl`)**: Evaluates the selector `ins.l` and matches it against `ins.r.c.values`. If no match is found, it uses the default target [src/d810/expr/emulator.py:338-349]().
*   **Indirect Jumps (`m_ijmp`)**: Evaluates the destination address. It then uses `get_block_serials_by_address` to find which micro-block starts at that linear address [src/d810/expr/emulator.py:350-376]().

---

## Performance Optimizations

Emulation is a heavy operation, so several layers of caching and speedups are implemented:

1.  **Cython Speedups**: If `CythonMode` is enabled, the interpreter uses optimized C-extensions for `hash_mop` and `get_stack_or_reg_name` [src/d810/expr/emulator.py:21-33]().
2.  **Predecessor Analysis Cache**: The `FixPredecessorOfConditionalJumpBlock` rule uses a global `_pred_analysis_cache` to store results of path tracing, avoiding redundant emulation of the same dispatcher paths [src/d810/optimizers/microcode/flow/flattening/fix_pred_cond_jump_block.py:53-135]().
3.  **Instruction Prefiltering**: Optimizers use `_has_potential_readonly_operand` to skip expensive emulation/analysis for instructions that only contain registers or literals [src/d810/optimizers/microcode/instructions/peephole/fold_readonlydata.py:101-111]().

**Sources:** [src/d810/expr/emulator.py:21-33](), [src/d810/optimizers/microcode/flow/flattening/fix_pred_cond_jump_block.py:53-135](), [src/d810/optimizers/microcode/instructions/peephole/fold_readonlydata.py:101-111]()

---

# Page: CFG Utilities

# CFG Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/d810/hexrays/cfg_utils.py](src/d810/hexrays/cfg_utils.py)
- [src/d810/hexrays/deferred_modifier.py](src/d810/hexrays/deferred_modifier.py)
- [src/d810/hexrays/tracker.py](src/d810/hexrays/tracker.py)
- [src/d810/optimizers/microcode/flow/analysis_stats.py](src/d810/optimizers/microcode/flow/analysis_stats.py)
- [src/d810/optimizers/microcode/flow/context.py](src/d810/optimizers/microcode/flow/context.py)
- [src/d810/optimizers/microcode/flow/flattening/dispatcher_detection.py](src/d810/optimizers/microcode/flow/flattening/dispatcher_detection.py)
- [src/d810/optimizers/microcode/flow/flattening/fix_pred_cond_jump_block.py](src/d810/optimizers/microcode/flow/flattening/fix_pred_cond_jump_block.py)
- [src/d810/optimizers/microcode/flow/flattening/generic.py](src/d810/optimizers/microcode/flow/flattening/generic.py)
- [src/d810/optimizers/microcode/flow/flattening/utils.py](src/d810/optimizers/microcode/flow/flattening/utils.py)
- [tests/system/e2e/test_capture_pseudocode.py](tests/system/e2e/test_capture_pseudocode.py)
- [tests/system/runtime/optimizers/microcode/flow/flattening/test_dispatcher_detection.py](tests/system/runtime/optimizers/microcode/flow/flattening/test_dispatcher_detection.py)
- [tests/system/runtime/optimizers_unit/test_cfg_utils_regressions.py](tests/system/runtime/optimizers_unit/test_cfg_utils_regressions.py)
- [tools/analyze_verify_failures.py](tools/analyze_verify_failures.py)

</details>



## Purpose and Scope

The `cfg_utils` module provides low-level utilities for manipulating Hex-Rays microcode Control Flow Graphs (CFGs). This module is the foundation for all CFG transformations in D810, enabling operations such as modifying block successors, creating and duplicating blocks, and maintaining CFG consistency through verification.

This page documents the utilities in [src/d810/hexrays/cfg_utils.py](). For higher-level CFG transformations powered by these utilities, see [Control Flow Unflattening](#5.2). For the dataflow analysis that operates on the CFG structure, see [Constant Propagation](#5.1).

## Core Architecture

The `cfg_utils` module operates directly on Hex-Rays `mblock_t` (basic block) and `mba_t` (microcode array) structures. All CFG modifications follow a strict protocol: modify the block structure, update bookkeeping (successor/predecessor sets), mark chains dirty, and verify consistency.

### CFG Manipulation Workflow

```mermaid
graph TD
    INPUT["mblock_t / mba_t<br/>Input CFG State"]
    
    subgraph "Modification Phase"
        MOD_INSN["Modify Instructions<br/>insert_goto_instruction<br/>make_nop"]
        MOD_TYPE["Update Block Type<br/>BLT_0WAY/BLT_1WAY/BLT_2WAY"]
        MOD_FLAGS["Set Block Flags<br/>MBL_GOTO"]
    end
    
    subgraph "Bookkeeping Phase"
        UPDATE_SUCC["Update succset<br/>succset._del()<br/>succset.push_back()"]
        UPDATE_PRED["Update predset<br/>predset._del()<br/>predset.push_back()"]
        MARK_LISTS["Mark Lists Dirty<br/>mark_lists_dirty()"]
        MARK_CHAINS["Mark Chains Dirty<br/>mba.mark_chains_dirty()"]
    end
    
    subgraph "Verification Phase"
        VERIFY["safe_verify<br/>mba.verify(True)"]
        LOG["log_block_info<br/>on failure"]
    end
    
    OUTPUT["Modified CFG State<br/>Verified"]
    
    INPUT --> MOD_INSN
    MOD_INSN --> MOD_TYPE
    MOD_TYPE --> MOD_FLAGS
    MOD_FLAGS --> UPDATE_SUCC
    UPDATE_SUCC --> UPDATE_PRED
    UPDATE_PRED --> MARK_LISTS
    MARK_LISTS --> MARK_CHAINS
    MARK_CHAINS --> VERIFY
    VERIFY -->|success| OUTPUT
    VERIFY -->|failure| LOG
    LOG --> OUTPUT
    
```

**Sources**: [src/d810/hexrays/cfg_utils.py:133-171](), [src/d810/hexrays/cfg_utils.py:285-327]()

## Stack Variable Utilities

The module provides cached utilities for identifying and naming stack variables and registers. These are performance-critical functions used extensively by dataflow analysis passes.

### Variable Name Resolution

```mermaid
graph TB
    MOP["mop_t<br/>Operand"]
    
    CHECK_TYPE{"mop.t type?"}
    
    subgraph "Stack Variable (mop_S)"
        GET_MBA["_get_mba_frame_size<br/>LRU cached"]
        CALC_DISP["Calculate Display Offset<br/>frame_size - mop.s.off"]
        FORMAT_S["_cached_stack_var_name<br/>var_{disp:X}.{size}{{valnum}}"]
    end
    
    subgraph "Register (mop_r)"
        GET_REG["get_mreg_name<br/>IDA API"]
        FORMAT_R["_cached_stack_var_name<br/>{regname}.{size}{{valnum}}"]
    end
    
    RESULT["Stable Variable Name<br/>e.g., %var_18.4{3}"]
    
    MOP --> CHECK_TYPE
    CHECK_TYPE -->|"mop_S"| GET_MBA
    CHECK_TYPE -->|"mop_r"| GET_REG
    CHECK_TYPE -->|"other"| RESULT
    
    GET_MBA --> CALC_DISP
    CALC_DISP --> FORMAT_S
    FORMAT_S --> RESULT
    
    GET_REG --> FORMAT_R
    FORMAT_R --> RESULT
```

**Key Functions:**

| Function | Purpose | Caching |
|----------|---------|---------|
| `get_stack_var_name` | Returns stable human-readable name for stack/register operands | Identity-based + valnum [src/d810/hexrays/cfg_utils.py:92-115]() |
| `_get_mba_frame_size` | Retrieves MBA frame size from various attributes | LRU cache (1024 entries) [src/d810/hexrays/cfg_utils.py:55-64]() |
| `_cached_stack_var_name` | Computes printable variable names | LRU cache (16384 entries) [src/d810/hexrays/cfg_utils.py:71-89]() |
| `extract_base_and_offset` | Extracts base and offset from `(base + const)` expressions | None [src/d810/hexrays/cfg_utils.py:117-130]() |

The caching strategy is critical: `get_stack_var_name` uses `id(mop)` as part of the cache key along with value number (`valnum`) to ensure each concrete `mop_t` instance and each SSA version gets a unique entry. This prevents cache collisions when operands with identical scalar fields represent different program variables.

**Sources**: [src/d810/hexrays/cfg_utils.py:55-115]()

## Successor Modification Functions

The core CFG manipulation functions follow a taxonomy based on the source block's successor count. Each function handles the specific bookkeeping requirements for its block type.

### Successor Modification Taxonomy

```mermaid
graph TB
    ENTRY["Block Successor<br/>Modification"]
    
    CHECK_NSUCC{"nsucc() count?"}
    
    subgraph "0-Way Blocks"
        CHANGE_0["change_0way_block_successor<br/>Add first successor"]
        INSERT_0["Insert goto instruction<br/>or replace ijmp"]
        BOOK_0["Update succset/predset<br/>Set BLT_1WAY"]
    end
    
    subgraph "1-Way Blocks"
        CHANGE_1["change_1way_block_successor<br/>Redirect successor"]
        CHECK_TAIL{"tail opcode?"}
        GOTO_CASE["m_goto: redirect target"]
        IJMP_CASE["m_ijmp: replace with goto"]
        CALL_CASE["m_call: special handling"]
        OTHER_CASE["other: insert goto"]
    end
    
    subgraph "2-Way Blocks"
        CHANGE_2["change_2way_block_conditional_successor<br/>Redirect conditional target"]
        UPDATE_D["Update tail.d.b<br/>Conditional branch target"]
        MAKE_GOTO["make_2way_block_goto<br/>Convert to 1-way goto"]
    end
    
    UPDATE_WRAPPER["update_blk_successor<br/>Wrapper function"]
    
    ENTRY --> CHECK_NSUCC
    CHECK_NSUCC -->|"0"| CHANGE_0
    CHECK_NSUCC -->|"1"| CHANGE_1
    CHECK_NSUCC -->|"2"| CHANGE_2
    
    CHANGE_0 --> INSERT_0
    INSERT_0 --> BOOK_0
    
    CHANGE_1 --> CHECK_TAIL
    CHECK_TAIL --> GOTO_CASE
    CHECK_TAIL --> IJMP_CASE
    CHECK_TAIL --> CALL_CASE
    CHECK_TAIL --> OTHER_CASE
    
    CHANGE_2 --> UPDATE_D
    CHANGE_2 -.->|"alternative"| MAKE_GOTO
    
    UPDATE_WRAPPER --> CHECK_NSUCC
```

**Special Case: Call Blocks Before MMAT_CALLS**

Before maturity `MMAT_CALLS`, call instructions must be the last instruction in a block. The function `change_1way_call_block_successor` [src/d810/hexrays/cfg_utils.py:285-327]() handles this by inserting a NOP block between the call and the new destination.

```mermaid
graph LR
    CALL_BLK["Call Block<br/>with call insn"]
    OLD_SUCC["Old Successor<br/>serial N"]
    NEW_SUCC["New Successor<br/>serial M"]
    
    NOP_BLK["NOP Block<br/>Inserted"]
    
    CALL_BLK -->|"before"| OLD_SUCC
    CALL_BLK -.->|"after"| NOP_BLK
    NOP_BLK -.->|"goto"| NEW_SUCC
```

**Sources**: [src/d810/hexrays/cfg_utils.py:285-327](), [src/d810/hexrays/cfg_utils.py:329-389]()

## Deferred Modification Pattern

To prevent issues that occur when modifying the graph during iteration (such as stale pointers or concurrent analysis interference), D810 uses a deferred modification system implemented in `DeferredGraphModifier` [src/d810/hexrays/deferred_modifier.py:1-20]().

### Analysis vs. Application

```mermaid
graph TD
    subgraph "Analysis Phase"
        SCAN["Iterate Blocks"]
        CHECK["Check Transformation Rule"]
        QUEUE["Queue Modification<br/>(Store Serials only)"]
    end
    
    subgraph "Application Phase"
        FETCH["Fetch Fresh mblock_t*<br/>via Serial"]
        APPLY["Apply cfg_utils<br/>Modifications"]
        CLEAN["mba_deep_cleaning"]
        VERIFY["safe_verify"]
    end
    
    SCAN --> CHECK
    CHECK -->|Match| QUEUE
    QUEUE -->|All Blocks Scanned| FETCH
    FETCH --> APPLY
    APPLY --> CLEAN
    CLEAN --> VERIFY
```

**Key Benefits:**
- **Atomic Semantics**: "All-or-nothing" modification semantics [src/d810/hexrays/deferred_modifier.py:27]().
- **Safety**: Prevents using stale `mblock_t*` pointers after the CFG has shifted [src/d810/hexrays/deferred_modifier.py:147-158]().
- **Order Control**: Handles instruction removals last to preserve tracking information [src/d810/hexrays/deferred_modifier.py:8-11]().

**Sources**: [src/d810/hexrays/deferred_modifier.py:1-35](), [src/d810/optimizers/microcode/flow/flattening/generic.py:9-17]()

## Block Creation and Duplication

The module provides functions for creating new blocks with specific instruction sequences and for duplicating existing blocks while maintaining CFG consistency.

### Block Creation Pipeline

```mermaid
graph TB
    subgraph "insert_nop_blk"
        COPY_1["mba.copy_block<br/>at serial+1"]
        NOP_ALL["make_nop on all<br/>instructions"]
        SET_1WAY["Set BLT_1WAY<br/>successor = serial+1"]
        CLEAN_OLD_1["Remove old<br/>successors"]
    end
    
    subgraph "create_block"
        INSERT_NOP["insert_nop_blk<br/>Get empty block"]
        INSERT_INSN["Insert instructions<br/>from list"]
        OPT_0WAY{"is_0_way flag?"}
        SET_0WAY["Set BLT_0WAY<br/>Remove successors"]
    end
    
    subgraph "duplicate_block"
        COPY_2["mba.copy_block<br/>at qty-1"]
        CHECK_COND{"Is conditional<br/>jump?"}
        CREATE_DEFAULT["insert_nop_blk<br/>for default path"]
        REDIRECT_SUCC["Redirect successors<br/>to match original"]
    end
    
    COPY_1 --> NOP_ALL
    NOP_ALL --> SET_1WAY
    SET_1WAY --> CLEAN_OLD_1
    
    INSERT_NOP --> INSERT_INSN
    INSERT_INSN --> OPT_0WAY
    OPT_0WAY -->|"yes"| SET_0WAY
    
    COPY_2 --> CHECK_COND
    CHECK_COND -->|"yes"| CREATE_DEFAULT
    CHECK_COND -->|"no"| REDIRECT_SUCC
    CREATE_DEFAULT --> REDIRECT_SUCC
```

**Key Implementation Details:**

1. **`insert_nop_blk`** [src/d810/hexrays/cfg_utils.py:453-494]() creates a NOP-filled copy of a block at position `serial+1`. This is the primitive operation for creating space in the CFG.
2. **`create_block`** [src/d810/hexrays/cfg_utils.py:392-420]() builds on `insert_nop_blk` by adding custom instructions. The `is_0_way` parameter allows creating terminal blocks (e.g., for dispatcher resolution).
3. **`duplicate_block`** [src/d810/hexrays/tracker.py:15-16]() is used by the `MopTracker` to isolate specific paths by duplicating blocks so that searched mops have unique values [src/d810/hexrays/tracker.py:44-46]().

**Sources**: [src/d810/hexrays/cfg_utils.py:392-551](), [src/d810/hexrays/tracker.py:15-46]()

## Graph Cleaning and Maintenance

After CFG transformations, cleanup utilities remove redundant structures and simplify the graph. These are essential for ensuring subsequent optimization passes see a canonical CFG structure.

### Cleaning Pipeline

```mermaid
graph TB
    INPUT_MBA["mba_t<br/>After transformations"]
    
    CHECK_MAT{"maturity <<br/>MMAT_CALLS?"}
    
    MERGE["mba.merge_blocks<br/>Combine adjacent blocks"]
    
    REMOVE_EMPTY["remove_empty_and_unreachable_blocks<br/>IDA 7.6+"]
    REMOVE_EMPTY_OLD["remove_empty_blocks<br/>IDA << 7.6"]
    
    REMOVE_GOTO["mba_remove_simple_goto_blocks<br/>Remove trivial gotos"]
    
    ITERATE{"Iterate over<br/>goto blocks"}
    GET_DST["Get goto destination<br/>tail.l.b"]
    GET_PREDS["Get predecessors<br/>predset"]
    UPDATE_EACH["update_blk_successor<br/>for each predecessor"]
    
    OUTPUT["Cleaned CFG"]
    
    INPUT_MBA --> CHECK_MAT
    CHECK_MAT -->|"no"| OUTPUT
    CHECK_MAT -->|"yes"| MERGE
    
    MERGE --> REMOVE_EMPTY
    MERGE --> REMOVE_EMPTY_OLD
    
    REMOVE_EMPTY --> REMOVE_GOTO
    REMOVE_EMPTY_OLD --> REMOVE_GOTO
    
    REMOVE_GOTO --> ITERATE
    ITERATE --> GET_DST
    GET_DST --> GET_PREDS
    GET_PREDS --> UPDATE_EACH
    UPDATE_EACH --> OUTPUT
```

**Function Summary:**

| Function | Purpose | Constraints |
|----------|---------|-------------|
| `mba_deep_cleaning` | Orchestrates full cleanup pass | Requires `maturity >= MMAT_CALLS` [src/d810/hexrays/cfg_utils.py:608-626]() |
| `mba_remove_simple_goto_blocks` | Removes blocks that only contain a goto | None [src/d810/hexrays/cfg_utils.py:628-656]() |
| `ensure_last_block_is_goto` | Ensures proper termination | None [src/d810/hexrays/cfg_utils.py:658-675]() |
| `ensure_child_has_an_unconditional_father` | Fixes conditional predecessor issues | Creates intermediate blocks [src/d810/hexrays/cfg_utils.py:702-763]() |

**Sources**: [src/d810/hexrays/cfg_utils.py:592-763]()

## Query and Verification Utilities

The module provides query functions for CFG inspection and a robust verification function that produces diagnostic output on failure.

### Verification and Failure Artifacts

The `safe_verify` function [src/d810/hexrays/cfg_utils.py:133-171]() wraps `mba.verify(True)` with error handling. On verification failure, it calls `capture_failure_artifact` to emit a JSON snapshot of the corrupted MBA state.

**Diagnostic Workflow:**
1. `safe_verify` triggers a `RuntimeError` on MBA inconsistency [src/d810/hexrays/cfg_utils.py:143-144]().
2. `capture_failure_artifact` serializes the current MBA, focus blocks, and metadata to `~/.idapro/logs/d810_logs/verify_failures` [src/d810/hexrays/cfg_utils.py:145-152]().
3. Developers use `tools/analyze_verify_failures.py` to triage the artifacts and identify structural signals like orphans or empty blocks [tools/analyze_verify_failures.py:176-208]().

### Query Functions

```mermaid
graph LR
    subgraph "Block Classification"
        IS_COND["is_conditional_jump<br/>CONDITIONAL_JUMP_OPCODES"]
        IS_IND["is_indirect_jump<br/>m_ijmp check"]
    end
    
    subgraph "Block Location"
        BY_ADDR["get_block_serials_by_address<br/>Exact match on blk.start"]
        BY_RANGE["get_block_serials_by_address_range<br/>Range check blk.start-blk.end"]
    end
    
    subgraph "Block Information"
        LOG_INFO["log_block_info<br/>Pretty print block"]
        PRINTER["block_printer<br/>Format microcode"]
    end
```

**Sources**: [src/d810/hexrays/cfg_utils.py:133-171](), [tools/analyze_verify_failures.py:1-71](), [src/d810/hexrays/cfg_utils.py:562-590]()

## Common Pitfalls and Best Practices

### Bookkeeping Requirements

Every CFG modification must update both successor and predecessor sets. Forgetting either operation leads to verification failures or internal errors.

### Maturity Constraints

Several operations have maturity requirements:
- **Call block modifications**: Before `MMAT_CALLS`, use `change_1way_call_block_successor` [src/d810/hexrays/cfg_utils.py:285-327]().
- **Graph cleanup**: `mba_deep_cleaning` requires `maturity >= MMAT_CALLS` [src/d810/hexrays/cfg_utils.py:609-612]().

### Mark Lists Dirty

After any modification, mark lists dirty to invalidate cached use-def chains. This is critical for preventing IDA internal errors where cached lists become inconsistent with the actual CFG structure [src/d810/hexrays/cfg_utils.py:449-451]().

**Sources**: [src/d810/hexrays/cfg_utils.py:103-120](), [src/d810/hexrays/cfg_utils.py:285-327](), [src/d810/hexrays/cfg_utils.py:608-626]()

---

# Page: Extensibility

# Extensibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/d810/conf/bogus_loops.json](src/d810/conf/bogus_loops.json)
- [src/d810/conf/default_unflattening_approov.json](src/d810/conf/default_unflattening_approov.json)
- [src/d810/conf/default_unflattening_ollvm.json](src/d810/conf/default_unflattening_ollvm.json)
- [src/d810/conf/default_unflattening_switch_case.json](src/d810/conf/default_unflattening_switch_case.json)
- [src/d810/conf/example_libobfuscated.json](src/d810/conf/example_libobfuscated.json)
- [src/d810/conf/flatfold.json](src/d810/conf/flatfold.json)
- [tests/system/runtime/optimizers/microcode/flow/test_mba_state_preconditioner.py](tests/system/runtime/optimizers/microcode/flow/test_mba_state_preconditioner.py)
- [tests/unit/test_registry_compilation.py](tests/unit/test_registry_compilation.py)

</details>



D810 is designed with extensibility as a core principle, enabling developers to add custom deobfuscation rules and configurations without modifying the plugin's core code. This page explains the registry system that powers automatic rule discovery, how to create custom optimization rules, and how to organize them into reusable project configurations.

For implementing specific rule types, see [Creating Instruction Rules](#6.2) and [Creating Block Rules](#6.3). For understanding how rules are applied during decompilation, see [Instruction-Level Optimization](#4.1) and [Block-Level Optimization](#4.2).

---

## Registry System Architecture

D810 uses a metaclass-based registry system that automatically discovers and registers all optimization rules at import time. This eliminates the need for manual registration and enables dynamic extension through Python's inheritance mechanism.

### Core Components

The registry system consists of three primary components:

| Component | Purpose | Location |
|-----------|---------|----------|
| `Registry` | Metaclass that maintains per-class registries | [src/d810/registry.py:258-285]() |
| `Registrant` | Base class providing auto-registration behavior | [src/d810/registry.py:286-426]() |
| `FilterableGenerator` | Query interface for filtering registered classes | [src/d810/registry.py:230-256]() |

**How Auto-Registration Works**

```mermaid
graph TB
    subgraph "Class Definition Phase"
        DEF["Rule Class Defined<br/>class MyRule(InstructionOptimizationRule)"]
        INIT["__init_subclass__ Called"]
        VISIT["Traverse Parent Bases"]
        CHECK["Is Parent a Direct Registrant?"]
    end
    
    subgraph "Registration Phase"
        KEY["Generate Key<br/>registrant_name or __name__"]
        NORM["Normalize Key<br/>.lower()"]
        POP["Remove Lazy Entry"]
        ADD["Add to Parent Registry"]
    end
    
    subgraph "Retrieval Phase"
        QUERY["D810State.load()<br/>Query Registry"]
        FILTER["FilterableGenerator<br/>Apply Predicates"]
        INST["Instantiate Filtered Classes"]
    end
    
    DEF --> INIT
    INIT --> VISIT
    VISIT --> CHECK
    CHECK -->|Yes| KEY
    CHECK -->|No, continue| VISIT
    KEY --> NORM
    NORM --> POP
    POP --> ADD
    
    ADD -.->|Runtime| QUERY
    QUERY --> FILTER
    FILTER --> INST
    
    style DEF fill:#e1f5ff
    style ADD fill:#e1ffe1
    style INST fill:#fff4e1
```

**Registry Metaclass Registration Flow**

Sources: [src/d810/registry.py:258-340]()

The `Registry` metaclass ([src/d810/registry.py:258-285]()) creates isolated registry dictionaries for each direct subclass of `Registrant`. When a new class is defined, `__init_subclass__` ([src/d810/registry.py:298-312]()) traverses its inheritance hierarchy and registers it with every immediate `Registrant` parent.

### Rule Discovery at Runtime

When D810 initializes, `D810State.load()` queries the registry to discover all available rules. The `D810State` class builds lists of all known rules by iterating through registry values and filtering out abstract base classes ([src/d810/manager.py:281-290]()).

```mermaid
graph LR
    subgraph "D810State Initialization"
        LOAD["D810State.load()"]
        INS_QUERY["Query InstructionOptimizationRule.registry"]
        BLK_QUERY["Query FlowOptimizationRule.registry"]
        FILTER["Filter Abstract Classes"]
    end
    
    subgraph "Registry Contents"
        INS_REG["InstructionOptimizationRule.registry<br/>{name: class}"]
        BLK_REG["FlowOptimizationRule.registry<br/>{name: class}"]
    end
    
    subgraph "State Storage"
        KNOWN_INS["known_ins_rules: list[instance]"]
        KNOWN_BLK["known_blk_rules: list[instance]"]
    end
    
    LOAD --> INS_QUERY
    LOAD --> BLK_QUERY
    INS_QUERY --> INS_REG
    BLK_QUERY --> BLK_REG
    INS_REG --> FILTER
    BLK_REG --> FILTER
    FILTER --> KNOWN_INS
    FILTER --> KNOWN_BLK
```

**Rule Discovery and Instantiation**

Sources: [src/d810/manager.py:280-291]()

### Compilation and Invalidation

To optimize performance, the registry system supports a compiled view mechanism. This is particularly important for pattern-based optimizers where rule compilation (building search structures) is expensive.

*   **Generation Counter**: The optimizer maintains a `_generation` counter that increments whenever rules are added or removed ([tests/unit/test_registry_compilation.py:44-54]()).
*   **Compiled View**: A `CompiledRuleView` ([tests/unit/test_registry_compilation.py:24-34]()) caches the state. If the generation doesn't match, the view is rebuilt ([tests/unit/test_registry_compilation.py:55-60]()).

---

## Creating Custom Optimization Rules

All optimization rules inherit from a common base class that implements the `Registrant` pattern. For details, see [Registry and Auto-Registration](#6.1).

### Rule Base Class Hierarchy

```mermaid
graph TB
    REGISTRANT["Registrant<br/>metaclass=Registry"]
    OPT_BASE["OptimizationRule<br/>Abstract Base"]
    
    INS_BASE["InstructionOptimizationRule<br/>Microcode Instruction Rules"]
    BLK_BASE["FlowOptimizationRule<br/>Control Flow Rules"]
    
    PATTERN["PatternMatchingRule<br/>Pattern-based transforms"]
    PEEPHOLE["PeepholeSimplificationRule<br/>Local simplifications"]
    CONST_PROP["StackVariableConstantPropagationRule<br/>Dataflow analysis"]
    UNFLATTEN["GenericDispatcherUnflatteningRule<br/>CFG recovery"]
    
    REGISTRANT --> OPT_BASE
    OPT_BASE --> INS_BASE
    OPT_BASE --> BLK_BASE
    
    INS_BASE --> PATTERN
    INS_BASE --> PEEPHOLE
    BLK_BASE --> CONST_PROP
    BLK_BASE --> UNFLATTEN
    
    style REGISTRANT fill:#e1f5ff
    style OPT_BASE fill:#fff4e1
    style INS_BASE fill:#e1ffe1
    style BLK_BASE fill:#e1ffe1
```

**Optimization Rule Type Hierarchy**

Sources: [src/d810/optimizers/microcode/instructions/handler.py](), [src/d810/optimizers/microcode/flow/handler.py]()

For tutorials on implementing these, see [Creating Instruction Rules](#6.2) and [Creating Block Rules](#6.3).

---

## Configuration Profiles

Project configurations define which rules are activated and how they are configured. These are defined in JSON files. For a full reference, see [Configuration Profiles](#6.4).

### ProjectConfiguration Structure

A `ProjectConfiguration` ([src/d810/conf/__init__.py:48-118]()) allows granular control over rules. For example, `example_libobfuscated.json` activates hundreds of rules ([src/d810/conf/example_libobfuscated.json:3-102]()) and provides specific parameters for others like `FoldReadonlyDataRule` ([src/d810/conf/example_libobfuscated.json:12-20]()).

**Rule Configuration Matching**

Sources: [src/d810/manager.py:199-236](), [src/d810/conf/flatfold.json:3-37]()

The matching logic iterates through all known rules and activates those listed in the project configuration with `is_activated: true` ([src/d810/manager.py:205-227]()).

### Specialized Configurations

D810 provides specialized configurations for different obfuscation patterns:
*   **O-LLVM**: `default_unflattening_ollvm.json` ([src/d810/conf/default_unflattening_ollvm.json:1-324]())
*   **Tigress**: `default_unflattening_switch_case.json` ([src/d810/conf/default_unflattening_switch_case.json:1-324]())
*   **Bogus Loops**: `bogus_loops.json` which specifically enables the `BadWhileLoop` rule ([src/d810/conf/bogus_loops.json:23-26]()).

---

## Hot-Reload System for Development

D810 includes a sophisticated hot-reload system powered by dependency graph analysis, enabling rapid iteration during rule development without restarting IDA.

### Reload Mechanism

The reload process ([src/D810.py:808-830]()):
1.  **Unload current state**: Unhook decompilation callbacks and clean up.
2.  **Build dependency graph**: Scan all Python files in `d810` package ([src/D810.py:45-432]()).
3.  **Topological sort**: Order modules to respect dependencies.
4.  **Reload in order**: Call `importlib.reload()` for each module.
5.  **Re-initialize**: Create fresh `D810State` instance and reload.

For more details on setting up a development environment, see [Hot Reloading](#7.3).

---

## Summary

D810's extensibility is built on three pillars:

1.  **Registry System**: Automatic discovery via metaclass registration ([src/d810/registry.py:258-426]()). For details, see [Registry and Auto-Registration](#6.1).
2.  **Configuration Profiles**: JSON-based rule activation and configuration ([src/d810/conf/__init__.py]()). For details, see [Configuration Profiles](#6.4).
3.  **Optimization Templates**: Base classes for Instruction and Block rules. For details, see [Creating Instruction Rules](#6.2) and [Creating Block Rules](#6.3).

By inheriting from `InstructionOptimizationRule` or `FlowOptimizationRule` and creating a configuration JSON, developers can extend D810's capabilities without modifying core code.

---

# Page: Registry and Auto-Registration

# Registry and Auto-Registration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/d810/mba/rules/__init__.py](src/d810/mba/rules/__init__.py)
- [src/d810/mba/rules/_base.py](src/d810/mba/rules/_base.py)
- [src/d810/optimizers/microcode/instructions/analysis/handler.py](src/d810/optimizers/microcode/instructions/analysis/handler.py)
- [src/d810/optimizers/microcode/instructions/chain/handler.py](src/d810/optimizers/microcode/instructions/chain/handler.py)
- [src/d810/optimizers/microcode/instructions/early/handler.py](src/d810/optimizers/microcode/instructions/early/handler.py)
- [src/d810/optimizers/microcode/instructions/egraph/egglog_handler.py](src/d810/optimizers/microcode/instructions/egraph/egglog_handler.py)
- [src/d810/optimizers/microcode/instructions/egraph/handler.py](src/d810/optimizers/microcode/instructions/egraph/handler.py)
- [src/d810/optimizers/microcode/instructions/pattern_matching/experimental.py](src/d810/optimizers/microcode/instructions/pattern_matching/experimental.py)
- [src/d810/optimizers/microcode/instructions/peephole/handler.py](src/d810/optimizers/microcode/instructions/peephole/handler.py)
- [src/d810/optimizers/microcode/instructions/z3/handler.py](src/d810/optimizers/microcode/instructions/z3/handler.py)
- [tests/unit/test_registry_compilation.py](tests/unit/test_registry_compilation.py)

</details>



## Purpose and Scope

This page documents D810's **auto-registration system**, a metaclass-based mechanism that enables dynamic discovery of optimization rules without requiring manual registration code. Any class that inherits from `Registrant` is automatically tracked in a per-hierarchy registry, allowing the plugin to discover and instantiate rules at runtime. This system is crucial for the plugin's extensibility, as it allows new optimization rules (including Z3-based and symbolic rules) to be integrated simply by defining them in the appropriate package.

For information about how discovered rules are filtered and activated based on project configurations, see [Configuration Profiles](#6.4). For tutorials on creating specific rule types, see [Creating Instruction Rules](#6.2) and [Creating Block Rules](#6.3).

---

## System Overview

The registry system solves a fundamental extensibility problem: how can D810 discover new optimization rules without hardcoding their names? The solution uses Python's metaclass mechanism to automatically register classes at import time, creating a "registry" data structure that maps names to class objects.

**Key Features:**
- **Zero-boilerplate registration**: Subclassing `Registrant` automatically registers the class.
- **Hierarchy isolation**: Each direct `Registrant` subclass maintains its own registry.
- **Lazy loading**: Classes can be registered as thunks for deferred instantiation [src/d810/mba/rules/_base.py:11-14]().
- **Generation-based Invalidation**: Optimizers can track a "generation" counter to detect when the registry has changed, triggering a rebuild of expensive structures like pattern matchers [tests/unit/test_registry_compilation.py:24-33]().
- **Chainable filtering**: `FilterableGenerator` enables building complex selection criteria.
- **Name-based lookup**: Classes can be retrieved by their `registrant_name` attribute.

Sources: [src/d810/registry.py:1-499](), [src/d810/mba/rules/_base.py:11-24](), [tests/unit/test_registry_compilation.py:1-35]()

---

## Core Components

### Registrant Base Class

The `Registrant` class is the foundation of the auto-registration system. Any class that inherits from it (even indirectly) is automatically tracked.

**Class Variables:**
| Variable | Type | Purpose |
|----------|------|---------|
| `registrant_name` | `ClassVar[str]` | Optional custom name for lookup (defaults to class name) |
| `registry` | `ClassVar[dict[str, type]]` | Dictionary mapping normalized names to class objects |
| `lazy_registry` | `ClassVar[dict[str, Thunk[type]]]` | Dictionary of deferred registrations |

**Key Methods:**
- `register(cls, alt)` - Manually register a class (called automatically by `__init_subclass__`).
- `lazy_register(cls, load)` - Register a factory function for deferred loading.
- `get(cls, name)` - Retrieve a registered class by name, triggering lazy load if needed.
- `all(cls)` - Return all concrete subclasses in the registry.
- `get_subclasses(cls, base)` - Recursively collect subclasses of a given base.
- `filter(cls, predicate)` - Start a chain of filters over registered classes.

Sources: [src/d810/registry.py:286-426]()

### Registry Metaclass

The `Registry` metaclass manages per-class registry creation. When a new class is defined that directly inherits from `Registrant`, the metaclass gives it fresh `registry` and `lazy_registry` dictionaries. This ensures that sibling hierarchies (e.g., Instruction Rules vs. Block Rules) don't accidentally share registries.

```mermaid
graph TB
    subgraph "Metaclass Initialization"
        META["Registry<br/>(metaclass)"]
        REG_SENT["Registrant<br/>(sentinel)"]
        
        META -->|"creates"| REG_SENT
        REG_SENT -.->|"defines interface"| REGISTRY_ATTR["ClassVar registry"]
        REG_SENT -.->|"defines interface"| LAZY_ATTR["ClassVar lazy_registry"]
    end
    
    subgraph "Direct Subclasses (get own registries)"
        DIRECT_A["InstructionOptimizationRule"]
        DIRECT_B["FlowOptimizationRule"]
        DIRECT_C["VerifiableRule"]
        
        REG_SENT -->|"subclass"| DIRECT_A
        REG_SENT -->|"subclass"| DIRECT_B
        REG_SENT -->|"subclass"| DIRECT_C
        
        DIRECT_A -.->|"owns"| REG_A["registry: {}"]
        DIRECT_B -.->|"owns"| REG_B["registry: {}"]
        DIRECT_C -.->|"owns"| REG_C["registry: {}"]
    end
    
    subgraph "Further Subclasses (share parent registry)"
        PATTERN["PatternMatchingRule"]
        Z3_RULE["Z3Rule"]
        MBA_RULE["Xor_HackersDelight1"]
        
        DIRECT_A -->|"subclass"| PATTERN
        DIRECT_A -->|"subclass"| Z3_RULE
        DIRECT_C -->|"subclass"| MBA_RULE
        
        PATTERN -->|"registers in"| REG_A
        Z3_RULE -->|"registers in"| REG_A
        MBA_RULE -->|"registers in"| REG_C
    end
    
    style META fill:#f9f9f9
    style REG_SENT fill:#e1f5ff
    style DIRECT_A fill:#fff4e1
    style DIRECT_B fill:#fff4e1
    style DIRECT_C fill:#fff4e1
```

**Title:** Registry Hierarchy and Isolation

Sources: [src/d810/registry.py:258-284](), [src/d810/optimizers/microcode/instructions/z3/handler.py:13-19](), [src/d810/mba/rules/_base.py:105-110]()

---

## Auto-Registration Mechanism

### Registration Flow

When a Python class is defined, the interpreter calls special lifecycle hooks. D810's registry system hooks into `__init_subclass__`, which is invoked whenever a class is subclassed.

```mermaid
sequenceDiagram
    participant Python as "Python Interpreter"
    participant Meta as "Registry Metaclass"
    participant InitSub as "__init_subclass__"
    participant Registry as "Parent Registries"
    
    Python->>Meta: class NewRule(PatternMatchingRule)
    Meta->>Meta: __init__() creates class object
    Meta->>InitSub: Invoke __init_subclass__()
    
    InitSub->>InitSub: Walk MRO to find Registrant parents
    
    loop For each Registrant base
        InitSub->>Registry: base.register(NewRule)
        Registry->>Registry: keyof(NewRule) → name
        Registry->>Registry: normalize_key(name) → key
        Registry->>Registry: registry[key] = NewRule
    end
    
    InitSub-->>Python: Registration complete
```

**Title:** Class Registration Lifecycle

The `__init_subclass__` method walks the Method Resolution Order (MRO) to find every immediate `Registrant` parent and registers the new class in each one's registry.

Sources: [src/d810/registry.py:298-312]()

### Compiled Rule Views and Invalidation

To maintain performance, especially when using complex pattern storage, D810 uses a `CompiledRuleView`. This mechanism tracks a `generation` counter that is incremented whenever rules are added or removed.

| Class/Method | Purpose |
|--------------|---------|
| `CompiledRuleView` | Dataclass containing the compiled state, generation, and rule count [tests/unit/test_registry_compilation.py:24-33](). |
| `MockOptimizer.add_rule()` | Increments the internal `_generation` counter, marking the current view as stale [tests/unit/test_registry_compilation.py:44-48](). |
| `MockOptimizer.get_compiled_view()` | Returns the cached view if the generation matches, otherwise triggers a rebuild [tests/unit/test_registry_compilation.py:55-59](). |

Sources: [tests/unit/test_registry_compilation.py:24-72]()

---

## Lazy Registration

For performance and environment compatibility, the registry supports **lazy registration**. This is particularly useful for rules that might depend on heavy backends like Z3 or Egglog, or for unit testing where IDA imports must be avoided [src/d810/mba/rules/_base.py:11-14]().

### Lazy Registration API

```python
# Force load all lazily registered rules into the main registry
VerifiableRule.resolve_lazy_rules() [src/d810/mba/rules/_base.py:158-165]()

# Resolve and instantiate all rules
instances = VerifiableRule.instantiate_all() [src/d810/mba/rules/_base.py:168-180]()
```

**Lazy Load Flow:**
1. `lazy_register(load)` stores the thunk in `lazy_registry`.
2. When `get(name)` or `resolve_lazy_rules()` is called, it checks `lazy_registry`.
3. It calls the factory function to obtain the class and moves it to the main `registry`.

Sources: [src/d810/registry.py:342-358](), [src/d810/mba/rules/_base.py:158-180]()

---

## Rule Discovery and Filtering

### Instruction Optimizer Specialization

Different optimizers use the registry to populate their `RULE_CLASSES`. For example:
- `Z3Optimizer` expects `Z3Rule` subclasses [src/d810/optimizers/microcode/instructions/z3/handler.py:55-56]().
- `ChainOptimizer` expects `ChainSimplificationRule` subclasses [src/d810/optimizers/microcode/instructions/chain/handler.py:20-21]().
- `PeepholeOptimizer` expects `PeepholeSimplificationRule` subclasses [src/d810/optimizers/microcode/instructions/peephole/handler.py:18-19]().

### Opcode Pre-Filtering

To optimize performance, `InstructionOptimizer` subclasses often filter rules based on the instruction opcode. For instance, `Z3Optimizer` tracks `_allowed_root_opcodes` by inspecting the `PATTERN` attribute of added rules [src/d810/optimizers/microcode/instructions/z3/handler.py:64-83](). If a rule has no fixed pattern (e.g., custom logic), the pre-filter is disabled [src/d810/optimizers/microcode/instructions/z3/handler.py:70-75]().

Sources: [src/d810/optimizers/microcode/instructions/z3/handler.py:55-83](), [src/d810/optimizers/microcode/instructions/chain/handler.py:20-27]()

---

## Usage Patterns

### Creating a Registrable MBA Rule

To create a new symbolic MBA rule using the DSL that automatically registers:

```python
from d810.mba.dsl import Var
from d810.mba.rules import VerifiableRule

class MyXorRule(VerifiableRule):
    """Simplifies (x | y) - (x & y) to x ^ y."""
    x, y = Var("x"), Var("y")
    PATTERN = (x | y) - (x & y)
    REPLACEMENT = x ^ y
```
This rule is automatically added to `VerifiableRule.registry` via the `Registrant` metaclass [src/d810/mba/rules/_base.py:105-110]().

### Registry-to-Code Mapping

The following diagram bridges the natural language concepts to specific code entities in the registration system.

```mermaid
graph LR
    subgraph "Natural Language"
        AUTO["Auto-Registration"]
        LAZY["Lazy Loading"]
        FILTER["Rule Filtering"]
        INVAL["Cache Invalidation"]
    end

    subgraph "Code Entity Space"
        REG_CLASS["Registrant.__init_subclass__"]
        LAZY_METH["Registrant.lazy_register"]
        FILT_GEN["FilterableGenerator"]
        GEN_COUNT["MockOptimizer._generation"]
    end

    AUTO --- REG_CLASS
    LAZY --- LAZY_METH
    FILTER --- FILT_GEN
    INVAL --- GEN_COUNT
```

**Title:** Conceptual Mapping to Implementation

Sources: [src/d810/registry.py:230-256](), [src/d810/registry.py:298-312](), [src/d810/registry.py:342-346](), [tests/unit/test_registry_compilation.py:41-47]()

---

## Summary

The registry system provides D810 with a powerful, zero-boilerplate mechanism for discovering optimization rules. By combining the `Registrant` pattern with lazy loading and generation tracking, the plugin ensures that rule discovery is efficient, testable outside of IDA, and compatible with dynamic features like hot-reloading.

Sources: [src/d810/registry.py:1-499](), [src/d810/mba/rules/_base.py:11-24](), [tests/unit/test_registry_compilation.py:1-72]()

---

# Page: Creating Instruction Rules

# Creating Instruction Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/d810/expr/ast.py](src/d810/expr/ast.py)
- [src/d810/expr/p_ast.py](src/d810/expr/p_ast.py)
- [src/d810/expr/z3_utils.py](src/d810/expr/z3_utils.py)
- [src/d810/mba/rules/__init__.py](src/d810/mba/rules/__init__.py)
- [src/d810/mba/rules/_base.py](src/d810/mba/rules/_base.py)
- [src/d810/mba/rules/add.py](src/d810/mba/rules/add.py)
- [src/d810/mba/rules/and_.py](src/d810/mba/rules/and_.py)
- [src/d810/mba/rules/bnot.py](src/d810/mba/rules/bnot.py)
- [src/d810/mba/rules/cst.py](src/d810/mba/rules/cst.py)
- [src/d810/mba/rules/hodur.py](src/d810/mba/rules/hodur.py)
- [src/d810/mba/rules/misc.py](src/d810/mba/rules/misc.py)
- [src/d810/mba/rules/mov.py](src/d810/mba/rules/mov.py)
- [src/d810/mba/rules/mul.py](src/d810/mba/rules/mul.py)
- [src/d810/mba/rules/neg.py](src/d810/mba/rules/neg.py)
- [src/d810/mba/rules/or_.py](src/d810/mba/rules/or_.py)
- [src/d810/mba/rules/predicates.py](src/d810/mba/rules/predicates.py)
- [src/d810/mba/rules/sub.py](src/d810/mba/rules/sub.py)
- [src/d810/mba/rules/xor.py](src/d810/mba/rules/xor.py)
- [src/d810/optimizers/microcode/instructions/pattern_matching/handler.py](src/d810/optimizers/microcode/instructions/pattern_matching/handler.py)
- [src/d810/speedups/expr/c_ast.pyx](src/d810/speedups/expr/c_ast.pyx)

</details>



This page provides a step-by-step guide for implementing custom instruction-level optimization rules in D810. Instruction rules operate on individual microcode instructions (`minsn_t`) and are applied during Hex-Rays' decompilation process.

For information about block-level rules that restructure control flow graphs, see [Creating Block Rules](#6.3). For understanding how rules are automatically discovered and registered, see [Registry and Auto-Registration](#6.1).

---

## Instruction Rule Types

D810 supports two main categories of instruction-level optimization rules:

| Rule Type | Base Class | Use Case | Pattern Definition |
|-----------|-----------|----------|-------------------|
| **Pattern Matching Rules** | `PatternMatchingRule` | Transform expressions matching a specific AST pattern | Declarative via `PATTERN` and `REPLACEMENT_PATTERN` properties |
| **Peephole Rules** | `PeepholeSimplificationRule` | Direct microcode manipulation, constant folding, helper inlining | Imperative via `check_and_replace()` method |
| **Verifiable Rules** | `VerifiableRule` | Symbolic patterns automatically verified via Z3 SMT solver | Declarative DSL with verification hooks |

Pattern matching rules are preferred when the transformation can be expressed as a structural pattern (e.g., `(x XOR -1) => NOT x`). Peephole rules provide more flexibility for complex logic like evaluating helper functions or reading from memory segments. Verifiable rules provide the highest level of assurance by proving equivalence using Z3.

**Sources:** [src/d810/optimizers/microcode/instructions/handler.py:20-141](), [src/d810/optimizers/microcode/instructions/pattern_matching/handler.py:21-95](), [src/d810/mba/rules/_base.py:12-20]()

---

## Rule Class Hierarchy

```mermaid
classDiagram
    class Registrant {
        <<metaclass: Registry>>
        +registry: dict
        +lazy_registry: dict
        +register(alt)
        +get(name)
    }
    
    class OptimizationRule {
        +NAME: str
        +DESCRIPTION: str
        +maturities: list
        +config: dict
        +configure(kwargs)
    }
    
    class InstructionOptimizationRule {
        <<abstract>>
        +check_and_replace(blk, ins)*
    }
    
    class GenericPatternRule {
        +PATTERN: AstNode*
        +REPLACEMENT_PATTERN: AstNode*
        +PATTERNS: list~AstNode~
        +pattern_candidates: list
        +check_candidate(candidate)*
        +get_replacement(candidate)
        +get_valid_candidates(ins)
    }
    
    class PatternMatchingRule {
        +FUZZ_PATTERN: bool
        +fuzz_pattern: bool
        +_generate_pattern_candidates()
        +check_pattern_and_replace(pattern, ast)
    }
    
    class VerifiableRule {
        +SKIP_VERIFICATION: bool
        +KNOWN_INCORRECT: bool
        +CONSTRAINTS: list
        +PATTERN: SymbolicExpression
        +REPLACEMENT: SymbolicExpression
    }
    
    class PeepholeSimplificationRule {
        +check_and_replace(blk, ins)*
    }
    
    Registrant <|-- OptimizationRule
    OptimizationRule <|-- InstructionOptimizationRule
    InstructionOptimizationRule <|-- GenericPatternRule
    InstructionOptimizationRule <|-- PeepholeSimplificationRule
    GenericPatternRule <|-- PatternMatchingRule
    PatternMatchingRule <|-- VerifiableRule
    
    Registrant : [src/d810/registry.py:258-426]()
    OptimizationRule : [src/d810/optimizers/microcode/handler.py:29-36]()
    PatternMatchingRule : [src/d810/optimizers/microcode/instructions/pattern_matching/handler.py:57-131]()
    VerifiableRule : [src/d810/mba/rules/_base.py:12-20]()
```

All instruction rules inherit from `InstructionOptimizationRule`, which itself inherits from both `OptimizationRule` and `Registrant`. The `Registrant` base class provides automatic registration via the `Registry` metaclass, ensuring your rule is discovered without manual registration code.

**Sources:** [src/d810/optimizers/microcode/instructions/handler.py:20-141](), [src/d810/registry.py:258-426]()

---

## Creating Pattern Matching Rules

Pattern matching rules use D810's AST representation to declaratively define transformations. The AST system converts Hex-Rays microcode into a tree structure that supports pattern matching and symbolic manipulation.

### Step 1: Define the Rule Class

Create a new Python file in the appropriate subdirectory (e.g., `src/d810/optimizers/microcode/instructions/pattern_matching/`) and define your rule class:

```python
from d810.expr.ast import AstNode, AstLeaf, AstConstant
from d810.optimizers.microcode.instructions.pattern_matching.handler import PatternMatchingRule
from ida_hexrays import *

class MyXorSimplificationRule(PatternMatchingRule):
    """Simplify (x XOR -1) to (NOT x)"""
    
    DESCRIPTION = "(x XOR -1) => (NOT x)"
    NAME = "XorNegativeOneToNot"
```

By inheriting from `PatternMatchingRule` and `Registrant` (indirectly), your rule automatically registers itself when the module is imported. No manual registration is needed.

**Sources:** [src/d810/optimizers/microcode/instructions/pattern_matching/handler.py:21-95](), [src/d810/registry.py:286-313]()

### Step 2: Define the Pattern

Implement the `PATTERN` property to specify what instruction structure to match. Patterns are built using `AstNode`, `AstLeaf`, and `AstConstant`:

```python
@property
def PATTERN(self) -> AstNode:
    """Match: (x XOR -1)"""
    x = AstLeaf("x")
    minus_one = AstConstant(-1)
    return AstNode(m_xor, x, minus_one)
```

Pattern components:
- **`AstLeaf`**: Matches any sub-expression, captures it with the given name [src/d810/expr/ast.py:37-52]()
- **`AstConstant`**: Matches a specific constant value [src/d810/expr/ast.py:60-79]()
- **`AstNode`**: Matches an operation with specific opcode and operand structure [src/d810/expr/ast.py:17-35]()

The pattern uses symbolic names like `"x"` that will be bound to actual microcode operands when a match is found.

**Sources:** [src/d810/optimizers/microcode/instructions/handler.py:49-57](), [src/d810/expr/ast.py:1-166]()

### Step 3: Define the Replacement Pattern

Implement the `REPLACEMENT_PATTERN` property to specify the optimized form:

```python
@property
def REPLACEMENT_PATTERN(self) -> AstNode:
    """Produce: (NOT x)"""
    x = AstLeaf("x")
    return AstNode(m_bnot, x)
```

The replacement pattern uses the same symbolic names as the original pattern. When a match is found, captured operands are automatically substituted into the replacement.

**Sources:** [src/d810/optimizers/microcode/instructions/handler.py:54-57]()

---

## Verifiable Rules with Z3

For complex Mixed Boolean-Arithmetic (MBA) expressions, D810 provides the `VerifiableRule` base class. These rules use a declarative DSL and are verified for correctness using the Z3 SMT solver during development or testing.

### Declarative DSL Example

Verifiable rules are typically located in `src/d810/mba/rules/`. They define patterns using overloaded operators:

```python
from d810.mba.dsl import Var, Const
from d810.mba.rules._base import VerifiableRule

x, y = Var("x_0"), Var("x_1")
TWO = Const("2", 2)

class Xor_HackersDelightRule_2(VerifiableRule):
    """Simplify: 2*(x | y) - (x + y) => x ^ y"""
    maturities = [2, 3, 4, 5]

    PATTERN = TWO * (x | y) - (x + y)
    REPLACEMENT = x ^ y

    DESCRIPTION = "Simplify 2*(x | y) - (x + y) to x ^ y"
    REFERENCE = "Hacker's Delight 2-13"
```

### Verification and Constraints

Rules can include constraints that are verified by Z3. If a rule is mathematically sound but too expensive for Z3 (e.g., many multiplications), it can be skipped.

```python
class CstSimplificationRule2(VerifiableRule):
    """Simplify OR of AND-XOR expressions with complementary masks."""
    c_1_1 = Const("c_1_1")
    c_1_2 = Const("c_1_2")
    c_2_1 = Const("c_2_1")
    c_2_2 = Const("c_2_2")
    c_res = Const("c_res")

    PATTERN = ((x ^ c_1_1) & c_2_1) | ((x ^ c_1_2) & c_2_2)
    REPLACEMENT = x ^ c_res

    CONSTRAINTS = [
        c_2_1 == ~c_2_2,  # Verification constraint
        c_res == (((c_1_1 ^ c_1_2) & c_2_1) ^ c_1_2)  # Computation constraint
    ]
```

**Sources:** [src/d810/mba/rules/xor.py:53-70](), [src/d810/mba/rules/cst.py:43-72](), [src/d810/expr/z3_utils.py:1-49]()

---

## Pattern Fuzzing and Variations

The `FUZZ_PATTERN` class variable controls automatic pattern generation. When enabled, D810 generates multiple equivalent patterns to handle different operand orderings and algebraic forms:

```mermaid
graph LR
    PATTERN["Original Pattern:<br/>(x + y)"]
    
    FUZZ["ast_generator()"]
    
    VAR1["Variation 1:<br/>(x + y)"]
    VAR2["Variation 2:<br/>(y + x)"]
    VAR3["Variation 3:<br/>(x - (-y))"]
    
    STORAGE["PatternStorage<br/>Hierarchical Index"]
    
    PATTERN --> FUZZ
    FUZZ --> VAR1
    FUZZ --> VAR2
    FUZZ --> VAR3
    
    VAR1 --> STORAGE
    VAR2 --> STORAGE
    VAR3 --> STORAGE
```

For commutative operations (XOR, OR, AND, MUL) and addition/subtraction, the fuzzer generates all semantically equivalent orderings. This ensures your rule matches regardless of how the decompiler orders operands.

**Sources:** [src/d810/optimizers/microcode/instructions/pattern_matching/handler.py:59-69](), [src/d810/optimizers/microcode/instructions/pattern_matching/handler.py:157-179]()

---

## Creating Peephole Rules

Peephole rules provide imperative control for transformations that require direct microcode manipulation, constant evaluation, or interaction with IDA's database.

### Step 1: Define the Rule Class

```python
from d810.optimizers.microcode.instructions.peephole.handler import PeepholeSimplificationRule
from ida_hexrays import *

class MyConstantFoldRule(PeepholeSimplificationRule):
    """Fold constant expressions at compile time"""
    
    DESCRIPTION = "Evaluate constant arithmetic operations"
    
    def __init__(self):
        super().__init__()
        self.maturities = [MMAT_LOCOPT, MMAT_CALLS]
```

### Step 2: Implement check_and_replace

The `check_and_replace()` method examines a microcode instruction and returns a replacement or `None`:

```python
def check_and_replace(
    self, 
    blk: mblock_t | None, 
    ins: minsn_t
) -> minsn_t | None:
    if ins.opcode != m_add:
        return None
    
    # Logic to check operands and return replacement...
    return None
```

**Sources:** [src/d810/optimizers/microcode/instructions/handler.py:113-141](), [src/d810/optimizers/microcode/instructions/peephole/constant_call.py:33-43]()

---

## Rule Processing Flow

```mermaid
graph TB
    START["Hex-Rays generates minsn_t"]
    
    MANAGER["InstructionOptimizerManager"]
    
    PATTERN_OPT["PatternOptimizer"]
    PEEPHOLE_OPT["Other InstructionOptimizers"]
    
    AST_CONV["minsn_to_ast()"]
    PATTERN_STORAGE["PatternStorage lookup"]
    RULE_LIST["Matching PatternMatchingRules"]
    
    PEEP_RULES["PeepholeSimplificationRules"]
    
    PATTERN_MATCH["check_pattern_and_replace()"]
    PEEP_CHECK["check_and_replace()"]
    
    REPLACE["Generate replacement minsn_t"]
    KEEP["Keep original"]
    
    START --> MANAGER
    
    MANAGER --> PATTERN_OPT
    MANAGER --> PEEPHOLE_OPT
    
    PATTERN_OPT --> AST_CONV
    AST_CONV --> PATTERN_STORAGE
    PATTERN_STORAGE --> RULE_LIST
    RULE_LIST --> PATTERN_MATCH
    
    PEEPHOLE_OPT --> PEEP_RULES
    PEEP_RULES --> PEEP_CHECK
    
    PATTERN_MATCH -->|Match| REPLACE
    PATTERN_MATCH -->|No match| KEEP
    
    PEEP_CHECK -->|Replacement| REPLACE
    PEEP_CHECK -->|None| KEEP

    MANAGER : [src/d810/optimizers/microcode/instructions/handler.py:185-227]()
    PATTERN_STORAGE : [src/d810/optimizers/microcode/instructions/pattern_matching/handler.py:157-179]()
    AST_CONV : [src/d810/expr/ast.py:113-130]()
```

**Sources:** [src/d810/optimizers/microcode/instructions/pattern_matching/handler.py:237-326](), [src/d810/optimizers/microcode/instructions/handler.py:185-227]()

---

## Maturity Levels and Rule Configuration

Rules can be configured to run at specific microcode maturity levels:

```python
class MyRule(PatternMatchingRule):
    def __init__(self):
        super().__init__()
        self.maturities = [
            MMAT_LOCOPT,   # Local optimization (early)
            MMAT_CALLS,    # After call analysis
            MMAT_GLBOPT1,  # Global optimization pass 1
        ]
```

| Maturity Level | When | Use For |
|----------------|------|---------|
| `MMAT_LOCOPT` | Early, local optimizations | Helper inlining, basic simplifications |
| `MMAT_CALLS` | After call analysis | Rules that need function signatures |
| `MMAT_GLBOPT1-3` | Global optimization passes | Complex transformations requiring dataflow |
| `MMAT_LVARS` | After local variable allocation | Rules that work with typed variables |

**Sources:** [src/d810/mba/rules/xor.py:17-18](), [src/d810/optimizers/microcode/handler.py:29-36]()

---

## Best Practices

- **Symbolic Verification:** Whenever possible, use `VerifiableRule` for MBA patterns. This allows Z3 to prove your logic is correct across all possible bit widths. [src/d810/mba/rules/_base.py:12-20]()
- **Fuzzing:** Keep `FUZZ_PATTERN = True` for commutative operations to avoid missing matches due to operand swapping. [src/d810/optimizers/microcode/instructions/pattern_matching/handler.py:59-69]()
- **Size Constraints:** In `check_candidate()`, verify that the sizes of matched operands make sense for the transformation. [src/d810/optimizers/microcode/instructions/pattern_matching/handler.py:127-128]()
- **Z3 Performance:** If a rule involves many multiplications, consider `SKIP_VERIFICATION = True` if it hangs the test suite. [src/d810/mba/rules/mul.py:45-51]()

**Sources:** [src/d810/mba/rules/mul.py:33-63](), [src/d810/mba/rules/xor.py:34-51](), [src/d810/expr/z3_utils.py:1-49]()

---

# Page: Creating Block Rules

# Creating Block Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/d810/expr/emulator.py](src/d810/expr/emulator.py)
- [src/d810/hexrays/cfg_utils.py](src/d810/hexrays/cfg_utils.py)
- [src/d810/hexrays/deferred_modifier.py](src/d810/hexrays/deferred_modifier.py)
- [src/d810/hexrays/ida_utils.py](src/d810/hexrays/ida_utils.py)
- [src/d810/hexrays/tracker.py](src/d810/hexrays/tracker.py)
- [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py](src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py)
- [src/d810/optimizers/microcode/flow/flattening/fix_pred_cond_jump_block.py](src/d810/optimizers/microcode/flow/flattening/fix_pred_cond_jump_block.py)
- [src/d810/optimizers/microcode/flow/flattening/generic.py](src/d810/optimizers/microcode/flow/flattening/generic.py)
- [src/d810/optimizers/microcode/flow/handler.py](src/d810/optimizers/microcode/flow/handler.py)
- [src/d810/optimizers/microcode/flow/jumps/handler.py](src/d810/optimizers/microcode/flow/jumps/handler.py)
- [src/d810/optimizers/microcode/handler.py](src/d810/optimizers/microcode/handler.py)
- [src/d810/optimizers/microcode/instructions/early/mem_read.py](src/d810/optimizers/microcode/instructions/early/mem_read.py)
- [src/d810/optimizers/microcode/instructions/handler.py](src/d810/optimizers/microcode/instructions/handler.py)
- [src/d810/optimizers/microcode/instructions/peephole/fold_readonlydata.py](src/d810/optimizers/microcode/instructions/peephole/fold_readonlydata.py)
- [src/d810/optimizers/microcode/instructions/peephole/local_const_propagation.py](src/d810/optimizers/microcode/instructions/peephole/local_const_propagation.py)
- [tests/system/runtime/test_optimizer_prefiltering.py](tests/system/runtime/test_optimizer_prefiltering.py)

</details>



This page provides a comprehensive tutorial for creating custom block-level optimization rules in D810-ng. Block rules extend `FlowOptimizationRule` and operate on entire basic blocks or control flow graphs (CFGs), enabling sophisticated transformations like constant propagation, control flow unflattening, and dispatcher resolution.

For creating simpler instruction-level rules that match and replace individual microcode instructions, see [Creating Instruction Rules](). For understanding the overall optimization framework, see [Block-Level Optimization]().

---

## Overview of Block Rules

Block rules are optimization passes that analyze and transform microcode at the **function level** or **CFG level**, rather than operating on individual instructions in isolation. They are invoked by the `BlockOptimizerManager` and run at specific microcode maturity levels.

### Key Characteristics

**Block rules can:**
- Analyze dataflow across multiple basic blocks.
- Modify control flow graph structure (add/remove edges, redirect successors).
- Perform fixed-point iteration over the entire function.
- Use emulation to resolve indirect jumps and dispatcher patterns.
- Track variable definitions and uses across block boundaries.

**Common use cases:**
- Constant propagation across basic blocks [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py:3-13]().
- Control flow unflattening (resolving obfuscated dispatchers) [src/d810/optimizers/microcode/flow/flattening/generic.py:2-7]().
- Fixing predecessors of conditional blocks [src/d810/optimizers/microcode/flow/flattening/fix_pred_cond_jump_block.py:3-4]().
- Folding constants from read-only data segments [src/d810/optimizers/microcode/instructions/peephole/fold_readonlydata.py:7-19]().

### Code Entity Bridge: Block Rule Architecture

```mermaid
graph TD
    subgraph "Block Rule Execution Context"
        MBA["mba_t<br/>(Function)"]
        BLK["mblock_t<br/>(Current Block)"]
        RULE["FlowOptimizationRule<br/>(Your Rule)"]
    end
    
    subgraph "Rule Capabilities"
        DATAFLOW["Dataflow Analysis<br/>GEN/KILL/IN/OUT"]
        EMULATE["Emulation<br/>MicroCodeInterpreter"]
        CFG_MOD["CFG Manipulation<br/>cfg_utils"]
        TRACK["Value Tracking<br/>MopTracker / MopHistory"]
    end
    
    BLK -->|"optimize(blk)"| RULE
    MBA -->|"accessed via blk.mba"| RULE
    
    RULE -->|"uses"| DATAFLOW
    RULE -->|"uses"| EMULATE
    RULE -->|"uses"| CFG_MOD
    RULE -->|"uses"| TRACK
    
    DATAFLOW -->|"modifies"| MBA
    CFG_MOD -->|"transforms"| MBA
```
**Sources:** [src/d810/optimizers/microcode/flow/handler.py:31-132](), [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py:36-153](), [src/d810/optimizers/microcode/flow/flattening/generic.py:89-90]()

---

## The FlowOptimizationRule Interface

All block rules must extend `FlowOptimizationRule` [src/d810/optimizers/microcode/flow/handler.py:31]() and implement the `optimize` method.

### Core Methods and Attributes

| Member | Purpose | Required |
|--------|---------|----------|
| `optimize(blk: mblock_t) -> int` | Main entry point; analyzes and transforms the block. | ✓ Yes |
| `maturities: list[int]` | List of maturity levels where the rule should execute. | ✓ Yes |
| `PRIORITY: FlowRulePriority` | Execution priority (higher runs earlier). | No |
| `USES_DEFERRED_CFG: bool` | Whether the rule uses the deferred modification pattern. | No |

### Rule Execution Flow

```mermaid
sequenceDiagram
    participant Manager as BlockOptimizerManager
    participant Rule as FlowOptimizationRule
    participant MBA as mba_t
    participant Block as mblock_t
    
    Manager->>Rule: optimize(blk)
    Rule->>Block: analyze instructions
    Rule->>MBA: perform dataflow analysis
    alt CFG Modification Needed
        Rule->>MBA: queue changes via DeferredGraphModifier
        Rule->>Rule: _apply_queued_modifications()
    end
    Rule-->>Manager: nb_changes
    
    Manager->>MBA: verify() if changes made
```
**Sources:** [src/d810/optimizers/microcode/flow/handler.py:31-132](), [src/d810/optimizers/microcode/flow/flattening/fix_pred_cond_jump_block.py:165-184]()

---

## CFG Modification Patterns

D810-ng supports two patterns for modifying the Control Flow Graph.

### 1. Deferred Modification (Recommended)
This pattern separates analysis from modification to prevent issues when iterating over a graph that is being changed [src/d810/hexrays/deferred_modifier.py:4-12]().

**Implementation Pattern:** [src/d810/hexrays/deferred_modifier.py:36-107]()
1. **Initialize** a `DeferredGraphModifier` with the current `mba_t`.
2. **Analyze** the blocks and queue modifications using methods like `queue_goto_change` or `queue_target_change`.
3. **Apply** the modifications atomically at the end of the pass.

### 2. Immediate Modification
Used for simple, isolated changes where the rule does not iterate over multiple blocks.
**Utilities:** `change_1way_block_successor` [src/d810/hexrays/cfg_utils.py:179](), `create_block` [src/d810/hexrays/cfg_utils.py:408](), and `duplicate_block` [src/d810/hexrays/cfg_utils.py:510]().

**Sources:** [src/d810/hexrays/deferred_modifier.py:1-107](), [src/d810/hexrays/cfg_utils.py:1-575]()

---

## Dataflow Analysis Pattern

Many block rules, such as `StackVariableConstantPropagationRule`, use forward dataflow analysis to discover constants [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py:3-13]().

### Analysis Lifecycle

1. **Phase A (Dataflow):** Classic forward dataflow (GEN/KILL) to find constants assigned across the function [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py:187-188]().
2. **Phase B (Rewrite):** Fixed-point iteration to rewrite instructions with discovered constants [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py:155-166]().

```mermaid
graph TB
    subgraph "Phase A: Dataflow Analysis"
        INIT["Initialize IN/OUT maps"]
        WORK["Worklist algorithm<br/>Fixed-point iteration"]
        TRANS["Transfer function<br/>Apply GEN/KILL"]
    end
    
    subgraph "Phase B: Rewrite"
        REWRITE["Rewrite instructions<br/>with known constants"]
        VERIFY["safe_verify(mba)"]
    end
    
    INIT --> WORK
    WORK --> TRANS
    TRANS -->|"repeat until stable"| WORK
    WORK -->|"done"| REWRITE
    REWRITE --> VERIFY
```
**Sources:** [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py:155-205]()

---

## Value Tracking and Emulation

For unflattening, rules often need to track values backward to resolve dispatchers.

### MopTracker and MopHistory
`MopTracker` is used to find instructions defining a specific operand (`mop_t`) [src/d810/hexrays/tracker.py:34-40](). It returns `MopHistory` objects representing possible paths and values.

### MicroCodeInterpreter
The `MicroCodeInterpreter` emulates microcode instructions [src/d810/expr/emulator.py:165](). It uses a `MicroCodeEnvironment` to maintain variable states [src/d810/expr/emulator.py:35]().

### Code Entity Bridge: Unflattening Logic

```mermaid
graph LR
    subgraph "Tracking Entities"
        MT["MopTracker"]
        MH["MopHistory"]
    end

    subgraph "Emulation Entities"
        MCI["MicroCodeInterpreter"]
        MCE["MicroCodeEnvironment"]
    end

    subgraph "Rule Implementation"
        GUR["GenericUnflatteningRule"]
        DGM["DeferredGraphModifier"]
    end

    MT -->|"produces"| MH
    MH -->|"emulated by"| MCI
    MCI -->|"updates"| MCE
    MCE -->|"determines target"| GUR
    GUR -->|"queues mod"| DGM
```
**Sources:** [src/d810/hexrays/tracker.py:34-46](), [src/d810/expr/emulator.py:34-46](), [src/d810/optimizers/microcode/flow/flattening/generic.py:89-124](), [src/d810/hexrays/deferred_modifier.py:4-12]()

---

## Implementation Checklist

1.  **Inherit** from `FlowOptimizationRule` [src/d810/optimizers/microcode/flow/handler.py:31]().
2.  **Define** `maturities` (e.g., `MMAT_CALLS`, `MMAT_GLBOPT1`) [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py:97]().
3.  **Implement** `optimize(blk)` [src/d810/optimizers/microcode/flow/handler.py:130]().
4.  **Use** `safe_verify(mba, ctx)` after any graph modification to catch IR corruption [src/d810/hexrays/cfg_utils.py:133-144]().
5.  **Return** the number of changes made to the microcode [src/d810/optimizers/microcode/flow/handler.py:131]().

**Sources:** [src/d810/optimizers/microcode/flow/handler.py:31-152](), [src/d810/hexrays/cfg_utils.py:133-144]()

---

# Page: Configuration Profiles

# Configuration Profiles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/d810/conf/bogus_loops.json](src/d810/conf/bogus_loops.json)
- [src/d810/conf/default_instruction_only.json](src/d810/conf/default_instruction_only.json)
- [src/d810/conf/default_unflattening_approov.json](src/d810/conf/default_unflattening_approov.json)
- [src/d810/conf/default_unflattening_ollvm.json](src/d810/conf/default_unflattening_ollvm.json)
- [src/d810/conf/default_unflattening_switch_case.json](src/d810/conf/default_unflattening_switch_case.json)
- [src/d810/conf/eidolon.json](src/d810/conf/eidolon.json)
- [src/d810/conf/example_hodur.json](src/d810/conf/example_hodur.json)
- [src/d810/conf/example_libobfuscated.json](src/d810/conf/example_libobfuscated.json)
- [src/d810/conf/example_libobfuscated_no_fixprecedessor.json](src/d810/conf/example_libobfuscated_no_fixprecedessor.json)
- [src/d810/conf/flatfold.json](src/d810/conf/flatfold.json)
- [src/d810/conf/flatfold_no_predicate_loop_fix.json](src/d810/conf/flatfold_no_predicate_loop_fix.json)
- [src/d810/conf/state_machine_loops.json](src/d810/conf/state_machine_loops.json)
- [src/d810/optimizers/microcode/instructions/analysis/pattern_guess.py](src/d810/optimizers/microcode/instructions/analysis/pattern_guess.py)
- [src/d810/optimizers/microcode/instructions/chain/chain_rules.py](src/d810/optimizers/microcode/instructions/chain/chain_rules.py)
- [tests/system/runtime/optimizers/microcode/flow/test_mba_state_preconditioner.py](tests/system/runtime/optimizers/microcode/flow/test_mba_state_preconditioner.py)

</details>



This page documents the structure, format, and management of D810-ng configuration profiles. Configuration profiles define which optimization rules are active and their parameters for a given deobfuscation task.

For information about the broader configuration system and runtime project management, see [Configuration System](2.2). For guidance on creating custom optimization rules to use within profiles, see [Creating Instruction Rules](6.2) and [Creating Block Rules](6.3).

## Overview

Configuration profiles (also called "project configurations") are JSON files that specify which instruction-level and block-level optimization rules should be active during decompilation. Each profile represents a complete deobfuscation strategy, allowing users to tailor D810's behavior for different obfuscation schemes without modifying source code.

Profiles enable:
- **Rule Selection**: Activate or deactivate specific optimization rules.
- **Rule Configuration**: Pass parameters to individual rules (e.g., thresholds, feature flags).
- **Portability**: Share deobfuscation strategies as standalone JSON files.
- **Specialization**: Create profiles targeting specific obfuscators (e.g., O-LLVM, Tigress, custom schemes).

## Profile Architecture

The following diagram illustrates how the system transitions from JSON configuration files to live rule instances in the `D810Manager`.

```mermaid
graph TB
    subgraph "Configuration Discovery"
        PLUGIN_DIR["Plugin Template Directory<br/>d810/conf/*.json"]
        USER_DIR["User Configuration Directory<br/>~/.d810/*.json"]
    end
    
    subgraph "Configuration Management"
        D810CONF["D810Configuration<br/>Global settings"]
        PROJMGR["ProjectManager<br/>Profile discovery & lookup"]
        PROJCONF["ProjectConfiguration<br/>Per-profile settings"]
    end
    
    subgraph "Runtime State"
        D810STATE["D810State<br/>Singleton"]
        CURRENT_PROJ["current_project"]
        CURRENT_INS["current_ins_rules[]"]
        CURRENT_BLK["current_blk_rules[]"]
    end
    
    subgraph "Rule Registries"
        INS_REGISTRY["InstructionOptimizationRule.registry"]
        BLK_REGISTRY["FlowOptimizationRule.registry"]
    end
    
    PLUGIN_DIR -->|"scan"| PROJMGR
    USER_DIR -->|"scan"| PROJMGR
    D810CONF -->|"owns"| PROJMGR
    PROJMGR -->|"creates"| PROJCONF
    
    D810STATE -->|"loads"| D810CONF
    D810STATE -->|"selects via index"| PROJMGR
    PROJMGR -->|"returns"| CURRENT_PROJ
    
    CURRENT_PROJ -->|"defines ins_rules"| CURRENT_INS
    CURRENT_PROJ -->|"defines blk_rules"| CURRENT_BLK
    
    INS_REGISTRY -->|"match by name"| CURRENT_INS
    BLK_REGISTRY -->|"match by name"| CURRENT_BLK
```

**Profile Lifecycle**: The `ProjectManager` scans both the plugin's built-in template directory and the user's configuration directory to discover JSON profile files [src/d810/project_manager.py:32-46](). When `D810State` loads a profile by index, it matches rule names in the JSON against registered rule classes, instantiates only the activated rules, and configures them with profile-specific parameters [src/d810/manager.py:205-236]().

Sources: [src/d810/manager.py:143-325](), [src/d810/project_manager.py:1-136]()

## Configuration File Structure

Configuration profiles are JSON files with the following top-level structure:

```json
{
    "description": "Human-readable description of the profile",
    "ins_rules": [ /* instruction-level rule configurations */ ],
    "blk_rules": [ /* block-level rule configurations */ ],
    "additional_configuration": { /* optional manager-level settings */ }
}
```

### Rule Configuration Format

Each entry in `ins_rules` and `blk_rules` arrays has this structure:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | string | Yes | Must match the rule's class `name` attribute exactly |
| `is_activated` | boolean | Yes | Whether to instantiate and apply this rule |
| `config` | object | Yes | Rule-specific parameters (empty object `{}` if none) |

**Example Rule Entry**:
```json
{
    "name": "FoldReadonlyDataRule",
    "is_activated": true,
    "config": {
        "default": { "fold_writable_constants": true },
        "macho": { "allow_executable_readonly": true }
    }
}
```

Sources: [src/d810/conf/example_libobfuscated.json:1-21](), [src/d810/conf/flatfold.json:1-23]()

## Profile Structure Diagram

This diagram maps the JSON structure to the internal rule classes found in the optimization framework.

```mermaid
graph TB
    subgraph "Configuration Profile JSON"
        PROFILE["profile.json"]
        DESC["description: string"]
        INS_ARRAY["ins_rules: array"]
        BLK_ARRAY["blk_rules: array"]
        ADDL_CFG["additional_configuration: object"]
        
        PROFILE --> DESC
        PROFILE --> INS_ARRAY
        PROFILE --> BLK_ARRAY
        PROFILE --> ADDL_CFG
    end
    
    subgraph "Instruction Rule Entry"
        INS_ENTRY["Rule Object"]
        INS_NAME["name: string"]
        INS_ACTIVE["is_activated: boolean"]
        INS_CONFIG["config: object"]
        
        INS_ENTRY --> INS_NAME
        INS_ENTRY --> INS_ACTIVE
        INS_ENTRY --> INS_CONFIG
    end
    
    subgraph "Block Rule Entry"
        BLK_ENTRY["Rule Object"]
        BLK_NAME["name: string"]
        BLK_ACTIVE["is_activated: boolean"]
        BLK_CONFIG["config: object"]
        
        BLK_ENTRY --> BLK_NAME
        BLK_ENTRY --> BLK_ACTIVE
        BLK_ENTRY --> BLK_CONFIG
    end
    
    INS_ARRAY --> INS_ENTRY
    BLK_ARRAY --> BLK_ENTRY
    
    INS_NAME -.->|"matches"| INS_RULE_CLASS["InstructionOptimizationRule<br/>subclass.name"]
    BLK_NAME -.->|"matches"| BLK_RULE_CLASS["FlowOptimizationRule<br/>subclass.name"]
```

**Name Matching**: The `name` field in the JSON must exactly match the `name` class attribute of the corresponding rule class [src/d810/manager.py:205-228](). During profile loading, `D810State` iterates through all registered rule classes and matches them against the profile's rule entries.

Sources: [src/d810/manager.py:205-228](), [src/d810/conf/default_instruction_only.json:3-10]()

## Profile Discovery and Loading

The `ProjectManager` handles the discovery and merging of configurations.

```mermaid
flowchart TD
    START["D810State.load()"]
    
    INIT_CONFIG["Initialize D810Configuration"]
    CREATE_PROJMGR["Create ProjectManager"]
    DISCOVER["ProjectManager.load_all()"]
    
    SCAN_PLUGIN["Scan plugin template directory<br/>d810/conf/*.json"]
    SCAN_USER["Scan user config directory<br/>~/.d810/*.json"]
    
    MERGE["Merge discovered profiles<br/>User files override templates"]
    STORE["Store in ProjectManager._projects dict"]
    
    GET_INDEX["Retrieve last_project_index from config"]
    CLAMP["Clamp index to available range"]
    LOAD_PROJ["ProjectManager.get(index)"]
    
    MATCH_INS["Match ins_rules entries<br/>against InstructionOptimizationRule.registry"]
    MATCH_BLK["Match blk_rules entries<br/>against FlowOptimizationRule.registry"]
    
    INSTANTIATE["Instantiate activated rules"]
    CONFIGURE["Call rule.configure(config)"]
    ASSIGN["Assign to current_ins_rules<br/>and current_blk_rules"]
    
    START --> INIT_CONFIG
    INIT_CONFIG --> CREATE_PROJMGR
    CREATE_PROJMGR --> DISCOVER
    
    DISCOVER --> SCAN_PLUGIN
    DISCOVER --> SCAN_USER
    SCAN_PLUGIN --> MERGE
    SCAN_USER --> MERGE
    MERGE --> STORE
    
    STORE --> GET_INDEX
    GET_INDEX --> CLAMP
    CLAMP --> LOAD_PROJ
    
    LOAD_PROJ --> MATCH_INS
    LOAD_PROJ --> MATCH_BLK
    
    MATCH_INS --> INSTANTIATE
    MATCH_BLK --> INSTANTIATE
    INSTANTIATE --> CONFIGURE
    CONFIGURE --> ASSIGN
```

**Discovery Process**: When `D810State.load()` is called, the `ProjectManager` scans both the plugin's template directory and the user's configuration directory for `*.json` files [src/d810/project_manager.py:32-46](). Files in the user directory with the same name as template files take precedence, allowing users to override built-in profiles.

**Loading Process**: The configuration system retrieves the `last_project_index` from the global configuration to restore the previously selected profile [src/d810/manager.py:260-305](). The selected profile's rule entries are matched against the rule registries by name, and only activated rules are instantiated and configured.

Sources: [src/d810/manager.py:260-305](), [src/d810/project_manager.py:32-46]()

## Creating Custom Profiles

### Step 1: Choose a Base Profile

Start with an existing profile that most closely matches your needs:

| Profile | Description | Use Case |
|---------|-------------|----------|
| `default_instruction_only.json` | All instruction rules, no control flow | Testing new MBA patterns [src/d810/conf/default_instruction_only.json:1-3]() |
| `bogus_loops.json` | Unflattener rules with `BadWhileLoop` detection | Restoration of natural control flow [src/d810/conf/bogus_loops.json:1-2]() |
| `flatfold.json` | General deobfuscation with MBA chains | Standard MBA-based obfuscation [src/d810/conf/flatfold.json:1-2]() |

### Step 2: Edit the Profile Structure

Copy a JSON file to your user configuration directory and modify the rules. Set `is_activated: false` to disable a rule without removing it from the file [src/d810/conf/example_libobfuscated_no_fixprecedessor.json:6-12]().

### Step 3: Configure Rule-Specific Parameters

Rules often accept nested configuration objects. For example, `MbaStatePreconditioner` uses `max_optimize_local_rounds` to control the number of optimization passes performed before flow rules execute.

```json
{
    "name": "MbaStatePreconditioner",
    "is_activated": true,
    "config": {
        "max_optimize_local_rounds": 1
    }
}
```

Other complex rules like `Unflattener` support entropy thresholds and block size limits [src/d810/conf/bogus_loops.json:28-41]().

Sources: [src/d810/conf/bogus_loops.json:4-42](), [tests/system/runtime/optimizers/microcode/flow/test_mba_state_preconditioner.py:44-51]()

## Profile Management Operations

```mermaid
flowchart LR
    subgraph "ProjectManager Operations"
        ADD["add(project)"]
        UPDATE["update(old_name, new_project)"]
        DELETE["delete(name)"]
        GET["get(index | name)"]
    end
    
    subgraph "File System"
        USER_DIR["~/.d810/*.json"]
        PLUGIN_DIR["d810/conf/*.json<br/>(read-only)"]
    end
    
    subgraph "D810State Operations"
        ADD_PROJ["add_project(config)"]
        UPDATE_PROJ["update_project(old, new)"]
        DEL_PROJ["del_project(config)"]
        LOAD_PROJ["load_project(index)"]
    end
    
    ADD_PROJ --> ADD
    UPDATE_PROJ --> UPDATE
    DEL_PROJ --> DELETE
    LOAD_PROJ --> GET
    
    ADD -->|"write"| USER_DIR
    UPDATE -->|"write"| USER_DIR
    DELETE -->|"delete"| USER_DIR
    DELETE -.->|"refuse"| PLUGIN_DIR
```

**Add Profile**: Creates a new profile in the user's configuration directory [src/d810/project_manager.py:71-85]().

**Update Profile**: Modifies an existing profile. If the filename changes, the old file is deleted and a new file is created [src/d810/project_manager.py:87-108]().

**Delete Profile**: Removes a profile from the registry and deletes its file. Built-in template files in the plugin directory cannot be deleted (read-only protection) [src/d810/project_manager.py:110-125]().

Sources: [src/d810/manager.py:188-198](), [src/d810/project_manager.py:71-135]()

## Profile Context Manager

For programmatic profile switching (e.g., in tests), `D810State` provides a context manager that ensures the original state is restored after execution.

```python
from d810.manager import D810State

state = D810State()
# Temporary switch to a specific configuration
with state.for_project("eidolon.json"):
    # Perform analysis with eidolon rules
    pass
# Automatically switches back to the previous profile
```

This is heavily used in the test suite to verify rule behavior under specific configurations [tests/system/runtime/optimizers/microcode/flow/test_mba_state_preconditioner.py:43-52]().

Sources: [src/d810/manager.py:314-324](), [tests/system/runtime/optimizers/microcode/flow/test_mba_state_preconditioner.py:43-62]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [rules/no-borrowed-mop-storage.yml](rules/no-borrowed-mop-storage.yml)
- [rules/no-concrete-isinstance.yml](rules/no-concrete-isinstance.yml)
- [sgconfig.yml](sgconfig.yml)
- [tests/README.md](tests/README.md)
- [tests/system/conftest.py](tests/system/conftest.py)
- [tests/system/e2e/test_dump_function_pseudocode.py](tests/system/e2e/test_dump_function_pseudocode.py)

</details>



**Purpose**: This page documents the development infrastructure for contributors working on D810 itself. It covers the sample binary build system, the integrated test framework, hot-reloading capabilities, and code quality standards.

For information about creating custom optimization rules, see [Extensibility](#6). For details on the plugin's architecture, see [Core Architecture](#3).

---

## Overview

D810 provides a comprehensive development environment with five key components:

1. **Sample Build System** - Cross-platform Makefile for generating obfuscated test binaries.
2. **Test Framework** - Multi-tier testing system (Unit, Runtime, E2E) with an IDA-integrated GUI.
3. **Hot-Reload System** - Dependency-aware module reloading without restarting IDA.
4. **Debugging Infrastructure** - Logging framework with maturity tracking and ad-hoc pseudocode dump utilities.
5. **Static Analysis** - Semgrep and import-linter rules to enforce codebase invariants.

These tools enable rapid iteration when developing and testing optimization rules.

---

## Sample Build System

The sample build system uses a cross-compilation Makefile to generate test binaries containing various obfuscation patterns. These binaries serve as input for system tests and rule validation.

### Build Configuration

```mermaid
graph TB
    subgraph "Build Inputs"
        MAKEFILE["samples/Makefile"]
        CSRC["samples/src/c/*.c"]
        HEADERS["samples/include/*.h"]
    end
    
    subgraph "Build Configuration"
        TARGET_OS["TARGET_OS<br/>(windows/darwin/linux/native)"]
        BUILD_ARCH["BUILD_ARCH<br/>(x86_64/x86/arm64)"]
        BINARY_NAME["BINARY_NAME<br/>(default: libobfuscated)"]
    end
    
    subgraph "Compiler Flags"
        CFLAGS["-O0 -g<br/>-fno-inline<br/>-fno-builtin<br/>-fno-vectorize"]
        LDFLAGS["-shared<br/>Platform-specific"]
    end
    
    subgraph "Output"
        OUTPUT["bins/&lt;name&gt;_&lt;hostos&gt;_&lt;arch&gt;.&lt;ext&gt;"]
    end
    
    MAKEFILE -->|reads| TARGET_OS
    MAKEFILE -->|reads| BUILD_ARCH
    MAKEFILE -->|reads| BINARY_NAME
    
    TARGET_OS -->|determines| LDFLAGS
    BUILD_ARCH -->|sets| CFLAGS
    
    CSRC -->|compiled with| CFLAGS
    HEADERS -->|included in| CSRC
    
    CFLAGS -->|produces| OUTPUT
    LDFLAGS -->|links| OUTPUT
```

**Sources**: [samples/Makefile:1-170]()

### Key Makefile Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `TARGET_OS` | `windows` | Target platform: `windows`, `darwin`, `linux`, or `native` |
| `BUILD_ARCH` | `x86_64` | Target architecture: `x86_64`, `x86`, `arm64` |
| `BINARY_NAME` | `libobfuscated` | Base name for output binary |
| `CFLAGS` | `-O0 -g -fno-inline ...` | Compiler flags (unoptimized, no inlining) |

The build system normalizes architecture names and selects appropriate compiler flags. For example, `BUILD_ARCH=x86_64` becomes `-m64` on Linux/GCC or `-arch x86_64` on macOS.

For details, see [Sample Build System](#7.1).

**Sources**: [samples/Makefile:1-100]()

---

## Test Framework

The test framework is categorized into three distinct tiers to balance speed and coverage.

### Test Classification

| Tier | Environment | Scope | Goal |
|------|-------------|-------|------|
| **Unit** | Pure Python | Helpers, AST logic, transforms | "Is our internal logic correct?" |
| **Runtime** | IDA Pro | API usage, stability, invariants | "Is our IDA/Hex-Rays interaction stable?" |
| **E2E** | IDA + Decompiler | Full pipeline, real binaries | "Is the deobfuscation result correct?" |

**Sources**: [tests/README.md:1-44]()

### IDA Integration and UI

The framework provides an IDA-integrated GUI (`TestRunnerForm`) for discovering and executing tests. It supports partial execution (e.g., `setUp()` only) to assist in debugging.

```mermaid
graph TB
    subgraph "Test Execution"
        RUNNER["PyUnitRunner"]
        RESULT["PyUnitTestResult"]
        COMPARATOR["CodeComparator"]
        
        RUNNER -->|executes| RESULT
        RESULT -->|uses| COMPARATOR
    end
    
    subgraph "Comparison Logic"
        COMPARATOR -->|libclang| AST_COMP["AST-based Equivalence"]
        AST_COMP -->|ignores| TYPEDEFS["IDA Typedefs (_DWORD, etc)"]
        AST_COMP -->|ignores| FORMAT["Spacing/Comments"]
    end
    
    subgraph "UI Integration"
        TREE_VIEW["UnitTestTreeView"]
        LOG_BROWSER["LogBrowser"]
        
        RESULT -->|updates| TREE_VIEW
        RESULT -->|streams to| LOG_BROWSER
    end
```

**Key Features**:
- **AST Comparison**: Uses `libclang` to compare C snippets, ignoring trivial differences like `int` vs `_DWORD` or spacing [tests/system/conftest.py:153-186]().
- **MopSnapshot Guard**: Ensures memory safety when handling `mop_t` objects across different backends [tests/README.md:172-186]().
- **Operator Complexity**: Asserts that deobfuscation actually simplifies the code structure rather than just maintaining semantic equivalence [tests/README.md:187-198]().

For details, see [Test Framework](#7.2).

**Sources**: [tests/README.md:1-200](), [tests/system/conftest.py:1-200](), [src/d810/ui/testbed.py:1-1366]()

---

## Hot Reloading

D810 implements a sophisticated hot-reload system that reloads plugin code without restarting IDA. The system uses static dependency analysis to determine the correct reload order via a `DependencyGraph`.

### Dependency Graph Workflow

1. **Scan**: The `_Scanner` parses module ASTs to extract imports, ignoring those inside `TYPE_CHECKING` guards [D810.py:60-77]().
2. **Order**: Uses Kosaraju's algorithm to compute a topological sort of modules [D810.py:309-385]().
3. **Execute**: Reloads modules in order, skipping the registry to preserve rule registrations [D810.py:808-824]().

For details, see [Hot Reloading](#7.3).

**Sources**: [src/D810.py:45-493]()

---

## Debugging Tips

### Ad-hoc Pseudocode Dumps
For rapid iteration on a specific function, developers can use the `test_dump_function_pseudocode.py` harness. This utility decompiles a target function before and after D810 optimization and prints the diff along with fired rules [tests/system/e2e/test_dump_function_pseudocode.py:77-134]().

```bash
pytest -s tests/system/e2e/test_dump_function_pseudocode.py --dump-function-pseudocode my_obfuscated_func
```

### Research Mode
The `--unskip-research` flag allows developers to run tests that are normally skipped due to known instabilities or minor golden-output drifts [tests/README.md:86-118]().

For details, see [Debugging Tips](#7.4).

**Sources**: [tests/system/e2e/test_dump_function_pseudocode.py:1-134](), [tests/README.md:86-118]()

---

## Code Quality and Static Analysis

D810 uses static analysis to prevent common architectural pitfalls, especially regarding hot-reloading and memory safety.

### Semgrep Rules
Custom rules are located in `rules/` and enforced via `sgconfig.yml` [sgconfig.yml:1-11]().

| Rule ID | Purpose |
|---------|---------|
| `no-borrowed-mop-storage` | Prevents storing raw `mop_t` references; requires `MopSnapshot` to avoid use-after-free [rules/no-borrowed-mop-storage.yml:1-31](). |
| `no-concrete-isinstance` | Warns against `isinstance()` on concrete classes, which breaks after hot-reloads. Recommends `@runtime_checkable` Protocols [rules/no-concrete-isinstance.yml:1-26](). |

For details, see [Code Quality and Static Analysis](#7.5).

**Sources**: [rules/no-borrowed-mop-storage.yml:1-90](), [rules/no-concrete-isinstance.yml:1-36](), [sgconfig.yml:1-11]()

---

# Page: Sample Build System

# Sample Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/Makefile](samples/Makefile)
- [samples/README.md](samples/README.md)
- [samples/bins/fake_jumps.dll](samples/bins/fake_jumps.dll)
- [samples/bins/fake_jumps.pdb](samples/bins/fake_jumps.pdb)
- [samples/bins/libobfuscated.dll](samples/bins/libobfuscated.dll)
- [samples/bins/libobfuscated.dylib](samples/bins/libobfuscated.dylib)
- [samples/bins/libobfuscated.pdb](samples/bins/libobfuscated.pdb)
- [samples/bins/libobfuscated_darwin_arm64.dll](samples/bins/libobfuscated_darwin_arm64.dll)
- [samples/bins/libobfuscated_darwin_arm64.dylib](samples/bins/libobfuscated_darwin_arm64.dylib)
- [samples/bins/libobfuscated_darwin_x86_64.dll](samples/bins/libobfuscated_darwin_x86_64.dll)
- [samples/bins/libobfuscated_darwin_x86_64.dylib](samples/bins/libobfuscated_darwin_x86_64.dylib)
- [samples/include/ida_types.h](samples/include/ida_types.h)
- [samples/include/polyfill.h](samples/include/polyfill.h)
- [samples/scripts/build_windows.bat](samples/scripts/build_windows.bat)
- [samples/scripts/build_windows.ps1](samples/scripts/build_windows.ps1)
- [samples/src/c/block_merge.c](samples/src/c/block_merge.c)
- [samples/src/c/constant_folding.c](samples/src/c/constant_folding.c)
- [samples/src/c/dispatcher_patterns.c](samples/src/c/dispatcher_patterns.c)
- [samples/src/c/global_const_inline.c](samples/src/c/global_const_inline.c)
- [samples/src/c/hardened_ollvm_cond_chain.c](samples/src/c/hardened_ollvm_cond_chain.c)
- [samples/src/c/indirect_branch.c](samples/src/c/indirect_branch.c)
- [samples/src/c/indirect_call.c](samples/src/c/indirect_call.c)
- [samples/src/c/manually_obfuscated.c](samples/src/c/manually_obfuscated.c)
- [samples/src/c/ollvm_obfuscated.c](samples/src/c/ollvm_obfuscated.c)
- [samples/src/c/sub_7FFC1E9D3BB0.c](samples/src/c/sub_7FFC1E9D3BB0.c)
- [samples/src/c/tigress_obfuscated.c](samples/src/c/tigress_obfuscated.c)
- [samples/src/c/unwrap_loops.c](samples/src/c/unwrap_loops.c)
- [samples/src/c/while_switch_flattened.c](samples/src/c/while_switch_flattened.c)
- [tests/system/helpers/semantic_equivalence.py](tests/system/helpers/semantic_equivalence.py)

</details>



## Purpose and Scope

The sample build system generates obfuscated test binaries used to validate D810-ng's deobfuscation capabilities. This system compiles intentionally obfuscated C code into shared libraries (DLLs, SOs, or DYLIBs) with controlled compilation settings that preserve obfuscation patterns for testing. The build system supports cross-compilation across Windows, Linux, and macOS for multiple architectures, utilizing Clang and Docker to ensure consistent binary output regardless of the host OS.

For information about how these samples are used in automated testing, see [Test Framework](7.2). For debugging optimization rules using these samples, see [Debugging Tips](7.4).

**Sources:** [samples/Makefile:1-24](), [samples/README.md:1-5]()

---

## Makefile Architecture Overview

The build system is centered around a single Makefile located at [samples/Makefile:1-170]() that handles platform detection, cross-compilation configuration, and artifact generation. The system operates in three phases: platform detection, configuration normalization, and compilation.

```mermaid
flowchart TB
    subgraph Detection["Platform Detection Phase"]
        UNAME["uname -s detection"]
        OS_VAR["OS environment variable"]
        HOST_OS["HOST_OS determination<br/>(windows/darwin/linux)"]
    end
    
    subgraph Config["Configuration Phase"]
        TARGET_OS["TARGET_OS parameter<br/>(default: windows)"]
        BUILD_ARCH["BUILD_ARCH parameter<br/>(default: x86_64)"]
        NORM["Normalize to:<br/>NORM_ARCH, ARCH_FLAGS"]
        OUTPUT_EXT["Determine OUTPUT_EXT<br/>(dll/dylib/so)"]
        TARGET_LIB["Compute TARGET_LIB<br/>naming pattern"]
    end
    
    subgraph Build["Build Phase"]
        SRCS["Discover *.c files<br/>in src/c/"]
        OBJS["Compile to .o<br/>with CFLAGS"]
        LINK["Link with LDFLAGS<br/>to shared library"]
        ARTIFACT["Output to bins/<br/>directory"]
    end
    
    UNAME --> HOST_OS
    OS_VAR --> HOST_OS
    
    HOST_OS --> Config
    TARGET_OS --> NORM
    BUILD_ARCH --> NORM
    NORM --> OUTPUT_EXT
    NORM --> TARGET_LIB
    OUTPUT_EXT --> TARGET_LIB
    
    TARGET_LIB --> Build
    SRCS --> OBJS
    OBJS --> LINK
    LINK --> ARTIFACT
```

**Sources:** [samples/Makefile:27-148]()

---

## Platform Detection and Configuration

### Host Platform Detection

The Makefile determines the build machine's operating system to select appropriate tooling and default behaviors:

| Detection Method | Variable | Possible Values |
|-----------------|----------|-----------------|
| `OS` environment variable | `OS` | `Windows_NT` (Windows) |
| `uname -s` output | `UNAME_S` | `Darwin` (macOS), other (Linux) |
| Computed result | `HOST_OS` | `windows`, `darwin`, `linux` |

**Sources:** [samples/Makefile:27-42]()

### Target Platform Configuration

The `TARGET_OS` parameter specifies the desired output platform:

- **Default:** `windows` [samples/Makefile:46-46]()
- **Valid values:** `windows`, `darwin`, `linux`, `native`
- **Special value:** `native` maps to the detected `HOST_OS` [samples/Makefile:54-61]()

### Architecture Normalization

The system normalizes architecture specifications into `NORM_ARCH` (for naming) and `ARCH_FLAGS` (for the compiler). It handles multiple input formats:
- Raw names: `x86_64`, `i686`, `arm64` [samples/Makefile:64-70]()
- Alternative names: `aarch64` → `arm64` [samples/Makefile:69-69]()
- macOS-specific: Converts to `-arch <name>` format [samples/Makefile:79-82]()

**Sources:** [samples/Makefile:63-91]()

---

## Compiler and Linker Configuration

### Toolchain Selection

D810-ng prioritizes **Clang** for all builds to ensure consistent microcode generation across platforms.

| Host OS | Compiler (`CC_BASE`) | Rationale |
|---------|-----------------|-----------|
| Windows | `clang-cl.exe` | MSVC-compatible, better for PDB generation [samples/Makefile:99-105]() |
| Unix-like | `clang` | Standard LLVM toolchain [samples/Makefile:97-97]() |

**Sources:** [samples/Makefile:96-105]()

### Compilation Flags (`CFLAGS`)

The system enforces specific compilation settings to preserve obfuscation patterns and prevent the compiler from "fixing" the intentionally complex code:

- **`-O0`**: Disables all optimizations to preserve obfuscation.
- **`-fno-inline`**: Prevents function inlining that would simplify cross-block analysis.
- **`-fno-builtin`**: Disables built-in function replacements.
- **`-fno-vectorize`**: Prevents SIMD vectorization transformations.
- **`-g`**: Includes debug information (PDB on Windows) for analysis.

**Sources:** [samples/Makefile:138-144](), [samples/scripts/build_windows.ps1:60-60]()

### Linker Flags (`LDFLAGS`)

Linker configuration allows for "incomplete" binaries that reference external symbols without linking them:

| Platform | Linker Flags | Purpose |
|----------|--------------|---------|
| Windows | `-shared -Wl,/FORCE:UNRESOLVED` | Allow unresolved symbols in DLLs [samples/Makefile:129-129]() |
| macOS | `-shared -undefined dynamic_lookup` | Dynamic symbol resolution [samples/Makefile:131-131]() |
| Linux | `-shared -Wl,--unresolved-symbols=ignore-in-shared-libs` | Ignore unresolved symbols [samples/Makefile:133-133]() |

**Sources:** [samples/Makefile:129-136]()

---

## Windows Build Workflow

Production PE artifacts are typically generated on a Windows host using PowerShell or Batch scripts that wrap the Makefile.

### PowerShell Build (`build_windows.ps1`)
The script [samples/scripts/build_windows.ps1]() performs the following:
1. **Initialize Environment**: Locates `vswhere.exe` and calls `Enter-VsDevShell` to set up the x64 MSVC/Clang environment [samples/scripts/build_windows.ps1:47-61]().
2. **Verify Toolchain**: Ensures `make.exe` and `clang-cl.exe` are available [samples/scripts/build_windows.ps1:64-94]().
3. **Execution**: Invokes `make` with `USING_CLANG_CL=1` and `TARGET_OS=windows` [samples/scripts/build_windows.ps1:97-130]().

**Sources:** [samples/scripts/build_windows.ps1:1-151](), [samples/scripts/build_windows.bat:1-93]()

---

## Polyfill and Type System

To allow Windows-specific code (e.g., `NtCurrentTeb`, `_InterlockedCompareExchange`) to compile on Linux/macOS for testing, the system uses a polyfill layer.

### `ida_types.h`
This header provides type definitions that match Hex-Rays decompiler output, such as `int128` (OWORD), `uint32`, and convenience macros like `D810_XMMWORD` [samples/include/ida_types.h:37-54](). It also includes `qmemcpy` and `vqmemcpy` (volatile memcpy) to prevent compilers from optimizing away data copies [samples/include/ida_types.h:147-166]().

### `polyfill.h`
Provides stubs for Windows API types (`DWORD`, `HANDLE`, `HMODULE`) and functions [samples/include/polyfill.h:18-102](). This allows code using `WinHttpOpen` or `LoadLibraryA` to compile on Linux as no-op stubs [samples/include/polyfill.h:146-258]().

**Sources:** [samples/include/ida_types.h:1-237](), [samples/include/polyfill.h:1-270]()

---

## Obfuscation Patterns in Samples

Samples are located in `samples/src/c/` and demonstrate specific patterns D810-ng is designed to solve.

### Control Flow Flattening
The [samples/src/c/dispatcher_patterns.c]() file contains multiple dispatcher styles:
- **High Fan-In**: Many blocks jumping to a single switch-based dispatcher [samples/src/c/dispatcher_patterns.c:28-78]().
- **State Comparison**: Comparison of state variables against large constants (>0x10000), typical of Hodur [samples/src/c/dispatcher_patterns.c:84-130]().
- **Nested Loops**: Deeply nested `while(1)` loops [samples/src/c/dispatcher_patterns.c:136-199]().

### Indirect Branching
The [samples/src/c/indirect_branch.c]() file uses GCC's "labels-as-values" (`&&label`) to create `m_ijmp` instructions:
- **XOR-encoded tables**: Jump targets are XORed with a key in the table and decoded before the jump [samples/src/c/indirect_branch.c:71-102]().
- **Offset-based dispatch**: Table stores offsets relative to a base address [samples/src/c/indirect_branch.c:111-144]().

**Sources:** [samples/src/c/dispatcher_patterns.c:1-253](), [samples/src/c/indirect_branch.c:1-240]()

---

## Semantic Equivalence Testing

To ensure deobfuscation doesn't break code logic, D810-ng includes a Python-based semantic equivalence tester [tests/system/helpers/semantic_equivalence.py]().

```mermaid
sequenceDiagram
    participant T as TestRunner
    participant P as semantic_equivalence.py
    participant C as Clang
    participant L as Shared Library (.so/.dll)

    T->>P: assert_semantic_equivalence(src, func, cases)
    P->>C: Compile src with -O0 -fPIC -shared
    C-->>P: libsemantics.so
    P->>L: Load via ctypes.CDLL
    loop for each test case
        P->>L: Call function(args)
        L-->>P: return value
        P->>P: Compare actual vs expected
    end
    P-->>T: Success/Failure
```

**Sources:** [tests/system/helpers/semantic_equivalence.py:60-152](), [tests/system/helpers/semantic_equivalence.py:199-234]()

---

# Page: Test Framework

# Test Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.isort.cfg](.isort.cfg)
- [src/d810/_vendor/ida_reloader/ida_reloader.py](src/d810/_vendor/ida_reloader/ida_reloader.py)
- [src/d810/qt_shim.py](src/d810/qt_shim.py)
- [src/d810/testing/__init__.py](src/d810/testing/__init__.py)
- [src/d810/testing/assertions.py](src/d810/testing/assertions.py)
- [src/d810/testing/cases.py](src/d810/testing/cases.py)
- [src/d810/testing/runner.py](src/d810/testing/runner.py)
- [src/d810/testing/skip_controls.py](src/d810/testing/skip_controls.py)
- [src/d810/ui/ida_ui.py](src/d810/ui/ida_ui.py)
- [src/d810/ui/testbed.py](src/d810/ui/testbed.py)
- [tests/README.md](tests/README.md)
- [tests/conftest.py](tests/conftest.py)
- [tests/system/cases/known_issues.py](tests/system/cases/known_issues.py)
- [tests/system/cases/libobfuscated_comprehensive.py](tests/system/cases/libobfuscated_comprehensive.py)
- [tests/system/conftest.py](tests/system/conftest.py)
- [tests/system/e2e/test_block_merge.py](tests/system/e2e/test_block_merge.py)
- [tests/system/e2e/test_dump_function_pseudocode.py](tests/system/e2e/test_dump_function_pseudocode.py)
- [tests/system/e2e/test_unflattening_characterization.py](tests/system/e2e/test_unflattening_characterization.py)
- [tests/system/runtime/test_ea_validation.py](tests/system/runtime/test_ea_validation.py)
- [tests/system/runtime/test_ea_validation_logic.py](tests/system/runtime/test_ea_validation_logic.py)
- [tests/system/runtime/test_global_const_inline.py](tests/system/runtime/test_global_const_inline.py)
- [tests/unit/test_runner_project_resolution.py](tests/unit/test_runner_project_resolution.py)
- [tests/unit/test_testing_framework.py](tests/unit/test_testing_framework.py)

</details>



The D810 test framework provides an integrated testing environment within IDA Pro for validating optimization rules and deobfuscation functionality. It combines Python's `unittest` framework with a custom Qt-based UI, test discovery, execution management, and result visualization. The framework enables developers to run tests directly from the IDA interface, inspect detailed logs, and iterate rapidly on optimization rules.

For information about the sample build system that generates test binaries, see [Sample Build System](#7.1). For debugging strategies when writing tests, see [Debugging Tips](#7.4).

## Architecture Overview

The test framework consists of three major layers: test management (discovery and execution), result tracking and UI presentation, and integration with D810's plugin state management.

Title: Test Framework Component Interaction
```mermaid
graph TB
    subgraph "Test Framework Core"
        TM["TestManager<br/>Discovery & Orchestration"]
        RUNNER["PyUnitRunner<br/>Execution Engine"]
        RESULT["PyUnitTestResult<br/>Result Tracking"]
        INFO["TestRunInfo<br/>Statistics"]
    end
    
    subgraph "UI Layer"
        FORM["TestRunnerForm<br/>Main Window"]
        TREE["UnitTestTreeView<br/>Test Hierarchy"]
        LOG["LogBrowser<br/>Output Display"]
        STATUS["StatusLabel<br/>Summary"]
    end
    
    subgraph "Integration"
        D810_STATE["D810State<br/>Plugin Singleton"]
        RUN_TEST["run_deobfuscation_test()<br/>E2E Runner"]
        CASE["DeobfuscationCase<br/>DSL Specification"]
    end
    
    subgraph "Python unittest"
        LOADER["unittest.loader<br/>Test Discovery"]
        TEXT_RUNNER["TextTestRunner<br/>Execution"]
        TEST_RESULT["TextTestResult<br/>Outcomes"]
    end
    
    TM -->|uses| RUNNER
    RUNNER -->|wraps| TEXT_RUNNER
    RUNNER -->|creates| RESULT
    RESULT -->|extends| TEST_RESULT
    RESULT -->|updates| INFO
    
    FORM -->|contains| TREE
    FORM -->|contains| LOG
    FORM -->|contains| STATUS
    FORM -->|controls| TM
    
    TM -->|uses| LOADER
    RESULT -->|notifies| FORM
    
    RUN_TEST -->|executes| CASE
    RUN_TEST -->|interacts with| D810_STATE
```
**Sources**: [src/d810/ui/testbed.py:211-249](), [src/d810/ui/testbed.py:498-555](), [src/d810/testing/runner.py:101-131]()

## Test Manager and Discovery

### TestManager
The `TestManager` class coordinates test discovery and module reloading. It maintains references to the start directory and top directory for Python import resolution [src/d810/ui/testbed.py:211-226]().

Title: Test Discovery and Reloading Data Flow
```mermaid
graph LR
    subgraph "TestManager Methods"
        RELOAD["reload_test_modules()"]
        DISCOVER["discover()"]
        RUN["run_tests()"]
    end

    subgraph "External Entities"
        FS["File System (.py)"]
        SYS["sys.modules"]
        LOADER["unittest.loader.defaultTestLoader"]
    end

    RELOAD -->|scans| SYS
    RELOAD -->|calls| IMPORT["importlib.reload()"]
    DISCOVER -->|calls| LOADER
    LOADER -->|reads| FS
    RUN -->|calls| PYUNIT["PyUnitRunner"]
```
**Sources**: [src/d810/ui/testbed.py:211-249](), [src/d810/ui/testbed.py:236-249]()

### Module Reloading
The framework supports hot-reloading of test modules to pick up changes without restarting IDA. The `reload_test_modules()` method reloads all modules under the test package by identifying loaded modules matching the package prefix and calling `importlib.reload()` [src/d810/ui/testbed.py:236-249]().

## End-to-End Deobfuscation Testing

D810 uses a Domain Specific Language (DSL) via the `DeobfuscationCase` class to define system tests. These tests are executed by the `run_deobfuscation_test` function, which handles the complex orchestration required to test against real binaries inside IDA [src/d810/testing/runner.py:101-131]().

### DeobfuscationCase Lifecycle
When a test is executed via `run_deobfuscation_test`, it follows a strict lifecycle to ensure deobfuscation results are valid and deterministic.

Title: run_deobfuscation_test Execution Flow
```mermaid
flowchart TD
    START["run_deobfuscation_test(case)"] --> RESOLVE["Get Function EA via get_func_ea()"]
    RESOLVE --> CTX["Enter d810_state() context"]
    CTX --> LOAD_PROJ["state.load_project(case.project)"]
    
    subgraph "Phase 1: Baseline (Obfuscated)"
        STOP_D810["state.stop_d810()"] --> DEC_BEFORE["idaapi.decompile(flags=DECOMP_NO_CACHE)"]
        DEC_BEFORE --> CHECK_OBF["Verify obfuscated_contains patterns"]
    end
    
    subgraph "Phase 2: Optimization (Deobfuscated)"
        START_D810["state.start_d810()"] --> DEC_AFTER["idaapi.decompile(flags=DECOMP_NO_CACHE)"]
        DEC_AFTER --> CHECK_DEOBF["Verify expected_code / patterns"]
    end
    
    CHECK_OBF --> START_D810
    CHECK_DEOBF --> STATS["Verify required_rules fired"]
    STATS --> END["Test Success"]
```
**Sources**: [src/d810/testing/runner.py:101-220](), [src/d810/testing/runner.py:158-164](), [src/d810/testing/runner.py:168-183](), [src/d810/testing/runner.py:196-220]()

### Test Result Comparison
The framework provides several assertion types for validating deobfuscated code:
- **AST-Based Comparison**: Uses `CodeComparator` (via libclang) to compare code structural equivalence, ignoring whitespace and type name variations [tests/system/conftest.py:153-172]().
- **Pattern Matching**: `assert_contains` and `assert_not_contains` check for specific strings or regexes in the pseudocode [src/d810/testing/runner.py:178-191]().
- **Operator Complexity**: `assert_operator_complexity` ensures the deobfuscated code is actually simpler by counting operator tokens [tests/README.md:187-205]().

## Test UI Components

### TestRunnerForm
The main UI is a `QDialog` that provides controls for test execution and viewing results [src/d810/ui/testbed.py:978-985]().

| Component | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Main Layout** | `make_main_layout` | Sets margins and spacing for the dialog [src/d810/ui/testbed.py:102-106]() |
| **Test Tree** | `UnitTestTreeView` | Displays hierarchical test modules [src/d810/ui/testbed.py:794-802]() |
| **Log Browser** | `LogBrowser` | Displays color-coded stdout/stderr output [src/d810/ui/testbed.py:719-724]() |
| **Theme Detection** | `_is_dark_theme` | Adapts UI colors for IDA Pro 9+ dark mode [src/d810/ui/testbed.py:27-38]() |

**Sources**: [src/d810/ui/testbed.py:102-106](), [src/d810/ui/testbed.py:794-802](), [src/d810/ui/testbed.py:719-724](), [src/d810/ui/testbed.py:27-38]()

### Result Color Palette
The framework uses theme-adaptive colors to indicate test status in the UI [src/d810/ui/testbed.py:42-69]():
- **Pass**: Green (`#66BB6A` dark / `#2E7D32` light)
- **Fail**: Red (`#EF5350` dark / `#C62828` light)
- **Running**: Blue/Cyan (`#42A5F5` dark / `#1565C0` light)
- **Skip**: Gray (`#9E9E9E` dark / `#757575` light)

## Test Classification and Markers

D810 categorizes tests to manage execution time and environment requirements [tests/README.md:1-43]().

| Category | Path | Requirements | Purpose |
| :--- | :--- | :--- | :--- |
| **Unit** | `tests/unit/` | Pure Python | Tests internal logic, transforms, and helpers [tests/README.md:15-20]() |
| **Runtime** | `tests/system/runtime/` | IDA Pro | Tests API usage and semantic correctness invariants [tests/README.md:24-30]() |
| **E2E** | `tests/system/e2e/` | IDA + Hex-Rays | Full deobfuscation pipeline validation using real binaries [tests/README.md:35-40]() |

### Pytest Markers
The framework uses standard markers to filter tests [tests/README.md:61-69]():
- `@pytest.mark.ida_required`: Requires an IDA Pro environment.
- `@pytest.mark.hexrays`: Requires the Hex-Rays decompiler plugin.
- `@pytest.mark.slow`: Tests exceeding 10 seconds.
- `@pytest.mark.pure_python`: Can run without IDA Pro.

## Deterministic Project Resolution
To ensure tests are deterministic across different machines, the runner uses `_resolve_test_project_index`. This function prefers bundled project configurations in `src/d810/conf/` over user-modified configurations in `~/.idapro/cfg/d810` [src/d810/testing/runner.py:41-72]().

**Sources**: [src/d810/testing/runner.py:41-72]()

---

# Page: Hot Reloading

# Hot Reloading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/d810/_vendor/README.md](src/d810/_vendor/README.md)
- [src/d810/_vendor/__init__.py](src/d810/_vendor/__init__.py)
- [src/d810/_vendor/clang/LICENSE](src/d810/_vendor/clang/LICENSE)
- [src/d810/_vendor/clang/__init__.py](src/d810/_vendor/clang/__init__.py)
- [src/d810/_vendor/clang/cindex.py](src/d810/_vendor/clang/cindex.py)
- [src/d810/_vendor/ida_reloader.pyi](src/d810/_vendor/ida_reloader.pyi)
- [src/d810/_vendor/ida_reloader/LICENSE](src/d810/_vendor/ida_reloader/LICENSE)
- [src/d810/_vendor/ida_reloader/__init__.py](src/d810/_vendor/ida_reloader/__init__.py)
- [src/d810/_vendor/ida_reloader/ida_reloader.py](src/d810/_vendor/ida_reloader/ida_reloader.py)
- [src/d810/_vendor/typing_extensions.LICENSE](src/d810/_vendor/typing_extensions.LICENSE)
- [src/d810/_vendor/typing_extensions.py](src/d810/_vendor/typing_extensions.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/system/cases/known_issues.py](tests/system/cases/known_issues.py)
- [tests/system/cases/libobfuscated_comprehensive.py](tests/system/cases/libobfuscated_comprehensive.py)

</details>



The hot reload system enables developers to modify D810's Python source code and apply those changes to a running IDA session without restarting IDA. This significantly accelerates the development feedback loop when creating or debugging optimization rules.

## Purpose and Scope

The hot reload system addresses the challenge of reloading an interconnected Python package where modules have complex import dependencies. Simply calling `importlib.reload()` on modules in arbitrary order can fail because Python requires dependencies to be reloaded before their dependents. The system, implemented in `ida_reloader.py`, solves this by:

1. **Analyzing import dependencies** across all Python files in the `d810` package using AST parsing.
2. **Detecting circular imports** that would create reload ordering conflicts.
3. **Computing a valid topological order** that respects dependency constraints.
4. **Reloading modules** in that order to ensure consistency.

Sources: [src/d810/_vendor/ida_reloader/ida_reloader.py:1-10](), [src/d810/_vendor/ida_reloader/ida_reloader.py:81-128]()

## Architecture Overview

The hot reload system consists of components working together to safely reload the entire package. The `Reloader` class orchestrates the workflow, while `DependencyGraph` handles the analytical logic.

```mermaid
graph TB
    subgraph Trigger["Reload Trigger"]
        PLUGIN["ReloadablePluginBase"]
        ACTION["reload_package()"]
    end
    
    subgraph Analysis["Dependency Analysis"]
        DEPGRAPH["DependencyGraph"]
        SCANNER["Scanner"]
        VISITOR["_TypeCheckingVisitor"]
    end
    
    subgraph Execution["Reload Execution"]
        RELOAD_OP["Reloader.reload()"]
        IMPORTLIB["importlib.reload"]
    end
    
    subgraph State["Module State"]
        SYSMODS["sys.modules"]
        PKGPATH["package.__path__"]
    end
    
    PLUGIN -->|"calls"| ACTION
    ACTION -->|"instantiates"| DEPGRAPH
    ACTION -->|"uses"| SCANNER
    
    SCANNER -->|"walks package tree"| PKGPATH
    SCANNER -->|"parses each .py file"| VISITOR
    
    VISITOR -->|"extracts imports"| DEPGRAPH
    DEPGRAPH -->|"computes topo_order()"| RELOAD_OP
    
    RELOAD_OP -->|"for each module"| IMPORTLIB
    IMPORTLIB -->|"updates"| SYSMODS
```

**Diagram: Hot Reload System Architecture**

The reload process flows from user action through dependency analysis to module reloading. The `DependencyGraph` is the core analytical component.

Sources: [src/d810/_vendor/ida_reloader/ida_reloader.py:81-128](), [src/d810/_vendor/ida_reloader/ida_reloader.py:648-700]()

## DependencyGraph Class

The `DependencyGraph` class tracks import dependencies between modules and computes a safe reload order. It maintains bidirectional dependency maps and caches analytical results like cycle detection and topological ordering.

```mermaid
graph LR
    subgraph State["Internal State"]
        FWD["_module_dependencies: dict[str, set[str]]"]
        REV["_reverse_dependencies: dict[str, set[str]]"]
        CYCLES["_cycles: list[set[str]]"]
        TOPO["_topo_order: list[str]"]
        DIRTY["_dirty: bool"]
    end
    
    subgraph Operations["Core Operations"]
        SCAN_OP["scan_dependencies()"]
        UPDATE["update_dependencies()"]
        TOPOORDER["topo_order()"]
    end
    
    subgraph Analysis["Graph Analysis"]
        RECOMPUTE["_recompute_graph_info()"]
        KOSARAJU["Kosaraju SCC algorithm"]
        TOPOSORT["Topological sort"]
    end
    
    SCAN_OP -->|"populates"| FWD
    UPDATE -->|"updates"| FWD
    UPDATE -->|"marks"| DIRTY
    
    TOPOORDER -->|"triggers"| RECOMPUTE
    RECOMPUTE -->|"runs"| KOSARAJU
    RECOMPUTE -->|"runs"| TOPOSORT
    
    KOSARAJU -->|"produces"| CYCLES
    TOPOSORT -->|"produces"| TOPO
    RECOMPUTE -->|"clears"| DIRTY
```

**Diagram: DependencyGraph Internal Structure**

The graph maintains forward and reverse dependency maps. When analytical queries are made, it lazily recomputes cycle information and topological order only if the graph has changed (`_dirty` flag).

Sources: [src/d810/_vendor/ida_reloader/ida_reloader.py:129-141](), [src/d810/_vendor/ida_reloader/ida_reloader.py:321-399]()

### Key Data Structures

| Field | Type | Purpose |
|-------|------|---------|
| `_pkg_prefix` | `str` | Package name prefix (e.g., `"d810."`) to filter imports |
| `_module_dependencies` | `dict[str, set[str]]` | Maps each module to its direct dependencies |
| `_reverse_dependencies` | `dict[str, set[str]]` | Maps each module to modules that depend on it |
| `_dirty` | `bool` | Invalidates cached cycle/topo results when True |
| `_cycles` | `list[set[str]]` | Strongly connected components (import cycles) |
| `_topo_order` | `list[str]` | Dependency-respecting reload order |

Sources: [src/d810/_vendor/ida_reloader/ida_reloader.py:129-141]()

### Dependency Scanning

The `scan_dependencies` method parses Python source files using the `ast` module. It intelligently handles relative imports and filters out imports inside `TYPE_CHECKING` guards.

```mermaid
graph TD
    FILE["Python file"] -->|"read"| PARSE["ast.parse()"]
    PARSE -->|"produces"| TREE["AST tree"]
    TREE -->|"visit"| VISITOR["_TypeCheckingVisitor"]
    
    VISITOR -->|"for each node"| CHECK_IF{"is TYPE_CHECKING guard?"}
    CHECK_IF -->|"yes"| SKIP["skip block"]
    CHECK_IF -->|"no"| PROCESS["process node"]
    
    PROCESS --> CHECK_TYPE{"node type?"}
    CHECK_TYPE -->|"Import"| PROC_IMP["_process_import_node"]
    CHECK_TYPE -->|"ImportFrom"| PROC_FROM["_process_import_from_node"]
    
    PROC_IMP --> FILTER{"starts with pkg_prefix?"}
    PROC_FROM --> RESOLVE["resolve relative imports"]
    RESOLVE --> FILTER
    
    FILTER -->|"yes"| ADD["add to dependencies"]
```

**Diagram: Dependency Scanning Process**

The `_TypeCheckingVisitor` skips blocks guarded by `if TYPE_CHECKING:` or `if typing.TYPE_CHECKING:`.

Sources: [src/d810/_vendor/ida_reloader/ida_reloader.py:84-128](), [src/d810/_vendor/ida_reloader/ida_reloader.py:142-159]()

## Reload Workflow

The complete reload process follows a structured sequence from trigger to completion.

### Entry Point

The reload is typically triggered through `reload_package()`, which instantiates a `Reloader` and calls its `reload()` method.

Sources: [src/d810/_vendor/ida_reloader/ida_reloader.py:1016-1033]()

### Package Scanning

The `Scanner.scan` method walks the package tree using `pkgutil.walk_packages`, loading each module and registering it in `sys.modules`.

Sources: [src/d810/_vendor/ida_reloader/ida_reloader.py:612-646]()

### Topological Ordering Algorithm

The `_recompute_graph_info` method computes a safe reload order using Kosaraju's algorithm for strongly connected components (SCC) followed by topological sort of the condensed graph.

1. **SCC Identification**: Uses Kosaraju's two-pass DFS to find circular dependencies.
2. **Topological Sort**: Uses Kahn's algorithm on the condensed graph (where each SCC is a node).
3. **Implicit Parent Edges**: Adds edges from submodules to their parent packages to ensure parents are reloaded first.

Sources: [src/d810/_vendor/ida_reloader/ida_reloader.py:307-319](), [src/d810/_vendor/ida_reloader/ida_reloader.py:321-399]()

## Cycle Detection and Handling

Circular imports create ambiguity in reload order. The system detects these cycles and warns the user.

### Cycle Reporting

When cycles are detected (SCCs with size > 1), the `Reloader` prints a warning message.

Sources: [src/d810/_vendor/ida_reloader/ida_reloader.py:297-300](), [src/d810/_vendor/ida_reloader/ida_reloader.py:771-778]()

### Ordering Within Cycles

Within an SCC (cycle), modules are sorted alphabetically to ensure a deterministic reload order, even if the dependency constraint cannot be perfectly satisfied.

Sources: [src/d810/_vendor/ida_reloader/ida_reloader.py:386-387]()

## Integration with Plugin System

The `ReloadablePluginBase` class provides the infrastructure for a plugin to support hot reloading.

### Plugin Lifecycle Hooks

The system provides `Plugin` and `LateInitPlugin` classes that implement standard IDA plugin interfaces while integrating with the reloader.

Sources: [src/d810/_vendor/ida_reloader/ida_reloader.py:900-953](), [src/d810/_vendor/ida_reloader/ida_reloader.py:956-1013]()

### Reload Implementation

The `Reloader.reload()` method performs the following steps:
1. Scans the package for modules.
2. Updates the `DependencyGraph`.
3. Computes the topological order.
4. Iterates through the ordered list and calls `importlib.reload()` on each module.

Sources: [src/d810/_vendor/ida_reloader/ida_reloader.py:739-806]()

## Error Handling

### Suppression Mode

The `Reloader` can be configured to catch and log errors during the reload process instead of failing immediately.

Sources: [src/d810/_vendor/ida_reloader/ida_reloader.py:702-710](), [src/d810/_vendor/ida_reloader/ida_reloader.py:793-801]()

### Module Load Failures

If a module fails to load during the initial scan, the error is caught and logged, and the module is skipped.

Sources: [src/d810/_vendor/ida_reloader/ida_reloader.py:628-636]()

---

# Page: Debugging Tips

# Debugging Tips

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/src/c/ctree_optimizations.c](samples/src/c/ctree_optimizations.c)
- [src/d810/core/project.py](src/d810/core/project.py)
- [src/d810/core/stats.py](src/d810/core/stats.py)
- [src/d810/hexrays/hexrays_formatters.py](src/d810/hexrays/hexrays_formatters.py)
- [src/d810/hexrays/hexrays_hooks.py](src/d810/hexrays/hexrays_hooks.py)
- [src/d810/hexrays/microcode_dump.py](src/d810/hexrays/microcode_dump.py)
- [src/d810/manager.py](src/d810/manager.py)
- [src/d810/speedups/cythxr/_chexrays_api.pxd](src/d810/speedups/cythxr/_chexrays_api.pxd)
- [src/d810/speedups/cythxr/_chexrays_api.pyx](src/d810/speedups/cythxr/_chexrays_api.pyx)
- [tests/unit/test_cycle_detection.py](tests/unit/test_cycle_detection.py)
- [tests/unit/test_project_context.py](tests/unit/test_project_context.py)

</details>



## Purpose and Scope

This page provides practical guidance for debugging D810-ng optimization rules, including how to use the logging framework, track optimization stages through maturity levels, manage cycle detection, and identify common pitfalls in microcode manipulation. The focus is on techniques useful when developing or troubleshooting rules, whether instruction-level patterns or block-level CFG transformations.

For information about testing optimization rules systematically, see [Test Framework (7.2)](). For iterative development workflows with hot reloading, see [Hot Reloading (7.3)]().

---

## Logger System Architecture

D810-ng uses a custom logging framework built on Python's standard `logging` module, with extensions for per-thread diagnostic context and performance-optimized level checks.

### D810Logger and Mapped Diagnostic Context (MDC)

The `D810Logger` class supports thread-local MDC (Mapped Diagnostic Context). The MDC allows attaching key-value pairs (like the current Hex-Rays maturity level) to a thread. All log records emitted from that thread automatically include those values, which is critical for identifying which phase of decompilation produced a specific log entry.

```mermaid
graph TB
    subgraph "Thread Local Storage"
        MDC["MDC Dictionary<br/>{maturity: 'MMAT_LOCOPT'}"]
    end
    
    subgraph "Logger Hierarchy"
        ROOT["D810<br/>(root logger)"]
        OPT["D810.optimizer"]
        PATTERN["D810.pattern_search"]
        UNFLATTEN["D810.unflat"]
    end
    
    subgraph "Log Record Creation"
        RECORD["LogRecord"]
        FORMATTER["D810Formatter"]
        OUTPUT["File/Console Output"]
    end
    
    ROOT --> OPT
    ROOT --> PATTERN
    ROOT --> UNFLATTEN
    
    MDC -->|"inject context"| RECORD
    OPT -->|"makeRecord()"| RECORD
    RECORD --> FORMATTER
    FORMATTER -->|"format with maturity"| OUTPUT
```

The MDC is managed via the following mechanisms:
- `D810Logger.update_maturity(maturity_str)`: Store current maturity in MDC [src/d810/core/logging.py:350-356]().
- `D810Logger.reset_maturity()`: Clear maturity from MDC [src/d810/core/logging.py:358-361]().

**Sources:** [src/d810/core/logging.py:314-361](), [src/d810/hexrays/hexrays_hooks.py:90-91]()

### Performance-Optimized Level Checks

D810-ng uses `LevelFlag` for zero-allocation level checks in hot code paths. This avoids repeated traversals of the logger hierarchy in performance-critical sections like pattern matching.

```python
# In performance-critical code:
if logger.debug_on:
    logger.debug("Expensive operation: %s", compute_expensive_string())
```

**Sources:** [src/d810/core/logging.py:159-203]()

---

## Maturity Tracking

### Maturity Flow Through Optimization Pipeline

Hex-Rays processes microcode through several maturity levels. `InstructionOptimizerManager` tracks the current maturity and updates the MDC context so all log messages automatically include the stage prefix.

```mermaid
sequenceDiagram
    participant HR as "Hex-Rays Decompiler"
    participant HOOK as "HexraysDecompilationHook"
    participant INS_MGR as "InstructionOptimizerManager"
    participant LOGGER as "D810Logger (MDC)"
    
    HR->>HOOK: prolog(mba)
    HOOK->>LOGGER: update_maturity("STARTED")
    
    loop Each Maturity Level
        HR->>INS_MGR: func(blk, ins)
        INS_MGR->>LOGGER: update_maturity("MMAT_LOCOPT")
        Note over LOGGER: MDC now contains maturity
        INS_MGR->>INS_MGR: optimize instructions
    end
    
    HR->>HOOK: glbopt(mba)
    HOOK->>LOGGER: reset_maturity()
```

**Sources:** [src/d810/hexrays/hexrays_hooks.py:180-200](), [src/d810/manager.py:93-110]()

---

## Cycle Detection Debugging

A common issue in deobfuscation is the "ping-pong" effect where Rule A transforms `X -> Y` and Rule B transforms `Y -> X`, causing an infinite loop. D810-ng implements structural cycle detection to break these loops.

### Implementation and Tracking
`InstructionOptimizerManager` maintains a `_rewrite_seen` dictionary mapping instruction EAs to a set of structural hashes [src/d810/hexrays/hexrays_hooks.py:154-157](). If a rewrite produces an instruction hash already seen for that EA, the cycle is broken.

The hashing is performed by `hash_minsn`, which uses a Cython implementation for speed or a Python fallback [src/d810/hexrays/hexrays_hooks.py:57-64]().

```mermaid
graph TD
    INS["Instruction at EA"] --> HASH["hash_minsn(ins)"]
    HASH --> CHECK{"Hash in _rewrite_seen[EA]?"}
    CHECK -- Yes --> CYCLE["CYCLE_DETECTED Event"]
    CHECK -- No --> ALLOW["Allow Rewrite"]
    ALLOW --> ADD["Add Hash to _rewrite_seen[EA]"]
```

### Monitoring Cycles
You can monitor cycle detection via `OptimizationStatistics`:
- `total_cycles_detected`: Global counter of broken loops [src/d810/core/stats.py:95]().
- `cycles_detected`: Dictionary mapping optimizer names to cycle counts [src/d810/core/stats.py:92-94]().

**Sources:** [src/d810/hexrays/hexrays_hooks.py:28-64](), [src/d810/core/stats.py:164-175]()

---

## Debugging Tools and Formatters

D810-ng provides specialized formatters to inspect microcode state without relying on IDA's default `dstr()` which can be slow or omit details.

### Microcode Inspection
| Function | File | Purpose |
|----------|------|---------|
| `format_minsn_t` | [src/d810/hexrays/hexrays_formatters.py:43-53]() | Caches and returns printable representation of `minsn_t`. |
| `mop_tree` | [src/d810/hexrays/hexrays_formatters.py:56-149]() | Recursively formats a `mop_t` tree (e.g., nested `mop_d`). |
| `dump_microcode_for_debug` | [src/d810/hexrays/hexrays_hooks.py:19-22]() | Dumps full MBA state to file for offline analysis. |
| `dump_microcode_json` | [src/d810/hexrays/microcode_dump.py:188-228]() | Serializes microcode to JSON for LLM or external tool analysis. |

### Diagnostic Events
The `OptimizationStatistics` class emits `OptimizationEvent` instances that can be hooked for real-time debugging [src/d810/core/stats.py:14-35]():
- `RULE_APPLIED`: Emitted when a rule successfully transforms code [src/d810/core/stats.py:158]().
- `CFG_RULE_PATCHES`: Emitted when a block-level rule modifies the CFG [src/d810/core/stats.py:162]().

**Sources:** [src/d810/core/stats.py:14-35](), [src/d810/hexrays/hexrays_formatters.py:56-149]()

---

## Common Pitfalls and Solutions

### Instruction Size Validation
A common source of Hex-Rays crashes is creating instructions with mismatched operand sizes. D810-ng uses `check_ins_mop_size_are_ok` to validate results before swapping them into the microcode stream [src/d810/hexrays/hexrays_hooks.py:218-234]().

**Symptom:** `Invalid optimized instruction` error in the D810 log.
**Solution:** Ensure that for `m_add`, `m_sub`, etc., `ins.l.size == ins.r.size == ins.d.size`. For `m_xdu`/`m_xds`, ensure the destination size is strictly larger than the source.

### Stale AST Caches
D810-ng caches the conversion from `mop_t` to `AstNode` in `MOP_TO_AST_CACHE`. If you modify microcode manually without clearing this cache, pattern matching may fail or match old data.
**Solution:** The `D810Manager` clears these caches automatically during state transitions [src/d810/manager.py:241-242]().

### Rule Filtering in Debugging
When a specific rule is suspected of causing issues, you can use `ProjectContext` to dynamically disable it during a debugging session:

```python
with state.for_project("my_config.json") as ctx:
    ctx.remove_rule("XorSimplificationRule")
    # Decompile now to see if the issue persists
```

**Sources:** [src/d810/core/project.py:149-200](), [src/d810/manager.py:241-242]()

---

## Profiling Optimization Performance

If decompilation becomes slow, use the built-in profiling support in `D810Manager`.

1. **cProfile**: Captures detailed function call statistics [src/d810/manager.py:58-91]().
2. **pyinstrument**: Provides a statistical profiler with a call tree view [src/d810/manager.py:128-130]().

To enable profiling, set `_profiling_enabled` to `True` in the manager. The results are dumped to the `d810_logs` directory as `.prof` or `.html` files [src/d810/manager.py:185-200]().

**Sources:** [src/d810/manager.py:58-91](), [src/d810/manager.py:168-200]()

---

# Page: Code Quality and Static Analysis

# Code Quality and Static Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/actions/ensure-ida-sdk/action.yml](.github/actions/ensure-ida-sdk/action.yml)
- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [.github/workflows/python.yml](.github/workflows/python.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [.importlinter](.importlinter)
- [README.md](README.md)
- [ida-plugin.json](ida-plugin.json)
- [pyproject.toml](pyproject.toml)
- [rules/no-borrowed-mop-storage.yml](rules/no-borrowed-mop-storage.yml)
- [rules/no-concrete-isinstance.yml](rules/no-concrete-isinstance.yml)
- [rules/no-legacy-optimizationstorage.yml](rules/no-legacy-optimizationstorage.yml)
- [rules/no-ui-direct-function-rule-storage.yml](rules/no-ui-direct-function-rule-storage.yml)
- [sgconfig.yml](sgconfig.yml)
- [src/d810/__init__.py](src/d810/__init__.py)
- [src/d810/hexrays/mop_snapshot.py](src/d810/hexrays/mop_snapshot.py)
- [src/d810/speedups/cythxr/mop_snapshot.pyx](src/d810/speedups/cythxr/mop_snapshot.pyx)
- [src/d810/speedups/install.py](src/d810/speedups/install.py)
- [tests/system/runtime/test_pattern_speedups.py](tests/system/runtime/test_pattern_speedups.py)
- [tests/unit/optimizers/microcode/flow/flattening/__init__.py](tests/unit/optimizers/microcode/flow/flattening/__init__.py)
- [tests/unit/test_mop_snapshot_guard.py](tests/unit/test_mop_snapshot_guard.py)
- [tools/install_speedups.py](tools/install_speedups.py)

</details>



This section documents the multi-layered static analysis and quality assurance framework used in D810-ng. The system ensures structural integrity, prevents memory safety issues common in Hex-Rays plugin development, and enforces architectural boundaries.

## Overview of the Quality Pipeline

The D810-ng pipeline integrates specialized tools to handle different aspects of code health:
*   **ast-grep / Semgrep**: Enforces microcode-specific safety rules (e.g., preventing dangling `mop_t` pointers).
*   **Import Linter**: Enforces architectural layering and prevents circular dependencies.
*   **CI/CD (GitHub Actions)**: Automates cross-platform builds and testing across multiple Python and IDA Pro versions.

### Code Quality Data Flow

The following diagram illustrates how code changes move through the automated quality checks before being merged.

**Quality Assurance Workflow**
```mermaid
graph TD
    "Developer" -- "Push/PR" --> "CI_Pipeline[GitHub Actions]"
    subgraph "Static Analysis"
        "CI_Pipeline" --> "ast-grep[ast-grep / rules/]"
        "CI_Pipeline" --> "ImportLinter[import-linter / .importlinter]"
    end
    subgraph "Dynamic Verification"
        "CI_Pipeline" --> "UnitTests[pytest tests/unit]"
        "CI_Pipeline" --> "SystemTests[Docker/IDA Pro tests/system]"
    end
    "ast-grep" --> "Status"
    "ImportLinter" --> "Status"
    "UnitTests" --> "Status"
    "SystemTests" --> "Status"
    "Status" -- "All Pass" --> "Release[Build Wheels / PyPI]"
```
**Sources:** [.github/workflows/python.yml:1-121](), [.github/workflows/deploy.yml:1-106]()

---

## Microcode Safety Rules (ast-grep)

D810-ng uses `ast-grep` (and formerly Semgrep-compatible syntax) to prevent common pitfalls when interacting with the IDA Pro SDK. The most critical rule involves the lifecycle of `mop_t` objects.

### The `mop_t` Safety Contract
In Hex-Rays, a `mop_t` obtained from a basic block or instruction is a "borrowed" pointer. If the microcode optimizer runs or a block is modified, these pointers may be recycled by the C++ engine, leading to `SIGSEGV` if accessed in Python [src/d810/hexrays/mop_snapshot.py:1-10]().

The rule `no-borrowed-mop-storage` [rules/no-borrowed-mop-storage.yml:12-14]() enforces that any persistent storage of a micro-operand must use `MopSnapshot`.

| Allowed Pattern | Description |
|:---|:---|
| `OBJ.mop = MopSnapshot.from_mop(mop)` | Captures a value-type snapshot of the operand [rules/no-borrowed-mop-storage.yml:35](). |
| `OBJ.mop = get_constant_mop(val, sz)` | Uses a safe, cached constant operand [rules/no-borrowed-mop-storage.yml:40](). |
| `OBJ.mop = None` | Safely clears a reference [rules/no-borrowed-mop-storage.yml:44](). |
| `OBJ.mop = SRC.mop` | Copying an already-existing snapshot [rules/no-borrowed-mop-storage.yml:46](). |

**Sources:** [src/d810/hexrays/mop_snapshot.py:1-35](), [rules/no-borrowed-mop-storage.yml:1-90]()

---

## Architectural Boundaries (Import Linter)

D810-ng uses `import-linter` to maintain a strict "onion" architecture. This prevents the core deobfuscation logic from becoming tightly coupled to the UI or specific Hex-Rays maturity levels.

### Import Boundary Diagram
This diagram maps the logical layers to the directory structures enforced by the linter.

**Dependency Layering**
```mermaid
graph BT
    subgraph "External/UI Layer"
        "d810ng.py"
        "d810.core.ui"
    end
    subgraph "Plugin Orchestration"
        "d810.core.state"
        "d810.core.manager"
    end
    subgraph "Optimization Engines"
        "d810.optimizers.instruction"
        "d810.optimizers.block"
    end
    subgraph "Core Infrastructure"
        "d810.hexrays.ast"
        "d810.hexrays.mop_snapshot"
        "d810.mba.dsl"
    end

    "External/UI Layer" --> "Plugin Orchestration"
    "Plugin Orchestration" --> "Optimization Engines"
    "Optimization Engines" --> "Core Infrastructure"
```

**Sources:** [.github/workflows/python.yml:58-60](), [pyproject.toml:27-28](), [.importlinter]()

---

## CI/CD Pipeline Implementation

The pipeline is defined in `.github/workflows/python.yml` and consists of four primary stages to ensure cross-platform compatibility and performance.

### 1. Static Analysis Stage
Runs `ast-grep` against the rules defined in `rules/` and checks import boundaries using `lint-imports` [.github/workflows/python.yml:15-31]().

### 2. Unit Test Stage
Executes `pytest` across Python versions 3.10 through 3.13. This stage includes:
*   Installing dependencies via `uv` for speed [.github/workflows/python.yml:50-53]().
*   Compiling repo-local speedups [.github/workflows/python.yml:55-57]().
*   Running tests marked as `pure_python` which do not require an IDA Pro installation [pyproject.toml:53]().

### 3. Speedups Build Stage
Verifies that the Cython-based acceleration modules (like `cythxr`) build correctly on Linux, Windows, and macOS [.github/workflows/python.yml:69-121](). It requires the IDA SDK to be present to link against microcode headers [.github/workflows/python.yml:80]().

### 4. System Test Stage (Dockerized)
Since D810-ng interacts deeply with the Hex-Rays decompiler, system tests are run inside a Docker container containing IDA Pro 9.2 [.github/workflows/python.yml:122-165](). This ensures that:
*   Optimization rules actually produce the expected microcode in a live environment.
*   The plugin handles real-world obfuscation patterns (e.g., O-LLVM, Tigress) [.github/workflows/python.yml:163]().

**Sources:** [.github/workflows/python.yml:1-180](), [pyproject.toml:46-60]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/d810/expr/ast.py](src/d810/expr/ast.py)
- [src/d810/expr/p_ast.py](src/d810/expr/p_ast.py)
- [src/d810/expr/utils.py](src/d810/expr/utils.py)
- [src/d810/expr/z3_utils.py](src/d810/expr/z3_utils.py)
- [src/d810/hexrays/hexrays_helpers.py](src/d810/hexrays/hexrays_helpers.py)
- [src/d810/optimizers/microcode/instructions/pattern_matching/handler.py](src/d810/optimizers/microcode/instructions/pattern_matching/handler.py)
- [src/d810/speedups/expr/c_ast.pyx](src/d810/speedups/expr/c_ast.pyx)
- [tests/unit/test_cache.py](tests/unit/test_cache.py)
- [tests/unit/test_loggers.py](tests/unit/test_loggers.py)

</details>



## Purpose and Scope

This section provides comprehensive API documentation for d810-ng's core classes, functions, and modules. It serves as a reference for developers who want to:

- **Understand the internal architecture** of d810-ng's optimization framework
- **Extend the plugin** by creating custom optimization rules
- **Integrate d810-ng** into other IDA Pro workflows
- **Contribute** to the d810-ng codebase

For step-by-step tutorials on creating custom rules, see [Creating Instruction Rules](#6.2) and [Creating Block Rules](#6.3). For architectural overviews, see [Core Architecture](#3).

**Detailed API Documentation:**
- [AST API](#8.1) - Abstract syntax tree representation and manipulation
- [Microcode Helpers API](#8.2) - Hex-Rays microcode wrappers and utilities
- [Optimization Rule Base Classes](#8.3) - Base classes for creating optimization rules
- [Z3 Utilities API](#8.4) - Symbolic analysis and Z3 integration
- [CFG Manipulation API](#8.5) - Control flow graph transformation utilities

## API Organization

D810's API is organized into five major subsystems, each providing distinct functionality while maintaining tight integration through shared abstractions.

```mermaid
graph TB
    subgraph "Layer 1: IDA Integration"
        IDA_TYPES["ida_hexrays types<br/>minsn_t, mop_t, mblock_t, mba_t"]
    end
    
    subgraph "Layer 2: Core Representations"
        AST_API["AST API<br/>d810.expr.ast<br/>AstBase, AstNode, AstLeaf<br/>AstConstant, AstProxy"]
        MICRO_API["Microcode Helpers API<br/>d810.hexrays.hexrays_helpers<br/>MicroInstruction, MicroOperand<br/>MicrocodeOpcode, MaturityLevel"]
    end
    
    subgraph "Layer 3: Analysis Engines"
        Z3_API["Z3 Utilities API<br/>d810.expr.z3_utils<br/>ast_to_z3_expression<br/>z3_check_mop_equality"]
        CFG_API["CFG Manipulation API<br/>d810.optimizers.flow.cfg_utils<br/>create_block, duplicate_block<br/>change_successor, verify_mba"]
    end
    
    subgraph "Layer 4: Extension Points"
        RULE_API["Optimization Rule Base Classes<br/>d810.optimizers.microcode.instructions.handler<br/>OptimizationRule<br/>InstructionOptimizationRule<br/>FlowOptimizationRule"]
    end
    
    subgraph "Layer 5: Infrastructure"
        LOG_API["Logging Framework<br/>d810.core.logging<br/>D810Logger<br/>LoggerConfigurator"]
        CACHE_API["Caching System<br/>d810.core.cache<br/>CacheImpl"]
    end
    
    IDA_TYPES -->|wraps| AST_API
    IDA_TYPES -->|wraps| MICRO_API
    
    AST_API -->|powers| Z3_API
    MICRO_API -->|manipulates| CFG_API
    
    AST_API -->|consumed by| RULE_API
    MICRO_API -->|consumed by| RULE_API
    Z3_API -->|used by| RULE_API
    CFG_API -->|used by| RULE_API
    
    AST_API -.->|logs with| LOG_API
    RULE_API -.->|logs with| LOG_API
    
    AST_API -.->|caches in| CACHE_API
```

**Sources:** [src/d810/expr/ast.py:12-166](), [src/d810/hexrays/hexrays_helpers.py:32-150](), [src/d810/core/logging.py:4-48](), [src/d810/core/cache.py:7-105]()

### Layer 1: IDA Integration

Raw types from the `ida_hexrays` module (`minsn_t`, `mop_t`, `mblock_t`, `mba_t`) provide the foundation. D810 wraps these in higher-level abstractions for safer, more maintainable code.

### Layer 2: Core Representations

| API Module | Purpose | Key Classes |
|------------|---------|-------------|
| **AST API** | Convert Hex-Rays microcode to an analyzable tree structure | `AstBase`, `AstNode`, `AstLeaf`, `AstConstant`, `AstProxy` |
| **Microcode Helpers API** | Type-safe wrappers around Hex-Rays primitives with modern Python idioms | `MicroInstruction`, `MicroOperand`, `MicrocodeOpcode`, `MaturityLevel`, `OperandType` |

### Layer 3: Analysis Engines

| API Module | Purpose | Key Functions |
|------------|---------|---------------|
| **Z3 Utilities API** | Convert AST to Z3 expressions for symbolic reasoning | `ast_to_z3_expression()`, `z3_check_mop_equality()` |
| **CFG Manipulation API** | Create, modify, and verify control flow graphs | `create_block()`, `duplicate_block()`, `change_successor()`, `verify_mba()` |

### Layer 4: Extension Points

| API Module | Purpose | Key Base Classes |
|------------|---------|------------------|
| **Optimization Rule Base Classes** | Abstract interfaces for implementing custom optimization rules | `OptimizationRule`, `InstructionOptimizationRule`, `FlowOptimizationRule`, `PatternMatchingRule` |

### Layer 5: Infrastructure

| API Module | Purpose | Key Classes |
|------------|---------|-------------|
| **Logging Framework** | Thread-safe logging with MDC support and maturity tracking | `D810Logger`, `LoggerConfigurator` |
| **Caching System** | High-performance caching with various eviction policies | `CacheImpl`, `LFU`, `lru_cache` |

## Common Patterns and Conventions

### Frozen/Mutable Object Pattern

D810 uses an immutable-by-default pattern for AST nodes to enable safe caching and sharing. The `AstProxy` class implements copy-on-write semantics.

```mermaid
stateDiagram-v2
    [*] --> Frozen: AST created and cached
    Frozen --> Frozen: Read operations<br/>(no copy needed)
    Frozen --> Mutable: First write operation<br/>(clone triggered)
    Mutable --> Mutable: Subsequent writes<br/>(no copy needed)
    Mutable --> [*]: AST consumed
```

**Key API Elements:**
- `AstBase.is_frozen` property - Check if an AST is immutable [src/d810/expr/p_ast.py:91]()
- `AstBase.freeze()` method - Make an AST immutable [src/d810/expr/p_ast.py:97]()
- `AstBase.clone()` method - Create a mutable copy [src/d810/expr/p_ast.py:94]()

**Sources:** [src/d810/expr/p_ast.py:80-135](), [src/d810/speedups/expr/c_ast.pyx:81-152]()

### Global Caching Architecture

D810 maintains global caches for performance, ensuring shared instances across subsystems.

| Cache | Purpose | Key | Location |
|-------|---------|-----|----------|
| `MOP_CONSTANT_CACHE` | Reuse constant `mop_t` objects | `(value, size)` | [src/d810/expr/utils.py:3]() |
| `MOP_TO_AST_CACHE` | Reuse AST templates | `(mop_key, str)` | [src/d810/expr/utils.py:3]() |

**Cache Key Generation:**

```mermaid
graph LR
    MOP["ida_hexrays.mop_t"] -->|get_mop_key| KEY["(type, size, ...)"]
    KEY -->|lookup| CACHE["MOP_TO_AST_CACHE"]
    CACHE -->|hit| PROXY["AstProxy(frozen_ast)"]
    CACHE -->|miss| BUILD["Build new AST"]
    BUILD -->|freeze + cache| CACHE
```

**Key Functions:**
- `get_mop_key()` - Generate hashable cache key from `mop_t` [src/d810/expr/ast.py:163]()
- `get_constant_mop()` - Retrieve cached constant operand [src/d810/expr/ast.py:162]()

**Sources:** [src/d810/expr/utils.py:132-136](), [src/d810/expr/ast.py:102-147](), [src/d810/expr/p_ast.py:55-68]()

### MDC Logging Pattern

D810's logging framework implements Mapped Diagnostic Context (MDC) for contextual logging. This allows maturity level and other context to be automatically included in all log messages within a scope.

```mermaid
sequenceDiagram
    participant Code
    participant D810Logger
    participant MDC_Storage
    
    Code->>D810Logger: update_maturity("LOCOPT")
    D810Logger->>MDC_Storage: set "maturity" = "LOCOPT"
    
    Code->>D810Logger: logger.info("Optimizing...")
    D810Logger->>MDC_Storage: get_mdc("maturity")
    MDC_Storage-->>D810Logger: "LOCOPT"
    D810Logger->>Log: "[LOCOPT] Optimizing..."
```

**Key API Elements:**
- `D810Logger.update_maturity(maturity: str)` - Set maturity in MDC [tests/unit/test_loggers.py:43]()
- `D810Logger.get_mdc(key: str)` - Retrieve value from MDC [tests/unit/test_loggers.py:44]()

**Sources:** [tests/unit/test_loggers.py:39-45](), [src/d810/core/logging.py:4-5]()

## Type System and Enumerations

D810 provides type-safe enumerations and metadata for Hex-Rays primitives, enabling structural pattern matching and efficient lookups.

```mermaid
classDiagram
    class OPCODES_INFO {
        +name: str
        +nb_operands: int
        +is_commutative: bool
        +symbol: str
    }
    
    class CTYPE_SIGNED_TABLE {
        +1: c_int8
        +2: c_int16
        +4: c_int32
        +8: c_int64
    }
    
    class AstBase {
        <<abstract>>
        +mop: mop_t
        +ast_index: int
        +is_node() bool
        +is_leaf() bool
        +is_constant() bool
    }
    
    class AstNode {
        +opcode: int
        +left: AstBase
        +right: AstBase
    }
    
    class AstLeaf {
        +name: str
        +mop: mop_t
    }
    
    AstBase <|-- AstNode
    AstBase <|-- AstLeaf
```

**Sources:** [src/d810/hexrays/hexrays_helpers.py:32-150](), [src/d810/expr/utils.py:6-17](), [src/d810/expr/ast.py:17-100]()

### Z3 Integration and Symbolic Analysis

D810 bridges the gap between IDA microcode and symbolic reasoning via Z3.

| Function | Input | Purpose |
|----------|-------|---------|
| `ast_to_z3_expression` | `AstNode \| AstLeaf` | Converts D810 AST to Z3 BitVec [src/d810/expr/z3_utils.py:173]() |
| `z3_check_mop_equality` | `mop_t, mop_t` | Semantically compares two operands [src/d810/expr/z3_utils.py:31]() |
| `create_z3_vars` | `list[AstLeaf]` | Generates symbolic variables for AST leaves [src/d810/expr/z3_utils.py:149]() |

**Sources:** [src/d810/expr/z3_utils.py:23-50](), [src/d810/expr/z3_utils.py:149-173]()

## Key API Interfaces

### AstBase Interface

All AST nodes implement the `AstBase` abstract interface (or the `AstBaseProtocol` for hot-reload safety).

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `is_node()` | `bool` | Check if instance is `AstNode` [src/d810/expr/ast.py:90]() |
| `is_leaf()` | `bool` | Check if instance is `AstLeaf` [src/d810/expr/ast.py:94]() |
| `is_constant()` | `bool` | Check if instance is constant [src/d810/expr/ast.py:98]() |
| `evaluate(dict)` | `int` | Symbolically execute with concrete values [src/d810/expr/p_ast.py:127]() |
| `get_depth_signature(depth)` | `list[str]` | Generate hierarchical key for pattern storage [src/d810/expr/p_ast.py:130]() |

**Sources:** [src/d810/expr/ast.py:80-101](), [src/d810/expr/p_ast.py:80-135]()

### PatternMatchingRule Interface

The `PatternMatchingRule` extends the basic optimization rule to provide pattern-based replacement logic.

| Attribute / Method | Purpose |
|--------------------|---------|
| `PATTERN` | Abstract property returning the search pattern [src/d810/optimizers/microcode/instructions/pattern_matching/handler.py:79]() |
| `REPLACEMENT_PATTERN` | Abstract property returning the replacement AST [src/d810/optimizers/microcode/instructions/pattern_matching/handler.py:84]() |
| `check_candidate()` | Optional hook for additional validation logic [src/d810/optimizers/microcode/instructions/pattern_matching/handler.py:127]() |
| `FUZZ_PATTERN` | Boolean flag to enable pattern variation generation [src/d810/optimizers/microcode/instructions/pattern_matching/handler.py:59]() |

**Sources:** [src/d810/optimizers/microcode/instructions/pattern_matching/handler.py:57-131]()

## Subsection Navigation

The following subsections provide detailed API reference for each major component:

1. **[AST API](#8.1)** - Complete reference for `AstBase`, `AstNode`, `AstLeaf`, `AstConstant`, `AstProxy`, and AST builder functions.
2. **[Microcode Helpers API](#8.2)** - Reference for microcode wrappers, opcodes, and helper functions.
3. **[Optimization Rule Base Classes](#8.3)** - API for `OptimizationRule`, `InstructionOptimizationRule`, and `FlowOptimizationRule`.
4. **[Z3 Utilities API](#8.4)** - Reference for Z3 integration, AST-to-Z3 conversion, and symbolic checking.
5. **[CFG Manipulation API](#8.5)** - Reference for control flow graph transformation functions.

---

# Page: AST API

# AST API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.importlinter](.importlinter)
- [src/d810/expr/ast.py](src/d810/expr/ast.py)
- [src/d810/expr/p_ast.py](src/d810/expr/p_ast.py)
- [src/d810/expr/z3_utils.py](src/d810/expr/z3_utils.py)
- [src/d810/hexrays/mop_snapshot.py](src/d810/hexrays/mop_snapshot.py)
- [src/d810/optimizers/microcode/instructions/pattern_matching/handler.py](src/d810/optimizers/microcode/instructions/pattern_matching/handler.py)
- [src/d810/speedups/cythxr/mop_snapshot.pyx](src/d810/speedups/cythxr/mop_snapshot.pyx)
- [src/d810/speedups/expr/c_ast.pyx](src/d810/speedups/expr/c_ast.pyx)
- [tests/system/runtime/test_pattern_speedups.py](tests/system/runtime/test_pattern_speedups.py)
- [tests/unit/test_mop_snapshot_guard.py](tests/unit/test_mop_snapshot_guard.py)

</details>





## Purpose and Scope

This page documents the Abstract Syntax Tree (AST) API that forms the core representation layer in D810-ng. The AST system converts Hex-Rays microcode (`mop_t` and `minsn_t` objects) into a custom tree structure that enables pattern matching, symbolic evaluation, and microcode regeneration.

This page covers:
- Core AST class hierarchy (`AstBase`, `AstNode`, `AstLeaf`, `AstConstant`, `AstProxy`)
- Conversion functions (`mop_to_ast()`, `minsn_to_ast()`)
- AST operations (`evaluate()`, `get_pattern()`, `create_mop()`, `get_depth_signature()`)
- Caching and copy-on-write mechanisms

For higher-level architectural context about how the AST system fits into D810's optimization pipeline, see [AST System](#3.3). For Z3 integration that consumes AST, see [Z3 Symbolic Analysis](#5.3) and [Z3 Utilities API](#8.4). For the microcode emulator that uses AST evaluation, see [Microcode Emulation](#5.4).

---

## AST Class Hierarchy

The AST system uses an inheritance hierarchy rooted at `AstBase`, which defines the abstract interface for all AST nodes.

```mermaid
classDiagram
    class AstBase {
        <<abstract>>
        +mop: mop_t | MopSnapshot | None
        +dest_size: int | None
        +ea: int | None
        +ast_index: int | None
        +sub_ast_info_by_index: dict
        +is_frozen: bool
        +clone() AstBase
        +freeze() None
        +is_node() bool
        +is_leaf() bool
        +is_constant() bool
        +compute_sub_ast() None
        +get_leaf_list() list
        +reset_mops() None
        +create_mop(ea) mop_t
        +get_pattern() str
        +evaluate(dict) int
        +get_depth_signature(depth) list
    }
    
    class AstNode {
        +opcode: int | None
        +left: AstBase | None
        +right: AstBase | None
        +dst: AstBase | None
        +dst_mop: mop_t | None
        +leafs: list
        +leafs_by_name: dict
        +check_pattern_and_copy_mops(ast, read_only=False) bool
        +update_leafs_mop(other) bool
        +create_minsn(ea, dest=None) minsn_t
        +evaluate_with_leaf_info(leafs_info, leafs_values) int
        +compute_sub_ast() None
    }
    
    class AstLeaf {
        +name: str
        +mop: mop_t | MopSnapshot | None
        +z3_var: Any
        +z3_var_name: str | NotGiven
        +value: int | None
        +size: int | None
        +update_leafs_mop(other) bool
        +check_pattern_and_copy_mops(ast, read_only=False) bool
        +evaluate(dict_index_to_value) int
    }
    
    class AstConstant {
        +expected_value: int | None
        +expected_size: int | None
        +value: int | None
    }
    
    class AstProxy {
        -_target: AstBase
        -_ensure_mutable() None
        +clone() AstBase
        +freeze() None
        +is_node() bool
        +is_leaf() bool
        +is_constant() bool
        +evaluate(dict) int
        +check_pattern_and_copy_mops(ast, read_only=False) bool
    }
    
    AstBase <|-- AstNode
    AstBase <|-- AstLeaf
    AstLeaf <|-- AstConstant
    AstBase <|-- AstProxy
    AstProxy o-- AstBase : wraps
```

**Sources:** [src/d810/expr/ast.py:11-162](), [src/d810/expr/p_ast.py:80-213](), [src/d810/speedups/expr/c_ast.pyx:81-221]()

---

## AstBase: Abstract Interface

`AstBase` is the abstract base class defining the common interface for all AST node types. It uses the `abc` module to enforce implementation of key methods.

### Core Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `mop` | `ida_hexrays.mop_t \| MopSnapshot \| None` | Reference to the Hex-Rays microcode operand this AST represents |
| `dest_size` | `int \| None` | Size in bytes of the result produced by this expression |
| `ea` | `int \| None` | Effective address where this expression originates |
| `ast_index` | `int \| None` | Unique index in the AST builder context for deduplication |
| `sub_ast_info_by_index` | `dict[int, AstInfo]` | Mapping of sub-AST indices to usage information |

**Sources:** [src/d810/expr/p_ast.py:80-85]() (pure Python base class interface)

### Abstract Methods

All AST subclasses must implement:

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `is_frozen()` | `bool` | Check if this AST is immutable |
| `clone()` | `AstBase` | Create a mutable deep copy |
| `freeze()` | `None` | Make this AST and all children immutable |
| `is_node()` | `bool` | Check if this is an `AstNode` (operation) |
| `is_leaf()` | `bool` | Check if this is an `AstLeaf` (variable/constant) |
| `is_constant()` | `bool` | Check if this represents a constant value |
| `compute_sub_ast()` | `None` | Build the sub-AST usage map |
| `get_leaf_list()` | `list[AstLeaf]` | Collect all leaf nodes in this tree |
| `reset_mops()` | `None` | Clear cached `mop_t` references |
| `_copy_mops_from_ast(other, read_only=False)` | `bool` | Copy `mop` references from another AST during pattern matching |
| `create_mop(ea)` | `ida_hexrays.mop_t` | Convert this AST back to Hex-Rays microcode |
| `get_pattern()` | `str` | Generate structural pattern string |
| `evaluate(dict_index_to_value)` | `int` | Symbolically evaluate expression |
| `get_depth_signature(depth)` | `list[str]` | Generate depth-based signature for pattern indexing |

**Sources:** [src/d810/expr/p_ast.py:81-152](), [src/d810/speedups/expr/c_ast.pyx:81-148]()

---

## AstNode: Operation Nodes

`AstNode` represents operations in the AST tree (arithmetic, logical, comparison, etc.). It corresponds to Hex-Rays microcode instructions with opcodes like `m_add`, `m_xor`, `m_shl`, etc.

### Structure

```python
AstNode(
    opcode: int | None,           # Hex-Rays opcode, e.g., ida_hexrays.m_add
    left: AstBase | None,         # Left operand (for unary/binary ops)
    right: AstBase | None,        # Right operand (for binary ops)
    dst: AstBase | None           # Destination operand (ternary ops)
)
```

### Key Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `opcode` | `int | None` | Hex-Rays microcode opcode |
| `left` | `AstBase | None` | Left child AST |
| `right` | `AstBase | None` | Right child AST |
| `dst` | `AstBase | None` | Destination AST for store ops |
| `dst_mop` | `mop_t | None` | Original microcode destination operand |
| `opcodes` | `list[int]` | List of opcode variants or accumulated ops |
| `is_candidate_ok` | `bool` | Flag for pattern candidate validity |
| `leafs` | `list[AstLeaf]` | All leaves referenced in subtree |
| `leafs_by_name` | `dict[str, AstLeaf]` | Map leaf name to leaf for equality checks |
| `func_name` | `str` | Optional function name (usually empty) |
| `_is_frozen` | `bool` | Immutable freeze flag |
| `_depth_sig_cache` | `dict[int, list[str]]` | Cache for depth signature results |

**Sources:** [src/d810/expr/p_ast.py:154-208](), [src/d810/speedups/expr/c_ast.pyx:154-209]()

---

### Pattern Matching

`check_pattern_and_copy_mops(other: AstNode | AstLeaf, read_only: bool = False) -> bool`

This is the primary pattern matching mechanism that compares a pattern AST (`self`) against a candidate AST (`other`) and attempts to copy `mop` references.

- Recursively matches subtree structure and opcode
- Checks that leaves with identical names map to equal operands (called _implicit equalities_)
- Copies mop_t references from candidate into pattern to enable proper microcode generation later
- If `read_only=True`, skips copying mops but still verifies structural and equality constraints

Failure returns `False`, success returns `True`.

### Leaf Implicit Equalities

When matching, leaves with the same `name` must have semantically equal `mop` operands. The private method `_check_implicit_equalities()` builds these constraints to avoid invalid matches.

### Microcode Generation

`create_minsn(ea: int, dest: minsn_t | None = None) -> ida_hexrays.minsn_t`

Builds a Hex-Rays microcode instruction recursively corresponding to this AST. Used by `create_mop()`.

```mermaid
flowchart TD
    A[AstNode] --> L[Left child create_mop]
    A --> R[Right child create_mop]
    A --> D[Destination child create_mop]
    A --> I[Create minsn_t instruction]
    I --> M[Assign created minsn operands]
    M --> Return
```

`create_mop(ea: int)` calls `create_minsn()` and wraps the instruction in a `mop_t`.

### Evaluation

`evaluate(dict_index_to_value: dict[int, int]) -> int`

Recursively evaluates expression, applying opcode semantics (50+ opcodes supported, including arithmetic, bitwise, comparison, flag ops).

Raises `AstEvaluationException` if unsupported opcode encountered.

### Sub-AST Computation

`compute_sub_ast()` populates `sub_ast_info_by_index` with usage counts for all sub-nodes, enabling usage-based optimizations.

### Pattern Signature

`get_pattern()` returns a string representation like:

```
AstNode(m_add, AstLeaf("x_0"), AstConstant("0x10", 16))
```

Useful for debugging and pattern matching.

### Depth Signature

`get_depth_signature(depth: int) -> list[str]`

Returns a hierarchical signature used by `PatternStorage` to index patterns by shape.

---

## AstLeaf: Variable and Register Operands

Represents leaves in the AST tree: variables, registers, memory references.

### Attributes

| Name | Type | Description |
|------|------|-------------|
| `name` | `str` | Symbolic name like "x_0" or "eax.4" |
| `mop` | `mop_t | None` | Associated Hex-Rays operand |
| `z3_var` | `Any` | Z3 symbolic variable for symbolic analysis |
| `z3_var_name` | `str | NotGiven` | Name for z3_var |
| `value` | `int | None` | Constant value if leaf is constant |
| `size` | `int | None` | Operand size in bytes |

### Pattern Matching

`_copy_mops_from_ast(other: AstBase, read_only: bool = False) -> bool`

Matches any `mop` operand, copies mop reference if not read-only.

### Evaluation

`evaluate(dict_index_to_value)`

- If constant (`mop.t == mop_n`), returns literal value
- Else looks up variable value in provided dictionary by `ast_index`, raises error if missing

---

## AstConstant: Literal Values

Specialized subclass of `AstLeaf` representing compile-time constant values.

### Pattern Matching Constraint

Only matches numeric constant operands with an expected value (or captures value if no expected).

Implements stricter `_copy_mops_from_ast()` ensuring `mop.t == mop_n` and matching expected value.

---

## AstProxy: Copy-on-Write Wrapper

Implements transparent proxying of a frozen AST node to enable efficient copy-on-write semantics.

### Purpose

- `MOP_TO_AST_CACHE` stores **frozen AST templates** shared across consumers
- `AstProxy` wraps shared templates to avoid expensive deep copies on reads
- On first mutation, proxy clones template and switches to owning a mutable copy

### Internal Behavior

```mermaid
flowchart TB
    MOP_TO_AST_CACHE["MOP_TO_AST_CACHE (frozen templates)"]
    TemplateAST["Frozen AstNode/AstLeaf"]
    
    MOP_TO_AST_CACHE --> AstProxy1["AstProxy (wraps Template)"]
    MOP_TO_AST_CACHE --> AstProxy2["AstProxy (wraps Template)"]
    
    AstProxy1 -- reads --> TemplateAST
    AstProxy2 -- reads --> TemplateAST
    
    AstProxy1 -- first write --> Clone1["Clone Template AST (mutable)"]
    Clone1 -- subsequent writes --> AstProxy1[owns mutable]
```

- Attribute **reads** are forwarded to `_target` without cloning
- Attribute **writes** trigger `_ensure_mutable()` which clones `_target` if frozen
- Abstract methods forward to current `_target`

### Read Access

For getter attributes, proxy returns its own attributes if set, else delegates to `_target`.

### Write Access

Writes always call `_ensure_mutable()` first to provide an isolated mutable copy.

---

## Conversion Functions

### mop_to_ast(mop: ida_hexrays.mop_t) -> AstProxy | None

- Converts a Hex-Rays operand `mop_t` into an AST wrapped in an `AstProxy`
- Uses a fast key `get_mop_key(mop)` for global caching
- Returns cached proxies if available, otherwise builds AST using `mop_to_ast_internal`
- Caches failure as `None` to prevent repeated retries
- Calls `compute_sub_ast()` and freezes the object prior to caching
- Returns `AstProxy` wrapping the frozen object, or `None` on failure

```mermaid
flowchart TD
    Start["mop_to_ast(mop)"]
    Start --> Key["key = get_mop_key(mop)"]
    Key --> CheckCache{"key in MOP_TO_AST_CACHE?"}
    CheckCache -->|Yes| Cached[Any]
    Cached -->|None| ReturnNone["return None"]
    Cached -->|template| ReturnProxy["return AstProxy(template)"]
    CheckCache -->|No| Build["AST = mop_to_ast_internal(mop, context)"]
    Build -->|None| CacheNone["Cache None for key"]
    CacheNone --> ReturnNone
    Build -->|AST| Compute["AST.compute_sub_ast()"]
    Compute --> Freeze["AST.freeze()"]
    Freeze --> Cache["Store in MOP_TO_AST_CACHE"]
    Cache --> ReturnProxy
```

**Handling duplicates:** Uses `AstBuilderContext` to deduplicate within a single conversion by reusing constructed AST nodes for identical mop keys.

---

### minsn_to_ast(minsn: ida_hexrays.minsn_t) -> AstProxy | None

- Converts a Hex-Rays instruction `minsn_t` into an AST proxy
- Forbids opcodes not representable as AST (e.g. `m_jtbl`, `m_goto`)
- Uses `create_from_insn(minsn)` to create a `mop_t` wrapping the instruction
- Delegates to `mop_to_ast()` for actual conversion
- Records the original `dst` of the instruction in the resulting AST proxy for accurate rewriting

---

### mop_to_ast_internal(mop: ida_hexrays.mop_t, context: AstBuilderContext, root=False) -> AstBase | None

- Recursive internal function to build AST nodes from mop operands with deduplication
- For `mop_d` (subinstruction), recursively builds left and right AST nodes for the instruction
- Supports many opcodes and special cases (e.g. constants, pairs, helpers)
- For `mop_n`, creates `AstConstant` nodes with cached constant mop
- Deduplicates AST nodes within the recursion by caching via `context.mop_key_to_index`
- Handles fallback to leaf node for unsupported operand types

---

## Key Helper: get_mop_key(mop: ida_hexrays.mop_t) -> tuple

- Creates a stable, fast-to-compute hashable key tuple for caching AST nodes by operand
- Includes `mop.t`, `mop.size`, and operand-specific attributes (register id, numeric value, offset, etc.)
- Crucially **ignores most SSA `valnum`s** to unify different SSA versions of the same variable under one key
- Exception: `mop_n` (numeric constants) include `valnum` and value to distinguish literals
- Key is used both for AST caching and deduplication inside `mop_to_ast_internal`

---

## Caching Architecture

### MOP_TO_AST_CACHE

- Global cache mapping mop keys to *frozen* AST templates (or None for failures)
- Survives plugin reloads to avoid re-analysis
- Enables sharing and copy-on-write proxying

### MOP_CONSTANT_CACHE

- Caches `mop_t` objects representing constant numbers for reuse
- Avoids repeated creation of constant operand objects in Hex-Rays API
- Used by `AstConstant.create_mop()` for efficiency

---

## AST Operations Reference

### evaluate(dict_index_to_value: dict[int, int]) -> int

- Symbolically evaluates the AST expression tree using provided leaf values
- Supports arithmetic, bitwise, shifts, logic, comparisons, and flag ops
- Masks results to the node's `dest_size`
- Throws `AstEvaluationException` if an unsupported microcode opcode is encountered
- Returns 0 for unsupported or unknown operations (e.g., `m_call`) to allow partial evaluation

### get_pattern() -> str

- Produces a structural, human-readable string pattern
- Used for pattern matching and debug visualization
- Consistent format allows hashing and comparison in pattern matching framework

### create_mop(ea: int) -> ida_hexrays.mop_t

- Converts AST node back to Hex-Rays microcode operand
- For `AstNode` recursively creates instruction tree and wraps in mop_t
- For `AstConstant` returns a cached constant mop from `MOP_CONSTANT_CACHE`
- For `AstLeaf` clones the stored mop operand via `mop.assign()` for safety

### get_depth_signature(depth: int) -> list[str]

- Generates a hierarchical signature list for the tree at the specified depth
- Used to index patterns for quick lookup in `PatternStorage`
- Encodes node types as opcode strings and leaf/constant as "L"/"C"
- Pads missing children with "N"

---

## Usage Patterns

### Basic Conversion

```python
from d810.expr.ast import mop_to_ast, minsn_to_ast

# Convert a microcode operand to an AST proxy
ast = mop_to_ast(mop)
if ast is None:
    # Unsupported operand
    pass

# Convert full instruction to AST proxy
ast = minsn_to_ast(minsn)
```

### Pattern Matching Workflow

```python
pattern = AstNode(ida_hexrays.m_xor, AstLeaf("x"), AstLeaf("x"))
candidate = mop_to_ast(instruction.l)
if pattern.check_pattern_and_copy_mops(candidate):
    # Successfully matched pattern, mop references copied
    replacement = AstConstant("0", 0, candidate.size)
    replacement.mop = get_constant_mop(0, candidate.size)
    new_mop = replacement.create_mop(instruction.ea)
    instruction.l = new_mop
```

### Symbolic Evaluation

```python
values = {leaf.ast_index: 42 for leaf in ast.get_leaf_list() if leaf.ast_index is not None}
try:
    result = ast.evaluate(values)
    print(f"Value: {hex(result)}")
except AstEvaluationException:
    # Partial or unsupported expression
    pass
```

### Cache Management

```python
from d810.expr.ast import clear_mop_to_ast_cache

# Clear cache when analysis context changes
clear_mop_to_ast_cache()
```

### AstProxy Handling

- Proxies are returned by `mop_to_ast()`
- Reads transparently delegated to frozen target AST
- First write clones the target from frozen to mutable
- Saves memory and CPU by sharing

---

## Performance Considerations

- **Caching and deduplication** reduce AST building time by orders of magnitude, critical for large complex MBAs
- **Copy-on-write proxy** ensures minimal allocations during read-only pattern tests
- Avoids use-after-free due to Hex-Rays internal operand recycling by cloning mop references in `create_mop()`
- Implementation uses Cython speedups if available, falling back to pure Python otherwise

---

## Related APIs

- **Z3 Integration**: See [Z3 Utilities API](#8.4) for functions that convert AST to Z3 expressions and perform symbolic checking.
- **Microcode Emulator**: See [Microcode Emulation](#5.4) which uses `evaluate()` to interpret microcode.
- **Pattern Storage**: See [Pattern Matching System](#4.3) for hierarchical pattern indexing using `get_depth_signature()`.
- **Microcode Helpers**: See [Microcode Helpers API](#8.2) for Hex-Rays opcode constants and helper utility functions used by the AST system.

---

## Sources

- `src/d810/expr/ast.py:1-166`, `src/d810/expr/p_ast.py:80-213`
- `src/d810/speedups/expr/c_ast.pyx:81-221`
- `src/d810/hexrays/mop_snapshot.py:1-153`
- `src/d810/core/utils.py:130-150`
- `src/d810/core/typing.py:5-40`
- `tests/system/runtime/test_pattern_speedups.py:1-194`

---

# Page: Microcode Helpers API

# Microcode Helpers API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/d810/expr/utils.py](src/d810/expr/utils.py)
- [src/d810/hexrays/__init__.py](src/d810/hexrays/__init__.py)
- [src/d810/hexrays/hexrays_helpers.py](src/d810/hexrays/hexrays_helpers.py)
- [tests/system/runtime/hexrays/__init__.py](tests/system/runtime/hexrays/__init__.py)
- [tests/system/runtime/hexrays/test_mop_snapshot.py](tests/system/runtime/hexrays/test_mop_snapshot.py)
- [tests/unit/test_cache.py](tests/unit/test_cache.py)
- [tests/unit/test_loggers.py](tests/unit/test_loggers.py)

</details>



This page documents the microcode helper API provided by `hexrays_helpers.py`, which offers modern, type-safe Python wrappers around IDA Hex-Rays' native microcode primitives (`minsn_t`, `mop_t`). These helpers provide readable property names, structural pattern matching support, and convenient utility functions for working with microcode during optimization.

For AST conversion and analysis capabilities, see [AST API](). For optimization rule base classes that consume these types, see [Optimization Rule Base Classes]().

---

## Overview of Microcode Representation

The D810 microcode helpers bridge the gap between IDA's C++-based `ida_hexrays` API and idiomatic Python code. The system provides:

- **Type-safe enumerations** (`MicrocodeOpcode`, `MaturityLevel`, `OperandType`) instead of raw integers.
- **Dataclass wrappers** (`MicroInstruction`, `MicroOperand`) with readable property names.
- **Helper functions** for comparing, extracting, and validating microcode structures.
- **Constants and lookup tables** for opcode metadata, maturity levels, and operand types.
- **Snapshot mechanisms** (`MopSnapshot`) for capturing immutable operand states for caching and comparison [src/d810/hexrays/mop_snapshot.py:4-77]().

### Natural Language to Code Entity Space: Microcode Concepts
This diagram maps abstract microcode concepts to the specific classes and enums implemented in the API.

```mermaid
graph TB
    subgraph "IDA Hex-Rays Native Types"
        MINSN["minsn_t<br/>(C++ instruction)"]
        MOP["mop_t<br/>(C++ operand)"]
        MCODE["mcode_t<br/>(raw opcode int)"]
        MOPT["mopt_t<br/>(raw operand type int)"]
        MMAT["mba_maturity_t<br/>(raw maturity int)"]
    end
    
    subgraph "D810 Type-Safe Wrappers"
        MICROINS["MicroInstruction<br/>dataclass wrapper"]
        MICROOP["MicroOperand<br/>dataclass wrapper"]
        OPCODE_ENUM["MicrocodeOpcode<br/>IntEnum (0x00-0x34)"]
        OPTYPE_ENUM["OperandType<br/>IntEnum (0-16)"]
        MAT_ENUM["MaturityLevel<br/>IntEnum (0-7)"]
        MOPSNAP["MopSnapshot<br/>Immutable state"]
    end
    
    subgraph "Helper Functions"
        EQUAL["equal_mops_ignore_size<br/>equal_bnot_mop<br/>equal_mops_bypass_xdu"]
        EXTRACT["extract_num_mop<br/>extract_by_opcode_type<br/>extract_literal_from_mop"]
        CHECK["check_ins_mop_size_are_ok<br/>check_mop_is_result_of<br/>is_check_mop"]
        HELPER["MicrocodeHelper<br/>get_mcode_name<br/>get_mmat_name<br/>diff_mmat"]
    end
    
    MINSN -->|"wraps"| MICROINS
    MOP -->|"wraps"| MICROOP
    MCODE -->|"enum"| OPCODE_ENUM
    MOPT -->|"enum"| OPTYPE_ENUM
    MMAT -->|"enum"| MAT_ENUM
    MOP -->|"snapshot"| MOPSNAP
    
    MICROINS -->|"uses"| EQUAL
    MICROOP -->|"uses"| EQUAL
    MICROINS -->|"uses"| EXTRACT
    MICROINS -->|"uses"| CHECK
```
**Sources:** [src/d810/hexrays/hexrays_helpers.py:1-1812](), [src/d810/hexrays/mop_snapshot.py:1-77]()

---

## Core Enumerations

### MicrocodeOpcode

`MicrocodeOpcode` is a type-safe `IntEnum` representing Hex-Rays microcode opcodes. Each opcode has properties describing its semantics defined in `OPCODES_INFO` [src/d810/hexrays/hexrays_helpers.py:32-166]().

| Opcode | Value | Operands | Commutative | Symbol | Description |
|--------|-------|----------|-------------|--------|-------------|
| `NOP` | 0x00 | 0 | ✓ | — | No operation |
| `STX` | 0x01 | 2 | ✗ | — | Store to memory |
| `LDX` | 0x02 | 2 | ✗ | — | Load from memory |
| `MOV` | 0x04 | 1 | ✗ | — | Move/copy value |
| `ADD` | 0x0C | 2 | ✓ | `+` | Addition |
| `SUB` | 0x0D | 2 | ✗ | `-` | Subtraction |
| `OR` | 0x13 | 2 | ✓ | `\|` | Bitwise OR |
| `AND` | 0x14 | 2 | ✓ | `&` | Bitwise AND |
| `XOR` | 0x15 | 2 | ✓ | `^` | Bitwise XOR |

**Sources:** [src/d810/hexrays/hexrays_helpers.py:815-943](), [src/d810/hexrays/hexrays_helpers.py:956-1024]()

---

### MaturityLevel

`MaturityLevel` represents the stages of Hex-Rays microcode optimization. D810 hooks into specific maturity levels to apply transformations [src/d810/hexrays/hexrays_helpers.py:1027-1067]().

| Level | Value | Name | Description |
|-------|-------|------|-------------|
| `GENERATED` | 0 | `"generated"` | Raw microcode from assembly |
| `LOCOPT` | 2 | `"locopt"` | Local optimizations, stack variable naming |
| `GLBOPT1` | 4 | `"glbopt1"` | Global optimizations, block merging |
| `LVARS` | 7 | `"lvars"` | SSA analysis, local variable renaming |

**Sources:** [src/d810/hexrays/hexrays_helpers.py:169-180](), [src/d810/hexrays/hexrays_helpers.py:1027-1067]()

---

### OperandType

`OperandType` categorizes microcode operands by their underlying representation [src/d810/hexrays/hexrays_helpers.py:1070-1113]().

| Type | Value | Name | Description |
|------|-------|------|-------------|
| `REG` | 1 | `mop_r` | Register operand |
| `MEM` | 2 | `mop_n` | Numeric constant |
| `STKVAR` | 4 | `mop_S` | Stack variable |
| `INS` | 7 | `mop_d` | Nested instruction |
| `HELPER` | 14 | `mop_h` | Helper function call |

**Sources:** [src/d810/hexrays/hexrays_helpers.py:182-199](), [src/d810/hexrays/hexrays_helpers.py:1070-1113]()

---

## Core Dataclasses

### MicroInstruction

`MicroInstruction` is a dataclass wrapper around `ida_hexrays.minsn_t` that provides readable property names and type safety [src/d810/hexrays/hexrays_helpers.py:1270-1555]().

**Key Properties:**
- **Operand access (readable):** `left_operand`, `right_operand`, `destination_operand`.
- **Context-aware operand access:** `condition_operand` and `jump_target` for jump instructions [src/d810/hexrays/hexrays_helpers.py:1463-1478]().
- **Type checking:** `is_call`, `is_jump`, `is_arithmetic`, `has_side_effects`.

**Sources:** [src/d810/hexrays/hexrays_helpers.py:1270-1555]()

### MicroOperand

`MicroOperand` wraps `ida_hexrays.mop_t` with readable properties and type checking methods [src/d810/hexrays/hexrays_helpers.py:1121-1268]().

**Key Features:**
- **Value extraction:** `value(signed=True)` or `constant_value` for numeric operands [src/d810/hexrays/hexrays_helpers.py:1210-1215]().
- **Nested access:** `nested_instruction` returns a `MicroInstruction` if the operand is of type `mop_d` [src/d810/hexrays/hexrays_helpers.py:1223-1227]().

**Sources:** [src/d810/hexrays/hexrays_helpers.py:1121-1268]()

### MopSnapshot

`MopSnapshot` is a frozen dataclass used to store an immutable state of a `MicroOperand` [src/d810/hexrays/mop_snapshot.py:11-37](). It is primarily used for caching and identifying operands across different optimization passes.

- **Equality and Hashing:** Implements `__eq__` and `__hash__` for use in dictionaries and caches [src/d810/hexrays/mop_snapshot.py:11-37]().
- **Cache Keys:** Provides `to_cache_key()` to generate a deterministic tuple for lookup [src/d810/hexrays/mop_snapshot.py:31-37]().

**Sources:** [src/d810/hexrays/mop_snapshot.py:4-77]()

---

## Helper Functions

### Equality and Comparison

D810 provides specialized equality checking functions to handle microcode nuances:

- `equal_mops_ignore_size(lo, ro)`: Compares operands regardless of their bit-width [src/d810/hexrays/hexrays_helpers.py:278-292]().
- `equal_mops_bypass_xdu(lo, ro)`: Compares operands while stripping `m_xdu` (zero-extend) wrappers [src/d810/hexrays/hexrays_helpers.py:328-341]().
- `equal_bnot_mop(lo, ro)`: Checks if one operand is the bitwise NOT of the other (e.g., `~x` vs `-(x+1)`) [src/d810/hexrays/hexrays_helpers.py:343-356]().

**Sources:** [src/d810/hexrays/hexrays_helpers.py:278-384]()

### Arithmetic and Bitwise Utilities

The `expr.utils` module provides low-level arithmetic helpers for symbolic execution and constant folding:

| Function | Description |
|----------|-------------|
| `unsigned_to_signed` | Converts value based on byte size using `ctypes` [src/d810/expr/utils.py:36-37](). |
| `get_add_cf` | Calculates the Carry Flag for an addition [src/d810/expr/utils.py:48-50](). |
| `__ROL4__` | Rotates a 32-bit value left [src/d810/expr/utils.py:108-109](). |
| `get_msb` | Extracts the most significant bit based on byte size [src/d810/expr/utils.py:44-45](). |

**Sources:** [src/d810/expr/utils.py:1-131]()

---

## API Entity Interaction
This diagram illustrates how the various helper classes and utilities interact during an optimization step.

```mermaid
graph TD
    subgraph "D810 Optimization Step"
        RULE["OptimizationRule"]
        INS_WRAP["MicroInstruction"]
        OP_WRAP["MicroOperand"]
        SNAP["MopSnapshot"]
        CACHE["CacheImpl (LFU/LRU)"]
    end

    subgraph "Processing Flow"
        RULE -->|"wraps minsn_t"| INS_WRAP
        INS_WRAP -->|"extracts mop_t"| OP_WRAP
        OP_WRAP -->|"creates"| SNAP
        SNAP -->|"used as key in"| CACHE
        RULE -->|"validates sizes"| VALIDATE["check_ins_mop_size_are_ok"]
        RULE -->|"computes flags"| EXPR_UTIL["expr.utils (get_add_cf, etc.)"]
    end
```
**Sources:** [src/d810/hexrays/hexrays_helpers.py:409-473](), [src/d810/hexrays/mop_snapshot.py:4-77](), [src/d810/expr/utils.py:48-50](), [tests/unit/test_cache.py:7-25]()

---

## Constants and Categorization

Opcodes are categorized to simplify rule logic [src/d810/hexrays/hexrays_helpers.py:201-251]():

- `BOOLEAN_OPCODES`: `m_lnot`, `m_bnot`, `m_or`, `m_and`, `m_xor`.
- `ARITHMETICAL_OPCODES`: `m_neg`, `m_add`, `m_sub`, `m_mul`, etc.
- `CONTROL_FLOW_OPCODES`: All jump and branch instructions.
- `MBA_RELATED_OPCODES`: Operations typically involved in Mixed Boolean-Arithmetic obfuscation.

**Sources:** [src/d810/hexrays/hexrays_helpers.py:201-251]()

---

## Caching Infrastructure

D810 implements a robust caching system for microcode analysis results using `CacheImpl` [tests/unit/test_cache.py:18-42]().

- **Eviction Policies:** Supports LRU (Least Recently Used) and LFU (Least Frequently Used) [tests/unit/test_cache.py:43-52](), [tests/unit/test_cache.py:204-220]().
- **Weak References:** Can store weak keys or values to prevent memory leaks in the IDA environment [tests/unit/test_cache.py:105-130]().
- **Statistics:** Tracks hits and misses for performance monitoring [tests/unit/test_cache.py:29-42]().

**Sources:** [tests/unit/test_cache.py:7-220]()

---

# Page: Optimization Rule Base Classes

# Optimization Rule Base Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/d810/expr/emulator.py](src/d810/expr/emulator.py)
- [src/d810/hexrays/ida_utils.py](src/d810/hexrays/ida_utils.py)
- [src/d810/mba/rules/__init__.py](src/d810/mba/rules/__init__.py)
- [src/d810/mba/rules/_base.py](src/d810/mba/rules/_base.py)
- [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py](src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py)
- [src/d810/optimizers/microcode/flow/handler.py](src/d810/optimizers/microcode/flow/handler.py)
- [src/d810/optimizers/microcode/flow/jumps/handler.py](src/d810/optimizers/microcode/flow/jumps/handler.py)
- [src/d810/optimizers/microcode/handler.py](src/d810/optimizers/microcode/handler.py)
- [src/d810/optimizers/microcode/instructions/analysis/handler.py](src/d810/optimizers/microcode/instructions/analysis/handler.py)
- [src/d810/optimizers/microcode/instructions/chain/handler.py](src/d810/optimizers/microcode/instructions/chain/handler.py)
- [src/d810/optimizers/microcode/instructions/early/handler.py](src/d810/optimizers/microcode/instructions/early/handler.py)
- [src/d810/optimizers/microcode/instructions/early/mem_read.py](src/d810/optimizers/microcode/instructions/early/mem_read.py)
- [src/d810/optimizers/microcode/instructions/egraph/egglog_handler.py](src/d810/optimizers/microcode/instructions/egraph/egglog_handler.py)
- [src/d810/optimizers/microcode/instructions/egraph/handler.py](src/d810/optimizers/microcode/instructions/egraph/handler.py)
- [src/d810/optimizers/microcode/instructions/handler.py](src/d810/optimizers/microcode/instructions/handler.py)
- [src/d810/optimizers/microcode/instructions/pattern_matching/experimental.py](src/d810/optimizers/microcode/instructions/pattern_matching/experimental.py)
- [src/d810/optimizers/microcode/instructions/peephole/fold_readonlydata.py](src/d810/optimizers/microcode/instructions/peephole/fold_readonlydata.py)
- [src/d810/optimizers/microcode/instructions/peephole/handler.py](src/d810/optimizers/microcode/instructions/peephole/handler.py)
- [src/d810/optimizers/microcode/instructions/peephole/local_const_propagation.py](src/d810/optimizers/microcode/instructions/peephole/local_const_propagation.py)
- [src/d810/optimizers/microcode/instructions/z3/handler.py](src/d810/optimizers/microcode/instructions/z3/handler.py)
- [tests/system/runtime/test_optimizer_prefiltering.py](tests/system/runtime/test_optimizer_prefiltering.py)

</details>



## Purpose and Scope

This page documents the base classes used to create optimization rules in D810. These abstract base classes define the interface and shared behavior for all optimization transformations, whether they operate on individual instructions or entire control flow graphs. For documentation of specific rule implementations, see [Examples and Patterns](#9). For information about how rules are discovered and registered, see [Registry and Auto-Registration](#6.1).

The base classes fall into two major categories:
1. **Instruction-level rules** - operate on individual `minsn_t` instructions.
2. **Block-level rules** - operate on `mblock_t` basic blocks and control flow (CFG).

## Class Hierarchy

The following diagram illustrates the relationship between the base optimization classes and the `Registrant` interface used for auto-discovery.

### Optimization Rule Hierarchy
```mermaid
classDiagram
    class OptimizationRule {
        <<base>>
        +NAME: str
        +DESCRIPTION: str
        +maturities: list
        +config: dict
        +configure(kwargs)
        +name property
        +description property
    }
    
    class InstructionOptimizationRule {
        <<abstract>>
        +maturities: list
        +check_and_replace(blk, ins)*
    }
    
    class GenericPatternRule {
        <<abstract>>
        +PATTERNS: list
        +pattern_candidates: list
        +PATTERN property*
        +REPLACEMENT_PATTERN property*
        +check_candidate(candidate)*
        +get_valid_candidates(ins)
        +get_replacement(candidate)
    }
    
    class PatternMatchingRule {
        +FUZZ_PATTERN: bool
        +fuzz_pattern: bool
        +_generate_pattern_candidates()
        +check_pattern_and_replace(pattern, ast)
    }
    
    class FlowOptimizationRule {
        <<abstract>>
        +_current_maturity: int
        +maturities: list
        +use_whitelist: bool
        +use_blacklist: bool
        +optimize(blk)*
        +current_maturity property
    }
    
    class Registrant {
        <<interface>>
        Auto-registration
    }
    
    OptimizationRule <|-- InstructionOptimizationRule
    OptimizationRule <|-- FlowOptimizationRule
    InstructionOptimizationRule <|-- GenericPatternRule
    GenericPatternRule <|-- PatternMatchingRule
    InstructionOptimizationRule ..|> Registrant
    FlowOptimizationRule ..|> Registrant
```

**Sources:** [src/d810/optimizers/microcode/handler.py:34-87](), [src/d810/optimizers/microcode/instructions/handler.py:21-39](), [src/d810/optimizers/microcode/flow/handler.py:31-71]()

## OptimizationRule

`OptimizationRule` is the root base class for all optimization rules in D810. It provides common configuration and metadata functionality shared by both instruction-level and block-level rules.

### Key Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `NAME` | `str \| None` | Class-level name override for the rule [src/d810/optimizers/microcode/handler.py:35]() |
| `DESCRIPTION` | `str \| None` | Human-readable description of the rule's behavior [src/d810/optimizers/microcode/handler.py:36]() |
| `maturities` | `list[int]` | Hex-Rays maturity levels at which this rule executes [src/d810/optimizers/microcode/handler.py:59]() |
| `config` | `dict` | Configuration dictionary loaded from project JSON [src/d810/optimizers/microcode/handler.py:60]() |
| `CONFIG_SCHEMA` | `tuple` | Defines typed metadata (`ConfigParam`) for UI generation [src/d810/optimizers/microcode/handler.py:38-56]() |

### Core Methods

**`configure(kwargs: dict) -> None`**
Initializes the rule with configuration from the project file. The base implementation handles common fields like `maturities` (converted from strings via `string_to_maturity`) and `dump_intermediate_microcode` [src/d810/optimizers/microcode/handler.py:67-75]().

**`name` property**
Returns the rule's name, defaulting to the class name if `NAME` is not set [src/d810/optimizers/microcode/handler.py:76-80]().

**Sources:** [src/d810/optimizers/microcode/handler.py:34-87]()

## InstructionOptimizationRule

`InstructionOptimizationRule` is the abstract base class for all instruction-level optimization rules. These rules examine individual `minsn_t` instructions and optionally return a replacement instruction. This class is marked `abc.ABC` to prevent it from being instantiated directly [src/d810/optimizers/microcode/instructions/handler.py:21-26]().

### Abstract Interface

**`check_and_replace(blk: mblock_t, ins: minsn_t) -> minsn_t | None`**
The core method that subclasses must implement. It receives the basic block (`blk`) and the instruction (`ins`). It returns `None` if the rule does not apply, or a new `minsn_t` instance to replace the original [src/d810/optimizers/microcode/instructions/handler.py:34-36]().

### Integration with Registry
By inheriting from `Registrant`, any concrete subclass is automatically registered in the global D810 registry, allowing the `InstructionOptimizerManager` to discover and instantiate it based on configuration [src/d810/optimizers/microcode/instructions/handler.py:21]().

**Sources:** [src/d810/optimizers/microcode/instructions/handler.py:21-39]()

## GenericPatternRule

`GenericPatternRule` provides infrastructure for rules that match AST patterns against instructions. It extends `InstructionOptimizationRule` and adds pattern matching capabilities using the D810 AST system.

### Pattern Definition Interface

Subclasses must implement abstract properties to define matching logic:
- **`PATTERN`**: Returns the `AstNode` pattern to match against microcode [src/d810/optimizers/microcode/instructions/handler.py:52-55]().
- **`REPLACEMENT_PATTERN`**: Returns the `AstNode` used to generate the replacement [src/d810/optimizers/microcode/instructions/handler.py:57-60]().

### Core Methods

**`get_valid_candidates(instruction: minsn_t, stop_early: bool = True) -> list[AstNode]`**
Converts the microcode instruction to an AST using `minsn_to_ast` and tests it against `pattern_candidates`. It performs a read-only check first to avoid unnecessary memory allocations [src/d810/optimizers/microcode/instructions/handler.py:62-85]().

**`get_replacement(candidate: AstNode) -> minsn_t | None`**
Generates the replacement instruction by updating the `REPLACEMENT_PATTERN` with captured mops from the matched candidate and calling `create_minsn` [src/d810/optimizers/microcode/instructions/handler.py:87-124]().

**Sources:** [src/d810/optimizers/microcode/instructions/handler.py:39-145]()

## FlowOptimizationRule

`FlowOptimizationRule` is the base class for block-level optimizations that analyze or modify control flow. Unlike instruction rules, flow rules directly modify the microcode graph and return a change count.

### CFG Modification Safety
Rules that modify the CFG directly must declare their safety via markers [src/d810/optimizers/microcode/flow/handler.py:34-57]():
- **`USES_DEFERRED_CFG`**: `True` if the rule uses `DeferredGraphModifier` (safe at any maturity) [src/d810/optimizers/microcode/flow/handler.py:67]().
- **`SAFE_MATURITIES`**: List of maturities where direct CFG mods are safe [src/d810/optimizers/microcode/flow/handler.py:68]().

### Abstract Interface

**`optimize(blk: mblock_t) -> int`**
The core method subclasses must implement. It receives the basic block to optimize and returns the number of changes made [src/d810/optimizers/microcode/flow/handler.py:129-132]().

### Execution Filtering
Flow rules support whitelisting and blacklisting specific functions by their entry address (`EA`) [src/d810/optimizers/microcode/flow/handler.py:62-64](). This is configured via `whitelisted_functions` and `blacklisted_functions` in the project configuration [src/d810/optimizers/microcode/flow/handler.py:164-182]().

**Sources:** [src/d810/optimizers/microcode/flow/handler.py:31-182]()

## Optimizer Manager Classes

Optimizer managers orchestrate the execution of rules. They handle maturity gating and performance pre-filtering.

### InstructionOptimizer Execution Flow
This diagram bridges the natural language concept of "Filtering" to the code entities that perform it.

```mermaid
graph TD
    subgraph "Pre-Filtering Layers"
        M_GATE["Maturity Gate<br/>(InstructionOptimizer.maturities)"]
        OP_GATE["Opcode Gate<br/>(InstructionOptimizer._allowed_root_opcodes)"]
        SCOPE_GATE["Rule Scope Gate<br/>(InstructionOptimizerManager)"]
    end

    START["InstructionOptimizer.get_optimized_instruction()"] --> M_GATE
    M_GATE -->|"Match"| OP_GATE
    OP_GATE -->|"Match"| SCOPE_GATE
    SCOPE_GATE -->|"Active"| RULE_CALL["Rule.check_and_replace()"]
    
    RULE_CALL -->|"Replacement"| SUCCESS["Update Statistics<br/>(OptimizationStatistics)"]
    RULE_CALL -->|"None"| NEXT["Next Rule"]
```

**Sources:** [src/d810/optimizers/microcode/instructions/handler.py:187-210](), [tests/system/runtime/test_optimizer_prefiltering.py:47-142]()

### Specialized Managers

- **`InstructionOptimizer`**: Manages general `InstructionOptimizationRule` instances [src/d810/optimizers/microcode/instructions/handler.py:150]().
- **`Z3Optimizer`**: Specifically manages `Z3Rule` instances, which use the Z3 theorem prover for symbolic analysis [src/d810/optimizers/microcode/instructions/z3/handler.py:55-62]().
- **`PatternOptimizer`**: Uses `PatternStorage` to index patterns by depth signatures for fast lookup [src/d810/optimizers/microcode/instructions/pattern_matching/handler.py:237-245]().

## Implementation Example: Constant Propagation

The `StackVariableConstantPropagationRule` is a sophisticated `FlowOptimizationRule` that performs function-wide dataflow analysis.

### Dataflow Analysis Data Flow
```mermaid
graph TD
    subgraph "Phase A: Analysis"
        GEN["GEN/KILL Sets<br/>(per block)"]
        FIXED["Fixed-point Iteration<br/>(_run_dataflow)"]
        MAP["ConstMap<br/>(var -> value)"]
    end

    subgraph "Phase B: Rewrite"
        WALK["Instruction Walker<br/>(_slow_run_on_function)"]
        FOLD["Operand Folding<br/>(_process_operand)"]
    end

    GEN --> FIXED
    FIXED --> MAP
    MAP --> WALK
    WALK --> FOLD
    FOLD -->|"Changes > 0"| VERIFY["safe_verify(mba)"]
```

**Key Logic:**
- It runs only once per function per maturity, triggered from block serial 1 [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py:123-142]().
- It supports a Cython fast path via `_fast_dataflow` for performance [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py:167-185]().
- It uses `ALLOW_PROPAGATION_OPCODES` to restrict which instructions are candidates for folding [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py:50-92]().

**Sources:** [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py:36-185]()

---

# Page: Z3 Utilities API

# Z3 Utilities API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/d810/expr/ast.py](src/d810/expr/ast.py)
- [src/d810/expr/p_ast.py](src/d810/expr/p_ast.py)
- [src/d810/expr/z3_utils.py](src/d810/expr/z3_utils.py)
- [src/d810/mba/__init__.py](src/d810/mba/__init__.py)
- [src/d810/mba/backends/README.md](src/d810/mba/backends/README.md)
- [src/d810/mba/backends/__init__.py](src/d810/mba/backends/__init__.py)
- [src/d810/mba/backends/egglog_backend.py](src/d810/mba/backends/egglog_backend.py)
- [src/d810/mba/backends/egraph.py](src/d810/mba/backends/egraph.py)
- [src/d810/mba/constraints.py](src/d810/mba/constraints.py)
- [src/d810/mba/dsl.py](src/d810/mba/dsl.py)
- [src/d810/mba/rule_analysis.py](src/d810/mba/rule_analysis.py)
- [src/d810/optimizers/microcode/flow/__init__.py](src/d810/optimizers/microcode/flow/__init__.py)
- [src/d810/optimizers/microcode/flow/jumps/opaque.py](src/d810/optimizers/microcode/flow/jumps/opaque.py)
- [src/d810/optimizers/microcode/instructions/pattern_matching/handler.py](src/d810/optimizers/microcode/instructions/pattern_matching/handler.py)
- [src/d810/optimizers/microcode/instructions/z3/cst.py](src/d810/optimizers/microcode/instructions/z3/cst.py)
- [src/d810/optimizers/microcode/instructions/z3/predicates.py](src/d810/optimizers/microcode/instructions/z3/predicates.py)
- [src/d810/speedups/expr/c_ast.pyx](src/d810/speedups/expr/c_ast.pyx)

</details>



## Purpose and Scope

This page documents the Z3 integration utilities in D810-ng, which provide symbolic analysis capabilities by bridging the plugin's AST representation with the Microsoft Z3 SMT solver. These utilities enable optimization rules to perform symbolic equality checking, constraint solving, and automated theorem proving on microcode expressions.

D810-ng implements two distinct Z3 modules:
1.  **`d810.expr.z3_utils` (IDA-Specific):** This module (the focus of this page) handles Z3 verification of actual IDA microcode during deobfuscation by wrapping `mop_t` and `minsn_t` via the `AstNode` system [src/d810/expr/z3_utils.py:23-49]().
2.  **`d810.mba.backends.z3` (Pure Symbolic):** A platform-independent module used for verifying DSL-based optimization rules in unit tests and CI [src/d810/expr/z3_utils.py:12-22]().

**Sources:** [src/d810/expr/z3_utils.py:1-73]()

---

## Overview

The Z3 utilities module serves as an adapter layer between D810's custom AST representation and Z3's symbolic reasoning engine. It converts AST nodes into Z3 BitVec expressions, allowing optimization rules to:

- Prove two microcode expressions are symbolically equivalent [src/d810/expr/z3_utils.py:238-288]().
- Prove two expressions are provably different (mutually exclusive) [src/d810/expr/z3_utils.py:292-341]().
- Check if an expression is always zero or always non-zero [src/d810/expr/z3_utils.py:441-487]().
- Generate test cases for external validation [src/d810/expr/z3_utils.py:366-391]().

The module gracefully handles cases where Z3 is not installed, allowing D810 to function with reduced capabilities [src/d810/expr/z3_utils.py:101-117]().

**Sources:** [src/d810/expr/z3_utils.py:19-50]()

---

## Architecture Diagram

### Natural Language to Code Entity Space: Z3 Integration Flow

This diagram bridges the conceptual "Symbolic Verification" process to the specific code entities in `z3_utils.py`.

```mermaid
flowchart TB
    subgraph "Input Space (IDA Microcode)"
        MOP["ida_hexrays.mop_t"]
        MINS["ida_hexrays.minsn_t"]
        AST["AstNode / AstLeaf<br/>(d810.expr.ast)"]
    end
    
    subgraph "Transformation Space (z3_utils.py)"
        VARS["create_z3_vars()<br/>[src/d810/expr/z3_utils.py:149-169]"]
        CONV["ast_to_z3_expression()<br/>[src/d810/expr/z3_utils.py:173-404]"]
        LIST_CONV["mop_list_to_z3_expression_list()<br/>[src/d810/expr/z3_utils.py:407-425]"]
    end
    
    subgraph "Solver Space (Z3 Engine)"
        SOLVER["get_solver()<br/>[src/d810/expr/z3_utils.py:133-146]"]
        CHECK_EQ["z3_check_mop_equality()<br/>[src/d810/expr/z3_utils.py:238-288]"]
        CHECK_NEQ["z3_check_mop_inequality()<br/>[src/d810/expr/z3_utils.py:292-341]"]
        CHECK_ZERO["z3_check_always_zero()<br/>[src/d810/expr/z3_utils.py:441-463]"]
    end

    MOP -->|"mop_to_ast"| AST
    MINS -->|"minsn_to_ast"| AST
    
    AST --> VARS
    VARS -->|"Assigns z3.BitVec to leaf.z3_var"| AST
    AST --> CONV
    
    CONV -->|"Produces z3.BitVecRef"| CHECK_EQ
    CONV -->|"Produces z3.BitVecRef"| CHECK_NEQ
    
    LIST_CONV -->|"Batch Conversion"| CONV
    SOLVER -->|"Provides z3.Solver instance"| CHECK_EQ
```

**Sources:** [src/d810/expr/z3_utils.py:133-487](), [src/d810/expr/ast.py:162-166]()

---

## Core Functions

### Solver Management

#### `get_solver()`
Returns a singleton `z3.Solver` instance, cached via `@functools.lru_cache(maxsize=1)`. To prevent pathological slowdowns during deobfuscation, the solver is configured with a 50ms timeout per query [src/d810/expr/z3_utils.py:133-146]().

### Variable Creation and Mapping

#### `create_z3_vars(leaf_list: list[AstLeaf])`
Creates Z3 BitVec variables for all non-constant leaves. Each unique `mop_t` operand is assigned a symbolic variable named `x_0`, `x_1`, etc. [src/d810/expr/z3_utils.py:149-169]().

**Size Handling:**
The implementation currently defaults to 32-bit BitVecs regardless of actual operand size to avoid issues with extension opcodes (e.g., `m_xdu`) [src/d810/expr/z3_utils.py:161-166]().

### AST to Z3 Expression Conversion

#### `ast_to_z3_expression(ast, use_bitvecval=False)`
Recursively translates an `AstNode` or `AstLeaf` tree into a Z3 BitVec expression. It supports over 40 microcode opcodes [src/d810/expr/z3_utils.py:173-404]().

| Opcode Category | Examples | Z3 Implementation Details |
| :--- | :--- | :--- |
| **Arithmetic** | `m_add`, `m_sub`, `m_mul` | Standard Z3 operator overloading [src/d810/expr/z3_utils.py:284-289]() |
| **Bitwise** | `m_or`, `m_and`, `m_xor` | Standard Z3 bitwise operators [src/d810/expr/z3_utils.py:301-306]() |
| **Comparison** | `m_setz`, `m_setnz`, `m_setl` | `z3.If(condition, 1, 0)` [src/d810/expr/z3_utils.py:313-336]() |
| **Logic** | `m_lnot` | `z3.If(left == 0, 1, 0)` [src/d810/expr/z3_utils.py:273-281]() |
| **Parity** | `m_setp` | XOR-reduction of low 8 bits [src/d810/expr/z3_utils.py:337-348]() |
| **Extract** | `m_low`, `m_high` | `z3.Extract` with `z3.ZeroExt` [src/d810/expr/z3_utils.py:358-382]() |

**Sources:** [src/d810/expr/z3_utils.py:173-404]()

---

## Symbolic Equality and Predicates

### `z3_check_mop_equality(mop1, mop2, solver=None)`
Determines if two microcode operands are symbolically equivalent. It attempts to prove `Not(expr1 == expr2)` is **UNSAT**. It uses `solver.push()` and `solver.pop()` to ensure check isolation [src/d810/expr/z3_utils.py:238-288]().

### `z3_check_mop_inequality(mop1, mop2, solver=None)`
Determines if two operands are provably different by checking if `expr1 == expr2` is **UNSAT** [src/d810/expr/z3_utils.py:292-341]().

### `z3_check_always_zero(mop, blk, ins)`
Checks if an operand always evaluates to 0. This is particularly useful for resolving opaque predicates in control flow [src/d810/expr/z3_utils.py:441-463]().

### `z3_check_always_nonzero(mop, blk, ins)`
Checks if an operand is never 0 [src/d810/expr/z3_utils.py:466-487]().

**Sources:** [src/d810/expr/z3_utils.py:238-487]()

---

## Code Entity Mapping: Z3 Rules

The following diagram maps how specific optimization rules utilize the Z3 Utilities API to perform deobfuscation.

```mermaid
flowchart LR
    subgraph "Z3-Powered Rules"
        CST_OPT["Z3ConstantOptimization<br/>[src/d810/optimizers/microcode/instructions/z3/cst.py]"]
        SETZ_OPT["Z3setzRuleGeneric<br/>[src/d810/optimizers/microcode/instructions/z3/predicates.py]"]
        SETNZ_OPT["Z3setnzRuleGeneric<br/>[src/d810/optimizers/microcode/instructions/z3/predicates.py]"]
        OPAQUE_JMP["Opaque Jump Optimization<br/>[src/d810/optimizers/microcode/flow/jumps/opaque.py]"]
    end

    subgraph "Z3 Utilities API"
        EQ_CHECK["z3_check_mop_equality()"]
        NEQ_CHECK["z3_check_mop_inequality()"]
        ZERO_CHECK["z3_check_always_zero()"]
    end

    CST_OPT -->|"Verify result constant"| EQ_CHECK
    SETZ_OPT -->|"Check equality"| EQ_CHECK
    SETZ_OPT -->|"Check inequality"| NEQ_CHECK
    SETZ_OPT -->|"Check opaque predicate"| ZERO_CHECK
    SETNZ_OPT -->|"Check opaque predicate"| ZERO_CHECK
    OPAQUE_JMP -->|"Verify jump target"| EQ_CHECK
```

**Sources:** [src/d810/optimizers/microcode/instructions/z3/cst.py:79-81](), [src/d810/optimizers/microcode/instructions/z3/predicates.py:33-52](), [src/d810/optimizers/microcode/flow/jumps/opaque.py:5-6]()

---

## Integration Examples

### Constant Replacement via Z3
The `Z3ConstantOptimization` rule uses Z3 to prove that a complex microcode expression is actually a fixed constant [src/d810/optimizers/microcode/instructions/z3/cst.py:16-90]().

```python
# From src/d810/optimizers/microcode/instructions/z3/cst.py:77-80
c_res_mop = ida_hexrays.mop_t()
c_res_mop.make_number(val_0, tmp.mop.size or 1)
if z3_check_mop_equality(tmp.mop, c_res_mop):
    # If Z3 proves equality, replace complex expression with constant
    tmp.add_constant_leaf("c_res", val_0, tmp.mop.size)
```

### Opaque Predicate Resolution
The `Z3setzRuleGeneric` rule resolves opaque predicates like `setz((x * (x-1)) & 1, 0)` by checking if the expression is always zero or non-zero [src/d810/optimizers/microcode/instructions/z3/predicates.py:40-52]().

```python
# From src/d810/optimizers/microcode/instructions/z3/predicates.py:45-52
if z3_check_always_zero(x0_mop, self._current_blk, self._current_ins):
    # expr is always 0, so setz(0, 0) = 1
    candidate.add_constant_leaf("val_res", 1, res_size)
    return True
```

**Sources:** [src/d810/optimizers/microcode/instructions/z3/cst.py:77-83](), [src/d810/optimizers/microcode/instructions/z3/predicates.py:13-54]()

---

## Limitations and Technical Debt

1.  **Hardcoded Width:** The 32-bit BitVec assumption is an "ugly fix" for `m_xdu` (extend unsigned) instructions [src/d810/expr/z3_utils.py:161-166]().
2.  **Procedural Design:** The module currently uses procedural functions instead of a Visitor pattern (unlike `d810.mba.backends.z3`). Refactoring to an `AstNodeZ3Visitor` is identified as low-priority technical debt [src/d810/expr/z3_utils.py:52-72]().
3.  **Forwarding Extensions:** Extension opcodes like `m_xdu` and `m_xds` are currently forwarded without modification, which may lead to inaccuracies in cross-size comparisons [src/d810/expr/z3_utils.py:354-356]().

**Sources:** [src/d810/expr/z3_utils.py:52-169]()

---

# Page: CFG Manipulation API

# CFG Manipulation API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/d810/hexrays/cfg_utils.py](src/d810/hexrays/cfg_utils.py)
- [src/d810/hexrays/deferred_modifier.py](src/d810/hexrays/deferred_modifier.py)
- [src/d810/hexrays/tracker.py](src/d810/hexrays/tracker.py)
- [src/d810/optimizers/microcode/flow/analysis_stats.py](src/d810/optimizers/microcode/flow/analysis_stats.py)
- [src/d810/optimizers/microcode/flow/context.py](src/d810/optimizers/microcode/flow/context.py)
- [src/d810/optimizers/microcode/flow/flattening/dispatcher_detection.py](src/d810/optimizers/microcode/flow/flattening/dispatcher_detection.py)
- [src/d810/optimizers/microcode/flow/flattening/fix_pred_cond_jump_block.py](src/d810/optimizers/microcode/flow/flattening/fix_pred_cond_jump_block.py)
- [src/d810/optimizers/microcode/flow/flattening/generic.py](src/d810/optimizers/microcode/flow/flattening/generic.py)
- [tests/system/e2e/test_capture_pseudocode.py](tests/system/e2e/test_capture_pseudocode.py)
- [tests/system/runtime/optimizers/microcode/flow/flattening/test_dispatcher_detection.py](tests/system/runtime/optimizers/microcode/flow/flattening/test_dispatcher_detection.py)
- [tests/system/runtime/optimizers_unit/test_cfg_utils_regressions.py](tests/system/runtime/optimizers_unit/test_cfg_utils_regressions.py)
- [tools/analyze_verify_failures.py](tools/analyze_verify_failures.py)

</details>



## Purpose and Scope

This page documents the CFG (Control Flow Graph) manipulation API provided by the `cfg_utils` module. This API enables programmatic modification of Hex-Rays microcode control flow graphs, including successor redirection, block creation/duplication, and CFG verification. These utilities are essential for implementing block-level optimizations such as control flow unflattening and constant propagation.

The API is designed to handle the complex bookkeeping required by the Hex-Rays decompiler, such as updating `succset`, `predset`, and marking blocks as dirty to trigger re-analysis.

**Sources:** [src/d810/hexrays/cfg_utils.py:1-744]()

---

## API Overview

The CFG manipulation API is organized into several functional categories:

```mermaid
graph TB
    subgraph "CFG Manipulation API (cfg_utils.py)"
        SUCCESSOR["Successor Modification<br/>change_1way_block_successor<br/>change_2way_block_conditional_successor<br/>make_2way_block_goto"]
        
        CREATION["Block Creation/Duplication<br/>insert_nop_blk<br/>create_block<br/>duplicate_block"]
        
        DEFERRED["Deferred Modification Pattern<br/>DeferredGraphModifier<br/>ABCBlockSplitter"]
        
        VERIFY["Verification & Diagnostics<br/>safe_verify<br/>log_block_info<br/>capture_failure_artifact"]
        
        STACK["Stack Variable Utilities<br/>get_stack_var_name<br/>extract_base_and_offset"]
    end
    
    subgraph "Consumers (Code Entity Space)"
        UNFLATTEN["GenericUnflatteningRule<br/>(generic.py)"]
        FIXPRED["FixPredecessorOfConditionalJumpBlock<br/>(fix_pred_cond_jump_block.py)"]
        TRACKER["MopTracker / MopHistory<br/>(tracker.py)"]
    end
    
    SUCCESSOR --> UNFLATTEN
    SUCCESSOR --> FIXPRED
    CREATION --> UNFLATTEN
    DEFERRED --> FIXPRED
    DEFERRED --> UNFLATTEN
    VERIFY --> UNFLATTEN
    STACK --> TRACKER
```

**Sources:** [src/d810/hexrays/cfg_utils.py:1-744](), [src/d810/hexrays/deferred_modifier.py:1-200](), [src/d810/optimizers/microcode/flow/flattening/generic.py:1-200]()

---

## Successor Modification Functions

These functions modify the successor relationships between blocks while maintaining CFG consistency. All successor modification functions handle bookkeeping automatically, including updating `succset`, `predset`, and marking affected blocks dirty.

### change_1way_block_successor

Changes the successor of a block with exactly one successor (1-way block).

**Implementation details:**
- If `blk.tail` is `None`, inserts a new `m_goto` instruction [src/d810/hexrays/cfg_utils.py:270-274]().
- If `blk.tail.opcode == m_goto`, modifies the existing goto target [src/d810/hexrays/cfg_utils.py:275-277]().
- If `blk.tail.opcode == m_ijmp`, replaces indirect jump with goto [src/d810/hexrays/cfg_utils.py:278-282]().
- Updates `blk.type = BLT_1WAY` and sets `MBL_GOTO` flag [src/d810/hexrays/cfg_utils.py:298-299]().
- Performs bookkeeping: updates `succset` and `predset` for all affected blocks [src/d810/hexrays/cfg_utils.py:301-314]().
- Calls `mba.verify(True)` to ensure CFG consistency [src/d810/hexrays/cfg_utils.py:317-318]().

**Sources:** [src/d810/hexrays/cfg_utils.py:262-325]()

### change_2way_block_conditional_successor

Changes the conditional branch target (destination operand) of a 2-way block while preserving the default (fall-through) successor.

**Implementation details:**
- Modifies `blk.tail.d.b` to reference the new block serial [src/d810/hexrays/cfg_utils.py:380-381]().
- Updates `succset` and `predset` for the previous and new conditional successors [src/d810/hexrays/cfg_utils.py:383-395]().
- Verifies CFG consistency [src/d810/hexrays/cfg_utils.py:399-401]().

**Sources:** [src/d810/hexrays/cfg_utils.py:368-409]()

### make_2way_block_goto

Converts a 2-way (conditional) block into a 1-way goto block, effectively forcing one path and removing the other.

**Implementation details:**
- Inserts a goto instruction, replacing the previous conditional jump [src/d810/hexrays/cfg_utils.py:442-443]().
- Removes both previous successors from `succset` and updates their `predset` [src/d810/hexrays/cfg_utils.py:449-457]().

**Sources:** [src/d810/hexrays/cfg_utils.py:433-472]()

---

## Block Creation and Duplication Functions

### insert_nop_blk

Creates an empty NOP block immediately after the specified block. This is a fundamental utility for splitting edges or inserting state-reset blocks.

**Implementation details:**
- Uses `mba.copy_block(blk, blk.serial + 1)` to create a new block structure [src/d810/hexrays/cfg_utils.py:538]().
- Nops all instructions in the copied block to ensure it is clean [src/d810/hexrays/cfg_utils.py:539-547]().
- Sets block type to `BLT_1WAY` [src/d810/hexrays/cfg_utils.py:549]().
- Connects the new block to the successor of the original block [src/d810/hexrays/cfg_utils.py:562-568]().

**Sources:** [src/d810/hexrays/cfg_utils.py:536-577]()

### duplicate_block

Creates a complete duplicate of an existing block, preserving its instructions. This is used in unflattening to resolve multiple paths through a single block.

**Implementation details:**
- Uses `mba.copy_block(block_to_duplicate, mba.qty - 1)` to duplicate at the end of the MBA [src/d810/hexrays/cfg_utils.py:595]().
- For conditional blocks, it creates a default successor using `insert_nop_blk` to maintain the 2-way structure [src/d810/hexrays/cfg_utils.py:602-619]().

**Sources:** [src/d810/hexrays/cfg_utils.py:593-634]()

---

## Deferred Modification Pattern

To prevent issues with modifying the CFG while iterating over it (which can lead to stale pointers and crashes), D810-ng uses a **Deferred Modification Pattern**.

### DeferredGraphModifier

This class provides a queue-based system for deferring CFG modifications until analysis is complete.

```mermaid
sequenceDiagram
    participant O as Optimizer
    participant D as DeferredGraphModifier
    participant MBA as Hex-Rays MBA
    
    O->>O: Analysis Phase (Iterate Blocks)
    O->>D: queue_goto_change(blk_serial, target)
    O->>D: queue_insn_remove(insn_ea)
    Note over O,D: No changes applied yet
    
    O->>D: apply()
    D->>MBA: change_1way_block_successor()
    D->>MBA: remove_insn()
    D->>MBA: verify(True)
```

**Key methods:**
- `queue_goto_change(block_serial, new_target)` [src/d810/hexrays/deferred_modifier.py:97-101]()
- `queue_insn_remove(insn_ea)` [src/d810/hexrays/deferred_modifier.py:18-19]()
- `apply()`: Executes all queued changes in a safe order and calls `mba.verify()` [src/d810/hexrays/deferred_modifier.py:105-106]()

**Sources:** [src/d810/hexrays/deferred_modifier.py:1-200](), [src/d810/optimizers/microcode/flow/flattening/generic.py:9-23]()

---

## Verification and Diagnostics

### safe_verify

Runs `mba.verify(True)` and produces helpful diagnostics on failure, including a JSON artifact capture for later triage.

**Implementation details:**
- If verification fails, it calls `capture_failure_artifact` [src/d810/hexrays/cfg_utils.py:145-152]().
- It logs the state of the last few blocks to help locate the corruption [src/d810/hexrays/cfg_utils.py:157-170]().

**Sources:** [src/d810/hexrays/cfg_utils.py:133-172]()

### capture_failure_artifact

Captures a detailed snapshot of the MBA state when a verification error occurs. This snapshot is saved to `~/.idapro/logs/d810_logs/verify_failures` and can be analyzed using `tools/analyze_verify_failures.py`.

**Sources:** [src/d810/hexrays/cfg_utils.py:214-259](), [tools/analyze_verify_failures.py:1-71]()

---

## Stack Variable Utilities

These utilities provide stable naming for stack variables and registers, which is essential for dataflow analysis and the `MopTracker`.

### get_stack_var_name

Returns a stable, human-readable name for a stack variable or register operand.

**Implementation details:**
- Uses an identity-based LRU cache `_cached_stack_var_name` to speed up repeated lookups [src/d810/hexrays/cfg_utils.py:71-89]().
- For stack variables (`mop_S`), it computes a name based on the frame offset: `%var_[OFFSET].[SIZE]{VALNUM}` [src/d810/hexrays/cfg_utils.py:81-84]().

**Sources:** [src/d810/hexrays/cfg_utils.py:92-115]()

### extract_base_and_offset

Extracts the base operand and constant offset from an address expression like `(base + offset)`.

**Implementation details:**
- Detects `m_add` instructions where one operand is a register/stack variable and the other is a constant [src/d810/hexrays/cfg_utils.py:121-130]().

**Sources:** [src/d810/hexrays/cfg_utils.py:117-130]()

---

## Performance and Safety Considerations

1.  **Never store live pointers across CFG modifications**: Modifying the CFG can cause Hex-Rays to reallocate blocks or instructions. Always store block **serials** or instruction **EAs** and re-fetch them after a modification [src/d810/hexrays/deferred_modifier.py:147-158]().
2.  **Maturity Constraints**: Some modifications (like removing `m_call` blocks) are only safe at specific maturity levels (e.g., `MMAT_CALLS` or later) [src/d810/hexrays/cfg_utils.py:692-695]().
3.  **Validation**: Use `safe_make_number` to create constant operands, as it ensures the size is valid (1, 2, 4, 8, or 16) to prevent decompiler crashes [src/d810/hexrays/cfg_utils.py:24-36]().

**Sources:** [src/d810/hexrays/cfg_utils.py:1-744](), [src/d810/hexrays/deferred_modifier.py:1-200]()

---

# Page: Examples and Patterns

# Examples and Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/README.md](samples/README.md)
- [samples/bins/fake_jumps.dll](samples/bins/fake_jumps.dll)
- [samples/bins/fake_jumps.pdb](samples/bins/fake_jumps.pdb)
- [samples/bins/libobfuscated.dll](samples/bins/libobfuscated.dll)
- [samples/bins/libobfuscated.pdb](samples/bins/libobfuscated.pdb)
- [samples/scripts/build_windows.bat](samples/scripts/build_windows.bat)
- [samples/scripts/build_windows.ps1](samples/scripts/build_windows.ps1)
- [src/d810/_vendor/ida_reloader/ida_reloader.py](src/d810/_vendor/ida_reloader/ida_reloader.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/system/cases/known_issues.py](tests/system/cases/known_issues.py)
- [tests/system/cases/libobfuscated_comprehensive.py](tests/system/cases/libobfuscated_comprehensive.py)

</details>



This page provides a collection of practical examples demonstrating common obfuscation patterns encountered in reverse engineering and the corresponding D810-ng deobfuscation approaches. Each example includes the obfuscated pattern, the expected simplified result, and references to the specific optimization rules that handle the transformation.

For information about creating custom optimization rules, see [Creating Instruction Rules](#6.2) and [Creating Block Rules](#6.3). For details on the underlying analysis techniques, see [Advanced Analysis Techniques](#5).

## Overview

D810-ng's effectiveness is demonstrated through concrete test cases derived from both real-world obfuscation and the project's internal sample generation system. The codebase includes comprehensive system tests that validate these patterns against golden outputs.

**Sources:** [tests/system/cases/libobfuscated_comprehensive.py:1-15]()

---

## Sample Generation System

D810-ng includes infrastructure for building test binaries containing various obfuscation patterns. This system ensures that deobfuscation rules are tested against authentic, compiled code.

```mermaid
graph TB
    subgraph "Sample Source Code"
        C_SRC["C Source Files<br/>samples/src/c/*.c"]
        HEADERS["Header Files<br/>samples/include/*.h"]
    end
    
    subgraph "Build System"
        MAKEFILE["Makefile<br/>samples/Makefile"]
        PS_BUILD["build_windows.ps1"]
        BAT_BUILD["build_windows.bat"]
    end
    
    subgraph "Output Binaries"
        WINDOWS["libobfuscated.dll<br/>fake_jumps.dll"]
        LINUX["Linux SO<br/>(Docker-based)"]
    end
    
    subgraph "IDA Analysis Space"
        IDA_ENTITY["ida_hexrays.decompile_func"]
        D810_ENTITY["D810Manager.optimize_func"]
        TEST_CASE["DeobfuscationCase"]
    end
    
    C_SRC --> MAKEFILE
    HEADERS --> MAKEFILE
    PS_BUILD --> MAKEFILE
    BAT_BUILD --> MAKEFILE
    
    MAKEFILE --> WINDOWS
    MAKEFILE --> LINUX
    
    WINDOWS --> IDA_ENTITY
    LINUX --> IDA_ENTITY
    
    IDA_ENTITY --> D810_ENTITY
    D810_ENTITY --> TEST_CASE
```

**Key Build System Features:**
- **Authoritative Windows Workflow**: Uses `build_windows.ps1` or `build_windows.bat` to initialize the Visual Studio environment and invoke `make`. [samples/scripts/build_windows.ps1:46-61](), [samples/scripts/build_windows.bat:10-19]()
- **Docker-based Cross-Compilation**: Setting `TARGET_OS=linux` on non-Linux hosts uses Docker to produce authentic ELF binaries for `x86_64` and `arm64`. [samples/README.md:33-42]()
- **Unoptimized & Specialized Flags**: The build system targets specific patterns like `fake_jumps.dll` to test control flow recovery. [samples/bins/fake_jumps.dll:1-3]()

**Sources:** [samples/README.md:44-55](), [samples/scripts/build_windows.ps1:97-130](), [samples/scripts/build_windows.bat:45-80]()

---

## Pattern Categories

D810-ng handles obfuscation patterns across multiple levels of abstraction. Detailed examples for each are found in the child pages.

| Category | Description | Detail Link |
|----------|-------------|-------------|
| **Constant Simplification** | Arithmetic expressions and MBA reduction | [Constant Simplification Examples](#9.1) |
| **Boolean Logic** | XOR pattern recognition and identity elimination | [XOR and Boolean Simplification](#9.2) |
| **Control Flow Recovery** | Flattened flow unflattening and O-LLVM patterns | [Control Flow Recovery](#9.3) |

---

## Constant Simplification Examples

Constant obfuscation hides literal values by replacing them with complex arithmetic expressions. D810-ng uses the `ArithmeticChain` and `ChainOptimizer` to reduce these.

### Pattern: Chained Addition
**Obfuscated Form:**
```c
// Example from test_chained_add
return (unsigned int)(a1[1] + 0x12 + a1[1] + 0x21);
```
**Simplified Form:**
```c
return (unsigned int)(2 * a1[1] + 0x33);
```

**Required Rules:** `ArithmeticChain`. [tests/system/cases/libobfuscated_comprehensive.py:111-111]()

For more examples, see [Constant Simplification Examples](#9.1).

---

## XOR and Boolean Simplification

Boolean obfuscation uses identities to hide simple logic. D810-ng identifies these through pattern matching and Z3 symbolic analysis.

### Pattern: Opaque Predicates
**Obfuscated Form:**
Complex comparisons that always resolve to a constant value, often used to guard junk code or state transitions.

**Simplified Form:**
Direct constant assignments (e.g., `a1[1] = 1; a1[2] = 0;`). [tests/system/cases/libobfuscated_comprehensive.py:133-134]()

For more examples, see [XOR and Boolean Simplification](#9.2).

---

## Control Flow Recovery

Control flow obfuscation flattens program structure into a dispatcher-based state machine. D810-ng detects these dispatchers and reconstructs the natural CFG.

### Pattern: Dispatcher-Based Flattening (O-LLVM)
Flattened code often uses a state variable (e.g., `i` or `v2`) and a loop to control execution flow between blocks that were originally sequential.

```mermaid
graph TB
    subgraph "Code Entity Space: Dispatcher Pattern"
        FLAT_FUNC["unwrap_loops()"]
        STATE_VAR["state_variable: i"]
        DISPATCHER["Dispatcher Loop"]
        CASE_BLOCKS["LABEL_x2B0, LABEL_x379"]
    end

    subgraph "Natural Language Space: Recovery"
        DETECT["Detect State Variable"]
        EMULATE["Emulate Transitions"]
        REWIRE["Rewire CFG Successors"]
    end

    FLAT_FUNC --> DISPATCHER
    STATE_VAR --> DETECT
    DISPATCHER --> CASE_BLOCKS
    CASE_BLOCKS --> EMULATE
    EMULATE --> REWIRE
```

**Key Implementation Details:**
- **State Tracking**: Uses `MopHistory` to track the state variable across blocks.
- **Emulation**: Uses `MicroCodeInterpreter` to resolve the next state.
- **Rewiring**: Uses `cfg_utils` to bypass the dispatcher and link blocks directly.

For more examples, see [Control Flow Recovery](#9.3).

**Sources:** [tests/system/cases/libobfuscated_comprehensive.py:67-87](), [samples/bins/fake_jumps.dll:10-12]()

---

## Summary of Optimization Pass Stages

D810-ng applies these patterns at specific maturity levels within the Hex-Rays pipeline:

1.  **Instruction-Level (Early)**: Constant folding and simple pattern matching (e.g., `x ^ 0`).
2.  **Instruction-Level (Late)**: MBA simplification and Z3-verified identities.
3.  **Block-Level (Global)**: Control flow unflattening and constant propagation across the entire function.

**Sources:** [tests/system/cases/libobfuscated_comprehensive.py:94-122](), [samples/README.md:64-84]()

---

# Page: Constant Simplification Examples

# Constant Simplification Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/src/c/constant_folding.c](samples/src/c/constant_folding.c)
- [samples/src/c/manually_obfuscated.c](samples/src/c/manually_obfuscated.c)
- [samples/src/c/ollvm_obfuscated.c](samples/src/c/ollvm_obfuscated.c)
- [samples/src/c/tigress_obfuscated.c](samples/src/c/tigress_obfuscated.c)
- [samples/src/c/unwrap_loops.c](samples/src/c/unwrap_loops.c)
- [samples/src/c/while_switch_flattened.c](samples/src/c/while_switch_flattened.c)
- [src/d810/_vendor/ida_reloader/ida_reloader.py](src/d810/_vendor/ida_reloader/ida_reloader.py)
- [src/d810/mba/rules/add.py](src/d810/mba/rules/add.py)
- [src/d810/mba/rules/and_.py](src/d810/mba/rules/and_.py)
- [src/d810/mba/rules/bnot.py](src/d810/mba/rules/bnot.py)
- [src/d810/mba/rules/cst.py](src/d810/mba/rules/cst.py)
- [src/d810/mba/rules/hodur.py](src/d810/mba/rules/hodur.py)
- [src/d810/mba/rules/misc.py](src/d810/mba/rules/misc.py)
- [src/d810/mba/rules/mov.py](src/d810/mba/rules/mov.py)
- [src/d810/mba/rules/mul.py](src/d810/mba/rules/mul.py)
- [src/d810/mba/rules/neg.py](src/d810/mba/rules/neg.py)
- [src/d810/mba/rules/or_.py](src/d810/mba/rules/or_.py)
- [src/d810/mba/rules/sub.py](src/d810/mba/rules/sub.py)
- [src/d810/mba/rules/xor.py](src/d810/mba/rules/xor.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/system/cases/known_issues.py](tests/system/cases/known_issues.py)
- [tests/system/cases/libobfuscated_comprehensive.py](tests/system/cases/libobfuscated_comprehensive.py)

</details>



This page demonstrates concrete examples of constant simplification patterns handled by D810-ng, showing how obfuscated arithmetic expressions are reduced to their simplest forms. These transformations occur during the microcode optimization phase and are fundamental to cleaning up MBA (Mixed Boolean-Arithmetic) obfuscation and compiler-generated complexity.

## Overview of Constant Simplification

D810-ng employs multiple layers of constant simplification:

1.  **Peephole constant folding**: AST-based evaluation of compile-time constant expressions.
2.  **Pattern-based simplification**: Template matching for specific obfuscation idioms, often using the MBA DSL.
3.  **Helper call normalization**: Unwrapping and inlining of compiler helper functions.
4.  **Type canonicalization**: Converting typed immediates to plain numeric constants.

These transformations work together across multiple microcode maturity levels (typically `MMAT_PREOPTIMIZED` to `MMAT_GLBOPT1`) to progressively simplify expressions [[src/d810/mba/rules/xor.py:14-17](), [src/d810/mba/rules/and_.py:19-21]()].

```mermaid
graph TD
    subgraph "Constant Simplification Pipeline"
        INPUT["Obfuscated Microcode<br/>Complex Expressions"]
        
        HELPER["TransparentCallUnwrapRule<br/>Helper Call Unwrapping"]
        TYPED["TypedImmediateCanonicaliseRule<br/>Type Normalization"]
        
        PATTERN["Pattern-Based Rules<br/>(DSL-based VerifiableRule)"]
        
        FOLD["FoldPureConstantRule<br/>AST-Based Constant Folding"]
        
        OUTPUT["Simplified Microcode<br/>Minimal Constants"]
        
        INPUT --> HELPER
        HELPER --> TYPED
        TYPED --> PATTERN
        PATTERN --> FOLD
        FOLD --> OUTPUT
    end
    
    subgraph "Rule Categories"
        CST["CstSimplificationRule<br/>Algebraic Folding"]
        MBA["MbaRule<br/>Mixed Boolean-Arithmetic"]
        HD["HackersDelightRule<br/>Bitwise Identities"]
        
        PATTERN -.-> CST
        PATTERN -.-> MBA
        PATTERN -.-> HD
    end
```
**Sources:** [src/d810/mba/rules/cst.py:1-7](), [src/d810/mba/rules/xor.py:1-17](), [src/d810/mba/rules/and_.py:1-13]()

## Algebraic Constant Folding

The `CstSimplificationRule` series in `src/d810/mba/rules/cst.py` implements advanced algebraic simplifications that involve multiple constants and variables.

### Complementary Mask Simplification
One powerful rule simplifies the OR of two masked XOR expressions when the masks are bitwise complements.

**Pattern:** `((x ^ c_1_1) & c_2_1) | ((x ^ c_1_2) & c_2_2)`
**Constraint:** `c_2_1 == ~c_2_2`
**Replacement:** `x ^ c_res` where `c_res = ((c_1_1 ^ c_1_2) & c_2_1) ^ c_1_2`

**Example:**
If an obfuscator splits a variable `x` into two parts using a mask and its complement, applying different XOR constants to each, D810-ng collapses this back into a single XOR.

**Sources:** [src/d810/mba/rules/cst.py:43-72]()

### Linear Combination Folding
D810-ng can fold constants in linear expressions involving subtractions and multiplications.

**Pattern:** `(x - c_0) + c_1 * (x - c_2)`
**Replacement:** `(c_1 + 1) * x - (c_1 * c_2 + c_0)`

**Sources:** [src/d810/mba/rules/cst.py:74-96]()

## MBA (Mixed Boolean-Arithmetic) Reduction

MBA obfuscation is a technique where simple operations are replaced by complex identities mixing bitwise and arithmetic operators. D810-ng provides a library of `VerifiableRule` classes to reduce these.

### XOR MBA Patterns
Many MBA patterns target the XOR operation.

| Rule Class | Pattern | Simplified |
| :--- | :--- | :--- |
| `Xor_HackersDelightRule_1` | `(x | y) - (x & y)` | `x ^ y` |
| `Xor_HackersDelightRule_2` | `2 * (x | y) - (x + y)` | `x ^ y` |
| `Xor_HackersDelightRule_3` | `(x + y) - 2 * (x & y)` | `x ^ y` |
| `Xor_MbaRule_1` | `x - (2 * (y & ~(x ^ y)) - y)` | `x ^ y` |

**Sources:** [src/d810/mba/rules/xor.py:34-147]()

### Complex Multi-Variable Identities
D810-ng also handles "Weird" rules—complex identities often discovered in real-world obfuscators like OLLVM or Tigress.

**Example (`WeirdRule5`):**
**Pattern:** `((~x | (~y & z)) + (x + (y & z))) - z`
**Simplified:** `x | (y | ~z)`

This rule demonstrates the capability of the engine to verify and apply 3-variable Boolean algebra identities that are non-obvious to human analysts [[src/d810/mba/rules/misc.py:99-117]()].

**Sources:** [src/d810/mba/rules/misc.py:39-132]()

## Implementation: The DSL and Z3 Verification

D810-ng uses a declarative DSL to define these rules. Each rule is a subclass of `VerifiableRule`, which automatically generates a Z3 proof to ensure the transformation is mathematically sound for all possible input values.

```mermaid
graph TD
    subgraph "DSL to Code Mapping"
        DSL_VAR["Var('x_0')"] --> CODE_VAR["Symbolic variable in Z3"]
        DSL_CONST["Const('c_1')"] --> CODE_CONST["Matched microcode constant"]
        DSL_PAT["PATTERN = x + y"] --> CODE_MATCH["PatternMatchingRule engine"]
        DSL_CONSTR["CONSTRAINTS = [c_1 == ~c_2]"] --> CODE_VALIDATE["Runtime value validation"]
    end

    subgraph "Verification Flow"
        RULE["VerifiableRule Class"]
        Z3_GEN["Z3 Expression Generator"]
        SOLVER["Z3 Solver (prove)"]
        
        RULE --> Z3_GEN
        Z3_GEN --> SOLVER
        SOLVER -->|"unsat (no counter-example)"| SUCCESS["Rule is Safe"]
        SOLVER -->|"sat (counter-example found)"| FAIL["Rule is Rejected"]
    end
```
**Sources:** [src/d810/mba/rules/_base.py](), [src/d810/mba/rules/cst.py:10-15]()

### Rule Definition Example
The following snippet from `src/d810/mba/rules/and_.py` shows how an OLLVM pattern is defined:

```python
class And_OllvmRule_1(VerifiableRule):
    """Simplify: (x | y) & ~(x ^ y) => x & y"""
    maturities = _ALL_MATURITIES
    PATTERN = (x | y) & ~(x ^ y)
    REPLACEMENT = x & y
```
**Sources:** [src/d810/mba/rules/and_.py:88-106]()

## Summary of Rule Categories

D810-ng organizes constant and arithmetic simplifications into specialized modules:

| Module | Purpose | Example Rule |
| :--- | :--- | :--- |
| `add.py` | Addition identities | `(x ^ y) + 2*(x & y) => x + y` |
| `sub.py` | Subtraction identities | `(x ^ y) - 2*(~x & y) => x - y` |
| `and_.py` | AND/NAND patterns | `(x + y) - (x | y) => x & y` |
| `or_.py` | OR/NOR patterns | `(x ^ y) + (y & ~x) => x | y` |
| `xor.py` | XOR/MBA patterns | `(x | y) - (x & y) => x ^ y` |
| `cst.py` | Constant folding | `(x ^ c1) & c2 => (x & c2) ^ (c1 & c2)` |
| `mov.py` | Identity reductions | `(x & y) + (x & ~y) => x` |
| `misc.py` | Complex/Weird rules | `x - (x | y) => (x | ~y) + 1` |

**Sources:** [src/d810/mba/rules/add.py:49-69](), [src/d810/mba/rules/sub.py:51-67](), [src/d810/mba/rules/and_.py:48-67](), [src/d810/mba/rules/cst.py:140-159](), [src/d810/mba/rules/mov.py:29-53](), [src/d810/mba/rules/misc.py:39-51]()

---

# Page: XOR and Boolean Simplification

# XOR and Boolean Simplification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/include/platform.h](samples/include/platform.h)
- [src/d810/_vendor/ida_reloader/ida_reloader.py](src/d810/_vendor/ida_reloader/ida_reloader.py)
- [src/d810/mba/rules/add.py](src/d810/mba/rules/add.py)
- [src/d810/mba/rules/and_.py](src/d810/mba/rules/and_.py)
- [src/d810/mba/rules/bnot.py](src/d810/mba/rules/bnot.py)
- [src/d810/mba/rules/hodur.py](src/d810/mba/rules/hodur.py)
- [src/d810/mba/rules/misc.py](src/d810/mba/rules/misc.py)
- [src/d810/mba/rules/mov.py](src/d810/mba/rules/mov.py)
- [src/d810/mba/rules/mul.py](src/d810/mba/rules/mul.py)
- [src/d810/mba/rules/neg.py](src/d810/mba/rules/neg.py)
- [src/d810/mba/rules/or_.py](src/d810/mba/rules/or_.py)
- [src/d810/mba/rules/sub.py](src/d810/mba/rules/sub.py)
- [src/d810/mba/rules/xor.py](src/d810/mba/rules/xor.py)
- [src/d810/ui/actions/export_to_c.py](src/d810/ui/actions/export_to_c.py)
- [src/d810/ui/actions/export_to_c_logic.py](src/d810/ui/actions/export_to_c_logic.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/system/cases/known_issues.py](tests/system/cases/known_issues.py)
- [tests/system/cases/libobfuscated_comprehensive.py](tests/system/cases/libobfuscated_comprehensive.py)
- [tests/unit/ui/test_export_to_c_compile_integration.py](tests/unit/ui/test_export_to_c_compile_integration.py)
- [tests/unit/ui/test_export_to_c_logic.py](tests/unit/ui/test_export_to_c_logic.py)
- [tests/unit/ui/test_export_to_c_runtime.py](tests/unit/ui/test_export_to_c_runtime.py)

</details>



This page documents XOR pattern recognition, boolean algebra simplification, and identity elimination techniques used in D810-ng. These optimizations target common obfuscation patterns that use bitwise operations (XOR, OR, AND) to obscure code logic.

For general pattern matching architecture, see [Pattern Matching System](#4.3). For broader simplification techniques including arithmetic operations, see [Constant Simplification Examples](#9.1).

---

## Overview

XOR (`^`) and boolean operations (`&`, `|`) are frequently used in obfuscation because they can create complex-looking expressions that simplify to trivial values. D810-ng's pattern matching system detects and eliminates these patterns by:

1.  Converting microcode instructions to AST representation.
2.  Matching against known simplification patterns (e.g., Hacker's Delight identities).
3.  Applying algebraic identities (e.g., `x ^ x = 0`, `x & 0 = 0`).
4.  Using Z3 SMT solver to verify complex Mixed Boolean-Arithmetic (MBA) rules.

**Key Operations Targeted:**
*   **XOR (`m_xor`)**: Identity elimination, self-cancellation, and extraction from masked subtraction [src/d810/mba/rules/xor.py:34-51]().
*   **OR (`m_or`)**: Identity and absorption laws [src/d810/mba/rules/mov.py:78-97]().
*   **AND (`m_and`)**: Identity and annihilation laws [src/d810/mba/rules/and_.py:48-67]().
*   **Combinations**: Patterns involving multiple operations, such as OLLVM de-obfuscation patterns [src/d810/mba/rules/and_.py:88-106]().

Sources: [src/d810/mba/rules/xor.py:1-8](), [src/d810/mba/rules/and_.py:1-13](), [src/d810/mba/rules/mov.py:1-9]()

---

## Pattern Matching Architecture for Boolean Operations

The system utilizes a declarative DSL to define `VerifiableRule` subclasses. These rules are automatically registered and verified using Z3.

```mermaid
graph TB
    subgraph "Rule Definition Space"
        DSL["mba.dsl.Var / mba.dsl.Const"]
        RULE_DEF["VerifiableRule subclass"]
        PAT["PATTERN = (x | y) - (x & y)"]
        REP["REPLACEMENT = x ^ y"]
    end
    
    subgraph "Verification Engine"
        Z3_V["Z3 SMT Solver"]
        PROVE["Prove: PATTERN == REPLACEMENT"]
    end
    
    subgraph "Code Entity Space"
        REGISTRY["mba.rules._base.RULE_REGISTRY"]
        OPT_MGR["InstructionOptimizerManager"]
        AST_PROC["AstProxy / AstNode"]
    end
    
    DSL --> RULE_DEF
    RULE_DEF --> PAT
    RULE_DEF --> REP
    RULE_DEF --> Z3_V
    Z3_V --> PROVE
    PROVE -->|Success| REGISTRY
    REGISTRY --> OPT_MGR
    OPT_MGR -->|Applies to| AST_PROC
```
**Diagram: Boolean Rule Lifecycle from DSL to Application**

Sources: [src/d810/mba/rules/xor.py:12-27](), [src/d810/mba/rules/and_.py:15-26](), [src/d810/mba/rules/add.py:1-17]()

---

## XOR Simplification Patterns

### Hacker's Delight Identities
D810-ng implements several classic identities from *Hacker's Delight* to reduce complex bitwise/arithmetic combinations back to simple XORs.

| Rule Class | Pattern | Replacement | Reference |
| :--- | :--- | :--- | :--- |
| `Xor_HackersDelightRule_1` | `(x \| y) - (x & y)` | `x ^ y` | HD 2-13 [src/d810/mba/rules/xor.py:34-51]() |
| `Xor_HackersDelightRule_2` | `2*(x \| y) - (x + y)` | `x ^ y` | HD 2-13 [src/d810/mba/rules/xor.py:53-69]() |
| `Xor_HackersDelightRule_3` | `(x + y) - 2*(x & y)` | `x ^ y` | HD 2-13 [src/d810/mba/rules/xor.py:72-89]() |
| `Xor_HackersDelightRule_5` | `x - (2*(x & y) - y)` | `x ^ y` | HD 2-13 Variant [src/d810/mba/rules/xor.py:108-125]() |

### MBA (Mixed Boolean-Arithmetic) XOR Patterns
These patterns are specifically designed to target obfuscators like Tigress or OLLVM that wrap XORs in multi-step arithmetic.

*   **Rule**: `Xor_MbaRule_1` [src/d810/mba/rules/xor.py:132-147]()
    *   **Pattern**: `x - (2 * (y & ~(x ^ y)) - y)`
    *   **Simplification**: `x ^ y`
*   **Rule**: `Xor_FactorRule_1` [src/d810/mba/rules/xor.py:186-209]()
    *   **Pattern**: `(x & bnot_y) | (bnot_x & y)`
    *   **Constraints**: `bnot_x == ~x`, `bnot_y == ~y`
    *   **Simplification**: `x ^ y`

Sources: [src/d810/mba/rules/xor.py:128-180](), [src/d810/mba/rules/xor.py:186-209]()

---

## Boolean Algebra Simplifications

### Identity and Absorption Laws
The `mov.py` module contains rules that simplify expressions to a single variable (identity).

| Pattern | Simplification | Law |
| :--- | :--- | :--- |
| `(x & y) + (x & ~y)` | `x` | Distributive [src/d810/mba/rules/mov.py:29-53]() |
| `(x & y) ^ (x & ~y)` | `x` | XOR Identity [src/d810/mba/rules/mov.py:55-76]() |
| `x & (x \| y)` | `x` | Absorption [src/d810/mba/rules/mov.py:78-97]() |

### AND-NOT Patterns
Simplifying combinations of AND and XOR/OR into the standard `x & ~y` form used by many decompilers.

*   **Rule**: `AndBnot_HackersDelightRule_2` [src/d810/mba/rules/and_.py:173-190]()
    *   **Pattern**: `x - (x & y)`
    *   **Simplification**: `x & ~y`
*   **Rule**: `AndBnot_FactorRule_2` [src/d810/mba/rules/and_.py:212-232]()
    *   **Pattern**: `x & (x ^ y)`
    *   **Simplification**: `x & ~y`

Sources: [src/d810/mba/rules/mov.py:29-97](), [src/d810/mba/rules/and_.py:152-252]()

---

## Implementation via VerifiableRule

Rules are defined using symbolic variables and constants. The `VerifiableRule` base class ensures that every pattern is mathematically sound before being applied to microcode.

```mermaid
graph LR
    subgraph "src/d810/mba/rules/misc.py"
        W5["WeirdRule5"]
        PAT5["PATTERN: ((~x | (~y & z)) + (x + (y & z))) - z"]
        CON5["CONSTRAINTS: bnot_x == ~x, bnot_y == ~y"]
        REP5["REPLACEMENT: x | (y | ~z)"]
    end

    subgraph "Verification Logic"
        V_CHECK["mba.rules._base.VerifiableRule.verify()"]
        Z3_S["Z3 Solver Context"]
    end

    W5 --> PAT5
    W5 --> CON5
    W5 --> REP5
    PAT5 --> V_CHECK
    REP5 --> V_CHECK
    V_CHECK --> Z3_S
```
**Diagram: Complex Identity Verification (WeirdRule5)**

Sources: [src/d810/mba/rules/misc.py:99-117](), [src/d810/mba/rules/_base.py]()

---

## Practical Examples and Test Cases

The system's effectiveness is validated against comprehensive test cases that include real-world obfuscation patterns.

### Example: OLLVM AND De-obfuscation
OLLVM often replaces `a & b` with `(a | b) & ~(a ^ b)`.
*   **File**: `src/d810/mba/rules/and_.py` [src/d810/mba/rules/and_.py:88-106]()
*   **Pattern**: `(x | y) & ~(x ^ y)`
*   **Result**: `x & y`

### Example: Complex Constant Simplification
Test cases in `libobfuscated_comprehensive.py` verify that bitwise AND/OR/XOR operations with large constants are reduced.
*   **Function**: `test_cst_simplification` [tests/system/cases/libobfuscated_comprehensive.py:113-122]()
*   **Observed Obfuscation**: Large hex constants like `0x222E69C2` and `0x50211120`.
*   **Deobfuscated Result**: Simplified bitwise results like `0xA29`.

Sources: [src/d810/mba/rules/and_.py:88-106](), [tests/system/cases/libobfuscated_comprehensive.py:113-122]()

---

## Summary of Rule Categories

| Category | File | Description |
| :--- | :--- | :--- |
| **XOR** | `xor.py` | HD identities and MBA XOR patterns. [src/d810/mba/rules/xor.py]() |
| **AND** | `and_.py` | AND-NOT extraction and OLLVM patterns. [src/d810/mba/rules/and_.py]() |
| **MOV** | `mov.py` | Identity and absorption laws. [src/d810/mba/rules/mov.py]() |
| **MISC** | `misc.py` | "Weird" multi-variable identities. [src/d810/mba/rules/misc.py]() |

Sources: [src/d810/mba/rules/xor.py:1-9](), [src/d810/mba/rules/and_.py:1-13](), [src/d810/mba/rules/mov.py:1-9](), [src/d810/mba/rules/misc.py:1-12]()

---

# Page: Control Flow Recovery

# Control Flow Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/bins/zygiskd-flattening](samples/bins/zygiskd-flattening)
- [samples/src/c/constant_folding.c](samples/src/c/constant_folding.c)
- [samples/src/c/manually_obfuscated.c](samples/src/c/manually_obfuscated.c)
- [samples/src/c/ollvm_obfuscated.c](samples/src/c/ollvm_obfuscated.c)
- [samples/src/c/tigress_obfuscated.c](samples/src/c/tigress_obfuscated.c)
- [samples/src/c/unwrap_loops.c](samples/src/c/unwrap_loops.c)
- [samples/src/c/while_switch_flattened.c](samples/src/c/while_switch_flattened.c)
- [src/d810/_vendor/ida_reloader/ida_reloader.py](src/d810/_vendor/ida_reloader/ida_reloader.py)
- [src/d810/optimizers/microcode/flow/flattening/safeguards.py](src/d810/optimizers/microcode/flow/flattening/safeguards.py)
- [src/d810/optimizers/microcode/flow/flattening/unflattener.py](src/d810/optimizers/microcode/flow/flattening/unflattener.py)
- [src/d810/optimizers/microcode/flow/flattening/unflattener_badwhile_loop.py](src/d810/optimizers/microcode/flow/flattening/unflattener_badwhile_loop.py)
- [src/d810/optimizers/microcode/flow/flattening/unflattener_fake_jump.py](src/d810/optimizers/microcode/flow/flattening/unflattener_fake_jump.py)
- [src/d810/optimizers/microcode/flow/flattening/unflattener_hodur.py](src/d810/optimizers/microcode/flow/flattening/unflattener_hodur.py)
- [src/d810/optimizers/microcode/flow/flattening/unflattener_indirect.py](src/d810/optimizers/microcode/flow/flattening/unflattener_indirect.py)
- [src/d810/optimizers/microcode/flow/flattening/unflattener_switch_case.py](src/d810/optimizers/microcode/flow/flattening/unflattener_switch_case.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/system/cases/known_issues.py](tests/system/cases/known_issues.py)
- [tests/system/cases/libobfuscated_comprehensive.py](tests/system/cases/libobfuscated_comprehensive.py)

</details>



This page documents practical examples of control flow flattening patterns encountered in obfuscated binaries and their corresponding deobfuscation approaches in D810. Control flow flattening is an obfuscation technique that transforms natural control flow into a dispatch-based structure, making reverse engineering difficult. D810 recovers the original control flow through dispatcher detection, emulation, and CFG reconstruction.

For information about the underlying constant propagation dataflow analysis that powers some recovery techniques, see [Constant Propagation](#5.1). For details about the microcode emulation engine used during recovery, see [Microcode Emulation](#5.4). For CFG manipulation utilities, see [CFG Utilities](#5.5).

## Control Flow Flattening Patterns

Control flow flattening transforms a program's natural control flow graph into a single dispatch loop that jumps to different code blocks based on a state variable. This makes the control flow appear non-deterministic and difficult to analyze statically.

### Pattern 1: Dispatcher-Based Flattening (O-LLVM Style)

The most common pattern uses a central dispatcher block that compares a state variable against constant values and branches to different code blocks:

```mermaid
graph TB
    Entry["Entry Block<br/>state = INITIAL"]
    Dispatcher["Dispatcher Block<br/>switch(state)"]
    Block1["Block 1<br/>...code...<br/>state = NEXT1"]
    Block2["Block 2<br/>...code...<br/>state = NEXT2"]
    Block3["Block 3<br/>...code...<br/>state = NEXT3"]
    Exit["Exit Block"]
    
    Entry --> Dispatcher
    Dispatcher -->|"state == VAL1"| Block1
    Dispatcher -->|"state == VAL2"| Block2
    Dispatcher -->|"state == VAL3"| Block3
    Block1 --> Dispatcher
    Block2 --> Dispatcher
    Block3 --> Exit
```

In this pattern:
- A **dispatcher block** (represented by `GenericDispatcherInfo` [src/d810/optimizers/microcode/flow/flattening/generic.py:142]()) contains conditional jumps or jump tables comparing a state variable.
- Each **code block** ends by updating the state variable and jumping back to the dispatcher.
- The **state variable** determines which block executes next.
- Original control flow is obscured - block execution order is determined dynamically.

Sources: [src/d810/optimizers/microcode/flow/flattening/generic.py:142-304]()

### Pattern 2: Hodur While-Loop State Machines

Hodur-style flattening differs from O-LLVM by using nested `while(1)` loops with state variables instead of a single `switch` dispatcher [src/d810/optimizers/microcode/flow/flattening/unflattener_hodur.py:4-22]().

```mermaid
graph TD
    Init["state = INITIAL_STATE"]
    Loop1["while(1) Loop 1<br/>if (state != S1) break"]
    Handler1["Handler for S1<br/>state = NEXT_STATE"]
    Loop2["while(1) Loop 2<br/>if (state != S2) break"]
    Handler2["Handler for S2<br/>state = NEXT_STATE"]
    
    Init --> Loop1
    Loop1 --> Handler1
    Handler1 --> Loop1
    Loop1 --"break"--> Loop2
    Loop2 --> Handler2
    Handler2 --> Loop2
```

Key characteristics of Hodur flattening:
- No `switch` or jump table dispatcher [src/d810/optimizers/microcode/flow/flattening/unflattener_hodur.py:18]().
- State comparisons use conditional jumps (e.g., `m_jnz`) to break out of the current loop if the state doesn't match [src/d810/optimizers/microcode/flow/flattening/unflattener_hodur.py:11-20]().
- Detected by `HodurStateMachineDetector` which looks for chains of `jnz` with large constants [src/d810/optimizers/microcode/flow/flattening/unflattener_hodur.py:144-187]().

Sources: [src/d810/optimizers/microcode/flow/flattening/unflattener_hodur.py:1-86]()

### Pattern 3: Fake Jumps

Obfuscators insert conditional jumps that are always taken or never taken from specific predecessors to complicate the CFG [src/d810/optimizers/microcode/flow/flattening/unflattener_fake_jump.py:15-18]().

```mermaid
graph TB
    Pred1["Predecessor 1<br/>var = 5"]
    Pred2["Predecessor 2<br/>var = 10"]
    FakeJump["Fake Jump Block<br/>if (var == 5) goto A<br/>else goto B"]
    BlockA["Block A"]
    BlockB["Block B"]
    
    Pred1 --> FakeJump
    Pred2 --> FakeJump
    FakeJump -->|"always taken<br/>from Pred1"| BlockA
    FakeJump -->|"never taken<br/>from Pred1"| BlockB
    FakeJump -->|"always taken<br/>from Pred2"| BlockB
```

The `UnflattenerFakeJump` rule detects these by:
- Using `MopTracker` to trace the compared variable back through each predecessor [src/d810/optimizers/microcode/flow/flattening/unflattener_fake_jump.py:44-51]().
- Determining all possible values via `get_all_possibles_values()` [src/d810/optimizers/microcode/flow/flattening/unflattener_fake_jump.py:100-101]().
- Removing the fake jump if all values result in the same branch direction [src/d810/optimizers/microcode/flow/flattening/unflattener_fake_jump.py:124-155]().

Sources: [src/d810/optimizers/microcode/flow/flattening/unflattener_fake_jump.py:15-168](), [src/d810/optimizers/microcode/flow/flattening/utils.py:8]()

## Dispatcher Detection

The dispatcher detection process identifies blocks that act as control flow dispatchers.

### GenericDispatcherCollector

The `GenericDispatcherCollector` class traverses microcode instructions and identifies dispatcher patterns.

| Component | Purpose | File Reference |
|-----------|---------|----------------|
| `visit_minsn()` | Checks if block is a dispatcher candidate | [src/d810/optimizers/microcode/flow/flattening/generic.py:314]() |
| `explore(blk)` | Analyzes a block's structure | [src/d810/optimizers/microcode/flow/flattening/generic.py:330]() |
| `specific_checks()` | Validates dispatcher criteria | [src/d810/optimizers/microcode/flow/flattening/generic.py:347]() |
| `remove_sub_dispatchers()` | Eliminates nested dispatchers | [src/d810/optimizers/microcode/flow/flattening/generic.py:363]() |

Configuration parameters control detection sensitivity, such as `DEFAULT_DISPATCHER_MIN_INTERNAL_BLOCK` and `DEFAULT_DISPATCHER_MIN_EXIT_BLOCK` [src/d810/optimizers/microcode/flow/flattening/unflattener_switch_case.py:61-63]().

Sources: [src/d810/optimizers/microcode/flow/flattening/generic.py:306-384](), [src/d810/optimizers/microcode/flow/flattening/unflattener_switch_case.py:59-64]()

### OllvmDispatcherInfo

The `OllvmDispatcherInfo` class provides specialized detection for O-LLVM style dispatchers [src/d810/optimizers/microcode/flow/flattening/unflattener.py:33-34]().

- **Entropy Check**: Uses `get_entropy()` to validate that state constants appear pseudorandom (typical for O-LLVM), requiring entropy between 0.3 and 0.7 [src/d810/optimizers/microcode/flow/flattening/unflattener.py:95-160]().
- **Outmost Dispatcher**: Guesses the main dispatcher by finding the block with the highest number of predecessors (`npred`) [src/d810/optimizers/microcode/flow/flattening/unflattener.py:68-93]().

Sources: [src/d810/optimizers/microcode/flow/flattening/unflattener.py:33-174]()

## Emulation-Based Recovery

The core unflattening algorithm uses emulation to determine where each dispatcher predecessor should actually branch.

```mermaid
graph TB
    subgraph "Emulation Process"
        Start["Start: Dispatcher Father Block"]
        Track["MopTracker.search_backward()<br/>Track state variable"]
        History["MopHistory<br/>Recorded execution paths"]
        Values["get_all_possibles_values()<br/>Extract constant values"]
        Setup["MicroCodeEnvironment.define()<br/>Initialize state"]
        Emulate["MicroCodeInterpreter.eval_instruction()<br/>Execute dispatcher instructions"]
        Destination["Determine destination block"]
        Patch["Update CFG edges"]
    end
    
    Start --> Track
    Track --> History
    History --> Values
    Values --> Setup
    Setup --> Emulate
    Emulate --> Destination
    Destination --> Patch
```

### Emulation Workflow

The `GenericDispatcherUnflatteningRule.emulate_dispatcher_with_father_history()` method performs the following steps [src/d810/optimizers/microcode/flow/flattening/generic.py:203]():

1. **Setup Phase**: Initialize `MicroCodeEnvironment` with state variable values from the dispatcher father history [src/d810/optimizers/microcode/flow/flattening/generic.py:214-221]().
2. **Emulation Phase**: Execute dispatcher instructions using `MicroCodeInterpreter.eval_instruction()` until exiting dispatcher blocks [src/d810/optimizers/microcode/flow/flattening/generic.py:230-244]().
3. **Result**: The `microcode_environment.next_blk` determines the true destination [src/d810/optimizers/microcode/flow/flattening/generic.py:245]().

Sources: [src/d810/optimizers/microcode/flow/flattening/generic.py:203-256](), [src/d810/expr/emulator.py:33-100]()

### MopTracker for State Variable Analysis

Before emulation, `MopTracker` traces the state variable through predecessor blocks [src/d810/hexrays/tracker.py:44]().

| Method | Purpose |
|--------|---------|
| `search_backward(blk, ins)` | Finds all paths from block to function entry, tracking variable values |
| `is_resolved()` | Checks if a `MopHistory` path resulted in a constant value [src/d810/optimizers/microcode/flow/flattening/unflattener_fake_jump.py:56]() |

Sources: [src/d810/hexrays/tracker.py:6-44](), [src/d810/optimizers/microcode/flow/flattening/unflattener_fake_jump.py:44-56]()

## CFG Reconstruction and Safeguards

### Edge-Count Safeguard

To prevent destructive partial CFG rewrites, D810 uses a safeguard check in `should_apply_cfg_modifications()` [src/d810/optimizers/microcode/flow/flattening/safeguards.py:12-17]().

- **Minimum Absolute Edges**: Requires at least 3 edges to be resolved [src/d810/optimizers/microcode/flow/flattening/safeguards.py:8]().
- **Edge Ratio**: Requires at least 1/3 of the total case blocks to be resolved [src/d810/optimizers/microcode/flow/flattening/safeguards.py:9-34]().
- **Context**: Logs warnings if the threshold is not met to avoid breaking the function [src/d810/optimizers/microcode/flow/flattening/safeguards.py:42-64]().

Sources: [src/d810/optimizers/microcode/flow/flattening/safeguards.py:1-66]()

### Large Dispatcher Handling

For extremely large dispatchers (e.g., Tigress with hundreds of cases), D810 limits the number of passes to avoid "unstable CFG rewrite blowups" [src/d810/optimizers/microcode/flow/flattening/unflattener_switch_case.py:69-74]().

- `max_exit_blocks_for_additional_passes`: If a dispatcher has more than 256 exit blocks, D810 may skip additional optimization passes [src/d810/optimizers/microcode/flow/flattening/unflattener_switch_case.py:84-137]().

Sources: [src/d810/optimizers/microcode/flow/flattening/unflattener_switch_case.py:66-137]()

### CFG Manipulation

D810 uses several utilities to update the CFG after recovery:
- `change_1way_block_successor()`: Redirects a simple jump [src/d810/hexrays/cfg_utils.py:35]().
- `duplicate_block()`: Used when a block needs to be cloned to handle different incoming state values [src/d810/hexrays/cfg_utils.py:36]().
- `safe_verify()`: Validates the MBA structure after modifications to prevent IDA crashes [src/d810/hexrays/cfg_utils.py:38]().

Sources: [src/d810/hexrays/cfg_utils.py:34-40](), [src/d810/optimizers/microcode/flow/flattening/unflattener_fake_jump.py:4-5]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python.yml](.github/workflows/python.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [ida-plugin.json](ida-plugin.json)
- [pyproject.toml](pyproject.toml)
- [src/d810/__init__.py](src/d810/__init__.py)
- [src/d810/core/project.py](src/d810/core/project.py)
- [src/d810/expr/ast.py](src/d810/expr/ast.py)
- [src/d810/expr/emulator.py](src/d810/expr/emulator.py)
- [src/d810/expr/p_ast.py](src/d810/expr/p_ast.py)
- [src/d810/expr/utils.py](src/d810/expr/utils.py)
- [src/d810/expr/z3_utils.py](src/d810/expr/z3_utils.py)
- [src/d810/hexrays/cfg_utils.py](src/d810/hexrays/cfg_utils.py)
- [src/d810/hexrays/deferred_modifier.py](src/d810/hexrays/deferred_modifier.py)
- [src/d810/hexrays/hexrays_formatters.py](src/d810/hexrays/hexrays_formatters.py)
- [src/d810/hexrays/hexrays_helpers.py](src/d810/hexrays/hexrays_helpers.py)
- [src/d810/hexrays/hexrays_hooks.py](src/d810/hexrays/hexrays_hooks.py)
- [src/d810/hexrays/ida_utils.py](src/d810/hexrays/ida_utils.py)
- [src/d810/hexrays/tracker.py](src/d810/hexrays/tracker.py)
- [src/d810/manager.py](src/d810/manager.py)
- [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py](src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py)
- [src/d810/optimizers/microcode/flow/flattening/fix_pred_cond_jump_block.py](src/d810/optimizers/microcode/flow/flattening/fix_pred_cond_jump_block.py)
- [src/d810/optimizers/microcode/flow/flattening/generic.py](src/d810/optimizers/microcode/flow/flattening/generic.py)
- [src/d810/optimizers/microcode/flow/handler.py](src/d810/optimizers/microcode/flow/handler.py)
- [src/d810/optimizers/microcode/flow/jumps/handler.py](src/d810/optimizers/microcode/flow/jumps/handler.py)
- [src/d810/optimizers/microcode/handler.py](src/d810/optimizers/microcode/handler.py)
- [src/d810/optimizers/microcode/instructions/early/mem_read.py](src/d810/optimizers/microcode/instructions/early/mem_read.py)
- [src/d810/optimizers/microcode/instructions/handler.py](src/d810/optimizers/microcode/instructions/handler.py)
- [src/d810/optimizers/microcode/instructions/pattern_matching/handler.py](src/d810/optimizers/microcode/instructions/pattern_matching/handler.py)
- [src/d810/optimizers/microcode/instructions/peephole/fold_readonlydata.py](src/d810/optimizers/microcode/instructions/peephole/fold_readonlydata.py)
- [src/d810/optimizers/microcode/instructions/peephole/local_const_propagation.py](src/d810/optimizers/microcode/instructions/peephole/local_const_propagation.py)
- [src/d810/speedups/expr/c_ast.pyx](src/d810/speedups/expr/c_ast.pyx)
- [src/d810/speedups/install.py](src/d810/speedups/install.py)
- [tests/system/runtime/test_optimizer_prefiltering.py](tests/system/runtime/test_optimizer_prefiltering.py)
- [tests/unit/optimizers/microcode/flow/flattening/__init__.py](tests/unit/optimizers/microcode/flow/flattening/__init__.py)
- [tests/unit/test_cache.py](tests/unit/test_cache.py)
- [tests/unit/test_loggers.py](tests/unit/test_loggers.py)
- [tests/unit/test_project_context.py](tests/unit/test_project_context.py)
- [tools/install_speedups.py](tools/install_speedups.py)

</details>



This page provides definitions for codebase-specific terms, abbreviations, and domain concepts used throughout the D810-ng project. It serves as a reference for onboarding engineers to understand the mapping between deobfuscation theory and implementation.

## Core Domain Terms

### Microcode (minsn_t / mop_t)
The intermediate representation (IR) used by the Hex-Rays decompiler. D810-ng operates almost exclusively on this IR rather than assembly or the high-level C-tree.
*   `minsn_t`: A micro-instruction, consisting of an opcode and up to three operands (left, right, destination) [src/d810/hexrays/hexrays_hooks.py:48-54]().
*   `mop_t`: A micro-operand. Can be a register, stack variable, constant, or another nested micro-instruction [src/d810/expr/ast.py:42-47]().

### Maturity Level (MMAT)
Hex-Rays processes microcode in stages called "maturity levels". D810-ng hooks into these levels to apply optimizations at the most effective time (e.g., unflattening is often done at `MMAT_CALLS` or `MMAT_GLBOPT1`).
*   **Key Levels**: `MMAT_GENERATED`, `MMAT_PREOPTIMIZED`, `MMAT_LOCOPT`, `MMAT_CALLS`, `MMAT_GLBOPT1`, `MMAT_GLBOPT2` [src/d810/hexrays/hexrays_hooks.py:93-113]().
*   **Mapping**: [src/d810/manager.py:97-108]().

### MBA (Mixed Boolean-Arithmetic)
A technique used to obfuscate simple expressions by mixing boolean and arithmetic operators (e.g., `a + b` becoming `(a ^ b) + 2 * (a & b)`).
*   **DSL Rules**: Defined in `d810.mba.rules` using a symbolic domain-specific language [README.md:95-111]().

---

## Codebase Concepts

### AST (Abstract Syntax Tree)
D810-ng wraps Hex-Rays `mop_t` and `minsn_t` into a custom AST for easier pattern matching and manipulation.
*   `AstNode`: Represents an operation (opcode) with left and right children [src/d810/expr/ast.py:18-34]().
*   `AstLeaf`: Represents a terminal operand like a register or variable [src/d810/expr/ast.py:37-52]().
*   `AstConstant`: A specific leaf representing a numeric value [src/d810/expr/ast.py:60-78]().
*   `AstProxy`: Implements a copy-on-write mechanism to allow safe modifications during optimization.

### Optimization Manager
The central orchestrators that hook into Hex-Rays and dispatch microcode objects to specific rules.
*   `InstructionOptimizerManager`: Manages rules that modify individual instructions (`optinsn_t`) [src/d810/hexrays/hexrays_hooks.py:136-162]().
*   `BlockOptimizerManager`: Manages rules that modify the Control Flow Graph (CFG) (`optblock_t`) [src/d810/manager.py:135]().

### Pattern Matching & Fuzzing
The system used to identify obfuscated code sequences.
*   **Pattern Fuzzing**: The process of generating variations of a pattern (e.g., swapping operands for commutative operations like `ADD` or `XOR`) to increase match coverage [src/d810/optimizers/microcode/instructions/pattern_matching/handler.py:87-97]().
*   `PatternStorage`: A hierarchical index used to perform fast O(1) or O(log N) lookups of rules based on the instruction signature [src/d810/optimizers/microcode/instructions/pattern_matching/handler.py:157-179]().

### Unflattening
The process of recovering original control flow from "flattened" code (where a central dispatcher controls execution via a state variable).
*   `MopHistory`: Tracking the "life" of a micro-operand across blocks to find where state variables are defined [src/d810/optimizers/microcode/flow/flattening/generic.py:59]().
*   `DeferredGraphModifier`: A mechanism to queue CFG changes (like adding edges or creating blocks) to be applied atomically, avoiding corruption of the Hex-Rays state during analysis [src/d810/optimizers/microcode/flow/flattening/generic.py:15-17]().

---

## Technical Architecture Diagrams

### From Theory to Code: Optimization Dispatch
This diagram bridges the concept of "Deobfuscation Rules" to the internal management classes.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Simplify MBA Expression'"]
        B["'Fix Control Flow'"]
    end

    subgraph "Code Entity Space"
        A --> C["InstructionOptimizerManager"]
        B --> D["BlockOptimizerManager"]

        C --> E["PatternMatchingRule"]
        C --> F["PeepholeSimplificationRule"]
        
        D --> G["FlowOptimizationRule"]
        
        E --> H["PatternStorage"]
        G --> I["DeferredGraphModifier"]
    end
```
**Sources:** [src/d810/hexrays/hexrays_hooks.py:136-164](), [src/d810/optimizers/microcode/instructions/pattern_matching/handler.py:57-60](), [src/d810/optimizers/microcode/flow/flattening/generic.py:89]().

### AST Structure & Speedups
D810-ng uses a dual-path implementation for its AST to maintain performance.

```mermaid
graph LR
    subgraph "AST Interface (ast.py)"
        Node["AstNodeProtocol"]
        Leaf["AstLeafProtocol"]
    end

    subgraph "Implementation Selection"
        Cy["CythonMode.is_enabled()"]
    end

    subgraph "Entity Space"
        Cy -- "True" --> C_AST["d810.speedups.expr.c_ast"]
        Cy -- "False" --> P_AST["d810.expr.p_ast"]
    end

    C_AST --> RealNode["AstNode (C++)"]
    P_AST --> PyNode["AstNode (Python)"]
```
**Sources:** [src/d810/expr/ast.py:17-115](), [src/d810/core/cymode.py]().

---

## Terminology Reference Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Dispatcher** | A block in a flattened function that decides which "real" block to execute next. | [src/d810/optimizers/microcode/flow/flattening/generic.py:171]() |
| **Opaque Predicate** | A boolean expression that always evaluates to True or False but is hard for decompilers to prove. | [README.md:52]() |
| **MDC (Mapped Diagnostic Context)** | Context-aware logging that attaches function EAs and maturity levels to log lines. | [src/d810/core/logging.py]() |
| **SSA (Static Single Assignment)** | Microcode property where every variable is assigned exactly once. Represented by `valnum`. | [src/d810/hexrays/cfg_utils.py:95-100]() |
| **Z3 Solver** | SMT solver used to prove that a pattern and its replacement are mathematically equivalent. | [src/d810/expr/z3_utils.py:133-145]() |
| **Hot Reloading** | The ability to reload plugin code without restarting IDA, using a dependency-graph-based reloader. | [src/d810/core/registry.py]() |
| **MopSnapshot** | A lightweight, serializable copy of a `mop_t` for use in Z3 or cross-maturity analysis. | [src/d810/expr/z3_utils.py:93]() |

**Sources:** [src/d810/expr/z3_utils.py:7-34](), [src/d810/hexrays/cfg_utils.py:92-114](), [src/d810/optimizers/microcode/flow/flattening/generic.py:171-190]().