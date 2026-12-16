<!-- source: DeepWiki mcp.deepwiki.com · repo bdcht/amoco · page 5 Static Analysis and Control Flow · fetched 2026-11-16 -->

# Static Analysis and Control Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [amoco/cas/tracker.py](amoco/cas/tracker.py)
- [amoco/cfg.py](amoco/cfg.py)
- [amoco/code.py](amoco/code.py)
- [amoco/main.py](amoco/main.py)
- [tests/test_code.py](tests/test_code.py)

</details>



## Overview and Scope

The `amoco/sa` package and supporting modules provide static analysis capabilities, control flow graph (CFG) representations, and disassembly strategies for binaries within the `amoco` framework. This page gives a high-level overview of code blocks, function structures, CFG graph nodes and links, and links to the detailed child pages.

For full technical details, see the child pages:
- [Code Blocks, Functions and CFG](#5.1) — Covers `amoco/code.py` blocks and functions, `amoco/cfg.py` graph nodes, links, and map composition.
- [Disassembly Strategies (lsweep, fforward, lbackward)](#5.2) — Covers linear sweep, forward/recursive descent, backward solver-assisted strategies, Ghidra integration, and `amoco/sa/utils.py`.

---

## Control Flow Graph and Code Structures

Control flow structures in `amoco` connect disassembled instructions into higher-level code blocks, functions, and graph topologies. The architecture is split between instruction sequences (`amoco/code.py`) and graph representations (`amoco/cfg.py`), relying on the `grandalf` graph library for graph management.

```mermaid
graph TD
    sub5["amoco/sa (Static Analysis)"] --> c51["amoco/code.py"]
    sub5 --> c52["amoco/cfg.py"]
    c51 -->|block| c53["amoco/ui/views.py (blockView)"]
    c51 -->|func| c54["amoco/ui/views.py (funcView)"]
    c52 -->|node| c55["grandalf Vertex"]
    c52 -->|link| c56["grandalf Edge"]
    c52 -->|graph| c57["grandalf Graph"]

    style sub5 fill:none,stroke:#000,stroke-width:2px
    style c51 fill:none,stroke:#000,stroke-width:1px
    style c52 fill:none,stroke:#000,stroke-width:1px
```

*Figure 5.1: High-level architecture of code entities and control flow graph classes in `amoco`.*

### Key Entities
- **`block`**: Represents a basic block containing a sequential list of instructions (`amoco/code.py:41`) [amoco/code.py:41-52](). It exposes memory support ranges and slicing/cutting capabilities.
- **`func`**: Represents a function's Control-Flow-Graph container, holding a graph of blocks (`amoco/code.py:171`) [amoco/code.py:171-182]().
- **`node`**: Extends `grandalf.graphs.Vertex` to wrap code objects (`block`, `func`, or external functions) and provides mapping and neighbor navigation (`amoco/cfg.py:31`) [amoco/cfg.py:31-70]().
- **`link`**: Extends `grandalf.graphs.Edge` to represent directed edges between nodes with conditional expressions and weights (`amoco/cfg.py:131`) [amoco/cfg.py:131-158]().
- **`graph`**: Represents a collection of connected components corresponding to functions (`amoco/cfg.py:195`) [amoco/cfg.py:195-203]().

Sources: [amoco/code.py:33-225](), [amoco/cfg.py:31-203]()

---

## Disassembly Strategies Overview

Static analysis algorithms populate the CFG and code block structures using various strategies implemented under `amoco/sa`:
- **Linear Sweep (`lsweep`)**: Decodes instructions sequentially across memory zones.
- **Forward Recursive Descent (`fforward`)**: Follows control flow targets iteratively from known entry points.
- **Backward Solver-Assisted Analysis (`lbackward`)**: Uses symbolic execution and SMT constraint solvers to resolve indirect branches and targets.

For details on how these strategies operate and integrate with external tools like Ghidra, see [Disassembly Strategies (lsweep, fforward, lbackward)](#5.2).

Sources: [tests/test_code.py:9-32](), [amoco/cfg.py:31-203]()

---

