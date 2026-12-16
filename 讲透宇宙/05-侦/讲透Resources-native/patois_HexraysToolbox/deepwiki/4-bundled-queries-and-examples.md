<!-- source: DeepWiki mcp.deepwiki.com · repo patois/HexraysToolbox · page 4 Bundled Queries and Examples · fetched 2026-11-16 -->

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

