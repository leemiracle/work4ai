<!-- source: DeepWiki mcp.deepwiki.com · repo EiNSTeiN-/decompiler · page 2 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/decompiler.py](src/decompiler.py)
- [src/graph.py](src/graph.py)
- [src/iterators.py](src/iterators.py)

</details>



This document describes the fundamental components that form the backbone of the decompiler system. It covers the main orchestrating classes, core data structures, and the pipeline-based architecture that drives the decompilation process. For details about the individual transformation steps, see [Decompilation Pipeline](#2.1). For specifics about intermediate representation generation, see [Intermediate Representation System](#2.2).

## System Overview

The decompiler follows a multi-stage pipeline architecture centered around the `decompiler_t` class, which orchestrates a series of transformation steps that progressively convert machine code into structured intermediate representation. The system is built on three foundational data structures: control flow graphs (`graph_t`), function representations (`function_t`), and a comprehensive iterator system for traversing these structures.

### Core Orchestration Architecture

```mermaid
graph TD
    A["decompiler_t"] --> B["step_basic_blocks"]
    A --> C["step_ir_form"] 
    A --> D["step_ssa_form_registers"]
    A --> E["step_stack_propagated"]
    A --> F["step_ssa_form_derefs"]
    A --> G["step_calls"]
    A --> H["step_arguments_renamed"]
    A --> I["step_registers_pruned"]
    A --> J["step_stack_renamed"]
    A --> K["step_stack_pruned"]
    A --> L["step_propagated"]
    A --> M["step_locals_renamed"]
    A --> N["step_ssa_removed"]
    A --> O["step_combined"]
    A --> P["step_decompiled"]

    B --> Q["graph_t.find_control_flow()"]
    C --> R["graph_t.transform_ir()"]
    C --> S["function_t creation"]
    D --> T["ssa_tagger_t.tag_registers()"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:3px
    style Q fill:#e1f5fe,stroke:#333,stroke-width:2px
    style R fill:#e1f5fe,stroke:#333,stroke-width:2px
    style S fill:#e8f5e8,stroke:#333,stroke-width:2px
```

Sources: [src/decompiler.py:273-332](), [src/decompiler.py:277-294]()

The `decompiler_t` class serves as the central coordinator, maintaining references to the current step, previous steps, and core data structures including `graph`, `function`, and `ssa_tagger`. The pipeline progresses through predefined steps defined in the `STEPS` list, with each step implemented as a separate class inheriting from `step_t`.

## Core Data Structures

### Function and Block Representation

```mermaid
classDiagram
    class decompiler_t {
        +ea: int
        +disasm: disassembler
        +graph: graph_t
        +function: function_t
        +ssa_tagger: ssa_tagger_t
        +run_step(klass)
        +step_until(stop_step)
        +steps()
    }
    
    class function_t {
        +graph: graph_t
        +arch: architecture
        +ea: int
        +blocks: dict
        +uninitialized_stmt: statement_t
        +arguments: property
        +return_blocks: property
        +entry_block: property
    }
    
    class function_block_t {
        +function: function_t
        +node: node_t
        +ea: int
        +container: container_t
        +jump_to_ea: property
        +jump_to: property
        +jump_from_ea: property
        +jump_from: property
    }
    
    class graph_t {
        +ea: int
        +arch: architecture
        +nodes: dict
        +func_items: list
        +find_control_flow()
        +transform_ir()
        +iternodes()
        +jump_targets()
    }
    
    class node_t {
        +ea: int
        +items: list
        +statements: list
        +jump_from: list
        +jump_to: list
        +falls_into: node_t
        +is_return_node: bool
    }

    decompiler_t --> function_t
    decompiler_t --> graph_t
    function_t --> function_block_t
    function_t --> graph_t
    function_block_t --> node_t
    graph_t --> node_t
```

Sources: [src/decompiler.py:63-94](), [src/decompiler.py:15-62](), [src/graph.py:38-227](), [src/graph.py:8-37]()

The `function_t` class represents a complete function with its control flow structure. It maintains a dictionary of `function_block_t` instances keyed by address, where each block wraps a `node_t` from the underlying control flow graph. The `function_block_t` provides higher-level navigation methods like `jump_to` and `jump_from` properties that resolve address-based jumps to actual block references.

### Control Flow Graph Structure

The `graph_t` class manages the low-level control flow representation before it's wrapped by the function abstraction. It handles the initial disassembly and control flow discovery through the `find_control_flow()` method, which identifies jump targets and creates `node_t` instances for each basic block.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `graph_t` | Control flow discovery and IR transformation | `find_control_flow()`, `transform_ir()`, `iternodes()` |
| `node_t` | Basic block representation | `add_jump_from()`, `add_jump_to()` |
| `function_t` | High-level function interface | `arguments`, `return_blocks`, `entry_block` |
| `function_block_t` | Block wrapper with navigation | `jump_to`, `jump_from` |

Sources: [src/graph.py:83-147](), [src/graph.py:204-226](), [src/decompiler.py:63-94]()

## Pipeline Step Architecture

### Step Execution Framework

```mermaid
graph LR
    A["step_t base class"] --> B["step_basic_blocks"]
    A --> C["step_ir_form"]
    A --> D["step_ssa_form_registers"]
    A --> E["step_stack_propagated"]
    
    F["decompiler_t"] --> G["run_step(klass)"]
    G --> H["step.run()"]
    H --> I["current_step = step"]
    I --> J["previous_steps.append(step)"]
    
    B --> K["graph.find_control_flow()"]
    C --> L["graph.transform_ir()"]
    C --> M["function_t creation"]
    D --> N["ssa_tagger.tag_registers()"]
    
    style A fill:#f0f0f0,stroke:#333,stroke-width:2px
    style F fill:#f9f9f9,stroke:#333,stroke-width:3px
```

Sources: [src/decompiler.py:95-107](), [src/decompiler.py:310-315](), [src/decompiler.py:324-331]()

Each transformation step inherits from `step_t`, which provides access to the decompiler's state including `ea`, `disasm`, `function`, `ssa_tagger`, and `calling_convention`. The `decompiler_t.run_step()` method instantiates each step class, executes its `run()` method, and tracks the step in both `current_step` and `previous_steps` for debugging and introspection.

### Step Dependencies and Data Flow

The pipeline maintains strict ordering dependencies where later steps rely on data structures created by earlier ones:

- `step_basic_blocks` creates the `graph` and discovers control flow
- `step_ir_form` transforms the graph to IR and creates the `function` and `ssa_tagger`
- SSA-related steps (`step_ssa_form_registers`, `step_ssa_form_derefs`) depend on the `ssa_tagger`
- Optimization steps rely on the SSA form being established

Sources: [src/decompiler.py:113-126](), [src/decompiler.py:128-132](), [src/decompiler.py:142-149]()

## Iterator System Architecture

### Hierarchical Iterator Pattern

```mermaid
graph TD
    A["iterator_t base"] --> B["block_iterator_t"]
    A --> C["container_iterator_t"] 
    A --> D["statement_iterator_t"]
    A --> E["expression_iterator_t"]
    A --> F["operand_iterator_t"]
    
    B --> G["function.blocks.values()"]
    C --> H["block.container recursion"]
    D --> I["container.statements"]
    E --> J["stmt.expressions"]
    F --> K["expr.iteroperands()"]
    
    L["function_t"] --> B
    M["function_block_t"] --> C
    N["container_t"] --> D
    O["statement_t"] --> E
    P["expr_t"] --> F
    
    style A fill:#f0f0f0,stroke:#333,stroke-width:2px
    style L fill:#e8f5e8,stroke:#333,stroke-width:2px
```

Sources: [src/iterators.py:2-56]()

The iterator system provides a consistent traversal interface across all levels of the decompiler's data structures. Each iterator class inherits from `iterator_t` and takes a `function_t` instance as its primary parameter. The `operand_iterator_t` class provides additional filtering capabilities through `depth_first`, `ltr` (left-to-right), `filter`, and `klass` parameters.

### Iterator Usage Patterns

The iterators form a composition hierarchy where higher-level iterators delegate to lower-level ones:

| Iterator | Traverses | Implementation |
|----------|-----------|----------------|
| `block_iterator_t` | Function blocks | `function.blocks.values()` |
| `container_iterator_t` | Statement containers | Recursive container traversal |
| `statement_iterator_t` | All statements | Uses `container_iterator_t` |
| `expression_iterator_t` | Statement expressions | Uses `statement_iterator_t` |
| `operand_iterator_t` | Expression operands | Uses `expression_iterator_t` with filtering |

Sources: [src/iterators.py:7-11](), [src/iterators.py:26-31](), [src/iterators.py:38-55]()

The `container_iterator_t` implements recursive traversal through the `iter_container()` method, which handles nested statement structures. The `operand_iterator_t` provides the most sophisticated filtering, allowing traversal by class type or custom filter functions, making it essential for transformation passes that need to locate specific expression types.

Sources: [src/iterators.py:12-25](), [src/iterators.py:38-55]()

---

