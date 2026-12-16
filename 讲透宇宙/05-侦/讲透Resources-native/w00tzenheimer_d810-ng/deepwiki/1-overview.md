<!-- source: DeepWiki mcp.deepwiki.com · repo w00tzenheimer/d810-ng · page 1 Overview · fetched 2026-11-16 -->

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

