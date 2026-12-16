<!-- source: DeepWiki mcp.deepwiki.com · repo NaC-L/Mergen · page 4 Control Flow and Optimization · fetched 2026-11-16 -->

# Control Flow and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lifter/analysis/CustomPasses.hpp](lifter/analysis/CustomPasses.hpp)
- [lifter/core/MergenPB.hpp](lifter/core/MergenPB.hpp)

</details>



The Control Flow and Optimization system in Mergen handles two critical aspects of binary lifting: resolving control flow decisions during lifting and optimizing the generated LLVM IR. This system consists of the `PathSolver` component for control flow analysis and a suite of custom LLVM optimization passes designed specifically for binary lifting patterns.

During lifting, the `PathSolver` analyzes branch targets and resolves control flow by computing possible destination addresses using constraint solving and symbolic analysis. After lifting completes, custom optimization passes transform the raw LLVM IR into efficient code by promoting memory accesses, folding constants, and simplifying stack operations.

For details on how the memory system interacts with these components, see [Memory Management System](#3). For information about the core instruction lifting process, see [Core Lifting System](#2).

## System Architecture

The control flow and optimization system operates in two distinct phases: control flow resolution during lifting and IR optimization after lifting.

**System Architecture Diagram**

```mermaid
graph TB
    subgraph "Control Flow Phase (PathSolver.ipp)"
        LIFT["lifterClass::lift"]
        BRANCH["Branch/Jump Instruction"]
        PS["PathSolver::solvePath"]
        COMP["computePossibleValues"]
        CONST["getConstraintVal"]
        
        LIFT --> BRANCH
        BRANCH --> PS
        PS --> COMP
        PS --> CONST
        COMP --> BBINFO["BBInfo Management"]
        BBINFO --> BACKUP["branch_backup"]
    end
    
    subgraph "Optimization Phase (MergenPB.hpp)"
        RAW["output_no_opts.ll"]
        RUN["run_opts()"]
        
        subgraph "CustomPasses.hpp"
            PSTACK["PromotePseudoStackPass"]
            GEPLOAD["GEPLoadPass"]
            PMEM["PromotePseudoMemory"]
            RESIZE["ResizeAllocatedStackPass"]
            TRUNC["ReplaceTruncWithLoadPass"]
        end
        
        LLVMOPT["LLVM O1/O2 Pipelines"]
        OPT["output.ll"]
    end
    
    BACKUP --> RAW
    RAW --> RUN
    RUN --> LLVMOPT
    RUN --> PSTACK
    RUN --> GEPLOAD
    RUN --> PMEM
    RUN --> RESIZE
    RUN --> TRUNC
    PSTACK --> OPT
    GEPLOAD --> OPT
    PMEM --> OPT
    RESIZE --> OPT
    TRUNC --> OPT
    LLVMOPT --> OPT
```

Sources: [lifter/core/MergenPB.hpp:21-104](), [lifter/analysis/CustomPasses.hpp:95-391]()

## Control Flow Resolution

During the lifting process, when a branch or jump instruction is encountered, the `PathSolver` analyzes the branch target to determine where execution may continue. This involves constraint solving and symbolic analysis to compute all possible destination addresses.

### Path Resolution Process

The `solvePath()` function is the entry point for resolving control flow. It attempts to determine if a target operand (often a register or memory location) resolves to a constant or a set of possible basic block addresses.

**Path Resolution Flow Diagram**

```mermaid
graph TD
    BRANCH["Branch/Jump Instruction"]
    SOLVE["PathSolver::solvePath"]
    
    BRANCH --> SOLVE
    
    SOLVE --> CHECK1{"Is target<br/>ConstantInt?"}
    CHECK1 -->|Yes| DIRECT["Create direct branch"]
    CHECK1 -->|No| TRY_SOLVE
    
    TRY_SOLVE["getConstraintVal"]
    TRY_SOLVE --> CHECK2{"Constraint<br/>solved?"}
    CHECK2 -->|Yes| DIRECT
    CHECK2 -->|No| COMPUTE
    
    COMPUTE["computePossibleValues"]
    COMPUTE --> CHECK3{"How many<br/>values?"}
    
    CHECK3 -->|1| SINGLE["Single target:<br/>CreateBr"]
    CHECK3 -->|2| COND["Conditional branch:<br/>CreateCondBr<br/>branch_backup"]
    CHECK3 -->|">2"| ERROR["UNREACHABLE"]
```

The PathSolver handles three main cases:

| Case | Target Type | Action |
|------|-------------|--------|
| **Constant** | `ConstantInt` | Direct branch to fixed address. |
| **Single Value** | One possible value from symbolic analysis | Direct branch to computed address. |
| **Two Values** | Binary choice (e.g., `jnz`) | Conditional branch with state backup via `branch_backup`. |
| **Multiple Values** | More than two targets | Currently triggers `llvm_unreachable`. |

For details, see [PathSolver](#4.1).

## Optimization Pipeline

After lifting completes, the `run_opts()` function in `MergenPB.hpp` orchestrates the transformation of raw LLVM IR into clean, optimized code. This process uses a fixpoint loop that interleaves standard LLVM passes with custom Mergen passes.

### Iterative Optimization (O1 Level)
The pipeline first runs a loop that applies LLVM `O1` optimizations alongside:
*   `GEPLoadPass`: Folds loads from concrete binary addresses into constants.
*   `ReplaceTruncWithLoadPass`: Optimizes `load` + `trunc` patterns.
*   `PromotePseudoStackPass`: Identifies stack-relative GEPs and promotes them to dedicated stack allocations.
*   `PromotePseudoMemory`: Converts pseudo-memory GEPs to standard pointer arithmetic.

The loop continues as long as the instruction count changes, ensuring all constant propagation opportunities are exhausted.

### Final Optimization (O2 Level)
Once the fixpoint is reached, a final `O2` pipeline is executed to perform more aggressive global optimizations. Post-optimization passes like `SwitchNormalizationPass` and `DeadArgumentEliminationPass` are applied to clean up the function signatures and control flow structures.

For details, see [Custom LLVM Passes](#4.2) and [IR Generation and Caching](#4.3).

Sources: [lifter/core/MergenPB.hpp:49-104]()

## Custom Optimization Passes Overview

Mergen implements several custom LLVM passes targeting patterns specific to lifted binary code. These passes bridge the gap between the flat memory model used during lifting and the structured memory model LLVM expects.

| Pass | Purpose | Key Logic |
|------|---------|-----------|
| `PromotePseudoStackPass` | Segregates stack memory from global memory. | Rewrites GEPs with offsets within `stackLower` and `stackUpper` to use a local stack `alloca`. [lifter/analysis/CustomPasses.hpp:95-167]() |
| `GEPLoadPass` | Constant propagation from binary data. | Uses `FileReader` to read bytes from the original binary when a `load` target is a constant address. [lifter/analysis/CustomPasses.hpp:170-220]() |
| `PromotePseudoMemory` | Simplifies memory addressing. | Converts `getelementptr` on the global memory object into `inttoptr` for better LLVM alias analysis. [lifter/analysis/CustomPasses.hpp:273-309]() |
| `ResizeAllocatedStackPass` | Minimizes stack allocation size. | Analyzes all stack accesses to find the true minimum/maximum offsets and shrinks the `alloca` accordingly. [lifter/analysis/CustomPasses.hpp:310-391]() |
| `ReplaceTruncWithLoadPass` | Optimizes type conversions. | Replaces a wide load followed by a truncation with a narrower direct load. [lifter/analysis/CustomPasses.hpp:222-264]() |

For detailed documentation of each pass, see [Custom LLVM Passes](#4.2).

## Inline and Outline Policy

Mergen employs a sophisticated inlining strategy to handle complex control flow, such as obfuscated jumps and virtual machine loops. 

*   **Speculative Inlining**: The `SpeculativeCallInfo` and `maxCallInlineBudget` systems allow the lifter to inline function calls even when they aren't explicitly marked, which is essential for devirtualization.
*   **Outlining**: Uses `.pdata` (exception handling data) to identify function boundaries and determine when to stop inlining and create an "outline" (a call to a separate lifted function).
*   **Import Thunks**: Detects calls to external DLLs (imports) and prevents inlining, instead generating a standard call to the external symbol.

For details, see [Inline and Outline Policy](#4.4).

## Diagnostics and IR Output

The system produces structured diagnostics via `LiftDiagnostics` and generates two stages of IR:
1.  **Unoptimized (`output_no_opts.ll`)**: The raw output of the lifter, preserving all pseudo-memory accesses and explicit flag updates.
2.  **Optimized (`output.ll`)**: The final result after the `MergenPB` pipeline, suitable for analysis or recompilation.

For details, see [IR Generation and Caching](#4.3).

---

