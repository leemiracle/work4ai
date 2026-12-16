# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HRAST.py](HRAST.py)
- [README.md](README.md)

</details>



HRAST is an IDA Pro Hex-Rays decompiler extension that provides a composable AST (Abstract Syntax Tree) pattern matcher and rewriter for the Hex-Rays `ctree` [README.md:1-6](). It allows reverse engineers to define declarative patterns matching specific expression or instruction structures in decompiled pseudocode and automatically transform them during the decompiler maturity pipeline [HRAST.py:80-97]().

The core architecture hooks into Hex-Rays maturity events, traverses the function's `ctree`, evaluates defined patterns against expressions and instructions, and applies custom replacement routines [HRAST.py:80-97]().

```mermaid
graph TD
    A["IDA Pro Hex-Rays Engine"] -->|"hxe_maturity CMAT_FINAL"| B["HRAST.py:hexrays_events_callback_m"]
    B -->|"Initialize"| C["traverse.py:FuncProcessor"]
    C -->|"Traverse ctree"| D["Matcher.py:Matcher"]
    D -->|"Evaluate Patterns"| E["ready_patterns.py:PATTERNS"]
    E -->|"Mutate AST"| F["Decompiler Pseudocode View"]
```
*Sources: [HRAST.py:80-97](), [README.md:1-26]()*

## 1.1 Getting Started

HRAST runs as an IDAPython script inside IDA Pro (version 7.1+) [README.md:16-19](). Installation involves loading `HRAST.py` into the IDA environment, which installs a Hex-Rays decompiler event callback [HRAST.py:100-105](). Users define custom transformation rules in `ready_patterns.py` using the `PATTERNS` list and apply them dynamically using the interactive `reLOAD()` function [README.md:18-24]().

For details on installation workflows, module loading (`reLOAD()`, `unLOAD()`), debugging toggles (`deBUG()`), and cleaning up callbacks (`hr_remove()`), see [Getting Started](#1.1).

*Sources: [HRAST.py:60-105](), [README.md:16-26]()*

## 1.2 End-to-End Example Walkthrough

The repository includes several built-in pattern examples demonstrating AST transformations, such as replacing inlined `strlen` calls on global variables, renaming global variables based on assignment patterns, automatic structure field renaming, and C++ stream `operator<<` rewrites [README.md:7-11,36-43](). 

```mermaid
graph LR
    A["ready_patterns.py:PATTERNS"] -->|"Match Rule"| B["Before ctree State"]
    B -->|"Apply Replacer"| C["After ctree State"]
    C -->|"Rendered in pics/"| D["Pseudocode Output"]
```
*Sources: [README.md:7-43]()*

For visual before-and-after screenshots, pattern definitions, and a detailed walkthrough of how expression trees are manipulated, see [End-to-End Example Walkthrough](#1.2).

*Sources: [README.md:7-43]()*

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HRAST.py](HRAST.py)
- [README.md](README.md)

</details>



## Purpose and Scope

This page covers the technical setup, installation prerequisites, and runtime workflow for initializing and managing the HRAST pattern matching and rewriting engine within IDA Pro (version 7.1+). It details the control functions exposed by `HRAST.py`, the Hex-Rays decompiler event callback architecture, and the operational lifecycle required to load, execute, debug, and unload AST transformation patterns.

Sources: `HRAST.py:1-106` [HRAST.py:1-105](), `README.md:1-46` [README.md:1-45]()

---

## Installation and Prerequisites

HRAST runs as an IDAPython script inside IDA Pro 7.1 or higher, leveraging the Hex-Rays Decompiler SDK and its intermediate representation (`ctree`). 

### Requirements
* **IDA Pro 7.1+**: Required for modern Hex-Rays API compatibility and access to the ctree verifier (`cverify.cpp`) [README.md:16-16]().
* **Hex-Rays Decompiler**: Enabled for the target architecture.
* **HRAST Repository Structure**: The script relies on module dependencies (`Patterns`, `Matcher`, `ast_helper`, `traverse`, and `ready_patterns`) which must be present in the IDA Python search path or loaded via `idaapi.require()` [HRAST.py:6-12]().

Sources: `HRAST.py:6-12` [HRAST.py:6-12](), `README.md:16-16` [README.md:16-16]()

---

## Initialization and Callback Registration

When `HRAST.py` is executed as the main script via IDAPython, it registers a Hex-Rays event callback using `idaapi.install_hexrays_callback()` [HRAST.py:104-105](). This hooks into the decompiler's compilation pipeline to intercept function analysis at specific maturity stages.

```
Title: "Callback Registration Data Flow"

graph TD
    sub5["HRAST.py"] -->|"__main__ execution"| sub6["idaapi.install_hexrays_callback"]
    sub6 -->|"Registers hook"| sub7["hexrays_events_callback_m"]
    sub7 -->|"Listens for"| sub8["idaapi.hxe_maturity"]
    sub8 -->|"Triggers at"| sub9["idaapi.CMAT_FINAL"]
    sub9 -->|"Iterates over"| sub10["used_pats"]
    sub10 -->|"Instantiates"| sub11["traverse.FuncProcessor"]
    sub11 -->|"Instantiates"| sub12["Matcher.Matcher"]
```
Sources: `HRAST.py:80-106` [HRAST.py:80-105]()

---

## Runtime Management Workflow

HRAST provides several global control functions inside `HRAST.py` to manage patterns, debugging output, and hook lifecycles dynamically without restarting IDA.

| Function Name | File and Line Range | Description |
| ------------- | ------------------- | ----------- |
| `reLOAD()` | `[HRAST.py:60-68]()` | Reloads the `ready_patterns` module, clears existing patterns, evaluates pattern string definitions, and rebuilds the `used_pats` tuple list. |
| `unLOAD()` | `[HRAST.py:70-73]()` | Clears the `used_pats` list, effectively disabling all active AST transformations during subsequent decompiler refreshes. |
| `deBUG()` | `[HRAST.py:75-78]()` | Toggles the global `DEBUG` boolean flag, enabling verbose traversal and matching trace messages in the IDA output window. |
| `hr_remove()` | `[HRAST.py:100-102]()` | Uninstalls the `hexrays_events_callback_m` callback from Hex-Rays, fully detaching HRAST from IDA. |

Sources: `HRAST.py:60-102` [HRAST.py:60-102]()

---

## Pattern Compilation and Execution Workflow

Patterns are defined in `ready_patterns.py` as tuples containing template code strings, replacement functions, and chain configuration flags [README.md:18-20](). Calling `reLOAD()` evaluates these string templates into active pattern objects stored in `used_pats` [HRAST.py:60-68]().

```
Title: "Runtime Workflow and Execution Architecture"

graph TD
    sub13["ready_patterns.py"] -->|"PATTERNS tuple list"| sub14["reLOAD"]
    sub14 -->|"eval()"| sub15["used_pats"]
    sub15 -->|"hxe_maturity / CMAT_FINAL"| sub16["hexrays_events_callback_m"]
    sub16 -->|"fcn, level"| sub17["traverse.FuncProcessor"]
    sub17 -->|"fcn"| sub18["Matcher.Matcher"]
    sub18 -->|"set_pattern / chain / replacer"| sub19["FuncProcessor.traverse_function"]
    sub19 -->|"Mutates ctree"| sub20["Pseudocode View"]
```
Sources: `HRAST.py:60-97` [HRAST.py:60-97](), `README.md:18-26` [README.md:18-26]()

---

## Reloading the Pseudocode View

Because HRAST operates on the fully optimized AST at maturity level `CMAT_FINAL` [HRAST.py:84-87](), modifications made to the `ctree` via rewrite callbacks require a refresh of the decompiler window to render the updated source code [README.md:21-22]().

1. Execute `reLOAD()` in the IDAPython prompt after modifying or creating patterns in `ready_patterns.py` [README.md:18-21]().
2. Navigate to or click within the target function's pseudocode view in IDA.
3. Press `F5` (or use the decompiler refresh mechanism) to force Hex-Rays to re-render the function using the mutated `ctree`.
4. If modifications cause an internal decompiler error (such as `interr 50680`), inspect `cverify.cpp` from the Hex-Rays SDK to identify AST structural invariant violations [README.md:16-16]().

Sources: `HRAST.py:80-97` [HRAST.py:80-97](), `README.md:16-26` [README.md:16-26]()

---

# Page: End-to-End Example Walkthrough

# End-to-End Example Walkthrough

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pics/after.png](pics/after.png)
- [pics/before.png](pics/before.png)
- [pics/cpp_after.png](pics/cpp_after.png)
- [pics/cpp_before.png](pics/cpp_before.png)
- [ready_patterns.py](ready_patterns.py)

</details>



## Purpose and Scope
This page provides a detailed walkthrough of real-world AST patterns and rewrites shipped with HRAST, focusing on how complex compiler-generated idioms (such as unrolled string-length loops and low-level API resolutions) are matched and transformed into high-level constructs. We examine the pattern definitions and replacer callbacks found in `ready_patterns.py` and trace their execution flow through the Hex-Rays ctree architecture.

Sources: `ready_patterns.py:1-208`

---

## 1. Inlined `strlen` Rewrite Walkthrough

Optimizing compilers (such as MSVC and GCC) frequently inline and vectorize string length calculations, producing verbose loops containing bitwise arithmetic constants (e.g., `0x1010101` and `0x80808080`) to scan 4 bytes at a time. HRAST identifies these multi-instruction blocks using `Patterns.ChainPattern` and collapses them into a clean helper call.

### Pattern Definition and Replacer Implementation

The `strlen_global` pattern matches an assignment of a base pointer, followed by a `do-while` loop containing pointer dereferences and bitwise checks, terminating with an assignment of the result register (`[ready_patterns.py:11-32]()`):

```python
strlen_global = """Patterns.ChainPattern([
    Patterns.ExprInst(Patterns.AsgnExpr(Patterns.VarBind("t1"), Patterns.ObjBind("strlenarg"))),
    Patterns.DoInst(Patterns.LnotExpr(Patterns.VarBind("t2")),Patterns.BlockInst([
        Patterns.ExprInst(Patterns.AsgnExpr(Patterns.VarBind("t3"), Patterns.PtrExpr(Patterns.AnyPattern()))),
        Patterns.ExprInst(Patterns.AsgAddExpr(Patterns.VarBind("t1"),Patterns.NumberExpr(Patterns.NumberConcrete(4)))),
        Patterns.ExprInst(Patterns.AsgnExpr(Patterns.VarBind("t2"),
                Patterns.BAndExpr(
                    Patterns.BAndExpr(
                        Patterns.BnotExpr(Patterns.VarBind("t3")),
                        Patterns.SubExpr(Patterns.VarBind("t3"), Patterns.NumberExpr(Patterns.NumberConcrete(0x1010101)))
                    ),
                    Patterns.NumberExpr(Patterns.NumberConcrete(0x80808080))
                )
            )
        ),
        ], False)
    ),
    Patterns.ExprInst(Patterns.AsgnExpr(Patterns.AnyPattern(), Patterns.AnyPattern())),
    Patterns.IfInst(Patterns.AnyPattern(), Patterns.AnyPattern()),
    Patterns.IfInst(Patterns.AnyPattern(), Patterns.AnyPattern()),
    Patterns.ExprInst(Patterns.AsgnExpr(Patterns.VarBind("res"), Patterns.AnyPattern()))
])"""
```

When this chain matches a sequence of statements in the `cinsn_t` stream, the `replacer_strlen_global` function extracts the captured variable bindings (`res`, `strlenarg`) and constructs a new assignment instruction invoking `strlen_inlined` via Hex-Rays API helpers (`[ready_patterns.py:34-50]()`):

```python
def replacer_strlen_global(idx, ctx):
    var = ctx.get_var("res")
    varname = ctx.get_var_name(var.idx)
    obj = ctx.get_obj("strlenarg")

    varexp = make_var_expr(var.idx, var.typ, var.mba)
    arg1 = make_obj_expr(obj.addr, obj.type, arg=True)
    arglist = ida_hexrays.carglist_t()
    arglist.push_back(arg1)
    val = ida_hexrays.call_helper(ida_hexrays.dummy_ptrtype(4, False), arglist, "strlen_inlined")
    insn = make_cexpr_insn(idx.ea, make_asgn_expr(varexp, val))

    idx.cleanup()
    idaapi.qswap(idx, insn)
    del insn
    return True
```

### Data Flow: Natural Language to Code Entity Space

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NL1["Compiler-Optimized Unrolled Strlen Loop"]
        NL2["High-Level Readable Strlen Call Expression"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CE1["ready_patterns.py:strlen_global"]
        CE2["ready_patterns.py:replacer_strlen_global"]
        CE3["ast_helper.py:make_cexpr_insn"]
        CE4["ida_hexrays.call_helper"]
    end

    NL1 -->|"Matched by"| CE1
    CE1 -->|"Triggers callback"| CE2
    CE2 -->|"Builds expression via"| CE3
    CE3 -->|"Emits helper"| CE4
    CE4 -->|"Renders as"| NL2

    classDef default fill:#FFFFFF,stroke:#000000,stroke-width:1px;
```

Sources: `ready_patterns.py:11-50`, `ast_helper.py:1-50`

---

## 2. API Resolution and Structural Rewrites

Beyond arithmetic loop collapsing, HRAST handles symbolic renaming patterns for dynamically resolved imports (`GetProcAddress`) and structure field reassignments.

### Dynamic API Renaming (`get_proc_addr`)

The `get_proc_addr` pattern matches assignments where a global function pointer is initialized via `GetProcAddress` with a string literal function name (`[ready_patterns.py:63-74]()`):

```python
get_proc_addr = """Patterns.ExprInst(
    Patterns.AsgnExpr(
        Patterns.ObjBind("fcnPtr"),
        Patterns.CastExpr(
            Patterns.CallExpr(
                Patterns.ObjConcrete(0x3),
                [Patterns.AnyPattern(), Patterns.ObjBind("fcnName")]
            )
        )
    )
)
"""
```

The corresponding callback `getProc_addr` reads the string literal from `fcnName` and renames the target global object at `fcnPtr` to match the imported API name (`[ready_patterns.py:76-83]()`):

```python
def getProc_addr(idx, ctx):
    import ida_bytes
    obj = ctx.get_obj("fcnPtr")
    name = ctx.get_obj("fcnName")
    name_str = ida_bytes.get_strlit_contents(name.addr, -1, -1)
    ida_name.set_name(obj.addr, name_str)
    return False
```

### Structural Renaming Data Flow

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NL_API["Generic Function Pointer Assignment"]
        NL_STRUCT["Obfuscated Struct Field Assignment"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CE_API["ready_patterns.py:get_proc_addr"]
        CE_CB1["ready_patterns.py:getProc_addr"]
        CE_STRUCT["ready_patterns.py:global_struct_fields_sub"]
        CE_CB2["ready_patterns.py:rename_struct_field_as_func_name"]
    end

    NL_API -->|"Matched by"| CE_API
    CE_API -->|"Invokes"| CE_CB1
    CE_CB1 -->|"Calls ida_name.set_name"| IDA_API["ida_name.set_name"]

    NL_STRUCT -->|"Matched by"| CE_STRUCT
    CE_STRUCT -->|"Invokes"| CE_CB2
    CE_CB2 -->|"Calls ida_struct.set_member_name"| IDA_STRUCT["ida_struct.set_member_name"]

    classDef default fill:#FFFFFF,stroke:#000000,stroke-width:1px;
```

Sources: `ready_patterns.py:63-125`

---

## 3. Deep Expression and Union Type Rewiring

For complex object-oriented patterns involving polymorphic dispatch or union type disambiguation, HRAST utilizes `DeepExprPattern` combined with `BindExpr` (`[ready_patterns.py:155-190]`). 

The `test_deep` rule matches nested pointer dereferences across structure offsets and updates the underlying union field selector based on variable type analysis (`[ready_patterns.py:192-208]()`):

```python
def test_xx(idx, ctx):
    import ida_typeinf
    uni = ctx.get_expr('union_type')
    var = ctx.get_var('v1')
    tname =  var.typ.dstr().split(' ')[0]
    tinfo = idaapi.tinfo_t()
    if tname == 'class1':
        idaapi.parse_decl2(idaapi.cvar.idati, 'vptr1_1 *;', tinfo, idaapi.PT_TYP)
        uni[0].type = tinfo
        uni[0].m = 0
    elif tname == "class2":
        idaapi.parse_decl2(idaapi.cvar.idati, 'struc_5 *;', tinfo, idaapi.PT_TYP)
        uni[0].type = tinfo
        uni[0].m = 1
    else:
        return False
    return True
```

Sources: `ready_patterns.py:155-208`

---

# Page: Core Engine

# Core Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HRAST.py](HRAST.py)
- [Matcher.py](Matcher.py)
- [traverse.py](traverse.py)

</details>



The core engine of HRAST implements the bridge between IDA Pro's Hex-Rays decompiler API, the Abstract Syntax Tree (AST) traversal mechanisms, and the pattern-matching pipeline. It intercepts decompilation events, recursively visits every instruction and expression node within a function's ctree, evaluates loaded declarative patterns against those nodes, and applies mutations safely.

For details, see the child pages:
- Hex-Rays Integration: [Hex-Rays Integration (HRAST.py)](#2.1)
- AST Traversal: [AST Traversal (FuncProcessor)](#2.2)
- Matcher and Match Context: [Matcher and Match Context](#2.3)

Sources: [HRAST.py:1-105](), [traverse.py:1-239](), [Matcher.py:1-167]()

---

## High-Level Pipeline Architecture

The execution flow begins when IDA Pro triggers Hex-Rays decompiler events. The core engine listens for maturity notifications, instantiates a function processor, and drives pattern evaluation over the AST nodes.

```mermaid
graph TD
    A["IDAProDecompiler"] --> B["hexrays_events_callback_m"]
    B --> C["FuncProcessor"]
    C --> D["Matcher"]
    D --> E["SavedCTX"]
    D --> F["PatternCheck"]
    F --> G["ReplaceIfNeed"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: [HRAST.py:80-97](), [traverse.py:13-22](), [Matcher.py:88-96]()

---

## Hex-Rays Integration

HRAST hooks into Hex-Rays via `idaapi.install_hexrays_callback()` [HRAST.py:105-105]() and listens for the `idaapi.hxe_maturity` event [HRAST.py:84-86](). When a function reaches `idaapi.CMAT_FINAL` maturity [HRAST.py:87-87](), the callback iterates through the active pattern list and initializes processing.

For details, see [Hex-Rays Integration (HRAST.py)](#2.1).

Sources: [HRAST.py:60-105]()

---

## AST Traversal (FuncProcessor)

The `FuncProcessor` class in `traverse.py` is responsible for recursive descent over function bodies (`cinsn_t` and `cexpr_t` nodes) [traverse.py:13-96](). It tracks block contexts (`curr_cblock`) [traverse.py:20-20]() and handles reanalysis flags (`need_reanalyze_cblock`) [traverse.py:120-120]() to ensure the AST remains consistent after an instruction or expression is mutated or removed.

For details, see [AST Traversal (FuncProcessor)](#2.2).

```mermaid
graph TD
    FunctionBody[Data: "fcn.body"] --> TraverseNode[Function: "FuncProcessor.traverse_node"]
    TraverseNode --> CheckPattern{Condition: "self.pattern is not None"}
    CheckPattern -->|Match| ExecuteReplace[Function: "Matcher.replace_if_need"]
    CheckPattern -->|No Match| ProcessInst[Function: "FuncProcessor.process_inst_and_get_next"]
    ProcessInst --> TraverseChildren[Function: "FuncProcessor.traverse_node"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: [traverse.py:13-145]()

---

## Matcher and Match Context

The `Matcher` class coordinates pattern checking against individual nodes while `SavedCTX` manages captured variables (`SavedVar`) [Matcher.py:12-19]() and references (`SavedMemRef`, `SavedObj`) [Matcher.py:5-25]() during a match attempt. It supports both single-instruction matches and multi-instruction statement chains (`is_chain()`) [Matcher.py:130-131](), utilizing `replace_if_need()` to perform AST rewrites [Matcher.py:139-167]().

For details, see [Matcher and Match Context](#2.3).

Sources: [Matcher.py:1-167]()

---

# Page: Hex-Rays Integration (HRAST.py)

# Hex-Rays Integration (HRAST.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HRAST.py](HRAST.py)

</details>



The purpose of this page is to document the integration layer of HRAST with IDA Pro's Hex-Rays decompiler API, centered around `HRAST.py`. This component acts as the bridge between IDA's decompiler event notifications and the HRAST match-and-rewrite engine.

## Overview of Hex-Rays Integration

`HRAST.py` establishes the core event hook into the Hex-Rays decompiler pipeline, manages pattern loading and reloading workflows, and defines lookup tables for Hex-Rays events and ctree maturity levels. 

The primary entry point for Hex-Rays interaction is the event callback function `hexrays_events_callback_m`, which listens to decompiler events and intercepts AST generation when a function reaches maturity [HRAST.py:80-97]().

---

## Key Data Structures and Tables

`HRAST.py` defines two dictionary mappings that translate numerical Hex-Rays API constants into descriptive string identifiers, which are useful for debugging and logging:

1. **`EVENTS_HEXR`**: Maps integer event IDs (0 to 110) to their corresponding Hex-Rays callback event names (e.g., `hxe_flowchart`, `hxe_maturity`, `hxe_refresh_pseudocode`) [HRAST.py:14-39]().
2. **`CMAT_LEVEL`**: Maps ctree maturity levels (0 to 8) to their constant names, ranging from `CMAT_ZERO` to `CMAT_FINAL` [HRAST.py:41-51]().

### Table: Hex-Rays Maturity and Event Mappings

| Constant Table | Key Range | Description | Notable Entries |
| -------------- | --------- | ----------- | --------------- |
| `EVENTS_HEXR`  | 0–110     | Decompiler lifecycle and UI events | `hxe_maturity` (7), `hxe_open_pseudocode` (100) |
| `CMAT_LEVEL`   | 0–8       | Ctree optimization/maturity stages | `CMAT_BUILT` (1), `CMAT_FINAL` (8) |

Sources: `HRAST.py:14-51`

---

## Event Callback Architecture (`hexrays_events_callback_m`)

The decompiler callback `hexrays_events_callback_m` is registered with IDA via `idaapi.install_hexrays_callback` [HRAST.py:105](). When Hex-Rays fires an event, the callback checks whether the event matches `idaapi.hxe_maturity` and if the maturity level equals `idaapi.CMAT_FINAL` [HRAST.py:84-87]().

When both conditions are met, HRAST iterates over all loaded patterns (`used_pats`), initializes a `traverse.FuncProcessor` for the function `fcn`, sets up a `Matcher.Matcher` instance with the specific pattern, chain, and replacer callback, and triggers the AST traversal [HRAST.py:88-96]().

```mermaid
graph TD
    A["idaapi.install_hexrays_callback"] --> B["hexrays_events_callback_m(*args)"]
    B --> C{"ev == hxe_maturity?"}
    C -- Yes --> D{"level == CMAT_FINAL?"}
    C -- No --> E["Return 0"]
    D -- Yes --> F["Iterate over used_pats"]
    D -- No --> E
    F --> G["traverse.FuncProcessor(fcn)"]
    G --> H["Matcher.Matcher(fcn_proc.fcn, None)"]
    H --> I["Attach pattern, chain, replacer"]
    I --> J["func_proc.traverse_function()"]
    J --> E
```
*Diagram 1: Control flow of the Hex-Rays event callback integration.*

Sources: `HRAST.py:80-97`

---

## Pattern Loading and Lifecycle Management

`HRAST.py` provides utility functions to load, reload, and unload patterns interactively during an IDA debugging session:

- **`reLOAD()`**: Reloads the `ready_patterns` module dynamically, clears `used_pats`, and compiles the pattern definitions from `ready_patterns.PATTERNS` using `eval()` [HRAST.py:60-68]().
- **`unLOAD()`**: Clears the active `used_pats` list, effectively disabling pattern matching without removing the hook [HRAST.py:70-73]().
- **`deBUG()`**: Toggles the global `DEBUG` flag, controlling verbose output during traversal and matching [HRAST.py:75-78]()
- **`hr_remove()`**: Uninstalls the Hex-Rays callback using `idaapi.remove_hexrays_callback` [HRAST.py:100-101]().

```mermaid
graph TD
    sub:CodeEntitySpace["Code Entity Space"]
    sub:NaturalLanguageSpace["Natural Language Space"]

    sub:NaturalLanguageSpace -->|Interactive Workflow| sub:CodeEntitySpace

    A["User Script / REPL"] -->|Calls| B["reLOAD()"]
    B -->|Reloads| C["ready_patterns.py"]
    C -->|Parses PATTERNS| D["eval() in globals/locals"]
    D -->|Populates| E["used_pats[]"]

    F["User Script"] -->|Calls| G["deBUG()"]
    G -->|Toggles| H["DEBUG (bool)"]

    I["User Script"] -->|Calls| J["hr_remove()"]
    J -->|Invokes| K["idaapi.remove_hexrays_callback(hexrays_events_callback_m)"]
```
*Diagram 2: Linking pattern management functions to underlying code structures.*

Sources: `HRAST.py:60-101`

---

## Sources

- `HRAST.py`

---

# Page: AST Traversal (FuncProcessor)

# AST Traversal (FuncProcessor)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [traverse.py](traverse.py)

</details>



## Purpose and Scope

This page details the implementation of AST traversal within HRAST, centered around the `FuncProcessor` class defined in `traverse.py`. `FuncProcessor` is responsible for performing recursive descent over Hex-Rays ctree structures—specifically `cinsn_t` (instructions) and `cexpr_t` (expressions)—maintaining block execution context, evaluating pattern matches (both single instructions and chains), and orchestrating re-analysis when tree mutations invalidate instruction pointers.

Sources: [traverse.py:1-22]()

---

## Core Engine: `FuncProcessor`

The `FuncProcessor` class is instantiated for a given function (`fcn`) during the matching and rewriting lifecycle. It tracks the active pattern, replacer callback, current block nesting context, and debugging flags.

```python
class FuncProcessor(object):
    def __init__(self, fcn):
        self.expression_pattern = None
        self.pattern = None
        self.replacer = None
        self.fcn = fcn
        self.curr_cblock = []
        self.DEBUG = False
```

The entry point for function traversal is `traverse_function()`, which verifies that the function body is a valid instruction node (`cinsn_t`) before kicking off recursive descent via `traverse_node()`.

Sources: [traverse.py:13-22](), [traverse.py:91-97]()

---

## Instruction Dispatch and Recursive Descent

Recursive descent over instructions is driven by `traverse_node()` and `process_inst_and_get_next()`. The engine switches on the instruction's `opname` property to handle different control flow constructs (`block`, `if`, `do`, `while`, `for`, `switch`, `return`, etc.) and recursively traverse their inner components and child expressions.

```mermaid
graph TD
    A["traverse_node(node)"] --> B{"node.opname"}
    B -->|block| C["Push to curr_cblock"]
    B -->|expr| D["traverse_expr(node.cexpr)"]
    B -->|if| E["traverse_expr(node.cif.expr) & Sub-instructions"]
    B -->|while/do/for| F["Loop body & expression traversal"]
    B -->|switch| G["traverse_expr(node.cswitch.expr) & process_case"]
    C --> H["process_inst_and_get_next"]
    D --> H
    E --> H
    F --> H
    G --> H
    H --> I["Recursive traverse_node on children"]
```
Sources: [traverse.py:23-72](), [traverse.py:98-134]()

---

## Expression Processing and Operators

Expressions (`cexpr_t`) are processed through `process_expr()`. `FuncProcessor` maintains classification tables for binary and unary operations (`TWO_OP` and `ONE_OP`), allowing the traversal engine to inspect expression operands such as variables (`var`), member pointers (`memptr`), and member references (`memref`).

```python
    TWO_OP = [
        'asg', 'idx', 'sub', 'mul', 'add', 'land', 'lor', 'ult', 'ule', 'ugt',
        'uge', 'sle', 'slt', 'sgt', 'sge', 'eq', 'comma', 'sshr', 'ushr', 'bor',
        'asgushr', 'smod', 'xor', 'asgadd', 'asgsub', 'band', 'asgmul', 'asgbor',
        'asgband', 'ne', 'shl', 'fdiv', 'fmul', 'sdiv', 'udiv', 'asgshl',
        'asgmul', 'asgxor', 'fsub', 'asgsshr', 'asgsdiv', 'asgudiv', 'asgumod', 'asgsmod',
        'umod', 'fadd'
    ]

    ONE_OP = [
        'preinc', 'predec', 'lnot', 'ref', 'bnot', 'postinc', 'postdec', 'neg', 'fneg'
    ]
```

Sources: [traverse.py:146-169]()

---

## Block Context and Mutation Reanalysis

When the traversal encounters a block instruction (`opname == "block"`), it records the block node onto the `self.curr_cblock` stack. 

When a pattern matches and modifies or removes an instruction within a block, pointer invalidation can occur. To handle this safely, `FuncProcessor` sets `self.need_reanalyze_cblock = True`. This breaks the current child iteration loop and triggers a reanalysis (re-traversal) of the block to ensure subsequent nodes are correctly visited without crashing on dangling pointers.

```mermaid
graph TD
    A["traverse_node(node)"] --> B{"node.opname == block?"}
    B -->|Yes| C["self.curr_cblock.append(node)"]
    C --> D{"Pattern Match?"}
    B -->|No| D
    D -->|Match & Replace| E["self.need_reanalyze_cblock = True"]
    D -->|No Match| F["Process Child Instructions"]
    E --> G{"is block & need_reanalyze?"}
    F --> G
    G -->|True| H["Re-traverse block node"]
    G -->|False| I["Pop curr_cblock & Finish"]
```
Sources: [traverse.py:105-145]()

---

## Code Entity Mapping

The following diagram maps the architectural components of `traverse.py` to their respective code structures in the HRAST engine:

```mermaid
graph TD
    subgraph "Natural Language Space"
    NS1["Recursive AST Traversal"]
    NS2["Block Context Tracking"]
    NS3["Mutation Reanalysis"]
    end

    subgraph "Code Entity Space"
    CE1["FuncProcessor.traverse_node()"]
    CE2["FuncProcessor.process_inst_and_get_next()"]
    CE3["FuncProcessor.curr_cblock stack"]
    CE4["need_reanalyze_cblock flag"]
    end

    NS1 --> CE1
    NS1 --> CE2
    NS2 --> CE3
    NS3 --> CE4
```
Sources: [traverse.py:13-145]()

---

# Page: Matcher and Match Context

# Matcher and Match Context

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Matcher.py](Matcher.py)

</details>



## Purpose and Scope

This page details the implementation of the pattern matching engine core found in `Matcher.py`. The matching system is responsible for evaluating tree patterns against Hex-Rays `cexpr_t` and `cinsn_t` nodes, capturing matched variables, objects, and memory references into a centralized context container (`SavedCTX`), and executing structural rewrites via `replace_if_need()`. 

Sources: [Matcher.py:1-167]()

---

## Matcher Lifecycle and State Management

The `Matcher` class [Matcher.py:88-99]() serves as the primary driver for evaluating a pattern against a specific function's AST nodes. During traversal, a `Matcher` instance is initialized with a target function `fcn` and a root `pattern`.

```mermaid
graph TD
    A["Initializer"] --> B["Matcher.__init__(fcn, pattern)"]
    B --> C["SavedCTX(fcn)"]
    C --> D["Matcher.check(expr)"]
    D --> E["Pattern.check(expr, self)"]
    E --> F["Matcher.replace_if_need()"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Matcher Lifecycle and Execution Flow (Natural Language to Code Entity Space)*

Sources: [Matcher.py:88-106]()

The lifecycle consists of the following states and operations:
* **Initialization**: `__init__(fcn, pattern)` [Matcher.py:90-99]() sets up the local context wrapper `SavedCTX`, unassigned node references, and chain states.
* **Evaluation**: `check(expr)` [Matcher.py:103-105]() resets the context state and delegates matching down the pattern hierarchy via `pattern.check(expr, self)`.
* **State Tracking**: Methods like `set_node()` [Matcher.py:116-117](), `set_cblk_and_node()` [Matcher.py:119-122](), and `save_cnt()` [Matcher.py:123-124]() track which AST node matched and how many instructions participated in a block chain match.

Sources: [Matcher.py:88-125]()

---

## Match Context and Saved Entities

When a pattern matches portions of an AST, bindings and metadata are stored within a `SavedCTX` instance [Matcher.py:27-86](). This container abstracts access to local variables, global objects, memory offsets, and expression lists.

### Context Storage Classes
* `SavedObj` [Matcher.py:5-10](): Encapsulates global object references using address (`addr`) and type (`typ`).
* `SavedVar` [Matcher.py:12-18](): Represents local variables captured during matching, tracking index (`idx`), type (`typ`), and Microcode Building Block Analyzer (`mba`).
* `SavedMemRef` [Matcher.py:20-25](): Stores memory reference details including effective address (`ea`) and displacement (`offset`).
* `SavedCTX` [Matcher.py:27-86](): Central registry holding dictionaries for objects (`self.obj`), variables (`self.vars`), memory references (`self.memref`), saved instructions (`self.saved_insns`), and expressions (`self.saved_expressions`).

```mermaid
graph TD
    SC["SavedCTX"] --> SO["SavedObj (addr, type)"]
    SC --> SV["SavedVar (idx, typ, mba)"]
    SC --> SM["SavedMemRef (ea, offset)"]
    SC --> SE["saved_expressions"]
    SC --> SI["saved_insns"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Match Context Entity Relationship (Code Entity Space)*

Sources: [Matcher.py:5-86]()

---

## Chains and Chain Observers

For patterns that span multiple sequential instructions inside a basic block (`cblock_t`), HRAST uses chain-based matching.

* **Chain Checking**: `check_chain(node)` [Matcher.py:107-114]() evaluates sequential nodes against a `ChainPattern`. If a match fails mid-chain, `self.ctx.clear_ctx()` is invoked to wipe partial state.
* **Chain Observers**: `is_chain_observer()` [Matcher.py:133-135]() checks if the current matcher is operating as a chain and if `pattern.make_mod` is set, indicating that the observer should coordinate multi-instruction mutations.
* **Block Completion**: `finish_cblock()` [Matcher.py:126-129]() resets pattern traversal positions upon completing a basic block scan.

Sources: [Matcher.py:107-135]()

---

## Replacement Execution

Once a pattern successfully matches an expression or instruction chain, the engine executes modifications through `replace_if_need()` [Matcher.py:139-167]().

```mermaid
graph TD
    A["replace_if_need()"] --> B{"self.replacer is not None?"}
    B -- Yes --> C{"is_chain() and not is_chain_observer()?"}
    C -- Yes --> D["replacer(self.node, self.ctx)"]
    C -- No --> E["Iterate cblock, remove matched cnt instructions, populate saved_insns"]
    E --> F["replacer(target_node, self.ctx)"]
    B -- No --> G["Return False"]
    D --> H["Clear Context & Return True"]
    F --> H

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3: Replacement Flow in replace_if_need()*

Sources: [Matcher.py:139-167]()

The replacement logic handles two distinct scenarios:
1. **Single Node Replacement**: If not operating on a chain (or acting as a chain observer), the `replacer` callback is invoked directly with `self.node` and `self.ctx` [Matcher.py:144-147]().
2. **Chain Replacement**: When matching multi-instruction patterns, `replace_if_need()` locates the instruction index within `self.blk.cblock`, removes the consumed instructions up to count `cnt`, appends them to `self.ctx.saved_insns` for potential reuse, and invokes the replacer on the final target node [Matcher.py:149-165]().

Sources: [Matcher.py:139-167]()

---

# Page: Pattern Language

# Pattern Language

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Patterns/Patterns.py](Patterns/Patterns.py)
- [Patterns/__init__.py](Patterns/__init__.py)

</details>



## Purpose and Scope

The `Patterns` package provides a composable, declarative pattern-matching language designed specifically for the Hex-Rays AST (`ctree`), which consists of expressions (`cexpr_t`) and instructions (`cinsn_t`) [Patterns/Patterns.py:4-90](). By combining atomic matchers, logical operators, structural combinators, and deep traversal utilities, rules can inspect complex decompiled code patterns cleanly without writing verbose manual AST-walking logic.

This is a parent overview page. Detailed documentation for specific sub-components is available in the child pages:
- [Base Patterns and Combinators](#3.1) — Base `Pattern` class, `AnyPattern`, `BinaryExpr`, `UnaryExpr`, `ChainPattern`, `DeepExprPattern`, and `GreedyPattern`.
- [Expression Patterns](#3.2) — Expression-specific matchers like `BindExpr`, variable/object/memory bindings, calls, and dynamic class generators (`BinaryGen`/`UnaryGen`).
- [Instruction Patterns](#3.3) — Instruction-level matchers including `IfInst`, `BlockInst`, and control-flow construct matchers.
- [Node Tables and Inner Traversal](#3.4) — Operator lookup tables (`ONE_OP`, `TWO_OP`) and inner-entity extraction helpers utilized by deep matchers.

---

## 3.1 Base Patterns and Combinators

The foundation of the pattern language is the abstract `Pattern` class, which defines a standard `check(expr, ctx)` interface [Patterns/Patterns.py:4-10](). Subclasses build upon this to match wildcards (`AnyPattern`), binary expressions with optional symmetry (`BinaryExpr`), unary expressions (`UnaryExpr`), sequential instruction chains (`ChainPattern`), deep recursive expression searches (`DeepExprPattern`), and block boundary stoppers (`GreedyPattern`) [Patterns/Patterns.py:13-90]().

```mermaid
graph TD
    Pattern["Pattern"] --> AnyPattern["AnyPattern"]
    Pattern --> BinaryExpr["BinaryExpr"]
    Pattern --> UnaryExpr["UnaryExpr"]
    ChainPattern["ChainPattern"]
    DeepExprPattern["DeepExprPattern"]
    GreedyPattern["GreedyPattern"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3.1: Inheritance and relationship hierarchy of base pattern primitives in Patterns.py.*

Sources: [Patterns/Patterns.py:4-90]()

For a deep dive into the implementation of base matchers and combinators, see [Base Patterns and Combinators](#3.1).

---

## 3.2 Expression Patterns

Building on the base pattern primitives, expression-specific patterns target `cexpr_t` nodes. These include explicit AST node binding primitives (`BindExpr`, `VarBind`, `ObjBind`), memory reference extractors (`MemRef*`, `Memptr`, `Ptr`), function call matchers (`CallExpr`), casts, constants, and helper wrappers [Patterns/__init__.py:2](). Additionally, dynamic class generation utilities (`BinaryGen`, `UnaryGen`) allow programmatic creation of expression-matching classes on the fly.

```mermaid
graph TD
    ExprPattern["Expression Matchers"] --> Bindings["BindExpr / VarBind / ObjBind"]
    ExprPattern --> Memory["MemRef / Memptr / Ptr"]
    ExprPattern --> Calls["CallExpr"]
    ExprPattern --> Generators["BinaryGen / UnaryGen"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3.2: Expression pattern categorization mapping natural expression concepts to code-level structures.*

Sources: [Patterns/__init__.py:1-3]()

For details on expression bindings and dynamic generators, see [Expression Patterns](#3.2).

---

## 3.3 Instruction Patterns

Instruction patterns operate on `cinsn_t` nodes, matching control flow and statement structures [Patterns/__init__.py:3](). These include conditional statements (`IfInst`), block containers with strict or greedy matching semantics (`BlockInst`), and iterative or branching structures like `While`, `Do`, `For`, `Switch`, `Return`, expression statements, single instructions, and empty nodes.

Sources: [Patterns/__init__.py:1-3]()

For detailed documentation on control flow matchers, see [Instruction Patterns](#3.3).

---

## 3.4 Node Tables and Inner Traversal

To support advanced matchers like `DeepExprPattern` [Patterns/Patterns.py:66-78]() which search inside instruction bodies for nested expressions, the package relies on operator lookup tables (`ONE_OP`, `TWO_OP`) and helper routines in inner-entity traversal modules. These components safely unpack complex nested AST nodes without causing traversal faults.

```mermaid
graph TD
    DeepExpr["DeepExprPattern.check()"] --> Traversal["traversal.get_inner_expr_to_check()"]
    Traversal --> Tables["Node Tables (ONE_OP / TWO_OP)"]
    Tables --> ASTNode["cexpr_t / cinsn_t Child Nodes"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3.4: Traversal workflow connecting deep pattern evaluation with inner AST entity extraction.*

Sources: [Patterns/Patterns.py:66-78](), [Patterns/__init__.py:1-3]()

For details on operator tables and traversal mechanics, see [Node Tables and Inner Traversal](#3.4).

---

# Page: Base Patterns and Combinators

# Base Patterns and Combinators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Patterns/Patterns.py](Patterns/Patterns.py)

</details>



### Purpose and Scope
This section covers the foundational pattern classes and combinators defined in `Patterns/Patterns.py`. These classes form the vocabulary of the HRAST pattern-matching engine, allowing developers to construct modular, declarative rules to match expressions, instructions, and sequences within the Hex-Rays ctree.

---

### The Base `Pattern` Class and `AnyPattern`

The `Pattern` class serves as the abstract base interface for all matching entities in HRAST [Patterns/Patterns.py:4-10](). It defines a uniform method signature `check(self, expr, ctx)` which evaluates a ctree node against the pattern criteria using a matching context (`ctx`).

The simplest concrete implementation is `AnyPattern`, which inherits from `Pattern` and acts as a universal wildcard [Patterns/Patterns.py:13-16](). Its `check` method unconditionally returns `True`, allowing any expression or instruction node to match.

```mermaid
graph TD
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    Pattern["Pattern"] -->|"inherits"| AnyPattern["AnyPattern"]
    Pattern -->|"defines interface"| CheckMethod["check(self, expr, ctx)"]
    AnyPattern -->|"always returns True"| TrueVal["True"]

    class Pattern,AnyPattern,CheckMethod,TrueVal default;
```
*Diagram 1: Class Hierarchy and Code Entities for `Pattern` and `AnyPattern`.*

Sources: `Patterns/Patterns.py:4-16`

---

### Binary and Unary Expression Primitives

Expression evaluation relies heavily on structural primitives that inspect sub-nodes:

*   **`BinaryExpr`**: Matches binary tree nodes (`cexpr_t`) [Patterns/Patterns.py:19-34](). It takes `left`, `rigth`, and an optional `simmetric` boolean flag. During `check(self, expr, ctx)`, it evaluates `expr.x` against `self.left` and `expr.y` against `self.rigth`. If `simmetric` is set to `True`, it additionally tests the inverse combination (`expr.y` against `self.left` and `expr.x` against `self.rigth`) to handle commutative operations [Patterns/Patterns.py:27-33]().
*   **`UnaryExpr`**: Wraps a single operand pattern [Patterns/Patterns.py:36-43](). Its `check(self, expr, ctx)` method delegates directly to `self.op.check(expr, ctx)` [Patterns/Patterns.py:42-43]().

```mermaid
graph TD
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    BinaryExpr["BinaryExpr"] -->|"evaluates"| Left["self.left.check(expr.x, ctx)"]
    BinaryExpr -->|"evaluates"| Right["self.rigth.check(expr.y, ctx)"]
    BinaryExpr -->|"if simmetric=True"| Sym["self.left.check(expr.y, ctx) and self.rigth.check(expr.x, ctx)"]
    UnaryExpr["UnaryExpr"] -->|"delegates"| Op["self.op.check(expr, ctx)"]

    class BinaryExpr,UnaryExpr,Left,Right,Sym,Op default;
```
*Diagram 2: Code Entities and Evaluation Logic for `BinaryExpr` and `UnaryExpr`.*

Sources: `Patterns/Patterns.py:19-43`

---

### `ChainPattern` Combinator

`ChainPattern` enables stateful sequential matching across multiple statements or nodes [Patterns/Patterns.py:46-64](). It maintains an internal pointer `self.pos` over a list of sub-patterns `_list` [Patterns/Patterns.py:48-50]().

When `check(self, inst, ctx)` is invoked:
1. It tests the current instruction against `self._list[self.pos]` [Patterns/Patterns.py:53-54]().
2. On success, it increments `self.pos`. If the end of the list is reached, it records the match count via `ctx.save_cnt(self.pos + 1)` and resets `self.pos` to `0` [Patterns/Patterns.py:55-60]().
3. On failure, `self.pos` resets immediately to `0` [Patterns/Patterns.py:61-62]().

```mermaid
graph TD
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    ChainPattern["ChainPattern.check(inst, ctx)"] --> MatchCheck{"self._list[self.pos].check"}
    MatchCheck -->|True| IncPos["self.pos += 1"]
    MatchCheck -->|False| ResetPos["self.pos = 0"]
    IncPos --> IsEnd{"self.pos == len(_list)"}
    IsEnd -->|Yes| SaveCnt["ctx.save_cnt(...) and self.pos = 0"]
    IsEnd -->|No| ReturnTrue["Return True"]

    class ChainPattern,MatchCheck,IncPos,ResetPos,IsEnd,SaveCnt,ReturnTrue default;
```
*Diagram 3: Control Flow of `ChainPattern` State Machine.*

Sources: `Patterns/Patterns.py:46-64`

---

### `DeepExprPattern` Combinator

`DeepExprPattern` allows matching expressions located arbitrarily deep within an instruction or parent expression [Patterns/Patterns.py:66-78](). 

It wraps a target expression pattern (`self._expr`) [Patterns/Patterns.py:68-69](). Its `check(self, inst, ctx)` method first checks the top-level node `inst` [Patterns/Patterns.py:71-72](). If that fails, it retrieves all inner nested expressions by calling `traversal.get_inner_expr_to_check(inst)` and iterates through them to find a match [Patterns/Patterns.py:74-77]().

```mermaid
graph TD
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    DeepExprPattern["DeepExprPattern.check(inst, ctx)"] --> TopCheck{"self._expr.check(inst, ctx)"}
    TopCheck -->|True| RetTrue1["Return True"]
    TopCheck -->|False| GetInner["traversal.get_inner_expr_to_check(inst)"]
    GetInner --> Loop["Iterate over inner exprs i"]
    Loop --> InnerCheck{"self._expr.check(i, ctx)"}
    InnerCheck -->|True| RetTrue2["Return True"]
    InnerCheck -->|False| Next["Next expr"]

    class DeepExprPattern,TopCheck,RetTrue1,GetInner,Loop,InnerCheck,RetTrue2,Next default;
```
*Diagram 4: Data Flow and Traversal in `DeepExprPattern`.*

Sources: `Patterns/Patterns.py:66-78`

---

### `GreedyPattern` Combinator

`GreedyPattern` is designed to match a continuous sequence of instructions terminated by a specific boundary condition known as a stopper [Patterns/Patterns.py:80-90](). 

It is initialized with a `stopper` pattern [Patterns/Patterns.py:83-84](). Its core method `check_greedy(self, inst, ctx)` evaluates whether the given instruction matches the stopper criteria [Patterns/Patterns.py:86-90]().

Sources: `Patterns/Patterns.py:80-91`

---

# Page: Expression Patterns

# Expression Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Patterns/Expressions.py](Patterns/Expressions.py)
- [Patterns/Nodes.py](Patterns/Nodes.py)

</details>



## Purpose and Scope

The `Patterns/Expressions.py` module defines concrete expression matching classes utilized by HRAST to inspect, bind, and validate components of Hex-Rays `cexpr_t` abstract syntax trees. Expression patterns inherit from base pattern classes (`p.Pattern`, `p.UnaryExpr`) and implement the `check(self, expr, ctx)` protocol. They handle variable bindings, global object references, memory dereferences, function calls, literal values, helper intrinsic calls, and dynamic operator class generation.

Sources: `Patterns/Expressions.py:1-234`

---

## Variable and Object Binds

Variable and object binding patterns capture specific `cexpr_t` instances during tree traversal and record them into the active match context (`ctx`). 

* `BindExpr`: Binds an arbitrary expression pattern to a custom type key in the match context [Patterns/Expressions.py:8-20]().
* `VarBind`: Matches a `var` expression node, verifying or recording the variable index (`idx`), type, and Microcode Block Analysis (`mba`) handle [Patterns/Expressions.py:118-132]().
* `ObjBind`: Matches an `obj` expression node, binding global object addresses and types [Patterns/Expressions.py:134-148]().
* `VarName` & `VarExpr`: Inspect variable names and operand expressions specifically [Patterns/Expressions.py:21-38]().

```mermaid
graph TD
    A["cexpr_t"] --> B{opname}
    B -->|var| C[VarBind]
    B -->|obj| D[ObjBind]
    B -->|arbitrary| E[BindExpr]
    C -->|Save Var| F["ctx.ctx.save_var()"]
    D -->|Save Obj| G["ctx.ctx.save_obj()"]
    E -->|Save Expr| H["ctx.ctx.save_expr()"]

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: Binding Pattern Decision Flow (Natural Language to Code Entities)*

Sources: `Patterns/Expressions.py:8-148`

---

## Memory Reference and Pointer Expressions

Memory layout matching is handled by dedicated classes that verify offsets, sizes, and base addressing modes against Hex-Rays `memref`, `memptr`, and `ptr` expression operators.

* `MemRefGlobalBind`: Binds global memory references by checking underlying `obj` expression addresses [Patterns/Expressions.py:40-54]().
* `MemRefIdxGlobalBind`: Handles indexed global memory references (`memref` -> `idx` -> `obj`) [Patterns/Expressions.py:102-116]().
* `MemrefExpr`: Validates `memref` nodes against an expected inner expression and offset [Patterns/Expressions.py:74-86]().
* `MemptrExpr`: Validates pointer-based memory structures (`memptr`) with optional offset and pointer size filters [Patterns/Expressions.py:57-72]().
* `PtrExpr`: Matches raw pointer dereferences (`ptr`) with a designated pointer size [Patterns/Expressions.py:88-100]().

Sources: `Patterns/Expressions.py:40-116`

---

## Calls, Constants, and Helpers

Function calls and primitive constants are matched via specialized structural classes:

* `CallExpr`: Matches `call` expression nodes, validating the target function expression `fcn` and sequentially matching argument lists (`expr.a`) [Patterns/Expressions.py:150-169]().
* `CallExprExactArgs`: Ensures strict argument count matching in addition to validating individual arguments [Patterns/Expressions.py:170-190]().
* `ObjConcrete`: Matches concrete global object addresses (`obj`) [Patterns/Expressions.py:192-203]().
* `NumberConcrete` & `NumberExpr`: Inspect numeric literal values (`num`) [Patterns/Expressions.py:205-224]().
* `HelperExpr`: Matches Hex-Rays internal helper calls (`helper`) against an optional function name [Patterns/Expressions.py:226-234]().

```mermaid
graph TD
    CallCheck["CallExpr.check()"] --> OpCheck{expr.opname == call}
    OpCheck -->|Yes| FcnCheck["self.fcn.check(expr.x)"]
    FcnCheck -->|Pass| ArgIter[Iterate expr.a]
    ArgIter --> ArgCheck["self.args[idx].check(i)"]
    ArgCheck -->|All Match| ReturnTrue((True))
    ArgCheck -->|Mismatch| ReturnFalse((False))

    style CallCheck fill:none,stroke:#000,stroke-width:1px
    style OpCheck fill:none,stroke:#000,stroke-width:1px
    style FcnCheck fill:none,stroke:#000,stroke-width:1px
    style ArgIter fill:none,stroke:#000,stroke-width:1px
    style ArgCheck fill:none,stroke:#000,stroke-width:1px
    style ReturnTrue fill:none,stroke:#000,stroke-width:1px
    style ReturnFalse fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Call Expression Validation Workflow*

Sources: `Patterns/Expressions.py:150-234`

---

## Operator Tables and Dynamic Class Generation

Binary and unary operations are supported via comprehensive operator definition tables in `Patterns/Nodes.py`, which map friendly AST operation names to their internal Hex-Rays representations (`cot_*`).

| Operator Category | Source Definition | Target Operation Examples |
|-------------------|---|---|
| `TWO_OP` | `Patterns/Nodes.py:1-12` | `Asgn` (`asg`), `Add` (`add`), `Sub` (`sub`), `Mul` (`mul`), `Eq` (`eq`) |
| `ONE_OP` | `Patterns/Nodes.py:15-19` | `Preinc` (`preinc`), `Lnot` (`lnot`), `Neg` (`neg`), `Ref` (`ref`) |
| `TWO_OP_N` | `Patterns/Nodes.py:21-25` | Raw string names (`'asg'`, `'add'`, `'sub'`, `'mul'`) |
| `ONE_OP_N` | `Patterns/Nodes.py:27` | Raw unary string names (`'preinc'`, `'lnot'`, `'neg'`) |

These tables supply the metadata required by HRAST to dynamically generate matching classes for binary and unary syntax tree nodes (`BinaryGen` / `UnaryGen`), allowing concise rule definitions across all standard C operators.

Sources: `Patterns/Nodes.py:1-27`

---

# Page: Instruction Patterns

# Instruction Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Patterns/Instructions.py](Patterns/Instructions.py)

</details>



This section details the instruction-level pattern matchers defined in `Patterns/Instructions.py`. These matchers evaluate Hex-Rays ctree instruction nodes (`cinsn_t`) against declarative structural templates, inspecting opcodes, conditional expressions, loop components, and block hierarchies.

---

## Conditional and Loop Instruction Matchers

Instruction matchers in HRAST wrap IDA Pro's Hex-Rays API properties to evaluate complex control-flow structures. 

### `IfInst`
The `IfInst` class matches conditional branching statements (`cinsn_t` with `opname == "if"`). It takes a condition pattern, a "then" branch pattern, and an optional "else" branch pattern [Patterns/Instructions.py:6-13](). The `.check(insn, ctx)` method verifies the opcode, evaluates the condition against `insn.cif.expr`, tests the "then" branch against `insn.cif.ithen`, and validates the optional else block against `insn.cif.ielse` [Patterns/Instructions.py:14-24]().

### Loop Matchers (`WhileInst`, `DoInst`, `ForInst`)
*   `WhileInst`: Matches `while` loops (`insn.opname == "while"`), checking the loop expression (`insn.cwhile.expr`) and loop body (`insn.cwhile.body`) [Patterns/Instructions.py:107-117]().
*   `DoInst`: Matches `do-while` loops (`insn.opname == "do"`), checking the loop expression (`insn.cdo.expr`) and body (`insn.cdo.body`) [Patterns/Instructions.py:119-127]().
*   `ForInst`: Matches `for` loops (`insn.opname == "for"`), validating all four canonical components: initialization (`insn.cfor.init`), loop condition (`insn.cfor.expr`), step expression (`insn.cfor.step`), and loop body (`insn.cfor.body`) [Patterns/Instructions.py:147-159]().

### `SwitchInst`
The `SwitchInst` class matches `switch` statements (`insn.opname == "switch"`), validating the switch expression against `insn.cswitch.expr` [Patterns/Instructions.py:94-104]().

```mermaid
graph TD
    A["IfInst"] --> B["insn.cif.expr"]
    A --> C["insn.cif.ithen"]
    A --> D["insn.cif.ielse"]
    E["WhileInst"] --> F["insn.cwhile.expr"]
    E --> G["insn.cwhile.body"]
    H["ForInst"] --> I["insn.cfor.init"]
    H --> J["insn.cfor.expr"]
    H --> K["insn.cfor.step"]
    H --> L["insn.cfor.body"]
```
Sources: [Patterns/Instructions.py:6-24](), [Patterns/Instructions.py:94-159]()

---

## Block and Container Instruction Matchers

Blocks and structural wrapper instructions handle collections of nested instructions and fine-grained node classification.

### `BlockInst`
The `BlockInst` class processes `block` instructions (`insn.opname == "block"`), supporting two evaluation modes controlled by the `strict` boolean flag [Patterns/Instructions.py:44-49]().
*   **Strict Mode (`strict=True`)**: Requires exact cardinality and sequential matching between the pattern nodes (`self.nodes`) and the block elements (`inst.cblock`) [Patterns/Instructions.py:50-58]().
*   **Greedy/Flexible Mode (`strict=False`)**: Iterates through block elements allowing `GreedyPattern` instances to consume variable-length sequences or match flexibly [Patterns/Instructions.py:60-91]().

### `SingleInst` and `EmptyInst`
*   `SingleInst`: Ensures the target instruction is an expression or atomic statement, explicitly rejecting block, if, for, while, and do control structures before delegating to an inner matcher [Patterns/Instructions.py:26-37]().
*   `EmptyInst`: Matches empty statements where `insn.opname == "empty"` [Patterns/Instructions.py:38-42]().

```mermaid
graph TD
    A["BlockInst.check"] --> B{"inst.opname == block"}
    B -- No --> C["Return False"]
    B -- Yes --> D{"self.strict"}
    D -- True --> E["check_strict"]
    D -- False --> F["Greedy Sequence Scan"]
    E --> G["Match Length & Elements"]
    F --> H["Evaluate GreedyPattern or Normal Match"]
```
Sources: [Patterns/Instructions.py:26-92]()

---

## Expression and Terminal Instruction Matchers

### `ExprInst` and `ReturnInst`
*   `ExprInst`: Wraps expression-level patterns inside an instruction context, verifying that `expr.opname == "expr"` and checking the inner `expr.cexpr` [Patterns/Instructions.py:138-145]().
*   `ReturnInst`: Matches `return` instructions (`insn.opname == 'return'`) and evaluates the returned expression against `insn.creturn.expr` [Patterns/Instructions.py:130-136]().

Sources: [Patterns/Instructions.py:130-145]()

---

# Page: Node Tables and Inner Traversal

# Node Tables and Inner Traversal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Patterns/Nodes.py](Patterns/Nodes.py)
- [Patterns/traversal.py](Patterns/traversal.py)

</details>



Purpose and Scope: This section documents `Patterns/Nodes.py` and `Patterns/traversal.py`, which provide operator definitions (`ONE_OP` / `TWO_OP`) and inner-entity extraction utilities used by pattern matchers—specifically `DeepExprPattern`—to recursively inspect and traverse Hex-Rays ctree nodes (`cinsn_t` and `cexpr_t`).

---

## 1. Node Operator Tables (`Nodes.py`)

The `Patterns/Nodes.py` module defines two primary categories of ctree operators: unary operators and binary operators. Each category provides both tuples mapping friendly names to low-level opcode strings, and flat list collections used for membership testing during traversal and pattern generation [Patterns/Nodes.py:1-27]().

### Unary Operators
* `ONE_OP`: A list of tuples pairing capitalised display names with Hex-Rays opcode strings (e.g., `('Preinc', 'preinc')`, `('Lnot', 'lnot')`, `('Ref', 'ref')`) [Patterns/Nodes.py:15-19]().
* `ONE_OP_N`: A flat list containing the string opcodes for unary expressions (`'preinc'`, `'predec'`, `'lnot'`, `'ref'`, `'bnot'`, `'postinc'`, `'postdec'`, `'neg'`, `'fneg'`, `'str'`) [Patterns/Nodes.py:27]().

### Binary Operators
* `TWO_OP`: A list of tuples mapping binary operations (e.g., `('Asgn', 'asg')`, `('Add', 'add')`, `('Sub', 'sub')`, `('Mul', 'mul')`) [Patterns/Nodes.py:1-12]().
* `TWO_OP_N`: A flat list containing all binary opcode strings (e.g., `'asg'`, `'idx'`, `'sub'`, `'mul'`, `'add'`, `'land'`, `'lor'`, `'ne'`, `'shl'`, `'shr'`, etc.) [Patterns/Nodes.py:21-25]().

These tables are consumed by `Patterns/traversal.py` to route expression analysis and by dynamic class generators to instantiate matching classes for arbitrary ctree operators.

```
+-------------------------------------------------------+
                    Nodes.py Tables
+-------------------------------------------------------+
| ONE_OP:   [('Preinc', 'preinc'), ('Lnot', 'lnot'), ...] |
| ONE_OP_N: ['preinc', 'lnot', 'ref', 'bnot', ...]        |
| TWO_OP:   [('Asgn', 'asg'), ('Add', 'add'), ...]        |
| TWO_OP_N: ['asg', 'idx', 'sub', 'mul', 'add', ...]      |
+-------------------------------------------------------+
```

Sources: [Patterns/Nodes.py:1-27]()

---

## 2. Inner-Entity Extraction and Traversal (`traversal.py`)

The `Patterns/traversal.py` module handles structural decomposition of Hex-Rays ctree instructions (`cinsn_t`) and expressions (`cexpr_t`). It enables deep pattern matchers to walk down statement and expression trees.

### Key Functions

* `is_inst(node)`: Determines whether a node is an instance of `ida_hexrays.cinsn_t` [Patterns/traversal.py:4-5]().
* `is_expr(node)`: Determines whether a node is an instance of `ida_hexrays.cexpr_t` [Patterns/traversal.py:7-8]().
* `get_inner_entities_list(node)`: Inspects a `cinsn_t` based on its `.opname` (e.g., `"block"`, `"if"`, `"do"`, `"return"`, `"while"`, `"for"`) and returns its immediate child statements or expressions [Patterns/traversal.py:25-58]().
* `get_inner_entities_list_expr(exp)`: Inspects a `cexpr_t` based on its `.opname` (e.g., `"memptr"`, `"call"`, `"cast"`, or unary/binary operators via `Nodes.ONE_OP_N` and `Nodes.TWO_OP_N`) and returns nested child expressions recursively [Patterns/traversal.py:60-86]().
* `get_inner_expr_to_check(node)`: Combines instruction and expression traversal to flatten a node and all of its descendants into a single list of expressions to be evaluated by deep matchers like `DeepExprPattern` [Patterns/traversal.py:10-23]().

```
+--------------------------------------------------------------------------+
                    Traversal Flow & Entity Extraction
+--------------------------------------------------------------------------+
| traversal.py:get_inner_expr_to_check(node)                               |
|   ├── Check if node is cinsn_t or cexpr_t                                |
|   ├── If cinsn_t -> get_inner_entities_list(node)                        |
|   │     └── Extract child blocks, conditions, and return expressions     |
|   └── If cexpr_t -> get_inner_entities_list_expr(exp)                    |
|         └── Recursively collect operands (.x, .y, .z, arguments .a)      |
+--------------------------------------------------------------------------+
```

Sources: [Patterns/traversal.py:1-86]()

---

## 3. Interaction with DeepExprPattern

`DeepExprPattern` relies on the traversal helpers to search arbitrarily nested sub-expressions within a statement or outer expression without requiring rigid, manual tree-walking code in every rule definition. 

```
+-------------------------------------------------------------------------+
                      Natural Language to Code Mapping
+-------------------------------------------------------------------------+
| [Natural Language]                [Code Entity Space]                   |
| ------------------                -------------------                   |
| Unary Operator Table    --------> Patterns/Nodes.py (ONE_OP, ONE_OP_N)    |
| Binary Operator Table   --------> Patterns/Nodes.py (TWO_OP, TWO_OP_N)    |
| Statement Inspector     --------> Patterns/traversal.py:get_inner_entities_list |
| Expression Recursion    --------> Patterns/traversal.py:get_inner_entities_list_expr |
| Deep Expression Match   --------> Patterns/traversal.py:get_inner_expr_to_check |
+-------------------------------------------------------------------------+
```

Sources: [Patterns/traversal.py:10-86](), [Patterns/Nodes.py:1-27]()

---

# Page: Writing Patterns and Rewrites

# Writing Patterns and Rewrites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ast_helper.py](ast_helper.py)
- [ready_patterns.py](ready_patterns.py)

</details>



This section covers the process of authoring new rules within HRAST, focusing on declarative `PATTERNS` tuples, Python replacer callbacks, and programmatically building new Hex-Rays ctree nodes.

## Overview of Pattern Authoring

Authoring rules in HRAST combines string-based pattern definitions with Python logic. A pattern rule consists of:
1. A declarative pattern specification (such as `strlen_global` or `global_struct_fields_sub`) that matches specific `cinsn_t` or `cexpr_t` structures.
2. A replacer callback function (such as `replacer_strlen_global` or `rename_struct_field_as_func_name`) that inspects matched variables or expressions via `MatchContext` and modifies or swaps out the instruction.
3. Helper functions from `ast_helper.py` that construct replacement `cexpr_t` and `cinsn_t` nodes.

```mermaid
graph TD
    sub:NaturalLanguageSpace["Natural Language Space"]
    code:CodeEntitySpace["Code Entity Space"]

    sub:NaturalLanguageSpace -->|"Declares String Pattern"| code:CodeEntitySpace
    sub:NaturalLanguageSpace -->|"Defines Replacer Logic"| code:CodeEntitySpace

    sub:NaturalLanguageSpace: "Rule Authoring Concept" --> code:CodeEntitySpace: "ready_patterns.py"
    code:CodeEntitySpace: "ready_patterns.py" -->|"Uses Patterns API"| code:CodeEntitySpace: "Patterns package"
    code:CodeEntitySpace: "ready_patterns.py" -->|"Invokes Callbacks"| code:CodeEntitySpace: "replacer_strlen_global"
    code:CodeEntitySpace: "replacer_strlen_global" -->|"Calls Factories"| code:CodeEntitySpace: "ast_helper.py"

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `ready_patterns.py:11-50`, `ast_helper.py:1-131`

---

## 4.1 Built-in Patterns (`ready_patterns.py`)

The `ready_patterns.py` module contains a catalog of shipped rewrite rules and test cases. These examples demonstrate how to match complicated idioms (like inlined string length loops, `GetProcAddress` resolutions, global structure field renaming, and nested union type switching) and replace them with cleaner representations or annotations.

For complete details on the rule catalog, see [Built-in Patterns (ready_patterns.py)](#4.1).

Sources: `ready_patterns.py:1-208`

---

## 4.2 ctree Construction Helpers (`ast_helper.py`)

When a pattern matches, the replacer callback frequently needs to build custom expressions and instructions to replace the original nodes. The `ast_helper.py` module provides factory functions such as `make_call_expr`, `make_helper_expr`, `make_number_expr`, `make_cexpr_insn`, and `make_cblock_insn` to simplify ctree generation. It also handles node ownership flags like `thisown` and user-comment attachments.

```mermaid
graph TD
    sub:NaturalLanguageSpace["Pattern Replacement Action"]
    code:CodeEntitySpace["Code Entity Space"]

    sub:NaturalLanguageSpace -->|"Builds New Expression"| code:CodeEntitySpace

    code:CodeEntitySpace: "replacer_strlen_global" -->|"Calls Factory"| code:CodeEntitySpace: "ast_helper.py:make_obj_expr"
    code:CodeEntitySpace: "replacer_strlen_global" -->|"Calls Factory"| code:CodeEntitySpace: "ast_helper.py:make_var_expr"
    code:CodeEntitySpace: "ast_helper.py:make_cexpr_insn" -->|"Produces cinsn_t"| code:CodeEntitySpace: "ida_hexrays.cinsn_t"

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `ast_helper.py:1-131`, `ready_patterns.py:34-50`

For complete details on construction helpers, see [ctree Construction Helpers (ast_helper.py)](#4.2).

Sources: `ast_helper.py:1-131`

---

## 4.3 Debugging and Dumping

Mutating the Hex-Rays ctree can be error-prone. Incorrect pointer handling, mismatched types, or invalid tree structures can trigger internal Hex-Rays errors such as `interr 50680` or assertions in `cverify.cpp`. HRAST provides debugging utilities in `dumper.py` and verbose tracing mechanisms to assist rule authors in diagnosing mismatch reasons and ctree structural issues.

For complete details on troubleshooting and dumping, see [Debugging and Dumping](#4.3).

Sources: `ready_patterns.py:1-208`, `ast_helper.py:1-131`

---

# Page: Built-in Patterns (ready_patterns.py)

# Built-in Patterns (ready_patterns.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ready_patterns.py](ready_patterns.py)

</details>



The `ready_patterns.py` module serves as a catalog of production-ready patterns shipped with HRAST. It demonstrates how to use the composable pattern primitives (`Patterns`) and context extractors (`SavedCTX`) to solve common decompilation bottlenecks, such as recognizing inlined standard library functions, cleaning up dynamic API resolution (`GetProcAddress`), automatically naming structure fields based on assigned functions, and handling complex nested memory structures or unions.

---

## 1. Inlined `strlen` Pattern (`strlen_global`)

Optimizing compilers frequently inline `strlen` operations, turning compact loops into bit-twiddling sequences involving magic constants like `0x01010101` and `0x80808080`. The `strlen_global` chain pattern recognizes this specific instruction sequence and replaces it with a clean helper call to `strlen_inlined`.

### Implementation Details

The pattern uses `Patterns.ChainPattern` [ready_patterns.py:11-32]() to match a sequence of instructions:
1. An assignment of an input pointer to a temporary variable (`t1`) [ready_patterns.py:12]().
2. A `do-while` loop utilizing bitwise operations to check for null bytes (`0x1010101`, `0x80808080`) [ready_patterns.py:13-27]().
3. Final assignment statements culminating in the result variable (`res`) [ready_patterns.py:28-31]().

When matched, `replacer_strlen_global` [ready_patterns.py:34-50]() extracts the target variable and argument object from the match context:
- `ctx.get_var("res")` [ready_patterns.py:35]() retrieves the result variable index and type.
- `ctx.get_obj("strlenarg")` [ready_patterns.py:37]() retrieves the source string object.
- `ida_hexrays.call_helper` [ready_patterns.py:43]() constructs a call to `strlen_inlined`.
- `idaapi.qswap` [ready_patterns.py:47]() swaps the matched instruction node with the newly constructed assignment instruction.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Pattern Matching & Replacement Pipeline"]
        InlinedLoop["Inlined strlen Assembly Loop"] --> Matcher["ChainPattern strlen_global"]
        Matcher --> Context["SavedCTX Bindings res & strlenarg"]
        Context --> Replacer["replacer_strlen_global"]
        Replacer --> NewCall["make_cexpr_insn strlen_inlined"]
    end

    Sources: ready_patterns.py:11-50
```

> **Diagram 1**: Bridge from natural language representation of an inlined string length loop to the concrete HRAST code entities (`strlen_global`, `replacer_strlen_global`, `call_helper`).

Sources: `ready_patterns.py:11-50`

---

## 2. Dynamic API Resolution Renaming (`get_proc_addr`)

Malware and heavily obfuscated binaries often resolve APIs dynamically via `GetProcAddress` and store the function pointers in global variables. The `get_proc_addr` pattern identifies these assignments and automatically renames the global variable to match the imported function name string.

### Implementation Details

- **Pattern Definition**: `get_proc_addr` [ready_patterns.py:63-74]() matches an expression where a global pointer (`fcnPtr`) receives a casted call to `GetProcAddress` with a string argument bound to `fcnName`.
- **Replacer Function**: `getProc_addr(idx, ctx)` [ready_patterns.py:76-83]() extracts the address of `fcnPtr` and the string address of `fcnName`. It reads the string contents using `ida_bytes.get_strlit_contents` [ready_patterns.py:81]() and updates the global variable name using `ida_name.set_name` [ready_patterns.py:82]().

```mermaid
graph TD
    subgraph CodeEntitySpace["API Resolution Renaming Flow"]
        GetProcCall["Patterns.CallExpr GetProcAddress"] --> Bind["Patterns.ObjBind fcnName"]
        Bind --> GetString["ida_bytes.get_strlit_contents"]
        GetString --> SetName["ida_name.set_name fcnPtr"]
    end

    Sources: ready_patterns.py:63-83
```

> **Diagram 2**: Data flow of the `get_proc_addr` rule, mapping binary import strings to IDA symbol names via `ready_patterns.py:76-83`.

Sources: `ready_patterns.py:63-83`

---

## 3. Structure Field Renaming (`global_struct_fields_sub`)

When initializing virtual method tables or function pointer structs, binaries frequently assign function pointers to structure member offsets via global struct references.

### Implementation Details

- **Pattern Definition**: `global_struct_fields_sub` [ready_patterns.py:99-107]() uses `Patterns.MemRefGlobalBind('stroff')` to bind the global structure field access and `Patterns.ObjBind('fcn')` to bind the assigned function object.
- **Replacer Function**: `rename_struct_field_as_func_name(idx, ctx)` [ready_patterns.py:109-125]() inspects the structure type information (`idaapi.get_struc`) and renames the specific structure member offset using `ida_struct.set_member_name` [ready_patterns.py:124]() to match the target function's name (`ida_name.get_name`) [ready_patterns.py:122]().

Sources: `ready_patterns.py:99-125`

---

## 4. Complex Deep Expressions & Union Handling (`test_deep`)

To handle complex scenarios involving unions and pointer casts (such as polymorphic class vptrs or union-based type switching), HRAST provides deep expression matching capabilities.

### Implementation Details

- **Pattern Definition**: `test_deep` [ready_patterns.py:155-173]() utilizes `Patterns.DeepExprPattern` [ready_patterns.py:163]() combined with `Patterns.MemptrExpr` [ready_patterns.py:164]() and `Patterns.BindExpr` [ready_patterns.py:160]() to traverse arbitrary nested pointer expressions without manually specifying every intermediate cast or dereference.
- **Replacer Function**: `test_xx(idx, ctx)` [ready_patterns.py:192-207]() evaluates the bound variable's type name (`var.typ.dstr()`) [ready_patterns.py:196]() and dynamically updates the union member index and type (`uni[0].type`, `uni[0].m`) based on whether it matches `class1` or `class2` [ready_patterns.py:198-205]().

Sources: `ready_patterns.py:155-207`

---

# Page: ctree Construction Helpers (ast_helper.py)

# ctree Construction Helpers (ast_helper.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ast_helper.py](ast_helper.py)

</details>



## Purpose and Scope

The `ast_helper.py` module provides a set of procedural factory functions designed to simplify the programmatic construction of Hex-Rays AST components (`cexpr_t`, `cinsn_t`, `cblock_t`) [ast_helper.py:1-131](). When HRAST matches patterns and executes replacement callbacks, it frequently needs to generate new expression trees or instruction blocks to replace matched nodes. Direct instantiation via raw IDA Pro Hex-Rays API calls requires boilerplate initialization of operation types (`op`), union fields (`n`, `v`, `obj_ea`), and type descriptors (`type`). `ast_helper.py` encapsulates these steps into clean, reusable constructors.

Sources: [ast_helper.py:1-131]()

---

## Expression Factory Functions

Expression factories construct `ida_hexrays.cexpr_t` instances configured for specific operation types (`cot_*`). These functions populate the requisite union members and assign default dummy pointer types if explicit types are omitted.

* `make_call_expr(fcnexpr, args)`: Allocates a `cot_call` expression node with the specified function expression and argument list container [ast_helper.py:6-11]().
* `make_helper_expr(name, typ=False)`: Allocates a `cot_helper` node, sets `EXFL_ALONE` in `exflags`, assigns the helper string name, and optionally configures its return/expression type [ast_helper.py:16-23]().
* `make_number_expr(val)`: Allocates a `cot_num` node, wraps the integer value inside a `cnumber_t` structure, and assigns a default 32-bit pointer type [ast_helper.py:25-31]().
* `make_obj_expr(ea, type=None, arg=False)`: Allocates a `cot_obj` expression (or `carg_t` if `arg=True`) pointing to global address `ea` [ast_helper.py:33-44]().
* `make_var_expr(number, type, m, arg=False)`: Allocates a `cot_var` expression (or `carg_t` if `arg=True`) referencing local variable index `number` within microcode architecture `m` [ast_helper.py:46-56]().
* `make_asgn_expr(left, right)`: Allocates a `cot_asg` binary assignment expression, propagating the left operand's type to the assignment expression [ast_helper.py:58-64]().
* `make_memref_expr(vexpr, offset)`: Allocates a `cot_memref` expression referencing a struct member at a given byte `offset` relative to base expression `vexpr` [ast_helper.py:118-124]().

### Diagram: Expression Factory Mapping

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Conceptual Expression Types"]
        Num["Integer Literal"]
        Var["Local Variable"]
        Obj["Global Object / Address"]
        Call["Function Call"]
        Asgn["Assignment Operation"]
    end

    subgraph CodeEntitySpace ["ast_helper.py Functions"]
        MNum["make_number_expr(val)"]
        MVar["make_var_expr(number, type, m)"]
        MObj["make_obj_expr(ea, type)"]
        MCall["make_call_expr(fcnexpr, args)"]
        MAsgn["make_asgn_expr(left, right)"]
    end

    Num --> MNum
    Var --> MVar
    Obj --> MObj
    Call --> MCall
    Asgn --> MAsgn

    MNum --> CExpr["ida_hexrays.cexpr_t"]
    MVar --> CExpr
    MObj --> CExpr
    MCall --> CExpr
    MAsgn --> CExpr
```
Sources: [ast_helper.py:6-64](), [ast_helper.py:118-124]()

---

## Instruction Factories and Containers

Instruction factories wrap expressions or statement lists into `ida_hexrays.cinsn_t` nodes or block containers (`cblock_t`). 

* `make_cexpr_insn(ea, obj)`: Wraps a `cexpr_t` object into a `cit_expr` instruction node at address `ea` [ast_helper.py:66-72]().
* `make_helper_insn(ea, name)`: Combines `make_helper_expr` and `make_cexpr_insn` to produce a standalone helper instruction [ast_helper.py:13-15]().
* `make_cblock_insn(ea, blk)`: Wraps a `cblock_t` container into a `cit_block` instruction node [ast_helper.py:87-93]().
* `make_cblk(insts)`: Initializes an empty `cblock_t` and pushes an iterable collection of `cinsn_t` instances into it [ast_helper.py:95-99]().
* `make_if(ea, cond, if_clause)`: Allocates a `cit_if` instruction using a `cif_t` structure containing the condition expression and the "then" clause [ast_helper.py:101-110]().

Sources: [ast_helper.py:13-15](), [ast_helper.py:66-72](), [ast_helper.py:87-110]()

---

## Ownership Rules (`thisown`)

A critical aspect of ctree memory management in Hex-Rays Python bindings is the `thisown` attribute on `cinsn_t` instances. 

When creating instruction nodes via `make_cexpr_insn`, `make_cblock_insn`, or `make_if`, `ast_helper.py` explicitly sets:
```python
insn.thisown = False
```
- `make_cexpr_insn`: [ast_helper.py:71]()
- `make_cblock_insn`: [ast_helper.py:92]()
- `make_if`: [ast_helper.py:109]()

### Technical Rationale
In SWIG-wrapped C++ APIs like IDA Hex-Rays, `thisown` determines whether Python's garbage collector is responsible for destroying the underlying C++ object. When HRAST inserts newly constructed instructions into existing ctree blocks or returns them via replacer callbacks, ownership of the `cinsn_t` memory is transferred to the Hex-Rays microcode/ctree engine. Setting `thisown = False` prevents Python from attempting to deallocate the C++ memory upon garbage collection of the wrapper object, avoiding double-frees, heap corruption, and IDA crashes (`interr 50680`).

Sources: [ast_helper.py:66-110]()

---

## Composite Helpers and Utilities

Higher-level composite helpers chain multiple factory calls together to generate common statements, such as variable assignments and memory reference assignments, as well as handle comments and extractions.

* `make_asgn_var_number(ea, var, number)`: Builds a literal assignment instruction (`var = number`) by composing `make_number_expr`, `make_var_expr`, `make_asgn_expr`, and `make_cexpr_insn` [ast_helper.py:112-117]().
* `make_asgn_refvar_number(ea, var, offset, number)`: Builds a struct field assignment instruction (`var->offset = number`) by composing `make_number_expr`, `make_var_expr`, `make_memref_expr`, `make_asgn_expr`, and `make_cexpr_insn` [ast_helper.py:126-131]().
* `make_comment(fcn, obj, comm)`: Attaches a user comment string `comm` to a specific tree location (`treeloc_t` with `ITP_SEMI`) associated with instruction or expression `obj` within function `fcn` [ast_helper.py:74-80]().
* `extract_number(expr)`: Unpacks the integer value from a number expression `expr.n._value` [ast_helper.py:81-82]().
* `get_var_offset(fcn, var_idx)`: Retrieves the stack frame offset or location EA for local variable `var_idx` from `fcn.lvars` [ast_helper.py:84-86]().

### Diagram: Composite Assignment Construction Flow

```mermaid
graph TD
    subgraph CodeEntitySpace ["Composite Function Calls"]
        MA["make_asgn_refvar_number(ea, var, offset, number)"]
    end

    subgraph FactoryLayer ["Atomic Factory Functions"]
        MN["make_number_expr(number)"]
        MV["make_var_expr(var.idx, var.typ, var.mba)"]
        MM["make_memref_expr(vexpr, offset)"]
        MAS["make_asgn_expr(rexpr, nexpr)"]
        MCI["make_cexpr_insn(ea, aexpr)"]
    end

    MA --> MN
    MA --> MV
    MV --> MM
    MN --> MAS
    MM --> MAS
    MAS --> MCI

    MCI --> CInsn["ida_hexrays.cinsn_t (thisown = False)"]
```
Sources: [ast_helper.py:74-86](), [ast_helper.py:112-131]()

---

# Page: Debugging and Dumping

# Debugging and Dumping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dumper.py](dumper.py)

</details>



## Purpose and Scope
This section covers debugging tools and diagnostic techniques when authoring or troubleshooting patterns within HRAST. It details the tree-dumping utility `dumper.py`, the use of `DEBUG` tracing during execution, and common Hex-Rays internal errors (such as `interr 50680`) encountered when mutating the ctree incorrectly, alongside remedies using the Hex-Rays SDK verifier `cverify.cpp` [README.md:16]().

Sources: [README.md:1-45](), [dumper.py:1-35]()

---

## Ctree Dumping Utility (`dumper.py`)

When developing new patterns, inspecting the internal representation of a function's `ctree` is critical to understanding why a pattern matches or fails. The `dumper.py` script provides a lightweight mechanism to traverse and print the nodes of a decompiled function [dumper.py:11-35]().

### Key Components

- **`BLOCK_TYPES`**: A list of string representations for block-level instruction types (`casm`, `cblock`, `cdo`, `cexpr`, `cfor`, `cgoto`, `cif`, `creturn`, `cswitch`, `cwhile`) checked during entry inspection [dumper.py:5-8]().
- **`dump_function(fcn)`**: Accepts a decompiled function object (`cfunc_t`), prints the root body entry, iterates through `fcn.body.cblock`, and recursively evaluates inner statements using `dump_entry` [dumper.py:11-19]().
- **`dump_entry(entry, lvl=1)`**: Formats the node's `opname` with indentation corresponding to its nesting level (`lvl`) and appends any matching block types found on the entry [dumper.py:21-30]().
- **`run()`**: Decompiles the function at the current cursor location (`here()`) and invokes `dump_function` [dumper.py:33-35]().

```mermaid
graph TD
    A["UserDecompileLocation"] -->|Calls| B["dumper.run"]
    B -->|Calls ida_hexrays.decompile| C["cfunc_t"]
    C -->|Reads fcn.body| D["dump_function"]
    D -->|Iterates cblock| E["dump_entry"]
    E -->|EvaluatesBLOCK_TYPES| F["FormattedStringOutput"]

    sub5["dumper.py"]
    style sub5 fill:none,stroke:none
```
*Sources: [dumper.py:5-35]()*

---

## DEBUG Tracing and Interactive Workflow

HRAST provides interactive IDAPython hooks to manage debugging and runtime states directly from the IDA Pro console:

- **`deBUG()`**: Toggles the global `DEBUG` tracing mode on or off [README.md:24](). When active, matchers and traversal routines emit verbose logging to the output window regarding attempted matches and replacement actions.
- **`reLOAD()`**: Reloads active patterns from `read_patterns.py` into the running engine [README.md:21]().
- **`unLOAD()`**: Disables active AST modifications without removing the Hex-Rays callback [README.md:23]().
- **`hr_remove()`**: Unregisters the Hex-Rays decompiler event callback entirely, allowing clean reloading of `HRAST.py` [README.md:25]().

---

## Handling Hex-Rays Internal Errors (`interr 50680`)

When mutating the `ctree` via custom replacer callbacks or `ast_helper.py` factory functions, improper tree construction or broken parent-child linkage frequently triggers Hex-Rays internal errors, most notably **`interr 50680`** [README.md:16]().

### Pitfalls in Ctree Mutation
1. **Orphaned Expressions / Statements**: Inserting a `cexpr_t` or `cinsn_t` into a new parent context without unlinking or properly updating its references causes invalid pointer dereferences inside the decompiler kernel.
2. **Type Mismatches**: Assigning expressions with incompatible types (`tinfo_t`) to operands or return slots.
3. **Invalid Child Ownership (`thisown`)**: Failing to respect Hex-Rays memory management rules for newly constructed helper items.

### Verification via `cverify.cpp`
To diagnose structural corruption within the mutated ctree, developers must inspect the Hex-Rays SDK verification routines located in the IDA Pro installation directory [README.md:16]().

```mermaid
graph TD
    A["UserPatternMutation"] -->|Calls ast_helper.py| B["MutatedCtreeNode"]
    B -->|Hex-Rays Decompiler Processing| C{"DecompilerKernelValidation"}
    C -->|Structural Invariant Violation| D["interr 50680"]
    C -->|Passes Validation| E["CleanPseudocodeView"]
    D -->|Consults SDK| F["IDADIR/hexrays_sdk/verifier/cverify.cpp"]

    sub6["Ctree Mutation and Verification Pipeline"]
    style sub6 fill:none,stroke:none
```
*Sources: [README.md:16](), [dumper.py:1-36]*

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HRAST.py](HRAST.py)
- [Matcher.py](Matcher.py)
- [Patterns/Patterns.py](Patterns/Patterns.py)
- [ast_helper.py](ast_helper.py)

</details>



## Purpose and Scope
This section provides precise definitions of core Hex-Rays API concepts, IDA Pro data structures, and HRAST internal terminology used throughout the codebase. It serves as a technical reference linking high-level architectural concepts to their concrete implementations in code files like `Matcher.py`, `ast_helper.py`, `HRAST.py`, and `Patterns/Patterns.py`.

---

### Hex-Rays and IDA Pro Concepts

*   **`ctree`**: The abstract syntax tree representation of a decompiled function provided by the IDA Pro Hex-Rays decompiler. It is composed of structured statements (`cinsn_t`) and expressions (`cexpr_t`).
*   **`cinsn_t`**: A Hex-Rays structure representing a statement in the ctree (e.g., assignments, loops, `if` conditions, block statements). Defined in IDA SDK and manipulated in `[ast_helper.py:67-72]()` and `[Matcher.py:144-165]`.
*   **`cexpr_t`**: A Hex-Rays structure representing an expression in the ctree (e.g., variable references, binary operations, calls, constants). Defined in IDA SDK and constructed in `[ast_helper.py:6-11]()`.
*   **`cblock_t`**: A basic block collection of statements (`cinsn_t`) managed within control-flow constructs or block instructions (`cit_block`). Managed in `[ast_helper.py:95-99]()` and `[Matcher.py:151-165]`.
*   **`cot_*` / `cit_*`**: Hex-Rays enumeration prefixes for ctree expression operations (`cot_expr`, `cot_call`, `cot_num`, etc.) and ctree instruction types (`cit_expr`, `cit_block`, `cit_if`, etc.), referenced across pattern definitions and AST helpers.
*   **`mba`**: Microcode Building Block (`mbl_array`), representing the function's microcode structure. Stored inside variable reference definitions (`[ast_helper.py:55]()`) and captured within `SavedVar` (`[Matcher.py:14-18]()`).
*   **`lvars`**: Local variables array belonging to a decompiled function object (`fcn.lvars`). Accessed to resolve variable names and stack offsets in `[Matcher.py:30]()` and `[ast_helper.py:84-85]()`.
*   **`obj_ea`**: The effective address attribute on `cexpr_t` nodes of type `cot_obj`, representing global data or function references (`[ast_helper.py:39]()`).
*   **`opname`**: Hex-Rays helper utility or string representation of a ctree node operation type.

```mermaid
graph TD
    sub5_1["FuncProcessor fcn"] --> sub5_2["cinsn_t cinsn"]
    sub5_2 --> sub5_3["cexpr_t cexpr"]
    sub5_3 --> sub5_4["cot_call / cot_var"]
    sub5_2 --> sub5_5["cblock_t cblock"]
    sub5_1 --> sub5_6["lvars array"]
    sub5_1 --> sub5_7["mba struct"]
    
    classDef default font-family:monospace;
```
*Sources: [Matcher.py:14-36](), [ast_helper.py:6-72]()*

---

### HRAST Engine and Matcher Terms

*   **`CMAT_FINAL`**: The final maturity level of the Hex-Rays optimization pipeline (`idaapi.CMAT_FINAL`). HRAST hooks into `hxe_maturity` specifically at this level to execute matching and rewriting (`[HRAST.py:84-87]()`).
*   **`hxe_maturity`**: A Hex-Rays event triggered when a function reaches a specific optimization maturity phase (`[HRAST.py:84]()`).
*   **`chain`**: A sequential list of instruction patterns that must match consecutively across multiple statements in a basic block (`[Patterns/Patterns.py:46-64]()`). Managed via `Matcher.chain` (`[Matcher.py:97]()`).
*   **`chain observer`**: A special mode of chain matching where intermediate modifications are observed or recorded before executing a final reduction (`[Matcher.py:133-134]()`).
*   **`replacer`**: A Python callback function associated with a pattern rule that executes a structural rewrite on the AST when a match succeeds (`[Matcher.py:144-165]()`).
*   **`SavedCTX`**: A context container class that records matched variables, global objects, memory references, and saved instructions during a pattern check (`[Matcher.py:27-86]`).

```mermaid
graph TD
    sub5_8["hxe_maturity event"] --> sub5_9["CMAT_FINAL check"]
    sub5_9 --> sub5_10["FuncProcessor.traverse_function"]
    sub5_10 --> sub5_11["Matcher.check"]
    sub5_11 --> sub5_12["SavedCTX"]
    sub5_12 --> sub5_13["Matcher.replace_if_need"]
    sub5_13 --> sub5_14["replacer callback"]

    classDef default font-family:monospace;
```
*Sources: [HRAST.py:84-96](), [Matcher.py:27-167]()*

---

### Pattern Language and AST Helpers

*   **`GreedyPattern`**: A pattern wrapper that matches several instructions consecutively until a specified stopper pattern is encountered (`[Patterns/Patterns.py:80-90]()`).
*   **`DeepExprPattern`**: A pattern combinator that checks an expression against a node and recursively searches inner expressions using traversal utilities (`[Patterns/Patterns.py:66-78]()`).
*   **`call_helper`**: A helper factory function creating a `cot_call` expression wrapper (`[ast_helper.py:6-11]`).
*   **`EXFL_ALONE`**: A Hex-Rays expression flag (`ida_hexrays.EXFL_ALONE`) indicating that an expression stands alone as an instruction or statement helper (`[ast_helper.py:19]()`).
*   **`PATTERNS tuple`**: A tuple structure defining registered rules, containing the serialized pattern string, the replacer callback, and a boolean flag indicating if the rule is a chain (`[HRAST.py:65-67]()`).
*   **`FuncProcessor`**: The core AST traversal driver class that iterates over function instructions and expressions to apply matchers (`[HRAST.py:89]()`).

```mermaid
graph TD
    sub5_15["PATTERNS tuple"] --> sub5_16["ChainPattern / DeepExprPattern"]
    sub5_15 --> sub5_17["replacer callback"]
    sub5_15 --> sub5_18["Chain Flag boolean"]
    sub5_16 --> sub5_19["GreedyPattern"]
    sub5_16 --> sub5_20["ast_helper functions"]

    classDef default font-family:monospace;
```
*Sources: [HRAST.py:60-68](), [Patterns/Patterns.py:46-90](), [ast_helper.py:6-23]()*