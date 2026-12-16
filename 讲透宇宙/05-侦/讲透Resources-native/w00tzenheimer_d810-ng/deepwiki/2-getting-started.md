<!-- source: DeepWiki mcp.deepwiki.com · repo w00tzenheimer/d810-ng · page 2 Getting Started · fetched 2026-11-16 -->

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

