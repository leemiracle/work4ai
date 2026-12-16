<!-- source: DeepWiki mcp.deepwiki.com · repo sibears/HRAST · page 2 Core Engine · fetched 2026-11-16 -->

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

