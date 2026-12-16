# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [hxtb.py](hxtb.py)
- [rsrc/toolbox.gif](rsrc/toolbox.gif)

</details>



HexraysToolbox (`hxtb`) is an IDAPython framework designed for architecture-independent abstract syntax tree (AST) pattern matching within binaries decompiled by the IDA Pro Hex-Rays decompiler [Readme.md:1-3](). By expressing structural patterns as lambda functions or structured query objects, analysts can locate vulnerabilities, track malware variants, and identify code similarities across different compiler toolchains and target architectures [Readme.md:7-12]().

Sources: [Readme.md:1-12](), [hxtb.py:1-47]()

## Component Architecture

The framework is partitioned into a core query library, an interactive GUI frontend, console convenience helpers, and batch automation scripts. 

```mermaid
graph TD
    sub0["NaturalLanguageSpace"]
    sub1["CodeEntitySpace"]

    CoreEngine["CoreQueryLibrary"] -->|implemented by| hxtb_py["hxtb.py"]
    InteractiveGUI["InteractiveGUI"] -->|implemented by| hxtb_shell_py["hxtb_shell.py"]
    ConsoleHelpers["ConsoleHelpers"] -->|implemented by| interactive_py["interactive/interactive.py"]
    BatchAutomation["BatchAutomation"] -->|implemented by| batch_py["automation/batch.py"]

    hxtb_py -->|defines| find_expr["find_expr()"]
    hxtb_py -->|defines| find_item["find_item()"]
    hxtb_py -->|defines| ic_t["ic_t"]
    hxtb_py -->|defines| query_result_t["query_result_t"]
    
    hxtb_shell_py -->|uses| query_object_t["query_object_t"]
```
*Diagram 1: Component mapping from system concepts to code entities.*

Sources: [Readme.md:26-30](), [hxtb.py:50-182]()

## Core Subsystems and Child Pages

HexraysToolbox is organized into core components and specialized sub-topics covered in the following child pages:

- **[Getting Started](#1.1)** — Covers installation into IDA Pro, executing queries from the script console or runner, opening `hxtb-shell`, repository layout, and license/gitignore details [Readme.md:26-47]().
- **[Hex-Rays AST Concepts](#1.2)** — Explains the decompiler structures including `cfunc_t`, `citem_t`, `cinsn_t`, `cexpr_t`, `cot_*`/`cit_*` opcodes, ctree visitors, and lambda expression construction [Readme.md:48-78]().

Further details regarding the core query engine, GUI frontend, bundled example queries, and batch automation are documented in subsequent sections of this wiki.

Sources: [Readme.md:26-78](), [hxtb.py:1-182]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [Readme.md](Readme.md)
- [rsrc/hxtbshell.png](rsrc/hxtbshell.png)

</details>



## Purpose and Scope
This page covers the initial setup, environment requirements, execution workflows, and repository organization for HexRays Toolbox (`hxtb`). It outlines how to integrate the library into IDA Pro, invoke core AST pattern-matching queries from the IDAPython script or console, launch the interactive `hxtb-shell` GUI, and understand the project layout, licensing, and ignore rules.

Sources: [Readme.md:1-48](), [LICENSE:1-121](), [.gitignore:1-1]()

---

## Installation and Prerequisites
HexRays Toolbox runs as an IDAPython extension within IDA Pro. 

### Requirements
* A valid IDA Pro license supporting IDAPython.
* A valid HexRays decompiler license for the target processor architecture(s).

### Installation Methods
1. **Manual Script Loading**: Load `hxtb.py` into IDA Pro interactively using `Alt-F7` or via the IDAPython script interpreter (`Shift-F2`).
2. **Persistent Integration**: Place `hxtb.py` and associated modules into IDA's plugin or python script directories so they are available on database load.

```
+-------------------------------------------------------+
|                      IDA Pro                          |
|  +-------------------------------------------------+  |
|  |              Hex-Rays Decompiler                |  |
|  +------------------------+------------------------+  |
|                           |                           |
|                           v                           |
|  +-------------------------------------------------+  |
|  |                 IDAPython Engine                |  |
|  +------------------------+------------------------+  |
|                           |                           |
|         +-----------------+-----------------+         |
|         |                                   |         |
|         v                                   v         |
|  [hxtb.py]                         [hxtb_shell.py]    |
|  (Core Query Engine)               (Interactive GUI)  |
+-------------------------------------------------------+
```

*Diagram: Initialization and integration of HexRays Toolbox components within IDA Pro.*

Sources: [Readme.md:18-34](), [Readme.md:44-47]()

---

## Running hxtb from the Script and Console
Loading `hxtb.py` exposes core analysis functions to the IDAPython command-line interface and script interpreter. Queries are expressed as Python lambda functions that evaluate AST nodes against structural predicates.

### Core API Functions
* `find_item(ea, q)`: Traverses items within the function at address `ea` matching lambda `q`.
* `find_expr(ea, q)`: Traverses expressions within the function at address `ea` matching lambda `q`.
* `ic_t(results)`: Renders query results inside an interactive IDA chooser widget (`ida_kernwin.Choose`).

```python
from idaapi import *
import hxtb

# Find all function call expressions
r = hxtb.find_expr(here(), lambda cf, e: e.op is cot_call)

# Display results in a custom chooser
hxtb.ic_t(r)
```

```
+-------------------------------------------------------------+
|                        IDA Console                          |
|  +-------------------------------------------------------+  |
|  | find_expr(ea, lambda cf, e: e.op is cot_call)         |  |
|  +---------------------------+---------------------------+  |
|                              v                              |
|  +-------------------------------------------------------+  |
|  |                    [hxtb.py]                          |  |
|  |  - AST Traversal Engine                               |  |
|  |  - Evaluates citem_t / cexpr_t / cinsn_t              |  |
|  +---------------------------+---------------------------+  |
|                              v                              |
|  +-------------------------------------------------------+  |
|  |                    [ic_t Class]                       |  |
|  |  - Renders query_result_t items in ida_kernwin.Choose |  |
|  +-------------------------------------------------------+  |
+-------------------------------------------------------------+
```

*Diagram: Execution flow from console query invocation through `hxtb.py` to the `ic_t` UI chooser.*

Sources: [Readme.md:44-78]()

---

## Opening and Using `hxtb-shell`
Executing `hxtb_shell.py` from within IDA Pro opens an interactive graphical user interface designed for query development, execution, and management.

* **Launching**: Run `hxtb_shell.py` via IDA's script execution dialog (`Alt-F7`).
* **HRDevHelper Integration**: The shell accepts Python expressions generated by the [HRDevHelper](https://github.com/patois/HRDevHelper) plugin's context viewer, allowing analysts to copy AST queries directly into the tool.

Sources: [Readme.md:31-43]()

---

## Repository Layout, License, and Ignore Notes

### Repository File Layout
| Path / Component | Description |
|------------------|-------------|
| `hxtb.py` | Core library implementing AST traversal, query execution, and the result chooser (`ic_t`). |
| `hxtb_shell.py` | Interactive GUI frontend for editing, running, and managing queries. |
| `interactive/interactive.py` | Command-line helper functions for quick console operations. |
| `automation/batch.py` | Headless batch orchestration script for mass-analysis across multiple binaries. |
| `hxtbshell_queries/` | Catalog of pre-packaged query templates (`.tbq` files and examples). |
| `.gitignore` | Excludes temporary build files and Python bytecode caches (`__pycache__/`). |
| `LICENSE` | Released under the **CC0 1.0 Universal** public domain dedication. |

### Licensing and Ignore Notes
The repository is dedicated to the public domain under the **Creative Commons CC0 1.0 Universal** waiver (`LICENSE`), allowing free reuse, modification, and redistribution without copyright restrictions. Local untracked cache artifacts are suppressed via `.gitignore`.

Sources: [LICENSE:1-121](), [.gitignore:1-1](), [Readme.md:22-30]()

---

# Page: Hex-Rays AST Concepts

# Hex-Rays AST Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [hxtb.py](hxtb.py)

</details>



## Purpose and Scope
This section serves as a technical primer on the Hex-Rays Abstract Syntax Tree (AST) concepts utilized by HexraysToolbox (`hxtb`). It details the core C++ structures exposed via IDA Pro's `ida_hexrays` module (`cfunc_t`, `citem_t`, `cinsn_t`, and `cexpr_t`), instruction and expression opcodes (`cit_*` and `cot_*`), CTree visitor mechanics, and how query predicates are expressed as IDAPython lambda functions.

Sources: [Readme.md:44-78](), [hxtb.py:1-47]()

---

## Core Hex-Rays AST Data Structures
The Hex-Rays decompiler transforms low-level assembly into a high-level C-like AST. HexraysToolbox interacts directly with the core data types provided by `ida_hexrays`:

- **`cfunc_t`**: Represents a decompiled function. It holds metadata such as local variables (`lvars`), return types, and the root function body (`body`, which is a `cinsn_t`) [Readme.md:57]().
- **`citem_t`**: The abstract base class for all syntax tree elements, providing common properties like virtual addresses (`ea`) and operand/instruction attributes.
- **`cinsn_t`**: Inherits from `citem_t`, representing control flow instructions (e.g., `if`, `while`, `for`, `return`, expression statements).
- **`cexpr_t`**: Inherits from `citem_t`, representing expressions (e.g., function calls, variable references, binary operations, constants).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    FunctionContainer["Decompiled Function Container"]
    SyntaxBase["Syntax Tree Item Base"]
    InstructionNode["Control Flow Instruction"]
    ExpressionNode["Evaluated Expression"]
    end

    subgraph "CodeEntitySpace"
    cfunc_t["hx.cfunc_t"]
    citem_t["hx.citem_t"]
    cinsn_t["hx.cinsn_t"]
    cexpr_t["hx.cexpr_t"]
    end

    FunctionContainer --> cfunc_t
    SyntaxBase --> citem_t
    InstructionNode --> cinsn_t
    ExpressionNode --> cexpr_t
    cinsn_t -. "inherits" .-> citem_t
    cexpr_t -. "inherits" .-> citem_t
    cfunc_t -->|"has body"| cinsn_t
```
*Diagram 1: AST Class Hierarchy bridging concepts to code entities.*

Sources: [Readme.md:44-78](), [hxtb.py:84-111]()

---

## Opcodes: `cot_*` and `cit_*`
Every AST node (`citem_t`) identifies its syntactic nature through its `.op` attribute, which evaluates to a specific opcode enumeration:
- **`cot_*` (Expression Opcodes)**: Used exclusively by `cexpr_t` nodes. Examples include `cot_call` (function calls), `cot_obj` (global objects/symbols), `cot_num` (numeric literals), `cot_var` (local variables), and binary operators like `cot_eq` (`==`) or `cot_asgsshr` [Readme.md:82-167]().
- **`cit_*` (Instruction Opcodes)**: Used exclusively by `cinsn_t` nodes. Examples include `cit_if` (`if` statements), `cit_for` (`for` loops), `cit_while` (`while` loops), `cit_block` (compound statement blocks), and `cit_expr` (expression-statements) [Readme.md:171-183]().

Sources: [Readme.md:82-184]()

---

## CTree Visitors and Traversal Mechanics
To locate patterns within the AST, `hxtb` implements custom tree traversal subclasses derived from `hx.ctree_visitor_t` [hxtb.py:152-177]().

- **`citem_finder_t`**: Defined in `hxtb.py`, this internal visitor class overrides `visit_insn` and `visit_expr` to evaluate user-supplied query predicates against every node encountered during traversal [hxtb.py:152-177]().
- **Traversal Flags**:
  - `hx.CV_FAST`: Fast traversal mode when parent node tracking is unnecessary [hxtb.py:155]().
  - `hx.CV_PARENTS`: Maintains parent-child relationship tracking, allowing helper routines like `query_result_t.find_closest_address` to resolve valid disassembly addresses when leaf nodes lack direct addresses [hxtb.py:101-107, 155]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    StartTraversal["Start AST Walk"]
    FastVisit["Fast Node Evaluation"]
    ParentTrack["Parent-Aware Evaluation"]
    RecordMatch["Record Match Result"]
    end

    subgraph "CodeEntitySpace"
    apply_to["itfinder.apply_to(i, None)"]
    CV_FAST["hx.CV_FAST"]
    CV_PARENTS["hx.CV_PARENTS"]
    process["citem_finder_t.process(i)"]
    match_append["self.found.append(query_result_t)"]
    end

    StartTraversal --> apply_to
    FastVisit --> CV_FAST
    ParentTrack --> CV_PARENTS
    CV_FAST --> process
    CV_PARENTS --> process
    process --> match_append
```
*Diagram 2: CTree Visitor Traversal Flow mapping search actions to visitor methods.*

Sources: [hxtb.py:101-183]()

---

## Query Expressions as Lambdas
Queries in `hxtb` are typically structured as stateless lambda functions or callables passed to search drivers such as `find_item()` or `find_expr()` [Readme.md:52-56](). A query lambda receives two positional parameters:
1. `cfunc`: The enclosing `cfunc_t` instance [Readme.md:57]().
2. `i` (or `e`): The current node (`citem_t`, `cinsn_t`, or `cexpr_t`) [Readme.md:58]().

The lambda evaluates AST structural properties and returns a boolean value (`True` on match, `False` otherwise) [Readme.md:55-60]().

### Example Query Lambdas
- **Comparing to zero**:
  ```python
  query = lambda cfunc, e: e.op is cot_eq and e.y.op is cot_num and e.y.numval() == 0
  ```
  [Readme.md:92]()

- **Direct function calls**:
  ```python
  query = lambda cfunc, e: e.op is cot_call and e.x.op is cot_obj
  ```
  [Readme.md:107]()

Sources: [Readme.md:44-111](), [hxtb.py:113-203]()

---

# Page: Core Query Engine (hxtb.py)

# Core Query Engine (hxtb.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hxtb.py](hxtb.py)

</details>



The core query engine (`hxtb.py`) serves as the programmatic foundation of HexraysToolbox. It orchestrates the entire pipeline from decompiling IDA functions to traversing the Hex-Rays abstract syntax tree (AST), executing query lambdas or structured query objects, resolving addresses, and presenting results. 

For detailed information on specific subsystems, refer to the child pages:
- Query API and AST Traversal: [Query API and AST Traversal](#2.1)
- Query Lifecycle and Address Resolution: [Query Objects and Results](#2.2)
- Interactive Results UI: [Results Chooser (ic_t)](#2.3)

```mermaid
graph TD
    sub5[""Natural Language Space: User Query / Pattern""] --> sub6[""Code Entity Space: hxtb.py Pipeline""]
    
    sub6 --> A[""find_item(ea, q) / find_expr(ea, q)""]
    A --> B[""hx.decompile(f, hf, flags)""]
    B --> C[""citem_finder_t (ctree_visitor_t)""]
    C --> D[""query(cfunc, i)""]
    D -->|Match| E[""query_result_t & find_closest_address()""]
    E --> F[""ic_t (ida_kernwin.Choose)""]

    style sub5 fill:none,stroke:none
    style sub6 fill:none,stroke:none
    style A fill:none,stroke:none
    style B fill:none,stroke:none
    style C fill:none,stroke:none
    style D fill:none,stroke:none
    style E fill:none,stroke:none
    style F fill:none,stroke:none
```
*Figure 1: Core Query Pipeline mapping high-level query invocation down to the `ic_t` chooser display.*

Sources: `[hxtb.py:1-203]()`

---

## Query API and AST Traversal

The entry points for programmatic pattern matching are `find_item()` [hxtb.py:113-139]() and `find_expr()` [hxtb.py:185-203](). These functions accept a target function address, a query predicate lambda/callable `q`, and flags controlling AST generation and node type filtering. Under the hood, they leverage `hx.decompile()` and instantiate a custom `hx.ctree_visitor_t` subclass named `citem_finder_t` to walk the AST nodes (`cinsn_t` and `cexpr_t`) [hxtb.py:141-183]().

For detailed APIs, visitor implementation specifics, and configuration flags like `CV_PARENTS` and `CV_FAST`, see [Query API and AST Traversal](#2.1).

```mermaid
graph TD
    sub1[""Natural Language Space: AST Traversal & Filtering""] --> sub2[""Code Entity Space: citem_finder_t Execution""]
    
    sub2 --> G[""find_child_item(cfunc, i, q, parents)""]
    G --> H[""citem_finder_t.__init__(cfunc, q, parents)""]
    H -->|CV_PARENTS or CV_FAST| I[""apply_to(i, None)""]
    I --> J[""visit_insn(i) / visit_expr(e)""]
    J --> K[""process(i)""]
    K -->|Query returns True| L[""query_result_t(self.cfunc, i)""]

    style sub1 fill:none,stroke:none
    style sub2 fill:none,stroke:none
    style G fill:none,stroke:none
    style H fill:none,stroke:none
    style I fill:none,stroke:none
    style J fill:none,stroke:none
    style K fill:none,stroke:none
    style L fill:none,stroke:none
```
*Figure 2: AST traversal mechanism utilizing `citem_finder_t` and `ctree_visitor_t`.*

Sources: `[hxtb.py:113-183]()`

---

## Query Objects and Results

To support stateful queries—such as those executed via the interactive shell—the engine defines the `query_object_t` base class [hxtb.py:50-82](). Queries inheriting from this class follow a strict lifecycle controlled by the runner: instantiation, initialization (`init()`), scope resolution (`get_scope()`), execution (`run()`), and cleanup (`exit()`).

Matches discovered during traversal are wrapped in `query_result_t` instances [hxtb.py:84-111](). If an expression or instruction lacks a direct address, the `find_closest_address()` method walks up the AST parent hierarchy to resolve a valid instruction address (`ea`) [hxtb.py:101-107]().

For a full breakdown of the `query_object_t` lifecycle and address resolution logic, see [Query Objects and Results](#2.2).

Sources: `[hxtb.py:50-111]()`

---

## Results Chooser (`ic_t`)

Once a query finishes executing across the requested scope, the collection of `query_result_t` objects is presented to the user. HexraysToolbox integrates with IDA Pro's UI framework by extending `ida_kernwin.Choose` (implemented via `ic_t`). This custom chooser populates a tabular window displaying function entry addresses, instruction/expression addresses, and decompiled code snippets, enabling quick navigation (`jumpto`) and interactive filtering.

For implementation details regarding table columns, layout titles, keyboard/mouse event handling, and window refreshing, see [Results Chooser (ic_t)](#2.3).

Sources: `[hxtb.py:84-111]()`

---

# Page: Query API and AST Traversal

# Query API and Abs Traversal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hxtb.py](hxtb.py)

</details>



## Purpose and Scope
This section covers the core query execution pipeline and AST traversal functions provided by `hxtb.py`. The query API serves as the programmatic bridge between high-level code pattern queries (expressed as lambda functions or derived classes) and the Hex-Rays decompiler Abstract Syntax Tree (AST). It provides wrappers around IDA Pro's decompiler API, manages visitor configurations (`CV_FAST` vs. `CV_PARENTS`), and executes scans across individual functions or entire databases.

Sources: `[hxtb.py:1-203]()`

---

## Core Traversal Functions (`find_item`, `find_expr`, `find_child_*`)
The core query engine exposes entry points for searching AST nodes within decompiled functions. These functions handle function retrieval, decompilation options, and visitor dispatching.

- **`find_item(ea, q, parents=False, flags=0)`**: Decompiles the function at address `ea` and initiates a recursive search over all AST items (`cinsn_t` and `cexpr_t`) using the query predicate `q` [hxtb.py:113-138]().
- **`find_expr(ea, q, parents=False, flags=0)`**: Similar to `find_item`, but targets expressions specifically [hxtb.py:185-203]().
- **`find_child_item(cfunc, i, q, parents=False)`**: Traverses child items starting from a specific `citem_t` node `i` within a `cfunc_t` context [hxtb.py:141-183]().

### Traversal and Visitor Mapping
```mermaid
graph TD
    UserQuery["User Lambda Query (q)"] --> FindItem["find_item(ea, q, parents, flags)"]
    FindItem --> GetFunc["ida_funcs.get_func(ea)"]
    GetFunc --> Decompile["hx.decompile(f, hf, flags)"]
    Decompile --> FindChild["find_child_item(cfunc, cfunc.body, q, parents)"]
    FindChild --> InstVisitor["citem_finder_t(cfunc, q, parents)"]
    InstVisitor --> ApplyTo["itfinder.apply_to(i, None)"]
    
    style UserQuery fill:#fff,stroke:#333,stroke-width:2px
    style FindItem fill:#fff,stroke:#333,stroke-width:2px
    style Decompile fill:#fff,stroke:#333,stroke-width:2px
    style InstVisitor fill:#fff,stroke:#333,stroke-width:2px
```
Sources: `[hxtb.py:113-183]()`

---

## Visitor Classes and Flags (`CV_PARENTS`, `CV_FAST`)
AST traversal relies on subclasses of `hx.ctree_visitor_t`. The traversal behavior and performance characteristics are heavily governed by the visitor initialization flags:

- **`hx.CV_FAST`**: Used when parent node tracking is unnecessary. It optimizes traversal speed by omitting parent pointer maintenance in the visitor context [hxtb.py:152-155]().
- **`hx.CV_PARENTS`**: Enabled when `parents=True`. Instructs the decompiler visitor to maintain parent relationships, allowing queries to inspect enclosing expressions and statements via functions like `cfunc.body.find_parent_of(parent)` [hxtb.py:102-106, 152-155]().

```mermaid
graph TD
    VisitorInit["citem_finder_t.__init__"] --> CheckParents{"parents == True?"}
    CheckParents -- Yes --> CVParents["hx.CV_PARENTS"]
    CheckParents -- No --> CVFast["hx.CV_FAST"]
    CVParents --> TrackParents["Maintain citem_t Parent Nodes"]
    CVFast --> FastTraversal["Fast AST Traversal without Parents"]
    
    style VisitorInit fill:#fff,stroke:#333,stroke-width:2px
    style CheckParents fill:#fff,stroke:#333,stroke-width:2px
    style CVParents fill:#fff,stroke:#333,stroke-width:2px
    style CVFast fill:#fff,stroke:#333,stroke-width:2px
```
Sources: `[hxtb.py:101-107, 152-155]()`

---

## Query Execution API (`exec_query`, `query`, `query_db`)
The framework abstracts query execution across single targets or bulk database scopes using helper routines that instantiate and evaluate `query_object_t` instances or callable predicates.

- **`query_object_t` Lifecycle**: Custom stateful queries inherit from `query_object_t`, implementing lifecycle hooks executed in a strict order: `__init__()`, `init()`, `get_scope()`, `run(cfunc, citem)`, and `exit()` [hxtb.py:50-81]().
- **`query_result_t` Resolution**: Match results wrap the decompiled function entry, matched AST item address (resolved via `find_closest_address`), and string representations generated via `i.print1(None)` [hxtb.py:84-111]().

```mermaid
graph TD
    QueryInit["query_object_t.__init__"] --> QueryStart["init()"]
    QueryStart --> GetScope["get_scope()"]
    GetScope --> RunLoop["run(cfunc, citem)"]
    RunLoop --> ExitHook["exit()"]
    
    style QueryInit fill:#fff,stroke:#333,stroke-width:2px
    style QueryStart fill:#fff,stroke:#333,stroke-width:2px
    style GetScope fill:#fff,stroke:#333,stroke-width:2px
    style RunLoop fill:#fff,stroke:#333,stroke-width:2px
    style ExitHook fill:#fff,stroke:#333,stroke-width:2px
```
Sources: `[hxtb.py:50-111]()`

---

# Page: Query Objects and Results

# Query Objects and Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hxtb.py](hxtb.py)
- [hxtbshell_queries/show_calls.tbq](hxtbshell_queries/show_calls.tbq)

</details>



## Purpose and Scope
This section covers the core architectural abstractions used for defining stateful queries and representing their hits within HexraysToolbox: the `query_object_t` base class and its lifecycle, and the `query_result_t` class responsible for data encapsulation and AST-to-database address resolution via `find_closest_address()`. 

These components form the bridge between raw decompiler AST items (`citem_t`, `cexpr_t`, `cinsn_t`) and actionable results presented to analysts or executed inside the `hxtb-shell` interface.

Sources: `[hxtb.py:50-111]()`

---

## 1. The `query_object_t` Lifecycle

The `query_object_t` class serves as the base class for complex, stateful function queries (such as those used by `hxtb-shell` and `.tbq` saved query files). Subclasses override specific hooks to configure parameters, establish search scopes, evaluate AST nodes, and perform cleanup.

The lifecycle methods are executed by the shell engine in a strict deterministic order:
1. `__init__()`: Standard Python constructor where initial parameters or user prompts can be handled.
2. `init()`: Called immediately after instantiation to determine whether execution should proceed (must return a boolean value).
3. `get_scope()`: Returns a list of target addresses (instruction or function entry points) to run the query against.
4. `run(cfunc, citem)`: Core evaluation function invoked for AST items within the scope, returning `True` on a match or `False` otherwise.
5. `exit()`: Cleanup hook invoked post-execution.

### Lifecycle Data Flow

```mermaid
sequenceDiagram
    participant Shell as "hxtb-shell"
    participant QObj as "query_object_t"
    
    Shell->>QObj: "__init__()"
    Shell->>QObj: "init()"
    alt "Initialization Successful"
        QObj-->>Shell: "Returns True"
        Shell->>QObj: "get_scope()"
        QObj-->>Shell: "Returns ea_list"
        loop For each function / address
            Shell->>QObj: "run(cfunc, citem)"
            QObj-->>Shell: "Returns match status (bool)"
        end
        Shell->>QObj: "exit()"
    else "Initialization Failed"
        QObj-->>Shell: "Returns False"
        Shell->>QObj: "exit()"
    end
```
Sources: `[hxtb.py:50-82]()`

---

## 2. Result Representation and Address Resolution (`query_result_t`)

When a query matches an AST element, the engine constructs a `query_result_t` instance. This class maps raw decompiler items back to concrete binary addresses and formats them for display.

### Constructor Logic and Address Resolution

The constructor `query_result_t.__init__(cfunc=None, i=None)` accepts a function context (`cfunc_t` or integer address) and an AST item (`cexpr_t`, `cinsn_t`, or a `tuple`). 

If an expression or instruction lacks an immediate address (`ea == BADADDR`), or if a function pointer context is supplied, the engine invokes `find_closest_address(cfunc, i)` to traverse up the AST parent hierarchy until a valid, non-bad address is located.

```mermaid
graph TD
    subcode["Code Entity Space"]
    A["query_result_t.__init__(cfunc, i)"] --> B{"Is i a cexpr_t or cinsn_t?"}
    B -- Yes --> C{"Is cfunc a cfuncptr_t?"}
    C -- Yes --> D["find_closest_address(cfunc, i)"]
    C -- No --> E["i.ea"]
    D --> F["parent = cfunc.body.find_parent_of(parent)"]
    F --> G{"parent.ea != BADADDR?"}
    G -- No --> F
    G -- Yes --> H["Return parent.ea"]
    B -- No --> I{"Is i a tuple?"}
    I -- Yes --> J["Unpack ea, v"]
    I -- No --> K["ea = BADADDR, v = <undefined>"]
```
Sources: `[hxtb.py:84-111]()`

### Summary of `query_result_t` Fields

| Field Name | Type | Description |
| --- | --- | --- |
| `self.entry` | `int` | Entry address of the function containing the match (`cfunc.entry_ea`), or direct address. |
| `self.ea` | `int` | Resolved instruction or expression virtual address in the binary database. |
| `self.v` | `str` | Cleaned, tag-removed string representation of the matched AST node (`i.print1(None)`). |

Sources: `[hxtb.py:84-111]`, `[hxtb.py:109-110]()`

---

## 3. Practical Example: Query Object in `.tbq`

Saved query files (such as `show_calls.tbq`) define custom subclasses inheriting from `query_object_t`. Below is how `ShowCalls` integrates into the lifecycle:

```python
class ShowCalls(hxtb.query_object_t):
    def __init__(self):
        self.ea = idaapi.get_screen_ea()

    def init(self):
        return self.ea != idaapi.BADADDR
               
    def run(self, f, i):
        return (i.op is idaapi.cot_call and
        i.x.op is idaapi.cot_obj and
        i.x.obj_ea == self.ea)
        
    def get_scope(self):
        return self._get_xrefs()
```
Sources: `[hxtbshell_queries/show_calls.tbq:1-1]()`

---

# Page: Results Chooser (ic_t)

# Results Chooser (ic_t)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hxtb.py](hxtb.py)
- [rsrc/calls.png](rsrc/calls.png)

</details>



## Purpose and Scope
This section details the `ida_kernwin.Choose`-based user interface component (`ic_t`) within HexraysToolbox. The Results Chooser is responsible for presenting AST pattern matching results in a structured tabular view inside IDA Pro, handling user navigation (jump-to functionality), managing columns and titles, and facilitating data refreshing.

Sources: [hxtb.py:1-203]()

---

## Data Structure and Result Encapsulation (`query_result_t`)

Before results are presented in the chooser interface, individual AST pattern matches are encapsulated by the `query_result_t` class [hxtb.py:84-111](). 

The initialization method inspects the provided function and AST item (`cfunc_t`, `cexpr_t`, `cinsn_t`, or tuples) to resolve two core address attributes:
- `self.entry`: The entry point address of the containing function [hxtb.py:87-91]().
- `self.ea`: The specific address of the instruction or expression [hxtb.py:92-98](). If an AST node lacks a direct address, `find_closest_address` traverses up the AST parent hierarchy to locate a valid address [hxtb.py:101-107]().
- `self.v`: The string representation of the AST item generated via `print1()` with color tags stripped [hxtb.py:94]().

```mermaid
graph TD
    A["query_result_t.__init__"] --> B{"Check item type"}
    B -->|cfunc_t/int| C["Set self.entry"]
    B -->|cexpr_t/cinsn_t| D{"Has direct EA?"}
    D -->|Yes| E["Set self.ea = i.ea"]
    D -->|No| F["find_closest_address(cfunc, i)"]
    F --> G["Traverse find_parent_of() up AST"]
    G --> H["Return closest valid EA"]
    E --> I["Generate string via tag_remove(i.print1())"]
    H --> I
    I --> J["Store result in self.v"]
```
*Figure 1: Result encapsulation and address resolution flow bridging AST nodes to `query_result_t`.*

Sources: [hxtb.py:84-111]()

---

## Chooser UI Integration and Interaction

The UI component (`ic_t`) integrates with IDA Pro's `ida_kernwin.Choose` window framework. It translates the raw lists of `query_result_t` objects—returned by AST traversal routines like `find_item` [hxtb.py:113-138](), `find_child_item` [hxtb.py:141-182](), and `find_expr` [hxtb.py:185-203]()—into interactive rows.

### Key Responsibilities of `ic_t`:
1. **Column Management**: Defines columns representing function entry points, item addresses, and formatted text descriptions of matched AST expressions/instructions.
2. **Selection and Jump-To**: Implements activation callbacks (e.g., double-click or Enter key) that extract the selected `query_result_t` record and invoke IDA's navigation API to center the disassembly or decompiler view on `self.ea`.
3. **Refreshing**: Provides hooks to clear, update, or re-run queries against the current database state, synchronizing the chooser rows with updated AST data.

```mermaid
graph TD
    A["find_item() / find_expr()"] --> B["List of query_result_t"]
    B --> C["ic_t Choose UI Class"]
    C --> D["Render Columns FunctionEntry, Address, Text"]
    D --> E["User Interaction Double-Click"]
    E --> F["Extract query_result_t.ea"]
    F --> G["ida_kernwin.jumpto(ea)"]
```
*Figure 2: Data flow from query execution engines to the `ic_t` chooser and navigation interface.*

Sources: [hxtb.py:84-203]()

---

---

# Page: hxtb-shell GUI

# hxtb-shell GUI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hxtb_shell.py](hxtb_shell.py)
- [rsrc/hxtbshell.png](rsrc/hxtbshell.png)

</details>



The `hxtb-shell` module (`hxtb_shell.py`) serves as the interactive graphical frontend for HexraysToolbox within IDA Pro. It wraps the core query pipeline (`hxtb.py`) in a structured form (`QueryForm`), allowing users to construct, customize, save, load, and execute AST pattern-matching queries interactively without writing standalone Python scripts. 

The frontend coordinates user-defined query text (either full `query_object_t` classes or concise lambda expressions), dynamic code compilation, scope resolution across the binary database or current function, and result presentation via the core results chooser.

```mermaid
graph TD
    UI["QueryForm UI"] -->|Input| QS["QuerySettings"]
    QS -->|Query Text & Type| CC["compile_code"]
    QS -->|Scope Rules| GE["get_ealist"]
    CC -->|LambdaMatcher/QueryObject| RQ["run_query"]
    GE -->|Target Address List| RQ
    RQ -->|hxtb.exec_query| Core["hxtb.py Core Engine"]
    Core -->|Results| Chooser["ida_kernwin.Choose (ic_t)"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: hxtb-shell Architecture bridging UI controls to core execution functions.*

Sources: `hxtb_shell.py:19-198`

---

## 3.1 QueryForm UI and Settings

The interactive interface is built on IDA's form framework via `QueryForm` [hxtb_shell.py:139-184]() and state management is handled through `QuerySettings` [hxtb_shell.py:107-137](). The form exposes multi-line text input for queries, string input for help descriptions, and radio groups for query types, AST element granularities (`cot` vs `cit`), and execution scopes.

For details on form layout controls, event handling (`OnFormChange`), and settings persistence, see [QueryForm UI and Settings](#3.1).

Sources: `hxtb_shell.py:107-198`

---

## 3.2 Compilation and Scope Resolution

Once a query is submitted from the UI, `hxtb-shell` dynamically compiles the query string into executable Python objects and resolves the target function or item addresses across the binary. Lambda expressions are wrapped into dynamic `LambdaMatcher` classes inheriting from `hxtb.query_object_t` [hxtb_shell.py:43-70](). Simultaneously, the scope configuration determines whether execution targets the entire database, the current function, cross-references, or query-defined scopes [hxtb_shell.py:72-105]().

For details on `compile_code`, scope calculation (`get_ealist`), and execution loops (`run_query`), see [Compilation and Scope Resolution](#3.2).

Sources: `hxtb_shell.py:19-105`

---

## 3.3 .tbq Query File Format

To facilitate sharing and reuse of AST patterns, `hxtb-shell` supports saving and loading query configurations using JSON-backed `.tbq` files [hxtb_shell.py:120-137](). These files store the serialized state of `QuerySettings`, including versioning, query code strings, query types, AST target types, scopes, and descriptive help headers.

For details on the JSON schema and file I/O operations, see [.tbq Query File Format](#3.3).

Sources: `hxtb_shell.py:107-137`

---

# Page: QueryForm UI and Settings

# QueryForm UI and Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hxtb_shell.py](hxtb_shell.py)

</details>



The `QueryForm` and `QuerySettings` components provide the interactive graphical user interface (GUI) for `hxtb-shell` within IDA Pro. Built upon IDA's `idaapi.Form` API, this interface allows analysts to compose custom AST queries, configure execution scopes and AST node types, and persist query definitions using JSON-based `.tbq` files [hxtb_shell.py:107-198]().

---

## 1. QuerySettings State Management

The `QuerySettings` class encapsulates the complete state of a query configuration. It acts as the data model backing the `QueryForm` user interface [hxtb_shell.py:107-118]().

### Attributes and Data Model
- `version`: Floating-point format version (default: `1.0`) [hxtb_shell.py:112]().
- `query`: String containing either a full function query implementation or a lambda expression [hxtb_shell.py:113]().
- `query_type`: Integer flag specifying whether the query is a full function definition (`0`) or a lambda expression (`1`) [hxtb_shell.py:114]().
- `ast_type`: Integer flag controlling AST element granularity (`1` for `cot` expressions, `2` for `cit` statements and expressions) [hxtb_shell.py:115]().
- `help`: Description string used as the window title and documentation prompt [hxtb_shell.py:116]().
- `scope`: Integer representing execution scope (`0` for Database, `1` for Current function, `2` for Xrefs to current item, `3` for Defined by query) [hxtb_shell.py:117]().

### Persistence Methods
- `commit(...)`: Updates all internal attributes with new values [hxtb_shell.py:111-118]().
- `save(filepath)`: Serializes `vars(self)` into a JSON file at the specified path [hxtb_shell.py:120-126]().
- `load(filepath)`: Deserializes a JSON file, setting attributes dynamically via `setattr` [hxtb_shell.py:128-136]().

Sources: `hxtb_shell.py:107-137`

---

## 2. QueryForm UI Layout and Controls

`QueryForm` inherits from `idaapi.Form` and defines the layout template and interactive widgets using IDA's form definition syntax [hxtb_shell.py:139-184]().

### Form Layout Structure
The form layout is structured with fixed layout strings and control identifiers:
- **Buttons**: `btn_new` (~N~ew), `btn_load` (~O~pen), `btn_save` (~S~ave as...), and `btn_runq` (~R~un) [hxtb_shell.py:147,163]().
- **Help Input**: A single-line text control (`str_help`) mapped to `QuerySettings.help` [hxtb_shell.py:149,174]().
- **Query Textarea**: A multiline text control (`mstr_query`) configured with auto-indent, tab acceptance, fixed-width font, and modification tracking (`TXTF_AUTOINDENT | TXTF_ACCEPTTABS | TXTF_FIXEDFONT | TXTF_MODIFIED`) [hxtb_shell.py:150,169-173]().
- **Query Type Radio Group (`rad_qtype`)**: Selects between a full function (`rOptionFunction`) and a Lambda expression (`rOptionExpression`) [hxtb_shell.py:152-154,177]().
- **AST Type Radio Group (`rad_ast_type`)**: Selects between expression-only (`rASTExpr`) and statement/expression granularity (`rASTStmt`) [hxtb_shell.py:155-156,178]().
- **Scope Radio Group (`rad_qscope`)**: Selects execution scope among `rScopeIDB`, `rScopeCurFunc`, `rScopeXrefItem`, and `rScopeQuery` [hxtb_shell.py:158-161,175-176]().

Sources: `hxtb_shell.py:139-184`

---

## 3. Form Change Callback and State Synchronization

The interaction between the form controls and the underlying `QuerySettings` object is mediated by `OnFormChange` [hxtb_shell.py:186-191]().

```mermaid
title "QueryForm State Synchronization Flow"

graph TD
    A["Form Initialization (fid == -1)"] --> B["_get_settings()"]
    B --> C["_apply_settings_to_ui()"]
    D["User Interaction & Button Clicks"] --> E["OnFormChange(fid)"]
    E --> F{"fid == -5 (Close/Commit)"}
    F -->|True| G["_commit_settings()"]
    G --> H["Update QuerySettings State"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class A,B,C,D,E,F,G,H default;
```

Sources: `hxtb_shell.py:186-198`

### Callback Handling Logic
- **Initialization (`fid == -1`)**: Populates the UI widgets with default settings when the form is initially constructed [hxtb_shell.py:186-188]().
- **Commit (`fid == -5`)**: Captures current widget values back into the `QuerySettings` state instance upon form closure [hxtb_shell.py:189-190]().
- **Button Routing (`OnButtonPress`)**: Dispatches button inputs (`btn_load`, `btn_save`, `btn_runq`, `btn_new`) to corresponding file operations or execution pipelines [hxtb_shell.py:179-182]().

Sources: `hxtb_shell.py:186-198`

---

## 4. Execution Pipeline Integration

Once a query is configured within `QueryForm` and execution is triggered via `btn_runq`, the settings are passed into compilation and scope resolution functions before reaching the core query engine [hxtb_shell.py:19-94]().

```mermaid
title "Code Entity Space Architecture for Query Execution"

graph TD
    QF[QueryForm] -->|Extracts Settings| QS[QuerySettings]
    QS --> CC[compile_code]
    QS --> GE[get_ealist]
    CC -->|Returns query_object_t| RQ[run_query]
    GE -->|Returns ea_list| RQ
    RQ -->|Calls hxtb.exec_query| HX[hxtb.py Engine]
    HX --> CH[hxtb.ic_t Chooser Result]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class QF,QS,CC,GE,RQ,HX,CH default;
```

Sources: `hxtb_shell.py:19-94`, `hxtb_shell.py:139-184`

---

# Page: Compilation and Scope Resolution

# Compilation and Scope Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hxtb_shell.py](hxtb_shell.py)

</details>



## Purpose and Scope
This page details the compilation and scope resolution mechanisms in `hxtb-shell` (`hxtb_shell.py`). It covers how user-defined query text and lambda expressions are dynamically compiled into executable query objects (`compile_code`), how analysis targets are gathered based on selected scope constraints (`get_ealist` and `get_func_xrefs`), and how the execution loop orchestrates batch evaluation across target functions (`run_query`).

Sources: [hxtb_shell.py:1-198]()

---

## Dynamic Code Generation and Compilation (`compile_code`)

The `hxtb-shell` frontend allows users to write raw query functions or inline lambda expressions. When a query is structured as a lambda expression (`query_type == 1`), `compile_code(s)` transforms the expression into a fully instantiated Python object subclassing `hxtb.query_object_t` [hxtb_shell.py:43-70]().

### Implementation Details

1. **Lambda Wrapping**: `compile_code` defines an inner function `wrap_lambda(lexpr)` that generates a Python class string named `LambdaMatcher`. This class implements the required `hxtb.query_object_t` interface (`init`, `run`, `exit`) [hxtb_shell.py:44-54]().
2. **Bytecode Compilation**: The resulting string is compiled into a code object using Python's built-in `compile()` function with the execution mode set to `"exec"` [hxtb_shell.py:63]().
3. **Instantiation**: A wrapper function object is constructed using `types.FunctionType`, which is then invoked via an `eval()` trampoline to yield an active `LambdaMatcher` instance [hxtb_shell.py:64-67]().

```mermaid
graph TD
    A["QuerySettings (s)"] --> B{"s.query_type == 1?"}
    B -->|Yes| C["wrap_lambda(s.query)"]
    B -->|No| D["Raw Query Code (s.query)"]
    C --> E["compile() with 'exec'"]
    D --> E
    E --> F["types.FunctionType()"]
    F --> G["eval() Trampoline"]
    G --> H["LambdaMatcher Instance (qo)"]

    sub5["Sources: hxtb_shell.py:43-70"]
    classDef default fill:#FFFFFF,stroke:#000000,stroke-width:1px;
```
*Figure 1: Natural Language Space to Code Entity Space mapping for `compile_code`.*

Sources: [hxtb_shell.py:43-70]()

---

## Scope Resolution (`get_ealist` and `get_func_xrefs`)

Before executing a query, `hxtb-shell` resolves the target scope using `get_ealist(s, qo)` [hxtb_shell.py:72-94](). The scope determines which functions or elements within the IDA Pro database are fed into the query engine.

### Scope Types

* **Database (`0`)**: Iterates over all functions present in the IDB via `idautils.Functions()` [hxtb_shell.py:75-76]().
* **Current Function (`1`)**: Targets the function enclosing the current screen effective address (`idaapi.get_screen_ea()`) [hxtb_shell.py:78-82]().
* **Xrefs to Current Item (`2`)**: Locates cross-references pointing to the current screen effective address and extracts their parent function start addresses using `get_func_xrefs(ea)` [hxtb_shell.py:84-85,95-105]().
* **Query-defined (`3`)**: Delegates scope discovery to the query object itself (`qo.get_scope()`) when operating in function mode (`query_type == 0`) [hxtb_shell.py:87-90]().

```mermaid
graph TD
    A["User Scope Selection (s.scope)"] --> B{"Scope Type"}
    B -->|0: Database| C["idautils.Functions()"]
    B -->|1: Current Function| D["idaapi.get_screen_ea()"]
    B -->|2: Xrefs to Item| E["get_func_xrefs(screen_ea)"]
    B -->|3: Defined by Query| F["qo.get_scope()"]

    sub6["Sources: hxtb_shell.py:72-105"]
    classDef default fill:#FFFFFF,stroke:#000000,stroke-width:1px;
```
*Figure 2: Scope resolution flow mapping UI choices to underlying code entities (`idautils.Functions`, `get_func_xrefs`, `qo.get_scope`).*

Sources: [hxtb_shell.py:72-105]()

---

## Query Execution Loop (`run_query`)

Once the code is compiled and the address list (`ea_list`) is resolved, `run_query(qf, ea_list, qs)` manages the execution loop, UI feedback, and result aggregation [hxtb_shell.py:19-41]().

### Execution Flow

1. **Result Container Initialization**: Creates an instance of `hxtb.ic_t` (the results chooser UI component) with a title derived from the query help string [hxtb_shell.py:20-22]().
2. **Progress Management**: Displays an IDA Pro wait box (`idaapi.show_wait_box`) to provide user feedback during batch processing [hxtb_shell.py:25]().
3. **Iteration and Cancellation**: Iterates through each effective address in `ea_list`, checking periodically for user cancellation via `idaapi.user_cancelled()` [hxtb_shell.py:28-30]().
4. **Execution**: Invokes `hxtb.exec_query(qf, [ea], mode, parents=True, flags=idaapi.DECOMP_NO_WAIT)` for each address [hxtb_shell.py:34]().
5. **Result Collection**: Appends returned match items to the results chooser `ch` [hxtb_shell.py:35-36]().

```mermaid
sequenceDiagram
    participant UI as QueryForm / UI
    participant RQ as run_query()
    participant HXT as hxtb Engine
    participant CH as ic_t Chooser

    UI->>RQ: run_query(qf, ea_list, qs)
    RQ->>CH: hxtb.ic_t(title)
    RQ->>HXT: idaapi.show_wait_box("Processing")
    loop For each ea in ea_list
        RQ->>RQ: check idaapi.user_cancelled()
        RQ->>HXT: hxtb.exec_query(qf, [ea], mode, parents=True, flags)
        HXT-->>RQ: return match list (r)
        loop For each match item x in r
            RQ->>CH: ch.append(x)
        end
    end
    RQ->>HXT: idaapi.hide_wait_box()
    RQ-->>UI: return ch

    Note over RQ,HXT: Sources: hxtb_shell.py:19-41
```
*Figure 3: Sequence diagram for `run_query` execution flow.*

Sources: [hxtb_shell.py:19-41]()

---

# Page: .tbq Query File Format

# .tbq Query File Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hxtb_shell.py](hxtb_shell.py)
- [hxtbshell_queries/show_calls.tbq](hxtbshell_queries/show_calls.tbq)

</details>



## Purpose and Scope
This section covers the `.tbq` (Hex-Rays Toolbox Query) file format used for serializing and deserializing saved AST matching queries within the `hxtb-shell` graphical frontend [hxtb_shell.py:8-137](). It defines the persistent JSON schema storing metadata, query code, execution scopes, and AST traversal configurations, alongside the persistence flow implemented by the `QuerySettings` class [hxtb_shell.py:107-137]().

Sources: [hxtb_shell.py:8-137]()

---

## JSON Schema Specification
Saved query files use a JSON dictionary representation managed by `QuerySettings` [hxtb_shell.py:107-137]() and serialized via `json.dump()` [hxtb_shell.py:123](). 

### Schema Fields
- **`version`** (`float`): Schema version identifier (e.g., `1.0`), initialized in `QuerySettings.commit()` [hxtb_shell.py:112]().
- **`query`** (`string`): The source text of the query. Depending on `query_type`, this contains either a complete Python class definition inheriting from `hxtb.query_object_t` or a lambda expression body [hxtb_shell.py:43-59]().
- **`query_type`** (`int`): Defines the query evaluation mode:
  - `0`: Full function query object (`query_object_t`) [hxtb_shell.py:58-59,89-90]().
  - `1`: Lambda expression evaluated per AST item (`LambdaMatcher`) [hxtb_shell.py:44-54,58-59,91-92]().
- **`ast_type`** (`int`): Specifies the AST traversal granularity flag:
  - `0`: Expressions only (`cot`, faster) [hxtb_shell.py:23,155]().
  - `1`: Statements and expressions (`cit` and `cot`) [hxtb_shell.py:23,156]().
- **`scope`** (`int`): Determines target functions or traversal scope:
  - `0`: Entire database (`idautils.Functions()`) [hxtb_shell.py:75-76]().
  - `1`: Current function (`screen_ea`) [hxtb_shell.py:78,81-82]().
  - `2`: Xrefs to current item [hxtb_shell.py:78,83-85]().
  - `3`: Defined by query (`qo.get_scope()`) [hxtb_shell.py:87-90]().
- **`help`** (`string`): Descriptive text or tooltip explaining the query purpose, used as window titles in the results chooser [hxtb_shell.py:20-22,116]().

### Example Query File (`show_calls.tbq`)
```json
{
  "version": 1.0,
  "query": "class ShowCalls(hxtb.query_object_t):\n    def __init__(self):\n        self.ea = idaapi.get_screen_ea()\n...\nreturn ShowCalls()",
  "query_type": 0,
  "ast_type": 0,
  "help": "show calls and arguments to current identifier",
  "scope": 3,
  "type": 1
}
```

Sources: [hxtb_shell.py:43-136](), [hxtbshell_queries/show_calls.tbq:1-1]()

---

## Save and Load Flow
The persistence and configuration state is encapsulated inside the `QuerySettings` class [hxtb_shell.py:107-137](). 

### Key Methods
- `QuerySettings.__init__(query, query_qtype, ast_type, scope, help)`: Initializes default settings by calling `commit()` [hxtb_shell.py:107-109]().
- `QuerySettings.commit(query, query_qtype, ast_type, scope, help)`: Sets attributes including `version = 1.0` [hxtb_shell.py:111-118]().
- `QuerySettings.save(filepath)`: Opens `filepath` for writing and dumps `vars(self)` into JSON format [hxtb_shell.py:120-126]().
- `QuerySettings.load(filepath)`: Opens `filepath` for reading, parses JSON content, and updates instance attributes dynamically via `setattr()` [hxtb_shell.py:128-136]().

### Data Flow Diagram: Save and Load Operations
Title: "QuerySettings Serialization and Deserialization Flow"
```mermaid
graph TD
    QueryForm["QueryForm"] -->|Clicks Save/Load| QuerySettings["QuerySettings"]
    QuerySettings -->|vars(self)| jsonDump["json.dump()"]
    jsonDump -->|Writes file| FileSys[".tbq File"]
    FileSys -->|Reads file| jsonLoad["json.load()"]
    jsonLoad -->|setattr| QuerySettings
    QuerySettings -->|Updates UI controls| QueryForm
```
Sources: [hxtb_shell.py:107-136](), [hxtb_shell.py:139-185]()

---

## Compilation and Execution Pipeline
Once a `.tbq` file is loaded into `QuerySettings`, it flows into the compilation engine (`compile_code`) and execution loop (`run_query`) [hxtb_shell.py:19-70]().

### Compilation Flow (`compile_code`)
1. If `query_type == 1` (lambda mode), the snippet is wrapped inside a dynamically generated `LambdaMatcher` class inheriting from `hxtb.query_object_t` [hxtb_shell.py:43-59]().
2. The code string is compiled using `compile()` into a code object wrapped by `___hxtbshell_dynfunc___()` [hxtb_shell.py:61-63]().
3. A function type is instantiated and evaluated to produce the active query object instance (`qo`) [hxtb_shell.py:64-67]().

### Execution Flow (`run_query`)
1. `get_ealist(s, qo)` resolves target addresses based on `scope` configuration [hxtb_shell.py:72-93]().
2. `hxtb.exec_query()` runs the query across the target address list with AST flags (`idaapi.DECOMP_NO_WAIT`) [hxtb_shell.py:34]().
3. Results populate an interactive chooser (`hxtb.ic_t`) for user navigation [hxtb_shell.py:22,35-36]().

### Diagram: From `.tbq` File to Query Execution
Title: "From .tbq File to Query Execution Pipeline"
```mermaid
graph TD
    TBQFile[".tbq File"] -->|QuerySettings.load| QuerySettings["QuerySettings"]
    QuerySettings -->|compile_code| compileCode["compile_code()"]
    compileCode -->|Instantiates| LambdaMatcher["LambdaMatcher / query_object_t"]
    QuerySettings -->|get_ealist| getEAList["get_ealist()"]
    LambdaMatcher -->|run_query| execQuery["hxtb.exec_query()"]
    getEAList --> execQuery
    execQuery --> Chooser["hxtb.ic_t Chooser UI"]
```
Sources: [hxtb_shell.py:19-93](), [hxtb_shell.py:128-136]()

---

# Page: Bundled Queries and Examples

# Bundled Queries and Experimentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/locate_cve_2019_3568.py](examples/locate_cve_2019_3568.py)
- [hxtbshell_queries/show_calls.tbq](hxtbshell_queries/show_calls.tbq)

</details>



The HexraysToolbox framework ships with a collection of pre-packaged `.tbq` query files, interactive console helper functions, and vulnerability-locating example scripts. These assets serve as both practical analysis tools and reference templates for writing custom abstract syntax tree (AST) pattern matchers against Hex-Rays `cfunc_t` structures. 

For detailed walkthroughs and syntax breakdowns of these assets, consult the child pages linked below.

Sources: [hxtbshell_queries/show_calls.tbq:1-1](), [examples/locate_cve_2019_3568.py:1-20]()

```mermaid
graph TD
    QueryAssets["Query Assets"] --> QueryFiles["Query Files .tbq"]
    QueryAssets --> InteractiveHelpers["Interactive Helpers"]
    QueryAssets --> VulnerabilityExamples["Vulnerability Scripts"]

    QueryFiles --> ShowCalls["hxtbshell_queries/show_calls.tbq"]
    VulnerabilityExamples --> CVE20193568["examples/locate_cve_2019_3568.py"]

    subgraph "Code Entity Space"
        ShowCalls
        CVE20193568
    end
```
Sources: [hxtbshell_queries/show_calls.tbq:1-1](), [examples/locate_cve_2019_3568.py:1-20]()

---

## 4.1 hxtbshell_queries Catalog

The `hxtbshell_queries/` directory contains saved JSON-serialized query files (`.tbq`) that can be loaded directly into the query form frontend. These include structural finders and reference trackers such as `show_calls`, `realloc_find_leak`, `memcpy_to_stack`, `find_loops`, `dump_strings`, and `scan_winhttpsetoption`. 

For details on individual query mechanics, database scope filtering, and state lifecycles (`init`, `run`, `exit`), see [hxtbshell_queries Catalog](#4.1).

Sources: [hxtbshell_queries/show_calls.tbq:1-1]()

---

## 4.2 Interactive Console Helpers

The `interactive/interactive.py` module provides rapid-prototyping helpers designed to be executed directly from the interactive IDA Pro Python console. Functions such as `menu()`, `fc()`, `find_memcpy`, `find_sprintf`, `find_malloc`, and `find_gpa` abstract away boilerplate AST traversals for common API usage patterns.

For detailed usage patterns and function definitions, see [Interactive Console Helpers](#4.2).

Sources: [hxtbshell_queries/show_calls.tbq:1-1]()

---

## 4.3 Vulnerability Pattern Examples

Standalone example scripts under `examples/` demonstrate how to automate vulnerability discovery across binaries without using the interactive GUI. A primary example is `examples/locate_cve_2019_3568.py`, which implements a lambda query checking for specific constant operands (`cot_num`, `51200`) and conditional structures (`cit_if`, `cot_land`) combined with cross-reference lookups to `__aeabi_memcpy` [examples/locate_cve_2019_3568.py:4-16]().

```mermaid
graph TD
    LocateCVE["locate_CVE_2019_3568"] --> LambdaExpr["Lambda Matcher"]
    LambdaExpr --> CitIf["cit_if node"]
    LambdaExpr --> CotNum["cot_num value 51200"]
    LocateCVE --> CodeRefs["CodeRefsTo __aeabi_memcpy"]
    CodeRefs --> QueryExecution["query API execution"]
```
Sources: [examples/locate_cve_2019_3568.py:4-16]()

For complete script implementations, AST matching criteria, and detection screenshots, see [Vulnerability Pattern Examples](#4.3).

Sources: [examples/locate_cve_2019_3568.py:1-20]()

---

# Page: hxtbshell_queries Catalog

# hxtbshell_queries Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hxtbshell_queries/dump_strings.tbq](hxtbshell_queries/dump_strings.tbq)
- [hxtbshell_queries/find_loops.tbq](hxtbshell_queries/find_loops.tbq)
- [hxtbshell_queries/memcpy_to_stack.tbq](hxtbshell_queries/memcpy_to_stack.tbq)
- [hxtbshell_queries/realloc_find_leak.tbq](hxtbshell_queries/realloc_find_leak.tbq)
- [hxtbshell_queries/scan_winhttpsetoption.tbq](hxtbshell_queries/scan_winhttpsetoption.tbq)
- [hxtbshell_queries/show_calls.tbq](hxtbshell_queries/show_calls.tbq)

</details>



## Purpose and Scope

This page provides a technical walkthrough of the bundled query library shipped in the `hxtbshell_queries/` directory of HexraysToolbox. These queries are stored as `.tbq` (Hex-Rays Toolbox Query) files and serve as both practical utilities for binary analysis and concrete implementations of the `hxtb.query_object_t` base class or inline lambda expressions. 

The catalog covers complex stateful queries like `realloc_find_leak` and `scan_winhttpsetoption`, as well as expression-based queries like `memcpy_to_stack`, `find_loops`, and `dump_strings`.

---

## Bundled Query Catalog

### 1. `show_calls` (`show_calls.tbq`)
* **Type**: Full Query Object (`query_type = 0`, `ast_type = 0`)
* **Scope**: Code Xrefs (`scope = 3`)
* **Implementation**: The `ShowCalls` class initializes by capturing the current screen address via `idaapi.get_screen_ea()` [hxtbshell_queries/show_calls.tbq:1](). Its scope resolution (`_get_xrefs`) iterates over code cross-references to the target address and collects unique parent function start addresses [hxtbshell_queries/show_calls.tbq:1](). During execution in `run(f, i)`, it matches AST items where the opcode is `cot_call`, the callee expression `i.x` is an object (`cot_obj`), and its object address matches the target address `self.ea` [hxtbshell_queries/show_calls.tbq:1]().

Sources: `[hxtbshell_queries/show_calls.tbq:1]()`

### 2. `realloc_find_leak` (`realloc_find_leak.tbq`)
* **Type**: Full Query Object (`query_type = 0`, `ast_type = 0`)
* **Scope**: Code Xrefs (`scope = 3`)
* **Implementation**: The `ReallocScan` class locates the address of `realloc` in the binary [hxtbshell_queries/realloc_find_leak.tbq:1]() and scans calling functions. To detect memory leaks (where `realloc` fails and returns `NULL`, overwriting the original pointer reference), it inspects the parent AST nodes using `f.body.find_parent_of(i)` to locate enclosing assignment expressions (`cot_asg`) [hxtbshell_queries/realloc_find_leak.tbq:1](). If the destination variable of the assignment does not match the source variable passed into `realloc`, it flags a potential leak (`return 1`) [hxtbshell_queries/realloc_find_leak.tbq:1]().

Sources: `[hxtbshell_queries/realloc_find_leak.tbq:1]()`

### 3. `scan_winhttpsetoption` (`scan_winhttpsetoption.tbq`)
* **Type**: Full Query Object (`query_type = 0`, `ast_type = 0`)
* **Scope**: Code Xrefs (`scope = 3`)
* **Implementation**: Designed to locate vulnerability patterns similar to CVE-2020-15589 [hxtbshell_queries/scan_winhttpsetoption.tbq:1](), `ScanWinHttpSetOption` resolves the address of `WinHttpSetOption` [hxtbshell_queries/scan_winhttpsetoption.tbq:1](). The `run(f, i)` method checks if an item is a call to `WinHttpSetOption` with 4 arguments (`len(i.a) == 4`), where the second argument (`i.a[1]`) is a numeric literal whose value masked with `0x1f` equals `31` (`WINHTTP_OPTION_SECURITY_FLAGS`) [hxtbshell_queries/scan_winhttpsetoption.tbq:1]().

Sources: `[hxtbshell_queries/scan_winhttpsetoption.tbq:1]()`

### 4. `memcpy_to_stack` (`memcpy_to_stack.tbq`)
* **Type**: Inline Expression (`query_type = 1`, `ast_type = 0`)
* **Scope**: Database (`scope = 0`)
* **Implementation**: A single-line lambda expression that evaluates whether an AST item is a `memcpy` or `memmove` call where the destination argument (`i.a[0]`) is a local variable (`cot_var`) located on the stack (`f.lvars[i.a[0].v.idx].is_stk_var()`) [hxtbshell_queries/memcpy_to_stack.tbq:1-1](). This identifies potential stack-based buffer overflows.

Sources: `[hxtbshell_queries/memcpy_to_stack.tbq:1-1]()`

### 5. `find_loops` (`find_loops.tbq`)
* **Type**: Inline Instruction (`query_type = 1`, `ast_type = 1`)
* **Scope**: Database (`scope = 0`)
* **Implementation**: Utilizes `idaapi.is_loop(i.op)` to match control-flow loop instructions (`cit_for`, `cit_while`, `cit_do`) across the entire IDB [hxtbshell_queries/find_loops.tbq:1-1]().

Sources: `[hxtbshell_queries/find_loops.tbq:1-1]()`

### 6. `dump_strings` (`dump_strings.tbq`)
* **Type**: Inline Expression (`query_type = 1`, `ast_type = 0`)
* **Scope**: Current Function (`scope = 1`)
* **Implementation**: Evaluates `i.op is idaapi.cot_obj and idaapi.is_strlit(idaapi.get_flags(i.obj_ea))` to extract string literals referenced within the scope of the current function [hxtbshell_queries/dump_strings.tbq:1-1]().

Sources: `[hxtbshell_queries/dump_strings.tbq:1-1]()`

---

## Architecture & Data Flow

The following diagrams illustrate how query objects interact with the underlying Hex-Rays AST and IDB entities.

### Query Object Lifecycle and AST Traversal

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Find Realloc Memory Leaks"] --> B["Scan WinHttpSetOption Flags"]
    end

    subgraph "Code Entity Space"
        C["ReallocScan.init()"] --> D["ReallocScan._get_xrefs()"]
        D --> E["ReallocScan.run(f, i)"]
        E --> F["ReallocScan._find_parent_cot()"]
        F --> G["f.body.find_parent_of(i)"]
        G --> H["Query Result Chooser ic_t"]
    end

    A ==> C
    B ==> C

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [hxtbshell_queries/realloc_find_leak.tbq:1](), [hxtbshell_queries/show_calls.tbq:1]()*

### AST Pattern Matching Architecture

```mermaid
graph TD
    subgraph "Query Definition (.tbq)"
        TBQ["query_object_t Subclass"] --> Init["init()"]
        TBQ --> Scope["get_scope()"]
        TBQ --> Run["run(f, i)"]
    end

    subgraph "Hex-Rays SDK & AST"
        Run --> CFunc["cfunc_t f"]
        Run --> CItem["citem_t i"]
        CItem --> Opcode["i.op (cot_call / cit_loop)"]
        CItem --> Expr["i.x (cot_obj)"]
        CFunc --> LVars["f.lvars"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [hxtbshell_queries/realloc_find_leak.tbq:1](), [hxtbshell_queries/memcpy_to_stack.tbq:1-1]()*

---

# Page: Interactive Console Helpers

# Interactive Console Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [interactive/interactive.py](interactive/interactive.py)
- [rsrc/signed_ops.png](rsrc/signed_ops.png)

</details>



## Purpose and Scope

The `interactive/interactive.py` module provides a collection of high-level convenience helpers designed for execution directly within the IDA Pro Python interactive console [interactive/interactive.py:1-140](). It bridges raw AST pattern matching with common reverse engineering and vulnerability discovery tasks—such as finding signed size arguments in `memcpy()`, unsafe `malloc()` sizes, format string vulnerabilities in `sprintf()`, dynamic imports via `GetProcAddress`, and generalized function call searching (`fc`).

---

## Interactive Helper Functions

The module implements several pre-built query helpers that analyze Hex-Rays ctrees using lambda expressions passed to `hxtb.exec_query()` [interactive/interactive.py:1-140]().

### Function Call Search (`fc`)
The `fc(func_name, fuzzy=False)` function searches for calls to a specific target function [interactive/interactive.py:7-30](). When `fuzzy=True`, it performs a case-insensitive substring match on the target function name across all functions in the database (`Functions()`) [interactive/interactive.py:12-18](). When `fuzzy=False`, it resolves the exact name to an address and queries code references via `CodeRefsTo` [interactive/interactive.py:21-27]().

Sources: [interactive/interactive.py:7-30]()

### Vulnerability and Pattern Finders
Each specialized finder targets a specific hazardous or noteworthy AST pattern:

*   **`find_memcpy()`**: Scans all functions to locate `memcpy()` (or inlined variations) where the third argument (`n`, representing size) is backed by a local variable whose type is signed (`tif.is_signed()`) [interactive/interactive.py:32-46](). This helps identify potential signedness bugs leading to integer overflows or heap corruption.
*   **`find_sprintf()`**: Locates `sprintf()` calls where the format string argument is a string literal containing `"%s"` [interactive/interactive.py:48-66](). It pre-filters candidate functions using cross-references (`XrefsTo`) to `sprintf` [interactive/interactive.py:62-65]().
*   **`find_malloc()`**: Detects `malloc()` calls where the size argument is neither an immediate number (`cot_num`) nor a direct local variable (`cot_var`), indicating complex arithmetic or expressions in the allocation size [interactive/interactive.py:68-85]().
*   **`find_gpa()`**: Identifies dynamic imports resolved through `GetProcAddress` where the second argument is a string literal representing the imported function name [interactive/interactive.py:87-105]().

Sources: [interactive/interactive.py:32-105]()

---

## Console Integration and Menu

When imported or run as a script, `interactive.py` registers convenient shorthand aliases (`q`, `qdb`, `lst`) and prints a interactive usage reference via `menu()` [interactive/interactive.py:107-140]().

```python
from hxtb import query as q
from hxtb import query_db as qdb
from hxtb import ic_t as lst
menu()
``` [interactive/interactive.py:136-140]()

Sources: [interactive/interactive.py:107-140]()

---

## Architecture and Data Flow

The following diagrams illustrate how interactive console helpers bridge user intent with internal Hex-Rays AST components and the `hxtb` execution engine.

### Natural Language to Code Entity Mapping

```mermaid
graph TD
    UserQuery["User Console Command (fc, find_memcpy, find_gpa)"] --> HelperFunc["Helper Function (interactive.py)"]
    HelperFunc --> LambdaMatcher["Lambda Matcher (cf, e) -> bool"]
    
    subgraph CodeEntitySpace
        LambdaMatcher --> CFunc["cfunc_t (Hex-Rays C Function)"]
        LambdaMatcher --> CExpr["cexpr_t (AST Expression, op: cot_call/cot_obj)"]
        LambdaMatcher --> LVar["lvar_t (Local Variables / Types)"]
        HelperFunc --> ExecQuery["hxtb.exec_query()"]
        ExecQuery --> ChooseUI["ic_t (Chooser UI / Results)"]
    end
```

Sources: [interactive/interactive.py:7-105]()

### Query Execution Pipeline

```mermaid
graph LR
    A["Interactive Console"] --> B["interactive.py Helpers"]
    B --> C["hxtb.exec_query()"]
    C --> D["IDA Pro Functions() / XrefsTo"]
    D --> E["Hex-Rays Decompiler cfunc_t"]
    E --> F["AST Visitor / Lambda Evaluation"]
    F --> G["ida_kernwin.Choose Results Chooser"]
```

Sources: [interactive/interactive.py:1-140]()

---

# Page: Vulnerability Pattern Examples

# Vulnerability Pattern Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [examples/locate_cve_2019_3568.py](examples/locate_cve_2019_3568.py)
- [rsrc/copy_loop.png](rsrc/copy_loop.png)
- [rsrc/if_stmt.png](rsrc/if_stmt.png)
- [rsrc/loops.png](rsrc/loops.png)

</details>



## Purpose and Scope
This section details practical vulnerability pattern locators and code structure queries implemented using HexraysToolbox (`hxtb`). It covers specialized exploit-variant searches—such as the locator script for CVE-2019-3568 in WhatsApp—as well as common structural AST queries for stack-based buffer overflows, format string vulnerabilities, signed integer operations, and control-flow constructs like loops and conditional branches.

---

## 1. CVE-2019-3568 Locator Implementation
CVE-2019-3568 is a buffer overflow vulnerability that affected WhatsApp for Android (`libwhatsapp.so`). The vulnerability involves an unsafe memory copy conditioned by a specific packet size check (comparing against a constant of `51200` bytes) prior to calling `__aeabi_memcpy`. 

HexraysToolbox automates locating this pattern by combining cross-reference filtering with an AST lambda expression that matches the exact nesting of control flow and comparison expressions [examples/locate_cve_2019_3568.py:1-17]().

```python
from idaapi import *
from hxtb import query

def locate_CVE_2019_3568():
    expr = lambda cf, e: (e.op is cit_if and
            e.cif.expr.op is cot_land and
            e.cif.expr.y.op is cot_eq and
            e.cif.expr.y.y.op is cot_num and
            e.cif.expr.y.y.numval() == 51200)

    locations=set(CodeRefsTo(get_name_ea(BADADDR, "__aeabi_memcpy"), False))
    return query(expr, locations, do_print=True)
```

### Data Flow and AST Navigation
The locator script restricts the search space to functions that reference `__aeabi_memcpy`, drastically reducing false positives. Within those functions, it inspects the decompiler's C-tree (`cfunc_t`) using property accessors to navigate the expression tree:
1. `cit_if`: Matches a conditional statement.
2. `cot_land`: Matches a logical AND expression (`&&`) within the `if` condition.
3. `cot_eq`: Matches an equality comparison on the right-hand side (`y`) of the logical expression.
4. `cot_num` with `numval() == 51200`: Verifies the immediate numeric literal threshold.

```mermaid
graph TD
    A["locate_CVE_2019_3568()"] --> B["CodeRefsTo __aeabi_memcpy"]
    B --> C["query() API"]
    C --> D["LambdaMatcher AST"]
    D --> E["cit_if"]
    E --> F["cot_land"]
    F --> G["cot_eq"]
    G --> H["cot_num (51200)"]
```

Sources: [examples/locate_cve_2019_3568.py:1-20]()

---

## 2. Buffer Overflow and Format String Queries
HexraysToolbox allows analysts to write concise queries targeting dangerous API usage patterns where arguments originate from stack variables or contain specific format specifiers.

### Stack-Based `memcpy` Detection
To find `memcpy` calls where the destination buffer is a local stack variable (a common indicator of potential stack-based buffer overflows), the query inspects function call arguments and checks local variable flags (`is_stk_var()`) [Readme.md:113-134]().

```python
from idaapi import *
from hxtb import find_expr
r = []
query = lambda cfunc, e: (e.op is cot_call and
           e.x.op is cot_obj and
           get_name(e.x.obj_ea) == 'memcpy' and
           len(e.a) == 3 and
           e.a[0].op is cot_var and
           cfunc.lvars[e.a[0].v.idx].is_stk_var())
for ea in Functions():
    r += find_expr(ea, query)
```

### Format String Vulnerabilities in `sprintf`
To find `sprintf` invocations where the format string literal contains `%s`, the query resolves the string literal content using `get_strlit_contents` [Readme.md:135-157]().

```python
from idaapi import *
from hxtb import find_expr
r = []
query = lambda cfunc, e: (e.op is cot_call and
    e.x.op is cot_obj and
    get_name(e.x.obj_ea) == 'sprintf' and
    len(e.a) >= 2 and
    e.a[1].op is cot_obj and
    is_strlit(get_flags(get_item_head(e.a[1].obj_ea))) and
    b'%s' in get_strlit_contents(e.a[1].obj_ea, -1, 0, STRCONV_ESCAPE))
for ea in Functions():
    r += find_expr(ea, query)
```

Sources: [Readme.md:113-157]()

---

## 3. Structural and Control Flow Patterns
Queries can target language-level constructs such as signed operations, conditional branches, and loops across the entire binary database.

### Signed Operations and Integer Bugs
Signed arithmetic and comparison operators (`cot_sdiv`, `cot_smod`, `cot_sshr`, `cot_slt`, etc.) are frequently sources of integer overflow or sign-extension vulnerabilities [Readme.md:158-170]().

```python
from idaapi import *
from hxtb import ic_t
query = lambda cfunc, e: (e.op in
            [cot_asgsshr, cot_asgsdiv,
            cot_asgsmod, cot_sge,
            cot_sle, cot_sgt,
            cot_slt, cot_sshr,
            cot_sdiv, cot_smod])
ic_t(query)
```

### Control Flow Chooser Integration
Using `ic_t`, query results are rendered directly into an interactive IDA chooser window, allowing rapid triage of control-flow statements like `if` blocks and loops [Readme.md:171-184]().

```python
from idaapi import *
from hxtb import ic_t, query_db
# Show all if statements
ic_t(lambda cf, i: i.op is cit_if)

# Show all loop statements
ic_t(query_db(lambda cf, i: is_loop(i.op)))
```

```mermaid
graph TD
    A["ic_t(query_db)"] --> B["query_db() Wrapper"]
    B --> C["cfunc_t AST Visitor"]
    C --> D["is_loop(i.op) / cit_if"]
    D --> E["ic_t Chooser UI Window"]
```

Sources: [Readme.md:158-184]()

---

# Page: Batch Automation

# Batch Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [automation/batch.py](automation/batch.py)

</details>



The purpose of this page is to provide a high-level overview of headless mass-analysis capabilities provided by `automation/batch.py`. The batch automation framework allows users to run Hex-Rays AST queries across entire directories of binaries using multiple concurrent IDA Pro instances without requiring manual GUI interaction.

This page is a parent page. For technical details, refer to the following child pages:
- [Orchestrator Mode](#5.1) — Covers CLI argument parsing, multi-threaded orchestration (`process_files`), subprocess invocation (`ida_instance`), signal handling (`sig_handler`), and logging configuration.
- [In-IDA Analysis Mode](#5.2) — Covers the headless IDAPython execution flow (`ida_context_main`), Hex-Rays initialization, `auto_wait`, query execution (`run_query_01`/`run_query_02`), and database closing (`qexit`).

---

## 1. Batch Architecture Overview

The `automation/batch.py` script serves a dual purpose: when executed by a standard Python interpreter outside of IDA, it acts as an **Orchestrator** managing a worker pool of headless IDA processes [automation/batch.py:26-152](). When executed *inside* IDA via the `-S` command-line switch, it acts as an **In-IDA Analysis Script** that loads the target file, initializes Hex-Rays, executes custom AST pattern matching queries, and outputs results [automation/batch.py:156-187]().

```mermaid
graph TD
    User["User CLI"] -->|Runs batch.py| Orchestrator["Orchestrator Mode"]
    sub51["Orchestrator Mode"] -->|Spawns Threads| Worker["ida_instance Thread"]
    Worker -->|Executes CLI Command| IDA["Headless IDA Pro Process"]
    IDA -->|Loads Script via -S| InIDA["In-IDA Analysis Mode"]
    InIDA -->|Initializes & Queries| AST["Hex-Rays AST (hxtb)"]
    
    style User fill:none,stroke:#000,stroke-width:2px
    style Orchestrator fill:none,stroke:#000,stroke-width:2px
    style Worker fill:none,stroke:#000,stroke-width:2px
    style IDA fill:none,stroke:#000,stroke-width:2px
    style InIDA fill:none,stroke:#000,stroke-width:2px
    style AST fill:none,stroke:#000,stroke-width:2px
```

Sources: [automation/batch.py:26-187]()

---

## 2. Orchestrator Mode Summary

The orchestrator component coordinates multi-threaded batch jobs. It accepts input directories, output directories, and concurrency thresholds via standard command-line arguments [automation/batch.py:112-132](). It recursively discovers files, manages an active worker pool using `threading.Thread` subclasses, and monitors execution health [automation/batch.py:32-75]().

It also implements robust signal handling to gracefully catch `SIGINT` (Ctrl+C), tracking user interruption requests and waiting for active IDA subprocesses to finish safely [automation/batch.py:11-24]().

For details, see [Orchestrator Mode](#5.1).

Sources: [automation/batch.py:11-152]()

---

## 3. In-IDA Analysis Mode Summary

When an `ida_instance` subprocess launches IDA in headless mode (`-A`), it passes the script path back to itself via the `-S` flag [automation/batch.py:54-58](). This causes the second half of `automation/batch.py` to execute within the context of the loaded database [automation/batch.py:156-187]().

In this mode, the script waits for auto-analysis to complete, invokes query helpers such as `run_query_02()` or xref scanners like `get_callers_to()`, logs matches to standard output or log files, and terminates the session [automation/batch.py:160-187]().

For details, see [In-IDA Analysis Mode](#5.2).

Sources: [automation/batch.py:156-187]()

---

# Page: Orchestrator Mode

# Orchestrator Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [automation/batch.py](automation/batch.py)

</details>



## Purpose and Scope

Orchestrator mode provides headless, multi-threaded batch analysis capabilities for HexraysToolbox using `automation/batch.py`. It automates the execution of IDA Pro across a directory of target binaries, coordinating concurrent subprocesses, managing thread pool limits, capturing exit codes, implementing graceful signal handling, and configuring logging. 

Sources: `[automation/batch.py:1-154]()`

---

## Command-Line Interface (CLI) Arguments

The orchestrator script parses arguments via `argparse` inside `run_batch_mode()` [automation/batch.py:112-132](). 

| Argument | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `idapath` | `str` | (Required) | Path to the IDA executable (`ida`, `ida64`, `idat`, `idat64`, etc.) [automation/batch.py:114-116]() |
| `inpath` | `str` | (Required) | Input directory containing files to scan [automation/batch.py:117-119]() |
| `outpath` | `str` | (Required) | Output directory where `.idb`/`.i64` files and logs will be stored [automation/batch.py:120-122]() |
| `-t`, `--threads` | `int` | `3` | Maximum number of concurrent IDA instances [automation/batch.py:123-125]() |
| `-l`, `--loglevel` | `str` | `"INFO"` | Logging level (`INFO`, `DEBUG`) [automation/batch.py:126-128]() |
| `-c`, `--compress` | `action="store_true"` | `False` | Compress the IDA database (passes `-P+` to IDA) [automation/batch.py:129-130]() |

Before running, the script validates that `script_path` does not contain whitespace characters to prevent subprocess execution errors [automation/batch.py:142-146]().

Sources: `[automation/batch.py:112-152]()`

---

## Process Management and Threading (`process_files`)

The core scheduling loop is implemented in `process_files()` [automation/batch.py:26-88](). It traverses the input directory recursively using `os.walk()` to discover all target files [automation/batch.py:33-35](). 

Files are queued and consumed concurrently up to the thread threshold specified by the user. Synchronization is maintained using a `threading.Lock()` for thread count updates and a `threading.Event()` (`thread_exit_evt`) for waking up the main thread when an IDA instance finishes [automation/batch.py:42-43]().

```mermaid
graph TD
    A["run_batch_mode"] --> B["process_files"]
    B --> C["os.walk(in_path)"]
    C --> D["input_files queue"]
    D --> E{{"Thread count < threads?"}}
    E -- Yes --> F["Pop file from queue"]
    F --> G["ida_instance.start()"]
    G --> H["subprocess.run()"]
    E -- No --> I["thread_exit_evt.wait()"]
    I --> D
```
Sources: `[automation/batch.py:26-88]()`

---

## Subprocess Invocation (`ida_instance`)

Concurrent execution is handled by the `ida_instance` class, which subclasses `threading.Thread` [automation/batch.py:90-110](). 

Each thread constructs an IDA command line incorporating batch flags [automation/batch.py:54-59]():
- `-o"<outpath>"`: Specifies the output database path [automation/batch.py:54-56]().
- `-A`: Enables autonomous/headless mode (no GUI).
- `-c`: Creates a new database [automation/batch.py:54]() (with `-P+` if compression is requested [automation/batch.py:57]()).
- `-S"<script_path>"`: Executes the script inside the IDA instance upon startup [automation/batch.py:54-58]().

The thread executes the command via `subprocess.run(self.cmdline)` [automation/batch.py:101](), decrements `cur_thread_count` under a lock upon completion, and sets `thread_exit_evt` [automation/batch.py:103-105]().

Sources: `[automation/batch.py:90-110]()`

---

## Signal Handling and Graceful Shutdown

Signal handling is managed via `sig_handler()` registered for `SIGINT` [automation/batch.py:11-24](). It tracks the number of times `Ctrl+C` is pressed via `sigint_count` [automation/batch.py:8,12]().

- **First `SIGINT`**: Logs a warning indicating aborting state and sets `sigint_count`, which breaks the main processing loop [automation/batch.py:16-17,46]().
- **Subsequent `SIGINT`s**: Warns the user that the orchestrator is active and waiting for running instances to finish, escalating log severity if interrupted repeatedly [automation/batch.py:18-22]().

```mermaid
graph TD
    A["SIGINT Signal"] --> B["sig_handler"]
    B --> C{{"sigint_count == 0?"}}
    C -- Yes --> D["Log: aborting..."]
    C -- No --> E{{"sigint_count > 2?"}}
    E -- Yes --> F["Log: DUDE WHY DON'T YOU JUST CHILL!?"]
    E -- No --> G["Log: waiting for N instances"]
    D --> H["sigint_count += 1"]
    F --> H
    G --> H
```
Sources: `[automation/batch.py:11-25]()`

---

## Logging and Configuration

Logging is initialized via `logging.basicConfig()` with a standard timestamp and level format [automation/batch.py:137-141]():
```python
format="[%(asctime)s] [%(levelname)s]\t%(message)s"
```
The numeric log level is resolved from the `--loglevel` CLI argument, supporting levels such as `INFO` and `DEBUG` [automation/batch.py:133-136](). Log messages track thread allocation, file processing progress (`Thread X/Y: processing file A/B`), and subprocess termination exit codes [automation/batch.py:60-65,101-102]().

Sources: `[automation/batch.py:126-141]()`

---

# Page: In-IDA Analysis Mode

# In-IDA Analysis Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [automation/batch.py](automation/batch.py)
- [hxtbshell_queries/scan_winhttpsetoption.tbq](hxtbshell_queries/scan_winhttpsetoption.tbq)

</details>



## Purpose and Scope
This section details the In-IDA execution mode implemented in `automation/batch.py`. When IDA Pro is launched headlessly via the orchestrator (`-Sscript_path`), the script executes within the context of the target binary's IDB. This mode manages automatic analysis synchronization (`auto_wait`), Hex-Rays decompiler initialization, query execution routines (`run_query_01`, `run_query_02`), cross-reference resolution (`get_callers_to`), and clean database termination (`qexit`).

---

## Headless Orchestration and Initialization
When the batch orchestrator spawns an IDA instance, it passes the script path via command-line arguments:

```python
cmdline = "%s -o\"%s\" -A -c %s -S\"%s\" \"%s\"" % (...)
```
[automation/batch.py:54-59]()

Upon loading inside the IDA environment, the script transitions from orchestrator mode to In-IDA analysis mode. It ensures that IDA's background auto-analysis has fully settled before querying the Abstract Syntax Tree (AST).

Sources: `[automation/batch.py:54-59]()`

---

## Call Graph and Cross-Reference Helpers (`get_callers_to`)
To locate functions interacting with specific symbols or APIs during batch processing, `automation/batch.py` provides utility functions like `get_callers_to()`. This function resolves a function name to its effective address (` ea`), queries code references (`CodeRefsTo`), and retrieves the parent function boundaries.

```python
def get_callers_to(func_name):
    """returns list of functions calling 'func_name'"""

    ea = get_name_ea(BADADDR, func_name)
    if ea == BADADDR:
        # return empty list
        return list()
    
    xrefs = CodeRefsTo(ea, False)
    funcs = [get_func(xref).start_ea for xref in xrefs if get_func(xref)]
    return list(set(funcs))
```
[automation/batch.py:160-170]()

Sources: `[automation/batch.py:160-170]()`

---

## Query Execution Routine (`run_query_02`)
Batch analysis leverages database-wide queries (`hxtb.query_db`) to match AST patterns across all decompiled functions. For example, `run_query_02` defines a lambda expression matching specific numeric constants (`cot_num` opcodes with value `0x3300`) and logs matching items.

```python
def run_query_02():
    logging.info("-" * 80)
    logging.info("Query start: 0x3300")

    q = lambda func, item: (item.op is cot_num and 
                            item.numval() == 0x3300)

    matches = hxtb.query_db(q)

    if len(matches):
        for m in matches:
            logging.info("Match: %s" % m)
    else:
        logging.info("Nothing found")

    logging.info("Query end: 0x3300")
```
[automation/batch.py:172-187]()

Sources: `[automation/batch.py:172-187]()`

---

## Architecture Diagrams

### Diagram 1: In-IDA Execution Flow (Natural Language to Code Entity Space)
```mermaid
graph TD
    A["BatchOrchestratorProcess"] -->|"Spawns ida/idat"| B["IDAInstanceSubprocess"]
    B -->|"Executes Script via -S"| C["ida_context_main"]
    C -->|"Waits for Analysis"| D["auto_wait"]
    D -->|"Initializes Hex-Rays"| E["init_hexrays"]
    E -->|"Executes Query"| F["run_query_02"]
    F -->|"Invokes DB Scan"| G["hxtb.query_db"]
    G -->|"Resolves Callers"| H["get_callers_to"]
    H -->|"Terminates Instance"| I["qexit"]
```
Sources: `[automation/batch.py:26-88](), [automation/batch.py:160-187]()`

### Diagram 2: AST Pattern Matching Pipeline
```mermaid
graph TD
    J["run_query_02"] -->|"Defines Lambda"| K["LambdaMatcher"]
    K -->|"Traverses ctree"| L["cot_num"]
    L -->|"Checks Value"| M["numval() == 0x3300"]
    M -->|"Collects Matches"| N["query_result_t"]
    N -->|"Logs Results"| O["logging.info"]
```
Sources: `[automation/batch.py:172-187]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [automation/batch.py](automation/batch.py)
- [hxtb.py](hxtb.py)
- [hxtb_shell.py](hxtb_shell.py)

</details>



## Purpose and Scope

This page provides a comprehensive technical glossary of terms, data structures, classes, and architectural concepts used across the HexraysToolbox (`hxtb`) codebase. It serves as a quick reference for developers working with IDAPython scripts, the core query engine, the `hxtb-shell` graphical frontend, and Hex-Rays decompiler AST primitives.

---

## Core Architecture and Runtime Components

### `hxtb`
The core module name and shorthand abbreviation for Hexrays Toolbox [hxtb.py:11](). It provides the foundational programmatic interface (`find_item()`, `find_expr()`, `exec_query()`, etc.) for pattern matching against the Hex-Rays Abstract Syntax Tree (AST) independently of the underlying processor architecture [Readme.md:3]().

### `IDB`
IDA Database (`.idb` or `.i64`), the file format used by IDA Pro to store disassembly, metadata, types, and analysis results for a target binary [automation/batch.py:56]().

### `HRDevHelper`
An external IDAPython plugin (`https://github.com/patois/HRDevHelper`) that visualizes the internal AST of decompiled functions [hxtb.py:21](). Its context viewer outputs Python expressions that can be copied and pasted directly into `hxtb-shell` [Readme.md:36]().

### `auto_wait`
An IDA batch-mode command-line synchronization mechanism (or `auto_wait()` API call) ensuring that background analysis queues complete before script execution or automated queries proceed.

Sources:
- [Readme.md:3-36]()
- [hxtb.py:11-21]()
- [automation/batch.py:56]()

---

## Hex-Rays AST Data Structures

### `ctree`
The hierarchical Abstract Syntax Tree (AST) representation generated by the Hex-Rays decompiler for a given function, consisting of nested expressions and instructions.

### `cfunc_t`
The primary Hex-Rays structure representing a decompiled function [Readme.md:57](). It contains metadata such as the function entry point (`entry_ea`), local variable definitions (`lvars`), and the root body block (`body`) [hxtb.py:86-106]().

### `citem_t`
The base abstract class in Hex-Rays for any node within a `ctree`, serving as a parent for both expressions (`cexpr_t`) and instructions (`cinsn_t`).

### `cexpr_t`
An expression node within the Hex-Rays AST (e.g., variable references, function calls, binary operations) [Readme.md:58](). Each `cexpr_t` has an operation type (`op`) and child components or arguments [hxtb.py:92]().

### `cinsn_t`
An instruction node within the Hex-Rays AST (e.g., `if`, `while`, `return`, assignment statements) [Readme.md:58](). Instructions dictate control flow, whereas expressions evaluate values [hxtb.py:92]().

### `cot_*` / `cit_*`
Enumerated opcode constants representing expression types (`cot_` prefixed, such as `cot_call`, `cot_eq`, `cot_num`) and instruction types (`cit_` prefixed, such as `cit_if`, `cit_for`) [Readme.md:162-167]().

### `lvars`
An array or collection of local variable structures (`lvar_t`) associated with a `cfunc_t`, storing details like stack offset (`is_stk_var()`), register assignment, and data type [Readme.md:129]().

### `tinfo_t`
The type information object representing C/C++ data types (primitive types, pointers, structures, function signatures) within Hex-Rays.

Sources:
- [Readme.md:57-167]()
- [hxtb.py:86-106]()

---

## Query Engine and Execution Concepts

### `ea` / `BADADDR`
Effective Address (a memory address within the binary) and `BADADDR`, IDA Pro's sentinel constant representing an invalid or uninitialized address [hxtb.py:8]().

### `query_object_t`
The base class for stateful function queries [hxtb.py:50](). Custom queries inherit from this class and implement lifecycle methods: `__init__()`, `init()`, `get_scope()`, `run()`, and `exit()` [hxtb.py:50-58]().

### `query_result_t`
A class encapsulating the outcome of a successful AST match [hxtb.py:84](). It stores the function entry address (`entry`), the item address (`ea`), and a formatted text representation (`v`) generated via `print1()` [hxtb.py:86-99]().

### `ic_t`
A subclass of `ida_kernwin.Choose` that presents query results in an interactive IDA chooser list view [Readme.md:68]().

### `xrefs`
Cross-references (`CodeRefsTo` / `XrefsTo`) identifying where specific memory addresses or functions are referenced across the database [automation/batch.py:168]().

### Scope Types
Integer identifiers defining the target boundary for query execution in `hxtb-shell` [hxtb_shell.py:72-93]():
* `0`: Database (`idautils.Functions()`) [hxtb_shell.py:75-76]()
* `1`: Current function (`screen_ea`) [hxtb_shell.py:81-82]()
* `2`: Xrefs to current item (`get_func_xrefs(screen_ea)`) [hxtb_shell.py:83-85]()
* `3`: Defined by query (`qo.get_scope()`) [hxtb_shell.py:87-90]()

### `ast_type`
An integer selector controlling the AST processing depth and visitor granularity in `hxtb-shell` [hxtb_shell.py:23, 155-156]():
* `1`: Expression-only processing (`cot` / `CV_FAST`) [hxtb_shell.py:23]()
* `2`: Statement and expression processing (`cit` and `cot` / `CV_PARENTS`) [hxtb_shell.py:156]()

Sources:
- [hxtb.py:8-99]()
- [hxtb_shell.py:23-156]()
- [automation/batch.py:168]()

---

## Serialization and Configuration

### `.tbq`
The JSON-based file format used to save and load query definitions and settings [hxtb_shell.py:120-136](). Schema fields include `version`, `query`, `query_type`, `ast_type`, `scope`, and `help` [hxtb_shell.py:112-117]().

Sources:
- [hxtb_shell.py:112-136]()

---

## Architecture-to-Code Mapping Diagrams

The following diagrams bridge natural language concepts to their concrete code entities in the HexraysToolbox codebase.

### Diagram: Query Concepts to Code Entities

```mermaid
graph TD
    QueryConcept[""NaturalLanguageQuery""] --> QueryAPI[""hxtb.find_expr / hxtb.find_item""]
    QueryAPI --> Decompiler[""hx.decompile""]
    Decompiler --> CFunc[""hx.cfunc_t""]
    CFunc --> Visitor[""hx.ctree_visitor_t / citem_finder_t""]
    Visitor --> MatchCheck[""LambdaMatcher.run / process""]
    MatchCheck --> Result[""hxtb.query_result_t""]

    subgraph CodeEntitySpace
        QueryAPI
        Decompiler
        CFunc
        Visitor
        MatchCheck
        Result
    end
```
Sources:
- [hxtb.py:113-203]()
- [hxtb_shell.py:43-70]()

### Diagram: Result Presentation to UI Entities

```mermaid
graph TD
    ResultList[""QueryResultsList""] --> QueryResultObj[""hxtb.query_result_t""]
    QueryResultObj --> AddrResolve[""query_result_t.find_closest_address""]
    QueryResultObj --> TextFormat[""i.print1 / ida_lines.tag_remove""]
    ResultList --> ChooserUI[""hxtb.ic_t (ida_kernwin.Choose)""]
    ChooserUI --> IDAWindow[""IDAChooserWindow""]

    subgraph CodeEntitySpace
        QueryResultObj
        AddrResolve
        TextFormat
        ChooserUI
    end
```
Sources:
- [hxtb.py:84-111]()
- [Readme.md:68-74]()