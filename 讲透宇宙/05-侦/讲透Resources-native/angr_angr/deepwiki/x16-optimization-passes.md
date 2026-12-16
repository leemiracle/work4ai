<!-- source: DeepWiki mcp.deepwiki.com · repo angr/angr · extra page Optimization Passes · fetched 2026-11-16 -->

# Optimization Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [angr/analyses/decompiler/node_replacer.py](angr/analyses/decompiler/node_replacer.py)
- [angr/analyses/decompiler/optimization_passes/__init__.py](angr/analyses/decompiler/optimization_passes/__init__.py)
- [angr/analyses/decompiler/optimization_passes/base_ptr_save_simplifier.py](angr/analyses/decompiler/optimization_passes/base_ptr_save_simplifier.py)
- [angr/analyses/decompiler/optimization_passes/const_prop_reverter.py](angr/analyses/decompiler/optimization_passes/const_prop_reverter.py)
- [angr/analyses/decompiler/optimization_passes/div_simplifier.py](angr/analyses/decompiler/optimization_passes/div_simplifier.py)
- [angr/analyses/decompiler/optimization_passes/duplication_reverter/ail_merge_graph.py](angr/analyses/decompiler/optimization_passes/duplication_reverter/ail_merge_graph.py)
- [angr/analyses/decompiler/optimization_passes/duplication_reverter/duplication_reverter.py](angr/analyses/decompiler/optimization_passes/duplication_reverter/duplication_reverter.py)
- [angr/analyses/decompiler/optimization_passes/duplication_reverter/utils.py](angr/analyses/decompiler/optimization_passes/duplication_reverter/utils.py)
- [angr/analyses/decompiler/optimization_passes/inlined_strcpy_simplifier.py](angr/analyses/decompiler/optimization_passes/inlined_strcpy_simplifier.py)
- [angr/analyses/decompiler/optimization_passes/inlined_string_utils.py](angr/analyses/decompiler/optimization_passes/inlined_string_utils.py)
- [angr/analyses/decompiler/optimization_passes/inlined_wcscpy_simplifier.py](angr/analyses/decompiler/optimization_passes/inlined_wcscpy_simplifier.py)
- [angr/analyses/decompiler/optimization_passes/ite_expr_converter.py](angr/analyses/decompiler/optimization_passes/ite_expr_converter.py)
- [angr/analyses/decompiler/optimization_passes/ite_region_converter.py](angr/analyses/decompiler/optimization_passes/ite_region_converter.py)
- [angr/analyses/decompiler/optimization_passes/mod_simplifier.py](angr/analyses/decompiler/optimization_passes/mod_simplifier.py)
- [angr/analyses/decompiler/optimization_passes/peephole_simplifier.py](angr/analyses/decompiler/optimization_passes/peephole_simplifier.py)
- [angr/analyses/decompiler/optimization_passes/register_save_area_simplifier.py](angr/analyses/decompiler/optimization_passes/register_save_area_simplifier.py)
- [angr/analyses/decompiler/optimization_passes/ret_deduplicator.py](angr/analyses/decompiler/optimization_passes/ret_deduplicator.py)
- [angr/analyses/decompiler/optimization_passes/return_duplicator_base.py](angr/analyses/decompiler/optimization_passes/return_duplicator_base.py)
- [angr/analyses/decompiler/optimization_passes/return_duplicator_high.py](angr/analyses/decompiler/optimization_passes/return_duplicator_high.py)
- [angr/analyses/decompiler/optimization_passes/return_duplicator_low.py](angr/analyses/decompiler/optimization_passes/return_duplicator_low.py)
- [angr/analyses/decompiler/optimization_passes/stack_canary_simplifier.py](angr/analyses/decompiler/optimization_passes/stack_canary_simplifier.py)
- [angr/analyses/decompiler/presets/basic.py](angr/analyses/decompiler/presets/basic.py)
- [angr/analyses/decompiler/presets/fast.py](angr/analyses/decompiler/presets/fast.py)
- [angr/analyses/decompiler/presets/full.py](angr/analyses/decompiler/presets/full.py)
- [angr/analyses/decompiler/presets/malware.py](angr/analyses/decompiler/presets/malware.py)
- [angr/analyses/decompiler/presets/preset.py](angr/analyses/decompiler/presets/preset.py)
- [tests/analyses/decompiler/test_duplication_reverter.py](tests/analyses/decompiler/test_duplication_reverter.py)
- [tests/analyses/decompiler/test_inlined_string_simplifiers.py](tests/analyses/decompiler/test_inlined_string_simplifiers.py)
- [tests/analyses/decompiler/test_optimization_passes.py](tests/analyses/decompiler/test_optimization_passes.py)
- [tests/analyses/decompiler/test_return_duplicator_statementless_graph.py](tests/analyses/decompiler/test_return_duplicator_statementless_graph.py)

</details>





Optimization passes are modular transformations that improve the quality and readability of decompiled code in angr. They operate at various stages of the decompilation pipeline, performing graph-level simplifications, expression folding, control flow restructuring, and platform-specific pattern recognition. This page documents the optimization pass system, its architecture, available passes, and how they integrate into the decompilation workflow.

For information about the overall decompilation pipeline, see [6.1](). For AIL transformations that occur before optimization passes, see [6.3]().

## Overview and Architecture

Optimization passes transform AIL (Angr Intermediate Language) representations to produce cleaner, more readable pseudocode. Each pass targets specific patterns or inefficiencies introduced by compilers, implements architecture-specific simplifications, or restructures control flow for better readability.

### Pass Execution Stages

Optimization passes execute at specific stages during decompilation, defined by the `OptimizationPassStage` enum [angr/analyses/decompiler/optimization_passes/optimization_pass.py:42-66](). The stages represent different points in the decompilation pipeline where the AIL graph has different properties:

```mermaid
graph TB
    VEX["VEX IR"] --> AIL_CONV["AIL Conversion"]
    AIL_CONV --> STAGE0["AFTER_AIL_GRAPH_CREATION"]
    STAGE0 --> SSA0_PRE["BEFORE_SSA_LEVEL0_TRANSFORMATION"]
    SSA0_PRE --> SSA0["SSA Level 0<br/>(Registers)"]
    SSA0 --> SINGLE_BLOCK["AFTER_SINGLE_BLOCK_SIMPLIFICATION"]
    SINGLE_BLOCK --> SSA1_PRE["BEFORE_SSA_LEVEL1_TRANSFORMATION"]
    SSA1_PRE --> SSA1["SSA Level 1<br/>(Stack Variables)"]
    SSA1 --> SSA1_POST["AFTER_SSA_LEVEL1_TRANSFORMATION"]
    SSA1_POST --> CALLSITES["Make Callsites"]
    CALLSITES --> AFTER_CALLSITES["AFTER_MAKING_CALLSITES"]
    AFTER_CALLSITES --> GLOBAL_SIMP["Global Simplification"]
    GLOBAL_SIMP --> AFTER_GLOBAL["AFTER_GLOBAL_SIMPLIFICATION"]
    AFTER_GLOBAL --> VAR_REC_PRE["BEFORE_VARIABLE_RECOVERY"]
    VAR_REC_PRE --> VAR_REC["Variable Recovery"]
    VAR_REC --> AFTER_VAR_REC["AFTER_VARIABLE_RECOVERY"]
    AFTER_VAR_REC --> REGION_ID_PRE["BEFORE_REGION_IDENTIFICATION"]
    REGION_ID_PRE --> REGION_ID["Region Identification"]
    REGION_ID --> DURING_REGION["DURING_REGION_IDENTIFICATION"]
    DURING_REGION --> STRUCTURING["Structuring"]
    STRUCTURING --> AFTER_STRUCT["AFTER_STRUCTURING"]
    
    style STAGE0 fill:#e1f5ff
    style SSA0_PRE fill:#ffe1e1
    style SINGLE_BLOCK fill:#fff4e1
    style SSA1_PRE fill:#e1ffe1
    style SSA1_POST fill:#f0e1ff
    style AFTER_CALLSITES fill:#e1f5ff
    style AFTER_GLOBAL fill:#ffe1e1
    style VAR_REC_PRE fill:#fff4e1
    style AFTER_VAR_REC fill:#e1ffe1
    style REGION_ID_PRE fill:#f0e1ff
    style DURING_REGION fill:#e1f5ff
    style AFTER_STRUCT fill:#ffe1e1
```

**Diagram: Optimization pass execution stages in the decompilation pipeline**

Sources: [angr/analyses/decompiler/optimization_passes/optimization_pass.py:42-66](), [angr/analyses/decompiler/clinic.py:103-124]()

The stages have the following characteristics:

| Stage | AIL State | Common Optimizations |
|-------|-----------|---------------------|
| `AFTER_AIL_GRAPH_CREATION` | Fresh AIL graph from VEX | Initial cleanup, label insertion |
| `BEFORE_SSA_LEVEL0_TRANSFORMATION` | Pre-SSA form | Return site creation |
| `AFTER_SINGLE_BLOCK_SIMPLIFICATION` | Post block-level simplification | Stack canary removal, base pointer simplification |
| `BEFORE_SSA_LEVEL1_TRANSFORMATION` | SSA Level 0 (registers only) | Expression folding, constant propagation |
| `AFTER_SSA_LEVEL1_TRANSFORMATION` | SSA Level 1 (registers + stack) | Full simplification available |
| `AFTER_MAKING_CALLSITES` | Call sites identified | Call-related cleanup |
| `AFTER_GLOBAL_SIMPLIFICATION` | Globally simplified | Dead code removal, expression simplification |
| `BEFORE_VARIABLE_RECOVERY` | Pre-variable recovery | Final SSA cleanup |
| `AFTER_VARIABLE_RECOVERY` | Variables identified | Variable-aware optimizations |
| `BEFORE_REGION_IDENTIFICATION` | Pre-structuring | Graph-level optimizations |
| `DURING_REGION_IDENTIFICATION` | Region tree construction | Loop/region refinement |
| `AFTER_STRUCTURING` | Structured code tree | High-level code cleanup |

Sources: [angr/analyses/decompiler/optimization_passes/optimization_pass.py:42-66](), [angr/analyses/decompiler/clinic.py:103-124]()

### Base Classes

The optimization pass system uses inheritance to define different types of passes:

```mermaid
classDiagram
    class BaseOptimizationPass {
        +ARCHES: list[str]
        +PLATFORMS: list[str]
        +STAGE: OptimizationPassStage
        +STRUCTURING: list[str]
        +NAME: str
        +DESCRIPTION: str
        +_func: Function
        +analyze()
        +_check() tuple[bool, Any]
        +_analyze(cache) void
    }
    
    class OptimizationPass {
        +_graph: networkx.DiGraph
        +_blocks_by_addr: dict
        +_blocks_by_addr_and_idx: dict
        +_variable_kb: KnowledgeBase
        +_ri: RegionIdentifier
        +_rd: ReachingDefinitions
        +out_graph: networkx.DiGraph
        +bfs_nodes() Generator
        +new_block_addr() int
        +_update_block(old, new) void
        +_remove_block(block) void
    }
    
    BaseOptimizationPass <|-- OptimizationPass
    
    OptimizationPass --> "uses" AILGraph
    OptimizationPass --> "modifies" ailment_Block
```

**Diagram: Optimization pass class hierarchy**

Sources: [angr/analyses/decompiler/optimization_passes/optimization_pass.py:69-120](), [angr/analyses/decompiler/optimization_passes/optimization_pass.py:121-180]()

**`BaseOptimizationPass`** provides the core interface [angr/analyses/decompiler/optimization_passes/optimization_pass.py:69-120]():
- `ARCHES`: List of supported architecture names (e.g., `["AMD64", "X86"]`). Empty list means all architectures.
- `PLATFORMS`: List of supported platforms (e.g., `["linux", "windows"]`). Empty list means all platforms.
- `STAGE`: The `OptimizationPassStage` when this pass should execute.
- `STRUCTURING`: List of structuring algorithm names this pass is specific to (e.g., `["phoenix"]`). `None` means all algorithms.
- `_check()`: Returns `(should_run, cache)` tuple indicating if the pass applies to the current function.
- `_analyze(cache)`: Performs the actual optimization using cached data from `_check()`.

**`OptimizationPass`** extends the base for graph-level optimizations [angr/analyses/decompiler/optimization_passes/optimization_pass.py:121-180]():
- Operates on AIL graphs (`networkx.DiGraph`) containing `ailment.Block` nodes.
- Provides utilities for block lookup, modification, and graph traversal (`bfs_nodes`).
- Has access to reaching definitions (`_rd`), region identifiers (`_ri`), and variable knowledge bases (`_variable_kb`).
- Updates `self.out_graph` with the modified graph.

Sources: [angr/analyses/decompiler/optimization_passes/optimization_pass.py:69-180]()

## Optimization Pass Categories

Optimization passes fall into several categories based on their effects on the control flow graph:

### Duplicating Optimizations

These passes may duplicate code blocks to eliminate goto statements or improve structure:

```mermaid
graph LR
    DUPLICATING["DUPLICATING_OPTS"]
    DUPLICATING --> RDL["ReturnDuplicatorLow"]
    DUPLICATING --> RDH["ReturnDuplicatorHigh"]
    DUPLICATING --> CJR["CrossJumpReverter"]
    
    RDL --> DESC_RDL["Duplicates return blocks<br/>to eliminate gotos"]
    RDH --> DESC_RDH["Duplicates return statements<br/>at higher levels"]
    CJR --> DESC_CJR["Undoes cross-jump<br/>optimizations"]
```

**Diagram: Code-duplicating optimization passes**

Duplicating passes improve readability by reducing goto usage, but increase code size. They are typically defined in `DUPLICATING_OPTS` [angr/analyses/decompiler/optimization_passes/__init__.py:109]().

Sources: [angr/analyses/decompiler/optimization_passes/__init__.py:109]()

### Condensing Optimizations

These passes merge or remove semantically equivalent blocks:

```mermaid
graph LR
    CONDENSING["CONDENSING_OPTS"]
    CONDENSING --> CMO["CodeMotionOptimization"]
    CONDENSING --> RD["ReturnDeduplicator"]
    CONDENSING --> DR["DuplicationReverter"]
    
    CMO --> DESC_CMO["Moves code to reduce<br/>duplication"]
    RD --> DESC_RD["Merges identical<br/>return blocks"]
    DR --> DESC_DR["Undoes unnecessary<br/>duplication"]
```

**Diagram: Code-condensing optimization passes**

Condensing passes reduce code size and can sometimes improve readability by eliminating redundancy. They are defined in `CONDENSING_OPTS` [angr/analyses/decompiler/optimization_passes/__init__.py:111]().

Sources: [angr/analyses/decompiler/optimization_passes/__init__.py:111]()

## Available Optimization Passes

The `ALL_OPTIMIZATION_PASSES` list [angr/analyses/decompiler/optimization_passes/__init__.py:59-107]() contains approximately 40 optimization passes. The following table lists a selection of core optimization passes with their purposes and execution stages:

| Pass Name | Stage | Purpose |
|-----------|-------|---------|
| `RegisterSaveAreaSimplifier` | `AFTER_SINGLE_BLOCK_SIMPLIFICATION` | Removes register save/restore patterns [angr/analyses/decompiler/optimization_passes/register_save_area_simplifier.py:21-269]() |
| `StackCanarySimplifier` | `AFTER_GLOBAL_SIMPLIFICATION` | Removes stack canary checks [angr/analyses/decompiler/optimization_passes/stack_canary_simplifier.py:15-327]() |
| `WinStackCanarySimplifier` | `AFTER_GLOBAL_SIMPLIFICATION` | Removes Windows-specific canary checks [angr/analyses/decompiler/optimization_passes/__init__.py:51]() |
| `BasePointerSaveSimplifier` | `AFTER_GLOBAL_SIMPLIFICATION` | Removes base pointer save/restore [angr/analyses/decompiler/optimization_passes/base_ptr_save_simplifier.py:15-158]() |
| `DivSimplifier` | `AFTER_GLOBAL_SIMPLIFICATION` | Simplifies division operations [angr/analyses/decompiler/optimization_passes/div_simplifier.py:15-426]() |
| `ModSimplifier` | `AFTER_GLOBAL_SIMPLIFICATION` | Simplifies modulo operations [angr/analyses/decompiler/optimization_passes/mod_simplifier.py]() |
| `ConstantDereferencesSimplifier` | `AFTER_GLOBAL_SIMPLIFICATION` | Resolves constant pointer dereferences [angr/analyses/decompiler/optimization_passes/__init__.py:66]() |
| `RetAddrSaveSimplifier` | `AFTER_GLOBAL_SIMPLIFICATION` | Removes return address save patterns [angr/analyses/decompiler/optimization_passes/__init__.py:43]() |
| `X86GccGetPcSimplifier` | `AFTER_GLOBAL_SIMPLIFICATION` | Simplifies GCC's get-PC idiom [angr/analyses/decompiler/optimization_passes/__init__.py:52]() |
| `ITERegionConverter` | `AFTER_GLOBAL_SIMPLIFICATION` | Converts if-else regions into ternary expressions [angr/analyses/decompiler/optimization_passes/ite_region_converter.py:18-341]() |
| `ITEExprConverter` | `AFTER_GLOBAL_SIMPLIFICATION` | Converts ternary expressions into if-else regions [angr/analyses/decompiler/optimization_passes/ite_expr_converter.py]() |
| `ExprOpSwapper` | `AFTER_GLOBAL_SIMPLIFICATION` | Swaps expression operands for canonicalization [angr/analyses/decompiler/optimization_passes/__init__.py:23]() |
| `ReturnDuplicatorHigh` | `DURING_REGION_IDENTIFICATION` | Duplicates returns at region level [angr/analyses/decompiler/optimization_passes/return_duplicator_high.py]() |
| `DeadblockRemover` | `AFTER_GLOBAL_SIMPLIFICATION` | Removes unreachable blocks [angr/analyses/decompiler/optimization_passes/__init__.py:17]() |
| `ConstPropOptReverter` | `DURING_REGION_IDENTIFICATION` | Reverts compiler constant propagation [angr/analyses/decompiler/optimization_passes/const_prop_reverter.py:47-466]() |
| `DuplicationReverter` | `DURING_REGION_IDENTIFICATION` | Reverts code duplication from compiler optimizations [angr/analyses/decompiler/optimization_passes/duplication_reverter/duplication_reverter.py:36-160]() |
| `LoweredSwitchSimplifier` | `DURING_REGION_IDENTIFICATION` | Reconstructs switches from lowered forms [angr/analyses/decompiler/optimization_passes/__init__.py:30]() |
| `ReturnDuplicatorLow` | `DURING_REGION_IDENTIFICATION` | Duplicates returns at block level [angr/analyses/decompiler/optimization_passes/return_duplicator_low.py]() |
| `ReturnDeduplicator` | `DURING_REGION_IDENTIFICATION` | Merges duplicate return blocks [angr/analyses/decompiler/optimization_passes/__init__.py:43]() |
| `CodeMotionOptimization` | `DURING_REGION_IDENTIFICATION` | Moves code to reduce duplication [angr/analyses/decompiler/optimization_passes/__init__.py:13]() |
| `CrossJumpReverter` | `DURING_REGION_IDENTIFICATION` | Undoes cross-jump optimizations [angr/analyses/decompiler/optimization_passes/__init__.py:16]() |
| `FlipBooleanCmp` | `AFTER_GLOBAL_SIMPLIFICATION` | Flips boolean comparisons for canonicalization [angr/analyses/decompiler/optimization_passes/__init__.py:24]() |
| `InlinedStringTransformationSimplifier` | `AFTER_GLOBAL_SIMPLIFICATION` | Simplifies inlined string transformations [angr/analyses/decompiler/optimization_passes/__init__.py:28]() |
| `InlinedMemcpySimplifier` | `AFTER_GLOBAL_SIMPLIFICATION` | Simplifies inlined `memcpy` [angr/analyses/decompiler/optimization_passes/__init__.py:25]() |
| `InlinedMemsetSimplifier` | `AFTER_GLOBAL_SIMPLIFICATION` | Simplifies inlined `memset` [angr/analyses/decompiler/optimization_passes/__init__.py:26]() |
| `InlinedStrcpySimplifier` | `AFTER_GLOBAL_SIMPLIFICATION` | Simplifies inlined `strcpy` [angr/analyses/decompiler/optimization_passes/inlined_strcpy_simplifier.py]() |
| `InlinedWcscpySimplifier` | `AFTER_GLOBAL_SIMPLIFICATION` | Simplifies inlined `wcscpy` [angr/analyses/decompiler/optimization_passes/inlined_wcscpy_simplifier.py]() |
| `InlinedStrlenSimplifier` | `AFTER_GLOBAL_SIMPLIFICATION` | Simplifies inlined `strlen` [angr/analyses/decompiler/optimization_passes/__init__.py:29]() |
| `CallStatementRewriter` | `AFTER_VARIABLE_RECOVERY` | Rewrites call statements [angr/analyses/decompiler/optimization_passes/__init__.py:12]() |
| `TagSlicer` | `BEFORE_VARIABLE_RECOVERY` | Slices code based on tags [angr/analyses/decompiler/optimization_passes/__init__.py:50]() |
| `ConditionConstantPropagation` | `AFTER_GLOBAL_SIMPLIFICATION` | Propagates constants through conditions [angr/analyses/decompiler/optimization_passes/__init__.py:14]() |
| `DetermineLoadSizes` | `AFTER_GLOBAL_SIMPLIFICATION` | Determines sizes of memory loads [angr/analyses/decompiler/optimization_passes/__init__.py:18]() |
| `EagerStdStringConcatenationPass` | `AFTER_GLOBAL_SIMPLIFICATION` | Optimizes `std::string` concatenations [angr/analyses/decompiler/optimization_passes/__init__.py:21]() |
| `PostStructuringPeepholeOptimizationPass` | `AFTER_STRUCTURING` | Peephole optimizations on structured code [angr/analyses/decompiler/optimization_passes/peephole_simplifier.py]() |
| `RegisterSaveAreaSimplifierAdvanced` | `AFTER_GLOBAL_SIMPLIFICATION` | Advanced register save area simplification [angr/analyses/decompiler/optimization_passes/__init__.py:41]() |
| `KnownPatternOutliner` | `AFTER_GLOBAL_SIMPLIFICATION` | Outlines known code patterns [angr/analyses/decompiler/optimization_passes/__init__.py:33]() |
| `PatternOutliner` | `AFTER_GLOBAL_SIMPLIFICATION` | Outlines generic code patterns [angr/analyses/decompiler/optimization_passes/__init__.py:38]() |
| `StaticVVarRewriter` | `AFTER_GLOBAL_SIMPLIFICATION` | Rewrites static virtual variables [angr/analyses/decompiler/optimization_passes/__init__.py:47]() |
| `EagerStdStringEvalPass` | `AFTER_GLOBAL_SIMPLIFICATION` | Eagerly evaluates `std::string` operations [angr/analyses/decompiler/optimization_passes/__init__.py:22]() |
| `SwitchDefaultCaseDuplicator` | `DURING_REGION_IDENTIFICATION` | Duplicates default cases in switches [angr/analyses/decompiler/optimization_passes/__init__.py:48]() |
| `SwitchReusedEntryRewriter` | `DURING_REGION_IDENTIFICATION` | Rewrites switches with reused entries [angr/analyses/decompiler/optimization_passes/__init__.py:49]() |
| `MipsGpSettingSimplifier` | `AFTER_GLOBAL_SIMPLIFICATION` | Simplifies MIPS GP register setup [angr/analyses/decompiler/optimization_passes/__init__.py:35]() |

Sources: [angr/analyses/decompiler/optimization_passes/__init__.py:59-107]()

### Key Optimization Passes in Detail

**Return Duplicator (`ReturnDuplicatorLow`, `ReturnDuplicatorHigh`)**

These passes duplicate return statements or entire return blocks to eliminate `goto` statements that jump to a common return point. `ReturnDuplicatorLow` operates at the block level, while `ReturnDuplicatorHigh` works at a higher, region-based level. This is described in the SAILR paper. The base class `ReturnDuplicatorBase` [angr/analyses/decompiler/optimization_passes/return_duplicator_base.py:69-104]() provides the common logic.

Sources: [angr/analyses/decompiler/optimization_passes/return_duplicator_base.py:69-104](), [angr/analyses/decompiler/optimization_passes/__init__.py:44-45]()

**Stack Canary Simplification (`StackCanarySimplifier`, `WinStackCanarySimplifier`)**

These passes identify and remove compiler-inserted stack canary checks, which are used to protect against buffer overflows. `StackCanarySimplifier` [angr/analyses/decompiler/optimization_passes/stack_canary_simplifier.py:15-327]() handles generic stack canary patterns, while `WinStackCanarySimplifier` targets Windows-specific implementations. These passes run early (`AFTER_GLOBAL_SIMPLIFICATION`) to clean up these checks before they interfere with other analyses.

Sources: [angr/analyses/decompiler/optimization_passes/stack_canary_simplifier.py:15-327](), [angr/analyses/decompiler/optimization_passes/__init__.py:46](), [angr/analyses/decompiler/optimization_passes/__init__.py:51]()

**Switch Simplification (`LoweredSwitchSimplifier`, `SwitchDefaultCaseDuplicator`, `SwitchReusedEntryRewriter`)**

Modern compilers "lower" switch statements into combinations of if-else chains, binary searches, or jump table clusters. The `LoweredSwitchSimplifier` [angr/analyses/decompiler/optimization_passes/__init__.py:30]() pass reconstructs the original high-level switch statement. `SwitchDefaultCaseDuplicator` [angr/analyses/decompiler/optimization_passes/__init__.py:48]() and `SwitchReusedEntryRewriter` [angr/analyses/decompiler/optimization_passes/__init__.py:49]() handle specific patterns related to default cases and reused entries in switch statements.

```mermaid
graph TB
    subgraph "Before: Lowered Switch"
        B1["if (x < 4)"] --> B2["if (x < 2)"]
        B1 --> B5["if (x < 6)"]
        B2 --> B3["case 0/1"]
        B2 --> B4["case 2/3"]
        B5 --> B6["case 4/5"]
        B5 --> B7["case 6/7"]
    end
    
    subgraph "After: Reconstructed Switch"
        S1["switch (x)"]
        S1 --> C0["case 0:"]
        S1 --> C1["case 1:"]
        S1 --> C2["case 2:"]
        S1 --> C3["case 3:"]
        S1 --> C4["case 4:"]
        S1 --> C5["case 5:"]
        S1 --> C6["case 6:"]
        S1 --> C7["case 7:"]
    end
```

**Diagram: Switch statement reconstruction**

Sources: [angr/analyses/decompiler/optimization_passes/__init__.py:30](), [angr/analyses/decompiler/optimization_passes/__init__.py:48](), [angr/analyses/decompiler/optimization_passes/__init__.py:49]()

**Duplication Reverter (`DuplicationReverter`)**

This pass, an implementation of the SAILR paper's ISD deoptimization, aims to revert code duplication caused by compiler optimizations. It merges semantically similar blocks in the AIL graph to improve readability and reduce code size [angr/analyses/decompiler/optimization_passes/duplication_reverter/duplication_reverter.py:36-160]().

Sources: [angr/analyses/decompiler/optimization_passes/duplication_reverter/duplication_reverter.py:36-160]()

## Integration with Decompilation Pipeline

### Pass Selection and Configuration

Optimization passes are selected through decompilation presets or custom lists. The `get_optimization_passes` function filters passes based on architecture and platform [angr/analyses/decompiler/optimization_passes/__init__.py:115-131]().

```mermaid
graph TB
    USER["User/API Call"] --> PRESET_CHECK{"Preset or<br/>Custom List?"}
    
    PRESET_CHECK -->|"Preset String"| PRESET_LOOKUP["Look up in<br/>DECOMPILATION_PRESETS"]
    PRESET_CHECK -->|"Custom List"| CUSTOM["Use Custom<br/>Optimization List"]
    PRESET_CHECK -->|"None"| DEFAULT["Use 'default' Preset"]
    
    PRESET_LOOKUP --> GET_PASSES["preset.get_optimization_passes()"]
    DEFAULT --> GET_PASSES
    CUSTOM --> FILTER["Filter by Architecture<br/>and Platform"]
    GET_PASSES --> FILTER
    
    FILTER --> CHECK_ARCH["Check pass.ARCHES"]
    FILTER --> CHECK_PLATFORM["Check pass.PLATFORMS"]
    FILTER --> CHECK_STRUCT["Check pass.STRUCTURING"]
    
    CHECK_ARCH --> PASSES["Final Pass List"]
    CHECK_PLATFORM --> PASSES
    CHECK_STRUCT --> PASSES
    
    PASSES --> CLINIC["Clinic Analysis"]
    CLINIC --> RUN["Run Passes at<br/>Appropriate Stages"]
```

**Diagram: Optimization pass selection flow**

Sources: [angr/analyses/decompiler/optimization_passes/__init__.py:115-131]()

### Execution in Clinic

The `Clinic` analysis orchestrates pass execution at appropriate stages [angr/analyses/decompiler/clinic.py:1066-1181]().

```mermaid
sequenceDiagram
    participant Clinic
    participant Stage as _run_simplification_passes
    participant Pass as OptimizationPass
    participant Graph as AIL Graph
    
    Clinic->>Stage: Graph + Stage Enum
    Stage->>Stage: Filter passes by STAGE
    
    loop For each applicable pass
        Stage->>Pass: __init__(func, graph, ...)
        Pass->>Pass: analyze()
        Pass->>Pass: _check() -> (applies, cache)
        alt Pass applies
            Pass->>Pass: _analyze(cache)
            Pass->>Graph: Modify blocks/graph
            Pass->>Stage: Return out_graph
        end
    end
    
    Stage->>Clinic: Final optimized graph
```

**Diagram: Optimization pass execution sequence**

Sources: [angr/analyses/decompiler/clinic.py:1066-1112](), [angr/analyses/decompiler/optimization_passes/optimization_pass.py:96-100]()

### Peephole Optimizations

In addition to graph-level passes, angr uses peephole optimizations to simplify AIL expressions and statements. These are defined in `angr.analyses.decompiler.peephole_optimizations` [angr/analyses/decompiler/peephole_optimizations/__init__.py:66-127](). The `PostStructuringPeepholeOptimizationPass` [angr/analyses/decompiler/optimization_passes/peephole_simplifier.py]() applies these after structuring.

| Category | Description | Examples |
|----------|-------------|----------|
| `EXPR_OPTS` | Expression-level simplifications | `ShlToMul`, `Bswap`, `SingleBitXor` |
| `STMT_OPTS` | Statement-level simplifications | `RemoveEmptyIfBody`, `InlinedMemset` |
| `MULTI_STMT_OPTS` | Multi-statement patterns | `InlinedStrcpyConsolidation` |

Sources: [angr/analyses/decompiler/peephole_optimizations/__init__.py:129-137](), [angr/analyses/decompiler/optimization_passes/peephole_simplifier.py]()

## Decompilation Options and Optimization

The behavior of optimization passes can be controlled via `DecompilationOption` [angr/analyses/decompiler/presets/preset.py:10-12](). For example, users can toggle specific optimizations or configure the structurer used by passes like `LoweredSwitchSimplifier`. Presets like `preset_full` [angr/analyses/decompiler/presets/full.py:50-96](), `preset_fast` [angr/analyses/decompiler/presets/fast.py:45-86](), and `preset_malware` [angr/analyses/decompiler/presets/malware.py]() define different sets of optimization passes.

Sources: [angr/analyses/decompiler/presets/preset.py:10-12](), [angr/analyses/decompiler/presets/full.py:50-96](), [angr/analyses/decompiler/presets/fast.py:45-86](), [angr/analyses/decompiler/presets/malware.py]()

### Custom Optimization Pass Example

To implement a custom pass, inherit from `OptimizationPass` and define the required metadata and logic:

```python
from angr.analyses.decompiler.optimization_passes import OptimizationPass, OptimizationPassStage

class MyCustomPass(OptimizationPass):
    ARCHES = ["AMD64"]
    PLATFORMS = ["linux"]
    STAGE = OptimizationPassStage.AFTER_SINGLE_BLOCK_SIMPLIFICATION
    NAME = "MyCustomPass"
    DESCRIPTION = "Removes specific redundant patterns"

    def _check(self):
        # Scan graph for patterns
        # Return (True, found_pattern_data) or (False, None)
        pass

    def _analyze(self, cache=None):
        # Perform transformation on self._graph
        pass
```

Sources: [angr/analyses/decompiler/optimization_passes/optimization_pass.py:121-180]()

---

