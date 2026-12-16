<!-- source: DeepWiki mcp.deepwiki.com · repo hx1997/dayu · page 2 Decompiler Architecture · fetched 2026-11-16 -->

# Decompiler Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompile/decompiler.py](decompile/decompiler.py)
- [docs/how_it_works.md](docs/how_it_works.md)
- [docs/how_it_works_zh_simp.md](docs/how_it_works_zh_simp.md)
- [docs/imgs/decompiler_workflow.png](docs/imgs/decompiler_workflow.png)
- [docs/imgs/if-else-then.png](docs/imgs/if-else-then.png)

</details>



This document explains the high-level architecture of the dayu decompiler, focusing on its structural components and the flow of transformations that convert Ark Bytecode into readable pseudocode. For details about the specific IR transformation stages, see [IR Transformation Stages](#4), and for information about control flow recovery specifically, see [Control Flow Structuring](#6).

## Overview

The dayu decompiler employs a progressive transformation approach, where bytecode is iteratively converted through a series of intermediate representations, each bringing the code closer to a high-level pseudocode form. This design facilitates modular development and allows optimizations to be applied at different stages of the decompilation pipeline.

### Decompilation Pipeline

```mermaid
flowchart LR
    bytecode["Ark Bytecode (.abc)"] --> pandasm["Panda Assembly (.txt)"]
    pandasm --> rawir["Raw IR"]
    rawir --> llir["Low-Level IR"]
    llir --> mlir["Mid-Level IR"]
    mlir --> hlir["High-Level IR"]
    hlir --> pseudocode["Pseudocode"]
    
    subgraph "Input Files"
        bytecode
        pandasm
    end
    
    subgraph "Progressive IR Transformations"
        rawir
        llir
        mlir
        hlir
    end
    
    subgraph "Output"
        pseudocode
    end
```

Sources: [docs/how_it_works.md:3-21]()

### Core Components

```mermaid
classDiagram
    class Decompiler {
        +decompile()
        +print_code()
        +write_cfg_to_file()
        -pandasm_to_rawir()
        -rawir_to_llir()
        -llir_to_mlir()
        -mlir_to_hlir()
        -hlir_to_pseudocode()
    }
    
    class DecompilerConfig {
        +abc_file
        +pandasm_file
        +output_level
        +granularity
        +recover_control_flow_structures
    }
    
    class IRModule {
        +classes
    }
    
    class IRClass {
        +methods
    }
    
    class IRMethod {
        +blocks
    }
    
    class IRBlock {
        +insns
        +predecessors
        +successors
    }
    
    class NAddressCode {
        +type
        +args
    }
    
    class MethodPass {
        <<abstract>>
        +run_on_method()
    }
    
    Decompiler --> DecompilerConfig : uses
    Decompiler --> IRModule : transforms
    IRModule --> IRClass : contains
    IRClass --> IRMethod : contains
    IRMethod --> IRBlock : contains
    IRBlock --> NAddressCode : contains
    MethodPass --> IRMethod : operates on
    Decompiler --> MethodPass : applies
```

Sources: [decompile/decompiler.py:25-237]()

## The Decompiler Core

At the heart of the system is the `Decompiler` class, which coordinates the entire decompilation process. The decompiler takes a configuration object and orchestrates the progressive transformation from bytecode to pseudocode.

```mermaid
flowchart TD
    subgraph "Decompiler Class"
        config["Configuration"]
        decompile["decompile()"]
        decompile_method["decompile_method()"]
        stages["Five-Stage Pipeline"]
    end
    
    config --> decompile
    decompile --> decompile_method
    decompile_method --> stages
    
    subgraph "Five-Stage Pipeline"
        pandasm_to_rawir["pandasm_to_rawir()"]
        rawir_to_llir["rawir_to_llir()"]
        llir_to_mlir["llir_to_mlir()"]
        mlir_to_hlir["mlir_to_hlir()"]
        hlir_to_pseudocode["hlir_to_pseudocode()"]
    end
    
    pandasm_to_rawir --> rawir_to_llir
    rawir_to_llir --> llir_to_mlir
    llir_to_mlir --> mlir_to_hlir
    mlir_to_hlir --> hlir_to_pseudocode
```

Sources: [decompile/decompiler.py:66-133]()

The `Decompiler` class provides the main interface for decompilation tasks. It implements several key methods:

- `decompile()`: The main entry point that starts the decompilation process
- `decompile_module()`, `decompile_class()`, `decompile_method()`: Methods to decompile at different granularity levels
- `print_code()`, `write_cfg_to_file()`: Utility methods for output and debugging

The decompilation pipeline is divided into five stages, each implemented as a method in the `Decompiler` class:

1. `pandasm_to_rawir()`: Converts Panda Assembly to Raw IR
2. `rawir_to_llir()`: Builds CFG and converts Raw IR to Low-Level IR
3. `llir_to_mlir()`: Applies constrained optimizations to produce Mid-Level IR
4. `mlir_to_hlir()`: Applies unconstrained optimizations to produce High-Level IR
5. `hlir_to_pseudocode()`: Performs variable allocation, structure recovery, and prettification

Sources: [decompile/decompiler.py:134-213]()

## Intermediate Representation (IR) System

The IR system is the backbone of the decompiler, providing a consistent representation of code that progressively becomes more high-level through the stages.

### IR Hierarchy and Structure

```mermaid
classDiagram
    class IRModule {
        +classes
    }
    
    class IRClass {
        +name
        +methods
    }
    
    class IRMethod {
        +name
        +blocks
        +count_insns()
    }
    
    class IRBlock {
        +insns
        +predecessors
        +successors
    }
    
    class NAddressCode {
        +type
        +args
    }
    
    IRModule "1" --> "*" IRClass : contains
    IRClass "1" --> "*" IRMethod : contains
    IRMethod "1" --> "*" IRBlock : contains
    IRBlock "1" --> "*" NAddressCode : contains
```

The IR system follows a hierarchical structure:
- `IRModule`: Represents a module containing multiple classes
- `IRClass`: Represents a class containing multiple methods
- `IRMethod`: Represents a method containing multiple blocks (basic blocks in CFG)
- `IRBlock`: Represents a basic block containing multiple instructions
- `NAddressCode`: Represents an individual instruction in the IR

Sources: [docs/how_it_works.md:31-46](), [decompile/decompiler.py:25-237]()

### NAddressCode Types

NAddressCode (NAC) is similar to Three-Address Code but can have more than three arguments for function calls. There are eight types of NACs:

| Type | Description | Arguments |
|------|-------------|-----------|
| ASSIGN | Assignment statements | At most three arguments |
| UNCOND_JUMP | Unconditional jump statements | Exactly one argument |
| COND_JUMP | Conditional jump statements | Exactly three arguments |
| CALL | Function/method call statements | At least one argument (function name) |
| RETURN | Return statements | Exactly one argument |
| UNCOND_THROW | Unconditional throw statements | Exactly one argument |
| COND_THROW | Conditional throw statements | Exactly three arguments |
| UNKNOWN | Reserved for non-proper IR | Varies |

Sources: [docs/how_it_works.md:38-46]()

### IR Format Constraints

To facilitate analysis, the IR follows specific format constraints:

1. Each NAC generally allows at most three arguments (except for CALL)
2. The order of arguments is meaningful (e.g., first argument in ASSIGN is the destination)
3. Arguments are wrapped in `PandasmInsnArgument` objects and have types (e.g., `reg` for registers)
4. Expression arguments (`ExprArg`) allow nesting but are restricted for simplicity
5. Property accesses are treated as single arguments with reference objects
6. Reference objects are not nested
7. At most one argument with a reference object is allowed per NAC

These constraints are strictly maintained in the LLIR and MLIR stages, ensuring that analyses can make certain assumptions about the IR format.

Sources: [docs/how_it_works.md:50-61]()

## Decompilation Pipeline in Detail

The dayu decompiler operates through five distinct stages, each transforming the code representation to move it closer to high-level pseudocode.

```mermaid
flowchart LR
    subgraph "Stage 1"
        pandasm["Parse\nPanda Assembly"] --> rawir["Create\nRaw IR"]
    end
    
    subgraph "Stage 2"
        buildcfg["Build CFG"] --> lift["Lift Instructions\nto LLIR"]
    end
    
    subgraph "Stage 3"
        reach1["Reaching\nDefinitions"] --> copy1["Copy\nPropagation"] --> defuse1["DefUse\nAnalysis"] --> live1["Live Variable\nAnalysis"] --> dce1["Dead Code\nElimination"] --> peep1["Peephole\nOptimization"]
        dce1 -.-> reach1
    end
    
    subgraph "Stage 4"
        reach2["Reaching\nDefinitions"] --> copy2["Copy\nPropagation"] --> defuse2["DefUse\nAnalysis"] --> live2["Live Variable\nAnalysis"] --> dce2["Dead Code\nElimination"] --> peep2["Peephole\nOptimization"]
    end
    
    subgraph "Stage 5"
        var["Variable\nAllocation"] --> prop["Property Access\nPrettification"] --> method["Method Call\nPrettification"] --> control["Control Flow\nStructuring"]
    end
    
    rawir --> buildcfg
    lift --> reach1
    peep1 --> reach2
    peep2 --> var
```

Sources: [docs/how_it_works.md:20-166](), [decompile/decompiler.py:134-213]()

### Stage 1: Bytecode to Raw IR

This stage parses Panda Assembly, extracts bytecode instructions, and converts them into dayu's internal data structures. Each instruction is represented as an `NAddressCode` object.

```mermaid
flowchart LR
    pandasm["Panda Assembly\nFile (.txt)"] --> reader["PandasmReader"]
    abc["Ark Bytecode\nFile (.abc)"] --> reader
    reader --> transformer["Pandasm2RawIR"]
    transformer --> module["IRModule"]
```

Sources: [docs/how_it_works.md:20-29](), [decompile/decompiler.py:134-136]()

### Stage 2: Raw IR to LLIR

This stage builds the Control Flow Graph (CFG) and lifts Raw IR to Low-Level IR by:

1. Creating the CFG using the `BuildCFG` pass
2. Converting Raw IR instructions to standardized LLIR instructions using `RawIR2LLIR`

Each Ark bytecode instruction is lifted to one or more LLIR instructions that follow the NAC format constraints.

Sources: [docs/how_it_works.md:31-61](), [decompile/decompiler.py:137-141]()

### Stage 3: LLIR to MLIR

This stage performs constrained data flow analysis to simplify the IR while maintaining format constraints:

1. Reaching Definitions Analysis: Determines which definitions reach which program points
2. Copy Propagation (if enabled): Replaces uses of a variable with its defined value
3. DefUse Analysis: Identifies definition-use chains
4. Live Variable Analysis: Determines which variables are live at each program point
5. Dead Code Elimination (if enabled): Removes instructions whose results are never used
6. Peephole Optimization (if enabled): Matches and rewrites specific code patterns for efficiency

These passes are executed iteratively until no further changes occur (fixed point).

Sources: [docs/how_it_works.md:72-102](), [decompile/decompiler.py:142-180]()

### Stage 4: MLIR to HLIR

This stage performs unconstrained data flow analysis, allowing optimizations that may break IR format constraints:

1. Reaching Definitions Analysis
2. Copy Propagation (if enabled)
3. DefUse Analysis
4. Live Variable Analysis
5. Dead Code Elimination (if enabled)
6. Peephole Optimization (if enabled)

Unlike Stage 3, these optimizations are performed once rather than iteratively.

Sources: [docs/how_it_works.md:112-131](), [decompile/decompiler.py:181-197]()

### Stage 5: HLIR to Pseudocode

This final stage transforms the optimized HLIR into human-readable pseudocode by:

1. Variable Allocation: Renames registers to meaningful variable names
2. Property Access Prettification: Improves readability of property accesses
3. Method Call Prettification: Improves readability of method calls
4. Control Flow Structuring: Recovers high-level control flow structures (if-else, loops)

The result is human-readable pseudocode that resembles high-level programming languages.

Sources: [docs/how_it_works.md:141-177](), [decompile/decompiler.py:198-213]()

## Method Passes System

The transformation pipeline is implemented using a system of method passes that operate on IR methods.

```mermaid
classDiagram
    class MethodPass {
        <<abstract>>
        +run_on_method(IRMethod)
    }
    
    class BuildCFG {
        +run_on_method()
    }
    
    class RawIR2LLIR {
        +run_on_method()
    }
    
    class ReachingDefinitions {
        +run_on_method()
    }
    
    class CopyPropagation {
        +run_on_method()
    }
    
    class DefUseAnalysis {
        +run_on_method()
    }
    
    class LiveVariableAnalysis {
        +run_on_method()
    }
    
    class DeadCodeElimination {
        +run_on_method()
    }
    
    class PeepholeOptimization {
        +run_on_method()
    }
    
    class VariableAllocation {
        +run_on_method()
    }
    
    class PropAccessPrettify {
        +run_on_method()
    }
    
    class MethodCallPrettify {
        +run_on_method()
    }
    
    class ControlFlowStructuring {
        +run_on_method()
        +structural_analysis()
    }
    
    MethodPass <|-- BuildCFG
    MethodPass <|-- RawIR2LLIR
    MethodPass <|-- ReachingDefinitions
    MethodPass <|-- CopyPropagation
    MethodPass <|-- DefUseAnalysis
    MethodPass <|-- LiveVariableAnalysis
    MethodPass <|-- DeadCodeElimination
    MethodPass <|-- PeepholeOptimization
    MethodPass <|-- VariableAllocation
    MethodPass <|-- PropAccessPrettify
    MethodPass <|-- MethodCallPrettify
    MethodPass <|-- ControlFlowStructuring
```

Each pass implements the `run_on_method` method, which takes an `IRMethod` object and performs a specific transformation or analysis on it. The `Decompiler` class orchestrates the application of these passes in the appropriate order.

Sources: [decompile/decompiler.py:8-22](), [decompile/decompiler.py:134-213]()

## Configuration System

The decompiler is highly configurable through the `DecompilerConfig` class, which allows users to specify:

- Input files (abc_file, pandasm_file)
- Output level (RAW_IR, LOW_LEVEL_IR, MEDIUM_LEVEL_IR, HIGH_LEVEL_IR, PSEUDOCODE)
- Decompilation granularity (MODULE, CLASS, METHOD)
- Target class or method to decompile
- Which optimizations to enable and at which IR levels
- Whether to recover control flow structures
- Which control flow recovery algorithm to use
- Whether to rename variables and prettify method calls

This configuration system makes the decompiler flexible and adaptable to different use cases.

Sources: [decompile/decompiler.py:26-65]()

## Control Flow Structuring

A critical part of the decompilation process is control flow structuring, which recovers high-level control structures like if-else statements and loops from the CFG.

```mermaid
flowchart TD
    CFG["Control Flow Graph"] --> Dominators["Find Dominators"]
    Dominators --> PostOrder["Post-order Traversal"]
    PostOrder --> RegionID{"Identify Region"}
    RegionID -->|"Acyclic"| AcyclicTypes["Block, IfThen, IfThenElse"]
    RegionID -->|"Cyclic"| CyclicTypes["SelfLoop, WhileLoop, NaturalLoop"]
    AcyclicTypes --> Reduce["Reduce Region to Single Node"]
    CyclicTypes --> Reduce
    Reduce --> More{"More Regions?"}
    More -->|"Yes"| RegionID
    More -->|"No"| Final["Final Structured Code"]
    
    subgraph "Example If-Then-Else Region"
        direction TB
        B["Block B\n(conditional)"] --> C["Block C\n(if branch)"]
        B --> D["Block D\n(else branch)"]
        C --> E["Block E\n(join point)"]
        D --> E
    end
```

The control flow structuring algorithm uses structural analysis to:

1. Identify patterns in the CFG that correspond to high-level control structures
2. Replace the identified regions with single nodes containing the structured code
3. Repeat until the entire CFG is reduced to a single node

For more details on control flow structuring, see [Control Flow Structuring](#6).

Sources: [docs/how_it_works.md:141-166]()

## Summary

The dayu decompiler architecture employs a progressive transformation approach through multiple IR levels, each bringing the code closer to high-level pseudocode. The key features of this architecture include:

1. A five-stage decompilation pipeline from bytecode to pseudocode
2. A hierarchical IR system with format constraints for analysis
3. Constrained and unconstrained optimization passes
4. Control flow structuring for recovering high-level control structures
5. A flexible configuration system for customizing the decompilation process

This architecture allows for modular development, targeted optimizations, and effective recovery of high-level code structures from low-level bytecode.

Sources: [docs/how_it_works.md:3-177](), [decompile/decompiler.py:25-237]()

---

