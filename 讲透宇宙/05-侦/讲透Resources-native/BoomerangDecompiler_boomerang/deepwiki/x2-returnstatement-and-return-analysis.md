<!-- source: DeepWiki mcp.deepwiki.com · repo BoomerangDecompiler/boomerang · extra page ReturnStatement and Return Analysis · fetched 2026-11-16 -->

# ReturnStatement and Return Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/boomerang/decomp/UnusedReturnRemover.cpp](src/boomerang/decomp/UnusedReturnRemover.cpp)
- [src/boomerang/decomp/UnusedReturnRemover.h](src/boomerang/decomp/UnusedReturnRemover.h)
- [src/boomerang/passes/early/StatementPropagationPass.cpp](src/boomerang/passes/early/StatementPropagationPass.cpp)
- [src/boomerang/passes/late/UnusedParamRemovalPass.h](src/boomerang/passes/late/UnusedParamRemovalPass.h)
- [src/boomerang/ssl/statements/ReturnStatement.cpp](src/boomerang/ssl/statements/ReturnStatement.cpp)
- [src/boomerang/ssl/statements/ReturnStatement.h](src/boomerang/ssl/statements/ReturnStatement.h)
- [src/boomerang/ssl/statements/Statement.cpp](src/boomerang/ssl/statements/Statement.cpp)
- [src/boomerang/ssl/statements/Statement.h](src/boomerang/ssl/statements/Statement.h)
- [src/boomerang/util/CFGDotWriter.h](src/boomerang/util/CFGDotWriter.h)
- [tests/unit-tests/boomerang/ssl/CMakeLists.txt](tests/unit-tests/boomerang/ssl/CMakeLists.txt)
- [tests/unit-tests/boomerang/ssl/statements/ImplicitAssignTest.cpp](tests/unit-tests/boomerang/ssl/statements/ImplicitAssignTest.cpp)
- [tests/unit-tests/boomerang/ssl/statements/ImplicitAssignTest.h](tests/unit-tests/boomerang/ssl/statements/ImplicitAssignTest.h)
- [tests/unit-tests/boomerang/ssl/statements/PhiAssignTest.cpp](tests/unit-tests/boomerang/ssl/statements/PhiAssignTest.cpp)
- [tests/unit-tests/boomerang/ssl/statements/PhiAssignTest.h](tests/unit-tests/boomerang/ssl/statements/PhiAssignTest.h)
- [tests/unit-tests/boomerang/ssl/statements/ReturnStatementTest.cpp](tests/unit-tests/boomerang/ssl/statements/ReturnStatementTest.cpp)
- [tests/unit-tests/boomerang/ssl/statements/ReturnStatementTest.h](tests/unit-tests/boomerang/ssl/statements/ReturnStatementTest.h)
- [tests/unit-tests/boomerang/ssl/statements/StatementTest.cpp](tests/unit-tests/boomerang/ssl/statements/StatementTest.cpp)
- [tests/unit-tests/boomerang/ssl/statements/StatementTest.h](tests/unit-tests/boomerang/ssl/statements/StatementTest.h)

</details>



## Purpose and Scope

This page details the implementation of procedure exit semantics in Boomerang via `ReturnStatement` (`[src/boomerang/ssl/statements/ReturnStatement.h](30-153)`). It covers how modified registers and memory locations are tracked at procedure exit, how return values are synchronized through the analysis pipeline, how `DefCollector` captures reaching definitions, and how `UnusedReturnRemover` interacts with callers to prune dead return values.

Sources: `[src/boomerang/ssl/statements/ReturnStatement.h](30-153)`

---

## Structure and Data Members of `ReturnStatement`

`ReturnStatement` inherits from the abstract base class `Statement` (`[src/boomerang/ssl/statements/Statement.h](98-204)`) and represents the high-level return instruction of a procedure. Its internal state is partitioned into three core collections that track procedure exit effects:

1. **`m_col` (`DefCollector`)**: A collection of reaching definitions at the exit of the procedure (`[src/boomerang/ssl/statements/ReturnStatement.h](141-141)`). These definitions are initially unsorted and unfiltered.
2. **`m_modifieds` (`StatementList`)**: A list of implicit assignments (`ImplicitAssign`) or assignments representing all locations modified by the enclosing procedure (`[src/boomerang/ssl/statements/ReturnStatement.h](146-146)`). This list transmits type information and forms the basis of callee-save / ABI compliance checks.
3. **`m_returns` (`StatementList`)**: A list of assignments (`Assign`) representing values explicitly returned to callers (`[src/boomerang/ssl/statements/ReturnStatement.h](152-152)`). 
4. **`m_retAddr` (`Address`)**: The native machine address of the return instruction (`[src/boomerang/ssl/statements/ReturnStatement.h](128-128)`).

Sources: `[src/boomerang/ssl/statements/ReturnStatement.h](30-153)`

---

## Progression and Synchronization of Returns

The derivation of return values follows a strict three-phase progression managed by `ReturnStatement` member functions:

1. **Collection Phase**: Reaching definitions are gathered into `m_col` (`[src/boomerang/ssl/statements/ReturnStatement.h](141-141)`).
2. **Modification Phase**: `updateModifieds()` (`[src/boomerang/ssl/statements/ReturnStatement.h](102-102)`) processes `m_col` to populate `m_modifieds`, sorting and filtering them according to the procedure's ABI signature.
3. **Return Phase**: `updateReturns()` (`[src/boomerang/ssl/statements/ReturnStatement.h](106-106)`) copies entries from `m_modifieds` into `m_returns`, equipping them with right-hand-side expressions representing the returned values.

Sources: `[src/boomerang/ssl/statements/ReturnStatement.h](92-153)`, `[src/boomerang/ssl/statements/ReturnStatement.cpp](30-262)`

---

## Diagram: Return Analysis Architecture and Code Entities

The following diagram bridges natural language concepts of return analysis to the concrete C++ classes and methods implemented in the codebase.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Conceptual Return Phases"]
        A["1. Capture Exit Definitions"] --> B["2. Filter Modified Locations"]
        B --> C["3. Prune Unused Caller Returns"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        D["DefCollector m_col<br/>src/boomerang/db/DefCollector.h"]
        E["ReturnStatement::updateModifieds()<br/>src/boomerang/ssl/statements/ReturnStatement.cpp"]
        F["UnusedReturnRemover::removeUnusedParamsAndReturns()<br/>src/boomerang/decomp/UnusedReturnRemover.cpp"]
    end

    A ==> D
    B ==> E
    C ==> F

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:2px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:2px
```

Sources: `[src/boomerang/ssl/statements/ReturnStatement.h](125-153)`, `[src/boomerang/decomp/UnusedReturnRemover.cpp](83-165)`

---

## DefCollector at Procedure Exit

At the exit basic block or fragment of a procedure, `ReturnStatement` encapsulates a `DefCollector` instance (`m_col`) (`[src/boomerang/ssl/statements/ReturnStatement.h](141-141)`). 

* **Reaching Definitions**: `m_col` accumulates all definitions that reach the end of the procedure CFG (`[src/boomerang/ssl/statements/ReturnStatement.cpp](184-187)`).
* **Visitor Integration**: When visitors such as `StmtExpVisitor` traverse a `ReturnStatement`, they inspect both `m_col` and `m_modifieds` to ensure dataflow dependencies (like reaching definitions used in expressions) are correctly accounted for during SSA reconstruction and propagation (`[src/boomerang/ssl/statements/ReturnStatement.cpp](205-240)`).

Sources: `[src/boomerang/ssl/statements/ReturnStatement.cpp](184-260)`

---

## Interplay with `UnusedReturnRemover`

The `UnusedReturnRemover` class (`[src/boomerang/decomp/UnusedReturnRemover.cpp](37-40)`) works in tandem with `ReturnStatement` to eliminate return values that are not used by any caller.

### Algorithm Flow
1. It iterates through non-library decoded procedures in deterministic order of their entry addresses (`[src/boomerang/decomp/UnusedReturnRemover.cpp](45-60)`).
2. For each procedure, it inspects all callers (`proc->getCallers()`) and queries their `UseCollector` instances to build a `unionOfCallerLiveLocs` set (`[src/boomerang/decomp/UnusedReturnRemover.cpp](121-131)`).
3. It iterates over the entries in `proc->getRetStmt()` (`[src/boomerang/ssl/statements/ReturnStatement.h](38-42)`). If a return definition's left-hand side is absent from `unionOfCallerLiveLocs`, the return statement removes it via `erase()` (`[src/boomerang/decomp/UnusedReturnRemover.cpp](137-155)`).
4. Removing returns triggers downstream type analysis (`PassID::LocalTypeAnalysis`) and unused statement removal (`PassID::UnusedStatementRemoval`) to propagate cleanup effects through the caller-callee graph (`[src/boomerang/decomp/UnusedReturnRemover.cpp](64-71)`).

Sources: `[src/boomerang/decomp/UnusedReturnRemover.cpp](43-165)`

---

## Diagram: Data Flow within Return Analysis

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Data Flow Stages"]
        G["Exit BasicBlock"] --> H["DefCollector m_col"]
        H --> I["ReturnStatement::updateModifieds()"]
        I --> J["ReturnStatement::m_modifieds"]
        J --> K["ReturnStatement::updateReturns()"]
        K --> L["ReturnStatement::m_returns"]
        L --> M["UnusedReturnRemover"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        N["IRFragment<br/>src/boomerang/db/IRFragment.h"]
        O["DefCollector<br/>src/boomerang/db/DefCollector.h"]
        P["ReturnStatement<br/>src/boomerang/ssl/statements/ReturnStatement.h"]
        Q["UnusedReturnRemover<br/>src/boomerang/decomp/UnusedReturnRemover.cpp"]
    end

    G === N
    H === O
    I === P
    J === P
    K === P
    L === P
    M === Q

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:2px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:2px
```

Sources: `[src/boomerang/ssl/statements/ReturnStatement.h](125-153)`, `[src/boomerang/decomp/UnusedReturnRemover.cpp](83-165)`

---

