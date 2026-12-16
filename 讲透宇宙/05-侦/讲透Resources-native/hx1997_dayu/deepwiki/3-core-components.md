<!-- source: DeepWiki mcp.deepwiki.com · repo hx1997/dayu · page 3 Core Components · fetched 2026-11-16 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompile/config.py](decompile/config.py)
- [decompile/decompiler.py](decompile/decompiler.py)

</details>



This page provides an overview of the key components that make up the dayu decompiler system. These components form the essential architecture that enables the transformation of Ark Bytecode into human-readable pseudocode through a series of intermediate representation (IR) stages.

For details about specific components, please see the dedicated pages: [Decompiler Class](#3.1), [Configuration System](#3.2), and [Instruction Lifting](#3.3). For information about the decompilation pipeline as a whole, see [Decompilation Pipeline](#2.1).

## Core Component Overview

The dayu decompiler is built around several key components that work together to perform the bytecode decompilation process:

1. **Decompiler** - The central orchestration class that manages the entire decompilation process
2. **Configuration System** - Controls decompiler behavior and customization options
3. **IR System** - Represents code at different abstraction levels during transformation
4. **Pass Manager** - Organizes and applies transformation and optimization passes
5. **Bytecode Processing** - Handles reading and initial transformation of input files

### Diagram: Core Components Architecture

```mermaid
classDiagram
    class "Decompiler" {
        -DecompilerConfig config
        -IRModule ir_module
        -DecompileOutputLevel decompiled_ir_level
        +decompile()
        +print_code()
    }
    
    class "DecompilerConfig" {
        +abc_file
        +pandasm_file
        +output_level
        +granularity
        +target_class
        +target_method
        +optimization_settings
    }
    
    class "IRModule" {
        +classes
    }
    
    class "IRClass" {
        +name
        +methods
    }
    
    class "IRMethod" {
        +blocks
        +name
    }
    
    class "IRBlock" {
        +insns
        +predecessors
        +successors
    }
    
    class "MethodPass" {
        <<interface>>
        +run_on_method(IRMethod)
    }
    
    class "Pandasm2RawIR" {
        +transform_module()
    }
    
    "Decompiler" *-- "DecompilerConfig" : configured by
    "Decompiler" o-- "IRModule" : processes
    "IRModule" *-- "IRClass" : contains
    "IRClass" *-- "IRMethod" : contains
    "IRMethod" *-- "IRBlock" : contains
    "Decompiler" --> "MethodPass" : applies
    "Decompiler" --> "Pandasm2RawIR" : uses
```

Sources: [decompile/decompiler.py:25-237](), [decompile/config.py:5-74]()

## The Decompiler Class

The `Decompiler` class serves as the central controller for the entire decompilation process. It takes a configuration object, performs validity checks, and manages the transformation of code through the different IR levels.

Key responsibilities:
- Validating the decompiler configuration
- Orchestrating the transformation pipeline
- Managing the decompilation granularity (method, class, or module)
- Applying optimization passes at appropriate stages
- Generating output based on the specified level

```mermaid
flowchart TD
    subgraph "Decompiler"
        init["initialize with\nDecompilerConfig"]
        check["check_config()"]
        decomp["decompile()"]
        
        decomp_module["decompile_module()"]
        decomp_class["decompile_class()"]
        decomp_method["decompile_method()"]
        
        print_code["print_code()"]
        write_cfg["write_cfg_to_file()"]
        
        init --> check
        check --> decomp
        
        decomp --> decomp_module
        decomp --> decomp_class
        decomp --> decomp_method
        
        decomp_module --> decomp_class
        decomp_class --> decomp_method
        
        decomp_method --> print_code
        decomp_method --> write_cfg
    end
```

Sources: [decompile/decompiler.py:25-96](), [decompile/decompiler.py:214-236]()

## Configuration System

The `DecompilerConfig` class provides a flexible configuration system that controls all aspects of the decompilation process. It establishes default settings and allows for customization through a dictionary-based interface.

Key configuration options include:

| Configuration Option | Purpose | Default |
|----------------------|---------|---------|
| abc_file | Path to the Ark Bytecode file | None |
| pandasm_file | Path to the Panda Assembly file | None |
| granularity | Level of decompilation (method, class, module) | METHOD |
| output_level | Target IR level for output | PSEUDOCODE |
| rename_variables | Whether to rename variables for readability | True |
| recover_control_flow_structures | Whether to reconstruct high-level control flow | True |
| copy_propagation_enabled_levels | IR levels for copy propagation | {HIGH_LEVEL_IR} |
| dead_code_elimination_enabled_levels | IR levels for dead code elimination | {MEDIUM_LEVEL_IR, HIGH_LEVEL_IR} |
| peephole_optimization_enabled_levels | IR levels for peephole optimization | {MEDIUM_LEVEL_IR, HIGH_LEVEL_IR} |

Sources: [decompile/config.py:5-74]()

## Intermediate Representation (IR) System

The IR system in dayu consists of a hierarchy of classes that represent the code structure at various levels of abstraction. The progression through different IR levels allows for incremental refinement of the code representation.

### Diagram: IR Class Hierarchy

```mermaid
classDiagram
    class "IRModule" {
        +classes: List[IRClass]
    }
    
    class "IRClass" {
        +name: string
        +methods: List[IRMethod]
    }
    
    class "IRMethod" {
        +name: string
        +blocks: List[IRBlock]
        +count_insns()
    }
    
    class "IRBlock" {
        +insns: List[NAddressCode]
        +predecessors: List[IRBlock]
        +successors: List[IRBlock]
    }
    
    class "NAddressCode" {
        +type: InsnType
        +args: List[Value]
    }
    
    "IRModule" o-- "IRClass" : contains
    "IRClass" o-- "IRMethod" : contains
    "IRMethod" o-- "IRBlock" : contains
    "IRBlock" o-- "NAddressCode" : contains
```

Sources: [decompile/decompiler.py:4-6]()

## Transformation Pipeline

The core components work together to implement the transformation pipeline that converts Ark Bytecode into progressively higher-level representations. Each transformation stage is managed by the `Decompiler` class and involves specific method passes.

### Diagram: Transformation Flow

```mermaid
flowchart TD
    bytecode["Ark Bytecode (.abc)"] -->|"Pandasm2RawIR.transform_module()"| raw["Raw IR"]
    raw -->|"BuildCFG()\nRawIR2LLIR()"| llir["Low-Level IR"]
    llir -->|"ReachingDefinitions()\nCopyPropagation()\nLiveVariableAnalysis()\nDeadCodeElimination()\nPeepholeOptimization()"| mlir["Mid-Level IR"]
    mlir -->|"ReachingDefinitions()\nCopyPropagation()\nLiveVariableAnalysis()\nDeadCodeElimination()\nPeepholeOptimization()"| hlir["High-Level IR"]
    hlir -->|"VariableAllocation()\nPropAccessPrettify()\nMethodCallPrettify()\nControlFlowStructuring()"| pseudo["Pseudocode"]
```

Key transformation stages:
1. **Pandasm to Raw IR** - Initial conversion of Panda Assembly to raw IR
2. **Raw IR to LLIR** - Building control flow graph and converting to low-level IR
3. **LLIR to MLIR** - Iterative application of constrained optimization passes
4. **MLIR to HLIR** - Application of unconstrained optimization passes
5. **HLIR to Pseudocode** - Final transformations for readability

Sources: [decompile/decompiler.py:134-213]()

## Method Pass System

The method pass system provides a framework for applying transformations to IR methods. Each pass implements the `MethodPass` interface and can be applied to an `IRMethod` through its `run_on_method()` method.

Key passes include:

| Pass Type | Purpose | IR Level |
|-----------|---------|----------|
| BuildCFG | Constructs control flow graph | Raw IR → LLIR |
| RawIR2LLIR | Converts raw IR to low-level IR | Raw IR → LLIR |
| ReachingDefinitions | Data flow analysis | LLIR → MLIR, MLIR → HLIR |
| CopyPropagation | Propagates copies of variables | LLIR → MLIR, MLIR → HLIR |
| LiveVariableAnalysis | Analyzes variable liveness | LLIR → MLIR, MLIR → HLIR |
| DeadCodeElimination | Removes unused code | LLIR → MLIR, MLIR → HLIR |
| PeepholeOptimization | Local optimizations | LLIR → MLIR, MLIR → HLIR |
| VariableAllocation | Allocates named variables | HLIR → Pseudocode |
| PropAccessPrettify | Improves property access syntax | HLIR → Pseudocode |
| MethodCallPrettify | Improves method call syntax | HLIR → Pseudocode |
| ControlFlowStructuring | Recovers control flow structures | HLIR → Pseudocode |

Sources: [decompile/decompiler.py:7-22](), [decompile/decompiler.py:97-130]()

## Integration of Core Components

The core components are tightly integrated to form a complete decompilation pipeline:

1. **Input Processing**: The `Decompiler` uses `Pandasm2RawIR` to convert input files to the initial IR form
2. **Configuration-Driven Flow**: The `DecompilerConfig` determines which transformations are applied and at what levels
3. **Granularity Control**: Based on configuration, decompilation occurs at method, class, or module level
4. **Progressive Refinement**: The IR system transforms through increasingly higher abstraction levels
5. **Pass Application**: Method passes are applied in specific sequences to optimize and transform the code
6. **Output Generation**: The final IR level is converted to the desired output form

### Diagram: Component Interaction

```mermaid
sequenceDiagram
    participant User
    participant Decompiler
    participant Config as DecompilerConfig
    participant IR as IR System
    participant Passes as Method Passes
    
    User->>Decompiler: Create with config
    Decompiler->>Config: validate settings
    User->>Decompiler: decompile()
    Decompiler->>IR: initialize IR module
    Decompiler->>IR: apply transformations
    
    loop For each transformation stage
        Decompiler->>Passes: run appropriate passes
        Passes->>IR: modify IR
        IR->>Decompiler: return updated IR
        Decompiler->>Decompiler: update IR level
    end
    
    Decompiler->>User: return decompiled code
    User->>Decompiler: print_code()
    Decompiler->>User: display output
```

Sources: [decompile/decompiler.py:66-96](), [decompile/decompiler.py:232-236]()

## Customization and Extension

The core components of dayu are designed to be extensible and customizable:

1. **Custom Method Passes**: The `DecompilerConfig` allows for adding extra method passes through the `extra_mlir_passes` option
2. **Optimization Control**: The configuration system allows fine-grained control over which optimization passes are enabled at which IR levels
3. **Output Level Selection**: The output level can be selected to stop the decompilation at any stage of the IR transformation
4. **Control Flow Options**: The control flow structure recovery can be configured or disabled entirely
5. **Visualization Support**: The system provides built-in support for visualizing control flow graphs

Sources: [decompile/config.py:25-49](), [decompile/decompiler.py:214-216]()

---

