<!-- source: DeepWiki mcp.deepwiki.com · repo EiNSTeiN-/decompiler · page 3 Transformation Systems · fetched 2026-11-16 -->

# Transformation Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/filters/controlflow.py](src/filters/controlflow.py)
- [src/propagator.py](src/propagator.py)
- [src/renamer.py](src/renamer.py)
- [src/ssa.py](src/ssa.py)
- [tests/unit/test_args.py](tests/unit/test_args.py)
- [tests/unit/test_fib.py](tests/unit/test_fib.py)
- [tests/unit/test_loops.py](tests/unit/test_loops.py)

</details>



## Purpose and Scope

The transformation systems form the core algorithmic engine of the decompiler, responsible for converting raw intermediate representation into structured, human-readable code. These systems apply a series of coordinated transformations including Static Single Assignment (SSA) form conversion, control flow reconstruction, and various optimization passes.

For details on the decompilation pipeline that orchestrates these transformations, see [Decompilation Pipeline](#2.1). For information about the underlying data structures being transformed, see [Intermediate Representation System](#2.2) and [Expression and Statement Systems](#2.3).

## Transformation Pipeline Overview

The transformation systems operate through a carefully orchestrated sequence of phases, each building upon the results of previous transformations. The process converts unstructured basic blocks into structured programming constructs while optimizing the representation for readability.

### High-Level Transformation Flow

```mermaid
flowchart TD
    Input["Raw IR Blocks"] --> SSA1["SSA Form: Registers"]
    SSA1 --> Stack["Stack Propagation"]
    Stack --> SSA2["SSA Form: Memory References"]
    SSA2 --> Calls["Call Analysis"]
    Calls --> ArgRename["Argument Renaming"]
    ArgRename --> RegPrune["Register Pruning"]
    RegPrune --> StackRename["Stack Renaming"]
    StackRename --> StackPrune["Stack Pruning"]
    StackPrune --> Propagate["Value Propagation"]
    Propagate --> LocalRename["Local Variable Renaming"]
    LocalRename --> SSARemove["SSA Form Removal"]
    SSARemove --> ControlFlow["Control Flow Reconstruction"]
    ControlFlow --> Output["Structured Code"]

    subgraph "SSA Phase"
        SSA1
        SSA2
        SSARemove
    end

    subgraph "Optimization Phase"
        Stack
        Calls
        ArgRename
        RegPrune
        StackRename
        StackPrune
        Propagate
        LocalRename
    end

    subgraph "Structure Phase"
        ControlFlow
    end
```

Sources: [src/ssa.py:356-360](), [src/filters/controlflow.py:656-662]()

## SSA Transformation System

The SSA transformation system converts the intermediate representation into Static Single Assignment form, where each variable is assigned exactly once. This transformation is essential for enabling sophisticated analysis and optimization passes.

### SSA Components and Workflow

```mermaid
flowchart TB
    subgraph "SSA Tagger System"
        Tagger["ssa_tagger_t"] --> Phase1["ssa_phase1_t"]
        Tagger --> Phase2["ssa_phase2_t"]
        Phase1 --> ExitContexts["Exit Contexts Collection"]
        Phase2 --> PhiInsertion["Phi Function Insertion"]
    end

    subgraph "SSA Context Management"
        Context["ssa_context_t"] --> LocalDef["Local Definitions"]
        Context --> RecursiveDef["Recursive Definition Lookup"]
        Context --> Assignment["Variable Assignment Tracking"]
    end

    subgraph "SSA Optimization"
        PhiProp["phi_propagator_t"] --> SinglePhi["Single-Value Phi Elimination"]
        SelfRef["ssa_self_reference_propagator"] --> SelfLoop["Self-Reference Resolution"]
        Chained["ssa_chained_phi_propagator"] --> ChainMerge["Phi Chain Merging"]
    end

    subgraph "SSA Removal"
        BackTrans["ssa_back_transformer_t"] --> LiveRange["live_range_iterator_t"]
        BackTrans --> Interference["Interference Analysis"]
        LiveRange --> CopyInsertion["Copy Statement Insertion"]
    end

    Tagger --> Context
    ExitContexts --> PhiInsertion
    PhiInsertion --> PhiProp
    PhiProp --> SelfRef
    SelfRef --> Chained
    Chained --> BackTrans
```

The `ssa_tagger_t` class coordinates the entire SSA transformation process through multiple steps:

- **Register SSA**: Converts register locations to SSA form using `tag_registers()`
- **Memory SSA**: Handles memory dereferences through `tag_derefs()` 
- **Argument SSA**: Processes function arguments via `tag_arguments()`
- **Variable SSA**: Transforms local variables using `tag_variables()`

Sources: [src/ssa.py:362-412](), [src/ssa.py:84-230](), [src/ssa.py:542-611]()

## Control Flow Reconstruction System

The control flow reconstruction system analyzes the control flow graph and rebuilds high-level programming constructs like loops and conditionals from low-level basic blocks and jumps.

### Control Flow Analysis Components

```mermaid
flowchart TB
    subgraph "Loop Detection and Reconstruction"
        LoopFinder["loop_t.find()"] --> LoopAnalysis["Loop Structure Analysis"]
        LoopAnalysis --> EntryExit["Entry/Exit Point Detection"]
        EntryExit --> LoopRecon["loop_reconstructor_t"]
        LoopRecon --> WhileLoop["while_t Construction"]
        LoopRecon --> DoWhileLoop["do_while_t Construction"]
    end

    subgraph "Conditional Detection and Reconstruction"
        CondFinder["conditional_t.find()"] --> CondAnalysis["Conditional Pattern Analysis"]
        CondAnalysis --> BranchMerge["Branch Merging"]
        BranchMerge --> CondRecon["conditional_reconstructor_t"]
        CondRecon --> IfConstruct["if_t Construction"]
    end

    subgraph "Assembly and Integration"
        Assembler["assembler_t"] --> ContainerBuild["Container Building"]
        ContainerBuild --> BlockConnect["Block Connection"]
        BlockConnect --> PrioritizeBlocks["Block Prioritization"]
    end

    subgraph "Control Flow Coordination"
        Controller["controlflow_t"] --> LoopFinder
        Controller --> CondFinder
        Controller --> Assembler
        Controller --> Reconstruct["Forward Reconstruction"]
    end

    LoopRecon --> Assembler
    CondRecon --> Assembler
```

The `controlflow_t` class orchestrates the reconstruction process:

- **Loop Detection**: The `loop_t.find()` method identifies loop patterns by analyzing control flow cycles
- **Conditional Detection**: The `conditional_t.find()` method locates if-else patterns in the control graph
- **Reconstruction**: The `reconstruct_forward()` method processes blocks from inside-out, handling loops first, then conditionals
- **Assembly**: The `assembler_t` class combines blocks into structured containers

Sources: [src/filters/controlflow.py:600-650](), [src/filters/controlflow.py:110-175](), [src/filters/controlflow.py:308-469]()

## Code Optimization System

The optimization system applies various propagation, pruning, and renaming passes to simplify and clean up the decompiled code, making it more readable and eliminating redundant operations.

### Optimization Pass Architecture

```mermaid
flowchart LR
    subgraph "Propagation Passes"
        StackProp["stack_propagator_t"] --> StackLocs["Stack Location Propagation"]
        RegProp["registers_propagator_t"] --> RegLocs["Register Propagation"]
        CallProp["call_arguments_propagator_t"] --> CallArgs["Call Argument Propagation"]
        PhiProp["phi_propagator_t"] --> PhiOpt["Phi Function Optimization"]
    end

    subgraph "Renaming Passes"
        ArgRenamer["arguments_renamer_t"] --> ArgNames["Argument Name Assignment"]
        RegArgRenamer["register_arguments_renamer_t"] --> RegArgNames["Register Argument Naming"]
        StackArgRenamer["stack_arguments_renamer_t"] --> StackArgNames["Stack Argument Naming"]
        StackVarRenamer["stack_variables_renamer_t"] --> VarNames["Local Variable Naming"]
    end

    subgraph "Pruning Operations"
        DeadCode["Dead Code Elimination"] --> UnusedDef["Unused Definition Removal"]
        Simplify["Expression Simplification"] --> ConstFold["Constant Folding"]
    end

    StackProp --> ArgRenamer
    RegProp --> RegArgRenamer
    CallProp --> StackArgRenamer
    PhiProp --> StackVarRenamer
    ArgRenamer --> DeadCode
    RegArgRenamer --> Simplify
```

### Propagator System Integration

The `propagator_t` base class provides the foundation for all propagation passes. Each specialized propagator implements `replace_with()` to determine when and how to perform replacements:

- **Stack Propagator**: Identifies stack register references and stack variables for propagation
- **Register Propagator**: Handles register location propagation outside phi functions  
- **Call Arguments Propagator**: Optimizes single-use call arguments
- **Phi Propagator**: Eliminates trivial phi functions with single values

Sources: [src/propagator.py:5-100](), [src/renamer.py:6-175]()

## Integration and Coordination

The transformation systems are tightly integrated through the decompilation pipeline, with each phase building upon previous transformations. The coordination is managed through several key mechanisms:

### Transformation State Management

```mermaid
stateDiagram-v2
    [*] --> BasicBlocks: "Raw IR Input"
    BasicBlocks --> SSARegisters: "ssa_tagger.tag_registers()"
    SSARegisters --> StackProp: "stack_propagator_t.propagate()"
    StackProp --> SSAMemory: "ssa_tagger.tag_derefs()"
    SSAMemory --> CallAnalysis: "Call processing"
    CallAnalysis --> ArgumentRename: "arguments_renamer_t.rename()"
    ArgumentRename --> Pruning: "Dead code elimination"
    Pruning --> Propagation: "Value propagation passes"
    Propagation --> LocalRename: "Variable renaming"
    LocalRename --> SSARemoval: "ssa_back_transformer_t.transform()"
    SSARemoval --> ControlFlow: "controlflow_t.reconstruct()"
    ControlFlow --> [*]: "Structured output"
```

The transformation pipeline maintains coherent state through:

- **SSA Verification**: The `ssa_tagger_t.verify()` method ensures SSA form consistency after each transformation
- **Definition-Use Chains**: All transformations preserve and update definition-use relationships
- **Container Management**: The container system maintains statement organization throughout transformations
- **Index Management**: SSA indices are carefully managed and cleaned up during transformations

Sources: [src/ssa.py:518-540](), [src/ssa.py:712-725](), [src/filters/controlflow.py:614-650]()

---

