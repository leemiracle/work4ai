<!-- source: DeepWiki mcp.deepwiki.com · repo fkie-cad/cwe_checker · page 4 IR Optimization · fetched 2026-11-16 -->

# IR Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cwe_checker_lib/src/analysis/graph/call.rs](src/cwe_checker_lib/src/analysis/graph/call.rs)
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/control_flow_propagation.rs](src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/control_flow_propagation.rs)
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/dead_variable_elim.rs](src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/dead_variable_elim.rs)
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/dead_variable_elim/fixpoint_computation.rs](src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/dead_variable_elim/fixpoint_computation.rs)
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/input_expression_propagation.rs](src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/input_expression_propagation.rs)
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/input_expression_propagation/fixpoint_computation.rs](src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/input_expression_propagation/fixpoint_computation.rs)
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/intraprocedural_dead_block_elim.rs](src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/intraprocedural_dead_block_elim.rs)
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/mod.rs](src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/mod.rs)
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/stack_pointer_alignment_substitution.rs](src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/stack_pointer_alignment_substitution.rs)
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/stack_pointer_alignment_substitution/legacy.rs](src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/stack_pointer_alignment_substitution/legacy.rs)
- [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/stack_pointer_alignment_substitution/legacy/tests.rs](src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/stack_pointer_alignment_substitution/legacy/tests.rs)

</details>



This document describes the Intermediate Representation (IR) optimization passes in cwe_checker. These passes transform the initial IR generated from P-code into a more analyzable form by removing redundancies, dead code, and simplifying expressions. For information about the IR itself, see [Intermediate Representation](#2.1).

## Purpose of IR Optimization

The optimization passes serve several important goals:

1. **Improving analysis precision** - By removing unnecessary code and simplifying expressions, the subsequent analyses can make more precise determinations
2. **Reducing complexity** - Simplifying the IR makes the program easier to analyze
3. **Normalizing code patterns** - Different compilers and architectures produce different code patterns; optimization passes help normalize these patterns

Each pass focuses on a specific transformation type, and they work together in sequence to incrementally refine the IR.

```mermaid
flowchart LR
    IR[Initial IR] --> IEP["Input Expression Propagation"]
    IEP --> TES["Trivial Expression Substitution"]
    TES --> DVE["Dead Variable Elimination"]
    DVE --> CFP["Control Flow Propagation"]
    CFP --> DBE["Dead Block Elimination"]
    DBE --> SPA["Stack Pointer Alignment Substitution"]
    SPA --> Analyses["Core Analyses"]
```

Sources: [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/mod.rs:1-23]()

## Optimization Passes Overview

The table below summarizes the key optimization passes:

| Pass Name | Purpose | Key Functionality |
|---|---|---|
| Input Expression Propagation | Propagate expressions through variable assignments | Substitutes input variables with their defining expressions |
| Trivial Expression Substitution | Simplify expressions | Replaces expressions with simpler equivalents |
| Dead Variable Elimination | Remove unnecessary variable assignments | Eliminates assignments to variables that are never read |
| Control Flow Propagation | Simplify control flow | Eliminates unnecessary branches and merges blocks |
| Dead Block Elimination | Remove unreachable code | Eliminates blocks that cannot be reached |
| Stack Pointer Alignment Substitution | Normalize stack operations | Replaces AND operations on stack pointers with SUB operations |

Sources: [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/mod.rs:1-23]()

## Input Expression Propagation

This pass propagates expressions through variable assignments, substituting input variables with the expressions that define them. 

```mermaid
flowchart TD
    subgraph "Input Expression Propagation"
        direction TB
        IEP["Initial IR"]
        SAV["Same Var Assignments Merged"]
        CFG["Compute Control Flow Graph"]
        FPC["Fixpoint Computation"]
        PEX["Propagate Expressions"]

        IEP --> SAV
        SAV --> CFG
        CFG --> FPC
        FPC --> PEX
    end

    subgraph "Example"
        direction TB
        Original["Original IR:
        x = a + b
        y = x * 2"]
        
        Propagated["After Propagation:
        x = a + b
        y = (a + b) * 2"]
        
        Original --> Propagated
    end
```

Key components:
- **Merge same variable assignments**: Consecutive assignments to the same variable are merged
- **Expression propagation**: Variables are replaced with their defining expressions
- **Complexity limit**: A maximum recursion depth prevents expressions from becoming too complex

Benefits:
- Enables more dead code elimination by making variable dependencies explicit
- Simplifies expressions for subsequent analyses

Sources: [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/input_expression_propagation.rs:1-276](), [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/input_expression_propagation/fixpoint_computation.rs:1-194]()

## Dead Variable Elimination

This pass performs a backward dataflow analysis to identify and remove assignments to variables that are not subsequently read before being overwritten.

```mermaid
flowchart TD
    subgraph "Dead Variable Elimination Process"
        direction TB
        DVE["Initial IR"]
        CFG["Compute and Reverse CFG"]
        FPC["Calculate Live Variables at Block Ends"]
        RDA["Remove Dead Assignments"]
        
        DVE --> CFG
        CFG --> FPC
        FPC --> RDA
    end
    
    subgraph "LiveVariable Analysis"
        direction TB
        ABlock["Basic Block End"]
        BVars["Vars Alive At End"]
        CDef["Process Def Backwards"]
        DKill["Kill Target If Written"]
        EGen["Generate If Read"]
        FRes["Vars Alive At Start"]
        
        ABlock --> BVars
        BVars --> CDef
        CDef --> DKill
        DKill --> EGen
        EGen --> FRes
    end
```

Characteristics:
- **Backward dataflow analysis**: Calculates variables that are "alive" at each program point
- **Physical registers handling**: All physical registers are considered alive at call sites and return sites
- **Intraprocedural analysis**: Operates within function boundaries

Example transformation:
```
Before:                          After:
x = a + b                        x = a + b
y = c - d                        y = c - d
z = x * y                        z = x * y
x = 5  // Will be removed        // Dead assignment removed
return z                         return z
```

Sources: [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/dead_variable_elim.rs:1-144](), [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/dead_variable_elim/fixpoint_computation.rs:1-468]()

## Control Flow Propagation

This pass simplifies control flow by removing redundant branches and merging basic blocks where possible.

```mermaid
flowchart TD
    subgraph "Control Flow Propagation"
        direction TB
        A["Initial CFG"]
        B["Find Retargetable Jumps"]
        C["Retarget Jumps"]
        D["Remove New Orphaned Blocks"]
        E["Simplified CFG"]
        
        A --> B
        B --> C
        C --> D
        D --> E
    end
    
    subgraph "Example Transformation"
        direction TB
        F1["if (cond) {"]
        G1["  // Code that doesn't affect cond"]
        H1["  if (cond) {"]
        I1["    doA();"]
        J1["  } else {"]
        K1["    doB();"]
        L1["  }"]
        M1["}"]
        
        F2["if (cond) {"]
        G2["  // Code that doesn't affect cond"]
        I2["  doA();"]
        J2["} else {"]
        K2["  doB();"]
        L2["}"]
        
        F1 --> G1
        G1 --> H1
        H1 --> I1
        H1 --> J1
        J1 --> K1
        K1 --> L1
        I1 --> L1
        L1 --> M1
        
        F2 --> G2
        F2 --> J2
        G2 --> I2
        J2 --> K2
        I2 --> L2
        K2 --> L2
    end
```

Key features:
- **Branch retargeting**: Identifies branches that can skip over intermediary blocks
- **Conditional propagation**: Tracks conditions that are known to be true/false at certain program points
- **Dead block elimination**: Removes blocks that become unreachable after retargeting

Sources: [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/control_flow_propagation.rs:1-815]()

## Stack Pointer Alignment Substitution

This pass specializes in handling stack pointer alignment operations, which are common in function prologues.

```mermaid
flowchart TD
    subgraph "Stack Pointer Alignment Substitution"
        direction TB
        A["Identify SP AND Operations"]
        B["Track SP Value Changes"]
        C["Calculate Alignment Offset"]
        D["Replace AND with SUB"]
        
        A --> B
        B --> C
        C --> D
    end
    
    subgraph "Example"
        E1["Initial:
        rsp = rsp - 8
        rsp = rsp & 0xFFFFFFFFFFFFFFF0  // 16-byte align"]
        
        E2["Transformed:
        rsp = rsp - 8
        rsp = rsp - 8  // Equivalent to 16-byte align"]
        
        E1 --> E2
    end
```

Features:
- **Architecture awareness**: Handles different alignment requirements for different architectures (x86-64, ARM)
- **Stack pointer tracking**: Journals changes to the stack pointer to calculate correct offsets
- **AND to SUB conversion**: Replaces logical AND operations with equivalent SUB operations

Sources: [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/stack_pointer_alignment_substitution.rs:1-53](), [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/stack_pointer_alignment_substitution/legacy.rs:1-224]()

## Implementation Architecture

The IR optimization passes follow a common architectural pattern that facilitates their integration into the cwe_checker pipeline.

```mermaid
classDiagram
    class IrPass {
        <<interface>>
        +NAME: &'static str
        +DBG_IR_FORM: debug::IrForm
        +new(construction_input)
        +run(program): Vec~LogMessage~
        +assert_postconditions(construction_input, program)
    }
    
    class InputExpressionPropagationPass {
        -MAX_RECURSION_DEPTH: u64
        +run(program)
        -merge_same_var_assignments(p)
        -insert_expressions(insertables, program)
        -extend_expression(expression, insertable_expressions)
        -propagate_input_expressions(blk, apriori_insertable_expressions)
        -merge_def_assignments_to_same_var(b)
    }
    
    class DeadVariableElimPass {
        -all_phys_registers: BTreeSet~Variable~
        +run(program)
    }
    
    class ControlFlowPropagationPass {
        +run(program)
    }
    
    class StackPointerAlignmentSubstitutionPass {
        -stack_pointer_register: Variable
        -cpu_architecture: String
        +run(program)
    }
    
    class IntraproceduralDeadBlockElimPass {
        +run(program)
    }
    
    IrPass <|-- InputExpressionPropagationPass
    IrPass <|-- DeadVariableElimPass
    IrPass <|-- ControlFlowPropagationPass
    IrPass <|-- StackPointerAlignmentSubstitutionPass
    IrPass <|-- IntraproceduralDeadBlockElimPass
```

Each optimization pass:
1. Implements the `IrPass` trait
2. Has access to the entire program's IR
3. May perform fixpoint computations using dataflow analysis
4. Returns log messages for warnings and errors

Sources: [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/mod.rs:1-23]()

## Dataflow Analysis

Many of the optimization passes use dataflow analysis to compute properties of the program. Two main approaches are used:

```mermaid
flowchart TD
    subgraph "Dataflow Analysis Types"
        direction LR
        
        subgraph "Forward Analysis"
            direction TB
            FA["Entry"]
            FB["Compute IN from predecessors"]
            FC["Transfer function on block"]
            FD["Compute OUT"]
            FE["Propagate to successors"]
            
            FA --> FB
            FB --> FC
            FC --> FD
            FD --> FE
        end
        
        subgraph "Backward Analysis"
            direction TB
            BA["Exit"]
            BB["Compute OUT from successors"]
            BC["Transfer function on block"]
            BD["Compute IN"]
            BE["Propagate to predecessors"]
            
            BA --> BB
            BB --> BC
            BC --> BD
            BD --> BE
        end
    end
```

Specific implementations:
- **Forward Analysis**: Used by Input Expression Propagation (forward propagation)
- **Backward Analysis**: Used by Dead Variable Elimination (backward liveness analysis)

Sources: [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/dead_variable_elim/fixpoint_computation.rs:1-468](), [src/cwe_checker_lib/src/intermediate_representation/project/ir_passes/input_expression_propagation/fixpoint_computation.rs:1-194]()

## Integration with Analysis Pipeline

The optimized IR is used by subsequent analyses to detect security vulnerabilities.

```mermaid
flowchart LR
    subgraph "cwe_checker Analysis Pipeline"
        direction LR
        Binary["Binary Input"] --> Ghidra["Ghidra P-code Extraction"]
        Ghidra --> IRGen["IR Generation"]
        IRGen --> IROptim["IR Optimization"]
        IROptim --> CoreAnalyses["Core Analyses"]
        CoreAnalyses --> CWECheckers["CWE Checkers"]
        CWECheckers --> Results["Results"]
    end
    
    subgraph "Optimization Impact"
        direction TB
        Opt1["Dead Code Eliminated"]
        Opt2["Expressions Simplified"]
        Opt3["Control Flow Normalized"]
        
        Ana1["More Precise Pointer Analysis"]
        Ana2["More Accurate String Analysis"]
        Ana3["Better Function Signatures"]
        
        Opt1 --> Ana1
        Opt2 --> Ana2
        Opt3 --> Ana3
    end
```

Benefits for the analysis pipeline:
- **Reduced complexity**: Simplified IR makes analysis more manageable
- **Improved precision**: Removed redundancy allows for more precise analyses
- **Normalized patterns**: Different code patterns are transformed into consistent forms

Sources: [src/cwe_checker_lib/src/analysis/graph/call.rs:1-326]()

## Conclusion

The IR optimization passes are a critical component of the cwe_checker analysis pipeline. By transforming the initial IR into a more analyzable form, they enable more precise and efficient vulnerability detection. Each pass tackles a specific aspect of optimization, and together they create a comprehensive approach to program simplification.

---

