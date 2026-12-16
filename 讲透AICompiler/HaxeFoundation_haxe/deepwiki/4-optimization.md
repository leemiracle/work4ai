<!-- source: DeepWiki mcp.deepwiki.com · repo HaxeFoundation/haxe · page 4 Optimization · fetched 2026-11-17 -->

# Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/context/display/display.ml](src/context/display/display.ml)
- [src/context/display/findReferences.ml](src/context/display/findReferences.ml)
- [src/context/display/statistics.ml](src/context/display/statistics.ml)
- [src/filters/filters.ml](src/filters/filters.ml)
- [src/filters/filtersCommon.ml](src/filters/filtersCommon.ml)
- [src/optimization/analyzer.ml](src/optimization/analyzer.ml)
- [src/optimization/analyzerTexpr.ml](src/optimization/analyzerTexpr.ml)
- [src/optimization/analyzerTexprTransformer.ml](src/optimization/analyzerTexprTransformer.ml)
- [src/optimization/analyzerTypes.ml](src/optimization/analyzerTypes.ml)
- [src/optimization/dce.ml](src/optimization/dce.ml)
- [src/optimization/optimizer.ml](src/optimization/optimizer.ml)
- [tests/optimization/src/TestAnalyzer.hx](tests/optimization/src/TestAnalyzer.hx)
- [tests/optimization/src/TestJs.hx](tests/optimization/src/TestJs.hx)
- [tests/optimization/src/TestLocalDce.hx](tests/optimization/src/TestLocalDce.hx)
- [tests/unit/src/unit/TestDCE.hx](tests/unit/src/unit/TestDCE.hx)
- [tests/unit/src/unit/issues/Issue3792.hx](tests/unit/src/unit/issues/Issue3792.hx)

</details>



The Haxe compiler's optimization system is designed to improve performance and reduce code size by applying various transformations to the typed Abstract Syntax Tree (AST). This document covers the optimization pipeline, its core components, and the high-level flow of optimization passes.

## Architecture

The optimization system is integrated into the compiler's filter pipeline, which processes modules after they have been typed. The central orchestrator for these transformations is the `Analyzer` module.

```mermaid
flowchart TB
    Typer["Typing System"] -->|"Texpr (Typed AST)"| FilterPipeline["Filter Pipeline"]
    
    subgraph "Filter Pipeline [src/filters/filters.ml]"
        TexprFilter["TexprFilter (Normalization)"] --> CFG["CFG Builder"]
        CFG --> SSA["SSA Transformation"]
        SSA --> SCCP["Sparse Conditional Constant Propagation"]
        SCCP --> LocalDCE["Local DCE"]
        LocalDCE --> Fusion["Expression Fusion"]
    end
    
    FilterPipeline --> CodeGen["Code Generation"]
```

Sources: [src/optimization/analyzer.ml:29-35](), [src/filters/filters.ml:181-210]()

### Core Components and Entities

The analyzer operates on a graph-based representation of code. The relationship between the compiler's expression representation (`texpr`) and the analyzer's internal representation is defined across several modules.

```mermaid
classDiagram
    class analyzer_context {
        +graph: Graph
        +com: SafeCom
        +loop_stack: int list
        +name_stack: string list
    }
    note for analyzer_context "Defined in analyzerTypes.ml"

    class Graph {
        +g_nodes: BasicBlock list
        +g_root: BasicBlock
        +g_var_infos: var_info DynArray
        +g_loops: BasicBlock IntMap
    }
    note for Graph "Defined in analyzerTypes.ml"

    class BasicBlock {
        +bb_el: texpr DynArray
        +bb_phi: texpr DynArray
        +bb_terminator: terminator_kind
        +bb_outgoing: cfg_edge list
        +bb_dominator: BasicBlock
    }
    note for BasicBlock "Defined in analyzerTypes.ml"

    class texpr {
        +eexpr: texpr_expr
        +etype: Type.t
        +epos: pos
    }
    note for texpr "Core Typed AST entity [src/core/type.ml]"

    analyzer_context --> Graph : manages
    Graph --> BasicBlock : contains
    BasicBlock --> texpr : stores
```

Sources: [src/optimization/analyzerTypes.ml:33-221](), [src/optimization/analyzer.ml:25-35]()

## Optimization Pipeline

### Analysis
Before transformations occur, the code is converted into a **Control Flow Graph (CFG)** and then into **Static Single Assignment (SSA)** form. This process involves identifying basic blocks and calculating dominance frontiers to insert `phi` functions where execution paths merge. The `DataFlow` framework provides a generic interface for visiting these blocks and expressions.

For details, see [Analysis](#4.1).

Sources: [src/optimization/analyzer.ml:46-184](), [src/optimization/analyzer.ml:213-225](), [src/optimization/analyzerTexprTransformer.ml:37-190]()

### Transformations
The compiler applies a sequence of transformation passes to the CFG and the AST:
*   **Constant Propagation**: Using Sparse Conditional Constant Propagation (SCCP) to evaluate expressions at compile time.
*   **Copy Propagation**: Eliminating redundant variable assignments.
*   **Expression Fusion**: Merging variable declarations with assignments to produce cleaner output.
*   **Constructor Inlining**: Replacing `new` calls with localized field initializations for inlined constructors.
*   **Expression Reduction**: The `Sanitize.reduce_expr` and `reduce_control_flow` passes simplify `if` statements, `while` loops, and `switch` blocks with constant subjects.

For details, see [Transformations](#4.2).

Sources: [src/optimization/analyzer.ml:362-652](), [src/optimization/optimizer.ml:98-170](), [src/optimization/analyzerTexpr.ml:207-218]()

### Dead Code Elimination (DCE)
DCE operates at two levels:
1.  **Local DCE**: Removes unused variables and side-effect-free expressions within a single function during the analyzer pass.
2.  **Global DCE**: A comprehensive pass in `dce.ml` that identifies and removes unused classes, fields, and methods across the entire project based on reachability from the entry point (e.g., `Main.main`). It supports `DceNo`, `DceStd`, and `DceFull` modes.

For details, see [Dead Code Elimination](#4.3).

Sources: [src/optimization/dce.ml:25-146](), [src/optimization/analyzer.ml:664-751](), [src/filters/filters.ml:182-189]()

## Configuration and Control

The optimization pipeline is highly configurable via compiler defines and metadata. This allows developers to disable specific passes for debugging or to handle target-specific edge cases.

### Optimization Defines
| Define | Effect |
| :--- | :--- |
| `analyzer-optimize` | Enables the main analyzer optimization suite. |
| `analyzer-no-const-propagation` | Disables SCCP (Constant Propagation). |
| `analyzer-no-local-dce` | Disables the local (per-function) DCE pass. |
| `analyzer-no-fusion` | Prevents the fusion of expressions and variables. |

Sources: [src/optimization/analyzerConfig.ml:42-52]()

### Metadata Control
The `@:analyzer` metadata can be applied to classes or methods to fine-tune optimization behavior in source code. Conversely, `@:keep` prevents DCE from removing specific entities.

```haxe
@:analyzer(no_const_propagation, no_local_dce)
function criticalPath() {
    // Optimizations are restricted here
}

@:keep class ImportantData {} // Prevent Global DCE removal
```

Sources: [src/optimization/analyzerConfig.ml:71-130](), [src/optimization/dce.ml:91-97](), [tests/optimization/src/TestJs.hx:79-87]()

## Integration with the Compilation Stages

The optimization process is triggered during the filter pipeline. It occurs after the `Typer` has finished but before the final `Generator` produces target code. The `filters.ml` module manages the order of these passes, including `destruction_before_dce` and the main analyzer loop.

```mermaid
flowchart LR
    CTypingDone["CTypingDone"] --> CFilteringStart["CFilteringStart"]
    CFilteringStart --> CAnalyzerStart["CAnalyzerStart"]
    CAnalyzerStart --> CAnalyzerDone["CAnalyzerDone"]
    CAnalyzerDone --> CDceStart["CDceStart"]
    CDceStart --> CGenerationStart["CGenerationStart"]
```

Sources: [src/filters/filters.ml:182-210](), [src/filters/filtersCommon.ml:43-45]()

---

