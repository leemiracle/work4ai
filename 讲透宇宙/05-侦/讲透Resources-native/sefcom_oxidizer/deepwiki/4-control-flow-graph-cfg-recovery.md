<!-- source: DeepWiki mcp.deepwiki.com · repo sefcom/oxidizer · page 4 Control Flow Graph (CFG) Recovery · fetched 2026-11-16 -->

# Control Flow Graph (CFG) Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/cfg/cfg_base.py](angr/analyses/cfg/cfg_base.py)
- [angr/analyses/cfg/cfg_emulated.py](angr/analyses/cfg/cfg_emulated.py)
- [angr/analyses/cfg/cfg_fast.py](angr/analyses/cfg/cfg_fast.py)
- [angr/analyses/cfg/indirect_jump_resolvers/jumptable.py](angr/analyses/cfg/indirect_jump_resolvers/jumptable.py)
- [angr/blade.py](angr/blade.py)
- [angr/codenode.py](angr/codenode.py)
- [angr/exploration_techniques/slicecutor.py](angr/exploration_techniques/slicecutor.py)
- [angr/knowledge_plugins/cfg/__init__.py](angr/knowledge_plugins/cfg/__init__.py)
- [angr/knowledge_plugins/cfg/cfg_manager.py](angr/knowledge_plugins/cfg/cfg_manager.py)
- [angr/knowledge_plugins/cfg/cfg_model.py](angr/knowledge_plugins/cfg/cfg_model.py)
- [angr/knowledge_plugins/cfg/cfg_node.py](angr/knowledge_plugins/cfg/cfg_node.py)
- [angr/knowledge_plugins/cfg/indirect_jump.py](angr/knowledge_plugins/cfg/indirect_jump.py)
- [angr/knowledge_plugins/cfg/memory_data.py](angr/knowledge_plugins/cfg/memory_data.py)
- [angr/knowledge_plugins/functions/function.py](angr/knowledge_plugins/functions/function.py)
- [angr/knowledge_plugins/functions/function_manager.py](angr/knowledge_plugins/functions/function_manager.py)
- [angr/knowledge_plugins/variables/variable_access.py](angr/knowledge_plugins/variables/variable_access.py)
- [angr/protos/cfg.proto](angr/protos/cfg.proto)
- [angr/protos/cfg_pb2.py](angr/protos/cfg_pb2.py)
- [angr/slicer.py](angr/slicer.py)
- [tests/analyses/cfg/test_jumptables.py](tests/analyses/cfg/test_jumptables.py)
- [tests/knowledge_plugins/cfg/test_cfg_manager.py](tests/knowledge_plugins/cfg/test_cfg_manager.py)

</details>



Control Flow Graph (CFG) recovery is a foundational analysis in angr that identifies code boundaries and transitions within a binary. This process transforms a flat binary blob into a structured graph of basic blocks and edges, which serves as the input for decompilation, data-flow analysis, and symbolic execution.

angr provides two primary engines for CFG recovery: `CFGFast` (static analysis) and `CFGEmulated` (symbolic execution-based). Both interface with the `KnowledgeBase` to store results in a `CFGModel` [angr/knowledge_plugins/cfg/cfg_model.py:37-56]().

### Core Components

| Component | Code Entity | Description |
| --- | --- | --- |
| **CFG Node** | `CFGNode` | Represents a basic block, SimProcedure, or Syscall at a specific address [angr/knowledge_plugins/cfg/cfg_node.py:50-73](). |
| **CFG Model** | `CFGModel` | The underlying `networkx.DiGraph` container and associated metadata like jump tables [angr/knowledge_plugins/cfg/cfg_model.py:37-88](). |
| **CFG Manager** | `CFGManager` | Manages multiple CFG models (e.g., for different libraries or analysis passes) within the `KnowledgeBase`. |
| **Function** | `Function` | A collection of `CFGNode` objects belonging to a single logical routine [angr/knowledge_plugins/functions/function.py:89-142](). |

#### Analysis Architecture
The following diagram illustrates how the CFG recovery engines interact with the project and the knowledge base.

**CFG Recovery Data Flow**
```mermaid
graph TD
    Project["angr.Project"] --> CFGFast["CFGFast (Analysis)"]
    Project --> CFGEmulated["CFGEmulated (Analysis)"]
    
    subgraph "KnowledgeBase (kb)"
        CFGManager["CFGManager"]
        FunctionManager["FunctionManager"]
        IndirectJumps["IndirectJumpsPlugin"]
    end
    
    CFGFast --> CFGModel["CFGModel (ident='fast')"]
    CFGEmulated --> CFGModel2["CFGModel (ident='emulated')"]
    
    CFGModel --> CFGNode["CFGNode (Block/SimProc)"]
    CFGModel --> IndirectJump["IndirectJump (JumpTables)"]
    
    CFGManager --> CFGModel
    FunctionManager --> Function["Function Object"]
```
**Sources:** [angr/analyses/cfg/cfg_base.py:65-93](), [angr/knowledge_plugins/cfg/cfg_model.py:37-88](), [angr/knowledge_plugins/functions/function_manager.py:59-82]()

---

### CFGFast: Static CFG Recovery
`CFGFast` is a high-performance static analysis engine. It uses a combination of recursive descent and linear scanning to identify code. It is the default engine used by the decompiler pipeline.

*   **Performance:** Uses a `PendingJobs` queue to manage discovery [angr/analyses/cfg/cfg_fast.py:135-149]().
*   **Storage:** Utilizes `SpillingFunctionDict` with an LMDB backend to handle massive binaries without exhausting RAM [angr/knowledge_plugins/functions/function_manager.py:185-200]().
*   **Native Acceleration:** Uses `SegmentList` from `rustylib` for efficient tracking of analyzed memory regions [angr/analyses/cfg/cfg_fast.py:48-48]().

For details, see [CFGFast: Static CFG Recovery](#4.1).

### CFGEmulated: Symbolic CFG Recovery
`CFGEmulated` uses forced symbolic execution to explore the binary. While significantly slower than `CFGFast`, it provides higher accuracy in resolving complex control flow and state-dependent branches.

*   **Context Sensitivity:** Supports arbitrary levels of context sensitivity (call-stack tracking) [angr/analyses/cfg/cfg_emulated.py:199-201]().
*   **Stateful:** Tracks `SimState` during traversal to resolve targets that depend on register or memory values [angr/analyses/cfg/cfg_emulated.py:102-132]().

For details, see [CFGEmulated: Symbolic CFG Recovery](#4.2).

### Indirect Jump Resolution
A critical challenge in CFG recovery is resolving indirect jumps (e.g., jump tables, virtual calls). angr employs an `IndirectJumpResolver` architecture to plug in various strategies.

*   **JumpTableResolver:** Uses the `Blade` slicer [angr/blade.py:20-44]() and `Slicecutor` [angr/exploration_techniques/slicecutor.py]() to isolate the index calculation and resolve all possible targets [angr/analyses/cfg/indirect_jump_resolvers/jumptable.py:232-253]().
*   **Specialized Resolvers:** Includes architecture-specific resolvers for MIPS, ARM, and x86 (IAT/GOT) [angr/analyses/cfg/cfg_base.py:53-53]().

For details, see [Indirect Jump Resolution](#4.3).

### Static Analysis Passes
Once a CFG is recovered, angr can perform higher-level static analyses:
*   **VFG (Value-Flow Graph):** Tracks values using Abstract Interpretation.
*   **DDG (Data Dependence Graph):** Maps data dependencies between statements.
*   **Slicing:** Uses the `Blade` engine to perform backward or forward program slicing [angr/blade.py:20-44]().

For details, see [Static Analysis Passes: VFG, DDG, and Slicing](#4.4).

### Code Entity Mapping

**CFG Entity Relationship**
```mermaid
graph LR
    subgraph "angr.knowledge_plugins.cfg"
        Node["CFGNode"] -- "belongs to" --> Model["CFGModel"]
        Model -- "stores" --> IJ["IndirectJump"]
        IJ -- "contains" --> JT["JumptableInfo"]
    end
    
    subgraph "angr.codenode"
        Node -- "wraps" --> BlockNode["BlockNode"]
        Node -- "wraps" --> HookNode["HookNode"]
    end
    
    subgraph "angr.knowledge_plugins.functions"
        Model -- "populates" --> FM["FunctionManager"]
        FM -- "contains" --> Func["Function"]
        Func -- "composed of" --> Node
    end
```
**Sources:** [angr/knowledge_plugins/cfg/cfg_node.py:50-73](), [angr/codenode.py:84-98](), [angr/knowledge_plugins/functions/function.py:89-142](), [angr/protos/cfg_pb2.py:28-46]()

---
**Sources:**
- `angr/analyses/cfg/cfg_base.py`
- `angr/analyses/cfg/cfg_fast.py`
- `angr/analyses/cfg/cfg_emulated.py`
- `angr/knowledge_plugins/cfg/cfg_model.py`
- `angr/knowledge_plugins/cfg/cfg_node.py`
- `angr/knowledge_plugins/functions/function.py`
- `angr/knowledge_plugins/functions/function_manager.py`
- `angr/blade.py`
- `angr/codenode.py`

---

