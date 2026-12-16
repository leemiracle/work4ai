<!-- source: DeepWiki mcp.deepwiki.com · repo HexRaysSA/goomba · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [goomba.cpp](goomba.cpp)
- [images/mba1_after.png](images/mba1_after.png)
- [images/mba1_before.png](images/mba1_before.png)

</details>



## Purpose and Scope

This document provides a high-level overview of gooMBA, a Hex-Rays Decompiler plugin for deobfuscating Mixed Boolean-Arithmetic (MBA) expressions. It covers the plugin's purpose, core capabilities, system architecture, and integration with the IDA Pro environment.

For detailed installation and configuration instructions, see [Getting Started](#2). For in-depth technical details about expression processing algorithms, see [Expression Processing](#4). For formal verification implementation details, see [Formal Verification](#5).

## What is gooMBA

gooMBA is a sophisticated decompiler plugin that automatically identifies and simplifies obfuscated mathematical expressions commonly used in software protection schemes. It achieves this using several heuristics and algorithms to achieve orders-of-magnitude better performance than existing state-of-the-art solutions [README.md:3-6](). The plugin integrates directly with the Hex-Rays Decompiler's microcode optimization pipeline to transform complex Mixed Boolean-Arithmetic expressions into equivalent but simpler forms.

The plugin operates by intercepting the decompiler's optimization phase through the `hxe_glbopt` event and applying a series of specialized algorithms to detect, analyze, and simplify MBA expressions while ensuring mathematical correctness through formal verification.

**Sources:** [README.md:1-10](), [goomba.cpp:1-8]()

## Core Capabilities

gooMBA provides several key deobfuscation capabilities:

| Capability | Description | Implementation |
|------------|-------------|----------------|
| **Linear MBA Simplification** | Handles linear combinations and opaque predicates | `linear_expr_t` candidates |
| **Non-linear MBA Processing** | Normalizes complex Boolean-arithmetic combinations | `nonlin_expr_t` with transformation rules |
| **Oracle-based Optimization** | Uses pre-computed equivalence classes | `equiv_class_finder_t` system |
| **Formal Verification** | Ensures mathematical soundness via SMT solving | Z3 integration through `z3_converter_t` |
| **Sign Extension Handling** | Properly manages sign extension in linear functions | Built into linear expression processing |
| **Automatic Detection** | Identifies MBA patterns using heuristics | `is_mba()` and complexity scoring |

**Sources:** [README.md:11-16](), [goomba.cpp:340-370]()

## System Architecture

The following diagram shows gooMBA's integration with IDA Pro and its internal component structure:

### gooMBA Plugin Architecture

```mermaid
graph TB
    subgraph "IDA Pro Environment"
        IDA["IDA Pro"]
        HEXRAYS["Hex-Rays Decompiler"]
        SDK["IDA SDK 8.2+"]
    end
    
    subgraph "gooMBA Plugin (goomba.cpp)"
        PLUGMOD["plugin_ctx_t"]
        CALLBACK["callback()"]
        RUNAH["run_ah_t"]
    end
    
    subgraph "Core Optimization Engine"
        OPTIMIZER["optimizer_t"]
        OPTRECURSE["optimize_insn_recurse()"]
    end
    
    subgraph "Expression Processing Pipeline"
        LINEAR["linear_expr_t"]
        NONLIN["nonlin_expr_t"] 
        EQUIV["equiv_class_finder_t"]
        SIMP["simp_lin_conj_expr_t"]
    end
    
    subgraph "Verification System"
        Z3CONV["z3_converter_t"]
        Z3["Z3 SMT Solver"]
    end
    
    subgraph "Configuration & Data"
        CONFIG["goomba.cfg"]
        ORACLE["Oracle Files (.oracle)"]
    end
    
    IDA --> HEXRAYS
    HEXRAYS --> PLUGMOD
    SDK --> PLUGMOD
    
    PLUGMOD --> CALLBACK
    PLUGMOD --> RUNAH
    CALLBACK --> OPTIMIZER
    
    OPTIMIZER --> OPTRECURSE
    OPTRECURSE --> LINEAR
    OPTRECURSE --> NONLIN
    OPTRECURSE --> EQUIV
    OPTRECURSE --> SIMP
    
    OPTIMIZER --> Z3CONV
    Z3CONV --> Z3
    
    CONFIG --> PLUGMOD
    ORACLE --> EQUIV
    
    PLUGMOD -.-> ORACLE
```

This architecture demonstrates how gooMBA operates as a bridge between the Hex-Rays decompiler's microcode representation and external verification systems while maintaining seamless integration with the IDA Pro environment.

**Sources:** [goomba.cpp:48-61](), [goomba.cpp:306-377](), [goomba.cpp:100-159]()

## Processing Pipeline

The following diagram illustrates how MBA expressions flow through gooMBA's optimization pipeline:

### MBA Expression Processing Flow

```mermaid
flowchart TD
    INPUT["minsn_t MBA Expression"]
    DETECT["MBA Detection (is_mba)"]
    CANDIDATES["Candidate Generation"]
    
    subgraph "Candidate Types"
        CLIN["Linear Candidates"]
        CNONLIN["Non-linear Candidates"] 
        CORACLE["Oracle Candidates"]
        CSIMP["Simplified Candidates"]
    end
    
    SCORE["Complexity Scoring"]
    VERIFY["Z3 Verification"]
    DECISION{"Verification Result"}
    SUBSTITUTE["substitute()"]
    OUTPUT["Optimized minsn_t"]
    SKIP["Keep Original"]
    
    INPUT --> DETECT
    DETECT --> CANDIDATES
    
    CANDIDATES --> CLIN
    CANDIDATES --> CNONLIN
    CORACLE -- "Loaded by init_oracle()" --> EQUIV_CLASS_FINDER[("equiv_class_finder_lazy_t")]
    CANDIDATES --> CORACLE
    CANDIDATES --> CSIMP
    
    CLIN --> SCORE
    CNONLIN --> SCORE
    CORACLE --> SCORE
    CSIMP --> SCORE
    
    SCORE --> VERIFY
    VERIFY --> DECISION
    
    DECISION -->|"Proven Equivalent"| SUBSTITUTE
    DECISION -->|"Timeout/Unproven"| SKIP
    
    SUBSTITUTE --> OUTPUT
```

The pipeline processes each `minsn_t` instruction by generating multiple candidate simplifications, ranking them by complexity, and formally verifying equivalence before applying any transformations. The `init_oracle()` function is responsible for loading pre-computed equivalence classes if an `MBA_ORACLE_PATH` is specified in `goomba.cfg` [goomba.cpp:64-97]().

**Sources:** [goomba.cpp:340-356](), [goomba.cpp:347-353](), [goomba.cpp:64-97]()

## Integration with Hex-Rays Decompiler

gooMBA integrates with the Hex-Rays Decompiler through a sophisticated event-driven architecture:

### Event Handling and Lifecycle

```mermaid
sequenceDiagram
    participant USER as "User"
    participant IDA as "IDA Pro"
    participant PLUGIN as "plugin_ctx_t"
    participant OPTIMIZER as "optimizer_t"
    participant Z3 as "Z3 Solver"
    
    USER->>IDA: "Load Binary"
    IDA->>PLUGIN: "init()"
    PLUGIN->>PLUGIN: "Read goomba.cfg"
    
    alt Automatic Mode (MBA_RUN_AUTOMATICALLY or VD_MBA_AUTO)
        IDA->>PLUGIN: "hxe_microcode event"
        PLUGIN->>PLUGIN: "plugmod_active = true"
    else Manual Mode  
        USER->>IDA: "Right-click menu"
        IDA->>PLUGIN: "run_ah_t::activate()"
        PLUGIN->>PLUGIN: "plugmod_active = true"
    end
    
    IDA->>PLUGIN: "hxe_glbopt event"
    PLUGIN->>PLUGIN: "init_oracle()"
    
    loop For Each minsn_t
        PLUGIN->>OPTIMIZER: "optimize_insn_recurse()"
        OPTIMIZER->>Z3: "Verify equivalence"
        Z3-->>OPTIMIZER: "Proof result"
        OPTIMIZER-->>PLUGIN: "Optimization result"
    end
    
    PLUGIN->>IDA: "MERR_LOOP or MERR_OK"
```

The plugin leverages three key integration points:
- **`hxe_microcode`**: Detects when microcode is generated and can enable automatic processing. The `always_on()` function checks for the `VD_MBA_AUTO` environment variable to force automatic execution [goomba.cpp:25-28]().
- **`hxe_glbopt`**: Integrates with the global optimization phase for expression processing.
- **`hxe_populating_popup`**: Adds the manual activation option to the context menu. The `run_ah_t::update()` method ensures the action is only enabled for pseudocode views [goomba.cpp:38-43]().

**Sources:** [goomba.cpp:306-377](), [goomba.cpp:162-172](), [goomba.cpp:380-391](), [goomba.cpp:25-28](), [goomba.cpp:38-43]()

## Key Components Overview

The following table summarizes gooMBA's primary components and their responsibilities:

| Component | Class/Function | Responsibility |
|-----------|----------------|----------------|
| **Plugin Core** | `plugin_ctx_t` | Main plugin context, configuration management, event handling |
| **Optimization Engine** | `optimizer_t` | Coordinates MBA detection and simplification algorithms |
| **Linear Processor** | `linear_expr_t` | Handles linear MBA expressions and opaque predicates |
| **Non-linear Processor** | `nonlin_expr_t` | Processes complex Boolean-arithmetic combinations |
| **Oracle System** | `equiv_class_finder_lazy_t` | Manages pre-computed equivalence classes, loaded via `init_oracle()` [goomba.cpp:89]() |
| **Verification** | `z3_converter_t` | Converts expressions to Z3 format for formal verification |
| **Configuration** | `read_config_file()` | Loads settings from `goomba.cfg` [goomba.cpp:111-119]() |
| **User Interface** | `run_ah_t` | Handles manual plugin activation [goomba.cpp:31-44]() |

The plugin follows a modular design where each component has a specific role in the MBA deobfuscation pipeline, allowing for maintainable and extensible code while ensuring mathematical correctness through formal verification.

**Sources:** [goomba.cpp:48-61](), [goomba.cpp:111-119](), [goomba.cpp:31-44](), [goomba.cpp:64-97](), [goomba.cpp:89]()

---

