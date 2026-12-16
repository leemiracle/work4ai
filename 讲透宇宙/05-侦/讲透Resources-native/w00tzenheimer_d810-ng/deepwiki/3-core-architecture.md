<!-- source: DeepWiki mcp.deepwiki.com · repo w00tzenheimer/d810-ng · page 3 Core Architecture · fetched 2026-11-16 -->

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

