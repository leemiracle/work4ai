<!-- source: DeepWiki mcp.deepwiki.com · repo patois/HexraysToolbox · page 2 Core Query Engine (hxtb.py) · fetched 2026-11-16 -->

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

