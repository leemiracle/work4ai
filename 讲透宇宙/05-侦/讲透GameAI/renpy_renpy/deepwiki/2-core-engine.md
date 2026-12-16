<!-- source: DeepWiki mcp.deepwiki.com · repo renpy/renpy · page 2 Core Engine · fetched 2026-11-12 -->

# Core Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [renpy/__init__.py](renpy/__init__.py)
- [renpy/ast.py](renpy/ast.py)
- [renpy/bootstrap.py](renpy/bootstrap.py)
- [renpy/execution.py](renpy/execution.py)
- [renpy/game.py](renpy/game.py)
- [renpy/lexer.py](renpy/lexer.py)
- [renpy/main.py](renpy/main.py)
- [renpy/parser.py](renpy/parser.py)
- [renpy/python.py](renpy/python.py)
- [renpy/script.py](renpy/script.py)
- [renpy/statements.py](renpy/statements.py)

</details>



The Core Engine is the parent section covering the fundamental components of Ren'Py: script parsing, execution, configuration, and Python integration. It converts `.rpy` script files into an Abstract Syntax Tree (AST) of `Node` instances, maintains game state across rollback operations, embeds Python securely within game stores, and drives the main interaction loop.

This page provides a system-level overview. For deep technical details, refer to the child pages:

| Page | Topic |
|------|-------|
| [Script Execution and Interface](#2.1) | AST `Node` types, `Script.namemap`, `Context`, rollback system, `Interface` |
| [Screen Language](#2.2) | SL2, `SLScreen`, `define_screen`, `show_screen` |
| [Animation and Transformation Language (ATL)](#2.3) | `ATLTransformBase`, `Transform`, warpers |
| [Python Integration](#2.4) | `python`/`$`/`init python`, `renpy.register_statement`, `ParameterInfo` |
| [Lexer, Parser, and Script Editing](#2.5) | `Lexer`, `ParseError`, `list_logical_lines`, script editing utilities |

For the rendering pipeline and displayables, see [Rendering System](#3).

## Core Engine Architecture

The Core Engine coordinates script loading, AST parsing, execution contexts, store management, and user interaction loops.

Title: Core Engine Subsystems

```mermaid
graph TB
    subgraph "Script Layer"
        RPY["'.rpy' Files"]
        RPYC["'.rpyc' Bytecode"]
    end
    
    subgraph "Parsing System"
        Lexer["renpy.lexer.Lexer"]
        Parser["renpy.parser"]
        AST["renpy.ast.Node"]
    end
    
    subgraph "Execution System"
        Script["renpy.script.Script"]
        Context["renpy.execution.Context"]
        Executor["Node.execute()"]
        RollbackLog["renpy.rollback.RollbackLog"]
    end
    
    subgraph "Python Integration"
        StoreModule["renpy.python.StoreModule"]
        StoreDict["renpy.python.StoreDict"]
        PyCode["renpy.ast.PyCode"]
    end
    
    subgraph "Interaction Loop"
        Interface["renpy.display.core.Interface"]
        InteractCore["Interface.interact()"]
        EventLoop["Event Processing"]
    end
    
    RPY --> Lexer
    Lexer --> Parser
    Parser --> AST
    AST --> RPYC
    RPYC --> Script
    Script --> Context
    Context --> Executor
    Executor --> RollbackLog
    
    AST --> PyCode
    PyCode --> StoreModule
    StoreModule --> StoreDict
    
    Executor --> Interface
    Interface --> InteractCore
    InteractCore --> EventLoop
    EventLoop --> Context
```

Sources: [renpy/__init__.py:385-603](), [renpy/main.py:62-138](), [renpy/parser.py:1-50](), [renpy/execution.py:1-50](), [renpy/display/core.py:495-544]()

## Script Parsing Pipeline

Ren'Py scripts are processed through a parsing pipeline that tokenizes source text into logical lines, builds AST nodes via registered statement parsers, and serializes the result into bytecode caches.

Title: Script Parsing Pipeline

```mermaid
graph LR
    A["'.rpy' Source"] --> B["renpy.lexer.Lexer"]
    B --> C["LogicalLine"]
    C --> D["renpy.parser.parse()"]
    D --> E["renpy.ast.Node"]
    E --> F["Script Serialization"]
    F --> G["'.rpyc' Bytecode"]
    
    E --> H["renpy.ast.PyCode"]
    H --> I["Python Compilation"]
    I --> J["bytecode cache"]
```

Sources: [renpy/parser.py:1-100](), [renpy/lexer.py](), [renpy/ast.py:78-203]()

### Key Parser Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `Lexer` | [renpy/lexer.py]() | Tokenizes `.rpy` files into logical lines |
| `parse_block()` | [renpy/parser.py:211-233]() | Parses statement blocks recursively |
| `Node` | [renpy/ast.py:254-400]() | Base class for all AST nodes |
| `PyCode` | [renpy/ast.py:78-203]() | Wraps Python code for compilation |
| `Script` | [renpy/script.py:96-122]() | Manages the complete AST; indexes nodes via `namemap` |
| `Script.namemap` | [renpy/script.py:103-107]() | Maps label names and node identifiers to `Node` objects |

For full detail on all AST `Node` subclasses and `Script` internals, see [Script Execution and Interface](#2.1). For the `Lexer` and script editing utilities, see [Lexer, Parser, and Script Editing](#2.5).

Sources: [renpy/parser.py:1-100](), [renpy/script.py:96-122](), [renpy/ast.py:78-203]()

## Execution Model

The execution model is managed by `Context` instances that track statement pointers, return stacks, scene lists, and rollback data.

Title: Execution Context and Rollback Flow

```mermaid
graph TB
    subgraph "Game State"
        GameContexts["renpy.game.contexts<br/>List[Context]"]
        GameLog["renpy.game.log<br/>RollbackLog"]
    end
    
    subgraph "Context"
        ContextCurrent["current: NodeName"]
        ContextNext["next_node: Node"]
        ContextSceneLists["scene_lists: SceneLists"]
        ContextCallStack["call_stack: List"]
    end
    
    subgraph "Execution Loop"
        RunContext["renpy.execution.run_context()"]
        ExecuteNode["node.execute()"]
        CheckRollback["Check rollback request"]
        GetNext["Get next node"]
    end
    
    GameContexts --> ContextCurrent
    GameContexts --> GameLog
    
    RunContext --> ExecuteNode
    ExecuteNode --> CheckRollback
    CheckRollback --> GetNext
    GetNext --> ExecuteNode
    
    ContextCurrent --> ExecuteNode
    ExecuteNode --> ContextNext
```

Sources: [renpy/execution.py:151-234](), [renpy/game.py:46-58]()

### Context and Rollback

The `Context` class [renpy/execution.py:151-234]() maintains the state of a running script thread. The rollback system [renpy/rollback.py]() records changes to variables and revertable collections, allowing `RollbackLog` to revert state during backward navigation.

For full details on `Context` fields, `SceneLists`, the rollback log, and the `Interface` interaction loop, see [Script Execution and Interface](#2.1).

Sources: [renpy/execution.py:151-234](), [renpy/rollback.py]()

## Python Integration

Ren'Py integrates Python via the store subsystem, allowing game state variables to persist across saves and participate in rollbacks.

Title: Store Architecture and Execution

```mermaid
graph TB
    subgraph "Store Modules"
        Store["sys.modules['store']<br/>StoreModule"]
        StoreOther["sys.modules['store.other']<br/>StoreModule"]
    end
    
    subgraph "Store Dictionaries"
        StoreDict1["StoreDict"]
        StoreDict2["StoreDict"]
    end
    
    subgraph "Python Execution"
        PyCode["renpy.ast.PyCode"]
        ExecPython["renpy.python.py_exec()"]
        InitPhase["Init-time execution"]
        RuntimePhase["Runtime execution"]
    end
    
    subgraph "Change Tracking"
        OldState["StoreDict.old: DictItems"]
        GetChanges["StoreDict.get_changes()"]
        RollbackLog["RollbackLog"]
    end
    
    Store --> StoreDict1
    StoreOther --> StoreDict2
    
    PyCode --> ExecPython
    ExecPython --> InitPhase
    ExecPython --> RuntimePhase
    
    InitPhase --> Store
    RuntimePhase --> Store
    
    StoreDict1 --> OldState
    OldState --> GetChanges
    GetChanges --> RollbackLog
```

Sources: [renpy/python.py:78-197](), [renpy/ast.py:78-203]()

### Store System Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `StoreModule` | [renpy/python.py:78-97]() | Module wrapper for store namespaces |
| `StoreDict` | [renpy/python.py:106-186]() | Dictionary that tracks changes |
| `create_store()` | [renpy/python.py:209-235]() | Creates new store namespaces |

For full details on Python embedding, creator-defined statements (`renpy.register_statement`), and the `ParameterInfo`/`ArgumentInfo` system, see [Python Integration](#2.4).

Sources: [renpy/python.py:78-197](), [renpy/python.py:209-235]()

## Main Interaction Loop

The interaction loop [renpy/display/core.py:495-1000]() processes input events, updates displayable trees, renders the scene graph, and drives interaction timing.

Title: Main Interaction Loop Flow

```mermaid
graph TB
    A["Interface.interact()"] --> B["restart = True"]
    B --> C["Render scene"]
    C --> D["Draw to screen"]
    D --> E["pygame.event.get()"]
    E --> F{"Event?"}
    F -->|Yes| G["Process event"]
    F -->|No| H["Periodic callbacks"]
    G --> I{"Return value?"}
    H --> I
    I -->|None| J{"restart?"}
    I -->|Value| K["Return value"]
    J -->|Yes| C
    J -->|No| E
    
    G --> L["Displayable.event()"]
    L --> M["Action.run()"]
    M --> N["May set restart=True"]
```

Sources: [renpy/display/core.py:495-1000]()

For full details on the `Interface` class and the render pipeline, see [Rendering System](#3).

## Configuration System

The `renpy.config` module provides centralized configuration variables that control engine behavior, dimensions, rollback settings, and callbacks. Configuration options are set via `define` statements during early loading and init blocks.

Sources: [renpy/config.py](), [renpy/ast.py:59-75]()

## Initialization Sequence

The engine boot sequence follows a strict order:
1. **Bootstrap** [renpy/bootstrap.py:197-225](): Sets up Python environments and checks flags.
2. **Import** [renpy/__init__.py](): Loads native modules and package packages.
3. **Load Script** [renpy/script.py:96-122](): Scans and parses script files into AST nodes.
4. **Init Phase** [renpy/main.py:62-138](): Executes init blocks by priority order.
5. **Start** [renpy/main.py:110-117](): Resolves the start label and enters the execution loop.

Sources: [renpy/bootstrap.py:197-225](), [renpy/__init__.py](), [renpy/script.py:96-122](), [renpy/main.py:62-138]()

---

