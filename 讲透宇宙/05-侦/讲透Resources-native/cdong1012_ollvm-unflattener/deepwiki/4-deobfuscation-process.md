<!-- source: DeepWiki mcp.deepwiki.com · repo cdong1012/ollvm-unflattener · page 4 Deobfuscation Process · fetched 2026-11-16 -->

# Deobfuscation Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [unflattener/binrewrite.py](unflattener/binrewrite.py)
- [unflattener/unflattener.py](unflattener/unflattener.py)

</details>



This document provides a detailed technical walkthrough of the OLLVM-unflattener's deobfuscation process, covering the step-by-step procedure from initial binary analysis to final patch application. For background information on control flow flattening as an obfuscation technique, see [Control Flow Flattening](#2).

## Overview of the Deobfuscation Pipeline

The deobfuscation process consists of a multi-stage pipeline designed to recover the original control flow from obfuscated binaries. The process follows these main stages:

1. Function identification and flattening analysis
2. Obfuscation components identification
3. Symbolic execution and state variable tracking
4. Control flow graph recovery
5. Binary rewriting
6. Patch application

```mermaid
flowchart TD
    Start([Input Binary]) --> Analysis["Function Analysis"]
    Analysis --> Identification["Identify Obfuscation Components"]
    Identification --> SymbolicExecution["Symbolic Execution"]
    SymbolicExecution --> CFGRecovery["Control Flow Graph Recovery"]
    CFGRecovery --> BinaryRewrite["Binary Rewriting"]
    BinaryRewrite --> PatchApplication["Patch Application"]
    PatchApplication --> End([Deobfuscated Binary])
    
    subgraph "Function Analysis"
      CalculateScore["Calculate Flattening Score"] --> CheckThreshold{"> 0.9?"}
      CheckThreshold -->|"Yes"| Proceed["Proceed to Deobfuscation"]
      CheckThreshold -->|"No"| Skip["Skip Function"]
    end
    
    subgraph "Identify Obfuscation Components"
      FindDispatcher["Identify Dispatcher Block"] --> FindState["Identify State Variable"]
      FindState --> FindBackbone["Identify Backbone Blocks"]
    end
```

Sources: [unflattener/unflattener.py:82-115](), [unflattener/unflattener.py:317-332]()

## 1. Function Selection and Analysis

### Flattening Score Calculation

Before attempting deobfuscation, the system first calculates a "flattening score" to determine whether a function is actually obfuscated using control flow flattening.

The score is calculated by analyzing the function's control flow graph:

```mermaid
flowchart LR
    FunctionCFG["Function CFG"] --> DominatorAnalysis["Dominator Analysis"]
    DominatorAnalysis --> BackEdgeDetection["Back Edge Detection"]
    BackEdgeDetection --> ScoreCalculation["Score Calculation"]
    ScoreCalculation --> Decision{"Score > 0.9?"}
    Decision -->|"Yes"| Deobfuscate["Proceed with Deobfuscation"]
    Decision -->|"No"| Skip["Skip Function"]
```

Sources: [unflattener/unflattener.py:22-60](), [unflattener/unflattener.py:109-112]()

The flattening score is calculated by examining the dominator relationships in the control flow graph. A high score (above 0.9) indicates that a single block (the dispatcher) dominates a large portion of the basic blocks in the function, which is characteristic of control flow flattening.

## 2. Identification of Obfuscation Components

### Dispatcher Block Identification

The dispatcher block is the central component of control flow flattening. It's identified as the block with the most predecessors in the control flow graph:

```mermaid
flowchart TD
    P1["Backbone Block 1"] -->|"Updates state"| Dispatcher
    P2["Backbone Block 2"] -->|"Updates state"| Dispatcher
    P3["Backbone Block 3"] -->|"Updates state"| Dispatcher
    P4["Backbone Block 4"] -->|"Updates state"| Dispatcher
    Dispatcher -->|"state=1"| P1
    Dispatcher -->|"state=2"| P2
    Dispatcher -->|"state=3"| P3
    Dispatcher -->|"state=4"| P4
    Prologue -->|"Initial state"| Dispatcher
```

Sources: [unflattener/unflattener.py:324-329]()

### State Variable Identification

The state variable is a critical component that determines the control flow in the flattened code. It's identified by examining the first instruction in the dispatcher block:

```
state_var_expr = dispatcher_block.lines[0].get_args_expr()[1]
```

This state variable is typically used in a comparison or switch statement to determine which basic block to execute next.

Sources: [unflattener/unflattener.py:335-337]()

### Backbone Block Identification

Backbone blocks contain the actual code from the original program. They are identified as:

1. Predecessor blocks of the predispatcher (the block that feeds into the dispatcher)
2. Blocks that end with no successors (return blocks)

```mermaid
flowchart TD
    subgraph "Flattened Control Flow"
        Prologue --> Dispatcher
        Dispatcher -->|"state=1"| BackboneBlock1["Backbone Block 1"]
        Dispatcher -->|"state=2"| BackboneBlock2["Backbone Block 2"]
        Dispatcher -->|"state=3"| BackboneBlock3["Backbone Block 3"]
        BackboneBlock1 -->|"Updates state"| PreDispatcher["Pre-Dispatcher"]
        BackboneBlock2 -->|"Updates state"| PreDispatcher
        BackboneBlock3 --> ReturnBlock["Return Block (No Successors)"]
        PreDispatcher --> Dispatcher
    end
```

Sources: [unflattener/unflattener.py:187-229]()

## 3. Symbolic Execution and State Variable Tracking

After identifying the key components, the deobfuscator uses symbolic execution to trace the control flow through the function:

### Execution Queue and Tracing

1. Initialize a symbolic execution engine
2. Start from the function entry point
3. Trace execution through the function, tracking state variable values
4. Create a mapping of state values to basic blocks
5. Build a state order map showing transitions between states

The execution queue maintains a list of locations to process, along with the current state values and symbolic engine state.

```mermaid
flowchart TD
    InitSymbols["Initialize Symbols"] --> ExecQueue["Create Execution Queue"]
    ExecQueue --> ProcessLoc["Process Location"]
    ProcessLoc --> BackboneCheck{"Is Backbone?"}
    BackboneCheck -->|"Yes"| UpdateState["Update State Value"]
    BackboneCheck -->|"No"| CheckPredispatcher{"Is Predispatcher?"}
    UpdateState --> TrackState["Track State to Block Map"]
    CheckPredispatcher -->|"Yes"| EvalNextState["Evaluate Next State"]
    CheckPredispatcher -->|"No"| SymbExBlock["Symbolically Execute Block"]
    EvalNextState --> UpdateStateMap["Update State Order Map"]
    SymbExBlock --> HandleResult{"Result Type?"}
    HandleResult -->|"ExprCond"| ProcessBranch["Process Conditional Branch"]
    HandleResult -->|"Other"| UpdateSuccessors["Update Successors Map"]
    ProcessBranch --> QueueFalsePath["Queue False Path"]
    ProcessBranch --> ContinueTruePath["Continue with True Path"]
    UpdateSuccessors --> UpdateLoc["Update Current Location"]
    QueueFalsePath --> ProcessLoc
    ContinueTruePath --> ProcessLoc
    UpdateLoc --> ProcessLoc
```

Sources: [unflattener/unflattener.py:342-454]()

### Special Block Handling

The symbolic execution handles several special cases:

1. **Conditional Blocks**: Blocks with CMOV instructions that represent original conditional branches
2. **Call Instructions**: Special handling to follow calls to other functions
3. **Backbone Blocks**: Tracking the state variable values for each backbone block

```
# Sample code for symbolic execution of a block
symbex_expr_result = self.symbex_block(symbex_engine, curr_loc)

# Handle conditional branches
if isinstance(symbex_expr_result, ExprCond):
    # Evaluate both paths
    cond_true = {symbex_expr_result.cond: ExprInt(1, 32)}
    cond_false = {symbex_expr_result.cond: ExprInt(0, 32)}
    addr_true = expr_simp(symbex_engine.eval_expr(symbex_expr_result.replace_expr(cond_true), {}))
    addr_false = expr_simp(symbex_engine.eval_expr(symbex_expr_result.replace_expr(cond_false), {}))
```

Sources: [unflattener/unflattener.py:231-315](), [unflattener/unflattener.py:422-454]()

## 4. Control Flow Graph Recovery

### State Mapping and Reconstruction

The symbolic execution produces two key data structures:

1. **State Order Map**: Maps each state value to its possible next states
2. **State to LocKey Map**: Maps each state value to the corresponding basic blocks

These maps are used to reconstruct the original control flow:

```mermaid
graph TD
    subgraph "Data Structures"
        StateOrderMap["State Order Map<br>Current State → Next States"]
        StateToLocKeyMap["State to LocKey Map<br>State Value → Basic Blocks"]
    end
    
    subgraph "Original Control Flow"
        EntryBlock["Entry Block (State 0)"] --> Block1["Block 1 (State 1)"]
        Block1 --> Block2["Block 2 (State 2)"]
        Block2 --> Block3["Block 3 (State 3)"]
        Block2 --> Block4["Block 4 (State 4)"]
        Block3 --> ExitBlock["Exit Block (State 5)"]
        Block4 --> ExitBlock
    end
    
    StateOrderMap -->|"Reconstructs"| OriginalFlow["Original Control Flow"]
    StateToLocKeyMap -->|"Maps States to Basic Blocks"| OriginalFlow
```

Sources: [unflattener/unflattener.py:463-496]()

## 5. Binary Rewriting

### Block Reordering

Once the original control flow is recovered, the system rewrites the binary by:

1. Reordering blocks to match the original control flow
2. Inserting proper branch instructions between blocks
3. Removing dispatcher-related code

```mermaid
flowchart TD
    Initialize["Initialize Relocation Address"] --> ProcessQueue["Process State Queue"]
    ProcessQueue --> RelocateBlocks["Relocate Block Instructions"]
    RelocateBlocks --> HandleNextState{"Next States?"}
    HandleNextState -->|"None (Return)"| End["End Process"]
    HandleNextState -->|"One"| InsertJump["Insert Jump if Needed"]
    HandleNextState -->|"Two (Conditional)"| HandleCondition["Handle Conditional Branch"]
    InsertJump --> UpdateState["Update Current State"]
    HandleCondition --> QueueFalseState["Queue False Path State"]
    HandleCondition --> SetTrueState["Set True Path as Next State"]
    UpdateState --> ProcessQueue
    QueueFalseState --> ProcessQueue
    SetTrueState --> UpdateState
```

Sources: [unflattener/binrewrite.py:105-220]()

### Instruction Rewriting

Each instruction is relocated to its new position. Special handling is required for:

1. Jump instructions (JMP, Jcc)
2. Call instructions
3. RIP-relative addressing in x64 binaries

The relocations are stored in a map for use during patch generation.

```
# Sample code for instruction relocation
self.rewrite_instructions[curr_reloc_address] = RewriteInstruction(instruction_str, instruction.offset, curr_reloc_address)
self.reloc_map[instruction.offset] = curr_reloc_address
```

Sources: [unflattener/binrewrite.py:153-161](), [unflattener/binrewrite.py:8-61]()

### Patch Generation

The final step in binary rewriting is generating a patch that can be applied to the binary:

```mermaid
flowchart TD
    SortInstructions["Sort Instructions by Address"] --> ProcessInstructions["Process Each Instruction"]
    ProcessInstructions --> CheckManualJmp{"Manual Jump?"}
    CheckManualJmp -->|"Yes"| RecalculateDestination["Recalculate Jump Destination"]
    CheckManualJmp -->|"No"| UseOriginalAsm["Use Original Assembly"]
    RecalculateDestination --> GenerateEncoding["Generate Instruction Encoding"]
    UseOriginalAsm --> AppendToPatch["Append to Patch"]
    GenerateEncoding --> PadWithNops["Pad with NOPs if Needed"]
    PadWithNops --> AppendToPatch
    AppendToPatch --> FinalPatch["Return Final Patch"]
```

Sources: [unflattener/binrewrite.py:221-256]()

## 6. Patch Application

The final stage is applying the generated patches to the binary:

1. Create a copy of the original binary
2. For each function to be deobfuscated:
   - Fill the function's original space with INT3 (0xCC) instructions
   - Write the patch at the function's start address

```python
# Sample patch application procedure
out_file = open(out_filename, 'wb')
in_file = open(self.original_filename, 'rb')
out_file.write(in_file.read())
in_file.close()

for patch_data in patch_data_list:
    patch, func_interval = patch_data
    func_start = func_interval.hull()[0]
    # Fill original function with INT3 instructions
    for i in range(func_interval.hull()[0], func_interval.hull()[1]):
        out_file.seek(i - self.binary_base_va)
        out_file.write(b"\xCC")
    # Write the patch
    out_file.seek(func_start - self.binary_base_va)
    out_file.write(patch)
```

Sources: [unflattener/unflattener.py:507-532]()

## Deobfuscation Modes

The unflattener supports two primary deobfuscation modes:

1. **Single Function Mode**: Deobfuscates a single specified function
2. **Recursive Mode**: Recursively identifies and deobfuscates all functions called from the target function

```mermaid
flowchart TD
    Start["Start Deobfuscation"] --> ModeSelect{"Mode?"}
    ModeSelect -->|"Single Function"| SingleUnflat["Unflatten Single Function"]
    ModeSelect -->|"Recursive"| InitQueue["Initialize Function Queue"]
    
    SingleUnflat --> GeneratePatch["Generate Patch"]
    InitQueue --> ProcessQueue["Process Function Queue"]
    ProcessQueue --> QueueEmpty{"Queue Empty?"}
    QueueEmpty -->|"No"| DequeueFunc["Dequeue Function"]
    QueueEmpty -->|"Yes"| AllPatches["Collect All Patches"]
    
    DequeueFunc --> CheckProcessed{"Already Processed?"}
    CheckProcessed -->|"Yes"| ProcessQueue
    CheckProcessed -->|"No"| UnflattenFunc["Unflatten Function"]
    
    UnflattenFunc --> Success{"Success?"}
    Success -->|"Yes"| AddPatch["Add Patch to List"]
    Success -->|"No"| MarkProcessed["Mark as Processed"]
    
    AddPatch --> MarkProcessed
    MarkProcessed --> ProcessQueue
    
    AllPatches --> ApplyPatches["Apply All Patches"]
    GeneratePatch --> ApplyPatches
    ApplyPatches --> End["End Deobfuscation"]
```

Sources: [unflattener/unflattener.py:82-115](), [unflattener/unflattener.py:117-147]()

## Deobfuscation Process: Complete System View

The following diagram shows how the entire deobfuscation process fits together:

```mermaid
graph TD
    ObfuscatedBinary["Obfuscated Binary"] --> Unflattener["Unflattener<br>unflattener.py"]
    
    subgraph "Stage 1: Analysis"
        FunctionAnalysis["Function Analysis<br>calc_flattening_score()"] --> ComponentIdentification["Component Identification<br>find_backbone_blocks()"]
    end
    
    subgraph "Stage 2: CFG Recovery"
        SymbolicExecution["Symbolic Execution<br>symbex_block()"] --> ControlFlowRecovery["Control Flow Recovery<br>recover_CFG()"]
    end
    
    subgraph "Stage 3: Binary Rewriting"
        BinaryRewriter["BinaryRewriter<br>binrewrite.py"] --> BlockReordering["Block Reordering<br>reorder_blocks()"]
        BlockReordering --> PatchGeneration["Patch Generation<br>generate_patch()"]
    end
    
    Unflattener --> FunctionAnalysis
    ComponentIdentification --> SymbolicExecution
    ControlFlowRecovery --> BinaryRewriter
    PatchGeneration --> PatchApplication["Patch Application<br>apply_patches()"]
    
    PatchApplication --> DeobfuscatedBinary["Deobfuscated Binary"]
```

Sources: [unflattener/unflattener.py:317-505](), [unflattener/unflattener.py:507-532](), [unflattener/binrewrite.py:63-256]()

## Key Data Structures

The deobfuscation process relies on several key data structures:

| Data Structure | Purpose | Location |
|----------------|---------|----------|
| `state_order_map` | Maps state values to next possible states | `unflattener.py`, created during symbolic execution |
| `state_to_lockey_map` | Maps state values to basic blocks | `unflattener.py`, created during symbolic execution |
| `backbone_loc_list` | List of backbone blocks to keep | `unflattener.py`, identified by `find_backbone_blocks()` |
| `reloc_map` | Maps original offsets to new offsets | `binrewrite.py`, created during block reordering |
| `rewrite_instructions` | Stores instructions with old and new offsets | `binrewrite.py`, created during block reordering |
| `exec_queue` | Queue for symbolic execution paths | `unflattener.py`, used during symbolic execution |

Sources: [unflattener/unflattener.py:343-361](), [unflattener/binrewrite.py:79-85]()

## Conclusion

The deobfuscation process in the OLLVM-unflattener transforms obfuscated code back into its original form by:

1. Identifying the control flow flattening structures
2. Using symbolic execution to trace execution paths
3. Reconstructing the original control flow graph
4. Generating and applying patches to transform the binary

For more information on how the individual components like CFG recovery or symbolic execution work in detail, see [CFG Recovery](#4.1) and [Symbolic Execution](#4.2) respectively.

---

