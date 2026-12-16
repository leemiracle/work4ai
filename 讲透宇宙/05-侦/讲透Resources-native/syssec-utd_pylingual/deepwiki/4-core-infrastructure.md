<!-- source: DeepWiki mcp.deepwiki.com · repo syssec-utd/pylingual · page 4 Core Infrastructure · fetched 2026-11-16 -->

# Core Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [poetry.lock](poetry.lock)
- [pylingual/control_flow_reconstruction/cfg.py](pylingual/control_flow_reconstruction/cfg.py)
- [pylingual/control_flow_reconstruction/templates/CDG.py](pylingual/control_flow_reconstruction/templates/CDG.py)
- [pylingual/editable_bytecode/Instruction.py](pylingual/editable_bytecode/Instruction.py)
- [pyproject.toml](pyproject.toml)

</details>



This document covers the fundamental data structures and utilities that support PyLingual's decompilation process. The core infrastructure provides three essential components: control flow graph representation and analysis, editable bytecode abstractions, and source code reconstruction capabilities.

For information about the template matching system that operates on these structures, see [Template System Architecture](#3.6). For details about the ML models that process bytecode, see [Machine Learning Components](#5).

## Overview

The core infrastructure forms the foundation upon which PyLingual's control flow reconstruction operates. It consists of three interconnected systems:

- **Control Flow Graphs (CFG)**: Graph-based representation of program execution flow with domination analysis and visualization capabilities
- **Bytecode Representation**: Object-oriented abstractions for manipulating and analyzing Python bytecode instructions
- **Source Code Reconstruction**: Utilities for converting control flow templates back into formatted Python source code

These components work together to transform raw bytecode into analyzable graph structures, enable template-based pattern matching, and generate human-readable source code output.

## Core Infrastructure Architecture

```mermaid
graph TB
    subgraph "Bytecode Layer"
        EB["EditableBytecode"]
        INST["Inst"]
        PYCODE["CodeObject"]
    end
    
    subgraph "Graph Layer" 
        CFG_CLASS["CFG"]
        NX["NetworkX.DiGraph"]
        META["MetaTemplate"]
        INSTTEMPLATE["InstTemplate"]
    end
    
    subgraph "Analysis Layer"
        DOM["Dominator Analysis"]
        VIZ["Graph Visualization"]
        CDG_CLASS["CDG Fallback"]
    end
    
    subgraph "Template Layer"
        CFT["ControlFlowTemplate"]
        MATCHER["Template Matching"]
        SOURCE["Source Generation"]
    end
    
    PYCODE --> EB
    EB --> INST
    INST --> INSTTEMPLATE
    
    CFG_CLASS --> NX
    CFG_CLASS --> META
    INSTTEMPLATE --> CFG_CLASS
    
    CFG_CLASS --> DOM
    CFG_CLASS --> VIZ
    CFG_CLASS --> CDG_CLASS
    
    CFT --> MATCHER
    CFG_CLASS --> CFT
    CFT --> SOURCE
    
    style CFG_CLASS fill:#f9f9f9
    style INST fill:#f9f9f9
    style CFT fill:#f9f9f9
```

Sources: [pylingual/control_flow_reconstruction/cfg.py:21-196](), [pylingual/editable_bytecode/Instruction.py:13-267](), [pylingual/control_flow_reconstruction/templates/CDG.py:15-52]()

## Component Integration Flow

```mermaid
flowchart TD
    BYTECODE["Python Bytecode"] --> PARSE["PYCFile Parsing"]
    PARSE --> EB_CREATE["EditableBytecode.from_code"]
    EB_CREATE --> INST_CREATE["Inst Objects"]
    
    subgraph "CFG Construction"
        INST_CREATE --> NX_GRAPH["NetworkX Graph"]
        NX_GRAPH --> CFG_FROM["CFG.from_graph"]
        CFG_FROM --> INST_MATCH["InstTemplate.match_all"]
        INST_MATCH --> BLOCK_MATCH["BlockTemplate.match_all"]
        BLOCK_MATCH --> CFG_READY["CFG Ready"]
    end
    
    subgraph "Template Processing"
        CFG_READY --> TEMPLATE_ITER["Template Iteration"]
        TEMPLATE_ITER --> TRY_MATCH["template.try_match"]
        TRY_MATCH --> TRANSFORM["Graph Transformation"]
        TRANSFORM --> CHECK_SINGLE{"Single Node?"}
        CHECK_SINGLE -->|No| TEMPLATE_ITER
        CHECK_SINGLE -->|Yes| CDG_CHECK{"CDG Fallback?"}
        CDG_CHECK -->|Yes| CDG_APPLY["CDG.try_match"]
        CDG_CHECK -->|No| SOURCE_GEN["Source Generation"]
        CDG_APPLY --> SOURCE_GEN
    end
    
    SOURCE_GEN --> FINAL["Python Source Code"]
    
    style CFG_FROM fill:#e8f4fd
    style TRY_MATCH fill:#e8f4fd
    style CDG_APPLY fill:#fff2cc
```

Sources: [pylingual/control_flow_reconstruction/cfg.py:38-62](), [pylingual/control_flow_reconstruction/cfg.py:64-68](), [pylingual/control_flow_reconstruction/templates/CDG.py:23-36]()

## Class Relationship Diagram

```mermaid
classDiagram
    class CFG {
        +DiGraph_CFT
        +bytecode: EditableBytecode
        +start: ControlFlowTemplate  
        +end: ControlFlowTemplate
        +from_graph(cfg, bytecode) CFG
        +iterate() void
        +visualize() void
        +cdg() CFG
        +dominates(node_a, node_b) bool
    }
    
    class Inst {
        +bytecode: EditableBytecode
        +opname: str
        +opcode: int
        +offset: int
        +target: Inst
        +is_jump: bool
        +is_cond_jump: bool
        +next_instructions: list
        +get_stack_effect() int
    }
    
    class EditableBytecode {
        +instructions: list[Inst]
        +codeobj: CodeObject
        +get_offset(inst) int
        +exception_table: dict
    }
    
    class ControlFlowTemplate {
        <<abstract>>
        +try_match(cfg, node) ControlFlowTemplate
        +to_indented_source(source) list
        +get_instructions() list
        +offset: int
    }
    
    class MetaTemplate {
        +name: str
        +codeobj: CodeObject
        +_pos: list
    }
    
    class CDG {
        +cdg: CFG
        +start: ControlFlowTemplate
        +try_match(cfg, node) ControlFlowTemplate
        +to_indented_source(source) list
    }
    
    CFG --> EditableBytecode : contains
    CFG --> ControlFlowTemplate : start/end
    EditableBytecode --> Inst : contains
    Inst --> EditableBytecode : references
    CFG --|> "NetworkX.DiGraph" : extends
    MetaTemplate --|> ControlFlowTemplate : extends
    CDG --|> ControlFlowTemplate : extends
    
    style CFG fill:#f0f8ff
    style Inst fill:#f0f8ff  
    style ControlFlowTemplate fill:#f0f8ff
```

Sources: [pylingual/control_flow_reconstruction/cfg.py:21-28](), [pylingual/editable_bytecode/Instruction.py:16-48](), [pylingual/control_flow_reconstruction/templates/CDG.py:15-20]()

## Key Data Structures

### CFG Class Properties

| Property | Type | Purpose |
|----------|------|---------|
| `bytecode` | `EditableBytecode` | Source bytecode being analyzed |
| `start` | `ControlFlowTemplate` | Entry point meta-template |
| `end` | `ControlFlowTemplate` | Exit point meta-template |
| `iteration_graphs` | `list[list[str]]` | Visualization state tracking |
| `i` | `int` | Current iteration counter |

Sources: [pylingual/control_flow_reconstruction/cfg.py:22-28]()

### Inst Class Core Properties

| Property | Type | Purpose |
|----------|------|---------|
| `opname` | `str` | Bytecode operation name |
| `opcode` | `int` | Numeric operation code |
| `offset` | `int` | Bytecode position (calculated) |
| `target` | `Inst` | Jump target instruction |
| `is_jump` | `bool` | Whether instruction is a jump |
| `next_instructions` | `list[Inst]` | Possible successor instructions |

Sources: [pylingual/editable_bytecode/Instruction.py:35-47](), [pylingual/editable_bytecode/Instruction.py:62-63](), [pylingual/editable_bytecode/Instruction.py:70-71](), [pylingual/editable_bytecode/Instruction.py:145-158]()

## Graph Analysis Capabilities

The CFG class provides several analysis methods essential for control flow reconstruction:

### Domination Analysis
- `_create_dominator_tree()`: Builds dominator tree using NetworkX algorithms
- `dominates(node_a, node_b)`: Checks if node_a dominates node_b
- `is_loop_header(node)`: Identifies loop headers via back-edge detection

### Graph Traversal
- `ordered_iter()`: DFS post-order traversal respecting dominance
- `dfs_labeled_edges_no_loop()`: Custom DFS that avoids infinite loops in irreducible graphs

### Fallback Mechanisms
- `cdg()`: Generates Control Dependence Graph for irreducible control flow
- CDG template provides last-resort decompilation when pattern matching fails

Sources: [pylingual/control_flow_reconstruction/cfg.py:75-86](), [pylingual/control_flow_reconstruction/cfg.py:150-157](), [pylingual/control_flow_reconstruction/cfg.py:184-195](), [pylingual/control_flow_reconstruction/templates/CDG.py:23-36]()

## Instruction Classification System

The `Inst` class provides a comprehensive classification system for bytecode instructions:

### Jump Classification
```python
# Conditional jumps
is_cond_jump: bool  # POP_JUMP_IF_*, FOR_ITER, SETUP_*, etc.

# Unconditional jumps  
is_uncond_jump: bool  # JUMP_FORWARD, JUMP_BACKWARD

# Jump types
is_abs_jump: bool   # Absolute target address
is_rel_jump: bool   # Relative offset
```

### Control Flow Properties
```python
next_instructions: list[Inst]        # Includes exception handlers
next_instructions_basic: list[Inst]  # Ignores exception flow
get_stack_effect(jump=True): int     # Stack depth change
```

Sources: [pylingual/editable_bytecode/Instruction.py:70-123](), [pylingual/editable_bytecode/Instruction.py:145-177](), [pylingual/editable_bytecode/Instruction.py:208-210]()

## Integration with Template System

The core infrastructure integrates tightly with PyLingual's template matching system:

1. **Graph Construction**: `CFG.from_graph()` converts NetworkX graphs to CFG instances with proper metadata
2. **Template Iteration**: `CFG.iterate()` drives the template matching process  
3. **Graph Transformation**: Templates modify the CFG structure during pattern matching
4. **Fallback Handling**: CDG template provides graceful degradation for complex control flow

The template system operates directly on CFG nodes and uses `Inst` properties for pattern recognition, while source reconstruction converts the final template structure back to Python code.

Sources: [pylingual/control_flow_reconstruction/cfg.py:38-62](), [pylingual/control_flow_reconstruction/cfg.py:64-68](), [pylingual/control_flow_reconstruction/templates/CDG.py:14-52]()

---

