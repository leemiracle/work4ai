<!-- source: DeepWiki mcp.deepwiki.com · repo w00tzenheimer/d810-ng · page 5 Advanced Analysis Techniques · fetched 2026-11-16 -->

# Advanced Analysis Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/d810/expr/emulator.py](src/d810/expr/emulator.py)
- [src/d810/hexrays/cfg_utils.py](src/d810/hexrays/cfg_utils.py)
- [src/d810/hexrays/deferred_modifier.py](src/d810/hexrays/deferred_modifier.py)
- [src/d810/hexrays/ida_utils.py](src/d810/hexrays/ida_utils.py)
- [src/d810/hexrays/tracker.py](src/d810/hexrays/tracker.py)
- [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py](src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py)
- [src/d810/optimizers/microcode/flow/flattening/fix_pred_cond_jump_block.py](src/d810/optimizers/microcode/flow/flattening/fix_pred_cond_jump_block.py)
- [src/d810/optimizers/microcode/flow/flattening/generic.py](src/d810/optimizers/microcode/flow/flattening/generic.py)
- [src/d810/optimizers/microcode/flow/handler.py](src/d810/optimizers/microcode/flow/handler.py)
- [src/d810/optimizers/microcode/flow/jumps/handler.py](src/d810/optimizers/microcode/flow/jumps/handler.py)
- [src/d810/optimizers/microcode/handler.py](src/d810/optimizers/microcode/handler.py)
- [src/d810/optimizers/microcode/instructions/early/mem_read.py](src/d810/optimizers/microcode/instructions/early/mem_read.py)
- [src/d810/optimizers/microcode/instructions/handler.py](src/d810/optimizers/microcode/instructions/handler.py)
- [src/d810/optimizers/microcode/instructions/peephole/fold_readonlydata.py](src/d810/optimizers/microcode/instructions/peephole/fold_readonlydata.py)
- [src/d810/optimizers/microcode/instructions/peephole/local_const_propagation.py](src/d810/optimizers/microcode/instructions/peephole/local_const_propagation.py)
- [tests/system/runtime/test_optimizer_prefiltering.py](tests/system/runtime/test_optimizer_prefiltering.py)

</details>



## Purpose and Scope

This page provides an overview of D810-ng's sophisticated analysis capabilities that go beyond simple pattern matching. These techniques enable function-wide reasoning, symbolic execution, and complex control flow reconstruction. The advanced analysis methods covered here include:

- **Dataflow Analysis**: Forward propagation of constant values across basic blocks.
- **Symbolic Execution**: Using Z3 to reason about expression equivalence.
- **Microcode Emulation**: Simulating instruction execution to resolve dynamic values.
- **Control Flow Analysis**: Reconstructing obfuscated control flow graphs.

For implementation details of specific techniques, see:
- Constant propagation implementation: [Constant Propagation](#5.1)
- Control flow unflattening: [Control Flow Unflattening](#5.2)
- Z3 symbolic analysis: [Z3 Symbolic Analysis](#5.3)
- Microcode emulation: [Microcode Emulation](#5.4)
- CFG utilities: [CFG Utilities](#5.5)

---

## Analysis Technique Categories

D810-ng's advanced analyses fall into major categories addressing different aspects of deobfuscation:

| Category | Technique | Primary Class | Purpose |
|----------|-----------|---------------|---------|
| **Dataflow** | Constant Propagation | `StackVariableConstantPropagationRule` | Track constant values across blocks |
| **Symbolic** | Z3 Equivalence Checking | `z3_check_mop_equality` | Prove expression equivalence |
| **Symbolic** | Microcode Emulation | `MicroCodeInterpreter` | Simulate execution to resolve values |
| **Control Flow** | Dispatcher Unflattening | `GenericUnflatteningRule` | Recover original control flow |
| **Control Flow** | CFG Manipulation | `cfg_utils.py` functions | Safely modify control flow graphs |

Sources: [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py:36-40](), [src/d810/expr/emulator.py:35-56](), [src/d810/hexrays/cfg_utils.py:1-19](), [src/d810/optimizers/microcode/flow/flattening/generic.py:388-390]()

---

## Architecture Overview: Analysis Pipeline

The diagram below bridges the natural language concepts of deobfuscation to the specific code entities responsible for them.

Title: Analysis Pipeline Integration
```mermaid
graph TB
    subgraph Input["Hex-Rays Microcode"]
        MBA["mba_t<br/>Function"]
        BLK["mblock_t<br/>Basic Block"]
        INS["minsn_t<br/>Instruction"]
    end
    
    subgraph DataflowAnalysis["Dataflow Analysis Layer"]
        CPROP["StackVariableConstantPropagationRule"]
        GENSET["GEN/KILL Semantics"]
        FIXPOINT["_run_on_function fixed-point"]
    end
    
    subgraph SymbolicExecution["Symbolic Execution Layer"]
        EMULATOR["MicroCodeInterpreter"]
        ENV["MicroCodeEnvironment"]
        TRACKER["MopTracker / MopHistory"]
    end
    
    subgraph ControlFlowLayer["Control Flow Analysis"]
        CFGUTILS["cfg_utils.py"]
        UNFLATTEN["GenericUnflatteningRule"]
        DEFERRED["DeferredGraphModifier"]
    end
    
    subgraph Support["Supporting Infrastructure"]
        AST["AstNode System"]
        Z3CONV["z3_utils.py"]
        MOPMAP["MopMapping"]
    end
    
    MBA --> CPROP
    BLK --> CPROP
    INS --> EMULATOR
    
    CPROP --> GENSET
    GENSET --> FIXPOINT
    FIXPOINT --> ENV
    
    EMULATOR --> ENV
    ENV --> MOPMAP
    
    INS --> AST
    AST --> Z3CONV
    
    MBA --> CFGUTILS
    BLK --> UNFLATTEN
    UNFLATTEN --> DEFERRED
    DEFERRED --> CFGUTILS
    
    EMULATOR --> UNFLATTEN
    TRACKER --> UNFLATTEN
```

Sources: [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py:155-185](), [src/d810/expr/emulator.py:655-660](), [src/d810/hexrays/deferred_modifier.py:42-51](), [src/d810/hexrays/tracker.py:158-173]()

---

## Dataflow Analysis: Forward Constant Propagation

Dataflow analysis is implemented via `StackVariableConstantPropagationRule`, which performs function-wide propagation of stack variables that hold unique constants.

### GEN/KILL and Fixed-Point Iteration
The analysis performs a forward data-flow pass to discover constants. It uses a fixed-point iteration strategy in `_run_on_function` [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py:155-166]() to safely handle optimizations that might invalidate instruction iterators.

Title: Constant Propagation Dataflow
```mermaid
graph LR
    subgraph Logic["Transfer Function"]
        IN["IN[block] Constants"]
        GEN["GEN: mov %var, #const"]
        KILL["KILL: mop_def of %var"]
        OUT["OUT[block] Constants"]
    end

    IN --> GEN
    GEN --> KILL
    KILL --> OUT
```

- **GEN**: When an instruction assigns a constant to a stack variable [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py:7-13]().
- **KILL**: When a variable is redefined with a non-constant value.
- **Propagation**: Only specific opcodes in `ALLOW_PROPAGATION_OPCODES` are candidates for folding [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py:50-92]().

Sources: [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py:3-13](), [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py:187-195]()

---

## Control Flow Recovery

D810-ng provides specialized infrastructure for unflattening control flow, particularly targeting O-LLVM and similar obfuscators.

### Deferred Graph Modification
To prevent issues when modifying the CFG during iteration, D810-ng uses a `DeferredGraphModifier` [src/d810/hexrays/deferred_modifier.py:4-11](). This queues modifications (like `block_goto_change` or `block_convert_to_goto`) and applies them atomically after analysis.

### Dispatcher Resolution
Rules like `FixPredecessorOfConditionalJumpBlock` [src/d810/optimizers/microcode/flow/flattening/fix_pred_cond_jump_block.py:165-175]() analyze predecessors to determine if a conditional jump always takes a specific path. This uses `MopTracker` and `MopHistory` [src/d810/hexrays/tracker.py:34-45]() to trace the values of state variables back through the CFG.

Sources: [src/d810/hexrays/deferred_modifier.py:13-20](), [src/d810/optimizers/microcode/flow/flattening/generic.py:9-17](), [src/d810/optimizers/microcode/flow/flattening/fix_pred_cond_jump_block.py:1-14]()

---

## Microcode Emulation and Symbolic Analysis

### MicroCodeInterpreter
The `MicroCodeInterpreter` [src/d810/expr/emulator.py:655]() evaluates microcode instructions against a `MicroCodeEnvironment`. It handles arithmetic, bitwise operations, and control flow.

- **Synthetic Values**: `SyntheticCallReturnCache` [src/d810/expr/emulator.py:88-93]() provides stable return values for calls to enable symbolic propagation through pointer chains.
- **Read-only Folding**: `FoldReadonlyDataRule` [src/d810/optimizers/microcode/instructions/peephole/fold_readonlydata.py:114-126]() leverages segment information to replace loads from `.rodata` with immediate constants.

### Z3 Integration
D810-ng integrates Z3 to prove expression equivalence. This is primarily used in instruction-level rules to simplify complex MBA (Mixed Boolean-Arithmetic) expressions.

Sources: [src/d810/expr/emulator.py:174-185](), [src/d810/optimizers/microcode/instructions/peephole/fold_readonlydata.py:7-19](), [src/d810/expr/emulator.py:34-39]()

---

## CFG Utilities

The `cfg_utils.py` module contains critical helpers for manipulating the Microcode Block Graph (MBA).

| Function | Description |
|----------|-------------|
| `safe_verify` | Runs `mba.verify(True)` and captures diagnostic artifacts on failure [src/d810/hexrays/cfg_utils.py:133-142](). |
| `create_block` | Creates a new micro-block and handles serial assignment [src/d810/optimizers/microcode/flow/flattening/generic.py:38](). |
| `duplicate_block` | Clones an existing block for unflattening [src/d810/hexrays/tracker.py:15](). |
| `get_stack_var_name` | Returns a stable human-readable name for stack variables [src/d810/hexrays/cfg_utils.py:92-97](). |

Sources: [src/d810/hexrays/cfg_utils.py:133-152](), [src/d810/hexrays/cfg_utils.py:192-208](), [src/d810/hexrays/tracker.py:112-121]()

---

