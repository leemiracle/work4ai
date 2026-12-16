<!-- source: DeepWiki mcp.deepwiki.com · repo BoomerangDecompiler/boomerang · page 5 Decompilation Engine · fetched 2026-11-16 -->

# Decompilation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/boomerang-plugins/frontend/x86/StringInstructionProcessor.cpp](src/boomerang-plugins/frontend/x86/StringInstructionProcessor.cpp)
- [src/boomerang/db/BasicBlock.cpp](src/boomerang/db/BasicBlock.cpp)
- [src/boomerang/db/BasicBlock.h](src/boomerang/db/BasicBlock.h)
- [src/boomerang/db/IRFragment.cpp](src/boomerang/db/IRFragment.cpp)
- [src/boomerang/db/IRFragment.h](src/boomerang/db/IRFragment.h)
- [src/boomerang/db/proc/ProcCFG.cpp](src/boomerang/db/proc/ProcCFG.cpp)
- [src/boomerang/db/proc/ProcCFG.h](src/boomerang/db/proc/ProcCFG.h)
- [src/boomerang/db/proc/UserProc.cpp](src/boomerang/db/proc/UserProc.cpp)
- [src/boomerang/db/proc/UserProc.h](src/boomerang/db/proc/UserProc.h)
- [src/boomerang/decomp/ProcDecompiler.cpp](src/boomerang/decomp/ProcDecompiler.cpp)
- [src/boomerang/decomp/ProcDecompiler.h](src/boomerang/decomp/ProcDecompiler.h)
- [src/boomerang/passes/CMakeLists.txt](src/boomerang/passes/CMakeLists.txt)
- [src/boomerang/passes/Pass.h](src/boomerang/passes/Pass.h)
- [src/boomerang/passes/PassManager.cpp](src/boomerang/passes/PassManager.cpp)
- [src/boomerang/passes/PassManager.h](src/boomerang/passes/PassManager.h)
- [src/boomerang/passes/early/FragSimplifyPass.cpp](src/boomerang/passes/early/FragSimplifyPass.cpp)
- [src/boomerang/passes/early/FragSimplifyPass.h](src/boomerang/passes/early/FragSimplifyPass.h)
- [src/boomerang/passes/early/StatementInitPass.cpp](src/boomerang/passes/early/StatementInitPass.cpp)
- [src/boomerang/ssl/statements/PhiAssign.cpp](src/boomerang/ssl/statements/PhiAssign.cpp)
- [src/boomerang/util/CFGDotWriter.cpp](src/boomerang/util/CFGDotWriter.cpp)
- [tests/regression-tests/regression-tester.py](tests/regression-tests/regression-tester.py)
- [tests/unit-tests/boomerang/db/proc/UserProcTest.cpp](tests/unit-tests/boomerang/db/proc/UserProcTest.cpp)
- [tests/unit-tests/boomerang/db/proc/UserProcTest.h](tests/unit-tests/boomerang/db/proc/UserProcTest.h)

</details>



The decompilation engine serves as the analysis core of Boomerang, responsible for transforming low-level control flow graphs and Register Transfer Lists (RTLs) into optimized, structured, and typed high-level representations. The orchestration centers around the `ProcDecompiler` driver [src/boomerang/decomp/ProcDecompiler.cpp:28-30], which processes procedure databases (`UserProc`) [src/boomerang/db/proc/UserProc.h:53] through a pipeline of passes managed by the `PassManager` [src/boomerang/passes/PassManager.cpp:47-97].

Title: Decompilation Engine Core Architecture
```mermaid
graph TD
  A["UserProc"] -->|Contains| B["ProcCFG"]
  A -->|Maintained by| C["DataFlow"]
  D["ProcDecompiler"] -->|Drives| A
  D -->|Executes| E["PassManager"]
  E -->|Runs| F["IPass"]
  F -->|Updates| A
```
Sources: [src/boomerang/db/proc/UserProc.h:53](), [src/boomerang/decomp/ProcDecompiler.cpp:28-30](), [src/boomerang/passes/PassManager.cpp:47-97]()

---

## 5.1 UserProc and the Procedure CFG

Each function under analysis is represented by a `UserProc` object, which tracks execution status (`ProcStatus`), symbol mappings, local variables, parameters, and proven facts [src/boomerang/db/proc/UserProc.h:26-198]. The control flow structure of the procedure is encapsulated in a `ProcCFG`, composed of `IRFragment` nodes that hold sequential RTL blocks [src/boomerang/db/proc/ProcCFG.cpp:29-33]. 

For details on procedure status tracking, symbol maps, local variable management, CFG compression, and DOT output serialization, see [UserProc and the Procedure CFG](#5.1).

Sources: [src/boomerang/db/proc/UserProc.h:26-198](), [src/boomerang/db/proc/ProcCFG.cpp:29-33]()

---

## 5.2 ProcDecompiler Driver

The `ProcDecompiler` class implements the recursive decompilation algorithm over the call graph [src/boomerang/decomp/ProcDecompiler.cpp:28-33]. It coordinates early, middle, and late decompilation phases, handles recursive strongly connected components (SCCs) via recursion groups, and resolves indirect jumps using the `IndirectJumpAnalyzer` [src/boomerang/decomp/ProcDecompiler.cpp:16,128-155].

For details on the traversal strategy, phase ordering, recursion cycle handling, and liveness analysis, see [ProcDecompiler Driver](#5.2).

Sources: [src/boomerang/decomp/ProcDecompiler.cpp:28-36](), [src/boomerang/decomp/ProcDecompiler.cpp:128-155]()

Title: Decompilation Pipeline Phases
```mermaid
graph LR
  U["UserProc"] -->|Early Phase| E["StatementInit / Propagation"]
  E -->|Middle Phase| M["Preservation / Fixes"]
  M -->|Late Phase| L["Type Analysis / SSA Removal"]
  L -->|Output| C["CCodeGenerator"]
```
Sources: [src/boomerang/decomp/ProcDecompiler.cpp:75-139]()

---

## 5.3 Dataflow Analysis and SSA Form

Boomerang transforms procedure variables into Static Single Assignment (SSA) form to enable precise dataflow tracking. This involves computing dominators using the Lengauer-Tarjan algorithm, calculating dominance frontiers, placing $\phi$-assignments (`PhiAssign`), and renaming block variables via `BlockVarRenamePass` [src/boomerang/passes/PassManager.cpp:54-56].

For details on dominance algorithms, $\phi$-node placement, implicit definitions, and escape analysis, see [Dataflow Analysis and SSA Form](#5.3).

Sources: [src/boomerang/passes/PassManager.cpp:54-56]()

---

## 5.4 Pass Manager and Pass Catalogue

The `PassManager` singleton maintains a registry of transformation passes mapped by `PassID` [src/boomerang/passes/PassManager.cpp:47-86]. Each pass implements the `IPass` interface [src/boomerang/passes/Pass.h:54-75], providing procedure-local or global modifications ranging from constant propagation and branch analysis to SSA elimination and unused statement removal.

For details on the pass execution registry, pass-specific behaviors, and the complete catalogue of early, dataflow, call, middle, and late passes, see [Pass Manager and Pass Catalogue](#5.4).

Sources: [src/boomerang/passes/PassManager.cpp:47-86](), [src/boomerang/passes/Pass.h:19-75]()

---

## 5.5 Type Recovery

Type recovery infers high-level data types for expressions, memory locations, parameters, and local variables. It utilizes the `ITypeRecovery` interface, driven by Dataflow Analysis (DFA) type recovery plugins (`DFATypeRecovery`) and local type analysis passes (`LocalTypeAnalysisPass`) to propagate constraints and insert necessary casts [src/boomerang/db/proc/UserProc.cpp:18], [src/boomerang/passes/PassManager.cpp:71].

For details on the type lattice, type recovery algorithms, local type analysis, and cast insertion mechanisms, see [Type Recovery](#5.5).

Sources: [src/boomerang/db/proc/UserProc.cpp:18](), [src/boomerang/passes/PassManager.cpp:71]()

---

