<!-- source: DeepWiki mcp.deepwiki.com · repo w00tzenheimer/d810-ng · page 4 Optimization Framework · fetched 2026-11-16 -->

# Optimization Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/d810/core/project.py](src/d810/core/project.py)
- [src/d810/expr/emulator.py](src/d810/expr/emulator.py)
- [src/d810/hexrays/hexrays_formatters.py](src/d810/hexrays/hexrays_formatters.py)
- [src/d810/hexrays/hexrays_hooks.py](src/d810/hexrays/hexrays_hooks.py)
- [src/d810/hexrays/ida_utils.py](src/d810/hexrays/ida_utils.py)
- [src/d810/manager.py](src/d810/manager.py)
- [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py](src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py)
- [src/d810/optimizers/microcode/flow/handler.py](src/d810/optimizers/microcode/flow/handler.py)
- [src/d810/optimizers/microcode/flow/jumps/handler.py](src/d810/optimizers/microcode/flow/jumps/handler.py)
- [src/d810/optimizers/microcode/handler.py](src/d810/optimizers/microcode/handler.py)
- [src/d810/optimizers/microcode/instructions/early/mem_read.py](src/d810/optimizers/microcode/instructions/early/mem_read.py)
- [src/d810/optimizers/microcode/instructions/handler.py](src/d810/optimizers/microcode/instructions/handler.py)
- [src/d810/optimizers/microcode/instructions/peephole/fold_readonlydata.py](src/d810/optimizers/microcode/instructions/peephole/fold_readonlydata.py)
- [src/d810/optimizers/microcode/instructions/peephole/local_const_propagation.py](src/d810/optimizers/microcode/instructions/peephole/local_const_propagation.py)
- [tests/system/runtime/test_optimizer_prefiltering.py](tests/system/runtime/test_optimizer_prefiltering.py)
- [tests/unit/test_project_context.py](tests/unit/test_project_context.py)

</details>



## Purpose and Scope

This page provides an overview of D810's two-tier optimization framework that transforms Hex-Rays microcode to remove obfuscation patterns. The framework consists of **instruction-level optimizers** that simplify individual microcode instructions and **block-level optimizers** that perform dataflow analysis and control flow restructuring across entire basic blocks or functions.

For detailed information about specific optimizer types, see:
- [Instruction-Level Optimization](#4.1) for pattern matching, peephole rules, and Z3-based simplification
- [Block-Level Optimization](#4.2) for constant propagation and control flow unflattening
- [Pattern Matching System](#4.3) for signature-based rule matching
- [Peephole Optimization Rules](#4.4) for specific simplification rules

The integration with Hex-Rays is covered in [Hex-Rays Integration](#3.2). For information on how rules are discovered and registered, see [Registry and Auto-Registration](#6.1).

## Architecture Overview

The optimization framework is built on a **manager-orchestrated, rule-based architecture** where `D810Manager` coordinates two parallel optimization engines that hook into Hex-Rays decompilation pipeline at strategic maturity levels.

### Optimization System Entities
The following diagram maps high-level system components to their corresponding code entities within the `d810` codebase.

```mermaid
graph TB
    subgraph D810Manager_Space["D810Manager [src/d810/manager.py]"]
        MGR_CLASS["D810Manager"]
        MGR_STATS["stats: OptimizationStatistics"]
        MGR_INS["instruction_optimizer: InstructionOptimizerManager"]
        MGR_BLK["block_optimizer: BlockOptimizerManager"]
        MGR_CTREE["ctree_optimizer: CtreeOptimizerManager"]
    end
    
    subgraph Instruction_Space["Instruction Layer [src/d810/hexrays/hexrays_hooks.py]"]
        INS_MGR_CLASS["InstructionOptimizerManager"]
        INS_OPTS["instruction_optimizers: list[InstructionOptimizer]"]
        INS_REWRITE["_rewrite_seen: dict[int, set[int]]"]
    end
    
    subgraph Block_Space["Block Layer [src/d810/hexrays/hexrays_hooks.py]"]
        BLK_MGR_CLASS["BlockOptimizerManager"]
        BLK_RULES["cfg_rules: set[FlowOptimizationRule]"]
    end
    
    MGR_CLASS -- "orchestrates" --> INS_MGR_CLASS
    MGR_CLASS -- "orchestrates" --> BLK_MGR_CLASS
    INS_MGR_CLASS -- "manages" --> INS_OPTS
    BLK_MGR_CLASS -- "manages" --> BLK_RULES
```

**Sources:** [src/d810/manager.py:114-141](), [src/d810/hexrays/hexrays_hooks.py:136-165](), [src/d810/hexrays/hexrays_hooks.py:259-272]()

## Two-Tier Optimization Model

D810's optimization framework operates at two distinct levels, each addressing different types of obfuscation:

| Tier | Manager Class | Base Class | Granularity | Primary Use Cases |
|------|---------------|------------|-------------|-------------------|
| **Instruction-Level** | `InstructionOptimizerManager` | `ida_hexrays.optinsn_t` | Single `minsn_t` | Pattern matching, constant folding, expression simplification, MBA simplification |
| **Block-Level** | `BlockOptimizerManager` | `ida_hexrays.optblock_t` | Entire `mblock_t` or CFG | Constant propagation, control flow unflattening, dispatcher resolution |

### Instruction-Level Optimization

The instruction-level tier processes microcode instructions one at a time, applying transformations that simplify expressions without requiring broader context. This includes:

- **Pattern matching**: Signature-based detection of obfuscated expressions via `PatternOptimizer` [src/d810/hexrays/hexrays_hooks.py:127-129]().
- **Peephole optimization**: Local simplifications like constant folding via `PeepholeOptimizer` [src/d810/hexrays/hexrays_hooks.py:130-132]().
- **Z3 symbolic analysis**: Proving expression equivalence using SMT solving via `Z3Optimizer` [src/d810/hexrays/hexrays_hooks.py:133]().
- **Early optimization**: Transformations during initial maturity stages via `EarlyOptimizer` [src/d810/hexrays/hexrays_hooks.py:123-124]().

The `InstructionOptimizerManager` maintains a list of `instruction_optimizers` [src/d810/hexrays/hexrays_hooks.py:163](), each responsible for different transformation types.

**Sources:** [src/d810/hexrays/hexrays_hooks.py:117-133](), [src/d810/hexrays/hexrays_hooks.py:136-165]()

### Block-Level Optimization

The block-level tier analyzes control flow and data flow across basic blocks, enabling transformations that require broader context. These rules implement the `FlowOptimizationRule` base class [src/d810/optimizers/microcode/flow/handler.py:31]().

- **Constant propagation**: Tracking constant values through the function, such as `StackVariableConstantPropagationRule` [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py:36]().
- **Control flow unflattening**: Recovering natural control flow from dispatcher-based obfuscation.
- **CFG restructuring**: Modifying block successors and duplicating blocks.

**Sources:** [src/d810/hexrays/hexrays_hooks.py:259-339](), [src/d810/optimizers/microcode/flow/handler.py:31-71]()

## Optimization Managers

Both optimization managers follow the Hex-Rays extension pattern by inheriting from built-in optimizer base classes and implementing the `func()` callback method.

### Manager Responsibilities and Code Hooks

The following diagram bridges the functional responsibilities to the specific methods and data structures used to implement them.

```mermaid
graph LR
    subgraph InsMgr_Code["InstructionOptimizerManager [src/d810/hexrays/hexrays_hooks.py]"]
        INS_FUNC["func(blk, ins): int<br/>- Entry point for Hex-Rays"]
        INS_OPT["optimize(blk, ins): int<br/>- Dispatches to sub-optimizers"]
        INS_CYCLE["_rewrite_seen: dict<br/>- Prevents Rule A->B->A cycles"]
    end
    
    subgraph BlkMgr_Code["BlockOptimizerManager [src/d810/hexrays/hexrays_hooks.py]"]
        BLK_FUNC["func(blk): int<br/>- Entry point for Hex-Rays"]
        BLK_RULES_SET["cfg_rules: set[FlowOptimizationRule]"]
    end
    
    subgraph Stats_Code["OptimizationStatistics [src/d810/core/stats.py]"]
        STATS_OBJ["stats: OptimizationStatistics"]
    end

    INS_FUNC -- "calls" --> INS_OPT
    INS_OPT -- "updates" --> INS_CYCLE
    INS_OPT -- "records" --> STATS_OBJ
    BLK_FUNC -- "iterates" --> BLK_RULES_SET
    BLK_FUNC -- "records" --> STATS_OBJ
```

**Sources:** [src/d810/hexrays/hexrays_hooks.py:136-246](), [src/d810/hexrays/hexrays_hooks.py:259-338]()

## Maturity-Based Execution

D810 leverages Hex-Rays' **microcode maturity levels** to apply optimizations at strategic points. Different maturity levels represent progressive refinement stages.

### Maturity Level Constants

Hex-Rays defines key maturity levels used throughout the framework:

| Maturity | Value | Description | D810 Usage |
|----------|-------|-------------|------------|
| `MMAT_GENERATED` | 0 | Initial microcode generation | `DEFAULT_OPTIMIZATION_EARLY_MATURITIES` [src/d810/hexrays/hexrays_hooks.py:106]() |
| `MMAT_PREOPTIMIZED` | 1 | After initial cleanup | `DEFAULT_OPTIMIZATION_PATTERN_MATURITIES` [src/d810/hexrays/hexrays_hooks.py:93-98]() |
| `MMAT_LOCOPT` | 2 | Local optimization complete | Most instruction optimizations |
| `MMAT_CALLS` | 3 | Call analysis complete | Constant propagation [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py:97]() |
| `MMAT_GLBOPT1` | 10 | First global optimization | Pattern, peephole, Z3 |
| `MMAT_GLBOPT2` | 11 | Second global optimization | `DEFAULT_OPTIMIZATION_PEEPHOLE_MATURITIES` [src/d810/hexrays/hexrays_hooks.py:107-113]() |

### Maturity Tracking

The `InstructionOptimizerManager` tracks the current maturity level and updates the `current_maturity` attribute [src/d810/hexrays/hexrays_hooks.py:144](). When the maturity changes, it updates the `cur_maturity` of all registered `instruction_optimizers` [src/d810/hexrays/hexrays_hooks.py:199]().

**Sources:** [src/d810/hexrays/hexrays_hooks.py:93-115](), [src/d810/hexrays/hexrays_hooks.py:194-200]()

## Rule Discovery and Application

The optimization framework uses a **registry-based rule discovery system** combined with **project-based configuration**.

### Rule Application Sequence

When Hex-Rays invokes the optimization callbacks, the managers follow a defined sequence:

#### Instruction-Level Application
1. **Maturity Check**: `InstructionOptimizerManager.func` checks if the current maturity is tracked [src/d810/hexrays/hexrays_hooks.py:183-200]().
2. **Optimizer Iteration**: `InstructionOptimizerManager.optimize` iterates through `_active_optimizers` [src/d810/hexrays/hexrays_hooks.py:213]().
3. **Rule Execution**: Each optimizer calls `get_optimized_instruction` [src/d810/hexrays/hexrays_hooks.py:214]().
4. **Cycle Detection**: The manager uses `_rewrite_seen` and `hash_minsn` to detect and break infinite rewrite loops [src/d810/hexrays/hexrays_hooks.py:154-157]().
5. **Instruction Swap**: If a new instruction is returned, it is swapped into the microcode [src/d810/hexrays/hexrays_hooks.py:231]().

#### Block-Level Application
1. **Priority Sorting**: `FlowOptimizationRule` instances have a `priority` [src/d810/optimizers/microcode/flow/handler.py:76]().
2. **Rule Selection**: `BlockOptimizerManager.func` iterates through `cfg_rules` [src/d810/hexrays/hexrays_hooks.py:303]().
3. **Execution**: The manager calls `rule.optimize(blk)` [src/d810/hexrays/hexrays_hooks.py:310]().
4. **Termination**: If `nb_patches > 0`, the manager stops and returns the patch count to Hex-Rays [src/d810/hexrays/hexrays_hooks.py:311-316]().

**Sources:** [src/d810/hexrays/hexrays_hooks.py:213-243](), [src/d810/hexrays/hexrays_hooks.py:302-317](), [src/d810/optimizers/microcode/flow/handler.py:21-29]()

## Integration with Hex-Rays

The optimization framework integrates with Hex-Rays through three primary mechanisms:

### 1. Optimizer Base Classes
D810's managers extend Hex-Rays' built-in optimizer interfaces:
- `InstructionOptimizerManager` extends `ida_hexrays.optinsn_t` [src/d810/hexrays/hexrays_hooks.py:136]().
- `BlockOptimizerManager` extends `ida_hexrays.optblock_t` [src/d810/hexrays/hexrays_hooks.py:259]().

### 2. Installation and Removal
Managers are registered with Hex-Rays using the `install()` method:
```python
# From src/d810/manager.py:211-213
self.instruction_optimizer.install()
self.block_optimizer.install()
```
Removal is performed via `remove()` when the plugin is stopped [src/d810/manager.py:231-233]().

### 3. Decompilation Event Hooks
The `HexraysDecompilationHook` class [src/d810/hexrays/hexrays_hooks.py:346]() extends `ida_hexrays.Hexrays_Hooks` to receive notifications about decompilation lifecycle events, such as `maturity` changes [src/d810/hexrays/hexrays_hooks.py:377]().

**Sources:** [src/d810/manager.py:211-233](), [src/d810/hexrays/hexrays_hooks.py:346-388]()

## Usage Statistics and Profiling

The optimization framework maintains detailed usage statistics and optional profiling information:

- **Statistics Collection**: `D810Manager` initializes an `OptimizationStatistics` object [src/d810/manager.py:116](). Managers update this object during successful optimizations [src/d810/hexrays/hexrays_hooks.py:237]().
- **Performance Profiling**: `D810Manager` supports both `pyinstrument` and `cProfile` [src/d810/manager.py:128-133](). Profiling can be started and stopped via `start_profiling` and `stop_profiling` [src/d810/manager.py:176-191]().

**Sources:** [src/d810/manager.py:114-141](), [src/d810/manager.py:176-209]()

---

