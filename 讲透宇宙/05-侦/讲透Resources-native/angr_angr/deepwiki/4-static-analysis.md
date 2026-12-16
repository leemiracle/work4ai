<!-- source: DeepWiki mcp.deepwiki.com · repo angr/angr · page 4 Static Analysis · fetched 2026-11-16 -->

# Static Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/analyses/__init__.py](angr/analyses/__init__.py)
- [angr/analyses/backward_slice.py](angr/analyses/backward_slice.py)
- [angr/analyses/binary_optimizer.py](angr/analyses/binary_optimizer.py)
- [angr/analyses/bindiff.py](angr/analyses/bindiff.py)
- [angr/analyses/boyscout.py](angr/analyses/boyscout.py)
- [angr/analyses/cdg.py](angr/analyses/cdg.py)
- [angr/analyses/cfg/cfg_base.py](angr/analyses/cfg/cfg_base.py)
- [angr/analyses/cfg/cfg_emulated.py](angr/analyses/cfg/cfg_emulated.py)
- [angr/analyses/cfg/cfg_fast.py](angr/analyses/cfg/cfg_fast.py)
- [angr/analyses/cfg/cfg_fast_soot.py](angr/analyses/cfg/cfg_fast_soot.py)
- [angr/analyses/datagraph_meta.py](angr/analyses/datagraph_meta.py)
- [angr/analyses/ddg.py](angr/analyses/ddg.py)
- [angr/analyses/reassembler.py](angr/analyses/reassembler.py)
- [angr/analyses/veritesting.py](angr/analyses/veritesting.py)
- [angr/analyses/vfg.py](angr/analyses/vfg.py)
- [angr/analyses/vsa_ddg.py](angr/analyses/vsa_ddg.py)
- [angr/annocfg.py](angr/annocfg.py)
- [angr/errors.py](angr/errors.py)
- [angr/knowledge_plugins/cfg/__init__.py](angr/knowledge_plugins/cfg/__init__.py)
- [angr/knowledge_plugins/cfg/cfg_manager.py](angr/knowledge_plugins/cfg/cfg_manager.py)
- [angr/knowledge_plugins/cfg/cfg_model.py](angr/knowledge_plugins/cfg/cfg_model.py)
- [angr/knowledge_plugins/cfg/cfg_node.py](angr/knowledge_plugins/cfg/cfg_node.py)
- [angr/knowledge_plugins/cfg/memory_data.py](angr/knowledge_plugins/cfg/memory_data.py)
- [angr/protos/cfg.proto](angr/protos/cfg.proto)
- [angr/utils/funcid.py](angr/utils/funcid.py)
- [tests/analyses/cfg/test_cfgfast.py](tests/analyses/cfg/test_cfgfast.py)
- [tests/knowledge_plugins/cfg/test_cfgenode_callsite_tuples.py](tests/knowledge_plugins/cfg/test_cfgenode_callsite_tuples.py)

</details>



Static analysis in `angr` refers to program analysis techniques that examine binary code without executing it. These analyses extract structural information, data flow patterns, type information, and other semantic properties from compiled binaries to support tasks like decompilation, vulnerability detection, and binary understanding.

This page provides a high-level overview of `angr`'s static analysis capabilities. For child page details, see the respective subsections below. For symbolic execution and dynamic analysis, see [Symbolic Execution](#5). For the decompilation pipeline that builds upon these analyses, see [Decompilation](#6).

Sources: [angr/analyses/cfg/cfg_base.py:68-72](), [angr/analyses/backward_slice.py:18-22]()

## Overview and Architecture

Static analyses in `angr` are implemented as subclasses of `Analysis` [angr/analyses/analysis.py:4-4] or `ForwardAnalysis` [angr/analyses/forward_analysis.py:26-26], registered through the `AnalysesHub` [angr/analyses/analysis.py:4-4]. They inspect binaries using lightweight abstract interpretation or structural graph algorithms without requiring full path exploration.

Title: Static Analysis Architecture
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CFG["ControlFlowAnalysis"]
        Dataflow["DataFlowTracking"]
        TypeABI["TypeAndABIInference"]
    end

    subgraph "CodeEntitySpace"
        CFGFast["CFGFast<br/>angr/analyses/cfg/cfg_fast.py"]
        CFGEmulated["CFGEmulated<br/>angr/analyses/cfg/cfg_emulated.py"]
        RDA["ReachingDefinitionsAnalysis<br/>angr/analyses/reaching_definitions/"]
        VFG["VFG<br/>angr/analyses/vfg.py"]
        Typehoon["Typehoon<br/>angr/analyses/typehoon.py"]
        VarRec["VariableRecoveryFast<br/>angr/analyses/variable_recovery.py"]
    end

    CFG --> CFGFast
    CFG --> CFGEmulated
    Dataflow --> RDA
    Dataflow --> VFG
    TypeABI --> Typehoon
    TypeABI --> VarRec
```
Sources: [angr/analyses/__init__.py:4-53](), [angr/analyses/cfg/cfg_fast.py:26-32]()

## 4.1 Control Flow Graph (CFG) Analysis

Control Flow Graph (CFG) recovery is the foundational static analysis phase in `angr`. It builds graph representations of basic blocks and control flow edges across binary files. `angr` provides heuristic-based recovery via `CFGFast` [angr/analyses/cfg/cfg_fast.py:1-40]() and emulation-based precise recovery via `CFGEmulated` [angr/analyses/cfg/cfg_emulated.py:166-175](). These analyses identify function boundaries, build call graphs, resolve indirect jumps and jump tables, and store topological data in `CFGModel` [angr/knowledge_plugins/cfg/cfg_model.py:39-45]().

For detailed documentation on CFGFast, CFGEmulated, function identification, indirect jump resolution, and SpillingCFG caching, see [Control Flow Graph (CFG) Analysis](#4.1).

Sources: [angr/analyses/cfg/cfg_fast.py:1-40](), [angr/analyses/cfg/cfg_emulated.py:166-175](), [angr/knowledge_plugins/cfg/cfg_model.py:39-45]()

## 4.2 Data Flow Analysis

Data flow analyses track how variables, registers, and memory locations are defined, used, and propagated throughout program execution. Key analyses include `ReachingDefinitionsAnalysis`, Value Flow Graphs (`VFG`) [angr/analyses/vfg.py:1-40](), Data Dependence Graphs (`DDG`) [angr/analyses/ddg.py:1-22](), Control Dependence Graphs (`CDG`) [angr/analyses/cdg.py](), and `BackwardSlice` [angr/analyses/backward_slice.py:18-22](). These components allow `angr` to answer dependency queries, perform constant propagation, and isolate relevant code slices.

For detailed documentation on VFG job management, reaching definitions engines (`SimEngineRD`), dependency graphs, slicing (`Blade`), and SSA propagation utilities, see [Data Flow Analysis](#4.2).

Sources: [angr/analyses/vfg.py:1-40](), [angr/analyses/ddg.py:1-22](), [angr/analyses/backward_slice.py:18-22]()

## 4.3 Type System and ABI Modeling

Type system and ABI modeling components recover high-level semantics from binary code, including variable types, function signatures, and calling conventions (`SimCC`). The `Typehoon` [angr/analyses/typehoon.py] engine uses constraint-based type inference to propagate and solve type variables, translating low-level expressions back into rich `SimType` representations. Additionally, `SimProcedures` model library functions and system calls.

For detailed documentation on the `SimType` hierarchy, calling convention analysis, library function modeling, and the Typehoon inference engine, see [Type System and ABI Modeling](#4.3).

Sources: [angr/analyses/typehoon.py](), [angr/analyses/__init__.py:46-46]()

## 4.4 Variable Recovery and Cross-References

Variable recovery and cross-references (`XRefs`) track stack variables, global variables, and references across the binary. Analyses such as `VariableRecoveryFast` interact with variable managers and keyed region storages to assign semantic names and scopes to temporary variables, registers, and memory slots, enabling high-level decompilation output.

Title: Knowledge Base Integration for Static Analysis
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        CFGAnalysis["ControlFlowGraphPersistence"]
        SliceAnalysis["ProgramSlicingStorage"]
    end

    subgraph "CodeEntitySpace"
        KB["KnowledgeBase<br/>angr/knowledge_base.py"]
        CFGModel["CFGModel<br/>angr/knowledge_plugins/cfg/cfg_model.py"]
        FunctionManager["FunctionManager<br/>angr/knowledge_plugins/functions/function_manager.py"]
        CFGBase["CFGBase<br/>angr/analyses/cfg/cfg_base.py"]
        BackwardSlice["BackwardSlice<br/>angr/analyses/backward_slice.py"]
    end

    CFGAnalysis --> CFGBase
    SliceAnalysis --> BackwardSlice
    CFGBase --> CFGModel
    CFGBase --> FunctionManager
    BackwardSlice --> KB
    CFGModel --> KB
    FunctionManager --> KB
```
Sources: [angr/analyses/cfg/cfg_base.py:68-75](), [angr/analyses/backward_slice.py:18-25](), [angr/knowledge_plugins/cfg/cfg_model.py:39-45]()

For detailed documentation on `VariableRecoveryFast`, `SimVariable`, `XRefs`, and keyed region storage, see [Variable Recovery and Cross-References](#4.4).

Sources: [angr/analyses/cfg/cfg_base.py:68-75](), [angr/analyses/backward_slice.py:18-25](), [angr/knowledge_plugins/cfg/cfg_model.py:39-45]()

---

