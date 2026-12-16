<!-- source: DeepWiki mcp.deepwiki.com · repo hx1997/dayu · page 5 Optimization Passes · fetched 2026-11-16 -->

# Optimization Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompile/decompiler.py](decompile/decompiler.py)
- [docs/how_it_works.md](docs/how_it_works.md)

</details>



This page documents the optimization techniques employed by the dayu decompiler to transform bytecode into readable pseudocode. Optimization passes are critical components that simplify the intermediate representation (IR) and improve the quality of the generated code. For information about the overall decompilation pipeline, see [Decompilation Pipeline](#2.1).

## Overview

Optimization passes in dayu operate across multiple stages of the decompilation process. They are applied primarily during the transitions from LLIR to MLIR and from MLIR to HLIR, with different constraints in each stage.

```mermaid
flowchart TB
    subgraph "Decompilation Pipeline"
        direction LR
        bytecode["Ark Bytecode"] --> rawir["Raw IR"]
        rawir --> llir["Low-Level IR"]
        llir --> mlir["Mid-Level IR"]
        mlir --> hlir["High-Level IR"]
        hlir --> pseudocode["Pseudocode"]
        
        style llir fill:#f9f9f9,stroke:#333
        style mlir fill:#f9f9f9,stroke:#333
        style hlir fill:#f9f9f9,stroke:#333
    end
    
    subgraph "Optimization Phases"
        direction TB
        constrained["Constrained Optimization"] --> unconstrained["Unconstrained Optimization"]
        unconstrained --> prettification["Code Prettification"]
    end
    
    llir -.-> constrained
    constrained -.-> mlir
    mlir -.-> unconstrained
    unconstrained -.-> hlir
    hlir -.-> prettification
    prettification -.-> pseudocode
```

Title: Optimization Passes in the Decompilation Pipeline

Sources: [docs/how_it_works.md:72-102](), [decompile/decompiler.py:142-196]()

## Constrained vs. Unconstrained Optimization

Dayu employs two distinct optimization approaches:

1. **Constrained Optimization**: Applied during LLIR to MLIR transformation, these optimizations preserve the IR format constraints to ensure the output can be further analyzed by other passes.

2. **Unconstrained Optimization**: Applied during MLIR to HLIR transformation, these optimizations may break IR format constraints to produce more readable code, but the output cannot be fed back to constrained analysis passes.

```mermaid
classDiagram
    class OptimizationPass {
        <<abstract>>
        +run_on_method(method: IRMethod)
    }
    
    class ConstrainedPass {
        +constrained: true
        +preserve_ir_format()
    }
    
    class UnconstrainedPass {
        +constrained: false
        +prioritize_readability()
    }
    
    OptimizationPass <|-- ConstrainedPass
    OptimizationPass <|-- UnconstrainedPass
    
    ConstrainedPass <|-- "CopyPropagation(constrained=true)"
    ConstrainedPass <|-- "PeepholeOptimization(constrained=true)"
    
    UnconstrainedPass <|-- "CopyPropagation(constrained=false)"
    UnconstrainedPass <|-- "PeepholeOptimization(constrained=false)"
```

Title: Constrained vs. Unconstrained Optimization Class Hierarchy

Sources: [docs/how_it_works.md:50-62](), [decompile/decompiler.py:154-165](), [decompile/decompiler.py:185-196]()

## Data Flow Analysis Techniques

Data flow analysis forms the foundation for many optimization passes. Dayu implements several key data flow analysis techniques:

### Reaching Definitions

Reaching Definitions analysis determines which variable definitions (assignments) reach a given program point. This information is critical for Copy Propagation and other optimizations.

### Live Variable Analysis

Live Variable Analysis identifies which variables are "live" (will be used in the future) at each program point, allowing Dead Code Elimination to remove assignments to variables that are never used.

### Def-Use Analysis

Def-Use Analysis builds chains of variable definitions and their uses, establishing relationships between where variables are defined and where they're used.

```mermaid
flowchart LR
    subgraph "Data Flow Analysis Pipeline"
        direction TB
        ReachDef["ReachingDefinitions"] --> CopyProp["CopyPropagation"]
        CopyProp --> DefUse["DefUseAnalysis"]
        DefUse --> LiveVar["LiveVariableAnalysis"]
        LiveVar --> DeadCode["DeadCodeElimination"]
        DeadCode --> Peephole["PeepholeOptimization"]
    end
```

Title: Data Flow Analysis Pipeline

Sources: [decompile/decompiler.py:152-165](), [docs/how_it_works.md:179-196]()

## Core Optimization Passes

### Copy Propagation

Copy Propagation replaces uses of a variable with its defined value, simplifying the code. For example:

```
v1 = acc
acc = v1 + 1
```

After Copy Propagation:

```
v1 = acc
acc = acc + 1
```

The first assignment may then be eliminated by Dead Code Elimination if `v1` is not used elsewhere.

### Dead Code Elimination

Dead Code Elimination (DCE) removes instructions whose results are never used, based on Live Variable Analysis. This reduces code size and improves readability.

Example of dead code:
```
v1 = acc
v2 = acc
v1 = v3
```

DCE will remove the first statement since `v1` is reassigned before being used.

### Peephole Optimization

Peephole Optimization identifies and rewrites local patterns in the code that can be simplified. It looks at small "peepholes" of code and applies pattern-matching transformations.

Example pattern:
```
a = b
b = a
```

After Peephole Optimization:
```
a = b
```

```mermaid
classDiagram
    class MethodPass {
        <<abstract>>
        +run_on_method(method: IRMethod)
    }
    
    class CopyPropagation {
        +in_r: dict
        +constrained: bool
        +run_on_method(method)
    }
    
    class DeadCodeElimination {
        +out_l: dict
        +run_on_method(method)
    }
    
    class PeepholeOptimization {
        +out_l: dict
        +constrained: bool
        +run_on_method(method)
    }
    
    MethodPass <|-- CopyPropagation
    MethodPass <|-- DeadCodeElimination
    MethodPass <|-- PeepholeOptimization
```

Title: Core Optimization Pass Classes

Sources: [decompile/decompiler.py:12-22](), [docs/how_it_works.md:115-128]()

## Optimization Execution Pipeline

The optimization passes are applied in specific sequences and potentially repeated until a fixed point is reached (no further changes). This ensures the most thorough optimization possible.

```mermaid
flowchart TD
    Start["Start LLIR to MLIR/MLIR to HLIR"] --> ReachDef["Run ReachingDefinitions"]
    ReachDef --> CopyProp{"Is CopyPropagation\nenabled for this level?"}
    CopyProp -->|Yes| RunCopyProp["Run CopyPropagation"]
    CopyProp -->|No| DefUse["Run DefUseAnalysis"]
    RunCopyProp --> DefUse
    DefUse --> LiveVar["Run LiveVariableAnalysis"]
    LiveVar --> DeadCode{"Is DeadCodeElimination\nenabled for this level?"}
    DeadCode -->|Yes| RunDeadCode["Run DeadCodeElimination"]
    DeadCode -->|No| UpdateDU["Update DefUse and LiveVar"]
    RunDeadCode --> UpdateDU
    UpdateDU --> Peephole{"Is PeepholeOptimization\nenabled for this level?"}
    Peephole -->|Yes| RunPeephole["Run PeepholeOptimization"]
    Peephole -->|No| CheckChange{"For LLIR to MLIR:\nDid method change?"}
    RunPeephole --> CheckChange
    CheckChange -->|Yes| Start
    CheckChange -->|No| End["End Optimization"]
```

Title: Optimization Pass Execution Flow

Sources: [decompile/decompiler.py:142-196]()

### LLIR to MLIR (Constrained) Pipeline

The LLIR to MLIR transformation applies constrained optimization passes iteratively until either:
1. A fixed point is reached (no further changes)
2. The maximum number of iterations is reached (configurable)

This phase carefully preserves IR format constraints to ensure the output can be used for subsequent analysis passes.

### MLIR to HLIR (Unconstrained) Pipeline

The MLIR to HLIR transformation applies similar optimization passes but without the constraints of preserving IR format. This allows for more aggressive optimizations focused on improving code readability rather than maintaining analyzable IR.

## Code Prettification Passes

After the core optimizations, several prettification passes are applied to improve the readability of the final pseudocode:

### Variable Allocation

Renames registers (e.g., `v0`, `v1`) to more meaningful variable names (e.g., `var1`, `var2`) to improve code readability.

### Property Access Prettification

Transforms property access operations into a more natural syntax:
```
// Before
v0 = v1["propertyName"]

// After
v0 = v1.propertyName
```

### Method Call Prettification

Transforms method calls into a more natural syntax:
```
// Before
v0 = call v1["methodName"](arg1, arg2)

// After
v0 = v1.methodName(arg1, arg2)
```

```mermaid
flowchart LR
    HLIR["High-Level IR"] --> VarAlloc["VariableAllocation"]
    VarAlloc --> PropAccess["PropAccessPrettify"]
    PropAccess --> MethodCall["MethodCallPrettify"]
    MethodCall --> ControlFlow["ControlFlowStructuring"]
    ControlFlow --> Pseudocode["Pseudocode"]
```

Title: Code Prettification Pipeline

Sources: [decompile/decompiler.py:198-212]()

## Configuration Options

The optimization passes in dayu are highly configurable through the `DecompilerConfig` class. Users can specify:

1. Which levels (MLIR/HLIR) each optimization pass should be enabled for
2. Maximum number of iterations for the LLIR to MLIR optimization loop
3. Additional custom passes to be applied

The following table summarizes the key configuration options for optimization passes:

| Configuration Option | Description | Default |
|----------------------|-------------|---------|
| `copy_propagation_enabled_levels` | IR levels to enable Copy Propagation | `[MLIR, HLIR]` |
| `dead_code_elimination_enabled_levels` | IR levels to enable Dead Code Elimination | `[MLIR, HLIR]` |
| `peephole_optimization_enabled_levels` | IR levels to enable Peephole Optimization | `[MLIR, HLIR]` |
| `max_no_mlir_passes_iterations` | Maximum iterations for LLIR to MLIR optimization | `-1` (unlimited) |
| `extra_mlir_passes` | Additional passes for MLIR transformation | `[]` |
| `prettify_method_calls` | Enable Method Call Prettification | `True` |
| `rename_variables` | Enable Variable Allocation | `True` |

Sources: [decompile/decompiler.py:53-64](), [decompile/decompiler.py:147-179]()

## Example: Optimization in Action

To illustrate how these optimization passes transform code, consider this simple example from the documentation:

Original code after LLIR creation:
```
v1 = acc
v2 = acc
v1 = v3
```

After Copy Propagation, no changes (there are no uses of copies to propagate).

After Dead Code Elimination:
```
v2 = acc
v1 = v3
```
(The first assignment to `v1` is removed since it's overwritten without being used)

After Peephole Optimization, no further changes.

Through these passes, the code is simplified and redundant operations are removed, making the final output more readable.

Sources: [docs/how_it_works.md:79-102]()

## Performance Considerations

The optimization passes, particularly data flow analysis, can be computationally expensive. Some considerations:

1. Copy Propagation is the most expensive, which is why it's configurable and can be enabled/disabled at different IR levels
2. Fixed-point iterations in LLIR to MLIR can be limited with `max_no_mlir_passes_iterations`
3. Data flow analyses are interdependent - results from one analysis (e.g., Live Variable Analysis) feed into another (e.g., Dead Code Elimination)

To improve performance for large methods, consider limiting the number of optimization iterations or disabling certain passes for specific IR levels.

Sources: [decompile/decompiler.py:147-179]()

---

