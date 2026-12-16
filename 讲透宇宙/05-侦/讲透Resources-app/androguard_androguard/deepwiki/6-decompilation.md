<!-- source: DeepWiki mcp.deepwiki.com · repo androguard/androguard · page 6 Decompilation · fetched 2026-11-16 -->

# Decompilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [androguard/core/androconf.py](androguard/core/androconf.py)
- [androguard/core/api_specific_resources/__init__.py](androguard/core/api_specific_resources/__init__.py)
- [androguard/decompiler/basic_blocks.py](androguard/decompiler/basic_blocks.py)
- [androguard/decompiler/dast.py](androguard/decompiler/dast.py)
- [androguard/decompiler/decompile.py](androguard/decompiler/decompile.py)
- [androguard/decompiler/decompiler.py](androguard/decompiler/decompiler.py)
- [androguard/decompiler/util.py](androguard/decompiler/util.py)

</details>



This page documents Androguard's decompilation system, centered around **DAD** (**D**AD is **A** **D**ecompiler). DAD is the internal decompiler that transforms Android DEX bytecode back into human-readable Java source code or structured Abstract Syntax Trees (ASTs).

## Overview

The decompilation pipeline converts `EncodedMethod` bytecode into higher-level representations by performing structural analysis on Control Flow Graphs (CFGs). The system is designed to wrap existing `Analysis` and `DEX` objects to provide on-demand decompilation of specific methods or classes.

The process follows these high-level phases:
1. **Graph Construction**: Transforming DEX instructions into a CFG of `BasicBlock` objects.
2. **Data Flow Analysis**: Performing register propagation, dead code elimination, and variable splitting.
3. **Control Flow Analysis**: Identifying loops, conditionals, and try-catch structures.
4. **Code Generation**: Emitting Java source code or a JSON-serializable AST.

Sources: [androguard/decompiler/decompiler.py:38-52](), [androguard/decompiler/decompile.py:143-220]()

## Decompilation Architecture

The `DecompilerDAD` class serves as the primary high-level interface, wrapping the lower-level `DvClass` and `DvMethod` logic. Unlike a monolithic decompiler, DAD can decompile entities on demand.

### System Mapping: Code Entities to Logic

The following diagram maps the natural language concepts of the decompilation pipeline to the specific code entities in the Androguard repository.

```mermaid
graph LR
    subgraph "InputSpace"
        DEX["DEX (androguard.core.dex)"]
        ANL["Analysis (androguard.core.analysis)"]
    end

    subgraph "DecompilerCore(DAD)"
        WRAPPER["DecompilerDAD (decompiler.py)"]
        DV_CLASS["DvClass (decompile.py)"]
        DV_METHOD["DvMethod (decompile.py)"]
    end

    subgraph "AnalysisPipeline"
        CFG["Graph (graph.py)"]
        STRUCT["identify_structures (control_flow.py)"]
        DATA["Dataflow (dataflow.py)"]
    end

    subgraph "OutputSpace"
        SRC["Writer (writer.py)"]
        AST["JSONWriter (dast.py)"]
    end

    WRAPPER -- "wraps" --> DV_CLASS
    WRAPPER -- "wraps" --> DV_METHOD
    DV_METHOD -- "builds" --> CFG
    CFG -- "analyzed_by" --> DATA
    DATA -- "structured_by" --> STRUCT
    STRUCT -- "Java_Source" --> SRC
    STRUCT -- "JSON/AST" --> AST
```
Sources: [androguard/decompiler/decompiler.py:38-52](), [androguard/decompiler/decompile.py:35-50]()

## Key Components

### DecompilerDAD
The `DecompilerDAD` class acts as the bridge between the core `Analysis` objects and the decompiler logic. It provides methods to retrieve source code or ASTs for methods (`MethodAnalysis`) and classes (`ClassDefItem`).

- `get_source_method(m)`: Decompiles a method to Java string [androguard/decompiler/decompiler.py:54-58]().
- `get_ast_method(m)`: Decompiles a method to a dictionary AST [androguard/decompiler/decompiler.py:60-64]().
- `display_source(m)`: Prints syntax-highlighted Java code to the terminal using `pygments` [androguard/decompiler/decompiler.py:66-72]().

Sources: [androguard/decompiler/decompiler.py:38-100]()

### DvMethod and DvClass
These classes are the workhorses of the decompiler. 
- **`DvMethod`**: Handles the lifecycle of a single method's decompilation, including parameter mapping [androguard/decompiler/decompile.py:121-130]() and exception handling [androguard/decompiler/decompile.py:114-114]().
- **`DvClass`**: Manages the decompilation of a class, including its fields and inner classes [androguard/decompiler/decompile.py:258-508]().

### Basic Blocks and Nodes
Code is represented as a graph of specialized blocks. The `BasicBlock` class in `androguard/decompiler/basic_blocks.py` is extended to represent specific Java control structures.

| Block Type | Class Name | File Reference |
| :--- | :--- | :--- |
| **Statement** | `StatementBlock` | [androguard/decompiler/basic_blocks.py:66-76]() |
| **Condition** | `CondBlock` | [androguard/decompiler/basic_blocks.py:140-167]() |
| **Loop** | `LoopBlock` | [androguard/decompiler/basic_blocks.py:227-239]() |
| **Switch** | `SwitchBlock` | [androguard/decompiler/basic_blocks.py:102-137]() |
| **Return** | `ReturnBlock` | [androguard/decompiler/basic_blocks.py:78-87]() |

Sources: [androguard/decompiler/basic_blocks.py:1-239]()

## Decompilation Pipeline

The `DvMethod.process()` method orchestrates the transformation from DEX to Java/AST.

```mermaid
sequenceDiagram
    participant M as DvMethod
    participant G as graph.py
    participant D as dataflow.py
    participant C as control_flow.py
    participant W as writer.py/dast.py

    M->>G: construct(start_block, var_to_name, exceptions)
    Note over G: Build CFG from DEXBasicBlocks
    M->>D: build_def_use(graph)
    M->>D: dead_code_elimination(graph)
    M->>D: register_propagation(graph)
    Note over D: Optimize registers into variables
    M->>G: split_if_nodes(graph)
    M->>G: simplify(graph)
    M->>C: identify_structures(graph)
    Note over C: Detect if/else, loops, switches
    M->>W: visit_node(entry)
    Note over W: Generate Java or JSON
```
Sources: [androguard/decompiler/decompile.py:143-220]()

## Output Modes

The decompiler supports two distinct output formats:

### 1. Java Source Code
Generated by the `Writer` class. It traverses the structured graph and emits standard Java syntax. This is the default mode used for manual analysis and terminal display.
- **Highlighting**: Uses `pygments` with `TerminalFormatter` for CLI output [androguard/decompiler/decompiler.py:69-72]().

### 2. AST / JSON (DAST)
Generated by `JSONWriter` in `dast.py`. This mode produces a dictionary containing the method's "triple" (class, name, descriptor), access flags, parameters, and a hierarchical body [androguard/decompiler/dast.py:92-99]().
- **Field ASTs**: Fields are also processed into ASTs via `get_field_ast` [androguard/decompiler/decompile.py:59-84]().

Sources: [androguard/decompiler/dast.py:25-99](), [androguard/decompiler/decompiler.py:60-64]()

## Child Pages

For detailed technical information on specific stages of the pipeline, see:
- **[Control Flow Analysis](#6.1)**: Details on `graph.py`, `control_flow.py`, and structural identification patterns.
- **[Java Code Generation](#6.2)**: Details on the `Writer` and `JSONWriter` implementations and DEX-to-Java expression mapping.

---

