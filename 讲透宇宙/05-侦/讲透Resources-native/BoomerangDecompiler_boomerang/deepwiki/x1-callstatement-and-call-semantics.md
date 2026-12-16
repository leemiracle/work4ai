<!-- source: DeepWiki mcp.deepwiki.com · repo BoomerangDecompiler/boomerang · extra page CallStatement and Call Semantics · fetched 2026-11-16 -->

# CallStatement and Call Semantics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/boomerang-plugins/type/dfa/DFATypeRecovery.cpp](src/boomerang-plugins/type/dfa/DFATypeRecovery.cpp)
- [src/boomerang/db/DefCollector.cpp](src/boomerang/db/DefCollector.cpp)
- [src/boomerang/db/DefCollector.h](src/boomerang/db/DefCollector.h)
- [src/boomerang/db/UseCollector.cpp](src/boomerang/db/UseCollector.cpp)
- [src/boomerang/db/UseCollector.h](src/boomerang/db/UseCollector.h)
- [src/boomerang/ssl/statements/CallStatement.cpp](src/boomerang/ssl/statements/CallStatement.cpp)
- [src/boomerang/ssl/statements/CallStatement.h](src/boomerang/ssl/statements/CallStatement.h)
- [tests/unit-tests/boomerang/ssl/statements/CallStatementTest.cpp](tests/unit-tests/boomerang/ssl/statements/CallStatementTest.cpp)
- [tests/unit-tests/boomerang/ssl/statements/CallStatementTest.h](tests/unit-tests/boomerang/ssl/statements/CallStatementTest.h)

</details>



### Purpose and Scope

The `CallStatement` class models high-level function calls within Boomerang's Intermediate Representation (IR). It extends `GotoStatement` [src/boomerang/ssl/statements/CallStatement.h]() and acts as the central hub for inter-procedural semantics, managing procedure call destinations, argument passing, return values, definitions (`DefCollector`), live variable uses (`UseCollector`), variable localisation, ellipsis processing for variadic functions, and indirect-to-direct call conversions.

Sources: `src/boomerang/ssl/statements/CallStatement.h`

---

### Call Destinations and Procedure Association

A `CallStatement` stores the destination of a call, which can be either a static address (`Address`) or a computed expression (`SharedExp`) representing an indirect call [src/boomerang/ssl/statements/CallStatement.cpp:47-58](). 

Key properties related to call destinations include:
* **Destination Address / Expression (`m_dest`)**: Inherited from `GotoStatement`, determining whether the call is direct or computed (indirect).
* **Destination Procedure (`m_destProc`)**: A pointer to the resolved `Function` (`UserProc` or `LibProc`) instance (`Function *m_destProc`), accessed via `getDestProc()` and set via `setDestProc(Function *)` [src/boomerang/ssl/statements/CallStatement.h:126-131]().
* **Return After Call (`m_returnAfterCall`)**: A boolean flag indicating if the call is effectively followed by an immediate return, commonly used for tail-call optimizations (e.g., `jmp` instructions functioning as calls on x86) [src/boomerang/ssl/statements/CallStatement.h:133-142]().

```mermaid
graph TD
    CS["CallStatement"] --> Dest["m_dest (Address or SharedExp)"]
    CS --> Proc["m_destProc (Function*)"]
    CS --> Sig["m_signature (Signature)"]
    Proc --> UP["UserProc / LibProc"]
```
*Figure 1: Call Destination Architecture linking control flow to procedure database entries.*
Sources: `src/boomerang/ssl/statements/CallStatement.cpp`, `src/boomerang/ssl/statements/CallStatement.h`

---

### Arguments, Defines, and Callee Returns

Inter-procedural data flow is tracked via argument lists, definitions, and signature mappings:

* **Arguments (`m_arguments`)**: A `StatementList` containing expressions passed to the callee. Managed via `getArguments()`, `setArguments()`, and `getArgumentExp()` [src/boomerang/ssl/statements/CallStatement.h:93-124]().
* **Defines (`m_defines`)**: A `StatementList` tracking locations (registers and memory) modified or defined by the call [src/boomerang/ssl/statements/CallStatement.h:179-184]().
* **Callee Return (`m_calleeReturn`)**: A shared pointer to the `ReturnStatement` of the callee procedure, used during type recovery and dataflow analysis to synchronize return values [src/boomerang/ssl/statements/CallStatement.cpp:63-68](), [src/boomerang-plugins/type/dfa/DFATypeRecovery.cpp:83-110]().

| Method / Member | Return Type | Description |
| :--- | :--- | :--- |
| `getArguments()` | `StatementList &` | List of argument assignments passed to the callee. |
| `setSigArguments()` | `void` | Populates arguments based on signature information (library calls). |
| `getDefines()` | `StatementList &` | Locations defined/modified by the called procedure. |
| `getCalleeReturn()` | `const std::shared_ptr<ReturnStatement> &` | Retrieves the return statement of the target function. |

Sources: `src/boomerang/ssl/statements/CallStatement.h`, `src/boomerang-plugins/type/dfa/DFATypeRecovery.cpp`

---

### Def/Use Collectors in Calls (`DefCollector` and `UseCollector`)

`CallStatement` embeds two critical collector objects to manage dataflow facts across procedure boundaries:

1. **`DefCollector` (`m_defCol`)**: Collects definitions reaching the call site, maintaining mapping data for locations defined before or during the call.
2. **`UseCollector` (`m_useCol`)**: Collects variables live at the call site (uses before definitions) that are required by the callee or subsequent blocks. Methods such as `useBeforeDefine(SharedExp x)` and `useColfromSSAForm(const SharedStmt &s)` populate and translate uses into SSA form [src/boomerang/ssl/statements/CallStatement.h:151-170]().

```mermaid
graph TD
    ProgState["UserProc SSA State"] -->| "Reaching Defs" | DefCol["CallStatement::m_defCol (DefCollector)"]
    ProgState -->| "Live Registers/Memory" | UseCol["CallStatement::m_useCol (UseCollector)"]
    DefCol -->| "DefCollector::collectDef" | AssignNode["Assign / ImplicitAssign"]
    UseCol -->| "UseCollector::fromSSAForm" | RefExpNode["RefExp Subscripts"]
```
*Figure 2: Dataflow Collector Operation showing DefCollector and UseCollector integration within `CallStatement`.*
Sources: `src/boomerang/db/DefCollector.h`, `src/boomerang/db/DefCollector.cpp`, `src/boomerang/db/UseCollector.h`, `src/boomerang/ssl/statements/CallStatement.h`

---

### Localisation, Bypassing, and Parameter Flow

When propagating constants or substituting expressions across call boundaries, Boomerang utilizes visitors and modifiers:
* **Localiser (`Localiser`)**: Replaces parameter references with their actual argument expressions or reaching definitions at the call site.
* **CallBypasser (`CallBypasser`)**: Adjusts collected definitions when a definition source references another call statement, bypassing intermediate assignments to simplify expression trees.
* **Visitor Integration**: `CallStatement` implements `accept(StmtVisitor *)`, `accept(StmtExpVisitor *)`, `accept(StmtModifier *)`, and `accept(StmtPartModifier *)` to allow recursive traversal and transformation of arguments, destination expressions, and collector sets [src/boomerang/ssl/statements/CallStatement.cpp:114-222]().

Sources: `src/boomerang/ssl/statements/CallStatement.cpp`, `src/boomerang/ssl/statements/CallStatement.h`

---

### Ellipsis (Varargs) Processing and Indirect-to-Direct Conversion

Variadic functions and indirect calls require specialized handling phases:
* **Ellipsis Processing (`doEllipsisProcessing`)**: Analyzes call sites targeting variadic functions (e.g., `printf`) to dynamically determine the number and types of arguments passed via the stack or registers based on format strings or signature analysis [tests/unit-tests/boomerang/ssl/statements/CallStatementTest.h:56-58]().
* **Indirect-to-Direct Conversion (`tryConvertToDirect`)**: Examines computed call destinations (`m_dest`). If analysis resolves the target address statically (e.g., through constant propagation or jump table resolution), the `CallStatement` is converted from an indirect call into a direct call targeting a known `Function` entry point [tests/unit-tests/boomerang/ssl/statements/CallStatementTest.h:59]().

Sources: `tests/unit-tests/boomerang/ssl/statements/CallStatementTest.h`, `src/boomerang/ssl/statements/CallStatement.cpp`

---

