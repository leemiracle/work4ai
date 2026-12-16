<!-- source: DeepWiki mcp.deepwiki.com · repo hx1997/dayu · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh_simp.md](README_zh_simp.md)
- [docs/how_it_works.md](docs/how_it_works.md)

</details>



This page provides an introduction to dayu, a decompiler for Ark Bytecode files (.abc) used in Open/HarmonyOS applications. It explains the system's purpose, architecture, and key components to help users and developers understand how dayu transforms bytecode into human-readable pseudocode.

For specific information about installation and setup, see [Getting Started](#1.1). For examples of using the decompiler, see [Usage Examples](#1.2).

## Purpose and Scope

dayu is designed to decompile Ark Bytecode into human-readable pseudocode through a series of progressive intermediate representation (IR) transformations. The system focuses specifically on making application bytecode written for the Ark runtime comprehensible to human readers, allowing for analysis and understanding of HarmonyOS applications without access to source code.

The name "dayu" refers to Yu the Great from Chinese mythology, drawing a parallel with Noah's Ark (symbolizing Ark bytecode), as both represent forms of salvation or protection.

Sources: [README.md:3-6]()

## Decompilation Pipeline

**Diagram: Transformation Pipeline from Bytecode to Pseudocode**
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

1. **Bytecode to Raw IR**: Parses Panda Assembly, extracts bytecode instructions, and creates internal representations (`NAddressCode` objects)
2. **Raw IR to LLIR**: Builds the Control Flow Graph (CFG) and lifts Raw IR to standardized Low-Level IR
3. **LLIR to MLIR**: Applies constrained data flow optimizations to produce Mid-Level IR
4. **MLIR to HLIR**: Applies unconstrained optimizations to enhance readability
5. **HLIR to Pseudocode**: Recovers control flow structures and allocates variables

Sources: [docs/how_it_works.md:4-6](), [docs/how_it_works.md:20-22](), [docs/how_it_works.md:31-35](), [docs/how_it_works.md:72-74](), [docs/how_it_works.md:112-114](), [docs/how_it_works.md:142-144]()

## Core Components and Architecture

**Diagram: Key Components of the dayu Decompiler**
```mermaid
classDiagram
    class Decompiler {
        +decompile()
        +print_code()
        +write_cfg_to_file()
    }
    
    class DecompilerConfig {
        +abc_file
        +pandasm_file
        +output_level
        +granularity
        +recover_control_flow_structures
    }
    
    class AbcReader {
        +from_file()
    }
    
    class PandasmReader {
        +from_file()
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
    
    class DataFlowAnalysisPasses {
        +ReachingDefinitions
        +CopyPropagation
        +LiveVariableAnalysis
        +DeadCodeElimination
    }
    
    class ControlFlowStructuring {
        +run_on_method()
        +structural_analysis()
    }
    
    Decompiler --> DecompilerConfig : uses
    Decompiler --> AbcReader : uses
    Decompiler --> PandasmReader : uses
    Decompiler --> IRMethod : transforms
    IRMethod --> IRBlock : contains
    IRBlock --> NAddressCode : contains
    MethodPass --> IRMethod : operates on
    Decompiler --> MethodPass : applies
    MethodPass <|-- DataFlowAnalysisPasses : includes
    MethodPass <|-- ControlFlowStructuring : includes
```

The core components of dayu include:

- **Decompiler**: Orchestrates the decompilation process, managing the progression through IR stages
- **DecompilerConfig**: Configures decompilation parameters like output level and granularity
- **AbcReader & PandasmReader**: Parse input Ark Bytecode and Assembly files
- **IRMethod & IRBlock**: Represent code structure with control flow information
- **NAddressCode**: Represents individual instructions with different types:
  - ASSIGN, UNCOND_JUMP, COND_JUMP, CALL, RETURN, UNCOND_THROW, COND_THROW, UNKNOWN
- **MethodPass**: Base class for optimization and transformation passes

Sources: [docs/how_it_works.md:38-46](), [README.md:41-70]()

## IR Transformation Stages with Optimization Passes

**Diagram: IR Transformation Stages and Optimization Passes**
```mermaid
flowchart TD
    rawir["Raw IR"] -->|"BuildCFG"| cfg["Control Flow Graph"]
    cfg -->|"RawIR2LLIR"| llir["Low-Level IR"]
    
    subgraph "LLIR to MLIR (Constrained Optimization)"
        llir --> ReachDef["ReachingDefinitions"]
        ReachDef --> LiveVar["LiveVariableAnalysis"]
        LiveVar --> DeadCode["DeadCodeElimination"]
        DeadCode --> Peephole["PeepholeOptimization"]
        Peephole -->|"Iterate until fixed point"| mlir["Mid-Level IR"]
    end
    
    subgraph "MLIR to HLIR (Unconstrained Optimization)"
        mlir --> CopyProp["CopyPropagation"]
        CopyProp --> DefUse["DefUseAnalysis"]
        DefUse --> LiveVar2["LiveVariableAnalysis"]
        LiveVar2 --> DeadCode2["DeadCodeElimination"]
        DeadCode2 --> Peephole2["PeepholeOptimization"]
        Peephole2 --> hlir["High-Level IR"]
    end
    
    subgraph "HLIR to Pseudocode"
        hlir --> VarAlloc["VariableAllocation"]
        VarAlloc --> PropAccess["PropAccessPrettify"]
        PropAccess --> MethodCall["MethodCallPrettify"]
        MethodCall --> ControlFlow["ControlFlowStructuring"]
        ControlFlow --> pseudocode["Pseudocode"]
    end
```

The IR transformation involves several optimization passes:

- **Constrained Optimizations** preserve IR format constraints to ensure continued analysis:
  - **Live Variable Analysis**: Identifies which variables are "live" at program points
  - **Dead Code Elimination**: Removes code with no effect on program output
  - **Peephole Optimization**: Optimizes small instruction sequences

- **Unconstrained Optimizations** focus on readability:
  - **Copy Propagation**: Replaces variables with their defined values
  - **Definition-Use Analysis**: Maps where values are defined and used

- **Final Transformation** steps produce the pseudocode:
  - **Variable Allocation**: Converts registers to named variables
  - **Property Access Prettification**: Makes property accesses more readable
  - **Method Call Prettification**: Makes method calls more readable
  - **Control Flow Structuring**: Recovers high-level control structures

Sources: [docs/how_it_works.md:72-102](), [docs/how_it_works.md:112-132](), [docs/how_it_works.md:142-167]()

## User Interfaces and Entry Points

**Diagram: User Interfaces for dayu**
```mermaid
flowchart LR
    subgraph "Command Line Interface"
        cli["main.py"] --> args{Arguments}
        args -->|"--print-classes"| printClasses["List Classes"]
        args -->|"--print-methods-in-class"| printMethods["List Methods"]
        args -->|"--decompile-module"| decompModule["Decompile Module"]
        args -->|"--decompile-class"| decompClass["Decompile Class"]
        args -->|"--decompile-method"| decompMethod["Decompile Method"]
        args -->|"--view-cfg"| viewCFG["View CFG"]
        args -->|"--output-level"| outputLevel["Set Output Level"]
    end
    
    subgraph "Python API"
        abcReader["AbcReader.from_file()"]
        pandasmReader["PandasmReader.from_file()"]
        config["DecompilerConfig"]
        decompiler["Decompiler"]
        decompile["decompiler.decompile()"]
        printCode["decompiler.print_code()"]
        writeCFG["decompiler.write_cfg_to_file()"]
        
        abcReader --> config
        pandasmReader --> config
        config --> decompiler
        decompiler --> decompile
        decompiler --> printCode
        decompiler --> writeCFG
    end
    
    CLI --> decompiler
    API --> decompiler
    
    subgraph "Decompiler Core"
        decompiler
    end
```

dayu provides two primary interfaces:

1. **Command Line Interface**: Invoked through `main.py` with options to:
   - List classes and methods
   - Decompile at module, class, or method granularity
   - View control flow graphs
   - Set output levels (LLIR, MLIR, HLIR, pseudocode)

2. **Python API**: Used programmatically with:
   - `AbcReader` and `PandasmReader` to load input files
   - `DecompilerConfig` to configure decompilation parameters
   - `Decompiler` class to perform decompilation and output results

Sources: [README.md:14-36](), [README.md:41-70]()

## Control Flow Structuring

**Diagram: Control Flow Structuring Process**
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
```

Control flow structuring is a key feature of dayu that recovers high-level control constructs (if-else statements, loops) from the low-level control flow graph. The process:

1. Identifies dominators in the control flow graph
2. Traverses the graph in post-order
3. Identifies regions that match known control structures
4. Reduces regions to single nodes
5. Repeats until the entire graph is reduced to a single node

The recognized constructs include:
- **Acyclic**: Sequential blocks, if-then, if-else-then
- **Cyclic**: Self loops, while loops, natural loops

Sources: [docs/how_it_works.md:142-165]()

## Limitations and Known Issues

dayu has several limitations in its current implementation:

| Limitation | Description |
|------------|-------------|
| Performance | Slow processing, especially in Panda Assembly parsing and copy propagation |
| Instruction Coverage | Limited coverage of the Ark Bytecode instruction set |
| Control Flow Recovery | Loop and conditional structures are not recovered in some cases |
| Exception Handling | No support for try-catch structures |
| Type Analysis | Lacks type analysis (important for ArkTS/TypeScript) |

Beyond these technical limitations, dayu is described as a "toy project" with limited maintenance guarantees.

Sources: [README.md:8-8](), [README.md:134-140](), [README.md:155-159]()

## Summary

dayu provides a way to analyze and understand Ark Bytecode through decompilation to pseudocode. It employs a sophisticated pipeline of progressive transformations between different levels of IR, with optimization passes at each stage. While it has limitations, it offers valuable insights into HarmonyOS applications by making their bytecode more comprehensible.

Sources: [docs/how_it_works.md:4-6](), [README.md:3-6]()

---

