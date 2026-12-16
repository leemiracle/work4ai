<!-- source: DeepWiki mcp.deepwiki.com · repo angr/angr · extra page SSA Transformation · fetched 2026-11-16 -->

# SSA Transformation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/decompiler/dephication/graph_vvar_mapping.py](angr/analyses/decompiler/dephication/graph_vvar_mapping.py)
- [angr/analyses/decompiler/dephication/rewriting_engine.py](angr/analyses/decompiler/dephication/rewriting_engine.py)
- [angr/analyses/decompiler/optimization_passes/engine_base.py](angr/analyses/decompiler/optimization_passes/engine_base.py)
- [angr/analyses/decompiler/optimization_passes/inlined_string_transformation_simplifier.py](angr/analyses/decompiler/optimization_passes/inlined_string_transformation_simplifier.py)
- [angr/analyses/decompiler/peephole_optimizations/conv_a_sub0_shr_and.py](angr/analyses/decompiler/peephole_optimizations/conv_a_sub0_shr_and.py)
- [angr/analyses/decompiler/ssailification/rewriting.py](angr/analyses/decompiler/ssailification/rewriting.py)
- [angr/analyses/decompiler/ssailification/rewriting_engine.py](angr/analyses/decompiler/ssailification/rewriting_engine.py)
- [angr/analyses/decompiler/ssailification/rewriting_state.py](angr/analyses/decompiler/ssailification/rewriting_state.py)
- [angr/analyses/decompiler/ssailification/ssailification.py](angr/analyses/decompiler/ssailification/ssailification.py)
- [angr/analyses/decompiler/ssailification/traversal.py](angr/analyses/decompiler/ssailification/traversal.py)
- [angr/analyses/decompiler/ssailification/traversal_engine.py](angr/analyses/decompiler/ssailification/traversal_engine.py)
- [angr/analyses/decompiler/ssailification/traversal_state.py](angr/analyses/decompiler/ssailification/traversal_state.py)
- [angr/analyses/s_liveness.py](angr/analyses/s_liveness.py)
- [angr/knowledge_plugins/key_definitions/uses.py](angr/knowledge_plugins/key_definitions/uses.py)
- [angr/utils/cow_interval_map.py](angr/utils/cow_interval_map.py)
- [angr/utils/cowdict.py](angr/utils/cowdict.py)
- [tests/analyses/decompiler/test_dephication_interference.py](tests/analyses/decompiler/test_dephication_interference.py)
- [tests/analyses/test_s_liveness.py](tests/analyses/test_s_liveness.py)
- [tests/knowledge_plugins/test_variable_manager.py](tests/knowledge_plugins/test_variable_manager.py)
- [tests/utils/test_interval_map_cow.py](tests/utils/test_interval_map_cow.py)

</details>



## Purpose and Scope

SSA (Static Single Assignment) Transformation is a critical stage in angr's decompilation pipeline that converts AIL (Angr Intermediate Language) code into SSA form. This transformation ensures that each variable is assigned exactly once, which simplifies subsequent data flow analyses and optimizations. This page documents the two-level SSA transformation process used in the Clinic analysis.

For information about the broader decompilation pipeline that includes SSA transformation, see [6.3 Clinic: AIL Transformation Pipeline](). For details on variable recovery that uses SSA information, see [6.3.3 Variable Recovery](). For propagation and simplification that operates on SSA form, see [6.3.2 Propagation and Simplification]().

## Overview

The SSA transformation in angr is implemented as a two-stage process within the `Clinic` analysis:

1.  **SSA Level 0**: Transforms registers into virtual variables (VVars).
2.  **SSA Level 1**: Transforms stack variables into virtual variables.

This staged approach allows the decompiler to handle registers and memory locations separately, which is important because they have different aliasing properties and lifetimes. The transformation inserts phi assignments at control flow merge points to maintain the SSA property.

**SSA Transformation Pipeline**

```mermaid
flowchart TB
    AILGraph["AIL Graph<br/>(Post-Conversion)"]
    PreSSA0["Pre-SSA Level 0 Fixups<br/>ClinicStage.PRE_SSA_LEVEL0_FIXUPS"]
    SSA0["SSA Level 0 Transformation<br/>ClinicStage.SSA_LEVEL0_TRANSFORMATION<br/>Registers → VVars"]
    ConstProp["Constant Propagation<br/>ClinicStage.CONSTANT_PROPAGATION"]
    PreSSA1["Pre-SSA Level 1 Simplifications<br/>ClinicStage.PRE_SSA_LEVEL1_SIMPLIFICATIONS"]
    SSA1["SSA Level 1 Transformation<br/>ClinicStage.SSA_LEVEL1_TRANSFORMATION<br/>Stack Variables → VVars"]
    PostSSA1["Post-SSA Level 1 Simplifications<br/>ClinicStage.POST_SSA_LEVEL1_SIMPLIFICATIONS"]
    
    AILGraph --> PreSSA0
    PreSSA0 --> SSA0
    SSA0 --> ConstProp
    ConstProp --> PreSSA1
    PreSSA1 --> SSA1
    SSA1 --> PostSSA1
    
    SSA0 -.creates.-> VVars0["Virtual Variables<br/>for Registers"]
    SSA1 -.creates.-> VVars1["Virtual Variables<br/>for Stack Vars"]
    
    SSA0 -.inserts.-> Phi0["Phi Assignments<br/>for Register Merges"]
    SSA1 -.inserts.-> Phi1["Phi Assignments<br/>for Stack Merges"]
```

Sources: `[angr/analyses/decompiler/clinic.py:97-117]()`, `[angr/analyses/decompiler/clinic.py:570-596]()`

## Virtual Variables (VVars)

Virtual variables are the core abstraction used in SSA form. Each assignment creates a new virtual variable with a unique ID (`varid`). Virtual variables in angr have the following properties:

*   **Unique ID (`varid`)**: Each VVar has a unique identifier.
*   **Size**: The bit width of the variable.
*   **Origin tracking**: VVars remember whether they originated from registers (`was_reg`) or were function parameters (`was_parameter`).
*   **Register offset**: For register-derived VVars, the original register offset is tracked.

**Virtual Variable Structure**

```mermaid
graph TB
    VVar["VirtualVariable<br/>ailment.Expr.VirtualVariable"]
    
    VVar --> varid["varid: int<br/>Unique identifier"]
    VVar --> bits["bits: int<br/>Size in bits"]
    VVar --> was_reg["was_reg: bool<br/>Originated from register"]
    VVar --> was_parameter["was_parameter: bool<br/>Function parameter"]
    VVar --> reg_offset["reg_offset: int<br/>Original register"]
    
    Examples["Example VVars:"]
    Examples --> Ex1["v0: Virtual variable 0<br/>varid=0, was_parameter=True"]
    Examples --> Ex2["v5: Virtual variable 5<br/>varid=5, was_reg=True, reg_offset=rax"]
    Examples --> Ex3["v10: Virtual variable 10<br/>varid=10 (stack-derived)"]
```

Sources: `[angr/ailment/expression.py:1-50]()` (VirtualVariable class), `[angr/analyses/decompiler/clinic.py:208-217]()`

## Two-Level SSA Transformation

The transformation is orchestrated by the `Ssailification` analysis `[angr/analyses/decompiler/ssailification/ssailification.py:30-172]()`.

### Level 0: Register SSA

SSA Level 0 transformation converts all register accesses into virtual variables. This handles CPU registers.

**Process:**
1.  **Traversal**: `TraversalAnalysis` `[angr/analyses/decompiler/ssailification/traversal.py:21-45]()` uses `SimEngineSSATraversal` `[angr/analyses/decompiler/ssailification/traversal_engine.py:73-100]()` to collect register definitions and link them to blocks.
2.  **Dominance Frontier**: `calculate_iterated_dominace_frontier_set` is used to identify where phi nodes are required `[angr/analyses/decompiler/ssailification/ssailification.py:114-149]()`.
3.  **Rewriting**: `RewritingAnalysis` `[angr/analyses/decompiler/ssailification/rewriting.py:33-55]()` uses `SimEngineSSARewriting` `[angr/analyses/decompiler/ssailification/rewriting_engine.py:57-92]()` to replace register accesses with versioned `VirtualVariable` instances and insert phi assignments.

Sources: `[angr/analyses/decompiler/ssailification/ssailification.py:30-172]()`, `[angr/analyses/decompiler/ssailification/traversal.py:21-45]()`, `[angr/analyses/decompiler/ssailification/traversal_engine.py:73-100]()`, `[angr/analyses/decompiler/ssailification/rewriting.py:33-55]()`, `[angr/analyses/decompiler/ssailification/rewriting_engine.py:57-92]()`

### Level 1: Stack Variable SSA

SSA Level 1 transformation extends SSA to stack variables. This is more complex because stack locations may overlap and require stack pointer tracking.

**Process:**
1.  **SPT**: Uses a stack pointer tracker to identify stack variable locations `[angr/analyses/decompiler/ssailification/traversal.py:31-55]()`.
2.  **Qualify**: Identifies "qualified" stack variables (non-overlapping regions) to convert to VVars.
3.  **Transform**: Replaces stack accesses (represented as `Load` or `Store` with `StackBaseOffset`) with `VirtualVariable` instances `[angr/analyses/decompiler/ssailification/rewriting_engine.py:231-255]()`.

Sources: `[angr/analyses/decompiler/clinic.py:639-655]()`, `[angr/analyses/decompiler/ssailification/ssailification.py:151-166]()`, `[angr/analyses/decompiler/ssailification/traversal.py:31-55]()`, `[angr/analyses/decompiler/ssailification/rewriting_engine.py:231-255]()`

## SSA Engines and Data Flow

The transformation relies on two specialized engines that walk the AIL graph.

### Traversal Engine
`SimEngineSSATraversal` `[angr/analyses/decompiler/ssailification/traversal_engine.py:73-200]()` identifies all locations where registers or stack offsets are defined. It populates `def_info`, a mapping of definitions to `DefInfo` objects containing metadata about variable size and offsets.

**`DefInfo` Structure**
The `DefInfo` dataclass `[angr/analyses/decompiler/ssailification/traversal_engine.py:52-75]()` stores detailed information about each definition:
*   `def_`: The actual definition expression (`StackBaseOffset` or `Register`).
*   `kind`: Type of variable ("stack" or "reg").
*   `loc`: `AILCodeLocation` where the definition occurs.
*   `variable_offset`, `variable_size`: Offset and size of the variable within its region.
*   `store_offset`, `store_size`: Offset and size of the store operation.
*   `supercedes`: A set of other definitions that this definition supersedes.

### Rewriting Engine
`SimEngineSSARewriting` `[angr/analyses/decompiler/ssailification/rewriting_engine.py:57-92]()` performs the actual graph modification. It:
*   Inserts `Phi` nodes at the start of blocks.
*   Replaces `Register` and `StackBaseOffset` expressions with `VirtualVariable`.
*   Manages the `current_vvar_id` counter `[angr/analyses/decompiler/ssailification/rewriting_engine.py:90-95]()`.

**Engine Data Flow Mapping**

```mermaid
graph TD
    subgraph "Traversal Phase (angr/analyses/decompiler/ssailification/traversal_engine.py)"
        EngineT["SimEngineSSATraversal"]
        StateT["TraversalState"]
        DefMap["def_info: dict[Def, DefInfo]"]
        
        EngineT -- updates --> StateT
        EngineT -- populates --> DefMap
    end

    subgraph "Rewriting Phase (angr/analyses/decompiler/ssailification/rewriting_engine.py)"
        EngineR["SimEngineSSARewriting"]
        StateR["RewritingState"]
        VVarCache["def_to_vvid_cache"]
        
        EngineR -- reads --> DefMap
        EngineR -- updates --> StateR
        EngineR -- generates --> VVarCache
    end
    
    DefMap -- "Input to Rewriter" --> EngineR
```

Sources: `[angr/analyses/decompiler/ssailification/traversal_engine.py:52-75]()`, `[angr/analyses/decompiler/ssailification/traversal_engine.py:73-95]()`, `[angr/analyses/decompiler/ssailification/rewriting_engine.py:57-92]()`

## Phi Variables and Control Flow Merges

Phi nodes represent the merging of different variable definitions at control flow join points. In angr's AIL, phi assignments use the `Phi` expression `[angr/ailment/expression.py:13-16]()`.

**Phi Assignment Structure**

```mermaid
graph TB
    PhiStmt["Phi Assignment<br/>ailment.Stmt.Assignment"]
    PhiStmt --> Dst["dst: VirtualVariable<br/>The merged result"]
    PhiStmt --> Src["src: ailment.Expr.Phi<br/>Phi expression"]
    
    Src --> SrcBlocks["src_and_vvars: list[tuple]<br/>Source block and VVar pairs"]
```

Phi assignments are identified using the utility function `is_phi_assignment` `[angr/utils/ssa/__init__.py:34]()`.

### Handling Phi Variables During Inlining
When functions are inlined, phi statements must be updated to reflect the new block structure. The `_inline_fix_block_phi_stmts` method in `Clinic` handles this by updating source block IDs `[angr/analyses/decompiler/clinic.py:431-441]()`.

Sources: `[angr/ailment/expression.py:13-16]()`, `[angr/utils/ssa/__init__.py:34]()`, `[angr/analyses/decompiler/clinic.py:431-441]()`

## SSA in the Decompilation Pipeline

SSA transformation is positioned strategically to enable effective data flow analysis.

**Integration with Pipeline Stages**

```mermaid
flowchart TB
    ArgList["Make Argument List"] --> SSA0["SSA Level 0 (Registers)"]
    SSA0 --> ConstProp["Constant Propagation"]
    ConstProp --> SSA1["SSA Level 1 (Stack)"]
    SSA1 --> CallSites["Make Callsites"]
    
    SSA1 -.enables.-> RDA["SReachingDefinitionsAnalysis"]
    RDA -.feeds.-> Propagator["SPropagatorAnalysis"]
```

**Key Dependencies:**
*   **Enables Reaching Definitions**: `SReachingDefinitionsAnalysis` `[angr/analyses/s_reaching_definitions.py:19-32]()` operates exclusively on SSA AIL graphs.
*   **Enables Propagation**: `SPropagatorAnalysis` `[angr/analyses/s_propagator.py:58-73]()` uses SSA virtual variables to perform constant and expression propagation.

Sources: `[angr/analyses/decompiler/clinic.py:570-596]()`, `[angr/analyses/s_reaching_definitions.py:19-32]()`, `[angr/analyses/s_propagator.py:58-73]()`, `[angr/analyses/s_propagator.py:58-108]()`

## Implementation Details

### Ssailification Module
The transformation logic is encapsulated in `Ssailification` `[angr/analyses/decompiler/ssailification/ssailification.py:30-49]()`. It coordinates `TraversalAnalysis` and `RewritingAnalysis`.

### De-phifying: Converting Back from SSA
After variable recovery, phi expressions must be removed to generate readable C code. This is handled by `GraphDephicationVVarMapping` `[angr/analyses/decompiler/dephication/graph_vvar_mapping.py:22-39]()` and `SimEngineDephiRewriting` `[angr/analyses/decompiler/dephication/rewriting_engine.py:44-65]()`. `GraphDephicationVVarMapping` collects information about how virtual variables should be mapped to each other to remove phi variables, largely implementing "Translating Out of Static Single Assignment Form" by Sreedhar et al. `[angr/analyses/decompiler/dephication/graph_vvar_mapping.py:29-30]()`. `SimEngineDephiRewriting` then uses this mapping to replace `VirtualVariable` instances and remove redundant assignments where `dst.varid == src.varid` `[angr/analyses/decompiler/dephication/rewriting_engine.py:116-120]()`.

Sources: `[angr/analyses/decompiler/ssailification/ssailification.py:30-49]()`, `[angr/analyses/decompiler/dephication/graph_vvar_mapping.py:22-39]()`, `[angr/analyses/decompiler/dephication/graph_vvar_mapping.py:29-30]()`, `[angr/analyses/decompiler/dephication/rewriting_engine.py:44-65]()`, `[angr/analyses/decompiler/dephication/rewriting_engine.py:116-120]()`, `[angr/analyses/decompiler/clinic.py:814-816]()`

### SSA-Related Utilities
The `angr.utils.ssa` module provides essential helpers:
*   `get_vvar_deflocs`: Finds all definition locations for VVars `[angr/utils/ssa/__init__.py:99-132]()`.
*   `get_vvar_uselocs`: Finds all use locations for VVars `[angr/utils/ssa/__init__.py:135-145]()`.
*   `get_reg_offset_base_and_size`: Translates register offsets into base registers `[angr/utils/ssa/__init__.py:48-69]()`.

Sources: `[angr/utils/ssa/__init__.py:1-145]()`

---

