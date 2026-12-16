<!-- source: DeepWiki mcp.deepwiki.com · repo hx1997/dayu · page 4 IR Transformation Stages · fetched 2026-11-16 -->

# IR Transformation Stages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/how_it_works.md](docs/how_it_works.md)

</details>



This page provides an overview of the different Intermediate Representation (IR) stages in the dayu decompiler and the transformations that occur between them. For information about the overall decompilation pipeline, see [Decompilation Pipeline](#2.1). For specific details about the IR system itself, see [Intermediate Representation System](#2.2).

The dayu decompiler works by progressively transforming Ark Bytecode through a series of increasingly higher-level intermediate representations, with each stage bringing the code closer to human-readable pseudocode.

## Overview of IR Transformation Stages

```mermaid
flowchart LR
    bytecode["Ark Bytecode/Panda Assembly"]
    raw["Raw IR"]
    llir["Low-Level IR (LLIR)"]
    mlir["Mid-Level IR (MLIR)"]
    hlir["High-Level IR (HLIR)"]
    pseudo["Pseudocode"]
    
    bytecode --> |"Stage 1: Parse and structure"| raw
    raw --> |"Stage 2: Build CFG, lift instructions"| llir
    llir --> |"Stage 3: Constrained optimization"| mlir
    mlir --> |"Stage 4: Unconstrained optimization"| hlir
    hlir --> |"Stage 5: Variable allocation, control flow structuring"| pseudo
```

Sources: docs/how_it_works.md:4-6, docs/how_it_works.md:20-177

## Stage 1: Bytecode to Raw IR

The first stage of the transformation process parses Panda Assembly, extracts bytecode instructions, and organizes them into dayu's internal data structures. Each bytecode instruction is represented as an `NAddressCode` object, which serves as the foundation for all subsequent analyses and transformations.

In this stage, the system:
1. Parses the bytecode or Panda Assembly input
2. Extracts individual instructions
3. Creates corresponding internal representations
4. Preserves the original sequence and structure

Raw IR closely mirrors the original bytecode, with minimal abstractions or optimizations applied.

Sources: docs/how_it_works.md:20-29

## Stage 2: Raw IR to LLIR

```mermaid
flowchart TD
    subgraph "Raw IR to LLIR"
        rawir["Raw IR instructions"] --> cfg["Build Control Flow Graph (CFG)"]
        cfg --> lift["Lift Raw IR instructions to LLIR"]
        lift --> format["Apply IR format constraints"]
    end
```

The second stage builds the Control Flow Graph (CFG) based on Raw IR and lifts the instructions to Low-Level IR (LLIR). LLIR represents bytecode operations with a standardized set of IR instructions, using the `NAddressCode` (NAC) format. This unified representation facilitates further analysis and transformation.

Key aspects of this stage:

1. **Lifting process**: Each Raw IR instruction is translated to one or more LLIR instructions through a dedicated lifter method for each Ark opcode. The lifter determines:
   - The appropriate NAC type (e.g., ASSIGN, CALL, JUMP)
   - The required arguments for each instruction

2. **NAC types**:
   - ASSIGN: assignment statements (max 3 args)
   - UNCOND_JUMP: unconditional jump statements (1 arg)
   - COND_JUMP: conditional jump statements (3 args)
   - CALL: function/method call statements (at least 1 arg)
   - RETURN: return statements (1 arg)
   - UNCOND_THROW: unconditional throw statements (1 arg)
   - COND_THROW: conditional throw statements (3 args)
   - UNKNOWN: used for "improper" IR

3. **IR format constraints**: LLIR follows strict formatting rules to ensure consistent representation and facilitate analysis:
   - Most NACs allow a maximum of three arguments (except CALL)
   - Argument order is significant and position-dependent
   - Arguments are wrapped in `PandasmInsnArgument` objects with specific types
   - Expression arguments (`ExprArg`) can contain nested expressions
   - Property accesses are treated as single arguments with reference objects
   - Reference objects are not nested

Sources: docs/how_it_works.md:31-70

## Stage 3: LLIR to MLIR

```mermaid
flowchart TD
    subgraph "LLIR to MLIR (Constrained Optimization)"
        llir["LLIR"] --> lva["Live Variable Analysis (LVA)"]
        lva --> dce["Dead Code Elimination (DCE)"]
        dce --> po["Peephole Optimization (PO)"]
        po --> check{"Changes made?"}
        check -->|"Yes"| lva
        check -->|"No"| mlir["MLIR"]
    end
```

The third stage transforms LLIR into Mid-Level IR (MLIR) through constrained data flow analysis and optimization. "Constrained" here means that the optimizations carefully maintain the IR format constraints established in Stage 2, ensuring the output can be used as input to other analyses.

Key optimization passes in this stage:

1. **Live Variable Analysis (LVA)**:
   - Determines which variables are "live" (still needed) after each program point
   - Identifies variables that are no longer used (dead variables)

2. **Dead Code Elimination (DCE)**:
   - Removes instructions whose results are never used
   - Eliminates redundant or overwritten assignments
   - Relies on LVA to identify candidates for removal

3. **Peephole Optimization (PO)**:
   - Identifies and rewrites specific instruction patterns with more concise equivalents
   - Eliminates redundant assignments like `a = b` followed by `b = a`

These optimizations are applied iteratively until no further changes occur, gradually simplifying the IR while preserving its semantic meaning.

Sources: docs/how_it_works.md:72-110

## Stage 4: MLIR to HLIR

```mermaid
flowchart TD
    subgraph "MLIR to HLIR (Unconstrained Optimization)"
        mlir["MLIR"] --> cp["Copy Propagation (CP)"]
        cp --> dce["Dead Code Elimination (DCE)"]
        dce --> po["Peephole Optimization (PO)"]
        po --> hlir["HLIR"]
    end
```

The fourth stage transforms MLIR into High-Level IR (HLIR) through unconstrained data flow analysis. Unlike Stage 3, this stage may break some IR format constraints, as the output is prioritized for readability rather than being used as input for additional IR-level analyses.

The primary optimization in this stage is:

1. **Copy Propagation (CP)**:
   - Replaces variable uses with their defined values
   - For example, transforms:
     ```
     v1 = acc
     acc = v1 + 1
     ```
     into:
     ```
     v1 = acc
     acc = acc + 1
     ```
   - Often creates opportunities for subsequent DCE

2. **Dead Code Elimination (DCE)**:
   - Follows Copy Propagation to remove now-redundant assignments
   - Further simplifies the IR structure

3. **Unconstrained Peephole Optimization**:
   - Similar to Stage 3, but without the constraint preservation requirements
   - Can perform more aggressive pattern-based optimizations

The result of this stage is HLIR, which is significantly closer to high-level code than previous representations, though still lacking structured control flow.

Sources: docs/how_it_works.md:112-139

## Stage 5: HLIR to Pseudocode

```mermaid
flowchart TD
    subgraph "HLIR to Pseudocode"
        hlir["HLIR"] --> varalloc["Variable Allocation"]
        varalloc --> sa["Structural Analysis"]
        sa --> match["Match Control Flow Patterns"]
        match --> reduce["Reduce Regions"]
        reduce --> check{"Single Region?"}
        check -->|"No"| match
        check -->|"Yes"| pretty["Code Prettification"]
        pretty --> pseudo["Pseudocode"]
    end
```

The final transformation stage converts HLIR to human-readable pseudocode. This stage focuses on two major aspects:

1. **Variable Allocation**:
   - Renames register references to meaningful variable names
   - Makes the code more readable for humans

2. **Control Flow Structuring**:
   - Recovers high-level control flow structures (if-else, loops) from the CFG
   - Uses structural analysis to identify patterns in the graph
   - Supports various region types:
     - Acyclic regions: sequential blocks, if-then, if-else-then
     - Cyclic regions: self loops, while loops, natural loops
   - Process:
     1. Match patterns in the CFG to identify regions
     2. Rewrite the matched region with appropriate control flow constructs
     3. Reduce (merge) the region into a single block
     4. Repeat until the entire function is reduced to a single block

3. **Code Prettification**:
   - Improves readability with consistent formatting
   - Simplifies common patterns for better human comprehension

The output of this stage is the final pseudocode, which aims to be as close as possible to what a human programmer might have written.

Sources: docs/how_it_works.md:141-177

## IR Transformation Components and Relationships

```mermaid
classDiagram
    class IRMethod {
        +blocks: List~IRBlock~
        +transform()
    }
    
    class IRBlock {
        +insns: List~NAddressCode~
        +predecessors: List~IRBlock~
        +successors: List~IRBlock~
    }
    
    class NAddressCode {
        +type: Enum
        +args: List~Argument~
    }
    
    class MethodPass {
        <<abstract>>
        +run_on_method(IRMethod)
    }
    
    class CopyPropagation {
        +run_on_method(IRMethod)
    }
    
    class DeadCodeElimination {
        +run_on_method(IRMethod)
    }
    
    class LiveVarAnalysis {
        +run_on_method(IRMethod)
    }
    
    class PeepholeOptimization {
        +run_on_method(IRMethod)
    }
    
    class ControlFlowStructuring {
        +run_on_method(IRMethod)
        +structural_analysis()
    }
    
    class VariableAllocation {
        +run_on_method(IRMethod)
    }
    
    IRMethod "1" --> "*" IRBlock: contains
    IRBlock "1" --> "*" NAddressCode: contains
    
    MethodPass <|-- CopyPropagation
    MethodPass <|-- DeadCodeElimination
    MethodPass <|-- LiveVarAnalysis
    MethodPass <|-- PeepholeOptimization
    MethodPass <|-- ControlFlowStructuring
    MethodPass <|-- VariableAllocation
    
    MethodPass --> IRMethod: operates on
```

Sources: docs/how_it_works.md:37-47, docs/how_it_works.md:72-177

## Example Transformation

To illustrate the IR transformation process, consider how a simple TypeScript function evolves through each stage:

```typescript
function foo() {
    let i = 0
    for (i = 0; i < 5; i++) {
      hilog.info(0x0, 'hello', `world${i}`)
    }
    return i
}
```

| IR Stage | Characteristics |
|----------|-----------------|
| Raw IR | Direct representation of bytecode instructions with minimal structuring |
| LLIR | Standardized NAC format with explicit control flow jumps and conditional branches |
| MLIR | Simplified code with redundant instructions removed through constrained optimization |
| HLIR | Further optimized code through copy propagation and unconstrained optimization |
| Pseudocode | Structured control flow with readable variable names and high-level constructs |

The progressive transformation through these stages gradually turns low-level bytecode into human-readable code, with each stage bringing the representation closer to the original source code.

Sources: docs/how_it_works.md:8-177

## Relationship to Other Decompiler Components

The IR transformation stages form the core of the dayu decompilation pipeline, but they interact with several other key components:

```mermaid
flowchart TD
    abcread["AbcReader"] --> rawir["Raw IR"]
    pandasmread["PandasmReader"] --> rawir
    
    rawir --> llir["LLIR"]
    llir --> mlir["MLIR"]
    mlir --> hlir["HLIR"]
    hlir --> pseudo["Pseudocode"]
    
    config["DecompilerConfig"] --> |"controls"| trans["Transformation Process"]
    trans --> rawir
    trans --> llir
    trans --> mlir
    trans --> hlir
    trans --> pseudo
    
    lifters["InsnLifters"] --> |"used in"| rawir
    lifters --> |"used in"| llir
    
    analysis["Data Flow Analysis"] --> |"applied in"| llir
    analysis --> |"applied in"| mlir
    analysis --> |"applied in"| hlir
    
    cfg["Control Flow Graph"] --> |"built in"| llir
    cfg --> |"structured in"| hlir
```

Sources: docs/how_it_works.md:4-177

For more information on specific aspects of the IR transformation process, see:
- [Raw IR to LLIR](#4.1)
- [LLIR to MLIR](#4.2)
- [MLIR to HLIR](#4.3)
- [HLIR to Pseudocode](#4.4)
- [Data Flow Analysis](#5.1)
- [Control Flow Structuring](#6)

---

