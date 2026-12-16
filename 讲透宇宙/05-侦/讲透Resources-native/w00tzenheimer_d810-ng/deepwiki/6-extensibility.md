<!-- source: DeepWiki mcp.deepwiki.com · repo w00tzenheimer/d810-ng · page 6 Extensibility · fetched 2026-11-16 -->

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

