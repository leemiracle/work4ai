<!-- source: DeepWiki mcp.deepwiki.com · repo angr/angr · extra page Backward Slicing · fetched 2026-11-16 -->

# Backward Slicing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/__init__.py](angr/analyses/__init__.py)
- [angr/analyses/backward_slice.py](angr/analyses/backward_slice.py)
- [angr/analyses/binary_optimizer.py](angr/analyses/binary_optimizer.py)
- [angr/analyses/bindiff.py](angr/analyses/bindiff.py)
- [angr/analyses/boyscout.py](angr/analyses/boyscout.py)
- [angr/analyses/calling_convention/__init__.py](angr/analyses/calling_convention/__init__.py)
- [angr/analyses/cdg.py](angr/analyses/cdg.py)
- [angr/analyses/cfg/indirect_jump_resolvers/jumptable.py](angr/analyses/cfg/indirect_jump_resolvers/jumptable.py)
- [angr/analyses/datagraph_meta.py](angr/analyses/datagraph_meta.py)
- [angr/analyses/ddg.py](angr/analyses/ddg.py)
- [angr/analyses/decompiler/optimization_passes/switch_default_case_duplicator.py](angr/analyses/decompiler/optimization_passes/switch_default_case_duplicator.py)
- [angr/analyses/decompiler/optimization_passes/switch_reused_entry_rewriter.py](angr/analyses/decompiler/optimization_passes/switch_reused_entry_rewriter.py)
- [angr/analyses/reassembler.py](angr/analyses/reassembler.py)
- [angr/analyses/veritesting.py](angr/analyses/veritesting.py)
- [angr/analyses/vfg.py](angr/analyses/vfg.py)
- [angr/analyses/vsa_ddg.py](angr/analyses/vsa_ddg.py)
- [angr/annocfg.py](angr/annocfg.py)
- [angr/blade.py](angr/blade.py)
- [angr/errors.py](angr/errors.py)
- [angr/knowledge_plugins/cfg/indirect_jump.py](angr/knowledge_plugins/cfg/indirect_jump.py)
- [angr/slicer.py](angr/slicer.py)
- [tests/analyses/cfg/test_jumptables.py](tests/analyses/cfg/test_jumptables.py)
- [tests/analyses/decompiler/test_switch_default_case_dup.py](tests/analyses/decompiler/test_switch_default_case_dup.py)
- [tests/analyses/decompiler/test_switch_default_case_duplicator.py](tests/analyses/decompiler/test_switch_default_case_duplicator.py)

</details>



Backward slicing is a program analysis technique that identifies all code statements that may affect a specific target statement or program point. Given a target location in the binary, backward slicing traces backward through both data dependencies and control dependencies to extract the relevant subset of code that could influence the target.

For information about data dependency analysis without slicing, see [Dependency Graphs (DDG, CDG)](#4.2.3). For control flow analysis, see [Control Flow Graph (CFG) Analysis](#4.1).

## Purpose and Scope

The `BackwardSlice` analysis produces a program slice by:

1. Starting from one or more target statements (specified by CFG node and statement ID). [angr/analyses/backward_slice.py:49-50]()
2. Traversing backward through data dependence edges (from DDG) to find all statements that define values used at the target. [angr/analyses/backward_slice.py:394-408]()
3. Traversing backward through control dependence edges (from CDG) to find all control flow decisions that affect whether the target executes. [angr/analyses/backward_slice.py:496-512]()
4. Producing a subset of the program (the "slice") containing only the relevant statements and control flow paths. [angr/analyses/backward_slice.py:18-57]()

The resulting slice can be used for debugging, vulnerability analysis, or understanding program behavior at specific points.

Sources: [angr/analyses/backward_slice.py:18-94]()

## Architecture and Dependencies

The `BackwardSlice` class requires three prerequisite analyses to be provided during initialization. [angr/analyses/backward_slice.py:26-37]()

- **CFG (Control Flow Graph)**: Provides the control flow structure and basic block information. [angr/analyses/backward_slice.py:59]()
- **CDG (Control Dependence Graph)**: Identifies which blocks control the execution of other blocks. [angr/analyses/backward_slice.py:60]()
- **DDG (Data Dependence Graph)**: Tracks data flow between variable definitions and uses. [angr/analyses/backward_slice.py:61]()

Title: BackwardSlice Dependency and Code Entity Mapping
```mermaid
graph TB
    subgraph "Natural Language Space"
        InputAnalyses["Input Prerequisite Analyses"]
        SliceEngine["Slicing Logic"]
        SliceOutput["Analysis Results"]
    end

    subgraph "Code Entity Space (angr.analyses)"
        CFG["CFGFast / CFGEmulated<br/>(cfg.model, cfg.graph)"]
        CDG["CDG<br/>(cdg.graph)"]
        DDG["DDG<br/>(ddg.data_graph)"]
        
        BS["BackwardSlice Class<br/>(angr/analyses/backward_slice.py)"]
        
        CL["CodeLocation<br/>(block_addr, stmt_idx)"]
        AnnoCFG["AnnotatedCFG<br/>(angr/annocfg.py)"]
    end

    InputAnalyses -.-> CFG
    InputAnalyses -.-> CDG
    InputAnalyses -.-> DDG
    
    CFG -->|Provides Nodes| BS
    CDG -->|get_guardians| BS
    DDG -->|get_predecessors| BS
    
    SliceEngine -.-> BS
    BS -->|Initializes| CL
    
    SliceOutput -.-> AnnoCFG
    BS -->|Generates| AnnoCFG
```
Sources: [angr/analyses/backward_slice.py:26-61](), [angr/analyses/backward_slice.py:182-184](), [angr/analyses/cdg.py:13-16](), [angr/analyses/ddg.py:243-247]()

## Key Classes and Data Structures

### BackwardSlice Class

The main analysis class that orchestrates the slicing process. [angr/analyses/backward_slice.py:18-21]()

| Attribute | Type | Purpose |
|-----------|------|---------|
| `_cfg` | `CFG` | Control flow graph for navigating blocks. [angr/analyses/backward_slice.py:59]() |
| `_cdg` | `CDG` | Control dependence graph for control flow dependencies. [angr/analyses/backward_slice.py:60]() |
| `_ddg` | `DDG` | Data dependence graph for data flow dependencies. [angr/analyses/backward_slice.py:61]() |
| `_targets` | `list[tuple]` | Target locations (CFGNode, stmt_idx) to slice from. [angr/analyses/backward_slice.py:66]() |
| `taint_graph` | `networkx.DiGraph` | Records the propagation of dependencies between locations. [angr/analyses/backward_slice.py:361]() |
| `chosen_statements` | `defaultdict(set)` | Maps block addresses to sets of statement IDs in the slice. [angr/analyses/backward_slice.py:88]() |
| `chosen_exits` | `defaultdict(list)` | Maps block addresses to list of exit statements in the slice. [angr/analyses/backward_slice.py:90]() |

Sources: [angr/analyses/backward_slice.py:59-94]()

### CodeLocation Usage

Targets and intermediate results are represented using `CodeLocation` objects. [angr/code_location.py]()

```python
CodeLocation(block_addr, stmt_idx, ins_addr=None, sim_procedure=None)
```

- `block_addr`: Address of the basic block.
- `stmt_idx`: Index of the VEX statement within the block (-1 for the entire block). [angr/analyses/backward_slice.py:185]()
- `ins_addr`: Optional machine instruction address.
- `sim_procedure`: Optional SimProcedure if this is a hooked location. [angr/analyses/backward_slice.py:138]()

Sources: [angr/analyses/backward_slice.py:73-81](), [angr/analyses/backward_slice.py:376-378]()

## Backward Slicing Algorithm

Title: BackwardSlice Algorithm Flow and Function Mapping
```mermaid
graph TD
    Start["Start with Targets"] --> Init["_construct(targets)"]
    Init --> Worklist["Worklist (taints)"]
    
    subgraph "Propagation Loop"
        Pop["Pop CodeLocation"] --> Pick["_pick_statement()"]
        Pick --> DataDep["Check DDG Predecessors"]
        DataDep --> ControlDep["_handle_control_dependence()"]
    end
    
    Worklist --> Pop
    ControlDep -->|Add New Taints| Worklist
    DataDep -->|Add New Taints| Worklist
    
    ControlDep --> Guardians["cdg.get_guardians()"]
    Guardians --> FindExits["_find_exits()"]
    FindExits --> PickExit["_pick_exit()"]
    
    subgraph "Post Processing"
        MapCFG["_map_to_cfg()"]
        Final["AnnotatedCFG Result"]
    end
    
    ControlDep -->|Loop End| MapCFG
    MapCFG --> Final
```
Sources: [angr/analyses/backward_slice.py:346-422](), [angr/analyses/backward_slice.py:496-560](), [angr/analyses/backward_slice.py:562-593]()

### Algorithm Steps

1. **Initialization**: Start with target code locations provided in `targets`. [angr/analyses/backward_slice.py:368-379]()
2. **Taint Propagation Loop**:
   - Pop a tainted code location from the worklist. [angr/analyses/backward_slice.py:382]()
   - Mark it as part of the slice using `_pick_statement`. [angr/analyses/backward_slice.py:384]()
   - Find data dependencies via DDG predecessors. [angr/analyses/backward_slice.py:394-408]()
   - Find control dependencies via CDG guardians using `_handle_control_dependence`. [angr/analyses/backward_slice.py:409-410]()
   - Add newly discovered dependencies to the taint worklist. [angr/analyses/backward_slice.py:405-407]()
3. **CFG Mapping**: Fill in missing blocks along control flow paths using `_map_to_cfg`. [angr/analyses/backward_slice.py:562-593]()

Sources: [angr/analyses/backward_slice.py:346-422]()

### Data Dependency Handling

When processing a tainted location, the algorithm queries the DDG to identify all statements that define variables used by the tainted location. [angr/analyses/backward_slice.py:394-408]()

```python
if self._ddg is not None and tainted_cl in self._ddg:
    if isinstance(self._ddg, networkx.DiGraph):
        predecessors = list(self._ddg.predecessors(tainted_cl))
    else:
        # Query the DDG analysis object
        predecessors = list(self._ddg.get_predecessors(tainted_cl))
    
    for p in predecessors:
        if p not in accessed_taints:
            taints.add(p)
        self.taint_graph.add_edge(p, tainted_cl)
```

Sources: [angr/analyses/backward_slice.py:394-408]()

### Control Dependency Handling

The `_handle_control_dependence` method processes control flow: [angr/analyses/backward_slice.py:496-560]()

1. Query CDG to find blocks that guard the current block via `cdg.get_guardians`. [angr/analyses/backward_slice.py:507]()
2. For each guardian, determine which exits lead to the target using `_find_exits`. [angr/analyses/backward_slice.py:513]()
3. Mark the appropriate conditional statements and exits as part of the slice via `_pick_statement` and `_pick_exit`. [angr/analyses/backward_slice.py:531-532]()

Sources: [angr/analyses/backward_slice.py:496-560]()

## Exit Statement Identification

The `_find_exits` method determines which control flow transitions from a guardian block lead to the target. [angr/analyses/backward_slice.py:424-494]()

- If the source block is hooked, it conservatively returns all exits. [angr/analyses/backward_slice.py:438-440]()
- Otherwise, it parses the VEX block and finds all simple paths from the source to the target. [angr/analyses/backward_slice.py:456-460]()
- It matches the first edge of each path to an exit statement (VEX `Exit` or the default next). [angr/analyses/backward_slice.py:462-472]()
- If `same_function` is set, paths crossing function boundaries (calls/returns) are filtered out. [angr/analyses/backward_slice.py:474-479]()

Sources: [angr/analyses/backward_slice.py:424-494]()

## Output and Usage

### Annotated CFG Generation

The `annotated_cfg()` method produces an `AnnotatedCFG` object that represents the slice. [angr/analyses/backward_slice.py:169-203]()

- It whitelists blocks and statements found in `chosen_statements`. [angr/analyses/backward_slice.py:192-195]()
- It whitelists exits found in `chosen_exits`. [angr/analyses/backward_slice.py:197-201]()
- It sets the last statement for the target blocks. [angr/analyses/backward_slice.py:184-186]()

The `AnnotatedCFG` can be used to guide symbolic execution or for visualization. [angr/annocfg.py]()

Sources: [angr/analyses/backward_slice.py:169-203]()

### Taint Graph Analysis

The `taint_graph` records the dependency relationships discovered during slicing. [angr/analyses/backward_slice.py:361]()

- **`is_taint_related_to_ip()`**: Checks if a taint eventually affects the instruction pointer, which is critical for identifying control-flow hijacking vulnerabilities. [angr/analyses/backward_slice.py:205-246]()
- **`is_taint_impacting_stack_pointers()`**: Checks if a taint affects stack pointers, useful for identifying stack-based overflows. [angr/analyses/backward_slice.py:248-286]()

Sources: [angr/analyses/backward_slice.py:205-286](), [angr/analyses/backward_slice.py:361]()

## Control Flow Slicing Mode

The analysis supports a simplified "control flow slice" mode that uses only the CFG without DDG or CDG data. [angr/analyses/backward_slice.py:300-344]()

In this mode:
1. It starts from target blocks. [angr/analyses/backward_slice.py:309]()
2. It recursively adds all predecessor blocks in the CFG. [angr/analyses/backward_slice.py:313-315]()
3. It marks all statements in included blocks as chosen. [angr/analyses/backward_slice.py:339-340]()

This mode is significantly faster but lacks the precision of data-dependency-aware slicing.

Sources: [angr/analyses/backward_slice.py:300-344]()

## Limitations and Requirements

### DDG Requirements

Backward slicing is highly dependent on the quality of the DDG. For accurate results, the DDG should be built from a precise CFG (like `CFGEmulated`) where data references are tracked. [angr/analyses/backward_slice.py:42-45]()

### Known Compatibility Issues

The codebase contains a note regarding the status of this analysis:
> BackwardSlice does not work with the engines refactoring. It will be brought back to life after the DDG refactoring, which will happen shortly. [angr/analyses/backward_slice.py:23-24]()

### Interprocedural Slicing

The `same_function` parameter restricts the slice to the function containing the target. [angr/analyses/backward_slice.py:63]() If set to `False`, the slicer will attempt to follow dependencies across function calls, though this increases complexity and requires an accurate interprocedural DDG. [angr/analyses/backward_slice.py:474-479]()

Sources: [angr/analyses/backward_slice.py:23-24](), [angr/analyses/backward_slice.py:42-45](), [angr/analyses/backward_slice.py:63]()

---

