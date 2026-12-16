<!-- source: DeepWiki mcp.deepwiki.com · repo angr/angr · extra page Propagation and SSA-Based Analyses · fetched 2026-11-16 -->

# 4.2.5 Propagation and SSA-Based Analyses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/cfg/indirect_jump_resolvers/syscall_resolver.py](angr/analyses/cfg/indirect_jump_resolvers/syscall_resolver.py)
- [angr/analyses/decompiler/callsite_maker.py](angr/analyses/decompiler/callsite_maker.py)
- [angr/analyses/decompiler/dephication/graph_vvar_mapping.py](angr/analyses/decompiler/dephication/graph_vvar_mapping.py)
- [angr/analyses/decompiler/optimization_passes/win_stack_canary_simplifier.py](angr/analyses/decompiler/optimization_passes/win_stack_canary_simplifier.py)
- [angr/analyses/forward_analysis/forward_analysis.py](angr/analyses/forward_analysis/forward_analysis.py)
- [angr/analyses/propagator/engine_vex.py](angr/analyses/propagator/engine_vex.py)
- [angr/analyses/propagator/propagator.py](angr/analyses/propagator/propagator.py)
- [angr/analyses/propagator/values.py](angr/analyses/propagator/values.py)
- [angr/analyses/propagator/vex_vars.py](angr/analyses/propagator/vex_vars.py)
- [angr/analyses/s_liveness.py](angr/analyses/s_liveness.py)
- [angr/analyses/s_propagator.py](angr/analyses/s_propagator.py)
- [angr/analyses/s_reaching_definitions/s_rda_model.py](angr/analyses/s_reaching_definitions/s_rda_model.py)
- [angr/analyses/s_reaching_definitions/s_rda_view.py](angr/analyses/s_reaching_definitions/s_rda_view.py)
- [angr/analyses/s_reaching_definitions/s_reaching_definitions.py](angr/analyses/s_reaching_definitions/s_reaching_definitions.py)
- [angr/analyses/stack_pointer_tracker.py](angr/analyses/stack_pointer_tracker.py)
- [angr/analyses/xrefs.py](angr/analyses/xrefs.py)
- [angr/codenode.py](angr/codenode.py)
- [angr/engines/light/__init__.py](angr/engines/light/__init__.py)
- [angr/engines/light/data.py](angr/engines/light/data.py)
- [angr/knowledge_plugins/key_definitions/unknown_size.py](angr/knowledge_plugins/key_definitions/unknown_size.py)
- [angr/knowledge_plugins/propagations/states.py](angr/knowledge_plugins/propagations/states.py)
- [angr/knowledge_plugins/xrefs/xref.py](angr/knowledge_plugins/xrefs/xref.py)
- [angr/serializable.py](angr/serializable.py)
- [angr/utils/algo.py](angr/utils/algo.py)
- [angr/utils/balancer.py](angr/utils/balancer.py)
- [angr/utils/ssa/__init__.py](angr/utils/ssa/__init__.py)
- [angr/utils/ssa/tmp_uses_collector.py](angr/utils/ssa/tmp_uses_collector.py)
- [angr/utils/ssa/vvar_uses_collector.py](angr/utils/ssa/vvar_uses_collector.py)
- [tests/analyses/cfg/test_cfgfast_alloca_probe.py](tests/analyses/cfg/test_cfgfast_alloca_probe.py)
- [tests/analyses/cfg/test_syscall_resolver.py](tests/analyses/cfg/test_syscall_resolver.py)
- [tests/analyses/decompiler/test_dephication_interference.py](tests/analyses/decompiler/test_dephication_interference.py)
- [tests/analyses/test_callsite_maker.py](tests/analyses/test_callsite_maker.py)
- [tests/analyses/test_forward_analysis.py](tests/analyses/test_forward_analysis.py)
- [tests/analyses/test_s_liveness.py](tests/analyses/test_s_liveness.py)
- [tests/analyses/test_srda_model.py](tests/analyses/test_srda_model.py)
- [tests/engines/light/test_data.py](tests/engines/light/test_data.py)
- [tests/knowledge_plugins/test_variable_manager.py](tests/knowledge_plugins/test_variable_manager.py)
- [tests/knowledge_plugins/test_xrefs.py](tests/knowledge_plugins/test_xrefs.py)
- [tests/utils/test_balancer.py](tests/utils/test_balancer.py)

</details>



This section details the propagation and SSA-based analyses within angr, focusing on `Propagator` and `SPropagator` for value propagation, `s_reaching_definitions` for tracking data flow, `s_liveness` for liveness analysis, and the utilities for stack pointer tracking and SSA form manipulation. These analyses are fundamental for tasks like decompilation and vulnerability discovery, providing insights into how values flow and are used throughout a program.

## Propagator and SPropagator

`PropagatorAnalysis` [angr/analyses/propagator/propagator.py:23-42]() is a forward dataflow analysis that performs copy propagation. It identifies and replaces expressions with their known values (constants or other expressions) within a basic block or across an entire function. This analysis is crucial for simplifying intermediate representations and making subsequent analyses more effective. `PropagatorAnalysis` specifically targets VEX IR.

`SPropagator` [angr/analyses/s_propagator.py:96-115]() is a specialized version of the propagator designed for AIL (Angr Intermediate Language) graphs in SSA form. Unlike `PropagatorAnalysis`, `SPropagator` operates on AIL blocks and functions, leveraging the SSA property to simplify propagation logic. It identifies and replaces virtual variables with their constant or expression definitions.

Both propagators perform arithmetic operations on constants (addition, subtraction, multiplication, division, XOR) and handle memory operations like loading values from known addresses and writing to stack variables.

### `PropagatorAnalysis` (VEX)

`PropagatorAnalysis` inherits from `ForwardAnalysis` [angr/analyses/forward_analysis/forward_analysis.py:29-56]() and `Analysis` [angr/analyses/analysis.py](). It can analyze either a single VEX block or an entire function.

Key components and data flow:
- **`_base_state`**: An initial `PropagatorState` [angr/knowledge_plugins/propagations/states.py:45-89]() that holds the abstract values of registers and memory.
- **`_engine_vex`**: An instance of `SimEnginePropagatorVEX` [angr/analyses/propagator/engine_vex.py]() which defines how VEX statements and expressions are interpreted and propagated.
- **`_replacements`**: A dictionary mapping `CodeLocation` instances to dictionaries of expressions that should be replaced. [angr/knowledge_plugins/propagations/states.py:96]()
- **`_expr_used_locs`**: Tracks where expressions are used to limit propagation if an expression appears too many times. [angr/knowledge_plugins/propagations/states.py:95]()
- **`_only_consts`**: A flag to indicate if only constant values should be propagated. [angr/knowledge_plugins/propagations/states.py:95]()
- **`_store_tops`**: A flag to control whether "TOP" values (unknown values) are stored. [angr/knowledge_plugins/propagations/states.py:97]()

The analysis proceeds by iterating through blocks (either a single block or all blocks in a function's graph) and applying the `SimEnginePropagatorVEX` to each instruction. The engine updates the `PropagatorState` by performing symbolic execution-like operations on abstract values.

```mermaid
graph TD
    A[PropagatorAnalysis] --> B{Analyze Block or Function?};
    B -- "Block" --> C[SingleNodeGraphVisitor];
    B -- "Function" --> D[FunctionGraphVisitor];
    C --> E[Initialize PropagatorState];
    D --> E;
    E --> F[SimEnginePropagatorVEX];
    F -- "Processes VEX IR" --> G[Update PropagatorState];
    G -- "Stores replacements" --> H[PropagationModel];
    H -- "Caches results" --> I[KnowledgeBase.propagations];
```
**Diagram: `PropagatorAnalysis` Data Flow**
Sources: [angr/analyses/propagator/propagator.py:23-180](), [angr/knowledge_plugins/propagations/states.py:45-97]()

### `SPropagator` (AIL)

`SPropagator` [angr/analyses/s_propagator.py:96-115]() is designed for AIL and is not an `Analysis` subclass for performance reasons. It directly manipulates AIL blocks and leverages SSA properties.

Key components and data flow:
- **`subject`**: Can be an AIL `Block` or an AIL `Function`. [angr/analyses/s_propagator.py:119-127]()
- **`_ail_manager`**: Manages AIL blocks and expressions. [angr/analyses/s_propagator.py:135]()
- **`_sp_tracker`**: An optional `StackPointerTracker` instance used for stack-related propagations. [angr/analyses/s_propagator.py:134]()
- **`model`**: An `SPropagatorModel` [angr/analyses/s_propagator.py:85-95]() that stores `replacements` (mapping `AILCodeLocation` to expressions to replace) and `dead_vvar_ids` (virtual variables that are no longer needed).
- **`get_uses_defs`**: A utility function [angr/utils/ssa/__init__.py:179-180]() to collect definitions and uses of virtual variables and temporaries within AIL blocks.
- **`_whitelist_walker`**: A helper to get `AILWhitelistExprTypeWalker` instances for checking specific expression types. [angr/analyses/s_propagator.py:73-82]()

`SPropagator` iterates through AIL blocks and statements, identifying opportunities for propagation. It focuses on:
- **Constant propagation**: Replacing virtual variables with constant values.
- **Copy propagation**: Replacing virtual variables with other virtual variables or expressions.
- **Dead virtual variable identification**: Marking virtual variables that are defined but never used as dead.

```mermaid
graph TD
    A[SPropagator] --> B{Subject: AIL Block or Function?};
    B -- "Block" --> C[Process Single Block];
    B -- "Function" --> D[Process Function Graph];
    C --> E[Collect VVar Definitions and Uses];
    D --> E;
    E --> F[Iterate Statements];
    F -- "Identify Propagatable Expressions" --> G[SPropagatorModel.replacements];
    F -- "Identify Dead VVars" --> H[SPropagatorModel.dead_vvar_ids];
```
**Diagram: `SPropagator` Data Flow**
Sources: [angr/analyses/s_propagator.py:96-195](), [angr/analyses/s_propagator.py:85-95](), [angr/utils/ssa/__init__.py:179-180]()

## Reaching Definitions Analysis (`s_reaching_definitions`)

`SReachingDefinitions` [angr/analyses/s_reaching_definitions/s_reaching_definitions.py]() is a dataflow analysis that determines, for each program point, which definitions (assignments to variables or memory locations) might reach that point. This is a foundational analysis for many other static analyses, including variable recovery and type inference. It operates on AIL.

The core of `SReachingDefinitions` is the `SRDAModel` [angr/analyses/s_reaching_definitions/s_rda_model.py:20-30]() which stores the reaching definitions. The analysis tracks:
- **Register definitions**: Which virtual variables define the value of a register at a given program point.
- **Stack definitions**: Which virtual variables define the value of a stack location.
- **Memory definitions**: Which virtual variables define the value of a memory location.

`SRDAView` [angr/analyses/s_reaching_definitions/s_rda_view.py:151-163]() provides a convenient interface to query the `SRDAModel` for reaching definitions at specific program points. It allows querying for register or stack virtual variables by statement index or instruction address.

Key concepts:
- **`Definition`**: Represents an assignment to a variable or memory location. [angr/knowledge_plugins/key_definitions/definition.py]()
- **`LiveDefinitions`**: The abstract state used by the analysis, containing sets of definitions for registers, stack, and memory. [angr/analyses/s_reaching_definitions/s_rda_model.py:32-40]()
- **`MultiValues`**: A data structure used to represent sets of possible values for a variable or memory location. [angr/analyses/s_reaching_definitions/s_rda_model.py:42-44]()
- **`ObservationPoint`**: A specific program point (block address, statement index, instruction address, type) where definitions are observed. [angr/knowledge_plugins/key_definitions/constants.py:10-14]()

The analysis uses a worklist algorithm to propagate `LiveDefinitions` states through the control flow graph. When a definition is encountered, it is added to the current state. When a use is encountered, the reaching definitions for that use are recorded.

```mermaid
graph TD
    A[SReachingDefinitions] --> B{AIL Function Graph};
    B --> C[Initialize LiveDefinitions State];
    C --> D[Worklist Algorithm];
    D -- "Process Block" --> E[SimEngineRD];
    E -- "Updates LiveDefinitions" --> F[SRDAModel];
    F -- "Query definitions" --> G[SRDAView];
    G -- "Get Reg/Stack VVars" --> H[RegVVarPredicate/StackVVarPredicate];
```
**Diagram: `SReachingDefinitions` Data Flow**
Sources: [angr/analyses/s_reaching_definitions/s_reaching_definitions.py](), [angr/analyses/s_reaching_definitions/s_rda_model.py:20-44](), [angr/analyses/s_reaching_definitions/s_rda_view.py:151-163]()

## Liveness Analysis (`s_liveness`)

`SLivenessAnalysis` [angr/analyses/s_liveness/s_liveness.py:34-45]() determines, for each program point, which virtual variables are "live" (i.e., their values might be used later in the program). This information is critical for optimizations like dead code elimination and register allocation. It operates on AIL in partial-SSA form.

The analysis computes `live_ins` (variables live at the entry of a block) and `live_outs` (variables live at the exit of a block) for each block in the function's AIL graph.

Key components:
- **`SLivenessModel`**: Stores the `live_ins` and `live_outs` sets for each block. [angr/analyses/s_liveness/s_liveness.py:17-30]()
- **`VVarSet`**: A specialized set for virtual variable IDs, optimized for bitmask operations. [angr/utils/vvar_set.py]()
- **`VVarUsesCollector`**: A utility to collect virtual variables used within an AIL statement. [angr/utils/ssa/vvar_uses_collector.py]()

The analysis uses a backward dataflow algorithm on the control flow graph. It starts from the end of the function and propagates liveness information backward.

```mermaid
graph TD
    A[SLivenessAnalysis] --> B{AIL Function Graph};
    B --> C[Initialize LiveIn/LiveOut Sets];
    C --> D[Worklist Algorithm (DFS Postorder)];
    D -- "Process Block (backward)" --> E[Update Live Sets];
    E -- "Uses VVarUsesCollector" --> F[SLivenessModel.live_ins];
    E -- "Uses VVarUsesCollector" --> G[SLivenessModel.live_outs];
```
**Diagram: `SLivenessAnalysis` Data Flow**
Sources: [angr/analyses/s_liveness/s_liveness.py:34-45](), [angr/analyses/s_liveness/s_liveness.py:17-30](), [angr/utils/ssa/vvar_uses_collector.py]()

## Stack Pointer Tracking (`StackPointerTracker`)

The `StackPointerTracker` [angr/analyses/stack_pointer_tracker.py:232-236]() analysis is designed to track the stack pointer's value and its relation to stack variables. This is particularly important for architectures where the stack pointer is explicitly manipulated and for identifying stack frame layouts.

Key concepts:
- **`StackPointerTrackerState`**: The abstract state for the analysis, tracking register values (including the stack pointer) and memory values. [angr/analyses/stack_pointer_tracker.py:232-236]()
- **`Constant`**: Represents a constant value. [angr/analyses/stack_pointer_tracker.py:50-59]()
- **`Register`**: Represents a register. [angr/analyses/stack_pointer_tracker.py:86-92]()
- **`OffsetVal`**: Represents a value with an offset, typically used for stack pointer + offset. [angr/analyses/stack_pointer_tracker.py:115-123]()

The analysis is a `ForwardAnalysis` [angr/analyses/forward_analysis/forward_analysis.py:29-56]() that processes VEX IR. It observes operations that modify the stack pointer or access memory relative to it, updating its internal state to reflect the current stack pointer offset. This information is then used by other analyses, such as `CallSiteMaker` [angr/analyses/decompiler/callsite_maker.py:59-60]() to determine stack argument offsets.

```mermaid
graph TD
    A[StackPointerTracker] --> B[ForwardAnalysis];
    B --> C[StackPointerTrackerState];
    C -- "Tracks SP and memory" --> D[VEX IR Processing];
    D -- "Updates SP offset" --> C;
    C -- "Provides stack arg offsets" --> E[CallSiteMaker];
```
**Diagram: `StackPointerTracker` Data Flow**
Sources: [angr/analyses/stack_pointer_tracker.py:232-236](), [angr/analyses/stack_pointer_tracker.py:50-59](), [angr/analyses/stack_pointer_tracker.py:86-92](), [angr/analyses/stack_pointer_tracker.py:115-123](), [angr/analyses/decompiler/callsite_maker.py:59-60]()

## SSA Utilities

angr provides several utilities in `angr.utils.ssa` [angr/utils/ssa/__init__.py:1-42]() to work with AIL in SSA form. These utilities are used by various analyses, especially during decompilation.

Key utilities include:
- **`get_uses_defs`**: Collects all definitions and uses of virtual variables and temporaries within a set of AIL blocks. [angr/utils/ssa/__init__.py:179-180]()
- **`clobber_def_ids` / `clobber_def_vvars`**: Extracts virtual variable IDs or `VirtualVariable` objects that are clobbered (defined) by a statement, typically a function call. [angr/utils/ssa/__init__.py:117-137]()
- **`get_reg_offset_base_and_size` / `get_reg_offset_base`**: Translates a register offset into the base offset and size of its full register, handling architecture-specific register mappings. [angr/utils/ssa/__init__.py:66-87](), [angr/utils/ssa/__init__.py:99-114]()
- **`is_const_assignment` / `is_phi_assignment` / `is_const_vvar_load_assignment`**: Helper functions to identify specific types of assignments in AIL, useful for propagation and simplification. [angr/utils/ssa/__init__.py:40-43]()
- **`AILWhitelistExprTypeWalker`**: A specialized AIL block walker that checks if an expression contains any of the whitelisted expression types. [angr/analyses/s_propagator.py:73-82]()

These utilities are heavily used by analyses like `SPropagator` [angr/analyses/s_propagator.py:175-179]() and `GraphDephicationVVarMapping` [angr/analyses/decompiler/dephication/graph_vvar_mapping.py:55-56]() to efficiently analyze and transform AIL code.

```mermaid
graph TD
    A[SSA Utilities] --> B[get_uses_defs];
    A --> C[clobber_def_vvars];
    A --> D[get_reg_offset_base];
    A --> E[is_const_assignment];
    A --> F[AILWhitelistExprTypeWalker];
    B -- "VVar/Tmp Definitions & Uses" --> G[SPropagator];
    C -- "Clobbered Registers" --> H[SReachingDefinitions];
    D -- "Register Mapping" --> I[StackPointerTracker];
    E -- "Assignment Type Checks" --> G;
    F -- "Expression Type Filtering" --> G;
```
**Diagram: SSA Utilities and Their Consumers**
Sources: [angr/utils/ssa/__init__.py:1-42](), [angr/analyses/s_propagator.py:175-179](), [angr/analyses/decompiler/dephication/graph_vvar_mapping.py:55-56]()

Sources:
- [angr/analyses/stack_pointer_tracker.py:1-236]()
- [angr/analyses/propagator/propagator.py:1-180]()
- [angr/analyses/decompiler/callsite_maker.py:1-182]()
- [angr/analyses/s_propagator.py:1-195]()
- [angr/analyses/s_liveness/s_liveness.py:1-159]()
- [angr/utils/ssa/__init__.py:1-174]()
- [angr/analyses/s_reaching_definitions/s_rda_view.py:1-170]()
- [angr/knowledge_plugins/propagations/states.py:1-191]()
- [angr/analyses/decompiler/optimization_passes/win_stack_canary_simplifier.py:1-162]()
- [angr/analyses/decompiler/dephication/graph_vvar_mapping.py:1-171]()
- [angr/analyses/forward_analysis/forward_analysis.py:1-191]()
- [angr/codenode.py:1-205]()

---

