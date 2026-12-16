<!-- source: DeepWiki mcp.deepwiki.com · repo BoomerangDecompiler/boomerang · page 10 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changelog.md](Changelog.md)
- [data/ssl/ppc.ssl](data/ssl/ppc.ssl)
- [data/ssl/st20.ssl](data/ssl/st20.ssl)
- [data/ssl/x86.ssl](data/ssl/x86.ssl)
- [src/boomerang-plugins/decoder/csx86/CapstoneX86Decoder.cpp](src/boomerang-plugins/decoder/csx86/CapstoneX86Decoder.cpp)
- [src/boomerang-plugins/decoder/csx86/CapstoneX86Decoder.h](src/boomerang-plugins/decoder/csx86/CapstoneX86Decoder.h)
- [src/boomerang-plugins/decoder/ppc/CapstonePPCDecoder.cpp](src/boomerang-plugins/decoder/ppc/CapstonePPCDecoder.cpp)
- [src/boomerang-plugins/decoder/ppc/CapstonePPCDecoder.h](src/boomerang-plugins/decoder/ppc/CapstonePPCDecoder.h)
- [src/boomerang-plugins/decoder/st20/ST20Decoder.cpp](src/boomerang-plugins/decoder/st20/ST20Decoder.cpp)
- [src/boomerang-plugins/decoder/st20/ST20Decoder.h](src/boomerang-plugins/decoder/st20/ST20Decoder.h)
- [src/boomerang/db/DataFlow.cpp](src/boomerang/db/DataFlow.cpp)
- [src/boomerang/db/DataFlow.h](src/boomerang/db/DataFlow.h)
- [src/boomerang/db/proc/UserProc.cpp](src/boomerang/db/proc/UserProc.cpp)
- [src/boomerang/db/proc/UserProc.h](src/boomerang/db/proc/UserProc.h)
- [src/boomerang/decomp/CFGCompressor.cpp](src/boomerang/decomp/CFGCompressor.cpp)
- [src/boomerang/decomp/CFGCompressor.h](src/boomerang/decomp/CFGCompressor.h)
- [src/boomerang/frontend/DefaultFrontEnd.cpp](src/boomerang/frontend/DefaultFrontEnd.cpp)
- [src/boomerang/frontend/DefaultFrontEnd.h](src/boomerang/frontend/DefaultFrontEnd.h)
- [src/boomerang/passes/CMakeLists.txt](src/boomerang/passes/CMakeLists.txt)
- [src/boomerang/passes/Pass.h](src/boomerang/passes/Pass.h)
- [src/boomerang/passes/PassManager.cpp](src/boomerang/passes/PassManager.cpp)
- [src/boomerang/passes/PassManager.h](src/boomerang/passes/PassManager.h)
- [src/boomerang/passes/dataflow/BlockVarRenamePass.cpp](src/boomerang/passes/dataflow/BlockVarRenamePass.cpp)
- [src/boomerang/passes/dataflow/BlockVarRenamePass.h](src/boomerang/passes/dataflow/BlockVarRenamePass.h)
- [src/boomerang/passes/early/FragSimplifyPass.cpp](src/boomerang/passes/early/FragSimplifyPass.cpp)
- [src/boomerang/passes/early/FragSimplifyPass.h](src/boomerang/passes/early/FragSimplifyPass.h)
- [src/boomerang/passes/early/StatementPropagationPass.cpp](src/boomerang/passes/early/StatementPropagationPass.cpp)
- [src/boomerang/passes/early/StatementPropagationPass.h](src/boomerang/passes/early/StatementPropagationPass.h)
- [src/boomerang/ssl/RTLInstDict.cpp](src/boomerang/ssl/RTLInstDict.cpp)
- [src/boomerang/ssl/RTLInstDict.h](src/boomerang/ssl/RTLInstDict.h)
- [src/boomerang/ssl/exp/Exp.cpp](src/boomerang/ssl/exp/Exp.cpp)
- [src/boomerang/ssl/exp/Exp.h](src/boomerang/ssl/exp/Exp.h)
- [src/boomerang/ssl/exp/Operator.cpp](src/boomerang/ssl/exp/Operator.cpp)
- [src/boomerang/ssl/exp/Operator.h](src/boomerang/ssl/exp/Operator.h)
- [src/boomerang/ssl/parser/SSL2Parser.y](src/boomerang/ssl/parser/SSL2Parser.y)
- [src/boomerang/ssl/parser/SSL2Scanner.l](src/boomerang/ssl/parser/SSL2Scanner.l)
- [src/boomerang/ssl/statements/ReturnStatement.cpp](src/boomerang/ssl/statements/ReturnStatement.cpp)
- [src/boomerang/ssl/statements/ReturnStatement.h](src/boomerang/ssl/statements/ReturnStatement.h)
- [src/boomerang/ssl/statements/Statement.cpp](src/boomerang/ssl/statements/Statement.cpp)
- [src/boomerang/ssl/statements/Statement.h](src/boomerang/ssl/statements/Statement.h)
- [src/boomerang/util/ExpPrinter.cpp](src/boomerang/util/ExpPrinter.cpp)
- [src/boomerang/util/ExpPrinter.h](src/boomerang/util/ExpPrinter.h)
- [tests/unit-tests/boomerang-plugins/decoder/ppc/CapstonePPCDecoderTest.cpp](tests/unit-tests/boomerang-plugins/decoder/ppc/CapstonePPCDecoderTest.cpp)
- [tests/unit-tests/boomerang-plugins/decoder/ppc/CapstonePPCDecoderTest.h](tests/unit-tests/boomerang-plugins/decoder/ppc/CapstonePPCDecoderTest.h)
- [tests/unit-tests/boomerang/db/DataFlowTest.cpp](tests/unit-tests/boomerang/db/DataFlowTest.cpp)
- [tests/unit-tests/boomerang/db/proc/ProcCFGTest.cpp](tests/unit-tests/boomerang/db/proc/ProcCFGTest.cpp)
- [tests/unit-tests/boomerang/db/proc/ProcCFGTest.h](tests/unit-tests/boomerang/db/proc/ProcCFGTest.h)
- [tests/unit-tests/boomerang/db/proc/UserProcTest.cpp](tests/unit-tests/boomerang/db/proc/UserProcTest.cpp)
- [tests/unit-tests/boomerang/db/proc/UserProcTest.h](tests/unit-tests/boomerang/db/proc/UserProcTest.h)
- [tests/unit-tests/boomerang/ssl/exp/ExpTest.cpp](tests/unit-tests/boomerang/ssl/exp/ExpTest.cpp)
- [tests/unit-tests/boomerang/ssl/exp/ExpTest.h](tests/unit-tests/boomerang/ssl/exp/ExpTest.h)
- [tests/unit-tests/boomerang/ssl/statements/StatementTest.cpp](tests/unit-tests/boomerang/ssl/statements/StatementTest.cpp)
- [tests/unit-tests/boomerang/ssl/statements/StatementTest.h](tests/unit-tests/boomerang/ssl/statements/StatementTest.h)

</details>



## Purpose and Scope

This wiki page defines Boomerang-specific terms, abbreviations, data structures, and algorithmic concepts. Each entry includes technical explanations, implementation details, and code pointers into the codebase to facilitate navigation and development.

---

## 1. Core Representation and Data Structures

### SSL (Semantic Specification Language)
A domain-specific language used to describe the machine instruction semantics and register architectures for target processors (e.g., x86, PowerPC, ST20). SSL specifications define register models, flag adjustment routines, and instruction transfer templates.
* Files: `data/ssl/x86.ssl:1-127` [data/ssl/x86.ssl:1-127](), `src/boomerang/ssl/parser/SSL2Parser.y:1-50` [src/boomerang/ssl/parser/SSL2Parser.y:1-50]()

### RTL (Register Transfer List)
A container class holding a sequence of low-level `Statement` objects that collectively implement the semantics of a single machine instruction or IR operation. An `RTL` belongs to an `IRFragment`.
* Class Definition: `src/boomerang/ssl/RTL.h:1-50` [src/boomerang/ssl/RTL.h:1-50]()

### UserProc
The primary class representing a user-defined, decompileable procedure within the program database (`Prog`). It inherits from `Function` and manages the procedure CFG (`ProcCFG`), dataflow information (`DataFlow`), local variables, parameters, and decompilation status.
* Class Definition: `src/boomerang/db/proc/UserProc.h:53-465` [src/boomerang/db/proc/UserProc.h:53-464]()
* Implementation: `src/boomerang/db/proc/UserProc.cpp:48-53` [src/boomerang/db/proc/UserProc.cpp:48-53]()

### IRFragment
A basic block equivalent in Boomerang's intermediate representation, containing a sequence of `RTL` containers and maintaining predecessor and successor edges within a `ProcCFG`.
* Reference: `src/boomerang/db/proc/UserProc.cpp:116-126` [src/boomerang/db/proc/UserProc.cpp:116-126]()

### OPER
An enumeration type representing all operator kinds in Boomerang's expression (`Exp`) tree, spanning arithmetic operators, comparisons, memory accesses (`opMemOf`), register references (`opRegOf`), and SSA subscripts (`opSubscript`).
* File: `src/boomerang/ssl/exp/Operator.h:1-100` [src/boomerang/ssl/exp/Operator.h:1-100]()

### MIGroup
An instruction classification bitmask used by instruction decoders to categorize machine instructions into functional groups such as calls, jumps, or returns.
* Usage: `src/boomerang-plugins/decoder/ppc/CapstonePPCDecoder.cpp:139-141` [src/boomerang-plugins/decoder/ppc/CapstonePPCDecoder.cpp:139-141]()

```mermaid
graph TD
    Prog[Prog] --> Module[Module]
    Module --> UserProc[UserProc]
    UserProc --> ProcCFG[ProcCFG]
    ProcCFG --> IRFragment[IRFragment]
    IRFragment --> RTL[RTL]
    RTL --> Statement[Statement]
    Statement --> Assign[Assign]
```
*Figure 1: Mapping Natural Language Space to Code Entity Space for Database and IR Hierarchies.*

Sources:
- `data/ssl/x86.ssl:1-127` [data/ssl/x86.ssl:1-127]()
- `src/boomerang/ssl/parser/SSL2Parser.y:1-50` [src/boomerang/ssl/parser/SSL2Parser.y:1-50]()
- `src/boomerang/db/proc/UserProc.h:26-465` [src/boomerang/db/proc/UserProc.h:26-464]()
- `src/boomerang/db/proc/UserProc.cpp:48-126` [src/boomerang/db/proc/UserProc.cpp:48-126]()
- `src/boomerang/ssl/exp/Operator.h:1-100` [src/boomerang/ssl/exp/Operator.h:1-100]()
- `src/boomerang-plugins/decoder/ppc/CapstonePPCDecoder.cpp:139-141` [src/boomerang-plugins/decoder/ppc/CapstonePPCDecoder.cpp:139-141]()

---

## 2. Analysis, SSA, and Dataflow

### ProcStatus
An enumeration tracking the lifecycle and analysis stage of a `UserProc`, ranging from raw decoding through SSA conversion, typing, and code generation.
* States: `Undecoded`, `Decoded`, `Visited`, `InCycle`, `Preserveds`, `MiddleDone`, `FinalDone`, `CodegenDone`
* Definition: `src/boomerang/db/proc/UserProc.h:26-36` [src/boomerang/db/proc/UserProc.h:26-36]()

### PhiAssign
A Static Single Assignment (SSA) statement representing a join point where multiple definitions of a variable merge depending on incoming control flow paths.
* Usage Example: `src/boomerang/db/proc/UserProc.h:170-171` [src/boomerang/db/proc/UserProc.h:170-171]()

### DefCollector & UseCollector
Helper classes responsible for collecting sets of defined locations (`DefCollector`) and used locations (`UseCollector`) across procedures, call statements, and basic block boundaries during dataflow analysis.
* Includes: `src/boomerang/db/DataFlow.h:1-30` [src/boomerang/db/DataFlow.h:1-30](), `src/boomerang/db/UseCollector.h:1-30` [src/boomerang/db/UseCollector.h:1-30]()

### Dominance Frontier
The set of all CFG nodes where a dominator relationship ceases to hold. Computed using the Lengauer-Tarjan algorithm during SSA construction to determine exact placement points for `PhiAssign` nodes.
* Implementation: `src/boomerang/db/DataFlow.cpp:66-150` [src/boomerang/db/DataFlow.cpp:66-150](), `src/boomerang/db/DataFlow.cpp:197-238` [src/boomerang/db/DataFlow.cpp:197-238]()

### FromSSAForm
A late-stage decompilation pass responsible for translating procedures out of SSA form by eliminating subscript annotations and replacing `PhiAssign` nodes with ordinary copy assignments.
* Pass Registry: `src/boomerang/passes/PassManager.cpp:1-50` [src/boomerang/passes/PassManager.cpp:1-50]()

```mermaid
graph TD
    DataFlow[DataFlow] --> CalcDom[calculateDominators]
    CalcDom --> CompDF[computeDF]
    CompDF --> Phi[PhiAssign]
    Phi --> DefColl[DefCollector]
    Phi --> UseColl[UseCollector]
```
*Figure 2: Mapping Natural Language Space to Code Entity Space for Dataflow and SSA Subsystems.*

Sources:
- `src/boomerang/db/proc/UserProc.h:26-36` [src/boomerang/db/proc/UserProc.h:26-36]()
- `src/boomerang/db/DataFlow.h:1-30` [src/boomerang/db/DataFlow.h:1-30]()
- `src/boomerang/db/UseCollector.h:1-30` [src/boomerang/db/UseCollector.h:1-30]()
- `src/boomerang/db/DataFlow.cpp:66-238` [src/boomerang/db/DataFlow.cpp:66-238]()
- `src/boomerang/passes/PassManager.cpp:1-50` [src/boomerang/passes/PassManager.cpp:1-50]()

---

## 3. Control Flow and Semantics

### CTI (Control Transfer Instruction)
Instructions that alter sequential program execution flow, including conditional/unconditional branches, subroutine calls, returns, and computed jumps. Handled via statement subclasses such as `BranchStatement`, `CallStatement`, `CaseStatement`, and `ReturnStatement`.
* References: `src/boomerang/frontend/DefaultFrontEnd.cpp:30-33` [src/boomerang/frontend/DefaultFrontEnd.cpp:30-33]()

### DFA Type Recovery
A type inference engine implemented as a plugin that uses Data-Flow Analysis (DFA) lattices to propagate type constraints across expressions, assignments, and procedure boundaries, resolving pointer, integer, and compound types.
* Interface: `src/boomerang/ifc/ITypeRecovery.h:1-40` [src/boomerang/ifc/ITypeRecovery.h:1-40]()
* Usage: `src/boomerang/db/proc/UserProc.cpp:18-19` [src/boomerang/db/proc/UserProc.cpp:18-19]()

Sources:
- `src/boomerang/frontend/DefaultFrontEnd.cpp:30-33` [src/boomerang/frontend/DefaultFrontEnd.cpp:30-33]()
- `src/boomerang/ifc/ITypeRecovery.h:1-40` [src/boomerang/ifc/ITypeRecovery.h:1-40]()
- `src/boomerang/db/proc/UserProc.cpp:18-19` [src/boomerang/db/proc/UserProc.cpp:18-19]()