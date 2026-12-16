<!-- source: DeepWiki mcp.deepwiki.com · repo patois/HexraysToolbox · page 3 hxtb-shell GUI · fetched 2026-11-16 -->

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

